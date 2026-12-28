#!/usr/bin/env python3
"""Corrige el fondo de los brazos estrechos de un embalse y rehace lo que depende de él.

Donde el agua medía menos de 80 m de orilla a orilla el día del vuelo láser, el satélite da el fondo demasiado
alto. Ahí se estima con la pendiente de la ladera que tiene al lado y se marca como estimado (rayado en la app).

  hondura = min(A · D^B · (pend + C)^E, TOPE)     D: metros a la orilla · pend: pendiente media de la ladera, 10 a 30 m

Los coeficientes salen de calibrar.py: se finge un nivel de agua más alto que el del vuelo y se compara con el láser.
Solo se baja el fondo, nunca se sube, y nunca por debajo de por donde el agua sale al resto del embalse.

Uso: python3 brazos.py <carpeta raíz del repo> <id> [--escribe]
"""
import hashlib, io, json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from skimage.measure import find_contours
from skimage.morphology import reconstruction

A, B, C, E, TOPE = 0.1792, 1.3816, 0.0566, 1.0915, 7.3
ANCHO = 80          # m de orilla a orilla
MINIMO = 0.3        # m: por debajo de esta diferencia manda el satélite
S8 = np.ones((3, 3))
MARCA, LISO = (10, 40, 70, 235), (19, 59, 94, 153)


def abre(p, modo="RGB"):
    return np.array(Image.open(p).convert(modo))


def lee(raiz, ide):
    p = os.path.join(raiz, "e", ide, "")
    d = json.load(open(p + "datos.json", encoding="utf8"))
    f = abre(p + "fondo.png").astype(int)
    v, b = f[..., 0] << 8 | f[..., 1], f[..., 2]
    Z = np.where((v > 0) & (v < 4095), d["zBase"] + v / d["zEsc"], np.nan)
    a = abre(os.path.join(raiz, "alt", ide + ".png")).astype(np.float32)
    alt = Image.fromarray(d["z3"] + (a[..., 0] * 256 + a[..., 1]) / 10)
    alt = np.array(alt.resize((Z.shape[1], Z.shape[0]), Image.BILINEAR))
    return p, d, v, b, Z, alt


def rasgos(terreno, agua, nivel, cell, a=10, b=30, sigma=60):
    """Metros a la orilla, celdas de agua estrecha y pendiente de la ladera más cercana."""
    D, (iy, ix) = nd.distance_transform_edt(agua, return_indices=True)
    r = ANCHO / 2 / cell
    ancha = nd.distance_transform_edt(~(D >= r)) < r + .01 if (D >= r).any() else np.zeros_like(agua)
    fuera = nd.distance_transform_edt(~agua) * cell
    sel = (fuera >= a) & (fuera <= b)
    g = np.where(sel, np.clip((terreno - nivel) / np.maximum(fuera, 1), 0, 1.5), 0)
    n = nd.gaussian_filter(g.astype(np.float32), sigma / cell)
    q = nd.gaussian_filter(sel.astype(np.float32), sigma / cell)
    return D * cell, agua & ~ancha, np.where(q > 1e-3, n / np.maximum(q, 1e-6), np.nan)[iy, ix]


def hondura(D, pend):
    return np.minimum(A * D ** B * (pend + C) ** E, TOPE)


def corrige(d, v, b, Z, alt):
    """Devuelve el fondo nuevo, las celdas que cambian y las que se han mirado."""
    pozo, laser = v == 0, (b == 0) & np.isfinite(Z)
    agua = (np.isfinite(Z) & (b > 0)) | pozo
    nivel = np.percentile(Z[laser & nd.binary_dilation(agua, S8)], 10)
    D, estrecha, pend = rasgos(np.where(laser, Z, alt), agua, nivel, d["cell"])
    est = nivel - hondura(D, pend)
    q = estrecha & (b == 1) & np.isfinite(est) & np.isfinite(Z)
    # nada de pozas nuevas: el fondo no baja más que el punto por donde esa agua sale al resto del embalse
    n = np.where(q, np.minimum(Z, est), np.nan_to_num(Z, nan=9999.))
    n[pozo] = d["zPozo"] - 5
    if pozo.any():
        ini = np.where(pozo, n, 9999.)
    else:
        ini = np.where(n <= np.nanmin(Z) + .01, n, 9999.)
    sale = reconstruction(ini, n, method="erosion")
    n = np.where(q, np.minimum(Z, np.maximum(sale, est)), Z)
    cambia = q & (Z - n > MINIMO)
    n = np.where(cambia, d["zBase"] + np.round((n - d["zBase"]) * d["zEsc"]) / d["zEsc"], Z)
    return n, cambia, q


def curvas(Z, d, v, e, x0, y0, w, h, cada, gorda):
    """Curvas de nivel de una ventana (en celdas), a e píxeles por celda."""
    G = np.where(np.isfinite(Z), Z, d["zFull"])
    G[v == 0] = d["zPozo"]
    m = 3
    X0, Y0 = max(0, x0 - m), max(0, y0 - m)
    G = G[Y0:y0 + h + m, X0:x0 + w + m]
    s, W, H = 4, int(w * e), int(h * e)
    capas = {}
    for z in np.arange(np.ceil(np.nanmin(G) / cada) * cada, d["zFull"] - .01, cada):
        k = MARCA if abs(z / gorda - round(z / gorda)) < 1e-6 else LISO
        dib = capas.setdefault(k, Image.new("L", (W * s, H * s), 0))
        g = 3.6 if k is MARCA else 1
        for c in find_contours(G, z + 1e-4):
            pts = [((x + .5 + X0 - x0) * e * s, (y + .5 + Y0 - y0) * e * s) for y, x in c]
            ImageDraw.Draw(dib).line(pts, fill=255, width=max(1, int(g * s)), joint="curve")
    sal = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for k in (LISO, MARCA):
        if k in capas:
            al = np.array(capas[k].resize((W, H), Image.BOX)).astype(float) / 255 * k[3]
            sal.alpha_composite(Image.fromarray(np.dstack([np.full(al.shape, c, float) for c in k[:3]] + [al]).round().astype(np.uint8), "RGBA"))
    return np.array(sal)


def sombra(T, cell, ex=3.):
    T = nd.gaussian_filter(T, .7)
    gy, gx = np.gradient(T, cell)
    n = np.sqrt(1 + (ex * gx) ** 2 + (ex * gy) ** 2)
    return np.stack([ex * gx / n, ex * gy / n, 1 / n, np.ones_like(n)], -1)


def png(a):
    f = io.BytesIO()
    Image.fromarray(a).save(f, "PNG", optimize=True)
    return f.getvalue()


def parte_cauces(cauces, est):
    """Los tramos de cauce que caen en fondo estimado pasan a ir a trazos (e: 1)."""
    sal = []
    for c in cauces:
        if c.get("e"):
            sal.append(c)
            continue
        P = c["pts"]
        m = [bool(est[min(est.shape[0] - 1, int(y)), min(est.shape[1] - 1, int(x))]) for x, y in P]
        cortes = [0] + [i for i in range(1, len(m)) if m[i] != m[i - 1]] + [len(m)]
        for i, j in zip(cortes, cortes[1:]):
            if j - i < 3:                                  # un tramo de una o dos puntas sigue como el resto
                m[i:j] = [False] * (j - i)
        i = 0
        while i < len(P) - 1:
            j = i + 1
            while j < len(P) - 1 and m[j] == m[i]:
                j += 1
            t = {k: x for k, x in c.items() if k != "pts"}
            if m[i]:
                t["e"] = 1
            t["pts"] = P[i:j + 1]
            sal.append(t)
            i = j
    return sal


def rehace(raiz, ide):
    p, d, v, b, Z, alt = lee(raiz, ide)
    n, cambia, q = corrige(d, v, b, Z, alt)
    c, sal = d["cell"], {}
    vaso = v < 4095
    lejos = nd.distance_transform_edt(~cambia)            # celdas a lo que cambia
    ha = c * c / 1e4
    # fondo
    v2 = np.where(cambia, np.round((n - d["zBase"]) * d["zEsc"]), v).astype(int)
    b2 = np.where(cambia, 2, b)
    sal["fondo.png"] = png(np.dstack([v2 >> 8, v2 & 255, b2]).astype(np.uint8))
    # pendiente y formas: sin dato en lo estimado ni a 3 celdas
    cerca = lejos <= 3.2
    a = abre(p + "pend.png").copy()
    a[cerca] = (0, 128, 0)
    sal["pend.png"] = png(a)
    a = abre(p + "formas.png", "RGBA").copy()
    a[cerca] = 0
    sal["formas.png"] = png(a)
    # relieve: a la imagen de antes se le suma lo que cambia la sombra
    T0 = np.where(np.isfinite(Z), Z, np.where(v == 0, d["zPozo"], alt))
    T1 = np.where(np.isfinite(n), n, T0)
    im = Image.open(p + "relieve.jpg")
    rel = np.array(im.convert("RGB")).astype(float)
    X0, X1 = sombra(T0, c), sombra(T1, c)
    dentro = nd.binary_erosion(np.isfinite(Z), S8, iterations=2)
    k, *_ = np.linalg.lstsq(X0[dentro], rel.mean(-1)[dentro], rcond=None)
    rel += ((X1 - X0) @ k)[..., None]
    f = io.BytesIO()
    Image.fromarray(rel.clip(0, 255).round().astype(np.uint8)).save(f, "JPEG", qtables=im.quantization, subsampling=0)
    sal["relieve.jpg"] = f.getvalue()
    # 3D: media de cada bloque
    a = abre(p + "sup3d.png").astype(int)
    h3, w3 = a.shape[:2]
    kk = Z.shape[0] // h3
    dz = np.where(cambia, n - Z, 0)[:h3 * kk, :w3 * kk].reshape(h3, kk, w3, kk).mean((1, 3))
    s3 = np.maximum(0, (a[..., 0] << 8 | a[..., 1]) + np.round(dz * 10).astype(int))
    sal["sup3d.png"] = png(np.dstack([s3 >> 8, s3 & 255, a[..., 2]]).astype(np.uint8))
    # curvas: solo se redibuja alrededor de lo que cambia, sin tocar la línea del contorno
    borde = nd.distance_transform_edt(vaso)

    def repinta(vieja, e, x0, y0, w, h):
        rec = lambda M: np.kron(M[y0:y0 + h, x0:x0 + w], np.ones((e, e)))
        zona = (nd.distance_transform_edt(rec(~cambia)) <= 1.6 * e) & (nd.distance_transform_edt(rec(vaso)) > 3.2 if e > 1 else rec(borde) > 1.5)
        nueva = curvas(n, d, v, e, x0, y0, w, h, cada, gorda)
        return np.where(zona[..., None], nueva, vieja), zona.any()
    W, H = d["W"], d["H"]
    J = json.load(open(p + "paq.json"))
    crudo = [open(p + x, "rb").read() for x in J["partes"]]
    tc = d["curvas"]["T"] // c
    mayor = max((t for t in d["curvas"]["tiles"] if "t/curvas/%s.png" % t in J["a"]), key=lambda t: J["a"]["t/curvas/%s.png" % t][2])
    i, o, l = J["a"]["t/curvas/%s.png" % mayor]
    im = np.array(Image.open(io.BytesIO(crudo[i][o:o + l])).convert("RGBA"))
    cada, gorda = paso(d, v, Z, im, *(int(x) * tc for x in mayor.split("_")), im.shape[1] // tc)
    sal["curvas.png"] = png(repinta(abre(p + "curvas.png", "RGBA"), 1, 0, 0, W, H)[0].astype(np.uint8))
    trozo = {}
    for t in d["curvas"]["tiles"]:
        nom = "t/curvas/%s.png" % t
        if nom not in J["a"]:
            continue
        i, o, l = J["a"][nom]
        vieja = np.array(Image.open(io.BytesIO(crudo[i][o:o + l])).convert("RGBA"))
        cx, cy = (int(x) * tc for x in t.split("_"))
        w, h = min(tc, W - cx), min(tc, H - cy)
        if not cambia[max(0, cy - 2):cy + h + 2, max(0, cx - 2):cx + w + 2].any():
            continue
        e = vieja.shape[1] // tc
        sub, hay = repinta(vieja[:h * e, :w * e], e, cx, cy, w, h)
        if hay:
            vieja[:h * e, :w * e] = sub
            trozo[nom] = png(vieja)
    nuevo = [bytearray() for _ in J["partes"]]
    for nom, (i, o, l) in sorted(J["a"].items(), key=lambda x: (x[1][0], x[1][1])):
        t = trozo.get(nom) or crudo[i][o:o + l]
        J["a"][nom] = [i, len(nuevo[i]), len(t)]
        nuevo[i] += t
    for x, t in zip(J["partes"], nuevo):
        sal[x] = bytes(t)
    sal["paq.json"] = json.dumps(J, ensure_ascii=False, separators=(",", ":")).encode()
    # datos
    d["cauces"] = parte_cauces(d.get("cauces", []), cambia)
    nv = vaso.sum()
    pct0, pct = (round(100 * (((x == 2) & (v > 0) & vaso).sum() + (v == 0).sum()) / nv) for x in (b, b2))
    d["est"]["pct"] = int(pct)
    d["brazos"] = {"ha": round(float(q.sum() * ha), 1), "est": round(float(cambia.sum() * ha), 1)}
    fu = d["fuentes"]
    fu["hondo"] = fu["hondo"].replace("en tramos encajados, orillas", "en tramos encajados, brazos y recodos de menos de 80 m de ancho, orillas")
    info = dict(vaso=round(float(nv * ha)), brazos=d["brazos"], celdas=int(cambia.sum()), pct=(int(pct0), int(pct)),
                sat=(round(100 * ((b == 1) & vaso & (v > 0)).sum() / nv), round(100 * ((b2 == 1) & vaso & (v > 0)).sum() / nv)),
                otro=(100 * ((b == 2) & (v > 0) & vaso).sum() / nv, 100 * ((b2 == 2) & (v > 0) & vaso).sum() / nv),
                baja=np.percentile((Z - n)[cambia], [50, 95, 100]).round(1).tolist() if cambia.any() else None,
                hm3=round(float(np.nansum(np.where(cambia, Z - n, 0)) * c * c / 1e6), 3), teselas=len(trozo), curvas=(cada, gorda))
    return p, d, sal, info, (Z, n, cambia, b2)


def paso(d, v, Z, tesela, cx, cy, e):
    """Separación de las curvas finas y de las gruesas (m), leída de una tesela ya dibujada."""
    G = np.where(np.isfinite(Z), Z, d["zFull"])
    G[v == 0] = d["zPozo"]
    dentro = nd.distance_transform_edt(np.isfinite(Z)) > 2.5
    t = tesela.astype(int)
    r = []
    for m, cand in (((t[..., 3] > 100) & (t[..., 3] < 170) & (abs(t[..., 0] - 19) < 4), (1, 2, 5, 10)), (t[..., 3] > 225, (5, 10, 20, 25, 50))):
        y, x = np.nonzero(m)
        y, x = y / e + cy, x / e + cx
        ok = dentro[y.astype(int).clip(0, Z.shape[0] - 1), x.astype(int).clip(0, Z.shape[1] - 1)]
        z = nd.map_coordinates(G, [y[ok] - .5 + .5 / e, x[ok] - .5 + .5 / e], order=1)
        r.append(min(cand, key=lambda s: np.median(abs(z / s - np.round(z / s))) if len(z) else s))
    return tuple(r)


def escribe(p, d, sal):
    sal["datos.json"] = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
    for x, t in sal.items():
        open(p + x, "wb").write(t)
    a = json.load(open(p + "archivos.json"))
    for i, x in enumerate(a["archivos"]):
        t = open(p + x, "rb").read()
        a["t"][i], a["h"][i] = len(t), hashlib.sha1(t).hexdigest()[:8]
    a["v"] = hashlib.sha1("".join(a["h"]).encode()).hexdigest()[:10]
    json.dump(a, open(p + "archivos.json", "w"), ensure_ascii=False, separators=(",", ":"))
    return a["v"]


if __name__ == "__main__":
    p, d, sal, info, _ = rehace(sys.argv[1], sys.argv[2])
    print(sys.argv[2], json.dumps(info, ensure_ascii=False))
    if "--escribe" in sys.argv:
        print("versión", escribe(p, d, sal))
