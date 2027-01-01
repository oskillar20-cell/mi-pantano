"""Hojas para comprobar a la vista el nivel del agua de una foto (f1956 u otra): encima de la foto van la orilla con el embalse lleno (rojo),
el nivel de la foto reciente (amarillo) y el nivel medido con antes_nivel.py (cian). Seis embalses por hoja.
Uso: python3 p/antes_hojas.py <capa> <salida> id[:z] ...    (id:z pinta la curva cian en la cota z en vez de la medida; salida: /tmp/antes/h -> h_00.jpg…)
     los embalses que no están publicados se dan como carpeta: /home/user/alta/out/e/<id>"""
import json, numpy as np, os, sys
from PIL import Image, ImageDraw
from scipy import ndimage as nd
_arg=sys.argv[:]; sys.argv=sys.argv[:1]; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import antes_nivel as M; sys.argv=_arg
Image.MAX_IMAGE_PIXELS=None
capa=sys.argv[1]; sal=sys.argv[2]; ids=sys.argv[3:]
Z=json.load(open(f'/tmp/antes/z_{capa}.json')) if os.path.exists(f'/tmp/antes/z_{capa}.json') else {}
dirs=dict(M.lista()); TW=612; ims=[]
def borde(b): return b&~nd.binary_erosion(b,iterations=1)
for it in ids:
    ide,_,zz=it.partition(':');
    if '/' in ide: d=ide.rstrip('/')+'/'; ide=os.path.basename(ide.rstrip('/'))
    else: d=dirs[ide]
    D,z,vaso,fu=M.carga(d); r=Z.get(ide) or {}
    zc=float(zz) if zz else r.get('z'); zf=(D.get('vista') or {}).get('z') or (D.get('foto') or {}).get('cota')
    ys,xs=np.nonzero(vaso); m=10; y0,y1,x0,x1=max(0,ys.min()-m),min(vaso.shape[0],ys.max()+m),max(0,xs.min()-m),min(vaso.shape[1],xs.max()+m)
    im=Image.open(d+capa+'.jpg').convert('RGB')
    if im.size!=(vaso.shape[1],vaso.shape[0]): im=im.resize((vaso.shape[1],vaso.shape[0]),Image.BILINEAR)
    im=im.crop((x0,y0,x1,y1)); f=min(TW/im.width,TW/im.height); w,h=max(1,int(im.width*f)),max(1,int(im.height*f)); im=im.resize((w,h),Image.LANCZOS)
    A=np.asarray(im).copy()
    def masc(q): return np.asarray(Image.fromarray((q[y0:y1,x0:x1]*255).astype(np.uint8)).resize((w,h),Image.NEAREST))>127
    A[borde(masc(vaso))]=[255,40,40]
    if zf is not None: A[borde(masc(vaso&(z<zf)))]=[255,230,0]
    if zc is not None: A[borde(masc(vaso&(z<zc)))]=[0,255,255]
    t=Image.new('RGB',(TW,TW+18),(20,20,20)); t.paste(Image.fromarray(A),((TW-w)//2,18+(TW-h)//2))
    ImageDraw.Draw(t).text((4,3),f"{ide}  agua {zc} (cian)  foto reciente {zf} (amarillo)  lleno {D['zFull']:.1f}  sep {r.get('sep')}",fill=(255,255,0)); ims.append(t)
N=6
for k in range(0,len(ims),N):
    g=ims[k:k+N]; hoja=Image.new('RGB',(3*TW,2*(TW+18)))
    for i,t in enumerate(g): hoja.paste(t,((i%3)*TW,(i//3)*(TW+18)))
    hoja.save(f'{sal}_{k//N:02d}.jpg',quality=82)
print(len(ims))
