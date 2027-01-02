# Ficha de Iznájar (normas, textos y foto de fondo). Escribe dat/iznajar/ficha.json
import json
NAV = "navegación confinada por el mejillón cebra: remo, pedal, vela y motor eléctrico; pesca solo en siete tramos"
F = dict(
    nombre="Iznájar", lugar="Iznájar (Córdoba)", donde="Córdoba, Granada y Málaga", ca=["and"], ch="guadalquivir", nv=NAV, alt=421, presaR=0, rio="Genil",
    boletin="boletín hidrológico semanal del Ministerio",
    foto=dict(capa="PNOA2022", anio=2022, cota=377.25, como="muy bajo"),
    antes=["f1956"],
    notas_fotos=dict(
        f1956="Vuelo americano de 1956 y 1957, de antes de la presa (las obras empezaron en 1959): el valle del Genil entero, con la carretera vieja de Rute, el puente del Molinillo, "
              "la calle que bajaba del pueblo al río, el Ventorrillo de la Laguna y los cortijos. Es la foto que sale al vaciar el embalse del todo",
        f1975="Vuelo Interministerial (de 1973 a 1986), en blanco y negro, con el embalse hacia el 60 %",
        f1981="Vuelo Nacional (de 1981 a 1986), en blanco y negro, con el embalse hacia el 21 %: mucho fondo en seco",
        f1997="Vuelo OLISTAT de 1997 y 1998, en blanco y negro, con el embalse hacia el 76 %",
        mapa="Mapa topográfico antiguo del IGN (primera edición a escala 1:50.000), de antes del embalse: el Genil y el río de la Hoz, la carretera vieja de Rute con sus kilómetros, "
             "los caseríos, la Ermita del Pamplinar y el Ventorrillo de la Laguna"),
    nota_fondo="Varias cosas propias de este embalse. La capacidad oficial bajó de 981 a 920 hm³ en octubre de 2022, con el mismo nivel de lleno: la Confederación rebajó su tabla por los lodos que ha ido dejando el Genil "
               "(unos 61 hm³ desde 1969). Los volúmenes del boletín anteriores a ese cambio están pasados a la tabla de ahora, midiendo sobre el láser la cota del agua de 117 imágenes de 2015 a 2022, "
               "para que un mismo volumen sea siempre la misma altura de agua. La tabla oficial de cota y volumen no la he encontrado publicada; como comprobación, el 31‑12‑2026 la Confederación daba en su SAIH "
               "720,5 hm³ con el agua a la cota 412,42, y el mapa guarda 717 hm³ a esa cota. La superficie a embalse lleno del mapa (2.485 ha) casa con la oficial (2.522 ha). "
               "La cota oficial de lleno (421,00) cae a 421,15 m en el relieve del IGN: el desfase entre las dos escalas es de 15 cm. "
               "El relieve del IGN traía aquí dos defectos que se han quitado: manchas planas a la cota nominal del embalse (289 ha) en sitios que el día del vuelo estaban bajo el agua, "
               "y 616 agujas falsas de hasta 40 m de alto (5,9 ha) en lo que estaba en seco. "
               "Las imágenes con menos agua que hay son de la sequía de 1989 a 1995, con el embalse en la cota 354: por debajo de esa cota el fondo no se ha visto nunca en seco, es estimado y va rayado; "
               "y en lo que sí se vio entonces, los lodos de estos años pueden haber subido el fondo.",
    zonas=dict(boton="Zonas sin pescar", leyenda=[["#6e46be", "Sin pescar: fuera de los siete tramos que autoriza la orden de pesca"]],
               ficha={"2": "<p><b>Aquí no se puede pescar.</b> Por el siluro, la orden de pesca de Andalucía (13‑01‑2023, anexo V.2) solo deja pescar en Iznájar en siete tramos de orilla y, desde embarcación, "
                           "a menos de 150 m de esa orilla. Lo morado es el agua que no queda frente a ninguno de esos tramos (frente a un tramo, más allá de los 150 m tampoco se pesca, aunque no vaya en morado). "
                           "Los he pasado yo al mapa con las coordenadas de la orden: pueden no coincidir al metro. Navegar por aquí sí se puede.</p>"}),
    normas=dict(rev="02-01-2027", motor=None, hoy=NAV, bloques=[
        dict(t="Navegación: Confederación Hidrográfica del Guadalquivir",
             f="Plan Hidrológico del Guadalquivir 2022‑2027 (Real Decreto 35/2023, BOE‑A‑2023‑3511): artículos 13 y 59 y apéndice 16 de su normativa",
             url="https://www.boe.es/buscar/act.php?id=BOE-A-2023-3511",
             p=[
                "NAVEGACIÓN CONFINADA. En la tabla de embalses del plan (apéndice 16), Iznájar figura así: «Confinada. Remo, pala, pedal, vela, motor eléctrico o motor de explosión para servicio público». "
                "Confinada quiere decir que la embarcación solo puede navegar en el embalse para el que se autoriza (artículo 59.4): la que entra en Iznájar no puede usarse en otra agua.",
                "MOTOR: la tabla solo admite el motor de explosión «para servicio público», y una nota al pie lo admite también para el mantenimiento de la presa y el salvamento. "
                "Mi lectura es que un particular solo puede llevar motor eléctrico. No lo he visto dicho con esas palabras: confírmalo con la Confederación antes de echar un barco con motor de gasolina.",
                "MEJILLÓN CEBRA: la Junta de Andalucía confirmó que lo había en Iznájar en agosto de 2012, y el plan clasifica el embalse como confinado. Limpia y seca la embarcación y todo el equipo al salir.",
                "Hace falta declaración responsable presentada antes en la Confederación para cualquier embarcación, con el protocolo de limpieza que publica en su web (artículo 13).",
                "PATO (float tube): no he leído si la Confederación lo cuenta como embarcación para la declaración; pregúntalo. Para pescar da igual, porque la orden andaluza lo prohíbe en este embalse (mira el bloque de pesca).",
                "La Confederación puede cambiar esta clasificación por resolución. No he encontrado ninguna posterior para Iznájar: mira la página de navegación de la Confederación antes de ir.",
                "No he encontrado una distancia a la presa fijada para este embalse; por eso no pinto círculo rojo. Lo prudente es no acercarse."]),
        dict(t="Pesca: Andalucía",
             f="Orden de 13‑01‑2023 (BOJA nº 15, de 24‑01‑2023): articulado y anexo V, apartados 1 (embalses con mejillón cebra) y 2 (Iznájar, por el siluro). "
               "Resolución de 19‑12‑2019 con las áreas de black bass y lucio (BOJA nº 7, de 13‑01‑2020)",
             url="https://www.juntadeandalucia.es/boja/2023/15/BOJA23-015-00027-1274-01_00276351.pdf",
             p=[
                "SOLO SE PESCA EN SIETE TRAMOS. Por el siluro, el anexo V.2 solo deja la pesca libre desde las orillas habilitadas y, desde embarcación confinada, hasta 150 m aguas adentro frente a ellas. "
                "En el mapa va en morado el agua donde NO se puede pescar; en Capas, «Zonas de pesca y rampas» pone una marca en cada tramo. "
                "Ojo: lo que queda sin morado tampoco es todo pescable. Frente a cada tramo solo vale la franja de 150 m desde la orilla; más adentro no se puede pescar aunque el mapa no lo pinte.",
                "LOS TRAMOS: 1, junto a la presa por la orilla norte, desde la rampa del embarcadero de la Confederación hasta el arroyo de Los Marchantes. 2, desde la entrada del camino CP‑3 hasta el arroyo de la Celada: "
                "el brazo del río de la Hoz y la orilla que le sigue. 3, desde la playa de Valdearenas hasta el cerro de Las Sauzadillas: orilla norte, con el brazo del arroyo de Priego. "
                "4, en Fuentes de Cesna (Granada), hasta el arroyo del Molino. 5, en Zagra (Granada), entre las desembocaduras del río Pesquera y del Genil. 6, por la orilla sur, hasta la entrada del arroyo de El Cerezo. "
                "7, por la orilla sur, desde el pico de la Cruz hasta el helipuerto de la presa. Los tramos 4 y 5 se cierran cuando el embalse baja del 65 %.",
                "Los he pasado al mapa con las coordenadas que da la orden para el principio y el final de cada tramo, siguiendo la orilla entre los dos puntos: pueden no coincidir al metro. "
                "La orden no dice desde qué línea se miden los 150 m. Entiendo que es desde la orilla de cada día, que con el embalse bajo se mete hacia dentro. Ante la duda, pregunta a los agentes.",
                "PATO Y REJÓN: prohibidos en este embalse, salvo en entrenamientos y competiciones oficiales en las zonas autorizadas. Aquí no puedes pescar desde el pato.",
                "EMBARCACIÓN: solo con la autorización de navegación de la Confederación (confinada). Prohibido meterse en el agua para pescar.",
                "SILURO: todo el que se saque se sacrifica. Las demás especies exóticas que se pesquen tampoco se devuelven al agua.",
                "APAREJOS (anexo V.2): sedal de 0,25 mm como mucho, sin bajos de acero, kevlar ni trenzados. Cebos: solo vegetales, masilla o asticot. Prohibidos la lombriz y cualquier cebo animal, el cebado, "
                "los pellets y los boilies (salvo en competición), y también las cucharillas, los vinilos tipo shad y los peces articulados.",
                "MEJILLÓN CEBRA (anexo V.1): hay que desinfectar con agua y lejía todo lo que toque el agua, antes y después de pescar.",
                "HORARIO: el anexo de Iznájar dice de la salida a la puesta del sol; la norma general andaluza da una hora antes y una después. Quédate con lo más estricto.",
                "OJO CON LA SONDA: el artículo 10.5 prohíbe cualquier aparato de localización, sonar o buscador de peces instalado en la embarcación o en el pato. Con la Garmin encendida pescando te pueden denunciar.",
                "Barco de más de 2,5 m y también patos, kayaks y similares: hay que inscribirlos en el Registro Andaluz de Caza y Pesca, con número NIRA y tasa anual (art. 10.3).",
                "Prohibido usar peces como cebo, vivos o muertos (art. 9.4). Dos cañas como mucho, separadas 10 m como máximo.",
                "Black bass: Iznájar está en la lista de Córdoba de la resolución, «con los condicionantes» de estas normas. Lucio: no está en la lista.",
                "Barbo y boga: solo captura y suelta. Barbo del 1 de julio al 25 de febrero; boga del 1 de mayo al 31 de enero. Cacho y tenca, prohibidos.",
                "No figura como refugio de pesca.",
                "Es lo que he leído en la norma; no lo he contrastado con los agentes ni con la guardería."]),
        dict(t="Lo que se sabe del sitio",
             f="Ficha de la presa en iAgua, SAIH de la Confederación, revista del Centro de Estudios Históricos de Granada y su Reino, estudio «Patrimonio sumergido» de la revista Antiquitas (2022), "
               "artículo de Arcángel Bedmar sobre El Remolino (2007), guías de la zona, mapa antiguo y fotos aéreas del IGN",
             url="https://www.iagua.es/data/infraestructuras/presas/iznajar",
             p=[
                "LA PRESA es de gravedad, sobre el Genil: 121,6 m de altura desde los cimientos (unos 100 sobre el cauce) y 407 m de largo, con la coronación a la cota 426 y el cauce a la 325. "
                "Tiene aliviadero con compuertas (6.553 m³/s) y desagüe de 432 m³/s. Es del Estado, la lleva la Confederación y sirve para abastecimiento, riego y electricidad. "
                "La proyectó G. Bravo Guillén y recoge una cuenca de 5.000 km² (iAgua).",
                "HISTORIA: anteproyecto de 1951 y concurso de 1955; las obras van de 1959 a 1969, empezó a embalsar en 1966 y se inauguró el 3 de junio de 1969. Según la revista del Centro de Estudios Históricos "
                "de Granada, el agua subió en 1968 con vecinos todavía en sus casas. Es el mayor embalse de Andalucía: unos 32 km de largo y 100 km de orilla entre Córdoba, Granada y Málaga. "
                "Las guías cuentan que el municipio de Iznájar tenía unos 12.000 habitantes antes del embalse y menos de la mitad después.",
                "CAPACIDAD, CON FUENTES QUE NO CASAN: el boletín del Ministerio da 920 hm³ desde octubre de 2022 y daba 981 antes; iAgua da 981 en una tabla y 1.067 en la ficha de la presa; "
                "las páginas de turismo suelen decir 950. Aquí va la de la Confederación de hoy, 920.",
                "OJO A RAS DE AGUA CON EL PUENTE DEL MOLINILLO, en el brazo del arroyo de Priego, al norte del pueblo: es el puente de piedra de la carretera vieja de Rute, de unos 80 m, y sigue entero, "
                "con el tablero hacia la cota 410,3. Con el embalse entre el 69 y el 78 % queda a ras de agua o con menos de 2 m encima, atravesado de orilla a orilla; por debajo del 73 % asoma. "
                "Unos 140 m al norte hay otro puente pequeño de la misma carretera, más o menos a la misma cota.",
                "LO QUE SE LLEVÓ EL EMBALSE: la revista del Centro de Estudios Históricos de Granada nombra los barrios y aldeas de El Puente, El Barrio, Las Canteras, El Remolino, La Realenga, El Chaparral Bajo "
                "y San José, y tres puentes del Genil (el de Hierro, el de la señora Emilia y el del Agua) sin decir dónde estaban; las guías añaden Las Huertas de la Granja. "
                "En el mapa van 68 marcas: lo que se reconoce en las fotos de 1956, 2008 y 2022, los sitios con nombre del mapa antiguo y el resto de sus edificios, por caseríos.",
                "EL REMOLINO, la aldea más nombrada, tenía fábrica de electricidad con su presa (Bedmar) y quedaba en la carretera vieja de Rute. El mapa antiguo no rotula su nombre. "
                "Creo que es el caserío del kilómetro 6 de esa carretera, junto al río de la Hoz, que el mapa dibuja con una fila de casas y dos fábricas: es deducción mía, no lo he visto confirmado. "
                "El otro candidato es el caserío de la boca del río de la Hoz, que también tiene una fábrica junto al río.",
                "QUÉ ASOMA AL BAJAR: por debajo del 35 %, las ruinas del cortijo de Chaparral Bajo; del 30 %, una construcción que sigue en pie en la calle que bajaba del pueblo al Genil "
                "y un cortijo en ruinas de la orilla sur; del 25 %, las ruinas del caserío del kilómetro 6 y las de un cortijo grande con fábrica junto al Pamplinar; "
                "del 20 %, los muros del Ventorrillo de la Laguna. Desde 2000 el embalse ha bajado dos veces al 12 % (septiembre de 2008 y octubre de 2022).",
                "LO QUE NO HE LOCALIZADO: las guías hablan de la chimenea de una fábrica de aceite (la del Conde de la Revilla), de la de una orujera junto al Puente de Hierro y de una torre de la luz "
                "que asoman con el embalse bajo. No las he encontrado en las fotos, así que no van en el mapa.",
                "YACIMIENTOS: las orillas de la parte de Granada tienen yacimientos arqueológicos catalogados que quedan al aire con el embalse bajo (Antiquitas, 2022). "
                "No van en el mapa a propósito: están protegidos y no se puede tocar ni recoger nada.",
                "NIVEL: desde 1988, lo más bajo fue el 2 % en julio de 1995 (51 hm³ de la tabla de entonces, unos 16 de la de ahora) y lo más alto el lleno de mayo de 2013; se mantuvo por encima de 900 hm³ "
                "hasta junio de 2014. Después vino una década baja, con mínimos de 114 hm³ en 2022 y 139 en 2023, y en 2026 se ha recuperado: de 218 hm³ en enero a 813 en mayo, y 720 (el 78 %) a 31 de diciembre.",
                "ORILLAS: la orden de pesca nombra la rampa del embarcadero de la Confederación, junto a la presa por la orilla norte, y la playa de Valdearenas, en la orilla norte, a unos 3 km al oeste del pueblo. "
                "No he repasado qué rampas están abiertas al público ni con qué nivel llegan al agua."]),
    ]))
json.dump(F, open("/home/user/alta/dat/iznajar/ficha.json", "w"), ensure_ascii=False, indent=1)
print("ficha escrita", sum(len(b["p"]) for b in F["normas"]["bloques"]), "párrafos")
