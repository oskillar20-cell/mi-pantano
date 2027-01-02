"""Teselas del mapa antiguo con la orilla del embalse lleno encima (rojo) y rejilla de celdas. Uso: mtn_vaso.py <id> <celdas por tesela> <m/px> <carpeta> [capa]"""
import sys, json, numpy as np
sys.path.insert(0, '/home/user/alta/lib'); import wms
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
ide, T, px, carp = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]; capa = sys.argv[5] if len(sys.argv) > 5 else 'mtn'
d0 = f'/home/user/alta/dat/{ide}/'; cfg = json.load(open(d0 + 'marco.json')); e0, n1, W, H, c = cfg['marco']
z = np.load(d0 + f'z{c}.npy'); v = np.load(d0 + 'vaso_max.npy'); ag = np.load(d0 + 'agua_vuelo.npy'); ll = v & ((z <= cfg['nmn_oficial']) | ag)
bor = ll & ~nd.binary_erosion(ll)
fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 12); k = c / px; plan = []
for y0 in range(0, H, T - 20):
    for x0 in range(0, W, T - 20):
        y1, x1 = min(H, y0 + T), min(W, x0 + T)
        if ll[y0:y1, x0:x1].sum() < 150: continue
        w, h = int((x1 - x0) * k), int((y1 - y0) * k)
        if capa == 'mtn': im = wms.marco('wms/primera-edicion-mtn', 'MTN50', e0 + x0 * c, n1 - y0 * c, w, h, px, px)
        else: im = wms.marco('wms/pnoa-historico', capa, e0 + x0 * c, n1 - y0 * c, w, h, px, px)
        im = im.convert('RGB'); dr = ImageDraw.Draw(im, 'RGBA')
        ys, xs = np.nonzero(bor[y0:y1, x0:x1])
        for yy, xx in zip(ys, xs): dr.rectangle([xx * k, yy * k, xx * k + max(1, k - 1), yy * k + max(1, k - 1)], fill=(255, 0, 0, 150))
        g = 50
        for gx in range((x0 // g + 1) * g, x1, g):
            X = (gx - x0) * k; dr.line([X, 0, X, h], fill=(0, 90, 255, 90)); dr.text((X + 2, 2), str(gx), fill=(0, 0, 200, 255), font=fo)
        for gy in range((y0 // g + 1) * g, y1, g):
            Y = (gy - y0) * k; dr.line([0, Y, w, Y], fill=(0, 90, 255, 90)); dr.text((2, Y + 1), str(gy), fill=(0, 0, 200, 255), font=fo)
        n = len(plan); im.save(f'{carp}/t{n:02d}.jpg', quality=85); plan.append([x0, y0, x1, y1]); print(n, x0, y0, x1, y1, im.size, flush=True)
json.dump(plan, open(f'{carp}/plan.json', 'w'))
