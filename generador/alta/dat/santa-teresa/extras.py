"""Santa Teresa: lo puesto a mano. Escribe pois_extra, pois_cambia, lineas_extra, tramos_pesca y zonas_mascara en dat/santa-teresa/extras.json
(lo lee monta_c.py).
El mapa 1:50.000 de primera edición es ANTERIOR a la presa (dibuja el Tormes sin embalse, con sus aceñas y el puente de Salvatierra).
La foto del vuelo americano (1956-57) ya tiene la presa ENTERA y el embalse con agua, pero a DOS niveles, porque junta pasadas de días distintos:
  - de Salvatierra hacia la cola (celdas con y > 990, más o menos), hacia la cota 870 (el 38 %; medido con cota_foto.py);
  - de la presa a Anguas (y < 935), por debajo de la cota 862, o sea, más bajo que en ninguna imagen de satélite. No se puede medir (lo que asoma es
    justo lo que el mapa da por estimado); calculo que entre la 852 y la 858: por la pendiente del brazo del río de Revilla (862,0 en x = 920 y el
    agua acaba hacia x = 852) sale la 856, y por lo estrecha que se ve el agua, algo menos.
La foto de 2005 es la más baja de las de color (cota 865,8, el 25 %).
Cómo se ha hecho:
  - Mapa antiguo entero, con la orilla del lleno encima (p/mtn_vaso.py) y los rótulos ampliados (p/mtn_rotulos.py). p/mtn_rojo.py no sirve aquí:
    casi todos sus «edificios» son trozos de las carreteras, que esta hoja pinta en rojo.
  - Foto de 1956-57 repasada ENTERA por teselas (p/foto_banda.py, franja del vaso por debajo de la cota 870) y, sitio por sitio, junto a la de 2005
    (p/anios.py) y al mapa antiguo (p/ver_extras.py con las capas mtn,AMS_1956-1957). Lo que se ve en las fotos lleva la posición de las fotos.
  - El mapa antiguo se va de 10 a 60 m de su sitio y NO siempre hacia el mismo lado (medido con p/ver_extras.py en seis sitios que se ven en las
    fotos: en la Casa del Rojo queda unos 20 m al este y 25 al sur; en el molino de la Aceña Nueva, 35 al este y 20 al norte; en el Cañal, unos 50
    al este y 25 al norte; en la Casa de la Romana casa a menos de 15 m; en Anguas, 5 al este y 35 al sur; en Medrano, unos 30 al oeste). Por eso
    lo que solo sale en el mapa va donde lo dibuja el mapa, con un margen de unos 60 m; solo a lo que está pegado a un sitio comprobado (azud de la
    Aceña Nueva, Aceña del Rojo) se le quita lo que el mapa se desvía ahí.
  - Ruinas que en 1956-57 estaban en seco dentro de lo que el mapa da por estimado (Casa de la Romana, casa de la huerta de Anguas): el fondo
    estimado de ahí es demasiado hondo. Llevan `za` con la cota que se deduce de la foto (entre el agua de entonces y la orilla más baja del
    satélite, la 861,9) y un margen ancho, para que la app no dé por buena la hondura estimada.
  - Altura del tablero del puente viejo de la SA-104: p/puente_s2.py (infrarrojo de Sentinel-2 sobre la línea del puente frente a dos paralelas):
    se ve con el embalse en la cota 871,2 o menos (5 imágenes) y no con la 872,8 o más (56 imágenes).
  - Escenarios de pesca y tramo de la cola: capa pesca_cyl_tramos_v de la IDE de Castilla y León (WFS), leída el 02-01-2027; las líneas de los dos
    escenarios están en eds.json (miden 1.778 y 3.621 m; la Junta da 1.777 y 3.621).
Las posiciones van en celdas del marco (10 m); aquí la cota oficial es la misma altura del IGN (desfase 0).
Uso: python3 dat/santa-teresa/extras.py"""
import json, os, pickle, numpy as np

d0 = os.path.dirname(os.path.abspath(__file__)) + "/"
cfg = json.load(open(d0 + "marco.json")); e0, n1, W, H, cell = cfg["marco"]
A = json.load(open(d0 + "m/a.json")); T = np.load(d0 + "m/T.npy"); FU = np.load(d0 + "m/fuente.npy"); VASO = np.load(d0 + "m/vaso.npy")
CAP, ZF = 496.0, float(A["zFull"]); ZMIN = float(A["z_min"])
co_ = np.array(cfg["curva_oficial"]["puntos"], float); ZO, VO = co_[:, 0], co_[:, 1]          # tabla oficial (cota, hm3)
SER = pickle.load(open(d0 + "../../bd/serie.pkl", "rb"))[("Duero", "Santa Teresa")]
SF = [s[0] for s in SER]; SV = np.array([float(s[2]) for s in SER])
MES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
def pct(z): return int(round(float(np.interp(z, ZO, VO)) / CAP * 100))
def co(z, dec=0): return f"{z:.{dec}f}".replace(".", ",")
def zt_(x, y, r=2):
    xi, yi = int(round(x)), int(round(y)); return float(np.median(T[yi - r:yi + r + 1, xi - r:xi + r + 1]))
def zmin_(x, y, r=6):
    xi, yi = int(round(x)), int(round(y)); return float(T[yi - r:yi + r + 1, xi - r:xi + r + 1].min())
def visto(z):                                              # cuándo estuvo el agua por debajo de esa cota por última vez, según el boletín
    v = float(np.interp(z, ZO, VO)); i = np.flatnonzero(SV <= v)
    if not len(i):
        return "El boletín no recoge ninguna semana con el agua tan baja desde 1988."
    f = SF[int(i[-1])]; n97 = sum(1 for a, b in zip(SF, SV) if a >= "1997" and b <= v); t97 = sum(1 for a in SF if a >= "1997")
    return (f"Según el boletín, la última semana con el agua por debajo de esa cota fue la del {int(f[8:10])} de {MES[int(f[5:7]) - 1]} de {f[:4]}"
            + (f"; desde 1997 ha estado por debajo {n97} semanas de {t97}." if n97 else "; desde 1997 no ha vuelto a pasar."))
def bajo(z):                                               # en qué años ha bajado el embalse de una cota (fondo estimado), según el boletín
    v = float(np.interp(z, ZO, VO)); an = sorted({f[:4] for f, b in zip(SF, SV) if b <= v})
    if not an:
        return ("Según el boletín (que empieza en 1988) el embalse no ha bajado nunca de esa cota: en el mínimo, en noviembre de 1995 (33 hm³, el 7 %), "
                "el agua quedó hacia la cota 854 según la tabla oficial.")
    t = an[0] if len(an) == 1 else ", ".join(an[:-1]) + " y " + an[-1]
    return (f"Según el boletín (que empieza en 1988) el embalse solo ha bajado de esa cota en {t}"
            + ("; el mínimo fue en noviembre de 1995 (33 hm³, el 7 %, hacia la cota 854 según la tabla oficial)." if "1995" in an else "."))
def fondo_(x, y):
    fu = int(FU[int(round(y)), int(round(x))])
    return ("Es una hondura estimada, con un margen de varios metros, porque este fondo no se ha podido medir (va rayado en el mapa)." if fu == 2
            else "Fondo medido con las orillas de las imágenes de satélite (margen de 1 a 2 m)." if fu == 1
            else "Fondo medido con láser (unos 30 cm de margen).")
def hondo(z, x, y):
    s = f"Con el embalse lleno quedan encima unos {ZF - z:.0f} m de agua. "
    s += f"Sale en seco cuando el embalse baja de la cota {co(z)}, hacia el {pct(z)} %. " + visto(z) + " "
    return s + fondo_(x, y)

MAPA = "el mapa 1:50.000 de antes del embalse"
Mapa = MAPA[0].upper() + MAPA[1:]
F56 = "la foto del vuelo americano (1956‑57)"
F05 = "la foto aérea de 2005"
Z56A, Z56B = 852.0, 858.0                                  # entre qué cotas calculo que estaba el agua de la foto de 1956-57 de la presa a Anguas
def anios_bajo(z):                                         # años en que el embalse ha bajado de una cota, según el boletín
    v = float(np.interp(z, ZO, VO)); return sorted({f[:4] for f, b in zip(SF, SV) if b <= v})
def lista(an): return an[0] if len(an) == 1 else ", ".join(an[:-1]) + " y " + an[-1]
BAJO56 = (f"En esa foto el embalse estaba aquí más bajo de lo que lo ha visto ningún satélite: por debajo de la cota 862 "
          f"(calculo que entre la {Z56A:.0f} y la {Z56B:.0f}).")
VECES = (f"Según el boletín (que empieza en 1988), el embalse solo ha bajado de la cota 862 en {lista(anios_bajo(862.0))}, y de la {Z56B:.0f}, solo en "
         f"{lista(anios_bajo(Z56B))}: son las únicas veces en que ha podido asomar.")
def solo(desvio, m, norte):
    return ((" No lo he podido ver en ninguna foto: en la de 1956‑57 el embalse ya lo tapaba, y eso que aquí estaba por debajo de la cota 862, así que "
             f"lo que quede no levanta de esa cota y con el embalse lleno tiene encima {ZF - 862:.0f} m de agua o más; en la de 2005 (cota 865,8) tampoco asoma. " if norte else
             " No lo he podido ver en ninguna foto: en la de 1956‑57 el embalse ya lo tapaba y en la de 2005, la más baja (cota 865,8), tampoco asoma. ")
            + f"El sitio es el del mapa antiguo{desvio}; puede irse unos {m} m, y no sé qué queda en pie.")
DESV = ", que en los sitios que he podido comprobar con las fotos se va de 10 a 60 m, y no siempre hacia el mismo lado"
P = []; L = []
def pon(t, n, x, y, d, p=30, **k): P.append(dict(t=t, n=n, x=x, y=y, d=d, p=p, **k))

# ---------------------------------------------------------------- puente viejo de la SA-104 (comprobado en fotos y con Sentinel-2)
ZA_PTE = 872.0
pon("puente", "Puente viejo de la carretera SA‑104 (sigue en pie)", 187.0, 1362.0,
    "Puente de la carretera vieja de Guijuelo a Cespedosa, unos 300 m al oeste‑suroeste del puente de ahora. " + Mapa + " ya lo dibuja, junto al kilómetro 4 y al paraje del "
    f"Vado de las Palomas, y sigue en pie: en {F05}, con el embalse en la cota 865,8 (el 25 %), está entero y en seco, con unos 125 m de largo y el Tormes pasando por debajo. "
    "Su tablero anda por la cota 872. Lo he medido con 61 imágenes del satélite Sentinel‑2: el puente se ve como una raya clara con el embalse en la cota 871,2 o más bajo "
    "(cinco imágenes, de 2019 y 2022) y ya no se ve con la 872,8 o más alto. O sea, asoma cuando el embalse baja del 43 % más o menos, y con el embalse lleno le quedan encima "
    f"casi {ZF - ZA_PTE:.0f} m de agua. Cuidado al cruzar por encima con el agua entre las cotas 872 y 874: queda a ras. " + visto(ZA_PTE), 10, za=ZA_PTE, zam=0.8, siempre=True)
L.append(dict(n="Puente viejo de la SA‑104", pts=[[181, 1360], [185, 1361.3], [189, 1362.7], [193, 1364]]))

# ---------------------------------------------------------------- ruinas que se ven en las fotos
z = float(np.median(T[731:738, 756:761]))
pon("edif", "Ruinas del molino de la Aceña Nueva", 758.0, 734.0,
    f"Recinto de paredes de un molino grande, de unos 40 por 50 m, en la orilla derecha del Tormes antiguo. {Mapa} lo rotula «Molino», junto a la «Aceña Nueva» y una «Noria». "
    f"En {F56} está entero, a la orilla del agua, y en {F05}, con el embalse en la cota 865,8 (el 25 %), las paredes asomaban justo en el borde del agua. "
    + hondo(z, 758, 734) + " En la punta de la península, unos 170 m al norte del molino, esa misma foto enseña cercas de piedra y un muro largo que entraba en el agua; "
    "no sé qué queda de ellos. Posición tomada de las fotos.", 15)
xa, ya = 735.0, 748.0                                      # centro del azud en el mapa (738,5; 746) menos lo que el mapa se desvía en el molino (3,5; -2)
pon("edif", "Azud de la Aceña Nueva (según el mapa antiguo)", xa, ya,
    f"{Mapa} dibuja aquí la presa (el azud) de la «Aceña Nueva», que cruzaba el Tormes en diagonal, unos 200 m, y acababa en una construcción de la orilla derecha, "
    "al pie del molino grande (sus ruinas tienen marca propia, unos 250 m al este‑nordeste). "
    f"El fondo de aquí es estimado, hacia la cota {co(zmin_(xa, ya))}: unos {ZF - zmin_(xa, ya):.0f} m de agua con el embalse lleno."
    + solo(", quitándole lo que ese mapa se desvía en el molino de al lado (35 m al este y 20 al norte)", 50, True), 50, al_cauce=True)

z = float(np.median(T[388:393, 646:652]))
pon("edif", "Ruinas de la Casa del Rojo", 648.5, 390.0,
    f"Casa de campo con corral cercado, de unos 40 por 40 m, en la ladera de la orilla derecha. {Mapa} la rotula «Casa del Rojo», encima de la «Aceña del Rojo» y del paraje de "
    f"Pesquerillas. En {F56} está en pie, fuera del agua, y en {F05} se ven las paredes caídas. " + hondo(z, 648, 390) + " Posición tomada de las fotos.", 15)
xa, ya = 638.0, 377.5                                      # el mapa la pone en (640; 380); en la Casa del Rojo, a 160 m, el mapa se va 20 m al este y 25 al sur
pon("edif", "Aceña del Rojo (según el mapa antiguo)", xa, ya,
    f"{Mapa} rotula aquí la «Aceña del Rojo», en la orilla derecha del Tormes, al pie de la Casa del Rojo (que tiene marca propia, unos 170 m al sureste) "
    f"y del paraje de Pesquerillas. Es zona muy honda: el fondo de aquí es estimado, hacia la cota {co(zmin_(xa, ya))}, unos {ZF - zmin_(xa, ya):.0f} m de agua con el embalse lleno."
    + solo(", quitándole lo que ese mapa se desvía en la Casa del Rojo (unos 20 m al este y 25 al sur)", 50, True), 50, al_cauce=True)

z = float(np.median(T[1093:1100, 540:548]))
pon("edif", "Casas de Medrano (cimientos)", 543.5, 1096.0,
    f"Fila de casas, de unos 70 m, junto a la carretera vieja de Salvatierra a Cespedosa (kilómetro 1). {Mapa} las rotula «Casas de Medrano». En {F56} están en pie, "
    f"a la orilla del agua, y en {F05}, con el embalse en la cota 865,8, se ven en seco los cimientos y las cercas de las huertas. Unos 150 m al noroeste se ve también el "
    "terraplén de la carretera vieja, que sigue hacia el puente de Salvatierra (va dibujado en el mapa). " + hondo(z, 543, 1096) + " Posición tomada de las fotos.", 15)
L.append(dict(n="Carretera vieja de Salvatierra a Cespedosa (terraplén)", pts=[[529.5, 1076], [531.5, 1080], [533.2, 1083.5], [535, 1088], [536.5, 1093], [537.5, 1098], [537, 1103], [536, 1110]]))

z = float(np.median(T[1398:1403, 176:181]))
pon("edif", "Aceña de Malorado (ruina)", 178.0, 1400.0,
    f"Ruina pequeña en la orilla izquierda del Tormes antiguo. {Mapa} dibuja aquí una presa (azud) que cruzaba el río y el rótulo «Aceña de Malorado» (así lo leo; la letra no está "
    f"clara). En {F56} hay dos o tres construcciones sin tejado a la orilla del agua, y en {F05}, con el embalse en la cota 865,8, queda una ruina en seco junto al cauce. "
    "La casa con tejado que se ve unos 100 m al sur está por encima del embalse lleno. " + hondo(z, 178, 1400) + " Posición tomada de las fotos.", 15)

z = float(np.median(T[1583:1598, 230:239]))
pon("edif", "Aceña de los Merineros (azud y ruina)", 233.0, 1586.0,
    f"{Mapa} rotula aquí la «Aceña de los Merineros», al pie de Guijo de Ávila, con su presa (azud) y un paso de barca. En {F56} se ve el azud cruzando el río en diagonal, "
    f"unos 160 m, con el edificio de la aceña en la orilla norte; en {F05}, con el embalse en la cota 865,8, quedan en seco el arranque del azud y la ruina, medio tapados por la arena. "
    + hondo(z, 233, 1586) + " Posición tomada de las fotos.", 15)
L.append(dict(n="Azud de la Aceña de los Merineros", pts=[[230, 1583], [232.7, 1587.5], [235.3, 1592], [238, 1597]]))

# ---------------------------------------------------------------- ruinas que la foto de 1956-57 enseña en seco de la presa a Anguas
ZA_CAN = 866.2
sel = T[607:614, 747:755][FU[607:614, 747:755] == 1]; z = float(np.median(sel))
pon("edif", "Casas del Cañal (ruinas)", 750.5, 610.5,
    f"Cuatro casitas en una punta de la orilla derecha del Tormes antiguo. {Mapa} las dibuja con el rótulo «Cañal» y el «Camino del Cañal» que bajaba hasta ellas "
    "(un cañal es un cerco de cañas o de piedra para pescar en el río). "
    f"En {F56} están en pie y en seco, con el agua del embalse al pie de la punta, y en {F05}, con el embalse en la cota 865,8 (el 25 %), asomaban del agua las paredes de una: "
    "un cuadro de unos 15 por 15 m, a 40 m de la orilla. Por eso pongo lo alto de esa ruina hacia la cota 866. " + visto(ZA_CAN)
    + f" El suelo está hacia la cota {co(z)} (medido con las orillas de las imágenes de satélite, con 1 o 2 m de margen), unos {ZF - z:.0f} m por debajo del embalse lleno. "
    "Unos 100 m al noroeste, en lo alto de la punta, queda otro recinto arruinado (suelo hacia la cota 868) que en 2005 era un montón de piedras en seco. "
    "Posición tomada de las fotos.", 15, za=ZA_CAN, zam=1.0)

z = float(np.median(T[891:897, 751:758]))
pon("edif", "Alquería de Anguas (ruinas)", 754.0, 893.5,
    f"Caserío cerrado, de unos 60 por 50 m, con sus corrales, en la orilla derecha del Tormes antiguo. {Mapa} lo rotula «Alquería de Anguas», junto al kilómetro 10 "
    "de la carretera vieja que venía de Guijuelo por el puente de Salvatierra. "
    f"En {F56} está en pie y en seco, a unos 70 m del agua. La carretera pasaba unos 200 m al sur, y de ella subía un camino que cruzaba el arroyo y pasaba pegado al lado este "
    f"del caserío (los dos van dibujados en el mapa, tomados de esa foto). En {F05}, con el embalse en la cota 865,8 (el 25 %), "
    "ya no asomaba nada: quedaba bajo 1 o 2 m de agua, así que lo que siga en pie levanta poco. "
    + hondo(z, 754, 893.5) + " Unos 120 m al sur‑suroeste, en la orilla del agua de entonces, la foto de 1956‑57 enseña otro corral pequeño. Posición tomada de las fotos.", 15)
L.append(dict(n="Carretera vieja que venía de Guijuelo por el puente de Salvatierra (tramo de Anguas)",
              pts=[[750, 920], [753, 918.8], [758, 917], [763, 915.5], [768, 914.5], [775, 916], [783, 918], [790, 919.5], [800, 921.5], [805, 922.3]]))
L.append(dict(n="Camino viejo de la Alquería de Anguas",
              pts=[[768, 914.5], [768.5, 910], [770, 905.5], [766, 901.5], [762, 897], [763, 890], [764, 883], [765, 875]]))

ZA56 = (Z56A + 862.0) / 2; ZAM56 = (862.0 - Z56A) / 2
def en_seco_56(x, y): return (f"{BAJO56} Como estaba en seco, su suelo queda por encima de aquel agua y por debajo de la cota 862, que es la orilla más baja que han medido los "
                              f"satélites: la pongo hacia la {ZA56:.0f}, con un margen de {co(ZAM56)} m. Con el embalse lleno "
                              f"le quedan encima de {ZF - 862:.0f} a {ZF - Z56A:.0f} m de agua. OJO: el mapa pinta aquí un fondo estimado más hondo (cota {co(zt_(x, y))}), "
                              f"que no vale para este sitio. {VECES} En la foto de 2005 (cota 865,8) no asoma, y no sé qué queda en pie. Posición tomada de la foto de 1956‑57.")
pon("edif", "Casa de la Romana (ruinas)", 523.5, 143.0,
    "Recinto de paredes de unos 40 por 50 m, con varias estancias, en la orilla derecha del Tormes antiguo, a unos 450 m de la presa. "
    f"{Mapa} dibuja aquí dos construcciones y las rotula «C.ª de la Romana» (casa de la Romana). En {F56} se ve ya sin tejado, en la misma orilla del agua, "
    "con un islote pelado de unos 60 por 130 m delante. " + en_seco_56(523.5, 143), 15, za=ZA56, zam=ZAM56)
pon("edif", "Casa de huerta cercada, al norte de Anguas (ruinas)", 752.0, 838.3,
    "Casa pequeña de dos cuerpos, de unos 20 por 12 m, dentro de una huerta cercada con muros de piedra, en la orilla derecha del Tormes antiguo, unos 550 m al norte de la "
    f"Alquería de Anguas. {Mapa} no la dibuja. En {F56} está en pie y en seco, a unos 80 m del agua, y uno de los muros de la cerca entraba en el embalse. "
    + en_seco_56(752, 838.3), 15, za=ZA56, zam=ZAM56)

# ---------------------------------------------------------------- lo que solo sale en el mapa antiguo
xb, yb = 497.0, 993.0
zb = zmin_(xb, yb)
pon("puente", "Puente viejo de Salvatierra de Tormes (según el mapa antiguo)", xb, yb,
    f"{Mapa} dibuja aquí, al pie del pueblo, el puente por el que la carretera que venía de Guijuelo (kilómetro 7) cruzaba el Tormes al salir de Salvatierra, "
    "camino de Anguas y de Cespedosa. "
    f"No lo he podido ver en ninguna foto: en {F56} el embalse ya lo tapaba (aquí andaba hacia la cota 870) y en {F05}, la más baja (cota 865,8), tampoco asoma, así que, si sigue en pie, "
    f"su tablero queda por debajo de esa cota. El fondo del río aquí es estimado, hacia la cota {co(zb)}: unos {ZF - zb:.0f} m de agua con el embalse lleno. "
    + bajo(zb) + " Entonces el puente, si está, "
    f"tuvo que quedar en seco. No he encontrado fotos ni noticias de aquello. El sitio es el del mapa antiguo{DESV}; puede irse unos 50 m.", 50, al_cauce=True)

for n, x, y, d, desvio, m in (
    ("Presa antigua del Tormes junto a Las Romanas (según el mapa)", 523.5, 188.0,
     f"{Mapa} dibuja aquí una «Presa» (un azud) que cruzaba el Tormes, unos 900 m aguas arriba de donde luego se levantó la presa del embalse, junto al paraje de Las Romanas. ",
     ", que en la Casa de la Romana, 450 m al norte, casa con la foto a menos de 15 m", 60),
    ("Aceña Zambaite (según el mapa antiguo)", 616.0, 431.0,
     f"{Mapa} rotula aquí la «Aceña Zambaite», con dos o tres construcciones pequeñas en la orilla izquierda del Tormes, donde le entraba un arroyo. ", DESV, 60),
    ("Presa antigua del Tormes junto al kilómetro 9 (según el mapa)", 677.0, 963.0,
     f"{Mapa} dibuja aquí otra presa (azud) que cruzaba el Tormes, sin nombre, con una construcción en su extremo de la orilla derecha, pegada al kilómetro 9 de la "
     "carretera vieja que venía de Guijuelo por el puente de Salvatierra. ", DESV, 60),
    ("Molino Viejo (según el mapa antiguo)", 410.0, 1174.5,
     f"{Mapa} rotula aquí el «Molino Viejo», con dos construcciones en la orilla izquierda del Tormes, al final del «Camino de la Aceña», unos 2 km aguas arriba de Salvatierra. ", DESV, 60),
    ("Aceña de la Bardilla (según el mapa antiguo)", 282.0, 1272.0,
     f"{Mapa} rotula aquí la «Aceña de la Bardilla», con su presa (azud) cruzando el Tormes en diagonal, una construcción en la orilla izquierda y la «Casa de la Bardilla» unos 200 m al sur. ", DESV, 60),
):
    cauce = "Presa" in n or "Aceña" in n                   # lo que estaba en el río (azudes y aceñas) mira el cauce; el molino de la orilla, su propio suelo
    zz = zmin_(x, y) if cauce else zt_(x, y)
    if zz < ZMIN:
        s = f"El fondo de aquí es estimado, hacia la cota {co(zz)}: unos {ZF - zz:.0f} m de agua con el embalse lleno. " + bajo(zz)
    else:
        s = hondo(zz, x, y)
    pon("edif", n, x, y, d + s + solo(desvio, m, y < 935), m, **(dict(al_cauce=True) if cauce else {}))

# ---------------------------------------------------------------- el puente de ahora (marca automática de OpenStreetMap)
CAMBIA = [dict(t="puente", x=214.5, y=1350.7, n="Puente de la SA‑104 (en servicio)",
               d="Puente de ahora de la carretera SA‑104, de Guijuelo a Cespedosa de Tormes, de unos 290 m. Está en servicio, siempre por encima del agua. El puente viejo queda "
                 "unos 300 m al oeste‑suroeste y se tapa cuando el embalse pasa del 43 % (tiene marca propia). A los dos lados de este puente, por la orilla de Cespedosa, va el "
                 "escenario deportivo‑social «Embalse de Santa Teresa II», donde se pesca sin muerte (en morado en el mapa).")]

# ---------------------------------------------------------------- pesca: los dos escenarios y el tramo de la cola
EDS = json.load(open(d0 + "eds.json"))
FUENTE = "capa pesca_cyl_tramos_v de la IDE de Castilla y León (WFS), leída el 02-01-2027"
TP = [dict(n="Escenario deportivo‑social «Embalse de Santa Teresa I»", codigo="SA-EDS-4", fuente=FUENTE, ancho=100,
           linea=[[float(v) for v in q.split(",")] for q in EDS["SA-EDS-4"].split(";")]),
      dict(n="Escenario deportivo‑social «Embalse de Santa Teresa II»", codigo="SA-EDS-5", fuente=FUENTE, ancho=100,
           linea=[[float(v) for v in q.split(",")] for q in EDS["SA-EDS-5"].split(";")])]
# tramo SA-ARE-2 «San Fernando»: del pie de la presa de San Fernando a la toma de agua de Cespedosa (UTM 281177, 4488152). Lo que el embalse lleno
# sube por encima de la toma es de ese tramo, no del embalse.
xt, yt = (281177 - e0) / cell, (n1 - 4488152) / cell
lleno = VASO & (T <= ZF); are = lleno.copy(); are[:, :int(round(xt))] = False; are[:int(yt) - 40] = False
np.save(d0 + "are_sf.npy", are)
ZM = [dict(n="Tramo «San Fernando» (SA‑ARE‑2): sin pesca desde barco ni pato", npy="are_sf.npy", tipo=2)]

E = dict(pois_extra=P, pois_cambia=CAMBIA, lineas_extra=L, tramos_pesca=TP, zonas_mascara=ZM)
sal = d0 + "extras.json"; json.dump(E, open(sal, "w"), ensure_ascii=False, indent=1)
print(sal, len(P), "marcas a mano;", len(L), "líneas;", len(TP), "tramos de pesca; cola SA-ARE-2:", round(float(are.sum()) / 100, 1), "ha desde la celda", round(xt, 1), round(yt, 1))
for q in P: print("  ", q["t"], "|", q["n"], "|", q["x"], q["y"], "|", q["d"][:1200])
