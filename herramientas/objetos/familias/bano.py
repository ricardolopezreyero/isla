# RLR · Isla La Encantada — Ricardo López Reyero
# Familia BAÑO: lavabo, regadera, tina, sanitario y todas las toallas. Los impresos (etiquetas de frascos) salen del
# atlas de la familia «habitacion», para no sumar otra textura. Toallas y tapetes son mullidos de «rizo»: gruesos,
# con cantos redondos y cenefa; las colgadas tienen el origen en la barra (z = 0) y caen hacia abajo.
import math

import numpy as np

from familias.habitacion import ATLAS, CUERO, CUERO_OSC, HUESO, NOCHE, ORO, TEJIDO, cara, etiqueta, frasco, hoja
from familias.habitacion_terraza import _rollo
from lib import PI, circulo, curva, mezcla, objeto, rect_redondo

_RLR = "Ricardo López Reyero"
BLANCA, ARENA, MAR = "#f7f4ed", "#d8c6a4", "#8fbab8"


# ── Lavabo ──────────────────────────────────────────────────────────────────────────────────────────────────
@objeto("jabonera_piedra", "Jabonera de piedra con jabón", "lavabo", medidas=(0.135, 0.095, 0.045), donde="lavabo, regadera, tina", max_tris=450)
def jabonera_piedra(o):
    o.extrusion(rect_redondo(0.135, 0.095, 0.025, 3), 0.016, "piedra_obj", "#d5cbb8", bisel=0.004, fondo=True)
    for i in range(4):
        with o.en(-0.036 + i * 0.024, 0, 0.0155):
            o.caja(0.006, 0.066, 0.004, "piedra_obj", "#c4b9a4", r=0.0015)
    with o.en(0.002, 0, 0.019, rz=6):
        o.mullido(0.082, 0.054, 0.024, "cera", "#f1e7cf", r=0.011, n=(2, 1, 1), infla=0.002)


def _dos(cel, c, h=0.165, r=0.034):
    return lambda o: frasco(o, r, h, cel, c, tapa="bomba")


DL = "lavabo, regadera"
objeto("dosif_jabon", "Dosificador de jabón de manos", "lavabo", medidas=(0.068, 0.070, 0.207), donde=DL, max_tris=460)(_dos("et_jabon_l", "#e9ecd8"))
objeto("dosif_crema", "Dosificador de crema corporal", "lavabo", medidas=(0.068, 0.070, 0.207), donde=DL, max_tris=460)(_dos("et_crema", "#ead9bf"))
objeto("dosif_champu", "Dosificador de champú", "regadera", medidas=(0.062, 0.068, 0.227), donde="nicho de la regadera", max_tris=460)(_dos("et_champu", "#f1ede2", 0.185, 0.031))
objeto("dosif_acond", "Dosificador de acondicionador", "regadera", medidas=(0.062, 0.068, 0.227), donde="nicho de la regadera", max_tris=460)(_dos("et_acond", "#d3ddd2", 0.185, 0.031))
objeto("dosif_gel", "Dosificador de gel de baño", "regadera", medidas=(0.062, 0.068, 0.227), donde="nicho de la regadera", max_tris=460)(_dos("et_gel", "#c3d6d8", 0.185, 0.031))


@objeto("amenidades_charola", "Charola de amenidades", "lavabo", medidas=(0.25, 0.13, 0.10), donde="lavabo", max_tris=1500)
def amenidades_charola(o):
    o.extrusion(rect_redondo(0.25, 0.13, 0.02, 3), 0.010, "piedra_obj", "#e6e0d4", bisel=0.003, fondo=True)
    for i, (cel, c) in enumerate((("et_champu", "#f1ede2"), ("et_acond", "#d3ddd2"), ("et_gel", "#c3d6d8"), ("et_crema", "#ead9bf"))):
        with o.en(-0.088 + i * 0.044, -0.022, 0.010):
            frasco(o, 0.0165, 0.066, cel, c, tapa="rosca")
    with o.en(0.088, -0.022, 0.010):
        o.mullido(0.034, 0.046, 0.034, "papel", HUESO, r=0.004, n=(1, 1, 1))
    for i in range(3):
        with o.en(-0.07 + i * 0.062, 0.036, 0.010, rz=4 - 4 * i):
            o.caja(0.052, 0.034, 0.012, "papel", ("#f3efe6", "#23424c", "#e6d9be")[i], r=0.002)
            with o.en(0, 0, 0.0122):
                o.caja(0.010, 0.010, 0.0006, "satinado", ORO)


@objeto("vaso_dientes", "Vaso de piedra con dos cepillos", "lavabo", medidas=(0.075, 0.075, 0.205), donde="lavabo", max_tris=420)
def vaso_dientes(o):
    o.revolucion([(0.034, 0), (0.0365, 0.004), (0.0365, 0.105), (0.032, 0.105), (0.030, 0.008), (0, 0.008)], "piedra_obj", 18, "#e6e0d4", suave=40)
    for s, c in ((-1, "#c98a4a"), (1, "#7a5230")):
        with o.en(0, 0.004 * s, 0.010, rz=20 * s, ry=11 * s):
            o.tubo([(0, 0, 0), (0, 0, 0.10), (0, 0, 0.15), (0, 0, 0.19)], [0.0045, 0.0035, 0.0032, 0.0045], "madera_obj", 6, c, aplasta=0.7)
            with o.en(0, 0.008, 0.166):
                o.caja(0.009, 0.013, 0.024, "mate", "#f6f1e6")


@objeto("pasta_dientes", "Pasta de dientes de menta", "lavabo", medidas=(0.045, 0.155, 0.027), donde="lavabo", max_tris=280)
def pasta_dientes(o):
    def f(P):
        t = np.clip((P[:, 1] + 0.065) / 0.13, 0, 1)
        P[:, 2] = P[:, 2] * (1 - 0.86 * t) + 0.016 * 0.3 * t; P[:, 0] *= 0.80 + 0.24 * t
        return P
    o.mullido(0.043, 0.130, 0.030, "satinado", "#dfeee9", r=0.013, n=(1, 4, 1), forma=f)
    with o.en(0, -0.062, 0.0155, rx=90):
        o.cilindro(0.0105, 0.018, "satinado", 12, "#1f7f86", fondo=True, bisel=0.002)


@objeto("secadora_pelo", "Secadora de pelo en su soporte", "lavabo", medidas=(0.11, 0.21, 0.246), donde="muro junto al lavabo, a 1.25 m", max_tris=830)
def secadora_pelo(o):
    with o.en(0, 0.010, 0.04):
        o.caja(0.10, 0.020, 0.18, "satinado", "#f1ede3", r=0.006)
    with o.en(0, 0.055, 0.13):
        o.revolucion([(0.034, 0), (0.040, 0), (0.040, 0.030), (0.034, 0.030), (0.034, 0)], "laton", 16)
    with o.en(0, 0.035, 0.205, rx=-90):
        o.revolucion([(0, 0.004), (0.030, 0.0), (0.041, 0.012), (0.042, 0.075), (0.032, 0.125), (0.026, 0.150), (0.026, 0.175), (0.020, 0.175), (0.019, 0.155), (0, 0.155)], "satinado", 16, ["#2b2f33"] * 2 + ["#24424e"] * 3 + ["#c9a24a"] * 5)
    o.tubo([(0, 0.075, 0.185), (0, 0.065, 0.10), (0, 0.062, 0.035)], [0.017, 0.0155, 0.014], "satinado", 9, "#24424e")
    p = [(0.012 * math.cos(t), 0.060 + 0.012 * math.sin(t), 0.035 - 0.0016 * t * 1.0) for t in np.linspace(0, 20, 34)]
    o.tubo(p, 0.0028, "satinado", 4, "#2b2f33", tapas=False)


@objeto("espejo_aumento", "Espejo de aumento de brazo", "lavabo", medidas=(0.21, 0.124, 0.312), donde="lavabo o muro del baño", max_tris=520)
def espejo_aumento(o):
    o.revolucion([(0, 0), (0.060, 0), (0.063, 0.004), (0.056, 0.012), (0.010, 0.016), (0.0075, 0.030)], "laton", 18); o.cilindro(0.006, 0.14, "laton", 8, tapa=False)
    with o.en(0, 0.0, 0.215, rx=-82):
        o.revolucion([(0, -0.008), (0.090, -0.008), (0.098, 0), (0.098, 0.008), (0.090, 0.010)], "laton", 26); o.revolucion([(0.091, 0.0095), (0, 0.0070)], "espejo", 26)
    o.tubo([(0, 0, 0.135), (0, -0.010, 0.215)], 0.006, "laton", 7)


@objeto("panuelos_caja", "Caja de pañuelos de fibra", "lavabo", medidas=(0.14, 0.14, 0.19), donde="lavabo, buró, escritorio", max_tris=380)
def panuelos_caja(o):
    o.caja(0.14, 0.14, 0.125, "mimbre", TEJIDO, r=0.006)
    with o.en(0, 0, 0.1252):
        o.extrusion(circulo(0.034, 14), 0.0012, "cuero", CUERO_OSC)
    for a, k in ((0, 1.0), (70, 0.8)):
        def f(u, v, k=k):
            t = (u - 0.5) * 2
            return (0.030 * t * (1 + 1.1 * v) * k, 0.010 * math.sin(t * 5 + v * 2) * (0.4 + v), 0.062 * v * k * (1 - 0.30 * t * t) + 0.004 * math.sin(t * 9) * v)
        with o.en(0, 0, 0.126, rz=a):
            o.rejilla(f, 8, 4, "papel", "#fbfaf6"); o.rejilla(f, 8, 4, "papel", "#ece9e2", voltea=True)


def _frasco_tapa(o, r, h, dentro):
    dentro(o)
    o.revolucion([(r * 0.94, 0), (r, 0.004), (r, h)], "cristal", 16)
    with o.en(0, 0, h):
        o.revolucion([(r * 1.02, 0), (r * 1.04, 0.004), (r * 1.02, 0.012), (0, 0.016)], "laton", 16)
        with o.en(0, 0, 0.014):
            o.esfera(0.007, "laton", 8, 5)


@objeto("frasco_algodon", "Frasco con bolitas de algodón", "lavabo", medidas=(0.092, 0.092, 0.13), donde="lavabo, tocador", max_tris=1100)
def frasco_algodon(o):
    def d(o):
        for i in range(12):
            a, k = i * 2.4, i // 4
            with o.en(0.022 * math.cos(a), 0.022 * math.sin(a), 0.004 + k * 0.026 + 0.003 * (i % 3)):
                o.esfera(0.0155, "rizo", 7, 5, "#fbfaf6", sz=0.9)
    _frasco_tapa(o, 0.044, 0.100, d)


@objeto("frasco_cotonetes", "Frasco con cotonetes", "lavabo", medidas=(0.077, 0.077, 0.125), donde="lavabo, tocador", max_tris=910)
def frasco_cotonetes(o):
    def d(o):
        for i in range(17):
            a, r = i * 2.4, 0.0062 * math.sqrt(i)
            x, y = r * math.cos(a), r * math.sin(a)
            o.tubo([(x, y, 0.004), (x * 1.1, y * 1.1, 0.074)], 0.0014, "madera_obj", 3, "#d8b98a", tapas=False)
            with o.en(x * 1.1, y * 1.1, 0.066):
                o.esfera(0.0035, "rizo", 5, 4, "#fbfaf6", sz=2.0)
    _frasco_tapa(o, 0.036, 0.095, d)


@objeto("kit_afeitar", "Brocha y rastrillo en su base", "lavabo", medidas=(0.10, 0.075, 0.155), donde="lavabo", max_tris=560)
def kit_afeitar(o):
    o.extrusion(rect_redondo(0.10, 0.075, 0.03, 3), 0.010, "madera_obj", "nogal", bisel=0.002, fondo=True)
    with o.en(-0.026, 0, 0.010):
        o.revolucion([(0.012, 0), (0.014, 0.004), (0.009, 0.022), (0.013, 0.045), (0.011, 0.054)], "madera_obj", 12, "ebano"); o.revolucion([(0.011, 0.054), (0.019, 0.085), (0.017, 0.100), (0, 0.106)], "mate", 12, ["#e8dcc4", "#d8c8a8", "#f3ead8", "#f3ead8"], suave=180)
    with o.en(0.026, 0, 0.010):
        o.tubo([(0, 0, 0), (0, 0, 0.09), (0, 0.010, 0.128)], [0.0062, 0.0052, 0.0042], "madera_obj", 8, "ebano")
        with o.en(0, 0.012, 0.126, rx=-25):
            o.caja(0.044, 0.012, 0.016, "acero_pulido", r=0.003)


@objeto("peine_cepillo", "Cepillo y peine de madera", "lavabo", medidas=(0.15, 0.23, 0.042), donde="lavabo, tocador", max_tris=690)
def peine_cepillo(o):
    with o.en(-0.035, 0, 0.010, rz=8):
        c = [(0.034 * math.cos(a) if math.sin(a) > -0.2 else 0.034 * math.cos(a) * 0.9, 0.055 + 0.052 * math.sin(a)) for a in np.linspace(-0.45 * PI, 1.45 * PI, 16)]
        c = [(0.0085, 0.008), *c[1:-1], (-0.0085, 0.008), (-0.0095, -0.10), (0.0, -0.112), (0.0095, -0.10)]
        o.extrusion(c, 0.012, "madera_obj", "olivo", bisel=0.003, fondo=True)
        with o.en(0, 0.055, 0.012):
            o.esfera(0.026, "mate", 12, 5, "#3a2a20", sy=1.45, sz=0.16)
            for i in range(14):
                a, r = i * 2.4, 0.0062 * math.sqrt(i)
                o.tubo([(r * math.cos(a), r * 1.4 * math.sin(a), 0.004), (r * 1.1 * math.cos(a), r * 1.54 * math.sin(a), 0.020)], 0.0009, "madera_obj", 3, "#c9a36a", tapas=False)
    with o.en(0.042, 0, 0, rz=-6):
        o.caja(0.010, 0.17, 0.005, "madera_obj", "olivo", r=0.002)
        for i in range(24):
            with o.en(0.016, -0.080 + i * 0.0068, 0.001):
                o.caja(0.024, 0.0026, 0.003, "madera_obj", "olivo")


@objeto("perfumes", "Dos perfumes", "lavabo", medidas=(0.13, 0.05, 0.115), donde="lavabo, tocador", max_tris=450)
def perfumes(o):
    with o.en(-0.034, 0, 0):
        o.caja(0.050, 0.030, 0.072, "vidrio_color", "#e3a86a", r=0.005)
        with o.en(0, 0, 0.072):
            o.cilindro(0.008, 0.008, "laton", 10)
            with o.en(0, 0, 0.008):
                o.caja(0.024, 0.024, 0.026, "satinado", "#2a2420", r=0.003)
        with o.en(0, 0.0152, 0.022):
            o.caja(0.026, 0.0008, 0.024, "papel", HUESO)
    with o.en(0.036, 0.006, 0):
        o.revolucion([(0, 0), (0.024, 0), (0.028, 0.004), (0.026, 0.030), (0.010, 0.050), (0.0085, 0.056)], "vidrio_color", 16, "#a9cdd2")
        with o.en(0, 0, 0.055):
            o.cilindro(0.009, 0.008, "laton", 10)
            with o.en(0, 0, 0.007):
                o.esfera(0.0125, "brillo", 10, 6, "#f1ebdc")


@objeto("neceser", "Neceser de lona", "lavabo", medidas=(0.235, 0.12, 0.13), donde="lavabo, repisa", max_tris=420)
def neceser(o):
    o.mullido(0.235, 0.11, 0.125, "textil", "#24506a", r=0.038, n=(4, 2, 2), infla=0.006, arruga=0.002)
    with o.en(0, 0, 0.1235):
        o.caja(0.17, 0.008, 0.004, "laton")
    o.tubo(curva([(0.085, 0, 0.126), (0.10, 0.02, 0.122), (0.115, 0.045, 0.105)], 2), 0.0035, "cuero", 5, CUERO)
    with o.en(0.114, 0, 0.052):
        o.caja(0.010, 0.030, 0.026, "cuero", CUERO, r=0.003)


# ── Toallas ─────────────────────────────────────────────────────────────────────────────────────────────────
def pila_rizo(o, w, l, piezas, c, capas=2, e=0.030, cenefa=None):
    """Toallas dobladas: cada pieza son `capas` pliegues mullidos con el lomo redondo hacia +Y, cenefa y orilla."""
    for i in range(piezas):
        for k in range(capas):
            j = i * capas + k
            with o.en(0.0025 * math.sin(j * 2.1), 0.002 * math.cos(j * 1.3), j * e * 0.95, rz=0.8 * math.sin(i * 2.3)):
                o.mullido(w, l, e * 1.04, "rizo", c if isinstance(c, str) else c[i % len(c)], r=e * 0.49, n=(3, 2, 1), arruga=0.0016, semilla=j, infla=0.0015)
                if cenefa and k == capas - 1:
                    for y in (l * 0.30, l * 0.37):
                        with o.en(0, y, e * 0.10):
                            o.mullido(w * 1.012, 0.012, e * 1.04, "textil", cenefa, r=0.005, n=(3, 1, 1), arruga=0.0016, semilla=j)


T_ = "lavabo, repisa, banco"
objeto("toalla_bano_pila", "Toallas de baño dobladas", "toallas", medidas=(0.36, 0.28, 0.235), donde="toallero, repisa, banco", max_tris=2280)(lambda o: pila_rizo(o, 0.36, 0.28, 3, BLANCA, 2, 0.040, ORO))
objeto("toalla_manos_par", "Toallas de manos dobladas", "toallas", medidas=(0.23, 0.17, 0.10), donde=T_, max_tris=1520)(lambda o: pila_rizo(o, 0.23, 0.17, 2, BLANCA, 2, 0.026, ORO))
objeto("toalla_facial_pila", "Toallitas faciales", "toallas", medidas=(0.14, 0.14, 0.085), donde=T_, max_tris=900)(lambda o: pila_rizo(o, 0.14, 0.14, 4, (BLANCA, ARENA), 1, 0.021))


@objeto("toallitas_rollo", "Toallitas enrolladas en su charola", "toallas", medidas=(0.26, 0.15, 0.10), donde="lavabo", max_tris=4610)
def toallitas_rollo(o):
    o.extrusion(rect_redondo(0.26, 0.15, 0.02, 3), 0.010, "madera_obj", "teca", bisel=0.002, fondo=True)
    for i, (x, z) in enumerate(((-0.078, 0), (-0.026, 0), (0.026, 0), (0.078, 0), (-0.052, 0.041), (0.0, 0.041), (0.052, 0.041))[:6]):
        with o.en(x, 0, 0.010 + z, rz=90):
            with o.ligero_en():
                _rollo(o, 0.0245, 0.13, (BLANCA, ARENA)[i % 2], None, vueltas=2)


@objeto("toalla_bano_rollo", "Toalla de baño enrollada", "toallas", medidas=(0.34, 0.135, 0.135), donde="repisa, cesto, banco", max_tris=1640)
def toalla_bano_rollo(o):
    _rollo(o, 0.0665, 0.34, BLANCA, ORO)


def toalla_colg(o, w, alto, c, cenefa=ORO, g=0.046, sem=0, ondas=0.013):
    """Toalla gruesa doblada en tres sobre una barra que pasa por el origen a lo largo de X: frente más largo que atrás."""
    def f(P):
        z = P[:, 2] / alto                                         # 0 = orilla, 1 = barra
        P[:, 1] *= 0.72 + 0.28 * (1 - z)
        P[:, 1] += ondas * (1 - z) * np.sin(P[:, 0] / w * 7 + sem) + 0.004 * np.sin(z * 7 + sem)
        P[:, 0] *= 1 + 0.02 * np.sin(z * 5 + sem)
        P[:, 2] -= alto - 0.018
        return P
    for k, (dy, corte) in enumerate(((0.012, 0.0), (-0.012, 0.06))):
        with o.en(0, dy, 0):
            h = alto - corte
            def f2(P, h=h):
                P = P.copy(); P[:, 2] += alto - h
                return f(P)
            o.mullido(w * (1 - 0.012 * k), g * 0.62, h, "rizo", c, r=g * 0.30, n=(8, 1, 7), forma=f2, infla=0.003)
    if cenefa:
        for z0 in (0.070, 0.094):
            def f3(P, z0=z0):
                P = P.copy(); P[:, 2] += z0; P[:, 1] += 0.012
                return f(P)
            o.mullido(w + 0.002, g * 0.62 + 0.0125, 0.013, "textil", cenefa, r=0.005, n=(8, 1, 1), forma=f3)


objeto("toalla_bano_colgada", "Toalla de baño colgada", "toallas", donde="barra del toallero", max_tris=1910)(lambda o: toalla_colg(o, 0.40, 0.62, BLANCA))
objeto("toalla_manos_colgada", "Toalla de manos colgada", "toallas", donde="aro o barra junto al lavabo", max_tris=1910)(lambda o: toalla_colg(o, 0.27, 0.40, BLANCA, sem=2))
objeto("toalla_arena_colgada", "Toalla arena colgada", "toallas", donde="barra del toallero", max_tris=1910)(lambda o: toalla_colg(o, 0.36, 0.52, ARENA, "#f7f4ed", sem=4))
objeto("toalla_mar_colgada", "Toalla verde mar colgada", "toallas", donde="barra del toallero", max_tris=1910)(lambda o: toalla_colg(o, 0.36, 0.52, MAR, "#f7f4ed", sem=5))


@objeto("toallero_barras", "Toallero tibio de barras", "toallas", medidas=(0.52, 0.098, 1.15), donde="muro del baño", max_tris=700)
def toallero_barras(o):
    for s in (-1, 1):
        o.tubo([(s * 0.245, 0.085, 0.0), (s * 0.245, 0.085, 1.15)], 0.0125, "laton", 8)
        for z in (0.12, 1.03):
            o.tubo([(s * 0.245, 0.0, z), (s * 0.245, 0.085, z)], 0.008, "laton", 6)
            with o.en(s * 0.245, 0, z, rx=-90):
                o.cilindro(0.020, 0.006, "laton", 12, bisel=0.002)
    for z in (0.10, 0.30, 0.50, 0.70, 0.90, 1.08):
        o.tubo([(-0.245, 0.085, z), (0.245, 0.085, z)], 0.0085, "laton", 8)


@objeto("escalera_toallas", "Escalera de teca para toallas", "toallas", medidas=(0.50, 0.38, 1.75), donde="recargada en el muro del baño", max_tris=420)
def escalera_toallas(o):
    for s in (-1, 1):
        o.tubo([(s * 0.235, 0.36, 0.0), (s * 0.235, 0.02, 1.75)], 0.017, "madera_obj", 8, "teca")
    for z in (0.35, 0.70, 1.05, 1.40):
        y = 0.36 - 0.34 * z / 1.75
        o.tubo([(-0.235, y, z), (0.235, y, z)], 0.0125, "madera_obj", 8, "teca")


# ── Regadera y tina ─────────────────────────────────────────────────────────────────────────────────────────
@objeto("tapete_bano", "Tapete de baño de rizo", "regadera", medidas=(0.72, 0.48, 0.03), donde="a la salida de la regadera y la tina", max_tris=960)
def tapete_bano(o):
    o.mullido(0.72, 0.48, 0.024, "rizo", BLANCA, r=0.011, n=(5, 4, 1), arruga=0.0025, fondo=False)
    for w, l, sx, sy in ((0.62, 0.016, 0, 0.19), (0.62, 0.016, 0, -0.19), (0.016, 0.396, 0.31, 0), (0.016, 0.396, -0.31, 0)):
        with o.en(sx, sy, 0.018):
            o.mullido(w, l, 0.010, "rizo", ARENA, r=0.0045, n=(3, 1, 1) if w > l else (1, 3, 1))


@objeto("tarima_teca", "Tarima de teca", "regadera", medidas=(0.70, 0.45, 0.034), donde="regadera o frente a la tina", max_tris=700)
def tarima_teca(o):
    for i in range(8):
        with o.en(-0.301 + i * 0.086, 0, 0.012):
            o.caja(0.072, 0.45, 0.022, "madera_obj", "teca", r=0.003)
    for y in (-0.15, 0.15):
        with o.en(0, y, 0):
            o.caja(0.66, 0.04, 0.012, "madera_obj", "teca")


@objeto("esponja_mar", "Esponja de mar", "regadera", medidas=(0.13, 0.11, 0.085), donde="nicho, banca de la regadera, tina", max_tris=520)
def esponja_mar(o):
    def f(P):
        k = 1 + 0.10 * np.sin(P[:, 0] * 90 + P[:, 2] * 70) * np.sin(P[:, 1] * 80 - P[:, 2] * 60)
        c = np.array([0, 0, 0.042]); return (P - c) * k[:, None] + c
    o.mullido(0.125, 0.105, 0.082, "rizo", "#dcb877", r=0.038, n=(4, 4, 3), forma=f)


@objeto("cepillo_espalda", "Cepillo de espalda", "regadera", medidas=(0.07, 0.42, 0.04), donde="regadera, tina", max_tris=320)
def cepillo_espalda(o):
    with o.en(0, 0, 0.030):
        o.barrido([(-0.21, 0.0, 0.010, 0.012), (-0.10, 0.004, 0.009, 0.013), (0.02, 0.002, 0.011, 0.014), (0.08, 0.0, 0.030, 0.018), (0.14, 0.0, 0.035, 0.018), (0.20, 0.0, 0.022, 0.014), (0.21, 0.0, 0.008, 0.010)], "madera_obj", 3, "teca")
    with o.en(0, 0.135, 0):
        o.revolucion([(0.026, 0.0), (0.029, 0.006), (0.027, 0.026)], "mate", 14, "#e6d3ac", sy=1.9); o.revolucion([(0, 0), (0.026, 0)], "mate", 14, "#d6c094", sy=1.9)


@objeto("jalador_vidrio", "Jalador para el cristal", "regadera", medidas=(0.24, 0.036, 0.21), donde="colgado en el cancel de la regadera", max_tris=230)
def jalador_vidrio(o):
    with o.en(0, 0.020, 0.012):
        o.caja(0.24, 0.018, 0.020, "acero_cepillado", r=0.004)
    with o.en(0, 0.020, 0):
        o.caja(0.236, 0.004, 0.014, "mate", "#1c1c1c")
    o.tubo(curva([(0, 0.020, 0.03), (0, 0.022, 0.10), (0, 0.022, 0.185), (0, 0.010, 0.205), (0, 0.0, 0.198)], 2), 0.0075, "acero_cepillado", 8)


@objeto("sales_bano", "Frasco de sales con cucharita", "tina", medidas=(0.10, 0.095, 0.15), donde="puente de la tina, banquito", max_tris=420)
def sales_bano(o):
    o.revolucion([(0.040, 0.004), (0.042, 0.075), (0, 0.082)], "comida", 14, ["#e6dcef", "#cdbfdf", "#f0eaf4"])
    o.revolucion([(0.042, 0), (0.046, 0.005), (0.046, 0.100), (0.038, 0.114), (0.038, 0.122)], "cristal", 16); etiqueta(o, "et_sales", 0.046, 0.020, 0.085, ang=90)
    with o.en(0, 0, 0.120):
        o.cilindro(0.036, 0.024, "mate", 14, "corcho", bisel=0.004)
    o.tubo([(0.042, -0.020, 0.008), (0.050, 0.004, 0.12)], 0.0032, "madera_obj", 5, "olivo")


@objeto("puente_tina", "Puente de teca para la tina", "tina", medidas=(0.90, 0.22, 0.045), donde="atravesado sobre la tina", max_tris=420)
def puente_tina(o):
    for y in (-0.085, -0.0285, 0.0285, 0.085):
        with o.en(0, y, 0.008):
            o.caja(0.90, 0.048, 0.016, "madera_obj", "teca", r=0.003)
    for x in (-0.36, 0.36):
        with o.en(x, 0, 0):
            o.caja(0.03, 0.21, 0.009, "madera_obj", "teca")
    for y in (-0.106, 0.106):
        with o.en(0, y, 0.018):
            o.caja(0.50, 0.008, 0.022, "madera_obj", "teca", r=0.002)


@objeto("atril_libro", "Atril con libro abierto", "tina", medidas=(0.29, 0.11, 0.185), donde="puente de la tina", max_tris=160)
def atril_libro(o):
    with o.en(0, 0.03, 0.004, rx=26):
        with o.en(0, -0.006, 0):
            o.caja(0.22, 0.006, 0.16, "madera_obj", "teca", r=0.002)
        with o.en(0, 0.012, 0):
            o.caja(0.22, 0.030, 0.008, "madera_obj", "teca")
        with o.en(0, 0, 0.008):
            o.caja(0.286, 0.006, 0.172, "papel", "#d8573a")
            for s in (-1, 1):
                with o.en(s * 0.070, 0.004, 0.002, rz=-s * 4):
                    o.caja(0.138, 0.008, 0.168, "papel", "#f6f0e1")
            cara(o, "paginas", 0.27, 0.160, y=0.0142, z=0.006)
    o.tubo([(0, -0.02, 0.12), (0, -0.055, 0.004)], 0.005, "madera_obj", 5, "teca")


@objeto("cubeta_toallas", "Cubeta de latón con toallas", "tina", medidas=(0.34, 0.34, 0.52), donde="junto a la tina o regadera", max_tris=1900)
def cubeta_toallas(o):
    o.revolucion([(0, 0), (0.125, 0), (0.130, 0.006), (0.158, 0.30), (0.163, 0.306), (0.156, 0.310), (0.150, 0.300), (0.13, 0.08), (0, 0.08)], "laton", 24)
    for i, (x, y) in enumerate(((-0.062, 0.05), (0.062, 0.05), (0.0, -0.066))):
        with o.en(x, y, 0.10, rz=i * 120, rx=5):
            r = 0.056
            o.revolucion([(r, 0), (r + 0.002, 0.385), (r - 0.008, 0.398), (r * 0.72, 0.388), (r * 0.62, 0.398), (r * 0.44, 0.389), (r * 0.32, 0.398), (r * 0.16, 0.391), (0, 0.386)], "rizo", 16, (BLANCA, ARENA, BLANCA)[i], suave=75)


@objeto("banco_teca", "Banco de teca", "tina", medidas=(0.40, 0.30, 0.44), donde="junto a la tina o la regadera", max_tris=420)
def banco_teca(o):
    for i in range(5):
        with o.en(-0.16 + i * 0.08, 0, 0.415):
            o.caja(0.070, 0.30, 0.025, "madera_obj", "teca", r=0.004)
    for sx in (-1, 1):
        for sy in (-1, 1):
            o.tubo([(sx * 0.17, sy * 0.125, 0), (sx * 0.155, sy * 0.11, 0.415)], 0.0145, "madera_obj", 6, "teca")
        with o.en(sx * 0.158, 0, 0.36):
            o.caja(0.022, 0.24, 0.03, "madera_obj", "teca")


# ── Sanitario ───────────────────────────────────────────────────────────────────────────────────────────────
def _papel(o, r=0.054, L=0.10, cola=True):
    """Rollo de papel acostado a lo largo de X, centrado en el origen, con su hoja doblada en pico."""
    with o.en(-L / 2, 0, 0, ry=90):
        o.revolucion([(0.019, 0), (r - 0.003, 0), (r, 0.003), (r, L - 0.003), (r - 0.003, L), (0.019, L)], "papel", 20, "#fbfaf6"); o.revolucion([(0.019, L), (0.019, 0)], "papel", 12, "#c9b08a")
    if cola:
        P = [(-L / 2, r + 0.0008, 0), (L / 2, r + 0.0008, 0), (L / 2, r + 0.002, -0.055), (0, r + 0.004, -0.085), (-L / 2, r + 0.002, -0.055)]
        o.malla(P, [(0, 2, 1), (0, 3, 2), (0, 4, 3)], "papel", "#f6f4ee", 180); o.malla(P, [(0, 1, 2), (0, 2, 3), (0, 3, 4)], "papel", "#e9e6de", 180)


@objeto("portarrollo_pie", "Portarrollo de pie con repuestos", "sanitario", medidas=(0.18, 0.19, 0.64), donde="junto al sanitario", max_tris=900)
def portarrollo_pie(o):
    o.revolucion([(0, 0), (0.085, 0), (0.088, 0.004), (0.082, 0.014), (0, 0.018)], "laton", 20)
    o.tubo(curva([(-0.066, -0.052, 0.014), (-0.066, -0.052, 0.45), (-0.066, -0.052, 0.60), (-0.050, -0.052, 0.63), (0.055, -0.052, 0.63)], 2), 0.0068, "laton", 7)
    with o.en(0.006, -0.052, 0.628 - 0.032):
        _papel(o)
    for k in range(2):
        with o.en(0.0, 0.015, 0.018 + k * 0.103):
            o.revolucion([(0.019, 0.10), (0.019, 0)], "papel", 10, "#c9b08a"); o.revolucion([(0.053, 0), (0.055, 0.003), (0.055, 0.097), (0.053, 0.10), (0.019, 0.10)], "papel", 18, "#fbfaf6")


@objeto("escobilla_bano", "Escobilla en su vaso", "sanitario", medidas=(0.105, 0.105, 0.38), donde="junto al sanitario", max_tris=320)
def escobilla_bano(o):
    o.revolucion([(0, 0), (0.046, 0), (0.050, 0.004), (0.052, 0.135), (0.048, 0.138), (0.012, 0.142), (0.0065, 0.146), (0.0065, 0.33), (0.010, 0.335), (0.010, 0.372), (0, 0.378)], "loza", 16, ["#e9e1d0"] * 6 + ["#c9a24a"] * 5)


@objeto("bote_pedal", "Bote de baño de latón", "sanitario", medidas=(0.21, 0.24, 0.29), donde="junto al sanitario o lavabo", max_tris=320)
def bote_pedal(o):
    o.revolucion([(0.098, 0), (0.102, 0.004), (0.102, 0.245), (0.098, 0.248)], "satinado", 22, "#e9e1d0")
    with o.en(0, 0, 0.248):
        o.revolucion([(0.104, 0), (0.104, 0.014), (0.090, 0.028), (0, 0.040)], "laton", 22)
    with o.en(0, 0.108, 0.006):
        o.caja(0.055, 0.034, 0.010, "laton", r=0.003)


@objeto("telefono_bano", "Teléfono de muro del baño", "sanitario", medidas=(0.075, 0.06, 0.215), donde="muro junto al sanitario, a 0.75 m", max_tris=320)
def telefono_bano(o):
    with o.en(0, 0.014, 0):
        o.caja(0.072, 0.028, 0.21, "brillo", "#efe9dc", r=0.008)
    cara(o, "telefono", 0.044, 0.050, y=0.0288, z=0.030)
    o.tubo(curva([(0, 0.034, 0.020), (0, 0.044, 0.055), (0, 0.047, 0.11), (0, 0.044, 0.165), (0, 0.034, 0.200)], 2), [0.014, 0.0135, 0.010, 0.009, 0.009, 0.009, 0.010, 0.0135, 0.014], "brillo", 8, "#efe9dc", aplasta=1.6)


@objeto("revistero_fibra", "Revistero de fibra", "sanitario", medidas=(0.34, 0.197, 0.289), donde="junto al sanitario, tina o sillón", max_tris=420)
def revistero_fibra(o):
    def f(P):
        P[:, 1] *= 0.70 + 0.30 * P[:, 2] / 0.24
        return P
    for s in (-1, 1):
        with o.en(0, s * 0.068, 0, rx=-s * 6):
            o.caja(0.34, 0.012, 0.24, "mimbre", TEJIDO, r=0.004)
        with o.en(s * 0.164, 0, 0):
            o.caja(0.012, 0.14, 0.20, "mimbre", TEJIDO, r=0.004)
    o.caja(0.33, 0.13, 0.012, "mimbre", TEJIDO)
    for i, k in enumerate("abc"):
        with o.en(-0.02 + 0.02 * i, 0.030 - i * 0.030, 0.014, rx=-4 + 3 * i):
            o.caja(0.205, 0.005, 0.275, "papel", "#f3efe6"); cara(o, "revista_" + k, 0.203, 0.273, y=0.0030, z=0.001)


@objeto("bascula", "Báscula de vidrio", "sanitario", medidas=(0.30, 0.30, 0.03), donde="piso del baño", max_tris=300)
def bascula(o):
    o.extrusion(rect_redondo(0.24, 0.24, 0.03, 3), 0.016, "satinado", "#c8ccd0")
    with o.en(0, 0, 0.018):
        o.extrusion(rect_redondo(0.30, 0.30, 0.035, 4), 0.010, "satinado", "#f1efe8", bisel=0.002, fondo=True)
    with o.en(0, 0.095, 0.0282):
        o.caja(0.085, 0.036, 0.0008, "vidrio_oscuro")
    for s in (-1, 1):
        with o.en(s * 0.075, -0.02, 0.0281):
            o.extrusion(rect_redondo(0.055, 0.15, 0.026, 3), 0.0006, "acero_cepillado")


@objeto("gancho_doble", "Gancho doble de latón", "sanitario", medidas=(0.075, 0.07, 0.064), donde="muro del baño, a 1.75 m", max_tris=500)
def gancho_doble(o):
    with o.en(0, 0, 0.055, rx=-90):
        o.revolucion([(0.024, 0), (0.024, 0.005), (0.018, 0.010), (0, 0.011)], "laton", 16)
    for s in (-1, 1):
        o.tubo(curva([(0, 0.008, 0.055), (s * 0.012, 0.035, 0.030), (s * 0.026, 0.052, 0.020), (s * 0.032, 0.062, 0.050)], 3), 0.0048, "laton", 6)
        with o.en(s * 0.032, 0.062, 0.046):
            o.esfera(0.0068, "laton", 8, 5)
