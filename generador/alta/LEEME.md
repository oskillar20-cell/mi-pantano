# Alta de un embalse nuevo

Programas que montan un embalse desde cero. Se ejecutan desde esta carpeta, con el embalse en `dat/<id>/marco.json`
(clave del boletín, capacidad, cota de lleno, cauce y situación de la presa) y `dat/<id>/ficha.json` (nombre, normas, fotos).

1. `prepara.py <id>`: presa, marco, relieve láser del IGN (WCS), agua del día del vuelo y fotos de cada año.
2. `corre_sat.py <id> s2` y `corre_sat.py <id> landsat`: orillas de Sentinel‑2 y Landsat (`corre_todo.sh <id>` hace 1 y 2; `cola.sh` encadena varios).
3. `fondo.py <id>`: fondo por satélite atado al láser y a la curva de volumen del boletín.
4. `monta_a.py`, `monta_b.py`, `monta_c.py`: fondo.png, curvas, formas, cauces, caminos, accesos, islas, puentes y zonas.
5. `monta_d.py <id> fotos,datos,mini,paq,lista`: fotos de fondo, datos.json, miniatura, paquete y archivos.json, en `out/<id>/`.
6. `alta_app.py <id>`: lo copia a los dos repositorios (carpeta del embalse, EMBS, sw.js, embalses.json, hist.json, alt y nivel/mapa.json).
7. `version.py <versión> "<novedad>"`: sube la versión de la app. Después, pruebas (`p/ver_app.py <id>`) y push a `main`.

Faltan por pasar a programa: mapas de sol y de temperatura, estructuras del fondo (estr.json) y vegetación.
Los datos de trabajo (`dat/<id>/` salvo esos dos JSON, y `out/`) no se suben: se regeneran.
