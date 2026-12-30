# RLR · Isla La Encantada — Ricardo López Reyero
# Familia HABITACIÓN, sección terraza: lo que se queda afuera viendo al mar. Las telas salen del taller (telas.py).
import math

import numpy as np

from familias.habitacion import CUERO, TEJIDO, frasco, suela
from familias.habitacion_closet import horma
from familias.mesa import _llama
from lib import PI, circulo, curva, mezcla, objeto, rect_redondo
from telas import _malla_rejilla, anillo, bordado, doblada, enrollada, grava, lofta, losa, pespunte, ralo, redondo

_RLR = "Ricardo López Reyero"


def _velon(o, r, alto, c="#f3ead6"):
    """Cirio que ya se prendió: orilla redonda, cera hundida y más clara junto a la mecha, y un escurrido."""
    o.revolucion([(r, 0), (r, alto - r * 0.10), (r * 0.94, alto), (r * 0.82, alto - 0.002), (r * 0.40, alto - r * 0.16), (0, alto - r * 0.18)], "cera", 11, [c, c, c, mezcla(c, "#ffe9b8", 0.5), "#f0d79a", "#e8c680"], suave=70)
    if o.fino:
        for a, l in ((0.7, 0.45), (2.9, 0.28), (4.4, 0.36)):
            o.tubo([(r * 0.95 * math.cos(a), r * 0.95 * math.sin(a), alto - 0.001), (r * math.cos(a), r * math.sin(a), alto - r * 0.3), (r * math.cos(a), r * math.sin(a), alto * (1 - l))], [r * 0.06, r * 0.08, r * 0.12], "cera", 5, c)
    with o.en(0, 0, alto - r * 0.18):
        o.tubo([(0, 0, 0), (0.0002, 0, 0.006), (0.0012, 0, 0.0095)], 0.0009, "mate", 4, "#1c1c1c"); _llama(o, 0.0075)


@objeto("linterna_teca", "Linterna de teca con vela", "terraza", medidas=(0.22, 0.22, 0.44), donde="piso de la terraza", max_tris=670, v=3)
def linterna_teca(o):
    """Farol de carpintero: marco machihembrado, vidrios metidos en su ranura, techo a cuatro aguas con chimenea y asa de latón."""
    C4 = lambda w, z, r=0.004: [(x, y, z) for x, y in rect_redondo(w, w, r if o.fino else 0, 1)]
    lofta(o, [C4(0.205, 0.0), C4(0.220, 0.003), C4(0.220, 0.017), C4(0.196, 0.024)], "madera_obj", "teca", 25)
    lofta(o, [C4(0.196, 0.327), C4(0.220, 0.333), C4(0.220, 0.345), C4(0.120, 0.372), C4(0.112, 0.374), C4(0.112, 0.384), C4(0.128, 0.386), C4(0.128, 0.392), C4(0.118, 0.395)], "madera_obj", "teca", 25)
    for sx in (-1, 1):
        for sy in (-1, 1):
            with o.en(sx * 0.0890, sy * 0.0890, 0.022):
                o.caja(0.0190, 0.0190, 0.308, "madera_obj", mezcla("teca", "#5a3414", 0.12 * (sx * sy > 0)), r=0.0025 if o.fino else 0)
    for a in range(4):
        with o.en(rz=a * 90):
            with o.en(0, 0.0890, 0.024):
                o.caja(0.160, 0.0028, 0.304, "cristal")
            for z in (0.022, 0.316):                               # travesaños
                with o.en(0, 0.0890, z):
                    o.caja(0.160, 0.0150, 0.014, "madera_obj", mezcla("teca", "#5a3414", 0.10))
    with o.en(0.0890, 0.0995, 0.170):                              # puertita: perilla y bisagras
        o.esfera(0.0052, "laton", 5, 3)
    for z in (0.075, 0.275):
        o.tubo([(-0.0890, 0.0995, z - 0.012), (-0.0890, 0.0995, z + 0.012)], 0.0028, "laton", 3)
    with o.en(0, 0, 0.0235):
        o.revolucion([(0.050, 0), (0.0520, 0.0012), (0.0510, 0.0040), (0.0420, 0.0030), (0, 0.0030)], "laton", 12, suave=50)
        with o.en(0, 0, 0.0030):
            _velon(o, 0.036, 0.130)
    o.tubo(curva([(-0.056, 0, 0.379), (-0.066, 0, 0.392), (-0.052, 0, 0.422), (0, 0, 0.4365), (0.052, 0, 0.422), (0.066, 0, 0.392), (0.056, 0, 0.379)], 4 if o.fino else 2), 0.0034, "laton", 6 if o.fino else 4, suave=80)


@objeto("cenicero_piedra", "Cenicero de piedra", "terraza", medidas=(0.13, 0.13, 0.04), donde="mesita de la terraza", max_tris=460, v=3)
def cenicero_piedra(o):
    """Tallado de un bloque, con tres muescas en el labio."""
    n = 60 if o.fino else 24; pf = [(0, 0.0006), (0.0520, 0), (0.0590, 0.0035), (0.0645, 0.0180), (0.0650, 0.0330), (0.0620, 0.0392), (0.0560, 0.0398), (0.0500, 0.0370), (0.0440, 0.0160), (0.0360, 0.0115), (0, 0.0105)]; P = []
    for r, z in pf:
        for i in range(n + 1):
            a = 2 * PI * i / n; q = min(abs((a - k * 2 * PI / 3 + PI) % (2 * PI) - PI) for k in range(3)); P.append((r * math.cos(a), r * math.sin(a), z - (0.0085 * math.exp(-(q / 0.125) ** 2) if z > 0.034 else 0)))
    P = np.array(P); T = _malla_rejilla(len(pf), n + 1); T = T if np.cross(P[T[n * 14, 1]] - P[T[n * 14, 0]], P[T[n * 14, 2]] - P[T[n * 14, 0]])[2] > 0 else T[:, [0, 2, 1]]
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.array(pf), axis=0).T))]); UV = [(0.405 * i / n, s) for s in L for i in range(n + 1)]      # la veta de la piedra le da la vuelta, sin costura
    a = P[T]; T = T[np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1) > 1e-12]
    o.malla(P, T, "piedra_obj", "#cfc6b4", 55, UV)


@objeto("binoculares", "Binoculares", "terraza", medidas=(0.14, 0.155, 0.06), donde="mesita de la terraza", max_tris=1510, v=3)
def binoculares(o):
    """De prismas, como los de barco: dos cañones forrados de piel, puente con rueda de enfoque, lentes con su brillo y correa."""
    for s in (-1, 1):
        with o.en(s * 0.0400, 0.0, 0.0295, rx=-90):
            o.revolucion([(0.0190, -0.004), (0.0255, 0.010), (0.0278, 0.030), (0.0285, 0.0600), (0.0295, 0.0640), (0.0295, 0.0740), (0.0280, 0.0770), (0.0262, 0.0765), (0.0255, 0.0660)], "cuero", 17 if not o.fino else 14, ["#23282a"] * 4 + ["#15181a"] * 5, suave=50); o.revolucion(ralo(o, [(0.0258, 0.0670), (0.0150, 0.0700), (0, 0.0712)], 1), "vidrio_oscuro", 17 if not o.fino else 14, suave=180)
        lofta(o, [[(s * 0.0330 + x * s, y - 0.020, z + 0.0290) for x, z in rect_redondo(w, h, 0.012, 4 if o.fino else 1)] for y, w, h in ((-0.026, 0.040, 0.040), (-0.022, 0.050, 0.047), (0.016, 0.050, 0.047), (0.021, 0.042, 0.042))], "cuero", "#23282a", 50)        # caja del prisma
        with o.en(s * 0.0290, -0.0420, 0.0295, rx=90):             # ocular con su aro de hule
            o.revolucion([(0.0145, 0), (0.0145, 0.0120), (0.0160, 0.0130)], "laton", 11, suave=40); o.revolucion([(0.0160, 0.0130), (0.0178, 0.0160), (0.0180, 0.0310), (0.0160, 0.0350), (0.0125, 0.0345), (0.0112, 0.0290)], "mate", 11, "#17191a", suave=50); o.revolucion([(0.0115, 0.0295), (0, 0.0310)], "vidrio_oscuro", 12)
    with o.en(0, -0.036, 0.0310, rx=-90):                          # eje y rueda de enfoque
        o.revolucion([(0, -0.004), (0.0055, -0.003), (0.0055, 0.0040), (0.0105, 0.0050), (0.0110, 0.0060), (0.0110, 0.0170), (0.0105, 0.0180), (0.0060, 0.0190), (0.0060, 0.0400), (0.0045, 0.0420), (0, 0.0425)], "laton", 11, suave=40)
        if o.fino:
            for i in range(24):
                with o.en(0.0110 * math.cos(i * PI / 12), 0.0110 * math.sin(i * PI / 12), 0.0062, rz=i * 15):
                    o.caja(0.0009, 0.0014, 0.0106, "laton")
    for y in (-0.030, -0.004):
        with o.en(0, y, 0.0245):
            o.caja(0.030, 0.0075, 0.0090, "laton", r=0.002)
    o.tubo(curva([(-0.0600, -0.020, 0.036), (-0.0665, -0.020, 0.020), (-0.0660, 0.010, 0.0030), (-0.030, 0.0350, 0.0026), (0.010, 0.0350, 0.0026), (0.0600, 0.0150, 0.0030), (0.0670, -0.012, 0.018), (0.0600, -0.020, 0.036)], 3 if o.fino else 2), 0.0032, "cuero", 5, CUERO, aplasta=0.5)


@objeto("bloqueador_sol", "Protector solar «Sol amable»", "terraza", donde="mesita de la terraza, bolsa de playa", max_tris=250, v=3)
def bloqueador_sol(o):
    frasco(o, 0.024, 0.13, "et_bloqueador", "#f3b64a", tapa="rosca", c_tapa="#f7f2e6")


@objeto("repelente", "Loción de citronela", "terraza", donde="terraza, recibidor", max_tris=250, v=3)
def repelente(o):
    frasco(o, 0.019, 0.105, "et_repelente", "#a9c49a", tapa="rosca", c_tapa="#f7f2e6")


def _suela_viva(o, s, w, l, c, c2, z=0.0165):
    """Suela en capas con la plantilla hundida donde pisa el pie."""
    ns = 5 if o.fino else 2; o.extrusion(suela(w, l, s, ns), 0.0085, "mate", c2, bisel=0.0015 * o.fino, fondo=True)
    with o.en(0, 0, 0.0080):
        o.extrusion(suela(w * 0.985, l * 0.99, s, ns), z - 0.0080, "mate", c, bisel=0.0030)
    if o.fino:                                                     # surcos de la suela
        b = suela(w * 1.004, l * 1.002, s, ns); o.tubo([(x, y, 0.0082) for x, y in b], 0.0008, "mate", 3, mezcla(c2, "#000000", 0.35), cerrado=True)


def _banda(o, h, y0, y1, ancho, alto, mat, c, nu, z0=0.012, cruza=0.0, hilo=None):
    """Tira que abraza el empeine de lado a lado entre y0 (lado −) y y1 (lado +), con grueso y orillas."""
    def f(u, v, k=0.0):
        a = PI * u; yc = y0 + (y1 - y0) * u; y = yc + (v - 0.5) * ancho * (1 + 0.15 * math.sin(a)); x0, x1 = h(max(min(y, 0.13), -0.13)); m, d = (x0 + x1) / 2, (x1 - x0) / 2 + 0.0015
        return (m - (d + k) * math.cos(a) * (1 if abs(math.cos(a)) > 0.02 else 0.98), y, z0 + (alto + k) * math.sin(a) ** 0.62 * (1 - 0.18 * (y - y0) / 0.1 * 0.3) + 0.0015 * math.sin(PI * v))
    o.rejilla(lambda u, v: f(u, v, 0.0014), nu, 3 if o.fino else 2, mat, c); o.rejilla(lambda u, v: f(u, v, -0.0008), nu, 1, mat, mezcla(c, "#e8c9a0", 0.25), voltea=True)
    for v in (0.0, 1.0):
        o.tubo([f(i / nu, v, 0.0003) for i in range(nu + 1)], 0.0014, mat, 4 if o.fino else 2, mezcla(c, "#000000", 0.15))
        if hilo:
            pespunte(o, [np.array(f(i / 20, 0.12 + 0.76 * v, 0.0020)) for i in range(21)], hilo, r=0.0005, paso=0.0048, mat=mat)


@objeto("sandalias_cuero", "Sandalias de cuero", "terraza", medidas=(0.26, 0.31, 0.066), donde="terraza, junto a la puerta", max_tris=1100, v=3)
def sandalias_cuero(o):
    """De dos tiras cruzadas de piel cosida sobre plantilla de cuero."""
    for s in (-1, 1):
        with o.en(s * 0.066, 0.012 * s, 0, rz=-s * 7):
            w, l = 0.100, 0.275; _suela_viva(o, s, w, l, "#c9a06a", "#4a2c18"); h = horma(w, l, s); nu = 18 if o.fino else 8
            _banda(o, h, 0.078, 0.022, 0.040, 0.048, "cuero", "#7a4826", nu, hilo="#e6cf9a"); _banda(o, h, 0.020, 0.074, 0.040, 0.0525, "cuero", "#6a4024", nu, hilo="#e6cf9a")
            if o.fino:
                b = suela(w * 0.93, l * 0.945, s, 4); pespunte(o, [(x, y, 0.0168) for x, y in [*b, b[0]]], "#8a5f34", r=0.0005, paso=0.006, mat="mate")


@objeto("sandalias_mar", "Sandalias de playa", "terraza", medidas=(0.26, 0.31, 0.050), donde="terraza, junto a la puerta", max_tris=1060, v=3)
def sandalias_mar(o):
    """De hule, de pata de gallo: el botón, las dos ramas que se ensanchan y la plantilla con su franja."""
    for s in (-1, 1):
        with o.en(s * 0.066, 0.012 * s, 0, rz=-s * 7):
            _suela_viva(o, s, 0.100, 0.275, "#24506a", "#f3e6cc"); h = horma(0.100, 0.275, s); x0, x1 = h(-0.022); xm = 0.006 * s; top = (xm, 0.066, 0.0345)
            o.tubo([(xm, 0.0760, 0.0155), (xm, 0.0745, 0.0260), top], [0.0036, 0.0034, 0.0058], "satinado", 6, "#f3e6cc")
            with o.en(xm, 0.0760, 0.0163):
                o.revolucion([(0.0065, 0), (0.0052, 0.0012), (0.0036, 0.0016)], "satinado", 9, "#f3e6cc")
            for x in (x0 + 0.004, x1 - 0.004):
                p = curva([top, ((xm * 1.4 + x) / 2.4, 0.040, 0.0440), (xm * 0.3 + x * 0.7, 0.014, 0.0440), (x, -0.010, 0.0310), (x, -0.024, 0.0140)], 2); n = len(p); o.tubo(p, [0.0050 + 0.0042 * math.sin(PI * min(1, 0.15 + 0.7 * i / (n - 1))) for i in range(n)], "satinado", 6, "#f3e6cc", aplasta=0.42)


def _cenida(Q, n):
    """Contorno de una cinta apretada alrededor de los puntos Q (su envolvente), repartido en n pasos iguales."""
    Q = sorted({(round(y, 6), round(z, 6)) for y, z in Q}); gira = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); H = []
    for fila in (Q, Q[::-1]):
        h = []
        for p in fila:
            while len(h) > 1 and gira(h[-2], h[-1], p) <= 0:
                h.pop()
            h.append(p)
        H += h[:-1]
    H = np.array(H + H[:1]); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(H, axis=0).T))]); t = np.linspace(0, s[-1], n + 1)[:-1]
    return list(zip(np.interp(t, s, H[:, 0]), np.interp(t, s, H[:, 1])))


@objeto("toalla_playa_rollo", "Toalla de playa enrollada", "terraza", medidas=(0.42, 0.120, 0.145), donde="diván, camastro, cesto de la alberca", max_tris=1000, v=3)
def toalla_playa_rollo(o):
    enrollada(o, 0.0725, 0.408, "rizo", "#f6f1e6", 3.0, nx=4 if o.fino else 3, sem=5, seg=11, listas=[(0.215, 0.250, "#1f7f86"), (0.265, 0.275, "#1f7f86"), (0.290, 0.300, "#1f7f86")])
    for x in (-0.085, 0.085):                                      # cinta que la detiene
        g = 0.0725 / 3.55; Q = [((0.0725 - g * q / (2 * PI) + 0.0008) * math.cos(-q - 0.489), 0.0725 + (0.0725 - g * q / (2 * PI) + 0.0008) * math.sin(-q - 0.489)) for q in np.linspace(0, 2 * PI, 40)]      # va ceñida a la espiral y salta el escalón de la orilla
        Q = _cenida(Q, 30 if o.fino else 15); B = ((-0.007, -0.0010), (-0.006, 0.0006), (0.006, 0.0006), (0.007, -0.0010)) if o.fino else ((-0.007, 0.0004), (0.007, 0.0004)); m = len(Q)
        k = 1 + 0.012 * math.sin(x * 34 + 5) - 0.035 * abs(x / 0.204) ** 4; P = np.array([(x + dx, k * (y + s * y / 0.0725), k * (z + s * (z - 0.0725) / 0.0725)) for dx, s in B for y, z in Q]); P[:, 2] -= min(0.0, P[:, 2].min()); T = _malla_rejilla(len(B), m, True); q_ = P[T[0]]
        T = T if np.cross(q_[1] - q_[0], q_[2] - q_[0]) @ (q_[0] - [x, 0, 0.0725]) > 0 else T[:, [0, 2, 1]]; o.malla(P, T, "rizo", "#c9a87a", 50)


@objeto("toalla_playa_doblada", "Toallas de playa dobladas", "terraza", medidas=(0.40, 0.30, 0.17), donde="diván, cesto, baño de la suite", max_tris=1300, v=3)
def toalla_playa_doblada(o):
    z = 0.0
    for i, (c, cb) in enumerate((("#f6f1e6", "#2f8f94"), ("#2f8f94", "#f6f1e6"), ("#f6f1e6", "#c9764a"))):
        g = (0.057, 0.056, 0.054)[i]
        with o.en(0.004 * math.sin(i * 3), 0.003 * math.sin(i * 2.1), z, rz=math.sin(i * 2) * 1.8):
            doblada(o, 0.394 - 0.004 * i, 0.292, g, "rizo", c, 4, nx=4 if o.fino else 1, cenefa=(cb, 0.018), sem=i * 2 + 1, arruga=0.0022, vence=0.003 + 0.002 * i)
        z += g - 0.0010


@objeto("cesto_toallas", "Cesto con toallas de alberca", "terraza", medidas=(0.50, 0.50, 0.56), donde="junto a la alberca de la suite", max_tris=3300, v=3)
def cesto_toallas(o):
    """Canasto de fibra con su panza y su boca trenzada, y las toallas enrolladas de pie, cada una a su altura."""
    n = 24; c2 = mezcla(TEJIDO, "#6a4a24", 0.35)
    redondo(o, [(0, 0.001), (0.185, 0), (0.197, 0.006), (0.208, 0.040), (0.226, 0.150), (0.234, 0.260), (0.2300, 0.3640)], "mimbre", n, [c2, c2, c2, TEJIDO, TEJIDO, TEJIDO, TEJIDO], trama=0.12, suave=70); redondo(o, [(0.2230, 0.3660), (0.222, 0.250), (0.198, 0.050), (0, 0.045)], "mimbre", n, mezcla(TEJIDO, "#3a2410", 0.45), trama=0.12, suave=70)
    m = 156 if o.fino else 52
    for f in (0, PI):                                              # orilla trenzada
        o.tubo([((0.2265 + 0.0065 * math.cos(q * 26 + f)) * math.cos(q), (0.2265 + 0.0065 * math.cos(q * 26 + f)) * math.sin(q), 0.3690 + 0.0060 * math.sin(q * 26 + f)) for q in np.linspace(0, 2 * PI, m + 1)[:-1]], 0.0075, "mimbre", 3, (TEJIDO, c2)[f > 0], cerrado=True)
    for s in (-1, 1):
        o.tubo(curva([(s * 0.2320, -0.058, 0.285), (s * 0.2400, -0.056, 0.350), (s * 0.2430, -0.030, 0.408), (s * 0.2430, 0.030, 0.408), (s * 0.2400, 0.056, 0.350), (s * 0.2320, 0.058, 0.285)], 2), 0.0085, "cuero", 5, CUERO, aplasta=0.6)
        for y in (-0.058, 0.058):
            with o.en(s * 0.2370, y, 0.300, ry=90 * s):
                o.revolucion([(0.0060, 0), (0.0050, 0.0028), (0, 0.0034)], "laton", 7)
    for i, (x, y, inc, gz, dz) in enumerate(((-0.094, 0.082, 7, 20, 0.02), (0.088, 0.090, 9, 130, 0.0), (0.004, -0.096, 7, 262, 0.012), (0.112, -0.052, 10, 320, -0.016), (-0.112, -0.056, 9, 220, -0.006), (0.0, 0.002, 2, 80, 0.026))):
        c, l = (("#f6f1e6", "#2f8f94"), ("#2f8f94", "#f6f1e6"), ("#f1dfc4", "#c9764a"))[i % 3]
        with o.en(x, y, 0.125 + dz, rz=gz, rx=inc):
            with o.en(0.062, 0, 0.200, ry=-90):
                enrollada(o, 0.062, 0.400, "rizo", c, 2.5 if o.fino else 2.0, nx=1, sem=i * 2, seg=6, listas=[(0.030, 0.050, l), (0.060, 0.068, l)])


@objeto("tendedero_teca", "Barra de teca con ganchos para trajes de baño", "terraza", medidas=(0.90, 0.075, 0.08), donde="costado de la terraza, a 1.45 m", max_tris=720, v=2)
def tendedero_teca(o):
    with o.en(0, 0, 0.060, rx=-90):
        losa(o, 0.90, 0.080, 0.0240, "madera_obj", "teca", re=0.014, canto=0.0050, n=2)
    for i in range(5):
        with o.en(-0.36 + i * 0.18, 0.0220, 0.055, rx=-78):        # perilla torneada
            o.revolucion([(0.0120, 0), (0.0116, 0.0032), (0.0082, 0.0055), (0.0086, 0.0350), (0.0146, 0.0425), (0.0135, 0.0505), (0, 0.0535)], "madera_obj", 8, mezcla("teca", "#6a3f1a", 0.22), suave=60)
    for x in (-0.425, 0.425):
        with o.en(x, 0.0238, 0.060, rx=-90):
            o.revolucion([(0.0060, 0), (0.0050, 0.0018), (0, 0.0026)], "laton", 8)
    if o.fino:
        for i in range(5):                                         # gargantas torneadas de cada perilla
            with o.en(-0.36 + i * 0.18, 0.0220, 0.055, rx=-78):
                for z in (0.0090, 0.0118, 0.0330):
                    anillo(o, 0.0086, 0.0007, "madera_obj", "#6a4020", n=12, lados=4, z=z)


def _piel(o, f, m, n, mat, c, cierra=True, voltea=False):
    """Malla de m × n renglones y columnas a partir de f(i, j) → punto, con la normal hacia afuera de su eje vertical."""
    P = np.array([f(i, j) for i in range(m) for j in range(n)]); T = _malla_rejilla(m, n, cierra); q = P[T]; ej = P.mean(0) * [1, 1, 0]
    nn = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); fuera = (nn[:, :2] * (q.mean(1) - ej)[:, :2]).sum() > 0
    o.malla(P, T if fuera != voltea else T[:, [0, 2, 1]], mat, np.array(c) if isinstance(c, list) else c, 80); return P


@objeto("traje_bano_coral", "Traje de baño coral", "terraza", donde="colgado en la terraza", max_tris=1340, v=3)
def traje_bano_coral(o):
    """De una pieza, colgado de sus tirantes: escote redondo, pierna alta, cintura entallada y fruncido al frente."""
    n, m = (76, 20) if o.fino else (32, 9); W = lambda z: 0.128 - 0.030 * math.exp(-((z + 0.385) / 0.085) ** 2) + 0.010 * math.exp(-((z + 0.52) / 0.07) ** 2)

    def orillas(a):
        q = abs(math.cos(a)); frente = math.sin(a) > 0; pico, hondo, qs = (-0.184, 0.074, 0.64) if frente else (-0.207, 0.105, 0.64)      # escote en U y sisa en curva, que nacen del tirante
        arriba = pico - (hondo * (1 - (q / qs) ** 2.4) if q < qs else (0.046 if frente else 0.023) * math.sin(PI / 2 * (q - qs) / (1 - qs)))
        return arriba, -0.690 + (0.205 if frente else 0.165) * max(0.0, (q - 0.13) / 0.87) ** 0.62

    def f(i, j, sale=0.0):
        a = 2 * PI * j / n; z0, z1 = orillas(a); v = i / (m - 1); z = z0 + (z1 - z0) * v; ca, sa = math.cos(a), math.sin(a); hondo = 0.026 * (1 - 0.75 * max(0.0, (-z - 0.52) / 0.17) ** 1.5) + sale
        fr = 0.0022 * math.sin(z * 150 + 3 * abs(ca)) * math.exp(-((z + 0.40) / 0.10) ** 2) * max(0, sa) + 0.0030 * math.sin(z * 21) * sa
        return ((W(z) + sale) * math.copysign(abs(ca) ** 0.80, ca), 0.026 + hondo * math.copysign(abs(sa) ** 0.75, sa) + fr, z)
    P = _piel(o, f, m, n, "textil", "#dd6a50")
    if o.fino:                                                     # el revés, que se ve por el escote
        _piel(o, lambda i, j: f(i, j, -0.0014), m, n, "textil", mezcla("#dd6a50", "#3a120a", 0.35), voltea=True)
    for r in (P[:n], P[-n:]):                                      # vivo crema en escote y piernas
        o.tubo(r, 0.0030, "textil", 5 if o.fino else 3, "#f6e6cc", cerrado=True)
    for s in (-1, 1):                                              # tirantes: suben del frente, cruzan el gancho y bajan atrás
        x = s * W(-0.19) * 0.66 ** 0.80
        o.tubo(curva([(x, 0.049, -0.186), (s * 0.044, 0.040, -0.085), (s * 0.010, 0.022, 0.002), (s * 0.046, 0.010, -0.090), (x, 0.004, -0.208)], 2), 0.0058, "textil", 5, "#f6e6cc", aplasta=0.45)
        with o.en(s * 0.050, 0.0420, -0.098, rx=90, rz=s * 24):    # hebillita de ajuste
            o.tubo([(px, py, 0) for px, py in rect_redondo(0.0165, 0.0110, 0.002, 1)], 0.0011, "textil", 3, "#b8975a", cerrado=True)


@objeto("short_bano", "Short de baño estampado", "terraza", donde="colgado en la terraza", max_tris=900, v=4)
def short_bano(o):
    """Dos piernas de verdad, pretina fruncida con su cordón, bolsa atrás, bies en la orilla y hojas de palma estampadas."""
    c, c2 = "#2f7f8a", "#f3e6c6"; n, m, nf = (30, 14, 30) if o.fino else (15, 8, 8)

    def pierna(s, z, a, sale=0.0):                                 # contorno en D: arriba las dos comparten la costura de en medio
        v = (-z - 0.030) / 0.380; w = 0.162 + 0.040 * v; tiro = max(0.0, (-z - 0.205) / 0.205); xi = -0.016 + 0.040 * tiro ** 0.7; ca, sa = math.cos(a), math.sin(a)
        x = (xi + w) / 2 + ((w - xi) / 2 + sale) * math.copysign(abs(ca) ** 0.62, ca); g = 0.020 + 0.018 * min(1, v * 1.6) + sale
        return (s * x, 0.030 + g * math.copysign(abs(sa) ** 0.72, sa) + 0.0045 * v * math.sin(x * 62 + s + (sa > 0)) + 0.0018 * math.sin(x * 260) * max(0.0, 1 - v * 7), z - 0.010 * v * abs(ca) * (ca > 0))
    Z = [-0.030, -0.056, -0.0565] + list(np.linspace(-0.075, -0.392, m - 5)) + [-0.3925, -0.410]
    for s in (-1, 1):
        _piel(o, lambda i, j: pierna(s, Z[i], 2 * PI * j / n), m, n, "textil", [mezcla(c, "#0d3a42", 0.30) if i < 2 else (mezcla(c2, c2, 0) if i >= m - 2 else mezcla(c, c, 0)) for i in range(m) for _ in range(n)]); _piel(o, lambda i, j: pierna(s, (Z[-1] + 0.0015, -0.20)[i], 2 * PI * j / nf, -0.0070), 2, nf, "textil", mezcla(c, "#06262b", 0.45), voltea=True)
        g = np.random.default_rng(4 + s); k = 0
        for fr in (1, -1):                                         # hojitas sueltas: pegadas a la tela, cada una con su giro
            for fila in range(5):
                for col in range(3):
                    a0 = fr * PI * (0.26 + 0.24 * col + 0.06 * (fila % 2)); z0 = -0.100 - 0.058 * fila - 0.020 * (col % 2); gi = g.uniform(0, 2 * PI); L = 0.0175 if (fila + col) % 2 == 0 else 0.017; k += 1
                    t0 = math.copysign(abs(math.cos(a0)) ** 0.62, math.cos(a0)); pt = lambda u, v, t0=t0, z0=z0: (lambda t: pierna(s, z0 + v, fr * math.acos(math.copysign(abs(t) ** (1 / 0.62), t)), 0.0012))(max(-0.93, min(0.93, t0 * 0.86 + u / 0.092)))
                    if (fila + col) % 2 == 0:                      # hibisco de cinco pétalos, con su centro y su pistilo
                        cf = c2 if k % 3 else "#f0a25a"
                        for h in range(5):
                            b_ = gi + h * 2 * PI / 5; pe = ((0.30, 0.66), (0.62, 0.62), (1.0, 0.36), (1.06, 0.0), (0.96, -0.38), (0.60, -0.60), (0.30, -0.64)) if o.fino else ((0.80, 0.52), (1.08, 0.0), (0.80, -0.52)) if fr > 0 else ((1.0, 0.50), (1.0, -0.50))
                            q = np.array([pt(0, 0)] + [pt(L * r_ * math.cos(b_ + t_), L * r_ * math.sin(b_ + t_)) for r_, t_ in pe]); T = [(0, i, i + 1) for i in range(1, len(pe))]
                            T = T if np.cross(q[1] - q[0], q[2] - q[0])[1] * fr > 0 else [(x_, z_, y_) for x_, y_, z_ in T]; o.malla(q, T, "textil", mezcla(cf, "#ffffff", 0.10 * (h % 2)), 180)
                        if o.fino:
                            q = np.array([pt(0, 0)] + [pt(L * 0.24 * math.cos(h * PI / 3), L * 0.24 * math.sin(h * PI / 3)) for h in range(6)]) + [0, fr * 0.0005, 0]; T = [(0, 1 + h, 1 + (h + 1) % 6) for h in range(6)]
                            T = T if np.cross(q[1] - q[0], q[2] - q[0])[1] * fr > 0 else [(x_, z_, y_) for x_, y_, z_ in T]; o.malla(q, T, "textil", "#c9542f", 180)
                        continue
                    for d in (-0.75, 0, 0.75) if o.fino else (0,):
                        ca, sa = math.cos(gi + d), math.sin(gi + d); hj = [(0, 0), (0.42, 0.21), (1, 0), (0.42, -0.21)]; LL = L * (1 if d == 0 else 0.8); an = 1.5 if not o.fino else 1.0
                        Q = [pt((u * ca - v * an * sa) * LL, (u * sa + v * an * ca) * LL) for u, v in hj]; q = np.array(Q); T = [(0, 1, 2), (0, 2, 3)]
                        T = T if np.cross(q[1] - q[0], q[2] - q[0])[1] * fr > 0 else [(0, 2, 1), (0, 3, 2)]; o.malla(q, T, "textil", "#7fc0b0", 180)
    for s, l in ((-1, 0.115), (1, 0.092)):                         # cordón
        o.tubo(curva([(s * 0.004, 0.0525, -0.046), (s * 0.012, 0.0570, -0.060), (s * (0.018 + 0.006 * (s < 0)), 0.0660, -0.046 - l * 0.6), (s * 0.014, 0.0680, -0.046 - l)], 2), 0.0019, "textil", 4, "#f6f1e6")
    o.tubo([(-0.105, 0.0300, -0.034), (-0.030, 0.0140, -0.004), (0, 0.0100, 0.003), (0.030, 0.0140, -0.004), (0.105, 0.0300, -0.034)], 0.0022, "textil", 4, c2)


@objeto("toalla_colgada_rayas", "Toalla de playa colgada", "terraza", donde="colgada en la terraza o la baranda", max_tris=1510, v=3)
def toalla_colgada_rayas(o):
    """Colgada de un gancho por la mitad: del gancho nacen los pliegues, que se abren al bajar; las orillas caen en picos."""
    n = 72 if o.fino else 22; R = [(0.060, 0.150), (0.190, 0.225), (0.330, 0.420), (0.465, 0.500), (0.610, 0.700), (0.750, 0.785)]; e = 0.0008
    Z = sorted({-0.012, 0.0, 0.022, *((0.21, 0.29, 0.37, 0.47, 0.55, 0.62, 0.725, 0.842) if o.fino else ()), 0.855, *[q + d for r in R for q in r for d in (-e, e)]})

    def f(i, j):
        z = Z[i]; v = max(0.0, z) / 0.855; a = 2 * PI * j / n; w = 0.020 + 0.128 * min(1.0, v * 2.2) ** 0.62; g = 0.016 + 0.036 * min(1.0, v * 2.6); pl = 1 + (0.10 + 0.20 * v) * math.sin(a * 7 + 0.8 * math.sin(v * 5)) + 0.08 * math.sin(a * 3 + 1)
        cae = 0.055 * v ** 2 * math.cos(a * 2) - 0.018 * v * math.sin(a * 7)
        if z < 0:
            w, g = 0.010, 0.008
        return (w * math.cos(a) * pl, 0.034 + g * math.sin(a) * pl, 0.014 - z - cae)
    col = [mezcla("#f3a93c", "#f3a93c", 0) if any(a_ < z < b_ for a_, b_ in R) else mezcla("#fbf6ea", "#fbf6ea", 0) for z in Z for _ in range(n)]
    P = _piel(o, f, len(Z), n, "rizo", col); r_ = [len(Z) - 1 - 3 * q for q in range(6)] if o.fino else [len(Z) - 1, len(Z) - 6]; _piel(o, lambda i, j: P[r_[i] * n + j] * [0.93, 1, 1] - [0, 0.0045 * math.sin(2 * PI * j / n) + 0.0006, 0], len(r_), n, "rizo", "#cfc8b6", voltea=True); o.tubo(P[-n:], 0.0042, "rizo", 3, "#fbf6ea", cerrado=True)
    o.tubo(curva([(-0.012, 0.034, 0.018), (-0.008, 0.020, 0.034), (0.008, 0.020, 0.034), (0.012, 0.034, 0.018)], 2), 0.0026, "rizo", 4, "#c9b48a")


@objeto("vaso_vela_barro", "Farolito de barro calado", "terraza", medidas=(0.13, 0.13, 0.15), donde="mesita o piso de la terraza", max_tris=1410, v=3)
def vaso_vela_barro(o):
    """Vasija de barro con panza, calada a mano en gotas: por los huecos se ve la vela y la pared tiene su grueso."""
    N, F, c, ci = 8, 3, "#b9623c", "#e39a5e"; m = 16 if o.fino else 8; z0, z1 = 0.026, 0.118
    r = lambda z: 0.0480 + 0.0170 * math.sin(PI * min(1.0, max(0.0, (z + 0.012) / 0.150))) ** 0.9; P, T, C = [], [], []

    def pto(a, z, g=0.0):
        q = r(z) - g; return (q * math.cos(a), q * math.sin(a), z)
    for k in range(F):
        for i in range(N):
            ac = 2 * PI * (i + 0.5 * (k % 2)) / N; zc = z0 + (z1 - z0) * (k + 0.5) / F; da, dz = PI / N, (z1 - z0) / F / 2; b = len(P)
            for j in range(m):
                q = 2 * PI * j / m; cq, sq = math.cos(q), math.sin(q); e = 1 / max(abs(cq), abs(sq)); gota = 0.56 * (1 - 0.20 * sq)
                P += [pto(ac + da * cq * e, zc + dz * sq * e), pto(ac + da * gota * cq, zc + dz * 0.70 * sq), pto(ac + da * gota * cq * 0.96, zc + dz * 0.67 * sq, 0.0052)]; C += [mezcla(c, c, 0), mezcla(c, "#e8a06a", 0.45), mezcla(ci, ci, 0)]
            for j in range(m):
                a_, b_ = b + j * 3, b + (j + 1) % m * 3; T += [(a_, b_, b_ + 1), (a_, b_ + 1, a_ + 1), (a_ + 1, b_ + 1, b_ + 2), (a_ + 1, b_ + 2, a_ + 2)]
    P = np.array(P); T = np.array(T); n0 = np.cross(P[T[0, 1]] - P[T[0, 0]], P[T[0, 2]] - P[T[0, 0]]); o.malla(P, T if n0[:2] @ P[T[0, 0]][:2] > 0 else T[:, [0, 2, 1]], "loza", np.array(C), 40)
    n = N * 2
    o.revolucion([(0, 0.001), (0.0440, 0.001), (0.0480, 0), (0.0520, 0.0030), (r(0.014), 0.0140), (r(z0) + 0.0002, z0 + 0.0002)], "loza", n, c, suave=60); o.revolucion([(r(z0) - 0.0055, z0), (0.0450, 0.0080), (0, 0.0070)], "loza", n, ci, suave=60)
    o.revolucion([(r(z1) + 0.0002, z1 - 0.0002), (r(0.128), 0.128), (0.0500, 0.1390), (0.0520, 0.1460), (0.0505, 0.1500), (0.0470, 0.1490), (0.0450, 0.1390), (r(z1) - 0.0060, z1)], "loza", n, [c, c, c, mezcla(c, "#e8a06a", 0.4), mezcla(c, "#e8a06a", 0.4), ci, ci, ci], suave=60)
    with o.en(0, 0, 0.0070):
        _velon(o, 0.022, 0.050)


@objeto("agave_maceta", "Agave en maceta de piedra", "terraza", medidas=(0.436, 0.441, 0.408), donde="rincón de la terraza", max_tris=1150, v=2)
def agave_maceta(o):
    """Roseta de pencas gruesas y acanaladas, con la orilla clara, dientes y su púa oscura."""
    o.revolucion(ralo(o, [(0, 0.001), (0.100, 0.001), (0.112, 0), (0.121, 0.010), (0.1520, 0.180), (0.1580, 0.2120), (0.1575, 0.2240), (0.1520, 0.2300), (0.1440, 0.2280), (0.1390, 0.2020)], 1, 4), "piedra_obj", 24, "#d5cbb8", suave=60)
    o.rejilla(lambda u, v: (0.140 * v * math.cos(2 * PI * u), 0.140 * v * math.sin(2 * PI * u), 0.208 - 0.006 * v + 0.004 * math.sin(u * 44 + v * 13) * v), 14, 3, "mate", "#6a5a42")
    for i in range(19):
        L = 0.17 + 0.115 * (1 - abs(i - 11) / 12); inc = 8 + i * 3.9; c = mezcla("#5f8f7a", "#7fae8a", 0.1 * (i % 5)); cl = mezcla("#c9cf8a", "#c9cf8a", 0)
        with o.en(0, 0, 0.205, rz=i * 137.5, rx=-inc):
            A, C = [], []
            for t, w, g in ((0.0, 0.0190, 0.0130), (0.30, 0.0255, 0.0125), (0.62, 0.0225, 0.0095), (0.86, 0.0110, 0.0060), (0.95, 0.0032, 0.0028), (1.0, 0.0004, 0.0004)):
                y = -0.030 * t * t * (1 if inc > 30 else -0.4); s = lambda x, k: (x * w, y + k * g + 0.0070 * (x * x) * (t < 0.9), L * t); q = [s(-1, 0.15), s(-0.55, -0.55), s(0.55, -0.55), s(1, 0.15), s(0.45, 0.20), s(-0.45, 0.20)]; q = q if o.fino else [q[0], ((q[1][0] + q[2][0]) / 2, q[1][1] * 1.1, q[1][2]), q[3], ((q[4][0] + q[5][0]) / 2, q[4][1], q[4][2])]; nn = len(q); A.append(q); osc = mezcla("#3a2418", "#3a2418", 0)
                C.append(([cl, c, c, cl, mezcla(c, "#9cc4a4", 0.35), mezcla(c, "#9cc4a4", 0.35)] if o.fino else [cl, c, cl, mezcla(c, "#9cc4a4", 0.35)]) if t < 0.94 else [osc] * nn)
            P = np.array([p for q in A for p in q]); T = _malla_rejilla(6, nn, True); q = P[T]; ej = np.repeat(np.array([np.mean(a_, 0) for a_ in A]), nn, 0)[T[:, 0]]; T = T if (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) * (q.mean(1) - ej)).sum() > 0 else T[:, [0, 2, 1]]
            o.malla(P, T, "mate", np.array([p for q_ in C for p in q_]), 60)
            if o.fino:                                             # dientes de la orilla
                for sx in (0, 3):
                    for j in range(9):
                        t = 0.12 + 0.08 * j; w = np.array([np.interp(t, (0, 0.30, 0.62, 0.86, 0.95, 1), [a_[sx][k] for a_ in A]) for k in range(3)]); d = 1 if sx else -1
                        o.malla([w + [0, 0, -0.0022], w + [d * 0.0036, 0.0006, 0.0014], w + [0, 0, 0.0022]], [(0, 1, 2)], "mate", "#4a2c1c", 180)
    grava(o, 0.132, 0.203, n=40, hueco=0.075, sem=4, d=0.011)


@objeto("jarra_agua_fresca", "Jarra de agua fresca con frutas", "terraza", medidas=(0.185, 0.13, 0.225), donde="mesita de la terraza, mesa de la alberca", max_tris=1250, v=3)
def jarra_agua_fresca(o):
    """Jarra soplada con pico y asa; adentro, rodajas con su cáscara y sus gajos, hielos y yerbabuena."""
    n = 30 if o.fino else 18; pf = [(0.0480, 0.0), (0.0560, 0.0040), (0.0610, 0.0300), (0.0630, 0.0900), (0.0580, 0.1450), (0.0535, 0.1780), (0.0560, 0.2080), (0.0585, 0.2220), (0.0570, 0.2235), (0.0535, 0.2080), (0.0510, 0.1780)]

    def f(i, j):
        r, z = pf[i]; a = 2 * PI * j / n; pico = math.exp(-((a - (2 * PI if a > PI else 0)) / 0.34) ** 2) * max(0.0, (z - 0.19) / 0.034); return ((r + 0.016 * pico) * math.cos(a), (r - 0.004 * pico) * math.sin(a), z + 0.003 * pico)
    _piel(o, f, len(pf), n, "cristal", None); o.revolucion([(0, 0.0075), (0.0480, 0.0075), (0.0560, 0.0120), (0.0590, 0.0900), (0.0545, 0.1450), (0.0525, 0.1620)], "cristal", 16, suave=80)
    o.revolucion([(0.0528, 0.1622), (0, 0.1618)], "vidrio_color", 18, "#f4c3b0")
    o.tubo(curva([(-0.0530, 0, 0.196), (-0.0840, 0, 0.203), (-0.1080, 0, 0.180), (-0.1090, 0, 0.128), (-0.0900, 0, 0.082), (-0.0610, 0, 0.060)], 3 if o.fino else 2), 0.0062, "cristal", 5)
    for i in range(8 if o.fino else 5):
        a = i * 2.4; c, pul = (("#e8b02e", "#f7dc7a"), ("#7fae2e", "#d3e58a"), ("#e2703a", "#f7b06a"))[i % 3]; k = 24 if o.fino else 12; R = 0.0185
        with o.en(0.034 * math.cos(a), 0.034 * math.sin(a), 0.030 + (0.0165 if o.fino else 0.026) * i, rz=math.degrees(a), rx=68 + 14 * math.sin(i * 1.7), ry=10 * math.sin(i * 2.3)):
            for sg in (1, -1):                                     # las dos caras: cáscara, blanco y gajos
                P = [(0, 0, sg * 0.0020)] + [(R * q * math.cos(2 * PI * j / k), R * q * math.sin(2 * PI * j / k), sg * 0.0020) for q in (0.80, 0.90, 1.0) for j in range(k)]; blanco = mezcla("#fbf6dc", "#fbf6dc", 0)
                C = [blanco] + [(mezcla(pul, pul, 0) if j % 3 else blanco) for j in range(k)] + [blanco] * k + [mezcla(c, c, 0)] * k; T = [(0, 1 + j, 1 + (j + 1) % k) for j in range(k)] + [t for q in (0, 1) for j in range(k) for t in ((1 + q * k + j, 1 + (q + 1) * k + j, 1 + (q + 1) * k + (j + 1) % k), (1 + q * k + j, 1 + (q + 1) * k + (j + 1) % k, 1 + q * k + (j + 1) % k))] if o.fino or sg > 0 else [(0, 1 + 2 * k + j, 1 + 2 * k + (j + 1) % k) for j in range(k)]
                o.malla(P, T if sg > 0 else [(x, z, y) for x, y, z in T], "comida_brillo", np.array(C), 30)
            if o.fino:
                o.revolucion([(R, -0.0020), (R, 0.0020)], "comida_brillo", 12, c)
    for i, (x, y, z) in enumerate(((0.018, 0.022, 0.146), (-0.026, 0.008, 0.149), (0.004, -0.028, 0.147))):      # hielos a flote
        with o.en(x, y, z, rz=i * 37, rx=9 * (i - 1), ry=7):
            losa(o, 0.0215, 0.0215, 0.0200, "cristal", re=0.004, canto=0.003, n=1)
    for i in range(5):                                             # yerbabuena
        with o.en(0.012, 0.004, 0.160, rz=i * 72, rx=26 + 9 * (i % 2)):
            o.rejilla(lambda u, v: ((2 * u - 1) * 0.0085 * math.sin(PI * min(1, 0.10 + v * 0.85)), 0.026 * v, 0.004 + 0.007 * v - 0.010 * v * v + 0.003 * abs(2 * u - 1)), 2, 3, "comida_brillo", lambda P: np.where((np.abs(P[:, 0]) < 0.0015)[:, None], mezcla("#8fbf5a", "#8fbf5a", 0)[None], mezcla("#3f8a3a", "#3f8a3a", 0)[None]))
