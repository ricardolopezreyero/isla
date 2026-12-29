# RLR · Isla La Encantada — Ricardo López Reyero
# Familia SERVICIO, segunda parte: lo que un maître tiene a la mano. Recepción y guardarropa, abrigo para la brisa, lectura de la carta,
# atención en la mesa, niños, té, cubiertos especiales. Los carros (vinos, quesos, postres, panes, café) están en servicio_carros.py.
import math

import numpy as np

from lib import PI, circulo, curva, objeto, rect_redondo
from familias.servicio import ARENA, ATLAS, BLANCO, CORAL, CUERO, HUESO, IMP, LINO, MAR, NOCHE, OLIVO, ORO, _al_frente, cosa  # noqa: F401

_RLR = "Ricardo López Reyero"
TECA, NOGAL = "#a97645", "nogal"


# ── Recepción y guardarropa ───────────────────────────────────────────────────
rec = cosa("recepción del restaurante")


@rec("atril", "Atril de recepción en nogal y latón", "entrada de los restaurantes; el huésped en +Y", 1000, (0.62, 0.48, 1.12))
def atril(o):
    o.extrusion(rect_redondo(0.46, 0.36, 0.02), 0.035, "madera_obj", NOGAL, bisel=0.006)
    with o.en(0, 0, 0.035):
        o.extrusion(rect_redondo(0.41, 0.31, 0.015), 0.02, "laton", bisel=0.002)
    for i in range(9):                                              # cuerpo de duelas verticales
        with o.en(-0.16 + i * 0.04, 0.12, 0.055):
            o.caja(0.030, 0.018, 0.93, "madera_obj", NOGAL, r=0.004)
    with o.en(0, -0.02, 0.055):
        o.caja(0.35, 0.26, 0.93, "madera_obj", "#4a3020")
    with o.en(0, 0.0, 0.985, rx=9):
        with o.en(0, 0, 0.0):
            o.extrusion(rect_redondo(0.62, 0.46, 0.02), 0.028, "madera_obj", NOGAL, bisel=0.005)
        with o.en(0, 0, 0.028):
            o.extrusion(rect_redondo(0.55, 0.39, 0.012), 0.002, "cuero", "#33443c")
        with o.en(0, -0.215, 0.028):
            o.caja(0.50, 0.010, 0.014, "laton", r=0.002)
    with o.en(0, 0.1315, 0.62):
        with o.en(0, 0, 0, rx=-90):
            o.revolucion([(0.055, 0.0), (0.055, 0.003), (0.050, 0.005), (0, 0.005)], "laton", 24)
            for k in range(8):
                with o.en(0, 0, 0.005, rz=45 * k):
                    with o.en(0, 0.031, 0):
                        o.caja(0.0028, 0.018, 0.0006, "negro")


@rec("libro_reservas", "Libro de reservas abierto, con listón", "atril de recepción", 420)
def libro_reservas(o):
    o.caja(0.42, 0.29, 0.006, "cuero", "#4a1c22", r=0.002)
    u = ATLAS.uv("reservas")
    for s in (-1, 1):                                               # las hojas se arquean hacia el lomo
        o.rejilla(lambda a, b, s=s: (s * 0.2 * a, (b - 0.5) * 0.272, 0.006 + 0.020 * math.sin(PI * min(1.0, a * 0.86 + 0.14)) ** 0.7), 7, 1, IMP, voltea=s < 0,
                  uv=(0.5 * (u[0] + u[2]), u[1], u[2] if s > 0 else u[0], u[3]))
        o.rejilla(lambda a, b, s=s: (s * 0.2 * a, 0.136, 0.006 + 0.020 * b * math.sin(PI * min(1.0, a * 0.86 + 0.14)) ** 0.7), 7, 1, "papel", "#efe6d0", voltea=s > 0)
        o.rejilla(lambda a, b, s=s: (s * 0.2 * a, -0.136, 0.006 + 0.020 * b * math.sin(PI * min(1.0, a * 0.86 + 0.14)) ** 0.7), 7, 1, "papel", "#efe6d0", voltea=s < 0)
    o.cinta([(0.137, 0.022), (0.02, 0.0125), (-0.10, 0.0125), (-0.142, 0.020), (-0.175, 0.003)], 0.009, 0.0008, "textil", CORAL)


@rec("pluma_fuente", "Pluma fuente en su base de mármol", "atril de recepción", 300)
def pluma_fuente(o):
    o.extrusion(rect_redondo(0.10, 0.06, 0.008), 0.014, "satinado", "#e9e4da", bisel=0.002)
    with o.en(0.015, 0, 0.012, rx=-28, rz=-60):
        o.revolucion([(0.0075, 0.0), (0.0095, 0.03), (0.0085, 0.032), (0.0062, 0.030)], "laton", 10)
        with o.en(0, 0, 0.018):
            o.revolucion([(0, 0.0), (0.0042, 0.012), (0.0058, 0.045), (0.0060, 0.10), (0.0040, 0.135), (0, 0.137)], "brillo", 10, NOCHE)
            o.revolucion([(0.0060, 0.050), (0.0064, 0.052), (0.0064, 0.056), (0.0060, 0.058)], "laton", 10)


@rec("lampara_atril", "Lamparita de latón para el atril", "atril de recepción y mesas de lectura", 480)
def lampara_atril(o):
    o.revolucion([(0.045, 0.0), (0.045, 0.006), (0.038, 0.012), (0.008, 0.016), (0.0, 0.016)], "laton", 20)
    o.tubo(curva([(0, 0, 0.012), (0, -0.012, 0.13), (0, -0.004, 0.24), (0, 0.06, 0.29), (0, 0.105, 0.272)], 4), 0.0045, "laton", 7)
    with o.en(0, 0.115, 0.262, ry=0):
        with o.en(-0.085, 0, 0, ry=90):
            o.revolucion([(0.026, 0.0), (0.026, 0.17)], "laton", 12, arco_=(95, 265)); o.revolucion([(0.0245, 0.17), (0.0245, 0.0)], "luz_pantalla", 12, "#ffe2b0", arco_=(95, 265))
            for z in (0.0, 0.17):
                o.revolucion([(0.0, z), (0.026, z)][:: 1 if z == 0 else -1], "laton", 12, arco_=(95, 265))


@rec("fichas_guardarropa", "Fichas de latón del guardarropa en charola de piel", "atril de recepción", 520)
def fichas_guardarropa(o):
    o.extrusion(rect_redondo(0.19, 0.11, 0.012), 0.009, "cuero", CUERO, bisel=0.003)
    u = ATLAS.uv("fichas")
    for i in range(4):
        with o.en(-0.063 + i * 0.042, 0.006 * (i % 2), 0.009, rz=(i * 23) % 14 - 7):
            o.revolucion([(0.0165, 0.0), (0.0165, 0.002), (0.0155, 0.003), (0, 0.003)], "laton", 16)
            with o.en(0, 0, 0.0032):
                o.lamina(0.020, 0.0125, IMP, uv=(u[0] + (u[2] - u[0]) * (0.055 + i * 0.235), u[1], u[0] + (u[2] - u[0]) * (0.055 + i * 0.235 + 0.19), u[3]))
            o.tubo([(0, 0.0165, 0.002), (0.002, 0.030, 0.003), (-0.002, 0.030, 0.003)], 0.0012, "textil", 4, NOCHE)


@rec("burro_laton", "Burro de guardarropa de latón con entrepaño de nogal", "guardarropa del restaurante", 1160, (1.30, 0.46, 1.62))
def burro_laton(o):
    for s in (-1, 1):
        o.tubo(curva([(s * 0.61, 0, 0.10), (s * 0.61, 0, 1.45), (s * 0.57, 0, 1.585), (s * 0.45, 0, 1.605)], 4), 0.0125, "laton", 9)
        o.tubo([(s * 0.61, -0.20, 0.035), (s * 0.61, -0.18, 0.10), (s * 0.61, 0.18, 0.10), (s * 0.61, 0.20, 0.035)], 0.011, "laton", 8)
        for y in (-0.205, 0.205):
            with o.en(s * 0.61, y, 0.0):
                o.esfera(0.021, "laton", 10, 6)
    o.tubo([(-0.46, 0, 1.605), (0.46, 0, 1.605)], 0.0125, "laton", 9)
    with o.en(0, 0, 0.105):
        o.extrusion(rect_redondo(1.20, 0.36, 0.01), 0.022, "madera_obj", NOGAL, bisel=0.004)


@rec("abrigo_lino", "Saco de lino en gancho de nogal", "guardarropa (cuelga de su origen; mira a +Y)", 900)
def abrigo_lino(o):
    o.tubo([(0, 0.012, 0.0), (0, -0.012, -0.004), (0, -0.017, -0.02), (0, 0, -0.045), (0, 0, -0.06)], 0.0022, "laton", 5)
    o.tubo(curva([(-0.21, 0, -0.115), (-0.10, 0, -0.08), (0, 0, -0.06), (0.10, 0, -0.08), (0.21, 0, -0.115)], 3), 0.011, "madera_obj", 6, NOGAL)

    def cuerpo(lado):
        def f(u, v):
            x = 2 * u - 1
            return (x * (0.215 + 0.012 * v - 0.018 * math.sin(PI * v)), lado * (0.040 + 0.014 * math.sin(PI * v) + 0.012 * v) * (1 - abs(x) ** 4), (-0.062 - 0.055 * abs(x) ** 1.4) * (1 - v) - 0.76 * v)
        return f
    o.rejilla(cuerpo(1), 12, 6, "textil", "#c9bb9d", voltea=True); o.rejilla(cuerpo(-1), 12, 6, "textil", "#bfb08f")
    for s in (-1, 1):
        o.rejilla(lambda u, v, s=s: (s * (0.215 + 0.028 * math.sin(PI * v * 0.7)) + 0.050 * math.cos(2 * PI * u) * (1 - 0.22 * v), 0.046 * math.sin(2 * PI * u) * (1 - 0.2 * v) + 0.012 * v, -0.115 - 0.60 * v + 0.026 * math.cos(2 * PI * u) * -s * (1 - v)), 10, 5, "textil", "#c4b596", cierra_u=True, voltea=True)
        o.malla([(s * 0.012, 0.050, -0.066), (s * 0.072, 0.049, -0.088), (s * 0.088, 0.060, -0.20), (s * 0.070, 0.060, -0.225), (s * 0.006, 0.066, -0.40)], ([(0, 1, 2), (0, 2, 3), (0, 3, 4)] if s < 0 else [(0, 2, 1), (0, 3, 2), (0, 4, 3)]), "textil", "#b6a682", 180)
        with o.en(s * 0.125, 0.060, -0.56, rx=90, rz=180):
            o.extrusion(rect_redondo(0.12, 0.035, 0.004), 0.003, "textil", "#b6a682")
    for z in (-0.42, -0.52):
        with o.en(0.014, 0.0655, z, rx=-90):
            o.cilindro(0.0075, 0.003, "madera_obj", 9, "#4a3020")


@rec("mascada_colgada", "Mascada de seda en gancho", "guardarropa (cuelga de su origen; mira a +Y)", 660)
def mascada_colgada(o):
    o.tubo([(0, 0.012, 0.0), (0, -0.012, -0.004), (0, -0.017, -0.02), (0, 0, -0.045), (0, 0, -0.07)], 0.0022, "laton", 5)
    o.tubo([(0.05 * math.cos(a), 0, -0.115 + 0.045 * math.sin(a)) for a in np.linspace(0, 2 * PI, 14, endpoint=False)], 0.005, "madera_obj", 5, NOGAL, cerrado=True)
    with o.en(0, 0, -0.157):
        o.colgada(0.085, 0.62, "textil", lambda P: np.where((np.sin(P[:, 2] * 46) > 0.55)[:, None], np.array([[0.85, 0.72, 0.48]]), np.array([[0.72, 0.42, 0.34]])), pliegues=2, fondo=0.018, sep=0.02, atras=0.50, nv=12)


@rec("panama_guardado", "Sombrero guardado en la repisa del guardarropa", "guardarropa", 800)
def panama_guardado(o):
    from familias.servicio import _sombrero
    _sombrero(o, 0.145, 0.083, 0.112, "#f0e8d2", "#2a2a2c", caida=0.008, ancho_banda=0.032)


# ── Junto a la silla ──────────────────────────────────────────────────────────
sil = cosa("comodidad en la mesa")


@sil("banquito_bolsa", "Banquito de piel para la bolsa", "al lado de la silla, sin tapar el paso", 560, (0.36, 0.28, 0.30))
def banquito_bolsa(o):
    for s in (-1, 1):                                               # patas en X con travesaño
        for t in (-1, 1):
            o.tubo([(s * 0.16, t * 0.118, 0.0), (s * 0.16, -t * 0.118, 0.268)], 0.0095, "madera_obj", 7, NOGAL)
        with o.en(s * 0.16, 0, 0.134, ry=90):
            o.cilindro(0.012, 0.010, "laton", 10, fondo=True)
    for y in (-0.118, 0.118):
        o.tubo([(-0.165, y, 0.270), (0.165, y, 0.270)], 0.0095, "madera_obj", 7, NOGAL)
    o.rejilla(lambda u, v: ((u - 0.5) * 0.31, (v - 0.5) * 0.262, 0.282 - 0.022 * math.sin(PI * v) ** 1.2), 2, 8, "cuero", "#a5714a"); o.rejilla(lambda u, v: ((u - 0.5) * 0.31, (v - 0.5) * 0.262, 0.277 - 0.022 * math.sin(PI * v) ** 1.2), 2, 8, "cuero", "#a5714a", voltea=True)
    for s in (-1, 1):
        o.tubo([(s * 0.147, -0.12 + 0.03 * k, 0.2835 - 0.022 * math.sin(PI * (k * 0.03 + 0.011) / 0.262) ** 1.2) for k in range(9)], 0.0012, "textil", 3, HUESO)


@sil("bolsa_noche", "Bolsa de mano tejida con broche de latón", "sobre el banquito", 600, (0.24, 0.09, 0.20))
def bolsa_noche(o):
    o.mullido(0.24, 0.085, 0.135, "mimbre", "#b98d58", r=0.018, n=(3, 1, 2), infla=0.006)
    with o.en(0, 0.001, 0.055):
        o.mullido(0.244, 0.092, 0.083, "cuero", "#6f4128", r=0.014, n=(3, 1, 1), infla=0.004)
    with o.en(0, 0.0475, 0.072, rx=-90):
        o.revolucion([(0.014, 0), (0.014, 0.003), (0.010, 0.005), (0, 0.005)], "laton", 14)
    o.tubo(curva([(-0.075, 0, 0.13), (-0.07, 0, 0.175), (0, 0, 0.198), (0.07, 0, 0.175), (0.075, 0, 0.13)], 3), 0.0055, "cuero", 6, "#6f4128")


@sil("pashminas", "Pashminas dobladas por color", "repisa de abrigo y canasta de terraza", 720)
def pashminas(o):
    for i, c in enumerate(("#8a9a90", "#d8ccb6", "#c08468", "#31444c")):
        with o.en(0.003 * (i % 2), 0, i * 0.0235, rz=(1, -1.5, 0.5, -1)[i]):
            o.doblada(0.30, 0.20, 3, 0.0070, "textil", c, holgura=0.0007, lomo=3)
            for k in range(12):                                     # flecos en una orilla
                with o.en(-0.14 + k * 0.0255, -0.099, 0.010):
                    o.barrido([(0, 0, 0.0035, 0.001), (-0.030, -0.006, 0.0045, 0.001)], "textil", k=1, color_=c)


@sil("cobija_brisa", "Cobija tejida para la brisa, doblada", "respaldo de sillas de terraza y canastas", 520, (0.42, 0.30, 0.09))
def cobija_brisa(o):
    o.doblada(0.42, 0.30, 3, 0.028, "textil", "#e6dcc6", holgura=0.002, lomo=5)
    for y in (-0.09, -0.06):
        with o.en(0, y, 0.0885):
            o.caja(0.421, 0.010, 0.0014, "satinado", "#a9896a")


@sil("cobija_silla", "Cobija al respaldo de la silla", "respaldo de sillas de terraza (cuelga de su origen)", 460)
def cobija_silla(o):
    A, B = np.array([0.90, 0.86, 0.77]), np.array([0.62, 0.50, 0.38])
    o.colgada(0.34, 0.46, "rizo", lambda P: np.where(((np.abs(P[:, 2] + 0.36) < 0.022) | (np.abs(P[:, 2] + 0.29) < 0.010))[:, None], B, A), pliegues=2, fondo=0.012, sep=0.045, atras=0.38, nv=12)


@sil("canasta_cobijas", "Canasta de cobijas y pashminas", "terrazas, junto a la estación de meseros", 1500)
def canasta_cobijas(o):
    o.revolucion([(0, 0.004), (0.20, 0.0), (0.225, 0.03), (0.245, 0.30), (0.25, 0.315), (0.24, 0.318), (0.22, 0.04), (0, 0.03)], "mimbre", 28, "#b98d58", sy=0.80, suave=55)
    for i, (x, c, g) in enumerate(((-0.125, "#e6dcc6", 3), (-0.045, "#8a9a90", -4), (0.04, "#c08468", 2), (0.125, "#d8ccb6", -2))):
        with o.en(x, 0, 0.13, ry=g):
            o.mullido(0.072, 0.27, 0.235, "rizo" if i % 2 == 0 else "textil", c, r=0.034, n=(1, 2, 2), infla=0.004, arruga=0.002, semilla=i)
    for s in (-1, 1):
        o.tubo(curva([(s * 0.243, -0.05, 0.29), (s * 0.275, -0.04, 0.33), (s * 0.275, 0.04, 0.33), (s * 0.243, 0.05, 0.29)], 3), 0.007, "cuero", 6, CUERO)


@sil("abanico_sandalo", "Abanico de sándalo abierto", "mesas de terraza", 520)
def abanico_sandalo(o):
    n = 15
    for k in range(n):
        a = -66 + 132 * k / (n - 1)
        with o.en(0, -0.02, 0.0015 + 0.0004 * k, rz=a):
            o.barrido([(-0.012, 0, 0.005, 0.001), (0.05, 0, 0.006, 0.001), (0.115, 0, 0.0085, 0.001)], "madera_obj", k=1, color_=("#d3a873", "#c4945c")[k % 2], suave=180)
    o.rejilla(lambda u, v: ((0.105 + 0.095 * v) * math.sin(math.radians(-68 + 136 * u)), -0.02 + (0.105 + 0.095 * v) * math.cos(math.radians(-68 + 136 * u)), 0.008 + 0.0035 * (int(round(u * 28)) % 2)), 28, 1, "textil", "#ead9bd", suave=20)
    with o.en(0, -0.02, 0.0):
        o.cilindro(0.0055, 0.012, "laton", 10, bisel=0.001, fondo=True)


@sil("abanicos_caja", "Caja de abanicos plegados", "atril de recepción y estación de terraza", 780)
def abanicos_caja(o):
    for x, y, a, b in ((0, -0.066, 0.26, 0.008), (0, 0.066, 0.26, 0.008), (-0.126, 0, 0.008, 0.14), (0.126, 0, 0.008, 0.14)):
        with o.en(x, y, 0):
            o.caja(a, b, 0.05, "madera_obj", NOGAL, r=0.0015)
    o.caja(0.25, 0.13, 0.005, "textil", "#33443c")
    for i, c in enumerate(("#ead9bd", "#c08468", "#8a9a90", "#ead9bd", "#31444c")):
        with o.en(0, -0.046 + i * 0.023, 0.006):
            o.caja(0.225, 0.017, 0.026, "madera_obj", "#d3a873", r=0.003)
            with o.en(0.028, 0, 0.001):
                o.caja(0.15, 0.0185, 0.0265, "textil", c, r=0.003)
            with o.en(-0.102, 0, 0.024):
                o.cilindro(0.004, 0.004, "laton", 8)


@sil("lentes_estuche", "Lentes de lectura en estuche, cinco graduaciones", "estación de meseros y atril", 1900)
def lentes_estuche(o):
    o.caja(0.40, 0.17, 0.030, "cuero", "#33443c", r=0.006)
    with o.en(0, 0, 0.0302):
        o.lamina(0.385, 0.155, "textil", "#d8ccb6")
    with o.en(0, -0.084, 0.030, rx=-18):
        o.caja(0.40, 0.012, 0.165, "cuero", "#33443c", r=0.004)
        with o.en(0, 0.0062, 0.008):
            o.caja(0.38, 0.001, 0.145, "textil", "#d8ccb6")
        _al_frente(o, 0.30, 0.026, "graduacion", 0, 0.0076, 0.065)
    for i, c in enumerate(("#7a4a26", NOCHE, "#b9863f", "#5a3820", "#8a9a90")):
        with o.en(-0.152 + i * 0.076, 0.0, 0.0305, rz=90):
            for s in (-1, 1):
                p = [(s * 0.030 + 0.021 * math.cos(a), 0.0165 * math.sin(a) + 0.018, 0.004) for a in np.linspace(0, 2 * PI, 12, endpoint=False)]
                o.tubo(p, 0.0016, "brillo", 4, c, cerrado=True)
                with o.en(s * 0.030, 0.018, 0.0036):
                    o.extrusion(circulo(0.0205, 12, 0.79), 0.0008, "cristal")
                o.tubo([(s * 0.051, 0.018, 0.004), (s * 0.052, 0.006, 0.004), (-s * 0.046, 0.004 - s * 0.004, 0.0045)], 0.0014, "brillo", 4, c)
            o.tubo([(-0.009, 0.020, 0.004), (0, 0.023, 0.004), (0.009, 0.020, 0.004)], 0.0014, "laton", 4)


@sil("lupa_carta", "Lupa de latón con mango de nogal", "junto a la carta", 420)
def lupa_carta(o):
    o.tubo([(0.036 * math.cos(a), 0.05 + 0.036 * math.sin(a), 0.006) for a in np.linspace(0, 2 * PI, 22, endpoint=False)], 0.004, "laton", 6, cerrado=True)
    with o.en(0, 0.05, 0.0045):
        o.extrusion(circulo(0.034, 20), 0.003, "cristal")
    o.tubo([(0, 0.012, 0.006), (0, 0.0, 0.006)], 0.003, "laton", 6); o.tubo([(0, 0.002, 0.006), (0, -0.03, 0.007), (0, -0.075, 0.006)], [0.005, 0.0075, 0.0055], "madera_obj", 8, NOGAL)


@sil("lampara_lectura", "Lamparita recargable para leer la carta", "mesas de terraza, de noche", 420)
def lampara_lectura(o):
    o.revolucion([(0.034, 0.0), (0.036, 0.004), (0.033, 0.010), (0.006, 0.013), (0.0045, 0.018), (0.0045, 0.175)], "laton", 20, suave=55)
    o.revolucion([(0.050, 0.150), (0.030, 0.205), (0.006, 0.212), (0, 0.212)], "laton", 22)
    o.revolucion([(0.028, 0.203), (0.0485, 0.151)], "luz_pantalla", 22, "#ffdca4"); o.revolucion([(0, 0.176), (0.012, 0.176), (0.014, 0.186), (0, 0.190)], "luz_vela", 10)


@sil("lampara_mesa_sin_cable", "Lámpara de mesa con pantalla de lino plisado", "mesas del salón", 860)
def lampara_mesa_sin_cable(o):
    o.revolucion([(0.048, 0.0), (0.050, 0.004), (0.046, 0.012), (0.018, 0.020), (0.009, 0.034), (0.008, 0.10), (0.013, 0.112), (0.008, 0.124), (0.006, 0.19)], "laton", 20, suave=55)
    n = 22
    for r0, r1, m, c, v in ((0.074, 0.048, "textil", "#f1e6cf", False), (0.071, 0.045, "luz_pantalla", "#ffdfae", True)):
        o.rejilla(lambda u, w: ((lambda r, a: (r * math.cos(a), r * math.sin(a), 0.165 + 0.105 * w))((r0 + (r1 - r0) * w) * (1 + 0.022 * (int(round(u * n * 2)) % 2)), 2 * PI * u)), n * 2, 1, m, c, suave=25, cierra_u=True, voltea=v)
    for r, z in ((0.0755, 0.165), (0.049, 0.270)):
        o.tubo([(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, 2 * PI, 20, endpoint=False)], 0.0016, "laton", 4, cerrado=True)


@sil("menus_piel", "Cartas de piel apiladas", "atril de recepción y estación de meseros", 420)
def menus_piel(o):
    for i in range(4):
        with o.en(0.002 * (i % 2), 0.002 * (i % 3), i * 0.0125, rz=(2, -1, 1.5, -0.5)[i]):
            o.caja(0.23, 0.325, 0.0045, "cuero", "#33443c", r=0.0015)
            with o.en(0.004, 0, 0.0045):
                o.caja(0.218, 0.315, 0.0035, "papel", "#efe6d0")
            with o.en(0, 0, 0.008):
                o.caja(0.23, 0.325, 0.0045, "cuero", "#33443c", r=0.0015)
    with o.en(0.002, 0, 0.0503, rz=-0.5):
        o.lamina(0.226, 0.320, IMP, uv=ATLAS.uv("carta_menu"))


@sil("carta_vinos", "Carta de vinos en piel granate con lomo de latón", "atril, cava y estación de meseros", 160)
def carta_vinos(o):
    o.caja(0.25, 0.345, 0.006, "cuero", "#4a1c22", r=0.002)
    with o.en(0.004, 0, 0.006):
        o.caja(0.236, 0.332, 0.020, "papel", "#efe6d0")
    with o.en(0, 0, 0.026):
        o.caja(0.25, 0.345, 0.006, "cuero", "#4a1c22", r=0.002)
        with o.en(0, 0, 0.0062):
            o.lamina(0.236, 0.332, IMP, uv=ATLAS.uv("carta_vinos"))
    with o.en(-0.1255, 0, 0.0):
        o.caja(0.005, 0.345, 0.032, "laton", r=0.001)


@sil("porta_menu", "Atrilito de latón con la carta", "mesa del chef y bares", 260)
def porta_menu(o):
    o.extrusion(rect_redondo(0.17, 0.10, 0.012), 0.010, "madera_obj", NOGAL, bisel=0.002)
    with o.en(0, 0.015, 0.012, rx=14):
        o.caja(0.15, 0.004, 0.215, "cuero", "#33443c", r=0.001)
        _al_frente(o, 0.146, 0.207, "carta_menu", 0, 0.0024, 0.004)
        with o.en(0, 0.004, -0.004):
            o.caja(0.155, 0.014, 0.010, "laton", r=0.002)


@sil("cobertor_mesa", "Pinza de latón que sujeta el mantel", "manteles de terraza, cuando sopla", 120)
def cobertor_mesa(o):
    o.cinta([(0.020, -0.004), (0.018, 0.003), (-0.004, 0.004), (-0.006, -0.020), (0.004, -0.032)], 0.022, 0.0014, "laton")
    with o.en(0, 0.012, 0.0035):
        o.revolucion([(0.008, 0), (0.006, 0.002), (0, 0.003)], "laton", 10)


# ── Atención en la mesa ───────────────────────────────────────────────────────
mes = cosa("servicio en la mesa")


@mes("campana_grande", "Campana de plata con perilla de hoja", "sobre el platón, hasta que se levanta", 1100, (0.28, 0.28, 0.185))
def campana_grande(o):
    o.revolucion([(0.135, 0.0), (0.140, 0.002), (0.139, 0.008), (0.133, 0.013), (0.131, 0.05), (0.112, 0.098), (0.074, 0.132), (0.026, 0.147), (0.012, 0.150), (0.009, 0.158), (0.014, 0.166), (0.014, 0.176), (0.006, 0.184), (0, 0.185)], "plata", 32, suave=62)
    for z, r in ((0.030, 0.1335), (0.036, 0.1332)):
        o.revolucion([(r, z), (r + 0.0014, z + 0.0015), (r, z + 0.003)], "plata", 32)


@mes("campana_ovalada", "Campana ovalada de plata para pescado entero", "carros y mesa del chef", 720, (0.46, 0.27, 0.18))
def campana_ovalada(o):
    o.revolucion([(0.224, 0.0), (0.230, 0.002), (0.228, 0.008), (0.218, 0.014), (0.213, 0.055), (0.180, 0.105), (0.115, 0.135), (0.03, 0.146), (0, 0.147)], "plata", 34, sy=0.587, suave=62)
    o.tubo(curva([(-0.045, 0, 0.140), (-0.04, 0, 0.170), (0, 0, 0.178), (0.04, 0, 0.170), (0.045, 0, 0.140)], 3), 0.0058, "plata", 7)


@mes("toallitas_calientes", "Toallitas calientes en vaporera de bambú", "antes de la carta y después de los mariscos", 1200)
def toallitas_calientes(o):
    o.revolucion([(0, 0.004), (0.095, 0.004), (0.100, 0.0), (0.104, 0.002), (0.104, 0.052), (0.098, 0.054), (0.096, 0.012), (0, 0.012)], "madera_obj", 24, "#d3a873")
    for z in (0.010, 0.042):
        o.revolucion([(0.1045, z), (0.1058, z + 0.003), (0.1045, z + 0.006)], "madera_obj", 24, "#a97645")
    for i in range(7):
        with o.en(-0.054 + (i % 4) * 0.036 + (0.018 if i > 3 else 0), 0, 0.012 + (i // 4) * 0.029, rz=90):
            o.rollo(0.0165, 0.13 - 0.02 * (abs((i % 4) - 1.5 + (0.5 if i > 3 else 0)) > 1.2), "rizo", BLANCO, vueltas=1.6, seg=7)
    with o.en(0.0, 0.0, 0.0765, rz=30):
        o.barrido([(0, 0, 0.003, 0.001), (0.02, 0.003, 0.010, 0.001), (0.045, 0, 0.001, 0.001)], "mate", color_="#4f7a45")


@mes("humidificador", "Caja de roble y latón que guarda servilletas tibias", "estación de meseros", 1260, (0.36, 0.26, 0.24))
def humidificador(o):
    o.caja(0.36, 0.25, 0.018, "madera_obj", "#6f4a2c", r=0.003)
    for x in (-0.171, 0.171):
        with o.en(x, 0, 0.018):
            o.caja(0.018, 0.25, 0.17, "madera_obj", "#c49a63", r=0.002)
    with o.en(0, -0.116, 0.018):
        o.caja(0.326, 0.018, 0.17, "madera_obj", "#c49a63")
    with o.en(0, 0, 0.188):
        o.caja(0.36, 0.25, 0.016, "madera_obj", "#c49a63", r=0.003)
    with o.en(0, 0.117, 0.018):
        o.caja(0.324, 0.005, 0.168, "cristal")
    for z in (0.026, 0.178):
        with o.en(0, 0.123, z):
            o.caja(0.33, 0.006, 0.007, "laton", r=0.001)
    for i in range(8):
        with o.en(-0.114 + (i % 4) * 0.076, 0.0, 0.022 + (i // 4) * 0.066, rz=90):
            o.rollo(0.031, 0.20, "textil", BLANCO, vueltas=1.8, seg=7)
    o.tubo([(-0.05, 0, 0.202), (-0.045, 0, 0.228), (0.045, 0, 0.228), (0.05, 0, 0.202)], 0.0055, "laton", 6)
    with o.en(0.13, 0.1265, 0.10, rx=-90):
        o.revolucion([(0.016, 0), (0.016, 0.004), (0.013, 0.005), (0, 0.005)], "laton", 14)


@mes("recogemigas", "Recogemigas de plata y cepillito", "estación de meseros", 420)
def recogemigas(o):
    o.rejilla(lambda u, v: ((u - 0.5) * 0.13, (v - 0.5) * 0.11, 0.003 + 0.016 * abs(2 * u - 1) ** 4 + 0.014 * (1 - v) ** 5), 10, 6, "plata"); o.tubo([(0, -0.052, 0.014), (0, -0.09, 0.018), (0, -0.135, 0.012)], [0.004, 0.006, 0.005], "madera_obj", 7, NOGAL)
    with o.en(0.115, 0.0, 0.0, rz=6):
        with o.en(0, 0, 0.016):
            o.caja(0.024, 0.15, 0.012, "madera_obj", NOGAL, r=0.004)
        for k in range(11):
            with o.en(0, -0.065 + 0.013 * k, 0.0):
                o.caja(0.016, 0.009, 0.0165, "textil", "#efe6d0")


@mes("caviar", "Servicio de caviar en hielo con cucharas de nácar", "barra y mesas del salón", 1580)
def caviar(o):
    o.revolucion([(0, 0.0), (0.045, 0.0), (0.05, 0.004), (0.02, 0.014), (0.028, 0.03), (0.085, 0.062), (0.092, 0.080), (0.088, 0.080), (0.078, 0.064), (0, 0.040)], "plata", 28, suave=62)
    r = np.random.default_rng(5)
    for i in range(12):
        a = i * 2.4; q = 0.074 * math.sqrt((i + 6) / 18)
        with o.en(q * math.cos(a), q * math.sin(a), 0.064, rz=r.uniform(0, 90), rx=r.uniform(-25, 25)):
            o.caja(0.018, 0.018, 0.015, "cristal", r=0.003)
    with o.en(0, 0, 0.074):
        o.revolucion([(0, 0), (0.030, 0), (0.033, 0.004), (0.033, 0.020), (0.0315, 0.0205), (0.031, 0.006)], "laton", 22)
        o.revolucion([(0.0312, 0.013), (0.022, 0.0175), (0, 0.020)], "comida_brillo", 18, "#23282a")
        for i in range(26):
            a = i * 2.39996; q = 0.027 * math.sqrt(i / 26)
            with o.en(q * math.cos(a), q * math.sin(a), 0.0165 + 0.0025 * (1 - i / 26)):
                o.esfera(0.0030, "comida_brillo", 4, 2, ("#2d3436", "#3b4240")[i % 2])
    for s in (-1, 1):
        with o.en(s * 0.115, -0.01, 0.0, rz=s * 8):
            o.barrido([(-0.065, 0.004, 0.0035, 0.002), (0.02, 0.005, 0.003, 0.0022), (0.035, 0.0045, 0.006, 0.002, 0.0008), (0.052, 0.004, 0.0085, 0.002, 0.002), (0.066, 0.005, 0.0015, 0.0015)], "brillo", color_="#efe9e2")


@mes("mariscos_juego", "Pinza, tenedorcitos y pica para mariscos sobre lino", "junto a la torre de mariscos", 700)
def mariscos_juego(o):
    with o.en(0, 0, 0):
        o.mullido(0.17, 0.25, 0.008, "textil", BLANCO, r=0.003, n=(2, 3, 1), arruga=0.0008)
    for s in (-1, 1):                                               # el cascanueces de langosta
        o.tubo(curva([(-0.045 + s * 0.005, 0.082, 0.014), (-0.045 + s * 0.011, 0.055, 0.014), (-0.045 + s * 0.008, 0.0, 0.014), (-0.045 + s * 0.016, -0.085, 0.014)], 3), [0.0045] * 3 + [0.005] * 4 + [0.0045] * 3, "acero_pulido", 7)
    with o.en(-0.045, 0.088, 0.0095):
        o.cilindro(0.007, 0.009, "acero_pulido", 10, bisel=0.001)
    for i, x in enumerate((0.008, 0.034, 0.060)):
        with o.en(x, 0, 0.0115):
            o.barrido([(-0.092, 0, 0.0045, 0.002), (-0.04, 0.001, 0.0026, 0.0022), (0.045, 0.001, 0.0024, 0.0022), (0.062, 0.001, 0.0055, 0.0018)], "acero_pulido")
            for t in ((-1, 1) if i < 2 else (0,)):
                o.barrido([(0.060, 0.001, 0.0018, 0.0016, 0, t * 0.0036), (0.088, 0.002, 0.0007, 0.001, 0, t * 0.0036)], "acero_pulido", k=1)


@mes("enfriador_marmol", "Enfriador de mármol con botella de vino blanco", "mesas del salón y terrazas", 900)
def enfriador_marmol(o):
    o.revolucion([(0.058, 0.0), (0.061, 0.003), (0.061, 0.192), (0.058, 0.196), (0.049, 0.196), (0.047, 0.193), (0.047, 0.05)], "satinado", 28, "#ece7dd", suave=55)
    o.revolucion([(0.0613, 0.158), (0.0622, 0.160), (0.0622, 0.166), (0.0613, 0.168)], "laton", 28)
    with o.en(0, 0, 0.012):
        o.revolucion([(0.037, 0.0), (0.0375, 0.17), (0.030, 0.205), (0.0145, 0.238), (0.0135, 0.285)], "vidrio_color", 16, "#93a86a", suave=60)
        o.revolucion([(0.0143, 0.272), (0.0150, 0.278), (0.0150, 0.300), (0, 0.301)], "laton", 12)
    with o.en(0.012, 0.052, 0.196):
        o.mullido(0.10, 0.030, 0.010, "textil", BLANCO, r=0.004, n=(2, 1, 1), arruga=0.001)


@mes("difusor_mesa", "Difusor de azahar en frasco tallado", "recepción, tocadores y guardarropa", 420)
def difusor_mesa(o):
    o.revolucion([(0, 0), (0.034, 0), (0.038, 0.006), (0.034, 0.04), (0.038, 0.075), (0.024, 0.092), (0.013, 0.096), (0.013, 0.110)], "vidrio_color", 10, "#e6d8b8", suave=20)
    o.revolucion([(0, 0.005), (0.032, 0.006), (0.031, 0.045), (0, 0.045)], "liquido", 10, "#dcb978"); o.revolucion([(0.0145, 0.104), (0.0145, 0.114), (0.008, 0.115)], "laton", 12)
    for i in range(7):
        a = i * 0.9
        o.tubo([(0.004 * math.cos(a), 0.004 * math.sin(a), 0.03), (0.045 * math.cos(a), 0.045 * math.sin(a), 0.235 + 0.012 * (i % 3))], 0.0015, "madera_obj", 4, "#5a4030")


@mes("florero_alto", "Tibor alto de barro blanco con ramas de orquídea", "recepción y rincones del salón", 2400)
def florero_alto(o):
    # Lo que toca el piso pesa: barro mate con un aro oscuro abajo; las ramas salen de la boca, a 60 cm
    o.revolucion([(0, 0), (0.105, 0), (0.108, 0.012), (0.108, 0.030)], "mate", 22, "#4a3a2e", suave=40)
    o.revolucion([(0.108, 0.030), (0.150, 0.16), (0.168, 0.30), (0.150, 0.44), (0.096, 0.535), (0.072, 0.565), (0.078, 0.600), (0.070, 0.602), (0.062, 0.560)], "mate", 22, "#e9e2d2", suave=60)
    r = np.random.default_rng(21)
    for k in range(5):
        a = k * 2 * PI / 5 + 0.4; al = 0.62 + 0.16 * (k % 3)
        c = curva([(0.02 * math.cos(a), 0.02 * math.sin(a), 0.42), (0.03 * math.cos(a), 0.03 * math.sin(a), 0.60), (0.13 * math.cos(a), 0.13 * math.sin(a), 0.70 + al * 0.62), (0.33 * math.cos(a), 0.33 * math.sin(a), 0.68 + al * 0.80)], 4)
        o.tubo(c, 0.0032, "mate", 4, "#6d7a4a")
        for j in range(4):
            p = c[len(c) - 1 - j]; s = 0.78 + 0.10 * j
            with o.en(p[0], p[1], p[2] + 0.006, rz=math.degrees(a) - 90 + r.uniform(-50, 50), rx=-50 + r.uniform(-15, 15), s=s):
                for q in range(5):
                    with o.en(0, 0, 0, rz=72 * q, rx=16):
                        o.barrido([(0.002, 0, 0.003, 0.001), (0.022, 0.004, 0.0165, 0.001), (0.044, 0.0, 0.002, 0.001)], "mate", k=1, color_=("#faf6ee", "#f4eee2")[q % 2], suave=180)
                o.esfera(0.0065, "mate", 5, 4, "#c98a4a", z=0.006)


# ── Niños ─────────────────────────────────────────────────────────────────────
nin = cosa("niños")


@nin("periquera", "Periquera de haya con charola y cojín de lino", "mesas con niños", 1240, (0.50, 0.55, 0.94))
def periquera(o):
    P = "#c49a63"
    for sx in (-1, 1):
        for sy, z, y1 in ((1, 0.72, 0.135), (-1, 0.94, -0.165)):
            o.tubo([(sx * 0.225, sy * 0.25, 0.0), (sx * 0.185, y1 + (0.035 if sy < 0 else 0), 0.56), (sx * 0.172, y1, z)], [0.013, 0.0165, 0.013], "madera_obj", 7, P)
        o.tubo([(sx * 0.206, 0.213, 0.20), (sx * 0.206, -0.215, 0.20)], 0.0095, "madera_obj", 6, P); o.tubo([(sx * 0.176, 0.145, 0.71), (sx * 0.176, -0.145, 0.72)], 0.012, "madera_obj", 7, P)
    with o.en(0, 0.185, 0.27):
        o.caja(0.40, 0.11, 0.018, "madera_obj", P, r=0.005)
    with o.en(0, -0.01, 0.52):
        o.extrusion(rect_redondo(0.345, 0.31, 0.04), 0.020, "madera_obj", P, bisel=0.004)
        with o.en(0, 0, 0.02):
            o.mullido(0.31, 0.28, 0.035, "textil", "#e3d8c0", r=0.015, n=(2, 2, 1), infla=0.006)
    for z in (0.66, 0.76, 0.86):
        o.tubo(curva([(-0.172, -0.150 - (z - 0.66) * 0.07, z), (0, -0.185 - (z - 0.66) * 0.07, z), (0.172, -0.150 - (z - 0.66) * 0.07, z)], 4), 0.011, "madera_obj", 6, P, aplasta=1.5)
    with o.en(0, 0.185, 0.725):
        o.extrusion(rect_redondo(0.44, 0.24, 0.05), 0.014, "madera_obj", P, bisel=0.003, fondo=True)
        o.tubo([(x, y, 0.016) for x, y in rect_redondo(0.425, 0.225, 0.045, 4)], 0.006, "madera_obj", 5, P, cerrado=True)
    o.cinta([(0.125, 0.555), (0.13, 0.64), (0.105, 0.735)], 0.028, 0.003, "cuero", CUERO)


@nin("menu_infantil", "Menú para colorear con seis crayones de cera", "mesas con niños", 420)
def menu_infantil(o):
    with o.en(0, 0, 0.0008):
        o.lamina(0.30, 0.182, IMP, uv=ATLAS.uv("infantil"))
    o.caja(0.302, 0.184, 0.0006, "papel", "#fbf7ec")
    with o.en(0.0, 0.125, 0.0):
        for i, c in enumerate(("#d8483c", "#e8a23a", "#e6cf52", "#5f9a55", "#3f7f9a", "#7a5a8a")):
            with o.en(-0.05 + i * 0.019, 0.004 * (i % 2), 0.006, rz=(i * 41) % 24 - 12):
                with o.en(0, -0.04, 0, rx=-90):
                    o.revolucion([(0, 0), (0.0052, 0.0), (0.0052, 0.066), (0.0022, 0.078), (0, 0.079)], "cera", 8, c)
                    o.revolucion([(0.0055, 0.008), (0.0055, 0.056)], "papel", 8, c)


@nin("cubiertos_nino", "Cubiertos chicos de plata y olivo en su funda", "mesas con niños", 420)
def cubiertos_nino(o):
    o.mullido(0.085, 0.15, 0.007, "textil", "#cfd8d0", r=0.003, n=(1, 2, 1))
    for x, t in ((-0.022, "t"), (0.0, "c"), (0.022, "k")):
        with o.en(x, 0.02, 0.009):
            o.barrido([(-0.045, 0.0, 0.0055, 0.006), (0.0, 0.001, 0.0068, 0.0075), (0.035, 0.001, 0.0045, 0.005)], "madera_obj", color_="olivo")
            if t == "c":
                o.barrido([(0.033, 0.001, 0.0025, 0.002), (0.052, 0.002, 0.009, 0.0016, 0.002), (0.066, 0.003, 0.0105, 0.0016, 0.003), (0.082, 0.004, 0.003, 0.0015)], "plata")
            elif t == "k":
                o.barrido([(0.033, 0.001, 0.0035, 0.002), (0.055, 0.001, 0.007, 0.0014), (0.084, 0.001, 0.002, 0.001)], "plata")
            else:
                o.barrido([(0.033, 0.001, 0.0025, 0.002), (0.052, 0.002, 0.0085, 0.0016)], "plata")
                for k in (-1, 0, 1):
                    o.barrido([(0.051, 0.002, 0.0017, 0.0014, 0, k * 0.0062), (0.080, 0.004, 0.0009, 0.001, 0, k * 0.0060)], "plata", k=1)


@nin("vasito_nino", "Vasito entrenador de cerámica con popote", "mesas con niños", 580)
def vasito_nino(o):
    o.revolucion([(0, 0), (0.026, 0), (0.031, 0.005), (0.034, 0.075), (0.031, 0.080)], "loza", 18, "#cfe0da", suave=55); o.revolucion([(0.0345, 0.074), (0.0355, 0.080), (0.030, 0.088), (0, 0.090)], "madera_obj", 18, "#d3a873")
    o.tubo(curva([(0.008, 0, 0.088), (0.010, 0, 0.13), (0.028, 0, 0.155)], 3), 0.0032, "satinado", 6, CORAL)
    for s in (-1, 1):
        o.tubo(curva([(s * 0.033, 0, 0.062), (s * 0.054, 0, 0.055), (s * 0.052, 0, 0.026), (s * 0.031, 0, 0.022)], 3), 0.0042, "loza", 6, "#cfe0da")


@nin("babero_lino", "Babero de lino con ola bordada", "mesas con niños", 440)
def babero_lino(o):
    o.extrusion(rect_redondo(0.21, 0.23, 0.05, 4), 0.004, "textil", "#f1ead8", bisel=0.001)
    for k in range(3):
        o.tubo([(-0.06 + 0.012 * j, -0.045 - 0.018 * k + 0.0045 * math.sin(j * PI / 2 + k), 0.0044) for j in range(11)], 0.0013, "textil", 3, MAR)
    for s in (-1, 1):
        o.tubo(curva([(s * 0.05, 0.112, 0.003), (s * 0.075, 0.16, 0.003), (s * 0.05, 0.20, 0.003)], 3), 0.0022, "textil", 4, MAR)


# ── Té ────────────────────────────────────────────────────────────────────────
tea = cosa("estación de té")


@tea("samovar", "Samovar de latón con llave", "estación de té", 1740, (0.27, 0.27, 0.46))
def samovar(o):
    o.revolucion([(0.085, 0.0), (0.090, 0.006), (0.084, 0.018), (0.050, 0.030), (0.045, 0.055), (0.060, 0.070), (0.098, 0.115), (0.112, 0.19), (0.108, 0.27), (0.088, 0.31), (0.060, 0.322), (0.060, 0.335), (0.074, 0.342), (0.070, 0.356), (0.028, 0.382), (0.016, 0.392), (0.022, 0.405), (0.018, 0.425), (0, 0.432)], "laton", 30, suave=48)
    for z in (0.135, 0.265):
        r = 0.105 if z < 0.2 else 0.110
        o.revolucion([(r, z), (r + 0.003, z + 0.003), (r, z + 0.006)], "laton", 30)
    for s in (-1, 1):
        o.tubo(curva([(s * 0.106, 0, 0.26), (s * 0.132, 0, 0.255), (s * 0.132, 0, 0.20), (s * 0.110, 0, 0.19)], 3), 0.0055, "madera_obj", 7, "#4a3020")
    o.tubo([(0, 0.098, 0.105), (0, 0.135, 0.103), (0, 0.142, 0.085)], [0.008, 0.0075, 0.006], "laton", 8)
    with o.en(0, 0.122, 0.110):
        o.cilindro(0.004, 0.018, "laton", 7); o.tubo([(-0.016, 0, 0.018), (0.016, 0, 0.018)], 0.004, "madera_obj", 6, "#4a3020")


@tea("latas_te", "Cuatro latas de té de la isla", "estación de té", 660)
def latas_te(o):
    for i, c in enumerate((HUESO, "#cfd3bb", "#a9bdb0", "#dcb6a2")):
        with o.en(-0.126 + i * 0.084, 0.0, 0):
            o.extrusion(rect_redondo(0.072, 0.072, 0.010), 0.108, "satinado", c, bisel=0.002)
            with o.en(0, 0, 0.106):
                o.extrusion(rect_redondo(0.060, 0.060, 0.008), 0.016, "laton", bisel=0.003)
            _al_frente(o, 0.060, 0.045, f"te{i}", 0, 0.0366, 0.034)


@tea("tetera_hierro", "Tetera de hierro con asa de bambú", "estación de té", 1720)
def tetera_hierro(o):
    o.revolucion([(0.045, 0.0), (0.056, 0.004), (0.082, 0.035), (0.086, 0.062), (0.074, 0.090), (0.045, 0.100), (0.044, 0.104), (0.020, 0.112), (0.006, 0.114), (0.009, 0.122), (0.006, 0.129), (0, 0.130)], "hierro", 28, suave=60)
    for j in range(3):
        for k in range(16):
            a = 2 * PI * (k + 0.5 * (j % 2)) / 16
            with o.en((0.082 + 0.003 * (j == 1)) * math.cos(a), (0.082 + 0.003 * (j == 1)) * math.sin(a), 0.044 + j * 0.013):
                o.esfera(0.003, "hierro", 4, 3, z=0.0)
    o.tubo([(0, 0.078, 0.050), (0, 0.108, 0.070), (0, 0.124, 0.100)], [0.013, 0.010, 0.0075], "hierro", 8)
    o.tubo(curva([(-0.062, 0, 0.092), (-0.075, 0, 0.16), (0, 0, 0.205), (0.075, 0, 0.16), (0.062, 0, 0.092)], 4), 0.0058, "madera_obj", 7, "#a97645")


@tea("reloj_te", "Relojes de arena para el té: 3, 4 y 5 minutos", "estación de té", 1180)
def reloj_te(o):
    o.extrusion(rect_redondo(0.17, 0.055, 0.008), 0.010, "madera_obj", NOGAL, bisel=0.002)
    for i, c in enumerate(("#e6cf9a", "#cf8a6a", "#7fa3a6")):
        with o.en(-0.052 + i * 0.052, 0, 0.010):
            o.revolucion([(0.016, 0.0), (0.017, 0.003), (0.014, 0.012), (0.0022, 0.036), (0.014, 0.060), (0.017, 0.069), (0.016, 0.072)], "cristal", 14, suave=60)
            o.revolucion([(0.0145, 0.003), (0.0125, 0.012), (0.004, 0.022 + i * 0.002), (0, 0.024 + i * 0.002)], "mate", 10, c); o.revolucion([(0, 0.038), (0.0095, 0.052 - i * 0.002), (0, 0.052 - i * 0.002)], "mate", 10, c)
            for z in (0.0, 0.070):
                with o.en(0, 0, z):
                    o.cilindro(0.0185, 0.004, "laton", 14, fondo=True)


@tea("azucarera_cristal", "Azúcar en varitas de cristal y terrones", "estación de té y carro de café", 1020)
def azucarera_cristal(o):
    o.revolucion([(0, 0), (0.030, 0), (0.034, 0.004), (0.036, 0.055), (0.033, 0.055), (0.031, 0.006), (0, 0.005)], "cristal", 16)
    for i in range(7):
        a = i * 0.9
        o.tubo([(0.012 * math.cos(a), 0.012 * math.sin(a), 0.006), (0.030 * math.cos(a), 0.030 * math.sin(a), 0.135)], 0.0013, "madera_obj", 4, "#e3c79a")
        with o.en(0.019 * math.cos(a), 0.019 * math.sin(a), 0.045, rz=i * 40):
            o.revolucion([(0, 0.0), (0.0055, 0.006), (0.0068, 0.022), (0.0052, 0.040), (0, 0.045)], "vidrio_color", 5, ("#f3ead8", "#e2b877")[i % 2], suave=5)
    with o.en(0.088, 0, 0):
        o.revolucion([(0, 0), (0.034, 0), (0.042, 0.016), (0.040, 0.016), (0.032, 0.003), (0, 0.003)], "porcelana", 18)
        for i in range(8):
            a = i * 2.4; q = 0.022 * math.sqrt(i / 8)
            with o.en(q * math.cos(a), q * math.sin(a), 0.004 + 0.010 * (i < 3), rz=i * 31):
                o.caja(0.0135, 0.0135, 0.012, "comida", ("#f4efe4", "#b98a5c")[i % 2], r=0.0014)


@tea("miel_panal", "Panal de miel con cucharita de madera", "estación de té y carro de quesos", 1260)
def miel_panal(o):
    o.extrusion(rect_redondo(0.13, 0.13, 0.012), 0.012, "madera_obj", "olivo", bisel=0.002)
    with o.en(0, 0, 0.012):
        o.caja(0.082, 0.082, 0.022, "comida_brillo", "#d98f24", r=0.004)
        for i in range(5):
            for j in range(5):
                with o.en(-0.031 + i * 0.0155 + (j % 2) * 0.0077 - 0.0035, -0.028 + j * 0.0138, 0.0215):
                    o.revolucion([(0.0070, 0.0), (0.0070, 0.0014), (0.0056, 0.0014), (0.0052, 0.0)], "comida_brillo", 6, "#f0bd55", suave=20)
    o.tubo([(0.052, -0.05, 0.022), (0.02, 0.0, 0.052), (-0.03, 0.075, 0.10)], [0.0028, 0.003, 0.0034], "madera_obj", 6, "#d3a873")
    with o.en(0.050, -0.047, 0.018, rx=-50, rz=32):
        for k in range(4):
            with o.en(0, 0, k * 0.0055):
                o.cilindro(0.0085 - 0.001 * abs(k - 1.5), 0.0035, "madera_obj", 9, "#c4945c", fondo=True)


# ── Mesa del chef ─────────────────────────────────────────────────────────────
che = cosa("mesa del chef")


@che("placa_chef", "Placa de nogal «Mesa del Chef»", "sobre la mesa del chef", 140, (0.26, 0.06, 0.075))
def placa_chef(o):
    o.caja(0.26, 0.055, 0.014, "madera_obj", NOGAL, r=0.003)
    with o.en(0, 0, 0.012, rx=12):
        o.caja(0.255, 0.008, 0.060, "laton", r=0.0015)
        _al_frente(o, 0.243, 0.052, "chef", 0, 0.0046, 0.004)


@che("cuchillos_chef", "Cuchillos del chef en estuche de piel", "mesa del chef", 560)
def cuchillos_chef(o):
    o.mullido(0.36, 0.42, 0.008, "cuero", CUERO, r=0.003, n=(2, 2, 1))
    with o.en(0, -0.07, 0.008):
        o.caja(0.35, 0.05, 0.003, "cuero", "#6f4128")
    for i, (l, w) in enumerate(((0.21, 0.021), (0.18, 0.017), (0.23, 0.012), (0.13, 0.012), (0.10, 0.009))):
        with o.en(-0.135 + i * 0.067, -0.04, 0.0115):
            o.barrido([(-0.14, 0.002, 0.009, 0.012), (-0.08, 0.002, 0.0105, 0.014), (-0.022, 0.002, 0.009, 0.012)], "madera_obj", color_=NOGAL); o.barrido([(-0.022, 0.002, 0.0075, 0.010), (-0.012, 0.002, 0.0075, 0.010)], "laton")
            o.barrido([(-0.012, 0.002, w * 0.8, 0.0022), (l * 0.55, 0.002, w, 0.0018), (l * 0.86, 0.002, w * 0.62, 0.0014), (l, 0.002, 0.0008, 0.0008)], "acero_pulido")


@che("hierbas_chef", "Macetitas de hierbas para cortar en la mesa", "mesa del chef", 1500)
def hierbas_chef(o):
    o.extrusion(rect_redondo(0.40, 0.13, 0.012), 0.012, "madera_obj", NOGAL, bisel=0.002)
    r = np.random.default_rng(8)
    for i, (x, c) in enumerate(((-0.13, "#5f8f4a"), (0.0, "#7fa36a"), (0.13, "#4a7a44"))):
        with o.en(x, 0, 0.012):
            o.revolucion([(0.036, 0.0), (0.048, 0.075), (0.050, 0.078), (0.046, 0.080), (0.044, 0.066), (0, 0.066)], "loza", 16, "#ece6d8", suave=55)
            o.revolucion([(0.044, 0.068), (0, 0.072)], "mate", 12, "#3a2a1e")
            for k in range(24):
                a = k * 2.4; q = 0.032 * math.sqrt(k / 24)
                h = r.uniform(0.045, 0.095) * (1.25 if i == 1 else 1)
                with o.en(q * math.cos(a), q * math.sin(a), 0.068, rz=math.degrees(a) - 90, rx=r.uniform(38, 74)):
                    o.barrido([(0, 0, 0.0012, 0.001), (h * 0.55, 0.003, (0.010, 0.004, 0.013)[i], 0.001), (h, -0.002, 0.001, 0.001)], "mate", k=1, color_=c, suave=180)


@che("mortero", "Mortero de mármol con su mano", "mesa del chef", 440)
def mortero(o):
    o.revolucion([(0.040, 0.0), (0.043, 0.004), (0.040, 0.014), (0.056, 0.042), (0.062, 0.080), (0.055, 0.082), (0.046, 0.044), (0, 0.026)], "satinado", 22, "#ece7dd", suave=60)
    with o.en(0.0, 0.0, 0.032, rx=34, rz=35):
        o.revolucion([(0, 0), (0.014, 0.004), (0.017, 0.015), (0.010, 0.05), (0.0085, 0.095), (0.012, 0.115), (0, 0.122)], "satinado", 12, "#ece7dd")
