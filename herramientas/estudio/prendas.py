# RLR · Isla La Encantada — Ricardo López Reyero
# PRENDAS: cortar y sumar ropa y piel a una persona armada con piezas (lo usa gente.py; aquí no se abre ni se guarda nada).
#   corta        corta una prenda a una altura (top, short) con su dobladillo doblado hacia adentro
#   forro        le pone interior a una prenda abierta, para que por la solapa no se vea a través
#   piel_bajo    el torso de piel del cuerpo base que asoma bajo un top corto o una camisa abierta
#   acomoda      le busca lugar libre en el atlas de texturas a una pieza ajena · pinta: la copia ahí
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
