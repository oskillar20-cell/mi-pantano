"""Hojas de contacto de los cuadros rojos del mapa antiguo: recorte del mapa y de la foto de 1956 de cada uno.
Uso: python3 p/mtn_hoja.py <id> [inicio] [cuántos]"""
import sys, json, os, numpy as np
sys.path.insert(0, 'lib'); import wms
from PIL import Image, ImageDraw, ImageFont
from concurrent.futures import ThreadPoolExecutor
ide = sys.argv[1]; d0 = f'dat/{ide}/'; e0, n1, W, H, c = json.load(open(d0 + 'marco.json'))['marco']
S = json.load(open(d0 + (sys.argv[4] if len(sys.argv) > 4 else 'mtn_rojo.json'))); S = [s for s in S if s[3]]
ini = int(sys.argv[2]) if len(sys.argv) > 2 else 0; cu = int(sys.argv[3]) if len(sys.argv) > 3 else 15
fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 13)
RM, pm, RF, pf = 250, 2.0, 150, 1.0; nm = int(2 * RM / pm); nf = int(2 * RF / pf); POR = 3
def una(i):
    x, y = S[i][0], S[i][1]; E = e0 + x * c; N = n1 - y * c
    m = wms.mapa('wms/primera-edicion-mtn', 'MTN50', E - RM, N - RM, E + RM, N + RM, nm, nm).resize((nf, nf), Image.LANCZOS)
    f = wms.mapa('wms/pnoa-historico', 'AMS_1956-1957', E - RF, N - RF, E + RF, N + RF, nf, nf)
    return i, m, f
filas = (min(len(S), ini + cu) - ini + POR - 1) // POR
hoja = Image.new('RGB', (POR * (2 * nf + 8), filas * (nf + 18)), (255, 255, 255)); dr = ImageDraw.Draw(hoja)
with ThreadPoolExecutor(4) as ex:
    for j, (i, m, f) in enumerate(ex.map(una, range(ini, min(len(S), ini + cu)))):
        X = (j % POR) * (2 * nf + 8); Y = (j // POR) * (nf + 18)
        hoja.paste(m, (X, Y + 18)); hoja.paste(f, (X + nf, Y + 18))
        dr.ellipse([X + nf / 2 - 16, Y + 18 + nf / 2 - 16, X + nf / 2 + 16, Y + 18 + nf / 2 + 16], outline=(0, 160, 255), width=2)
        dr.ellipse([X + nf + nf / 2 - 25, Y + 18 + nf / 2 - 25, X + nf + nf / 2 + 25, Y + 18 + nf / 2 + 25], outline=(0, 255, 255), width=1)
        for g in range(0, nf + 1, 50):          # marcas cada 50 m en el borde de la foto
            dr.line([X + nf + g, Y + 18, X + nf + g, Y + 23], fill=(255, 255, 0)); dr.line([X + nf, Y + 18 + g, X + nf + 5, Y + 18 + g], fill=(255, 255, 0))
        dr.text((X + 2, Y + 2), f'#{i}  ({S[i][0]}, {S[i][1]})  z {S[i][4]}  a{S[i][2]}' + ('  ARO' if len(S[i]) > 5 and S[i][5] > 0.2 else ''), fill=(0, 0, 0), font=fo)
sal = f'v/mtn/h_{ini}.jpg'; hoja.save(sal, quality=88); print(sal, hoja.size)
