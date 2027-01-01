# Mequinenza: notas de lo que quedó bajo el agua

Fuentes: mapa 1:50.000 antiguo del IGN (`wms/primera-edicion-mtn`, capa MTN50), foto aérea de 1956 (`AMS_1956-1957`), PNOA de 2006 (embalse a 108,5 m, el 48 %),
de 2009 (119,75 m), de 2018 (120,75 m) y la de máxima actualidad (114 m). Las obras de la presa empezaron en 1957 y el embalse empezó a llenarse a finales de 1965
(Wikipedia en inglés, «Mequinenza Dam»): el vuelo de 1956 es de antes.

## Cómo se ha hecho
1. `p/mtn_rojo.py mequinenza`: 239 símbolos rojos del mapa junto al embalse, 197 dentro del lleno (`mtn_rojo.json`; cada uno x, y, área, dentro, cota del fondo, aro).
2. `p/mtn_hoja.py mequinenza <inicio> 15`: hoja con el mapa y la foto de 1956 de cada uno. Mirados los 197.
   El mapa se va entre 30 y 100 m respecto a la foto (la casa o la era suele quedar al lado del círculo): no da para situar 197 edificios uno a uno.
3. Los 82 que en 2006 quedaban en seco (cota del fondo ≥ 108 m), mirados también en la foto de 2006: casi todo es limo liso; solo quedan restos reconocibles en los tres sitios de abajo.
4. Rótulos leídos en recortes del mapa a 1,9 m por píxel (no en las hojas pequeñas, donde se leen mal).

## Lo que se reconoce en fotos recientes (posición de la foto)
- Torre de Baños (celdas 1560-1574, 1417-1424): finca grande en 1956; la nave mayor (1560-1563, 1420,8-1422,8) sigue con las paredes en pie y sin tejado, en la misma orilla.
  En 2009 y 2018, con el embalse casi lleno, las paredes asoman del agua; en 2006, en seco. Más ruinas en (1564-1566,5, 1421-1422,5) y (1573,5-1574,5, 1423,5-1424).
- Granja de dos naves (1722,5-1725,3, 1287-1289,3): en 2006 se ven las plantas de las dos naves y un resto en pie de la caseta en (1727,4, 1289,2). Símbolo nº 20 del mapa, 60 m al este.
- Palacio de Chacón (1842,5-1847,5, 1385,5-1389,5): casa grande en 1956; en 2006, líneas de muros en el suelo. Símbolo nº 27.

## Chiprana
- «Presa» del mapa: raya roja de (1501,1365) a (1518,1347). En la foto de 1956 el azud es una línea de espuma muy tendida, de (1492,1358,5) a (1516,1355,5) y sigue hacia el oeste
  fuera del recorte; al sur, un canal entre islas de soto, que debe de ser el de la esclusa («Casilla de la Esclusa», nº 7, en (1511,3, 1368,5)). En 2006 corre el río y el azud no se ve.
- «Tinte y F.ca de luz»: edificio grande en (1594,1350) (nº 13 y 15). Tres rayas rojas de azud: (1569,1345)-(1578,1334), (1586,1372)-(1592,1363) y (1597,1395)-(1607,1382)
  (nº 11, 12, 14 y 16). No se ven en ninguna foto. Por la primera pasa hoy el puente de Chiprana (no está en 1956; sí en 2006).
- «F.ca de hilados»: símbolo de fábrica en (1610,1370), fuera del embalse (cota 145).
- «Venta del Regallo» en (1545,1463), en la carretera vieja; edificio alargado en 1956 en (1548-1551, 1457-1459). En 2006, solo el trazado de la carretera por el fango.

## Caspe
- Puente de la carretera: en 1956, puente de muchos ojos de (1983,5, 1403,5) a (1999,5, 1408,5), unos 250 m. En 2006 y ahora hay un puente moderno en la misma traza,
  de (1976,1400) a (2003,1410); del viejo no se ve nada. No sé si se desmontó o quedó debajo. El mapa rotula «Casilla» (nº 39) y «Torre» (nº 40) en el estribo oeste y «Torre de la barca» al sur.
- Pontón de la carretera vieja en (2015,7, 1332,7) (nº 45): se ve en 1956; en 2006, barranco con acarreos.
- «Barca»: rótulo a lo largo del camino que baja al río hacia (2381,1424); casa junto al río (nº 101).
- «Noria»: círculo azul en (2239,7, 1319,3), orilla norte. En 1956 no se distingue con seguridad (hay una forma oscura en (2229,1320,5), a 150 m).
- La Herradura: la isla de ahora (114 ha) era el interior del meandro; varias «torres» del mapa quedan en ella, fuera del agua.

## Rótulos comprobados
Casilla de la Esclusa, Presa, Tinte y F.ca de luz, F.ca de hilados, Torre de Baños, Venta del Regallo, Torres de Alcalán, Palacio de Chacón, Mases, Mas de Juanet, Casilla, Torre,
Ermita de S. Bartolomé, Torre de Albiac, Casas, Torre de Ballester, Mas de Cañiceros, Casa de Mirabete, Torre de los Frailes, Torres, Torre de Pellón, Torre de Rocanes,
Casa de La Magdalena, Mas del Mallorquín, Mas Fornos, Mina, Barca, Noria.

## Sin hacer
- Las carreteras y caminos viejos (solo va el tramo junto a la Venta del Regallo).
- La cota de la parte alta de los muros de la Torre de Baños (asoman con el embalse a 120,75 m; no sé cuánto más).
- Pedir a la Confederación el modelo del fondo de 0,5 m de la batimetría de 2022.
