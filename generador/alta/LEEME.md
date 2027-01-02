# Alta de un embalse nuevo

Programas que montan un embalse desde cero. Se ejecutan desde esta carpeta, con el embalse en `dat/<id>/marco.json`
(clave del boletín, capacidad, cota de lleno, cauce y situación de la presa) y `dat/<id>/ficha.json` (nombre, normas, fotos).
Si el embalse tiene tabla oficial de cota y volumen, va en `bd/curvas_oficiales.json` y en el `curva_oficial` de su marco.json: con ella
la cota de cada orilla y la de la barra de nivel de la app son las oficiales.

1. `prepara.py <id>`: presa, marco, relieve láser del IGN (WCS), agua del día del vuelo y fotos de cada año.
2. `corre_sat.py <id> s2` y `corre_sat.py <id> landsat`: orillas de Sentinel‑2 y Landsat (`corre_todo.sh <id>` hace 1 y 2; `cola.sh` encadena varios).
3. `fondo.py <id>`: fondo por satélite atado al láser y a la curva de volumen del boletín.
4. `monta_a.py`, `monta_b.py`, `monta_c.py`: fondo.png, curvas, formas, cauces, caminos, accesos, islas, puentes y zonas.
5. `monta_sol.py <id>` y `monta_temp.py <id>`: mapas de sol y de temperatura del agua; los dejan en `out/<id>/paq/` y van en el paquete.
   Hay que pasarlos antes del paso `paq` de `monta_d.py`. `monta_temp.py <id> --perfil` enseña cuánto se aparta el agua según la
   distancia a la orilla, corregida y sin corregir: sirve para comprobar en otro embalse que la corrección de la orilla sigue valiendo.
6. `monta_d.py <id> fotos,datos,mini,paq,lista`: fotos de fondo, datos.json, miniatura, paquete y archivos.json, en `out/<id>/`.
7. `monta_estr.py <id>`: estructuras del fondo (puntas, pozas, collados, barras y curvas del cauce), en `out/<id>/estr.json`.
   Necesita el `datos.json` del paso anterior. Las bocas de arroyo no van aquí: las calcula la app.
8. `alta_app.py <id>`: lo copia a los dos repositorios (carpeta del embalse, EMBS, sw.js, embalses.json, hist.json, alt, nivel/mapa.json
   y las estructuras en `estr.json`).
9. `p/val_nuevo.py <id>`: comprueba el paquete ya copiado tal como lo lee la app (huellas, que la cota quepa en la escala de fondo.png,
   que el agua crezca con el nivel y que el volumen del mapa a cada cota cuadre con la curva). Si dice MAL, no se publica.
10. `version.py <versión> "<novedad>"`: sube la versión de la app. Después, pruebas (`p/ver_app.py <id>`) y push a `main`.

`rehace.sh <id>` encadena los pasos 4 a 7 después de tocar el fondo o la configuración (deja el registro en `dat/<id>/rehace.log`).

Lo que quedó bajo el agua (pueblos, puentes, molinos, caminos) se escribe a mano en `dat/<id>/extras.py`, que genera `extras.json`
(lo lee `monta_c.py`). Se saca de los mapas antiguos del IGN (`p/teselas.py`), se busca en las fotos de cada vuelo (`p/cand_fotos.py`)
y se comprueba pintándolo sobre la foto (`p/ver_extras.py`). Lo leído y de dónde sale queda en `dat/<id>/extra_notas.md`.
En un embalse con mucha huerta sumergida (Mequinenza) `p/mtn_rojo.py <id>` saca los edificios (cuadrados rojos) del mapa 1:50.000 antiguo que caen
dentro del lleno y `p/mtn_hoja.py <id> <inicio> <cuántos>` hace hojas con el mapa y la foto de 1956 de cada uno. El mapa se va entre 30 y 100 m:
van uno a uno, con la posición de la foto, solo las obras que se reconocen; el resto, agrupado por caseríos con un margen de 100 m.
Los rótulos hay que leerlos en recortes grandes del mapa (`p/zona.py <id> x0,y0,x1,y1 2 sal.jpg mtn`), no en las hojas. Mirar también las fotos
recientes con el embalse bajo y con el embalse lleno: lo que sigue en pie (muros dentro del agua) es lo que más importa.
`cota_foto.py <id> <foto>` dice a qué cota estaba el agua en una foto; `p/puente_s2.py` saca la cota de la parte alta de una obra
(campo `za` de la marca: la app dice cuándo asoma). `p/fichas_duero.py` escribe las fichas de los embalses del Duero.

Vaciar hasta 0: en la app la barra del agua baja hasta 0 y, por debajo del nivel que tenía el embalse en la foto reciente (`foto.cota` de
datos.json), se ve la foto de antes de la presa. Qué foto vale lo dice el campo `antes` de ficha.json, que `monta_d.py` pasa a datos.json:
`["f1956"]` si el vuelo de 1956 es de antes de la presa; `["f1956", cota]` si pilló el embalse llenándose (vale por encima de esa cota y por
debajo va el relieve); `[null]`, o sin campo, si no hay foto en seco (solo relieve). Se decide mirando la foto con las curvas encima:
`p/antes_nivel.py f1956 /home/user/alta/out/<id>` mide el nivel del agua de la foto y `p/antes_hojas.py f1956 /tmp/antes/h /home/user/alta/out/<id>` la pinta para comprobarlo
a la vista (la medida sola falla a veces). Los 101 embalses publicados antes del 01-01-2027 no llevan el campo: van en la tabla `ANTES` de
index.html, que sale de `p/antes_tabla.py`. La curva de datos.json puede acabar donde acaba lo medido: la app la sigue hasta 0 con la forma del fondo.

Con tabla oficial de superficies (`superficie_ha` en `curva_oficial`; si no, se deriva de los volúmenes), `monta_a.py` reparte en altura la orilla de satélite
como dice la tabla (paso 4b): la celda que ocupa el puesto n de más honda a más somera toma la cota bajo la cual la tabla, descontado lo que no se toca,
da n celdas. Hace falta porque las celdas de 15 m a medio mojar cuentan como tierra y bajo los árboles el satélite no ve el agua: la orilla sale alta.
Topes por celda: el agua del vuelo láser menos 10 cm por arriba y, en las colas, el cauce por abajo; lo que acaba a más de 1 m de lo que decían las imágenes
queda como estimado (rayado). Se quita con `"orilla_oficial": false` en marco.json. El resultado va en `a.json` (`orilla_oficial`) y se comprueba con la
hipsometría de `monta_d.py` (`dmax` es la diferencia máxima de superficie con la curva, en %).

Tierra aplanada: a veces el relieve del IGN trae como agua (plano, a la cota del lleno) una isla o un soto que ninguna imagen ha visto mojados.
`lib/tierra_plana.py` los busca en `monta_a.py` y les pone la altura del modelo Copernicus de 30 m (`lib/copdem.py`); salen como tierra y se cuentan en el registro.

Cambio de tabla oficial a mitad de serie (Mequinenza, 01-10-2023): la ficha del embalse en `bd/curvas_oficiales.json` lleva `antes` (fecha `hasta` y el
`polinomio` de la curva anterior) y `lib/esc.py` pasa los volúmenes del boletín anteriores a cota con la curva antigua y de ahí a volumen con la nueva.

ficha.json: además de lo dicho, `presaR` (radio en metros del círculo de la presa; 200 por defecto) y `presaQ` (qué está prohibido dentro, si no es navegar:
por ejemplo «no pescar desde barca»).

Sin láser (Alcántara): cuando el relieve del IGN trae el embalse aplanado a su nivel de lleno (`"aplanado": true` en marco.json; lo pone `prepara.py`)
no hay láser al que atar las orillas. Entonces el terreno de referencia es el radar Copernicus de 30 m (`lib/copdem.py`) y, si no hay tabla oficial de cota
y volumen, `lib/tabla_propia.py` hace una (parte del lleno y su contorno, resta la superficie de agua de las imágenes y se contrasta con Copernicus); queda en
`curva_oficial` con `"propia": true` y con ella el paso 4b se apaga. `lib/limpia.py` quita de cada imagen las zonas que dan por seco lo que con menos embalse
está mojado (niebla, brillo del sol, helecho de agua), las colas se miden con los dos satélites (`lib/rio_cola.py`) y `prepara.py` saca del vaso el agua
aplanada a más de 3 m sobre el lleno, que es de otro embalse pegado a la cola. En la parte honda sin medir, marco.json admite `"cauce56_modo": "liso"`
(traza el río de 1956 por la lisura de la foto; va mejor que «lo más oscuro» cuando hay umbrías), `"cauce56_pasa": [[x, y], …]` (puntos por los que tiene
que pasar, para que no ataje los meandros) y `"cotas_cauce": [{"n", "celda": [x, y], "z", "f"}]` (cotas conocidas del cauce antiguo, como la que rotula el
mapa antiguo junto a un puente: el perfil baja en línea recta de una a otra). Las laderas de esa parte siguen siendo un reparto: en Alconétar quedan unos 15 m
más hondas de lo real junto al río antiguo. Mejora pendiente: pasar las curvas de nivel del mapa antiguo.

Zonas sin navegar: cada entrada de `limites_navegacion` (extras.json) pinta lo que queda aguas arriba de su punto; con `hasta` (lista de puntos) la zona
acaba en ellos, y `tipo` dice el color (1 rojo, todo el año; 3 naranja, con fechas, que se cuentan en `zonas` de ficha.json). `zonas_poligono` pinta una
zona por su contorno en UTM (un parque nacional). `pois_cambia` admite `a: [x, y]` para llevar a su sitio una marca automática mal situada.
`p/mtn_rotulos.py` y `p/foto_recortes.py` hacen hojas de recortes del mapa antiguo y de las fotos de cualquier año alrededor de una lista de puntos.

Sin tabla oficial y con láser (Alarcón): `fondo.py` mide sobre el láser la orilla de cada imagen y compara cuánto crece el volumen del boletín
con el que sale del relieve (`zV.pend` en fondo_info.json, por satélite en `pend_escenas`). Si no da 1 (en Alarcón 0,949 con 98 imágenes, igual
con Sentinel que con Landsat), la tabla de la presa no casa con el láser: la curva sigue a las imágenes (`zV.pend_usada`), el lleno sale de
llevarla hasta la capacidad oficial y el mapa guarda más o menos agua que esa capacidad. `monta_d.py` lo cuenta en la ficha y lo deja en
`hipso.pend` y `hipso.v0` de datos.json; `p/val_nuevo.py` descuenta esa parte esperada y vigila lo demás. El desfase entre cotas oficiales y
alturas del IGN (`off` en marco.json: cota oficial de lleno menos la del lleno en el relieve) se comprueba con la coronación de la presa
(cota oficial frente a la altura del relieve en los estribos). `lib/agua_laser.py` (`quita_pozos`) quita del relieve los pozos falsos (hoyos
sueltos de varios metros que no ve mojados ninguna imagen).

Repaso de los cuadros rojos del mapa antiguo: `p/mtn_rojo.py` da por edificio todo lo rojo, y en un valle con carretera general y molinos con
«fábrica de luz» (Alarcón) dos tercios eran trozos de carretera y puntos de líneas eléctricas en fila. `p/rojo_zonas.py <id> <carpeta>` junta
los cuadros por zonas con su número y `p/rojo_caja.py <id> x0,y0,x1,y1 salida.jpg` recorta una; `p/mtn_vaso.py` hace teselas del mapa con la
orilla del lleno encima. Cota de un puente o una calzada vieja: la del tablero en el láser de 5 m (el relieve suele conservar los terraplenes)
y dos fotos de años distintos, una con la obra en seco y otra con el agua encima; va en `za` (cota oficial) y `zam` (margen) de la marca.
Foto de fondo: `cota_foto.py <id>` mide el agua de cada vuelo; «otros niveles» en unos trozos suele ser el río de una cola o un brazo
retenido, no otro día de vuelo (comprobarlo pintando la foto con las curvas). Si el vuelo de 1956 pilló el embalse más alto que la foto de
fondo, `antes` va a `[null]`.

Relieve con rellenos a la cota nominal (Iznájar): donde el láser no dio eco, el modelo del IGN pone la cota nominal del embalse (422,0 m, un metro
sobre el lleno). `lib/agua_laser.py` lo arregla en `prepara.py`: `relleno_nominal` baja a la lámina del día del vuelo las manchas planas a esa cota
metidas en ella (289 ha) y `motas_nominales` rellena con lo que las rodea las celdas sueltas a esa cota en lo que estaba en seco (agujas de hasta
40 m). `lib/compone.py` `nivel_vuelo(..., ppal=)` deja las pozas del río de la cola solo para sus orillas. Cambio de capacidad sin ninguna de las dos
tablas publicada (981 → 920 hm³ en octubre de 2022): `antes` de `bd/curvas_oficiales.json` admite `pares` (volumen de antes, volumen de ahora a igual
cota del agua) y `lib/esc.py` pasa con ellos la serie vieja. `fondo.py` hace además un empalme con el láser: si en los 6 m de encima del agua del vuelo
el satélite se aparta 0,3 m o más del láser, descuenta eso mismo por debajo, apagándolo con la profundidad (`"empalme": false` en marco.json lo quita;
en Alarcón, Mequinenza, Ricobayo y La Serena no llega al umbral). Sin tabla oficial, `off` y `zfull_ign` se escriben a mano en marco.json y se
comprueban con un dato del SAIH (cota y volumen del mismo día).

Norma de pesca por tramos de orilla (Iznájar, anexo V.2 de la orden andaluza): `dat/iznajar/tramos_pesca.py` lleva cada extremo de tramo a la orilla
del embalse lleno, une los dos por la orilla de tierra firme (las islas no cuentan) y da cada celda de agua al tramo cuya orilla tiene más cerca; lo
que no es de ningún tramo va a `sin_pesca.npy`. `zonas_mascara` de extras.json (`{n, npy, tipo, suave}`) pinta en `monta_c.py` una máscara así; con
`suave` va en tono claro y con línea fuerte solo donde toca al agua libre, para que una mancha de medio embalse no tape el fondo. Se pinta lo
prohibido y no lo permitido porque la app baja de puesto en «Dónde empezar hoy» los sitios que caen en zona y avisa por GPS al entrar. La franja de
150 m frente a cada tramo no se pinta (depende de la orilla del día): va dicha en la ficha.
Desde Guadalcacín II el programa es común: `python3 p/tramos_pesca.py <id>` lee `dat/<id>/tramos_def.json` (`tramos`: clave, descripción, punto de
inicio, punto de fin, condición y largo oficial; `z_orilla`: altura del IGN de la orilla sobre la que la norma tomó sus puntos, cuando no es la del
embalse lleno: en Guadalcacín los doce puntos caen a menos de 15 m de la orilla de la cota 92 y a 20-200 m de la del lleno). Escribe `sin_pesca.npy`,
`tramos.json` y `tramos.png`. El de Iznájar sigue con su programa propio. Las marcas de los tramos van como tipo `zpesca` (capa «Zonas de pesca y
rampas»), con `u` (clase) y `src` (fuente), que `monta_c.py` deja pasar; como `conf` caían en «Límites y confluencias» y nadie las veía. En
`zonas_mascara`, `suave` admite un número: es la opacidad (de 0 a 255) en vez de 85, para cuando la zona es casi todo el embalse (Guadalcacín: 45).

Embalse sobre un pantano anterior (Guadalcacín II, 800 hm³, sobre el de 77 hm³): `"serie_desde": "AAAA-MM-DD"` en marco.json hace que `monta_d.py`
saque la estadística de niveles solo desde esa fecha (el boletín sigue al pantano viejo hasta 1995). `"presa_marca": [x, y]` pone la marca «Presa» de
la app donde se diga (el desagüe del relieve caía en la presa vieja). `"lleno_de_fondo": true` hace que `lib/compone.py` tome el lleno de
`fondo_info.json` (`z_full`) aunque no haya curva oficial: sirve cuando la capacidad del boletín no coincide con la de la cota nominal (la tabla del
plan hidrológico da 826,6 hm³ a la cota 102 y el boletín 800). La presa vieja sigue entera bajo el agua: su coronación y sus torres se fecharon con
la foto de 2008 (embalse al 17 %) y la cota del tablero del puente viejo salió del láser de 5 m, como en Alarcón.
Símbolos del mapa antiguo: en `mtn_rojo.json` los de 100 px o más son cuadros de edificio y los de menos de 62, trozos de carretera o puntos sueltos;
sirve para separarlos por programa. `p/foto_recortes.py` admite un último argumento de metros por píxel para recortes con más detalle.

Embalse llano con el mapa antiguo anterior a la presa (embalse del Ebro): tres cosas de marco.json. `"piso_rango": n` baja el suelo de lo medido
por satélite del quinto nivel más bajo (lo normal, 4) al que se diga (1 = el segundo), cuando las imágenes más bajas se han mirado una a una y
están limpias: en el Ebro eran 505 ha más medidas. `"cotas_cauce"` ancla la cota del eje del valle estimado (en cota oficial) y `"cotas_mapa"`
(`[{n, celda, z}]`, con `"cotas_mapa_dif"`, lo que el mapa antiguo queda por encima del relieve del IGN, medido en puntos llanos con relieve
medido, y `"cotas_mapa_radio"`, 600 m) sujeta el fondo estimado a las cotas que rotula el mapa: `monta_a.py` lo corrige con un peso gaussiano
y apunta en el registro cada punto antes y después. Con eso el volumen bajo el suelo ya no cierra con el boletín, y `monta_d.py` lo dice en
la nota del fondo. En ficha.json, `"antes": ["mapa"]` hace que al vaciar salga el mapa antiguo donde la foto reciente tiene agua (la app
lo explica en `antNota`): solo vale si el mapa es anterior al embalse, y hay que comprobarlo hoja a hoja con `p/mtn_rotulos.py`.
`p/anios.py <id> x y radio mpp salida.jpg capa1 capa2…` pone un mismo sitio en fotos de varios años, en fila: comparándolas con
`cota_fotos.json` sale entre qué cotas está lo alto de una obra (pilas del puente de Noguerol, espigón de Horna) cuando el láser no la vio.
Los tipos de marca de `extras.json` tienen que ser los de `TIPOS` en index.html (edif, puente, isla, cerca, arbol, conf, alto, roca, canto,
zpesca): `monta_c.py` se para si no. Embalse en dos comunidades: la máscara de una de ellas sale de los límites de OpenStreetMap que baja
`prepara.py` (`dat/ebro/extras.py`, función `cantabria`), va como `zonas_mascara` y la comunidad nueva se añade a `ZP` en mas.js.

Embalse que el láser pilló cerca de su máximo histórico (Negratín): `fondo.py` mide el corrimiento y el empalme del satélite con el láser solo
hasta el quinto nivel más alto que han visto las imágenes (`z_escena_alta` en fondo_info.json). Por encima de ese nivel las celdas «mojadas»
son fallos de las máscaras: daban un falso «satélite 2 m bajo» y el empalme subía hasta 2,5 m el fondo de justo debajo del agua del vuelo.
Si la franja que se puede medir tiene menos de 2 m, el empalme no se hace (`empalme_sin_franja`). `"piso_franja": true` en marco.json sirve
cuando la imagen más baja se ha mirado y está limpia: lo que solo ella vio seco (141 ha aquí) se reparte entre su orilla y la del segundo
nivel según la distancia a cada una, y `monta_a.py` lo deja como estimado (rayado), porque se sabe entre qué dos cotas está y no la de cada
punto. Obra hundida que no sale en el láser ni se distingue en las fotos: `p/puente_s2.py <id> x0,y0,x1,y1 salida.json` compara, en cada
imagen de Sentinel-2, el infrarrojo sobre la línea de la obra con el de dos paralelas a 40 m y enseña entre qué niveles asoma (puente viejo
de Zújar a Pozo Alcón: lo alto hacia 610,2 m del IGN). Las posiciones del mapa antiguo se van aquí hasta 125 m y no siempre hacia el mismo
lado: cada marca dice si su sitio es el de la foto de 1956 o el del mapa. Las capas de `wms/pnoa-historico` de 2008, 2019 y 2022 van en
mayúsculas (`PNOA2022`; en minúsculas el servidor da error). La normativa del plan del Guadalquivir (artículos 13 y 59 y apéndice 16, con
la tabla de navegación embalse a embalse) está en PDF en www.miteco.gob.es (`normativa_ph_guadalquivir_tcm30-552976.pdf`) y se lee con
pdftotext. En los nombres de puentes, `monta_c.py` pone «sobre la» cuando el cauce es rambla, rivera, garganta, cañada y parecidos.

Embalse en cañón (Las Portas): el satélite falla aquí 3,7 m de media contra el láser (orillas muy pendientes). En marco.json, `margen_sat` y `margen_sat_por` cambian el margen que dice la app y la frase de la nota de fuentes; `alisado_sat` (1.5 celdas; por defecto 0.7) alisa lo medido por satélite a medio punto de Landsat para quitar los escalones de 30 m, con lo nunca visto en seco como apoyo por abajo a la cota del nivel más bajo medido. El desfase de cotas salió de la coronación (explanadas de los estribos en el relieve de 5 m frente a la cota oficial): `off`, `zfull_ign` y `lleno_por`, la frase que dice de dónde sale el lleno. La curva se comprueba con las fotos aéreas: `GetFeatureInfo` de `wms-inspire/pnoa-ma`, capa `OI.MosaicElement`, da el mes del vuelo más reciente (aquí 2023-07), `cota_foto.py` la cota del agua en la foto y el boletín de ese mes el volumen. La capa `infoVuelos` de `wms/pnoa-historico` (INFO_FORMAT text/html) dice qué vuelos hay en un punto. `piso_rango` 1 porque las dos imágenes más bajas de Sentinel-2 (agosto de 2021) coinciden. La orden de pesca de Galicia da límites y tramos con coordenadas UTM del huso 29 (pasarlas al 30 con pyproj); la normativa del Miño-Sil está en PDF en www.miteco.gob.es (`normativa_ph_mino-sil_tcm30-552972.pdf`). Cuenca `minosil` y comunidad `gal` añadidas a la app.

Relleno a una cota nominal que no es la del lleno (Tranco de Beas): el relieve del IGN traía casi todo el embalse aplanado a 638,5 m, con el
lleno en 641,5 y el agua del día del vuelo a 614; `prepara.py` tomaba ese llano por el agua del vuelo y tiraba todo el láser de en medio.
`"nominal_ign": 638.5` en marco.json le dice la cota del relleno (por defecto, la del lleno). Pista: el paso «agua» da un agua del vuelo
mucho más alta que las orillas que se ven en el relieve. En este embalse el mapa antiguo es anterior a la presa (`antes: ["mapa"]`), la
escala de cotas se ató con un par de cota y volumen de un informe del Ministerio (`off` +0,5) y el nivel al que una isla queda unida a
tierra sale del relieve montado (componentes de tierra al ir bajando el agua; va explicado en `dat/tranco-de-beas/extras.py`). Comprobar
siempre con la foto de 1956 y el láser si un pueblo «hundido» quedó de verdad bajo el agua: las casas de Bujaraiza están a ras del lleno o
por encima. El embalse es agua truchera (anexo III de la orden de pesca de Andalucía): solo trucha sin muerte y, en ocho embalses, carpa
(artículo 8.5); mirar ese anexo antes de escribir la ficha de un embalse de sierra.

Embalse encajado con sombras (Belesar, en curso): `"luz": true` hace que `prepara.py` guarde las normales del relieve (`lib/luz.py`,
`luz.npz`) y que `lib/mascaras.py` divida el infrarrojo por la luz que recibe cada ladera, quite las celdas en sombra cerrada y descarte
las escenas con el sol por debajo de 25° (`luz_suelo`, `luz_sombra`, `luz_sol_min`). En `fondo.py`, `peso_seca` (0.5) y `s2_hueco` (0.6)
se leen del marco. Tabla propia (`lib/tabla_propia.py`) cuando no hay niveles medidos sobre Copernicus: `tabla_ancla: [cota, hm3]` la
hace pasar por un punto oficial y `tabla_sup_llena` (ha) le da la superficie oficial a embalse lleno; en ficha.json, `tabla_texto`
sustituye al texto de la tabla propia en la nota de fuentes. Si el marco automático corta la cola (la lámina del IGN toca el borde),
ampliar `marco` a mano y rehacer desde `prepara.py`.

Relieve del IGN relleno casi hasta el lleno y sin tabla oficial (Mediano y Yesa, en curso): `zfull_ign` fija el lleno, `"ata_lleno": true`
hace que `fondo.py` ate la curva al lleno aunque haya unas pocas escenas en la franja de arriba, `p/nivel_alto.py` mide la cota del agua de
las escenas más altas sobre la franja de láser que queda entre el relleno y el lleno (sirve para atar `off` cuando se conoce la cota oficial
de algún día) y `lib/tabla_propia.py` descuenta en todas las pendientes el sesgo del terreno llano (`terreno(..., uniforme=True)`).
`orilla_puntos_min` (marco.json; 8 por defecto) dice cuántos puntos de la tabla oficial tienen que caer entre el suelo de lo medido y el
agua del vuelo para repartir la orilla por la tabla.

Santa Teresa (02/01 i): el láser la pilló casi llena y va con la tabla oficial del plan del Duero (`curva_oficial`), pero SIN repartir la
orilla por la tabla: `"orilla_oficial": false` con `orilla_oficial_por` (el porqué, en una frase), que pasa a `hipso.dicho` del paquete y
deja en aviso, hasta el 8 %, la diferencia de volumen en `p/val_nuevo.py`. Antes de repartir, comprobar si las orillas de las imágenes ya
casan con la cota oficial sobre el relieve de radar: aquí casaban a 20 cm y el reparto las hundía 1,7 m. Si el valle estimado no llega al
volumen oficial ni con el suelo más ancho que admite el ajuste, `monta_d.py` lo dice en la nota del fondo. Pesca de Castilla y León: las
capas WFS de la IDE de la Junta (`idecyl.jcyl.es/geoserver/pesca/wfs`: `pesca_cyl_tramos_v`, `pesca_cyl_espec_v_bbass`,
`pesca_cyl_espec_v_carpa`, `pesca_cyl_aguas_trucha`…; se leen con WebFetch) dan los tramos, los escenarios deportivo‑sociales y las masas
donde se puede devolver el black bass o la carpa; los textos comunes están en `p/fichas_duero.py`.
Foto de 1956‑57: repasarla SIEMPRE entera con `p/foto_banda.py` (teselas de la franja del vaso, con la orilla del lleno, la de una cota y
el borde de lo medido) antes de dar algo por «solo en el mapa». Ese vuelo junta pasadas de días distintos y puede traer el embalse a dos
niveles: aquí, hacia la cota 870 de Salvatierra a la cola y por debajo de la 862 (más bajo que ninguna imagen de satélite) de la presa a
Anguas, donde enseña en seco ruinas que caen en lo que el mapa da por estimado. Esas ruinas llevan `za` y `zam` con la cota deducida de la
foto, para que la app no dé por buena la hondura estimada. El mapa antiguo se desvía de 10 a 60 m y no siempre hacia el mismo lado (se
mide con `p/ver_extras.py <id> caja m_px salida.jpg mtn,AMS_1956-1957`): no aplicar un corrimiento fijo. PENDIENTE: dar forma a lo
estimado con la orilla de esa foto, porque el valle en caja pinta demasiado honda la franja pegada a lo medido (hasta 10 m hacia Anguas
y más de 15 junto a la presa).

Cenajo (02/01 j): sin tabla oficial y con el láser al 30 %. Tres cosas nuevas en los programas. (1) `monta_a.py` une las angosturas: lo
nunca visto en seco puede quedar partido por una o dos celdas donde el río es más estrecho que el punto del satélite, y el valle estimado
solo cogía el trozo de la presa (el mapa guardaba 4 de los 13 hm³ de debajo del nivel más bajo); `"une_estrechos": 0` lo quita. (2)
`fondo.py` comprueba que la curva de debajo del agua del vuelo sea coherente con las celdas: hecha con la superficie de las imágenes baja
de más (aquí el mapa guardaba un 7 % más de agua que el boletín y el nivel más bajo salía 2,5 m hondo); si la razón se aparta más de un
3 % y no hay medida mejor (curva oficial, vaso aplanado o atado al lleno), la rehace con la superficie de las celdas y lo deja en
`fondo_info.json` (`coherencia`); `monta_d.py` lo cuenta en la nota del fondo. `"curva_coherente": false` lo quita. PENDIENTE: volver a
pasar con esto el Ebro (razón 1,049) y Alarcón (1,043). (3) `"rio": "Río Segura"` en marco.json: OpenStreetMap corta a veces la línea del
río en la cola, el cauce del embalse sale sin nombre y el «río de la presa» resulta ser un arroyo de la orilla; con esa clave `monta_c.py`
lleva el nombre aguas abajo hasta la presa.
Marcas: una marca fuera del vaso se descarta siempre, ni `siempre` la salva (esa clave solo salva la regla de «a menos de 2 m del
lleno»): lo que está fuera (la estación de limpieza de El Cañar) se cuenta en el texto de una marca que sí cae dentro. En embalses que
bajan a menudo, comparar SIEMPRE cada sitio con las fotos de embalse bajo antes de escribir «no sé qué queda»: `p/anios.py <id> x y
radio_m m_px salida.jpg capa1 capa2…` pone el mismo sitio en varios vuelos, en fila, y `p/sitio56.py <id> caja salida.jpg` la foto de
1956 y el mapa antiguo lado a lado. Aquí el mapa antiguo se iba más de 100 m en un azud y daba dos cortijos donde la foto enseña tres.
Para repartir el embalse entre municipios y comunidades: `vec/divisions_division_area.parquet` (subtype `locality` o `region`), no la
memoria; la máscara de la comunidad con norma propia va en `zonas_mascara` (tipo 2) y la escribe el propio `extras.py`.
Fuentes del Segura: la ficha de la presa y los avisos de navegación por el mejillón cebra están en chsegura.es (se leen con WebFetch);
borm.es y cazaypesca.carm.es devuelven una comprobación antibot y NO se leen, así que la orden de pesca vigente de Murcia queda sin
confirmar y va dicho en la ficha. No encontradas: las instrucciones de navegación del Cenajo de 2024 en adelante ni la tabla de cota y
volumen.

Mediano (02/01 k): sin tabla oficial y con el láser al 94 %. (1) Imágenes más bajas que el suelo de lo medido: `monta_d.py` las lista
(«imágenes por debajo del nivel mínimo usado»). Aquí eran cuatro de Landsat, de 2002 y 2005; se compararon con la foto aérea de 2006
(agua = b − r > 12 sobre `vistas/pnoa2006.jpg`), casaban, y con `"piso_rango": 1` en marco.json el suelo baja del quinto nivel al segundo:
80 ha más medidas y 15 hm³ menos de valle estimado. Mirarlo SIEMPRE que esa lista no salga vacía. (2) Cota de una foto cuando
`cota_foto.py` da «sin orilla clara» (agua turbia clara): por color, con ese mismo umbral, y la cota que mejor separa mojado de seco en
las celdas medidas. Ojo: no puede dar menos que el suelo de lo medido (con el primer montaje salía justo `z_min`: era el tope, no una
medida), y no vale con dominante azul (PNOA2015). La cota de `foto.cota` es la que casa con la orilla de la foto, aunque el boletín de
esas semanas dé algo menos: la usa la app para saber dónde la foto enseña agua. (3) `p/punto_s2.py <id> x y salida.json`: señal de un
punto (una torre) en el infrarrojo de Sentinel‑2 frente al agua de alrededor, imagen a imagen. Sirvió para probar que la torre de la
iglesia asoma a cualquier nivel (78 de 79 imágenes con agua alrededor, hasta con el 99 %) y para medir la cumbrera de la nave (la señal
se dobla por debajo de una cota). (4) Puentes viejos hundidos que OpenStreetMap dibuja: `p/puente_s2.py` da a qué nivel deja de verse
el tablero; un terraplén de carretera que sobresale del relieve del mapa se mide igual y va con `pois_cambia` y `za`. El «puente» que
OpenStreetMap pone junto a una presa en curva puede ser el paso de la coronación sobre el aliviadero: mirarlo en la foto antes de darle
nombre. (5) Los porcentajes de los textos salen de la curva de la app (`fondo_sat.npz` alargada como en `monta_d.py`), no de sumar
celdas (aquí el mapa guarda un 3 % menos que la capacidad oficial, casi todo en el valle estimado), y la celda de una marca se toma con
`int()`, como `monta_c.py`: con `round()` en una cuesta salen cotas distintas de las que enseña la app. (6) `monta_d.py`: la frase de las
colas va en singular con un solo tramo o con los dos extremos iguales.
Fuentes del Ebro: instrucciones de la declaración responsable de navegación (anexo 2, con el tipo de cada embalse por el mejillón cebra)
y notas de prensa en chebro.es, folletos de pesca por cuenca en aragon.es y fichas de presas en iagua.es (todo con WebFetch). No
encontrados: altura de la torre, tabla de cota y volumen, estaciones de limpieza junto al embalse, año de terminación de la presa ni el
plan de pesca de Aragón de 2027.

Yesa (02/01 l): sin tabla oficial y con el láser al 90 %; el mapa guarda el volumen del boletín con menos de un 2 % de diferencia a
cualquier nivel. (1) `p/cota_color.py <id> [umbral] capa…`: la cota de varias fotos de una vez por color (agua = b − r > 12), con las
hectáreas de agua, la cota que mejor separa, el acierto y el tanto por ciento. Avisa cuando la cota sale en el tope de lo medido. Falla
con agua verde (aquí PNOA2006, un mosaico: daba el 13 % y el boletín de ese año no baja del 32 %), con huecos sin datos (PNOA2012) y
con dominante azul (PNOA2015): comparar siempre con el boletín del año antes de creerse una cota. La foto base es la más baja que pasa
esa prueba (PNOA2021, al 36 %, con el 95 % de acierto). (2) Imágenes por debajo del suelo de lo medido: había seis, pero la limpieza de
`fondo.py` ya avisaba de que las dos más bajas de Sentinel‑2 (octubre de 2022) daban por seco casi mil hectáreas que otras ven con
agua, y no hay foto aérea tan baja para comprobarlas: aquí NO se usa `piso_rango`. (3) Una poza (la de los baños de Tiermas) no sale
en el relieve: su cota se saca de la foto en la que el agua la toca (`za` = cota del agua de esa foto, con 1 m de margen). (4) Dos
comunidades: la raya entre Navarra y Aragón va por medio del embalse en los 2 km de la presa (la mitad norte es de Yesa). La máscara
sale de `vec/divisions_division_area.parquet` (región ES-NC) y se comprobó punto a punto con el WMS de unidades administrativas del IGN
(`https://www.ign.es/wms-inspire/unidades-administrativas`, GetFeatureInfo en EPSG:25830). Mirar SIEMPRE qué lado del agua es de cada
comunidad antes de escribir «los primeros kilómetros son de…». Con la mancha pequeña, `suave` alto (95) para que se vea. En la ficha,
`caN` (nota por comunidad en la lista de papeles) y `ca` con la clave nueva `nav`, que hay que dar de alta en `ZP` de `mas.js`.
(5) Una marca a menos de 2 m del lleno se descarta aunque sea una casa real (La Rambla). Pesca de Navarra: Orden Foral 87E/2025 (BON
n.º 72 de 2025, vale hasta 2029) y la resolución anual de condiciones; el embalse de Yesa es Región Ciprinícola y las exóticas se
sacrifican (en Aragón, black bass, alburno y carpa se pueden soltar aquí). Hay un recrecimiento en obras (nivel previsto, cota 511):
si se pone en carga hay que rehacer el embalse entero.

Normas del Júcar: la resolución de navegación y su anexo I están en chj.es (se leen con WebFetch); `arreglos/jucar_navegacion_2026.py` pone
al día los embalses ya publicados cuando cambia. El impreso de declaración responsable dice en qué zona de mejillón cebra está cada embalse.

Escala de cotas: fondo.png guarda la cota en 4094 escalones desde `zBase`, de 1/`zEsc` m cada uno. `prepara.py` pone `zEsc` 50 (2 cm)
y lo baja en presas de más de unos 75 m para que quepa hasta 5 m por encima del lleno; `monta_b.py` se para si no cabe.

Faltan por pasar a programa: escalones (resaltes; con el modelo de 5 m no salen) y vegetación (necesita el servicio wms-mapa-lidar.idee.es).
Los datos de trabajo (`dat/<id>/` salvo marco.json, ficha.json, ficha.py, extras.py, extras.json, extra_notas.md, cota_fotos.json, tramos_def.json y tramos.json, y `out/`) no se suben: se regeneran.
