#!/usr/bin/env python3
"""Da de alta en la app un embalse ya montado en out/<id>/ (lo deja monta_d.py). No publica: solo deja los cambios en los dos repositorios.
Uso: python3 alta_app.py <id> [<id> ...]
Toca, en hondo-datos-1: e/<id>/, alt/<id>.png y nivel/mapa.json; en mi-pantano: mini/<id>.jpg, alt/lista.json, hist.json, embalses.json,
estr.json (si hay out/<id>/estr.json), la lista EMBS de index.html y la lista de miniaturas de sw.js. Se puede repetir: lo que ya está, lo sustituye."""
import sys, os, json, re, shutil, hashlib
AQUI = os.path.dirname(os.path.abspath(__file__))
APP = os.environ.get("HONDO_APP", "/home/user/mi-pantano")
DAT = os.environ.get("HONDO_DATOS", "/home/user/hondo-datos-1")

def lee(p): return json.load(open(p, encoding="utf-8"))
def escribe(p, j): open(p, "w", encoding="utf-8").write(json.dumps(j, ensure_ascii=False, separators=(",", ":")))
def js(v):
    """Valor de JavaScript tal como van escritos en EMBS."""
    if isinstance(v, bool): return "true" if v else "false"
    if isinstance(v, (int, float)): return repr(v)
    if isinstance(v, str): return json.dumps(v, ensure_ascii=False)
    if isinstance(v, list): return "[" + ",".join(js(x) for x in v) + "]"
    if isinstance(v, dict): return "{" + ",".join(k + ":" + js(x) for k, x in v.items()) + "}"
    raise TypeError(v)

def alta(ide):
    o = os.path.join(AQUI, "out", ide)
    A, ar = lee(o + "/alta.json"), lee(o + "/archivos.json")
    # 1) carpeta del embalse: lo que diga archivos.json y nada más
    d = os.path.join(DAT, "e", ide)
    os.makedirs(d, exist_ok=True)
    quiero = set(ar["archivos"]) | {"archivos.json"}
    for f in os.listdir(d):
        if f not in quiero: os.remove(os.path.join(d, f))
    for f, t, h in zip(ar["archivos"], ar["t"], ar["h"]):
        b = open(os.path.join(o, f), "rb").read()
        assert len(b) == t and hashlib.sha1(b).hexdigest()[:8] == h, "archivos.json no cuadra con " + f
        open(os.path.join(d, f), "wb").write(b)
    shutil.copy(o + "/archivos.json", d + "/archivos.json")
    # 2) relieve con decimales (alt) y miniatura
    shutil.copy(o + "/alt.png", os.path.join(DAT, "alt", ide + ".png"))
    shutil.copy(o + "/mini.jpg", os.path.join(APP, "mini", ide + ".jpg"))
    b = open(o + "/alt.png", "rb").read()
    L = lee(APP + "/alt/lista.json"); L[ide] = [hashlib.sha1(b).hexdigest()[:10], len(b)]
    escribe(APP + "/alt/lista.json", dict(sorted(L.items())))
    # 3) nivel diario: nombre del embalse en el boletín
    p = DAT + "/nivel/mapa.json"; M = lee(p); M[ide] = A["mapa"]
    open(p, "w", encoding="utf-8").write(json.dumps(M, ensure_ascii=False, indent=1))
    # 4) historial de llenado
    Hh = lee(APP + "/hist.json"); Hh["e"][ide] = A["hist"]; Hh["e"] = dict(sorted(Hh["e"].items())); escribe(APP + "/hist.json", Hh)
    # 5) lista de embalses
    E = lee(APP + "/embalses.json")
    m = "mini/" + ide + ".jpg"
    if m not in E["app"]["archivos"]:
        u = max(i for i, x in enumerate(E["app"]["archivos"]) if x.startswith("mini/"))
        E["app"]["archivos"].insert(u + 1, m)
    E["e"][ide] = A["lista"]; escribe(APP + "/embalses.json", E)
    # 6) index.html: entrada de EMBS
    t = open(APP + "/index.html", encoding="utf-8").read()
    i = t.index("window.EMBS=["); j = t.index("];", i)
    ent = "{" + ",".join(k + ":" + js(v) for k, v in A["emb"].items()) + "}"
    cuerpo = t[i:j]
    viejo = re.search(r'\n  \{id:"' + re.escape(ide) + r'",[^\n]*', cuerpo)
    if viejo: cuerpo = cuerpo[:viejo.start()] + "\n  " + ent + ("," if viejo.group(0).rstrip().endswith(",") else "") + cuerpo[viejo.end():]
    else: cuerpo = cuerpo + ",\n  " + ent
    open(APP + "/index.html", "w", encoding="utf-8").write(t[:i] + cuerpo + t[j:])
    # 7) sw.js: miniatura en la lista de la app
    s = open(APP + "/sw.js", encoding="utf-8").read()
    a = s.index('.concat(["'); b2 = s.index('].map(k=>"mini/"', a)
    ids = re.findall(r'"([a-z0-9-]+)"', s[a:b2])
    if ide not in ids:
        s = s[:b2] + ',"' + ide + '"' + s[b2:]
        open(APP + "/sw.js", "w", encoding="utf-8").write(s)
    # 8) estructuras del fondo (las deja monta_estr.py)
    if os.path.exists(o + "/estr.json"):
        Es = lee(APP + "/estr.json"); Es["e"][ide] = dict(v=A["lista"]["v"], **lee(o + "/estr.json")); escribe(APP + "/estr.json", Es)
    print(ide, "dado de alta:", len(ar["archivos"]) + 1, "archivos,", A["lista"]["mb"], "MB; v", A["lista"]["v"])

if __name__ == "__main__":
    for ide in sys.argv[1:]: alta(ide)
