#!/usr/bin/env python3
"""Corrige el fondo de los brazos estrechos de un embalse y rehace lo que depende de él.

Donde el agua medía menos de 120 m de orilla a orilla el día del vuelo láser, el satélite falla: suele dar el fondo
demasiado alto. Ahí se estima con la pendiente de la ladera que tiene al lado y se marca como estimado (rayado en la app).

  hondura = min(A · D^B · (pend + C)^E, TOPE)     D: metros a la orilla · pend: pendiente media de la ladera, 10 a 30 m

Los coeficientes salen de calibrar.py: se finge un nivel de agua más alto que el del vuelo y se compara con el láser
(28 embalses, fallo medio 0,9 m). Con los mapas de solo satélite que tuvieron Jándula, Valdecañas, Benagéber, Cíjara,
García de Sola y Orellana antes del láser, donde esta cuenta da más fondo que el satélite falla menos que él (1,4 m
frente a 2,5 en diferencias de 1 a 3 m); donde da menos, empatan. Por eso solo se baja el fondo, nunca se sube. La mejora
llega hasta los 120 m de ancho; más allá ya no se nota.
Dentro de un brazo el fondo no baja más que su propia salida, y si a la boca el satélite hace de muro, se abre un paso
de una celda.

Con --previo se deshace antes la corrección que ya llevara el embalse: la carpeta trae sus archivos de antes de ella
(fondo.png, datos.json, pend.png y formas.png).

Uso: python3 brazos.py <carpeta raíz del repo> <id> [--previo <carpeta>] [--escribe]
"""
import hashlib, heapq, io, json, os, re, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from skimage.measure import find_contours
from skimage.morphology import reconstruction

A, B, C, E, TOPE = 0.1792, 1.3816, 0.0566, 1.0915, 7.3
PASO = 15           # celdas: si el paso tuviera que ser más largo no se abre
LEJOS = 300         # m: sin láser en la orilla más cerca que esto no se toca
ANCHO = 120         # m de orilla a orilla
MINIMO = 0.3        # m: por debajo de esta diferencia, o si el satélite da más fondo, manda el satélite
MURO = 0.3          # m: lo que tiene que estorbar la boca de un brazo para abrir paso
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


def nivel_vuelo(Z, orilla):
    """Cota del agua el día del vuelo en cada sitio: hay embalses volados en varios días, con niveles distintos.

    En cada punto, el percentil 10 de las 60 celdas de orilla más cercanas, en una rejilla de 5 en 5 celdas.
    """
    y, x = np.nonzero(orilla)
    h, w = Z.shape
    gy, gx = np.mgrid[2:h + 5:5, 2:w + 5:5]
    _, i = cKDTree(np.c_[y, x]).query(np.c_[gy.ravel(), gx.ravel()], k=min(60, len(y)), workers=-1)
    g = np.percentile(Z[y, x][i], 10, axis=1).reshape(gy.shape)
    return np.kron(g, np.ones((5, 5)))[:h, :w]


def corrige(d, v, b, Z, alt):
    """Devuelve el fondo nuevo, las celdas que cambian y las que se han mirado."""
    pozo, laser = v == 0, (b == 0) & np.isfinite(Z)
    agua = (np.isfinite(Z) & (b > 0)) | pozo
    orilla = laser & nd.binary_dilation(agua, S8)
    if orilla.sum() < 60:                                  # sin láser en la orilla no hay con qué estimar
        return Z.copy(), np.zeros_like(agua), np.zeros_like(agua)
    nivel = nivel_vuelo(Z, orilla)
    alt = alt - np.median((alt - Z)[laser])
    D, estrecha, pend = rasgos(np.where(laser, Z, alt), agua, nivel, d["cell"])
    est = nivel - hondura(D, pend)
    q = estrecha & (b == 1) & np.isfinite(est) & np.isfinite(Z)
    lejos = nd.distance_transform_edt(~orilla) * d["cell"]
    q &= lejos <= LEJOS
    q &= np.nan_to_num(Z) <= nivel + .5                    # si no, esa agua es de otra pasada del vuelo y no se sabe su nivel
    # dentro del brazo, ninguna celda más honda que el punto por donde su agua sale al resto del embalse
    dentro = np.where(q, est, np.where(agua, -9999., 9999.))
    sale = reconstruction(np.where(q, 9999., dentro), dentro, method="erosion")
    est = np.where(sale < 9000, np.maximum(sale, est), est)
    est = Z - (Z - est) * np.clip(3 - 3 * lejos / LEJOS, 0, 1)     # sin escalón donde se acaba el láser
    baja = q & (Z - est > MINIMO)
    n = np.where(baja, est, Z)
    paso = abre_boca(np.where(pozo, d["zPozo"] - 5, n), agua, baja)
    n = np.where(np.isfinite(paso), paso, n)
    cambia = baja | np.isfinite(paso)
    n = np.where(cambia, d["zBase"] + np.round((n - d["zBase"]) * d["zEsc"]) / d["zEsc"], Z)
    return n, cambia, q


def abre_boca(S, agua, q):
    """Paso de una celda desde cada brazo que queda cortado hasta el agua honda, por donde menos estorba."""
    h, w = S.shape
    s, den, brazo = np.where(agua, S, 9999.).ravel(), agua.ravel(), q.ravel()
    sal = np.full(h * w, np.nan)
    lab, k = nd.label(agua, S8)
    if not q.any():
        return sal.reshape(h, w)
    ini = nd.minimum_position(np.where(agua, S, 9999.), lab, range(1, k + 1))
    viene, visto, cola = np.full(h * w, -1, np.int64), np.zeros(h * w, bool), []
    for y, x in ini:
        i = int(y) * w + int(x)
        visto[i] = True
        cola.append((float(s[i]), i))
    heapq.heapify(cola)
    vec = [(dy * w + dx, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]
    while cola:
        z, i = heapq.heappop(cola)
        for o, dx in vec:
            j = i + o
            if 0 <= j < h * w and den[j] and not visto[j] and abs(j % w - i % w) <= 1:
                visto[j], viene[j] = True, i
                camino, fuera, t = [], 0, i
                if brazo[j] and s[j] < z - MURO:
                    while t >= 0 and fuera <= PASO:
                        if s[t] > s[j]:
                            camino.append(t)
                            fuera += not brazo[t]
                        t = viene[t]
                if camino and fuera <= PASO:
                    for t in camino:
                        s[t] = s[j]
                        if not brazo[t]:
                            sal[t] = s[j]
                    heapq.heappush(cola, (float(s[j]), j))
                else:
                    heapq.heappush(cola, (max(z, float(s[j])), j))
    return sal.reshape(h, w)


def curvas(Z, d, v, e, x0, y0, w, h, cada, gorda):
    """Curvas de nivel de una ventana (en celdas), a e píxeles por celda."""
    G = np.where(np.isfinite(Z), Z, d["zFull"])
    G[v == 0] = d["zPozo"]
    m = 3
    X0, Y0 = max(0, x0 - m), max(0, y0 - m)
    G = G[Y0:y0 + h + m, X0:x0 + w + m]
    s, W, H = 4, int(w * e), int(h * e)
    capas = {}
    for bajo in np.arange(cada, d["zFull"] - np.nanmin(G), cada):      # metros por debajo del lleno
        z = d["zFull"] - bajo
        k = MARCA if abs(bajo / gorda - round(bajo / gorda)) < 1e-6 else LISO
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


class Archivos:
    """Las teselas de un embalse, sueltas o dentro de paq*.bin."""

    def __init__(self, p):
        self.p, self.J, self.nuevos = p, None, {}
        if os.path.exists(p + "paq.json"):
            self.J = json.load(open(p + "paq.json"))
            self.crudo = [open(p + x, "rb").read() for x in self.J["partes"]]

    def lee(self, nom):
        if self.J and nom in self.J["a"]:
            i, o, l = self.J["a"][nom]
            return self.crudo[i][o:o + l]
        return open(self.p + nom, "rb").read() if os.path.exists(self.p + nom) else None

    def salida(self):
        sal = {k: t for k, t in self.nuevos.items() if not (self.J and k in self.J["a"])}
        if self.J and len(sal) < len(self.nuevos):
            partes = [bytearray() for _ in self.crudo]
            for nom, (i, o, l) in sorted(self.J["a"].items(), key=lambda x: (x[1][0], x[1][1])):
                t = self.nuevos.get(nom) or self.crudo[i][o:o + l]
                self.J["a"][nom] = [i, len(partes[i]), len(t)]
                partes[i] += t
            sal.update({x: bytes(t) for x, t in zip(self.J["partes"], partes)})
            sal["paq.json"] = json.dumps(self.J, ensure_ascii=False, separators=(",", ":")).encode()
        return sal


def jpg(im, a):
    f = io.BytesIO()
    Image.fromarray(a.clip(0, 255).round().astype(np.uint8)).save(f, "JPEG", qtables=im.quantization, subsampling=0)
    return f.getvalue()


def rehace(raiz, ide, previo=None):
    p, d, v, b, Z, alt = lee(raiz, ide)
    Z0, b0 = Z, b
    if previo:                                             # fondo de partida: el de hoy sin la corrección anterior
        f = abre(os.path.join(previo, "fondo.png")).astype(int)
        antes = (f[..., 2] == 1) & (b == 2)
        v = np.where(antes, f[..., 0] << 8 | f[..., 1], v)
        b = np.where(antes, 1, b)
        Z = np.where((v > 0) & (v < 4095), d["zBase"] + v / d["zEsc"], np.nan)
        d["cauces"] = json.load(open(os.path.join(previo, "datos.json"), encoding="utf8")).get("cauces", [])
    n, est, q = corrige(d, v, b, Z, alt)
    cambia = est | (np.nan_to_num(np.abs(n - Z0)) > .001) | (previo is not None and b != b0)
    c, sal = d["cell"], {}
    vaso = v < 4095
    lejos = nd.distance_transform_edt(~cambia)            # celdas a lo que cambia
    ha = c * c / 1e4
    # fondo
    v2 = np.where(est, np.round((np.nan_to_num(n) - d["zBase"]) * d["zEsc"]), v).astype(int)
    b2 = np.where(est, 2, b)
    sal["fondo.png"] = png(np.dstack([v2 >> 8, v2 & 255, b2]).astype(np.uint8))
    # pendiente y formas: sin dato en lo estimado ni a 3 celdas
    cerca = nd.distance_transform_edt(~est) <= 3.2 if est.any() else est
    for x, modo, nada in (("pend.png", "RGB", (0, 128, 0)), ("formas.png", "RGBA", 0)):
        a = abre(p + x, modo).copy()
        if previo:
            m = lejos <= 6
            a[m] = abre(os.path.join(previo, x), modo)[m]
        a[cerca] = nada
        sal[x] = png(a)
    # relieve: a la imagen de antes se le suma lo que cambia la sombra
    T0 = np.where(np.isfinite(Z0), Z0, np.where(v == 0, d["zPozo"], alt))
    T1 = np.where(np.isfinite(n), n, T0)
    im = Image.open(p + "relieve.jpg")
    rel = np.array(im.convert("RGB")).astype(float)
    X0, X1 = sombra(T0, c), sombra(T1, c)
    dentro = nd.binary_erosion(np.isfinite(Z0), S8, iterations=2)
    k, *_ = np.linalg.lstsq(X0[dentro], rel.mean(-1)[dentro], rcond=None)
    dif = np.where(lejos < 9, (X1 - X0) @ k, 0)
    sal["relieve.jpg"] = jpg(im, rel + dif[..., None])
    arch = Archivos(p)
    for capa in ("relieve", "relievex"):
        R = d["tiles"].get(capa)
        for t in R["tiles"] if R else ():
            tc = R["T"] // c
            cx, cy = (int(x) * tc for x in t.split("_"))
            m = np.zeros((tc, tc), np.float32)
            g = dif[cy:cy + tc, cx:cx + tc]
            if not (np.abs(g) > 2).any():
                continue
            m[:g.shape[0], :g.shape[1]] = g
            nom = "t/%s/%s.jpg" % (capa, t)
            crudo = arch.lee(nom)
            if crudo:
                im = Image.open(io.BytesIO(crudo))
                m = np.array(Image.fromarray(m).resize(im.size, Image.BILINEAR))
                arch.nuevos[nom] = jpg(im, np.array(im.convert("RGB")).astype(float) + m[..., None])
    # 3D: media de cada bloque
    a = abre(p + "sup3d.png").astype(int)
    h3, w3 = a.shape[:2]
    kk = Z.shape[0] // h3
    dz = np.where(cambia, n - Z0, 0)[:h3 * kk, :w3 * kk].reshape(h3, kk, w3, kk).mean((1, 3))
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
    tc = d["curvas"]["T"] // c
    tes = {t: x for t in d["curvas"]["tiles"] if (x := arch.lee("t/curvas/%s.png" % t))}
    mayor = max(tes, key=lambda t: len(tes[t]))
    im = abre(io.BytesIO(tes[mayor]), "RGBA")
    cada, gorda, encaje = paso(d, v, Z0, im, *(int(x) * tc for x in mayor.split("_")), im.shape[1] // tc)
    sal["curvas.png"] = png(repinta(abre(p + "curvas.png", "RGBA"), 1, 0, 0, W, H)[0].astype(np.uint8))
    for t, crudo in tes.items():
        cx, cy = (int(x) * tc for x in t.split("_"))
        w, h = min(tc, W - cx), min(tc, H - cy)
        if not cambia[max(0, cy - 2):cy + h + 2, max(0, cx - 2):cx + w + 2].any():
            continue
        vieja = abre(io.BytesIO(crudo), "RGBA").copy()
        e = vieja.shape[1] // tc
        sub, hay = repinta(vieja[:h * e, :w * e], e, cx, cy, w, h)
        if hay:
            vieja[:h * e, :w * e] = sub
            arch.nuevos["t/curvas/%s.png" % t] = png(vieja)
    teselas = len(arch.nuevos)
    sal.update(arch.salida())
    # datos
    d["cauces"] = parte_cauces(d.get("cauces", []), est)
    nv = vaso.sum()
    parte = lambda B, V: (100 * ((B == 1) & vaso & (V > 0)).sum() / nv, 100 * (((B == 2) & vaso) | (V == 0)).sum() / nv,
                          100 * ((B == 2) & vaso & (d["zBase"] + V / d["zEsc"] > d["zPozo"])).sum() / nv)
    f = abre(p + "fondo.png").astype(int)
    a0, a1 = parte(f[..., 2], f[..., 0] << 8 | f[..., 1]), parte(b2, v2)
    d["est"]["pct"] = max(0, d["est"]["pct"] + int(round(a1[1])) - int(round(a0[1])))
    d["brazos"] = {"ha": round(float(q.sum() * ha), 1), "est": round(float(est.sum() * ha), 1)}
    fu = d["fuentes"]
    fu["fondo"] = re.sub(r"(se ha visto en seco \(el )%d %%" % round(a0[0]), lambda m: m[1] + "%d %%" % round(a1[0]), fu["fondo"])
    h = fu.get("hondo", "").replace("menos de 80 m de ancho", "menos de 120 m de ancho")
    if "menos de 120 m de ancho" not in h:
        if "en tramos encajados, orillas" in h:
            h = h.replace("en tramos encajados, orillas", "en tramos encajados, brazos y recodos de menos de 120 m de ancho, orillas")
        else:
            h = (h + " Los brazos y recodos que el día del vuelo tenían menos de 120 m de agua de orilla a orilla (%s ha corregidas) van "
                 "estimados con la pendiente de su orilla: ahí el satélite no distingue bien la orilla y suele dar el fondo más alto de lo que está." % str(d["brazos"]["est"]).replace(".", ",")).strip()
    if round(a1[2]) >= 1:
        h = re.sub(r"Otro \d+ % es agua", "Otro %d %% es agua" % round(a1[2]), h)
    fu["hondo"] = h
    dz = (Z - n)[est]
    info = dict(brazos=d["brazos"], celdas=int(est.sum()), tocadas=int(cambia.sum()), sat=(round(a0[0]), round(a1[0])), est=(round(a0[1]), round(a1[1])), pct=d["est"]["pct"],
                otro=(round(a0[2], 1), round(a1[2], 1)), baja=dz.size and [float(x) for x in np.percentile(dz, [50, 95, 100]).round(1)],
                desde_hoy=[float(x) for x in np.percentile((n - Z0)[cambia], [5, 50, 95]).round(1)] if cambia.any() else 0, teselas=teselas, curvas=(cada, gorda, encaje))
    return p, d, sal, info


def paso(d, v, Z, tesela, cx, cy, e):
    """Separación de las curvas finas y de las gruesas (m): la pareja que mejor repite una tesela ya dibujada."""
    h, w = min(tesela.shape[0] // e, Z.shape[0] - cy), min(tesela.shape[1] // e, Z.shape[1] - cx)
    dentro = np.kron(nd.distance_transform_edt(np.isfinite(Z))[cy:cy + h, cx:cx + w] > 2.5, np.ones((e, e), bool))
    t = tesela[:h * e, :w * e, 3].astype(int)
    falla = {}
    for par in ((1, 5), (1, 10), (2, 10), (2, 20), (5, 10), (5, 20), (5, 25), (10, 50)):
        m = curvas(Z, d, v, e, cx, cy, w, h, *par)[..., 3].astype(int)
        falla[par] = np.abs(m - t)[dentro].mean() / max(1, t[dentro].mean())
    mejor = min(falla, key=falla.get)
    return mejor + (round(float(falla[mejor]), 2),)


def escribe(p, d, sal):
    sal["datos.json"] = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
    for x, t in sal.items():
        open(p + x, "wb").write(t)
    a = json.load(open(p + "archivos.json"))
    for lista, t, h in (("archivos", "t", "h"), ("extra", "te", "he")):
        for i, x in enumerate(a[lista]):
            if x in sal:
                a[t][i], a[h][i] = len(sal[x]), hashlib.sha1(sal[x]).hexdigest()[:8]
    a["v"] = hashlib.sha1("".join(a["h"] + a["he"]).encode()).hexdigest()[:10]
    json.dump(a, open(p + "archivos.json", "w"), ensure_ascii=False, separators=(",", ":"))
    return a["v"]


if __name__ == "__main__":
    antes = sys.argv[sys.argv.index("--previo") + 1] if "--previo" in sys.argv else None
    p, d, sal, info = rehace(sys.argv[1], sys.argv[2], antes)
    print(sys.argv[2], json.dumps(info, ensure_ascii=False))
    if "--escribe" in sys.argv:
        print("versión", escribe(p, d, sal))
