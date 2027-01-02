"""Paso 0 del alta de un embalse: presa, marco, relieve láser, agua del día del vuelo, zona de estudio, listas de imágenes de
satélite, vectores (OpenStreetMap por Overture y nomenclátor del IGN) y vistas de las fotos aéreas.
Uso: python3 prepara.py <id> [pasos]      pasos: presa,marco,mdt,vec,agua,listas,vistas (por defecto, todos los que falten)
dat/<id>/marco.json debe traer: clave [cuenca, nombre en el boletín], cap (hm3), nmn_oficial (m), cauce_oficial (m) y
presa_ll [lat, lon] (un punto sobre la presa) o presa [[e, n], [e, n]] (los dos estribos, UTM 30N ETRS89)."""
import sys, os, json, time, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from scipy import ndimage as nd
from PIL import Image, ImageDraw
import mdt, geo, rios, compone as C, agua_laser as AL

ide = sys.argv[1]; pasos = sys.argv[2].split(",") if len(sys.argv) > 2 else None
d0 = f"dat/{ide}/"; fc = d0 + "marco.json"; cfg = json.load(open(fc))
def log(*a):
    print(*a, flush=True)
def guarda():
    json.dump(cfg, open(fc, "w"), ensure_ascii=False)
def toca(p, hecho):
    return (p in pasos) if pasos else not hecho
nmn = float(cfg["nmn_oficial"])


def raya(shape, e0, n1, res, P, ancho, alarga=0.0):
    """Máscara de la línea de la presa (P: dos puntos UTM), alargada por los dos lados una fracción de su largo."""
    a, b = np.array(P[0], float), np.array(P[1], float); v = b - a
    a, b = a - alarga * v, b + alarga * v
    im = Image.new("L", (shape[1], shape[0]), 0)
    ImageDraw.Draw(im).line([((a[0] - e0) / res, (n1 - a[1]) / res), ((b[0] - e0) / res, (n1 - b[1]) / res)], fill=1, width=ancho)
    return np.asarray(im).astype(bool)


def muro_de(shape, e0, n1, res, ancho, alarga=0.0):
    """Máscara de lo que cierra el embalse: la raya de la presa y, si OpenStreetMap los trae, los diques de collado."""
    m = raya(shape, e0, n1, res, cfg["presa"], ancho, alarga)
    for L in cfg.get("presa_lineas", []):
        im = Image.new("L", (shape[1], shape[0]), 0); d = ImageDraw.Draw(im); c = lambda p: ((p[0] - e0) / res, (n1 - p[1]) / res)
        d.line([c(p) for p in L], fill=1, width=ancho)
        # cada dique se alarga un poco por sus dos puntas, para que empalme con la ladera en la que se apoya
        Q = np.asarray(L, float)[::max(1, len(L) // 200)]; D = np.hypot(Q[:, None, 0] - Q[None, :, 0], Q[:, None, 1] - Q[None, :, 1]); i, j = np.unravel_index(np.argmax(D), D.shape)
        if D[i, j] > 0:
            u = (Q[j] - Q[i]) / D[i, j]; s = min(max(alarga, 0.15) * D[i, j], 300.0)
            d.line([c(Q[i]), c(Q[i] - u * s)], fill=1, width=ancho); d.line([c(Q[j]), c(Q[j] + u * s)], fill=1, width=ancho)
        m |= np.asarray(im).astype(bool)
    return m


def afina_presa(z, e0, n1, res):
    """Con diques largos, la presa de verdad es el tramo que cruza el cauce: el que tiene el pie más hondo. Deja en cfg["presa"] sus dos estribos."""
    # pie de la obra: el cuartil bajo del relieve a 200 m a la redonda (el mínimo no vale: el láser deja hoyos sueltos sobre el agua)
    pie = nd.percentile_filter(np.where(np.isfinite(z), z, 9999.), 25, size=int(2 * round(200 / res) + 1))
    corte = nmn - 0.35 * (nmn - float(cfg["cauce_oficial"])); mejor = None
    for L in cfg["presa_lineas"]:
        if list(cfg["presa"][0]) not in [list(p) for p in L]:      # solo la obra principal (la que dio los dos puntos de partida)
            continue
        Q, _ = geo.densifica(np.asarray(L, float), 25.0)
        y = np.clip(((n1 - Q[:, 1]) / res).astype(int), 0, z.shape[0] - 1); x = np.clip(((Q[:, 0] - e0) / res).astype(int), 0, z.shape[1] - 1)
        p = pie[y, x]; i = int(np.argmin(p))
        if mejor is None or p[i] < mejor[0]:
            a = i
            while a > 0 and p[a - 1] < corte:
                a -= 1
            b = i
            while b < len(p) - 1 and p[b + 1] < corte:
                b += 1
            mejor = (float(p[i]), Q[a], Q[b])
    if mejor and np.hypot(*(mejor[1] - mejor[2])) >= 80:
        cfg["presa"] = [[round(float(mejor[1][0])), round(float(mejor[1][1]))], [round(float(mejor[2][0])), round(float(mejor[2][1]))]]
        log(f"   presa afinada al tramo que cruza el cauce (pie a {mejor[0]:.0f} m): {cfg['presa']}, {np.hypot(*(mejor[1] - mejor[2])):.0f} m")
    cfg["presa_afinada"] = True; guarda()


def lados(P, e0, n1, res, d):
    """Los dos puntos a d metros de la presa, uno a cada lado, en celdas (y, x)."""
    a, b = np.array(P[0], float), np.array(P[1], float); c = (a + b) / 2; v = b - a; nrm = np.array([-v[1], v[0]]) / np.hypot(*v)
    return [(int((n1 - q[1]) / res), int((q[0] - e0) / res)) for q in (c + nrm * d, c - nrm * d)]


# ---------------------------------------------------------------- presa: los dos estribos, de OpenStreetMap
if toca("presa", "presa" in cfg):
    import overture
    from shapely import wkb
    lat, lon = cfg["presa_ll"]; r = 0.06
    T = overture.lee("base", "infrastructure", (lon - r, lat - r, lon + r, lat + r)).to_pylist()
    mejor = None; lineas = []
    for f in T:
        if f["class"] != "dam":
            continue
        g = wkb.loads(f["geometry"])
        c = np.asarray(g.exterior.coords if g.geom_type == "Polygon" else g.coords if g.geom_type == "LineString" else g.convex_hull.exterior.coords)[:, :2]
        e, n = geo._T.transform(c[:, 0], c[:, 1]); Q = np.column_stack([e, n])
        e_, n_ = geo._T.transform(lon, lat); dist = float(np.hypot(Q[:, 0] - e_, Q[:, 1] - n_).min())
        lineas.append([[round(float(a)), round(float(b))] for a, b in Q])
        # los dos puntos más alejados entre sí
        D = np.hypot(Q[:, None, 0] - Q[None, :, 0], Q[:, None, 1] - Q[None, :, 1]); i, j = np.unravel_index(np.argmax(D), D.shape)
        cand = dict(dist=dist, largo=float(D[i, j]), P=[[round(float(Q[i, 0])), round(float(Q[i, 1]))], [round(float(Q[j, 0])), round(float(Q[j, 1]))]],
                    n=((f.get("names") or {}).get("primary") or ""))
        if dist < 1500 and (mejor is None or cand["largo"] > mejor["largo"]):
            mejor = cand
    if mejor is None:
        raise SystemExit("no encuentro la presa en OpenStreetMap cerca de presa_ll: poner 'presa' a mano")
    cfg["presa"] = mejor["P"]; cfg["presa_osm"] = dict(n=mejor["n"], largo=round(mejor["largo"]), dist=round(mejor["dist"]))
    if len(lineas) > 1 or mejor["largo"] > 1200:             # presa con diques: se guardan todas las obras de cierre
        cfg["presa_lineas"] = lineas
    log("presa:", cfg["presa"], cfg["presa_osm"]); guarda()

# ---------------------------------------------------------------- marco: hasta dónde llega el embalse lleno
if toca("marco", "marco" in cfg):
    P = cfg["presa"]; cx, cy = np.mean([p[0] for p in P]), np.mean([p[1] for p in P]); R = float(cfg.get("radio_km", 40)) * 1000; res = 50
    for intento in range(4):
        e0, n0, e1, n1 = [int(round(v / 1000) * 1000) for v in (cx - R, cy - R, cx + R, cy + R)]
        f = d0 + f"basto_{int(R / 1000)}.npy"
        if not os.path.exists(f):
            t = time.time(); np.save(f, mdt.baja("Elevacion25830_5", e0, n0, e1, n1, res=res, lado=40000, hilos=3)); log(f"relieve basto ({res} m, {2 * R / 1000:.0f} km de lado): {time.time() - t:.0f} s")
        z = np.load(f); z = np.where(np.isfinite(z), z, 9999.)
        if cfg.get("presa_lineas") and not cfg.get("presa_afinada"):
            afina_presa(z, e0, n1, res); P = cfg["presa"]
        muro = muro_de(z.shape, e0, n1, res, 3, alarga=0.5)
        m = (z <= nmn + 2) & ~muro; lab, _ = nd.label(m, C.S8)
        borde = np.zeros(z.shape, bool); borde[0, :] = borde[-1, :] = borde[:, 0] = borde[:, -1] = True
        cand = []
        for (y, x) in lados(P, e0, n1, res, 250):
            # la celda más baja a menos de 150 m del punto
            y0, x0 = max(0, y - 3), max(0, x - 3); v = np.where(muro[y0:y + 4, x0:x + 4], 9999., z[y0:y + 4, x0:x + 4]); j = np.unravel_index(np.argmin(v), v.shape)
            l = lab[y0 + j[0], x0 + j[1]]
            if l == 0:
                cand.append(None); continue
            r = lab == l; cand.append(dict(m=r, ha=float(r.sum()) * res * res / 1e4, sale=bool((r & borde).any()), z=float(v[j])))
        log("   lados de la presa:", [None if c is None else (round(c["ha"]), c["sale"], round(c["z"], 1)) for c in cand])
        ok = [c for c in cand if c and not c["sale"]]
        if ok:
            arriba = max(ok, key=lambda c: c["ha"]); break
        R *= 1.5
    else:
        raise SystemExit("no consigo cerrar el embalse: revisar la presa")
    ys, xs = np.nonzero(arriba["m"]); mg = 900
    E0, E1 = e0 + xs.min() * res - mg, e0 + (xs.max() + 1) * res + mg; N1, N0 = n1 - ys.min() * res + mg, n1 - (ys.max() + 1) * res - mg
    cell = next(c for c in (10, 15, 20, 25, 30) if (E1 - E0) * (N1 - N0) / (c * c) <= float(cfg.get("celdas_max", 10.5e6)))
    paso = 50 * cell
    E0 = int(np.floor(E0 / 60) * 60); N1 = int(np.ceil(N1 / 60) * 60)
    W = int(np.ceil((E1 - E0) / paso) * 50); H = int(np.ceil((N1 - N0) / paso) * 50)
    cfg["marco"] = [E0, N1, W, H, cell]; cfg["ha_basto"] = round(arriba["ha"])
    log(f"marco: {cfg['marco']} ({W * cell / 1000:.1f} x {H * cell / 1000:.1f} km, {W * H / 1e6:.1f} M de celdas); embalse lleno en el relieve basto: {arriba['ha']:.0f} ha"); guarda()

e0, n1, W, H, cell = cfg["marco"]; n0, e1 = n1 - H * cell, e0 + W * cell; k = int(round(cell / 5))

# ---------------------------------------------------------------- relieve láser a 5 m: de las dos pasadas, la que pilló el embalse más bajo
if toca("mdt", os.path.exists(d0 + "c1_5.npy")):
    P = cfg["presa"]; info = {}
    for cid in ("Elevacion25830_5", "Elevacion25830_2"):
        f = d0 + f"basto25_{cid[-1]}.npy"
        try:
            if not os.path.exists(f):
                np.save(f, mdt.baja(cid, e0, n0, e1, n1, res=25, lado=25000, hilos=3))
            z = np.load(f); hay = np.isfinite(z); zz = np.where(hay, z, 9999.)
            muro = muro_de(z.shape, e0, n1, 25, 3, alarga=0.3)
            lab, _ = nd.label((zz <= nmn + 2) & ~muro, C.S8); mej = None
            for (y, x) in lados(P, e0, n1, 25, 250):
                l = lab[min(max(y, 0), z.shape[0] - 1), min(max(x, 0), z.shape[1] - 1)]
                if l and (mej is None or (lab == l).sum() > mej.sum()):
                    mej = lab == l
            pl = (nd.maximum_filter(zz, 3) - nd.minimum_filter(zz, 3)) < 0.03
            v = np.round(zz[mej & pl], 1); u, c = np.unique(v, return_counts=True)
            info[cid] = dict(cubre=float(hay.mean()), ha_vaso=float(mej.sum() * 625 / 1e4), ha_plano=float((mej & pl).sum() * 625 / 1e4), nivel=float(u[np.argmax(c)]) if len(u) else None,
                             ha_seco=float((mej & ~pl).sum() * 625 / 1e4))
        except Exception as ex:
            info[cid] = dict(error=str(ex)[:200])
    log("pasadas del láser:", json.dumps(info))
    val = {c: i for c, i in info.items() if "error" not in i and i["cubre"] > 0.97 and i["ha_vaso"] > 0}
    if not val:
        raise SystemExit("ninguna pasada del láser cubre el marco")
    cid = max(val, key=lambda c: val[c]["ha_seco"])            # la que deja más vaso en seco
    cfg["cobertura"] = cid; cfg["pasadas"] = info
    t = time.time(); z5 = mdt.baja(cid, e0, n0, e1, n1, res=5, lado=7000, hilos=4)
    log(f"relieve de 5 m ({cid}): {z5.shape}, {time.time() - t:.0f} s, sin dato {np.isnan(z5).mean():.4f}")
    np.save(d0 + "c1_5.npy", z5); guarda(); del z5

# ---------------------------------------------------------------- vectores: OpenStreetMap (Overture) y nomenclátor del IGN
if toca("vec", os.path.exists(d0 + "vec/ngbe.json")):
    import overture, ngbe, pyarrow.parquet as pq
    os.makedirs(d0 + "vec", exist_ok=True); bb = geo.Marco(e0, n1, W, H, cell).caja_lonlat()
    for tema, tipo in (("transportation", "segment"), ("base", "water"), ("places", "place"), ("base", "infrastructure"), ("base", "land_use"), ("divisions", "division_area")):
        f = d0 + f"vec/{tema}_{tipo}.parquet"
        if os.path.exists(f):
            continue
        t = time.time()
        for i in range(3):
            try:
                T = overture.lee(tema, tipo, bb); pq.write_table(T, f); log(f"   {tema} {tipo}: {T.num_rows} filas, {time.time() - t:.0f} s"); break
            except Exception as ex:
                log(f"   {tema} {tipo}: ERROR {str(ex)[:200]}"); time.sleep(5)
    json.dump(ngbe.lee(bb[1], bb[0], bb[3], bb[2], log=log), open(d0 + "vec/ngbe.json", "w"), ensure_ascii=False)

# ---------------------------------------------------------------- agua del día del vuelo, vaso máximo, zona de estudio y muro
if toca("agua", os.path.exists(d0 + "roi.npy") and "v_vuelo_aprox" in cfg):
    z5 = np.load(d0 + "c1_5.npy"); z5 = np.where(np.isfinite(z5), z5, 9999.).astype(np.float32); P = cfg["presa"]
    zmin = z5[:H * k, :W * k].reshape(H, k, W, k).min((1, 3))
    muro = muro_de((H, W), e0, n1, cell, 3, alarga=0.15)
    # Qué lado de la presa es el embalse lo dice el relieve de 25 m (paso mdt): el punto de dentro es el del vaso más alejado de
    # cualquier orilla; el de fuera, la celda más baja del borde del marco (el río, ya aguas abajo).
    zb = np.load(d0 + f"basto25_{cfg['cobertura'][-1]}.npy"); zb = np.where(np.isfinite(zb), zb, 9999.)
    mb = muro_de(zb.shape, e0, n1, 25, 3, alarga=0.3); labb, _ = nd.label((zb <= nmn + 2) & ~mb, C.S8); ref = None
    for (y, x) in lados(P, e0, n1, 25, 250):
        l = labb[min(max(y, 0), zb.shape[0] - 1), min(max(x, 0), zb.shape[1] - 1)]
        if l and (ref is None or (labb == l).sum() > ref.sum()):
            ref = labb == l
    if ref is None:
        raise SystemExit("el vaso no arranca en la presa: revisar")
    dref = nd.distance_transform_edt(ref); yb, xb = np.unravel_index(np.argmax(dref), dref.shape)
    dentro = (min(H - 1, int((yb + .5) * 25 / cell)), min(W - 1, int((xb + .5) * 25 / cell)))
    bor = np.full(zmin.shape, 9999., np.float32); bor[0], bor[-1], bor[:, 0], bor[:, -1] = zmin[0], zmin[-1], zmin[:, 0], zmin[:, -1]
    fuera = np.unravel_index(np.argmin(bor), bor.shape)
    # Si la presa no cierra (aliviaderos con compuertas, diques que no están en OpenStreetMap, una bóveda con la cuerda mal puesta),
    # se tapa el paso más bajo por el que el embalse se saldría, las veces que haga falta, hasta que cierre 4 m por encima del lleno.
    yy_, xx_ = np.ogrid[-4:5, -4:5]; disco = yy_ ** 2 + xx_ ** 2 <= 16; tapones = []
    for _ in range(40):
        zt = np.where(muro, 9999., zmin).astype(np.float64); sem = np.zeros(zmin.shape, bool); sem[fuera] = True
        padre, _o = rios._inunda(zt, sem); ztf = zt.ravel(); i = dentro[0] * W + dentro[1]; mx = -1e9; im = i
        while i >= 0:
            if ztf[i] > mx:
                mx, im = ztf[i], i
            i = padre[i]
        if mx >= nmn + 4:
            break
        y, x = divmod(int(im), W); y0, x0 = max(0, y - 4), max(0, x - 4); y1, x1 = min(H, y + 5), min(W, x + 5)
        muro[y0:y1, x0:x1] |= disco[y0 - y + 4:y1 - y + 4, x0 - x + 4:x1 - x + 4]; tapones.append((x, y, round(float(mx), 1)))
    else:
        raise SystemExit(f"la presa no cierra ni con 40 tapones: revisar ({tapones[:5]})")
    if tapones:
        cfg["tapones"] = tapones; log(f"   la presa no cerraba: {len(tapones)} tapones en los pasos más bajos (celda x, y y cota): {tapones}")
    lab, _ = nd.label((zmin <= nmn + 4) & ~muro, C.S8); l = lab[dentro]
    if l == 0:
        raise SystemExit("el punto de dentro del embalse cae fuera del vaso: revisar")
    vm = lab == l
    if vm[[0, -1], :].any() or vm[:, [0, -1]].any():
        log("   aviso: el vaso hasta 4 m por encima del lleno toca el borde del marco (colas de los ríos)")
    if cfg.get("cauce_oficial") is not None:                   # pozos falsos del relieve dentro del vaso (más bajos que el cauce al pie de la presa)
        if AL.quita_pozos(z5, np.kron(vm, np.ones((k, k), bool)), float(cfg["cauce_oficial"]), log=log):
            np.save(d0 + "c1_5.npy", np.where(z5 >= 9000, np.nan, z5).astype(np.float32))
    # puentes de OpenStreetMap (paso vec): su tablero no es fondo, y en las imágenes de satélite tapa el agua
    import puentes as PU
    Lp = PU.lineas(d0 + "vec/", geo.Marco(e0, n1, W, H, cell))
    p5 = (PU.cerca(z5.shape, Lp, 5, escala=k) & np.kron(nd.binary_dilation(vm, iterations=1), np.ones((k, k), bool))) if Lp else None     # solo los del embalse
    nv5, N = AL.agua_nivel(z5, np.kron(vm, np.ones((k, k), bool)), log=log, puentes=p5, tope=nmn + 1.0)
    # manchas planas a la cota nominal del embalse metidas en un agua más baja: relleno del modelo, no agua a esa cota (lib/agua_laser.py)
    # ("nominal_ign" en marco.json: la cota nominal que usa el modelo cuando no es la del lleno. Tranco de Beas: 638,5 m con el lleno
    # oficial en 641,5; el vuelo pilló el embalse a 614 m y casi toda su lámina viene a 638,5, 24 m por encima de su propia orilla)
    zn_ = float(cfg.get("nominal_ign", nmn))
    rl5 = AL.relleno_nominal(z5, nv5, zn_, log=log)
    mt5 = AL.motas_nominales(z5, zn_, np.kron(vm, np.ones((k, k), bool)), log=log)       # y las celdas sueltas a esa cota en lo que estaba en seco
    if rl5 is not None or mt5 is not None:
        if rl5 is not None:
            cfg["relleno_ha"] = round(float(rl5.sum() * 25 / 1e4), 1)
        if mt5 is not None:
            cfg["motas_ha"] = round(float(mt5.sum() * 25 / 1e4), 1)
        del rl5, mt5
        np.save(d0 + "c1_5.npy", np.where(z5 >= 9000, np.nan, z5).astype(np.float32))
        log("   segunda vuelta del agua del vuelo, con el relleno ya corregido:")
        nv5, N = AL.agua_nivel(z5, np.kron(vm, np.ones((k, k), bool)), log=log, puentes=p5, tope=nmn + 1.0)
    del p5
    a5 = np.isfinite(nv5)
    z, av = AL.a_celda(z5, a5, k); av &= vm
    # Agua aplanada más de 3 m por encima del lleno: no es este embalse, sino otro de aguas arriba con su presa dentro del marco o el río
    # de la cola (Alcántara: el embalse de Torrejón-Tiétar, a 222 m, y el Alagón junto a Coria; el satélite los ve siempre con agua y el
    # mapa los daba por hondos). Se sacan del vaso, con su orilla, y el vaso se queda con el trozo que tiene el agua de este embalse.
    nvc_ = C.nivel_vuelo(nv5, a5, k); otra = av & (nvc_ > nmn + 3.0)
    if otra.any():
        quita = nd.binary_dilation(otra, C.S8, iterations=3) & vm & ~nd.binary_dilation(av & ~otra, C.S8, iterations=1)
        lab2, n2 = nd.label(vm & ~quita, C.S8); cnt2 = np.bincount(lab2[av & ~otra].ravel(), minlength=n2 + 1); cnt2[0] = 0
        vm2 = lab2 == int(cnt2.argmax())
        log(f"   agua de otro nivel (más de 3 m sobre el lleno): {otra.sum() * cell * cell / 1e4:.0f} ha; fuera del vaso {(vm & ~vm2).sum() * cell * cell / 1e4:.0f} ha "
            f"y {(av & ~vm2).sum() * cell * cell / 1e4:.0f} ha de agua del vuelo")
        vm = vm2; av &= vm
    del nvc_
    tot = sum(h for _, h in N); niv = None
    for L, h in sorted(N, reverse=True):                       # el nivel más alto con agua de verdad: ni una charca suelta ni el río de la cola,
        if sum(hh for LL, hh in N if L - 0.3 <= LL <= L) >= 0.05 * tot:      # que el modelo trae plano por encima del embalse (Mequinenza: 121 y 123 m con el embalse a 112)
            niv = L; break
    np.save(d0 + f"z{cell}.npy", z); np.save(d0 + "agua_vuelo.npy", av); np.save(d0 + "vaso_max.npy", vm); np.save(d0 + "muro.npy", muro)
    roi_n = nd.binary_dilation(vm, iterations=3)
    if os.path.exists(d0 + "roi.npy") and os.path.isdir(d0 + "sat") and os.listdir(d0 + "sat"):
        # las escenas de satélite ya procesadas van guardadas por las celdas de la zona de estudio: si el vaso se ha encogido (un dique
        # interior añadido a presa_lineas), la zona se queda como estaba; si creciera, habría que volver a procesarlas
        crece = int((roi_n & ~np.load(d0 + "roi.npy")).sum())
        if crece > max(50, 0.001 * int(roi_n.sum())):
            raise SystemExit("la zona de estudio crece y ya hay escenas de satélite procesadas: borrar dat/<id>/sat y repetir corre_sat.py")
        if crece:                                              # unas pocas celdas (un tablero de puente quitado del relieve): no merece repetir el satélite
            log(f"   la zona de estudio crecería {crece} celdas: se deja como estaba")
        log(f"   la zona de estudio se queda como estaba ({int(np.load(d0 + 'roi.npy').sum())} celdas; la del vaso de ahora serían {int(roi_n.sum())}): valen las escenas ya procesadas")
    else:
        np.save(d0 + "roi.npy", roi_n)
    np.save(d0 + "nivel.npy", C.nivel_vuelo(nv5, a5, k, ppal=niv)); del nv5, a5
    np.save(d0 + "puentes.npy", (PU.cerca((H, W), Lp, 3) & vm) if Lp else np.zeros((H, W), bool))
    cfg["niveles_vuelo"] = [[round(L, 2), round(h, 1)] for L, h in N]; cfg["z_agua_vuelo"] = round(niv + 0.35, 2)
    # volumen aproximado con el agua a la cota del vuelo: capacidad menos lo que cabe entre esa cota y el lleno según el láser
    zs = np.sort(z[vm & ~av]); zg = np.arange(cfg["z_agua_vuelo"], nmn + 0.01, 0.05)
    Ag = (int(av.sum()) + np.searchsorted(zs, zg, side="right")) * cell * cell / 1e6
    cfg["v_vuelo_aprox"] = round(float(cfg["cap"]) - float(np.sum((Ag[1:] + Ag[:-1]) / 2 * np.diff(zg))), 1) if len(zg) > 1 else float(cfg["cap"])
    cfg["aplanado"] = bool(niv >= nmn - 0.3)                  # el modelo del IGN trae el embalse aplanado a su nivel de lleno: dentro no hay láser
    for kk, vv in (("hilos", 3), ("zBase", int(np.floor(float(cfg["cauce_oficial"]) - 4))),
                   # la cota se guarda en 4094 escalones: 2 cm cada uno si la presa no pasa de unos 75 m; si es más alta, escalones mayores para que quepa hasta 5 m por encima del lleno
                   ("zEsc", int(min(50, 4094 // (nmn + 5 - np.floor(float(cfg["cauce_oficial"]) - 4))))), ("z3", int(np.floor((float(cfg["cauce_oficial"]) - 12) / 10) * 10)),
                   ("T_curvas", 3000 if cell >= 15 else 2000), ("banda", 5), ("pf", 5)):
        cfg.setdefault(kk, vv)
    log(f"vaso hasta {nmn + 4:.0f} m: {vm.sum() * cell * cell / 1e4:.0f} ha; agua del día del vuelo {av.sum() * cell * cell / 1e4:.0f} ha a {niv:.2f} m "
        f"(se da por buena la cota láser desde {cfg['z_agua_vuelo']}); niveles {cfg['niveles_vuelo']}; volumen aproximado ese día {cfg['v_vuelo_aprox']} hm3")
    guarda(); del z5

# ---------------------------------------------------------------- listas de imágenes de satélite
if toca("listas", os.path.exists(d0 + "landsat.json")):
    import sat, esc
    fd, fv, ft = esc.serie(tuple(cfg["clave"])); corte = float(cfg["v_vuelo_aprox"]) + 0.03 * float(cfg["cap"])
    bb = geo.Marco(e0, n1, W, H, cell).caja_lonlat()
    roi = np.load(d0 + "roi.npy"); ys, xs = np.nonzero(roi); mc = geo.Marco(e0, n1, W, H, cell)
    lo, la = mc.lonlat([xs.min(), xs.max(), xs.min(), xs.max()], [ys.min(), ys.min(), ys.max(), ys.max()]); bbr = (float(min(lo)), float(min(la)), float(max(lo)), float(max(la)))
    t = time.time(); tes = sat.teselas_s2(bbr); D = {}
    for ts in tes:
        for f, n, u in sat.escenas_s2(ts):
            D.setdefault(f, {})[ts] = (n, u)                 # la última reprocesada de cada día y tesela
        log(f"   Sentinel, tesela {ts}: {len(D)} fechas, {time.time() - t:.0f} s")
    S = []
    for f in sorted(D):
        v = esc.vol(f, fd, fv)
        if v is None or v <= 0:
            continue
        S.append((f, D[f][sorted(D[f])[0]][0], [D[f][ts][1] for ts in sorted(D[f])], v))
    def aclara(L, vol, tope):
        """Como mucho `tope` escenas por cada tramo de medio punto de capacidad, repartidas en el tiempo."""
        por = {}
        for x in L:
            por.setdefault(int(vol(x) / (0.005 * float(cfg["cap"]))), []).append(x)
        sal = []
        for kb in sorted(por):
            q = por[kb]; sal += q if len(q) <= tope else [q[int(round(i))] for i in np.linspace(0, len(q) - 1, tope)]
        return sorted(sal, key=lambda x: str(x[0]))
    baja = aclara([x for x in S if x[3] < corte], lambda x: x[3], 3); alta = [x for x in S if x[3] >= corte][::3]
    json.dump([x[:3] for x in baja + alta], open(d0 + "s2.json", "w")); log(f"Sentinel: teselas {tes}; {len(S)} fechas con volumen; por debajo de {corte:.0f} hm3 {len(baja)}, por encima (una de cada tres) {len(alta)}")
    pts = mc.lonlat(xs[::max(1, len(xs) // 3000)], ys[::max(1, len(ys) // 3000)])
    t = time.time(); L = sat.escenas_landsat(bbr, puntos=pts); K = []
    for x in L:
        v = esc.vol(x[0], fd, fv)
        if v is None or v <= 0 or x[1].endswith("_T2"):
            continue
        K.append((x, v))
    bajaL = [x for x, v in aclara([(x, v) for x, v in K if v < corte], lambda q: q[1], 5)]; altaL = [x for x, v in K if v >= corte][::4]
    json.dump(bajaL + altaL, open(d0 + "landsat.json", "w")); log(f"Landsat: {len(L)} escenas, {len(K)} con volumen y bien colocadas; bajas {len(bajaL)}, altas (una de cada cuatro) {len(altaL)}; {time.time() - t:.0f} s")
    cfg["teselas_s2"] = tes; cfg["v_corte"] = round(corte, 1); guarda()

# ---------------------------------------------------------------- vistas: las fotos aéreas y los mapas del IGN, a la escala del marco
if toca("vistas", os.path.exists(d0 + "vistas/cubre.json")):
    import wms
    os.makedirs(d0 + "vistas", exist_ok=True)
    capas = [("wms/pnoa-historico", "AMS_1956-1957", "f1956"), ("wms/pnoa-historico", "Interministerial_1973-1986", "f1975"), ("wms/pnoa-historico", "Nacional_1981-1986", "f1981"),
             ("wms/pnoa-historico", "OLISTAT", "f1997"), ("wms/primera-edicion-mtn", "MTN50", "mapa"), ("wms-inspire/mapa-raster", "mtn_rasterizado", "ign"), ("wms/pnoa-historico", "SIGPAC", "sigpac")]
    capas += [("wms/pnoa-historico", f"PNOA{a}", f"pnoa{a}") for a in range(2004, 2025)] + [("wms-inspire/pnoa-ma", "OI.OrthoimageCoverage", "pnoa-ma")]
    res = json.load(open(d0 + "vistas/cubre.json")) if os.path.exists(d0 + "vistas/cubre.json") else {}
    for srv, capa, nom in capas:
        f = d0 + f"vistas/{nom}.jpg"
        if os.path.exists(f) and nom in res:
            continue
        t = time.time()
        try:
            im = wms.marco(srv, capa, e0, n1, W, H, cell); v, cub = wms.vacia(im); im.save(f, quality=85); res[nom] = round(cub, 3); log(f"   {nom}: cubre {cub:.3f}, {time.time() - t:.0f} s")
        except Exception as ex:
            log(f"   {nom}: ERROR {str(ex)[:160]}")
        json.dump(res, open(d0 + "vistas/cubre.json", "w"))
# Embalse encajado ("luz": true en marco.json): normales del relieve, para aclarar las laderas en sombra al clasificar las imágenes (lib/luz.py)
if cfg.get("luz") and (pasos is None or "luz" in pasos or "agua" in pasos or not os.path.exists(d0 + "luz.npz")):
    import luz; log("normales del relieve para la corrección de sombras: " + luz.normales(d0, cfg))
log("hecho")
