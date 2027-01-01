"""Tabla ANTES de la app (index.html): qué se ve al vaciar cada embalse por debajo del nivel que tenía en la foto reciente.
Cada embalse: [foto, cota por debajo de la cual esa foto también es agua (null: seca hasta el cauce), nivel de la foto reciente si datos.json no lo trae].
Sin foto ([null]) va el relieve del fondo. La clasificación sale de medir el vuelo de 1956 de los 101 embalses publicados el 01-01-2027
(antes_nivel.py) y de comprobarlo uno a uno a la vista (antes_hojas.py y el WMS histórico del IGN): la medida sola no basta.
Los embalses nuevos no entran aquí: llevan lo mismo en el campo «antes» de su ficha.json, que monta_d.py pasa a datos.json.
Uso: python3 p/antes_tabla.py   -> /tmp/antes/antes.json, que es lo que va en «const ANTES=…;» de index.html"""
import json
import os, sys
_arg=sys.argv[:]; sys.argv=sys.argv[:1]; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import antes_nivel as N; sys.argv=_arg
PUB=101   # los publicados cuando se hizo la tabla; los de después llevan «antes» en su datos.json
ids=[e for e,d in N.lista() if 'antes' not in json.load(open(d+'datos.json'))]
M=0.7   # margen sobre el nivel medido (la máscara de la app añade otros 0,3 m)
# el vuelo de 1956-57 ya pilló el embalse con tanta agua o más que la foto reciente: no hay foto en seco
sin=['almoguera','bolarque','borbollon','burguillo','camarasa','cazalegas','cijara','cornalvo','el-vado','el-villar','encinarejo','entrepenas','gasset','guadalen','molino-de-chincha','palmaces','picadas','portina','puentes-viejas','rosarito','rumblar','san-juan','torcon']
# el vuelo de 1956-57 pilló el embalse llenándose, o un embalse anterior más pequeño: sirve hasta su nivel (medido con antes_nivel.py y comprobado a la vista)
parte={'benageber':493.95,'buendia':688.64,'riosequillo':991.86,'santillana':883.61,'valuengo':277.87,'villar-del-rey':222.87,'montoro':539.79,'gabriel-y-galan':339.37}
# presas anteriores a 1956 en las que otro vuelo pilló el embalse más bajo que la foto reciente
otro={'ricobayo':('f1997',645.49),'jandula':('f1981',308.64),'proserpina':('f1997',237.34),'guadalmellato':('f1981',192.86)}
# nivel de la foto reciente donde datos.json no lo trae (medido igual; Almoguera y Azután, de río, están llenos en la foto)
zf={'alcollarin':319.2,'burdalo':301.6,'el-vado':896.9,'la-colada':458.0,'villalba':319.1,'almoguera':585.0,'azutan':354.0}
T={}
for e in ids:
    if e in sin: a=[None]
    elif e in parte: a=['f1956',round(parte[e]+M,1)]
    elif e in otro: a=[otro[e][0],round(otro[e][1]+M,1)]
    else: a=['f1956']
    if e in zf:
        while len(a)<2: a.append(None)
        a.append(zf[e])
    T[e]=a
assert all(e in ids for e in sin+list(parte)+list(otro)+list(zf))
os.makedirs('/tmp/antes',exist_ok=True); json.dump(T,open('/tmp/antes/antes.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(T), sum(1 for a in T.values() if a[0]=='f1956' and (len(a)<2 or a[1] is None)),'de antes de la presa;', sum(1 for a in T.values() if a[0] and len(a)>1 and a[1] is not None),'en parte;', sum(1 for a in T.values() if not a[0]),'sin foto en seco')
print(open('/tmp/antes/antes.json').read()[:600])
