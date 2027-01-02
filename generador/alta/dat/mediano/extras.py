"""Mediano: lo puesto a mano. Escribe pois_extra y pois_cambia en dat/mediano/extras.json (lo lee monta_c.py).
La foto del vuelo americano (1956-57) enseña la presa ya levantada y el valle todavía sin embalsar, con el pueblo de Mediano entero.
Cómo se ha hecho:
  - Símbolos rojos del mapa 1:50.000 antiguo dentro del vaso (p/mtn_rojo.py: 152, en 83 grupos), mirados todos contra la foto de 1956-57 con p/mtn_hoja.py:
    casi todo es la carretera vieja (kilómetros 34 a 43), caminos y lindes. Lo único hundido con casas es el pueblo de Mediano; Plampalacios queda en la orilla.
  - Cada sitio, mirado en las fotos con el embalse bajo (p/anios.py): PNOA2006 (la orilla casa con la cota 492 del IGN, el 15 %; boletín de esas semanas, 12 %) y PNOA2021 (cota 500 a 502).
    La cota del agua de esas dos fotos no la saca cota_foto.py (agua turbia y clara): está medida por color (azul menos rojo > 12) contra el relieve montado.
  - Torre de la iglesia: /tmp/alc/p/punto_s2.py (copiado a generador/alta/p/) mira el infrarrojo de Sentinel-2 en el punto de la torre y en el agua de alrededor.
    De las 79 imágenes de 2016 a 2026 con el embalse por encima de 150 hm3 (la iglesia rodeada de agua), la torre sale en 78 como un punto brillante en el mismo sitio
    (la otra, del 16-10-2025, está negra en toda la zona); entre ellas, las 17 con más del 87 % (la más alta, 20-05-2020, 431,9 hm3, el 99,3 %, cota 527,7).
    O sea: asoma siempre. Su altura no la he encontrado en ninguna fuente (buscado el 02-01-2027), así que la marca NO lleva «za».
  - Nave de la iglesia: con el embalse por debajo de la cota 511,7 la señal de Sentinel-2 en ese punto se dobla (asoma el tejado) y por encima de la 512,5 queda
    solo la torre. Casa con las fotos: en la de 2012 (cota 510) asoman tejado y torre; en la de 2018 (cota 516), solo la torre.
  - Puentes de la carretera vieja: p/puente_s2.py (a qué nivel deja de verse la obra sobre el agua). El de la entrada del pueblo (barranco de San Clemente, 70 m):
    se ve hasta la cota 502,3 y no por encima de la 503,8. El terraplén con puente del mismo barranco, 800 m al oeste: se ve como una raya sobre el agua de la
    cota 507 a la 515,9 y no a la 516,6 (¡sobresale del relieve del mapa, que ahí va de 506 a 513!). El del barranco de Morillo (30 m): hasta la 505 o 506.
    Los dos primeros los trae OpenStreetMap (van como pois_cambia); el de Morillo no.
  - El «puente» que OpenStreetMap dibuja pegado a la presa es el paso de la coronación sobre el aliviadero: se le cambia el nombre.
  - Porcentajes: de la curva de volumen de la app (fondo_sat.npz, como monta_d.py). No vale sumar las celdas del mapa: el fondo estimado guarda 15 hm3 menos que el boletín.
Las posiciones van en celdas del marco (10 m). Las cotas del texto son las oficiales (las alturas del IGN más 0,7 m).
Uso: python3 dat/mediano/extras.py"""
import json, os, pickle, numpy as np

d0 = os.path.dirname(os.path.abspath(__file__)) + "/"
cfg = json.load(open(d0 + "marco.json")); e0, n1, W, H, cell = cfg["marco"]
A = json.load(open(d0 + "m/a.json")); T = np.load(d0 + "m/T.npy"); FU = np.load(d0 + "m/fuente.npy"); VASO = np.load(d0 + "m/vaso.npy")
CAP, ZF, OFF = 435.0, float(A["zFull"]), float(cfg["off"])
S = np.load(d0 + "fondo_sat.npz"); vt, zt = S["vt"].astype(float), S["zt"].astype(float)
Vc = np.linspace(float(vt[0]), CAP, 601); zc = np.maximum.accumulate(np.interp(Vc, vt, zt)); zc[-1] = ZF      # la curva de la app: volumen -> altura del IGN
SER = pickle.load(open(d0 + "../../bd/serie.pkl", "rb"))[("Ebro", "Mediano")]
SF = [s[0] for s in SER]; SV = np.array([float(s[2]) for s in SER])
MES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
def vol(z_ign): return float(np.interp(z_ign, zc, Vc))
def pct(z_ign): return f"{vol(z_ign) / CAP * 100:.0f}"
def co(z_ign, dec=0): return f"{z_ign + OFF:.{dec}f}".replace(".", ",")
def zt_(x, y, r=1):
    xi, yi = int(round(x)), int(round(y)); return float(np.median(T[yi - r:yi + r + 1, xi - r:xi + r + 1]))
def fu_(x, y): return int(FU[int(round(y)), int(round(x))])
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

P21 = pct(500.25)                                           # foto de 2021: agua entre 499,4 y 501,1 m del IGN, medida por color
F56 = "la foto del vuelo americano (1956‑57), con la presa ya levantada y el valle todavía sin embalsar"
F06 = "2006 (embalse entre el 12 y el 15 %)"
F21 = f"2021 (al {P21} %)"
S2 = "las imágenes del satélite Sentinel‑2 de 2016 a 2026"
P = []
def pon(t, n, x, y, d, p=30, **k): P.append(dict(t=t, n=n, x=x, y=y, d=d, p=p, **k))

# ---------------------------------------------------------------- iglesia del pueblo viejo: torre y nave
x, y = 709.1, 1192.4; z = zt_(x, y, 1)
pon("edif", "Torre de la iglesia de Mediano (asoma siempre)", x, y,
    "Ojo: las cifras de arriba son las del suelo al pie de la torre. La torre en sí asoma del agua a cualquier nivel del embalse, también cuando está lleno. "
    f"Es de piedra, de unos 6 m de lado, y es lo único que se ve siempre de todo lo que tapó el embalse. La he buscado en {S2}: en las 79 que la tienen rodeada de agua "
    "sale en 78 como un punto brillante, siempre en el mismo sitio (la otra está negra en toda la zona), y entre ellas están las 17 con el embalse por encima del 87 %; "
    "la más alta es del 20 de mayo de 2020, con el 99 %, a 20 cm del lleno. No he encontrado su altura en ninguna fuente fiable: el suelo de su pie está hacia la cota "
    f"{co(z)} y el remate queda por encima de la {co(ZF, 1)} del embalse lleno, así que mide más de 20 m; cuánto sobresale con el embalse lleno, no lo sé. "
    f"Con el embalse lleno la rodean unos {ZF - z:.0f} m de agua y se llega a ella en barca; a su pie se llega andando cuando el embalse baja de la cota {co(z)}, "
    f"hacia el {pct(z)} %. " + visto(z) + " Pegada a su lado noroeste está la nave de la iglesia, que sí se hunde (tiene su marca): con el agua entre las cotas 511 y 514 "
    "su tejado queda a ras de la superficie, así que arrímate a la torre por el sur o por el este. Según la Wikipedia en español es la iglesia de la Asunción, del siglo XVI "
    "(lleva la fecha 1589 en el dintel de la sacristía), y tiene la entrada tapiada; un periódico (esdiario, mayo de 2026) la llama de San Esteban. "
    f"Posición tomada de la foto aérea de {F21}, con la iglesia en seco.", 10, siempre=True)
x, y = 707.7, 1191.2; z = zt_(x, y, 1)
n_ras = int(((SV >= vol(511.5 - OFF)) & (SV <= vol(513.5 - OFF))).sum())          # semanas del boletín con el agua a un metro o menos de la cumbrera
RAS = f"Según el boletín, desde 1988 el agua ha estado a menos de un metro de la cumbrera, por arriba o por abajo, una de cada {len(SV) / n_ras:.0f} semanas."
pon("edif", "Nave de la iglesia de Mediano (tejado a ras de agua hacia la cota 512)", x, y,
    "La nave de la iglesia, pegada a la torre por su lado noroeste: unos 25 m de largo por 10 de ancho, con el tejado entero. La torre asoma siempre, pero la nave pasa "
    f"casi todo el año bajo el agua y su tejado es el peligro de este sitio. Lo he medido con {S2}: con el embalse por debajo de la cota 511,7 el tejado destaca sobre "
    "el agua junto a la torre, y por encima de la 512,5 ya solo se ve la torre; la cumbrera queda, por tanto, hacia la cota 512,5. Las fotos aéreas lo confirman: en la de 2012, "
    "con el agua en la cota 510, asoman el tejado entero y la torre; en la de 2018, con el agua hacia la 516, solo la torre; en las de "
    f"{F06} y {F21}, la iglesia está en seco, y en la de 2021 hay coches aparcados al lado. Unos 20 m al sur de la torre hay otra construcción pequeña en pie, "
    "de unos 4 m, que por el sitio puede ser el esconjuradero del siglo XVII que cita la Wikipedia; no lo he confirmado. " + RAS, 10, za=512.5, zam=1.0, siempre=True)

# ---------------------------------------------------------------- pueblo viejo de Mediano
b = T[1168:1196, 690:713]; f = FU[1168:1196, 690:713]; zb, za_ = (float(v) for v in np.percentile(b[f != 2], [10, 90]))
x, y = 703.0, 1183.0
pon("edif", "Mediano: el pueblo viejo (escombros)", x, y,
    f"Aquí estaba Mediano, el pueblo que da nombre al embalse. En {F56}, se ve entero: decenas de casas apiñadas en una terraza sobre el Cinca, "
    "en unos 220 por 270 m, con la iglesia en la punta sureste. Hoy solo quedan en pie la iglesia y su torre (tienen sus marcas, unos 120 m al sureste de este punto) "
    f"y el puente viejo de la entrada. De las casas quedan escombros: en las fotos aéreas de {F06} y {F21}, con el solar en seco, se ven montones de piedra, "
    "la traza de la calle que lo cruzaba en diagonal y muros de huertos. Según la Wikipedia en español, el pueblo se destruyó en unas maniobras militares. "
    "Las fuentes no se ponen de acuerdo en cuándo llegó el agua: la Wikipedia en español dice que entró en el pueblo el 29 de abril de 1969, con vecinos todavía "
    "en sus casas; la Wikipedia en inglés, que quedó sumergido en 1960, y un periódico (esdiario, mayo de 2026), que el embalse se llenó entre 1969 y 1970. "
    f"El suelo del pueblo va de la cota {co(zb)} a la {co(za_)}: con el embalse lleno tiene encima de {ZF - za_:.0f} a {ZF - zb:.0f} m de agua. Empieza a asomar cuando "
    f"el embalse baja de la cota {co(za_)}, hacia el {pct(za_)} %, y queda todo en seco por debajo de la {co(zb)}, hacia el {pct(zb)} %. " + visto(zb) + " " + fondo_(x, y), 80)

# ---------------------------------------------------------------- puente viejo del barranco de Morillo (no está en OpenStreetMap)
x, y = 388.0, 628.4
pon("puente", "Puente viejo del barranco de Morillo (carretera vieja)", x, y,
    f"Puente de la carretera vieja sobre el barranco de Morillo, de unos 30 m de largo. En {F56}, se ve la carretera cruzando el barranco por él. "
    f"En las fotos aéreas de {F06} y {F21} sigue en pie y entero, con el barranco corriendo por debajo. En {S2} se ve en seco o a ras de agua hasta la cota 505 o 506, "
    "y por encima de la 507 ya no; es un puente pequeño para el satélite, así que la cota del tablero lleva un margen de metro y medio. OpenStreetMap no lo trae. "
    "Posición tomada de las fotos.", 15, za=505.5, zam=1.5, siempre=True)

# ---------------------------------------------------------------- Plampalacios
x, y = 567.8, 907.7; z = float(T[int(y), int(x)])          # la celda misma, como monta_c.py (está en una cuesta: la mediana de alrededor da 3 m más hondo)
pon("edif", "Plampalacios: ruinas en la orilla", x, y,
    f"Ruinas de Plampalacios, un pueblo pequeño en la punta de este cabo. En {F56}, se ve un caserío apiñado de unos 170 por 100 m. Su solar quedó justo en la orilla "
    "del embalse lleno: la parte alta está hoy tapada por árboles, fuera del agua, y la parte baja, la del sur y el este, queda bajo el agua con el embalse alto. "
    f"En la foto aérea de {F21} se ven en la orilla seca una casa sin tejado con las paredes en pie (en este punto) y, unos 40 m al oeste, una hilera de cimientos. "
    f"Con el embalse lleno este punto tiene unos {ZF - z:.0f} m de agua, y las paredes pueden quedar a ras de la superficie: no sé qué altura conservan, "
    f"así que pasa despacio si te arrimas a esta punta con el embalse alto. Sale en seco cuando el embalse baja de la cota {co(z)}, hacia el {pct(z)} %. "
    "Según la Wikipedia (que no cita fuentes), Plampalacios fue municipio, se expropió por el embalse y conserva en ruinas la iglesia de San Bartolomé y la ermita "
    "de la Virgen del Llano; no lo he podido comprobar. " + fondo_(x, y) + " Posición tomada de la foto de 2021.", 30, siempre=True)

# ---------------------------------------------------------------- marcas automáticas (puentes de OpenStreetMap) con texto propio
SERV = "Puente de la carretera, en servicio, en la cola del embalse. La cota es la del fondo bajo el puente, no la del tablero."
CAMBIA = [
    dict(t="puente", x=704.5, y=1196.4, n="Puente viejo de la entrada de Mediano (barranco de San Clemente)", p=15, za=502.8, zam=1.0,
         d="Puente de la carretera vieja por el que se entraba al pueblo de Mediano desde el sur: recto, de unos 70 m de largo y 5 de ancho, sobre la boca del barranco de "
           f"San Clemente, a unos 50 m de la iglesia. En {F56}, ya está, con la carretera que seguía hacia la presa. Sigue en pie y entero: en las fotos aéreas de {F06} y "
           f"{F21} se ve cruzando el agua que llena el barranco. La cota del tablero la he medido con {S2}: el puente destaca sobre el agua con el embalse en la cota 502 "
           "y deja de verse por encima de la 504. Debajo, el barranco es un tajo hondo: en la foto de 2006 tenía agua con el embalse por debajo de la cota 493, y su fondo no se ha "
           "podido medir (el mapa lo pinta estimado, rayado)."),
    dict(t="puente", x=632.0, y=1225.3, n="Carretera vieja: terraplén y puente del barranco de San Clemente", p=20, za=516.2, zam=0.7,
         d="Paso de la carretera vieja sobre el barranco de San Clemente, unos 800 m al oeste del pueblo viejo: un terraplén recto con un puente corto en medio "
           f"(OpenStreetMap lo dibuja de 53 m). En {F56}, se ve la carretera, recta y blanca, cruzando el barranco. En las fotos aéreas de {F06} y {F21} el terraplén está "
           "en seco y entero, con una charca retenida en su lado oeste. Ojo, porque sobresale del fondo que pinta el mapa, que aquí va varios metros más bajo: "
           f"lo he medido con {S2}, y la carretera se ve como una raya sobre el agua, con agua a los dos lados, con el embalse entre las cotas 507 y 516, y deja de verse "
           "por encima de la 516,5. Con el embalse entre el 50 y el 60 % es una barra estrecha a ras de agua, de algo más de 100 m de largo, en el fondo de esta cala."),
    dict(t="puente", x=762.3, y=1266.8, n="Presa de Mediano: paso de la coronación sobre el aliviadero",
         d="No es un puente hundido: es el paso de la coronación de la presa por encima de las compuertas del aliviadero, que OpenStreetMap dibuja como puente. "
           "Queda dentro de la franja de 200 m junto a la presa y sus desagües en la que la Confederación del Ebro prohíbe navegar y bañarse."),
    dict(t="puente", x=162.1, y=150.4, d=SERV),
    dict(t="puente", x=144.3, y=170.9, d=SERV),
]

E = {}
sal = d0 + "extras.json"
E["pois_extra"] = P; E["pois_cambia"] = CAMBIA
json.dump(E, open(sal, "w"), ensure_ascii=False, indent=1)
print(sal, len(P), "marcas a mano;", len(CAMBIA), "cambios; foto de 2021 al", P21, "%")
for q in P:
    xi, yi = int(round(q["x"])), int(round(q["y"]))
    print(f"  {q['t']:6s} {q['n'][:62]:62s} ({q['x']}, {q['y']}) T {T[yi, xi]:.1f} fu {int(FU[yi, xi])} vaso {bool(VASO[yi, xi])} | {len(q['d'])}")
