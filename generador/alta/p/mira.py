"""Recortes grandes de un punto: mapa antiguo y una o varias fotos. Uso: python3 p/mira.py <id> salida.jpg "x,y[,nombre];x,y..." [capas separadas por coma] [radio m] [m/px]"""
import sys, json, numpy as np
sys.path.insert(0, 'lib'); import wms
from PIL import Image, ImageDraw, ImageFont
from concurrent.futures import ThreadPoolExecutor
ide, sal = sys.argv[1], sys.argv[2]; P = [p.split(',') for p in sys.argv[3].split(';')]
capas = sys.argv[4].split(',') if len(sys.argv) > 4 else ['mtn', 'AMS_1956-1957']
R = float(sys.argv[5]) if len(sys.argv) > 5 else 300; px = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0
d0 = f'dat/{ide}/'; e0, n1, W, H, c = json.load(open(d0 + 'marco.json'))['marco']; n = int(2 * R / px)
fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 14)
def pide(a):
    x, y, capa = a; E = e0 + x * c; N = n1 - y * c
    if capa == 'mtn': im = wms.mapa('wms/primera-edicion-mtn', 'MTN50', E - R, N - R, E + R, N + R, n // 2, n // 2).resize((n, n), Image.LANCZOS)
    elif capa == 'pnoa': im = wms.mapa('wms-inspire/pnoa-ma', 'OI.OrthoimageCoverage', E - R, N - R, E + R, N + R, n, n)
    elif capa == 'ign': im = wms.mapa('wms-inspire/mapa-raster', 'mtn_rasterizado', E - R, N - R, E + R, N + R, n, n)
    else: im = wms.mapa('wms/pnoa-historico', capa, E - R, N - R, E + R, N + R, n, n)
    return im
T = [(float(p[0]), float(p[1]), k) for p in P for k in capas]
with ThreadPoolExecutor(4) as ex: ims = list(ex.map(pide, T))
porf = max(1, int(2000 // (n * len(capas) + 8))); filas = (len(P) + porf - 1) // porf
hoja = Image.new('RGB', (porf * (n * len(capas) + 8), filas * (n + 20)), (255, 255, 255)); dr = ImageDraw.Draw(hoja)
for i, p in enumerate(P):
    X = (i % porf) * (n * len(capas) + 8); Y = (i // porf) * (n + 20)
    for j, k in enumerate(capas):
        hoja.paste(ims[i * len(capas) + j], (X + j * n, Y + 20))
        cx, cy = X + j * n + n / 2, Y + 20 + n / 2
        dr.line([cx - 12, cy, cx - 4, cy], fill=(0, 255, 255), width=1); dr.line([cx + 4, cy, cx + 12, cy], fill=(0, 255, 255), width=1)
        dr.line([cx, cy - 12, cx, cy - 4], fill=(0, 255, 255), width=1); dr.line([cx, cy + 4, cx, cy + 12], fill=(0, 255, 255), width=1)
        for g in range(0, n + 1, int(50 / px)):
            dr.line([X + j * n + g, Y + 20, X + j * n + g, Y + 26], fill=(255, 255, 0)); dr.line([X + j * n, Y + 20 + g, X + j * n + 6, Y + 20 + g], fill=(255, 255, 0))
        dr.text((X + j * n + 4, Y + 24), k, fill=(255, 255, 0), font=fo)
    dr.text((X + 2, Y + 2), f'({p[0]}, {p[1]}) ' + (p[2] if len(p) > 2 else ''), fill=(0, 0, 0), font=fo)
hoja.save(sal, quality=88); print(sal, hoja.size)
