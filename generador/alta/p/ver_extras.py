"""Comprueba a ojo lo puesto a mano: pinta las marcas y las líneas de dat/<id>/extras.json sobre una foto o un mapa.
Uso: python3 p/ver_extras.py <id> x0,y0,x1,y1 m_px salida.jpg [capas separadas por coma] [paso de la rejilla]
capas: AMS_1956-1957 (por defecto), mtn, pnoa, ign u otra de pnoa-historico (PNOA2017…)."""
import sys, json, numpy as np
sys.path.insert(0, 'lib'); import wms
from PIL import Image, ImageDraw, ImageFont
ide = sys.argv[1]; x0, y0, x1, y1 = [float(v) for v in sys.argv[2].split(',')]; px = float(sys.argv[3]); sal = sys.argv[4]
capas = (sys.argv[5] if len(sys.argv) > 5 else 'AMS_1956-1957').split(','); paso = int(sys.argv[6]) if len(sys.argv) > 6 else 5
d0 = f'dat/{ide}/'; e0, n1, W, H, c = json.load(open(d0 + 'marco.json'))['marco']
E = json.load(open(d0 + 'extras.json'))
w = int((x1 - x0) * c / px); h = int((y1 - y0) * c / px); E0 = e0 + x0 * c; N1 = n1 - y0 * c; k = c / px
def pide(capa):
    if capa == 'mtn': return wms.marco('wms/primera-edicion-mtn', 'MTN50', E0, N1, w, h, px, px)
    if capa == 'pnoa': return wms.marco('wms-inspire/pnoa-ma', 'OI.OrthoimageCoverage', E0, N1, w, h, px, px)
    if capa == 'ign': return wms.marco('wms-inspire/mapa-raster', 'mtn_rasterizado', E0, N1, w, h, px, px)
    return wms.marco('wms/pnoa-historico', capa, E0, N1, w, h, px, px)
M = 26; total = Image.new('RGB', (len(capas) * (w + M), h + M), (255, 255, 255))
fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 11)
dentro = []
for nc, capa in enumerate(capas):
    im = pide(capa); hoja = Image.new('RGB', (w + M, h + M), (255, 255, 255)); hoja.paste(im, (M, M)); dr = ImageDraw.Draw(hoja, 'RGBA')
    dr.text((M + 4, M + 4), capa, fill=(255, 255, 0, 255), font=fo)
    gx = int(np.ceil(x0 / paso) * paso)
    while gx <= x1:
        X = M + (gx - x0) * k; dr.line([X, M, X, M + h], fill=(255, 255, 0, 70), width=1); dr.text((X - 12, 6), str(gx), fill=(200, 0, 0), font=fo); gx += paso
    gy = int(np.ceil(y0 / paso) * paso)
    while gy <= y1:
        Y = M + (gy - y0) * k; dr.line([M, Y, M + w, Y], fill=(255, 255, 0, 70), width=1); dr.text((0, Y - 6), str(gy), fill=(0, 0, 200), font=fo); gy += paso
    for v in E.get('lineas_extra', []):
        P = [(M + (x - x0) * k, M + (y - y0) * k) for x, y in v['pts']]
        if any(M <= X <= M + w and M <= Y <= M + h for X, Y in P): dr.line(P, fill=(255, 40, 40, 200), width=1)
    for i, q in enumerate(E.get('pois_extra', [])):
        if x0 <= q['x'] <= x1 and y0 <= q['y'] <= y1:
            X = M + (q['x'] - x0) * k; Y = M + (q['y'] - y0) * k
            dr.ellipse([X - 5, Y - 5, X + 5, Y + 5], outline=(0, 255, 255, 255)); dr.text((X + 6, Y - 12), str(i), fill=(0, 255, 255, 255), font=fo)
            if nc == 0: dentro.append((i, q['t'], q['n'], q['x'], q['y']))
    total.paste(hoja, (nc * (w + M), 0))
total.save(sal, quality=90); print(sal, total.size)
for t in dentro: print('  ', *t)
