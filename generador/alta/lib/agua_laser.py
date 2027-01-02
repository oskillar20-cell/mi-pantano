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


def relleno_nominal(z5, NV, nmn, log=print, anillo=2):
    """Láminas planas a la cota nominal del embalse (el lleno o algo más) que no pueden ser agua a esa cota, porque lo que las rodea queda
    por debajo: son zonas de agua donde el láser no dio eco y que el modelo del IGN rellena con la cota nominal del embalse. En Iznájar,
    290 ha a 422,0 m (un metro sobre el lleno) en manchas metidas dentro de la lámina de 381,6 m del día del vuelo: el 95 % de su borde
    es esa lámina, y las imágenes de satélite las ven mojadas con el mismo volumen que ella (114-200 hm3; la orilla de láser de 383-386 m
    no se moja hasta los 245-325). Una lámina de verdad tiene la orilla a su altura o por encima. A cada mancha se le pone en el relieve
    la cota del agua de verdad que la toca o, si no toca ninguna (pozas del río en la cola), la de su orilla más baja; después hay que
    volver a pasar agua_nivel. Cambia z5 y devuelve la máscara (None si no hay ninguna)."""
    alta = np.isfinite(NV) & (NV >= nmn - 0.5)
    if not alta.any():
        return None
    lab, n = nd.label(alta, structure=np.ones((3, 3))); idx = np.arange(1, n + 1)
    L = np.asarray(nd.median(NV, lab, idx), float)                          # cota de cada mancha
    dil = nd.grey_dilation(lab, size=2 * anillo + 1); ring = (dil > 0) & (lab == 0)
    rid = dil[ring] - 1; zr = z5[ring]; nvr = NV[ring]; del dil, ring
    o = np.argsort(rid, kind="stable"); rid, zr, nvr = rid[o], zr[o], nvr[o]; corte = np.searchsorted(rid, np.arange(n + 1))
    nuevo = np.full(n + 1, np.nan, np.float32); ha_l = ha_p = 0.0; n_l = n_p = 0; cot = []
    tam = np.asarray(nd.sum(alta, lab, idx)) * 25 / 1e4
    for i in range(n):
        a, b = corte[i], corte[i + 1]
        if b - a < 8:
            continue
        z_, w_ = zr[a:b], nvr[a:b]
        if (z_ < L[i] - 1.0).mean() < 0.5:                                  # la orilla está a su altura: puede ser agua de verdad a esa cota
            continue
        ag = np.isfinite(w_) & (w_ < L[i] - 3.0)
        if ag.mean() >= 0.1:
            nuevo[i + 1] = float(np.median(w_[ag])); ha_l += tam[i]; n_l += 1; cot.append(float(nuevo[i + 1]))
        else:
            nuevo[i + 1] = float(np.percentile(z_, 10)); ha_p += tam[i]; n_p += 1
    m = np.isfinite(nuevo[lab])
    if not m.any():
        return None
    z5[m] = nuevo[lab][m]
    log(f"   relleno a la cota nominal del embalse ({float(np.median(L)):.1f} m) dentro de un agua más baja: {n_l} manchas, {ha_l:.1f} ha, pasan a la cota de la "
        f"lámina que las toca ({min(cot) if cot else float('nan'):.1f} a {max(cot) if cot else float('nan'):.1f} m); {n_p} pozas sueltas de la cola, {ha_p:.1f} ha, a la de su orilla más baja")
    return m


def motas_nominales(z5, nmn, dentro5=None, log=print, anillo=2):
    """Celdas sueltas y manchas pequeñas a la cota nominal del embalse en lo que estaba en seco el día del vuelo: charcos o sombras sin eco
    del láser que el modelo del IGN rellena con esa cota y que agua_nivel no mira por pequeñas (menos de 1 ha). En Iznájar, 4.200 celdas
    de 5 m a 422,0 m exactos repartidas en 1.900 manchas por la franja de 383 a 421 m (una, en el estribo del puente del Molinillo): en
    el mapa serían agujas de hasta 30 m. La cota nominal se reconoce porque es, con mucho, el valor más repetido cerca del lleno. Las
    manchas con la mayor parte de su borde más de 1 m por debajo se rellenan con la media de lo que las rodea, de fuera adentro.
    Cambia z5 y devuelve la máscara de lo cambiado (None si no hay nada)."""
    ok = (z5 < 9000) & np.isfinite(z5)
    cand = ok & (z5 > nmn - 0.5) & (z5 < nmn + 1.5)
    if dentro5 is not None:
        cand &= dentro5
    v = np.round(z5[cand].astype(np.float64), 2)
    if v.size < 200:
        return None
    u, c = np.unique(v, return_counts=True); zn = float(u[np.argmax(c)])
    if c.max() < 200 or c.max() < 10 * np.median(c):                       # ningún valor se repite de más: no hay relleno nominal
        return None
    m = ok & (np.abs(z5 - zn) < 0.006)
    if dentro5 is not None:
        m &= dentro5
    lab, n = nd.label(m, structure=np.ones((3, 3)))
    if not n:
        return None
    dil = nd.grey_dilation(lab, size=2 * anillo + 1); ring = (dil > 0) & (lab == 0) & ok
    rid = dil[ring]; bajo = (z5[ring] < zn - 1.0).astype(np.float64); del dil, ring
    tot = np.bincount(rid, minlength=n + 1).astype(np.float64); baj = np.bincount(rid, weights=bajo, minlength=n + 1)
    mala = (tot >= 4) & (baj >= 0.5 * tot); mala[0] = False
    q = mala[lab]
    if not q.any():
        return None
    # relleno de fuera adentro: cada vuelta da a las celdas con algún vecino bueno la media de sus vecinos buenos
    zz = np.where(q | ~ok, 0.0, z5).astype(np.float64); bien = (ok & ~q).astype(np.float64); falta = q.copy(); K = np.ones((3, 3))
    for _ in range(200):
        if not falta.any():
            break
        s = nd.convolve(zz, K, mode="constant"); w = nd.convolve(bien, K, mode="constant")
        pon = falta & (w > 0)
        if not pon.any():
            break
        zz[pon] = s[pon] / w[pon]; bien[pon] = 1.0; falta &= ~pon
    hecho = q & ~falta
    antes = z5[hecho].astype(np.float64); z5[hecho] = zz[hecho].astype(z5.dtype)
    log(f"   motas a la cota nominal del embalse ({zn:.2f} m) en lo que estaba en seco: {int(mala.sum())} manchas, {hecho.sum() * 25 / 1e4:.1f} ha, "
        f"rellenas con lo que las rodea (bajan {float(np.mean(antes - zz[hecho])):.1f} m de media y {float(np.max(antes - zz[hecho])):.1f} de máximo)")
    return hecho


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
