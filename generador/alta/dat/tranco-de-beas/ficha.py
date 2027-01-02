# Ficha del Tranco de Beas (normas, textos y foto de fondo). Escribe dat/tranco-de-beas/ficha.json
import json
NAV = ("navegación sin restricciones en el plan de cuenca (remo, vela y motor), con declaración responsable a la Confederación; "
       "está dentro del parque natural, que tiene normas propias que no he podido leer")
F = dict(
    nombre="Tranco de Beas", lugar="Hornos y Santiago‑Pontones (Jaén)", donde="Jaén", ca=["and"], ch="guadalquivir", nv=NAV, alt=642, presaR=0, rio="Guadalquivir",
    boletin="boletín hidrológico semanal del Ministerio",
    foto=dict(capa="PNOA2007", anio=2007, cota=610.0, como="bajo"),
    antes=["mapa"],
    notas_fotos=dict(
        f1956="Vuelo americano de 1956 y 1957, con el embalse ya hecho (la presa se cerró en 1944) y el agua hacia el 37 %, en la cota 618,5. "
              "Enseña en seco la mitad de arriba del vaso, con las casas de Bujaraiza todavía en pie junto a la orilla",
        f1975="Vuelo Interministerial (de 1973 a 1986), en blanco y negro, con el embalse hacia el 65 %",
        f1981="Vuelo Nacional (de 1981 a 1986), en blanco y negro, con el embalse hacia el 68 %",
        f1997="Vuelo OLISTAT de 1997 y 1998, en blanco y negro, con el embalse hacia el 72 %",
        mapa="Mapa topográfico antiguo del IGN (primera edición a escala 1:50.000), de ANTES de la presa: el Guadalquivir y el río Hornos sin embalse, los caminos, "
             "Bujaraiza y su castillo, las ventas y los cortijos. Es lo que sale al vaciar el embalse del todo, porque aquí no hay foto aérea anterior a la presa"),
    nota_fondo="Varias cosas propias de este embalse. "
               "QUÉ ESTÁ MEDIDO: el vuelo láser del IGN pilló el embalse bajo, con el agua hacia la cota 614,6 (el 31 %), y por eso hay 1.002 ha de fondo medidas con láser, "
               "más de la mitad del embalse lleno, con unos 30 cm de margen. Otras 383 ha, entre esa cota y la 592,8, están medidas con la orilla de 457 imágenes de satélite "
               "(386 de Landsat desde 1988 y 71 de Sentinel‑2 desde 2017); donde el láser deja comprobarlas, fallan 1,3 m de media y más de 3 m en una de cada diez celdas. "
               "Las 458 ha que quedan son estimadas y van rayadas: lo más hondo, que no se ha visto nunca en seco (el mínimo del boletín son 31 hm³, en agosto de 1989), "
               "y 94 ha que solo vio secas una imagen, la del 26 de septiembre de 1989; de esas se sabe entre qué dos niveles están (34 y 58 hm³), no la cota de cada punto. "
               "El valle estimado baja hasta la cota 559,5 junto a la presa, que es la del cauce en la ficha oficial, y guarda los 34 hm³ que le tocan. "
               "LODOS JUNTO A LA PRESA: un informe del Ministerio cuenta que los sedimentos han tapado las dos embocaduras bajas de los desagües, y el desagüe nuevo que proyecta "
               "pone su boca a la cota 578,5. Lo más hondo del mapa es el valle de antes de la presa, estimado; el fondo de hoy junto a la presa puede estar bastantes metros más arriba por el lodo. "
               "No lo he medido. Como comprobación, el informe da unos 4 hm³ por debajo de la 578,5 y el mapa guarda ahí 5,5. "
               "COTAS: la tabla oficial de cota y volumen no la he encontrado publicada. La curva del mapa sale del láser y de las imágenes. "
               "Para pasar de las alturas del IGN a cotas oficiales hay dos datos, y coinciden: el informe del Ministerio da 183,25 hm³ a la cota 618 y el mapa guarda ese volumen a 617,5 m del IGN; "
               "y los 506 hm³ del lleno caen a 641,0 m del IGN, con el nivel máximo normal en la 641,5. Las cotas oficiales van, pues, medio metro por encima de las alturas del IGN, "
               "con un margen de unos 30 cm. El relieve del IGN trae casi todo el embalse aplanado a 638,5 m, que no es ni el nivel de lleno ni el del día del vuelo: ese llano no se ha usado. "
               "SUPERFICIE a embalse lleno: 1.843 ha en el mapa; el inventario de presas da 1.800. "
               "CAPACIDAD: el boletín daba 500 hm³ hasta abril de 2003, 498 hasta septiembre de 2022 y 506 desde entonces; iAgua sigue con 500. Aquí va la de hoy, 506.",
    zonas=dict(boton="Zonas sin navegar", leyenda=[], ficha={}),
    normas=dict(rev="02-01-2027", motor=None, hoy=NAV, bloques=[
        dict(t="Navegación: Confederación Hidrográfica del Guadalquivir y parque natural",
             f="Plan Hidrológico del Guadalquivir 2022‑2027 (Real Decreto 35/2023, BOE‑A‑2023‑3511): artículos 13 y 59 y apéndice 16 de su normativa. "
               "Plan de uso y gestión del parque natural (Decreto 191/2017, de la Junta de Andalucía), que no he podido leer entero",
             url="https://www.boe.es/buscar/act.php?id=BOE-A-2023-3511",
             p=[
                "SIN RESTRICCIONES EN EL PLAN DE CUENCA. En la tabla de embalses del plan (apéndice 16), el Tranco de Beas figura como «Sin restricciones»: no está entre los confinados "
                "ni entre los de navegación no autorizada, y la tabla no le limita el tipo de embarcación ni el motor.",
                "OJO, PARQUE NATURAL: el embalse entero está dentro del Parque Natural de las Sierras de Cazorla, Segura y Las Villas. Su plan de uso y gestión (Decreto 191/2017) regula "
                "las actividades en el agua y no he conseguido leer esa parte: no sé si limita el motor de explosión, la velocidad o las zonas. "
                "Antes de botar un barco con motor, pregúntalo en el parque (Delegación de Jaén de la Junta) o en la Confederación.",
                "DECLARACIÓN RESPONSABLE: como en toda la cuenca, antes de navegar hay que presentarla en la Confederación (Ley de Aguas, artículo 51). El artículo 13 del plan dice que está en la web "
                "de la Confederación y que lleva un protocolo de limpieza de la embarcación. Mira allí el plazo y las condiciones.",
                "MEJILLÓN CEBRA: el Tranco no lleva confinamiento en el plan ni está en la lista andaluza de embalses con mejillón cebra. Aun así la limpieza es obligatoria, "
                "y una embarcación confinada en otro embalse (Iznájar, La Breña II, Los Bermejales…) no puede venir aquí (artículo 59.4).",
                "PATO (float tube): no he leído si la Confederación lo cuenta como embarcación para la declaración responsable; pregúntalo. La orden de pesca andaluza sí pide registrarlo (mira el bloque de pesca).",
                "PRESA: no he encontrado una distancia fijada para este embalse; por eso no pinto círculo rojo. Lo prudente es no acercarse a la presa, al aliviadero ni a la toma de la central, "
                "que es por donde se desembalsa.",
                "CON POCA AGUA CAMBIA EL MAPA: por debajo del 74 % se seca el collado de Almendros, junto al castillo de Bujaraiza, y Cabeza de la Viña deja de ser isla. "
                "Ya no se le puede dar la vuelta: el brazo de Bujaraiza queda como un fondo de saco de unos 3 km. Desde 1997 ha pasado tres de cada cuatro semanas.",
                "La Confederación puede cambiar esta clasificación o prohibir la navegación por resolución motivada (artículo 13.1). No he encontrado ninguna posterior para el Tranco: "
                "mira la página de navegación de la Confederación antes de ir."]),
        dict(t="Pesca: Andalucía (aguas trucheras)",
             f="Orden de 13‑01‑2023 (BOJA nº 15, de 24‑01‑2023): artículos 5, 7, 8, 9 y 10 y anexos I, III y IV. Resolución de 19‑12‑2019 con las áreas de black bass y lucio (BOJA nº 7, de 13‑01‑2020)",
             url="https://www.juntadeandalucia.es/boja/2023/15/BOJA23-015-00027-1274-01_00276351.pdf",
             p=[
                "ESTE EMBALSE ES AGUA TRUCHERA, y eso lo cambia casi todo. El anexo III declara trucheras todas las aguas que vierten al Guadalquivir hasta el puente de la carretera de Mogón a Santo Tomé, "
                "que está aguas abajo de la presa: el embalse entero entra. En aguas trucheras la orden prohíbe pescar las demás especies, con las excepciones del artículo 8.5 (artículo 5.1.b).",
                "CARPA: SÍ. El artículo 8.5 deja pescar carpa en ocho embalses que están en aguas trucheras, y uno es el Tranco de Beas. La orden no le pone aquí fechas ni cebos propios, "
                "y tal como la leo no le alcanza la regla de solo cebo artificial de las aguas trucheras.",
                "BLACK BASS: DUDOSO. El Tranco está en la lista de Jaén de la resolución de 2019, que es donde la orden deja pescar black bass (artículo 8.4), pero la excepción de las aguas trucheras "
                "solo nombra la carpa. No sé cuál de las dos cosas manda: pregúntalo en la Delegación de Jaén antes de ir a por black bass. Lucio: no está en la lista.",
                "BARBO, BOGA Y DEMÁS: no entran en la excepción, así que aquí no se pueden pescar (así lo leo). "
                "TRUCHA COMÚN: captura y suelta obligatoria, del 1 de mayo al 15 de octubre, solo con cebo artificial y un anzuelo sin arponcillo, y sin cebar las aguas.",
                "REFUGIOS DE PESCA, donde no se pesca (anexo IV): el río Aguamulas entero, hasta su desembocadura en el embalse, y el Guadalquivir aguas abajo, "
                "desde el muro de la presa hasta el puente de los Agustines. El Guadalquivir aguas arriba del embalse tiene además cotos trucheros y otro refugio en la cabecera: no pesques río arriba sin mirarlos.",
                "OJO CON LA SONDA: el artículo 10.5 prohíbe cualquier aparato de localización, sonar o buscador de peces instalado en la embarcación o en el pato. Con la Garmin encendida pescando te pueden denunciar.",
                "Barco de más de 2,5 m y también patos, kayaks y similares: hay que inscribirlos en el Registro Andaluz de Caza y Pesca, con número NIRA y tasa anual (art. 10.3). "
                "Para pescar embarcado hace falta además tener en regla la navegación con la Confederación.",
                "Prohibido usar peces como cebo, vivos o muertos (art. 9.4). HORARIO: desde una hora antes de salir el sol hasta una hora después de ponerse.",
                "Es lo que he leído en la norma; no lo he contrastado con los agentes ni con la guardería, y en un embalse en aguas trucheras y dentro de un parque natural merece la pena preguntar antes."]),
        dict(t="Lo que se sabe del sitio",
             f="Informe de viabilidad del Ministerio sobre los desagües de la presa, ficha de la presa en iAgua, Plan Hidrológico del Guadalquivir, boletín hidrológico, "
               "El Debate (27‑12‑2026), mapa antiguo y fotos aéreas del IGN",
             url="https://www.iagua.es/data/infraestructuras/presas/tranco-beas",
             p=[
                "LA PRESA, sobre el Guadalquivir, es de gravedad, con 93 m de altura desde los cimientos (unos 83 sobre el cauce) y 290 m de coronación, en planta curva, a la cota 643. "
                "El cauce está a la 559,5 y el nivel máximo normal, a la 641,5. Lleva un aliviadero de compuertas para 1.100 m³/s. Es del Estado y sirve para riego y electricidad, "
                "con la central al pie. Las obras empezaron en 1930 y las compuertas se cerraron el 28 de febrero de 1944; recoge una cuenca de 550 km². "
                "Las obras caen en los términos de Hornos, Santiago‑Pontones y Villanueva del Arzobispo.",
                "DESAGÜES Y RESGUARDO: según el informe del Ministerio, ni el desagüe de fondo ni el regulador funcionan, y los sedimentos han tapado sus dos embocaduras bajas; "
                "se desembalsa por la toma de la central, que da unos 50 m³/s. Por eso, y por el riesgo de inundación de Mogón, aguas abajo, de diciembre a abril se guarda un resguardo del 15 % "
                "(más con lluvias fuertes): en invierno no lo verás lleno aunque llueva. El Ministerio proyecta un desagüe nuevo con la boca a la cota 578,5.",
                "FORMA: la presa está en el norte. De ella salen dos brazos: el de Hornos, hacia el nordeste, y el del Guadalquivir, hacia el sur, que a unos 6 km se parte en dos para rodear "
                "Cabeza de la Viña, un monte de unas 560 ha y más de 980 m de alto. El río de antes pasaba por el este y el sur del monte; el brazo del oeste, el de Bujaraiza, era un valle lateral. "
                "La cola del sur llega hasta cerca de Coto‑Ríos.",
                "LA ISLA QUE NO SIEMPRE LO ES: Cabeza de la Viña solo es isla cuando el agua salta el collado de Almendros, junto al castillo de Bujaraiza, por encima de la cota 633,6 (el 74 %). "
                "El cerro del castillo, al lado, es un islote por encima de la 632,8 (el 71 %). Las dos cotas salen del láser, con unos 30 cm de margen. "
                "A 22 de diciembre de 2026 el embalse estaba al 73 %, justo en el límite.",
                "BUJARAIZA: la aldea se desalojó al hacer el embalse (unos 300 vecinos en 1940; los últimos salieron hacia 1950 y se les realojó en El Calonge, en Palma del Río, según El Debate). "
                "Pero las casas no quedaron bajo el agua: en la foto aérea de 1956 siguen en pie, y medidas sobre el láser están a ras del nivel de lleno o hasta 11 m por encima. "
                "Lo que se inundó es el valle que tenían delante. En la foto de 2007 ya no hay casas; solo queda la ermita de San Miguel.",
                "LO QUE SE LLEVÓ EL EMBALSE: vegas, ventas y cortijos. El mapa de antes de la presa dibuja 14 edificios dentro del embalse lleno. Van como marca los seis que quedan a más de 20 m de hondo: "
                "el cortijo de Gilillo, los cortijos y la venta del Horcajo, la venta del Tío Pavo, el cortijo de Juan Moreno y el del Charcón. Los cuatro primeros no han vuelto a salir en seco "
                "desde que hay imágenes; el de Juan Moreno asoma por debajo del 20 % y el del Charcón, del 39 %. Los otros ocho quedan a menos de 12 m y en las fotos de 1956 y 2007 no se ve nada en pie en su sitio. "
                "De ninguno sé qué queda.",
                "NIVEL: desde 1988, lo más alto fueron 493 hm³ (el 97 %) en marzo de 2013 y lo más bajo 31 hm³ (el 6 %) en agosto de 1989. Desde 2000 no ha bajado de 99 hm³ (el 20 %, octubre de 2022). "
                "De 2022 a 2025 no pasó de 243 hm³; en 2026 se ha recuperado, de 123 hm³ en enero a 470 en mayo, y 367 (el 73 %) a 22 de diciembre.",
                "CAUDAL AGUAS ABAJO: el plan fija un mínimo de 260 a 280 litros por segundo según la época.",
                "ORILLAS: en la cola del sur hay campings casi a ras del agua (Llanos de Arance, Los Brígidos, Fuente de la Pascuala) y en la orilla oeste, un hostal y el mirador de Félix Rodríguez de la Fuente, "
                "frente al castillo; el poblado del Tranco está junto a la presa. Los sitúo por el nomenclátor del IGN. No he repasado qué rampas hay ni con qué nivel llegan al agua.",
                "LO QUE NO HE ENCONTRADO: la tabla oficial de cota y volumen, una distancia de seguridad a la presa, las normas de navegación del parque natural, "
                "qué manda para el black bass y cuánto lodo hay junto a la presa."]),
    ]))
json.dump(F, open("/home/user/alta/dat/tranco-de-beas/ficha.json", "w"), ensure_ascii=False, indent=1)
print("ficha escrita", sum(len(b["p"]) for b in F["normas"]["bloques"]), "párrafos")
