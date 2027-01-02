"""Escenas ya recortadas de un embalse: carga, volumen oficial de cada fecha y cota de cada orilla."""
import os, json, pickle, datetime, numpy as np
from scipy import ndimage as nd

def _curva_cambiada(clave, f):
    """Si el embalse cambió de curva de cota y volumen (Mequinenza, el 01-10-2023), devuelve su ficha de bd/curvas_oficiales.json."""
    p = os.path.join(os.path.dirname(os.path.abspath(f)), "curvas_oficiales.json")
    if not os.path.exists(p):
        return None
    for k, c in json.load(open(p, encoding="utf-8")).items():
        if isinstance(c, dict) and c.get("antes") and list(c.get("clave") or []) == list(clave):
            return c
    return None

def al_dia(d, v, t, C):
    """El boletín da cada semana el volumen de la curva que estaba en vigor ese día. Para que toda la serie hable de lo mismo, los volúmenes
    de antes de un cambio de curva se pasan a cota con la curva antigua y de ahí a volumen con la de ahora: así un mismo volumen es siempre
    la misma altura de agua. Por encima del último punto de la tabla se sigue con su última superficie."""
    if C.get("puntos"):
        pts = np.array(C["puntos"], float); pts = pts[np.argsort(pts[:, 0])]; zc, vc = pts[:, 0], pts[:, 1]
        sup = float(C["superficie_ha"][-1]) / 100.0 if C.get("superficie_ha") else float((vc[-1] - vc[-2]) / (zc[-1] - zc[-2]))      # hm3 por metro
    def v_ahora(z):
        z = np.asarray(z, float); return np.where(z > zc[-1], vc[-1] + (z - zc[-1]) * sup, np.interp(z, zc, vc))
    v, t = v.copy(), t.copy(); desde = -10 ** 9
    for a in sorted(C["antes"], key=lambda a: a["hasta"]):
        lim = datetime.date.fromisoformat(a["hasta"]).toordinal(); m = (d > desde) & (d <= lim); desde = lim
        if a.get("pares"):
            # Sin ninguna de las dos curvas publicada (Iznájar: el boletín pasó de 981 a 920 hm3 de capacidad el 04-10-2022, con el mismo
            # nivel de lleno): pares (volumen de antes, volumen de ahora) a igual cota del agua, medidos (el salto del boletín la semana
            # del cambio, la cota del agua de las imágenes de las dos épocas sobre el láser y las dos capacidades).
            pa = np.array(a["pares"], float); v[m] = np.interp(v[m], pa[:, 0], pa[:, 1]); t[m] = t[-1]
            continue
        po = a["polinomio"]; zz = np.arange(float(po["cota0"]), zc[-1] + 6.0, 0.01); vo = sum(c * (zz - float(po["cota0"])) ** i for i, c in enumerate(po["coef"]))
        k = int(np.argmin(vo)); zz, vo = zz[k:], np.maximum.accumulate(vo[k:])            # el polinomio se tuerce en sus primeros metros: solo su parte creciente
        v[m] = v_ahora(np.interp(v[m], vo, zz)); t[m] = t[-1]                 # y su capacidad, la de ahora
    return v, t

def serie(clave, f="/home/user/alta/bd/serie.pkl", cruda=False):
    """Serie del boletín: (día, hm3, capacidad). Con un cambio de curva (ver al_dia) los volúmenes antiguos van pasados a la curva de ahora;
    cruda=True los deja como los publicó el boletín."""
    S = pickle.load(open(f, "rb"))[clave]
    d = np.array([datetime.date.fromisoformat(str(x[0])[:10]).toordinal() for x in S])
    v = np.array([x[2] for x in S], float); t = np.array([x[1] for x in S], float)
    o = np.argsort(d); d, v, t = d[o], v[o], t[o]
    C = None if cruda else _curva_cambiada(clave, f)
    if C:
        v, t = al_dia(d, v, t, C)
    # fuera los datos sin sentido: el embalse aún sin dar de alta (capacidad 0) y las erratas (un valor que se aparta >35 % de sus vecinos)
    ok = t > 0
    for i in range(2, len(v) - 2):
        m = np.median(v[i - 2:i + 3])
        if m > 0 and abs(v[i] - m) / m > 0.35:
            ok[i] = False
    return d[ok], v[ok], t[ok]

def vol(fecha, d, v, hueco=10):
    """Volumen oficial interpolado; None si el dato más cercano queda a más de `hueco` días."""
    x = datetime.date.fromisoformat(fecha).toordinal()
    i = np.searchsorted(d, x)
    if i == 0 or i >= len(d):
        return None
    if d[i] - d[i - 1] > 2 * hueco:
        return None
    return float(np.interp(x, d[i - 1:i + 1], v[i - 1:i + 1]))

def carga(ide, raiz="/home/user/alta/dat"):
    """Devuelve (lista de escenas buenas, roi). Cada escena: dict con id, f, sat, a (agua, bits sobre roi), v (válido)."""
    roi = np.load(f"{raiz}/{ide}/roi.npy")
    E = []
    for lg in ("s2.log", "landsat.log"):
        p = f"{raiz}/{ide}/{lg}"
        if not os.path.exists(p):
            continue
        for l in open(p):
            x = json.loads(l)
            if x.get("ok"):
                E.append(x)
    return E, roi

def lee(ide, e, n, raiz="/home/user/alta/dat"):
    z = np.load(f"{raiz}/{ide}/sat/{e['id']}.npz")
    return np.unpackbits(z["a"])[:n].astype(bool), np.unpackbits(z["v"])[:n].astype(bool)
