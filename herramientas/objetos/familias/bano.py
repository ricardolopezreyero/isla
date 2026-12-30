# RLR · Isla La Encantada — Ricardo López Reyero
# Familia BAÑO: lavabo, regadera, tina, sanitario y todas las toallas. Los impresos (etiquetas de frascos) salen del
# atlas de la familia «habitacion», para no sumar otra textura. Toallas y tapetes son mullidos de «rizo»: gruesos,
# con cantos redondos y cenefa; las colgadas tienen el origen en la barra (z = 0) y caen hacia abajo.
import math

import numpy as np

from familias.habitacion import IMP, ATLAS, CUERO, CUERO_OSC, HUESO, NOCHE, ORO, TEJIDO, cara, etiqueta, frasco, hoja
from lib import PI, circulo, color, curva, mezcla, objeto, rect_redondo
from telas import _malla_rejilla, anillo, bordado, colgada, crin, doblada, enrollada, grava, lofta, losa, pespunte, ralo, redondo

_RLR = "Ricardo López Reyero"
BLANCA, ARENA, MAR = "#f7f4ed", "#d8c6a4", "#8fbab8"


def charola(o, w, d, h, mat, c=None, re=0.018, pared=0.005):
    """Charola de una pieza: fondo, pared que abre un poco, labio redondo. El fondo queda a 6 mm: ahí se apoya lo que lleva."""
    n = 5 if o.fino else 3
    f = lambda q, z: [(x, y, z) for x, y in rect_redondo(w - 2 * q, d - 2 * q, max(re - q, 0.002), n)]
    aros = [f(0.006, 0.0), f(0.002, 0.0012), f(0.0, h - 0.0015), f(0.0009, h), f(pared - 0.0012, h), f(pared, h - 0.0015), f(pared + 0.0022, 0.0066), f(pared + 0.0044, 0.0058)]
    m = len(aros[0]); T = [t for k in range(len(aros) - 1) for i in range(m) for t in ((k * m + i, k * m + (i + 1) % m, (k + 1) * m + (i + 1) % m), (k * m + i, (k + 1) * m + (i + 1) % m, (k + 1) * m + i))]
    u = (len(aros) - 1) * m; T += [(u, u + i, u + i + 1) for i in range(1, m - 1)] + [(0, i + 1, i) for i in range(1, m - 1)]
    o.malla([p for a in aros for p in a], T, mat, c, 50)


# ── Lavabo ──────────────────────────────────────────────────────────────────────────────────────────────────
@objeto("jabonera_piedra", "Jabonera de piedra con jabón", "lavabo", medidas=(0.135, 0.095, 0.045), donde="lavabo, regadera, tina", max_tris=680, v=3)
def jabonera_piedra(o):
    charola(o, 0.135, 0.095, 0.019, "piedra_obj", "#d5cbb8", re=0.022, pared=0.006)
    for i in range(4):                                             # nervios para que escurra
        with o.en(-0.036 + i * 0.024, 0, 0.0055):
            losa(o, 0.006, 0.066, 0.0095, "piedra_obj", "#cbc1ae", re=0.003, canto=0.002, n=1, fondo=False)
    with o.en(0.002, 0, 0.0145, rz=6):
        losa(o, 0.082, 0.054, 0.0255, "cera", "#f1e7cf", re=0.020, canto=0.0095, n=3 if o.fino else 2, nc=2, boca=0.98)
        with o.en(0, 0, 0.0257, rz=180):                           # el volcán de la isla, estampado en el jabón
            if o.fino:
                anillo(o, 0.0150, 0.0007, "cera", "#dccfae", n=26, lados=4); o.tubo([(-0.0085, -0.004, 0), (-0.002, 0.006, 0), (0.002, 0.006, 0), (0.0085, -0.004, 0)], 0.0007, "cera", 4, "#dccfae")
                o.tubo([(x, -0.0075 + 0.0011 * math.sin(x * 900), 0) for x in np.linspace(-0.008, 0.008, 11)], 0.0006, "cera", 4, "#dccfae")


def _dos(cel, c, h=0.165, r=0.034):
    return lambda o: frasco(o, r, h, cel, c, tapa="bomba")


DL = "lavabo, regadera"
objeto("dosif_jabon", "Dosificador de jabón de manos", "lavabo", medidas=(0.068, 0.070, 0.207), donde=DL, max_tris=400, v=3)(_dos("et_jabon_l", "#e9ecd8"))
objeto("dosif_crema", "Dosificador de crema corporal", "lavabo", medidas=(0.068, 0.070, 0.207), donde=DL, max_tris=400, v=3)(_dos("et_crema", "#ead9bf"))
objeto("dosif_champu", "Dosificador de champú", "regadera", medidas=(0.062, 0.068, 0.227), donde="nicho de la regadera", max_tris=400, v=3)(_dos("et_champu", "#f1ede2", 0.185, 0.031))
objeto("dosif_acond", "Dosificador de acondicionador", "regadera", medidas=(0.062, 0.068, 0.227), donde="nicho de la regadera", max_tris=400, v=3)(_dos("et_acond", "#d3ddd2", 0.185, 0.031))
objeto("dosif_gel", "Dosificador de gel de baño", "regadera", medidas=(0.062, 0.068, 0.227), donde="nicho de la regadera", max_tris=400, v=3)(_dos("et_gel", "#c3d6d8", 0.185, 0.031))


def jaboncito(o, w, d, h, c, cinta=ORO):
    """Jabón de cortesía en su papel: envoltura con los dobleces a los lados, faja y sello de lacre."""
    losa(o, w, d, h, "papel", c, re=0.0022, canto=0.0014, n=1)
    with o.en(0, 0, -0.0003):
        o.caja(w * 0.26, d + 0.0008, h + 0.0007, "papel", mezcla(c, "#ffffff", 0.55))
    with o.en(0, 0, h + 0.0004):
        o.revolucion([(0.0062, 0), (0.0058, 0.0009), (0.0040, 0.0007), (0, 0.0006)], "satinado", 10, cinta)
    if o.fino:
        for s in (-1, 1):                                          # los triángulos del doblez en cada punta
            with o.en(s * (w / 2 + 0.0002), 0, h / 2, rz=90 * s, rx=0):
                o.malla([(-d * 0.42, 0, -h * 0.42), (d * 0.42, 0, -h * 0.42), (0, 0.0003, h * 0.30)], [(0, 1, 2)], "papel", mezcla(c, "#000000", 0.10))


@objeto("amenidades_charola", "Charola de amenidades", "lavabo", medidas=(0.25, 0.13, 0.092), donde="lavabo", max_tris=1700, v=3)
def amenidades_charola(o):
    charola(o, 0.25, 0.13, 0.013, "piedra_obj", "#e6e0d4", re=0.022)
    for i, (cel, c) in enumerate((("et_champu", "#f1ede2"), ("et_acond", "#d3ddd2"), ("et_gel", "#c3d6d8"), ("et_crema", "#ead9bf"))):
        with o.en(-0.088 + i * 0.044, -0.022 + 0.0015 * math.sin(i * 3), 0.006, rz=(3, -5, 2, 6)[i]):
            frasco(o, 0.0165, 0.066, cel, c, tapa="rosca", seg=12)
    with o.en(0.088, -0.022, 0.006, rz=-7):                        # jabón redondo envuelto en papel plisado
        n = 32 if o.fino else 18
        o.malla([(r * (1 + 0.035 * (i % 2)) * math.cos(2 * PI * i / n), r * (1 + 0.035 * (i % 2)) * math.sin(2 * PI * i / n), z) for r, z in ((0.0165, 0), (0.0195, 0.004), (0.0195, 0.016), (0.0165, 0.0205), (0.006, 0.0212)) for i in range(n)] + [(0, 0, 0.0212)],
                [t for k in range(4) for i in range(n) for t in ((k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n), (k * n + i, (k + 1) * n + (i + 1) % n, (k + 1) * n + i))] + [(4 * n + i, 4 * n + (i + 1) % n, 5 * n) for i in range(n)], "papel", HUESO, 30)
        with o.en(0, 0, 0.0212):
            o.revolucion([(0.0078, 0), (0.0072, 0.0009), (0, 0.0007)], "satinado", 12, ORO)
    for i in range(3):
        with o.en(-0.070 + i * 0.062, 0.036, 0.006, rz=(5, -3, 7)[i]):
            jaboncito(o, 0.052, 0.034, 0.013, ("#f3efe6", "#23424c", "#e6d9be")[i])


@objeto("vaso_dientes", "Vaso de piedra con dos cepillos", "lavabo", medidas=(0.075, 0.075, 0.205), donde="lavabo", max_tris=790, v=3)
def vaso_dientes(o):
    redondo(o, [(0, 0.001), (0.031, 0.001), (0.034, 0), (0.0362, 0.004), (0.0368, 0.050), (0.0360, 0.103), (0.0345, 0.1052), (0.0328, 0.1035), (0.0325, 0.012), (0.028, 0.0085), (0, 0.008)], "piedra_obj", 17, "#e6e0d4", trama=0.08, suave=55)
    for s, c in ((-1, "#c98a4a"), (1, "#7a5230")):
        with o.en(0, 0.004 * s, 0.010, rz=20 * s, ry=11 * s):
            o.tubo(curva([(0, 0, 0), (0, 0.0015, 0.055), (0, -0.001, 0.105), (0, 0.001, 0.140), (0, 0.0005, 0.165), (0, 0, 0.190)], 2 if o.fino else 1), [0.0040, 0.0046, 0.0050, 0.0051, 0.0050, 0.0040, 0.0033, 0.0040, 0.0054, 0.0056, 0.0030] if o.fino else [0.0040, 0.0050, 0.0050, 0.0033, 0.0055, 0.0030], "madera_obj", 8 if not o.fino else 6, c, aplasta=0.62)
            with o.en(0, 0.0035, 0.1665, rx=-90):                 # cerdas, con sus mechones
                crin(o, 0.0045, 0.0125, 0.0, 0.0105, 18, "#fbf8ef", ("#9fcac6", "#e6d3ac")[s > 0], abre=0.10, py=0.6, hondo=0.0003)


@objeto("pasta_dientes", "Pasta de dientes de menta", "lavabo", medidas=(0.045, 0.158, 0.025), donde="lavabo", max_tris=420, v=2)
def pasta_dientes(o):
    """Tubo de verdad: hombro redondo del lado de la tapa, panza, y la cola aplastada con su doblez."""
    n = 20 if o.fino else 12; A, C = [], []
    for y, w, h, c in ((-0.0575, 0.0070, 0.0070, "#f7f5ee"), (-0.0560, 0.0150, 0.0108, "#f7f5ee"), (-0.0530, 0.0172, 0.0120, "#1f7f86"), (-0.0405, 0.0185, 0.0118, "#1f7f86"), (-0.0400, 0.0185, 0.0118, "#e9f3ef"), (0.000, 0.0202, 0.0102, "#e3f0eb"), (0.034, 0.0215, 0.0062, "#dfeee9"), (0.0595, 0.0222, 0.0016, "#dfeee9"), (0.0600, 0.0222, 0.0022, "#c9dcd6"), (0.0700, 0.0222, 0.0022, "#c9dcd6")):
        zc = 0.0122 * min(1, max(h / 0.0120, 0.22)); A.append([(w * math.cos(a) + (0.0010 * math.sin(y * 90) if h < 0.011 else 0), y, zc + h * math.sin(a) * (1 - 0.10 * (abs(math.cos(a)) < 0.3) * (y == 0))) for a in np.linspace(0, 2 * PI, n + 1)[:-1]]); C.append(c)
    lofta(o, A, "satinado", C, 50)
    with o.en(0, -0.0570, 0.0122, rx=90):                          # tapa estriada
        m = 28 if o.fino else 14
        o.revolucion([(0.0102, 0), (0.0108, 0.0012), (0.0100, 0.0168), (0.0088, 0.0184), (0, 0.0186)], "satinado", m, "#1f7f86", suave=40)
        if o.fino:
            for i in range(18):
                with o.en(0.0104 * math.cos(i * PI / 9), 0.0104 * math.sin(i * PI / 9), 0.0020, rz=20 * i):
                    o.caja(0.0007, 0.0010, 0.0130, "satinado", "#19686e")
    u0, v0, u1, v1 = ATLAS.uv("et_pasta"); ys = np.linspace(-0.0380, 0.0300, 9 if o.fino else 5); xs = np.linspace(-1, 1, 7 if o.fino else 5) * 0.0122; P, UV = [], []
    for y in ys:                                                   # lo impreso va pegado a la panza del tubo
        w, h = np.interp(y, (-0.0400, 0.0, 0.034), (0.0185, 0.0202, 0.0215)), np.interp(y, (-0.0400, 0.0, 0.034), (0.0118, 0.0102, 0.0062)); zc = 0.0122 * min(1, h / 0.0120)
        for x in xs:
            P.append((x, y, zc + h * math.sqrt(1 - (x / w) ** 2) + 0.0005)); UV.append((u0 + (u1 - u0) * (y - ys[0]) / (ys[-1] - ys[0]), v0 + (v1 - v0) * (0.5 + x / 0.0244)))
    m = len(xs); o.malla(np.array(P), [t for i in range(len(ys) - 1) for k in range(m - 1) for t in ((i * m + k, i * m + k + 1, (i + 1) * m + k + 1), (i * m + k, (i + 1) * m + k + 1, (i + 1) * m + k))], IMP, None, 180, np.array(UV))


@objeto("secadora_pelo", "Secadora de pelo en su soporte", "lavabo", medidas=(0.09, 0.21, 0.246), donde="muro junto al lavabo, a 1.25 m", max_tris=1300, v=3)
def secadora_pelo(o):
    with o.en(0, 0.010, 0.036):
        losa(o, 0.090, 0.020, 0.188, "satinado", "#f1ede3", re=0.007, canto=0.003, nc=1)
    with o.en(0, 0.056, 0.128):                                    # aro de latón que la sostiene por el mango
        o.revolucion(ralo(o, [(0.0305, 0), (0.0355, 0.0015), (0.0365, 0.013), (0.0355, 0.0245), (0.0305, 0.026), (0.0290, 0.013), (0.0305, 0)], 2, 5), "laton", 12, suave=60)
    o.tubo([(0, 0.018, 0.141), (0, 0.030, 0.141)], 0.0095, "laton", 8)
    with o.en(0, 0.035, 0.205, rx=-90):                            # cuerpo: rejilla atrás, barril, cintura y boquilla con filo de latón
        o.revolucion(ralo(o, [(0.0365, 0.004), (0.0405, 0.008), (0.0420, 0.030), (0.0410, 0.066), (0.0350, 0.098), (0.0290, 0.126), (0.0272, 0.134)], 5), "satinado", 14, "#24424e", suave=70)
        o.revolucion(ralo(o, [(0, 0.0045), (0.012, 0.0040), (0.0125, 0.0015), (0.020, 0.0015), (0.0205, 0.0040), (0.027, 0.0040), (0.0275, 0.0015), (0.034, 0.0015), (0.0365, 0.004)], 1, 3, 5, 6), "satinado", 12, "#2b2f33", suave=30)
        o.revolucion([(0.0272, 0.134), (0.0288, 0.1345), (0.0288, 0.1390), (0.0262, 0.1394)], "satinado", 14, "#c9a24a", suave=40); o.revolucion([(0.0262, 0.1390), (0.0258, 0.1740), (0.0236, 0.1750), (0.0236, 0.150), (0, 0.148)], "satinado", 14, "#2b2f33", suave=40)
    o.tubo(curva([(0, 0.078, 0.176), (0, 0.068, 0.125), (0, 0.060, 0.075), (0, 0.057, 0.034)], 2), [0.0185, 0.0172, 0.0165, 0.0163, 0.0162, 0.0160, 0.0140], "satinado", 11, "#24424e", aplasta=0.88)
    with o.en(0, 0.0795, 0.100, rx=-83):                           # interruptores
        losa(o, 0.0120, 0.034, 0.0022, "satinado", "#2b2f33", re=0.005, canto=0.0008, n=2)
        for y in (-0.008, 0.008):
            with o.en(0, y, 0.0018):
                losa(o, 0.0072, 0.0095, 0.0026, "satinado", "#c9a24a", re=0.002, canto=0.0008, n=1)
                if o.fino:                                         # rayitas donde apoya el dedo
                    for k in (-1, 0, 1):
                        with o.en(0, k * 0.0022, 0.0026):
                            o.caja(0.0050, 0.0006, 0.0004, "satinado", "#8a6a24")
    if o.fino:                                                     # la rejilla de atrás de verdad: aros y rayos; y el protector del cable
        with o.en(0, 0.0372, 0.205, rx=-90):
            for r in (0.009, 0.0165, 0.024, 0.031):
                anillo(o, r, 0.0007, "satinado", "#b9bdbf", n=18, lados=4)
            for i in range(6):
                a = i * PI / 3; o.tubo([(0.004 * math.cos(a), 0.004 * math.sin(a), 0), (0.0335 * math.cos(a), 0.0335 * math.sin(a), 0)], 0.0007, "satinado", 4, "#b9bdbf", tapas=False)
        for i in range(4):
            with o.en(0, 0.057 - 0.0004 * i, 0.0345 - i * 0.0032):
                o.revolucion([(0.0052 - 0.0004 * i, 0), (0.0052 - 0.0004 * i, 0.0020), (0.0040, 0.0024)], "satinado", 10, "#1d2023")
    t = np.linspace(0, 1, 22 if o.fino else 11)                    # cable: cae del mango, hace su curva y sube a la placa
    o.tubo([(0.030 * math.sin(q * PI) * (1 - 0.3 * q), 0.057 - 0.040 * q ** 1.5, 0.036 - 0.034 * math.sin(q * PI) ** 0.8 + 0.022 * q) for q in t], 0.0030, "satinado", 6, "#2b2f33", tapas=False)


@objeto("espejo_aumento", "Espejo de aumento de brazo", "lavabo", medidas=(0.222, 0.124, 0.316), donde="lavabo o muro del baño", max_tris=650, v=4)
def espejo_aumento(o):
    o.revolucion(ralo(o, [(0, 0.001), (0.056, 0.001), (0.060, 0), (0.0625, 0.0025), (0.0615, 0.0060), (0.052, 0.0095), (0.016, 0.0125), (0.0095, 0.0180), (0.0066, 0.032), (0.0060, 0.100), (0.0080, 0.106), (0.0080, 0.1130), (0.0052, 0.1160)], 0, 1, 3, 9, 10, 11), "laton", 18, suave=60)
    n = 7 if not o.fino else 14                                    # horquilla que abraza el aro, con sus dos perillas
    o.tubo([(0.1015 * math.cos(a), -0.002, 0.215 + 0.1015 * math.sin(a)) for a in np.linspace(PI, 2 * PI, 2 * n + 1)], 0.0034, "laton", 5)
    for s in (-1, 1):
        with o.en(s * 0.0950, -0.002, 0.215, ry=s * 90):
            o.revolucion(ralo(o, [(0.0030, 0), (0.0030, 0.0050), (0.0066, 0.0060), (0.0070, 0.0085), (0.0058, 0.0110), (0, 0.0112)], 3), "laton", 8)
            for i in range(14 if o.fino else 0):                   # moleteado: para apretar con los dedos mojados
                a = 2 * PI * i / 14
                with o.en(0.0069 * math.cos(a), 0.0069 * math.sin(a), 0.0062, rz=math.degrees(a)):
                    o.caja(0.0008, 0.0011, 0.0036, "laton")
    with o.en(0, -0.002, 0.215, rx=-82):
        o.revolucion(ralo(o, [(0, -0.0080), (0.070, -0.0072), (0.088, -0.0050), (0.0945, -0.0010), (0.0960, 0.0035), (0.0945, 0.0072), (0.0915, 0.0078), (0.0900, 0.0062)], 1, 3, 6), "laton", 21, suave=70); o.revolucion(ralo(o, [(0.0902, 0.0062), (0.060, 0.0050), (0.030, 0.0043), (0, 0.0041)], 1, 2), "espejo", 21, suave=180)


@objeto("panuelos_caja", "Caja de pañuelos de fibra", "lavabo", medidas=(0.14, 0.14, 0.19), donde="lavabo, buró, escritorio", max_tris=800, v=2)
def panuelos_caja(o):
    losa(o, 0.137, 0.137, 0.127, "mimbre", TEJIDO, re=0.014, canto=0.004, n=3)
    for z in (0.004, 0.121):                                       # trenza en las dos orillas
        o.tubo([(x, y, z) for x, y in rect_redondo(0.138, 0.138, 0.014, 3)], 0.0034, "mimbre", 5, mezcla(TEJIDO, "#7a5a30", 0.25), cerrado=True)
    with o.en(0, 0, 0.1268):
        o.revolucion([(0.043, 0), (0.0425, 0.0014), (0.034, 0.0016), (0.0325, 0.0004)], "cuero", 15, CUERO_OSC); o.revolucion([(0.0328, 0.0003), (0, 0.0002)], "cuero", 12, "#1d120b")
    nu, nv = (40, 9) if o.fino else (24, 4)                        # el pañuelo que asoma: sale pellizcado y se abre en picos

    def f(u, v):
        a = 2 * PI * u; pico = 0.5 + 0.5 * math.cos(2 * a + 0.6); ab = v ** 1.3
        r = 0.010 + 0.026 * ab * (0.75 + 0.45 * pico); ond = 1 + 0.20 * math.sin(a * 5 + 1) * (0.3 + v) + 0.10 * math.sin(a * 9 + v * 3)
        return (r * ond * math.cos(a) * 1.25 + 0.006 * v, r * ond * math.sin(a) * 0.62, 0.127 + 0.062 * (v - 0.16 * v ** 3) * (0.72 + 0.34 * pico) - 0.010 * max(0, v - 0.75) * 4 * (1 - pico))
    o.rejilla(f, nu, nv, "papel", "#fbfaf6")


def _frasco_tapa(o, r, h, dentro):
    """Frasco de vidrio soplado con pared, fondo grueso y labio; tapa de latón torneada con perilla."""
    dentro(o)
    o.revolucion(ralo(o, [(0, 0.0010), (r * 0.84, 0.0010), (r * 0.94, 0), (r, 0.0045), (r, h - 0.0045), (r * 0.965, h - 0.0010), (r * 0.93, h), (r * 0.915, h - 0.0020)], 1, 5) + ([(r * 0.925, 0.0085), (r * 0.85, 0.0060), (0, 0.0058)] if o.fino else []), "cristal", 16 if r < 0.04 else 18)
    with o.en(0, 0, h):
        o.revolucion(ralo(o, [(r * 0.90, -0.004), (r * 1.03, 0.0002), (r * 1.045, 0.0022), (r * 1.03, 0.0048), (r * 0.90, 0.0076), (r * 0.52, 0.0108), (r * 0.16, 0.0128), (0.0040, 0.0150), (0.0038, 0.0175), (0.0068, 0.0200), (0.0078, 0.0235), (0.0064, 0.0270), (0, 0.0285)], 0, 2, 7), "laton", 16 if r < 0.04 else 18, suave=62)


@objeto("frasco_algodon", "Frasco con bolitas de algodón", "lavabo", medidas=(0.092, 0.092, 0.13), donde="lavabo, tocador", max_tris=1300, v=4)
def frasco_algodon(o):
    def d(o):
        for i in range(12):
            a, k = i * 2.4 + (i // 4) * 0.5, i // 4
            with o.en(0.0215 * math.cos(a), 0.0215 * math.sin(a), 0.005 + k * 0.0265 + 0.004 * (i % 3), rz=i * 50, rx=i * 23):
                nu, nv = (10, 7) if o.fino else (7, 5) if i % 4 else (6, 5)
                o.rejilla(lambda u, v, i=i: tuple(0.0165 * (1 + 0.09 * math.sin(u * 12.566 + i) * math.sin(v * 7 + i * 2)) * q for q in (math.cos(2 * PI * u) * math.sin(PI * v), math.sin(2 * PI * u) * math.sin(PI * v), -math.cos(PI * v))), nu, nv, "rizo", "#fdfcf9")
    _frasco_tapa(o, 0.044, 0.100, d)


@objeto("frasco_cotonetes", "Frasco con cotonetes", "lavabo", medidas=(0.077, 0.077, 0.125), donde="lavabo, tocador", max_tris=860, v=4)
def frasco_cotonetes(o):
    def d(o):
        for i in range(17 if o.fino else 14):
            a, r = i * 2.4, 0.0066 * math.sqrt(i); x, y = r * math.cos(a), r * math.sin(a); h = 0.074 + 0.004 * math.sin(i * 5)
            q = (x * 1.10 + 0.002 * math.sin(i * 7), y * 1.10 + 0.002 * math.cos(i * 4), h)
            o.tubo([(x, y, 0.007), q], 0.0013, "madera_obj", 3, "#d8b98a", tapas=False)
            with o.en(*q):
                o.revolucion(ralo(o, [(0.0012, -0.0085), (0.0034, -0.0060), (0.0036, 0.0010), (0.0022, 0.0040), (0, 0.0048)], 3), "rizo", 5, "#fdfcf9", suave=90)
    _frasco_tapa(o, 0.036, 0.095, d)


@objeto("kit_afeitar", "Brocha y rastrillo en su base", "lavabo", medidas=(0.10, 0.075, 0.155), donde="lavabo", max_tris=1020, v=3)
def kit_afeitar(o):
    losa(o, 0.10, 0.075, 0.012, "madera_obj", "nogal", re=0.030, canto=0.0035, n=4)
    with o.en(-0.026, 0, 0.0118):                                  # brocha de tejón: mango torneado y pelo en bulbo
        o.revolucion([(0.0118, 0), (0.0136, 0.0016), (0.0140, 0.0045), (0.0122, 0.0085), (0.0090, 0.0180), (0.0088, 0.0240), (0.0115, 0.0340), (0.0134, 0.0430), (0.0130, 0.0500), (0.0112, 0.0530)], "madera_obj", 12, "ebano", suave=70)
        o.revolucion([(0.0116, 0.0526), (0.0122, 0.0535), (0.0122, 0.0560), (0.0112, 0.0570)], "acero_pulido", 12)
        Q = [(0.0110, 0.0565, "#cdbb98"), (0.0155, 0.0720, "#a08c70"), (0.0192, 0.0880, "#6a5a48"), (0.0186, 0.0985, "#e9dfcc"), (0.0130, 0.1055, "#f6efe2"), (0, 0.1085, "#f6efe2")]
        if not o.fino:
            o.revolucion([q[:2] for q in Q], "mate", 14, [q[2] for q in Q], suave=180)
        else:                                                      # pelo por pelo: surcos finos que abren hacia la punta, y arriba matas disparejas, no una bola lisa
            Q = [(0.0110, 0.0565, "#cdbb98"), (0.0132, 0.0640, "#c2ad88"), (0.0156, 0.0720, "#a08c70"), (0.0178, 0.0800, "#7a6852"), (0.0190, 0.0870, "#5c4d3e"), (0.0193, 0.0910, "#a89a84"), (0.0187, 0.0965, "#ece3d0"), (0.0168, 0.1010, "#f6efe2"), (0.0130, 0.1046, "#f6efe2"), (0.0080, 0.1068, "#f6efe2"), (0.0036, 0.1079, "#f6efe2")]; n = 88; P, C = [], []
            for k, (r, z, c) in enumerate(Q):
                for i in range(n):
                    a = 2 * PI * i / n; h = math.sin(i * 12.9898 + (k // 4) * 3.1) * (0.35 + 0.65 * k / 10) * (0.35 if k > 8 else 1); r_ = r * (1 - 0.016 * (i % 2) * min(1, k / 3)); P.append((r_ * math.cos(a), r_ * math.sin(a), z + 0.0007 * h)); C.append(mezcla(c, "#3a2e24", (0.13 * (i % 2) + 0.05 * abs(h)) * (0.4 if k > 8 else 1)))
            u = len(P) - n; P.append((0, 0, 0.1082)); C.append("#f6efe2")
            o.malla(np.array(P), np.vstack([_malla_rejilla(len(Q), n, True), [(u + n, u + i, u + (i + 1) % n) for i in range(n)]]), "mate", np.array([color(c) for c in C]), 180)
    with o.en(0.026, 0, 0.0118):                                   # rastrillo de una hoja, parado en su cuna
        o.tubo(curva([(0, -0.001, 0), (0, 0, 0.040), (0, 0, 0.085), (0, 0.006, 0.112), (0, 0.013, 0.126)], 2), [0.0050, 0.0062, 0.0064, 0.0058, 0.0050, 0.0044, 0.0040, 0.0040, 0.0036], "madera_obj", 7, "ebano")
        o.tubo([(0, 0.0095, 0.119), (0, 0.0135, 0.1265)], 0.0046, "acero_pulido", 8)
        with o.en(0, 0.0150, 0.1240, rx=-32):
            losa(o, 0.043, 0.0095, 0.0060, "acero_pulido", re=0.0035, canto=0.0018, n=2)
            with o.en(0, 0.0052, 0.0028):
                o.caja(0.0400, 0.0014, 0.0008, "acero_pulido")
            for i in range(9 if o.fino else 0):
                with o.en(-0.018 + i * 0.0045, 0.0045, 0.0002):
                    o.caja(0.0012, 0.0024, 0.0020, "acero_pulido")


@objeto("peine_cepillo", "Cepillo y peine de madera", "lavabo", medidas=(0.15, 0.23, 0.034), donde="lavabo, tocador", max_tris=670, v=3)
def peine_cepillo(o):
    """Cepillo de paleta con su cojín y cerdas de madera con bolita; peine ancho de olivo con los dientes afilados."""
    n = 48 if o.fino else 14
    with o.en(-0.035, 0, 0, rz=8):
        def anillo_(k, z, dz=0.0):                                 # contorno: pala ovalada que se adelgaza en mango
            P = []
            for i in range(n):
                a = 2 * PI * i / n; y = -0.002 + 0.110 * math.sin(a); t = (y + 0.112) / 0.22
                w = np.interp(t, [0, 0.03, 0.12, 0.30, 0.42, 0.52, 0.66, 0.82, 0.94, 1.0], [0.004, 0.0085, 0.0105, 0.0078, 0.0100, 0.0215, 0.0335, 0.0345, 0.0240, 0.0040])
                P.append((math.copysign(max(w - k, 0.001) * min(1, abs(math.cos(a)) ** 0.25), math.cos(a)), y * (1 - k * 6), z + dz * (t - 0.5)))
            return P
        lofta(o, [anillo_(0.004, 0.0004), anillo_(0.0006, 0.0030), anillo_(0, 0.0075), anillo_(0.0010, 0.0115), anillo_(0.0045, 0.0135)], "madera_obj", "olivo", 50)
        with o.en(0, 0.055, 0.0130):
            o.esfera(0.026, "mate", 14, 6, "#3a2a20", sy=1.45, sz=0.17)
            for i in range(30 if o.fino else 16):
                k = 0.0062 if not o.fino else 0.0044; a, r = i * 2.4, k * math.sqrt(i); z = 0.0036 * (1 - (r / 0.026) ** 2)
                q = (r * 1.10 * math.cos(a), r * 1.54 * math.sin(a), z + 0.0165); o.tubo([(r * math.cos(a), r * 1.4 * math.sin(a), z), q], [0.0008, 0.0010], "madera_obj", 3, "#d2ae76", tapas=False)
                if o.fino:
                    with o.en(q[0], q[1], q[2] - 0.0012):
                        o.esfera(0.0016, "madera_obj", 5, 4, "#c9a36a", z=0.001)
    with o.en(0.042, 0, 0, rz=-6):
        lofta(o, [[(x * k + 0.002 * math.sin(PI * (y + 0.085) / 0.17) * 0, y, z) for x, z in ((-0.0050, 0.0012), (-0.0035, 0), (0.0040, 0), (0.0055, 0.0018), (0.0040, 0.0046), (-0.0035, 0.0050), (-0.0055, 0.0036))] for y, k in ((-0.085, 0.45), (-0.081, 0.95), (-0.03, 1.12), (0.03, 1.12), (0.081, 0.95), (0.085, 0.45))][::-1], "madera_obj", "olivo", 45)
        m = 30; P, T = [], []
        for i in range(m):                                         # dientes: cuña que acaba en punta roma
            y = -0.0785 + i * 0.157 / (m - 1); g = 0.0018 if 0 < i < m - 1 else 0.0030; L = 0.0275 - 0.0025 * abs(2 * i / (m - 1) - 1) ** 3; k = len(P)
            P += [(0.0035, y - g, 0.0012), (0.0035, y + g, 0.0012), (0.0035, y + g, 0.0040), (0.0035, y - g, 0.0040), (L, y - g * 0.35, 0.0017), (L, y + g * 0.35, 0.0017), (L + 0.0008, y, 0.0026)]
            T += [(k + 3, k + 6, k + 2), (k, k + 4, k + 3), (k + 3, k + 4, k + 6), (k + 1, k + 2, k + 5), (k + 2, k + 6, k + 5), (k + 4, k + 5, k + 6)]
        o.malla(P, T, "madera_obj", "olivo", 30)


@objeto("perfumes", "Dos perfumes", "lavabo", medidas=(0.13, 0.05, 0.115), donde="lavabo, tocador", max_tris=940, v=3)
def perfumes(o):
    """Uno cuadrado de vidrio grueso con tapa negra, y una gota esmerilada con tapón de perla: el líquido se ve adentro."""
    with o.en(-0.034, 0, 0):
        losa(o, 0.050, 0.030, 0.070, "vidrio_color", "#e3a86a", re=0.005, canto=0.0035, n=1)
        with o.en(0, 0, 0.070):
            o.revolucion([(0.0100, 0), (0.0100, 0.0016), (0.0072, 0.0022), (0.0072, 0.0075), (0, 0.0078)], "laton", 14)
            with o.en(0, 0, 0.0078):
                losa(o, 0.0245, 0.0245, 0.026, "satinado", "#2a2420", re=0.004, canto=0.0018, n=2)
        with o.en(0, 0.0154, 0.020):
            losa(o, 0.028, 0.0008, 0.030, "papel", HUESO, re=0.0003, canto=0.0003, n=1)
        cara(o, "et_perfume", 0.0270, 0.0290, y=0.0162, z=0.0205)
    with o.en(0.036, 0.006, 0):
        o.revolucion([(0, 0.0008), (0.018, 0.0008), (0.0215, 0), (0.0255, 0.0030), (0.0280, 0.0110), (0.0272, 0.0200), (0.0220, 0.0320), (0.0140, 0.0425), (0.0092, 0.0500), (0.0084, 0.0560)], "vidrio_color", 19, ["#7fb9c0"] * 6 + ["#a9cdd2", "#c9e0e2", "#d9ebec", "#d9ebec"], suave=80)
        with o.en(0, 0, 0.055):
            o.revolucion([(0.0096, 0), (0.0092, 0.0024), (0.0086, 0.0050), (0.0092, 0.0068), (0.0060, 0.0084)], "laton", 12, suave=60)
            with o.en(0, 0, 0.0074):
                o.esfera(0.0125, "brillo", 15, 8, "#f1ebdc")


@objeto("neceser", "Neceser de lona", "lavabo", medidas=(0.240, 0.115, 0.13), donde="lavabo, repisa", max_tris=760, v=3)
def neceser(o):
    """Bolsa de fondo plano que cierra arriba en pico, con su cierre de latón, jalador de cuero, correa y base de piel."""
    m, k = (20, 13) if o.fino else (14, 8); A, C = [], []

    def aro(x, sale=0.0):
        t = abs(x) / 0.118; w = 1 - 0.10 * t ** 6; al = 0.120 - 0.010 * math.cos(x * 22) * 0.4 - 0.006 * t ** 4 - 0.004 * math.sin(x * 40 + 1); P = []
        for i in range(m):
            a = 2 * PI * i / m - PI / 2; z = 0.5 + 0.5 * math.copysign(abs(math.sin(a)) ** 0.62, math.sin(a))
            y = math.copysign(abs(math.cos(a)) ** 0.42, math.cos(a)) * (0.054 * (1 - 0.86 * z ** 2.3) + 0.004 * math.sin(PI * z) + 0.0016 * math.sin(x * 60 + z * 9)) * w
            P.append((x, y * (1 + sale), z * al * (1 - 0.0 * t)))
        return P
    xs = [-0.1175, *np.linspace(-0.1165, 0.1165, k), 0.1175]
    for i, x in enumerate(xs):
        q = np.array(aro(x)); A.append(q * ([1, 0.90, 0.95] if i in (0, len(xs) - 1) else 1) + ([0, 0, 0.003] if i in (0, len(xs) - 1) else 0))
    lofta(o, A[::-1], "textil", "#24506a", 70)
    b = [np.array(aro(x, 0.012)) for x in xs]; j = [i for i in range(m) if b[k // 2][i][2] < 0.050]   # base de piel, sólo la parte baja
    j = sorted(j, key=lambda i: math.atan2(b[k // 2][i][2] - 0.2, b[k // 2][i][1])); lofta(o, [q[j] * [1.002, 1.0, 1.0] for q in b][::-1], "cuero", CUERO, 60, tapas=(False, False), cierra=False)
    cz = [np.array([x, 0, max(p[2] for p in aro(x)) + 0.0014]) for x in np.linspace(-0.104, 0.104, 15 if o.fino else 7)]
    o.tubo(cz, 0.0040, "textil", 5, "#17364a", aplasta=0.6); o.tubo([p + [0, 0, 0.0022] for p in cz], 0.0021, "laton", 5)
    q = cz[-1]
    o.tubo(curva([q + [-0.004, 0, 0.004], q + [0.006, 0.006, 0.006], q + [0.012, 0.016, -0.004], q + [0.013, 0.021, -0.022]], 2), [0.0020, 0.0022, 0.0026, 0.0040, 0.0046, 0.0046, 0.0040], "cuero", 5, CUERO, aplasta=0.45)
    if o.fino:
        for s in (-1, 1):
            pespunte(o, [p + [0, s * 0.0050, -0.0030] for p in cz], "#d9c79e", paso=0.0055)
            e = [np.array(p) * [1, 1.004, 1] for p in aro(s * 0.1070)]; pespunte(o, [*e, e[0]], "#d9c79e", paso=0.0055)      # la costura que une cada cabecera
            o.tubo(np.array(aro(s * 0.1168)) + [0, 0, 0.0004], 0.0017, "textil", 4, "#17364a", cerrado=True)
        en = lambda x, z: aro_y(x, z)
        def aro_y(x, z):                                           # el punto de la lona del frente a esa altura
            f = [p for p in aro(x) if p[1] > 0]; f.sort(key=lambda p: p[2]); return (x, float(np.interp(z, [p[2] for p in f], [p[1] for p in f])) + 0.0012, z)
        P = [en(x, z) for z in np.linspace(0.066, 0.092, 5) for x in np.linspace(-0.026, 0.026, 7)]; o.malla(np.array(P), _malla_rejilla(5, 7)[:, [0, 2, 1]], "cuero", CUERO, 60)      # parche de piel con el volcán
        q = rect_redondo(0.047, 0.021, 0.003, 2); pespunte(o, [tuple(np.array(en(a, 0.079 + b)) + [0, 0.0006, 0]) for a, b in [*q, q[0]]], "#e6cf9a", r=0.0005, paso=0.0042, mat="cuero")
        bordado(o, lambda x, z: tuple(np.array(en(x, 0.079 + z)) + [0, 0.0006, 0]), 0.0085, "#e6cf9a")


# ── Toallas ─────────────────────────────────────────────────────────────────────────────────────────────────
def pila_rizo(o, w, l, piezas, c, h=0.058, cenefa=None, capas=4, nx=2):
    """Pila de toallas: cada una es UNA tela doblada con el lomo hacia +Y, vencida por el peso de las de arriba; no caen exactas."""
    z = 0.0
    for i in range(piezas):
        k = h * (0.96 + 0.05 * i)                                  # la de abajo carga a las demás: queda más delgada
        with o.en(0.0035 * math.sin(i * 2.1 + 0.6), 0.003 * math.cos(i * 1.9), z, rz=1.3 * math.sin(i * 2.3)):
            doblada(o, w, l, k, "rizo", c if isinstance(c, str) else c[i % len(c)], capas=capas, nx=nx, cenefa=cenefa, sem=i, arruga=0.0016, vence=0.004)
            if cenefa and i == piezas - 1:                         # la etiqueta tejida, cosida en la orilla
                with o.en(w * 0.5 + 0.0012, l * 0.10, k * 0.52, rz=90, rx=90):
                    o.lamina(0.030, 0.014, "rizo", "#f1e9d8"); pespunte(o, [(-0.013, 0.0052, 0.0005), (0.013, 0.0052, 0.0005)], ORO, r=0.0004, paso=0.0028, mat="rizo")
        z += k * 0.985


T_ = "lavabo, repisa, banco"
objeto("toalla_bano_pila", "Toallas de baño dobladas", "toallas", medidas=(0.36, 0.28, 0.235), donde="toallero, repisa, banco", max_tris=2280, v=3)(lambda o: pila_rizo(o, 0.36, 0.28, 4, BLANCA, 0.0583, (ORO, 0.007)))
objeto("toalla_manos_par", "Toallas de manos dobladas", "toallas", medidas=(0.23, 0.17, 0.10), donde=T_, max_tris=1050, v=3)(lambda o: pila_rizo(o, 0.23, 0.17, 2, BLANCA, 0.0495, (ORO, 0.006)))
objeto("toalla_facial_pila", "Toallitas faciales", "toallas", medidas=(0.14, 0.14, 0.085), donde=T_, max_tris=600, v=3)(lambda o: pila_rizo(o, 0.14, 0.14, 4, (BLANCA, ARENA), 0.0212, None, capas=2, nx=1))


@objeto("toallitas_rollo", "Toallitas enrolladas en su charola", "toallas", medidas=(0.27, 0.16, 0.10), donde="lavabo", max_tris=1840, v=2)
def toallitas_rollo(o):
    charola(o, 0.27, 0.16, 0.014, "madera_obj", "teca")
    for i, (x, z) in enumerate(((-0.075, 0), (-0.025, 0), (0.025, 0), (0.075, 0), (-0.050, 0.0425), (0.0, 0.0425), (0.050, 0.0425))):
        with o.en(x, 0.004 * math.sin(i * 2.2), 0.006 + z, rz=90 + 1.6 * math.sin(i * 3.1)):
            enrollada(o, 0.0245, 0.128 + 0.003 * math.sin(i * 4), "rizo", (BLANCA, ARENA)[(i + i // 4) % 2], vueltas=2.0, nx=1, sem=i, seg=8)


@objeto("toalla_bano_rollo", "Toalla de baño enrollada", "toallas", medidas=(0.34, 0.122, 0.135), donde="repisa, cesto, banco", max_tris=970, v=2)
def toalla_bano_rollo(o):
    enrollada(o, 0.071, 0.34, "rizo", BLANCA, vueltas=3.2, nx=3, cenefa=(ORO, 0.007), seg=11)


def toalla_colg(o, w, alto, c, cenefa=ORO, sem=0, ondas=0.013):
    """Toalla doblada a lo largo sobre la barra (eje X): el frente cae más que atrás y la de adentro asoma por la orilla."""
    colgada(o, w, alto, "rizo", c, g=0.0115, cenefa=(cenefa, 0.008), ondas=ondas, sem=sem, nx=5, nz=5)
    if o.fino:                                                     # el volcán bordado al centro, y el dobladillo cosido
        def en(x, z):
            zz = -alto * 0.62 + z; ca = -zz / alto; u = x / w * 2
            return np.array([x, 0.011 + 0.0115 * 2.02 + 0.0008 + ondas * ca ** 1.25 * (0.62 + 0.62 * math.sin(u * 3.6 + sem) + 0.38 * math.sin(u * 6.9 + sem * 2.1)) - 0.004 * ca * (1 - ca), zz])
        bordado(o, en, 0.034, cenefa, mat="rizo", hilo=0.0011)
        for s in (-1, 1):
            pespunte(o, [en(s * w * 0.45 * q, -alto * 0.38 + 0.018) for q in np.linspace(0.02, 1.0, 9)], mezcla(c, "#8a7a5a", 0.25), paso=0.009, mat="rizo")


objeto("toalla_bano_colgada", "Toalla de baño colgada", "toallas", donde="barra del toallero", max_tris=1910, v=2)(lambda o: toalla_colg(o, 0.40, 0.62, BLANCA))
objeto("toalla_manos_colgada", "Toalla de manos colgada", "toallas", donde="aro o barra junto al lavabo", max_tris=1910, v=2)(lambda o: toalla_colg(o, 0.27, 0.40, BLANCA, sem=2, ondas=0.009))
objeto("toalla_arena_colgada", "Toalla arena colgada", "toallas", donde="barra del toallero", max_tris=1910, v=2)(lambda o: toalla_colg(o, 0.36, 0.52, ARENA, "#f7f4ed", sem=4))
objeto("toalla_mar_colgada", "Toalla verde mar colgada", "toallas", donde="barra del toallero", max_tris=1910, v=2)(lambda o: toalla_colg(o, 0.36, 0.52, MAR, "#f7f4ed", sem=5))


@objeto("toallero_barras", "Toallero tibio de barras", "toallas", medidas=(0.52, 0.098, 1.16), donde="muro del baño", max_tris=740, v=2)
def toallero_barras(o):
    for s in (-1, 1):
        o.tubo([(s * 0.245, 0.085, 0.004), (s * 0.245, 0.085, 1.146)], 0.0125, "laton", 8)
        for z in (0.0, 1.146):                                     # remates torneados
            with o.en(s * 0.245, 0.085, z):
                o.revolucion([(0, 0), (0.0105, 0.0006), (0.0138, 0.0030), (0.0138, 0.0072), (0.0122, 0.0090)] if z == 0 else [(0.0122, -0.004), (0.0138, -0.002), (0.0138, 0.0022), (0.0105, 0.0050), (0, 0.0056)], "laton", 8, suave=60)
        for z in (0.12, 1.03):
            o.tubo([(s * 0.245, 0.004, z), (s * 0.245, 0.085, z)], 0.008, "laton", 6, tapas=False)
            with o.en(s * 0.245, 0, z, rx=-90):
                o.revolucion([(0.0225, 0), (0.0230, 0.0016), (0.0215, 0.0046), (0.0120, 0.0064), (0.0086, 0.0100)], "laton", 9, suave=55)
    for z in (0.10, 0.30, 0.50, 0.70, 0.90, 1.08):
        o.tubo([(-0.245, 0.085, z), (0.245, 0.085, z)], 0.0085, "laton", 6, tapas=False)
    if o.fino:                                                     # casquillos donde cada barra entra al larguero, y el botón de tibio
        for z in (0.10, 0.30, 0.50, 0.70, 0.90, 1.08):
            for s in (-1, 1):
                o.tubo([(s * 0.236, 0.085, z), (s * 0.2285, 0.085, z)], [0.0104, 0.0098], "laton", 10)
        with o.en(0.245, 0.0975, 0.055, rx=-90):
            o.revolucion([(0.0052, 0), (0.0050, 0.0022), (0, 0.0026)], "laton", 14)


@objeto("escalera_toallas", "Escalera de teca para toallas", "toallas", medidas=(0.504, 0.38, 1.75), donde="recargada en el muro del baño", max_tris=620, v=2)
def escalera_toallas(o):
    """Largueros redondos que adelgazan hacia arriba, peldaños espigados y zapatas de cuero para no rayar el piso."""
    en = lambda z: 0.36 - 0.34 * z / 1.75
    for s in (-1, 1):
        o.tubo([(s * 0.235, en(z), z) for z in (0.006, 0.05, 0.60, 1.20, 1.735, 1.750)], [0.0165, 0.0170, 0.0172, 0.0162, 0.0145, 0.0085], "madera_obj", 11, "teca", suave=50)
        o.tubo([(s * 0.235, en(0.0) + 0.0005, 0.0), (s * 0.235, en(0.018), 0.018)], 0.0175, "cuero", 11, CUERO_OSC)
    for i, z in enumerate((0.35, 0.70, 1.05, 1.40)):
        o.tubo([(-0.250, en(z), z), (-0.12, en(z), z), (0.12, en(z), z), (0.250, en(z), z)], [0.0108, 0.0128, 0.0128, 0.0108], "madera_obj", 7, mezcla("teca", "#6a4020", 0.10 * (i % 2)))
    if o.fino:                                                     # espigas de ébano en cada peldaño
        for z in (0.35, 0.70, 1.05, 1.40):
            for s in (-1, 1):
                with o.en(s * 0.235, en(z) + 0.0166, z, rx=-90):
                    o.revolucion([(0.0040, 0), (0.0036, 0.0012), (0, 0.0016)], "madera_obj", 9, "ebano")


# ── Regadera y tina ─────────────────────────────────────────────────────────────────────────────────────────
@objeto("tapete_bano", "Tapete de baño de rizo", "regadera", medidas=(0.72, 0.48, 0.022), donde="a la salida de la regadera y la tina", max_tris=960, v=2)
def tapete_bano(o):
    """Un solo tejido grueso: orilla cosida, canal, marco de otro tono y campo de rizo alto con el volcán tejido en relieve."""
    W, D = 0.36, 0.24; k = (5, 4) if not o.fino else (13, 9)
    corte = [0.0, 0.004, 0.016, 0.022, 0.044, 0.0465, 0.062, 0.0645, 0.074]; alto = [0.0, 0.009, 0.014, 0.0125, 0.0190, 0.0190, 0.0190, 0.0190, 0.0215]; sz = np.interp
    eje = lambda M, n: np.concatenate([[-M + q for q in corte], np.linspace(-M + corte[-1], M - corte[-1], n + 1)[1:-1], [M - q for q in corte[::-1]]])
    X, Y = np.meshgrid(eje(W, k[0]), eje(D, k[1])); ex, ey = W - np.abs(X), D - np.abs(Y); e = np.minimum(ex, ey)
    esq = np.hypot(np.maximum(0.03 - ex, 0), np.maximum(0.03 - ey, 0)); f = np.where((ex < 0.03) & (ey < 0.03), np.minimum(1, 0.030 / np.maximum(np.maximum(0.03 - ex, 0.03 - ey) * 0 + esq, 1e-9)), 1.0)
    PX, PY = np.sign(X) * (np.abs(X) - np.where(f < 1, (np.maximum(0.03 - ex, 0)) * (1 - f), 0)), np.sign(Y) * (np.abs(Y) - np.where(f < 1, (np.maximum(0.03 - ey, 0)) * (1 - f), 0))
    Z = sz(e, corte, alto) + np.where(e > 0.07, 0.0012 * np.sin(X * 31 + 1) * np.sin(Y * 27 + 2), 0); Z[e <= 0.0001] = 0.0
    C = np.tile(color(BLANCA), Z.shape + (1,)); C[(e > 0.0452) & (e < 0.0632)] = color(ARENA); C[(e > 0.017) & (e < 0.030)] = mezcla(BLANCA, "#8a7a5a", 0.20)
    m, n = Z.shape; i, j = np.meshgrid(np.arange(m - 1), np.arange(n - 1), indexing="ij"); a, b, c, d = i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j
    o.malla(np.stack([PX, PY, Z], -1).reshape(-1, 3), np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)]), "rizo", C.reshape(-1, 3), 180)
    if o.fino:
        for p in ([(-0.050, -0.022), (-0.012, 0.030), (0.012, 0.030), (0.050, -0.022)], [(q, -0.040 + 0.005 * math.sin(q * 130)) for q in np.linspace(-0.05, 0.05, 19)]):
            o.tubo([(x, y, 0.0215) for x, y in p], 0.0032, "rizo", 4, ARENA)
        o.tubo([(0.074 * math.cos(q), 0.074 * math.sin(q), 0.0215) for q in np.linspace(0, 2 * PI, 41)[:-1]], 0.0032, "rizo", 4, ARENA, cerrado=True)


@objeto("tarima_teca", "Tarima de teca", "regadera", medidas=(0.70, 0.45, 0.034), donde="regadera o frente a la tina", max_tris=820, v=2)
def tarima_teca(o):
    for i in range(8):
        with o.en(-0.301 + i * 0.086, 0, 0.012):
            losa(o, 0.075, 0.45, 0.022, "madera_obj", mezcla("teca", ("#7a5230", "#e0b070")[i % 2], (0.0, 0.10, 0.05, 0.14)[i % 4]), re=0.006, canto=0.0028, n=2)
            if o.fino:
                for y in (-0.15, 0.15):                            # taquetes de madera sobre los tornillos
                    with o.en(0, y, 0.0219):
                        o.cilindro(0.0055, 0.0004, "madera_obj", 9, mezcla("teca", "#5a3418", 0.45))
    for y in (-0.15, 0.15):
        with o.en(0, y, 0.002):
            o.caja(0.68, 0.04, 0.0105, "madera_obj", mezcla("teca", "#5a3418", 0.25))
        for x in (-0.31, 0, 0.31):
            with o.en(x, y, 0):
                o.cilindro(0.010, 0.003, "mate", 8, "#3a2f28", tapa=False, fondo=True)


@objeto("esponja_mar", "Esponja de mar", "regadera", medidas=(0.13, 0.11, 0.085), donde="nicho, banca de la regadera, tina", max_tris=800, v=2)
def esponja_mar(o):
    """Bulto irregular con ojos: los hoyos son hondos y oscuros, los lomos claros, como la esponja natural."""
    nu, nv = (44, 28) if o.fino else (28, 14); g = np.random.default_rng(12); ojos = g.normal(size=(60 if o.fino else 34, 3)); ojos /= np.linalg.norm(ojos, axis=1, keepdims=True); tam = g.uniform(0.09, 0.19, len(ojos))
    a = np.linspace(0, 2 * PI, nu + 1); b = np.linspace(0, PI, nv + 1); A, B = np.meshgrid(a, b); N = np.stack([np.cos(A) * np.sin(B), np.sin(A) * np.sin(B), np.cos(B)], -1)
    d = np.arccos(np.clip(N @ ojos.T, -1, 1)); hoyo = (np.exp(-(d / tam) ** 2)).max(-1); bul = 1 + 0.09 * np.sin(N[..., 0] * 4 + 1) * np.sin(N[..., 1] * 5 + 2) + 0.05 * np.sin(N[..., 2] * 7 + N[..., 0] * 5)
    P = np.sign(N) * np.abs(N) ** 0.86 * np.array([0.062, 0.052, 0.041]) * (bul * (1 - 0.17 * hoyo))[..., None]; P[..., 2] = np.maximum(P[..., 2] + 0.0385, 0.0)
    C = color("#e6c98f") * (1 - hoyo[..., None] ** 2 * 0.85) + color("#5e3d18") * hoyo[..., None] ** 2 * 0.85; n = nu + 1
    i, j = np.meshgrid(np.arange(nv), np.arange(nu), indexing="ij"); p, q, r_, t = i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j
    o.malla(P.reshape(-1, 3), np.concatenate([np.stack([p, r_, q], -1).reshape(-1, 3), np.stack([p, t, r_], -1).reshape(-1, 3)]), "rizo", C.reshape(-1, 3), 180)


@objeto("cepillo_espalda", "Cepillo de espalda", "regadera", medidas=(0.07, 0.42, 0.054), donde="regadera, tina", max_tris=520, v=3)
def cepillo_espalda(o):
    with o.en(0, 0, 0.026):                                        # pala y mango de una pieza, con su curva
        Y = [(-0.210, 0.0055, 0.0045), (-0.204, 0.0095, 0.0070), (-0.170, 0.0125, 0.0088), (-0.080, 0.0098, 0.0078), (0.010, 0.0092, 0.0075), (0.055, 0.0150, 0.0080), (0.090, 0.0290, 0.0088), (0.135, 0.0345, 0.0090), (0.180, 0.0300, 0.0085), (0.203, 0.0170, 0.0070), (0.210, 0.0060, 0.0045)]
        m = 18 if o.fino else 10
        lofta(o, [[(w * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a)), y, 0.0095 + 0.010 * math.sin(max(0, -y + 0.02) * 9) + h * math.copysign(abs(math.sin(a)) ** 0.8, math.sin(a))) for a in np.linspace(0, 2 * PI, m + 1)[:-1]] for y, w, h in Y][::-1], "madera_obj", "teca", 70)
    with o.en(0, 0.135, 0):
        crin(o, 0.0262, 0.0560, 0.0285, 0.0, 34, "#efe0bd", "#b99a62", abre=0.10, px=0.8, py=0.85)
    o.tubo(curva([(0, -0.196, 0.050), (0.010, -0.212, 0.044), (0.004, -0.222, 0.036), (-0.008, -0.212, 0.040), (0, -0.196, 0.050)], 2), 0.0013, "madera_obj", 4, CUERO, tapas=False) if o.fino else None


@objeto("jalador_vidrio", "Jalador para el cristal", "regadera", medidas=(0.24, 0.036, 0.212), donde="colgado en el cancel de la regadera", max_tris=420, v=2)
def jalador_vidrio(o):
    with o.en(0, 0.020, 0.011):
        losa(o, 0.24, 0.015, 0.017, "acero_cepillado", re=0.0072, canto=0.004, n=3)
    with o.en(0, 0.020, 0):
        lofta(o, [[(x, y * k, z) for y, z in ((-0.0024, 0.0135), (-0.0009, 0.0), (0.0009, 0.0), (0.0024, 0.0135))] for x, k in ((0.1185, 1), (-0.1185, 1))], "mate", "#1c1c1c", 40)
    with o.en(0, 0.020, 0.027):
        o.revolucion([(0.0115, 0), (0.0105, 0.004), (0.0080, 0.012), (0.0072, 0.020)], "acero_cepillado", 12, suave=70)
    o.tubo(curva([(0, 0.020, 0.044), (0, 0.021, 0.10), (0, 0.022, 0.170), (0, 0.020, 0.195), (0, 0.010, 0.2045), (0, 0.001, 0.200), (0, -0.0015, 0.190)], 3 if o.fino else 2), 0.0072, "acero_cepillado", 7)


@objeto("sales_bano", "Frasco de sales con cucharita", "tina", medidas=(0.10, 0.095, 0.15), donde="puente de la tina, banquito", max_tris=780, v=4)
def sales_bano(o):
    n, m = (30, 9) if o.fino else (14, 3)                          # las sales: monte de granos, con capas de lavanda

    def sal(u, v):
        a = 2 * PI * u; r = 0.0436 * (1 - v) ** 0.8; j = (0.0011 * math.sin(round(a * 13) * 2.7 + v * 31) + 0.0009 * math.sin(round(a * 7) * 1.9 - v * 47)) * min(1, (1 - v) * 3)
        return (r * math.cos(a), r * math.sin(a), 0.074 + 0.010 * v + (j if v > 0 else 0) + 0.004 * math.cos(a + 1) * (1 - v))
    o.revolucion([(0.036, 0.0050), (0.0436, 0.0095), (0.0438, 0.0280), (0.0438, 0.0285), (0.0438, 0.0480), (0.0438, 0.0485), (0.0436, 0.0765)], "comida", 15, ["#d6cbe6", "#d6cbe6", "#cdbfdf", "#f2edf6", "#efe9f4", "#c3b2d8", "#d9cde8"])
    o.rejilla(sal, n, m, "comida", "#efe8f4")
    if o.fino:                                                     # cristales sueltos encima, y contra el vidrio donde se juntan las capas
        g = np.random.default_rng(12)
        for i in range(90):
            a, v = i * 2.39996, (g.random() * 0.92) if i < 55 else 0.0; x, y, z = sal(a / (2 * PI) % 1, v); z = z if i < 55 else (0.0283, 0.0483)[i % 2] + g.uniform(-0.0012, 0.0012); d = g.uniform(0.0011, 0.0021); k = 1.0 if i < 55 else 1.004
            with o.en(x * k, y * k, z, rz=g.uniform(0, 90), rx=g.uniform(-40, 40)):
                o.caja(d, d * 0.8, d * 0.7, "comida", ("#ffffff", "#fbf8ff", "#ece4f5", "#d9cbea")[i % 4])
    o.revolucion(ralo(o, [(0, 0.001), (0.038, 0.001), (0.042, 0), (0.0455, 0.0035), (0.0462, 0.0100), (0.0462, 0.0940), (0.0440, 0.1035), (0.0392, 0.1110), (0.0380, 0.1160), (0.0380, 0.1210), (0.0405, 0.1222), (0.0400, 0.1245), (0.0375, 0.1245)], 1, 3, 9, 11), "cristal", 17, suave=60); etiqueta(o, "et_sales", 0.0464, 0.020, 0.085, ang=90)
    with o.en(0, 0, 0.1185):
        o.revolucion([(0.0350, 0), (0.0372, 0.0060), (0.0385, 0.0255), (0.0365, 0.0285), (0, 0.0290)], "mate", 18, "corcho", suave=45)
        if o.fino:                                                 # poros del corcho
            for i in range(46):
                a = i * 2.39996
                if i % 2:
                    r = 0.034 * math.sqrt((i + 0.5) / 46); o.tubo([(r * math.cos(a), r * math.sin(a), 0.02905), ((r + 0.0022) * math.cos(a + 0.05), (r + 0.0022) * math.sin(a + 0.05), 0.02905)], [0.0006, 0.0003], "mate", 3, "#a57a48", tapas=False, aplasta=0.3)
                else:
                    z = 0.008 + 0.016 * ((i * 0.618) % 1); r = 0.0374 + 0.0011 * z / 0.026; o.tubo([(r * math.cos(a), r * math.sin(a), z), (r * math.cos(a + 0.07), r * math.sin(a + 0.07), z + 0.0004)], [0.0007, 0.0003], "mate", 3, "#a57a48", tapas=False, aplasta=0.5)
    p = [(0.0420, -0.026, 0.118), (0.0490, -0.014, 0.080), (0.0510, -0.002, 0.030)]                     # cucharita amarrada al cuello
    o.tubo(p, [0.0026, 0.0030, 0.0026], "madera_obj", 6, "olivo", aplasta=0.75)
    with o.en(0.0530, 0.0012, 0.0200, rz=-84, rx=78):
        o.esfera(0.0118, "madera_obj", 10, 6, "olivo", sy=1.25, sz=0.42)
    o.tubo([(0.0398 * math.cos(q), 0.0398 * math.sin(q), 0.1135 + 0.0006 * math.sin(q * 3)) for q in np.linspace(0, 2 * PI, 37)[:-1]], 0.0013, "madera_obj", 3, CUERO, cerrado=True) if o.fino else None


@objeto("puente_tina", "Puente de teca para la tina", "tina", medidas=(0.90, 0.22, 0.045), donde="atravesado sobre la tina", max_tris=700, v=2)
def puente_tina(o):
    for i, y in enumerate((-0.085, -0.0285, 0.0285, 0.085)):
        with o.en(0, y, 0.009):
            losa(o, 0.90, 0.049, 0.0165, "madera_obj", mezcla("teca", "#7a4a26", (0.0, 0.10, 0.04, 0.14)[i]), re=0.012, canto=0.003, n=2)
    for x in (-0.36, 0.36):
        with o.en(x, 0, 0.0012):
            losa(o, 0.034, 0.21, 0.0085, "madera_obj", mezcla("teca", "#5a3418", 0.20), re=0.006, canto=0.002, n=1)
        for s in (-1, 1):
            with o.en(x, s * 0.080, 0):
                o.cilindro(0.0095, 0.002, "mate", 8, "#3a2f28", tapa=False, fondo=True)
    for y in (-0.106, 0.106):                                      # barandal bajo de varilla con sus tres postes
        o.tubo([(-0.252, y, 0.0415), (0.252, y, 0.0415)], 0.0040, "madera_obj", 6, "teca")
        for x in (-0.24, 0.0, 0.24):
            o.tubo([(x, y, 0.022), (x, y, 0.0405)], 0.0034, "madera_obj", 6, mezcla("teca", "#5a3418", 0.25), tapas=False)
    if o.fino:
        for x in (-0.36, 0.36):
            for y in (-0.085, -0.0285, 0.0285, 0.085):
                with o.en(x, y, 0.0254):
                    o.cilindro(0.0042, 0.0004, "madera_obj", 8, mezcla("teca", "#5a3418", 0.45))


@objeto("atril_libro", "Atril con libro abierto", "tina", medidas=(0.29, 0.13, 0.170), donde="puente de la tina", max_tris=300, v=3)
def atril_libro(o):
    """Libro abierto de verdad: las hojas arquean desde el lomo y se ve el canto; descansa en un atril de varilla y repisa."""
    u0, v0, u1, v1 = ATLAS.uv("paginas"); m = 20 if o.fino else 12
    arco = lambda x: 0.0135 * (1 - math.exp(-(abs(x) / 0.012) ** 1.2)) * (1 - 0.45 * (abs(x) / 0.137) ** 2.2)
    with o.en(0, 0.03, 0.004, rx=26):
        with o.en(0, -0.007, 0.010):
            losa(o, 0.215, 0.008, 0.138, "madera_obj", "teca", re=0.002, canto=0.0015, n=1)
        with o.en(0, 0.013, 0):
            losa(o, 0.225, 0.036, 0.0085, "madera_obj", "teca", re=0.004, canto=0.002, n=1)
        with o.en(0, 0.0295, 0.007):
            o.caja(0.225, 0.004, 0.0065, "madera_obj", mezcla("teca", "#5a3418", 0.15))
        with o.en(0, 0, 0.0088):
            for s in (-1, 1):                                      # pastas abiertas
                with o.en(s * 0.072, 0.0002, 0, rz=s * 1.2):
                    o.caja(0.142, 0.0026, 0.154, "papel", "#d8573a")
            xs = np.linspace(-0.1385, 0.1385, m + 1)
            cu = lambda x, z: (x, 0.0036 + arco(x), z)
            o.rejilla(lambda u, v: cu(0.1385 - 0.277 * u, 0.003 + 0.148 * v), m, 1, IMP, uv=(u0, v0, u1, v1))
            for z, sg in ((0.151, 1), (0.003, -1)):                # canto de las hojas, arriba y abajo, y los costados
                P = [q for x in xs for q in (cu(x, z), (x, 0.0016, z))]; o.malla(P, [t for i in range(m) for t in ((2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2))], "papel", "#e9dfc6", 180)
            for s in (-1, 1):
                x = s * 0.1385; P = [cu(x, 0.003), cu(x, 0.151), (x + s * 0.0014, 0.0016, 0.151), (x + s * 0.0014, 0.0016, 0.003)]; o.malla(P, [(0, 1, 2), (0, 2, 3)] if s < 0 else [(0, 2, 1), (0, 3, 2)], "papel", "#e4d9bd", 180)
            if o.fino:                                             # una hoja a medio pasar
                w_ = u1 - u0; o.rejilla(lambda q, v: (0.126 - 0.122 * q, 0.0150 + 0.022 * math.sin((1 - q) * 2.5) * (0.70 + 0.30 * q) + 0.0035 * (1 - q) * math.sin(v * 2.6), 0.004 + 0.146 * v), 12, 3, IMP, uv=(u0 + w_ * 0.045, v0, u0 + w_ * 0.485, v1))
    for s in (-1, 1):
        o.tubo([(s * 0.070, -0.022, 0.118), (s * 0.082, -0.062, 0.004)], 0.0042, "madera_obj", 7, "teca")
    o.tubo([(-0.081, -0.058, 0.014), (0.081, -0.058, 0.014)], 0.0034, "madera_obj", 6, "teca")


@objeto("cubeta_toallas", "Cubeta de latón con toallas", "tina", medidas=(0.355, 0.34, 0.52), donde="junto a la tina o regadera", max_tris=1660, v=2)
def cubeta_toallas(o):
    o.revolucion(ralo(o, [(0, 0.001), (0.118, 0.001), (0.126, 0), (0.1305, 0.0050), (0.1350, 0.060), (0.1360, 0.0635), (0.1385, 0.0640), (0.1390, 0.0670), (0.1370, 0.0690), (0.1580, 0.300), (0.1625, 0.3035), (0.1640, 0.3075), (0.1620, 0.3115), (0.1575, 0.3110), (0.1530, 0.300), (0.1360, 0.100), (0, 0.095)], 1, 3, 5, 7, 11, 13), "laton", 26, suave=50)
    for s in (-1, 1):                                              # asas remachadas
        with o.en(s * 0.1560, 0, 0.262):
            o.tubo(curva([(0, -0.034, 0), (s * 0.016, -0.034, 0.004), (s * 0.022, -0.020, 0.008), (s * 0.022, 0.020, 0.008), (s * 0.016, 0.034, 0.004), (0, 0.034, 0)], 2), 0.0042, "laton", 7)
    for i, (x, y) in enumerate(((-0.066, 0.045), (0.066, 0.050), (0.004, -0.070))):
        with o.en(x, y, 0.300 + (0, 0.006, -0.008)[i], rz=i * 130 + 20, ry=-90 + (4, -5, 3)[i]):
            with o.en(0, 0, -0.058):
                enrollada(o, 0.060 - 0.003 * (i == 1), 0.40, "rizo", (BLANCA, ARENA, BLANCA)[i], vueltas=2.0 if not o.fino else 2.4, nx=1, sem=i, seg=7, cenefa=(ORO, 0.007) if i != 1 else None)


@objeto("banco_teca", "Banco de teca", "tina", medidas=(0.40, 0.30, 0.44), donde="junto a la tina o la regadera", max_tris=720, v=2)
def banco_teca(o):
    for i in range(5):                                             # asiento apenas cóncavo
        with o.en(-0.16 + i * 0.08, 0, 0.415 - 0.004 * (1 - abs(i - 2) / 2), ry=(i - 2) * -1.6):
            losa(o, 0.074, 0.30, 0.024, "madera_obj", mezcla("teca", "#7a4a26", (0.0, 0.10, 0.03, 0.13, 0.05)[i]), re=0.008, canto=0.004, n=2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            o.tubo([(sx * 0.1805, sy * 0.132, 0.0), (sx * 0.176, sy * 0.129, 0.12), (sx * 0.163, sy * 0.117, 0.39), (sx * 0.162, sy * 0.116, 0.414)], [0.0105, 0.0130, 0.0165, 0.0165], "madera_obj", 7, "teca")
        with o.en(sx * 0.163, 0, 0.368):
            losa(o, 0.022, 0.226, 0.040, "madera_obj", mezcla("teca", "#5a3418", 0.12), re=0.004, canto=0.002, n=1)
        o.tubo([(sx * 0.1735, -0.127, 0.165), (sx * 0.1735, 0.127, 0.165)], 0.0085, "madera_obj", 6, "teca", tapas=False)
    o.tubo([(-0.1735, 0, 0.165), (0.1735, 0, 0.165)], 0.0085, "madera_obj", 6, "teca", tapas=False)
    if o.fino:                                                     # tapones de ébano sobre los tornillos del asiento
        for i in range(5):
            for y in (-0.112, 0.112):
                with o.en(-0.16 + i * 0.08, y, 0.4388 - 0.004 * (1 - abs(i - 2) / 2)):
                    o.revolucion([(0.0042, 0), (0.0038, 0.0008), (0, 0.0010)], "madera_obj", 9, "ebano")


# ── Sanitario ───────────────────────────────────────────────────────────────────────────────────────────────
def _papel(o, r=0.054, L=0.10, cola=True):
    """Rollo de papel acostado a lo largo de X, centrado en el origen, con su hoja que cae y la punta doblada en pico."""
    with o.en(-L / 2, 0, 0, ry=90):
        o.revolucion([(0.0195, 0.0008), (r - 0.006, 0.0002), (r - 0.0008, 0.0008), (r, 0.0030), (r, L - 0.0030), (r - 0.0008, L - 0.0008), (r - 0.006, L - 0.0002), (0.0195, L - 0.0008)], "papel", 17, "#fbfaf6", suave=50); o.revolucion([(0.0195, L - 0.0008), (0.0195, 0.0008)], "papel", 12, "#c9b08a")
        if o.fino:                                                 # vueltas del papel en los cantos
            for q in (0.0265, 0.034, 0.0415, 0.048):
                for z in (0.0001, L - 0.0001):
                    anillo(o, q, 0.00035, "papel", "#ddd8cc", n=26, lados=3, z=z)
    if cola:                                                       # la hoja sale de arriba, sigue la curva y cuelga; el pico va doblado hacia adentro
        A = [(r + 0.0006) * np.array([math.sin(a), math.cos(a)]) for a in np.linspace(math.radians(18), math.radians(88), 5)] + [np.array([r + 0.0012, -0.022]), np.array([r + 0.0042, -0.050])]
        P = [(x, y, z) for y, z in A for x in (-L / 2, 0, L / 2)]; k = len(P); y, z = A[-1]; P += [(0, y + 0.0030, z - 0.034), (0, y + 0.0045, z - 0.010), (-L / 2 + 0.002, y + 0.0016, z + 0.0004), (L / 2 - 0.002, y + 0.0016, z + 0.0004)]
        T = [t for i in range(len(A) - 1) for j in range(2) for t in ((3 * i + j, 3 * i + 3 + j, 3 * i + 4 + j), (3 * i + j, 3 * i + 4 + j, 3 * i + 1 + j))]
        o.malla(P[:k + 1], T + [(k - 3, k, k - 2), (k - 2, k, k - 1)], "papel", "#fdfcf8", 180); o.malla([P[k], P[k + 1], P[k + 2], P[k + 3]], [(0, 1, 2), (0, 3, 1)], "papel", "#efece4", 20)
        if o.fino:
            pespunte(o, [(x, r + 0.0030, -0.030) for x in np.linspace(-L / 2, L / 2, 8)], "#d9d4c8", r=0.0003, paso=0.0030, mat="papel")


@objeto("portarrollo_pie", "Portarrollo de pie con repuestos", "sanitario", medidas=(0.18, 0.19, 0.64), donde="junto al sanitario", max_tris=1300, v=2)
def portarrollo_pie(o):
    o.revolucion([(0, 0.001), (0.082, 0.001), (0.086, 0), (0.0885, 0.0030), (0.0875, 0.0075), (0.081, 0.0115), (0, 0.0145)], "laton", 20, suave=50)
    o.tubo(curva([(-0.066, -0.052, 0.012), (-0.066, -0.052, 0.45), (-0.066, -0.052, 0.60), (-0.050, -0.052, 0.63), (0.055, -0.052, 0.63)], 3 if o.fino else 2), 0.0068, "laton", 6)
    with o.en(-0.066, -0.052, 0.0115):
        o.revolucion([(0.0140, 0), (0.0130, 0.0030), (0.0085, 0.0060), (0.0068, 0.0120)], "laton", 12, suave=60)
    with o.en(0.055, -0.052, 0.63, ry=90):
        o.revolucion([(0.0066, -0.002), (0.0098, 0.0005), (0.0105, 0.0055), (0.0080, 0.0095), (0, 0.0105)], "laton", 9, suave=60)
    with o.en(0.006, -0.052, 0.628 - 0.0125):
        _papel(o)
    o.tubo([(0, 0.015, 0.012), (0, 0.015, 0.232)], 0.0055, "laton", 6)
    with o.en(0, 0.015, 0.232):
        o.esfera(0.0085, "laton", 7, 5)
    for k in range(2):
        with o.en(0.0, 0.015 + 0.0015 * k, 0.0145 + k * 0.1022):
            o.revolucion([(0.0195, 0.099), (0.0195, 0.0008)], "papel", 10, "#c9b08a"); o.revolucion([(0.0530, 0), (0.0545, 0.0025), (0.0545, 0.0985), (0.0530, 0.1010), (0.0195, 0.1000)], "papel", 14, "#fbfaf6", suave=50)


@objeto("escobilla_bano", "Escobilla en su vaso", "sanitario", medidas=(0.108, 0.108, 0.40), donde="junto al sanitario", max_tris=460, v=2)
def escobilla_bano(o):
    o.revolucion(ralo(o, [(0, 0.001), (0.043, 0.001), (0.0465, 0), (0.0500, 0.0035), (0.0520, 0.030), (0.0525, 0.110), (0.0520, 0.1360), (0.0505, 0.1385), (0.0485, 0.1385), (0.0470, 0.1360), (0.0470, 0.120)], 1, 2, 4, 6, 8), "loza", 17, "#e9e1d0", suave=50)
    o.revolucion([(0.0465, 0.1330), (0.0465, 0.1400), (0.0400, 0.1435), (0.0140, 0.1465), (0.0095, 0.1500), (0.0070, 0.1580), (0.0062, 0.1750), (0.0062, 0.3300), (0.0072, 0.3345), (0.0092, 0.3400), (0.0098, 0.3700), (0.0100, 0.3870), (0.0082, 0.3945), (0, 0.3970)], "loza", 11, "#c9a24a", suave=50)
    if o.fino:
        for z in (0.3420, 0.3445):                                 # anillos del mango
            anillo(o, 0.0094, 0.0005, "loza", "#8a6a34", n=16, lados=3, z=z)


@objeto("bote_pedal", "Bote de baño de latón", "sanitario", medidas=(0.21, 0.245, 0.292), donde="junto al sanitario o lavabo", max_tris=720, v=3)
def bote_pedal(o):
    o.revolucion([(0.0985, 0), (0.1015, 0.0020), (0.1015, 0.0150), (0.0995, 0.0165)], "laton", 21, suave=45); o.revolucion([(0.0995, 0.0165), (0.1010, 0.0180), (0.1010, 0.2400), (0.0990, 0.2430)], "satinado", 21, "#e9e1d0", suave=45)
    with o.en(0, 0, 0.243):
        o.revolucion(ralo(o, [(0.0990, 0), (0.1035, 0.0010), (0.1045, 0.0030), (0.1045, 0.0110), (0.1020, 0.0165), (0.0880, 0.0270), (0.0600, 0.0370), (0.0300, 0.0410), (0, 0.0422)], 2, 7), "laton", 21, suave=60)
    with o.en(0, -0.104, 0.232):                                   # bisagra atrás
        losa(o, 0.040, 0.010, 0.022, "laton", re=0.003, canto=0.0015, n=1)
    with o.en(0, 0.112, 0.0055, rx=6):                             # pedal que sale de su ranura
        losa(o, 0.052, 0.040, 0.0055, "laton", re=0.012, canto=0.0018, n=2)
        if o.fino:
            for i in range(4):
                with o.en(0, 0.002 + i * 0.0038, 0.0054):
                    o.caja(0.032, 0.0012, 0.0007, "laton")
    if o.fino:                                                     # la bolsa asoma bajo la tapa; sello de latón al frente y la unión de la lámina atrás
        o.tubo([(0.1012 * math.cos(q), 0.1012 * math.sin(q), 0.2415 - 0.0030 * abs(math.sin(q * 11)) - 0.0015 * math.sin(q * 5)) for q in np.linspace(0, 2 * PI, 91)[:-1]], 0.0013, "papel", 3, "#fbfaf6", cerrado=True)
        with o.en(0, 0.1008, 0.170, rx=-90):
            o.revolucion([(0.0130, 0), (0.0126, 0.0011), (0.0112, 0.0008), (0, 0.0009)], "laton", 24, suave=40); o.malla([(-0.0066, 0.0040, 0.0013), (-0.0015, -0.0052, 0.0013), (0.0015, -0.0052, 0.0013), (0.0066, 0.0040, 0.0013)], [(0, 1, 2), (0, 2, 3)], "satinado", "#6a4c22", 180)
        o.tubo([(0, -0.1012, 0.020), (0, -0.1012, 0.228)], 0.0007, "satinado", 3, "#cfc6b4", tapas=False)


@objeto("telefono_bano", "Teléfono de muro del baño", "sanitario", medidas=(0.075, 0.068, 0.215), donde="muro junto al sanitario, a 0.75 m", max_tris=510, v=3)
def telefono_bano(o):
    MA = "#efe9dc"
    with o.en(0, 0.0, 0.1075, rx=-90):                             # base de muro: placa con cantos redondos
        losa(o, 0.072, 0.210, 0.022, "brillo", MA, re=0.018, canto=0.005, n=3)
    hx = -0.0155; cara(o, "telefono", 0.0300, 0.0377, x=0.0190, y=0.0224, z=0.086)      # auricular a un lado y las teclas al otro: así se ven y se alcanzan
    for z in (0.034, 0.181):                                       # cunas
        with o.en(hx, 0.020, z, rx=-90):
            losa(o, 0.036, 0.020, 0.013, "brillo", mezcla(MA, "#000000", 0.05), re=0.008, canto=0.003, n=2)
    A = []
    for z, y, w, h in ((0.007, 0.047, 0.008, 0.006), (0.010, 0.0455, 0.0165, 0.0115), (0.030, 0.0450, 0.0190, 0.0125), (0.052, 0.0475, 0.0170, 0.0105), (0.075, 0.0530, 0.0130, 0.0085), (0.107, 0.0555, 0.0122, 0.0080), (0.140, 0.0530, 0.0130, 0.0085), (0.163, 0.0475, 0.0170, 0.0105), (0.185, 0.0450, 0.0190, 0.0125), (0.205, 0.0455, 0.0165, 0.0115), (0.208, 0.047, 0.008, 0.006)):
        A.append([(hx + w * math.copysign(abs(math.cos(a)) ** 0.75, math.cos(a)), y + h * math.copysign(abs(math.sin(a)) ** 0.75, math.sin(a)), z) for a in np.linspace(0, 2 * PI, 15 if o.fino else 8)[:-1]])
    A = A if o.fino else [A[k] for k in (0, 1, 2, 4, 5, 6, 8, 9, 10)]
    lofta(o, A, "brillo", MA, 75)
    t = np.linspace(0, 1, 90 if o.fino else 22)                    # cordón en espiral, de la bocina a la base
    o.tubo([(hx + 0.034 * q + 0.012 * math.sin(q * PI) + 0.0042 * math.cos(q * (62 if o.fino else 22)), 0.040 - 0.026 * q + 0.0042 * math.sin(q * (62 if o.fino else 22)), 0.013) for q in t], 0.0013, "brillo", 3, "#d8cfba", tapas=False)


@objeto("revistero_fibra", "Revistero de fibra", "sanitario", medidas=(0.35, 0.197, 0.289), donde="junto al sanitario, tina o sillón", max_tris=900, v=2)
def revistero_fibra(o):
    """Canasta en forma de barca: fondo angosto, boca ancha más alta en las puntas, trenza en la orilla y asas de cuero."""
    n = 28 if o.fino else 18; A, B = [], []
    for z, w, d in ((0.0, 0.140, 0.048), (0.006, 0.150, 0.056), (0.060, 0.158, 0.068), (0.140, 0.166, 0.082), (0.205, 0.171, 0.093)):
        aro = [(w * math.copysign(abs(math.cos(a)) ** 0.42, math.cos(a)), d * math.copysign(abs(math.sin(a)) ** 0.42, math.sin(a)), z * (1 + 0.20 * (abs(math.cos(a)) ** 2.2 - 0.25) * (z / 0.205) ** 2)) for a in np.linspace(0, 2 * PI, n + 1)[:-1]]
        A.append(aro); B.append([(x * 0.965, y * 0.93, q + (0.008 if z == 0 else 0)) for x, y, q in aro])
    lofta(o, A, "mimbre", TEJIDO, 60, tapas=(True, False)); lofta(o, B[::-1], "mimbre", mezcla(TEJIDO, "#5a4020", 0.28), 60, tapas=(False, True))
    b = [(x * 0.985, y * 0.968, z + 0.001) for x, y, z in A[-1]]; o.tubo(b, 0.0066, "mimbre", 6, mezcla(TEJIDO, "#7a5a30", 0.18), cerrado=True)
    for s in (-1, 1):
        o.tubo(curva([(s * 0.170, -0.034, 0.205), (s * 0.176, -0.030, 0.240), (s * 0.170, 0, 0.262), (s * 0.176, 0.030, 0.240), (s * 0.170, 0.034, 0.205)], 2), 0.0062, "cuero", 5, CUERO, aplasta=0.5)
    for i, k in enumerate("abc"):
        with o.en(-0.022 + 0.022 * i, 0.034 - i * 0.034, 0.012, rx=-7 + 5 * i, ry=(1.5, -1.0, 2.0)[i]):
            o.caja(0.205, 0.0045, 0.273, "papel", "#f3efe6"); cara(o, "revista_" + k, 0.203, 0.271, y=0.0026, z=0.001)
            with o.en(-0.1032, 0, 0.0005):
                o.caja(0.0014, 0.0056, 0.272, "papel", ("#1f7f86", "#d8573a", "#c9a24a")[i])


@objeto("bascula", "Báscula de vidrio", "sanitario", medidas=(0.30, 0.30, 0.028), donde="piso del baño", max_tris=820, v=3)
def bascula(o):
    for sx in (-1, 1):
        for sy in (-1, 1):
            with o.en(sx * 0.112, sy * 0.112, 0):
                o.revolucion([(0, 0.0006), (0.016, 0.0006), (0.0195, 0.0020), (0.0200, 0.0160)], "satinado", 12, "#3a3d40")
    with o.en(0, 0, 0.0085):
        o.extrusion(rect_redondo(0.205, 0.205, 0.03, 3), 0.009, "satinado", "#aeb4b8", fondo=True)
    with o.en(0, 0, 0.0170):
        losa(o, 0.30, 0.30, 0.0092, "satinado", "#f3f2ec", re=0.032, canto=0.0022, n=5, nc=2)
    with o.en(0, 0.100, 0.0261):
        o.extrusion(rect_redondo(0.090, 0.040, 0.008, 3), 0.0005, "vidrio_oscuro")
        for i, x in enumerate((-0.021, 0.000, 0.024)):             # en ceros, lista para subirse
            hoja(o, "n0", 0.0195, 0.0270, z=0.0007, x=x, rz=180)
        with o.en(-0.0118 + 0.0240, -0.0098 + 0.0196, 0.0006):
            o.caja(0.0022, 0.0022, 0.0002, "satinado", "#e6c98c")
    for s in (-1, 1):                                              # pisadas de acero con filos finos
        for k, a in enumerate((0.062, 0.050) if o.fino else (0.060,)):
            with o.en(s * 0.075, -0.022, 0.0261 + 0.0003 * k):
                o.extrusion(rect_redondo(a, 0.150 - 0.012 * k, a * 0.48, 5), 0.0004, "acero_cepillado")


@objeto("gancho_doble", "Gancho doble de latón", "sanitario", medidas=(0.079, 0.073, 0.054), donde="muro del baño, a 1.75 m", max_tris=640, v=4)
def gancho_doble(o):
    with o.en(0, 0, 0.055 - 0.018, rx=-90):
        o.revolucion([(0.0240, 0), (0.0246, 0.0018), (0.0236, 0.0044), (0.0185, 0.0062), (0.0120, 0.0076), (0.0078, 0.0110), (0, 0.0118)], "laton", 18, suave=60)
    for s in (-1, 1):
        o.tubo(curva([(0, 0.006, 0.038), (s * 0.008, 0.024, 0.026), (s * 0.018, 0.042, 0.013), (s * 0.028, 0.056, 0.014), (s * 0.0325, 0.062, 0.030), (s * 0.0335, 0.064, 0.050)], 5 if o.fino else 2), 0.0046, "laton", 7, tapas=False)
        with o.en(s * 0.0335, 0.0642, 0.046):
            o.esfera(0.0078, "laton", 8, 5)
        if o.fino:                                                 # tornillos de la placa, con su ranura, y el anillo donde nace cada brazo
            with o.en(s * 0.0172, 0.0060, 0.037, rx=-90, rz=0):
                o.revolucion([(0.0030, 0), (0.0026, 0.0010), (0, 0.0013)], "laton", 10); o.caja(0.0042, 0.0006, 0.0014, "mate", "#5e431c")
