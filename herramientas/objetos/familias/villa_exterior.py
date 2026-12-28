# RLR · Isla La Encantada — Ricardo López Reyero
# Familia VILLA, quinta parte: terraza, alberca privada, snorkel, asador y azotea.
import math

import numpy as np

from lib import PI, circulo, curva, mezcla, rect_redondo
from familias.mesa import _cuenco, _hielos, _llama
from familias.villa import ATLAS, IMP, _cosa, _cuerpo, _hoja, _impresa, _libro, _maceta

_RLR = "Ricardo López Reyero"
alb = _cosa("alberca de villa")


@alb("toallas_rollo", "Pirámide de toallas de alberca enrolladas", "deck y borde del jacuzzi", 670)
def toallas_rollo(o):
    for i in range(6):
        fila = 0 if i < 3 else 1 if i < 5 else 2
        x = (i - 1) * 0.125 if fila == 0 else (i - 3.5) * 0.125 if fila == 1 else 0
        with o.en(x, 0, fila * 0.106, rz=90):
            o.rollo(0.061, 0.4, "rizo", ("#f4f2ec", "#2f9aa0", "#f4f2ec")[i % 3], vueltas=1.7, seg=8)


@alb("cesto_toallas", "Cesto de fibra con toallas de alberca", "junto a los camastros", 830)
def cesto_toallas(o):
    _cuerpo(o, [(0.24, 0), (0.27, 0.02), (0.29, 0.42), (0.3, 0.45), (0.275, 0.45), (0.26, 0.1), (0, 0.1)], "mimbre", 18, "#b8925a")
    for i in range(6):
        a, r = i * 1.047, 0.15 if i else 0
        with o.en(r * math.cos(a), r * math.sin(a), 0.2):
            with o.en(0, 0, 0.17, ry=90):
                o.rollo(0.068, 0.34, "rizo", "#f4f2ec" if i % 2 else "#2f9aa0", vueltas=1.6, seg=8)


@alb("bloqueador", "Bloqueador y aceite de coco", "mesita entre camastros", 260)
def bloqueador(o):
    with o.en(-0.035, 0, 0):
        o.extrusion(rect_redondo(0.055, 0.032, 0.014), 0.125, "satinado", "#e8a23a", bisel=0.006)
        with o.en(0, 0, 0.123):
            o.cilindro(0.013, 0.026, "satinado", 10, "#f4eedd")
        with o.en(0, 0.0165, 0.065, rx=90, rz=180):
            o.lamina(0.045, 0.05, IMP, uv=ATLAS.uv("et_bloqueador"))
    with o.en(0.04, 0.01, 0):
        _cuerpo(o, [(0.021, 0), (0.023, 0.004), (0.023, 0.1), (0.01, 0.115), (0.01, 0.125)], "vidrio_color", 10, "#c98a3a")
        with o.en(0, 0, 0.124):
            o.cilindro(0.013, 0.02, "madera_obj", 8, "olivo")


@alb("lentes_sol", "Lentes de sol de carey", "mesitas, libros y barra de alberca", 320)
def lentes_sol(o):
    for s in (-1, 1):
        c = [(s * 0.034 + 0.027 * math.cos(a) * (1 + 0.1 * math.sin(a)), 0.0, 0.024 + 0.021 * math.sin(a)) for a in [i * PI / 6 for i in range(12)]]
        o.tubo(c, 0.0026, "brillo", 4, "#5a3018", cerrado=True)
        o.malla(np.array([(s * 0.034, 0, 0.024)] + c), np.array([(0, 1 + i, 1 + (i + 1) % 12) for i in range(12)]), "brillo", "#1a1e20", suave=180)
        o.tubo([(s * 0.062, 0, 0.034), (s * 0.064, -0.09, 0.03), (s * 0.06, -0.13, 0.008)], 0.0026, "brillo", 4, "#5a3018")
    o.tubo([(-0.008, 0, 0.03), (0.008, 0, 0.03)], 0.0026, "brillo", 4, "#5a3018")


@alb("libro_playa", "Novela boca abajo a media lectura", "camastro y mesita", 60, None)
def libro_playa(o):
    for s in (-1, 1):
        with o.en(0, 0, 0.05, ry=s * 24):
            with o.en(s * 0.07, 0, -0.012):
                o.caja(0.138, 0.205, 0.011, "papel", "#efe6d2")
                with o.en(0, 0, 0.0113):
                    o.lamina(0.142, 0.21, IMP if s > 0 else "papel", None if s > 0 else "#1d4a57", uv=ATLAS.uv("portada_mar") if s > 0 else None)


def _chancla(o, c, correa):
    o.barrido([(-0.13, 0.002, 0.03, 0.014), (-0.04, 0.002, 0.028, 0.014), (0.05, 0.002, 0.042, 0.014), (0.1, 0.002, 0.036, 0.013), (0.135, 0.003, 0.012, 0.012)], "satinado", color_=c, k=1)
    for s in (-1, 1):
        o.tubo([(0.0, 0.085, 0.015), (s * 0.026, 0.045, 0.045), (s * 0.034, -0.005, 0.015)], 0.0055, "cuero", 4, correa, aplasta=0.6)


@alb("sandalias_playa", "Dos pares de sandalias de playa", "orilla de la alberca y regadera", 520)
def sandalias_playa(o):
    for x, y, rz, c, k in ((-0.16, 0, 4, "#c9a468", "#5a3820"), (0.13, 0.05, -12, "#2f7f8a", "#efe6d2")):
        for s in (0, 1):
            with o.en(x + s * 0.1, y + s * 0.03, 0, rz=rz + s * 7):
                _chancla(o, c, k)


@alb("bolsa_playa", "Bolsa de palma con toalla y sombrero", "junto a los camastros", 700)
def bolsa_playa(o):
    o.rejilla(lambda u, v: ((0.18 + 0.05 * v) * math.copysign(abs(math.cos(2 * PI * u)) ** 0.7, math.cos(2 * PI * u)), (0.09 + 0.02 * v) * math.copysign(abs(math.sin(2 * PI * u)) ** 0.8, math.sin(2 * PI * u)), 0.32 * v), 18, 5, "mimbre", lambda P: np.stack([mezcla("#d9bd86", "#c4643f", 1.0 if 0.1 < p[2] < 0.17 else 0.0) for p in P]))
    with o.en(0, 0, 0.004):
        o.lamina(0.34, 0.16, "mimbre", "#b8925a")
    for s in (-1, 1):
        o.tubo(curva([(-0.1, s * 0.105, 0.3), (-0.08, s * 0.1, 0.48), (0.08, s * 0.1, 0.48), (0.1, s * 0.105, 0.3)], 2), 0.008, "cuero", 5, "#7a4a2a")
    with o.en(-0.04, 0, 0.27, rz=8):
        o.rollo(0.065, 0.3, "rizo", "#f4f2ec", vueltas=1.6, seg=8)
    with o.en(0.13, 0.02, 0.25, rx=12, ry=20):
        o.cilindro(0.028, 0.16, "acero_cepillado", 10, bisel=0.005)


@alb("flotador_dona", "Flotador redondo a rayas", "flotando en la alberca", 700)
def flotador_dona(o):
    R, r = 0.36, 0.115
    o.rejilla(lambda u, v: ((R + r * math.cos(2 * PI * v)) * math.cos(2 * PI * u), (R + r * math.cos(2 * PI * v)) * math.sin(2 * PI * u), r + r * math.sin(2 * PI * v)), 24, 9, "satinado",
              lambda P: np.stack([mezcla("#f6f1e6", "#d9714c", 1.0 if int((math.atan2(p[1], p[0]) + PI) / (PI / 6) + 0.02) % 2 else 0.0) for p in P]))


@alb("colchon_agua", "Colchón inflable con cabecera", "flotando en la alberca", 940, None)
def colchon_agua(o):
    for i in range(6):
        with o.en(-0.275 + i * 0.11, 0, 0):
            o.mullido(0.112, 1.75, 0.11, "satinado", "#2f9aa0" if i % 2 else "#f6f1e6", r=0.052, n=(1, 3, 1), fondo=False)
    with o.en(0, -0.74, 0.08):
        o.mullido(0.64, 0.26, 0.12, "satinado", "#f6f1e6", r=0.055, n=(3, 1, 1), infla=0.01)


@alb("pelota_playa", "Pelota de playa", "alberca y deck", 300, (0.36, 0.36, 0.36))
def pelota_playa(o):
    o.esfera(0.18, "satinado", 18, 9, lambda P: [tuple(mezcla(("#f6f1e6", "#d9714c", "#f6f1e6", "#2f9aa0", "#f6f1e6", "#e8b84a")[int((math.atan2(p[1], p[0]) + PI) / (PI / 3) + 0.02) % 6], "#ffffff", 0)) for p in P])


@alb("visor_snorkel", "Visor con tubo de snorkel", "caja de snorkel y borde de la alberca", 420)
def visor_snorkel(o):
    with o.en(0, 0, 0.0):
        o.extrusion([(x * (1 - 0.25 * (abs(x) < 0.02 and y < 0)), y) for x, y in rect_redondo(0.17, 0.095, 0.035, 4)], 0.045, "satinado", "#24424e", bisel=0.006)
        with o.en(0, 0, 0.0455):
            for s in (-1, 1):
                with o.en(s * 0.038, 0, 0):
                    o.extrusion(rect_redondo(0.062, 0.066, 0.02, 3), 0.002, "vidrio_color", "#bfe0dc")
    o.tubo([(-0.085, 0, 0.012), (-0.07, -0.02, 0.006), (0.07, -0.02, 0.006), (0.085, 0, 0.012)], 0.006, "satinado", 4, "#1c1c1e", aplasta=0.4)
    o.tubo(curva([(0.05, 0.085, 0.016), (0.085, 0.075, 0.016), (0.115, 0.02, 0.016), (0.12, -0.12, 0.016), (0.1, -0.28, 0.016)], 2), 0.012, "satinado", 7, "#e8862a")


@alb("aletas_buceo", "Par de aletas", "caja de snorkel y muelle", 420)
def aletas_buceo(o):
    for s in (-1, 1):
        with o.en(s * 0.13, 0, 0, rz=-s * 5):
            o.barrido([(-0.12, 0.004, 0.04, 0.02), (0.02, 0.006, 0.046, 0.02), (0.1, 0.004, 0.07, 0.012), (0.42, 0.012, 0.105, 0.006)], "satinado", color_="#2f7f8a", k=1)
            o.rejilla(lambda u, v: (0.044 * math.cos(PI * u), -0.12 + 0.17 * v, 0.02 + 0.06 * math.sin(PI * u) * (0.55 + 0.45 * v)), 8, 2, "satinado", "#1c1c1e", voltea=True)


@alb("caja_snorkel", "Caja de teca con el equipo de snorkel", "terraza, rumbo al mar", 1100)
def caja_snorkel(o):
    for x in (-0.36, 0.36):
        with o.en(x, 0, 0):
            o.caja(0.025, 0.46, 0.3, "madera_obj", "teca", r=0.003)
    for y in (-0.22, 0.22):
        for k in range(3):
            with o.en(0, y, 0.01 + k * 0.1):
                o.caja(0.7, 0.02, 0.085, "madera_obj", "teca")
    with o.en(0, 0, 0.02):
        o.caja(0.7, 0.42, 0.015, "madera_obj", "teca")
    with o.en(-0.12, 0.05, 0.13, rx=16, rz=80):
        o.pon("villa_aletas_buceo", 0, -0.1, 0.05, s=0.9, ligero=True)
    with o.en(0.2, -0.05, 0.18, rx=24, rz=20):
        o.pon("villa_visor_snorkel", 0, 0, 0, ligero=True)


@alb("tabla_paddle", "Tabla de paddle con remo", "recargada en el muro o la pérgola", 520)
def tabla_paddle(o):
    with o.en(0, 0.0, 0.0, rx=8):
        def f(cara):
            return lambda u, v: ((2 * u - 1) * 0.38 * math.sin(PI * min(0.985, max(0.02, v ** 0.9))) ** 0.45, 0.05 + cara * 0.05 * (1 - (2 * u - 1) ** 4), 3.1 * v)
        col_ = lambda P: np.stack([mezcla("#f1e8d6", "#2f9aa0", 1.0 if (p[2] > 2.5 or abs(p[0]) < 0.03) else 0.0) for p in P])
        o.rejilla(f(1), 8, 14, "satinado", col_, voltea=True); o.rejilla(f(-1), 6, 10, "satinado", "#f1e8d6")
        with o.en(0.5, 0.04, 0.0):
            o.tubo([(0, 0, 0.4), (0, 0, 1.95)], 0.014, "madera_obj", 6, "olivo")
            with o.en(0, 0, 0.42, rx=-90):
                o.barrido([(-0.05, 0, 0.014, 0.02), (0.12, 0, 0.09, 0.01), (0.34, 0, 0.1, 0.008), (0.42, 0, 0.05, 0.008)], "satinado", color_="#24424e")
            with o.en(0, 0, 1.95, ry=90):
                with o.en(0, 0, -0.06):
                    o.cilindro(0.014, 0.12, "madera_obj", 6, "olivo", fondo=True)


@alb("palas_playa", "Palas de madera y pelota", "terraza y playa", 380)
def palas_playa(o):
    for s in (0, 1):
        with o.en(s * 0.1, 0, s * 0.012, rz=s * 28):
            o.extrusion([(x, y + 0.1) for x, y in circulo(0.105, 18, 1.1)], 0.011, "madera_obj", "olivo" if s else "teca", bisel=0.002)
            with o.en(0, -0.09, 0):
                o.caja(0.032, 0.17, 0.016, "madera_obj", "nogal", r=0.004)
    with o.en(0.24, 0.02, 0):
        o.esfera(0.028, "satinado", 10, 6, "#e8c23a")


@alb("jabonera_exterior", "Jabón y shampoo en repisa de latón", "regadera exterior", 420, None)
def jabonera_exterior(o):
    with o.en(0, 0.06, 0):
        o.caja(0.32, 0.11, 0.008, "laton")
    for x, c in ((-0.1, "#8aa6a0"), (-0.02, "#e8e2d4")):
        with o.en(x, 0.06, 0.008):
            _cuerpo(o, [(0.03, 0), (0.032, 0.004), (0.032, 0.13), (0.012, 0.145), (0.012, 0.155)], "loza", 10, c)
            o.tubo([(0, 0, 0.15), (0, 0, 0.175), (0, 0.03, 0.176)], 0.0045, "laton", 5)
    with o.en(0.09, 0.06, 0.008):
        o.mullido(0.075, 0.05, 0.026, "cera", "#d9e0c8", r=0.012, n=(1, 1, 1))


# ── Asador ──────────────────────────────────────────────────────────────────────────────────────────────────
asa = _cosa("asador")


@asa("juego_asador", "Pinzas, espátula y cepillo de asador", "colgados del asador", 520)
def juego_asador(o):
    for i, x in enumerate((-0.12, 0, 0.12)):
        with o.en(x, 0.012, 0.45):
            o.tubo([(0, 0, 0), (0, 0.01, -0.012), (0, 0, -0.024)], 0.002, "acero_pulido", 4)
            o.tubo([(0, 0, -0.02), (0, 0, -0.15)], 0.011, "madera_obj", 6, "nogal")
            if i == 0:
                for s in (-1, 1):
                    o.tubo([(0, 0, -0.14), (s * 0.02, 0, -0.3), (s * 0.006, 0, -0.43)], 0.0045, "acero_pulido", 4, aplasta=0.5)
            elif i == 1:
                o.tubo([(0, 0, -0.14), (0, 0, -0.32)], 0.004, "acero_pulido", 5)
                with o.en(0, 0, -0.44):
                    o.caja(0.08, 0.003, 0.13, "acero_pulido")
            else:
                with o.en(0, 0, -0.4):
                    o.caja(0.04, 0.022, 0.26, "madera_obj", "nogal", r=0.005)
                with o.en(0, 0.022, -0.39):
                    o.caja(0.034, 0.022, 0.11, "hierro")


@asa("parrillada", "Parrilla con carne, camarones, elotes y nopales", "sobre la rejilla del asador", 1290, None)
def parrillada(o):
    def bistec(x, y, w, l, rz, c="#6a3424"):
        with o.en(x, y, 0, rz=rz):
            o.mullido(w, l, 0.026, "comida_brillo", c, r=0.012, n=(2, 2, 1), infla=0.004, fondo=False)
            for k in range(3):
                with o.en(0, (k - 1) * l * 0.26, 0.0278, rz=24):
                    o.lamina(w * 0.8, 0.007, "comida", "#1e100a")
    bistec(-0.28, 0.08, 0.12, 0.18, 12); bistec(-0.28, -0.12, 0.13, 0.16, -20); bistec(-0.13, 0.06, 0.11, 0.17, 5, "#7a3c28")
    for i in range(3):                                                             # elotes
        with o.en(0.02, -0.14 + i * 0.075, 0.024, rz=90 + 6 * i):
            with o.en(0, 0, 0, rx=90):
                with o.en(0, 0, -0.085):
                    _cuerpo(o, [(0, 0), (0.017, 0.004), (0.023, 0.05), (0.02, 0.13), (0.006, 0.17)], "comida_brillo", 8, ["#a86a1e", "#e8b83a", "#d99a2a", "#e8c24a", "#c98a24"], 20)
    for i in range(3):                                                             # brochetas de camarón
        with o.en(0.2, 0.12 - i * 0.075, 0.016, rz=-4 + 4 * i):
            o.tubo([(-0.12, 0, 0), (0.15, 0, 0)], 0.002, "madera_obj", 3, "olivo")
            for k in range(5):
                with o.en(-0.08 + k * 0.045, 0, 0, rz=30):
                    if k % 2:
                        o.caja(0.024, 0.024, 0.014, "comida_brillo", ("#4f8a3a", "#c8402a", "#e8c23a")[i])
                    else:
                        o.tubo([(0.016 * math.cos(a), 0.016 * math.sin(a), 0.006) for a in (0, 1, 2, 3, 4)], [0.008, 0.009, 0.008, 0.006, 0.003], "comida_brillo", 5, "#e8764a")
    for i in range(2):                                                             # nopales
        with o.en(-0.12 + 0.3 * i, -0.13 - 0.03 * i, 0, rz=30 * i - 10):
            o.extrusion([(x, y) for x, y in circulo(0.055, 12, 1.5)], 0.01, "comida_brillo", "#4f7a34", bisel=0.002)


@asa("charola_carnes", "Tabla con cortes crudos y romero", "barra del asador", 820)
def charola_carnes(o):
    o.extrusion(rect_redondo(0.46, 0.28, 0.03, 3), 0.022, "madera_obj", "nogal", bisel=0.003)
    for i, (x, y, w, l, rz) in enumerate(((-0.13, 0.02, 0.13, 0.18, 10), (0.02, -0.01, 0.12, 0.19, -8), (0.15, 0.03, 0.1, 0.16, 20))):
        with o.en(x, y, 0.022, rz=rz):
            o.mullido(w, l, 0.03, "comida_brillo", "#a8322e", r=0.013, n=(2, 2, 1), fondo=False)
            with o.en(w * 0.42, 0, 0.004):
                o.mullido(0.022, l * 0.94, 0.027, "comida_brillo", "#f1e0cc", r=0.01, n=(1, 1, 1), fondo=False)
    for i in range(8):
        with o.en(-0.03 + 0.012 * i, 0.09 + 0.004 * (i % 3), 0.024, rz=60 + i * 24):
            _hoja(o, 0.05, 0.006, 10, "#4a6a44", a0=14, n=2)


@asa("canasta_elotes", "Canasta con elotes, chiles y limones", "barra del asador", 1080)
def canasta_elotes(o):
    _cuerpo(o, [(0.13, 0), (0.17, 0.03), (0.18, 0.1), (0.188, 0.108), (0.17, 0.106), (0.15, 0.03), (0, 0.03)], "mimbre", 16, "#c09a62")
    for i in range(4):
        with o.en(-0.07 + i * 0.046, 0.02, 0.09 + 0.01 * (i % 2), rx=70):
            with o.en(0, 0, -0.1):
                _cuerpo(o, [(0.01, 0), (0.025, 0.05), (0.023, 0.14), (0.005, 0.19)], "comida_brillo", 7, "#e8c24a", 20)
                for k in range(3):
                    with o.en(0, 0, 0.0, rz=k * 120 + 40):
                        o.barrido([(0.024, 0.0, 0.002, 0.002), (0.034, 0.06, 0.022, 0.002), (0.03, 0.12, 0.012, 0.002), (0.05, 0.17, 0.002, 0.002)], "comida", color_="#7a9a4a")
    for i in range(5):
        with o.en(0.1 * math.cos(i * 1.2 - 1.8), 0.1 * math.sin(i * 1.2 - 1.8), 0.08):
            o.esfera(0.022, "comida_brillo", 8, 5, "#8ab03a", sx=1.1)


@asa("saco_carbon", "Saco de carbón de encino", "bajo el asador", 250, None)
def saco_carbon(o):
    o.mullido(0.3, 0.18, 0.44, "papel", "#c9ae7a", r=0.04, n=(2, 1, 3), infla=0.012)
    with o.en(0, 0.105, 0.22, rx=90, rz=180):
        o.lamina(0.24, 0.2, IMP, uv=ATLAS.uv("et_carbon"))
    with o.en(0, 0, 0.42):
        o.caja(0.2, 0.05, 0.05, "papel", "#b89a62", r=0.01)


@asa("lena_apilada", "Leña apilada", "junto al fuego y al asador", 700)
def lena_apilada(o):
    k = 0
    for f in range(4):
        for i in range(6 - f):
            with o.en((i - (5 - f) / 2) * 0.11, 0, 0.055 + f * 0.094, rx=90, ry=0):
                with o.en(0, 0, -0.17):
                    r = 0.05 + 0.006 * math.sin(k * 2.7)
                    o.cilindro(r, 0.34, "madera_obj", 7, ("#6a4a30", "#7a5a3c", "#5a3f2a")[k % 3], tapa=False)
                    for z in (0, 0.34):
                        with o.en(0, 0, z, rx=180 if z == 0 else 0):
                            o.revolucion([(r, 0), (0, 0.001)], "madera_obj", 7, "#d9b88a")
            k += 1


# ── Azotea y terraza ────────────────────────────────────────────────────────────────────────────────────────
ter = _cosa("terraza y azotea")


@ter("antorcha", "Antorcha de latón con flama", "orillas de la terraza de noche", 220)
def antorcha(o):
    o.cilindro(0.11, 0.02, "hierro", 12, bisel=0.004)
    with o.en(0, 0, 0.018):
        o.cilindro(0.013, 1.35, "madera_obj", 7, "nogal", tapa=False)
    _cuerpo(o, [(0.014, 1.34), (0.05, 1.4), (0.055, 1.5), (0.03, 1.52), (0.012, 1.53)], "laton", 10)
    _llama(o, 1.52, 0.16)


@ter("agave_maceta", "Agave en maceta de barro", "azotea y terraza", 850)
def agave_maceta(o):
    _maceta(o, 0.21, 0.34, "barro")
    for i in range(20):
        t = i / 20
        with o.en(0, 0, 0.32 + 0.05 * t, rz=i * 137.5):
            o.barrido([(0.02, 0, 0.022, 0.014), (0.12, 0.08 + 0.1 * t, 0.036 - 0.01 * t, 0.012), (0.26 - 0.1 * t, 0.16 + 0.22 * t, 0.02, 0.008), (0.34 - 0.18 * t, 0.22 + 0.27 * t, 0.001, 0.002)], "comida", color_=("#7a9a8a", "#8aaa98", "#6a8a7a")[i % 3])


@ter("bugambilia_maceta", "Bugambilia en maceta grande", "terraza y azotea", 900)
def bugambilia_maceta(o):
    _maceta(o, 0.23, 0.42, "#e4ddcd")
    for i in range(5):
        a = i * 1.257
        o.tubo([(0.03 * math.cos(a), 0.03 * math.sin(a), 0.4), (0.14 * math.cos(a), 0.14 * math.sin(a), 0.85), (0.3 * math.cos(a), 0.3 * math.sin(a), 1.12)], [0.012, 0.008, 0.004], "madera_obj", 4, "#6a5040")
    for i in range(46):                                          # ramas floridas escaneadas y, entre ellas, sus hojas
        t = (i + 0.5) / 46
        a, b = i * 2.39996, math.acos(1 - 1.65 * t)
        flor = i % 3 != 2
        with o.en(0.10 * math.sin(b) * math.cos(a), 0.10 * math.sin(b) * math.sin(a), 0.90 + 0.12 * math.cos(b), rz=math.degrees(a) - 90, ry=25 * (i % 3 - 1)):
            o.follaje("florBugan" if flor else "ramaArbusto", 0.44 + 0.07 * (i % 4), 0.36, a0=90 - math.degrees(b) * 0.95, cae=48, pliegue=0.1, n=3,
                      tinte=("#e0287a", "#f0488e", "#c81e6a")[i % 3 if i % 5 else 1] if flor else "#ffffff")


@ter("farol_mimbre", "Farol de mimbre con vela", "piso de la terraza y de la azotea", 700)
def farol_mimbre(o):
    o.cilindro(0.13, 0.014, "madera_obj", 14, "teca")
    for z, r in ((0.03, 0.135), (0.16, 0.165), (0.3, 0.13)):
        o.tubo([(r * math.cos(a), r * math.sin(a), z) for a in [i * PI / 7 for i in range(14)]], 0.006, "mimbre", 4, "#b8925a", cerrado=True)
    for i in range(14):
        a = i * PI / 7
        o.tubo([(0.13 * math.cos(a), 0.13 * math.sin(a), 0.012), (0.165 * math.cos(a), 0.165 * math.sin(a), 0.16), (0.128 * math.cos(a), 0.128 * math.sin(a), 0.305)], 0.0045, "mimbre", 3, "#c9a468", tapas=False)
    o.cilindro(0.04, 0.12, "cera", 10, "#f3ead6"); _llama(o, 0.125, 0.035)
    o.tubo(curva([(-0.12, 0, 0.3), (-0.09, 0, 0.42), (0.09, 0, 0.42), (0.12, 0, 0.3)], 2), 0.007, "cuero", 5, "#7a4a2a")


@ter("champana_hielera", "Champaña en hielera de pie con dos copas", "borde del jacuzzi", 1400)
def champana_hielera(o):
    o.pon("cubitera", 0, 0, 0)
    o.pon("copa_espumoso_servida", 0.2, 0.05, 0); o.pon("copa_espumoso_servida", 0.2, -0.06, 0)
