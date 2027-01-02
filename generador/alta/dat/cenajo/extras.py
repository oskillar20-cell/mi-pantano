"""Cenajo: lo puesto a mano. Escribe pois_extra y zonas_mascara en dat/cenajo/extras.json (lo lee monta_c.py).
El mapa 1:50.000 de primera edición y la foto del vuelo americano (1956-57) son los dos ANTERIORES al embalse (la presa se cerró a finales de 1960):
en la foto el Segura corre libre por todo el vaso y en el sitio de la presa solo se ven las obras. O sea, aquí todo lo que tapó el agua se ve en seco.
Cómo se ha hecho:
  - Símbolos rojos del mapa antiguo dentro del vaso (p/mtn_rojo.py: 15) y rótulos leídos en el mapa ampliado (p/zona.py ... mtn).
  - Cada sitio, buscado en la foto de 1956-57 a 1 m por punto o menos (/tmp/alc/p/sitio56.py y p/zona.py): lo que se ve en la foto lleva la posición
    de la foto; el mapa antiguo se va aquí de 30 a 100 m. Lo que solo sale en el mapa lo dice su texto.
  - El caserío de Alcantarilla es lo más grande: en la foto, una docena de naves y patios en unos 350 por 220 m. No he encontrado ninguna fuente que
    diga qué era (se buscó el 02-01-2027); el texto cuenta solo lo que se ve.
  - Puente de la Alcantarilla (carretera de Hellín): el mapa lo dibuja y en la foto el río pasa ahí una angostura; el puente no se distingue con
    seguridad y ninguna foto con el embalse bajo lo enseña (la más baja ahí, la de 2006, tiene el agua en la cota 396).
  - Porcentajes: del mapa montado (agua por debajo de cada cota), que casa con la curva del boletín a menos del 2 %.
  - Murcia: la parte murciana del marco sale de los límites de OpenStreetMap que baja prepara.py (vec/divisions_division_area.parquet, región ES-MC).
  - Estación de limpieza de El Cañar: coordenadas de la comunicación de la Comisaría de Aguas del Segura de 05-07-2022 (ETRS89 UTM 30: 597.573; 4.246.335).
Las posiciones van en celdas del marco (10 m). Las cotas del texto son las oficiales (las alturas del IGN menos 0,4 m).
Uso: python3 dat/cenajo/extras.py"""
import json, os, pickle, numpy as np

d0 = os.path.dirname(os.path.abspath(__file__)) + "/"
cfg = json.load(open(d0 + "marco.json")); e0, n1, W, H, cell = cfg["marco"]
A = json.load(open(d0 + "m/a.json")); T = np.load(d0 + "m/T.npy"); FU = np.load(d0 + "m/fuente.npy"); VASO = np.load(d0 + "m/vaso.npy")
CAP, ZF, OFF = 437.0, float(A["zFull"]), float(cfg["off"])
ZMIN = float(A["z_min"])                                   # agua del nivel más bajo visto por satélite, en alturas del IGN
Tv = T[VASO & np.isfinite(T) & (T <= ZF)].astype(np.float64)
zz = np.arange(np.floor(float(Tv.min())), ZF + 0.05, 0.1)
Vz = np.array([np.clip(z - Tv, 0, None).sum() for z in zz]) * cell * cell / 1e6          # hm3 del mapa por debajo de cada altura
SER = pickle.load(open(d0 + "../../bd/serie.pkl", "rb"))[("Segura", "Cenajo")]
SF = [s[0] for s in SER]; SV = np.array([float(s[2]) for s in SER])
MES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
def vol(z_ign): return float(np.interp(z_ign, zz, Vz, left=0.0))
def pct(z_ign):
    p = vol(z_ign) / CAP * 100; return f"{p:.0f}" if p >= 9.5 else f"{p:.1f}".replace(".", ",")
def co(z_ign, dec=0): return f"{z_ign + OFF:.{dec}f}".replace(".", ",")
def zt_(x, y, r=1):
    xi, yi = int(round(x)), int(round(y)); return float(np.median(T[yi - r:yi + r + 1, xi - r:xi + r + 1]))
def fu_(x, y): return int(FU[int(round(y)), int(round(x))])
def visto(z_ign):                                          # cuándo estuvo el agua por debajo de esa altura por última vez, según el boletín
    v = vol(z_ign); i = np.flatnonzero(SV <= v)
    if not len(i):
        return "El boletín (que empieza en 1988) no recoge ninguna semana con el agua tan baja."
    f = SF[int(i[-1])]; an = sorted({a[:4] for a, b in zip(SF, SV) if b <= v})
    s = f"Según el boletín, la última semana con el agua por debajo de ese nivel fue la del {int(f[8:10])} de {MES[int(f[5:7]) - 1]} de {f[:4]}"
    if len(an) <= 6:
        s += "; desde 1988 solo ha pasado en " + (an[0] if len(an) == 1 else ", ".join(an[:-1]) + " y " + an[-1])
    return s + "."
def fondo_(x, y):
    fu = fu_(x, y)
    return ("Es una hondura estimada, con un margen de varios metros, porque este fondo no se ha podido medir (va rayado en el mapa)." if fu == 2
            else "Fondo medido con las orillas de las imágenes de satélite (margen de unos 2 m)." if fu == 1
            else "Fondo medido con láser (unos 30 cm de margen).")
def hondo(z, x, y):
    return (f"Con el embalse lleno quedan encima unos {ZF - z:.0f} m de agua. Sale en seco cuando el embalse baja de la cota {co(z)}, hacia el {pct(z)} %. "
            + visto(z) + " " + fondo_(x, y))

MAPA = "el mapa 1:50.000 de antes del embalse"
Mapa = MAPA[0].upper() + MAPA[1:]
F56 = "la foto del vuelo americano (1956‑57), anterior al embalse"
F18 = "las fotos aéreas de 2018 y 2024, con el embalse al 17 % (cota 400)"
NOSE = "No sé qué queda en pie."
P = []
def pon(t, n, x, y, d, p=30, **k): P.append(dict(t=t, n=n, x=x, y=y, d=d, p=p, **k))

# ---------------------------------------------------------------- caserío de Alcantarilla
x, y = 990.0, 429.0; z = zt_(x, y, 3)
pon("edif", "Alcantarilla: el caserío, bajo el agua", x, y,
    f"Aquí estaba Alcantarilla, lo más grande de todo lo que tapó el embalse. {Mapa} lo rotula en negrita y dibuja casas, una ermita, un molino, una acequia y el "
    f"camino de Hellín. En {F56}, se ve entero: una docena de naves y edificios alargados con patios, en unos 350 por 220 m; el mayor tiene un patio o era "
    "de unos 90 por 60 m, y alrededor hay casas sueltas, eras y huertas. Por el tamaño parece una finca grande o una instalación con almacenes, no una aldea de "
    "casas pequeñas, pero no he encontrado ninguna fuente que diga qué era ni qué fue de su gente: no lo sé. "
    f"Lo que queda se ve en {F18}: el caserío entero en seco, con los cimientos de las naves, varias hileras largas de cuartos pequeños y, unos 50 m al "
    "noroeste de este punto, un edificio suelto de unos 15 por 10 m con las paredes todavía levantadas; cae justo donde el mapa antiguo dibuja la ermita. "
    + hondo(z, x, y) + " Posición tomada de las fotos.", 40)
x, y = 992.0, 409.5; z = zt_(x, y, 2)
pon("edif", "Molino de la Alcantarilla", x, y,
    f"{Mapa} rotula aquí el «Molino de la Alcantarilla», sobre la acequia que regaba la vega. En {F56}, se ve un grupo de edificios con su cerca pegado a la acequia "
    "(una fila de árboles que baja del noroeste) y, unos 60 m al oeste, otra casa con su era. Está unos 200 m al norte de las naves del caserío. "
    f"En {F18}, el molino seguía bajo el agua; de la casa de al lado se ven en seco los cimientos, en la punta de tierra que queda al oeste. "
    + hondo(z, x, y) + " Posición tomada de la foto de 1956‑57. No sé qué queda del molino.", 20)
x, y = 957.5, 388.5; z = zt_(x, y, 2)
pon("edif", "Casa de la Alcantarilla", x, y,
    f"Cortijo con su era, unos 500 m al noroeste del caserío de Alcantarilla. {Mapa} lo rotula «C.ª de la Alcantarilla». En {F56}, se ven los edificios, "
    f"de unos 50 por 50 m en total, y la era unos 50 m al oeste. En {F18}, el sitio está en seco y apenas se adivinan unas líneas de cimientos. "
    + hondo(z, x, y) + " Posición tomada de la foto de 1956‑57.", 20)

# ---------------------------------------------------------------- río arriba de Alcantarilla
x, y = 948.5, 330.0; z = zt_(x, y, 2)
pon("edif", "Casa del Vado", x, y,
    f"Cortijada de la orilla derecha. {Mapa} la rotula «Casa del Vado», junto al camino que cruzaba el Segura por un vado unos 500 m río abajo. En {F56}, "
    f"se ve una fila de edificios de unos 60 m de largo con tres eras al oeste. En {F18}, el sitio está en seco y no distingo restos. "
    + hondo(z, x, y) + " Posición tomada de la foto de 1956‑57.", 20)
x, y = 963.0, 281.0; z = zt_(x, y, 2)
pon("edif", "Presa de la Alcantarilla (azud de riego, según el mapa antiguo)", x, y,
    f"{Mapa} dibuja por aquí una presa de riego (un azud) que cruzaba el Segura, con el rótulo «Presa de la Alcantarilla». Por el nombre y por el sitio, de ella "
    f"debía de salir la acequia que regaba la vega y movía el molino de Alcantarilla, 1,3 km río abajo. En {F56}, el río pasa por aquí entre huertas, pero el muro "
    "no se distingue, y en las fotos de ahora el sitio está siempre bajo el agua. " + hondo(z, x, y)
    + " El sitio es aproximado: el mapa antiguo se va aquí más de 100 m respecto a la foto, así que el punto va en el río de la foto frente a donde lo dibuja el mapa; "
    "puede irse unos 100 m. No sé qué queda.", 100)
x, y = 800.0, 203.0; z = zt_(x, y, 1)
pon("edif", "Presa 2.ª de la Alcantarilla (azud de riego)", x, y,
    f"Otro azud del Segura, unos 2 km río arriba del anterior. {Mapa} lo rotula «Presa 2.ª de la Alcantarilla». En {F56}, se ve como una raya clara de unos 60 m "
    f"que cruza el río. En las fotos de 2006, 2018 y 2024, con el embalse entre el 12 y el 18 %, por aquí vuelve a correr el río y no distingo el muro: "
    "no sé si sigue entero. " + hondo(z, x, y) + " Posición tomada de la foto de 1956‑57.", 20)
x, y = 867.5, 167.0; z = zt_(x, y, 1); z1 = zt_(866.0, 161.0, 1); z2 = zt_(881.0, 152.5, 1)
pon("edif", "Cortijos de Aguacaliente (ruinas)", x, y,
    f"Tres cortijos de la orilla izquierda, junto al camino de Hellín. {Mapa} los rotula «Cortijos de Aguacaliente». En {F56}, se ven los tres, cada uno con su era: "
    f"este, otro unos 60 m al norte y otro unos 200 m al nordeste. En {F18}, se ven en seco los recintos de paredes de los dos primeros, de unos 25 por 20 m y "
    f"30 por 25 m. Son de lo menos hondo: este queda a {ZF - z:.0f} m con el embalse lleno y sale en seco por debajo de la cota {co(z)} (hacia el {pct(z)} %); "
    f"el del norte, a {ZF - z1:.0f} m, y el del nordeste, a {ZF - z2:.0f} m, que sale por debajo de la {co(z2)} (hacia el {pct(z2)} %). " + fondo_(x, y)
    + " Posición tomada de las fotos.", 15)

# ---------------------------------------------------------------- puente de la carretera de Hellín
x, y = 1126.0, 510.5; zr = float(np.min(T[505:516, 1121:1131])); zo = zt_(1128, 515, 2)
pon("puente", "Puente de la Alcantarilla (carretera vieja de Hellín)", x, y,
    f"{Mapa} dibuja aquí el «Puente de la Alcantarilla», por donde la carretera de Hellín cruzaba el Segura, con la «Casa del Puente» al lado. En {F56}, "
    "el río deja la vega por una angostura de roca de unos 20 m de ancho, y la carretera llega a ella por las dos orillas; el puente en sí no se distingue con seguridad. "
    f"El fondo de alrededor está entre las cotas {co(zr)} y {co(zo)}: con el embalse lleno hay encima de {ZF - zo:.0f} a {ZF - zr:.0f} m de agua. "
    "No sé si sigue en pie ni a qué altura queda el tablero: ninguna foto aérea lo enseña (la que tiene el embalse más bajo en este punto, la de 2006, "
    "tiene el agua en la cota 396 y lo tapa). Si baja mucho el embalse, cuidado al pasar por esta angostura. " + visto(zo)
    + " El sitio es el de la angostura de la foto; puede irse unos 40 m.", 40, siempre=True)
x, y = 1118.5, 520.3; z = zt_(x, y, 1)
pon("edif", "Casa del Puente (restos)", x, y,
    f"Casa de campo en el cerro que hay al suroeste del puente de la Alcantarilla. {Mapa} la rotula «Casa del Puente». En {F56}, se ve la casa, con caminos que "
    "salen hacia todos lados, y una era grande unos 50 m al este. En la foto de 2006, con el embalse al 12 % (cota 396), el cerro estaba en seco y en el sitio de "
    "la casa se ve un grupo de restos oscuros, de unos 25 m; no distingo paredes. " + hondo(z, x, y) + " Posición tomada de la foto de 2006.", 20)

# ---------------------------------------------------------------- presa de la Casa del Río, salinas y Casas del Río
x, y = 1155.0, 575.0; z = zt_(x, y, 1)
pon("edif", "Presa de la Casa del Río (azud de riego, según el mapa antiguo)", x, y,
    f"{Mapa} dibuja aquí otro azud, con el rótulo «Presa de la Casa del Río», en una curva muy cerrada del Segura. De él salía la acequia que regaba la vega de "
    f"las Casas del Río, 2,5 km río abajo. En {F56}, el río hace aquí la curva y tiene una playa grande de grava, pero el muro no se distingue con seguridad. "
    + hondo(z, x, y) + " El sitio es el del mapa, llevado al río de la foto; puede irse unos 50 m. " + NOSE, 50)
x, y = 1427.0, 527.0; z = zt_(x, y, 1); zc_ = float(np.min(T[528:546, 1424:1434]))
pon("edif", "Salinas del Salero (restos)", x, y,
    f"Unas salinas de interior, en la cabecera de una cala de la orilla izquierda. {Mapa} rotula aquí la «Casa del Salero», un «Almacén», la «Fábrica de Sal» y, "
    f"barranco abajo, los «Secaderos de Sal». En {F56}, se ven edificios en este punto y más abajo, en la ladera; las balsas de secar no las distingo con seguridad. "
    "En la foto de 2006, con el embalse al 12 % (cota 396), asoma aquí, al borde del agua, un recinto de paredes de unos 30 por 20 m; "
    f"lo demás seguía tapado (el fondo de la cala baja hasta la cota {co(zc_)}). " + hondo(z, x, y) + " Posición tomada de la foto de 2006.", 20)
x, y = 1389.0, 607.5; z = zt_(x, y, 2)
pon("edif", "Casas del Río", x, y,
    f"Cortijada grande en medio de la vega, en la orilla derecha. {Mapa} la rotula «Casas del Río» y dibuja al lado un «Molino harinero» y un «Vado». En {F56}, "
    "se ve un grupo de edificios de unos 80 por 80 m, con una nave larga, y unos 100 m al este, junto a un arroyo, más edificios (por el sitio, el molino). "
    "Alrededor, toda la vega estaba en cultivo, con huertos y una acequia por el sur. Es de lo más hondo que se conoce por nombre. "
    + hondo(z, x, y) + " Posición tomada de la foto. " + NOSE, 25)

# ---------------------------------------------------------------- acceso de El Cañar y estación de limpieza (mejillón cebra)
# La estación (UTM 597.573; 4.246.335: celda 909,3; 736,5) cae fuera del embalse, a 500 m del agua, y monta_c.py no pone marcas fuera del vaso: la marca
# va en la punta del brazo más cercano, por donde baja el camino del camping, y la estación se cuenta en su texto.
xe, ye = (597573 - e0) / cell, (n1 - 4246335) / cell; x, y = 960.0, 722.0
de = int(round(float(np.hypot(x - xe, y - ye)) * cell / 50.0)) * 50
def lejos(p):                                              # metros de este punto al agua con el embalse al p %
    from scipy import ndimage as nd
    z = float(np.interp(CAP * p / 100, Vz, zz)); M = VASO & (T < z); lab, n = nd.label(M, np.ones((3, 3)))
    M = lab == (int(np.argmax(nd.sum(M, lab, range(1, n + 1)))) + 1)
    return float(nd.distance_transform_edt(~M)[int(y), int(x)]) * cell
def km_(m): return f"{m / 1000:.1f}".replace(".", ",")
pon("edif", "Bajada de El Cañar: acceso al agua y estación de limpieza", x, y,
    "Por esta rambla baja al embalse el camino de El Cañar (Socovos). Desde julio de 2022, por el mejillón cebra, la Confederación del Segura tiene el Cenajo "
    "«en régimen de confinamiento»: solo se puede entrar y salir del agua por el acceso que hay «junto a la aldea de El Cañar», y al salir hay que limpiar la barca, "
    f"el pato o la piragua en la estación oficial, la del Camping y Casas Rurales «El Cañar», unos {de} m al oeste‑suroeste de este punto (UTM 597.573; 4.246.335). "
    "En los documentos de la Confederación que he leído no vienen las coordenadas del acceso: este es el brazo del embalse más cercano a la aldea y por él bajan las rodadas hasta el agua en las "
    "fotos aéreas, pero no he podido confirmar que sea el punto oficial. Con el embalse bajo el agua queda lejos de aquí: "
    f"a unos {lejos(75) / 100:.0f}00 m con el 75 %, a {km_(lejos(50))} km con el 50 % y a {km_(lejos(25))} km con el 25 %. "
    "No he encontrado las instrucciones de navegación de 2024 en adelante, y desde 2024 hay mejillones adultos en el embalse: "
    "pregunta a la Confederación antes de venir con embarcación.", 50, siempre=True)

E = {}
sal = d0 + "extras.json"
E["pois_extra"] = P
def murcia():                                              # parte murciana del marco (Moratalla), de los límites de OpenStreetMap que baja prepara.py (vec/)
    import pyarrow.parquet as pq, shapely, shapely.wkb, pyproj
    from skimage.draw import polygon as skpoly
    tr = pyproj.Transformer.from_crs(4326, 25830, always_xy=True)
    g = [shapely.wkb.loads(r["geometry"]) for r in pq.read_table(d0 + "vec/divisions_division_area.parquet").to_pylist() if r.get("subtype") == "region" and r.get("region") == "ES-MC"][0]
    caja = shapely.geometry.box(*pyproj.Transformer.from_crs(25830, 4326, always_xy=True).transform_bounds(e0, n1 - H * cell, e0 + W * cell, n1)).buffer(0.01)
    g = shapely.transform(g.intersection(caja), lambda q: np.column_stack(tr.transform(q[:, 0], q[:, 1]))); M = np.zeros((H, W), bool)
    for p in (g.geoms if g.geom_type == "MultiPolygon" else [g]):
        for k, an in enumerate([p.exterior] + list(p.interiors)):
            rr, cc = skpoly((n1 - np.array(an.xy[1])) / cell, (np.array(an.xy[0]) - e0) / cell, (H, W)); M[rr, cc] = k == 0
    return M
C = murcia(); np.save(d0 + "murcia.npy", C); lleno = VASO & (T <= ZF)
E["zonas_mascara"] = [dict(n="Región de Murcia (Moratalla): licencia y normas de pesca de Murcia", npy="murcia.npy", tipo=2, suave=45)]
json.dump(E, open(sal, "w"), ensure_ascii=False, indent=1)
print(sal, len(P), "marcas a mano; Murcia", int(round((lleno & C).sum() / 100)), "ha de", int(round(lleno.sum() / 100)), "; Albacete", int(round((lleno & ~C).sum() / 100)), "ha")
for q in P:
    xi, yi = int(round(q["x"])), int(round(q["y"]))
    print(f"  {q['t']:6s} {q['n'][:58]:58s} ({q['x']}, {q['y']}) T {T[yi, xi]:.1f} fu {int(FU[yi, xi])} vaso {bool(VASO[yi, xi])} | {len(q['d'])}")
