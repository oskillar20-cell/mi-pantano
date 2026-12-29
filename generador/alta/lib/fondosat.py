"""Fondo por satélite: de muchas orillas con su volumen oficial a la cota de cada celda.
Todo se hace primero en volumen (el hm3 a partir del cual se moja cada celda) y al final se pasa a cota."""
import numpy as np
from scipy import ndimage as nd
import umbral as U


def isotonica(y, w=None):
    """Regresión monótona creciente (algoritmo de fusión de bloques)."""
    y = np.asarray(y, float); n = len(y); w = np.ones(n) if w is None else np.asarray(w, float)
    v = list(y); ww = list(w); tam = [1] * n; i = 0
    v2, w2, t2 = [], [], []
    for a, b in zip(v, ww):
        v2.append(a); w2.append(b); t2.append(1)
        while len(v2) > 1 and v2[-2] > v2[-1]:
            s = w2[-2] + w2[-1]; m = (v2[-2] * w2[-2] + v2[-1] * w2[-1]) / s
            t = t2[-2] + t2[-1]; v2[-2:] = [m]; w2[-2:] = [s]; t2[-2:] = [t]
    return np.repeat(v2, t2)


def reparte(v):
    """v creciente con empates (bloques de la regresión monótona): reparte cada bloque en valores distintos, centrados en el suyo
    y sin pasar de la mitad del hueco hasta los bloques vecinos. Así las celdas que caen dentro de un bloque no quedan todas en un escalón."""
    v = np.asarray(v, float).copy(); u, ini, cnt = np.unique(v, return_index=True, return_counts=True)
    for j in range(len(u)):
        n = cnt[j]
        if n < 2:
            continue
        g0 = u[j] - u[j - 1] if j > 0 else np.inf; g1 = u[j + 1] - u[j] if j < len(u) - 1 else np.inf
        g = min(g0, g1)
        if not np.isfinite(g):
            continue
        h = 0.5 * g * (n - 1) / n
        v[ini[j]:ini[j] + n] = u[j] + h * np.linspace(-1, 1, n)
    return v


def volumen_celda(A, V, vol, vueltas=2, tope_fallo=None, log=print, peso_seca=0.5):
    """A, V: [N, M] agua y válido; vol: hm3 oficial de cada escena.
    Devuelve dict con vc (hm3 de mojado de cada celda; nan si siempre seca o siempre mojada), k, usadas (índices), vs (volumen final de cada usada)."""
    N, M = A.shape
    usar = np.arange(N); vs = np.asarray(vol, float).copy()
    for it in range(vueltas + 1):
        vc, k, ff, nn, lo, hi = U.umbral(A[usar], V[usar], vs[usar], peso_seca=peso_seca, tramo=True)
        if it == vueltas:
            break
        med = np.where((k > 0) & (k < len(usar)) & (nn > 0.5 * len(usar)))[0]
        if med.size > 400000:
            med = med[:: med.size // 400000 + 1]
        o = med[np.argsort(vc[med])]; vo = vc[o]
        vh = np.zeros(len(usar)); fr = np.zeros(len(usar))
        for j, s in enumerate(usar):
            vh[j], fr[j], _ = U.nivel_escena(vo, o, A[s], V[s])
        lim = tope_fallo if tope_fallo else max(np.percentile(fr, 85), 2.5 * np.median(fr))
        ok = fr <= lim
        # el orden lo ponen las imágenes; el valor, el boletín (alisado para que crezca con ese orden)
        r = np.argsort(np.argsort(vh[ok]))
        orden = np.argsort(vh[ok])
        iso = reparte(isotonica(vs[usar][ok][orden]))
        nuevo = np.empty(ok.sum()); nuevo[orden] = iso
        log(f"vuelta {it}: {len(usar)} escenas, fallo mediano {np.median(fr):.4f}, quito {int((~ok).sum())}; boletín frente a imagen: desvío típico {np.std(vs[usar][ok] - vh[ok]):.1f} hm3")
        usar = usar[ok]; vs[usar] = nuevo
    return dict(vc=vc, k=k, ff=ff, nn=nn, usadas=usar, vs=vs[usar], lo=lo, hi=hi)


def curva_cota(vc, k, n_usadas, zl, cell, v_tabla, siempre_mojadas, z_min_laser=None, log=print):
    """Pasa volumen a cota. vc: hm3 de mojado por celda; zl: cota láser de cada celda (nan donde no hay).
    1) donde hay láser: mediana de la cota láser de las celdas que se mojan a cada volumen -> z(V) medida;
    2) por debajo: se baja integrando dz = dV / superficie (la superficie sale de contar celdas).
    Devuelve (v_tabla, z_tabla, info)."""
    def_ = np.isfinite(vc) & (k > 0) & (k < n_usadas)
    con = def_ & np.isfinite(zl)
    # superficie de agua a cada volumen: celdas con vc <= V, más las siempre mojadas
    vord = np.sort(vc[def_])
    area = lambda v: (np.searchsorted(vord, v, side="right") + siempre_mojadas) * cell * cell / 1e6      # km2
    zt = np.full(len(v_tabla), np.nan)
    info = {}
    if con.sum() > 2000:
        o = np.argsort(vc[con]); vv = vc[con][o]; zz = zl[con][o]
        # medianas por tramos de volumen con al menos 1500 celdas
        cortes = np.unique(vv[:: max(1500, len(vv) // 300)])
        ib = np.searchsorted(vv, cortes)
        vm, zm = [], []
        for a, b in zip(ib[:-1], ib[1:]):
            if b - a >= 300:
                vm.append(np.median(vv[a:b])); zm.append(np.median(zz[a:b]))
        vm = np.array(vm); zm = isotonica(zm)
        info["medida"] = (vm, zm)
        dentro = (v_tabla >= vm[0]) & (v_tabla <= vm[-1])
        zt[dentro] = np.interp(v_tabla[dentro], vm, zm)
        v_anc, z_anc = vm[0], zm[0]
        # por encima de lo medido: integrar hacia arriba
        for i in np.where(v_tabla > vm[-1])[0]:
            v0 = v_tabla[i - 1]; z0 = zt[i - 1] if np.isfinite(zt[i - 1]) else zm[-1]
            if not np.isfinite(zt[i - 1]): v0 = vm[-1]
            zt[i] = z0 + (v_tabla[i] - v0) / max(area((v_tabla[i] + v0) / 2), 1e-6)
    else:
        raise RuntimeError("sin láser para anclar la cota")
    # hacia abajo desde el ancla
    abajo = np.where(v_tabla < v_anc)[0][::-1]
    v1, z1 = v_anc, z_anc
    for i in abajo:
        zt[i] = z1 - (v1 - v_tabla[i]) / max(area((v1 + v_tabla[i]) / 2), 1e-6)
        v1, z1 = v_tabla[i], zt[i]
    info.update(v_anc=float(v_anc), z_anc=float(z_anc), area=area)
    return zt, info


def curva_cota2(r, A, V, zl, cell, v_tabla, margen=0.75, log=print):
    """Como curva_cota, pero la cota de cada volumen se mide escena a escena sobre el láser (sin sesgo de truncado)
    y la bajada por debajo del láser se calibra con la pendiente medida justo encima.
    r: salida de volumen_celda; A, V: máscaras [N, M]; zl: cota láser por celda (nan sin láser)."""
    vc, k, us, vs = r["vc"], r["k"], r["usadas"], r["vs"]; nu = len(us)
    con = np.where(np.isfinite(zl))[0]; o = con[np.argsort(zl[con])]; zo = zl[o]
    z_lo, z_hi = np.percentile(zo, 0.2), np.percentile(zo, 99.8)
    P = []
    for j, s in enumerate(us):
        z, fr, nm = U.nivel_escena(zo, o, A[s], V[s])
        P.append((vs[j], z, fr))
    P = np.array(P); fr_med = np.median(P[:, 2])
    b = (P[:, 1] >= z_lo + margen) & (P[:, 1] <= z_hi - 0.3)
    if b.sum() > 12:
        b &= P[:, 2] <= np.percentile(P[b, 2], 85)
    Q = P[b]; Q = Q[np.argsort(Q[:, 0])]
    if len(Q) < 6:
        raise RuntimeError(f"solo {len(Q)} escenas con la orilla sobre el láser")
    zi = isotonica(Q[:, 1])
    # un punto por cada volumen distinto
    vu, ix = np.unique(Q[:, 0], return_index=True); zu = np.array([zi[Q[:, 0] == x].mean() for x in vu])
    def_ = np.isfinite(vc) & (k > 0) & (k < nu)
    vord = np.sort(vc[def_]); mojadas = int((k == 0).sum())
    area = lambda v: (np.searchsorted(vord, v, side="right") + mojadas) * cell * cell / 1e6      # km2
    # ancla: el tramo más bajo medido
    na = max(3, len(vu) // 12)
    v_anc, z_anc = float(np.median(vu[:na])), float(np.median(zu[:na]))
    # calibración de la pendiente: integrar con la superficie del satélite desde el ancla hasta cada volumen medido
    def integra(v0, z0, v1, c=1.0, pasos=None):
        vv = np.linspace(v0, v1, pasos or max(2, int(abs(v1 - v0) / 2) + 2)); z = z0
        for a_, b_ in zip(vv[:-1], vv[1:]):
            z += (b_ - a_) / (max(area((a_ + b_) / 2), 1e-6) * c)
        return z
    zi_int = np.array([integra(v_anc, z_anc, x) for x in vu])
    arr = vu > v_anc
    # pendiente medida frente a integrada, con todo el tramo medido y con su mitad baja
    def factor(sel):
        x = zu[sel] - z_anc; y = zi_int[sel] - z_anc
        return float((x * y).sum() / max((x * x).sum(), 1e-9))
    c_todo = factor(arr); mit = arr & (vu <= np.median(vu[arr])); c_bajo = factor(mit) if mit.sum() >= 4 else c_todo
    c = 1.0      # la pendiente medida en un tramo corto no es de fiar para corregir: se deja en 1 y c_todo queda como comprobación
    log(f"z(V) medida con {len(Q)} escenas entre {zu[0]:.1f} y {zu[-1]:.1f} m; ancla {v_anc:.0f} hm3 = {z_anc:.2f} m; factor de pendiente {c_bajo:.3f} (todo el tramo {c_todo:.3f}); residuo de las escenas {np.std(Q[:,1]-zi):.2f} m")
    zt = np.full(len(v_tabla), np.nan)
    d = (v_tabla >= vu[0]) & (v_tabla <= vu[-1]); zt[d] = np.interp(v_tabla[d], vu, zu)
    for i in np.where(v_tabla > vu[-1])[0]:
        zt[i] = integra(vu[-1], zu[-1], v_tabla[i], c_todo)
    ab = np.where(v_tabla < vu[0])[0][::-1]; v1, z1 = vu[0], zu[0]
    for i in ab:
        z1 = integra(v1, z1, v_tabla[i], c); v1 = v_tabla[i]; zt[i] = z1
    return zt, dict(v_anc=v_anc, z_anc=z_anc, c=c, c_bajo=c_bajo, c_todo=c_todo, pares=Q, vu=vu, zu=zu, area=area, n=len(Q), res=float(np.std(Q[:, 1] - zi)))


def pares_zV(us, vs, A, V, zl, margen=1.5, cerca=150):
    """Cota del agua de cada escena medida sobre el láser. Devuelve las que caen dentro del tramo con láser, filas [V, z, tasa de fallo].
    cerca: celdas de láser que tiene que haber a menos de 1 m de la cota medida (si hay pocas, la cota no está bien medida)."""
    con = np.where(np.isfinite(zl))[0]; o = con[np.argsort(zl[con])]; zo = zl[o]
    if len(zo) < 100:
        return np.zeros((0, 3))
    z_lo, z_hi = np.percentile(zo, 0.2), np.percentile(zo, 99.8)
    P = np.array([(vs[j],) + U.nivel_escena(zo, o, A[s], V[s])[:2] for j, s in enumerate(us)])
    b = (P[:, 1] >= z_lo + margen) & (P[:, 1] <= z_hi - 0.3)
    b &= (np.searchsorted(zo, P[:, 1] + 1) - np.searchsorted(zo, P[:, 1] - 1)) >= cerca
    if b.sum() > 12:
        b &= P[:, 2] <= np.percentile(P[b, 2], 85)
    return P[b]


def mide_zV(us, vs, A, V, zl, margen=1.5, log=print):
    """Cota del agua de cada escena medida sobre el láser, y curva creciente z(V) con las que caen dentro del tramo con láser.
    Devuelve (vu, zu, pares[V, z, fallo])."""
    con = np.where(np.isfinite(zl))[0]; o = con[np.argsort(zl[con])]; zo = zl[o]
    z_lo, z_hi = np.percentile(zo, 0.2), np.percentile(zo, 99.8)
    P = np.array([(vs[j],) + U.nivel_escena(zo, o, A[s], V[s])[:2] for j, s in enumerate(us)])
    b = (P[:, 1] >= z_lo + margen) & (P[:, 1] <= z_hi - 0.3)
    if b.sum() > 12:
        b &= P[:, 2] <= np.percentile(P[b, 2], 85)
    Q = P[b]; Q = Q[np.argsort(Q[:, 0])]
    if len(Q) < 6:
        raise RuntimeError(f"solo {len(Q)} escenas con la orilla sobre el láser")
    zi = isotonica(Q[:, 1])
    vu = np.unique(Q[:, 0]); zu = np.array([zi[Q[:, 0] == x].mean() for x in vu])
    log(f"z(V) medida con {len(Q)} escenas entre {zu[0]:.2f} m ({vu[0]:.0f} hm3) y {zu[-1]:.2f} m ({vu[-1]:.0f} hm3); desvío de las escenas respecto a la curva {np.std(Q[:, 1] - zi):.2f} m")
    return vu, zu, P


def tabla_z(vu, zu, vc, mojadas, cell, v_tabla, log=print, area_baja=None):
    """z de cada volumen de v_tabla: lo medido entre vu[0] y vu[-1]; fuera, sumando o restando dz = dV / superficie,
    donde la superficie a cada volumen sale de contar las celdas que ya están mojadas (vc <= V) más las siempre mojadas.
    area_baja(v) -> km2: si se da, por debajo de vu[0] se usa esa superficie (la medida en las imágenes) en vez de contar celdas."""
    vord = np.sort(vc[np.isfinite(vc)])
    area = lambda v: (np.searchsorted(vord, v, side="right") + mojadas) * cell * cell / 1e6      # km2
    def integra(v0, z0, v1, ar=None):
        ar = ar or area
        vv = np.linspace(v0, v1, max(2, int(abs(v1 - v0) / 2) + 2)); z = z0
        for a_, b_ in zip(vv[:-1], vv[1:]):
            z += (b_ - a_) / max(float(ar((a_ + b_) / 2)), 1e-6)
        return z
    zt = np.full(len(v_tabla), np.nan)
    d = (v_tabla >= vu[0]) & (v_tabla <= vu[-1]); zt[d] = np.interp(v_tabla[d], vu, zu)
    v1, z1 = vu[-1], zu[-1]
    for i in np.where(v_tabla > vu[-1])[0]:
        z1 = integra(v1, z1, v_tabla[i]); v1 = v_tabla[i]; zt[i] = z1
    v1, z1 = vu[0], zu[0]
    for i in np.where(v_tabla < vu[0])[0][::-1]:
        z1 = integra(v1, z1, v_tabla[i], area_baja); v1 = v_tabla[i]; zt[i] = z1
    # comprobación: lo que da la suma de superficies dentro del tramo medido
    zi = [zu[0]]
    for a_, b_ in zip(vu[:-1], vu[1:]):
        zi.append(integra(a_, zi[-1], b_))
    zi = np.array(zi)
    c = float(((zu - zu[0]) * (zi - zu[0])).sum() / max(((zu - zu[0]) ** 2).sum(), 1e-9))
    log(f"comprobación en el tramo medido: sumando superficies sale una subida {c:.3f} veces la medida (1 = casan); mayor diferencia {np.abs(zi - zu).max():.2f} m")
    return zt, area, c


def cuenco(reg, z_borde, vol_hm3, cell, hondo_max):
    """Fondo estimado de la parte nunca vista en seco: baja desde su orilla en proporción a la distancia, con tope de hondura,
    de modo que el volumen por debajo de z_borde sea vol_hm3. Devuelve la cota estimada (nan fuera de reg)."""
    d = nd.distance_transform_edt(reg) * cell
    def vol(s):
        return float(np.minimum(s * d[reg], hondo_max).sum() * cell * cell / 1e6)
    lo, hi = 1e-5, 2.0
    if vol(hi) < vol_hm3:
        s = hi
    else:
        for _ in range(50):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if vol(m) < vol_hm3 else (lo, m)
        s = (lo + hi) / 2
    z = np.full(reg.shape, np.nan, np.float32)
    z[reg] = z_borde - np.minimum(s * d[reg], hondo_max)
    return z, s, vol(s)
