#!/usr/bin/env python3
"""Estructuras del fondo de un embalse, sacadas del relieve del fondo (dat/<id>/m/T.npy) donde está medido (láser o satélite):
  pu  puntas: salientes de la orilla que se repiten nivel a nivel al bajar el agua; [f, largo_m, x,y,z, x,y,z, ...] de arriba abajo
  po  pozas: hoyos cerrados del fondo medido con láser; [x, y, fondo, desagüe, hondo_m, m2]
  co  collados: el paso más bajo entre un alto sumergido y el terreno de al lado; [x, y, cota, cima, nº de alto, metros a la cima, f]
  ba  barras: altos alargados; [x, y, cresta, base, largo_m, ancho_m, rumbo, nº de alto, f]
  cu  curvas del cauce antiguo; [x, y, fondo o -999, grados, lado de fuera (0 norte ... 7 noroeste), clase del cauce, f, nombre]
x, y en celdas del mapa; cotas del modelo; f: 0 láser, 1 satélite. Donde el fondo es estimado no se marca nada.
Necesita out/<id>/datos.json (altos y cauces). Deja out/<id>/estr.json; alta_app.py lo mete en el estr.json de la app.
Uso: python3 monta_estr.py <id>"""
import sys, json, os
sys.path.insert(0, "/home/user/alta/lib")
import numpy as np
from scipy import ndimage as nd
import rios

ide = sys.argv[1]
d0 = f"/home/user/alta/dat/{ide}/"; M = d0 + "m/"; O = f"/home/user/alta/out/{ide}/"
cfg = json.load(open(d0 + "marco.json")); e0, n1, W, H, cell = cfg["marco"]
D = json.load(open(O + "datos.json")); zFull = float(D["zFull"])
T = np.load(M + "T.npy").astype(np.float32); vaso = np.load(M + "vaso.npy"); fuente = np.load(M + "fuente.npy")
muro = np.load(d0 + "muro.npy")
def log(*a): print(*a, flush=True)
r1 = lambda v: round(float(v), 1)
E = dict(pu=[], po=[], co=[], ba=[], cu=[])

# ---------------------------------------------------------------- 1. puntas
RAD = max(3, int(round(120 / cell))); TAM = 2 * RAD + 1          # se mira la orilla en un cuadro de unos 240 m
UMBRAL = 0.68                                                    # parte de agua alrededor para que la orilla sea un saliente
SALTO = int(round(180 / cell))                                   # lo más que se mueve la punta al bajar un metro el agua
lleno = vaso & (T < zFull); z_min = float(T[lleno].min())
cadenas = []; vivas = []
for k, z in enumerate(np.arange(zFull, z_min + 1.0, -1.0)):
    agua = vaso & (T < z); lab, n = nd.label(agua)
    if n == 0: break
    tam = np.bincount(lab.ravel()); tam[0] = 0; princ = lab == int(tam.argmax())
    if princ.sum() * cell * cell < 5e4: break
    labt, nt = nd.label(~princ); bor = np.unique(np.concatenate([labt[0], labt[-1], labt[:, 0], labt[:, -1]])); bor = bor[bor > 0]
    firme = np.isin(labt, bor)                                   # tierra unida al borde del mapa: las islas no cuentan
    orilla = firme & nd.binary_dilation(princ)
    c = nd.uniform_filter(princ.astype(np.float32), TAM, mode="constant")
    cm = np.where(orilla & (c >= UMBRAL), c, 0).astype(np.float32)
    pico = (cm > 0) & (cm == nd.maximum_filter(cm, size=TAM))
    lp, npk = nd.label(pico, structure=np.ones((3, 3)))
    if npk == 0:
        vivas = [v for v in vivas if k - v["k"] <= 2]; continue
    cen = nd.center_of_mass(pico, lp, np.arange(1, npk + 1)); P = [(int(round(x)), int(round(y))) for y, x in cen]
    usadas = set(); nuevas = []
    orden_ = []
    for j, (x, y) in enumerate(P):
        for i, v in enumerate(vivas):
            dd = np.hypot(x - v["p"][-1][0], y - v["p"][-1][1])
            if dd <= SALTO * (k - v["k"]): orden_.append((dd, j, i))
    orden_.sort(); hecho = set()
    for dd, j, i in orden_:
        if j in hecho or i in usadas: continue
        hecho.add(j); usadas.add(i); vivas[i]["p"].append((P[j][0], P[j][1], float(z))); vivas[i]["k"] = k
    for j, (x, y) in enumerate(P):
        if j not in hecho:
            v = dict(p=[(x, y, float(z))], k=k); cadenas.append(v); nuevas.append(v)
    vivas = [v for v in vivas if k - v["k"] <= 2] + nuevas
pu = []
for v in cadenas:
    p = [q for q in v["p"] if fuente[q[1], q[0]] != 2]
    if len(p) < 4: continue
    largo = sum(np.hypot(p[i + 1][0] - p[i][0], p[i + 1][1] - p[i][1]) for i in range(len(p) - 1)) * cell
    recto = np.hypot(p[-1][0] - p[0][0], p[-1][1] - p[0][1]) * cell; baja = p[0][2] - p[-1][2]
    if baja < 5 or largo < 120 or recto < 0.6 * largo or largo / baja > 150: continue      # ni un escalón ni un llano
    f = int(np.mean([fuente[q[1], q[0]] for q in p]) > 0.5)
    if len(p) > 9:                                               # como mucho 9 puntos, repartidos por cota
        ii = sorted(set(int(round(i)) for i in np.linspace(0, len(p) - 1, 9))); p = [p[i] for i in ii]
    pu.append((baja * min(recto, 600), [f, int(round(largo / 10) * 10)] + [u for q in p for u in (q[0] + .5, q[1] + .5, r1(q[2]))]))
pu.sort(key=lambda a: -a[0]); E["pu"] = [a[1] for a in pu[:int(cfg.get("puntas_max", 400))]]
log(f"puntas: {len(E['pu'])} de {len(pu)} cadenas buenas ({len(cadenas)} salientes seguidos); láser {sum(1 for a in E['pu'] if a[0] == 0)}, satélite {sum(1 for a in E['pu'] if a[0] == 1)}")

# ---------------------------------------------------------------- 2. pozas (solo donde el fondo es láser)
# El relieve del IGN deja los terraplenes de carreteras y vías, y sin el ojo del puente hacen de dique: antes de buscar hoyos
# se abre un paso en cada puente, a la cota más baja que tenga cerca.
Tp = np.where(muro, 9999., T).astype(np.float64); r_ = int(round(105 / cell))
for q in D.get("pois", []):
    if q.get("t") != "puente": continue
    x, y = int(q["x"]), int(q["y"]); y0, y1, x0, x1 = max(0, y - r_), min(H, y + r_ + 1), max(0, x - r_), min(W, x + r_ + 1)
    v = Tp[y0:y1, x0:x1]; v[v < 9000] = np.minimum(v[v < 9000], np.percentile(v[v < 9000], 5))
sem = np.zeros((H, W), bool); sem[D["presa"][1], D["presa"][0]] = True
padre, _, orden = rios.red(Tp, sem, con_orden=True); des = rios.desague(Tp, padre, orden)
hoyo = np.where(vaso & (fuente == 0) & (Tp < 9000), des - Tp, 0.0)
lab, n = nd.label(hoyo >= 0.3)
if n:
    idx = np.arange(1, n + 1); mx = nd.maximum(hoyo, lab, idx); ar = nd.sum(np.ones_like(hoyo), lab, idx) * cell * cell
    pos = nd.maximum_position(hoyo, lab, idx)
    for i in np.argsort(-mx * ar):
        if mx[i] < 1.0 or ar[i] < max(900, 4 * cell * cell): continue
        y, x = pos[i]; s = float(des[y, x])
        if s > zFull + 0.5: continue
        E["po"].append([x + .5, y + .5, r1(T[y, x]), r1(s), r1(mx[i]), int(round(ar[i] / 100) * 100)])
    E["po"] = E["po"][:40]
log(f"pozas: {len(E['po'])}")

# ---------------------------------------------------------------- 3. collados y barras, de los altos sumergidos
idx = np.flatnonzero(vaso.ravel()); T64 = T.astype(np.float64)
oc, oz, os_, oa, oi = rios.altos(T64, vaso, idx[np.argsort(-T64.ravel()[idx], kind="stable")])
por_cima = {int(c): j for j, c in enumerate(oc)}
for hmp in D.get("humps", []):
    j = por_cima.get(hmp["y"] * W + hmp["x"])
    if j is None: continue
    sy, sx = divmod(int(oi[j]), W); d = np.hypot(sx - hmp["x"], sy - hmp["y"]) * cell
    if d >= 30 and fuente[sy, sx] != 2:
        E["co"].append([sx + .5, sy + .5, r1(hmp["s"]), r1(hmp["z"]), hmp["n"], int(round(d / 10) * 10), hmp["f"]])
    # forma del alto: lo que queda por encima de su collado, unido a la cima
    r = int(min(max(4, np.sqrt(hmp["a"]) / cell * 2.5), 400)); y0, y1 = max(0, hmp["y"] - r), min(H, hmp["y"] + r + 1); x0, x1 = max(0, hmp["x"] - r), min(W, hmp["x"] + r + 1)
    sub = (T[y0:y1, x0:x1] > hmp["s"]) & vaso[y0:y1, x0:x1]; ls, _ = nd.label(sub, structure=np.ones((3, 3))); q = ls[hmp["y"] - y0, hmp["x"] - x0]
    if q == 0: continue
    yy, xx = np.nonzero(ls == q)
    if len(yy) < 6: continue
    cov = np.cov(np.stack([xx, yy]).astype(float)); val, vec = np.linalg.eigh(cov)
    L = 3.46 * np.sqrt(max(val[1], 0)) * cell; A = max(cell, 3.46 * np.sqrt(max(val[0], 0)) * cell)
    if L >= 150 and L / A >= 3 and A <= 160:
        vx, vy = vec[:, 1]; rumbo = np.degrees(np.arctan2(vx, -vy)) % 180
        E["ba"].append([r1(x0 + xx.mean() + .5), r1(y0 + yy.mean() + .5), r1(hmp["z"]), r1(hmp["s"]), int(round(L / 10) * 10), int(round(A / 5) * 5), int(round(rumbo / 5) * 5) % 180, hmp["n"], hmp["f"]])
log(f"collados: {len(E['co'])}; barras: {len(E['ba'])}")

# ---------------------------------------------------------------- 4. curvas del cauce antiguo
VENT = 150 / cell                                                # se compara el rumbo 150 m antes y 150 m después
for c in D.get("cauces", []):
    if c.get("e") or c.get("c", 0) < 2: continue
    P = np.array(c["pts"], float)
    if len(P) < 5: continue
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    if s[-1] < 2.5 * VENT: continue
    en = lambda t: np.array([np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])])
    ts = np.arange(VENT, s[-1] - VENT + 1e-6, 1.0); G = []
    for t in ts:
        a, b, d_ = en(t - VENT), en(t), en(t + VENT); u1 = b - a; u2 = d_ - b
        n1_, n2_ = np.hypot(*u1), np.hypot(*u2)
        if n1_ < 0.5 * VENT or n2_ < 0.5 * VENT: G.append(0); continue          # el cauce se enrosca dentro de la ventana
        G.append(np.degrees(np.arccos(np.clip(np.dot(u1, u2) / n1_ / n2_, -1, 1))))
    G = np.array(G); usados = []
    for i in np.argsort(-G):
        if G[i] < 60: break
        if any(abs(ts[i] - t) < 300 / cell for t in usados): continue
        usados.append(ts[i]); b = en(ts[i]); a, d_ = en(ts[i] - VENT), en(ts[i] + VENT)
        u1 = (b - a) / np.hypot(*(b - a)); u2 = (d_ - b) / np.hypot(*(d_ - b)); fuera = u1 - u2                # la orilla de fuera queda al lado contrario del giro
        o = int(round(np.degrees(np.arctan2(fuera[0], -fuera[1])) / 45)) % 8
        xi, yi = int(b[0]), int(b[1])
        if not (0 <= xi < W and 0 <= yi < H) or not vaso[yi, xi] or T[yi, xi] > zFull - 2: continue
        f = int(fuente[yi, xi]); z = -999 if f == 2 else r1(T[yi, xi])
        E["cu"].append([r1(b[0]), r1(b[1]), z, int(round(G[i] / 5) * 5), o, int(c["c"]), 0 if f == 2 else f, c.get("n", "")])
E["cu"].sort(key=lambda a: (-a[5], -a[3])); E["cu"] = E["cu"][:int(cfg.get("curvas_max", 60))]
log(f"curvas del cauce: {len(E['cu'])}")
json.dump(E, open(O + "estr.json", "w"), ensure_ascii=False, separators=(",", ":"))
log("estr.json:", os.path.getsize(O + "estr.json"), "bytes")
