"""Teselas de una foto antigua (wms/pnoa-historico) sobre la franja del vaso que queda entre dos cotas, para repasar a ojo qué se ve en seco.
Sirve cuando el vuelo pilló el embalse más bajo que ninguna imagen de satélite (Santa Teresa: el vuelo de 1956-57 lo pilló por debajo de lo
más bajo medido en las pasadas del norte y del este, y hacia la cota 870 en las del sur): lo que sale en el mapa antiguo dentro de esa franja
hay que buscarlo en la foto antes de darlo por «solo en el mapa».
Pinta, finas, la orilla del lleno (rojo), la de la cota alta de la franja (amarillo) y el borde de lo medido (z_min, azul claro), y las marcas
de extras.json (círculo y número de orden). Las coordenadas del borde son celdas del marco.
Uso: python3 p/foto_banda.py <id> <capa> <m_px> <carpeta> <z_alta> [y_max] [celdas por tesela: ancho,alto]"""
import sys, os, json, numpy as np
sys.path.insert(0, '/home/user/alta/lib'); import wms
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
from concurrent.futures import ThreadPoolExecutor
ide, capa, mpp, car, z_alta = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4], float(sys.argv[5])
y_max = int(sys.argv[6]) if len(sys.argv) > 6 else 10 ** 9
tw, th = [int(v) for v in sys.argv[7].split(',')] if len(sys.argv) > 7 else (150, 120)
d0 = f'/home/user/alta/dat/{ide}/'; e0, n1, W, H, c = json.load(open(d0 + 'marco.json'))['marco']
T = np.load(d0 + 'm/T.npy'); V = np.load(d0 + 'm/vaso.npy'); A = json.load(open(d0 + 'm/a.json')); zf, zm = float(A['zFull']), float(A['z_min'])
E = json.load(open(d0 + 'extras.json')) if os.path.exists(d0 + 'extras.json') else {}
medido = V & (T >= zm); cerca = nd.distance_transform_edt(~medido) * c <= 300          # a menos de 300 m de lo medido
banda = V & (T <= z_alta) & cerca; banda[y_max:] = False
os.makedirs(car, exist_ok=True); fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 12); k = c / mpp
plan = []
for y0 in range(0, H, th - 10):
    for x0 in range(0, W, tw - 10):
        n = int(banda[y0:y0 + th, x0:x0 + tw].sum())
        if n >= 60:
            plan.append(dict(n=len(plan), x0=x0, y0=y0, celdas=n))
def borde(m):
    return m & ~nd.binary_erosion(m)
def una(t):
    x0, y0 = t['x0'], t['y0']; x1, y1 = min(W, x0 + tw), min(H, y0 + th); w, h = int((x1 - x0) * k), int((y1 - y0) * k)
    m = wms.mapa('wms/pnoa-historico', capa, e0 + x0 * c, n1 - y1 * c, e0 + x1 * c, n1 - y0 * c, w, h).convert('RGB'); a = np.asarray(m).copy()
    for msk, col in ((V & (T < zf), (255, 40, 40)), (V & (T < z_alta), (255, 230, 0)), (V & (T < zm), (0, 220, 255))):
        b = borde(msk)[y0:y1, x0:x1]; yy, xx = np.nonzero(b)
        a[np.clip((yy * k + k / 2).astype(int), 0, h - 1), np.clip((xx * k + k / 2).astype(int), 0, w - 1)] = col
    m = Image.fromarray(a); d = ImageDraw.Draw(m)
    for g in range((x0 // 10 + 1) * 10, x1, 10):
        d.line([((g - x0) * k, 0), ((g - x0) * k, 6)], fill=(0, 255, 255)); d.text(((g - x0) * k - 10, 8), str(g), fill=(0, 255, 255), font=fo)
    for g in range((y0 // 10 + 1) * 10, y1, 10):
        d.line([(0, (g - y0) * k), (6, (g - y0) * k)], fill=(0, 255, 255)); d.text((8, (g - y0) * k - 7), str(g), fill=(0, 255, 255), font=fo)
    for i, p in enumerate(E.get('pois_extra', [])):
        if x0 <= p['x'] < x1 and y0 <= p['y'] < y1:
            X, Y = (p['x'] - x0) * k, (p['y'] - y0) * k; d.ellipse((X - 9, Y - 9, X + 9, Y + 9), outline=(255, 0, 255)); d.text((X + 11, Y - 7), str(i), fill=(255, 0, 255), font=fo)
    m.save(f"{car}/t{t['n']:02d}.jpg", quality=88); return t['n']
with ThreadPoolExecutor(4) as ex:
    list(ex.map(una, plan))
json.dump(plan, open(car + '/plan.json', 'w')); print(len(plan), 'teselas en', car, [(t['n'], t['x0'], t['y0'], t['celdas']) for t in plan])
