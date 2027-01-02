"""Las Portas (As Portas): lo puesto a mano. Escribe pois_extra en dat/las-portas/extras.json (lo lee monta_c.py).
La presa es de 1974: el mapa 1:50.000 de primera edición y la foto aérea de 1956 enseñan el valle del Camba sin embalsar.
Cómo se ha hecho:
  - p/mtn_rojo.py saca 19 símbolos rojos del mapa antiguo dentro del embalse lleno, en dos grupos: son los dos barrios de «Vegas de Camba
    (S. Martín)», el rótulo del mapa. Los dos se ven en la foto de 1956 (p/anios.py con AMS_1956-1957) y el mapa cae aquí a menos de 50 m de la
    foto. En vez de 19 marcas de edificio suelto va una por barrio, puesta sobre la foto.
  - Los dos barrios están en lo que nunca ha quedado en seco desde que hay imágenes (el mínimo, 79-87 hm3 de agosto a noviembre de 2021): su fondo
    es estimado (modelo del valle). El mapa antiguo pone la cota 794 junto al barrio de abajo y el modelo da 792: casan.
  - El tramo de asticot sale del anexo X de la orden de pesca de Galicia de 11-12-2025 (coordenadas UTM del huso 29, pasadas al 30).
Las posiciones van en celdas del marco (10 m); las cotas de los textos son oficiales (altura del IGN más 0,75 m).
Uso: python3 dat/las-portas/extras.py"""
import json, os, numpy as np

d0 = os.path.dirname(os.path.abspath(__file__)) + "/"
A = json.load(open(d0 + "m/a.json")); T = np.load(d0 + "m/T.npy"); FI = json.load(open(d0 + "fondo_info.json"))
ZF, OFF = float(A["zFull"]), 0.75
Z21 = float(FI["z_min"])                                    # agua del nivel más bajo medido (83 hm3, agosto de 2021), en alturas del IGN
def co(z_ign, dec=0): return f"{z_ign + OFF:.{dec}f}".replace(".", ",")
def zt_(x, y, r=2):
    xi, yi = int(round(x)), int(round(y)); return float(np.median(T[yi - r:yi + r + 1, xi - r:xi + r + 1]))

MAPA = "el mapa 1:50.000 de antes del embalse"
F56 = "la foto aérea de 1956"
P = []
def pon(t, n, x, y, d, p=30, **k): P.append(dict(t=t, n=n, x=x, y=y, d=d, p=p, **k))
def hondura(z):
    return (f"Con el embalse lleno quedan encima unos {ZF - z:.0f} m de agua. No ha vuelto a quedar en seco: en el vaciado de agosto de 2021, con el embalse al 15 % "
            f"y el agua en la cota {co(Z21)}, seguía con unos {Z21 - z:.0f} m encima. "
            "Son honduras estimadas, con un margen de unos 10 m, porque este fondo no se ha podido medir (va rayado en el mapa).")
SIN = " No he encontrado ninguna fuente que cuente qué quedó en pie ni adónde fueron los vecinos."

zb = zt_(951, 356)
pon("edif", "Veigas de Camba, barrio de abajo (hundido)", 951.0, 356.0,
    f"El fondo de este valle era la vega del río Camba, y {MAPA} lo rotula «Vegas de Camba (S. Martín)», con dos barrios de casas junto al río. Este es el de abajo, "
    f"el más apiñado: el mapa le pone la cota 794. En {F56} se ve entero, con sus casas juntas entre huertas y prados y el río a unos 150 m. El embalse lo tapó en 1974. "
    + hondura(zb) + SIN + " Posición tomada de " + F56 + ".", 18, za=round(zb + OFF, 1), zam=10.0)
za_ = zt_(897, 410)
pon("edif", "Veigas de Camba, barrio de arriba (hundido)", 897.0, 410.0,
    f"El otro barrio de «Vegas de Camba (S. Martín)», unos 800 m valle arriba del primero y algo más alto en la ladera. En {F56} son casas más sueltas, a los lados de un camino, "
    f"encima de la vega. " + hondura(za_) + SIN + " Posición tomada de " + F56 + ".", 18, za=round(za_ + OFF, 1), zam=10.0)
pon("zpesca", "Asticot permitido: de aquí a la presa por esta orilla", 1082.0, 92.5,
    "La orden de pesca de Galicia deja usar asticot (larva de mosca) para los ciprínidos, sin límite de tamaño de anzuelo, en un solo tramo de este embalse: la orilla izquierda "
    "desde la desembocadura del Regueiro da Portela, que es este punto, hasta la presa, algo más de un kilómetro en línea recta hacia el sureste. En el resto del embalse no entra en esa excepción.",
    30, siempre=True, u="asticot permitido",
    src="Anexo X de la Orden de 11‑12‑2025 de la Xunta de Galicia (DOG nº 246, de 22‑12‑2025), temporada 2026. El punto lo he pasado yo al mapa con las coordenadas de la orden "
        "(UTM 29N 647482, 4665230): puede no coincidir al metro.")

zl = zt_(206.5, 623.0, 1)
pon("zpesca", "Límite del embalse para la pesca: de aquí hacia arriba es río", 206.5, 623.0,
    "La orden de pesca de Galicia pone aquí, en la desembocadura de la Corga das Pías en el Camba, el límite superior del embalse por esta cola. De aquí hacia la presa valen las normas del embalse "
    "(pesca a flote autorizada; ciprínidos, black bass y carpa todo el año). De aquí hacia arriba ya no es embalse para la orden, aunque con él lleno el agua embalsada siga algo más de un kilómetro: "
    "la pesca a flote solo está autorizada dentro de los límites del embalse. "
    f"Este punto solo tiene agua con el embalse por encima de la cota {co(zl)}, hacia el 72 %.",
    30, siempre=True, u="fin del embalse para la orden de pesca",
    src="Anexo VIII de la Orden de 11‑12‑2025 de la Xunta de Galicia (DOG nº 246, de 22‑12‑2025), temporada 2026. El punto lo he pasado yo al mapa con las coordenadas de la orden "
        "(UTM 29N 639134, 4659329): puede no coincidir al metro. El anexo nombra otro límite, una línea por Pena Anduriña, que no he sabido situar.")

E = dict(pois_extra=P, lineas_extra=[])
sal = d0 + "extras.json"; json.dump(E, open(sal, "w"), ensure_ascii=False, indent=1)
print(sal, len(P), "marcas a mano")
for q in P: print(" ", q["t"], q["n"], "| za", q.get("za"), "|", len(q["d"])); print("    ", q["d"])
