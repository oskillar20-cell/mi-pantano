#!/usr/bin/env python3
"""Sube la versión de la app en los cuatro sitios y pone la línea de novedades.
Uso: python3 version.py 2812c "texto de la novedad"   (la etiqueta sale sola: 28/12 c)"""
import sys, re, json
APP = "/home/user/mi-pantano"
ver, txt = sys.argv[1], sys.argv[2]
assert re.fullmatch(r"\d{4}[a-z]", ver) and '"' not in txt and "\\" not in txt
eti = ver[:2] + "/" + ver[2:4] + " " + ver[4]
t = open(APP + "/index.html", encoding="utf-8").read()
m = re.search(r'window\.APPV="(\d{4}[a-z])"', t); vieja = m.group(1); assert vieja != ver or eti in t
for a in ('window.APPV="%s"', 'const VER="%s"'):
    assert t.count(a % vieja) == 1, a; t = t.replace(a % vieja, a % ver)
i = t.index("const AYUN=[") + len("const AYUN=[")
if t[i:i + 60].startswith('["' + eti + '"'):                     # se repite: cambia el texto
    j = t.index('"],', i); t = t[:i] + '["' + eti + '","' + txt + t[j:]
else:
    t = t[:i] + '["' + eti + '","' + txt + '"],' + t[i:]
open(APP + "/index.html", "w", encoding="utf-8").write(t)
s = open(APP + "/sw.js", encoding="utf-8").read(); assert s.count('const V="%s"' % vieja) == 1
open(APP + "/sw.js", "w", encoding="utf-8").write(s.replace('const V="%s"' % vieja, 'const V="%s"' % ver))
E = json.load(open(APP + "/embalses.json", encoding="utf-8")); E["app"]["v"] = ver
open(APP + "/embalses.json", "w", encoding="utf-8").write(json.dumps(E, ensure_ascii=False, separators=(",", ":")))
print("versión", vieja, "→", ver, "(" + eti + ")")
