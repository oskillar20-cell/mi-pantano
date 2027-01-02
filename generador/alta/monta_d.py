"""Paso D del alta de un embalse: la ficha (datos.json), las fotos de fondo, la miniatura, el paquete de teselas y la lista de archivos.
Uso: python3 monta_d.py <id> [pasos]      pasos: fotos,datos,mini,paq,lista (por defecto, todos)
Lee dat/<id>/: marco.json, ficha.json (lo que se escribe a mano: lugar, comunidades, normas, zonas, foto base), m/a.json, m/b.json,
m/c.json, fondo_info.json, fondo_sat.npz, vistas/ y la serie del boletín. Deja en out/<id>/ lo que va a e/<id>/ y un alta.json con lo
que hay que añadir a la app (lista de embalses, embalses.json, hist.json, alt/lista.json, nivel/mapa.json)."""
import sys, os, io, json, hashlib, datetime, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from scipy import ndimage as nd
from PIL import Image
import geo, esc, wms
Image.MAX_IMAGE_PIXELS = None

ide = sys.argv[1]; pasos = sys.argv[2].split(",") if len(sys.argv) > 2 else ["fotos", "datos", "mini", "paq", "lista"]
d0 = f"dat/{ide}/"; o0 = f"out/{ide}/"; os.makedirs(o0, exist_ok=True)
cfg = json.load(open(d0 + "marco.json")); F = json.load(open(d0 + "ficha.json"))
A = json.load(open(d0 + "m/a.json")); B = json.load(open(d0 + "m/b.json")); FI = json.load(open(d0 + "fondo_info.json"))
e0, n1, W, H, cell = cfg["marco"]; M = geo.Marco(e0, n1, W, H, cell)
off = float(cfg.get("off", 0.0)); zFull = float(A["zFull"]); cap = float(cfg["cap"])
vaso = np.load(d0 + "m/vaso.npy"); T = np.load(d0 + "m/T.npy")
BASE_DATOS = "https://oscar2324233.github.io/hondo-datos-1/e/"
def log(*a):
    print(*a, flush=True)
def es(x, d=1):
    """Número a la española: coma decimal y punto de millar."""
    s = f"{x:,.{d}f}".replace(",", "@").replace(".", ",").replace("@", ".")
    return s
def r1(x):
    return round(float(x), 1)

# ---------------------------------------------------------------- curva de nivel: volumen (hm3) -> altura del mapa
S = np.load(d0 + "fondo_sat.npz"); vt, zt = S["vt"].astype(float), S["zt"].astype(float)
Vc = np.linspace(float(vt[0]), cap, 601); zc = np.interp(Vc, vt, zt); zc[-1] = zFull
zc = np.maximum.accumulate(zc)
# Por debajo del suelo de lo medido (vt[0]) el fondo es estimado, pero el embalse puede bajar más y la barra de nivel de la app llega al 7 %:
# la curva sigue hasta vacío para que la app sepa a qué cota queda el agua. Con tabla oficial, la cota de cada volumen es la de la tabla
# (el fondo estimado está hecho para que quepa lo que dice la tabla); sin ella, la que da el propio fondo estimado.
if Vc[0] > 0.069 * cap:                                  # si lo medido ya baja del 7 %, la barra no llega más abajo y no hace falta
    vb = np.linspace(0.0, Vc[0], 61)[1:-1]; OFc = cfg.get("curva_oficial")
    if OFc and OFc.get("propia"):                        # una tabla hecha aquí no baja de lo que han visto las imágenes: por debajo manda el fondo estimado
        OFc = None
    if OFc:
        from scipy.interpolate import PchipInterpolator
        po_c = np.array(OFc["puntos"], float); po_c = po_c[np.argsort(po_c[:, 1])]; po_c[:, 0] += float(OFc.get("dato", 0.0))
        zb = PchipInterpolator(po_c[:, 1], po_c[:, 0])(np.clip(vb, po_c[0, 1], po_c[-1, 1]))
    else:
        zs_ = np.sort(T[vaso & (T < zc[0])].astype(np.float64)); zg_ = np.linspace(float(zs_[0]), float(zc[0]), 400)
        cs_ = np.concatenate([[0.0], np.cumsum(zs_)]); n_ = np.searchsorted(zs_, zg_)
        vg_ = (n_ * zg_ - cs_[n_]) * cell * cell / 1e6; vg_ *= Vc[0] / max(vg_[-1], 1e-6)       # lo que cabe en el fondo estimado hasta cada cota
        zb = np.interp(vb, vg_, zg_)
    zb = np.minimum(np.maximum.accumulate(zb), zc[0])
    Vc = np.concatenate([vb, Vc]); zc = np.concatenate([zb, zc])
    log(f"curva alargada por debajo de lo medido: {len(vb)} puntos, de {vb[0]:.1f} hm3 ({zb[0]:.1f} m) a {vb[-1]:.1f} hm3 ({zb[-1]:.1f} m); " + ("tabla oficial" if OFc else "fondo estimado del mapa"))
def cota_pct(p):
    return float(np.interp(p / 100 * cap, Vc, zc))
def pct_cota(z):
    return float(np.interp(z, zc, Vc) / cap * 100)

# ---------------------------------------------------------------- la serie del boletín
dd, vv, _ = esc.serie(tuple(cfg["clave"]))
if cfg.get("serie_desde"):                                     # la presa de ahora es otra que la del principio de la serie (Guadalcacín: hasta 1995 el
    q_ = dd >= datetime.date.fromisoformat(cfg["serie_desde"]).toordinal(); dd, vv = dd[q_], vv[q_]   # boletín sigue al pantano viejo, de 77 hm3): la estadística empieza ahí
while len(vv) and vv[0] <= 0:                                  # los ceros de antes de empezar a llenarse no son dato
    dd, vv = dd[1:], vv[1:]
fe = [datetime.date.fromordinal(int(x)) for x in dd]; pc = np.minimum(100.0, vv / cap * 100)
an = np.array([f.year for f in fe]); me = np.array([f.month for f in fe])
def rango(anio, m0=1, m1=12):
    q = (an == anio) & (me >= m0) & (me <= m1)
    return (int(round(pc[q].min())), int(round(pc[q].max()))) if q.any() else None

def historial():
    anios = sorted(set(an.tolist())); mm = {}
    for a in anios:
        for m in range(1, 13):
            q = (an == a) & (me == m)
            if q.any():
                mm[(a, m)] = float(pc[q].mean())
    med, p10, p90 = [], [], []
    for m in range(1, 13):
        x = np.array([mm[(a, m)] for a in anios if (a, m) in mm])
        med.append(r1(np.median(x))); p10.append(r1(np.percentile(x, 10))); p90.append(r1(np.percentile(x, 90)))
    ult = anios[-1]; act = [r1(mm[(ult, m)]) for m in range(1, 13) if (ult, m) in mm]
    baj = []
    for a in anios:
        q1 = (an == a) & (me <= 7); q2 = (an == a) & (me >= 8)
        if q1.any() and q2.any():
            baj.append(float(pc[q1].max() - pc[q2].min()))
    baj = np.array(baj)
    h = dict(desde=anios[0], hasta=ult, anios=[[a, int(round(pc[an == a].min())), int(round(pc[an == a].max()))] for a in anios],
             med=med, p10=p10, p90=p90, act=act, bajada=[int(round(np.median(baj))), int(round(np.percentile(baj, 10))), int(round(np.percentile(baj, 90)))],
             secos=[a for a in anios if int(round(pc[an == a].min())) < 30], llenos=[a for a in anios if int(round(pc[an == a].max())) >= 95],
             mesMax=int(np.argmax(med)) + 1, mesMin=int(np.argmin(med)) + 1)
    return h, mm

A64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
def cod(L):
    s = ""
    for p in L:
        n = int(round(max(0.0, min(100.0, float(p))) * 10)); s += A64[n // 64] + A64[n % 64]
    return s

def hist_app(mm):
    """Entrada de hist.json: 261 semanas hasta la última del boletín y, antes, la media de cada mes."""
    u = int(dd[-1]); w0 = u - 260 * 7
    w = np.interp(np.arange(w0, u + 1, 7), dd, pc)
    f0 = datetime.date.fromordinal(w0); a, m = fe[0].year, fe[0].month; L = []; meses = []
    while (a, m) < (f0.year, f0.month):
        meses.append((a, m)); m += 1
        if m > 12:
            a, m = a + 1, 1
    x = np.array([mm.get(k, np.nan) for k in meses]); ok = np.isfinite(x)
    if (~ok).any():
        x[~ok] = np.interp(np.flatnonzero(~ok), np.flatnonzero(ok), x[ok])
    return dict(w0=f0.isoformat(), w=cod(w), cap=cap if cap % 1 else int(cap), m0=f"{fe[0].year}-{fe[0].month:02d}", m=cod(x))

# ---------------------------------------------------------------- teselas que tocan el embalse lleno (con un margen)
def teselas(Tm, margen=280.0, cubre=None, minimo=0.15):
    """Claves "col_fila" de las teselas de Tm metros que tocan el embalse lleno ensanchado `margen` metros.
    cubre: máscara (a celdas) de dónde tiene dato esa capa; se dejan fuera las teselas casi vacías."""
    cerca = nd.distance_transform_edt(~vaso) * cell <= margen
    ks = []
    for j in range(int(np.ceil(H * cell / Tm))):
        for i in range(int(np.ceil(W * cell / Tm))):
            x0, x1 = int(i * Tm // cell), min(W, int(np.ceil((i + 1) * Tm / cell))); y0, y1 = int(j * Tm // cell), min(H, int(np.ceil((j + 1) * Tm / cell)))
            if not cerca[y0:y1, x0:x1].any():
                continue
            if cubre is not None and cubre[y0:y1, x0:x1].mean() < minimo:
                continue
            ks.append(f"{i}_{j}")
    return sorted(ks)

def con_dato(im):
    """Máscara a celdas (H, W) de dónde una vista trae imagen (ni blanco ni negro lisos)."""
    a = np.asarray(im.convert("RGB").resize((W, H), Image.BILINEAR)).astype(np.int16)
    liso = (a.min(-1) > 247) | (a.max(-1) < 6)
    liso = nd.binary_opening(liso, np.ones((5, 5), bool))
    return ~liso

def jpg(im, f, q=82):
    im.convert("RGB").save(f, "JPEG", quality=q, optimize=True, progressive=True)
    return os.path.getsize(f)

def nivel_foto(im, nombre):
    """Cota del agua en una foto: el brillo pasa de agua (oscuro) a tierra (claro) al subir por el relieve del mapa."""
    g = np.asarray(im.convert("L").resize((W, H), Image.BILINEAR)).astype(float)
    ok = vaso & np.isfinite(T) & con_dato(im)
    zs = np.arange(np.floor(A["z_min"]), zFull + 0.01, 1.0); b = []
    for z in zs:
        q = ok & (T >= z) & (T < z + 1)
        b.append(float(np.median(g[q])) if q.sum() > 200 else np.nan)
    b = np.array(b); log(f"   brillo de {nombre} por cota:", " ".join(f"{int(z)}:{x:.0f}" for z, x in zip(zs, b) if np.isfinite(x)))
    return zs, b

VISTAS = d0 + "vistas/"
def cubre_vuelo(nom):
    """Si un vuelo antiguo (f1975, f1981, f1997) pasó por el embalse: fracción con imagen según vistas/cubre.json (lo deja prepara.py)."""
    try:
        return float(json.load(open(VISTAS + "cubre.json")).get(nom, 1.0)) >= 0.05
    except (OSError, ValueError):
        return True
ANCHO2 = 2000 if max(W, H) > 2200 else None                    # las fotos secundarias van más pequeñas en los embalses grandes
def reduce(im):
    if ANCHO2 and im.width > ANCHO2:
        return im.resize((ANCHO2, int(round(ANCHO2 * H / W))), Image.LANCZOS)
    return im

# ================================================================= FOTOS DE FONDO
if "fotos" in pasos:
    capa = F["foto"]["capa"]; f = Image.open(VISTAS + capa.lower() + ".jpg").convert("RGB")
    # huecos blancos de la foto base: se rellenan con la foto más reciente del IGN
    a = np.asarray(f).astype(np.int16); hueco = ~con_dato(f)
    if hueco.any() and os.path.exists(VISTAS + "pnoa-ma.jpg"):
        b = np.asarray(Image.open(VISTAS + "pnoa-ma.jpg").convert("RGB").resize(f.size, Image.BILINEAR))
        hk = np.asarray(Image.fromarray(hueco).resize(f.size, Image.NEAREST)); hk = nd.binary_dilation(hk, iterations=2)
        util = hk & ~((b.min(-1) > 247) | (b.max(-1) < 6))
        # el relleno puede venir de otro vuelo con otra luz: cada trozo se iguala de tono (media y contraste por canal) al borde de la foto base que lo rodea
        b = b.astype(np.float32); et, ne = nd.label(util)
        for k, sl in enumerate(nd.find_objects(et), 1):
            if sl is None: continue
            m = max(40, int(0.25 * max(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start)))
            s2 = (slice(max(0, sl[0].start - m), sl[0].stop + m), slice(max(0, sl[1].start - m), sl[1].stop + m))
            den = et[s2] == k; fuera = ~hk[s2] & nd.binary_dilation(den, iterations=m)
            if den.sum() < 400 or fuera.sum() < 400: continue
            for c in range(3):
                x = b[s2][..., c]; y = a[s2][..., c]
                mi, si = float(x[den].mean()), float(x[den].std()) + 1e-3; mo, so = float(y[fuera].mean()), float(y[fuera].std())
                g = min(2.2, max(0.6, so / si)); x[den] = np.clip((x[den] - mi) * g + mo, 0, 255)
        a = np.where(util[..., None], b.astype(np.int16), a); log(f"foto base {capa}: {100 * hueco.mean():.2f} % sin imagen, rellenado {100 * util.mean():.2f} % en {ne} trozos, igualados de tono")
        f = Image.fromarray(a.astype(np.uint8))
    log("f2021.jpg", f.size, jpg(f, o0 + "f2021.jpg", 84))
    for nom in ("f1956", "mapa"):
        im = Image.open(VISTAS + nom + ".jpg"); log(nom + ".jpg", im.size, jpg(im, o0 + nom + ".jpg", 82))
    for nom in ("f1975", "f1981", "f1997", "ign"):
        if not cubre_vuelo(nom):                             # ese vuelo no pasó por aquí: ni foto ni botón
            if os.path.exists(o0 + nom + ".jpg"): os.remove(o0 + nom + ".jpg")
            log(nom + ": el vuelo no cubre el embalse; se deja fuera"); continue
        im = reduce(Image.open(VISTAS + nom + ".jpg")); log(nom + ".jpg", im.size, jpg(im, o0 + nom + ".jpg", 80))
    # foto del vuelo del láser de 2023, si cubre el embalse
    f23 = VISTAS + "f2023.jpg"
    if not os.path.exists(f23) and not os.path.exists(VISTAS + "f2023.no"):
        px = W * cell / (ANCHO2 or W)
        try:
            im = wms.marco("wms/pnoa-historico", "OrtoExpeditaLIDAR2023", e0, n1, W, H, cell, px=px)
            im.save(f23, "JPEG", quality=85)
        except Exception as ex:
            log("f2023: sin servicio", str(ex)[:120]); open(VISTAS + "f2023.no", "w").write(str(ex)[:300])
    if os.path.exists(f23):
        im = Image.open(f23); c = con_dato(im); cub = float(c[vaso].mean()); log(f"f2023: cubre el {100 * cub:.1f} % del embalse")
        if cub > 0.5:
            log("f2023.jpg", im.size, jpg(reduce(im), o0 + "f2023.jpg", 80))
        elif os.path.exists(o0 + "f2023.jpg"):
            os.remove(o0 + "f2023.jpg")

# ================================================================= DATOS
if "datos" in pasos:
    Cj = json.load(open(d0 + "m/c.json"))
    hist, mm = historial()
    ult = fe[-1]; hoy = dict(hm3=int(vv[-1]) if float(vv[-1]).is_integer() else round(float(vv[-1]), 2), pct=r1(pc[-1]), fecha=ult.strftime("%d-%m-%Y"))
    niv = [[f.isoformat(), r1(p)] for f, p in zip(fe[-61:], pc[-61:])]
    # ---- fotos: nivel de la foto base y de la de 2023, teselas con dato
    FO = F["foto"]; capa = FO["capa"]; anio = int(FO["anio"]); zf = FO.get("cota")
    fbase = Image.open(VISTAS + capa.lower() + ".jpg")
    if zf is None:
        nivel_foto(fbase, capa); raise SystemExit("poner foto.cota en ficha.json a la vista del brillo por cota")
    pf_ = pct_cota(zf); rg = rango(anio)
    log(f"foto base {capa}: agua a {zf:.1f} m del mapa = {pf_:.1f} %; ese año, entre {rg[0]} y {rg[1]} %")
    foto = dict(anio=anio, pct=r1(pf_), cota=round(zf + 0.5, 1), rango=list(rg))
    if FO.get("acot"):
        foto["acot"] = True
    wb = ["wms/pnoa-historico", capa]
    t1 = teselas(1000, cubre=con_dato(fbase)); t2 = teselas(2000)
    tiles = {"f2021": dict(T=1000, tiles=t1, wms=wb + [500], off=True), "f2021x": dict(T=1000, tiles=t1, wms=wb + [1000]),
             "f1956": dict(T=1000, tiles=teselas(1000, cubre=con_dato(Image.open(VISTAS + "f1956.jpg"))), wms=["wms/pnoa-historico", "AMS_1956-1957", 500], off=True),
             "mapa": dict(T=2000, u=4.4, tiles=t2, wms=["wms/primera-edicion-mtn", "MTN50", 667]),
             "ign": dict(T=2000, u=4.4, tiles=t2, wms=["wms-inspire/mapa-raster", "mtn_rasterizado", 800], off=True),
             "f1997": dict(T=2000, u=4.4, tiles=teselas(2000, cubre=con_dato(Image.open(VISTAS + "f1997.jpg"))), wms=["wms/pnoa-historico", "OLISTAT", 800])}
    bases = {"uni": "Completo", "f2021": f"Foto {anio}"}
    NF = F.get("notas_fotos", {}); como = FO.get("como", "bajo")
    basesTit = {"uni": "Foto aérea fuera del agua y relieve del fondo bajo el agua",
                "f2021": (f"Foto aérea del IGN de {anio}. Ese año el embalse estuvo entre el {rg[0]} y el {rg[1]} %" if FO.get("acot") else
                          f"Foto aérea del IGN de {anio}, con el embalse hacia el {round(pf_)} %: se ve en seco el fondo por encima de ese nivel"),
                "f1956": NF.get("f1956", "Vuelo americano de 1956 y 1957"), "mapa": NF.get("mapa", "Mapa topográfico antiguo del IGN (primera edición 1:50.000)"),
                "ign": "Mapa topográfico actual del IGN", "f1997": NF.get("f1997", "Vuelo OLISTAT de 1997 y 1998, en blanco y negro")}
    if os.path.exists(o0 + "f2023.jpg"):
        im23 = Image.open(VISTAS + "f2023.jpg"); c23 = con_dato(im23); t23 = teselas(1000, cubre=c23)
        tx = sorted(f"{2 * int(k.split('_')[0]) + a}_{2 * int(k.split('_')[1]) + b}" for k in t23 for a in (0, 1) for b in (0, 1))
        tiles["f2023"] = dict(T=1000, tiles=t23, wms=["wms/pnoa-historico", "OrtoExpeditaLIDAR2023", 500], off=True)
        tiles["f2023x"] = dict(T=500, tiles=tx, wms=["wms/pnoa-historico", "OrtoExpeditaLIDAR2023", 1000])
        bases["f2023"] = "LiDAR 2023"; r23 = rango(2023, 6, 9); z23 = (F.get("f2023") or {}).get("cota")
        if z23 is None:
            nivel_foto(im23, "f2023")
        basesTit["f2023"] = "Foto del vuelo LiDAR de 2023 (de junio a septiembre), a 25 cm, " + (
            f"con el embalse hacia el {round(pct_cota(z23))} %" if z23 is not None else f"con el embalse entre el {r23[0]} y el {r23[1]} %") + (
            ": mucho fondo en seco y con más detalle que la foto de " + str(anio) if (z23 is not None and pct_cota(z23) < 35) or (z23 is None and r23[1] < 35) else "")
    bases.update({"f1997": "Vuelo 1997", "f1981": "1981‑86", "f1975": "1973‑86", "f1956": "Vuelo 1956", "ign": "Mapa IGN", "mapa": "Mapa antiguo"})
    for nom, capa2, tit in (("f1981", "Nacional_1981-1986", "Vuelo Nacional (de 1981 a 1986), en blanco y negro"), ("f1975", "Interministerial_1973-1986", "Vuelo Interministerial (de 1973 a 1986), en blanco y negro")):
        if not cubre_vuelo(nom):
            bases.pop(nom, None); basesTit.pop(nom, None); continue
        tiles[nom] = dict(T=1000, tiles=teselas(1000, cubre=con_dato(Image.open(VISTAS + nom + ".jpg"))), wms=["wms/pnoa-historico", capa2, 1000])
        basesTit[nom] = NF.get(nom, tit)
    if not cubre_vuelo("f1997"):
        bases.pop("f1997", None); basesTit.pop("f1997", None); tiles.pop("f1997", None)
    cub = json.load(open(VISTAS + "cubre.json")); vuelos = [["SIGPAC", "1997‑2003"]] if cub.get("sigpac", 0) > 0.9 else []
    for a in range(2004, 2031):
        if cub.get(f"pnoa{a}", 0) > 0.9 and rango(a):
            vuelos.append([f"PNOA{a}", str(a), rango(a)[0], rango(a)[1]])
    # ---- hipsometría del mapa terminado frente a la curva
    Tv = T[vaso & np.isfinite(T)].astype(np.float64); Tv.sort()
    zz = np.arange(np.ceil(A["z_min"]) + 0.0, zFull + 1e-6, 0.5); n_bajo = np.searchsorted(Tv, zz, side="right")
    vol_m = np.array([float(np.clip(z - Tv[:k], 0, None).sum()) for z, k in zip(zz, n_bajo)]) * cell * cell / 1e6
    dz = np.abs(np.interp(vol_m, Vc, zc) - zz); sup_m = n_bajo * cell * cell / 1e4
    sup_c = np.gradient(np.interp(zz, zc, Vc), zz) * 100.0
    ds = np.abs(sup_m - sup_c) / np.maximum(sup_c, 1) * 100
    hipso = dict(dmed=r1(ds.mean()), dmax=r1(ds.max()), vmapa=round(float(A["vol_mapa"]), 2), vof=cap, de=r1(zz[0]), a=r1(zFull), dz=round(float(dz.mean()), 2), dzmax=round(float(dz.max()), 2))
    if cfg.get("orilla_oficial") is False and cfg.get("orilla_oficial_por"):
        # la orilla NO se ha repartido como la tabla oficial, a sabiendas (Santa Teresa: el radar dice que las imágenes casan de altura): el mapa
        # guarda otro volumen que la tabla y p/val_nuevo.py lo da por avisado, no por fallo; la ficha (nota_fondo) tiene que explicarlo
        hipso["dicho"] = cfg["orilla_oficial_por"]
    log("hipsometría del mapa frente a la curva:", hipso)
    # ---- textos de dónde sale cada cosa
    ha = A["ha_lleno"]; pl, ps, pe_ = (100 * A[k] / ha for k in ("ha_laser", "ha_sat", "ha_est")); q = FI.get("sat_vs_laser por encima del agua del vuelo") or {}
    nS, nL = FI["escenas"].get("s2", 0), FI["escenas"].get("landsat", 0); zw = float(cfg["z_agua_vuelo"]); pw = pct_cota(zw)
    hondo_ha = ha - A["ha_laser"] - A["ha_sat"] - A["brazos"]["ha"] - A.get("ha_huecos", 0)
    of = lambda z: es(z + off, 1)
    # el relieve del IGN puede estar hecho con vuelos de días distintos, con el agua a alturas distintas: niveles a más de 1 m unos de otros
    grupos = []
    for L, h in sorted(FI.get("niveles_vuelo") or []):
        if grupos and L - grupos[-1][0] <= 1.0:
            grupos[-1] = [L, grupos[-1][1] + h, grupos[-1][2] + L * h]
        else:
            grupos.append([L, h, L * h])
    tot_v = sum(g[1] for g in grupos) or 1.0; grupos = [(g[2] / g[1], g[1]) for g in grupos if g[1] >= 0.02 * tot_v]
    if len(grupos) > 1:
        dom = max(grupos, key=lambda g: g[1]); otros = sorted(g[0] for g in grupos if g is not dom)
        vuelo = (f". Ese modelo está hecho con vuelos de días distintos: el {round(100 * dom[1] / tot_v)} % del agua que traen se voló con el embalse a la cota {of(dom[0])} m "
                 f"(hacia el {round(pct_cota(dom[0]))} %) y el resto con el agua " + (f"a {of(otros[0])} m ({round(pct_cota(otros[0]))} %)" if len(otros) == 1 else
                 f"entre {of(otros[0])} y {of(otros[-1])} m (del {round(pct_cota(otros[0]))} al {round(pct_cota(otros[-1]))} %)")
                 + "; en cada zona el láser vio en seco lo que quedaba por encima del agua de su día. Lo que en su vuelo estaba bajo el agua")
    else:
        vuelo = (f": el día del vuelo el embalse estaba hacia el {round(pw)} %, así que el láser vio en seco lo que queda entre ese nivel y lleno. Lo que ese día estaba bajo el agua")
    CO = FI.get("curva_oficial"); sg = FI.get("sesgo_cota_imagenes") or {}; nmn = float(cfg.get("nmn_oficial", zFull))
    TP = FI.get("tabla_propia") if (cfg.get("curva_oficial") or {}).get("propia") else None
    if TP and F.get("tabla_texto"):                       # tabla propia hecha de otra manera (Belesar: anclada en datos oficiales sueltos): el párrafo va entero en la ficha
        txt_cota = F["tabla_texto"].rstrip() + " "
    elif TP:
        # Embalse que el IGN trae aplanado a su nivel de lleno y sin tabla oficial publicada: la tabla de cota y volumen se hace aquí
        # (lib/tabla_propia.py) y se dice cómo y con qué se ha contrastado. F["tabla_contraste"] añade lo que se haya podido comparar por fuera.
        txt_cota = (f"De este embalse no he encontrado publicada la tabla oficial de cota y volumen, así que está hecha aquí: parte del lleno ({es(zFull, 1)} m y su contorno, "
            f"{es(TP['A_full_ha'], 0)} ha) y va restando hacia abajo, volumen a volumen, la superficie de agua que se ve en las imágenes. "
            f"Está contrastada con el relieve de radar Copernicus (30 m), que pilló el embalse a medio llenar y vio en seco parte de las orillas: la orilla de {TP['pares']} imágenes, medida sobre ese relieve, "
            f"queda a {es(TP['desv'], 1)} m de media de la cota que da la tabla (entre {es(TP['v_pares'][0], 0)} y {es(TP['v_pares'][1], 0)} hm³). "
            + (F.get("tabla_contraste", "") + " " if F.get("tabla_contraste") else "")
            + "Es una tabla aproximada: las cotas que enseña la app pueden irse medio metro de las que mide la presa, y algo más con el embalse muy bajo. ")
    elif CO:
        fuente_co = CO["fuente"].split(",")[0]
        txt_cota = (f"La altura del agua de cada imagen sale de la tabla oficial de cota y volumen del embalse ({fuente_co}): con el volumen del boletín de esa semana, la tabla da la cota. "
            + (f"Medidas sobre el láser, las orillas de las imágenes quedaban de media {es(abs(sg.get('s2', 0)), 1)} m (Sentinel) y {es(abs(sg.get('landsat', 0)), 1)} m (Landsat) por debajo de esa cota; ese desfase está descontado. "
               if sg and max(abs(v) for v in sg.values()) >= 0.1 else "")
            + (f"En esa tabla, los {es(cap, 0)} hm³ que el boletín da como 100 % caen a la cota {es(zFull, 1)} m, no a los {es(nmn, 0)} m del nivel máximo normal: el mapa toma {es(zFull, 1)} m como lleno. " if abs(zFull - nmn) >= 0.3 else ""))
    else:
        txt_cota = ("De este embalse no tengo la curva oficial de cota y volumen, así que la cota de cada orilla sale del propio mapa: por encima del agua del día del vuelo, de la curva del láser; "
                    "por debajo, de sumar nivel a nivel la superficie de agua que se ve en las imágenes. ")
        coh_ = FI.get("coherencia") or {}
        if coh_.get("z_min_antes") is not None:                             # fondo.py rehízo la curva de debajo del agua del vuelo con la superficie de las celdas (Cenajo)
            txt_cota += (f"Esa suma se queda corta, porque las orillas de las imágenes encierran algo menos de agua de la que hay (con ella, el fondo del mapa guardaba un "
                         f"{es(abs(coh_['razon'] - 1) * 100, 0)} % {'más' if coh_['razon'] > 1 else 'menos'} de agua que el boletín entre el nivel más bajo y el del día del vuelo): "
                         f"la curva de esa parte está rehecha con la superficie del propio fondo hasta que los dos cuadran, y el nivel más bajo queda {es(abs(coh_['z_min'] - coh_['z_min_antes']), 1)} m "
                         f"más {'arriba' if coh_['z_min'] > coh_['z_min_antes'] else 'abajo'} que sin ese ajuste. ")
        pu_ = float((FI.get("zV") or {}).get("pend_usada") or 1.0)
        if abs(pu_ - 1) >= 0.03:                                            # el boletín no crece como el relieve: se dice, porque explica la diferencia de volumen
            zp_ = [q_[1] for q_ in FI["zV"].get("pares", []) if q_[1] >= FI["zV"]["z_w"] + 0.2]
            txt_cota += (f"Donde hay láser y la orilla de {len(zp_)} imágenes cae encima (entre las cotas {es(min(zp_) + off, 0)} y {es(max(zp_) + off, 0)}), el volumen que da el boletín crece un "
                         f"{es(abs(1 - pu_) * 100, 0)} % más {'despacio' if pu_ < 1 else 'deprisa'} que el que sale del relieve, lo mismo con un satélite que con el otro: la tabla de la presa, que es de donde sale el boletín, "
                         f"da {'menos' if pu_ < 1 else 'más'} superficie que el láser (pasa en tablas hechas con los planos de cuando se construyó la presa). La curva de la app sigue a las imágenes, "
                         f"para que la orilla de cada volumen quede donde se ve, y por eso el mapa guarda {'algo más' if pu_ < 1 else 'algo menos'} de agua que la capacidad oficial. ")
            hipso["pend"] = round(pu_, 3); hipso["v0"] = round(float(FI["zV"]["V0"]), 1)   # lo usa p/val_nuevo.py: desde ese volumen el mapa se aparta de la curva lo que dice la pendiente
    lf = float(FI.get("laser_falso_ha") or 0)
    txt_falso = (f"En {es(lf, 0)} ha el relieve del IGN daba tierra donde las imágenes ven agua con el embalse varios metros más bajo (rellenos del modelo junto al agua del día del vuelo y en las costuras entre vuelos): ahí manda el satélite. " if lf >= 1 else "")
    RI = FI.get("rio") or {}
    if RI.get("medidos"):                                                  # con un solo tramo, o con los dos extremos iguales al redondear, la frase va en singular y sin rango
        n_ = int(RI["medidos"]); k0, k1 = es(RI["km"][0], 0), es(RI["km"][1], 0); c0, c1 = es(RI["cotas"][0] + off, 0), es(RI["cotas"][1] + off, 0)
        txt_cola = (f"En las colas donde se ha podido medir ({n_} {'tramo' if n_ == 1 else 'tramos'} de río o de arroyo, a {'unos ' + k0 if k0 == k1 else 'entre ' + k0 + ' y ' + k1} km de la presa) "
                    "el agua corre por encima del embalse hasta que este llega: el agua del río no se cuenta como embalse, y el cauce queda a la cota "
                    f"a la que las imágenes ven llegar el embalse a {'ese tramo' if n_ == 1 else 'cada tramo'} ({'unos ' + c0 if c0 == c1 else 'de ' + c0 + ' a ' + c1} m), no más abajo. ")
    else:
        txt_cola = ""
    fu = {}
    SC = FI.get("sat_vs_copernicus") or {}; CR = FI.get("corrimiento") or {}; LI = FI.get("limpieza") or {}
    if q:
        txt_comp = (f"Donde hay láser para comparar, lo sacado por satélite falla {es(q['mae'], 1)} m de media ({es(q['p90'], 1)} m en el peor 10 %)"
                    + (f" y queda {es(abs(q['sesgo']), 1)} m {'bajo' if q['sesgo'] < 0 else 'alto'}. " if abs(q['sesgo']) >= 0.05 else ", sin irse de media ni hacia arriba ni hacia abajo. "))
    elif SC:
        cr_ = [float(np.median(CR[k]["m"][1:4])) for k in ("Sentinel", "Landsat") if k in CR and CR[k].get("sobre") == "copernicus"]
        txt_comp = ((f"Las celdas a medio mojar cuentan como tierra, y eso deja la orilla de las imágenes más alta de lo que está: medido contra el radar, {es(cr_[0], 1)} m en Sentinel"
                     + (f" y {es(cr_[1], 1)} m en Landsat" if len(cr_) > 1 else "") + "; está descontado. " if cr_ else "")
                    + f"Donde el radar vio el terreno en seco ({es(SC['n'] * cell * cell / 1e4, 0)} ha), lo sacado por satélite se separa de él {es(SC['mae'], 1)} m de media ({es(SC['p90'], 1)} m en el peor 10 %); "
                      "el radar, por su cuenta, ya falla 1,3 m frente al láser en la tierra de alrededor. ")
    else:
        txt_comp = ""
    nl_ = sum(int(v_.get("tocadas", 0)) for v_ in LI.values())
    txt_limpia = (f"En {nl_} de las imágenes había zonas que daban por seco lo que con menos embalse está mojado (niebla, brillo del sol, verdín o plantas flotantes): esas zonas no cuentan en su imagen. "
                  if nl_ >= 0.25 * max(1, sum(int(v_.get("escenas", 0)) for v_ in LI.values())) else "")
    if cfg.get("aplanado"):
        ini_ = (f"El relieve del IGN trae este embalse aplanado a su nivel de lleno ({es(zFull + off, 1)} m): del láser solo salen el contorno a embalse lleno y el {es(pl, 1) if pl < 2 else round(pl)} % del vaso. "
                f"Lo demás que alguna vez se ha visto en seco (el {round(ps)} %) sale de las orillas de ")
    else:
        ini_ = f"El {round(pl)} % del vaso está medido con el modelo láser del IGN de 5 m (margen de medio metro){vuelo} y alguna vez se ha visto en seco (el {round(ps)} %) sale de las orillas de "
    fu["fondo"] = (ini_ +
        f"{nS + nL} imágenes de satélite ({nS} de Sentinel‑2 desde {FI['fechas']['s2'][0][:4]} y {nL} de Landsat desde {FI['fechas']['landsat'][0][:4]}): cada imagen da la orilla de un nivel, "
        f"y el {F.get('boletin', 'boletín del Ministerio')} dice cuánta agua había esa semana. " + txt_cota
        + txt_comp
        + (f"Lleno son {es(zFull + off, 1)} m oficiales y cae a {es(zFull, 1)} m en las alturas del IGN ({cfg.get('lleno_por') or f"sale de medir sobre el láser la orilla de {FI['zV']['n']} imágenes y ponerles el volumen oficial de su día"}): "
           f"las cotas que enseña la app son las oficiales, {es(abs(off), 1)} m por {'encima' if off > 0 else 'debajo'} de las del relieve. " if abs(off) > 0.05 else "")
        + txt_limpia + txt_falso + txt_cola
        + f"Comprobación con el mapa terminado: el volumen a lleno sale en {es(A['vol_mapa'], 0)} hm³ frente a los {es(cap, 0)} oficiales"
        + (f". A niveles intermedios el mapa y {'la tabla' if TP else 'la tabla oficial' if CO else 'la curva de volumen'} no casan igual de bien: a igual volumen, sus cotas se separan {es(hipso['dz'], 1)} m de media y hasta {es(hipso['dzmax'], 1)} m en el peor nivel. "
           if hipso["dzmax"] >= 0.5 else ". ")
        + (f"El mapa va en celdas de {cell} m (los embalses pequeños, de 10 m): lo que mida menos que eso no sale. " if cell > 10 else "")
        + (f"Punto a punto, lo medido por satélite tiene aquí un margen de {cfg['margen_sat']}, más que en otros embalses: {cfg.get('margen_sat_por', 'las orillas son muy pendientes y un punto de imagen abarca varios metros de desnivel')}. Lo del láser, medio metro."
           if cfg.get("margen_sat") else       # "margen_sat" de marco.json: embalses encajados (Las Portas), donde el fallo medido contra el láser pasa de 2 m
           "Punto a punto, lo medido por satélite tiene aquí un margen de 2 m, más que en los embalses con láser." if cfg.get("aplanado") else
           "Punto a punto, lo medido por satélite tiene un margen de 1 a 2 m; lo del láser, medio metro."))
    # imágenes con el embalse claramente por debajo del nivel más bajo que se usa (el quinto más bajo; con curva oficial, el segundo):
    # si las hay, se dice, porque son muy pocas para medir con ellas
    bajas = []
    for t_ in ("s2", "landsat"):
        if os.path.exists(d0 + f"mat_{t_}.npz"):
            zz_ = np.load(d0 + f"mat_{t_}.npz", allow_pickle=True)
            bajas += [(float(v_), str(f_)[:4]) for v_, f_ in zip(zz_["vs"], zz_["fs"]) if v_ < A["v_min"] * 0.97 - 0.5]      # un 3 % menos de agua, por lo menos
    if bajas:
        an_ = sorted({b_[1] for b_ in bajas}); vb_ = min(b_[0] for b_ in bajas)
        co_ = (json.load(open("bd/curvas_oficiales.json")).get(ide) or {}).get("puntos") if os.path.exists("bd/curvas_oficiales.json") else None
        hasta_ = (f"hasta la cota {es(float(np.interp(vb_, [p_[1] for p_ in co_], [p_[0] for p_ in co_])), 1)} m" if co_ else f"hasta quedarse en {es(vb_, 0)} hm³")
        txt_bajo = (f"el embalse solo ha bajado en {len(bajas)} de las imágenes (en {' y '.join([', '.join(an_[:-1]), an_[-1]]) if len(an_) > 1 else an_[0]}, {hasta_}): "
                    "son muy pocas para medir con ellas, así que las formas del fondo ahí no están medidas. ")
    else:
        txt_bajo = "ni las imágenes ni los vuelos llegan a enseñar el fondo en seco: sus formas ahí no están medidas. "
    log("imágenes por debajo del nivel mínimo usado:", sorted(bajas))
    fu["hondo"] = (f"Por debajo de la cota {of(A['z_min'])} m (el {round(100 * hondo_ha / ha)} % del vaso) " + txt_bajo
        + (f"El mapa sigue ahí el cauce del {F.get('rio', 'río')} tal como se ve en la foto aérea de 1956, de antes de la presa ({es(A['cauce56']['largo_km'], 1)} km de río), y le da al valle el agua que falta "
           f"({es(A['v_min'], 0)} hm³), con lo más hondo junto a la presa, a la cota {of(A['z_presa'])} m, la del cauce. " if "cauce56" in A else
           f"El mapa reparte ahí el agua que falta ({es(A['v_min'], 0)} hm³) por el eje del valle, con lo más hondo junto a la presa, a la cota {of(A['z_presa'])} m, la del cauce. ")
        + ((f"Aquí lo estimado va sujeto además a las cotas que rotula el mapa de antes del embalse ({sum(1 for q_ in A['cotas_mapa']['puntos'] if q_['estimado'])} puntos), y con ellas guarda "
            f"{es(A['valle']['vol_final'], 0)} hm³ de esos {es(A['v_min'], 0)}: la profundidad máxima es la oficial, pero el volumen de esa zona queda corto. "
            "El sitio exacto de cada hoyo o escalón ahí abajo es una estimación, y va rayada. ")
           if A.get("cotas_mapa") and abs(A["valle"].get("vol_final", A["v_min"]) - A["v_min"]) > 0.08 * A["v_min"] else
           # el valle no llega a guardar el agua oficial ni con el suelo más ancho que admite el ajuste (Santa Teresa: 76 de 83 hm³): se dice
           (f"Ni con el suelo más ancho que admite el método cabe toda: el valle estimado guarda {es(A['valle']['vol_final'], 0)} hm³ de esos {es(A['v_min'], 0)}. "
            f"La profundidad máxima es la oficial, pero el volumen de esa zona queda un {round(100 * (1 - A['valle']['vol_final'] / A['v_min']))} % corto. "
            "El sitio exacto de cada hoyo o escalón ahí abajo es una estimación, y va rayada. ")
           if A["valle"].get("vol_final", A["v_min"]) < 0.95 * A["v_min"] else
           "Así el volumen y la profundidad máxima de esa zona son los oficiales, pero el sitio exacto de cada hoyo o escalón ahí abajo es una estimación, y va rayada. ")
        + f"Los brazos y recodos que el día del vuelo tenían menos de 120 m de agua de orilla a orilla ({es(A['brazos']['ha'], 0)} ha corregidas) van estimados con la pendiente de su orilla: "
          "ahí el satélite no distingue bien la orilla y suele dar el fondo más alto de lo que está.")
    if F.get("nota_fondo"):                                                # aviso propio del embalse (un azud en la cola, una obra que cambia el agua…): va detrás, en el mismo párrafo
        fu["hondo"] += " " + F["nota_fondo"]
    fu["cauces"] = ("Los cauces siguen la línea más honda de cada valle, desde donde entra cada río o arroyo hasta la presa. Donde hay láser, sobre el relieve medido; en lo que el láser no vio se apoyan en el "
        "modelo por satélite. " + ("En la parte estimada del fondo (la rayada) el río principal va por donde se le ve en la foto aérea de 1956; los demás cauces ahí van a trazos, porque no se sabe por dónde iban."
        if "cauce56" in A else "En la parte estimada del fondo (la rayada) no se sabe por dónde iba el río: ahí el cauce no se dibuja, o va a trazos donde el valle es tan estrecho que no puede ir lejos."))
    fu["foto"] = (f"La foto es el vuelo del PNOA de {anio}. El nivel de ese día no se saca bien de la foto sola; según el boletín, ese año el embalse estuvo entre el {rg[0]} y el {rg[1]} %." if FO.get("acot") else
        f"La foto es el vuelo del PNOA de {anio}, hecho con el embalse {como}, hacia el {round(pf_)} %: se ve en seco el fondo entre ese nivel y lleno.")
    fu["nivel"] = (f"Nivel: {F.get('boletin', 'boletín hidrológico semanal del Ministerio')}, un dato por semana y en hm³ enteros. La cota sale de pasar ese volumen por " + ("la tabla de cota y volumen hecha aquí, que no es la oficial (no la he encontrado publicada); no es una lectura de la escala del día." if TP else "la tabla oficial de cota y volumen del embalse; no es una lectura de la escala del día." if CO else "la curva del mapa; no es la cota oficial del día."))
    pois = [{k: v for k, v in p.items() if not k.startswith("_")} for p in Cj["pois"]]
    lo, la = M.lonlat([0, W, 0, W], [0, 0, H, H]); cl, ca_ = M.lonlat(W / 2, H / 2)
    D = dict(id=ide, nombre=F["nombre"], W=W, H=H, cell=cell, e0=e0, n1=n1, corners=[[round(float(a), 6), round(float(b), 6)] for a, b in zip(lo, la)], cap=cap if cap % 1 else int(cap),
             curve=dict(V=[round(float(v), 2) for v in Vc], z=[round(float(z), 3) for z in zc]), humps=Cj["humps"], presa=cfg.get("presa_marca") or A["presa_celda"], hoy=hoy, pois=pois, lines=Cj["lines"], tiles=tiles,
             off=off, zFull=zFull, zPozo=round(float(A["z_min"]), 2), zBase=cfg["zBase"], zEsc=cfg["zEsc"], z3=cfg["z3"], pesc=5, tesc=20, vias=Cj["vias"], accesos=Cj["accesos"], parking=Cj["parking"],
             parque=[], normas=F["normas"], lidar=dict(vuelo=None, res=5, t="del IGN, con el modelo de 5 m"), entradas=[], rutas=[], resaltes=[], curvas=B["curvas"], hist=hist,
             veg=dict(pts=[], fuente="Mapa LiDAR del IGN, primera cobertura", n=None, ha=0, pend=True), nombres=Cj["nombres"], centro=[round(float(ca_), 4), round(float(cl), 4)], lugar=F["lugar"], alt=F["alt"],
             zonas=F["zonas"], pk=0.1364, marco=B["marco"], pf=cfg.get("pf", 5), banda=B.get("banda", cfg.get("banda", 5)), um=[22, 44], xk=1.15, cauces=Cj["cauces"], bases=bases, basesTit=basesTit,
             fuentes=fu, niv=niv, caucesE=1, presaR=F.get("presaR", 200), margen=cfg.get("margen_sat", "1 a 2 m"),
             est=dict(cauce=round(float(A["z_presa"]), 2), pct=round(pe_), hondo=r1(A["z_min"] - A["z_fondo"]), vol=r1(A["v_min"])),
             foto=foto, margenLas="medio metro", vuelos=vuelos, hipso=hipso, brazos=dict(ha=r1(A["brazos"]["ha_miradas"]), est=r1(A["brazos"]["ha"])))
    if F.get("presaQ"):                                                   # qué se prohíbe dentro del círculo de la presa, si no es navegar
        D["presaQ"] = F["presaQ"]
    if F.get("antes") is not None:                                        # qué se ve al vaciar por debajo del nivel de la foto reciente: [foto, cota, nivel de la foto reciente]
        D["antes"] = F["antes"]                                           # (se decide mirando p/antes_hojas.py; sin el campo, la app pone el relieve del fondo)
    for k in ("resaltes", "veg", "estr"):                                 # lo que añaden otros pasos (monta_e) no se pisa
        if os.path.exists(o0 + "datos.json"):
            ant = json.load(open(o0 + "datos.json"))
            if k in ant and ant[k] and not (k == "veg" and ant[k].get("pend")):
                D[k] = ant[k]
    json.dump(D, open(o0 + "datos.json", "w"), ensure_ascii=False, separators=(",", ":"))
    log("datos.json", os.path.getsize(o0 + "datos.json"), "bytes;", {k: len(v["tiles"]) for k, v in tiles.items()}, "vuelos", vuelos)
    log("foto", foto, "| hoy", hoy, "| hist", {k: hist[k] for k in ("desde", "hasta", "bajada", "mesMax", "mesMin")})
    # ---- lo que va a la app
    fn = sum(len(v["tiles"]) for v in tiles.values() if v.get("wms") and v.get("off"))
    emb = dict(id=ide, plano=True, nombre=F["nombre"], base=BASE_DATOS + ide + "/", lat=D["centro"][0], lon=D["centro"][1], lugar=F["lugar"][:-1] + ", España)" if F["lugar"].endswith(")") else F["lugar"] + ", España",
               alt=F["alt"], donde=F["donde"], ca=F["ca"], ch=F["ch"], nv=F["nv"])
    if F.get("caN"):
        emb["caN"] = F["caN"]
    if F.get("nav") is False:
        emb["nav"] = False
    lista = dict(hoy=dict(pct=hoy["pct"], bajo=r1(zFull - cota_pct(hoy["pct"])), f=hoy["fecha"], hm3=hoy["hm3"]), cap=D["cap"], bj=[r1(zFull - cota_pct(p)) + 0.0 for p in range(0, 101, 5)],
                 niv=niv[-56:], med=hist["med"], p10=hist["p10"], p90=hist["p90"], fn=fn)
    json.dump(dict(emb=emb, lista=lista, hist=hist_app(mm), mapa={"bol": list(cfg["clave"])}), open(o0 + "alta.json", "w"), ensure_ascii=False, indent=1)
    if not os.path.exists(o0 + "veg.png"):
        Image.new("RGBA", (W, H), (0, 0, 0, 0)).save(o0 + "veg.png")

# ================================================================= MINIATURA
if "mini" in pasos:
    ys, xs = np.nonzero(vaso); cx, cy = (xs.min() + xs.max() + 1) / 2, (ys.min() + ys.max() + 1) / 2
    lado = min(max(xs.max() - xs.min(), ys.max() - ys.min()) * 1.11, min(W, H)); x0 = min(max(0, cx - lado / 2), W - lado); y0 = min(max(0, cy - lado / 2), H - lado)
    f = Image.open(o0 + "f2021.jpg").convert("RGB"); k = f.width / W
    caja = tuple(int(round(v * k)) for v in (x0, y0, x0 + lado, y0 + lado)); n = 720
    f = np.asarray(f.crop(caja).resize((n, n), Image.LANCZOS)).astype(np.float32)
    prof = np.where(vaso & np.isfinite(T), zFull - T, np.nan).astype(np.float32); pm = float(np.nanpercentile(prof, 99.5))
    c0 = tuple(int(round(v)) for v in (x0, y0, x0 + lado, y0 + lado))
    pr = np.asarray(Image.fromarray(np.nan_to_num(prof, nan=-1.0)).crop(c0).resize((n, n), Image.BILINEAR)); ag = np.asarray(Image.fromarray(vaso).crop(c0).resize((n, n), Image.NEAREST))
    t = np.clip(pr / pm, 0, 1)[..., None] ** 0.8; col = np.array([92, 172, 206], np.float32) * (1 - t) + np.array([24, 100, 172], np.float32) * t
    sal = np.where(ag[..., None], col, f).clip(0, 255).astype(np.uint8)
    Image.fromarray(sal).resize((360, 360), Image.LANCZOS).save(o0 + "mini.jpg", "JPEG", quality=80, optimize=True)
    log("mini.jpg", os.path.getsize(o0 + "mini.jpg"), "bytes; recorte", c0)

# ================================================================= PAQUETE DE TESELAS Y CAPAS (sol, temp, curvas)
if "paq" in pasos:
    raiz = o0 + "paq/"; L = sorted(os.path.relpath(os.path.join(r, x), raiz).replace(os.sep, "/") for r, _, fs in os.walk(raiz) for x in fs)
    for x in os.listdir(o0):
        if x.startswith("paq") and x.endswith(".bin"):
            os.remove(o0 + x)
    partes = [bytearray()]; idx = {}
    for x in L:
        t = open(raiz + x, "rb").read()
        if len(partes[-1]) >= 3_000_000:
            partes.append(bytearray())
        idx[x] = [len(partes) - 1, len(partes[-1]), len(t)]; partes[-1] += t
    nom = [f"paq{i}.bin" for i in range(len(partes))]
    for x, t in zip(nom, partes):
        open(o0 + x, "wb").write(bytes(t))
    json.dump(dict(partes=nom, a=idx), open(o0 + "paq.json", "w"), ensure_ascii=False, separators=(",", ":"))
    log("paquete:", len(L), "archivos en", len(partes), "partes,", sum(len(p) for p in partes), "bytes")

# ================================================================= LISTA DE ARCHIVOS
if "lista" in pasos:
    fuera = {"archivos.json", "alta.json", "mini.jpg", "alt.png"}
    L = sorted(x for x in os.listdir(o0) if os.path.isfile(o0 + x) and x not in fuera and not x.startswith("."))
    t, h = [], []
    for x in L:
        c = open(o0 + x, "rb").read(); t.append(len(c)); h.append(hashlib.sha1(c).hexdigest()[:8])
    v = hashlib.sha1("".join(h).encode()).hexdigest()[:10]
    json.dump(dict(v=v, archivos=L, t=t, h=h, extra=[], te=[], he=[]), open(o0 + "archivos.json", "w"), ensure_ascii=False, separators=(",", ":"))
    al = json.load(open(o0 + "alta.json")); c = open(o0 + "alt.png", "rb").read()
    al["lista"].update(v=v, n=len(L), mb=round(sum(t) / 1e6, 1), fmb=round(al["lista"]["fn"] * 83 / 1000, 1)); al["alt"] = [hashlib.sha1(c).hexdigest()[:10], len(c)]
    al["lista"] = {k: al["lista"][k] for k in ("v", "n", "mb", "fn", "fmb", "hoy", "cap", "bj", "niv", "med", "p10", "p90")}
    json.dump(al, open(o0 + "alta.json", "w"), ensure_ascii=False, indent=1)
    log("archivos.json:", v, len(L), "archivos,", round(sum(t) / 1e6, 1), "MB;", " ".join(f"{x}:{n // 1024}K" for x, n in zip(L, t)))
