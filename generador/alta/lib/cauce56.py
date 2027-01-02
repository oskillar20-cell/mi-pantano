"""Cauce antiguo en la parte que nunca se ha visto en seco, sacado del vuelo americano de 1956-57 (si es anterior a la presa):
el río se ve oscuro en la foto; se busca el camino más oscuro de la cola a la presa sin salir de esa zona."""
import os, json, numpy as np
from scipy import ndimage as nd
from skimage.graph import MCP_Geometric

PX = 5.0          # metros por píxel de la foto que se pide


def foto(d0, caja, e0, n1, cell):
    """Foto de 1956-57 de la caja (x0, y0, x1, y1 en celdas) a 5 m. Se guarda en dat/<id>/f1956_honda.png."""
    from PIL import Image
    f = d0 + "f1956_honda.png"; fj = d0 + "f1956_honda.json"
    if os.path.exists(f) and os.path.exists(fj) and json.load(open(fj))["caja"] == list(caja):
        return np.asarray(Image.open(f).convert("L")).astype(np.float32)
    import wms
    x0, y0, x1, y1 = caja; k = int(round(cell / PX))
    w, h = (x1 - x0) * k, (y1 - y0) * k; E0 = e0 + x0 * cell; N1 = n1 - y0 * cell
    sal = Image.new("RGB", (w, h))
    for y in range(0, h, 2048):
        for x in range(0, w, 2048):
            ww, hh = min(2048, w - x), min(2048, h - y)
            sal.paste(wms.mapa("wms/pnoa-historico", "AMS_1956-1957", E0 + x * PX, N1 - (y + hh) * PX, E0 + (x + ww) * PX, N1 - y * PX, ww, hh), (x, y))
    sal.save(f); json.dump(dict(caja=list(caja), px=PX), open(fj, "w"))
    return np.asarray(sal.convert("L")).astype(np.float32)


def oscuridad(I, px, ventana=600.0):
    """Brillo de la foto (0-255) pasado a 0 (lo más oscuro de los alrededores) .. 1 (lo normal de los alrededores), comparando
    con lo que hay en una ventana de `ventana` metros: así no engañan los cambios de tono entre fotogramas."""
    k = 5
    h, w = I.shape[0] // k * k, I.shape[1] // k * k
    r = I[:h, :w].reshape(h // k, k, w // k, k).mean((1, 3))
    n = max(3, int(round(ventana / (px * k))) | 1)
    lo = nd.percentile_filter(r, 4, n); hi = nd.percentile_filter(r, 60, n)
    lo = nd.zoom(nd.gaussian_filter(lo, n / 4), k, order=1); hi = nd.zoom(nd.gaussian_filter(hi, n / 4), k, order=1)
    L = np.zeros(I.shape, np.float32); H = np.full(I.shape, 255, np.float32)
    L[:lo.shape[0], :lo.shape[1]] = lo; H[:hi.shape[0], :hi.shape[1]] = hi
    g = nd.gaussian_filter(I.astype(np.float32), 1.0)
    return np.clip((g - L) / np.maximum(H - L, 12.0), 0, 1.5)


def lisura(I, px, ventana=25.0, ref=12.0):
    """Lo rugosa que es la foto alrededor de cada punto (desviación del brillo en una ventana de `ventana` metros), pasada a
    0 (liso como el agua quieta) .. 1,5 (monte, roca, arbolado). Vale para los ríos que en la foto no salen oscuros (reflejo del sol,
    agua clara) y corren entre laderas en sombra, más oscuras que el agua: Alcántara, donde el camino más oscuro se pegaba a la umbría."""
    v = max(3, int(round(ventana / px)) | 1); g = I.astype(np.float32)
    m = nd.uniform_filter(g, v); m2 = nd.uniform_filter(g * g, v)
    s = nd.gaussian_filter(np.sqrt(np.maximum(m2 - m * m, 0)), 1.5)
    return np.clip(s / ref, 0, 1.5)


def traza(I, zona, ini, fin, px, pot=2.0, suelo=0.02, centro=0.15, modo="oscuro", pasa=()):
    """Camino más oscuro (o más liso, con modo="liso") dentro de `zona` (bool, a la resolución de la foto) de ini a fin ((y, x) en
    píxeles), por el centro de la franja de agua. `pasa`: puntos (y, x) por los que tiene que pasar, en orden de ini a fin (para los
    meandros que el camino ataja por dentro). Devuelve (puntos [[y, x]], oscuridad o rugosidad normalizada)."""
    if modo == "liso":
        o = lisura(I, px); centro = max(centro, 0.5)
    else:
        o = oscuridad(I, px)
    agua = (o < 0.35) & zona
    d = nd.distance_transform_edt(agua)
    coste = np.where(zona, suelo + o ** pot + centro / (1.0 + d), np.inf)
    hitos = [tuple(int(v) for v in ini)] + [tuple(int(v) for v in q) for q in pasa] + [tuple(int(v) for v in fin)]; P = []
    for a, b in zip(hitos[:-1], hitos[1:]):
        m = MCP_Geometric(coste, fully_connected=True)
        m.find_costs([a], [b])
        t = m.traceback(b); P.extend(t if not P else t[1:])
    return np.array(P), o


def eje(d0, Rp, presa_yx, e0, n1, cell, log=print, modo="oscuro", pasa=None):
    """Celdas del cauce de 1956 dentro de Rp (la parte nunca vista en seco unida a la presa), de la cola a la presa: [(y, x)].
    None si la foto no vale (no hay, o ya había embalse y todo se ve oscuro, o no se distingue el río)."""
    H, W = Rp.shape; k = int(round(cell / PX))
    cam, _ = MCP_Geometric(np.where(Rp, 1.0, np.inf), fully_connected=True).find_costs([tuple(presa_yx)])
    cam = np.where(np.isfinite(cam), cam, -1); yc, xc = np.unravel_index(np.argmax(cam), cam.shape)
    ys, xs = np.nonzero(Rp); mg = 30
    caja = (int(max(0, xs.min() - mg)), int(max(0, ys.min() - mg)), int(min(W, xs.max() + mg + 1)), int(min(H, ys.max() + mg + 1)))
    try:
        I = foto(d0, caja, e0, n1, cell)
    except Exception as ex:
        log("cauce de 1956: no hay foto:", str(ex)[:120]); return None, None
    x0, y0, x1, y1 = caja
    z = np.kron(Rp[y0:y1, x0:x1], np.ones((k, k), bool))
    if (I[z] > 250).mean() > 0.3 or (I[z] < 5).mean() > 0.3:
        log("cauce de 1956: la foto no cubre la zona"); return None, None
    # puntos de paso (celdas x, y del marco), llevados al píxel de la zona más cercano
    hitos = []
    for q in (pasa or []):
        yy, xx = np.nonzero(Rp[max(0, int(q[1]) - 15):int(q[1]) + 16, max(0, int(q[0]) - 15):int(q[0]) + 16])
        if not yy.size:
            log("cauce de 1956: punto de paso fuera de la zona honda, no se usa:", q); continue
        yy = yy + max(0, int(q[1]) - 15); xx = xx + max(0, int(q[0]) - 15); j = int(np.argmin(np.hypot(xx - q[0], yy - q[1])))
        hitos.append(((int(yy[j]) - y0) * k + k // 2, (int(xx[j]) - x0) * k + k // 2))
    P, o = traza(I, z, ((yc - y0) * k + k // 2, (xc - x0) * k + k // 2), ((presa_yx[0] - y0) * k + k // 2, (presa_yx[1] - x0) * k + k // 2), PX,
                 modo=modo, pasa=hitos)
    oc = o[P[:, 0], P[:, 1]]
    info = dict(largo_km=float(len(P) * PX * 1.1 / 1000), oscuro_camino=float((oc < 0.35).mean()), oscuro_zona=float((o[z] < 0.35).mean()), media=float(oc.mean()))
    log("cauce de 1956:", info)
    if info["oscuro_zona"] > 0.45 or info["oscuro_camino"] < 0.6:
        log("   no se usa: en la foto no se distingue un río dentro de la zona"); return None, info
    # a celdas del mapa: camino simple por las celdas que pisa
    toca = np.zeros(Rp.shape, bool); toca[P[:, 0] // k + y0, P[:, 1] // k + x0] = True; toca &= Rp; toca[presa_yx] = True; toca[yc, xc] = True
    m = MCP_Geometric(np.where(toca, 1.0, np.where(Rp, 2000.0, np.inf)), fully_connected=True); m.find_costs([(int(yc), int(xc))], [tuple(presa_yx)])
    C = m.traceback(tuple(presa_yx))
    np.save(d0 + "cauce56_px.npy", P)
    return C, info
