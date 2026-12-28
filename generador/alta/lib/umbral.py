"""Cota de cada celda a partir de muchas imágenes: la celda queda entre la orilla más alta que la deja seca y la más baja que la moja."""
import numpy as np

def umbral(agua, val, z, trozo=150000, peso_seca=1.0, tramo=False):
    """agua, val: [N escenas, M celdas] bool, escenas en cualquier orden; z: cota de la orilla de cada escena.
    Devuelve (cota [M], k [M] índice de corte en el orden de z, fallos [M], n válidas [M]).
    k=0: mojada siempre (por debajo de la orilla más baja); k=N: seca siempre."""
    o = np.argsort(z); z = np.asarray(z, float)[o]
    N, M = agua.shape
    zc = np.full(M, np.nan, np.float32); kk = np.zeros(M, np.int16); ff = np.zeros(M, np.int16); nn = np.zeros(M, np.int16)
    lo = np.zeros(M, np.float32); hi = np.zeros(M, np.float32)        # entre qué dos orillas queda la celda (la última que la deja seca y la primera que la moja)
    zz = np.concatenate([[z[0]], (z[1:] + z[:-1]) / 2, [z[-1]]])       # cota asignada a cada corte k (0..N)
    for a in range(0, M, trozo):
        A = agua[o, a:a + trozo]; V = val[o, a:a + trozo]
        w = (A & V).astype(np.int16); d = (~A & V).astype(np.int16)
        cw = np.concatenate([np.zeros((1, w.shape[1]), np.int16), np.cumsum(w, 0, dtype=np.int16)])      # mojadas por debajo del corte
        cd = np.cumsum(d[::-1], 0, dtype=np.int16)[::-1]
        cd = np.concatenate([cd, np.zeros((1, d.shape[1]), np.int16)])                                   # secas por encima del corte
        c = cw + cd if peso_seca == 1 else cw + peso_seca * cd      # peso_seca < 1: fía más de verla mojada que de verla seca (vegetación inundada)
        m = c.min(0)
        e = c == m
        k0 = e.argmax(0); k1 = N - e[::-1].argmax(0)                    # primer y último corte con el mínimo de fallos
        zc[a:a + trozo] = (zz[k0] + zz[k1]) / 2
        kk[a:a + trozo] = (k0 + k1) // 2; ff[a:a + trozo] = m; nn[a:a + trozo] = V.sum(0)
        lo[a:a + trozo] = z[np.maximum(k0 - 1, 0)]; hi[a:a + trozo] = z[np.minimum(k1, N - 1)]
    if tramo:
        return zc, kk, ff, nn, lo, hi
    return zc, kk, ff, nn


def nivel_escena(Zs_orden, orden, a, v):
    """Cota del agua de una escena: la que mejor separa mojado de seco sobre celdas de cota conocida.
    Zs_orden: cotas conocidas ordenadas; orden: índices (sobre el vector de celdas) en ese orden. Devuelve (cota, tasa de fallo)."""
    w = a[orden]; ok = v[orden]
    mo = (w & ok).astype(np.int32); se = (~w & ok).astype(np.int32)
    # corte en i: celdas < i deben estar mojadas, >= i secas
    c = np.concatenate([[0], np.cumsum(se)]) + np.concatenate([np.cumsum(mo[::-1])[::-1], [0]])
    i = int(c.argmin())
    z = Zs_orden[min(i, len(Zs_orden) - 1)] if i == 0 or i >= len(Zs_orden) else (Zs_orden[i - 1] + Zs_orden[i]) / 2
    return float(z), float(c[i]) / max(1, int(mo.sum()) + int(se.sum())), int(mo.sum())
