import sys,json,time,numpy as np; sys.path.insert(0,'/home/user/alta/lib')
import sat,esc
from rasterio.warp import transform_bounds
d='/home/user/alta/dat/la-serena/'
UJ=json.load(open('/home/user/alta/dat/cijara/s2.json'))
t=time.time(); TJ=sat.escenas_s2('30STJ'); UH=sat.escenas_s2('30SUH'); print(len(TJ),len(UH),round(time.time()-t),'s')
def pordia(L):
    D={}
    for f,n,u in L: D[f]=(n,u)          # la última reprocesada de cada día
    return D
dUJ,dTJ,dUH=pordia(UJ),pordia(TJ),pordia(UH)
fd,fv,ft=esc.serie(('Guadiana','La Serena'))
S=[]
for f in sorted(dUJ):
    v=esc.vol(f,fd,fv)
    if v is None: continue
    n,u=dUJ[f]; bases=[u]+[D[f][1] for D in (dTJ,dUH) if f in D]
    if len(bases)<3: continue
    S.append((f,n,bases,v))
print('fechas con las tres teselas',len(S))
# todas las de volumen < 1650; del resto, una de cada tres
baja=[x for x in S if x[3]<1650]; alta=[x for x in S if x[3]>=1650][::3]
print('bajas',len(baja),'altas',len(alta))
json.dump([x[:3] for x in baja+alta],open(d+'s2.json','w'))
bb=transform_bounds('EPSG:25830','EPSG:4326',289000,4283000,331000,4325000)
t=time.time(); L=sat.escenas_landsat(bb); print('landsat',len(L),round(time.time()-t),'s')
K=[]
for x in L:
    v=esc.vol(x[0],fd,fv)
    if v is None or x[0]<'1989-06-01': continue
    K.append((x,v))
bajaL=[x for x,v in K if v<1650]; altaL=[x for x,v in K if v>=1650][::4]
print('landsat bajas',len(bajaL),'altas',len(altaL))
json.dump(bajaL+altaL,open(d+'landsat.json','w'))
