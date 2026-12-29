# RLR · Isla La Encantada — Ricardo López Reyero
# El taller de escultura: cada pieza es un volumen continuo (campo de distancias) que se talla, se adelgaza y se guarda en
# web/mundo/modelos/arte/<id>.glb con dos mallas (cerca y lejos). Por vértice lleva en COLOR_0 lo que hace creíble a la
# materia: R sombra de los huecos · G canto gastado · B grosor (para ónix, alabastro y vidrio) · A qué se mueve y qué lleva acento (ver taller.py).
# Aquí están las 113 primeras (familias de una misma forma). Las que siguen son una por una y viven en salas/; las herramientas, en taller.py.
#   python herramientas/arte/esculturas.py [id… | sala… | nuevas]    (numpy, scipy, scikit-image, fast-simplification, embreex)
import json
import math
import pathlib
import struct
import sys
import time
import traceback
import zlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1] / "estudio"), str(pathlib.Path(__file__).resolve().parent)]
import glb  # noqa: E402
import salas  # noqa: E402
import taller  # noqa: E402

_RLR = "Ricardo López Reyero"
WEB = pathlib.Path(__file__).resolve().parents[2] / "web/mundo"
SAL = WEB / "modelos/arte"
RES = 150
PI = math.pi


class Bloque:
    """La piedra en bruto: una rejilla sobre la caja (x0,x1,y0,y1,z0,z1); la base de la pieza queda en z = 0."""

    def __init__(s, x, y, z, res=RES):
        s.caja = (*x, *y, *z); m = max(x[1] - x[0], y[1] - y[0], z[1] - z[0]); s.h = m / res
        ej = [np.arange(a, b + s.h, s.h, dtype=np.float32) for a, b in (x, y, z)]
        s.n = tuple(len(e) for e in ej); s.X, s.Y, s.Z = np.meshgrid(*ej, indexing="ij"); s.o = np.float32([x[0], y[0], z[0]])

    def pts(s):
        return np.stack([s.X, s.Y, s.Z], -1).reshape(-1, 3)

    def fino(s, f):
        """Evalúa f(puntos) en una rejilla de cada 3 y sólo repite en fino cerca de la superficie (≈ 8 veces menos trabajo)."""
        g = np.stack([s.X[::3, ::3, ::3], s.Y[::3, ::3, ::3], s.Z[::3, ::3, ::3]], -1); d = f(g.reshape(-1, 3)).reshape(g.shape[:3])
        d = nd.map_coordinates(d, np.meshgrid(*[np.arange(n, dtype=np.float32) / 3 for n in s.n], indexing="ij"), order=1, mode="nearest").astype(np.float32)
        m = np.abs(d) < 6 * s.h; d[m] = f(np.stack([s.X[m], s.Y[m], s.Z[m]], -1)); return d

    def tubo(s, c, r, k=6, suave=0.02):
        """Tubo de radio variable por una curva muestreada (N×3)."""
        r = np.broadcast_to(np.asarray(r, np.float32), len(c)); arbol = cKDTree(c)

        def f(p):
            d, i = arbol.query(p, k=k); v = (d - r[i]).astype(np.float32); m = v.min(1, keepdims=True)
            return (m[:, 0] - suave * np.log(np.exp(-(v - m) / suave).mean(1) * k) * 0.5) if suave else m[:, 0]
        return s.fino(f)

    def lamina(s, p, g):
        """Lámina de grosor g (N) por una nube densa de puntos de superficie."""
        g = np.broadcast_to(np.asarray(g, np.float32), len(p)); arbol = cKDTree(p)

        def f(q):
            d, i = arbol.query(q, k=1); return (d - g[i]).astype(np.float32)
        return s.fino(f)

    def ruido(s, celda, r, oct=3):
        sal = np.zeros(s.n, np.float32); a = 1.0
        for _ in range(oct):
            g = r.random([max(3, int(n * s.h / celda) + 4) for n in s.n]).astype(np.float32) - 0.5
            ej = [np.arange(n) * s.h / celda + 1 for n in s.n]
            sal += a * nd.map_coordinates(g, np.meshgrid(*ej, indexing="ij"), order=1, mode="nearest") if celda < s.h * 5 else a * nd.zoom(g, [n / m for n, m in zip(s.n, g.shape)], order=3)[:s.n[0], :s.n[1], :s.n[2]]
            a *= 0.5; celda /= 2
        return sal


def une(a, b, k=0.06):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)


def quita(a, b, k=0.04):
    return -une(-a, b, k)


def cruza(a, b, k=0.02):
    return -une(-a, -b, k)


def elip(B, c, r, giro=(0, 0, 0)):
    x, y, z = B.X - c[0], B.Y - c[1], B.Z - c[2]
    for eje, a in enumerate(giro):
        if a:
            u, v = math.cos(a), math.sin(a)
            if eje == 0: y, z = y * u + z * v, -y * v + z * u
            elif eje == 1: x, z = x * u - z * v, x * v + z * u
            else: x, y = x * u + y * v, -x * v + y * u
    q = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2) + 1e-6; g = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2) + 1e-6
    return (q * (q - 1) / g).astype(np.float32)


def curva(f, n=1600, a=0.0, b=1.0):
    t = np.linspace(a, b, n); return np.stack(np.broadcast_arrays(*f(t)), -1).astype(np.float32), t


def base_disco(B, r=0.16, alto=0.035):
    return np.maximum(np.hypot(B.X, B.Y) - r, np.abs(B.Z - alto / 2) - alto / 2)


# ── Formas (todas miden ≈ 1 de alto) ──────────────────────
def nudo(r, p=2, q=3, g=0.075, plano=1.0):
    c, t = curva(lambda t: ((0.27 + 0.125 * np.cos(q * t)) * np.cos(p * t), 0.125 * 1.25 * np.sin(q * t) * plano, 0.5 + (0.27 + 0.125 * np.cos(q * t)) * np.sin(p * t)), 2400, 0, 2 * PI)
    B = Bloque((-0.52, 0.52), (-0.28, 0.28), (0, 1.0)); return B, B.tubo(c, g * (1 + 0.28 * np.sin(q * t + 1)), 8, 0.012)


def moebius(r, vueltas=1, ancho=0.17, g=0.022):
    u, v = np.meshgrid(np.linspace(0, 2 * PI, 900), np.linspace(-1, 1, 80)); k = vueltas * u / 2; R = 0.31 + ancho * v * np.cos(k)
    p = np.stack([R * np.cos(u), ancho * v * np.sin(k), 0.5 + R * np.sin(u)], -1).reshape(-1, 3); B = Bloque((-0.52, 0.52), (-0.24, 0.24), (0, 1.0)); return B, B.lamina(p.astype(np.float32), g * (1.15 - 0.35 * np.abs(v.ravel()) ** 6))


def ola(r, rizo=1.0, capas=3):
    """La cresta sube por la izquierda, dobla arriba y se enrosca hacia adentro; el labio se deshilacha en dedos de espuma."""
    B = Bloque((-0.66, 0.60), (-0.30, 0.30), (0, 1.0)); t, y = np.meshgrid(np.linspace(0, 1, 420), np.linspace(-1, 1, 120), indexing="ij"); an = 0.25 * (1 - 0.20 * t); a = np.radians(196 - (345 + 40 * rizo) * t) + 0.16 * y * t; R = (0.60 * np.exp(-1.75 * t * (0.8 + 0.2 * rizo))) * (1 - 0.13 * y * y * (0.3 + t)); labio = np.clip((t - 0.72) / 0.28, 0, 1)
    p = np.stack([0.08 + R * np.cos(a) * 0.98 + 0.05 * y, an * y + 0.018 * np.sin(t * 9 + 3 * y), 0.545 + R * np.sin(a) * 0.80], -1); g = 0.012 + 0.066 * (1 - t) ** 1.25 * (1 - 0.55 * y ** 4) + 0.006 * np.sin(y * PI * (3 + capas)) * np.clip(t * 3, 0, 1); hueco = (0.5 + 0.5 * np.cos(y * PI * (4 + capas))) * labio > 0.55
    d = B.lamina(p[~hueco].astype(np.float32), g[~hueco]); d = une(d, elip(B, (-0.18, 0, 0.0), (0.44, 0.25, 0.10)), 0.12); d = une(d, elip(B, (-0.42, 0, 0.20), (0.13, 0.22, 0.24), (0, 0.35, 0)), 0.10); return B, np.maximum(d, -B.Z)


def abrazo(r, giro=0.6, sep=0.16):
    B = Bloque((-0.42, 0.42), (-0.32, 0.32), (0, 1.0)); a = une(elip(B, (-sep, 0, 0.36), (0.15, 0.17, 0.36), (0, -0.14, giro)), elip(B, (-sep * 0.65, 0.02, 0.82), (0.085, 0.09, 0.115), (0, 0.35, 0)), 0.10)
    b = une(elip(B, (sep, 0, 0.32), (0.16, 0.18, 0.33), (0, 0.16, giro)), elip(B, (sep * 0.52, -0.02, 0.73), (0.08, 0.085, 0.105), (0, -0.4, 0)), 0.10); d = une(a, b, 0.05)
    c, _ = curva(lambda t: (-0.24 + 0.50 * t, 0.17 * np.sin(PI * t) + 0.05, 0.60 - 0.20 * t + 0.05 * np.sin(PI * t)), 200); c2, _ = curva(lambda t: (0.24 - 0.48 * t, -0.17 * np.sin(PI * t) - 0.05, 0.52 + 0.08 * t), 200)
    d = une(d, une(B.tubo(c, 0.042), B.tubo(c2, 0.040), 0.02), 0.045); return B, np.maximum(d, -B.Z)


def piedra_horadada(r, hoyos=2, alto=0.5):
    B = Bloque((-0.46, 0.46), (-0.30, 0.30), (0, 1.0)); d = elip(B, (0, 0, 0.5), (0.36, 0.20, 0.50), (0, 0.15 * r.random(), 0.2)) + 0.10 * B.ruido(0.40, r, 2)
    for k in range(hoyos):
        z, x, R = 0.32 + 0.36 * k / max(1, hoyos - 1) + 0.04 * r.random() if hoyos > 1 else 0.56, 0.08 * (-1) ** k, 0.13 - 0.03 * k + 0.02 * r.random(); q = np.hypot(B.X - x - 0.25 * B.Y, (B.Z - z) * 0.85) - R - 0.35 * B.Y ** 2 * 3; d = quita(d, q, 0.07)
    return B, np.maximum(d, 0.004 - B.Z)


def nautilo(r, vueltas=2.6, abre=0.19):
    B = Bloque((-0.56, 0.56), (-0.26, 0.26), (0, 1.0)); c, t = curva(lambda t: (0.36 * np.exp(-abre * t) * np.cos(t), 0 * t, 0.50 + 0.36 * np.exp(-abre * t) * np.sin(t)), 2200, 0, vueltas * 2 * PI); R = 0.155 * np.exp(-abre * t)
    d = B.tubo(c, R * (1 + 0.035 * np.cos(t * 26)), 8, 0.01); bo = c[0]; d = quita(d, np.sqrt((B.X - bo[0]) ** 2 + (B.Y * 1.0) ** 2 + (B.Z - bo[2] + 0.10) ** 2) - 0.125, 0.02); return B, d


def caracola(r, vueltas=6, punta=1.0):
    B = Bloque((-0.34, 0.34), (-0.34, 0.34), (0, 1.02)); q = lambda t: 0.185 * (1 - t / (vueltas * 2 * PI * 1.03)) ** 1.05; c, t = curva(lambda t: (q(t) * 0.72 * np.cos(t), q(t) * 0.72 * np.sin(t), 0.16 + 0.82 * (t / (vueltas * 2 * PI)) ** (0.85 * punta)), 2600, 0, vueltas * 2 * PI)
    d = B.tubo(c, q(t) * 0.86 * (1 + 0.07 * np.cos(t * 9)), 8, 0.008); d = quita(d, elip(B, (0.19, -0.06, 0.13), (0.10, 0.075, 0.17), (0.3, 0.2, 0)), 0.025); return B, d


def coral(r, ramas=5, g0=0.050, apert=0.5, plano=0.35):
    c, R = [], []; pila = [(np.float32([0, 0, 0.02]), np.float32([0, 0, 1]), g0, 0)]
    while pila:
        p, v, g, n = pila.pop(); L = int(18 * 0.92 ** n + 5 * r.random())
        for _ in range(L): v = v + np.float32([(r.random() - 0.5) * 0.30, (r.random() - 0.5) * 0.30 * plano, 0.05]); v /= np.linalg.norm(v); p = p + v * 0.0105; g *= 0.996; c.append(p.copy()); R.append(g)
        if n < ramas and p[2] < 0.93:
            for s in ((-1, 1) if r.random() < 0.85 else (-1, 0, 1)): a = s * (apert * (0.6 + 0.7 * r.random())); w = np.float32([v[0] * math.cos(a) + v[2] * math.sin(a), v[1] + (r.random() - 0.5) * plano * 1.4, -v[0] * math.sin(a) + v[2] * math.cos(a)]); pila.append((p.copy(), w, g * 0.83, n + 1))
        else: c.append(p + v * 0.008); R.append(g * 1.25)
    c = np.array(c); m = c.max(0)[2]; c /= m; B = Bloque((c[:, 0].min() - 0.07, c[:, 0].max() + 0.07), (c[:, 1].min() - 0.07, c[:, 1].max() + 0.07), (0, 1.06), 170); return B, une(B.tubo(c, np.array(R) / m, 6, 0.010), elip(B, (0, 0, 0.0), (0.15, 0.12, 0.05)), 0.05)


def cerebro(r, s=1.0, hondo=0.028):
    B = Bloque((-0.54, 0.54), (-0.54, 0.54), (0, 1.0)); q = r.random(B.n).astype(np.float32) - 0.5; a = 1.6 * s
    for _ in range(26): q = np.tanh((nd.gaussian_filter(q, a) - nd.gaussian_filter(q, a * 1.9)) * 18)
    return B, elip(B, (0, 0, 0.44), (0.47, 0.47, 0.46)) - hondo * nd.gaussian_filter(q, 0.8)


def cala(r, abre=1.0, gira=0.0):
    """Una espata que se envuelve sobre sí misma, abre el labio hacia afuera y remata en punta; adentro, el espádice."""
    u, v = np.meshgrid(np.linspace(0, 1, 420), np.linspace(-1.10 * PI, 1.10 * PI, 760), indexing="ij"); pico = np.exp(-(v / 0.62) ** 2); R = 0.034 + 0.085 * u + 0.23 * abre * u ** 3.4; L = R * (1 + 0.62 * pico * u ** 5); z = 0.36 + 0.50 * u - 0.13 * np.clip(u - 0.80, 0, 1) ** 1.4 * 9 * (1 - 0.3 * pico) + 0.13 * pico * u ** 3
    q = v + gira * u; x, y = L * np.cos(q), L * np.sin(q) * (1 - 0.05 * np.abs(v / PI)) + 0.016 * v * u; c, w = math.cos(0.50), math.sin(0.50); x2, z2 = x * c + (z - 0.42) * w, 0.42 - x * w * 0.85 + (z - 0.42) * c; B = Bloque((-0.34, 0.62), (-0.42, 0.42), (0, 1.0)); d = B.lamina(np.stack([x2, y, z2], -1).reshape(-1, 3).astype(np.float32), 0.0125)
    e, t = curva(lambda t: (0.20 * t, 0 * t, 0.42 + 0.33 * t), 300); m, k = curva(lambda t: (-0.10 * np.sin(PI * t) * (1 - 0.2 * t) - 0.02 * t, 0.03 * np.sin(PI * t), 0.42 * t), 400); d = une(d, B.tubo(e, 0.026 * (1 - 0.45 * t ** 3)), 0.012); return B, une(une(d, B.tubo(m, 0.034 - 0.006 * k), 0.03), elip(B, (0, 0, 0.0), (0.17, 0.17, 0.045)), 0.05)


def flama(r, lenguas=3, giro=2.4):
    B = Bloque((-0.34, 0.34), (-0.34, 0.34), (0, 1.02)); d = None
    for k in range(lenguas):
        a0 = 2 * PI * k / lenguas; al = 1 - 0.14 * k; c, t = curva(lambda t: ((0.10 * np.sin(PI * t ** 0.8) + 0.02) * np.cos(a0 + giro * t), (0.10 * np.sin(PI * t ** 0.8) + 0.02) * np.sin(a0 + giro * t), 0.02 + 0.97 * al * t), 700); q = B.tubo(c, 0.115 * np.sin(PI * np.clip(t * 0.86 + 0.10, 0, 1)) ** 1.3 * (1 - 0.55 * t) + 0.004, 8, 0.02); d = q if d is None else une(d, q, 0.028)
    return B, np.maximum(d, -B.Z)


def giroide(r, w=15.0, g=0.30, cubo=False):
    B = Bloque((-0.5, 0.5), (-0.5, 0.5), (0, 1.0)); x, y, z = B.X * w, B.Y * w, B.Z * w; q = (np.abs(np.sin(x) * np.cos(y) + np.sin(y) * np.cos(z) + np.sin(z) * np.cos(x)) - g) / w * 0.75
    e = np.maximum(np.maximum(np.abs(B.X), np.abs(B.Y)), np.abs(B.Z - 0.5)) - 0.45 if cubo else np.sqrt(B.X ** 2 + B.Y ** 2 + (B.Z - 0.5) ** 2) - 0.48; return B, cruza(q, e, 0.012)


def cantos(r, n=6, aplana=0.62):
    B = Bloque((-0.40, 0.40), (-0.40, 0.40), (0, 1.02)); al = np.array([1.0 - 0.10 * k + 0.35 * r.random() for k in range(n)]); al = al / al.sum() * 0.5 * 1.0; z, d = 0.0, None
    for k in range(n): a = al[k]; z += a; q = elip(B, ((r.random() - 0.5) * 0.07, (r.random() - 0.5) * 0.07, z), (a / aplana * (1.1 + 0.5 * r.random()), a / aplana * (0.95 + 0.4 * r.random()), a * 1.03), ((r.random() - 0.5) * 0.18, (r.random() - 0.5) * 0.18, r.random() * 3)) + 0.05 * B.ruido(0.3, r, 2); z += a * 0.97; d = q if d is None else np.minimum(d, q)
    return B, d


def manto(r, pliegues=11, gira=0.8, inclina=0.05):
    B = Bloque((-0.36, 0.36), (-0.36, 0.36), (0, 1.0)); z = np.clip(B.Z, 0, 1); a = np.arctan2(B.Y - 0.02, B.X - inclina * np.sin(z * 3)) + gira * z; R = np.hypot(B.X - inclina * np.sin(z * 3), B.Y - 0.02); pf = np.interp(z, [0, 0.04, 0.30, 0.52, 0.66, 0.76, 0.80, 0.86, 0.93, 0.99, 1], [0.25, 0.24, 0.165, 0.115, 0.135, 0.125, 0.075, 0.082, 0.078, 0.030, 0.0]).astype(np.float32)
    on = np.sin(a * pliegues + 3.0 * np.sin(a * 2 + z * 4)) * 0.6 + 0.4 * np.sin(a * (pliegues * 2 - 3) + z * 7); hondo = np.interp(z, [0, 0.4, 0.70, 0.80, 1], [0.034, 0.018, 0.012, 0.006, 0.0]); d = (R * (1 + 0.16 * np.cos(2 * a)) - pf - on * hondo) * 0.62; d = quita(d, elip(B, (0.08, -0.075, 0.875), (0.055, 0.045, 0.062), (0, 0, -0.7)), 0.02); return B, np.maximum(d, -B.Z)


def vuelo(r, alza=0.5, abre=1.0):
    """Un ave ladeada en pleno viraje: alas largas que terminan en punta, con el borde de las primarias insinuado."""
    B = Bloque((-0.66, 0.66), (-0.40, 0.40), (0, 1.0)); ca, sa, cr, sr = math.cos(0.80), math.sin(0.80), math.cos(0.30), math.sin(0.30)
    def gira(x, y, z): y, z = y * ca - z * sa, y * sa + z * ca; x, z = x * cr - z * sr, x * sr + z * cr; return np.stack([x, y, 0.62 + z], -1).reshape(-1, 3).astype(np.float32)
    d = None
    for s in (-1, 1): u, v = np.meshgrid(np.linspace(0, 1, 420), np.linspace(-1, 1, 110)); cu = 0.135 * (1 - u) ** 0.80 * (1 + 0.9 * u) + 0.002; pl = 0.012 * np.sin(u * 46) * np.clip(-v, 0, 1) * u; q = B.lamina(gira(s * (0.02 + 0.55 * abre * u), cu * v + 0.09 * np.sin(PI * u * 0.8) - 0.20 * u ** 1.9 + pl, 0.34 * alza * np.sin(u * 2.3) - 0.03 * v ** 2), 0.0055 + 0.022 * (1 - u.ravel()) ** 1.4); d = q if d is None else np.minimum(d, q)
    t = np.linspace(0, 1, 300); d = une(d, B.tubo(gira(0 * t, -0.24 + 0.46 * t, 0.015 * np.sin(PI * t)), 0.060 * np.sin(PI * np.clip(t * 0.93 + 0.05, 0, 1)) ** 0.8 + 0.004), 0.045); d = une(d, B.tubo(gira(0 * t, 0.20 + 0.075 * t, -0.008 * t), 0.026 * (1 - 0.85 * t)), 0.02); u, v = np.meshgrid(np.linspace(0, 1, 120), np.linspace(-1, 1, 80)); d = une(d, B.lamina(gira(v * (0.02 + 0.07 * u), -0.20 - 0.11 * u * (1 - 0.35 * v * v), 0 * u), 0.007), 0.02)
    m = np.stack([0 * t, -0.03 * np.sin(PI * t), 0.60 * t], -1).astype(np.float32); return B, une(une(d, B.tubo(m, 0.012 + 0.012 * (1 - t) ** 3), 0.02), elip(B, (0, 0, 0.0), (0.16, 0.16, 0.040)), 0.03)


def ballena(r, arco=1.0):
    B = Bloque((-0.40, 0.40), (-0.30, 0.30), (0, 1.02)); c, t = curva(lambda t: (0.16 * np.sin(t * 2.6 * arco) - 0.08, 0 * t, 0.10 + 0.87 * t), 600); R = 0.150 * np.sin(PI * np.clip(0.06 + 0.90 * t, 0, 1) ** 1.35) ** 0.75 + 0.012; R = np.where(t < 0.30, 0.022 + 0.09 * (t / 0.30) ** 1.6, R); d = B.tubo(c, R, 8, 0.02)
    for s in (-1, 1): a, q = curva(lambda t: (-0.03 - 0.10 * t, s * (0.10 + 0.17 * t), 0.66 - 0.17 * t), 160); d = une(d, B.tubo(a, 0.040 * (1 - 0.72 * q)), 0.04); f, q = curva(lambda t: (-0.09 - 0.07 * t ** 2, s * 0.27 * t, 0.115 + 0.05 * np.sin(PI * t * 0.9) - 0.03 * t), 200); d = une(d, B.tubo(f, 0.034 * np.sin(PI * np.clip(0.30 + 0.70 * q, 0, 1)) ** 0.6 + 0.004), 0.03)
    n = np.sin(np.arctan2(B.Y, B.X + 0.2) * 34) * 0.004 * (B.Z > 0.62) * (B.X < 0.03); return B, une(d + n, elip(B, (-0.08, 0, 0.01), (0.20, 0.20, 0.055)), 0.05)


def raya(r, alza=0.26):
    """La mantarraya se levanta y enseña el lomo: alas en punta, dos cuernos al frente y la cola larga."""
    u, v = np.meshgrid(np.linspace(-1, 1, 620), np.linspace(-1, 1, 220)); w = np.abs(u); fr, at = 0.24 * (1 - w ** 1.9) - 0.10 * w ** 2.2, -0.24 * (1 - w ** 0.85) - 0.13 * w ** 1.5; y = np.where(v > 0, fr * v + (-0.03 * w) * (1 - v), -at * v) ; x = 0.60 * u; z = alza * w ** 1.8 * np.where(u < 0, 1.0, 0.55) + 0.02 * np.cos(v * 1.5)
    ca, sa, cr, sr = math.cos(0.95), math.sin(0.95), math.cos(0.22), math.sin(0.22); B = Bloque((-0.68, 0.68), (-0.50, 0.46), (0, 1.02))
    def gira(x, y, z): y, z = y * ca - z * sa, y * sa + z * ca; x, z = x * cr - z * sr, x * sr + z * cr; return np.stack([x, y, 0.62 + z], -1).reshape(-1, 3).astype(np.float32)
    d = B.lamina(gira(x, y, z), 0.0065 + 0.046 * (np.clip(1 - w * 1.8, 0, 1) * np.clip(1 - v * v, 0, 1)).ravel() ** 0.75); t = np.linspace(0, 1, 260)
    for s in (-1, 1): d = une(d, B.tubo(gira(s * (0.075 - 0.018 * t), 0.21 + 0.11 * t, 0.0 * t), 0.020 * (1 - 0.45 * t)), 0.02)
    d = une(d, B.tubo(gira(0.07 * np.sin(4 * t), -0.22 - 0.42 * t, 0.05 * t * t), 0.012 * (1 - 0.65 * t)), 0.02); m = np.stack([0 * t, -0.02 * t, 0.60 * t], -1).astype(np.float32); return B, une(une(d, B.tubo(m, 0.013 + 0.014 * (1 - t) ** 3), 0.02), elip(B, (0, 0, 0.0), (0.18, 0.18, 0.042)), 0.03)


def caballito(r, rizo=1.0):
    B = Bloque((-0.36, 0.36), (-0.16, 0.16), (0, 1.02), 170); a = np.linspace(0, 1, 1200); th = np.interp(a, [0, 0.30, 0.55, 0.78, 0.90, 1], [-7.0 * rizo, -1.7, 1.15, 1.95, 1.35, 0.4]); ds = np.interp(a, [0, 0.3, 1], [0.35, 1.0, 1.05]); x, z = np.cumsum(np.cos(th) * ds), np.cumsum(np.sin(th) * ds); k = 0.80 / np.ptp(z); x, z = (x - x.mean()) * k, (z - z.min()) * k + 0.05
    R = np.interp(a, [0, 0.25, 0.45, 0.60, 0.72, 0.84, 0.92, 1], [0.010, 0.026, 0.062, 0.085, 0.066, 0.045, 0.058, 0.040]); c = np.stack([x, 0 * x, z], -1).astype(np.float32); d = B.tubo(c, R * (1 + 0.07 * np.cos(a * 190)), 6, 0.006); h = c[-1]; e = np.stack([h[0] + 0.15 * np.linspace(0, 1, 100), 0 * a[:100], h[2] - 0.05 * np.linspace(0, 1, 100)], -1).astype(np.float32); d = une(d, B.tubo(e, 0.024 - 0.006 * np.linspace(0, 1, 100)), 0.03)
    i = 640; al = np.stack([c[i, 0] - 0.05 - 0.10 * np.linspace(0, 1, 60), 0 * a[:60], c[i, 2] + 0.07 * np.linspace(0, 1, 60)], -1).astype(np.float32); d = une(d, B.tubo(al, 0.030 * (1 - 0.5 * np.linspace(0, 1, 60))), 0.02); return B, une(d, elip(B, (float(c[300, 0]), 0, 0.0), (0.17, 0.12, 0.055)), 0.03)


def aros(r, n=3, g=0.030):
    B = Bloque((-0.46, 0.46), (-0.46, 0.46), (0, 1.0)); d = None
    for k in range(n): R = 0.42 - 0.085 * k; a = PI * k / n + 0.3; e = 0.35 * k; c, t = curva(lambda t: (R * np.cos(t) * math.cos(a) - R * np.sin(t) * math.sin(e) * math.sin(a), R * np.cos(t) * math.sin(a) + R * np.sin(t) * math.sin(e) * math.cos(a), 0.03 + R + R * np.sin(t) * math.cos(e)), 900, 0, 2 * PI); q = B.tubo(c, g * (1 + 0.45 * np.sin(t - 1.2)), 6, 0.006); d = q if d is None else np.minimum(d, q)
    return B, une(d, elip(B, (0, 0, 0.0), (0.15, 0.15, 0.045)), 0.03)


def celosia(r, n=110, g=0.36, hueca=0.035):
    B = Bloque((-0.5, 0.5), (-0.5, 0.5), (0, 1.0)); i = np.arange(n) + 0.5; f = np.arccos(1 - 2 * i / n); a = PI * (1 + 5 ** 0.5) * i; q = np.stack([np.cos(a) * np.sin(f), np.sin(a) * np.sin(f), np.cos(f)], -1); R = np.sqrt(B.X ** 2 + B.Y ** 2 + (B.Z - 0.5) ** 2) + 1e-4; p = np.stack([B.X / R, B.Y / R, (B.Z - 0.5) / R], -1).reshape(-1, 3); d, _ = cKDTree(q).query(p, k=1); u = 3.55 / math.sqrt(n); return B, quita(np.abs(R - 0.455) - hueca, (d.reshape(B.n) - u * g).astype(np.float32) * 0.45, 0.014)


def torre(r, lados=4, giro=1.6, talle=0.35):
    B = Bloque((-0.30, 0.30), (-0.30, 0.30), (0, 1.0)); a = giro * B.Z; x, y = B.X * np.cos(a) - B.Y * np.sin(a), B.X * np.sin(a) + B.Y * np.cos(a); R = 0.17 * (1 - talle * np.sin(PI * B.Z)) ; th = np.arctan2(y, x); k = 1 + 0.17 * np.cos(lados * th); return B, np.maximum(np.maximum((np.hypot(x, y) - R * k) * 0.72, B.Z - 0.985), 0.004 - B.Z)


def vaina(r, costillas=9, abre=0.0, panza=1.0):
    B = Bloque((-0.40, 0.40), (-0.40, 0.40), (0, 1.02)); th = np.arctan2(B.Y, B.X) + 0.9 * B.Z; pf = 0.27 * panza * np.sin(PI * np.clip(B.Z, 0, 1) ** (0.75 + 0.3 * abre)) ** 0.75; k = np.abs(np.sin(th * costillas / 2)) ** 0.6; d = (np.hypot(B.X, B.Y) - pf * (0.84 + 0.18 * k)) * 0.65
    if abre: d = quita(d, elip(B, (0.22, 0, 0.55), (0.15, 0.085, 0.33)), 0.03); 
    return B, np.maximum(d, 0.004 - B.Z)


def medusa(r, brazos=9):
    B = Bloque((-0.38, 0.38), (-0.38, 0.38), (0, 1.02)); th = np.arctan2(B.Y, B.X); d = elip(B, (0, 0, 0.74), (0.34, 0.34, 0.27)); d = quita(d, elip(B, (0, 0, 0.62), (0.31, 0.31, 0.27)), 0.03); d = np.maximum(d, 0.66 + 0.030 * np.cos(th * 12) - B.Z)
    for k in range(brazos): a = 2 * PI * k / brazos; f = 3 + 2 * r.random(); R0 = 0.10 + 0.13 * (k % 2); c, t = curva(lambda t: ((R0 * (1 - 0.35 * t) + 0.030 * np.sin(f * t * 3)) * np.cos(a + 0.9 * t), (R0 * (1 - 0.35 * t) + 0.030 * np.cos(f * t * 3)) * np.sin(a + 0.9 * t), 0.80 - 0.79 * t), 400); d = une(d, B.tubo(c, 0.022 * (1 - 0.45 * t)), 0.02)
    return B, une(d, base_disco(B, 0.17), 0.03)


def luna(r, fase=0.17, crater=26):
    B = Bloque((-0.52, 0.52), (-0.20, 0.20), (0, 1.02)); R = np.hypot(B.X, B.Z - 0.52); d = np.maximum(R - 0.48, np.abs(B.Y) - 0.085 * np.sqrt(np.clip(1.15 - (R / 0.48) ** 2, 0.02, 2))); 
    if fase: d = quita(d, np.hypot(B.X - fase, B.Z - 0.58) - 0.40, 0.03)
    for _ in range(crater): a, q, s = r.random() * 6.28, 0.45 * math.sqrt(r.random()), 0.02 + 0.055 * r.random() ** 2; y = 0.085 * (1 if r.random() < 0.5 else -1); d = quita(d, np.sqrt((B.X - q * math.cos(a)) ** 2 + (B.Y - y * 1.2) ** 2 + (B.Z - 0.52 - q * math.sin(a)) ** 2) - s, 0.012)
    return B, une(d, elip(B, (0, 0, 0.0), (0.18, 0.13, 0.055)), 0.03)


def puerta_luna(r, hueco=0.27, ancho=0.40):
    B = Bloque((-0.48, 0.48), (-0.17, 0.17), (0, 1.0)); n = B.ruido(0.28, r, 3); q = np.maximum(np.maximum(np.abs(B.X + 0.03 * np.sin(B.Z * 5)) - ancho * (1 - 0.12 * B.Z), np.abs(B.Y) - 0.095), B.Z - 0.97) + 0.07 * n; return B, np.maximum(quita(q, np.hypot(B.X, B.Z - 0.58) - hueco, 0.025), 0.004 - B.Z)


def arcos(r, n=5, giro=0.32):
    B = Bloque((-0.56, 0.56), (-0.34, 0.34), (0, 1.0)); d = None
    for k in range(n): f = 1 - 0.165 * k; a = giro * k; x, y = B.X * math.cos(a) + B.Y * math.sin(a), -B.X * math.sin(a) + B.Y * math.cos(a); R = np.sqrt((x / 0.50) ** 2 + (B.Z / 0.93) ** 2 + 1e-6); q = np.maximum(np.abs(R - f) * 0.50 - 0.024, np.abs(y) - 0.048) - 0.006; d = q if d is None else np.minimum(d, q)
    return B, np.maximum(d, 0.002 - B.Z)


def discos(r, n=17, onda=0.13):
    B = Bloque((-0.34, 0.34), (-0.34, 0.34), (0, 1.02)); d = np.hypot(B.X, B.Y) - 0.017
    for k in range(n): t = k / (n - 1); R = 0.10 + onda * (0.5 + 0.5 * math.cos(t * PI * 3 + 0.4)) + 0.06 * (1 - t); d = np.minimum(d, np.maximum(np.hypot(B.X - 0.03 * math.sin(t * 9), B.Y - 0.03 * math.cos(t * 9)) - R, np.abs(B.Z - 0.02 - 0.96 * t) - 0.015) - 0.004)
    return B, d


def erizo(r, gajos=10, aplasta=0.78):
    B = Bloque((-0.55, 0.55), (-0.55, 0.55), (0, 0.98)); x, y, z = B.X, B.Y, B.Z - 0.44; R = np.sqrt(x * x + y * y + (z / aplasta) ** 2) + 1e-5; th, f = np.arctan2(y, x), np.arccos(np.clip(z / aplasta / R, -1, 1)); s = np.sin(f); pu = np.zeros(B.n, np.float32)
    for k, w in ((0.30, 0.017), (0.70, 0.013)): a = ((th * gajos / PI + k) % 1 - k * 0) - 0.5; pu += w * np.exp(-((a * s * 1.5) ** 2 + (((f * 15 / PI) % 1) - 0.5) ** 2 * 0.55) / 0.055)
    d = (R - 0.47 - pu - 0.010 * np.cos(th * gajos)) * 0.72; return B, quita(d, np.sqrt(x * x + y * y + (z - 0.40) ** 2) - 0.075, 0.03)


def felino(r, cabeza=0.3):
    B = Bloque((-0.62, 0.62), (-0.24, 0.24), (0, 0.80)); d = une(elip(B, (-0.02, 0, 0.30), (0.36, 0.145, 0.165), (0, 0.05, 0)), elip(B, (0.22, 0, 0.37), (0.17, 0.15, 0.20), (0, 0.5, 0)), 0.12); d = une(d, elip(B, (-0.30, 0.02, 0.25), (0.20, 0.17, 0.22)), 0.10); d = une(d, elip(B, (0.40, 0.03, 0.585), (0.125, 0.10, 0.10), (0, 0.30, cabeza)), 0.07); d = une(d, elip(B, (0.505, 0.055, 0.550), (0.060, 0.055, 0.045), (0, 0.2, cabeza)), 0.03)
    for s in (-1, 1): d = une(d, elip(B, (0.355, 0.03 + s * 0.070, 0.685), (0.028, 0.022, 0.042), (s * 0.3, 0, 0)), 0.015); p, t = curva(lambda t: (0.16 + 0.36 * t, s * 0.095 + 0 * t, 0.20 - 0.155 * np.clip(t * 2.2, 0, 1)), 200); d = une(d, B.tubo(p, 0.058 - 0.014 * t), 0.05); q, t = curva(lambda t: (-0.32 + 0.24 * t, s * 0.145 + 0 * t, 0.17 - 0.12 * np.clip(t * 2, 0, 1)), 160); d = une(d, B.tubo(q, 0.066 - 0.016 * t), 0.05)
    c, t = curva(lambda t: (-0.46 - 0.09 * np.sin(PI * t) + 0.12 * t, -0.03 - 0.17 * t, 0.13 - 0.085 * t), 260); return B, np.maximum(une(d, B.tubo(c, 0.032 - 0.008 * t), 0.04), 0.004 - B.Z)


def tortuga(r, nada=0.25):
    B = Bloque((-0.58, 0.58), (-0.55, 0.55), (0, 0.86)); x, y, z = B.X * math.cos(nada) - (B.Z - 0.55) * math.sin(nada), B.Y, B.X * math.sin(nada) + (B.Z - 0.55) * math.cos(nada); R = np.sqrt((x / 0.36) ** 2 + (y / 0.28) ** 2) + 1e-4; d = (np.sqrt(R ** 2 + ((z) / np.where(z > 0, 0.145, 0.060)) ** 2) - 1) * 0.085
    hx = np.stack([x, y], -1).reshape(-1, 2) * 6.2; c = np.array([(i + 0.5 * (j % 2), j * 0.866) for i in range(-6, 7) for j in range(-5, 6)]); q, _ = cKDTree(c).query(hx, k=2); junta = np.exp(-(((q[:, 1] - q[:, 0]).reshape(B.n)) / 0.12) ** 2) * (z > 0); d = d + 0.013 * junta.astype(np.float32)
    def m(px, py, pz): return np.stack([px * math.cos(nada) + pz * math.sin(nada), py, 0.55 - px * math.sin(nada) + pz * math.cos(nada)], -1).astype(np.float32)
    t = np.linspace(0, 1, 220)
    for s in (-1, 1): d = une(d, B.tubo(m(0.24 - 0.22 * t ** 1.4, s * (0.20 + 0.30 * t), 0.10 * np.sin(2.4 * t) - 0.02), 0.052 * (1 - 0.68 * t)), 0.03); d = une(d, B.tubo(m(-0.28 - 0.17 * t, s * (0.16 + 0.12 * t), -0.02 - 0.03 * t), 0.040 * (1 - 0.6 * t)), 0.03)
    d = une(d, B.tubo(m(0.32 + 0.16 * t, 0 * t, 0.01 + 0.05 * t), 0.045 + 0.018 * np.sin(PI * t ** 2)), 0.03); k = np.stack([0 * t, 0 * t, 0.50 * t], -1).astype(np.float32); return B, une(une(d.astype(np.float32), B.tubo(k, 0.014 + 0.016 * (1 - t) ** 3), 0.02), base_disco(B, 0.17), 0.03)


def rostro_viento(r, capas=9):
    """Perfil abstracto en láminas: una cabeza que se deshace en el viento (sin parecido a nadie)."""
    B = Bloque((-0.46, 0.46), (-0.22, 0.22), (0, 1.0)); z = np.array([0.0, 0.05, 0.17, 0.24, 0.285, 0.33, 0.36, 0.385, 0.41, 0.435, 0.47, 0.52, 0.58, 0.66, 0.78, 0.90, 0.97, 1.0]); x = np.array([0.13, 0.115, 0.10, 0.205, 0.225, 0.205, 0.232, 0.212, 0.232, 0.205, 0.285, 0.225, 0.205, 0.235, 0.215, 0.120, 0.0, -0.10]); f = np.interp(B.Z, z, x).astype(np.float32); f = nd.gaussian_filter(f, (0, 0, 1.6)); a = np.interp(B.Z, [0, 0.2, 0.45, 0.75, 1], [0.105, 0.085, 0.155, 0.17, 0.03]).astype(np.float32)
    at = np.interp(B.Z, [0, 0.25, 0.5, 0.8, 1], [-0.10, -0.08, -0.27, -0.27, -0.10]).astype(np.float32); u = np.clip((B.X - at) / (f - at + 1e-4), 0, 1); an = a * np.sqrt(np.clip(1 - (2 * u - 1) ** 4 * 0.94, 0.01, 1)) * (1 - 0.55 * np.clip(u - 0.72, 0, 1) * 2.6); d = np.maximum(np.maximum(B.X - f, at - B.X), np.abs(B.Y) - an) * 0.8
    ran = np.abs(((B.X * 0.55 + B.Z + 0.03 * np.sin(B.X * 9)) * capas) % 1 - 0.5) / capas; d = quita(d, np.maximum(ran - 0.012, B.X - 0.02 - 0.12 * np.sin(B.Z * 8)), 0.010); nuc = np.maximum(np.hypot(B.X - 0.02, B.Y) - 0.06, B.Z - 0.85); return B, np.maximum(une(d, nuc, 0.02), 0.003 - B.Z)


# ── El repertorio: (id, título, forma, argumentos, materia, talla) ──
# talla: G = monumental (exterior) · M = de pedestal · C = de mesa o repisa. `alto` en metros.
def R_(i, t, f, a, m, talla, alto):
    return dict(id=i, t=t, f=f, a=a, m=m, talla=talla, alto=alto)


REPERTORIO = [
    R_("nudo_mar", "Nudo de mar", nudo, dict(p=2, q=3), "bronce_patina", "G", 3.2), R_("nudo_cinco", "Cinco corrientes", nudo, dict(p=2, q=5, g=0.055), "acero_espejo", "G", 3.6), R_("nudo_trenza", "Trenza", nudo, dict(p=3, q=4, g=0.050), "bronce", "M", 0.85), R_("nudo_onix", "Lazo de miel", nudo, dict(p=2, q=3, g=0.088, plano=0.8), "onix", "C", 0.34), R_("nudo_jade", "Sin principio", nudo, dict(p=3, q=5, g=0.040), "jade", "C", 0.32),
    R_("moebius_a", "Una sola cara", moebius, dict(vueltas=1), "marmol", "M", 0.95), R_("moebius_b", "Tres vueltas", moebius, dict(vueltas=3, ancho=0.14), "acero_espejo", "G", 3.0), R_("moebius_c", "Cinta de sol", moebius, dict(vueltas=2, ancho=0.12), "oro", "C", 0.36), R_("moebius_d", "Cinta roja", moebius, dict(vueltas=5, ancho=0.12), "laca_coral", "M", 0.90),
    R_("ola_a", "La ola", ola, dict(rizo=1.0, capas=3), "vidrio_mar", "M", 0.80), R_("ola_b", "Rompiente", ola, dict(rizo=1.25, capas=4), "bronce_patina", "G", 2.8), R_("ola_c", "Ola de sal", ola, dict(rizo=0.8, capas=2), "alabastro", "C", 0.30), R_("ola_d", "Ola negra", ola, dict(rizo=1.1, capas=3), "obsidiana", "M", 0.75),
    R_("abrazo_a", "Abrazo", abrazo, dict(giro=0.6), "marmol", "G", 2.6), R_("abrazo_b", "Los dos", abrazo, dict(giro=-0.4, sep=0.14), "bronce", "M", 0.90), R_("abrazo_c", "Baile lento", abrazo, dict(giro=1.2, sep=0.13), "teca", "M", 0.95), R_("abrazo_d", "Cerca", abrazo, dict(giro=0.1, sep=0.15), "onix", "C", 0.33),
    R_("horadada_a", "Piedra que mira", piedra_horadada, dict(hoyos=1), "travertino", "G", 2.9), R_("horadada_b", "Dos ventanas", piedra_horadada, dict(hoyos=2), "marmol_negro", "M", 1.0), R_("horadada_c", "Hueso de ballena", piedra_horadada, dict(hoyos=3), "yeso", "M", 0.90), R_("horadada_d", "Pulida por el mar", piedra_horadada, dict(hoyos=2), "jade", "C", 0.30), R_("horadada_e", "Guardián", piedra_horadada, dict(hoyos=2), "basalto", "G", 3.3),
    R_("nautilo_a", "Nautilo", nautilo, dict(), "marmol", "M", 0.80), R_("nautilo_b", "Nautilo mayor", nautilo, dict(vueltas=2.2, abre=0.16), "bronce_patina", "G", 2.7), R_("nautilo_c", "Nautilo de miel", nautilo, dict(vueltas=3, abre=0.21), "onix", "C", 0.28), R_("nautilo_d", "Nautilo blanco", nautilo, dict(vueltas=2.6, abre=0.18), "ceramica", "C", 0.26),
    R_("caracola_a", "Caracola", caracola, dict(vueltas=6), "travertino", "G", 2.8), R_("caracola_b", "Torre de mar", caracola, dict(vueltas=8, punta=0.9), "ceramica", "C", 0.38), R_("caracola_c", "Espiral de cobre", caracola, dict(vueltas=5), "cobre", "M", 0.90),
    R_("coral_a", "Coral rojo", coral, dict(), "laca_coral", "M", 0.85), R_("coral_b", "Coral de bronce", coral, dict(ramas=5, apert=0.42), "bronce", "G", 2.6), R_("coral_c", "Abanico blanco", coral, dict(ramas=6, g0=0.040, apert=0.40, plano=0.10), "yeso", "M", 0.80), R_("coral_d", "Rama negra", coral, dict(ramas=4, g0=0.055, apert=0.6), "obsidiana", "C", 0.36), R_("coral_e", "Coral dorado", coral, dict(ramas=5, g0=0.045, apert=0.5, plano=0.6), "oro", "C", 0.34),
    R_("cerebro_a", "Laberinto", cerebro, dict(s=1.6, hondo=0.036), "travertino", "G", 1.7), R_("cerebro_b", "Pensamiento", cerebro, dict(s=1.0), "ceramica", "C", 0.26), R_("cerebro_c", "Memoria del arrecife", cerebro, dict(s=1.3, hondo=0.03), "bronce_patina", "M", 0.70),
    R_("cala_a", "Cala", cala, dict(), "marmol", "M", 1.0), R_("cala_b", "Alcatraz", cala, dict(abre=1.2, gira=0.6), "bronce", "G", 3.1), R_("cala_c", "Cala de vidrio", cala, dict(abre=0.9), "vidrio_ambar", "C", 0.42),
    R_("flama_a", "Llama", flama, dict(), "cobre", "G", 3.4), R_("flama_b", "Tres lenguas", flama, dict(lenguas=3, giro=3.2), "vidrio_ambar", "M", 0.90), R_("flama_c", "Alba", flama, dict(lenguas=2, giro=1.8), "alabastro", "M", 0.95), R_("flama_d", "Brasa", flama, dict(lenguas=4, giro=2.0), "laca_coral", "C", 0.38),
    R_("giroide_a", "Esponja de luz", giroide, dict(w=15), "yeso", "M", 0.75), R_("giroide_b", "Esfera imposible", giroide, dict(w=12, g=0.26), "corten", "G", 2.2), R_("giroide_c", "Cubo de aire", giroide, dict(w=14, g=0.24, cubo=True), "oro", "C", 0.28), R_("giroide_d", "Arrecife", giroide, dict(w=19, g=0.32), "ceramica_celadon", "C", 0.30),
    R_("cantos_a", "Equilibrio", cantos, dict(n=6), "basalto", "G", 3.0), R_("cantos_b", "Cinco silencios", cantos, dict(n=5), "travertino", "G", 2.4), R_("cantos_c", "Tótem de río", cantos, dict(n=7, aplana=0.70), "marmol_negro", "M", 1.0), R_("cantos_d", "Piedritas", cantos, dict(n=4), "jade", "C", 0.26), R_("cantos_e", "Ofrenda", cantos, dict(n=5, aplana=0.5), "alabastro", "C", 0.30),
    R_("manto_a", "La que espera", manto, dict(), "marmol", "G", 2.7), R_("manto_b", "Mujer de viento", manto, dict(pliegues=13, gira=1.6, inclina=0.07), "bronce", "G", 2.9), R_("manto_c", "Velo", manto, dict(pliegues=9, gira=-0.9), "alabastro", "M", 0.95), R_("manto_d", "Peregrina", manto, dict(pliegues=8, gira=0.4), "terracota", "M", 0.90), R_("manto_e", "Noche", manto, dict(pliegues=11, gira=2.2), "obsidiana", "C", 0.40),
    R_("vuelo_a", "Vuelo", vuelo, dict(), "acero_espejo", "G", 3.0), R_("vuelo_b", "Gaviota", vuelo, dict(alza=0.75), "marmol", "M", 0.75), R_("vuelo_c", "Golondrina", vuelo, dict(alza=0.35, abre=0.95), "bronce", "C", 0.34),
    R_("ballena_a", "Salto de ballena", ballena, dict(), "bronce_patina", "G", 3.8), R_("ballena_b", "Ballena de noche", ballena, dict(arco=1.15), "obsidiana", "M", 0.85), R_("ballena_c", "Ballenato", ballena, dict(arco=0.85), "teca", "C", 0.36),
    R_("raya_a", "Manta", raya, dict(), "acero_espejo", "G", 2.4), R_("raya_b", "Raya al vuelo", raya, dict(alza=0.34), "bronce_patina", "M", 0.75), R_("raya_c", "Sombra en el agua", raya, dict(alza=0.20), "obsidiana", "C", 0.30),
    R_("caballito_a", "Caballito de mar", caballito, dict(), "bronce", "G", 2.6), R_("caballito_b", "Caballito de jade", caballito, dict(rizo=1.1), "jade", "C", 0.36), R_("caballito_c", "Caballito de vidrio", caballito, dict(rizo=0.95), "vidrio_mar", "M", 0.80),
    R_("aros_a", "Órbitas", aros, dict(), "oro", "G", 2.8), R_("aros_b", "Cuatro lunas", aros, dict(n=4, g=0.024), "acero_espejo", "M", 0.85), R_("aros_c", "Astrolabio", aros, dict(n=5, g=0.018), "bronce", "C", 0.36),
    R_("celosia_a", "Esfera calada", celosia, dict(), "corten", "G", 2.0), R_("celosia_b", "Farol de arena", celosia, dict(n=160, g=0.36), "alabastro", "M", 0.62), R_("celosia_c", "Panal", celosia, dict(n=70, g=0.40), "oro", "C", 0.24), R_("celosia_d", "Erosión", celosia, dict(n=230, g=0.37), "ceramica", "C", 0.28),
    R_("torre_a", "Columna que gira", torre, dict(), "travertino", "G", 3.8), R_("torre_b", "Huso", torre, dict(lados=3, giro=2.6, talle=0.45), "corten", "G", 4.2), R_("torre_c", "Obelisco blando", torre, dict(lados=5, giro=3.2, talle=0.2), "marmol_negro", "M", 1.0), R_("torre_d", "Vértebra", torre, dict(lados=2, giro=4.2, talle=0.3), "teca", "M", 1.05),
    R_("vaina_a", "Semilla", vaina, dict(), "terracota", "G", 2.2), R_("vaina_b", "Cacao", vaina, dict(costillas=10, panza=0.9), "cobre", "M", 0.80), R_("vaina_c", "Semilla abierta", vaina, dict(costillas=8, abre=1.0, panza=1.1), "teca", "M", 0.90), R_("vaina_d", "Botón", vaina, dict(costillas=12, panza=1.2), "ceramica_celadon", "C", 0.28), R_("vaina_e", "Ciruela", vaina, dict(costillas=6, panza=1.25), "vidrio_ambar", "C", 0.26),
    R_("medusa_a", "Medusa", medusa, dict(), "vidrio_mar", "M", 0.95), R_("medusa_b", "Medusa de luz", medusa, dict(brazos=12), "alabastro", "C", 0.40), R_("medusa_c", "Deriva", medusa, dict(brazos=7), "bronce_patina", "G", 2.5),
    R_("luna_a", "Creciente", luna, dict(), "marmol", "G", 2.6), R_("luna_b", "Luna llena", luna, dict(fase=0, crater=44), "yeso", "M", 0.85), R_("luna_c", "Luna de oro", luna, dict(fase=0.20, crater=14), "oro", "C", 0.32),
    R_("puerta_a", "Puerta de la luna", puerta_luna, dict(), "basalto", "G", 3.6), R_("puerta_b", "Umbral", puerta_luna, dict(hueco=0.22, ancho=0.34), "corten", "G", 3.2), R_("puerta_c", "Ventana al mar", puerta_luna, dict(hueco=0.25, ancho=0.36), "alabastro", "C", 0.34),
    R_("arcos_a", "Ecos", arcos, dict(), "corten", "G", 3.0), R_("arcos_b", "Arcoíris de cobre", arcos, dict(n=6, giro=0.18), "cobre", "M", 0.75), R_("arcos_c", "Reverberación", arcos, dict(n=5, giro=0.5), "laca_coral", "G", 2.6),
    R_("discos_a", "Campana de viento", discos, dict(), "bronce", "G", 3.4), R_("discos_b", "Pulso", discos, dict(n=13, onda=0.16), "acero_espejo", "M", 0.95), R_("discos_c", "Trompo", discos, dict(n=11, onda=0.10), "teca", "C", 0.36),
    R_("erizo_a", "Erizo", erizo, dict(), "ceramica_celadon", "M", 0.55), R_("erizo_b", "Erizo de sal", erizo, dict(gajos=8, aplasta=0.70), "yeso", "C", 0.22), R_("erizo_c", "Gran erizo", erizo, dict(gajos=10, aplasta=0.82), "terracota", "G", 1.6),
    R_("felino_a", "Jaguar en calma", felino, dict(), "marmol_negro", "G", 1.5), R_("felino_b", "Jaguar pequeño", felino, dict(cabeza=0.5), "bronce", "C", 0.24), R_("felino_c", "Siesta", felino, dict(cabeza=0.1), "travertino", "M", 0.55),
    R_("tortuga_a", "Caguama", tortuga, dict(), "bronce_patina", "G", 1.9), R_("tortuga_b", "Regreso", tortuga, dict(nada=0.4), "jade", "C", 0.28), R_("tortuga_c", "Tortuga de barro", tortuga, dict(nada=0.15), "terracota", "M", 0.60),
    R_("rostro_a", "Pensar en el viento", rostro_viento, dict(), "corten", "G", 3.4), R_("rostro_b", "Lo que se lleva el aire", rostro_viento, dict(capas=13), "marmol", "M", 0.85), R_("rostro_c", "Perfil", rostro_viento, dict(capas=7), "terracota", "C", 0.36),
]


REPERTORIO += salas.todas()                                                      # la colección nueva: una función por pieza, en salas/


# ── De volumen a malla ────────────────────────────────────
def esculpe(e):
    from skimage.measure import marching_cubes
    import fast_simplification as fs
    r = np.random.default_rng(zlib.crc32(e["id"].encode())); B, d = e["f"](r, **e["a"]); d = nd.gaussian_filter(np.pad(np.nan_to_num(d.astype(np.float32), nan=1.0), 2, constant_values=0.05), 0.6)
    lab, n = nd.label(d < 0)
    if n > 1: s = nd.sum_labels(np.ones_like(d), lab, range(1, n + 1)); chicos = np.isin(lab, 1 + np.nonzero(s < s.max() * 0.004)[0]); d = np.where(chicos, 0.02, d)       # migajas fuera
    v, f, _, _ = marching_cubes(d, 0.0); f = f[:, ::-1]; gr = np.stack([nd.gaussian_filter(d, 0.7, order=[int(k == j) for k in range(3)]) for j in range(3)])
    a3 = v[f]; vol = np.einsum("ij,ij->i", a3[:, 0], np.cross(a3[:, 1], a3[:, 2])).sum()
    if vol < 0: f = f[:, ::-1]
    m = lambda c, p, o=1: nd.map_coordinates(c, p.T, order=o, mode="nearest"); mallas = []
    lejos = [nd.gaussian_filter(d, s) for s in (3.0,)][0]
    vv, ff = v.astype(np.float32), f.astype(np.int32)
    for obj, agg in ((dict(G=12000, M=9000, C=5500)[e["talla"]], 5), (700, 7)):              # la de lejos sale de la de cerca
        q = 1 - obj / len(ff); vv, ff = fs.simplify(vv, ff.astype(np.int32), min(q, 0.995), agg=agg) if q > 0 else (vv, ff)
        N = np.stack([m(g, vv) for g in gr], -1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; ao = np.zeros(len(vv))
        for paso, w in ((3, 0.30), (7, 0.30), (14, 0.25), (24, 0.15)): ao += w * np.clip(m(d, vv + N * paso) / (paso * B.h) * 1.15, 0, 1)
        canto = np.clip(0.5 + (m(lejos, vv) - m(d, vv)) / B.h * 0.55, 0, 1); gro = np.zeros(len(vv)); dentro = np.ones(len(vv), bool)
        for k in range(1, 26): dentro &= m(d, vv - N * k * 1.4) < 0; gro += dentro
        z = (vv - 2) * B.h + B.o; ao *= 0.55 + 0.45 * np.clip(0.5 + 0.5 * N[:, 2] + 2.5 * z[:, 2], 0, 1)
        mallas.append((z.astype(np.float32), N.astype(np.float32), ff.astype(np.uint32), np.stack([ao, canto, gro / 25, np.ones(len(vv))], -1)))
    z0 = min(k[0][:, 2].min() for k in mallas); H = max(k[0][:, 2].max() for k in mallas) - z0
    return [((p - [0, 0, z0]) / H, n, f, c) for p, n, f, c in mallas]


def guarda(ruta, mallas, fino=True):
    """GLB mínimo, cuantizado (KHR_mesh_quantization), Y arriba. fino=False redondea un poco más (posición a 1/4096, sombra a 1/32): no se nota y pesa menos."""
    rejilla, *paso = (32767, 1, 1) if fino else (4095, 2, 8); redondea = lambda a, p, tope: np.clip(np.round(a / p) * p, -tope, tope)
    bufs, vistas, acc, nodos, ms, off = [], [], [], [], [], 0
    def mete(a, destino):
        nonlocal off
        b = a.tobytes(); b += b"\0" * (-len(b) % 4); bufs.append(b); vistas.append(dict(buffer=0, byteOffset=off, byteLength=len(b), target=destino)); off += len(b); return len(vistas) - 1
    for nombre, (p, n, f, c) in zip(("cerca", "lejos"), mallas):
        P = np.stack([p[:, 0], p[:, 2], -p[:, 1]], -1); N = np.stack([n[:, 0], n[:, 2], -n[:, 1]], -1); lo, hi = P.min(0), P.max(0); ce, me = (lo + hi) / 2, float((hi - lo).max() / 2) * 1.0001; Q = np.round((P - ce) / me * rejilla).astype(np.int16); Q4 = np.zeros((len(Q), 4), np.int16); Q4[:, :3] = Q; N4 = np.zeros((len(Q), 4), np.int8); N4[:, :3] = redondea(N * 127, paso[0], 127)
        color = np.round(c * 255); color[:, :3] = redondea(color[:, :3], paso[1], 255); color = color.astype(np.uint8)
        ind = f.ravel().astype(np.uint16 if len(P) < 65536 else np.uint32); b = [mete(Q4, 34962), mete(N4, 34962), mete(color, 34962), mete(ind, 34963)]; vistas[b[0]]["byteStride"] = 8; vistas[b[1]]["byteStride"] = 4; vistas[b[2]]["byteStride"] = 4; a0 = len(acc)
        acc += [dict(bufferView=b[0], componentType=5122, normalized=True, count=len(P), type="VEC3", min=(Q.min(0) / 1).astype(int).tolist(), max=Q.max(0).astype(int).tolist()), dict(bufferView=b[1], componentType=5120, normalized=True, count=len(P), type="VEC3"), dict(bufferView=b[2], componentType=5121, normalized=True, count=len(P), type="VEC4"), dict(bufferView=b[3], componentType=5123 if ind.dtype == np.uint16 else 5125, count=len(ind), type="SCALAR")]
        ms.append(dict(name=nombre, primitives=[dict(attributes=dict(POSITION=a0, NORMAL=a0 + 1, COLOR_0=a0 + 2), indices=a0 + 3)])); nodos.append(dict(name=nombre, mesh=len(ms) - 1, translation=[float(x) for x in ce], scale=[me * 32767 / rejilla] * 3))
    j = json.dumps(dict(asset=dict(version="2.0", generator="taller de la isla"), extensionsUsed=["KHR_mesh_quantization"], extensionsRequired=["KHR_mesh_quantization"], scene=0, scenes=[dict(nodes=[0, 1])], nodes=nodos, meshes=ms, accessors=acc, bufferViews=vistas, buffers=[dict(byteLength=off)]), separators=(",", ":")).encode(); j += b" " * (-len(j) % 4); b = b"".join(bufs)
    ruta.write_bytes(struct.pack("<III", 0x46546C67, 2, 28 + len(j) + len(b)) + struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(b), 0x004E4942) + b); glb.comprime(ruta)


def ficha(e, mallas):
    """Lo que el mundo necesita saber de una pieza antes de bajarla: r es su radio y rb el de su apoyo, ambos para 1 de alto."""
    p = mallas[0][0]; lejos = np.hypot(p[:, 0], p[:, 1]); d = {k: e[k] for k in ("id", "t", "m", "talla", "alto")} | dict(r=round(float(lejos.max()), 3), rb=round(float(lejos[p[:, 2] < 0.05].max()), 3))
    d["fo"] = round(float(max(p[:, 1].max(), 0.05)), 3)                       # cuánto sale por detrás, para saber si cabe junto a un muro
    if "sala" not in e: return d
    return d | ({"mv": 1} if (np.round(mallas[0][3][:, 3] * 255) < 240).any() else {}) | {k: e[k] for k in ("idea", "tema") if e[k]}      # mv: algo se mueve


def una(k):
    e = REPERTORIO[k]; t = time.time()
    try:
        ruta = SAL / f"{e['id']}.glb"; q = 1.0
        while True:
            ms = taller.esculpe(e, q) if "sala" in e else esculpe(e); guarda(ruta, ms, "sala" not in e); pesa = ruta.stat().st_size / 1024
            if "sala" not in e or pesa <= taller.PESO[e["talla"]] or q < 0.4: break
            q *= 0.88
        return ficha(e, ms), f"{'/'.join(str(len(m[2])) for m in ms)} triángulos, {pesa:.0f} KB (finura {q:.2f}), {time.time() - t:.1f} s"
    except Exception as err:
        return dict(id=e["id"], error=repr(err)), " ← ".join(x.strip().split("\n")[0].split("/")[-1] for x in traceback.format_exc().strip().split("\n")[-6:-1:2])


if __name__ == "__main__":
    SAL.mkdir(parents=True, exist_ok=True); ruta = SAL / "indice.json"; ind = {d["id"]: d for d in json.loads(ruta.read_text())} if ruta.exists() else {}
    pide = [a for a in sys.argv[1:] if not a.startswith("-")]; ks = [k for k, e in enumerate(REPERTORIO) if not pide or pide == ["nuevas"] and e["id"] not in ind or {e["id"], e["id"].split("_")[0], e.get("sala")} & set(pide)]; mal = 0
    with ProcessPoolExecutor(1) as ex:
        for d, nota in ex.map(una, ks): print("✗" if "error" in d else "✓", d["id"], d.get("error", ""), nota, flush=True); mal += "error" in d; ind.update({} if "error" in d else {d["id"]: d})
    ruta.write_text("[" + ",\n".join(json.dumps(ind[e["id"]], ensure_ascii=False, separators=(",", ":")) for e in REPERTORIO if e["id"] in ind) + "]\n"); print(len(ind), "esculturas de", len(REPERTORIO)); sys.exit(1 if mal else 0)
