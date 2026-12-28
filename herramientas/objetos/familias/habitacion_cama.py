# RLR · Isla La Encantada — Ricardo López Reyero
# Familia HABITACIÓN, sección cama: ropa de cama king (colchón de 2.00 × 2.00) y lo que el equipo deja sobre ella.
# Los edredones y sábanas tienen el origen al centro de su tapa, con la cabecera en −Y; almohadas y cojines nacen
# parados (ancho en X, alto en Z) para recargarse con `rx`.
import math

import numpy as np

from familias.habitacion import HUESO, cara, frasco
from lib import PI, curva, mezcla, objeto

_RLR = "Ricardo López Reyero"


def _arrugas(k, amp=0.007):
    def f(x, y):
        return amp * (math.sin(x * 5.1 + y * 3.3 + k) * math.sin(y * 4.7 - x * 1.9 + k * 2) + 0.55 * math.sin(x * 11 - y * 7 + k * 3) * math.sin(y * 9 + k)) + amp
    return f


def _edredon(c, relieve, nu=26, nv=20, k=0):
    def f(o):
        o.manto(2.07, 1.40, 0.30, "textil", c, pie=0.26, nu=nu, nv=nv, relieve=relieve, vuelo=0.030, ondas=0.008, semilla=k, r=0.055)
    return f


D_ED = "sobre el colchón"
objeto("edredon_blanco", "Edredón de lino blanco", "cama", donde=D_ED, max_tris=3250)(_edredon("#f7f5ef", _arrugas(1, 0.008)))
objeto("edredon_arena", "Edredón de lino arena", "cama", donde=D_ED, max_tris=3250)(_edredon("#dccfb4", _arrugas(4, 0.009), k=4))
objeto("colcha_acolchada", "Colcha acolchada en rombos", "cama", donde=D_ED, max_tris=6500)(
    _edredon("#f3efe5", lambda x, y: 0.012 * abs(math.sin((x + y) * PI / 0.26)) ** 0.6 * abs(math.sin((x - y) * PI / 0.26)) ** 0.6, nu=56, nv=36, k=2))
objeto("edredon_celeste", "Edredón celeste lavado", "cama", donde=D_ED, max_tris=3250)(_edredon("#c3d6d8", _arrugas(7, 0.009), k=7))


@objeto("sabana_vuelta", "Doblez de sábana con vivo", "cama", donde="en la orilla del edredón, hacia las almohadas", max_tris=2120)
def sabana_vuelta(o):
    o.manto(2.085, 0.34, 0.27, "textil", "#fbfaf6", nu=26, nv=5, relieve=lambda x, y: 0.004 + 0.003 * math.sin(x * 6 + y * 9), vuelo=0.030, ondas=0.006, semilla=3, r=0.055)
    for y in (0.135, 0.150):                                       # vivo bordado
        o.tubo([(x, y, 0.009 + 0.003 * math.sin(x * 6 + y * 9)) for x in np.linspace(-0.97, 0.97, 14)], 0.0022, "textil", 4, "#b8975a")


def relleno(o, w, h, g, c, nu=9, nv=7, mat="textil", lleno=2.6, pico=0.05, k=0):
    """Almohada o cojín PARADO (ancho X, alto Z, frente +Y): dos caras infladas que se juntan en una costura fina, con
    las orillas metidas y las esquinas en punta. `lleno` más alto = más relleno hacia las orillas. `c` puede ser función."""
    us = np.sin(np.linspace(-1, 1, nu + 1) * PI / 2 * 0.86) / math.sin(PI / 2 * 0.86)
    vs = np.sin(np.linspace(-1, 1, nv + 1) * PI / 2 * 0.86) / math.sin(PI / 2 * 0.86)
    for s in (1, -1):
        def f(u, v, s=s):
            a, b = us[int(round(u * nu))], vs[int(round(v * nv))]
            e = ((1 - abs(a) ** lleno) * (1 - abs(b) ** lleno)) ** 0.62
            x = a * w / 2 * (1 - pico * (1 - b * b)); z = h / 2 + b * h / 2 * (1 - pico * 1.3 * (1 - a * a))
            y = s * g / 2 * e * (1 + 0.05 * math.sin(a * 6 + k) * math.sin(b * 5 + k * 2)) - 0.012 * e * b
            return (x, y, z)
        o.rejilla(f, nu, nv, mat, c, voltea=s > 0)
    return [(w / 2 * (1 - pico * (1 - t * t)), t) for t in vs]


def _almohada(w, h, g, c, vivo=None, bordado=False, k=0):
    def f(o):
        relleno(o, w, h, g, c, k=k)
        if vivo:
            q = np.linspace(-1, 1, 8)
            bor = [(a * w / 2, 0, h * 0.065 * (1 - a * a)) for a in q[:-1]] + [(w / 2 * (1 - 0.05 * (1 - b * b)), 0, h / 2 + b * h / 2) for b in q[:-1]]
            bor += [(-a * w / 2, 0, h - h * 0.065 * (1 - a * a)) for a in q[:-1]] + [(-w / 2 * (1 - 0.05 * (1 - b * b)), 0, h / 2 - b * h / 2) for b in q[:-1]]
            o.tubo(bor, 0.0045, "textil", 5, vivo, cerrado=True)
        if bordado:                                                # monograma de la isla
            with o.en(0, g * 0.40, h * 0.24, rx=-78):
                o.revolucion([(0.020, 0), (0.0235, 0.003), (0.020, 0.005), (0.017, 0.003)], "textil", 14, "#b8975a"); o.cilindro(0.007, 0.005, "textil", 8, "#b8975a")
    return f


objeto("almohada_king", "Almohada king de pluma", "cama", donde="contra la cabecera", max_tris=870)(_almohada(0.94, 0.52, 0.22, "#f8f6f1", bordado=True))
objeto("almohada_std", "Almohada de lino lavado", "cama", donde="delante de las king", max_tris=870)(_almohada(0.80, 0.44, 0.21, "#efe8da", vivo="#b8975a"))
objeto("cojin_turquesa", "Cojín turquesa con vivo", "cama", donde="al centro de la cama", max_tris=870)(_almohada(0.50, 0.48, 0.17, "#2f8f94", vivo="#f1ebdc"))
objeto("cojin_coral", "Cojín coral con vivo", "cama", donde="al centro de la cama", max_tris=870)(_almohada(0.50, 0.48, 0.17, "#dd7a5e", vivo="#f1ebdc"))
objeto("cojin_arena", "Cojín arena con vivo", "cama", donde="al centro de la cama", max_tris=870)(_almohada(0.46, 0.44, 0.16, "#cdb68f", vivo="#f7f2e6"))


def _lumbar(c, c2):
    def f(o):
        def franjas(P):
            x = np.abs(P[:, 0])
            m = ((x > 0.175) & (x < 0.20)) | ((x > 0.225) & (x < 0.262))
            return np.where(m[:, None], mezcla(c2, c2, 0)[None], mezcla(c, c, 0)[None])
        relleno(o, 0.66, 0.30, 0.15, franjas, nu=30, nv=6, lleno=3.4, pico=0.03)
        for s in (-1, 1):
            for i in range(7):
                with o.en(s * 0.322, 0, 0.030 + i * 0.040, ry=s * 90):
                    o.cilindro(0.004, 0.032, "textil", 5, c2, r2=0.008)
    return f


objeto("cojin_lumbar_mar", "Cojín lumbar tejido, mar", "cama", donde="al frente de la cama", max_tris=1250)(_lumbar("#f1ebdc", "#1f7f86"))
objeto("cojin_lumbar_barro", "Cojín lumbar tejido, barro", "cama", donde="al frente de la cama", max_tris=1250)(_lumbar("#e9dcc2", "#c4643f"))


@objeto("rulo_lino", "Rulo de lino", "cama", medidas=(0.72, 0.17, 0.17), donde="al frente de la cama o sofá", max_tris=520)
def rulo_lino(o):
    with o.en(-0.36, 0, 0.085, ry=90):
        o.revolucion([(0, 0.004), (0.014, 0.0), (0.05, 0.006), (0.074, 0.012), (0.084, 0.03), (0.085, 0.36), (0.084, 0.69), (0.074, 0.708), (0.05, 0.714), (0.014, 0.72), (0, 0.716)], "textil", 18, "#d8c9a8", suave=70)
        for z in (0.001, 0.713):
            with o.en(0, 0, z):
                o.cilindro(0.012, 0.006, "textil", 10, "#b8975a", fondo=True)


def _manta(c, c2, k):
    """Manta tejida al pie: cruza la cama, cae por los lados y termina en flecos."""
    def f(o):
        def tono(P):
            m = (np.sin(P[:, 1] * 62 + 0.4) > 0.80) | (np.abs(np.abs(P[:, 1]) - 0.19) < 0.022)
            return np.where(m[:, None], mezcla(c2, c2, 0)[None], mezcla(c, c, 0)[None])
        o.manto(2.125, 0.50, 0.24, "textil", tono, nu=24, nv=20, relieve=lambda x, y: 0.014 + 0.005 * math.sin(x * 7 + k) + 0.004 * math.sin(y * 16 + x * 3), vuelo=0.034, ondas=0.010, semilla=k, r=0.06)
        for s in (-1, 1):
            for i in range(17):
                y = -0.24 + i * 0.03
                o.tubo([(s * (1.076 + 0.006 * math.sin(i * 2)), y, -0.225), (s * (1.080 + 0.008 * math.sin(i)), y + 0.004 * math.sin(i * 3), -0.30)], [0.004, 0.0055], "textil", 4, c2, tapas=False)
    return f


objeto("manta_mar", "Manta tejida al pie, mar", "cama", donde="al pie de la cama", max_tris=3000)(_manta("#2f8f94", "#e9e2cf", 1))
objeto("manta_coral", "Manta tejida al pie, coral", "cama", donde="al pie de la cama", max_tris=3000)(_manta("#d9785c", "#f2e6cf", 2))
objeto("manta_arena", "Manta tejida al pie, arena", "cama", donde="al pie de la cama", max_tris=3000)(_manta("#c2a878", "#f2ead8", 3))
objeto("manta_noche", "Manta tejida al pie, azul noche", "cama", donde="al pie de la cama", max_tris=3000)(_manta("#2a4a5a", "#d8c9a6", 5))


# ── Detalles que deja el equipo ─────────────────────────────────────────────────────────────────────────────
@objeto("tarjeta_bienvenida", "Tarjeta de bienvenida escrita a mano", "cama", medidas=(0.125, 0.06, 0.165), donde="sobre la cama o la consola", max_tris=50)
def tarjeta_bienvenida(o):
    cara(o, "bienvenida", 0.125, 0.168, y=0.022, rx=12)
    with o.en(0, -0.022, 0, rz=180):
        with o.en(0, 0, 0.0822, rx=78, rz=180):
            o.lamina(0.125, 0.160, "papel", HUESO, doble=True)


@objeto("chocolates_almohada", "Dos chocolates en su platito", "cama", medidas=(0.12, 0.12, 0.024), donde="sobre la cama, al abrir la noche", max_tris=410)
def chocolates_almohada(o):
    o.revolucion([(0.03, 0), (0.034, 0.003), (0.058, 0.009), (0.060, 0.011), (0.034, 0.006), (0, 0.006)], "porcelana", 18)
    for x, y, a, c in ((-0.017, 0.006, 20, "chocolate"), (0.019, -0.008, -30, "#5a2f1c")):
        with o.en(x, y, 0.006, rz=a):
            o.caja(0.027, 0.027, 0.014, "comida_brillo", c, r=0.004)
            with o.en(0, 0, 0.0142):
                o.caja(0.004, 0.024, 0.0016, "comida_brillo", "#e0b87a")


@objeto("flor_plumeria", "Flor de mayo", "cama", medidas=(0.075, 0.075, 0.012), donde="cama, toallas, lavabo, charolas", max_tris=250)
def flor_plumeria(o):
    for i in range(5):
        def f(u, v):
            w = 0.025 * math.sin(PI * min(1, v * 0.80 + 0.06)) ** 0.7
            return ((u - 0.42) * w, 0.038 * v, 0.006 + 0.016 * v - 0.012 * v ** 3 + 0.006 * (u - 0.3) * v)
        with o.en(rz=i * 72):
            col = lambda P: np.where((np.hypot(P[:, 0], P[:, 1]) < 0.021)[:, None], mezcla("#f3b62a", "#f3b62a", 0)[None], mezcla("#fdf8ec", "#fdf8ec", 0)[None])
            o.rejilla(f, 2, 4, "mate", col); o.rejilla(f, 2, 4, "mate", "#f3dfd0", voltea=True)


@objeto("flor_hibisco", "Hibisco rojo", "cama", medidas=(0.11, 0.11, 0.055), donde="cama, toallas, lavabo", max_tris=370)
def flor_hibisco(o):
    for i in range(5):
        def f(u, v):
            w = 0.062 * math.sin(PI * min(1, v * 0.80 + 0.06)) ** 0.8
            return ((u - 0.5) * w, 0.054 * v, 0.004 + 0.026 * v - 0.020 * v ** 3 + 0.003 * math.sin(u * 9) * v)
        with o.en(rz=i * 72 + 8, z=0.0006 * i):
            col = lambda P: np.where((np.hypot(P[:, 0], P[:, 1]) < 0.014)[:, None], mezcla("#7a1420", "#7a1420", 0)[None], mezcla("#dc4a4c", "#dc4a4c", 0)[None])
            o.rejilla(f, 3, 4, "mate", col); o.rejilla(f, 3, 4, "mate", "#b83a3e", voltea=True)
    o.tubo([(0, 0, 0.004), (0.004, 0.002, 0.030), (0.012, 0.004, 0.052)], 0.0022, "mate", 5, "#f0a0a0")
    with o.en(0.012, 0.004, 0.049):
        o.esfera(0.005, "mate", 6, 4, "#f3c23a")


@objeto("rama_hoja", "Ramita de hoja de palma", "cama", donde="cama, toallas, charolas", max_tris=320)
def rama_hoja(o):
    o.tubo([(0, -0.10, 0.004), (0.004, 0.0, 0.008), (0, 0.09, 0.012)], 0.0018, "mate", 4, "#4a7a3a")
    for i in range(7):
        for s in (-1, 1):
            y = -0.05 + i * 0.022
            L = 0.055 * (1 - abs(i - 2.5) * 0.12)
            P = [(0, y, 0.008), (s * L * 0.5, y + 0.016, 0.013), (s * L, y + 0.034, 0.006), (s * L * 0.45, y + 0.026, 0.010)]
            o.malla(P, [(0, 1, 2), (0, 2, 3)] if s > 0 else [(0, 2, 1), (0, 3, 2)], "mate", "#3f7a3c", 180); o.malla(P, [(0, 2, 1), (0, 3, 2)] if s > 0 else [(0, 1, 2), (0, 2, 3)], "mate", "#2f5f30", 180)


@objeto("charola_cama", "Charola de cama con patas", "cama", medidas=(0.62, 0.38, 0.265), donde="sobre la cama, con el desayuno", max_tris=550)
def charola_cama(o):
    with o.en(0, 0, 0.20):
        o.caja(0.60, 0.36, 0.014, "madera_obj", "teca", r=0.003)
        for s in (-1, 1):
            with o.en(0, s * 0.182, 0):
                o.caja(0.60, 0.014, 0.036, "madera_obj", "teca", r=0.003)
            with o.en(s * 0.302, 0, 0):
                o.caja(0.014, 0.378, 0.044, "madera_obj", "teca", r=0.003)
            o.tubo(curva([(s * 0.303, -0.07, 0.036), (s * 0.303, -0.06, 0.058), (s * 0.303, 0.06, 0.058), (s * 0.303, 0.07, 0.036)], 2), 0.006, "laton", 5)
    for s in (-1, 1):
        for y in (-0.15, 0.15):
            o.tubo([(s * 0.275, y, 0.0), (s * 0.285, y, 0.20)], 0.010, "madera_obj", 6, "teca")
        o.tubo([(s * 0.277, -0.15, 0.04), (s * 0.277, 0.15, 0.04)], 0.008, "madera_obj", 5, "teca")


@objeto("menu_almohadas", "Menú de almohadas", "cama", medidas=(0.11, 0.041, 0.152), donde="buró", max_tris=60)
def menu_almohadas(o):
    with o.en(0, 0, 0):
        o.caja(0.10, 0.035, 0.010, "madera_obj", "nogal", r=0.002)
    cara(o, "menu_almohadas", 0.11, 0.150, y=0.006, z=0.004, rx=8)
    with o.en(0, -0.001, 0.0):
        with o.en(0, -0.012, 0.0735, rx=98):
            o.lamina(0.11, 0.142, "papel", "#efe6d2", doble=True)


@objeto("antifaz", "Antifaz de seda", "cama", medidas=(0.21, 0.105, 0.02), donde="buró o almohada", max_tris=650)
def antifaz(o):
    def f(P):
        u = P[:, 0] / 0.105
        P[:, 1] = P[:, 1] * (1 - 0.16 * u ** 4) + 0.018 * np.exp(-(u / 0.16) ** 2) * (P[:, 1] < 0); P[:, 2] += 0.006 * (1 - u * u)
        return P
    o.mullido(0.21, 0.088, 0.012, "textil", "#24424e", r=0.0055, n=(6, 3, 1), forma=f)
    o.tubo(curva([(-0.10, 0.0, 0.006), (-0.09, 0.05, 0.004), (0.0, 0.062, 0.003), (0.08, 0.052, 0.004), (0.10, 0.0, 0.006)], 3), 0.0035, "textil", 4, "#16262e", aplasta=0.5)


@objeto("bruma_almohada", "Bruma para almohada", "cama", donde="buró", max_tris=370)
def bruma_almohada(o):
    frasco(o, 0.019, 0.095, "et_bruma", "#9fb4c8", mat="satinado", tapa="rosca")
