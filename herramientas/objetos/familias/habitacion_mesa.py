# RLR · Isla La Encantada — Ricardo López Reyero
# Familia HABITACIÓN, sección mesas: lo que vive sobre el buró, el minibar, la consola de la tele, el escritorio y la
# salita. Las tazas, vasos, botellas y cubiteras se reúsan de la familia «mesa».
import math

import numpy as np

from familias.habitacion import (ATLAS, CUERO, CUERO_OSC, HUESO, IMP, NOCHE, ORO, TEJIDO, cara, etiqueta, frasco, hoja, hojas_planta, libro)
from lib import PI, arco, circulo, curva, mezcla, objeto, rect_redondo

_RLR = "Ricardo López Reyero"


# ── Buró ────────────────────────────────────────────────────────────────────────────────────────────────────
@objeto("reloj_buro", "Reloj despertador de nogal", "buró", medidas=(0.135, 0.055, 0.075), donde="buró", max_tris=130)
def reloj_buro(o):
    o.caja(0.135, 0.050, 0.075, "madera_obj", "nogal", r=0.010)
    with o.en(0, 0.0255, 0.009):
        o.caja(0.118, 0.002, 0.057, "vidrio_oscuro")
    cara(o, "reloj", 0.112, 0.052, y=0.0272, z=0.0115)


@objeto("base_carga", "Base de carga con teléfono", "buró", medidas=(0.11, 0.17, 0.019), donde="buró, escritorio", max_tris=310)
def base_carga(o):
    o.cilindro(0.050, 0.010, "cuero", 20, CUERO_OSC, bisel=0.002)
    with o.en(0, 0, 0.0102, rz=6):
        with o.en(0, 0, 0):
            o.extrusion(rect_redondo(0.074, 0.152, 0.012, 3), 0.008, "satinado", "#2b2f33", bisel=0.0015, fondo=True)
        with o.en(0, 0, 0.0082):
            o.extrusion(rect_redondo(0.069, 0.147, 0.010, 3), 0.0006, "vidrio_oscuro")
    o.tubo(curva([(0.0, -0.048, 0.004), (0.01, -0.075, 0.003), (0.03, -0.085, 0.003)], 2), 0.002, "textil", 4, "#e8e0d0")


@objeto("telefono_cuarto", "Teléfono de disco y teclas", "buró", medidas=(0.21, 0.19, 0.115), donde="buró, escritorio", max_tris=850)
def telefono_cuarto(o):
    o.extrusion(rect_redondo(0.165, 0.185, 0.03, 3), 0.045, "brillo", "#efe9dc", bisel=0.014, fondo=True)
    with o.en(0, 0.022, 0.0455):
        o.lamina(0.078, 0.098, IMP, uv=ATLAS.uv("telefono"))
    for s in (-1, 1):
        with o.en(s * 0.055, -0.050, 0.042):
            o.caja(0.022, 0.030, 0.030, "brillo", "#efe9dc", r=0.006)
    o.tubo(curva([(-0.088, -0.05, 0.072), (-0.05, -0.05, 0.090), (0.05, -0.05, 0.090), (0.088, -0.05, 0.072)], 3), 0.0125, "brillo", 8, "#efe9dc")
    for s in (-1, 1):
        with o.en(s * 0.086, -0.05, 0.056):
            o.revolucion([(0.019, 0), (0.022, 0.006), (0.021, 0.018), (0.012, 0.026), (0, 0.027)], "brillo", 12, "#efe9dc"); o.revolucion([(0, 0), (0.019, 0)], "laton", 12)
    p = [(-0.088 - 0.006 + 0.006 * math.cos(t * 2.1), -0.045 + t * 0.0045, 0.012 + 0.006 * math.sin(t * 2.1) + 0.035 * max(0, 1 - t / 5)) for t in np.linspace(0, 26, 40)]
    o.tubo(p, 0.0022, "satinado", 3, "#d8cfba", tapas=False)


@objeto("libreta_pluma", "Libreta de notas con pluma", "buró", medidas=(0.115, 0.155, 0.018), donde="buró, junto al teléfono", max_tris=130)
def libreta_pluma(o):
    o.caja(0.105, 0.148, 0.003, "cuero", CUERO_OSC)
    with o.en(0, 0, 0.003):
        o.caja(0.099, 0.142, 0.006, "papel", "#f7f3e8")
    hoja(o, "hoja_carta", 0.099, 0.142, 0.0094)
    with o.en(0.030, 0.0, 0.0135, rz=18):
        o.tubo([(0, -0.065, 0), (0, -0.056, 0), (0, 0.055, 0), (0, 0.066, 0)], [0.0008, 0.0036, 0.0040, 0.0034], "laton", 7)
        o.tubo([(0, -0.052, 0), (0, 0.004, 0)], 0.0043, "brillo", 7, NOCHE)


@objeto("jarra_noche", "Jarra de noche con su vaso", "buró", medidas=(0.095, 0.095, 0.225), donde="buró", max_tris=430)
def jarra_noche(o):
    o.revolucion([(0.036, 0), (0.044, 0.006), (0.047, 0.05), (0.042, 0.10), (0.026, 0.132), (0.024, 0.155)], "cristal", 16)
    o.revolucion([(0.042, 0.006), (0.045, 0.05), (0.041, 0.09), (0, 0.09)], "cristal", 14)
    with o.en(0, 0, 0.140):
        o.revolucion([(0.0315, 0.085), (0.0325, 0.083), (0.030, 0.0), (0.028, 0.002), (0.0305, 0.081), (0.0315, 0.085)][::-1], "cristal", 14); o.revolucion([(0.030, 0.085), (0.0, 0.085)], "cristal", 14)


@objeto("lentes_lectura", "Lentes de carey", "buró", medidas=(0.142, 0.145, 0.045), donde="sobre un libro o el buró", max_tris=520)
def lentes_lectura(o):
    _lentes(o, "#6a3a1c", "cristal")


def _lentes(o, c, mat, r=0.024):
    for s in (-1, 1):
        with o.en(s * 0.033, 0.06, 0.021, rx=90):
            p = [(r * 1.12 * math.copysign(abs(math.cos(a)) ** 0.85, math.cos(a)), r * 0.86 * math.sin(a), 0) for a in np.linspace(0, 2 * PI, 15)[:-1]]
            o.tubo(p, 0.0027, "brillo", 5, c, cerrado=True)
            o.malla([(0, 0, 0)] + p, [(0, i + 1, (i + 1) % 14 + 1) for i in range(14)] + [(0, (i + 1) % 14 + 1, i + 1) for i in range(14)], mat)
        o.tubo([(s * 0.060, 0.06, 0.029), (s * 0.068, 0.056, 0.030), (s * 0.067, -0.04, 0.030), (s * 0.064, -0.078, 0.006)], [0.0026, 0.0026, 0.002, 0.003], "brillo", 5, c)
    o.tubo(curva([(-0.0075, 0.06, 0.026), (0, 0.061, 0.030), (0.0075, 0.06, 0.026)], 2), 0.0024, "brillo", 5, c)


@objeto("lentes_sol", "Lentes de sol", "buró", medidas=(0.142, 0.145, 0.05), donde="consola, terraza, recibidor", max_tris=520)
def lentes_sol(o):
    _lentes(o, "#1c1a18", "vidrio_oscuro", 0.026)


@objeto("novelas_buro", "Dos novelas con separador", "buró", medidas=(0.155, 0.215, 0.058), donde="buró", max_tris=130)
def novelas_buro(o):
    libro(o, 0.142, 0.208, 0.030, "novela_b", "#24506a"); libro(o, 0.132, 0.198, 0.024, "novela_a", "#d8573a", z=0.0305, x=0.004, rz=7)
    with o.en(0.02, -0.105, 0.040):
        o.caja(0.016, 0.03, 0.0008, "textil", "#b8975a")


@objeto("novela_boca_abajo", "Novela abierta boca abajo", "buró", medidas=(0.27, 0.198, 0.036), donde="cama, buró, camastro, sofá", max_tris=120)
def novela_boca_abajo(o):
    f = lambda x: 0.034 * (1 - min(1, abs(x) / 0.135) ** 1.4) + 0.001
    X = np.linspace(-0.135, 0.135, 9)
    P = [(x, y, f(x)) for x in X for y in (-0.099, 0.099)]
    T = [t for i in range(8) for t in ((2 * i, 2 * i + 2, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 1))]
    o.malla(P, T, "papel", "#e8c25a", 180)
    o.malla([(x * 0.97, y * 0.97, max(0, z - 0.005)) for x, y, z in P], [(a, c, b) for a, b, c in T], "papel", "#f3ecdc", 180)
    u = ATLAS.uv("novela_c")
    for s in (1,):
        with o.en(0.070, 0, 0.0198, ry=14.5):
            o.lamina(0.120, 0.188, IMP, uv=u)


@objeto("difusor_varas", "Difusor de varitas", "buró", medidas=(0.10, 0.079, 0.26), donde="buró, lavabo, consola", max_tris=260)
def difusor_varas(o):
    o.revolucion([(0, 0), (0.030, 0), (0.033, 0.004), (0.033, 0.055), (0.014, 0.070), (0.013, 0.085)], "vidrio_color", 14, "#c89a5a")
    etiqueta(o, "et_bruma", 0.033, 0.012, 0.050, ang=80)
    for i in range(6):
        a = i * 60 + 12
        o.tubo([(0, 0, 0.02), (0.046 * math.cos(math.radians(a)), 0.040 * math.sin(math.radians(a)), 0.235 + 0.02 * (i % 2))], 0.0014, "madera_obj", 4, "#c9a36a")


@objeto("bocina_tela", "Bocina forrada de tela", "buró", medidas=(0.17, 0.085, 0.10), donde="consola, buró", max_tris=320)
def bocina_tela(o):
    o.extrusion([(x, y) for x, y in rect_redondo(0.17, 0.085, 0.040, 4)], 0.092, "textil", "#8a9a98", bisel=0.004, fondo=True)
    with o.en(0, 0, 0.092):
        o.extrusion(rect_redondo(0.158, 0.073, 0.034, 4), 0.008, "madera_obj", "nogal", bisel=0.002)
    for x in (-0.025, 0, 0.025):
        with o.en(x, 0, 0.100):
            o.cilindro(0.005, 0.0012, "satinado", 8, "#e8e0d0")


# ── Minibar y café ──────────────────────────────────────────────────────────────────────────────────────────
@objeto("cafetera_capsulas", "Cafetera de cápsulas", "minibar", medidas=(0.13, 0.30, 0.27), donde="minibar", max_tris=600)
def cafetera_capsulas(o):
    with o.en(0, -0.045, 0):
        o.extrusion(rect_redondo(0.125, 0.21, 0.035, 3), 0.225, "brillo", "#f1ede3", bisel=0.020, fondo=True)
    with o.en(0, 0.065, 0.135):
        o.extrusion(rect_redondo(0.092, 0.12, 0.030, 3), 0.090, "brillo", "#f1ede3", bisel=0.018, fondo=True)
    with o.en(0, 0.092, 0.112):
        o.cilindro(0.014, 0.026, "acero_pulido", 12)
    with o.en(0, 0.080, 0):
        o.extrusion(rect_redondo(0.112, 0.14, 0.020, 3), 0.018, "satinado", "#2a2a2c", bisel=0.004)
    for i in range(5):
        with o.en(0, 0.045 + i * 0.018, 0.0182):
            o.caja(0.080, 0.007, 0.002, "acero_cepillado")
    o.tubo(curva([(-0.052, -0.02, 0.215), (-0.050, 0.05, 0.255), (0, 0.075, 0.264), (0.050, 0.05, 0.255), (0.052, -0.02, 0.215)], 2), 0.007, "acero_pulido", 6)
    with o.en(0, -0.128, 0.02):
        o.extrusion(rect_redondo(0.105, 0.045, 0.02, 3), 0.215, "cristal")
    with o.en(0, 0.1255, 0.185, rx=-90):
        o.cilindro(0.010, 0.002, "laton", 10)


@objeto("capsulas_cafe", "Cápsulas de café en su caja", "minibar", medidas=(0.21, 0.125, 0.05), donde="minibar, junto a la cafetera", max_tris=820)
def capsulas_cafe(o):
    o.caja(0.21, 0.125, 0.022, "madera_obj", "nogal", r=0.003)
    for i, c in enumerate(("#8a5a2a", "#24506a", "#7a1f1f", "#c9a24a", "#2f5a4a", "#1f1f22", "#b9512f", "#8a7a9a", "#c9a24a", "#24506a")):
        with o.en(-0.078 + (i % 5) * 0.039, -0.027 + (i // 5) * 0.054, 0.020):
            o.revolucion([(0.0172, 0.0), (0.0172, 0.002), (0.0145, 0.004), (0.0115, 0.026), (0, 0.028)], "brillo", 10, c)


@objeto("hervidor", "Hervidor de cuello de cisne", "minibar", medidas=(0.27, 0.165, 0.192), donde="minibar", max_tris=790)
def hervidor(o):
    o.cilindro(0.078, 0.018, "satinado", 18, "#2a2a2c", bisel=0.003)
    with o.en(0, 0, 0.018):
        o.revolucion([(0.072, 0), (0.076, 0.006), (0.066, 0.07), (0.046, 0.135), (0.044, 0.142), (0.030, 0.150), (0, 0.153)], "acero_cepillado", 18)
        with o.en(0, 0, 0.152):
            o.esfera(0.011, "madera_obj", 8, 5, "nogal")
        o.tubo(curva([(-0.066, 0, 0.035), (-0.095, 0, 0.045), (-0.105, 0, 0.10), (-0.120, 0, 0.140), (-0.142, 0, 0.142)], 3), [0.0095] * 5 + [0.0065] * 8, "acero_cepillado", 7)
        o.tubo(curva([(0.045, 0, 0.128), (0.095, 0, 0.142), (0.112, 0, 0.115), (0.106, 0, 0.055), (0.092, 0, 0.035)], 3), 0.0095, "madera_obj", 7, "nogal")


@objeto("caja_tes", "Caja de tés abierta", "minibar", medidas=(0.24, 0.143, 0.155), donde="minibar", max_tris=460)
def caja_tes(o):
    for dx, dy, x, y in ((0.24, 0.008, 0, 0.066), (0.24, 0.008, 0, -0.066), (0.008, 0.14, 0.116, 0), (0.008, 0.14, -0.116, 0), (0.005, 0.13, -0.039, 0), (0.005, 0.13, 0.039, 0)):
        with o.en(x, y, 0):
            o.caja(dx, dy, 0.072, "madera_obj", "nogal")
    o.caja(0.236, 0.136, 0.006, "madera_obj", "nogal")
    with o.en(0, -0.070, 0.072, rx=-14):
        with o.en(0, 0, 0):
            o.caja(0.24, 0.008, 0.085, "madera_obj", "nogal", r=0.002)
        cara(o, "tarjeta", 0.13, 0.062, y=0.0045, z=0.012)
    for k, cel in enumerate(("sn_te_verde", "sn_te_negro", "sn_manzanilla")):
        c = ("#7fa06a", "#5a2f2a", "#e8c65a")[k]
        for i in range(6):
            with o.en(-0.0775 + k * 0.0775, -0.048 + i * 0.018, 0.006, rx=-8):
                o.caja(0.062, 0.004, 0.066, "papel", mezcla(c, "#ffffff", 0.06 * (i % 2)))
        cara(o, cel, 0.060, 0.064, x=-0.0775 + k * 0.0775, y=0.0452, z=0.008, rx=8)


@objeto("hielera_cuarto", "Hielera de latón y piel", "minibar", medidas=(0.215, 0.165, 0.235), donde="minibar", max_tris=660)
def hielera_cuarto(o):
    o.revolucion([(0.070, 0), (0.076, 0.004), (0.080, 0.17)], "cuero", 20, CUERO); o.revolucion([(0.079, 0.17), (0.082, 0.172), (0.082, 0.184), (0.074, 0.184), (0.070, 0.02), (0, 0.02)], "laton", 20)
    o.revolucion([(0.082, 0.184), (0.080, 0.194), (0.045, 0.208), (0, 0.211)], "laton", 20)
    with o.en(0, 0, 0.210):
        o.esfera(0.012, "madera_obj", 8, 5, "nogal")
    for s in (-1, 1):
        o.tubo(curva([(s * 0.079, 0, 0.150), (s * 0.106, 0, 0.140), (s * 0.106, 0, 0.100), (s * 0.077, 0, 0.09)], 2), 0.0055, "laton", 6)


def _bolsa_botana(cel, c):
    def f(o):
        w, h = 0.115, 0.165
        for s in (1, -1):
            def g(u, v, s=s):
                a, b = 2 * u - 1, v
                e = (1 - a ** 4) * math.sin(PI * min(1, max(0, (b - 0.06) / 0.86))) ** 0.6 if 0.06 < b < 0.92 else 0
                return (a * w / 2 * (1 - 0.05 * e), s * (0.024 * e + 0.0006), b * h)
            o.rejilla(g, 6, 8, "brillo", c, voltea=s > 0)
        u0, v0, u1, v1 = ATLAS.uv(cel)
        o.rejilla(lambda u, v: ((0.5 - u) * w * 0.74, 0.0256 * (1 - (2 * (u - 0.5) * 0.74) ** 4) * math.sin(PI * min(1, (0.16 + v * 0.64 - 0.06) / 0.86)) ** 0.6 + 0.0016, (0.16 + v * 0.64) * h), 6, 6, IMP, uv=(u0, v0, u1, v1))
    return f


objeto("botana_platano", "Bolsita de plátano con limón", "minibar", medidas=(0.115, 0.05, 0.165), donde="minibar", max_tris=300)(_bolsa_botana("sn_platano", "#f0c94a"))
objeto("botana_nuez", "Bolsita de nuez y miel", "minibar", medidas=(0.115, 0.05, 0.165), donde="minibar", max_tris=300)(_bolsa_botana("sn_nuez", "#a8643a"))
objeto("botana_yuca", "Bolsita de yuca crujiente", "minibar", medidas=(0.115, 0.05, 0.165), donde="minibar", max_tris=300)(_bolsa_botana("sn_yuca", "#d8573a"))
objeto("botana_mango", "Bolsita de mango seco", "minibar", medidas=(0.115, 0.05, 0.165), donde="minibar", max_tris=300)(_bolsa_botana("sn_mango", "#ee8f2a"))


@objeto("barra_cacao", "Barras de cacao de la isla", "minibar", medidas=(0.085, 0.165, 0.03), donde="minibar, buró", max_tris=60)
def barra_cacao(o):
    for i, (cel, c) in enumerate((("sn_galleta", "#e8efe6"), ("sn_cacao", "#3a2018"))):
        with o.en(0.003 * i, 0, i * 0.0145, rz=4 * i):
            o.caja(0.078, 0.158, 0.014, "papel", c)
            hoja(o, cel, 0.076, 0.112, 0.0143, y=-0.018)
            with o.en(0, 0.060, 0.0141):
                o.caja(0.078, 0.030, 0.0006, "satinado", ORO)


@objeto("tarro_galletas", "Tarro de galletas de coco", "minibar", medidas=(0.125, 0.125, 0.20), donde="minibar", max_tris=830)
def tarro_galletas(o):
    for i in range(9):
        a, k = i * 2.4, i // 3
        with o.en(0.022 * math.cos(a), 0.022 * math.sin(a), 0.008 + k * 0.022 + 0.004 * (i % 3), rz=i * 40, rx=16 - 14 * k % 9):
            o.cilindro(0.027, 0.010, "comida", 10, mezcla("#d9a55a", "#a86a2a", 0.15 * (i % 3)), bisel=0.003)
    o.revolucion([(0.05, 0), (0.058, 0.006), (0.060, 0.12), (0.050, 0.145), (0.050, 0.158)], "cristal", 18)
    with o.en(0, 0, 0.155):
        o.cilindro(0.053, 0.022, "madera_obj", 18, "teca", bisel=0.004)
        with o.en(0, 0, 0.022):
            o.esfera(0.012, "madera_obj", 8, 5, "teca")


@objeto("frutero_cuarto", "Frutero con fruta de la isla", "minibar", medidas=(0.29, 0.29, 0.17), donde="minibar, mesa de centro", max_tris=1550)
def frutero_cuarto(o):
    o.revolucion([(0, 0), (0.055, 0), (0.060, 0.004), (0.048, 0.016), (0.100, 0.034), (0.140, 0.066), (0.144, 0.072), (0.138, 0.070), (0.095, 0.040), (0, 0.026)], "madera_obj", 22, "olivo")
    fr = [(0.060, 0.030, 0.050, 0.041, "#e08a3a"), (-0.045, 0.055, 0.050, 0.040, "#d95a3a"), (-0.055, -0.040, 0.050, 0.042, "#c9b23a"), (0.035, -0.060, 0.050, 0.039, "#e08a3a"), (0.0, 0.0, 0.092, 0.040, "#9ab04a")]
    for i, (x, y, z, r, c) in enumerate(fr):
        with o.en(x, y, z, rz=i * 50, rx=14 * (i % 3)):
            o.revolucion([(0, 0.004), (r * 0.5, 0.0), (r * 0.94, r * 0.55), (r, r * 1.0), (r * 0.86, r * 1.5), (r * 0.42, r * 1.86), (r * 0.10, r * 1.78), (0, r * 1.72)], "comida_brillo", 12, [mezcla(c, "#7a8a2a", 0.25), c, c, c, mezcla(c, "#c0392b", 0.18), mezcla(c, "#c0392b", 0.22), c, "#5a4a2a"], suave=180)
            o.tubo([(0, 0, r * 1.7), (0.003, 0, r * 2.02)], 0.0016, "mate", 4, "#4a3420")
    for i in range(3):
        a = 0.5 + i * 0.17
        p = curva([(0.10 * math.cos(a) - 0.01, -0.11 + 0.024 * i, 0.072), (0.04, -0.105 + 0.02 * i, 0.105 + 0.01 * i), (-0.05, -0.09 + 0.02 * i, 0.108 + 0.01 * i), (-0.115, -0.05 + 0.02 * i, 0.076)], 2)
        n = len(p)
        o.tubo(p, [0.016 * (math.sin(PI * min(1, (k + 0.6) / n)) ** 0.5) for k in range(n)], "comida_brillo", 6, "#eec23c")


def _lata(cel, c):
    def f(o):
        o.revolucion([(0, 0.003), (0.022, 0.003), (0.0245, 0), (0.0285, 0.010), (0.0285, 0.128), (0.0245, 0.139), (0.0255, 0.141), (0.0235, 0.141), (0.022, 0.136), (0, 0.136)], "satinado", 16, [c] * 5 + ["#d8dadc"] * 5, suave=45)
        etiqueta(o, cel, 0.0285, 0.018, 0.118, ang=165, seg=8)
        with o.en(0, 0.004, 0.1365):
            o.caja(0.012, 0.018, 0.0016, "acero_pulido")
    return f


objeto("lata_coco", "Lata de agua de coco", "minibar", medidas=(0.057, 0.057, 0.141), donde="minibar", max_tris=330)(_lata("sn_agua_coco", "#e6f1ee"))
objeto("lata_quina", "Lata de tónica de quina", "minibar", medidas=(0.057, 0.057, 0.141), donde="minibar", max_tris=330)(_lata("sn_quina", "#24424e"))
objeto("lata_tamarindo", "Lata de tamarindo con gas", "minibar", medidas=(0.057, 0.057, 0.141), donde="minibar", max_tris=330)(_lata("sn_refresco", "#b9512f"))


def _mini(c, cel, liq):
    def f(o):
        o.revolucion([(0, 0), (0.016, 0), (0.018, 0.002), (0.018, 0.058), (0.008, 0.074), (0.007, 0.092)], "vidrio_color", 12, c)
        etiqueta(o, cel, 0.018, 0.012, 0.050, ang=150)
        with o.en(0, 0, 0.088):
            o.cilindro(0.0085, 0.014, "laton" if liq else "mate", 10, "corcho", bisel=0.001)
    return f


objeto("mini_mezcal", "Botellita de mezcal", "minibar", medidas=(0.036, 0.036, 0.102), donde="minibar", max_tris=230)(_mini("#e8e2c8", "et_aceite_c", 0))
objeto("mini_ron", "Botellita de ron", "minibar", medidas=(0.036, 0.036, 0.102), donde="minibar", max_tris=230)(_mini("#b5651d", "et_crema", 1))
objeto("mini_ginebra", "Botellita de ginebra", "minibar", medidas=(0.036, 0.036, 0.102), donde="minibar", max_tris=230)(_mini("#a9cdd2", "et_gel", 1))


@objeto("sacacorchos_mesero", "Sacacorchos de mesero", "minibar", medidas=(0.125, 0.05, 0.014), donde="minibar", max_tris=360)
def sacacorchos_mesero(o):
    with o.en(0, 0, 0.006):
        o.mullido(0.115, 0.017, 0.012, "madera_obj", "nogal", r=0.005, n=(2, 1, 1), forma=lambda P: P - [0, 0, 0.006])
        p = [(0.030 + 0.0, 0.010 + t * 0.0042, 0.0) if t < 1 else (0.030 + 0.0035 * math.cos(t * 1.6), 0.010 + t * 0.0021, 0.0035 * math.sin(t * 1.6)) for t in range(18)]
        o.tubo(p, 0.0012, "acero_pulido", 4)
        with o.en(-0.048, 0.010, -0.003, rz=12):
            o.caja(0.010, 0.030, 0.006, "acero_pulido", r=0.001)


@objeto("carta_minibar", "Carta del minibar", "minibar", medidas=(0.125, 0.045, 0.202), donde="minibar", max_tris=60)
def carta_minibar(o):
    with o.en(0, 0, 0):
        o.caja(0.12, 0.045, 0.012, "madera_obj", "nogal", r=0.002)
    cara(o, "carta_minibar", 0.122, 0.198, y=0.008, z=0.005, rx=7)
    with o.en(0, -0.006, 0.100, rx=97):
        o.lamina(0.122, 0.190, "papel", "#efe6d2", doble=True)


@objeto("charola_cafe", "Charola de laca para café", "minibar", medidas=(0.40, 0.26, 0.021), donde="minibar", max_tris=280)
def charola_cafe(o):
    o.extrusion(rect_redondo(0.39, 0.25, 0.03, 3), 0.008, "brillo", NOCHE, fondo=True)
    c = rect_redondo(0.394, 0.254, 0.032, 3)
    o.tubo([(x, y, 0.016) for x, y in c], 0.006, "madera_obj", 6, "nogal", cerrado=True, aplasta=0.6)


@objeto("bote_utensilios", "Vasito con cucharitas y agitadores", "minibar", medidas=(0.07, 0.07, 0.165), donde="minibar", max_tris=420)
def bote_utensilios(o):
    o.revolucion([(0.030, 0), (0.033, 0.004), (0.033, 0.085), (0.030, 0.085), (0.029, 0.006), (0, 0.006)], "loza", 14, "#efe7d6")
    for i in range(6):
        a = math.radians(i * 60)
        top = (0.028 * math.cos(a), 0.028 * math.sin(a), 0.148)
        o.tubo([(0.012 * math.cos(a), 0.012 * math.sin(a), 0.01), top], 0.0018, "laton" if i % 2 else "madera_obj", 4, "teca")
        if i % 2:
            with o.en(*top, rz=i * 60):
                o.esfera(0.009, "laton", 7, 4, sy=0.45, sz=1.2, z=0.004)


# ── Consola de la tele ──────────────────────────────────────────────────────────────────────────────────────
@objeto("control_tele", "Control de la tele", "consola", medidas=(0.048, 0.18, 0.016), donde="consola, buró, sofá", max_tris=80)
def control_tele(o):
    o.extrusion(rect_redondo(0.048, 0.18, 0.012, 2), 0.014, "satinado", "#232629", bisel=0.003)
    hoja(o, "botones", 0.036, 0.150, 0.0144)


@objeto("libros_arte", "Pila de libros de arte", "consola", medidas=(0.33, 0.254, 0.093), donde="consola, mesa de centro", max_tris=170)
def libros_arte(o):
    libro(o, 0.30, 0.25, 0.034, "libro_mar", "#1f7f86"); libro(o, 0.28, 0.235, 0.030, "libro_arq", "#efe7d6", z=0.0345, x=0.006, rz=4); libro(o, 0.24, 0.205, 0.028, "libro_flora", "#3f5a3c", z=0.0650, x=-0.012, rz=-7)


@objeto("libros_sujetos", "Libros de pie con sujetalibros", "consola", medidas=(0.30, 0.16, 0.235), donde="consola", max_tris=630)
def libros_sujetos(o):
    x = -0.105
    for w, h, c in ((0.030, 0.225, "#1f7f86"), (0.024, 0.205, "#efe7d6"), (0.034, 0.230, "#3f5a3c"), (0.020, 0.195, "#d8573a"), (0.028, 0.215, "#24506a"), (0.022, 0.200, "#e8c25a"), (0.030, 0.222, "#7a4a3a")):
        with o.en(x + w / 2, 0, 0):
            o.caja(w - 0.001, 0.145, h, "papel", c)
            with o.en(0, 0.0728, h * 0.70):
                o.caja(w * 0.62, 0.0008, 0.004, "laton")
            with o.en(0, 0.0728, h * 0.18):
                o.caja(w * 0.62, 0.0008, 0.002, "laton")
        x += w
    for s, x0 in ((-1, -0.126), (1, x + 0.021)):
        with o.en(x0, 0, 0):
            o.mullido(0.040, 0.10, 0.085, "piedra_obj", "#d8cdb8", r=0.018, n=(1, 2, 2), arruga=0.004)


@objeto("caja_nacar", "Cajita forrada de nácar", "consola", medidas=(0.18, 0.12, 0.075), donde="consola, tocador", max_tris=610)
def caja_nacar(o):
    o.caja(0.18, 0.12, 0.072, "madera_obj", "ebano", r=0.003)
    for i in range(6):
        for j in range(3):
            with o.en(-0.0725 + i * 0.029, 0.0602, 0.006 + j * 0.021):
                o.caja(0.027, 0.0012, 0.019, "brillo", mezcla("#e9e4d6", ("#cfe0dc", "#f0dcd4", "#e6e0c8")[(i + j) % 3], 0.6))
        for j in range(4):
            with o.en(-0.0725 + i * 0.029, -0.0435 + j * 0.029, 0.0722):
                o.caja(0.027, 0.027, 0.0012, "brillo", mezcla("#e9e4d6", ("#cfe0dc", "#f0dcd4", "#e6e0c8")[(i * 2 + j) % 3], 0.6))


@objeto("caracol_rosa", "Caracol rosado", "consola", medidas=(0.19, 0.119, 0.101), donde="consola, mesa de centro, baño", max_tris=1260)
def caracol_rosa(o):
    P, T, C, seg, n = [], [], [], 10, 52                        # espiral que crece sobre un cono, con el labio abierto
    for i in range(n + 1):
        v = (i - n) / 11.0; k = math.exp(0.40 * v); a = v * 2 * PI + 0.5
        lab = max(0.0, 1 + v * 2.2) ** 2
        R, r = 0.030 * k, 0.034 * k * (1 + 0.35 * lab)
        for s in range(seg):
            b = 2 * PI * s / seg
            rr = r * (1 + (0.30 * k if (i % 4 == 0 and s in (1, 2)) else 0))
            q = R + rr * math.cos(b)
            P.append((-0.115 * k + 0.10 + rr * math.sin(b) * (1.15 + 0.9 * lab * (math.sin(b) < 0)), q * math.cos(a), q * math.sin(a)))
            C.append(mezcla(mezcla("#f4e4cf", "#d3956f", 0.45 * (0.5 + 0.5 * math.sin(i * 1.57 + s))), "#f0a08c", min(1.0, lab)))
    for i in range(n):
        for s in range(seg):
            q = (s + 1) % seg
            T += [(i * seg + s, i * seg + q, (i + 1) * seg + q), (i * seg + s, (i + 1) * seg + q, (i + 1) * seg + s)]
    P = np.array(P); P[:, 2] -= P[:, 2].min(); P[:, 0] *= -1; T = np.array(T); C = np.array(C)
    o.malla(P, T, "brillo", C, 60); o.malla(P, T[-10 * seg:][:, [0, 2, 1]], "brillo", C, 60)


@objeto("coral_escultura", "Coral blanco en su base", "consola", medidas=(0.24, 0.09, 0.30), donde="consola, repisas", max_tris=1100)
def coral_escultura(o):
    with o.en(0, 0, 0):
        o.caja(0.11, 0.09, 0.032, "madera_obj", "ebano", r=0.003)

    def rama(x, y, z, ang, L, r, niv):
        dx, dz = math.sin(ang) * L, math.cos(ang) * L
        x2, y2, z2 = x + dx, y + 0.012 * math.sin(ang * 5 + niv), z + dz
        o.tubo([(x, y, z), ((x + x2) / 2 + 0.006 * math.cos(ang * 3), (y + y2) / 2, (z + z2) / 2), (x2, y2, z2)], [r, r * 0.86, r * 0.74], "piedra_obj", 5, "#f3ede0")
        if niv:
            for d in (-0.55, 0.12, 0.60):
                if niv == 1 and abs(d) < 0.2:
                    continue
                rama(x2, y2, z2, ang * 0.75 + d, L * 0.72, r * 0.72, niv - 1)
    rama(0, 0, 0.030, 0.05, 0.095, 0.013, 3)


def _marco_foto(cel, c):
    def f(o):
        with o.en(0, 0, 0, rx=12):
            o.caja(0.17, 0.014, 0.22, "madera_obj", c, r=0.003)
            with o.en(0, 0.0074, 0.018):
                o.caja(0.138, 0.001, 0.184, "papel", "#f7f3ea")
            cara(o, cel, 0.105, 0.140, y=0.0083, z=0.040)
        o.tubo([(0, -0.045, 0.15), (0, -0.085, 0.002)], 0.005, "madera_obj", 4, c)
    return f


objeto("foto_volcan", "Foto enmarcada del volcán", "consola", medidas=(0.17, 0.096, 0.22), donde="consola, buró", max_tris=130)(_marco_foto("foto_a", "nogal"))
objeto("foto_atardecer", "Foto enmarcada del atardecer", "consola", medidas=(0.17, 0.096, 0.22), donde="consola, buró", max_tris=130)(_marco_foto("foto_b", "teca"))


@objeto("vela_aromatica", "Vela aromática en barro negro", "consola", medidas=(0.085, 0.085, 0.09), donde="consola, baño, mesa de centro", max_tris=270)
def vela_aromatica(o):
    from familias.mesa import _llama
    o.revolucion([(0.036, 0), (0.041, 0.005), (0.042, 0.078), (0.040, 0.081), (0.037, 0.078), (0.036, 0.062)], "loza", 18, "#2c2a2b"); o.revolucion([(0.0365, 0.062), (0, 0.0615)], "cera", 14, "#efe3cb")
    etiqueta(o, "et_bruma", 0.0418, 0.020, 0.062, ang=60)
    with o.en(0, 0, 0.061):
        o.cilindro(0.0012, 0.010, "mate", 4, "#1c1c1c", tapa=False); _llama(o, 0.008)


@objeto("florero_consola", "Florero con anturios y hojas", "consola", medidas=(0.416, 0.402, 0.52), donde="consola, escritorio, lavabo de la suite", max_tris=1500)
def florero_consola(o):
    o.revolucion([(0, 0), (0.046, 0), (0.052, 0.006), (0.066, 0.075), (0.058, 0.135), (0.030, 0.175), (0.030, 0.19), (0.036, 0.20), (0.032, 0.198), (0.026, 0.178), (0, 0.17)], "loza", 20, "#e9e1d0")
    for i in range(6):
        a, inc, L = i * 61 + 10, 10 + 6 * (i % 3), 0.24 + 0.022 * (i % 4)
        with o.en(0, 0, 0.16, rz=a, rx=-inc):
            o.tubo([(0, 0, 0), (0, 0.008, L * 0.6), (0, 0, L)], 0.0022, "mate", 4, "#4f7a3a", tapas=False)
            if i % 2 == 0:
                def esp(u, v):
                    w = 0.085 * math.sin(PI * min(1, v * 0.88 + 0.10)) ** 0.75 * (1.15 - 0.3 * v)
                    return ((u - 0.5) * w, 0.095 * (v - 0.12), 0.010 * (1 - (2 * u - 1) ** 2) + 0.018 * v * v)
                with o.en(0, 0, L, rx=28):
                    o.rejilla(esp, 4, 6, "brillo", "#d8413a"); o.rejilla(esp, 4, 6, "brillo", "#b8443c", voltea=True)
                    o.tubo([(0, 0.008, 0.012), (0, 0.030, 0.045), (0, 0.042, 0.062)], [0.004, 0.0038, 0.002], "mate", 5, "#f3dc8a")
            else:
                def hj(u, v):
                    w = 0.095 * math.sin(PI * min(1, v * 0.9 + 0.06)) ** 0.8
                    return ((u - 0.5) * w, 0.17 * v, abs(u - 0.5) * w * 0.35 - 0.05 * v * v)
                with o.en(0, 0, L * 0.86, rx=42):
                    o.rejilla(hj, 4, 6, "mate", "#3f7a3c"); o.rejilla(hj, 4, 6, "mate", "#2f5f30", voltea=True)


@objeto("orquidea_maceta", "Orquídea blanca en barro", "consola", medidas=(0.343, 0.256, 0.50), donde="consola, lavabo, mesa de centro", max_tris=2260)
def orquidea_maceta(o):
    o.revolucion([(0, 0), (0.042, 0), (0.046, 0.004), (0.055, 0.092), (0.051, 0.094), (0.047, 0.078), (0, 0.078)], "loza", 18, "#c9794f")
    o.revolucion([(0.049, 0.080), (0.02, 0.086), (0, 0.087)], "mate", 12, "#5a4a34")
    hojas_planta(o, 5, 0.155, 0.055, 0.080, "#3f7a3c", caida=0.55, sube=0.55)
    for k, (lado, alto, nfl) in enumerate(((1, 0.40, 5), (-1, 0.32, 4))):
        p = curva([(0, 0, 0.08), (0.012 * lado, 0.0, 0.08 + alto * 0.55), (0.040 * lado, 0.010, 0.08 + alto * 0.92), (0.095 * lado, 0.022, 0.08 + alto), (0.140 * lado, 0.030, 0.08 + alto * 0.90)], 3)
        o.tubo(p, 0.0024, "mate", 4, "#6a7a3a")
        for i in range(nfl):
            q = p[len(p) - 1 - i * 2]
            with o.en(q[0], q[1] + 0.012, q[2] - 0.012, rz=180 + 14 * lado * (i - 2), rx=78):
                for j in range(5):
                    def pet(u, v, j=j):
                        w = (0.040 if j in (1, 4) else 0.026) * math.sin(PI * min(1, v * 0.86 + 0.08)) ** 0.7
                        return ((u - 0.5) * w, 0.034 * v, 0.004 + 0.004 * math.sin(v * 3) * (1 - (2 * u - 1) ** 2))
                    with o.en(rz=j * 72, z=0.0005 * (j % 2)):
                        o.rejilla(pet, 2, 3, "mate", "#fbf6f2"); o.rejilla(pet, 2, 3, "mate", "#f0e4e6", voltea=True)
                with o.en(0, -0.004, 0.004):
                    o.esfera(0.006, "mate", 6, 4, "#c9497a", sz=0.8)


# ── Escritorio ──────────────────────────────────────────────────────────────────────────────────────────────
@objeto("lampara_escritorio", "Lámpara de brazo de latón", "escritorio", medidas=(0.16, 0.30, 0.44), donde="escritorio", max_tris=600)
def lampara_escritorio(o):
    o.revolucion([(0, 0), (0.074, 0), (0.078, 0.004), (0.072, 0.014), (0, 0.018)], "laton", 20)
    o.tubo(curva([(0, -0.04, 0.012), (0, -0.05, 0.20), (0, -0.02, 0.36), (0, 0.06, 0.415), (0, 0.13, 0.39)], 3), 0.0055, "laton", 6)
    with o.en(0, 0.145, 0.300, rx=12):
        o.revolucion([(0.072, 0), (0.058, 0.050), (0.026, 0.082), (0.012, 0.090), (0, 0.091)], "satinado", 18, "#24424e"); o.revolucion([(0.056, 0.048), (0.070, 0.001)], "satinado", 18, "#f6ecd2")
        with o.en(0, 0, 0.018):
            o.esfera(0.020, "luz_pantalla", 10, 6, "#ffdf9f")


@objeto("carpeta_piel", "Carpeta de piel del huésped", "escritorio", medidas=(0.33, 0.245, 0.015), donde="escritorio", max_tris=160)
def carpeta_piel(o):
    with o.en(0, 0, 0):
        o.caja(0.33, 0.245, 0.013, "cuero", CUERO, r=0.004)
    with o.en(0, 0, 0.0132):
        o.extrusion(circulo(0.024, 16), 0.0016, "laton")
    for s in (-1, 1):
        with o.en(0, s * 0.112, 0.0131):
            o.caja(0.31, 0.0015, 0.0008, "textil", "#e6cf9a")
        with o.en(s * 0.155, 0, 0.0131):
            o.caja(0.0015, 0.225, 0.0008, "textil", "#e6cf9a")


@objeto("papeleria", "Papel carta, sobres y postales", "escritorio", medidas=(0.33, 0.27, 0.004), donde="escritorio", max_tris=80)
def papeleria(o):
    for i in range(3):
        hoja(o, "hoja_carta", 0.17, 0.245, 0.0008 + i * 0.0012, x=-0.055, rz=-3 + i * 2.5)
    for i in range(2):
        with o.en(0.080, 0.055, 0.001 + i * 0.002, rz=6 * i - 2):
            o.caja(0.16, 0.088, 0.0016, "papel", "#f6f0e0")
    for i, k in enumerate("abc"):
        hoja(o, "postal_" + k, 0.108, 0.073, 0.0015 + i * 0.0014, x=0.085 + i * 0.008, y=-0.055 - i * 0.010, rz=-10 + i * 13)


@objeto("portaplumas", "Portaplumas de mármol con lápices", "escritorio", medidas=(0.08, 0.08, 0.185), donde="escritorio", max_tris=420)
def portaplumas(o):
    o.revolucion([(0.036, 0), (0.038, 0.003), (0.038, 0.095), (0.034, 0.095), (0.032, 0.006), (0, 0.006)], "piedra_obj", 16, "#e6e0d4", suave=40)
    for i, c in enumerate(("#c4643f", "#1f7f86", "#e8c25a", "#24424e", "#b8975a")):
        a = i * 1.26
        o.tubo([(0.010 * math.cos(a), 0.010 * math.sin(a), 0.008), (0.026 * math.cos(a), 0.026 * math.sin(a), 0.165), (0.028 * math.cos(a), 0.028 * math.sin(a), 0.180)], [0.0036, 0.0036, 0.0006], "madera_obj", 6, c)


@objeto("tableta_cuarto", "Tableta del cuarto en su base", "escritorio", medidas=(0.25, 0.115, 0.185), donde="escritorio, buró, consola", max_tris=150)
def tableta_cuarto(o):
    with o.en(0, 0.01, 0):
        o.caja(0.13, 0.095, 0.018, "madera_obj", "nogal", r=0.004)
    with o.en(0, 0.012, 0.012, rx=22):
        o.caja(0.25, 0.010, 0.182, "satinado", "#2b2f33", r=0.004)
        with o.en(0, 0.0052, 0.004):
            o.caja(0.242, 0.0012, 0.174, "vidrio_oscuro")
        cara(o, "tableta", 0.230, 0.162, y=0.0066, z=0.010)


@objeto("papelera_piel", "Papelera de piel", "escritorio", medidas=(0.26, 0.26, 0.28), donde="junto al escritorio", max_tris=340)
def papelera_piel(o):
    o.revolucion([(0, 0.0), (0.098, 0), (0.102, 0.004), (0.128, 0.272), (0.130, 0.276), (0.128, 0.280), (0.122, 0.276), (0.098, 0.01), (0, 0.01)], "cuero", 22, [CUERO_OSC] * 4 + ["#c9a24a"] * 2 + ["#e6d9be"] * 3)


@objeto("laptop_abierta", "Computadora abierta", "escritorio", medidas=(0.31, 0.29, 0.21), donde="escritorio", max_tris=140)
def laptop_abierta(o):
    o.extrusion(rect_redondo(0.31, 0.215, 0.012, 2), 0.012, "acero_cepillado", bisel=0.002)
    hoja(o, "teclas", 0.265, 0.108, 0.0124, y=0.030)
    with o.en(0, -0.062, 0.0122):
        o.lamina(0.10, 0.062, "acero_cepillado")
    with o.en(0, 0.104, 0.010, rx=-20):
        with o.en(0, 0.003, 0):
            o.caja(0.31, 0.006, 0.205, "acero_cepillado", r=0.0025)
        with o.en(0, 0, 0, rz=180):
            cara(o, "laptop", 0.294, 0.188, y=0.0008, z=0.008)


@objeto("cuaderno_viaje", "Bitácora de viaje con cinta", "escritorio", medidas=(0.15, 0.215, 0.018), donde="escritorio, terraza", max_tris=80)
def cuaderno_viaje(o):
    libro(o, 0.148, 0.205, 0.016, "cuaderno_l", "#c4643f")
    with o.en(0.056, 0, 0.0):
        o.caja(0.005, 0.207, 0.0174, "textil", "#24424e")


@objeto("guia_huesped", "Guía del huésped", "escritorio", medidas=(0.225, 0.305, 0.014), donde="escritorio, mesa de centro", max_tris=60)
def guia_huesped(o):
    libro(o, 0.225, 0.305, 0.014, "guia", NOCHE)


@objeto("mapa_isla", "Mapa de la isla desdoblado", "escritorio", medidas=(0.42, 0.315, 0.011), donde="escritorio, mesa de centro", max_tris=80)
def mapa_isla(o):
    u = ATLAS.uv("mapa")
    f = lambda a, b: 0.007 + 0.006 * math.cos(a * PI / 0.0525) * 0.9
    o.lamina(0.42, 0.315, IMP, uv=u, nx=16, ny=1, f=f, suave=40)


# ── Salita ──────────────────────────────────────────────────────────────────────────────────────────────────
@objeto("revistas_abanico", "Revistas en abanico", "salita", medidas=(0.36, 0.34, 0.016), donde="mesa de centro", max_tris=60)
def revistas_abanico(o):
    for i, k in enumerate("abc"):
        with o.en(-0.055 + i * 0.055, 0.012 * (1 - abs(i - 1)), i * 0.0050, rz=11 - i * 11):
            o.caja(0.205, 0.275, 0.0048, "papel", "#f3efe6")
            hoja(o, "revista_" + k, 0.205, 0.275, 0.0051)


@objeto("cuenco_conchas", "Cuenco con conchas y piedras", "salita", medidas=(0.21, 0.21, 0.063), donde="mesa de centro, consola", max_tris=1550)
def cuenco_conchas(o):
    o.revolucion([(0, 0), (0.045, 0), (0.05, 0.003), (0.092, 0.050), (0.104, 0.058), (0.100, 0.060), (0.086, 0.050), (0.04, 0.014), (0, 0.012)], "loza", 20, "#e6dcc6")
    for i in range(11):
        a, r = i * 2.4, 0.058 * math.sqrt((i + 0.4) / 11)
        with o.en(r * math.cos(a), r * math.sin(a), 0.026 + 0.02 * (1 - r / 0.06) + (r / 0.06) * 0.016, rz=i * 77, rx=12 * (i % 3)):
            c = ("#f0dcc6", "#e6b59a", "#d9d3c4", "#f6efe2", "#c9a88a")[i % 5]
            if i % 3 == 0:                                         # concha de abanico
                def f(u, v):
                    t = PI * (0.12 + 0.76 * u); q = 0.028 * v
                    return (q * math.cos(t), q * math.sin(t) - 0.01, 0.012 * math.sin(PI * min(1, v * 0.8)) + 0.0014 * math.cos(u * 40) * v)
                o.rejilla(f, 12, 4, "brillo", c); o.rejilla(f, 12, 4, "brillo", mezcla(c, "#8a5a4a", 0.2), voltea=True)
            else:
                o.esfera(0.015, "piedra_obj" if i % 3 == 1 else "brillo", 8, 5, c, sx=1.3, sz=0.62)


@objeto("camara_retro", "Cámara de fotos clásica", "salita", medidas=(0.185, 0.108, 0.085), donde="consola, mesa de centro, terraza", max_tris=630)
def camara_retro(o):
    o.caja(0.14, 0.036, 0.068, "cuero", "#2a2624", r=0.005)
    with o.en(0, 0, 0.054):
        o.caja(0.138, 0.037, 0.020, "acero_cepillado", r=0.004)
    with o.en(-0.005, 0.018, 0.034, rx=-90):
        o.revolucion([(0.027, 0), (0.027, 0.010), (0.024, 0.012), (0.024, 0.040), (0.020, 0.042), (0.018, 0.036)], "negro", 16); o.revolucion([(0.018, 0.036), (0, 0.039)], "vidrio_oscuro", 14)
    for x, r, h in ((-0.045, 0.012, 0.007), (0.038, 0.010, 0.009), (0.058, 0.006, 0.006)):
        with o.en(x, 0, 0.074):
            o.cilindro(r, h, "acero_pulido", 12, bisel=0.001)
    o.tubo(curva([(-0.070, 0, 0.050), (-0.095, 0.03, 0.004), (-0.02, 0.085, 0.004), (0.07, 0.07, 0.004), (0.085, 0.01, 0.005), (0.070, 0, 0.050)], 3), 0.0032, "cuero", 4, CUERO)


@objeto("domino_isla", "Dominó en su caja", "salita", medidas=(0.30, 0.20, 0.03), donde="mesa de centro", max_tris=1180)
def domino_isla(o):
    for dx, dy, x, y in ((0.19, 0.006, -0.05, 0.045), (0.19, 0.006, -0.05, -0.045), (0.006, 0.096, -0.145, 0), (0.006, 0.096, 0.045, 0)):
        with o.en(x, y, 0):
            o.caja(dx, dy, 0.026, "madera_obj", "nogal")
    with o.en(-0.05, 0, 0):
        o.caja(0.19, 0.09, 0.004, "madera_obj", "nogal")
    pz = [(-0.128 + i * 0.0265, 0.0, 0.004, 90) for i in range(6)] + [(0.085, -0.04, 0, 20), (0.105, 0.015, 0, 75), (0.075, 0.068, 0, -35), (0.128, -0.070, 0, 100)]
    for i, (x, y, z, a) in enumerate(pz):
        with o.en(x, y, z, rz=a):
            o.caja(0.046, 0.023, 0.009, "brillo", "#f4eee0", r=0.002)
            with o.en(0, 0, 0.0092):
                o.caja(0.001, 0.019, 0.0004, "mate", "#1c1c1c")
            for px, py in (((-0.012, 0), (0.008, 0.005), (0.016, -0.005)), ((-0.016, 0.005), (-0.008, -0.005), (0.012, 0)))[i % 2]:
                with o.en(px, py, 0.009):
                    o.cilindro(0.0018, 0.0005, "mate", 5, "#1c1c1c")


@objeto("platanillo_maceta", "Planta de hojas grandes en maceta", "salita", medidas=(0.66, 0.818, 1.40), donde="rincón junto al ventanal", max_tris=1960)
def platanillo_maceta(o):
    o.revolucion([(0, 0), (0.12, 0), (0.135, 0.01), (0.175, 0.30), (0.172, 0.335), (0.160, 0.340), (0.155, 0.31), (0, 0.30)], "loza", 24, "#e3d9c6")
    o.revolucion([(0.156, 0.305), (0, 0.315)], "mate", 16, "#4a3a28")
    for i in range(9):
        a, L, inc = i * 137.5, 0.62 + 0.10 * (i % 3), 4 + 3.2 * (i % 5)
        with o.en(0.02 * math.cos(a), 0.02 * math.sin(a), 0.30, rz=a, rx=-inc):
            o.tubo([(0, 0, 0), (0, 0.012, L * 0.5), (0, 0, L * 0.85)], [0.010, 0.008, 0.005], "mate", 5, "#6a8a3a", tapas=False)

            def f(u, v, L=L):
                w = 0.20 * math.sin(PI * min(1, v * 0.93 + 0.04)) ** 0.65
                return ((u - 0.5) * w, 0.02 + 0.15 * v * v, 0.50 * v * (1 - 0.32 * v) - abs(u - 0.5) * w * 0.35 + 0.006 * math.sin(v * 34) * abs(u - 0.5) * 2)
            with o.en(0, 0, L * 0.80):
                c = mezcla("#2f6a34", "#7aa04a", 0.12 * (i % 4))
                o.rejilla(f, 4, 9, "mate", c); o.rejilla(f, 4, 9, "mate", mezcla(c, "#1c3a18", 0.25), voltea=True)


@objeto("palmita_maceta", "Palmita en maceta de barro", "salita", medidas=(0.825, 0.685, 1.30), donde="rincón junto al ventanal, baño", max_tris=2600)
def palmita_maceta(o):
    o.revolucion([(0, 0), (0.12, 0), (0.13, 0.01), (0.165, 0.25), (0.178, 0.27), (0.178, 0.30), (0.165, 0.30), (0.158, 0.27), (0, 0.262)], "loza", 22, "#b8653f")
    o.revolucion([(0.160, 0.265), (0, 0.275)], "mate", 16, "#4a3a28")
    for i in range(11):
        a, L, ab = i * 137.5, 0.62 + 0.11 * (i % 4), 0.10 + 0.085 * (i % 4)
        with o.en(0, 0, 0.27, rz=a):
            eje = [(0, L * ab * t * 1.25, L * 1.25 * (t - 0.42 * ab * t * t * 1.6)) for t in np.linspace(0, 1, 8)]
            o.tubo(eje, [0.006 - 0.0005 * k for k in range(8)], "mate", 4, "#6a8a3a", tapas=False)
            c = mezcla("#33703a", "#8ab050", 0.10 * (i % 4))
            P, T = [], []
            for k in range(1, 15):
                t = 0.24 + 0.76 * k / 15; j = min(6, int(t * 7)); q = np.array(eje[j]) * (1 - (t * 7 - j)) + np.array(eje[j + 1]) * (t * 7 - j)
                l = 0.17 * math.sin(PI * (0.18 + 0.78 * t)) + 0.03
                for s in (-1, 1):
                    n = len(P)
                    P += [q, q + [s * l * 0.5, l * 0.30, -0.010], q + [s * l, l * 0.55, -0.055 - l * 0.25], q + [s * l * 0.5, l * 0.30 + 0.022, -0.002]]
                    T += [(n, n + 1, n + 2), (n, n + 2, n + 3)] if s > 0 else [(n, n + 2, n + 1), (n, n + 3, n + 2)]
            T = np.array(T); o.malla(P, T, "mate", c, 180); o.malla(P, T[:, [0, 2, 1]], "mate", mezcla(c, "#1c3a18", 0.2), 180)


@objeto("sansevieria", "Lengua de suegra en maceta alta", "salita", medidas=(0.25, 0.247, 1.12), donde="rincón, baño", max_tris=1790)
def sansevieria(o):
    o.revolucion([(0, 0), (0.11, 0), (0.125, 0.012), (0.125, 0.42), (0.120, 0.44), (0.110, 0.44), (0.108, 0.41), (0, 0.40)], "piedra_obj", 22, "#cfc6b4")
    o.revolucion([(0.109, 0.405), (0, 0.415)], "mate", 14, "#4a3a28")
    for i in range(12):
        a, r = i * 137.5, 0.016 + 0.0055 * i
        L, tz = 0.68 - 0.030 * i, i * 0.6

        def f(u, v, L=L, tz=tz):
            w = 0.060 * (math.sin(PI * min(1, 0.32 + 0.68 * v)) ** 0.7 + 0.02)
            t = tz + v * 0.9
            return ((u - 0.5) * w * math.cos(t) - 0.010 * (2 * u - 1) ** 2 * math.sin(t), (u - 0.5) * w * math.sin(t) + 0.06 * v * v + 0.010 * (2 * u - 1) ** 2 * math.cos(t), L * v)
        col = lambda P: np.where((np.sin(P[:, 2] * 95 + np.sin(P[:, 0] * 60)) > 0.35)[:, None], mezcla("#8fae72", "#8fae72", 0)[None], mezcla("#3a6a3e", "#3a6a3e", 0)[None])
        with o.en(r * math.cos(a), r * math.sin(a), 0.40, rz=a):
            o.rejilla(f, 2, 14, "mate", col); o.rejilla(f, 2, 14, "mate", col, voltea=True)


@objeto("manta_brazo", "Manta tejida en el brazo del sofá", "salita", donde="brazo del sofá o sillón", max_tris=1380)
def manta_brazo(o):
    """Origen = arriba del brazo (20 cm de ancho en X); cae por fuera y por dentro."""
    c, c2 = "#d8c8a4", "#b98a5c"

    def f(u, v):
        s = -0.36 + 0.60 * u                                       # recorrido por encima del brazo: afuera (−) → adentro (+)
        y = (v - 0.5) * (0.42 + 0.04 * math.sin(u * 7))
        w = 0.112
        if s < -w:
            x, z = 0.118 + 0.006 * math.sin(v * 19), -(-s - w)
        elif s > w:
            x, z = -0.118 - 0.006 * math.sin(v * 17), -(s - w)
        else:
            x, z = -s * 1.02, 0.016 + 0.006 * math.sin(v * 15 + u * 6)
        return (x, y + 0.010 * math.sin(u * 9), z)
    tono = lambda P: np.where((np.abs(np.sin(P[:, 1] * 44)) > 0.93)[:, None], mezcla(c2, c2, 0)[None], mezcla(c, c, 0)[None])
    o.rejilla(f, 14, 18, "textil", tono, voltea=False); o.rejilla(f, 14, 18, "textil", mezcla(c, "#4a3a20", 0.25), voltea=True)
    for i in range(15):
        y = -0.20 + i * 0.0286
        for x, z in ((0.120, -0.245), (-0.120, -0.125)):
            o.tubo([(x, y, z), (x * 1.03, y + 0.003 * math.sin(i * 3), z - 0.055)], [0.0035, 0.005], "textil", 4, c2, tapas=False)
