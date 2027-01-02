"""Alcántara: lo puesto a mano. Escribe dat/alcantara/extras.json (lo lee monta_c.py): zonas sin navegar y, más abajo, lo que quedó bajo el agua.
Uso: python3 dat/alcantara/extras.py

ZONAS
- Parque Nacional de Monfragüe (rojo): la Ley 1/2007, de declaración del parque (BOE del 3-3-2007), prohíbe en su artículo 3.3 «la navegación en el
  interior de las aguas del Parque Nacional» (letra d) y «la caza y la pesca con fines comerciales o deportivos» (letra c). El contorno es el del
  parque en OpenStreetMap (repartido por Overture, dat/alcantara/vec/base_land_use.parquet), simplificado a 40 m: /tmp/alc/zonas3.py lo saca.
- Tramos con fechas (naranja): salen del anexo III de las instrucciones de la declaración responsable de navegación de la Confederación del Tajo
  EN SU VERSIÓN DE 2017 (copia en dondepescar.es; la modificó por última vez una resolución de 7-6-2017). La vigente (desde el 1-1-2026) no se pudo
  leer el 1-1-2027: chtajo.es no respondía a la lectura automática. En otros embalses de Extremadura las fechas han cambiado de una versión a otra
  (Valdeobispo: del 15 de enero al 31 de julio en 2017; del 1 de marzo al 31 de julio en 2026), así que HAY QUE REVISARLO cuando se pueda leer.
  El anexo de 2017 daba los límites por coordenadas numeradas de un plano que no va en el documento; aquí están situados por los puentes
  (OpenStreetMap) y por los parajes y arroyos que nombra (nomenclátor del IGN):
    1: Tajo entre la Dehesa de Entrambos Ríos y La Recovera o Fuente de Felipe      2: desembocadura del arroyo del Zahurdón, frente a Juanete
    3: puente de la N-630 sobre el Tajo     12: puente de la N-630 sobre el Almonte (zona de Tajomar)
    14: puente de la EX-372 sobre el Alagón, entre Ceclavín y Zarza la Mayor        15: desembocadura de los arroyos del Infierno y Calderón de la Iglesia
"""
import json, os
d0 = os.path.dirname(os.path.abspath(__file__)) + "/"
E0, N1, CELL = 165900, 4432020, 20
def utm(x, y):
    return dict(x=E0 + x * CELL, y=N1 - y * CELL)

F17 = ("según la versión de 2017 del anexo III de navegación de la Confederación del Tajo. La vigente, de 2026, no he podido leerla: "
       "confirma las fechas y los límites en ese anexo antes de entrar. Límite situado por mí con los parajes que nombra la norma")
LIM = [
    dict(n="Tajo, de Entrambos Ríos al arroyo del Zahurdón", tipo=3, **utm(287, 1250), hasta=[utm(1510, 1350)],
         d="Tramo del Tajo entre la Dehesa de Entrambos Ríos y la desembocadura del arroyo del Zahurdón (Garrovillas), con sus recodos: cerrado del 15 de enero al 31 de julio, " + F17 + "."),
    dict(n="Tajo, del puente de la N-630 a Monfragüe", tipo=3, x=204289, y=4402054,
         d="Tajo aguas arriba del puente de la N‑630 hasta el Parque Nacional de Monfragüe: cerrado del 15 de enero al 31 de julio, " + F17 + "."),
    dict(n="Almonte, aguas arriba del puente de la N-630", tipo=3, x=202786, y=4399214,
         d="Río Almonte aguas arriba del puente de la N‑630: cerrado del 15 de enero al 31 de julio, " + F17 + "."),
    dict(n="Alagón, del puente de la EX-372 a los arroyos del Infierno y Calderón de la Iglesia", tipo=3, x=173897, y=4417226, hasta=[utm(1020, 265)],
         d="Alagón aguas arriba del puente de la EX‑372 (Ceclavín a Zarza la Mayor) hasta los arroyos del Infierno y Calderón de la Iglesia, con los Canchos de Ramiro: "
           "cerrado del 15 de enero al 31 de julio, " + F17 + "."),
]
POL = [dict(n="Parque Nacional de Monfragüe", tipo=1, pol=json.load(open(d0 + "parque_monfrague_utm.json")))]

# ====================================================================== LO QUE QUEDÓ BAJO EL AGUA
# La presa es de 1969: el mapa 1:50.000 antiguo del IGN (primera edición) y la foto aérea de 1956 enseñan los valles del Tajo, el Alagón y el Almonte
# sin embalsar. p/mtn_rojo.py saca los símbolos rojos del mapa que caen dentro del embalse lleno (dat/alcantara/mtn_sel.json: 87 fuera de Alconétar);
# se han mirado uno a uno en hojas con el mapa y la foto de 1956, los rótulos se han leído en recortes grandes del mapa, y lo que podía asomar se ha
# mirado en las fotos de 2006 (embalse hacia la cota 207-210), 2012 (199), 2019 (204) y 2022 (198,5). En esta zona el mapa se va unos 100-140 m hacia
# el este respecto a la foto: van con la posición de la foto las obras que se reconocen en ella y con la del mapa (margen de 100 m) las demás.
# Posiciones en celdas del marco (20 m).
MAPA = "el mapa antiguo del IGN (de antes del embalse)"
ML = MAPA[0].upper() + MAPA[1:]
F56 = "la foto aérea de 1956"
F22 = "la foto aérea de 2022, con el embalse a la cota 198,5 (el 50 %)"
COTA = " La cota es la del fondo, no la del tablero."
DIAZ = "el estudio de Norberto Díaz sobre las obras públicas de Alconétar (Diputación de Cáceres, 2015)"
P = []
def pon(t, n, x, y, d, p=30, **k):
    P.append(dict(t=t, n=n, x=x, y=y, d=d, p=p, **k))

# ------------------------------------------------------------------ Alconétar: lo que asoma o queda cerca de la superficie
pon("edif", "Torre de Floripes (castillo de Alconétar)", 1841.6, 1574.6,
    "Torre del castillo de Alconétar, que guardaba el paso del Tajo junto a la desembocadura del Almonte. Quedó dentro del embalse, sobre un risco: "
    "en " + F22 + ", asomaba la torre sobre un islote de roca de unos 50 m; con el embalse alto solo sobresale la parte de arriba o queda tapada. "
    "El castillo es Bien de Interés Cultural y está en la Lista Roja del Patrimonio. El resto del recinto, más bajo, solo se descubre en años muy secos. "
    "Cuidado al arrimarse: roca y muros a ras de agua. La cota que da el mapa aquí es estimada y no vale para la torre.", 15, siempre=True)
pon("edif", "Recinto del castillo de Alconétar (restos)", 1836.3, 1573.5,
    "En " + F56 + " se ve aquí, unos 100 m al oeste de la torre de Floripes, un recinto con un edificio de planta en retícula, junto a la confluencia del Tajo y el Almonte. "
    "En " + F22 + ", estaba bajo el agua.", 30)
pon("edif", "Ruinas de un edificio (islote con el embalse bajo)", 1808.7, 1592.3,
    "Ruinas de un edificio de unos 30 por 20 m, sin tejado y con las paredes en pie. En " + F22 + ", quedaban en lo alto de un islote; "
    "con el embalse lleno, el agua llega a los muros. Cuidado al pasar por encima con el embalse alto.", 15, siempre=True)

# ------------------------------------------------------------------ Alconétar: los puentes y la vega
pon("puente", "Puente romano de Alconétar: su sitio original", 1834.0, 1565.3,
    "Aquí estaba el puente romano de Alconétar, de la Vía de la Plata: en " + F56 + " se ven sus pilas dentro del río, a lo largo de unos 230 m. "
    "Antes de llenarse el embalse, en 1970, los arcos y pilas que quedaban se trasladaron piedra a piedra unos 6 km al norte, junto a la N‑630 (arroyo Guadancil), donde están hoy. "
    "Aquí quedaron los cimientos." + COTA, 40)
pon("edif", "Secaderos (mapa antiguo)", 1818.7, 1560.2,
    ML + " rotula «Secaderos» en esta vega de la orilla norte; en " + F56 + " se ve un recinto grande con naves.", 40)
pon("edif", "Edificio junto a la vía vieja", 1801.0, 1555.8, "En " + F56 + " se ve un edificio junto a la vía vieja del tren, en la orilla norte.", 40)
pon("edif", "Apeadero y casas al sur del puente del tren", 1787.8, 1580.5,
    "En " + F56 + " hay aquí, donde el puente viejo del tren llegaba a la orilla sur, un edificio largo junto a la vía y varias casas más (" + MAPA + " señala un apeadero). "
    "Estaban a la altura de las vías, hacia la cota 182: el fondo que da el mapa en este sitio es estimado y puede quedar bastante más hondo de lo real.", 80)
pon("edif", "Estación de Río Tajo (vía vieja)", 1823.0, 1515.0,
    ML + " rotula aquí la «Estación de Río Tajo», con una casilla, en el trazado viejo del ferrocarril de Madrid a Valencia de Alcántara. "
    "En " + F56 + " se ven los edificios de la estación a lo largo de la vía, en unos 250 m; en " + F22 + ", todo estaba bajo el agua.", 120)
pon("edif", "Molino (mapa antiguo)", 1772.3, 1571.5, ML + " dibuja aquí un «Molino», en la orilla sur del Tajo. En " + F56 + " no lo distingo. Posición del mapa, que puede irse hasta 100 m.", 100)
pon("edif", "Casas y huertas de la vega (mapa antiguo)", 1763.0, 1572.0,
    ML + " dibuja aquí varias casas (unas nueve, en 400 m) entre huertas; en " + F56 + " se ven los bancales de las huertas, entre las cotas 170 y 190.", 200)
pon("edif", "Casa en la vega del Almonte", 1833.0, 1586.5, "En " + F56 + " se ve una casa en la vega, junto a la desembocadura del Almonte.", 40)
pon("puente", "Paso del Almonte en barca (mapa antiguo)", 1839.0, 1592.5,
    ML + " rotula «Barca» en el camino que cruzaba aquí el Almonte, cerca de su desembocadura. No queda nada construido a la vista: es el sitio del paso, llevado al cauce antiguo.", 100, al_cauce=True)
pon("puente", "Puente viejo de la carretera sobre el Almonte", 1836.0, 1630.2,
    "Puente de la carretera vieja sobre el Almonte: en " + F56 + " se ve entero, de unos 130 m. Según " + DIAZ + ", era el de la carretera de Hinojal a la N‑630 y quedó bajo el embalse. "
    "En " + F22 + ", no se veía: por aquí hay más de 30 m de agua." + COTA, 40)

# ------------------------------------------------------------------ Alagón
pon("edif", "Central eléctrica y molino del Alagón (mapa antiguo)", 492.5, 561.0,
    ML + " rotula aquí una «Central Eléctrica» y un molino («Molino de Vado Gal…», el rótulo queda cortado), con su presa en el Alagón. "
    "En " + F56 + " se ven el azud, en diagonal y con agua blanca, de unos 110 m, y los edificios en la orilla sur. En " + F22 + ", quedaban justo bajo el agua, junto a la orilla.", 40)
pon("edif", "Presa y casa del molino (mapa antiguo)", 141.5, 1157.5,
    ML + " dibuja aquí una «Presa» que cruza el Alagón, con un edificio en la orilla oeste, y rotula al lado la «Casa del Molino». "
    "En " + F56 + " no la distingo con seguridad. Posición del mapa, que puede irse hasta 100 m.", 100)
pon("edif", "Aceña de Villegas (mapa antiguo)", 326.5, 828.0,
    ML + " rotula aquí la «Aceña de Villegas», un molino de río, en la orilla del Alagón. En " + F56 + " no distingo el edificio. Posición del mapa, que puede irse hasta 100 m.", 100)
pon("edif", "Aceña de Abdón (mapa antiguo)", 337.0, 823.0,
    ML + " rotula aquí la «Aceña de Abdón», en la orilla norte del Alagón. En " + F56 + " se ve una línea clara que entra en el río, que debe de ser su azud. Posición de la foto, que puede irse unos 60 m.", 60)
pon("edif", "Aceña de la Orden", 403.3, 779.8,
    ML + " rotula aquí la «Aceña de la Orden», en la orilla este del Alagón, aguas arriba del puente de la EX‑372. En " + F56 + " se ve el edificio, al borde del agua. "
    "En " + F22 + ", quedaba bajo el agua, pegado a la orilla.", 40)

# ------------------------------------------------------------------ Tajo, de la presa a Alconétar
pon("edif", "Aceña de Arenillas (mapa antiguo)", 978.2, 1212.7,
    ML + " rotula aquí la «Aceña de Arenillas», en la orilla norte del Tajo, frente a una isla. En " + F56 + " se ven los rápidos del río, pero no distingo el edificio. "
    "Posición del mapa, que puede irse hasta 100 m.", 100)
pon("puente", "Paso de la barca de Ventura (mapa antiguo)", 985.0, 1217.0,
    ML + " rotula aquí la «Barca de Ventura»: un paso del Tajo en barca, junto a la aceña de Arenillas. No queda nada construido a la vista: es el sitio del paso, llevado al cauce antiguo.", 100, al_cauce=True)
pon("edif", "Aceña de los Herederos", 1580.5, 1391.0,
    ML + " rotula aquí la «Aceña de los Herederos», con la «Casa del Molino» al lado, en la orilla sur del Tajo. En " + F56 + " se ven el edificio, al borde del agua, y su azud, que sale hacia el nordeste.", 40)
pon("puente", "Paso de la barca con remos (mapa antiguo)", 1627.0, 1424.5,
    ML + " rotula aquí «Barca con remos»: un paso del Tajo en barca. En " + F56 + " se ve el camino que baja hasta el embarcadero de la orilla sur. "
    "No queda nada construido a la vista: es el sitio del paso, llevado al cauce antiguo.", 80, al_cauce=True)

# ------------------------------------------------------------------ Tajo, de Alconétar a Monfragüe
pon("edif", "Aceña de la Cascajera", 2253.7, 1391.8,
    ML + " rotula aquí la «Aceña de la Cascajera», en la orilla norte del Tajo. En " + F56 + " se ven el edificio, al borde del agua, y el arranque de su azud.", 40)
pon("edif", "Aceña de Arriba", 2351.6, 1369.8,
    ML + " rotula aquí la «Aceña de Arriba», junto al paraje del Palomar de Breña. En " + F56 + " se ve su azud, que cruza el Tajo entero (unos 110 m), con la aceña en la punta sur.", 40)
pon("edif", "Aceña de la Sociedad", 2587.5, 1369.2,
    ML + " rotula aquí la «Aceña de la Sociedad», en la orilla sur del Tajo, con una casa más arriba. En " + F56 + " se ve una construcción pequeña al borde del agua, junto a unos rápidos. "
    "Posición de la foto, que puede irse unos 60 m.", 60)
pon("edif", "Ermita del Río, de Talaván (la antigua)", 2611.8, 1361.9,
    ML + " rotula aquí la «Ermita del Río», en la orilla norte del Tajo, junto al paso de la barca. Era la ermita de Nuestra Señora del Río, de Talaván, del siglo XV: "
    "quedó bajo el embalse y en 1971 se hizo la nueva, más arriba (Wikipedia, «Talaván»). En " + F56 + " se ve un edificio al borde del agua, al pie del camino que baja de la sierra; "
    "doy por bueno que es la ermita. En " + F22 + ", quedaba a unos 20 m de profundidad.", 60)
pon("puente", "Paso de las barcas de Talaván (mapa antiguo)", 2616.0, 1364.5,
    ML + " rotula «Barca» aquí, junto a la ermita del Río: eran las barcas de Talaván, un paso antiguo del Tajo que sale hasta en el escudo del pueblo. "
    "En " + F56 + " se ven los caminos que bajan al río por las dos orillas. No queda nada construido a la vista: es el sitio del paso, llevado al cauce antiguo.", 100, al_cauce=True)
pon("puente", "Puente viejo de la carretera junto a Serradilla", 3314.0, 1131.0,
    "En " + F56 + " se ve aquí el puente de la carretera vieja sobre el Tajo, de unos 100 m, y " + MAPA + " lo dibuja; el puente de ahora está 350 m aguas abajo. "
    "En las fotos de 2012 y de 2022, con el embalse hacia la cota 199, no se veía nada: o queda más hondo o no está." + COTA, 40)
pon("edif", "Molino de los Petos", 3535.7, 995.8,
    ML + " rotula aquí el «Molino de los Petos», con su presa en el Tajo. En " + F56 + " se ven el edificio, en la orilla norte, y el azud, que cruza el río. En " + F22 + ", no se veía nada.", 40)
pon("edif", "Azud y molino aguas abajo de los Petos", 3512.0, 1012.3,
    "En " + F56 + " se ve aquí un azud en arco que cruza el Tajo, de unos 200 m, con un edificio en la punta de la orilla norte; " + MAPA + " dibuja la presa y varias casas. "
    "En " + F22 + ", no se veía nada.", 60)

# ------------------------------------------------------------------ Almonte: los Puentes de Don Francisco
pon("puente", "Puente de Don Francisco sobre el Tamuja (asoma con el embalse bajo)", 2515.6, 2220.0,
    "Uno de los dos Puentes de Don Francisco, de 1554 (Wikipedia, «Talaván»), en la carretera vieja de Cáceres a Torrejón el Rubio; este cruzaba el Tamuja, de unos 120 m. "
    "Sigue en pie dentro del embalse: en las fotos aéreas de 2012 y de 2022, con el agua hacia la cota 199, estaba entero y en seco, y en las de 2019 (cota 204) y 2006 (207 a 210) "
    "no se veía. El tablero queda, por tanto, entre las cotas 200 y 204: con el embalse a media altura está a ras de agua o poco por debajo. Pasa despacio y por fuera de la línea." + COTA,
    15, siempre=True)
pon("puente", "Puente de Don Francisco sobre el Almonte (quedan los extremos)", 2503.6, 2232.0,
    "El otro de los Puentes de Don Francisco, de 1554, sobre el Almonte. En " + F56 + " se ve entero. Ahora se ven sus dos extremos, pegados a las orillas, en todas las fotos "
    "(también en la de 2006, con el embalse hacia la cota 207 a 210); el centro no se ve ni con el agua a la cota 199: o falta o queda más hondo. "
    "Cuidado al pasar entre los dos restos." + COTA, 15, siempre=True)

# ------------------------------------------------------------------ edificios sueltos del mapa antiguo
NO = {2, 13, 14, 19, 25, 26, 27, 28, 29, 30, 31, 34, 35, 36, 61, 62, 63, 65, 67, 70, 73, 74,        # ya puestos con su nombre
      15, 16, 18, 22, 23, 24, 64, 68, 69, 71, 81, 82, 83, 84, 85,                                   # trozos de carretera, rótulos y líneas eléctricas
      44, 45, 46, 47, 49, 50, 51}                                                                   # casas de la vega de Alconétar (van juntas)
NOMBRE = {59: ("Molino (mapa antiguo)", ML + " dibuja aquí un molino en la orilla del Almonte («Molino de Ba…», el rótulo queda cortado). Posición del mapa, que puede irse hasta 100 m."),
          66: ("Casa (mapa antiguo)", ML + " dibuja aquí una «Casa», por encima de la aceña de la Sociedad. Posición del mapa, que puede irse hasta 100 m.")}
for i, s in enumerate(json.load(open(d0 + "mtn_sel.json"))):
    if i in NO or not s[3]: continue
    n, d = NOMBRE.get(i, ("Edificio (mapa antiguo)", ML + " dibuja aquí un edificio. Posición del mapa, que puede irse hasta 100 m."))
    pon("edif", n, s[0], s[1], d, 100)

CAMBIA = [
    dict(t="puente", x=1808.7, y=1575.9, a=[1808.6, 1570.5], n="Puente viejo de la carretera (1928)",
         d="Puente de la carretera vieja de Salamanca a Cáceres sobre el Tajo, abierto en 1928: 358 m de largo y el tablero a la cota 180, según " + DIAZ + ". "
           "En " + F56 + " se ve entero. Quedó bajo el embalse, con casi 40 m de agua encima cuando está lleno; no he encontrado si se desmontó antes. "
           "La línea dibujada es la de la foto de 1956." + COTA),
    dict(t="puente", x=1792.4, y=1575.7, a=[1794.0, 1569.8], n="Puente viejo del ferrocarril (1881)",
         d="Puente metálico del ferrocarril de Madrid a Valencia de Alcántara sobre el Tajo, inaugurado en 1881 y atribuido al taller de Eiffel: 361 m de largo y las vías a la cota 182,7, "
           "según " + DIAZ + ". En " + F56 + " se ven sus pilas. Quedó bajo el embalse, con unos 35 m de agua encima cuando está lleno; no he encontrado si se desmontó antes. "
           "La línea dibujada es la de la foto de 1956." + COTA),
    dict(t="puente", x=3755.4, y=904.8, n="Puente del Cardenal (asoma con el embalse bajo)",
         d="Puente de piedra del siglo XV sobre el Tajo, dentro del Parque Nacional de Monfragüe (aquí no se puede navegar). El embalse lo tapa cuando está alto: en las fotos aéreas de 2012 y "
           "de 2022, con el agua hacia la cota 199, estaba entero y en seco; en la de 2019 (cota 204), el agua le pasaba por encima; en la de 2006 (207 a 210), no se veía." + COTA),
]
LINEAS = [
    dict(n="Puente viejo de la carretera (1928), según la foto de 1956", pts=[[1808.35, 1561.0], [1808.9, 1580.0]]),
    dict(n="Puente viejo del ferrocarril (1881), según la foto de 1956", pts=[[1796.2, 1561.0], [1791.9, 1578.5]]),
    dict(n="Puente romano de Alconétar: pilas en su sitio original (foto de 1956)", pts=[[1830.3, 1560.6], [1837.4, 1570.0]]),
    dict(n="Puente viejo de la carretera sobre el Almonte (foto de 1956)", pts=[[1833.3, 1632.0], [1838.7, 1628.3]]),
    dict(n="Azud de la central eléctrica del Alagón (foto de 1956)", pts=[[488.5, 556.5], [492.5, 560.5]]),
    dict(n="Azud de la aceña de los Herederos (foto de 1956)", pts=[[1580.5, 1391.0], [1584.0, 1388.5]]),
    dict(n="Azud de la aceña de Arriba (foto de 1956)", pts=[[2352.8, 1364.5], [2351.6, 1369.8]]),
    dict(n="Azud del molino de los Petos (foto de 1956)", pts=[[3535.7, 996.0], [3542.0, 995.5]]),
    dict(n="Azud en arco aguas abajo de los Petos (foto de 1956)", pts=[[3513.0, 1012.7], [3516.0, 1011.6], [3519.5, 1011.2], [3522.5, 1012.3]]),
    dict(n="Puente viejo de la carretera junto a Serradilla (foto de 1956)", pts=[[3312.3, 1129.3], [3315.7, 1132.8]]),
    dict(n="Puente de Don Francisco sobre el Tamuja (foto de 2022)", pts=[[2513.8, 2217.0], [2515.5, 2219.5], [2516.5, 2223.3]]),
    dict(n="Puente de Don Francisco sobre el Almonte (foto de 1956)", pts=[[2502.8, 2229.8], [2504.4, 2234.2]]),
    dict(n="Puente del Cardenal (foto de 2022)", pts=[[3751.5, 901.2], [3756.5, 905.5]]),
]

f = d0 + "extras.json"; X = json.load(open(f)) if os.path.exists(f) else {}
X["limites_navegacion"] = LIM; X["zonas_poligono"] = POL
X["pois_extra"] = P; X["pois_cambia"] = CAMBIA; X["lineas_extra"] = LINEAS
json.dump(X, open(f, "w"), ensure_ascii=False, indent=1)
print("extras.json:", {k: len(v) for k, v in X.items()})
