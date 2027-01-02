"""Comprueba el paquete de un embalse tal como lo va a leer la app. Uso: python3 p/val_nuevo.py <id> [<id>…] [--raiz /ruta/del/repo]
Mira: tamaños y huellas de archivos.json; que la cota del fondo quepa en la escala de fondo.png (sin recortes por arriba ni por abajo);
que el agua crezca con el nivel y que el volumen que sale del mapa a cada cota coincida con el de la curva; y que marcas, líneas y presa caigan dentro del marco.
Sale con código 1 si algo falla."""
import sys, os, json, hashlib, numpy as np
from PIL import Image

args = sys.argv[1:]; raiz = "/home/user/hondo-datos-1"
if "--raiz" in args:
    k = args.index("--raiz"); raiz = args[k + 1]; del args[k:k + 2]
total = 0
for ide in args:
    p = f"{raiz}/e/{ide}/"; mal = []; avi = []
    if not os.path.exists(p + "datos.json"):
        print(ide, "MAL: no existe", p); total += 1; continue
    D = json.load(open(p + "datos.json")); a = json.load(open(p + "archivos.json"))
    for L, t, h in (("archivos", "t", "h"), ("extra", "te", "he")):
        for x, tt, hh in zip(a.get(L, []), a.get(t, []), a.get(h, [])):
            if not os.path.exists(p + x):
                mal.append(f"falta {x}"); continue
            c = open(p + x, "rb").read()
            if len(c) != tt or hashlib.sha1(c).hexdigest()[:8] != hh:
                mal.append(f"tamaño o huella de {x}")
    f = np.asarray(Image.open(p + "fondo.png").convert("RGB")).astype(int); v = f[..., 0] << 8 | f[..., 1]; b = f[..., 2]
    H, W = v.shape; cell = D["cell"]; ha = cell * cell / 1e4
    if (W, H) != (D["W"], D["H"]):
        mal.append(f"fondo.png mide {W}x{H} y datos.json dice {D['W']}x{D['H']}")
    dentro = v < 4095; z = D["zBase"] + v / D["zEsc"]; tope = D["zBase"] + 4094 / D["zEsc"]
    if tope < D["zFull"] + 1:
        mal.append(f"la escala solo llega a {tope:.1f} m y el lleno está a {D['zFull']:.1f} m")
    arr = int((dentro & (v >= 4094)).sum()); aba = int((dentro & (v == 1)).sum()); sin = int((v == 0).sum())
    if arr * ha > 1:
        mal.append(f"{arr * ha:.0f} ha con la cota recortada por arriba ({tope:.1f} m)")
    if aba * ha > 1:
        mal.append(f"{aba * ha:.0f} ha con la cota recortada por abajo ({D['zBase']} m)")
    if sin:
        avi.append(f"{sin * ha:.0f} ha sin cota (valor 0)")
    zz = np.sort(z[dentro & (v > 0)]); cs = np.concatenate([[0], np.cumsum(zz)])
    def mapa(c):                                             # superficie (ha) y volumen (hm3) del mapa con el agua a la cota c
        n = int(np.searchsorted(zz, c)); return n * ha, (n * c - cs[n]) * cell * cell / 1e6
    Vc, Zc = np.array(D["curve"]["V"], float), np.array(D["curve"]["z"], float)
    if (np.diff(Vc) <= 0).any() or (np.diff(Zc) < 0).any():
        mal.append("la curva de volumen no crece")
    if abs(Vc[-1] - D["cap"]) > 0.5 or abs(Zc[-1] - D["zFull"]) > 0.05:
        mal.append(f"la curva acaba en {Vc[-1]} hm3 a {Zc[-1]} m y el lleno es {D['cap']} hm3 a {D['zFull']} m")
    if Zc[0] > D["zPozo"] + 0.05:
        mal.append(f"la curva empieza en {Zc[0]} m, por encima de zPozo ({D['zPozo']})")
    if Vc[0] > 0.07 * D["cap"]:
        mal.append(f"la curva empieza en el {Vc[0] / D['cap'] * 100:.1f} % y la barra de nivel de la app baja hasta el 7 %")
    # Sin tabla oficial, la curva sigue a las imágenes. Si el volumen del boletín crece más despacio (o más deprisa) que el del relieve del láser
    # (hipso.pend, lo mide fondo.py con las orillas que caen sobre el láser), el mapa guarda más (o menos) agua que la curva desde el volumen
    # del día del vuelo (hipso.v0) hacia arriba: esa parte es esperada, está dicha en la ficha, y lo que se vigila es lo que se aparta de ella.
    pend = float((D.get("hipso") or {}).get("pend") or 1.0); v0 = float((D.get("hipso") or {}).get("v0") or 0.0)
    fil = []; ant = -1; peor = 0
    for pct in (10, 20, 30, 40, 50, 60, 70, 80, 90, 100):
        vq = pct / 100 * D["cap"]
        if vq < Vc[0] * 0.999:
            continue
        esp = (1 / pend - 1) * max(0.0, vq - v0) / D["cap"] * 100
        c = float(np.interp(vq, Vc, Zc)); s, vm = mapa(c); dif = (vm - vq) / D["cap"] * 100; peor = max(peor, abs(dif - esp))
        fil.append(f"{pct}%: {c:.1f} m, {s:.0f} ha, mapa {vm:.0f} hm3 ({dif:+.1f} % de la capacidad" + (f"; esperado {esp:+.1f} por la pendiente del boletín" if abs(esp) >= 0.05 else "") + ")")
        if pct == 100 and abs(esp) >= 1:
            avi.append(f"a lleno el mapa guarda un {dif:+.1f} % respecto a la capacidad oficial; {esp:+.1f} % se espera porque el boletín crece {abs(1 - pend) * 100:.0f} % más {'despacio' if pend < 1 else 'deprisa'} que el relieve (dicho en la ficha)")
        if s <= ant * 1.005:
            mal.append(f"el agua no crece al pasar al {pct} % ({ant:.0f} → {s:.0f} ha)")
        ant = s
    que = "del de la curva" if pend == 1 else "de lo esperado"
    # hipso.dicho: la orilla no se ha repartido como la tabla oficial, a sabiendas y con el porqué escrito en marco.json (orilla_oficial_por) y en la ficha:
    # hasta un 8 % de la capacidad se avisa y no se da por fallo
    dicho = (D.get("hipso") or {}).get("dicho")
    if peor > (8 if dicho else 4):
        mal.append(f"el volumen del mapa se aparta hasta un {peor:.1f} % de la capacidad {que}")
    elif peor > 2:
        avi.append(f"el volumen del mapa se aparta hasta un {peor:.1f} % de la capacidad {que}" + (f"; sabido y dicho en la ficha: {dicho}" if dicho else ""))
    s100, _ = mapa(D["zFull"])
    for nom, q in (("presa", [dict(x=D["presa"][0], y=D["presa"][1], n="presa")]), ("marca", D.get("pois", [])), ("nombre", D.get("nombres", []))):
        fu = [o.get("n", "") for o in q if not (-50 <= o["x"] <= W + 50 and -50 <= o["y"] <= H + 50)]
        if fu:
            mal.append(f"{len(fu)} {nom}(s) fuera del marco: {fu[:3]}")
    # marcas sumergidas: tienen que caer en el vaso o a menos de 3 celdas de él
    from scipy import ndimage as nd
    cerca = nd.binary_dilation(dentro, iterations=3)
    lejos = [o.get("n", "") for o in D.get("pois", []) if o.get("st") in ("ok", "hondo") and 0 <= int(o["y"]) < H and 0 <= int(o["x"]) < W and not cerca[int(o["y"]), int(o["x"])]]
    if lejos:
        mal.append(f"{len(lejos)} marcas con cota de fondo fuera del vaso: {lejos[:4]}")
    px, py = int(D["presa"][0]), int(D["presa"][1])
    if not cerca[max(0, py - 12):py + 13, max(0, px - 12):px + 13].any():
        mal.append("la presa no toca el vaso")
    fu3 = {int(k): int(((b == k) & dentro).sum() * ha) for k in (0, 1, 2)}
    print(f"{ide}: {'MAL' if mal else 'ok'}  escala {D['zBase']} m + n/{D['zEsc']} (tope {tope:.1f} m), lleno {D['zFull']:.2f} m, {s100:.0f} ha llenas; láser {fu3[0]} ha, satélite {fu3[1]}, estimado {fu3[2]}")
    for x in fil:
        print("     ", x)
    for x in avi:
        print("   aviso:", x)
    for x in mal:
        print("   MAL:", x)
    total += bool(mal)
sys.exit(1 if total else 0)
