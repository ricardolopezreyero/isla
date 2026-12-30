# RLR · Isla La Encantada — Ricardo López Reyero
# Familia VILLA, quinta parte: terraza, alberca privada, snorkel, asador y azotea.
import math

import numpy as np

from lib import PI, circulo, mezcla, rect_redondo
from familias import villa_forma as F
from familias.mesa import _llama
from familias.villa import ATLAS, IMP, _cosa, _cuerpo, _hoja, _maceta
from familias.villa_recamara import _planta, _suela

_RLR = "Ricardo López Reyero"
alb = _cosa("alberca de villa")
MARINO, TURQUESA, CORAL, LINO, ARENA = "#33464f", "#5f9a9a", "#b96f54", "#ece6d9", "#cdb891"          # los cinco colores de la alberca


@alb("toallas_rollo", "Pirámide de toallas de alberca enrolladas", "deck y borde del jacuzzi", 840)
def toallas_rollo(o):
    for i in range(6):
        fila = 0 if i < 3 else 1 if i < 5 else 2; x = (i - 1) * 0.124 if fila == 0 else (i - 3.5) * 0.124 if fila == 1 else 0
        with o.en(x, 0.006 * math.sin(i * 2.4), fila * 0.105, rz=90): F.rollo(o, 0.0615, 0.4, "rizo", (LINO, "#8fb0ab", LINO)[i % 3], 2.2, 8, i)


@alb("cesto_toallas", "Cesto de fibra con toallas de alberca", "junto a los camastros", 1060)
def cesto_toallas(o):
    F.cesta(o, [(0.235, 0), (0.262, 0.03), (0.283, 0.22), (0.292, 0.43)], "#b08c58", "#8f6c3e", 16, 24, 18, labio=0.014)
    for s in (-1, 1): F.hilo(o, [(s * 0.283, -0.075, 0.400), (s * 0.300, -0.062, 0.455), (s * 0.306, 0, 0.480), (s * 0.300, 0.062, 0.455), (s * 0.283, 0.075, 0.400)], 0.0085, "mimbre", 5, "#8f6c3e", 1)
    for i in range(6):
        a, r = i * 1.257, 0.155 if i else 0
        with o.en(r * math.cos(a), r * math.sin(a), 0.20 + 0.012 * math.sin(i * 2.2), rz=i * 50, rx=5 * math.sin(i), ry=5 * math.cos(i * 2)):
            with o.en(0, 0, 0.17, ry=90):
                with o.en(0, 0, -0.068): F.rollo(o, 0.070, 0.34, "rizo", LINO if i % 2 else "#8fb0ab", 2.0, 7, i)


@alb("bloqueador", "Bloqueador y aceite de coco", "mesita entre camastros", 420)
def bloqueador(o):
    c = "#d9a860"
    with o.en(-0.035, 0, 0):
        cap = [(0.050, 0.027, 0.012, 0), (0.055, 0.032, 0.0145, 0.004), (0.055, 0.032, 0.0145, 0.100), (0.050, 0.030, 0.0145, 0.114), (0.032, 0.026, 0.0125, 0.1225), (0.026, 0.024, 0.0118, 0.1235)]
        F.apila(o, cap, "satinado", c, 3)
        with o.en(0, 0, 0.1235): _cuerpo(o, [(0.0135, 0), (0.0145, 0.001), (0.0145, 0.022), (0.0130, 0.0245), (0, 0.025)], "satinado", 14, LINO)
        if o.fino:
            for i in range(26):
                with o.en(0.0146 * math.cos(i * 2 * PI / 26), 0.0146 * math.sin(i * 2 * PI / 26), 0.1255, rz=i * 360 / 26): o.caja(0.0007, 0.0012, 0.019, "satinado", LINO)
        if o.fino: F.costilla(o, [(math.copysign(min(abs(s), 0.013) + 0.01475 * math.sin(max(0.0, abs(s) - 0.013) / 0.01475), -s), 0.0015 + 0.01475 * math.cos(max(0.0, abs(s) - 0.013) / 0.01475)) for s in np.linspace(-0.0205, 0.0205, 19)], (0.032, 0.080), ATLAS.uv("marca_sol"), IMP)
        else:
            with o.en(0, 0.0163, 0.056, rx=90, rz=180): o.lamina(0.041, 0.048, IMP, uv=ATLAS.uv("marca_sol"))
    with o.en(0.042, 0.010, 0):                                                         # frasco de vidrio con aceite, etiqueta y tapón de olivo
        _cuerpo(o, [(0.0200, 0), (0.0235, 0.0015), (0.0245, 0.005), (0.0245, 0.088), (0.0215, 0.098), (0.0125, 0.107), (0.0105, 0.112), (0.0105, 0.121), (0.0125, 0.1225), (0.0125, 0.126)], "vidrio_color", 14, "#e2c795")
        _cuerpo(o, [(0.0205, 0.004), (0.0218, 0.007), (0.0218, 0.080), (0, 0.0802)], "liquido", 13, "#c9963e")
        with o.en(0, 0, 0.1255): F.torno(o, [(0.0095, 0), (0.0142, 0.0015), (0.0148, 0.005), (0.0148, 0.016), (0.0130, 0.019), (0, 0.0195)], "madera_obj", 11, "olivo")
        g = lambda u, v: (0.0245 * math.cos(2 * PI * u), 0.0245 * math.sin(2 * PI * u), v); F.tela(o, lambda u, v: tuple(np.array(g(u, v)) * (1.018, 1.018, 1)), np.linspace(0.10, 0.40, 13 if o.fino else 5), (0.030, 0.066), "papel", "#efe7d6")
        F.tela(o, lambda u, v: tuple(np.array(g(u, v)) * (1.022, 1.022, 1)), np.linspace(0.14, 0.36, 9 if o.fino else 4), (0.052, 0.0555), "papel", MARINO)
        if o.fino: F.tela(o, lambda u, v: tuple(np.array(g(u, v)) * (1.022, 1.022, 1)), np.linspace(0.18, 0.32, 9), (0.043, 0.0445), "papel", CORAL)


@alb("lentes_sol", "Lentes de sol de carey", "mesitas, libros y barra de alberca", 420)
def lentes_sol(o):
    """Armazón de acetato: frente grueso que se afila hacia la sien, puente alto, patas con su curva para la oreja y mica apenas abombada."""
    carey = lambda P: np.stack([mezcla("#3a2114", "#94602f", max(0.0, math.sin(p[0] * 330 + p[1] * 90 + p[2] * 210)) ** 2 * 0.75) for p in P]); m = 34 if o.fino else 12
    for s in (-1, 1):
        def forma(a, k=1.0):
            x, z = math.cos(a), math.sin(a); return (s * 0.0345 + s * k * (0.0262 * math.copysign(abs(x) ** 0.80, x) * (1 + 0.07 * z)), -0.0035 * (0.5 + 0.5 * x) ** 2 * 1.6, 0.0245 + k * (0.0205 * math.copysign(abs(z) ** 0.80, z) + 0.0016 * x * (z > 0)))
        an = [2 * PI * i / m for i in range(m)]; o.tubo([forma(a) for a in an], [0.0029 + 0.0007 * max(0, math.sin(a)) for a in an], "brillo", 7 if o.fino else 4, carey, cerrado=True)
        aros = (1.0, 0.66, 0.33) if o.fino else (1.0,); P = [forma(a, k)[:1] + (forma(a)[1] * k * k - 0.0020 + 0.0046 * (1 - k * k),) + forma(a, k)[2:] for k in aros for a in an] + [(s * 0.0345, 0.0026, 0.0245)]
        T = [t for r in range(len(aros) - 1) for i in range(m) for j in [(i + 1) % m] for t in ((r * m + i, r * m + j, (r + 1) * m + j), (r * m + i, (r + 1) * m + j, (r + 1) * m + i))] + [((len(aros) - 1) * m + i, (len(aros) - 1) * m + (i + 1) % m, len(P) - 1) for i in range(m)]; T = np.array(T); T = T if s < 0 else T[:, [0, 2, 1]]
        o.malla(np.array(P), T, "brillo", lambda P: np.stack([mezcla("#17191a", "#4a4238", max(0.0, min(1.0, (0.036 - p[2]) / 0.032))) for p in P]), 180); o.malla(np.array(P) - (0, 0.0006, 0), T[:, [0, 2, 1]], "brillo", "#1c1e1f", 180)
        F.hilo(o, [(s * 0.0610, -0.0045, 0.0345), (s * 0.0655, -0.0090, 0.0345), (s * 0.0665, -0.050, 0.0325), (s * 0.0645, -0.098, 0.0270), (s * 0.0620, -0.124, 0.0140), (s * 0.0605, -0.138, 0.0030)], [0.0034, 0.0032, 0.0025, 0.0025, 0.0032, 0.0026], "brillo", 4 if not o.fino else 6, carey, 1, aplasta=0.62)
        if o.fino:
            with o.en(s * 0.0600, 0.0005, 0.0362, rx=-90): F.torno(o, [(0.0011, 0), (0.0009, 0.0004), (0, 0.0005)], "brillo", 7, "#d8c48a")
            with o.en(s * 0.0115, -0.0050, 0.0225, rx=25, ry=14 * s): o.esfera(0.0036, "brillo", 7, 5, "#6a4426", sx=0.55, sz=1.7, z=0)
    F.hilo(o, [(-0.0098, 0.0005, 0.0315), (-0.0045, 0.0015, 0.0350), (0.0045, 0.0015, 0.0350), (0.0098, 0.0005, 0.0315)], 0.0030, "brillo", 5, carey, 1)


@alb("libro_playa", "Novela boca abajo a media lectura", "camastro y mesita", 120, None)
def libro_playa(o):
    """Novela de bolsillo abierta boca abajo: el lomo se arquea, las tapas quedan tendidas y las hojas se abren en abanico."""
    W, L = 0.142, 0.210; z = lambda e, k=1.0: 0.0135 + 0.030 * k * (1 - abs(e) ** 1.35) ** 1.4 - 0.004 * math.exp(-(e / 0.05) ** 2); m = 16 if o.fino else 4
    for s in (-1, 1):
        es = [(i / m) ** 0.9 for i in range(m + 1)]; P = [(s * e * W, y, z(e) + 0.0015 * e * math.sin(y * 20)) for y in (-L / 2, 0, L / 2) for e in es]; q = m + 1; T = np.array([t for r in (0, 1) for i in range(m) for a in [r * q + i] for t in ((a, a + 1, a + q + 1), (a, a + q + 1, a + q))]); T = T if s > 0 else T[:, [0, 2, 1]]
        if s > 0: u0, v0, u1, v1 = ATLAS.uv("tapa_mar"); o.malla(np.array(P), T, IMP, None, 180, np.array([(u0 + (u1 - u0) * e, v1 - (v1 - v0) * r / 2) for r in range(3) for e in es]))
        else: o.malla(np.array(P), T, "papel", MARINO, 180)
        n = 6 if o.fino else 1
        for h in range(n):                                                              # las hojas: el canto se ve por los tres lados
            a, b = h / n, (h + 1) / n; g = lambda e, t: (z(e) - 0.0012) * (1 - t) + t * max(0.0, z(e) - 0.0135 - 0.012 * (1 - abs(e))); w = W - 0.003 - 0.0012 * (h % 2); c = mezcla("#e6dbc3", "#cbbb98", 0.6 * (h % 2) + 0.2)
            for y in (-1, 1):
                Q = [(s * e * w, y * (L / 2 - 0.0025), g(e, t)) for t in (a, b) for e in es]; R = np.array([t for i in range(m) for t in ((i, q + i, q + i + 1), (i, q + i + 1, i + 1))]); o.malla(np.array(Q), R if (s * y) < 0 else R[:, [0, 2, 1]], "papel", c, 0)
            Q = [(s * w, y * (L / 2 - 0.0025), g(1, t)) for t in (a, b) for y in (-1, 1)]; o.malla(np.array(Q), [(0, 2, 3), (0, 3, 1)] if s > 0 else [(0, 3, 2), (0, 1, 3)], "papel", c, 0)


def _chancla(o, c, correa, pie):
    if o.fino: _suela(o, 0.0415, 0.268, 0.0, 0.0085, "satinado", mezcla(c, "#000000", 0.28), pie, lambda t: 0.004 * max(0.0, (t - 0.82) / 0.18) ** 2, 1.0)
    _suela(o, 0.0410, 0.266, 0.0085 if o.fino else 0.0, 0.0065 if o.fino else 0.015, "satinado", c, pie, lambda t: 0.004 * max(0.0, (t - 0.82) / 0.18) ** 2 + 0.003 * max(0, 1 - t / 0.2), 1.0)
    d = lambda t: _planta(t, 0.041, 0.268, pie); x0, y0 = -0.006 * pie, 0.082
    for s in (-1, 1):
        w, cx = d(0.46); F.hilo(o, [(x0, y0, 0.014), (s * 0.026 + cx, 0.040, 0.043), (s * (w - 0.004) + cx, -0.010, 0.014)], [0.0040, 0.0082, 0.0062], "cuero", 4, correa, 1, tapas=False) if not o.fino else F.hilo(o, [(x0, y0, 0.014), (x0 + s * 0.002, y0 - 0.002, 0.026), (s * 0.020 + cx, 0.052, 0.043), (s * 0.035 + cx, 0.018, 0.040), (s * (w - 0.004) + cx, -0.010, 0.014)], [0.0032, 0.0046, 0.0078, 0.0086, 0.0062], "cuero", 4 if not o.fino else 7, correa, 1, aplasta=0.42)
    if o.fino:
        for i in range(34):                                                             # la plantilla picada
            t = 0.12 + 0.72 * ((i * 0.618) % 1); w, cx = d(t)
            with o.en((w - 0.010) * (2 * F.azar(i) - 1) + cx, (t - 0.5) * 0.266, 0.0151): F.torno(o, [(0.0016, 0), (0, 0.0002)], "satinado", 4, mezcla(c, "#000000", 0.16))


@alb("sandalias_playa", "Dos pares de sandalias de playa", "orilla de la alberca y regadera", 720)
def sandalias_playa(o):
    for x, y, rz, c, k in ((-0.16, 0, 4, ARENA, "#6a452c"), (0.13, 0.05, -12, "#5b8080", LINO)):
        for s in (0, 1):
            with o.en(x + s * 0.1, y + s * 0.03, 0, rz=rz + s * 7): _chancla(o, c, k, 1 if s else -1)


@alb("bolsa_playa", "Bolsa de palma con toalla y sombrero", "junto a los camastros", 980)
def bolsa_playa(o):
    """Bolsa de palma tejida, con franja teñida, asas de piel remachadas, la toalla enrollada y el sombrero asomando."""
    c, t = "#cdb27c", "#a9674a"; n = 0.62
    f = lambda u, v, d=0.0: (lambda a, w: ((0.168 + 0.050 * v + 0.004 * w - d) * math.copysign(abs(math.cos(a)) ** n, math.cos(a)), (0.086 + 0.026 * v - 0.016 * v * v * min(1, max(0, abs(math.sin(a)) - 0.30) / 0.45) - d) * math.copysign(abs(math.sin(a)) ** (n * 1.1), math.sin(a)), 0.004 + 0.316 * v + 0.010 * math.cos(2 * a) * v ** 3))(2 * PI * u, math.sin(4 * PI * u + 1) * v)
    if o.fino:
        F.tela(o, lambda u, v: (lambda p, q: (p[0] * q, p[1] * q, p[2]))(f(u, v), 1 + 0.011 * (1 if (int(u * 88) + int(v * 26)) % 2 else -1) * abs(math.sin(v * 26 * PI)) * abs(math.sin(u * 88 * PI))), np.linspace(0, 1, 177), F.franjas(52, (0.36, 0.40, 0.56, 0.60)), "mimbre", lambda u, v: mezcla(t if 0.40 < v < 0.56 else c, "#6a4a26", 0.22 * F.azar(int(u * 88), int(v * 26))))
    else: F.tela(o, f, np.linspace(0, 1, 17), [0, 0.40, 0.40, 0.56, 0.56, 1], "mimbre", lambda u, v: t if 0.40 < v < 0.56 else c)
    F.tela(o, lambda u, v: f(u, v, 0.006), np.linspace(0, 1, 41 if o.fino else 13), (0.45, 1), "mimbre", mezcla(c, "#3a2a16", 0.45), voltea=True)
    if o.fino: F.tela(o, lambda u, v: (lambda p: (p[0] * (1 - v), p[1] * (1 - v), 0.005))(f(u, 0, 0.002)), np.linspace(0, 1, 41), (0, 1), "mimbre", mezcla(c, "#3a2a16", 0.3))
    else:
        with o.en(0, 0, 0.004): o.lamina(0.27, 0.13, "mimbre", mezcla(c, "#3a2a16", 0.3))
    o.tubo([f(u, 1.0, 0.003) for u in np.linspace(0, 1, 49 if o.fino else 17)[:-1]], 0.0058, "mimbre", 5 if o.fino else 3, mezcla(c, "#6a4a26", 0.3), cerrado=True)
    for s in (-1, 1):
        F.hilo(o, [(-0.105, s * 0.102, 0.235), (-0.102, s * 0.111, 0.318), (-0.080, s * (0.106 + 0.02 * s), 0.430), (0, s * (0.094 + 0.045 * s), 0.485), (0.080, s * (0.106 + 0.02 * s), 0.430), (0.102, s * 0.111, 0.318), (0.105, s * 0.102, 0.235)], 0.0098, "cuero", 5 if not o.fino else 6, "#75492c", 1, aplasta=0.50)
        for x in (-0.105, 0.105):
            for z in (0.245, 0.285) if o.fino else ():
                with o.en(x, s * 0.105, z, rx=-90 * s): F.torno(o, [(0.0042, 0), (0.0036, 0.0022), (0, 0.0028)], "cuero", 8, "#c8a35a")
    with o.en(-0.045, -0.018, 0.225, rz=6, ry=-4): F.rollo(o, 0.062, 0.29, "rizo", LINO, 2.1, 8, 3)
    with o.en(0.034, 0.026, 0.318, rx=-78, rz=-5, ry=6):                                  # sombrero de palma, metido de canto
        cc = "#dccba4"; z = lambda q, a: 0.010 * math.sin(2 * a + 0.6) * q; K = 40 if o.fino else 16
        F.tela(o, lambda u, v: ((0.074 + 0.082 * v) * math.cos(2 * PI * u), (0.074 + 0.082 * v) * math.sin(2 * PI * u), z(v, 2 * PI * u)), np.linspace(0, 1, K + 1), (0, 0.5, 1) if o.fino else (0, 1), "mimbre", cc, voltea=True)
        F.tela(o, lambda u, v: ((0.074 + 0.082 * v) * math.cos(2 * PI * u), (0.074 + 0.082 * v) * math.sin(2 * PI * u), z(v, 2 * PI * u) - 0.0022), np.linspace(0, 1, K + 1), (0, 1), "mimbre", mezcla(cc, "#000000", 0.08))
        _cuerpo(o, [(0.075, 0), (0.071, 0.050), (0.060, 0.074), (0.030, 0.080), (0, 0.074)], "mimbre", 16, cc); _cuerpo(o, [(0.0765, 0.001), (0.0745, 0.024)], "mimbre", 16, MARINO)


@alb("flotador_dona", "Flotador redondo a rayas", "flotando en la alberca", 700)
def flotador_dona(o):
    """Dona inflada: doce gajos soldados, arrugas junto a la costura de adentro, su válvula y su cordón."""
    R, r = 0.36, 0.115; col = lambda u: CORAL if int(u * 12) % 2 else LINO
    def f(u, v):
        a, b = 2 * PI * u, 2 * PI * v; d = -math.cos(b); arr = 0.0032 * math.sin(a * 60) * max(0.0, d) ** 3 if o.fino else 0; q = r * (1 - 0.018 * abs(math.cos(a * 6)) ** 12) + arr
        return ((R + q * math.cos(b)) * math.cos(a), (R + q * math.cos(b)) * math.sin(a), r + q * math.sin(b))
    F.tela(o, f, F.franjas(120 if o.fino else 24, [i / 12 for i in range(1, 12)]), np.linspace(0, 1, 27 if o.fino else 9), "brillo", lambda u, v: col(u))
    if o.fino:
        o.tubo([((R + r + 0.004 + 0.010 * math.sin(a * 4) ** 2) * math.cos(a), (R + r + 0.004 + 0.010 * math.sin(a * 4) ** 2) * math.sin(a), r - 0.030 * math.sin(a * 4) ** 2) for a in [2 * PI * i / 96 for i in range(96)]], 0.0042, "brillo", 5, "#e6d6b4", cerrado=True)
        for k in range(8):                                                              # el cordón va por afuera, sujeto con ocho parches
            with o.en(rz=k * 45), o.en(R + r - 0.0012, 0, r, ry=90): F.bloque(o, 0.040, 0.026, 0.0030, 0.010, "brillo", LINO, 0.0014, 2); F.hilo(o, [(0, -0.010, 0.001), (0, -0.007, 0.0085), (0, 0.007, 0.0085), (0, 0.010, 0.001)], 0.0024, "brillo", 5, LINO, 1)
        with o.en(0.0, -(R + 0.028), 2 * r - 0.0035, rx=14): F.torno(o, [(0.017, 0), (0.0165, 0.0015), (0.0100, 0.0022), (0.0095, 0.0110), (0.0070, 0.0125), (0, 0.0130)], "brillo", 12, LINO)


@alb("colchon_agua", "Colchón inflable con cabecera", "flotando en la alberca", 940, None)
def colchon_agua(o):
    """Seis gajos a lo largo, soldados entre sí, que se cierran en almohadilla en las puntas; la cabecera, aparte y más alta."""
    W, L, H, n = 0.66, 1.75, 0.112, 6
    def lado(u, v, arriba=1):
        q = u * n; e = abs(math.sin(PI * q)) ** 0.62; y = v * L; pun = min(1.0, min(y, L - y) / 0.075); fin = math.sqrt(max(0.0, 1 - (1 - pun) ** 2)); arr = 0.0026 * math.sin(y * 95 + int(q) * 2) * (1 - e) if o.fino else 0
        return ((u - 0.5) * W * (0.965 + 0.035 * fin), y - L / 2, H / 2 + arriba * (0.008 + (H / 2 - 0.008) * e * (0.10 + 0.90 * fin) + arr))
    k = [i / n for i in range(1, n)]; us = F.franjas(72 if o.fino else 18, k); vs = [0, 0.010, 0.043, 0.5, 0.957, 0.990, 1] if not o.fino else [0, 0.004, 0.012, 0.024, 0.043] + list(np.linspace(0.08, 0.92, 26)) + [0.957, 0.976, 0.988, 0.996, 1]
    col = lambda u, v: "#6fa3a0" if int(u * n) % 2 and not (o.fino and v < 0.02) else LINO
    F.tela(o, lambda u, v: lado(u, v), us, vs, "brillo", col); F.tela(o, lambda u, v: lado(u, v, -1), F.franjas(36 if o.fino else 6, k), (0, 0.02, 0.5, 0.98, 1), "brillo", col, voltea=True)
    for e in (0, 1): F.tela(o, lambda u, v: (lado(e, u)[0], (u - 0.5) * L, H / 2 + (v - 0.5) * 0.017), (0, 0.5, 1), (0, 1), "brillo", LINO, voltea=e == 0)
    if o.fino:                                                                          # la pestaña soldada de cada punta: ahí se juntan las dos caras
        for s in (-1, 1):
            with o.en(0, s * (L / 2 + 0.004), H / 2 - 0.0125): F.bloque(o, W * 0.972, 0.030, 0.0250, 0.006, "brillo", LINO, 0.0060, 2, fondo=True)
    with o.en(0, -0.745, H * 0.72):                                                     # cabecera
        def cab(u, v): x, y = 2 * u - 1, 2 * v - 1; e = ((1 - abs(x) ** 5) * (1 - abs(y) ** 2.6)) ** 0.45 * (0.86 + 0.14 * abs(math.cos(PI * u * 4))); return (x * 0.32, y * 0.125, 0.115 * e)
        if o.fino:                                                                      # costura soldada alrededor y válvula con tapón
            F.hilo(o, [(x, y, 0.0015) for x, y in rect_redondo(0.642, 0.252, 0.030, 5)], 0.0040, "brillo", 5, LINO, 1, cerrado=True, aplasta=0.5)
            with o.en(0.20, -0.108, 0.058, rx=68): F.torno(o, [(0.0135, -0.006), (0.0135, 0.0010), (0.0090, 0.0016), (0.0070, 0.0022), (0.0070, 0.0100), (0.0082, 0.0104), (0.0082, 0.0140), (0.0064, 0.0156), (0, 0.0158)], "brillo", 16, "#e9e5da")
        F.tela(o, cab, np.linspace(0, 1, 45 if o.fino else 9), np.linspace(0, 1, 21 if o.fino else 6), "brillo", LINO)


@alb("pelota_playa", "Pelota de playa", "alberca y deck", 320, (0.36, 0.36, 0.36))
def pelota_playa(o):
    R = 0.18; col = (LINO, CORAL, LINO, "#6fa3a0", LINO, "#d2ac5c"); f = lambda u, v: (R * math.sin(PI * v) * math.cos(2 * PI * u), R * math.sin(PI * v) * math.sin(2 * PI * u), R - R * math.cos(PI * v))
    F.tela(o, f, F.franjas(72 if o.fino else 12, [i / 6 for i in range(1, 6)]), np.linspace(0, 1, 33 if o.fino else 11), "brillo", lambda u, v: LINO if v > 0.93 or v < 0.07 else col[int(u * 6) % 6])
    with o.en(0, 0, 2 * R - 0.0033): F.torno(o, [(0.040, -0.0012), (0.036, 0.0008), (0.012, 0.0040), (0.0095, 0.0045), (0, 0.0045)], "brillo", 14, MARINO)
    if o.fino:
        for i in range(6): o.tubo([tuple(np.array(f(i / 6, v)) * (1.002, 1.002, 1)) for v in np.linspace(0.07, 0.93, 26)], 0.0011, "brillo", 4, "#d9d0be")


@alb("visor_snorkel", "Visor con tubo de snorkel", "caja de snorkel y borde de la alberca", 760)
def visor_snorkel(o):
    """Visor de dos cristales boca arriba: faldón de silicón, marco, nariz, hebillas y banda; a un lado, su tubo con boquilla."""
    gris = "#2c3134"
    def cont(k, n): return [(0.083 * k * math.copysign(abs(math.cos(a)) ** 0.72, math.cos(a)), 0.045 * k * math.copysign(abs(math.sin(a)) ** 0.72, math.sin(a)) + (0.016 * math.exp(-(math.cos(a) / 0.24) ** 2) if math.sin(a) < 0 else 0)) for a in [2 * PI * i / n for i in range(n)]]
    n = 60 if o.fino else 20; pasos = ((1.10, 0.0, gris), (1.04, 0.004, gris), (0.95, 0.018, gris), (0.97, 0.030, gris), (1.00, 0.031, "#5b8080"), (1.02, 0.036, "#5b8080"), (0.99, 0.043, "#5b8080"), (0.90, 0.045, "#5b8080"), (0.86, 0.041, gris)); pasos = pasos if o.fino else [pasos[i] for i in (0, 2, 4, 6, 8)]
    C = [cont(k, n) for k, _, _ in pasos]; P = [(x, y, z) for c, (_, z, _) in zip(C, pasos) for x, y in c]; T = [t for r in range(len(pasos) - 1) for i in range(n) for j in [(i + 1) % n] for t in ((r * n + i, r * n + j, (r + 1) * n + j), (r * n + i, (r + 1) * n + j, (r + 1) * n + i))]
    o.malla(np.array(P), np.array(T), "satinado", np.array([mezcla(c, c, 0) for _, _, c in pasos for _ in range(n)]), 50); o.extrusion(cont(0.87, n), 0.041, "satinado", gris)
    for s in (-1, 1):
        ct = [(s * (0.0375 + x), y + 0.003 - 0.010 * max(0.0, -x / 0.03) * (y < 0) * (y / -0.03)) for x, y in rect_redondo(0.062, 0.062, 0.022, 7 if o.fino else 2)][::s]
        with o.en(0, 0, 0.0405): o.extrusion(ct, 0.0022, "brillo", "#34545a")
        with o.en(s * 0.086, 0, 0.018): F.bloque(o, 0.012, 0.024, 0.012, 0.003, "satinado", "#5b8080", 0.0025, 2, fondo=True)
    F.lomo(o, [(0, -0.0145, 0.045, 0.0060, 0.003), (0, -0.028, 0.046, 0.0125, 0.011), (0, -0.041, 0.038, 0.0135, 0.012), (0, -0.046, 0.026, 0.0100, 0.004)], "satinado", gris, 7, 2 if o.fino else 1)
    F.hilo(o, [(-0.089, 0, 0.024), (-0.104, -0.012, 0.018), (-0.088, -0.070, 0.0085), (0, -0.098, 0.0085), (0.088, -0.070, 0.0085), (0.104, -0.012, 0.018), (0.089, 0, 0.024)], 0.0082, "satinado", 4, gris, 1, tapas=False, aplasta=0.24)
    F.hilo(o, [(0.128, 0.100, 0.014), (0.142, 0.060, 0.013), (0.140, -0.080, 0.013), (0.132, -0.200, 0.013), (0.112, -0.285, 0.013)], 0.0120, "satinado", 7, "#cf8f4a", 1)
    F.hilo(o, [(0.128, 0.100, 0.014), (0.116, 0.126, 0.0145), (0.090, 0.134, 0.0150), (0.068, 0.122, 0.0150)], [0.0130, 0.0125, 0.0115, 0.0085], "satinado", 7, gris, 1)
    with o.en(0.062, 0.117, 0.0145, rz=118): F.bloque(o, 0.046, 0.010, 0.017, 0.004, "satinado", gris, 0.004, 2, fondo=True) if o.fino else o.caja(0.044, 0.009, 0.015, "satinado", gris)
    if o.fino:
        for i in range(7): 
            a = i / 6; 
            with o.en(0.128 - 0.012 * a, 0.100 + 0.026 * math.sin(a * 1.5), 0.0142, rz=20 + 50 * a, rx=90): F.aro(o, 0.0128, 0.0011, "satinado", 9, 4, gris)
        with o.en(0.1395, -0.04, 0.013, rx=90): o.cilindro(0.0132, 0.018, "satinado", 14, gris, fondo=True, bisel=0.001)


@alb("aletas_buceo", "Par de aletas", "caja de snorkel y muelle", 640)
def aletas_buceo(o):
    """Aletas de pala larga: zapato de hule que se ensancha, dos nervios que suben por los cantos y la pala delgada que se arquea."""
    hule, pala = "#2c3134", "#5b8f95"
    for s in (-1, 1):
        with o.en(s * 0.13, 0, 0, rz=-s * 5):
            w = lambda t: 0.050 + 0.055 * min(1, max(0, t) ** 0.8 * 1.15); zc = lambda t: 0.012 + 0.022 * t * t
            F.tela(o, lambda u, v: ((2 * u - 1) * w(v), 0.055 + (0.365 - 0.045 * math.cos(PI * (2 * u - 1)) * 0.5) * v, zc(v) + 0.0042 * (1 - v) + (0.0016 * abs(math.sin(PI * u * 6)) if o.fino else 0)), np.linspace(0, 1, 37 if o.fino else 5), np.linspace(0, 1, 15) if o.fino else (0, 0.5, 1), "satinado", lambda u, v: mezcla(pala, "#a8c8c4", 0.45 * v))
            F.tela(o, lambda u, v: ((2 * u - 1) * w(v), 0.055 + (0.365 - 0.045 * math.cos(PI * (2 * u - 1)) * 0.5) * v, zc(v) - 0.002), (0, 0.5, 1), (0, 0.5, 1), "satinado", mezcla(pala, "#000000", 0.2), voltea=True)
            for e in (-1, 1): F.hilo(o, [(e * 0.042, 0.020, 0.018), (e * w(0.1), 0.090, 0.0145), (e * w(0.5), 0.240, 0.018), (e * w(0.9), 0.385, 0.030)], [0.0095, 0.0100, 0.0075, 0.0035], "satinado", 5, hule, 1)
            H = lambda v: 0.050 + 0.020 * math.sin(PI * min(1, v * 0.9)) - 0.044 * max(0.0, (v - 0.55) / 0.45) ** 1.4; B = lambda v: 0.036 + 0.012 * v
            zp = lambda u, v: (B(v) * math.cos(PI * u) * 1.05, -0.125 + 0.215 * v, 0.004 + H(v) * math.sin(PI * u) ** 0.62)
            F.tela(o, zp, np.linspace(0, 1, 23 if o.fino else 8), np.linspace(0, 1, 17) if o.fino else (0, 0.55, 0.8, 1), "satinado", hule, voltea=False); F.tela(o, lambda u, v: (lambda p: (p[0] * 0.90, p[1] + 0.001, 0.005 + (p[2] - 0.004) * 0.92))(zp(u, v * 0.62)), np.linspace(0, 1, 13 if o.fino else 6), (0, 1), "satinado", "#17191a", voltea=True)
            o.tubo([zp(u, 0) for u in np.linspace(0, 1, 15 if o.fino else 6)], 0.0032, "satinado", 5 if o.fino else 3, hule); _suela(o, 0.040, 0.235, 0.0, 0.006, "satinado", hule, s)
            if o.fino:                                                                  # la tira del talón, con su hebilla
                F.tela(o, lambda u, v: (0.0395 * math.cos(PI * u) * (1 + 0.04 * v), -0.112 - 0.040 * math.sin(PI * u) ** 0.8, 0.0225 + 0.013 * v + 0.010 * math.sin(PI * u)), np.linspace(0, 1, 25), (0, 0.5, 1), "satinado", "#1d2022", voltea=True); F.tela(o, lambda u, v: (0.0375 * math.cos(PI * u) * (1 + 0.04 * v), -0.112 - 0.038 * math.sin(PI * u) ** 0.8, 0.0225 + 0.013 * v + 0.010 * math.sin(PI * u)), np.linspace(0, 1, 25), (0, 1), "satinado", "#141618")
                for e in (-1, 1):
                    with o.en(e * 0.0390, -0.112, 0.0295, ry=90 * e): F.bloque(o, 0.018, 0.022, 0.0052, 0.004, "satinado", "#5b8f95", 0.0014, 2, fondo=True)


@alb("caja_snorkel", "Caja de teca con el equipo de snorkel", "terraza, rumbo al mar", 1700)
def caja_snorkel(o):
    for x in (-0.36, 0.36):
        for k in range(3):
            with o.en(x, 0, 0.012 + k * 0.097): F.bloque(o, 0.020, 0.42, 0.090, 0.003, "madera_obj", ("teca", "#b5824e", "teca")[k], 0.003, 1, fondo=True) if o.fino else o.caja(0.020, 0.42, 0.090, "madera_obj", "teca")
        for y in (-0.215, 0.215):
            with o.en(x * 0.985, y, 0): F.bloque(o, 0.036, 0.036, 0.305, 0.004, "madera_obj", "#a9763f", 0.004, 1)
    for y in (-0.218, 0.218):
        for k in range(3):
            with o.en(0, y, 0.012 + k * 0.097): F.bloque(o, 0.70, 0.020, 0.090, 0.003, "madera_obj", ("#b5824e", "teca", "#bb8a58")[k], 0.003, 1, fondo=True) if o.fino else o.caja(0.70, 0.020, 0.090, "madera_obj", "teca")
    with o.en(0, 0, 0.02): o.caja(0.7, 0.42, 0.012, "madera_obj", "#a9763f")
    for s in (-1, 1):
        if o.fino:                                                                      # asa de cabo: cuelga en curva y se ve torcida, con su nudo de cada lado
            cae = [(s * (0.374 + 0.020 * math.sin(PI * t)), 0.062 * math.cos(PI * t), 0.216 - 0.050 * math.sin(PI * t) ** 0.8) for t in np.linspace(0, 1, 25)]
            for k in range(3): o.tubo([(x + 0.0030 * math.cos(i * 0.9 + k * 2.094), y, z + 0.0030 * math.sin(i * 0.9 + k * 2.094)) for i, (x, y, z) in enumerate(cae)], 0.0036, "textil", 5, ("#d8c9a6", "#cdbd98", "#e0d3b4")[k], suave=180)
            for y in (-0.062, 0.062):
                with o.en(s * 0.372, y, 0.2165): o.esfera(0.0095, "textil", 10, 6, "#d2c29c", z=0)
        else: F.hilo(o, [(s * 0.372, -0.060, 0.215), (s * 0.388, -0.052, 0.200), (s * 0.394, 0, 0.165), (s * 0.388, 0.052, 0.200), (s * 0.372, 0.060, 0.215)], 0.0062, "textil", 5, "#d8c9a6", 1)
    with o.en(0.03, -0.02, 0.150, rx=57, rz=4): o.pon("villa_aletas_buceo", 0, 0, 0, s=0.92, ligero=True)
    with o.en(-0.015, -0.035, 0.232, rz=96, ry=-7): o.pon("villa_visor_snorkel", 0, 0, 0, ligero=True)
    if o.fino:
        for x in (-0.33, 0.33):
            for k in range(3):
                for z in (0.030, 0.070):
                    for s in (-1, 1):
                        with o.en(x, s * 0.2282, 0.012 + k * 0.097 + z, rx=-90 * s): F.torno(o, [(0.0040, 0), (0.0036, 0.0008), (0, 0.0010)], "madera_obj", 6, "#5a3d22")


@alb("tabla_paddle", "Tabla de paddle con remo", "recargada en el muro o la pérgola", 640)
def tabla_paddle(o):
    """Tabla de madera y resina: planta de gota, cantos boleados, nariz que se levanta, tapete, asa y quillas; el remo, de una pieza."""
    with o.en(0, 0.0, 0.0, rx=8):
        w = lambda v: 0.380 * math.sin(PI * min(1, 0.075 + 0.925 * v) ** 0.86) ** 0.52 if v < 0.999 else 0.02; W = lambda v: max(0.03, w(v)); yc = lambda v: 0.058 - 0.030 * max(0.0, (v - 0.72) / 0.28) ** 2; g = lambda v: 0.052 * min(1, 0.55 + 4 * v, 0.40 + 4 * (1 - v))
        def f(u, v): a = 2 * PI * u; c, s = math.cos(a), math.sin(a); return (W(v) * math.copysign(abs(c) ** 0.62, c), yc(v) + g(v) * math.copysign(abs(s) ** 0.62, s), 0.012 + 3.09 * v)
        us = F.franjas(56 if o.fino else 14, ()); vs = F.franjas(46 if o.fino else 9, (0.105, 0.115, 0.80, 0.83))
        F.tela(o, f, [0, 0.03, 0.09, 0.18, 0.25, 0.32, 0.41, 0.47, 0.5, 0.56, 0.75, 0.94, 1] if not o.fino else us, vs, "satinado", lambda u, v: (CORAL if v < 0.105 else LINO if v < 0.115 else "#6fa3a0" if v > 0.83 else LINO if v > 0.80 else mezcla("#e0d2b4", "#cbb68c", 0.5 + 0.5 * math.sin(u * 60) if o.fino else 0.4)), voltea=True)
        for v, s in ((0.0, 1), (1.0, -1)):
            k = 24 if o.fino else 10; P = [f(i / k, v) for i in range(k)] + [(0, yc(v), 0.012 + 3.09 * v - 0.012 * s)]; T = np.array([(k, i, (i + 1) % k) for i in range(k)]); o.malla(np.array(P), T if s < 0 else T[:, [0, 2, 1]], "satinado", CORAL if v < 0.5 else "#6fa3a0", 180)
        alto = lambda x, v: yc(v) + g(v) * max(0.0, 1 - abs(x / W(v)) ** 3.2) ** 0.31 + 0.0022
        for x0, x1 in ((-0.235, -0.006), (0.006, 0.235)):                               # tapete antiderrapante en dos paños
            F.tela(o, lambda u, v: (x0 + (x1 - x0) * u, alto(x0 + (x1 - x0) * u, 0.30 + 0.32 * v) + (0.0012 * (int(v * 60) % 2) if o.fino else 0), 0.012 + 3.09 * (0.30 + 0.32 * v)), np.linspace(0, 1, 7) if o.fino else (0, 1), np.linspace(0, 1, 61) if o.fino else (0, 1), "satinado", "#8a8f8a", voltea=True)
        with o.en(0, alto(0, 0.49), 0.012 + 3.09 * 0.49, rx=-90): F.bloque(o, 0.030, 0.150, 0.006, 0.012, "satinado", "#2c3134", 0.002, 2)
        with o.en(0.5, 0.04, 0.0):                                                      # remo
            F.hilo(o, [(0, 0, 0.46), (0, 0, 1.2), (0, 0, 1.955)], [0.0145, 0.0140, 0.0125], "madera_obj", 7, "#b98f5a", 1)
            F.lomo(o, [(0, -0.004, 0.60, 0.0150, 0.0150), (0, -0.002, 0.50, 0.034, 0.0120), (0, 0.004, 0.38, 0.082, 0.0085), (0, 0.012, 0.22, 0.100, 0.0070), (0, 0.022, 0.08, 0.090, 0.0055), (0, 0.027, 0.03, 0.055, 0.0040), (0, 0.028, 0.022, 0.030, 0.0015)], "satinado", lambda u, v: mezcla(MARINO, "#e0d2b4", 1.0 if v > 0.86 else 0.0), 10, 1 if not o.fino else 2)
            F.hilo(o, [(-0.060, 0, 1.950), (-0.052, 0, 1.962), (0, 0, 1.970), (0.052, 0, 1.962), (0.060, 0, 1.950)], [0.0100, 0.0135, 0.0165, 0.0135, 0.0100], "madera_obj", 7, "#8f6232", 1)


@alb("palas_playa", "Palas de madera y pelota", "terraza y playa", 460)
def palas_playa(o):
    n = 40 if o.fino else 14
    for s in (0, 1):
        c = "#c39b62" if s else "#a9713f"
        with o.en(s * 0.1, 0, s * 0.0125, rz=s * 28):
            P = [(0.105 * math.cos(a), 0.100 + 0.115 * math.sin(a)) for a in np.linspace(-1.27, PI + 1.27, n)]; P = P + [(-0.018, -0.030), (-0.0145, -0.055), (-0.0150, -0.160), (-0.0170, -0.172), (0.0170, -0.172), (0.0150, -0.160), (0.0145, -0.055), (0.018, -0.030)]
            o.extrusion(P, 0.0115, "madera_obj", c, bisel=0.0022 if o.fino else 0.0, fondo=True)
            F.hilo(o, [(0, -0.166, 0.0058), (0, -0.150, 0.0058), (0, -0.075, 0.0058), (0, -0.052, 0.0058)], [0.0150, 0.0158, 0.0158, 0.0150], "cuero", 7, "#5a3a26", 1)
            if o.fino:
                o.tubo([(0.0162 * math.cos(a), -0.160 + 0.0155 * a / (2 * PI), 0.0058 + 0.0162 * math.sin(a)) for a in [i * PI / 6 for i in range(82)]], 0.0010, "cuero", 3, "#3a2418")
                for r in (0.055, 0.060):
                    with o.en(0, 0.10, 0.0116): F.aro(o, r, 0.0006, "madera_obj", 24, 3, "#33464f")
    with o.en(0.24, 0.02, 0): 
        o.esfera(0.028, "satinado", 12, 8, "#d2ac5c")
        if o.fino: o.tubo([(0.0283 * math.cos(a) * math.cos(0.45 * math.sin(2 * a)), 0.0283 * math.sin(a) * math.cos(0.45 * math.sin(2 * a)), 0.028 + 0.0283 * math.sin(0.45 * math.sin(2 * a))) for a in [2 * PI * i / 60 for i in range(60)]], 0.0007, "satinado", 3, LINO, cerrado=True)


@alb("jabonera_exterior", "Jabón y shampoo en repisa de latón", "regadera exterior", 620, None)
def jabonera_exterior(o):
    with o.en(0, 0.06, 0): F.apila(o, [(0.318, 0.108, 0.010, 0), (0.322, 0.112, 0.012, 0.0012), (0.322, 0.112, 0.012, 0.0120), (0.318, 0.108, 0.010, 0.0120), (0.316, 0.106, 0.009, 0.0042)], "laton", None, 2, fondo=True)
    for x in (-0.13, 0.13): F.hilo(o, [(x, 0.004, 0.004), (x, 0.004, 0.030), (x, 0.004, 0.055)], 0.0045, "laton", 5, n=1)
    for x, c, g in ((-0.105, "#8f9f94", 20), (-0.025, "#ddd5c3", -12)):
        with o.en(x, 0.06, 0.0042, rz=g):
            _cuerpo(o, [(0.0295, 0), (0.0325, 0.0015), (0.0330, 0.0050), (0.0330, 0.1180), (0.0305, 0.1290), (0.0210, 0.1370), (0.0140, 0.1400), (0.0140, 0.1450)], "loza", 16, c)
            with o.en(0, 0, 0.1445): F.torno(o, [(0.0155, 0), (0.0160, 0.0010), (0.0160, 0.0095), (0.0145, 0.0110), (0.0052, 0.0115), (0.0045, 0.0240), (0.0110, 0.0250), (0.0115, 0.0320), (0, 0.0330)], "laton", 11)
            F.hilo(o, [(0, 0.004, 0.1735), (0, 0.022, 0.1745), (0, 0.036, 0.1720), (0, 0.040, 0.1640)], [0.0045, 0.0042, 0.0036, 0.0030], "laton", 5, n=1)
            g2 = lambda u, v: (0.0336 * math.cos(2 * PI * u), 0.0336 * math.sin(2 * PI * u), v); F.tela(o, g2, np.linspace(0.14, 0.36, 11 if o.fino else 4), (0.050, 0.086), "papel", "#efe9dc")
            for z, dz, a in ((0.072, 0.0032, 0.055), (0.063, 0.0014, 0.075), (0.058, 0.0014, 0.045)) if o.fino else ((0.068, 0.0032, 0.06),): F.tela(o, lambda u, v: tuple(np.array(g2(u, v)) * (1.006, 1.006, 1)), np.linspace(0.25 - a, 0.25 + a, 7 if o.fino else 3), (z, z + dz), "papel", "#5a4634")
    if o.fino:                                                                          # barandal de latón que cierra la repisa
        o.tubo([(-0.146, 0.105, 0.044), (-0.146, 0.012, 0.044), (-0.140, 0.005, 0.044), (-0.130, 0.004, 0.044), (0.130, 0.004, 0.044), (0.140, 0.005, 0.044), (0.146, 0.012, 0.044), (0.146, 0.105, 0.044)], 0.0026, "laton", 5)
        for x in (-0.13, 0.13):
            with o.en(x, 0.004, 0.054): o.esfera(0.0062, "laton", 9, 6, z=0.002)
    with o.en(0.080, 0.06, 0.0042, rz=8):                                               # jabón en su plato de teca
        F.apila(o, [(0.082, 0.056, 0.008, 0), (0.090, 0.064, 0.010, 0.006), (0.090, 0.064, 0.010, 0.010)], "madera_obj", "teca", 2)
        with o.en(0, 0, 0.0102): F.apila(o, [(0.056, 0.036, 0.012, 0), (0.070, 0.047, 0.016, 0.006), (0.072, 0.049, 0.017, 0.013), (0.068, 0.045, 0.016, 0.021), (0.052, 0.031, 0.012, 0.0255), (0.028, 0.014, 0.006, 0.0258)], "cera", "#cfd6bd", 3, suave=180)


# ── Asador ──────────────────────────────────────────────────────────────────────────────────────────────────
asa = _cosa("asador")


@asa("juego_asador", "Pinzas, espátula y cepillo de asador", "colgados del asador", 620)
def juego_asador(o):
    for i, x in enumerate((-0.12, 0, 0.12)):
        with o.en(x, 0.014, 0.45):
            F.hilo(o, [(0, -0.008, 0.004), (0, 0.004, 0.010), (0, 0.011, 0.001), (0, 0.004, -0.012), (0, 0, -0.026)], 0.0019, "acero_pulido", 4, n=1)
            if i:
                F.hilo(o, [(0, 0, -0.022), (0, 0, -0.030), (0, 0, -0.085), (0, 0, -0.140), (0, 0, -0.150)], [0.0085, 0.0118, 0.0105, 0.0122, 0.0092], "madera_obj", 7, "nogal", 1); 
                with o.en(0, 0, -0.158): F.torno(o, [(0.0080, 0), (0.0092, 0.001), (0.0092, 0.0095), (0.0080, 0.0105)], "acero_pulido", 9)
            if i == 0:                                                                  # pinzas: dos brazos con su canal y puntas dentadas
                for s in (-1, 1):
                    F.hilo(o, [(0, 0, -0.024), (s * 0.010, 0, -0.045), (s * 0.017, 0, -0.160), (s * 0.019, 0, -0.300), (s * 0.010, 0, -0.395), (s * 0.006, 0, -0.432)], [0.0060, 0.0080, 0.0080, 0.0068, 0.0085, 0.0100], "acero_pulido", 5, n=1, aplasta=0.28)
                    F.hilo(o, [(s * 0.0155, 0, -0.060), (s * 0.0185, 0, -0.110), (s * 0.0195, 0, -0.165)], [0.0070, 0.0088, 0.0070], "madera_obj", 6, "nogal", 1, aplasta=0.45)
                    if o.fino:                                                          # punta ancha, acanalada y con ondas para agarrar
                        F.lomo(o, [(s * 0.0150, 0, -0.372, 0.0085, 0.0014), (s * 0.0105, 0, -0.398, 0.0140, 0.0016), (s * 0.0072, 0, -0.424, 0.0155, 0.0016), (s * 0.0058, 0, -0.436, 0.0120, 0.0012)], "acero_pulido", None, 7, 2, lado=(0, 1, 0))
                        for q in range(5):
                            with o.en(s * 0.0052, -0.0112 + q * 0.0056, -0.4365): o.esfera(0.0029, "acero_pulido", 6, 5, z=0)
            elif i == 1:                                                                # espátula de hoja ancha con ranuras
                F.hilo(o, [(0, 0, -0.155), (0, 0.006, -0.230), (0, 0.004, -0.315)], [0.0048, 0.0040, 0.0060], "acero_pulido", 5, n=1, aplasta=0.6)
                with o.en(0, 0.004, -0.305, rx=-90): 
                    P = [(-0.016, 0), (0.016, 0), (0.041, 0.030), (0.042, 0.130), (0.038, 0.136), (-0.038, 0.136), (-0.042, 0.130), (-0.041, 0.030)]; o.extrusion(P, 0.0020, "acero_pulido", fondo=True)
                    for k in (-1, 0, 1):
                        with o.en(k * 0.020, 0.078, 0.0021): F.bloque(o, 0.0065, 0.066, 0.0002, 0.003, "hierro", None, 0.0, 1, abajo=False)
            else:                                                                       # cepillo de cerdas de latón
                F.lomo(o, [(0, 0, -0.150, 0.0105, 0.0095), (0, 0, -0.240, 0.0120, 0.0095), (0, 0.004, -0.300, 0.0220, 0.0105), (0, 0.006, -0.440, 0.0230, 0.0105), (0, 0.006, -0.452, 0.0150, 0.0080)], "madera_obj", "nogal", 7, 1 if not o.fino else 2, cuadra=0.75)
                if o.fino:
                    for a in range(6):
                        for b in range(17): 
                            with o.en(-0.0165 + a * 0.0066, 0.0155, -0.305 - b * 0.0078, rx=-90 + 7 * math.sin(a * 3 + b), ry=6 * math.cos(b * 2 + a)): o.cilindro(0.0019, 0.021, "hierro", 3)
                else:
                    with o.en(0, 0.0255, -0.440): o.caja(0.036, 0.020, 0.134, "hierro")


def _corte(o, w, l, h, k, c, c2, marcas=False, grasa=None):
    """Corte de carne: contorno irregular, lomo que se abomba, orilla de grasa y, si ya está asado, sus marcas de parrilla."""
    R = lambda a: 1 + 0.075 * math.sin(2 * a + k) + 0.055 * math.sin(3 * a + k * 2.1) + 0.03 * math.sin(5 * a + k)
    def f(u, v):
        a = 2 * PI * u; r = R(a); q = min(1.0, v / 0.42); e = 1 if v < 0.42 else 1 - (v - 0.42) / 0.58; z = h * 0.80 * q if v < 0.42 else h * (0.80 + 0.20 * (1 - e ** 3)); b = (0.90 + 0.10 * math.sin(PI * q)) if v < 0.42 else 1.0 - (1 - e) * 1.0
        x, y = w / 2 * r * b * math.cos(a), l / 2 * r * b * math.sin(a); z += 0.0016 * math.sin(x * 90 + k) * math.cos(y * 70) * (v > 0.42) * min(1, (1 - e) * 4); return (x, y, z)
    def tono(u, v):
        a = 2 * PI * u; g = grasa is not None and v < 0.60 and math.cos(a - 0.3 - k) > 0.35
        if g: return mezcla(grasa, c2, 0.12 + 0.2 * F.azar(int(u * 40)))
        e = 1 - max(0.0, (v - 0.42) / 0.58); x, y = e * math.cos(a), e * math.sin(a); ve = math.sin(x * 9 + 3 * math.sin(y * 5 + k)) * math.sin(y * 13 + k)
        return mezcla(mezcla(c, c2, 0.75 * max(0.0, 1 - v / 0.45)), "#e6c9b4" if not marcas else "#2a140c", (0.55 * max(0.0, ve - 0.55) / 0.45 if not marcas else 0.35 * max(0.0, ve)) if v > 0.45 and o.fino else 0)
    F.tela(o, f, np.linspace(0, 1, 45 if o.fino else 12), [0, 0.12, 0.28, 0.42] + list(np.linspace(0.47, 0.999, 13)) if o.fino else [0, 0.42, 0.60, 0.999], "comida_brillo", tono)
    if marcas:
        for j in range(-2, 3):                                                          # las marcas siguen el lomo de la carne
            y0 = j * l * 0.17; med = 0.40 * w * math.sqrt(max(0.05, 1 - (y0 / (l * 0.50)) ** 2)); P = []
            for i in range(9 if o.fino else 3): x = -med + 2 * med * i / (8 if o.fino else 2); y = y0 + x * 0.45; e = min(1.0, math.hypot(2 * x / w, 2 * y / l)); P.append((x, y, h * (0.80 + 0.20 * (1 - e ** 3)) + 0.0010))
            o.tubo(P, 0.0030, "comida_brillo", 4 if o.fino else 3, "#26130c") if o.fino else o.malla(np.array([(x, y + s * 0.0035, z + 0.0008) for x, y, z in P for s in (-1, 1)]), np.array([(0, 2, 3), (0, 3, 1), (2, 4, 5), (2, 5, 3)]), "comida_brillo", "#26130c", 0)


def _elote(o, largo, r, asado=False, k=0):
    """Mazorca acostada en Y, centrada: hileras de granos que se achican hacia la punta."""
    def f(u, v):
        a = 2 * PI * u; q = r * math.sin(PI * min(1, 0.22 + 0.78 * v) ** 0.95 * 0.985) ** 0.55 if v < 0.995 else r * 0.12
        if o.fino: q *= 0.93 + 0.11 * abs(math.sin(a * 7)) ** 0.7 * abs(math.sin(v * PI * 19.5)) ** 0.7
        return (q * math.cos(a), -largo / 2 + largo * v, q * math.sin(a))
    tono = lambda u, v: mezcla(mezcla("#e0b850", "#efd080", F.azar(int(u * 14), int(v * 19.5))), "#3a200e", (0.85 if F.azar(int(u * 14) + k, int(v * 19.5)) > 0.70 else 0.12) if asado and o.fino else 0.30 * (int(u * 7) % 2) if asado else 0)
    surco = lambda u, v: mezcla(tono(u, v), "#7a5220", 0.55 * (1 - abs(math.sin(2 * PI * u * 7)) ** 0.5 * abs(math.sin(v * PI * 19.5)) ** 0.5)) if o.fino else tono(u, v)      # entre grano y grano se hace sombra
    F.tela(o, f, np.linspace(0, 1, 57 if o.fino else 9), np.linspace(0, 1, 40) if o.fino else (0, 0.25, 0.75, 1), "comida_brillo", surco, voltea=True)


@asa("parrillada", "Parrilla con carne, camarones, elotes y nopales", "sobre la rejilla del asador", 1290, None)
def parrillada(o):
    for i, (x, y, w, l, rz, c) in enumerate(((-0.28, 0.08, 0.125, 0.185, 12, "#6a3a28"), (-0.28, -0.12, 0.135, 0.165, -20, "#603022"), (-0.135, 0.06, 0.110, 0.175, 5, "#74422e"))):
        with o.en(x, y, 0, rz=rz): _corte(o, w, l, 0.028, i * 2 + 1, c, "#43241a", True, "#c99a62")
    for i in range(3):                                                                  # elotes
        with o.en(0.02 + 0.006 * math.sin(i * 3), -0.14 + i * 0.075, 0.0235, rz=88 + 6 * i): _elote(o, 0.17, 0.0235, True, i)
    for i in range(3):                                                                  # brochetas de camarón con pimiento y cebolla
        with o.en(0.2, 0.12 - i * 0.075, 0.016, rz=-4 + 4 * i):
            o.tubo([(-0.125, 0, 0), (0.158, 0, 0)], 0.0017, "madera_obj", 3, "olivo")
            for k in range(5):
                with o.en(-0.08 + k * 0.045, 0, 0, rz=30 + 15 * math.sin(k * 3 + i), rx=14 * math.sin(k * 2)):
                    if k % 2:
                        c = ("#5b7f42", "#a83f2c", "#d0a53c")[(i + k // 2) % 3]; F.tela(o, lambda u, v: ((u - 0.5) * 0.027, (v - 0.5) * 0.027, 0.005 + 0.006 * (1 - (2 * u - 1) ** 2)), np.linspace(0, 1, 7 if o.fino else 3), (0, 1), "comida_brillo", c); F.tela(o, lambda u, v: ((u - 0.5) * 0.027, (v - 0.5) * 0.027, 0.000 + 0.006 * (1 - (2 * u - 1) ** 2)), np.linspace(0, 1, 7 if o.fino else 3), (0, 1), "comida_brillo", mezcla(c, "#f0e6c0", 0.35), voltea=True)
                    else:
                        n = 26 if o.fino else 5; P = [(0.0155 * math.cos(a), 0.0155 * math.sin(a), 0.004) for a in np.linspace(-0.2, 4.0, n)]; rr = [(0.0098 - 0.0060 * (j / (n - 1)) ** 1.6) * (1 + (0.09 * math.sin(j * 2 * PI / 4) if o.fino else 0)) for j in range(n)]
                        o.tubo(P, rr, "comida_brillo", 5 if not o.fino else 6, "#dc9068")
                        with o.en(*P[-1], rz=150): F.tela(o, lambda u, v: ((2 * u - 1) * (0.003 + 0.007 * v), 0.013 * v, 0.002), (0, 0.5, 1), (0, 1), "comida_brillo", "#b9512f")
    for i in range(2):                                                                  # nopales
        with o.en(-0.12 + 0.3 * i, -0.13 - 0.03 * i, 0, rz=30 * i - 10):
            n = 34 if o.fino else 11; F.tela(o, lambda u, v: (lambda a, e: (0.048 * e * math.cos(a) * (1 + 0.16 * math.sin(a)), 0.078 * e * math.sin(a), 0.0035 + 0.0085 * (1 - e ** 5)))(2 * PI * u, 1 - v), np.linspace(0, 1, n + 1), (0, 0.06, 0.25, 0.999) if o.fino else (0, 0.12, 0.999), "comida_brillo", lambda u, v: mezcla("#5c7440", "#7b8f50", v))
            for j in range(-2, 3):
                m = 0.036 * math.sqrt(1 - (j / 2.9) ** 2); o.malla(np.array([(-m, j * 0.024 - 0.0028, 0.0124), (m, j * 0.024 + 0.0052, 0.0124), (m, j * 0.024 + 0.0095, 0.0124), (-m, j * 0.024 + 0.0015, 0.0124)]), np.array([(0, 1, 2), (0, 2, 3)]), "comida_brillo", "#2c3018", 0)


def _romero(o, largo, k=0):
    """Rama de romero: el tallo y sus agujas."""
    F.hilo(o, [(0, 0, 0.003), (0.003, largo * 0.5, 0.007), (-0.002, largo, 0.004)], 0.0012, "madera_obj", 3, "#6a5238", 1, tapas=False); n = 34 if o.fino else 7; P, T, C = [], [], []
    for i in range(n):
        t = (i + 0.5) / n; a = i * 2.4 + k; L = 0.017 * (1 - 0.45 * t) * (1 if o.fino else 1.5); b = np.array([0.003 * math.sin(PI * t), largo * t, 0.005]); d = np.array([math.cos(a) * 0.8, 0.62, abs(math.sin(a)) * 0.55]); d /= np.linalg.norm(d); s = np.cross(d, (0, 0, 1)); s /= np.linalg.norm(s); w = 0.0011 if o.fino else 0.0028
        j = len(P); P += [b - s * w, b + s * w, b + d * L + (0, 0, -0.002)]; T += [(j, j + 1, j + 2)]
    for T in (np.array(T), np.array(T)[:, [0, 2, 1]]): o.malla(np.array(P), T, "comida", mezcla("#7d9a70", "#a3b88a", F.azar(k)) if o.fino else mezcla("#55704e", "#7d9468", F.azar(k)), 180)


@asa("charola_carnes", "Tabla con cortes crudos y romero", "barra del asador", 820)
def charola_carnes(o):
    F.apila(o, [(0.452, 0.272, 0.026, 0), (0.46, 0.28, 0.030, 0.004), (0.46, 0.28, 0.030, 0.0185), (0.453, 0.273, 0.027, 0.022), (0.428, 0.248, 0.018, 0.022), (0.424, 0.244, 0.016, 0.0195), (0.418, 0.238, 0.014, 0.0195), (0.414, 0.234, 0.012, 0.022)] if o.fino else [(0.46, 0.28, 0.030, 0), (0.46, 0.28, 0.030, 0.022)], "madera_obj", "nogal", 3)
    for i, (x, y, w, l, rz) in enumerate(((-0.13, 0.02, 0.135, 0.185, 10), (0.02, -0.01, 0.125, 0.19, -8), (0.15, 0.03, 0.105, 0.165, 20))):
        with o.en(x, y, 0.022, rz=rz): _corte(o, w, l, 0.032, i * 1.7 + 0.4, "#7c3a34", "#5c2a27", False, "#d9c6a8")
    for i in range(3):
        with o.en(-0.075 + 0.085 * i, 0.055 - 0.012 * i, 0.053 if i else 0.050, rz=-70 + i * 28): _romero(o, 0.095, i)
    for i in range(30 if o.fino else 5):                                                # sal en grano y pimienta
        a = i * 2.39996; q = 0.028 * math.sqrt((i + 0.5) / 30)
        with o.en(0.165 + q * math.cos(a), -0.093 + q * math.sin(a) * 0.7, 0.022, rz=i * 40): o.caja(0.0026 if o.fino else 0.009, 0.0022 if o.fino else 0.008, 0.0020, "comida", "#f0ece2" if i % 5 else "#3a3028")


@asa("canasta_elotes", "Canasta con elotes, chiles y limones", "barra del asador", 1300)
def canasta_elotes(o):
    F.cesta(o, [(0.120, 0), (0.158, 0.020), (0.178, 0.065), (0.186, 0.104)], "#b8945e", "#8f6c3e", 7, 22, 18, labio=0.009)
    with o.en(0, 0, 0.050): F.torno(o, [(0.150, 0), (0, 0.004)], "mimbre", 12, "#6a4c2a")
    for i in range(4):
        with o.en(-0.075 + i * 0.047, 0.020 + 0.008 * math.sin(i * 2), 0.092 + 0.010 * (i % 2), rx=-20, rz=5 * math.sin(i * 2.4)):
            _elote(o, 0.185, 0.0245, k=i)
            for k in range(7 if o.fino else 3):                                         # las hojas jaladas hacia atrás
                a = k * 2 * PI / (7 if o.fino else 3) + 0.4 + i
                def hj(u, v, a=a): e = 2 * u - 1; q = 0.022 + 0.016 * math.sin(PI * min(1, v * 0.9)); b = a + e * 0.62 * math.sin(PI * min(1, 0.25 + 0.75 * v)); return (q * math.cos(b), -0.080 + 0.050 * v - 0.115 * v * v, q * math.sin(b) + 0.010 * v * v * math.sin(a))
                F.tela(o, hj, np.linspace(0, 1, 5 if o.fino else 3), np.linspace(0, 1, 9 if o.fino else 3), "comida", lambda u, v: mezcla("#a8b070", "#6f8548", v), voltea=True); F.tela(o, lambda u, v: tuple(np.array(hj(u, v)) * (0.96, 1, 0.96)), (0, 1), (0, 0.5, 1), "comida", "#c0c48c")
    for i in range(5):
        with o.en(0.112 * math.cos(i * 0.62 - 2.7), 0.105 * math.sin(i * 0.62 - 2.7), 0.056 + 0.012 * (i % 2), rz=i * 70, rx=70): F.torno(o, [(0, -0.0245), (0.0060, -0.0225), (0.0170, -0.0150), (0.0215, 0), (0.0170, 0.0150), (0.0070, 0.0220), (0.0030, 0.0255), (0, 0.0265)], "comida_brillo", 10, mezcla("#7f9c3e", "#a3b552", F.azar(i)), 2, suave=180)
    for i in range(4):                                                                  # chiles
        with o.en(0.095 + 0.016 * (i % 2), -0.045 + i * 0.020, 0.080 + 0.007 * (i % 2), rz=20 + i * 33):
            c = ("#a8392a", "#4f7238", "#a8392a", "#c0562e")[i]; F.hilo(o, [(-0.042, 0, 0.004), (-0.020, 0.004, 0.006), (0.010, 0.005, 0.005), (0.038, -0.004, 0.000)], [0.0068, 0.0084, 0.0066, 0.0010], "comida_brillo", 6, c, 1); F.hilo(o, [(-0.041, 0, 0.004), (-0.050, -0.002, 0.006), (-0.060, -0.001, 0.012)], [0.0046, 0.0018, 0.0015], "comida", 4, "#5f7a3a", 1)


@asa("saco_carbon", "Saco de carbón de encino", "bajo el asador", 420, None)
def saco_carbon(o):
    """Saco de papel kraft, lleno a dos tercios: panza con quiebres, boca doblada y cosida con hilo, etiqueta que sigue la panza."""
    c = "#b3966a"
    def f(u, v):
        a = 2 * PI * u; q = min(1, v / 0.05); t = max(0.0, (v - 0.62) / 0.38); w = 0.150 * (0.90 + 0.10 * q) * (1 + 0.03 * math.sin(PI * v)) + 0.006 * t; d = 0.092 * (0.86 + 0.14 * q) * (1 + 0.10 * math.sin(PI * min(1, v * 1.25))) * (1 - 0.90 * t ** 1.25) + 0.002; n = 0.36 + 0.45 * t
        x, y = w * math.copysign(abs(math.cos(a)) ** n, math.cos(a)), d * math.copysign(abs(math.sin(a)) ** n, math.sin(a)); k = 0.0042 * (abs(math.sin(x * 31 + v * 9 + (y > 0))) + abs(math.sin(x * 17 - v * 15 + 1)) - 0.9) * math.sin(PI * min(1, v * 1.1)) * (abs(math.sin(a)) > 0.3)
        return (x - math.copysign(0.020 * t * (1 - t) * 2, x) * (abs(math.sin(a)) < 0.4), y + math.copysign(k, y), 0.002 + 0.424 * v)
    us, vs = (np.linspace(0, 1, 73), np.linspace(0, 1, 34)) if o.fino else ([0, 0.04, 0.10, 0.18, 0.25, 0.32, 0.40, 0.46, 0.5, 0.54, 0.60, 0.75, 0.90, 0.96, 1], [0, 0.05, 0.35, 0.62, 0.84, 1])
    F.tela(o, f, us, vs, "papel", lambda u, v: mezcla(c, "#7a6040", 0.14 * F.azar(int(u * 24), int(v * 11)) if o.fino else 0), suave=30 if o.fino else 55)
    def parejo(s, v): x = 0.84 - 1.68 * s; return f(math.acos(math.copysign(abs(x) ** 2.78, x)) / (2 * PI), v)      # la etiqueta avanza por el ancho del papel, no por el ángulo
    F.calca(o, parejo, 0.0, 1.0, 0.16, 0.60, IMP, ATLAS.uv("et_carbon"), 4, 3, 0.0022)
    with o.en(0, 0.0045, 0.402): F.bloque(o, 0.312, 0.012, 0.046, 0.003, "papel", "#9f8258", 0.003, 1, fondo=True)
    if o.fino:
        for z in (0.418, 0.436): F.puntadas(o, [(-0.150, 0.0108, z), (0.150, 0.0108, z)], "papel", "#ece2cb", 0.0065, 0.0100, 0.0016, 0, (0, 1, 0))
        F.hilo(o, [(0.150, 0.010, 0.436), (0.166, 0.016, 0.425), (0.170, 0.012, 0.395), (0.164, 0.018, 0.370)], 0.0014, "papel", 4, "#ece2cb", 1)


@asa("lena_apilada", "Leña apilada", "junto al fuego y al asador", 760)
def lena_apilada(o):
    """Rajas de encino: unas redondas con su corteza, otras partidas al medio o en cuartos; en la testa se ven los anillos y las grietas."""
    k = 0; m = 26 if o.fino else 6
    for g in range(4):
        for i in range(6 - g):
            r = 0.050 + 0.005 * math.sin(k * 2.7); tipo = (0, 1, 0, 2, 0, 1, 0)[k % 7]; gi = 2.1 * k; L = 0.34 + 0.02 * math.sin(k * 1.9)
            cz = 0.052 + g * 0.0925; cx = (i - (5 - g) / 2) * 0.109
            def ring(k=k, r=r, tipo=tipo, gi=gi):
                P = []
                for j in range(m):
                    a = 2 * PI * j / m; q = r * (1 + 0.055 * math.sin(3 * a + k) + 0.035 * math.sin(5 * a + k * 2) + (0.075 * (F.azar(j, k) - 0.35) if o.fino else 0)); x, y = q * math.cos(a), q * math.sin(a)
                    if tipo == 1: y = min(y, 0.014 + 0.004 * math.sin(k + j))
                    if tipo == 2: y = min(y, 0.010); x = min(x, 0.012)
                    P.append((x, y))
                return P
            R = ring(); ca = ("#5c4634", "#6b5340", "#4d3b2d")[k % 3]; plano = [abs(math.hypot(x, y) - r) > 0.008 for x, y in R]
            with o.en(cx, 0.008 * math.sin(k * 3.1), cz, rx=90, rz=0):
                with o.en(0, 0, -L / 2, rz=math.degrees(0.35 * math.sin(gi))):
                    zs = np.linspace(0, L, 10) if o.fino else (0, L); rug = [[0 if plano[j] or not o.fino else 0.085 * (F.azar(j + 3 * (iz // 3), iz + k) - 0.5) for j in range(m)] for iz in range(len(zs))]; P = [(x * (1 + rug[iz][j] + (0.012 * math.sin(z * 40 + k) if o.fino else 0)), y * (1 + rug[iz][j] * (not plano[j]) + (0.012 * math.sin(z * 33 + k) if o.fino else 0)), z) for iz, z in enumerate(zs) for j, (x, y) in enumerate(R)]
                    C = np.array([mezcla("#c09a68" if plano[j] else ca, "#2c2018", (0.16 * F.azar(j, k) if plano[j] else min(0.75, max(0.0, 0.32 - 6.0 * rug[iz][j] + 0.2 * F.azar(j, iz)))) if o.fino else 0.1 * (j % 2)) for iz, z in enumerate(zs) for j in range(m)]); T = [t for q in range(len(zs) - 1) for j in range(m) for n in [(j + 1) % m] for t in ((q * m + j, q * m + n, (q + 1) * m + n), (q * m + j, (q + 1) * m + n, (q + 1) * m + j))]; o.malla(np.array(P), np.array(T), "madera_obj", C, 45)
                    cx2, cy2 = np.mean(R, axis=0)
                    for z, s in ((0, -1), (L, 1)):                                      # la testa
                        an = (1.0, 0.92, 0.90, 0.62, 0.34) if o.fino else (1.0,); col = ("#4a3828", "#4a3828", "#cba877", "#b8925e", "#cfad7c") if o.fino else ("#c3a071",)
                        Q = [(cx2 + (x - cx2) * e, cy2 + (y - cy2) * e, z) for e in an for x, y in R] + [(cx2, cy2, z)]; C2 = np.array([mezcla(c, c, 0) for c in col for _ in range(m)] + [mezcla("#a8804e", "#a8804e", 0)]); w = (len(an) - 1) * m
                        T2 = [t for q in range(len(an) - 1) for j in range(m) for n in [(j + 1) % m] for t in ((q * m + j, q * m + n, (q + 1) * m + n), (q * m + j, (q + 1) * m + n, (q + 1) * m + j))] + [(w + j, w + (j + 1) % m, len(Q) - 1) for j in range(m)]; T2 = np.array(T2); o.malla(np.array(Q), T2 if s > 0 else T2[:, [0, 2, 1]], "madera_obj", C2, 0)
            k += 1


# ── Azotea y terraza ────────────────────────────────────────────────────────────────────────────────────────
ter = _cosa("terraza y azotea")


@ter("antorcha", "Antorcha de latón con flama", "orillas de la terraza de noche", 420)
def antorcha(o):
    _cuerpo(o, [(0.104, 0), (0.111, 0.003), (0.111, 0.013), (0.104, 0.018), (0.035, 0.022), (0.022, 0.032), (0.0185, 0.050)], "hierro", 20)
    F.hilo(o, [(0, 0, 0.030), (0, 0, 0.10), (0, 0, 0.72), (0, 0, 1.345)], [0.0155, 0.0135, 0.0150, 0.0118], "madera_obj", 9, "nogal", 1)
    _cuerpo(o, [(0.0142, 1.322), (0.0165, 1.326), (0.0165, 1.342), (0.0145, 1.348), (0.0210, 1.360), (0.0420, 1.388), (0.0535, 1.425), (0.0560, 1.470), (0.0520, 1.500), (0.0545, 1.506), (0.0545, 1.512), (0.0500, 1.515), (0.0290, 1.519), (0.0150, 1.523), (0.0145, 1.532), (0.0095, 1.534), (0, 1.530)], "laton", 16)
    if o.fino:
        for i in range(10):
            a = i * PI / 5; o.tubo([(0.0425 * math.cos(a), 0.0425 * math.sin(a), 1.3885), (0.0548 * math.cos(a), 0.0548 * math.sin(a), 1.4255), (0.0573 * math.cos(a), 0.0573 * math.sin(a), 1.4700), (0.0532 * math.cos(a), 0.0532 * math.sin(a), 1.4990)], 0.0011, "laton", 4)
    F.torno(o, [(0.0070, 1.522), (0.0190, 1.545), (0.0215, 1.572), (0.0150, 1.610), (0.0060, 1.650), (0, 1.684)], "luz_vela", 10, None, 2, suave=180)


@ter("agave_maceta", "Agave en maceta de barro", "azotea y terraza", 1000)
def agave_maceta(o):
    """Agave azul: pencas gruesas en roseta, acanaladas, con espinas en la orilla y púa oscura; las de afuera caen, las del centro van cerradas."""
    _maceta(o, 0.21, 0.34, "barro"); n = 26 if o.fino else 20
    for i in range(n):
        t = i / (n - 1); a0 = 12 + 66 * t ** 0.85; L = 0.40 - 0.15 * t; W = 0.036 - 0.010 * t; c = mezcla("#7d978c", "#9db0a0", F.azar(i))
        def f(u, v, a0=a0, L=L, W=W):
            e = 2 * u - 1; w = W * (0.62 + 0.75 * math.sin(PI * min(1, v * 1.02) ** 0.8) ** 0.9) * (1 - v ** 3) ** 0.8; b = math.radians(a0 + 26 * v * (1 - t * 0.7)); y, z = 0.016 + L * v * math.cos(b), L * v * math.sin(b); d = 0.30 * w * e * e
            return (w * e, y - d * math.sin(b), z + d * math.cos(b))
        with o.en(0, 0, 0.318 + 0.030 * t, rz=i * 137.508):
            vs = np.linspace(0, 0.985, 12) if o.fino else (0, 0.33, 0.70, 0.985); us = np.linspace(0, 1, 9) if o.fino else (0, 0.5, 1)
            F.tela(o, f, us, vs, "comida", lambda u, v: mezcla(mezcla(c, "#c9cfae", 0.55 * abs(2 * u - 1) ** 6), "#5f7568", 0.30 * (1 - v))); F.tela(o, lambda u, v: (lambda p: (p[0], p[1] + 0.0055 * (1 - (2 * u - 1) ** 2) * (1 - v), p[2] - 0.0075 * (1 - (2 * u - 1) ** 2) * (1 - v)))(f(u, v)), us, vs, "comida", mezcla(c, "#4a6054", 0.35), voltea=True)
            p, q = np.array(f(0.5, 0.96)), np.array(f(0.5, 0.80)); d = (p - q) / np.linalg.norm(p - q)
            if o.fino:
                o.tubo([p, p + d * 0.022], [0.0022, 0.0003], "comida", 4, "#3a241a")
                for v in np.linspace(0.14, 0.90, 11):
                    for u in (0, 1): b = np.array(f(u, v)); s = 1 if u else -1; o.tubo([b, b + (s * 0.0045, 0.0022, 0.0015)], [0.0011, 0.0002], "comida", 3, "#5a3422", tapas=False)


@ter("bugambilia_maceta", "Bugambilia en maceta grande", "terraza y azotea", 1000)
def bugambilia_maceta(o):
    _maceta(o, 0.23, 0.42, "#d3c9b5")
    for i in range(5):
        a = i * 1.257; F.hilo(o, [(0.026 * math.cos(a), 0.026 * math.sin(a), 0.385), (0.050 * math.cos(a + 0.5), 0.050 * math.sin(a + 0.5), 0.60), (0.14 * math.cos(a), 0.14 * math.sin(a), 0.85), (0.3 * math.cos(a), 0.3 * math.sin(a), 1.12)], [0.0125, 0.0105, 0.0080, 0.0035], "madera_obj", 5, "#6f5b48", 1)
    for i in range(46):                                                                 # ramas floridas escaneadas y, entre ellas, sus hojas
        t = (i + 0.5) / 46; a, b = i * 2.39996, math.acos(1 - 1.65 * t); flor = i % 3 != 2
        with o.en(0.10 * math.sin(b) * math.cos(a), 0.10 * math.sin(b) * math.sin(a), 0.90 + 0.12 * math.cos(b), rz=math.degrees(a) - 90, ry=25 * (i % 3 - 1)):
            o.follaje("florBugan" if flor else "ramaArbusto", 0.44 + 0.07 * (i % 4), 0.36, a0=90 - math.degrees(b) * 0.95, cae=48, pliegue=0.1, n=3, tinte=("#d0407c", "#dc6494", "#b83a70")[i % 3 if i % 5 else 1] if flor else "#ffffff")
    if o.fino:                                                                          # brácteas de a tres, con su florecita blanca al centro
        for i in range(150):
            t = (i + 0.5) / 150; a, b = i * 2.39996 + 0.7, math.acos(1 - 1.62 * t); r = 0.40 + 0.075 * F.azar(i); x, y, z = r * math.sin(b) * math.cos(a), r * math.sin(b) * math.sin(a), 0.93 + 0.36 * math.cos(b) - 0.05 * F.azar(i, 1); c = mezcla("#c0386f", "#e07aa2", F.azar(i, 2))
            with o.en(x, y, z, rz=math.degrees(a), ry=math.degrees(b) * 0.9 + 25 * (F.azar(i, 3) - 0.5)):
                for k in range(3):
                    with o.en(rz=120 * k + 40 * F.azar(i, 4)): F.tela(o, lambda u, v: ((2 * u - 1) * 0.0165 * math.sin(PI * min(1, 0.06 + 0.90 * v)) ** 0.8, 0.003 + 0.034 * v * math.cos(0.75 * (1 - v * 0.5)), 0.026 * v * (1 - 0.35 * v) + 0.005 * abs(2 * u - 1)), (0, 0.5, 1), (0, 0.3, 0.65, 1), "mate", lambda u, v: mezcla(c, "#f0b8c8", 0.35 * (1 - v)))
                if i % 2: F.torno(o, [(0.0012, 0.004), (0.0014, 0.018), (0.0032, 0.020), (0, 0.0205)], "mate", 5, "#f2ecd6")


@ter("farol_mimbre", "Farol de mimbre con vela", "piso de la terraza y de la azotea", 700)
def farol_mimbre(o):
    """Farol de varas curvas sobre base de teca: aros tejidos arriba, al centro y abajo, cristal por dentro, vela y asa de piel."""
    n = 20 if o.fino else 12; r = lambda z: 0.128 + 0.040 * math.sin(PI * min(1, max(0, (z - 0.012) / 0.295)) ** 0.9)
    _cuerpo(o, [(0.126, 0), (0.132, 0.002), (0.132, 0.012), (0.127, 0.015), (0, 0.0152)], "madera_obj", 20 if o.fino else 14, "teca")
    zs = np.linspace(0.012, 0.306, 9) if o.fino else (0.012, 0.11, 0.21, 0.306)
    for i in range(n): a = 2 * PI * i / n; o.tubo([(r(z) * math.cos(a), r(z) * math.sin(a), z) for z in zs], 0.0036 if o.fino else 0.0050, "mimbre", 4 if o.fino else 3, mezcla("#b8945e", "#97743f", F.azar(i)), tapas=False)
    if o.fino:
        for z0, k in ((0.018, 5), (0.150, 4), (0.284, 5)):                              # tejido apretado en los tres aros
            for j in range(k):
                z = z0 + j * 0.0062; m = n * 2; o.tubo([((r(z) + 0.0036 * (1 if (i // 2 + j) % 2 else -1)) * math.cos(2 * PI * (i + 0.5) / m), (r(z) + 0.0036 * (1 if (i // 2 + j) % 2 else -1)) * math.sin(2 * PI * (i + 0.5) / m), z) for i in range(m)], 0.0031, "mimbre", 3, ("#a9854e", "#8f6c3e")[j % 2], cerrado=True, liso_ya=True)
    else:
        for z, h in ((0.018, 0.026), (0.150, 0.022), (0.284, 0.026)): F.torno(o, [(r(z) + 0.0055, z), (r(z + h) + 0.0055, z + h)], "mimbre", 12, "#9c7946"); F.tela(o, lambda u, v: ((r(z) - 0.004) * math.cos(-2 * PI * u), (r(z) - 0.004) * math.sin(-2 * PI * u), z + h * v), np.linspace(0, 1, 11), (0, 1), "mimbre", "#6a4c2a")
    with o.en(0, 0, 0.015): F.torno(o, [(0.040, 0), (0.0415, 0.002), (0.0415, 0.103), (0.0390, 0.107), (0.0300, 0.1035), (0.0120, 0.1010), (0, 0.1005)] if o.fino else [(0.0415, 0), (0.0415, 0.106), (0.0300, 0.1035), (0, 0.1005)], "cera", 12 if o.fino else 9, "#efe5cf")
    _llama(o, 0.125, 0.035)
    if o.fino: o.tubo([(0, 0, 0.114), (0.0008, 0, 0.122), (0.0004, 0, 0.128)], 0.0011, "cera", 4, "#2a2018")
    F.hilo(o, [(-0.128, 0, 0.290), (-0.127, 0, 0.330), (-0.092, 0, 0.405), (0, 0, 0.436), (0.092, 0, 0.405), (0.127, 0, 0.330), (0.128, 0, 0.290)], [0.0062, 0.0068, 0.0076, 0.0080, 0.0076, 0.0068, 0.0062], "cuero", 5, "#75492c", 1, aplasta=0.7)


def _hielera_fina(o):
    """La cubitera de cerca: plata con cordones y asas de anillo, hielo de verdad, y la botella con su etiqueta, su alambre y su papel de estaño."""
    from familias.mesa import ATLAS as AM, IMP as IM
    _cuerpo(o, [(0.066, 0), (0.0775, 0.0015), (0.0815, 0.0065), (0.0800, 0.0110), (0.0822, 0.0180), (0.1035, 0.1860), (0.1050, 0.1940), (0.1090, 0.1990), (0.1105, 0.2030), (0.1085, 0.2060), (0.1045, 0.2045), (0.1005, 0.1960), (0.0985, 0.1700)], "plata", 26)
    for z, r in ((0.0300, 0.0838), (0.0345, 0.0844), (0.1560, 0.0998), (0.1605, 0.1004)):
        with o.en(0, 0, z): F.aro(o, r, 0.0011, "plata", 30, 5)
    o.revolucion([(0.1, 0.176), (0.05, 0.180), (0, 0.178)], "satinado", 12, "#e6f1f4")
    for i in range(24):
        a, q = i * 2.39996, 0.080 * math.sqrt((i + 2.5) / 26.5)
        with o.en(q * math.cos(a), q * math.sin(a), 0.176 + 0.010 * F.azar(i), rz=i * 61, rx=30 * (F.azar(i, 1) - 0.5), ry=30 * (F.azar(i, 2) - 0.5)): F.bloque(o, 0.025, 0.025, 0.022, 0.005, "cristal", None, 0.0040, 2, fondo=True)
    for s in (-1, 1):
        with o.en(s * 0.1010, 0, 0.1660, ry=90 * s): F.torno(o, [(0.0120, 0), (0.0110, 0.0030), (0.0060, 0.0052), (0, 0.0056)], "plata", 12)
        o.tubo([(s * (0.1075 + 0.0125 * math.sin(a / 2) ** 2), 0.0210 * math.sin(a), 0.1460 + 0.0210 * math.cos(a)) for a in [2 * PI * i / 26 for i in range(26)]], 0.0028, "plata", 6, cerrado=True)
    with o.en(0.012, 0, 0.085, rx=-13, rz=20):                                          # la botella
        R, H = 0.045, 0.308; pf = [(0.80 * R, 0), (R, 0.016 * H), (R, 0.36 * H), (0.955 * R, 0.46 * H), (0.82 * R, 0.55 * H), (0.61 * R, 0.645 * H), (0.45 * R, 0.74 * H), (0.375 * R, 0.83 * H), (0.36 * R, 0.90 * H)]
        pr, _ = F.liso(pf, 6, 80); zs, rs = pr[:, 1], pr[:, 0]; f = lambda u, v, d=0.0: (lambda z: ((float(np.interp(z, zs, rs)) + d) * math.cos(2 * PI * u), (float(np.interp(z, zs, rs)) + d) * math.sin(2 * PI * u), z))(v * H)
        _cuerpo(o, pf, "vidrio_color", 22, "#23381f", 180)
        F.calca(o, f, 0.06, 0.44, 0.335, 0.500, IM, AM.uv("et_espumoso"), 6, 3, 0.0005)
        F.tela(o, lambda u, v: f(u, v, 0.0006), np.linspace(0.10, 0.40, 13), np.linspace(0.690, 0.735, 3), "satinado", "#d8b45c")
        _cuerpo(o, [(0.0178, 0.755 * H), (0.0186, 0.760 * H), (0.0180, 0.840 * H), (0.0178, 0.900 * H), (0.0196, 0.915 * H), (0.0198, 0.930 * H), (0.0180, 0.945 * H), (0.0192, 0.962 * H), (0.0188, 0.985 * H), (0.0120, 0.999 * H), (0, 1.004 * H)], "satinado", 18, "#cfa94e", 180)
        for k in range(4): a = k * PI / 2 + 0.4; o.tubo([(0.0204 * math.cos(a), 0.0204 * math.sin(a), 0.922 * H), (0.0200 * math.cos(a), 0.0200 * math.sin(a), 0.965 * H), (0.0130 * math.cos(a), 0.0130 * math.sin(a), 1.001 * H), (0.004 * math.cos(a), 0.004 * math.sin(a), 1.007 * H)], 0.0007, "plata", 4)
        with o.en(0, 0, 0.922 * H): F.aro(o, 0.0204, 0.0007, "plata", 22, 4)
    pq = [(0, 0.0930, 0.172), (0.12, 0.0985, 0.194), (0.20, 0.1035, 0.2070), (0.26, 0.1088, 0.2092), (0.32, 0.1132, 0.2055), (0.40, 0.1120, 0.190), (1.0, 0.0985, 0.082)]      # la servilleta: monta el labio y cae pegada a la plata
    def paño(u, v):
        a = -PI / 2 + (u - 0.5) * 1.15 * (1 - 0.10 * max(0.0, v - 0.4)); r, z = (float(np.interp(v, [p[0] for p in pq], [p[k] for p in pq])) for k in (1, 2)); q = max(0.0, (v - 0.30) / 0.70)
        r += 0.0022 + 0.0085 * q ** 0.7 * (0.5 + 0.5 * math.sin(u * 19 + 0.6 * math.sin(v * 5))) ** 1.6 + 0.0010 * math.sin(u * 47 + v * 9) * q
        return (r * math.cos(a), r * math.sin(a), z - 0.020 * q * (0.5 + 0.5 * math.sin(u * 19)) - 0.022 * q * (1 - abs(2 * u - 1)))
    F.tela(o, paño, np.linspace(0, 1, 40), sorted(set(list(np.linspace(0, 0.42, 11)) + list(np.linspace(0.42, 1, 10)) + [0.93, 0.95])), "textil", lambda u, v: "#8fa7ab" if 0.925 < v < 0.955 else "#f2eee4")


@ter("champana_hielera", "Champaña en hielera de pie con dos copas", "borde del jacuzzi", 1400)
def champana_hielera(o):
    if o.fino: _hielera_fina(o)
    else: o.pon("cubitera", 0, 0, 0)
    o.pon("copa_espumoso_servida", 0.2, 0.05, 0); o.pon("copa_espumoso_servida", 0.2, -0.06, 0)
