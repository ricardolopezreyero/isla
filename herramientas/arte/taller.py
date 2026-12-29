# RLR · Isla La Encantada — Ricardo López Reyero
# Las herramientas del taller de escultura: con qué se modela y cómo se termina una pieza. No se corre: lo usan las salas
# (salas/*.py, donde vive cada escultura) y esculturas.py (que las talla, las comprime y escribe el índice).
#
#   Masa    barro digital: se le pegan y se le quitan volúmenes que se funden entre sí (animales, figuras, piedra tallada).
#   tubo, torno, hoja, placa, bloque, bola    alambre, torno, lámina, corte y ensamble: aristas limpias con pocos triángulos.
#   Pieza   la mesa de trabajo: junta partes; cada parte puede llevar `ac` (acento: oro, agua, laca…) y `mv` (se mueve).
#
# Todo es z arriba, frente hacia −y, base en z = 0 y en la medida que acomode: al final la pieza se lleva a 1 de alto.
# Cada función de escultura recibe D (el detalle): se llama dos veces, una para verse de cerca y otra para verse de lejos,
# así el alambre de lejos sigue siendo alambre y no un nudo de triángulos.
import math
import zlib
import numpy as np
from scipy import ndimage as nd

_RLR = "Ricardo López Reyero"
PI = math.pi
TRIS = dict(G=11000, M=8500, C=5200)                                             # tope de triángulos de cerca, por talla
PESO = dict(G=84, M=68, C=54)                                                    # y de kilobytes: lo que ya pesaban, en promedio, las primeras
LEJOS = 900                                                                     # y de lejos
# Movimientos (los mismos números que lee el sombreador de capa_arte.js). 15 = quieto.
GIRA, GIRA_AL_REVES, GIRA_LENTO, GIRA_LENTO_AL_REVES, GIRA_VIVO, GIRA_VIVO_AL_REVES = range(6)
VELETA, VELETA_CORTA, VELETA_OTRA = 6, 7, 8                                      # busca el viento, sobre el eje vertical
PENDULO, PENDULO_B, PENDULO_C = 9, 10, 11                                        # cuelga de una altura de 0.90 y se mece de lado a lado
JUNCO, JUNCO_B = 12, 13                                                          # flexiona desde la base
QUIETO = 15


# ── Geometría de mano ─────────────────────────────────────
def vec(*a):
    return np.array(a, np.float64)


def unitario(v):
    v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def gira(x=0, y=0, z=0):
    """Matriz de giro en grados, primero x, luego y, luego z (los puntos van en renglones: p @ gira(…).T)."""
    a, b, c = (math.radians(q) for q in (x, y, z))
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Z @ Y @ X


def hacia(d, arriba=(0, 0, 1)):
    """Giro que lleva el eje z a la dirección d, con el eje y lo más cerca posible de `arriba`."""
    z = unitario(d); y = np.asarray(arriba, float) - np.dot(arriba, z) * z
    if np.linalg.norm(y) < 1e-6: y = np.cross(z, (1, 0, 0)) if abs(z[0]) < 0.9 else np.cross(z, (0, 1, 0))
    y = unitario(y); return np.stack([np.cross(y, z), y, z], 1)


def curva(puntos, n=60, cerrada=False):
    """Curva suave (Catmull-Rom) que pasa por los puntos."""
    p = np.asarray(puntos, float); m = len(p); t = np.linspace(0, m if cerrada else m - 1, n, endpoint=not cerrada)
    i = np.minimum(t.astype(int), m - 1 if cerrada else m - 2); u = (t - i)[:, None]
    toma = (lambda k: p[k % m]) if cerrada else (lambda k: np.where((k < 0)[:, None], 2 * p[0] - p[1], np.where((k >= m)[:, None], 2 * p[-1] - p[-2], p[np.clip(k, 0, m - 1)])))
    a, b, c, d = (toma(i + k) for k in (-1, 0, 1, 2))
    return 0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)


def reparte(n, desde=0.0, hasta=1.0):
    return np.linspace(desde, hasta, n)


def esfera_fibo(n):
    """n direcciones bien repartidas sobre una esfera."""
    i = np.arange(n) + 0.5; f = np.arccos(1 - 2 * i / n); a = PI * (1 + 5 ** 0.5) * i
    return np.stack([np.cos(a) * np.sin(f), np.sin(a) * np.sin(f), np.cos(f)], -1)


# ── Mallas ────────────────────────────────────────────────
def _tiras(nu, nv, cierra_u=False, cierra_v=False, base=0):
    """Dos triángulos por cuadro de una rejilla nu × nv."""
    i, j = np.meshgrid(np.arange(nu if cierra_u else nu - 1), np.arange(nv if cierra_v else nv - 1), indexing="ij"); i, j = i.ravel(), j.ravel(); i2, j2 = (i + 1) % nu, (j + 1) % nv
    a, b, c, d = i * nv + j, i2 * nv + j, i2 * nv + j2, i * nv + j2
    return np.concatenate([np.stack([a, b, c], -1), np.stack([a, c, d], -1)]) + base


def marcos(c, cerrada=False, arriba=None):
    """Tangente, normal y binormal que no se tuercen a lo largo de una curva. Con `arriba`, la normal sigue ese rumbo."""
    t = unitario(np.roll(c, -1, 0) - np.roll(c, 1, 0)) if cerrada else unitario(np.gradient(c, axis=0)); n = np.zeros_like(t)
    if arriba is not None:
        a = np.broadcast_to(np.asarray(arriba, float), t.shape); n = unitario(a - (a * t).sum(1, keepdims=True) * t); return t, n, np.cross(t, n)
    n[0] = unitario(np.cross(t[0], (0, 0, 1) if abs(t[0][2]) < 0.9 else (1, 0, 0)))
    for i in range(1, len(c)): n[i] = unitario(n[i - 1] - (n[i - 1] @ t[i]) * t[i])
    if cerrada:                                                                 # reparte la torcedura que sobra al cerrar
        b0 = np.cross(t[0], n[0]); fin = unitario(n[-1] - (n[-1] @ t[0]) * t[0]); a = math.atan2(fin @ b0, fin @ n[0]) * np.linspace(0, 1, len(c))[:, None]
        n = n * np.cos(a) - np.cross(t, n) * np.sin(a)
    return t, n, np.cross(t, n)


class Malla(tuple):
    """(vértices, triángulos), y hasta cuántos grados entre caras se ven como curva: un tubo de cinco lados también se ve redondo."""
    def __new__(cls, v, f, liso=38): s = super().__new__(cls, (v, f)); s.liso = liso; return s


def _redondo(lados):
    return max(38, min(100, 400 / lados))


def tubo(c, r, lados=8, cerrada=False, seccion=None, arriba=None, giro=None, punta=True, relieve=None):
    """Barre una sección (círculo, o la lista de puntos 2D que se dé) por la curva c con radio r (número o uno por punto).
    relieve(t, ángulo) → factor del radio: escamas, granos, estrías que siguen a la pieza por donde vaya."""
    c = np.asarray(c, float); r = np.broadcast_to(np.asarray(r, float), len(c)).copy(); t, n, b = marcos(c, cerrada, arriba)
    a = np.arange(lados) / lados * 2 * PI; s = np.stack([np.cos(a), np.sin(a)], -1) if seccion is None else np.asarray(seccion, float); k = len(s)
    if not cerrada and punta and seccion is None:                               # remate redondo
        c = np.concatenate([[c[0] - t[0] * r[0] * 0.7], c, [c[-1] + t[-1] * r[-1] * 0.7]]); r = np.r_[r[0] * 0.62, r, r[-1] * 0.62]; t, n, b = (np.concatenate([x[:1], x, x[-1:]]) for x in (t, n, b))
    if giro is not None:
        g = np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(np.atleast_1d(giro))), np.atleast_1d(giro))[:, None] if np.ndim(giro) else np.linspace(0, giro, len(c))[:, None]
        n, b = n * np.cos(g) + b * np.sin(g), b * np.cos(g) - n * np.sin(g)
    R = r[:, None, None] * (1 if relieve is None else np.asarray(relieve(np.linspace(0, 1, len(c))[:, None], np.arctan2(s[None, :, 1], s[None, :, 0])))[..., None]); v = (c[:, None] + (n[:, None] * s[None, :, :1] + b[:, None] * s[None, :, 1:]) * R).reshape(-1, 3); f = _tiras(len(c), k, cerrada, True)[:, ::-1]
    if not cerrada:
        m = len(v); v = np.concatenate([v, [c[0] + (s.mean(0)[0] * n[0] + s.mean(0)[1] * b[0]) * r[0], c[-1] + (s.mean(0)[0] * n[-1] + s.mean(0)[1] * b[-1]) * r[-1]]]); j = np.arange(k); q = (len(c) - 1) * k
        f = np.concatenate([f, np.stack([np.full(k, m), (j + 1) % k, j], -1), np.stack([np.full(k, m + 1), q + j, q + (j + 1) % k], -1)])
    return Malla(v, f, _redondo(k) if seccion is None or k > 5 else 38)


def torno(perfil, lados=36, onda=None):
    """Pieza torneada: perfil = [(radio, altura)…] de abajo hacia arriba por fuera (y, si es vasija, de regreso por dentro)."""
    p = np.asarray(perfil, float); a = np.arange(lados) / lados * 2 * PI; R = np.repeat(p[:, :1], lados, 1); Z = np.repeat(p[:, 1:], lados, 1)
    if onda is not None: R, Z = onda(R, Z, a[None, :])
    v = np.stack([R * np.cos(a), R * np.sin(a), Z], -1).reshape(-1, 3); f = _tiras(len(p), lados, False, True)[:, ::-1]; n = len(v); j = np.arange(lados); q = (len(p) - 1) * lados
    v = np.concatenate([v, [[0, 0, p[0, 1]], [0, 0, p[-1, 1]]]]); return Malla(v, np.concatenate([f, np.stack([np.full(lados, n), (j + 1) % lados, j], -1), np.stack([np.full(lados, n + 1), q + j, q + (j + 1) % lados], -1)]), _redondo(lados))


def hoja(fn, nu, nv, grosor=0.01, cierra_u=False, cierra_v=False, u=(0, 1), v=(0, 1)):
    """Lámina con grosor de una superficie fn(u, v) → (x, y, z). El grosor puede ser otra función de (u, v)."""
    U, V = np.meshgrid(np.linspace(*u, nu, endpoint=not cierra_u), np.linspace(*v, nv, endpoint=not cierra_v), indexing="ij"); f3 = lambda a, b: np.stack(np.broadcast_arrays(*fn(a, b), a)[:3], -1).astype(float); P = f3(U, V); e = 1e-4
    N = np.cross(f3(U + e, V) - f3(U - e, V), f3(U, V + e) - f3(U, V - e)); L = np.linalg.norm(N, axis=-1, keepdims=True); N = np.where(L > 1e-14, N / (L + 1e-30), 0)
    malo = L[..., 0] <= 1e-14
    if malo.any(): i = nd.distance_transform_edt(malo, return_distances=False, return_indices=True); N = N[i[0], i[1]]      # en un polo se toma la normal del vecino
    g = np.broadcast_to(grosor(U, V) if callable(grosor) else grosor, U.shape)[..., None] / 2; a, b = (P + N * g).reshape(-1, 3), (P - N * g).reshape(-1, 3); n = len(a)
    f = _tiras(nu, nv, cierra_u, cierra_v); caras = [f, f[:, ::-1] + n]; I = np.arange(nu * nv).reshape(nu, nv)
    def canto(l, cierra): m = np.r_[l, l[:1]] if cierra else l; x, y = m[:-1], m[1:]; caras.append(np.stack([x, x + n, y + n], -1)); caras.append(np.stack([x, y + n, y], -1))
    if not cierra_v: canto(I[:, 0], cierra_u); canto(I[::-1, -1], cierra_u)
    if not cierra_u: canto(I[0, ::-1], cierra_v); canto(I[-1, :], cierra_v)
    return np.concatenate([a, b]), np.concatenate(caras)


def _orejas(p):
    """Triángulos de un polígono simple antihorario."""
    i = list(range(len(p))); sal = []; cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); vueltas = 0
    while len(i) > 3 and vueltas < 2 * len(p):
        n = len(i); hecho = False
        for k in range(n):
            a, b, c = i[k - 1], i[k], i[(k + 1) % n]
            if cr(p[a], p[b], p[c]) <= 1e-14: continue
            q = p[[j for j in i if j not in (a, b, c)]]
            d = [(p[y][0] - p[x][0]) * (q[:, 1] - p[x][1]) - (p[y][1] - p[x][1]) * (q[:, 0] - p[x][0]) for x, y in ((a, b), (b, c), (c, a))]
            if len(q) and np.any((d[0] >= 0) & (d[1] >= 0) & (d[2] >= 0)): continue
            sal.append((a, b, c)); i.pop(k); hecho = True; break
        if not hecho: i.pop(0); vueltas += 1
    return np.array(sal + [tuple(i)])


def placa(poligono, grosor, bisel=0.0):
    """Silueta cortada en placa, acostada en el plano xy con z de 0 a grosor, con el canto matado."""
    p = np.asarray(poligono, float); area = (p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum()
    if area < 0: p = p[::-1]
    a, b = unitario(p - np.roll(p, 1, 0)), unitario(np.roll(p, -1, 0) - p); na, nb = np.stack([-a[:, 1], a[:, 0]], -1), np.stack([-b[:, 1], b[:, 0]], -1); m = na + nb; m = m / np.maximum((m * na).sum(1, keepdims=True), 0.5)
    chica = p + m * bisel; pisos = [(chica, 0), (p, bisel), (p, grosor - bisel), (chica, grosor)] if bisel else [(p, 0), (p, grosor)]; n = len(p); t = _orejas(p)
    v = np.concatenate([np.c_[q, np.full(n, z)] for q, z in pisos]); return Malla(v, np.concatenate([t[:, ::-1], t + n * (len(pisos) - 1), _tiras(len(pisos), n, False, True)[:, ::-1]]), 55 if bisel else 38)


def bloque(x, y, z, bisel=0.02):
    """Caja de medidas x, y, z centrada en el origen, con todas las aristas matadas."""
    h = np.array([x, y, z]) / 2; b = min(bisel, h.min() * 0.9); v, idx = [], {}
    for s in np.ndindex(2, 2, 2):
        g = np.array(s) * 2 - 1
        for e in range(3): q = h - b; q[e] = h[e]; idx[(*s, e)] = len(v); v.append(g * q)
    f = []
    for e in range(3):                                                          # seis caras, doce cantos y ocho esquinas
        a, c = (e + 1) % 3, (e + 2) % 3
        for s in (0, 1):
            k = lambda i, j: idx[(*[{e: s, a: i, c: j}[q] for q in range(3)], e)]; f += [(k(0, 0), k(1, 0), k(1, 1)), (k(0, 0), k(1, 1), k(0, 1))]
        for i, j in np.ndindex(2, 2):
            k = lambda w, cara: idx[(*[{e: w, a: i, c: j}[q] for q in range(3)], cara)]; f += [(k(0, a), k(1, a), k(1, c)), (k(0, a), k(1, c), k(0, c))]
    f += [tuple(idx[(*s, e)] for e in range(3)) for s in np.ndindex(2, 2, 2)]
    v, f = np.array(v), np.array(f); T = v[f]; mal = np.einsum("ij,ij->i", np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), T.mean(1)) < 0; f[mal] = f[mal][:, ::-1]; return Malla(v, f, 100)


def bola(r=1.0, lados=14, achata=1.0):
    lados = max(5, lados); n = max(3, (lados + 1) // 2); a = np.linspace(-PI / 2, PI / 2, n + 1)[1:-1]; m = torno(np.r_[[[1e-4, -r * achata]], np.stack([r * np.cos(a), r * achata * np.sin(a)], -1), [[1e-4, r * achata]]], lados); m.liso = 180; return m


def junta(*mallas):
    v, f, n = [], [], 0
    for a, b in mallas: v.append(a); f.append(b + n); n += len(a)
    return Malla(np.concatenate(v), np.concatenate(f), max(getattr(m, "liso", 38) for m in mallas))


def lleva(malla, en=(0, 0, 0), giro=None, esc=1.0):
    """Escala, gira y mueve una malla."""
    v, f = malla; v = v * np.asarray(esc, float)
    if giro is not None: v = v @ np.asarray(giro).T
    return Malla(v + np.asarray(en, float), f[:, ::-1] if np.prod(np.broadcast_to(esc, 3)) < 0 else f, getattr(malla, "liso", 38))


# ── Barro digital ─────────────────────────────────────────
def une(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * 0.25


class Masa:
    """Volumen por distancias. Cada volumen que se pega sólo toca su rincón de la rejilla: cien detalles cuestan poco."""

    def __init__(s, x, y, z, res=130):
        s.h = max(x[1] - x[0], y[1] - y[0], z[1] - z[0]) / res; s.ejes = [np.arange(a, b + s.h, s.h, dtype=np.float32) for a, b in (x, y, z)]; s.o = np.array([x[0], y[0], z[0]], float); s.d = np.full([len(e) for e in s.ejes], 0.5, np.float32)

    def _rincon(s, lo, hi, m):
        k = [slice(max(0, int((a - m - e[0]) / s.h)), max(1, min(len(e), int((b + m - e[0]) / s.h) + 2))) for a, b, e in zip(lo, hi, s.ejes)]
        return tuple(k), np.meshgrid(*[e[q] for e, q in zip(s.ejes, k)], indexing="ij")

    def _con(s, fn, lo, hi, k, modo):
        q, P = s._rincon(np.minimum(lo, hi), np.maximum(lo, hi), k + 4 * s.h)
        if not s.d[q].size: return s
        b = fn(*P).astype(np.float32); a = s.d[q]; s.d[q] = une(a, b, k) if modo == "pon" else -une(-a, b, k); return s

    # volúmenes: todos aceptan k (qué tanto se funde con lo que ya hay) y quita=True para tallar
    def elipse(s, c, r, giro=None, k=0.02, quita=False):
        c, r = np.asarray(c, float), np.broadcast_to(np.asarray(r, float), 3); G = np.eye(3) if giro is None else np.asarray(giro); R = np.sqrt(((G * r) ** 2).sum(1))
        def f(X, Y, Z):
            p = [X - c[0], Y - c[1], Z - c[2]]; l = [(G[0, i] * p[0] + G[1, i] * p[1] + G[2, i] * p[2]) for i in range(3)]; a = np.sqrt(sum((l[i] / r[i]) ** 2 for i in range(3))) + 1e-6; b = np.sqrt(sum((l[i] / r[i] ** 2) ** 2 for i in range(3))) + 1e-6; return a * (a - 1) / b
        return s._con(f, c - R, c + R, k, "quita" if quita else "pon")

    def hueso(s, a, b, ra, rb=None, k=0.02, quita=False):
        """Cápsula de dos radios entre a y b."""
        a, b = np.asarray(a, float), np.asarray(b, float); rb = ra if rb is None else rb; d = b - a; L = d @ d + 1e-12; m = max(ra, rb)
        def f(X, Y, Z): t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1] + (Z - a[2]) * d[2]) / L, 0, 1); return np.sqrt((X - a[0] - t * d[0]) ** 2 + (Y - a[1] - t * d[1]) ** 2 + (Z - a[2] - t * d[2]) ** 2) - (ra + (rb - ra) * t)
        return s._con(f, np.minimum(a, b) - m, np.maximum(a, b) + m, k, "quita" if quita else "pon")

    def cuerda(s, pts, r, k=0.02, quita=False, entre=0.0):
        """Tubo de radio variable por una línea de puntos (se arma aparte y luego se funde de una vez)."""
        pts = np.asarray(pts, float); r = np.broadcast_to(np.asarray(r, float), len(pts)); m = r.max(); q, (X, Y, Z) = s._rincon(pts.min(0) - m, pts.max(0) + m, k + 4 * s.h); b = np.full(X.shape, 0.5, np.float32); otro = Masa.__new__(Masa); otro.h, otro.d = s.h, b
        otro.ejes = [e[w] for e, w in zip(s.ejes, q)]
        for i in range(len(pts) - 1): otro.hueso(pts[i], pts[i + 1], r[i], r[i + 1], k=entre)
        a = s.d[q]; s.d[q] = -une(-a, b, k) if quita else une(a, b, k); return s

    def caja(s, c, medio, giro=None, redondo=0.01, k=0.02, quita=False):
        c, m = np.asarray(c, float), np.asarray(medio, float); G = np.eye(3) if giro is None else np.asarray(giro); R = (np.abs(G) * m).sum(1) + redondo
        def f(X, Y, Z):
            p = [X - c[0], Y - c[1], Z - c[2]]; q = [np.abs(G[0, i] * p[0] + G[1, i] * p[1] + G[2, i] * p[2]) - m[i] + redondo for i in range(3)]; return np.sqrt(sum(np.maximum(x, 0) ** 2 for x in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - redondo
        return s._con(f, c - R, c + R, k, "quita" if quita else "pon")

    def forma(s, fn, lo, hi, k=0.02, quita=False):
        """Cualquier distancia propia fn(X, Y, Z), dentro de la caja lo–hi."""
        return s._con(fn, np.asarray(lo, float), np.asarray(hi, float), k, "quita" if quita else "pon")

    def graba(s, fn, hondo=6):
        """Relieve: suma fn(X, Y, Z) cerca de la superficie."""
        X, Y, Z = np.meshgrid(*s.ejes, indexing="ij", sparse=True); s.d = s.d + np.where(np.abs(s.d) < hondo * s.h, fn(X, Y, Z), 0).astype(np.float32); return s

    def piso(s, z=0.0):
        s.d = np.maximum(s.d, (z + s.h * 0.5 - s.ejes[2])[None, None, :]); return s

    def malla(s, tris, alisa=0.7):
        from skimage.measure import marching_cubes
        import fast_simplification as fs
        d = nd.gaussian_filter(np.pad(s.d, 2, constant_values=0.3), alisa); lab, n = nd.label(d < 0)
        if n > 1: t = np.bincount(lab.ravel())[1:]; d = np.where(np.isin(lab, 1 + np.nonzero(t < t.max() * 0.002)[0]), 0.02, d)       # migajas fuera
        v, f, _, _ = marching_cubes(d, 0.0); T = v[f]
        if np.einsum("ij,ij->", T[:, 0], np.cross(T[:, 1], T[:, 2])) < 0: f = f[:, ::-1]
        if len(f) > tris: v, f = fs.simplify(v.astype(np.float32), f.astype(np.int32), 1 - tris / len(f), agg=5)
        return (v - 2) * s.h + s.o, f


# ── La mesa de trabajo ────────────────────────────────────
class Pieza:
    """D en las salas: q es la finura (1 = toda; ≈ 0.3 de lejos)."""

    def __init__(s, nombre, q=1.0, cerca=True):
        s.q, s.cerca, s.partes = q, cerca, []; s.r = np.random.default_rng(zlib.crc32(nombre.encode()))        # el azar de una pieza depende sólo de su nombre

    def n(s, cuantos, minimo=3):
        """Cuántos lados o tramos usar, según de qué tan lejos se verá."""
        return max(minimo, int(round(cuantos * s.q)))

    def masa(s, x, y, z, res=130): return Masa(x, y, z, res if s.cerca else int(res * 0.5))

    def pon(s, malla, en=(0, 0, 0), giro=None, esc=1.0, ac=0.0, mv=QUIETO, liso=None):
        """liso: hasta cuántos grados entre dos caras se ven como una sola curva (180 = todo suave, 0 = facetado)."""
        v, f = lleva(malla, en, giro, esc); T = v[f] - v.mean(0)
        if np.einsum("ij,ij->", T[:, 0], np.cross(T[:, 1], T[:, 2])) < 0: f = f[:, ::-1]        # todas son cerradas: si su volumen sale negativo, está al revés
        s.partes.append((v, f, ac, mv, liso or getattr(malla, "liso", 38))); return s

    def talla(s, masa, tris, ac=0.0, mv=QUIETO, alisa=0.7):
        return s.pon(masa.malla(int(tris * min(1, s.q * 1.05)) if s.cerca else max(260, int(tris * 0.085)), alisa if s.cerca else 0.5), ac=ac, mv=mv, liso=180)


# ── Terminado: normales, sombra de los huecos, canto gastado y grosor ──
def _normales(v, f, liso):
    """Parte los vértices donde hay arista viva. → posiciones, normales, caras"""
    T = v[f]; nc = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); area = np.linalg.norm(nc, axis=1); buenas = area > 1e-13; f, nc, area = f[buenas], nc[buenas], area[buenas]; nu = nc / area[:, None]; esq = f.ravel(); cara = np.repeat(np.arange(len(f)), 3)
    if liso >= 180: N = np.zeros_like(v); np.add.at(N, esq, nc[cara]); Nc = N[esq]
    else:
        o = np.argsort(esq, kind="stable"); cu = np.bincount(esq, minlength=len(v)); ini = np.r_[0, np.cumsum(cu)[:-1]]; g = cu[esq]; a = np.repeat(np.arange(len(esq)), g); b = o[np.arange(g.sum()) - np.repeat(np.cumsum(g) - g, g) + np.repeat(ini[esq], g)]
        junto = (nu[cara[a]] * nu[cara[b]]).sum(1) > math.cos(math.radians(liso)); Nc = np.zeros((len(esq), 3)); np.add.at(Nc, a[junto], nc[cara[b[junto]]])
    Nc = unitario(Nc); clave = np.c_[esq, np.round(Nc * 50).astype(int)]; _, i, inv = np.unique(clave, axis=0, return_index=True, return_inverse=True); return v[esq[i]], Nc[i], inv.reshape(-1, 3), esq[i], f


def _canto(v, f, N, de, fv):
    """Qué tan salido está cada punto respecto a sus vecinos, comparado con lo normal de su parte: 0.5 parejo, 1 filo."""
    a = np.concatenate([fv[:, [0, 1]], fv[:, [1, 2]], fv[:, [2, 0]]]); a = np.concatenate([a, a[:, ::-1]]); s, c = np.zeros((len(v), 3)), np.zeros(len(v)); np.add.at(s, a[:, 0], unitario(v[a[:, 0]] - v[a[:, 1]])); np.add.at(c, a[:, 0], 1); s /= np.maximum(c, 1)[:, None]
    q = (s[de] * N).sum(1); return np.clip(0.5 + (q - np.median(q)) * 1.1, 0, 1)


def _trazador(v, f):
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    s = rs.EmbreeScene(); TriangleMesh(s, v.astype(np.float32), f.astype(np.int32)); return lambda o, d, L: np.where((r := s.run(o.astype(np.float32), d.astype(np.float32), dists=np.full(len(o), L, np.float32), query="INTERSECT", output=1))["primID"] >= 0, r["tfar"], L)


def termina(P):
    """Junta las partes de una Pieza → (posición, normal, caras, color) a 1 de alto. Color: hueco, canto, grosor y movimiento·acento."""
    V, N, F, K, n = [], [], [], [], 0; piso = min(v[:, 2].min() for v, *_ in P.partes); alto = max(v[:, 2].max() for v, *_ in P.partes) - piso
    for v, f, ac, mv, liso in P.partes:
        v = (v - [0, 0, piso]) / alto; p, nn, ff, de, fv = _normales(v, f, liso); V.append(p); N.append(nn); F.append(ff + n); n += len(p)
        K.append(np.stack([np.ones(len(p)), _canto(v, f, nn, de, fv), np.ones(len(p)), np.full(len(p), (mv * 16 + 15 - round(15 * ac)) / 255)], -1))
    V, N, F, K = (np.concatenate(x) for x in (V, N, F, K)); suelo = np.array([[-3, -3, -2e-3], [3, -3, -2e-3], [3, 3, -2e-3], [-3, 3, -2e-3]], float); tira = _trazador(np.concatenate([V, suelo]), np.concatenate([F, np.array([[0, 1, 2], [0, 2, 3]]) + len(V)]))
    m = 40; d = esfera_fibo(m); L = 0.38; o = np.repeat(V + N * 2.5e-3, m, 0); r = unitario(np.repeat(N, m, 0) * 1.02 + np.tile(d, (len(V), 1))); K[:, 0] = np.clip(1 - (1 - tira(o, r, L) / L).reshape(-1, m).mean(1) * 1.10, 0, 1)
    K[:, 2] = np.clip(np.mean([tira(V - N * 2e-3, unitario(-N + np.array(j) * 0.35), 0.24) for j in ((0, 0, 0), (1, 0, 0.3), (-0.5, 0.8, 0), (-0.4, -0.8, -0.3))], 0) / 0.23, 0, 1)
    return V.astype(np.float32), N.astype(np.float32), F.astype(np.uint32), np.clip(K, 0, 1)


def esculpe(e, q=1.0):
    """Una ficha del catálogo → sus dos mallas, la de cerca y la de lejos. Si pesa de más, se repite con menos lados hasta que quepa."""
    import fast_simplification as fs
    def modela(q, cerca, tope):
        for _ in range(7):
            D = Pieza(e["id"], q, cerca); e["f"](D); total = sum(len(p[1]) for p in D.partes)
            if total <= tope: break
            q *= max(0.72, min(0.96, math.sqrt(tope / total)))
        return D, total
    D, total = modela(q, True, TRIS[e["talla"]]); L, tl = modela(0.3, False, LEJOS * 1.5)
    if total > TRIS[e["talla"]]: raise ValueError(f"{total} triángulos; el tope es {TRIS[e['talla']]}")
    if tl > LEJOS: L.partes = [(*(fs.simplify(v.astype(np.float32), f.astype(np.int32), 1 - LEJOS / tl, agg=6) if len(f) > 60 else (v, f)), a, mv, l) for v, f, a, mv, l in L.partes]
    return [termina(D), termina(L)]
