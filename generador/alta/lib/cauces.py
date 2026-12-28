"""Cauces con nombre: red de drenaje del relieve terminado, nombres de OpenStreetMap (Overture) y del nomenclátor del IGN."""
import unicodedata, difflib
import numpy as np
from scipy import ndimage as nd
import rios, geo


def sin_tildes(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")


class Red:
    """Red de drenaje de todo el marco con salida en la presa."""

    def __init__(self, T, muro, presa_yx, cell, quema=None, km2_min=0.4, log=print):
        H, W = T.shape; self.H, self.W, self.cell = H, W, cell
        Tm = np.where(muro, 9999.0, T).astype(np.float64)
        if quema is not None:
            Tm[quema] -= 0.5                           # el cauce conocido manda al trazar (solo para el trazado)
        sem = np.zeros((H, W), bool); sem[presa_yx] = True
        self.padre, acum, self.orden = rios.red(Tm, sem, con_orden=True)
        self.km2 = (acum * cell * cell / 1e6).astype(np.float32)
        k = self.km2.ravel(); self.es = k >= km2_min
        idx = np.flatnonzero(self.es); self.idx = idx
        p = self.padre[idx]; ok = (p >= 0); ok[ok] &= self.es[p[ok]]
        self.nh = np.zeros(H * W, np.int32); np.add.at(self.nh, p[ok], 1)
        # hijo principal de cada celda: el de más cuenca
        self.hijo = np.full(H * W, -1, np.int64)
        o = np.argsort(k[idx[ok]], kind="stable"); self.hijo[p[ok][o]] = idx[ok][o]
        # arroyos: de cada cabecera aguas abajo mientras se sea el hijo principal
        self.arroyo = np.full(H * W, -1, np.int32); self.A = []
        cab = idx[self.nh[idx] == 0]
        cab = cab[np.argsort(-k[cab])]
        for h in cab:
            L = [int(h)]; i = int(h)
            while True:
                j = int(self.padre[i])
                if j < 0 or not self.es[j] or self.hijo[j] != i:
                    break
                L.append(j); i = j
            self.arroyo[L] = len(self.A); self.A.append(np.array(L, np.int64))
        # las celdas con hijos que no han quedado en ningún arroyo no existen: cada celda con hijos tiene un hijo principal
        log(f"red de drenaje: {len(idx)} celdas con más de {km2_min} km2, {len(self.A)} arroyos")

    def baja(self, i, tope=40000):
        """Camino aguas abajo desde la celda i (incluida) hasta la salida."""
        L = [int(i)]
        while len(L) < tope:
            j = int(self.padre[L[-1]])
            if j < 0 or not self.es[j]:
                break
            L.append(j)
        return L

    def xy(self, i):
        i = np.asarray(i)
        return (i % self.W) + 0.5, (i // self.W) + 0.5


def cerca(red, x, y, R, mayor=True):
    """Celda de la red a menos de R celdas del punto (x, y): la de más cuenca (mayor) o la más cercana. -1 si no hay."""
    H, W = red.H, red.W; r = int(np.ceil(R))
    xi, yi = int(np.floor(x)), int(np.floor(y))
    x0, x1, y0, y1 = max(0, xi - r), min(W, xi + r + 1), max(0, yi - r), min(H, yi + r + 1)
    if x0 >= x1 or y0 >= y1:
        return -1
    es = red.es.reshape(H, W)[y0:y1, x0:x1]
    if not es.any():
        return -1
    yy, xx = np.nonzero(es); d = np.hypot(xx + x0 + 0.5 - x, yy + y0 + 0.5 - y); ok = d <= R
    if not ok.any():
        return -1
    yy, xx, d = yy[ok], xx[ok], d[ok]
    j = int(np.argmax(red.km2[y0:y1, x0:x1][yy, xx])) if mayor else int(np.argmin(d))
    return int((yy[j] + y0) * W + xx[j] + x0)


def nombres_osm(red, cursos, lleno, log=print):
    """cursos: [dict(n, rio(bool), P[n,2] en celdas)]. Cada curso con nombre se sigue por la red aguas abajo mientras la red va
    junto a él. Devuelve nom [H*W] (índice de nombre o -1) y la lista de nombres."""
    from scipy.spatial import cKDTree
    H, W = red.H, red.W
    d_or = nd.distance_transform_edt(lleno); semi = nd.maximum_filter(d_or, size=41)        # medio ancho del embalse por la zona
    cerca_agua = nd.binary_dilation(lleno, iterations=3)
    def R(x, y):
        xi, yi = int(np.clip(x, 0, W - 1)), int(np.clip(y, 0, H - 1))
        return 10 + 1.2 * float(semi[yi, xi]) if cerca_agua[yi, xi] else 6.0
    largo = {}
    for c in cursos:
        c["L"] = float(np.hypot(*np.diff(c["P"], axis=0).T).sum()) if len(c["P"]) > 1 else 0.0
        largo[c["n"]] = largo.get(c["n"], 0.0) + c["L"]
    orden = sorted(cursos, key=lambda c: (not c["rio"], -largo[c["n"]], -c["L"]))
    nombres = []; idn = {}; nom = np.full(H * W, -1, np.int32); hechos = 0; fallos = []

    def sigue(P, k):
        """Celdas de la red que siguen el curso P desde su primer punto, aguas abajo."""
        qa = -1
        for a in range(0, min(len(P), 400), 2):
            qa = cerca(red, P[a, 0], P[a, 1], R(*P[a]))
            if qa >= 0: break
        if qa < 0:
            return []
        cam = red.baja(qa); x, y = red.xy(np.array(cam))
        d, ip = cKDTree(P).query(np.column_stack([x, y]))
        tol = np.array([1.5 * R(*P[i]) for i in ip]); ult = len(P) - 1
        L = []; lejos = 0; dfin = 1e9; ifin = -1
        for i, q in enumerate(cam):
            if nom[q] >= 0 and nom[q] != k:
                break                                    # ya es otro río con nombre: aquí desemboca
            if i and red.hijo[q] != cam[i - 1] and ip[i] >= ult - 3:
                break                                    # entra en un cauce mayor justo donde acaba el curso: es su desembocadura
            if ip[i] >= ult:                             # se ha llegado al final del curso: se corta donde más cerca pasa
                if d[i] < dfin: dfin = d[i]; ifin = len(L)
                elif d[i] > dfin + 4: break
            lejos = lejos + 1 if d[i] > tol[i] else 0
            if lejos > 8:
                break
            L.append(q)
        if ifin >= 0: L = L[:ifin + 1]
        elif lejos: L = L[:len(L) - lejos]
        return L

    for c in orden:
        P, _ = geo.densifica(c["P"], 1.0)
        P = P[(P[:, 0] >= 0) & (P[:, 1] >= 0) & (P[:, 0] < W) & (P[:, 1] < H)]
        if len(P) < 3:
            continue
        k = idn.get(c["n"], len(nombres))
        L = sigue(P, k)
        if len(L) < 0.3 * len(P):                        # ¿está dibujado aguas arriba?
            L2 = sigue(P[::-1], k)
            if len(L2) > len(L): L = L2
        if len(L) < 4:
            fallos.append(c["n"]); continue
        if k == len(nombres):
            idn[c["n"]] = k; nombres.append(c["n"])
        nom[L] = k; hechos += 1
    # continuidad: un río no pierde el nombre un rato para recuperarlo aguas abajo
    relleno = 0
    for q0 in np.flatnonzero(nom >= 0):
        j = int(red.padre[q0])
        if j < 0 or not red.es[j] or nom[j] >= 0:
            continue
        k = nom[q0]; L = []
        while j >= 0 and red.es[j] and nom[j] < 0 and len(L) < 200:
            L.append(j); j = int(red.padre[j])
        if j >= 0 and nom[j] == k and L:
            nom[L] = k; relleno += len(L)
    log(f"nombres de OpenStreetMap: {hechos} cursos casados con la red, {len(nombres)} nombres; {relleno} celdas rellenadas entre tramos del mismo río; "
        f"sin casar: {sorted(set(fallos))[:14]}")
    return nom, nombres


def nombres_ngbe(red, nom, nombres, puntos, R=7.0, log=print):
    """puntos: [(nombre, x, y)] del nomenclátor (cursos de agua). Pone nombre a los arroyos que no lo tienen."""
    n = 0
    for nb, x, y in puntos:
        q = cerca(red, x, y, R, mayor=False)
        if q < 0 or nom[q] >= 0:
            continue
        a = red.arroyo[q]
        if a < 0:
            continue
        L = red.A[a]
        if (nom[L] >= 0).mean() > 0.3:
            continue
        if nb in nombres:
            k = nombres.index(nb)
        else:
            k = len(nombres); nombres.append(nb)
        nom[L[nom[L] < 0]] = k; n += 1
    log(f"nombres del nomenclátor del IGN: {n} arroyos más")
    return nom, nombres


def oficial(nombres, cursos_xy, ngbe, log=print):
    """Cambia cada nombre de OpenStreetMap por el del nomenclátor si es el mismo escrito de otra forma y está al lado.
    cursos_xy: {nombre: array [n, 2] de puntos del curso}; ngbe: [(nombre, x, y)]. Devuelve {nombre: nombre oficial}."""
    cam = {}
    for nb, P in cursos_xy.items():
        a = sin_tildes(nb); mejor = None
        for mb, x, y in ngbe:
            b = sin_tildes(mb)
            if a == b:
                mejor = None; break
            igual = b.endswith(" " + a) or difflib.SequenceMatcher(None, a, b).ratio() >= 0.86
            if igual and np.hypot(P[:, 0] - x, P[:, 1] - y).min() <= 40:
                mejor = mb
        if mejor:
            cam[nb] = mejor
    if cam:
        log("nombres pasados a la forma del nomenclátor:", cam)
    return cam


def clases(red, nom, nombres, es_rio, principal, umbrales=(2.5, 20.0, 150.0)):
    """Clase 0..3 de cada celda de la red: por cuenca dentro del marco; los ríos de OpenStreetMap, 2 como poco; el río de la
    presa, 3; los arroyos con nombre, 1 como poco. Aguas abajo la clase no baja."""
    k = red.km2.ravel(); c = np.zeros(red.H * red.W, np.int8)
    for u in umbrales:
        c[red.es & (k >= u)] += 1
    for i, nb in enumerate(nombres):
        m = nom == i
        c[m] = np.maximum(c[m], 3 if nb == principal else 2 if es_rio.get(nb) else 1)
    idx = red.idx[np.argsort(k[red.idx], kind="stable")]
    pa = red.padre
    for i in idx:                                        # de arriba abajo: el padre, al menos como el hijo
        j = pa[i]
        if j >= 0 and c[j] < c[i]:
            c[j] = c[i]
    return c


def tramos(red, c, nom, nombres, dentro, estimado, largo_max=400, minimo=4):
    """Polilíneas de los cauces dentro de `dentro` (bool [H, W]): [dict(c, n, e?, pts)], cortadas donde cambia la clase, el nombre
    o si es estimado, y cada `largo_max` celdas."""
    W = red.W; den = dentro.ravel(); est = estimado.ravel(); sal = []
    for L in red.A:
        m = den[L]
        if m.sum() < minimo:
            continue
        # rachas dentro
        i = 0; n = len(L)
        while i < n:
            if not m[i]:
                i += 1; continue
            j = i
            while j < n and m[j]:
                j += 1
            R = L[i:j]
            if len(R) >= minimo:
                fin = int(red.padre[R[-1]]) if j == n else -1            # hasta la celda donde desemboca
                e = est[R].copy()
                # rachas estimadas de menos de 3 celdas no cuentan, y las medidas de menos de 3 entre estimadas tampoco
                for val in (True, False):
                    a = 0
                    while a < len(e):
                        if e[a] == val:
                            b = a
                            while b < len(e) and e[b] == val: b += 1
                            if b - a < 3 and (a > 0 or b < len(e)): e[a:b] = not val
                            a = b
                        else:
                            a += 1
                clave = [(int(c[q]), int(nom[q]), bool(v)) for q, v in zip(R, e)]
                a = 0
                while a < len(R):
                    b = a
                    while b < len(R) and clave[b] == clave[a]: b += 1
                    trozo = list(R[a:b + 1]) if b < len(R) else list(R[a:b]) + ([fin] if fin >= 0 and den[fin] else [])
                    npz = max(1, int(np.ceil(len(trozo) / largo_max)))
                    cortes = np.linspace(0, len(trozo) - 1, npz + 1).round().astype(int)
                    for u, v in zip(cortes[:-1], cortes[1:]):
                        t = np.array(trozo[u:v + 1])
                        if len(t) < 2: continue
                        P = np.column_stack(red.xy(t))
                        P = geo.suaviza(P, 5)
                        P = np.array(rios.simplifica(P, 0.3))
                        d = dict(c=clave[a][0], n=nombres[clave[a][1]] if clave[a][1] >= 0 and len(t) >= 15 else "", pts=np.round(P, 1).tolist())
                        if clave[a][2]: d["e"] = 1
                        sal.append(d)
                    a = b
            i = j
    return sal
