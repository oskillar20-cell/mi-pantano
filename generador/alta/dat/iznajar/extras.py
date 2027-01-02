"""Iznájar: lo puesto a mano. Escribe pois_extra, lineas_extra y zonas_mascara en dat/iznajar/extras.json (lo lee monta_c.py).
La presa se hizo entre 1959 y 1969 y empezó a embalsar en 1966: el vuelo de 1956 enseña el valle entero en seco. Las fotos que más enseñan después
son la PNOA de 2008 (cota oficial 373,6, el 15,5 %) y la de 2022 (377,1, el 19 %): lo que está por encima de esas cotas se ve en seco.
Cómo se ha hecho:
  - p/mtn_rojo.py saca 146 símbolos rojos del mapa antiguo dentro del embalse lleno; 93 son cuadros de edificio (los demás, trozos de carretera) y
    se agrupan aquí mismo en caseríos. Van con nombre los que lo tienen en el mapa y con su posición de la foto los que se reconocen en ella; los
    demás, con la posición del mapa, que aquí se va hasta 150 m (Ventorrillo de la Laguna, Chaparral Bajo).
  - Las ruinas se han buscado en las fotos de 1956, 2008 y 2022 (p/foto_recortes.py y p/zona.py).
  - La cota del puente del Molinillo sale del láser de 5 m del IGN (c1_5.npy) en sus dos estribos.
  - Los tramos de pesca salen de dat/iznajar/tramos_pesca.py (hay que pasarlo antes).
Las posiciones van en celdas del marco (10 m); las cotas de los textos son oficiales (altura del IGN menos 0,15 m).
Uso: python3 dat/iznajar/tramos_pesca.py && python3 dat/iznajar/extras.py"""
import json, os, numpy as np

d0 = os.path.dirname(os.path.abspath(__file__)) + "/"
S = np.load(d0 + "fondo_sat.npz"); vt, zt = S["vt"].astype(float), S["zt"].astype(float)
CAP, ZF, OFF = 920.0, 421.15, -0.15
Vc = np.linspace(float(vt[0]), CAP, 601); zc = np.maximum.accumulate(np.interp(Vc, vt, zt)); zc[-1] = ZF
def pct(z_ign):                                            # % de embalse con el agua a esa altura del IGN
    return int(round(float(np.interp(z_ign, zc, Vc)) / CAP * 100))
def co(z_ign):                                             # cota oficial, sin decimales
    return f"{z_ign + OFF:.0f}"

MAPA = "el mapa antiguo del IGN (de antes del embalse)"
ML = MAPA[0].upper() + MAPA[1:]
F56 = "la foto aérea de 1956, de antes de la presa"
F08 = "la foto aérea de 2008, con el embalse en la cota 373,6 (el 15,5 %)"
F22 = "la foto aérea de 2022, con el embalse en la cota 377,1 (el 19 %)"
ANT = "el estudio «Patrimonio sumergido» de la revista Antiquitas (2022)"
IRSE = " Posición del mapa, que aquí puede irse hasta 150 m."
P = []; CUBRE = []
def pon(t, n, x, y, d, p=30, cubre=None, **k):
    P.append(dict(t=t, n=n, x=x, y=y, d=d, p=p, **k))
    if cubre: CUBRE.append(cubre)

# ------------------------------------------------------------------ el brazo del norte del pueblo: puente del Molinillo
# OpenStreetMap ya trae los dos puentes de la carretera vieja («Puente sobre el arroyo de Priego» y «Puente»): se les pone nombre, texto y cota
CAMBIA = [
    dict(t="puente", x=802.0, y=647.0, a=[801.9, 645.5], n="Puente del Molinillo", p=15, za=410.3, zam=0.5,
         d="Puente de piedra de la carretera vieja de Iznájar a Rute sobre el arroyo de Priego, en el brazo que sube por el norte del pueblo; las guías de la zona le dan cinco arcos. "
           "Mide unos 80 m y sigue entero: en " + F22 + ", está en seco de punta a punta, con la carretera vieja a los dos lados. El láser del IGN da el tablero hacia la cota 410,3 "
           f"y el fondo del arroyo hacia la 390, unos 20 m más abajo. Ojo al navegar por este brazo con el embalse entre el {pct(408.4)} y el {pct(412.4)} %: el puente queda a ras de agua o con "
           f"menos de 2 m encima, atravesado de orilla a orilla. Por debajo del {pct(410.4)} % asoma, y por debajo del {pct(390.0)} % el arroyo se queda seco."),
    dict(t="puente", x=802.0, y=631.2, n="Puente pequeño de la carretera vieja de Rute", p=15, za=410.9, zam=0.7,
         d="Puente pequeño de la carretera vieja de Iznájar a Rute sobre un barranco, unos 140 m al norte del puente del Molinillo; se ve en " + F22 + ". "
           f"El láser del IGN da la calzada de la carretera hacia la cota 411 a su lado, así que el tablero debe de andar por ahí (no lo he podido medir encima): queda a ras de agua con el embalse "
           f"hacia el {pct(411.0)} %. El fondo del barranco está unos 11 m más abajo."),
]
pon("edif", "Edificio grande con patio (foto de 1956)", 815.5, 638.5,
    "En " + F56 + ", se ve aquí un edificio grande con patio, de unos 70 por 35 m, al pie de la carretera vieja y a unos 150 m del puente del Molinillo, junto al arroyo de Priego. "
    f"En " + F22 + f", el sitio está en seco pero cubierto de matorral y no distingo los muros. El suelo está hacia la cota {co(393.2)}: queda en seco con el embalse por debajo del {pct(393.2)} %.", 40)

# ------------------------------------------------------------------ al pie del pueblo: la calle que bajaba al Genil y su puente
pon("edif", "Casas de la calle que bajaba al Genil (foto de 1956)", 899.5, 775.0,
    "En " + F56 + ", se ve una calle con casas a los dos lados que baja desde el pie del pueblo de Iznájar hasta el Genil, unos 360 m de largo; " + MAPA + " dibuja aquí cinco edificios en fila. "
    f"Las casas bajaban de la cota {co(407.0)} a la {co(373.0)}. En las fotos de 2008 y 2022 ya no hay casas en pie: queda una construcción pequeña, que va con su marca. "
    "Por el sitio, al pie del pueblo y junto al puente del río, puede ser el barrio de El Puente, uno de los que la revista del Centro de Estudios Históricos de Granada cita entre los inundados: "
    "es deducción mía, no lo he visto confirmado.", 180, cubre=(900.9, 769.1, 16))
pon("edif", "Construcción en pie (fotos de 2008 y 2022)", 900.9, 768.8,
    "Construcción de unos 11 por 5 m que sigue en pie en la calle que bajaba al Genil: se ve igual en " + F08 + ", y en " + F22 + ". "
    f"El suelo está entre las cotas {co(381.5)} y {co(386.7)}: empieza a asomar con el embalse hacia el {pct(386.7)} % y queda en seco por debajo del {pct(381.5)} %. No sé cuánto levanta: "
    "cuidado al pasar por encima con el embalse por debajo del 35 %.", 10)
pon("puente", "Puente del Genil al pie de Iznájar (foto de 1956)", 887.5, 794.7,
    "En " + F56 + ", se ve aquí un puente recto de unos 40 m sobre el Genil, al final de la calle que bajaba del pueblo. No lo he visto en ninguna foto posterior: en " + F08 + ", "
    f"el sitio seguía bajo el agua. El fondo está hoy hacia la cota {co(371.7)}, con los lodos que ha ido dejando el río; no sé si el puente sigue en pie ni a qué cota queda su tablero. "
    "La revista del Centro de Estudios Históricos de Granada cita tres puentes del Genil bajo el embalse (el de Hierro, el de la señora Emilia y el del Agua) sin situarlos: "
    "este puede ser uno de ellos.", 25)

# ------------------------------------------------------------------ el Ventorrillo de la Laguna y el puente de la carretera de Loja
pon("edif", "Ventorrillo de la Laguna (ruinas)", 998.5, 798.0,
    ML + " rotula aquí el «Ventorrillo de la Laguna», en el kilómetro 19 de la carretera vieja de Loja, donde cruzaba el Genil. En " + F56 + ", hay un edificio grande con patio y varias casas "
    "en el cruce. En " + F08 + f", se ven en seco los muros de un recinto de unos 35 por 12 m y otro muro suelto al lado. Están entre las cotas {co(376.0)} y {co(380.0)}: asoman con el embalse "
    f"por debajo del {pct(380.0)} % más o menos. El mapa dibuja las casas unos 150 m más al este de donde están.", 30, cubre=(1017.1, 802.3, 8))
pon("puente", "Puente de la carretera vieja de Loja (foto de 1956)", 996.8, 790.2,
    "En " + F56 + ", la carretera vieja de Loja a Iznájar cruza aquí el Genil por un puente largo y recto, de unos 120 m. En " + F08 + ", solo se distingue un trozo del lado sureste: "
    f"el resto o lo desmontaron o lo tapan los lodos. El fondo está hacia la cota {co(375.5)}.", 30)

# ------------------------------------------------------------------ la carretera vieja de Rute por el río de la Hoz
pon("edif", "Caserío de la carretera vieja de Rute (ruinas)", 483.5, 247.5,
    "Caserío del kilómetro 6 de la carretera vieja de Iznájar a Rute, junto al río de la Hoz. " + ML + " dibuja aquí una fila de ocho edificios a lo largo de la carretera y dos símbolos de "
    "fábrica o molino junto al río. En " + F56 + ", se ve el núcleo, con varios edificios apiñados en unos 70 por 70 m, un edificio con patio 100 m al sur y más casas 200 m al norte. "
    "En " + F22 + ", quedan ruinas a ras de agua en la punta; en " + F08 + ", se ven además restos de muros algo más al sur. "
    f"Los restos están entre las cotas {co(372.4)} y {co(383.0)}: asoman con el embalse por debajo del {pct(383.0)} % más o menos. "
    "Por el sitio (en la carretera vieja de Rute y con fábricas junto al río) creo que es la aldea de El Remolino, la más nombrada de las que inundó el embalse, que tenía fábrica de electricidad: "
    "el mapa antiguo no rotula su nombre y no lo he visto confirmado, es deducción mía.", 50, cubre=(497.0, 232.0, 36))
pon("edif", "Edificio con patio (foto de 1956, restos en la de 2008)", 478.5, 258.5,
    "En " + F56 + ", se ve aquí un edificio con patio de unos 30 m de lado, al sur del caserío del kilómetro 6 de la carretera vieja de Rute. En " + F08 + ", quedan restos de sus muros. "
    f"Cotas {co(370.7)} a {co(373.7)}: solo asoma con el embalse por debajo del {pct(373.7)} %.", 25)
pon("edif", "Restos de muros (foto de 2008)", 484.8, 257.2,
    "En " + F08 + f", se ven aquí restos de muros del caserío del kilómetro 6 de la carretera vieja de Rute. Cota {co(380.2)}: en seco con el embalse por debajo del {pct(380.2)} %.", 15)
pon("edif", "Casas junto a la carretera vieja de Rute (foto de 1956)", 487.5, 225.5,
    "En " + F56 + ", se ve aquí un grupo de casas con corrales entre la carretera vieja de Rute y la vega del río de la Hoz, en unos 50 por 90 m. En " + F22 + ", el sitio está en seco "
    f"y no distingo restos: o las derribaron o las tapan los lodos. Cotas {co(377.8)} a {co(386.0)}.", 50)
pon("edif", "Casas al sur del kilómetro 6 (foto de 1956)", 484.5, 298.0,
    "En " + F56 + ", se ven aquí varias casas junto a la carretera vieja de Rute; " + MAPA + f" dibuja cuatro edificios. Cotas {co(378.8)} a {co(387.6)}.", 40, cubre=(487.6, 290.2, 10))
pon("edif", "Casilla de peones camineros (mapa antiguo)", 502.0, 340.0,
    ML + " rotula aquí la «Casilla de peones camineros» del kilómetro 7 de la carretera vieja de Rute. En " + F22 + f", el sitio está en seco y no distingo restos. Cotas {co(390.1)} a {co(407.8)}." + IRSE,
    100, cubre=(502.1, 339.9, 6))
pon("puente", "Puente de la carretera vieja de Rute (mapa antiguo)", 567.0, 377.0,
    ML + " dibuja aquí, en el kilómetro 8, el paso de la carretera vieja de Rute sobre un arroyo, con tres edificios al lado; en " + F56 + ", se ve la carretera cruzar el arroyo. "
    f"El fondo está hacia la cota {co(354.3)} y ninguna foto lo ha pillado en seco, así que no sé si queda algo del puente." + IRSE, 100, cubre=(571.9, 378.8, 14))

# ------------------------------------------------------------------ junto al Pamplinar
pon("edif", "Cortijo grande o fábrica (ruinas)", 345.5, 342.5,
    ML + " dibuja aquí un edificio y, a su lado, el símbolo de fábrica o molino. En " + F56 + ", es un conjunto grande: una nave larga, corrales y una arboleda con otra casa, en unos 80 por 60 m. "
    "En " + F08 + f", se ven en seco los muros: un recinto de unos 13 por 12 m y varias tapias. Cotas {co(377.0)} a {co(384.0)}: empieza a asomar con el embalse hacia el {pct(384.0)} % "
    f"y queda del todo en seco hacia el {pct(377.0)} %.", 40, cubre=(350.8, 342.1, 10))
pon("edif", "Cortijo de El Pamplinar (foto de 1956)", 327.5, 414.5,
    ML + " dibuja aquí un edificio junto al rótulo «El Pamplinar»; en " + F56 + f", se ve la casa. El fondo está hacia la cota {co(365.0)}: solo asomaría con el embalse por debajo del {pct(365.0)} %, "
    "y desde 1996 no ha bajado del 12 %.", 30, cubre=(327.1, 415.5, 8))
pon("edif", "Ermita del Pamplinar (mapa antiguo y foto de 1956)", 440.5, 366.5,
    ML + " rotula aquí la «Ermita del Pamplinar» y dibuja dos edificios a los lados del rótulo, separados unos 170 m; en " + F56 + ", se ve un edificio entre los dos. "
    f"El fondo está entre las cotas {co(354.0)} y {co(363.3)}: haría falta que el embalse bajara del {pct(363.3)} % para que asomara, y desde 1996 no ha bajado del 12 %.", 90, cubre=(439.0, 362.5, 14))

# ------------------------------------------------------------------ lo más hondo: junto a la presa y en la boca del río de la Hoz
pon("edif", "Casa del Membrillar (mapa antiguo)", 145.0, 436.0,
    ML + " rotula aquí la «Casa del Membrillar», a unos 550 m aguas arriba de donde luego se hizo la presa; en " + F56 + ", se ve la casa. Es de lo más hondo del embalse: "
    f"el fondo anda hacia la cota {co(337.0)} (estimado) y con el embalse lleno tiene más de 80 m de agua encima.", 40, cubre=(142.6, 432.6, 8))
pon("edif", "Cortijo de la Rata (mapa antiguo)", 207.0, 394.0,
    ML + " dibuja aquí tres edificios en unos 180 m, con un rótulo que leo «Cortijo de la Rata» (la última palabra no se lee bien); en " + F56 + ", se ve al menos una casa. "
    f"Fondo hacia la cota {co(354.0)}: con el embalse lleno tiene unos 67 m de agua encima." + IRSE, 100, cubre=(209.8, 393.3, 14))
pon("edif", "Caserío de la boca del río de la Hoz (mapa antiguo)", 458.0, 432.0,
    ML + " dibuja aquí nueve edificios repartidos en unos 400 m, donde el río de la Hoz llegaba al Genil, y un símbolo de fábrica o molino junto al río. "
    f"El fondo está entre las cotas {co(343.0)} y {co(354.0)}: es de lo más hondo del embalse, con unos 70 m de agua encima a embalse lleno, y ninguna foto lo ha pillado en seco." + IRSE,
    150, cubre=(458.0, 432.0, 32))

# ------------------------------------------------------------------ la orilla sur y la cola de Granada
pon("edif", "Ruinas de un cortijo (foto de 2022)", 556.7, 613.7,
    "En " + F22 + ", se ve en seco, en una punta de la orilla sur, un recinto rectangular de unos 35 m de lado con los muros y las divisiones de dentro marcados en el suelo. "
    + ML + f" dibuja un edificio unos 60 m al oeste. Cotas {co(377.4)} a {co(385.9)}: empieza a asomar con el embalse hacia el {pct(385.9)} % y queda en seco por debajo del {pct(377.4)} %.",
    25, cubre=(550.8, 610.7, 8))
pon("edif", "Cortijo de Chaparral Bajo (ruinas)", 1169.0, 680.5,
    "Ruinas del cortijo de Chaparral Bajo, que cita con sus coordenadas " + ANT + "; " + MAPA + " dibuja el edificio unos 80 m más al este. En " + F22 + ", se ven en seco los muros, "
    f"en unos 40 por 30 m. Cotas {co(387.0)} a {co(391.0)}: asoma con el embalse por debajo del {pct(391.0)} % más o menos.", 25, cubre=(1177.7, 681.8, 8))
pon("edif", "Cortijo del Río (desaparecido)", 1261.0, 705.0,
    ML + " rotula aquí el «Cortijo del Río». Según " + ANT + ", que da sus coordenadas, su alberca quedó bajo los lodos. No lo distingo en las fotos. "
    f"Cotas {co(383.7)} a {co(395.9)}.", 60)
pon("edif", "Cortijo de la Isla (era y solar)", 1467.5, 819.5,
    "Sitio del Cortijo de la Isla, que cita con sus coordenadas " + ANT + ". En " + F22 + ", se ven la era, un círculo de unos 25 m, y el solar blanquecino del cortijo. "
    f"Está alto, entre las cotas {co(408.9)} y {co(419.5)}: solo lo moja el embalse por encima del {pct(408.9)} %.", 40)
pon("edif", "Molino de la Cerradura (mapa antiguo)", 1730.5, 690.0,
    ML + " rotula aquí el «Molino de la Cerradura», en la cola del Genil, y " + ANT + " lo cita con sus coordenadas. "
    f"Está en el borde del embalse lleno, entre las cotas {co(412.3)} y {co(419.0)}: solo lo alcanza el agua por encima del {pct(412.3)} %." + IRSE, 150, cubre=(1730.7, 707.9, 8))

# ------------------------------------------------------------------ el resto de los edificios del mapa antiguo, por caseríos
R = [r for r in json.load(open(d0 + "mtn_rojo.json")) if r[3] and r[2] >= 100]       # dentro del embalse lleno y con tamaño de cuadro de edificio
pts = np.array([[r[0], r[1]] for r in R]); lab = -np.ones(len(R), int); ng = 0
for i in range(len(R)):
    if lab[i] >= 0: continue
    lab[i] = ng; pila = [i]
    while pila:
        j = pila.pop(); dd = np.hypot(pts[:, 0] - pts[j, 0], pts[:, 1] - pts[j, 1])
        for k in np.where((dd < 15) & (lab < 0))[0]: lab[k] = ng; pila.append(k)
    ng += 1
NADA22 = [(464.1, 209.5), (734.1, 719.1), (916.7, 868.3), (1316.7, 802.8)]            # mirados en la foto de 2022: en seco y sin restos a la vista
MAS = {(261.3, 374.2): " Están junto al camino y al arroyo de los Marchantes."}
gen = 0
for g in range(ng):
    p = pts[lab == g]; cx, cy = (float(v) for v in p.mean(0)); n = len(p); ext = int(round(2 * float(np.hypot(p[:, 0] - cx, p[:, 1] - cy).max()) * 10 / 10) * 10)
    if any(np.hypot(cx - x, cy - y) <= r for x, y, r in CUBRE): continue
    if n == 1:
        d = ML + " dibuja aquí un edificio."; nombre = "Edificio (mapa antiguo)"
    else:
        d = ML + f" dibuja aquí {n} edificios, repartidos en unos {max(ext, 50)} m alrededor de este punto."; nombre = f"{n} edificios (mapa antiguo)"
    for (x, y), t in MAS.items():
        if np.hypot(cx - x, cy - y) < 3: d += t
    if any(np.hypot(cx - x, cy - y) < 3 for x, y in NADA22): d += " En " + F22 + ", el sitio está en seco y no distingo restos."
    pon("edif", nombre, round(cx, 1), round(cy, 1), d + IRSE, max(100, min(ext, 150))); gen += 1

# ------------------------------------------------------------------ los tramos de pesca (una marca en cada uno) y el agua sin pesca
TJ = json.load(open(d0 + "tramos.json"))
for q in TJ["tramos"]:
    if "marca" not in q: continue
    pon("zpesca", f"Pesca: tramo {q['k']}", q["marca"][0], q["marca"][1],
        f"Tramo {q['k']} de los siete donde la Orden de pesca de Andalucía deja pescar en Iznájar: {q['txt']}. Son unos " + f"{q['largo_m'] / 1000:.1f}".replace(".", ",") + " km de orilla"
        + ". Se puede pescar desde la orilla y, desde embarcación, a menos de 150 m de la orilla de ese día." + (" Este tramo queda " + q["cond"] + "." if q["cond"] else "")
        + " Fuera de los tramos (en morado en el mapa) no se puede pescar.", 30, siempre=True, u="tramo autorizado",
        src="Orden de 13‑01‑2023 de la Junta de Andalucía (BOJA nº 15), anexo V.2. El tramo lo he pasado yo al mapa con sus coordenadas: puede no coincidir al metro.")

sal = d0 + "extras.json"
E = json.load(open(sal)) if os.path.exists(sal) else {}
E["pois_extra"] = P; E["pois_cambia"] = CAMBIA
E["lineas_extra"] = [
    dict(n="Puente del Molinillo", pts=[[801.0, 641.5], [802.8, 649.5]]),
    dict(n="Carretera vieja de Rute (traza de la foto de 1956)", pts=[[494.5, 200], [495.5, 207], [496.8, 215], [497.5, 222], [497.3, 230], [496.3, 236], [493.5, 239.5], [490, 242], [486.8, 245]]),
    dict(n="Calle que bajaba al Genil (foto de 1956)", pts=[[899.5, 757], [899.5, 793]]),
    dict(n="Puente del Genil al pie de Iznájar (foto de 1956)", pts=[[885.5, 795.5], [889.5, 794]]),
    dict(n="Puente de la carretera vieja de Loja (foto de 1956)", pts=[[992.5, 786], [1001, 794.5]]),
]
E["zonas_mascara"] = [dict(n="Sin pescar: fuera de los siete tramos de la Orden de pesca", npy="sin_pesca.npy", tipo=2, suave=True)]
json.dump(E, open(sal, "w"), ensure_ascii=False, indent=1)
print(sal, len(P), "marcas a mano (", gen, "de caseríos del mapa y", len(TJ["tramos"]), "de tramos de pesca);", len(E["lineas_extra"]), "líneas; sin pesca", TJ["ha_sin_pesca"], "de", TJ["ha_lleno"], "ha")
