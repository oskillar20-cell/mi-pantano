"""¿A qué nivel del embalse deja de verse una obra alargada (puente, azud) en las imágenes de Sentinel-2?
Uso: python3 p/puente_s2.py <id> x0,y0,x1,y1 salida.json   (extremos de la obra, en celdas del marco)
Para cada imagen buena compara el infrarrojo (B08, 10 m) sobre la línea de la obra con el de dos líneas paralelas a 40 m."""
import sys, json, numpy as np, concurrent.futures as cf
sys.path.insert(0, 'lib'); import sat
ide = sys.argv[1]; xa, ya, xb, yb = [float(v) for v in sys.argv[2].split(',')]; sal = sys.argv[3]
d0 = f'dat/{ide}/'; e0, n1, W, H, c = json.load(open(d0 + 'marco.json'))['marco']
M = np.load(d0 + 'mat_s2.npz', allow_pickle=True); fs = [str(f) for f in M['fs']]; vs = [float(v) for v in M['vs']]
S = {s[0]: s for s in json.load(open(d0 + 's2.json'))}
# ventana alrededor de la obra, a 10 m
mx0, mx1 = min(xa, xb) - 8, max(xa, xb) + 8; my0, my1 = min(ya, yb) - 8, max(ya, yb) + 8
E0 = e0 + mx0 * c; N1 = n1 - my0 * c; w = int((mx1 - mx0) * c / 10); h = int((my1 - my0) * c / 10)
def a_px(x, y): return ((e0 + x * c - E0) / 10, (N1 - (n1 - y * c)) / 10)
(pa, pb) = a_px(xa, ya), a_px(xb, yb)
L = np.hypot(pb[0] - pa[0], pb[1] - pa[1]); n = int(L * 2); t = np.linspace(0.08, 0.92, n)
ux, uy = (pb[0] - pa[0]) / L, (pb[1] - pa[1]) / L; nx, ny = -uy, ux
def linea(img, d):
    X = pa[0] + (pb[0] - pa[0]) * t + nx * d; Y = pa[1] + (pb[1] - pa[1]) * t + ny * d
    return img[np.clip(Y.astype(int), 0, h - 1), np.clip(X.astype(int), 0, w - 1)].astype(float)
def una(f):
    err = 'vacía'
    for base in S[f][2]:
        try:
            b8 = sat.recorte(base + 'B08.tif', E0, N1, w, h, 10, res=10)
            if b8.max() == 0: continue
            obra = linea(b8, 0); lad = np.concatenate([linea(b8, 4), linea(b8, -4)])
            return dict(f=f, obra=float(np.median(obra)), lado=float(np.median(lad)), p90=float(np.percentile(obra, 90)), p10=float(np.percentile(obra, 10)))
        except Exception as ex:
            err = str(ex)[:80]
    return dict(f=f, err=err)
R = []
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(una, [f for f in fs if f in S]): R.append(r)
vol = dict(zip(fs, vs))
for r in R: r['v'] = vol[r['f']]
json.dump(R, open(sal, 'w')); print(len(R), 'imágenes;', sum(1 for r in R if 'err' in r), 'sin leer')
