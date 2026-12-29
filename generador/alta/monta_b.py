"""Paso B del alta: capas que salen del relieve. Uso: python3 monta_b.py <id>
Lee dat/<id>/m/ (paso A) y deja en out/<id>/: fondo.png, pend.png, formas.png, relieve.jpg, sup3d.png, curvas.png, alt.png, mini.jpg
y en out/<id>/paq/t/curvas/ las teselas de curvas; en dat/<id>/m/b.json, lo que hace falta para la ficha."""
import sys, os, json, time, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import capas
from PIL import Image
from scipy import ndimage as nd

ide = sys.argv[1]; d0 = f"dat/{ide}/"; M = d0 + "m/"; O = f"out/{ide}/"; os.makedirs(O + "paq/t/curvas", exist_ok=True)
cfg = json.load(open(d0 + "marco.json")); e0, n1, W, H, cell = cfg["marco"]
A = json.load(open(M + "a.json")); zFull, z_min = A["zFull"], A["z_min"]
zBase, zEsc, z3 = float(cfg["zBase"]), int(cfg["zEsc"]), float(cfg["z3"])
banda = int(cfg.get("banda", 5)); gorda = banda * 5
T = np.load(M + "T.npy"); vaso = np.load(M + "vaso.npy"); fuente = np.load(M + "fuente.npy")
def log(*a):
    print(*a, flush=True)
def guarda(nom, b):
    open(O + nom, "wb").write(b); log(f"   {nom}: {len(b) / 1024:.0f} KB")

t0 = time.time()
est = vaso & (fuente == 2)
Z = np.where(vaso, T, np.nan)
im, v = capas.fondo_png(Z, vaso, fuente, zBase, zEsc); guarda("fondo.png", capas.png(im))
Zq = np.where(vaso, zBase + v / zEsc, T)            # el relieve tal como lo verá la app (redondeado a 2 cm, o algo más en presas muy altas)
if np.isfinite(Z).any() and float(np.nanmax(Z)) > zBase + 4094 / zEsc:
    sys.exit(f"ERROR: el vaso llega a {float(np.nanmax(Z)):.1f} m y con zBase {zBase:.0f} y zEsc {zEsc} solo cabe hasta {zBase + 4094 / zEsc:.1f} m: baja zEsc en marco.json")
pe, fo = capas.pend_formas(Zq, vaso, est, cell); guarda("pend.png", capas.png(pe)); guarda("formas.png", capas.png(fo))
guarda("relieve.jpg", capas.jpg(capas.relieve(Zq, vaso, cell), 84))
guarda("sup3d.png", capas.png(capas.sup3d(Zq, z3)))
guarda("alt.png", capas.png(capas.alt_png(Zq, z3)))
# curvas: vista general a 1 píxel por celda y teselas a 5 píxeles por celda
c = capas.curvas(Z, zFull, z_min, v, 1, 0, 0, W, H, banda, gorda); guarda("curvas.png", capas.png(c))
TC = int(cfg.get("T_curvas", 2000)); tc = TC // cell; teselas = []
for r in range(int(np.ceil(H / tc))):
    for q in range(int(np.ceil(W / tc))):
        x0, y0 = q * tc, r * tc; w, h = min(tc, W - x0), min(tc, H - y0)
        if not vaso[y0:y0 + h, x0:x0 + w].any():
            continue
        c = capas.curvas(Z, zFull, z_min, v, 5, x0, y0, tc, tc, banda, gorda)
        if c[..., 3].max() == 0:
            continue
        open(O + f"paq/t/curvas/{q}_{r}.png", "wb").write(capas.png(c)); teselas.append(f"{q}_{r}")
log(f"   teselas de curvas: {len(teselas)} de {TC} m; {sum(os.path.getsize(O + 'paq/t/curvas/' + t + '.png') for t in teselas) / 1e6:.1f} MB")
# marco de la vista inicial: la caja del embalse lleno con un margen
ys, xs = np.nonzero(vaso & (T <= zFull)); mg = 60
marco = [int(max(0, xs.min() - mg)), int(max(0, ys.min() - mg)), int(min(W, xs.max() + mg)), int(min(H, ys.max() + mg))]
B = dict(curvas=dict(T=TC, tiles=sorted(teselas)), marco=marco, banda=banda)
json.dump(B, open(M + "b.json", "w"))
log(round(time.time() - t0), "s")
