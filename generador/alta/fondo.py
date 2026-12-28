"""Fondo de un embalse nuevo: láser del IGN por encima del agua del día del vuelo y orillas de satélite por debajo.
Uso: python3 fondo.py <id>   (lee dat/<id>/: marco.json, z<celda>.npy, agua_vuelo.npy, roi.npy, s2.log, landsat.log, sat/)"""
import sys, json, time, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import esc, umbral as U, fondosat as F
from scipy import ndimage as nd

ide = sys.argv[1]; d0 = f"dat/{ide}/"
cfg = json.load(open(d0 + "marco.json")); e0, n1, W, H, cell = cfg["marco"]
zl_m = np.load(d0 + f"z{cell}.npy"); agua_v = np.load(d0 + "agua_vuelo.npy"); roi = np.load(d0 + "roi.npy")
n = int(roi.sum()); fd, fv, ft = esc.serie(tuple(cfg["clave"])); cap = float(cfg["cap"])
INFO = {}
def log(*a):
    print(*a, flush=True)

vmax = np.load(d0 + 'vaso_max.npy')[roi]                                   # el vaso (sin lo que queda aguas abajo de la presa)
zl = np.where(agua_v[roi] | ~vmax, np.nan, zl_m[roi]).astype(np.float32)      # láser válido: dentro del vaso y fuera del agua del día del vuelo
pot = agua_v[roi] | (vmax & (zl_m[roi] < float(cfg.get('nmn_oficial', 1e9)) + 1.5))          # celdas que pueden llegar a mojarse
def matriz(tipo):
    cache = d0 + f"mat_{tipo}.npz"
    if os.path.exists(cache) and os.path.getmtime(cache) > max(os.path.getmtime(d0 + tipo + ".log"), os.path.getmtime(d0 + "agua_vuelo.npy")):
        c = np.load(cache, allow_pickle=True); m = int(c["m"])
        return np.unpackbits(c["A"], axis=1)[:, :m].astype(bool), np.unpackbits(c["V"], axis=1)[:, :m].astype(bool), c["vs"], list(c["fs"])
    A, V, vs, fs = matriz0(tipo)
    np.savez(cache, A=np.packbits(A, axis=1), V=np.packbits(V, axis=1), vs=vs, fs=np.array(fs), m=A.shape[1])
    return A, V, vs, fs

def matriz0(tipo):
    E = [json.loads(l) for l in open(d0 + tipo + ".log") if l.strip()]
    # las escenas Landsat de categoría T2 no están bien colocadas (pueden ir desplazadas cientos de metros): fuera
    E = [e for e in E if e.get("ok") and e["nul"] < 0.25 and not str(e.get("id", "")).endswith("_T2")]
    S = []
    for e in E:
        v = esc.vol(e["f"], fd, fv)
        if v is not None and v > 0:
            S.append((e, v))
    A = np.zeros((len(S), n), bool); V = np.zeros((len(S), n), bool)
    for i, (e, v) in enumerate(S):
        A[i], V[i] = esc.lee(ide, e, n)
    vs = np.array([v for e, v in S]); fs = np.array([e["f"] for e, v in S])
    # criba: la superficie de agua de cada escena tiene que casar con la de las demás a su mismo volumen
    cub = V[:, pot].mean(1); ha = (A & V)[:, pot].sum(1) / np.maximum(cub, .01)
    ok = cub > 0.9
    for _ in range(3):
        o = np.argsort(vs[ok]); fit = F.isotonica(nd.median_filter(ha[ok][o], 7, mode="nearest"))
        esp = np.interp(vs, vs[ok][o], fit)
        nuevo = (cub > 0.9) & (np.abs(ha - esp) <= 0.12 * esp + 150)
        if (nuevo == ok).all():
            break
        ok = nuevo
    log(f"   criba por superficie: quedan {int(ok.sum())} de {len(S)}")
    return A[ok], V[ok], vs[ok], list(fs[ok])

def solo_embalse(A, V, radio):
    """El agua que en una imagen no está unida a la masa principal del embalse (pozas del río aguas arriba de la cola, charcas que
    retiene un dique, barro) no dice nada del nivel del embalse: esas celdas se dan por no vistas en esa imagen. Si se contaran como
    mojadas, saldrían hoyos de decenas de metros en las colas. Se unen huecos de hasta 2 x radio celdas (tableros de puentes,
    estrechos que el píxel no resuelve) y lo tapado por nubes une también (no se sabe)."""
    ys, xs = np.nonzero(roi); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    r = roi[y0:y1, x0:x1]; est = np.ones((3, 3), bool); quita = np.zeros(len(A), np.int64)
    a = np.zeros(r.shape, bool); u = np.zeros(r.shape, bool)
    sup = np.zeros((len(A), 3))                              # de cada escena: parte vista del vaso, ha de agua unida y ha de agua en total (dentro del vaso)
    for i in range(len(A)):
        a[r] = A[i] & V[i]; u[r] = ~V[i]
        sup[i, 0] = V[i][pot].mean(); sup[i, 2] = (A[i] & V[i] & pot).sum()
        lab, nl = nd.label(nd.binary_dilation(a, est, iterations=radio) | u, est)
        cnt = np.bincount(lab[a], minlength=nl + 1); cnt[0] = 0
        suelta = a & (lab != cnt.argmax())
        quita[i] = suelta.sum()
        V[i, suelta[r]] = False
        sup[i, 1] = (A[i] & V[i] & pot).sum()
    sup[:, 1:] *= cell * cell / 1e4
    return quita, sup

R = {}; INFO["agua_suelta_ha"] = {}; SUP = []
for tipo in ("s2", "landsat"):
    if not os.path.exists(d0 + tipo + ".log"):
        continue
    t = time.time(); A, V, vs, fs = matriz(tipo)
    log(f"== {tipo}: {len(vs)} escenas, de {vs.min():.0f} a {vs.max():.0f} hm3")
    q, sup = solo_embalse(A, V, 2 if tipo == "s2" else 3); q = q * cell * cell / 1e4
    # una imagen con mucha agua suelta tiene la masa principal partida (brillo del sol, sombras de nubes sin marcar): no es de fiar entera
    mala = q > 150 + 0.03 * sup[:, 2]
    if mala.any():
        log(f"   fuera {int(mala.sum())} escenas con la masa de agua partida: " + ", ".join(f"{f} ({a:.0f} ha sueltas)" for f, a in zip(np.array(fs)[mala], q[mala])))
        A, V, vs, fs, q, sup = A[~mala], V[~mala], vs[~mala], list(np.array(fs)[~mala]), q[~mala], sup[~mala]
    SUP.append(np.column_stack([vs, sup]))
    INFO["agua_suelta_ha"][tipo] = dict(media=float(q.mean()), max=float(q.max()))
    log(f"   agua no unida al embalse (no se cuenta): media {q.mean():.0f} ha por escena, máximo {q.max():.0f} ha; {round(time.time() - t)} s")
    r = F.volumen_celda(A, V, vs, log=log)
    r.update(A=A, V=V, f=fs, n=len(r["usadas"]), vol0=vs)
    R[tipo] = r; log(f"   {round(time.time() - t)} s")

# cota del agua de cada escena medida sobre el láser, y curva del láser: la forma sale de sus superficies (hipsometría) y solo se ancla con las escenas
base = "s2" if "s2" in R else "landsat"
zlv = np.where(zl >= float(cfg["z_agua_vuelo"]), zl, np.nan)
pares = {}
for tipo in R:                                                            # todas las escenas de cada satélite, con su volumen del boletín
    try:
        a, b, _ = F.mide_zV(np.arange(len(R[tipo]["vol0"])), R[tipo]["vol0"], R[tipo]["A"], R[tipo]["V"], zlv, log=lambda *x: None)
        pares[tipo] = (a, b); log(f"   {tipo}: {len(a)} niveles medidos sobre el láser, de {b[0]:.1f} a {b[-1]:.1f} m")
    except RuntimeError as ex:
        log(f"   {tipo}: {ex}")
vu = np.concatenate([pares[t][0] for t in pares]); zu = np.concatenate([pares[t][1] for t in pares])
z_w = float(cfg["z_agua_vuelo"])                                        # cota del agua del día del vuelo (donde empieza el láser)
zg = np.arange(z_w, float(np.nanpercentile(zl, 99.9)), 0.02)
zs_ord = np.sort(zl[np.isfinite(zl)])
Ag = (int(agua_v[roi].sum()) + np.searchsorted(zs_ord, zg, side="right")) * cell * cell / 1e6      # km2 a cada cota
Vrel = np.concatenate([[0], np.cumsum((Ag[1:] + Ag[:-1]) / 2 * np.diff(zg))])                     # hm3 por encima del agua del vuelo
resid = vu - np.interp(zu, zg, Vrel)
V0 = float(np.median(resid))                                             # volumen oficial con el agua a la cota del vuelo
if "zfull_ign" in cfg:                                                   # si se sabe a qué altura del IGN queda el nivel de lleno oficial, la curva se ata ahí
    V0a = cap - float(np.interp(cfg["zfull_ign"], zg, Vrel))
    log(f"curva atada a lleno ({cap:.0f} hm3 a {cfg['zfull_ign']:.2f} m del IGN): el agua del vuelo queda en {V0a:.0f} hm3; con las escenas salía {V0:.0f} ({(V0a - V0) / Ag[0]:+.2f} m)")
    INFO["V0_escenas"] = V0; V0 = V0a
log(f"agua del día del vuelo: cota {z_w:.2f} m = {V0:.0f} hm3; las {len(vu)} escenas se apartan de la curva del láser {np.std(resid - V0):.0f} hm3 de desvío típico "
    f"({np.std(resid - V0) / (Ag.mean()):.2f} m); pendiente oficial/láser {np.polyfit(np.interp(zu, zg, Vrel), vu, 1)[0]:.3f}")
INFO["zV"] = dict(sensores={t: int(len(pares[t][0])) for t in pares}, n=int(len(vu)), z_w=z_w, V0=V0, desv_hm3=float(np.std(resid - V0)), pend=float(np.polyfit(np.interp(zu, zg, Vrel), vu, 1)[0]))
vu, zu = V0 + Vrel[::10], zg[::10]                                         # la curva medida pasa a ser la del láser
# volumen de mojado de cada celda: de cada satélite se sabe entre qué dos orillas queda (lo, hi). Se toma Sentinel (píxel de 10 m)
# salvo donde sus orillas dejan un hueco ancho y las de Landsat (30 m, desde 1990) lo estrechan.
def valido(r):
    # la celda tiene que quedar seca al menos en dos de las imágenes más bajas (y mojada en dos de las más altas): con una sola, una imagen
    # mal clasificada en el extremo cambiaría miles de celdas
    return (r["k"] >= 2) & (r["k"] <= r["n"] - 2) & (r["nn"] >= 8)
ref = R["landsat"] if "landsat" in R else R[base]
vo = np.sort(ref["vc"][valido(ref)]); n0 = int((agua_v[roi] & (ref["k"] == 0)).sum())
km2 = lambda v: np.maximum((np.searchsorted(vo, v, side="right") + n0) * cell * cell / 1e6, 0.5)        # superficie aproximada a cada volumen
ancho = {t: np.where(valido(R[t]), (R[t]["hi"] - R[t]["lo"]) / km2(R[t]["vc"]), np.inf) for t in R}         # hueco entre orillas, en metros
vc = np.full(n, np.nan, np.float32); fuente = np.zeros(n, np.uint8); an = np.full(n, np.inf, np.float32)   # fuente: 0 nada, 1 Sentinel, 2 Landsat, 3 siempre mojada
if "landsat" in R:
    m = valido(R["landsat"]); vc[m] = R["landsat"]["vc"][m]; fuente[m] = 2; an[m] = ancho["landsat"][m]
if "s2" in R:
    m = valido(R["s2"]) & ((fuente == 0) | (ancho["s2"] <= np.maximum(0.6, 1.5 * an)))
    vc[m] = R["s2"]["vc"][m]; fuente[m] = 1; an[m] = ancho["s2"][m]
bajo = "landsat" if "landsat" in R and R["landsat"]["vs"].min() < R.get("s2", R["landsat"])["vs"].min() else base      # el sensor que llega más abajo
vsb = np.sort(R[bajo]["vs"]); v_piso = float(vsb[min(4, len(vsb) - 1)])                 # por debajo del quinto nivel más bajo no hay con qué comparar
siempre = agua_v[roi] & ((R[bajo]["k"] == 0) | (np.nan_to_num(vc, nan=1e9) <= v_piso))
vc[siempre] = np.nan; fuente[siempre] = 3
v_min = v_piso
vt = np.linspace(v_piso, cap, 3001)
# superficie del embalse a cada volumen, medida en las propias imágenes (las que ven casi todo el vaso): está entre el agua unida a la
# masa principal (le falta el remanso que el píxel no llega a unir) y toda el agua vista (le sobran pozas del río y charcas): punto medio.
S_ = np.vstack(SUP); S_ = S_[S_[:, 1] > 0.97]; S_ = S_[np.argsort(S_[:, 0])]
a_lo = F.isotonica(nd.median_filter(S_[:, 2], 5, mode="nearest")); a_hi = F.isotonica(nd.median_filter(S_[:, 3], 5, mode="nearest"))
def area_esc(v, k=0.5):
    return np.interp(v, S_[:, 0], a_lo + k * (a_hi - a_lo)) / 100.0          # km2
zt, area, c = F.tabla_z(vu, zu, np.where(agua_v[roi] | np.isfinite(zl), vc, np.nan), int(siempre.sum()), cell, vt, log=log, area_baja=area_esc)
zt_lo, _, _ = F.tabla_z(vu, zu, np.where(agua_v[roi] | np.isfinite(zl), vc, np.nan), int(siempre.sum()), cell, vt, log=lambda *x: None, area_baja=lambda v: area_esc(v, 0.0))
zt_hi, _, _ = F.tabla_z(vu, zu, np.where(agua_v[roi] | np.isfinite(zl), vc, np.nan), int(siempre.sum()), cell, vt, log=lambda *x: None, area_baja=lambda v: area_esc(v, 1.0))
zt_ce, _, _ = F.tabla_z(vu, zu, np.where(agua_v[roi] | np.isfinite(zl), vc, np.nan), int(siempre.sum()), cell, vt, log=lambda *x: None)
INFO["z_min_margen"] = dict(unida=float(zt_lo[0]), toda=float(zt_hi[0]), por_celdas=float(zt_ce[0]), escenas=int(len(S_)), escenas_bajo_400=int((S_[:, 0] < 400).sum()))
log(f"curva por debajo del agua del vuelo con la superficie medida en {len(S_)} imágenes; la cota más baja ({vt[0]:.0f} hm3) sale {zt[0]:.2f} m "
    f"(entre {zt_lo[0]:.2f} con solo el agua unida y {zt_hi[0]:.2f} con toda; contando celdas, {zt_ce[0]:.2f})")
INFO["c_superficies"] = c
zc = np.interp(vc, vt, zt).astype(np.float32); zc[~np.isfinite(vc)] = np.nan
log("fuente de cada celda del agua del vuelo: " + ", ".join(f"{nom} {int((agua_v[roi] & (fuente == i)).sum() * cell * cell / 1e4)} ha" for i, nom in ((1, "Sentinel"), (2, "Landsat"), (3, "siempre mojada"), (0, "sin dato"))))
def resumen(dz):
    return dict(n=int(dz.size), sesgo=float(dz.mean()), mediana=float(np.median(dz)), mae=float(np.abs(dz).mean()), p90=float(np.percentile(np.abs(dz), 90)))
def txt(q):
    return f"{q['n']} celdas: sesgo {q['sesgo']:+.2f}, mediana {q['mediana']:+.2f}, media del fallo {q['mae']:.2f}, p90 {q['p90']:.2f} m"
if "s2" in R and "landsat" in R:          # los dos satélites sobre las mismas celdas, donde los dos tienen orillas cerca
    m = valido(R["s2"]) & valido(R["landsat"]) & agua_v[roi] & (ancho["s2"] < 0.6) & (ancho["landsat"] < 0.6)
    dz = np.interp(R["landsat"]["vc"][m], vt, zt) - np.interp(R["s2"]["vc"][m], vt, zt)
    INFO["landsat_vs_s2_celdas"] = resumen(dz); log("Landsat frente a Sentinel, bajo el agua del vuelo, " + txt(INFO["landsat_vs_s2_celdas"]))
z_full = float(np.interp(cap, vt, zt)); z_min = float(np.interp(v_min, vt, zt))
log(f"lleno ({cap:.0f} hm3) = {z_full:.2f} m; nivel más bajo visto ({v_min:.0f} hm3) = {z_min:.2f} m; siempre mojadas {siempre.sum() * cell * cell / 1e4:.0f} ha")
# comprobación del satélite contra el láser, donde hay los dos y las orillas están cerca (hueco de menos de 0,6 m)
for nom, m in (("por encima del agua del vuelo", np.isfinite(zl) & np.isfinite(zc) & (an < 0.6) & (zl < z_full - 0.3)),
               ("en la franja de 2 m sobre el agua del vuelo", np.isfinite(zl) & np.isfinite(zc) & (an < 0.6) & (zl > z_w + 0.15) & (zl < z_w + 2))):
    if m.sum() > 500:
        q = resumen(zc[m] - zl[m]); INFO["sat_vs_laser " + nom] = q; log(f"satélite contra láser {nom}, " + txt(q))
        for i, sn in ((1, "Sentinel"), (2, "Landsat")):
            if (m & (fuente == i)).sum() > 300:
                q = resumen(zc[m & (fuente == i)] - zl[m & (fuente == i)]); INFO[f"sat_vs_laser {nom} {sn}"] = q; log(f"      solo {sn}, " + txt(q))
extra = {}
for t in R:
    extra["vc_" + t] = R[t]["vc"]; extra["k_" + t] = R[t]["k"]; extra["n_" + t] = np.array(R[t]["n"]); extra["nn_" + t] = R[t]["nn"]; extra["an_" + t] = ancho[t].astype(np.float32)
    extra["f_" + t] = np.array(R[t]["f"])[R[t]["usadas"]]; extra["v0_" + t] = np.asarray(R[t]["vol0"])[R[t]["usadas"]]; extra["vs_" + t] = R[t]["vs"]
extra["an"] = an
np.savez(d0 + "fondo_sat.npz", vc=vc, zc=zc, fuente=fuente, vt=vt, zt=zt, vu=vu, zu=zu, zl=zl, siempre=siempre, zg=zg, Vg=V0 + Vrel, **extra)
INFO.update(z_full=z_full, z_min=z_min, v_min=v_min, escenas={t: int(R[t]["n"]) for t in R}, fechas={t: [min(R[t]["f"]), max(R[t]["f"])] for t in R})
json.dump(INFO, open(d0 + "fondo_info.json", "w"), indent=1)
