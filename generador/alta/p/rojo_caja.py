"""Recorte del mapa antiguo (dat/<id>/mtn25, 2,5 m por píxel) con los cuadros rojos numerados. Uso: rojo_caja.py <id> x0,y0,x1,y1 salida.jpg [ampliación]"""
import sys, json, os, numpy as np
from PIL import Image, ImageDraw, ImageFont
ide = sys.argv[1]; x0, y0, x1, y1 = [float(v) for v in sys.argv[2].split(',')]; sal = sys.argv[3]; amp = float(sys.argv[4]) if len(sys.argv) > 4 else 1
d0 = f'dat/{ide}/'; e0, n1, W, H, c = json.load(open(d0 + 'marco.json'))['marco']
S = [s for s in json.load(open(d0 + 'mtn_rojo.json')) if s[3]]; px = 2.5; k = c / px; L = int(round(2000 * px / c))
fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 12)
im = Image.new('RGB', (int((x1 - x0) * k), int((y1 - y0) * k)), (255, 255, 255))
for r in range(int(y0 // L) * L, int(y1) + 1, L):
    for q in range(int(x0 // L) * L, int(x1) + 1, L):
        f = d0 + f'mtn25/{q}_{r}.png'
        if os.path.exists(f): im.paste(Image.open(f).convert('RGB'), (int((q - x0) * k), int((r - y0) * k)))
if amp != 1: im = im.resize((int(im.size[0] * amp), int(im.size[1] * amp)), Image.LANCZOS)
k *= amp; dr = ImageDraw.Draw(im)
for i, s in enumerate(S):
    if x0 <= s[0] <= x1 and y0 <= s[1] <= y1:
        X = (s[0] - x0) * k; Y = (s[1] - y0) * k
        dr.ellipse([X - 9, Y - 9, X + 9, Y + 9], outline=(0, 110, 255), width=2); dr.text((X + 10, Y - 16), f'{i}', fill=(0, 60, 255), font=fo, stroke_width=2, stroke_fill=(255, 255, 255))
for gx in range(int(np.ceil(x0 / 10) * 10), int(x1) + 1, 10):
    dr.line([(gx - x0) * k, 0, (gx - x0) * k, 6], fill=(0, 0, 0), width=1)
    if gx % 50 == 0: dr.text(((gx - x0) * k + 2, 0), str(gx), fill=(200, 0, 0), font=fo, stroke_width=2, stroke_fill=(255, 255, 255))
for gy in range(int(np.ceil(y0 / 10) * 10), int(y1) + 1, 10):
    dr.line([0, (gy - y0) * k, 6, (gy - y0) * k], fill=(0, 0, 0), width=1)
    if gy % 50 == 0: dr.text((8, (gy - y0) * k - 7), str(gy), fill=(0, 0, 200), font=fo, stroke_width=2, stroke_fill=(255, 255, 255))
im.save(sal, quality=88); print(sal, im.size)
