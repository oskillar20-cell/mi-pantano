"""Embalse del Ebro: lo puesto a mano. Escribe pois_extra, lineas_extra y zonas_mascara en dat/ebro/extras.json (lo lee monta_c.py).
La foto más baja de la serie del IGN es la PNOA de 2023 (agua a 831,25 m del IGN, el 29 %); le siguen las de 2017 (833,0; 42 %) y 2020 (833,75; 48 %).
El vuelo de 1956 ya pilló el embalse al 88 %, así que lo que está por debajo del 29 % no ha salido en ninguna foto aérea: sale del mapa 1:50.000
de primera edición, que en estas hojas es ANTERIOR al embalse (dibuja la vega con sus pueblos, carreteras y puentes).
Cómo se ha hecho:
  - p/mtn_rojo.py saca 52 cuadros de edificio del mapa antiguo dentro del embalse lleno; agrupados, son los barrios que se marcan aquí. Cada
    grupo se ha mirado en la foto de 2023 (p/foto_recortes.py) cuando su suelo está por encima de 831 m; los más hondos van con la posición del mapa.
  - Las pilas del puente de Noguerol y el espigón de Horna se han situado en la foto de 2023 y su altura sale de comparar fotos de seis años
    (2023, 2017, 2020, 2007, 2010 y 2014) con el nivel de cada una (cota_fotos.json): en cuáles asoman y en cuáles ya no.
  - Los tipos de marca válidos son los de TIPOS en index.html (edif, puente, alto…): «pied» es una capa, no un tipo.
  - Los peligros que nombra la Confederación (anexo 2 de las instrucciones de navegación, 19-03-2026) no traen coordenadas: el saliente de
    Arroyo se ha situado por el relieve (m/T.npy) y la foto; los islotes flotantes de Villanueva de las Rozas no se han localizado y no se marcan.
  - El límite entre Cantabria y Burgos sale de OpenStreetMap (vec/divisions_division_area.parquet); cantabria.npy es la parte cántabra del marco.
Las posiciones van en celdas del marco (10 m); las cotas de los textos son oficiales (altura del IGN menos 0,3 m).
Uso: python3 dat/ebro/extras.py"""
import json, os, numpy as np

d0 = os.path.dirname(os.path.abspath(__file__)) + "/"
S = np.load(d0 + "fondo_sat.npz"); vt, zt = S["vt"].astype(float), S["zt"].astype(float)
A = json.load(open(d0 + "m/a.json")); T = np.load(d0 + "m/T.npy"); VA = np.load(d0 + "m/vaso.npy")
CAP, ZF, OFF = 541.0, float(A["zFull"]), -0.3
Vc = np.linspace(float(vt[0]), CAP, 601); zc = np.maximum.accumulate(np.interp(Vc, vt, zt)); zc[-1] = ZF
def pct(z_ign):                                            # % de embalse con el agua a esa altura del IGN
    return int(round(float(np.interp(z_ign, zc, Vc)) / CAP * 100))
def co(z_ign, dec=0):                                      # cota oficial
    return f"{z_ign + OFF:.{dec}f}".replace(".", ",")
def ras(z_alto):                                           # entre qué porcentajes queda a ras de agua o con menos de 1,5 m encima
    return f"entre el {pct(z_alto - 0.3)} y el {pct(z_alto + 1.5)} %"

MAPA = "el mapa 1:50.000 de antes del embalse"
F23 = f"la foto aérea de 2023, con el embalse en la cota {co(831.25, 1)} (el {pct(831.25)} %)"
F17 = f"la de 2017 (el {pct(833.0)} %)"; F20 = f"la de 2020 (el {pct(833.75)} %)"; F07 = f"la de 2007 (el {pct(834.25)} %)"
F10 = f"la de 2010 (el {pct(835.25)} %)"; F14 = f"la de 2014 (el {pct(836.5)} %)"
IRSE = " Posición del mapa antiguo, que puede irse unas decenas de metros."
NUNCA = " El agua no ha bajado tanto desde el otoño de 1995 (86 hm³, el 16 %), y no hay foto aérea que lo enseñe: no sé qué queda en pie."
P = []
def pon(t, n, x, y, d, p=30, **k):                         # k: za, zam, siempre
    P.append(dict(t=t, n=n, x=x, y=y, d=d, p=p, **k))

# ------------------------------------------------------------------ el puente de Noguerol: pilas sin demoler entre Arija y La Población
Z_PILA = 834.0                                             # lo alto de las pilas más altas: asoman en 2020 (833,75) y ya no en 2007 (834,25)
NOG = ("Restos del puente de Noguerol, que unía Arija con La Población por encima de la vega: unos 850 m y 25 ojos según Marta Martínez Arnaiz (Boletín de la Institución Fernán González, 2000), "
       "que cuenta que se hundió por el centro y después se voló; el blog de iAgua de Roberto Ruiz Robles fecha el hundimiento a finales de septiembre de 1952, seis semanas después de inaugurarse el embalse. "
       "Las pilas no se demolieron: siguen en fila, de norte a sur, a lo largo de unos 780 m, con el fondo unos 10 m por debajo en el centro. ")
pon("puente", "Puente de Noguerol: pilas sin demoler (lado de La Población)", 1511.0, 490.0,
    NOG + "En " + F23 + ", asoman unas veinte; en " + F17 + " y en " + F20 + " todavía asoman las más altas, y en " + F07 + " ya no se ve ninguna. "
    f"De ahí saco que lo alto de las pilas más altas anda por la cota {co(Z_PILA, 1)}, con unos 70 cm de margen: no es una cota medida. "
    f"OJO AL NAVEGAR entre Arija y La Población: con el embalse {ras(Z_PILA)} las pilas más altas quedan a ras de agua o con menos de metro y medio encima y no se ven (una de cada cuatro semanas desde 1997 según el boletín); "
    f"por debajo del {pct(Z_PILA - 0.3)} % van asomando, y las más bajas siguen tapadas hasta cerca del {pct(831.25)} %. "
    "La Confederación lo da como riesgo de colisión bajo el agua («restos de pilas sin demoler»). "
    "El arranque del lado norte, sobre una punta de tierra unos 150 m más arriba, sigue asomando en " + F14 + ".",
    5, za=Z_PILA + OFF, zam=0.7, siempre=True)
pon("puente", "Puente de Noguerol: pilas sin demoler (lado de Arija)", 1520.5, 548.0,
    "Tramo sur de la fila de pilas del puente de Noguerol (mira la marca del lado de La Población, 600 m al norte, para la historia y las fuentes). "
    "En " + F23 + ", y en " + F17 + " asoman ocho pilas entre este punto y la punta de arena de Arija; en " + F20 + " quedan cinco a la vista y en " + F07 + " ninguna. "
    f"Lo alto de las más altas anda por la cota {co(Z_PILA, 1)} (unos 70 cm de margen; no es una cota medida). "
    f"OJO AL NAVEGAR: con el embalse {ras(Z_PILA)} quedan a ras de agua o con menos de metro y medio encima.",
    6, za=Z_PILA + OFF, zam=0.7, siempre=True)

# ------------------------------------------------------------------ el espigón de Horna, en la cola
Z_ESP = 835.6                                              # a ras en la foto de 2010 (835,25), tapado en la de 2014 (836,5)
pon("edif", "Espigón de Horna", 422.8, 887.0,
    "Dique recto de unos 150 m que sale de la orilla sur hacia el norte, en la cola del embalse, unos 450 m al sureste del puente de Horna. "
    "Se ve entero en " + F23 + ", y en " + F20 + ", casi a ras de agua en " + F10 + " y tapado en " + F14 + ": "
    f"lo alto debe de andar por la cota {co(Z_ESP, 1)}, con unos 60 cm de margen. No es una cota medida, y el relieve del mapa no lo recoge (el láser lo pilló tapado). "
    f"OJO AL NAVEGAR por la cola de Horna con el embalse {ras(Z_ESP)}: queda a ras de agua o con menos de metro y medio encima (una de cada tres semanas desde 1997). Con el embalse lleno tiene unos 3 m de agua. "
    "La Confederación lo da como riesgo de colisión bajo el agua («Espigón en Horna»).",
    8, za=Z_ESP + OFF, zam=0.6, siempre=True)

# ------------------------------------------------------------------ los lomos de Arroyo, frente a la presa
pon("alto", "Saliente de Arroyo: lomo sumergido", 745.0, 917.0,
    "Lomo de tierra que sale de Arroyo hacia el este, frente a la presa, a lo largo de unos 750 m. "
    f"La cresta va hacia la cota {co(835.8, 1)} en los primeros 450 m y baja hasta la {co(829.5, 0)} en la punta; por el lado sur cae de golpe más de 10 m al cauce viejo que lleva a la presa. "
    "En " + F23 + ", está en seco de punta a punta. "
    f"OJO AL NAVEGAR: con el embalse lleno solo le quedan unos 3 m de agua encima, y {ras(835.8)} queda a ras de agua o con menos de metro y medio. "
    "Es lo que encaja con el «Saliente en Arroyo» que la Confederación da como riesgo de colisión bajo el agua; su aviso no trae coordenadas.", 9, siempre=True)
pon("alto", "Lomo al norte de Arroyo", 670.0, 891.0,
    "Otro lomo, más corto y más bajo, que sale del pueblo de Arroyo hacia el norte unos 250 m. "
    f"La cresta va de la cota {co(833.0, 0)} a la {co(830.0, 0)}: asoma con el embalse por debajo del {pct(832.5)} % (en " + F23 + ", es una barra de arena) y {ras(832.5)} queda a ras de agua.", 25)

# ------------------------------------------------------------------ el este: el fondo sube muy despacio
yy, xx = np.mgrid[0:T.shape[0], 0:T.shape[1]]
def _lado(ax, ay, bx, by): return (bx - ax) * (yy - ay) - (by - ay) * (xx - ax)
tri = (_lado(2004, 198, 2351, 452) >= 0) & (_lado(2351, 452, 1457, 792) >= 0) & (_lado(1457, 792, 2004, 198) >= 0) & VA & (T <= ZF)
def _somero(z):                                            # ha del triángulo con menos de 2 m de agua cuando el embalse está a la altura z
    return int(round(float((tri & (T < z) & (T > z - 2.0)).sum()) / 100, -1))
pon("alto", "Poco fondo: rampa de Cabañas de Virtus y Corconte", 2120.0, 470.0,
    "En el este del embalse (la llanura de la Virga) el fondo sube muy despacio hacia Cabañas de Virtus y Corconte, unos 2 m por kilómetro, así que siempre hay una franja ancha con muy poca agua que se mueve con el nivel. "
    f"Dentro del triángulo que forman Corconte, Cabañas de Virtus y Arija, con menos de 2 m de agua hay unas {_somero(835.5)} ha con el embalse al {pct(835.5)} %, unas {_somero(833.75)} al {pct(833.75)} % "
    f"y unas {_somero(831.25)} al {pct(831.25)} %. El centro del triángulo, en cambio, es de lo más hondo de esta parte (unos 14 m con el embalse lleno). "
    "La Confederación señala todo ese triángulo como zona de riesgo de colisión bajo el agua por el poco nivel. Mira la hondura del día en el mapa antes de entrar con motor. "
    "Ojo: en esta zona más de un tercio del fondo es estimado, no medido (sale rayado).", 14, siempre=True)

# ------------------------------------------------------------------ la torre de Villanueva
pon("edif", "Torre de la iglesia de Villanueva de las Rozas («la catedral de los peces»)", 957.0, 917.0,
    "Torre de la iglesia vieja de Villanueva de las Rozas, de finales del siglo XIX: es lo único que quedó en pie del templo al llenarse el embalse. "
    f"Está en la orilla sur, con el pie hacia la cota {co(831.9, 1)}: el agua la rodea con el embalse por encima del {pct(832.0)} %, y por eso se llega por una pasarela de madera. "
    "Se puede subir por su escalera de caracol (datos de la torre, de EscapadaRural). Desde el agua sirve de referencia: se ve siempre.", 12, siempre=True)

# ------------------------------------------------------------------ los pueblos del mapa antiguo
pon("edif", "Medianedo: solar del pueblo", 712.0, 845.0,
    "Medianedo, uno de los pueblos que el embalse tapó enteros (era de Las Rozas de Valdearroyo). " + MAPA[0].upper() + MAPA[1:] + " pinta aquí siete cuadros de casas, "
    f"con el suelo entre las cotas {co(826.5, 0)} y {co(829.0, 0)} (fondo medido con imágenes de satélite): solo sale con el embalse por debajo del {pct(829.0)} %." + NUNCA +
    f" Con el embalse lleno tiene unos {ZF - 828.7:.0f} m de agua encima." + IRSE, 20)
pon("edif", "La Magdalena: solar del pueblo y su iglesia", 653.0, 783.0,
    "La Magdalena, otro de los pueblos tapados enteros. " + MAPA[0].upper() + MAPA[1:] + " lo dibuja aquí, con su iglesia, junto al arroyo Proncio y la carretera de Orzales, y rotula la cota 830 a su lado "
    f"(la {co(829.5, 0)} en la escala de ahora): saldría con el embalse por debajo del {pct(829.5)} %, más o menos. El fondo aquí es estimado y está ajustado a esa cota del mapa." + NUNCA + IRSE, 21)
pon("edif", "Quintanilla de Valdearroyo: solar del pueblo", 753.0, 826.0,
    "Quintanilla (la de Valdearroyo), el más hondo de los pueblos tapados. " + MAPA[0].upper() + MAPA[1:] + " pinta aquí tres cuadros de casas y rotula la cota 827 junto al río "
    f"(la {co(826.5, 0)} de ahora): con el embalse lleno tiene unos 12 m de agua encima. El agua no ha bajado hasta aquí en ninguna de las 220 imágenes de satélite que he usado (de 1988 a 2026), así que la posición y la cota salen solo del mapa, "
    "y el fondo del mapa de hondura es estimado en esta zona. No sé qué queda en pie." + IRSE, 22)
pon("edif", "Quintanilla de Bustamante: solar del pueblo", 1144.0, 546.0,
    "La otra Quintanilla, junto a Bustamante y La Costana, que las crónicas dan también por perdida. " + MAPA[0].upper() + MAPA[1:] + " pinta el caserío aquí. "
    f"El relieve da el suelo entre las cotas {co(836.9, 1)} y {co(838.7, 1)}: el agua solo lo alcanza con el embalse por encima del {pct(836.9)} %. "
    "En " + F23 + ", está en seco: se ven los caminos viejos y una mancha de árboles donde estaban las casas; no distingo paredes.", 24, siempre=True)
pon("edif", "Llano viejo: solar del pueblo", 1181.0, 783.0,
    MAPA[0].upper() + MAPA[1:] + " pinta el pueblo de Llano aquí (diez cuadros de casas), unos 600 m al oeste del Llano de ahora, en lo que hoy es una lengua de arena que sale al bajar el agua. "
    f"Suelo entre las cotas {co(828.7, 0)} y {co(833.8, 0)}: empieza a salir con el embalse por debajo del {pct(833.0)} %. "
    "En " + F23 + ", la lengua está en seco y en el agua somera de su lado sur se transparentan líneas rectas de cimientos.", 23, siempre=True)
pon("edif", "Llano viejo: cimientos en el agua somera", 1175.0, 788.0,
    "Líneas rectas de cimientos que se transparentan al sur de la lengua de arena de Llano viejo en " + F23 + f". Suelo hacia la cota {co(830.9, 1)}.", 45)
pon("edif", "Arija: restos en la playa", 1527.0, 726.0,
    "Un círculo de unos 30 m de diámetro y cimientos rectos a su lado, en seco en " + F23 + ". "
    "" + MAPA[0].upper() + MAPA[1:] + " pinta casas en esta parte baja de Arija, que perdió calles, casas y dos puentes al llenarse el embalse (Martínez Arnaiz). No sé qué eran. "
    f"Suelo hacia la cota {co(831.4, 1)}: salen con el embalse por debajo del {pct(831.5)} %.", 40)
pon("puente", "Puente de la carretera vieja de Las Rozas a Llano", 1100.0, 810.0,
    MAPA[0].upper() + MAPA[1:] + " dibuja aquí el puente con el que la carretera vieja de Las Rozas a Llano cruzaba el río de la vega. "
    f"Está en lo más hondo de esta parte (fondo estimado, hacia la cota {co(823.0, 0)}; unos 15 m de agua con el embalse lleno) y no ha salido nunca en las fotos ni en las imágenes de satélite: no sé si sigue en pie." + IRSE, 50)
pon("edif", "Parador de la carretera vieja", 1055.0, 843.0,
    MAPA[0].upper() + MAPA[1:] + " rotula aquí un «Parador» (una venta) al borde de la carretera vieja de Las Rozas a Llano. "
    f"Fondo estimado, hacia la cota {co(822.9, 0)}; no ha salido nunca en las fotos: no sé qué queda." + IRSE, 55)

E = {}
sal = d0 + "extras.json"
E["pois_extra"] = P
E["lineas_extra"] = [
    dict(n="Puente de Noguerol: fila de pilas", pts=[[1509, 476], [1511, 490], [1513, 502], [1515.5, 518], [1518.5, 535.5], [1520.3, 546], [1522, 559]]),
    dict(n="Espigón de Horna", pts=[[422.6, 885.5], [423.0, 893], [423.4, 901]])]
def cantabria():                                           # parte cántabra del marco, de los límites de OpenStreetMap que baja prepara.py (vec/)
    import pyarrow.parquet as pq, shapely, shapely.wkb, pyproj
    from skimage.draw import polygon as skpoly
    e0, n1, W, H, c = json.load(open(d0 + "marco.json"))["marco"]; tr = pyproj.Transformer.from_crs(4326, 25830, always_xy=True)
    g = [shapely.wkb.loads(r["geometry"]) for r in pq.read_table(d0 + "vec/divisions_division_area.parquet").to_pylist() if r.get("subtype") == "region" and r.get("region") == "ES-CB"][0]
    caja = shapely.geometry.box(*pyproj.Transformer.from_crs(25830, 4326, always_xy=True).transform_bounds(e0, n1 - H * c, e0 + W * c, n1)).buffer(0.01)
    g = shapely.transform(g.intersection(caja), lambda q: np.column_stack(tr.transform(q[:, 0], q[:, 1]))); M = np.zeros((H, W), bool)
    for p in (g.geoms if g.geom_type == "MultiPolygon" else [g]):
        for k, an in enumerate([p.exterior] + list(p.interiors)):
            rr, cc = skpoly((n1 - np.array(an.xy[1])) / c, (np.array(an.xy[0]) - e0) / c, (H, W)); M[rr, cc] = k == 0
    return M
C = cantabria(); np.save(d0 + "cantabria.npy", C); lleno = VA & (T <= ZF)
E["zonas_mascara"] = [dict(n="Cantabria: prohibido pescar desde embarcación o flotador", npy="cantabria.npy", tipo=2, suave=45)]
json.dump(E, open(sal, "w"), ensure_ascii=False, indent=1)
print(sal, len(P), "marcas a mano;", len(E["lineas_extra"]), "líneas; Cantabria", int(round((lleno & C).sum() / 100)), "ha de", int(round(lleno.sum() / 100)), "; Burgos", int(round((lleno & ~C).sum() / 100)), "ha")
for q in P: print(" ", q["t"], q["n"], "|", len(q["d"]))
print(P[5]["d"])
