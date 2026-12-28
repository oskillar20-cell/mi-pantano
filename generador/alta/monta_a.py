"""Paso A del alta de un embalse: relieve completo (láser + satélite + parte honda estimada) y vaso.
Uso: python3 monta_a.py <id>   Deja en dat/<id>/m/: T.npy (relieve de todo el marco, alturas del IGN), fuente.npy (0 láser, 1 satélite,
2 estimado), vaso.npy, eje.npy, a.json (cotas y cuentas)."""
import sys, os, json, time, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import compone as C, agua_laser as AL, rios
from scipy import ndimage as nd

ide = sys.argv[1]; d0 = f"dat/{ide}/"; M = d0 + "m/"; os.makedirs(M, exist_ok=True)
cfg = json.load(open(d0 + "marco.json")); e0, n1, W, H, cell = cfg["marco"]
OFF = float(cfg.get("off", 0.0)); zFull = float(cfg.get("zfull_ign", cfg["nmn_oficial"] - OFF))
z = np.load(d0 + f"z{cell}.npy"); av = np.load(d0 + "agua_vuelo.npy"); roi = np.load(d0 + "roi.npy"); muro = np.load(d0 + "muro.npy")
F = np.load(d0 + "fondo_sat.npz"); INFO = json.load(open(d0 + "fondo_info.json"))
z_min, v_min = INFO["z_min"], INFO["v_min"]
def log(*a):
    print(*a, flush=True)
def a2(v, vacio=np.nan, tipo=np.float32):
    Z = np.full(roi.shape, vacio, tipo); Z[roi] = v; return Z

t0 = time.time()
# 1. cota del agua del día del vuelo en cada sitio
if os.path.exists(M + "nivel.npy"):
    nivel = np.load(M + "nivel.npy")
else:
    z5 = np.load(d0 + "c1_5.npy"); k = int(round(cell / 5)); vm = np.load(d0 + "vaso_max.npy")
    a5, _ = AL.agua(z5, np.kron(vm, np.ones((k, k), bool)), log=log)
    nivel = C.nivel_vuelo(z5, a5, k); np.save(M + "nivel.npy", nivel); del z5, a5
# 2. satélite bajo el agua del vuelo
fu = a2(F["fuente"], 0, np.uint8); zc = a2(F["zc"])
S = np.where(av & ((fu == 1) | (fu == 2)), np.minimum(zc, nivel - 0.1), np.nan)
R = av & (fu == 3)                                   # nunca vista en seco
hueco = av & ~R & ~np.isfinite(S)                    # sin dato de satélite (pocas celdas sueltas)
# alisado muy ligero (no mejora ni empeora la cota, quita el escalonado de los niveles), con el láser de la orilla como apoyo
ctx = np.where(av, S, z)
ctx[R] = np.nan
g = C.gauss_nan(ctx, 0.7)
S = np.where(np.isfinite(S), np.minimum(g, nivel - 0.1), np.nan)
# 3. parte nunca vista en seco: componente de la presa -> valle; charcos sueltos -> cuenco
px = (np.mean([p[0] for p in cfg["presa"]]) - e0) / cell; py = (n1 - np.mean([p[1] for p in cfg["presa"]])) / cell
lab, n = nd.label(R, C.S8)
if n:
    ys, xs = np.nonzero(R); j = np.argmin((xs - px) ** 2 + (ys - py) ** 2); yp, xp = int(ys[j]), int(xs[j])
    if np.hypot(xs[j] - px, ys[j] - py) * cell > 600:
        raise SystemExit("la parte nunca vista en seco no llega a la presa: revisar")
    Rp = lab == lab[yp, xp]
else:
    Rp = np.zeros_like(R)
z_presa = float(cfg["cauce_oficial"]) - OFF
T0 = np.where(av, S, z)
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
        eje56, i56 = cauce56.eje(d0, Rp, (yp, xp), e0, n1, cell, log)
    if eje56:
        ey, ex = np.array(eje56).T; coste[ey, ex] = 1e-5
        e56 = np.zeros_like(R); e56[ey, ex] = True; np.save(M + "eje56.npy", e56); A56 = i56
    elif os.path.exists(M + "eje56.npy"):
        os.remove(M + "eje56.npy")
    cam, _ = MCP_Geometric(coste, fully_connected=True).find_costs([(yp, xp)])
    cam = np.where(Rp & np.isfinite(cam), cam, np.nan)
    T0[Rp] = z_presa + (z_min - 0.05 - z_presa) * (cam[Rp] / np.nanmax(cam)) ** 0.5
T0[R & ~Rp] = C.cuenco_suelto(R & ~Rp, z_min, cell)[R & ~Rp]
T0 = C.rellena(T0, np.ones_like(R))
sem = np.zeros_like(R)
if Rp.any():
    sem[yp, xp] = True
else:
    yy, xx = np.nonzero(av); j = np.argmin((xx - px) ** 2 + (yy - py) ** 2); yp, xp = int(yy[j]), int(xx[j]); sem[yp, xp] = True
T0m = np.where(muro, 9999., T0)
padre, acum = rios.red(T0m, sem)
A = dict(z_min=z_min, v_min=v_min, z_presa=z_presa, zFull=zFull, off=OFF, presa_celda=[xp, yp])
T = T0.copy(); eje = np.zeros_like(R)
if Rp.any():
    acum_min = 1.5e6 / (cell * cell)                 # cauces con más de 1,5 km2 de cuenca dentro del marco
    Zv, eje, iv = C.valle(Rp, Rp & (acum >= acum_min), padre, z_min, z_presa, yp * W + xp, cell, v_min, log=log)
    T[Rp] = Zv[Rp]; A["valle"] = iv
    if eje56:
        A["cauce56"] = A56
    A["valle"]["vol_final"] = float((z_min - T[Rp]).sum() * cell * cell / 1e6)
fuente = np.zeros((H, W), np.uint8)
fuente[av & np.isfinite(S)] = 1
fuente[R | hueco] = 2
# 3b. brazos estrechos (menos de 120 m de agua de orilla a orilla el día del vuelo): ahí el satélite da el fondo alto.
#     Misma corrección que llevan los embalses ya publicados (generador/brazos.py): solo baja, y lo que cambia queda como estimado.
sys.path.insert(0, cfg.get("generador", "/home/user/mi-pantano/generador"))
import brazos
zB, zE = float(cfg["zBase"]), 50
agua0 = av & (fuente > 0)
Zb = np.where(agua0 | (fuente == 0), T, np.nan).astype(np.float64)
vb = np.clip(np.round((Zb - zB) * zE), 1, 4094).astype(int)
nb, cambia, mirado = brazos.corrige(dict(cell=cell, zPozo=z_min, zBase=zB, zEsc=zE), vb, fuente.astype(int), Zb, T.astype(np.float64))
cambia &= agua0 & np.isfinite(nb)
A["brazos"] = dict(ha_miradas=float(mirado.sum() * cell * cell / 1e4), ha=float(cambia.sum() * cell * cell / 1e4),
                   baja_media=float((T[cambia] - nb[cambia]).mean()) if cambia.any() else 0.0, baja_max=float((T[cambia] - nb[cambia]).max()) if cambia.any() else 0.0)
log("brazos estrechos:", A["brazos"])
T[cambia] = nb[cambia]; fuente[cambia] = 2
# 3c. coherencia con el río: lo que no es láser no puede quedar más de POZA metros por debajo de su desagüe hacia la presa.
#     El satélite solo ve hasta dónde llega el agua del embalse; por debajo del desagüe no sabe nada (una poza del río, o la charca
#     que retiene un dique, sigue con agua aunque el embalse baje), así que un hoyo más hondo que eso es falso. Queda como estimado.
POZA = float(cfg.get("poza_max", 2.0))
Tm = np.where(muro, 9999., T).astype(np.float64)
padre2, _, orden2 = rios.red(Tm, sem, con_orden=True)
des = rios.desague(Tm, padre2, orden2)
hoyo = np.where(fuente > 0, des - T, 0.0)
m = hoyo > POZA
A["pozas"] = dict(ha=float(m.sum() * cell * cell / 1e4), hm3=float((hoyo[m] - POZA).sum() * cell * cell / 1e6), max_m=float(hoyo.max()), tope=POZA)
log("hoyos falsos (pozas del río y charcas vistas por el satélite):", A["pozas"])
T[m] = (des[m] - POZA).astype(T.dtype); fuente[m] = 2
np.save(M + "desague.npy", des.astype(np.float32))
# 4. vaso: unido al embalse, hasta 2 m por encima del lleno
vaso = C.vaso(np.where(muro, 9999., T), (yp, xp), zFull + 2.0)
T = T.astype(np.float32)
np.save(M + "T.npy", T); np.save(M + "fuente.npy", np.where(vaso, fuente, 0).astype(np.uint8)); np.save(M + "vaso.npy", vaso); np.save(M + "eje.npy", eje)
np.save(M + "padre0.npy", padre); np.save(M + "acum0.npy", acum.astype(np.float32))
lleno = vaso & (T <= zFull)
ha = lambda m: float(m.sum() * cell * cell / 1e4)
A.update(ha_lleno=ha(lleno), ha_laser=ha(lleno & (fuente == 0)), ha_sat=ha(lleno & (fuente == 1)), ha_est=ha(lleno & (fuente == 2)), ha_huecos=ha(hueco),
         vol_mapa=float((zFull - T[lleno]).sum() * cell * cell / 1e6), z_fondo=float(T[vaso].min()))
json.dump(A, open(M + "a.json", "w"), indent=1)
log(json.dumps(A, indent=1)); log(round(time.time() - t0), "s")
