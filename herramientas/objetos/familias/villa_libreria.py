# RLR · Isla La Encantada — Ricardo López Reyero
# Familia VILLA, tercera parte: el librero, la mesa de juegos y el arte (cuadros enmarcados, tapiz y escultura).
import math

import numpy as np

from lib import PI, circulo, mezcla, rect_redondo
from familias import villa_forma as F
from familias.villa import ATLAS, CUADROS, IMP, _cosa, _cuerpo, _de_pie, _impresa, _libro

_RLR = "Ricardo López Reyero"
lib_ = _cosa("librero")
TONOS_LIBRO = ("#ddd5c3", "#33464f", "#a9674a", "#c2a06a", "#66735c", "#6e3a36", "#e6dcc6", "#3c3b3a", "#93a39a", "#a8855f", "#2b4550", "#e9e2d2")


def _tejuelo(o, g, f, h, k):
    """El título, a lo largo del lomo y doblado con él; se lee de arriba abajo."""
    al = min(g * 0.86, 0.030); L = min(al * 6.25, h * 0.66); al = L / 6.25; u0, v0, u1, v1 = ATLAS.uv(f"lomo_{int(F.azar(k, 21) * 24) % 24}"); m = 4 if o.fino else 1; zc = h * 0.52; P, U = [], []
    for i in range(m + 1):
        x = al * (i / m - 0.5); y = f / 2 - 0.0045 + 0.0045 * math.sqrt(max(0.0, 1 - (2 * x / g) ** 2)) + (0.0004 if o.fino else 0.0006)
        for s in (-1, 1): P.append((x, y, zc + s * L / 2)); U.append((u1 if s < 0 else u0, v0 + (v1 - v0) * i / m))
    o.malla(np.array(P), np.array([t for i in range(m) for q in [2 * i] for t in ((q, q + 1, q + 3), (q, q + 3, q + 2))]), IMP, None, 180, np.array(U))


def _tomo(o, g, f, h, c, k):
    """Libro parado, el lomo hacia +Y: pastas que vuelan sobre las hojas, lomo redondo con nervios y su tejuelo con título."""
    osc = F.azar(k, 8) > 0.28; oro = "#c8a35a" if sum(mezcla(c, c, 0)) < 1.9 else "#5a4632"
    if not o.fino:
        P = [(g / 2, -f / 2), (g / 2, f / 2 - 0.004), (0, f / 2), (-g / 2, f / 2 - 0.004), (-g / 2, -f / 2)]
        o.extrusion(P, h, "papel", c, suave=55)
        with o.en(0, -0.004, h + 0.0002): o.lamina(g - 0.006, f - 0.012, "papel", "#e3d8c0")
        if osc:
            _tejuelo(o, g, f, h, k)
        return
    p = 0.0022; n = 5; yl = f / 2 - 0.0045
    lomo = [((g / 2) * math.cos(a), yl + 0.0045 * math.sin(a)) for a in [PI * i / n for i in range(n + 1)]]; den = [((g / 2 - p) * math.cos(a), yl - 0.001 + 0.0030 * math.sin(a)) for a in [PI * i / n for i in range(n + 1)]]
    o.extrusion([(g / 2, -f / 2)] + lomo + [(-g / 2, -f / 2), (-g / 2 + p, -f / 2)] + den[::-1] + [(g / 2 - p, -f / 2)], h, "papel", c, bisel=0.0004, suave=40)
    with o.en(0, 0, 0.003): F.apila(o, [(g - 2 * p, f - 0.010, 0.0005, 0, 0, 0.0005), (g - 2 * p, f - 0.010, 0.0005, h - 0.006, 0, 0.0005)], "papel", mezcla("#e3d8c0", "#cdbd9c", F.azar(k, 9)), 1)
    F.hilo(o, [(-g / 2 + p, yl - 0.001, h - 0.0024), (0, yl + 0.0016, h - 0.0018), (g / 2 - p, yl - 0.001, h - 0.0024)], 0.0012, "papel", 3, ("#a8573f", "#e6dcc6", "#33464f")[k % 3], 1)      # la cabezada
    cinta = lambda z, dz, mat, cc, w=0.96: o.malla(np.array([(x * w * 1.012, yl + (y - yl) * 1.05 + 0.0003, zz) for zz in (z, z + dz) for x, y in lomo[::1]]), np.array([t for i in range(n) for t in ((i, i + 1, n + 2 + i), (i, n + 2 + i, n + 1 + i))]), mat, cc, 180)
    if osc:
        _tejuelo(o, g, f, h, k)
        for z in (h * 0.10, h * 0.10 + 0.004, h * 0.92, h * 0.92 + 0.004): cinta(z, 0.0009, "papel", oro)
    else:
        for z in (0.14, 0.32, 0.50, 0.68, 0.86): F.hilo(o, [(x * 1.0, y + 0.0004, h * z) for x, y in lomo[1:-1:2]], 0.0013, "papel", 4, mezcla(c, "#000000", 0.10), 1)


def _fila(o, ancho, semilla, tonos=TONOS_LIBRO, acostados=0.0):
    """Libros parados a lo largo de X (lomo hacia +Y): cada uno con su alto, grueso y color; donde falta uno, el vecino se recuesta."""
    x, k, ant = -ancho / 2, semilla, 0.2
    r = lambda n: math.modf(abs(math.sin((k + 1) * 12.99 + n * 78.23) * 43758.54))[0]
    while x < ancho / 2 - 0.02:
        g, h, f = 0.02 + 0.028 * r(1), 0.2 + 0.09 * r(2), 0.15 + 0.045 * r(3); g = min(g, ancho / 2 - x); c = tonos[int(r(4) * len(tonos)) % len(tonos)]
        t = math.radians(9) if (k - semilla) % 9 == 7 and x + 0.10 < ancho / 2 else 0.0; cor = min(ant, h) * math.tan(t)                  # se apoya en el de la izquierda
        with o.en(x + cor + g / 2 * math.cos(t), 0.09 - f / 2 - 0.004 * r(6), g / 2 * math.sin(t), ry=-math.degrees(t)): _tomo(o, g - 0.0012, f, h, c, k)
        x += cor + g / max(0.9, math.cos(t)) + (0.002 if t else 0.0); k += 1; ant = h


@lib_("libros_fila", "Fila de libros de 60 cm", "librero", 800, None)
def libros_fila(o):
    _fila(o, 0.6, 3)


@lib_("libros_fila_dos", "Fila de libros de 40 cm", "librero", 620, None)
def libros_fila_dos(o):
    _fila(o, 0.4, 41)


@lib_("libros_fila_clara", "Fila de libros forrados en tonos crudos", "librero", 620, None)
def libros_fila_clara(o):
    _fila(o, 0.42, 17, ("#d8d0bf", "#cabfa8", "#e6dfcf", "#b9aa8e", "#dfd4bd"))


@lib_("libros_acostados", "Pila de libros acostados con una piedra encima", "librero y consola", 420)
def libros_acostados(o):
    z = 0
    for i, (w, l, g, c) in enumerate(((0.2, 0.27, 0.034, "#33464f"), (0.19, 0.25, 0.026, "#a9674a"), (0.18, 0.24, 0.03, "#ddd5c3"), (0.16, 0.21, 0.022, "#66735c"))):
        with o.en(0.004 * (i % 2), 0, z, rz=90 + 5 * math.sin(i * 2)): _libro(o, l * 0.8, w * 1.25, g, c, k=i)
        z += g
    with o.en(0.012, -0.004, z, rz=25): F.canto(o, 0.040, 0.036, "piedra_obj", "#77736b", 2, 0.78)


@lib_("sujetalibros", "Sujetalibros de travertino y latón", "a los lados de una fila de libros", 260)
def sujetalibros(o):
    """Dos cuartos de rueda de travertino montados en una escuadra de latón que se mete bajo los libros."""
    n = 26 if o.fino else 8
    for s in (0, 180):
        with o.en(0, 0, 0, rz=s):
            with o.en(0.212, 0, 0): F.bloque(o, 0.150, 0.092, 0.0022, 0.004, "laton", None, 0.0008, 2)
            with o.en(0.200, 0, 0): o.caja(0.0022, 0.092, 0.125, "laton")
            with o.en(0.2015, 0.040, 0.0022, rx=90): o.extrusion([(0, 0)] + [(0.082 * math.cos(a), 0.140 * math.sin(a)) for a in [i * PI / 2 / n for i in range(n + 1)]], 0.080, "piedra_obj", "#cdbfa5", fondo=True, bisel=0.0025 if o.fino else 0.0, suave=30)


@lib_("globo_terraqueo", "Globo terráqueo en pie de latón", "librero y oficina", 780, None)
def globo_terraqueo(o):
    _cuerpo(o, [(0.082, 0), (0.0870, 0.002), (0.0870, 0.010), (0.083, 0.014), (0.060, 0.018), (0.030, 0.026), (0.016, 0.038), (0.0135, 0.044)], "madera_obj", 20, "nogal")
    _cuerpo(o, [(0.0135, 0.042), (0.0165, 0.046), (0.0165, 0.050), (0.0090, 0.055), (0.0070, 0.066), (0.0100, 0.072)], "laton", 10)
    with o.en(0, 0, 0.215, ry=23):
        n, m = (56, 30) if o.fino else (18, 10); P, T, U = [], [], []; u0, v0, u1, v1 = ATLAS.uv("globo_papel")
        for j in range(m + 1):
            for i in range(n + 1):
                a, b = 2 * PI * i / n, PI * j / m
                P.append((0.125 * math.sin(b) * math.cos(a), 0.125 * math.sin(b) * math.sin(a), 0.125 * math.cos(b))); U.append((u0 + (u1 - u0) * i / n, v1 + (v0 - v1) * j / m if v1 > v0 else v0 + (v1 - v0) * (1 - j / m)))
        for j in range(m):
            for i in range(n):
                q = j * (n + 1) + i; T += [(q, q + n + 1, q + n + 2), (q, q + n + 2, q + 1)]
        o.malla(np.array(P), np.array(T), IMP, suave=180, uv=np.array(U))
        k = 60 if o.fino else 14; an = [PI * i / k for i in range(k + 1)]                # medio meridiano: cinta de latón graduada
        for r0, r1, y0, y1 in ((0.1375, 0.1375, 0.0045, -0.0045), (0.1455, 0.1455, -0.0045, 0.0045), (0.1375, 0.1455, -0.0045, -0.0045), (0.1455, 0.1375, 0.0045, 0.0045)):
            F.tela(o, lambda u, v: ((r0 + (r1 - r0) * v) * math.sin(PI * u), y0 + (y1 - y0) * v, (r0 + (r1 - r0) * v) * math.cos(PI * u)), np.linspace(0, 1, k + 1), (0, 1), "laton", voltea=True)
        for s in (0, 180):
            with o.en(rx=s):
                with o.en(0, 0, 0.123): F.torno(o, [(0.0065, 0), (0.0065, 0.003), (0.0030, 0.005), (0.0030, 0.020), (0.0062, 0.0215), (0.0062, 0.0245), (0.0030, 0.029), (0, 0.030)], "laton", 8)
        if o.fino:
            for i in range(1, 36):
                a = PI * i / 36; L = 0.0030 if i % 3 else 0.0055
                with o.en(0.1457 * math.sin(a), 0, 0.1457 * math.cos(a), ry=math.degrees(a)): o.caja(0.0007, L, 0.0004, "laton")


@lib_("reloj_arena", "Reloj de arena de latón", "librero y escritorio", 780)
def reloj_arena(o):
    for z, s in ((0, 1), (0.200, -1)):
        with o.en(0, 0, z, rx=0 if s > 0 else 180): _cuerpo(o, [(0.042, 0), (0.0465, 0.0012), (0.0475, 0.0040), (0.0455, 0.0072), (0.0400, 0.0085), (0.0320, 0.0110), (0, 0.0112)], "laton", 18)
    with o.en(0, 0, 0.1995): _cuerpo(o, [(0.042, 0), (0.0, 0.0006)], "laton", 18)
    for i in range(3):
        a = i * 2.094
        with o.en(0.0385 * math.cos(a), 0.0385 * math.sin(a), 0.006): F.torno(o, [(0.0034, 0), (0.0040, 0.012), (0.0023, 0.020), (0.0027, 0.060), (0.0044, 0.094), (0.0027, 0.128), (0.0023, 0.168), (0.0040, 0.176), (0.0034, 0.188)], "laton", 6 if o.fino else 5)
    _cuerpo(o, [(0.0240, 0.0110), (0.0290, 0.0220), (0.0305, 0.0420), (0.0260, 0.0680), (0.0130, 0.0880), (0.0040, 0.0975), (0.0032, 0.1000), (0.0040, 0.1025), (0.0130, 0.1120), (0.0260, 0.1320), (0.0305, 0.1580), (0.0290, 0.1780), (0.0240, 0.1890)], "cristal", 15, None, 180, 2)
    _cuerpo(o, [(0.0225, 0.0118), (0.0274, 0.0225), (0.0285, 0.0330), (0.0180, 0.0415), (0.0050, 0.0515), (0, 0.0530)], "comida", 14, "#cfb184", 60)
    _cuerpo(o, [(0.0022, 0.1015), (0.0105, 0.1120), (0.0235, 0.1320), (0.0272, 0.1430), (0.0160, 0.1395), (0, 0.1330)], "comida", 14, "#cfb184", 60)
    o.tubo([(0, 0, 0.050), (0, 0, 0.103)], 0.0007, "comida", 3, "#d9be94", tapas=False)


@lib_("velero_modelo", "Modelo de velero en su base", "librero y consola", 620)
def velero_modelo(o):
    """Balandro de astillero: casco tingladillo, cubierta de duela, botavara, velas con viento y su jarcia."""
    F.bloque(o, 0.2, 0.06, 0.016, 0.005, "madera_obj", "nogal", 0.003, 1)
    for x in (-0.055, 0.055):
        with o.en(x, 0, 0.0155): F.torno(o, [(0.0062, 0), (0.0062, 0.002), (0.0026, 0.004), (0.0026, 0.0350 + (0.0078 if o.fino and x > 0 else 0)), (0.0052, 0.0390 + (0.0078 if o.fino and x > 0 else 0)), (0.0052, 0.0450 + (0.0078 if o.fino and x > 0 else 0))], "laton", 8)
    B = lambda v: 0.0335 * math.sin(PI * min(1, 0.17 + 0.83 * v)) ** 0.72 * (1 if v > 0.02 else 0.96); S = lambda v: 0.098 + 0.020 * (2 * v - 0.86) ** 2 + 0.007 * v ** 3; D = lambda v: 0.040 * math.sin(PI * min(1, 0.24 + 0.72 * v)) ** 0.8; X = lambda v: -0.155 + 0.325 * v
    vs = np.linspace(0, 0.995, 34) if o.fino else [0, 0.18, 0.45, 0.72, 0.9, 0.995]; us = np.linspace(0, 1, 29 if o.fino else 8)
    esc = lambda u: 0.0009 * (1 - (abs(2 * u - 1) * 7) % 1) if o.fino else 0
    F.tela(o, lambda u, v: (X(v) - 0.030 * (1 - abs(math.cos(PI * u))) * v ** 4, -(B(v) + esc(u)) * math.cos(PI * u), S(v) - D(v) * math.sin(PI * u) ** 0.85), us, vs, "madera_obj", lambda u, v: mezcla("teca", "#5a3a22", 0.30 if abs(u - 0.5) < 0.22 else 0.0), voltea=False, suave=60)
    F.tela(o, lambda u, v: (X(v), B(v) * (2 * u - 1) * 0.97, S(v) - 0.0030 + 0.0012 * (1 - (2 * u - 1) ** 2)), [0, 0.5, 1] if not o.fino else np.linspace(0, 1, 9), vs, "madera_obj", lambda u, v: mezcla("#c79a62", "#a97b48", (int(u * 8) % 2) * 0.6), voltea=True)
    P = [(X(0), -B(0) * math.cos(PI * u), S(0) - D(0) * math.sin(PI * u) ** 0.85) for u in us]; k = len(P); o.malla(np.array(P + [(X(0), 0, S(0))]), np.array([(k, i + 1, i) for i in range(k - 1)]), "madera_obj", "nogal", 0)       # el espejo de popa
    for s in (-1, 1): F.hilo(o, [(X(v), s * B(v), S(v)) for v in (np.linspace(0, 0.995, 14) if o.fino else (0, 0.25, 0.5, 0.78, 0.995))], 0.0015, "madera_obj", 4, "nogal", 1)
    with o.en(-0.045, 0, 0.0965): F.bloque(o, 0.070, 0.026, 0.013, 0.006, "madera_obj", "nogal", 0.003, 2, abajo=False)
    F.hilo(o, [(0.022, 0, 0.092), (0.022, 0, 0.27), (0.019, 0, 0.430)], [0.0034, 0.0030, 0.0014], "madera_obj", 6, "nogal", 1); F.hilo(o, [(0.022, 0, 0.128), (-0.138, 0.010, 0.126)], [0.0026, 0.0018], "madera_obj", 5, "nogal", 1); F.hilo(o, [(0.150, 0, 0.112), (0.205, 0, 0.122)], [0.0024, 0.0012], "madera_obj", 5, "nogal", 1)
    n = 16 if o.fino else 4
    for a, b, c, g in (((0.018, 0, 0.133), (-0.133, 0.010, 0.132), (0.016, 0, 0.415), 0.026), ((0.038, 0.0, 0.128), (0.196, 0, 0.125), (0.022, 0, 0.375), 0.022)):     # paños de vela, hinchados por el mismo viento
        a, b, c = (np.array(p, dtype=float) for p in (a, b, c)); sg = 1 if b[0] < a[0] else -1
        def f(u, v): q = (1 - v) * u * (1 + 0.18 * math.sin(PI * v) * (sg > 0)); return tuple(a + (b - a) * q + (c - a) * v + np.array([0, g * 4 * u * (1 - u) * (1 - v) ** 0.7 * (0.55 + 0.45 * math.sin(PI * min(1, v + 0.2))), 0]))
        F.tela(o, f, np.linspace(0, 1, n + 1), np.linspace(0, 0.995, n + 1), "textil", lambda u, v: mezcla("#e9e2d2", "#cfc4ae", 0.5 if o.fino and (v * 8) % 1 < 0.10 else 0.0))
        if o.fino: o.tubo([f(1, v) for v in np.linspace(0, 0.995, 14)], 0.0007, "textil", 4, "#cfc4ae"); o.tubo([f(u, 0) for u in np.linspace(0, 1, 10)], 0.0007, "textil", 4, "#cfc4ae")
    for p, q in (((0.019, 0, 0.425), (0.203, 0, 0.1225)), ((0.019, 0, 0.425), (-0.153, 0, 0.113)), ((0.020, 0.0, 0.36), (0.010, 0.031, 0.099)), ((0.020, 0.0, 0.36), (0.010, -0.031, 0.099)))[:4 if o.fino else 2]: o.tubo([p, q], 0.0005 if o.fino else 0.0008, "textil", 3, "#6a5a44", tapas=False)


@lib_("catalejo", "Catalejo de latón sobre trípode chico", "librero, oficina y balcón", 620)
def catalejo(o):
    for i in range(3):
        x, y = math.cos(i * 2.09), math.sin(i * 2.09); F.hilo(o, [(0.008 * x, 0.008 * y, 0.156), (0.048 * x, 0.048 * y, 0.080), (0.090 * x, 0.090 * y, 0.004), (0.0915 * x, 0.0915 * y, 0.0)], [0.0056, 0.0060, 0.0042, 0.0020], "madera_obj", 6, "nogal", 1)
        with o.en(0.0875 * x, 0.0875 * y, 0.0): o.cilindro(0.0056, 0.007, "laton", 7, bisel=0.0015)
    _cuerpo(o, [(0.008, 0.146), (0.0145, 0.149), (0.0145, 0.158), (0.0070, 0.162), (0.0065, 0.172)], "laton", 11)
    with o.en(0, 0, 0.18, rx=-78):
        for s in (-1, 1):
            with o.en(s * 0.0215, 0, 0.0, ry=90 * s): F.torno(o, [(0.0060, -0.002), (0.0060, 0.006), (0.0085, 0.007), (0.0085, 0.012), (0, 0.013)], "laton", 8)
        with o.en(0, 0, -0.15):
            _cuerpo(o, [(0, 0.003), (0.0095, 0.002), (0.0150, 0), (0.0182, 0.002), (0.0182, 0.010), (0.0160, 0.013), (0.0160, 0.088), (0.0205, 0.090), (0.0212, 0.093), (0.0212, 0.101), (0.0200, 0.103), (0.0200, 0.186), (0.0255, 0.188), (0.0268, 0.191), (0.0268, 0.202), (0.0248, 0.204), (0.0248, 0.300)], "laton", 15, suave=40)
            _cuerpo(o, [(0.0250, 0.204), (0.0256, 0.206), (0.0256, 0.296), (0.0250, 0.298)], "cuero", 15, "#5a3a26")
            _cuerpo(o, [(0.0252, 0.296), (0.0275, 0.299), (0.0300, 0.308), (0.0305, 0.326), (0.0318, 0.328), (0.0318, 0.334), (0.0290, 0.335), (0.0275, 0.322)], "laton", 15, suave=40)
            with o.en(0, 0, 0.322): F.torno(o, [(0.0278, 0), (0.016, 0.0028), (0, 0.0036)], "vidrio_oscuro", 13, suave=180)
            if o.fino: F.puntadas(o, [(0.0002, -0.0259, 0.207), (0.0002, -0.0259, 0.295)], "cuero", "#d9c39a", 0.0028, 0.0045, 0.0009, 0.0, (0, -1, 0))


@lib_("escalera_librero", "Escalera de nogal para el librero", "recargada en el librero", 420)
def escalera_librero(o):
    """Escalera de biblioteca: largueros de canto redondo, huellas encajadas, ganchos de latón arriba y ruedas abajo."""
    inc = math.degrees(math.atan2(0.5, 1.98))
    for s in (-1, 1):
        with o.en(s * 0.195, 0.5, 0.022, rx=inc, ry=0):
            with o.en(ry=-s * 0.85): F.apila(o, [(0.020, 0.052, 0.005, 0), (0.022, 0.056, 0.006, 0.004), (0.022, 0.056, 0.006, 2.030), (0.018, 0.048, 0.005, 2.040)], "madera_obj", "nogal", 1)
        F.hilo(o, [(s * 0.165, 0.010, 1.975), (s * 0.165, -0.012, 2.020), (s * 0.165, -0.034, 2.022), (s * 0.165, -0.044, 1.995)], 0.0055, "laton", 5, n=1)
        with o.en(s * 0.197, 0.502, 0.022, ry=90): 
            with o.en(0, 0, -0.008): o.cilindro(0.0215, 0.016, "satinado", 11, "#2a2a2a", fondo=True, bisel=0.002)
    for i in range(6):
        t = (i + 1) / 7
        with o.en(0, 0.5 * (1 - t), 2.0 * t): F.bloque(o, 0.375 - 0.055 * t, 0.082, 0.022, 0.004, "madera_obj", "nogal", 0.004, 1, fondo=True)
        if o.fino:
            for q in (-0.018, 0, 0.018):
                with o.en(0, 0.5 * (1 - t) + q, 2.0 * t + 0.0221): o.caja(0.30, 0.0022, 0.0006, "madera_obj", "#4a2e1c")


# ── Mesa de juegos ──────────────────────────────────────────────────────────────────────────────────────────
jue = _cosa("juegos")
_PIE = [(0.0125, 0), (0.0135, 0.0015), (0.0135, 0.0042), (0.0108, 0.0062), (0.0100, 0.0085)]
_PIEZA = {"peon": [(r * 0.85, z * 0.9) for r, z in _PIE] + [(0.0050, 0.0125), (0.0040, 0.0200), (0.0050, 0.0238), (0.0072, 0.0250), (0.0048, 0.0265), (0.0068, 0.0310), (0.0068, 0.0355), (0.0040, 0.0395), (0, 0.0405)],
          "alfil": _PIE + [(0.0056, 0.0140), (0.0044, 0.0270), (0.0052, 0.0320), (0.0085, 0.0335), (0.0050, 0.0352), (0.0074, 0.0420), (0.0072, 0.0480), (0.0036, 0.0545), (0.0020, 0.0560), (0.0024, 0.0585), (0, 0.0605)],
          "torre": _PIE + [(0.0076, 0.0130), (0.0068, 0.0290), (0.0074, 0.0330), (0.0106, 0.0355), (0.0108, 0.0440), (0.0082, 0.0440), (0.0080, 0.0400), (0, 0.0400)],
          "dama": _PIE + [(0.0066, 0.0150), (0.0050, 0.0380), (0.0058, 0.0440), (0.0098, 0.0458), (0.0060, 0.0480), (0.0068, 0.0540), (0.0108, 0.0640), (0.0082, 0.0648), (0.0050, 0.0670), (0, 0.0685)],
          "rey": _PIE + [(0.0068, 0.0150), (0.0052, 0.0410), (0.0060, 0.0470), (0.0102, 0.0490), (0.0062, 0.0512), (0.0072, 0.0580), (0.0104, 0.0680), (0.0092, 0.0702), (0.0040, 0.0730), (0, 0.0735)],
          "caballo": _PIE + [(0.0088, 0.0110), (0.0088, 0.0130), (0, 0.0132)]}
_LEJOS = {"peon": (1, 4, 6, 8, 11, 13), "alfil": (1, 4, 6, 8, 10, 15), "torre": (1, 4, 6, 8, 9, 12), "dama": (1, 4, 6, 8, 11, 14), "rey": (1, 4, 6, 8, 11, 14), "caballo": (1, 4, 7)}          # de lejos, seis puntos bastan para saber quién es quién
_CRIN = [(-0.0085, 0.0115), (0.0082, 0.0115), (0.0088, 0.0170), (0.0050, 0.0245), (0.0052, 0.0290), (0.0100, 0.0312), (0.0148, 0.0318), (0.0156, 0.0355), (0.0120, 0.0405), (0.0072, 0.0450), (0.0050, 0.0512), (0.0022, 0.0480), (-0.0030, 0.0470), (-0.0078, 0.0410), (-0.0102, 0.0320), (-0.0100, 0.0210)]


def _trebejo(o, p, c, g=0):
    _cuerpo(o, _PIEZA[p] if o.fino else [_PIEZA[p][i] for i in _LEJOS[p]], "madera_obj", 10 if o.fino else 5, c)
    if p == "caballo":
        with o.en(0, 0.0042, 0, rx=90, rz=0): 
            pts = [(x, z) for x, z in _CRIN]; o.extrusion(F.curva(pts, 3, True) if o.fino else [pts[i] for i in (0, 1, 3, 6, 7, 10, 13)], 0.0084, "madera_obj", c, bisel=0.0018 if o.fino else 0.0, fondo=True, suave=60)
    if p == "rey":
        for w, h, z in ((0.0022, 0.0100, 0.0730), (0.0076, 0.0022, 0.0770)):
            with o.en(0, 0, z): o.caja(w, 0.0022, h, "madera_obj", c)
    if o.fino and p in ("torre", "dama"):
        n, r, z = (6, 0.0095, 0.0438) if p == "torre" else (9, 0.0100, 0.0638)
        for i in range(n):
            with o.en(r * math.cos(2 * PI * i / n), r * math.sin(2 * PI * i / n), z, rz=360 * i / n): o.caja(0.0026, 0.0055, 0.0034, "madera_obj", c) if p == "torre" else o.esfera(0.0015, "madera_obj", 5, 4, c, z=0.0005)


@jue("ajedrez", "Ajedrez de olivo y ébano a media partida", "mesa de juegos y librero", 1500, (0.4, 0.4, 0.105))
def ajedrez(o):
    """Tablero taraceado de nogal y olivo; las piezas torneadas, en la posición de una partida de verdad."""
    F.bloque(o, 0.4, 0.4, 0.0195, 0.006, "madera_obj", "nogal", 0.0035, 1); n = 0.0425
    with o.en(0, 0, 0.0197): o.lamina(8 * n + 0.006, 8 * n + 0.006, "madera_obj", "#2f1e14")
    with o.en(0, 0, 0.0199): o.lamina(8 * n, 8 * n, "madera_obj", "#6a4329")
    for i in range(8):
        for j in range(8):
            if (i + j) % 2:
                with o.en((i - 3.5) * n, (j - 3.5) * n, 0.0201): o.lamina(n, n, "madera_obj", mezcla("#d3b483", "#c39f6a", F.azar(i, j)) if o.fino else "#cbaa77")
    pos = {"e": [("torre", 0, 0), ("caballo", 2, 2), ("alfil", 2, 0), ("rey", 4, 0), ("dama", 3, 0), ("torre", 7, 0)] + [("peon", x, y) for x, y in ((0, 1), (1, 1), (3, 3), (4, 3), (5, 1), (6, 1), (7, 2))],
           "o": [("torre", 0, 7), ("alfil", 5, 7), ("rey", 4, 7), ("dama", 3, 6), ("caballo", 5, 5), ("torre", 7, 7)] + [("peon", x, y) for x, y in ((0, 6), (1, 5), (2, 6), (3, 4), (5, 6), (6, 6))]}
    for lado, ps in pos.items():
        for q, (p, i, j) in enumerate(ps):
            with o.en((i - 3.5) * n + 0.0022 * math.sin(q * 3 + i), (j - 3.5) * n + 0.0022 * math.cos(q * 5 + j), 0.0201, rz=(90 if lado == "o" else -90) + 12 * math.sin(q * 2)): _trebejo(o, p, "#c9a878" if lado == "o" else "#2c221c")


@jue("backgammon_mesa", "Backgammon abierto con fichas y dados", "mesa de juegos", 1060, (0.52, 0.34, 0.05))
def backgammon_mesa(o):
    """Estuche de piel abierto: fieltro verde olivo, puntas de cuero incrustadas, barra, bisagras y cubiletes de fichas."""
    c = "#5f4230"; F.bloque(o, 0.52, 0.34, 0.012, 0.008, "cuero", c, 0.001, 1)
    with o.en(0, 0, 0.0124): o.lamina(0.506, 0.326, "terciopelo", "#5c6852")
    for x, y, w, l in ((0, -0.163, 0.52, 0.014), (0, 0.163, 0.52, 0.014), (-0.253, 0, 0.014, 0.312), (0.253, 0, 0.014, 0.312), (-0.0085, 0, 0.0155, 0.312), (0.0085, 0, 0.0155, 0.312)):
        with o.en(x, y, 0.0122 if o.fino else 0.010): F.bloque(o, w, l, 0.0360, 0.003, "cuero", c, 0.0028, 1) if o.fino else o.caja(w, l, 0.036, "cuero", c)
    paso = 0.0375; cx = lambda k: (0.0185 + paso * 0.5 + (k - 6) * paso) if k > 5 else -(0.0185 + paso * 0.5 + (5 - k) * paso)
    for s in (-1, 1):
        for k in range(12):
            P = [(cx(k) - paso * 0.44, s * 0.155, 0.0127), (cx(k) + paso * 0.44, s * 0.155, 0.0127), (cx(k), s * 0.030, 0.0127)]; o.malla(P if s < 0 else [P[1], P[0], P[2]], [(0, 1, 2)], "cuero", ("#d6c6a6", "#a1623f")[(k + (s > 0)) % 2], 0)
            if o.fino: F.puntadas(o, [(cx(k) - paso * 0.36, s * 0.150, 0.0129), (cx(k), s * 0.042, 0.0129), (cx(k) + paso * 0.36, s * 0.150, 0.0129)], "terciopelo", "#e9dfc6", 0.003, 0.0055, 0.0007)
    for k, (col, fila, cu) in enumerate(((0, 1, 4), (4, 1, 2), (6, 1, 4), (11, 1, 3), (0, -1, 3), (5, -1, 4), (7, -1, 2), (11, -1, 4))):
        for i in range(cu):
            with o.en(cx(col) + 0.0010 * math.sin(i * 3 + k), fila * (0.139 - i * 0.0292), 0.0129, rz=i * 40):
                cc = "#e6dcc4" if k % 2 else "#33261f"; F.torno(o, [(0.0128, 0), (0.0140, 0.0012), (0.0140, 0.0060), (0.0128, 0.0072), (0.0098, 0.0072), (0.0086, 0.0062), (0, 0.0064)] if o.fino else [(0.0140, 0), (0.0140, 0.0066), (0, 0.0072)], "satinado", 9, cc)
    for x, y, g, q in ((0.085, 0.004, 20, 5), (0.122, 0.016, 65, 3)):
        with o.en(x, y, 0.0128, rz=g): F.dado(o, 0.013, q)
    if o.fino:
        for y in (-0.105, 0.105):
            with o.en(0, y, 0.0482): F.bloque(o, 0.024, 0.030, 0.0012, 0.002, "laton", None, 0.0004, 1)
            with o.en(0, y + 0.015, 0.0494, rx=90): o.cilindro(0.0022, 0.030, "laton", 8, fondo=True)
    else:
        with o.en(0, 0, 0.0462): o.lamina(0.022, 0.030, "laton")


@jue("domino", "Dominó de hueso a media mano", "mesa de juegos y terraza", 1050)
def domino(o):
    def ficha(x, y, rz, a, b, pie=False):                                               # a = mitad de −Y (abajo si está parada), b = la otra
        with o.en(x, y, 0, rz=rz):
            with (o.en(0, 0.0045, 0.0245, rx=90) if pie else o.en()):
                l = 0.049 if pie else 0.050
                if o.fino:
                    F.bloque(o, 0.025, l, 0.0030, 0.0022, "satinado", "#4a3022", 0.0008, 2, fondo=True)
                    with o.en(0, 0, 0.0028): F.bloque(o, 0.025, l, 0.0062, 0.0022, "satinado", "#e8dec6", 0.0012, 2)
                else: o.caja(0.025, l, 0.009, "satinado", "#e8dec6")
                with o.en(0, 0, 0.0091):
                    with o.en(0, 0, 0.0001): o.lamina(0.0195, 0.0010, "satinado", "#5a4634")
                    for s, q in ((-1, a), (1, b)):
                        with o.en(0, s * 0.0124, 0): F.puntos(o, q, 0.0062, 0.0016)
                    if o.fino: F.torno(o, [(0.0016, 0), (0.0012, 0.0007), (0, 0.0009)], "satinado", 6, "#b89350")
    # la cadena casa número con número, como en una mano de verdad
    for x, y, rz, a, b in ((-0.13, 0, 90, 5, 3), (-0.078, 0, 90, 5, 5), (-0.026, 0, 90, 1, 5), (0.026, 0, 90, 6, 1), (0.066, 0.0125, 0, 6, 2), (0.066, 0.0645, 0, 2, 4), (0.105, 0.077, 90, 4, 4), (-0.17, 0.0125, 0, 3, 0), (-0.17, 0.0645, 0, 0, 6)): ficha(x, y, rz + 0.8 * math.sin(x * 90), a, b)
    for i, (a, b) in enumerate(((1, 2), (4, 6), (3, 3), (0, 5), (2, 6))): ficha(-0.06 + i * 0.03, -0.17 + 0.002 * math.sin(i * 2), 2 * math.sin(i * 4), a, b, True)
    for i, (a, b) in enumerate(((4, 1), (0, 2), (6, 3), (1, 1), (5, 4))): ficha(-0.06 + i * 0.03, 0.2 + 0.002 * math.sin(i * 3), 180 + 2 * math.sin(i * 5), a, b, True)


@jue("baraja_fichas", "Baraja, manos servidas y fichas de póquer", "mesa de juegos", 620)
def baraja_fichas(o):
    for k in range(6 if o.fino else 1):                                                 # el mazo, cortado y no del todo parejo
        h = 0.018 / (6 if o.fino else 1)
        with o.en(0.0008 * math.sin(k * 2.2), 0.0010 * math.cos(k * 1.7), k * h, rz=0.8 * math.sin(k * 3)): F.bloque(o, 0.06, 0.088, h, 0.004, "papel", ("#ece5d6", "#dfd6c3")[k % 2], 0.0, 2)
    _impresa(o, 0.058, 0.086, "carta_dorso", 0.0184)
    for i in range(5):                                                                  # la mano abierta en abanico
        with o.en(-0.13 + i * 0.021, -0.1 + 0.006 * math.sin(i * 0.8), 0.0006 * (i + 1), rz=20 - i * 10):
            _impresa(o, 0.06, 0.088, "carta_" + ("k", "q", "a", "j", "10")[i])
    for i, (x, y, c, n) in enumerate(((0.1, 0.02, "#a24a38", 8), (0.145, 0.03, "#33505c", 6), (0.115, 0.064, "#e3d9c2", 5), (0.16, -0.02, "#4f6a54", 3))):
        with o.en(x, y, 0):
            if not o.fino:
                F.torno(o, [(0.0195, 0), (0.0195, 0.0035 * n), (0, 0.0035 * n)], "satinado", 11, c)
                with o.en(0, 0, 0.0035 * n + 0.0002): F.torno(o, [(0.0125, 0), (0, 0.0001)], "satinado", 10, "#efe7d6")
                continue
            for k in range(n):
                with o.en(0.0006 * math.sin(k * 2.4 + i), 0.0006 * math.cos(k * 1.9 + i), 0.0035 * k, rz=k * 47):
                    F.torno(o, [(0.0190, 0), (0.0195, 0.0004), (0.0195, 0.0030), (0.0190, 0.0034), (0, 0.0034)], "satinado", 14, c)
                    for q in range(6):                                                  # insertos claros en el canto
                        P = [(r * math.cos(a), r * math.sin(a), z) for a in [q * PI / 3 + d for d in (-0.16, -0.05, 0.05, 0.16)] for r, z in ((0.01965, 0.0004), (0.01965, 0.0031), (0.0158, 0.0036))]
                        o.malla(P, [t for w in range(3) for e in (0, 1) for b in [w * 3 + e] for t in ((b, b + 3, b + 4), (b, b + 4, b + 1))], "satinado", "#efe7d6" if c != "#e3d9c2" else "#33505c", 40)
            with o.en(0, 0, 0.0035 * n + 0.0001):
                F.torno(o, [(0.0128, 0), (0, 0.0001)], "satinado", 12, "#efe7d6")
                with o.en(0, 0, 0.0002): F.aro(o, 0.0108, 0.0003, "satinado", 14, 3, c)


@jue("cubilete", "Cubilete de cuero con cinco dados", "mesa de juegos y barra", 420)
def cubilete(o):
    c = "#7d5236"; F.vasija(o, [(0.033, 0), (0.0350, 0.0015), (0.0362, 0.006), (0.0425, 0.092)], 0.0045, "cuero", 16, c, 0.010, dentro="#3a2c26")
    for z, r in ((0.004, 0.0366), (0.083, 0.0422)):
        with o.en(0, 0, z): F.torno(o, [(r, 0), (r + 0.0014, 0.0008), (r + 0.0016, 0.0075), (r + 0.0004, 0.0085)], "cuero", 16, mezcla(c, "#000000", 0.3))
    if o.fino:
        for z, r in ((0.0056, 0.0382), (0.0110, 0.0385), (0.0846, 0.0440), (0.0900, 0.0442)): F.puntadas(o, [(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, 2 * PI, 48)], "cuero", "#dcc79e", 0.0030, 0.0050, 0.0009, 0, (0, 0, 1))
        F.puntadas(o, [(0.0002, 0.0374, 0.013), (0.0002, 0.0424, 0.082)], "cuero", "#dcc79e", 0.0030, 0.0050, 0.0009, 0, (0, 1, 0))
    for i in range(5):
        with o.en(0.07 + 0.026 * (i % 3) + 0.004 * math.sin(i * 3), -0.02 + 0.03 * (i // 3) + 0.006 * i, 0, rz=i * 37 + 9): F.dado(o, 0.014, (5, 2, 6, 1, 3)[i])


@jue("torre_bloques", "Torre de bloques de madera", "mesa de juegos", 620)
def torre_bloques(o):
    for k in range(13):
        with o.en(0.0010 * math.sin(k * 1.9), 0.0010 * math.cos(k * 2.7), k * 0.0152, rz=90 * (k % 2) + 2.2 * math.sin(k * 2.2)):
            for i in range(3):
                if (k, i) in ((4, 1), (7, 0), (9, 1), (10, 2)): continue
                c = mezcla(("#c9a878", "#d2b588", "#b98f5e")[(i + k) % 3], "#8a6238", 0.18 * F.azar(k, i))
                with o.en((i - 1) * 0.0253, 0.014 if (k, i) == (6, 2) else 0.0012 * math.sin(k * 5 + i * 3), 0): F.bloque(o, 0.0246, 0.075, 0.0150, 0.0016, "madera_obj", c, 0.0012, 1, fondo=True) if o.fino else o.caja(0.0245, 0.075, 0.0148, "madera_obj", c)


# ── Arte ────────────────────────────────────────────────────────────────────────────────────────────────────
art = _cosa("arte")
#  celda → (id, nombre, ancho, alto, marco, maría luisa)
MARCOS = [
    ("marea", "cuadro_marea", "Óleo grande «Marea alta»", 1.2, 1.5, "madera_obj", "teca", 0),
    ("volcan", "cuadro_volcan", "Óleo «El guardián» con el volcán al atardecer", 1.6, 1.2, "madera_obj", "nogal", 0),
    ("azul", "cuadro_campos", "Lienzo de campos de color", 1.2, 1.6, "madera_obj", "ebano", 0),
    ("arcos", "cuadro_arcos", "Lámina «Arcos» en terracota", 0.8, 1.0, "madera_obj", "olivo", 0.09),
    ("lineas", "cuadro_lineas", "Dibujo a tinta «Corrientes»", 0.75, 1.0, "laton", None, 0.1),
    ("ola", "cuadro_ola", "Fotografía en blanco y negro «Rompiente»", 1.4, 0.91, "satinado", "#1c1c1e", 0.12),
    ("palmar", "cuadro_palmar", "Acuarela «El palmar»", 1.2, 0.9, "madera_obj", "teca", 0.09),
    ("peces", "cuadro_peces", "Grabado de cardumen", 0.8, 0.8, "madera_obj", "olivo", 0.07),
    ("mapa", "cuadro_isla", "Carta de navegación de la isla", 1.07, 1.0, "madera_obj", "nogal", 0.06),
]


def _cantos(o, w, h, pasos, mat, c):
    """Marco a inglete: `pasos` = [(cuánto entra, cuánto sale del muro), …] de afuera hacia adentro; las esquinas se cortan a 45°."""
    e = lambda i, y: [(-w / 2 + i, y, i), (w / 2 - i, y, i), (w / 2 - i, y, h - i), (-w / 2 + i, y, h - i)]; P, T = [], []
    for k in range(4):
        b = len(P); m = len(pasos)
        for i, y in pasos: r = e(i, y); P += [r[k], r[(k + 1) % 4]]
        T += [t for j in range(m - 1) for a in [b + 2 * j] for t in ((a, a + 3, a + 1), (a, a + 2, a + 3))]
    o.malla(np.array(P), np.array(T), mat, c, 35)


def _reg_cuadro(celda, id_, nombre, w, h, mat, c, luisa):
    @art(id_, nombre, "muros de la sala, la recámara y la galería", 80, None)
    def _f(o):
        """De pie, la espalda al muro (y = 0) y la base en z = 0. La lámina va hundida tras su maría luisa; el lienzo flota dentro del marco."""
        m, g = (0.024, 0.040) if luisa else (0.012, 0.050)
        _cantos(o, w, h, [(0, 0), (0, g), (m, g), (m, 0.018 if luisa else 0.010)] if not o.fino else [(0, 0), (0, g - 0.0025), (0.0008, g - 0.0008), (0.0025, g), (m - 0.0020, g), (m - 0.0006, g - 0.0006), (m, g - 0.0020), (m, 0.018 if luisa else 0.010)], mat, c)
        if luisa:
            e = m + luisa; b = 0.0035                                                   # cartón con su bisel blanco cortado a 45°
            _cantos(o, w, h, [(m - 0.001, 0.0230), (e - b, 0.0230)], "papel", "#ece6d9"); _cantos(o, w, h, [(e - b, 0.0230), (e, 0.0200)], "papel", "#faf7f0")
            _de_pie(o, w - 2 * e + 0.002, h - 2 * e + 0.002, "cuadro_" + celda, 0.0198, e - 0.001)
        else:
            e = m + 0.010
            with o.en(0, 0.012, h / 2, rx=90, rz=180): o.lamina(w - 2 * m, h - 2 * m, "papel", "#211c18")
            r = 0.0025 if o.fino else 0.0; _cantos(o, w, h, [(e, 0.012), (e, 0.042 - r), (e + r, 0.042)] if o.fino else [(e, 0.012), (e, 0.042)], "papel", "#d9cfbb")
            _de_pie(o, w - 2 * e - 2 * r, h - 2 * e - 2 * r, "cuadro_" + celda, 0.0421, e + r)


for _m in MARCOS:
    _reg_cuadro(*_m)


@art("tapiz_tejido", "Tapiz de lana tejido a mano con flecos", "muro de la recámara y del comedor", 790)
def tapiz_tejido(o):
    """Lana cruda con franjas en pico, unas lisas y otras de nudo gordo; cuelga de una vara de nogal y remata en flecos anudados."""
    with o.en(-0.55, 0.03, 1.22, ry=90): F.torno(o, [(0.006, 0), (0.016, 0.004), (0.018, 0.012), (0.013, 0.022), (0.0125, 0.55), (0.013, 1.078), (0.018, 1.088), (0.016, 1.096), (0.006, 1.1)], "madera_obj", 8, "nogal")
    cor = (0.10, 0.17, 0.205, 0.34, 0.375, 0.47, 0.60, 0.635, 0.76, 0.80, 0.90); col = ("#ded4bf", "#c9ad7e", "#ded4bf", "#a9674a", "#ded4bf", "#8c9a86", "#ded4bf", "#33464f", "#ded4bf", "#a9674a", "#c9ad7e", "#ded4bf"); gordo = (1, 5, 8)
    cual = lambda v: sum(v > x for x in cor); nu = 58 if o.fino else 6
    def f(u, v):
        e = math.sqrt((2 * u - 1) ** 2 + 0.018) - 0.06; z = 1.226 - (0.86 + 0.15 * (1 - e)) * v; y = 0.034 + 0.007 * math.sin(u * 17 + 1) * v
        if o.fino: k = cual(v); y += (0.0062 * abs(math.sin(u * PI * 34)) * abs(math.sin(v * PI * 74)) + 0.003) if k in gordo else 0.0016 * math.sin(u * PI * 29 * 2) * (1 if int(v * 88) % 2 else -1)
        return ((u - 0.5) * (0.96 + 0.008 * math.sin(v * 9)), y, z)
    F.tela(o, f, np.linspace(0, 1, nu + 1) if nu > 6 else [0, 0.25, 0.5, 0.75, 1], F.franjas(88 if o.fino else 3, cor), "textil", lambda u, v: mezcla(col[cual(v)], "#6a5a44", 0.12 * F.azar(int(u * 58), int(v * 88)) if o.fino else 0), voltea=True)
    for u in np.linspace(0.04, 0.96, 12 if o.fino else 0):                                # gazas que abrazan la vara
        x = f(u, 0)[0]; F.hilo(o, [(x, 0.036, 1.205), (x, 0.046, 1.222), (x, 0.030, 1.235), (x, 0.014, 1.220), (x, 0.030, 1.204)], 0.0030, "textil", 5, "#ded4bf", 1)
    n = 44 if o.fino else 16
    for i in range(n):
        u = (i + 0.5) / n; x, y, z = f(u, 1.0); L = 0.165 + 0.012 * math.sin(i * 2.7)
        if o.fino:
            for s in (-1, 0, 1): F.hilo(o, [(x, y, z + 0.004), (x + s * 0.0016, y, z - 0.022), (x + s * 0.0040 + 0.002 * math.sin(i * 1.7), y + 0.002 * s, z - L * 0.6), (x + s * 0.0062 + 0.004 * math.sin(i * 1.7), y, z - L)], 0.0013, "textil", 3, mezcla("#ded4bf", "#b7a888", F.azar(i, s + 1)), 1, tapas=False)
            with o.en(x, y, z - 0.020): o.esfera(0.0040, "textil", 6, 4, "#d3c8b0", z=0)
        else: o.malla(np.array([(x - 0.014, y, z), (x + 0.014, y, z), (x + 0.012, y, z - L), (x - 0.012, y, z - L)]), np.array([(0, 1, 2), (0, 2, 3)]), "textil", mezcla("#ded4bf", "#b7a888", 0.25 + 0.3 * (i % 2)), 0)


@art("escultura_bronce", "Escultura de bronce «Viento»", "pedestal de la galería, consola y jardín", 700)
def escultura_bronce(o):
    """Una sola hoja de bronce que gira sobre sí misma al subir, sobre un cubo de basalto."""
    F.bloque(o, 0.16, 0.16, 0.05, 0.004, "piedra_obj", "#3a3a3a", 0.002, 1)
    with o.en(0.018, 0, 0.049): F.torno(o, [(0.026, 0), (0.024, 0.0035), (0.012, 0.0045), (0, 0.0045)], "bronce", 12)
    def f(u, v):
        a = 2 * PI * u; g = -0.35 + 2.5 * v; w = 0.012 + 0.098 * math.sin(PI * min(1, 0.05 + 0.95 * v) ** 0.92) ** 1.15; t = 0.0085 + 0.0095 * math.sin(PI * v)
        x, y = w * math.cos(a), t * math.copysign(abs(math.sin(a)) ** 0.8, math.sin(a)) + 0.34 * w * (math.cos(a) ** 2 - 0.4); cx = 0.018 + 0.040 * math.sin(v * 3.1)
        return (cx + x * math.cos(g) - y * math.sin(g), x * math.sin(g) + y * math.cos(g), 0.050 + 0.556 * v)
    F.tela(o, f, np.linspace(0, 1, 41 if o.fino else 13), np.linspace(0, 1, 52 if o.fino else 13), "bronce")


@art("escultura_ave", "Ave de madera tallada", "librero y pedestal", 520)
def escultura_ave(o):
    """Garza tallada en una pieza de olivo: el cuello en S nace del pecho y la cola remata en filo; patas de latón, base de piedra."""
    _cuerpo(o, [(0.048, 0), (0.051, 0.002), (0.051, 0.017), (0.049, 0.0195), (0, 0.020)], "piedra_obj", 15, "#cfc4ae")
    for s, y in ((-1, 0.004), (1, -0.006)):
        F.hilo(o, [(s * 0.012, y, 0.018), (s * 0.0125, y + 0.002, 0.095), (s * 0.014, y - 0.002, 0.182)], [0.0021, 0.0026, 0.0034], "laton", 5, n=1)
        with o.en(s * 0.0122, y + 0.0015, 0.098): o.esfera(0.0040, "laton", 7, 5, z=0)
    w = "#c4a374"; F.lomo(o, [(0, -0.176, 0.160, 0.003, 0.003), (0, -0.120, 0.186, 0.020, 0.011), (0, -0.055, 0.206, 0.038, 0.030), (0, 0.010, 0.222, 0.043, 0.041), (0, 0.062, 0.244, 0.030, 0.033), (0, 0.088, 0.282, 0.0155, 0.0170), (0, 0.082, 0.322, 0.0108, 0.0112), (0, 0.068, 0.360, 0.0092, 0.0096), (0, 0.074, 0.395, 0.0094, 0.0100), (0, 0.098, 0.414, 0.0112, 0.0112), (0, 0.122, 0.411, 0.0060, 0.0066)], "madera_obj", lambda u, v: mezcla(w, "#8a6238", 0.25 * max(0.0, math.sin(v * 70)) if o.fino else 0), 8, 1 if not o.fino else 2)
    F.hilo(o, [(0, 0.112, 0.413), (0, 0.150, 0.407), (0, 0.200, 0.396)], [0.0052, 0.0032, 0.0008], "madera_obj", 5, "#33261f", 1)
    for s in (-1, 1):                                                                   # alas recogidas, apenas en relieve
        ala = F.lomo(o, [(s * 0.030, 0.052, 0.236, 0.002, 0.004), (s * 0.0425, 0.010, 0.230, 0.0045, 0.026), (s * 0.0380, -0.055, 0.206, 0.0042, 0.022), (s * 0.0180, -0.130, 0.178, 0.0030, 0.009), (s * 0.006, -0.190, 0.158, 0.0012, 0.0015)], "madera_obj", mezcla(w, "#6a4426", 0.28), 6, 1 if not o.fino else 2)
        if o.fino:
            with o.en(s * 0.0100, 0.103, 0.417): o.esfera(0.0016, "madera_obj", 6, 5, "#1c1512", z=0)
            u0 = 0.0 if s > 0 else 0.5                                                  # plumas grabadas: líneas que siguen la talla del ala
            for k in range(7): d = (k - 3) * 0.052; F.hilo(o, [ala((u0 + d * (1 - 0.35 * t)) % 1.0, 0.16 + 0.05 * abs(k - 3) / 3 + (0.70 - 0.05 * abs(k - 3)) * t) for t in np.linspace(0, 1, 9)], 0.00055, "madera_obj", 4, "#6a4426", 1)


@art("escultura_piedras", "Equilibrio de piedras de río", "baño, balcón y consola", 520)
def escultura_piedras(o):
    z = 0
    for i, (r, h, c) in enumerate(((0.075, 0.05, "#77736b"), (0.06, 0.042, "#98917f"), (0.045, 0.036, "#5f6263"), (0.03, 0.028, "#bdb4a2"), (0.02, 0.02, "#77736b"))):
        with o.en(0.004 * math.sin(z * 90), 0.003 * math.cos(i * 2.2), z, rz=i * 67): F.canto(o, r, h, "piedra_obj", c, i * 3 + 1, 0.84, 11 if i < 3 else 8)
        z += h * 0.97


@art("mascara_madera", "Máscara de madera pintada", "muro de la galería y del bar", 640)
def mascara_madera(o):
    """Máscara tallada en cedro: ceja y nariz de una sola línea, ojos rasgados, y sólo dos toques de color gastado."""
    def f(u, v, sobre=0.0):
        x = 2 * u - 1; w = 0.118 * math.sin(PI * min(1, 0.13 + 0.855 * v)) ** 0.62 + 0.004; e = 1 - x * x
        y = 0.074 * e ** 0.62 * (0.80 + 0.25 * math.sin(PI * v))
        ceja = 0.013 * math.exp(-((v - 0.655 - 0.035 * math.cos(x * 4.2)) / 0.026) ** 2) * (abs(x) < 0.86); nariz = (0.012 + 0.024 * max(0.0, 1 - abs(v - 0.44) / 0.16)) * math.exp(-(x / 0.115) ** 2) * (0.385 < v < 0.69) * min(1, (v - 0.385) / 0.02)
        ojo = 0.012 * sum(math.exp(-(((x - s * 0.40) / 0.21) ** 2 + ((v - 0.585) / 0.048) ** 2)) for s in (-1, 1)); poma = 0.007 * sum(math.exp(-(((x - s * 0.48) / 0.2) ** 2 + ((v - 0.44) / 0.07) ** 2)) for s in (-1, 1))
        boca = 0.012 * math.exp(-((x / 0.30) ** 2 + ((v - 0.245) / 0.052) ** 2)) + 0.007 * math.exp(-((x / 0.22) ** 2 + ((v - 0.09) / 0.05) ** 2))
        return (x * w, max(0.0, y + ceja + nariz - ojo + poma + boca) + sobre, 0.36 * v)
    m, n = (56, 72) if o.fino else (14, 15); us = [0.5 + 0.5 * math.sin((i / m - 0.5) * PI) * (0.62 + 0.38 * abs(2 * i / m - 1)) for i in range(m + 1)]
    if o.fino: F.tela(o, lambda u, v: (lambda p: (p[0] * (1 - v), p[1] * (1 - v), p[2] + 0.004 * math.sin(v * PI / 2)))(f(u, 1.0)), us, (0, 0.3, 0.6, 1), "satinado", "#6b4028", voltea=True)
    def tono(u, v):
        x = 2 * u - 1; c = mezcla("#8a5a3a", "#6b4028", 0.5 + 0.22 * math.sin(x * 46 + 5 * math.sin(v * 5 + x)) + 0.20 * math.sin(x * 19 + 3 * math.sin(v * 7)) if o.fino else 0.5)       # la veta, a lo largo
        return mezcla(c, "#cdb88e", 0.55 + 0.25 * F.azar(int(u * 56), int(v * 72)) if 0.86 < v < 0.895 else 0.0)
    F.tela(o, f, us, F.franjas(n, (0.86, 0.895)), "satinado", tono, voltea=True)
    en = lambda x, v, s=0.0010: f((x + 1) / 2, v, s)
    for s in (-1, 1):                                                                   # ojos rasgados y párpados
        F.tela(o, lambda u, v, s=s: en(s * 0.40 + 0.20 * (2 * u - 1), 0.582 + 0.006 * (2 * u - 1) * s + (2 * v - 1) * 0.021 * math.sqrt(max(0.0, 1 - (2 * u - 1) ** 2))), np.linspace(0, 1, 15 if o.fino else 5), (0, 0.5, 1) if o.fino else (0, 1), "satinado", "#17110e", voltea=True)
        F.hilo(o, [en(s * (0.40 + 0.22 * q), 0.606 + 0.004 * q * s - 0.018 * q * q, 0.0006) for q in (-1, -0.5, 0, 0.5, 1)], 0.0021, "satinado", 4, "#5a3522", 1)
        for k in range(3 if o.fino else 1): F.hilo(o, [en(s * (0.44 + 0.09 * k), 0.50 - 0.03 * k), en(s * (0.56 + 0.08 * k), 0.40 - 0.02 * k), en(s * (0.52 + 0.07 * k), 0.27)] if not o.fino else [en(s * (0.44 + 0.085 * k + 0.12 * math.sin(PI * q) + 0.05 * q), 0.485 - 0.025 * k - (0.205 - 0.025 * k) * q, 0.0002) for q in np.linspace(0, 1, 11)], 0.0013, "satinado", 4, "#a9674a", 1)
    F.tela(o, lambda u, v: en(0.24 * (2 * u - 1), 0.245 + 0.010 * (2 * u - 1) ** 2 + (2 * v - 1) * 0.011 * math.sqrt(max(0.0, 1 - (2 * u - 1) ** 2))), np.linspace(0, 1, 15 if o.fino else 5), (0, 1), "satinado", "#1f1410", voltea=True)
    for k in range(13 if o.fino else 5):                                                # rayos grabados en la frente
        x = -0.72 + 1.44 * k / (12 if o.fino else 4); F.hilo(o, [en(x * (0.62 + 0.23 * q), 0.745 - 0.05 * x * x + (0.10 + 0.05 * x * x) * q, 0.0002) for q in (np.linspace(0, 1, 7) if o.fino else (0, 1))], 0.0014, "satinado", 4, "#33464f" if k % 2 else "#c9ad7e", 1)


@art("ficha_sala", "Ficha técnica de la obra", "junto a cada cuadro de la galería", 40, (0.12, 0.004, 0.08))
def ficha_sala(o):
    with o.en(0, 0, 0.04, rx=-90): F.bloque(o, 0.12, 0.08, 0.004, 0.0008, "papel", "#efebe1", 0.0006, 1)
    _de_pie(o, 0.114, 0.074, "ficha_obra", 0.0043, 0.003)
