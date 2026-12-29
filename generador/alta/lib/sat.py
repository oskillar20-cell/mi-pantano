"""Imágenes de satélite (Sentinel-2 en AWS, Landsat en Planetary Computer) recortadas al marco de un embalse."""
import os, re, json, time, datetime, requests, numpy as np
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif,.TIF", VSI_CACHE="TRUE",
                  GDAL_HTTP_MAX_RETRY="4", GDAL_HTTP_RETRY_DELAY="2", GDAL_HTTP_TIMEOUT="60")
import rasterio
from rasterio.vrt import WarpedVRT
from rasterio.enums import Resampling
from rasterio.transform import from_origin
from rasterio.warp import transform_bounds

S2 = "https://sentinel-cogs.s3.us-west-2.amazonaws.com/"
PC = "https://planetarycomputer.microsoft.com/api"


def _get(u, **k):
    for i in range(4):
        try:
            r = requests.get(u, timeout=90, **k)
            if r.status_code == 200:
                return r
        except Exception:
            pass
        time.sleep(2 * (i + 1))
    raise RuntimeError("no responde: " + u[:120])


def _lista(pref):
    sal, tok = [], None
    while True:
        p = {"list-type": "2", "prefix": pref, "delimiter": "/"}
        if tok:
            p["continuation-token"] = tok
        t = _get(S2, params=p).text
        sal += re.findall(r"<Prefix>([^<]+)</Prefix>", t)[1:]
        m = re.search(r"<NextContinuationToken>([^<]+)<", t)
        if not m:
            return sal
        tok = m.group(1)


def teselas_s2(bbox):
    """Teselas MGRS de Sentinel-2 que tocan la caja (lon/lat), con la parte de la caja que cubre cada una."""
    r = requests.post(PC + "/stac/v1/search", json={"collections": ["sentinel-2-l2a"], "bbox": list(bbox), "datetime": "2023-06-01/2023-08-31", "limit": 200}, timeout=90).json()
    return sorted({f["properties"]["s2:mgrs_tile"] for f in r["features"]})


def escenas_s2(tesela, desde=2016):
    """Todas las escenas de una tesela en AWS: [(fecha, url base)]."""
    z, b, c = tesela[:2], tesela[2], tesela[3:]
    sal = []
    for a in _lista(f"sentinel-s2-l2a-cogs/{int(z)}/{b}/{c}/"):
        if int(a.rstrip("/").split("/")[-1]) < desde:
            continue
        for m in _lista(a):
            for e in _lista(m):
                n = e.rstrip("/").split("/")[-1]
                f = n.split("_")[2]
                sal.append((f"{f[:4]}-{f[4:6]}-{f[6:]}", n, S2 + e))
    return sorted(sal)


def _dentro(pol, lon, lat):
    """Qué puntos caen dentro del polígono (lista de [lon, lat]); cuenta de cruces, sin dependencias."""
    x = np.asarray(lon, float); y = np.asarray(lat, float); d = np.zeros(x.shape, bool)
    for (x0, y0), (x1, y1) in zip(pol[:-1], pol[1:]):
        if y0 == y1:
            continue
        c = ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
        d ^= c
    return d


def escenas_landsat(bbox, nube=50, puntos=None, cubre=0.97):
    """Escenas Landsat (colección 2, nivel 2) que tocan la caja: [(fecha, id, {banda: url}, plataforma)].
    puntos=(lon, lat) del embalse: solo las escenas cuya huella los cubre casi todos (un embalse a caballo de dos pasadas sale partido
    en las que lo pillan de refilón, y esas no sirven)."""
    sal, cuerpo = [], {"collections": ["landsat-c2-l2"], "bbox": list(bbox), "limit": 250, "query": {"eo:cloud_cover": {"lt": nube}}}
    url = PC + "/stac/v1/search"
    while True:
        for i in range(4):
            try:
                j = requests.post(url, json=cuerpo, timeout=120).json()
                break
            except Exception:
                time.sleep(3 * (i + 1))
        for f in j["features"]:
            a = f["assets"]
            if puntos is not None and f.get("geometry"):
                g = f["geometry"]; P = g["coordinates"][0] if g["type"] == "Polygon" else max((q[0] for q in g["coordinates"]), key=len)
                if _dentro([tuple(q[:2]) for q in P], puntos[0], puntos[1]).mean() < cubre:
                    continue
            if "nir08" in a and "swir16" in a and "green" in a:
                sal.append((f["properties"]["datetime"][:10], f["id"], {k: a[k]["href"] for k in ("green", "nir08", "swir16", "qa_pixel", "lwir", "lwir11") if k in a}, f["properties"]["platform"]))
        nx = [l for l in j.get("links", []) if l["rel"] == "next"]
        if not nx:
            return sorted(sal)
        cuerpo = nx[0].get("body", cuerpo)
        url = nx[0]["href"]


_tok = {}
def firma():
    if not _tok or _tok["t"] < time.time():
        j = _get(PC + "/sas/v1/token/landsat-c2-l2").json()
        _tok.update(v=j["token"], t=time.time() + 1800)
    return _tok["v"]


def recorte(url, e0, n1, W, H, cell, remuestreo=Resampling.bilinear, res=None):
    """Lee una banda sobre la rejilla del marco (EPSG:25830). res: tamaño de celda de salida (por defecto, cell)."""
    res = res or cell
    w, h = int(round(W * cell / res)), int(round(H * cell / res))
    with rasterio.open(url) as d:
        with WarpedVRT(d, crs="EPSG:25830", transform=from_origin(e0, n1, res, res), width=w, height=h, resampling=remuestreo) as v:
            return v.read(1)
