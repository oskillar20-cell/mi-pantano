"""Hoja de recortes grandes del mapa 1:50.000 antiguo del IGN alrededor de una lista de puntos, para leer bien los rótulos.
Uso: python3 p/mtn_rotulos.py <id> '[["nombre", x, y], ...]' salida.png [metros por píxel, 2]   (x, y en celdas del marco)"""
import sys, json
sys.path.insert(0, '/home/user/alta/lib'); import wms
from PIL import Image, ImageDraw, ImageFont
from concurrent.futures import ThreadPoolExecutor
e0, n1, W, H, c = json.load(open('/home/user/alta/dat/' + sys.argv.pop(1) + '/marco.json'))['marco']
fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 14)
P = json.loads(sys.argv[1]); out = sys.argv[2]; px = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
w, h = 700, 450
def una(q):
    n, x, y = q; E = e0 + x * c; N = n1 - y * c
    m = wms.mapa('wms/primera-edicion-mtn', 'MTN50', E - w * px / 2, N - h * px / 2, E + w * px / 2, N + h * px / 2, w, h, fmt='image/png').convert('RGB')
    d = ImageDraw.Draw(m); d.ellipse([w / 2 - 8, h / 2 - 8, w / 2 + 8, h / 2 + 8], outline=(0, 90, 255), width=2); d.rectangle([0, 0, 330, 18], fill=(255, 255, 255)); d.text((3, 1), f'{n} ({x}, {y})', fill=(0, 0, 0), font=fo)
    return m
with ThreadPoolExecutor(4) as ex: ims = list(ex.map(una, P))
cols = 2; filas = (len(ims) + 1) // 2; S = Image.new('RGB', (cols * w + 6, filas * (h + 6)), (255, 255, 255))
for i, m in enumerate(ims): S.paste(m, ((i % cols) * (w + 6), (i // cols) * (h + 6)))
S.save(out); print(out, S.size)
