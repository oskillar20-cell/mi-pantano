"""Guadalcacín II: lo puesto a mano. Escribe pois_extra, lineas_extra y zonas_mascara en dat/guadalcacin/extras.json (lo lee monta_c.py).
El embalse de ahora (presa de 1995, llena por primera vez en 2013) tapa el pantano viejo de Guadalcacín, cuya presa quedó unos 200 m aguas arriba
de la nueva. Las fotos que más enseñan son la PNOA de 2008 (agua a 70,25 m del IGN, el 17 %) y la de 2022 (78,5 m, el 31 %).
Cómo se ha hecho:
  - p/mtn_rojo.py saca 16 cuadros de edificio del mapa antiguo dentro del embalse lleno; cada uno se ha mirado en las fotos de 1956, 2008 y 2022
    (p/foto_recortes.py). Los que no se reconocen en ninguna van al final, con la posición del mapa.
  - La presa vieja y sus dos torres salen de la foto de 2008, donde asoman; el puente viejo de la carretera de Algar, de las fotos de 2008 y
    2022 (en seco) y de 2006 (recién cubierto), y la cota de su tablero del relieve de 5 m del IGN (c1_5.npy da 82,9-83,1 m encima del puente).
  - Las cotas del suelo salen del relieve montado (m/T.npy); por debajo de 92,35 m es fondo medido con imágenes de satélite.
  - Los tramos de pesca salen de p/tramos_pesca.py guadalcacin (hay que pasarlo antes).
Las posiciones van en celdas del marco (10 m); las cotas de los textos son oficiales (altura del IGN más 0,5 m).
Uso: python3 p/tramos_pesca.py guadalcacin && python3 dat/guadalcacin/extras.py"""
import json, os, numpy as np

d0 = os.path.dirname(os.path.abspath(__file__)) + "/"
S = np.load(d0 + "fondo_sat.npz"); vt, zt = S["vt"].astype(float), S["zt"].astype(float)
CAP, ZF, OFF = 800.0, 100.7136, 0.5
Vc = np.linspace(float(vt[0]), CAP, 601); zc = np.maximum.accumulate(np.interp(Vc, vt, zt)); zc[-1] = ZF
def pct(z_ign):                                            # % de embalse con el agua a esa altura del IGN
    return int(round(float(np.interp(z_ign, zc, Vc)) / CAP * 100))
def co(z_ign, dec=0):                                      # cota oficial
    return f"{z_ign + OFF:.{dec}f}".replace(".", ",")

MAPA = "el mapa antiguo del IGN (de antes del embalse nuevo)"
ML = MAPA[0].upper() + MAPA[1:]
F56 = "la foto aérea de 1956, con el pantano viejo"
F08 = f"la foto aérea de 2008, con el embalse en la cota {co(70.25, 1)} (el {pct(70.25)} %)"
F22 = f"la foto aérea de 2022, con el embalse en la cota {co(78.5, 1)} (el {pct(78.5)} %)"
IRSE = " Posición del mapa, que puede irse unas decenas de metros."
P = []; CUBRE = []
def pon(t, n, x, y, d, p=30, cubre=None, **k):                 # k: za, zam, siempre, u, src
    P.append(dict(t=t, n=n, x=x, y=y, d=d, p=p, **k))
    if cubre: CUBRE.append(cubre)

# ------------------------------------------------------------------ la presa vieja, a unos 200 m aguas arriba de la nueva
pon("edif", "Presa vieja de Guadalcacín, con sus dos torres", 155.2, 463.8,
    "La presa del pantano viejo de Guadalcacín (la Wikipedia la fecha en 1922) sigue entera bajo el agua, unos 200 m aguas arriba de la presa nueva: un muro de unos 110 m que cruza la garganta de norte a sur, "
    "con dos torres redondas de unos 8 m de diámetro pegadas a él. En " + F08 + ", las dos torres asoman más o menos un metro y la coronación del muro se transparenta justo debajo del agua, de orilla a orilla. "
    f"De ahí saco que la coronación anda por la cota {co(69.5)} y lo alto de las torres por la {co(71.3)}, con un metro de margen: no son cotas medidas. "
    f"OJO AL NAVEGAR junto a la presa con el embalse por debajo del {pct(73.5)} %: entre el {pct(67.5)} y el {pct(73.5)} % el muro y las torres quedan a ras de agua o con menos de 2 m encima, y por debajo del {pct(69.5)} % el muro asoma y corta el paso. "
    f"Desde que se llenó el embalse nuevo lo más bajo ha sido el 16 % (127 hm³ en marzo de 2024 y 128 en 2008): justo a esa altura. "
    "Entre la presa vieja y la nueva el fondo del mapa no vale: ahí está la garganta de aguas abajo de la presa vieja y el pie de la escollera de la nueva, y las imágenes de satélite no lo han visto nunca en seco.",
    15, za=71.8, zam=1.5, siempre=True)

# ------------------------------------------------------------------ el puente viejo de la carretera de Algar, en Picao
pon("puente", "Puente viejo de la carretera de San José del Valle a Algar", 1257.5, 881.2,
    "Puente de la carretera vieja sobre el Majaceite, en Picao, unos 350 m al norte del viaducto de ahora (OpenStreetMap lo rotula «antiguo carretera y puente»). Mide unos 130 m, tiene pilas con tajamares y sigue entero: "
    "en " + F08 + ", y en " + F22 + ", está fuera del agua de punta a punta, y en la de 2006, con el embalse en la cota " + co(83.5, 1) + ", se adivina recién cubierto. "
    f"El relieve del IGN da el tablero hacia la cota {co(83.0, 1)} y el fondo del río está unos 5 m más abajo. "
    f"OJO AL NAVEGAR por la cola del Majaceite con el embalse entre el {pct(81.0)} y el {pct(85.0)} %: el puente queda a ras de agua o con menos de 2 m encima, atravesado de orilla a orilla. Por debajo del {pct(83.0)} % asoma.",
    10, za=83.5, zam=0.7)

# ------------------------------------------------------------------ El Mimbral
pon("edif", "Ruinas de El Mimbral: ermita y cortijo", 869.8, 700.6,
    "Tres ruinas juntas en la orilla sur, al final del camino de El Mimbral: una casa de varias habitaciones (unos 25 por 20 m), una nave estrecha de unos 10 por 30 m y un recinto grande con patio (unos 45 por 40 m). "
    "Aquí estaba la ermita del Mimbral, de los siglos XVI y XVII, que quedó bajo el agua en 1995 junto con el cementerio viejo de San José del Valle (los restos se trasladaron antes); según El Salto (marzo de 2024), "
    "de la ermita solo queda en pie una pared. No sé decir cuál de las tres ruinas es la ermita: en la foto no se distingue. "
    "Se ven en seco en " + F08 + ", y en " + F22 + f", con el agua al pie. El suelo está entre las cotas {co(79.2)} y {co(80.0)}: asoman con el embalse por debajo del {pct(79.5)} %.", 40, cubre=(865.0, 702.0, 14))
pon("edif", "El Mimbral: alberca redonda y cimientos", 863.8, 705.0,
    "Al pie de las ruinas de El Mimbral, más cerca del agua: un recinto redondo de unos 12 m (alberca o era) y los cimientos de dos construcciones pequeñas. Se ven en " + F08 + ". "
    f"El suelo está hacia la cota {co(76.4)}: quedan en seco con el embalse por debajo del {pct(76.4)} %.", 20)

# ------------------------------------------------------------------ cortijos de la orilla del pantano viejo, frente a la presa
pon("edif", "Cortijo en ruinas de la punta (fotos de 1956 y 2008)", 257.3, 467.8,
    "En " + F56 + ", hay aquí un cortijo con varios edificios en la orilla. En " + F08 + ", quedan los cimientos de un edificio de unos 35 por 45 m en la punta, justo al borde del agua, "
    f"y los de otro más pequeño unos 80 m al noreste. El suelo está entre las cotas {co(71.5)} y {co(72.3)}: asoman con el embalse por debajo del {pct(71.8)} %.", 30, cubre=(259.0, 464.0, 12))
pon("edif", "Edificio en un islote del pantano viejo (foto de 1956)", 246.0, 450.5,
    "En " + F56 + ", se ve un edificio con su tejado en un islote, a unos 150 m del cortijo de la punta; " + MAPA + " también lo dibuja. "
    f"El suelo está hacia la cota {co(66.4)}: en " + F08 + f", seguía bajo el agua, y no sé qué queda. Solo quedaría en seco con el embalse por debajo del {pct(66.4)} %, y nunca ha bajado tanto.", 30, cubre=(245.5, 448.5, 6))
pon("edif", "Edificio de la orilla del pantano viejo (foto de 1956)", 277.0, 597.5,
    "En " + F56 + ", se ve aquí un edificio en la orilla del pantano viejo, y " + MAPA + " dibuja dos. "
    f"El suelo está hacia la cota {co(66.4)}: en " + F08 + ", seguía bajo el agua, y no sé qué queda.", 40, cubre=(276.6, 597.0, 8))
pon("edif", "Edificio de la orilla del pantano viejo (foto de 1956)", 287.0, 612.0,
    "En " + F56 + ", se ve aquí un edificio pequeño al borde del agua del pantano viejo; " + MAPA + " también lo dibuja. "
    f"El suelo está hacia la cota {co(63.9)}: no ha vuelto a quedar en seco desde que se llenó el embalse nuevo.", 40, cubre=(287.0, 612.5, 6))
pon("edif", "Cortijo en ruinas (fotos de 1956 y 2008)", 272.5, 681.5,
    "En " + F56 + ", hay aquí un cortijo de naves largas en una punta de la orilla sur del pantano viejo. En " + F08 + ", se distinguen sus restos en seco. "
    f"El suelo está entre las cotas {co(73.4)} y {co(75.5)}: asoman con el embalse por debajo del {pct(74.5)} %.", 40, cubre=(274.8, 685.6, 8))

# ------------------------------------------------------------------ por encima de El Mimbral
pon("edif", "Cortijo en ruinas con corral (foto de 2008)", 891.5, 713.5,
    "Ruinas de un cortijo de unos 30 por 65 m, con varias habitaciones y un corral, unos 250 m al este de El Mimbral. Se ve entero en " + F08 + ", y ya sale en la de 1956. "
    f"El suelo está hacia la cota {co(82.0)}: queda en seco con el embalse por debajo del {pct(82.0)} %.", 25)
pon("edif", "Edificios del cruce de caminos (foto de 1956)", 899.0, 726.5,
    "En " + F56 + ", se ven dos o tres edificios en el cruce de la carretera vieja con el camino de El Mimbral, y " + MAPA + " dibuja uno. En la foto de 2008 el sitio está en seco y no distingo muros. "
    f"Está entre las cotas {co(84.6)} y {co(88.4)}: lo cubre el agua con el embalse por encima del {pct(84.6)} %.", 60, cubre=(896.1, 730.2, 8))

# ------------------------------------------------------------------ el brazo de los Navazos: cortijo de la carretera vieja y su arboleda
pon("edif", "Cortijo junto a la carretera vieja (foto de 1956)", 1010.0, 609.0,
    "En " + F56 + ", se ve aquí un cortijo con su cercado, pegado a un camino y a un arroyo; " + MAPA + " también lo dibuja. "
    f"El suelo está hacia la cota {co(66.6)}: en " + F08 + ", estaba bajo casi 4 m de agua, y no sé qué queda.", 40, cubre=(1014.9, 610.1, 8))
pon("arbol", "Hilera de árboles hundidos (foto de 2008)", 1016.0, 613.0,
    "En " + F08 + ", asoman del agua las copas de una hilera de árboles de más de 400 m, la que seguía el camino y el arroyo del cortijo de al lado, con unos 4 m de agua encima del suelo. "
    f"Eso fue trece años después de llenarse el embalse: no sé cuántos troncos siguen en pie. El suelo está hacia la cota {co(66.6)}; con el embalse por encima del {pct(72.0)} % no se ve nada desde arriba.", 150)

# ------------------------------------------------------------------ en lo alto: solo los moja el embalse casi lleno
pon("edif", "Nave y corrales dentro de la cota de embalse (foto de 2022)", 1501.5, 781.0,
    "Nave agrícola de unos 35 por 25 m con sus cercas, en uso en " + F22 + "; en la de 2008 había además una casa con árboles al lado, que en 2022 ya no está, y " + MAPA + " dibuja un edificio. "
    f"El relieve del IGN da el suelo entre las cotas {co(98.1)} y {co(100.0)}, por debajo del lleno ({co(ZF, 1)}): el agua llega aquí con el embalse por encima del {pct(98.1)} %, y con él lleno la nave queda con 1 o 2 m de agua. "
    "Por los volúmenes del boletín, el agua debió de llegarle en 2010, en 2013 y en marzo de 2026.", 30, siempre=True, cubre=(1502.5, 783.8, 8))
pon("edif", "Edificio largo (foto de 1956)", 445.5, 728.0,
    "En " + F56 + ", se ve aquí un edificio largo, de unos 30 m, junto a un camino; " + MAPA + " también lo dibuja. En " + F22 + ", el sitio está en seco y no queda nada a la vista. "
    f"El suelo está hacia la cota {co(93.0)}: lo cubre el agua con el embalse por encima del {pct(93.0)} %.", 40, cubre=(445.0, 733.5, 8))

# ------------------------------------------------------------------ el resto de los cuadros de edificio del mapa antiguo
R = [r for r in json.load(open(d0 + "mtn_rojo.json")) if r[3] and r[2] >= 100]       # dentro del embalse lleno y con tamaño de cuadro de edificio
gen = 0
for r in R:
    if any(np.hypot(r[0] - q["x"], r[1] - q["y"]) <= 6 for q in P) or any(np.hypot(r[0] - x, r[1] - y) <= rr for x, y, rr in CUBRE): continue
    z = float(r[4])
    pon("edif", "Edificio (mapa antiguo)", round(r[0], 1), round(r[1], 1),
        ML + f" dibuja aquí un edificio. No lo reconozco en las fotos de 1956 ni de 2008. El suelo está hacia la cota {co(z)}." + IRSE, 100, **(dict(siempre=True) if z > ZF - 2 else {})); gen += 1

# ------------------------------------------------------------------ los tramos de pesca desde orilla (una marca en cada uno) y el agua sin pesca
TJ = json.load(open(d0 + "tramos.json"))
for q in TJ["tramos"]:
    if "marca" not in q: continue
    pon("zpesca", f"Pesca desde orilla: tramo {q['k']}, {q['txt']}", q["marca"][0], q["marca"][1],
        f"Tramo {q['k']}) «{q['txt']}», uno de los seis donde la Junta de Andalucía deja la pesca libre desde la orilla en Guadalcacín II. "
        "Entre los dos puntos que da la resolución hay unos " + f"{q['largo_m'] / 1000:.1f}".replace(".", ",") + " km de orilla"
        + (f" (la resolución dice {q['oficial_m']:,} m)".replace(",", ".") if q.get("oficial_m") and abs(q["largo_m"] - q["oficial_m"]) > 0.15 * q["oficial_m"] else "")
        + ". Solo desde la orilla, de la salida a la puesta del sol: sin pato, sin meterse en el agua y sin sillas que la toquen. "
        "Fuera de los tramos (en morado en el mapa) no se puede pescar desde la orilla.", 30, siempre=True, u="pesca libre desde la orilla",
        src="Resolución de 16‑09‑2019 de la Junta de Andalucía (BOJA nº 182). El tramo lo he pasado yo al mapa con sus coordenadas: puede no coincidir al metro.")

sal = d0 + "extras.json"
E = json.load(open(sal)) if os.path.exists(sal) else {}
E["pois_extra"] = P
E["lineas_extra"] = [
    dict(n="Presa vieja de Guadalcacín", pts=[[155.2, 457.3], [155.3, 461.7], [155.0, 465.9], [155.8, 468.6]]),
    dict(n="Puente viejo de la carretera de Algar", pts=[[1252.5, 886.5], [1262.5, 876.0]]),
]
E["zonas_mascara"] = [dict(n="Sin pesca desde la orilla: fuera de los seis tramos autorizados", npy="sin_pesca.npy", tipo=2, suave=45)]   # casi todo el embalse: más claro que en Iznájar (85)
json.dump(E, open(sal, "w"), ensure_ascii=False, indent=1)
print(sal, len(P), "marcas a mano (", gen, "del mapa sin reconocer y", len(TJ["tramos"]), "de tramos de pesca);", len(E["lineas_extra"]), "líneas; sin pesca", TJ["ha_sin_pesca"], "de", TJ["ha_lleno"], "ha")
for q in P:
    if "za" in q: print("  za", q["n"][:40], q["za"], q["zam"])
print("  porcentajes: presa vieja", pct(67.5), pct(69.5), pct(73.5), "| puente", pct(81.0), pct(83.0), pct(85.0), "| Mimbral", pct(79.5), pct(76.4), "| nave", pct(98.1))
