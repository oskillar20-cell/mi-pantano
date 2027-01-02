"""Un mismo sitio en varias capas de wms/pnoa-historico, en fila. Uso: anios.py <id> x y radio_m mpp salida.jpg capa1 capa2 ..."""
import sys, json
sys.path.insert(0, '/home/user/alta/lib'); import wms
from PIL import Image, ImageDraw, ImageFont
from concurrent.futures import ThreadPoolExecutor
emb = sys.argv[1]; x = float(sys.argv[2]); y = float(sys.argv[3]); R = float(sys.argv[4]); mpp = float(sys.argv[5]); out = sys.argv[6]; capas = sys.argv[7:]
e0, n1, W, H, c = json.load(open('/home/user/alta/dat/' + emb + '/marco.json'))['marco']
fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 12)
E = e0 + x * c; N = n1 - y * c; wp = int(round(2 * R / mpp)); k = c / mpp
def una(capa):
    m = wms.mapa('wms/pnoa-historico', capa, E - R, N - R, E + R, N + R, wp, wp).convert('RGB'); d = ImageDraw.Draw(m)
    x0 = x - R / c; y0 = y - R / c
    import math
    xx = math.ceil(x0 / 5) * 5
    while xx < x0 + 2 * R / c:
        X = (xx - x0) * k; d.line([X, 0, X, 6], fill=(0, 255, 255)); d.text((X + 2, wp - 14), str(int(xx)), fill=(0, 255, 255), font=fo); xx += 5
    yy = math.ceil(y0 / 5) * 5
    while yy < y0 + 2 * R / c:
        Y = (yy - y0) * k; d.line([0, Y, 6, Y], fill=(0, 255, 255)); d.text((8, Y - 6), str(int(yy)), fill=(0, 255, 255), font=fo); yy += 5
    d.rectangle([0, 0, 150, 15], fill=(255, 255, 255)); d.text((3, 1), capa, fill=(0, 0, 0), font=fo); return m
with ThreadPoolExecutor(4) as ex: ims = list(ex.map(una, capas))
S = Image.new('RGB', (len(ims) * (wp + 4), wp), (255, 255, 255))
for i, m in enumerate(ims): S.paste(m, (i * (wp + 4), 0))
S.save(out, quality=88); print(out, S.size)
