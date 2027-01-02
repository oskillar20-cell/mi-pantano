"""Hoja de recortes de una foto aérea del IGN (1956 por defecto, o cualquier capa de wms/pnoa-historico: pnoa2022, pnoa2012…) alrededor de una lista de
puntos, con una rejilla de celdas cada 5 para tomar posiciones. Sirve para situar lo hundido en la foto de 1956 y ver qué asoma en las fotos de cada año.
Uso: python3 p/foto_recortes.py <id> '[["nombre", x, y], ...]' salida.jpg [capa] [radio en m, 200] [columnas, 4] [metros por píxel, 1]"""
import sys, json
sys.path.insert(0, '/home/user/alta/lib'); import wms
from PIL import Image, ImageDraw, ImageFont
from concurrent.futures import ThreadPoolExecutor
e0, n1, W, H, c = json.load(open('/home/user/alta/dat/' + sys.argv.pop(1) + '/marco.json'))['marco']
fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 12)
P = json.loads(sys.argv[1]); out = sys.argv[2]; capa = sys.argv[3] if len(sys.argv) > 3 else 'AMS_1956-1957'; R = int(sys.argv[4]) if len(sys.argv) > 4 else 200
w = 2 * R
mpp = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0; wp = int(round(w / mpp)); k = c / mpp      # k: píxeles por celda
def una(q):
    n, x, y = q; E = e0 + x * c; N = n1 - y * c
    m = wms.mapa('wms/pnoa-historico', capa, E - R, N - R, E + R, N + R, wp, wp).convert('RGB')
    d = ImageDraw.Draw(m)
    x0 = x - R / c; y0 = y - R / c
    import math
    g = 5
    xx = math.ceil(x0 / g) * g
    while xx < x0 + w / c:
        X = (xx - x0) * k; d.line([X, 0, X, wp], fill=(0, 200, 255)); d.text((X + 2, wp - 14), str(int(xx)), fill=(0, 255, 255), font=fo); xx += g
    yy = math.ceil(y0 / g) * g
    while yy < y0 + w / c:
        Y = (yy - y0) * k; d.line([0, Y, wp, Y], fill=(0, 200, 255)); d.text((2, Y + 1), str(int(yy)), fill=(0, 255, 255), font=fo); yy += g
    d.rectangle([0, 0, 250, 15], fill=(255, 255, 255)); d.text((3, 1), f'{n} ({x}, {y})', fill=(0, 0, 0), font=fo)
    return m
with ThreadPoolExecutor(4) as ex: ims = list(ex.map(una, P))
cols = int(sys.argv[5]) if len(sys.argv) > 5 else 4; filas = (len(ims) + cols - 1) // cols; S = Image.new('RGB', (cols * (wp + 4), filas * (wp + 4)), (255, 255, 255))
for i, m in enumerate(ims): S.paste(m, ((i % cols) * (wp + 4), (i // cols) * (wp + 4)))
S.save(out, quality=88); print(out, S.size)
