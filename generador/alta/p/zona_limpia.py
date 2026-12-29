"""Mosaico de una zona con rejilla en celdas, para leer posiciones de construcciones a ojo.
Uso: python3 p/zona.py <id> x0,y0,x1,y1 m_px salida.jpg [capa] [paso rejilla]
capa: AMS_1956-1957 (por defecto), mtn, pnoa, ign u otra de pnoa-historico."""
import sys, json, numpy as np
sys.path.insert(0, 'lib'); import wms
from PIL import Image, ImageDraw, ImageFont
ide = sys.argv[1]; x0, y0, x1, y1 = [float(v) for v in sys.argv[2].split(',')]; px = float(sys.argv[3]); sal = sys.argv[4]
capa = sys.argv[5] if len(sys.argv) > 5 else 'AMS_1956-1957'; paso = int(sys.argv[6]) if len(sys.argv) > 6 else 5
d0 = f'dat/{ide}/'; e0, n1, W, H, c = json.load(open(d0 + 'marco.json'))['marco']
w = int((x1 - x0) * c / px); h = int((y1 - y0) * c / px); E0 = e0 + x0 * c; N1 = n1 - y0 * c
def pide(capa):
    if capa == 'mtn': return wms.marco('wms/primera-edicion-mtn', 'MTN50', E0, N1, w, h, px, px)
    if capa == 'pnoa': return wms.marco('wms-inspire/pnoa-ma', 'OI.OrthoimageCoverage', E0, N1, w, h, px, px)
    if capa == 'minutas': return wms.marco('wms/minutas-cartograficas', 'Minutas', E0, N1, w, h, px, px)
    if capa == 'ign': return wms.marco('wms-inspire/mapa-raster', 'mtn_rasterizado', E0, N1, w, h, px, px)
    return wms.marco('wms/pnoa-historico', capa, E0, N1, w, h, px, px)
capas = capa.split(',')
M = 26; total = Image.new('RGB', (len(capas) * (w + M), h + M), (255, 255, 255))
fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 11)
k = c / px
for nc, capa in enumerate(capas):
  im = pide(capa); hoja = Image.new('RGB', (w + M, h + M), (255, 255, 255)); hoja.paste(im, (M, M)); dr = ImageDraw.Draw(hoja, 'RGBA')
  dr.text((M + 4, M + 4), capa, fill=(255, 255, 0, 255), font=fo)
  gx = int(np.ceil(x0 / paso) * paso)
  while gx <= x1:
      X = M + (gx - x0) * k; dr.line([X, M, X, M + h], fill=(255, 255, 0, 110), width=1); dr.text((X - 12, 6), str(gx), fill=(200, 0, 0), font=fo); gx += paso
  gy = int(np.ceil(y0 / paso) * paso)
  while gy <= y1:
      Y = M + (gy - y0) * k; dr.line([M, Y, M + w, Y], fill=(255, 255, 0, 110), width=1); dr.text((0, Y - 6), str(gy), fill=(0, 0, 200), font=fo); gy += paso
  try:
      S = [s for s in json.load(open(d0 + 'mtn_rojo.json')) if s[3]]
      for i, s in enumerate(S if len(sys.argv) > 7 else []):
          if x0 <= s[0] <= x1 and y0 <= s[1] <= y1:
              X = M + (s[0] - x0) * k; Y = M + (s[1] - y0) * k
              dr.ellipse([X - 4, Y - 4, X + 4, Y + 4], outline=(0, 255, 255, 255)); dr.text((X + 5, Y - 12), str(i), fill=(0, 255, 255, 255), font=fo)
  except Exception as ex: print(ex)

  total.paste(hoja, (nc * (w + M), 0))
total.save(sal, quality=90); print(sal, total.size)
