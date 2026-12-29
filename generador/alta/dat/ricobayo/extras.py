"""Ricobayo: lo puesto a mano. Añade pois_extra, pois_cambia y lineas_extra a dat/ricobayo/extras.json (lo lee monta_c.py)
y conserva lo que ya hubiera (tramos_pesca).
La presa es de 1935 y el mapa 1:50.000 antiguo ya dibuja el embalse, así que lo de antes sale de las planimetrías del IGN
(servicio wms/minutas-cartograficas, de 1870 a 1950), que dibujan el Esla y el Aliste sin embalsar. Cada sitio se ha mirado después en
las fotos aéreas de 1956 (agua hacia la cota 671), de 1997 (embalse muy bajo, hacia el 15 %), de 2017 (cota 657,5, el 26 %) y de 2023
(cota 673,75, el 62 %). Las posiciones van en celdas del marco (15 m). Notas de trabajo: extra_notas.md.
Uso: python3 dat/ricobayo/extras.py"""
import json, os

PLANO = "el plano antiguo del IGN (de antes del embalse)"
PL = PLANO[0].upper() + PLANO[1:]
F97 = "la foto aérea de 1997, con el embalse muy bajo"
F17 = "la foto aérea de 2017, con el embalse al 26 %"
COTA = " La cota es la del fondo, no la del tablero."
SOLO = " No se distingue en las fotos aéreas: la posición es la del plano, que puede irse unos 100 m, llevada al cauce."
P = []
def pon(t, n, x, y, d, p=30, **k):
    P.append(dict(t=t, n=n, x=x, y=y, d=d, p=p, **k))

# ------------------------------------------------------------------ los dos pueblos
pon("edif", "Pueblo de La Pueblica (ruinas)", 862.2, 2147.6,
    "Aquí estaba La Pueblica, en la punta donde el Aliste se junta con el Esla. El embalse la cubrió; la empresa del salto hizo en 1932 un pueblo nuevo para sus vecinos, "
    "Pueblica de Campeán, y otros se fueron a Villanueva de los Corchos y a Carbajales de Alba (datos de la Wikipedia). Las paredes siguen ahí: en " + F17 + " (cota 657,5), "
    "asomaba la parte alta del pueblo, con los muros de las casas y una calleja entre paredes que baja por la península, y había más muros metidos en el agua; "
    "en la de 1997, con el agua unos 10 m más abajo, toda la punta estaba en seco. Según el boletín el embalse ha bajado de esa cota en 18 de los últimos 39 años. "
    "Con el embalse entre el 15 y el 30 % hay muros a ras de agua: mucho cuidado al navegar por la punta.", 30)
pon("cerca", "Cercado de piedra de La Pueblica", 858.6, 2144.5,
    "Cercado pequeño, rectangular, en la orilla oeste de la punta de La Pueblica. Se ve en " + F17 + ".", 10)
pon("edif", "Pueblo de San Pedro de la Nave (restos)", 850.0, 2232.5,
    "Aquí, en la orilla del Esla, estaban el pueblo de San Pedro de la Nave y su iglesia visigoda. La iglesia se desmontó piedra a piedra entre 1930 y 1932 y se rehízo en "
    "El Campillo, 1,7 km al este (datos de la Wikipedia); el pueblo quedó bajo el embalse. " + PL + " lo dibuja aquí, con su barca para cruzar el río. "
    "Es de lo más hondo que se llega a ver: en " + F97 + ", se distinguen restos en la misma orilla, y el satélite solo ha visto este suelo en seco con el agua hacia la cota 644 "
    "(otoño de 2017 y verano de 2021).", 40)
pon("edif", "Ermita de Santiago (según el plano antiguo)", 838.0, 2187.0,
    PL + " rotula una ermita de Santiago en esta orilla, donde el Aliste llegaba al Esla. No he encontrado restos en las fotos aéreas: "
    "la posición es la del plano, que puede irse unos 100 m.", 100)

# ------------------------------------------------------------------ puentes y pasos
pon("puente", "Pilas del puente de Castrotorafe", 1893.7, 1222.2,
    "Restos del puente medieval de Castrotorafe, que cruzaba el Esla al pie del castillo: una fila de pilas de piedra, cada 20 m más o menos, de orilla a orilla (unos 195 m). "
    "Las cuatro de la orilla oeste, que son las de esta marca, son las más altas: asoman en la foto aérea de 1956, y dos de ellas seguían asomando en la de 2023, con el embalse al 62 %; "
    "en las de 2011, 2014 y 2020, con el agua entre 2,5 y 5 m más arriba, ya no se ven. En " + F17 + ", están en seco y se cuentan otras seis en el cauce. "
    "Con el embalse por encima del 66 % quedan justo bajo la superficie: mucho cuidado al navegar entre el castillo y la orilla de enfrente. "
    "La Wikipedia dice que del puente solo quedan los pilares.", 15, za=675.0, zam=1.2)
pon("roca", "Escalón de peñas junto a las pilas de Castrotorafe", 1900.7, 1224.0,
    "Escalón en diagonal, de unos 150 m, justo aguas abajo de las pilas del puente. En " + F17 + ", el río saltaba por él con agua blanca, y en la de 1997 se ve como una línea clara. "
    "No sé si es el azud de una aceña o un banco de peñas.", 20)
pon("puente", "Puente viejo de la carretera de Zamora a Alcañices (según el plano antiguo)", 851.5, 2556.0,
    PL + " dibuja aquí el puente de la carretera de Zamora a Alcañices, con la «Casa del Puente» al lado, unos 500 m aguas arriba del puente de ahora. "
    "Queda en lo más hondo del embalse, que nunca ha bajado tanto como para enseñarlo: no sé si sigue en pie. La posición es la del plano, llevada al cauce, y puede irse más de 100 m." + COTA,
    120, al_cauce=True)
pon("puente", "Paso de la barca de San Pedro de la Nave", 827.0, 2233.0,
    PL + " rotula aquí la barca con la que se cruzaba el Esla entre San Pedro de la Nave y Villaflor. No queda nada construido a la vista: es el sitio del paso, "
    "llevado al cauce.", 100, al_cauce=True)
pon("puente", "Paso de la barca de San Vicente", 1492.0, 1565.0,
    PL + " rotula aquí la «Barca de San Vicente», con unas casas en la orilla oeste. No queda nada construido a la vista: es el sitio del paso, llevado al cauce.",
    100, al_cauce=True)
pon("puente", "Paso de la barca de Misleo", 1748.0, 968.0,
    PL + " rotula aquí la «Barca Misleo», con la «Casa de la Barca de Misleo (en ruinas)» en la orilla oeste y los «Portales de la Barca de Misleo» en la este. "
    "No queda nada construido a la vista: es el sitio del paso, llevado al cauce.", 100, al_cauce=True)
pon("puente", "Paso de la barca (paraje La Barca)", 1908.0, 617.0,
    PL + " rotula aquí una barca para cruzar el Esla, y el paraje se sigue llamando La Barca en el Nomenclátor del IGN. "
    "No queda nada construido a la vista: es el sitio del paso, llevado al cauce.", 100, al_cauce=True, siempre=True)

# ------------------------------------------------------------------ la cola: el azud moderno y las aceñas viejas
pon("puente", "Azud del Salto de Santa Eulalia", 1951.0, 485.5,
    "Azud moderno de hormigón que cruza el Esla de orilla a orilla (unos 255 m), con la toma en el estribo este. No estaba en la foto aérea de 1997 y sí en la de 2017. "
    "Su coronación anda por la cota 681: con el embalse por debajo de ese nivel corta el paso a cualquier embarcación y el agua salta por encima; según el boletín eso pasa "
    "nueve semanas de cada diez. Aguas arriba retiene una poza que no baja de esa cota aunque baje el embalse: el mapa no lo tiene en cuenta y enseña en seco lo que en realidad "
    "sigue con agua. Nombre según OpenStreetMap.", 10, za=681.0, zam=0.4, sec="el embalse no llega; retiene agua del río")
pon("edif", "Ruinas de una aceña (paraje La Aceña)", 1957.4, 438.2,
    "Edificio de una aceña del Esla, en mitad del río, al final de su azud. Sale en " + PLANO + " y en las fotos aéreas de 1956 y 1997; en la de 2017 asomaban del agua dos esquinas "
    "de sus paredes. Está en la poza del azud de Santa Eulalia, 700 m aguas abajo, que mantiene el agua hacia la cota 681: queda siempre a ras de agua o poco menos. "
    "Cuidado al navegar.", 10, za=681.5, zam=0.7)
pon("edif", "Azud de la aceña (paraje La Aceña)", 1952.0, 430.5,
    "Azud antiguo de piedra, en diagonal, de unos 290 m, que llevaba el agua a la aceña. Se ve entero en la foto aérea de 1997; ahora lo cubre la poza del azud de Santa Eulalia.", 15)
pon("edif", "Ruinas de una aceña (junto a Los Frailes)", 1958.8, 493.5,
    "Ruina de otra aceña, en la orilla este, justo aguas abajo del azud de Santa Eulalia. Sale en " + PLANO + " y, con su azud viejo en diagonal, en las fotos de 1956 y 1997; "
    "en " + F17 + ", estaba en seco.", 10)
pon("edif", "Presa Pisón (azud antiguo)", 2005.0, 287.0,
    "Azud antiguo aguas abajo del puente Quintos. " + PL + " dibuja aquí una «Presa» de orilla a orilla con el «Pisón» en la orilla este, y el Nomenclátor del IGN "
    "conserva el nombre de «Presa Pisón». En la foto aérea de 1997 se adivina una banda clara que cruza el río. Posición del plano, que puede irse unos 60 m.", 60)

# ------------------------------------------------------------------ aceñas del Esla que conservan el azud
pon("edif", "Aceña de Misleo (ruinas)", 1746.4, 1030.6,
    "Edificio de la aceña, con las paredes en pie, en la orilla, al final de su azud. " + PL + " ya la da «en ruinas», igual que la «Casa del Molinero» de al lado. "
    "Se ve en las fotos aéreas de 1956, 1997 y 2017; en esta última, con el embalse al 26 %, estaba en seco.", 10)
pon("edif", "Azud de la Aceña de Misleo", 1746.1, 1025.5,
    "Azud de piedra de la aceña, de norte a sur, de unos 130 m. En " + F17 + ", el río saltaba por él. Aguas abajo sigue una pedrera en diagonal de otros 200 m.", 10)
pon("edif", "Aceña aguas abajo de Castrotorafe (ruinas)", 1892.4, 1294.5,
    "Ruinas de una aceña, con las paredes en pie, al final de su azud. " + PL + " dibuja aquí una aceña con sus presas. "
    "Se ve en las fotos aéreas de 1997 y 2017; en esta última, con el embalse al 26 %, estaba en seco.", 10)
pon("edif", "Azud de la aceña aguas abajo de Castrotorafe", 1891.3, 1289.8,
    "Azud de piedra en dos tramos, de unos 170 m en total: un muro de norte a sur y, tras un portillo por donde pasa el río, otro tramo curvo hasta la aceña. "
    "Se ve en las fotos aéreas de 1997 y 2017.", 10)
pon("edif", "Aceña de Villachica (ruinas)", 1867.0, 1364.2,
    "Dos ruinas pequeñas al final del azud. " + PL + " rotula al lado la «Casa de la Aceña de Villachica». Se ven en las fotos aéreas de 1997 y 2017; "
    "en esta última, con el embalse al 26 %, estaban en seco.", 10)
pon("edif", "Azud de la Aceña de Villachica", 1863.5, 1357.5,
    "Azud de piedra en curva, de unos 150 m, entre la orilla oeste y la aceña. Se ve entero en las fotos aéreas de 1997 y 2017.", 10)

# ------------------------------------------------------------------ aceñas y casas del Esla que solo están en el plano
pon("edif", "Aceña del Marco (según el plano antiguo)", 1560.0, 1472.0,
    PL + " rotula aquí la «Aceña del Marco», con sus edificios, y los caminos que bajaban a ella." + SOLO, 100, al_cauce=True)
pon("edif", "Casa de Malpaso (según el plano antiguo)", 1502.0, 1489.5,
    PL + " rotula aquí la «Casa de Malpaso». En " + F97 + ", se ven unas formas claras alineadas en este sitio, que pueden ser sus restos; "
    "en las demás fotos está bajo el agua.", 60)
pon("edif", "Aceña de los Labriegos (según el plano antiguo)", 1350.0, 1730.0,
    "Junto al viaducto del ferrocarril. " + PL + " dibuja aquí la «Casa del Molinero», una «Presa» que cruza el río y el «Camino de la Aceña de los Labriegos», "
    "que baja hasta este sitio." + SOLO, 100, al_cauce=True)
pon("edif", "Casas de una aceña (según el plano antiguo)", 1552.0, 1789.0,
    PL + " dibuja aquí las casas de una aceña, en la orilla este del Esla; el nombre no se lee." + SOLO, 100, al_cauce=True)
pon("edif", "Aceña del Cuevano (según el plano antiguo)", 1180.0, 1881.5,
    PL + " rotula aquí la «Aceña del Cuevano», frente a Manzanal del Barco. El sitio coincide con la punta que hace la orilla, que en las fotos de 1997 y 2017 "
    "queda en seco; no distingo restos. A unos 180 m al suroeste están las dos peñas del Cuevano, que no sé si son restos de esta aceña.", 60)
PENA = ("Una de las dos puntas de un islote de unos 60 m que hay en mitad del embalse, a 35 m una de otra. No sé si son peñas o restos de una obra: " + PLANO + " dibuja la Aceña del Cuevano "
        "a unos 180 m. En " + F17 + " (agua en la cota 657,5), las dos asomaban del agua; en la de 1997, con el embalse más bajo, el islote salía entero y las dos daban sombras largas. "
        "Quedan a ras de agua con el embalse hacia el 27 %, y por encima de ese nivel, justo debajo de la superficie: mucho cuidado al navegar.")
pon("roca", "Peña del Cuevano (la del noroeste)", 1173.7, 1891.4, PENA, 8, za=658.0, zam=1.0)
pon("roca", "Peña del Cuevano (la del sureste)", 1175.9, 1893.4, PENA, 8, za=658.0, zam=1.0)
pon("edif", "Aceña junto a la isla del Pisón (según el plano antiguo)", 1150.0, 1927.0,
    PL + " dibuja aquí una aceña, en la orilla oeste, frente a la «Isla del Pisón» que hacía el río." + SOLO, 100, al_cauce=True)
pon("edif", "Aceña del Médico (según el plano antiguo)", 1130.0, 2128.0,
    PL + " rotula aquí la «Aceña del Médico», con dos edificios y una casa, en la orilla norte del Esla frente a Almendra." + SOLO, 100, al_cauce=True)
pon("edif", "Aceña de Almendra, orilla norte (según el plano antiguo)", 1183.0, 2120.0,
    PL + " dibuja aquí una aceña con su edificio, frente al pueblo de Almendra." + SOLO, 100, al_cauce=True)
pon("edif", "Aceña de Almendra, orilla sur (según el plano antiguo)", 1152.0, 2141.0,
    PL + " dibuja aquí otra aceña, en la orilla del lado de Almendra." + SOLO, 100, al_cauce=True)
pon("edif", "Molino junto a la presa (según el plano antiguo)", 841.5, 2475.0,
    PL + " dibuja aquí un molino en la orilla oeste del Esla, ya en la garganta de la presa. Queda en lo más hondo del embalse." + SOLO, 120, al_cauce=True)
pon("edif", "Aceña junto a la presa (según el plano antiguo)", 852.5, 2482.0,
    PL + " dibuja aquí una aceña en la orilla este del Esla, enfrente del molino. Queda en lo más hondo del embalse." + SOLO, 120, al_cauce=True)
pon("edif", "Aceña del Lugar Viejo (según el plano antiguo)", 862.5, 2543.0,
    PL + " dibuja aquí una aceña, en la orilla este, frente a los parajes de «Manzanal» y «Lugar Viejo» y un poco aguas arriba del puente viejo. "
    "Queda en lo más hondo del embalse." + SOLO, 120, al_cauce=True)

# ------------------------------------------------------------------ molinos del Aliste
pon("edif", "Molino del Castillo de Alba (según el plano antiguo)", 430.0, 1590.0,
    PL + " rotula aquí un molino del Aliste, el de El Castillo de Alba." + SOLO, 100, al_cauce=True)
pon("edif", "Molino del Aliste (según el plano antiguo)", 549.0, 1681.0,
    PL + " dibuja aquí un molino del Aliste." + SOLO, 100, al_cauce=True)
pon("edif", "Molino del Aliste (restos junto al cauce)", 571.5, 1707.0,
    PL + " dibuja aquí un molino del Aliste, y en " + F97 + ", se ve una construcción pequeña pegada al cauce. Al lado cruzaba el río un camino antiguo, "
    "que todavía se sigue a los dos lados en la foto de 2017.", 30)
pon("edif", "Molino del Aliste (según el plano antiguo)", 632.0, 1759.0,
    PL + " dibuja aquí un molino del Aliste, con sus edificios, en el paraje de Valmayor." + SOLO, 100, al_cauce=True)
pon("edif", "Molino de San Lorenzo (según el plano antiguo)", 683.0, 1872.0,
    PL + " rotula aquí el «Molino de San Lorenzo», en la vega del mismo nombre, con una casa y un palomar cerca. En " + F97 + ", se ven en el llano las paredes "
    "de las fincas; el molino no lo distingo. Posición del plano, que puede irse unos 100 m.", 100)
pon("edif", "Molino del Aliste (según el plano antiguo)", 708.0, 1911.0,
    PL + " dibuja aquí un molino del Aliste con su edificio. En " + F97 + ", hay una muesca oscura en el borde de la orilla que puede ser su resto. "
    "Posición del plano, que puede irse unos 100 m.", 100)
pon("edif", "Aceña del Aliste (según el plano antiguo)", 755.0, 1940.0,
    PL + " dibuja aquí una aceña del Aliste. En " + F97 + ", se ve un recinto rectangular en la orilla oeste, a unos 100 m." + SOLO, 100, al_cauce=True)
pon("edif", "Molino y presa del Aliste (según el plano antiguo)", 801.0, 2028.0,
    PL + " dibuja aquí un molino con su «Presa», el último del Aliste antes de La Pueblica." + SOLO, 100, al_cauce=True)

d0 = os.path.dirname(os.path.abspath(__file__)); sal = os.path.join(d0, "extras.json")
E = json.load(open(sal)) if os.path.exists(sal) else {}
E["pois_extra"] = P
E["pois_cambia"] = [
    dict(t="puente", x=1797.1, y=1305.0, n="Puente viejo de la Estrella (1869)", p=10, za=674.0, zam=0.6,
         d="Puente de piedra de la carretera vieja, de unos 245 m, entre Perilla de Castro y San Cebrián de Castro. Según el Archivo Histórico Provincial de Zamora se inauguró en 1869, "
           "dio servicio hasta 1928 y quedó sumergido en 1933; el puente de ahora, 1,2 km aguas arriba, es de ese año. Sigue en pie y entero: se ve en seco en las fotos aéreas de 1997 y "
           "de 2017 (embalse al 26 %), y bajo el agua, como una línea clara, en la de 2023. La cota del tablero la he medido con 140 imágenes de satélite de 2017 a 2026: "
           "el puente destaca sobre el agua con el embalse por debajo de la cota 674 y deja de verse por encima. Según el boletín queda al aire o a ras de agua seis semanas de cada diez; "
           "por encima de ese nivel está justo bajo la superficie, y ahí es un peligro para el barco."),
    dict(t="puente", x=1824.4, y=1382.1, n="Puente de la Estrella",
         d="Puente de la carretera, en servicio. Según el Archivo Histórico Provincial de Zamora se inauguró en 1933 para sustituir al puente viejo, que quedó bajo el embalse "
           "1,2 km aguas abajo." + COTA),
    dict(t="puente", x=1333.9, y=1748.8, n="Viaducto Martín Gil (ferrocarril de Zamora a A Coruña)",
         d="Viaducto del ferrocarril, en servicio. Según la Wikipedia mide 480,91 m, con un arco de hormigón de 192,4 m de luz que fue el mayor del mundo hasta 1953, y lleva la vía "
           "a 110 m sobre el fondo del embalse; se inauguró en 1942 y el primer tren oficial pasó en 1952." + COTA),
    dict(t="puente", x=2012.4, y=327.9, n="Puente Quintos",
         d="Puente de piedra de la carretera, en servicio. Según el Archivo Histórico Provincial de Zamora se proyectó en 1919 y se acabó en 1924." + COTA),
    dict(t="puente", x=1158.1, y=1951.2, n="Puente antiguo de Manzanal del Barco",
         d="Puente antiguo de la carretera sobre el embalse. Sigue en pie, al lado del puente nuevo. Nombre según OpenStreetMap." + COTA),
    dict(t="puente", x=1158.5, y=1954.1, n="Puente nuevo de Manzanal del Barco",
         d="Puente de la carretera, en servicio. Según Structurae mide 479 m, con un vano central de 190 m, y se terminó en 2007." + COTA),
    dict(t="puente", x=857.8, y=2589.5, n="Puente de Ricobayo (N‑122)",
         d="Puente de arco de la N‑122, unos 950 m aguas arriba de la presa. Según la Wikipedia en inglés mide 219 m y pasa a 23 m sobre el embalse lleno." + COTA),
]
E["lineas_extra"] = [
    dict(n="Carretera vieja del puente de la Estrella (orilla norte)", pts=[[1821, 1270], [1815, 1278], [1810, 1283], [1806, 1288], [1803, 1293], [1801, 1298], [1799.8, 1300.4]]),
    dict(n="Carretera vieja del puente de la Estrella (orilla sur)", pts=[[1791.7, 1314.7], [1791.2, 1318], [1791.7, 1323], [1792.6, 1329], [1793.6, 1334], [1794.6, 1339]]),
    dict(n="Puente de Castrotorafe (línea de las pilas)", pts=[[1891.7, 1222.7], [1895.7, 1222.0], [1899.5, 1221.3], [1904.6, 1221.0]]),
    dict(n="Calleja entre paredes de La Pueblica", pts=[[863.9, 2134.3], [863.6, 2136.5], [863.3, 2138.2], [862.7, 2140.3], [862.25, 2141.6], [862.2, 2143.0], [862.5, 2144.3], [863.4, 2145.0], [864.6, 2145.5]]),
    dict(n="Pared de piedra de La Pueblica", pts=[[862.3, 2141.5], [863.5, 2142.3], [865.2, 2143.4]]),
    dict(n="Camino antiguo que cruzaba el Aliste", pts=[[560.0, 1709.0], [566.0, 1709.5], [571.5, 1709.7], [577.5, 1710.0]]),
]
json.dump(E, open(sal, "w"), ensure_ascii=False, indent=1)
print(sal, len(P), "marcas a mano;", len(E["pois_cambia"]), "cambios;", len(E["lineas_extra"]), "líneas;", "tramos_pesca" in E and "tramos_pesca conservados" or "SIN tramos_pesca")
