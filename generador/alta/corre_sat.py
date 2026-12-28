import sys,json,os; sys.path.insert(0,'/home/user/alta/lib')
import mascaras
ide,tipo=sys.argv[1],sys.argv[2]
cfg=json.load(open(f'dat/{ide}/marco.json'))
L=json.load(open(f'dat/{ide}/{"s2" if tipo=="s2" else "landsat"}.json'))
if tipo=='s2':
    vistos={}; 
    for x in L: vistos[x[0]]=x          # una por día (la última reprocesada)
    L=sorted(vistos.values(),key=lambda x:x[0])
else:
    L=[x for x in L if x[0]<sys.argv[3]] if len(sys.argv)>3 else L
if '--prueba' in sys.argv: L=L[::max(1,len(L)//12)][:12]
mascaras.corre(tuple(cfg['marco']),f'dat/{ide}/roi.npy',f'dat/{ide}/sat',L,tipo,hilos=int(os.environ.get('HILOS',cfg.get('hilos',6))),log=f'dat/{ide}/{tipo}.log')
