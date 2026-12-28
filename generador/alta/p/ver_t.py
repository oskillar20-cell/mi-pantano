"""Vista de control del fondo: python3 p/ver_t.py <id> x0,y0,x1,y1 escala salida.png [fuente]"""
import sys, json, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
ide = sys.argv[1]; x0, y0, x1, y1 = map(int, sys.argv[2].split(",")); e = float(sys.argv[3]); sal = sys.argv[4]; modo = sys.argv[5] if len(sys.argv) > 5 else ""
M = f"dat/{ide}/m/"; A = json.load(open(M + "a.json")); zF = A["zFull"]
T = np.load(M + ("T_v1.npy" if "v1" in modo else "T.npy"))[y0:y1, x0:x1].astype(np.float32); vaso = np.load(M + "vaso.npy")[y0:y1, x0:x1]; f = np.load(M + "fuente.npy")[y0:y1, x0:x1]
gy, gx = np.gradient(nd.gaussian_filter(T, .6), 15.); ex = 4.
n = np.sqrt(1 + (ex * gx) ** 2 + (ex * gy) ** 2); s = np.clip((-ex * gx * .6 - ex * gy * .6 + 1) / n / 1.3, 0, 1)
d = np.clip((zF - T) / (zF - A["z_fondo"]), 0, 1)
# color por hondura: de arena (somero) a azul oscuro (hondo)
pal = np.array([[236, 226, 180], [150, 210, 190], [70, 160, 200], [40, 90, 170], [25, 35, 110], [10, 10, 50]], float)
i = d * (len(pal) - 1); i0 = np.clip(i.astype(int), 0, len(pal) - 2); fr = (i - i0)[..., None]
C = pal[i0] * (1 - fr) + pal[i0 + 1] * fr
C = np.where(vaso[..., None], C, np.array([200, 200, 200.]))
if "fuente" in modo:
    C = np.where((vaso & (f == 1))[..., None], C * .6 + np.array([255, 160, 0]) * .4, C); C = np.where((vaso & (f == 2))[..., None], C * .5 + np.array([255, 0, 0]) * .5, C)
C = np.clip(C * (.45 + .75 * s[..., None]), 0, 255).astype(np.uint8)
im = Image.fromarray(C).resize((int((x1 - x0) * e), int((y1 - y0) * e)), Image.NEAREST if e >= 3 else Image.BILINEAR)
if "curvas" in modo:
    from skimage.measure import find_contours
    dr = ImageDraw.Draw(im)
    for z in np.arange(zF - 5, A["z_fondo"], -5):
        for c in find_contours(np.where(vaso, T, zF + 5), z):
            dr.line([((x + .5) * e, (y + .5) * e) for y, x in c], fill=(0, 0, 0) if abs((zF - z) % 25) < .1 else (90, 90, 90), width=1)
im.save(sal)
print(sal, im.size)
