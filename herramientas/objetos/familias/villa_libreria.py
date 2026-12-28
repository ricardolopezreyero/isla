# RLR · Isla La Encantada — Ricardo López Reyero
# Familia VILLA, tercera parte: el librero, la mesa de juegos y el arte (cuadros enmarcados, tapiz y escultura).
import math

import numpy as np

from lib import PI, arco, circulo, curva, mezcla, rect_redondo
from familias.villa import ATLAS, CUADROS, IMP, _cosa, _cuerpo, _de_pie, _impresa, _libro

_RLR = "Ricardo López Reyero"
lib_ = _cosa("librero")
TONOS_LIBRO = ("#e8e2d4", "#24424e", "#c4643f", "#d9a45e", "#5d7452", "#7a2a2a", "#efe6d2", "#3a3a3c", "#8aa6a0", "#b98a5c", "#1d4a57", "#f1ebdd")


def _fila(o, ancho, semilla, tonos=TONOS_LIBRO, acostados=0.0):
    """Libros parados a lo largo de X (lomo hacia +Y); cada uno con su alto, grueso, color y filete dorado."""
    x, k = -ancho / 2, semilla
    r = lambda n: math.modf(abs(math.sin((k + 1) * 12.99 + n * 78.23) * 43758.54))[0]
    while x < ancho / 2 - 0.02:
        g, h, f = 0.02 + 0.028 * r(1), 0.2 + 0.09 * r(2), 0.15 + 0.045 * r(3)
        g = min(g, ancho / 2 - x)
        c = tonos[int(r(4) * len(tonos)) % len(tonos)]
        incl = 11 if (k - semilla) % 9 == 7 and x + 0.08 < ancho / 2 else 0
        with o.en(x + g / 2, 0.09 - f / 2, 0, ry=-incl):
            o.caja(g - 0.0015, f, h, "papel", c)
            with o.en(0, 0, 0.004):
                o.caja(max(0.004, g - 0.007), f - 0.006, h - 0.001, "papel", "#efe6d2")
            if r(5) > 0.45:
                with o.en(0, f / 2 + 0.0004, h * 0.72, rx=90, rz=180):
                    o.lamina(g * 0.98, 0.012 + 0.03 * r(6), "satinado", "oro" if r(7) > 0.5 else "#f4eedd")
        x += g + (0.045 if incl else 0.0); k += 1


@lib_("libros_fila", "Fila de libros de 60 cm", "librero", 800, None)
def libros_fila(o):
    _fila(o, 0.6, 3)


@lib_("libros_fila_dos", "Fila de libros de 40 cm", "librero", 620, None)
def libros_fila_dos(o):
    _fila(o, 0.4, 41)


@lib_("libros_fila_clara", "Fila de libros forrados en tonos crudos", "librero", 620, None)
def libros_fila_clara(o):
    _fila(o, 0.42, 17, ("#e8e2d4", "#d9cfbb", "#f1ebdd", "#c9b99a", "#efe6d2"))


@lib_("libros_acostados", "Pila de libros acostados con una piedra encima", "librero y consola", 300)
def libros_acostados(o):
    z = 0
    for i, (w, l, g, c) in enumerate(((0.2, 0.27, 0.034, "#24424e"), (0.19, 0.25, 0.026, "#c4643f"), (0.18, 0.24, 0.03, "#e8e2d4"), (0.16, 0.21, 0.022, "#5d7452"))):
        with o.en(0.004 * (i % 2), 0, z, rz=90 + 5 * math.sin(i * 2)):
            _libro(o, l * 0.8, w * 1.25, g, c)
        z += g
    with o.en(0.01, 0, z):
        o.esfera(0.035, "piedra_obj", 9, 5, "#6a6864", sx=1.2, sz=0.55)


@lib_("sujetalibros", "Sujetalibros de travertino y latón", "a los lados de una fila de libros", 200)
def sujetalibros(o):
    for s in (0, 180):
        with o.en(0, 0, 0, rz=s):
            with o.en(0.23, 0, 0):
                o.caja(0.07, 0.1, 0.014, "laton", r=0.002)
            with o.en(0.2, 0.035, 0.014, rx=90):
                o.extrusion([(0, 0)] + [(0.085 * math.cos(a), 0.13 * math.sin(a)) for a in [i * PI / 14 for i in range(8)]], 0.07, "piedra_obj", "#d9c9ac", fondo=True, bisel=0.003)


@lib_("globo_terraqueo", "Globo terráqueo en pie de latón", "librero y oficina", 570, None)
def globo_terraqueo(o):
    _cuerpo(o, [(0.085, 0), (0.085, 0.012), (0.03, 0.03), (0.012, 0.045), (0.012, 0.07)], "madera_obj", 14, "nogal")
    with o.en(0, 0, 0.215, ry=23):
        n, m = 18, 10
        P, T, U = [], [], []
        u0, v0, u1, v1 = ATLAS.uv("globo")
        for j in range(m + 1):
            for i in range(n + 1):
                a, b = 2 * PI * i / n, PI * j / m
                P.append((0.125 * math.sin(b) * math.cos(a), 0.125 * math.sin(b) * math.sin(a), 0.125 * math.cos(b))); U.append((u0 + (u1 - u0) * i / n, v1 + (v0 - v1) * j / m if v1 > v0 else v0 + (v1 - v0) * (1 - j / m)))
        for j in range(m):
            for i in range(n):
                q = j * (n + 1) + i
                T += [(q, q + n + 1, q + n + 2), (q, q + n + 2, q + 1)]
        o.malla(np.array(P), np.array(T), IMP, suave=180, uv=np.array(U))
        o.tubo([(0.142 * math.sin(a), 0, 0.142 * math.cos(a)) for a in [PI * i / 10 for i in range(11)]], 0.005, "laton", 5)


@lib_("reloj_arena", "Reloj de arena de latón", "librero y escritorio", 420)
def reloj_arena(o):
    for z in (0, 0.19):
        with o.en(0, 0, z):
            o.cilindro(0.045, 0.01, "laton", 12)
    for i in range(3):
        a = i * 2.094
        with o.en(0.037 * math.cos(a), 0.037 * math.sin(a), 0.01):
            o.cilindro(0.003, 0.18, "laton", 5, tapa=False)
    _cuerpo(o, [(0.028, 0.012), (0.03, 0.05), (0.004, 0.1), (0.03, 0.15), (0.028, 0.188)], "cristal", 10)
    _cuerpo(o, [(0.026, 0.013), (0.026, 0.035), (0, 0.055)], "comida", 10, "#d9b88a"); _cuerpo(o, [(0.003, 0.103), (0.026, 0.145), (0, 0.142)], "comida", 10, "#d9b88a")


@lib_("velero_modelo", "Modelo de velero en su base", "librero y consola", 420)
def velero_modelo(o):
    o.caja(0.2, 0.06, 0.016, "madera_obj", "nogal", r=0.003)
    for x in (-0.05, 0.05):
        with o.en(x, 0, 0.014):
            o.cilindro(0.003, 0.04, "laton", 5)
    with o.en(0, 0, 0, rz=90):
        o.barrido([(-0.16, 0.088, 0.002, 0.004), (-0.1, 0.082, 0.024, 0.034), (0.0, 0.08, 0.034, 0.04), (0.09, 0.082, 0.03, 0.036), (0.15, 0.086, 0.02, 0.024)], "madera_obj", color_="teca", k=3)
    with o.en(0.02, 0, 0.09):
        o.cilindro(0.0035, 0.33, "madera_obj", 5, "nogal")
    for pts in ([(0.012, 0, 0.13), (-0.13, 0, 0.135), (0.012, 0, 0.41)], [(0.03, 0, 0.12), (0.15, 0, 0.1), (0.028, 0, 0.36)]):
        a, b, c = [np.array(p, dtype=float) for p in pts]
        P = [a, b, c, (a + b) / 2 + (0, 0.012, 0), (b + c) / 2 + (0, 0.02, 0), (a + c) / 2 + (0, 0.004, 0)]
        o.malla(np.array(P), np.array([(0, 3, 5), (3, 1, 4), (3, 4, 5), (5, 4, 2)]), "textil", "#f4efe2", suave=180)


@lib_("catalejo", "Catalejo de latón sobre trípode chico", "librero, oficina y balcón", 320)
def catalejo(o):
    for i in range(3):
        o.tubo([(0, 0, 0.16), (0.09 * math.cos(i * 2.09), 0.09 * math.sin(i * 2.09), 0.0)], 0.005, "madera_obj", 5, "nogal")
    with o.en(0, 0, 0.18, rx=-78):
        with o.en(0, 0, -0.15):
            _cuerpo(o, [(0, 0), (0.017, 0), (0.017, 0.09), (0.021, 0.092), (0.021, 0.19), (0.026, 0.192), (0.026, 0.31), (0.03, 0.312), (0.03, 0.33), (0.024, 0.33), (0, 0.326)], "laton", 10, suave=30)
            _cuerpo(o, [(0.0265, 0.2), (0.0265, 0.3)], "cuero", 10, "#5a3820")


@lib_("escalera_librero", "Escalera de nogal para el librero", "recargada en el librero", 260)
def escalera_librero(o):
    for s in (-1, 1):
        o.tubo([(s * 0.21, 0.5, 0.02), (s * 0.18, 0.0, 2.0)], 0.019, "madera_obj", 4, "nogal")
    for i in range(6):
        t = (i + 1) / 7
        with o.en(0, 0.5 * (1 - t), 2.0 * t):
            o.caja(0.4 - 0.05 * t, 0.07, 0.022, "madera_obj", "nogal")


# ── Mesa de juegos ──────────────────────────────────────────────────────────────────────────────────────────
jue = _cosa("juegos")
_PIEZA = {"peon": [(0.011, 0), (0.011, 0.005), (0.005, 0.012), (0.004, 0.024), (0.007, 0.028), (0.007, 0.034), (0, 0.04)],
          "alfil": [(0.013, 0), (0.013, 0.006), (0.006, 0.014), (0.005, 0.034), (0.009, 0.038), (0.008, 0.05), (0, 0.062)],
          "torre": [(0.013, 0), (0.013, 0.006), (0.008, 0.013), (0.0075, 0.034), (0.011, 0.038), (0.011, 0.048), (0, 0.046)],
          "rey": [(0.014, 0), (0.014, 0.007), (0.007, 0.015), (0.006, 0.05), (0.011, 0.056), (0.012, 0.068), (0.003, 0.072), (0, 0.084)],
          "caballo": [(0.013, 0), (0.013, 0.006), (0.008, 0.013), (0.009, 0.03), (0.011, 0.04), (0.006, 0.052), (0, 0.054)]}


@jue("ajedrez", "Ajedrez de olivo y ébano a media partida", "mesa de juegos y librero", 1500, (0.4, 0.4, 0.105))
def ajedrez(o):
    o.caja(0.4, 0.4, 0.02, "madera_obj", "nogal", r=0.003)
    _impresa(o, 0.34, 0.34, "tablero", 0.0206)
    n = 0.0425
    pos = {"e": [("torre", 0, 0), ("caballo", 2, 2), ("alfil", 2, 0), ("rey", 4, 0), ("rey", 3, 0), ("torre", 7, 0)] + [("peon", x, y) for x, y in ((0, 1), (1, 1), (3, 3), (4, 3), (5, 1), (6, 1), (7, 2))],
           "o": [("torre", 0, 7), ("alfil", 5, 7), ("rey", 4, 7), ("rey", 3, 6), ("caballo", 5, 5), ("torre", 7, 7)] + [("peon", x, y) for x, y in ((0, 6), (1, 5), (2, 6), (3, 4), (5, 6), (6, 6))]}
    for lado, ps in pos.items():
        for p, i, j in ps:
            with o.en((i - 3.5) * n, (j - 3.5) * n, 0.0208):
                _cuerpo(o, _PIEZA[p], "madera_obj", 5, "olivo" if lado == "o" else "ebano")


@jue("backgammon_mesa", "Backgammon abierto con fichas y dados", "mesa de juegos", 1060, (0.52, 0.34, 0.05))
def backgammon_mesa(o):
    o.caja(0.52, 0.34, 0.014, "cuero", "#5a3820")
    _impresa(o, 0.49, 0.31, "backgammon", 0.0146)
    for y in (-0.163, 0.163):
        with o.en(0, y, 0.012):
            o.caja(0.52, 0.014, 0.034, "cuero", "#5a3820", r=0.003)
    for x in (-0.253, 0.253, 0):
        with o.en(x, 0, 0.012):
            o.caja(0.014, 0.312, 0.034, "cuero", "#5a3820", r=0.003)
    for k, (col, fila, cuantos) in enumerate(((0, 1, 4), (4, 1, 2), (6, 1, 4), (11, 1, 3), (0, -1, 3), (5, -1, 4), (7, -1, 2), (11, -1, 4))):
        for i in range(cuantos):
            with o.en((col - 5.5 + (0.5 if col > 5 else -0.5)) * 0.49 / 13, fila * (0.138 - i * 0.03), 0.0148):
                o.cilindro(0.0135, 0.007, "satinado", 9, "#f1e6cc" if k % 2 else "#2a1e18")
    for x, y, g in ((0.1, 0.0, 20), (0.135, 0.015, 65)):
        with o.en(x, y, 0.0148, rz=g):
            o.caja(0.012, 0.012, 0.012, "satinado", "#f6f1e4", r=0.0015)


@jue("domino", "Dominó de hueso a media mano", "mesa de juegos y terraza", 1050)
def domino(o):
    def ficha(x, y, rz, pie=False, k=0):
        with o.en(x, y, 0, rz=rz):
            with (o.en(0, 0, 0.0245, rx=90) if pie else o.en()):
                o.caja(0.025, 0.05 if not pie else 0.049, 0.009, "satinado", "#f1e6cc", r=0.0015)
                if not pie:
                    with o.en(0, 0, 0.0092):
                        o.caja(0.02, 0.0012, 0.0002, "satinado", "#2a1e18")
                    for s in (-1, 1):
                        for q in range(1 + (k + s) % 3):
                            with o.en((q - 1) * 0.006, s * 0.0125 + (q - 1) * 0.005, 0.0093):
                                o.lamina(0.004, 0.004, "satinado", "#2a1e18")
    for i, (x, y, rz) in enumerate(((-0.13, 0, 90), (-0.078, 0, 90), (-0.026, 0, 90), (0.026, 0, 90), (0.066, 0.013, 0), (0.066, 0.065, 0), (0.104, 0.078, 90), (-0.17, 0.013, 0), (-0.17, 0.065, 0))):
        ficha(x, y, rz, k=i)
    for i in range(5):
        ficha(-0.06 + i * 0.03, -0.17, 0, True); ficha(-0.06 + i * 0.03, 0.2, 180, True)


@jue("baraja_fichas", "Baraja, manos servidas y fichas de póquer", "mesa de juegos", 620)
def baraja_fichas(o):
    o.caja(0.06, 0.088, 0.018, "papel", "#f6f1e4"); _impresa(o, 0.06, 0.088, "naipe_dorso", 0.0184)
    for i in range(4):
        with o.en(-0.12 + i * 0.022, -0.1, 0.0006 * (i + 1), rz=14 - i * 9):
            _impresa(o, 0.06, 0.088, ("naipe_a", "naipe_k")[i % 2])
    for i, (x, y, c, n) in enumerate(((0.1, 0.02, "#b3402a", 8), (0.145, 0.03, "#24424e", 6), (0.115, 0.064, "#f1e6cc", 5), (0.16, -0.02, "#2f6a4a", 3))):
        with o.en(x, y, 0):
            o.cilindro(0.0195, 0.0035 * n, "satinado", 12, c)
            for k in range(0, n, 2):
                with o.en(0, 0, 0.0035 * k + 0.0008):
                    o.cilindro(0.0199, 0.0018, "satinado", 12, "#f4eedd", tapa=False)


@jue("cubilete", "Cubilete de cuero con cinco dados", "mesa de juegos y barra", 350)
def cubilete(o):
    _cuerpo(o, [(0.034, 0), (0.036, 0.004), (0.042, 0.095), (0.036, 0.095), (0.032, 0.02), (0, 0.02)], "cuero", 12, "#7a4a2a")
    for i in range(5):
        with o.en(0.07 + 0.026 * (i % 3), -0.02 + 0.03 * (i // 3) + 0.006 * i, 0, rz=i * 37):
            o.caja(0.014, 0.014, 0.014, "satinado", "#f6f1e4", r=0.002)
            with o.en(0, 0, 0.0143):
                o.lamina(0.004, 0.004, "satinado", "#b3201a")


@jue("torre_bloques", "Torre de bloques de madera", "mesa de juegos", 620)
def torre_bloques(o):
    for k in range(13):
        with o.en(0, 0, k * 0.0152, rz=90 * (k % 2) + 2 * math.sin(k * 2.2)):
            for i in range(3):
                if (k, i) in ((4, 1), (7, 0), (9, 1), (10, 2)):
                    continue
                with o.en((i - 1) * 0.0253, 0.012 if (k, i) == (6, 2) else 0, 0):
                    o.caja(0.0245, 0.075, 0.0148, "madera_obj", ("olivo", "#d9b88a", "teca")[(i + k) % 3])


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


def _reg_cuadro(celda, id_, nombre, w, h, mat, c, luisa):
    @art(id_, nombre, "muros de la sala, la recámara y la galería", 60, None)
    def _f(o):
        m = 0.03
        with o.en(0, 0, 0):                                                 # de pie, la espalda al muro (y = 0), la base en z = 0
            for x0, z0, dx, dz in ((0, 0, w, m), (0, h - m, w, m)):
                with o.en(x0, 0.0225, z0):
                    o.caja(dx, 0.045, dz, mat, c)
            for s in (-1, 1):
                with o.en(s * (w / 2 - m / 2), 0.0225, m):
                    o.caja(m, 0.045, h - 2 * m, mat, c)
            if luisa:
                with o.en(0, 0.026, h / 2, rx=90, rz=180):
                    o.lamina(w - 2 * m, h - 2 * m, "papel", "#f7f3ea")
            e = m + luisa
            _de_pie(o, w - 2 * e, h - 2 * e, "cuadro_" + celda, 0.029 if luisa else 0.032, e)


for _m in MARCOS:
    _reg_cuadro(*_m)


@art("tapiz_tejido", "Tapiz de lana tejido a mano con flecos", "muro de la recámara y del comedor", 790)
def tapiz_tejido(o):
    with o.en(0, 0.03, 1.22, ry=90):
        with o.en(0, 0, -0.55):
            o.cilindro(0.014, 1.1, "madera_obj", 6, "nogal", fondo=True)
    c = ["#efe6d2", "#d9b88a", "#c4643f", "#efe6d2", "#24424e", "#8aa6a0", "#efe6d2"]

    def f(u, v):
        z = 1.21 - 0.85 * v - (0.16 * (1 - abs(2 * u - 1)) * v)
        return ((u - 0.5) * 0.96, 0.03 + 0.008 * math.sin(u * 40) * (0.4 + v), z)
    o.rejilla(f, 16, 14, "textil", lambda P: np.stack([mezcla(c[min(6, int((1.21 - p[2] + 0.10 * abs(math.sin(p[0] * 9))) / 1.0 * 6.9))], "#efe6d2", 0.05) for p in P]))
    for i in range(24):
        u = (i + 0.5) / 24
        p = f(u, 1.0)
        with o.en(p[0], p[1], p[2] - 0.17):
            o.caja(0.012, 0.006, 0.175, "textil", "#efe6d2")


@art("escultura_bronce", "Escultura de bronce «Viento»", "pedestal de la galería, consola y jardín", 700)
def escultura_bronce(o):
    o.caja(0.16, 0.16, 0.05, "piedra_obj", "#2c2c2e", r=0.004)

    def f(u, v):
        a = 2 * PI * u + v * 2.6
        r = 0.02 + 0.085 * math.sin(PI * min(1, 0.08 + v * 0.95)) ** 1.2
        return (r * math.cos(a) * 1.25 + 0.05 * math.sin(v * 3.6), r * math.sin(a) * 0.38, 0.05 + 0.55 * v)
    o.rejilla(f, 14, 16, "bronce")


@art("escultura_ave", "Ave de madera tallada", "librero y pedestal", 420)
def escultura_ave(o):
    with o.en(0, 0, 0):
        o.cilindro(0.05, 0.02, "piedra_obj", 10, "#d9cfbb")
        for s in (-1, 1):
            o.tubo([(s * 0.012, 0, 0.018), (s * 0.014, 0, 0.17)], 0.0028, "laton", 5)
    with o.en(0, 0, 0.21, rx=-24):
        o.barrido([(-0.15, 0.03, 0.002, 0.003), (-0.09, 0.012, 0.022, 0.02), (0.0, 0.0, 0.046, 0.07), (0.07, 0.006, 0.036, 0.06), (0.105, 0.03, 0.02, 0.036)], "madera_obj", color_="olivo", k=3)
    o.tubo(curva([(0, 0.09, 0.25), (0, 0.115, 0.32), (0, 0.095, 0.39), (0, 0.1, 0.43)], 2), [0.018, 0.015, 0.012, 0.01, 0.01, 0.013, 0.015], "madera_obj", 7, "olivo")
    o.tubo([(0, 0.105, 0.436), (0, 0.18, 0.42)], [0.007, 0.0015], "madera_obj", 5, "ebano")


@art("escultura_piedras", "Equilibrio de piedras de río", "baño, balcón y consola", 520)
def escultura_piedras(o):
    z = 0
    for r, h, c in ((0.075, 0.05, "#6a6864"), (0.06, 0.042, "#8a857a"), (0.045, 0.036, "#55585a"), (0.03, 0.028, "#b8b0a0"), (0.02, 0.02, "#6a6864")):
        with o.en(0.004 * math.sin(z * 90), 0, z):
            o.esfera(r, "piedra_obj", 10, 6, c, sy=0.85, sz=h / (2 * r))
        z += h * 0.96


@art("mascara_madera", "Máscara de madera pintada", "muro de la galería y del bar", 420)
def mascara_madera(o):
    def f(u, v):
        x, y = (2 * u - 1), v
        w = 0.13 * math.sin(PI * min(1, 0.16 + 0.84 * y)) ** 0.55
        nariz = 0.03 * math.exp(-(x * 5) ** 2) * math.exp(-((y - 0.5) * 5) ** 2)
        ojo = 0.018 * sum(math.exp(-(((x - s * 0.42) * 6) ** 2 + ((y - 0.62) * 12) ** 2)) for s in (-1, 1))
        return (x * w, 0.07 * math.cos(x * PI / 2.1) ** 0.8 + nariz - ojo, 0.36 * y)

    def pint(P):
        s = []
        for p in P:
            y = p[2] / 0.36
            c = "#b5502e" if y < 0.78 else "#24424e"
            if abs(y - 0.62) < 0.05 and 0.025 < abs(p[0]) < 0.085: c = "#1a1412"
            if abs(y - 0.24) < 0.03 and abs(p[0]) < 0.04: c = "#3a1c14"
            if abs(p[0]) < 0.012 and 0.35 < y < 0.75: c = "#d9a45e"
            if abs(y - 0.8) < 0.03: c = "#d9a45e"
            s.append(mezcla(c, c, 0))
        return np.stack(s)
    o.rejilla(f, 14, 14, "satinado", pint, voltea=True)


@art("ficha_sala", "Ficha técnica de la obra", "junto a cada cuadro de la galería", 20, (0.12, 0.004, 0.08))
def ficha_sala(o):
    with o.en(0, 0.002, 0):
        o.caja(0.12, 0.004, 0.08, "papel", "#fbfaf6")
    _de_pie(o, 0.116, 0.076, "ficha_arte", 0.0044, 0.002)
