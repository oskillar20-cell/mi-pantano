#!/usr/bin/env python3
"""Saca los coeficientes de brazos.py y mide su fallo contra el láser.

En los embalses que el láser pilló bajos se finge un nivel de agua más alto: el fondo de los brazos que quedarían
estrechos se predice desde la orilla y se compara con lo que el láser vio en seco. El fallo de cada embalse se mide
con coeficientes sacados de los demás.

Uso: python3 calibrar.py <raíz del repo> [<raíz del otro repo> ...]
"""
import glob, os, sys
from multiprocessing import Pool
import numpy as np
from scipy import ndimage as nd
from scipy.optimize import minimize
from brazos import S8, lee, rasgos

MARGEN = 4      # m de franja en seco que hacen falta para fingir niveles


def muestra(a):
    raiz, ide = a
    try:
        _, d, v, b, Z, alt = lee(raiz, ide)
    except (OSError, KeyError):
        return ide, None
    laser, agua = (b == 0) & np.isfinite(Z), (np.isfinite(Z) & (b > 0)) | (v == 0)
    orilla = laser & nd.binary_dilation(agua, S8)
    if v.size > 3e6 or not orilla.any():
        return ide, None
    n0, T = np.percentile(Z[orilla], 25), np.where(laser, Z, alt)
    if d["zFull"] - n0 < MARGEN:
        return ide, None
    F = []
    for n in np.linspace(n0 + 3, d["zFull"], 4):
        A = agua | (laser & (Z < n))
        l, _ = nd.label(A, S8)
        t = np.bincount(l.ravel())
        t[0] = 0
        A = t[l] > 200
        D, estrecha, pend = rasgos(T, A, n, d["cell"])
        m = estrecha & laser & ~nd.binary_dilation(agua, S8, iterations=3) & np.isfinite(pend)
        F.append(np.stack([n - Z[m], D[m], pend[m]], 1))
    F = np.concatenate(F)
    return ide, F if len(F) > 300 else None


def modelo(t, F):
    return np.minimum(t[0] * F[:, 1] ** t[1] * (F[:, 2] + t[2]) ** t[3], t[4])


def ajusta(L):
    f = lambda t: np.mean([np.abs(modelo(t, F) - F[:, 0]).mean() for F in L])
    return minimize(f, [.2, 1.3, .04, 1, 8], method="Nelder-Mead", options={"maxiter": 600},
                    bounds=[(.01, 20), (.3, 1.6), (0, .3), (.2, 1.5), (4, 25)]).x


if __name__ == "__main__":
    ids = [(r, os.path.basename(os.path.dirname(p))) for r in sys.argv[1:] for p in sorted(glob.glob(r + "/e/*/fondo.png"))]
    with Pool() as po:
        R = {i: F for i, F in po.map(muestra, ids, chunksize=1) if F is not None}
        T = po.map(ajusta, [[F for j, F in R.items() if j != i] for i in R])
    fallo = []
    for (i, F), t in zip(R.items(), T):
        e = modelo(t, F) - F[:, 0]
        fallo.append(np.abs(e).mean())
        print(f"{i:20s} {len(F):6d} celdas  hondura {F[:, 0].mean():5.2f} m  fallo {fallo[-1]:.2f}  sesgo {e.mean():+.2f}")
    print(len(R), "embalses, fallo medio", round(float(np.mean(fallo)), 2), "m; coeficientes", ajusta(list(R.values())).round(4))
