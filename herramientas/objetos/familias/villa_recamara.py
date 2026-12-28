# RLR · Isla La Encantada — Ricardo López Reyero
# Familia VILLA, cuarta parte: tocador y vestidor, desayuno en la cama, telescopio, y lo de Villa Horizonte
# (oficina del anfitrión, piano, cine). La ropa de cama, las batas y las amenidades son de «habitacion» y «bano».
import math

import numpy as np

from lib import PI, circulo, curva, mezcla, rect_redondo
from familias.mesa import _cuenco, _vaso
from familias.villa import ATLAS, IMP, _abierto, _cosa, _cuerpo, _de_pie, _hoja, _impresa, _libro

_RLR = "Ricardo López Reyero"
rcm = _cosa("recámara de villa")


@rcm("charola_cama", "Charola de patas para el desayuno en la cama", "sobre la cama", 350, (0.6, 0.36, 0.25))
def charola_cama(o):
    with o.en(0, 0, 0.2):
        o.extrusion(rect_redondo(0.58, 0.34, 0.03), 0.014, "madera_obj", "teca", bisel=0.002)
        for s in (-1, 1):
            with o.en(s * 0.284, 0, 0.012):
                o.caja(0.012, 0.34, 0.036, "madera_obj", "teca", r=0.003)
            with o.en(0, s * 0.164, 0.012):
                o.caja(0.556, 0.012, 0.024, "madera_obj", "teca", r=0.003)
    for sx in (-1, 1):
        for sy in (-1, 1):
            o.tubo([(sx * 0.25, sy * 0.14, 0.2), (sx * 0.26, sy * 0.145, 0.0)], 0.009, "madera_obj", 5, "teca")


@rcm("espejo_tocador", "Espejo de mesa redondo de latón", "tocador de la recámara", 500)
def espejo_tocador(o):
    _cuerpo(o, [(0.075, 0), (0.075, 0.008), (0.012, 0.02), (0.008, 0.03), (0.008, 0.16)], "laton", 12)
    with o.en(0, 0, 0.3, rx=80):
        o.tubo([(0.148 * math.cos(a), 0.148 * math.sin(a), 0) for a in [2 * PI * i / 24 for i in range(24)]], 0.008, "laton", 5, cerrado=True)
        for s in (1,):
            with o.en(0, 0, -0.004, rx=180):
                o.cilindro(0.146, 0.001, "espejo", 24)
        o.cilindro(0.146, 0.003, "laton", 24)


@rcm("joyero", "Joyero abierto con anillos y perlas", "tocador y vestidor", 840)
def joyero(o):
    o.caja(0.24, 0.16, 0.06, "cuero", "#24424e", r=0.004)
    with o.en(0, 0, 0.0602):
        o.lamina(0.22, 0.14, "textil", "#efe6d2")
    for i in range(4):
        with o.en(-0.08 + i * 0.03, 0.03, 0.061):
            o.tubo([(0.0085 * math.cos(a), 0, 0.007 + 0.0085 * math.sin(a)) for a in [i_ * PI / 4 for i_ in range(8)]], 0.0012, "laton" if i % 2 else "plata", 4, cerrado=True)
            with o.en(0, 0, 0.015):
                _cuerpo(o, [(0.001, 0), (0.004, 0.003), (0, 0.005)], "vidrio_color", 5, ("#3a8a6a", "#e8eef0", "#8a2a3a", "#3a5a9a")[i], 0)
    for i in range(20):
        a = i * PI / 10
        with o.en(0.05 + 0.034 * math.cos(a), -0.02 + 0.03 * math.sin(a), 0.0608):
            o.esfera(0.004, "satinado", 5, 3, "#f6f1e8")
    with o.en(0, -0.08, 0.06, rx=18):
        o.caja(0.24, 0.018, 0.12, "cuero", "#24424e", r=0.004)
        with o.en(0, 0.0095, 0.06, rx=90, rz=180):
            o.lamina(0.2, 0.09, "espejo")


@rcm("perfumes", "Frascos de perfume en charola", "tocador y vestidor", 580)
def perfumes(o):
    o.extrusion(rect_redondo(0.26, 0.15, 0.02), 0.008, "piedra_obj", "#e6e0d2", bisel=0.002)
    for x, y, w, h, c in ((-0.08, 0.02, 0.05, 0.075, "#e8b87a"), (-0.01, -0.02, 0.042, 0.1, "#e9b9ae"), (0.06, 0.025, 0.06, 0.06, "#a9cfc8")):
        with o.en(x, y, 0.008):
            o.extrusion(rect_redondo(w, w * 0.6, 0.008), h, "vidrio_color", c, bisel=0.004)
            with o.en(0, 0, h):
                o.cilindro(0.006, 0.01, "laton", 6)
            with o.en(0, 0, h + 0.008):
                o.cilindro(0.012, 0.024, "satinado", 8, "#1c1c1e" if x < 0.03 else "olivo")
    with o.en(0.09, -0.035, 0.008):
        o.esfera(0.018, "vidrio_color", 10, 6, "#d9b8d0")
        with o.en(0, 0, 0.033):
            o.cilindro(0.005, 0.016, "laton", 6)


@rcm("brochas_maquillaje", "Vaso con brochas de maquillaje", "tocador", 450)
def brochas_maquillaje(o):
    _cuerpo(o, [(0.034, 0), (0.036, 0.004), (0.036, 0.09), (0.031, 0.09), (0.03, 0.01), (0, 0.01)], "piedra_obj", 12, "#e6dcd0")
    for i in range(6):
        with o.en(0.012 * math.cos(i), 0.012 * math.sin(i), 0.02, rz=i * 60, rx=-8):
            o.cilindro(0.003, 0.11, "satinado", 5, "#1c1c1e")
            with o.en(0, 0, 0.108):
                o.cilindro(0.005, 0.02, "laton", 6)
                with o.en(0, 0, 0.02):
                    _cuerpo(o, [(0.005, 0), (0.013 - 0.0012 * i, 0.018), (0, 0.034)], "mate", 7, "#c98a7a" if i % 2 else "#4a3428")


@rcm("busto_collar", "Busto con collar", "tocador y vestidor", 850)
def busto_collar(o):
    o.cilindro(0.055, 0.012, "madera_obj", 12, "nogal", bisel=0.002)
    with o.en(0, 0, 0.01):
        o.rejilla(lambda u, v: ((0.03 + 0.055 * math.sin(PI * min(1, 0.3 + v * 0.55)) ** 2 * (1 - 0.4 * v)) * math.cos(2 * PI * u) * (1.2 - 0.5 * v), (0.026 + 0.012 * (1 - v)) * math.sin(2 * PI * u), 0.21 * v), 14, 8, "textil", "#d9cfbb")
    for i in range(15):
        a = PI * (1 + i / 14)
        with o.en(0.045 * math.cos(a), 0.04 - 0.012 * abs(math.cos(a)), 0.15 + 0.055 * math.sin(a)):
            o.esfera(0.0055, "vidrio_color" if i == 7 else "satinado", 6, 4, "#2f9a8a" if i == 7 else "#f1e6cc")


@rcm("relojes_caja", "Estuche de relojes", "vestidor", 1040)
def relojes_caja(o):
    o.caja(0.26, 0.18, 0.05, "madera_obj", "nogal", r=0.003)
    for i in range(6):
        with o.en(-0.08 + (i % 3) * 0.08, -0.042 + (i // 3) * 0.084, 0.05):
            o.mullido(0.056, 0.05, 0.03, "textil", "#efe6d2", r=0.012, n=(1, 1, 1), fondo=False)
            if i != 4:
                with o.en(0, 0, 0.029):
                    o.caja(0.018, 0.052, 0.003, "cuero", ("#5a3820", "#1c1c1e", "#24424e")[i % 3])
                    o.cilindro(0.017, 0.008, "laton" if i % 2 else "acero_pulido", 12)
                    with o.en(0, 0, 0.0083):
                        o.cilindro(0.0145, 0.0004, "satinado", 12, "#f4eedd" if i % 2 else "#1d2a34")


def _ganchera(o, x, c="nogal"):
    with o.en(x, 0, 0):
        o.tubo([(0, 0, 0.0), (0, 0.018, -0.012), (0, 0.0, -0.03), (0, 0, -0.06)], 0.0018, "acero_pulido", 4)


def _prenda(o, x, largo, hombro, c, vuelo=0.0, mangas=0.0, mat="textil", grueso=0.045):
    """Prenda colgada de un gancho en el tubo (z = 0); cuelga en −Z, de canto: la cara grande ve a ±X."""
    _ganchera(o, x)
    with o.en(x, 0, 0):
        def f(u, v):
            a = 2 * PI * u
            w = hombro / 2 * min(1.0, 0.35 + 2.6 * v) if v < 0.25 else hombro / 2 * (1 + vuelo * (v - 0.25))
            g = grueso / 2 * (0.7 + 0.5 * v)
            z = -0.06 - (0.05 * min(1, abs(math.sin(a)) * min(1.0, v * 4)) if v < 0.3 else 0.05) - (largo - 0.05) * v
            return (g * math.cos(a) + 0.006 * math.sin(a * 3 + v * 5), w * math.sin(a), z)
        o.rejilla(f, 12, 6, mat, c, suave=180)
        if mangas:
            for s in (-1, 1):
                o.tubo([(0, s * hombro * 0.44, -0.12), (0.004, s * hombro * 0.52, -0.12 - mangas * 0.5), (0.0, s * hombro * 0.5, -0.12 - mangas)], [0.034, 0.03, 0.024], mat, 6, c)


@rcm("vestidos_colgados", "Vestidos de lino y seda colgados", "clóset y vestidor (cuelgan del tubo)", 800)
def vestidos_colgados(o):
    with o.en(0, 0, 1.4):
        for i, (c, L, v) in enumerate((("#d9714c", 1.25, 0.5), ("#efe6d2", 1.1, 0.35), ("#2f7f8a", 1.3, 0.6))):
            _prenda(o, -0.1 + i * 0.1, L, 0.38, c, v)


@rcm("camisas_colgadas", "Cinco camisas y guayaberas colgadas", "clóset y vestidor (cuelgan del tubo)", 1500)
def camisas_colgadas(o):
    with o.en(0, 0, 0.95):
        for i, c in enumerate(("#f4f1ea", "#a9c4cc", "#efe6d2", "#f4f1ea", "#7a9a92")):
            _prenda(o, -0.16 + i * 0.08, 0.72, 0.42, c, 0.0, 0.5)


@rcm("sacos_colgados", "Dos sacos de lino colgados", "vestidor (cuelgan del tubo)", 640)
def sacos_colgados(o):
    with o.en(0, 0, 1.0):
        for i, c in enumerate(("#24364a", "#c9b38e")):
            _prenda(o, -0.05 + i * 0.1, 0.76, 0.46, c, 0.05, 0.56, grueso=0.07)


def _zapato(o, largo, c, suela="#3a2416", tacon=0.02, alto=0.075):
    o.barrido([(-largo * 0.48, 0.012 + tacon * 0.9, 0.026, 0.024), (-largo * 0.2, 0.01 + tacon * 0.7, 0.028, 0.02), (largo * 0.15, 0.008, 0.04, 0.012), (largo * 0.48, 0.008, 0.026, 0.01)], "cuero", color_=suela, k=1)

    def f(u, v):
        t = v
        y = -largo * 0.47 + largo * 0.95 * t
        w = 0.027 + 0.014 * math.sin(PI * min(1, 0.1 + t * 0.85))
        h = (alto if t < 0.38 else alto - (alto - 0.03) * min(1, (t - 0.38) / 0.4)) * (1 if t < 0.93 else 0.75)
        a = PI * u
        z0 = 0.014 + tacon * max(0, 1 - t / 0.55)
        return (w * math.cos(a) * (1 if t < 0.95 else 0.7), y, z0 + (min(h * math.sin(a) ** 0.5, h * 0.62) if t < 0.36 else h * math.sin(a) ** 0.5))
    o.rejilla(f, 9, 8, "cuero", c, voltea=True)
    if tacon > 0.01:
        with o.en(0, -largo * 0.4, 0):
            o.caja(0.044, 0.05, 0.012 + tacon, "cuero", suela)


@rcm("zapatos_caballero", "Zapatos y mocasines de piel", "repisa baja del vestidor", 800)
def zapatos_caballero(o):
    for x, c in ((-0.17, "#6a3f22"), (0.05, "#24364a")):
        for s in (0, 1):
            with o.en(x + s * 0.1, 0, 0):
                _zapato(o, 0.29, c)


@rcm("sandalias_dama", "Alpargatas de cuña y sandalias", "repisa baja del vestidor", 620)
def sandalias_dama(o):
    for s in (0, 1):
        with o.en(-0.14 + s * 0.09, 0, 0):
            o.barrido([(-0.115, 0.05, 0.027, 0.05), (-0.04, 0.035, 0.026, 0.035), (0.05, 0.012, 0.036, 0.018), (0.12, 0.01, 0.024, 0.012)], "mimbre", color_="#c9a468", k=1)
            for y, z, w in ((0.06, 0.022, 0.036), (-0.07, 0.072, 0.03)):
                o.tubo([(-w, y, z), (-w * 0.6, y, z + 0.03), (w * 0.6, y, z + 0.03), (w, y, z)], 0.013, "textil", 5, "#d9714c", aplasta=0.4)
        with o.en(0.09 + s * 0.09, 0, 0):
            o.barrido([(-0.12, 0.01, 0.026, 0.01), (0.0, 0.008, 0.028, 0.01), (0.07, 0.008, 0.036, 0.01), (0.125, 0.008, 0.02, 0.01)], "cuero", color_="#c98a5a", k=1)
            o.tubo([(-0.03, 0.03, 0.012), (0, 0.075, 0.03), (0.03, 0.03, 0.012)], 0.004, "cuero", 4, "#f1e6cc")


@rcm("sombrereras", "Dos sombrereras apiladas", "entrepaño alto del vestidor", 260)
def sombrereras(o):
    for r, z, h, c in ((0.19, 0, 0.17, "#efe6d2"), (0.16, 0.19, 0.14, "#8aa6a0")):
        with o.en(0, 0, z):
            o.cilindro(r, h, "papel", 18, c, tapa=False)
            with o.en(0, 0, h - 0.02):
                o.cilindro(r + 0.004, 0.04, "papel", 18, "#24424e" if z == 0 else "#efe6d2", bisel=0.004)


@rcm("bolso_mano", "Bolso de piel y mascada", "vestidor y consola", 320)
def bolso_mano(o):
    with o.en(0, 0, 0, rz=180, rx=90):
        with o.en(0, 0.0, -0.055):
            o.extrusion([(-0.13, 0), (0.13, 0), (0.115, 0.18), (0.09, 0.2), (-0.09, 0.2), (-0.115, 0.18)], 0.11, "cuero", "#9a5a34", bisel=0.012, fondo=True)
    o.tubo(curva([(-0.07, 0, 0.19), (-0.06, 0, 0.3), (0, 0, 0.33), (0.06, 0, 0.3), (0.07, 0, 0.19)], 2), 0.006, "cuero", 5, "#5a3820")
    with o.en(0, 0.057, 0.15):
        o.caja(0.03, 0.006, 0.02, "laton")
    o.tubo([(0.06, 0.012, 0.3), (0.075, 0.03, 0.25), (0.07, 0.05, 0.17), (0.085, 0.052, 0.1)], [0.008, 0.012, 0.014, 0.02], "textil", 6, "#2f9a9a", aplasta=0.5)


@rcm("telescopio", "Telescopio de latón y nogal en trípode", "balcón de la recámara y azotea", 620)
def telescopio(o):
    for i in range(3):
        a = i * 2.094 + 0.5
        o.tubo([(0.03 * math.cos(a), 0.03 * math.sin(a), 1.12), (0.42 * math.cos(a), 0.42 * math.sin(a), 0.01)], [0.014, 0.011], "madera_obj", 6, "nogal")
        o.tubo([(0, 0, 0.55), (0.23 * math.cos(a), 0.23 * math.sin(a), 0.55)], 0.004, "laton", 4)
    _cuerpo(o, [(0.02, 0.5), (0.02, 0.56)], "laton", 8)
    _cuerpo(o, [(0.045, 1.1), (0.05, 1.14), (0.02, 1.17), (0.02, 1.24)], "laton", 10)
    with o.en(0, 0, 1.28, rx=-68):
        with o.en(0, 0, -0.42):
            _cuerpo(o, [(0, 0), (0.02, 0), (0.02, 0.07), (0.03, 0.075), (0.03, 0.14), (0.046, 0.15), (0.046, 0.86), (0.054, 0.865), (0.054, 0.98), (0.046, 0.98), (0.044, 0.93), (0, 0.93)], "laton", 14, suave=30)
            _cuerpo(o, [(0.0475, 0.22), (0.0475, 0.78)], "madera_obj", 14, "nogal")
            with o.en(0, -0.075, 0.2):
                o.cilindro(0.012, 0.26, "laton", 8, fondo=True)


@rcm("binoculares", "Binoculares marinos con correa", "balcón y azotea", 490)
def binoculares(o):
    for s in (-1, 1):
        with o.en(s * 0.034, 0, 0):
            _cuerpo(o, [(0, 0), (0.027, 0), (0.029, 0.01), (0.027, 0.07), (0.02, 0.09), (0.02, 0.125), (0.016, 0.127), (0, 0.124)], "cuero", 12, "#2a2a2c", 30)
            with o.en(0, 0, 0.09):
                o.cilindro(0.0205, 0.008, "laton", 12, tapa=False)
    with o.en(0, 0, 0.05):
        o.caja(0.03, 0.02, 0.05, "satinado", "#1c1c1e", r=0.003)
    o.tubo(curva([(-0.06, 0, 0.08), (-0.11, 0.03, 0.02), (-0.06, 0.08, 0.004), (0.06, 0.08, 0.004), (0.11, 0.03, 0.02), (0.06, 0, 0.08)], 2), 0.004, "cuero", 4, "#5a3820", aplasta=0.4)


@rcm("escalera_toallas", "Escalera de teca con toallas", "recargada en el muro del baño", 510, None)
def escalera_toallas(o):
    for s in (-1, 1):
        o.tubo([(s * 0.25, 0.32, 0.015), (s * 0.23, 0.03, 1.75)], 0.017, "madera_obj", 6, "teca")
    for i in range(5):
        t = 0.16 + i * 0.18
        with o.en(0, 0.32 - 0.29 * t, 1.75 * t, ry=90):
            with o.en(0, 0, -0.245):
                o.cilindro(0.012, 0.49, "madera_obj", 6, "teca")
    for i, (t, c, w) in enumerate(((0.88, "#f4f2ec", 0.4), (0.52, "#cfe0dc", 0.34))):
        with o.en(0, 0.32 - 0.29 * t, 1.75 * t + 0.016):
            o.colgada(w, 0.42, "rizo", c, pliegues=2, fondo=0.006, sep=0.034, atras=0.6)


@rcm("banca_teca", "Banca de teca para el baño", "junto a la tina o la regadera", 320, (0.7, 0.32, 0.44))
def banca_teca(o):
    for i in range(5):
        with o.en(0, -0.13 + i * 0.065, 0.415):
            o.caja(0.7, 0.056, 0.025, "madera_obj", "teca", r=0.004)
    for s in (-1, 1):
        for y in (-0.12, 0.12):
            with o.en(s * 0.29, y, 0):
                o.caja(0.045, 0.045, 0.415, "madera_obj", "teca")
        with o.en(s * 0.29, 0, 0.35):
            o.caja(0.035, 0.2, 0.05, "madera_obj", "teca")
    with o.en(0, 0, 0.12):
        o.caja(0.56, 0.2, 0.02, "madera_obj", "teca")


# ── Villa Horizonte: oficina, piano y cine ──────────────────────────────────────────────────────────────────
hor = _cosa("oficina, música y cine")


@hor("partitura", "Partitura abierta", "atril del piano", 20, None)
def partitura(o):
    _de_pie(o, 0.46, 0.3, "partitura", 0.004, 0.0, 14)
    with o.en(0, 0, 0, rx=14):
        o.caja(0.46, 0.004, 0.3, "papel", "#efe6d2")


@hor("metronomo", "Metrónomo de nogal", "sobre el piano", 160)
def metronomo(o):
    P = [(-.055, -.05, 0), (.055, -.05, 0), (.055, .05, 0), (-.055, .05, 0), (-.022, -.02, .2), (.022, -.02, .2), (.022, .016, .2), (-.022, .016, .2)]
    o.malla(np.array(P), np.array([(0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7), (4, 5, 6), (4, 6, 7), (0, 2, 1), (0, 3, 2)]), "madera_obj", "nogal", suave=0)
    with o.en(0.0, 0.05, 0.03, rx=9.5, ry=12):
        o.cilindro(0.0018, 0.19, "acero_pulido", 5)
        with o.en(0, 0, 0.11):
            o.caja(0.018, 0.008, 0.02, "laton")
    for s in (-1, 1):
        with o.en(s * 0.045, 0, -0.0):
            o.cilindro(0.008, 0.004, "laton", 6)


@hor("palomitas", "Caja de palomitas", "mesa entre butacas del cine", 510)
def palomitas(o):
    w0, w1, h = 0.05, 0.065, 0.17
    u0, v0, u1, v1 = ATLAS.uv("palomitas")
    for k in range(4):
        with o.en(0, 0, 0, rz=90 * k):
            o.malla(np.array([(-w0, w0, 0), (w0, w0, 0), (w1, w1, h), (-w1, w1, h)]), np.array([(1, 0, 3), (1, 3, 2)]), IMP, uv=np.array([(u0, v1), (u1, v1), (u1, v0), (u0, v0)]), suave=0)
    for i in range(24):
        a, r = i * 2.4, 0.055 * math.sqrt(i / 24)
        with o.en(r * math.cos(a), r * math.sin(a), h - 0.01 + 0.02 * (1 - r / 0.055)):
            o.esfera(0.013 + 0.003 * (i % 3), "comida", 5, 3, ("#f6eccb", "#f1dc9a", "#fbf4dc")[i % 3])


@hor("proyector", "Proyector de cine en su repisa", "muro trasero del cine", 270)
def proyector(o):
    with o.en(0, 0, 0.0):
        o.caja(0.42, 0.36, 0.13, "satinado", "#1c1c1e", r=0.014)
    with o.en(-0.09, 0.18, 0.07, rx=-90):
        _cuerpo(o, [(0.05, 0), (0.05, 0.03), (0.04, 0.03), (0.036, 0.012), (0, 0.012)], "satinado", 14, "#3a3a3e")
        with o.en(0, 0, 0.013):
            o.cilindro(0.035, 0.001, "luz_pantalla", 14, "#cfe0ff")
    for i in range(6):
        with o.en(0.06 + i * 0.022, 0.1805, 0.03):
            o.caja(0.012, 0.002, 0.07, "satinado", "#0c0c0e")


@hor("cobija_cine", "Cobija doblada y cojín para la función", "butacas del cine", 420)
def cobija_cine(o):
    o.mullido(0.4, 0.3, 0.07, "textil", "#7a2f2a", r=0.03, n=(3, 2, 1), arruga=0.004)
    with o.en(0, 0, 0.066):
        o.mullido(0.38, 0.28, 0.05, "textil", "#8a3a34", r=0.024, n=(3, 2, 1), arruga=0.004, semilla=3)


@hor("laptop", "Computadora portátil abierta", "escritorio", 120, None)
def laptop(o):
    o.caja(0.32, 0.22, 0.012, "acero_cepillado", r=0.003)
    with o.en(0, 0.03, 0.0126):
        with o.en(0, 0, 0, rz=0):
            o.lamina(0.28, 0.1, IMP, uv=ATLAS.uv("teclado"))
    with o.en(0, -0.07, 0.0126):
        o.lamina(0.1, 0.06, "satinado", "#b4b4b2")
    with o.en(0, 0.108, 0.01, rx=-16):
        o.caja(0.32, 0.007, 0.21, "acero_cepillado", r=0.002)
        with o.en(0, -0.004, 0.108, rx=90):
            o.lamina(0.3, 0.185, IMP, uv=ATLAS.uv("p_trabajo"))


@hor("lampara_banquero", "Lámpara de escritorio con pantalla verde", "escritorio y sala de lectura", 320, None)
def lampara_banquero(o):
    _cuerpo(o, [(0.08, 0), (0.08, 0.012), (0.02, 0.025), (0.009, 0.04), (0.009, 0.3)], "laton", 12)
    with o.en(0, 0.0, 0.33, ry=90):
        with o.en(0, 0, -0.13):
            o.revolucion([(0.055, 0), (0.06, 0.01), (0.06, 0.25), (0.055, 0.26)], "brillo", 10, "#1f5a3e", arco_=(90, 270))
            with o.en(0, 0, 0.04):
                o.cilindro(0.011, 0.18, "luz_pantalla", 6, "#ffe0a8", fondo=True)
    o.tubo([(0.03, 0, 0.3), (0.03, 0, 0.22)], 0.0012, "laton", 3)


@hor("carpeta_piel", "Carpeta de piel con papel de carta y pluma", "escritorio", 160, None)
def carpeta_piel(o):
    o.caja(0.5, 0.36, 0.006, "cuero", "#3a4a44", r=0.002)
    for s in (-1, 1):
        with o.en(s * 0.225, 0, 0.0064):
            o.lamina(0.05, 0.36, "cuero", "#2a3834")
    with o.en(0.02, 0, 0.0066, rz=3):
        o.lamina(0.22, 0.3, "papel", "#f7f3e6")
        with o.en(0, 0, 0.0004):
            o.lamina(0.19, 0.13, IMP, uv=ATLAS.uv("plano_villa"))
    with o.en(0.15, 0.02, 0.012, rz=20):
        o.tubo([(0, -0.07, 0), (0, 0.06, 0), (0, 0.075, -0.002)], [0.005, 0.005, 0.001], "brillo", 6, "#1c1c1e")


@hor("portaplumas", "Portaplumas de piedra con pluma fuente", "escritorio", 260)
def portaplumas(o):
    o.caja(0.18, 0.08, 0.022, "piedra_obj", "#2f4a44", r=0.004)
    with o.en(0.05, 0, 0.02, rx=24):
        _cuerpo(o, [(0.008, 0), (0.012, 0.02)], "laton", 8)
        o.tubo([(0, 0, 0.0), (0, 0, 0.12), (0, 0, 0.15)], [0.004, 0.0065, 0.004], "brillo", 7, "#1c1c1e")
    with o.en(-0.045, 0, 0.022):
        _cuerpo(o, [(0.024, 0), (0.026, 0.004), (0.026, 0.035), (0.016, 0.04), (0.016, 0.046), (0, 0.048)], "vidrio_color", 8, "#24364a", 20)


@hor("pisapapeles", "Pisapapeles de cristal con burbuja azul", "escritorio y librero", 220)
def pisapapeles(o):
    _cuerpo(o, [(0.028, 0), (0.04, 0.014), (0.04, 0.034), (0.026, 0.054), (0, 0.062)], "cristal", 14, suave=180)
    with o.en(0, 0, 0.01):
        _cuerpo(o, [(0, 0), (0.024, 0.006), (0.012, 0.02), (0.005, 0.034), (0, 0.036)], "vidrio_color", 10, "#1f7a9a", 180)


@hor("telefono_mesa", "Teléfono de disco crema", "escritorio y buró", 510)
def telefono_mesa(o):
    o.extrusion(rect_redondo(0.18, 0.2, 0.03), 0.05, "brillo", "#efe6d2", bisel=0.014)
    with o.en(0, -0.01, 0.045):
        o.extrusion(rect_redondo(0.12, 0.12, 0.03), 0.045, "brillo", "#efe6d2", bisel=0.014)
    with o.en(0, -0.062, 0.062, rx=52):
        o.cilindro(0.04, 0.006, "laton", 14)
        for i in range(8):
            with o.en(0.027 * math.cos(i * 0.6), 0.027 * math.sin(i * 0.6), 0.0062):
                o.cilindro(0.005, 0.0006, "satinado", 6, "#2a1e18")
    o.tubo(curva([(-0.1, 0.02, 0.1), (-0.085, 0.02, 0.118), (0, 0.02, 0.124), (0.085, 0.02, 0.118), (0.1, 0.02, 0.1)], 2), [0.022, 0.02, 0.012, 0.012, 0.011, 0.012, 0.012, 0.02, 0.022], "brillo", 8, "#efe6d2")


@hor("maqueta_villa", "Maqueta de la villa en madera y acrílico", "oficina y galería", 580)
def maqueta_villa(o):
    o.caja(0.62, 0.46, 0.03, "madera_obj", "nogal", r=0.004)
    with o.en(0, 0, 0.03):
        o.caja(0.58, 0.42, 0.008, "madera_obj", "#d9b88a")
    for x, y, z, w, d, h, c in ((-0.02, -0.07, 0.038, 0.38, 0.17, 0.004, "#f4f0e6"), (-0.02, -0.07, 0.1, 0.44, 0.23, 0.007, "#f4f0e6"), (-0.09, -0.1, 0.163, 0.28, 0.17, 0.007, "#f4f0e6"),
                                (-0.205, -0.07, 0.04, 0.008, 0.17, 0.12, "teca"), (0.165, -0.07, 0.04, 0.008, 0.17, 0.06, "#f4f0e6"), (-0.02, -0.15, 0.04, 0.37, 0.006, 0.06, "#f4f0e6"), (-0.1, -0.15, 0.106, 0.22, 0.006, 0.057, "#f4f0e6")):
        with o.en(x, y, z):
            o.caja(w, d, h, "madera_obj" if c == "teca" else "satinado", c)
    with o.en(-0.08, 0.1, 0.0385):
        o.caja(0.24, 0.12, 0.002, "vidrio_color", "#3aa0a8")
    for i in range(6):
        with o.en((0.24, -0.25, 0.22, -0.26, 0.1, 0.25)[i], (0.12, 0.14, -0.02, -0.02, 0.17, -0.16)[i], 0.038):
            o.cilindro(0.0015, 0.04, "laton", 4)
            with o.en(0, 0, 0.032):
                o.esfera(0.02, "mate", 7, 5, "#6f8a5a")


@hor("mapa_enrollado", "Planos enrollados en su bote", "oficina", 260)
def mapa_enrollado(o):
    _cuerpo(o, [(0.1, 0), (0.105, 0.01), (0.105, 0.36), (0.097, 0.36), (0.095, 0.02), (0, 0.02)], "cuero", 14, "#7a4a2a")
    for i in range(5):
        with o.en(0.045 * math.cos(i * 1.26), 0.045 * math.sin(i * 1.26), 0.02, rx=4 * math.sin(i * 2), ry=4 * math.cos(i * 2)):
            o.cilindro(0.022, 0.5 + 0.05 * (i % 3), "papel", 8, "#f1ead6" if i % 2 else "#e0d2ae")
