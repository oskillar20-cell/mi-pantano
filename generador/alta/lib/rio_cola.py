"""El río en las colas. Con el embalse bajo, por las colas sigue corriendo el río: agua que las imágenes ven unida a la del embalse pero que
está más alta que él. Si se cuenta como embalse, el cauce de la cola sale muchos metros más hondo de lo que es y a la curva le sobra
superficie. Aquí se mide, tramo a tramo del vaso, con qué volumen de embalse llega el embalse a ese tramo: mientras no llega, el agua del
tramo es el río y su superficie no cambia con el nivel; cuando llega, se ensancha de golpe."""
import numpy as np
from scipy import ndimage as nd
from fondosat import isotonica


def tramos(pot, presa_yx, cell, largo=400.0):
    """Parte el vaso (pot: celdas que pueden mojarse) en tramos de `largo` metros de recorrido desde la presa, por dentro del vaso.
    Devuelve (tramo de cada celda, -1 fuera; padre de cada tramo, el que tiene aguas abajo, -1 el de la presa; km de cada tramo a la presa)."""
    from skimage.graph import MCP_Geometric
    from skimage.measure import label
    d, _ = MCP_Geometric(np.where(pot, 1.0, np.inf), fully_connected=True).find_costs([tuple(presa_yx)])
    ok = pot & np.isfinite(d)
    b = np.where(ok, np.floor(d * cell / largo), -1).astype(np.int32)
    tr = label(b, connectivity=2, background=-1).astype(np.int32) - 1          # trozos unidos con la misma distancia
    nt = int(tr.max()) + 1
    bt = np.zeros(nt, np.int32); bt[tr[ok]] = b[ok]
    # padre: el tramo de la franja anterior con el que más linda
    par = []
    H, W = pot.shape
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dy or dx:
                a = tr[max(dy, 0):H + min(dy, 0), max(dx, 0):W + min(dx, 0)]; c = tr[max(-dy, 0):H + min(-dy, 0), max(-dx, 0):W + min(-dx, 0)]
                m = (a >= 0) & (c >= 0); m[m] = bt[c[m]] == bt[a[m]] - 1
                par.append(np.column_stack([a[m], c[m]]))
    par = np.vstack(par); padre = -np.ones(nt, np.int32)
    if len(par):
        u, cnt = np.unique(par[:, 0].astype(np.int64) * nt + par[:, 1], return_counts=True)
        o = np.lexsort((cnt, u // nt))                                         # por hijo, y dentro, por contacto
        hijo = (u // nt)[o]; ult = np.r_[hijo[1:] != hijo[:-1], True]
        padre[hijo[ult]] = (u % nt)[o][ult]
    return tr, padre, (bt + 0.5) * largo / 1000.0


def _mide(trv, nt, A, V, vs, ze, cell=None, largo=400.0, ancho_rio=300.0):
    """Lo que dicen las imágenes de UN satélite de cada tramo: (tipo: 0 no se sabe, 1 río con llegada medida, 2 embalse desde el nivel más
    bajo; cota de llegada; celdas de agua con el embalse bajo; si el agua es demasiado ancha para ser un río)."""
    ok = trv >= 0; idx = trv[ok]; tam = np.bincount(idx, minlength=nt).astype(float)
    N = np.zeros((len(vs), nt), np.float32); C = np.zeros((len(vs), nt), np.float32)
    for i in range(len(vs)):
        N[i] = np.bincount(idx, weights=(A[i] & V[i])[ok], minlength=nt); C[i] = np.bincount(idx, weights=V[i][ok], minlength=nt)
    C /= np.maximum(tam, 1)
    o = np.argsort(ze, kind="stable"); tipo = np.zeros(nt, np.int8); a = np.full(nt, np.nan); base = np.zeros(nt)
    ancho = np.zeros(nt, bool)                                                 # tramos con el embalse seguro desde el nivel más bajo
    for r in range(nt):
        if tam[r] < 20:
            continue
        b = C[o, r] >= 0.9
        if b.sum() < 25:
            continue
        z = ze[o][b]; n = N[o, r][b] / C[o, r][b]
        bj = z <= z[0] + 3.0
        if bj.sum() < 5:
            bj = np.arange(len(z)) < 5
        B = float(np.median(n[bj])); base[r] = B
        if B < 6:                                                              # sin agua con el embalse bajo: ni río ni embalse
            continue
        if cell and B * cell * cell / largo > ancho_rio:                       # demasiado ancha para ser un río: es el embalse
            tipo[r] = 2; ancho[r] = True; continue
        th = 1.25 * B + 3
        # Corte que mejor separa las imágenes «con la anchura del río» (por debajo) de las «más anchas» (por encima). Antes era «desde
        # la última vez que vuelve a la anchura del río», y bastaban tres imágenes malas seguidas con el embalse alto (nubes o niebla sin
        # marcar, verdín o plantas flotantes que tapan el agua: brazo del Alagón, en Alcántara) para dar la llegada a 215,7 m en un
        # brazo que tiene embalse desde el nivel más bajo. Una imagen mala quita agua, no la pone: el corte aguanta las que sean.
        w = n > th; ac = np.concatenate([[0], np.cumsum(w)])
        pts = (np.arange(len(n) + 1) - ac) + (ac[-1] - ac)                     # estrechas por debajo del corte + anchas por encima
        k0 = int(np.argmax(pts))
        if k0 == 0:                                                            # más ancha que con el embalse bajo desde la primera
            tipo[r] = 2; continue
        if k0 >= len(n) - 4:                                                   # no llega a ensancharse de forma sostenida: no se sabe
            continue
        a0 = float(z[k0])
        if a0 - z[0] < 3.0:                                                    # se ensancha desde el nivel más bajo: ahí ya está el embalse
            tipo[r] = 2; continue
        # con el río, al llegar el embalse la superficie salta (se inunda la vega); un embalse hondo entre laderas crece poco a poco y no
        # pasa de aquí: con laderas en V, crecer un 40 % en 5 m es tener menos de 8 m de agua, y entonces habría crecido desde el principio
        post = (z > a0 + 1.0) & (z <= a0 + 6.0)
        if post.sum() >= 3 and np.median(n[post]) >= 1.75 * B:
            tipo[r] = 1; a[r] = a0
    return tipo, a, base, ancho, tam


def llegada(trv, nt, padre, km, A, V, vs, ze, zfull, log=print, cell=None, largo=400.0, ancho_rio=300.0, otros=()):
    """Cota del embalse con la que el embalse llega a cada tramo (nan donde está desde el nivel más bajo visto o no hay río).
    trv: tramo de cada celda (vector del recorte, -1 fuera); A, V: agua y celdas vistas de cada imagen (sin quitar el agua suelta);
    vs, ze: volumen y cota del embalse en cada imagen. Devuelve (cota de llegada de cada tramo; tipo: 0 no se sabe, 1 río con llegada
    medida, 2 embalse desde el nivel más bajo; filas [llegada medida, celdas de agua con el embalse bajo, celdas del tramo]).
    cell, largo: lado de la celda y largo de los tramos, para saber la anchura del agua; un agua más ancha que `ancho_rio` metros no es
    un río: es el embalse, aunque no crezca al subir (cañón de paredes rectas).
    otros: las imágenes de los demás satélites, como tuplas (A, V, vs, ze). Entre satélites manda el que ve el embalse antes: si uno ve
    el tramo con embalse desde el nivel más bajo, lo está; si los dos miden una llegada, vale la más baja. Lo que falla en una imagen
    (nubes, niebla, verdín) esconde agua que hay; no inventa agua donde no la hay."""
    tipo, a, base, ancho, tam = _mide(trv, nt, A, V, vs, ze, cell, largo, ancho_rio)
    for A2, V2, vs2, ze2 in otros:
        t2, a2, b2, an2, _ = _mide(trv, nt, A2, V2, vs2, ze2, cell, largo, ancho_rio)
        cambia = int(((tipo == 1) & (t2 == 2)).sum()); baja = int(((tipo == 1) & (t2 == 1) & (a2 < a - 1.0)).sum())
        a = np.where((tipo == 1) & (t2 == 1), np.fmin(a, a2), np.where(t2 == 1, a2, a))
        tipo = np.where((tipo == 2) | (t2 == 2), 2, np.maximum(tipo, t2)).astype(np.int8); a[tipo != 1] = np.nan
        ancho |= an2; base = np.maximum(base, b2)
        log(f"   otro satélite: {cambia} tramos que parecían río tienen embalse desde el nivel más bajo y en {baja} la llegada es más baja")
    # un tramo de río tiene río aguas arriba, y el embalse le llega antes que a los de más arriba: si aguas arriba hay embalse desde
    # el nivel más bajo, o llegadas bastante más bajas, la «llegada» era otra cosa y no se cuenta
    fr = _franja(padre); orden = np.argsort(-fr, kind="stable"); hijos = [[] for _ in range(nt)]
    for r in range(nt):
        if padre[r] >= 0:
            hijos[padre[r]].append(r)
    vale = tipo == 1; CERCA = 10
    for r in np.nonzero(tipo == 1)[0]:
        pila = [(q, 1) for q in hijos[r]]; dec = contra = fuerte = cerca = 0
        while pila:
            q, niv = pila.pop(); pila += [(h, niv + 1) for h in hijos[q]]
            if tipo[q]:
                c_ = (tipo[q] == 2) or (a[q] < a[r] - 3.0)
                dec += 1; contra += c_; fuerte += bool(ancho[q]); cerca += bool(tipo[q] == 2 and niv <= CERCA)
        # con el embalse seguro aguas arriba, o con embalse justo encima (a menos de CERCA tramos), esto no era el río: era el final del embalse
        vale[r] = (contra <= 0.3 * dec) and fuerte < 4 and cerca == 0
    def sube(g):
        arriba = vale.astype(int)                                              # tramos medidos de cada uno hacia arriba, él incluido
        for r in orden:
            if padre[r] >= 0:
                arriba[padre[r]] += arriba[r]
        af = np.where(vale, a, np.nan)
        for r in orden[::-1]:                                                  # de la presa hacia las colas: aguas arriba no llega antes
            p = padre[r]
            if p < 0 or not np.isfinite(af[p]):
                continue
            mas = g * max(km[r] - km[p], 0.0) if arriba[r] == 0 else 0.0       # más arriba del último medido: con la pendiente del río
            af[r] = min(np.nanmax([af[r], af[p] + mas]), zfull)
        return af
    def pend():
        """Pendiente del río: cota de llegada frente a distancia a la presa, entre tramos medidos."""
        q = np.nonzero(vale)[0]
        if len(q) < 6:
            return 0.0
        dk = km[q][:, None] - km[q][None, :]; da = a[q][:, None] - a[q][None, :]; m = dk >= 2.0
        return float(np.clip(np.median(da[m] / dk[m]), 0.0, 5.0)) if m.sum() >= 10 else 0.0
    g = pend()
    # cada llegada, frente a la medida más cercana aguas abajo: no puede quedar claramente por debajo de lo que sube el río hasta allí
    ra = np.full(nt, np.nan); rk = np.zeros(nt)
    for r in orden[::-1]:
        p = padre[r]
        if p >= 0:
            ra[r], rk[r] = ra[p], rk[p]
        if vale[r]:
            if np.isfinite(ra[r]) and a[r] < ra[r] + 0.5 * g * (km[r] - rk[r]) - 3.0:
                vale[r] = False
            else:
                ra[r], rk[r] = (max(a[r], ra[r]) if np.isfinite(ra[r]) else a[r]), km[r]
    quita = int(((tipo == 1) & ~vale).sum())
    g = pend(); af = sube(g)
    log(f"   tramos del vaso: {nt}; con río y llegada del embalse medida {int(vale.sum())}" + (f" (otros {quita} descartados: no casan con los de alrededor)" if quita else "")
        + f"; con embalse desde el nivel más bajo {int((tipo == 2).sum())}; pendiente del río {g:.2f} m/km; tramos de cola con cota de llegada {int(np.isfinite(af).sum())}")
    return af, np.where(vale, 1, np.where(tipo == 1, 3, tipo)).astype(np.int8), np.column_stack([a, base, tam])


def _franja(padre):
    """Profundidad de cada tramo en el árbol (la presa, 0)."""
    f = -np.ones(len(padre), np.int32)
    for r in range(len(padre)):
        cam = []; q = r
        while q >= 0 and f[q] < 0:
            cam.append(q); q = int(padre[q])
        b = f[q] if q >= 0 else -1
        for c in reversed(cam):
            b += 1; f[c] = b
    return f
