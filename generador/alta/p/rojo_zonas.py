"""Zonas del mapa antiguo con los cuadros rojos numerados, cosidas de dat/<id>/mtn25 (2,5 m por píxel).
Uso: python3 p/rojo_zonas.py <id> <carpeta> [distancia de unión en celdas]"""
import sys, json, os, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.cluster.hierarchy import fcluster, linkage
ide, sal = sys.argv[1], sys.argv[2]; D = float(sys.argv[3]) if len(sys.argv) > 3 else 60
d0 = f'dat/{ide}/'; e0, n1, W, H, c = json.load(open(d0 + 'marco.json'))['marco']
S = [s for s in json.load(open(d0 + 'mtn_rojo.json')) if s[3]]; P = np.array([[s[0], s[1]] for s in S])
cl = fcluster(linkage(P, 'single'), D, 'distance'); px = 2.5; k = c / px; L = int(round(2000 * px / c)); n = int(L * k)
fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 12)
def trozo(x0, y0, x1, y1):
    im = Image.new('RGB', (int((x1 - x0) * k), int((y1 - y0) * k)), (255, 255, 255))
    for r in range(int(y0 // L) * L, int(y1) + 1, L):
        for q in range(int(x0 // L) * L, int(x1) + 1, L):
            f = d0 + f'mtn25/{q}_{r}.png'
            if os.path.exists(f): im.paste(Image.open(f).convert('RGB'), (int((q - x0) * k), int((r - y0) * k)))
    return im
Z = []; PAD = 40
for g in range(1, cl.max() + 1):
    m = cl == g; Z.append((P[m, 1].min(), g))
plan = []
for j, (_, g) in enumerate(sorted(Z)):
    m = cl == g; x0 = max(0, P[m, 0].min() - PAD); x1 = min(W, P[m, 0].max() + PAD); y0 = max(0, P[m, 1].min() - PAD); y1 = min(H, P[m, 1].max() + PAD)
    im = trozo(x0, y0, x1, y1); dr = ImageDraw.Draw(im)
    for i in np.where(m)[0]:
        X = (S[i][0] - x0) * k; Y = (S[i][1] - y0) * k
        dr.ellipse([X - 9, Y - 9, X + 9, Y + 9], outline=(0, 110, 255), width=2); dr.text((X + 10, Y - 16), f'{i}', fill=(0, 60, 255), font=fo, stroke_width=2, stroke_fill=(255, 255, 255))
    for gx in range(int(np.ceil(x0 / 10) * 10), int(x1) + 1, 10):
        dr.line([(gx - x0) * k, 0, (gx - x0) * k, 6], fill=(0, 0, 0), width=1)
        if gx % 50 == 0: dr.text(((gx - x0) * k + 2, 0), str(gx), fill=(200, 0, 0), font=fo, stroke_width=2, stroke_fill=(255, 255, 255))
    for gy in range(int(np.ceil(y0 / 10) * 10), int(y1) + 1, 10):
        dr.line([0, (gy - y0) * k, 6, (gy - y0) * k], fill=(0, 0, 0), width=1)
        if gy % 50 == 0: dr.text((8, (gy - y0) * k - 7), str(gy), fill=(0, 0, 200), font=fo, stroke_width=2, stroke_fill=(255, 255, 255))
    if max(im.size) < 1100: im = im.resize((im.size[0] * 2, im.size[1] * 2), Image.LANCZOS)
    f = f'{sal}/z{j:02d}.jpg'; im.save(f, quality=88)
    plan.append(dict(z=j, caja=[float(x0), float(y0), float(x1), float(y1)], n=int(m.sum()), px=list(im.size), idx=[int(i) for i in np.where(m)[0]], cotas=[S[i][4] for i in np.where(m)[0]]))
    print(j, plan[-1]['caja'], plan[-1]['n'], im.size)
json.dump(plan, open(sal + '/plan.json', 'w'))
