"""Embalse con el relieve del IGN relleno casi hasta el lleno: cota del agua (IGN) de las escenas más altas, medida sobre la franja de láser
que queda entre el relleno y el lleno. Sirve para atar el desfase de cotas (`off`) cuando se conoce la cota oficial de algún día.
Uso: python3 p/nivel_alto.py <id> [pendiente máxima en %]"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import umbral as U, compone as C
from scipy import ndimage as nd
ide = sys.argv[1]; pmax = float(sys.argv[2]) if len(sys.argv) > 2 else 12.0; d0 = f"dat/{ide}/"
cfg = json.load(open(d0 + "marco.json")); e0, n1, W, H, cell = cfg["marco"]
zl_m = np.load(d0 + f"z{cell}.npy"); roi = np.load(d0 + "roi.npy"); agua_v, nivel_m = C.agua_de(d0, cell)
vmax = np.load(d0 + "vaso_max.npy")[roi]
zl = np.where(agua_v[roi] | ~vmax, np.nan, zl_m[roi]).astype(np.float32)
gy, gx = np.gradient(nd.gaussian_filter(np.where(np.isfinite(zl_m), zl_m, float(np.nanmedian(zl_m))).astype(np.float32), 1.5), cell)
pend = (np.hypot(gx, gy) * 100).astype(np.float32)[roi]
niv = float(np.nanmax(nivel_m[agua_v])); tope = float(cfg["nmn_oficial"]) + 2.0
z = np.where((pend < pmax) & (zl > niv + 0.15) & (zl < tope), zl, np.nan)
con = np.where(np.isfinite(z))[0]; o = con[np.argsort(z[con])]; zo = z[o]
print(f"relleno del IGN a {niv:.2f} m; franja de láser hasta {tope:.1f} m con pendiente < {pmax:g} %: {len(zo) * cell * cell / 1e4:.0f} ha")
for tipo in ("s2", "landsat"):
    f = d0 + f"mat_{tipo}.npz"
    if not os.path.exists(f):
        continue
    c = np.load(f, allow_pickle=True); m = int(c["m"])
    A = np.unpackbits(c["A"], axis=1)[:, :m].astype(bool); V = np.unpackbits(c["V"], axis=1)[:, :m].astype(bool); vs = c["vs"]; fs = list(c["fs"])
    for i in np.argsort(vs)[::-1][:int(sys.argv[3]) if len(sys.argv) > 3 else 14]:
        zz, fa, nm = U.nivel_escena(zo, o, A[i], V[i]); vis = V[i][o]
        a_, b_ = np.searchsorted(zo, zz - 0.5), np.searchsorted(zo, zz + 0.5)
        print(f"  {tipo:8s} {fs[i]}  {vs[i]:6.1f} hm3  cota {zz:7.2f}  fallo {fa:.3f}  mojadas {nm:5d}  vistas debajo {int(vis[:a_].sum()):5d}, cerca {int(vis[a_:b_].sum()):5d}, encima {int(vis[b_:].sum()):5d}")
