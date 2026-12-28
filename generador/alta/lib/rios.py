"""Cauces: la línea más honda de cada valle, por inundación ordenada del relieve (priority-flood) y suma de lo que desagua por cada celda."""
import heapq, numpy as np
from numba import njit


@njit(cache=True)
def _inunda(T, semilla):
    """Devuelve (padre, orden): cada celda apunta a la vecina por la que le llegó el agua subiendo desde las semillas."""
    H, W = T.shape
    padre = np.full(H * W, -1, np.int64)
    hecho = np.zeros(H * W, np.bool_)
    orden = np.empty(H * W, np.int64); no = 0
    # montículo binario manual de (cota, contador, índice)
    cap = H * W + 16
    hz = np.empty(cap, np.float64); hc = np.empty(cap, np.int64); hi = np.empty(cap, np.int64); n = 0; cont = 0
    for i in range(H * W):
        if semilla.flat[i]:
            hz[n] = T.flat[i]; hc[n] = cont; hi[n] = i; cont += 1
            j = n; n += 1
            while j > 0:
                p = (j - 1) // 2
                if hz[p] > hz[j] or (hz[p] == hz[j] and hc[p] > hc[j]):
                    hz[p], hz[j] = hz[j], hz[p]; hc[p], hc[j] = hc[j], hc[p]; hi[p], hi[j] = hi[j], hi[p]; j = p
                else:
                    break
            hecho[i] = True
    dx = np.array([-1, 0, 1, -1, 1, -1, 0, 1]); dy = np.array([-1, -1, -1, 0, 0, 1, 1, 1])
    while n > 0:
        z = hz[0]; i = hi[0]
        n -= 1
        hz[0] = hz[n]; hc[0] = hc[n]; hi[0] = hi[n]
        j = 0
        while True:
            l = 2 * j + 1; r = l + 1; m = j
            if l < n and (hz[l] < hz[m] or (hz[l] == hz[m] and hc[l] < hc[m])): m = l
            if r < n and (hz[r] < hz[m] or (hz[r] == hz[m] and hc[r] < hc[m])): m = r
            if m == j: break
            hz[m], hz[j] = hz[j], hz[m]; hc[m], hc[j] = hc[j], hc[m]; hi[m], hi[j] = hi[j], hi[m]; j = m
        orden[no] = i; no += 1
        y = i // W; x = i - y * W
        for k in range(8):
            yy = y + dy[k]; xx = x + dx[k]
            if yy < 0 or xx < 0 or yy >= H or xx >= W: continue
            q = yy * W + xx
            if hecho[q]: continue
            hecho[q] = True; padre[q] = i
            zq = T.flat[q]
            if zq < z: zq = z                      # hondonada: se llena hasta el desagüe
            hz[n] = zq; hc[n] = cont; hi[n] = q; cont += 1
            j = n; n += 1
            while j > 0:
                p = (j - 1) // 2
                if hz[p] > hz[j] or (hz[p] == hz[j] and hc[p] > hc[j]):
                    hz[p], hz[j] = hz[j], hz[p]; hc[p], hc[j] = hc[j], hc[p]; hi[p], hi[j] = hi[j], hi[p]; j = p
                else:
                    break
    return padre, orden[:no]


@njit(cache=True)
def _acumula(padre, orden, peso):
    a = peso.copy()
    for k in range(len(orden) - 1, -1, -1):
        i = orden[k]; p = padre[i]
        if p >= 0:
            a[p] += a[i]
    return a


def red(T, semilla, peso=None, con_orden=False):
    """Relieve T y celdas de salida. Devuelve (padre [H*W], acumulado en celdas [H, W]) y, si se pide, el orden de inundación."""
    T = np.ascontiguousarray(T, np.float64)
    padre, orden = _inunda(T, np.ascontiguousarray(semilla))
    a = _acumula(padre, orden, np.ones(T.size) if peso is None else np.ascontiguousarray(peso, np.float64).ravel())
    return (padre, a.reshape(T.shape), orden) if con_orden else (padre, a.reshape(T.shape))


@njit(cache=True)
def desague(T, padre, orden):
    """Cota de desagüe de cada celda: la del paso más alto que tiene que salvar el agua para llegar desde ella a las semillas.
    Donde es mayor que la cota de la celda, la celda está en una hondonada cerrada. T [H, W]; padre y orden, de red(). Devuelve [H, W]."""
    d = T.ravel().copy()
    for k in range(len(orden)):
        i = orden[k]; p = padre[i]
        if p >= 0 and d[p] > d[i]:
            d[i] = d[p]
    return d.reshape(T.shape)


@njit(cache=True)
def aguas_arriba(padre, orden, semillas):
    """Celdas cuyo camino aguas abajo pasa por alguna de las semillas (índices planos). Devuelve bool [n]."""
    m = np.zeros(len(padre), np.bool_)
    for s in semillas:
        m[s] = True
    for k in range(len(orden)):
        i = orden[k]; p = padre[i]
        if p >= 0 and m[p]:
            m[i] = True
    return m


@njit(cache=True)
def _raiz(par, i):
    r = i
    while par[r] != r:
        r = par[r]
    while par[i] != r:
        j = par[i]; par[i] = r; i = j
    return r


@njit(cache=True)
def altos(T, dom, orden):
    """Altos del fondo: se baja el agua desde arriba y se apunta cada isla cuando se une a tierra o a otra isla más alta.
    T [H, W]; dom: celdas del vaso; orden: índices planos de las celdas del vaso de más alta a más baja.
    Devuelve (cima [índice], cota de la cima, cota del collado, celdas de la isla al unirse, celda del collado [índice])."""
    H, W = T.shape; n = H * W
    par = np.arange(n + 1); cima = np.full(n + 1, -1, np.int64); area = np.zeros(n + 1, np.int64); tierra = np.zeros(n + 1, np.bool_)
    tierra[n] = True; act = np.zeros(n, np.bool_)
    oc = np.empty(len(orden), np.int64); oz = np.empty(len(orden), np.float64); os_ = np.empty(len(orden), np.float64); oa = np.empty(len(orden), np.int64); no = 0
    oi = np.empty(len(orden), np.int64)
    Tf = T.ravel(); df = dom.ravel()
    for k in range(len(orden)):
        i = orden[k]; act[i] = True; cima[i] = i; area[i] = 1
        y = i // W; x = i - y * W; zi = Tf[i]
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                if dx == 0 and dy == 0: continue
                yy = y + dy; xx = x + dx
                if yy < 0 or xx < 0 or yy >= H or xx >= W:
                    rj = n
                else:
                    j = yy * W + xx
                    if not df[j]: rj = n
                    elif act[j]: rj = _raiz(par, j)
                    else: continue
                ri = _raiz(par, i)
                if ri == rj: continue
                if tierra[ri] and tierra[rj]:
                    par[ri] = rj; continue
                # muere la que no es tierra o, entre dos islas, la de cima más baja
                if tierra[rj]: m, v = ri, rj
                elif tierra[ri]: m, v = rj, ri
                elif Tf[cima[ri]] < Tf[cima[rj]]: m, v = ri, rj
                else: m, v = rj, ri
                oc[no] = cima[m]; oz[no] = Tf[cima[m]]; os_[no] = zi; oa[no] = area[m]; oi[no] = i; no += 1
                par[m] = v; area[v] += area[m]
    return oc[:no], oz[:no], os_[:no], oa[:no], oi[:no]


def lineas(padre, acum, dentro, umbral, clases):
    """Polilíneas de los cauces dentro de `dentro` con acumulado >= umbral (celdas). clases: umbrales crecientes para c=1,2,3.
    Cada tramo va de una confluencia (o cabecera) a la siguiente, aguas abajo. Devuelve [dict(c, pts[[x,y]], a)]."""
    H, W = acum.shape
    es = (acum >= umbral) & dentro
    idx = np.flatnonzero(es.ravel())
    hijos = np.zeros(H * W, np.int32)
    p = padre[idx]; ok = p >= 0
    pe = p[ok]; pe = pe[es.ravel()[pe]]
    np.add.at(hijos, pe, 1)
    cabezas = idx[hijos[idx] != 1]                 # cabeceras (0 hijos en la red) y confluencias (2 o más)
    cabezas = np.concatenate([cabezas, []]).astype(np.int64)
    sal = []
    esr = es.ravel(); ar = acum.ravel()
    for c0 in idx[(hijos[idx] == 0)]:               # empezar en cada cabecera y bajar hasta la confluencia
        pass
    inicio = set(idx[hijos[idx] == 0].tolist()) | set(idx[hijos[idx] >= 2].tolist())
    for i0 in inicio:
        pts = [i0]; i = padre[i0]
        while i >= 0 and esr[i]:
            pts.append(i)
            if hijos[i] >= 2: break
            i = padre[i]
        if len(pts) < 2: continue
        a = float(ar[pts[len(pts) // 2]])
        c = int(sum(a >= u for u in clases))
        sal.append(dict(c=c, a=a, pts=[[float(q % W) + .5, float(q // W) + .5] for q in pts]))
    return sal


def simplifica(P, tol=0.6):
    """Douglas-Peucker."""
    P = np.asarray(P, float)
    if len(P) < 3: return P.tolist()
    keep = np.zeros(len(P), bool); keep[0] = keep[-1] = True; pila = [(0, len(P) - 1)]
    while pila:
        a, b = pila.pop()
        if b - a < 2: continue
        d = P[b] - P[a]; L = np.hypot(*d)
        q = P[a + 1:b] - P[a]
        dist = np.abs(q[:, 0] * d[1] - q[:, 1] * d[0]) / L if L > 0 else np.hypot(q[:, 0], q[:, 1])
        i = int(dist.argmax())
        if dist[i] > tol:
            keep[a + 1 + i] = True; pila += [(a, a + 1 + i), (a + 1 + i, b)]
    return P[keep].tolist()
