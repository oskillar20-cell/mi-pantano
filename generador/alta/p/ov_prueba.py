import sys,time; sys.path.insert(0,'/home/user/alta/lib')
import overture, pyarrow.parquet as pq
from rasterio.warp import transform_bounds
bb=transform_bounds('EPSG:25830','EPSG:4326',289000,4283000,331000,4325000)
for tema,tipo in (('transportation','segment'),('base','water'),('places','place'),('base','infrastructure'),('base','land_use'),('divisions','division_area')):
    t=time.time()
    try:
        T=overture.lee(tema,tipo,bb)
        pq.write_table(T,f'/home/user/alta/dat/la-serena/vec/{tema}_{tipo}.parquet')
        print(tema,tipo,T.num_rows,'filas',round(time.time()-t),'s',T.schema.names[:14],flush=True)
    except Exception as e: print(tema,tipo,'ERROR',str(e)[:300],flush=True)
