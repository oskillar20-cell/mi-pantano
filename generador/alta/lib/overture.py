"""Datos de OpenStreetMap ya repartidos por Overture Maps (en Amazon S3, abiertos): caminos, ríos, sitios."""
import time, json, numpy as np
import pyarrow.dataset as ds, pyarrow.fs as pafs, pyarrow.compute as pc

REL = "overturemaps-us-west-2/release/2026-12-16.0/"

def lee(tema, tipo, bbox, columnas=None):
    """Filas de un tema que tocan la caja (lon0, lat0, lon1, lat1). Devuelve una tabla de pyarrow."""
    fs = pafs.S3FileSystem(anonymous=True, region="us-west-2")
    d = ds.dataset(REL + f"theme={tema}/type={tipo}/", filesystem=fs, format="parquet")
    x0, y0, x1, y1 = bbox
    f = (pc.field("bbox", "xmax") >= x0) & (pc.field("bbox", "xmin") <= x1) & (pc.field("bbox", "ymax") >= y0) & (pc.field("bbox", "ymin") <= y1)
    return d.to_table(filter=f, columns=columnas)
