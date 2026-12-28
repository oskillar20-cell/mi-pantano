import sys,json,time,numpy as np; sys.path.insert(0,'/home/user/alta/lib')
import esc,umbral,fondosat
from PIL import Image
R='/home/user/mi-pantano'; s='cijara'
D=json.load(open(f'{R}/e/{s}/datos.json'))
f=np.array(Image.open(f'{R}/e/{s}/fondo.png').convert('RGB')).astype(int); v=f[...,0]<<8|f[...,1]
Z=D['zBase']+v/D['zEsc']; Z[v>=4095]=np.nan; src=f[...,2]
roi=np.load('dat/cijara/roi.npy'); n=int(roi.sum()); Zr=Z[roi].astype(np.float32); Sr=src[roi]
M=np.load(sys.argv[1]); A=np.unpackbits(M['A'],axis=1)[:,:n].astype(bool); V=np.unpackbits(M['V'],axis=1)[:,:n].astype(bool); vs=M['vs']
CORTE=float(sys.argv[2]) if len(sys.argv)>2 else 415
zl=np.where((Sr==0)&(Zr>=CORTE),Zr,np.nan)          # "láser" que se finge tener: solo por encima del corte
t=time.time()
r=fondosat.volumen_celda(A,V,vs)
k=r['k']; nu=len(r['usadas'])
vt=np.linspace(0,D['cap'],1201)
zt,info=fondosat.curva_cota2(r,A,V,zl,10,vt)
print('ancla',info['v_anc'],info['z_anc'],round(time.time()-t,1),'s')
zc=np.interp(r['vc'],vt,zt)
ver=(Sr==0)&np.isfinite(Zr)&(k>0)&(k<nu)
for nom,m in (('por debajo del corte (solo satélite)',ver&(Zr<CORTE)),('por encima (anclado al láser)',ver&(Zr>=CORTE))):
    d=zc[m]-Zr[m]
    print(nom,'celdas',m.sum(),'sesgo',d.mean().round(2),'mediana',np.median(d).round(2),'MAE',np.abs(d).mean().round(2),'RMSE',np.sqrt((d**2).mean()).round(2),'p90',np.percentile(np.abs(d),90).round(2))
# sesgo por franjas de cota verdadera
for a in range(400,428,3):
    m=ver&(Zr>=a)&(Zr<a+3)
    if m.sum()>500: print(f'  {a}-{a+3}: n={m.sum()} sesgo={np.mean(zc[m]-Zr[m]):+.2f} MAE={np.abs(zc[m]-Zr[m]).mean():.2f}')
np.save('dat/cijara/zc_val.npy',zc)
