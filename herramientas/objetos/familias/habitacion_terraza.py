# RLR · Isla La Encantada — Ricardo López Reyero
# Familia HABITACIÓN, sección terraza: lo que se queda afuera viendo al mar.
import math

import numpy as np

from familias.habitacion import CUERO, HUESO, IMP, TEJIDO, frasco, hoja, suela
from familias.mesa import _llama, _vela
from lib import PI, circulo, curva, mezcla, objeto, rect_redondo

_RLR = "Ricardo López Reyero"


@objeto("linterna_teca", "Linterna de teca con vela", "terraza", medidas=(0.22, 0.22, 0.44), donde="piso de la terraza", max_tris=520)
def linterna_teca(o):
    for z, w, h in ((0.0, 0.22, 0.022), (0.33, 0.22, 0.022), (0.352, 0.15, 0.018)):
        with o.en(0, 0, z):
            o.caja(w, w, h, "madera_obj", "teca", r=0.003)
    for sx in (-1, 1):
        for sy in (-1, 1):
            with o.en(sx * 0.094, sy * 0.094, 0.022):
                o.caja(0.018, 0.018, 0.31, "madera_obj", "teca")
    for a in range(4):
        with o.en(rz=a * 90):
            with o.en(0, 0.094, 0.022):
                o.caja(0.17, 0.003, 0.31, "cristal")
    with o.en(0, 0, 0.022):
        _vela(o, 0.036, 0.135)
    o.tubo(curva([(-0.05, 0, 0.368), (-0.045, 0, 0.42), (0, 0, 0.438), (0.045, 0, 0.42), (0.05, 0, 0.368)], 2), 0.005, "laton", 5)


@objeto("cenicero_piedra", "Cenicero de piedra", "terraza", medidas=(0.13, 0.13, 0.04), donde="mesita de la terraza", max_tris=240)
def cenicero_piedra(o):
    o.revolucion([(0, 0), (0.052, 0), (0.062, 0.006), (0.065, 0.032), (0.060, 0.039), (0.050, 0.039), (0.042, 0.014), (0, 0.012)], "piedra_obj", 18, "#cfc6b4")


@objeto("binoculares", "Binoculares", "terraza", medidas=(0.14, 0.155, 0.06), donde="mesita de la terraza", max_tris=660)
def binoculares(o):
    for s in (-1, 1):
        with o.en(s * 0.038, -0.078, 0.028, rx=-90):
            o.revolucion([(0, 0.001), (0.013, 0), (0.017, 0.002), (0.017, 0.022), (0.020, 0.026), (0.020, 0.075), (0.027, 0.095), (0.028, 0.153), (0.024, 0.155), (0.023, 0.146)], "cuero", 14, "#23282a"); o.revolucion([(0.023, 0.147), (0, 0.149)], "vidrio_oscuro", 14)
    with o.en(0, 0.0, 0.020):
        o.caja(0.040, 0.050, 0.018, "negro", r=0.004)
    with o.en(0, -0.012, 0.036):
        o.cilindro(0.010, 0.012, "laton", 10, bisel=0.002)


@objeto("bloqueador_sol", "Protector solar «Sol amable»", "terraza", donde="mesita de la terraza, bolsa de playa", max_tris=300)
def bloqueador_sol(o):
    frasco(o, 0.024, 0.13, "et_bloqueador", "#f3b64a", tapa="rosca", c_tapa="#f7f2e6")


@objeto("repelente", "Loción de citronela", "terraza", donde="terraza, recibidor", max_tris=300)
def repelente(o):
    frasco(o, 0.019, 0.105, "et_repelente", "#a9c49a", tapa="rosca", c_tapa="#f7f2e6")


def _sandalias(c, c2):
    def f(o):
        for s in (-1, 1):
            with o.en(s * 0.064, 0.012 * s, 0, rz=-s * 9):
                o.extrusion(suela(0.098, 0.27, s), 0.017, "mate", c, bisel=0.003, fondo=True)
                for lado in (-1, 1):
                    p = curva([(0.004 * s, 0.075, 0.018), (0.012 * lado, 0.055, 0.040), (0.034 * lado, 0.015, 0.045), (0.043 * lado, -0.020, 0.018)], 3)
                    o.tubo(p, [0.0045] * 3 + [0.0075] * (len(p) - 3), "cuero", 6, c2, aplasta=0.5)
    return f


objeto("sandalias_cuero", "Sandalias de cuero", "terraza", medidas=(0.26, 0.31, 0.05), donde="terraza, junto a la puerta", max_tris=840)(_sandalias("#c9a06a", "#6a4024"))
objeto("sandalias_mar", "Sandalias de playa", "terraza", medidas=(0.26, 0.31, 0.05), donde="terraza, junto a la puerta", max_tris=840)(_sandalias("#24506a", "#f3e6cc"))


@objeto("toalla_playa_rollo", "Toalla de playa enrollada", "terraza", medidas=(0.42, 0.145, 0.145), donde="diván, camastro, cesto de la alberca", max_tris=1640)
def toalla_playa_rollo(o):
    _rollo(o, 0.072, 0.42, "#f6f1e6", "#1f7f86")


def _rollo(o, r, L, c, c2=None, vueltas=4):
    """Rollo grueso de rizo: cilindro mullido con la orilla visible y la espiral marcada en las puntas."""
    n = 18
    with o.en(-L / 2, 0, r, ry=90):
        pf = [(0, 0.012)] + [q for i in range(vueltas) for q in ((r * (i + 0.25) / vueltas, 0.003 + 0.004 * (i % 2)), (r * (i + 0.80) / vueltas, 0.002), (r * (i + 1.0) / vueltas - 0.001, 0.012 if i < vueltas - 1 else 0.010))]
        pf += [(r, 0.022)]
        tono = [c] * len(pf)
        cu = [(r, L * t) for t in (0.10, 0.12, 0.13, 0.155, 0.16, 0.5, 0.84, 0.845, 0.87, 0.88, 0.90)]
        tc = [c, c, c2 or c, c2 or c, c, c, c, c2 or c, c2 or c, c, c]
        o.revolucion(pf + cu + [(a, L - b) for a, b in reversed(pf)], "rizo", n, tono + tc + tono, suave=75)
    with o.en(0, r * 0.80, r * 1.42, rx=-38):                      # orilla libre
        o.mullido(L * 0.985, 0.040, 0.014, "rizo", mezcla(c, "#ffffff", 0.15), r=0.006, n=(3, 1, 1))


@objeto("toalla_playa_doblada", "Toallas de playa dobladas", "terraza", medidas=(0.40, 0.30, 0.17), donde="diván, cesto, baño de la suite", max_tris=1300)
def toalla_playa_doblada(o):
    for i, c in enumerate(("#f6f1e6", "#2f8f94", "#f6f1e6")):
        with o.en(0.003 * math.sin(i * 3), 0, i * 0.056, rz=math.sin(i * 2) * 1.5):
            for k in range(2):
                with o.en(0, 0, k * 0.027):
                    o.mullido(0.40, 0.30, 0.029, "rizo", c, r=0.0135, n=(3, 2, 1), arruga=0.0015, semilla=i * 2 + k)


@objeto("cesto_toallas", "Cesto con toallas de alberca", "terraza", medidas=(0.50, 0.50, 0.56), donde="junto a la alberca de la suite", max_tris=2600)
def cesto_toallas(o):
    o.revolucion([(0, 0.0), (0.19, 0), (0.20, 0.01), (0.235, 0.36), (0.242, 0.372), (0.235, 0.384), (0.222, 0.372), (0.20, 0.06), (0, 0.06)], "mimbre", 26, TEJIDO)
    for s in (-1, 1):
        o.tubo(curva([(s * 0.234, -0.05, 0.33), (s * 0.262, -0.03, 0.40), (s * 0.262, 0.03, 0.40), (s * 0.234, 0.05, 0.33)], 2), 0.008, "cuero", 5, CUERO)
    for i, (x, y, inc, gz) in enumerate(((-0.09, 0.07, 8, 20), (0.09, 0.08, 10, 130), (0.0, -0.09, 8, 260), (0.10, -0.06, 12, 320), (-0.10, -0.05, 10, 220))):
        with o.en(x, y, 0.12, rz=gz, rx=inc):
            with o.en(0, 0, 0.0):
                c = ("#f6f1e6", "#2f8f94")[i % 2]
                o.revolucion([(0.066, 0), (0.068, 0.39), (0.060, 0.402), (0.052, 0.394), (0.046, 0.402), (0.038, 0.395), (0.030, 0.402), (0.022, 0.396), (0.012, 0.401), (0, 0.393)], "rizo", 16, c, suave=75)


@objeto("tendedero_teca", "Barra de teca con ganchos para trajes de baño", "terraza", medidas=(0.90, 0.075, 0.08), donde="costado de la terraza, a 1.45 m", max_tris=520)
def tendedero_teca(o):
    with o.en(0, 0.012, 0.02):
        o.caja(0.90, 0.024, 0.08, "madera_obj", "teca", r=0.005)
    for i in range(5):
        x = -0.36 + i * 0.18
        with o.en(x, 0.022, 0.055, rx=-78):
            o.cilindro(0.009, 0.045, "madera_obj", 8, "teca")
            with o.en(0, 0, 0.045):
                o.cilindro(0.014, 0.009, "madera_obj", 10, "teca", bisel=0.003, fondo=True)


def _traje(c, c2, tipo):
    """Traje de baño colgado de un gancho; origen = el gancho, cae hacia −Z."""
    def f(o):
        if tipo == "short":
            def g(u, v):
                a = 2 * PI * u; w = 0.150 + 0.045 * v
                return (w * math.copysign(abs(math.cos(a)) ** 0.7, math.cos(a)), 0.022 + (0.016 + 0.010 * v) * math.sin(a) + 0.006 * v * math.sin(a * 6), -0.03 - 0.36 * v + 0.05 * v * max(0.0, 1 - abs(math.cos(a)) * 5))
            col = lambda P: np.where((np.sin(P[:, 0] * 48) * np.sin(P[:, 2] * 44 + P[:, 0] * 20) > 0.5)[:, None], mezcla(c2, c2, 0)[None], mezcla(c, c, 0)[None])
            o.rejilla(g, 30, 12, "textil", col); o.rejilla(g, 30, 12, "textil", mezcla(c, "#000000", 0.3), voltea=True)
            o.tubo(curva([(-0.012, 0.045, -0.035), (-0.02, 0.05, -0.10), (-0.014, 0.05, -0.135)], 2), 0.0022, "textil", 4, "#f6f1e6"); o.tubo([(-0.10, 0.02, -0.04), (0, 0.004, 0.0), (0.10, 0.02, -0.04)], 0.0025, "textil", 4, c2)
        else:                                                      # traje de una pieza
            med = lambda v: 0.120 - 0.030 * math.exp(-((v - 0.42) / 0.16) ** 2) + 0.012 * v - 0.105 * max(0.0, (v - 0.72) / 0.28) ** 1.3

            def g(u, v):
                a = 2 * PI * u
                return (max(0.018, med(v)) * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a)), 0.024 + 0.022 * math.sin(a), -0.17 - 0.52 * v)
            o.rejilla(g, 20, 12, "textil", c); o.rejilla(g, 20, 12, "textil", mezcla(c, "#000000", 0.25), voltea=True)
            for s in (-1, 1):
                o.tubo(curva([(s * 0.075, 0.044, -0.175), (s * 0.030, 0.030, -0.06), (0, 0.004, 0.0), (s * 0.030, 0.012, -0.08), (s * 0.075, 0.006, -0.175)], 2), 0.0055, "textil", 5, c2, aplasta=0.5)
            with o.en(0, 0.024, -0.405):
                o.revolucion([(0.094, 0), (0.096, 0.012), (0.094, 0.024)], "textil", 18, c2, suave=180, sy=0.26)
    return f


objeto("traje_bano_coral", "Traje de baño coral", "terraza", donde="colgado en la terraza", max_tris=1340)(_traje("#dd6a50", "#f6e6cc", "pieza"))
objeto("short_bano", "Short de baño estampado", "terraza", donde="colgado en la terraza", max_tris=1700)(_traje("#2f7f8a", "#f3e6c6", "short"))


@objeto("toalla_colgada_rayas", "Toalla de playa colgada", "terraza", donde="colgada en la terraza o la baranda", max_tris=1290)
def toalla_colgada_rayas(o):
    """Colgada de un gancho por la mitad; origen = el gancho."""
    def f(u, v):
        a = 2 * PI * u
        w = 0.035 + 0.125 * min(1.0, v * 2.6) ** 0.7
        return (w * math.cos(a) * (1 + 0.06 * math.sin(v * 9)), 0.030 + (0.020 + 0.030 * min(1, v * 3)) * math.sin(a) * (1 + 0.35 * math.sin(a * 5 + 1)), 0.012 - 0.82 * v - 0.03 * v * math.sin(a * 2))
    col = lambda P: np.where((np.sin((P[:, 2]) * 34) > 0.15)[:, None], mezcla("#f3a93c", "#f3a93c", 0)[None], mezcla("#fbf6ea", "#fbf6ea", 0)[None])
    o.rejilla(f, 22, 26, "rizo", col, voltea=True)
    o.rejilla(lambda u, v: tuple(np.array(f(u, 0.0)) * (1 - v) + np.array([0, 0.03, 0.02]) * v), 22, 1, "rizo", "#fbf6ea", voltea=False)


@objeto("vaso_vela_barro", "Farolito de barro calado", "terraza", medidas=(0.13, 0.13, 0.15), donde="mesita o piso de la terraza", max_tris=800)
def vaso_vela_barro(o):
    for k in range(3):
        for i in range(8):
            a0 = i * 45 + (k % 2) * 22.5
            with o.en(0, 0, 0.018 + k * 0.040):
                r = (0.058, 0.064, 0.058)[k]
                o.revolucion([(r, 0), (r + 0.002, 0.033)], "loza", 2, "#c0683e", arco_=(a0, a0 + 31)); o.revolucion([(r - 0.005, 0.033), (r - 0.006, 0)], "loza", 2, "#e39a5e", arco_=(a0, a0 + 31))
    for z, r in ((0, 0.056), (0.051, 0.0625), (0.091, 0.0625), (0.131, 0.056)):
        with o.en(0, 0, z):
            o.revolucion([(r - 0.006, 0), (r + 0.002, 0), (r + 0.003, 0.012), (r - 0.006, 0.018)], "loza", 16, "#c0683e")
    with o.en(0, 0, 0.004):
        o.cilindro(0.05, 0.004, "loza", 14, "#a8583a"); _vela(o, 0.022, 0.05)


@objeto("agave_maceta", "Agave en maceta de piedra", "terraza", medidas=(0.436, 0.441, 0.408), donde="rincón de la terraza", max_tris=950)
def agave_maceta(o):
    o.revolucion([(0, 0), (0.10, 0), (0.12, 0.015), (0.155, 0.20), (0.158, 0.225), (0.145, 0.23), (0.140, 0.20), (0, 0.195)], "piedra_obj", 20, "#d5cbb8")
    o.revolucion([(0.141, 0.200), (0, 0.208)], "mate", 14, "#6a5a42")
    for i in range(19):
        L = 0.17 + 0.115 * (1 - abs(i - 11) / 12); inc = 8 + i * 3.9
        with o.en(0, 0, 0.205, rz=i * 137.5, rx=-inc):
            with o.en(0, 0, 0, rx=90):
                o.barrido([(0, 0, 0.018, 0.014), (L * 0.35, 0.006, 0.026, 0.012, 0.004), (L * 0.75, 0.004, 0.015, 0.008, 0.003), (L, 0.0, 0.0012, 0.002)], "mate", 2, lambda P, i=i: np.where((np.abs(P[:, 0]) > 0.014)[:, None], mezcla("#c9cf8a", "#c9cf8a", 0)[None], mezcla("#5f8f7a", "#7fae8a", 0.1 * (i % 5))[None]))


@objeto("jarra_agua_fresca", "Jarra de agua fresca con frutas", "terraza", medidas=(0.18, 0.13, 0.225), donde="mesita de la terraza, mesa de la alberca", max_tris=900)
def jarra_agua_fresca(o):
    o.revolucion([(0.050, 0), (0.058, 0.005), (0.063, 0.09), (0.054, 0.17), (0.058, 0.222)], "cristal", 18)
    o.revolucion([(0.055, 0.006), (0.060, 0.09), (0.052, 0.165), (0, 0.165)], "vidrio_color", 18, "#f2b0a0")
    o.tubo(curva([(-0.055, 0, 0.19), (-0.100, 0, 0.185), (-0.108, 0, 0.12), (-0.060, 0, 0.06)], 3), 0.006, "cristal", 6)
    for i in range(7):
        a = i * 2.4
        with o.en(0.040 * math.cos(a), 0.040 * math.sin(a), 0.025 + 0.020 * i, rz=math.degrees(a), rx=70):
            o.cilindro(0.017, 0.004, "comida_brillo", 9, ("#f0c23a", "#9fc131", "#e2553a")[i % 3], fondo=True)
