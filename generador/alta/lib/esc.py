"""Escenas ya recortadas de un embalse: carga, volumen oficial de cada fecha y cota de cada orilla."""
import os, json, pickle, datetime, numpy as np
from scipy import ndimage as nd

def serie(clave, f="/home/user/alta/bd/serie.pkl"):
    S = pickle.load(open(f, "rb"))[clave]
    d = np.array([datetime.date.fromisoformat(str(x[0])[:10]).toordinal() for x in S])
    v = np.array([x[2] for x in S], float); t = np.array([x[1] for x in S], float)
    o = np.argsort(d); d, v, t = d[o], v[o], t[o]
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
