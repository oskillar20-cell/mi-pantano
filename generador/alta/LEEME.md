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
`cota_foto.py <id> <foto>` dice a qué cota estaba el agua en una foto; `p/puente_s2.py` saca la cota de la parte alta de una obra
(campo `za` de la marca: la app dice cuándo asoma). `p/fichas_duero.py` escribe las fichas de los embalses del Duero.

Vaciar hasta 0: en la app la barra del agua baja hasta 0 y, por debajo del nivel que tenía el embalse en la foto reciente (`foto.cota` de
datos.json), se ve la foto de antes de la presa. Qué foto vale lo dice el campo `antes` de ficha.json, que `monta_d.py` pasa a datos.json:
`["f1956"]` si el vuelo de 1956 es de antes de la presa; `["f1956", cota]` si pilló el embalse llenándose (vale por encima de esa cota y por
debajo va el relieve); `[null]`, o sin campo, si no hay foto en seco (solo relieve). Se decide mirando la foto con las curvas encima:
`p/antes_nivel.py f1956 out/e/<id>` mide el nivel del agua de la foto y `p/antes_hojas.py f1956 /tmp/antes/h out/e/<id>` la pinta para comprobarlo
a la vista (la medida sola falla a veces). Los 101 embalses publicados antes del 01-01-2027 no llevan el campo: van en la tabla `ANTES` de
index.html, que sale de `p/antes_tabla.py`. La curva de datos.json puede acabar donde acaba lo medido: la app la sigue hasta 0 con la forma del fondo.

Escala de cotas: fondo.png guarda la cota en 4094 escalones desde `zBase`, de 1/`zEsc` m cada uno. `prepara.py` pone `zEsc` 50 (2 cm)
y lo baja en presas de más de unos 75 m para que quepa hasta 5 m por encima del lleno; `monta_b.py` se para si no cabe.

Faltan por pasar a programa: escalones (resaltes; con el modelo de 5 m no salen) y vegetación (necesita el servicio wms-mapa-lidar.idee.es).
Los datos de trabajo (`dat/<id>/` salvo marco.json, ficha.json, extras.py, extras.json, extra_notas.md y cota_fotos.json, y `out/`) no se suben: se regeneran.
