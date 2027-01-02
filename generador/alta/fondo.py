"""Fondo de un embalse nuevo: láser del IGN por encima del agua del día del vuelo y orillas de satélite por debajo.
Uso: python3 fondo.py <id>   (lee dat/<id>/: marco.json, z<celda>.npy, agua_vuelo.npy, roi.npy, s2.log, landsat.log, sat/)
Se hace en dos pasadas (la segunda la lanza él solo). La primera saca la curva y, con ella, dos cosas que las imágenes dejan ver:
 - el río de las colas: a qué volumen de embalse llega el embalse a cada tramo del vaso (lib/rio_cola.py). El agua que una imagen ve en
   un tramo al que el embalse aún no ha llegado es el río, y en la segunda pasada no se cuenta ni como superficie ni como celda mojada;
 - el láser falso: celdas que el relieve del IGN da como terreno y las imágenes ven mojadas con el embalse claramente por debajo
   (relleno entre vuelos con el agua a distinta altura, caras de triángulos tendidos sobre el agua). En la segunda pasada son agua."""
import sys, json, time, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import esc, umbral as U, fondosat as F, compone as C
from scipy import ndimage as nd

ide = sys.argv[1]; d0 = f"dat/{ide}/"; PASADA = int(sys.argv[2]) if len(sys.argv) > 2 else 1
cfg = json.load(open(d0 + "marco.json")); e0, n1, W, H, cell = cfg["marco"]
DOS = bool(cfg.get("rio_cola", True))                                      # con "rio_cola": false en marco.json se queda en una pasada
if PASADA == 1:
    for f_ in ("laser_falso.npy", "rio.npz"):                              # son de una pasada anterior: se rehacen
        if os.path.exists(d0 + f_):
            os.remove(d0 + f_)
zl_m = np.load(d0 + f"z{cell}.npy"); roi = np.load(d0 + "roi.npy")
agua_v, nivel_m = C.agua_de(d0, cell)                                      # en la segunda pasada, con el láser falso ya como agua
va_rio = np.load(d0 + "rio.npz")["va"] if PASADA == 2 else None             # volumen con el que el embalse llega a cada celda (0: siempre)
n = int(roi.sum()); fd, fv, ft = esc.serie(tuple(cfg["clave"])); cap = float(cfg["cap"])
INFO = {}
def log(*a):
    print(*a, flush=True)

vmax = np.load(d0 + 'vaso_max.npy')[roi]                                   # el vaso (sin lo que queda aguas abajo de la presa)
zl = np.where(agua_v[roi] | ~vmax, np.nan, zl_m[roi]).astype(np.float32)      # láser válido: dentro del vaso y fuera del agua del día del vuelo
pot = agua_v[roi] | (vmax & (zl_m[roi] < float(cfg.get('nmn_oficial', 1e9)) + 1.5))          # celdas que pueden llegar a mojarse
_MATS = {}
def matriz(tipo):
    """Las escenas de un satélite (agua y celdas vistas de cada una, volumen y fecha), ya limpias: fuera de cada imagen las zonas donde da
    por seco lo que las imágenes con menos embalse ven mojado (lib/limpia.py). Se apaga con "limpia": false en marco.json."""
    if not _MATS:
        for t_ in ("s2", "landsat"):
            if os.path.exists(d0 + t_ + ".log"):
                _MATS[t_] = matriz_cruda(t_)
        if cfg.get("limpia", True):
            import limpia
            INFO["limpieza"] = limpia.limpia(_MATS, roi, cap, cell, log)
    A, V, vs, fs = _MATS[tipo]
    return A.copy(), V.copy(), vs, fs

def matriz_cruda(tipo):
    cache = d0 + f"mat_{tipo}.npz"
    f_ser = [f_ for f_ in ("bd/serie.pkl", "bd/curvas_oficiales.json") if os.path.exists(f_)]     # el volumen de cada escena sale de la serie del boletín
    if os.path.exists(cache) and os.path.getmtime(cache) > max([os.path.getmtime(d0 + tipo + ".log"), os.path.getmtime(d0 + "agua_vuelo.npy")] + [os.path.getmtime(f_) for f_ in f_ser]):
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
FRANJA1 = None
for tipo in ("s2", "landsat"):
    if not os.path.exists(d0 + tipo + ".log"):
        continue
    t = time.time(); A, V, vs, fs = matriz(tipo)
    log(f"== {tipo}: {len(vs)} escenas, de {vs.min():.0f} a {vs.max():.0f} hm3")
    if va_rio is not None:                                                 # el río de las colas no es embalse: ni superficie ni celda mojada
        i_rio = []
        for i in range(len(vs)):
            m_ = A[i] & (va_rio > vs[i] * 1.02); i_rio.append(np.flatnonzero(m_).astype(np.int32)); A[i, m_] = False
        ha_r = np.array([len(x) for x in i_rio]) * cell * cell / 1e4
        log(f"   agua del río en tramos de cola a los que el embalse no había llegado (no se cuenta): media {ha_r.mean():.0f} ha por escena, máximo {ha_r.max():.0f} ha")
        INFO.setdefault("rio_ha", {})[tipo] = dict(media=float(ha_r.mean()), max=float(ha_r.max()))
    q, sup = solo_embalse(A, V, 2 if tipo == "s2" else 3); q = q * cell * cell / 1e4
    if va_rio is not None:
        for i, x in enumerate(i_rio):
            V[i, x] = False
        del i_rio
    # una imagen con mucha más agua suelta que las demás de su mismo volumen tiene la masa principal partida (brillo del sol, sombras de
    # nubes sin marcar): no es de fiar entera. Se compara con las de su volumen porque, con el embalse bajo, el agua suelta es el río que
    # corre por la cola (en un embalse largo, cientos de hectáreas) y esas imágenes, las más bajas, son las que más fondo enseñan.
    o_ = np.argsort(vs); tip = np.empty(len(q)); tip[o_] = nd.median_filter(q[o_], 15, mode="nearest")
    mala = q > tip + 150 + 0.03 * sup[:, 2]
    if mala.any():
        log(f"   fuera {int(mala.sum())} escenas con la masa de agua partida: " + ", ".join(f"{f} ({a:.0f} ha sueltas)" for f, a in zip(np.array(fs)[mala], q[mala])))
        A, V, vs, fs, q, sup = A[~mala], V[~mala], vs[~mala], list(np.array(fs)[~mala]), q[~mala], sup[~mala]
    SUP.append(np.column_stack([vs, sup]))
    INFO["agua_suelta_ha"][tipo] = dict(media=float(q.mean()), max=float(q.max()))
    log(f"   agua no unida al embalse (no se cuenta): media {q.mean():.0f} ha por escena, máximo {q.max():.0f} ha; {round(time.time() - t)} s")
    r = F.volumen_celda(A, V, vs, log=log, peso_seca=float(cfg.get("peso_seca", 0.5)))     # "peso_seca": 1 en cañones (con "luz"): ver una celda seca vale lo mismo que verla mojada
    r.update(A=A, V=V, f=fs, n=len(r["usadas"]), vol0=vs)
    R[tipo] = r; log(f"   {round(time.time() - t)} s")

# superficie del embalse a cada volumen, medida en las propias imágenes (las que ven casi todo el vaso): está entre el agua unida a la
# masa principal (le falta el remanso que el píxel no llega a unir) y toda el agua vista (le sobran pozas del río y charcas): punto medio.
S_ = np.vstack(SUP); S_ = S_[S_[:, 1] > 0.97]; S_ = S_[np.argsort(S_[:, 0])]
a_lo = F.isotonica(nd.median_filter(S_[:, 2], 5, mode="nearest")); a_hi = F.isotonica(nd.median_filter(S_[:, 3], 5, mode="nearest"))
def area_esc(v, k=0.5):
    return np.interp(v, S_[:, 0], a_lo + k * (a_hi - a_lo)) / 100.0          # km2
# El láser vale, en cada sitio, por encima del agua que había allí el día de su vuelo: hay embalses volados en días distintos, con el agua
# a alturas distintas (`nivel`). z_w es la cota desde la que casi todo el vaso tiene láser (por encima queda menos del 5 % de esa agua).
base = "s2" if "s2" in R else "landsat"
nivel = nivel_m[roi]
zlv = np.where(zl >= nivel + 0.35, zl, np.nan)
# En las laderas la orilla que da una imagen queda corrida hacia dentro del agua (el píxel de la orilla, mitad agua y mitad tierra, suele contar
# como tierra) y la cota que marca sale baja, más cuanto más pendiente. La cota del agua de cada escena se mide donde el terreno es suave.
gy_, gx_ = np.gradient(nd.gaussian_filter(np.where(np.isfinite(zl_m), zl_m, float(np.nanmedian(zl_m))).astype(np.float32), 1.5), cell)
pend = (np.hypot(gx_, gy_) * 100).astype(np.float32)[roi]; del gy_, gx_
for tope in (5, 8, 12, 1e9):
    zlh = np.where(pend < tope, zlv, np.nan)
    if np.isfinite(zlh).sum() * cell * cell / 1e4 >= 150:
        break
log(f"cota del agua de cada escena: medida en {np.isfinite(zlh).sum() * cell * cell / 1e4:.0f} ha de láser" + (f" con pendiente menor del {tope} %" if tope < 1e8 else " (todo: no hay terreno suave)"))
INFO["pend_medida"] = float(min(tope, 100))
nv = np.sort(nivel[agua_v[roi]]); z_w = round(float(nv[int(0.95 * (len(nv) - 1))]) + 0.35, 2)
Q = {}
for tipo in R:                                                            # cota del agua de cada escena medida sobre el láser, con su volumen del boletín
    q = F.pares_zV(np.arange(len(R[tipo]["vol0"])), R[tipo]["vol0"], R[tipo]["A"], R[tipo]["V"], zlh)
    if len(q):
        Q[tipo] = q; log(f"   {tipo}: {len(q)} niveles medidos sobre el láser, de {q[:, 1].min():.1f} a {q[:, 1].max():.1f} m")
    else:
        log(f"   {tipo}: ninguna escena con la orilla sobre el láser")
Qt = np.vstack([Q[t] for t in Q]) if Q else np.zeros((0, 3))
# curva del láser desde z_w: la forma sale de sus superficies (hipsometría) y solo se ancla con las escenas
zg = np.arange(z_w, float(np.nanpercentile(zl, 99.9)), 0.02)
zs_ord = np.sort(zl[np.isfinite(zl)])
Ag = (np.searchsorted(nv, zg, side="right") + np.searchsorted(zs_ord, zg, side="right")) * cell * cell / 1e6      # km2 a cada cota
Vrel = np.concatenate([[0], np.cumsum((Ag[1:] + Ag[:-1]) / 2 * np.diff(zg))])                     # hm3 por encima de z_w
# Curva oficial de cota y volumen (plan hidrológico, normas de explotación, SAIH): si se conoce, es la que une el volumen del boletín con
# la cota del agua, porque el boletín sale de ella. `dato` son los metros que hay que sumar a sus cotas para pasarlas a las del IGN (se
# comprueba con la coronación de la presa en el relieve). Por encima de su último punto se sigue con la superficie del láser.
# Embalse que el IGN trae aplanado a su nivel de lleno (dentro del vaso no hay láser) y sin tabla oficial: tabla propia de cota, superficie
# y volumen (lib/tabla_propia.py). Se guarda en marco.json y de aquí en adelante se usa como se usa una oficial.
if cfg.get("aplanado") and not (cfg.get("curva_oficial") and not cfg["curva_oficial"].get("propia")):
    import tabla_propia
    TPr = tabla_propia.tabla(d0, cfg, roi, np.load(d0 + "agua_vuelo.npy") & np.load(d0 + "vaso_max.npy"),
                             {t: (R[t]["A"], R[t]["V"], np.asarray(R[t]["vol0"])) for t in R}, area_esc, cap, log)
    cfg["curva_oficial"] = TPr["curva"]; INFO["tabla_propia"] = TPr["info"]
    json.dump(cfg, open(d0 + "marco.json", "w"), ensure_ascii=False)
OF = cfg.get("curva_oficial"); z_of = None
if OF:
    from scipy.interpolate import PchipInterpolator
    po_ = np.array(OF["puntos"], float); po_ = po_[np.argsort(po_[:, 1])]; po_[:, 0] += float(OF.get("dato", 0.0))
    _zo = PchipInterpolator(po_[:, 1], po_[:, 0]); _vo = PchipInterpolator(po_[:, 0], po_[:, 1])
    def z_of(v):
        v = np.asarray(v, float); z = _zo(np.clip(v, po_[0, 1], po_[-1, 1]))
        if (v > po_[-1, 1]).any():                                        # por encima del último punto: dz = dV / superficie del láser
            zz = np.arange(po_[-1, 0], po_[-1, 0] + 6.0, 0.02); a_ = np.maximum(np.interp(zz, zg, Ag), 1e-3)
            vv = po_[-1, 1] + np.concatenate([[0], np.cumsum((a_[1:] + a_[:-1]) / 2 * np.diff(zz))])
            z = np.where(v > po_[-1, 1], np.interp(v, vv, zz), z)
        return z
    def v_of(z):
        return float(_vo(np.clip(z, po_[0, 0], po_[-1, 0])))
    log(f"curva oficial de cota y volumen: {len(po_)} puntos, de {po_[0, 0]:.2f} m ({po_[0, 1]:.0f} hm3) a {po_[-1, 0]:.2f} m ({po_[-1, 1]:.0f} hm3)"
        + (f", con {float(OF.get('dato', 0)):+.2f} m para pasar sus cotas a las del IGN" if OF.get("dato") else "") + f"; el lleno del boletín ({cap:.0f} hm3) queda a {float(z_of(cap)):.2f} m")
# La cota que marcan las imágenes sale baja: el agua de la orilla, con poco fondo, no se ve como agua (y el píxel de la orilla, mitad agua y
# mitad tierra, suele contar como tierra). Cuánto, se mide contra lo que se sabe: la curva oficial o, si no la hay, el láser atado al nivel
# de lleno. Se descuenta de todas las cotas medidas antes de usarlas.
SESGO = {}; SESGO_TIPICO = {"s2": -0.35, "landsat": -0.45}                 # media de Ricobayo (-0,5 y -0,75) y Almendra (-0,2): curvas del plan del Duero
def _ref(v):                                                              # cota de referencia de un volumen, o nan si no se sabe
    if z_of is not None:
        return z_of(v)
    if "zfull_ign" in cfg:
        V0r = cap - float(np.interp(cfg["zfull_ign"], zg, Vrel))
        return np.where(np.asarray(v) >= V0r + Vrel[10], np.interp(v, V0r + Vrel, zg), np.nan)
    return np.full(np.shape(v), np.nan)
if len(Qt):
    d_ = {t: Q[t][:, 1] - _ref(Q[t][:, 0]) for t in Q}; d_ = {t: x[np.isfinite(x)] for t, x in d_.items()}
    tod = np.concatenate(list(d_.values())) if d_ else np.zeros(0)
    if len(tod) >= 8:
        for t in Q:
            SESGO[t] = float(np.median(d_[t])) if len(d_[t]) >= 8 else float(np.median(tod))
            Q[t] = Q[t].copy(); Q[t][:, 1] -= SESGO[t]
        log("cota del agua que marcan las imágenes, frente a la que se sabe (" + ("curva oficial" if z_of is not None else "láser atado al nivel de lleno") + "): "
            + ", ".join(f"{t} {SESGO[t]:+.2f} m (con {len(d_[t])} escenas)" for t in Q) + "; se descuenta")
        Qt = np.vstack([Q[t] for t in Q])
    else:                                                                 # sin con qué medirlo: lo medido en los embalses con curva oficial
        for t in Q:
            SESGO[t] = SESGO_TIPICO.get(t, -0.5); Q[t] = Q[t].copy(); Q[t][:, 1] -= SESGO[t]
        log("cota del agua que marcan las imágenes: aquí no hay con qué medir cuánto de baja sale (faltan escenas sobre el láser con la cota sabida); "
            "se descuenta lo medido en embalses con curva oficial: " + ", ".join(f"{t} {SESGO[t]:+.2f} m" for t in Q))
        Qt = np.vstack([Q[t] for t in Q])
INFO["sesgo_cota_imagenes"] = SESGO
arr = Qt[Qt[:, 1] >= z_w + 0.2]; aba = Qt[Qt[:, 1] < z_w - 0.3]
# Por debajo de z_w la curva sale de sumar dz = dV / superficie, con la superficie medida en las imágenes. Si hay zonas voladas con el agua
# más baja, ahí se sabe la cota del agua de muchas escenas (medida sobre ese láser): con ellas se ajusta cuánto hay que corregir esa superficie.
ha_bajo = float((zlv < z_w - 1).sum() * cell * cell / 1e4); cA = 1.0; aj = None
if len(aba) >= 20 and ha_bajo >= 200:
    vg_ = np.arange(max(1.0, float(aba[:, 0].min()) - 5), cap * 1.1, 1.0); cum_ = np.concatenate([[0], np.cumsum(1 / area_esc((vg_[1:] + vg_[:-1]) / 2))])
    def aj(V0):
        d = z_w - aba[:, 1]; I = np.interp(V0, vg_, cum_) - np.interp(aba[:, 0], vg_, cum_); b = (d >= 1.5) & (I > 0)
        c = float(np.clip(np.median(I[b] / d[b]), 0.8, 1.25)) if b.sum() >= 10 else 1.0
        return c, float(np.median(np.abs(d - I / c)))
ATADO = False                                                             # True si la curva solo se puede atar al nivel de lleno (relieve relleno casi hasta arriba)
PEND = 1.0                                                                # cuánto crece el volumen del boletín por cada hm3 del láser (1 salvo que se mida, más abajo)
if z_of is not None:
    resid = arr[:, 0] - np.interp(arr[:, 1], zg, Vrel) if len(arr) else np.zeros(1); V0 = v_of(z_w); como = "de la curva oficial"
elif len(arr) >= 8 and not cfg.get("ata_lleno"):
    xr_ = np.interp(arr[:, 1], zg, Vrel); resid = arr[:, 0] - xr_; V0 = float(np.median(resid)); como = f"con {len(arr)} escenas"
    # El boletín sale de la tabla oficial del embalse, que puede no crecer como el relieve (tablas hechas con la cartografía de cuando se
    # hizo la presa: en Alarcón el volumen oficial crece un 6 % más despacio que el del láser, lo mismo con Sentinel que con Landsat, y su
    # superficie oficial a lleno es un 7 % menor). Con bastantes escenas repartidas en altura se ajusta también esa pendiente: así la orilla
    # de cada volumen queda donde la ven las imágenes, y el lleno, donde le toca. Se apaga con "pend_escenas": false en marco.json.
    if cfg.get("pend_escenas", True) and len(arr) >= 30 and (xr_.max() - xr_.min()) >= 0.3 * (cap - V0):
        mad_ = 1.4826 * float(np.median(np.abs(resid - np.median(resid)))); ok_ = np.abs(resid - np.median(resid)) < 3 * max(mad_, 1.0)
        p_, a_ = np.polyfit(xr_[ok_], arr[ok_, 0], 1); ps_ = []
        for t_ in Q:                                                     # cada satélite por su cuenta tiene que decir lo mismo
            q_ = Q[t_][Q[t_][:, 1] >= z_w + 0.2]
            if len(q_) >= 12:
                ps_.append(float(np.polyfit(np.interp(q_[:, 1], zg, Vrel), q_[:, 0], 1)[0]))
        if 0.85 <= p_ <= 1.15 and abs(p_ - 1) >= 0.03 and all((x_ - 1) * (p_ - 1) > 0 and abs(x_ - p_) < 0.04 for x_ in ps_):
            PEND = float(p_); V0 = float(a_); resid = arr[:, 0] - PEND * xr_; como = f"con {len(arr)} escenas, que además dan la pendiente"
            log(f"el volumen del boletín crece {PEND:.3f} veces lo que el del láser (por satélite: {', '.join(f'{x_:.3f}' for x_ in ps_)}): la curva lleva esa pendiente")
elif aj is not None and not cfg.get("ata_lleno"):                         # sin escenas por encima de z_w: se ata con las de debajo
    cand = np.arange(float(np.percentile(aba[:, 0], 90)), cap * 1.08, 2.0); err = [aj(v)[1] for v in cand]
    resid = np.zeros(1); V0 = float(cand[int(np.argmin(err))]); como = f"con las {len(aba)} escenas de debajo"
elif "zfull_ign" in cfg:
    # ("ata_lleno": true en marco.json lo fuerza aunque haya unas pocas escenas en la franja: en Yesa hay 8 en un metro de altura.)
    # El relieve del IGN trae el embalse relleno casi hasta el lleno y no hay tabla oficial (Mediano, Yesa): ninguna escena deja la orilla en
    # la franja de láser que queda por encima. La curva se ata al nivel de lleno (justo debajo) y, bajo el relleno, la superficie de las
    # imágenes se ajusta con las cotas del agua medidas sobre el relieve de radar Copernicus, si pilló el embalse bajo (tabla_propia.factor).
    resid = np.zeros(1); V0 = cap - float(np.interp(cfg["zfull_ign"], zg, Vrel)); como = "atado al nivel de lleno"; ATADO = True
else:
    raise SystemExit(f"solo {len(arr)} escenas con la orilla sobre el láser por encima de {z_w} m: no hay con qué atar la curva (si se sabe la cota del lleno en el relieve, poner zfull_ign en marco.json)")
if "zfull_ign" in cfg and z_of is None:                                  # si se sabe a qué altura del IGN queda el nivel de lleno oficial, la curva se ata ahí
    V0a = cap - PEND * float(np.interp(cfg["zfull_ign"], zg, Vrel))
    log(f"curva atada a lleno ({cap:.0f} hm3 a {cfg['zfull_ign']:.2f} m del IGN): el agua a {z_w:.2f} m queda en {V0a:.0f} hm3" + ("" if ATADO else f"; con las escenas salía {V0:.0f} ({(V0a - V0) / Ag[0]:+.2f} m)"))
    if not ATADO:
        INFO["V0_escenas"] = V0
    V0 = V0a
pend = float(np.polyfit(np.interp(arr[:, 1], zg, Vrel), arr[:, 0], 1)[0]) if len(arr) >= 8 else None
log(f"láser desde {z_w:.2f} m = {V0:.0f} hm3 ({como}); las escenas se apartan de la curva del láser {np.std(resid - np.median(resid)):.0f} hm3 de desvío típico "
    f"({np.std(resid - np.median(resid)) / (Ag.mean()):.2f} m)" + (f"; pendiente oficial/láser {pend:.3f}" if pend else ""))
INFO["zV"] = dict(sensores={t: int(len(Q[t])) for t in Q}, n=int(len(Qt)), z_w=z_w, V0=V0, desv_hm3=float(np.std(resid - np.median(resid))), pend=pend)
INFO["zV"]["pares"] = [[round(float(a), 1), round(float(b), 2)] for a, b in Qt[:, :2]]      # volumen del boletín y cota de la orilla sobre el láser, escena a escena (para comprobar a mano)
INFO["zV"]["pend_usada"] = PEND
vu, zu = V0 + PEND * Vrel[::10], zg[::10]                                  # la curva medida pasa a ser la del láser (con la pendiente de las escenas, si se ha medido)
if aj is not None:
    cA, des = aj(V0); INFO["zV"]["debajo"] = dict(n=int(len(aba)), ha=ha_bajo, c=cA, desv=des, z0=float(aba[:, 1].min()))
    log(f"hay {ha_bajo:.0f} ha de láser por debajo de {z_w:.2f} m (zonas voladas con el agua más baja) y {len(aba)} escenas con la orilla ahí, hasta {aba[:, 1].min():.1f} m: "
        f"la superficie de las imágenes casa con ellas multiplicada por {cA:.3f}; fallo mediano {des:.2f} m")
TCOP = None
if ATADO:
    import tabla_propia
    TCOP, fc_ = tabla_propia.factor(d0, cfg, roi, agua_v & np.load(d0 + "vaso_max.npy"), zl_m, float(cfg["zfull_ign"]),
                                    {t: (R[t]["A"], R[t]["V"], np.asarray(R[t]["vol0"])) for t in R}, area_esc, V0, z_w, {t: SESGO_TIPICO.get(t, -0.4) for t in R}, log)
    INFO["zV"]["atado_lleno"] = dict(zfull_ign=float(cfg["zfull_ign"]), **fc_)
    if "c" in fc_:
        cA = float(fc_["c"])
    else:
        log(f"   relieve de radar: no sirve para ajustar la superficie de las imágenes ({fc_.get('motivo')}); se usa tal cual")
# niveles del agua del vuelo por zonas, para contarlo en la ficha
nr = np.round(nivel[agua_v[roi]], 1); u_, c_ = np.unique(nr, return_counts=True)
INFO["niveles_vuelo"] = [[float(a), float(b * cell * cell / 1e4)] for a, b in zip(u_, c_) if b * cell * cell / 1e4 >= 5]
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
    # "s2_hueco" de marco.json (metros): en un cañón el píxel de 30 m de Landsat falla mucho más que un hueco de varios metros entre dos orillas de Sentinel
    m = valido(R["s2"]) & ((fuente == 0) | (ancho["s2"] <= np.maximum(float(cfg.get("s2_hueco", 0.6)), 1.5 * an)))
    vc[m] = R["s2"]["vc"][m]; fuente[m] = 1; an[m] = ancho["s2"][m]
if z_of is not None:
    # Con curva oficial la cota de cada volumen ya se sabe, así que no hace falta guardar niveles por debajo para armar la tabla: vale todo lo que
    # se haya visto seco en dos imágenes (la condición de `valido`), es decir, hasta el segundo nivel más bajo del sensor que más baja.
    pisos = {t: float(np.sort(R[t]["vs"])[min(1, len(R[t]["vs"]) - 1)]) for t in R}
    bajo = min(pisos, key=lambda t: (pisos[t], t != base)); v_piso = pisos[bajo]
    siempre = agua_v[roi] & (((R[bajo]["k"] == 0) & ~np.isfinite(vc)) | (np.nan_to_num(vc, nan=1e9) <= v_piso))
    log("piso con curva oficial: segundo nivel más bajo de cada sensor " + ", ".join(f"{t} {pisos[t]:.0f} hm3" for t in pisos) + f"; manda {bajo}")
else:
    bajo = "landsat" if "landsat" in R and R["landsat"]["vs"].min() < R.get("s2", R["landsat"])["vs"].min() else base      # el sensor que llega más abajo
    # Por debajo del quinto nivel más bajo no hay con qué comparar. "piso_rango" de marco.json lo cambia (0 = el más bajo, 1 = el segundo…) cuando las
    # imágenes más bajas se han mirado una a una y están limpias: en el embalse del Ebro, muy llano, del quinto nivel (109 hm3) al segundo (87) hay 450 ha.
    vsb = np.sort(R[bajo]["vs"]); v_piso = float(vsb[min(int(cfg.get("piso_rango", 4)), len(vsb) - 1)])
    # "piso_franja": la imagen más baja se ha mirado y está limpia, pero es una sola (`valido` pide dos, y sus celdas quedaban sin dato). Lo que
    # solo ella vio seco está entre su orilla y la del segundo nivel: se reparte entre las dos por distancia, el piso baja a ese nivel y las
    # celdas se apuntan en `franja1` para que el montaje las dibuje como estimadas (se sabe entre qué dos cotas están, no cuál).
    # Negratín: entre los 17 hm3 del 11-09-1995 y los 37 del siguiente nivel hay 140 ha.
    if cfg.get("piso_franja") and len(vsb) >= 2:
        rb_ = R[bajo]; f1_ = agua_v[roi] & (fuente == 0) & (rb_["k"] == 1) & (rb_["nn"] >= 8); p0_ = agua_v[roi] & (rb_["k"] == 0)
        if f1_.any() and p0_.any():
            m_f = np.zeros((H, W), bool); m_f[roi] = f1_; m_p = np.zeros((H, W), bool); m_p[roi] = p0_
            d_in = nd.distance_transform_edt(~m_p); d_out = nd.distance_transform_edt(m_f | m_p)      # a la poza de la imagen más baja y a la orilla del segundo nivel
            fr_ = (d_out / np.maximum(d_out + d_in, 1e-6))[roi][f1_]
            vc[f1_] = (vsb[1] - fr_ * (vsb[1] - vsb[0])).astype(np.float32); fuente[f1_] = 2 if bajo == "landsat" else 1; an[f1_] = 9.0
            FRANJA1 = f1_; v_piso = float(vsb[0]); del m_f, m_p, d_in, d_out
            INFO["piso_franja"] = dict(ha=float(f1_.sum() * cell * cell / 1e4), v0=float(vsb[0]), v1=float(vsb[1]))
            log(f"piso_franja: {INFO['piso_franja']['ha']:.0f} ha que solo la imagen más baja vio secas, repartidas entre {vsb[0]:.0f} y {vsb[1]:.0f} hm3; el piso baja a {vsb[0]:.0f} hm3")
    siempre = agua_v[roi] & ((R[bajo]["k"] == 0) | (np.nan_to_num(vc, nan=1e9) <= v_piso))
vc[siempre] = np.nan; fuente[siempre] = 3
if cfg.get("aplanado"):
    # Dentro del contorno que el IGN aplanó todo queda por debajo del lleno. Una celda de ahí que las imágenes ven seca siempre, hasta con el
    # embalse casi lleno, está entre el nivel más alto visto y el lleno: se le da el lleno (el paso A la deja 10 cm por debajo y reparte).
    rb_ = R[base]; seca_ = agua_v[roi] & (fuente == 0) & (rb_["k"] >= rb_["n"] - 1) & (rb_["nn"] >= 8)
    vc[seca_] = cap; fuente[seca_] = 1 if base == "s2" else 2; an[seca_] = 0.5
    INFO["secas_siempre_ha"] = float(seca_.sum() * cell * cell / 1e4)
    log(f"dentro del contorno aplanado, secas en todas las imágenes: {INFO['secas_siempre_ha']:.0f} ha (quedan entre el nivel más alto visto y el lleno)")
v_min = v_piso
vt = np.linspace(v_piso, cap, 3001)
zt, area, c = F.tabla_z(vu, zu, np.where(agua_v[roi] | np.isfinite(zl), vc, np.nan), int(siempre.sum()), cell, vt, log=log, area_baja=lambda v: cA * area_esc(v))
zt_lo, _, _ = F.tabla_z(vu, zu, np.where(agua_v[roi] | np.isfinite(zl), vc, np.nan), int(siempre.sum()), cell, vt, log=lambda *x: None, area_baja=lambda v: cA * area_esc(v, 0.0))
zt_hi, _, _ = F.tabla_z(vu, zu, np.where(agua_v[roi] | np.isfinite(zl), vc, np.nan), int(siempre.sum()), cell, vt, log=lambda *x: None, area_baja=lambda v: cA * area_esc(v, 1.0))
zt_ce, _, _ = F.tabla_z(vu, zu, np.where(agua_v[roi] | np.isfinite(zl), vc, np.nan), int(siempre.sum()), cell, vt, log=lambda *x: None)
if z_of is not None:
    zt_p = zt.copy(); zt = np.asarray(z_of(vt), float); dif_ = zt_p - zt
    k_ = int(np.argmax(np.abs(dif_)))
    log(f"se usa la curva oficial; la que sale de las imágenes y el láser se aparta de ella {dif_[0]:+.2f} m en el nivel más bajo ({vt[0]:.0f} hm3), "
        f"{dif_[-1]:+.2f} m en el lleno y, como mucho, {dif_[k_]:+.2f} m (a {vt[k_]:.0f} hm3)")
    INFO["curva_oficial"] = dict(fuente=OF.get("fuente"), dato=float(OF.get("dato", 0.0)), puntos=len(po_), propia_min=float(dif_[0]), propia_lleno=float(dif_[-1]),
                                 propia_max=float(dif_[k_]), propia_max_hm3=float(vt[k_]), z_lleno=float(zt[-1]))
    zt_lo = zt_hi = zt_ce = zt
INFO["z_min_margen"] = dict(unida=float(zt_lo[0]), toda=float(zt_hi[0]), por_celdas=float(zt_ce[0]), escenas=int(len(S_)), escenas_bajo_400=int((S_[:, 0] < 400).sum()))
if z_of is None:
    log(f"curva por debajo del agua del vuelo con la superficie medida en {len(S_)} imágenes; la cota más baja ({vt[0]:.0f} hm3) sale {zt[0]:.2f} m "
        f"(entre {zt_lo[0]:.2f} con solo el agua unida y {zt_hi[0]:.2f} con toda; contando celdas, {zt_ce[0]:.2f})")
INFO["c_superficies"] = c
zc = np.interp(vc, vt, zt).astype(np.float32); zc[~np.isfinite(vc)] = np.nan
# Ese corrimiento de la orilla hace que una celda en ladera salga mojada más tarde (con más volumen) de lo que le toca, y su cota, alta.
# Cuánto, se mide sobre el láser (cota por satélite menos cota láser, por satélite y por pendiente) y se descuenta en todas las celdas.
tmp = np.full((H, W), np.nan, np.float32); tmp[roi] = np.where(np.isfinite(zl), zl, zc)
gy_, gx_ = np.gradient(C.gauss_nan(tmp, 2.0), cell); p2 = (np.hypot(gx_, gy_) * 100)[roi].astype(np.float32); del tmp, gy_, gx_
BOR = np.array([0, 2, 4, 6, 9, 12, 16, 22, 30, 1e9]); INFO["corrimiento"] = {}
# Por encima del nivel más alto que han visto las imágenes ninguna celda ha estado mojada de verdad: las que salen mojadas ahí son fallos
# (sombras, lodo, píxeles de orilla) y su cota por satélite queda por fuerza debajo de la del láser. En el Negratín, volado casi en su máximo
# (el agua del vuelo a 632,85 m y la escena más alta a 633,7), esa franja daba un falso «satélite 2 m bajo» y el empalme subía 2 m el fondo
# de justo debajo del agua del vuelo. El corrimiento y el empalme se miden solo hasta el quinto nivel más alto visto.
z_esc_alta = float(np.interp(np.sort(S_[:, 0])[-min(5, len(S_))], vt, zt)); INFO["z_escena_alta"] = z_esc_alta
# En un vaso que el IGN trae aplanado no hay láser donde medirlo: se mide sobre el relieve de radar Copernicus, allí donde pilló el embalse
# bajo y es terreno de verdad, una vez quitado su propio sesgo (lib/tabla_propia.terreno). Mismo papel que el láser, con más ruido.
zref, nivel_r = zl, nivel
if cfg.get("aplanado"):
    import tabla_propia
    TCOP = tabla_propia.terreno(d0, cfg, agua_v & np.load(d0 + "vaso_max.npy"), zl_m, float(np.interp(cap, vt, zt)), log)
if cfg.get("aplanado") or ATADO:                                          # ATADO: la franja de láser es tan estrecha que tampoco hay dónde medir el corrimiento
    if TCOP is not None:
        zref = np.where(TCOP["medida"][roi], TCOP["copc"][roi], np.nan).astype(np.float32); nivel_r = -1e9; INFO["copernicus"] = TCOP["info"]
for i, sn in ((1, "Sentinel"), (2, "Landsat")):
    m = np.isfinite(zref) & np.isfinite(zc) & (fuente == i) & (an < 0.6) & (zref > nivel_r + 0.5) & (zref < min(float(np.interp(cap, vt, zt)) - 0.5, z_esc_alta - 0.3)) & np.isfinite(p2)
    if TCOP is not None:
        m &= vc < cap - 1e-3                                                   # las que ninguna imagen vio mojadas no miden nada
    if m.sum() < 3000:
        continue
    cen, med = [], []
    for a_, b_ in zip(BOR[:-1], BOR[1:]):
        q = m & (p2 >= a_) & (p2 < b_)
        if q.sum() >= 300:
            cen.append(float(np.median(p2[q]))); med.append(float(np.clip(np.median(zc[q] - zref[q]), -1.5, 3.0)))
    if len(cen) < 2:
        continue
    q = (fuente == i) & np.isfinite(zc) & np.isfinite(p2)
    zc[q] -= np.interp(p2[q], cen, med).astype(np.float32)
    INFO["corrimiento"][sn] = dict(pend=cen, m=med, celdas=int(m.sum()), sobre="copernicus" if TCOP is not None else "laser")
    log(f"corrimiento de la orilla en {sn}, medido en {int(m.sum())} celdas con {'relieve de radar' if TCOP is not None else 'láser'}: " + ", ".join(f"{c:.0f} %: {d:+.2f} m" for c, d in zip(cen, med)))
if TCOP is not None and cfg.get("aplanado"):
    # Lo que ninguna imagen ha visto mojado dentro del contorno aplanado (calas de menos de un píxel, agua bajo los árboles, la franja
    # de la orilla): donde Copernicus es terreno, su altura (sin pasar del lleno); donde no, se queda en el lleno.
    sec_ = agua_v[roi] & (fuente > 0) & (fuente < 3) & (vc >= cap - 1e-3)
    con_ = sec_ & TCOP["valido"][roi] & (TCOP["pend"][roi] < 45)
    zc[sec_] = float(np.interp(cap, vt, zt)); zc[con_] = np.minimum(TCOP["copc"][roi][con_], float(np.interp(cap, vt, zt)))
    INFO["secas_con_radar_ha"] = float(con_.sum() * cell * cell / 1e4)
    log(f"   nunca vistas mojadas: {sec_.sum() * cell * cell / 1e4:.0f} ha; con altura del relieve de radar {con_.sum() * cell * cell / 1e4:.0f} ha "
        f"(mediana {float(np.median(zc[con_])) if con_.any() else float('nan'):.1f} m); el resto, en el lleno")
if TCOP is not None:
    m = np.isfinite(zref) & np.isfinite(zc) & (fuente > 0) & (fuente < 3) & (vc < cap - 1e-3) & (an < 0.6)
    if m.sum() > 500:
        dz_ = zc[m] - zref[m]
        INFO["sat_vs_copernicus"] = dict(n=int(m.sum()), mediana=float(np.median(dz_)), mae=float(np.abs(dz_).mean()), p90=float(np.percentile(np.abs(dz_), 90)))
        log(f"satélite (ya corregido) contra el relieve de radar, {int(m.sum())} celdas: mediana {np.median(dz_):+.2f}, media del fallo {np.abs(dz_).mean():.2f}, p90 {np.percentile(np.abs(dz_), 90):.2f} m (el radar solo ya falla 1,3 m)")
# Empalme con el láser. El corrimiento de arriba es el de todo el tramo con láser; justo por encima del agua del vuelo puede ser otro, porque
# por ahí pasan otras imágenes y otro terreno (Iznájar: en los 6 m de encima del agua del vuelo, la zona que dejaron al aire las sequías de
# 2017 a 2025, el satélite queda 0,4-0,5 m bajo en laderas y más de 1 m en los llanos de lodo, que siguen oscuros y mojados semanas después
# de bajar el agua; más arriba casa). Lo que queda debajo del agua del vuelo linda con esa franja y se ha visto con las mismas imágenes:
# se le descuenta lo medido en ella, por pendiente, apagándolo con la profundidad (a 8 m queda en un tercio) porque más abajo no hay con
# qué medirlo. Solo si la franja se aparta 0,3 m o más (en Alarcón, Mequinenza, Ricobayo o La Serena no llega a 0,15 y no se toca nada).
tope_emp = min(z_w + 6.0, z_esc_alta - 0.3)
m0_ = np.isfinite(zl) & np.isfinite(zc) & (an < 0.6) & (zl > z_w + 0.15) & (zl < tope_emp) & np.isfinite(p2) & (fuente > 0) & (fuente < 3)
if tope_emp < z_w + 2.0:
    log(f"empalme con el láser: no se mide (las imágenes solo llegan a {z_esc_alta:.2f} m y el agua del vuelo estaba a {z_w:.2f}: no hay franja con láser que hayan visto mojada)")
    INFO["empalme_sin_franja"] = dict(z_escena_alta=z_esc_alta, z_w=z_w)
elif cfg.get("empalme", True) and z_of is None and m0_.sum() >= 2000 and abs(float(np.median((zc - zl)[m0_]))) >= 0.3:
    cen, med = [], []
    for a_, b_ in zip(BOR[:-1], BOR[1:]):
        q = m0_ & (p2 >= a_) & (p2 < b_)
        if q.sum() >= 200:
            cen.append(float(np.median(p2[q]))); med.append(float(np.clip(np.median(zc[q] - zl[q]), -2.5, 2.5)))
    if len(cen) >= 2:
        ESC_EMP = 8.0
        q = agua_v[roi] & np.isfinite(zc) & np.isfinite(p2) & (fuente > 0) & (fuente < 3)
        dz_ = np.interp(p2[q], cen, med) * np.exp(-np.maximum(0.0, z_w - zc[q]) / ESC_EMP)
        zc[q] -= dz_.astype(np.float32)
        INFO["empalme"] = dict(pend=cen, m=med, celdas=int(m0_.sum()), mediana=float(np.median((zc - zl)[m0_])), escala=ESC_EMP, ha=float(q.sum() * cell * cell / 1e4), media=float(-dz_.mean()))
        log(f"empalme con el láser: en los 6 m de encima del agua del vuelo el satélite queda {np.median((zc - zl)[m0_]):+.2f} m ({int(m0_.sum())} celdas); por pendiente, "
            + ", ".join(f"{c_:.0f} %: {d_:+.2f} m" for c_, d_ in zip(cen, med)) + f"; se descuenta debajo del agua del vuelo, apagándolo con la profundidad ({q.sum() * cell * cell / 1e4:.0f} ha, {-dz_.mean():+.2f} m de media)")
del m0_
# Coherencia de la curva con las celdas. Por debajo del agua del vuelo la curva sale de sumar dz = dV / superficie con la superficie que
# miden las imágenes, y esa superficie se queda corta por lo mismo que se corrige arriba en las celdas (el corrimiento de la orilla: una
# celda en ladera sale mojada más tarde de lo que le toca). Con la superficie corta la curva baja de más, y las celdas, que toman de ella
# su cota, quedan hondas de más: el mapa guarda entonces, entre el nivel más bajo y el agua del vuelo, más agua que la que dice el boletín
# (Cenajo: un 7 % más, y el nivel más bajo salía casi 2 m hondo de más). Donde hay curva oficial, las celdas ya corregidas casan con ella
# (agua del mapa entre agua de la curva oficial en ese tramo: Mequinenza 1,003, Almendra 1,009, Ricobayo 0,974, Alcántara 0,957), así que
# mandan las celdas: la curva de debajo del agua del vuelo se rehace para que, a cada cota, el agua que cabe entre ella y el agua del vuelo
# sea la del boletín. Solo si se aparta más de un 3 % (lo que se apartan las celdas de las curvas oficiales) y no hay otra medida mejor
# (curva oficial, escenas con la cota sabida por debajo del agua del vuelo, vaso aplanado o atado al lleno).
# "curva_coherente": false en marco.json lo quita.
COH = None
if z_of is None and aj is None and not ATADO and not cfg.get("aplanado") and cfg.get("curva_coherente", True):
    av_ = agua_v[roi]; a_ = cell * cell / 1e6; i0_ = int(np.searchsorted(vt, V0))
    ds_ = (zc - np.interp(vc, vt, zt)).astype(np.float64)                 # lo que se ha corregido cada celda (corrimiento y empalme)
    def rehace_(zt_):
        e_ = np.interp(vc, vt, zt_) + ds_
        e_ = np.sort(np.where(np.isfinite(e_), np.minimum(e_, z_w), -1e9)[av_])                 # sin dato o siempre mojada: por debajo de todo
        zz_ = np.linspace(zt_[0] - 25.0, z_w, 6000)
        A_ = np.searchsorted(e_, zz_, side="right") * a_                                        # hm3 por metro a cada cota
        W_ = np.concatenate([[0], np.cumsum((A_[1:] + A_[:-1]) / 2 * np.diff(zz_))]); W_ = W_[-1] - W_       # agua entre cada cota y z_w
        n_ = zt_.copy(); n_[:i0_] = np.interp(V0 - vt[:i0_], W_[::-1], zz_[::-1])
        return n_, float(np.interp(zt_[0], zz_, W_) / max(V0 - vt[0], 1e-9))
    _, raz_ = rehace_(zt)
    if i0_ > 5 and abs(raz_ - 1) > 0.03:
        zt0_ = zt.copy(); zn_ = zt.copy()
        for it_ in range(80):
            zn2_, _ = rehace_(zn_); d_ = float(np.abs(zn2_ - zn_).max()); zn_ = zn2_
            if d_ < 0.005:
                break
        _, raz2_ = rehace_(zn_)
        zt = zn_; zc = (np.interp(vc, vt, zt) + ds_).astype(np.float32); zc[~np.isfinite(vc)] = np.nan
        COH = dict(razon=raz_, razon_final=raz2_, z_min_antes=float(zt0_[0]), z_min=float(zt[0]), vueltas=it_ + 1, ultimo_cambio=d_,
                   sube_max=float((zt - zt0_).max()), baja_max=float((zt0_ - zt).max()))
        log(f"curva y celdas: entre el nivel más bajo y el agua del vuelo las celdas guardaban {raz_:.3f} veces el agua del boletín; la curva se rehace "
            f"con la superficie de las celdas ({it_ + 1} vueltas): el nivel más bajo ({vt[0]:.0f} hm3) pasa de {zt0_[0]:.2f} a {zt[0]:.2f} m; ahora guardan {raz2_:.3f}")
    else:
        log(f"curva y celdas: entre el nivel más bajo y el agua del vuelo las celdas guardan {raz_:.3f} veces el agua del boletín (no se toca)")
    INFO["coherencia"] = COH or dict(razon=raz_)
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
np.savez(d0 + f"diag_p{PASADA}.npz", S=S_, vt=vt, zt=zt, z_w=z_w, cA=cA, **{"Q_" + t: Q[t] for t in Q})      # para comparar pasadas y con curvas oficiales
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
# cota de llegada del embalse a los tramos de cola (el río corre por encima del embalse hasta que este llega): para el paso A
if va_rio is not None:
    extra["zrio"] = np.where(va_rio > 0, np.interp(va_rio, vt, zt), np.nan).astype(np.float32)
    INFO["rio"] = dict(json.loads(str(np.load(d0 + "rio.npz")["info"])), ha_cola=float((va_rio > 0).sum() * cell * cell / 1e4))
    INFO["laser_falso_ha"] = float(np.load(d0 + "laser_falso.npy").sum() * cell * cell / 1e4)
    if os.path.exists(d0 + "fondo_info_p1.json"):                           # cuánto del láser falso salió por cada regla (lo anotó la primera pasada)
        INFO["laser_falso_reglas"] = json.load(open(d0 + "fondo_info_p1.json")).get("laser_falso_reglas")
if FRANJA1 is not None:
    extra["franja1"] = FRANJA1
np.savez(d0 + "fondo_sat.npz", vc=vc, zc=zc, fuente=fuente, vt=vt, zt=zt, vu=vu, zu=zu, zl=zl, siempre=siempre, zg=zg, Vg=V0 + PEND * Vrel, **extra)
INFO.update(z_full=z_full, z_min=z_min, v_min=v_min, escenas={t: int(R[t]["n"]) for t in R}, fechas={t: [min(R[t]["f"]), max(R[t]["f"])] for t in R})
json.dump(INFO, open(d0 + "fondo_info.json", "w"), indent=1)

if PASADA == 1 and DOS:
    # ---- lo que la curva deja ver: el río de las colas y el láser falso. Después, segunda pasada.
    import rio_cola as RC
    tb = "s2" if "s2" in R and len(R["s2"]["vol0"]) >= 40 else bajo
    log(f"== río de las colas y láser falso, con las imágenes de {tb}")
    A0, V0_, vs0, _ = matriz(tb)                                            # sin quitar el agua suelta: el río cuenta aunque no llegue unido
    pot2 = np.zeros((H, W), bool); pot2[roi] = pot
    px = (np.mean([p[0] for p in cfg["presa"]]) - e0) / cell; py = (n1 - np.mean([p[1] for p in cfg["presa"]])) / cell
    ys_, xs_ = np.nonzero(pot2); j_ = int(np.argmin((xs_ - px) ** 2 + (ys_ - py) ** 2))
    LARGO_T = 400.0
    tr, padre, km = RC.tramos(pot2, (int(ys_[j_]), int(xs_[j_])), cell, LARGO_T)
    otros_ = []
    for t_ in R:                                                            # el otro satélite también opina (lib/rio_cola.llegada)
        if t_ != tb and len(R[t_]["vol0"]) >= 40:
            A1, V1_, vs1, _ = matriz(t_); otros_.append((A1, V1_, vs1, np.interp(vs1, vt, zt)))
    af, tipo_t, inf_t = RC.llegada(tr[roi], len(padre), padre, km, A0, V0_, vs0, np.interp(vs0, vt, zt), z_full, log=log, cell=cell, largo=LARGO_T, otros=otros_)
    del A0, V0_, otros_
    trv = tr[roi]; zr = np.where(trv >= 0, af[np.maximum(trv, 0)], np.nan)
    va = np.where(np.isfinite(zr) & (zr > z_min + 1.0), np.interp(np.nan_to_num(zr, nan=z_min), zt, vt), 0.0).astype(np.float32)
    med = tipo_t == 1
    irio = dict(tramos=int(len(padre)), medidos=int(med.sum()), km=[float(km[med].min()), float(km[med].max())] if med.any() else None,
                cotas=[float(np.nanmin(inf_t[med, 0])), float(np.nanmax(inf_t[med, 0]))] if med.any() else None)
    if med.any():
        log(f"   el embalse llega a los tramos de cola entre {irio['cotas'][0]:.1f} y {irio['cotas'][1]:.1f} m (de {irio['km'][0]:.1f} a {irio['km'][1]:.1f} km de la presa); "
            f"celdas de cola: {(va > 0).sum() * cell * cell / 1e4:.0f} ha")
    # láser falso: mojado en las imágenes con el embalse MARG metros por debajo de lo más bajo que hay alrededor (a un píxel), contando
    # el agua del vuelo con su cota. El agua del río de las colas no cuenta (está por encima del embalse).
    # Se mira de dos maneras, y vale cualquiera de las dos:
    #  - en todas las imágenes con el embalse así de bajo (la celda está por debajo de casi todo lo que se ha visto);
    #  - solo en las de la franja de BANDA metros que queda justo debajo (de MARG a MARG + BANDA metros por debajo de lo de alrededor).
    #    Hace falta porque un fondo falso puede tener el de verdad a media altura: con el embalse por debajo del fondo de verdad la celda
    #    sale seca, y con muchas imágenes así la primera cuenta no llega al 80 %. Pasa donde se juntan dos vuelos con el embalse a distinta
    #    altura (el modelo trae una rampa de una lámina a la otra, de lado a lado del cauce) y en las orillas que un vuelo pilló bajo el
    #    agua y el modelo rellenó tendiendo triángulos (brazo del Aliste, en Ricobayo: orillas dadas a 674-679 m que Sentinel y Landsat
    #    ven mojadas, sin dudas, con el embalse a 667-673 m).
    MARG = float(cfg.get("falso_margen", 2.0)); BANDA = float(cfg.get("falso_banda", 6.0)); rad = int(np.ceil((10 if tb == "s2" else 30) / cell))
    zmin_ = nd.minimum_filter(np.where(agua_v, nivel_m, np.where(np.isfinite(zl_m), zl_m, 9999.)).astype(np.float32), 2 * rad + 1)[roi]
    cand = np.isfinite(zl) & (zl < z_full + 1.0); ic = np.flatnonzero(cand); zc_ = zmin_[ic]; vac = va[ic]
    n_ = np.zeros(len(ic), np.int32); w_ = np.zeros(len(ic), np.int32); zes = np.interp(R[tb]["vol0"], vt, zt)
    nb_ = np.zeros(len(ic), np.int32); wb_ = np.zeros(len(ic), np.int32)
    for i in range(len(zes)):
        a_ = R[tb]["A"][i][ic]; rio_ = a_ & (vac > R[tb]["vol0"][i] * 1.02)
        b_ = R[tb]["V"][i][ic] & (zc_ > zes[i] + MARG) & ~rio_
        n_ += b_; w_ += b_ & a_
        b_ &= zc_ <= zes[i] + MARG + BANDA
        nb_ += b_; wb_ += b_ & a_
    f1_ = (n_ >= 5) & (w_ >= 0.8 * n_); f2_ = (nb_ >= 5) & (wb_ >= 0.8 * nb_)
    fal = np.zeros(n, bool); fal[ic] = f1_ | f2_
    INFO["laser_falso_reglas"] = dict(todas_ha=float(f1_.sum() * cell * cell / 1e4), franja_ha=float((f2_ & ~f1_).sum() * cell * cell / 1e4), margen=MARG, banda=BANDA)
    falso = np.zeros((H, W), bool); falso[roi] = fal
    lab_, nl_ = nd.label(falso, np.ones((3, 3)))                            # una celda suelta, sin agua al lado, no dice nada
    if nl_:
        tam_ = np.bincount(lab_.ravel(), minlength=nl_ + 1); toca = np.unique(lab_[nd.binary_dilation(agua_v, np.ones((3, 3))) & falso])
        vale_ = tam_ >= 2; vale_[toca] = True; vale_[0] = False; falso = vale_[lab_]
    log(f"   láser falso (terreno en el relieve, agua en las imágenes con el embalse {MARG:.0f} m por debajo): {falso.sum() * cell * cell / 1e4:.1f} ha, "
        f"de {cand.sum() * cell * cell / 1e4:.0f} ha de láser dentro del vaso ({INFO['laser_falso_reglas']['todas_ha']:.1f} ha por todas las imágenes "
        f"y {INFO['laser_falso_reglas']['franja_ha']:.1f} más por las de la franja de {BANDA:.0f} m)")
    json.dump(INFO, open(d0 + "fondo_info_p1.json", "w"), indent=1)
    np.save(d0 + "laser_falso.npy", falso)
    np.savez(d0 + "rio.npz", va=va, tr=tr.astype(np.int32), af=af, km=km, tipo=tipo_t, medido=inf_t, info=json.dumps(irio))
    log("== segunda pasada"); sys.stdout.flush()
    os.execv(sys.executable, [sys.executable, sys.argv[0], ide, "2"])
