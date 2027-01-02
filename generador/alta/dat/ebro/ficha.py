# Ficha del embalse del Ebro (normas, textos y foto de fondo). Escribe dat/ebro/ficha.json
import json
NAV = "remo, vela y motor, con matrícula roja y limpieza obligatoria por el mejillón cebra; en la parte de Cantabria no se pesca desde barco ni pato"
URL_CHE = "https://chebro.es/documents/20121/318550/Instrucciones_cumplimiento_declaracion_responsable_navegacion+19-03-2026.pdf/0f55c1cb-cfab-ea1a-1b5f-be79e0916dd0?t=1774005835451"
URL_CANT = "https://vhispagua.cedex.es/sites/default/files/hispagua_legislacion/cantabria/20260217/verAnuncioAction.do_idAnuBlob_429642.pdf"
URL_JCYL = "https://medioambiente.jcyl.es/web/es/normativa-sobre-pescca.html"
F = dict(
    nombre="Ebro", lugar="Las Rozas de Valdearroyo (Cantabria)", donde="Cantabria y Burgos", ca=["can", "cyl"], ch="ebro", nv=NAV, alt=838, presaR=300, presaQ="no navegar ni bañarse", rio="Ebro",
    boletin="boletín hidrológico semanal del Ministerio",
    foto=dict(capa="PNOA2023", anio=2023, cota=831.25, como="bajo"),
    antes=["mapa"],
    notas_fotos=dict(
        f1956="Vuelo americano de 1956 y 1957. El embalse ya estaba hecho (se inauguró en 1952) y sale casi lleno, hacia el 88 %: no hay foto aérea del valle en seco",
        f1975="Vuelo Interministerial (de 1973 a 1986), en blanco y negro, con el embalse hacia el 42 %. Está hecho de trozos volados en días distintos, con el agua a alturas diferentes",
        f1981="Vuelo Nacional (de 1981 a 1986), en blanco y negro: no cubre este embalse",
        f1997="Vuelo OLISTAT de 1997 y 1998, en blanco y negro: no cubre este embalse",
        mapa="Mapa topográfico antiguo del IGN (primera edición a escala 1:50.000). En estas hojas el embalse todavía no existe: dibuja la vega con sus ríos, las carreteras viejas y los pueblos que quedaron debajo "
             "(Medianedo, La Magdalena, las dos Quintanillas, el Llano viejo). Es lo que sale al vaciar el embalse, porque no hay foto aérea del valle en seco"),
    nota_fondo="Varias cosas propias de este embalse. COTAS: el nivel máximo normal figura en la cota 839 (inventario de presas e iAgua), pero esa cifra no casa con los partes de la Confederación: "
               "el del 2 de junio de 2025 da 417,2 hm³ en la cota 836,43, y desde ahí faltan 124 hm³ para los 541 del lleno, que con las 6.000 ha que tiene el embalse a esa altura son unos 2 m y no 2,6. "
               "Según el relieve del IGN y las imágenes, los 541 hm³ se alcanzan hacia la cota oficial 838,5, y esa es la que usa la app. Las cotas oficiales van unos 30 cm por debajo de las alturas del IGN. "
               "QUÉ ESTÁ MEDIDO: por encima del agua que pilló el láser del IGN es relieve medido con láser (512 ha). Por debajo, hasta la cota 828,7 (87 hm³, el 16 %), "
               "es fondo medido con 220 imágenes de satélite de 1988 a 2026 (3.365 ha); las más bajas son de los otoños de 1989, 1990 y 1995. Lo estimado, que va rayado, son 2.523 ha (el 39 % del embalse): "
               "casi todo es lo que queda por debajo de esa cota. "
               "CÓMO ESTÁ ESTIMADO: con el mapa de antes del embalse. El valle era casi llano (cotas 825 a 830 a lo largo de 16 km, con el escalón hasta el cauce de la presa, en la 814, al final), "
               "y el mapa rotula nueve cotas en el fondo: siete caen en lo estimado, y el fondo pasa por ellas a un metro como mucho (sin ese ajuste, Quintanilla salía 9 m más honda de la cuenta). "
               "La hondura del cauce viejo bajo la vega no la conozco: la he puesto en unos 3 m, y eso es una suposición mía. "
               "LO QUE NO CIERRA: el mapa guarda 68 hm³ por debajo de la cota 828,7 y el boletín dice que ahí quedaban 87; en total guarda 537 de los 541. O la tabla de la presa cuenta de más ahí abajo "
               "o hay hoyos que el mapa antiguo no trae. Junto a Arija se saca arena del embalse (a 20 o 25 m de profundidad, según el artículo de Martínez Arnaiz): ahí el fondo real puede ser bastante más hondo que el del mapa. "
               "Las pilas del puente de Noguerol y el espigón de Horna no salen en el relieve: mira sus marcas. "
               "Hondura con el embalse lleno: 24 m junto a la presa y 8,4 m de media (la Confederación da 24 y 8,6).",
    zonas=dict(boton="Cantabria: sin pesca embarcada", leyenda=[["#6e46be", "Cantabria: prohibido pescar desde embarcación o flotador"]],
               ficha={"2": "<p><b>Agua de Cantabria: aquí no se puede pescar desde embarcación ni desde ningún aparato de flotación</b>, pato incluido. Lo prohíbe el artículo 6.2 de la orden de pesca de Cantabria de 2026 "
                           "para todas sus aguas, y no hace excepción con el embalse. Desde la orilla sí se pesca. Lo morado claro es el agua cántabra, el 63 % del embalse; lo que queda sin teñir, al sureste "
                           "(Arija, Herbosa, Cabañas de Virtus), es de Burgos y se rige por las normas de Castilla y León. El límite sale de OpenStreetMap y puede irse unas decenas de metros.</p>"}),
    normas=dict(rev="02-01-2027", motor=None, hoy=NAV, bloques=[
        dict(t="Navegación: Confederación Hidrográfica del Ebro",
             f="Instrucciones de la declaración responsable de navegación, anexo 2 (versión del 19‑3‑2026), fila «EBRO (EL)», Cantabria‑Burgos",
             url=URL_CHE,
             p=[
                "El embalse del Ebro figura como navegable a remo, vela y motor. El anexo no le pone fechas cerradas ni tope de potencia propio. La navegación la lleva la Confederación en todo el embalse, a los dos lados del límite entre Cantabria y Burgos.",
                "EMBALSE AFECTADO por el mejillón cebra (tipo A): la matrícula va con fondo rojo.",
                "A MENOS DE 300 m DE LA PRESA y de sus órganos de desagüe están prohibidos la navegación y el baño (círculo rojo del mapa). El anexo cuenta como órganos de desagüe el desagüe de fondo lateral, los aliviaderos "
                "y las dos tomas por bombeo del bitrasvase, en Villasuso: a esas tomas también hay que guardarles los 300 m, y no las tengo situadas en el mapa.",
                "La fila dice además, tal cual: «Prohibida la navegación a menos de 200 m. de orilla». No aclara a qué embarcaciones ni a qué orillas se refiere: pregúntalo en la Confederación antes de navegar a motor pegado a la orilla.",
                "PELIGROS que señala el anexo, todos por riesgo de colisión bajo el agua: los restos de pilas sin demoler del antiguo puente de Arija a La Población (puente de Noguerol), el espigón de Horna, "
                "un saliente en Arroyo y todo el triángulo Corconte‑Cabañas de Virtus‑Arija, por el poco nivel. Los cuatro tienen marca en el mapa (en Capas, «Construcciones y caminos hundidos» e «Islas y altos»). "
                "Las pilas quedan a ras de agua, o con menos de metro y medio encima, con el embalse entre el 48 y el 64 %; el espigón, entre el 62 y el 81 %; el saliente de Arroyo, entre el 64 y el 83 %.",
                "También avisa de líneas eléctricas a baja altura (ojo con los mástiles) y de una zona de carga de hidroaviones contra incendios entre los islotes de Villanueva de las Rozas y Arroyo. "
                "Los «islotes flotantes» que nombra frente a Villanueva de las Rozas no los he localizado.",
                "Limpieza obligatoria en una estación oficial, con ticket: al entrar por primera vez; al salir para navegar en otra masa de agua de la cuenca (no antes de un año, y el ticket se adjunta a la declaración nueva), "
                "y al salir hacia otra cuenca y al volver. El ticket hay que enseñarlo a cualquier agente que lo pida. Si no hubiera ninguna estación en marcha junto al embalse, la navegación queda prohibida mientras tanto. "
                "La fila de este embalse no nombra estaciones y no he dado con el listado vigente: pregunta en la Confederación antes de ir.",
                "Hace falta declaración responsable, presentada en la Confederación al menos 15 días hábiles antes de empezar. Dura un año como mínimo y, para un particular, cinco como máximo, y no vale fuera de las fechas del seguro.",
                "NAVEGACIÓN CONFINADA: en cada declaración se elige una sola masa de agua, y en ese plazo la embarcación no puede usarse en otros embalses ni ríos de la cuenca (salvo competiciones y pruebas, con limpieza antes y después).",
                "No se navega de noche, entre la puesta y la salida del sol. Los motores de dos tiempos de carburación están prohibidos en toda la cuenca y el tope general es de 150 CV. Motos de agua, en general no: solo con autorización y zona balizada.",
                "Seguro de responsabilidad civil para las embarcaciones de motor y las de vela de más de 4 m, y título náutico cuando la embarcación lo pida.",
                "PATO (float tube) sin motor, tabla de paddle surf y barca de pedales: la Confederación los trata como artefactos de baño. No necesitan declaración responsable, pero solo pueden usarse donde el baño no esté prohibido. "
                "De pescar desde ellos esa norma no dice nada: en la parte de Cantabria lo prohíbe la orden de pesca (más abajo). Como el embalse tiene mejillón cebra, limpia y seca el pato y todo lo que se moje antes de llevarlo a otras aguas."]),
        dict(t="Pesca en la parte de Cantabria (oeste y norte, el 63 % del embalse)",
             f="Orden DES/02/2026, de 12 de enero, que regula la pesca en aguas continentales de Cantabria en 2026 (BOC nº 12, de 20‑01‑2026): articulado y anexo VIII (cuenca del Ebro)",
             url=URL_CANT,
             p=[
                "PROHIBIDO PESCAR DESDE EMBARCACIÓN Y DESDE CUALQUIER APARATO DE FLOTACIÓN (artículo 6.2). Vale para todas las aguas continentales de Cantabria y la orden no hace excepción con el embalse: "
                "ni barco ni pato. En la parte cántabra solo se pesca desde la orilla. En el mapa, el agua de Cantabria va en morado claro.",
                "Licencia de pesca de Cantabria. El embalse no es coto: la orden no pide permiso aparte.",
                "TRUCHA: del 1 de abril al 15 de octubre en el embalse (el cierre general de Cantabria es el 31 de julio; el anexo VIII lo alarga aquí). Desde el 1 de agosto, solo captura y suelta. "
                "Talla mínima de 21 cm y dos truchas por pescador y día. Para la trucha, anzuelo sencillo (artículo 5.5).",
                "DÍAS: en el embalse se pesca todos los días del periodo hábil; en los ríos de Cantabria, solo martes, miércoles, viernes, sábados, domingos y festivos.",
                "CIPRÍNIDOS: todo el año en el embalse. Carpfishing con dos cañas; para lo demás, una caña por pescador, al alcance de la mano (artículo 6.1).",
                "HORARIO por meses (artículo 3.2), sin pesca nocturna: marzo, de 9:00 a 18:00; abril, de 7:15 a 21:30; mayo, de 6:30 a 22:15; junio, de 6:30 a 23:00; julio, de 6:30 a 22:45; agosto, de 7:00 a 22:00; "
                "septiembre, de 7:00 a 21:15; octubre, de 7:30 a 20:30. De noviembre a febrero no lo he copiado: míralo en la orden si vas a ciprínidos en invierno.",
                "CEBOS: prohibido el pez vivo (artículo 5.1). En el embalse se permiten las cucharillas y los peces artificiales grandes (artículo 5.4).",
                "EXÓTICAS (artículo 14): el black bass y la carpa se pueden pescar sin cupo, pero lo que se saque no se devuelve al agua: hay que sacrificarlo allí mismo, y no se puede usar de cebo ni llevar vivo. "
                "El lucio, la lucioperca y el alburno no figuran entre las especies pescables de la orden.",
                "CANGREJO SEÑAL: en el embalse, desde el 1 de junio, todos los días del periodo hábil; sin cupo, y se sacrifica en el acto. De cebo, pez muerto de origen legal, nunca carpa.",
                "VEDADOS junto al embalse (anexo VIII): el Ebro desde el puente del ferrocarril de Arroyo hasta la presa, y 50 m a cada lado del desagüe lateral de fondo (entiendo que es el río al pie de la presa: "
                "dentro del embalse no hay ningún puente de ferrocarril junto a Arroyo); las lagunas de Lanchares y de Proncio, y los ríos y arroyos que desembocan en el perímetro del embalse, "
                "que la orden delimita con los puentes de La Población y de Orzales, Monegro y Villasuso. Mi lectura: las colas que quedan por encima de esos puentes cuentan como río y están vedadas; confírmalo con los agentes.",
                "Es lo que he leído en la orden de 2026. La de 2027 suele salir en enero y puede cambiar fechas y cupos. No lo he contrastado con los agentes."]),
        dict(t="Pesca en la parte de Burgos (sureste: Arija, Herbosa, Cabañas de Virtus; el 37 %)",
             f="Ley 9/2013 de Pesca de Castilla y León, su Reglamento (Decreto 33/2017), Orden MAV/1570/2024 de normas de pesca y Orden FYM/161/2014 (declaración de aguas trucheras)",
             url=URL_JCYL,
             p=[
                "Licencia de pesca de Castilla y León (o la interautonómica). La de Cantabria no vale en esta parte, ni la de Castilla y León en la otra: el límite va por dentro del agua, de Arija hacia el noreste.",
                "AGUA NO TRUCHERA: la declaración de aguas trucheras de Castilla y León (Orden FYM/161/2014) deja fuera, con ese nombre, «las aguas del embalse de Arija». En las aguas no trucheras de acceso libre se pesca todos los días del año. "
                "No he podido abrir el visor de pesca de la Junta para ver el código del tramo ni si hay algún escenario o vedado dentro: míralo antes de ir.",
                "DESDE BARCO O PATO: en Castilla y León lo regula el artículo 53 de la Ley de Pesca, y en los embalses no trucheros que llevo mirados (Almendra, Ricobayo) el visor de la Junta lo da por permitido, con la navegación en regla. "
                "Para esta parte del embalse del Ebro no he podido confirmarlo: pregunta a la guardería de Burgos antes de pescar embarcado. Si se puede, es el único trozo del embalse donde vale: en cuanto cruzas a Cantabria, no.",
                "Horario: desde una hora antes de salir el sol hasta una hora después de ponerse (artículo 58 de la Ley). No hay pesca nocturna general.",
                "Dos cañas por persona como mucho (artículo 51 de la Ley).",
                "Cebos prohibidos: pez vivo, pez muerto, huevas y señuelos con pilas o luz (artículo 56 de la Ley y 36 del Reglamento). Cebar el agua solo se permite pescando sin muerte y con productos biodegradables (artículo 40 del Reglamento).",
                "Ojo con los plomos: el artículo 36.2 del Reglamento prohíbe los aparejos de señuelo artificial montados con plomada sobre el hilo y las plomadas de arrastre o de fondo. En el texto que he leído no lo limita a las aguas trucheras. "
                "Pregunta a la guardería antes de pescar a drop shot, carolina o plomo corrido.",
                "Black bass y carpa: solo se pueden soltar en las aguas que delimita la Orden FYM/339/2019, y no he comprobado si este embalse está en esa lista. Si no lo está, van como las demás exóticas.",
                "El resto de exóticas invasoras (lucio, lucioperca, alburno, perca sol, pez gato, siluro) no se pueden devolver vivas al agua; tampoco tienen talla ni cupo (artículo 2 de la Orden MAV/1570/2024).",
                "Peces de aquí: barbo, 24 cm de talla mínima; boga, bordallo, cacho y madrilla, 18 cm; tenca, 25 cm; gobio, 8 cm. Dos ejemplares por especie y día. Del 1 de mayo al 15 de julio el cupo de barbo, boga, bordallo, cacho y madrilla "
                "es cero: se sueltan todos (artículos 4 y 5 de la orden). Piscardo, en la cuenca del Ebro: 8 cm y dos ejemplares.",
                "Trucha: no he leído qué dice la orden para una trucha cogida en agua no truchera. Ante la duda, suéltala.",
                "Cangrejo rojo y cangrejo señal: del 1 de junio al 31 de diciembre, con retel; 20 reteles como mucho por pescador, en 100 m de orilla (artículo 39 del Reglamento).",
                "La Ley la he leído en su texto de 2013 (la Ley 4/2024 cambió después el artículo 39, sobre quién aprueba estas normas). Es lo que he leído en la norma; no lo he contrastado con los agentes ni con la guardería."]),
        dict(t="Lo que se sabe del sitio",
             f="Ficha de la presa en iAgua, parte diario de la Confederación del 2‑06‑2025, informe de la Confederación de 2013, boletín hidrológico del Ministerio, artículo de Marta Martínez Arnaiz "
               "(Boletín de la Institución Fernán González, nº 220, 2000), blog de Roberto Ruiz Robles en iAgua, EscapadaRural, mapa antiguo y fotos aéreas del IGN",
             url="https://core.ac.uk/download/61540568.pdf",
             p=[
                "LA PRESA es de gravedad, sobre el Ebro, en Arroyo (Las Rozas de Valdearroyo): 34 m de altura y 216 m de largo, con la coronación a la cota 840 y el cauce a la 814. La proyectó Manuel Lorenzo Pardo en 1913; "
                "las obras empezaron hacia 1917 y el embalse se inauguró el 6 de agosto de 1952. Recoge una cuenca de 466 km² (iAgua).",
                "EL VASO: más de 6.200 ha y unos 20 km de oeste a este. Ocupa el tramo del Ebro entre Horna y Arroyo y, sobre todo, la vega del Virga, que llegaba desde Corconte y se juntaba con el Nava en Arija (Martínez Arnaiz). "
                "Es llano y poco hondo: el 63 % es de Cantabria (Campoo de Yuso, Las Rozas de Valdearroyo y Campoo de Enmedio) y el 37 % de Burgos (Valle de Valdebezana sobre todo, y Arija y Alfoz de Santa Gadea).",
                "CAPACIDAD Y COTA, CON FUENTES QUE NO CASAN: 541 hm³ en el boletín del Ministerio y 540 en iAgua. El nivel máximo normal figura en la cota 839 (inventario de presas, iAgua e informe de la Confederación de 2013) "
                "y en la 838 en el artículo de Martínez Arnaiz. Con el parte de la Confederación del 2‑06‑2025, el relieve y las imágenes, el lleno de 541 hm³ sale hacia la 838,5, que es la que usa la app.",
                "LOS PUEBLOS, CON FUENTES QUE TAMPOCO CASAN: Martínez Arnaiz da por anegados del todo Medianedo, Quintanilla de Bustamante y La Magdalena, y en parte Villanueva de las Rozas, Quintanamanil y otros. "
                "El blog de iAgua cuenta cinco pueblos perdidos: Medianedo, La Magdalena y Quintanilla de Valdearroyo (en Las Rozas) y Quintanamanil y Quintanilla de Bustamante (en Campoo de Yuso). "
                "En el mapa de antes del embalse he situado Medianedo, La Magdalena, las dos Quintanillas y, además, el Llano viejo. El caserío de Quintanamanil que pinta ese mapa está donde el pueblo de ahora, fuera del agua. "
                "Quintanilla de Bustamante está tan arriba que el agua solo le llega con el embalse por encima del 79 %.",
                "ARIJA perdió dos puentes, casas y calles y quedó partida en dos barrios, el de Arriba y el de Abajo (Martínez Arnaiz). Su fábrica de vidrio, de Cristalería Española (1906), cerró en 1950 y se fue a Avilés. "
                "Hoy se saca arena del embalse junto al pueblo.",
                "EL PUENTE DE NOGUEROL unía Arija con La Población por encima del agua: unos 850 m y 25 ojos. Se hundió por el centro y después se voló; Martínez Arnaiz lo fecha a mediados de los años cuarenta "
                "y el blog de iAgua a finales de septiembre de 1952, seis semanas después de la inauguración. Quedan las pilas, en fila a lo largo de 780 m: es el mayor peligro del embalse para navegar (mira su marca).",
                "LA TORRE de la iglesia vieja de Villanueva de las Rozas, de finales del siglo XIX, es lo único que quedó en pie del templo: «la catedral de los peces». Está en la orilla sur, se llega por una pasarela de madera "
                "y se puede subir (EscapadaRural).",
                "QUÉ ASOMA AL BAJAR: por debajo del 48 %, las pilas más altas del puente de Noguerol; del 42 %, el solar del Llano viejo; del 34 %, el pie de la torre de Villanueva queda en seco; "
                "del 31 %, los restos de la playa de Arija. Medianedo y La Magdalena solo saldrían por debajo del 16 al 19 %, y eso no pasa desde 1995; Quintanilla de Valdearroyo, ni entonces. En el mapa van 16 marcas puestas a mano.",
                "NIVEL: la serie del boletín empieza en 1988. Lo más bajo, 63 hm³ (el 12 %) el 30 de octubre de 1990; lo más alto, 537 hm³ en mayo de 2005. En los últimos años: 131 hm³ en 2017, 132 en 2022 y 109 (el 20 %) en octubre de 2023. "
                "Desde 1997, la mitad de las semanas ha estado por encima de 347 hm³ (el 64 %). A 22 de diciembre de 2026 tenía 272 hm³, el 50 %."]),
    ]))
json.dump(F, open("/home/user/alta/dat/ebro/ficha.json", "w"), ensure_ascii=False, indent=1)
print("ficha escrita", sum(len(b["p"]) for b in F["normas"]["bloques"]), "párrafos")
