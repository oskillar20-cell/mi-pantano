"""Mequinenza: lo puesto a mano. Añade pois_extra, pois_cambia y lineas_extra a dat/mequinenza/extras.json (lo lee monta_c.py)
y conserva lo que ya hubiera.
Las obras de la presa empezaron en 1957 y el embalse empezó a llenarse a finales de 1965 (Wikipedia en inglés): el mapa 1:50.000 antiguo del IGN (primera edición) y la foto aérea de 1956 enseñan el valle del Ebro sin embalsar.
Los cuadrados rojos del mapa que caen dentro del embalse lleno los saca p/mtn_rojo.py (197) y se han mirado uno a uno en la foto de 1956 (p/mtn_hoja.py);
los que en 2006 quedaban en seco (embalse a la cota 108,5), también en esa foto. El mapa se va entre 30 y 100 m respecto a la foto, así que solo van uno a uno,
con su posición de la foto, las obras que se reconocen; el resto va agrupado por caseríos, con la posición del mapa y un margen de 100 m.
Las posiciones van en celdas del marco (15 m). Notas de trabajo: extra_notas.md.
Uso: python3 dat/mequinenza/extras.py"""
import json, os

MAPA = "el mapa antiguo del IGN (de antes del embalse)"
ML = MAPA[0].upper() + MAPA[1:]
F56 = "la foto aérea de 1956"
F06 = "la foto aérea de 2006, con el embalse a la cota 108,5 (el 48 %)"
COTA = " La cota es la del fondo, no la del tablero."
P = []
def pon(t, n, x, y, d, p=30, **k):
    P.append(dict(t=t, n=n, x=x, y=y, d=d, p=p, **k))

# ------------------------------------------------------------------ lo que sigue en pie o se llega a ver
pon("edif", "Ruinas de la Torre de Baños (paredes en pie)", 1561.6, 1421.8,
    "Ruinas de una finca grande que " + MAPA + " rotula «Torre de Baños». En " + F56 + " se ve entera, con sus naves y corrales alrededor de un patio. "
    "Quedó en la misma orilla del embalse y la nave mayor, de unos 45 m de largo, sigue con las paredes en pie y sin tejado: en las fotos aéreas de 2009 y de 2018, "
    "con el embalse casi lleno (cotas 119,75 y 120,75), las paredes asomaban del agua, y en " + F06 + ", estaba toda en seco. "
    "Hay más muros y restos a lo largo de unos 200 m de orilla, hacia el este. Cuidado al arrimarse con el barco: son muros dentro del agua.", 15, siempre=True)
pon("edif", "Granja de dos naves (restos)", 1724.1, 1288.1,
    "En " + F56 + " hay aquí una granja con dos naves largas, una junto a otra, y una caseta al lado; " + MAPA + " dibuja un edificio. "
    "En " + F06 + ", se veían en el suelo las plantas de las dos naves, de unos 40 m, y un resto en pie de la caseta, unos 50 m al este.", 15)
pon("edif", "Palacio de Chacón (restos)", 1844.6, 1387.3,
    ML + " rotula aquí el «Palacio de Chacón». En " + F56 + " es una casa grande de varios cuerpos, entre huertos; en " + F06 + ", se veían en el suelo las líneas de sus muros.", 20)

# ------------------------------------------------------------------ Chiprana: el azud de la esclusa, las fábricas y la venta
pon("edif", "Azud antiguo aguas arriba de Chiprana", 1505.0, 1356.9,
    "Azud antiguo del Ebro. " + ML + " lo rotula «Presa», con la «Casilla de la Esclusa» en la orilla sur; por el nombre, debía de tener una esclusa para el paso de las barcas. "
    "En " + F56 + " se ve como una línea de espuma de más de 350 m, muy tendida, casi a lo largo del río, con un canal entre islas de soto por el lado sur. "
    "En " + F06 + ", por aquí corría el río y el azud no se distingue: no sé si sigue entero o lo tapa el limo. La línea dibujada es la de la foto de 1956.", 30)
pon("edif", "Casilla de la Esclusa (mapa antiguo)", 1511.3, 1368.5,
    ML + " rotula aquí la «Casilla de la Esclusa», en la orilla sur, junto al azud. En " + F56 + " se ve el edificio; en " + F06 + ", no se distingue. "
    "Posición del mapa, que puede irse unos 60 m.", 60)
pon("edif", "Tinte y fábrica de luz de Chiprana (mapa antiguo)", 1594.0, 1350.0,
    ML + " dibuja aquí, en la orilla del Ebro junto a Chiprana, un edificio grande con el rótulo «Tinte y F.ca de luz», y tres azudes («presas») que cruzan el río, "
    "uno aguas arriba y dos aguas abajo, hacia la «F.ca de hilados», que queda fuera del embalse. En " + F56 + " se ve una construcción clara en este sitio; "
    "los azudes no los distingo en ninguna foto. Posición del mapa, que puede irse unos 60 m.", 60)
pon("edif", "Venta del Regallo (mapa antiguo)", 1547.0, 1461.5,
    ML + " rotula aquí la «Venta del Regallo», en la carretera vieja, donde cruzaba el río Regallo. En " + F56 + " se ven la carretera y un edificio alargado unos 80 m al nordeste; "
    "en " + F06 + ", se sigue el trazado de la carretera por el fango y del edificio no distingo nada. Posición del mapa, que puede irse unos 80 m.", 80)

# ------------------------------------------------------------------ Caspe: pasos del río
pon("puente", "Pontón de la carretera vieja de Caspe", 2015.7, 1332.7,
    "En " + F56 + " se ve aquí un pontón de la carretera vieja, que salvaba un barranco antes de llegar al puente de Caspe; " + MAPA + " dibuja la carretera por este sitio. "
    "En " + F06 + ", el barranco estaba en seco y lleno de acarreos, y del pontón no distingo nada." + COTA, 40)
pon("puente", "Paso de la barca (mapa antiguo)", 2381.0, 1424.0,
    ML + " rotula «Barca» en el camino que baja hasta esta orilla, con una casa junto al río: era un paso del Ebro en barca. "
    "No queda nada construido a la vista: es el sitio del paso, llevado al cauce antiguo.", 100, al_cauce=True)
pon("edif", "Noria (mapa antiguo)", 2239.7, 1319.3,
    ML + " dibuja aquí una «Noria», en la orilla norte del Ebro. En " + F56 + " no la distingo con seguridad. Posición del mapa, que puede irse unos 100 m.", 100)
pon("edif", "Mina (mapa antiguo)", 3777.9, 540.8,
    ML + " dibuja aquí el símbolo de una mina, con el rótulo «Mina», en la ladera de la orilla sur. Posición del mapa, que puede irse unos 100 m.", 100)

# ------------------------------------------------------------------ casas, torres y mases del mapa antiguo, por caseríos
# (x, y del edificio más céntrico, edificios, metros hasta el más alejado, rótulo del mapa, nombre de la marca, se ve en la foto de 1956)
GEN = [
    (1138.0, 1245.4, 1, 0, None, None, True),
    (1151.4, 1245.0, 1, 0, None, None, True),
    (1547.5, 1332.7, 1, 0, None, None, True),
    (1691.0, 1304.9, 2, 80, None, None, True),
    (1705.1, 1265.2, 1, 0, None, None, True),
    (1758.1, 1413.5, 2, 120, 'Torres de Alcalán', 'Torres de Alcalán', True),
    (1757.8, 1393.7, 1, 0, 'Torres de Alcalán', 'Torres de Alcalán', True),
    (1766.3, 1296.2, 1, 0, None, None, False),
    (1775.3, 1308.8, 1, 0, None, None, False),
    (1801.9, 1441.8, 1, 0, None, None, False),
    (1873.3, 1362.8, 3, 80, 'Mases', 'Mases junto al Palacio de Chacón', False),
    (1910.8, 1330.8, 1, 0, None, None, False),
    (1926.0, 1331.2, 1, 0, None, None, False),
    (1939.6, 1355.5, 3, 100, 'Mas de Juanet', 'Mas de Juanet', True),
    (1963.0, 1446.4, 1, 0, None, None, False),
    (1979.3, 1468.6, 1, 0, None, None, False),
    (1982.2, 1412.3, 1, 0, 'Casilla', 'Casilla junto al puente de Caspe', True),
    (1982.9, 1401.1, 1, 0, 'Torre', 'Torre junto al puente de Caspe', False),
    (1999.6, 1416.7, 1, 0, None, None, False),
    (2089.2, 1450.3, 1, 0, 'Ermita de S. Bartolomé', 'Ermita de San Bartolomé', True),
    (2104.1, 1430.5, 1, 0, None, None, False),
    (2107.3, 1448.2, 1, 0, None, None, False),
    (2155.7, 1417.6, 1, 0, None, None, False),
    (2156.8, 1464.2, 1, 0, None, None, False),
    (2161.9, 1472.8, 1, 0, None, None, False),
    (2204.0, 1395.0, 1, 0, None, None, True),
    (2227.5, 1359.7, 1, 0, None, None, True),
    (2229.3, 1323.4, 1, 0, None, None, False),
    (2230.9, 1448.7, 2, 110, None, None, False),
    (2231.4, 1370.8, 1, 0, None, None, True),
    (2236.2, 1356.6, 1, 0, None, None, True),
    (2239.7, 1348.3, 1, 0, None, None, True),
    (2239.8, 1070.7, 1, 0, None, None, False),
    (2242.6, 1051.4, 1, 0, None, None, False),
    (2252.1, 1344.1, 2, 110, None, None, True),
    (2264.4, 1127.9, 2, 100, None, None, True),
    (2266.4, 1117.8, 1, 0, None, None, True),
    (2269.5, 1143.7, 2, 80, None, None, True),
    (2270.3, 1092.6, 1, 0, None, None, True),
    (2271.5, 1058.3, 1, 0, None, None, True),
    (2272.8, 1048.7, 1, 0, None, None, True),
    (2284.1, 1018.5, 1, 0, None, None, True),
    (2298.4, 1268.4, 1, 0, None, None, False),
    (2300.0, 1379.9, 1, 0, None, None, True),
    (2306.1, 1396.6, 4, 160, None, None, True),
    (2303.2, 1417.9, 2, 120, None, None, False),
    (2310.1, 986.5, 2, 130, 'Torre de Albiac', 'Torre de Albiac', False),
    (2319.8, 1439.3, 3, 130, None, None, False),
    (2330.6, 1278.0, 1, 0, None, None, False),
    (2338.5, 1454.4, 1, 0, 'Torre de Ballester', 'Torre de Ballester', False),
    (2341.6, 1415.4, 1, 0, None, None, False),
    (2350.4, 978.5, 3, 50, 'Casas', 'Casas de La Herradura', True),
    (2369.9, 995.0, 4, 160, 'Casas', 'Casas de La Herradura', True),
    (2364.8, 1322.8, 1, 0, None, None, True),
    (2372.6, 1015.2, 1, 0, None, None, False),
    (2376.0, 1427.2, 1, 0, None, None, False),
    (2377.0, 1330.7, 1, 0, None, None, False),
    (2377.1, 1006.1, 1, 0, None, None, True),
    (2379.4, 1114.5, 1, 0, None, None, True),
    (2381.2, 1018.6, 1, 0, None, None, True),
    (2381.2, 1101.4, 1, 0, None, None, False),
    (2384.3, 1061.3, 2, 110, None, None, True),
    (2383.6, 1030.1, 1, 0, None, None, True),
    (2384.8, 1044.9, 2, 70, None, None, True),
    (2392.5, 1232.5, 2, 80, None, None, True),
    (2398.3, 1269.6, 1, 0, 'Casa de Mirabete', 'Casa de Mirabete', False),
    (2398.6, 1121.7, 1, 0, None, None, False),
    (2404.4, 1207.6, 1, 0, None, None, True),
    (2405.7, 1284.8, 1, 0, None, None, False),
    (2407.9, 1458.1, 1, 0, None, None, False),
    (2417.2, 1200.7, 1, 0, None, None, False),
    (2431.3, 1191.1, 2, 70, None, None, False),
    (2434.1, 1312.5, 1, 0, 'Torre de los Frailes', 'Torre de los Frailes', True),
    (2446.1, 1183.2, 2, 90, None, None, False),
    (2467.2, 1128.2, 1, 0, 'Torres', None, True),
    (2468.7, 1164.0, 1, 0, 'Torre de Pellón', 'Torre de Pellón', True),
    (2476.2, 1131.5, 1, 0, 'Torres', None, True),
    (2484.8, 1322.2, 1, 0, None, None, False),
    (2488.5, 1140.5, 1, 0, 'Torres', None, True),
    (2509.5, 1315.1, 1, 0, None, None, False),
    (2515.7, 1160.0, 1, 0, None, None, False),
    (2526.4, 1226.2, 1, 0, None, None, False),
    (2529.5, 1242.9, 1, 0, None, None, False),
    (2546.3, 1151.6, 1, 0, None, None, False),
    (2569.3, 1169.0, 1, 0, None, None, False),
    (2581.3, 1154.3, 1, 0, None, None, False),
    (2582.4, 1166.6, 1, 0, None, None, False),
    (2599.8, 1145.9, 1, 0, None, None, False),
    (2617.4, 1137.5, 1, 0, None, None, False),
    (2647.5, 1238.6, 1, 0, None, None, False),
    (2806.8, 782.9, 1, 0, None, None, False),
    (2849.0, 939.9, 1, 0, 'Torre de Rocanes', 'Torre de Rocanes', False),
    (2880.2, 969.0, 1, 0, 'Casa de La Magdalena', 'Casa de La Magdalena', True),
    (2892.2, 902.0, 1, 0, None, None, True),
    (2917.5, 720.6, 1, 0, None, None, False),
    (2926.2, 737.3, 1, 0, None, None, False),
    (2931.9, 995.6, 1, 0, None, None, True),
    (2945.2, 656.8, 1, 0, None, None, True),
    (2951.5, 800.2, 2, 60, None, None, True),
    (2963.9, 985.1, 1, 0, None, None, True),
    (2965.5, 635.2, 1, 0, None, None, True),
    (2968.2, 568.8, 1, 0, None, None, False),
    (2973.0, 849.6, 1, 0, None, None, False),
    (2980.1, 871.4, 1, 0, None, None, False),
    (2982.4, 882.4, 1, 0, None, None, False),
    (2986.5, 494.8, 1, 0, None, None, False),
    (2993.8, 471.6, 1, 0, None, None, False),
    (3039.2, 417.6, 1, 0, None, None, False),
    (3061.0, 402.6, 1, 0, None, None, False),
    (3079.3, 342.3, 1, 0, None, None, True),
    (3091.2, 365.3, 4, 70, None, None, True),
    (3098.5, 388.7, 2, 60, None, None, True),
    (3156.2, 361.0, 1, 0, None, None, False),
    (3250.2, 255.9, 1, 0, 'Mas del Mallorquín', 'Mas del Mallorquín', False),
    (3250.6, 343.0, 1, 0, None, None, False),
    (3254.5, 332.3, 1, 0, None, None, False),
    (3298.5, 367.3, 1, 0, None, None, False),
    (3344.1, 316.9, 1, 0, None, None, False),
    (3359.6, 304.0, 1, 0, None, None, False),
    (3506.0, 300.7, 2, 100, None, None, False),
    (3523.0, 301.9, 1, 0, None, None, False),
    (3579.7, 319.9, 1, 0, None, None, False),
    (3627.3, 351.0, 1, 0, 'Mas Fornos', 'Mas Fornos', False),
    (3628.4, 394.4, 1, 0, None, None, False),
    (3638.4, 395.1, 1, 0, None, None, False),
    (3700.0, 465.9, 2, 130, None, None, False),
    (3702.4, 486.6, 4, 120, None, None, False),
    (3722.1, 516.2, 4, 160, None, None, False),
    (3717.8, 446.8, 1, 0, None, None, False),
    (3744.6, 530.5, 1, 0, None, None, False),
    (3764.6, 533.3, 1, 0, None, None, False),
    (3782.7, 534.6, 1, 0, None, None, False),
]
for x, y, n, ext, rot, nom, vis in GEN:
    if n == 1:
        d = ML + " dibuja aquí un edificio" + (f", con el rótulo «{rot}»" if rot else "") + "."
        d += " En " + F56 + " se ve el edificio cerca de este punto." if vis else ""
        nombre = nom or "Edificio"
    else:
        d = ML + f" dibuja aquí {n} edificios" + (f", con el rótulo «{rot}»" if rot else "") + f", repartidos en unos {ext} m alrededor de este punto."
        d += " En " + F56 + " se ven las casas cerca de este punto." if vis else ""
        nombre = nom or f"{n} edificios"
    pon("edif", nombre + " (mapa antiguo)", x, y, d + " Posición del mapa, que puede irse hasta 100 m.", max(100, min(ext, 150)))

d0 = os.path.dirname(os.path.abspath(__file__)); sal = os.path.join(d0, "extras.json")
E = json.load(open(sal)) if os.path.exists(sal) else {}
E["pois_extra"] = P
E["pois_cambia"] = [
    dict(t="puente", x=1996.7, y=1408.1, n="Puente de la carretera sobre el Ebro (junto a Caspe)",
         d="Puente de la carretera, en servicio, de unos 420 m según OpenStreetMap. En el mismo sitio había ya un puente antes del embalse: " + MAPA + " lo dibuja y en " + F56 +
           " se ve entero, con muchos ojos y unos 250 m de largo. En las fotos de ahora solo se ve el puente nuevo: no sé si el viejo se desmontó o quedó debajo." + COTA),
    dict(t="puente", x=1577.0, y=1335.2, n="Puente de Chiprana sobre el Ebro",
         d="Puente de la carretera, en servicio, junto a Chiprana. No está en " + F56 + " y sí en la de 2006. " + ML + " dibuja en esta misma línea uno de los azudes "
           "de las fábricas de Chiprana, que no se distingue en ninguna foto." + COTA),
]
E["lineas_extra"] = [
    dict(n="Azud antiguo aguas arriba de Chiprana (línea de la foto de 1956)", pts=[[1492, 1358.5], [1500, 1357.1], [1505, 1356.8], [1510, 1356.4], [1513, 1355.6], [1516, 1355.5]]),
    dict(n="Carretera vieja junto a la Venta del Regallo", pts=[[1536, 1470.3], [1541, 1469.5], [1546, 1468.3], [1552, 1467.0], [1558, 1466.0]]),
]
json.dump(E, open(sal, "w"), ensure_ascii=False, indent=1)
print(sal, len(P), "marcas a mano;", len(E["pois_cambia"]), "cambios;", len(E["lineas_extra"]), "líneas")
