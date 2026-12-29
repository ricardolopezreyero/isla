# RLR · Isla La Encantada — Ricardo López Reyero
# ESCULTURA: el cuerpo y la cara de la gente de la isla. Lo usa gente.py; aquí no se abre ni se guarda nada.
#   afina        parte los triángulos grandes y los abomba según sus normales: adiós cráneos y piernas con esquinas
#   simetriza    empareja izquierda y derecha de la cara por su desplegado (deja un pelín de asimetría: sigue siendo persona)
#   facciones    pómulo, quijada, mentón, ceja, puente de la nariz y labios, según el tipo («ella», «suave», «marcado»)
#   musculo      altura del músculo en cada punto del cuerpo: volumen (mueve la malla) y detalle (va al mapa de relieve)
#   hornea       el detalle de musculo, pasado al mapa de normales del cuerpo, en piel y en tela
# Para cambiar cómo se ve TODA la gente: las tablas CARA y CUERPO. Para una sola persona: tipo=, bella={…}, musculo=1.2, cine=0.5 en gente.py.
import numpy as np

_RLR = "Ricardo López Reyero"

# milímetros, salvo donde se diga. «ella» para todas; ellos se reparten entre «suave» y «marcado»
CARA = {
    "ella":    dict(pomulo=2.0, hueco=1.1, angulo=-0.8, menton=1.2, afila=0.09, ceja=0.0, arco=0.9, puente=1.2, punta=0.6, alas=0.13, labio=1.7, cupido=0.5, ojo=0.075),
    "suave":   dict(pomulo=1.4, hueco=0.4, angulo=0.4, menton=0.8, afila=0.045, ceja=0.5, arco=0.3, puente=1.0, punta=0.2, alas=0.09, labio=1.0, cupido=0.3, ojo=0.045),
    "marcado": dict(pomulo=2.2, hueco=1.9, angulo=3.2, menton=2.6, afila=-0.01, ceja=1.9, arco=-0.3, puente=1.7, punta=0.0, alas=0.06, labio=0.6, cupido=0.3, ojo=0.015),
}
# cuanto músculo por zona (1 = atlético de portada). det: cuadritos y surcos · vol: masa
CUERPO = {
    "ella":    dict(abdomen=0.44, pecho=0.0, espalda=0.45, brazo=0.30, muslo=0.80, pantorrilla=0.85, gluteo=1.0),
    "suave":   dict(abdomen=0.70, pecho=0.70, espalda=0.65, brazo=0.70, muslo=0.85, pantorrilla=0.95, gluteo=0.7),
    "marcado": dict(abdomen=0.98, pecho=1.20, espalda=1.00, brazo=1.25, muslo=1.20, pantorrilla=1.25, gluteo=0.9),
}


def _sube(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _g(d, s):
    return np.exp(-(d / s) ** 2 / 2)


def _solda(co, paso=1e-4):
    _, inv = np.unique(np.round(co / paso).astype(np.int64), axis=0, return_inverse=True)
    return inv.reshape(-1)


# ───────────────────────────────── afinado ─────────────────────────────────

def afina(R, tope, alfa=0.72):
    """Subdivide donde hace falta. `tope` (por cara, en metros): si una arista es más larga, se parte; inf = esa cara no lo pide.
    El punto nuevo se saca de la recta hacia los planos tangentes de sus extremos (teselado de Phong); en los cantos vivos no se mueve."""
    co, tv = R["co"], R["tv"]
    nF = len(tv)
    s = _solda(co)
    ar = np.stack([tv, np.roll(tv, -1, 1)], -1).reshape(-1, 2)                   # aristas: (cara, k) = v[k]→v[k+1]
    sa = s[ar]
    voltea = sa[:, 0] > sa[:, 1]
    llave = np.where(voltea[:, None], sa[:, ::-1], sa)
    _, prim, ie = np.unique(llave, axis=0, return_index=True, return_inverse=True)
    ie = ie.reshape(-1)
    nE = len(prim)
    largo = np.linalg.norm(co[ar[:, 0]] - co[ar[:, 1]], axis=1)
    parte = np.zeros(nE, bool)
    np.logical_or.at(parte, ie, largo > np.repeat(tope, 3))
    # normales de la arista en cada extremo, promediadas entre las caras que la comparten
    cn = R["cn"]
    na, nb = cn.reshape(-1, 3), np.roll(cn, -1, 1).reshape(-1, 3)
    n0, n1 = np.where(voltea[:, None], nb, na), np.where(voltea[:, None], na, nb)
    N0, N1, cu = np.zeros((nE, 3)), np.zeros((nE, 3)), np.zeros(nE)
    np.add.at(N0, ie, n0), np.add.at(N1, ie, n1), np.add.at(cu, ie, 1)
    canto = np.minimum(np.linalg.norm(N0, axis=1), np.linalg.norm(N1, axis=1)) / cu      # 1 = liso; bajo = canto vivo
    N0 /= np.maximum(np.linalg.norm(N0, axis=1, keepdims=True), 1e-9)
    N1 /= np.maximum(np.linalg.norm(N1, axis=1, keepdims=True), 1e-9)
    e = np.where(voltea[prim][:, None], ar[prim][:, ::-1], ar[prim])
    A, B = co[e[:, 0]], co[e[:, 1]]
    m = (A + B) / 2
    f = m - 0.5 * (((m - A) * N0).sum(1)[:, None] * N0 + ((m - B) * N1).sum(1)[:, None] * N1)
    d = (f - m) * (alfa * _sube(0.80, 0.95, canto) * ((N0 * N1).sum(1) > 0.2))[:, None]
    tope_d = 0.16 * np.linalg.norm(A - B, axis=1)
    d *= np.minimum(1, tope_d / np.maximum(np.linalg.norm(d, axis=1), 1e-9))[:, None]
    medio = m + d
    # vértices nuevos: uno por par de vértices reales (las costuras se quedan como estaban)
    par = np.sort(ar, 1)
    usa = parte[ie]
    pu, pi = np.unique(par[usa], axis=0, return_inverse=True)
    pi = pi.reshape(-1)
    nuevo = np.full(len(ar), -1)
    nuevo[usa] = len(co) + pi
    ec = np.zeros(len(pu), int)
    ec[pi] = ie[usa]
    S = dict(R)
    S["co"] = np.concatenate([co, medio[ec]])
    for k in ("W", "G"):
        if k in R:
            S[k] = np.concatenate([R[k], (R[k][pu[:, 0]] + R[k][pu[:, 1]]) / 2])
    # caras por patrón: qué aristas se parten
    nv = nuevo.reshape(-1, 3)
    p = nv >= 0
    n_p = p.sum(1)
    uv, cc = R["tuv"], cn
    muv = (uv + np.roll(uv, -1, 1)) / 2
    mcn = cc + np.roll(cc, -1, 1)
    mcn /= np.maximum(np.linalg.norm(mcn, axis=2, keepdims=True), 1e-9)
    V = np.concatenate([tv, nv], 1)                                               # 0..2 esquinas · 3..5 medios de 01, 12, 20
    U = np.concatenate([uv, muv], 1)
    C = np.concatenate([cc, mcn], 1)
    P6 = np.concatenate([co[tv], S["co"][np.maximum(nv, 0)]], 1)
    sal = []

    def pon(sel, tris):
        for t in tris:
            sal.append((sel, np.tile(t, (len(sel), 1))))
    pon(np.nonzero(n_p == 0)[0], [(0, 1, 2)])
    pon(np.nonzero(n_p == 3)[0], [(0, 3, 5), (3, 1, 4), (5, 4, 2), (3, 4, 5)])
    for k in range(3):
        a, b, c, q = k, (k + 1) % 3, (k + 2) % 3, 3 + k                            # sólo la arista a-b
        pon(np.nonzero((n_p == 1) & p[:, k])[0], [(a, q, c), (q, b, c)])
        x, y = 3 + k, 3 + (k + 1) % 3                                              # aristas a-b y b-c (falta c-a)
        s2 = np.nonzero((n_p == 2) & ~p[:, (k + 2) % 3])[0]
        if len(s2):
            pon(s2, [(x, b, y)])
            d1 = np.linalg.norm(P6[s2, a] - P6[s2, y], axis=1) < np.linalg.norm(P6[s2, x] - P6[s2, c], axis=1)
            pon(s2[d1], [(a, x, y), (a, y, c)])
            pon(s2[~d1], [(a, x, c), (x, y, c)])
    fs = np.concatenate([q[0] for q in sal])
    ks = np.concatenate([q[1] for q in sal])
    o = np.argsort(fs, kind="stable")
    fs, ks = fs[o], ks[o]
    i = fs[:, None]
    S["tv"], S["tuv"], S["cn"] = V[i, ks], U[i, ks], C[i, ks]
    for k in ("mat", "clase", "piel"):
        S[k] = R[k][fs]
    return S


def topes(R, cara=0.011, cuerpo=0.024, ropa=0.026):
    """Qué tan fino va cada pedazo: la cara y el cráneo, lo más; manos, pies, ojos, boca y pelo suelto se quedan igual."""
    nom = R["nombres"]
    tv = R["tv"]
    v = 1 - R["tuv"][:, :, 1].mean(1)
    u = R["tuv"][:, :, 0].mean(1)
    chico = R["W"][:, [i for i, n in enumerate(nom) if any(k in n for k in ("Hand", "Finger", "Foot", "Toe", "Tongue"))]].sum(1)[tv].max(1) > 0.5
    ojo = R["W"][:, [nom.index("Bip01 LEye"), nom.index("Bip01 REye")]].max(1)[tv].max(1) > 0.5
    boca = (v > 0.60) & (u < 0.37)
    t = np.full(len(tv), np.inf)
    head = R["mat"] == "head"
    t[head & ~ojo & ~boca] = cara
    t[head & ~ojo & ~boca & (np.abs(u - 0.5) > 0.17)] = cara * 1.25                # cráneo y nuca
    t[head & ~ojo & ~boca & (v > 0.50)] = 0.026                                    # cuello y escote
    b = R["mat"] == "body"
    t[b] = np.where(np.isin(R["clase"][b], ("sup", "inf")), ropa, cuerpo)
    t[chico] = np.inf
    return t


# ───────────────────────────────── cara ─────────────────────────────────

def simetriza(R, cuanto=0.86):
    """Cada punto de la cara y su gemelo del otro lado (mismo lugar del desplegado, volteado) se acercan a un promedio."""
    from mathutils.kdtree import KDTree
    nom, co = R["nombres"], R["co"]
    head = R["mat"] == "head"
    y = 1 - R["tuv"][:, :, 1]
    cf = np.nonzero(head & (y.max(1) < 0.60))[0]
    vs, prim = np.unique(R["tv"][cf].ravel(), return_index=True)
    uv = R["tuv"][cf].reshape(-1, 2)[prim]
    ojos = [np.nonzero(R["W"][:, nom.index("Bip01 %sEye" % s)] > 0.5)[0] for s in ("L", "R")]
    arb = KDTree(len(vs))
    for i, (a, b) in enumerate(uv):
        arb.insert((a, b, 0), i)
    arb.balance()
    par, dis = np.zeros(len(vs), int), np.zeros(len(vs))
    for i, (a, b) in enumerate(uv):
        _, par[i], dis[i] = arb.find((1 - a, b, 0))
    ok = (dis < 0.006) & (par[par] == np.arange(len(vs)))
    P = co[vs]
    xm = np.median((P[ok, 0] + P[par[ok], 0]) / 2)
    esp = lambda q: np.stack([2 * xm - q[:, 0], q[:, 1], q[:, 2]], 1)
    D = np.zeros_like(P)
    D[ok] = cuanto * 0.5 * (esp(P[par[ok]]) - P[ok])
    grande = np.linalg.norm(D, axis=1) > 0.012                                      # peinados distintos de cada lado: ahí no es cara
    ok &= ~grande & ~grande[par]
    D[~ok] = 0
    # lo demás (pestañas, ojos, boca por dentro, puntos sin gemelo) acompaña a lo que tiene cerca
    arb = KDTree(int(ok.sum()))
    ids = np.nonzero(ok)[0]
    for j, i in enumerate(ids):
        arb.insert(P[i], j)
    arb.balance()
    mov = np.zeros_like(co)
    hecho = np.zeros(len(co), bool)
    mov[vs[ok]], hecho[vs[ok]] = D[ok], True
    zc = P[ok].min(0)[2]
    for i in np.nonzero(~hecho & (co[:, 2] > zc))[0]:
        q = arb.find_n(co[i], 6)
        w = np.array([_g(t[2], 0.007) for t in q])
        if w.sum() > 1e-6:
            mov[i] = (D[ids[[t[1] for t in q]]] * w[:, None]).sum(0) / w.sum() * float(1 - _sube(0.012, 0.035, q[0][2]))
    if len(ojos[0]) and len(ojos[1]):                                               # los globos se mueven enteros
        c = [co[o].mean(0) for o in ojos]
        for o, a, b in ((ojos[0], c[0], c[1]), (ojos[1], c[1], c[0])):
            mov[o] = cuanto * 0.5 * (np.array([2 * xm - b[0], b[1], b[2]]) - a)
    R["co"] = co + mov
    if "G" in R:                                                                    # y los gestos, parejos también (menos la mirada)
        G = R["G"]
        a, b = vs[ok], vs[par[ok]]
        for j in range(min(4, G.shape[1])):
            g = G[a, j].copy()
            G[a, j] = g + cuanto * 0.5 * (G[b, j] * [-1, 1, 1] - g)
    return "%d pares de %d, corrección media %.2f mm" % (ok.sum() // 2, len(vs) // 2, 1000 * np.linalg.norm(D[ok], axis=1).mean())


def facciones(co, w, h, K, xm):
    """Define la cara (co se modifica). w(hueso): pesos · h(hueso): posición · K: fila de CARA (mm) · mira a −Y."""
    mm = 0.001
    ax = np.abs(co[:, 0] - xm)
    sx = np.sign(co[:, 0] - xm)
    cara = np.clip(1 - w("Bip01 LEye") - w("Bip01 REye"), 0, 1)
    ojo, nariz, bl = h("Bip01 LEye"), h("Bip01 MNose"), h("Bip01 MBottomLip")
    pom = h("Bip01 LCheek")
    y, z = co[:, 1], co[:, 2]
    def bola(cx, cy, cz, rx, ry, rz):
        return np.exp(-((ax - cx) / rx) ** 2 / 2 - ((y - cy) / ry) ** 2 / 2 - ((z - cz) / rz) ** 2 / 2) * cara
    cx = abs(pom[0] - xm)
    # pómulo alto hacia afuera, y el hueco debajo: la sombra que da «cara»
    g = bola(cx + 0.012, pom[1] + 0.016, pom[2] + 0.004, 0.014, 0.024, 0.0095)
    dx, dy, dz = sx * K["pomulo"] * 0.8 * g, -K["pomulo"] * 0.6 * g, K["pomulo"] * 0.25 * g
    g = bola(cx + 0.012, pom[1] + 0.022, pom[2] - 0.024, 0.013, 0.022, 0.0115)
    dx -= sx * K["hueco"] * 0.9 * g
    dy += K["hueco"] * 0.35 * g
    # ángulo de la quijada (bajo la oreja) y línea hacia el mentón
    quij = (np.abs(z - (bl[2] + 0.002)) < 0.012) & (cara > 0.9) & (y < ojo[1] + 0.10)
    ancho = np.percentile(ax[quij], 97) if quij.sum() > 8 else 0.062
    g = bola(ancho, ojo[1] + 0.062, bl[2] - 0.006, 0.020, 0.024, 0.015)
    dx += sx * K["angulo"] * g
    dz -= 0.35 * max(K["angulo"], 0) * g
    # mentón: hacia el frente y abajo; en «marcado», cuadrado (dos lóbulos)
    ym = bl[1] + 0.002
    g = bola(0.0, ym, bl[2] - 0.031, 0.017, 0.022, 0.011)
    dy -= K["menton"] * g
    dz -= 0.35 * K["menton"] * g
    if K["angulo"] > 2:
        dx += sx * 1.3 * bola(0.015, ym, bl[2] - 0.031, 0.008, 0.020, 0.010)
    # surco bajo el labio: separa boca y mentón
    dy += 0.35 * K["menton"] * bola(0.0, ym, bl[2] - 0.0155, 0.014, 0.018, 0.0042)
    # ceja: hueso (ellos) y arco (ellas)
    zc = h("Bip01 LInnerEyebrow")[2] if h("Bip01 LInnerEyebrow") is not None else ojo[2] + 0.015
    g = bola(0.028, ojo[1] - 0.022, zc + 0.001, 0.022, 0.022, 0.0062)
    dy -= K["ceja"] * g
    dz -= 0.30 * K["ceja"] * g
    dz += K["arco"] * bola(0.040, ojo[1] - 0.010, zc + 0.001, 0.011, 0.022, 0.0060)
    # cuenca: un poco más honda junto al puente, para que el ojo tenga sombra propia
    dy += 0.45 * (0.6 + 0.4 * K["ceja"]) * bola(0.0165, ojo[1] - 0.018, ojo[2] + 0.006, 0.0050, 0.014, 0.0070)
    # nariz: puente recto y alto, punta respingada, alas angostas
    g = bola(0.0, nariz[1] + 0.020, (nariz[2] + ojo[2]) / 2 + 0.005, 0.0060, 0.030, 0.0130)
    dy -= K["puente"] * g
    g = bola(0.0, nariz[1], nariz[2] + 0.001, 0.0085, 0.016, 0.0065)
    dz += K["punta"] * g
    g = np.exp(-(ax / 0.020) ** 2 / 2 - ((y - nariz[1]) / 0.030) ** 2 / 2 - ((z - nariz[2] + 0.004) / 0.015) ** 2 / 2) * cara
    dx -= (co[:, 0] - xm) * K["alas"] * g / mm
    # labios: más carnosos, arco de cupido y comisura limpia
    lb = np.clip(w("Bip01 MBottomLip") + w("Bip01 LMouthBottom") + w("Bip01 RMouthBottom"), 0, 1)
    lu = np.clip(w("Bip01 MUpperLip") + w("Bip01 LUpperlip") + w("Bip01 RUpperlip"), 0, 1)
    centro = _g(ax, 0.017)
    dy -= (1.05 * lb + 0.80 * lu) * K["labio"] * centro * _g(z - (bl[2] + 0.004), 0.0080)
    dz += 0.55 * lb - 0.35 * lu                                                     # la rendija queda cerrada
    dz += K["cupido"] * bola(0.0052, bl[1], h("Bip01 MUpperLip")[2] + 0.0045, 0.0028, 0.012, 0.0028)
    dy -= 0.5 * K["cupido"] * bola(0.0052, bl[1], h("Bip01 MUpperLip")[2] + 0.0055, 0.0022, 0.012, 0.0060)   # filtrum: dos cordoncitos
    co += np.stack([dx, dy, dz], 1) * mm
    # óvalo: de la mejilla para abajo la cara se afina hacia el mentón
    baja = _sube(pom[2], bl[2], co[:, 2]) if bl[2] > pom[2] else 1 - _sube(bl[2] - 0.006, pom[2], co[:, 2])
    cae = _sube(bl[2] - 0.085, bl[2] - 0.036, co[:, 2])
    lado = 1 - _sube(0.075, 0.115, np.abs(co[:, 0] - xm))
    co[:, 0] = xm + (co[:, 0] - xm) * (1 - K["afila"] * baja * cae * lado * cara)


# ───────────────────────────────── cuerpo ─────────────────────────────────

def _cojin(t, s, n=4.0):
    """Almohadilla: 1 en el centro, cae a 0 en los bordes (|t|, |s| = 1)."""
    return np.clip(1 - np.abs(t) ** n, 0, 1) * np.clip(1 - np.abs(s) ** n, 0, 1)


def musculo(co, partes, H, sexo, K):
    """Altura del músculo (m) en cada punto: (volumen, detalle). partes: (n, 3) pesos de torso, brazo y pierna.
    H: huesos del lado izquierdo (+X). Las medidas del abdomen salen del cuerpo base (ombligo, costillas y pretina)."""
    n = len(co)
    vol, det = np.zeros(n), np.zeros(n)
    x, y, z = co[:, 0], co[:, 1], co[:, 2]
    X = np.abs(x)
    zp = H["pelvis"][2]
    Z = z - zp
    mm = 0.001
    fem = sexo == "f"
    # ── torso ──
    cy = 0.012
    ang = np.arctan2(X, -(y - cy))                                                  # 0 = frente, π = espalda
    fr, es = 1 - _sube(1.25, 1.75, ang), _sube(1.75, 2.2, ang)
    omb, cost = (0.164, 0.300) if fem else (0.203, 0.362)                            # ombligo y punta del esternón sobre la pelvis
    paso = (cost - omb) / 3
    anc = np.interp(Z, [0.0, 0.08, omb, cost], [0.030, 0.050, 0.060, 0.060] if fem else [0.034, 0.056, 0.067, 0.066])
    s_ = np.clip((X - 0.0028) / (anc - 0.0028), 0, 2) * 2 - 1
    cuad = np.zeros(n)
    filas = [(omb + paso * k, omb + paso * (k + 1)) for k in range(3)] + [(0.045 if fem else 0.050, omb)]
    for k, (a, b) in enumerate(filas):
        zz = Z - (0.10 if k < 3 else 0.0) * X                                        # las líneas suben un poco hacia afuera
        t = (zz - (a + b) / 2) / ((b - a) / 2)
        cuad += (1.0 if k < 3 else 0.62) * _cojin(t, np.where(X < 0.0028, -1, s_), 2.6)
    en = _sube(0.03, 0.07, Z) * (1 - _sube(cost, cost + 0.03, Z))
    ab = 3.4 * cuad
    ab -= 1.6 * _g(X - anc - 0.004, 0.0065) * en                                      # orilla del recto
    ab += 1.5 * _g(X - anc - 0.030, 0.016) * _sube(0.09, 0.15, Z) * (1 - _sube(cost - 0.03, cost + 0.02, Z))   # oblicuo
    ab -= 1.1 * _g(X, 0.0032) * _sube(0.05, 0.12, Z) * (1 - _sube(cost + 0.01, cost + 0.05, Z))                # línea alba
    d_v = (X - 0.050) * 0.80 - (Z - 0.010) * 0.60                                     # la «V» de la cadera
    ab -= (1.7 if not fem else 1.0) * _g(d_v + 0.004, 0.0065) * _sube(-0.02, 0.03, Z) * (1 - _sube(0.10, 0.135, Z)) * _sube(0.035, 0.06, X)
    if not fem:                                                                       # serrato: tres dedos en diagonal sobre las costillas
        for k in range(3):
            q = (Z - (0.352 - 0.036 * k)) - 0.55 * (X - 0.118)
            ab += 1.3 * _g(q, 0.0085) * _g(X - 0.122 + 0.004 * k, 0.014)
    det += ab * K["abdomen"] * fr
    vol += 1.2 * K["abdomen"] * _cojin((Z - (omb + cost) / 2) / 0.13, X / 0.075, 2.0) * fr
    if K["pecho"]:
        zb = 0.392 + 2.6 * np.maximum(X - 0.085, 0) ** 1.35 + 0.10 * np.maximum(0.03 - X, 0)                   # borde de abajo
        t = np.clip((Z - zb) / 0.125, -1, 1)
        forma = _sube(0.0, 0.20, t) * (1 - _sube(0.25, 1.0, t)) * _sube(0.004, 0.030, X) * (1 - _sube(0.125, 0.185, X))
        vol += 8.5 * K["pecho"] * forma * fr
        det += K["pecho"] * fr * (-2.0 * _g(Z - zb + 0.003, 0.0055) * _sube(0.02, 0.05, X) * (1 - _sube(0.125, 0.16, X))
                                 + 1.2 * _g(Z - zb - 0.014, 0.012) * (1 - _sube(0.125, 0.16, X))
                                 - 1.7 * _g(X, 0.0050) * _sube(cost, cost + 0.04, Z) * (1 - _sube(0.51, 0.55, Z)))
    # espalda: surco de la columna, lumbares y omóplatos
    al = 0.52 if fem else 0.56
    det += K["espalda"] * es * (-3.2 * _g(X, 0.0085) * _sube(0.02, 0.10, Z) * (1 - _sube(al - 0.10, al, Z))
                               + 1.6 * _g(X - 0.030, 0.012) * _sube(0.03, 0.09, Z) * (1 - _sube(0.24, 0.34, Z))
                               - 1.4 * _g((X - 0.075) * 0.9 + (Z - al + 0.16) * 0.35, 0.008) * _g(Z - al + 0.14, 0.05))
    vol += K["espalda"] * es * (0 if fem else 4.0) * _g(X - 0.11, 0.035) * _g(Z - 0.36, 0.08)                    # dorsal
    vol, det = vol * partes[:, 0], det * partes[:, 0]
    # ── brazos ──
    pb = partes[:, 1]
    if pb.max() > 0.01:
        P = np.stack([X, y, z], 1)
        a, b, c = H["brazo"], H["antebrazo"], H["mano"]
        L1, L2 = np.linalg.norm(b - a), np.linalg.norm(c - b)
        e1, e2 = (b - a) / L1, (c - b) / L2
        t1, t2 = (P - a) @ e1 / L1, (P - b) @ e2 / L2
        r1 = P - a - np.clip(t1, 0, 1)[:, None] * L1 * e1
        u1 = r1 / np.maximum(np.linalg.norm(r1, axis=1, keepdims=True), 1e-4)
        frente = -u1[:, 1]                                                            # +1 = bíceps, −1 = tríceps
        arriba = u1[:, 2]
        en1, en2 = (1 - _sube(0.92, 1.05, t1)), _sube(0.0, 0.10, t2)
        vb = 5.5 * _g(t1 - 0.12, 0.17) * _sube(-0.2, 0.7, arriba) + 5.0 * _g(t1 - 0.62, 0.17) * _sube(0.05, 0.8, frente) + 5.0 * _g(t1 - 0.50, 0.19) * _sube(0.05, 0.8, -frente)
        db = -1.3 * _g(t1 - 0.36, 0.035) * _sube(0.0, 0.6, arriba) - 1.1 * _g(frente + 0.05, 0.16) * _g(t1 - 0.60, 0.16)
        r2 = P - b - np.clip(t2, 0, 1)[:, None] * L2 * e2
        u2 = r2 / np.maximum(np.linalg.norm(r2, axis=1, keepdims=True), 1e-4)
        va = 3.4 * _g(t2 - 0.22, 0.16) * (0.55 + 0.45 * u2[:, 2])
        vol += pb * K["brazo"] * (vb * en1 * (1 - en2) + va * en2)
        det += pb * K["brazo"] * db * en1 * (1 - en2)
    # ── piernas ──
    pl = partes[:, 2]
    if pl.max() > 0.01:
        zm, zr, zt = H["muslo"][2], H["pierna"][2], H["pie"][2]
        cx = np.interp(z, [zt, zr, zm], [H["pie"][0], H["pierna"][0], H["muslo"][0]])
        cyy = np.interp(z, [zt, zr, zm], [H["pie"][1] - 0.012, H["pierna"][1] + (0.0 if fem else 0.012), H["muslo"][1] + 0.002])
        dx, dy = X - cx, y - cyy
        th = np.arctan2(dx, -dy)                                                      # 0 = frente, +π/2 = afuera, ±π = atrás
        dt = lambda a: np.angle(np.exp(1j * (th - a)))
        u = (z - zr) / (zm - zr)                                                      # muslo: 0 rodilla … 1 cadera
        v = (zr - z) / (zr - zt)                                                      # pantorrilla: 0 rodilla … 1 tobillo
        cu = (6.0 * _g(dt(0.10), 0.55) * _g(u - 0.58, 0.24) + 6.5 * _g(dt(1.05), 0.55) * _g(u - 0.52, 0.24)
              + 5.5 * _g(dt(-0.85), 0.42) * _g(u - 0.20, 0.085) + 5.0 * _g(dt(np.pi), 0.75) * _g(u - 0.48, 0.24))
        cu -= 2.0 * _g(u - 0.045, 0.045) * (1 - _g(dt(0.0), 0.5))                      # arriba de la rodilla se afina: el muslo se lee
        vol += pl * K["muslo"] * cu * (1 - _sube(0.95, 1.20, u)) * (u > -0.05)
        det += pl * K["muslo"] * (-1.5 * _g(dt(0.62), 0.11) * _g(u - 0.42, 0.22) - 1.3 * _g(dt(-0.42), 0.11) * _g(u - 0.27, 0.13)) * (u > 0)
        ge = 9.5 * _g(dt(-2.55), 0.55) * _g(v - 0.27, 0.135) + 8.0 * _g(dt(2.45), 0.55) * _g(v - 0.235, 0.12)   # gemelos: el de adentro, más abajo y más lleno
        ge += 2.6 * _g(dt(1.0), 0.45) * _g(v - 0.27, 0.17)                             # tibial
        ge -= 1.8 * _g(v - 0.80, 0.13)                                                # tobillo fino
        vol += pl * K["pantorrilla"] * ge * (v > -0.15)
        det += pl * K["pantorrilla"] * (-1.6 * _g(dt(np.pi), 0.15) * _g(v - 0.24, 0.12) - 1.5 * _g(dt(-2.3), 0.5) * _g(v - 0.475, 0.030)
                                        - 1.2 * _g(dt(1.75), 0.13) * _g(v - 0.30, 0.15)) * (v > 0)
    # glúteo: torso bajo y muslo alto a la vez
    gl = _g(X - 0.075, 0.042) * _g(Z + (0.020 if fem else 0.010), 0.055) * _sube(0.0, 0.06, y)
    vol += K["gluteo"] * 7.0 * gl * np.clip(partes[:, 0] + pl, 0, 1)
    return vol * mm, det * mm


def partes_de(W, nombres):
    """(n, 3): cuánto es torso, brazo y pierna (sin manos, pies ni cabeza)."""
    def suma(*k):
        return W[:, [i for i, q in enumerate(nombres) if any(j in q for j in k)]].sum(1)
    brazo = suma("UpperArm", "Forearm") + 0.35 * suma("Clavicle")
    fin = np.clip(1 - 1.5 * suma("Hand", "Finger", "Foot", "Toe"), 0, 1)
    pierna = suma("Thigh", "Calf")
    torso = suma("Pelvis", "Spine") + 0.65 * suma("Clavicle") + 0.5 * suma("Thigh")
    return np.clip(np.stack([torso, brazo, pierna], 1), 0, 1) * fin[:, None]


def rasteriza(tuv, caras, n):
    """Para cada téxel del atlas (n × n): cara y coordenadas baricéntricas. −1 = vacío."""
    F = np.full((n, n), -1, np.int64)
    B = np.zeros((n, n, 3), np.float32)
    T = np.stack([tuv[caras][:, :, 0] * n - 0.5, (1 - tuv[caras][:, :, 1]) * n - 0.5], -1)
    for f, t in zip(caras, T):
        x0, y0 = np.maximum(np.floor(t.min(0)).astype(int) - 1, 0)
        x1, y1 = np.minimum(np.ceil(t.max(0)).astype(int) + 2, n)
        if x1 <= x0 or y1 <= y0:
            continue
        d = (t[1, 1] - t[2, 1]) * (t[0, 0] - t[2, 0]) + (t[2, 0] - t[1, 0]) * (t[0, 1] - t[2, 1])
        if abs(d) < 1e-9:
            continue
        yy, xx = np.mgrid[y0:y1, x0:x1]
        a = ((t[1, 1] - t[2, 1]) * (xx - t[2, 0]) + (t[2, 0] - t[1, 0]) * (yy - t[2, 1])) / d
        b = ((t[2, 1] - t[0, 1]) * (xx - t[2, 0]) + (t[0, 0] - t[2, 0]) * (yy - t[2, 1])) / d
        c = 1 - a - b
        me = np.minimum(np.minimum(a, b), c)
        ya = F[y0:y1, x0:x1] >= 0
        holg = 1.2 / max(np.sqrt(abs(d)), 1e-6)                                        # un téxel de margen: la costura no queda sin pintar
        en = (me >= -1e-6) | ((me > -holg) & ~ya)
        F[y0:y1, x0:x1][en] = f
        B[y0:y1, x0:x1][en] = np.stack([a, b, c], -1)[en]
    return F, B


def hornea(co, tv, tuv, partes, caras, cine, H, sexo, K, n):
    """Relieve del músculo en el atlas: (dn: n×n×2 que se suma a la normal en 0..1, sombra: n×n que multiplica el color)."""
    F, B = rasteriza(tuv, caras, n)
    en = F >= 0
    f, b = F[en], B[en][:, :, None]
    P = (co[tv[f]] * b).sum(1)
    q = (partes[tv[f]] * b).sum(1)
    _, d = musculo(P, q, H, sexo, K)
    alto, X = np.zeros((n, n)), np.zeros((n, n, 3))
    alto[en], X[en] = d, P
    tela = np.zeros((n, n))
    tela[en] = cine[f] < 1
    # bajo la tela el músculo se insinúa: sin aristas (la tela salva los surcos finos)
    liso, peso = alto.copy(), en.astype(float)
    for _ in range(3):
        for eje in (0, 1):
            liso, peso = (sum(np.roll(q, k, eje) for k in range(-3, 4)) / 7 for q in (liso, peso))
    fuerza = np.ones((n, n))
    fuerza[en] = cine[f]
    alto = np.where(en, np.where(tela > 0, 1.35 * liso / np.maximum(peso, 0.05), alto) * fuerza, 0)
    # pendiente contra la distancia real que recorre el téxel (sin cruzar costuras)
    def pend(eje):
        a, s = np.roll(F, -1, eje) >= 0, np.roll(F, 1, eje) >= 0
        dh = np.roll(alto, -1, eje) - np.roll(alto, 1, eje)
        dx = np.linalg.norm(np.roll(X, -1, eje) - np.roll(X, 1, eje), axis=2)
        return np.where(en & a & s & (dx > 1e-6) & (dx < 0.05), dh / np.maximum(dx, 1e-6), 0)
    gx, gy = pend(1), pend(0)
    dn = np.stack([-gx, gy], -1).clip(-0.9, 0.9) * 0.5
    ancho = alto.copy()                                                               # lo hundido, un poco más oscuro
    peso = en.astype(float)
    for _ in range(3):
        for eje in (0, 1):
            ancho = (np.roll(ancho, 2, eje) + ancho + np.roll(ancho, -2, eje)) / 3
            peso = (np.roll(peso, 2, eje) + peso + np.roll(peso, -2, eje)) / 3
    hundido = np.clip((ancho / np.maximum(peso, 0.05) - alto) / 0.0016, -0.6, 1) * en
    return dn.astype(np.float32), (1 - 0.13 * np.maximum(hundido, 0) + 0.035 * np.maximum(-hundido, 0)).astype(np.float32)
