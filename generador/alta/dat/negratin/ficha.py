# Ficha del Negratín (normas, textos y foto de fondo). Escribe dat/negratin/ficha.json
import json
NAV = "navegación sin restricciones en el plan de cuenca (remo, vela y motor), con declaración responsable a la Confederación"
F = dict(
    nombre="Negratín", lugar="Freila (Granada)", donde="Granada", ca=["and"], ch="guadalquivir", nv=NAV, alt=638, presaR=0, rio="Guadiana Menor",
    boletin="boletín hidrológico semanal del Ministerio",
    foto=dict(capa="PNOA2022", anio=2022, cota=613.0, como="bajo"),
    antes=["f1956"],
    notas_fotos=dict(
        f1956="Vuelo americano de 1956 y 1957, de casi treinta años antes de la presa: el valle entero en seco, con el río, las vegas, el puente de la carretera de Pozo Alcón, "
              "los Baños de Zújar viejos y los cortijos. Es la foto que sale al vaciar el embalse del todo",
        f1975="Vuelo Interministerial (de 1973 a 1986), en blanco y negro. Aquí se voló con la presa en obras: se ven los caminos y las excavaciones de los dos estribos, y el valle todavía sin embalse",
        f1981="Vuelo Nacional (de 1981 a 1986), en blanco y negro, con la presa recién terminada y el embalse llenándose por primera vez: el agua hacia el 14 %, unos 33 m por debajo del lleno. "
              "Enseña en seco casi todo el fondo tal como era al empezar",
        f1997="Vuelo OLISTAT de 1997 y 1998, en blanco y negro, con el embalse hacia el 69 %",
        mapa="Mapa topográfico antiguo del IGN (primera edición a escala 1:50.000), de antes del embalse: el Guadalentín y el río que llega del este, las carreteras viejas con sus kilómetros, "
             "el puente, los Baños de Zújar, las cuevas de Las Juntas y los cortijos. Ojo: en este embalse el mapa se va hasta unos 100 m respecto a las fotos"),
    nota_fondo="Varias cosas propias de este embalse. NUNCA SE HA LLENADO: desde 1988 el boletín no pasa de 486 hm³ (el 85 %, en mayo de 1998), así que la franja de arriba, unos 4 m, "
               "no consta que haya estado nunca bajo el agua y su relieve es el del láser tal cual. "
               "QUÉ ESTÁ MEDIDO: el vuelo láser del IGN pilló el embalse con el agua a dos alturas distintas según la zona (casi toda hacia la cota 632 y un trozo hacia la 614), y por eso hay 1.188 ha de fondo medidas con láser, "
               "la mitad del embalse lleno. Otras 639 ha están medidas con 345 imágenes de satélite (301 de Landsat desde 1988 y 44 de Sentinel‑2 desde 2016). "
               "Las 523 ha que quedan son estimadas y van rayadas: lo más hondo, que no se ha visto nunca en seco (el mínimo del boletín son 16 hm³, a finales de agosto de 1995), "
               "y 141 ha que solo vio secas una imagen, la del 11 de septiembre de 1995; de esas se sabe entre qué dos niveles están (17 y 37 hm³), no la cota de cada punto. "
               "COTAS: la tabla oficial de cota y volumen no la he encontrado publicada. La curva del mapa sale de medir sobre el láser la orilla de 165 imágenes. "
               "Como comprobación, el 31‑12‑2026 la Confederación daba en su SAIH 331,8 hm³ con el agua a la cota 625,79, y el mapa guarda ese volumen a 625,99 m del relieve del IGN: "
               "de ahí sale que las cotas oficiales van unos 20 cm por debajo de las alturas del IGN, con un margen de unos 30 cm (la coronación de la presa, medida en el relieve, pediría el desfase al revés). "
               "Con ese desfase, los 571 hm³ caen en la cota oficial 637,9, unos 40 cm por encima del nivel máximo normal (637,5): cerca del lleno, donde no hay imágenes con que atarla, "
               "la curva del mapa y la tabla oficial se apartan en torno al 1,5 %. "
               "SUPERFICIE a embalse lleno: 2.350 ha en el mapa; el inventario de presas da 2.170 y el plan hidrológico 2.290. "
               "LODOS: el embalse está entre barrancos de arcilla que sueltan mucha tierra. Lo medido con imágenes de los años ochenta y noventa puede haber subido desde entonces, sobre todo en las colas; no lo he medido.",
    zonas=dict(boton="Zonas sin navegar", leyenda=[], ficha={}),
    normas=dict(rev="02-01-2027", motor=None, hoy=NAV, bloques=[
        dict(t="Navegación: Confederación Hidrográfica del Guadalquivir",
             f="Plan Hidrológico del Guadalquivir 2022‑2027 (Real Decreto 35/2023, BOE‑A‑2023‑3511): artículos 13 y 59 y apéndice 16 de su normativa",
             url="https://www.boe.es/buscar/act.php?id=BOE-A-2023-3511",
             p=[
                "SIN RESTRICCIONES. En la tabla de embalses del plan (apéndice 16), el Negratín figura como «Sin restricciones»: no está entre los confinados ni entre los de navegación no autorizada, "
                "y la tabla no le limita el tipo de embarcación ni el motor.",
                "DECLARACIÓN RESPONSABLE: como en toda la cuenca, antes de navegar hay que presentarla en la Confederación (Ley de Aguas, artículo 51). El artículo 13 del plan dice que está en la web "
                "de la Confederación y que lleva un protocolo de limpieza de la embarcación. Mira allí el plazo y las condiciones.",
                "MOTOR: la tabla no pone aquí límite de motor. No he leído un límite de velocidad ni de distancia a la orilla para este embalse; si lo hay, estará en las condiciones de la declaración responsable.",
                "MEJILLÓN CEBRA: el Negratín no lleva confinamiento en el plan ni está en la lista andaluza de embalses con mejillón cebra. Aun así la limpieza es obligatoria, "
                "y una embarcación confinada en otro embalse (Iznájar, La Breña II, Los Bermejales…) no puede venir aquí (artículo 59.4).",
                "PATO (float tube): no he leído si la Confederación lo cuenta como embarcación para la declaración responsable; pregúntalo. La orden de pesca andaluza sí pide registrarlo (mira el bloque de pesca).",
                "PRESA: no he encontrado una distancia fijada para este embalse; por eso no pinto círculo rojo. Lo prudente es no acercarse a la presa, al aliviadero ni a las tomas. "
                "La toma del trasvase Negratín‑Almanzora no la he localizado.",
                "La Confederación puede cambiar esta clasificación o prohibir la navegación por resolución motivada (artículo 13.1). No he encontrado ninguna posterior para el Negratín: "
                "mira la página de navegación de la Confederación antes de ir."]),
        dict(t="Pesca: Andalucía",
             f="Orden de 13‑01‑2023 (BOJA nº 15, de 24‑01‑2023): articulado y anexos I a V. Resolución de 19‑12‑2019 con las áreas de black bass y lucio (BOJA nº 7, de 13‑01‑2020)",
             url="https://www.juntadeandalucia.es/boja/2023/15/BOJA23-015-00027-1274-01_00276351.pdf",
             p=[
                "SIN TRAMOS NI ZONAS PROPIAS: el Negratín no está entre los embalses con mejillón cebra (anexo V.1), ni es refugio de pesca (anexo IV) ni coto (anexos I y II). "
                "Valen la licencia de Andalucía y las normas generales de la orden.",
                "OJO CON LA SONDA: el artículo 10.5 prohíbe cualquier aparato de localización, sonar o buscador de peces instalado en la embarcación o en el pato. Con la Garmin encendida pescando te pueden denunciar.",
                "Barco de más de 2,5 m y también patos, kayaks y similares: hay que inscribirlos en el Registro Andaluz de Caza y Pesca, con número NIRA y tasa anual (art. 10.3). "
                "Para pescar embarcado hace falta además tener en regla la navegación con la Confederación.",
                "Prohibido usar peces como cebo, vivos o muertos (art. 9.4). Dos cañas como mucho, separadas 10 m como máximo.",
                "Black bass: el Negratín está en la lista de Granada de la resolución de 2019. Lucio: no está en la lista.",
                "Barbo y boga: solo captura y suelta. Barbo del 1 de julio al 25 de febrero; boga del 1 de mayo al 31 de enero. Cacho y tenca, prohibidos.",
                "BARBO EN COMPETICIÓN: el anexo V.3 nombra el Negratín, con Colomera y Cubillas, como embalse donde en las competiciones oficiales se puede retener el barbo en rejones "
                "durante su veda (artículo 13.6). Fuera de competición no cambia nada.",
                "RÍOS TRUCHEROS ARRIBA: según el anexo III, el Castril y el Guardal (Granada) y el Guadalentín (Jaén) son aguas trucheras hasta su desembocadura en el embalse. "
                "El embalse no lo es, pero en las colas, donde ya corre el río, cambian las vedas, los cebos y las tallas: no pesques río arriba sin mirarlas.",
                "HORARIO: desde una hora antes de salir el sol hasta una hora después de ponerse.",
                "Es lo que he leído en la norma; no lo he contrastado con los agentes ni con la guardería."]),
        dict(t="Lo que se sabe del sitio",
             f="Fichas de la presa en iAgua y en Megaconstrucciones, SAIH de la Confederación, Plan Hidrológico del Guadalquivir, plano de los Baños de Zújar de la Fundación Arquia, "
               "anuncios del BOE de marzo de 2026, mapa antiguo y fotos aéreas del IGN",
             url="https://www.iagua.es/data/infraestructuras/presas/negratin",
             p=[
                "LA PRESA, sobre el Guadiana Menor, es mixta: de gravedad y de materiales sueltos con pantalla asfáltica, porque el estribo izquierdo no admitía hormigón (Megaconstrucciones). "
                "Tiene 439 m de coronación, con la coronación a la cota 643 y el cauce a la 575,5: unos 67 m sobre el río (iAgua da 75 m de altura, que no casa; puede que sea desde los cimientos). "
                "Lleva aliviadero de compuertas y desagües de fondo. Se inauguró el 31 de diciembre de 1984, recoge una cuenca de 3.870 km² y sirve para riego, electricidad y regulación. "
                "De aquí sale el trasvase Negratín‑Almanzora, hacia Almería.",
                "FORMA: la presa está en el suroeste. El cuerpo del embalse sube unos 11 km hacia el nordeste hasta Las Juntas, donde se unían el Guadalentín, que llega del norte (de La Bolera), "
                "y el río que llega del este por los Baños de Zújar, que la orden de pesca llama Guardal y el plan hidrológico, ya Guadiana Menor. "
                "Megaconstrucciones da como términos ribereños Freila, Zújar, Baza, Benamaurel, Cortes de Baza, Cuevas del Campo y Guadix.",
                "CAPACIDAD: el boletín del Ministerio dio 546 hm³ hasta 2003, 567 hasta octubre de 2022 y 571 desde entonces; iAgua y otras páginas siguen con 567. Aquí va la de hoy, 571.",
                "NIVEL: desde 1988, lo más alto fueron 486 hm³ (el 85 %) en mayo de 1998 y lo más bajo 16 hm³ (el 3 %) a finales de agosto de 1995; hasta 1996 no pasó de 144 hm³. "
                "Desde 2000 el máximo son 465 hm³ (abril de 2010) y los mínimos, 101 en octubre de 2022, 109 en 2023 y 119 en 2024. En 2026 se ha recuperado: de 144 hm³ en enero a 373 a finales de mayo, "
                "y 328 (el 57 %) a 22 de diciembre.",
                "OJO A RAS DE AGUA CON EL PUENTE VIEJO, en la cola, algo más de medio kilómetro por debajo de Las Juntas: era el puente de la carretera de Zújar a Pozo Alcón, de unos 90 m. "
                "No sé si se voló. Las imágenes de satélite enseñan que queda algo que levanta unos 2 m del fondo, con lo más alto hacia la cota 610. "
                "Con el embalse entre el 22 y el 25 % queda a ras de agua o con menos de metro y medio encima, cruzado en mitad del paso. Desde 1997 el embalse ha estado así de bajo o más 80 semanas; la última, en diciembre de 2025.",
                "LOS BAÑOS DE ZÚJAR: el balneario viejo quedó bajo el agua en 1985 (plano de la Fundación Arquia) y el de ahora está en la ladera, al pie del Jabalcón. "
                "El manantial sigue brotando abajo: con el embalse por debajo del 37 % asoma, en el sitio del balneario viejo, una poza termal de unos 45 m, con un camino que baja desde la orilla "
                "(se ve en las fotos aéreas de 2019 y 2022). Megaconstrucciones habla de termas romanas que emergen al bajar el agua; en las fotos yo solo distingo la poza.",
                "LO QUE SE LLEVÓ EL EMBALSE: vegas y cortijos, no pueblos. En el mapa van 17 marcas: el puente, los Baños, las casas del cruce de carreteras y 14 cortijos "
                "(Marul, Seco, de la Gala, del Barco, de la Cifra, Casa Cueva, Casa de la Barca, Las Tiesas, del Contador, La Canaleja, Cuesta Huerga…), más las dos carreteras viejas. "
                "Ocho cortijos están puestos sobre la foto aérea de 1956 y seis con la posición del mapa antiguo, que aquí se va hasta unos 100 m. "
                "De ninguno sé qué queda: en casas de mampostería y tapial lo normal son cimientos y piedra suelta.",
                "QUÉ SITIOS QUEDAN EN SECO AL BAJAR: por debajo del 42 %, los de Casa Cueva y el cortijo de la Cifra; del 37 %, la poza de los Baños; del 30 %, las casas del cruce de carreteras; del 27 %, el cortijo del Contador; "
                "del 24 %, Marul y Las Tiesas; del 22 %, el puente viejo; del 16 %, el cortijo Seco. Desde 2000 el embalse no ha bajado del 18 % (octubre de 2022).",
                "LAS JUNTAS: la aldea de cuevas de Las Juntas no está hundida, aunque alguna página dice que desapareció. Queda en la ladera, por encima de donde ha llegado el agua; "
                "solo sus cuevas más bajas, hacia la cota 635, se mojarían con el embalse casi lleno.",
                "ORILLAS: en la orilla sur, en Freila, están la playa de Freila y el Cortijo del Cura, un restaurante que es de la Confederación y que sacó a concesión en marzo de 2026 (no sé si está abierto). "
                "En la orilla norte, por Cuevas del Campo, están el Club Náutico El Negratín, de piragüismo y vela (Wikipedia), y un bar restaurante de la Confederación que también salió a concesión en marzo de 2026; "
                "puede que sean el mismo sitio. La playa la sitúo por mapas colaborativos. "
                "No he repasado qué rampas hay ni con qué nivel llegan al agua.",
                "LO QUE NO HE ENCONTRADO: la tabla oficial de cota y volumen, una distancia de seguridad a la presa, si el puente viejo se voló y dónde está la toma del trasvase."]),
    ]))
json.dump(F, open("/home/user/alta/dat/negratin/ficha.json", "w"), ensure_ascii=False, indent=1)
print("ficha escrita", sum(len(b["p"]) for b in F["normas"]["bloques"]), "párrafos")
