"""Capas que salen del relieve: pendiente, formas, curvas, sombreado, 3D y altura del marco. Mismo formato que los embalses ya publicados."""
import io, sys, os, json, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from skimage.measure import find_contours

MARCA, LISO = (10, 40, 70, 235), (19, 59, 94, 153)
F_VAG, F_LOMA, F_CAIDA, F_FUERTE = (18, 52, 140, 150), (255, 255, 255, 165), (245, 130, 48, 170), (214, 30, 90, 210)
PK = 0.1364                       # la app multiplica la pendiente (%) por esto: 3 = caída (22 %), 6 = caída fuerte (44 %)


def png(a, modo=None):
    f = io.BytesIO(); Image.fromarray(a, modo).save(f, "PNG", optimize=True); return f.getvalue()


def jpg(a, q=82):
    f = io.BytesIO(); Image.fromarray(a).save(f, "JPEG", quality=q, subsampling=0); return f.getvalue()


def fondo_png(Z, vaso, fuente, zBase, zEsc):
    """v = (cota - zBase) * zEsc en R,G; 4095 fuera del vaso; 0 sin dato. B: 0 láser, 1 satélite, 2 estimado."""
    v = np.where(vaso & np.isfinite(Z), np.clip(np.round((np.nan_to_num(Z) - zBase) * zEsc), 1, 4094), np.where(vaso, 0, 4095)).astype(int)
    return np.dstack([v >> 8, v & 255, np.where(vaso, fuente, 0)]).astype(np.uint8), v


def pend_formas(T, vaso, est, cell):
    """T: relieve de todo el marco (fondo dentro del vaso). Devuelve (pend RGB, formas RGBA)."""
    g1 = nd.gaussian_filter(T, 10 / cell)
    gy, gx = np.gradient(g1, cell); p = np.hypot(gx, gy) * 100
    t = 0.611 * (g1 - nd.gaussian_filter(T, 30 / cell))
    val = vaso & (nd.distance_transform_edt(vaso) >= 3) & ~(nd.distance_transform_edt(~est) <= 3.2 if est.any() else est)      # ni en el borde del vaso ni pegado a lo estimado
    caida, fuerte, loma, vag = val & (p >= 3 / PK), val & (p >= 6 / PK), val & (t > .45), val & (t < -.45)
    cerca = lambda m, r: (nd.distance_transform_edt(~m) * cell <= r) if m.any() else m
    B = np.where(val, 128 | np.where(cerca(caida, 42.5), 64, 0) | np.where(cerca(vag, 32), 32, 0) | np.where(cerca(loma, 32), 16, 0), 0)
    pe = np.dstack([np.where(val, np.clip(np.round(p * 5), 0, 255), 0), np.where(val, np.clip(np.round(128 + 40 * t), 0, 255), 128), B]).astype(np.uint8)
    fo = np.zeros(T.shape + (4,), np.uint8)
    for m, col in ((vag, F_VAG), (loma, F_LOMA), (caida, F_CAIDA), (fuerte, F_FUERTE)):
        fo[m] = col
    return pe, fo


def sup3d(T, z3, k=5):
    h, w = T.shape[0] // k, T.shape[1] // k
    m = T[:h * k, :w * k].reshape(h, k, w, k).mean((1, 3))
    v = np.clip(np.round((m - z3) * 10), 0, 65535).astype(int)
    return np.dstack([v >> 8, v & 255, np.zeros_like(v)]).astype(np.uint8)


def alt_png(T, z3, ancho=1024):
    h = int(round(T.shape[0] * ancho / T.shape[1]))
    m = np.array(Image.fromarray(T.astype(np.float32)).resize((ancho, h), Image.BILINEAR))
    v = np.clip(np.round((m - z3) * 10), 0, 65535).astype(int)
    return np.dstack([v >> 8, v & 255, np.zeros_like(v)]).astype(np.uint8)


def curvas(Z, zFull, zPozo, v, e, x0, y0, w, h, cada, gorda):
    """Curvas de nivel de una ventana (en celdas), a e píxeles por celda: una cada `cada` metros por debajo del lleno, gruesa cada `gorda`."""
    G = np.where(np.isfinite(Z), Z, zFull)
    G[v == 0] = zPozo
    m = 3
    X0, Y0 = max(0, x0 - m), max(0, y0 - m)
    G = G[Y0:y0 + h + m, X0:x0 + w + m]
    s, W, H = 4, int(w * e), int(h * e)
    capas = {}
    for bajo in np.arange(cada, zFull - np.nanmin(G), cada):
        z = zFull - bajo
        k = MARCA if abs(bajo / gorda - round(bajo / gorda)) < 1e-6 else LISO
        dib = capas.setdefault(k, Image.new("L", (W * s, H * s), 0))
        g = 3.6 if k is MARCA else 1
        for c in find_contours(G, z + 1e-4):
            pts = [((x + .5 + X0 - x0) * e * s, (y + .5 + Y0 - y0) * e * s) for y, x in c]
            ImageDraw.Draw(dib).line(pts, fill=255, width=max(1, int(g * s)), joint="curve")
    sal = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for k in (LISO, MARCA):
        if k in capas:
            al = np.array(capas[k].resize((W, H), Image.BOX)).astype(float) / 255 * k[3]
            sal.alpha_composite(Image.fromarray(np.dstack([np.full(al.shape, c, float) for c in k[:3]] + [al]).round().astype(np.uint8), "RGBA"))
    return np.array(sal)


def sombra(T, cell, ex=3.):
    T = nd.gaussian_filter(T, .7)
    gy, gx = np.gradient(T, cell)
    n = np.sqrt(1 + (ex * gx) ** 2 + (ex * gy) ** 2)
    return np.stack([ex * gx / n, ex * gy / n, 1 / n, np.ones_like(n)], -1)


K_DENTRO = np.array([92.3, 92.8, 146.2, 64.3]); K_FUERA = np.array([45.6, 45.8, 25.1, 179.2]); TINTE = np.array([.974, 1., .934])

def relieve(T, vaso, cell):
    """Sombreado de todo el marco: más marcado dentro del vaso (el fondo), más suave fuera."""
    X = sombra(T, cell)
    g = np.where(vaso, X @ K_DENTRO, X @ K_FUERA)
    return np.clip(g[..., None] * TINTE, 0, 255).round().astype(np.uint8)
