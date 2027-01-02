"""Iluminación del sol en cada imagen de satélite, para embalses encajados (cañones).
En una ladera que mira en contra del sol el suelo sale oscuro en el infrarrojo y la imagen lo toma por agua: la orilla de ese lado queda
corrida hacia fuera y el fondo, hondo de más (en Belesar, unos 15 m en las laderas que miran al noroeste). Aquí se calcula, para cada
celda, la normal del terreno y, para cada imagen, cuánta luz le llega respecto a un suelo llano (1 = como el llano; 0,3 = un tercio).
Con eso `mascaras._agua` aclara el infrarrojo de las laderas en sombra antes de separar agua y tierra.
Dentro del vaso no hay relieve (agua del vuelo o embalse aplanado): cada celda toma la normal de la ladera de su orilla más cercana,
que es la que sigue bajando bajo el agua. Se activa con "luz": true en marco.json."""
import os, json, numpy as np
from scipy import ndimage as nd
import astro

# hora solar media de paso (minutos) de cada satélite hacia los 40° N; la hora UTC sale de restarle 4 minutos por grado de longitud este
PASO = {"S2": 650, "LC08": 635, "LC09": 635, "LE07": 620, "LT05": 605, "LT04": 605}


def normales(d0, cfg, sigma=1.5):
    """Guarda dat/<id>/luz.npz con la normal (este, norte, arriba) de cada celda del marco. Devuelve la ruta."""
    f = d0 + "luz.npz"
    e0, n1, W, H, cell = cfg["marco"]
    z = np.load(d0 + "z10.npy").astype(np.float32); av = np.load(d0 + "agua_vuelo.npy")
    llano = nd.binary_dilation(av, iterations=1)                       # el agua del vuelo y su borde: ahí la cota no es terreno
    zz = np.where(llano, np.nan, z); ok = np.isfinite(zz)
    num = nd.gaussian_filter(np.where(ok, zz, 0.0), sigma); den = nd.gaussian_filter(ok.astype(np.float32), sigma)
    zs = np.where(den > 0.5, num / np.maximum(den, 1e-6), np.nan)      # alisado sin meter el llano del agua
    gy, gx = np.gradient(zs, cell)                                     # gy: hacia el sur (las filas crecen hacia el sur)
    val = np.isfinite(gx) & np.isfinite(gy)
    idx = nd.distance_transform_edt(~val, return_distances=False, return_indices=True)
    gx = gx[idx[0], idx[1]]; gy = gy[idx[0], idx[1]]                   # sin relieve: la ladera de la orilla más cercana
    nx, ny, nz = -gx, gy, np.ones_like(gx); n = np.sqrt(nx * nx + ny * ny + 1.0)
    np.savez_compressed(f, nx=(nx / n).astype(np.float16), ny=(ny / n).astype(np.float16), nz=(nz / n).astype(np.float16))
    return f


def sol(fecha, ide, lat, lon):
    """Altura y acimut del sol (grados) en el paso del satélite de la escena `ide` el día `fecha` (AAAA-MM-DD)."""
    clave = "S2" if ide.startswith("S2") else ide[:4]
    t = PASO.get(clave, 635) - 4.0 * lon
    alt, az = astro.sol(int(fecha[:4]), int(fecha[5:7]), int(fecha[8:10]), float(t), lat, lon)
    return float(alt), float(az)


def relativa(N, alt, az):
    """Luz que recibe cada celda respecto a un suelo llano. N = (nx, ny, nz)."""
    a, z = np.radians(alt), np.radians(az)
    sx, sy, sz = np.sin(z) * np.cos(a), np.cos(z) * np.cos(a), np.sin(a)
    return ((N[0] * sx + N[1] * sy + N[2] * sz) / max(sz, 0.05)).astype(np.float32)
