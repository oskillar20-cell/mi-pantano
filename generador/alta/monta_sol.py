#!/usr/bin/env python3
"""Mapa de sol y sombra de un embalse: para el día medio de cada mes, cada 5 minutos, mira si el relieve de alrededor
tapa el sol en cada punto del agua (con el embalse lleno). Saca horas de sol, a qué hora empieza a dar, hasta qué hora da
y sol o sombra a cada hora en punto (hora oficial peninsular).
Deja sol/m1..m12.png, sol/h1..h12.png y sol/sol.json en out/<id>/paq/.   Uso: python3 monta_sol.py <id>"""
import sys, os, json
sys.path.insert(0, "/home/user/alta/lib")
import numpy as np
from scipy import ndimage as nd
from PIL import Image
from pyproj import Transformer
import astro

ide = sys.argv[1]
d0 = f"/home/user/alta/dat/{ide}/"; o0 = f"/home/user/alta/out/{ide}/paq/sol/"; os.makedirs(o0, exist_ok=True)
cfg = json.load(open(d0 + "marco.json")); e0, n1, W, H, cell = cfg["marco"]
zFull = float(cfg.get("zfull_ign", cfg["nmn_oficial"]))
px = 30 if 30 % cell == 0 else 2 * cell; k = px // cell
ALT_MIN = 0.5            # el sol cuenta cuando sube medio grado sobre el horizonte
LEJOS = 12000            # hasta dónde se mira el relieve que puede tapar el sol (m)
def log(*a): print(*a, flush=True)

T = np.load(d0 + "m/T.npy").astype(np.float32); vaso = np.load(d0 + "m/vaso.npy")
S15 = np.where(vaso, np.maximum(np.nan_to_num(T, nan=zFull), zFull), np.nan_to_num(T, nan=zFull)).astype(np.float32)
def bloques(a, f):
    Hh, Ww = a.shape[0] // k * k, a.shape[1] // k * k
    return f(a[:Hh, :Ww].reshape(Hh // k, k, Ww // k, k), axis=(1, 3))
S = bloques(S15, np.mean).astype(np.float32); mask = bloques(vaso, np.any); h, w = S.shape
lon, lat = Transformer.from_crs(25830, 4326, always_xy=True).transform(e0 + W * cell / 2, n1 - H * cell / 2)
log(f"{ide}: rejilla {w}x{h} de {px} m, {int(mask.sum())} píxeles de embalse, lat {lat:.3f} lon {lon:.3f}")

# horizonte (tangente del ángulo) en cada acimut: se mira celda a celda hasta 720 m y después a saltos crecientes sobre el relieve «engordado»
pasos = list(range(1, 25)); d = 24.0
while d * px < LEJOS:
    d *= 1.07; pasos.append(int(round(d)))
pasos = sorted(set(pasos)); gordo = {}
def relieve(tam):
    if tam <= 1: return S
    if tam not in gordo: gordo[tam] = nd.maximum_filter(S, size=tam, mode="nearest")
    return gordo[tam]
def horizonte(az):
    dc, dr = np.sin(np.radians(az)), -np.cos(np.radians(az)); hor = np.zeros((h, w), np.float32); ant = 0
    for p in pasos:
        oc, orr = int(round(dc * p)), int(round(dr * p)); tam = max(1, (p - ant) | 1) if p > 24 else 1; ant = p
        R = relieve(tam)
        r0, r1 = max(0, -orr), min(h, h - orr); c0, c1 = max(0, -oc), min(w, w - oc)
        if r1 <= r0 or c1 <= c0: continue
        dist = float(np.hypot(oc, orr)) * px
        t = (R[r0 + orr:r1 + orr, c0 + oc:c1 + oc] - S[r0:r1, c0:c1]) / dist
        np.maximum(hor[r0:r1, c0:c1], t, out=hor[r0:r1, c0:c1])
    return hor

AZ = np.arange(50, 311, 5.0); HOR = {}
def hor_de(az):
    i = int(np.clip((az - AZ[0]) // 5, 0, len(AZ) - 2)); f = float(np.clip((az - AZ[i]) / 5, 0, 1))
    for j in (i, i + 1):
        if j not in HOR: HOR[j] = horizonte(AZ[j])[mask]
    return HOR[i] * (1 - f) + HOR[i + 1] * f

n = int(mask.sum()); meses = []; yy, xx = np.nonzero(mask)
for mi, (mes, dia) in enumerate(astro.DIAS):
    t = np.arange(0, 1440, 5.0); alt, az = astro.sol(2025, mes, dia, t, lat, lon); of = astro.desfase(mes)
    cnt = np.zeros(n, np.uint16); t1 = np.zeros(n, np.uint16); t2 = np.zeros(n, np.uint16); bits = np.zeros(n, np.uint16); arriba = []
    for ti, a, z in zip(t, alt, az):
        if a <= ALT_MIN: continue
        of_t = int(ti + of); arriba.append(of_t)
        luz = hor_de(z) < np.tan(np.radians(a))
        cnt += luz; t1 = np.where((t1 == 0) & luz, of_t, t1).astype(np.uint16); t2 = np.where(luz, of_t, t2).astype(np.uint16)
        if of_t % 60 == 0 and 6 <= of_t // 60 <= 21: bits |= (luz.astype(np.uint16) << (of_t // 60 - 6))
    hrs = cnt * 5 / 60.0; con = cnt > 0
    a_ = np.zeros((h, w, 4), np.uint8)
    a_[yy, xx, 0] = np.clip(np.round(hrs * 10), 0, 255)
    a_[yy, xx, 1] = np.where(con, np.clip(np.round((t1.astype(float) - 300) / 4), 1, 255), 0)
    a_[yy, xx, 2] = np.where(con, np.clip(np.round((t2.astype(float) - 300) / 4), 1, 255), 0)
    a_[yy, xx, 3] = 255
    Image.fromarray(a_).save(o0 + f"m{mes}.png", optimize=True)
    b_ = np.zeros((h, w, 4), np.uint8); b_[yy, xx, 0] = bits & 255; b_[yy, xx, 1] = bits >> 8; b_[yy, xx, 3] = 255
    Image.fromarray(b_).save(o0 + f"h{mes}.png", optimize=True)
    p = lambda x, q: float(np.percentile(x, q))
    m = dict(sale=arriba[0], pone=arriba[-1], dia=round(len(arriba) * 5 / 60, 1),
             h=[round(p(hrs, 2), 1), round(p(hrs, 50), 1), round(p(hrs, 98), 1)],
             t1=[int(round(p(t1[con], 2))), int(round(p(t1[con], 98)))], t2=[int(round(p(t2[con], 2))), int(round(p(t2[con], 98)))])
    meses.append(m); log(f"   mes {mes}: {m} | sin sol {int((~con).sum())} px")
J = dict(W=w, H=h, px=px, lat=round(lat, 3), lon=round(lon, 3), meses=meses)
json.dump(J, open(o0 + "sol.json", "w"), ensure_ascii=False, separators=(",", ":"))
log("bytes", sum(os.path.getsize(o0 + f) for f in os.listdir(o0)))
