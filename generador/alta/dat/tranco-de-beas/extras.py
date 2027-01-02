"""Tranco de Beas: lo puesto a mano. Escribe pois_extra en dat/tranco-de-beas/extras.json (lo lee monta_c.py).
La presa se cerró en 1944. El mapa 1:50.000 de primera edición es ANTERIOR (dibuja el Guadalquivir sin embalse); la foto aérea de 1956 ya tiene agua
(cota 618,5, el 37 %) y la de 2007 es la más baja de las fotos (cota 610, el 24 %).
Cómo se ha hecho:
  - El mapa antiguo enseña que el Guadalquivir pasaba por el SUR y el ESTE de Cabeza de la Viña (cotas 975 y 983). El brazo del oeste, el de Bujaraiza,
    era un valle lateral por el que subía el «Camino Real del Collado de Almendros»; el collado está junto al castillo. Con el embalse alto el agua
    salta el collado y Cabeza de la Viña queda de isla. El nivel al que se cierra sale del relieve láser (lib: componentes de tierra al bajar el agua).
  - Bujaraiza: el mapa antiguo la dibuja en la ladera del oeste (cota 644 al lado) y la foto de 1956 enseña tres grupos de casas todavía en pie.
    Medidos sobre el láser, están a ras del nivel de lleno o por encima (640,5 a 652): el agua no tapó las casas. p/mtn_rojo.py tampoco encuentra
    ningún edificio del pueblo dentro del embalse lleno.
  - p/mtn_rojo.py saca 14 edificios del mapa antiguo dentro del embalse lleno. Van como marca los seis que quedan a más de 20 m de hondo, con el nombre
    que les pone el mapa (p/mtn_rotulos.py). Los otros ocho quedan a menos de 12 m, salen en seco a menudo y en las fotos de 1956 y 2007 no se ve nada
    en pie en su sitio: no se marcan. Ninguno de los seis se ha podido comprobar en una foto (en 1956 ya estaban bajo el agua o en la misma orilla).
Las posiciones van en celdas del marco (10 m); las cotas de los textos son oficiales (altura del IGN más 0,5 m).
Uso: python3 dat/tranco-de-beas/extras.py"""
import json, os, pickle, numpy as np

d0 = os.path.dirname(os.path.abspath(__file__)) + "/"
S = np.load(d0 + "fondo_sat.npz"); vt, zt = S["vt"].astype(float), S["zt"].astype(float)
A = json.load(open(d0 + "m/a.json")); T = np.load(d0 + "m/T.npy"); FU = np.load(d0 + "m/fuente.npy")
CAP, ZF, OFF = 506.0, float(A["zFull"]), 0.5
ZMIN = float(A["z_min"])                                   # agua del nivel más bajo medido por satélite (34 hm3, septiembre de 1989), en alturas del IGN
Vc = np.linspace(float(vt[0]), CAP, 601); zc = np.maximum.accumulate(np.interp(Vc, vt, zt)); zc[-1] = ZF
SER = pickle.load(open(d0 + "../../bd/serie.pkl", "rb"))[("Guadalquivir", "Tranco de Beas")]
SF = [s[0] for s in SER]; SV = np.array([float(s[2]) for s in SER])
MES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
def pct(z_ign):                                            # % de embalse con el agua a esa altura del IGN
    return int(round(float(np.interp(z_ign, zc, Vc, left=0.0)) / CAP * 100))
def co(z_ign, dec=0):                                      # cota oficial
    return f"{z_ign + OFF:.{dec}f}".replace(".", ",")
def zt_(x, y, r=2):                                        # cota del relieve alrededor de una celda
    xi, yi = int(round(x)), int(round(y)); return float(np.median(T[yi - r:yi + r + 1, xi - r:xi + r + 1]))
def visto(z_ign):                                          # cuándo estuvo el agua por debajo de esa altura por última vez, según el boletín
    v = float(np.interp(z_ign, zc, Vc, left=0.0)); i = np.flatnonzero(SV <= v)
    if not len(i):
        return "El boletín no recoge ninguna semana con el agua tan baja desde 1988."
    f = SF[int(i[-1])]; n97 = sum(1 for a, b in zip(SF, SV) if a >= "1997" and b <= v); t97 = sum(1 for a in SF if a >= "1997")
    return (f"Según el boletín, la última semana con el agua por debajo de ese nivel fue la del {int(f[8:10])} de {MES[int(f[5:7]) - 1]} de {f[:4]}"
            + (f"; desde 1997 ha estado por debajo {n97} semanas de {t97}." if n97 else "; desde 1997 no ha vuelto a pasar."))

MAPA = "el mapa 1:50.000 de antes de la presa"
F56 = "la foto aérea de 1956"
P = []
def pon(t, n, x, y, d, p=30, **k): P.append(dict(t=t, n=n, x=x, y=y, d=d, p=p, **k))

# ---------------------------------------------------------------- Bujaraiza, el collado y el castillo
zs = T[1285:1290, 526:531]; zn = zt_(530, 1257); zm = zt_(523, 1278)
vega = float(np.nanmin(np.where(np.load(d0 + "m/vaso.npy")[1250:1300, 530:640], T[1250:1300, 530:640], np.nan)))
pon("edif", "Bujaraiza: la aldea, a ras del embalse lleno", 530.5, 1287.0,
    f"Aquí estaba la parte baja de Bujaraiza, la aldea que se desalojó al hacer el embalse. {MAPA[0].upper() + MAPA[1:]} la dibuja en esta ladera, con la cota 644 al lado, "
    f"y en {F56}, con el embalse ya hecho, siguen en pie tres grupos de casas. Los he medido sobre el relieve láser: el de abajo, que es este punto, está a ras del nivel de lleno "
    f"(cotas {co(float(zs.min()), 1)} a {co(float(zs.max()), 1)}; el lleno es la 641,5) y los otros dos, unos 100 y 300 m al norte, quedan {zm - ZF:.0f} y {zn - ZF:.0f} m por encima. "
    f"O sea, el agua no tapó las casas: con el embalse lleno les llegaba a la puerta. Lo que sí quedó debajo es el valle que tenían delante, hoy con hasta {ZF - vega:.0f} m de agua. "
    "Según El Debate (27‑12‑2026), la aldea tenía unos 300 vecinos en 1940, algunos resistieron hasta 1950 y se les realojó en El Calonge (Palma del Río). "
    "En la foto de 2007 ya no queda ninguna casa en pie; solo se ve la ermita de San Miguel, unos 290 m al norte de este punto, fuera del agua. "
    f"Posición tomada de {F56}.", 40, siempre=True)

zcol = 633.14; zcas = 632.31                               # niveles (IGN) a los que se cierran los dos pasos, del relieve láser
pon("alto", "Collado de Almendros: con poca agua, la isla deja de serlo", 496.0, 1434.0,
    f"Cabeza de la Viña, el monte de unas 560 hectáreas que hay al este, solo es isla con el embalse alto. {MAPA[0].upper() + MAPA[1:]} enseña por qué: el Guadalquivir "
    "pasaba por el sur y el este del monte, y por este lado no había río sino un collado, el de Almendros, por el que cruzaba el Camino Real hacia Bujaraiza. "
    f"El agua salta el collado cuando el embalse pasa de la cota {co(zcol, 1)}, hacia el {pct(zcol)} %. Por debajo, este paso queda en seco, Cabeza de la Viña se une a esta orilla "
    f"y ya no se le puede dar la vuelta en barca: el brazo de Bujaraiza, al norte, se queda como un fondo de saco de unos 3 km. Con el embalse lleno hay aquí {ZF - zcol:.0f} m de agua. "
    "Fondo medido con láser (unos 30 cm de margen). " + visto(zcol), 30, siempre=True)
pon("alto", "Paso del castillo de Bujaraiza", 527.0, 1440.0,
    f"El cerro del castillo es un islote de menos de una hectárea con el embalse lleno. Lo separa de la orilla este paso, que se seca cuando el agua baja de la cota {co(zcas, 1)}, "
    f"hacia el {pct(zcas)} %: entonces se llega andando. Con el embalse lleno hay aquí {ZF - zcas:.0f} m de agua. {MAPA[0].upper() + MAPA[1:]} lo rotula «Castillo arruinado de Bujaraiza» "
    "y le pone la cota 647; las ruinas están arriba del cerro, siempre fuera del agua. Fondo medido con láser (unos 30 cm de margen).", 30, siempre=True)

# ---------------------------------------------------------------- cortijos y ventas del mapa antiguo, a más de 20 m de hondo
SIN = (" No lo he podido comprobar en ninguna foto: en la de 1956 ya estaba bajo el agua. El sitio es el del mapa antiguo, que aquí puede irse unas decenas de metros, "
       "y no sé qué queda en pie.")
def hondo(z, x, y):
    s = f"Con el embalse lleno quedan encima unos {ZF - z:.0f} m de agua. "
    if z < ZMIN:
        s += (f"No ha vuelto a quedar en seco desde que hay imágenes de satélite (1984): en el mínimo de septiembre de 1989, con el embalse al 7 % y el agua en la cota {co(ZMIN)}, "
              f"seguía con unos {ZMIN - z:.0f} m encima. ")
    else:
        s += f"Sale en seco cuando el embalse baja de la cota {co(z)}, hacia el {pct(z)} %. " + visto(z) + " "
    fu = int(FU[int(round(y)), int(round(x))])
    s += ("Es una hondura estimada, con un margen de varios metros, porque este fondo no se ha podido medir (va rayado en el mapa)." if fu == 2
          else "Fondo medido con las orillas de las imágenes de satélite (margen de 1 a 3 m)." if fu == 1
          else "Fondo medido con láser (unos 30 cm de margen).")
    return s
for n, x, y, d in (
    ("Cortijo de Gilillo (hundido)", 583.0, 647.0,
     f"{MAPA[0].upper() + MAPA[1:]} dibuja aquí un cortijo junto al camino de Bujaraiza, a menos de 500 m de donde luego se hizo la presa, y lo rotula «Cortijo de Gilillo» "
     "(la letra del mapa no se lee del todo bien). "),
    ("Cortijos del Horcajo (hundidos)", 693.0, 722.0,
     f"{MAPA[0].upper() + MAPA[1:]} dibuja aquí dos casas en la orilla izquierda del Guadalquivir, junto a un camino, y las rotula «Cortijos del Horcajo». "),
    ("Venta de Horcajo (hundida)", 734.0, 697.0,
     f"{MAPA[0].upper() + MAPA[1:]} dibuja aquí la «Venta de Horcajo», en la orilla derecha del Guadalquivir, junto a un camino. "),
    ("Venta del Tío Pavo (hundida)", 745.0, 1031.0,
     f"{MAPA[0].upper() + MAPA[1:]} dibuja aquí la «Venta del Tío Pavo», a unos 300 m del Guadalquivir por su orilla derecha, donde salía un camino hacia el este. "),
    ("Cortijo de Juan Moreno (hundido)", 935.0, 494.0,
     f"{MAPA[0].upper() + MAPA[1:]} dibuja aquí un cortijo en el valle del río Hornos, junto al camino de Bujaraiza, y lo rotula «Cortijo de Juan Mor…» "
     "(el final del nombre queda tapado; leo Moreno). "),
    ("Cortijo del Charcón (hundido)", 1003.0, 331.0,
     f"{MAPA[0].upper() + MAPA[1:]} dibuja aquí dos edificios, el «Cortijo del Charcón» y una teinada (corral cubierto para el ganado), en el brazo de Hornos. "),
):
    z = zt_(x, y)
    if n.startswith("Cortijo del Charcón"):
        fin = (f" En {F56} el agua llegaba justo hasta aquí, y en la de 2007, con el embalse al 24 %, el sitio está en seco y no se ve nada en pie. "
               "El sitio es el del mapa antiguo, que aquí puede irse unas decenas de metros.")
    else:
        fin = SIN
    pon("edif", n, x, y, d + hondo(z, x, y) + fin, 60)

E = dict(pois_extra=P, lineas_extra=[])
sal = d0 + "extras.json"; json.dump(E, open(sal, "w"), ensure_ascii=False, indent=1)
print(sal, len(P), "marcas a mano")
for q in P: print("  ", q["t"], "|", q["n"], "|", q["d"][:400])
