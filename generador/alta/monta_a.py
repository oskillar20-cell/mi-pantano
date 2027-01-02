"""Paso A del alta de un embalse: relieve completo (láser + satélite + parte honda estimada) y vaso.
Uso: python3 monta_a.py <id>   Deja en dat/<id>/m/: T.npy (relieve de todo el marco, alturas del IGN), fuente.npy (0 láser, 1 satélite,
2 estimado), vaso.npy, eje.npy, a.json (cotas y cuentas)."""
import sys, os, json, time, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import compone as C, agua_laser as AL, rios
from scipy import ndimage as nd

ide = sys.argv[1]; d0 = f"dat/{ide}/"; M = d0 + "m/"; os.makedirs(M, exist_ok=True)
cfg = json.load(open(d0 + "marco.json")); e0, n1, W, H, cell = cfg["marco"]
OFF = float(cfg.get("off", 0.0)); zFull = C.z_lleno(d0, cfg)
z = np.load(d0 + f"z{cell}.npy"); roi = np.load(d0 + "roi.npy"); muro = np.load(d0 + "muro.npy")
av, nivel = C.agua_de(d0, cell)                      # agua del día del vuelo (con el láser falso que encontró fondo.py) y su cota en cada sitio
F = np.load(d0 + "fondo_sat.npz"); INFO = json.load(open(d0 + "fondo_info.json"))
z_min, v_min = INFO["z_min"], INFO["v_min"]
def log(*a):
    print(*a, flush=True)
def a2(v, vacio=np.nan, tipo=np.float32):
    Z = np.full(roi.shape, vacio, tipo); Z[roi] = v; return Z

t0 = time.time()
# 1. tramos de cola: ahí el río corre por encima del embalse hasta que este llega (zrio, la cota de llegada que midió fondo.py). El cauce
#    no queda más de RIO_BAJO metros por debajo de esa cota: la llegada se nota cuando el agua se sale del cauce, algo por encima del río
RIO_BAJO = float(cfg.get("rio_bajo", 4.0))
zrio = a2(F["zrio"]) if "zrio" in F else np.full(roi.shape, np.nan, np.float32)
cola = np.isfinite(zrio) & (zrio - RIO_BAJO > z_min)
# 2. satélite bajo el agua del vuelo
fu = a2(F["fuente"], 0, np.uint8); zc = a2(F["zc"])
# 2a. tierra que el relieve trae aplanada como si fuera agua (una isla que ninguna imagen ha visto mojada): no es agua del vuelo
import tierra_plana
TP = tierra_plana.busca(d0, cfg, av, nivel, F, roi, zc, z, log) if cfg.get("tierra_plana", True) else None
tpn = TP["nucleo"] if TP else np.zeros_like(av); tpa = TP["anillo"] if TP else np.zeros_like(av); tp = tpn | tpa
av = av & ~tp
S = np.where(av & ((fu == 1) | (fu == 2)), np.minimum(zc, nivel - 0.1), np.nan)
# bajo un puente (y a 45 m a cada lado) el satélite ve el tablero, no el agua: ahí no hay dato, y se rellena con lo de los lados
pu = np.load(d0 + "puentes.npy") if os.path.exists(d0 + "puentes.npy") else np.zeros_like(av)
S[pu] = np.nan
R = av & (fu == 3)                                   # nunca vista en seco
hueco = av & ~R & ~np.isfinite(S)                    # sin dato de satélite (pocas celdas sueltas)
# un hueco rodeado de agua nunca vista en seco es parte de ella: si se quedara como hueco, al no tener al lado ninguna celda con cota se
# rellenaría más tarde con el valle provisional (en Almendra dejaba celdas sueltas 110 m por debajo de las de alrededor)
lab_h, nh = nd.label(hueco, C.S8)
if nh:
    borde = nd.binary_dilation(hueco, C.S8) & ~hueco
    lab_d = nd.grey_dilation(lab_h, footprint=np.ones((3, 3), bool))          # a qué hueco toca cada celda del borde
    tot = np.bincount(lab_d[borde], minlength=nh + 1); nR = np.bincount(lab_d[borde & R], minlength=nh + 1)
    pasa = nR > 0.5 * np.maximum(tot, 1); pasa[0] = False
    mR = pasa[lab_h]; R |= mR; hueco &= ~mR
    HUECOS_R = float(mR.sum() * cell * cell / 1e4)
else:
    HUECOS_R = 0.0
# Angosturas: lo nunca visto en seco puede quedar partido por una o dos celdas donde el río es más estrecho que el punto del satélite (10 o
# 30 m), que ahí ve orilla. Los trozos separados por menos de 2·UNE celdas son la misma agua: las celdas de en medio pasan a ser también
# «nunca vistas en seco» (Cenajo: 123 ha en cuatro trozos separados por huecos de una y dos celdas; el valle solo cogía el de la presa,
# 20 ha, y el mapa guardaba 4 de los 13 hm3 que hay por debajo del nivel más bajo medido). "une_estrechos": 0 en marco.json lo quita.
UNE = int(cfg.get("une_estrechos", 2)); PUENTES_R = 0.0
if UNE > 0 and R.any():
    lab_r, nr = nd.label(R, C.S8)
    if nr > 1:
        E_ = np.ones((2 * UNE + 1, 2 * UNE + 1), bool)
        cand = nd.binary_closing(np.pad(R, 2 * UNE), E_)[2 * UNE:-2 * UNE, 2 * UNE:-2 * UNE] & ~R & av
        lab_n, nn = nd.label(cand, C.S8); une = np.zeros_like(R)
        for sl_, k_ in zip(nd.find_objects(lab_n), range(1, nn + 1)):
            sl_ = tuple(slice(max(0, s_.start - 1), s_.stop + 1) for s_ in sl_)
            m_ = lab_n[sl_] == k_
            toca = np.unique(lab_r[sl_][nd.binary_dilation(m_, C.S8) & R[sl_]])
            if toca.size >= 2:                           # solo lo que une dos trozos distintos: una muesca de la orilla no cuenta
                une[sl_] |= m_
        if une.any():
            R |= une; hueco &= ~une; S[une] = np.nan; PUENTES_R = float(une.sum() * cell * cell / 1e4)
            log(f"angosturas: {int(une.sum())} celdas unen trozos de lo nunca visto en seco ({nr} trozos antes, {nd.label(R, C.S8)[1]} ahora)")
# alisado muy ligero (no mejora ni empeora la cota, quita el escalonado de los niveles), con el láser de la orilla como apoyo
ctx = np.where(av, S, z)
if TP:
    ctx[tp] = TP["z"][tp]
# "alisado_sat" de marco.json: 1.5 en cañones (Las Portas), donde el punto de Landsat (30 m) deja escalones de varios metros. Con ese alisado mayor,
# lo nunca visto en seco hace de apoyo por abajo a la cota del nivel más bajo medido (si no, el alisado solo ve celdas más altas y sube la orilla de la poza)
ALIS = float(cfg.get("alisado_sat", 0.7))
ctx[R] = z_min if ALIS > 0.7 else np.nan
g = C.gauss_nan(ctx, ALIS); g_orilla = g                 # sin el tope del agua del vuelo: el orden de las celdas para el paso 4b
S = np.where(np.isfinite(S), np.minimum(g, nivel - 0.1), np.nan)
# 3. parte nunca vista en seco: componente de la presa -> valle; charcos sueltos -> cuenco
px = (np.mean([p[0] for p in cfg["presa"]]) - e0) / cell; py = (n1 - np.mean([p[1] for p in cfg["presa"]])) / cell
lab, n = nd.label(R & ~cola, C.S8)                    # el río de las colas no es parte del valle hondo: va aparte
if n:
    # la mancha de la presa: la mayor de las que llegan a menos de 600 m de la presa (pegada al muro puede haber alguna suelta de pocas celdas)
    ys, xs = np.nonzero(R); dd = np.hypot(xs - px, ys - py) * cell; cerca = np.unique(lab[ys, xs][dd <= 600])
    if not cerca.size:
        raise SystemExit("la parte nunca vista en seco no llega a la presa: revisar")
    tam = np.bincount(lab.ravel(), minlength=n + 1); lp = int(cerca[np.argmax(tam[cerca])]); Rp = lab == lp
    j = np.argmin(np.where(lab[ys, xs] == lp, dd, np.inf)); yp, xp = int(ys[j]), int(xs[j])
else:
    Rp = np.zeros_like(R)
Rc = R & cola; R = R & ~cola
z_presa = float(cfg["cauce_oficial"]) - OFF
T0 = np.where(av, S, z)
if TP:
    T0[tp] = TP["z"][tp]
T0 = C.rellena(T0, hueco)
est = np.zeros_like(R)
if Rp.any():
    # para que el eje vaya por el centro del valle y no pegado a una orilla: se baja hacia la presa por el camino más barato,
    # y pasar cerca de la orilla sale caro
    from skimage.graph import MCP_Geometric
    d_or = nd.distance_transform_edt(Rp)
    coste = np.where(Rp, 1.0 / (d_or + 0.5) ** 2, np.inf)
    # si la presa es posterior a 1956, el vuelo americano enseña por dónde iba el río: el eje va por ahí y no por el centro
    eje56 = None
    if cfg.get("cauce56", True):
        import cauce56
        eje56, i56 = cauce56.eje(d0, Rp, (yp, xp), e0, n1, cell, log, modo=cfg.get("cauce56_modo", "oscuro"), pasa=cfg.get("cauce56_pasa"))
    if eje56:
        ey, ex = np.array(eje56).T; coste[ey, ex] = 1e-5
        e56 = np.zeros_like(R); e56[ey, ex] = True; np.save(M + "eje56.npy", e56); A56 = i56
    elif os.path.exists(M + "eje56.npy"):
        os.remove(M + "eje56.npy")
    cam, _ = MCP_Geometric(coste, fully_connected=True).find_costs([(yp, xp)])
    cam = np.where(Rp & np.isfinite(cam), cam, np.nan)
    T0[Rp] = z_presa + (z_min - 0.05 - z_presa) * (cam[Rp] / np.nanmax(cam)) ** 0.5
T0[R & ~Rp] = C.cuenco_suelto(R & ~Rp, z_min, cell)[R & ~Rp]
T0[Rc] = (zrio - RIO_BAJO)[Rc]                       # cauce del río en la cola, nunca visto en seco
T0 = C.rellena(T0, np.ones_like(R))
sem = np.zeros_like(R)
if Rp.any():
    sem[yp, xp] = True
else:
    yy, xx = np.nonzero(av); j = np.argmin((xx - px) ** 2 + (yy - py) ** 2); yp, xp = int(yy[j]), int(xx[j]); sem[yp, xp] = True
T0m = np.where(muro, 9999., T0)
padre, acum = rios.red(T0m, sem)
A = dict(z_min=z_min, v_min=v_min, z_presa=z_presa, zFull=zFull, off=OFF, presa_celda=[xp, yp])
A["huecos_en_agua_fija_ha"] = HUECOS_R
A["angosturas_unidas_ha"] = PUENTES_R
if TP:
    A["tierra_plana"] = TP["info"]
T = T0.copy(); eje = np.zeros_like(R)
if Rp.any():
    acum_min = 1.5e6 / (cell * cell)                 # cauces con más de 1,5 km2 de cuenca dentro del marco
    # cotas conocidas del cauce antiguo ("cotas_cauce": [{n, celda [x, y], z}] en marco.json): el perfil del eje pasa por ellas
    anclas = [(q["celda"][1], q["celda"][0], float(q["z"]) - OFF) for q in cfg.get("cotas_cauce", [])]
    Zv, eje, iv = C.valle(Rp, Rp & (acum >= acum_min), padre, z_min, z_presa, yp * W + xp, cell, v_min, log=log, anclas=anclas)
    if anclas:
        A_anclas = [dict(n=q["n"], z=float(q["z"])) for q in cfg["cotas_cauce"]]
    T[Rp] = Zv[Rp]; A["valle"] = iv
    # Con una tabla oficial detallada por debajo de lo medido (Mequinenza: la batimetría de 2022, metro a metro), el valle estimado se
    # reparte en altura como dice la tabla: la celda que está en el tanto por ciento más hondo del valle toma la cota por debajo de la cual
    # la tabla da ese tanto por ciento de la superficie. El dibujo no cambia (lo más hondo sigue en el cauce); cambian las honduras, que
    # así suman a cada cota las hectáreas oficiales.
    OFh = cfg.get("curva_oficial")
    if OFh:
        po_ = np.array(sorted(OFh["puntos"]), float); po_[:, 0] += float(OFh.get("dato", 0.0))
        if int((po_[:, 0] < z_min - 0.5).sum()) >= 8:
            from scipy.interpolate import PchipInterpolator
            zg_ = np.linspace(po_[0, 0], z_min, 600)
            if OFh.get("superficie_ha") and len(OFh["superficie_ha"]) == len(po_):
                Ag_ = np.interp(zg_, po_[:, 0], np.asarray(OFh["superficie_ha"], float))
            else:
                Ag_ = np.maximum(PchipInterpolator(po_[:, 0], po_[:, 1]).derivative()(zg_), 0.0)
            Ag_ = np.maximum.accumulate(Ag_) + np.linspace(0, 1e-6, len(zg_)); q_ = Ag_ / Ag_[-1]
            zv_ = T[Rp].astype(np.float64); o_ = np.argsort(zv_, kind="stable"); r_ = np.empty(len(zv_)); r_[o_] = (np.arange(len(zv_)) + 0.5) / len(zv_)
            zn_ = np.interp(r_, q_, zg_); dif_ = zn_ - zv_
            T[Rp] = zn_.astype(np.float32)
            A["valle"]["hipso_oficial"] = dict(puntos=int((po_[:, 0] < z_min - 0.5).sum()), cambio_medio=float(np.abs(dif_).mean()), cambio_max=float(np.abs(dif_).max()),
                                               fondo=float(zn_.min()), ha_oficial=float(Ag_[-1]) if OFh.get("superficie_ha") else None)
            log(f"valle repartido en altura como la tabla oficial ({A['valle']['hipso_oficial']['puntos']} puntos por debajo de {z_min:.1f} m): las cotas cambian {np.abs(dif_).mean():.2f} m de media "
                f"y {np.abs(dif_).max():.1f} m como mucho; lo más hondo queda a {zn_.min():.1f} m")
    # Cotas del suelo del valle leídas en un mapa anterior a la presa ("cotas_mapa": [{n, celda [x, y], z}] en marco.json; "cotas_mapa_dif": lo que
    # ese mapa queda por encima del relieve del IGN donde se han podido comparar; "cotas_mapa_radio": alcance en metros, 600). El fondo estimado se
    # acerca a cada cota alrededor de su punto (peso gaussiano), sin subir del suelo de lo medido ni bajar del cauce de la presa. Los puntos que
    # caen fuera de lo estimado no cambian nada: sirven de contraste y se apuntan. Embalse del Ebro: un valle casi llano que el eje recto dejaba
    # 9 m más hondo de la cuenta en Quintanilla de Valdearroyo.
    CM = cfg.get("cotas_mapa")
    if CM:
        dif_ = float(cfg.get("cotas_mapa_dif", 0.0)); Lr_ = float(cfg.get("cotas_mapa_radio", 600.0)) / cell
        yy_, xx_ = np.mgrid[0:H, 0:W].astype(np.float32); num_ = np.zeros((H, W), np.float32); den_ = np.zeros((H, W), np.float32); I_ = []
        for q in CM:
            x_, y_ = int(q["celda"][0]), int(q["celda"][1]); zt_ = float(q["z"]) - dif_
            v_ = T[max(0, y_ - 2):y_ + 3, max(0, x_ - 2):x_ + 3]; z0_ = float(np.nanmedian(v_)); dentro_ = bool(Rp[max(0, y_ - 2):y_ + 3, max(0, x_ - 2):x_ + 3].mean() > 0.5)
            I_.append(dict(n=q["n"], z_mapa=float(q["z"]), z_ign=round(zt_, 2), antes=round(z0_, 2), estimado=dentro_))
            if dentro_:
                w_ = np.exp(-((xx_ - x_) ** 2 + (yy_ - y_) ** 2) / (Lr_ * Lr_)); num_ += w_ * (min(zt_, z_min - 0.1) - z0_); den_ += w_
        corr_ = num_ / (den_ + 0.1)
        T[Rp] = np.clip(T[Rp] + corr_[Rp], z_presa, z_min - 0.1)
        for q_ in I_:
            x_, y_ = [int(v) for v in next(c["celda"] for c in CM if c["n"] == q_["n"])]
            q_["despues"] = round(float(np.nanmedian(T[max(0, y_ - 2):y_ + 3, max(0, x_ - 2):x_ + 3])), 2)
        A["cotas_mapa"] = dict(dif=dif_, radio=Lr_ * cell, puntos=I_, cambio_medio=float(np.abs(corr_[Rp]).mean()), cambio_max=float(np.abs(corr_[Rp]).max()))
        log(f"cotas del mapa antiguo: {sum(1 for q_ in I_ if q_['estimado'])} puntos dentro de lo estimado y {sum(1 for q_ in I_ if not q_['estimado'])} de contraste; el fondo estimado cambia "
            f"{np.abs(corr_[Rp]).mean():.2f} m de media y {np.abs(corr_[Rp]).max():.1f} m como mucho")
        for q_ in I_:
            log(f"   {q_['n']}: mapa {q_['z_mapa']:.0f} (= {q_['z_ign']:.1f} del IGN); relieve antes {q_['antes']:.1f}, después {q_['despues']:.1f}" + ("" if q_["estimado"] else " (medido: contraste)"))
    if eje56:
        A["cauce56"] = A56
    if anclas:
        A["cotas_cauce"] = A_anclas
    A["valle"]["vol_final"] = float((z_min - T[Rp]).sum() * cell * cell / 1e6)
fuente = np.zeros((H, W), np.uint8)
fuente[av & np.isfinite(S)] = 1
fuente[R | Rc | hueco] = 2
if "franja1" in F:                                   # lo que solo vio seco la imagen más baja (fondo.py, "piso_franja"): se sabe entre qué dos cotas está, no cuál
    fr1 = a2(F["franja1"], False, bool) & av & (fuente == 1); fuente[fr1] = 2; A["franja1_ha"] = float(fr1.sum() * cell * cell / 1e4)
    log(f"franja de la imagen más baja: {A['franja1_ha']:.0f} ha repartidas entre dos orillas; se dibujan como estimadas")
fuente[tpa] = 1; fuente[tpn] = 2                     # tierra aplanada: la orilla sale del satélite y el resto, del modelo Copernicus (estimado)
# 3b. brazos estrechos (menos de 120 m de agua de orilla a orilla el día del vuelo): ahí el satélite da el fondo alto.
#     Misma corrección que llevan los embalses ya publicados (generador/brazos.py): solo baja, y lo que cambia queda como estimado.
sys.path.insert(0, cfg.get("generador", "/home/user/mi-pantano/generador"))
import brazos
zB, zE = float(cfg["zBase"]), int(cfg["zEsc"])
agua0 = av & (fuente > 0)
Zb = np.where(agua0 | (fuente == 0), T, np.nan).astype(np.float64)
vb = np.clip(np.round((Zb - zB) * zE), 1, 4094).astype(int)
nb, cambia, mirado = brazos.corrige(dict(cell=cell, zPozo=z_min, zBase=zB, zEsc=zE), vb, fuente.astype(int), Zb, T.astype(np.float64))
cambia &= agua0 & np.isfinite(nb)
A["brazos"] = dict(ha_miradas=float(mirado.sum() * cell * cell / 1e4), ha=float(cambia.sum() * cell * cell / 1e4),
                   baja_media=float((T[cambia] - nb[cambia]).mean()) if cambia.any() else 0.0, baja_max=float((T[cambia] - nb[cambia]).max()) if cambia.any() else 0.0)
log("brazos estrechos:", A["brazos"])
T[cambia] = nb[cambia]; fuente[cambia] = 2
# 3b2. en los tramos de cola nada que no sea láser queda más de RIO_BAJO metros por debajo de la cota de llegada del embalse: lo que
#      las imágenes dan más hondo ahí es el río (más ancho o más estrecho según el caudal), no el embalse
m = cola & (fuente > 0) & (T < zrio - RIO_BAJO)
A["cola"] = dict(ha=float(cola.sum() * cell * cell / 1e4), ha_cauce=float((Rc | m).sum() * cell * cell / 1e4), sube_hm3=float((zrio - RIO_BAJO - T)[m].sum() * cell * cell / 1e6),
                 sube_max=float((zrio - RIO_BAJO - T)[m].max()) if m.any() else 0.0, rio_bajo=RIO_BAJO)
log("río de las colas:", A["cola"])
T[m] = (zrio - RIO_BAJO)[m]; fuente[m] = 2
# 3c. coherencia con el río: lo estimado no puede quedar más de POZA metros por debajo de su desagüe hacia la presa. Una poza del río, o la
#     charca que retiene un dique, sigue con agua aunque el embalse baje: las imágenes no la ven secarse nunca y su fondo sale de una
#     suposición (un cuenco, el fondo de un brazo), así que un hoyo más hondo que eso es falso.
#     Lo que las imágenes SÍ han visto secarse al bajar el embalse (fuente 1) no es una charca retenida: el agua de esa celda sigue al
#     embalse hasta esa cota, luego su desagüe de verdad no está más alto, diga lo que diga el relieve. Los umbrales que el relieve pone en
#     medio son falsos: rampas donde se juntan dos vuelos del láser con el embalse a distinta altura, cauces más estrechos que una celda
#     (en el brazo del Aliste, en Ricobayo, aplanaban 130 ha de cauce hasta 17 m por encima de lo que dan las imágenes). Por eso:
#      - a las celdas de satélite no se les aplica la regla;
#      - el desagüe de una celda estimada tampoco está más alto que la celda de satélite más baja a la que llega sin salir de lo estimado
#        (d2): si esa se secó con el embalse a esa cota, el agua de al lado también bajó hasta ahí.
POZA = float(cfg.get("poza_max", 2.0))
Tm = np.where(muro, 9999., T).astype(np.float64)
if pu.any():                                         # un puente antiguo que el embalse tapa es fondo, pero el agua pasa por sus ojos: no hace de presa
    ab = nd.minimum_filter(Tm, 7); Tm[pu & ~muro] = ab[pu & ~muro]
padre2, _, orden2 = rios.red(Tm, sem, con_orden=True)
des = rios.desague(Tm, padre2, orden2)
sat = (fuente == 1) & ~muro; estim = (fuente == 2) & ~muro
# cota a la que cada celda de satélite deja salir el agua: la suya, o la media de las de satélite que la rodean si es más alta (una celda
# suelta con la cota baja por ruido no abre un desagüe)
ns_ = nd.uniform_filter(sat.astype(np.float32), 3); ms_ = nd.uniform_filter(np.where(sat, T, 0).astype(np.float32), 3) / np.maximum(ns_, 1e-6)
sale = np.where(estim, T, np.where(sat, np.maximum(T, ms_), 9999.)).astype(np.float64)
d2 = AL._desague(np.ascontiguousarray(sale), np.ascontiguousarray(estim))
des_ef = np.where(estim, np.minimum(des, d2), T)
hoyo = np.where(estim, des_ef - T, 0.0)
m = hoyo > POZA
antes = (fuente > 0) & (des - T > POZA)               # lo que allanaba la regla sin mirar las imágenes
A["pozas"] = dict(ha=float(m.sum() * cell * cell / 1e4), hm3=float((hoyo[m] - POZA).sum() * cell * cell / 1e6), max_m=float(hoyo.max()), tope=POZA,
                  ha_relieve=float(antes.sum() * cell * cell / 1e4), ha_satelite=float((antes & sat).sum() * cell * cell / 1e4),
                  ha_desague_rebajado=float((estim & (d2 < des - 0.01) & (des - T > POZA)).sum() * cell * cell / 1e4),
                  rebaja_max=float(np.where(estim & (des - T > POZA), des - des_ef, 0.0).max()))
log("hoyos falsos (pozas del río y charcas que las imágenes no han visto secarse):", A["pozas"])
np.save(M + "hoyo.npy", np.where(m, hoyo, 0).astype(np.float32))   # para revisar: cuánto se ha subido cada celda
T[m] = (des_ef[m] - POZA).astype(T.dtype); fuente[m] = 2
des = np.where(estim, des_ef, des)
np.save(M + "desague.npy", des.astype(np.float32))
# 4. vaso: unido al embalse, hasta 2 m por encima del lleno
vaso = C.vaso(np.where(muro, 9999., T), (yp, xp), zFull + 2.0)
# 4b. Con una tabla oficial de superficies que baja por debajo del agua del vuelo (Mequinenza), la orilla de satélite se reparte en altura
#     como dice la tabla. Las imágenes dan el orden en que se secan las celdas al bajar el embalse, y ese orden se respeta; pero la cota que
#     sale de ellas queda alta (una celda de 15 m a medio mojar cuenta como tierra, y bajo los árboles de la orilla el satélite no ve el
#     agua: en Mequinenza, 0,7 m de media y la mitad de la cola pegada al agua del vuelo). Por eso la celda que ocupa el puesto n, de más
#     honda a más somera, toma la cota por debajo de la cual la tabla oficial, descontado lo que ya es láser o estimado, da n celdas.
#     Topes: por arriba, el agua del día del vuelo menos 10 cm; por abajo, en las colas, el cauce del río (lo que toca ese suelo es cauce).
#     Las celdas que las imágenes daban por encima del agua del vuelo y acaban a más de 1 m por debajo quedan como estimadas: de ellas
#     solo se sabe que estaban mojadas ese día.
#     Con una tabla propia (lib/tabla_propia.py: embalse aplanado, sin tabla oficial) no se hace: sus superficies salen de las mismas
#     imágenes y por abajo son una extrapolación. En Alcántara el reparto hundía la orilla 4,5 m de más, medido contra el relieve de
#     radar; ahí la orilla ya viene corregida con lo medido sobre ese relieve (fondo.py). Se puede forzar con "orilla_oficial": true.
OFh = cfg.get("curva_oficial")
if OFh and cfg.get("orilla_oficial", not OFh.get("propia", False)):
    po_ = np.array(sorted(OFh["puntos"]), float); po_[:, 0] += float(OFh.get("dato", 0.0))
    P = vaso & av & (fuente == 1) & ~muro
    hc_ = cell * cell / 1e4
    # "orilla_puntos_min" (marco.json): cuántos puntos de la tabla tienen que caer entre el suelo de lo medido y el agua del vuelo (8 por
    # defecto). Santa Teresa: la tabla del plan del Duero va de 5 en 5 m y solo caen 4, pero trae la superficie de cada uno y sus volúmenes
    # casan con ella (al 3 %): sin el reparto al mapa le faltaba el 6 % del volumen, lo que se dejan las imágenes en la orilla.
    if P.sum() * hc_ > 50 and int(((po_[:, 0] > z_min) & (po_[:, 0] < float(nivel[P].max()))).sum()) >= int(cfg.get("orilla_puntos_min", 8)):
        zg_ = np.arange(z_min - 0.5, float(nivel[P].max()) - 0.1 + 1e-6, 0.01)
        if OFh.get("superficie_ha") and len(OFh["superficie_ha"]) == len(po_):
            Ao_ = np.interp(zg_, po_[:, 0], np.asarray(OFh["superficie_ha"], float))
        else:
            from scipy.interpolate import PchipInterpolator
            Ao_ = np.maximum(PchipInterpolator(po_[:, 0], po_[:, 1]).derivative()(zg_), 0.0) * 100.0
        clave_ = g_orilla[P].astype(np.float64); tope_ = (nivel[P] - 0.1).astype(np.float64)
        cp_ = cola[P]; suelo_ = np.full(len(clave_), z_min - 0.5); suelo_[cp_] = np.maximum(suelo_[cp_], (zrio - RIO_BAJO)[P][cp_].astype(np.float64))
        suelo_ = np.minimum(suelo_, tope_)
        zv_ = T[P].astype(np.float64); zn_ = zv_.copy(); libre_ = np.ones(len(zv_), bool); Tf_ = T[vaso & ~P].astype(np.float64)
        for vuelta_ in range(6):
            fijo_ = np.sort(np.concatenate([Tf_, zn_[~libre_]]))
            obj_ = Ao_ / hc_ - np.searchsorted(fijo_, zg_)        # celdas libres que tiene que haber por debajo de cada cota
            # lo que le falta al valle estimado para llegar a la superficie oficial en z_min se reparte en los primeros metros de orilla
            f0_ = max(float(np.interp(z_min, zg_, obj_)), 0.0)
            obj_ = np.maximum.accumulate(np.clip(obj_ - f0_ * np.clip((z_min + 1.5 - zg_) / 2.0, 0, 1), 0, None)) + np.linspace(0, 1e-6, len(zg_))
            i_ = np.nonzero(libre_)[0]; o_ = i_[np.argsort(clave_[i_], kind="stable")]
            zn_[o_] = np.interp(np.arange(len(o_)) + 0.5, obj_, zg_)
            mal_ = libre_ & ((zn_ > tope_) | (zn_ < suelo_))
            zn_ = np.clip(zn_, suelo_, tope_)
            if not mal_.any():
                break
            libre_ &= ~mal_
        dif_ = zn_ - zv_
        T[P] = zn_.astype(T.dtype)
        e1_ = (clave_ >= tope_) & (tope_ - zn_ > 1.0); e2_ = cp_ & (zn_ <= suelo_ + 1e-6) & (dif_ < -0.005)
        m = np.zeros_like(P); m[P] = e1_ | e2_; fuente[m] = 2
        A["orilla_oficial"] = dict(ha=float(P.sum() * hc_), vueltas=vuelta_ + 1, cambio_medio=float(dif_.mean()), cambio_mediana=float(np.median(dif_)),
                                   cambio_p5=float(np.percentile(dif_, 5)), cambio_p95=float(np.percentile(dif_, 95)), baja_max=float(-dif_.min()), sube_max=float(dif_.max()),
                                   ha_en_tope=float((zn_ >= tope_ - 1e-6).sum() * hc_), ha_en_suelo=float(e2_.sum() * hc_), ha_estimadas=float(e1_.sum() * hc_),
                                   falta_en_z_min_ha=float(f0_ * hc_), hm3=float(-dif_.sum() * cell * cell / 1e6))
        log("orilla de satélite repartida en altura como la tabla oficial:", A["orilla_oficial"])
T = T.astype(np.float32)
np.save(M + "T.npy", T); np.save(M + "fuente.npy", np.where(vaso, fuente, 0).astype(np.uint8)); np.save(M + "vaso.npy", vaso); np.save(M + "eje.npy", eje)
np.save(M + "padre0.npy", padre); np.save(M + "acum0.npy", acum.astype(np.float32))
lleno = vaso & (T <= zFull)
ha = lambda m: float(m.sum() * cell * cell / 1e4)
A.update(ha_lleno=ha(lleno), ha_laser=ha(lleno & (fuente == 0)), ha_sat=ha(lleno & (fuente == 1)), ha_est=ha(lleno & (fuente == 2)), ha_huecos=ha(hueco),
         vol_mapa=float((zFull - T[lleno]).sum() * cell * cell / 1e6), z_fondo=float(T[vaso].min()))
json.dump(A, open(M + "a.json", "w"), indent=1)
log(json.dumps(A, indent=1)); log(round(time.time() - t0), "s")
