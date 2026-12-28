"""Agua del día del vuelo en el modelo láser del IGN: zonas planas (sin retorno) y lo que las rodea a su misma cota. No es fondo: es sin dato."""
import numpy as np
from scipy import ndimage as nd

def agua(z5, dentro5, banda=0.35, ha_min=1.0, log=print):
    """z5: modelo de 5 m; dentro5: zona del vaso (para no perderse en charcas de fuera). Devuelve (agua5 bool, niveles [(cota, ha)])."""
    pl = (nd.maximum_filter(z5, 3) - nd.minimum_filter(z5, 3)) < 0.03
    pl &= dentro5
    niv, cnt = np.unique(np.round(z5[pl], 1), return_counts=True)
    A = np.zeros(z5.shape, bool); N = []
    for L, c in zip(niv, cnt):
        if c * 25 / 1e4 < ha_min:
            continue
        b = (np.abs(z5 - L) <= banda) & dentro5
        lab, n = nd.label(b, structure=np.ones((3, 3)))
        ids = np.unique(lab[pl & (np.abs(z5 - L) < 0.06)]); ids = ids[ids > 0]
        if ids.size:
            m = np.isin(lab, ids); A |= m; N.append((float(L), float(c * 25 / 1e4)))
    # huecos pequeños dentro del agua (ruido del láser sobre el agua)
    lab, n = nd.label(~A)
    if n > 1:
        tam = np.bincount(lab.ravel()); peq = np.where(tam * 25 / 1e4 < 0.3)[0]; peq = peq[peq > 0]
        A |= np.isin(lab, peq)
    return A, N

def a_celda(z5, agua5, k):
    """Pasa a celdas de k x k: cota media del terreno (sin las subceldas de agua) y agua si un tercio o más de la celda lo es."""
    H, W = z5.shape[0] // k, z5.shape[1] // k
    zz = z5[:H * k, :W * k].reshape(H, k, W, k); aa = agua5[:H * k, :W * k].reshape(H, k, W, k)
    n = (~aa).sum((1, 3)); s = np.where(aa, 0, zz).sum((1, 3))
    z = np.where(n > 0, s / np.maximum(n, 1), zz.mean((1, 3))).astype(np.float32)
    return z, aa.mean((1, 3)) >= 1 / 3
