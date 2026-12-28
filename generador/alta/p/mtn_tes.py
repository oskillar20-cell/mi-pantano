"""Teselas del mapa antiguo (MTN50, primera edición) con el contorno del embalse lleno y una rejilla en celdas, para buscar a ojo
construcciones que quedaron bajo el agua. Uso: python3 p/mtn_tes.py <id> [lado en celdas] [m por píxel] [capa]"""
import sys, json, os, numpy as np
sys.path.insert(0, 'lib'); import wms
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
from concurrent.futures import ThreadPoolExecutor
ide = sys.argv[1]; L = int(sys.argv[2]) if len(sys.argv) > 2 else 320; px = float(sys.argv[3]) if len(sys.argv) > 3 else 4.0
srv, capa, pref = (sys.argv[4].split(':') + ['mtn'])[:3] if len(sys.argv) > 4 else ('wms/primera-edicion-mtn', 'MTN50', 'mtn')
d0 = f'dat/{ide}/'; e0, n1, W, H, c = json.load(open(d0 + 'marco.json'))['marco']; A = json.load(open(d0 + 'm/a.json'))
T = np.load(d0 + 'm/T.npy'); vaso = np.load(d0 + 'm/vaso.npy'); lleno = vaso & (T <= A['zFull'])
borde = lleno & ~nd.binary_erosion(lleno)
fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 13)
os.makedirs(f'v/{pref}', exist_ok=True)
ts = [(q, r) for r in range(0, H, L) for q in range(0, W, L) if lleno[r:r + L, q:q + L].sum() > 40]
def una(t):
    q, r = t; f = f'v/{pref}/{q}_{r}.jpg'
    if os.path.exists(f): return f
    k = c / px; n = int(L * k)
    im = wms.mapa(srv, capa, e0 + q * c, n1 - (r + L) * c, e0 + (q + L) * c, n1 - r * c, n, n).convert('RGB')
    a = np.asarray(im).copy()
    b = np.kron(borde[r:r + L, q:q + L], np.ones((int(round(k)), int(round(k))), bool)) if abs(k - round(k)) < 1e-6 else np.asarray(Image.fromarray(borde[r:r + L, q:q + L]).resize((n, n), Image.NEAREST))
    b = b[:n, :n]; bb = np.zeros((n, n), bool); bb[:b.shape[0], :b.shape[1]] = b
    ll = np.asarray(Image.fromarray(lleno[r:r + L, q:q + L]).resize((n, n), Image.NEAREST))
    a[ll] = (a[ll] * 0.72 + np.array([60, 150, 255]) * 0.28).astype(np.uint8)
    a[nd.binary_dilation(bb)] = (255, 0, 255)
    im = Image.fromarray(a); dr = ImageDraw.Draw(im, 'RGBA')
    for g in range(0, L + 1, 40):
        p = g * k
        dr.line([(p, 0), (p, n)], fill=(0, 0, 0, 70), width=1); dr.line([(0, p), (n, p)], fill=(0, 0, 0, 70), width=1)
        dr.text((p + 2, 2), str(q + g), fill=(200, 0, 0, 255), font=fo); dr.text((2, p + 2), str(r + g), fill=(0, 0, 200, 255), font=fo)
    im.save(f, quality=86); return f
with ThreadPoolExecutor(4) as ex:
    for f in ex.map(una, ts): pass
print(len(ts), 'teselas:', ' '.join(f'{q}_{r}' for q, r in ts))
