"""Nivel del agua en una foto aérea de cada embalse (por defecto la de 1956), medido sobre el fondo de la app.
Sirve para saber si el vuelo de 1956 es de antes de la presa (valle seco), si pilló el embalse a medio llenar o si ya estaba lleno:
de ahí sale lo que la app pone al vaciar el embalse hasta 0 (tabla ANTES de index.html y campo «antes» de datos.json; ver antes_tabla.py).
Uso: python3 p/antes_nivel.py [capa] [carpeta del embalse ...]   -> /tmp/antes/z_<capa>.json
     sin carpetas mide todos los publicados (mi-pantano y hondo-datos-1). La medida falla a veces (embalses de dos brazos, brillos):
     hay que comprobarla siempre a la vista con antes_hojas.py.

Para cada cota z se parten las celdas del vaso en «por debajo» y «por encima» y se mira cuánto se distinguen las dos clases
en brillo y en textura (el agua es lisa): la cota del agua es la que mejor las separa (como el umbral de Otsu, pero ordenando por cota).
La separación (0 a 1) dice cuánto fiarse: con el valle seco no hay corte claro o el corte cae pegado al cauce."""
import json, numpy as np, os, sys
from PIL import Image
from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS = None
import glob
def lista(dirs=None):
    if dirs:
        return [(os.path.basename(d.rstrip('/')), d.rstrip('/') + '/') for d in dirs]
    L = [('torre-abraham', '/home/user/mi-pantano/')]
    for r in ('/home/user/mi-pantano', '/home/user/hondo-datos-1'):
        L += [(os.path.basename(os.path.dirname(f)), os.path.dirname(f) + '/') for f in sorted(glob.glob(r + '/e/*/datos.json'))]
    return L
capa = sys.argv[1] if len(sys.argv) > 1 else 'f1956'
L = lista(sys.argv[2:])

def carga(d):
    D = json.load(open(d + 'datos.json'))
    a = np.asarray(Image.open(d + 'fondo.png').convert('RGB')).astype(np.int32); v = (a[..., 0] << 8) | a[..., 1]
    z = D['zBase'] + v / D['zEsc']; vaso = (v < 4095) & (v > 0) & (z <= D['zFull'] + 0.05)
    return D, z, vaso, a[..., 2]

def mide(d, capa):
    D, z, vaso, fu = carga(d)
    if not os.path.exists(d + capa + '.jpg'):
        return None
    im = Image.open(d + capa + '.jpg').convert('RGB'); H, W = vaso.shape
    if im.size != (W, H):
        im = im.resize((W, H), Image.BILINEAR)
    a = np.asarray(im).astype(np.float32); g = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    liso = (a.min(-1) > 247) | (a.max(-1) < 6); dato = ~nd.binary_opening(liso, np.ones((5, 5), bool))
    m = nd.uniform_filter(g, 5); m2 = nd.uniform_filter(g * g, 5); tex = np.sqrt(np.maximum(m2 - m * m, 0))
    ok = vaso & dato
    if ok.sum() < 400:
        return dict(sin_foto=True)
    t = z[ok]; o = np.argsort(t); t = t[o]; n = len(t)
    zmin, zmax = float(t[0]), float(D['zFull'])
    res = {}
    zs = np.arange(zmin + 0.5, zmax - 0.25 + 1e-6, 0.25)
    if len(zs) < 4:
        return dict(sin_foto=True)
    idx = np.searchsorted(t, zs)
    tot = 0
    for nom, f in (('b', g), ('t', np.log1p(tex))):
        x = f[ok][o].astype(np.float64); cs = np.concatenate([[0.0], np.cumsum(x)]); var = x.var() + 1e-9; mu = x.mean()
        n0 = idx.astype(float); n1 = n - n0; val = (n0 >= max(150, 0.004 * n)) & (n1 >= max(150, 0.004 * n))
        m0 = cs[idx] / np.maximum(n0, 1); m1 = (cs[n] - cs[idx]) / np.maximum(n1, 1)
        eta = np.where(val, (n0 / n) * (n1 / n) * (m0 - m1) ** 2 / var, 0.0)
        res[nom] = (eta, m0, m1)
        tot = tot + eta
    k = int(np.argmax(tot)); zc = float(zs[k])
    # lo liso: textura baja (por debajo del percentil 20 de lo que queda por encima del corte)
    xt = tex[ok][o]; arriba = xt[idx[k]:]; abajo = xt[:idx[k]]
    um = np.percentile(arriba, 20) if len(arriba) > 50 else 0
    return dict(z=round(zc, 2), sep=round(float(tot[k]) / 2, 3), sep_b=round(float(res['b'][0][k]), 3), sep_t=round(float(res['t'][0][k]), 3),
                brillo_abajo=round(float(res['b'][1][k]), 1), brillo_arriba=round(float(res['b'][2][k]), 1),
                tex_abajo=round(float(np.median(abajo)), 2) if len(abajo) else None, tex_arriba=round(float(np.median(arriba)), 2) if len(arriba) else None,
                liso_abajo=round(float((abajo < um).mean()), 2) if len(abajo) else None,
                frac=round(float(idx[k]) / n, 3), zmin=round(zmin, 2), zFull=zmax, alto=round(zc - zmin, 1),
                zf=(D.get('vista') or {}).get('z') or (D.get('foto') or {}).get('cota'), zPozo=D.get('zPozo'),
                estim=round(float((fu[ok][o][:idx[k]] == 2).mean()), 2) if idx[k] else None)

if __name__ == '__main__':
    R = {}
    for ide, d in L:
        r = mide(d, capa); R[ide] = r
        if r is None: print(f"{ide:18s} sin {capa}"); continue
        if r.get('sin_foto'): print(f"{ide:18s} la foto no cubre"); continue
        print(f"{ide:18s} z={r['z']:8.2f} (+{r['alto']:5.1f} m sobre el cauce, {100*r['frac']:4.1f} % del vaso) sep={r['sep']:.3f} (b {r['sep_b']:.2f}, t {r['sep_t']:.2f}) brillo {r['brillo_abajo']:5.1f}/{r['brillo_arriba']:5.1f} tex {r['tex_abajo']}/{r['tex_arriba']} liso {r['liso_abajo']} zf={r['zf']} lleno={r['zFull']}")
    os.makedirs('/tmp/antes', exist_ok=True); json.dump(R, open(f'/tmp/antes/z_{capa}.json', 'w'), indent=1)
