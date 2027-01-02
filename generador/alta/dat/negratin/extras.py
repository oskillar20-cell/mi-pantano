"""Negratín: lo puesto a mano. Escribe pois_extra y lineas_extra en dat/negratin/extras.json (lo lee monta_c.py).
La presa se cerró a finales de 1984: el mapa 1:50.000 de primera edición y la foto aérea de 1956 enseñan el valle sin embalsar.
Cómo se ha hecho:
  - p/mtn_rojo.py saca 98 símbolos rojos del mapa antiguo junto al embalse (77 dentro del lleno); muchos son trozos de las dos carreteras, que el
    mapa dibuja en rojo. Los cuadros de edificio con nombre se han buscado uno a uno en la foto de 1956 (p/foto_recortes.py, p/anios.py).
  - El mapa antiguo se va aquí hasta 125 m respecto a la foto (el puente viejo: mapa 1110,715; foto 1121,709), y no siempre hacia el mismo lado
    (son dos hojas). Por eso cada marca dice si su posición es la de la foto de 1956 o la del mapa.
  - El puente viejo: p/puente_s2.py compara, en las 57 imágenes de Sentinel-2, el infrarrojo sobre la línea del puente con el de dos líneas
    paralelas a 40 m. Con el agua por encima de 610,5 m no hay diferencia; entre 610,3 y 608,5 la línea del puente brilla el doble que los lados
    (asoma mientras los lados siguen mojados); por debajo de 608,5 todo está en seco. De ahí sale lo alto de lo que queda: hacia 610,2 m del IGN.
  - Qué se ve hoy: fotos PNOA de 2022 (agua a 613,0 m, el 27 %), 2019 (616,75) y 2008 (617,5).
Las posiciones van en celdas del marco (10 m); las cotas de los textos son oficiales (altura del IGN menos 0,2 m).
Uso: python3 dat/negratin/extras.py"""
import json, os, pickle, numpy as np

d0 = os.path.dirname(os.path.abspath(__file__)) + "/"
S = np.load(d0 + "fondo_sat.npz"); vt, zt = S["vt"].astype(float), S["zt"].astype(float)
A = json.load(open(d0 + "m/a.json")); T = np.load(d0 + "m/T.npy"); VA = np.load(d0 + "m/vaso.npy"); FU = np.load(d0 + "m/fuente.npy")
CAP, ZF, OFF = 571.0, float(A["zFull"]), -0.2
Vc = np.linspace(float(vt[0]), CAP, 601); zc = np.maximum.accumulate(np.interp(Vc, vt, zt)); zc[-1] = ZF
SER = pickle.load(open(d0 + "../../bd/serie.pkl", "rb"))[("Guadalquivir", "Negratín")]
SF = [s[0] for s in SER]; SV = np.array([float(s[2]) for s in SER])
MES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
def pct(z_ign):                                            # % de embalse con el agua a esa altura del IGN
    return int(round(float(np.interp(z_ign, zc, Vc, left=0.0)) / CAP * 100))
def co(z_ign, dec=0):                                      # cota oficial
    return f"{z_ign + OFF:.{dec}f}".replace(".", ",")
def ras(z_alto):                                           # entre qué porcentajes queda a ras de agua o con menos de 1,5 m encima
    return f"entre el {pct(z_alto - 0.3)} y el {pct(z_alto + 1.5)} %"
def zt_(x, y, r=2):                                        # cota del relieve alrededor de una celda
    xi, yi = int(round(x)), int(round(y)); return float(np.median(T[yi - r:yi + r + 1, xi - r:xi + r + 1]))
def visto(z_ign):                                          # cuándo estuvo el agua por debajo de esa altura por última vez, según el boletín
    v = float(np.interp(z_ign, zc, Vc, left=0.0)); i = np.flatnonzero(SV <= v)
    if not len(i):
        return "El boletín no recoge ninguna semana con el agua tan baja desde 1988."
    f = SF[int(i[-1])]; n97 = sum(1 for a, b in zip(SF, SV) if a >= "1997" and b <= v); t97 = sum(1 for a in SF if a >= "1997")
    return (f"Según el boletín, la última semana con el agua por debajo de ese nivel fue la del {int(f[8:10])} de {MES[int(f[5:7]) - 1]} de {f[:4]}"
            + (f"; desde 1997 ha estado por debajo {n97} semanas de {t97}." if n97 else "; desde 1997 no ha vuelto a pasar."))

MAPA = "el mapa 1:50.000 de antes del embalse"
F56 = "la foto aérea de 1956"
F22 = f"la foto aérea de 2022, con el embalse en la cota {co(613.0, 1)} (el {pct(613.0)} %)"
DE_FOTO = " Posición tomada de " + F56 + "."
DE_MAPA = " Posición del mapa antiguo, que en este embalse se va hasta unos 100 m: tómala como zona, no como punto."
QUEDA = " Era una casa de labor de mampostería y tapial: lo normal es que queden los cimientos y un montón de piedra, no muros en pie. No lo he visto."
P = []
def pon(t, n, x, y, d, p=30, **k):                         # k: za, zam, siempre
    P.append(dict(t=t, n=n, x=x, y=y, d=d, p=p, **k))
def hondo(z):                                              # frase de a cuánto queda con el embalse lleno y desde qué porcentaje se tapa
    return f"El suelo está hacia la cota {co(z)}: se tapa con el embalse por encima del {pct(z)} % y con él lleno quedan unos {ZF - z:.0f} m de agua encima."

# ------------------------------------------------------------------ el puente viejo de la carretera de Zújar a Pozo Alcón
Z_PTE = 610.2                                              # lo alto de lo que queda, por las imágenes de Sentinel-2 (ver arriba)
zb = zt_(1121, 709)
pon("puente", "Puente viejo de la carretera de Zújar a Pozo Alcón", 1121.0, 709.0,
    "La carretera vieja cruzaba aquí el río, algo más de medio kilómetro por debajo de donde se juntan el Guadalentín y el río que llega del este por los Baños (el Guardal de la orden de pesca, que el plan hidrológico llama ya Guadiana Menor). En " + F56 + " el puente se ve entero, de unos 90 m, "
    f"sobre un cauce de gravas; {MAPA} lo dibuja unos 125 m más al suroeste. "
    f"No he encontrado quién cuente si se voló o se dejó. Lo que sé sale de las imágenes de satélite: con el agua por debajo de la cota {co(610.4, 1)} aparece una línea seca justo sobre el trazado del puente "
    f"mientras a 40 m a cada lado sigue habiendo agua, y el fondo de alrededor no se seca hasta la cota {co(608.5, 1)}. O sea, que queda algo en pie (tablero, pilas o el terraplén) que levanta unos 2 m del fondo, "
    f"con lo más alto hacia la cota {co(Z_PTE, 1)} y medio metro de margen. "
    f"OJO AL NAVEGAR: con el embalse {ras(Z_PTE)} queda a ras de agua o con menos de metro y medio encima, y no se ve. " + visto(Z_PTE + 1.5).replace("de ese nivel", f"del {pct(Z_PTE + 1.5)} %") + " "
    f"Con el embalse lleno tiene unos {ZF - Z_PTE:.0f} m de agua encima.",
    6, za=Z_PTE + OFF, zam=0.5, siempre=True)

# ------------------------------------------------------------------ los Baños de Zújar antiguos
Z_BAN = 617.8
pon("edif", "Baños de Zújar antiguos y su poza termal", 1320.0, 559.5,
    "El balneario viejo de Zújar estaba aquí, en la orilla del río, al pie del Jabalcón: en " + F56 + " se ve el conjunto, una docena de edificios a los dos lados de la carretera, "
    "con un jardín de calles en cruz hacia el río. Un plano de la Fundación Arquia lo da por anegado en 1985; el balneario de ahora está en la ladera, justo encima. "
    f"El manantial sigue brotando abajo: en las fotos aéreas de 2019 y 2022, con el embalse al {pct(616.75)} y al {pct(613.0)} %, en el sitio del balneario hay una poza de agua turquesa de unos 45 m, "
    "con un camino que baja hasta ella desde la orilla, y no se ve ningún muro en pie (esta cola es donde el río deja su lodo). "
    f"El borde de la poza está hacia la cota {co(Z_BAN, 1)} según el láser: con el embalse por encima del {pct(Z_BAN)} % queda tapada, y por debajo asoma. " + visto(Z_BAN) + " "
    f"Con el embalse lleno tiene unos {ZF - Z_BAN:.0f} m de agua encima. Megaconstrucciones habla de unas termas romanas que salen a la luz cuando baja el agua, a unos 18 m de profundidad: "
    "casa con esta cota, pero en las fotos yo solo distingo la poza.",
    7, za=Z_BAN + OFF, zam=0.6, siempre=True)

# ------------------------------------------------------------------ casas del cruce de las dos carreteras
z = zt_(1116, 733)
pon("edif", "Casas del cruce de carreteras (kilómetro 15)", 1116.0, 733.0,
    "Al sur del puente viejo la carretera de Pozo Alcón se unía a la de Baza a los Baños de Zújar, junto al mojón del kilómetro 15 que rotula " + MAPA + ". "
    "En " + F56 + " hay dos grupos de casas junto al cruce, a unos 80 m uno de otro. " + hondo(z) + " " + visto(z) + QUEDA + DE_FOTO, 22, za=z + OFF, zam=1.5)

# ------------------------------------------------------------------ cortijos situados en la foto de 1956
for n, x, y, extra, p in (
        ("Cortijo Marul", 295, 939, "En " + F56 + " se ve la casa, con su sombra, y una alberca o una mancha de árboles unos 60 m al sur.", 24),
        ("Cortijo Seco", 335, 835, "En " + F56 + " se ven la casa y, pegada, la era redonda.", 24),
        ("Cortijo de la Gala", 534.5, 848.5, "En " + F56 + " hay una casa clara en el recodo del río; la doy por el cortijo que rotula el mapa, que lo pone unos 60 m más al sur.", 24),
        ("Cortijo del Barco", 788, 808, "En " + F56 + " se ve bien: un edificio de unos 30 m con corral, y su era unos 70 m al este.", 23),
        ("Cortijo de la Cifra", 862.5, 710.5, "En " + F56 + " es un edificio con tejado oscuro al borde de la vega; el mapa lo pone unos 115 m más al sur. En " + F22 + ", quedaba en seco y no se ven muros, solo matas.", 24),
        ("Casa Cueva", 984, 666.5, "Junto a la carretera vieja de Pozo Alcón. En " + F56 + " se ven dos o tres construcciones con árboles. En " + F22 + ", quedaba en seco y no se ve nada en pie.", 26),
        ("Cortijo sin nombre junto a la carretera vieja", 1012, 671, "En " + F56 + " es un cortijo grande, de varios edificios, unos 150 m al sur de la carretera de Pozo Alcón; el mapa antiguo lo dibuja sin rótulo. "
         "En " + F22 + ", quedaba justo en la orilla y se ve una mancha clara de escombros.", 25)):
    z = zt_(x, y)
    pon("edif", n, float(x), float(y), extra + " " + hondo(z) + " " + visto(z) + QUEDA + DE_FOTO, p, za=z + OFF, zam=1.5)

# la Casa de la Barca cae en lo más hondo: su suelo es estimado
z = zt_(767, 760)
pon("edif", "Casa de la Barca", 767.0, 760.0,
    "El mapa antiguo rotula aquí la Casa de la Barca, en la orilla derecha, y el Cortijo del Barco enfrente: por aquí se pasaba el Guadiana Menor en barca. En " + F56 + " se ve el camino que baja recto al río, "
    f"entre dos filas de árboles, y una construcción pequeña junto al agua. Está en lo más hondo del embalse: hacia la cota {co(z)}, con unos {ZF - z:.0f} m de agua encima con el embalse lleno. "
    f"Ese fondo no lo ha visto seco ninguna imagen desde septiembre de 1995 (17 hm³, el 3 %), así que la cota es estimada." + QUEDA + DE_FOTO, 26, za=z + OFF, zam=3.0, siempre=True)

# ------------------------------------------------------------------ cortijos que solo he podido situar por el mapa
for n, x, y, extra, p in (
        ("Cortijo Las Tiesas", 248, 946, "", 27),
        ("Cortijo del Contador", 422, 865, "En " + F22 + ", el sitio era una punta de tierra en seco y no se ve nada en pie.", 27),
        ("La Canaleja: cortijo", 602, 945, "El mapa dibuja una casa junto al rótulo del paraje. En " + F22 + ", quedaba en seco y no se ve nada en pie.", 28),
        ("Cortijo Cuesta Huerga", 334, 962, "Queda alto: en " + F22 + ", estaba en seco, entre pinos.", 29),
        ("Cortijo con eras", 672, 912, "El mapa solo pone «Cortijo». En " + F56 + " se ven dos eras redondas sobre el cerro.", 29),
        ("Ermita de San Isidro y cortijo", 742, 867, "El mapa rotula juntos la ermita y un cortijo; en " + F56 + " se ven dos eras redondas, y no sé cuál de las construcciones era la ermita.", 28)):
    z = zt_(x, y)
    pon("edif", n, float(x), float(y), (extra + " " if extra else "") + hondo(z) + " " + visto(z) + QUEDA + DE_MAPA, p, za=z + OFF, zam=2.5)

# ------------------------------------------------------------------ líneas: el puente y las dos carreteras viejas (solo lo que queda bajo el lleno)
def bajo_agua(pts, paso=0.5):                               # trozos de la línea que quedan 1 m o más por debajo del lleno
    pts = np.array(pts, float); seg = np.hypot(*np.diff(pts, axis=0).T); s = np.concatenate([[0], np.cumsum(seg)])
    t = np.arange(0, s[-1], paso); X = np.interp(t, s, pts[:, 0]); Y = np.interp(t, s, pts[:, 1])
    m = VA[Y.round().astype(int), X.round().astype(int)] & (T[Y.round().astype(int), X.round().astype(int)] < ZF - 1.0)
    out, k = [], 0
    while k < len(t):
        if m[k]:
            j = k
            while j + 1 < len(t) and m[j + 1]: j += 1
            if t[j] - t[k] >= 8:                              # 80 m o más
                idx = np.unique(np.r_[np.arange(k, j + 1, 8), j]); out.append([[round(float(X[i]), 1), round(float(Y[i]), 1)] for i in idx])
            k = j + 1
        else:
            k += 1
    return out
BANOS = [[1107, 739], [1128.5, 722], [1136.1, 715.2], [1146.3, 705], [1153.1, 694.8], [1159.9, 686.3], [1171.8, 674.4], [1182, 665.9], [1192.2, 656.6], [1199, 652.3], [1214.3, 650.3],
         [1227.9, 648.1], [1234.7, 643.8], [1241.5, 635.3], [1250, 625.1], [1258.5, 614.1], [1267, 607.3], [1277.2, 597.9], [1285.7, 590.3], [1301, 586], [1307.8, 577.5], [1316.3, 564.8], [1319.7, 560.5]]
ALCON = [[1125, 711.5], [1128.5, 722]], [[1117, 706.5], [1108, 704.5], [1093, 687], [1084, 667], [1075, 652]]
E = {}
sal = d0 + "extras.json"
L = [dict(n="Puente viejo de la carretera de Pozo Alcón", pts=[[1117, 706.5], [1121, 709], [1125, 711.5]])]
for i, tr in enumerate(bajo_agua(BANOS)): L.append(dict(n="Carretera vieja de Baza a los Baños de Zújar", pts=tr))
for q in ALCON:
    for tr in bajo_agua(q): L.append(dict(n="Carretera vieja de Zújar a Pozo Alcón", pts=tr))
E["pois_extra"] = P; E["lineas_extra"] = L
json.dump(E, open(sal, "w"), ensure_ascii=False, indent=1)
print(sal, len(P), "marcas a mano;", len(L), "líneas")
for q in P: print(" ", q["t"], q["n"], "| za", q.get("za"), "|", len(q["d"]))
for q in L: print("  línea", q["n"], len(q["pts"]), "puntos, de", q["pts"][0], "a", q["pts"][-1])
print(P[0]["d"]); print(P[1]["d"]); print(P[3]["d"])
