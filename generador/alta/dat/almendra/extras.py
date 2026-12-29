"""Almendra: lo puesto a mano. Añade pois_extra, pois_cambia y lineas_extra a dat/almendra/extras.json (lo lee monta_c.py)
y conserva lo que ya hubiera (tramos_pesca).
Todo sale del mapa del IGN de antes del embalse (MTN50, 1.ª edición), de la foto aérea de 1956-57 y de la de 2017 (PNOA 2017,
con el agua a unos 699,5 m, el 39 %). Las posiciones van en celdas del marco (10 m). Notas de trabajo: extra_notas.md.
Uso: python3 dat/almendra/extras.py"""
import json, os

MAPA = "el mapa del IGN de antes del embalse"
F17 = "la foto aérea de 2017, con el embalse al 39 %"
COTA = " La cota es la del fondo, no la del tablero."
EST = " Posición tomada del mapa."
P = []
def pon(t, n, x, y, d, p=30, **k):
    P.append(dict(t=t, n=n, x=x, y=y, d=d, p=p, **k))

# ------------------------------------------------------------------ Argusino
pon("edif", "Pueblo de Argusino", 635.5, 799.5,
    "Pueblo de Sayago que quedó bajo el embalse. Lo desalojaron y lo arrasaron el 17 de septiembre de 1967, y la iglesia se voló con dinamita (datos de la Wikipedia), "
    "así que no quedan casas en pie: quedan cimientos, solares y las paredes de piedra de las cortinas. Sale entero en " + MAPA + " y en la foto aérea de 1956; "
    "el caserío ocupaba unos 450 por 650 m y esta marca está en el centro. La parte alta asoma cuando el agua baja de unos 695 m (35 %): según el boletín pasó en 2012, 2013, "
    "2018, 2022 y 2026, y en septiembre de 2022, con el agua a unos 684 m (25 %), debió de quedar fuera casi todo. "
    "Los antiguos vecinos se juntan el primer domingo de mayo en la ermita de la orilla.", 30)
pon("edif", "Casas de Argusino (parte alta)", 640.0, 786.5,
    "Casas del norte del pueblo, las más altas. Están en " + MAPA + " y en la foto aérea de 1956. Son lo primero que asoma cuando el embalse baja de unos 695 m (35 %).", 30)
pon("edif", "Casas de Argusino (parte baja)", 626.0, 824.5,
    "Grupo de casas del sur del pueblo, el más bajo. Está en " + MAPA + " y en la foto aérea de 1956. Fondo estimado: ninguna imagen de satélite lo ha pillado en seco.", 30)
pon("edif", "Cementerio de Argusino", 653.0, 768.5,
    "Recinto de tapias de unos 35 por 30 m, al norte del pueblo. El mapa del IGN de antes del embalse lo rotula «Cem.º» y se ve en la foto aérea de 1956. "
    "Las tapias siguen ahí: en la foto de 2017, con el agua a unos 699,5 m (39 %), estaban justo en la orilla.", 15)
for x, y in ((647.0, 836.0), (637.5, 852.5), (631.0, 869.0)):
    pon("edif", "Molino del arroyo de Argusino", x, y,
        "El mapa del IGN de antes del embalse rotula «Molinos» en el arroyo que bajaba del pueblo y dibuja aquí una construcción. Posición tomada del mapa.", 60)

# ------------------------------------------------------------------ carreteras viejas, puentes y pasos
pon("puente", "Puente de la Berna (carretera vieja)", 358.5, 1449.0,
    "Puente de la carretera de antes del embalse sobre el regato. El mapa del IGN lo rotula «Puente de la Berna», junto al kilómetro 65, y en la foto aérea de 1956 "
    "se ve la carretera, recta, cruzando por él. La carretera de ahora da un rodeo y esta quedó dentro del embalse: kilómetro y medio bajo el agua, con el puente en lo más hondo. "
    "No sé si sigue en pie: en las fotos con el embalse bajo no llega a asomar." + COTA, 20)
pon("puente", "Puente viejo de la carretera (regato del Villar)", 786.2, 1744.9,
    "Puente de la carretera de antes del embalse (kilómetro 60 en el mapa del IGN) sobre el regato del Villar. Se ve en la foto aérea de 1956 y sigue en pie: en la de 2017, "
    "con el embalse al 39 %, estaba fuera del agua, sobre su terraplén. La carretera de ahora pasa por el puente nuevo de al lado." + COTA, 15)
pon("puente", "Puente viejo de la carretera (arroyo del Cadozo)", 631.8, 302.3,
    "Puente de unos 60 m de la carretera de antes del embalse (kilómetro 50 en el mapa del IGN) sobre el arroyo del Cadozo. Se ve en la foto aérea de 1956 y sigue en pie: "
    "en la de 2017, con el embalse al 39 %, estaba fuera del agua, con la carretera vieja a los dos lados. La carretera de ahora (CL‑527) cruza unos 650 m aguas arriba." + COTA, 15)
pon("puente", "Puente viejo del camino sobre el Tormes", 1141.2, 1439.5,
    "El mapa del IGN de antes del embalse dibuja aquí un puente por el que un camino cruzaba el Tormes, con construcciones a las dos orillas (por el sitio, una aceña). "
    "En la foto aérea de 1956 se ve el paso: una línea recta y clara de orilla a orilla." + COTA, 25)
pon("puente", "Puente antiguo del Tormes (según el mapa)", 319.5, 950.5,
    "El mapa del IGN de antes del embalse dibuja aquí un puente sobre el Tormes y rotula el sitio «del Puente», con construcciones a las dos orillas. "
    "En la foto aérea de 1956 no distingo el tablero, solo peñas a los dos lados del río: puede que ya estuviera caído. Queda a más de 100 m con el embalse lleno.", 60)
pon("puente", "Paso de la barca (carretera vieja)", 1402.0, 1588.0,
    "La carretera de antes del embalse (kilómetro 40 en el mapa del IGN) cruzaba aquí el Tormes sin puente: en la foto aérea de 1956 baja al río por las dos orillas, "
    "con una barra de grava al lado, y los parajes de alrededor se llaman El Barco, Camino del Barco y Nava del Barco. Lo normal es que se pasara en barca; "
    "no lo he podido confirmar.", 80, al_cauce=True)
pon("puente", "Pasaderas de un camino", 1710.0, 2111.2,
    "Hilera de piedras de unos 40 m que llega hasta el cauce: unas pasaderas o un murete. Se ve en la foto aérea de 2017, con el embalse al 39 %; "
    "el mapa del IGN de antes del embalse dibuja un puente de camino unos 80 m al sur.", 20)
pon("puente", "Pontón de un camino (según el mapa)", 297.0, 1548.0,
    "El mapa del IGN de antes del embalse dibuja aquí un puente pequeño por el que un camino cruzaba el regato, y en la foto aérea de 1956 se ve el camino llegar al cauce. "
    "Posición tomada del mapa.", 40)
pon("puente", "Pontón de un camino (según el mapa)", 393.0, 1253.0,
    "El mapa del IGN de antes del embalse dibuja aquí un puente pequeño por el que un camino cruzaba el regato. Va en una garganta: posición tomada del mapa.", 60)
pon("puente", "Pontón de piedra de La Aceña", 2045.0, 1909.3,
    "En la foto aérea de 2017, con el agua a unos 699,5 m (39 %), se ve un paso recto de unos 30 m que cruza la boca del regato, entre las ruinas de La Aceña y el río; "
    "parece un pontón de piedra. En la foto de 1956 lo tapan los árboles.", 15)

# ------------------------------------------------------------------ aceñas del Tormes, de la presa hacia arriba
ACE = "Aceña (molino de río) del Tormes con este nombre en " + MAPA + ". "
pon("edif", "Aceña del Pisón y Batán", 248.5, 910.5,
    ACE + "Dibuja tres construcciones en la orilla derecha, a poco más de 1 km de la presa. Es de lo más hondo del embalse." + EST, 60)
pon("edif", "Aceña de Abajo", 244.0, 927.0, ACE + "En la orilla izquierda, casi enfrente de la del Pisón y Batán." + EST, 60)
pon("edif", "Aceña (sin nombre en el mapa)", 291.0, 947.0,
    "El mapa del IGN de antes del embalse dibuja aquí una construcción en la orilla del Tormes, sin rótulo; por el sitio, otra aceña." + EST, 60)
pon("edif", "Construcciones de Los Pasaderos", 472.5, 1027.5,
    "El mapa del IGN de antes del embalse rotula este sitio «Los Pasaderos» y dibuja dos construcciones junto al río. Unos pasaderos son piedras puestas para cruzar a pie: "
    "aquí se pasaba el Tormes, puede que sobre el azud de una aceña; no lo he podido confirmar." + EST, 60)
pon("edif", "Construcción (según el mapa)", 578.0, 1007.0,
    "El mapa del IGN de antes del embalse dibuja aquí una construcción en la orilla derecha del Tormes, sin rótulo." + EST, 60)
pon("edif", "Aceña del Tumbo", 616.5, 1031.0,
    ACE + "Dibuja varias construcciones juntas y otra unos 200 m río arriba." + EST, 60)
pon("edif", "Aceña (sin nombre en el mapa)", 652.0, 1089.0,
    "El mapa del IGN de antes del embalse dibuja aquí construcciones a las dos orillas del Tormes, sin rótulo; por el sitio, otra aceña con su azud." + EST, 60)
pon("edif", "Aceña de Salce", 788.5, 1187.5, ACE + "Al lado rotula la «Casa del Molinero»." + EST, 50)
pon("edif", "Aceña del Caño", 1000.0, 1371.0, ACE + "Ya la daba por arruinada: la rotula «(ruinas)»." + EST, 60)
pon("edif", "Aceña de Val de los Lobos", 1047.0, 1388.5, ACE.rstrip() + EST, 50)
pon("edif", "Caseta (según el mapa)", 1141.0, 1469.0,
    "El mapa del IGN de antes del embalse dibuja aquí una construcción pequeña, unos 300 m al sur del puente viejo del camino. Posición tomada del mapa.", 60)
pon("edif", "Aceña de Falla Llana", 1191.0, 1470.0, ACE + "El paraje de al lado se sigue llamando Falla Llana." + EST, 60)
pon("edif", "Aceñas del Barco", 1356.0, 1565.0,
    ACE + "Estaban en la orilla derecha, junto a la carretera vieja que bajaba al paso de la barca. Posición tomada del mapa.", 50)
pon("edif", "Aceñas del Morcillo", 1441.0, 1576.0, ACE + "Posición tomada del mapa.", 50)
for x, y in ((1516.0, 1617.0), (1542.0, 1647.0)):
    pon("edif", "Aceña (sin más nombre en el mapa)", x, y,
        "El mapa del IGN de antes del embalse rotula aquí «Aceña», sin más nombre, y dibuja la construcción en el río." + EST, 60)
pon("edif", "Aceña de Mina", 1716.0, 1789.0,
    ACE + "Dibuja tres construcciones: una en cada orilla y otra en la isla que hacía aquí el río." + EST, 80)
pon("edif", "Aceña del Ángel", 1725.8, 1797.0, ACE + "Va unos 100 m río arriba de la de Mina." + EST, 80)
pon("cerca", "Corrales de piedra junto a la Aceña del Ángel", 1714.2, 1807.6,
    "Corrales de piedra, de unos 50 por 25 m, que se ven en la foto aérea de 1956. Las paredes siguen en pie: en la foto de 2017, con el agua a unos 699,5 m (39 %), "
    "asomaban a ras de agua en mitad del embalse, junto a unas peñas. Cuidado al navegar por aquí con el embalse por debajo de la mitad.", 15)
pon("edif", "Aceña del Estudiante", 1760.0, 1856.0, ACE + "Dibuja una construcción en el río y otra unos 100 m al suroeste, en la ladera." + EST, 60)
pon("edif", "Ruinas de Estacas", 1875.5, 1915.5,
    "Caserío abandonado que el mapa del IGN de antes del embalse ya rotulaba «Estacas (Ruinas)», con el signo de una ermita unos 100 m al norte. Siguen las paredes: "
    "en " + F17 + ", se veían fuera del agua las casas, una pared recta de más de 200 m y las cercas. Asoman cuando el embalse baja de unos 717 m (dos tercios).", 20)
pon("edif", "Ruinas de Estacas (casas del oeste)", 1867.7, 1917.5,
    "Otro grupo de casas de Estacas, unos 80 m al oeste. Sus paredes se ven en la foto aérea de 1956 y, fuera del agua, en la de 2017 (embalse al 39 %).", 20)
pon("cerca", "Corral redondo de Estacas", 1873.6, 1927.5,
    "Construcción redonda de unos 20 m (una era o un corral) junto a las ruinas de Estacas. Se ve en la foto aérea de 1956 y en la de 2017, con el embalse al 39 %.", 15)
pon("edif", "Aceña de Estacas (según el mapa)", 1895.0, 1942.0,
    "El mapa del IGN de antes del embalse dibuja una construcción en la orilla del Tormes, al pie de las ruinas de Estacas; por el sitio, su aceña. Posición tomada del mapa.", 60)
pon("edif", "Ruinas de El Pepino", 1679.0, 1851.5,
    "Casas con corrales que el mapa del IGN de antes del embalse rotula «El Pepino»; se ven en la foto aérea de 1956. Siguen las paredes: en " + F17 + ", estaban fuera del agua.", 20)
pon("cerca", "Corral redondo de El Pepino", 1684.8, 1847.7,
    "Corral redondo de unos 25 m junto a las ruinas de El Pepino. Se ve en la foto aérea de 1956 y en la de 2017, con el embalse al 39 %.", 15)
pon("edif", "Aceña de La Aceña (según el mapa)", 2042.0, 1917.0,
    "El mapa del IGN de antes del embalse dibuja una construcción en la orilla del Tormes, en el paraje que todavía se llama La Aceña. Posición tomada del mapa.", 60)
pon("edif", "Ruinas de La Aceña", 2060.5, 1908.3,
    "Construcción con corral cercado, de unos 60 por 30 m. Está en " + MAPA + " y en la foto aérea de 1956, y sus paredes siguen en pie: en " + F17 + ", estaban fuera del agua.", 15)

# ------------------------------------------------------------------ molinos de los arroyos
pon("edif", "Molino de Valdebarra", 443.0, 566.0,
    "Molino con este nombre en " + MAPA + ", en el arroyo del Cadozo. Dibuja dos construcciones, una a cada lado del arroyo. Posición tomada del mapa.", 50)
GARG = " Va metido en una garganta: la posición es la del mapa y la cota puede cambiar bastante en pocos metros."
pon("edif", "Molino de Abajo", 381.0, 1084.0, "Molino con este nombre en " + MAPA + ", en el regato que entra al Tormes por la izquierda." + GARG, 80)
pon("edif", "Molino de Arriba", 377.0, 1198.0, "Molino con este nombre en " + MAPA + ", en el mismo regato que el Molino de Abajo, algo más de 1 km aguas arriba." + GARG, 60)
pon("edif", "Molino (sin nombre en el mapa)", 394.0, 1192.0,
    "El mapa del IGN de antes del embalse dibuja aquí otra construcción en el recodo del regato, unos 170 m al este del Molino de Arriba, sin rótulo." + GARG, 60)
pon("edif", "Construcción junto al regato (según el mapa)", 327.0, 1493.0,
    "El mapa del IGN de antes del embalse dibuja aquí una construcción grande junto al regato, unos 500 m aguas arriba del Puente de la Berna; en la foto aérea de 1956 se ve "
    "un cercado pequeño. No sé si era un molino.", 60)
pon("edif", "Molino de La Represada (según el mapa)", 1298.0, 1317.0,
    "El mapa del IGN de antes del embalse dibuja aquí una construcción junto a la rivera, en el paraje de La Represada (el nombre habla de una represa); por el sitio, un molino. "
    "Posición tomada del mapa.", 50)
pon("edif", "Construcciones junto a la rivera (según el mapa)", 1800.0, 1454.0,
    "El mapa del IGN de antes del embalse dibuja aquí dos construcciones pegadas a la rivera; por el sitio, un molino. Posición tomada del mapa.", 60)
pon("edif", "Molino Casero", 1090.0, 812.0,
    "Molino con este nombre en " + MAPA + ", en el arroyo de las Huelgas de Salce. Queda en la cola del brazo de Salce, a poca agua incluso con el embalse lleno.", 40)
pon("edif", "Molino de Abajo (Salce)", 1029.0, 1019.0,
    "Molino con este nombre en " + MAPA + ", en el arroyo de las Huelgas de Salce, aguas abajo del pueblo. Posición tomada del mapa.", 40)
pon("edif", "Caseta (según el mapa)", 192.0, 694.0,
    "El mapa del IGN de antes del embalse dibuja y rotula aquí una caseta; en la foto aérea de 1956 se ve una construcción pequeña.", 50)
pon("edif", "Casa (según el mapa)", 224.0, 615.0,
    "El mapa del IGN de antes del embalse dibuja aquí una casa; en la foto aérea de 1956 queda entre árboles.", 50)
pon("edif", "Construcción (según el mapa)", 713.0, 695.0,
    "El mapa del IGN de antes del embalse dibuja aquí una construcción junto a un arroyo; en la foto aérea de 1956 hay huertos cercados. Posición tomada del mapa.", 60)

# ------------------------------------------------------------------ azudes de la cola (siguen en el río)
AZ = " Queda en la cola: con el embalse lleno tiene unos metros de agua encima y con el embalse bajo es un escalón del río. Cuidado al navegar."
pon("edif", "Azud de la Aceña de Mozodiel", 2355.3, 2543.8,
    "Presa de piedra de la Aceña de Mozodiel (nombre del nomenclátor del IGN). En la foto aérea de 1956 cruza el Tormes en arco, unos 200 m, desde el edificio de la aceña "
    "en la orilla izquierda; en la de 2017 se sigue viendo." + AZ, 20)
pon("edif", "Azud de la aceña de La Riverita", 2436.0, 2566.3,
    "Presa de piedra en diagonal, de unos 340 m, que llevaba el agua a la aceña de La Riverita. Está en " + MAPA + " y en la foto aérea de 1956; "
    "en la de 2017 le siguen las isletas." + AZ, 30)
pon("edif", "Azud de las Hurtadas", 2491.5, 2728.0,
    "Presa de piedra en diagonal, de unos 200 m, junto a las casas de las Hurtadas. Está en " + MAPA + " y en la foto aérea de 1956, y se ve entera en la de 2017." + AZ, 20)
pon("edif", "Azud de El Ventorro", 2560.0, 2799.5,
    "Presa de piedra en diagonal, de casi 400 m. Está en " + MAPA + " y en la foto aérea de 1956; en la de 2017 se ve a trozos, con isletas." + AZ, 30)
pon("edif", "Azud junto a El Ventorro", 2582.0, 2839.0,
    "Presa de piedra de unos 150 m que cruza el Tormes de lado a lado. Está en " + MAPA + "; en la foto aérea de 1956 se ve la línea de espuma y en la de 2017, cubierta de árboles." + AZ, 20)

E = {}
sal = os.path.join(os.path.dirname(os.path.abspath(__file__)), "extras.json")
if os.path.exists(sal): E = json.load(open(sal))          # se conserva lo demás (tramos_pesca)
E["pois_extra"] = P
E["pois_cambia"] = [
    dict(t="puente", x=767.6, y=1827.9, n="Puente viejo junto a Monleras",
         d="Puente de una carretera de antes del embalse sobre el regato del Villar: está en la foto aérea de 1956. Sigue en pie: en la foto de 2017, con el embalse al 39 %, "
           "carretera y puente estaban fuera del agua y enteros. La cota es la del fondo, no la del tablero.", p=15),
]
E["lineas_extra"] = [
    dict(n="Carretera vieja (kilómetro 65 del mapa antiguo)", pts=[[255, 1405], [268, 1407], [280, 1409.5], [292, 1413], [302, 1417], [312, 1421.5], [322, 1428], [335, 1435.5],
         [347, 1442.5], [358.6, 1448.8], [367.6, 1454.9], [377.2, 1461.3], [386.8, 1467.4], [394.8, 1470.9], [402, 1473.3], [407.6, 1477.3], [414, 1482.9], [420.4, 1488.8],
         [426.8, 1494.9], [433.2, 1501], [440.4, 1508.5]]),
    dict(n="Carretera vieja del paso de la barca (orilla norte)", pts=[[1519.5, 1400], [1481, 1417], [1473.5, 1426], [1464.5, 1445.5], [1452.5, 1465], [1445, 1480], [1436, 1487.5],
         [1425.5, 1498], [1413.5, 1514.5], [1400, 1528], [1389.5, 1540], [1380, 1553.5], [1357, 1560.5], [1360, 1565], [1366, 1574], [1381, 1578.5], [1390, 1577], [1399, 1571],
         [1404, 1564], [1406, 1566], [1405, 1575], [1405.5, 1584]]),
    dict(n="Carretera vieja del paso de la barca (orilla sur)", pts=[[1384, 1601], [1381, 1599.5], [1378, 1593.5], [1372, 1591.2], [1363, 1591.2], [1357, 1593.5], [1348, 1592],
         [1336, 1590.8], [1325.5, 1587.5], [1319.5, 1580], [1306, 1570], [1292.5, 1568.7], [1289.5, 1571], [1288, 1600], [1290, 1640], [1284, 1679]]),
    dict(n="Carretera vieja junto a Monleras", pts=[[727.3, 1848.9], [736.9, 1844.1], [748.1, 1838.5], [754.5, 1835.3], [762.5, 1831.3], [770.5, 1827.3], [776.9, 1824.9],
         [784.9, 1821.4], [790, 1820.4]]),
    dict(n="Carretera vieja (kilómetro 60 del mapa antiguo)", pts=[[764, 1725], [771, 1731.5], [777.3, 1737.7], [783.5, 1742.5], [789.7, 1747.3]]),
    dict(n="Carretera vieja (kilómetro 50 del mapa antiguo)", pts=[[590, 308.5], [601.2, 305.2], [612.4, 302.9], [623.6, 302.0], [633.4, 301.8], [640.3, 301.7], [643.8, 299.9],
         [647.3, 297.9], [651.5, 296.8], [661.3, 295.9], [679.5, 295.1]]),
    dict(n="Puente viejo del camino sobre el Tormes", pts=[[1140.5, 1434], [1142, 1445]]),
    dict(n="Calle de Argusino (foto de 1956)", pts=[[612.4, 767], [625.2, 778.7], [627.2, 781.5], [630.4, 787.2], [633.2, 792], [635.6, 796.8], [634, 804.8], [631.2, 809.6],
         [629.6, 815.2], [628.8, 820.8], [629.2, 826.4], [634, 832], [642, 834.4]]),
    dict(n="Calle de Argusino (foto de 1956)", pts=[[614.8, 805.6], [622, 803.2], [628, 801.5], [635.6, 798.5], [641.6, 797.6], [648, 800.4], [652.8, 804.8], [656, 806.4], [660, 807.2]]),
    dict(n="Calle de Argusino (foto de 1956)", pts=[[659.2, 762.4], [649.6, 770.4], [642.4, 772.1], [641.6, 774.6], [641, 777], [640.4, 779.4], [639.8, 781.4], [638.8, 783.8], [637.8, 786.6],
         [637, 789.4], [636.2, 792.2], [635.8, 795], [635.6, 797]]),
]
json.dump(E, open(sal, "w"), ensure_ascii=False, indent=1)
print(sal, len(P), "marcas a mano;", len(E["lineas_extra"]), "líneas;", "tramos_pesca" in E and "tramos_pesca conservados" or "SIN tramos_pesca")
