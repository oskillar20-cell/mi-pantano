"""Limpieza de las imágenes antes de medir nada con ellas.

El agua de un embalse no mengua al subir el nivel: lo que las imágenes con el embalse más bajo ven mojado, una imagen con el embalse más
alto tiene que verlo mojado también. Donde no lo ve, la imagen falla allí: niebla o nubes bajas sin marcar (las imágenes de invierno),
brillo del sol, o verdín y plantas flotantes que tapan el agua en verano (brazo del Alagón, en Alcántara, donde Sentinel pierde el agua
de medio brazo de junio a septiembre). Esas zonas se dan por NO VISTAS en esa imagen, en vez de por secas.

Sin esto, en Alcántara: las cuatro imágenes más bajas de Sentinel son de invierno con niebla y daban por secas, a 196-199 m, 700 ha que
Landsat ve con agua a 194 m; y tres imágenes de verano sin agua en el Alagón bastaban para que el programa tomara el brazo por un río
al que el embalse no llega hasta la cota 215,7.

Un fallo de imagen esconde agua que hay; es muy raro que la invente. Por eso la referencia son las imágenes de menos volumen (de los
dos satélites juntos), y la comprobación solo mira lo que tendría que estar mojado."""
import numpy as np
from scipy import ndimage as nd


def limpia(mats, roi, cap, cell, log=print, frac=0.30, radio_m=1000.0, margen=0.005, minimo=40, min_secas=25):
    """mats: {satélite: (A, V, vs, fs)}, con A (agua) y V (vista) por escena sobre las celdas del recorte. Cambia V en el sitio.
    De cada escena, en orden de volumen: las celdas que tendrían que estar mojadas son las que ven mojadas al menos el 80 % de las
    escenas con menos volumen (ya limpias; con `margen` x capacidad de holgura, porque el volumen del día sale de un boletín semanal).
    De esas se quita la fila de la orilla (los dos satélites no pintan el borde igual: Landsat, con píxel de 30 m, lo ensancha), así que
    solo cuenta el agua de dentro de masas de tres celdas de ancho o más.
    Alrededor de cada celda (cuadro de 2 x radio_m de lado), si más de `frac` de esas celdas salen secas (y son al menos `min_secas`),
    la zona no vale en esa escena. Probado en Alcántara: a las imágenes buenas de verano les quita menos de 100 ha; a las de niebla,
    de 2.000 a 3.700.
    Devuelve, por satélite, cuántas escenas se tocan y cuántas hectáreas de media."""
    ys, xs = np.nonzero(roi); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    r = roi[y0:y1, x0:x1]; n = int(roi.sum())
    lista = sorted((float(v), t, i) for t in mats for i, v in enumerate(mats[t][2]))
    wet = np.zeros(n, np.uint16); seen = np.zeros(n, np.uint16); j = 0
    k = 2 * int(round(radio_m / cell)) + 1
    bm = np.zeros(r.shape, np.float32); dm = np.zeros(r.shape, np.float32); b2 = np.zeros(r.shape, bool)
    ha = {t: np.zeros(len(mats[t][2])) for t in mats}; seco = {t: np.zeros(len(mats[t][2])) for t in mats}
    for s, (v, t, i) in enumerate(lista):
        while j < s and lista[j][0] < v - margen * cap:
            _, tj, ij = lista[j]; Aj, Vj = mats[tj][0][ij], mats[tj][1][ij]
            wet += (Aj & Vj); seen += Vj; j += 1
        if j == 0:
            continue
        A, V = mats[t][0][i], mats[t][1][i]
        debe = (seen >= min(3, j)) & (wet >= np.ceil(0.8 * seen)) & (seen > 0)
        b2[:] = False; b2[r] = debe; debe = nd.binary_erosion(b2, np.ones((3, 3)))[r]
        b = debe & V
        if b.sum() < 500:
            continue
        d = b & ~A; seco[t][i] = d.sum() / b.sum()
        bm[:] = 0; dm[:] = 0; bm[r] = b; dm[r] = d
        fb = nd.uniform_filter(bm, k, mode="constant"); fd = nd.uniform_filter(dm, k, mode="constant")
        mal = (fb * k * k >= minimo) & (fd > frac * fb) & (fd * k * k >= min_secas)
        if mal.any():
            q = mal[r] & V
            ha[t][i] = q.sum() * cell * cell / 1e4
            V[mal[r]] = False
    info = {}
    for t in mats:
        toca = ha[t] > 0; fs = np.asarray(mats[t][3])
        info[t] = dict(escenas=int(len(ha[t])), tocadas=int(toca.sum()), ha_media=float(ha[t][toca].mean()) if toca.any() else 0.0,
                       peores=[[str(fs[i]), float(ha[t][i])] for i in np.argsort(-ha[t])[:8] if ha[t][i] > 0])
        log(f"   limpieza de {t}: en {int(toca.sum())} de {len(ha[t])} escenas hay zonas que dan por seco lo que con menos embalse está mojado "
            f"(niebla, brillo, verdín): no cuentan ({info[t]['ha_media']:.0f} ha de media"
            + (f"; las peores, {', '.join(f'{a} ({b:.0f} ha)' for a, b in info[t]['peores'][:4])}" if toca.any() else "") + ")")
    return info
