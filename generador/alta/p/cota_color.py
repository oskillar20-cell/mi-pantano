#!/usr/bin/env python3
"""Cota del agua de una foto aérea por color, para cuando cota_foto.py da «sin orilla clara» (agua turbia clara, sin borde oscuro).
Agua = azul − rojo > umbral (12) sobre vistas/<capa>.jpg; la cota es la que mejor separa mojado de seco en las celdas medidas
(láser o satélite) del vaso. No puede dar menos que el suelo de lo medido (si sale z_min, es el tope, no una medida) y no vale con
fotos de dominante azul. Uso: python3 p/cota_color.py <id> [umbral] capa1 capa2…   (capas: nombres de vistas/, sin .jpg)"""
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage as nd
emb = sys.argv[1]; arg = sys.argv[2:]; um = 12
if arg and arg[0].lstrip("-").isdigit(): um = int(arg[0]); arg = arg[1:]
d0 = f"/home/user/alta/dat/{emb}/"; cfg = json.load(open(d0 + "marco.json")); e0, n1, W, H, cell = cfg["marco"]
A = json.load(open(d0 + "m/a.json")); T = np.load(d0 + "m/T.npy"); FU = np.load(d0 + "m/fuente.npy"); VASO = np.load(d0 + "m/vaso.npy")
S = np.load(d0 + "fondo_sat.npz"); vt, zt = S["vt"].astype(float), S["zt"].astype(float); cap = float(cfg["cap"])
med = VASO & (FU != 2); zmin = float(A["z_min"]); zf = float(A["zFull"]); ha = cell * cell / 1e4
for capa in arg:
    try: im = np.asarray(Image.open(d0 + f"vistas/{capa}.jpg").convert("RGB").resize((W, H), Image.BILINEAR)).astype(int)
    except Exception as e: print(capa, "no se puede abrir:", e); continue
    dato = im.sum(axis=2) > 30
    ag = ((im[..., 2] - im[..., 0]) > um) & dato
    lab, n = nd.label(ag & VASO)
    if n == 0: print(f"{capa}: sin agua por color"); continue
    tam = nd.sum(ag & VASO, lab, range(1, n + 1)); pr = lab == (int(np.argmax(tam)) + 1)
    m = med & dato; res = []
    for z in np.arange(np.floor(zmin), zf + 0.26, 0.25):
        res.append((z, ((pr & m & (T < z)).sum() + (~pr & m & (T >= z)).sum()) / max(m.sum(), 1)))
    zb, ok = max(res, key=lambda t: t[1]); cerca = [z for z, o in res if o >= ok - 0.01]
    v = float(np.interp(zb, zt, vt)); est = VASO & (FU == 2)
    print(f"{capa}: agua {ag[VASO].sum()*ha:.0f} ha ({pr.sum()*ha:.0f} la masa mayor; cubre {dato[VASO].mean()*100:.0f} % del vaso) | cota que mejor la separa {zb:.2f} (acierto {ok*100:.0f} %; a un punto, de {min(cerca):.2f} a {max(cerca):.2f})"
          f" = {v:.0f} hm3 = {v/cap*100:.1f} % | lo estimado: {(est&pr).sum()*ha:.0f} ha con agua y {(est&~pr&dato).sum()*ha:.0f} en seco" + ("  OJO: en el tope de lo medido" if zb <= zmin + 0.5 else ""))
