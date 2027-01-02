# Ficha de Mediano (normas, textos y foto de fondo). Escribe dat/mediano/ficha.json
# Los porcentajes salen de la curva de volumen de la app (fondo_sat.npz, alargada por debajo de lo medido como hace monta_d.py), igual que en dat/mediano/extras.py.
import json, pickle, collections, numpy as np
d0 = "/home/user/alta/dat/mediano/"
cfg = json.load(open(d0 + "marco.json")); cell = cfg["marco"][4]; OFF = float(cfg["off"])
A = json.load(open(d0 + "m/a.json")); T = np.load(d0 + "m/T.npy"); VASO = np.load(d0 + "m/vaso.npy"); ZF = float(A["zFull"]); CAP = 435.0
S = np.load(d0 + "fondo_sat.npz"); vt, zt = S["vt"].astype(float), S["zt"].astype(float)
Vc = np.linspace(float(vt[0]), CAP, 601); zc = np.maximum.accumulate(np.interp(Vc, vt, zt)); zc[-1] = ZF
zs_ = np.sort(T[VASO & np.isfinite(T) & (T < zc[0])].astype(np.float64)); zg_ = np.linspace(float(zs_[0]), float(zc[0]), 400)
cs_ = np.concatenate([[0.0], np.cumsum(zs_)]); n_ = np.searchsorted(zs_, zg_)
vg_ = (n_ * zg_ - cs_[n_]) * cell * cell / 1e6; vg_ *= Vc[0] / max(vg_[-1], 1e-6)
vb = np.linspace(0.0, Vc[0], 61)[1:-1]; zb = np.minimum(np.maximum.accumulate(np.interp(vb, vg_, zg_)), zc[0])
Vc = np.concatenate([vb, Vc]); zc = np.concatenate([zb, zc])
def pct(cota_oficial): return int(round(float(np.interp(cota_oficial - OFF, zc, Vc)) / CAP * 100))
lleno = VASO & (T <= ZF); HA = int(round(lleno.sum() * cell * cell / 1e4)); ha_s = f"{HA:,}".replace(",", ".")
HA_VALLE = int(round(float(A["ha_est"]) / 10.0)) * 10
ZMIN = float(A["z_min"]) + OFF; zmin0 = f"{ZMIN:.0f}"
SER = pickle.load(open("/home/user/alta/bd/serie.pkl", "rb"))[("Ebro", "Mediano")]
AN = collections.defaultdict(list)
for s in SER: AN[s[0][:4]].append(float(s[2]))
MI = int(round(float(np.median([min(v) for a, v in AN.items() if a < "2027"])) / CAP * 100)); MA = int(round(float(np.median([max(v) for a, v in AN.items() if a < "2027"])) / CAP * 100))
P490 = pct(490.0)
def cota_de(v): return float(np.interp(v, Vc, zc)) + OFF                  # cota oficial a la que el mapa guarda v hm3
Z64 = f"{cota_de(64.0):.0f}"; PMIN = pct(ZMIN); VMIN = int(round(float(A["v_min"])))
ZFOTO = 492.0                                                            # altura del IGN que mejor separa agua y seco en la foto de 2006 (medida por color contra las celdas medidas: acierta el 93 %)

NAV = "remo, vela y motor, con declaración y matrícula amarilla (embalse en riesgo de mejillón cebra); prohibido navegar y bañarse a menos de 200 m de la presa"
F = dict(
    nombre="Mediano", lugar="La Fueva (Huesca)", donde="Huesca", ca=["ara"], ch="ebro", nv=NAV, alt=528, presaR=200, presaQ="no navegar ni bañarse", rio="Cinca",
    boletin="boletín hidrológico semanal del Ministerio",
    foto=dict(capa="PNOA2006", anio=2006, cota=ZFOTO, como="muy bajo"),
    antes=["f1956"],
    notas_fotos=dict(
        f1956="Vuelo americano de 1956 y 1957: la presa ya está en su sitio, pero el valle sigue sin embalsar, con el pueblo de Mediano entero, Plampalacios, la carretera vieja "
              "con sus puentes y el Cinca corriendo libre. Es lo que sale al vaciar el embalse del todo",
        f1997="Vuelo OLISTAT de 1997 y 1998, en blanco y negro, con el embalse hacia el 42 %",
        mapa="Mapa topográfico antiguo del IGN (primera edición a escala 1:50.000), de antes del embalse: dibuja el pueblo de Mediano, Plampalacios, la carretera vieja con sus "
             "kilómetros y el «Puente del Diablo» donde luego se hizo la presa"),
    nota_fondo=f"En este embalse lo rayado son unas {HA_VALLE} ha, casi todas en el fondo del valle del Cinca por debajo de la cota {zmin0}, la del embalse al {PMIN} %. "
               f"De ahí a la cota {Z64}, la del 15 %, el fondo sale de solo tres imágenes, de los veranos de 2002 y 2005, comprobadas con la foto aérea de 2006: vale para saber qué queda en seco, "
               "pero es menos fino que el resto del mapa. La foto de 2006 pilló el embalse muy bajo, entre el 12 y el 15 % (el boletín de aquellas semanas, del 29 de agosto al 12 de septiembre, "
               "da de 51 a 55 hm³, el 12 %; la orilla de la foto casa con la del mapa hacia el 15 %), y por eso es la que se ve bajo el agua. "
               "Ojo con los escalones: ese fondo estimado es una caja de suelo casi llano, y donde toca con lo medido (por ejemplo, al pie de la iglesia de Mediano) el mapa pinta un corte "
               "de 20 o 30 m que en la realidad será una ladera más tendida. La carretera vieja va en varios sitios sobre terraplenes estrechos que el relieve del mapa no recoge: "
               "los puentes y el terraplén que he podido medir van como marcas. De este embalse no he encontrado publicada la tabla oficial de cota y volumen para comprobar la curva por fuera; "
               f"lo que sí casa es la superficie a embalse lleno: {ha_s} ha en el mapa y 1.714 según la ficha de la presa.",
    zonas=dict(boton="Zonas sin navegar", leyenda=[], ficha={}),
    normas=dict(rev="02-01-2027", motor=None, hoy=NAV, bloques=[
        dict(t="Navegación: Confederación Hidrográfica del Ebro",
             f="Instrucciones de la declaración responsable de navegación, anexo 2 (versión del 19‑3‑2026), y nota de prensa de la Confederación de 17‑12‑2024 sobre el mejillón cebra",
             url="https://chebro.es/documents/20121/318550/Instrucciones_cumplimiento_declaracion_responsable_navegacion+19-03-2026.pdf/0f55c1cb-cfab-ea1a-1b5f-be79e0916dd0?t=1774005835451",
             p=[
                "Mediano figura como navegable a remo, vela y motor. El anexo no le pone tope de potencia propio (vale el general de la cuenca, 150 CV) ni fechas cerradas.",
                "PROHIBIDO NAVEGAR Y BAÑARSE a menos de 200 m de la presa y de sus órganos de desagüe: es el círculo rojo del mapa.",
                "EMBALSE EN RIESGO de mejillón cebra (tipo R): la matrícula va con fondo amarillo. Según la nota de la Confederación de diciembre de 2024, Mediano está en esa lista "
                "porque se han encontrado larvas; no figura entre los que tienen adultos.",
                "Limpieza obligatoria en una estación oficial, con ticket: al entrar por primera vez; al salir para navegar en otra masa de agua de la cuenca (no antes de un año, y el ticket "
                "se adjunta a la declaración nueva), y al salir hacia otra cuenca y al volver. Si no hubiera ninguna estación oficial en marcha cerca del embalse, la navegación queda prohibida "
                "mientras tanto. No he repasado qué estaciones hay junto a Mediano: míralo en el listado de la web de la Confederación antes de venir.",
                f"COTA MÍNIMA, 490 m: el anexo la da para Mediano sin explicar qué significa. Lo lógico es que por debajo no se pueda navegar, pero el texto no lo dice: pregúntalo si vas con el "
                f"embalse muy bajo. Esa cota es más o menos el {P490} % del embalse, y casi todos los veranos se queda cerca (en septiembre de 2026 bajó al 15 %, cota {Z64}).",
                "Navegación conjunta con El Grado: la norma deja navegar en los dos embalses, a remo, vela y motor, con una sola declaración; hay que pedirlo así. "
                "En El Grado el motor tiene un tope de 50 CV (36,7 kW); en Mediano, la fila no pone tope.",
                "Hace falta declaración responsable, presentada en la Confederación al menos 15 días hábiles antes de empezar. Dura un año como mínimo y, para un particular, cinco como máximo, "
                "y no vale fuera de las fechas del seguro.",
                "NAVEGACIÓN CONFINADA: en cada declaración se elige una sola masa de agua (aquí, Mediano o Mediano con El Grado), y en ese plazo la embarcación no puede usarse en otros embalses "
                "ni ríos de la cuenca (salvo competiciones y pruebas, con limpieza antes y después).",
                "No se navega de noche, entre la puesta y la salida del sol. Los motores de dos tiempos de carburación están prohibidos en toda la cuenca. Motos de agua, en general no: "
                "solo con autorización y zona balizada.",
                "Seguro de responsabilidad civil para las embarcaciones de motor y las de vela de más de 4 m, y título náutico cuando la embarcación lo pida.",
                "PATO (float tube) sin motor, tabla de paddle surf y barca de pedales: la Confederación los trata como artefactos de baño. No necesitan declaración responsable, pero solo pueden "
                "usarse donde el baño no esté prohibido: aquí, fuera de los 200 m de la presa. De pescar desde ellos esa norma no dice nada: lo regula Aragón (más abajo). "
                "Limpia y seca el pato y todo lo que se moje antes de llevarlo a otras aguas."]),
        dict(t="Pesca: Aragón",
             f="Plan General de Pesca de Aragón 2026 (Orden MAT/1888/2025, BOA del 12‑1‑2026) y folletos de 2026 del Gobierno de Aragón (cuenca del Cinca y normas generales)",
             url="https://www.aragon.es/documents/d/guest/cuenca-del-rio-cinca2026",
             p=[
                "OJO: el 2 de enero de 2027 todavía no estaba publicado el plan de pesca de 2027. Esto es lo de 2026; mira el nuevo antes de ir.",
                "Licencia: la de Aragón o la interautonómica. En el folleto de 2026 de la cuenca del Cinca el embalse de Mediano no aparece como coto ni como vedado: "
                "va por el régimen general, sin permiso aparte.",
                "AGUAS CIPRINÍCOLAS: aunque el Cinca es río de trucha, el folleto exceptúa los embalses de Mediano y El Grado. Se pesca todo el año, de una hora antes de salir el sol "
                "a una hora después de ponerse. En los folletos de 2026 no he encontrado ninguna autorización de pesca nocturna para este embalse.",
                "Black bass, lucioperca, alburno y carpa: en este embalse Aragón autoriza devolverlos al agua (captura y suelta voluntaria). El folleto nombra Mediano en los cuatro: "
                "la lucioperca, en «embalses de Mediano y El Grado»; el black bass y el alburno, en el Cinca desde el embalse de Mediano, incluido, hasta el Segre; la carpa, "
                "desde el Ara hasta el Segre. Ninguno se puede llevar vivo.",
                "Las demás especies exóticas (siluro, lucio, perca, rutilo, escardino…): el folleto no nombra Mediano entre los sitios donde se pueden soltar, así que la regla general "
                "es sacrificarlas. El pez gato, sacrificio obligatorio siempre.",
                "Trucha común: en aguas ciprinícolas, si sale una hay que devolverla viva. Barbo, gobio, piscardo y tenca: siempre captura y suelta.",
                "Dos cañas por pescador como máximo, con un aparejo cada una y dos anzuelos por aparejo.",
                "Cebos: prohibido el pez vivo o muerto (o sus trozos) y cualquier especie exótica. Cebar el agua solo se permite en entrenamientos y campeonatos de federados.",
                "DESDE BARCA: hace falta la declaración responsable de la Confederación. Entre embarcaciones, y con los pescadores de orilla, más de 50 m. "
                "CURRICÁN: la norma general de Aragón solo lo deja en los cotos que lo tengan autorizado en su plan técnico, y Mediano no es coto.",
                "PATO: Aragón dice que cuenta como embarcación solo si lo dice la norma de navegación de la cuenca; en el Ebro es un artefacto de baño, así que puedes pescar desde él "
                "donde estén permitidos el baño y la pesca: fuera de los 200 m de la presa.",
                "En la orilla: 10 m entre pescadores, y 25 m si es carpfishing. Las cañas, a menos de 10 m de ti.",
                "A menos de 50 m aguas abajo de una presa no se pesca (norma general de Aragón).",
                "Mejillón cebra: hay que desinfectar las artes y todo lo que toque el agua antes de usarlo en otras aguas, y están prohibidas las botas con suela de fieltro.",
                "RÍO ARRIBA: el Cinca desde la antigua estación de aforos de Tormos hasta el embalse, y el Ara desde el azud de Boltaña hasta el embalse, son tramos libres de trucha, "
                "con sus normas; más arriba están los cotos sociales de Labuerda (Cinca) y de Boltaña (Ara).",
                "Es lo que he leído en la norma y en los folletos; no lo he contrastado con los agentes ni con la guardería."]),
        dict(t="Lo que se sabe del sitio",
             f="Ficha de la presa en iAgua, informes limnológicos de la Confederación Hidrográfica del Ebro (2009 y 2013), boletín hidrológico, imágenes de Sentinel‑2, "
               "mapa antiguo y fotos aéreas del IGN, Wikipedia, revista Argensola y prensa",
             url="https://www.iagua.es/data/infraestructuras/presas/mediano",
             p=[
                "LA PRESA, sobre el Cinca, es de gravedad, con 92 m de altura (cimientos en la cota 437,5 y coronación en la 530) y 500 m de coronación, a la entrada del congosto "
                "de El Entremón. Tiene aliviadero de compuertas (3.481 m³/s) y dos desagües (168 m³/s). Es del Estado y la gestiona la Confederación del Ebro; sirve para riego y para "
                "producir electricidad. Nivel máximo normal, cota 527,9: 435 hm³ y 1.714 ha. El cauce al pie de la presa está en la cota 455,5, así que la profundidad máxima es de unos 72 m; "
                "la media, 25 m. Recoge una cuenca de 2.078 km². Al otro lado de la presa empieza ya el embalse de El Grado.",
                "FORMA: la presa está en el sur y el embalse sube hacia el norte y el noroeste unos 12 km en línea recta, hasta Aínsa, donde se juntan el Cinca y el Ara. Por municipios "
                "(con los límites de OpenStreetMap y el embalse lleno): unas 1.040 ha son de Aínsa‑Sobrarbe y unas 660, de La Fueva, donde están la presa y el pueblo viejo de Mediano.",
                f"SUBE Y BAJA MUCHO CADA AÑO, porque es un embalse de riego. Desde 1988, el año normal llega al {MA} % en primavera y acaba el verano en el {MI} %. "
                "En 2026 pasó de 416 hm³ (el 96 %) el 5 de mayo a 64 (el 15 %) el 8 de septiembre, y a 22 de diciembre tenía 138 (el 32 %). Lo más bajo de la serie, 24 hm³ (el 6 %) "
                "en octubre de 2005. Por eso lo que quedó debajo asoma casi todos los años.",
                f"EL PUEBLO VIEJO DE MEDIANO está a menos de 1 km de la presa, en una terraza de la orilla derecha. En la foto de 1956‑57 se ve entero, con decenas de casas; hoy son escombros, "
                f"con el suelo entre las cotas 504 y 508: empieza a asomar cuando el embalse baja del {pct(507.9)} % y queda todo en seco por debajo del {pct(503.7)} %. "
                "Según la Wikipedia en español, las casas se destruyeron en unas maniobras militares. Las fuentes no coinciden en la fecha: el agua entró en el pueblo el 29 de abril de 1969, "
                "con vecinos todavía en sus casas (Wikipedia en español); quedó sumergido en 1960 (Wikipedia en inglés); el embalse se llenó entre 1969 y 1970 (esdiario, mayo de 2026).",
                "LA TORRE DE LA IGLESIA ASOMA SIEMPRE. La he buscado en las imágenes del satélite Sentinel‑2 de 2016 a 2026 y sale como un punto brillante en el mismo sitio en todas las que "
                "la tienen rodeada de agua menos una, que está negra en esa zona; también en las 17 con el embalse por encima del 87 %, hasta el 99 %. No he encontrado su altura: mide más de 20 m. "
                f"La nave, en cambio, se hunde: su tejado queda a ras de agua hacia la cota 512,5 (el {pct(512.5)} %), medido con las mismas imágenes y con las fotos aéreas de 2012 y 2018. "
                "Es el peligro del sitio: pasa por ahí despacio con el embalse a media altura. La iglesia es la de la Asunción, del siglo XVI, según la Wikipedia en español "
                "(esdiario la llama de San Esteban), y según esa misma fuente tiene la entrada tapiada.",
                "LA CARRETERA VIEJA sigue ahí debajo, y con ella tres puentes en pie que van como marcas: el de la entrada del pueblo, de unos 70 m, sobre la boca del barranco de San Clemente "
                f"(tablero hacia la cota 503: asoma por debajo del {pct(502.8)} %); el del barranco de Morillo, de unos 30 m (hacia la cota 505,5), y el terraplén con puente del barranco de "
                f"San Clemente, 800 m al oeste del pueblo, que es el más traicionero: su parte alta está hacia la cota 516, varios metros por encima del fondo que pinta el mapa, "
                f"y con el embalse entre el 50 y el 60 % es una barra estrecha a ras de agua. Las cotas están medidas con imágenes de Sentinel‑2.",
                "PLAMPALACIOS, un pueblo pequeño de la orilla derecha, quedó justo en la orilla del embalse lleno: la parte alta está entre árboles, fuera del agua, y en la parte baja "
                "se ven, con el embalse bajo, una casa sin tejado con las paredes en pie y una hilera de cimientos, que con el embalse lleno quedan bajo unos 3 m de agua.",
                "OTROS PUENTES: el mapa antiguo rotula «Puente del Diablo» justo donde se hizo la presa, y un artículo sobre Samitier de la revista Argensola (Instituto de Estudios "
                "Altoaragoneses) dice que el embalse sepultó el puente de Monclús. No sé dónde estaba este ni qué queda de ninguno de los dos.",
                "PECES: no he encontrado un censo de peces del embalse. Por las especies que Aragón deja soltar aquí, hay black bass, lucioperca, alburno y carpa.",
                "LO QUE NO HE ENCONTRADO: la tabla oficial de cota y volumen, la altura de la torre, qué estaciones oficiales de limpieza hay junto al embalse, qué significa la cota mínima "
                "de 490 m de la norma de navegación, el plan de pesca de 2027, rampas o embarcaderos publicados y el año en que se terminó la presa."]),
    ]))
json.dump(F, open(d0 + "ficha.json", "w"), ensure_ascii=False, indent=1)
print("ficha escrita", sum(len(b["p"]) for b in F["normas"]["bloques"]), "párrafos; ha", HA, "; valle", HA_VALLE, "ha; z_min oficial", round(ZMIN, 2), "; año normal: máx", MA, "% mín", MI, "%; pct 490:", P490,
      "; pct 507.9:", pct(507.9), "503.7:", pct(503.7), "512.5:", pct(512.5), "502.8:", pct(502.8), "516.2:", pct(516.2), "505.5:", pct(505.5))
print(F["nota_fondo"])
