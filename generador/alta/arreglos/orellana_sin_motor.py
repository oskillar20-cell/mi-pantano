#!/usr/bin/env python3
"""Orellana: zona sin motor junto a la presa (resolución de 02-07-2024 de la Confederación del Guadiana, BOE-A-2024-14200,
que modifica el apartado 2.4 de la Parte V de la de 10-08-2020). Pinta la zona en naranja en zepa.png, la añade a las normas,
a la leyenda y a las marcas, y deja al día archivos.json, embalses.json y la entrada de EMBS. Se puede repetir.
Uso: python3 orellana_sin_motor.py [--escribe]"""
import sys, io, json, re
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
APP = "/home/user/mi-pantano"
sys.path.insert(0, APP + "/generador")
import brazos
p, d, v, b, Z, alt = brazos.lee(APP, "orellana")
W, H, c = d["W"], d["H"], d["cell"]
P = [(281470.97, 4319166.42), (281594.9, 4319029.4), (281614.99, 4318963.73), (281565.87, 4318261.54)]      # puntos 1 a 4 del BOE, ETRS89 huso 30
C = [((x - d["e0"]) / c, (d["n1"] - y) / c) for x, y in P]
vaso = (v == 0) | ((v < 4095) & (Z <= d["zFull"] + 0.01))
# barrera: líneas 1-2 y 3-4 (y el islote entre 2 y 3), alargadas 40 m por las puntas 1 y 4 para que toquen tierra
def alarga(a, o, m): 
    k = m / c / np.hypot(a[0] - o[0], a[1] - o[1]); return (a[0] + (a[0] - o[0]) * k, a[1] + (a[1] - o[1]) * k)
im = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(im)
dr.line([alarga(C[0], C[1], 40), C[1], C[2], alarga(C[3], C[2], 40)], fill=1, width=3)
muro = np.asarray(im) > 0
et, n = nd.label(vaso & ~muro)
k = et[int(d["presa"][1]), int(d["presa"][0])]; assert k > 0, "la presa no cae en el agua"
zona = (et == k)
zona = nd.binary_dilation(zona, iterations=2) & vaso & ((et == k) | muro)      # la propia raya, hasta la línea
ha = zona.sum() * c * c / 1e4
x1 = np.nonzero(zona.any(0))[0]; assert x1.max() < max(q[0] for q in C) + 6, "la zona se sale por las líneas"
print(f"zona sin motor: {ha:.0f} ha; de la columna {x1.min()} a la {x1.max()} (líneas en {min(q[0] for q in C):.0f}-{max(q[0] for q in C):.0f})")
z = np.array(Image.open(p + "zepa.png").convert("RGBA")); assert z.shape[:2] == (H, W)
rojo = (z[..., 3] > 0) & (z[..., 0] > 180) & (z[..., 1] < 80)
z[(z[..., 3] > 0) & ~rojo] = 0                                   # lo naranja de una pasada anterior
z[zona & ~rojo] = (240, 150, 0, 150)
s = io.BytesIO(); Image.fromarray(z).save(s, "PNG", optimize=True)
# --- normas
N = d["normas"]; nav = N["bloques"][0]; assert nav["t"].startswith("Navegación")
nav["p"] = [x for x in nav["p"] if "sin motor" not in x.lower()[:40] and "canal balizado" not in x and "cambios que la Confederación" not in x]
i = next(k for k, x in enumerate(nav["p"]) if x.startswith("El rojo lo he dibujado"))
nuevos = [
 "Zona sin motor, en naranja en el mapa (desde el 12 de julio de 2024): no se puede navegar con motor entre la presa y las dos líneas que cierran su ensenada apoyándose en el islote del medio (puntos del BOE: 1, X 281470,97, Y 4319166,42; 2, X 281594,9, Y 4319029,4; 3, X 281614,99, Y 4318963,73, y 4, X 281565,87, Y 4318261,54; ETRS89, huso 30). La resolución dice «con motor», sin distinguir eléctrico de explosión. A remo, a vela o en pato sin motor sí se puede. El motivo que da es la seguridad de los bañistas y de quienes van a remo o en hidropedal.",
 "Si metes la barca con motor por la zona recreativa de la margen izquierda (Campanario), hay que salir por el canal balizado, a 3 nudos (5,5 km/h) como mucho y por el camino más corto hasta la zona sin restricción.",
]
nav["p"][i + 1:i + 1] = nuevos
nav["p"].append("He repasado los cambios que la Confederación ha publicado después en el BOE (25‑04‑2023, 22‑05‑2024, 02‑07‑2024, 19‑11‑2024, 13‑07‑2026, 24‑08‑2026 y 05‑11‑2026): de Orellana solo trata el de 02‑07‑2024, que es el de la zona sin motor. El de 25‑03‑2026 no he podido abrirlo; por el que lo levanta en noviembre, trata del embalse de Montijo.")
nav["f"] = "Resolución de 10‑08‑2020 (BOE‑A‑2020‑9897), cambiada para Orellana por la de 02‑07‑2024 (BOE‑A‑2024‑14200)"
N["hoy"] = "remo, vela y motor; junto a la presa, sin motor"; N["rev"] = "28-12-2026"
Zo = d["zonas"]; Zo["boton"] = "Zonas sin navegar o sin motor"
Zo["leyenda"] = [x for x in Zo["leyenda"] if x[0] != "#f09600"] + [["#f09600", "Navegación sin motor (resolución de julio de 2024)"]]
Zo["ficha"]["3"] = "<p><b>Zona sin motor.</b> Desde julio de 2024 la Confederación del Guadiana no deja navegar con motor entre la presa y las líneas que marca el BOE (resolución de 02‑07‑2024), por la seguridad de los bañistas y de quienes van a remo o en hidropedal. A remo, a vela o en pato sin motor sí se puede. Con motor solo se sale por el canal balizado de la margen izquierda (Campanario), a 3 nudos como mucho.</p>"
d["pois"] = [q for q in d["pois"] if not q["n"].startswith("Límite de la zona sin motor")]
for nom, (a, o) in (("norte, entre los puntos 1 y 2 del BOE", (C[0], C[1])), ("sur, entre los puntos 3 y 4 del BOE", (C[2], C[3]))):
    x, y = (a[0] + o[0]) / 2, (a[1] + o[1]) / 2; ix, iy = int(x), int(y)
    zz = None if not np.isfinite(Z[iy, ix]) else round(float(Z[iy, ix]), 1)
    d["pois"].append(dict(t="conf", n="Límite de la zona sin motor (línea " + nom.split(",")[0] + ")", x=round(x, 1), y=round(y, 1),
        d="De esta línea hacia la presa no se puede navegar con motor (Confederación del Guadiana, resolución de 02‑07‑2024). A remo, a vela o en pato sin motor sí. Es la línea " + nom + ".",
        p=20, z=zz, st="ok" if zz is not None else "hondo", f=1 if b[iy, ix] == 1 else 0))
    print("marca", d["pois"][-1]["n"], d["pois"][-1]["x"], d["pois"][-1]["y"], zz, d["pois"][-1]["st"])
if "--escribe" in sys.argv:
    ver = brazos.escribe(p, d, {"zepa.png": s.getvalue()})
    a = json.load(open(p + "archivos.json")); E = json.load(open(APP + "/embalses.json"))
    E["e"]["orellana"]["v"] = ver; E["e"]["orellana"]["mb"] = round(sum(a["t"]) / 1e6, 1)
    open(APP + "/embalses.json", "w", encoding="utf-8").write(json.dumps(E, ensure_ascii=False, separators=(",", ":")))
    t = open(APP + "/index.html", encoding="utf-8").read()
    m = re.search(r'(\{id:"orellana",[^\n]*?nv:")[^"]*(")', t); assert m
    t = t[:m.start()] + m.group(1) + "remo, vela y motor; una cola cerrada y, junto a la presa, sin motor" + m.group(2) + t[m.end():]
    open(APP + "/index.html", "w", encoding="utf-8").write(t)
    print("escrito; v", ver, "mb", E["e"]["orellana"]["mb"])
else:
    Image.fromarray(z).crop((150, 1600, 520, 1850)).resize((1110, 750), Image.NEAREST).save("/tmp/ver/orellana_zepa.png"); print("sin escribir (previo en /tmp/ver/orellana_zepa.png)")
