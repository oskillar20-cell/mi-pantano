"""Relieve del IGN para un marco: las dos coberturas LiDAR (MDT05 de la primera y MDT02 de la segunda), con decimales."""
import os, numpy as np
from concurrent.futures import ThreadPoolExecutor
from wcs import asc

def baja(cid, e0, n0, e1, n1, res=5, lado=8000, hilos=4):
    """Mosaico de la cobertura cid entre (e0,n0) y (e1,n1) a res metros. Devuelve la matriz con el norte arriba."""
    W, H = int(round((e1 - e0) / res)), int(round((n1 - n0) / res))
    M = np.full((H, W), np.nan, np.float32)
    ext = "" if res == 5 else f"&RESOLUTION=x({res})&RESOLUTION=y({res})"
    trozos = [(x, y, min(x + lado, e1), min(y + lado, n1)) for y in range(n0, n1, lado) for x in range(e0, e1, lado)]
    def uno(t):
        x0, y0, x1, y1 = t
        a, h = asc(cid, x0, y0, x1, y1, ext)
        return t, a, h
    with ThreadPoolExecutor(hilos) as ex:
        for (x0, y0, x1, y1), a, h in ex.map(uno, trozos):
            c0, r1 = int(round((h["xllcorner"] - e0) / res)), H - int(round((h["yllcorner"] - n0) / res))
            r0 = r1 - a.shape[0]
            a = np.where(a < -900, np.nan, a)
            M[max(r0, 0):r1, c0:c0 + a.shape[1]] = a[max(0, -r0):, :W - c0]
    return M

def marco(ide, e0, n1, W, H, cell=10, dirc="dat"):
    """Las dos coberturas a 5 m para el marco (caché en disco)."""
    sal = {}
    for k, cid in (("c1", "Elevacion25830_5"), ("c2", "Elevacion25830_2")):
        f = os.path.join(dirc, f"{ide}_{k}.npy")
        if not os.path.exists(f):
            np.save(f, baja(cid, e0, n1 - H * cell, e0 + W * cell, n1))
        sal[k] = np.load(f, mmap_mode="r")
    return sal
