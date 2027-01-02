"""Yesa: lo puesto a mano. Escribe pois_extra, pois_cambia y zonas_mascara en dat/yesa/extras.json (lo lee monta_c.py).
La foto del vuelo americano (1956-57) es de antes de llenarse el embalse (la presa se inauguró en 1959): enseña el valle del Aragón con los baños de Tiermas
en pie, la carretera vieja y los caseríos de la vega.
Cómo se ha hecho:
  - Símbolos rojos del mapa 1:50.000 antiguo dentro del vaso (p/mtn_rojo.py: 152, en 67 grupos; la mayoría, trozos de carretera y puntos sueltos). Los cuatro
    grupos mayores se han mirado contra la foto de 1956-57 (p/sitio56.py) y contra la foto de 2021 (p/anios.py).
  - Foto de 2021: la más baja de las recientes. cota_foto.py no le saca la orilla (agua turquesa y clara); medida por color con p/cota_color.py: agua a 469,75 m
    (acierto del 95 %), el 35,5 %; el boletín da 159 hm3 entre el 17 y el 24 de agosto de 2021.
  - Baños de Tiermas: OpenStreetMap marca el manantial («Antiguo Balneario», hot_spring) en la celda (697; 203). En la foto de 2021 hay un rectángulo blanco de
    unos 10 m en (697,5; 204,7), justo en la orilla, dentro de la planta del balneario de la foto de 1956: el vaso de la poza termal.
  - Casas de Eso: así rotula el mapa antiguo el caserío de la orilla sur. En la foto de 2021 la orilla pasa por medio y se ven las plantas de los edificios.
  - Puente viejo de Tiermas sobre el Aragón: p/puente_s2.py sobre su línea, (700,5; 218) a (696,5; 232). En las cuatro imágenes con el embalse al 12 %
    (octubre de 2022 y de 2026) la línea sale más oscura que sus lados: el río cruza por ahí y no se ve tablero. No se marca como puente en pie.
  - Ermitas de San Juan de Maltray y de Santiago (Ruesta): fuera del vaso actual (suelo a 513 y 516 m, con el lleno a 488,6). No se marcan.
  - Navarra: la parte navarra del marco (Yesa) sale de los límites de OpenStreetMap que baja prepara.py (vec/divisions_division_area.parquet, región ES-NC).
  - Porcentajes: de la curva de volumen de la app (fondo_sat.npz, como monta_d.py).
Las posiciones van en celdas del marco (10 m). Las cotas del texto son las oficiales, que aquí coinciden con las alturas del IGN (desfase 0).
Uso: python3 dat/yesa/extras.py"""
import json, os, pickle, numpy as np

d0 = os.path.dirname(os.path.abspath(__file__)) + "/"
cfg = json.load(open(d0 + "marco.json")); e0, n1, W, H, cell = cfg["marco"]
A = json.load(open(d0 + "m/a.json")); T = np.load(d0 + "m/T.npy"); FU = np.load(d0 + "m/fuente.npy"); VASO = np.load(d0 + "m/vaso.npy")
CAP, ZF, OFF = 447.0, float(A["zFull"]), float(cfg.get("off", 0.0))
S = np.load(d0 + "fondo_sat.npz"); vt, zt = S["vt"].astype(float), S["zt"].astype(float)
Vc = np.linspace(float(vt[0]), CAP, 601); zc = np.maximum.accumulate(np.interp(Vc, vt, zt)); zc[-1] = ZF      # la curva de la app: volumen -> altura del IGN
SER = pickle.load(open(d0 + "../../bd/serie.pkl", "rb"))[("Ebro", "Yesa")]
SF = [s[0] for s in SER]; SV = np.array([float(s[2]) for s in SER])
MES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
def vol(z_ign): return float(np.interp(z_ign, zc, Vc))
def pct(z_ign): return f"{vol(z_ign) / CAP * 100:.0f}"
def co(z_ign, dec=0): return f"{z_ign + OFF:.{dec}f}".replace(".", ",")
def tz(x, y): return float(T[int(y), int(x)])              # la celda, como la toma monta_c.py
def caja(x0, y0, x1, y1):                                  # cotas del suelo medido dentro del vaso en una caja de celdas
    t = T[y0:y1 + 1, x0:x1 + 1]; m = VASO[y0:y1 + 1, x0:x1 + 1] & (t <= ZF); return float(np.percentile(t[m], 5)), float(np.percentile(t[m], 95))
def fu_(x, y): return int(FU[int(y), int(x)])
def visto(z_ign):                                          # cuándo estuvo el agua por debajo de esa altura por última vez, según el boletín
    v = vol(z_ign); i = np.flatnonzero(SV <= v)
    if not len(i):
        return "El boletín (que empieza en 1988) no recoge ninguna semana con el agua tan baja."
    f = SF[int(i[-1])]; an = sorted({a[:4] for a, b in zip(SF, SV) if b <= v}); n = len(i)
    s = f"Según el boletín, la última semana con el agua por debajo de ese nivel fue la del {int(f[8:10])} de {MES[int(f[5:7]) - 1]} de {f[:4]}"
    if len(an) <= 6:
        s += "; desde 1988 solo ha pasado en " + (an[0] if len(an) == 1 else ", ".join(an[:-1]) + " y " + an[-1])
    else:
        s += f"; desde 1988 ha pasado en {len(an)} años distintos, una de cada {len(SV) / n:.0f} semanas".replace("una de cada 1 semanas", "casi todas las semanas")
    return s + "."
def fondo_(x, y):
    fu = fu_(x, y)
    return ("Es una hondura estimada, con un margen de varios metros, porque este fondo no se ha podido medir (va rayado en el mapa)." if fu == 2
            else "Fondo medido con las orillas de las imágenes de satélite (margen de unos 2 m)." if fu == 1
            else "Fondo medido con láser (unos 30 cm de margen).")

Z21 = 469.75; P21 = pct(Z21)                                # foto de 2021, medida por color (p/cota_color.py)
F56 = "la foto del vuelo americano (1956‑57), de antes de llenarse el embalse"
F21 = f"la foto aérea de 2021, hecha con el embalse al {P21} % (cota {co(Z21)})"
MAPA = "el mapa 1:50.000 de antes del embalse"
NOSE = "No sé qué queda en pie: no tengo ninguna foto con el embalse tan bajo."
P = []
def pon(t, n, x, y, d, p=30, **k): P.append(dict(t=t, n=n, x=x, y=y, d=d, p=p, **k))

# ---------------------------------------------------------------- baños de Tiermas
x, y = 697.5, 204.7; z = tz(x, y)
pon("edif", "Baños de Tiermas: poza termal y ruinas del balneario", x, y,
    f"Aquí estaba el balneario de Tiermas, de aguas sulfurosas: en {F56}, se ve entero, un edificio grande con patio junto a la carretera vieja. El manantial "
    "sigue brotando bajo el embalse, a unos 40 grados según las crónicas, y cuando el agua baja queda al aire una poza donde la gente se baña. "
    f"En {F21}, la poza se ve justo en la orilla, con el agua lamiéndola: un rectángulo de unos 10 m, blanquecino. Su borde queda, por tanto, hacia la cota "
    f"469,5, y el suelo de alrededor, según el mapa, hacia la {co(z)}: empieza a asomar con el embalse hacia el {pct(469.5)} % y queda en seco hacia el {pct(z - 0.5)} %, "
    "que es lo que dicen las crónicas (que se puede usar con el embalse por debajo del 29 %). Pasa casi todos los años, de final de verano a entrado el otoño. "
    f"{visto(z - 0.5)} "
    "De lo demás del balneario no distingo nada en pie en esa foto; aun así, con el agua a esa cota es un bajo de obra: entra despacio. "
    "Se llega desde la N‑240, que pasa por encima y tiene sitio para dejar el coche, bajando a pie. No he encontrado ninguna norma que regule el baño en la poza. "
    + fondo_(x, y), 10, za=469.5, zam=1.0)

x, y = 716.0, 219.0; a, b = caja(702, 206, 745, 228)
pon("edif", "Los Baños: caserío del balneario (solares)", x, y,
    f"Al sureste del balneario, a los dos lados de la carretera vieja, estaba el caserío de los Baños de Tiermas: en {F56}, se cuentan varias decenas de "
    f"construcciones, y {MAPA} lo dibuja igual, con su puente sobre el Aragón. El suelo va de la cota {co(a)} a la {co(b)}: las casas de arriba asoman en cuanto el "
    f"embalse baja del {pct(b)} % y las de abajo no salen hasta el {pct(a)} %. En {F21}, la parte alta está en seco y no se ve nada en pie: solares y bancales "
    "lavados. Del puente viejo sobre el Aragón, al sur del caserío, no se ve el tablero en las imágenes de satélite de octubre de 2022 y de 2026, con el embalse "
    "al 12 %: el río cruza por su sitio. " + fondo_(x, y), 60)

# ---------------------------------------------------------------- Casas de Eso (orilla sur)
x, y = 661.5, 343.0; a, b = caja(655, 333, 668, 354)
pon("edif", "Casas de Eso: caserío en ruinas (muros a ras de agua)", x, y,
    f"Caserío de la orilla sur, frente a los baños; {MAPA} lo rotula «Casas de Eso (Caserío)». En {F56}, es una docena de casas y corrales con sus eras. "
    f"Quedan los muros: en {F21}, la orilla pasaba por medio del caserío y se ven las plantas de al menos seis edificios, con sus habitaciones, unos en seco "
    f"y otros dentro del agua, a ras de superficie. El suelo está entre las cotas {co(a)} y {co(b)}, así que el caserío empieza a asomar con el embalse hacia el "
    f"{pct(b)} % y queda entero en seco por debajo del {pct(a)} %. Entre esos niveles es un bajo de piedra, peligroso para la barca y buen sitio de pesca. "
    "No sé cuánto levantan los muros: en la foto parecen bajos. " + visto(b) + " " + fondo_(x, y) + " Posición tomada de la foto de 2021.", 60)

# La casa en ruinas de La Rambla (682,5; 374), 350 m al sureste, NO se marca: el láser da su altozano a 487,8 m, a menos de un metro del lleno; es orilla.

# ---------------------------------------------------------------- casas de la carretera vieja (sin foto que las enseñe en seco)
x, y = 566.0, 207.5; a, b = caja(552, 186, 592, 212)
pon("edif", "Casas y corrales de la carretera vieja (oeste de Tiermas)", x, y,
    f"Unos 1.300 m al oeste de los baños, {MAPA} dibuja una quincena de construcciones sueltas a los dos lados de un arroyo, y {F56}, enseña varias: una casa "
    f"grande con corrales pegada a la carretera vieja y otras más arriba, entre huertos. Suelo entre las cotas {co(a)} y {co(b)}: las de arriba asoman por debajo "
    f"del {pct(b)} % y las de abajo, solo con el embalse hacia el {pct(a)} %. En {F21}, todo esto estaba bajo el agua, salvo un islote que asomaba "
    "150 m al norte. " + NOSE + " " + fondo_(x, y), 60)

x, y = 451.0, 259.0; z = tz(x, y)
pon("edif", "Casa de la carretera vieja, junto a un arroyo", x, y,
    f"En {F56}, se ve una casa con corral pegada a la carretera vieja de Pamplona a Jaca, donde esta cruzaba un arroyo; {MAPA} dibuja aquí dos edificios. "
    f"Suelo hacia la cota {co(z)}: solo sale con el embalse por debajo del {pct(z)} %. " + visto(z) + " " + NOSE + " " + fondo_(x, y), 40)

# ---------------------------------------------------------------- marcas automáticas (puentes y embarcaderos de OpenStreetMap) con texto propio
SERV = "Puente de la carretera, en servicio, sobre un entrante del embalse. La cota es la del fondo bajo el puente, no la del tablero."
CAMBIA = [dict(t="puente", x=px, y=py, d=SERV) for px, py in
          ((302.1, 166.8), (316.0, 167.1), (381.4, 194.4), (486.3, 193.9), (568.0, 151.8), (171.4, 97.0), (230.4, 146.3), (699.0, 180.2), (847.1, 242.1),
           (1121.8, 196.3), (1319.3, 176.9))]
CAMBIA += [
    dict(t="edif", x=396.0, y=215.2, n="Embarcadero y fondeadero de la orilla norte",
         d="Punta con camino desde la carretera, explanada para aparcar y bajada hasta el agua. En las fotos aéreas de 2021 (embalse al 36 %) y de 2024 (hacia el 60 %) "
           "hay una docena de barcas fondeadas al este de la punta. OpenStreetMap lo marca como embarcadero; no he encontrado quién lo lleva ni si es de uso público."),
    dict(t="edif", x=282.4, y=174.9, n="Rampa de botadura (parte navarra)",
         d="Rampa de hormigón de unos 30 m que baja hasta el agua, con camino desde la carretera y sitio para aparcar. En la foto aérea de 2021, con el embalse al 36 %, "
           "la rampa llegaba justo hasta la orilla; por debajo de ese nivel se queda corta. Está en la parte navarra del embalse, a unos 2 km de la presa. "
           "OpenStreetMap la marca como embarcadero; no he encontrado quién la lleva ni si es de uso público."),
]

E = {}
sal = d0 + "extras.json"
E["pois_extra"] = P; E["pois_cambia"] = CAMBIA
def navarra():                                             # parte navarra del marco (Yesa), de los límites de OpenStreetMap que baja prepara.py (vec/)
    import pyarrow.parquet as pq, shapely, shapely.wkb, pyproj
    from skimage.draw import polygon as skpoly
    tr = pyproj.Transformer.from_crs(4326, 25830, always_xy=True)
    g = [shapely.wkb.loads(r["geometry"]) for r in pq.read_table(d0 + "vec/divisions_division_area.parquet").to_pylist() if r.get("subtype") == "region" and r.get("region") == "ES-NC"][0]
    cj = shapely.geometry.box(*pyproj.Transformer.from_crs(25830, 4326, always_xy=True).transform_bounds(e0, n1 - H * cell, e0 + W * cell, n1)).buffer(0.01)
    g = shapely.transform(g.intersection(cj), lambda q: np.column_stack(tr.transform(q[:, 0], q[:, 1]))); M = np.zeros((H, W), bool)
    for p in (g.geoms if g.geom_type == "MultiPolygon" else [g]):
        for k, an in enumerate([p.exterior] + list(p.interiors)):
            rr, cc = skpoly((n1 - np.array(an.xy[1])) / cell, (np.array(an.xy[0]) - e0) / cell, (H, W)); M[rr, cc] = k == 0
    return M
C = navarra(); np.save(d0 + "navarra.npy", C); lleno = VASO & (T <= ZF)
E["zonas_mascara"] = [dict(n="Navarra (Yesa): licencia y normas de pesca de Navarra", npy="navarra.npy", tipo=2, suave=95)]   # mancha pequeña (84 ha): más marcada que en el Ebro (45) para que se vea bien dónde cambia la norma
json.dump(E, open(sal, "w"), ensure_ascii=False, indent=1)
print(sal, len(P), "marcas a mano;", len(CAMBIA), "cambios; foto de 2021 al", P21, "%; Navarra", int(round((lleno & C).sum() / 100)), "ha de", int(round(lleno.sum() / 100)))
for q in P:
    xi, yi = int(q["x"]), int(q["y"])
    print(f"  {q['t']:6s} {q['n'][:62]:62s} ({q['x']}, {q['y']}) T {T[yi, xi]:.1f} fu {int(FU[yi, xi])} vaso {bool(VASO[yi, xi])} | {len(q['d'])}")
