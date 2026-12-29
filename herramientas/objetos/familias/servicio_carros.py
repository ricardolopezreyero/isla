# RLR · Isla La Encantada — Ricardo López Reyero
# Familia SERVICIO, tercera parte: los CARROS del restaurante (vinos, quesos, postres, panes, café y digestivos) y lo que llevan encima.
# Cada carro es un mueble vacío; lo de encima se pone en conjuntos/servicio_restaurante.py, para poder variarlo.
import math

import numpy as np

from lib import PI, circulo, curva, objeto, rect_redondo  # noqa: F401
from familias.servicio import ARENA, ATLAS, BLANCO, CUERO, HUESO, IMP, NOCHE, _al_frente, cosa  # noqa: F401

_RLR = "Ricardo López Reyero"
TECA, NOGAL = "#a97645", "nogal"


# ── Carros ────────────────────────────────────────────────────────────────────
car = cosa("carros de servicio")


def _rueda(o, x, y, r=0.05, rayos=0):
    with o.en(x, y, r, ry=90):
        o.revolucion([(r - 0.010, -0.009), (r, -0.007), (r, 0.007), (r - 0.010, 0.009), (r - 0.012, 0.0), (r - 0.010, -0.009)], "negro", 14)
        o.revolucion([(r - 0.011, -0.006), (r - 0.018, -0.004), (r - 0.018, 0.004), (r - 0.011, 0.006)][::-1], "laton", 14)
        if rayos:
            for k in range(rayos):
                a = 2 * PI * k / rayos
                o.tubo([(0, 0, 0), ((r - 0.014) * math.cos(a), (r - 0.014) * math.sin(a), 0)], 0.003, "laton", 4, tapas=False)
            o.revolucion([(0, -0.013), (0.012, -0.012), (0.014, 0), (0.012, 0.012), (0, 0.013)], "laton", 12)
        else:
            o.revolucion([(0, -0.005), (r - 0.014, -0.003), (r - 0.014, 0.003), (0, 0.005)], "laton", 12)


def _carro(o, w, d, alto, entrepanos, cubierta="madera_obj", color_=NOGAL, asa=1, barandal=True, ruedas="chicas"):
    """Armazón de latón con entrepaños; el alto es el de la cubierta. Asa del lado +X."""
    z0 = 0.10 if ruedas == "chicas" else 0.09
    for sx in (-1, 1):
        for sy in (-1, 1):
            o.tubo([(sx * (w / 2 - 0.02), sy * (d / 2 - 0.02), z0), (sx * (w / 2 - 0.02), sy * (d / 2 - 0.02), alto + (0.045 if barandal else -0.01))], 0.0095, "laton", 6)
            if barandal:
                with o.en(sx * (w / 2 - 0.02), sy * (d / 2 - 0.02), alto + 0.045):
                    o.esfera(0.0125, "laton", 7, 4, z=0.004)
    for z in entrepanos:
        with o.en(0, 0, z - 0.018):
            o.extrusion(rect_redondo(w - 0.01, d - 0.01, 0.014), 0.018, "madera_obj", color_, bisel=0.003, fondo=True)
    with o.en(0, 0, alto - 0.022):
        o.extrusion(rect_redondo(w, d, 0.016), 0.022, cubierta, None if cubierta != "madera_obj" and cubierta != "piedra_obj" else ("#ece7dd" if cubierta == "piedra_obj" else color_), bisel=0.003, fondo=True)
    if barandal:
        for sy in (-1, 1):
            o.tubo([(-w / 2 + 0.02, sy * (d / 2 - 0.02), alto + 0.035), (w / 2 - 0.02, sy * (d / 2 - 0.02), alto + 0.035)], 0.0045, "laton", 6)
        o.tubo([(-w / 2 + 0.02, -d / 2 + 0.02, alto + 0.035), (-w / 2 + 0.02, d / 2 - 0.02, alto + 0.035)], 0.0045, "laton", 6)
    if asa:
        o.tubo(curva([(w / 2 - 0.02, -d / 2 + 0.05, alto - 0.03), (w / 2 + 0.075, -d / 2 + 0.06, alto + 0.03), (w / 2 + 0.075, d / 2 - 0.06, alto + 0.03), (w / 2 - 0.02, d / 2 - 0.05, alto - 0.03)], 3), 0.0095, "laton", 8)
        o.tubo([(w / 2 + 0.077, -d / 2 + 0.10, alto + 0.032), (w / 2 + 0.077, d / 2 - 0.10, alto + 0.032)], 0.0135, "cuero", 9, CUERO)
    if ruedas == "chicas":
        for sx in (-1, 1):
            for sy in (-1, 1):
                _rueda(o, sx * (w / 2 - 0.02), sy * (d / 2 - 0.02))
    else:
        for sy in (-1, 1):
            with o.en(0, 0, 0, rz=90):
                _rueda(o, sy * (d / 2 - 0.004), w / 2 - 0.17, 0.15, 8)
            with o.en(0, 0, 0, rz=90):
                _rueda(o, sy * (d / 2 - 0.03), -(w / 2 - 0.05), 0.045)


@car("carro_vinos", "Carro de decantación en nogal y latón", "salón del restaurante, junto a la estación de meseros", 2600, (0.975, 0.54, 0.90))
def carro_vinos(o):
    _carro(o, 0.88, 0.48, 0.84, (0.22, 0.50))
    for k in range(5):                                                # cuna de botellas en el entrepaño de abajo
        with o.en(-0.30 + k * 0.15, 0, 0.22):
            for y in (-0.10, 0.10):
                with o.en(0, y, 0):
                    o.extrusion([(-0.06, -0.006), (0.06, -0.006), (0.06, 0.006), (-0.06, 0.006)], 0.022, "madera_obj", "#4a3020")


@car("carro_quesos", "Carro de quesos con cubierta de mármol", "salón del restaurante", 2600, (0.975, 0.56, 0.90))
def carro_quesos(o):
    _carro(o, 0.88, 0.50, 0.84, (0.24, 0.54), cubierta="piedra_obj")


@car("carro_postres", "Carro de postres de dos pisos con ruedas grandes", "salón del restaurante", 2900, (1.08, 0.52, 0.88))
def carro_postres(o):
    _carro(o, 0.98, 0.50, 0.82, (0.42,), cubierta="piedra_obj", color_="#8a5a38", ruedas="grandes")


@car("carro_cafe", "Carro de café y digestivos", "salón del restaurante", 2600, (0.875, 0.52, 0.90))
def carro_cafe(o):
    _carro(o, 0.78, 0.46, 0.84, (0.26, 0.55), color_="#5a3a26")


@car("carro_panes", "Carro de panes en teca con cajón de lino", "salón del restaurante", 2600, (0.815, 0.50, 0.88))
def carro_panes(o):
    _carro(o, 0.72, 0.44, 0.82, (0.24,), color_=TECA)
    with o.en(0, 0, 0.60):
        for x, y, a, b in ((0, -0.195, 0.66, 0.014), (0, 0.195, 0.66, 0.014), (-0.323, 0, 0.014, 0.40), (0.323, 0, 0.014, 0.40)):
            with o.en(x, y, 0):
                o.caja(a, b, 0.17, "madera_obj", TECA, r=0.002)
        o.caja(0.65, 0.39, 0.012, "madera_obj", TECA)
        with o.en(0, 0.2025, 0.09):
            o.caja(0.10, 0.008, 0.012, "laton", r=0.002)


# ── Vino ──────────────────────────────────────────────────────────────────────
vin = cosa("vino y decantación")


@vin("decantador_cisne", "Decantador de cuello de cisne con tinto", "carro de vinos", 900)
def decantador_cisne(o):
    o.revolucion([(0, 0.002), (0.06, 0.0), (0.092, 0.018), (0.098, 0.042), (0.075, 0.070), (0.030, 0.094), (0.018, 0.12)], "cristal", 26, suave=70)
    o.revolucion([(0, 0.004), (0.058, 0.003), (0.088, 0.019), (0.0935, 0.040), (0, 0.040)], "liquido", 24, "vino_tinto")
    c = curva([(0, 0, 0.118), (0, 0.012, 0.17), (0, 0.050, 0.235), (0, 0.052, 0.300), (0, 0.005, 0.335), (0, -0.055, 0.318)], 4)
    o.tubo(c, [0.018 - 0.006 * min(1, k / 8) + (0.004 if k > len(c) - 4 else 0) for k in range(len(c))], "cristal", 10, tapas=False)


@vin("decantador_ancho", "Decantador de base ancha con tapón de cristal", "carro de vinos", 800)
def decantador_ancho(o):
    o.revolucion([(0, 0.002), (0.10, 0.0), (0.112, 0.010), (0.106, 0.030), (0.050, 0.075), (0.019, 0.125), (0.016, 0.20), (0.026, 0.225), (0.024, 0.225), (0.0145, 0.20)], "cristal", 26, suave=70); o.revolucion([(0, 0.004), (0.098, 0.003), (0.1065, 0.012), (0.098, 0.030), (0, 0.030)], "liquido", 24, "#5a1222")
    with o.en(0, 0, 0.222):
        o.esfera(0.021, "cristal", 12, 7, z=0.020)


@vin("filtro_plata", "Embudo de plata con filtro para decantar", "carro de vinos", 520)
def filtro_plata(o):
    o.revolucion([(0.0, 0.002), (0.045, 0.0), (0.047, 0.004), (0.040, 0.010), (0.0, 0.011)], "plata", 22)
    with o.en(0, 0, 0.010):
        o.revolucion([(0.038, 0.0), (0.040, 0.002), (0.034, 0.030), (0.012, 0.055), (0.0065, 0.075), (0.0055, 0.115), (0.0035, 0.115)], "plata", 20, suave=55)
    o.tubo(curva([(0.037, 0, 0.018), (0.058, 0, 0.028), (0.055, 0, 0.055), (0.030, 0, 0.045)], 3), 0.0028, "plata", 6)


@vin("cuna_botella", "Botella de guarda en cuna de nogal", "carro de vinos", 800)
def cuna_botella(o):
    for x in (-0.085, 0.055):
        with o.en(x, 0, 0):
            o.extrusion([(-0.007, -0.05), (0.007, -0.05), (0.007, 0.05), (-0.007, 0.05)], 0.028 + (0.022 if x > 0 else 0), "madera_obj", NOGAL)
    for y in (-0.044, 0.044):
        o.tubo([(-0.15, y, 0.030), (0.10, y, 0.058)], 0.006, "madera_obj", 7, NOGAL)
    with o.en(-0.158, 0, 0.056, ry=83.5):
        o.revolucion([(0, 0.0), (0.034, 0.0), (0.0375, 0.005), (0.0378, 0.19), (0.028, 0.222), (0.0145, 0.245), (0.0135, 0.30), (0.0155, 0.302), (0.0155, 0.31), (0, 0.311)], "vidrio_color", 16, "#26382a", suave=55)
        o.revolucion([(0.0382, 0.060), (0.0382, 0.140)], "papel", 16, "#efe6d0"); o.revolucion([(0.0385, 0.082), (0.0385, 0.088)], "laton", 16); o.revolucion([(0.0150, 0.255), (0.0162, 0.300), (0.0150, 0.3125), (0, 0.313)], "cera", 12, "#7a1c22")


@vin("corchos_bandeja", "Bandejita de plata con corcho y sacacorchos", "carro de vinos", 620)
def corchos_bandeja(o):
    o.revolucion([(0, 0.003), (0.058, 0.002), (0.066, 0.008), (0.064, 0.009), (0.056, 0.005), (0, 0.005)], "plata", 24)
    with o.en(-0.012, 0.018, 0.0165, ry=90, rz=25):
        o.cilindro(0.0112, 0.045, "mate", 10, "corcho", fondo=True, bisel=0.001)
    with o.en(0.0, -0.018, 0.013, rz=-12):
        o.tubo([(-0.045, 0, 0), (0.0, 0, 0.002), (0.045, 0, 0)], [0.0065, 0.0085, 0.0065], "madera_obj", 8, NOGAL)
        o.tubo([(0.0, 0.006 + 0.0022 * k, 0.0) if k < 2 else (0.0035 * math.cos(k * 1.3), 0.006 + 0.0022 * k, 0.0035 * math.sin(k * 1.3)) for k in range(18)], 0.0011, "acero_pulido", 4)


@vin("candil_decantar", "Candil de latón para ver el sedimento", "carro de vinos", 540)
def candil_decantar(o):
    o.revolucion([(0, 0.002), (0.045, 0.0), (0.050, 0.008), (0.046, 0.010), (0.010, 0.010), (0.010, 0.020), (0.014, 0.024), (0.014, 0.040), (0.011, 0.040)], "laton", 20, suave=55)
    o.tubo(curva([(0.045, 0, 0.008), (0.075, 0, 0.018), (0.070, 0, 0.036), (0.048, 0, 0.020)], 3), 0.003, "laton", 6); o.revolucion([(0.010, 0.036), (0.0098, 0.105), (0.006, 0.108), (0, 0.107)], "cera", 12, "#f1e8d2")
    o.revolucion([(0, 0.108), (0.0045, 0.116), (0.0035, 0.126), (0, 0.140)], "luz_vela", 8)


@vin("copas_colgadas", "Seis copas boca abajo sobre lino", "carro de vinos", 1660)
def copas_colgadas(o):
    o.mullido(0.34, 0.22, 0.008, "textil", BLANCO, r=0.003, n=(2, 2, 1))
    for i in range(6):
        with o.en(-0.105 + (i % 3) * 0.105, -0.05 + (i // 3) * 0.10, 0.008):
            o.revolucion([(0.034, 0.0), (0.0355, 0.0), (0.045, 0.045), (0.036, 0.085), (0.006, 0.110), (0.0038, 0.118), (0.0038, 0.190), (0.034, 0.1985), (0.034, 0.201), (0, 0.202)], "cristal", 14, suave=60)


# ── Quesos y panes ────────────────────────────────────────────────────────────
que = cosa("quesos y panes")


def _cuna(o, r, h, a0, a1, corteza, pasta, vetas=None, hoyos=None, semilla=0):
    """Queso redondo al que ya le cortaron una cuña: corteza por fuera, pasta en los dos cortes."""
    o.revolucion([(r * 0.97, 0.0), (r, 0.006), (r, h - 0.006), (r * 0.97, h), (0, h)], "comida", 26, corteza, arco_=(a0, a1), suave=50)
    for a, s in ((a0, 1), (a1, -1)):
        q = math.radians(a); c, z = math.cos(q), math.sin(q)
        P = [(0, 0, 0), (r * 0.985 * c, r * 0.985 * z, 0), (r * 0.985 * c, r * 0.985 * z, h * 0.985), (0, 0, h * 0.985)]
        o.malla(P, [(0, 1, 2), (0, 2, 3)] if s > 0 else [(0, 2, 1), (0, 3, 2)], "comida_brillo", pasta, 0)
        rr = np.random.default_rng(semilla + int(a))
        for k in range(12 if vetas else 7 if hoyos else 0):
            x, zz = r * rr.uniform(0.12, 0.92), h * rr.uniform(0.14, 0.86)
            with o.en(x * c, x * z, zz, rz=a + (0 if s > 0 else 180)):
                with o.en(0, -0.0007, 0, rx=90):
                    o.extrusion([(p[0] * rr.uniform(0.8, 1.5), p[1]) for p in circulo(rr.uniform(0.0025, 0.0055), 6)], 0.0006, "comida", vetas or hoyos)


@que("queso_azul", "Queso azul de la isla, con su cuña cortada", "carro de quesos", 900)
def queso_azul(o):
    _cuna(o, 0.085, 0.085, 25, 325, "#d9cfae", "#f3eedb", vetas="#5d7f86", semilla=3)
    with o.en(0.128, 0.006, 0, rz=8):
        o.extrusion([(-0.065, 0), (0.012, -0.030), (0.016, 0.0), (0.012, 0.030)], 0.084, "comida_brillo", "#f3eedb")


@que("queso_curado", "Queso curado de corteza dorada", "carro de quesos", 700)
def queso_curado(o):
    _cuna(o, 0.115, 0.075, 40, 318, "#b98436", "#ecd08a", hoyos="#d9b566", semilla=9)


@que("queso_ceniza", "Queso de cabra en ceniza, con su rebanada", "carro de quesos", 620)
def queso_ceniza(o):
    with o.en(0, 0, 0.027, ry=90):
        o.revolucion([(0, -0.075), (0.024, -0.075), (0.027, -0.071), (0.027, 0.045), (0.0265, 0.046)], "comida", 18, "#8d8c86"); o.revolucion([(0.0265, 0.046), (0.0255, 0.0462), (0, 0.0465)], "comida_brillo", 18, "#f8f5ea")
    for i in range(2):
        with o.en(0.070 + i * 0.030, 0.0, 0.004 + 0.0, rx=0, ry=62 - i * 20):
            with o.en(0, 0, 0.0):
                o.revolucion([(0, 0), (0.0255, 0), (0.027, 0.002), (0.027, 0.007), (0.0255, 0.009)], "comida", 16, "#8d8c86"); o.revolucion([(0.0255, 0.009), (0, 0.0092)], "comida_brillo", 16, "#f8f5ea")


@que("queso_hoja", "Queso tierno envuelto en hoja de plátano", "carro de quesos", 420)
def queso_hoja(o):
    o.mullido(0.12, 0.12, 0.034, "mate", "#6f8a4a", r=0.012, n=(3, 3, 1), arruga=0.0014)
    with o.en(0, 0, 0.0342):
        o.extrusion(circulo(0.042, 14), 0.005, "comida_brillo", "#f8f4e6", bisel=0.002)
    for g in (0, 90):
        with o.en(0, 0, 0.0, rz=g):
            o.cinta([(-0.0605, 0.004), (-0.061, 0.030), (-0.05, 0.0352)], 0.004, 0.0012, "mimbre", "#c9a368"); o.cinta([(0.0605, 0.004), (0.061, 0.030), (0.05, 0.0352)], 0.004, 0.0012, "mimbre", "#c9a368")


@que("campana_queso", "Campana de cristal con base de mármol", "carro de quesos y barra", 700, (0.30, 0.30, 0.25))
def campana_queso(o):
    o.revolucion([(0, 0.0), (0.143, 0.0), (0.150, 0.004), (0.150, 0.016), (0.145, 0.020), (0, 0.020)], "piedra_obj", 30, "#ece7dd", suave=50)
    o.revolucion([(0.130, 0.020), (0.132, 0.022), (0.130, 0.125), (0.105, 0.180), (0.050, 0.207), (0, 0.212)], "cristal", 28, suave=70)
    with o.en(0, 0, 0.210):
        o.revolucion([(0.010, 0.0), (0.008, 0.010), (0.016, 0.022), (0.014, 0.034), (0, 0.040)], "laton", 14)


@que("cuchillos_queso", "Tres cuchillos de queso con mango de olivo", "carro de quesos", 420)
def cuchillos_queso(o):
    for i, x in enumerate((-0.045, 0.0, 0.045)):
        with o.en(x, 0, 0.007, rz=(i - 1) * -4):
            o.barrido([(-0.105, 0.0, 0.007, 0.010), (-0.05, 0.001, 0.0085, 0.011), (-0.005, 0.001, 0.006, 0.009)], "madera_obj", color_="olivo"); o.barrido([(-0.006, 0.001, 0.0062, 0.0092), (0.004, 0.001, 0.0052, 0.0075)], "laton")
            o.barrido([[(0.003, 0.001, 0.004, 0.002), (0.03, 0.001, 0.016, 0.0016), (0.085, 0.001, 0.018, 0.0014), (0.095, 0.001, 0.014, 0.001)], [(0.003, 0.001, 0.004, 0.002), (0.02, 0.001, 0.009, 0.0016), (0.09, 0.001, 0.010, 0.0014), (0.115, 0.004, 0.001, 0.001)], [(0.003, 0.001, 0.004, 0.002), (0.02, 0.001, 0.012, 0.0022), (0.045, 0.001, 0.010, 0.0016), (0.065, 0.001, 0.001, 0.001)]][i], "acero_pulido")


@que("frutas_queso", "Uvas, higos y nueces para el queso", "carro de quesos", 1800)
def frutas_queso(o):
    o.extrusion(circulo(0.095, 22, 0.75), 0.012, "madera_obj", "olivo", bisel=0.003)
    r = np.random.default_rng(2)
    for i in range(26):
        a = i * 2.4; q = 0.042 * math.sqrt(i / 26)
        with o.en(-0.028 + q * math.cos(a), 0.012 + 0.85 * q * math.sin(a), 0.012 + 0.018 * max(0, 1 - i / 14)):
            o.esfera(0.0092, "comida_brillo", 7, 4, ("#5a2a4a", "#6b3658", "#4a2440")[i % 3])
    for i, (x, y) in enumerate(((0.050, 0.018), (0.040, -0.034))):
        with o.en(x, y, 0.012):
            o.revolucion([(0, 0), (0.016, 0.004), (0.021, 0.016), (0.013, 0.030), (0.004, 0.040), (0, 0.041)], "comida", 12, "#5b3b56") if i == 0 else o.revolucion([(0, 0), (0.016, 0.004), (0.021, 0.016), (0.0208, 0.018), (0.017, 0.0186), (0, 0.0184)], "comida_brillo", 14, ["#5b3b56"] * 4 + ["#f0dcc0", "#c8485a"])
    for i in range(6):
        with o.en(-0.02 + i * 0.014, -0.045 + 0.005 * (i % 2), 0.012, rz=i * 50):
            o.esfera(0.007, "comida", 7, 4, "#b98a5c", sx=1.3, sz=0.8)


@que("pan_campo", "Hogaza de campo con greca de harina", "carro de panes", 860)
def pan_campo(o):
    def f(u, v):
        a, b = 2 * PI * u, PI / 2 * v
        r = 0.125 * math.cos(b) ** 0.72
        z = 0.105 * math.sin(b) ** 0.85
        g = 0.006 * max(0.0, math.cos(a * 4 + v * 3.4)) ** 5 * math.sin(PI * v)
        return (r * math.cos(a) * (1 + g * 4), 0.84 * r * math.sin(a), max(0.0, z + g))
    A, B = np.array([0.62, 0.36, 0.16]), np.array([0.95, 0.88, 0.74])
    def c(P):
        a = np.arctan2(P[:, 1] / 0.84, P[:, 0]); v = np.clip(P[:, 2] / 0.105, 0, 1)
        k = np.clip(np.cos(a * 4 + np.arcsin(v) / (PI / 2) * 3.4), 0, 1) ** 3 * (v > 0.15)
        return A * (1 - k[:, None]) + B * k[:, None]
    o.rejilla(f, 48, 9, "comida", c, cierra_u=True)


@que("pan_focaccia", "Focaccia de romero y tomatitos", "carro de panes", 900)
def pan_focaccia(o):
    o.extrusion(rect_redondo(0.28, 0.20, 0.012), 0.014, "madera_obj", "olivo", bisel=0.003)
    with o.en(0, 0, 0.014):
        o.mullido(0.25, 0.17, 0.034, "comida", "#d9a35c", r=0.014, n=(5, 4, 1), infla=0.004, arruga=0.003)
        for i in range(12):
            x, y = -0.095 + (i % 4) * 0.063, -0.052 + (i // 4) * 0.052 + 0.008 * (i % 2)
            with o.en(x, y, 0.034):
                if i % 3 == 0:
                    o.esfera(0.010, "comida_brillo", 9, 5, "jitomate", sz=0.7, z=0.0025)
                else:
                    o.barrido([(-0.012, 0.004, 0.001, 0.001), (0, 0.006, 0.0032, 0.001), (0.014, 0.003, 0.001, 0.001)], "mate", color_="#4f6b3a")


@que("grisines", "Grisines en vaso de barro", "carro de panes y mesas", 700)
def grisines(o):
    o.revolucion([(0, 0), (0.034, 0), (0.038, 0.004), (0.041, 0.095), (0.038, 0.095), (0.035, 0.010), (0, 0.008)], "loza", 18, "#cfc3ab", suave=55)
    r = np.random.default_rng(6)
    for i in range(13):
        a = i * 2.4; q = 0.026 * math.sqrt(i / 13)
        h = r.uniform(0.205, 0.26)
        o.tubo([(q * math.cos(a) * 0.8, q * math.sin(a) * 0.8, 0.012), (q * math.cos(a) * 1.3, q * math.sin(a) * 1.3, 0.14), (q * math.cos(a) * 1.9 + r.uniform(-0.006, 0.006), q * math.sin(a) * 1.9, h)], [0.0036, 0.0048, 0.0034], "comida", 6, ("#c98f4c", "#d9a765", "#b97f3f")[i % 3])


@que("bolillitos", "Panecillos de tres masas en servilleta", "cajón del carro de panes", 1360)
def bolillitos(o):
    o.rejilla(lambda u, v: ((u - 0.5) * 0.30 * (1 - 0.06 * math.sin(PI * v)), (v - 0.5) * 0.24, 0.004 + 0.045 * (abs(2 * u - 1) ** 4 + abs(2 * v - 1) ** 4) + 0.004 * math.sin(u * 22 + v * 9)), 14, 10, "textil", BLANCO)
    for i in range(9):
        x, y = -0.072 + (i % 3) * 0.072, -0.056 + (i // 3) * 0.056
        with o.en(x, y, 0.006, rz=(i * 47) % 70 - 35):
            o.esfera(0.030, "comida", 9, 6, ("#c98a48", "#6f4326", "#dcae6c")[(i * 2) % 3], sy=0.80 + 0.12 * (i % 2), sz=0.78)
            with o.en(0, 0, 0.0455):
                o.barrido([(-0.018, -0.004, 0.0008, 0.0012), (0, 0.0012, 0.0045, 0.0016), (0.018, -0.004, 0.0008, 0.0012)], "comida", color_="#f0dfb8")


@que("mantequilla_molde", "Mantequilla en molde de ola con sal", "carro de panes y mesas", 420)
def mantequilla_molde(o):
    o.extrusion(rect_redondo(0.13, 0.085, 0.01), 0.010, "piedra_obj", "#4d4a46", bisel=0.002)
    with o.en(0, 0, 0.010):
        o.rejilla(lambda u, v: ((u - 0.5) * 0.09, (v - 0.5) * 0.050, 0.024 * (1 if 0 < u < 1 and 0 < v < 1 else 0) * (0.86 + 0.14 * math.sin(u * 6 * PI + v * 2))), 18, 6, "comida_brillo", "#f3dd96", suave=55)
        for i in range(9):
            with o.en(-0.03 + i * 0.0075, 0.006 * math.sin(i * 2.1), 0.0225):
                o.caja(0.0022, 0.0022, 0.0018, "comida", BLANCO)


@que("aceites_trio", "Tres aceites de oliva con vertedor", "carro de panes", 1300)
def aceites_trio(o):
    o.extrusion(rect_redondo(0.24, 0.085, 0.012), 0.012, "madera_obj", NOGAL, bisel=0.002)
    for i, c in enumerate(("#b9b04a", "#d9c06a", "#c9763a")):
        with o.en(-0.074 + i * 0.074, 0, 0.012):
            o.revolucion([(0, 0), (0.024, 0), (0.027, 0.004), (0.027, 0.09), (0.018, 0.118), (0.010, 0.130), (0.010, 0.152), (0.0125, 0.154), (0.0125, 0.159)], "vidrio_color", 16, "#e6ead8", suave=55)
            o.revolucion([(0, 0.004), (0.0240, 0.004), (0.0240, 0.074), (0, 0.074)], "liquido", 12, c)
            o.revolucion([(0.0275, 0.018), (0.0275, 0.066)], IMP, 10, arco_=(38, 142), uv=(lambda u: (u[2], u[1], u[0], u[3]))(ATLAS.uv(f"aceite{i}")))
            o.revolucion([(0.0095, 0.155), (0.0085, 0.164), (0.0040, 0.168)], "acero_pulido", 10); o.tubo([(0, 0, 0.166), (0, 0.006, 0.182), (0, 0.022, 0.196)], [0.0036, 0.0032, 0.0026], "acero_pulido", 6)


@que("sales_trio", "Tres sales de mar en cuencos de olivo", "carro de panes y mesas", 900)
def sales_trio(o):
    o.extrusion(rect_redondo(0.22, 0.075, 0.034, 5), 0.010, "madera_obj", "olivo", bisel=0.002)
    for i, c in enumerate(("#f6f3ec", "#e6b9a6", "#55585a")):
        with o.en(-0.068 + i * 0.068, 0, 0.010):
            o.revolucion([(0, 0), (0.018, 0), (0.028, 0.012), (0.030, 0.024), (0.027, 0.024), (0.024, 0.014)], "madera_obj", 18, "#a97645")
            o.revolucion([(0.0265, 0.018), (0.014, 0.0235), (0, 0.026)], "comida", 14, c)
    with o.en(0.088, 0.004, 0.036, rz=-20):
        o.barrido([(-0.03, 0.012, 0.0022, 0.002), (0.012, 0.002, 0.0022, 0.002), (0.02, 0, 0.0055, 0.0018, 0.001), (0.032, 0, 0.0015, 0.001)], "madera_obj", color_=NOGAL)


# ── Postres ───────────────────────────────────────────────────────────────────
pos = cosa("postres de carro")


@pos("tarta_limon", "Tarta de limón con merengue dorado", "carro de postres", 2000)
def tarta_limon(o):
    o.revolucion([(0, 0.002), (0.05, 0.0), (0.055, 0.02), (0.035, 0.05), (0.13, 0.062), (0.135, 0.066), (0, 0.066)], "porcelana", 26, suave=50)
    with o.en(0, 0, 0.066):
        o.revolucion([(0.098, 0.0), (0.112, 0.026), (0.108, 0.028), (0.102, 0.020)], "comida", 36, "#c98f4c"); o.revolucion([(0.104, 0.021), (0, 0.022)], "comida_brillo", 28, "#f2cf4e")
        for n, r in ((16, 0.088), (11, 0.060), (6, 0.032), (1, 0.0)):
            for i in range(n):
                a = 2 * PI * i / n + r * 30
                with o.en(r * math.cos(a), r * math.sin(a), 0.020):
                    o.revolucion([(0.0145, 0.0), (0.0135, 0.010), (0.006, 0.020), (0, 0.029)], "comida", 7, ["#faf3e2", "#faf3e2", "#e8c48a", "#b9793a"], suave=80)


@pos("milhojas", "Milhojas de vainilla en línea", "carro de postres", 1880)
def milhojas(o):
    o.extrusion(rect_redondo(0.30, 0.13, 0.008), 0.010, "piedra_obj", "#4d4a46", bisel=0.002)
    for i in range(4):
        with o.en(-0.105 + i * 0.07, 0, 0.010):
            for k in range(3):
                with o.en(0, 0, k * 0.021):
                    o.caja(0.045, 0.098, 0.007, "comida", ("#b9793a", "#c98a48", "#b9793a")[k], r=0.0012)
                    if k < 2:
                        for j in range(4):
                            with o.en(0, -0.036 + j * 0.024, 0.0065):
                                o.revolucion([(0.012, 0.0), (0.0135, 0.007), (0.011, 0.0145)], "comida_brillo", 7, "#f6e6b8", sy=0.9)
            with o.en(0, 0, 0.049):
                o.caja(0.044, 0.097, 0.0015, "comida", "#faf5ea")
                with o.en(0, 0.02 * (-1) ** i, 0.0015):
                    o.esfera(0.0065, "comida_brillo", 8, 5, "#b01e34")


@pos("opera", "Pastel de cacao en capas con hoja de oro", "carro de postres", 520)
def opera(o):
    o.extrusion(rect_redondo(0.24, 0.17, 0.006), 0.008, "plata", bisel=0.002)
    for k, (c, h) in enumerate((("#5a3524", 0.012), ("#d9b98a", 0.006), ("#5a3524", 0.012), ("#3b1f14", 0.006), ("#5a3524", 0.012))):
        z = 0.008 + sum((0.012, 0.006, 0.012, 0.006, 0.012)[:k])
        with o.en(0, 0, z):
            o.caja(0.20, 0.13, h, "comida", c)
    with o.en(0, 0, 0.056):
        o.caja(0.202, 0.132, 0.004, "comida_brillo", "#24120c", r=0.0015)
        for i in range(10):
            with o.en(-0.08 + (i % 5) * 0.04, -0.032 + (i // 5) * 0.064, 0.0042, rz=i * 37):
                o.extrusion([(-0.007, -0.005), (0.006, -0.007), (0.008, 0.004), (-0.004, 0.007)], 0.0004, "laton")


@pos("macarons_torre", "Torre de macarrones pastel", "carro de postres", 3240)
def macarons_torre(o):
    o.revolucion([(0, 0.002), (0.075, 0.0), (0.080, 0.006), (0.078, 0.012), (0, 0.012)], "plata", 26)
    o.revolucion([(0.050, 0.012), (0.008, 0.20), (0, 0.21)], "comida", 14, "#efe2c8")
    k = 0
    for f in range(5):
        r, z, n = 0.063 - f * 0.0115, 0.022 + f * 0.040, 9 - f * 2 if f < 4 else 3
        for i in range(n):
            a = 2 * PI * (i + 0.5 * (f % 2)) / n; k += 1
            with o.en(r * math.cos(a), r * math.sin(a), z, rz=math.degrees(a) - 90, rx=-76):
                c = ("#e8c2b8", "#cfd8b8", "#e8d9a8", "#c9b2a0", "#cfd6dc")[k % 5]
                for s in (0, 1):
                    with o.en(0, 0, s * 0.011):
                        o.revolucion([(0.0165, 0.0), (0.0178, 0.003), (0.0150, 0.0075), (0, 0.0085)] if s else [(0, -0.0015), (0.0150, 0.0), (0.0178, 0.004), (0.0165, 0.007)], "comida", 9, c, suave=70)
                o.revolucion([(0.0160, 0.0065), (0.0160, 0.0115)], "comida_brillo", 9, "#f3e7d0")


@pos("copa_mousse", "Copitas de mousse de coco y maracuyá", "carro de postres", 1700)
def copa_mousse(o):
    for i in range(4):
        with o.en(-0.105 + i * 0.07, 0.012 * (-1) ** i, 0):
            o.revolucion([(0, 0.0), (0.024, 0.0), (0.025, 0.002), (0.005, 0.008), (0.005, 0.022), (0.028, 0.040), (0.031, 0.085), (0.029, 0.085), (0.025, 0.042), (0, 0.030)], "cristal", 16)
            o.revolucion([(0, 0.032), (0.0245, 0.043), (0.0275, 0.068), (0, 0.068)], "comida", 14, "#f8f0de"); o.revolucion([(0.0278, 0.068), (0.0282, 0.073), (0, 0.075)], "comida_brillo", 14, "#f0a83a")
            with o.en(0.006, 0, 0.074, rz=40 * i):
                o.barrido([(0, 0, 0.002, 0.001), (0.010, 0.004, 0.007, 0.001), (0.022, 0.002, 0.001, 0.001)], "mate", color_="#5a8f4a")


@pos("fruta_glaseada", "Frutas de la isla glaseadas en compotera", "carro de postres", 2020)
def fruta_glaseada(o):
    o.revolucion([(0, 0.002), (0.045, 0.0), (0.050, 0.008), (0.014, 0.020), (0.012, 0.055), (0.050, 0.075), (0.110, 0.095), (0.108, 0.100), (0.048, 0.082), (0, 0.080)], "plata", 28, suave=55)
    P = [("#d8483c", 0.020), ("#e8a23a", 0.024), ("#a9c47a", 0.021), ("#5a2a4a", 0.019), ("#f0cf5a", 0.022)]
    for i in range(14):
        a = i * 2.4; q = 0.070 * math.sqrt(i / 14); c, r = P[i % 5]
        with o.en(q * math.cos(a), q * math.sin(a), 0.088 + 0.030 * (1 - i / 14)):
            o.esfera(r, "comida_brillo", 9, 6, c, sz=0.92)
            with o.en(0, 0, r * 1.8):
                o.tubo([(0, 0, 0), (0.002, 0.001, 0.009)], 0.0012, "mate", 4, "#5a4030")


# ── Café y digestivos ─────────────────────────────────────────────────────────
caf = cosa("café y digestivos")


@caf("sifon_cafe", "Cafetera de sifón con lámpara de alcohol", "carro de café", 1300)
def sifon_cafe(o):
    o.extrusion(rect_redondo(0.17, 0.12, 0.012), 0.016, "madera_obj", NOGAL, bisel=0.003)
    o.tubo([(-0.065, 0, 0.012), (-0.065, 0, 0.30)], 0.0055, "laton", 8); o.tubo([(-0.065, 0, 0.205), (-0.018, 0, 0.205)], 0.0045, "laton", 6)
    with o.en(0.02, 0, 0):
        o.revolucion([(0.022, 0.016), (0.024, 0.020), (0.020, 0.042), (0.008, 0.048), (0.006, 0.056)], "laton", 14); o.revolucion([(0, 0.054), (0.005, 0.062), (0.0035, 0.074), (0, 0.086)], "luz_vela", 8)
        o.revolucion([(0, 0.092), (0.030, 0.100), (0.048, 0.130), (0.044, 0.165), (0.020, 0.190), (0.019, 0.215)], "cristal", 20, suave=70); o.revolucion([(0, 0.094), (0.028, 0.102), (0.045, 0.130), (0, 0.131)], "liquido", 16, "cafe")
        o.revolucion([(0.018, 0.196), (0.022, 0.198), (0.022, 0.216), (0.018, 0.218)], "laton", 16)
        o.revolucion([(0.016, 0.216), (0.038, 0.236), (0.044, 0.262), (0.044, 0.335), (0.041, 0.335)], "cristal", 20, suave=70)


@caf("prensa_cafe", "Prensa francesa de latón y nogal", "carro de café y mesas", 1100)
def prensa_cafe(o):
    o.revolucion([(0.045, 0.006), (0.045, 0.170), (0.047, 0.176)], "cristal", 20); o.revolucion([(0, 0.008), (0.0435, 0.008), (0.0435, 0.128), (0, 0.128)], "liquido", 18, "cafe")
    for z in (0.004, 0.090, 0.150):
        o.revolucion([(0.0455, z), (0.0475, z + 0.001), (0.0475, z + 0.009), (0.0455, z + 0.010)], "laton", 20)
    for k in range(4):
        a = PI / 4 + k * PI / 2
        o.tubo([(0.0525 * math.cos(a), 0.0525 * math.sin(a), 0.0), (0.048 * math.cos(a), 0.048 * math.sin(a), 0.012), (0.048 * math.cos(a), 0.048 * math.sin(a), 0.158)], 0.0032, "laton", 5)
    o.revolucion([(0.049, 0.172), (0.050, 0.176), (0.044, 0.186), (0.006, 0.192), (0.0026, 0.194), (0.0026, 0.236), (0.010, 0.240), (0.012, 0.250), (0, 0.258)], "laton", 18, suave=55)
    o.tubo(curva([(0.047, 0, 0.150), (0.090, 0, 0.145), (0.092, 0, 0.06), (0.047, 0, 0.045)], 3), 0.0075, "madera_obj", 7, NOGAL, aplasta=0.7)


@caf("digestivos_trio", "Tres licores de la casa en botella tallada", "carro de café y digestivos", 1500)
def digestivos_trio(o):
    for i, (c, h) in enumerate((("#8a4a16", 0.15), ("#e2c25a", 0.17), ("#6a2436", 0.14))):
        with o.en(-0.105 + i * 0.105, 0, 0, rz=22 * i):
            s = 0.038 - 0.003 * (i == 1)
            o.revolucion([(0, 0), (s - 0.003, 0), (s, 0.005), (s * 0.92, h * 0.5), (s, h), (0.017, h + 0.026), (0.0135, h + 0.055), (0.018, h + 0.062)], "vidrio_color", (8, 6, 10)[i], "#e8ebe6", suave=15)
            o.revolucion([(0, 0.005), (s * 0.90, 0.006), (s * 0.84, h * 0.5), (s * 0.90, h * 0.80), (0, h * 0.80)], "liquido", (8, 6, 10)[i], c, suave=15)
            with o.en(0, 0, h + 0.060):
                o.revolucion([(0.008, 0.0), (0.018, 0.010), (0.020, 0.026), (0.010, 0.040), (0, 0.042)], "cristal", 6, suave=10) if i != 1 else o.esfera(0.018, "cristal", 10, 6, z=0.016)
            o.tubo([(0.0165 * math.cos(a), 0.0165 * math.sin(a), h + 0.034 - 0.004 * math.cos(a)) for a in np.linspace(0, 2 * PI, 12, endpoint=False)], 0.0011, "laton", 4, cerrado=True)
            with o.en(0, s * 0.90, h * 0.62, rx=90, rz=180):
                o.extrusion(rect_redondo(0.034, 0.018, 0.006), 0.0018, "laton")


@caf("copitas_licor", "Seis copitas de licor en charola redonda", "carro de café y digestivos", 1580)
def copitas_licor(o):
    o.revolucion([(0, 0.002), (0.115, 0.0), (0.125, 0.010), (0.122, 0.011), (0.112, 0.005), (0, 0.005)], "plata", 28)
    for i in range(6):
        a = i * PI / 3
        with o.en(0.078 * math.cos(a), 0.078 * math.sin(a), 0.005):
            o.revolucion([(0, 0), (0.019, 0.0), (0.020, 0.002), (0.004, 0.007), (0.0032, 0.045), (0.013, 0.056), (0.0165, 0.080), (0.0155, 0.105), (0.0143, 0.105), (0.0150, 0.080), (0, 0.056)], "cristal", 12, suave=60)


@caf("chocolates_caja", "Chocolates de la casa en cajita de nogal", "carro de café y atril de salida", 1500)
def chocolates_caja(o):
    for x, y, a, b in ((0, -0.066, 0.20, 0.007), (0, 0.066, 0.20, 0.007), (-0.0965, 0, 0.007, 0.139), (0.0965, 0, 0.007, 0.139)):
        with o.en(x, y, 0):
            o.caja(a, b, 0.032, "madera_obj", NOGAL, r=0.0012)
    o.caja(0.19, 0.13, 0.005, "papel", "#efe6d0")
    for i in range(15):
        with o.en(-0.074 + (i % 5) * 0.037, -0.040 + (i // 5) * 0.040, 0.005):
            c = ("#3b1f14", "#6b3a22", "#efe0c4")[(i * 2 + i // 5) % 3]
            if i % 3 == 0:
                o.esfera(0.0125, "comida_brillo", 9, 6, c, sz=0.85)
            elif i % 3 == 1:
                o.caja(0.023, 0.023, 0.016, "comida_brillo", c, r=0.003)
                with o.en(0, 0, 0.016, rz=45):
                    o.caja(0.020, 0.0015, 0.0008, "laton")
            else:
                o.revolucion([(0.012, 0.0), (0.012, 0.010), (0.008, 0.018), (0, 0.020)], "comida_brillo", 10, c)


@caf("petits_piso", "Petits fours en platón de tres pisos", "carro de café y té de la tarde", 3200)
def petits_piso(o):
    o.tubo([(0, 0, 0.0), (0, 0, 0.36)], 0.0042, "laton", 7); o.tubo([(0.026 * math.cos(a), 0, 0.382 + 0.026 * math.sin(a)) for a in np.linspace(0, 2 * PI, 14, endpoint=False)], 0.0032, "laton", 5, cerrado=True)
    for z, r, n in ((0.012, 0.135, 11), (0.145, 0.108, 8), (0.265, 0.080, 6)):
        o.revolucion([(0, z), (r * 0.8, z), (r, z + 0.008), (r + 0.002, z + 0.011), (r * 0.8, z + 0.005), (0, z + 0.004)], "porcelana", 26); o.revolucion([(r + 0.0015, z + 0.0085), (r + 0.003, z + 0.0105), (r + 0.001, z + 0.0125)], "laton", 26)
        for i in range(n):
            a = 2 * PI * i / n
            with o.en(r * 0.70 * math.cos(a), r * 0.70 * math.sin(a), z + 0.005, rz=math.degrees(a)):
                q = (i + n) % 4
                if q == 0:
                    o.revolucion([(0.013, 0), (0.0175, 0.010), (0.016, 0.011), (0, 0.010)], "comida", 10, "#c98f4c"); o.esfera(0.0105, "comida_brillo", 8, 5, "#b01e34", sz=0.8, z=0.014)
                elif q == 1:
                    o.caja(0.027, 0.027, 0.018, "comida_brillo", "#ecc9c0", r=0.003)
                elif q == 2:
                    o.caja(0.036, 0.018, 0.012, "comida", "#c98a48", r=0.004)
                    with o.en(0, 0, 0.0115):
                        o.caja(0.032, 0.015, 0.0025, "comida_brillo", "#2f1810", r=0.001)
                else:
                    o.revolucion([(0.0145, 0), (0.0145, 0.014), (0.012, 0.017), (0, 0.018)], "comida_brillo", 10, "#cfd8a8")
    o.revolucion([(0.05, 0.0), (0.05, 0.003), (0.006, 0.013)], "laton", 18)
