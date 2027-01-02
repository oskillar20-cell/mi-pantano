# Ficha de Guadalcacín II (normas, textos y foto de fondo). Escribe dat/guadalcacin/ficha.json
import json
NAV = "navegación suspendida desde 2019 por el mejillón cebra; pesca solo desde la orilla en seis tramos, sin pato"
F = dict(
    nombre="Guadalcacín II", lugar="San José del Valle (Cádiz)", donde="Cádiz", ca=["and"], ch="guadalete", nv=NAV, nav=False, alt=102, presaR=0, rio="Majaceite",
    boletin="boletín hidrológico semanal del Ministerio",
    foto=dict(capa="PNOA2008", anio=2008, cota=70.25, como="muy bajo"),
    antes=["f1956", 56.5],
    notas_fotos=dict(
        f1956="Vuelo americano de 1956 y 1957. La presa de ahora no existía, pero sí el pantano viejo de Guadalcacín: se ve su agua hacia la cota 56, los lodos de la cola al aire, "
              "el valle del Majaceite con El Mimbral y los cortijos, y la carretera vieja de Algar con su puente. Es la foto que sale al vaciar el embalse; "
              "por debajo de la cota 57 sale el relieve, porque ahí la foto solo enseña el agua del pantano viejo",
        f1975="Vuelo Interministerial (de 1973 a 1986), en blanco y negro: el pantano viejo, con el agua hacia la cota 57",
        f1981="Vuelo Nacional (de 1981 a 1986), en blanco y negro: el pantano viejo, con el agua hacia la cota 57. Se ve bien la presa vieja, con su canal de aliviadero y la casa de máquinas al pie",
        f1997="Vuelo OLISTAT de 1997 y 1998, en blanco y negro: el embalse nuevo en su primera subida, hacia el 77 %",
        mapa="Mapa topográfico antiguo del IGN (primera edición a escala 1:50.000): el pantano viejo de Guadalcacín, el Majaceite, la carretera vieja de Algar y los cortijos del valle"),
    nota_fondo="Varias cosas propias de este embalse. No he encontrado publicada la tabla oficial de cota y volumen entera; el Plan Hidrológico del Guadalete y Barbate (anejo 6) da diez puntos de ella, "
               "con 826,6 hm³ a la cota 102, que es la del labio del aliviadero. El boletín del Ministerio da 800 hm³ de capacidad, y esa es la de la app: según el relieve del IGN y las imágenes, "
               "los 800 hm³ se alcanzan hacia la cota oficial 101,2, unos 0,8 m por debajo del labio. El desfase entre las dos escalas de cotas es de medio metro: la coronación de la presa, "
               "a la cota oficial 110, sale a 109,4 en el relieve del IGN, y los 826,6 hm³ del plan caen a 101,5. "
               "El volumen del boletín crece un 5 % más despacio que el del relieve (pasa lo mismo en Alarcón): la curva de la app sigue al boletín y a las imágenes. "
               "Contra la tabla del plan casa bien arriba (331 hm³: cota 83,3 en el plan y 83,6 en el mapa) y se separa abajo (176 hm³: 72,8 y 73,9; 54 hm³: 60,0 y 61,3): "
               "por debajo de la cota 80 los porcentajes a los que asoma cada cosa pueden irse uno o dos puntos. "
               "El láser del IGN voló con el embalse en la cota 92,9 (hacia el 69 %): por encima es relieve medido con láser (1.494 ha). Por debajo, hasta la cota 51,9, es fondo medido con 149 imágenes de satélite "
               "desde 1984 (1.759 ha); las más bajas son de la sequía de 1995, con el pantano viejo casi vacío. Por debajo de esa cota (265 ha, el cauce del Majaceite dentro del pantano viejo) "
               "no se ha visto nunca en seco: es estimado y va rayado, y no cuenta los lodos que dejó el pantano viejo en setenta años. "
               "Entre la presa vieja y la nueva (una hectárea) el fondo del mapa tampoco vale: marca la cota 64 donde está la garganta de aguas abajo de la presa vieja.",
    zonas=dict(boton="Orilla sin pesca", leyenda=[["#6e46be", "Sin pesca desde la orilla: fuera de los seis tramos autorizados"]],
               ficha={"2": "<p><b>Aquí no se puede pescar desde la orilla.</b> Por el mejillón cebra, la Junta de Andalucía cerró la pesca en Guadalcacín II en 2019 y solo la deja libre desde la orilla en seis tramos. "
                           "Lo morado es el agua que no queda frente a ninguno de ellos. Los he pasado yo al mapa con las coordenadas de la resolución: pueden no coincidir al metro. "
                           "Desde embarcación solo puede pescar la que esté confinada y autorizada; el pato está prohibido en todo el embalse.</p>"}),
    normas=dict(rev="02-01-2027", motor=None, hoy=NAV, bloques=[
        dict(t="Navegación: Junta de Andalucía",
             f="Resolución de 5‑09‑2019 de la Dirección General de Planificación y Recursos Hídricos (BOJA nº 179, de 17‑09‑2019). "
               "Plan Hidrológico del Guadalete y Barbate 2022‑2027 (Orden de 9‑10‑2023, BOJA nº 199), artículo 9",
             url="https://www.juntadeandalucia.es/boja/2019/179/BOJA19-179-00003-13340-01_00161587.pdf",
             p=[
                "NAVEGACIÓN SUSPENDIDA. Desde septiembre de 2019 la Junta de Andalucía tiene suspendidos «temporalmente» la navegación y el uso de elementos auxiliares del baño (flotadores, tablas, neoprenos) "
                "en Guadalcacín II, Arcos, Bornos y Los Hurones, porque se encontró mejillón cebra en Guadalcacín II. La resolución no pone fecha de fin.",
                "EXCEPCIONES que da la resolución: las pruebas deportivas y festejos puntuales, con protocolo de desinfección, y las embarcaciones que ya tenían concesión, que quedan confinadas "
                "(solo pueden navegar aquí, identificadas y señalizadas). La Delegación de Cádiz fija los puntos de desembarco.",
                "No he encontrado ninguna resolución posterior que levante la suspensión (busqué en el BOJA hasta diciembre de 2026). El plan hidrológico vigente deja las condiciones de navegación de cada embalse "
                "a resoluciones de la Consejería publicadas en su web: míralo, o llama a la Delegación de Cádiz, antes de llevar un barco.",
                "PATO (float tube): la norma de pesca lo prohíbe en este embalse con todas las letras (mira el bloque de pesca). Aquí no puedes echar el pato.",
                "Esta cuenca no es de una confederación del Estado: la lleva la Junta de Andalucía (Demarcación del Guadalete y Barbate).",
                "No he encontrado una distancia a la presa fijada para este embalse; por eso no pinto círculo rojo. Lo prudente es no acercarse, y menos con el embalse bajo: "
                "a 200 m de la presa está la presa vieja, a ras de agua cuando el embalse anda entre el 14 y el 22 %."]),
        dict(t="Pesca: Andalucía",
             f="Resolución de 16‑09‑2019 de la Dirección General de Medio Natural, Biodiversidad y Espacios Protegidos (BOJA nº 182, de 20‑09‑2019) y Resolución de 10‑02‑2020 (BOJA nº 32, de 17‑02‑2020). "
               "Orden de 13‑01‑2023 (BOJA nº 15, de 24‑01‑2023): articulado y anexo V.1 (embalses con mejillón cebra). Resolución de 19‑12‑2019 con las áreas de black bass (BOJA nº 7, de 13‑01‑2020)",
             url="https://www.juntadeandalucia.es/boja/2019/182/BOJA19-182-00009-13538-01_00161788.pdf",
             p=[
                "PESCA CERRADA SALVO EN SEIS TRAMOS DE ORILLA. Por el mejillón cebra, la resolución de 2019 cerró la pesca en Guadalcacín II y solo la deja libre desde la orilla en seis tramos (y en concursos oficiales). "
                "En el mapa va en morado claro el agua que NO queda frente a ninguno de esos tramos; en Capas, «Zonas de pesca y rampas» pone una marca en cada tramo.",
                "LOS TRAMOS: a) Camping San José del Valle, en la orilla oeste, al sur de la presa. b) Parralejo, c) Garganta Boga y d) El Mimbral, seguidos en la orilla sur; el d) empieza a unos 250 m de las ruinas de El Mimbral. "
                "e) Picao Izquierda y f) Picao Derecha, en la cola del Majaceite, a un lado y otro del río junto al viaducto de la carretera de Algar.",
                "Los he pasado al mapa con las coordenadas que da la resolución para el principio y el final de cada tramo, siguiendo la orilla entre los dos puntos. La resolución no dice el datum; los doce puntos caen "
                "a menos de 15 m de la orilla de la cota 92,5, así que los doy por buenos. Los largos que da no casan con sus propios puntos en tres tramos: dice 1.216 m para el a), donde mido unos 480; "
                "600 m para el b), cuyos extremos ya distan 662 m en línea recta; y 1.210 m para el c), donde mido unos 530. En los otros tres coinciden. Ante la duda, pregunta a los agentes.",
                "EN LOS TRAMOS, SOLO DESDE LA ORILLA: prohibidos las embarcaciones, los artefactos flotantes, los patos, los rejones y las sillas que toquen el agua. En el agua solo pueden entrar el sedal, el anzuelo y el flotador; "
                "el pescador no puede meterse. Horario: de la salida a la puesta del sol.",
                "DESDE EMBARCACIÓN: la resolución de febrero de 2020 pasó a permitir la pesca desde embarcación confinada (la que solo navega en este embalse, con su matrícula y su autorización) en la lámina del embalse. "
                "Siguen prohibidos las embarcaciones no confinadas o sin matrícula, los patos y los demás artefactos flotantes. Rejones, solo en competiciones oficiales.",
                "La orden de pesca de 2023 (anexo V.1) mantiene Guadalcacín II en la lista de embalses con mejillón cebra: pesca libre desde la orilla solo en los tramos autorizados por las resoluciones publicadas, "
                "y embarcaciones y otros medios flotantes solo con autorización de la administración de navegación.",
                "DESINFECCIÓN obligatoria de todo lo que toque el agua, antes y después de pescar. La resolución de 2020 pide 5 mg de cloro libre por litro (1,25 ml de lejía por cada 10 litros de agua); "
                "la orden de 2023, agua con lejía (3 o 4 gotas por litro) o agua a más de 60 ºC.",
                "OJO CON LA SONDA: el artículo 10.5 de la orden prohíbe cualquier aparato de localización, sonar o buscador de peces instalado en la embarcación o en el pato.",
                "Barco de más de 2,5 m y también patos, kayaks y similares: hay que inscribirlos en el Registro Andaluz de Caza y Pesca, con número NIRA y tasa anual (art. 10.3).",
                "Prohibido usar peces como cebo, vivos o muertos (art. 9.4). Dos cañas como mucho, separadas 10 m como máximo.",
                "Black bass: Guadalcacín está en la lista de Cádiz de la resolución de 2019. Barbos: el embalse figura en la tabla de Cádiz de la orden donde se pueden retener en competiciones.",
                "Barbo y boga: solo captura y suelta. Barbo del 1 de julio al 25 de febrero; boga del 1 de mayo al 31 de enero. Cacho y tenca, prohibidos.",
                "Es lo que he leído en la norma; no lo he contrastado con los agentes ni con la guardería."]),
        dict(t="Lo que se sabe del sitio",
             f="Ficha de la presa en iAgua, Plan Hidrológico del Guadalete y Barbate (anejo 6), boletín hidrológico del Ministerio, reportaje de El Salto sobre la ermita (marzo de 2024), Wikipedia, "
               "mapa antiguo y fotos aéreas del IGN",
             url="https://www.iagua.es/data/infraestructuras/presas/guadalcacin-ii",
             p=[
                "LA PRESA es de materiales sueltos con núcleo de arcilla, sobre el Majaceite: 78 m de altura y 260 m de largo, con la coronación a la cota 110 y el cauce a la 28. "
                "El aliviadero es de labio fijo, a la cota 102 (449,9 m³/s); su canal de descarga se estrenó en noviembre de 2023. Es de la Junta de Andalucía y sirve para abastecimiento y riego. "
                "La proyectó A. Jurado Álvarez y recoge una cuenca de 353 km² (iAgua).",
                "HISTORIA: es la segunda presa de Guadalcacín. La primera, que la Wikipedia fecha en 1922, embalsaba 77 hm³. La nueva se terminó en 1995 como obra de emergencia por la sequía, "
                "unos 200 m aguas abajo de la vieja, y multiplicó la capacidad por diez. Es el mayor embalse de la provincia de Cádiz. No se llenó hasta la primavera de 2013.",
                "CAPACIDAD, CON FUENTES QUE NO CASAN: el boletín del Ministerio e iAgua dan 800 hm³; la tabla del plan hidrológico da 826,6 hm³ a la cota 102 y usa 835,6 como máximo en sus balances. "
                "Aquí va la del boletín, 800, que es con la que se publica el porcentaje de cada semana.",
                "OJO A RAS DE AGUA, EN DOS SITIOS. La PRESA VIEJA sigue entera a unos 200 m de la nueva: un muro de 110 m con dos torres. En la foto de 2008, con el embalse al 17 %, las torres asoman un metro "
                "y el muro se transparenta justo debajo del agua. Con el embalse entre el 14 y el 22 % queda a ras de agua o con menos de 2 m encima. "
                "El PUENTE VIEJO de la carretera de Algar, en Picao, 350 m al norte del viaducto: 130 m, entero, con el tablero hacia la cota 83,5. "
                "Con el embalse entre el 37 y el 46 % queda a ras de agua o con menos de 2 m encima, atravesado de orilla a orilla; por debajo del 41 % asoma.",
                "EL MIMBRAL: en la orilla sur quedaron bajo el agua en 1995 la ermita del Mimbral (de los siglos XVI y XVII; según El Salto, la levantó el ermitaño Alonso Bernardo) y el cementerio viejo de San José del Valle, "
                "cuyos restos se trasladaron antes. Según el mismo reportaje, de la ermita queda en pie una pared, y volvió a verse con la sequía de 2024. En las fotos de 2008 y 2022 se ven allí tres ruinas juntas: "
                "no sé decir cuál es la ermita. Asoman con el embalse por debajo del 33 %.",
                "QUÉ ASOMA AL BAJAR: por debajo del 41 %, el puente viejo de Picao; del 39 %, un cortijo en ruinas con corral junto a El Mimbral; del 33 %, las ruinas de El Mimbral; del 27 %, su alberca; "
                "del 24 % y del 19 %, los restos de dos cortijos de la orilla del pantano viejo; del 16 %, el muro de la presa vieja. En el mapa van 25 marcas.",
                "LO QUE NO HE LOCALIZADO: la Wikipedia cita además una iglesia y una antigua venta de carretera dentro del embalse; no las he encontrado en las fotos. "
                "Tampoco he encontrado datos fiables de la presa vieja (quién la proyectó, su altura ni sus fechas), así que no los doy.",
                "NIVEL: la serie del boletín empieza en 1988 con el pantano viejo; en 1995, con la sequía, bajó a 9 hm³. El embalse nuevo empezó a llenarse en 1996, llegó a 677 hm³ en 1998 "
                "y no tocó techo hasta abril de 2013 (785 hm³, el 98 %). Lo más bajo desde entonces, 127 hm³ (el 16 %) en marzo de 2024; dos años después, en marzo de 2026, volvió a subir hasta 769 hm³ (el 96 %). A 22 de diciembre de 2026 tenía 663 hm³, el 83 %."]),
    ]))
json.dump(F, open("/home/user/alta/dat/guadalcacin/ficha.json", "w"), ensure_ascii=False, indent=1)
print("ficha escrita", sum(len(b["p"]) for b in F["normas"]["bloques"]), "párrafos")
