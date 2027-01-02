"""Norma de pesca por tramos de orilla: pasa al mapa los tramos que una norma da por las coordenadas UTM (huso 30) de su principio y su final.
Sale de dat/iznajar/tramos_pesca.py (allí la lista va dentro del programa); este lee la lista de dat/<id>/tramos_def.json:
  {"z_orilla": altura del IGN o nada, "tramos": [[clave, "cómo lo describe la norma", [E, N] del principio, [E, N] del final, "condición", largo oficial en m o null], ...]}
Cómo se hace:
  1. cada extremo se lleva a la celda más cercana de la orilla del embalse lleno, o de la orilla de la altura "z_orilla" si se da (se avisa de
     cuánto se mueve);
  2. el tramo es el camino más corto entre los dos extremos siguiendo la orilla (entra en las calas y sale de ellas); se compara con el largo oficial;
  3. el agua «de cada tramo» es la que tiene más cerca ese trozo de orilla que cualquier otro: llega hasta el centro del embalse, porque con el
     embalse bajo la orilla del día se mete hacia dentro.
Escribe en dat/<id>/ sin_pesca.npy (el agua del embalse lleno que NO es de ningún tramo: va como zona de tipo 2 en extras.json), tramos.npy (número
de tramo de cada celda), tramos.json (punto para la marca de cada tramo, largo y cuánto se movió cada extremo) y tramos.png para mirarlo.
Uso: python3 p/tramos_pesca.py <id>"""
import json, os, sys, heapq, numpy as np, scipy.ndimage as nd
from PIL import Image

d0 = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/dat/" + sys.argv[1] + "/"; M = d0 + "m/"
DEF = json.load(open(d0 + "tramos_def.json"))
TR = [tuple(q) + (None,) * (6 - len(q)) for q in DEF["tramos"]]
cfg = json.load(open(d0 + "marco.json")); e0, n1, W, H, cell = cfg["marco"]
A = json.load(open(M + "a.json")); zFull = A["zFull"]
T = np.load(M + "T.npy"); vaso = np.load(M + "vaso.npy")
lleno = vaso & (T <= zFull)
lab, n = nd.label(lleno, structure=np.ones((3, 3))); tam = np.bincount(lab.ravel()); tam[0] = 0; ppal = lab == tam.argmax()
# "z_orilla": altura (del IGN) de la orilla sobre la que la norma tomó sus puntos, cuando no es la del embalse lleno. En Guadalcacín los doce
# puntos caen a menos de 15 m de la orilla de la cota 92 (la lámina que traen el mapa y el relieve del IGN) y a 20-200 m de la del embalse lleno
ZO = DEF.get("z_orilla")
if ZO:
    ref = vaso & (T <= ZO); lab, n = nd.label(ref, structure=np.ones((3, 3))); tam = np.bincount(lab.ravel()); tam[0] = 0; ref = lab == tam.argmax()
else: ref = ppal
rell = nd.binary_fill_holes(ref)                                    # sin islas: la orilla de fuera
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
for n_, (k, txt, S, E, cond, ofi) in enumerate(TR, 1):
    ys, xs, ds = pega(*S); ye, xe, de_m = pega(*E)
    p, largo = camino((ys, xs), (ye, xe))
    if p is None:
        print("tramo", k, "SIN CAMINO por la orilla entre sus extremos"); continue
    for y, x in p: etq[y, x] = n_
    info.append(dict(k=k, n=n_, txt=txt, cond=cond, largo_m=round(largo), oficial_m=ofi, z_extremos=[round(float(T[ys, xs]), 1), round(float(T[ye, xe]), 1)], mueve_m=[round(ds), round(de_m)], medio=[int(p[len(p) // 2][1]), int(p[len(p) // 2][0])], ini=[xs, ys], fin=[xe, ye]))
    xa, ya = a_celda(*S); xb, yb = a_celda(*E)
    print(f"tramo {k}: {largo / 1000:.2f} km de orilla" + (f" (oficial {ofi / 1000:.2f})" if ofi else "") + f"; los extremos se mueven {ds:.0f} y {de_m:.0f} m hasta la orilla de referencia; el relieve da {T[int(ya), int(xa)]:.1f} y {T[int(yb), int(xb)]:.1f} m en los puntos de la norma")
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
    m = (tramo == q["n"]) & (dd >= 4) & (dd <= 8); yy, xx = np.nonzero(m)
    if len(yy):
        i = int(np.hypot(xx - q["medio"][0], yy - q["medio"][1]).argmin()); q["marca"] = [float(xx[i]) + 0.5, float(yy[i]) + 0.5]
    q["ha"] = round(float((tramo == q["n"]).sum()) * cell * cell / 1e4, 1)
json.dump(dict(tramos=info, ha_lleno=round(float(lleno.sum()) * cell * cell / 1e4, 1), ha_sin_pesca=round(float(sin.sum()) * cell * cell / 1e4, 1)), open(d0 + "tramos.json", "w"), ensure_ascii=False, indent=1)
print("agua de los tramos:", {q["k"]: q["ha"] for q in info}, "ha; sin pesca:", round(float(sin.sum()) / 100, 1), "de", round(float(lleno.sum()) / 100, 1), "ha")
C = [(0, 0, 0), (230, 25, 75), (60, 180, 75), (255, 225, 25), (0, 130, 200), (245, 130, 48), (145, 30, 180), (70, 240, 240)]
im = np.zeros((H, W, 3), np.uint8) + 235; im[lleno] = (150, 120, 190)
for k in range(1, len(TR) + 1): im[tramo == k] = C[1 + (k - 1) % 7]
im[etq > 0] = (0, 0, 0)
Image.fromarray(im).resize((W // 2, H // 2), Image.NEAREST).save(d0 + "tramos.png")
