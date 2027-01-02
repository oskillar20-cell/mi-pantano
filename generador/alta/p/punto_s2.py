"""¿Hasta qué nivel del embalse se ve una obra pequeña (una torre) que asoma del agua en las imágenes de Sentinel-2?
Uso: python3 /tmp/alc/p/punto_s2.py <id> x y salida.json   (posición de la obra, en celdas del marco; se corre desde /home/user/alta)
Para cada imagen buena recorta el infrarrojo (B08, 10 m) en 41 x 41 puntos alrededor y compara el punto de la obra (el mayor de los 3 x 3 del centro y su suma)
con el agua de alrededor (anillo de 40 a 120 m): una torre de piedra de 6 m de lado llena un tercio de un punto y brilla mucho más que el agua."""
import sys, json, numpy as np, concurrent.futures as cf
sys.path.insert(0, 'lib'); import sat
ide = sys.argv[1]; x, y = float(sys.argv[2]), float(sys.argv[3]); sal = sys.argv[4]
d0 = f'dat/{ide}/'; e0, n1, W, H, c = json.load(open(d0 + 'marco.json'))['marco']
M = np.load(d0 + 'mat_s2.npz', allow_pickle=True); fs = [str(f) for f in M['fs']]; vs = [float(v) for v in M['vs']]
S = {s[0]: s for s in json.load(open(d0 + 's2.json'))}
n = 41; E0 = e0 + x * c - n * 5; N1 = n1 - y * c + n * 5
yy, xx = np.mgrid[0:n, 0:n]; dd = np.maximum(abs(yy - n // 2), abs(xx - n // 2)); ANI = (dd >= 4) & (dd <= 12)
def una(f):
    err = 'vacía'
    for base in S[f][2]:
        try:
            b8 = sat.recorte(base + 'B08.tif', E0, N1, n, n, 10, res=10).astype(float)
            if b8.max() == 0: continue
            a = b8[ANI]; med = float(np.median(a)); sig = float(1.4826 * np.median(abs(a - med))) + 1e-6
            cen = b8[n // 2 - 1:n // 2 + 2, n // 2 - 1:n // 2 + 2]
            return dict(f=f, med=med, sig=sig, pico=float(cen.max() - med), suma=float(cen.sum() - 9 * med), p99=float(np.percentile(a, 99) - med),
                        cen=[[int(v) for v in r] for r in (b8[n // 2 - 2:n // 2 + 3, n // 2 - 2:n // 2 + 3] - med)])
        except Exception as ex:
            err = str(ex)[:80]
    return dict(f=f, err=err)
R = []
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(una, [f for f in fs if f in S]): R.append(r)
vol = dict(zip(fs, vs))
for r in R: r['v'] = vol[r['f']]
json.dump(R, open(sal, 'w')); print(len(R), 'imágenes;', sum(1 for r in R if 'err' in r), 'sin leer')
