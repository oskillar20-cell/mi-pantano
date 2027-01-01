"""Modelo Copernicus GLO-30 (30 m, radar de 2011-2015, alturas sobre el geoide EGM2008), del depósito público de AWS. Solo para tapar lo
que el relieve del IGN trae mal (tierra aplanada como si fuera agua): es más basto que el láser (unos 2-4 m de error) y da la altura de lo
que hay encima del suelo (árboles, casas)."""
import numpy as np, math, rasterio
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin
from pyproj import Transformer

def zona(e0, n0, e1, n1, cell, epsg=25830):
    """Alturas Copernicus en la malla [n1 -> n0] x [e0 -> e1] de `cell` metros (esquinas en EPSG:`epsg`). nan donde no hay dato."""
    W = int(round((e1 - e0) / cell)); H = int(round((n1 - n0) / cell))
    tr = Transformer.from_crs(epsg, 4326, always_xy=True)
    lon, lat = tr.transform([e0, e1, e0, e1], [n0, n0, n1, n1])
    out = np.full((H, W), np.nan, np.float32); dst_t = from_origin(e0, n1, cell, cell)
    for la in range(math.floor(min(lat)), math.floor(max(lat)) + 1):
        for lo in range(math.floor(min(lon)), math.floor(max(lon)) + 1):
            nom = f"Copernicus_DSM_COG_10_{'N' if la >= 0 else 'S'}{abs(la):02d}_00_{'E' if lo >= 0 else 'W'}{abs(lo):03d}_00_DEM"
            try:
                with rasterio.open(f"https://copernicus-dem-30m.s3.amazonaws.com/{nom}/{nom}.tif") as src:
                    tmp = np.full((H, W), np.nan, np.float32)
                    reproject(rasterio.band(src, 1), tmp, dst_transform=dst_t, dst_crs=f"EPSG:{epsg}", resampling=Resampling.bilinear, dst_nodata=np.nan)
                    out = np.where(np.isfinite(tmp), tmp, out)
            except Exception as ex:
                print("   Copernicus:", nom, "no se pudo leer:", str(ex)[:120], flush=True)
    return out
