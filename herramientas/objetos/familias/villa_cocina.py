# RLR · Isla La Encantada — Ricardo López Reyero
# Familia VILLA, segunda parte: la cocina de verdad (aparatos, despensa, fruta, trapos, hierbas), el bar de casa,
# la mesa vestida y lo que usa el mayordomo. La batería de cocina profesional y la vajilla se reúsan de «mesa».
import math

import numpy as np

from lib import PI, arco, circulo, curva, mezcla, rect_redondo
from familias import villa_forma as F
from familias.mesa import ATLAS as ATLAS_MESA
from familias.villa import ATLAS, IMP, _cera, _cosa, _cuerpo, _de_pie, _hoja, _impresa, _libro, _maceta

_RLR = "Ricardo López Reyero"
coc = _cosa("cocina de villa")
CRUDO, HUMO, SALVIA, BARRO, TINTA = "#e0d8c8", "#cdc3b0", "#93a398", "#a9694c", "#33464f"      # la vajilla de la casa: cinco vidriados


@coc("llave_cocina", "Llave de cocina de cuello alto", "tarja de la cocina", 400, (0.056, 0.24, 0.42))
def llave_cocina(o):                                            # sin manija: se abre con dos palanquitas (web/mundo/js/edificios/capa_agua.js)
    _cuerpo(o, [(0.027, 0), (0.028, 0.003), (0.0265, 0.006), (0.0195, 0.008), (0.0190, 0.062), (0.0165, 0.068), (0.0125, 0.072)], "laton", 14)
    F.hilo(o, [(0, 0, 0.05), (0, 0, 0.18), (0, 0, 0.31), (0, 0.021, 0.372), (0, 0.062, 0.406), (0, 0.10, 0.412), (0, 0.138, 0.404), (0, 0.178, 0.37), (0, 0.198, 0.31), (0, 0.199, 0.262)], 0.0108, "laton", 8, n=1)
    with o.en(0, 0.199, 0.236): _cuerpo(o, [(0.0098, 0.0005), (0.0128, 0), (0.0136, 0.004), (0.0136, 0.026), (0.0118, 0.031)], "laton", 10)
    if o.fino:
        for z in (0.012, 0.0585):
            with o.en(0, 0, z): F.aro(o, 0.0193, 0.0007, "laton", 14, 4)
        with o.en(0, 0.199, 0.2365): o.cilindro(0.0095, 0.0006, "laton", 12)


@coc("jabon_platos", "Dosificador de jabón y cepillo de cerdas", "junto a la tarja", 640)
def jabon_platos(o):
    _cuerpo(o, [(0.029, 0), (0.0335, 0.0015), (0.0355, 0.006), (0.0355, 0.104), (0.031, 0.117), (0.018, 0.124), (0.0145, 0.130), (0.0145, 0.140)], "vidrio_color", 14, "#8a5a2c")
    _cuerpo(o, [(0.031, 0.003), (0.0325, 0.006), (0.0325, 0.085), (0, 0.085)], "liquido", 10, "#b98a45")
    with o.en(0, 0, 0.138): _cuerpo(o, [(0.0162, 0), (0.0166, 0.002), (0.0166, 0.012), (0.006, 0.014), (0.0052, 0.016), (0.0052, 0.030), (0.0085, 0.031), (0.0085, 0.037), (0, 0.038)], "laton", 10)
    F.hilo(o, [(0, 0.004, 0.1725), (0, 0.024, 0.1735), (0, 0.042, 0.171), (0, 0.047, 0.161)], [0.0052, 0.0046, 0.0040, 0.0034], "laton", 6, n=1)
    o.revolucion([(0.0372, 0.030), (0.0372, 0.072)], IMP, 6 if o.fino else 3, arco_=(57, 123), uv=ATLAS.uv("marca_jabon"))
    with o.en(0.1, 0, 0):
        F.vasija(o, [(0.030, 0), (0.038, 0.002), (0.0455, 0.012), (0.0475, 0.018)], 0.004, "loza", 14, CRUDO, 0.005)
        with o.en(0, 0, 0.0055):
            if o.fino:                                                                  # cerdas de fibra, una por una
                for i in range(210):
                    q, a = 0.0262 * math.sqrt((i + 0.5) / 210), i * 2.39996 + 0.05 * F.azar(i); x, y = math.cos(a), math.sin(a)
                    o.tubo([(x * q * 0.92, y * q * 0.92, 0.028), (x * q * 1.14 + 0.002 * (F.azar(i, 1) - 0.5), y * q * 1.14 + 0.002 * (F.azar(i, 2) - 0.5), 0.0005 + 0.0016 * F.azar(i, 3))], [0.0010, 0.0007], "mate", 3, ("#d9c8a0", "#c7b488", "#e6d8b6")[i % 3], tapas=False)
            else: _cuerpo(o, [(0.029, 0.001), (0.026, 0.027)], "mate", 10, "#d5c49c"); 
            with o.en(0, 0, 0.026): _cuerpo(o, [(0.026, 0), (0.0295, 0.002), (0.0295, 0.011), (0.024, 0.018), (0.013, 0.025), (0.0095, 0.036), (0.0125, 0.052), (0.0105, 0.061), (0, 0.064)], "madera_obj", 12, "olivo")


@coc("escurridor", "Escurridor de latón con platos y copas", "a un lado de la tarja", 1320, (0.44, 0.3, 0.27))
def escurridor(o):
    for z, r in ((0.02, 0.0032), (0.1, 0.0042)):
        o.tubo([(x, y, z) for x, y in rect_redondo(0.436, 0.296, 0.035, 6 if o.fino else 2)], r, "laton", 4 if not o.fino else 6, cerrado=True)
    for i in range(13 if o.fino else 7):
        with o.en(-0.18 + i * (0.03 if o.fino else 0.06), 0, 0):
            F.hilo(o, [(0, -0.148, 0.1), (0, -0.147, 0.05), (0, -0.138, 0.023), (0, -0.12, 0.02), (0, 0.12, 0.02), (0, 0.138, 0.023), (0, 0.147, 0.05), (0, 0.148, 0.1)] if o.fino else [(0, -0.148, 0.1), (0, -0.14, 0.022), (0, 0.14, 0.022), (0, 0.148, 0.1)], 0.0021, "laton", 3, n=1, tapas=False)
    for sx in (-1, 1):
        for sy in (-1, 1):
            with o.en(sx * 0.2, sy * 0.13, 0): o.cilindro(0.007, 0.018, "satinado", 7, "#3a3a3a")
    for i in range(4):
        with o.en(-0.15 + i * 0.058, 0.004 * (i % 2), 0.024, ry=79 + 3 * (i % 3)):
            with o.en(-0.120, 0, 0): F.plato(o, 0.24, 0.020, "loza", (SALVIA, CRUDO, CRUDO, HUMO)[i], 16)
    for i in range(2):
        with o.en(0.14, -0.06 + i * 0.12, 0.13, rx=180 + 3 * i):
            F.vasija(o, [(0.026, 0), (0.0295, 0.002), (0.0325, 0.03), (0.0375, 0.1)], 0.0018, "cristal", 12, None, 0.010)


@coc("cafetera_casa", "Cafetera de espresso para casa", "estación de café de la cocina", 1150, (0.3, 0.40, 0.38))
def cafetera_casa(o):
    c = "#dcd5c6"
    F.bloque(o, 0.28, 0.34, 0.052, 0.016, "acero_cepillado", None, 0.004, 2)
    with o.en(0, -0.088, 0.05): F.bloque(o, 0.27, 0.156, 0.25, 0.022, "satinado", c, 0.004, 3)
    with o.en(0, 0.0, 0.272): F.bloque(o, 0.28, 0.33, 0.082, 0.030, "satinado", c, 0.010, 3, fondo=True)
    with o.en(0, -0.01, 0.353): F.apila(o, [(0.25, 0.28, 0.02, 0), (0.254, 0.284, 0.022, 0.003), (0.254, 0.284, 0.022, 0.012), (0.250, 0.280, 0.020, 0.014), (0.244, 0.274, 0.018, 0.014), (0.242, 0.272, 0.017, 0.005)], "acero_cepillado", None, 2)   # el calientatazas
    with o.en(0, 0.075, 0.0505):                                                        # rejilla de goteo
        F.bloque(o, 0.236, 0.158, 0.006, 0.008, "satinado", "#1e1e20", 0.001, 2)
        for i in range(17 if o.fino else 5):
            with o.en(-0.108 + i * (0.0135 if o.fino else 0.0540), 0, 0.0058): o.caja(0.0055 if o.fino else 0.018, 0.146, 0.0024, "acero_cepillado")
        with o.en(0, 0, 0): 
            for s in (-1, 1):
                with o.en(0, s * 0.0755, 0.0056): o.caja(0.23, 0.005, 0.003, "acero_cepillado") if o.fino else None
    with o.en(0, 0.075, 0.222):                                                         # grupo y portafiltro
        _cuerpo(o, [(0.031, 0.022), (0.040, 0.024), (0.0405, 0.034), (0.036, 0.040), (0.034, 0.052)], "acero_pulido", 16)
        _cuerpo(o, [(0.012, -0.004), (0.028, 0), (0.0335, 0.004), (0.0345, 0.024)], "acero_pulido", 16)
        F.hilo(o, [(0, 0.032, 0.013), (0, 0.055, 0.012), (0, 0.066, 0.011)], [0.0075, 0.0062, 0.0075], "acero_pulido", 6, n=1)
        F.hilo(o, [(0, 0.064, 0.011), (0, 0.075, 0.0105), (0, 0.12, 0.006), (0, 0.150, 0.003), (0, 0.158, 0.002)], [0.0098, 0.0118, 0.0112, 0.0128, 0.0085], "madera_obj", 7, "nogal", 1)
        for s in (-1, 1) if o.fino else (): F.hilo(o, [(0, 0, -0.001), (s * 0.007, 0, -0.009), (s * 0.0095, 0, -0.017)], 0.0040, "acero_pulido", 5, n=1)
    F.hilo(o, [(0.112, 0.10, 0.275), (0.115, 0.118, 0.245), (0.117, 0.135, 0.18), (0.112, 0.146, 0.115)], [0.0042, 0.0036, 0.0036, 0.0030], "acero_pulido", 6, n=1)
    with o.en(0.1165, 0.133, 0.19, rx=8): o.cilindro(0.006, 0.03, "satinado", 7, "#232325", fondo=True)
    for x in (-0.095, -0.058):
        with o.en(x, 0.1645, 0.312, rx=-90): _cuerpo(o, [(0.0145, 0), (0.0120, 0.0135), (0, 0.0142)], "laton", 7) if not o.fino else _cuerpo(o, [(0.0145, 0), (0.0145, 0.004), (0.0125, 0.0055), (0.012, 0.0125), (0.0108, 0.014), (0, 0.0142)], "laton", 11)
    with o.en(0.055, 0.1645, 0.312, rx=-90):                                            # manómetro
        _cuerpo(o, [(0.026, 0), (0.0268, 0.004), (0.0258, 0.007), (0.0225, 0.007), (0.0225, 0.0052)], "laton", 16)
        with o.en(0, 0, 0.0054, rz=180): o.extrusion(circulo(0.0225, 32 if o.fino else 14), 0.0002, IMP, uv=ATLAS.uv("esfera_bar"))
    for i in range(3):
        with o.en(-0.08 + i * 0.078, -0.035 + 0.006 * (i % 2), 0.3585): _taza(o, 0.052, 0.062, 0.040, (CRUDO, BARRO, CRUDO)[i], gira=40 + 50 * i, seg=11 if o.fino else 9, asa=o.fino)
    if o.fino:
        for sx in (-1, 1):
            for sy in (-1, 1):
                with o.en(sx * 0.12, sy * 0.15, 0): o.cilindro(0.012, 0.0012, "satinado", 8, "#1e1e20")


def _taza(o, alto, boca, base, c, gira=0, seg=13, asa=True, dentro=None):
    """Taza de gres: pared con curva, pie que se angosta, labio redondo y su oreja."""
    with o.en(rz=gira):
        F.vasija(o, [(base * 0.40, 0), (base * 0.46, 0.0015), (base * 0.5 + (boca - base) * 0.28, alto * 0.22), (boca * 0.492, alto * 0.60), (boca * 0.5, alto - 0.0015)], 0.0032, "loza", seg, c, 0.006, dentro=dentro)
        if asa: F.oreja(o, boca * 0.485, alto * 0.24, alto * 0.80, boca * 0.31, 0.0036, "loza", c, 0.75)


@coc("tostador", "Tostador de dos rebanadas con pan", "barra de la cocina", 560, (0.3, 0.18, 0.24))
def tostador(o):
    c = "#a9b3aa"
    F.apila(o, [(0.246, 0.126, 0.040, 0), (0.262, 0.142, 0.046, 0.004), (0.262, 0.142, 0.046, 0.014)], "satinado", "#232325", 4)
    F.apila(o, [(0.268, 0.148, 0.050, 0.013), (0.288, 0.168, 0.060, 0.020), (0.292, 0.172, 0.062, 0.06), (0.290, 0.170, 0.061, 0.130), (0.280, 0.160, 0.056, 0.160), (0.258, 0.138, 0.046, 0.176), (0.236, 0.116, 0.036, 0.180)], "brillo", c, 4)
    for y in (-0.030, 0.030):
        with o.en(0, y, 0.1802): F.bloque(o, 0.158, 0.030, 0.0016, 0.010, "acero_pulido", None, 0.0007, 2, abajo=False)
        with o.en(0, y, 0.1822): o.extrusion(rect_redondo(0.146, 0.020, 0.006, 3), 0.0002, "satinado", "#161617")
        with o.en(0.003 * y / 0.03, y, 0.145, rx=2.5 * y / 0.03): _rebanada(o, 0.108, 0.094, 0.0125, True)
    with o.en(0.146, 0, 0.098):
        with o.en(-0.0015, 0, 0.0): o.caja(0.003, 0.009, 0.066, "satinado", "#161617")
        with o.en(0.010, 0, 0.044): F.bloque(o, 0.022, 0.036, 0.010, 0.004, "satinado", "#232325", 0.0025, 1, fondo=True)
    with o.en(0.1445, 0.032, 0.055, ry=90): _cuerpo(o, [(0.0125, 0), (0.0120, 0.009), (0.0105, 0.0105), (0, 0.0108)], "acero_cepillado", 12)


def _rebanada(o, w, h, g, tostada=False):
    """Rebanada de pan de caja parada, viendo a ±Y: copete en dos lomos, corteza oscura y migaja clara."""
    m = 40 if o.fino else 12; P = []
    for i in range(m):
        a = 2 * PI * i / m; x, z = math.cos(a), math.sin(a); e = 0.42 if z < 0 else 0.62
        x = math.copysign(abs(x) ** e, x) * w / 2 * (1.0 if z > 0.15 else 0.94); z = math.copysign(abs(z) ** (e if z < 0 else 0.55), z)
        P.append((x, h * 0.5 + h * 0.46 * z - (0.004 * math.exp(-(x / 0.012) ** 2) if z > 0 else 0)))
    corteza, miga = ("#8f5a2c", "#d5a45e") if tostada else ("#9a6534", "#eedcb6")
    with o.en(rx=90):
        with o.en(0, 0, -g / 2):
            q = np.array([(x, z, y) for y in (0.0008, g - 0.0008) for x, z in P]); T = [t for i in range(m) for j in [(i + 1) % m] for t in ((i, j, m + j), (i, m + j, m + i))]
            o.malla(q, np.array(T), "comida", corteza, 60)
            for y, s in ((0.0, 1), (g, -1)):                                            # la cara, dorada hacia la orilla
                if not o.fino:
                    T = np.array([(0, i, i + 1) for i in range(1, m - 1)]); o.malla(np.array([(x, z, y) for x, z in P]), T if s < 0 else T[:, [0, 2, 1]], "comida", mezcla(corteza, miga, 0.85), 0); continue
                an = [(x * k, h * 0.5 + (z - h * 0.5) * k, abs(y - (0.0008 if k == 1 else 0))) for k in (1.0, 0.93, 0.6) for x, z in P] + [(0, h * 0.5, y)]
                T = [t for r in range(2) for i in range(m) for j in [(i + 1) % m] for t in ((r * m + i, r * m + j, (r + 1) * m + j), (r * m + i, (r + 1) * m + j, (r + 1) * m + i))] + [(2 * m + i, 2 * m + (i + 1) % m, 3 * m) for i in range(m)]
                T = np.array(T); C = [mezcla(corteza, miga, k) for k in (0.1, 0.8, 1.0) for _ in range(m)] + [mezcla(miga, "#fff2d0", 0.15 if not tostada else 0)]
                o.malla(np.array(an), T if s < 0 else T[:, [0, 2, 1]], "comida", np.array(C), 60)


@coc("tetera_estufa", "Tetera de cobre para la estufa", "parrilla de la cocina", 620, (0.26, 0.19, 0.25))
def tetera_estufa(o):
    _cuerpo(o, [(0.078, 0), (0.088, 0.002), (0.0945, 0.011), (0.0955, 0.03), (0.090, 0.066), (0.074, 0.100), (0.052, 0.122), (0.0445, 0.127), (0.0445, 0.130)], "cobre", 20)
    _cuerpo(o, [(0.0465, 0.128), (0.0470, 0.131), (0.043, 0.136), (0.028, 0.143), (0.008, 0.147)], "cobre", 16)
    _cuerpo(o, [(0.005, 0.146), (0.0062, 0.150), (0.0125, 0.156), (0.0135, 0.163), (0.010, 0.170), (0, 0.172)], "madera_obj", 9, "ebano")
    F.hilo(o, [(0.072, 0, 0.040), (0.098, 0, 0.058), (0.115, 0, 0.088), (0.128, 0, 0.120), (0.146, 0, 0.143)], [0.020, 0.0165, 0.0125, 0.0100, 0.0092], "cobre", 8, n=1)
    F.hilo(o, [(-0.062, 0, 0.112), (-0.074, 0, 0.150), (-0.070, 0, 0.196), (-0.046, 0, 0.226), (0, 0, 0.238), (0.040, 0, 0.226), (0.060, 0, 0.196), (0.060, 0, 0.150), (0.052, 0, 0.120)], 0.0040, "laton", 5, n=1)
    F.hilo(o, [(-0.050, 0, 0.2235), (-0.03, 0, 0.234), (0, 0, 0.2385), (0.03, 0, 0.232), (0.046, 0, 0.2215)], [0.0075, 0.0098, 0.0102, 0.0098, 0.0075], "madera_obj", 10 if o.fino else 7, "ebano", 1)
    if o.fino:
        with o.en(0.1462, 0, 0.1432, ry=51): F.torno(o, [(0.0076, 0.0004), (0, 0.0002)], "madera_obj", 12, "#1c120c"); F.aro(o, 0.0088, 0.0011, "cobre", 16, 5)      # la boca del pico, abierta
        with o.en(0, 0, 0.0145): F.aro(o, 0.0952, 0.001, "cobre", 24, 4)
        for x in (-0.066, 0.056):
            with o.en(x, 0.004, 0.128, rx=-90): o.cilindro(0.0036, 0.002, "laton", 8, bisel=0.0006)


@coc("batidora_pedestal", "Batidora de pedestal", "barra de la cocina", 900, (0.23, 0.37, 0.36))
def batidora_pedestal(o):
    c = "#d9cdb8"
    F.apila(o, [(0.19, 0.335, 0.085, 0), (0.202, 0.347, 0.092, 0.004), (0.204, 0.349, 0.093, 0.016), (0.196, 0.341, 0.089, 0.026), (0.176, 0.321, 0.079, 0.031)], "brillo", c, 4)
    F.apila(o, [(0.118, 0.120, 0.042, 0.026, 0, -0.105), (0.098, 0.098, 0.038, 0.050, 0, -0.112), (0.088, 0.086, 0.036, 0.120, 0, -0.118), (0.090, 0.096, 0.036, 0.195, 0, -0.112), (0.100, 0.128, 0.040, 0.245, 0, -0.098)], "brillo", c, 3, tapa=False)
    def cabeza(u, v):                                                                   # cuerpo de motor: ancho atrás, se afila al frente
        a, y = 2 * PI * u, -0.176 + 0.345 * v; w = 0.0575 * (1 - max(0.0, (0.10 - v) / 0.10) ** 2.4 * 0.9) ** 0.5 * (1 - 0.18 * v) * (1 - max(0.0, (v - 0.92) / 0.08) ** 2.6 * 0.92) ** 0.5
        k = 0.88; x, z = math.copysign(abs(math.cos(a)) ** k, math.cos(a)), math.copysign(abs(math.sin(a)) ** k, math.sin(a))
        return (w * x, y, 0.294 + w * 1.06 * z - 0.010 * v)
    F.tela(o, cabeza, np.linspace(0, 1, 37 if o.fino else 15), np.linspace(0, 1, 41 if o.fino else 11) if o.fino else [0, 0.02, 0.06, 0.14, 0.4, 0.75, 0.92, 0.965, 1], "brillo", c, voltea=True)
    for s in (0.0, 1.0):
        p = cabeza(0, s)
        with o.en(0, p[1], 0.294 - 0.010 * s, rx=90 if s == 0 else -90): _cuerpo(o, ([(0.0215, -0.008), (0.0218, 0.0050), (0.0205, 0.0068), (0.0165, 0.0072), (0.0160, 0.0062), (0, 0.0062)] if o.fino else [(0.0215, -0.001), (0.0205, 0.004), (0, 0.0055)]) if s else [(0.022, -0.002), (0, 0.001)], "acero_pulido" if s else "brillo", 12, None if s else c)
    if o.fino:                                                                          # la banda de acero que rodea la cabeza
        o.tubo([(lambda p: (p[0] * 1.006, p[1], 0.294 + (p[2] - 0.294) * 1.006 - 0.0))(cabeza(u, 0.62)) for u in np.linspace(0, 1, 41)[:-1]], 0.0016, "acero_pulido", 5, cerrado=True)
        with o.en(0, 0, 0): F.hilo(o, [(-0.0545, y, 0.294 - 0.010 * v) for y, v in ((-0.12, 0.16), (-0.03, 0.42), (0.06, 0.68), (0.115, 0.84))], 0.0013, "acero_pulido", 4, n=1)
    with o.en(0.056, -0.055, 0.292, ry=90): _cuerpo(o, [(0.011, -0.004), (0.0105, 0.009), (0.0085, 0.012), (0, 0.0125)], "acero_pulido", 10)
    with o.en(0, 0.075, 0.031):                                                         # tazón, asa y batidor de globo
        _cuerpo(o, [(0.040, 0), (0.044, 0.002), (0.042, 0.010), (0.062, 0.024), (0.092, 0.060), (0.1035, 0.105), (0.1045, 0.158), (0.1072, 0.161), (0.1060, 0.1635), (0.1030, 0.161), (0.1015, 0.105), (0.090, 0.062), (0.060, 0.028), (0, 0.022)], "acero_pulido", 20)
        F.hilo(o, [(0.103, 0, 0.142), (0.120, 0, 0.142), (0.128, 0, 0.118), (0.122, 0, 0.082), (0.098, 0, 0.070)], 0.0045, "acero_pulido", 5, n=1)
        o.cilindro(0.0085, 0.225, "acero_pulido", 7)
        for i in range(5 if o.fino else 3):
            with o.en(0, 0, 0.026, rz=i * (36 if o.fino else 60)): F.hilo(o, [(-0.008, 0, 0.150), (-0.036, 0, 0.09), (-0.034, 0, 0.040), (0, 0, 0.004), (0.034, 0, 0.040), (0.036, 0, 0.09), (0.008, 0, 0.150)], 0.0014, "acero_pulido", 3, n=1, tapas=False)


@coc("bloque_madera_cuchillos", "Bloque de madera con seis cuchillos", "barra de la cocina, junto a la tabla", 760)
def bloque_madera_cuchillos(o):
    F.bloque(o, 0.124, 0.17, 0.012, 0.006, "madera_obj", "nogal", 0.0025, 2)
    with o.en(0, 0, 0.032, rx=22): 
        F.bloque(o, 0.12, 0.13, 0.198, 0.008, "madera_obj", "nogal", 0.003, 2)
        for i in range(6):
            x, y, L = -0.036 + (i % 3) * 0.036, -0.032 + (i // 3) * 0.058, 0.100 + 0.012 * (i % 2) - 0.012 * (i // 3)
            with o.en(x, y, 0.198):
                if o.fino:
                    with o.en(0, 0, 0.0001): o.lamina(0.004, 0.040, "madera_obj", "#120c08")   # la ranura
                with o.en(0, 0, -0.004): o.caja(0.0032, 0.020, 0.020, "acero_pulido")
                F.apila(o, [(0.0115, 0.0195, 0.004, 0.013), (0.0145, 0.0225, 0.006, 0.017), (0.0150, 0.0215, 0.006, L * 0.45, 0, 0.001), (0.0160, 0.0250, 0.007, L * 0.86, 0, -0.002), (0.0130, 0.0215, 0.006, L, 0, -0.003)] + ([(0.0112, 0.0195, 0.0054, L + 0.0016, 0, -0.003), (0.0072, 0.0150, 0.0036, L + 0.0028, 0, -0.003)] if o.fino else []), "madera_obj", "ebano", 2)
                if o.fino:
                    for q in (0.30, 0.55, 0.80):
                        for s in (-1, 1):
                            with o.en(s * 0.0072, 0, L * q, ry=90 * s): o.cilindro(0.0019, 0.0009, "acero_pulido", 7, bisel=0.0003)


@coc("tabla_pan", "Tabla con hogaza rebanada", "isla de la cocina", 760, (0.42, 0.24, 0.108))
def tabla_pan(o):
    F.bloque(o, 0.42, 0.24, 0.022, 0.030, "madera_obj", "teca", 0.004, 3)
    if o.fino:
        with o.en(0, 0, 0.0222): F.hilo(o, [(x, y, 0) for x, y in rect_redondo(0.386, 0.206, 0.020, 4)], 0.0014, "madera_obj", 4, "#7a5230", 1, cerrado=True)
    with o.en(-0.065, 0.02, 0.022, rz=8):                                               # hogaza de campo: greñas abiertas, harina y corte plano a la derecha
        def pan(u, v):
            a, b = 2 * PI * u, v * PI / 2; r = math.cos(b) ** 0.72; x, y = 0.125 * r * math.cos(a), 0.080 * r * math.sin(a); z = 0.085 * math.sin(b) ** 0.85
            g = sum(math.exp(-(((x + 0.055 - 0.055 * i) + y * 0.35) / 0.008) ** 2) for i in range(3)) * min(1, z / 0.05)
            z += -0.007 * g + (0.0035 * sum(math.exp(-(((x + 0.055 - 0.055 * i) + y * 0.35 - 0.013) / 0.006) ** 2) for i in range(3)) * min(1, z / 0.05)); z += 0.0012 * math.sin(x * 210) * math.sin(y * 190)
            return (min(x, 0.072), y, max(0.0, z)), g
        def tono(u, v):
            (x, y, z), g = pan(u, v); q = 0.5 + 0.5 * math.sin(x * 60 + 2 * math.sin(y * 80)); c = mezcla("#7a4420", "#b9793e", 0.35 + 0.4 * q)
            return "#efdcb4" if x > 0.0719 and z < 0.074 else mezcla(mezcla(c, "#f0e2c6", 0.38 * max(0, math.sin(z * 210)) * (z > 0.03)), "#e2bd84", min(1, g))
        if o.fino:
            def alt(x, y): q = min(1.0, math.sqrt((x / 0.125) ** 2 + (y / 0.080) ** 2)); return 0.085 * math.sqrt(max(0.0, 1 - q ** 2.78)) ** 0.85
            def corte(x, y):                                                            # tres cuchilladas al sesgo: hondas, claras y con su oreja levantada
                h = 0.0; cl = 0.0
                for i in range(3):
                    d = x + 0.062 - 0.050 * i + y * 0.42 + 0.0030 * math.sin(y * 160 + i); w = max(0.0, 1 - (abs(y) / 0.056) ** 3)
                    h += w * (-0.0085 * math.exp(-(d / 0.0085) ** 2) + 0.0052 * math.exp(-((d - 0.0125) / 0.0042) ** 2)); cl = max(cl, w * math.exp(-(d / 0.0080) ** 4))
                return h, cl
            def loaf(u, v):
                x = -0.125 + 0.197 * u ** 1.35 if u < 1 else 0.072; ym = 0.080 * math.sqrt(max(1e-6, 1 - (x / 0.125) ** 2)); y = -ym * math.cos(PI * v); z = alt(x, y); h, cl = corte(x, y); k = min(1.0, z / 0.035)
                return (x, y, max(0.0, z + k * (h + 0.0010 * math.sin(x * 230 + 2 * math.sin(y * 90)) * math.sin(y * 210)))), cl * k
            def tono(u, v):
                (x, y, z), cl = loaf(u, v); q = 0.5 + 0.5 * math.sin(x * 60 + 2 * math.sin(y * 80)); c = mezcla(mezcla("#8a4c22", "#c08244", 0.30 + 0.45 * q), "#5e3216", 0.45 * max(0.0, 1 - z / 0.02))
                return mezcla(mezcla(c, "#f1e6cf", 0.55 * max(0.0, math.sin(z * 260 + 3 * math.sin(x * 40)) - 0.35) * (z > 0.03) * (0.5 + F.azar(int(u * 90), int(v * 50)))), "#ecd2a0", cl)
            F.tela(o, lambda u, v: loaf(u, v)[0], np.linspace(0, 1, 62), np.linspace(0, 1, 49), "comida", tono, voltea=True)
            B = [loaf(1, v)[0] for v in np.linspace(0, 1, 49)]; B = B + [(0.072, -0.0385 * k, 0) for k in np.linspace(-1.6, 1.6, 12)][::1]; m = len(B); ce = np.array((0.0722, 0, 0.036)); an = (1.0, 0.955, 0.94, 0.80, 0.62, 0.42, 0.20, 0.0)
            V = np.array([ce + (np.array(p) - ce) * e for e in an for p in B]); C = [("#7c4520", "#9a6030", "#ecd9b2")[j] if j < 3 else mezcla("#f1e3c2", "#c9ab74", 0.75 * (F.azar(i, j) > 0.80) + 0.18 * F.azar(i * 3, j)) for j in range(len(an)) for i in range(m)]
            o.malla(V, np.array([t for r in range(len(an) - 1) for i in range(m) for j in [(i + 1) % m] for t in ((r * m + i, r * m + j, (r + 1) * m + j), (r * m + i, (r + 1) * m + j, (r + 1) * m + i))]), "comida", np.array([mezcla(q, q, 0) for q in C]), 180)
        else: F.tela(o, lambda u, v: pan(u, v)[0], np.linspace(0, 1, 73 if o.fino else 19), np.linspace(0, 1, 27 if o.fino else 7), "comida", tono)
    for i in range(3):
        with o.en(0.062 + i * 0.029, 0.016 - 0.004 * i, 0.0275 + 0.0008 * i, rz=90 + 6 * (i - 1), rx=-(64 + 7 * i)): _rebanada(o, 0.135 - 0.004 * i, 0.080, 0.012)
    if o.fino:
        for i in range(26):                                                            # moronas
            with o.en(0.05 + 0.14 * F.azar(i), -0.10 + 0.075 * F.azar(i, 1), 0.0222, rz=i * 40): F.facetas(o, [(0.0016 + 0.0012 * F.azar(i, 2), 0), (0.001, 0.0016), (0, 0.002)], 4, "comida", ("#d9b57c", "#b9793e")[i % 2])
    with o.en(0.02, -0.1, 0.0222, rz=88):
        o.pon("cuchillo_chef", 0, 0, 0, s=0.9)


@coc("frutero_tropical", "Frutero de barro con fruta de la isla", "isla de la cocina y comedor", 1600, (0.38, 0.38, 0.262))
def frutero_tropical(o):
    F.vasija(o, [(0.072, 0), (0.080, 0.003), (0.076, 0.012), (0.120, 0.030), (0.170, 0.070), (0.186, 0.098)], 0.008, "loza", 22, "#bfae92", 0.022)
    with o.en(-0.055, 0.045, 0.040, rx=-14, ry=-12):                                    # piña: ojos en espiral y su penacho
        if o.fino:
            for k in range(130):
                t = (k + 0.5) / 130; a = k * 2.39996; r = 0.053 * math.sin(PI * (0.16 + 0.72 * t)) ** 0.6; z = 0.004 + 0.142 * t; inc = 90 * (t - 0.42) * 1.15
                with o.en(r * 0.93 * math.cos(a), r * 0.93 * math.sin(a), z, rz=math.degrees(a) + 90, rx=90 - inc):
                    F.facetas(o, [(0.0088, -0.004), (0.0082, 0.001), (0.0035, 0.0036), (0.0006, 0.0065)], 6, "comida", mezcla(mezcla("#a8621c", "#d9a033", 0.3 + 0.7 * F.azar(k)), "#6a7a34", 0.45 * max(0, t - 0.6)))
            o.esfera(0.049, "comida", 14, 10, "#6a4a1e", sz=1.45, z=0.075)
        else: _cuerpo(o, [(0.028, 0), (0.046, 0.022), (0.054, 0.062), (0.050, 0.105), (0.034, 0.138), (0.014, 0.148)], "comida", 11, ["#a8691e", "#c98a2a", "#b87a24", "#d09a34", "#b5822e", "#8a7a34"], 0)
        for i in range(26 if o.fino else 12):
            with o.en(0, 0, 0.138 + 0.0012 * i, rz=i * 137.5): _hoja(o, 0.125 - (0.0024 if o.fino else 0.005) * i, 0.020, 48 - i, mezcla("#47703a", "#7f9a5a", F.azar(i)), a0=38 + (1.9 if o.fino else 3.8) * i, n=3, canal=0.5)
    def fruta(r, sx, sz, base, rubor, hunde=0.10, pico=0.0, torcida=0.0):               # cuerpo de fruta con hoyuelo, rubor de un lado y pecas
        def f(u, v):
            a, b = 2 * PI * u, PI * v; q = math.sin(b); rr = r * q ** 0.94 * (1 + 0.02 * math.sin(3 * a)); z = -math.cos(b) - hunde * math.exp(-((1 - v) / 0.10) ** 2) * 2 + pico * math.exp(-(v / 0.09) ** 2)
            return (rr * math.cos(a) * sx + torcida * r * math.cos(b) ** 2, rr * math.sin(a), r * sz * (1 + z))
        F.tela(o, f, np.linspace(0, 1, 27 if o.fino else 10), np.linspace(0, 1, 21 if o.fino else 7), "comida_brillo", lambda u, v: mezcla(mezcla(base, rubor, max(0.0, math.sin(2 * PI * u + 0.6)) ** 1.3 * 0.85), "#f0e0a0" if (math.sin(u * 211) * math.sin(v * 173) > 0.82 and o.fino) else base, 0.35 if o.fino and math.sin(u * 211) * math.sin(v * 173) > 0.82 else 0.0))
    for i, (x, y, z, r, sx, sz, c, c2, h, p) in enumerate(((0.085, 0.050, 0.045, 0.043, 1.28, 0.95, "#d9992e", "#b8482a", 0.03, 0.10), (0.092, -0.052, 0.045, 0.041, 1.25, 0.95, "#c9a53a", "#c9602e", 0.03, 0.10),
                                                          (0.004, -0.095, 0.045, 0.041, 1.0, 0.92, "#a83a2c", "#7a2222", 0.16, 0.06), (-0.092, -0.056, 0.045, 0.040, 1.0, 0.95, "#8f9f42", "#a9b35a", 0.14, 0.06), (0.012, -0.012, 0.050, 0.041, 1.0, 0.95, "#d98228", "#e09a3a", 0.05, 0.0))):
        with o.en(x, y, z, rz=i * 50, rx=14 * math.sin(i * 2.3), ry=10 * math.cos(i)):
            fruta(r, sx, sz, c, c2, h, p)
            if h > 0.1: F.hilo(o, [(0, 0, r * sz * 1.72), (0.002, 0, r * sz * 1.95), (0.005, 0.001, r * sz * 2.18)], [0.0018, 0.0013, 0.002], "mate", 4, "#5a4026", 1)
    for i in range(4):                                                                  # plátanos en penca
        with o.en(0.016 + 0.027 * i, 0.092 - 0.012 * i, 0.108, rz=-30 + 9 * i, rx=6 * i):
            P = curva([(-0.088, 0, 0.026), (-0.074, 0, 0.010), (-0.045, 0, -0.006), (0, 0, -0.011), (0.045, 0, -0.002), (0.076, 0, 0.016), (0.086, 0, 0.026)], 4 if o.fino else 1)
            m = len(P); R = np.interp(np.linspace(0, 1, m), [0, 0.12, 0.24, 0.5, 0.78, 0.92, 1], [0.0045, 0.0055, 0.0140, 0.0172, 0.0150, 0.0065, 0.0040])
            t = lambda Q: np.stack([mezcla(mezcla("#d6b03c", "#7f7a2c", max(0, abs(q[0]) - 0.062) * 26), "#4a3018", 1.0 if abs(q[0]) > 0.0835 else (0.5 if o.fino and math.sin(q[0] * 310 + i * 2) * math.sin(q[1] * 420 + i) > 0.86 else 0)) for q in Q])
            o.tubo(P, list(R), "comida", 5 if o.fino else 6, t, suave=38 if o.fino else 60)


@coc("canasta_huevos", "Canasta de huevos de rancho", "barra de la cocina", 980)
def canasta_huevos(o):
    if o.fino:                                                                          # varas tejidas: postes y vueltas alternadas
        for k in range(12):
            z = 0.006 + k * 0.0062; r = 0.082 + 0.030 * (k / 11) ** 0.7; m = 48
            o.tubo([((r + 0.0018 * (1 if (i // 2 + k) % 2 else -1)) * math.cos(2 * PI * i / m), (r + 0.0018 * (1 if (i // 2 + k) % 2 else -1)) * math.sin(2 * PI * i / m), z) for i in range(m)], 0.0031, "mimbre", 3, ("#ad8a58", "#9a7746")[k % 2], cerrado=True)
        with o.en(0, 0, 0.080): F.aro(o, 0.1125, 0.0045, "mimbre", 18, 4, "#a5814f")
        _cuerpo(o, [(0.105, 0.06), (0.078, 0.005), (0, 0.004)], "mimbre", 16, "#7a5c36")
    else: _cuerpo(o, [(0.072, 0), (0.086, 0.006), (0.108, 0.048), (0.115, 0.076), (0.114, 0.083), (0.108, 0.082), (0.095, 0.04), (0.06, 0.02)], "mimbre", 16, "#a5814f")
    for i in range(26 if o.fino else 5):                                                # paja
        a = i * 2.39996; r = 0.058 * math.sqrt((i + 0.5) / (26 if o.fino else 5))
        with o.en(r * math.cos(a), r * math.sin(a), 0.026 + 0.004 * (i % 3), rz=i * 71): F.hilo(o, [(-0.035, 0, 0), (-0.01, 0.008, 0.009), (0.012, -0.004, 0.006), (0.034, 0.004, 0.001)], 0.0013 if o.fino else 0.0034, "mate", 3, ("#d6bd84", "#c4a868")[i % 2], 1, tapas=False)
    for i in range(8):
        a = i * 0.898 if i else 0; q = 1.0 if i else 0
        with o.en(0.057 * math.cos(a) * q, 0.057 * math.sin(a) * q, 0.052 + 0.012 * (i == 0), rz=i * 63, rx=(62 if i else 35) + 14 * math.sin(i * 2.1)):
            o.rejilla(lambda u, v: (lambda b, e: (0.0215 * math.sin(b) * e * math.cos(2 * PI * u), 0.0215 * math.sin(b) * e * math.sin(2 * PI * u), -0.0285 * math.cos(b)))(PI * v, 1 + 0.10 * math.cos(PI * v)), 20 if o.fino else 8, 14 if o.fino else 6, "comida", ("#d9b48f", "#e9dcc6", "#c79a72", "#e2c7a4")[i % 4])


@coc("hierbas_maceta", "Tres hierbas en macetitas: albahaca, romero y hierbabuena", "junto a la ventana o a la tarja", 1150, (0.44, 0.15, 0.24))
def hierbas_maceta(o):
    F.bloque(o, 0.44, 0.13, 0.012, 0.006, "madera_obj", "teca", 0.003, 2)
    for i, c0 in enumerate(("#a5694a", CRUDO, "#a5694a")):
        with o.en(-0.14 + i * 0.14, 0, 0.012):
            _maceta(o, 0.055, 0.088, c0, seg=13)
            tallos = (7, 13, 9)[i] if o.fino else (5, 7, 5)[i]
            for k in range(tallos):
                a = k * 137.5; q = math.sqrt((k + 0.5) / tallos); alto = ((0.13, 0.155, 0.10)[i] * (1.05 - 0.35 * q) * (0.85 + 0.3 * F.azar(k, i)))
                with o.en(0.028 * q * math.cos(math.radians(a)), 0.028 * q * math.sin(math.radians(a)), 0.080, rz=a, rx=-(6 + 22 * q) * (1 if i != 1 else 0.55)):
                    o.tubo([(0, 0, 0), (0, 0.004, alto * 0.5), (0, 0, alto)], [0.0016, 0.0013, 0.0007], "mate", 3, ("#5f8a45", "#6f6248" if not o.fino else "#62704a", "#6a5a4a")[i], tapas=False)
                    if i == 1:                                                          # romero: agujitas a todo lo largo
                        m = 34 if o.fino else 9
                        for j in range(m):
                            t = 0.12 + 0.88 * j / m
                            with o.en(0, 0.004 * math.sin(PI * t), alto * t, rz=j * 137.5, rx=0): 
                                w, L = (0.0017, 0.020) if o.fino else (0.0034, 0.030); inc = math.radians(28 + 30 * t); d = (L * math.cos(inc), L * math.sin(inc))
                                o.malla([(-w, 0, 0), (w, 0, 0), (0, d[0], d[1])], [(0, 1, 2)], "mate", mezcla("#4f6a50", "#8a9f86", F.azar(j, k) * (0.6 if o.fino else 1)))
                    else:                                                               # pares de hojas cruzadas, chicas arriba
                        pisos = (5 if o.fino else 3) - (k % 2)
                        for j in range(pisos):
                            t = (j + 1) / pisos; g = (0.052 if i == 0 else 0.036) * (1.05 - 0.55 * t) * (1 if o.fino else 1.25)
                            for s in (0, 180) if o.fino or j == pisos - 1 else (j * 180,):
                                with o.en(0, 0.003, alto * t, rz=j * 90 + s): _hoja(o, g, g * (0.66 if i == 0 else 0.62), 55 if i == 0 else 40, mezcla(("#4c8f3e", "", "#3f7a48")[i], "#8abf62", 0.45 * t), a0=32 + 26 * t, n=3, canal=(-0.32 if i == 0 else 0.18), onda=0.0 if i == 0 else 0.10)


@coc("utensilios_jarra", "Jarra con cucharas y espátulas de madera", "junto a la parrilla", 760)
def utensilios_jarra(o):
    F.vasija(o, [(0.048, 0), (0.054, 0.002), (0.0605, 0.02), (0.0625, 0.07), (0.0605, 0.13), (0.0635, 0.152)], 0.005, "loza", 18, [CRUDO, "#a5907a", "#a5907a", CRUDO, CRUDO, CRUDO], 0.012, dentro="#cfc6b4")
    for i in range(6):
        c = ("olivo", "teca", "nogal")[i % 3]; L = 0.19 + 0.025 * F.azar(i, 2)
        with o.en(0.018 * math.cos(i * 1.05), 0.018 * math.sin(i * 1.05), 0.016, rz=i * 60 + 12 * F.azar(i), rx=-(8 + 5 * F.azar(i, 1))):
            F.hilo(o, [(0, 0, 0), (0, 0, L * 0.5), (0, 0, L)] + ([(0, -0.001, L + 0.016), (0, -0.0015, L + 0.030)] if o.fino else []), [0.0062, 0.0048, 0.0056] + ([0.0050, 0.0016] if o.fino else []), "madera_obj", 5, c, 1)
            cuchara = i % 2 == 0; W, H = (0.027, 0.074) if cuchara else (0.026, 0.092)
            with o.en(0, 0, L - 0.004):
                nu, nv = (12, 14) if o.fino else (2, 4)
                def pala(u, v, lado):                                                   # óvalo ahuecado o espátula de canto delgado
                    e = 2 * u - 1; w = W * (math.sin(PI * min(1, 0.09 + 0.91 * v) ** 0.9) ** 0.55 if cuchara else (min(1, 0.22 + 1.5 * v) if not o.fino else (lambda q: 0.20 + 0.80 * q * q * (3 - 2 * q))(min(1, v / 0.52))) * (1 - max(0, (v - 0.94) / 0.06) ** 2 * 0.25)); x = e * w; z = H * v + (0.004 * e * (v > 0.9) if not cuchara else 0)
                    g = 0.0042 * (1 - e * e) ** 0.5 * (1 - 0.45 * v); hoyo = 0.0062 * max(0.0, 1 - e * e * 1.15) * math.sin(PI * min(1, v * 1.03)) if cuchara else 0
                    return (x, (g if lado > 0 else -g) - (hoyo if lado > 0 else hoyo * 0.9), z)
                for lado in (1, -1): F.tela(o, lambda u, v: pala(u, v, lado), [0.5 - 0.5 * math.cos(PI * j / nu) for j in range(nu + 1)], np.linspace(0, 1, nv + 1), "madera_obj", c, voltea=lado > 0)
                if i == 3:                                                              # la espátula calada
                    for x in (-0.009, 0.0, 0.009):
                        with o.en(x, 0.0032, 0.048, rx=-90): o.extrusion(rect_redondo(0.0042, 0.034, 0.002, 2), 0.0002, "mate", "#2a1a10")


@coc("papel_cocina", "Portarrollo de latón con papel", "barra de la cocina", 380, (0.15, 0.15, 0.32))
def papel_cocina(o):
    _cuerpo(o, [(0.071, 0), (0.0748, 0.0015), (0.075, 0.008), (0.0735, 0.011), (0.02, 0.0125), (0.0072, 0.0125), (0.0068, 0.296), (0.0090, 0.299), (0.0125, 0.307), (0.0105, 0.316), (0, 0.320)], "laton", 20)
    with o.en(0, 0, 0.0128):
        r, m = 0.0575, 150 if o.fino else 18; gof = lambda a, z: 0.00075 * (abs(math.sin(a * 11 + z * 150)) * abs(math.sin(a * 11 - z * 150))) ** 0.6 if o.fino else 0
        def capa(u, v):                                                                 # el rollo y la hoja que quedó suelta
            a = 2 * PI * u * 1.13; q = max(0.0, (u - 0.885) / 0.115); rr = r + 0.0016 * u + 0.014 * q ** 2.2 + gof(a, 0.232 * v)
            return (rr * math.cos(a), rr * math.sin(a), 0.232 * v + 0.001 * math.sin(a * 3) * q)
        F.tela(o, capa, np.linspace(0, 1, m + 1), np.linspace(0, 1, 33 if o.fino else 2), "papel", lambda u, v: mezcla("#f4f0e6", "#d9d1c0", 0.55 * (1 - gof(2 * PI * u * 1.13, 0.232 * v) / 0.00075) if o.fino else 0))
        for z, s in ((0.232, 1), (0.0, -1)):
            if s < 0 and not o.fino: continue
            P = [(k * math.cos(2 * PI * i / m), k * math.sin(2 * PI * i / m), z) for k in (0.0205, r + 0.0005) for i in range(m)]; T = np.array([t for i in range(m) for j in [(i + 1) % m] for t in ((i, m + i, m + j), (i, m + j, j))]); o.malla(np.array(P), T if s > 0 else T[:, [0, 2, 1]], "papel", "#e4dccd", 0)
        _cuerpo(o, [(0.0205, 0.232), (0.0200, 0.180)], "papel", 12, "#a58d6c")
        if o.fino:                                                                      # las vueltas se adivinan en el canto y la hoja trae su línea de perforación
            for k in range(7): 
                with o.en(0, 0, 0.2321): F.aro(o, 0.025 + 0.0048 * k, 0.00035, "papel", 26, 4, "#c9bfab")
            F.puntadas(o, [capa(0.905, v) for v in np.linspace(0.01, 0.99, 30)], "papel", "#b9ae98", 0.0030, 0.0052, 0.0006, 0.0003, (1, 0, 0))


@coc("trapo_colgado", "Trapo de lino colgado de la jaladera", "jaladera del horno o de la tarja", 420)
def trapo_colgado(o):
    """Lino doblado a lo largo sobre la barra: dos caídas desiguales, pliegues que se abren abajo y rayas tejidas en las puntas."""
    A, R = 0.24, 0.012; larga, corta = 0.40, 0.30
    def f(u, v):
        s = v * (larga + corta + PI * R) - corta; e = 2 * u - 1
        if s < 0: x, z, t, lado = -R, s, -s / corta, -1
        elif s < PI * R: q = s / R; x, z, t, lado = -R * math.cos(q), R * math.sin(q), 0.0, 0
        else: x, z, t, lado = R, -(s - PI * R), (s - PI * R) / larga, 1
        onda = (0.006 * math.sin(e * 5.5 + 0.7) + 0.0035 * math.sin(e * 11 + 2)) * min(1, t * 1.6); fr = 0.90 + 0.10 * min(1, t * 1.4)
        return (e * A / 2 * fr + 0.004 * math.sin(v * 6), lado * (R + 0.004 * t + max(-0.006, onda)) if lado else x, z + (0.006 * e * t if lado > 0 else 0))
    L = larga + corta + PI * R; cortes = [1 - q / L for q in (0.030, 0.042, 0.052, 0.056)] + [q / L for q in (0.030, 0.042, 0.052, 0.056)]
    raya = lambda v: any(a / L < min(v, 1 - v) < b / L for a, b in ((0.030, 0.042), (0.052, 0.056)))
    with o.en(0, 0, 0.402):
        F.tela(o, f, np.linspace(0, 1, 33 if o.fino else 9), F.franjas(40 if o.fino else 10, cortes), "textil", lambda u, v: "#5f7a80" if raya(v) else "#e4dccb")
        if o.fino:
            for v in (0.006, 0.994): F.puntadas(o, [f(u, v) for u in np.linspace(0, 1, 30)], "textil", "#c9bfa9", 0.003, 0.0055, 0.0009, 0.0002, (0, 1 if v > 0.5 else -1, 0))
            x, y, z = f(0.93, 0.998); F.hilo(o, [(x - 0.004, y + 0.001, z + 0.006), (x - 0.005, y + 0.002, z - 0.012), (x + 0.001, y + 0.002, z - 0.022), (x + 0.007, y + 0.002, z - 0.012), (x + 0.006, y + 0.001, z + 0.006)], 0.0016, "textil", 5, "#5f7a80", 1, aplasta=0.5)


@coc("guantes_horno", "Guante y agarradera de horno", "gancho junto al horno", 620)
def guantes_horno(o):
    """Guante acolchado acostado, relleno y con su puño ribeteado; debajo asoma la agarradera cuadrada."""
    with o.en(0.055, 0.085, 0, rz=-14):
        F.apila(o, [(0.186, 0.186, 0.016, 0), (0.194, 0.194, 0.020, 0.004), (0.194, 0.194, 0.020, 0.008), (0.186, 0.186, 0.016, 0.0115)], "textil", "#d9cfba", 3)
        
        with o.en(0, 0, 0.006):
            if o.fino:                                                                  # ribete al sesgo y pespunte en rombos
                o.tubo([(x, y, 0) for x, y in rect_redondo(0.196, 0.196, 0.021, 7)], 0.0042, "textil", 6, "#8c4f38", cerrado=True)
                for k in range(-4, 5):
                    for s in (-1, 1): L = 0.090 - abs(k) * 0.020 / 1.0; F.puntadas(o, [(k * 0.020 - L * (1 if L > 0 else 0), s * (-k * 0.020 - L), 0.0057), (k * 0.020 + L, s * (-k * 0.020 + L), 0.0057)], "textil", "#a08a6c", 0.0045, 0.0070, 0.0009, 0.0002) if L > 0.01 else None
            else: F.hilo(o, [(x, y, 0) for x, y in rect_redondo(0.196, 0.196, 0.021, 2)], 0.0042, "textil", 4, "#8c4f38", 1, cerrado=True)
    cont = curva([(-0.066, 0.0), (-0.066, 0.06), (-0.070, 0.10), (-0.092, 0.122), (-0.118, 0.152), (-0.128, 0.182), (-0.112, 0.200), (-0.092, 0.190), (-0.072, 0.166), (-0.066, 0.20), (-0.060, 0.252), (-0.036, 0.286), (0.004, 0.296), (0.042, 0.284), (0.064, 0.246), (0.070, 0.18), (0.068, 0.09), (0.066, 0.0)], 4 if o.fino else 2)[:]
    P = np.array(cont); m = len(P); borde = np.vstack([P, P[:1]])
    def dist(x, y):
        d = np.diff(borde, axis=0); q = np.array([x, y]) - borde[:-1]; t = np.clip((q * d).sum(1) / np.maximum((d * d).sum(1), 1e-12), 0, 1); return float(np.linalg.norm(q - d * t[:, None], axis=1).min())
    if o.fino:
        with o.en(-0.02, -0.02, 0.0105, rz=6):
            def bulto(est, nu, nv, sombra):                                             # cuerpo relleno: el acolchado en rombos se hunde en cada costura
                E = curva(est, 12); E = np.array(E); s = np.linspace(0, 1, len(E)); en = lambda k, v: float(np.interp(v, s, E[:, k])); T = np.gradient(E[:, :2], axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
                ro = lambda x, y: min(abs(((x + y) / 0.030) % 1 - 0.5), abs(((x - y) / 0.030) % 1 - 0.5)) * 2
                def f(u, v):
                    a = 2 * PI * u; tx, ty = float(np.interp(v, s, T[:, 0])), float(np.interp(v, s, T[:, 1])); w = en(3, v) * math.copysign(abs(math.cos(a)) ** 0.86, math.cos(a)); x, y = en(0, v) + ty * w, en(1, v) - tx * w; h = en(4, v)
                    return (x, y, en(2, v) + h * math.sin(a) + (0.0032 * (min(1.0, ro(x, y) / 0.42) ** 0.5 - 1) * math.sin(a) * min(1.0, h / 0.010) if math.sin(a) > 0 else 0))
                F.tela(o, f, np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), "textil", lambda u, v: (lambda p: mezcla("#9f5d44", "#6e3a28", 0.75 * (1 - min(1.0, ro(p[0], p[1]) / 0.30)) + sombra * (math.sin(2 * PI * u) < 0.1)))(f(u, v)))
                return f
            bulto([(0, 0.0, 0.0175, 0.067, 0.0165), (0, 0.05, 0.0180, 0.067, 0.0175), (0, 0.12, 0.0180, 0.0675, 0.0180), (0.001, 0.19, 0.0180, 0.0680, 0.0178), (0.002, 0.245, 0.0172, 0.0610, 0.0160), (0.003, 0.278, 0.0160, 0.0430, 0.0125), (0.004, 0.292, 0.0150, 0.0230, 0.0080), (0.004, 0.296, 0.0145, 0.0030, 0.0020)], 60, 76, 0.2)
            bulto([(-0.030, 0.070, 0.0165, 0.026, 0.0110), (-0.055, 0.092, 0.0170, 0.030, 0.0145), (-0.080, 0.122, 0.0170, 0.0290, 0.0150), (-0.098, 0.155, 0.0162, 0.0255, 0.0138), (-0.108, 0.183, 0.0152, 0.0170, 0.0100), (-0.112, 0.196, 0.0146, 0.0080, 0.0055), (-0.113, 0.200, 0.0145, 0.0015, 0.0015)], 40, 34, 0.2)
            o.tubo([(0.0685 * math.copysign(abs(math.cos(a)) ** 0.86, math.cos(a)), 0.0, 0.0175 + 0.0172 * math.sin(a)) for a in [2 * PI * i / 44 for i in range(44)]], 0.0048, "textil", 6, "#d9cfba", cerrado=True)
            F.tela(o, lambda u, v: (0.066 * v * math.cos(2 * PI * u), 0.006, 0.0175 + 0.0162 * v * math.sin(2 * PI * u)), np.linspace(0, 1, 31), (0, 1), "textil", "#4a261a")
            F.hilo(o, [(0.064, 0.004, 0.020), (0.080, -0.012, 0.018), (0.090, -0.030, 0.010), (0.082, -0.038, 0.007), (0.070, -0.022, 0.011), (0.061, 0.000, 0.016)], 0.0026, "textil", 5, "#d9cfba", 1)
    else:
      with o.en(-0.02, -0.02, 0.0105, rz=6):
        anillos = [0, 0.10, 0.26, 0.5, 0.78] if o.fino else [0, 0.16, 0.5]; nuc = lambda p: np.array([min(max(p[0], -0.030), 0.030) if p[1] > 0.0 and p[0] > -0.074 else p[0] * 0.80 - 0.006, p[1] * 0.80 + 0.045 if p[0] > -0.074 else p[1] * 0.86 + 0.018])
        V = [];
        for k in anillos:
            for p in P:
                q = p * (1 - k) + nuc(p) * k; d = dist(*q); z = 0.034 * (1 - math.exp(-d / 0.017)); acol = 0.0022 * (abs(math.sin((q[0] + q[1]) * 95)) * abs(math.sin((q[0] - q[1]) * 95)) - 0.4) * min(1, d / 0.02) if o.fino else 0
                V.append((q[0], q[1], z + acol))
        T = [t for r in range(len(anillos) - 1) for i in range(m - 1) for t in ((r * m + i, (r + 1) * m + i + 1, r * m + i + 1), (r * m + i, (r + 1) * m + i, (r + 1) * m + i + 1))]
        V = np.array(V); b = (len(anillos) - 1) * m; T += [t for i in range((m - 1) // 2) for a, c_, d_, e_ in [(b + i, b + i + 1, b + m - 1 - i, b + m - 2 - i)] for t in ((a, d_, e_), (a, e_, c_))]
        o.malla(V, np.array(T), "textil", "#9a5a42", 180)
        F.hilo(o, [(-0.069, 0.0, 0.001), (-0.066, 0.0, 0.020), (-0.03, -0.002, 0.034), (0.03, -0.002, 0.034), (0.066, 0.0, 0.020), (0.069, 0.0, 0.001)], 0.0052, "textil", 5, "#d9cfba", 1)
        F.hilo(o, [(0.062, 0.004, 0.02), (0.078, -0.016, 0.018), (0.086, -0.030, 0.010), (0.076, -0.034, 0.008), (0.060, -0.004, 0.016)], 0.0026, "textil", 4, "#d9cfba", 1)


@coc("molinos_sal_pimienta", "Molinos de sal y de pimienta", "isla y mesa", 520, (0.14, 0.06, 0.21))
def molinos_sal_pimienta(o):
    for x, c, k in ((-0.04, "olivo", 1.0), (0.04, "ebano", 0.93)):
        with o.en(x, 0, 0):
            _cuerpo(o, [(0.0265, 0), (0.0290, 0.0015), (0.0290, 0.014 * k), (0.0245, 0.030 * k), (0.0190, 0.056 * k), (0.0205, 0.082 * k), (0.0245, 0.104 * k), (0.0235, 0.120 * k), (0.0185, 0.131 * k)], "madera_obj", 14 if o.fino else 12, c)
            with o.en(0, 0, 0.131 * k): o.cilindro(0.0188, 0.0022, "acero_pulido", 14 if o.fino else 12)
            _cuerpo(o, [(0.0190, 0.1335 * k), (0.0240, 0.143 * k), (0.0262, 0.160 * k), (0.0235, 0.178 * k), (0.0140, 0.189 * k), (0.0060, 0.192 * k)], "madera_obj", 14 if o.fino else 12, c)
            _cuerpo(o, [(0.0040, 0.190 * k), (0.0046, 0.197 * k), (0.0080, 0.201 * k), (0.0076, 0.207 * k), (0, 0.210 * k)] if not o.fino else [(0.0070, 0.1905 * k), (0.0068, 0.1925 * k), (0.0042, 0.1940 * k), (0.0042, 0.1970 * k), (0.0066, 0.1990 * k), (0.0083, 0.2020 * k), (0.0084, 0.2050 * k), (0.0068, 0.2080 * k), (0.0038, 0.2096 * k), (0, 0.2100 * k)], "acero_pulido", 13 if o.fino else 9, None, 180 if o.fino else 50)
            if o.fino:
                for z in (0.0165, 0.0195):
                    with o.en(0, 0, z * k): F.aro(o, 0.0286, 0.0006, "madera_obj", 14, 4, "#3a2618")


@coc("aceites", "Aceite de oliva y vinagre en charola", "junto a la parrilla", 640)
def aceites(o):
    F.apila(o, [(0.188, 0.088, 0.020, 0), (0.2, 0.1, 0.026, 0.003), (0.2, 0.1, 0.026, 0.0105), (0.197, 0.097, 0.0245, 0.012), (0.189, 0.089, 0.0205, 0.0115), (0.186, 0.086, 0.019, 0.0085)], "piedra_obj", "#d8d2c4", 3)
    for x, et, vid, li in ((-0.045, "aceite", "#6b7a3a", "#a8963a"), (0.045, "salsa", "#5a2a1c", "#3a140c")):
        with o.en(x, 0, 0.0088, rz=-8 if x < 0 else 10):
            _cuerpo(o, [(0.028, 0), (0.0325, 0.0015), (0.0345, 0.007), (0.0345, 0.150), (0.031, 0.168), (0.018, 0.186), (0.0125, 0.200), (0.0118, 0.238), (0.0140, 0.240), (0.0140, 0.248)], "vidrio_color", 15, vid)
            _cuerpo(o, [(0.0322, 0.005), (0.0322, 0.142 if x < 0 else 0.118), (0, 0.142 if x < 0 else 0.118)], "liquido", 10 if o.fino else 7, li)
            o.revolucion([(0.0357, 0.035), (0.0357, 0.125)], ATLAS_MESA.material, 9 if o.fino else 5, arco_=(30, 150), uv=ATLAS_MESA.uv("et_" + et))
            with o.en(0, 0, 0.246): _cuerpo(o, [(0.0105, 0), (0.0105, 0.004), (0.0068, 0.007), (0.0060, 0.014)], "acero_pulido", 9)
            F.hilo(o, [(0, 0, 0.256), (0, 0.002, 0.268), (0, 0.010, 0.279), (0, 0.021, 0.286)], [0.0046, 0.0040, 0.0034, 0.0030], "acero_pulido", 6, n=1)


@coc("frascos_despensa", "Frascos de despensa con tapa de madera", "repisa de la cocina: pasta, arroz, café y frijol", 860, (0.46, 0.093, 0.25))
def frascos_despensa(o):
    for i, (h, c, c2, n) in enumerate(((0.23, "#d9b468", "#e6cb88", 0.92), (0.18, "#e9e2d0", "#f6f1e4", 0.75), (0.2, "#33211a", "#4f3424", 0.8), (0.15, "#4f2a26", "#7a4038", 0.7))):
        with o.en(-0.17 + i * 0.113, 0, 0):
            _cuerpo(o, [(0.040, 0), (0.0445, 0.0015), (0.0465, 0.006), (0.0465, h - 0.030), (0.0450, h - 0.022), (0.0410, h - 0.018), (0.0410, h - 0.010)], "cristal", 14)
            H = (h - 0.03) * n
            if i == 0:                                                                  # espagueti: el manojo parado
                m = 44 if o.fino else 0
                for k in range(m):
                    q, a = 0.039 * math.sqrt((k + 0.5) / m), k * 2.39996
                    with o.en(q * math.cos(a), q * math.sin(a), 0.006, rx=3 * (F.azar(k) - 0.5), ry=3 * (F.azar(k, 1) - 0.5)): o.cilindro(0.0021, H + 0.008 * F.azar(k, 2), "comida", 3, (c, c2)[k % 2])
                if not m: _cuerpo(o, [(0.040, 0.005), (0.041, H), (0.03, H + 0.004), (0, H + 0.001)], "comida", 11, [c, c, c2, c])
            else:
                rug = 0.0022 if i > 1 else 0.0012
                _cuerpo(o, [(0.041, 0.004), (0.0435, 0.008), (0.0435, H), (0.026, H + 0.005), (0, H + 0.007)], "comida", 11, [c, c, mezcla(c, c2, 0.4), c2, c2])
                for k in range(46 if o.fino else 0):                                    # los granos de arriba, uno por uno
                    q, a = 0.041 * math.sqrt((k + 0.5) / 46), k * 2.39996
                    with o.en(q * math.cos(a), q * math.sin(a), H + 0.006 * (1 - q / 0.041), rz=k * 77, rx=25 * (F.azar(k) - 0.5)): o.esfera(rug * 1.5, "comida", 4, 3, mezcla(c, c2, F.azar(k, 3)), sx=1.9 if i != 3 else 1.6, sz=0.9, z=0)
            with o.en(0, 0, h - 0.012): _cuerpo(o, [(0.0405, 0), (0.0440, 0.0015), (0.0465, 0.004), (0.0465, 0.018), (0.0440, 0.0215), (0.018, 0.0225), (0, 0.0225)], "madera_obj", 14, "olivo")
            if o.fino:
                with o.en(0, 0, h - 0.013): F.aro(o, 0.0422, 0.0017, "comida", 16, 4, "#e9e2d2")


@coc("especias_villa", "Hilera de especias en frasquitos", "repisa de la cocina", 1180, (0.42, 0.048, 0.1))
def especias_villa(o):
    for i, (c, n) in enumerate((("#9a4024", 0.8), ("#c4933a", 0.7), ("#6f4826", 0.86), ("#66774a", 0.62), ("#ddd0b2", 0.78), ("#38271c", 0.7), ("#ae6244", 0.84))):
        with o.en(-0.18 + i * 0.06, 0.0015 * math.sin(i * 2.2), 0, rz=9 * math.sin(i * 1.7)):
            _cuerpo(o, [(0.0190, 0), (0.0225, 0.001), (0.0238, 0.005), (0.0238, 0.066), (0.0205, 0.074), (0.0195, 0.079)], "cristal", 10)
            _cuerpo(o, [(0.0205, 0.003), (0.0222, 0.006), (0.0222, 0.066 * n), (0.012, 0.066 * n + 0.002), (0, 0.066 * n + 0.001)], "comida", 8, [mezcla(c, "#000000", 0.12), c, c, mezcla(c, "#ffffff", 0.10), c])
            with o.en(0, 0, 0.0785): _cuerpo(o, [(0.0215, 0), (0.0222, 0.001), (0.0222, 0.0155), (0.0208, 0.0175), (0, 0.0178)], "laton", 11)
            if o.fino: F.rotulo(o, 0.030, 0.021, 0.0241, ATLAS.uv("tarjeta_sello"), IMP, 0.020)
            else: _de_pie(o, 0.026, 0.018, "tarjeta_sello", 0.0242, 0.022)


@coc("platos_gres", "Pila de platos de gres en dos tonos", "repisa de la cocina", 1000, (0.27, 0.27, 0.14))
def platos_gres(o):
    for i in range(8):
        d = 0.27 if i < 5 else 0.21
        with o.en(0.0012 * math.sin(i * 2.4), 0.0012 * math.cos(i * 1.9), i * 0.0158, rz=i * 23): F.plato(o, d, 0.024, "loza", (CRUDO, HUMO, CRUDO, HUMO, CRUDO, SALVIA, SALVIA, SALVIA)[i], 18, dentro=None if i != 7 else mezcla(SALVIA, "#ffffff", 0.12))


@coc("tazones_gres", "Tazones de gres apilados", "repisa de la cocina", 1140, (0.33, 0.16, 0.14))
def tazones_gres(o):
    for k, x in enumerate((-0.085, 0.085)):
        for i in range(3):
            c = (CRUDO, BARRO, SALVIA)[(i + k) % 3]
            with o.en(x, 0, i * 0.034, rx=0.8 * (i % 2), rz=i * 40):
                F.vasija(o, [(0.030, 0), (0.034, 0.001), (0.0335, 0.006), (0.058, 0.022), (0.073, 0.046), (0.0775, 0.068)], 0.0042, "loza", 18 if o.fino else 14, ["#a5907a", "#a5907a", "#a5907a", c, c, c], 0.012, dentro=mezcla(c, "#ffffff", 0.10))


@coc("tazas_ganchos", "Tazas colgadas de ganchos", "bajo la repisa de la cocina", 1100, None)
def tazas_ganchos(o):
    for i, c in enumerate((CRUDO, SALVIA, BARRO, TINTA, HUMO)):
        with o.en(-0.24 + i * 0.12, 0, 0.0, rz=78 + 7 * math.sin(i * 2.3)):
            _taza(o, 0.085, 0.085, 0.066, c, seg=13 if o.fino else 11)
            F.hilo(o, [(0.0665, 0, 0.128), (0.0665, 0, 0.098), (0.0665, 0, 0.084), (0.0700, 0, 0.0755), (0.0755, 0, 0.0765), (0.0775, 0, 0.083)], 0.0019, "laton", 4 if not o.fino else 6, n=1)


@coc("vasos_villa", "Vasos y copas de diario en repisa", "repisa de la cocina", 1100, (0.48, 0.172, 0.15))
def vasos_villa(o):
    for i in range(10):
        with o.en(-0.2 + (i % 5) * 0.1 + 0.003 * math.sin(i * 2), -0.05 + (i // 5) * 0.1, 0):
            if i < 5: F.vasija(o, [(0.025, 0), (0.0295, 0.0015), (0.0315, 0.02), (0.0345, 0.09), (0.0365, 0.1485)], 0.0016, "cristal", 12, None, 0.012)
            else: F.vasija(o, [(0.027, 0), (0.0315, 0.0015), (0.0375, 0.026), (0.0395, 0.055), (0.0375, 0.0935)], 0.0020, "vidrio_color", 12, "#b9cfc4" if i % 2 else "#d5ddd2", 0.010)


@coc("recetario", "Recetario abierto en su atril", "isla de la cocina", 420, (0.42, 0.2, 0.3))
def recetario(o):
    F.bloque(o, 0.32, 0.18, 0.014, 0.010, "madera_obj", "nogal", 0.003, 2)
    with o.en(0, 0.035, 0.012, rx=22):
        with o.en(0, -0.006, 0.135, rx=90, rz=180): F.bloque(o, 0.34, 0.262, 0.011, 0.012, "madera_obj", "nogal", 0.003, 2, fondo=True)
        with o.en(0, 0.0055, 0.150, rx=90, rz=180): F.abierto(o, 0.41, 0.27, 0.017, (IMP, ATLAS.uv("hojas_receta")), "#a65a40", "papel")
        with o.en(0, 0.018, 0.0): F.bloque(o, 0.34, 0.034, 0.012, 0.006, "madera_obj", "nogal", 0.003, 2, fondo=True)
        for x in (-0.12, 0.12): F.hilo(o, [(x, 0.031, 0.010), (x, 0.033, 0.026), (x, 0.0285, 0.040)], 0.0022, "laton", 5, n=1)


@coc("bascula_cocina", "Báscula de latón con charola", "barra de la cocina", 780)
def bascula_cocina(o):
    c = "#99a69c"
    F.apila(o, [(0.186, 0.186, 0.028, 0), (0.2, 0.2, 0.034, 0.004), (0.2, 0.2, 0.034, 0.014), (0.188, 0.188, 0.030, 0.021), (0.150, 0.130, 0.026, 0.026), (0.132, 0.104, 0.024, 0.040), (0.126, 0.096, 0.024, 0.090), (0.118, 0.088, 0.024, 0.136), (0.096, 0.068, 0.020, 0.148), (0.05, 0.05, 0.018, 0.152)], "brillo", c, 4)
    with o.en(0, 0.0475, 0.085, rx=-90):
        _cuerpo(o, [(0.0475, -0.006), (0.0480, 0.004), (0.0465, 0.0068), (0.0425, 0.0068), (0.0415, 0.0045)], "laton", 22)
        with o.en(0, 0, 0.0046, rz=180): o.extrusion(circulo(0.0418, 40 if o.fino else 22), 0.0002, IMP, uv=ATLAS.uv("esfera_kilos"))
    with o.en(0, 0, 0.150):
        _cuerpo(o, [(0.016, 0), (0.0155, 0.014), (0.030, 0.020)], "laton", 12)
        with o.en(0, 0, 0.019): _cuerpo(o, [(0.040, 0), (0.085, 0.008), (0.118, 0.027), (0.1265, 0.042), (0.1275, 0.0445), (0.1255, 0.0455), (0.1235, 0.0425), (0.115, 0.029), (0.083, 0.0105), (0, 0.0025)], "laton", 24)


@coc("cacerola_esmaltada", "Cacerola de hierro esmaltado", "parrilla o isla", 760, (0.35, 0.27, 0.17))
def cacerola_esmaltada(o):
    c = "#3f6269"; c2 = "#2c484e"
    _cuerpo(o, [(0.110, 0), (0.121, 0.002), (0.1295, 0.012), (0.1330, 0.040), (0.1335, 0.106), (0.1350, 0.110), (0.1340, 0.1125)], "brillo", 26, [c2, c2, mezcla(c, c2, 0.5), c, c, c2, c2])
    _cuerpo(o, [(0.1335, 0.1125), (0.1355, 0.1145), (0.1350, 0.1185), (0.1290, 0.1230), (0.095, 0.1370), (0.045, 0.1460), (0.014, 0.1475)], "brillo", 26, [c2, c2, c, c, c, c, c])
    _cuerpo(o, [(0.0085, 0.146), (0.0080, 0.154), (0.0190, 0.1580), (0.0225, 0.1625), (0.0205, 0.1685), (0, 0.1705)], "laton", 13)
    for s in (-1, 1):
        F.hilo(o, [(s * (0.112 if o.fino else 0.128), -0.056, 0.086), (s * 0.148, -0.050, 0.094), (s * 0.166, -0.034, 0.099), (s * 0.169, 0, 0.100), (s * 0.166, 0.034, 0.099), (s * 0.148, 0.050, 0.094), (s * (0.112 if o.fino else 0.128), 0.056, 0.086)], [0.0115, 0.0088, 0.0078, 0.0076, 0.0078, 0.0088, 0.0115], "brillo", 6, c, 1)
    if o.fino:
        F.torno(o, [(0.0185, 0.1466), (0.0185, 0.1482), (0.0165, 0.1492), (0.0080, 0.1496)], "laton", 20)      # la roseta del pomo
        for r, z in ((0.108, 0.1330), (0.070, 0.1425)):
            with o.en(0, 0, z): F.aro(o, r, 0.0009, "brillo", 26, 4, c)


@coc("galletas_horno", "Charola de galletas recién horneadas", "isla de la cocina por la tarde", 1160, (0.4, 0.28, 0.0205))
def galletas_horno(o):
    F.apila(o, [(0.372, 0.252, 0.014, 0), (0.376, 0.256, 0.016, 0.0015), (0.396, 0.276, 0.022, 0.0165), (0.400, 0.280, 0.024, 0.0180), (0.398, 0.278, 0.023, 0.0192), (0.392, 0.272, 0.020, 0.0180), (0.374, 0.254, 0.015, 0.0035)], "acero_cepillado", None, 3)
    F.tela(o, lambda u, v: ((u - 0.5) * 0.35, (v - 0.5) * 0.236, 0.0042 + 0.006 * abs(2 * u - 1) ** 9 + 0.0006 * math.sin(u * 14 + v * 9)), np.linspace(0, 1, 17 if o.fino else 5), np.linspace(0, 1, 9 if o.fino else 2), "papel", "#dccfb2")
    for i in range(12):
        def f(u, v, i=i):                                                               # cada una se extendió distinto y se agrietó al enfriar
            a = 2 * PI * u; r = 0.0345 * (1 + 0.05 * math.sin(2 * a + i) + 0.03 * math.sin(5 * a + i * 2)) * math.sin(PI / 2 * min(1, v * 1.02)) ** 0.8; g = (1 - v) ** 0.5
            return (r * math.cos(a), r * math.sin(a), 0.0125 * max(0.0, 1 - (r / 0.039) ** 4) ** 0.6 + (0.0016 * math.sin(a * 3 + i) * math.sin(v * 17 + i) if o.fino else 0) if v < 0.98 else 0.0)
        with o.en(-0.135 + (i % 4) * 0.09 + 0.003 * math.sin(i * 3), -0.08 + (i // 4) * 0.08 + 0.003 * math.cos(i * 2), 0.0055, rz=i * 40):
            F.tela(o, f, np.linspace(0, 1, 25 if o.fino else 9), np.linspace(0, 1, 9) if o.fino else [0, 0.45, 1], "comida", lambda u, v: mezcla("#c99456", "#8f5a2a", v ** 3 * 0.9 + 0.12 * math.sin(u * 40 + v * 30)), voltea=False)
            for k in range(9 if o.fino else 3):
                q, a = 0.026 * math.sqrt((k + 0.5) / (9 if o.fino else 3)), k * 2.4 + i
                with o.en(q * math.cos(a), q * math.sin(a), 0.0108 - 0.6 * q * q * 6, rz=k * 50, rx=14 * (F.azar(k, i) - 0.5)): F.facetas(o, [(0.0046, -0.001), (0.0042, 0.0022), (0.002, 0.0034)] + [(0, 0.0034)], 5 if o.fino else 4, "comida_brillo", "#3f2417")


@coc("jarra_limonada", "Jarra de agua fresca con cítricos", "isla, terraza y bar de alberca", 760)
def jarra_limonada(o):
    F.vasija(o, [(0.046, 0), (0.0525, 0.002), (0.058, 0.012), (0.0675, 0.070), (0.0660, 0.120), (0.0565, 0.172), (0.0565, 0.200), (0.0630, 0.228)], 0.0024, "cristal", 18, None, 0.010)
    d = 0.0016 if o.fino else 0.0                                                       # el agua, un pelo adentro del vidrio: así no se asoma en picos por la pared
    _cuerpo(o, [(0.050 - d, 0.012), (0.0555 - d, 0.016), (0.0645 - d, 0.070), (0.0630 - d, 0.120), (0.0550 - d, 0.165), (0, 0.165)], "liquido", 30 if o.fino else 14, ["#d3d79a", "#d3d79a", "#dbdda6", "#e0e2b2", "#e4e6bc", "#e4e6bc"])
    if o.fino:
        F.hilo(o, [(0.0590, 0, 0.1900), (0.0720, 0, 0.1960), (0.0960, 0, 0.1880), (0.1090, 0, 0.1560), (0.1070, 0, 0.1160), (0.0940, 0, 0.0820), (0.0780, 0, 0.0660), (0.0695, 0, 0.0620)], [0.0084, 0.0068, 0.0062, 0.0060, 0.0060, 0.0062, 0.0068, 0.0084], "cristal", 7, None, 1, tapas=False, aplasta=0.85)
        for i in range(7):                                                              # hielos a medio derretir entre la fruta
            a = i * 2.39996 + 0.6; q = 0.034 * math.sqrt((i + 0.6) / 7)
            with o.en(q * math.cos(a), q * math.sin(a), 0.1465 + 0.006 * math.sin(i * 2), rz=i * 47, rx=22 * math.sin(i * 1.3), ry=17 * math.cos(i * 2.1)): F.bloque(o, 0.021, 0.021, 0.020, 0.005, "cristal", None, 0.0035, 3, fondo=True)
    else: F.oreja(o, 0.062, 0.050, 0.190, 0.052, 0.0062, "cristal", None, 0.8, 6, 0.057)
    def rodaja(r, c, piel):                                                             # rodaja con cáscara, blanco y gajos
        _cuerpo(o, [(r - 0.001, 0), (r, 0.0008), (r, 0.0034), (r - 0.001, 0.0042)], "comida_brillo", 14, piel); m = 9 if o.fino else 6
        with o.en(0, 0, 0.0042): o.extrusion(circulo(r - 0.0008, 24 if o.fino else 10), 0.00005, "comida_brillo", "#ece8cc")
        for k in range(m):
            with o.en(0, 0, 0.0044, rz=360 * k / m): b = PI / m * 0.86; o.malla([(r * 0.10, 0, 0), (r * 0.80 * math.cos(b), -r * 0.80 * math.sin(b), 0), (r * 0.86, 0, 0.0006), (r * 0.80 * math.cos(b), r * 0.80 * math.sin(b), 0)], [(0, 1, 2), (0, 2, 3)], "comida_brillo", c, 60)
    for i, (x, y, z, a, b, k) in enumerate(((0.022, 0.012, 0.160, 9, 20, 0), (-0.026, 0.010, 0.163, -12, 100, 1), (0.004, -0.030, 0.1615, 14, 210, 0))):
        with o.en(x, y, z, rx=a, rz=b): rodaja(0.0245 if k == 0 else 0.021, ("#e3c65a", "#b9c86a")[k], ("#d6a92e", "#7f9a3c")[k])
    for i in range(3):
        with o.en(0.0, 0.0, 0.166, rz=i * 120 + 40, rx=0): _hoja(o, 0.034, 0.021, 40, "#5a9a4a", a0=30 + 15 * i, n=3, canal=0.15, onda=0.12)


@coc("mandil_colgado", "Mandil de lino colgado", "gancho de la cocina o del asador", 520)
def mandil_colgado(o):
    """Peto recortado en curva, cintas de cuero al cuello, bolsa grande y la falda que se abre en pliegues."""
    c = "#7d8478"
    def f(u, v):
        e = 2 * u - 1; t = min(1.0, max(0.0, (v - 0.16) / 0.20)); w = 0.115 + 0.175 * (t * t * (3 - 2 * t)) ** 0.8; k = max(0.0, v - 0.30) / 0.70
        pl = math.sin(e * 8.0 + 0.6) + 0.5 * math.sin(e * 15 + 1.9); return (e * w * (1 - 0.13 * k), 0.013 + 0.010 * (1 - e * e) + 0.014 * k * pl + 0.008 * math.sin(v * 7) * e, -0.13 - 0.85 * v - 0.012 * e * e * (v < 0.02))
    with o.en(0, 0, 1.0):
        F.tela(o, f, np.linspace(0, 1, 49 if o.fino else 13), np.linspace(0, 1, 49) if o.fino else [0, 0.1, 0.2, 0.26, 0.32, 0.38, 0.6, 0.8, 1], "textil", lambda u, v: mezcla(c, "#000000", 0.05 * (0.5 + 0.5 * math.sin((2 * u - 1) * 8 + 0.6 + PI)) * v), voltea=True)
        g = lambda u, v: (lambda p: (p[0], p[1] + 0.005 + 0.004 * math.sin(PI * (u - 0.24) / 0.52), p[2]))(f(u, v))
        F.tela(o, lambda u, v: g(0.24 + 0.52 * u, 0.46 + 0.21 * v), np.linspace(0, 1, 27 if o.fino else 7), np.linspace(0, 1, 10 if o.fino else 3), "textil", lambda u, v: mezcla(c, "#ffffff", 0.05), voltea=True)
        for s in (-1, 1):
            F.hilo(o, [(s * 0.100, 0.018, -0.140), (s * 0.092, 0.016, -0.09), (s * 0.055, 0.010, -0.025), (0, 0.004, 0.0)], 0.0065, "cuero", 5, "#7a5236", 1, aplasta=0.35)
            with o.en(s * 0.101, 0.0235, -0.146, rx=-90): _cuerpo(o, [(0.0065, 0), (0.006, 0.0018), (0, 0.0022)], "laton", 8)
            F.hilo(o, [(s * 0.262, 0.012, -0.44), (s * 0.292, 0.006, -0.50), (s * 0.300, -0.002, -0.62), (s * 0.290, 0.004, -0.76)], 0.0062, "textil", 4, mezcla(c, "#000000", 0.08), 1, aplasta=0.3)
        if o.fino:
            F.puntadas(o, [g(0.25, 0.462 + 0.2 * q / 9) for q in range(10)] + [g(0.25 + 0.5 * q / 20, 0.662) for q in range(21)] + [g(0.75, 0.662 - 0.2 * q / 9) for q in range(10)], "textil", "#cfc8b6", 0.004, 0.0065, 0.0011, 0.0004, (0, 1, 0))
            F.puntadas(o, [f(q / 40, 0.985) for q in range(41)], "textil", "#cfc8b6", 0.004, 0.0065, 0.0011, 0.0004, (0, 1, 0))
            F.puntadas(o, [g(0.5, 0.47 + 0.19 * q / 9) for q in range(10)], "textil", "#cfc8b6", 0.004, 0.0065, 0.0011, 0.0004, (0, 1, 0))


# ── Bar de casa ─────────────────────────────────────────────────────────────────────────────────────────────
bar = _cosa("bar de villa")


@bar("licorera", "Licorera de cristal tallado", "barra y vitrina", 420, (0.1, 0.1, 0.25))
def licorera(o):
    """Cristal cortado: base gruesa, cuerpo con diamantes tallados, hombro de facetas y tapón de gema."""
    n = 16
    if o.fino:                                                                          # el tallado: rombos hundidos en el cuerpo
        P, T, filas = [], [], 9
        for k in range(filas + 1):
            z = 0.016 + 0.100 * k / filas
            for i in range(n): a = 2 * PI * (i + 0.5 * (k % 2)) / n; P.append((0.0495 * math.cos(a), 0.0495 * math.sin(a), z))
        for k in range(filas):
            for i in range(n):
                j = (i + 1) % n; a, b, c, d = k * n + i, k * n + j, (k + 1) * n + i, (k + 1) * n + j
                T += [(a, b, c if k % 2 == 0 else d), (b, d, c) if k % 2 == 0 else (a, d, c)]
        o.malla(np.array(P), np.array(T), "cristal", None, 0)
        F.facetas(o, [(0.043, 0), (0.0495, 0.004), (0.0495, 0.016)], n, "cristal"); F.facetas(o, [(0.0495, 0.116), (0.0485, 0.130), (0.034, 0.149), (0.018, 0.162), (0.0158, 0.172), (0.0162, 0.181)], n, "cristal", None, PI / n)
        _cuerpo(o, [(0.0162, 0.181), (0.0235, 0.186), (0.0240, 0.1885), (0.0215, 0.190), (0.0130, 0.187), (0.0125, 0.170), (0.030, 0.146), (0.0435, 0.128), (0.0440, 0.020), (0, 0.017)], "cristal", 16)
    else: F.facetas(o, [(0.047, 0), (0.050, 0.126), (0.036, 0.147), (0.0165, 0.164), (0.0165, 0.183), (0.0235, 0.189)], 10, "cristal")
    _cuerpo(o, [(0.0435, 0.017), (0.0435, 0.094), (0, 0.094)], "liquido", 12, ["#8a4c14", "#b06e20", "#c48a38"], 180)
    with o.en(0, 0, 0.186):
        F.facetas(o, [(0.0110, 0), (0.0120, 0.006), (0.0225, 0.022), (0.0235, 0.034), (0.0160, 0.052), (0.0070, 0.060)] + [(0.0002, 0.0603)], 8, "cristal")


@bar("charola_espejo", "Charola de espejo con filo de latón", "barra: junta licoreras y vasos", 280, (0.46, 0.3, 0.03))
def charola_espejo(o):
    F.apila(o, [(0.448, 0.288, 0.016, 0), (0.46, 0.30, 0.022, 0.002), (0.46, 0.30, 0.022, 0.0085), (0.456, 0.296, 0.020, 0.0100), (0.446, 0.286, 0.015, 0.0100), (0.444, 0.284, 0.014, 0.0086)], "laton", None, 3, tapa=False)
    with o.en(0, 0, 0.0085): o.extrusion(rect_redondo(0.444, 0.284, 0.014, 3), 0.0002, "espejo")
    P = [(x, y, 0.0275) for x, y in rect_redondo(0.452, 0.292, 0.018, 6 if o.fino else 2)]; o.tubo(P, 0.0024, "laton", 4 if not o.fino else 6, cerrado=True)
    for x, y in [(s * 0.226, t * 0.09) for s in (-1, 1) for t in (-1, 1)] + [(s * q, t * 0.146) for s in (-1, 1) for t in (-1, 1) for q in (0.05, 0.16)]:
        with o.en(x, y, 0.009): _cuerpo(o, [(0.0036, 0), (0.0020, 0.003), (0.0032, 0.009), (0.0020, 0.017)], "laton", 5) if o.fino else o.tubo([(0, 0, 0), (0, 0, 0.017)], 0.0028, "laton", 3, tapas=False)


@bar("sifon", "Sifón de agua mineral", "barra", 520)
def sifon(o):
    _cuerpo(o, [(0.040, 0), (0.0465, 0.002), (0.0495, 0.009), (0.0500, 0.040), (0.0500, 0.165), (0.0465, 0.190), (0.034, 0.214), (0.0230, 0.228), (0.0210, 0.238)], "vidrio_color", 18, "#8fb5ae")
    if o.fino:                                                                          # la malla de acero que lo protege
        for s in (-1, 1):
            for i in range(9): o.tubo([(0.0508 * math.cos(2 * PI * (i / 9 + s * q * 0.33)), 0.0508 * math.sin(2 * PI * (i / 9 + s * q * 0.33)), 0.012 + 0.160 * q) for q in np.linspace(0, 1, 15)], 0.0008, "acero_pulido", 3, tapas=False)
        for z in (0.012, 0.172):
            with o.en(0, 0, z): F.aro(o, 0.0508, 0.0016, "acero_pulido", 20, 4)
    _cuerpo(o, [(0.0225, 0.230), (0.0245, 0.233), (0.0245, 0.246), (0.0205, 0.252), (0.0165, 0.262), (0.0165, 0.284), (0.0125, 0.296), (0.0050, 0.302), (0, 0.303)], "acero_pulido", 14)
    F.hilo(o, [(0, 0.010, 0.272), (0, 0.030, 0.275), (0, 0.050, 0.273), (0, 0.062, 0.262), (0, 0.064, 0.244)], [0.0070, 0.0056, 0.0050, 0.0048, 0.0044], "acero_pulido", 7, n=1)
    F.hilo(o, [(0, -0.012, 0.296), (0, 0.006, 0.308), (0, 0.034, 0.308), (0, 0.060, 0.294), (0, 0.074, 0.278)], [0.0040, 0.0052, 0.0050, 0.0050, 0.0062], "acero_pulido", 6, n=1, aplasta=0.6)


@bar("sacacorchos", "Sacacorchos de alas", "barra", 760)
def sacacorchos(o):
    _cuerpo(o, [(0.0125, 0.0005), (0.0165, 0), (0.0172, 0.003), (0.0168, 0.024), (0.0150, 0.034), (0.0118, 0.040)], "acero_pulido", 14)
    if o.fino:
        with o.en(0, 0, 0.0398): F.torno(o, [(0.0119, 0), (0.0112, 0.0009), (0.0040, 0.0011)], "acero_pulido", 14)
        for z in (0.0060, 0.0215):
            with o.en(0, 0, z): F.aro(o, 0.0172, 0.0006, "acero_pulido", 18, 4)
    for s in (-1, 1):
        with o.en(0, s * 0.0068, 0.0395 if o.fino else 0.036): F.bloque(o, 0.0100, 0.0024, 0.0570 if o.fino else 0.062, 0.001, "acero_pulido", None, 0.0008, 1)
        if o.fino:                                                                      # el perno y los dientes del engrane
            with o.en(s * 0.0105, 0, 0.082):
                for q in (-1, 1): 
                    with o.en(0, q * 0.0036, 0, rx=-90 * q): F.torno(o, [(0.0034, 0), (0.0031, 0.0010), (0, 0.0014)], "acero_pulido", 12)
                for k in range(14):
                    with o.en(ry=k * 360 / 14), o.en(0.0098, 0, 0): o.caja(0.0016, 0.0044, 0.0018, "acero_pulido")
        with o.en(s * 0.0105, 0, 0.082, rx=90): 
            with o.en(0, 0, -0.0035): F.torno(o, [(0, 0), (0.0062, 0), (0.0095, 0.0012), (0.0095, 0.0058), (0.0062, 0.007), (0, 0.007)], "acero_pulido", 9)
        F.hilo(o, [(s * 0.012, 0, 0.082), (s * 0.026, 0, 0.074), (s * 0.034, 0, 0.052), (s * 0.0365, 0, 0.026), (s * 0.0355, 0, 0.010)], [0.0040, 0.0044, 0.0044, 0.0058, 0.0074], "acero_pulido", 10 if o.fino else 6, n=1, aplasta=0.62)
    with o.en(0, 0, 0.096): o.cilindro(0.0078, 0.005, "acero_pulido", 10, bisel=0.001)
    o.cilindro(0.0036, 0.128, "acero_pulido", 7)
    if o.fino:
        for k in range(9):
            with o.en(0, 0, 0.050 + k * 0.0048): F.aro(o, 0.0040, 0.0009, "acero_pulido", 9, 4)
    if o.fino: F.hilo(o, [(0.0034 * math.cos(q * 2.1), 0.0034 * math.sin(q * 2.1), 0.034 - q * 0.0036) for q in range(9)], [0.0014] * 8 + [0.0004], "acero_pulido", 4, n=1)
    else: o.tubo([(0, 0, 0.036), (0, 0, 0.005)], [0.0036, 0.001], "acero_pulido", 3, tapas=False)
    with o.en(0, 0, 0.130, ry=90):
        with o.en(0, 0, -0.034): F.torno(o, [(0, 0), (0.0062, 0.0006), (0.0088, 0.004), (0.0078, 0.018), (0.0086, 0.034), (0.0078, 0.050), (0.0088, 0.064), (0.0062, 0.0674), (0, 0.068)], "madera_obj", 10, "nogal")


@bar("humidor", "Humidor de cedro con puros", "barra, oficina y sala de lectura", 900, (0.32, 0.275, 0.24))
def humidor(o):
    F.apila(o, [(0.316, 0.216, 0.006, 0), (0.32, 0.22, 0.008, 0.002), (0.32, 0.22, 0.008, 0.090), (0.317, 0.217, 0.0065, 0.0915), (0.304, 0.204, 0.003, 0.0915), (0.302, 0.202, 0.002, 0.0800)], "madera_obj", "nogal", 2, tapa=False)
    with o.en(0, 0, 0.080): o.lamina(0.302, 0.202, "madera_obj", "#b98a5e")
    for i in range(8):
        with o.en(-0.126 + i * 0.036, 0.004 * math.sin(i * 2.1), 0.0890, rx=90, rz=0.6 * math.sin(i * 3)):
            with o.en(0, 0, -0.078): F.torno(o, [(0, 0), (0.0072, 0.0006), (0.0098, 0.002), (0.0102, 0.08), (0.0098, 0.140), (0.0070, 0.152), (0, 0.156)], "mate", 9, lambda P: np.stack([mezcla("#5a3722", "#7a4e30", 0.5 + 0.5 * math.sin(p[2] * 190 + math.atan2(p[1], p[0]) * 2)) for p in P]))
            with o.en(0, 0, 0.030): o.cilindro(0.01045, 0.017, "satinado", 9, "#8a2a22" if i % 2 else "#33464f", tapa=False)
            for z in (0.0295, 0.0465) if o.fino else (0.037,):
                with o.en(0, 0, z): o.cilindro(0.0107, 0.0018 if o.fino else 0.004, "laton", 9, tapa=False)
    with o.en(0, -0.108, 0.0895, rx=16):
        with o.en(0, 0, 0.076, rx=90, rz=180):
            F.apila(o, [(0.314, 0.146, 0.006, -0.015), (0.32, 0.152, 0.008, -0.013), (0.32, 0.152, 0.008, 0.013), (0.317, 0.149, 0.006, 0.015), (0.300, 0.132, 0.003, 0.015), (0.298, 0.130, 0.002, 0.006)], "madera_obj", "nogal", 2, fondo=True, tapa=False)
            with o.en(0, 0, 0.0062): o.lamina(0.298, 0.130, "madera_obj", "#b98a5e")
            with o.en(0, 0, 0.0070): o.lamina(0.150, 0.095, IMP, uv=ATLAS.uv("marca_puros"))
            if o.fino:                                                                  # el higrómetro, en la tapa: carátula, aguja y su aro
                with o.en(-0.112, 0, 0.0062):
                    F.torno(o, [(0.0205, 0), (0.0205, 0.0030), (0.0190, 0.0040), (0.0172, 0.0040), (0.0168, 0.0022)], "laton", 26); F.torno(o, [(0.0170, 0.0022), (0, 0.0022)], "satinado", 24, "#efe8d8")
                    for k in range(9):
                        with o.en(rz=-120 + k * 30):
                            with o.en(0, 0.0140, 0.0024): o.lamina(0.0006, 0.0028 if k % 4 == 0 else 0.0016, "satinado", "#2a221c")
                    with o.en(rz=-28):
                        with o.en(0, 0.0045, 0.0027): o.lamina(0.0008, 0.0150, "satinado", "#8a2a22")
                    F.torno(o, [(0.0014, 0.0022), (0.0014, 0.0034), (0, 0.0036)], "laton", 10)
    for x in (-0.10, 0.10):
        with o.en(x, -0.1105, 0.090, ry=90):
            with o.en(0, 0, -0.012): o.cilindro(0.0032, 0.024, "laton", 7, fondo=True)
    with o.en(0, 0.1104, 0.080, rx=90, rz=180): F.bloque(o, 0.022, 0.016, 0.0022, 0.003, "laton", None, 0.0008, 2)
    if not o.fino:
      with o.en(0.105, 0.078, 0.081): _cuerpo(o, [(0.020, 0), (0.020, 0.004), (0.0185, 0.005), (0.0165, 0.005), (0.0160, 0.0042), (0, 0.0042)], "laton", 14)     # el higrómetro


@bar("cenicero_piedra", "Cenicero de piedra con cortapuros", "terraza y sala de lectura", 520)
def cenicero_piedra(o):
    m, c = 48 if o.fino else 16, "#5a5b59"
    def f(u, v):                                                                        # bloque torneado con cuatro muescas para el puro
        a = 2 * PI * u; pf = [(0.070, 0), (0.0785, 0.003), (0.0800, 0.010), (0.0795, 0.030), (0.0770, 0.0355), (0.0680, 0.0360), (0.0630, 0.0320), (0.0560, 0.0150), (0.0400, 0.0110), (0.0, 0.0100)]
        q = v * (len(pf) - 1); k = min(len(pf) - 2, int(q)); t = q - k; r = pf[k][0] * (1 - t) + pf[k + 1][0] * t; z = pf[k][1] * (1 - t) + pf[k + 1][1] * t
        return (r * math.cos(a), r * math.sin(a), min(z, 0.0375 - 0.0135 * math.exp(-((math.sin(2 * a) / 0.24) ** 2)) if z > 0.02 else z))
    F.tela(o, f, np.linspace(0, 1, m + 1), np.linspace(0, 1, 28 if o.fino else 10), "piedra_obj", c, suave=50)
    with o.en(0.123, 0.0, 0.0022, rz=20):
        for s in (-1, 1):
            with o.en(s * 0.028, 0, 0): F.aro(o, 0.0118, 0.0024, "acero_pulido", 12, 5)
        F.bloque(o, 0.038, 0.024, 0.0036, 0.005, "acero_pulido", None, 0.001, 2)
        if o.fino:
            for z in (0.0037,): 
                with o.en(0, 0, z): o.extrusion(circulo(0.0085, 24), 0.0001, "piedra_obj", "#26262a")


@bar("libro_cocteles", "Recetario de coctelería", "barra", 60, (0.17, 0.26, 0.026))
def libro_cocteles(o):
    _libro(o, 0.17, 0.23, 0.025, "#c4643f", celda="tapa_cocina", k=9, liston="#33464f")


@bar("espejo_copas", "Copas colgadas boca abajo de su riel", "techo de la vitrina o sobre la barra", 1060, None)
def espejo_copas(o):
    for x in (-0.18, -0.06, 0.06, 0.18):
        for s in (-1, 1):
            with o.en(x + s * 0.0165, 0, 0.23): 
                if o.fino: F.bloque(o, 0.019, 0.3, 0.0035, 0.002, "laton", None, 0.0008, 1, fondo=True); o.tubo([(s * 0.0105, -0.146, 0.003), (s * 0.0105, 0.146, 0.003)], 0.0028, "laton", 6)
                else: o.caja(0.019, 0.3, 0.0035, "laton")
        with o.en(x, 0, 0.2375): o.caja(0.052, 0.3, 0.0035, "laton")
        for y in (-0.08, 0.06):
            with o.en(x, y, 0.23, rx=180):
                if not o.fino: o.pon("copa_tinto" if y > 0 else "copa_blanco", 0, 0, 0, ligero=True); continue
                h, zt, rc, rb = (0.225, 0.090, 0.0475, 0.0335) if y > 0 else (0.205, 0.087, 0.040, 0.029); hc = h - zt      # copa soplada, de cáliz redondo y labio fino
                _cuerpo(o, [(0.0370, 0), (0.0375, 0.0012), (0.0340, 0.0022), (0.0180, 0.0040), (0.0070, 0.0090), (0.0036, 0.0200), (0.0033, zt * 0.60), (0.0042, zt * 0.92), (0.0085, zt + hc * 0.03), (rc * 0.58, zt + hc * 0.115), (rc * 0.86, zt + hc * 0.235), (rc * 0.98, zt + hc * 0.37), (rc, zt + hc * 0.46), (rc * 0.965, zt + hc * 0.60), (rc * 0.88, zt + hc * 0.78), (rb, h)], "cristal", 22, None, 180)


def _rueda(o, r, c="#232325"):
    """Rueda de carrito: llanta de hule, rin y su horquilla de latón (eje en el origen, de pie viendo a Y)."""
    with o.en(rx=-90): 
        with o.en(0, 0, -0.010): F.torno(o, [(r * 0.62, 0.0015), (r * 0.88, 0.0), (r, 0.0055), (r, 0.0145), (r * 0.88, 0.020), (r * 0.62, 0.0185)], "satinado", 16, c)
        with o.en(0, 0, -0.009): F.torno(o, [(0, 0.0), (r * 0.64, 0.002), (r * 0.64, 0.016), (0, 0.018)], "laton", 13)
    if o.fino:
        for s in (-1, 1): F.hilo(o, [(0, s * 0.0135, 0), (0, s * 0.0135, r * 0.9), (0, s * 0.010, r * 1.12), (0, 0, r * 1.22)], 0.0030, "laton", 5, n=1)


@bar("carrito_bar", "Carrito de bar de latón con dos repisas", "sala de lectura y azotea", 1140, (0.8, 0.46, 0.84))
def carrito_bar(o):
    for z in (0.22, 0.72):
        with o.en(0, 0, z):
            F.bloque(o, 0.72, 0.42, 0.014, 0.05, "madera_obj", "nogal", 0.003, 3, fondo=True)
            o.tubo([(x, y, 0.046) for x, y in rect_redondo(0.722, 0.422, 0.05, 7 if o.fino else 3)], 0.0045, "laton", 4 if not o.fino else 7, cerrado=True)
            for x, y in ((-0.12, 1), (0.12, 1), (-0.12, -1), (0.12, -1)):
                with o.en(x, y * 0.2105, 0.004): o.cilindro(0.0035, 0.042, "laton", 5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            o.tubo([(sx * 0.352, sy * 0.203, 0.055), (sx * 0.352, sy * 0.203, 0.795)], 0.0085, "laton", 7)
            with o.en(sx * 0.352, sy * 0.203, 0.045): _rueda(o, 0.045)
        F.hilo(o, [(sx * 0.352, -0.203, 0.785), (sx * 0.358, -0.200, 0.806), (sx * 0.386, -0.182, 0.822), (sx * 0.392, -0.15, 0.823), (sx * 0.392, 0.15, 0.823), (sx * 0.386, 0.182, 0.822), (sx * 0.358, 0.200, 0.806), (sx * 0.352, 0.203, 0.785)], 0.0085, "laton", 6, n=1)
        if o.fino:
            for z in (0.216, 0.716):
                for sy in (-1, 1):
                    with o.en(sx * 0.352, sy * 0.203, z): o.cilindro(0.0125, 0.022, "laton", 9, bisel=0.002)


# ── Mesa vestida ────────────────────────────────────────────────────────────────────────────────────────────
mes = _cosa("mesa de villa")


def _rosa(o, r, c, c2, capas=3):
    """Rosa abierta que ve a +Z: pétalos en espiral, apretados al centro y vueltos hacia afuera en la orilla."""
    if o.fino:
        for k, (n, R, H, abre, W) in enumerate(((3, 0.15, 0.60, 0.0, 2.7), (4, 0.29, 0.66, 0.02, 2.3), (5, 0.47, 0.70, 0.04, 2.0), (6, 0.68, 0.68, 0.08, 1.80), (7, 0.88, 0.60, 0.13, 1.66))[:capas + 2]):
            for i in range(n):                                                          # cada pétalo es un cuenco: monta sobre el de junto y sólo la orilla se voltea
                f0 = 2 * PI * i / n + k * 0.9 + 0.16 * F.azar(i, k); hh = H * (1 + 0.12 * (F.azar(i, k + 7) - 0.5)); ab = abre * (0.75 + 0.5 * F.azar(i, k + 3))
                def p(u, v, f0=f0, R=R, H=hh, ab=ab, W=W, i=i):
                    e = 2 * u - 1; t = v * (1 - 0.30 * abs(e) ** 2.6 + 0.012 * math.cos(e * 3 + i) * v); q = max(0.0, t - 0.58) / 0.42; a = f0 + e * W / 2 * (0.30 + 0.70 * math.sin(PI / 2 * min(1.0, t * 1.45)))
                    rr = R * math.sin(PI / 2 * min(1.0, 0.10 + t * 1.12)) ** 0.85 + 0.045 * e + ab * q ** 1.7 + 0.022 * math.sin(e * 6.2 + i * 2) * q
                    return (r * rr * math.cos(a), r * rr * math.sin(a), r * (0.03 + H * t ** 1.25 - ab * 1.05 * q ** 2.4 + 0.018 * math.sin(e * 5 + i * 1.7) * q))
                F.tela(o, p, np.linspace(0, 1, 7), (0, 0.34, 0.64, 0.86, 1), "mate", lambda u, v, k=k, i=i: mezcla(mezcla(mezcla(c2, "#5a3a2a", 0.42 - 0.05 * k), c2, min(1.0, v * 1.7)), mezcla(c, "#ffffff", 0.16 * v ** 6 + 0.05 * F.azar(i, k + 11)), (0.42 + 0.13 * k) * v ** 1.2), voltea=False)
        return
    total = (5, 6, 7)[:capas] if o.fino else (3, 4)
    for k, n in enumerate(total):
        q = (k + 1) / len(total)
        for i in range(n):
            with o.en(0, 0, 0.0016 * (len(total) - k), rz=360 * i / n + k * 37): F.petalo(o, r * (0.52 + 0.50 * q), r * (0.80 + 0.28 * q), mezcla(c2, c, q), c, 1.30 - 0.80 * q, 0.42 - 0.12 * q, punta=0.62)
    o.esfera(r * 0.20, "mate", 6, 4, c2, z=r * 0.30)


@mes("centro_flores_bajo", "Centro de flores bajo y largo", "al centro de mesas largas", 1750, (0.6, 0.31, 0.136))
def centro_flores_bajo(o):
    F.apila(o, [(0.43, 0.072, 0.034, 0), (0.452, 0.088, 0.043, 0.005), (0.46, 0.096, 0.047, 0.025), (0.456, 0.092, 0.045, 0.048), (0.450, 0.086, 0.042, 0.050), (0.446, 0.082, 0.040, 0.046)], "loza", "#cfc6b4", 4, tapa=False)
    with o.en(0, 0, 0.044): o.extrusion(rect_redondo(0.446, 0.082, 0.040, 4), 0.0004, "mate", "#4a5a38")
    ramas = ("ramaAncha", "ramaFina", "ramaChica")                                      # follaje escaneado: ramitas verdes y mimosa plateada que caen por la orilla
    for i in range(18):
        x = -0.215 + (i % 9) * 0.0535
        with o.en(x, 0.018 * (1 if i % 2 else -1), 0.045, rz=(i * 137.5) % 360): o.follaje(ramas[i % 3], 0.112 + 0.018 * (i % 3), 0.092 + 0.012 * (i % 2), a0=47 - 8 * (i % 3), cae=66, pliegue=0.30, n=7 if o.fino else 2, tinte=("#ffffff", "#e6f0d6", "#dfe9dc")[(i // 3) % 3], desde=0.10)
    for i in range(11):
        y = 0.030 * math.sin(i * 2.2)
        with o.en(-0.2 + i * 0.04, y, 0.076 + 0.020 * (i % 3), rx=-24 * math.sin(i * 2.2), ry=10 * math.sin(i * 1.3), rz=i * 60):
            c, c2 = (("#ecd6c6", "#dba68c"), ("#f3ecdf", "#e0cda0"), ("#c9785c", "#96442e"))[i % 3]; _rosa(o, (0.036, 0.032, 0.030)[i % 3], c, c2)
    if o.fino:
        for i in range(58):                                                             # follaje corto que tapa la espuma y asoma entre las flores
            x, y = -0.216 + 0.432 * (i + 0.5) / 58, 0.034 * math.sin(i * 2.4)
            with o.en(x, y, 0.045, rz=(i * 137.5) % 360): o.follaje(ramas[i % 3], 0.066 + 0.022 * F.azar(i), 0.060, a0=66 - 24 * F.azar(i, 1), cae=46, pliegue=0.25, n=3, tinte=("#ffffff", "#e9f2da", "#d6e4d2")[i % 3], desde=0.22)
        for i in range(8):                                                              # botones y rosas chicas, más abajo
            y = 0.034 * math.cos(i * 2.6)
            with o.en(-0.182 + i * 0.052, y, 0.060 + 0.012 * F.azar(i), rx=-34 * math.cos(i * 2.6), rz=i * 80): c, c2 = (("#f3ecdf", "#e0cda0"), ("#ecd6c6", "#dba68c"))[i % 2]; _rosa(o, 0.024 + 0.004 * F.azar(i, 3), c, c2, 2)
        for i in range(13):                                                             # ramitas de flor de nube entre las rosas
            with o.en(-0.21 + 0.42 * F.azar(i), 0.05 * (F.azar(i, 1) - 0.5), 0.07, rz=i * 77, rx=-30 * F.azar(i, 2)):
                h = 0.055 + 0.03 * F.azar(i, 3); o.tubo([(0, 0, 0), (0.001, 0.002, h * 0.6), (0, 0.004, h - 0.012)], 0.0005, "mate", 3, "#7a9a5a", tapas=False)
                for k in range(6):                                                      # cada florecita cuelga de su hilo; ninguna del mismo tamaño
                    x, y, z = 0.0095 * math.cos(k * 2.4) * (0.4 + 0.6 * F.azar(k, i)), 0.004 + 0.0095 * math.sin(k * 2.4) * (0.4 + 0.6 * F.azar(k, i)), h - 0.006 * F.azar(i, k + 5)
                    o.tubo([(0, 0.004, h - 0.013), (x, y, z)], 0.00028, "mate", 2, "#8aa86a", tapas=False)
                    with o.en(x, y, z): o.esfera(0.0016 + 0.0009 * F.azar(k, i + 2), "mate", 3, 2, "#f6f3ea", z=0)


@mes("candelabro_triple", "Candelabro de tres brazos", "mesas largas, piano y chimenea", 900, (0.34, 0.1, 0.42))
def candelabro_triple(o):
    _cuerpo(o, [(0.047, 0), (0.0500, 0.0015), (0.0495, 0.005), (0.043, 0.0075), (0.022, 0.012), (0.0115, 0.022), (0.0080, 0.050), (0.0098, 0.074), (0.0150, 0.088), (0.0135, 0.098), (0.0075, 0.110), (0.0068, 0.160), (0.0062, 0.196)], "laton", 16)
    for s in (-1, 1):
        F.hilo(o, [(0, 0, 0.114), (s * 0.034, 0, 0.100), (s * 0.075, 0, 0.098), (s * 0.115, 0, 0.112), (s * 0.140, 0, 0.142), (s * 0.150, 0, 0.176), (s * 0.150, 0, 0.192)], [0.0064, 0.0058, 0.0054, 0.0052, 0.0050, 0.0048, 0.0050], "laton", 6, n=1)
    for i, x in enumerate((-0.15, 0, 0.15)):
        with o.en(x, 0, 0.190 if x else 0.194):
            _cuerpo(o, [(0.0055, 0), (0.0130, 0.0035), (0.0215, 0.0065), (0.0225, 0.0085), (0.0200, 0.0090), (0.0125, 0.0075), (0.0125, 0.0230), (0.0135, 0.0240), (0.0115, 0.0245)], "laton", 13)
            with o.en(0, 0, 0.010, rz=i * 70): _cera(o, 0.0108, 0.180 - 0.012 * i, "#ece3cf", 0.0022, 0.22, i, 10)


@mes("menu_atril", "Menú de la noche impreso", "a la cabecera de la mesa", 130, (0.12, 0.05, 0.18))
def menu_atril(o):
    F.bloque(o, 0.12, 0.045, 0.013, 0.006, "madera_obj", "olivo", 0.002, 2)
    with o.en(0, 0.004, 0.0105, rx=8):
        o.caja(0.1155, 0.0012, 0.1685, "papel", "#ece4d2")
        _de_pie(o, 0.115, 0.168, "carta_menu", 0.0009, 0.0002)


@mes("tarjeta_lugar", "Tarjeta con el lugar de cada invitado", "arriba del plato en la mesa de gala", 60, (0.075, 0.04, 0.045))
def tarjeta_lugar(o):
    for s in (0, 180):
        with o.en(0, 0, 0, rz=s): _de_pie(o, 0.075, 0.048, "tarjeta_sello", 0.0186, 0.0, 22)
    F.hilo(o, [(-0.0375, 0.0003, 0.0446), (0, 0, 0.0449), (0.0375, 0.0003, 0.0446)], 0.0006, "papel", 4, "#ece4d2", 1)


@mes("mantel_largo", "Camino largo de lino con deshilado", "a lo largo de la mesa del comedor", 520, (0.42, 2.4, 0.006))
def mantel_largo(o):
    """Lino lavado con ondas mínimas, dos franjas tejidas en cada punta y barbas anudadas."""
    f = lambda u, v: ((u - 0.5) * 0.42 + 0.0018 * math.sin(v * 21), (v - 0.5) * 2.34, 0.0022 + 0.0009 * math.sin(v * 31 + 3 * math.sin(u * 5)) + 0.0006 * math.sin(u * 17 + v * 6))
    cs = [q / 2.34 for q in (0.05, 0.062, 0.075, 0.105, 0.118, 0.130)]; cortes = [q for k, q in enumerate(cs) if o.fino or k in (2, 3)]; cortes += [1 - q for q in cortes]
    def tono(u, v):
        q = min(v, 1 - v); return "#b08a5e" if cs[2] < q < cs[3] or o.fino and (cs[0] < q < cs[1] or cs[4] < q < cs[5]) else "#d2c7b0"
    F.tela(o, f, np.linspace(0, 1, 17 if o.fino else 3), F.franjas(48 if o.fino else 6, cortes), "textil", tono)
    m = 56 if o.fino else 18
    for s in (-1, 1):
        if not o.fino:                                                                  # de lejos, las barbas son una orilla en picos
            P = [(-0.206 + 0.412 * (i + d) / m, s * y, 0.0024) for i in range(m) for d, y in ((0.05, 1.166), (0.95, 1.166), (0.5, 1.200))]; o.malla(P, [(3 * i, 3 * i + 1, 3 * i + 2)[::s] for i in range(m)], "textil", "#c9bda4", 0); continue
        for i in range(m):
            x, j = -0.206 + 0.412 * i / (m - 1), F.azar(i, s + 1) - 0.5
            o.tubo([(x, s * 1.168, 0.0024), (x + 0.0025 * j, s * 1.183, 0.0022), (x + 0.006 * j, s * 1.200, 0.0014)] if o.fino else [(x, s * 1.168, 0.0024), (x, s * 1.200, 0.0016)], 0.0012 if o.fino else 0.0045, "textil", 3, "#c9bda4", tapas=False)
    if o.fino:
        for s in (-1, 1): F.puntadas(o, [(s * 0.2045, y, 0.0036) for y in (-1.15, 1.15)], "textil", "#c9bda4", 0.004, 0.008, 0.0010, 0.0)


@mes("jarra_talavera", "Jarra de talavera con agua fresca", "mesas de la terraza y desayunador", 760)
def jarra_talavera(o):
    """Barro vidriado a mano: panza llena, pico jalado, asa en cinta y flores de cobalto pintadas sobre blanco hueso."""
    az, bl = "#2b4a80", "#e9e4d6"; pf = [(0.044, 0), (0.049, 0.0015), (0.052, 0.006), (0.066, 0.030), (0.0785, 0.066), (0.0800, 0.092), (0.0710, 0.130), (0.0560, 0.162), (0.0490, 0.182), (0.0500, 0.200), (0.0570, 0.220)]
    pr, _ = F.liso(pf, 4 if o.fino else 1); m = 72 if o.fino else 18; rs, zs = pr[:, 0], pr[:, 1]
    def r_en(z): return float(np.interp(z, zs, rs))
    pico = lambda a, z: 0.017 * math.exp(-(((a - PI + PI) % (2 * PI) - PI) / 0.34) ** 2) * max(0.0, (z - 0.185) / 0.035) ** 1.5
    bandas = ((0.0165, 0.0215), (0.0265, 0.0285), (0.146, 0.1485), (0.153, 0.158), (0.2125, 0.221)) if o.fino else ((0.0165, 0.0225), (0.150, 0.158), (0.2125, 0.221))
    pt = lambda a, z, alza=0.0: (lambda r: (r * math.cos(a), r * math.sin(a), z))(r_en(z) + pico(a, z) + alza)
    vz = sorted(list(np.linspace(0, 0.22, 24) if o.fino else (0, 0.006, 0.030, 0.066, 0.100, 0.130, 0.182, 0.22)) + [q for b in bandas for q in b if q < 0.22 for _ in (0, 1)])
    F.tela(o, lambda u, v: pt(2 * PI * u, v), np.linspace(0, 1, 49 if o.fino else 15), vz, "loza", lambda u, v: bl if o.fino or not any(p <= v <= q for p, q in bandas) else az)
    for a0, a1 in bandas if o.fino else (): F.tela(o, lambda u, v: pt(2 * PI * u, v, 0.0003 if o.fino else 0.0006), np.linspace(0, 1, 49 if o.fino else 15), (a0, min(a1, 0.22)), "loza", az)
    def trazo(a, z, giro, largo, ancho, c, c2, n=5):                                    # una pincelada: nace delgada, se carga y se levanta, siguiendo la panza
        n = n if o.fino else 2; Q, col = [], []
        for i in range(n + 1):
            t = i / n; w = ancho / 2 * math.sin(PI * (0.08 + 0.84 * t)) ** 0.8 * (0.75 + 0.5 * t)
            for s in (-1, 1): x, y = largo * t * math.cos(giro) - s * w * math.sin(giro), largo * t * math.sin(giro) + s * w * math.cos(giro); Q.append(pt(a + x / r_en(z + y), z + y, 0.0007 if o.fino else 0.0016)); col.append(mezcla(c, c2, t))
        from lib import color as _col
        o.malla(np.array(Q), np.array([t for i in range(n) for q in [2 * i] for t in ((q, q + 2, q + 3), (q, q + 3, q + 1))]), "loza", np.array([_col(q) for q in col]), 180)
    for i in range(6):
        a = i * PI / 3 + PI / 6; m = 8 if o.fino else 5
        for k in range(m): g = 2 * PI * k / m + 0.2; trazo(a + 0.0062 * math.cos(g) / 0.08, 0.090 + 0.0062 * math.sin(g), g, 0.0175, 0.0098, az, "#7f9dc9")
        if not o.fino: continue
        with o.en(rz=math.degrees(a)):
            with o.en(r_en(0.090) + 0.0004, 0, 0.090, ry=90): F.torno(o, [(0.0050, 0), (0.0046, 0.0006), (0, 0.0008)], "loza", 12, "#c9983a")
        b = a + PI / 6                                                                  # entre flor y flor, un tallo con sus hojas y dos puntos
        for s in (-1, 1):
            trazo(b, 0.090, s * PI / 2, 0.036, 0.0022, az, az, 6)
            for q in (0.010, 0.021): 
                for e in (-1, 1): trazo(b, 0.090 + s * q, PI / 2 - e * 0.95 if s > 0 else -PI / 2 + e * 0.95, 0.0125, 0.0050, az, "#7f9dc9", 4)
            for d in (-0.13, 0.13): trazo(a + d, 0.090 + s * 0.034, 0, 0.0032, 0.0040, az, az, 3)
        for k in range(9): trazo(a - PI / 6 + k * PI / 27, 0.1665, PI / 2, 0.0065, 0.0030, az, "#7f9dc9", 3)     # orla del cuello
    F.tela(o, lambda u, v: (lambda a, z: ((r_en(z) - 0.005 + pico(a, z)) * math.cos(a), (r_en(z) - 0.005 + pico(a, z)) * math.sin(a), z))(2 * PI * u, 0.22 - 0.07 * v), np.linspace(0, 1, 41 if o.fino else 13), np.linspace(0, 1, 5 if o.fino else 2), "loza", bl, voltea=True)
    o.tubo([((r_en(0.22) - 0.0025 + pico(a, 0.22)) * math.cos(a), (r_en(0.22) - 0.0025 + pico(a, 0.22)) * math.sin(a), 0.2203) for a in [2 * PI * i / (40 if o.fino else 12) for i in range(40 if o.fino else 12)]], 0.0028, "loza", 4, az, cerrado=True)
    with o.en(rz=180): F.oreja(o, 0.074, 0.070, 0.196, 0.040, 0.0068, "loza", az, 0.62, 6, 0.050)


# ── Mayordomo ───────────────────────────────────────────────────────────────────────────────────────────────
may = _cosa("mayordomo")


@may("carrito_servicio", "Carrito de servicio de nogal y latón", "estación del mayordomo, junto a la cocina", 900, (0.95, 0.52, 0.92))
def carrito_servicio(o):
    for z in (0.16, 0.8):
        with o.en(0, 0, z): F.bloque(o, 0.84, 0.48, 0.024, 0.035, "madera_obj", "nogal", 0.005, 3, fondo=True)
    for sx in (-1, 1):
        for sy in (-1, 1):
            o.tubo([(sx * 0.39, sy * 0.21, 0.06), (sx * 0.39, sy * 0.21, 0.80)], 0.0105, "laton", 8)
            with o.en(sx * 0.39, sy * 0.21, 0.05): _rueda(o, 0.05)
            for z in (0.152, 0.184, 0.791, 0.824) if o.fino else (): 
                with o.en(sx * 0.39, sy * 0.21, z): o.cilindro(0.0165, 0.008, "laton", 10, bisel=0.0018)
    F.hilo(o, [(0.39, -0.195, 0.823), (0.405, -0.193, 0.850), (0.445, -0.186, 0.892), (0.462, -0.165, 0.905), (0.462, 0.165, 0.905), (0.445, 0.186, 0.892), (0.405, 0.193, 0.850), (0.39, 0.195, 0.823)], 0.0105, "laton", 7, n=1)
    P = [(x, y, 0.862) for x, y in ((0.41, 0.225), (-0.38, 0.225), (-0.405, 0.20), (-0.405, -0.20), (-0.38, -0.225), (0.41, -0.225))]
    F.hilo(o, P, 0.0042, "laton", 4, n=1)
    for x, y in ((0.2, 0.225), (-0.1, 0.225), (-0.36, 0.225), (0.2, -0.225), (-0.1, -0.225), (-0.36, -0.225)):
        with o.en(x, y, 0.822): o.cilindro(0.0036, 0.040, "laton", 5)


@may("uniforme_doblado", "Uniforme doblado con guantes blancos", "repisa baja del carrito", 720)
def uniforme_doblado(o):
    def prenda(w, l, g, capas, c, z0):                                                  # dobleces planchados: lomo redondo en −X, cantos suaves
        for i in range(capas):
            with o.en(0.002 * math.sin(i * 2.2), 0.0015 * math.cos(i * 1.7), z0 + i * (g - 0.0008), rz=0.6 * math.sin(i * 2.6)):
                def f(u, v):
                    q = 4 * u; y = (v - 0.5) * l; e = min(1.0, (l / 2 - abs(y)) / 0.006) ** 0.5 if abs(y) < l / 2 else 0; r = g / 2
                    if q < 1.5: x, z = w / 2 - q / 1.5 * (w - r), r
                    elif q < 2.5: s = (q - 1.5) * PI; x, z = -w / 2 + r - r * math.sin(s), r * math.cos(s)
                    else: x, z = -w / 2 + r + (q - 2.5) / 1.5 * (w - r), -r
                    return (x, y, r + z * (0.45 + 0.55 * e) + (0.0009 * math.sin(x * 40 + y * 17 + i) if z > 0 else 0))
                F.tela(o, f, [0, 0.02, 0.1875, 0.375, 0.44, 0.5, 0.56, 0.625, 1] if not o.fino else list(np.linspace(0, 0.375, 9)) + list(np.linspace(0.4, 0.625, 9)) + [1.0], [0, 0.02, 0.5, 0.98, 1] if not o.fino else [0, 0.008, 0.025, 0.05] + list(np.linspace(0.1, 0.9, 9)) + [0.95, 0.975, 0.992, 1], "textil", c)
        return z0 + capas * (g - 0.0008)
    z = prenda(0.32, 0.26, 0.018, 3, "#33424b", 0.0) + (0.0032 if o.fino else 0); z = prenda(0.28, 0.22, 0.012, 2, "#ebe5d8", z)
    for s in (-1, 1): F.tela(o, lambda u, v: (0.090 + 0.036 * v - 0.008 * u, s * (0.008 + 0.056 * u), z + 0.0008 + 0.0045 * math.sin(PI * min(1, v * 1.1)) * (1 - 0.5 * u)), (0, 0.5, 1), np.linspace(0, 1, 6 if o.fino else 3), "textil", "#f2ede2", voltea=s < 0)   # el cuello
    for i in range(5 if o.fino else 3):
        with o.en(0.070 - i * 0.034, 0, z): F.torno(o, [(0.0048, 0), (0.0050, 0.0010), (0.0036, 0.0016), (0, 0.0012)], "satinado", 8, "#d9d2c2")
    for i in range(2):                                                                  # guantes de algodón, dedo por dedo
        with o.en(-0.055 + i * 0.045, 0.018 - 0.01 * i, z + 0.0008 + i * 0.0045, rz=16 * i - 4):
            c = "#f6f3eb"; F.apila(o, [(0.056, 0.105, 0.012, 0, 0, -0.030), (0.062, 0.112, 0.016, 0.0035, 0, -0.030), (0.054, 0.104, 0.014, 0.0068, 0, -0.030)], "textil", c, 2)
            for k, (x, L, g) in enumerate(((-0.0225, 0.050, 9), (-0.0075, 0.060, 3), (0.0075, 0.062, -2), (0.0215, 0.048, -9))):
                with o.en(x, 0.016, 0.0034, rz=g): F.hilo(o, [(0, 0, 0), (0, L * 0.5, 0.0006), (0, L * 0.92, 0), (0, L, 0)], [0.0074, 0.0072, 0.0060, 0.0030], "textil", 5, c, 1, aplasta=0.5)
            with o.en(*((0.026, -0.028, 0.0034) if not o.fino else (0.016, -0.046, 0.0036)), rz=-42 if not o.fino else -34): F.hilo(o, [(0, 0, 0), (0, 0.024, 0.0005), (0, 0.044, 0), (0, 0.050, 0)] if not o.fino else [(0, 0, 0), (0, 0.028, 0.0005), (0, 0.054, 0), (0, 0.061, 0)], [0.0095, 0.0080, 0.0062, 0.0030], "textil", 5, c, 1, aplasta=0.5)
            if o.fino:
                for x in (-0.012, 0.0, 0.012): F.hilo(o, [(x, -0.045, 0.0068), (x, -0.015, 0.0074), (x, 0.012, 0.0066)], 0.0009, "textil", 4, "#e2dccd", 1)


@may("tableta_mayordomo", "Tableta con los pedidos de la villa", "carrito de servicio", 180, (0.24, 0.165, 0.009))
def tableta_mayordomo(o):
    F.bloque(o, 0.24, 0.165, 0.0082, 0.012, "acero_cepillado", None, 0.002, 3)
    with o.en(0, 0, 0.0080): F.bloque(o, 0.236, 0.161, 0.0006, 0.0105, "brillo", "#101012", 0.0003, 3, abajo=False)
    _impresa(o, 0.222, 0.148, "v_mayordomo", 0.0088)


def _te_fino(o):
    """El mismo servicio visto de cerca: charola con pestaña y asas, tetera de porcelana con filos de plata, azucarera, pinzas y servilleta."""
    F.apila(o, [(0.440, 0.300, 0.034, 0), (0.452, 0.312, 0.038, 0.0015), (0.460, 0.320, 0.042, 0.0085), (0.4615, 0.3215, 0.0425, 0.0098), (0.459, 0.319, 0.0415, 0.0105), (0.450, 0.310, 0.038, 0.0092), (0.438, 0.298, 0.033, 0.0052), (0.434, 0.294, 0.032, 0.0048)], "plata", None, 5)
    o.tubo([(x, y, 0.0100) for x, y in rect_redondo(0.4605, 0.3205, 0.042, 9)], 0.0016, "plata", 5, cerrado=True)
    o.tubo([(x, y, 0.0050) for x, y in rect_redondo(0.396, 0.256, 0.026, 7)], 0.0006, "plata", 4, cerrado=True)
    for s in (-1, 1): F.hilo(o, [(s * 0.226, -0.068, 0.009), (s * 0.238, -0.064, 0.018), (s * 0.252, -0.048, 0.026), (s * 0.2565, 0, 0.028), (s * 0.252, 0.048, 0.026), (s * 0.238, 0.064, 0.018), (s * 0.226, 0.068, 0.009)], [0.0058, 0.0044, 0.0040, 0.0044, 0.0040, 0.0044, 0.0058], "plata", 6, n=1)
    bl = "#f3efe6"; az = "#5d7f98"
    def paño(u, v, d=0.0):                                                              # mantelito de lino: la charola se ve por la orilla y el paño quita el espejo liso
        x, y = (u - 0.5) * 0.384, (v - 0.5) * 0.246; k = max(0.0, abs(2 * u - 1) ** 9 + abs(2 * v - 1) ** 9 - 1); return (x * (1 - 0.022 * k), y * (1 - 0.032 * k), 0.0061 + d + 0.0005 * math.sin(x * 34 + y * 21) * math.sin(y * 40 - x * 11) + 0.0007 * math.exp(-((x + 0.012 * math.sin(y * 30)) / 0.0035) ** 2))
    F.tela(o, paño, sorted(set(np.linspace(0, 1, 25)) | {0.03, 0.036, 0.964, 0.97, 0.488, 0.512}), sorted(set(np.linspace(0, 1, 17)) | {0.045, 0.054, 0.946, 0.955}), "mate", lambda u, v: "#b9ab8e" if 0.029 < min(u, 1 - u) < 0.037 or 0.044 < min(v, 1 - v) < 0.055 else mezcla("#ece5d6", "#e2d9c6", 0.5 + 0.5 * math.sin(u * 310) * math.sin(v * 230)))
    with o.en(-0.09, 0.02, 0.0062):                                                     # tetera
        _cuerpo(o, [(0.036, 0), (0.0395, 0.0012), (0.0400, 0.0040), (0.0385, 0.0065), (0.0440, 0.0130), (0.0560, 0.0280), (0.0640, 0.0460), (0.0650, 0.0580), (0.0615, 0.0740), (0.0520, 0.0900), (0.0400, 0.1010), (0.0345, 0.1040), (0.0340, 0.1070), (0.0310, 0.1070)], "porcelana", 40, bl, 180, 1)
        _cuerpo(o, [(0.0325, 0.1072), (0.0330, 0.1090), (0.0290, 0.1130), (0.0180, 0.1180), (0.0070, 0.1205), (0.0048, 0.1225), (0.0052, 0.1250), (0.0088, 0.1290), (0.0092, 0.1325), (0.0060, 0.1360), (0, 0.1370)], "porcelana", 30, bl, 180, 1)
        for z, r in ((0.0022, 0.0401), (0.1055, 0.0345), (0.1091, 0.0331), (0.0790, 0.0592)):
            with o.en(0, 0, z): F.aro(o, r, 0.0006, "plata", 40, 3)
        with o.en(0, 0, 0.1362): F.torno(o, [(0.0060, 0), (0.0045, 0.0010), (0, 0.0014)], "plata", 12)
        F.hilo(o, [(-0.052, 0, 0.034), (-0.070, 0, 0.040), (-0.084, 0, 0.056), (-0.092, 0, 0.078), (-0.102, 0, 0.096), (-0.113, 0, 0.104)], [0.0190, 0.0145, 0.0115, 0.0088, 0.0072, 0.0070], "porcelana", 13, bl, 2)
        with o.en(-0.1132, 0, 0.1042, ry=-54): F.aro(o, 0.0068, 0.0009, "plata", 14, 4); F.torno(o, [(0.0060, 0.0004), (0, 0.0002)], "plata", 12, "#5a5648")
        F.hilo(o, [(0.050, 0, 0.0905), (0.066, 0, 0.0975), (0.086, 0, 0.0940), (0.0985, 0, 0.0760), (0.0960, 0, 0.0545), (0.0820, 0, 0.0390), (0.0600, 0, 0.0325)], [0.0084, 0.0056, 0.0050, 0.0048, 0.0050, 0.0054, 0.0086], "porcelana", 11, bl, 2, aplasta=0.82)
        o.tubo([(0.074, 0.0, 0.0995), (0.086, 0, 0.1035), (0.0935, 0, 0.1010)], [0.0036, 0.0030, 0.0012], "porcelana", 6, bl)
        pz = lambda z: float(np.interp(z, (0.028, 0.037, 0.046, 0.052, 0.058, 0.066, 0.074, 0.082, 0.090), (0.0560, 0.0606, 0.0640, 0.0648, 0.0650, 0.0638, 0.0615, 0.0575, 0.0520))); sale = lambda s, z, d: ((pz(z) + d) * math.cos(s / 0.062), (pz(z) + d) * math.sin(s / 0.062), z)
        for cara in (-1, 1):                                                            # una rama de olivo pintada a mano en azul, por los dos lados de la panza
            eje = [(cara * PI / 2 * 0.062 - 0.030 + 0.060 * t, 0.043 + 0.024 * t + 0.006 * math.sin(t * 5.2)) for t in np.linspace(0, 1, 13)]; o.tubo([sale(s, z, 0.0002) for s, z in eje], [0.0007 - 0.00004 * k for k in range(13)], "mate", 3, az)
            for k in range(1, 13):
                (s, z), b = eje[k], (1 if k % 2 else -1) * 0.95 + 0.42 + 0.25 * F.azar(k, cara + 2); L = 0.0150 - 0.0006 * k; tono = mezcla(az, "#a9c0cc", 0.55 * F.azar(k, cara + 5)); P = []
                for t in (0, 0.2, 0.45, 0.7, 0.9, 1):
                    w = 0.0024 * math.sin(PI * min(1.0, t * 0.94 + 0.03)) ** 0.8
                    for e in (-1, 0, 1): P.append(sale(s + L * t * math.cos(b) - e * w * math.sin(b), z + L * t * math.sin(b) + e * w * math.cos(b), 0.0004 + 0.0002 * (e == 0)))
                o.malla(np.array(P), np.array([t for r in range(5) for e in (0, 1) for q in [r * 3 + e] for t in ((q, q + 3, q + 4), (q, q + 4, q + 1))]), "mate", tono, 180)
                if k % 4 == 2:
                    with o.en(*sale(s + 0.004, z - 0.0055, 0.0)): o.esfera(0.0016, "mate", 5, 3, "#3f627c", z=0)
    with o.en(0.16, 0.07, 0.0062):                                                      # azucarera con terrones y sus pinzas
        F.vasija(o, [(0.022, 0), (0.0255, 0.0015), (0.0250, 0.0050), (0.0340, 0.0120), (0.0420, 0.0260), (0.0445, 0.0400), (0.0450, 0.0490)], 0.0022, "porcelana", 36, bl, 0.008, 1)
        with o.en(0, 0, 0.0492): F.aro(o, 0.0440, 0.0008, "plata", 36, 3)
        for i in range(13):
            a, q = i * 2.39996, 0.0265 * math.sqrt((i + 0.3) / 13); col = "#cfa672" if i % 4 == 1 else ("#f7f4ec", "#efeadf")[i % 2]
            with o.en(q * math.cos(a), q * math.sin(a), 0.0320 + 0.012 * (i % 3 == 0) - 0.10 * q, rz=i * 53, rx=14 * math.sin(i), ry=11 * math.cos(i * 2)): F.bloque(o, 0.0125, 0.0125, 0.0115, 0.0012, "mate", col, 0.0010, 1, fondo=True)
    with o.en(0.085, 0.058, 0.0066, rz=-28):
        for s in (-1, 1):
            F.hilo(o, [(0, -0.052, 0.0045), (s * 0.0062, -0.047, 0.0050), (s * 0.0072, -0.020, 0.0052), (s * 0.0060, 0.020, 0.0050), (s * 0.0040, 0.044, 0.0045)], [0.0026, 0.0028, 0.0030, 0.0026, 0.0024], "plata", 5, n=1, aplasta=0.5)
            for q in (-1, 0, 1): o.tubo([(s * 0.0040, 0.043, 0.0045), (s * (0.0050 + 0.0006 * q), 0.050, 0.0045 + 0.0030 * q), (s * 0.0022, 0.056, 0.0045 + 0.0036 * q)], [0.0014, 0.0011, 0.0005], "plata", 4)
    with o.en(0.095, -0.070, 0.0066, rz=6):                                             # servilleta doblada con su cucharita encima
        for k in range(3): 
            with o.en(0.0012 * k, 0.0010 * k, 0.0014 * k): F.bloque(o, 0.128 - 0.003 * k, 0.086 - 0.002 * k, 0.0016, 0.003, "mate", ("#d8d0bf", "#e6dfd0", "#efe9dc")[k], 0.0006, 1)
        F.lomo(o, [(-0.052, 0.004, 0.0062, 0.0022, 0.0010), (-0.040, 0.004, 0.0070, 0.0030, 0.0011), (0.004, 0.004, 0.0078, 0.0016, 0.0010), (0.024, 0.004, 0.0072, 0.0022, 0.0010), (0.032, 0.004, 0.0064, 0.0078, 0.0011), (0.044, 0.004, 0.0062, 0.0092, 0.0011), (0.055, 0.004, 0.0070, 0.0050, 0.0010), (0.058, 0.004, 0.0074, 0.0008, 0.0006)], "plata", None, 7, 2, lado=(0, 1, 0))


@may("servicio_te", "Servicio de té en charola", "carrito, terraza y sala de lectura", 900)
def servicio_te(o):
    if o.fino: _te_fino(o); return
    o.pon("charola_plata", 0, 0, 0)
    with o.en(0, 0, 0.0088): o.lamina(0.384, 0.246, "mate", "#e7dfce")
    o.pon("tetera", -0.09, 0.02, 0.0088)
    o.pon("azucarera", 0.16, 0.07, 0.008, ligero=True)
