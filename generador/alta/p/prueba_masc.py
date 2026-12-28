import sys,json,numpy as np; sys.path.insert(0,'/home/user/alta/lib')
import mascaras,umbral
from PIL import Image
R='/home/user/mi-pantano'; s='cijara'
D=json.load(open(f'{R}/e/{s}/datos.json'))
f=np.array(Image.open(f'{R}/e/{s}/fondo.png').convert('RGB')).astype(int); v=f[...,0]<<8|f[...,1]
Z=D['zBase']+v/D['zEsc']; Z[v>=4095]=np.nan; src=f[...,2]
roi=np.load('dat/cijara/roi.npy'); n=int(roi.sum()); Zr=Z[roi]; Sr=src[roi]
con=np.where((Sr==0)&np.isfinite(Zr))[0]; o=con[np.argsort(Zr[con])]; Zo=Zr[o]
S={x[0]:x for x in json.load(open('dat/cijara/s2.json'))}
import os; os.makedirs('dat/cijara/sat2',exist_ok=True)
mascaras._ini((324000,4369500,3150,3050,10),'dat/cijara/roi.npy','dat/cijara/sat2')
for fe in sys.argv[1:]:
    r=mascaras.s2(S[fe])
    if not r.get('ok'): print(fe,r); continue
    z=np.load(f"dat/cijara/sat2/{r['id']}.npz"); a=np.unpackbits(z['a'])[:n].astype(bool); va=np.unpackbits(z['v'])[:n].astype(bool)
    zz,fr,nm=umbral.nivel_escena(Zo,o,a,va)
    print(fe,'z',round(zz,2),'fallo',round(fr,4),'u',r['u'],'u11',r['u11'],'ha',round(r['ha']))
