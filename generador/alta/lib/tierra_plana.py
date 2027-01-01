"""Tierra que el relieve del IGN trae aplanada como si fuera agua. Dentro del «agua del día del vuelo» puede haber manchas grandes que
ninguna imagen de Sentinel-2 ha visto mojada, ni con el embalse casi lleno: no son agua, son una isla o un soto que el modelo del IGN
allanó a la cota del embalse (en Mequinenza, la isla de La Herradura: 114 ha llanas a 112,0 m en las dos pasadas del láser).
Sin esto el mapa las daba como fondo, un palmo por debajo del agua del vuelo.
  - núcleo: lo que nunca se ha visto mojado. Está por encima del nivel más alto que han visto las imágenes. Su altura sale del modelo
    Copernicus de 30 m (lib/copdem.py), ajustado al láser de alrededor, y nunca por debajo de ese nivel más 0,3 m. Va como estimado.
  - anillo: la orilla de esa tierra, que las imágenes sí han visto mojarse y secarse: lleva la cota de satélite, sin el tope del agua
    del vuelo (que ahí no era agua)."""
import os, numpy as np
from scipy import ndimage as nd

S8 = np.ones((3, 3), bool)


def busca(d0, cfg, av, nivel, F, roi, zc, z, log=print, ha_min=2.0, radio=150.0, margen=0.3):
    """None si no hay tierra aplanada. Si la hay: dict(nucleo, anillo, z (cota de las dos), info)."""
    e0, n1, W, H, cell = cfg["marco"]; ha = cell * cell / 1e4
    if "k_s2" not in F or int(F["n_s2"]) < 20:
        return None
    k = np.full(roi.shape, -1, np.int32); k[roi] = F["k_s2"]; n = int(F["n_s2"])
    nn = np.zeros(roi.shape, np.int32); nn[roi] = F["nn_s2"]
    seca = av & (k >= n) & (nn >= 0.6 * n)                       # seca en todas las imágenes de Sentinel, y con imágenes de sobra
    lab, c = nd.label(seca, S8)
    if not c:
        return None
    tam = np.bincount(lab.ravel(), minlength=c + 1) * ha; tam[0] = 0
    gr = np.nonzero(tam >= ha_min)[0]
    if not gr.size:
        return None
    nuc = np.isin(lab, gr)
    nuc = nd.binary_fill_holes(nuc) & av                          # celdas sueltas de dentro
    vmax = max(float(np.max(F["v0_s2"])), float(np.max(F["v0_landsat"])) if "v0_landsat" in F else 0.0)
    z_tope = float(np.interp(vmax, F["vt"], F["zt"]))             # nivel más alto que han visto las imágenes
    # anillo: desde el núcleo hacia fuera, por celdas del agua del vuelo cuya cota de satélite queda por encima de esa agua
    alto = av & ~nuc & np.isfinite(zc) & (zc > nivel + margen)
    cerca = nd.distance_transform_edt(~nuc) * cell <= radio
    cand = (alto & cerca) | nuc
    lab2, _ = nd.label(cand, S8)
    ani = np.isin(lab2, np.unique(lab2[nuc])) & ~nuc & (lab2 > 0)
    # altura del núcleo: Copernicus, ajustado al láser de la tierra de alrededor
    cache = d0 + "tierra_plana_cop.npy"
    ys, xs = np.nonzero(nuc | ani); m = int(round(1500 / cell))
    y0, y1, x0, x1 = max(0, ys.min() - m), min(H, ys.max() + m + 1), max(0, xs.min() - m), min(W, xs.max() + m + 1)
    cop = None
    if os.path.exists(cache):
        cc = np.load(cache, allow_pickle=True).item()
        if cc.get("caja") == [int(y0), int(y1), int(x0), int(x1)]:
            cop = cc["z"]
    if cop is None:
        import copdem
        cop = copdem.zona(e0 + x0 * cell, n1 - y1 * cell, e0 + x1 * cell, n1 - y0 * cell, cell, int(cfg.get("epsg", 25830)))
        np.save(cache, dict(caja=[int(y0), int(y1), int(x0), int(x1)], z=cop), allow_pickle=True)
    C = np.full(roi.shape, np.nan, np.float32); C[y0:y1, x0:x1] = cop
    lab3, c3 = nd.label(nuc | ani, S8); Z = np.full(roi.shape, np.nan, np.float32); info = []
    gy, gx = np.gradient(np.where(np.isfinite(z), z, np.nan)); pend = np.hypot(gy, gx) / cell
    tierra = ~av & np.isfinite(z) & np.isfinite(C) & (pend < 0.15)
    for i in range(1, c3 + 1):
        r = lab3 == i; nr = r & nuc; ar = r & ani
        if not nr.any():
            continue
        dd = nd.distance_transform_edt(~r) * cell
        ref = tierra & (dd < 2500)
        off = float(np.median((C - z)[ref])) if ref.sum() > 500 else 0.0
        zn = np.maximum(C - off, z_tope + margen)
        zn = np.where(np.isfinite(zn), zn, z_tope + margen)
        Z[nr] = zn[nr]
        Z[ar] = np.clip(zc[ar], nivel[ar], z_tope + margen)
        yy, xx = np.nonzero(nr)
        info.append(dict(centro=[int(xx.mean()), int(yy.mean())], ha_nucleo=float(nr.sum() * ha), ha_anillo=float(ar.sum() * ha), cop_menos_laser=round(off, 2),
                         celdas_ref=int(ref.sum()), z_max=float(np.nanmax(zn[nr])), z_tope=round(z_tope, 2),
                         ha_bajo_lleno=float((nr & (zn <= float(cfg.get("nmn_oficial", 1e9)))).sum() * ha)))
    tp = np.isfinite(Z)
    # alisado ligero del anillo (la cota de satélite viene escalonada), sin tocar el núcleo ni bajar del agua del vuelo
    w = tp.astype(np.float32); g = nd.gaussian_filter(np.where(tp, Z, 0).astype(np.float32), 0.8) / np.maximum(nd.gaussian_filter(w, 0.8), 1e-6)
    a = ani & tp
    Z[a] = np.clip(g[a], nivel[a], z_tope + margen)
    for o in info:
        log(f"tierra aplanada como agua en el relieve: {o['ha_nucleo']:.1f} ha que ninguna imagen ha visto mojadas, hacia la celda {o['centro']}; altura del modelo Copernicus "
            f"({o['cop_menos_laser']:+.2f} m respecto al láser de alrededor, medido en {o['celdas_ref']} celdas), hasta {o['z_max']:.0f} m; "
            f"orilla con cota de satélite: {o['ha_anillo']:.1f} ha; nivel más alto visto {o['z_tope']} m")
    return dict(nucleo=nuc & tp, anillo=ani & tp, z=Z, info=info)
