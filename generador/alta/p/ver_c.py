import sys, json, numpy as np
from PIL import Image, ImageDraw, ImageFont
ide = sys.argv[1]; caja = [int(v) for v in sys.argv[2].split(",")] if len(sys.argv) > 2 else None; esc = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
sal = sys.argv[4] if len(sys.argv) > 4 else "v/c_todo.png"; que = sys.argv[5] if len(sys.argv) > 5 else "cauces"
M = f"dat/{ide}/m/"; T = np.load(M + "T.npy"); vaso = np.load(M + "vaso.npy"); f = np.load(M + "fuente.npy"); A = json.load(open(M + "a.json")); C = json.load(open(M + "c.json"))
H, W = T.shape; x0, y0, x1, y1 = caja or (0, 0, W, H)
zF = A["zFull"]; Z = T[y0:y1, x0:x1]; ll = (vaso & (T <= zF))[y0:y1, x0:x1]
gy, gx = np.gradient(Z); sh = np.clip(1 + (-gx - gy) * 0.08, 0.7, 1.3)
a = np.full(Z.shape + (3,), 232, np.float32) * sh[..., None]
d = np.clip((zF - Z) / 50, 0, 1)[..., None]
az = np.array([196, 228, 240]) * (1 - d) + np.array([120, 170, 215]) * d
a[ll] = az[ll]
a[(f[y0:y1, x0:x1] == 2) & ll] *= 0.93
im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((int((x1 - x0) * esc), int((y1 - y0) * esc)), Image.LANCZOS)
dr = ImageDraw.Draw(im)
try: fo = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
except Exception: fo = ImageFont.load_default()
def P(p): return ((p[0] - x0) * esc, (p[1] - y0) * esc)
def den(pts): return any(x0 <= p[0] < x1 and y0 <= p[1] < y1 for p in pts)
if "cauces" in que:
    COL = [(120, 160, 255), (70, 120, 250), (20, 70, 220), (0, 20, 150)]
    for l in sorted(C["cauces"], key=lambda l: l["c"]):
        if not den(l["pts"]): continue
        dr.line([P(p) for p in l["pts"]], fill=(235, 120, 0) if l.get("e") else COL[l["c"]], width=[1, 1, 2, 3][l["c"]])
    for l in C["cauces"]:
        if l["n"] and den(l["pts"]) and (l["c"] >= 2 or esc >= 1):
            q = P(l["pts"][int(len(l["pts"]) * 0.45)]); dr.text((q[0] + 3, q[1] - 12), l["n"], fill=(0, 0, 90), font=fo)
if "vias" in que:
    for v in C.get("vias", []):
        if not den(v["pts"]): continue
        col = {"ctra": (230, 170, 0), "camino": (120, 70, 40), "senda": (60, 140, 60)}[v["t"]]
        dr.line([P(p) for p in v["pts"]], fill=(255, 0, 255) if v.get("p") else col, width=3 if v["t"] == "ctra" else 1)
    for q in C.get("accesos", []): 
        x, y = P(q); dr.ellipse([x - 3, y - 3, x + 3, y + 3], outline=(255, 80, 0), width=2)
    for q in C.get("parking", []):
        x, y = P(q); dr.rectangle([x - 3, y - 3, x + 3, y + 3], outline=(0, 60, 200), width=2)
if "pois" in que:
    for l in C.get("lines", []):
        if l["t"] == "via" and den(l["pts"]): dr.line([P(p) for p in l["pts"]], fill=(200, 60, 0), width=2)
    for q in C.get("pois", []):
        x, y = P((q["x"], q["y"])); dr.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(170, 0, 170)); dr.text((x + 5, y - 5), q["n"][:30], fill=(90, 0, 90), font=fo)
if "humps" in que:
    for q in C.get("humps", []):
        x, y = P((q["x"] + .5, q["y"] + .5)); dr.polygon([(x, y - 5), (x + 5, y + 4), (x - 5, y + 4)], fill=(220, 30, 30)); 
        if esc >= 1: dr.text((x + 6, y - 5), f"{q['z']:.0f}/{q['z']-q['s']:.1f}", fill=(150, 0, 0), font=fo)
if "nombres" in que:
    for q in C.get("nombres", []):
        x, y = P((q["x"], q["y"])); dr.text((x, y), q["n"], fill=(90, 60, 0), font=fo)
im.save(sal); print(im.size)
