# Ficha de Alarcón (normas, textos y foto de fondo). Escribe dat/alarcon/ficha.json
import json
NAV = "remo, vela y motor limpio, con la embarcación confinada por el mejillón cebra; a más de 250 m de la presa"
F = dict(
    nombre="Alarcón", lugar="Alarcón (Cuenca)", donde="Cuenca", ca=["clm"], ch="jucar", nv=NAV, alt=806, presaR=250, rio="Júcar",
    boletin="boletín hidrológico semanal del Ministerio",
    foto=dict(capa="PNOA2006", anio=2006, cota=775.75, como="muy bajo"),
    antes=[None],
    notas_fotos=dict(
        f1956="Vuelo americano de 1956 y 1957. El embalse ya existía y la foto lo pilló a medio llenar, en la cota 788,8 (hacia el 28 %): por encima de ese nivel se ve cómo estaba entonces lo que hoy cubre el agua, "
              "con la carretera vieja de Madrid a Valencia, la fábrica de harinas de Valverde y las casas de los molinos. No hay vuelo anterior, así que del valle sin agua no existe foto aérea",
        f1997="Vuelo OLISTAT de 1997 y 1998, en blanco y negro, con el embalse hacia el 63 %",
        mapa="Mapa topográfico antiguo del IGN (primera edición a escala 1:50.000), de antes del embalse: el Júcar y el Gritos con sus molinos, el pueblo de Gascas, las ermitas y la carretera vieja de Madrid a Valencia; "
             "la presa ya sale dibujada, como «Muro»"),
    nota_fondo="Dos comprobaciones más de este embalse. La coronación de la presa, que está a la cota oficial 814, sale a 813,0 m en el relieve del IGN en los dos estribos: casa con el desfase de 1,1 m entre las dos escalas. "
               "Y la superficie oficial a embalse lleno (6.840 ha) es un 7 % menor que la que encierra el contorno de lleno sobre el relieve (7.351 ha), lo mismo que le pasa al volumen: "
               "la tabla de la presa se queda corta frente al láser, y no he encontrado publicada esa tabla para compararla cota a cota.",
    zonas=dict(boton="Zonas sin navegar", leyenda=[], ficha={}),
    normas=dict(rev="02-01-2027", motor=None, hoy=NAV, bloques=[
        dict(t="Navegación: Confederación Hidrográfica del Júcar",
             f="Resolución de la Presidencia de la Confederación de 30 de octubre de 2026 sobre navegación, su anexo I de prohibiciones y limitaciones (Alarcón, código C) y el impreso de declaración responsable de 2026",
             url="https://www.chj.es/es-es/ciudadano/tramitesysolicitudes/Documents/Resoluci%c3%b3nNAVEGACI%c3%93N_CHJ30octubre2026.pdf",
             p=[
                "ALARCÓN ES ZONA DE MEJILLÓN CEBRA (zona A, la del mejillón adulto; código C del anexo): solo se navega con la embarcación CONFINADA. En la declaración se elige una sola zona y, mientras dure, "
                "la embarcación no puede usarse fuera de ella. La zona A junta Alarcón con Tous, Forata, Sichar y Alcora y varios tramos del Júcar, el Magro y el Mijares.",
                "Para pasar después a aguas de zona libre (Contreras, Benagéber, Bellús…) hay que esperar a que acabe el periodo declarado, limpiar y desinfectar la embarcación como manda el anexo V "
                "(agua caliente a presión, a 60 °C y 160 bar, con cloro) y presentar al menos dos fotos con fecha de esa limpieza en las que se vea la matrícula.",
                "La matrícula va con fondo rojo (en zona libre es blanco). Las tablas de paddle surf y de kitesurf no llevan matrícula, pero sí necesitan declaración.",
                "Prohibido acercarse a menos de 250 m de la presa: es el círculo rojo del mapa.",
                "DECLARACIÓN RESPONSABLE para cualquier embarcación a vela, remo o motor, sea cual sea su eslora. Se presenta en la Confederación al menos 15 días antes de empezar (un mes si va en papel) y vale "
                "de un mes a un año, lo que se pida; se paga un canon proporcional a los meses. Pescar desde la orilla no la necesita.",
                "PATO (float tube): aquí sí cuenta como embarcación para navegar. La resolución nombra los «patos» entre lo que necesita declaración y el impreso los trae como una clase más (remo, vela, motor y pato), "
                "así que el pato también queda confinado a la zona A.",
                "MOTOR: desde el 31‑12‑2026 está prohibido en toda la cuenca el motor de explosión convencional. Valen el eléctrico y los que la norma llama «ecológicos»: cuatro tiempos, o dos tiempos de inyección, "
                "que cumplan la norma EPA o las directivas europeas 2013/53 o 94/25 según su año de fabricación. Un fueraborda moderno de cuatro tiempos normalmente entra; lleva los papeles, porque hay que poder justificarlo.",
                "Solo de día, entre la salida y la puesta del sol. Velocidad máxima de 16 nudos (30 km/h). Hay que llevar al menos un remo por si falla el motor. Seguro de daños a terceros para las de motor y las de vela "
                "de más de 4 m, y el título que pida la embarcación.",
                "Motos de agua, esquí acuático y carreras de velocidad a motor: prohibidos en toda la cuenca.",
                "Al salir del agua hay que revisar, limpiar y secar la embarcación y todo lo que se haya mojado.",
                "La norma es reciente: esta resolución sustituye a las de 2005, 2006, 2011, 2014 y 2021. Es lo que he leído en ella y en su impreso; confírmalo al presentar la declaración."]),
        dict(t="Pesca: Castilla‑La Mancha",
             f="Orden 20/2026 de vedas de pesca (DOCM 12‑02‑2026) y folleto de pesca de 2026 de la Junta",
             url="https://www.jccm.es/index.php/servicios/tablon-de-anuncios/descarga/31980/36340",
             p=[
                "Todo el embalse es de Cuenca: licencia de Castilla‑La Mancha.",
                "NORMA PROPIA DE ALARCÓN (artículo 7, Cuenca): prohibido usar como cebo el pez vivo y el pez muerto, los peces artificiales de más de 10 cm y las masas con huevo tipo pellets o boilies; "
                "prohibidos los atractores sonoros («clonks») y cualquier cebado del agua que no sea de origen vegetal.",
                "Lucio, black bass, lucioperca y carpa: autorizados (el anexo III nombra el embalse de Alarcón). Alburno: su tramo autorizado del Júcar empieza en la presa de Las Grajas, aguas arriba; "
                "la orden no nombra el embalse, y entiendo que queda dentro, pero no lo he comprobado.",
                "Siluro: no figura en ningún sitio autorizado. Cangrejo rojo: en el Júcar de Cuenca solo está autorizado desde El Picazo hacia abajo, no en el embalse.",
                "Especies exóticas (artículo 5.3): solo se pescan en las zonas del anexo III, y tenerlas o llevarlas, siempre muertas. Si sacas una fuera de sus zonas autorizadas, hay que sacrificarla: no se devuelve al agua.",
                "Barbos: Alarcón queda fuera de la pesca sin muerte que obliga en el resto de Cuenca. El folleto de la Junta resume un cupo de 6 barbos para Alarcón, Contreras y Buendía, pero la orden solo lo fija "
                "para el tramo de Buendía: tómalo como dudoso. Talla mínima, 18 cm el barbo y 10 cm la boga.",
                "PATO: para la pesca, la orden no cuenta como embarcación los «patos» (flotadores individuales sin propulsión, artículo 2). Para navegar, la Confederación sí les pide declaración (mira el bloque de arriba).",
                "No aparece como vedado, refugio de pesca ni coto.",
                "No he leído en la orden el horario, el número de cañas ni si se puede pescar de noche: míralo antes de ir.",
                "Es lo que he leído en la norma; no lo he contrastado con los agentes ni con la guardería."]),
        dict(t="Lo que se sabe del sitio",
             f="Ficha de la presa en iAgua, libros de la Confederación sobre sus primeros años y sobre los regadíos y molinos del Alto Júcar, Wikipedia (Gascas), mapa antiguo y fotos aéreas del IGN",
             url="https://www.iagua.es/data/infraestructuras/presas/alarcon",
             p=[
                "LA PRESA es de gravedad, de 67 m de altura según iAgua (71 m según el libro de la Confederación) y 317 m de largo, con la coronación a la cota 814; por encima pasa la carretera nacional de Madrid a Valencia. "
                "Tiene aliviadero con compuerta (1.316 m³/s) y desagüe de fondo (78 m³/s). Es del Estado y sirve para regular el Júcar, para riego y para abastecimiento.",
                "HISTORIA: según el libro de la Confederación, la proyectaron los ingenieros Fausto Elío, Rafael Montiel y José Luis Elío; la ataguía se levantó en 1935‑36, se empezó a embalsar en 1945 y la presa es de 1952. "
                "Wikipedia da otras fechas (obras de 1946 a 1970). La foto aérea de 1956 ya enseña el embalse con unos 320 hm³.",
                "GASCAS, EL PUEBLO HUNDIDO: tenía unas 100 casas y 350 habitantes en 1849 y 104 casas y 440 habitantes en el censo de 1930; se despobló entre 1946 y 1950 y su término pasó a Olmedilla de Alarcón (Wikipedia). "
                "Las ruinas están entre las cotas 776 y 786: empiezan a asomar cuando el embalse baja del 22 % y quedan del todo en seco hacia el 9 %, como se ven en la foto de 2006. "
                "Al lado hay un recinto cuadrado que casa con el cementerio del mapa antiguo.",
                "OJO A RAS DE AGUA con dos obras de la carretera vieja de Madrid a Valencia, que cruzaba el valle. El puente viejo sobre el Júcar, entre Olivares y Valverde, sigue entero (unos 130 m) y tiene el tablero "
                "hacia la cota 795,3: con el embalse entre el 45 y el 55 % queda justo a ras de agua. Y la calzada vieja de Valverde, con el puente de los Pocillos sobre el río Gritos, es un terraplén de 1,3 km "
                "con la coronación entre las cotas 794,6 y 797,8: queda a ras de agua o con menos de 2 m encima entre el 46 y el 63 %, según el tramo. En la foto de 2018 (33 %) pasaban coches por el puente; en la de 2021 (48 %) el agua le llegaba al tablero.",
                "MOLINOS: el libro de la Confederación sobre los regadíos del Alto Júcar cuenta bajo el embalse «al menos ocho molinos harineros, un batán y una fábrica de luz». En el mapa van los que he podido situar con el mapa antiguo "
                "y las fotos: Olivares (con su azud entero), el Marqués, el Licenciado, Talayuelas, las Monjas, Gascas, la Quebrada y el Molino Nuevo. El del Marqués y el del Licenciado tienen las paredes en pie; "
                "de los de Olivares y Talayuelas quedan restos, y los demás no se han visto nunca en seco en las fotos. También van la ermita de la Estrella, en ruinas, y el solar de la fábrica de harinas de Valverde.",
                "NIVEL: desde 1988, lo más bajo fueron 28 hm³ en agosto de 1994 (el 2,5 %) y 42 hm³ en octubre de 2006; lo más alto, 909 hm³ en mayo de 2014 (el 81 %). En esos años no ha llegado a llenarse.",
                "MEJILLÓN CEBRA: la Confederación lo dio por detectado en Alarcón tras los muestreos de 2017 (noticia de febrero de 2018), y de ahí vienen el confinamiento y la limpieza obligatoria.",
                "ORILLAS: en Valverde de Júcar hay un paseo arreglado por la Confederación y la Diputación hasta el área recreativa de la Fuente de los Gitanos. Una guía de viajes nombra playas con escuelas de kitesurf "
                "(Playa del Árbol, Playa Mauri, Playa Olivares y Playa Emocio), que no he podido situar en el mapa. No he encontrado publicada ninguna rampa ni club náutico."]),
    ]))
json.dump(F, open("/home/user/alta/dat/alarcon/ficha.json", "w"), ensure_ascii=False, indent=1)
print("ficha escrita", sum(len(b["p"]) for b in F["normas"]["bloques"]), "párrafos")
