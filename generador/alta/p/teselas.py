"""Reparte el embalse lleno en teselas y pide cada una al IGN, con rejilla en celdas, para repasarlo tramo a tramo.
Uso: python3 p/teselas.py <id> <ancho_celdas> <alto_celdas> <m_px> <carpeta> <capas> [paso rejilla] [solo:n1,n2…]
Escribe <carpeta>/plan.json con las teselas (x0,y0,x1,y1 en celdas) y <carpeta>/t<n>.jpg."""
import sys, json, os, subprocess, numpy as np
ide, tw, th, px, carp, capas = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5], sys.argv[6]
paso = sys.argv[7] if len(sys.argv) > 7 else '20'
solo = [int(v) for v in sys.argv[8][5:].split(',')] if len(sys.argv) > 8 else None
os.makedirs(carp, exist_ok=True)
vaso = np.load(f'dat/{ide}/m/vaso.npy'); T = np.load(f'dat/{ide}/m/T.npy'); zF = json.load(open(f'dat/{ide}/m/a.json'))['zFull']
m = vaso & (T <= zF); H, W = m.shape
plan = []; queda = m.copy(); sol = 12
ys = list(range(0, H, th - sol)); xs = list(range(0, W, tw - sol))
for y0 in ys:
    for x0 in xs:
        blo = queda[y0:y0 + th, x0:x0 + tw]
        if blo.sum() < 8: continue
        yy, xx = np.nonzero(m[y0:y0 + th, x0:x0 + tw])
        # centra la tesela en lo que tiene dentro
        cx = x0 + (xx.min() + xx.max()) / 2; cy = y0 + (yy.min() + yy.max()) / 2
        a0 = int(max(0, min(W - tw, cx - tw / 2))); b0 = int(max(0, min(H - th, cy - th / 2)))
        plan.append([a0, b0, a0 + tw, b0 + th, int(m[b0:b0 + th, a0:a0 + tw].sum())])
        queda[b0:b0 + th, a0:a0 + tw] = False
json.dump(plan, open(carp + '/plan.json', 'w'))
print(len(plan), 'teselas; celdas del embalse sin cubrir:', int(queda.sum()))
for i, t in enumerate(plan):
    if solo is not None and i not in solo: continue
    sal = f'{carp}/t{i}.jpg'
    if os.path.exists(sal) and solo is None: continue
    r = subprocess.run([sys.executable, 'p/zona_limpia.py', ide, ','.join(str(v) for v in t[:4]), px, sal, capas, paso], capture_output=True, text=True)
    print(i, t, r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-200:])
