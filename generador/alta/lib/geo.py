"""Coordenadas: de longitud y latitud (o UTM 30N ETRS89) a celdas del marco, y geometrías de Overture."""
import numpy as np
from pyproj import Transformer
from shapely import wkb

_T = Transformer.from_crs(4326, 25830, always_xy=True)
_TI = Transformer.from_crs(25830, 4326, always_xy=True)


class Marco:
    def __init__(self, e0, n1, W, H, cell):
        self.e0, self.n1, self.W, self.H, self.cell = e0, n1, W, H, cell

    def celdas(self, lon, lat):
        e, n = _T.transform(np.asarray(lon, float), np.asarray(lat, float))
        return (e - self.e0) / self.cell, (self.n1 - n) / self.cell

    def de_utm(self, e, n):
        return (np.asarray(e, float) - self.e0) / self.cell, (self.n1 - np.asarray(n, float)) / self.cell

    def lonlat(self, x, y):
        return _TI.transform(self.e0 + np.asarray(x, float) * self.cell, self.n1 - np.asarray(y, float) * self.cell)

    def caja_lonlat(self, margen=0.0):
        xs = [-margen, self.W + margen, -margen, self.W + margen]; ys = [-margen, -margen, self.H + margen, self.H + margen]
        lo, la = self.lonlat(xs, ys)
        return float(min(lo)), float(min(la)), float(max(lo)), float(max(la))


def lineas(geom, m):
    """Líneas de una geometría WKB, en celdas: lista de arrays [n, 2] (x, y)."""
    g = wkb.loads(geom) if isinstance(geom, (bytes, bytearray)) else geom
    sal = []
    def una(l):
        c = np.asarray(l.coords)[:, :2]
        x, y = m.celdas(c[:, 0], c[:, 1]); sal.append(np.column_stack([x, y]))
    t = g.geom_type
    if t == "LineString": una(g)
    elif t == "MultiLineString":
        for l in g.geoms: una(l)
    elif t == "Polygon": una(g.exterior)
    elif t == "MultiPolygon":
        for p in g.geoms: una(p.exterior)
    return sal


def centro(geom, m):
    g = wkb.loads(geom) if isinstance(geom, (bytes, bytearray)) else geom
    c = g.centroid if g.geom_type != "Point" else g
    x, y = m.celdas(c.x, c.y)
    return float(x), float(y)


def densifica(P, paso=1.0):
    """Puntos cada `paso` celdas a lo largo de la polilínea P [n, 2]. Devuelve (puntos, distancia acumulada)."""
    P = np.asarray(P, float)
    if len(P) < 2:
        return P.copy(), np.zeros(len(P))
    d = np.hypot(*np.diff(P, axis=0).T); s = np.concatenate([[0], np.cumsum(d)])
    if s[-1] == 0:
        return P[:1].copy(), np.zeros(1)
    t = np.linspace(0, s[-1], max(2, int(np.ceil(s[-1] / paso)) + 1))
    return np.column_stack([np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])]), t


def trozo(P, a, b):
    """Parte de la polilínea P entre las fracciones a y b de su largo."""
    P = np.asarray(P, float); d = np.hypot(*np.diff(P, axis=0).T); s = np.concatenate([[0], np.cumsum(d)]); L = s[-1]
    if L == 0:
        return P
    sa, sb = a * L, b * L
    pa = [np.interp(sa, s, P[:, 0]), np.interp(sa, s, P[:, 1])]; pb = [np.interp(sb, s, P[:, 0]), np.interp(sb, s, P[:, 1])]
    med = P[(s > sa) & (s < sb)]
    return np.vstack([pa, med, pb]) if len(med) else np.array([pa, pb])


def suaviza(P, n=5):
    """Media móvil de n puntos sin mover los extremos."""
    P = np.asarray(P, float)
    if len(P) < n + 2:
        return P
    k = np.ones(n) / n; Q = P.copy(); h = n // 2
    for j in range(2):
        Q[h:-h, j] = np.convolve(P[:, j], k, mode="valid")
    for i in range(1, h):                                # cerca de los extremos, ventana más corta
        Q[i] = P[:2 * i + 1].mean(0); Q[-i - 1] = P[-(2 * i + 1):].mean(0)
    return Q
