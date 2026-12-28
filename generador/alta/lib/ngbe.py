"""Nombres de sitios del Nomenclátor Geográfico Básico de España (IGN), por su servicio WFS."""
import re, json, time, urllib.request, urllib.parse

URL = "https://www.ign.es/wfs-inspire/ngbe"

def _pide(params, intentos=4):
    u = URL + "?" + urllib.parse.urlencode(params)
    for i in range(intentos):
        try:
            r = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
            return urllib.request.urlopen(r, timeout=120).read().decode("utf8", "replace")
        except Exception as ex:
            if i == intentos - 1:
                raise
            time.sleep(3 * (i + 1))

def lee(lat0, lon0, lat1, lon1, pagina=2000, log=print):
    """Todos los nombres de la caja. Devuelve [dict(n, tipo, lat, lon, id)]."""
    sal, ini = [], 0
    while True:
        x = _pide(dict(service="WFS", version="2.0.0", request="GetFeature", typeNames="gn:NamedPlace", count=pagina, startIndex=ini,
                       bbox=f"{lat0},{lon0},{lat1},{lon1},urn:ogc:def:crs:EPSG::4258"))
        trozos = x.split("<wfs:member>")[1:]
        for t in trozos:
            p = re.search(r"<gml:pos>([-\d.]+) ([-\d.]+)</gml:pos>", t)
            n = re.search(r"<gn:text>([^<]+)</gn:text>", t)
            ty = re.search(r"<gn:localType>\s*<gmd:LocalisedCharacterString[^>]*>([^<]+)<", t)
            i = re.search(r"<base:localId>([^<]+)<", t)
            if p and n:
                sal.append(dict(n=n.group(1).strip(), tipo=ty.group(1).strip() if ty else "", lat=float(p.group(1)), lon=float(p.group(2)), id=i.group(1) if i else ""))
        log(f"   nomenclátor: {len(sal)}")
        if len(trozos) < pagina:
            break
        ini += pagina
    return sal
