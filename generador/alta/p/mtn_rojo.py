"""Busca en el mapa antiguo (MTN50, primera edición) los cuadraditos rojos (edificios) que caen dentro del embalse lleno.
Uso: python3 p/mtn_rojo.py <id>  -> dat/<id>/mtn_rojo.json [(x, y en celdas, área en píxeles)] y guarda el mapa a 2,5 m en dat/<id>/mtn25/"""
import sys, json, os, numpy as np
sys.path.insert(0, 'lib'); import wms
from PIL import Image
from scipy import ndimage as nd
from concurrent.futures import ThreadPoolExecutor
ide = sys.argv[1]; d0 = f'dat/{ide}/'; e0, n1, W, H, c = json.load(open(d0 + 'marco.json'))['marco']; A = json.load(open(d0 + 'm/a.json'))
T = np.load(d0 + 'm/T.npy'); vaso = np.load(d0 + 'm/vaso.npy'); lleno = vaso & (T <= A['zFull']); cerca = nd.binary_dilation(lleno, iterations=4)
px = 2.5; L = int(round(2000 * px / c))            # teselas de 2000 píxeles
os.makedirs(d0 + 'mtn25', exist_ok=True)
ts = [(q, r) for r in range(0, H, L) for q in range(0, W, L) if cerca[r:r + L, q:q + L].any()]
def una(t):
    q, r = t; f = d0 + f'mtn25/{q}_{r}.png'
    if not os.path.exists(f):
        n = int(L * c / px); wms.mapa('wms/primera-edicion-mtn', 'MTN50', e0 + q * c, n1 - (r + L) * c, e0 + (q + L) * c, n1 - r * c, n, n, fmt='image/png').save(f)
    return t
with ThreadPoolExecutor(4) as ex: list(ex.map(una, ts))
sal = []
for q, r in ts:
    a = np.asarray(Image.open(d0 + f'mtn25/{q}_{r}.png').convert('RGB')).astype(int); n = a.shape[0]; k = c / px
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    rojo = (R > 150) & (G < 0.62 * R) & (B < 0.62 * R) & (R - np.maximum(G, B) > 60)
    lab, m = nd.label(rojo, np.ones((3, 3)))
    if not m: continue
    sl = nd.find_objects(lab)
    for i in range(m):
        h = sl[i][0].stop - sl[i][0].start; w = sl[i][1].stop - sl[i][1].start
        if max(h, w) > 24 or min(h, w) < 4: continue
        o = lab[sl[i]] == i + 1; ar = int(o.sum()); ll = nd.binary_fill_holes(o); arl = int(ll.sum())
        if ar < 14 or arl > 320 or arl < 0.5 * h * w: continue        # compacto (relleno): ni una raya de carretera ni una mota
        cy, cx = nd.center_of_mass(ll); x = q + (sl[i][1].start + cx + .5) / k; y = r + (sl[i][0].start + cy + .5) / k
        if 0 <= int(y) < H and 0 <= int(x) < W and cerca[int(y), int(x)]:
            sal.append([round(float(x), 1), round(float(y), 1), arl, bool(lleno[int(y), int(x)]), round(float(T[int(y), int(x)]), 1), round(1 - ar / arl, 2)])
# une los que están a menos de 2,5 celdas (el mismo símbolo partido o el mismo caserío)
sal.sort(key=lambda s: -s[2]); fin = []
for s in sal:
    if not any(np.hypot(s[0] - t[0], s[1] - t[1]) < 2.5 for t in fin): fin.append(s)
fin.sort(); json.dump(fin, open(d0 + 'mtn_rojo.json', 'w'))
print(len(ts), 'teselas;', len(sal), 'símbolos rojos junto al embalse;', len(fin), 'tras unir; dentro del lleno', sum(1 for s in fin if s[3]), '; aros', sum(1 for s in fin if s[3] and s[5] > 0.2))
