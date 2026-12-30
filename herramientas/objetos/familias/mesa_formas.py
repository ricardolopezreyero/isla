# RLR · Isla La Encantada — Ricardo López Reyero
# Con qué se tornea, se forja y se dobla lo de la mesa (lo usan mesa.py y mesa_bar.py; aquí no se registra ningún objeto).
# La idea: cada pieza se escribe UNA vez, con las medidas de la de verdad y una curva suave. De esa misma curva salen la versión normal
# (la que se ve a metros: se quitan los puntos que no cambian la silueta) y la fina (la de cerca: se quedan casi todos).
import math

import numpy as np

import lib
from lib import PI

_RLR = "Ricardo López Reyero"


def sobrio():
    """1 en la versión fina de siempre; menos cuando la pieza va en un montaje con veinte cosas encima (`FINO` de 1.55 a 1.59 → 0.62 a 0.86: ver `_lleno` en
    conjuntos/mesa.py): menos lados en lo redondo, que a esa cantidad no se distinguen, y casi el mismo perfil, que sí."""
    return 0.62 + 6 * (lib.FINO - 1.55) if 1.54 < lib.FINO < 1.595 else 1.0


def lados(o, normal, fino):
    """`seg` para que un torneado salga exactamente con `normal` lados, o con `fino` en la versión de cerca (en repisas llenas, tres cuartas partes)."""
    n = max(8, round(fino * sobrio())) if o.fino else normal
    if o.ligero:
        return max(6, round(n * 0.75)) / 0.62
    return n / lib.FINO if o.fino else n


def cuantos(o, normal, fino):
    """Los lados que de verdad salen con `lados(...)`."""
    n = max(8, round(fino * sobrio())) if o.fino else normal
    return max(6, round(n * 0.75)) if o.ligero else n


def _pasa(p, n):
    """Curva que pasa por todos los puntos sin hacer panzas (Catmull-Rom centrípeta): n tramos entre cada par."""
    p = np.asarray(p, dtype=float)
    if len(p) < 3:
        return p
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    sal = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        t0 = 0.0
        t1 = t0 + max(np.linalg.norm(b - a), 1e-9) ** 0.5
        t2 = t1 + max(np.linalg.norm(c - b), 1e-9) ** 0.5
        t3 = t2 + max(np.linalg.norm(d - c), 1e-9) ** 0.5
        for k in range(n):
            t = t1 + (t2 - t1) * k / n
            A1 = (t1 - t) / (t1 - t0) * a + (t - t0) / (t1 - t0) * b
            A2 = (t2 - t) / (t2 - t1) * b + (t - t1) / (t2 - t1) * c
            A3 = (t3 - t) / (t3 - t2) * c + (t - t2) / (t3 - t2) * d
            B1 = (t2 - t) / (t2 - t0) * A1 + (t - t0) / (t2 - t0) * A2
            B2 = (t3 - t) / (t3 - t1) * A2 + (t - t1) / (t3 - t1) * A3
            sal.append((t2 - t) / (t2 - t1) * B1 + (t - t1) / (t2 - t1) * B2)
    return np.array(sal + [p[-1]])


def _quita(p, tol):
    """Deja sólo los puntos que hacen falta para no separarse más de `tol` metros de la curva."""
    if len(p) < 3:
        return p
    a, b = p[0], p[-1]
    ab, L = b - a, np.linalg.norm(b - a)
    q = p - a
    d = np.linalg.norm(q, axis=1) if L < 1e-9 else np.abs(ab[0] * q[:, 1] - ab[1] * q[:, 0]) / L
    k = int(np.argmax(d))
    if d[k] <= tol or k in (0, len(p) - 1):
        return np.vstack([a, b])
    return np.vstack([_quita(p[:k + 1], tol)[:-1], _quita(p[k:], tol)])


CERCA = 1.8               # y el de la que se ve de cerca o en la mano (0.3 mm × esto no se distingue a 40 cm)
LEJOS = 1.9               # cuánto más burdo puede ser el perfil de la versión que se ve a más de unos pasos


def perfil(o, puntos, fino=0.00016, normal=0.0012):
    """Perfil (radio, z) suave para `o.revolucion`. Un punto con tercer valor, (r, z, 1), es una arista: ahí la curva se corta y el punto nunca se quita."""
    tol, sal, tramo = (fino * CERCA / sobrio() ** 0.6 if o.fino else normal), [], []
    pts = [tuple(p) for p in puntos]
    for i, p in enumerate(pts):
        tramo.append(p[:2])
        if len(p) > 2 or i == len(pts) - 1:
            if len(tramo) > 1:
                s = _quita(_pasa(tramo, 10), tol)
                sal += [tuple(x) for x in (s if not sal else s[1:])]
            elif not sal:
                sal.append(p[:2])
            tramo = [p[:2]]
    if not o.fino and len(sal) > 3:                            # de lejos no se ven ni el canto del labio ni el aro del pie: se quedan sólo si cambian la silueta
        sal = _quita(np.array(sal), normal * LEJOS * (1.4 if o.ligero else 1.0))
    return [(max(0.0, float(r)), float(z)) for r, z in sal]


def _curva(puntos):
    """La curva entera de un perfil, sin quitarle nada (los puntos con tercer valor siguen siendo aristas)."""
    sal, tramo = [], []
    for i, p in enumerate(puntos):
        tramo.append(tuple(p[:2]))
        if (len(p) > 2 or i == len(puntos) - 1) and len(tramo) > 1:
            q = [tuple(x) for x in _pasa(tramo, 10)]
            sal += q[1:] if sal else q
        if len(p) > 2:
            tramo = [tuple(p[:2])]
    return np.array(sal)


def _reparte(pf, n):
    """Cuántos lados lleva cada aro para que todos se separen lo mismo del círculo de verdad: `n` en la orilla, cinco en el tallo de una copa."""
    R = max(r for r, _ in pf)
    return [1 if r < 1e-7 else n if r > 0.80 * R else max(5, round(n * math.sqrt(r / R) + 0.2)) for r, _ in pf]


def _cuenta(pf, m):
    return sum(0 if a == b == 1 else b if a == 1 else a if b == 1 else a + b for a, b, p, q in zip(m[:-1], m[1:], pf[:-1], pf[1:]) if math.hypot(p[0] - q[0], p[1] - q[1]) > 1e-9)


def redondo(o, puntos, mat, seg, color_=None, normal=0.0024, suave=50.0, mas=1.0, orilla=2.0):
    """Torneado de lejos: con los MISMOS triángulos que un `revolucion` de `seg` lados, busca la silueta que menos se separa de la de verdad.
    Le quita lados al tallo y al fondo, que nadie cuenta, y se los da a la orilla y a la curva de la panza, que es donde se veían las esquinas.
    `mas` = cuánto puede pasarse de esos triángulos; `orilla` = cuánto más pesa una esquina en la boca que una panza apenas corrida."""
    seg = max(6, int(round(seg * 0.75))) if o.ligero else int(seg)
    antes = perfil(o, puntos, normal=normal)
    tope, curva, mejor = mas * _cuenta(antes, [1 if r < 1e-7 else seg for r, _ in antes]), _curva(puntos), None
    R = curva[:, 0].max()
    for i in range(26):
        t = 0.00035 * 1.13 ** i
        if t > normal * LEJOS * (1.4 if o.ligero else 1.0):   # nunca más burda que antes: se perdería el labio
            break
        pf = [(max(0.0, float(r)), float(z)) for r, z in _quita(curva, t)]
        n = next((n for n in range(30, seg - 1, -1) if _cuenta(pf, _reparte(pf, n)) <= tope), 0)
        if n:
            falla = math.hypot(t, orilla * R * (1 - math.cos(PI / n)))
            if mejor is None or falla < mejor[0] - 1e-9:
                mejor = (falla, pf, n)
    if mejor is None:                                          # ya era lo más que se podía: la misma silueta, sin los lados que le sobran al tallo
        mejor = (0, antes, seg)
    vuelta(o, mejor[1], mat, mejor[2], color_, suave, m=_reparte(mejor[1], mejor[2]))


def radio_en(pf, z):
    """Radio del perfil a la altura z (en la parte de afuera, la que va subiendo)."""
    for (ra, za), (rb, zb) in zip(pf[:-1], pf[1:]):
        if za <= z <= zb and zb > za:
            return ra + (rb - ra) * (z - za) / (zb - za)
    return pf[-1][0]


def con_aros(pf, zs):
    """El perfil con aros de más a las alturas `zs` en la pared de afuera: el tallado necesita vértices donde empieza y donde acaba."""
    k = int(np.argmax([z for _, z in pf]))
    sal = [pf[0]]
    for (ra, za), (rb, zb) in zip(pf[:k], pf[1:k + 1]):
        sal += [(ra + (rb - ra) * (z - za) / (zb - za), z) for z in sorted(zs) if zb > za and za + 1e-4 < z < zb - 1e-4] + [(rb, zb)]
    return sal + list(pf[k + 1:])


def entre(xs, ys, x):
    """Interpolación suave que nunca se pasa de los valores dados (cúbica monótona)."""
    xs, ys, x = (np.asarray(v, dtype=float) for v in (xs, ys, x))
    if len(xs) < 3:
        return np.interp(x, xs, ys)
    h, d = np.diff(xs), np.diff(ys) / np.diff(xs)
    m = np.zeros(len(xs))
    for i in range(1, len(xs) - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    m[0], m[-1] = d[0], d[-1]
    k = np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2)
    t = (x - xs[k]) / h[k]
    return ((2 * t**3 - 3 * t**2 + 1) * ys[k] + (t**3 - 2 * t**2 + t) * h[k] * m[k] + (-2 * t**3 + 3 * t**2) * ys[k + 1] + (t**3 - t**2) * h[k] * m[k + 1])


def _aligera(E, tol):
    """Quita las estaciones (filas) que se pueden adivinar de sus vecinas sin equivocarse más de `tol` metros."""
    if len(E) < 3:
        return E
    t = (E[:, 0] - E[0, 0]) / (E[-1, 0] - E[0, 0])
    d = np.abs(E[:, 1:] - (E[0, 1:] + (E[-1, 1:] - E[0, 1:]) * t[:, None])).max(axis=1)
    k = int(np.argmax(d))
    if d[k] <= tol or k in (0, len(E) - 1):
        return np.vstack([E[0], E[-1]])
    return np.vstack([_aligera(E[:k + 1], tol)[:-1], _aligera(E[k:], tol)])


def forja(o, est, mat, color_=None, k=(2, 4), n=4, suave=75.0):
    """Barrido (cubiertos, cuchillos, mangos) con las estaciones unidas por una curva. `est` = [(y, z, medio ancho, espesor, comba, centro x)…]; de cerca
    lleva n tramos entre estaciones y k[1] puntos por lado."""
    E = np.array([tuple(e) + (0.0,) * (6 - len(e)) for e in est], dtype=float)
    if o.fino and len(E) > 2:
        y = np.concatenate([np.linspace(a, b, n, endpoint=False) for a, b in zip(E[:-1, 0], E[1:, 0])] + [[E[-1, 0]]])
        E = np.column_stack([y] + [entre(E[:, 0], E[:, c], y) for c in range(1, 6)])
    elif len(E) > 3:
        E = _aligera(E, 0.0012)
    o.barrido([tuple(e) for e in E], mat, k=k[1] if o.fino else k[0], color_=color_, suave=suave)


def _cremallera(a, ta, b, tb):
    """Triángulos que cosen dos hileras de vértices con distinta cuenta, avanzando siempre por la que va atrás. `ta`, `tb`: qué tan recorrida va cada una (0 a 1)."""
    i = j = 0
    T = []
    while i < len(a) - 1 or j < len(b) - 1:
        if j == len(b) - 1 or (i < len(a) - 1 and ta[i + 1] <= tb[j + 1]):
            T.append((a[i], a[i + 1], b[j])); i += 1
        else:
            T.append((a[i], b[j + 1], b[j])); j += 1
    return T


def vuelta(o, pf, mat, n, color_=None, suave=50.0, minimo=12, m=None):
    """Torneado de cerca que reparte los lados donde se ven: `n` en la orilla y cada vez menos hacia el centro (el tallo de una copa, el fondo de un plato).
    Con los mismos triángulos la orilla sale casi el doble de redonda. Las normales son las exactas del perfil, como en `revolucion`.
    `m` = los lados de cada aro, si ya vienen contados (ver `redondo`)."""
    if not o.fino and m is None:
        return o.revolucion(pf, mat, n / 0.62 if o.ligero else n, color_, suave)
    pf = np.asarray(pf, dtype=float)
    R = pf[:, 0].max()
    n, minimo = (n * sobrio(), minimo if sobrio() == 1 else 8) if o.fino else (n, minimo)
    m = m or [1 if r < 1e-7 else max(minimo, int(math.ceil(n * (1.0 if r > 0.72 * R else 0.75 if r > 0.46 * R else 0.5 if r > 0.24 * R else 0.375) / 4 - 1e-9)) * 4) for r in pf[:, 0]]
    d = np.diff(pf, axis=0)
    L = np.linalg.norm(d, axis=1)
    ns = np.stack([d[:, 1], -d[:, 0]], axis=1) / np.maximum(L, 1e-12)[:, None]
    q = math.cos(math.radians(suave))
    P, N, T = [], [], []

    def aro(k, nn):
        a = 2 * PI * np.arange(m[k]) / m[k]
        nn = nn / max(np.linalg.norm(nn), 1e-12)
        if m[k] == 1:
            nn = np.array([0.0, np.sign(nn[1]) or 1.0])
        ini = sum(len(p) for p in P)
        P.append(np.column_stack([pf[k, 0] * np.cos(a), pf[k, 0] * np.sin(a), np.full(m[k], pf[k, 1])]))
        N.append(np.column_stack([nn[0] * np.cos(a), nn[0] * np.sin(a), np.full(m[k], nn[1])]))
        return ini
    ant = aro(0, ns[0])
    for k in range(len(d)):
        liso = k + 1 < len(d) and float(ns[k] @ ns[k + 1]) >= q
        sig = aro(k + 1, ns[k] + ns[k + 1] if liso else ns[k])
        a, b = m[k], m[k + 1]
        if L[k] > 1e-9:
            if a == 1:
                T += [(ant, sig + (j + 1) % b, sig + j) for j in range(b)] if b > 1 else []
            elif b == 1:
                T += [(ant + j, ant + (j + 1) % a, sig) for j in range(a)]
            else:
                T += _cremallera([ant + j % a for j in range(a + 1)], np.arange(a + 1) / a, [sig + j % b for j in range(b + 1)], np.arange(b + 1) / b)
        ant = sig if liso or k + 1 == len(d) else aro(k + 1, ns[k + 1])
    P, N = np.vstack(P), np.vstack(N)
    if isinstance(color_, (list, tuple)):                      # un color por punto del perfil
        cs = np.array([lib.color(q) for q in color_], dtype=float)
        kk = [int(np.argmin(np.hypot(pf[:, 0] - math.hypot(*p[:2]), pf[:, 1] - p[2]))) for p in P]
        C = cs[kk]
    else:
        C = np.asarray(color_(P), dtype=float) if callable(color_) else np.tile(lib.color(color_), (len(P), 1))
    o._crudo(mat, P, N, lib._uv_caja(P, N), C, np.array(T))


def facetado(o, pf, n, z0, z1, mat, color_=None):
    """Vaso de cristal cortado, de cerca: entre z0 y z1 la pared de afuera son `n` caras planas de verdad, con su arista viva; arriba y abajo vuelve a ser redonda.
    `pf` es el perfil completo (afuera, labio, adentro)."""
    k = int(np.argmax([z for _, z in pf]))
    k = min(k, next(i for i in range(len(pf)) if pf[i][1] > z1 + 0.004))                # de aquí para allá ya es sólo torneado
    m = (4 if n > 10 else 6) * n
    aro = lambda r, z, q: (np.column_stack([r * np.cos(2 * PI * np.arange(q) / q), r * np.sin(2 * PI * np.arange(q) / q), np.full(q, z)]), np.arange(q) / q)
    lista = [aro(r, z, m) for r, z in pf[:k] if z < z0 - 1e-4] + [aro(radio_en(pf, z0), z0, m)]
    lista += [aro(radio_en(pf, z), z, n) for z in (z0 + 0.0030, z1)] + [aro(radio_en(pf, z1 + 0.0035), z1 + 0.0035, m)]
    P, T, ini = [], [], []
    for p, _ in lista:
        ini.append(len(P)); P += [tuple(q) for q in p]
    for (p, ta), (q, tb), i, j in zip(lista[:-1], lista[1:], ini[:-1], ini[1:]):
        ta, tb = ([(h - 0.5) / n if len(t) == n and h % n else h / len(t) for h in range(len(t) + 1)] for t in (ta, tb))      # cada cara abre su arco al centro, parejo
        T += _cremallera([i + h % len(p) for h in range(len(p) + 1)], ta, [j + h % len(q) for h in range(len(q) + 1)], tb)
    o.malla(P, T, mat, color_, 13)
    vuelta(o, [(radio_en(pf, z1 + 0.0035), z1 + 0.0035)] + list(pf[k:]), mat, m, color_)


def ovalo(y, z, w, t, comba=0.0, cx=0.0, k=10):
    """Anillo ovalado de k puntos para `anillos`: medio ancho w, espesor t; empieza en +X y sube."""
    a = 2 * PI * np.arange(k) / k
    return np.column_stack([cx + w * np.cos(a), np.full(k, y), z + t / 2 * np.sin(a) - comba * np.sin(a) ** 2]), np.arange(k) / k


def anillos(o, lista, mat, color_=None, suave=60.0, tapas=(True, True)):
    """Pieza de una sola cáscara que pasa por anillos de distinta cuenta de puntos (mango redondo → hoja de cuchillo). `lista` = [(puntos, avance 0–1)…]."""
    P, T, ini = [], [], []
    for p, _ in lista:
        ini.append(len(P)); P += [tuple(q) for q in p]
    for (p, ta), (q, tb), i, j in zip(lista[:-1], lista[1:], ini[:-1], ini[1:]):
        n, m = len(p), len(q)
        T += _cremallera([i + k % n for k in range(n + 1)], list(ta) + [1.0 + ta[0]], [j + k % m for k in range(m + 1)], list(tb) + [1.0 + tb[0]])
    for k, si, voltea in ((0, tapas[0], True), (len(lista) - 1, tapas[1], False)):
        if si:
            n, c = len(lista[k][0]), len(P)
            P.append(tuple(np.mean(lista[k][0], axis=0)))
            T += [(c, ini[k] + (q + 1) % n, ini[k] + q) if voltea else (c, ini[k] + q, ini[k] + (q + 1) % n) for q in range(n)]
    o.malla(P, T, mat, color_, suave, cerrada=True)


def por_curva(est, ys):
    """Las estaciones [(y, …)…] leídas en las alturas `ys` con una curva que no hace panzas."""
    E = np.array(est, dtype=float)
    return [tuple([y] + [float(entre(E[:, 0], E[:, c], y)) for c in range(1, E.shape[1])]) for y in ys]


def tela(o, f, nu, nv, g, mat, color_=None, cierra=False):
    """Tela con grosor: f(u, v) da el centro de la tela; sale con sus dos caras y el canto. u, v de 0 a 1."""
    us, vs = np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1)
    P = np.array([[f(u, v) for u in us] for v in vs], dtype=float)
    du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0)
    N = np.cross(du, dv)
    N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12)
    A, B = (P + N * g / 2).reshape(-1, 3), (P - N * g / 2).reshape(-1, 3)
    m, T, nb = nu + 1, [], len(A)
    for i in range(nv):
        for j in range(nu):
            a, b, c, d = i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j
            T += [(a, b, c), (a, c, d), (nb + a, nb + c, nb + b), (nb + a, nb + d, nb + c)]
    orilla = [j for j in range(nu)] + [i * m + nu for i in range(nv)] + [nv * m + j for j in range(nu, 0, -1)] + [i * m for i in range(nv, 0, -1)]
    for a, b in zip(orilla, orilla[1:] + orilla[:1]):
        T += [(a, nb + a, nb + b), (a, nb + b, b)]
    o.malla(np.vstack([A, B]), T, mat, color_, 180)


class retoca:
    """`with retoca(o, "cristal", f): …` pasa por f(P, N) → (P, N) los vértices que se agreguen adentro a ese material: estrías, martillado, abolladuras.
    `veta=True` voltea el dibujo de la madera para que corra a lo largo de la pieza parada o acostada en Y."""

    def __init__(self, o, mat, f=None, veta=False):
        self.o, self.mat, self.f, self.veta = o, mat, f, veta

    def __enter__(self):
        self.n = len(self.o.partes[self.mat]["P"]) if self.mat in self.o.partes else 0
        self.M = self.o._pila[-1]                              # f recibe las posiciones en el marco donde se abrió el `with`

    def __exit__(self, *_):
        p = self.o.partes.get(self.mat)
        for k in range(self.n, len(p["P"]) if p else 0):
            if self.f:
                R, t = self.M[:3, :3], self.M[:3, 3]
                P, N = self.f((p["P"][k] - t) @ np.linalg.inv(R).T, p["N"][k] @ R)
                N = N @ np.linalg.inv(R)
                p["P"][k], p["N"][k] = P @ R.T + t, N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
            if self.veta:
                p["UV"][k] = p["UV"][k][:, ::-1]


def estrias(cuantas, hondo, z0, z1):
    """Tallado de vidrio: medias cañas verticales entre z0 y z1 (sólo de cerca: `with retoca(...)`)."""
    def f(P, N):
        a, r = np.arctan2(P[:, 1], P[:, 0]), np.hypot(P[:, 0], P[:, 1])
        s = np.clip((P[:, 2] - z0) / 0.004, 0, 1) * np.clip((z1 - P[:, 2]) / 0.004, 0, 1) * ((N[:, 0] * P[:, 0] + N[:, 1] * P[:, 1]) / np.maximum(r, 1e-6) > 0.7)         # sólo la cara de afuera: por dentro el vaso es liso
        x = np.abs(np.mod(a * cuantas / (2 * PI), 1.0) - 0.5) * 2                        # 1 en la arista, 0 al centro de la caña
        P = P.copy(); q = 1 - hondo * s * (1 - x**2) / np.maximum(r, 1e-6)
        P[:, 0] *= q; P[:, 1] *= q
        lado = np.sign(np.mod(a * cuantas / (2 * PI), 1.0) - 0.5) * x * s * 0.42
        N = N + np.column_stack([-np.sin(a) * -lado, np.cos(a) * -lado, np.zeros(len(a))])
        return P, N / np.linalg.norm(N, axis=1, keepdims=True)
    return f


def martillado(paso=0.012, fuerza=0.16):
    """Metal batido a mano: cada golpe inclina un poco el reflejo."""
    def f(P, N):
        k = 2 * PI / paso
        a = np.sin(P[:, 0] * k + 1.7 * np.sin(P[:, 1] * k * 0.6)) * fuerza
        b = np.sin(P[:, 1] * k * 1.1 + 1.3 * np.sin((P[:, 0] + P[:, 2]) * k * 0.7)) * fuerza
        c = np.sin(P[:, 2] * k + P[:, 0] * k * 0.5) * fuerza
        N = N + np.column_stack([a, b, c])
        return P, N / np.linalg.norm(N, axis=1, keepdims=True)
    return f


def pano_doblado(o, ancho, largo, capas, g, color_, mat="textil", holgura=0.0008, sem=0, onda=0.0007, bies=None, bordado=()):
    """Servilleta o trapo planchado y doblado en acordeón: los lomos redondos al frente, cada capa un poco corrida y la tela con su aire.
    `bies` = color del hilo del dobladillo (de cerca se ve la costura a 7 mm de la orilla)."""
    paso = g + holgura
    r, camino, lomo = paso / 2, [], (6 if sobrio() == 1 else 4) if o.fino else 3
    for k in range(capas):
        z, ida = g / 2 + k * paso, k % 2 == 0
        a, b = (-largo / 2 + r, largo / 2 - r) if ida else (largo / 2 - r, -largo / 2 + r)
        if k == 0:
            a = -largo / 2 + 0.002
        if k == capas - 1:
            b = (largo / 2 - 0.005) if ida else -(largo / 2 - 0.005)
        m = max(1, int(round(largo / 0.045 * sobrio()))) if o.fino else 1
        camino += [(a + (b - a) * i / m, z, k) for i in range(m + 1)]
        if k < capas - 1:
            s = 1 if ida else -1
            camino += [(b + s * r * math.sin(PI * i / lomo), z + r * (1 - math.cos(PI * i / lomo)), k + i / lomo) for i in range(1, lomo)]
    n = len(camino) - 1

    def f(u, v):
        y, z, k = camino[int(round(v * n))]
        t = k / max(1, capas - 1)
        x = (u - 0.5) * ancho * (1 - 0.012 * math.sin(k * 2.1 + sem)) + 0.0011 * math.sin(k * 1.7 + sem)
        w = onda * (math.sin(x * 52 + y * 21 + sem) + 0.6 * math.sin(y * 47 - x * 30 + sem * 2)) if o.fino else 0.0
        caida = 0.0012 * (abs(2 * u - 1) ** 6 + abs(2 * y / largo) ** 8) * (0.3 + 0.7 * t)               # las orillas se rinden un poco
        return (x, y, z * (1 + 0.06 * math.sin(y * 9 + sem) * t) + abs(w) * t - caida * t)
    tela(o, f, 6 if o.fino else 1, n, g, mat, color_)
    if o.fino and bies:                                         # la costura del dobladillo, encima de la última capa
        z = g + (capas - 1) * paso
        m = 0.007
        for (x0, y0), (x1, y1) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            pts = []
            for i in range(9):
                x, y = (x0 + (x1 - x0) * i / 8) * (ancho / 2 - m), (y0 + (y1 - y0) * i / 8) * (largo / 2 - m - 0.004)
                zz = z * (1 + 0.06 * math.sin(y * 9 + sem)) + abs(onda * (math.sin(x * 52 + y * 21 + sem) + 0.6 * math.sin(y * 47 - x * 30 + sem * 2)))
                pts.append((x, y, zz + 0.0001))
            o.tubo(pts, 0.00055, mat, 3, bies, tapas=False)
        for tinte, trazo in bordado:                           # puntadas de satín sobre la última capa: [(color, [(x, y)…])…]
            o.tubo([(x, y, z * (1 + 0.06 * math.sin(y * 9 + sem)) + abs(onda * (math.sin(x * 52 + y * 21 + sem) + 0.6 * math.sin(y * 47 - x * 30 + sem * 2))) + 0.0002) for x, y in trazo], 0.0007, mat, 3, tinte, tapas=False)


def flor(o, r, c0, c1, corazon="#e2b13a", petalos=(6, 5, 4), mat="mate", abre=1.0, sem=0):
    """Flor abierta hacia +Z: capas de pétalos con su canal, del color c0 (base) a c1 (orilla). De lejos lleva sólo la capa de afuera y un botón."""
    capas = petalos if o.fino else petalos[:2]
    nu, nv = (4, 5) if o.fino else (2, 2)
    a, b = lib.color(c0), lib.color(c1)
    for j, np_ in enumerate(capas):
        L, w = r * (1 - 0.2 * j), r * (0.62 - 0.08 * j) * (6 / np_) ** 0.35
        incl = (18 + 26 * j) * abre
        for i in range(np_):
            g = sem * 13 + 360 * (i + 0.5 * (j % 2)) / np_ + 7 * math.sin(i * 2.3 + j)
            with o.en(0, 0, 0.0008 * j, rz=g, rx=0):
                def petalo(u, v, s=0.9 + 0.12 * math.sin(i * 3.1 + j * 1.3)):
                    x = (u - 0.5) * 2
                    v = 1 - (1 - v) ** 1.7 if o.fino else v    # más hileras cerca de la punta, que es donde se ve redondo el pétalo
                    an = w * (math.sin(PI * (0.05 + 0.95 * v ** 1.25)) ** 0.55 if o.fino else math.sin(PI * min(1.0, 0.10 + 0.80 * v)) ** 0.75)       # de cerca el pétalo cierra en redondo
                    t = math.radians(incl + 24) * (1 - 0.62 * v)
                    y, z = L * s * v * math.cos(t), L * s * v * math.sin(t) + 0.10 * L * v * (1 - v)
                    return (x * an, y, z + (0.22 * L) * x * x * (1 - 0.7 * v) * math.sin(PI * v) - (0.16 if o.fino else 0.07) * L * v ** 4 + (0.022 if o.fino else 0.03) * L * math.sin(5 * x + i) * v * v)
                o.rejilla(petalo, nu, nv if o.fino or not j else 1, mat, lambda P: np.array([a + (b - a) * min(1.0, np.linalg.norm(p) / (0.85 * L)) for p in P]))
    if o.fino:
        for i in range(9):
            g = i * 2.4
            with o.en(r * 0.10 * math.cos(g) * (i / 9 + 0.3), r * 0.10 * math.sin(g) * (i / 9 + 0.3), r * 0.16):
                o.esfera(r * 0.045, mat, 5 / lib.FINO, 3, corazon)
    else:
        o.revolucion([(r * 0.14, r * 0.1), (r * 0.1, r * 0.25), (0, r * 0.3)], mat, 5, corazon)


def rotulo(o, radio, normal, fino, z0, z1, centro, grados, mat, uv, sale=None, pf=None, color_=None):
    """Etiqueta pegada a un torneado de `normal`/`fino` lados: sigue sus caras planas (no se clava ni flota) y, si se da el perfil `pf`, también su panza."""
    n = cuantos(o, normal, fino)
    e = (0.0003 if o.fino else 0.0006) if sale is None else sale
    paso, a0, a1 = 2 * PI / n, math.radians(centro - grados / 2), math.radians(centro + grados / 2)
    A = sorted({a0, a1} | {k * paso for k in range(int(math.ceil(a0 / paso - 1e-9)), int(a1 / paso) + 1) if a0 + 1e-4 < k * paso < a1 - 1e-4})
    Z = sorted({z0, z1} | ({z for _, z in pf if z0 + 1e-4 < z < z1 - 1e-4} if pf else set()))
    P, N, UV, T = [], [], [], []
    for z in Z:
        R = radio_en(pf, z) if pf else radio
        for a in A:
            r = R * math.cos(paso / 2) / math.cos(a % paso - paso / 2) + e
            P.append((r * math.cos(a), r * math.sin(a), z)); N.append((math.cos(a), math.sin(a), 0.0))
            UV.append((uv[0] + (uv[2] - uv[0]) * (a - a0) / (a1 - a0), uv[3] + (uv[1] - uv[3]) * (z - z0) / (z1 - z0)))
    m = len(A)
    for i in range(len(Z) - 1):
        for j in range(m - 1):
            a, b, c, d = i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j
            T += [(a, b, c), (a, c, d)]
    o._crudo(mat, np.array(P), np.array(N), np.array(UV), np.tile(lib.color(color_), (len(P), 1)), np.array(T))


def arenilla(fuerza=0.5, sem=0):
    """Superficie de granitos (sal, especia, café, hielo picado): cada vértice inclina su reflejo por su cuenta. Semilla fija."""
    def f(P, N):
        return P, N + np.random.default_rng(int(sem) + len(P)).uniform(-fuerza, fuerza, N.shape)
    return f


def torno(o, puntos, mat, n=13, nf=36, color_=None, normal=0.0024, fino=0.00035, mas=0.83, **k):
    """`revolucion` con la curva suave de `perfil` y los lados que le tocan a cada versión."""
    if o.fino or set(k) - {"suave"} or isinstance(color_, (list, tuple)):
        o.revolucion(perfil(o, puntos, fino, normal), mat, lados(o, n, nf), color_, **k)
    else:
        redondo(o, puntos, mat, n, color_, normal, mas=mas, **k)


def gira(o, puntos, mat, n=13, nf=44, color_=None, normal=0.0024, fino=0.00016, suave=50.0, mas=0.83):
    """`torno` para lo pulido y lo vidriado: la misma silueta de lejos; de cerca, perfil más fino y los lados repartidos con `vuelta`."""
    if o.fino:
        vuelta(o, perfil(o, puntos, fino), mat, round(nf * 0.75) if o.ligero else nf, color_, suave)
    else:
        redondo(o, puntos, mat, n, color_, normal, suave, mas)


def mango(o, est, mat, color_=None, k=14, n=4, remate=(True, False), largo=0.8, suave=60.0, **lejos):
    """Mango macizo de sección ovalada con la punta cerrada en redondo. `est` como en `forja`; de lejos es esa misma forja. `remate` = qué puntas cierran."""
    if not o.fino:
        return forja(o, est, mat, color_, **lejos)
    E = np.array([tuple(e) + (0.0,) * (6 - len(e)) for e in est], dtype=float)
    y0, y1 = E[0, 0], E[-1, 0]
    l0, l1 = (largo * E[i, 2] if si else 0.0 for i, si in ((0, remate[0]), (-1, remate[1])))
    q = [math.radians(v) for v in (14, 34, 56, 78)]
    lee = lambda y: [float(entre(E[:, 0], E[:, c], y)) for c in range(1, 6)]
    punta = lambda y, s, e: (y, e[0], e[1] * math.sin(s), e[2] * (0.30 + 0.70 * math.sin(s)), e[3], e[4])
    F = [punta(y0 + l0 * (1 - math.cos(s)), s, lee(y0 + l0)) for s in q] if remate[0] else []
    F += [(y, *lee(y)) for y in np.linspace(y0 + l0, y1 - l1, n * (len(E) - 1) + 1)]
    F += [punta(y1 - l1 * (1 - math.cos(s)), s, lee(y1 - l1)) for s in q[::-1]] if remate[1] else []
    anillos(o, [ovalo(*e, k=k) for e in F], mat, color_, suave)


def canuto(o, puntos, radios, mat, seg=6, color_=None, n=3, tapas=False, **k):
    """`tubo` por una curva suave: picos de cafetera, asas, alambres. `radios`: uno, o uno por punto."""
    r = np.full(len(puntos), radios, dtype=float) if np.isscalar(radios) else np.asarray(radios, dtype=float)
    p = _pasa(puntos, n if o.fino else 1)
    rs = np.interp(np.linspace(0, len(puntos) - 1, len(p)), np.arange(len(puntos)), r)
    o.tubo([tuple(q) for q in p], rs, mat, seg, color_, tapas=tapas, **k)


# ── Lo hecho a mano no es parejo ────────────────────────────────────────────────────────────────────────
# Cuánto varía el color de cada material de un punto a otro (cocción, veta, teñido) y cuánto se apaga donde la pieza toca la mesa.
MATIZ = {"madera_obj": 0.075, "piedra_obj": 0.07, "mimbre": 0.085, "cuero": 0.055, "loza": 0.040, "comida": 0.050, "comida_brillo": 0.040, "cera": 0.030, "textil": 0.030, "papel": 0.018, "mate": 0.028, "satinado": 0.018}


def gotas(o, pf, z0, z1, n, sem=0, mat="vidrio_color"):
    """Botella recién salida del hielo: gotitas de agua, más juntas y gordas hacia abajo."""
    P, N, T = [], [], []
    for i in range(n):
        t = ((i * 0.6180339 + 0.13 * sem) % 1.0) ** 0.85
        a, z = i * 2.39996 + sem + 0.5 * math.sin(i * 3.7), z0 + (z1 - z0) * (1 - t)
        g = (0.0006 + 0.0007 * abs(math.sin(i * 5.1 + sem))) * (1.25 - 0.45 * (1 - t))
        r, k = radio_en(pf, z), len(P)
        e, q = np.array([math.cos(a), math.sin(a), 0.0]), np.array([-math.sin(a), math.cos(a), 0.0])
        P.append(e * (r + g * 0.75) + [0, 0, z]); N.append(e)
        for h in range(6):
            w = PI / 3 * h
            d = q * math.cos(w) * g + np.array([0, 0, 1.0]) * math.sin(w) * g * (1.25 if math.sin(w) > 0 else 0.95)
            P.append(e * (r + 0.00005) + [0, 0, z] + d); m = e * 0.45 + d / g; N.append(m / np.linalg.norm(m))
            T.append((k, k + 1 + h, k + 1 + (h + 1) % 6))
    P, N = np.array(P), np.array(N)
    o._crudo(mat, P, N, lib._uv_caja(P, N), np.tile(lib.color("#f2f7f7"), (len(P), 1)), np.array(T))


def matiz(o):
    """Pasa sobre la pieza terminada: manchas suaves de tono (más tibio o más frío, unos centímetros de ancho) y un poco de sombra en la base. Depende sólo
    del lugar del vértice, así que la versión de lejos y la de cerca quedan iguales. No agrega un solo triángulo."""
    alto = o.caja_de()[1][2]                                  # lo plano (un mantelito, una carta) no tiene base que apagar
    for mat, p in o.partes.items():
        k = MATIZ.get(mat)
        if not k:
            continue
        for i, (P, C) in enumerate(zip(p["P"], p["C"])):
            if C.shape[1] != 3 or not len(P):
                continue
            x, y, z = (P * 58.0).T
            n = 0.5 * np.sin(x + 1.7 * np.sin(0.7 * y + 0.4)) * np.cos(0.83 * y + 0.6 * z + 1.1) + 0.32 * np.sin(2.3 * x - 1.9 * z + 0.8) * np.sin(2.1 * y + 1.3 * z) + 0.18 * np.sin(0.31 * x + 0.27 * y + 2.0)
            toca = 1.0 - (0.13 if alto > 0.02 else 0.0) * np.exp(-np.maximum(P[:, 2], 0.0) / 0.0045)
            f = (1.0 + k * n) * toca
            p["C"][i] = np.clip(C * np.column_stack([f * (1 + 0.22 * k * n), f, f * (1 - 0.35 * k * n)]), 0.0, 1.0)


def con_matiz(modulo):
    """Al final de un archivo de familia: `con_matiz(__name__)` le pone su matiz a todo lo que se declaró en él."""
    for o in lib.OBJETOS.values():
        f = o["f"]
        if f.__module__ == modulo and not o["vivo"]:
            def g(ob, f=f):
                f(ob); matiz(ob)
            g.__module__ = modulo
            o["f"] = g
