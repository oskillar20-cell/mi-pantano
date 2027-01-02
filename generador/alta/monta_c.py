"""Paso C del alta: vectores. Uso: python3 monta_c.py <id>
Lee dat/<id>/m/ (pasos A y B) y dat/<id>/vec/ (OpenStreetMap repartido por Overture, y el nomenclátor del IGN) y deja
dat/<id>/m/c.json con cauces, lines, vias, accesos, parking, pois, humps y nombres; y out/<id>/cauces.png."""
import sys, os, json, time, re, collections, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import geo, rios, cauces as CA, capas
import pyarrow.parquet as pq
from PIL import Image, ImageDraw
from scipy import ndimage as nd

ide = sys.argv[1]; d0 = f"dat/{ide}/"; M = d0 + "m/"; V = d0 + "vec/"; O = f"out/{ide}/"
cfg = json.load(open(d0 + "marco.json")); e0, n1, W, H, cell = cfg["marco"]; mc = geo.Marco(e0, n1, W, H, cell)
if os.path.exists(d0 + "extras.json"):                     # lo puesto a mano (construcciones de antes del embalse, nombres…) va aparte del marco
    cfg.update(json.load(open(d0 + "extras.json")))
A = json.load(open(M + "a.json")); zFull = A["zFull"]; xp, yp = A["presa_celda"]
T = np.load(M + "T.npy"); vaso = np.load(M + "vaso.npy"); fuente = np.load(M + "fuente.npy"); muro = np.load(d0 + "muro.npy")
e56 = np.load(M + "eje56.npy") if os.path.exists(M + "eje56.npy") else None
lleno = vaso & (T <= zFull)
def log(*a):
    print(*a, flush=True)
def tabla(nom):
    return pq.read_table(V + nom + ".parquet").to_pylist()
def nombre(r):
    return ((r.get("names") or {}).get("primary") or "").strip()
t0 = time.time(); C = {}

# ---------------------------------------------------------------- 1. cauces
red = CA.Red(T, muro, (yp, xp), cell, quema=e56, log=log)
ngbe = json.load(open(V + "ngbe.json"))
def pts_ngbe(tipos):
    L = [n for n in ngbe if n["tipo"] in tipos]
    x, y = mc.celdas([n["lon"] for n in L], [n["lat"] for n in L])
    return [(n["n"], float(a), float(b)) for n, a, b in zip(L, x, y)]
agua = tabla("base_water")
cursos = []
for r in agua:
    if r["subtype"] not in ("river", "stream", "canal") or not nombre(r):
        continue
    for P in geo.lineas(r["geometry"], mc):
        if len(P) >= 2:
            cursos.append(dict(n=nombre(r), rio=r["subtype"] == "river", P=P))
rios_ngbe = pts_ngbe(("Curso natural de agua",))
todo = collections.defaultdict(list)
for c in cursos: todo[c["n"]].append(c["P"])
cambia = CA.oficial(list(todo), {k: np.vstack(v) for k, v in todo.items()}, rios_ngbe, log=log)
for c in cursos:
    c["n"] = cambia.get(c["n"], c["n"])
    if c["rio"] and " " not in c["n"]:                   # OpenStreetMap trae algunos ríos sin la palabra «Río»
        c["n"] = "Río " + c["n"]
es_rio = {}
for c in cursos: es_rio[c["n"]] = es_rio.get(c["n"], False) or c["rio"]
nom, nombres = CA.nombres_osm(red, cursos, lleno, log=log)
nom, nombres = CA.nombres_ngbe(red, nom, nombres, rios_ngbe, log=log)
# El río del embalse: OpenStreetMap corta a veces su línea en la cola (Cenajo: el Segura acababa a 14 km de la presa, el cauce del embalse salía
# sin nombre y el «río de la presa» era un arroyo de la orilla). Con "rio" en marco.json, lo que hay aguas abajo del último tramo con ese nombre,
# hasta la presa, lleva ese nombre.
RIO = cfg.get("rio")
if RIO:
    if RIO not in nombres: raise SystemExit(f"marco.json: «rio» es «{RIO}», que no está entre los cauces con nombre ({', '.join(nombres)})")
    k_ = nombres.index(RIO); cel_ = np.flatnonzero(nom == k_); q0_ = int(cel_[np.argmax(np.asarray(red.km2).ravel()[cel_])]); n_ = 0
    for q in red.baja(q0_):
        if nom[q] != k_: nom[q] = k_; n_ += 1
    log(f"río del embalse: «{RIO}» llevado aguas abajo, hasta la presa, por {n_} celdas más")
i_presa = yp * W + xp
principal = nombres[nom[i_presa]] if nom[i_presa] >= 0 else None
if principal is None:                                    # el nombre del cauce mayor que llega a la presa
    for q in reversed(red.baja(red.A[red.arroyo[i_presa]][0])):
        if nom[q] >= 0: principal = nombres[nom[q]]; break
log("río de la presa:", principal)
cl = CA.clases(red, nom, nombres, es_rio, principal)
est = (fuente == 2) & vaso
if e56 is not None: est &= ~nd.binary_dilation(e56)
C["cauces"] = CA.tramos(red, cl, nom, nombres, vaso, est)
# rótulos: solo en tramos de más de 900 m; si un nombre no tiene ninguno así, en el más largo
por = collections.defaultdict(list)
for l in C["cauces"]:
    if l["n"]:
        l["_L"] = float(np.hypot(*np.diff(np.array(l["pts"]), axis=0).T).sum()); por[l["n"]].append(l)
for nb, Ls in por.items():
    largos = [l for l in Ls if l["_L"] >= 60] or [max(Ls, key=lambda l: l["_L"])]
    for l in Ls:
        if not any(l is q for q in largos): l["n"] = ""
        del l["_L"]
cc = collections.Counter(l["c"] for l in C["cauces"])
log(f"cauces: {len(C['cauces'])} tramos; por clase {dict(sorted(cc.items()))}; a trazos {sum(1 for l in C['cauces'] if l.get('e'))}; "
    f"con nombre {sum(1 for l in C['cauces'] if l['n'])}: {sorted(set(l['n'] for l in C['cauces'] if l['n']))}")
im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
COL = [(110, 170, 255, 230), (80, 140, 255, 240), (40, 100, 245, 255), (10, 60, 230, 255)]
for l in sorted(C["cauces"], key=lambda l: l["c"]):
    dr.line([tuple(p) for p in l["pts"]], fill=COL[l["c"]], width=[1, 1, 2, 3][l["c"]])
open(O + "cauces.png", "wb").write(capas.png(np.asarray(im)))
# ríos y arroyos con nombre de OpenStreetMap, enteros (la app los pinta fuera del vaso)
C["lines"] = []
for c in cursos:
    P = c["P"]; den = (P[:, 0] > -60) & (P[:, 1] > -60) & (P[:, 0] < W + 60) & (P[:, 1] < H + 60)
    if den.sum() < 2: continue
    i = np.flatnonzero(den); P = P[max(0, i[0] - 1):i[-1] + 2]
    C["lines"].append(dict(t="rio", n=c["n"], pts=np.round(np.array(rios.simplifica(P, 0.4)), 1).tolist()))
log(f"ríos y arroyos con nombre: {len(C['lines'])} líneas")
np.save(M + "c_nom.npy", nom); np.save(M + "c_cl.npy", cl); json.dump(nombres, open(M + "c_nombres.json", "w"), ensure_ascii=False)
json.dump(C, open(M + "c.json", "w"), ensure_ascii=False)
log(round(time.time() - t0), "s")

# ---------------------------------------------------------------- 2. carreteras, caminos y sendas
t1 = time.time()
d_agua = nd.distance_transform_edt(~lleno) * cell            # metros hasta el embalse lleno
def cerca_m(P):
    xi = np.clip(P[:, 0].astype(int), 0, W - 1); yi = np.clip(P[:, 1].astype(int), 0, H - 1)
    den = (P[:, 0] >= 0) & (P[:, 1] >= 0) & (P[:, 0] < W) & (P[:, 1] < H)
    return float(d_agua[yi[den], xi[den]].min()) if den.any() else 1e9
CTRA = {"motorway", "trunk", "primary", "secondary", "tertiary", "unclassified"}
CALLE = {"residential", "living_street"}; CAMINO = {"track", "service"}; SENDA = {"path", "footway", "cycleway", "bridleway", "steps", "pedestrian"}
infra = tabla("base_infrastructure")
ref_nombre = {}
for r in infra:
    tg = dict(r["source_tags"] or [])
    if r["class"] == "bridge" and nombre(r) and tg.get("ref") and tg.get("highway"):
        ref_nombre[nombre(r)] = tg["ref"]
S = []
for r in tabla("transportation_segment"):
    if r["subtype"] not in ("road", "rail"):
        continue
    cls = r["class"] or ""
    if r["subtype"] == "rail":
        t = "tren"
    else:
        cls = cls.replace("_link", "")
        t = "ctra" if cls in CTRA else "calle" if cls in CALLE else "camino" if cls in CAMINO else "senda" if cls in SENDA else None
    if t is None:
        continue
    L = geo.lineas(r["geometry"], mc)
    if not L or len(L[0]) < 2:
        continue
    P = L[0]
    if not ((P[:, 0] > -60) & (P[:, 1] > -60) & (P[:, 0] < W + 60) & (P[:, 1] < H + 60)).any():
        continue
    ref = next((x["ref"] for x in (r["routes"] or []) if x.get("ref")), "") or ref_nombre.get(nombre(r), "")
    pu = [f["between"] or [0.0, 1.0] for f in ((r["road_flags"] if t != "tren" else r["rail_flags"]) or []) if "is_bridge" in f["values"]]
    S.append(dict(id=r["id"], t=t, cls=cls, n=nombre(r), ref=ref, P=P, pu=pu, con=[c["connector_id"] for c in (r["connectors"] or [])]))
# códigos de carretera del nomenclátor del IGN: se pegan a la carretera que pasa por el punto y se llevan por ella mientras siga recta
porc = collections.defaultdict(list)
for i, s in enumerate(S):
    for c in s["con"]: porc[c].append(i)
def rumbo(P, fin):
    a, b = (P[-1], P[max(0, len(P) - 4)]) if fin else (P[0], P[min(len(P) - 1, 3)])
    v = a - b; n = np.hypot(*v); return v / n if n else v
puestos = 0
for nb, x, y in pts_ngbe(("Carretera",)):
    if not re.match(r"^[A-Z]{1,3}-\d+[A-Z0-9-]*$", nb):
        continue
    mejor, md = -1, 4.0
    for i, s in enumerate(S):
        if s["t"] != "ctra": continue
        P = s["P"]
        if abs(P[:, 0].mean() - x) > 400 or abs(P[:, 1].mean() - y) > 400: continue
        Q, _ = geo.densifica(P, 1.0); d = np.hypot(Q[:, 0] - x, Q[:, 1] - y).min()
        if d < md: md, mejor = d, i
    if mejor < 0 or S[mejor]["ref"]:
        continue
    cola = [mejor]; S[mejor]["ref"] = nb; puestos += 1
    while cola:
        i = cola.pop(); s = S[i]
        for c, fin in ((s["con"][0], False), (s["con"][-1], True)) if s["con"] else ():
            v1 = rumbo(s["P"], fin)
            for j in porc[c]:
                o = S[j]
                if j == i or o["t"] != "ctra" or o["ref"] or o["cls"] != s["cls"] or (o["n"] and s["n"] and o["n"] != s["n"]):
                    continue
                fin2 = o["con"][-1] == c; v2 = rumbo(o["P"], fin2)
                if float(v1 @ v2) < -0.77:                 # sigue recto (menos de 40 grados de giro)
                    o["ref"] = nb; cola.append(j); puestos += 1
log(f"carreteras: código puesto a {puestos} tramos con el nomenclátor; con código {sum(1 for s in S if s['t'] == 'ctra' and s['ref'])} de {sum(1 for s in S if s['t'] == 'ctra')}")
vias = []; puentes = []
LIM = dict(calle=800, camino=3000, senda=1500)
for s in S:
    if s["t"] in LIM and cerca_m(s["P"]) > LIM[s["t"]]:
        continue
    cortes = sorted(s["pu"]); a = 0.0; trozos = []
    for b0, b1 in cortes:
        if b0 > a + 1e-6: trozos.append((a, b0, 0))
        trozos.append((b0, b1, 1)); a = b1
    if a < 1 - 1e-6: trozos.append((a, 1.0, 0))
    for a, b, p in trozos:
        P = geo.trozo(s["P"], a, b) if (a, b) != (0.0, 1.0) else s["P"]
        if len(P) < 2: continue
        if p:
            puentes.append(dict(P=P, n=s["n"], ref=s["ref"], t=s["t"]))
        if s["t"] == "tren":
            continue
        d = dict(t="camino" if s["t"] == "calle" else s["t"], ref=(s["ref"] or s["n"])[:60], pts=np.round(np.array(rios.simplifica(P, 0.35)), 1).tolist())
        if p: d["p"] = 1
        vias.append(d)
for v in cfg.get("vias_extra", []):                       # trazados a mano (p. ej. una carretera antigua vista en la foto de 1956)
    vias.append(dict(t=v["t"], ref=v["ref"], pts=[[round(float(x), 1), round(float(y), 1)] for x, y in v["pts"]]))
C["vias"] = vias
lleno_c = nd.binary_dilation(lleno, iterations=1)
for v in cfg.get("lineas_extra", []):                     # carreteras y puentes de antes del embalse (foto de 1956…): solo lo que queda dentro del embalse lleno
    Q, _ = geo.densifica(np.array(v["pts"], float), 0.5)
    xi = np.clip(Q[:, 0].astype(int), 0, W - 1); yi = np.clip(Q[:, 1].astype(int), 0, H - 1)
    den = lleno_c[yi, xi] & (Q[:, 0] >= 0) & (Q[:, 1] >= 0) & (Q[:, 0] < W) & (Q[:, 1] < H)
    i = 0; k = 0
    while i < len(Q):
        if not den[i]: i += 1; continue
        j = i
        while j + 1 < len(Q) and den[j + 1]: j += 1
        if j - i >= 4:
            C["lines"].append(dict(t="via", n=v.get("n", ""), pts=np.round(np.array(rios.simplifica(Q[i:j + 1], 0.25)), 1).tolist())); k += 1
        i = j + 1
    log(f"   línea a mano «{v.get('n', '')}»: {k} tramo(s) dentro del embalse")
log(f"vías: {dict(collections.Counter(v['t'] for v in vias))}; por puente {sum(1 for v in vias if v.get('p'))}; códigos: {sorted(set(v['ref'] for v in vias if v['t'] == 'ctra' and re.match(r'^[A-Z]{1,3}-', v['ref'])))}")
# accesos: donde un camino o una senda corta la orilla del embalse lleno (la app los recalcula con el nivel de cada día)
acc = []; Racc = max(8, 200 / cell)
for v in vias:
    if v["t"] == "ctra" or v.get("p"): continue
    Q, _ = geo.densifica(np.array(v["pts"]), 0.5)
    xi = np.clip(Q[:, 0].astype(int), 0, W - 1); yi = np.clip(Q[:, 1].astype(int), 0, H - 1)
    den = (Q[:, 0] >= 0) & (Q[:, 1] >= 0) & (Q[:, 0] < W) & (Q[:, 1] < H)
    moj = lleno[yi, xi] & den
    for i in np.flatnonzero(moj[1:] != moj[:-1]):
        c = Q[i + 1] if moj[i + 1] else Q[i]
        if not any(np.hypot(q[0] - c[0], q[1] - c[1]) < Racc for q in acc):
            acc.append([round(float(c[0]), 1), round(float(c[1]), 1)])
C["accesos"] = acc
C["parking"] = []
for r in infra:
    if r["class"] == "parking":
        x, y = geo.centro(r["geometry"], mc)
        if 0 <= x < W and 0 <= y < H and d_agua[int(y), int(x)] <= 500:
            C["parking"].append([round(x, 1), round(y, 1)])
log(f"accesos a embalse lleno: {len(acc)}; aparcamientos a menos de 500 m del agua: {len(C['parking'])}")

# ---------------------------------------------------------------- 3. puentes, embarcaderos y límites de navegación
pois = []
def cauce_cerca(x, y, R):
    """Celda del cauce principal más cercana al punto, a menos de R celdas: de los cauces de alrededor, el que lleva al menos
    la mitad de cuenca que el mayor (así no se va a un arroyo de al lado ni se escurre río abajo). -1 si no hay."""
    i0 = CA.cerca(red, x, y, R, mayor=True)
    if i0 < 0: return -1
    r = int(np.ceil(R)); xi, yi = int(x), int(y)
    x0, x1, y0, y1 = max(0, xi - r), min(W, xi + r + 1), max(0, yi - r), min(H, yi + r + 1)
    km = np.asarray(red.km2).reshape(H, W)
    es = red.es.reshape(H, W)[y0:y1, x0:x1] & (km[y0:y1, x0:x1] >= 0.5 * km[i0 // W, i0 % W])
    yy, xx = np.nonzero(es); d = np.hypot(xx + x0 + .5 - x, yy + y0 + .5 - y)
    if not len(d) or d.min() > R: return -1
    j = int(np.argmin(d)); return int((yy[j] + y0) * W + xx[j] + x0)
def cota_de(x, y, r=1):
    """Fondo en el punto: (cota mínima alrededor, fuente, estado)."""
    xi, yi = int(x), int(y)
    if not (0 <= xi < W and 0 <= yi < H): return None, 0, "fuera"
    y0, y1, x0, x1 = max(0, yi - r), min(H, yi + r + 1), max(0, xi - r), min(W, xi + r + 1)
    v = vaso[y0:y1, x0:x1]
    if not v.any(): return None, 0, "fuera"
    z = np.where(v, T[y0:y1, x0:x1], 1e9); j = np.unravel_index(np.argmin(z), z.shape); zz = float(z[j]); f = int(fuente[y0:y1, x0:x1][j])
    if zz > zFull: return None, f, "fuera"
    if f == 2: return None, 2, "hondo"
    return round(zz, 1), f, "ok"
nom_puente = []
for r in infra:
    if r["class"] == "bridge" and nombre(r):
        for P in geo.lineas(r["geometry"], mc): nom_puente.append((nombre(r), P.mean(0)))
vaso_c = nd.binary_dilation(vaso, iterations=2)
grupos = []
for b in puentes:
    Q, _ = geo.densifica(b["P"], 0.5)
    den = (Q[:, 0] >= 0) & (Q[:, 1] >= 0) & (Q[:, 0] < W) & (Q[:, 1] < H)
    Q = Q[den]
    if not len(Q) or not vaso_c[Q[:, 1].astype(int), Q[:, 0].astype(int)].any():
        continue
    zz = np.where(vaso[Q[:, 1].astype(int), Q[:, 0].astype(int)], T[Q[:, 1].astype(int), Q[:, 0].astype(int)], 1e9)
    c = Q[int(np.argmin(zz))] if zz.min() < 1e9 else Q[len(Q) // 2]
    largo = float(np.hypot(*np.diff(b["P"], axis=0).T).sum()) * cell
    for g in grupos:
        if np.hypot(g["c"][0] - c[0], g["c"][1] - c[1]) < 8 and (g["ref"] == b["ref"] or g["n"] == b["n"]):
            if largo > g["largo"]: g.update(c=c, largo=largo)
            break
    else:
        grupos.append(dict(c=c, n=b["n"], ref=b["ref"], t=b["t"], largo=largo))
def min_ini(t):
    return t[:1].lower() + t[1:]
RENOMBRA = cfg.get("renombra", {})
FEMENINOS = {"rambla", "rivera", "ribera", "garganta", "cañada", "acequia", "reguera", "riera", "vaguada", "regata", "barranca", "torrentera", "cárcava", "quebrada"}   # cauces que piden «la»
quitados = []
for g in grupos:
    x, y = float(g["c"][0]), float(g["c"][1])
    z, f, st = cota_de(x, y, 1)
    # fuera del embalse, o pasos cortos de camino en la misma punta de un brazo (solo se mojan con el embalse casi lleno): no son puentes del embalse
    if st == "fuera" or (z is not None and z > zFull - 5 and g["largo"] < 80):
        quitados.append((round(x), round(y), round(g["largo"]), z)); continue
    nb = min(nom_puente, key=lambda q: np.hypot(q[1][0] - x, q[1][1] - y), default=None)
    n = nb[0] if nb and np.hypot(nb[1][0] - x, nb[1][1] - y) < 12 else g["n"]
    n = RENOMBRA.get(n, n)
    if g["t"] == "tren":
        n = "Puente del ferrocarril" + (f" ({min_ini(n)})" if n else "")
    elif n and re.match(r"(?i)^(puente|viaducto|pasarela)", n):
        pass
    elif n and re.match(r"(?i)^(antigua |antiguo )?(carretera|camino|calle|avenida|pista)", n):
        n = "Puente de la " + min_ini(n) + (f" ({g['ref']})" if g["ref"] and g["ref"] not in n else "")
    elif g["ref"]:
        n = f"Puente de la {g['ref']}"
    elif n:
        n = "Puente: " + n
    else:
        n = "Puente"
    i = CA.cerca(red, x, y, 4, mayor=True)                 # sobre qué río o arroyo está
    if i >= 0 and nom[i] >= 0:
        c = nombres[nom[i]]; n += (" sobre la " if c.split()[0].lower() in FEMENINOS else " sobre el ") + min_ini(c)
    pois.append(dict(t="puente", n=n, x=round(x, 1), y=round(y, 1), d="Puente según OpenStreetMap. La cota es la del fondo bajo el puente, no la del tablero.", p=20, z=z, st=st, f=f, _largo=round(g["largo"])))
log("puentes que no se ponen (fuera del embalse o pasos cortos en la punta de un brazo):", quitados)
for r in infra:
    if r["class"] == "pier":
        x, y = geo.centro(r["geometry"], mc)
        if 0 <= x < W and 0 <= y < H and vaso_c[int(y), int(x)]:
            z, f, st = cota_de(x, y, 1)
            if not any(q["t"] == "edif" and np.hypot(q["x"] - x, q["y"] - y) < 6 for q in pois):
                pois.append(dict(t="edif", n=nombre(r) or "Embarcadero", x=round(x, 1), y=round(y, 1), d="Embarcadero o pantalán según OpenStreetMap.", p=20, z=z, st=st, f=f))
for q in cfg.get("limites_navegacion", []):
    x, y = (float(v) for v in mc.de_utm(q["x"], q["y"]))
    z, f, st = cota_de(x, y, 2)
    pois.append(dict(t="conf", n="Límite de navegación: " + q["n"], x=round(x, 1), y=round(y, 1), d=q["d"], p=20, z=z, st=st, f=f))
sin_agua = []
def _alta(q):
    """za: cota OFICIAL medida de la parte alta de una obra (tablero de un puente, coronación de un azud); zam: su margen.
    En c.json va en la referencia del relieve, como z (la app le suma el desfase)."""
    d_ = dict(za=round(q["za"] - A.get("off", 0.0), 2), zam=q.get("zam", 0.5)) if "za" in q else {}
    if q.get("sec"): d_["sec"] = q["sec"]                 # qué decir cuando el embalse no llega a su pie, si «en seco» no es verdad (un azud que retiene agua del río)
    return d_
TIPOS_APP = ("edif", "puente", "isla", "cerca", "arbol", "conf", "alto", "roca", "canto", "zpesca")   # los de TIPOS en index.html: con otro, la app falla al tocar la marca
for q in cfg.get("pois_extra", []):                       # marcas puestas a mano, con su fuente en la descripción
    if q["t"] not in TIPOS_APP: raise SystemExit(f"extras.json: la marca «{q['n']}» lleva el tipo «{q['t']}», que la app no conoce ({', '.join(TIPOS_APP)})")
    x, y = float(q["x"]), float(q["y"])
    if q.get("al_cauce"):                                 # un vado está en el río: se lleva al cauce antiguo más cercano dentro del margen
        i = cauce_cerca(x, y, max(4, q.get("p", 30) / cell))
        if i >= 0: x, y = i % W + 0.5, i // W + 0.5
    z, f, st = cota_de(x, y, 0)                           # el suelo del sitio mismo; si cae justo fuera, lo de alrededor
    if st == "fuera": z, f, st = cota_de(x, y, 1)
    if st == "fuera" or (z is not None and z > zFull - 2 and not q.get("siempre")):
        sin_agua.append((q["n"], q["x"], q["y"], z)); continue     # fuera del embalse o en la misma orilla de lleno: no es algo que quede bajo el agua
    pois.append(dict(t=q["t"], n=q["n"], x=round(x, 1), y=round(y, 1), d=q["d"], p=q.get("p", 30), z=z, st=st, f=f))
    pois[-1].update(_alta(q))
    pois[-1].update({k: q[k] for k in ("u", "src") if k in q})       # una marca de tipo "zpesca" (zona de pesca) lleva su clase («u») y su fuente («src»)
if sin_agua: log("marcas a mano que no se ponen (fuera del embalse o a menos de 2 m del lleno):", sin_agua)
for q in cfg.get("pois_cambia", []):                      # descripción propia para una marca de las automáticas
    c = min((p for p in pois if p["t"] == q["t"]), key=lambda p: np.hypot(p["x"] - q["x"], p["y"] - q["y"]), default=None)
    if c is not None and np.hypot(c["x"] - q["x"], c["y"] - q["y"]) < 6:
        c.update({k: q[k] for k in ("n", "d", "p") if k in q}); c.update(_alta(q))
        if "a" in q:                                      # la marca automática no cae en su sitio (p. ej. un puente hundido que OpenStreetMap dibuja corrido): se lleva a [x, y]
            xa, ya = float(q["a"][0]), float(q["a"][1]); z, f, st = cota_de(xa, ya, 0)
            if st != "fuera": c.update(x=round(xa, 1), y=round(ya, 1), z=z, st=st, f=f)
    else:
        log("   pois_cambia sin marca cerca:", q.get("n"))
C["pois"] = pois
log(f"marcas: {dict(collections.Counter(q['t'] + '/' + q['st'] for q in pois))}")
for q in pois: log("   ", q["t"], q["n"], q["x"], q["y"], q["z"], q["st"], q.get("_largo", ""))

# ---------------------------------------------------------------- 4. zonas sin navegar (aguas arriba de los límites oficiales)
# Cada límite pinta lo que queda aguas arriba de su punto. Con "hasta" (lista de puntos x, y) la zona acaba en ellos: es el tramo entre el
# primero y esos. "tipo": 1 (rojo: prohibido todo el año; lo normal) o 3 (naranja: con fechas o condiciones, que se cuentan en la ficha).
zona = np.zeros((H, W), bool); zona3 = np.zeros((H, W), bool); Z = []
for q in cfg.get("limites_navegacion", []):
    x, y = (float(v) for v in mc.de_utm(q["x"], q["y"]))
    i = cauce_cerca(x, y, q.get("radio", 25))
    if i < 0:
        log("   límite sin cauce cerca:", q["n"]); continue
    m = rios.aguas_arriba(red.padre, red.orden, np.array([i], np.int64)).reshape(H, W) & lleno
    for h in q.get("hasta", []):
        xh, yh = (float(v) for v in mc.de_utm(h["x"], h["y"])); j = cauce_cerca(xh, yh, h.get("radio", q.get("radio", 25)))
        if j < 0:
            log("   final de zona sin cauce cerca:", q["n"], h); continue
        m &= ~rios.aguas_arriba(red.padre, red.orden, np.array([j], np.int64)).reshape(H, W)
    tz = int(q.get("tipo", 1))
    Z.append(dict(n=q["n"], tipo=tz, ha=round(float(m.sum()) * cell * cell / 1e4, 1), celda=[int(i % W), int(i // W)], dist_m=round(float(np.hypot(i % W + .5 - x, i // W + .5 - y)) * cell)))
    if tz == 3: zona3 |= m
    else: zona |= m
# zonas dadas por un contorno (un espacio protegido, un plano oficial): "pol" son los vértices en UTM; vale el agua del embalse que cae dentro
for q in cfg.get("zonas_poligono", []):
    Pz = [tuple(float(v) for v in mc.de_utm(x, y)) for x, y in q["pol"]]
    imz = Image.new("L", (W, H), 0); ImageDraw.Draw(imz).polygon(Pz, fill=1); m = np.asarray(imz, bool) & lleno
    tz = int(q.get("tipo", 1)); Z.append(dict(n=q["n"], tipo=tz, ha=round(float(m.sum()) * cell * cell / 1e4, 1), contorno=len(Pz)))
    if tz == 3: zona3 |= m
    else: zona |= m
# zonas calculadas aparte (p. ej. el agua donde la norma de pesca no deja pescar, dat/iznajar/tramos_pesca.py): "npy" es una máscara del marco
# guardada en dat/<id>/; "tipo" 1, 3 o 2 (morado: norma de pesca propia)
# "suave": la mancha es tan grande (medio embalse) que a todo color taparía el fondo y el valle de antes de la presa: va en tono claro y con
# una línea fuerte solo donde toca al agua que queda libre
zona2 = np.zeros((H, W), bool); suave2 = np.zeros((H, W), bool); raya2 = np.zeros((H, W), bool); alfa_suave = 85
for q in cfg.get("zonas_mascara", []):
    m = np.load(d0 + q["npy"]).astype(bool) & lleno
    tz = int(q.get("tipo", 2)); Z.append(dict(n=q["n"], tipo=tz, ha=round(float(m.sum()) * cell * cell / 1e4, 1), mascara=q["npy"]))
    if tz == 2 and q.get("suave"):
        suave2 |= m; raya2 |= m & nd.binary_dilation(lleno & ~m, iterations=2)
        if q["suave"] is not True: alfa_suave = int(q["suave"])          # un número es la opacidad (de 0 a 255) en vez de 85: Guadalcacín, con casi todo el embalse en zona
    elif tz == 3: zona3 |= m
    elif tz == 2: zona2 |= m
    else: zona |= m
zona = nd.binary_closing(zona, iterations=1) & lleno
zona3 = nd.binary_closing(zona3, iterations=1) & lleno & ~zona
def _mitad(m):
    return m[:H // 2 * 2, :W // 2 * 2].reshape(H // 2, 2, W // 2, 2).any((1, 3))
a = np.zeros((H // 2, W // 2, 4), np.uint8); a[_mitad(zona)] = (198, 40, 40, 150)
a[_mitad(zona3) & (a[..., 3] == 0)] = (240, 150, 30, 150)
a[_mitad(zona2) & (a[..., 3] == 0)] = (110, 70, 190, 150)
a[_mitad(raya2) & (a[..., 3] == 0)] = (110, 70, 190, 225)
a[_mitad(suave2) & (a[..., 3] == 0)] = (110, 70, 190, alfa_suave)
# tramos de pesca con norma propia (escenarios deportivos, vedados): la línea oficial va por la orilla; se pinta en morado la franja de agua
# pegada a ella (ancho en metros, 100 si no se dice). En la app el morado es la zona de tipo 2
TP = []
for q in cfg.get("tramos_pesca", []):
    P = [tuple(float(v) for v in mc.de_utm(x, y)) for x, y in q["linea"]]
    im = Image.new("L", (W, H), 0); ImageDraw.Draw(im).line(P, fill=1, width=1)
    lin = np.asarray(im, bool)
    m = (nd.distance_transform_edt(~lin) * cell <= float(q.get("ancho", 100))) & lleno
    lab_, n_ = nd.label(m)
    if n_ > 1:                                              # solo el agua del lado de la línea: fuera los trozos sueltos al otro lado de una punta
        toca = np.unique(lab_[nd.binary_dilation(lin, iterations=2) & m]); m &= np.isin(lab_, toca[toca > 0])
    largo = float(sum(np.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]) for i in range(len(P) - 1)) * cell)
    TP.append(dict(n=q["n"], ha=round(float(m.sum()) * cell * cell / 1e4, 1), largo_m=round(largo), en_agua=round(float((lin & lleno).sum()) / max(int(lin.sum()), 1), 2)))
    a[m[:H // 2 * 2, :W // 2 * 2].reshape(H // 2, 2, W // 2, 2).any((1, 3)) & (a[..., 3] == 0)] = (110, 70, 190, 150)
if TP:
    C["tramos_pesca"] = TP; log("tramos de pesca:", TP)
open(O + "zepa.png", "wb").write(capas.png(a))
C["zonas_ha"] = Z; log("zonas sin navegar:", Z)

# ---------------------------------------------------------------- 5. altos sumergidos
idx = np.flatnonzero(vaso.ravel()); T64 = T.astype(np.float64)
oc, oz, os_, oa, _ = rios.altos(T64, vaso, idx[np.argsort(-T64.ravel()[idx], kind="stable")])
fc = fuente.ravel()[oc]; pr = oz - os_
ok = (oa * cell * cell >= 1600) & (oz <= zFull) & (fc != 2) & (pr >= np.where(fc == 0, 1.5, 2.0))
o = np.flatnonzero(ok); o = o[np.argsort(-oa[o], kind="stable")]
C["humps"] = [dict(x=int(oc[k] % W), y=int(oc[k] // W), z=round(float(oz[k]), 1), s=round(float(os_[k]), 1), a=int(round(oa[k] * cell * cell, -2)), f=int(fc[k]), n=i + 1) for i, k in enumerate(o)]
log(f"altos sumergidos: {len(C['humps'])} (láser {sum(1 for h in C['humps'] if h['f'] == 0)}, satélite {sum(1 for h in C['humps'] if h['f'] == 1)})")

# ---------------------------------------------------------------- 6. nombres de parajes (nomenclátor del IGN)
TIPOS = ("Paraje", "Montaña", "Paso de montaña", "Vertientes", "Depresión", "Llanura", "Alineación montañosa", "Hidrónimo puntual",
         "Elemento puntual del paisaje", "Construcción/instalación abierta", "Edificación", "Masa de agua")
L = []
for nb, x, y in pts_ngbe(TIPOS):
    if 0 <= x < W and 0 <= y < H and d_agua[int(y), int(x)] <= 1000:
        L.append((float(d_agua[int(y), int(x)]), nb, x, y))
L.sort()
C["nombres"] = [dict(n=nb, x=round(x, 1), y=round(y, 1)) for d, nb, x, y in L]
log(f"nombres de parajes a menos de 1 km del agua: {len(C['nombres'])}, de ellos dentro del embalse lleno {sum(1 for q in L if q[0] == 0)}")
json.dump(C, open(M + "c.json", "w"), ensure_ascii=False)
log(f"c.json: {os.path.getsize(M + 'c.json') / 1024:.0f} KB; por partes: " + ", ".join(f"{k} {len(json.dumps(v, ensure_ascii=False)) / 1024:.0f}" for k, v in C.items()))
log(round(time.time() - t0), "s")
