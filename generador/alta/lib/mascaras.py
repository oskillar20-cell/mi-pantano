"""Agua y nubes de cada imagen de satélite sobre las celdas de la zona de estudio de un embalse (ROI).
Se clasifica a la resolución de trabajo (la celda, o media celda si la celda es de 15 m o más) y se guarda por celda."""
import os, sys, json, time, numpy as np
from multiprocessing import Pool
from scipy import ndimage as nd
from skimage.filters import threshold_otsu
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sat
from rasterio.enums import Resampling

G = {}

def _ini(marco, roi_f, dirs, tipo="s2"):
    e0, n1, W, H, c = marco
    f = 2 if c >= 15 and tipo == "s2" else 1                              # factor interno
    roi = np.load(roi_f)
    G.update(marco=marco, dir=dirs, f=f, r=c / f, roi_c=roi)
    rf = np.kron(roi, np.ones((f, f), bool)) if f > 1 else roi
    G["roi"] = rf                                        # a resolución de trabajo
    G["roi2"] = rf.reshape(rf.shape[0] // 2, 2, rf.shape[1] // 2, 2).any((1, 3))
    G["cerca2"] = nd.binary_dilation(G["roi2"], iterations=int(round(600 / (2 * c / f))))
    # Embalse encajado ("luz": true en marco.json): normal del terreno de cada celda, para aclarar las laderas en sombra (lib/luz.py)
    G["luz"] = None; fl = os.path.join(os.path.dirname(os.path.abspath(roi_f)), "luz.npz"); fm = os.path.join(os.path.dirname(os.path.abspath(roi_f)), "marco.json")
    if os.path.exists(fl) and os.path.exists(fm) and json.load(open(fm)).get("luz"):
        import luz
        L = np.load(fl); cfg = json.load(open(fm)); ll = cfg.get("presa_ll") or [40.0, -4.0]
        N = [np.kron(L[k].astype(np.float32), np.ones((f, f), np.float32)) if f > 1 else L[k].astype(np.float32) for k in ("nx", "ny", "nz")]
        G["luz"] = dict(N=N, lat=float(ll[0]), lon=float(ll[1]), suelo=float(cfg.get("luz_suelo", 0.35)), sombra=float(cfg.get("luz_sombra", 0.2)),
                        sol_min=float(cfg.get("luz_sol_min", 25.0)))

def _luz(fecha, ide):
    """Luz relativa de cada celda en esa escena: (acotada a resolución de trabajo, acotada al doble, sombra cerrada, altura del sol), o
    cuatro None si el embalse no la usa. En sombra cerrada (menos de un quinto de la luz del llano) no se distingue el agua del suelo:
    esas celdas no cuentan en esa escena, ni como mojadas ni como secas."""
    if not G.get("luz"):
        return None, None, None, None
    import luz
    alt, az = luz.sol(fecha, ide, G["luz"]["lat"], G["luz"]["lon"])
    cru = luz.relativa(G["luz"]["N"], alt, az); rel = np.clip(cru, G["luz"]["suelo"], 1.0)
    return rel, rel.reshape(rel.shape[0] // 2, 2, rel.shape[1] // 2, 2).mean((1, 3)), cru < G["luz"]["sombra"], alt

def _otsu(x, lo, hi):
    x = x[np.isfinite(x)]
    x = x[(x > lo) & (x < hi)]
    if x.size < 500:
        return None
    return float(threshold_otsu(x, nbins=256))

def _celda(m):
    f = G["f"]
    if f == 1:
        return m
    return m.reshape(m.shape[0] // f, f, m.shape[1] // f, f).mean((1, 3)) >= 0.5

def _guarda(n, agua, val, info):
    r = G["roi_c"]; a = _celda(agua); v = _celda(val)
    info["ha"] = float(a[r].sum() * G["marco"][4] ** 2 / 1e4); info["nul"] = float((~v)[r].mean())
    np.savez(os.path.join(G["dir"], n + ".npz"), a=np.packbits(a[r]), v=np.packbits(v[r]))
    return info

def _lee(urls, res, rem):
    """Lee la misma banda de varias teselas y las une (0 = sin dato)."""
    e0, n1, W, H, c = G["marco"]; sal = None
    for u in urls:
        try:
            a = sat.recorte(u, e0, n1, W, H, c, rem, res=res)
        except Exception as ex:
            if "404" in str(ex) and len(urls) > 1:
                continue
            raise
        sal = a if sal is None else np.where(sal == 0, a, sal)
    if sal is None:
        raise RuntimeError("HTTP 404 en todas las teselas")
    return sal

def _agua(nir, verde, swir, val2, k2=np.ones((2, 2), bool), rel=None, rel2=None, osc=None):
    """nir a resolución de trabajo; verde, swir y val2 al doble. Devuelve (agua, val, umbrales).
    rel, rel2: luz que recibe cada celda respecto al llano (lib/luz.py), ya acotada; el infrarrojo de las laderas en sombra se divide por ella."""
    roi, r2 = G["roi"], G["roi2"]
    if rel is not None:
        nir = nir / rel; swir = swir / rel2
    mn = (verde - swir) / np.maximum(verde + swir, 1e-3)
    val = np.kron(val2, k2)
    u = _otsu(nir[roi & val], -.05, .6)
    if u is None or not (.03 < u < .22):
        u = .11
    u11 = _otsu(swir[r2 & val2], -.05, .5)
    if u11 is None or not (.03 < u11 < .13):
        u11 = .08
    w20 = (swir < u11) & (mn > 0) & val2                 # agua segura por infrarrojo medio: aguanta algas y agua turbia
    nuc = np.kron(nd.binary_erosion(w20, iterations=1), k2)
    cer = np.kron(nd.binary_dilation(w20, iterations=1), k2)
    if osc is not None:
        val = val & ~osc
    return cer & ((nir < u) | nuc) & val, val, u, u11     # el borde se afina con el infrarrojo cercano

def s2(esc):
    f, n, bases = esc
    bases = bases if isinstance(bases, list) else [bases]
    r = G["r"]
    try:
        scl = _lee([b + "SCL.tif" for b in bases], 2 * r, Resampling.nearest)
        r2 = G["roi2"]
        nul = (scl == 0) | (scl == 1)
        nub = (scl == 8) | (scl == 9) | (scl == 10) | (scl == 11)
        if nul[r2].mean() > .25:
            return dict(id=n, f=f, ok=0, por="sin dato", nul=float(nul[r2].mean()))
        if nub[r2].mean() > .03:
            return dict(id=n, f=f, ok=0, por="nubes", nub=float(nub[r2].mean()))
        b8 = _lee([b + "B08.tif" for b in bases], r, Resampling.bilinear if G["f"] > 1 else Resampling.nearest).astype(np.float32)
        b3 = _lee([b + "B03.tif" for b in bases], 2 * r, Resampling.nearest).astype(np.float32)
        b11 = _lee([b + "B11.tif" for b in bases], 2 * r, Resampling.nearest).astype(np.float32)
        des = 1000. if np.percentile(b11[r2 & ~nul & ~nub], 1) > 900 else 0.          # desde 2022 los valores llevan 1000 de más
        rel, rel2, osc, alt = _luz(f, n)
        if alt is not None and alt < G["luz"]["sol_min"]:
            return dict(id=n, f=f, ok=0, por="sol bajo", sol=round(alt, 1))
        agua, val, u, u11 = _agua((b8 - des) / 1e4, (b3 - des) / 1e4, (b11 - des) / 1e4, ~nul & ~nub, rel=rel, rel2=rel2, osc=osc)
        return _guarda(n, agua, val, dict(id=n, f=f, ok=1, sat="s2", u=round(u, 4), u11=round(u11, 4), des=des, nub=float(nub[G["cerca2"]].mean()), **({"sol": round(alt, 1)} if alt is not None else {})))
    except Exception as e:
        return dict(id=n, f=f, ok=0, por="error " + str(e)[:80])

def landsat(esc):
    f, n, hrefs, plat = esc
    r = G["r"]
    try:
        tk = "?" + sat.firma()
        qa = _lee([hrefs["qa_pixel"] + tk], 2 * r, Resampling.nearest)
        r2 = G["roi2"]
        nul = (qa & 1) > 0
        nub = ((qa & 8) > 0) | ((qa & 32) > 0) | ((qa & 2) > 0)          # nube, nieve, nube dilatada
        if nul[r2].mean() > .25:
            return dict(id=n, f=f, ok=0, por="sin dato", nul=float(nul[r2].mean()))
        if ((qa & 8) > 0)[r2].mean() > .03:
            return dict(id=n, f=f, ok=0, por="nubes", nub=float(nub[r2].mean()))
        esc_ = lambda a: a.astype(np.float32) * 2.75e-5 - .2
        nir = esc_(_lee([hrefs["nir08"] + tk], r, Resampling.bilinear))
        g = esc_(_lee([hrefs["green"] + tk], 2 * r, Resampling.nearest))
        sw = esc_(_lee([hrefs["swir16"] + tk], 2 * r, Resampling.nearest))
        cl = ((qa & 8) > 0) | nul | ((qa & 32) > 0)
        rel, rel2, osc, alt = _luz(f, n)
        if alt is not None and alt < G["luz"]["sol_min"]:
            return dict(id=n, f=f, ok=0, por="sol bajo", sol=round(alt, 1))
        agua, val, u, u11 = _agua(nir, g, sw, ~cl & (sw > -.19), rel=rel, rel2=rel2, osc=osc)
        return _guarda(n, agua, val, dict(id=n, f=f, ok=1, sat=plat, u=round(u, 4), u11=round(u11, 4), nub=float(cl[G["cerca2"]].mean()), **({"sol": round(alt, 1)} if alt is not None else {})))
    except Exception as e:
        return dict(id=n, f=f, ok=0, por="error " + str(e)[:80])

def corre(marco, roi_f, dirs, lista, tipo, hilos=6, log=None):
    os.makedirs(dirs, exist_ok=True)
    hechos = {}
    if log and os.path.exists(log):
        hechos = {json.loads(l)["id"]: 1 for l in open(log) if l.strip()}
    lista = [x for x in lista if x[1] not in hechos]
    with Pool(hilos, _ini, (marco, roi_f, dirs, tipo)) as p, open(log, "a") as fl:
        for i, r in enumerate(p.imap_unordered(s2 if tipo == "s2" else landsat, lista)):
            fl.write(json.dumps(r) + "\n"); fl.flush()
