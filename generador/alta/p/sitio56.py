"""Hoja de un sitio: foto de 1956-57 a 1 m/px y mapa antiguo, con rejilla en celdas, para situar construcciones.
Uso: python3 /tmp/alc/p/sitio56.py <id> x0,y0,x1,y1 salida.jpg [escala de la foto, 2] [capa2: mtn] [paso rejilla 5]"""
import sys, json, numpy as np
sys.path.insert(0, '/home/user/alta/lib'); import wms
from PIL import Image, ImageDraw, ImageFont
ide = sys.argv[1]; x0, y0, x1, y1 = [int(v) for v in sys.argv[2].split(',')]; sal = sys.argv[3]
esc = float(sys.argv[4]) if len(sys.argv) > 4 else 2.0; capa2 = sys.argv[5] if len(sys.argv) > 5 else 'mtn'; paso = int(sys.argv[6]) if len(sys.argv) > 6 else 5
d0 = f'/home/user/alta/dat/{ide}/'; e0, n1, W, H, c = json.load(open(d0 + 'marco.json'))['marco']
E0 = e0 + x0 * c; N1 = n1 - y0 * c; fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 11)
def pide(capa, px):
    w = int((x1 - x0) * c / px); h = int((y1 - y0) * c / px)
    if capa == 'mtn': return wms.marco('wms/primera-edicion-mtn', 'MTN50', E0, N1, w, h, px, px)
    if capa == 'pnoa': return wms.marco('wms-inspire/pnoa-ma', 'OI.OrthoimageCoverage', E0, N1, w, h, px, px)
    return wms.marco('wms/pnoa-historico', capa, E0, N1, w, h, px, px)
Wp = int((x1 - x0) * c * esc); Hp = int((y1 - y0) * c * esc)
def rejilla(im, col):
    im = im.convert('RGB').resize((Wp, Hp), Image.LANCZOS); d = ImageDraw.Draw(im); k = c * esc
    for gx in range((x0 // paso + 1) * paso, x1, paso):
        X = (gx - x0) * k; d.line([(X, 0), (X, Hp)], fill=col, width=1); d.text((X + 2, 2), str(gx), fill=col, font=fo)
    for gy in range((y0 // paso + 1) * paso, y1, paso):
        Y = (gy - y0) * k; d.line([(0, Y), (Wp, Y)], fill=col, width=1); d.text((2, Y + 2), str(gy), fill=col, font=fo)
    return im
a = rejilla(pide('AMS_1956-1957', 1.0), (255, 255, 0)); b = rejilla(pide(capa2, 2.0 if capa2 == 'mtn' else 1.0), (0, 90, 255) if capa2 == 'mtn' else (255, 255, 0))
hoja = Image.new('RGB', (2 * Wp + 6, Hp), (255, 255, 255)); hoja.paste(a, (0, 0)); hoja.paste(b, (Wp + 6, 0)); hoja.save(sal, quality=88); print(sal, hoja.size)
