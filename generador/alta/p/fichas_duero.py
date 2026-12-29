"""Escribe dat/ricobayo/ficha.json y dat/almendra/ficha.json (lo que va a mano: lugar, normas, zonas, foto base).
Las normas son las leídas el 28-12-2026; las fuentes van en cada bloque."""
import json
URL_CHD = "https://www.chduero.es/documents/20126/602521/2023_02%20-%20HI%20DECLARACION%20RESPONSABLE%20NAVEGACION_.pdf/0789b809-a040-19af-5c46-7ec653073d84"
URL_JCYL = "https://medioambiente.jcyl.es/web/es/normativa-sobre-pescca.html"

def navegacion(cod):
    return dict(t="Navegación: Confederación Hidrográfica del Duero",
        f="Instrucciones para la declaración responsable de navegación (enero de 2023) y su anexo I, que la Confederación marca como «en revisión»", url=URL_CHD,
        p=[f"Permitido, según el anexo I (embalse {cod}): remo, vela y motor eléctrico; motor de combustión, y motos náuticas. El anexo no pone zonas, fechas ni cotas cerradas en este embalse.",
           "Antes de navegar hay que presentar en la Confederación una declaración responsable con un mes de antelación, para seis o doce meses, y pagar el canon del año. Con motor de combustión: 42,00 € (menos de 20 CV), 66,50 € (de 20 a 50 CV), 133,00 € (de 51 a 100 CV) o 266,00 € (de 101 a 240 CV). A remo, vela o motor eléctrico: 21,00 € hasta 6,2 m de eslora y 31,50 € si pasa.",
           "El pato o float tube también necesita declaración: las instrucciones lo nombran expresamente, igual que las tablas de windsurf y de paddle surf.",
           "Matrícula CHD‑00000 en la banda de estribor, junto a la proa. Seguro de responsabilidad civil para las de motor o vela de más de 4 m, y título náutico cuando la embarcación lo pida.",
           "Solo de día: no se navega entre la puesta y la salida del sol.",
           "Motor: 240 CV como máximo y 16 nudos (30 km/h).",
           "Prohibido fondear y poner boyas o balizas sin autorización de la Confederación.",
           "Las instrucciones no fijan una distancia general a la presa, y por eso el mapa no pinta el círculo rojo; solo dicen que el acceso a las zonas de toma y de desagüe está limitado. Respeta el balizamiento que haya.",
           "Desinfección obligatoria por el mejillón cebra, para barcos de motor, de remo y de vela: agua caliente a presión (60 °C y 160 bar como mínimo), sin que el agua del lavado vaya al embalse ni a un desagüe, y secar barco y material. Para la alga didymo, lo que se moja se trata 5 minutos en agua a 60 °C o con lejía al 2 %.",
           "Motos náuticas: con las reglas del Real Decreto 259/2002; la distancia de 200 m que marca ese decreto se queda aquí en 80 m.",
           "Es lo que dicen las instrucciones de enero de 2023, que es lo publicado por la Confederación cuando lo miré (diciembre de 2026). El anexo I está «en revisión»: confírmalo en chduero.es antes de ir con motor."])

def pesca(provincia, tramos, eds_p):
    return dict(t="Pesca: Junta de Castilla y León",
        f="Ley 9/2013 de Pesca, su Reglamento (Decreto 33/2017), Orden MAV/1570/2024 de normas de pesca, Orden FYM/339/2019 (carpa y black bass) y visor de pesca de la Junta", url=URL_JCYL,
        p=[f"Licencia de pesca de Castilla y León (o la interautonómica). {provincia}",
           f"Es agua no truchera de acceso libre ({tramos} del visor de la Junta): se pesca todos los días del año, sin permiso de coto.",
           "Horario: desde una hora antes de salir el sol hasta una hora después de ponerse (artículo 58 de la Ley). No hay pesca nocturna general.",
           "Dos cañas por persona como mucho (artículo 51 de la Ley).",
           "Pescar desde barco o pato está permitido en el embalse (artículo 53 de la Ley y visor de la Junta), con la declaración de navegación del Duero en regla.",
           "Cebos prohibidos: pez vivo, pez muerto, huevas y señuelos con pilas o luz (artículo 56 de la Ley y 36 del Reglamento). Cebar el agua solo se permite pescando sin muerte y con productos biodegradables (artículo 40 del Reglamento).",
           "Ojo con los plomos: el artículo 36.2 del Reglamento prohíbe los aparejos de señuelo artificial montados con plomada sobre el hilo y las plomadas de arrastre o de fondo. En el texto que he leído no lo limita a las aguas trucheras. Pregunta a la guardería antes de pescar a drop shot, carolina o plomo corrido.",
           "Black bass y carpa: este embalse está en la zona que delimita la Orden FYM/339/2019, así que se pueden soltar (captura y suelta). No tienen talla ni cupo.",
           "El resto de exóticas invasoras (lucio, lucioperca, alburno, perca sol, pez gato, siluro) no se pueden devolver vivas al agua; tampoco tienen talla ni cupo (artículo 2 de la Orden MAV/1570/2024).",
           "Peces de aquí: barbo, 24 cm de talla mínima; boga, bordallo, cacho y madrilla, 18 cm; tenca, 25 cm; gobio, 8 cm. Dos ejemplares por especie y día. Del 1 de mayo al 15 de julio el cupo de barbo, boga, bordallo, cacho y madrilla es cero: se sueltan todos (artículos 4 y 5 de la orden).",
           "Cangrejo rojo y cangrejo señal: del 1 de junio al 31 de diciembre, con retel; 20 reteles como mucho por pescador, en 100 m de orilla (artículo 39 del Reglamento).",
           "No se pesca a menos de 15 m aguas abajo de presas y obras donde esté señalizado, ni en las escalas de peces (artículo 64 de la Ley). Entre pescadores, 10 m si lo pide el que llegó antes."] + eds_p +
          ["La Ley la he leído en su texto de 2013 (la Ley 4/2024 cambió después el artículo 39, sobre quién aprueba estas normas). La orden de cotos y escenarios de 2026 (MAV/1506/2025) no he podido abrirla: lo del escenario sale de las capas del visor de la Junta.",
           "Es lo que he leído en la norma; no lo he contrastado con los agentes ni con la guardería."])

R = dict(nombre="Ricobayo", lugar="Muelas del Pan (Zamora)", donde="Zamora", ca=["cyl"], ch="duero", nv="remo, vela, motor y motos de agua", alt=684, presaR=0, rio="Esla",
    boletin="boletín hidrológico semanal del Ministerio",
    foto=dict(capa="PNOA2017", anio=2017, cota=657.5, como="muy bajo"),
    notas_fotos=dict(
        f1956="Vuelo americano de 1956 y 1957. El embalse ya existía (la presa es de 1935): sale hacia la mitad, con el agua unos 13 m por debajo del lleno",
        f1975="Vuelo Interministerial (de 1973 a 1986), en blanco y negro, con el embalse alto (hacia el 87 %)",
        f1981="Vuelo Nacional (de 1981 a 1986), en blanco y negro: no cubre este embalse",
        f1997="Vuelo OLISTAT de 1997 y 1998, en blanco y negro. Aquí pilló el embalse muy bajo, hacia el 15 % (otoño de 1997): se ven en seco el puente viejo de la Estrella, las ruinas de La Pueblica y los azudes de las aceñas del Esla",
        mapa="Mapa topográfico antiguo del IGN (primera edición a escala 1:50.000). En estas hojas el embalse ya viene dibujado: sirve para los nombres, los caminos y los molinos de entonces, no para ver el valle seco"),
    nota_fondo=("Ojo con la cola del Esla: 2,4 km aguas abajo del puente Quintos cruza el río el azud del Salto de Santa Eulalia, hecho después de 1997, con la coronación hacia la cota 681. "
                "Con el embalse por debajo de esa cota (nueve semanas de cada diez) las embarcaciones no pasan, y el agua de arriba del azud queda retenida a esa altura: unas 100 ha y 5 km de río, "
                "con hasta 7 m de agua junto al azud. El mapa no lo tiene en cuenta: pinta ese tramo según el nivel del embalse, como si se vaciara."),
    zonas=dict(boton="Escenario de pesca", leyenda=[["#6e46be", "Escenario deportivo‑social «Puente de la Estrella»: pesca sin muerte"]],
        ficha={"2": "<p><b>Escenario deportivo‑social «Puente de la Estrella».</b> Tramo de 1,5 km de la margen izquierda que la Junta de Castilla y León reserva para competiciones y entrenamientos de pesca. Aquí se pesca siempre sin muerte y con dos cañas como mucho. Los días de competición no se puede pescar; el resto puede hacer falta un pase de control gratuito (teléfono 012). Desde pato o barco figura como permitido.</p>"}),
    normas=dict(rev="28-12-2026", motor=None, hoy="remo, vela, motor y motos de agua", bloques=[
        navegacion("E38"),
        pesca("El embalse está entero en la provincia de Zamora.", "tramo ZA‑AAL‑65, «Embalse de Ricobayo»",
              ["Escenario deportivo‑social «Puente de la Estrella» (ZA‑EDS‑3), en morado en el mapa: 1,5 km de la margen izquierda, en San Cebrián de Castro, desde el paraje del Puente de la Estrella hacia abajo. Ahí se pesca siempre sin muerte (artículo 24 de la Ley), con dos cañas, todo el año.",
               "En el escenario tienen preferencia las competiciones y los entrenamientos de federados, y esos días no se puede pescar. El resto de días puede hacer falta un pase de control gratuito y a tu nombre, que se pide en el 012 o en la web de caza y pesca de la Junta: míralo antes de ir.",
               "La línea oficial del escenario va por la orilla; el morado del mapa son los 100 m de agua pegados a ella, y ese ancho lo he puesto yo."])]))

A = dict(nombre="Almendra", lugar="Almendra (Salamanca)", donde="Salamanca y Zamora", ca=["cyl"], ch="duero", nv="remo, vela, motor y motos de agua", alt=730, presaR=0, rio="Tormes",
    boletin="boletín hidrológico semanal del Ministerio",
    foto=dict(capa="PNOA2017", anio=2017, cota=699.5, como="bajo"),
    notas_fotos=dict(
        f1956="Vuelo americano de 1956 y 1957, de antes del embalse (la presa es de 1970): se ve el valle del Tormes seco, con el río, los puentes, los molinos y el pueblo de Argusino, que quedó bajo el agua",
        f1975="Vuelo Interministerial (de 1973 a 1986), en blanco y negro, con el embalse ya lleno hacia el 85 %",
        f1981="Vuelo Nacional (de 1981 a 1986), en blanco y negro: no cubre este embalse",
        f1997="Vuelo OLISTAT de 1997 y 1998, en blanco y negro, con el embalse hacia el 64 %",
        mapa="Mapa topográfico antiguo del IGN (primera edición a escala 1:50.000), de antes del embalse: el Tormes, los arroyos, los caminos, los molinos y Argusino con sus nombres"),
    zonas=dict(boton="Escenario de pesca", leyenda=[["#6e46be", "Escenario deportivo‑social «Ermita de Argusino»: pesca sin muerte"]],
        ficha={"2": "<p><b>Escenario deportivo‑social «Ermita de Argusino».</b> Tramo de orilla junto a la ermita de Argusino (Salce, Zamora) que la Junta de Castilla y León reserva para competiciones y entrenamientos de pesca. Aquí se pesca siempre sin muerte y con dos cañas como mucho. Los días de competición no se puede pescar; el resto puede hacer falta un pase de control gratuito (teléfono 012). Desde pato o barco figura como permitido.</p>"}),
    normas=dict(rev="28-12-2026", motor=None, hoy="remo, vela, motor y motos de agua", bloques=[
        navegacion("E04"),
        pesca("La orilla sur y la presa son de Salamanca y la orilla norte, de Zamora: vale la misma licencia.", "tramos SA‑AAL‑168 y ZA‑AAL‑124",
              ["Escenario deportivo‑social «Ermita de Argusino» (ZA‑EDS‑4), en morado en el mapa: la orilla junto a la ermita de Argusino, en Salce (Zamora). La Junta lo describe como 1 km aguas arriba y 1 km aguas abajo de la ermita, pero la línea que publica mide 1 km en total. Ahí se pesca siempre sin muerte (artículo 24 de la Ley), con dos cañas, todo el año.",
               "En el escenario tienen preferencia las competiciones y los entrenamientos de federados, y esos días no se puede pescar. El resto de días puede hacer falta un pase de control gratuito y a tu nombre, que se pide en el 012 o en la web de caza y pesca de la Junta: míralo antes de ir.",
               "La línea oficial del escenario va por la orilla; el morado del mapa son los 100 m de agua pegados a ella, y ese ancho lo he puesto yo."])]))
for ide, F in (("ricobayo", R), ("almendra", A)):
    json.dump(F, open(f"dat/{ide}/ficha.json", "w"), ensure_ascii=False, indent=1); print(ide, "ficha escrita")
