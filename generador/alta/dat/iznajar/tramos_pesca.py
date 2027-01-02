"""Iznájar: dónde deja pescar la Orden de 13-01-2023 de la Junta de Andalucía (BOJA n.º 15 de 24-01-2023, anexo V.2).
Por el siluro, en este embalse solo se puede pescar desde la orilla y desde embarcación confinada, a menos de 150 m de la orilla, en siete tramos
que la Orden da por las coordenadas UTM (huso 30) de su principio y su final. Aquí se pasan al mapa:
  1. cada extremo se lleva a la celda más cercana de la orilla del embalse lleno (se avisa de cuánto se mueve);
  2. el tramo es el camino más corto entre los dos extremos siguiendo la orilla (entra en las calas y sale de ellas);
  3. el agua «de cada tramo» es la que tiene más cerca ese trozo de orilla que cualquier otro: llega hasta el centro del embalse, porque con el
     embalse bajo la orilla del día se mete hacia dentro y la franja de 150 m se mueve con ella.
Escribe sin_pesca.npy (el agua del embalse lleno que NO es de ningún tramo: va como zona de tipo 2 en extras.json), tramos.npy (número de tramo de
cada celda), tramos.json (punto para la marca de cada tramo, largo y cuánto se movió cada extremo) y tramos.png para mirarlo.
Uso: python3 dat/iznajar/tramos_pesca.py"""
import json, os, heapq, numpy as np, scipy.ndimage as nd
from PIL import Image

TR = [  # n.º, cómo lo describe la Orden (resumido), [E, N] del principio, [E, N] del final, condición
    (1, "desde la rampa del embarcadero de la Confederación hasta la desembocadura del arroyo de Los Marchantes (su margen derecha)", [377351.04, 4127040.09], [378535.64, 4128119.31], ""),
    (2, "desde la entrada del camino CP‑3 hasta la desembocadura del arroyo de la Celada (su margen derecha)", [380306.05, 4127974.92], [382094.49, 4126852.69], ""),
    (3, "desde el principio de la playa de Valdearenas hasta el cerro de Las Sauzadillas", [382311.18, 4125203.54], [386422.81, 4124014.68], ""),
    (4, "en Fuentes de Cesna (Granada), desde un punto que la Orden da solo por coordenadas hasta la desembocadura del arroyo del Molino (su margen derecha)", [389024.27, 4124044.92], [390026.91, 4123619.14], "cerrado con el embalse por debajo del 65 %"),
    (5, "en Zagra (Granada), desde la desembocadura del río Pesquera (su margen izquierda) hasta la del río Genil (su margen derecha)", [392249.77, 4123103.92], [391862.09, 4122183.62], "cerrado con el embalse por debajo del 65 %"),
    (6, "desde un punto que la Orden da solo por coordenadas hasta la entrada del arroyo de El Cerezo (su margen derecha)", [388230.28, 4123464.82], [384705.52, 4121598.60], ""),
    (7, "desde el pico de la Cruz hasta el helipuerto del muro de la presa", [380695.39, 4125781.17], [377317.95, 4126282.28], ""),
]
d0 = os.path.dirname(os.path.abspath(__file__)) + "/"; M = d0 + "m/"
cfg = json.load(open(d0 + "marco.json")); e0, n1, W, H, cell = cfg["marco"]
A = json.load(open(M + "a.json")); zFull = A["zFull"]
T = np.load(M + "T.npy"); vaso = np.load(M + "vaso.npy")
lleno = vaso & (T <= zFull)
lab, n = nd.label(lleno, structure=np.ones((3, 3))); tam = np.bincount(lab.ravel()); tam[0] = 0; ppal = lab == tam.argmax()
rell = nd.binary_fill_holes(ppal)                                   # sin islas: la orilla de fuera
borde = rell & ~nd.binary_erosion(rell, structure=np.ones((3, 3)))   # celdas de agua pegadas a tierra firme
by, bx = np.nonzero(borde)
def a_celda(E, N):
    return (E - e0) / cell, (n1 - N) / cell
def pega(E, N):
    x, y = a_celda(E, N); d = np.hypot(bx + 0.5 - x, by + 0.5 - y); i = int(d.argmin()); return int(by[i]), int(bx[i]), float(d[i] * cell)
V8 = [(-1, -1, 1.4142), (-1, 0, 1), (-1, 1, 1.4142), (0, -1, 1), (0, 1, 1), (1, -1, 1.4142), (1, 0, 1), (1, 1, 1.4142)]
def camino(a, b):
    """Camino más corto de a a b por las celdas de la orilla (Dijkstra con vecindad de 8)."""
    dist = {a: 0.0}; prev = {}; q = [(0.0, a)]
    while q:
        d, u = heapq.heappop(q)
        if u == b: break
        if d > dist.get(u, 1e18): continue
        for dy, dx, c in V8:
            v = (u[0] + dy, u[1] + dx)
            if 0 <= v[0] < H and 0 <= v[1] < W and borde[v]:
                nd_ = d + c
                if nd_ < dist.get(v, 1e18): dist[v] = nd_; prev[v] = u; heapq.heappush(q, (nd_, v))
    if b not in dist: return None, None
    p = [b]
    while p[-1] != a: p.append(prev[p[-1]])
    return p[::-1], dist[b] * cell
etq = np.zeros((H, W), np.uint8); info = []
for k, txt, S, E, cond in TR:
    ys, xs, ds = pega(*S); ye, xe, de_m = pega(*E)
    p, largo = camino((ys, xs), (ye, xe))
    if p is None:
        print("tramo", k, "SIN CAMINO por la orilla entre sus extremos"); continue
    for y, x in p: etq[y, x] = k
    info.append(dict(k=k, txt=txt, cond=cond, largo_m=round(largo), mueve_m=[round(ds), round(de_m)], medio=[int(p[len(p) // 2][1]), int(p[len(p) // 2][0])], ini=[xs, ys], fin=[xe, ye]))
    print(f"tramo {k}: {largo / 1000:.2f} km de orilla; los extremos se mueven {ds:.0f} y {de_m:.0f} m hasta la orilla del embalse lleno")
# el agua se reparte por la orilla de tierra firme. Las islas no cuentan: casi todas son de una o dos celdas (39 en Iznájar, 2 de verdad) y una
# sola celda en medio de un tramo dejaba sin pesca una cuña de 12 ha. El agua que rodea una isla es del tramo (o de la orilla cerrada) de enfrente
orilla = borde
dp, (py_, px_) = nd.distance_transform_edt(etq == 0, return_indices=True)       # el camino es una fila de celdas y la orilla tiene dos de grueso:
etq2 = np.where(orilla & (dp <= 2.5), etq[py_, px_], 0).astype(np.uint8)         # se pasa el número a las celdas de orilla pegadas al camino
dd, (iy, ix) = nd.distance_transform_edt(~orilla, return_indices=True)
tramo = np.where(lleno, etq2[iy, ix], 0).astype(np.uint8)
tramo = np.where(lleno & (nd.median_filter(tramo, size=5) == tramo), tramo, np.where(lleno, nd.median_filter(tramo, size=5), 0)).astype(np.uint8)   # sin flecos
# limpieza: fuera las motas (celdas sueltas de la orilla, charcas aparte del embalse) de un lado y de otro
sin = ppal & (tramo == 0)
lb, nb = nd.label(sin, structure=np.ones((3, 3))); tb = np.bincount(lb.ravel()); chico = tb < 300; chico[0] = False
mota = chico[lb]                                                     # manchas sin pesca de menos de 3 ha: son del tramo que las rodea
if mota.any():
    _, (jy, jx) = nd.distance_transform_edt(tramo == 0, return_indices=True); tramo[mota] = tramo[jy, jx][mota]
lb, nb = nd.label(tramo > 0, structure=np.ones((3, 3))); tb = np.bincount(lb.ravel()); chico = tb < 300; chico[0] = False
tramo[chico[lb]] = 0                                                 # y trozos de tramo de menos de 3 ha sueltos en medio de lo demás
tramo[~ppal] = 0
np.save(d0 + "tramos.npy", tramo); sin = ppal & (tramo == 0); np.save(d0 + "sin_pesca.npy", sin)
for q in info:
    m = (tramo == q["k"]) & (dd >= 4) & (dd <= 8); yy, xx = np.nonzero(m)
    if len(yy):
        i = int(np.hypot(xx - q["medio"][0], yy - q["medio"][1]).argmin()); q["marca"] = [float(xx[i]) + 0.5, float(yy[i]) + 0.5]
    q["ha"] = round(float((tramo == q["k"]).sum()) * cell * cell / 1e4, 1)
json.dump(dict(tramos=info, ha_lleno=round(float(lleno.sum()) * cell * cell / 1e4, 1), ha_sin_pesca=round(float(sin.sum()) * cell * cell / 1e4, 1)), open(d0 + "tramos.json", "w"), ensure_ascii=False, indent=1)
print("agua de los tramos:", {q["k"]: q["ha"] for q in info}, "ha; sin pesca:", round(float(sin.sum()) / 100, 1), "de", round(float(lleno.sum()) / 100, 1), "ha")
C = [(0, 0, 0), (230, 25, 75), (60, 180, 75), (255, 225, 25), (0, 130, 200), (245, 130, 48), (145, 30, 180), (70, 240, 240)]
im = np.zeros((H, W, 3), np.uint8) + 235; im[lleno] = (150, 120, 190)
for k in range(1, 8): im[tramo == k] = C[k]
im[etq > 0] = (0, 0, 0)
Image.fromarray(im).resize((W // 2, H // 2), Image.NEAREST).save(d0 + "tramos.png")
