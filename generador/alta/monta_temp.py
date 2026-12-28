#!/usr/bin/env python3
"""Mapa de temperatura del agua de un embalse con la banda térmica de Landsat 8 y 9 (colección 2, nivel 2, ST_B10).
El píxel térmico mide 100 m y además recoge calor de la tierra de alrededor: junto a la orilla, en verano, el agua sale
más de un grado más caliente de lo que está. Por eso, de cada imagen limpia:
  1. se calcula qué parte de lo que ve cada píxel es tierra (la orilla de ese día, que es la que el propio satélite vio
     en sus bandas de 30 m al clasificar la imagen, emborronada como la ve el sensor térmico:
     un núcleo de 60 m de desviación y una cola de 200 m con el 22 % del peso, ajustados con 35 imágenes de verano de La Serena
     hasta que el agua abierta sale igual de caliente a 30 m de la orilla que a 500 m);
     esa orilla se encaja antes sobre la imagen térmica, que suele venir corrida unos 10 o 15 m;
  2. a la tierra de la orilla se le quita primero el agua que lleva mezclada, y con ella se descuenta la parte de tierra de
     cada píxel de agua (T agua = (T medida - f * T tierra) / (1 - f));
  3. solo se da por medido el agua donde la tierra pesa menos del 20 % (unos 60 m de una orilla recta).
De cada imagen se guarda cuánto se aparta cada punto del agua de referencia: la mediana de la zona que tiene agua limpia en
casi todas las imágenes (así un punto que solo se moja con el embalse alto se compara con lo mismo que los demás). El mapa
de un mes es la temperatura media de esa zona en ese mes más lo que se aparta de ella cada punto; donde no hay medida
(orillas, brazos estrechos) se pone la media del agua medida de alrededor y se marca como estimado.
Deja temp/m1..m12.png, temp/u.png (la última imagen) y temp/temp.json en out/<id>/paq/.
Uso: python3 monta_temp.py <id> [--perfil]      --perfil: no escribe nada; enseña cuánto se aparta el agua según la distancia a la orilla"""
import sys, os, json
sys.path.insert(0, "/home/user/alta/lib")
import numpy as np
from scipy import ndimage as nd
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
from rasterio.enums import Resampling
import sat

ide = sys.argv[1]; PERFIL = "--perfil" in sys.argv
d0 = f"/home/user/alta/dat/{ide}/"; o0 = f"/home/user/alta/out/{ide}/paq/temp/"; cache = d0 + "termico/"
os.makedirs(cache, exist_ok=True)
cfg = json.load(open(d0 + "marco.json")); e0, n1, W, H, cell = cfg["marco"]
px = 30 if 30 % cell == 0 else 2 * cell; k = px // cell
S1 = float(os.environ.get("TEMP_S1", 60)) / px; S2 = float(os.environ.get("TEMP_S2", 200)) / px; P2 = float(os.environ.get("TEMP_P2", 0.22))
F_MAX = 0.20
def log(*a): print(*a, flush=True)

vaso = np.load(d0 + "m/vaso.npy"); roi = np.load(d0 + "roi.npy"); nroi = int(roi.sum())
h, w = vaso.shape[0] // k, vaso.shape[1] // k
mask = vaso[:h * k, :w * k].reshape(h, k, w, k).any(axis=(1, 3))
cerca = nd.binary_dilation(mask, iterations=int(round(1200 / px)))
buenas = set()
for l in open(d0 + "landsat.log"):
    if l.strip().startswith("{"):
        j = json.loads(l)
        if j.get("ok") and j["id"][:4] in ("LC08", "LC09"): buenas.add(j["id"])
L = sorted((e for e in json.load(open(d0 + "landsat.json")) if e[1] in buenas and "lwir11" in e[2]), key=lambda e: e[0])
log(f"{ide}: {len(L)} imágenes de Landsat 8 y 9; rejilla {w}x{h} de {px} m; {int(mask.sum())} píxeles de embalse")

def baja(e):
    f, n, hrefs, plat = e; c = cache + n + ".npz"
    if os.path.exists(c): return 1
    for i in range(3):
        try:
            tk = "?" + sat.firma()
            qa = sat.recorte(hrefs["qa_pixel"] + tk, e0, n1, W, H, cell, Resampling.nearest, res=px)[:h, :w]
            dn = sat.recorte(hrefs["lwir11"] + tk, e0, n1, W, H, cell, Resampling.bilinear, res=px)[:h, :w]
            break
        except Exception as ex:
            if i == 2: log("   no se ha podido leer", n, str(ex)[:80]); return 0
    malo = nd.binary_dilation((qa & 0b11110) > 0, iterations=3) | ((qa & 1) > 0) | (dn < 1000)      # nube, cirro, sombra de nube, sin dato
    np.savez_compressed(c, dn=np.where(cerca, dn, 0).astype(np.uint16), malo=np.packbits(malo))
    return 1
with ThreadPoolExecutor(int(os.environ.get("HILOS", 4))) as ex:
    leidas = sum(ex.map(baja, L))
log(f"   leídas {leidas} de {len(L)}")

def emborrona(a):
    """Lo que ve el sensor térmico: un núcleo de unos 100 m y una cola larga (luz parásita y remuestreo)."""
    return (1 - P2) * nd.gaussian_filter(a, S1, mode="nearest") + P2 * nd.gaussian_filter(a, S2, mode="nearest", truncate=3)

DIST = [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 8), (8, 10), (10, 14), (14, 20), (20, 40)]
def una(e):
    f, n, hrefs, plat = e; c = cache + n + ".npz"
    if not os.path.exists(c) or not os.path.exists(d0 + f"sat/{n}.npz"): return None
    Z = np.load(c); dn = Z["dn"]; malo = np.unpackbits(Z["malo"])[:h * w].reshape(h, w).astype(bool) | (dn < 1000)
    t = dn.astype(np.float32) * 0.00341802 + 149.0 - 273.15
    C = np.load(d0 + f"sat/{n}.npz"); ag = np.zeros(roi.shape, bool); ag[roi] = np.unpackbits(C["a"])[:nroi].astype(bool)
    nv = np.zeros(roi.shape, bool); nv[roi] = ~np.unpackbits(C["v"])[:nroi].astype(bool)
    fl = 1 - ag[:h * k, :w * k].reshape(h, k, w, k).mean(axis=(1, 3), dtype=np.float32)      # parte de tierra de cada píxel ese día
    malo |= nv[:h * k, :w * k].reshape(h, k, w, k).any(axis=(1, 3))
    # la imagen térmica y la orilla clasificada no casan al metro: se busca el corrimiento que mejor las encaja y se mueve la orilla
    dy = dx = 0.0
    for _ in range(2):
        f0 = emborrona(nd.shift(fl, (dy, dx), order=1, mode="nearest") if (dy or dx) else fl)
        zona = (f0 > 0.05) & (f0 < 0.95) & cerca & ~nd.binary_dilation(malo, iterations=5)
        if zona.sum() < 3000: break
        gy, gx = np.gradient(f0); A = np.stack([np.ones(int(zona.sum()), np.float32), f0[zona], gy[zona], gx[zona]], 1)
        co = np.linalg.lstsq(A, t[zona], rcond=None)[0]
        if abs(co[1]) < 2: break                                           # tierra y agua casi a la misma temperatura: no se puede encajar
        dy = float(np.clip(dy - co[2] / co[1], -1.5, 1.5)); dx = float(np.clip(dx - co[3] / co[1], -1.5, 1.5))
    if dy or dx: fl = np.clip(nd.shift(fl, (dy, dx), order=1, mode="nearest"), 0, 1)
    agua = (fl < 0.02) & cerca
    ok = ~malo & cerca
    f_t = emborrona(fl)
    limpia = agua & ~malo; lim0 = 0.01
    if (limpia & (f_t < lim0)).sum() < 200:                                # embalse estrecho: el agua más limpia que haya
        if limpia.sum() < 300: return None
        lim0 = float(np.percentile(f_t[limpia], 20))
        if lim0 > 0.2: return None
    tw0 = float(np.median(t[limpia & (f_t <= lim0)]))
    pes = (fl * (ok & (f_t > 0.3))).astype(np.float32)                     # tierra de verdad, sin nubes
    tl = np.where(pes > 0, (t - (1 - f_t) * tw0) / np.maximum(f_t, 0.3), 0).astype(np.float32)   # y sin el agua que lleva mezclada
    den = emborrona(pes); num = emborrona(pes * tl)
    t_tierra = num / np.maximum(den, 1e-4); fiable = den > 0.7 * f_t        # la tierra que pesa se ve casi toda sin nubes
    lim = 0.5 if PERFIL else F_MAX
    cand = agua & (f_t < lim)
    if cand.sum() < 300: return None
    tw = (t - f_t * t_tierra) / np.maximum(1 - f_t, 0.2)
    val = cand & ~malo & (fiable | (f_t < 0.01)) & (tw > 0) & (tw < 40)
    if val.sum() < 0.5 * cand.sum(): return None
    ref = val & (f_t < F_MAX); med = float(np.median(tw[ref])); val &= np.abs(tw - med) < 6
    r = dict(f=f, n=n, sat=plat, frac=float(val.sum() / cand.sum()), corr=(dy * px, dx * px))
    if PERFIL:
        dist = nd.distance_transform_edt(fl == 0); ab = nd.binary_dilation(dist >= 14, iterations=25) & val
        lejos = ab & (dist >= 14)
        if lejos.sum() < 200: return None
        m0c = float(np.median(tw[lejos])); m0s = float(np.median(t[lejos]))
        r["perfil"] = [(float(np.median(tw[ab & (dist >= a) & (dist < b)]) - m0c), float(np.median(t[ab & (dist >= a) & (dist < b)]) - m0s))
                       if (ab & (dist >= a) & (dist < b)).sum() > 50 else None for a, b in DIST]
        r["salto"] = float(np.median(t_tierra[ab & (dist < 6)]) - m0s) if (ab & (dist < 6)).sum() > 50 else None
        return r
    idx = np.flatnonzero(val).astype(np.uint32); r.update(idx=idx, tw=tw.ravel()[idx].astype(np.float16))
    return r

with ThreadPoolExecutor(int(os.environ.get("HILOS", 3))) as ex:
    R = [r for r in ex.map(una, L) if r]
log(f"   valen {len(R)} de {len(L)}; orilla corrida de media {np.mean([r['corr'][0] for r in R]):+.0f} m al sur y {np.mean([r['corr'][1] for r in R]):+.0f} m al este")
if PERFIL:
    for nombre, ms in (("verano (jun-ago)", (6, 7, 8)), ("entretiempo", (3, 4, 5, 9, 10, 11)), ("invierno (dic-feb)", (12, 1, 2))):
        Rm = [r for r in R if int(r["f"][5:7]) in ms]
        if not Rm: continue
        log(f"   {nombre}: {len(Rm)} imágenes; tierra de la orilla {np.median([r['salto'] for r in Rm if r['salto'] is not None]):+.1f} °C sobre el agua")
        for i, (a, b) in enumerate(DIST):
            x = [r["perfil"][i] for r in Rm if r["perfil"][i]]
            if x: log(f"      a {a * px}-{b * px} m de la orilla: corregido {np.median([q[0] for q in x]):+.2f} °C, sin corregir {np.median([q[1] for q in x]):+.2f} °C")
    raise SystemExit
if len(R) < 12: raise SystemExit("muy pocas imágenes térmicas limpias: no se hace el mapa")
os.makedirs(o0, exist_ok=True)
# agua de referencia: la que está medida en casi todas las imágenes
veces = np.zeros(h * w, np.uint16)
for r in R: veces[r["idx"]] += 1
parte = 0.8
while parte > 0.35 and (veces >= parte * len(R)).sum() < 400: parte -= 0.1
nucleo = veces >= parte * len(R)
log(f"   agua de referencia: {int(nucleo.sum())} píxeles medidos en al menos el {100 * parte:.0f} % de las imágenes")
for r in R:
    c = nucleo[r["idx"]]; t_ = r.pop("tw").astype(np.float32)
    if nucleo.sum() >= 400 and c.sum() < 0.3 * nucleo.sum(): r["idx"] = None; continue      # la referencia está tapada ese día
    r["med"] = float(np.median(t_[c])) if nucleo.sum() >= 400 else float(np.median(t_)); r["an"] = (t_ - r["med"]).astype(np.float16)
R = [r for r in R if r["idx"] is not None]; log(f"   con la referencia a la vista: {len(R)}")

def rellena(val, med):
    """Completa el embalse entero: lo no medido toma la media del agua medida de alrededor (más lejos cuanto más falta), sin saltos."""
    if not med.any(): return np.full((h, w), np.nan, np.float32)
    v0 = np.where(med, val, 0).astype(np.float32); m0 = med.astype(np.float32); out = v0.copy(); hecho = med.copy()
    for s_ in (2, 5, 12, 30, 80):
        num = nd.gaussian_filter(v0, s_, truncate=3); den = nd.gaussian_filter(m0, s_, truncate=3)
        nuevo = ~hecho & mask & (den > 0.02); out[nuevo] = num[nuevo] / den[nuevo]; hecho |= nuevo
    falta = ~hecho & mask
    if falta.any():
        i = nd.distance_transform_edt(~hecho, return_distances=False, return_indices=True); out[falta] = out[i[0][falta], i[1][falta]]
    todo = hecho | falta; num = nd.gaussian_filter(np.where(todo, out, 0), 2); den = nd.gaussian_filter(todo.astype(np.float32), 2)
    suave = np.where(den > 0.05, num / np.maximum(den, 1e-6), out)
    return np.where(med, val, suave).astype(np.float32)
def sin_sueltos(val, med):
    """Quita de lo medido los puntos que se apartan más de 0,5 °C del agua que los rodea (puentes, islotes, restos de orilla)."""
    for _ in range(2):
        m0 = med.astype(np.float32); den = nd.gaussian_filter(m0, 4); num = nd.gaussian_filter(np.where(med, val, 0).astype(np.float32), 4)
        med = med & (np.abs(val - num / np.maximum(den, 1e-6)) < 0.5)
    return med
def png(t, med, nombre):
    v = np.clip(np.round((np.nan_to_num(t) + 10) * 100), 0, 65535).astype(np.uint16); a = np.zeros((h, w, 4), np.uint8)
    a[..., 0] = v >> 8; a[..., 1] = v & 255; a[..., 2] = np.where(med, 255, 0); a[..., 3] = 255; a[~mask] = 0
    Image.fromarray(a).save(o0 + nombre, optimize=True)
def cifras(t, med):
    x = t[med & mask]
    return dict(t=round(float(x.mean()), 1), min=round(float(np.percentile(x, 2)), 1), max=round(float(np.percentile(x, 98)), 1))

meses = []
for m in range(12):
    Rm = [r for r in R if int(r["f"][5:7]) == m + 1]
    if len(Rm) < 2: meses.append(None); log(f"   mes {m + 1}: sin imágenes suficientes"); continue
    s = np.zeros(h * w, np.float32); c = np.zeros(h * w, np.uint16)
    for r in Rm: s[r["idx"]] += np.clip(r["an"].astype(np.float32), -4, 4); c[r["idx"]] += 1
    base = float(np.mean([r["med"] for r in Rm])); med = (c >= max(2, int(np.ceil(0.2 * len(Rm))))).reshape(h, w) & mask
    if med.sum() < 50: meses.append(None); continue
    val = (base + s / np.maximum(c, 1)).reshape(h, w); med = sin_sueltos(val, med); t = rellena(val, med); png(t, med, f"m{m + 1}.png")
    q = cifras(t, med); meses.append(dict(t=q["t"], n=len(Rm), min=q["min"], max=q["max"])); log(f"   mes {m + 1}: {len(Rm)} imágenes, {q}, medido el {100 * med.sum() / mask.sum():.0f} %")
u = next((r for r in reversed(R) if r["frac"] >= 0.8), R[-1])
med = np.zeros(h * w, bool); med[u["idx"]] = True; med = med.reshape(h, w) & mask
val = np.zeros(h * w, np.float32); val[u["idx"]] = u["med"] + u["an"].astype(np.float32); val = val.reshape(h, w)
med = sin_sueltos(val, med); t = rellena(val, med); png(t, med, "u.png"); q = cifras(t, med)
J = dict(W=w, H=h, px=px, desde=R[0]["f"], hasta=R[-1]["f"], n=len(R), meses=meses, ult=dict(fecha=u["f"], sat=u["sat"], t=q["t"], min=q["min"], max=q["max"]))
json.dump(J, open(o0 + "temp.json", "w"), ensure_ascii=False, separators=(",", ":"))
log("temp.json:", {k_: v for k_, v in J.items() if k_ != "meses"}, "| bytes", sum(os.path.getsize(o0 + f) for f in os.listdir(o0)))
