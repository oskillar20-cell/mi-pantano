"""Tabla propia de cota, superficie y volumen para un embalse que el relieve del IGN trae aplanado a su nivel de lleno y del que no hay
tabla oficial publicada (Alcántara). Dentro del vaso no hay láser, así que la cota de cada volumen no se puede medir sobre él.
Lo que se sabe:
  - lleno: la cota del nivel máximo normal y la superficie del contorno que el IGN aplanó (es la orilla a esa cota);
  - la superficie de agua a cada volumen, medida en las imágenes de satélite. Se queda corta: las calas de menos de un par de píxeles no se
    ven, y la franja alta del vaso, que se moja pocos años, tiene matorral que tapa el agua cuando por fin se inunda;
  - el relieve de radar Copernicus de 30 m (2011-2015), que pilló el embalse bajo: por encima del agua de su día es terreno de verdad.
    Sobre él se mide la cota del agua de cada imagen (lib/umbral.nivel_escena). Sus alturas absolutas no son de fiar al decímetro (otro
    geoide, y la imagen marca la orilla algo baja), pero las diferencias de altura entre niveles sí.
Con eso: cota(V) = lleno - suma de dV / superficie, con superficie = r x (la de las imágenes) hasta el 85 % de la capacidad y, de ahí a
lleno, en línea recta hasta la del contorno del IGN. r sale de pedir que la curva suba entre niveles lo mismo que las cotas medidas sobre
Copernicus; el desfase constante c entre unas y otras se ajusta aparte y no entra en la tabla (la tabla cuelga del nivel de lleno).
La tabla se guarda en marco.json como `curva_oficial` con "propia": true, y el resto del alta la usa como usa una tabla oficial
(cota de cada imagen, reparto de la orilla en altura); los textos de la ficha dicen que es propia."""
import os, json, numpy as np
from scipy import ndimage as nd
import umbral as U

R_TIPICO = 1.08          # si Copernicus no sirve (pilló el embalse lleno): lo que se quedan cortas las imágenes en Mequinenza (6 %) y aquí


def _copernicus(d0, cfg):
    f = d0 + "cop.npy"
    if not os.path.exists(f):
        import copdem
        e0, n1, W, H, cell = cfg["marco"]
        np.save(f, copdem.zona(e0, n1 - H * cell, e0 + W * cell, n1, cell, int(cfg.get("epsg", 25830))))
    return np.load(f)


def _sup_llena(d0, cfg, av):
    """Superficie (km2) del contorno aplanado, contada en el relieve de 5 m (las celdas de trabajo, de 15 o 20 m, cuentan como agua
    las que lo son en un tercio: en un embalse de orilla muy recortada sobran un 7 %)."""
    e0, n1, W, H, cell = cfg["marco"]; k = int(round(cell / 5)); f = d0 + "c1_5.npy"
    if not os.path.exists(f) or not cfg.get("niveles_vuelo"):
        return float(av.sum() * cell * cell / 1e6)
    niv = max(cfg["niveles_vuelo"], key=lambda x: x[1])[0]; z5 = np.load(f, mmap_mode="r"); cerca = nd.binary_dilation(av, iterations=1); n = 0
    for y in range(0, H, 200):
        b = np.asarray(z5[y * k:(y + 200) * k]); m = np.kron(cerca[y:y + 200], np.ones((k, k), bool))[:b.shape[0], :b.shape[1]]
        n += int(((np.abs(b - niv) < 0.005) & m).sum())
    return float(n * 25 / 1e6)


def zona_medida(cop, av, cell, log=print, pend_max=12.0):
    """Celdas del vaso donde Copernicus es terreno de verdad y sirve para medir niveles: fuera de sus láminas de agua (manchas exactamente
    llanas), a más de 1,2 m por encima de la lámina más cercana y de 40 m de ella, a más de 20 m del borde del vaso y en pendiente suave.
    Copernicus es un mosaico de pasadas con el embalse a distinta altura: solo vale la zona de las láminas más bajas, lejos de las altas
    (junto a una lámina alta, lo que parece orilla es agua de otra pasada)."""
    rng = nd.maximum_filter(cop, 3) - nd.minimum_filter(cop, 3)
    lab, nl = nd.label((rng < 0.02) & av, np.ones((3, 3))); tam = np.bincount(lab.ravel(), minlength=nl + 1); tam[0] = 0
    pl = (tam >= 6)[lab]
    if pl.sum() * cell * cell / 1e4 < 50:
        return None, dict(motivo="Copernicus no trae láminas de agua dentro del vaso")
    zz = np.round(cop[pl] * 2) / 2; u, c = np.unique(zz, return_counts=True); ha = c * cell * cell / 1e4
    gordos = u[ha >= 0.05 * ha.sum()]; z_baja = float(gordos.min())
    niveles = [[float(a), float(b)] for a, b in zip(u, ha) if b >= 0.01 * ha.sum()]
    dd, idx = nd.distance_transform_edt(~pl, return_indices=True); nivc = cop[idx[0], idx[1]]
    alta = pl & (cop > z_baja + 3.0)
    lejos = nd.distance_transform_edt(~alta) * cell > 1500 if alta.any() else np.ones_like(av)
    gy, gx = np.gradient(nd.gaussian_filter(cop, 0.7), cell); pc = np.hypot(gx, gy) * 100
    dist = nd.distance_transform_edt(av) * cell
    base = av & ~pl & (nivc <= z_baja + 1.5) & lejos & (cop > nivc + 1.2) & (dd * cell > 40) & (dist > 20) & (pc < pend_max)
    info = dict(niveles_cop=niveles, z_baja=z_baja, ha=float(base.sum() * cell * cell / 1e4), pend_max=pend_max,
                ha_laminas_bajas=float((pl & (cop <= z_baja + 1.5)).sum() * cell * cell / 1e4), ha_laminas=float(pl.sum() * cell * cell / 1e4))
    log(f"   Copernicus: láminas de agua a {', '.join(f'{a:.1f} m ({b:.0f} ha)' for a, b in niveles)}; zona de medida (junto a las de {z_baja:.1f} m): {info['ha']:.0f} ha de terreno suave")
    return base, info


def terreno(d0, cfg, av, z_ign, z_full, log=print, uniforme=False):
    """Copernicus como terreno de comparación dentro de un vaso aplanado (hace el papel que hace el láser en los demás embalses).
    Primero se le quita su propio sesgo, medido contra el láser del IGN en la tierra seca de alrededor, por clases de pendiente (es un
    modelo de superficie de 30 m: en llano queda algo bajo y en ladera fuerte, alto). Devuelve un diccionario con
      copc:   Copernicus corregido (malla entera);
      medida: celdas del vaso donde es terreno de verdad sin dudas (zona de medida, sin límite de pendiente): para medir el corrimiento
              de la orilla de satélite;
      valido: celdas del vaso donde es terreno (fuera de las láminas de agua de cualquiera de sus pasadas, a más de 1,2 m por encima y a
              más de 40 m de ellas): para dar altura a lo que ninguna imagen ha visto mojado;
      pend:   pendiente de Copernicus (%);
    o None si Copernicus no trae láminas de agua dentro del vaso (pilló el embalse lleno: no hay nada que comparar).
    uniforme=True: dentro del vaso se descuenta en todas las pendientes el sesgo del terreno llano de alrededor. En Mediano, con la corrección
    por clases de pendiente, el desfase entre la curva y las cotas del agua medidas sobre el radar crecía con la pendiente (de +0,7 m en
    llano a +2,1 m entre el 8 y el 12 %); con la del llano para todo sale +0,7 m en todas las clases. Lo que el radar sube con la pendiente
    en la tierra seca es la vegetación de las laderas, y en la franja que el embalse deja al aire cada año no la hay."""
    e0, n1, W, H, cell = cfg["marco"]; cop = _copernicus(d0, cfg)
    gy, gx = np.gradient(nd.gaussian_filter(cop, 0.7), cell); pc = (np.hypot(gx, gy) * 100).astype(np.float32)
    medida, info = zona_medida(cop, av, cell, lambda *a: None, pend_max=1e9)
    if medida is None:
        return None
    fuera = nd.distance_transform_edt(~av) * cell
    tierra = (~av) & (fuera > 40) & (fuera < 800) & np.isfinite(cop) & np.isfinite(z_ign) & (z_ign > z_full + 0.5) & (z_ign < z_full + 57)
    BOR = [0, 3, 6, 10, 15, 22, 30, 45, 1e9]; corr = np.zeros_like(cop); ses = []
    for a, b in zip(BOR[:-1], BOR[1:]):
        m = tierra & (pc >= a) & (pc < b)
        s = float(np.median((cop - z_ign)[m])) if m.sum() >= 500 else 0.0
        corr[(pc >= a) & (pc < b)] = s; ses.append([a if a else 0, int(m.sum()), s])
    if uniforme:
        corr[:] = ses[0][2]
    copc = (cop - corr).astype(np.float32)
    rng = nd.maximum_filter(cop, 3) - nd.minimum_filter(cop, 3)
    lab, nl = nd.label((rng < 0.02) & av, np.ones((3, 3))); tam = np.bincount(lab.ravel(), minlength=nl + 1); tam[0] = 0
    pl = (tam >= 6)[lab]; dd, idx = nd.distance_transform_edt(~pl, return_indices=True); nivc = cop[idx[0], idx[1]]
    valido = av & ~pl & (cop > nivc + 1.2) & (dd * cell > 40)
    log("   Copernicus contra el láser del IGN en la tierra seca de alrededor (Copernicus - IGN): " + ", ".join(f"{a:.0f} %: {s:+.2f} m" for a, _, s in ses)
        + f"; dentro del vaso es terreno de verdad en {valido.sum() * cell * cell / 1e4:.0f} ha ({medida.sum() * cell * cell / 1e4:.0f} ha sin dudas)")
    return dict(copc=copc, medida=medida, valido=valido, pend=pc, info=dict(sesgo=ses, uniforme=bool(uniforme), ha_valido=float(valido.sum() * cell * cell / 1e4), ha_medida=float(medida.sum() * cell * cell / 1e4)))


def pares(zc, A, V, vol, minimo=(40, 80, 80)):
    """Cota del agua de cada escena sobre las celdas de cota conocida zc (nan donde no). Filas [V, z] de las bien medidas: con celdas
    de sobra cerca de la cota, por debajo y por encima."""
    con = np.where(np.isfinite(zc))[0]
    if len(con) < 500:
        return np.zeros((0, 2))
    o = con[np.argsort(zc[con])]; zo = zc[o]; P = []
    for i in range(len(vol)):
        z_, fa, nm = U.nivel_escena(zo, o, A[i], V[i]); vis = V[i][o]
        a_, b_ = np.searchsorted(zo, z_ - 1), np.searchsorted(zo, z_ + 1)
        if vis[a_:b_].sum() >= minimo[0] and vis[:a_].sum() >= minimo[1] and vis[b_:].sum() >= minimo[2]:
            P.append((vol[i], z_))
    return np.array(P) if P else np.zeros((0, 2))


def factor(d0, cfg, roi, av, z_ign, z_full, ESC, area_img, V0, z_w, sesgo, log=print):
    """Embalse que el relieve del IGN trae relleno casi hasta el lleno y del que no hay tabla oficial (Mediano, Yesa): por debajo del relleno
    la cota de cada volumen sale de sumar dz = dV / superficie de las imágenes, desde el relleno (z_w, V0) hacia abajo. Cuánto hay que
    corregir esa superficie se mide con la cota del agua de las escenas sobre el relieve de radar Copernicus, allí donde pilló el embalse
    bajo y es terreno de verdad (corregido antes contra el láser de la tierra seca de alrededor: `terreno`). Se ajusta la forma (cuánto
    sube la curva entre niveles) con un desfase constante libre, que se devuelve aparte: si sale grande, el nivel de lleno o el relieve de
    radar no están donde se cree. Devuelve (terreno, info); info lleva `c` solo si se ha podido medir."""
    T = terreno(d0, cfg, av, z_ign, z_full, log, uniforme=True)
    if T is None:
        return None, dict(motivo="Copernicus no trae láminas de agua dentro del vaso (pilló el embalse lleno)")
    zc = np.where(T["medida"] & (T["pend"] < 12.0), T["copc"], np.nan)[roi].astype(np.float32); P = []
    for t in ESC:
        p = pares(zc, *ESC[t])
        if len(p):
            p = p.copy(); p[:, 1] -= float(sesgo.get(t, 0.0)); P.append(p)
    P = np.vstack(P) if P else np.zeros((0, 2))
    P = P[(P[:, 0] < V0 - 1.0) & (P[:, 1] < z_w - 1.0)] if len(P) else P
    if len(P) < 15 or np.ptp(P[:, 1]) < 5.0:
        # sin niveles el radar tampoco vale de terreno de comparación: en Yesa solo deja 77 ha fiables, en la franja alta, con tamarices,
        # y queda 2 m y medio por encima de una curva que la coronación de la presa y ocho escenas sobre el láser dan por buena
        return None, dict(n=int(len(P)), motivo="pocos niveles medidos sobre Copernicus")
    vg = np.linspace(max(1.0, float(P[:, 0].min()) - 5.0), V0, 1201); ai = np.maximum(np.asarray(area_img(vg), float), 1e-3)
    I = np.concatenate([[0.0], np.cumsum(np.diff(vg) * 2 / (ai[1:] + ai[:-1]))]); I = I[-1] - I           # metros que se bajan desde z_w hasta cada volumen, con c = 1
    Ip = np.interp(P[:, 0], vg, I); cs = np.arange(0.80, 1.4001, 0.005); err = []
    for c_ in cs:
        d_ = (z_w - Ip / c_) - P[:, 1]; err.append(float(np.mean(np.abs(d_ - np.median(d_)))))
    c = float(cs[int(np.argmin(err))]); d_ = (z_w - Ip / c) - P[:, 1]; des = float(np.median(d_))
    # con el desfase fijado en cero (cotas absolutas de Copernicus ya corregidas): el c que deja la mediana en cero, para comparar
    c_abs = float(np.clip(np.median(Ip / np.maximum(z_w - P[:, 1], 0.5)), 0.5, 2.0))
    info = dict(c=c, c_abs=c_abs, n=int(len(P)), desfase=des, desv=float(np.mean(np.abs(d_ - des))), z_pares=[float(P[:, 1].min()), float(P[:, 1].max())],
                v_pares=[float(P[:, 0].min()), float(P[:, 0].max())], err_c={f"{a:.2f}": round(b, 3) for a, b in zip(cs[::4], err[::4])},
                pares_lista=[[round(float(v), 1), round(float(z), 2)] for v, z in P[np.argsort(P[:, 0])]])
    log(f"   relieve de radar: {len(P)} niveles medidos entre {P[:, 0].min():.0f} y {P[:, 0].max():.0f} hm3 ({P[:, 1].min():.1f} a {P[:, 1].max():.1f} m); la superficie de las imágenes casa con "
        f"ellos multiplicada por {c:.3f} (fallo medio {info['desv']:.2f} m), con la curva {des:+.2f} m respecto a sus cotas (si pasa de medio metro, "
        f"el nivel de lleno no está en el relieve donde dice zfull_ign); sin dejar desfase saldría {c_abs:.3f}")
    return T, info


def tabla(d0, cfg, roi, av, ESC, area_img, cap, log=print):
    """ESC: {sensor: (A, V, vol)} con las matrices de agua y de celdas vistas de cada escena; area_img(v) -> km2 que ven las imágenes.
    Devuelve dict(curva=<para marco.json>, info=<para fondo_info.json>)."""
    e0, n1, W, H, cell = cfg["marco"]; nmn = float(cfg["nmn_oficial"])
    A_full = _sup_llena(d0, cfg, av)                                   # km2 del contorno aplanado: la superficie a lleno
    # "tabla_sup_llena" (ha) en marco.json: la superficie OFICIAL a lleno cuando no casa con el contorno del relieve. El boletín da el
    # volumen que sale de la tabla del explotador, y es esa tabla la que hay que imitar para pasar de volumen a cota. En Belesar la ficha
    # oficial da 1.909,65 ha y el contorno del IGN tiene 1.173: los tres datos oficiales que se conocen (655 hm3 y 1.909,65 ha a la cota
    # 330, y 49 hm3 por debajo de la 270) casan entre sí, y con las superficies de verdad no cabrían 606 hm3 en esos 60 m.
    A_cont = A_full
    if cfg.get("tabla_sup_llena"):
        A_full = float(cfg["tabla_sup_llena"]) / 100.0
    v_lo = min(float(np.min(ESC[t][2])) for t in ESC) * 0.99
    vg = np.linspace(v_lo, cap, 1201); ai = np.maximum(np.asarray(area_img(vg), float), 1e-3); Vb = 0.85 * cap
    # la superficie de las imágenes viene en escalones (ajuste monótono de pocas escenas): se alisa, sin dejar de crecer
    ai = np.maximum.accumulate(nd.gaussian_filter1d(ai, 0.025 * cap / (vg[1] - vg[0]), mode="nearest"))

    def curva(r):
        a = r * ai; ab = float(np.interp(Vb, vg, a))
        a = np.where(vg > Vb, ab + (A_full - ab) * (vg - Vb) / (cap - Vb), a)
        a = np.minimum(np.maximum.accumulate(a), A_full)
        dz = np.concatenate([[0.0], np.cumsum(np.diff(vg) * 2 / (a[1:] + a[:-1]))])       # subida desde v_lo
        return nmn - (dz[-1] - dz), a

    info = dict(A_full_ha=A_full * 100, A_contorno_ha=A_cont * 100, Vb=Vb, nmn=nmn); P = np.zeros((0, 2)); r = R_TIPICO; c = None
    try:
        cop = _copernicus(d0, cfg); base, iz = zona_medida(cop, av, cell, log); info.update(iz)
    except Exception as ex:
        base = None; info["motivo"] = "Copernicus no se pudo leer: " + str(ex)[:100]
    if base is not None and base.sum() >= 2000:
        zc = np.where(base, cop, np.nan)[roi].astype(np.float32)
        P = np.vstack([pares(zc, *ESC[t]) for t in ESC])
    med = P[P[:, 0] <= Vb] if len(P) else P
    if len(med) >= 15 and np.ptp(med[:, 1]) >= 5.0:
        rs = np.arange(0.90, 1.4001, 0.005); err = []
        for r_ in rs:
            z_, _ = curva(r_); d_ = np.interp(med[:, 0], vg, z_) - med[:, 1]
            err.append(float(np.mean(np.abs(d_ - np.median(d_)))))
        r = float(rs[int(np.argmin(err))])
        z_, _ = curva(r); d_ = np.interp(med[:, 0], vg, z_) - med[:, 1]; c = float(np.median(d_))
        alt = P[P[:, 0] > Vb]; da = (np.interp(alt[:, 0], vg, z_) - alt[:, 1] - c) if len(alt) else np.zeros(0)
        info.update(r=r, c=c, pares=int(len(med)), desv=float(np.mean(np.abs(d_ - c))), z_pares=[float(med[:, 1].min() + c), float(med[:, 1].max() + c)],
                    v_pares=[float(med[:, 0].min()), float(med[:, 0].max())], pares_altos=int(len(alt)), altos_dif=float(np.median(da)) if len(da) else None,
                    err_r={f"{a:.2f}": round(b, 3) for a, b in zip(rs[::4], err[::4])})
        log(f"   tabla propia: {len(med)} niveles medidos sobre Copernicus entre {info['v_pares'][0]:.0f} y {info['v_pares'][1]:.0f} hm3; la superficie de las imágenes casa con ellos "
            f"multiplicada por {r:.3f}; desfase constante {c:+.2f} m (geoide de Copernicus y sesgo de la orilla), fallo medio {info['desv']:.2f} m"
            + (f"; los {len(alt)} niveles por encima del 85 % quedan {np.median(da):+.2f} m respecto a la tabla" if len(da) else ""))
    elif cfg.get("tabla_ancla"):
        # sin niveles sobre Copernicus, pero con un punto oficial suelto (Belesar: el nivel mínimo de explotación de la concesión, 270 m,
        # y el volumen que queda por debajo, 655 - 606 de volumen útil = 49 hm3): r es el que hace pasar la tabla por él. En un cañón de
        # 100 a 200 m de ancho las imágenes se dejan mucha más orilla que en un embalse abierto, y el 1,08 típico se queda corto.
        za, va = [float(x) for x in cfg["tabla_ancla"][:2]]; rs = np.arange(0.90, 2.0001, 0.005)
        err = [abs(float(np.interp(va, vg, curva(r_)[0])) - za) for r_ in rs]; r = float(rs[int(np.argmin(err))])
        info.update(r=r, c=None, pares=int(len(med)), ancla=[za, va], ancla_err=float(min(err)), motivo=info.get("motivo", "pocos niveles medidos sobre Copernicus"))
        log(f"   tabla propia: sin niveles medidos sobre Copernicus ({info['motivo']}); la superficie de las imágenes va multiplicada por {r:.3f} para que la tabla "
            f"pase por el punto oficial de {va:.0f} hm3 a {za:.1f} m (queda a {min(err):.2f} m)")
    else:
        info.update(r=r, c=None, pares=int(len(med)), motivo=info.get("motivo", "pocos niveles medidos sobre Copernicus"))
        log(f"   tabla propia: sin niveles medidos sobre Copernicus ({info['motivo']}); superficie de las imágenes por {r:.2f}, lo típico")
    z_, a_ = curva(r)
    zs = np.arange(np.ceil(z_[0] * 4) / 4, nmn + 1e-6, 0.25); vs = np.interp(zs, z_, vg); ars = np.interp(vs, vg, a_) * 100.0
    zs = np.concatenate([[float(z_[0])], zs]); vs = np.concatenate([[float(vg[0])], vs]); ars = np.concatenate([[float(a_[0] * 100)], ars])
    vs[-1] = cap; ars[-1] = A_full * 100
    info["pares_lista"] = [[round(float(v), 1), round(float(z + (c or 0.0)), 2)] for v, z in P[np.argsort(P[:, 0])]] if len(P) else []
    curva_ = dict(puntos=[[round(float(z), 3), round(float(v), 2)] for z, v in zip(zs, vs)], superficie_ha=[round(float(a), 1) for a in ars], propia=True, dato=0.0,
                  fuente="tabla propia: el nivel de lleno y su " + ("superficie oficial" if cfg.get("tabla_sup_llena") else "contorno (IGN)")
                         + ", la superficie de agua de las imágenes de satélite y "
                         + (f"un punto oficial ({cfg['tabla_ancla'][1]:g} hm³ a la cota {cfg['tabla_ancla'][0]:g})" if info.get("ancla") else "el relieve de radar Copernicus"))
    log(f"   tabla propia: de {zs[0]:.2f} m ({vs[0]:.0f} hm3, {ars[0]:.0f} ha) a {zs[-1]:.2f} m ({vs[-1]:.0f} hm3, {ars[-1]:.0f} ha); " +
        ", ".join(f"{z:.0f} m: {v:.0f} hm3" for z, v in zip(zs, vs) if abs(z - round(z)) < 1e-6 and int(round(z)) % 4 == 0))
    return dict(curva=curva_, info=info)
