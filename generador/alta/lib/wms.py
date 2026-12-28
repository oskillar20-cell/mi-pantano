"""Fotos y mapas del IGN por WMS para el marco de un embalse."""
import io, time, requests, numpy as np
from PIL import Image
IGN = "https://www.ign.es/"
S = requests.Session(); S.headers["User-Agent"] = "hondo-alta/1"

def mapa(servicio, capa, e0, n0, e1, n1, w, h, fmt="image/jpeg", intentos=4, estilo=""):
    u = (f"{IGN}{servicio}?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS={capa}&STYLES={estilo}&CRS=EPSG:25830"
         f"&BBOX={e0},{n0},{e1},{n1}&WIDTH={w}&HEIGHT={h}&FORMAT={fmt}")
    for k in range(intentos):
        try:
            r = S.get(u, timeout=180)
            if r.status_code == 200 and r.headers.get("content-type", "").startswith("image"):
                return Image.open(io.BytesIO(r.content)).convert("RGB")
            err = r.text[:200]
        except Exception as ex:
            err = str(ex)[:200]
        time.sleep(3 * (k + 1))
    raise RuntimeError(f"{capa}: {err}")

def marco(servicio, capa, e0, n1, W, H, cell, px=None, trozo=2048):
    """Imagen del marco entero a px metros por píxel (por defecto, la celda), pedida a trozos."""
    px = px or cell
    w, h = int(round(W * cell / px)), int(round(H * cell / px))
    sal = Image.new("RGB", (w, h))
    for y in range(0, h, trozo):
        for x in range(0, w, trozo):
            ww, hh = min(trozo, w - x), min(trozo, h - y)
            im = mapa(servicio, capa, e0 + x * px, n1 - (y + hh) * px, e0 + (x + ww) * px, n1 - y * px, ww, hh)
            sal.paste(im, (x, y))
    return sal

def vacia(im, umbral=0.02):
    """True si la imagen no trae dato (blanca o negra casi entera)."""
    a = np.asarray(im.resize((256, 256))).astype(int)
    liso = ((a.min(-1) > 245) | (a.max(-1) < 8)).mean()
    return liso > 1 - umbral, 1 - liso
