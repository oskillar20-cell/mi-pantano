# Ficha de Yesa (normas, textos y foto de fondo). Escribe dat/yesa/ficha.json
# Los porcentajes salen de la curva de volumen de la app (fondo_sat.npz, alargada por debajo de lo medido como hace monta_d.py), igual que en dat/yesa/extras.py.
import json, pickle, collections, numpy as np
d0 = "/home/user/alta/dat/yesa/"
cfg = json.load(open(d0 + "marco.json")); cell = cfg["marco"][4]; OFF = float(cfg.get("off", 0.0))
A = json.load(open(d0 + "m/a.json")); T = np.load(d0 + "m/T.npy"); VASO = np.load(d0 + "m/vaso.npy"); ZF = float(A["zFull"]); CAP = 447.0
S = np.load(d0 + "fondo_sat.npz"); vt, zt = S["vt"].astype(float), S["zt"].astype(float)
Vc = np.linspace(float(vt[0]), CAP, 601); zc = np.maximum.accumulate(np.interp(Vc, vt, zt)); zc[-1] = ZF
zs_ = np.sort(T[VASO & np.isfinite(T) & (T < zc[0])].astype(np.float64)); zg_ = np.linspace(float(zs_[0]), float(zc[0]), 400)
cs_ = np.concatenate([[0.0], np.cumsum(zs_)]); n_ = np.searchsorted(zs_, zg_)
vg_ = (n_ * zg_ - cs_[n_]) * cell * cell / 1e6; vg_ *= Vc[0] / max(vg_[-1], 1e-6)
vb = np.linspace(0.0, Vc[0], 61)[1:-1]; zb = np.minimum(np.maximum.accumulate(np.interp(vb, vg_, zg_)), zc[0])
Vc = np.concatenate([vb, Vc]); zc = np.concatenate([zb, zc])
def pct(cota_oficial): return int(round(float(np.interp(cota_oficial - OFF, zc, Vc)) / CAP * 100))
def cota_de(v): return float(np.interp(v, Vc, zc)) + OFF                  # cota oficial a la que el mapa guarda v hm3
lleno = VASO & (T <= ZF); HA = int(round(lleno.sum() * cell * cell / 1e4)); ha_s = f"{HA:,}".replace(",", ".")
NA = np.load(d0 + "navarra.npy"); HA_NA = int(round((lleno & NA).sum() * cell * cell / 1e4))
HA_VALLE = int(round(float(A["ha_est"]) / 10.0)) * 10
ZMIN = float(A["z_min"]) + OFF; zmin0 = f"{ZMIN:.0f}"; PMIN = pct(ZMIN)
SER = pickle.load(open("/home/user/alta/bd/serie.pkl", "rb"))[("Ebro", "Yesa")]
AN = collections.defaultdict(list)
for s in SER: AN[s[0][:4]].append(float(s[2]))
MI = int(round(float(np.median([min(v) for a, v in AN.items() if a < "2027"])) / CAP * 100)); MA = int(round(float(np.median([max(v) for a, v in AN.items() if a < "2027"])) / CAP * 100))
M26 = max((float(s[2]), s[0]) for s in SER if s[0][:4] == "2026"); m26 = min((float(s[2]), s[0]) for s in SER if s[0][:4] == "2026"); ULT = SER[-1]
MES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
def dia(f): return f"{int(f[8:10])} de {MES[int(f[5:7]) - 1]}"
def p100(v): return int(round(v / CAP * 100))
ZFOTO = 469.75                                                           # altura del IGN que mejor separa agua y seco en la foto de 2021 (p/cota_color.py: acierta el 95 %)
PF = pct(ZFOTO + OFF)
MINS = min((float(s[2]), s[0]) for s in SER)                             # lo más bajo de la serie del boletín
VMIN = float(np.interp(float(A["z_min"]), zc, Vc))                       # volumen del nivel más bajo medido
BAJO = sorted(s[0] for s in SER if float(s[2]) < VMIN - 0.5); AB = sorted(set(f[:4] for f in BAJO))
cols = np.where(lleno.any(0))[0]; KM = int(round((cols[-1] - cols[0]) * cell / 1000.0))
import re
EX = {p["n"]: p["d"] for p in json.load(open(d0 + "extras.json"))["pois_extra"]}   # los porcentajes de las marcas, tal como van en el mapa
def dos(nombre, patron):
    m = re.search(patron, [d for n, d in EX.items() if n.startswith(nombre)][0]); return int(m.group(1)), int(m.group(2))
POZA = dos("Baños de Tiermas", r"hacia el (\d+) % y queda en seco hacia el (\d+) %")
ESO = dos("Casas de Eso", r"hacia el (\d+) % y queda entero en seco por debajo del (\d+) %")

NAV = "remo, vela y motor, con declaración y matrícula amarilla (embalse en riesgo de mejillón cebra); prohibido navegar a menos de 400 m de la presa"
MORADO = "Navarra (Yesa): licencia y normas de pesca de Navarra"
F = dict(
    nombre="Yesa", lugar="Yesa (Navarra) y Sigüés (Zaragoza)", donde="Zaragoza y Navarra", ca=["ara", "nav"], caN=dict(nav="solo para la mitad norte de los 2 km junto a la presa, lo morado del mapa"),
    ch="ebro", nv=NAV, alt=489, presaR=400, rio="Aragón",
    boletin="boletín hidrológico semanal del Ministerio",
    foto=dict(capa="PNOA2021", anio=2021, cota=ZFOTO, como="bajo"),
    antes=["f1956"],
    notas_fotos=dict(
        f1956="Vuelo americano de 1956 y 1957, de antes de llenarse el embalse (la presa se inauguró en 1959): el Aragón corre libre por el valle, con el balneario y el caserío "
              "de los Baños de Tiermas en pie, las Casas de Eso, la carretera vieja y las huertas. Es lo que sale al vaciar el embalse del todo",
        f1997="Vuelo OLISTAT de 1997 y 1998, en blanco y negro, con el embalse hacia el 49 %",
        mapa="Mapa topográfico antiguo del IGN (primera edición a escala 1:50.000), de antes del embalse: dibuja los Baños de Tiermas con su puente sobre el Aragón, "
             "las «Casas de Eso» y la carretera vieja. En estas hojas el dibujo se va varias decenas de metros de su sitio"),
    nota_fondo=f"En este embalse lo rayado son unas {HA_VALLE} ha: el fondo del valle del Aragón por debajo de la cota {zmin0}, la del embalse al {PMIN} %. Más abajo solo ha estado "
               f"{len(BAJO)} semanas desde 1988 (en {', '.join(AB[:-1])} y {AB[-1]}). De esas semanas hay seis imágenes de satélite, pero no casan entre sí "
               "(en las de octubre de 2022 sale seco lo que otras ven con agua) y no tengo ninguna foto aérea tan baja para comprobarlas, así que ese fondo va estimado. "
               f"La foto que se ve bajo el agua es la de 2021, hecha con el embalse al {PF} %. "
               "De este embalse no he encontrado publicada la tabla oficial de cota y volumen para comprobar la curva por fuera; la superficie a embalse lleno sale parecida: "
               f"{ha_s} ha en el mapa y 2.098 según Wikipedia (que en otro párrafo da 1.900). Ojo: junto a la presa hay otra mayor en obras (el recrecimiento); si algún día se pone en carga, "
               "el agua subirá 22 m sobre el lleno de ahora y este mapa dejará de valer en las orillas.",
    zonas=dict(boton="Aguas de Navarra", leyenda=[["#6e46be", MORADO]],
               ficha={"2": "<p><b>Aguas de Navarra.</b> Casi todo el embalse es de Zaragoza. La excepción está junto a la presa: en los dos primeros kilómetros, la raya entre Navarra "
                           "y Aragón va por medio del embalse, por donde corría el río, y la mitad norte es del término de Yesa. "
                           f"Lo morado son esas {HA_NA} hectáreas (de {ha_s} con el embalse lleno); la mitad sur, hasta la misma presa, es de Undués de Lerda (Zaragoza). "
                           "En lo morado la pesca se rige por las normas de Navarra y hace falta su licencia; las reglas cambian sobre todo con las especies exóticas, "
                           "que en Navarra hay que sacrificar y en Aragón se pueden soltar (mira «Pesca: Navarra» en las normas). "
                           "La parte de lo morado pegada a la presa cae además dentro de los 400 m donde la Confederación prohíbe navegar. "
                           "El límite sale de OpenStreetMap, casa con el del Instituto Geográfico Nacional en los puntos que he comprobado y puede irse unas decenas de metros.</p>"}),
    normas=dict(rev="02-01-2027", motor=None, hoy=NAV, bloques=[
        dict(t="Navegación: Confederación Hidrográfica del Ebro",
             f="Instrucciones de la declaración responsable de navegación, anexo 2 (versión del 19‑3‑2026), y nota de prensa de la Confederación de 17‑12‑2024 sobre el mejillón cebra",
             url="https://chebro.es/documents/20121/318550/Instrucciones_cumplimiento_declaracion_responsable_navegacion+19-03-2026.pdf/0f55c1cb-cfab-ea1a-1b5f-be79e0916dd0?t=1774005835451",
             p=[
                "Yesa figura como navegable a remo, vela y motor. El anexo no le pone tope de potencia propio (vale el general de la cuenca, 150 CV), ni cota mínima, ni fechas cerradas.",
                "PROHIBIDO NAVEGAR a menos de 400 m de la presa y de sus órganos de desagüe: es el círculo rojo del mapa. La fila de Yesa lo anota además como embalse de abastecimiento, "
                "sin detallar más restricciones.",
                "EMBALSE EN RIESGO de mejillón cebra (tipo R): la matrícula va con fondo amarillo. Según la nota de la Confederación de diciembre de 2024, Yesa está en esa lista "
                "porque se han encontrado larvas; no figura entre los que tienen adultos.",
                "Limpieza obligatoria en una estación oficial, con ticket: al entrar por primera vez; al salir para navegar en otra masa de agua de la cuenca (no antes de un año, y el ticket "
                "se adjunta a la declaración nueva), y al salir hacia otra cuenca y al volver. Si no hubiera ninguna estación oficial en marcha cerca del embalse, la navegación queda prohibida "
                "mientras tanto. No he repasado qué estaciones hay junto a Yesa: míralo en el listado de la web de la Confederación antes de venir.",
                "Hace falta declaración responsable, presentada en la Confederación al menos 15 días hábiles antes de empezar. Dura un año como mínimo y, para un particular, cinco como máximo, "
                "y no vale fuera de las fechas del seguro.",
                "NAVEGACIÓN CONFINADA: en cada declaración se elige una sola masa de agua (aquí, Yesa), y en ese plazo la embarcación no puede usarse en otros embalses ni ríos de la cuenca "
                "(salvo competiciones y pruebas, con limpieza antes y después).",
                "No se navega de noche, entre la puesta y la salida del sol. Los motores de dos tiempos de carburación están prohibidos en toda la cuenca. Motos de agua, en general no: "
                "solo con autorización y zona balizada.",
                "Seguro de responsabilidad civil para las embarcaciones de motor y las de vela de más de 4 m, y título náutico cuando la embarcación lo pida.",
                "PATO (float tube) sin motor, tabla de paddle surf y barca de pedales: la Confederación los trata como artefactos de baño. No necesitan declaración responsable, pero solo "
                "pueden usarse donde el baño no esté prohibido; como mínimo, fuera de los 400 m de la presa. De pescar desde ellos esa norma no dice nada: lo regulan Aragón y Navarra "
                "(más abajo). Limpia y seca el pato y todo lo que se moje antes de llevarlo a otras aguas.",
                "RAMPAS: en las fotos aéreas se ven dos bajadas al agua en la orilla norte, que van como marcas: una rampa de hormigón en la parte navarra, a unos 2 km de la presa, "
                "y una punta con explanada y fondeadero 1 km más al este. No he encontrado quién las lleva ni si son de uso público."]),
        dict(t="Pesca: Aragón (casi todo el embalse)",
             f="Plan General de Pesca de Aragón 2026 (Orden MAT/1888/2025, BOA del 12‑1‑2026) y folletos de 2026 del Gobierno de Aragón (cuenca del Aragón y normas generales)",
             url="https://www.aragon.es/documents/d/guest/cuenca-del-rio-aragon-2026",
             p=[
                "OJO: el 2 de enero de 2027 todavía no estaba publicado el plan de pesca de 2027. Esto es lo de 2026; mira el nuevo antes de ir.",
                "Vale para todo el embalse menos lo morado del mapa (la parte navarra, junto a la presa, en la orilla norte). Licencia: la de Aragón o la interautonómica. En el folleto de 2026 de la cuenca "
                "del Aragón el embalse de Yesa no aparece como coto ni como vedado: va por el régimen general, sin permiso aparte.",
                "AGUAS CIPRINÍCOLAS: el folleto declara aguas de trucha el río Aragón «hasta la cola del embalse de Yesa», y el Esca hasta su desembocadura en el embalse; el embalse "
                "queda fuera. Se pesca todo el año, de una hora antes de salir el sol a una hora después de ponerse. En los folletos de 2026 no he encontrado ninguna autorización "
                "de pesca nocturna para este embalse.",
                "Black bass, alburno y carpa: en este embalse Aragón autoriza devolverlos al agua (captura y suelta voluntaria). El folleto nombra Yesa en los tres: el black bass, en el "
                "embalse; el alburno, en el Aragón desde Jaca hasta Yesa, embalse incluido; la carpa, desde el puente de Santa Cilia hasta el límite con Navarra, embalse incluido, "
                "y en el Esca desde el puente de Sigüés hasta el embalse. Ninguno se puede llevar vivo.",
                "Las demás especies exóticas (lucioperca, siluro, lucio, perca…): el folleto no nombra Yesa entre los sitios donde se pueden soltar, así que la regla general es "
                "sacrificarlas. El pez gato, sacrificio obligatorio siempre.",
                "Trucha común: en aguas ciprinícolas, si sale una hay que devolverla viva. Barbo, gobio, piscardo y tenca: siempre captura y suelta.",
                "Dos cañas por pescador como máximo, con un aparejo cada una y dos anzuelos por aparejo.",
                "Cebos: prohibido el pez vivo o muerto (o sus trozos) y cualquier especie exótica. Cebar el agua solo se permite en entrenamientos y campeonatos de federados.",
                "DESDE BARCA: hace falta la declaración responsable de la Confederación. Entre embarcaciones, y con los pescadores de orilla, más de 50 m. CURRICÁN: la norma general "
                "de Aragón solo lo deja en los cotos que lo tengan autorizado en su plan técnico, y Yesa no es coto.",
                "PATO: Aragón dice que cuenta como embarcación solo si lo dice la norma de navegación de la cuenca; en el Ebro es un artefacto de baño, así que puedes pescar desde él "
                "donde estén permitidos el baño y la pesca.",
                "En la orilla: 10 m entre pescadores, y 25 m si es carpfishing. Las cañas, a menos de 10 m de ti.",
                "Cangrejo: el folleto prohíbe pescarlo en la cuenca del Esca y en el arroyo de la Tejera hasta su desembocadura en el embalse, por el plan de recuperación del cangrejo "
                "de río ibérico.",
                "Mejillón cebra: hay que desinfectar las artes y todo lo que toque el agua antes de usarlo en otras aguas, y están prohibidas las botas con suela de fieltro.",
                "RÍO ARRIBA: el Aragón desde el límite de Huesca y Zaragoza hasta la cola del embalse es tramo libre de trucha, con sus normas.",
                "Es lo que he leído en la norma y en los folletos; no lo he contrastado con los agentes ni con la guardería."]),
        dict(t="Pesca: Navarra (lo morado, junto a la presa)",
             f="Orden Foral 87E/2025, de 21 de marzo (BON n.º 72, de 10‑4‑2025; puede valer hasta cinco años, es decir, hasta 2029) y Resolución 108E/2026, de 25 de febrero, "
               "con las condiciones de la temporada 2026",
             url="https://bardenasreales.es/wp-content/uploads/2025/04/BON-N72-10-de-abril-de-2025-OF-87E_2025.pdf",
             p=[
                f"Vale para lo morado del mapa: las {HA_NA} hectáreas del embalse que son del término de Yesa, la mitad norte de los dos primeros kilómetros desde la presa. "
                "La raya va por medio del embalse, por el cauce viejo del río: al sur de ella, y de ahí hasta la cola, manda Aragón. En lo morado hace falta la licencia "
                "de pesca de Navarra; la orden no dice si vale la interautonómica, y no lo he comprobado.",
                "La orden nombra el embalse de Yesa expresamente: es REGIÓN CIPRINÍCOLA. Se pesca todo el año, todos los días de la semana.",
                "Autóctonas (barbo, tenca, chipa y trucha): captura y suelta, sin talla ni cupo.",
                "ESPECIES EXÓTICAS, AL REVÉS QUE EN ARAGÓN: black bass (la orden lo llama perca americana), lucio, siluro, alburno, pez gato, carpines y trucha arcoíris hay que "
                "sacrificarlos al sacarlos; no se pueden devolver al agua. La carpa, en la Región Ciprinícola, puedes sacrificarla o devolverla en el momento, pero no tenerla viva. "
                "La orden no nombra la lucioperca. Lo sacrificado se puede llevar para consumo propio o para tirarlo en un sitio apropiado.",
                "Dos cañas como máximo, al alcance de la mano. Prohibido cebar las aguas antes o durante la pesca (solo pueden hacerlo los federados cuando entrenan); "
                "los boilies, solo montados en pelo.",
                "DESDE BARCA: autorizado donde la navegación esté permitida por la Confederación. PATO: autorizado donde no esté prohibido el baño. Yesa no figura entre las excepciones. "
                "Ojo: la parte de lo morado pegada a la presa cae dentro de los 400 m donde no se puede navegar.",
                "Horario: en marzo y abril, de 7:00 a 21:00; de mayo a julio, de 6:30 a 22:30; en agosto, de 7:00 a 22:00; en septiembre y octubre, de 7:00 a 21:00; el resto del año, "
                "desde una hora antes de amanecer hasta una hora después de ponerse el sol.",
                "El acceso a la orilla de los embalses depende del titular, que puede autorizarlo o prohibirlo.",
                "Mejillón cebra: limpia y seca a fondo los útiles de pesca y cumple lo que mande la Confederación. El calzado con suela de fieltro está prohibido "
                "(por el didymo, un alga invasora).",
                "AGUAS ABAJO DE LA PRESA: el Aragón está vedado desde el aliviadero hasta 500 m más abajo (el Rincón del Royo), y ahí empieza el Coto de Pesca Intensiva de Yesa, "
                "de 3,2 km, hasta 150 m por debajo de la piscifactoría.",
                "La resolución de 2026 no cambia nada de esto para Yesa. El 2 de enero de 2027 no había encontrado la de 2027. "
                "Es lo que he leído en la orden; no lo he contrastado con los guardas."]),
        dict(t="Lo que se sabe del sitio",
             f="Wikipedia, ficha de la presa en iAgua, informe de viabilidad del Ministerio sobre las obras de la ladera derecha (2025), boletín hidrológico, "
               "imágenes de Sentinel‑2, mapa antiguo y fotos aéreas del IGN y prensa (EscapadaRural, enero de 2026)",
             url="https://es.wikipedia.org/wiki/Embalse_de_Yesa",
             p=[
                "LA PRESA, sobre el río Aragón, junto al pueblo navarro de Yesa, es de gravedad, de hormigón: 76,5 m de altura sobre cimientos, 62 sobre el cauce y 398 m de coronación. "
                "Las obras empezaron en 1928 y pararon con la guerra. Wikipedia da dos fechas para la inauguración, 1959 y 1960; entró en servicio en 1960. "
                "Coronación en la cota 490, aliviadero en la 482,61 y nivel máximo normal en la 488,61: 447 hm³, de los que 411 son útiles. "
                "El cauce al pie de la presa está en la cota 427,9, así que la profundidad máxima es de unos 61 m. Da agua al canal de las Bardenas, para riego, y sirve también para abastecimiento.",
                "EL RECRECIMIENTO: junto a la presa se levanta desde 2001 otra mayor, de materiales sueltos, con la coronación en la cota 520 y el nivel máximo normal previsto "
                "en la 511, 22 m por encima del de ahora. A 2 de enero de 2027 no está en carga: el boletín sigue dando 447 hm³ de capacidad. Según un informe del Ministerio de 2025, "
                "quedaban obras en la ladera derecha (46,8 millones de euros), que se movió en 2012 y 2013, y llenar hasta la cota 511 depende de sellar los codos del aliviadero. "
                "No he encontrado fecha ni, en una fuente oficial, la capacidad que tendrá (Wikipedia habla de unos 1.100 hm³). Si llega, las orillas, los baños de Tiermas y casi todo "
                "lo que cuenta esta ficha cambiarán.",
                f"FORMA: la presa está en el oeste y el embalse se alarga unos {KM} km hacia el este por el valle del Aragón, con la N‑240 por la orilla norte. Por municipios "
                f"(con los límites de OpenStreetMap y el embalse lleno): Sigüés, unas 1.060 ha; Undués de Lerda, 550; Los Pintanos, 220; Urriés, 140; Yesa, en Navarra, {HA_NA}, y un pico "
                "de Artieda. Todo lo aragonés es de la provincia de Zaragoza. En los dos kilómetros pegados a la presa la raya entre Navarra y Aragón va por medio del embalse, "
                "por el cauce viejo: la mitad norte es de Yesa y la sur, de Undués de Lerda. Tiermas, Escó y Ruesta, los tres pueblos que se vaciaron con el embalse (más de 1.500 personas, "
                "según Wikipedia), quedaron en alto, fuera del agua.",
                f"SUBE Y BAJA MUCHO CADA AÑO, porque es un embalse de riego. Desde 1988, el año normal llega al {MA} % en primavera y acaba el otoño en el {MI} %. "
                f"En 2026 pasó de {M26[0]:.0f} hm³ (el {p100(M26[0])} %) el {dia(M26[1])} a {m26[0]:.0f} (el {p100(m26[0])} %) el {dia(m26[1])}, y el {dia(ULT[0])} tenía "
                f"{float(ULT[2]):.0f} (el {p100(float(ULT[2]))} %). Lo más bajo de la serie, {MINS[0]:.0f} hm³ (el {p100(MINS[0])} %), el {dia(MINS[1])} de {MINS[1][:4]}. "
                "Por eso lo que quedó debajo asoma casi todos los años.",
                "LOS BAÑOS DE TIERMAS: el balneario de aguas sulfurosas quedó bajo el embalse, pero el manantial sigue brotando, a más de 40 grados según las crónicas, y cuando el agua "
                f"baja queda al aire una poza donde la gente se baña. En la foto aérea de 2021 (embalse al {PF} %) la poza está justo en la orilla; según el mapa, empieza a asomar "
                f"hacia el {POZA[0]} % y queda en seco hacia el {POZA[1]} % (las crónicas dicen que por debajo del 29 %, sobre todo en septiembre y octubre). "
                "Se baja a pie desde la N‑240. Del caserío que había al lado no se ve nada en pie en esa foto. Va como marca, con sus cotas.",
                "LAS CASAS DE ESO, en la orilla sur, frente a los baños: así rotula el mapa antiguo un caserío de una docena de casas y corrales. Quedan los muros, y en la foto de 2021 "
                f"la orilla pasaba por medio: con el embalse entre el {ESO[1]} y el {ESO[0]} % es un bajo de piedra a ras de agua. Va como marca.",
                "LA CARRETERA VIEJA de Pamplona a Jaca iba por el fondo del valle, y junto a ella quedaron casas y corrales que van como marcas (no sé qué queda de ellos: no tengo fotos "
                "con el embalse tan bajo). Del puente viejo de los baños sobre el Aragón no se ve el tablero en las imágenes de satélite con el embalse al 12 %. Los puentes que se ven "
                "hoy en la orilla norte son de la carretera de ahora, en servicio.",
                "BAJO EL AGUA, según Wikipedia, quedaron también una necrópolis de túmulos, puentes y villas romanas y un tramo de la vía romana de Zaragoza al Bearne, además de "
                "unas 2.400 ha de cultivo. No dice dónde y no los he localizado.",
                "PECES: no he encontrado un censo de peces del embalse. Las normas de Aragón nombran aquí black bass, alburno y carpa; Wikipedia cita como abundantes la trucha, "
                "la carpa y la perca americana (el black bass).",
                "LO QUE NO HE ENCONTRADO: la tabla oficial de cota y volumen, qué estaciones oficiales de limpieza hay junto al embalse, quién lleva las rampas, ninguna norma sobre el baño "
                "en la poza de Tiermas, la fecha de puesta en carga del recrecimiento, el plan de pesca de Aragón de 2027 y la resolución de Navarra de 2027."]),
    ]))
json.dump(F, open(d0 + "ficha.json", "w"), ensure_ascii=False, indent=1)
print("ficha escrita", sum(len(b["p"]) for b in F["normas"]["bloques"]), "párrafos; ha", HA, "; Navarra", HA_NA, "; valle", HA_VALLE, "ha; z_min oficial", round(ZMIN, 2), PMIN, "%; año normal: máx", MA, "% mín", MI,
      "%; foto", PF, "%; 2026:", M26, m26, ULT[0], ULT[2], "; poza", POZA, "; Eso", ESO, "; km", KM, "; mínimo", MINS, "; v_min", round(VMIN, 1), "; semanas por debajo:", len(BAJO), AB)
print(F["nota_fondo"])
