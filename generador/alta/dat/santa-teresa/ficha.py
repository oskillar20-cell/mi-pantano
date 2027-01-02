# Ficha de Santa Teresa (normas, textos y foto de fondo). Escribe dat/santa-teresa/ficha.json
# Los bloques de navegación del Duero y de pesca de Castilla y León salen de p/fichas_duero.py (solo sus dos funciones; no se ejecuta lo demás).
import json
src = open("/home/user/alta/p/fichas_duero.py").read()
exec(src[:src.index("\nR = dict(")])                      # URL_CHD, URL_JCYL, navegacion(cod), pesca(provincia, tramos, eds_p)

NV = "remo, vela, motor y motos de agua"
EDS_P = [
    "ESCENARIOS DEPORTIVO‑SOCIALES, en morado en el mapa. Hay dos, y en los dos se pesca siempre sin muerte (artículo 24 de la Ley), con dos cañas, todo el año. "
    "«Embalse de Santa Teresa I» (SA‑EDS‑4): 1,8 km de la orilla izquierda, en Montejo, paraje de Las Coronillas, junto a la presa. "
    "«Embalse de Santa Teresa II» (SA‑EDS‑5): 3,6 km de la orilla derecha, en Cespedosa de Tormes, aguas abajo y aguas arriba del puente de la carretera SA‑104.",
    "En los escenarios tienen preferencia las competiciones y los entrenamientos de federados, y esos días no se puede pescar. El resto de días puede hacer falta un pase de control gratuito "
    "y a tu nombre, que se pide en el 012 o en la web de caza y pesca de la Junta: míralo antes de ir. La capa de la Junta da la pesca desde pato o barco como permitida también en los dos escenarios.",
    "La línea oficial de cada escenario va por la orilla; el morado del mapa son los 100 m de agua pegados a ella, y ese ancho lo he puesto yo.",
    "COLA DEL EMBALSE, tramo «San Fernando» (SA‑ARE‑2): de la toma de agua de Cespedosa de Tormes hacia arriba, hasta la presa del embalse de San Fernando, el Tormes es un tramo en régimen especial "
    "con plan de pesca propio. Ahí NO se puede pescar desde barco ni pato, y la pesca se cierra del 15 de mayo al 14 de junio. Con el embalse lleno el agua sube unos 600 m por encima de la toma: "
    "ese trozo va también en morado. Puede hacer falta pase de control: míralo en el visor de la Junta.",
    "AGUAS ABAJO DE LA PRESA ya es otra cosa: desde el pie de la presa el Tormes es agua truchera y empieza el coto de El Chorrón (SA‑1), sin muerte y con permiso.",
]
B_PESCA = pesca("El embalse está entero en la provincia de Salamanca.", "tramo SA‑AAL‑34, «Embalse de Santa Teresa»", EDS_P)
B_PESCA["f"] = ("Ley 9/2013 de Pesca, su Reglamento (Decreto 33/2017), Orden MAV/1570/2024 de normas de pesca, Orden FYM/161/2014 (aguas trucheras), Orden FYM/339/2019 (carpa y black bass) "
                "y capas de pesca de la Junta (tramos, carpa, black bass y aparatos de flotación), leídas el 02‑01‑2027")
P = B_PESCA["p"]
i = next(k for k, s in enumerate(P) if s.startswith("Es agua no truchera"))
P[i] = ("Es agua no truchera de acceso libre (tramo SA‑AAL‑34 de la Junta, «Embalse de Santa Teresa», de modalidad mixta: con muerte o sin ella): se pesca todos los días del año, sin permiso de coto, "
        "menos en los dos escenarios y en la cola, que van aparte. La Orden FYM/161/2014 solo declara truchero el Tormes hasta el puente de Puente del Congosto, muy por encima de la cola, "
        "y otra vez desde el pie de la presa.")
i = next(k for k, s in enumerate(P) if s.startswith("Pescar desde barco o pato"))
P[i] = ("Pescar desde barco o pato está permitido en el embalse (artículo 53 de la Ley y capa de aparatos de flotación de la Junta, que lo da como «permitido» en el tramo libre y en los dos escenarios), "
        "con la declaración de navegación del Duero en regla. En la cola, por encima de la toma de agua de Cespedosa, está prohibido.")
i = next(k for k, s in enumerate(P) if s.startswith("Black bass y carpa"))
P[i] = ("CARPA: este embalse está en la delimitación de la Orden FYM/339/2019 (la capa de la Junta nombra el «Embalse de Santa Teresa»), así que se puede soltar. No tiene talla ni cupo. "
        "BLACK BASS: OJO, aquí NO. En la capa del black bass no figura Santa Teresa (de Salamanca solo está el embalse de Almendra), así que cuenta como una exótica invasora más: "
        "no se puede devolver vivo al agua. Es lo que sale de la capa oficial; si vas a por black bass, confírmalo con la guardería.")
i = next(k for k, s in enumerate(P) if s.startswith("El resto de exóticas invasoras"))
P[i] = ("El resto de exóticas invasoras (lucio, lucioperca, alburno, perca sol, pez gato, siluro), y aquí también el black bass, no se pueden devolver vivas al agua; tampoco tienen talla ni cupo "
        "(artículo 2 de la Orden MAV/1570/2024).")
i = next(k for k, s in enumerate(P) if s.startswith("La Ley la he leído"))
P[i] = ("La Ley la he leído en su texto de 2013 (la Ley 4/2024 cambió después el artículo 39, sobre quién aprueba estas normas). La orden de cotos y escenarios de 2026 (MAV/1506/2025) no he podido abrirla, "
        "y no sé si ha salido ya la de 2027: lo de los escenarios y el tramo de la cola sale de las capas de la Junta tal como estaban el 2 de enero de 2027.")

F = dict(
    nombre="Santa Teresa", lugar="Montejo y Pelayos (Salamanca)", donde="Salamanca", ca=["cyl"], ch="duero", nv=NV, alt=886, presaR=0, rio="Tormes",
    boletin="boletín hidrológico semanal del Ministerio",
    foto=dict(capa="PNOA2005", anio=2005, cota=865.75, como="muy bajo"),
    antes=["mapa"],
    notas_fotos=dict(
        f1956="Vuelo americano de 1956 y 1957. La presa ya está hecha y el embalse tiene agua, pero a dos niveles, porque la foto junta pasadas de días distintos: de Salvatierra hacia la cola, "
              "hacia la cota 870 (el 37 %); de la presa a Anguas, por debajo de la cota 862, más bajo de lo que lo ha visto ningún satélite (calculo que entre la 852 y la 858). "
              "En esa mitad de abajo enseña en seco cosas que ahora están siempre bajo el agua: las casas del Cañal, la Alquería de Anguas, la Casa de la Romana. No sirve para ver el valle de antes",
        f1975="Vuelo Interministerial (de 1973 a 1986), en blanco y negro, con el embalse hacia el 89 %",
        f1981="Vuelo Nacional (de 1981 a 1986), en blanco y negro: no cubre este embalse",
        f1997="Vuelo OLISTAT de 1997 y 1998, en blanco y negro, con el embalse hacia el 79 %",
        mapa="Mapa topográfico antiguo del IGN (primera edición a escala 1:50.000), de ANTES del embalse: el Tormes sin embalsar, con sus aceñas y sus presas, el puente de Salvatierra "
             "y las carreteras viejas. Es lo que sale al vaciar el embalse del todo, porque aquí no hay foto aérea anterior al embalse. En estas hojas el dibujo se va de 10 a 60 m de su sitio, "
             "y no siempre hacia el mismo lado"),
    nota_fondo="Varias cosas propias de este embalse. "
               "EL VALLE ESTIMADO va por el centro del valle, no por el cauce viejo: la foto de 1956‑57 ya tiene agua y no lo enseña. La superficie le sale parecida a la de la tabla oficial "
               "(566 ha a la cota 857,7 frente a 590; 338 ha a la 852,7 frente a 395). El río de verdad hacía más curvas que el eje del mapa: para verlo, vacía el embalse del todo y sale el mapa antiguo. "
               "OJO CON LO RAYADO PEGADO A LO MEDIDO, de la presa a Anguas: el mapa lo pinta como un suelo llano y hondo que llega casi hasta el borde de lo medido, y no es así. "
               "La foto de 1956‑57 pilló esa mitad del embalse por debajo de la cota 862 (calculo que entre la 852 y la 858) y enseña en seco, por dentro de ese borde, una franja de 50 a 300 m de ancho "
               "con casas y huertas, en los cuatro sitios de la orilla derecha donde lo he mirado (Casa de la Romana, punta de la Aceña Nueva, huerta y Alquería de Anguas). "
               "En esa franja el fondo de verdad está entre el agua de aquella foto y la cota 862, o sea, a 24‑34 m con el embalse lleno; el mapa la pinta hasta 10 m más honda hacia Anguas "
               "y más de 15 m junto a la presa (en la Casa de la Romana pinta la cota 835). No lo he corregido en el mapa porque no puedo medir a qué cota estaba el agua de esa foto: "
               "va dicho en las marcas de las ruinas de esa franja, que llevan su propia cota. "
               "POR QUÉ EL MAPA GUARDA MENOS AGUA QUE LA TABLA OFICIAL (465 hm³ frente a 496, un 6 % menos): casi toda la diferencia se hace entre las cotas 857 y 880. Las capas de agua que encierran "
               "las orillas de los satélites salen un 10 % más delgadas que en la tabla hasta la cota 873 y un 5 % de ahí a la 880; de la 880 al lleno cuadran. No sé cuál de las dos se equivoca: "
               "la tabla es la del plan hidrológico (diez puntos) y el embalse lleva más de sesenta años recogiendo sedimentos, pero también pueden quedarse cortas las imágenes. "
               "No he movido las orillas para que cuadren con la tabla porque lo que sí he podido comprobar es la altura: el relieve de radar Copernicus vio en seco la franja de la cota 877 a la 885, "
               "y ahí la orilla de unas 130 imágenes cae a menos de 20 cm de la cota que le da la tabla. Por debajo de la 877 no hay con qué comprobarlo. "
               "EN LA PRÁCTICA: cada orilla va puesta a la cota que da la tabla oficial para el volumen de ese día, la misma tabla con la que se pinta el agua. Si la que se pasa es la tabla, "
               "el fondo del mapa está bien de altura; si son las imágenes las que se quedan cortas, el fondo de verdad está algo más hondo que el del mapa: nada junto al lleno y hasta 1,5 m hacia la cota 862. "
               "DONDE SOLO HAY LANDSAT (por debajo de la cota 869) el margen es mayor: Landsat y Sentinel‑2 se llevan 1,3 m de media donde coinciden. "
               "SUPERFICIE a embalse lleno: 2.613 ha en el mapa; la ficha oficial da 2.579.",
    zonas=dict(boton="Zonas de pesca", leyenda=[["#6e46be", "Escenarios deportivo‑sociales (sin muerte) y, en la cola, tramo «San Fernando» (sin barco ni pato)"]],
        ficha={"2": "<p><b>Zonas con norma de pesca propia.</b> En morado van los dos escenarios deportivo‑sociales de la Junta de Castilla y León: «Embalse de Santa Teresa I», 1,8 km de la orilla izquierda "
                    "junto a la presa (Montejo), y «Embalse de Santa Teresa II», 3,6 km de la orilla derecha a los dos lados del puente de la SA‑104 (Cespedosa de Tormes). En los dos se pesca siempre sin muerte "
                    "y con dos cañas como mucho; los días de competición no se puede pescar, y el resto puede hacer falta un pase de control gratuito (teléfono 012). Desde pato o barco figura como permitido. "
                    "En la punta de la cola, por encima de la toma de agua de Cespedosa, empieza el tramo «San Fernando»: ahí no se pesca desde barco ni pato y hay veda del 15 de mayo al 14 de junio.</p>"}),
    normas=dict(rev="02-01-2027", motor=None, hoy=NV, bloques=[
        navegacion("E40"),
        B_PESCA,
        dict(t="Lo que se sabe del sitio",
             f="Ficha de la presa en iAgua, Plan Hidrológico del Duero 2022‑2027 (tabla de cota y volumen), boletín hidrológico, página de turismo de la Junta de Castilla y León, "
               "nomenclátor, mapa antiguo y fotos aéreas del IGN, imágenes de Sentinel‑2",
             url="https://www.iagua.es/data/infraestructuras/presas/santa-teresa",
             p=[
                "LA PRESA, sobre el Tormes, es de gravedad, con 60 m de altura desde los cimientos (unos 54 sobre el cauce) y 517 m de coronación, a la cota 887. El cauce está a la 832,7 y el nivel máximo normal, "
                "a la 885,7. Lleva un aliviadero de compuertas para 2.050 m³/s y dos desagües para 254 m³/s. Es del Estado (Confederación del Duero) y sirve para abastecimiento, riego y electricidad; "
                "la proyectó Luis Díaz‑Caneja. Recoge una cuenca de 1.853 km². La orilla izquierda de la presa es de Montejo y la derecha, de Pelayos.",
                "¿DE CUÁNDO ES? No he encontrado la fecha de cierre, y las fuentes no casan: la página de turismo de la Junta dice que la obra es de los años 60, pero en la foto del vuelo americano, "
                "que el IGN fecha en 1956 y 1957, la presa ya se ve entera, con su aliviadero, y el embalse tiene agua: hacia la cota 870 (el 37 %) de Salvatierra para arriba y por debajo de la 862 "
                "de ahí a la presa, porque la foto junta pasadas de días distintos. El mapa 1:50.000 de primera edición sí es anterior: dibuja el Tormes sin embalsar.",
                "FORMA: la presa está en el norte y el embalse sube hacia el sur unos 23 km por el agua (17 en línea recta). A unos 6 km de la presa sale hacia el este su brazo más largo, el del río de Revilla (4,5 km, entre Pelayos y Armenteros). Sigue la parte más ancha, de más de 1,5 km, hasta Salvatierra de Tormes, que queda en una punta de la orilla izquierda, a 10 km de la presa. Ahí el embalse tuerce al suroeste y se va estrechando. El puente de la SA‑104 (de Guijuelo a Cespedosa) lo cruza a 15,5 km de la presa, y por encima queda una cola estrecha, como un río, de otros 7 km, hasta la toma de agua de Cespedosa de Tormes.",
                "EL PUENTE VIEJO DE LA SA‑104 sigue en pie bajo el agua, unos 300 m al oeste‑suroeste del de ahora. Su tablero anda por la cota 872: lo he medido con 61 imágenes de Sentinel‑2 "
                "(se ve con el embalse en la 871,2 o menos y no con la 872,8 o más). Asoma, pues, por debajo del 43 %, cosa que ha pasado 120 semanas desde 1997, la última en octubre de 2022. "
                "Con el agua entre las cotas 872 y 874 queda a ras: cuidado al cruzar por encima.",
                "SALVATIERRA Y SU PUENTE: el mapa antiguo dibuja el puente por el que la carretera que venía de Guijuelo cruzaba el Tormes al pie del pueblo, camino de Anguas y de Cespedosa. No lo he visto en ninguna foto: "
                "en la de 1956‑57 y en la de 2005 (la más baja, cota 865,8) el agua lo tapa, así que, si sigue en pie, su tablero queda por debajo. El fondo estimado ahí anda por la cota 857, "
                "y el embalse solo ha bajado de ella en el otoño de 1995. El pueblo quedó en seco, en su cerro, por encima del embalse lleno.",
                "ACEÑAS, CASAS Y PRESAS VIEJAS: el mapa antiguo dibuja una docena larga de aceñas (molinos de río) con sus presas entre la presa de ahora y la cola. Van como marca las que quedan dentro del embalse. "
                "Diez sitios se ven en las fotos de 1956‑57 o de 2005 y van puestos donde salen en ellas: el puente viejo de la SA‑104, el molino de la Aceña Nueva, la Casa del Rojo, las Casas de Medrano, "
                "las aceñas de Malorado y de los Merineros, las casas del Cañal, la Alquería de Anguas, la Casa de la Romana y una casa de huerta al norte de Anguas que el mapa no dibuja. "
                "Lo demás (el puente de Salvatierra, la Aceña del Rojo, Zambaite, el azud de la Aceña Nueva, el Molino Viejo, la Bardilla y dos presas sin nombre) solo sale en el mapa: "
                "va puesto donde lo dibuja, con un margen de unos 60 m, porque ese mapa se va de 10 a 60 m de su sitio y no siempre hacia el mismo lado, y no sé qué queda en pie.",
                "NIVEL: desde 1988, lo más alto fueron 489 hm³ (el 99 %) en mayo de 1996 y lo más bajo 33 hm³ (el 7 %) en noviembre de 1995. Después solo ha bajado de 100 hm³ en septiembre y octubre de 2005 (79 hm³, el 16 %). "
                "Lo normal es que acabe el verano entre el 35 y el 55 %: en 2026 el mínimo fueron 221 hm³ (el 45 %) en noviembre, y a 22 de diciembre tenía 356 (el 72 %).",
                "ORILLAS: el nomenclátor del IGN sitúa un club náutico en la orilla izquierda, pegado a la presa. No he repasado qué rampas hay ni con qué nivel llegan al agua. "
                "La página de turismo de la Junta habla de navegación a motor, esquí acuático y vela, y de paso de grullas.",
                "LO QUE NO HE ENCONTRADO: la fecha de cierre de la presa, una distancia de seguridad a la presa, qué queda del puente de Salvatierra y de las aceñas hondas, "
                "a qué cota exacta estaba el agua en la mitad norte de la foto de 1956‑57, "
                "y la orden de cotos y escenarios de pesca de este año."]),
    ]))
json.dump(F, open("/home/user/alta/dat/santa-teresa/ficha.json", "w"), ensure_ascii=False, indent=1)
print("ficha escrita", sum(len(b["p"]) for b in F["normas"]["bloques"]), "párrafos")
