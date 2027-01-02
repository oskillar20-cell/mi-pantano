"""Relieve completo de un embalse nuevo: láser del IGN fuera del agua del día del vuelo, orillas de satélite por debajo
y, en lo que nunca se ha visto en seco, un valle estimado que cumple el volumen oficial y la cota oficial del cauce en la presa."""
import heapq
import numpy as np
from scipy import ndimage as nd

S8 = np.ones((3, 3), bool)


def gauss_nan(A, s, minimo=0.2):
    w = np.isfinite(A).astype(np.float32)
    g = nd.gaussian_filter(np.nan_to_num(A).astype(np.float32), s); q = nd.gaussian_filter(w, s)
    return np.where(q > minimo, g / np.maximum(q, 1e-6), np.nan)


def rellena(A, donde, vueltas=60):
    """Rellena los nan de A dentro de `donde` con la media de sus vecinos ya conocidos, de fuera adentro."""
    A = A.copy(); falta = donde & ~np.isfinite(A)
    k = np.array([[1, 2, 1], [2, 0, 2], [1, 2, 1]], np.float32)
    for _ in range(vueltas):
        if not falta.any():
            break
        w = np.isfinite(A).astype(np.float32)
        s = nd.convolve(np.nan_to_num(A).astype(np.float32), k, mode="nearest"); q = nd.convolve(w, k, mode="nearest")
        pon = falta & (q > 0)
        A[pon] = s[pon] / q[pon]; falta &= ~pon
    return A


def nivel_vuelo(z5, agua5, k, ppal=None, radio=5):
    """Cota del agua el día del vuelo en cada celda (hay embalses volados en varios días, con niveles distintos):
    la del agua más cercana.
    ppal: nivel de la lámina del embalse. El agua que el modelo trae plana por encima de ella (más de 1,5 m) son pozas del río en la cola:
    su cota solo vale para sus orillas (`radio` celdas). Más lejos manda la lámina del embalse más cercana; si no, todo el láser de la
    cola que queda por debajo de la poza se daría por no visto (en Iznájar, pozas a 422 m con el embalse a 382)."""
    H, W = z5.shape[0] // k, z5.shape[1] // k
    zz = np.where(agua5, z5, np.nan)[:H * k, :W * k].reshape(H, k, W, k)
    with np.errstate(all="ignore"):
        n = np.nanmedian(zz.transpose(0, 2, 1, 3).reshape(H, W, k * k), 2)
    hay = np.isfinite(n)
    d, (iy, ix) = nd.distance_transform_edt(~hay, return_indices=True)
    out = n[iy, ix].astype(np.float32)
    if ppal is not None:
        emb = hay & (n <= ppal + 1.5)
        if emb.any() and (hay & ~emb).any():
            _, (jy, jx) = nd.distance_transform_edt(~emb, return_indices=True)
            lejos = (d > radio) & (out > ppal + 1.5)
            out[lejos] = n[jy, jx][lejos]
    return out


def nivel_de(d0, cell):
    """Cota del agua del día del vuelo en cada celda del marco de dat/<id>/. La deja prepara.py (paso agua) en nivel.npy; si falta o es
    más vieja que el agua del vuelo, se rehace aquí (sin puentes)."""
    import os, agua_laser as AL
    f = d0 + "nivel.npy"
    if os.path.exists(f) and os.path.getmtime(f) >= os.path.getmtime(d0 + "agua_vuelo.npy"):
        return np.load(f)
    z5 = np.load(d0 + "c1_5.npy"); z5 = np.where(np.isfinite(z5), z5, 9999.).astype(np.float32); k = int(round(cell / 5))
    nv5, _ = AL.agua_nivel(z5, np.kron(np.load(d0 + "vaso_max.npy"), np.ones((k, k), bool)), log=lambda *x: None)
    n = nivel_vuelo(nv5, np.isfinite(nv5), k); np.save(f, n)
    return n


def eje_valle(R, T0, semilla, acum_min, cell):
    """Red de cauces dentro de la región R sobre el relieve provisional T0. Devuelve (padre, eje bool, acum)."""
    import rios
    padre, acum = rios.red(T0, semilla)
    return padre, R & (acum >= acum_min), acum


def valle(R, eje, padre, z_borde, z_presa, i_presa, cell, vol_hm3, log=print, anclas=()):
    """Fondo estimado de R (bool): el eje baja en línea recta desde z_borde, donde entra cada cauce, hasta z_presa en la presa;
    a los lados sube hasta z_borde en la orilla de R. La forma del corte (exponente) se ajusta para cumplir vol_hm3.
    padre: índice plano de la celda de aguas abajo (-1 si no hay); i_presa: índice plano de la celda del eje junto a la presa.
    anclas: [(y, x, cota)] sitios del cauce con cota conocida (un mapa anterior a la presa, el pie de otra presa): el eje pasa por
    esa cota en la celda del eje más cercana, y baja en línea recta de ancla en ancla en vez de hacerlo de la cola a la presa."""
    H, W = R.shape; n = H * W
    ej = np.where(eje.ravel())[0]
    if i_presa not in set(ej.tolist()):
        ej = np.append(ej, i_presa)
    es = np.zeros(n, bool); es[ej] = True
    # largo de cada paso y orden de aguas abajo a arriba
    pa = padre.ravel()
    def paso(i, j):
        return cell * (1.4142 if (i // W != j // W and i % W != j % W) else 1.0)
    hijos = {}
    for i in ej:
        j = pa[i]
        if j >= 0 and es[j] and i != i_presa:
            hijos.setdefault(int(j), []).append(int(i))
    # largo aguas arriba más largo desde cada celda del eje (hasta donde el eje entra en R)
    orden = []; pila = [int(i_presa)]
    while pila:
        i = pila.pop(); orden.append(i); pila.extend(hijos.get(i, []))
    Lup = {}
    for i in reversed(orden):
        Lup[i] = max([Lup[h] + paso(h, i) for h in hijos.get(i, [])], default=0.0)
    anc = {}
    if len(anclas):
        oa = np.array(orden); oy, ox = oa // W, oa % W
        for ya_, xa_, za_ in anclas:
            dd = np.hypot(oy - ya_, ox - xa_); j = int(np.argmin(dd))
            if dd[j] > 40 or not (z_presa < za_ < z_borde):
                log(f"   cota de cauce sin usar (a {dd[j] * cell:.0f} m del eje, cota {za_}):", (int(xa_), int(ya_))); continue
            anc[int(oa[j])] = float(za_); log(f"   cota de cauce conocida: {za_:.1f} m en la celda ({int(ox[j])}, {int(oy[j])}), a {dd[j] * cell:.0f} m del punto dado")
    # ancla más cercana aguas arriba de cada celda del eje (largo hasta ella y su cota)
    La, Za = {}, {}
    for i in reversed(orden):
        if i in anc:
            La[i], Za[i] = 0.0, anc[i]; continue
        c_ = [(La[h] + paso(h, i), Za[h]) for h in hijos.get(i, []) if h in La]
        if c_:
            La[i], Za[i] = min(c_)
    ze = {int(i_presa): float(z_presa)}
    for i in orden:
        for h in hijos.get(i, []):
            ds = paso(h, i)
            if h in anc:
                ze[h] = max(anc[h], ze[i])
            elif h in La and Za[h] > ze[i]:
                ze[h] = ze[i] + (Za[h] - ze[i]) * ds / (La[h] + ds)
            else:
                ze[h] = ze[i] + (z_borde - ze[i]) * ds / (Lup[h] + ds)
    usados = np.array(list(ze.keys())); zeje = np.full(n, np.nan, np.float32); zeje[usados] = [ze[i] for i in usados]
    E = np.zeros(n, bool); E[usados] = True; E = E.reshape(H, W); zeje = zeje.reshape(H, W)
    d_eje, (iy, ix) = nd.distance_transform_edt(~E, return_indices=True)
    za0 = zeje[iy, ix]
    # la cota del eje más cercano salta donde se pasa de un tramo del eje a otro (dentro de una curva cerrada, entre dos cauces):
    # se suaviza por el lado bajo, sin bajar nunca de la del eje propio, para que el eje siga siendo lo más hondo
    zm = nd.maximum_filter(np.where(R, za0, -1e9), size=9)
    zs = gauss_nan(np.where(R, zm, np.nan), 3.0)
    za = np.where(E, za0, np.maximum(np.where(np.isfinite(zs), zs, za0), za0))
    za = np.minimum(za, z_borde).astype(np.float32)
    d_or = nd.distance_transform_edt(R)
    f = np.where(R, d_eje / np.maximum(d_eje + d_or, 1e-6), 1.0)
    def monta(p):
        return np.where(R, za + (z_borde - za) * f ** p, np.nan)
    def vol(p):
        return float(np.nansum(z_borde - monta(p)) * cell * cell / 1e6)
    lo, hi = 0.15, 8.0
    v_lo, v_hi = vol(lo), vol(hi)          # el volumen crece con p (corte más lleno)
    if vol_hm3 <= v_lo:
        p = lo
    elif vol_hm3 >= v_hi:
        p = hi
    else:
        for _ in range(40):
            p = (lo + hi) / 2
            if vol(p) < vol_hm3:
                lo = p
            else:
                hi = p
    Z = monta(p)
    log(f"valle estimado: {int(R.sum()) * cell * cell / 1e4:.0f} ha, eje de {max(Lup.values()) / 1000:.1f} km, exponente {p:.2f}, volumen {vol(p):.1f} hm3 (oficial {vol_hm3:.1f}), "
        f"hondura máxima {z_borde - np.nanmin(Z):.1f} m")
    return Z.astype(np.float32), E, dict(p=float(p), vol=vol(p), largo=float(max(Lup.values())))


def cuenco_suelto(R, z_borde, cell, pend=0.05, tope=3.0):
    """Charcos sueltos que nunca se han visto secos: cuenco poco hondo desde su orilla."""
    d = nd.distance_transform_edt(R) * cell
    return np.where(R, z_borde - np.minimum(pend * d, tope), np.nan).astype(np.float32)


def vaso(T, semilla_yx, tope, muro=None):
    """Celdas unidas al embalse con cota <= tope (sin pasar del muro de la presa)."""
    m = T <= tope
    if muro is not None:
        m &= ~muro
    lab, _ = nd.label(m, S8)
    return lab == lab[semilla_yx]


def agua_de(d0, cell):
    """Agua del día del vuelo y su cota en cada celda del marco de dat/<id>/. Añade el láser falso que deja fondo.py (laser_falso.npy):
    celdas que el relieve da como terreno y las imágenes ven mojadas con el embalse claramente por debajo. Su fondo no puede pasar de
    la cota que traían ni de la del agua del vuelo más cercana."""
    import os
    av = np.load(d0 + "agua_vuelo.npy"); nivel = nivel_de(d0, cell)
    f = d0 + "laser_falso.npy"
    if os.path.exists(f) and os.path.getmtime(f) >= os.path.getmtime(d0 + "agua_vuelo.npy"):
        fa = np.load(f) & ~av
        if fa.any():
            nivel = np.where(fa, np.minimum(nivel, np.load(d0 + f"z{cell}.npy")), nivel).astype(np.float32); av = av | fa
    return av, nivel


def z_lleno(d0, cfg):
    """Cota (del IGN) del 100 % del boletín. Con curva oficial de cota y volumen, la que da esa curva para la capacidad (la dejó fondo.py en
    fondo_info.json); si no, la que se haya puesto a mano (zfull_ign) o el nivel máximo normal oficial menos `off`."""
    import os, json
    if (cfg.get("curva_oficial") or cfg.get("lleno_de_fondo")) and os.path.exists(d0 + "fondo_info.json"):
        # "lleno_de_fondo": sin curva oficial completa, pero el desfase de cotas (`off`) se sabe por otro lado (coronación, tabla del plan) y no
        # es el nivel máximo normal menos el lleno de las imágenes: en Guadalcacín la capacidad del boletín (800 hm3) se alcanza 0,8 m por
        # debajo del labio del aliviadero (cota 102, donde la tabla del plan hidrológico da 826,6 hm3)
        return float(json.load(open(d0 + "fondo_info.json"))["z_full"])
    return float(cfg.get("zfull_ign", cfg["nmn_oficial"] - float(cfg.get("off", 0.0))))
