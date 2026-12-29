"""Puentes sobre el embalse, de OpenStreetMap (repartido por Overture, en dat/<id>/vec/).

El modelo láser del IGN a veces trae el tablero del puente como si fuera terreno: una pared de lado a lado del embalse que no existe
(el fondo sigue por debajo). Y en las imágenes de satélite el tablero tapa el agua. Aquí salen las líneas de los puentes para quitar
las dos cosas."""
import os
import numpy as np
import geo


def lineas(V, mc):
    """Tramos en puente de carreteras, caminos, sendas y vías de tren. Lista de arrays [n, 2] (x, y) en celdas del marco mc."""
    f = V + "transportation_segment.parquet"
    if not os.path.exists(f):
        return []
    import pyarrow.parquet as pq
    sal = []
    for r in pq.read_table(f, columns=["subtype", "geometry", "road_flags", "rail_flags"]).to_pylist():
        if r["subtype"] not in ("road", "rail"):
            continue
        pu = [q["between"] or [0.0, 1.0] for q in ((r["road_flags"] if r["subtype"] == "road" else r["rail_flags"]) or []) if "is_bridge" in q["values"]]
        if not pu:
            continue
        L = geo.lineas(r["geometry"], mc)
        if not L or len(L[0]) < 2:
            continue
        for a, b in pu:
            P = geo.trozo(L[0], a, b) if (a, b) != (0.0, 1.0) else L[0]
            if len(P) >= 2:
                sal.append(np.asarray(P, float))
    return sal


def cerca(shape, L, d, escala=1.0):
    """Celdas a menos de d celdas de alguna de las líneas L (en celdas; se multiplican por `escala` para pasar a otra malla)."""
    from scipy import ndimage as nd
    m = np.zeros(shape, bool); H, W = shape
    for P in L:
        P = np.asarray(P, float) * escala
        for (x0, y0), (x1, y1) in zip(P[:-1], P[1:]):
            n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 2
            xs = np.floor(np.linspace(x0, x1, n)).astype(int); ys = np.floor(np.linspace(y0, y1, n)).astype(int)
            ok = (xs >= 0) & (ys >= 0) & (xs < W) & (ys < H); m[ys[ok], xs[ok]] = True
    if not m.any():
        return m
    return nd.distance_transform_edt(~m) <= d
