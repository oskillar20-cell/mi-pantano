"""Agua del día del vuelo en el modelo láser del IGN: zonas planas (sin retorno) y lo que las rodea a su misma cota. No es fondo: es sin dato."""
import heapq
import numpy as np
from numba import njit
from scipy import ndimage as nd


@njit(cache=True)
def _desague(z, reg):
    """Cota de desagüe de cada celda de reg (bool): la del paso más alto que tiene que salvar el agua para salir de reg.
    Donde supera a la cota de la celda, la celda está en una hondonada cerrada. El borde del marco cuenta como salida."""
    H, W = z.shape
    d = z.astype(np.float64); hecho = ~reg
    h = [(0.0, 0)]; h.pop()
    for y in range(H):
        for x in range(W):
            if reg[y, x]:
                if y == 0 or x == 0 or y == H - 1 or x == W - 1:
                    hecho[y, x] = True; heapq.heappush(h, (d[y, x], y * W + x))
                continue
            pega = False
            for dy in range(-1, 2):
                for dx in range(-1, 2):
                    yy = y + dy; xx = x + dx
                    if 0 <= yy < H and 0 <= xx < W and reg[yy, xx]:
                        pega = True
            if pega:
                heapq.heappush(h, (d[y, x], y * W + x))
    while len(h) > 0:
        c, i = heapq.heappop(h); y = i // W; x = i % W
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                yy = y + dy; xx = x + dx
                if 0 <= yy < H and 0 <= xx < W and not hecho[yy, xx]:
                    hecho[yy, xx] = True
                    if d[yy, xx] < c:
                        d[yy, xx] = c
                    heapq.heappush(h, (d[yy, xx], yy * W + xx))
    return d

def _completa(NV, A):
    """El agua que aún no tiene cota (huecos, rebotes) toma la del agua más cercana."""
    falta = A & ~np.isfinite(NV)
    if falta.any():
        _, (iy, ix) = nd.distance_transform_edt(~np.isfinite(NV), return_indices=True)
        NV[falta] = NV[iy[falta], ix[falta]]


def agua_nivel(z5, dentro5, banda=0.35, ha_min=1.0, log=print, puentes=None, tope=None):
    """z5: modelo de 5 m; dentro5: zona del vaso (para no perderse en charcas de fuera).
    puentes: celdas a pocos metros de un puente de OpenStreetMap; tope: cota por encima de la cual nada puede ser fondo (el lleno).
    Devuelve (nivel5: cota del agua del día del vuelo en cada subcelda, nan donde hay terreno; niveles [(cota, ha)])."""
    rug = nd.maximum_filter(z5, 3) - nd.minimum_filter(z5, 3)
    pl = (rug < 0.03) & dentro5
    niv, cnt = np.unique(np.round(z5[pl], 1), return_counts=True)
    A = np.zeros(z5.shape, bool); NV = np.full(z5.shape, np.nan, np.float32); N = []
    for L, c in zip(niv, cnt):
        if c * 25 / 1e4 < ha_min:
            continue
        b = (np.abs(z5 - L) <= banda) & dentro5
        lab, n = nd.label(b, structure=np.ones((3, 3)))
        ids = np.unique(lab[pl & (np.abs(z5 - L) < 0.06)]); ids = ids[ids > 0]
        if ids.size:
            m = np.isin(lab, ids); NV[m & ~A] = L; A |= m; N.append((float(L), float(c * 25 / 1e4)))
    # rebotes falsos del láser en el agua: rachas de celdas muy por debajo de la lámina (Ricobayo: a 460-600 m dentro de un agua a 680 m,
    # con el cauce en la presa a 592 m). Un terreno así estaba inundado, así que el láser no pudo medirlo. Se quitan dos cosas:
    #  1) lo que queda más de 2 m por debajo de la lámina más baja que pilló ningún vuelo;
    #  2) las hondonadas cerradas de más de 2 m pegadas al agua y por debajo de ella que son un serrucho (media altura: en Almendra hay
    #     vuelos a 702 y a 729 m, y entre medias la regla 1 no ve nada). El terreno de verdad que un vuelo vio en seco y queda por debajo
    #     del agua del vuelo vecino es liso y tiene bajada hasta su propia agua: no es hondonada, o lo es sin serrucho, y se queda.
    #     Lo mismo vale para los trozos sueltos de la lámina de un vuelo con el embalse más bajo metidos en la de otro: son agua.
    # Pasan a agua del vuelo. No se quita nada de alrededor: al lado de un rebote la celda vecina ya es la lámina.
    if N:
        reg = dentro5 & ~A
        dist, (iy, ix) = nd.distance_transform_edt(~A, return_indices=True)
        nvc = NV[iy, ix]; del iy, ix
        f = reg & (z5 < min(l for l, _ in N) - 2.0)
        ys, xs = np.nonzero(reg); y0, y1, x0, x1 = max(ys.min() - 1, 0), ys.max() + 2, max(xs.min() - 1, 0), xs.max() + 2; del ys, xs
        des = _desague(np.ascontiguousarray(z5[y0:y1, x0:x1]), np.ascontiguousarray(reg[y0:y1, x0:x1]))
        hoyo = np.zeros(z5.shape, bool); hoyo[y0:y1, x0:x1] = des - z5[y0:y1, x0:x1] > 2.0; del des
        hoyo &= reg & (z5 < nvc - 2.0) & (dist <= 20)
        lab, n = nd.label(hoyo, structure=np.ones((3, 3)))
        if n:
            idx = np.arange(1, n + 1)
            f |= np.isin(lab, idx[(nd.median(rug, lab, idx) > 3.0) | (nd.minimum(z5, lab, idx) < min(l for l, _ in N) - 2.0)])
        del lab, hoyo, dist
        if f.any():
            A |= f
            log(f"   rebotes falsos del láser bajo el agua: {f.sum() * 25 / 1e4:.1f} ha (hasta {float(np.nanmax(nvc[f] - z5[f])):.0f} m por debajo de la lámina); pasan a agua del vuelo")
        del reg, nvc, f
    # Donde se juntan dos vuelos con el agua a distinta altura quedan celdas con cotas intermedias (relleno) que no son ni agua lisa ni
    # terreno. Por la cota no se distinguen de la orilla que midió el vuelo bajo, así que aquí no se tocan: las descarta fondo.py con las
    # imágenes de satélite (las ve mojadas con el embalse claramente por debajo: laser_falso.npy).
    # tableros de puente: el modelo a veces los trae como terreno, y son una pared de lado a lado del embalse que no existe. Se quita lo
    # que cae en la línea de un puente de OpenStreetMap, queda por encima del lleno y es un caballón fino (más de 2 m sobre lo que
    # tiene a los lados en 20 m): el tablero sobre el agua y sobre la orilla, no el estribo, que está a ras del terreno.
    # Un puente antiguo que el embalse tapa queda por debajo del lleno y no se toca: ese sí es fondo.
    if puentes is not None and tope is not None and puentes.any():
        t = np.zeros(z5.shape, bool)
        for sy, sx in nd.find_objects(nd.label(puentes)[0]):
            sy = slice(max(sy.start - 12, 0), sy.stop + 12); sx = slice(max(sx.start - 12, 0), sx.stop + 12); zz = z5[sy, sx]
            t[sy, sx] = puentes[sy, sx] & ~A[sy, sx] & (zz > tope) & (zz - nd.grey_opening(zz, size=9) > 2.0)
        if t.any():
            A |= t
            log(f"   tableros de puente quitados del relieve: {nd.label(t, structure=np.ones((3, 3)))[1]} trozos, {t.sum() * 25 / 1e4:.2f} ha (cota media {float(z5[t].mean()):.1f} m)")
        del t
    # huecos pequeños dentro del agua (ruido del láser sobre el agua)
    lab, n = nd.label(~A)
    if n > 1:
        tam = np.bincount(lab.ravel()); peq = np.where(tam * 25 / 1e4 < 0.3)[0]; peq = peq[peq > 0]
        A |= np.isin(lab, peq)
    # manchas rodeadas de agua y más bajas que ella de punta a punta: restos de esos rebotes o la lámina de un vuelo con el embalse más
    # bajo, que no llega a salir como nivel. En los dos casos lo que hay ahí no es fondo medido.
    if A.any():
        lab, n = nd.label(dentro5 & ~A, structure=np.ones((3, 3)))
        if n:
            idx = np.arange(1, n + 1)
            alto = nd.maximum(z5, lab, idx)
            vec = nd.minimum_filter(np.where(A, np.where(np.isfinite(NV), NV, z5), np.inf).astype(np.float32), 3)
            bajo = nd.minimum(vec, lab, idx)
            falsa = idx[np.isfinite(bajo) & (alto < bajo - banda)]
            if falsa.size:
                m = np.isin(lab, falsa); A |= m
                log(f"   manchas rodeadas de agua y más bajas que ella: {falsa.size}, {m.sum() * 25 / 1e4:.1f} ha; pasan a agua del vuelo")
    _completa(NV, A)
    return NV, N


def agua(z5, dentro5, banda=0.35, ha_min=1.0, log=print):
    """Como agua_nivel, pero devuelve (agua5 bool, niveles [(cota, ha)])."""
    NV, N = agua_nivel(z5, dentro5, banda, ha_min, log)
    return np.isfinite(NV), N


def a_celda(z5, agua5, k):
    """Pasa a celdas de k x k: cota media del terreno (sin las subceldas de agua) y agua si un tercio o más de la celda lo es."""
    H, W = z5.shape[0] // k, z5.shape[1] // k
    zz = z5[:H * k, :W * k].reshape(H, k, W, k); aa = agua5[:H * k, :W * k].reshape(H, k, W, k)
    n = (~aa).sum((1, 3)); s = np.where(aa, 0, zz).sum((1, 3))
    z = np.where(n > 0, s / np.maximum(n, 1), zz.mean((1, 3))).astype(np.float32)
    return z, aa.mean((1, 3)) >= 1 / 3


def quita_pozos(z5, vaso5, zc, log=print, res=5.0):
    """Pozos falsos del relieve del IGN: dentro del vaso no puede haber nada más bajo que el cauce al pie de la presa (zc). Los grupos
    pequeños (menos de media hectárea) de celdas a más de 8 m por debajo de zc son fallos del modelo (Alarcón: un hoyo de 400 m de hondo
    y 50 m de ancho en mitad del agua del vuelo) y se rellenan, con sus paredes, con la mediana del anillo que los rodea. Los grupos
    grandes no se tocan: avisan de que la cota del cauce puede estar mal. Cambia z5 y devuelve cuántos pozos ha rellenado."""
    malo = vaso5 & (z5 < zc - 8.0) & (z5 < 9000)
    if not malo.any():
        return 0
    S8 = np.ones((3, 3), bool); lab, n = nd.label(malo, S8); hechos = 0; tope = int(5000 / (res * res))
    for i, sl in enumerate(nd.find_objects(lab), 1):
        y0, y1 = max(0, sl[0].start - 12), min(z5.shape[0], sl[0].stop + 12); x0, x1 = max(0, sl[1].start - 12), min(z5.shape[1], sl[1].stop + 12)
        g = lab[y0:y1, x0:x1] == i; nc = int(g.sum())
        if nc > tope:
            log(f"   aviso: {nc * res * res / 1e4:.2f} ha del vaso a más de 8 m por debajo del cauce ({zc}): no es un pozo suelto; revisar la cota del cauce"); continue
        gd = nd.binary_dilation(g, S8, iterations=4); an = nd.binary_dilation(gd, S8, iterations=4) & ~gd; zz = z5[y0:y1, x0:x1]
        bueno = an & (zz >= zc - 8.0) & (zz < 9000)
        if bueno.sum() < 8:
            continue
        m = float(np.median(zz[bueno])); hondo = float(m - zz[g].min())
        zz[gd & (zz < m)] = m; hechos += 1
        log(f"   pozo falso del relieve: {nc} celdas de {res:g} m en ({(x0 + x1) // 2}, {(y0 + y1) // 2}), {hondo:.0f} m por debajo de lo que lo rodea ({m:.1f}); rellenado")
    return hechos
