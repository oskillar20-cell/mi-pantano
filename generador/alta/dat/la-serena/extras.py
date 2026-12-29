"""La Serena: lo puesto a mano. Genera dat/la-serena/extras.json (lo lee monta_c.py).
Todo sale del mapa del IGN de antes del embalse (MTN50, 1.ª edición) y de las fotos aéreas de 1956-57, 1981-86 y 2022
(la de 2022 con el embalse al 13-16 %). Las posiciones van en celdas del marco (15 m) y se leyeron sobre la foto de 1956.
Uso: python3 dat/la-serena/extras.py"""
import json, os

MAPA = "el mapa del IGN de antes del embalse"
COTA = " La cota es la del fondo, no la del tablero."
P = []
def pon(t, n, x, y, d, p=25, **k):
    P.append(dict(t=t, n=n, x=x, y=y, d=d, p=p, **k))

# ------------------------------------------------------------------ puentes viejos
pon("puente", "Puente viejo del Vado de Córdoba", 1178.0, 906.3,
    "Puente de la carretera de antes del embalse, de unos 260 m, sobre el Zújar. Se ve entero en la foto aérea de 1956, y el mapa antiguo llama a este paso Vado de Córdoba. "
    "Quedó bajo el agua junto al puente largo de ahora; en la foto de 2022, con el embalse al 13‑16 %, no asomaba." + COTA, 15)
pon("puente", "Puente más antiguo del Vado de Córdoba", 1173.1, 904.8,
    "Segundo puente, más estrecho y de unos 200 m, que en la foto aérea de 1956 cruza el Zújar unos 70 m aguas abajo del de la carretera, con su propio camino. "
    "Por la traza parece el paso anterior; no está confirmado." + COTA, 15)
pon("puente", "Puente viejo del Zújar (carretera de 1956)", 1371.5, 1126.9,
    "Puente de unos 125 m por el que la carretera de antes del embalse cruzaba el Zújar. Se ve en la foto aérea de 1956 y está en el mapa antiguo. "
    "El puente de ahora pasa unos 100 m al sur; este quedó debajo y en la foto de 2022, con el embalse al 13‑16 %, no se veía." + COTA, 20)
pon("puente", "Puente viejo del Zújar", 1820.9, 1459.9,
    "Puente antiguo de unos 215 m. Está en la foto aérea de 1956 y el mapa de antes del embalse lo rotula «Puente». Sigue en pie bajo el agua: "
    "en la foto de 2022, con el embalse al 13‑16 %, el tablero se veía casi entero a ras de agua; en las de 2009 y 2019, con más del 26 %, estaba tapado. "
    "Cuidado al navegar con el embalse bajo." + COTA, 15)
pon("puente", "Puente viejo junto al Molino del Río", 1936.5, 1530.0,
    "Puente de carretera de unos 200 m sobre el Zújar. No está en la foto de 1956 y sí en la de 1981‑86: se hizo entre medias y el embalse lo dejó dentro. "
    "En la foto de 2022, con el embalse al 13‑16 %, el tablero estaba fuera del agua y sin unir a las orillas; en las de 2009 y 2019 no se veía. "
    "Cuidado al navegar con el embalse bajo." + COTA, 15)
pon("puente", "Vado del Zújar (paso antiguo)", 984.0, 978.0,
    "Paso del río de antes del embalse: en la foto aérea de 1956 los caminos de las dos orillas bajan aquí hasta una barra de grava. "
    "Fondo de grava, menos hondo que el cauce de al lado.", 40, al_cauce=True)
pon("puente", "Paso de la carretera vieja de Capilla", 2109.5, 1818.0,
    "Por aquí cruzaba el Zújar la carretera que dibuja " + MAPA + ". En la foto de 1956 el camino baja al río, ancho y de grava; no se distingue puente.", 60, al_cauce=True)
for n, x, y in (("Vado de la Golondrina", 146, 1048), ("Vado del Cañal", 192, 1114), ("Vado de Cuesta Mala", 368, 1091), ("Vado de Perales", 728, 887),
                ("Vado de la Calderuela", 860, 949), ("Vado de Trigueros", 2008, 1523)):
    pon("puente", n, x, y, "Vado del Zújar con este nombre en " + MAPA + ": un paso de poca agua, sobre grava o roca. Posición tomada del mapa.", 100, al_cauce=True)

# ------------------------------------------------------------------ molinos y azudes
pon("edif", "Molino del Pilón", 905.0, 869.5,
    "Molino del Zújar con este nombre en " + MAPA + ". En la foto aérea de 1956 se ven el edificio y, al lado, su azud cruzando el río.", 25)
pon("edif", "Azud del Molino del Pilón", 906.4, 868.8,
    "Presa de piedra del molino, en ángulo y de unos 60 m. En la foto de 1956 retiene el río: por arriba queda el remanso y por abajo, una poza grande.", 20)
pon("edif", "Molino del Río", 1934.5, 1538.5,
    "Molino del Zújar con este nombre en " + MAPA + ". En la foto de 1956 se ve al final de su caz; con el embalse muy bajo sus restos asoman como un cuadro de piedra "
    "(foto de 2022, embalse al 13‑16 %).", 15)
pon("edif", "Azud del Molino del Río", 1933.5, 1533.8,
    "Azud de unos 75 m que cruzaba el Zújar y desviaba el agua al molino por un caz. Se ve en la foto aérea de 1956.", 20)
pon("edif", "Molino del Cerro", 1344.8, 904.3,
    "El mapa de antes del embalse dibuja aquí el Molino del Cerro, junto al Guadalemar y al pie del cerro Masatrigo. En la foto de 1956 se ven muros y una construcción entre árboles. "
    "Posición aproximada.", 60)
pon("edif", "Molino de la Víbora", 2609.0, 1625.0,
    "Molino del río Esteras con este nombre en " + MAPA + ". Queda en la cola, junto al límite de navegación. Posición tomada del mapa.", 80)
pon("edif", "Azud antiguo del Zújar", 1996.8, 2088.8,
    "Azud en diagonal de unos 150 m que cruza el río en la foto aérea de 1956, con construcciones en su punta norte; lo normal es que fuera la presa de un molino, pero no está confirmado. "
    "Queda en la cola, aguas arriba del límite de navegación.", 20)
pon("edif", "Construcciones junto al azud", 1992.0, 2083.6,
    "Edificios en la punta del azud antiguo, en la foto aérea de 1956; el mapa de antes del embalse también los dibuja.", 25)
pon("edif", "Nave en ruinas", 1991.3, 2093.5,
    "Construcción alargada, de unos 70 m, que se ve en la foto aérea de 1956 unos 100 m al sur del azud. No sé qué era.", 25)
pon("edif", "Presa antigua del Guadalemar", 1341.5, 674.5,
    "El mapa de antes del embalse rotula aquí una «Presa»: un azud que remansaba el Guadalemar. En la foto de 1956 se ve el remanso, de unos 200 m, con huertas al lado. "
    "Posición del azud aproximada.", 40)
pon("edif", "Dique o escalón sumergido (sin confirmar)", 1343.0, 781.5,
    "En la imagen de satélite de 1995, con el embalse casi vacío, aquí quedó retenida una charca de unas 23 ha con un borde recto de unos 350 m, a unos 311 m de cota. "
    "No aparece en las fotos aéreas de 1956 ni de 1981‑86: tuvo que hacerse con las obras del embalse. No sé si es un dique o una excavación.", 60)

# ------------------------------------------------------------------ casas, cortijos y corrales
CASA = "Está dibujada en " + MAPA + " y se ve en la foto aérea de 1956."
pon("edif", "Ruinas (según el mapa antiguo)", 138.9, 1049.9, "El mapa del IGN de antes del embalse rotula aquí unas ruinas. Posición tomada del mapa.", 60)
pon("edif", "Ruinas", 263.1, 1104.2, "Ruinas según " + MAPA + "; en la foto aérea de 1956 se ve una construcción.", 30)
pon("edif", "Casa", 486.0, 1064.9, "Casa de antes del embalse. " + CASA, 30)
pon("edif", "Cortijo de la Adelfilla", 489.3, 1035.4, "Cortijo con este nombre en " + MAPA + ". En la foto de 1956 se ven dos edificios, el segundo unos 80 m al norte.", 30)
pon("edif", "Corral con casillas", 863.5, 928.8, "Cercado con construcciones pequeñas. " + CASA.replace("dibujada", "dibujado"), 30)
pon("edif", "Casa", 947.2, 966.6, "Casa pequeña de antes del embalse. " + CASA, 60)
pon("edif", "Nave larga", 1034.0, 862.7, "Construcción alargada de antes del embalse. " + CASA, 30)
pon("edif", "Cortijo", 1041.0, 730.7, "Cortijo de antes del embalse. " + CASA.replace("dibujada", "dibujado"), 30)
pon("edif", "Casas", 1061.2, 871.1, "Grupo de casas de antes del embalse. Están dibujadas en " + MAPA + " y se ven en la foto aérea de 1956.", 30)
pon("edif", "Construcción pequeña", 1081.3, 860.5, CASA, 60)
pon("edif", "Casas junto a la carretera vieja", 1178.0, 919.5, "Construcciones pegadas a la carretera de 1956, justo al sur del puente viejo. Se ven en la foto aérea de 1956.", 25)
pon("edif", "Casa", 1183.0, 917.5, "Casa a unos 80 m de la carretera vieja. Se ve en la foto aérea de 1956.", 25)
pon("edif", "Casilla", 1225.8, 873.6, "Casilla de antes del embalse, con un corral redondo unos 70 m al sureste. " + CASA, 25)
pon("edif", "Cortijo", 1272.7, 858.1, "Cortijo al pie del cerro Masatrigo. " + CASA.replace("dibujada", "dibujado"), 25)
pon("cerca", "Cercado de piedra", 1318.5, 788.0, "Cercado grande de piedra, de unos 60 por 40 m. Se ve en la foto aérea de 1956.", 25)
pon("edif", "Casa", 1315.0, 787.3, "Casa junto al cercado. " + CASA, 25)
pon("edif", "Casas", 1329.5, 661.3, "El mapa de antes del embalse las rotula «Casas»; en la foto de 1956 se ven los edificios junto al camino.", 25)
pon("edif", "Casa", 1331.0, 648.5, "Casa de antes del embalse, al borde del camino. " + CASA, 25)
pon("edif", "Casa", 1339.5, 638.8, "Casa suelta entre sembrados. Se ve en la foto aérea de 1956.", 25)
pon("edif", "Casa y huertas de la presa", 1344.5, 668.5, "Casa con huertos cercados junto al remanso de la presa antigua del Guadalemar. " + CASA, 25)
pon("cerca", "Cercado redondo", 1358.3, 628.5, "Cercado redondo de unos 25 m junto a las casas. Se ve en la foto aérea de 1956.", 20)
pon("edif", "Casa", 1360.0, 630.7, "Casa de antes del embalse, con su era al lado. " + CASA, 25)
pon("edif", "Casas", 1361.3, 635.1, "Dos construcciones a los lados del camino. Están dibujadas en " + MAPA + " y se ven en la foto aérea de 1956.", 25)
pon("edif", "Casa de huerta", 1370.0, 651.6, "Construcción junto al Guadalemar. " + CASA + " Posición aproximada.", 40)
pon("edif", "Casas y huertas", 1373.0, 604.5, "Casas con huertos cercados y arbolado a la orilla del Guadalemar. Están dibujadas en " + MAPA + " y se ven en la foto aérea de 1956.", 25)
MAJADA = ("Corral de ovejas de piedra, de los de las majadas de La Serena. Se ve en la foto aérea de 1956 y sus paredes siguen ahí: "
          "con el embalse muy bajo quedan al aire (foto de 2022).")
pon("cerca", "Majada: dos corrales largos", 1636.5, 1301.5, "Dos corrales de piedra paralelos, de unos 25 m. " + MAJADA.split(". ", 1)[1], 15)
pon("cerca", "Corral de piedra", 1640.5, 1300.3, MAJADA, 15)
pon("cerca", "Corral de piedra en U", 1633.8, 1294.2, MAJADA, 15)
pon("cerca", "Corral de piedra", 1633.7, 1281.0, MAJADA, 15)
pon("edif", "Ruinas de una majada", 1621.0, 1288.4, "Ruina alargada que se ve en la foto aérea de 2022, con el embalse muy bajo; " + MAPA + " dibuja aquí una casa.", 20)
pon("edif", "Ruinas", 1621.4, 1307.2, "Construcción pequeña de la majada. Se ve en la foto aérea de 1956 y sus restos, en la de 2022.", 20)
pon("cerca", "Corral de piedra", 1617.5, 1302.6, MAJADA, 20)
pon("edif", "Cortijo con patio", 1683.0, 1428.0, "Cortijo con las naves alrededor de un patio. " + CASA.replace("dibujada", "dibujado"), 25)
pon("edif", "Ruinas junto al puente viejo", 1806.8, 1455.2, "Restos de muros a la entrada del puente viejo. Están en la foto aérea de 1956 y se ven en la de 2022.", 15)
HUERTA = "Casa de las huertas que había a la orilla del Zújar. "
pon("edif", "Casa de huerta", 1829.0, 1527.5, HUERTA + CASA, 25)
pon("edif", "Casa de huerta", 1832.0, 1529.3, HUERTA + CASA, 25)
pon("edif", "Casa", 1838.3, 1537.2, "Casa con su era. " + CASA, 25)
pon("edif", "Ruinas de una casa", 1846.2, 1537.5, "Ruina rectangular que se ve en la foto aérea de 2022, con el embalse muy bajo; " + MAPA + " dibuja una casa aquí.", 15)
pon("edif", "Casa", 1855.9, 1545.0, "Casa en un cruce de caminos. " + CASA, 25)
pon("edif", "Casa de huerta", 1886.2, 1545.0, HUERTA + CASA, 30)
pon("edif", "Cortijo con cerca", 1888.0, 1568.8, "Cortijo con un cercado y una era redonda al lado. " + CASA.replace("dibujada", "dibujado"), 20)
pon("edif", "Casas", 1930.2, 1577.2, "Dos casas a los lados de una parcela, junto al camino. Están dibujadas en " + MAPA + " y se ven en la foto aérea de 1956.", 30)
pon("edif", "Casa", 1972.3, 1642.7, "Casa suelta. " + CASA + " Posición aproximada.", 40)
pon("edif", "Casa", 1974.4, 1611.9, "Casa pequeña con su era. " + CASA, 30)
pon("edif", "Casa de huerta", 2026.0, 1938.5, HUERTA + CASA, 25)
pon("edif", "Casa de huerta", 2025.0, 1945.2, HUERTA + CASA, 25)
pon("edif", "Casas de huerta", 2038.3, 1915.3, "Casas a la orilla del Zújar, donde entra un arroyo. Están dibujadas en " + MAPA + " y se ven en la foto aérea de 1956.", 25)
pon("edif", "Casa", 2036.8, 1866.2, "Casa suelta. " + CASA, 20)
pon("edif", "Casa de huerta", 2043.8, 1876.5, "Casa junto al camino, con huerta al lado. " + CASA, 20)
pon("edif", "Ruinas de una caseta", 2033.6, 1877.8, "Caseta en la esquina de una cerca: está en la foto aérea de 1956 y sus muros se ven en la de 2022.", 15)
pon("edif", "Casa de huerta", 2068.3, 1843.6, "Casa con huerto cercado a la orilla del Zújar. " + CASA, 20)
pon("edif", "Ruinas", 2072.6, 1790.0, "Ruinas según " + MAPA + "; en la foto de 1956 se ven construcciones pequeñas pegadas a una pared.", 25)
pon("edif", "Casa", 2078.0, 1815.5, "Casa de antes del embalse. " + CASA, 25)
pon("edif", "Cortijo", 2091.6, 1811.0, "Cortijo con dos naves y una era. " + CASA.replace("dibujada", "dibujado"), 20)
pon("edif", "Casas y huerta junto al paso", 2114.5, 1811.5, "Casas con huertos cercados a la orilla del Zújar, junto al paso de la carretera vieja. Están dibujadas en " + MAPA + " y se ven en la foto aérea de 1956.", 30)
pon("cerca", "Cercado de piedra", 2271.5, 1696.5, "Cercado de piedra en triángulo, de unos 100 m de lado. Se ve en la foto aérea de 1956.", 25)
pon("edif", "Casa", 2463.0, 1742.9, "Casa pequeña junto al río Esteras; " + MAPA + " rotula ruinas al lado. Se ve en la foto aérea de 1956.", 30)
pon("edif", "Huerta vieja con casas", 2048.4, 2016.0, "Huerta grande cercada, con varias construcciones, a la orilla del Zújar y por debajo de la Casa de Peñalobar. "
    "Está en " + MAPA + " y en la foto aérea de 1956. Queda aguas arriba del límite de navegación.", 60)

E = dict(
    renombra={"ra Guadalmez-Almadén": "Carretera de Guadalmez a Almadén",
              "Antigua carretera de Talarubias a Siruela": "Antigua carretera de Talarrubias a Siruela"},
    pois_extra=P,
    pois_cambia=[
        dict(t="puente", x=1414.7, y=344.0, n="Puente viejo de la carretera de Talarrubias a Siruela",
             d="Puente de la carretera antigua sobre el Guadalemar; ya está en la foto aérea de 1956. Con el embalse alto queda bajo el agua (tapado en las fotos de 2005 a 2019) "
               "y con el embalse bajo vuelve a verse entero (foto de 2022). Hoy la carretera cruza por el viaducto de al lado. La cota es la del fondo, no la del tablero.", p=15),
        dict(t="puente", x=2037.6, y=1962.0, n="Puente de la Maldición (EX‑323)"),
    ],
    lineas_extra=[
        dict(n="Carretera de 1956 (Vado de Córdoba)", pts=[[1177.5, 860], [1174, 867], [1169.5, 875], [1166.5, 880], [1167, 882.5], [1170, 887], [1172.5, 891], [1175, 894.5],
             [1176.5, 897.5], [1179.7, 915.0], [1180.5, 922], [1182.5, 928], [1185.5, 934], [1189, 942], [1191, 948], [1193.5, 954], [1196, 964], [1198, 970], [1204, 977], [1212, 981], [1215, 986]]),
        dict(n="Puente más antiguo del Vado de Córdoba", pts=[[1172.5, 898.0], [1173.7, 911.5]]),
        dict(n="Carretera y puente de 1956", pts=[[1361, 1133.5], [1364.5, 1129.8], [1367.7, 1128.6], [1375.3, 1125.3], [1384, 1125]]),
        dict(n="Puente viejo del Zújar", pts=[[1814.3, 1457.2], [1827.5, 1462.5]]),
        dict(n="Carretera y puente viejos (Molino del Río)", pts=[[1945, 1507.2], [1940, 1509.8], [1936.3, 1513], [1934.3, 1517.5], [1934.0, 1521], [1934.4, 1523.7],
             [1938.6, 1536.3], [1938.7, 1538], [1937.5, 1539.5], [1933, 1540.5], [1925, 1543.2]]),
    ])
sal = os.path.join(os.path.dirname(os.path.abspath(__file__)), "extras.json")
json.dump(E, open(sal, "w"), ensure_ascii=False, indent=1)
print(sal, len(P), "marcas a mano;", len(E["lineas_extra"]), "líneas")
