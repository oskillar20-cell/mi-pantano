"""Alarcón: lo puesto a mano. Escribe pois_extra y lineas_extra en dat/alarcon/extras.json (lo lee monta_c.py) y conserva lo que ya hubiera.
La presa empezó a embalsar en 1945 y el vuelo de 1956 pilló el embalse ya a medio llenar (cota oficial 788,8): el valle seco solo está en el mapa
1:50.000 antiguo del IGN (primera edición), que dibuja la presa como «Muro». La foto que más enseña es la PNOA de 2006, con el embalse en la cota
oficial 776,8 (el 8,5 %): todo lo que está por encima de esa cota se ve en seco.
Cómo se ha hecho: p/mtn_rojo.py saca 223 cuadros rojos del mapa dentro del embalse lleno; mirados uno a uno (p/rojo_zonas.py y p/rojo_caja.py), unos 170 son
trozos de la carretera y de las líneas eléctricas (puntos rojos en fila), no edificios. Los que sí lo son se han buscado en las fotos de 1956 y 2006
(p/foto_recortes.py y p/zona.py): van con su posición de la foto los que se reconocen, y con la del mapa (margen de 100 m) los demás.
Las cotas de los puentes salen del láser de 5 m del IGN (c1_5.npy) y de las fotos de 2018 y 2021. Las posiciones van en celdas del marco (10 m).
Uso: python3 dat/alarcon/extras.py"""
import json, os

MAPA = "el mapa antiguo del IGN (de antes del embalse)"
ML = MAPA[0].upper() + MAPA[1:]
F56 = "la foto aérea de 1956, con el embalse ya a medio llenar (cota 788,8)"
F06 = "la foto aérea de 2006, con el embalse en la cota 776,8 (el 8,5 %)"
F18 = "la foto aérea de 2018 (cota 790,6, el 33 %)"
F21 = "la foto aérea de 2021 (cota 795,3, el 48 %)"
LIBRO = "el libro de la Confederación del Júcar sobre los regadíos del Alto Júcar"
IRSE = " Posición del mapa, que puede irse hasta 100 m."
P = []
def pon(t, n, x, y, d, p=30, **k):
    P.append(dict(t=t, n=n, x=x, y=y, d=d, p=p, **k))

# ------------------------------------------------------------------ Gascas, el pueblo hundido
pon("edif", "Ruinas de Gascas (pueblo hundido)", 1620.0, 2866.5,
    "Pueblo de Gascas, que se despobló al llenarse el embalse, entre 1946 y 1950; su término pasó a Olmedilla de Alarcón. " + ML + " lo dibuja aquí, con su cementerio al nordeste. "
    "Tenía unas 100 casas a mediados del siglo XIX (Madoz) y 104 casas y 440 habitantes en el censo de 1930 (Wikipedia). "
    "En " + F06 + ", se ve entero en una península: el trazado de las calles y los muros de las casas, sin tejados, en unos 400 m de largo por 150 de ancho. "
    "En " + F56 + ", ya estaba bajo el agua. Las ruinas están entre las cotas 776 y 786: empiezan a asomar cuando el embalse baja del 22 % más o menos y quedan del todo "
    "en seco hacia el 9 %; con el embalse lleno tienen de 20 a 30 m de agua encima. Son muros: cuidado al pasar por encima con el embalse muy bajo. "
    "Los antiguos vecinos y sus descendientes se juntan cada primer sábado de agosto (Wikipedia).", 40)
pon("edif", "Cementerio de Gascas (recinto)", 1643.7, 2848.2,
    ML + " rotula «Cementerio» al nordeste de Gascas. En " + F06 + ", se ve aquí un recinto cuadrado de unos 25 m de lado, con las tapias marcadas, a unos 300 m de las últimas casas: "
    "por el sitio debe de ser el cementerio (es deducción mía, no lo he visto confirmado en otra fuente).", 20)

# ------------------------------------------------------------------ la carretera general vieja de Madrid a Valencia
pon("puente", "Puente viejo de la carretera de Madrid a Valencia", 326.3, 1309.1,
    "Puente de la carretera general vieja de Madrid a Valencia sobre el Júcar; " + MAPA + " marca a su lado el kilómetro 155. La carretera se llevó después por la coronación de la presa "
    "y esta quedó dentro del embalse. El puente sigue entero, con sus pretiles: unos 130 m de largo. En " + F18 + ", estaba en seco y había coches parados encima; "
    "en " + F21 + ", el agua llegaba justo al tablero y solo asomaban los pretiles. El láser del IGN da el tablero en la cota 795,3. "
    "Ojo al navegar por la cola con el embalse entre el 45 y el 55 %: el puente queda a ras de agua o a muy poca hondura, atravesado de orilla a orilla del cauce viejo, "
    "y el terraplén de la carretera sigue a los dos lados, algo más bajo.", 15, za=795.8, zam=0.6)
pon("puente", "Puente de los Pocillos y calzada de la carretera vieja", 1038.5, 1675.2,
    "Puente de la carretera general vieja de Madrid a Valencia sobre el río Gritos, que " + MAPA + " rotula «P.te de los Pocillos» (kilómetro 164), con la calzada en terraplén "
    "que cruzaba la vega al pie de Valverde de Júcar. Siguen enteros: en " + F18 + ", pasaba por encima un camino, y en " + F21 + ", estaban ya bajo un palmo de agua. "
    "El láser del IGN da la calzada entre las cotas 794,6 y 795,1 en los 400 m del centro y hacia la 797,8 en otros 500 m, camino del sureste. "
    "Ojo con el embalse entre el 46 y el 63 %: la calzada cruza el brazo de Valverde de orilla a orilla a ras de agua o con menos de 2 m encima. "
    "En el mapa sale dibujada como camino.", 20, za=794.9, zam=0.5)
pon("edif", "La Caserna (mapa antiguo)", 368.5, 1321.5,
    ML + " dibuja aquí un edificio grande al borde de la carretera vieja de Madrid a Valencia, con el rótulo «La Caserna». En " + F56 + ", se ven edificios a los dos lados de la carretera; "
    "en " + F06 + ", no distingo restos.", 40)

# ------------------------------------------------------------------ Valverde de Júcar
pon("edif", "Fábrica de harinas de Valverde (restos)", 1012.5, 1631.0,
    ML + " rotula aquí la «F.ª de Harinas», a la salida de Valverde de Júcar por la carretera vieja. En " + F56 + ", es un conjunto grande de naves alrededor de un patio, "
    "de unos 150 por 70 m; en " + F06 + ", queda el solar con los muros marcados en el suelo. Con el embalse lleno tiene más de 7 m de agua encima.", 20)
pon("edif", "Casas de Valverde junto a la carretera vieja (foto de 1956)", 1003.0, 1625.0,
    "En " + F56 + ", se ve aquí una hilera de casas de Valverde de Júcar, al borde de la carretera vieja y frente a la fábrica de harinas; " + MAPA + " también las dibuja. "
    "En " + F06 + ", ya no están: queda el campo. Con el embalse lleno las cubren unos 5 m de agua.", 60)

# ------------------------------------------------------------------ molinos del Júcar, de la cola a la presa
pon("edif", "Molino de Olivares (restos)", 318.0, 1164.3,
    ML + " rotula aquí el «Molino de Olivares», con su «Presa» en el río. " + LIBRO[0].upper() + LIBRO[1:] + " lo cita en la margen derecha, con tres muelas. "
    "En " + F56 + ", se ven los edificios del molino; en " + F06 + ", la planta de uno de unos 30 por 25 m, con los muros marcados.", 15)
pon("edif", "Azud del molino de Olivares", 326.0, 1167.5,
    "Azud del molino de Olivares, que " + MAPA + " rotula «Presa». En " + F06 + ", seguía entero y reteniendo el río: una tabla de agua ancha por encima "
    "y un salto con espuma por debajo. Es un escalón de obra atravesado en el cauce: a tener en cuenta con el embalse por debajo del 35 %.", 15, sec="retiene agua del río")
pon("edif", "Molino del Marqués (paredes en pie)", 329.2, 1369.0,
    ML + " rotula aquí el «Molino del Marqués», en la orilla de un meandro del Júcar, con una línea eléctrica que sale de él. En " + F06 + ", se ve junto al río un edificio sin tejado "
    "de unos 20 por 15 m, partido en dos huecos; en " + F56 + ", sus paredes asomaban del agua. Cuidado al pasar por encima con el embalse por debajo del 30 %.", 15)
pon("edif", "Molino del Licenciado (paredes en pie)", 524.2, 1722.7,
    ML + " rotula aquí el «M.º del Licenciado», con varios edificios junto al Júcar y una línea eléctrica que llega hasta él. En " + F06 + ", se ve entre la maleza del fondo seco "
    "un edificio sin tejado de unos 20 por 12 m, con las paredes en pie. Cuidado al pasar por encima con el embalse por debajo del 20 %.", 15)
pon("edif", "Casas del molino del Licenciado (foto de 1956)", 519.0, 1730.0,
    "En " + F56 + ", se ve aquí, en la misma orilla, un grupo de edificios y corrales de unos 100 m, que " + MAPA + " dibuja junto al molino del Licenciado. "
    "En " + F06 + ", solo se distingue el solar.", 40)
pon("edif", "Casa junto al paso del río (mapa antiguo)", 541.0, 1715.5,
    ML + " dibuja un edificio donde el camino cruzaba el Júcar, frente al molino del Licenciado. En " + F06 + ", corría por aquí el río y lo cruzaba un camino; del edificio no distingo nada." + IRSE, 100)
pon("edif", "Molino de Talayuelas (ruinas)", 816.3, 1987.8,
    ML + " rotula aquí el «Molino de Talayuelas», donde la carretera vieja de Valverde cruzaba el Júcar (kilómetro 45 del mapa). En " + F06 + ", se ven las ruinas en la orilla del cauce: "
    "un montón de escombro con dos muros en pie que dan sombra y, unos 30 m al oeste, dos restos de obra alineados hacia el río, que por el sitio deben de ser del puente de la carretera "
    "(es deducción mía). Asoman cuando el embalse baja del 12 % más o menos.", 20)
pon("edif", "Molino y Casa de las Monjas (mapa antiguo)", 1050.0, 2517.0,
    ML + " rotula aquí «M.º y Casa de las Monjas»: un edificio grande y otros menores junto al Júcar, con lo que parece el caz del molino aguas arriba. "
    "En " + F56 + ", ya estaba bajo el agua, y en " + F06 + ", tampoco llegó a verse." + IRSE, 100)
pon("edif", "Molinos de Gascas (mapa antiguo)", 1492.0, 2916.0,
    ML + " rotula aquí «Molinos» y dibuja varios edificios a los dos lados del Júcar, donde lo cruzaba un camino. De ellos sale en el mapa una línea eléctrica hacia Gascas, "
    "así que uno debía de ser fábrica de luz (es deducción mía; " + LIBRO + " cuenta bajo el embalse al menos ocho molinos harineros, un batán y una fábrica de luz). "
    "Nunca se han visto en seco en las fotos: con el embalse lleno tienen cerca de 38 m de agua encima." + IRSE, 100)
pon("edif", "Molino de la Quebrada (mapa antiguo)", 1797.0, 3038.0,
    ML + " rotula «Molino» en el paraje de la Quebrada y dibuja media docena de edificios a los dos lados del Júcar. Es de lo más hondo del embalse: cerca de 50 m de agua con el embalse lleno." + IRSE, 100)
pon("edif", "Molino Nuevo (mapa antiguo)", 1832.0, 3105.0,
    ML + " rotula aquí el «Molino nuevo»: un edificio grande sobre un brazo del Júcar, 2 km aguas arriba de la presa. Unos 40 m de agua con el embalse lleno." + IRSE, 100)
pon("edif", "Edificio junto al Molino Nuevo (mapa antiguo)", 1843.0, 3125.6,
    ML + " dibuja aquí un edificio, entre el «Molino nuevo» y el rótulo «Casas»." + IRSE, 100)
pon("edif", "Casas junto al Molino Nuevo (restos)", 1837.0, 3138.0,
    ML + " rotula «Casas» al sur del Molino Nuevo. En " + F06 + ", se ve en seco la planta de un edificio de unos 40 por 30 m, con los muros marcados. Asoma cuando el embalse baja del 17 % más o menos.", 20)

# ------------------------------------------------------------------ ermita y corrales
pon("edif", "Ermita de la Estrella (ruinas)", 1198.0, 2560.8,
    ML + " rotula aquí la «Ermita de la Estrella» y dibuja tres edificios. En " + F56 + ", quedaban en una punta, con los muros a la vista. En " + F06 + ", se ven en seco los muros "
    "de un edificio de unos 30 m y, 40 m al nordeste, un montón de escombro. Muros bajos a tener en cuenta con el embalse entre el 33 y el 42 %.", 25)
pon("edif", "Corrales junto al camino de Gascas (restos)", 1269.5, 2741.0,
    "En " + F56 + ", asoma aquí del agua un recinto de tapias de unos 50 m, y en " + F06 + ", se ven en seco sus muros y los de otro recinto pegado a él. "
    + ML + " dibuja por aquí varios edificios y corrales sin nombre, junto a un camino.", 25)

# ------------------------------------------------------------------ casas sueltas del mapa antiguo
# (x, y del edificio más céntrico, edificios, metros hasta el más alejado, rótulo del mapa, nombre de la marca, se ve en la foto de 1956)
GEN = [
    (353.5, 713.0, 2, 30, None, None, False),
    (346.0, 1098.0, 1, 0, "C.ª del Habanero", "Casa del Habanero", False),
    (369.0, 1112.0, 1, 0, None, None, False),
    (361.5, 1290.8, 2, 90, None, None, False),
    (366.6, 1272.6, 1, 0, None, None, False),
    (457.0, 1530.0, 1, 0, None, None, False),
    (541.0, 1648.0, 1, 0, "Casa de Villafranca", "Casa de Villafranca", False),
    (592.0, 1634.0, 1, 0, None, None, False),
    (681.0, 1941.0, 1, 0, None, None, False),
    (746.0, 2057.0, 1, 0, None, None, False),
    (768.0, 1947.5, 2, 110, None, None, False),
    (1028.0, 1568.0, 3, 70, None, None, False),
    (1034.0, 1521.0, 1, 0, None, None, False),
    (1059.0, 1565.5, 1, 0, None, None, True),
    (1419.0, 2816.0, 1, 0, "Caseta", "Caseta", False),
    (1585.0, 2953.0, 1, 0, "Casa de la Fuente", "Casa de la Fuente", False),
    (1869.0, 3160.0, 1, 0, None, None, False),
    (1942.0, 3226.0, 1, 0, "Tinada", "Tinada (corral de ganado)", False),
]
for x, y, n, ext, rot, nom, vis in GEN:
    if n == 1:
        d = ML + " dibuja aquí un edificio" + (f", con el rótulo «{rot}»" if rot else "") + "."
        d += " En " + F56 + ", se ven edificios cerca de este punto." if vis else ""
        nombre = nom or "Edificio"
    else:
        d = ML + f" dibuja aquí {n} edificios" + (f", con el rótulo «{rot}»" if rot else "") + f", repartidos en unos {ext} m alrededor de este punto."
        nombre = nom or f"{n} edificios"
    pon("edif", nombre + " (mapa antiguo)", x, y, d + IRSE, max(100, min(ext, 150)))

d0 = os.path.dirname(os.path.abspath(__file__)); sal = os.path.join(d0, "extras.json")
E = json.load(open(sal)) if os.path.exists(sal) else {}
E["pois_extra"] = P
E["lineas_extra"] = [
    dict(n="Carretera vieja de Madrid a Valencia (terraplén y puente)", pts=[[296, 1296.3], [312, 1303], [320, 1306.5], [332.5, 1311.5], [350, 1318.5], [370, 1325.5], [385, 1331.2], [410, 1342]]),
    dict(n="Carretera vieja de Valverde al molino de Talayuelas (traza de la foto de 2006)", pts=[[838.5, 1957], [835, 1962], [829, 1970], [823, 1980], [817.5, 1987.5]]),
]
json.dump(E, open(sal, "w"), ensure_ascii=False, indent=1)
print(sal, len(P), "marcas a mano;", len(E.get("pois_cambia", [])), "cambios;", len(E["lineas_extra"]), "líneas")
