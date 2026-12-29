"""Hojas de comprobación: para cada sitio candidato, recortes de varias fotos centrados en él.
Uso: python3 p/cand_fotos.py <id> <cand.json> <carpeta> <capas> [radio celdas] [m_px] [por hoja]"""
import sys, json, os, subprocess
from PIL import Image, ImageDraw, ImageFont
ide, fc, carp, capas = sys.argv[1:5]
R = int(sys.argv[5]) if len(sys.argv) > 5 else 13; px = sys.argv[6] if len(sys.argv) > 6 else '1.5'; por = int(sys.argv[7]) if len(sys.argv) > 7 else 3
os.makedirs(carp, exist_ok=True); C = json.load(open(fc)); fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 13)
tiras = []
for i, (n, x, y) in enumerate(C):
    sal = f'{carp}/c{i}.jpg'
    if not os.path.exists(sal):
        subprocess.run([sys.executable, 'p/zona_limpia.py', ide, f'{x-R},{y-R},{x+R},{y+R}', px, sal, capas, '5'], capture_output=True)
    if os.path.exists(sal):
        im = Image.open(sal); t = Image.new('RGB', (im.width, im.height + 18), (255, 255, 255)); t.paste(im, (0, 18))
        ImageDraw.Draw(t).text((4, 1), f'{i}: {n}  ({x},{y})', fill=(0, 0, 0), font=fo); tiras.append(t)
    else: print('sin imagen', n)
for k in range(0, len(tiras), por):
    g = tiras[k:k + por]; H = sum(t.height for t in g); W = max(t.width for t in g); hoja = Image.new('RGB', (W, H), (255, 255, 255)); yy = 0
    for t in g: hoja.paste(t, (0, yy)); yy += t.height
    hoja.save(f'{carp}/hoja{k // por}.jpg', quality=88)
print(len(tiras), 'sitios;', (len(tiras) + por - 1) // por, 'hojas')
