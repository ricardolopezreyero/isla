# RLR · Isla La Encantada — Ricardo López Reyero
# Familia HABITACIÓN, sección clóset: ganchos, batas, pantuflas, caja fuerte, plancha, lavandería y ropa de quien
# está hospedado. Las prendas colgadas tienen el origen en la BARRA (z = 0) y caen hacia abajo; van en el plano XZ.
import math

import numpy as np

from familias.habitacion import CUERO, CUERO_OSC, cara, gancho_alambre, hoja, suela
from lib import PI, curva, mezcla, objeto, rect_redondo

_RLR = "Ricardo López Reyero"


def prenda(o, medio, fondo, largo, mat, color_, pliegues=5, hondo=0.012, z0=-0.10, nu=36, nv=14, hombro=0.075, abre=0.0):
    """Cuerpo de una prenda colgada: tubo aplanado que nace en los hombros y se ondula hacia el dobladillo.
    `medio(v)` y `fondo(v)` dan el medio ancho y el medio grueso a cada altura (v = 0 hombros, 1 dobladillo)."""
    def f(u, v):
        a = 2 * PI * u
        w, d = medio(v), fondo(v)
        c, s = math.cos(a), math.sin(a)
        x = w * math.copysign(abs(c) ** 0.85, c)
        y = d * math.copysign(abs(s) ** 0.7, s) + hondo * v ** 1.2 * math.sin(a * pliegues + 0.7) + hondo * 0.4 * math.sin(a * pliegues * 2 + v * 4)
        z = z0 - hombro * abs(x / max(medio(0), 1e-6)) ** 1.2 * (1 - v) - largo * v - 0.008 * v * math.sin(a * 3)
        return (x, y, z)
    o.rejilla(f, nu, nv, mat, color_, voltea=True)
    o.rejilla(lambda u, v: tuple(np.array(f(u, 1.0)) * (1 - v) + np.array([0, 0, f(u, 1.0)[2] + 0.02]) * v), nu, 1, mat, mezcla(color_, "#3a3024", 0.35), voltea=True)


def manga(o, lado, r, largo, mat, color_, x0, z0=-0.165, cae=0.07, puno=None):
    p = curva([(lado * x0, 0, z0), (lado * (x0 + cae * 0.6), 0.004, z0 - largo * 0.35), (lado * (x0 + cae * 0.8), 0.012, z0 - largo * 0.7), (lado * (x0 + cae), 0.020, z0 - largo)], 2)
    n = len(p)
    o.tubo(p, [r * (0.95 + 0.12 * math.sin(i * 1.9)) for i in range(n)], mat, 9, color_, aplasta=0.55)
    if puno:
        q = np.array(p[-1]); d = q - np.array(p[-2]); d /= np.linalg.norm(d)
        o.tubo([q - d * 0.055, q - d * 0.050, q + d * 0.004, q + d * 0.006], [r * 1.0, r * 1.14, r * 1.14, r * 0.95], mat, 9, puno, aplasta=0.62)


def _bata(c, c2):
    def f(o):
        gancho_alambre(o, 0.40)
        prenda(o, lambda v: 0.215 + 0.045 * v, lambda v: 0.052 + 0.028 * math.sin(PI * min(1, v * 1.1)) + 0.012 * v, 1.02, "rizo", c, pliegues=4, hondo=0.015)
        for s in (-1, 1):
            manga(o, s, 0.072, 0.50, "rizo", c, 0.185, puno=c2)
            p = curva([(s * 0.050, -0.045, -0.085), (s * 0.075, 0.030, -0.100), (s * 0.062, 0.076, -0.25), (s * 0.030, 0.094, -0.42), (s * 0.006 - 0.006, 0.100, -0.54)], 3)       # cuello chal
            o.tubo(p, [0.030 + 0.008 * math.sin(PI * i / (len(p) - 1)) for i in range(len(p))], "rizo", 7, c2, aplasta=0.42)
        with o.en(0, 0, -0.60):                                       # cinturón anudado
            o.revolucion([(0.236, 0), (0.246, 0.008), (0.246, 0.046), (0.236, 0.054)], "rizo", 28, c2, suave=180, sy=0.415)
        with o.en(0.0, 0.104, -0.595):
            o.mullido(0.062, 0.036, 0.058, "rizo", c2, r=0.016, n=(1, 1, 1))
        for s, L in ((-1, 0.36), (1, 0.30)):
            o.tubo(curva([(s * 0.012, 0.112, -0.575), (s * 0.030, 0.122, -0.68), (s * 0.026, 0.118, -0.575 - L)], 3), 0.022, "rizo", 6, c2, aplasta=0.4)
        for s in (-1, 1):                                             # bolsas
            with o.en(s * 0.135, 0.082, -0.88, rx=-3):
                o.mullido(0.125, 0.018, 0.14, "rizo", mezcla(c, "#ffffff", 0.2), r=0.008, n=(1, 1, 1))
    return f


objeto("bata_blanca", "Bata de rizo blanca", "clóset", donde="clóset o gancho del baño", max_tris=3580)(_bata("#f6f3ec", "#efe9dc"))
objeto("bata_arena", "Bata de rizo color arena", "clóset", donde="clóset o gancho del baño", max_tris=3580)(_bata("#d9c7a6", "#c9b38e"))


@objeto("gancho_madera", "Gancho de nogal", "clóset", medidas=(0.43, 0.014, 0.19), donde="barra del clóset", max_tris=310)
def gancho_madera(o):
    with o.en(0, 0, 0.177):
        gancho_alambre(o, 0.42)


@objeto("gancho_faldas", "Gancho con pinzas", "clóset", donde="barra del clóset", max_tris=470)
def gancho_faldas(o):
    with o.en(0, 0, 0.21):
        gancho_alambre(o, 0.38)
        o.tubo([(-0.17, 0, -0.195), (0.17, 0, -0.195)], 0.003, "laton", 5)
        for s in (-1, 1):
            o.tubo([(s * 0.165, 0, -0.155), (s * 0.165, 0, -0.195)], 0.002, "laton", 4)
            with o.en(s * 0.11, 0, -0.21):
                o.caja(0.032, 0.014, 0.022, "laton", r=0.002)


def _camisa(c, largo=0.70, manga_=0.26, rayas=None, mat="textil"):
    def f(o):
        gancho_alambre(o, 0.40)
        prenda(o, lambda v: 0.205 + 0.03 * v, lambda v: 0.030 + 0.020 * math.sin(PI * min(1, v * 1.2)), largo, mat, c, pliegues=3, hondo=0.010, nv=8, nu=28)
        for s in (-1, 1):
            manga(o, s, 0.060, manga_, mat, c, 0.178)
            o.tubo(curva([(s * 0.045, -0.032, -0.080), (s * 0.058, 0.018, -0.095), (s * 0.016, 0.046, -0.145)], 3), 0.022, mat, 6, mezcla(c, "#ffffff", 0.25), aplasta=0.35)
        for i in range(5):
            with o.en(0.0, 0.050 + 0.004 * math.sin(i), -0.20 - i * 0.105, rx=-90):
                o.cilindro(0.0055, 0.004, "brillo", 8, "#efe9dc")
    return f


objeto("camisa_lino", "Camisa de lino celeste", "clóset", donde="colgada en el clóset", max_tris=1900)(_camisa("#a9c9d4", manga_=0.50))
objeto("guayabera", "Guayabera blanca", "clóset", donde="colgada en el clóset", max_tris=1900)(_camisa("#f3efe4", largo=0.74))


def _vestido(c, c2):
    def f(o):
        gancho_alambre(o, 0.36)
        prenda(o, lambda v: 0.150 - 0.030 * math.exp(-((v - 0.32) / 0.12) ** 2) + 0.17 * max(0, v - 0.3) ** 1.1, lambda v: 0.036 + 0.05 * v, 1.12, "textil", c, pliegues=7, hondo=0.022, z0=-0.17, hombro=0.015, nu=44, nv=16)
        for s in (-1, 1):
            o.tubo([(s * 0.10, 0.02, -0.185), (s * 0.115, 0, -0.11), (s * 0.10, -0.02, -0.185)], 0.004, "textil", 4, c2)
        with o.en(0, 0, -0.17 - 1.12 * 0.32 - 0.018):
            o.revolucion([(0.124, 0), (0.127, 0.018), (0.124, 0.036)], "textil", 24, c2, suave=180, sy=0.42)
    return f


objeto("vestido_coral", "Vestido largo coral", "clóset", donde="colgado en el clóset", max_tris=2910)(_vestido("#e07a5c", "#f3d9b8"))
objeto("vestido_mar", "Vestido largo azul mar", "clóset", donde="colgado en el clóset", max_tris=2910)(_vestido("#2f7f8a", "#e8d9b0"))


def _pantufla(o, pie, c, c2, sello=True):
    """Pantufla de rizo cerrada: suela gruesa, plantilla afelpada y empeine en media luna."""
    w, l = 0.100, 0.275
    o.extrusion(suela(w, l, pie), 0.014, "mate", "#cbb68e", bisel=0.002, fondo=True)
    with o.en(0, 0, 0.013):
        o.extrusion(suela(w * 0.95, l * 0.965, pie), 0.011, "rizo", c, bisel=0.005)

    def f(u, v, k=1.0):
        a = PI * u
        y = -0.02 + 0.150 * v
        ancho = (0.050 * (1 - 0.10 * v - 0.62 * v ** 4)) * k
        alto = (0.054 * (1 - 0.35 * v ** 1.6)) * k * math.sqrt(max(0.0, 1 - v ** 6))
        return (-ancho * math.cos(a) + pie * 0.002, y - 0.022 * math.sin(a) * (1 - v), 0.012 + alto * math.sin(a) ** 0.75)
    o.rejilla(f, 12, 8, "rizo", c); o.rejilla(lambda u, v: f(u, v * 0.96, 0.88), 12, 5, "rizo", mezcla(c, "#5a4a34", 0.3), voltea=True)
    borde = [f(i / 12, 0.0, 0.94) for i in range(13)]
    o.tubo(borde, 0.0065, "rizo", 6, c2)


def _par(c, c2):
    def f(o):
        for s in (-1, 1):
            with o.en(s * 0.062, 0.004 * s, 0, rz=-s * 4):
                _pantufla(o, s, c, c2)
    return f


objeto("pantuflas_blancas", "Pantuflas de rizo", "clóset", medidas=(0.235, 0.29, 0.065), donde="clóset, junto a la cama, baño", max_tris=2120)(_par("#f6f3ec", "#c9b38e"))
objeto("pantuflas_arena", "Pantuflas color arena", "clóset", medidas=(0.235, 0.29, 0.065), donde="clóset, junto a la cama, baño", max_tris=2120)(_par("#d9c7a6", "#1f7f86"))


@objeto("caja_fuerte", "Caja fuerte con teclado", "clóset", medidas=(0.42, 0.374, 0.23), donde="sobre los cajones del clóset", max_tris=350)
def caja_fuerte(o):
    o.caja(0.42, 0.36, 0.23, "satinado", "#33363a", r=0.006)
    with o.en(0, 0.178, 0.014):
        o.caja(0.392, 0.012, 0.202, "satinado", "#3d4146", r=0.004)
    cara(o, "telefono", 0.070, 0.092, x=-0.08, y=0.1845, z=0.055)
    with o.en(-0.08, 0.184, 0.158):
        o.caja(0.082, 0.002, 0.026, "luz_pantalla", "#7fe0c0")
    with o.en(0.09, 0.184, 0.115, rx=-90):
        o.revolucion([(0.030, 0), (0.028, 0.003), (0.013, 0.004), (0.012, 0.001)], "acero_cepillado", 14)
        o.caja(0.012, 0.075, 0.012, "acero_pulido", r=0.003)


@objeto("plancha_vapor", "Plancha de vapor", "clóset", medidas=(0.13, 0.285, 0.15), donde="repisa del clóset", max_tris=620)
def plancha_vapor(o):
    c = curva([(-0.055, -0.13), (0.055, -0.13), (0.058, -0.03), (0.036, 0.08), (0.0, 0.15), (-0.036, 0.08), (-0.058, -0.03)], 2, cerrada=True)
    o.extrusion(c, 0.012, "acero_pulido", bisel=0.002, fondo=True)
    with o.en(0, 0, 0.012):
        o.extrusion([(x * 0.93, y * 0.95) for x, y in c], 0.045, "satinado", "#f1efe9", bisel=0.014)
    o.tubo(curva([(0, 0.075, 0.05), (0, 0.055, 0.105), (0, 0.0, 0.132), (0, -0.075, 0.128), (0, -0.115, 0.09), (0, -0.115, 0.04)], 2), 0.0155, "satinado", 8, "#1f7f86", aplasta=0.8)
    with o.en(0, 0.02, 0.055):
        o.cilindro(0.017, 0.012, "satinado", 10, "#1f7f86", bisel=0.002)


@objeto("burro_planchar", "Burro de planchar plegado", "clóset", medidas=(0.40, 0.075, 1.25), donde="de pie dentro del clóset", max_tris=470)
def burro_planchar(o):
    c = curva([(-0.18, 0.0), (0.18, 0.0), (0.18, 0.75), (0.13, 1.06), (0.0, 1.25), (-0.13, 1.06), (-0.18, 0.75)], 2, cerrada=True)
    c = [(x, min(max(y, 0.0), 1.25)) for x, y in c]
    with o.en(0, -0.012, 0, rx=90):
        o.extrusion(c, 0.026, "textil", "#dfe6e4", bisel=0.008, fondo=True)
    for s in (-1, 1):
        o.tubo([(s * 0.12, 0.0, 0.06), (s * 0.12, 0.02, 1.0)], 0.009, "satinado", 6, "#c8ccd0")
    for z in (0.12, 0.55, 0.95):
        o.tubo([(-0.12, 0.012, z), (0.12, 0.012, z)], 0.007, "satinado", 5, "#c8ccd0")
    with o.en(0, 0, 0):
        o.caja(0.10, 0.072, 0.01, "satinado", "#c8ccd0")


@objeto("bolsa_lavanderia", "Bolsa de lavandería de manta", "clóset", medidas=(0.34, 0.137, 0.44), donde="colgada o en la repisa del clóset", max_tris=670)
def bolsa_lavanderia(o):
    def f(P):
        k = np.clip((P[:, 2] - 0.30) / 0.14, 0, 1)
        P[:, 0] *= 1 - 0.55 * k * k * (3 - 2 * k) + 0.25 * np.clip((P[:, 2] - 0.39) / 0.05, 0, 1); P[:, 1] *= 1 - 0.45 * k
        return P
    o.mullido(0.34, 0.12, 0.44, "textil", "#efe8d8", r=0.045, n=(5, 2, 7), infla=0.008, arruga=0.003, forma=f)
    cara(o, "bolsa_lavado", 0.18, 0.13, y=0.0702, z=0.11, rx=0)
    with o.en(0, 0, 0.37):
        o.revolucion([(0.085, 0), (0.088, 0.006), (0.085, 0.012)], "textil", 14, "#1f7f86", suave=180, sy=0.45)
    o.tubo(curva([(0.03, 0.040, 0.376), (0.05, 0.055, 0.30), (0.042, 0.062, 0.24)], 2), 0.004, "textil", 4, "#1f7f86")


@objeto("lista_lavanderia", "Lista de lavandería con lápiz", "clóset", medidas=(0.15, 0.21, 0.012), donde="sobre la bolsa o los cajones", max_tris=80)
def lista_lavanderia(o):
    o.caja(0.15, 0.21, 0.003, "cuero", CUERO_OSC)
    hoja(o, "lista_lavado", 0.138, 0.195, 0.0036)
    with o.en(0.058, 0, 0.0068):
        o.tubo([(0, -0.07, 0), (0, 0.07, 0), (0, 0.08, 0)], [0.0034, 0.0034, 0.0006], "madera_obj", 6, "#c9a36a")


def _doblada(o, w, l, capas, e, mat, c, c2=None, arruga=0.0015, n=(3, 2, 1)):
    """Pila blanda de dobleces: cada pliegue es un rollo aplanado con el lomo redondo hacia +Y."""
    for i in range(capas):
        with o.en(0.002 * math.sin(i * 2.3), 0.002 * math.cos(i * 1.7), i * e * 0.97, rz=0.6 * math.sin(i * 1.9)):
            o.mullido(w, l, e, mat, c if c2 is None or i % 2 == 0 else c2, r=e * 0.49, n=n, arruga=arruga, semilla=i, infla=e * 0.05)


@objeto("cobija_extra", "Cobija extra doblada", "clóset", medidas=(0.44, 0.34, 0.17), donde="repisa alta del clóset", max_tris=1230)
def cobija_extra(o):
    _doblada(o, 0.44, 0.34, 4, 0.043, "textil", "#c9b38e", arruga=0.003)


@objeto("almohada_extra", "Almohada extra", "clóset", medidas=(0.64, 0.40, 0.16), donde="repisa alta del clóset", max_tris=560)
def almohada_extra(o):
    with o.en(0, 0, 0.022):
        o.mullido(0.64, 0.40, 0.12, "textil", "#f6f3ec", r=0.055, n=(5, 4, 1), infla=0.02, arruga=0.004)


@objeto("ropa_doblada", "Playeras dobladas", "clóset", medidas=(0.26, 0.30, 0.12), donde="cajón o repisa del clóset", max_tris=1340)
def ropa_doblada(o):
    for i, c in enumerate(("#f3efe4", "#1f7f86", "#e9b9a0", "#24424e")):
        with o.en(0.004 * math.sin(i * 3), 0, i * 0.030, rz=math.sin(i * 2.1) * 2):
            o.mullido(0.26, 0.30, 0.031, "textil", c, r=0.013, n=(3, 3, 1), arruga=0.0015, semilla=i)


def _zapato(o, pie, c, suela_c="#efe9dc"):
    w, l = 0.098, 0.29
    o.extrusion(suela(w, l, pie), 0.022, "mate", suela_c, bisel=0.003, fondo=True)

    def f(u, v):
        a = 2 * PI * u; t = v
        k = 1 - t
        x = 0.046 * math.cos(a) * (0.55 + 0.45 * k ** 0.6) * (1 + 0.05 * math.sin(a))
        y = 0.139 * math.sin(a) * (0.42 + 0.58 * k) - 0.055 * t
        z = 0.020 + 0.058 * t - 0.022 * max(0.0, math.sin(a)) * t + 0.012 * max(0.0, -math.sin(a)) * t
        return (x * pie, y, z)
    o.rejilla(f, 18, 5, "cuero", c, voltea=pie > 0)
    o.rejilla(lambda u, v: (f(u, 1.0)[0] * (1 - 0.95 * v), (f(u, 1.0)[1] + 0.055) * (1 - 0.95 * v) - 0.055, f(u, 1.0)[2] - 0.045 * v ** 0.5), 18, 2, "cuero", "#3a2a1c", voltea=pie > 0)
    for i in range(4):
        y = 0.022 + i * 0.016
        o.tubo([(-0.018, y, 0.064 - i * 0.007), (0, y + 0.002, 0.071 - i * 0.008), (0.018, y, 0.064 - i * 0.007)], 0.0022, "textil", 4, "#efe9dc")


@objeto("tenis_lona", "Tenis de piel clara", "clóset", donde="piso del clóset o recibidor", max_tris=1080)
def tenis_lona(o):
    for s in (-1, 1):
        with o.en(s * 0.062, 0, 0, rz=-s * 3):
            _zapato(o, s, "#e9dfca")


@objeto("zapatos_cuero", "Zapatos de cuero", "clóset", donde="piso del clóset o pasillo", max_tris=1080)
def zapatos_cuero(o):
    for s in (-1, 1):
        with o.en(s * 0.062, 0, 0, rz=-s * 3):
            _zapato(o, s, "#7a4a28", "#2a1a10")


@objeto("calzador", "Calzador largo de nogal", "clóset", medidas=(0.042, 0.014, 0.55), donde="colgado en el clóset", max_tris=170)
def calzador(o):
    with o.en(0, 0, 0, rx=90):
        o.barrido([(0.0, 0.004, 0.019, 0.004, 0.008), (0.10, 0.004, 0.017, 0.004, 0.006), (0.22, 0.002, 0.009, 0.010), (0.48, 0.002, 0.009, 0.012), (0.55, 0.002, 0.011, 0.014)], "madera_obj", 3, "nogal")


@objeto("cepillo_ropa", "Cepillo de ropa", "clóset", medidas=(0.052, 0.20, 0.045), donde="sobre los cajones del clóset", max_tris=170)
def cepillo_ropa(o):
    o.caja(0.044, 0.15, 0.018, "mate", "#2a1c12")
    with o.en(0, 0, 0.018):
        o.extrusion(rect_redondo(0.052, 0.20, 0.024, 4), 0.027, "madera_obj", "nogal", bisel=0.008, fondo=True)


@objeto("caja_boleado", "Caja de boleado de zapatos", "clóset", medidas=(0.27, 0.17, 0.155), donde="piso del clóset", max_tris=530)
def caja_boleado(o):
    o.caja(0.27, 0.17, 0.085, "madera_obj", "nogal", r=0.004)
    o.tubo(curva([(-0.12, 0, 0.08), (-0.11, 0, 0.14), (0, 0, 0.15), (0.11, 0, 0.14), (0.12, 0, 0.08)], 2), 0.007, "cuero", 6, CUERO)
    for x, c in ((-0.07, "#1c1c1c"), (-0.02, "#6a3a1a")):
        with o.en(x, 0.03, 0.085):
            o.cilindro(0.022, 0.016, "laton", 12, bisel=0.002)
            with o.en(0, 0, 0.0162):
                o.cilindro(0.019, 0.001, "mate", 12, c)
    with o.en(0.055, 0.0, 0.085, rz=80):
        o.mullido(0.045, 0.12, 0.030, "madera_obj", "#8a5a34", r=0.012, n=(1, 2, 1))


@objeto("cinturones", "Cinturones enrollados", "clóset", donde="cajón o charola del clóset", max_tris=780)
def cinturones(o):
    for i, c in enumerate((CUERO, "#24282c")):
        with o.en(-0.045 + 0.09 * i, 0, 0):
            P = [((0.012 + 0.026 * k / 24) * math.cos(k * 0.78), (0.012 + 0.026 * k / 24) * math.sin(k * 0.78)) for k in range(25)]
            co = [(x, y, z) for x, y in P for z in (0.0, 0.034)]
            T = [t for k in range(24) for t in ((2 * k, 2 * k + 2, 2 * k + 3), (2 * k, 2 * k + 3, 2 * k + 1))]
            o.malla(co, T, "cuero", c, 180); o.malla(co, [(a, d, b) for a, b, d in T], "cuero", mezcla(c, "#000000", 0.2), 180)
            with o.en(0.040, 0.008, 0.002):
                o.caja(0.006, 0.036, 0.030, "laton", r=0.002)
