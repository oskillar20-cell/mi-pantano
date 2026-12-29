"""Cota del agua en cada foto aérea de un embalse, medida sobre el relieve del mapa.
Uso: python3 cota_foto.py <id> [capa ...]      (sin capas: todas las pnoa* y f2023 de dat/<id>/vistas/ que cubren el embalse)

Cómo se mide: la orilla de la foto es un salto de brillo (agua oscura, fondo seco claro). Para cada cota z se compara el brillo de la franja
de terreno que queda justo por encima (de z a z + 2 m) con el de la que queda justo por debajo (de z - 2 m a z): la cota del agua es la que
da el mayor salto. Se hace por trozos del embalse de 4 km, porque el mosaico de un año puede juntar vuelos de días distintos (y con el
embalse a distinta altura) y porque el sol se refleja en el agua en unos trozos y en otros no; el resultado es la mediana de los trozos
y su dispersión dice cuánto fiarse. Solo se mira donde el relieve es medido (láser o satélite), no en lo estimado.

Da además el volumen y el porcentaje que corresponden a esa cota (curva oficial del embalse si la hay) y las semanas del boletín de ese
año que casan con ella. El resultado se guarda en dat/<id>/cota_fotos.json; de ahí se copia a ficha.json lo que se use (foto.cota, f2023.cota).
"""
import sys, os, json, datetime, re, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from PIL import Image
from scipy import ndimage as nd
import esc
Image.MAX_IMAGE_PIXELS = None

ide = sys.argv[1]; d0 = f"dat/{ide}/"; V = d0 + "vistas/"
cfg = json.load(open(d0 + "marco.json")); e0, n1, W, H, cell = cfg["marco"]; cap = float(cfg["cap"])
A = json.load(open(d0 + "m/a.json")); zFull = float(A["zFull"]); z_min = float(A["z_min"])
T = np.load(d0 + "m/T.npy"); vaso = np.load(d0 + "m/vaso.npy"); fuente = np.load(d0 + "m/fuente.npy")
S = np.load(d0 + "fondo_sat.npz"); vt, zt = S["vt"].astype(float), S["zt"].astype(float)
Vc = np.linspace(float(vt[0]), cap, 601); zc = np.maximum.accumulate(np.interp(Vc, vt, zt)); zc[-1] = zFull
vol_cota = lambda z: float(np.interp(z, zc, Vc))
dd, vv, _ = esc.serie(tuple(cfg["clave"]))
fe = [datetime.date.fromordinal(int(x)) for x in dd]

capas = sys.argv[2:]
if not capas:
    cub = json.load(open(V + "cubre.json")) if os.path.exists(V + "cubre.json") else {}
    capas = sorted(k for k in cub if (re.fullmatch(r"pnoa\d{4}", k) or k in ("pnoa-ma", "f2023")) and cub[k] > 0.9 and os.path.exists(V + k + ".jpg"))

FRANJA = 2.0                                   # metros de cota a cada lado de la orilla que se comparan
BLOQUE = int(round(4000 / cell))               # trozos de 4 km
PASO = 0.25
zs = np.arange(np.floor(z_min) + FRANJA, zFull + 1.0 + 1e-6, PASO)
medido = vaso & np.isfinite(T) & (fuente != 2)

def con_dato(a):
    liso = (a.min(-1) > 247) | (a.max(-1) < 6)
    return ~nd.binary_opening(liso, np.ones((5, 5), bool))

def mide(nombre):
    im = Image.open(V + nombre + ".jpg").convert("RGB")
    if im.size != (W, H):
        im = im.resize((W, H), Image.BILINEAR)
    a = np.asarray(im).astype(np.int16); g = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]).astype(np.float32)
    ok = medido & con_dato(a)
    res = []
    for by in range(0, H, BLOQUE):
        for bx in range(0, W, BLOQUE):
            sl = (slice(by, by + BLOQUE), slice(bx, bx + BLOQUE)); q = ok[sl]
            if q.sum() < 1500:
                continue
            t = T[sl][q]; b = g[sl][q]
            o = np.argsort(t); t = t[o]; b = b[o]; cs = np.concatenate([[0.0], np.cumsum(b)])
            i0 = np.searchsorted(t, zs - FRANJA); i1 = np.searchsorted(t, zs); i2 = np.searchsorted(t, zs + FRANJA)
            n_b = i1 - i0; n_a = i2 - i1; val = (n_b >= 60) & (n_a >= 60)
            if val.sum() < 8:
                continue
            m_b = (cs[i1] - cs[i0]) / np.maximum(n_b, 1); m_a = (cs[i2] - cs[i1]) / np.maximum(n_a, 1)
            salto = np.where(val, m_a - m_b, -1e9); k = int(np.argmax(salto))
            # brillo del agua (todo lo que queda más de 1 m por debajo) y de lo seco (hasta el lleno) con esa cota: tienen que distinguirse
            ia = np.searchsorted(t, zs[k] - 1.0); isq = np.searchsorted(t, min(zs[k] + 8.0, zFull))
            agua = float(np.median(b[:ia])) if ia > 50 else np.nan; seco = float(np.median(b[i1[k]:isq])) if isq - i1[k] > 50 else np.nan
            res.append(dict(x=int(e0 + (bx + BLOQUE / 2) * cell), y=int(n1 - (by + BLOQUE / 2) * cell), z=float(zs[k]), salto=float(salto[k]), agua=agua, seco=seco,
                            n=int(q.sum()), borde=bool(k <= 1 or k >= len(zs) - 2 or not val[max(k - 1, 0)] or not val[min(k + 1, len(zs) - 1)])))
    return res

def anio_de(nombre):
    m = re.search(r"(\d{4})", nombre)
    return int(m.group(1)) if m else None

SAL = {}
for nombre in capas:
    R = mide(nombre)
    # trozos fiables: salto claro (más de 25 niveles de gris), agua más oscura que lo seco y máximo que no cae en el borde del tramo de cotas
    B = [r for r in R if r["salto"] >= 25 and not r["borde"] and np.isfinite(r["agua"]) and np.isfinite(r["seco"]) and r["seco"] - r["agua"] >= 20]
    if len(B) < 2:
        print(f"{nombre}: sin orilla clara ({len(R)} trozos mirados, {len(B)} fiables): embalse lleno, reflejos o foto de antes del embalse"); SAL[nombre] = dict(trozos=len(R), fiables=len(B)); continue
    z = np.array([r["z"] for r in B]); w = np.array([r["salto"] * np.sqrt(r["n"]) for r in B])
    # grupos de trozos con la misma cota (separados por más de 2,5 m): el embalse es el grupo que más pesa. Los otros son la cola (ahí lo que
    # se ve es el río, que corre más alto que el embalse) o trozos del mosaico volados otro día, con el embalse a otra altura
    o = np.argsort(z); cortes = np.flatnonzero(np.diff(z[o]) > 2.5) + 1; grupos = np.split(o, cortes)
    gp = max(grupos, key=lambda g_: w[g_].sum())
    zg, wg = z[gp], w[gp]; o2 = np.argsort(zg); cw = np.cumsum(wg[o2]) / wg.sum(); zm = float(zg[o2][np.searchsorted(cw, 0.5)])
    p10, p90 = float(zg.min()), float(zg.max())
    otros = [dict(cota=round(float(np.median(z[g_])), 2), trozos=len(g_), centro=[int(np.mean([B[i]["x"] for i in g_])), int(np.mean([B[i]["y"] for i in g_]))]) for g_ in grupos if g_ is not gp]
    v = vol_cota(zm); pct = 100 * v / cap; an = anio_de(nombre)
    linea = f"{nombre}: agua a {zm:.2f} m ({len(gp)} trozos de {len(B)} fiables, entre {p10:.2f} y {p90:.2f} m) = {v:.0f} hm3 = {pct:.1f} %"
    if otros:
        linea += "; otros niveles: " + ", ".join(f"{o_['cota']:.1f} m en {o_['trozos']} trozos hacia ({o_['centro'][0]}, {o_['centro'][1]})" for o_ in otros)
    d = dict(cota=round(zm, 2), min=round(p10, 2), max=round(p90, 2), trozos=len(R), fiables=len(B), del_embalse=len(gp), hm3=round(v, 1), pct=round(pct, 1), otros=otros,
             por_trozo=[[r["x"], r["y"], r["z"], round(r["salto"])] for r in B])
    if an:
        q = [i for i, f in enumerate(fe) if f.year == an]
        if q:
            va = vv[q]; lo, hi = vol_cota(zm - 1.0), vol_cota(zm + 1.0)
            casan = [fe[i] for i in q if lo <= vv[i] <= hi]
            d["anio"] = an; d["boletin_anio"] = [float(va.min()), float(va.max())]
            d["semanas"] = [casan[0].isoformat(), casan[-1].isoformat(), len(casan)] if casan else None
            linea += f" | boletín de {an}: de {va.min():.0f} a {va.max():.0f} hm3; semanas que casan: " + (f"{len(casan)}, del {casan[0]:%d-%m} al {casan[-1]:%d-%m}" if casan else "ninguna")
    print(linea); SAL[nombre] = d
json.dump(SAL, open(d0 + "cota_fotos.json", "w"), indent=1)
