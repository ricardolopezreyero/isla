# RLR · Isla La Encantada — Ricardo López Reyero
# MASA: el taller donde se amasa la comida. No se corre: lo usan piezas.py y los platillos (cocina_*.py).
# Cada ingrediente es un VOLUMEN (una función que dice qué tan adentro o afuera está cada punto). Trabajar así permite tres cosas que con cajas y
# cilindros no salen: bordes blandos e irregulares, relieve de verdad (molido, costra, corteza) y MORDER: a un volumen se le quita otro y lo que
# queda a la vista es su interior, con su propio color y textura.
#
#   Plato            la mesa de trabajo: junta ingredientes ya mallados, les calcula su sombra propia (sobre lo que tienen junto) y los entrega
#   p.solido(...)    volumen → malla: `f` la forma, `det` su relieve, `fuera` y `dentro` cómo se ve por fuera y donde se corta, `quita` lo mordido
#   p.hoja(...)      lámina ondulada (lechuga, cilantro, jamón)      p.torno(...)   vajilla y discos      p.tira(...)   tubo por una curva (pasta, tallos)
#   p.pon(otro, …)   repite una pieza ya hecha (papas, camarones, limones) girada, escalada y teñida
#   Piel(celda, …)   de qué está cubierto: una celda del atlas (atlas.py), cómo se proyecta, su tinte y qué tan jugoso está
#
# Metros · +Z arriba · el comensal está en −Y · la base del plato en z = 0.
import math
import sys
import pathlib
import numpy as np
from meshoptimizer import simplifier as _S

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from atlas import CELDAS, LADO, MARGEN  # noqa: E402

_RLR = "Ricardo López Reyero"
PI = math.pi
MM = 0.001
F = np.float32


# ── Azar y ruido (siempre el mismo) ───────────────────────────────────────────────────────────────────────
_T = np.random.default_rng(41).random((64, 64, 64), dtype=F)
_T3 = np.random.default_rng(43).random((32, 32, 32, 3), dtype=F)


def ruido(P, frec=1.0, k=0):
    """Ruido suave de 0 a 1. `frec` = manchas por metro."""
    q = np.asarray(P, F) * F(frec) + F(k * 7.31 + 19.0)
    i = np.floor(q).astype(np.int32); f = q - i; f = f * f * (3 - 2 * f); i &= 63; j = (i + 1) & 63
    x0, y0, z0 = i[..., 0], i[..., 1], i[..., 2]; x1, y1, z1 = j[..., 0], j[..., 1], j[..., 2]; u, v, w = f[..., 0], f[..., 1], f[..., 2]
    a = _T[x0, y0, z0] * (1 - u) + _T[x1, y0, z0] * u; b = _T[x0, y1, z0] * (1 - u) + _T[x1, y1, z0] * u
    c = _T[x0, y0, z1] * (1 - u) + _T[x1, y0, z1] * u; d = _T[x0, y1, z1] * (1 - u) + _T[x1, y1, z1] * u
    return (a * (1 - v) + b * v) * (1 - w) + (c * (1 - v) + d * v) * w


def nubes(P, frec=1.0, oct_=3, k=0):
    """Ruido en varias escalas, de −1 a 1."""
    s, a, t = 0, 1.0, 0
    for o in range(oct_):
        s = s + a * (ruido(P, frec * 2.03 ** o, k + o * 3) * 2 - 1); t += a; a *= 0.5
    return s / t


def bolitas(P, frec=1.0, k=0):
    """Distancia (0 a ~1) al grano más cercano de un montón de granos sueltos: molido, migajas, cáscara de cítrico."""
    q = np.asarray(P, F) * F(frec) + F(k * 5.17 + 11.0); i = np.floor(q).astype(np.int32); f = q - i; d = np.full(f.shape[:-1], 9, F)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                o = _T3[(i[..., 0] + a) & 31, (i[..., 1] + b) & 31, (i[..., 2] + c) & 31]
                e = f - o; e[..., 0] -= a; e[..., 1] -= b; e[..., 2] -= c; np.minimum(d, (e * e).sum(-1), out=d)
    return np.sqrt(d)


# ── Formas: P (…, 3) → distancia con signo (negativa adentro) ─────────────────────────────────────────────
def largo(v): return np.sqrt((v * v).sum(-1))


def esfera(r, c=(0, 0, 0)): return lambda P: largo(P - np.array(c, F)) - r


def elipsoide(a, b, c, en=(0, 0, 0)):
    s = np.array([a, b, c], F); o = np.array(en, F)
    def f(P):
        q = (P - o) / s; k = largo(q); return (k - 1) * k / np.maximum(largo(q / s), 1e-9) if min(a, b, c) > 0 else k
    return f


def disco(r, h, canto=0.004, en=(0, 0, 0), onda=None):
    """Disco de radio r y alto h (de z = 0 a h) con el canto redondeado. onda(ángulo) suma al radio."""
    o = np.array(en, F)
    def f(P):
        q = P - o; ro = np.hypot(q[..., 0], q[..., 1]); R = r + (onda(np.arctan2(q[..., 1], q[..., 0])) if onda else 0)
        dx = ro - R + canto; dz = np.abs(q[..., 2] - h / 2) - h / 2 + canto
        return np.hypot(np.maximum(dx, 0), np.maximum(dz, 0)) + np.minimum(np.maximum(dx, dz), 0) - canto
    return f


def caja(a, b, c, canto=0.002, en=(0, 0, 0)):
    """Caja de medidas a × b × c con base en z = 0 (centrada en x, y)."""
    s = np.array([a / 2 - canto, b / 2 - canto, c / 2 - canto], F); o = np.array([en[0], en[1], en[2] + c / 2], F)
    def f(P): d = np.abs(P - o) - s; return largo(np.maximum(d, 0)) + np.minimum(d.max(-1), 0) - canto
    return f


def tubo(pts, r):
    """Cápsula gruesa a lo largo de una curva; r puede variar por punto."""
    p = np.asarray(pts, F); r = np.broadcast_to(np.asarray(r, F), len(p))
    def f(P):
        d = np.full(P.shape[:-1], 9, F)
        for i in range(len(p) - 1):
            v = p[i + 1] - p[i]; t = np.clip(((P - p[i]) @ v) / max(float(v @ v), 1e-12), 0, 1)
            np.minimum(d, largo(P - p[i] - t[..., None] * v) - (r[i] * (1 - t) + r[i + 1] * t), out=d)
        return d
    return f


def prisma(contorno, h, canto=0.003):
    """Silueta plana levantada de z = 0 a h, canto redondeado: cortes de carne, rebanadas."""
    c = np.asarray(contorno, F); e = np.roll(c, -1, 0) - c
    def f(P):
        q = P[..., :2]; d = np.full(q.shape[:-1], 9, F); s = np.ones(q.shape[:-1], bool)
        for i in range(len(c)):
            w = q - c[i]; t = np.clip((w @ e[i]) / float(e[i] @ e[i]), 0, 1); d = np.minimum(d, largo(w - t[..., None] * e[i]))
            j = (i + 1) % len(c); arr = (q[..., 1] >= c[i, 1]); aba = (q[..., 1] < c[j, 1]); z = e[i, 0] * w[..., 1] > e[i, 1] * w[..., 0]
            s ^= (arr & aba & z) | (~arr & ~aba & ~z)
        d2 = np.where(s, d, -d) + canto; dz = np.abs(P[..., 2] - h / 2) - h / 2 + canto
        return np.hypot(np.maximum(d2, 0), np.maximum(dz, 0)) + np.minimum(np.maximum(d2, dz), 0) - canto
    return f


def giro(rx=0, ry=0, rz=0):
    a, b, c = (math.radians(q) for q in (rx, ry, rz))
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]); Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return (Z @ Y @ X).astype(F)


def en(f, x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1.0):
    """La misma forma, movida, girada y escalada."""
    R = giro(rx, ry, rz); o = np.array([x, y, z], F); return lambda P: f(((P - o) @ R) / F(s)) * F(s)


def une(*fs): return lambda P: np.minimum.reduce([f(P) for f in fs])
def menos(f, g): return lambda P: np.maximum(f(P), -g(P))
def cruza(f, g): return lambda P: np.maximum(f(P), g(P))
def infla(f, r): return lambda P: f(P) - r


def funde(k, *fs):
    """Unión blanda: las partes se pegan con un radio k (masa, queso, crema)."""
    def f(P):
        d = fs[0](P)
        for g in fs[1:]: e = g(P); h = np.clip(0.5 + 0.5 * (e - d) / k, 0, 1); d = e * (1 - h) + d * h - k * h * (1 - h)
        return d
    return f


def medio(n, d=0.0, inv=False):
    """Todo lo que queda del lado de la normal n, desde la distancia d: para cortar con cuchillo."""
    n = np.asarray(n, F) / np.linalg.norm(n); return lambda P: d - P @ n


def mordida(x, y, hacia, r=0.021, dientes=7, k=0, alto=0.2, hondo=0.0):
    """El hueco de una mordida: boca de radio r con centro en (x, y), que entra viniendo del rumbo `hacia` (grados). La orilla son las huellas de los
    dientes: medias lunas de unos 8 mm, desparejas; por eso no se ve como un sacabocado."""
    g = np.random.default_rng(100 + k); a0 = math.radians(hacia); cs = []
    for i in range(dientes):
        a = a0 + math.radians(-104 + 208 * i / (dientes - 1)) + g.normal(0, 0.05); rr = r * (1.0 + g.normal(0, 0.045)) * (1.05 - 0.10 * abs(i / (dientes - 1) - 0.5) * 2)
        cs.append((x + rr * math.cos(a) * 0.86, y + rr * math.sin(a) * 0.86, r * (0.31 + 0.05 * g.random()) * (1.12 if i in (dientes // 2, dientes // 2 - 1) else 0.94)))
    cs.append((x, y, r * 0.90)); ux, uy = math.cos(a0), math.sin(a0)
    for q in (0.9, 1.8, 2.7): cs.append((x - ux * r * q, y - uy * r * q, r * (0.98 + 0.12 * q)))                       # hacia afuera, todo libre
    def f(P):
        z = P[..., 2]; d = np.full(P.shape[:-1], 9, F); comba = hondo * np.cos(np.clip(z / alto, 0, 1) * PI)
        for cx, cy, cr in cs: np.minimum(d, np.hypot(P[..., 0] - cx + ux * comba, P[..., 1] - cy + uy * comba) - cr, out=d)
        return d + (ruido(P, 420, k) - 0.5) * 0.0016
    return f


# ── De volumen a malla ────────────────────────────────────────────────────────────────────────────────────
def malla_de(f, caja_, paso, det=None, amp=0.0):
    """Superficie de f(P) = 0 como red de cuadros (un vértice por celda). `det(P)` levanta relieve sólo cerca de la piel, hasta `amp` metros."""
    lo, hi = np.asarray(caja_[0], float) - paso * 1.6 - amp, np.asarray(caja_[1], float) + paso * 1.6 + amp
    n = np.maximum(np.ceil((hi - lo) / paso).astype(int) + 1, 4); ej = [(lo[i] + np.arange(n[i]) * paso).astype(F) for i in range(3)]
    V = np.empty(n, F)
    for a in range(0, n[0], 24):                                             # por rebanadas: la memoria es de todos
        G = np.stack(np.meshgrid(ej[0][a:a + 24], ej[1], ej[2], indexing="ij"), -1); v = f(G).astype(F)
        if det is not None:
            m = np.abs(v) < amp + paso * 2.6
            if m.any(): v[m] -= det(G[m]).astype(F)
        V[a:a + 24] = v
    S = V < 0; C = np.zeros(n - 1, bool); T = np.ones(n - 1, bool); ce = [V[i:n[0] - 1 + i, j:n[1] - 1 + j, k:n[2] - 1 + k] for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    for c in ce: C |= c < 0; T &= c < 0
    act = C & ~T; ix = np.argwhere(act); num = np.full(n - 1, -1, np.int64); num[act] = np.arange(len(ix))
    if not len(ix): return np.zeros((0, 3), F), np.zeros((0, 3), np.int64)
    val = np.stack([c[act] for c in ce], 1); esq = np.array([(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)], F); sm = np.zeros((len(ix), 3), F); cu = np.zeros(len(ix), F)
    for a in range(8):
        for b in range(a + 1, 8):
            if np.abs(esq[a] - esq[b]).sum() != 1: continue
            m = (val[:, a] < 0) != (val[:, b] < 0); t = val[m, a] / (val[m, a] - val[m, b]); sm[m] += esq[a] + t[:, None] * (esq[b] - esq[a]); cu[m] += 1
    P = (lo + (ix + sm / cu[:, None]) * paso).astype(F); T3 = []
    for e in range(3):                                                       # un cuadro por cada arista que cruza la piel
        s = [slice(1, -1)] * 3; s[e] = slice(0, -1); s2 = list(s); s2[e] = slice(1, None); A, B = S[tuple(s)], S[tuple(s2)]; q = np.argwhere(A != B); q[:, [i for i in range(3) if i != e]] += 1
        if not len(q): continue
        u, w = [(1, 2), (2, 0), (0, 1)][e]; du, dw = np.zeros(3, int), np.zeros(3, int); du[u] = 1; dw[w] = 1
        v = [num[tuple((q - o).T)] for o in (du + dw, dw, 0 * du, du)]; afuera = A[tuple((q - np.array([0 if i == e else 1 for i in range(3)])).T)]
        c = np.stack(v, 1); c[~afuera] = c[~afuera][:, ::-1]; T3 += [c[:, [0, 1, 2]], c[:, [0, 2, 3]]]
    return P, np.concatenate(T3)


import ctypes  # noqa: E402
_reduce = ctypes.CDLL(_S.lib._name).meshopt_simplifyWithAttributes          # la envoltura de Python declara mal los argumentos: se llama directo
_reduce.restype = ctypes.c_size_t; _reduce.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_float, ctypes.c_uint, ctypes.c_void_p]


def afloja(P, T, tope, attr=None, peso=None, error=0.02, poda=False, fijos=None):
    """Menos triángulos, cuidando la forma (y, si se dan, los atributos de cada vértice). poda: puede desaparecer piezas sueltas muy chicas. fijos: vértices que no se mueven."""
    if len(T) <= tope: return T
    L = np.ascontiguousarray(fijos, np.uint8) if fijos is not None else None
    I = np.ascontiguousarray(T.ravel(), np.uint32); d = np.empty_like(I); Q = np.ascontiguousarray(P, F); A = np.ascontiguousarray(attr if attr is not None else np.zeros((len(P), 1)), F); W = np.ascontiguousarray(peso if peso is not None else [0.0], F)
    k = _reduce(d.ctypes.data, I.ctypes.data, len(I), Q.ctypes.data, len(Q), 12, A.ctypes.data, 4 * A.shape[1], W.ctypes.data, len(W), L.ctypes.data if fijos is not None else None, int(tope) * 3, error, 8 if poda else 0, None); return d[:k].reshape(-1, 3).astype(np.int64)


def limpia(P, T, *otros):
    """Quita los vértices que ya nadie usa."""
    u, inv = np.unique(T, return_inverse=True); return (P[u], inv.reshape(-1, 3), *[o[u] for o in otros])


def gradiente(f, P, e):
    g = np.stack([f(P + np.eye(3, dtype=F)[i] * e) - f(P - np.eye(3, dtype=F)[i] * e) for i in range(3)], -1); return g / np.maximum(largo(g), 1e-12)[..., None]


def normales(P, T):
    a = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); N = np.zeros_like(P, dtype=float)
    for k in range(3): np.add.at(N, T[:, k], a)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-20)


# ── Piel: cómo se ve una superficie ───────────────────────────────────────────────────────────────────────
def rgb(c):
    if isinstance(c, str): return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.asarray(c, float)


def lineal(c): c = np.clip(np.asarray(c, float), 0, 1); return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _dobla(x): x = np.mod(x, 2.0); return np.where(x > 1, 2 - x, x)               # la textura se repite en espejo: sin costuras


def filo(P, T, N, NF, c=0.30):
    """Una orilla delgada (tortilla, pan, lámina) no puede compartir brillo con la cara: donde el triángulo no va con su esquina, la esquina se parte."""
    nf = NF / np.maximum(np.linalg.norm(NF, axis=1, keepdims=True), 1e-12); mal = np.einsum("tkj,tj->tk", N[T], nf) < c
    if not mal.any(): return P, T, N
    t, k = np.nonzero(mal); T = T.copy(); v = T[t, k]; clave, ind, inv = np.unique(np.c_[v, np.round(nf[t] * 2).astype(int)], axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); suma = np.zeros((len(clave), 3)); np.add.at(suma, inv, nf[t] * np.linalg.norm(NF[t], axis=1, keepdims=True) + 1e-15); T[t, k] = len(P) + inv
    return np.concatenate([P, P[v[ind]]]), T, np.concatenate([N, suma / np.maximum(np.linalg.norm(suma, axis=1, keepdims=True), 1e-12)])


class Piel:
    """celda: nombre en atlas.py · uv: 'arriba' (se proyecta desde arriba, una sola vez, centrada), 'caja' (se repite en espejo cada `m` metros, por el lado
    que mejor le quede) o una función (P, N) → (n, 2) de 0 a 1 · tinte: color que multiplica, o función (P, N) → (n, 3) en sRGB · jugo: 0 seco a 1 mojado, o función."""
    def __init__(self, celda, uv="caja", m=0.05, tinte="#ffffff", jugo=0.0, centro=(0, 0), gira=0.0):
        self.celda, self.uv, self.m, self.tinte, self.jugo, self.centro, self.gira = celda, uv, m, tinte, jugo, centro, gira
        if celda not in CELDAS: raise KeyError(f"celda desconocida en el atlas: {celda}")

    def con(self, **q): p = Piel(self.celda, self.uv, self.m, self.tinte, self.jugo, self.centro, self.gira); p.__dict__.update(q); return p

    def viste(self, P, T, N, NF):
        """→ (P, T, N, UV, color lineal, jugo). En 'caja' duplica vértices donde cambia el lado."""
        if self.uv == "caja":
            G = NF / np.maximum(np.linalg.norm(NF, axis=1, keepdims=True), 1e-12); _, w = np.unique(np.round(P * 20000).astype(np.int64), axis=0, return_inverse=True); W = w.ravel()[T]      # el lado se decide con la inclinación promedio de los vecinos: sin brincos de un triángulo a otro
            for _ in range(5):
                M = np.zeros((W.max() + 1, 3))
                for k in range(3): np.add.at(M, W[:, k], G)
                G = M[W].sum(1); G /= np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-12)
            eje = np.argmax(np.abs(G), 1); clave = T * 3 + eje[:, None]; u, inv = np.unique(clave, return_inverse=True); v = u // 3; e = u % 3; P, N, T = P[v], N[v], inv.reshape(-1, 3)
            uv = np.stack([np.where(e == 0, P[:, 1], P[:, 0]), np.where(e == 2, P[:, 1], P[:, 2])], 1) / self.m + 0.37
            if self.gira: c, s = math.cos(math.radians(self.gira)), math.sin(math.radians(self.gira)); uv = uv @ np.array([[c, s], [-s, c]])
            uv = _dobla(uv)
        elif self.uv == "arriba":
            q = (P[:, :2] - np.asarray(self.centro)) / self.m; c, s = math.cos(math.radians(self.gira)), math.sin(math.radians(self.gira)); uv = np.clip(0.5 + q @ np.array([[c, s], [-s, c]]), 0, 1)
        else: uv = np.clip(self.uv(P, N), 0, 1)
        x, y, l = CELDAS[self.celda][:3]; uv = (np.array([x, y]) + MARGEN + uv * (l - 2 * MARGEN)) / LADO
        t = self.tinte(P, N) if callable(self.tinte) else rgb(self.tinte); C = np.broadcast_to(lineal(t), (len(P), 3)).copy()
        j = self.jugo(P, N) if callable(self.jugo) else self.jugo
        return P, T, N, uv, C, np.broadcast_to(np.clip(np.asarray(j, float), 0, 1), (len(P),)).copy()


# ── El plato: junta todo ──────────────────────────────────────────────────────────────────────────────────
class Plato:
    def __init__(self, nombre=""):
        self.nombre, self.partes = nombre, []                               # partes: dict(P, T, N, UV, C, J, mat, liga)

    def _mete(self, P, T, N, uv, C, J, mat="platillo", peso=1.0):
        if len(T): self.partes.append(dict(P=np.asarray(P, float), T=np.asarray(T, np.int64), N=np.asarray(N, float), UV=np.asarray(uv, float), C=np.asarray(C, float), J=np.asarray(J, float), mat=mat, peso=peso))
        return self

    def solido(self, f, caja_, paso, fuera, tris, dentro=None, quita=None, det=None, amp=0.0, error=0.03, det_corte=None):
        """Volumen → malla con dos pieles: la de afuera y la del corte. quita = lista de volúmenes que ya no están (mordidas, tajos)."""
        g = (lambda P: f(P) - det(P)) if det else f
        if not quita:
            P, T = malla_de(f, caja_, paso, det, amp); T = afloja(P, T, tris, error=error); P, T = limpia(P, T); N = gradiente(g, P, paso * 0.7); NF = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
            P, T, N = filo(P, T, N, NF); return self._mete(*fuera.viste(P, T, N, NF))
        q = une(*quita); q2 = (lambda P: q(P) - det_corte(P)) if det_corte else q; h = lambda P: np.maximum(f(P), -q2(P)); P, T = malla_de(h, caja_, paso, (lambda P: np.where(f(P) > -q2(P), det(P), 0)) if det else None, amp)
        if not len(T): return self
        a, b = g(P), -q2(P); orilla = (np.abs(a) < paso * 0.95) & (np.abs(b) < paso * 0.95)          # la arista del corte, bien marcada
        for _ in range(4):
            if not orilla.any(): break
            for w in (g, lambda X: -q2(X)): X = P[orilla]; P[orilla] = X - gradiente(w, X, paso * 0.5) * np.clip(w(X), -paso, paso)[:, None]
        T = afloja(P, T, tris, np.stack([(g(P) > -q2(P)) * 1.0], 1), [0.6], error=error); P, T = limpia(P, T); c = P[T].mean(1); ext = g(c) > -q2(c)
        for m, piel, w, sg in ((ext, fuera, g, 1), (~ext, dentro or fuera, q2, -1)):
            if not m.any(): continue
            Pm, Tm = limpia(P, T[m]); N = gradiente(w, Pm, paso * 0.7) * sg; NF = np.cross(Pm[Tm[:, 1]] - Pm[Tm[:, 0]], Pm[Tm[:, 2]] - Pm[Tm[:, 0]]); Pm, Tm, N = filo(Pm, Tm, N, NF); self._mete(*piel.viste(Pm, Tm, N, NF))
        return self

    def hoja(self, fn, nu, nv, piel, uv=None, doble=True, grosor=0.0, quita=None):
        """Lámina fn(u, v) → (x, y, z), con u, v de 0 a 1 en rejilla. La celda se estira de orilla a orilla. quita = volúmenes que ya no están."""
        U, V = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing="ij"); P = np.stack(np.broadcast_arrays(*fn(U, V)), -1).reshape(-1, 3).astype(float); i, j = np.meshgrid(np.arange(nu), np.arange(nv), indexing="ij"); a = (i * (nv + 1) + j).ravel(); b = a + nv + 1
        T = np.concatenate([np.stack([a, b, b + 1], 1), np.stack([a, b + 1, a + 1], 1)]); ar = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); grosor = abs(grosor)
        if (ar[:, 2].sum() < 0) if abs(ar[:, 2].sum()) > .15 * np.linalg.norm(ar, axis=1).sum() else np.einsum("ij,ij->", ar, P[T].mean(1) - P.mean(0)) < 0: T = T[:, ::-1]      # la cara buena mira hacia arriba (o hacia afuera, si es un tubo)
        N = normales(P, T); nada = np.linalg.norm(N, axis=1) < .5
        if nada.any():                                                       # el centro de una salsa: muchos puntos en el mismo lugar, y alguno sin cara propia (se veía negro)
            _, gr = np.unique(np.round(P * 1e6).astype(np.int64), axis=0, return_inverse=True); gr = gr.ravel(); su = np.stack([np.bincount(gr, N[:, k]) for k in range(3)], 1)[gr]; N[nada] = su[nada] / np.maximum(np.linalg.norm(su[nada], axis=1, keepdims=True), 1e-9)
        q = np.stack([U.ravel(), V.ravel()], 1) if uv is None else uv(U.ravel(), V.ravel())
        if quita: c = P[T].mean(1).astype(F); T = T[une(*quita)(c) > 0]
        if not len(T): return self
        _, _, _, _, C, J = piel.con(uv=lambda P, N: q).viste(P, T, N, None); x, y, l = CELDAS[piel.celda][:3]; uv_ = (np.array([x, y]) + MARGEN + np.clip(q, 0, 1) * (l - 2 * MARGEN)) / LADO; u = np.unique(T); re = np.zeros(len(P), int); re[u] = np.arange(len(u)); T = re[T]
        self._mete(P[u], T, N[u], uv_[u], C[u], J[u])
        if doble: self._mete(P[u] - N[u] * grosor, T[:, ::-1], -N[u], uv_[u], C[u] * 0.94, J[u])
        return self

    def torno(self, perfil, piel, seg=40, uv=None, sy=1.0, onda=None, suave=40, mat="platillo", cuerpo=None):
        """Vajilla: perfil [(radio, z)…] de afuera-abajo hacia arriba y hacia adentro. uv(ángulo 0–1, avance 0–1) opcional."""
        p = np.asarray(perfil, float); d = np.diff(p, axis=0); L = np.hypot(*d.T); s = np.r_[0, np.cumsum(L)] / L.sum(); nt = np.stack([d[:, 1], -d[:, 0]], 1) / np.maximum(L, 1e-9)[:, None]; cs = math.cos(math.radians(suave)); fil = []
        for i in range(len(p)):                                              # donde el perfil quiebra, dos renglones
            a, b = nt[max(i - 1, 0)], nt[min(i, len(nt) - 1)]
            if a @ b > cs: m = a * L[max(i - 1, 0)] + b * L[min(i, len(L) - 1)]; m = m / np.linalg.norm(m); fil.append((p[i], m, s[i], True))
            else: fil += [(p[i], a, s[i], True), (p[i], b, s[i], False)]
        A = np.linspace(0, 2 * PI, seg + 1); P, N, uv0 = [], [], []
        for q, n, t, _ in fil:
            R = q[0] * (1 + (onda(A) if onda else 0)); P.append(np.stack([R * np.cos(A), R * np.sin(A) * sy, np.full(seg + 1, q[1])], 1)); N.append(np.stack([n[0] * np.cos(A), n[0] * np.sin(A) / sy, np.full(seg + 1, n[1])], 1)); uv0.append(np.stack([A / (2 * PI), np.full(seg + 1, t)], 1))
        T = []
        for i in range(len(fil) - 1):
            if fil[i + 1][3] is False: continue
            a = i * (seg + 1) + np.arange(seg); b = a + seg + 1
            if fil[i][0][0] > 1e-6: T.append(np.stack([a, a + 1, b + 1], 1))
            if fil[i + 1][0][0] > 1e-6 or True: T.append(np.stack([a, b + 1, b], 1))
        P, N, uv0, T = np.concatenate(P), np.concatenate(N), np.concatenate(uv0), np.concatenate(T); ar = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1); T = T[ar > 1e-12]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
        mal = (np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]) * N[T].sum(1)).sum(1) < 0; T[mal] = T[mal][:, ::-1]
        if piel is None: return self._mete(P, T, N, np.zeros((len(P), 2)), np.ones((len(P), 3)), np.zeros(len(P)), mat)
        pl = piel if uv is None else piel.con(uv=lambda P_, N_: uv(uv0)); NF = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); r = pl.viste(P, T, N, NF); return self._mete(*r, mat)

    def tira(self, pts, r, piel, lados=7, aplana=1.0, m=0.03, punta=True, torcido=0.0, uv=None):
        """Tubo a lo largo de una curva (r por punto): fideos, tallos, patas. aplana < 1 lo hace cinta."""
        c = np.asarray(pts, float); n = len(c); r = np.broadcast_to(np.asarray(r, float), n); t = np.gradient(c, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-12); b = np.zeros_like(t); ref = np.array([0, 0, 1.0]) if abs(t[0][2]) < 0.9 else np.array([1.0, 0, 0]); b[0] = np.cross(t[0], ref); b[0] /= np.linalg.norm(b[0])
        for i in range(1, n): b[i] = b[i - 1] - (b[i - 1] @ t[i]) * t[i]; b[i] /= max(np.linalg.norm(b[i]), 1e-12)
        w = np.cross(b, t); A = np.linspace(0, 2 * PI, lados + 1); G = np.linspace(0, torcido, n)[:, None]; B, W = b * np.cos(G) + w * np.sin(G), w * np.cos(G) - b * np.sin(G); ca, sa = np.cos(A), np.sin(A) * aplana
        P = (c[:, None] + (B[:, None] * ca[None, :, None] + W[:, None] * sa[None, :, None]) * r[:, None, None]).reshape(-1, 3); N = (B[:, None] * (ca * aplana)[None, :, None] + W[:, None] * np.sin(A)[None, :, None]).reshape(-1, 3); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); k = lados + 1
        i, j = np.meshgrid(np.arange(n - 1), np.arange(lados), indexing="ij"); a = (i * k + j).ravel(); d = a + k; T = np.concatenate([np.stack([a, a + 1, d + 1], 1), np.stack([a, d + 1, d], 1)]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; q = np.stack([np.repeat(s / m, k), np.tile(A / (2 * PI) * max(2 * PI * r.mean() / m, 0.12), n)], 1)
        if uv is not None: q = uv(np.repeat(s / s[-1], k), np.tile(A / (2 * PI), n))                     # uv(avance 0–1, vuelta 0–1): camarones, espárragos
        if punta:
            for i0, sg in ((0, -1), (n - 1, 1)):
                P = np.concatenate([P, [c[i0] + t[i0] * sg * r[i0] * 0.5]]); N = np.concatenate([N, [t[i0] * sg]]); q = np.concatenate([q, [[s[i0] / m, 0.05]]]); v = len(P) - 1; a = i0 * k + np.arange(lados); T = np.concatenate([T, np.stack([np.full(lados, v), a + 1, a] if sg < 0 else [np.full(lados, v), a, a + 1], 1)])
        nf = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); mal = (nf * N[T].sum(1)).sum(1) < 0; T[mal] = T[mal][:, ::-1]
        return self._mete(*piel.con(uv=lambda P_, N_: _dobla(q)).viste(P, T, N, None))

    def pon(self, o, x=0, y=0, z=0, rz=0, rx=0, ry=0, s=1.0, tinte=None):
        """Repite todo lo de otro Plato (una pieza) en otro lugar."""
        R = giro(rx, ry, rz).astype(float); e = np.broadcast_to(np.asarray(s, float), 3); esp = np.prod(e) < 0
        for q in o.partes:
            N = (q["N"] / e) @ R.T; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
            self.partes.append({**q, "P": (q["P"] * e) @ R.T + np.array([x, y, z], float), "N": N, "T": q["T"][:, ::-1] if esp else q["T"], "C": q["C"] * (lineal(rgb(tinte)) if tinte is not None else 1.0)})
        return self

    def muerde(self, quita):
        """Lo que quedó dentro de una mordida ya no está: hierbas, granos y adornos sueltos (lo grueso se muerde en `solido`)."""
        if not quita: return self
        f, sal = une(*quita), []
        for q in self.partes:
            d = f(q["P"][q["T"]].mean(1).astype(F)); chico = np.ptp(q["P"], 0).max() < 0.02
            if chico and (d < 0).mean() > 0.4: continue
            if not chico and (d < 0).any(): q = {**q, "T": q["T"][d >= 0]}
            if len(q["T"]): sal.append(q)
        self.partes = sal; return self

    def tris(self): return sum(len(q["T"]) for q in self.partes)

    def caja(self):
        P = np.concatenate([q["P"] for q in self.partes]); return P.min(0), P.max(0)

    # — sombra propia: cuánto cielo ve cada punto. Es lo que asienta un ingrediente sobre otro —
    def sombra(self, rayos=48, alcance=0.055, fuerza=1.0):
        from embreex import rtcore_scene as rs
        from embreex.mesh_construction import TriangleMesh
        ps = [q for q in self.partes if q["mat"] == "platillo"]; V, I, n = [], [], 0
        for q in ps:
            if np.ptp(q["P"], 0).max() < 0.0045: continue                    # un ajonjolí o un grano de sal no oscurece al pan
            V.append(q["P"]); I.append(q["T"] + n); n += len(q["P"])
        V.append(np.array([[-1, -1, -0.0003], [1, -1, -0.0003], [1, 1, -0.0003], [-1, 1, -0.0003]], float)); I.append(np.array([[0, 1, 2], [0, 2, 3]]) + n)
        V, I = np.concatenate(V), np.concatenate(I); K = 100.0; es = rs.EmbreeScene(); TriangleMesh(es, (V * K).astype(F)[I])
        g = np.random.default_rng(7); u, w = (np.arange(rayos) + 0.5) / rayos, (np.arange(rayos) * 0.61803) % 1; r, a = np.sqrt(u), 2 * PI * w; H = np.stack([r * np.cos(a), r * np.sin(a), np.sqrt(1 - u)], 1)
        for q in ps:
            N = q["N"]; P = q["P"]; t = np.cross(N, np.where(np.abs(N[:, 2:3]) < 0.9, [[0, 0, 1.0]], [[1.0, 0, 0]])); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); b = np.cross(N, t); an = g.random(len(P)) * 2 * PI; t, b = t * np.cos(an)[:, None] + b * np.sin(an)[:, None], b * np.cos(an)[:, None] - t * np.sin(an)[:, None]; s = np.zeros(len(P))
            for k in range(0, rayos, 8):
                h = H[k:k + 8]; D = (t[:, None] * h[None, :, :1] + b[:, None] * h[None, :, 1:2] + N[:, None] * h[None, :, 2:]).reshape(-1, 3); O = np.repeat(P + N * 0.0005, len(h), 0)
                d = es.run((O * K).astype(F), D.astype(F), np.full(len(O), alcance * K, F), query="DISTANCE"); d = np.where(d >= 1e30, alcance, d / K); s += np.clip(1 - d / alcance, 0, 1).reshape(len(P), -1).sum(1)
            ao = np.clip(1 - s / rayos * 1.25 * fuerza, 0, 1) * .76 + .24; c = q["C"]
            q["C"] = c * np.stack([ao ** 0.70, ao ** 0.94, ao ** 1.15], 1)                                      # la sombra entre comida es tibia: rebota su propio color
        return self

    def arreglos(self, mats=("platillo",)):
        """material → (P, N, UV, C, J, T) de todo lo que hay, con triángulos vivos."""
        sal = {}
        for m in {q["mat"] for q in self.partes}:
            ps = [q for q in self.partes if q["mat"] == m]; n = np.cumsum([0] + [len(q["P"]) for q in ps]); sal[m] = tuple(np.concatenate([q[k] for q in ps]) for k in ("P", "N", "UV", "C", "J")) + (np.concatenate([q["T"] + n[i] for i, q in enumerate(ps)]),)
        return sal
