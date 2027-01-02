# Ficha del Cenajo (normas, textos y foto de fondo). Escribe dat/cenajo/ficha.json
# Los porcentajes salen del mapa montado (agua por debajo de cada cota), igual que en dat/cenajo/extras.py.
import json, numpy as np
d0 = "/home/user/alta/dat/cenajo/"
cfg = json.load(open(d0 + "marco.json")); cell = cfg["marco"][4]; OFF = float(cfg["off"])
A = json.load(open(d0 + "m/a.json")); T = np.load(d0 + "m/T.npy"); VASO = np.load(d0 + "m/vaso.npy"); ZF = float(A["zFull"]); CAP = 437.0
Tv = T[VASO & np.isfinite(T) & (T <= ZF)].astype(np.float64); zz = np.arange(np.floor(float(Tv.min())), ZF + 0.05, 0.1)
Vz = np.array([np.clip(z - Tv, 0, None).sum() for z in zz]) * cell * cell / 1e6
def pct(cota_oficial): return int(round(float(np.interp(cota_oficial - OFF, zz, Vz, left=0.0)) / CAP * 100))
MUR = np.load(d0 + "murcia.npy"); lleno = VASO & (T <= ZF); HA = int(round(lleno.sum() * cell * cell / 1e4)); HA_MU = int(round((lleno & MUR).sum() * cell * cell / 1e4))
ZMIN = float(A["z_min"]) + OFF                            # cota oficial del nivel más bajo visto por satélite
HA_VALLE = int(round(float(A["ha_est"]) / 10.0)) * 10
ha_s = f"{HA:,}".replace(",", "."); ha_clm_s = f"{HA - HA_MU:,}".replace(",", "."); zmin_s = f"{ZMIN:.1f}".replace(".", ","); zmin0 = f"{ZMIN:.0f}"

NAV = "con declaración y embarcación confinada por el mejillón cebra; se entra y se sale solo por El Cañar, con limpieza obligatoria"
F = dict(
    nombre="Cenajo", lugar="Hellín (Albacete) y Moratalla (Murcia)", donde="Albacete y Murcia", ca=["clm", "mur"], caN=dict(mur="solo para la orilla de Moratalla, junto a la presa, lo morado del mapa"), ch="segura", nv=NAV, alt=433, presaR=0, rio="Segura",
    boletin="boletín hidrológico semanal del Ministerio",
    foto=dict(capa="PNOA2006", anio=2006, cota=396.5, como="muy bajo"),
    antes=["f1956"],
    notas_fotos=dict(
        f1956="Vuelo americano de 1956 y 1957, ANTERIOR al embalse (la presa se cerró a finales de 1960): el Segura corre libre por todo el valle, con sus vegas, sus presas de riego, "
              "el caserío de Alcantarilla, las salinas del Salero y las Casas del Río, y en el sitio de la presa se ven las obras. Es lo que sale al vaciar el embalse del todo",
        f1997="Vuelo OLISTAT de 1997 y 1998, en blanco y negro, con el embalse hacia el 18 %",
        mapa="Mapa topográfico antiguo del IGN (primera edición a escala 1:50.000), también de antes del embalse: rotula Alcantarilla, con su molino y su ermita, las presas de riego, "
             "el puente de la carretera de Hellín, las salinas del Salero y las Casas del Río. En estas hojas el dibujo se va de 30 a más de 100 m de su sitio"),
    nota_fondo=f"En este embalse lo rayado son unas {HA_VALLE} ha, casi todas en una franja estrecha que sube desde la presa hasta la curva cerrada de la presa de la Casa del Río, "
               "unos 3 km más arriba de las salinas del Salero. En la vega de las Casas del Río el cauce está llevado a mano al río de la foto, porque el programa se iba por una acequia. "
               "De este embalse no he encontrado publicada la tabla oficial de cota y volumen para comprobar la curva por fuera; lo que sí casa es la superficie a embalse lleno: "
               f"{ha_s} ha en el mapa y 1.732 según la Confederación.",
    zonas=dict(boton="Aguas de Murcia", leyenda=[["#6e46be", "Región de Murcia (Moratalla): licencia y normas de pesca de Murcia"]],
               ficha={"2": "<p><b>Aguas de la Región de Murcia.</b> Casi todo el Cenajo es de Albacete, pero la orilla derecha pegada a la presa es del término de Moratalla: "
                           f"lo morado son esas {HA_MU} hectáreas (de {ha_s} con el embalse lleno). Ahí la pesca se rige por las normas de Murcia y hace falta su licencia; "
                           "no he encontrado ningún convenio entre las dos comunidades para este embalse, y la orden de pesca vigente de Murcia no la he podido abrir: mírala antes de pescar en esta esquina. "
                           "El límite sale de OpenStreetMap y puede irse unas decenas de metros.</p>"}),
    normas=dict(rev="02-01-2027", motor=None, hoy=NAV, bloques=[
        dict(t="Navegación y mejillón cebra: Confederación Hidrográfica del Segura",
             f="Comunicación de la Comisaría de Aguas de 5 de julio de 2022 sobre el Cenajo y Camarillas, nota de prensa de 20‑09‑2022, plan de choque contra el mejillón cebra 2022/23 "
               "con su protocolo de limpieza (noviembre de 2022) e informes anuales de seguimiento de 2024 y 2025",
             url="https://www.chsegura.es/export/sites/chs/descargas/servicios/oficinavirtual/docsdescarga/report_comunicacion_embalse_del_cenajo_y_embalse_de_camarillas.pdf",
             p=[
                "EL CENAJO TIENE MEJILLÓN CEBRA. Desde el 5 de julio de 2022 la Comisaría de Aguas lo tiene como «navegable en régimen de confinamiento»: la embarcación que entra aquí "
                "no puede usarse después en otras aguas sin pasar antes por la limpieza.",
                "ENTRADA Y SALIDA ÚNICAS: solo se puede entrar al agua y salir de ella por el acceso que hay junto a la aldea de El Cañar, en Socovos. En el mapa va como «Bajada de El Cañar», "
                "con una salvedad: los documentos que he leído no dan las coordenadas del acceso, y la marca está en el brazo del embalse más cercano a la aldea, por donde bajan las rodadas en las fotos.",
                "LIMPIEZA OBLIGATORIA al salir, después de navegar o de flotar, en la estación oficial: la del Camping y Casas Rurales «El Cañar» (UTM 597.573; 4.246.335). "
                "El protocolo de la Confederación pide agua caliente a presión (60 °C y 160 bar), desinfectar con lejía muy rebajada (5 mg de cloro libre por litro, diez minutos de contacto) "
                "y dejar secar de 10 a 20 días. Vale igual para patos y piraguas.",
                "DECLARACIÓN RESPONSABLE de navegación ante la Confederación. Según el plan de choque de 2022/23, quien navega en el Cenajo pone en ella el número de serie de la embarcación "
                "y lleva la matrícula con fondo rojo.",
                "SI PESCAS DESDE LA ORILLA, el protocolo te pide que colabores por tu cuenta: limpiar y secar bien todo lo que se haya mojado antes de ir a otras aguas.",
                "CÓMO VA LA PLAGA: aparecieron larvas en 2022; en 2024 ya había adultos (en cuatro de las seis campañas de ese año, con 2,2 larvas por litro de media) y el informe de 2025 "
                "habla de «presencia continua de adultos» (1,5 larvas por litro). Camarillas, el embalse de aguas abajo, está cerrado a la navegación desde 2022; "
                "en octubre de 2025 salieron larvas también en la Fuensanta, río arriba.",
                "LO QUE NO HE ENCONTRADO: las instrucciones de navegación de 2024 en adelante. No sé si sigue el confinamiento tal cual o si, con los adultos, el Cenajo se ha cerrado como Camarillas. "
                "Tampoco he encontrado para este embalse límites de motor o de velocidad ni una distancia de seguridad a la presa (por eso el mapa no pinta círculo en la presa). "
                "Pregunta a la Comisaría de Aguas del Segura antes de venir con barca o con pato."]),
        dict(t="Pesca: Castilla‑La Mancha (casi todo el embalse)",
             f="Orden 20/2026, de 4 de febrero, de vedas de pesca (DOCM 12‑02‑2026) y folleto de pesca de 2026 de la Junta",
             url="https://www.jccm.es/index.php/servicios/tablon-de-anuncios/descarga/31980/36340",
             p=[
                f"Casi todo el embalse es de Albacete (Férez, Socovos y, junto a la presa, Hellín): {ha_clm_s} de sus {ha_s} hectáreas. Ahí vale la licencia de Castilla‑La Mancha. "
                f"Las {HA_MU} hectáreas de la orilla derecha pegadas a la presa son de Moratalla (Murcia): van en morado en el mapa y tienen su bloque aparte.",
                "Black bass, lucio y carpa: AUTORIZADOS (el anexo III de la orden nombra el embalse del Cenajo).",
                "Lucioperca y alburno: el Cenajo NO está entre sus zonas autorizadas (en esta parte de la región lo están el Júcar, el Cabriel y los embalses de Talave y Camarillas).",
                "Especies exóticas (artículo 5.3): solo se pescan en las zonas del anexo III, y tenerlas o llevarlas, siempre muertas. Si sacas una fuera de sus zonas autorizadas "
                "(aquí, una lucioperca o un alburno), hay que sacrificarla: no se devuelve al agua.",
                "BARBOS y demás ciprínidos autóctonos: en Albacete solo se pescan sin muerte, menos en los embalses de la Fuensanta y del Cenajo, donde se pueden llevar 6 barbos por pescador y día "
                "(artículo 7). Talla mínima del barbo, 18 cm.",
                "AGUA NO TRUCHERA: se pesca todo el año. El Segura es truchero desde que entra en la provincia hasta el puente de Híjar, en Férez (anexo IV), que es justo donde empieza el embalse: "
                "del puente para arriba rigen las normas de trucha, y en aguas trucheras no se pesca desde embarcación.",
                "CEBOS: prohibidos el pez vivo y cualquier cebo vivo de peces, cangrejos o moluscos, y las especies exóticas muertas (artículo 4). Cebar el agua se puede, por ser embalse no truchero, "
                "con materia vegetal y asticot.",
                "Cangrejo rojo: la orden lo veda del 1 de febrero al 31 de mayo. No he comprobado si el Cenajo está entre las zonas donde se autoriza.",
                "PATO: para la pesca, la orden no cuenta como embarcación los «patos» (flotadores individuales sin propulsión). Para el mejillón cebra sí cuenta: hay que limpiarlo al salir "
                "(mira el bloque de arriba).",
                "EL COTO «CENAJO» (CI‑7) no es el embalse: es un coto intensivo de trucha arcoíris en el río, de la presa a la Casa del Hondón (8 km aguas abajo), con 20 permisos diarios, "
                "que gestiona la Región de Murcia.",
                "No he leído en la orden el horario, el número de cañas ni si se puede pescar de noche: míralo antes de ir. El 2 de enero de 2027 todavía no estaba publicada la orden de 2027: "
                "esto es lo de 2026.",
                "Es lo que he leído en la norma; no lo he contrastado con los agentes ni con la guardería."]),
        dict(t="Pesca: Región de Murcia (orilla derecha junto a la presa)",
             f="Orden de 14 de abril de 2021 de vedas de pesca fluvial (BORM 20‑04‑2021), leída en una base de datos jurídica. La orden vigente no la he podido abrir",
             url="https://cazaypesca.carm.es/",
             p=[
                f"Las {HA_MU} hectáreas moradas del mapa, en la orilla derecha junto a la presa (término de Moratalla), son aguas de la Región de Murcia: para pescar ahí hace falta la licencia de Murcia. "
                "No he encontrado ningún convenio entre las dos comunidades para este embalse.",
                "NO HE PODIDO LEER LA ORDEN VIGENTE de Murcia: ni su boletín oficial ni su web de caza y pesca dejan abrirla desde aquí. Lo que sigue es de la orden de 2021 y puede haber cambiado.",
                "En 2021 las especies pescables autóctonas eran el barbo gitano, la boga de río, el gobio y el carpín. De las exóticas, la carpa y el cangrejo rojo se podían pescar en todas las aguas; "
                "el black bass, en el Segura desde la presa del Cenajo, en «varios embalses» y en el canal del trasvase; el lucio, del Cenajo al azud de Ojós. "
                "No he podido confirmar que el embalse del Cenajo esté entre esos embalses.",
                "OJO: aquella orden prohibía devolver al agua las especies exóticas (artículo 3.2).",
                "Si vas a pescar en esa esquina, mira antes la orden de este año en el Boletín Oficial de la Región de Murcia o pregunta en su oficina de caza y pesca."]),
        dict(t="Lo que se sabe del sitio",
             f="Ficha del embalse y galería histórica de la Confederación Hidrográfica del Segura, informes de mejillón cebra de la Confederación, guía «Pantanos y duelos» del Ministerio, "
               "boletín hidrológico, mapa antiguo y fotos aéreas del IGN",
             url="https://chsegura.es/en/cuenca/infraestructuras/embalses/Cenajo-Reservoir",
             p=[
                "LA PRESA, sobre el Segura, es de gravedad, de hormigón en masa (525.000 m³), con 84,2 m de altura sobre el cauce y una coronación de 201 m de largo y 8,1 de ancho, a la cota 437,2. "
                "El aliviadero va en el centro, con tres vanos de 11 m y compuertas Taintor. Nivel máximo normal, cota 433,4 (437 hm³ y 1.732 ha); nivel de avenidas, cota 435,0 (466 hm³); "
                "cota mínima de explotación, 355,8. Es del Estado (Confederación del Segura) y sirve para regular el río, para riego y abastecimiento, y para frenar las avenidas, "
                "coordinada con la presa de la Fuensanta, 62 km río arriba. Recoge una cuenca de 2.602 km².",
                "HISTORIA: la proyectó y dirigió el ingeniero Rafael Couchoud Sebastiá. Las obras fueron de marzo de 1947 al 31 de diciembre de 1960; la recepción provisional, el 29 de junio de 1962, "
                "y la inauguración, el 6 de junio de 1963. Junto a la presa se levantó un poblado para los obreros, con su ermita de Nuestra Señora de los Desamparados (1950). "
                "La guía «Pantanos y duelos», del Ministerio, cita el Cenajo entre los embalses que se hicieron con trabajo forzado de presos, sin dar más detalle.",
                "FORMA: la presa está en el este, en una cerrada entre Hellín y Moratalla, y el embalse sube hacia el oeste y el noroeste 31 km por el agua, según la Confederación, "
                "con 72 km de orilla, hasta el puente de Híjar. Por municipios (con los límites de OpenStreetMap y el embalse lleno): la mitad de arriba es de Férez (unas 900 ha) "
                "y la de abajo, de Socovos (unas 750); junto a la presa, la orilla izquierda es de Hellín (24 ha) y la derecha, de Moratalla (53 ha), ya en Murcia.",
                "CASI NUNCA SE LLENA: desde 1988 lo más alto fueron 396 hm³ (el 91 %) en abril de 2013. De 1988 a 2009 no pasó del 48 %; de 2010 a 2015 estuvo alto (entre el 34 y el 91 %), "
                "y desde 2016 anda entre el 6 y el 65 %. Lo más bajo, 4 hm³ (el 1 %) en octubre de 1995; bajó de 10 hm³ también en 1994, 1996 y 2003. "
                "En 2024 estuvo entre 44 y 87 hm³ (del 10 al 20 %); en 2026 subió de 89 hm³ en enero a 278 (el 64 %) en septiembre, y a 22 de diciembre tenía 213 (el 49 %). "
                "Por eso lo que quedó debajo asoma a menudo.",
                "ALCANTARILLA, LO MÁS GRANDE QUE QUEDÓ DEBAJO: un caserío de la orilla derecha, a unos 9 km de la presa en línea recta, que el mapa antiguo rotula en negrita, con ermita, molino y acequia. "
                "En la foto de 1956‑57 es una docena de naves y edificios alargados con patios, en unos 350 por 220 m. No he encontrado ninguna fuente que diga qué era ni qué fue de su gente. "
                f"El suelo de las naves está entre las cotas 403 y 419: empiezan a asomar cuando el embalse baja del {pct(419)} % y quedan todas en seco hacia el {pct(403)} %. "
                "En las fotos de 2018 y 2024, con el embalse al 17 %, se ven los cimientos, con hileras largas de cuartos pequeños, y un edificio suelto con las paredes en pie "
                "justo donde el mapa dibuja la ermita. El molino, más bajo (cota 394), seguía tapado.",
                "LO DEMÁS QUE TAPÓ EL AGUA va como marca en el mapa, puesto donde se ve en la foto de 1956‑57: la Casa de la Alcantarilla, la Casa del Vado, los tres Cortijos de Aguacaliente "
                "(de dos se ven los recintos de paredes con el embalse al 17 %), dos presas de riego «de la Alcantarilla» y la «de la Casa del Río», la Casa del Puente, "
                "las salinas del Salero (con su fábrica de sal; un recinto de paredes asomaba con el embalse al 12 %, en 2006) y las Casas del Río, una cortijada con molino harinero en medio de una vega "
                "que queda a 48 m con el embalse lleno. Las tres presas de riego solo las sitúa el mapa antiguo o se ven mal en la foto: su sitio puede irse de 50 a 100 m.",
                "EL PUENTE DE LA ALCANTARILLA: el mapa antiguo dibuja el puente por el que la carretera de Hellín cruzaba el Segura, en una angostura de roca entre la vega de Alcantarilla "
                "y el cerro de la Casa del Puente. Queda a unos 40 m con el embalse lleno y no ha salido en ninguna foto (la más baja ahí, la de 2006, tiene el agua en la cota 396): "
                "no sé si sigue en pie ni a qué altura está el tablero. Con el embalse por debajo del 15 %, pasa por ahí con cuidado.",
                "ORILLAS: la única entrada autorizada para embarcaciones es la de El Cañar, y con el embalse bajo el agua queda lejos del final del camino (a más de 1 km con el 50 %). "
                "No he repasado qué otras bajadas hay ni he encontrado publicada ninguna rampa.",
                "LO QUE NO HE ENCONTRADO: la tabla oficial de cota y volumen, las instrucciones de navegación de 2024 en adelante, una distancia de seguridad a la presa, "
                "la orden de pesca vigente de Murcia, qué era exactamente el caserío de Alcantarilla y si el puente viejo sigue en pie."]),
    ]))
json.dump(F, open(d0 + "ficha.json", "w"), ensure_ascii=False, indent=1)
print("ficha escrita", sum(len(b["p"]) for b in F["normas"]["bloques"]), "párrafos; ha", HA, "Murcia", HA_MU, "; valle", HA_VALLE, "ha; z_min oficial", round(ZMIN, 2), "; pct 419:", pct(419), "pct 403:", pct(403), "pct 394:", pct(394), "pct 396:", pct(396))
print(F["nota_fondo"])
