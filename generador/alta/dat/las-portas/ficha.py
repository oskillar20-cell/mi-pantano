# Ficha de Las Portas (normas, textos y foto de fondo). Escribe dat/las-portas/ficha.json
import json
NAV = "remo, vela y motor (no de dos tiempos de carburación), con declaración responsable 15 días antes; pesca a flote autorizada, con la sonda prohibida"
ORDEN = "Orden de 11‑12‑2025 de la Xunta de Galicia, de pesca continental para la temporada 2026 (DOG nº 246, de 22‑12‑2025)"
F = dict(
    nombre="Las Portas", lugar="Vilariño de Conso (Ourense)", donde="Ourense", ca=["gal"], ch="minosil", nv=NAV, alt=882, presaR=0, rio="Camba",
    boletin="boletín hidrológico semanal del Ministerio",
    foto=dict(capa="PNOA2017", anio=2017, cota=857.25, como="bajo"),
    antes=["f1956"],
    notas_fotos=dict(
        f1956="Vuelo americano de 1956 y 1957, de dieciocho años antes de la presa: el valle del Camba en seco, con la vega cultivada, los dos barrios de Veigas de Camba "
              "y el cañón de As Portas, donde luego se levantó la presa. Es la foto que sale al vaciar el embalse del todo",
        mapa="Mapa topográfico antiguo del IGN (primera edición a escala 1:50.000), de antes del embalse: el río Camba, «Vegas de Camba (S. Martín)» con sus dos barrios, "
             "los caminos de la vega y los nombres de los parajes (Ferrerías, Touzaleriña, Mal Paso…). Aquí casa con las fotos a menos de 50 m"),
    nota_fondo="Varias cosas propias de este embalse. ES UN CAÑÓN Y SU FONDO SE CONOCE PEOR QUE EL DE OTROS. "
               "CON LÁSER solo están medidos los 11 m de arriba: el vuelo del IGN lo pilló con el agua hacia la cota 870,7 (el 75 %), y por encima de ella hay 257 ha de las 1.190 del embalse lleno. "
               "CON SATÉLITE hay otras 568 ha, sacadas de 250 imágenes (231 de Landsat desde 1988 y 19 de Sentinel‑2 desde 2017) que vieron el embalse entre 83 y 533 hm³. "
               "En un cañón eso afina poco: las orillas son tan pendientes que un punto de imagen abarca varios metros de desnivel. Donde se puede comparar con el láser, el satélite falla 3,7 m de media "
               "y más de 9 m en una de cada diez celdas; cuenta con ese margen en la franja que va del 15 al 75 %. "
               "ESTIMADAS Y RAYADAS van las 366 ha que quedan: lo que nunca se ha visto en seco, por debajo del vaciado de agosto de 2021 (83 hm³, el 15 %, con el agua en la cota 819). "
               "Ahí el mapa dibuja un valle con el cauce donde lo enseña la foto de 1956 y con la hondura justa para guardar esos 83 hm³: hasta 64 m por debajo de aquel nivel, "
               "unos 127 m con el embalse lleno al pie de la presa. En esa parte la hondura de cada punto puede fallar 10 m o más. "
               "COTAS: la tabla oficial de cota y volumen no la he encontrado publicada. Las cotas oficiales van 0,75 m por encima de las alturas del IGN; sale de la coronación de la presa "
               "(886 oficial, y las explanadas de los dos estribos están a 885,2‑885,3 m en el relieve). Con ese desfase, el embalse lleno (cota 882) tiene 1.190 ha en el mapa y la ficha oficial da 1.183. "
               "La curva está atada a ese lleno y comprobada con las fotos aéreas: en la de julio de 2023 el agua está en la cota 866,75, que en el mapa son 367 hm³, y el boletín daba 370 ese mes; "
               "las de 2007, 2009, 2011, 2017 y 2020 casan con semanas de verano de su año. La de 2014 no casa del todo: sale unos 2 m baja. "
               "Entre el agua del día del vuelo y el lleno, los volúmenes oficiales crecen un 8 % más deprisa que los que salen del relieve: la tabla de la presa, que es de los años setenta, "
               "y el terreno de hoy no coinciden del todo, y por eso el mapa guarda 526 hm³ a embalse lleno y no 536. "
               "Las imágenes de satélite marcan la orilla unos 2,5 m más baja de lo que está (pasa en orillas tan pendientes); está descontado.",
    zonas=dict(boton="Zonas sin navegar", leyenda=[], ficha={}),
    normas=dict(rev="02-01-2027", motor=None, hoy=NAV, bloques=[
        dict(t="Navegación: Confederación Hidrográfica del Miño‑Sil",
             f="Plan Hidrológico del Miño‑Sil 2022‑2027 (Real Decreto 35/2023, BOE‑A‑2023‑3511): artículo 42 de su normativa",
             url="https://www.boe.es/buscar/act.php?id=BOE-A-2023-3511",
             p=[
                "DECLARACIÓN RESPONSABLE: en esta cuenca navegar y flotar son usos comunes especiales. Antes hay que presentar una declaración responsable en la Confederación Hidrográfica del Miño‑Sil, "
                "en su modelo, con al menos 15 días de antelación (artículo 42.1). La Confederación puede denegarla, de forma expresa y motivada, si no la ve compatible.",
                "MOTOR: no se permiten los motores de dos tiempos de carburación (42.1.b). El plan encarga a la Confederación promover los eléctricos frente a los de combustión, pero no prohíbe los demás.",
                "CONDICIONES CONCRETAS: el plan remite a unas «Instrucciones y requisitos» de la declaración responsable que la Confederación publica en su web (www.chminosil.es). "
                "No he podido abrirlas, así que no sé si fijan matrícula, seguro, límite de velocidad, limpieza de la embarcación o distancia a la presa. Léelas al hacer la declaración.",
                "SIN TABLA POR EMBALSES: a diferencia de otras cuencas, la normativa de este plan no trae una lista que clasifique cada embalse; de Las Portas no dice nada en particular. "
                "Solo suspende los pantalanes nuevos en tres embalses de la Ribeira Sacra (Os Peares, San Pedro y Santo Estevo).",
                "PATO (float tube): el plan habla de «navegación y flotación», así que entiendo que también necesita la declaración responsable. Confírmalo con la Confederación.",
                "ESPECIES INVASORAS: el plan obliga a tomar las medidas necesarias para no propagarlas con la navegación (42.1.f). No he leído un protocolo de limpieza propio de esta cuenca; "
                "si vienes de un embalse con mejillón cebra (Ebro, Mequinenza, Iznájar…), limpia y seca barco, pato y aparejos antes.",
                "PRESA: no he encontrado una distancia fijada para este embalse; por eso no pinto círculo rojo. Lo prudente es no acercarse a la presa, a sus dos aliviaderos ni a las tomas de la central.",
                "NIVEL: es un embalse hidroeléctrico de Iberdrola y el nivel lo mueve la central. Puede cambiar varios metros en una semana (mira el apartado del sitio): "
                "no dejes el barco varado en una orilla ni des por buena una rampa sin mirar el nivel del día."]),
        dict(t="Pesca: Galicia",
             f=ORDEN + ": artículos 3, 4, 9, 14 y 15 y anexos VIII, X y XI. Reglamento de pesca fluvial de Galicia (Decreto 130/1997), artículo 17.2",
             url="https://gaia.xunta.gal/sites/default/files/lexislacion/16c79a85-a0fe-42ed-a1f7-b4cf6ff7ec70/967d6eed-665f-484e-8e7a-f32fcac0c55fOr%2011-12-2025_es.pdf",
             p=[
                "A FLOTE, AUTORIZADA: en Galicia solo se puede pescar desde embarcación o artefacto flotante en las desembocaduras y en las masas de agua que la orden autoriza una a una (artículo 15). "
                "As Portas es una de ellas: está en el anexo VIII con la pesca a flote «Autorizada», sin más limitación en la tabla. Vale para el barco y para el pato.",
                "OJO CON LA SONDA: el mismo artículo 15 recuerda que en cualquier pesca a flote están prohibidos los aparatos de ecolocalización, sonar o semejantes (artículo 17.2 del reglamento de pesca fluvial), "
                "también desde artefactos que no necesitan licencia de embarcación. No distingue entre llevarlos y usarlos: pescando desde el barco o el pato, la Garmin apagada, y mejor desmontada.",
                "CAÑAS: desde embarcación, una por persona y tres como mucho por embarcación. Desde la orilla, en estos embalses, dos, a no más de 3 m del pescador (artículo 14).",
                "BLACK BASS Y CARPA: la orden llama al black bass «perca americana» y nombra As Portas entre los embalses donde se puede pescar todo el año, igual que la carpa (artículo 9), sin talla mínima ni cupo. "
                "Son especies exóticas: no se pueden devolver al agua, ni llevarse o guardarse vivas; hay que sacrificarlas donde se pescan. Aquí la captura y suelta de black bass no es legal.",
                "SEÑUELOS FUERA DE LA TEMPORADA DE LA TRUCHA: para la perca americana la orden solo deja entonces streamers, señuelos de superficie (poppers y plugs) y señuelos de plástico o materiales parecidos, "
                "y excluye los que imitan peces o invertebrados (artículo 9.4). Léelo antes de ir en otoño o en invierno, porque afecta a casi toda la caja de señuelos.",
                "CIPRÍNIDOS: todo el año en este embalse (artículo 4 y anexo VIII), con dos anzuelos por caña como máximo y cebado permitido con cebos vegetales o piensos. "
                "El asticot solo se permite en un tramo: la orilla izquierda desde la desembocadura del Regueiro da Portela hasta la presa (anexo X). Está marcado en el mapa.",
                "TRUCHA: en los embalses de los anexos VII y VIII, talla mínima de 23 cm y cupo de 3 (artículo 3). La temporada general de la trucha va del 15 de marzo al 31 de julio. "
                "Con carácter general el lunes no festivo es inhábil y el jueves solo se pesca sin muerte; no he comprobado cómo se aplican esos días a las exóticas dentro del embalse.",
                "HASTA DÓNDE ES EMBALSE: por la cola del Camba, hasta la desembocadura de la Corga das Pías (marcada en el mapa); más arriba ya es río y la pesca a flote no está autorizada. "
                "El anexo nombra otro límite, una línea recta por Pena Anduriña, que no he sabido situar: si vas a pescar en los brazos del oeste, lee la fila de As Portas del anexo VIII. "
                "Aguas abajo de la presa empieza un tramo de pesca sin muerte del Camba (anexo XI), con otras normas.",
                "HORARIO: desde una hora antes de amanecer hasta una hora después de ponerse el sol. LICENCIA: la de pesca continental de Galicia.",
                "VIGENCIA: es la orden de la temporada 2026 y rige hasta que salga la de 2027. A 2 de enero de 2027 no he encontrado publicada la nueva: mira si ha salido antes de ir.",
                "Es lo que he leído en la norma; no lo he contrastado con los agentes."]),
        dict(t="Lo que se sabe del sitio",
             f="Ficha de la presa en iAgua, página de Iberdrola sobre la cuenca del Sil, Turismo de Galicia, boletín hidrológico del Ministerio, mapa antiguo y fotos aéreas del IGN, imágenes de satélite",
             url="https://www.iagua.es/data/infraestructuras/presas/portas",
             p=[
                "LA PRESA, sobre el río Camba, es una bóveda de 141 m de altura desde los cimientos, terminada en 1974 (Iberdrola); una guía de la zona la da como la más alta de Galicia. "
                "Tiene 477 m de coronación, con la coronación a la cota 886, el cauce a la 755 y el nivel máximo normal a la 882; dos aliviaderos de labio fijo (200 m³/s entre los dos) y un desagüe de 158 m³/s. "
                "El proyecto es de S. Castro, A. Campo y L. Maroto (iAgua). El titular es Iberdrola.",
                "PARA QUÉ SIRVE: mueve la central subterránea de Conso, de 270 MW y 230 m de salto, en servicio desde 1975; al pie de la presa hay otra central pequeña, la de Las Portas (0,4 MW, de 1985). "
                "Son datos de Iberdrola. No tiene otro uso declarado que el hidroeléctrico.",
                "NOMBRE: en gallego, y en los mapas de hoy, es el Encoro das Portas o de As Portas; el boletín del Ministerio lo llama Las Portas. "
                "As Portas es el paraje del cañón donde está la presa, entre Vilariño de Conso y Viana do Bolo.",
                "FORMA: la presa está en el este. Delante tiene la cubeta grande, la antigua vega de Veigas de Camba, de unos 5 km de largo y hasta 1 km de ancho. "
                "De su fondo sale hacia el oeste el cañón del Camba, que a menos de 2 km se abre en dos: hacia el suroeste sigue la cola del Camba, que con el embalse lleno llega cerca de Campobecerros, "
                "a unos 17 km de la presa por el río; hacia el noroeste sube el brazo de A Ribeira Grande, del que sale a su vez el de A Ribeira Pequena. "
                "El 86 % de la superficie cae en el término de Vilariño de Conso y el resto, el final de la cola, en el de Castrelo do Val (según los límites de los mapas colaborativos).",
                "NIVEL: se mueve mucho. Desde 1988, el máximo son 535 hm³ (febrero de 2001) y el mínimo 79 (31 de agosto de 2021, el 15 %). Desde 2000 ha pasado de 500 hm³ en 19 de 27 años "
                "y ha bajado de 300 en 18; entre lo más alto y lo más bajo de un mismo año lo normal son unos 24 m de agua. "
                "En 2026 fue de 528 hm³ en febrero a 182 (el 34 %, cota 840,6) el 22 de diciembre. La bajada más rápida que recoge el boletín fue de 62 hm³ en una semana, unos 10 m, en julio de 2021.",
                "CON EL EMBALSE BAJO SOLO QUEDA LA CUBETA: en las imágenes de satélite de 2021 y 2022, con 80 a 130 hm³ (del 15 al 25 %), el agua se queda en la cubeta de la presa "
                "y los brazos están casi en seco, con el río corriendo por el fondo. Con el nivel de finales de 2026 (34 %), según el mapa, el agua sube unos 2 km por la cola del Camba desde la horquilla "
                "y algo más de 1 km por A Ribeira Grande; A Ribeira Pequena no se moja hasta pasar del 50 %. Míralo en el mapa moviendo el nivel.",
                "VEIGAS DE CAMBA, EL PUEBLO HUNDIDO: el fondo de la cubeta era la vega del Camba. El mapa antiguo la rotula «Vegas de Camba (S. Martín)» y dibuja dos barrios de casas junto al río, "
                "que se ven enteros en la foto aérea de 1956. Los dos quedaron muy hondos: con el embalse lleno, a unos 90 m el de abajo y a unos 74 el de arriba, "
                "y ni en el vaciado de 2021 asomaron (les quedaban encima unos 27 y 11 m, según el fondo estimado). No son un peligro para navegar. "
                "No he encontrado ninguna fuente que cuente qué quedó en pie ni adónde fueron los vecinos.",
                "EN LOS BRAZOS no he visto pueblos, puentes ni molinos en el mapa antiguo: son cañones de monte, con nombres como Mal Paso o Pena Anduriña. No los he repasado tramo a tramo en la foto de 1956.",
                "ORILLAS Y ACCESOS: junto a la presa está el mirador de As Portas (Turismo de Galicia), con vistas al embalse y al Parque Natural do Invernadeiro, que queda al noroeste. "
                "No he repasado qué rampas o embarcaderos hay ni con qué nivel llegan al agua; las orillas son muy pendientes y con el embalse bajo el agua queda lejos de los caminos.",
                "LO QUE NO HE ENCONTRADO: la tabla oficial de cota y volumen, las instrucciones de navegación de la Confederación, una distancia de seguridad a la presa, "
                "la historia del traslado de Veigas de Camba y la orden de pesca de 2027."]),
    ]))
json.dump(F, open("/home/user/alta/dat/las-portas/ficha.json", "w"), ensure_ascii=False, indent=1)
print("ficha escrita", sum(len(b["p"]) for b in F["normas"]["bloques"]), "párrafos")
