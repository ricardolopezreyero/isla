# RLR · Isla La Encantada — Ricardo López Reyero
# PRENDAS: cortar y sumar ropa y piel a una persona armada con piezas (lo usa gente.py; aquí no se abre ni se guarda nada).
#   corta        corta una prenda a una altura (top, short) con su dobladillo doblado hacia adentro
#   forro        le pone interior a una prenda abierta, para que por la solapa no se vea a través
#   piel_bajo    el torso de piel del cuerpo base que asoma bajo un top corto o una camisa abierta
#   acomoda      le busca lugar libre en el atlas de texturas a una pieza ajena · pinta: la copia ahí
#   acompana     la pretina se mueve con el abdomen (al sentarse no se abre)
#   tapa_hoyos   cierra los hoyos chicos que traiga una prenda
#   solapa       ceja de piel bajo la pieza vecina cuando las orillas no casan
#   forro_dentro el forro del dobladillo no se asoma por fuera
#   muslo_dentro la pierna sigue por dentro del short hasta la cadera
#   despeja      empuja una prenda hacia afuera hasta librar el cuerpo que tapa
import math

import numpy as np

import escultura

_RLR = "Ricardo López Reyero"
CAMPOS = ("tuv", "cn", "mat", "clase", "piel")


def corta(M, sel, z0, arriba=True, doblez=0.012, grueso=0.0035):
    """Se queda con lo que está arriba (o abajo) de z0 en las caras `sel`; lo demás de M no se toca. Devuelve M nuevo, con dobladillo."""
    co, W, tv = M["co"], M["W"], M["tv"]
    d = (co[:, 2] - z0) * (1 if arriba else -1)
    d = np.where(np.abs(d) < 1e-5, 1e-5, d)
    en = d[tv] > 0
    n = en.sum(1)
    igual = ~sel | (n == 3)
    nco, nW = [co], [W]
    base, hechos = len(co), {}
    sal = {k: [M[k][igual]] for k in CAMPOS}
    T = [tv[igual]]
    borde = []

    def medio(a, b):
        nonlocal base
        k = (min(a, b), max(a, b))
        if k not in hechos:
            t = d[k[0]] / (d[k[0]] - d[k[1]])
            nco.append((co[k[0]] + (co[k[1]] - co[k[0]]) * t)[None])
            nW.append((W[k[0]] + (W[k[1]] - W[k[0]]) * t)[None])
            hechos[k] = base
            base += 1
        return hechos[k]
    for f in np.nonzero(sel & (n > 0) & (n < 3))[0]:
        solo = 1 if n[f] == 1 else 0
        k = int(np.nonzero(en[f] == solo)[0][0])
        i, j, q = (k + s for s in range(3))
        i, j, q = i % 3, j % 3, q % 3
        a, b, c = tv[f, i], tv[f, j], tv[f, q]
        ta, tb = d[a] / (d[a] - d[b]), d[a] / (d[a] - d[c])
        x, y = medio(a, b), medio(a, c)
        U, C = M["tuv"][f], M["cn"][f]
        ux, uy = U[i] + (U[j] - U[i]) * ta, U[i] + (U[q] - U[i]) * tb
        cx, cy = C[i] + (C[j] - C[i]) * ta, C[i] + (C[q] - C[i]) * tb
        tris = [((a, x, y), (U[i], ux, uy), (C[i], cx, cy))] if solo else [((x, b, c), (ux, U[j], U[q]), (cx, C[j], C[q])), ((x, c, y), (ux, U[q], uy), (cx, C[q], cy))]
        for t, u, c_ in tris:
            T.append(np.array([t])), sal["tuv"].append(np.array([u])), sal["cn"].append(np.array([c_]))
            for m in ("mat", "clase", "piel"):
                sal[m].append(M[m][f:f + 1])
        borde.append(((y, x) if solo else (x, y), (uy, ux) if solo else (ux, uy), (cy, cx) if solo else (cx, cy), f))
    co2, W2 = np.concatenate(nco), np.concatenate(nW)
    # dobladillo: la orilla da la vuelta hacia adentro
    if borde and doblez:
        s = 1 if arriba else -1
        N = {}
        for (a, b), _, (ca, cb), _ in borde:
            for v, c_ in ((a, ca), (b, cb)):
                N[v] = N.get(v, 0) + c_ * [1, 1, 0]
        dentro, m = {}, len(co2)
        ex, ew = [], []
        for v, q in N.items():
            q = q / max(np.linalg.norm(q), 1e-9)
            ex += [co2[v] - q * grueso * 0.5 - [0, 0, 0.0012 * s], co2[v] - q * grueso + [0, 0, doblez * s]]
            ew += [W2[v], W2[v]]
            dentro[v] = (m, m + 1, q)
            m += 2
        co2, W2 = np.concatenate([co2, ex]), np.concatenate([W2, ew])
        for (a, b), (ua, ub), _, f in borde:
            (a1, a2, na), (b1, b2, nb) = dentro[a], dentro[b]
            ab = np.array([0, 0, -1.0 * s])
            for q, u, c_ in (((b, a, a1), (ub, ua, ua), (nb, na, ab)), ((b, a1, b1), (ub, ua, ub), (nb, ab, ab)),
                             ((b1, a1, a2), (ub, ua, ua), (ab, ab, -na)), ((b1, a2, b2), (ub, ua, ub), (ab, -na, -nb))):
                T.append(np.array([q])), sal["tuv"].append(np.array([u])), sal["cn"].append(np.array([c_], float))
                for k in ("mat", "clase", "piel"):
                    sal[k].append(M[k][f:f + 1])
    R = {k: np.concatenate(v) for k, v in sal.items()}
    R["tv"] = np.concatenate(T)
    R["co"], R["W"], R["nombres"] = co2, W2, M["nombres"]
    return compacta(R)


def compacta(M):
    vs, inv = np.unique(M["tv"], return_inverse=True)
    M["tv"], M["co"], M["W"] = inv.reshape(-1, 3), M["co"][vs], M["W"][vs]
    return M


def sub(M, sel):
    R = {k: M[k][sel].copy() for k in CAMPOS}
    R.update(tv=M["tv"][sel].copy(), co=M["co"].copy(), W=M["W"].copy(), nombres=M["nombres"])
    return compacta(R)


def empareja_ruedo(M, sel, detras=-0.005, alto=0.15):
    """El ruedo de la camisa por la espalda queda parejo: los picos que deja quitar la playera de adentro bajan a la altura de los demás.
    detras: desde qué profundidad es espalda · alto: hasta cuánto arriba de la punta más baja se considera ruedo. Devuelve cuántos puntos bajó."""
    co, tv = M["co"], M["tv"]
    k = np.unique(np.round(co, 4), axis=0, return_inverse=True)[1].ravel()          # los puntos repetidos por la costura cuentan como uno
    T, veces = k[tv[sel]], {}
    for a, b in ((0, 1), (1, 2), (2, 0)):
        for e in map(tuple, np.sort(T[:, [a, b]], axis=1)):
            veces[e] = veces.get(e, 0) + 1
    orilla = np.unique([v for e, n in veces.items() if n == 1 for v in e])
    P = np.zeros((k.max() + 1, 3))
    P[k] = co
    r = orilla[P[orilla, 1] > detras]
    r = r[P[r, 2] < P[r, 2].min() + alto]
    z = np.median(P[r, 2][P[r, 2] < P[r, 2].min() + 0.02])
    puntas, picos = r[P[r, 2] < z + 0.02], r[P[r, 2] >= z + 0.02]
    for v in picos:
        q = puntas[np.argmin(np.linalg.norm(P[puntas, :2] - P[v, :2], axis=1))]
        en = k == v
        co[en, 2] = z
        co[en, 1] += 0.012 * max(0.0, P[v, 1]) / 0.1                                 # y un poco hacia afuera, que ahí la cadera es más ancha
        M["W"][en] = M["W"][np.nonzero(k == q)[0][0]]
    return len(picos)


def forro(M, sel, grueso=0.003):
    """Copia volteada de las caras `sel`, metida `grueso` hacia adentro."""
    R = sub(M, sel)
    N = np.zeros_like(R["co"])
    np.add.at(N, R["tv"].ravel(), R["cn"].reshape(-1, 3))
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    R["co"] -= N * grueso
    R["tv"], R["tuv"], R["cn"] = R["tv"][:, ::-1], R["tuv"][:, ::-1], -R["cn"][:, ::-1]
    return R


def piel_bajo(base, brazos, cuello, z0, z1, mete0=0.0, mete1=0.0, frente=None):
    """Piel del torso del cuerpo base entre z0 y z1. mete0/mete1: cuánto se mete hacia adentro en la orilla de abajo y de arriba
    (queda debajo del pantalón y del top). frente: medio ancho si sólo asoma el pecho (camisa abierta)."""
    c = base["co"][base["tv"]]
    b = base["W"][:, brazos].sum(1)[base["tv"]].mean(1)
    sel = (base["mat"] == "body") & (b < 0.5) & (c[:, :, 2].max(1) > z0) & (c[:, :, 2].min(1) < z1)
    if frente:
        sel &= (np.abs(c[:, :, 0]).min(1) < frente) & (c[:, :, 1].mean(1) < 0.03)
    R = sub(base, sel)
    R["clase"][:], R["piel"][:] = "cuerpo", True
    N = np.zeros_like(R["co"])
    np.add.at(N, R["tv"].ravel(), R["cn"].reshape(-1, 3))
    s = escultura._solda(R["co"])
    S = np.zeros((s.max() + 1, 3))
    np.add.at(S, s, N)
    N = S[s] / np.maximum(np.linalg.norm(S[s], axis=1, keepdims=True), 1e-9)
    z = R["co"][:, 2]
    R["co"] -= N * (mete0 * (1 - escultura._sube(z0, z0 + 0.03, z)) + mete1 * escultura._sube(z1 - 0.045, z1 - 0.01, z))[:, None]
    return R


def _islas(tuv):
    _, v = np.unique(np.round(tuv.reshape(-1, 2) * 8192).astype(np.int64), axis=0, return_inverse=True)
    v = v.reshape(-1, 3)
    p = np.arange(v.max() + 1)

    def r(x):
        while p[x] != x:
            p[x] = p[p[x]]
            x = p[x]
        return x
    for a, b, c in v:
        a = r(a)
        p[r(b)] = a
        p[r(c)] = a
    return np.unique([r(x) for x in v[:, 0]], return_inverse=True)[1]


def acomoda(tuv, ocup, grupos=None, n=256, una=False):
    """Mueve (y si hace falta achica) cada isla de `tuv` a un hueco libre de `ocup` (bool n0×n0). Devuelve (tuv nuevo, ocup nuevo, notas)."""
    m = ocup.shape[0] // n
    O = ocup[:n * m, :n * m].reshape(n, m, n, m).max((1, 3)).astype(np.float32)
    sal, isla, notas = tuv.copy(), np.zeros(len(tuv), int) if una else _islas(tuv), []
    if grupos is not None:                                   # partida en bandas: cada una cabe más grande
        isla = np.unique(isla * 8 + grupos, return_inverse=True)[1]
    for k in sorted(range(isla.max() + 1), key=lambda q: -(isla == q).sum()):
        f = np.nonzero(isla == k)[0]
        for esc in (1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.42, 0.35, 0.28, 0.2):
            c = tuv[f].reshape(-1, 2).mean(0)
            t = (tuv[f] - c) * esc + c
            F, _ = escultura.rasteriza(t, np.arange(len(t)), n)
            P = F >= 0
            P = P | np.roll(P, 1, 0) | np.roll(P, -1, 0) | np.roll(P, 1, 1) | np.roll(P, -1, 1)
            ys, xs = np.nonzero(P)
            if not len(ys):
                break
            choca = np.fft.irfft2(np.fft.rfft2(O, (2 * n, 2 * n)) * np.conj(np.fft.rfft2(P.astype(np.float32), (2 * n, 2 * n))), (2 * n, 2 * n))
            dy, dx = np.mgrid[-ys.min():n - ys.max(), -xs.min():n - xs.max()]
            v = choca[dy % (2 * n), dx % (2 * n)]
            bien = v < 0.5
            if bien.any():
                j = np.argmin(np.where(bien, np.hypot(dy, dx), 1e9))
                a, b = int(dy.ravel()[j]), int(dx.ravel()[j])
                sal[f] = t + [b / n, -a / n]
                O = np.maximum(O, np.roll(P, (a, b), (0, 1)).astype(np.float32))
                notas.append("%d caras ×%.2f" % (len(f), esc))
                break
        else:
            notas.append("¡%d caras sin lugar!" % len(f))
    return sal, notas


def extiende(destino, en, margen, libre=None):
    """La orilla de lo pintado (`en`) se extiende `margen` téxeles, para que el filtrado de la textura no traiga otro color."""
    hay = en.copy()
    n = hay.shape[0]
    for _ in range(margen):
        cerca = np.zeros_like(hay)
        cerca[1:] |= hay[:-1]
        cerca[:-1] |= hay[1:]
        cerca[:, 1:] |= hay[:, :-1]
        cerca[:, :-1] |= hay[:, 1:]
        cerca &= ~hay
        if libre is not None:
            cerca &= libre
        y, x = np.nonzero(cerca)
        if not len(y):
            break
        S, K = np.zeros((len(y), destino.shape[2]), np.float32), np.zeros(len(y), np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            a, b = np.clip(y + dy, 0, n - 1), np.clip(x + dx, 0, n - 1)
            h = hay[a, b]
            K += h
            S += destino[a, b] * h[:, None]
        q = K > 0
        destino[y[q], x[q]] = S[q] / K[q][:, None]
        hay[y[q], x[q]] = True


def pinta(destino, fuente, viejo, nuevo, ocup=None, margen=8):
    """Copia en `destino` (n×n×3) los téxeles de `fuente` que iban en el desplegado `viejo`, ahora en `nuevo`. Devuelve lo pintado (bool)."""
    n, m = destino.shape[0], fuente.shape[0]
    F, B = escultura.rasteriza(nuevo, np.arange(len(nuevo)), n)
    en = F >= 0
    q = (viejo[F[en]] * B[en][:, :, None]).sum(1)
    x, y = np.clip(q[:, 0] * m - 0.5, 0, m - 1.001), np.clip((1 - q[:, 1]) * m - 0.5, 0, m - 1.001)
    i, j = y.astype(int), x.astype(int)
    a, b = (y - i)[:, None], (x - j)[:, None]
    destino[en] = (fuente[i, j] * (1 - b) + fuente[i, j + 1] * b) * (1 - a) + (fuente[i + 1, j] * (1 - b) + fuente[i + 1, j + 1] * b) * a
    extiende(destino, en, margen, None if ocup is None else ~ocup)
    return en


def despeja(M, contorno, zs, cy, holgura=0.004, arriba=0.05):
    """Empuja hacia afuera los puntos de M que quedan dentro del cuerpo. contorno(z) → radios por ángulo; zs: alturas a revisar."""
    R = [(z, contorno(z)) for z in zs]
    R = [(z, r) for z, r in R if r is not None]
    if not R:
        return
    za, Q = np.array([z for z, _ in R]), np.array([r for _, r in R])
    n, co = Q.shape[1], M["co"]
    th = np.arctan2(co[:, 1] - cy, co[:, 0]) % (2 * math.pi) / (2 * math.pi) * n
    j = np.floor(th).astype(int)
    f = th - j
    i = np.clip(np.searchsorted(za, co[:, 2]) - 1, 0, len(za) - 2)
    g = np.clip((co[:, 2] - za[i]) / (za[i + 1] - za[i]), 0, 1)
    en = lambda a: Q[a, j % n] * (1 - f) + Q[a, (j + 1) % n] * f
    lim = en(i) * (1 - g) + en(i + 1) * g + holgura
    sube = 1 - escultura._sube(za[-1], za[-1] + arriba, co[:, 2])          # por encima de lo revisado se desvanece
    r = np.hypot(co[:, 0], co[:, 1] - cy)
    k = np.where((co[:, 2] > za[0]) & (r < lim) & (r > 0.45 * lim), 1 + (lim / np.maximum(r, 1e-4) - 1) * sube, 1)
    co[:, 0] *= k
    co[:, 1] = cy + (co[:, 1] - cy) * k


def bajo_tela(pieles, tela, sel=None, holgura=0.004, lejos=0.035, tope=0.024, orilla=0.012):
    """Mete la piel de `pieles` (lista de piezas) lo justo para que nunca atraviese la prenda `tela` (caras `sel`).
    Las piezas se tratan como una sola superficie: donde se tocan se mueven igual y no se abre ninguna rendija."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    f = np.nonzero(np.ones(len(tela["tv"]), bool) if sel is None else sel)[0]
    P, T = tela["co"], tela["tv"][f]
    arbol = BVHTree.FromPolygons([Vector(v) for v in P.tolist()], T.tolist())
    nt = tela["cn"][f].mean(1)
    nt /= np.maximum(np.linalg.norm(nt, axis=1, keepdims=True), 1e-9)
    co = np.concatenate([q["co"] for q in pieles])
    n0 = np.cumsum([0] + [len(q["co"]) for q in pieles])
    tv = np.concatenate([q["tv"] + a for q, a in zip(pieles, n0)])
    s = escultura._solda(co)
    m = s.max() + 1
    N = np.zeros((m, 3))
    np.add.at(N, s[tv].ravel(), np.concatenate([q["cn"] for q in pieles]).reshape(-1, 3))
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    X = np.zeros((m, 3))
    X[s] = co
    d = np.zeros(m)
    for i in range(m):
        loc, _, k, dist = arbol.find_nearest(Vector(X[i]), lejos)
        if loc is None or nt[k] @ N[i] < 0.2:
            continue
        v = X[i] - np.array(loc)
        alto = v @ nt[k]
        lado = np.linalg.norm(v - alto * nt[k])              # fuera de la orilla de la prenda: se desvanece
        d[i] = np.clip(alto + holgura, 0, tope) * (1 - escultura._sube(orilla * 0.3, orilla, lado))
    ar = np.concatenate([s[tv][:, [0, 1]], s[tv][:, [1, 2]], s[tv][:, [2, 0]]])
    for _ in range(2):                                       # los vecinos acompañan: sin escalones
        a, c = np.zeros(m), np.zeros(m)
        np.add.at(a, ar[:, 0], d[ar[:, 1]]), np.add.at(a, ar[:, 1], d[ar[:, 0]])
        np.add.at(c, ar[:, 0], 1), np.add.at(c, ar[:, 1], 1)
        d = np.maximum(d, 0.75 * a / np.maximum(c, 1))
    for q, a, b in zip(pieles, n0, n0[1:]):
        q["co"] -= (N * d[:, None])[s[a:b]]
    return int((d > 1e-4).sum())


def acompana(tela, piel, z0, z1):
    """La pretina se mueve con el cuerpo que ciñe: de z0 a z1 los pesos de la prenda pasan a ser los de la piel más cercana.
    Sin esto, al sentarse el pantalón sigue al muslo, el abdomen a la espalda, y la piel se asoma por la cintura."""
    z = tela["co"][:, 2]
    v = np.nonzero(z > z0)[0]
    q = np.unique(piel["tv"])
    P = piel["co"][q]
    q, P = q[P[:, 2] > z0 - 0.05], P[P[:, 2] > z0 - 0.05]
    for t in np.array_split(v, max(1, len(v) // 400)):
        d = ((tela["co"][t][:, None] - P[None]) ** 2).sum(-1)
        k = np.argsort(d, 1)[:, :4]
        w = 1 / (np.take_along_axis(d, k, 1) + 1e-6)
        W = (piel["W"][q[k]] * (w / w.sum(1, keepdims=True))[..., None]).sum(1)
        a = escultura._sube(z0, z1, z[t])[:, None]
        tela["W"][t] = tela["W"][t] * (1 - a) + W * a
    # y al revés: la piel que queda debajo toma los de la prenda, así las dos capas se doblan igual
    z = piel["co"][:, 2]
    brazo = piel["W"][:, [i for i, n in enumerate(piel["nombres"]) if any(k in n for k in ("Arm", "arm", "Hand", "Finger", "Clavicle"))]].sum(1)
    v = np.nonzero((z < z1 + 0.05) & (z > z0 - 0.25) & (brazo < 0.05))[0]
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    arbol = BVHTree.FromPolygons([Vector(c) for c in tela["co"].tolist()], tela["tv"].tolist())
    for i in v:                                              # en el punto exacto de la tela (tiene pocos vértices: el más cercano no basta)
        loc, _, k, dist = arbol.find_nearest(Vector(piel["co"][i]), 0.045)
        if loc is None:
            continue
        T = tela["tv"][k]
        A, B, C = tela["co"][T]
        b, *_ = np.linalg.lstsq(np.array([A, B, C]).T.tolist() + [[1.0, 1.0, 1.0]], np.append(np.array(loc), 1.0), rcond=None)
        b = np.clip(b, 0, 1)
        a = 1 - escultura._sube(z1 + 0.030, z1 + 0.050, z[i])
        piel["W"][i] = piel["W"][i] * (1 - a) + (b / b.sum()) @ tela["W"][T] * a


def tapa_hoyos(M, sel, lados=16, largo=0.45):
    """Cierra los hoyos chicos de una prenda (los de cuello, mangas, cintura y ruedo son más largos). Devuelve cuántos."""
    s = np.asarray(escultura._solda(M["co"])).astype(int)
    pi, pd = [M["W"][:, [k for k, n in enumerate(M["nombres"]) if (" %s " % l) in n and any(q in n for q in ("Thigh", "Calf"))]].sum(1) for l in "LR"]
    s = s * 3 + np.where(np.abs(pi - pd) < 0.02, 0, np.where(pi > pd, 1, 2))          # las dos piernas se tocan en la entrepierna: no son la misma orilla
    f = np.nonzero(sel)[0]
    cuenta, sig = {}, {}
    for i in f:
        t = M["tv"][i]
        for a in range(3):
            e = (s[t[a]], s[t[(a + 1) % 3]])
            cuenta[tuple(sorted(e))] = cuenta.get(tuple(sorted(e)), 0) + 1
            sig.setdefault(e, (i, a))
    libre = {e[1]: (e[0], *ia) for e, ia in sig.items() if cuenta[tuple(sorted(e))] == 1}       # se recorre al revés que la cara vecina
    nuevas, hechos = [], 0
    while libre:
        ini = p = next(iter(libre))
        lazo = []
        while p in libre:
            q, i, a = libre.pop(p)
            lazo.append((i, (a + 1) % 3))
            p = q
            if p == ini:
                break
        V = np.array([M["tv"][i][a] for i, a in lazo])
        P = M["co"][V]
        if p != ini or not 3 <= len(lazo) <= lados or np.linalg.norm(P - np.roll(P, -1, 0), axis=1).sum() > largo:
            continue
        hechos += 1
        for k in range(1, len(lazo) - 1):
            nuevas.append((lazo[0], lazo[k], lazo[k + 1]))
    if nuevas:
        g = lambda c_: np.array([[M[c_][i][a] for i, a in t] for t in nuevas], M[c_].dtype)
        base = [t[0][0] for t in nuevas]
        T = np.array([[M["tv"][i][a] for i, a in t] for t in nuevas], M["tv"].dtype)
        uv = g("tuv")
        uv[:] = M["tuv"][base]                                  # la tela es lisa: toma el color de la cara de junto
        cn, ex = g("cn"), {k: M[k][base] for k in ("mat", "clase", "piel")}
        M["tv"], M["tuv"], M["cn"] = np.concatenate([M["tv"], T]), np.concatenate([M["tuv"], uv]), np.concatenate([M["cn"], cn])
        for k, v in ex.items():
            M[k] = np.concatenate([M[k], v])
    return hechos


def forro_dentro(M, alto=0.16, hueco=0.004):
    """El forro del ruedo (la vuelta de la tela hacia adentro) queda siempre por dentro. Devuelve cuántos puntos metió."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    z0, movidos = np.percentile(M["co"][:, 2], 1), 0
    cen = M["co"][M["tv"]].mean(1)
    for lado in (1, -1):
        f = np.nonzero((cen[:, 0] * lado > 0) & (cen[:, 2] < z0 + alto))[0]
        if not len(f):
            continue
        eje = (cen[f, :2].min(0) + cen[f, :2].max(0)) / 2
        hacia = ((cen[f, :2] - eje) * M["cn"][f].mean(1)[:, :2]).sum(1)
        fuera, forro = f[hacia > 0], f[hacia < 0]
        if not len(fuera) or not len(forro):
            continue
        arbol = BVHTree.FromPolygons([Vector(q) for q in M["co"].tolist()], M["tv"][fuera].tolist())
        orilla = set(np.round(M["co"][np.unique(M["tv"][fuera])], 4).tobytes()[i:i + 24] for i in range(0, 24 * len(np.unique(M["tv"][fuera])), 24))
        for v in np.unique(M["tv"][forro]):
            if np.round(M["co"][v], 4).tobytes() in orilla:        # el filo del dobladillo es de las dos: no se mueve
                continue
            loc, _, k, _ = arbol.find_nearest(Vector(M["co"][v]))
            n = M["cn"][fuera[k]].mean(0) * [1, 1, 0]
            n /= max(np.linalg.norm(n), 1e-9)
            d = (M["co"][v] - np.array(loc)) @ n
            if d > -hueco:
                M["co"][v] -= n * (d + hueco)
                movidos += 1
    return movidos


def solapa(M, otra, cerca=0.008, largo=0.008, bajo=0.0012):
    """Donde la orilla de M toca la pieza `otra` sin casar punto a punto, le agrega una ceja de piel que se mete debajo: no queda rendija."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    s = escultura._solda(M["co"])
    ar = {}
    for i, t in enumerate(M["tv"]):
        for a in range(3):
            ar.setdefault(tuple(sorted((s[t[a]], s[t[(a + 1) % 3]]))), []).append((i, a))
    arbol = BVHTree.FromPolygons([Vector(q) for q in otra["co"].tolist()], otra["tv"].tolist())
    orilla = [v[0] for v in ar.values() if len(v) == 1]
    orilla = [(i, a) for i, a in orilla if arbol.find_nearest(Vector(M["co"][M["tv"][i][[a, (a + 1) % 3]]].mean(0)), cerca)[0] is not None]
    if not orilla:
        return 0
    fuera = {}
    for i, a in orilla:                                      # hacia dónde sale la ceja en cada punto: promedio de sus dos lados
        t = M["tv"][i]
        p, q, r = M["co"][t[a]], M["co"][t[(a + 1) % 3]], M["co"][t[(a + 2) % 3]]
        e = (q - p) / max(np.linalg.norm(q - p), 1e-9)
        d = -((r - p) - e * ((r - p) @ e))
        d /= max(np.linalg.norm(d), 1e-9)
        for v, n in ((t[a], M["cn"][i][a]), (t[(a + 1) % 3], M["cn"][i][(a + 1) % 3])):
            x = fuera.setdefault(s[v], [np.zeros(3), np.zeros(3)])
            x[0] += d
            x[1] += n
    co, W, tv, tuv, cn, base = [], [], [], [], [], []
    n0 = len(M["co"])
    for i, a in orilla:
        t = M["tv"][i]
        b = (a + 1) % 3
        for k in (a, b):
            d, n = fuera[s[t[k]]]
            d, n = d / max(np.linalg.norm(d), 1e-9), n / max(np.linalg.norm(n), 1e-9)
            co += [M["co"][t[k]], M["co"][t[k]] + d * largo - n * bajo]
            W += [M["W"][t[k]]] * 2
        o = n0 + len(co) - 4
        tv += [[o + 2, o, o + 1], [o + 2, o + 1, o + 3]]
        U, C = M["tuv"][i], M["cn"][i]
        tuv += [[U[b], U[a], U[a]], [U[b], U[a], U[b]]]
        cn += [[C[b], C[a], C[a]], [C[b], C[a], C[b]]]
        base += [i, i]
    M["co"], M["W"] = np.concatenate([M["co"], co]), np.concatenate([M["W"], np.array(W, M["W"].dtype)])
    for k, x in (("tv", tv), ("tuv", tuv), ("cn", cn)):
        M[k] = np.concatenate([M[k], np.array(x, M[k].dtype)])
    for k in ("mat", "clase", "piel"):
        M[k] = np.concatenate([M[k], M[k][base]])
    return len(tv)


def muslo_dentro(M, caderas, muslos, anillos=4):
    """Prolonga la pierna por dentro del short, desde donde se corta hasta la cadera: al sentarse no se ve hueco por el ruedo.
    caderas: el punto de la articulación de cada lado; muslos: su columna en W. Toma el color de la orilla."""
    s = escultura._solda(M["co"])
    ar = {}
    for i, t in enumerate(M["tv"]):
        for a in range(3):
            ar.setdefault(tuple(sorted((s[t[a]], s[t[(a + 1) % 3]]))), []).append((i, a))
    zs = M["co"][M["tv"]][:, :, 2].max()
    borde = [v[0] for v in ar.values() if len(v) == 1]
    borde = [(i, a) for i, a in borde if M["co"][M["tv"][i]][:, 2].max() > zs - 0.10 and M["co"][M["tv"][i][[a, (a + 1) % 3]], 2].min() > zs - 0.14]
    co, W, tv, tuv, cn = [], [], [], [], []
    n = len(M["co"])
    for cad, hueso in zip(caderas, muslos):
        lado = [(i, a) for i, a in borde if M["co"][M["tv"][i][a], 0] * cad[0] > 0]
        if len(lado) < 6:
            continue
        pts = np.array([M["co"][M["tv"][i][[a, (a + 1) % 3]]] for i, a in lado])
        cen = pts.reshape(-1, 3).mean(0)
        for (i, a), (p0, p1) in zip(lado, pts):
            v = M["tv"][i][[a, (a + 1) % 3]]
            uv = M["tuv"][i][[a, (a + 1) % 3]]
            dentro = (M["tuv"][i][(a + 2) % 3] - uv.mean(0)) * 0.2       # hacia adentro de la piel: con un solo punto de color el relieve sale negro
            rad = np.array([p0 - cen, p1 - cen]) * [1, 1, 0]
            rad /= np.maximum(np.linalg.norm(rad, axis=1, keepdims=True), 1e-9)
            for k in range(anillos + 1):
                t = k / anillos
                for j, q in enumerate((p0, p1)):
                    co.append(q * (1 - t) + (np.asarray(cad) + (q - cen) * [0.8, 0.8, 0.0]) * t)
                    w = np.zeros(M["W"].shape[1])
                    w[hueso] = 1
                    W.append(M["W"][v[j]] * (1 - min(1, 3 * t)) + w * min(1, 3 * t))
            b = n + len(co) - 2 * (anillos + 1)
            for k in range(anillos):
                A0, A1, B0, B1 = b + 2 * k, b + 2 * k + 1, b + 2 * k + 2, b + 2 * k + 3
                tv += [[A1, A0, B0], [A1, B0, B1]]                       # al revés que la cara vecina: misma orientación
                u0, u1 = uv + dentro * k, uv + dentro * (k + 1)
                tuv += [[u0[1], u0[0], u1[0]], [u0[1], u1[0], u1[1]]]
                cn += [[rad[1], rad[0], rad[0]], [rad[1], rad[0], rad[1]]]
    if not tv:
        return 0
    m = len(tv)
    M["co"], M["W"], M["tv"] = np.concatenate([M["co"], co]), np.concatenate([M["W"], np.array(W, M["W"].dtype)]), np.concatenate([M["tv"], np.array(tv, M["tv"].dtype)])
    M["tuv"], M["cn"] = np.concatenate([M["tuv"], np.array(tuv, M["tuv"].dtype)]), np.concatenate([M["cn"], np.array(cn, M["cn"].dtype)])
    M["mat"], M["clase"] = np.concatenate([M["mat"], np.array(["body"] * m, dtype=M["mat"].dtype)]), np.concatenate([M["clase"], np.array(["cuerpo"] * m, dtype=M["clase"].dtype)])
    M["piel"] = np.concatenate([M["piel"], np.ones(m, bool)])
    return m


def cine_manga(tela, peso, base, sel, deja=0.005, afloja=0.35, tope=0.03):
    """Mangas al brazo: la holgura que pasa de `deja` se reduce a su `afloja` parte. peso: cuánto es brazo cada punto (0..1);
    base: cuerpo desnudo (co, tv, cn) y `sel` sus caras de brazo y hombro."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    f = np.nonzero(sel)[0]
    T = base["tv"][f]
    arbol = BVHTree.FromPolygons([Vector(v) for v in base["co"].tolist()], T.tolist())
    nb = base["cn"][f].mean(1)
    nb /= np.maximum(np.linalg.norm(nb, axis=1, keepdims=True), 1e-9)
    co = tela["co"]
    s = escultura._solda(co)
    X, W = np.zeros((s.max() + 1, 3)), np.zeros(s.max() + 1)
    X[s] = co
    np.maximum.at(W, s, peso)
    D = np.zeros_like(X)
    for i in np.nonzero(W > 0.02)[0]:
        loc, _, k, dist = arbol.find_nearest(Vector(X[i]), 0.08)
        if loc is None:
            continue
        alto = (X[i] - np.array(loc)) @ nb[k]
        if alto > deja:
            D[i] = -nb[k] * min((alto - deja) * (1 - afloja), tope) * W[i]
    ar = np.concatenate([s[tela["tv"]][:, [0, 1]], s[tela["tv"]][:, [1, 2]], s[tela["tv"]][:, [2, 0]]])
    c = np.bincount(ar.ravel(), minlength=len(X)).astype(float)
    for _ in range(3):
        a = np.zeros_like(D)
        np.add.at(a, ar[:, 0], D[ar[:, 1]]), np.add.at(a, ar[:, 1], D[ar[:, 0]])
        D = 0.5 * D + 0.5 * a / np.maximum(c, 1)[:, None]
    co += D[s]
    return float(np.linalg.norm(D, axis=1).max() * 1000)


def cose_tono(L, tuv, co, tv, vueltas=160):
    """Iguala el color a los dos lados de cada costura del desplegado (la línea del hombro) y reparte la corrección hacia adentro
    de cada isla, desvaneciéndose. L: Lab n×n×3 (ya con el margen pintado); tuv, co, tv: sólo las caras de esa piel."""
    n = L.shape[0]
    F, _ = escultura.rasteriza(tuv, np.arange(len(tuv)), n // 4)
    en = (F >= 0).astype(np.float32)
    S = L[::4, ::4] * en[..., None]
    for _ in range(3):                                       # promedio de unos 6 téxeles, sin que entre el fondo
        for eje in (0, 1):
            S = (S + np.roll(S, 1, eje) + np.roll(S, -1, eje)) / 3
            en = (en + np.roll(en, 1, eje) + np.roll(en, -1, eje)) / 3
    S /= np.maximum(en, 1e-3)[..., None]
    m = n // 4
    pos = escultura._solda(co)[tv].ravel()
    uv = tuv.reshape(-1, 2)
    _, v = np.unique(np.column_stack([pos, np.round(uv * 4096).astype(np.int64)]), axis=0, return_inverse=True)
    v = v.reshape(-1)
    N = v.max() + 1
    dentro = (uv * 0.85 + np.repeat(tuv.mean(1), 3, 0) * 0.15)
    q = S[np.clip(((1 - dentro[:, 1]) * m).astype(int), 0, m - 1), np.clip((dentro[:, 0] * m).astype(int), 0, m - 1)]
    C, K, P = np.zeros((N, 3)), np.zeros(N), np.zeros(N, np.int64)
    np.add.at(C, v, q), np.add.at(K, v, 1)
    C /= K[:, None]
    P[v] = pos
    M, Q = np.zeros((pos.max() + 1, 3)), np.zeros(pos.max() + 1)
    np.add.at(M, P, C), np.add.at(Q, P, 1)
    fijo = Q[P] > 1
    X = np.where(fijo[:, None], M[P] / np.maximum(Q[P], 1)[:, None] - C, 0)
    X0, t = X.copy(), v.reshape(-1, 3)
    ar = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    ar = np.concatenate([ar, ar[:, ::-1]])
    g = np.maximum(np.bincount(ar[:, 0], minlength=N), 1)[:, None]
    for _ in range(vueltas):
        A = np.stack([np.bincount(ar[:, 0], X[ar[:, 1], k], N) for k in range(3)], 1) / g * 0.96
        X = np.where(fijo[:, None], X0, A)
    F, B = escultura.rasteriza(tuv, np.arange(len(tuv)), n)
    en = F >= 0
    D = np.zeros_like(L)
    D[en] = (X[t[F[en]]] * B[en][:, :, None]).sum(1)
    extiende(D, en, 4)
    print("   costuras de piel: %.1f de diferencia en promedio, emparejadas" % np.linalg.norm(X0[fijo], axis=1).mean() if fijo.any() else "   sin costuras")
    return (L + D).astype(np.float32)
