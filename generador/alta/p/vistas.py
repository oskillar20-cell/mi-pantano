import sys,json,os,time; sys.path.insert(0,'/home/user/alta/lib')
import wms
ide=sys.argv[1]; d=f'/home/user/alta/dat/{ide}/'; cfg=json.load(open(d+'marco.json')); e0,n1,W,H,c=cfg['marco']
os.makedirs(d+'vistas',exist_ok=True)
capas=[('wms/pnoa-historico','AMS_1956-1957','f1956'),('wms/pnoa-historico','Interministerial_1973-1986','f1975'),('wms/pnoa-historico','Nacional_1981-1986','f1981'),('wms/pnoa-historico','OLISTAT','f1997'),
       ('wms/primera-edicion-mtn','MTN50','mapa'),('wms-inspire/mapa-raster','mtn_rasterizado','ign'),('wms/pnoa-historico','SIGPAC','sigpac')]
capas+=[('wms/pnoa-historico',f'PNOA{a}',f'pnoa{a}') for a in range(2004,2026)]
capas+=[('wms-inspire/pnoa-ma','OI.OrthoimageCoverage','pnoa-ma')]
res={}
for srv,capa,nom in capas:
    f=d+f'vistas/{nom}.jpg'
    if os.path.exists(f): continue
    t=time.time()
    try:
        im=wms.marco(srv,capa,e0,n1,W,H,c)
        v,cub=wms.vacia(im); im.save(f,quality=85)
        res[nom]=round(cub,3); print(nom,'cubre',round(cub,3),round(time.time()-t),'s',flush=True)
    except Exception as ex: print(nom,'ERROR',str(ex)[:160],flush=True)
json.dump(res,open(d+'vistas/cubre.json','w'))
