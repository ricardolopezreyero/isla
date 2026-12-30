# RLR · Isla La Encantada — Ricardo López Reyero
# Familia VILLA, cuarta parte: tocador y vestidor, desayuno en la cama, telescopio, y lo de Villa Horizonte
# (oficina del anfitrión, piano, cine). La ropa de cama, las batas y las amenidades son de «habitacion» y «bano».
import math

import numpy as np

from lib import PI, circulo, curva, mezcla, rect_redondo
from familias import villa_forma as F
from familias.villa import ATLAS, IMP, _cosa, _cuerpo, _de_pie

_RLR = "Ricardo López Reyero"
rcm = _cosa("recámara de villa")


@rcm("charola_cama", "Charola de patas para el desayuno en la cama", "sobre la cama", 420, (0.6, 0.36, 0.25))
def charola_cama(o):
    with o.en(0, 0, 0.2):
        F.apila(o, [(0.572, 0.332, 0.036, 0), (0.584, 0.344, 0.042, 0.004), (0.590, 0.350, 0.045, 0.030), (0.586, 0.346, 0.043, 0.0345), (0.576, 0.336, 0.038, 0.0345), (0.572, 0.332, 0.036, 0.0310), (0.564, 0.324, 0.032, 0.0120)], "madera_obj", "teca", 3, fondo=True)
        for s in (-1, 1):                                                               # asas de latón en los lados cortos
            F.hilo(o, [(s * 0.290, -0.055, 0.018), (s * 0.302, -0.052, 0.024), (s * 0.308, -0.036, 0.038), (s * 0.308, 0.036, 0.038), (s * 0.302, 0.052, 0.024), (s * 0.290, 0.055, 0.018)], 0.0045, "laton", 5, n=1)
    for sx in (-1, 1):                                                                  # patas plegables con su travesaño
        for sy in (-1, 1): F.hilo(o, [(sx * 0.238, sy * 0.132, 0.202), (sx * 0.248, sy * 0.137, 0.10), (sx * 0.262, sy * 0.142, 0.004), (sx * 0.262, sy * 0.142, 0.0)], [0.0105, 0.0098, 0.0080, 0.0070], "madera_obj", 6, "teca", 1)
        o.tubo([(sx * 0.2495, -0.137, 0.085), (sx * 0.2495, 0.137, 0.085)], 0.0055, "madera_obj", 5, "teca")
        if o.fino:
            for sy in (-1, 1):
                with o.en(sx * 0.2385, sy * 0.1415, 0.188, rx=-90 * sy): o.cilindro(0.0055, 0.0022, "laton", 9, bisel=0.0007)


@rcm("espejo_tocador", "Espejo de mesa redondo de latón", "tocador de la recámara", 700)
def espejo_tocador(o):
    _cuerpo(o, [(0.070, 0), (0.0745, 0.0015), (0.0745, 0.0065), (0.071, 0.0095), (0.030, 0.0135), (0.0115, 0.020), (0.0075, 0.034), (0.0068, 0.110), (0.0068, 0.128), (0.0098, 0.133), (0.0098, 0.142), (0.0062, 0.147)], "laton", 18)
    m = 60 if o.fino else 22                                                            # la horquilla que lo abraza por fuera
    P = [(0.163 * math.sin(a), 0.0, 0.306 - 0.163 * math.cos(a)) for a in np.linspace(-1.62, 1.62, m)]; o.tubo(P, 0.0042, "laton", 5 if not o.fino else 7)
    for s in (-1, 1):
        with o.en(s * 0.163, 0, 0.306, ry=90 * s):
            with o.en(0, 0, -0.012): F.torno(o, [(0.0045, 0), (0.0045, 0.010), (0.0095, 0.012), (0.0100, 0.020), (0.0080, 0.024), (0, 0.0245)], "laton", 9)
    with o.en(0, 0, 0.306, rx=80):
        F.torno(o, [(0.140, 0.0055), (0.1435, 0.0058), (0.1500, 0.0035), (0.1525, 0), (0.1500, -0.0035), (0.1435, -0.0058), (0.140, -0.0055)][::-1], "laton", 30)
        for s in (0, 180):
            with o.en(0, 0, 0.0035 if s == 0 else -0.0035, rx=s):
                F.torno(o, [(0.1435, 0.0), (0.134, 0.0014), (0, 0.0014)], "espejo", 30, suave=5)


@rcm("joyero", "Joyero abierto con anillos y perlas", "tocador y vestidor", 1000)
def joyero(o):
    c = "#33464f"
    F.apila(o, [(0.234, 0.154, 0.008, 0), (0.24, 0.16, 0.011, 0.003), (0.24, 0.16, 0.011, 0.056), (0.236, 0.156, 0.009, 0.0595), (0.226, 0.146, 0.005, 0.0595), (0.224, 0.144, 0.004, 0.0470)], "cuero", c, 2, tapa=False)
    with o.en(0, 0, 0.047): o.lamina(0.224, 0.144, "terciopelo", "#d8cbb4")
    for x, w in ((-0.004, 0.0025),):
        with o.en(x, 0, 0.047): o.caja(w, 0.144, 0.010, "terciopelo", "#c9baa0")
    for i in range(5 if o.fino else 3):                                                 # los rollitos donde se clavan los anillos
        with o.en(-0.058, 0.052 - i * (0.026 if o.fino else 0.052), 0.0475): F.hilo(o, [(-0.050, 0, 0.004), (0.048, 0, 0.004)], 0.0095, "terciopelo", 7, "#ddd1bb")
    for i in range(4):
        with o.en(-0.092 + i * 0.023, 0.039 - 0.026 * (i % 2) if o.fino else 0.026, 0.050, rz=6 * math.sin(i * 2)):
            mt = "laton" if i % 2 else "plata"
            m = 22 if o.fino else 9; o.tubo([(0.0086 * math.cos(a), 0, 0.0075 + 0.0086 * math.sin(a)) for a in [2 * PI * q / m for q in range(m)]], 0.0010, mt, 4 if o.fino else 3, cerrado=True)
            with o.en(0, 0, 0.0158):
                F.facetas(o, [(0.0006, 0), (0.0040, 0.0028), (0.0026, 0.0042), (0.0002, 0.0043)], 8 if o.fino else 5, "brillo", ("#2f7a5e", "#e9eef0", "#8a2a3a", "#33558f")[i])
                if o.fino:
                    for k in range(4): o.tubo([(0.0012 * math.cos(k * PI / 2), 0.0012 * math.sin(k * PI / 2), -0.001), (0.0040 * math.cos(k * PI / 2), 0.0040 * math.sin(k * PI / 2), 0.0034)], 0.0005, mt, 3)
    m = 34 if o.fino else 12                                                            # collar de perlas, caído como cae
    for i in range(m):
        a = 2 * PI * i / m
        with o.en(0.058 + (0.034 + 0.005 * math.sin(3 * a)) * math.cos(a), 0.022 + (0.031 + 0.004 * math.sin(2 * a + 1)) * math.sin(a), 0.0512): o.esfera(0.0036 if o.fino else 0.0066, "brillo", 6 if o.fino else 5, 4 if o.fino else 3, mezcla("#efe6d6", "#e6d2c4", F.azar(i)), z=0)
    for s in (-1, 1):                                                                   # aretes
        with o.en(0.060 + s * 0.014, -0.043, 0.0475): F.torno(o, [(0.0052, 0), (0.0060, 0.0012), (0.0044, 0.0030), (0, 0.0036)], "laton", 8)
        with o.en(0.060 + s * 0.014, -0.043, 0.0505): o.esfera(0.0034, "brillo", 6, 4, "#efe6d6", z=0.001)
    with o.en(0, -0.077, 0.058, rx=16):
        with o.en(0, 0, 0.062, rx=90, rz=180):
            F.apila(o, [(0.234, 0.118, 0.008, -0.013), (0.24, 0.124, 0.011, -0.010), (0.24, 0.124, 0.011, 0.007), (0.236, 0.120, 0.009, 0.010), (0.222, 0.106, 0.005, 0.010), (0.220, 0.104, 0.004, 0.004)], "cuero", c, 2, fondo=True, tapa=False)
            with o.en(0, 0, 0.0042): o.lamina(0.220, 0.104, "terciopelo", "#d8cbb4")
            with o.en(0, 0, 0.0048): F.bloque(o, 0.19, 0.078, 0.0016, 0.006, "espejo", None, 0.0007, 2)
    with o.en(0, 0.0803, 0.046, rx=90, rz=180): F.bloque(o, 0.020, 0.014, 0.002, 0.003, "laton", None, 0.0007, 1)
    if o.fino: F.puntadas(o, [(-0.112, 0.0802, 0.052), (0.112, 0.0802, 0.052)], "cuero", "#c9b48a", 0.003, 0.005, 0.0008, arriba=(0, 1, 0))


@rcm("perfumes", "Frascos de perfume en charola", "tocador y vestidor", 800)
def perfumes(o):
    F.apila(o, [(0.250, 0.140, 0.022, 0), (0.26, 0.15, 0.027, 0.003), (0.26, 0.15, 0.027, 0.0095), (0.257, 0.147, 0.0255, 0.011), (0.248, 0.138, 0.021, 0.0105), (0.246, 0.136, 0.020, 0.0080)], "piedra_obj", "#ddd6c8", 3)
    for x, y, w, h, c, tapa, rz in ((-0.082, 0.020, 0.052, 0.072, "#d9b27c", "negro", 14), (-0.012, -0.022, 0.042, 0.100, "#dcb0a4", "laton", -10), (0.058, 0.026, 0.060, 0.056, "#a9c4bb", "olivo", 24)):
        with o.en(x, y, 0.0085, rz=rz):
            F.apila(o, [(w - 0.004, w * 0.56, 0.006, 0), (w, w * 0.6, 0.0085, 0.0025), (w, w * 0.6, 0.0085, h - 0.006), (w - 0.005, w * 0.6 - 0.005, 0.006, h - 0.0008), (w * 0.5, w * 0.40, 0.006, h)], "vidrio_color", mezcla(c, "#ffffff", 0.45), 2)
            with o.en(0, 0, 0.0065): F.apila(o, [(w - 0.009, w * 0.6 - 0.009, 0.005, 0), (w - 0.009, w * 0.6 - 0.009, 0.005, h * 0.66)], "liquido", c, 2)     # el jugo, con vidrio grueso alrededor
            with o.en(0, 0, h): F.torno(o, [(0.0080, 0), (0.0080, 0.0050), (0.0066, 0.0058), (0.0066, 0.0095)], "laton", 9)
            with o.en(0, 0, h + 0.0078):
                if tapa == "laton": F.torno(o, [(0.0110, 0), (0.0116, 0.0010), (0.0116, 0.0215), (0.0106, 0.0232), (0, 0.0235)], "laton", 12)
                elif tapa == "negro": F.bloque(o, 0.024, 0.021, 0.022, 0.0035, "brillo", "#1d1d1f", 0.0016, 2)
                else: F.torno(o, [(0.0120, 0), (0.0150, 0.0040), (0.0160, 0.0105), (0.0125, 0.0190), (0, 0.0225)], "madera_obj", 11, "olivo")
            _de_pie(o, w * 0.62, w * 0.42, "tarjeta_sello", w * 0.3 + 0.0006, h * 0.26)
    with o.en(0.092, -0.040, 0.0085):                                                   # atomizador de pera
        _cuerpo(o, [(0.012, 0), (0.0165, 0.0020), (0.0200, 0.0100), (0.0195, 0.0190), (0.0130, 0.0280), (0.0070, 0.0320), (0.0070, 0.0360)], "vidrio_color", 14, "#c4a8be")
        with o.en(0, 0, 0.035): F.torno(o, [(0.0078, 0), (0.0078, 0.0070), (0.0050, 0.0090), (0.0045, 0.0150), (0, 0.0160)], "laton", 9)
        F.hilo(o, [(0, 0.004, 0.045), (0, 0.016, 0.047), (-0.006, 0.030, 0.040), (-0.012, 0.038, 0.022)], 0.0021, "textil", 4, "#4a3a44", 1)
        with o.en(-0.013, 0.041, 0.0095, rx=70): o.esfera(0.0095, "textil", 9, 6, "#6a4f62", sz=1.35, z=0.004)


@rcm("brochas_maquillaje", "Vaso con brochas de maquillaje", "tocador", 760)
def brochas_maquillaje(o):
    F.vasija(o, [(0.031, 0), (0.0355, 0.002), (0.0365, 0.008), (0.0365, 0.089)], 0.0045, "loza", 16, "#dccfbf", 0.010)
    for i in range(6):
        g = (1.25, 0.8, 1.0, 0.55, 1.1, 0.7)[i]; c = ("#b98a78", "#4a3830", "#cdb09c", "#3a2c26", "#8a6a58", "#d9c2ae")[i]
        with o.en(0.013 * math.cos(i), 0.013 * math.sin(i), 0.012, rz=i * 60, rx=-(8 + 3 * (i % 2))):
            F.hilo(o, [(0, 0, 0), (0, 0, 0.03), (0, 0, 0.085), (0, 0, 0.108 + 0.012 * (i % 3))], [0.0022, 0.0038 * g ** 0.3, 0.0034, 0.0030 + 0.0016 * g if not o.fino else (0.0030 + 0.0012 * g) * (0.70 if i % 2 else 1.0)], "satinado", 6, "#232325" if i % 3 else "#8a5a38", 1)
            with o.en(0, 0, 0.104 + 0.012 * (i % 3)):
                r = 0.0050 + 0.0030 * g; F.torno(o, [(0.0034 + 0.0016 * g + (0.0007 if o.fino else 0), 0), (r * 0.86, 0.006), (r, 0.019), (r * 0.97, 0.024)], "laton", 9, sy=0.72 if i % 2 else 1.0)
                with o.en(0, 0, 0.0235):                                                # el pelo: nace junto, se abre y remata en domo
                    L = 0.022 + 0.014 * g; m = 40 if o.fino else 9
                    f = lambda u, v, r=r, L=L, i=i: (lambda a, rr: (rr * math.cos(a), rr * math.sin(a) * (0.72 if i % 2 else 1.0), L * v - (0.0010 * (1 if int(u * m) % 2 else 0) if o.fino else 0) * v))(2 * PI * u, r * (0.95 + 0.75 * math.sin(PI * 0.5 * min(1, v * 1.5))) * math.sqrt(max(0.0, 1 - max(0.0, (v - 0.52) / 0.48) ** 2.2)))
                    F.tela(o, f, np.linspace(0, 1, m + 1), np.linspace(0, 1, 12) if o.fino else [0, 0.5, 0.85, 1], "mate", lambda u, v, c=c, m=m: mezcla(mezcla(c, "#000000", 0.25 * (1 - v)), "#ffffff", 0.18 * v + (0.10 * (int(u * m) % 2) if o.fino else 0)))


@rcm("busto_collar", "Busto con collar", "tocador y vestidor", 960)
def busto_collar(o):
    """Busto de lino: cuello esbelto, hombros en curva y pecho plano; las perlas siguen su superficie."""
    _cuerpo(o, [(0.050, 0), (0.0545, 0.0015), (0.0550, 0.009), (0.052, 0.012), (0.012, 0.014), (0.0085, 0.022), (0.0085, 0.042)], "madera_obj", 14, "nogal")
    zs = [0, 0.02, 0.055, 0.095, 0.118, 0.132, 0.143, 0.156, 0.180, 0.205, 0.212]; A = [0.034, 0.055, 0.079, 0.093, 0.084, 0.058, 0.0335, 0.0255, 0.0235, 0.0255, 0.0215]; B = [0.024, 0.034, 0.043, 0.041, 0.035, 0.0275, 0.0235, 0.0220, 0.0215, 0.0235, 0.0200]
    pa, _ = F.liso(list(zip(A, zs)), 4, 80); pb, _ = F.liso(list(zip(B, zs)), 4, 80)
    def med(z): return float(np.interp(z, pa[:, 1], pa[:, 0])), float(np.interp(z, pb[:, 1], pb[:, 0]))
    def sup(a, z, sobre=0.0):
        w, d = med(z); return ((w + sobre) * math.copysign(abs(math.cos(a)) ** 0.9, math.cos(a)), (d + sobre) * math.sin(a) + 0.006 * math.sin(PI * min(1, z / 0.13)) * (math.sin(a) > 0) * math.sin(a), z)
    with o.en(0, 0, 0.030):
        vz = [0, 0.03, 0.095, 0.120, 0.135, 0.150, 0.180, 0.206, 0.212] if not o.fino else np.linspace(0, 0.212, 50)
        F.tela(o, lambda u, v: sup(2 * PI * u, v), np.linspace(0, 1, 45 if o.fino else 15), vz, "textil", "#cfc4b0")
        for z, s in ((0.212, 1), (0.0, -1)):
            w, d = med(z); k = 30 if o.fino else 12; P = [(0, 0, z + 0.004 * s)] + [(w * math.cos(2 * PI * i / k), d * math.sin(2 * PI * i / k), z) for i in range(k)]; T = np.array([(0, 1 + i, 1 + (i + 1) % k) for i in range(k)]); o.malla(np.array(P), T if s > 0 else T[:, [0, 2, 1]], "madera_obj", "nogal", 180)
        m = 33 if o.fino else 15
        cae = lambda t: sup(PI * (0.02 + 0.96 * t), 0.150 - 0.070 * math.sin(PI * t) ** 1.25, 0.0030); ts = [i / (m - 1) for i in range(m)]
        if o.fino:                                                                      # perla con perla: repartidas por el largo del hilo, no por el ángulo
            q = np.linspace(0, 1, 400); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.array([cae(t) for t in q]), axis=0), axis=1))]); m = 2 * int(L[-1] / 0.0088 / 2) + 1; ts = [float(np.interp(L[-1] * i / (m - 1), L, q)) for i in range(m)]
        for i, t in enumerate(ts):                                                      # cae del cuello al pecho en una curva suave
            p = cae(t); medio = i == m // 2
            with o.en(*p): o.esfera(0.0070 if medio else 0.0042 if o.fino else 0.0062, "brillo", 7 if o.fino else 5, 5 if o.fino else 3, "#2f7f72" if medio else mezcla("#efe6d6", "#e8d6c8", F.azar(i)), sz=1.35 if medio else 1, z=-0.004 if medio else 0)


@rcm("relojes_caja", "Estuche de relojes", "vestidor", 1440)
def relojes_caja(o):
    F.apila(o, [(0.254, 0.174, 0.006, 0), (0.26, 0.18, 0.009, 0.003), (0.26, 0.18, 0.009, 0.058), (0.256, 0.176, 0.007, 0.0615), (0.246, 0.166, 0.004, 0.0615), (0.244, 0.164, 0.003, 0.040)], "madera_obj", "nogal", 2, tapa=False)
    with o.en(0, 0, 0.040): o.lamina(0.244, 0.164, "terciopelo", "#cabda5")
    for x in (-0.0405, 0.0405):
        with o.en(x, 0, 0.040): o.caja(0.003, 0.164, 0.017, "terciopelo", "#c0b298")
    with o.en(0, 0, 0.040): o.caja(0.244, 0.003, 0.017, "terciopelo", "#c0b298")
    for i in range(6):
        with o.en(-0.081 + (i % 3) * 0.081, -0.041 + (i // 3) * 0.082, 0.0405):
            _cojinete(o, 0.066, 0.056, 0.028)
            if i == 4: continue
            mt = "laton" if i % 2 else "acero_pulido"; cc = ("#5f3f28", "#232325", "#33464f")[i % 3]; ca = ("#ece5d6", "#22303a", "#2a2a2c", "#e4dccb", "", "#6a7a6c")[i]
            P = [(0, y, z) for y, z in ((-0.031, 0.010), (-0.0285, 0.0215), (-0.018, 0.0280), (0, 0.0290), (0.018, 0.0280), (0.0285, 0.0215), (0.031, 0.010))]
            for s in (0, 1):
                L = P[:3] if s == 0 else P[4:]; W = 0.0088
                V = np.array([(e * W * (0.86 + 0.14 * k), y, z + 0.0018) for k, (_, y, z) in zip(((0, 0.5, 1) if s == 0 else (1, 0.5, 0)), L) for e in (-1, 1)]); o.malla(V, np.array([(0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4)]), "cuero", cc, 60)
            with o.en(0, 0, 0.0290):
                F.torno(o, [(0.0150, 0), (0.0178, 0.0010), (0.0182, 0.0045), (0.0172, 0.0066), (0.0152, 0.0072), (0.0146, 0.0062)], mt, 18)
                with o.en(0, 0, 0.0062): o.extrusion(circulo(0.0148, 36 if o.fino else 14), 0.0001, "satinado", ca)
                claro = "#d9b87a" if i in (1, 2) else "#2a2a2a" if i in (0, 3) else "#efe8d8"
                for k in range(12 if o.fino else 4):
                    with o.en(0, 0, 0.0064, rz=k * (30 if o.fino else 90)):
                        with o.en(0, 0.0118, 0): o.lamina(0.0008 if o.fino else 0.0012, 0.0026, "satinado", claro)
                for g, L, w in ((-55, 0.0072, 0.0010), (62, 0.0104, 0.0007)):           # las 10:10, como en los aparadores
                    with o.en(0, 0, 0.0066, rz=g):
                        with o.en(0, L / 2 - 0.001, 0): o.lamina(w if o.fino else w * 1.6, L, "satinado", claro)
                with o.en(0.0180, 0, 0.0034, ry=90): o.cilindro(0.0018, 0.0028, mt, 6)
                for sy in (-1, 1):
                    for sx in (-1, 1): F.hilo(o, [(sx * 0.0095, sy * 0.0135, 0.0035), (sx * 0.0098, sy * 0.0200, 0.0018)], 0.0017, mt, 4)


def _cojinete(o, w, l, h):
    """El cojincito donde descansa cada reloj."""
    if o.fino:
        F.apila(o, [(w * (0.80 + 0.20 * math.cos(q) ** 0.7), l * (0.66 + 0.34 * math.cos(q) ** 0.7), 0.010 + 0.005 * math.cos(q), h * (0.5 + 0.5 * math.sin(q))) for q in np.linspace(-1.35, 1.5, 11)], "terciopelo", "#ddd2bd", 3, suave=180); return
    F.apila(o, [(w * 0.92, l * 0.90, 0.010, 0), (w, l, 0.014, h * 0.30), (w * 0.99, l * 0.98, 0.014, h * 0.62), (w * 0.90, l * 0.84, 0.012, h * 0.90), (w * 0.72, l * 0.60, 0.010, h)], "terciopelo", "#ddd2bd", 2, suave=180)


def _ganchera(o, x, hombro=0.4):
    """Gancho de madera: la percha de acero y los brazos caídos a los lados (la prenda cuelga de canto, en Y)."""
    with o.en(x, 0, 0):
        F.hilo(o, [(0, -0.013, 0.004), (0, -0.004, 0.0165), (0, 0.010, 0.0155), (0, 0.0165, 0.003), (0, 0.010, -0.011), (0, 0.001, -0.022), (0, 0, -0.045)], 0.0017, "acero_pulido", 4, n=1)
        F.hilo(o, [(0, -hombro * 0.44, -0.088), (0, -hombro * 0.22, -0.056), (0, 0, -0.044), (0, hombro * 0.22, -0.056), (0, hombro * 0.44, -0.088)], [0.0075, 0.0068, 0.0082, 0.0068, 0.0075], "madera_obj", 5, "nogal", 1)


def _prenda(o, x, largo, hombro, c, vuelo=0.0, mangas=0.0, mat="textil", grueso=0.045, k=0, tipo="camisa"):
    """Prenda colgada del tubo (z = 0), cae en −Z, de canto: la cara ancha ve a ±X. Los hombros descansan en la percha, la tela se abre en
    pliegues hacia abajo y cada una lleva su cuello, su abotonadura o su solapa."""
    _ganchera(o, x, hombro); vestido = tipo == "vestido"; sombra = mezcla(c, "#000000", 0.13)
    def f(u, v):
        a = 2 * PI * u; sy, cx = math.sin(a), math.cos(a); e = abs(sy)
        h = min(1.0, v / 0.10); w = hombro / 2 * (0.17 + 0.83 * math.sin(h * PI / 2) ** 0.75)                                 # del cuello al hombro
        t = max(0.0, (v - 0.10) / 0.90); cint = -0.17 * math.exp(-((t - 0.26) / 0.13) ** 2) if vestido else -0.03 * math.sin(PI * t)
        w *= 1 + cint + vuelo * t ** 1.2; g = grueso / 2 * (0.42 + 0.58 * h) * (1 + (0.9 if vestido else 0.25) * t)
        if vestido:                                                                     # tirantes, escote en V, cintura y falda con vuelo
            h = min(1.0, v / 0.16); t = max(0.0, (v - 0.16) / 0.84); w = hombro / 2 * (0.62 + 0.16 * h) * (1 - 0.23 * math.exp(-((t - 0.20) / 0.11) ** 2) + vuelo * t ** 1.15); g = grueso / 2 * (0.55 + 0.45 * h) * (1 - 0.25 * math.exp(-((t - 0.20) / 0.11) ** 2) + 1.5 * t)
            z0 = -0.058 - 0.020 * e - (0.125 if cx > 0 else 0.070) * max(0.0, 1 - (e / 0.66) ** 2) ** 0.8; q = math.sin(sy * PI * (6 if o.fino else 5) + k * 1.7 + v * 1.2); q = math.copysign(abs(q) ** 0.75, q)
            return (math.copysign(abs(cx) ** 0.7, cx) * g + (0.0185 * max(0.0, t - 0.16) ** 0.75 * (q + 0.35 * math.sin(sy * 25 + k)) * min(1.0, 4 * abs(cx))), w * sy, z0 + (-0.215 - z0) * h - (largo - 0.215) * t + 0.014 * math.sin(sy * 5 + k) * t)
        n = 5 if vestido else 3; pl = (0.0125 if vestido else 0.0055) * t ** 0.8 * (math.sin(sy * PI * n + k * 1.7 + v * 1.5) + 0.4 * math.sin(sy * 23 + k))
        z = -0.050 - 0.052 * h ** 1.3 - (largo - 0.10) * t + (0.012 * math.sin(sy * 5 + k) * t if vestido else 0.010 * e * t ** 4)
        return (math.copysign(abs(cx) ** 0.7, cx) * g + pl * (1 if cx > 0 else 0.8), w * sy, z)
    us = np.linspace(0, 1, (57 if vestido else 37) if o.fino else 11); vs = ([0, 0.05, 0.10, 0.16, 0.21, 0.27, 0.33, 0.39] + list(np.linspace(0.47, 1, 8)) if vestido else [0, 0.03, 0.06, 0.10] + list(np.linspace(0.14, 1, 11))) if o.fino else [0, 0.16, 0.33, 1] if vestido else [0, 0.05, 0.10, 1]
    with o.en(x, 0, 0):
        F.tela(o, f, us, vs, mat, lambda u, v: mezcla(c, sombra, (0.5 - 0.5 * math.sin(math.sin(2 * PI * u) * PI * (5 if vestido else 3) + k * 1.7 + v * 1.5 + 1.2)) * min(1, v * 1.6) * 0.7), voltea=True)
        if mangas:
            for s in (-1, 1):
                def m(u, v, s=s):                                                       # manga vacía, aplastada, con sus quiebres en el codo
                    a = 2 * PI * u; r = (0.044 - 0.016 * v) * (math.sqrt(max(0.0, 1 - max(0.0, 1 - v / 0.09) ** 2)) if o.fino else 1) * (1 + 0.05 * math.sin(v * 21 + k)); y = s * (hombro * 0.455 + 0.020 * math.sin(PI * min(1, v * 1.1)) + r * 0.42 * math.cos(a)); q = 0.006 * math.sin(v * 17 + s + k) * math.sin(PI * v)
                    return (0.46 * r * math.sin(a) * (1.5 if tipo == "saco" else 1.15) + q + 0.010 * v, y, -0.092 - 0.020 * math.cos(a) * s * s * (1 - v) * 0.5 - mangas * v)
                F.tela(o, m, np.linspace(0, 1, 17 if o.fino else 6), [0, 0.008, 0.03, 0.06] + list(np.linspace(0.10, 1, 11)) if o.fino else np.linspace(0, 1, 3), mat, lambda u, v: mezcla(c, sombra, 0.25 + 0.25 * math.sin(v * 17 + k)), voltea=s < 0)
                if o.fino: F.hilo(o, [m(q / 12, 0.955) for q in range(12)], 0.0011, mat, 4, sombra, 1, cerrado=True)
        fr = lambda y, v: (lambda p: (p[0] + 0.0012, p[1], p[2]))(f((math.asin(max(-1, min(1, y))) / (2 * PI)) % 1.0, v))         # un punto del frente (+X); y = −1…1 de lado a lado
        if tipo == "camisa":
            cu = mezcla(c, "#ffffff", 0.12)
            for s in (-1, 1): F.tela(o, lambda u, v, s=s: (0.012 + 0.010 * math.sin(PI * u * 0.5) + 0.004 * v, s * (0.034 * (1 - u) + 0.004 + 0.020 * v * u), -0.040 - 0.026 * u - 0.026 * v * (0.35 + 0.65 * u)), np.linspace(0, 1, 6 if o.fino else 3), (0, 0.5, 1) if o.fino else (0, 1), mat, cu)
            F.tela(o, lambda u, v: (0.004 + 0.018 * math.sin(PI * u), 0.036 * math.cos(PI * u), -0.040 - 0.018 * math.sin(PI * u) - 0.012 * v), np.linspace(0, 1, 11 if o.fino else 5), (0, 1), mat, cu)
            for q in range(7 if o.fino else 0):
                p = fr(0.012, 0.13 + q * 0.125)
                with o.en(p[0] + 0.0002, p[1], p[2], ry=90): F.torno(o, [(0.0050, 0), (0.0050, 0.0011), (0, 0.0012)], mat, 6, "#f6f1e6")
            if o.fino and k > 2:                                                        # el pespunte y la bolsa, sólo en las que quedan a la vista
                for e in (-0.028, 0.055): F.puntadas(o, [fr(e, q) for q in np.linspace(0.12, 0.97, 30)], "textil", sombra, 0.006, 0.014, 0.0008, 0.0, (1, 0, 0))
                for a_, b_ in (((0.30, 0.20), (0.30, 0.34)), ((0.30, 0.34), (0.62, 0.34)), ((0.62, 0.34), (0.62, 0.20)), ((0.30, 0.20), (0.62, 0.20))): F.puntadas(o, [fr(a_[0] + (b_[0] - a_[0]) * q, a_[1] + (b_[1] - a_[1]) * q) for q in np.linspace(0, 1, 9)], "textil", sombra, 0.003, 0.005, 0.0009, 0.0002, (1, 0, 0))
        elif tipo == "saco":
            so = mezcla(c, "#ffffff", 0.07)
            if o.fino:                                                                  # el forro que se ve en el escote, el cuello y la solapa de muesca
                F.tela(o, lambda u, v: (lambda p: (p[0] + 0.0008, p[1], p[2]))(fr((2 * u - 1) * (0.17 - 0.15 * (v - 0.03) / 0.405), v)), np.linspace(0, 1, 7), (0.03, 0.06, 0.10, 0.14, 0.226, 0.312, 0.398, 0.435), "satinado", mezcla(c, "#000000", 0.42))
                for s in (-1, 1):
                    for v0, v1, an in ((0.03, 0.135, lambda v: 0.13 + 0.05 * v), (0.125, 0.435, lambda v: 0.012 + 0.275 * (1 - v) ** 0.62 * (0.80 + 0.20 * min(1, v / 0.06)))):
                        def sol(u, v, s=s, v0=v0, v1=v1, an=an):
                            V = v0 + (v1 - v0) * v; p = fr(s * (0.17 - 0.15 * (V - 0.03) / 0.405 + an(v) * u), V - (0.012 * u if v0 > 0.1 else 0) * (1 - v)); return (p[0] + 0.0014 + 0.0040 * (1 - u) ** 2 * math.sin(PI * min(1, u * 4 + 0.05) / 2) + (0.0012 if v0 > 0.1 else 0), p[1], p[2])
                        F.tela(o, sol, np.linspace(0, 1, 8), np.linspace(0, 1, 5 if v0 < 0.1 else 13), mat, so, voltea=s < 0)
                        F.hilo(o, [sol(1, v) for v in np.linspace(0, 1, 12)], 0.0008, mat, 3, mezcla(c, "#000000", 0.16), 1)
            for s in (-1, 1):                                                           # solapas y bolsas de tapa
                if not o.fino: F.tela(o, lambda u, v, s=s: (lambda p, q: (p[0] + 0.0045 * (1 - abs(2 * u - 1)) + 0.0015, p[1], p[2]))(fr(s * (0.16 - 0.14 * v + (0.05 + 0.20 * math.sin(PI * min(1, 0.15 + v * 0.85)) ** 1.3) * u), 0.035 + 0.40 * v), 0), np.linspace(0, 1, 7 if o.fino else 3), np.linspace(0, 1, 14 if o.fino else 4), mat, so, voltea=s < 0)
                F.tela(o, lambda u, v, s=s: (lambda p: (p[0] + 0.0025, p[1], p[2]))(fr(s * (0.34 + 0.36 * u), 0.66 + 0.055 * v)), np.linspace(0, 1, 5 if o.fino else 2), (0, 1), mat, so, voltea=s < 0)
            for q in (0.46, 0.56):
                p = fr(-0.03, q)
                with o.en(p[0] + 0.001, p[1], p[2], ry=90): F.torno(o, [(0.0095, 0), (0.0098, 0.0014), (0.0078, 0.0022), (0, 0.0016)], "satinado", 8, "#4a3524")
        else:
            for s in (-1, 1): F.hilo(o, [(0.0, s * hombro * 0.30, -0.062), (0.0, s * hombro * 0.24, -0.050), (0.0, s * hombro * 0.20, -0.056)], 0.0035, mat, 4, sombra, 1)
            m2 = 26 if o.fino else 10; F.hilo(o, [(lambda p: (p[0] * 1.03, p[1] * 1.02, p[2]))(f(q / m2, 0.345)) for q in range(m2)], 0.0052, mat, 4, sombra, 1, cerrado=True, aplasta=0.6)    # el cinturón de tela


@rcm("vestidos_colgados", "Vestidos de lino y seda colgados", "clóset y vestidor (cuelgan del tubo)", 1000)
def vestidos_colgados(o):
    with o.en(0, 0, 1.4):
        for i, (c, L, v, m) in enumerate((("#b56c52", 1.25, 0.45, "textil"), ("#e2d8c4", 1.12, 0.30, "seda"), ("#4a7276", 1.3, 0.55, "textil"))):
            _prenda(o, -0.1 + i * 0.1, L, 0.38, c, v, mat=m, k=i, tipo="vestido", grueso=0.05)


@rcm("camisas_colgadas", "Cinco camisas y guayaberas colgadas", "clóset y vestidor (cuelgan del tubo)", 1500)
def camisas_colgadas(o):
    with o.en(0, 0, 0.95):
        for i, c in enumerate(("#ece8df", "#a9bbc2", "#ddd2bd", "#eeebe3", "#7f968e")):
            _prenda(o, -0.16 + i * 0.08 + 0.004 * math.sin(i * 2.3), 0.72 + 0.03 * (i % 2), 0.42, c, 0.0, 0.5 + 0.02 * (i % 2), k=i)


@rcm("sacos_colgados", "Dos sacos de lino colgados", "vestidor (cuelgan del tubo)", 860)
def sacos_colgados(o):
    with o.en(0, 0, 1.0):
        for i, c in enumerate(("#34424c", "#c0ae90")):
            _prenda(o, -0.05 + i * 0.1, 0.76, 0.46, c, 0.05, 0.56, grueso=0.066, k=i, tipo="saco")


def _planta(t, W, largo, pie=1):
    """Contorno de la suela: medio ancho por dentro y por fuera a lo largo del pie (t = 0 talón, 1 punta)."""
    r = W * (0.70 + 0.30 * math.sin(PI * min(1, max(0, (t - 0.18) / 0.95))) ** 1.2 - 0.07 * math.exp(-((t - 0.42) / 0.12) ** 2))
    return r * math.sqrt(max(0.0, 1 - max(0.0, (0.11 - t) / 0.11) ** 2)) * math.sqrt(max(0.0, 1 - max(0.0, (t - 0.72) / 0.28) ** 2.3)), 0.006 * math.sin(PI * t) * pie


def _suela(o, W, largo, z0, g, mat, c, pie=1, alza=None, crece=1.0):
    """Suela con el contorno del pie, de grueso g, que sube según `alza(t)`."""
    n = 22 if o.fino else 5; alza = alza or (lambda t: 0.0); ts = [0.5 - 0.5 * math.cos(PI * i / n) for i in range(n + 1)]; P, m = [], 0
    ring = [(1, t) for t in ts] + [(-1, t) for t in ts[::-1][1:-1]]
    for z in (0, g):
        for s, t in ring:
            w, cx = _planta(t, W * crece, largo, pie); P.append((s * w + cx, (t - 0.5) * largo * crece, z0 + alza(t) + z))
    m = len(ring); T = [q for i in range(m) for j in [(i + 1) % m] for q in ((i, j, m + j), (i, m + j, m + i))]
    for i in range(1, n): 
        a, b, a2, b2 = i, m - i, i + 1, m - i - 1
        T += [(m + a, m + a2, m + (b2 if i + 1 < n else a2)), (m + a, m + (b2 if i + 1 < n else a2), m + b)] if i + 1 < n else [(m + a, m + a2, m + b)]
        if i == 1: T += [(m, m + 1, m + m - 1)]
    o.malla(np.array(P), np.array(T), mat, c, 40)


def _zapato(o, largo, c, pie=1, suela="#3a2a1e", mocasin=True):
    """Mocasín de piel: horma con talón, garganta abierta, empeine, costura a mano, cerco de suela y tacón."""
    W = 0.041; tac = 0.017; alza = lambda t: tac * max(0.0, 1 - (t / 0.46) ** 2) if t < 0.46 else 0.012 * max(0.0, (t - 0.80) / 0.20) ** 2
    _suela(o, W, largo, 0.0045, 0.0055, "cuero", suela, pie, alza, 1.02)
    n = 6 if not o.fino else 16
    P = []
    for z in (0, tac + 0.003):                                                          # tacón: sigue el contorno del talón
        for i in range(n + 1): t = 0.24 * (1 - math.cos(PI * i / n / 2)); w, cx = _planta(t, W * 1.01, largo, pie); P.append((w + cx, (t - 0.5) * largo * 1.02, z))
        for i in range(n, -1, -1): t = 0.24 * (1 - math.cos(PI * i / n / 2)); w, cx = _planta(t, W * 1.01, largo, pie); P.append((-w + cx, (t - 0.5) * largo * 1.02, z))
    m = 2 * (n + 1); o.malla(np.array(P), np.array([q for i in range(m) for j in [(i + 1) % m] for q in ((i, j, m + j), (i, m + j, m + i))]), "cuero", mezcla(suela, "#000000", 0.25), 40)
    H = lambda t: float(np.interp(t, [0, 0.05, 0.16, 0.30, 0.40, 0.50, 0.62, 0.78, 0.92, 1.0], [0.052, 0.060, 0.056, 0.055, 0.062, 0.058, 0.046, 0.033, 0.026, 0.014]))
    tope = lambda t: 1.0 if t > 0.46 else 0.60 + 0.40 * max(0.0, (t - 0.34) / 0.12) ** 2 if t > 0.34 else 0.60 + 0.40 * max(0.0, (0.05 - t) / 0.05) ** 2                # hasta dónde sube la piel: garganta abierta entre talón y empeine
    def f(u, v, den=0.0):
        s, q = (1, 1 - 2 * u) if u < 0.5 else (-1, 2 * u - 1); b = (1 - q) * tope(v) * PI / 2; w, cx = _planta(v, W * 0.97 - den, largo, pie)
        return (s * w * math.cos(b) ** 0.75 + cx, (v - 0.5) * (largo - 2 * den), 0.0095 + alza(v) + (H(v) - den * 0.3) * math.sin(b) ** 0.82)
    vs = [0, 0.03, 0.2, 0.34, 0.46, 0.62, 0.80, 0.95, 1] if not o.fino else list(0.5 - 0.5 * np.cos(PI * np.linspace(0, 1, 24)))
    lado = np.linspace(0, 0.4999999999, 9 if o.fino else 4)                                  # sin llegar a 0.5: ahí brinca al otro lado y tapa la garganta
    for us in (lado, 1 - lado[::-1]):
        F.tela(o, f, us, vs, "cuero", lambda u, v: mezcla(c, "#120a06", 0.28 * max(0, (v - 0.84) / 0.16) + 0.20 * max(0.0, 1 - v / 0.12) + 0.22 * (1 - min(1, 8 * min(u, 1 - u)))), voltea=False)
        F.tela(o, lambda u, v: f(u, v, 0.0022), us, [v for v in vs if v < 0.52], "cuero", "#b89a78", voltea=True)
    if o.fino: _suela(o, W * 0.93, largo * 0.95, 0.0125, 0.0008, "cuero", "#a98a66", pie, alza)
    borde = [f(0.4999, t) for t in np.linspace(0.05, 0.40, 14 if o.fino else 5)] + [f(0.5001, t) for t in np.linspace(0.40, 0.05, 14 if o.fino else 5)]
    F.hilo(o, borde, 0.0013, "cuero", 3 if not o.fino else 5, mezcla(c, "#000000", 0.25), 1, cerrado=True)
    if mocasin:                                                                         # antifaz y pala cosida
        F.tela(o, lambda u, v: (lambda p: (p[0], p[1], p[2] + 0.0016))(f(0.12 + 0.76 * u, 0.475 + 0.075 * v)), np.linspace(0, 1, 17 if o.fino else 7), (0, 0.5, 1) if o.fino else (0, 1), "cuero", mezcla(c, "#000000", 0.12))
        if o.fino:
            lin = [f(0.26, t) for t in np.linspace(0.56, 0.80, 12)] + [f(0.26 + 0.48 * q, 0.80 + 0.055 * math.sin(PI * q)) for q in np.linspace(0.05, 0.95, 16)] + [f(0.74, t) for t in np.linspace(0.80, 0.56, 12)]
            F.hilo(o, lin, 0.0014, "cuero", 5, mezcla(c, "#000000", 0.1), 1); F.puntadas(o, [(x, y, z + 0.0016) for x, y, z in lin], "cuero", mezcla(c, "#e8d6b0", 0.45), 0.003, 0.0048, 0.0010)


@rcm("zapatos_caballero", "Zapatos y mocasines de piel", "repisa baja del vestidor", 1700)
def zapatos_caballero(o):
    for x, c, g in ((-0.17, "#7a4e30", 3), (0.05, "#34383e", -2)):
        for s in (0, 1):
            with o.en(x + s * 0.1, 0.006 * s, 0, rz=(g + 4) * (1 if s else -1)): _zapato(o, 0.29, c, 1 if s else -1)


@rcm("sandalias_dama", "Alpargatas de cuña y sandalias", "repisa baja del vestidor", 1100)
def sandalias_dama(o):
    for s in (0, 1):
        pie = 1 if s else -1
        with o.en(-0.14 + s * 0.09, 0, 0, rz=3 * pie):                                  # alpargata: cuña de yute, puntera y talonera de lona, listón
            L, W = 0.235, 0.035; cu = lambda t: 0.012 + 0.058 * (0.5 + 0.5 * math.cos(PI * min(1, max(0, (t - 0.10) / 0.62)))); n = 18 if o.fino else 7; ts = [0.5 - 0.5 * math.cos(PI * i / n) for i in range(n + 1)]
            ring = [(1, t) for t in ts] + [(-1, t) for t in ts[::-1][1:-1]]; m = len(ring); capas = 9 if o.fino else 1; P = []
            for k in range(capas * 2 if o.fino else 2):
                q = (k // 2 + (k % 2) * 0.96 + 0.0) / capas if o.fino else k
                for s_, t in ring: w, cx = _planta(t, W, L, pie); b = 1 + (0.012 if o.fino else 0); P.append((s_ * w * b + cx, (t - 0.5) * L * b, cu(t) * q))
            filas = len(P) // m; T = [z for r in range(filas - 1) for i in range(m) for j in [(i + 1) % m] for z in ((r * m + i, r * m + j, (r + 1) * m + j), (r * m + i, (r + 1) * m + j, (r + 1) * m + i))]
            o.malla(np.array(P), np.array(T), "mimbre", "#bf9d68", 30)
            if o.fino:
                for r in range(capas):
                    for q in (0.5,): o.tubo([(s_ * _planta(t, W, L, pie)[0] * 1.015 + _planta(t, W, L, pie)[1], (t - 0.5) * L * 1.015, cu(t) * (r + q) / capas) for s_, t in ring], 0.0036, "mimbre", 3, ("#c7a672", "#b08c56")[r % 2], cerrado=True, liso_ya=True)
            _suela(o, W * 0.97, L * 0.98, 0.0, 0.0022, "cuero", "#d8c4a0", pie, cu)
            def emp(u, v, a, b, h):
                t = a + (b - a) * v; w, cx = _planta(t, W * 1.01, L, pie); an = PI * u; return (w * math.cos(an) + cx, (t - 0.5) * L, cu(t) + h * math.sin(an) ** 0.7 * (1 - 0.55 * v ** 3))
            F.tela(o, lambda u, v: emp(u, v, 0.60, 0.985, 0.032), np.linspace(0, 1, 21 if o.fino else 7), np.linspace(0, 1, 13) if o.fino else [0, 0.5, 0.85, 1], "textil", lambda u, v: mezcla("#b56c52", "#000000", 0.12 * v), voltea=False)
            F.tela(o, lambda u, v: (lambda t, w, cx, an: (w * math.cos(an) + cx, (t - 0.5) * L, cu(t) + 0.040 * v))(*(lambda t: (t, *_planta(t, W * 1.01, L, pie), 0 if u < 0.5 else PI))(0.0008 + 0.20 * abs(2 * u - 1) ** 1.6)), np.linspace(0, 1, 21 if o.fino else 7), (0, 1), "textil", "#b56c52")
            if o.fino:                                                                  # la tira que rodea el tobillo, con su hebilla
                za = cu(0.1) + 0.036; F.hilo(o, [(0, -0.1205, za), (-0.022, -0.110, za), (-0.0315, -0.080, za + 0.002), (-0.0270, -0.045, za + 0.005), (0, -0.028, za + 0.007), (0.0270, -0.045, za + 0.005), (0.0315, -0.080, za + 0.002), (0.022, -0.110, za)], 0.0056, "textil", 8, "#c98a70", 1, cerrado=True, aplasta=0.3)
                with o.en(pie * 0.0325, -0.072, za + 0.0026, ry=90): F.aro(o, 0.0058, 0.0009, "laton", 14, 4)
            else: F.hilo(o, [(-0.026, -0.075, cu(0.18) + 0.036), (-0.030, -0.045, cu(0.3) + 0.052), (0.0, -0.022, cu(0.4) + 0.064), (0.030, -0.045, cu(0.3) + 0.052), (0.026, -0.075, cu(0.18) + 0.036)], 0.0052, "textil", 4, "#c98a70", 1, aplasta=0.3)
        with o.en(0.09 + s * 0.09, 0, 0, rz=3 * pie):                                   # sandalia plana de tiras
            _suela(o, 0.036, 0.25, 0.0, 0.0065, "cuero", "#6f4a30", pie); _suela(o, 0.0345, 0.244, 0.0065, 0.0022, "cuero", "#c39468", pie)
            cx = lambda t: _planta(t, 0.036, 0.25, pie)
            for a, b, h in ((0.80, 0.62, 0.026), (0.66, 0.78, 0.030), (0.48, 0.52, 0.044)):
                (w0, c0), (w1, c1) = cx(a), cx(b)
                F.hilo(o, [(-w0 + c0, (a - 0.5) * 0.25, 0.007), (-w0 * 0.80 + c0, (a - 0.5) * 0.25, 0.007 + h * 0.62), ((c0 + c1) / 2, ((a + b) / 2 - 0.5) * 0.25, 0.007 + h), (w1 * 0.80 + c1, (b - 0.5) * 0.25, 0.007 + h * 0.62), (w1 + c1, (b - 0.5) * 0.25, 0.007)], 0.0062, "cuero", 9 if o.fino else 4, "#a9764c", 1, tapas=False, aplasta=0.22)
            with o.en(cx(0.5)[1], 0.0, 0.0505): F.torno(o, [(0.0062, 0), (0.0062, 0.0014), (0.0045, 0.0020), (0, 0.0020)], "laton", 8)


@rcm("sombrereras", "Dos sombrereras apiladas", "entrepaño alto del vestidor", 520)
def sombrereras(o):
    for r, z, h, c, t, k in ((0.19, 0, 0.17, "#ddd3c0", "#33464f", 0), (0.16, 0.1905, 0.14, "#93a398", "#ddd3c0", 1)):
        with o.en(0.004 * k, -0.003 * k, z, rz=35 * k):
            _cuerpo(o, [(r - 0.003, 0), (r, 0.0015), (r, h - 0.02)], "papel", 28, c)
            _cuerpo(o, [(r + 0.0020, h - 0.020), (r + 0.0045, h - 0.0185), (r + 0.0045, h + 0.0165), (r + 0.0025, h + 0.0195), (r - 0.002, h + 0.0205), (0, h + 0.0208)], "papel", 28, t)
            m = 40 if o.fino else 0                                                     # listón cruzado con su moño
            for g in (0, 90):
                with o.en(0, 0, 0, rz=g):
                    P = [(x, y, zz) for x, zz in ((-(r + 0.0012), 0.002), (-(r + 0.0012), h - 0.021), (-(r + 0.0058), h - 0.020), (-(r + 0.0058), h + 0.0195), (-(r + 0.001), h + 0.0218), (0, h + 0.0220), (r + 0.001, h + 0.0218), (r + 0.0058, h + 0.0195), (r + 0.0058, h - 0.020), (r + 0.0012, h - 0.021), (r + 0.0012, 0.002)) for y in (-0.010, 0.010)]
                    o.malla(np.array(P), np.array([q for i in range(10) for a in [2 * i] for q in ((a, a + 3, a + 1), (a, a + 2, a + 3))]), "seda", "#b08a5e", 30)
            with o.en(0, 0, h + 0.0222, rz=45):
                for s in (-1, 1):
                    if o.fino:
                        lz = lambda u, v, s=s: (s * 0.056 * math.sin(PI * u) ** 0.85, (v - 0.5) * 0.020 * (0.45 + 0.75 * math.sin(PI * u)) + 0.010 * s * math.sin(PI * u), 0.0125 + 0.0125 * math.sin(2 * PI * u) + 0.002 * math.sin(v * 6))
                        for al in (False, True): F.tela(o, lz, np.linspace(0, 1, 25), np.linspace(0, 1, 5), "seda", "#b08a5e" if al else mezcla("#b08a5e", "#000000", 0.18), voltea=al)
                    else: F.tela(o, lambda u, v, s=s: (s * 0.052 * math.sin(PI * u) ** 0.8, 0.018 * math.cos(PI * u) * 0.3 + (v - 0.5) * 0.020 * (0.5 + math.sin(PI * u)), 0.003 + 0.024 * u * (1.15 - u) * 2.2), np.linspace(0, 1, 13 if o.fino else 5), (0, 1), "seda", "#b08a5e")
                    F.tela(o, lambda u, v, s=s: (s * (0.006 + 0.062 * u), (v - 0.5) * 0.019 - 0.030 * u, 0.004 * (1 - u) + 0.0012 + 0.005 * math.sin(u * 7) * u), np.linspace(0, 1, 9 if o.fino else 3), (0, 1), "seda", mezcla("#b08a5e", "#000000", 0.08))
                with o.en(0, 0, 0.0005): o.esfera(0.0095, "seda", 7, 5, "#b08a5e", sz=0.8)


@rcm("bolso_mano", "Bolso de piel y mascada", "vestidor y consola", 900)
def bolso_mano(o):
    """Bolsa de asa con base ancha, laterales que se hunden, solapa, herraje torneado y una mascada de seda amarrada al asa."""
    c, osc = "#8f5b3a", "#5a3a26"; H = 0.2
    def f(u, v):
        a = 2 * PI * u; w = 0.130 - 0.030 * v ** 1.6; d = 0.054 * (1 - 0.62 * v ** 1.5); n = 0.30 + 0.12 * v; x, y = math.copysign(abs(math.cos(a)) ** n, math.cos(a)) * w, math.copysign(abs(math.sin(a)) ** (n * 1.1), math.sin(a)) * d
        x -= math.copysign(1, x) * 0.016 * math.exp(-(y / 0.018) ** 2) * v * (abs(x) > w * 0.8); y += 0.003 * math.sin(x * 34) * v * (1 - v) * 4 * (1 if y > 0 else -1)
        return (x, y, 0.004 + H * v)
    us = np.linspace(0, 1, 65 if o.fino else 17); vs = [0, 0.02, 0.06] + list(np.linspace(0.12, 1, 14)) if o.fino else [0, 0.05, 1]
    F.tela(o, lambda u, v: (lambda p: (p[0] * (0.965 if v == 0 else 1), p[1] * (0.93 if v == 0 else 1), p[2] - (0.004 if v == 0 else 0)))(f(u, v)), us, vs, "cuero", lambda u, v: mezcla(c, osc, 0.45 * max(0, 1 - v * 9) + 0.10 * v))
    F.tela(o, lambda u, v: (lambda p: (p[0] * (1 - 0.98 * v), p[1] * (1 - 0.98 * v), p[2] - 0.010 * v))(f(u, 1.0)), us, (0, 0.5, 1) if o.fino else (0, 1), "cuero", lambda u, v: mezcla(c, "#1a100a", 0.75 * v))
    sol = (lambda u, v: (lambda x, t: (x * 0.80 * (1 - 0.07 * max(0.0, 1 - t * 9) ** 2), (0.022 - 0.045 * (1 - min(1, t * 4)) if t < 0.25 else 0.0245 + (f(0.25, 1.0 - 0.60 * (t - 0.25) / 0.75)[1] - 0.0205) * 1.0 + 0.0), (H + 0.0095 - (0.012 * max(0.0, 1 - t * 9) if o.fino else 0) if t < 0.25 else H + 0.0095 - (0.118 * (t - 0.25) / 0.75) * (1 - 0.30 * abs(x / 0.098) ** 2.5))))((2 * u - 1) * (0.100 + 0.010 * v), v))
    F.tela(o, sol, np.linspace(0, 1, 25 if o.fino else 7), np.linspace(0, 1, 17 if o.fino else 6), "cuero", mezcla(c, "#ffffff", 0.05), voltea=True)      # la solapa
    if o.fino: F.hilo(o, [sol(0, v) for v in np.linspace(0.27, 1, 9)] + [sol(u, 1) for u in np.linspace(0.06, 0.94, 14)] + [sol(1, v) for v in np.linspace(1, 0.27, 9)], 0.0013, "cuero", 4, osc, 1)      # su canto ribeteado
    with o.en(0, 0.0565, 0.100, rx=-90):                                                # broche de media vuelta
        F.bloque(o, 0.030, 0.022, 0.0028, 0.005, "laton", None, 0.0009, 2)
        with o.en(0, 0, 0.0026): F.torno(o, [(0.0046, 0), (0.0046, 0.004), (0, 0.0045)], "laton", 8) if o.fino else None
        with o.en(0, 0, 0.0065): F.bloque(o, 0.017, 0.0062, 0.0030, 0.003, "laton", None, 0.0010, 2)
    for s in (-1, 1):
        with o.en(s * 0.068, 0.0, H + 0.0095): F.aro(o, 0.0095, 0.0019, "laton", 10, 4, de_pie=True)
    F.hilo(o, [(-0.068, 0, H + 0.016), (-0.070, 0, H + 0.040), (-0.056, 0, H + 0.090), (-0.022, 0, H + 0.116), (0.022, 0, H + 0.116), (0.056, 0, H + 0.090), (0.070, 0, H + 0.040), (0.068, 0, H + 0.016)], [0.0048, 0.0062, 0.0068, 0.0068, 0.0068, 0.0068, 0.0062, 0.0048], "cuero", 6, osc, 1)
    se = ("#d8c6a4", "#33586a", "#b5684a")                                               # la mascada: nudo y dos puntas que ondean
    with o.en(0.066, 0.002, H + 0.060):
        o.esfera(0.013, "seda", 9, 6, se[0], sx=1.0, sy=0.9, sz=0.85, z=0)
        for g, L, k in ((20, 0.145, 0), (62, 0.105, 1)):
            with o.en(rz=0 if o.fino else g):
                def cae(p, g=math.radians(g), k=k):                                          # de cerca descansa sobre la solapa, no la atraviesa
                    if not o.fino: return p
                    x, y, z = p[0] * math.cos(g) - p[1] * math.sin(g), p[0] * math.sin(g) + p[1] * math.cos(g), p[2]; al = H + 0.060 + z
                    q = min(1.0, max(0.0, (H + 0.034 - al) / 0.026)); y = y * (1 - q) + q * (0.0105 + f(0.25, max(0.0, min(1.0, (al - 0.004) / H)))[1] + 0.0085 * k + 0.24 * y + 0.0012 * math.sin(x * 210 + z * 30))
                    return (x, y, z)
                F.tela(o, lambda u, v, L=L, k=k: cae(((2 * u - 1) * (0.006 + 0.030 * v ** 0.8) + 0.004 * math.sin(v * 7 + k), 0.010 + 0.022 * math.sin(PI * min(1, v * 0.62)) + 0.007 * math.sin((2 * u - 1) * 6 + v * 5) * v, -L * v - 0.010 * (2 * u - 1) * v)), np.linspace(0, 1, 17 if o.fino else 5), F.franjas(12 if o.fino else 4, (0.80, 0.90)), "seda", lambda u, v: se[1] if v > 0.90 else se[2] if v > 0.80 else se[0])
    if o.fino:
        F.puntadas(o, [f(u, 0.05) for u in np.linspace(0.02, 0.48, 40)], "cuero", "#d9c39a", 0.003, 0.005, 0.0009, 0.0006, (0, 1, 0))
        with o.en(-0.070, 0.006, H + 0.020, rx=8, rz=10):
            with o.en(0, 0, -0.062, rx=90): F.bloque(o, 0.028, 0.050, 0.0025, 0.004, "cuero", osc, 0.0008, 2, fondo=True)


@rcm("telescopio", "Telescopio de latón y nogal en trípode", "balcón de la recámara y azotea", 1120)
def telescopio(o):
    for i in range(3):
        a = i * 2.094 + 0.5; x, y = math.cos(a), math.sin(a)
        for s in (-1, 1): o.tubo([(0.030 * x - s * 0.017 * y, 0.030 * y + s * 0.017 * x, 1.115), (0.240 * x - s * 0.014 * y, 0.240 * y + s * 0.014 * x, 0.52)], 0.0092, "madera_obj", 5, "nogal")
        F.hilo(o, [(0.205 * x, 0.205 * y, 0.62), (0.31 * x, 0.31 * y, 0.32), (0.418 * x, 0.418 * y, 0.012), (0.422 * x, 0.422 * y, 0.0)], [0.0115, 0.0105, 0.0090, 0.0035], "madera_obj", 6, "nogal", 1)
        with o.en(0.236 * x, 0.236 * y, 0.53, rz=math.degrees(a), ry=-19.5): F.bloque(o, 0.026, 0.050, 0.020, 0.005, "laton", None, 0.003, 1, fondo=True)
        o.tubo([(0.016 * x, 0.016 * y, 0.545), (0.226 * x, 0.226 * y, 0.545)], 0.0034, "laton", 4)
        with o.en(0.396 * x, 0.396 * y, 0.066, rz=math.degrees(a), ry=-19.0) if o.fino else o.en(): None if not o.fino else o.cilindro(0.0118, 0.022, "laton", 9, bisel=0.002)
    _cuerpo(o, [(0.017, 0.530), (0.021, 0.533), (0.021, 0.557), (0.017, 0.560), (0, 0.561)], "laton", 10)
    _cuerpo(o, [(0.034, 1.085), (0.046, 1.092), (0.051, 1.108), (0.051, 1.128), (0.040, 1.142), (0.020, 1.152), (0.017, 1.170), (0.017, 1.215), (0.024, 1.222), (0.024, 1.236)], "laton", 14)
    for s in (-1, 1): F.hilo(o, [(s * 0.012, 0, 1.232), (s * 0.052, 0, 1.240), (s * 0.058, 0, 1.262), (s * 0.058, 0, 1.284)], [0.0080, 0.0070, 0.0065, 0.0085], "laton", 5, n=1)
    with o.en(0, 0, 1.28, rx=-68):
        for s in (-1, 1):
            with o.en(s * 0.052, 0, 0, ry=90 * s): F.torno(o, [(0.013, -0.006), (0.013, 0.008), (0.010, 0.012), (0, 0.0125)], "laton", 10)
        with o.en(0, 0, -0.42):
            _cuerpo(o, [(0, 0.004), (0.012, 0.004), (0.0165, 0), (0.0205, 0.003), (0.0195, 0.018), (0.0175, 0.024), (0.0175, 0.068), (0.0235, 0.072), (0.0235, 0.078), (0.0215, 0.080), (0.0215, 0.138), (0.0300, 0.142), (0.0300, 0.150), (0.0275, 0.152), (0.0275, 0.196), (0.0440, 0.204), (0.0490, 0.209), (0.0490, 0.222), (0.0460, 0.225)], "laton", 18, suave=40)
            _cuerpo(o, [(0.0460, 0.222), (0.0460, 0.782)], "madera_obj", 18, "nogal")
            _cuerpo(o, [(0.0460, 0.778), (0.0490, 0.781), (0.0490, 0.794), (0.0465, 0.797), (0.0465, 0.852), (0.0540, 0.858), (0.0560, 0.862), (0.0560, 0.970), (0.0575, 0.973), (0.0575, 0.979), (0.0545, 0.981), (0.0525, 0.976), (0.0515, 0.930)], "laton", 18, suave=40)
            with o.en(0, 0, 0.928): F.torno(o, [(0.0518, 0), (0.030, 0.004), (0, 0.0052)], "vidrio_oscuro", 16, suave=180)
            with o.en(0, -0.076, 0.20):                                                 # el buscador
                _cuerpo(o, [(0, 0), (0.0085, 0.001), (0.0105, 0.004), (0.0088, 0.020), (0.0088, 0.150), (0.0125, 0.160), (0.0125, 0.196), (0.0110, 0.198), (0.0105, 0.185), (0, 0.186)], "laton", 10)
                for z in (0.045, 0.130): F.hilo(o, [(0, 0.006, z), (0, 0.030, z)], 0.0036, "laton", 5); 
            for s in (-1, 1):
                with o.en(s * 0.026, 0, 0.112, ry=90 * s): F.torno(o, [(0.0045, -0.006), (0.0045, 0.006), (0.0105, 0.007), (0.0110, 0.016), (0.0095, 0.018), (0, 0.018)], "laton", 9)


@rcm("binoculares", "Binoculares marinos con correa", "balcón y azotea", 1000)
def binoculares(o):
    for s in (-1, 1):
        with o.en(s * 0.036, 0, 0):
            _cuerpo(o, [(0.0215, 0.006), (0.0255, 0.0012), (0.0285, 0), (0.0298, 0.003), (0.0298, 0.013), (0.0275, 0.017), (0.0265, 0.040), (0.0215, 0.066), (0.0205, 0.072)], "cuero", 15, "#2f2d2b", 40)
            with o.en(0, 0, 0.0065): F.torno(o, [(0, 0.004), (0.012, 0.0032), (0.0216, 0)][::-1], "vidrio_oscuro", 13)
            _cuerpo(o, [(0.0208, 0.071), (0.0232, 0.073), (0.0232, 0.078), (0.0212, 0.080)], "laton", 14)
            _cuerpo(o, [(0.0205, 0.079), (0.0205, 0.097), (0.0190, 0.100), (0.0165, 0.102), (0.0165, 0.112), (0.0195, 0.116), (0.0200, 0.126), (0.0180, 0.129), (0.0125, 0.127), (0.0110, 0.121), (0, 0.1205)], "satinado", 13, "#1f1f21")
            if o.fino:
                for z in (0.0165, 0.0665):
                    with o.en(0, 0, z): F.aro(o, 0.0278 if z < 0.03 else 0.0216, 0.0009, "laton", 18, 4)
    for z, h in ((0.024, 0.012), (0.082, 0.010)):                                       # los puentes y la rueda de enfoque
        with o.en(0, 0, z): F.bloque(o, 0.040, 0.016, h, 0.004, "satinado", "#1f1f21", 0.0022, 1, fondo=True)
    with o.en(0, 0, 0.030): F.torno(o, [(0.0060, 0), (0.0060, 0.018), (0.0100, 0.020), (0.0104, 0.022), (0.0104, 0.038), (0.0100, 0.040), (0.0056, 0.042), (0.0056, 0.066)], "laton", 10)
    if o.fino:                                                                          # de dónde cuelga la correa: perno y argolla de cada lado
        for s in (-1, 1):
            with o.en(s * 0.0565, 0, 0.086, ry=90 * s): F.torno(o, [(0.0034, -0.002), (0.0034, 0.0016), (0.0018, 0.0022), (0.0018, 0.0040), (0.0030, 0.0052), (0, 0.0062)], "laton", 12)
            with o.en(s * 0.0600, 0, 0.0815, rz=90): F.aro(o, 0.0056, 0.0009, "laton", 16, 5, de_pie=True)
    F.hilo(o, [(-0.062, 0, 0.088) if not o.fino else (-0.0606, 0, 0.0765), (-0.076, 0.006, 0.070), (-0.092, 0.022, 0.028), (-0.096, 0.050, 0.0040), (-0.066, 0.088, 0.0030), (-0.010, 0.102, 0.0030), (0.040, 0.092, 0.0048), (0.082, 0.070, 0.0030), (0.102, 0.040, 0.0045), (0.090, 0.016, 0.030), (0.074, 0.005, 0.070), (0.062, 0, 0.088) if not o.fino else (0.0606, 0, 0.0765)], 0.0060, "cuero", 4, "#6a452c", 1, aplasta=0.26)


@rcm("escalera_toallas", "Escalera de teca con toallas", "recargada en el muro del baño", 840, None)
def escalera_toallas(o):
    for s in (-1, 1): F.hilo(o, [(s * 0.25, 0.32, 0.0), (s * 0.25, 0.318, 0.010), (s * 0.231, 0.032, 1.742), (s * 0.230, 0.030, 1.752)], [0.0150, 0.0175, 0.0165, 0.0135], "madera_obj", 7, "teca", 1)
    for i in range(5):
        t = 0.16 + i * 0.18
        with o.en(0, 0.32 - 0.29 * t, 1.75 * t, ry=90):
            with o.en(0, 0, -0.245): F.torno(o, [(0.0095, 0), (0.0120, 0.03), (0.0128, 0.245), (0.0120, 0.46), (0.0095, 0.49)], "madera_obj", 7, "teca")
    for i, (t, c, w, a, b, k) in enumerate(((0.88, "#efece4", 0.4, 0.46, 0.33, 0), (0.52, "#c3d0c8", 0.34, 0.42, 0.30, 2))):
        with o.en(0, 0.32 - 0.29 * t, 1.75 * t):
            _toalla(o, w, a, b, c, 0.0175, k)


def _toalla(o, ancho, larga, corta, c, R, k=0, mat="rizo"):
    """Toalla echada sobre un barrote (origen = eje del barrote, corre en X): dos caídas, pliegues suaves, cenefa tejida y orilla cosida."""
    L = larga + corta + PI * R; g = 0.006
    def f(u, v, lado=1):
        s = v * L - corta; e = 2 * u - 1; q = R + (g / 2) * lado
        if s < 0: y, z, t, sg = -q, s, -s / corta, -1
        elif s < PI * R: b = s / R; y, z, t, sg = -q * math.cos(b), q * math.sin(b), 0.0, 0
        else: y, z, t, sg = q, -(s - PI * R), (s - PI * R) / larga, 1
        on = (0.0075 * math.sin(e * 4.6 + k) + 0.0035 * math.sin(e * 9.5 + k * 2)) * min(1, t * 1.5) + 0.003 * t
        return (e * ancho / 2 * (0.94 + 0.06 * min(1, t * 1.5)) + 0.003 * math.sin(v * 9 + k), y + sg * max(-R * 0.55, on), z + 0.007 * e * t * sg)
    cen = [q / L for q in (0.050, 0.078)]; cortes = cen + [1 - q for q in cen]; us = np.linspace(0, 1, 25 if o.fino else 6); vs = F.franjas(34 if o.fino else 7, cortes)
    tono = lambda u, v: mezcla(c, "#7a7a70", 0.16) if cen[0] < min(v, 1 - v) < cen[1] else c
    F.tela(o, lambda u, v: f(u, v), us, vs, mat, tono, voltea=True); 
    if o.fino: F.tela(o, lambda u, v: f(u, v, -1), us[::2], np.linspace(0, 1, 18), mat, c)
    for v in (0.0, 1.0): o.tubo([f(u, v, 0) for u in us], g * 0.56, mat, 4 if o.fino else 3, mezcla(c, "#000000", 0.05))
    for u in (0.0, 1.0): o.tubo([f(u, v, 0) for v in (np.linspace(0, 1, 40) if o.fino else vs[::2])], g * 0.50, mat, 4 if o.fino else 3, mezcla(c, "#000000", 0.04))


@rcm("banca_teca", "Banca de teca para el baño", "junto a la tina o la regadera", 420, (0.7, 0.32, 0.44))
def banca_teca(o):
    for i in range(5):
        with o.en(0, -0.13 + i * 0.065, 0.415): F.bloque(o, 0.7, 0.056, 0.025, 0.004, "madera_obj", ("teca", "#b5824e", "teca", "#bb8a58", "teca")[i], 0.004, 1, fondo=True)
    for s in (-1, 1):
        for y in (-0.115, 0.115):
            with o.en(s * 0.29, y, 0): F.apila(o, [(0.034, 0.034, 0.004, 0), (0.036, 0.036, 0.005, 0.003), (0.046, 0.046, 0.006, 0.360), (0.046, 0.046, 0.006, 0.415)], "madera_obj", "teca", 1, tapa=False)
        with o.en(s * 0.29, 0, 0.350): F.bloque(o, 0.030, 0.20, 0.060, 0.004, "madera_obj", "teca", 0.003, 1)
        with o.en(s * 0.29, 0, 0.115): F.bloque(o, 0.026, 0.20, 0.030, 0.004, "madera_obj", "teca", 0.003, 1, fondo=True)
    for y in (-0.075, -0.0375, 0, 0.0375, 0.075) if o.fino else (-0.06, 0.0, 0.06):
        with o.en(0, y, 0.144): F.bloque(o, 0.60, 0.024 if o.fino else 0.042, 0.014, 0.003, "madera_obj", "teca", 0.003, 1, fondo=True)
    if o.fino:
        for i in range(5):
            for x in (-0.29, 0.29):
                with o.en(x, -0.13 + i * 0.065, 0.4398): F.torno(o, [(0.0048, 0), (0.0045, 0.0005), (0, 0.0006)], "madera_obj", 8, "#6a4526")


# ── Villa Horizonte: oficina, piano y cine ──────────────────────────────────────────────────────────────────
hor = _cosa("oficina, música y cine")


@hor("partitura", "Partitura abierta", "atril del piano", 160, None)
def partitura(o):
    u0, v0, u1, v1 = ATLAS.uv("hojas_vals"); m = 9 if o.fino else 4
    with o.en(0, 0, 0, rx=14):
        for s in (-1, 1):                                                               # dos hojas que se abomban y se despegan del lomo
            f = lambda x, z, d=0.0, s=s: (s * x, 0.004 + 0.012 * math.sin(PI * min(1, x / 0.23) ** 0.7) + (0.006 * (x / 0.23) ** 3 * (z / 0.3)) - d, z)
            xs = [0.23 * (i / m) ** 1.4 for i in range(m + 1)]; P = [f(x, z) for z in (0, 0.15, 0.30) for x in xs]; U = [((u0 + u1) / 2 - s * (u1 - u0) / 2 * x / 0.23, v1 - (v1 - v0) * z / 0.3) for z in (0, 0.15, 0.30) for x in xs]; q = m + 1
            T = np.array([t for k in range(2) for i in range(m) for w in [k * q + i] for t in ((w, w + q + 1, w + 1), (w, w + q, w + q + 1))]); T = T if s > 0 else T[:, [0, 2, 1]]
            o.malla(np.array(P), T, IMP, None, 180, np.array(U))
            for d in (0.0012, 0.0026, 0.0040) if o.fino else (0.003,): o.malla(np.array([f(x, z, d) for z in (0.0015 * d * 500, 0.3 - 0.002) for x in xs]), T[:2 * m], "papel", "#e6dcc6", 180)


@hor("metronomo", "Metrónomo de nogal", "sobre el piano", 420)
def metronomo(o):
    F.apila(o, [(0.112, 0.104, 0.004, 0.004), (0.118, 0.110, 0.006, 0.007), (0.118, 0.110, 0.006, 0.016), (0.110, 0.102, 0.004, 0.020), (0.044, 0.040, 0.004, 0.196, 0, -0.003), (0.050, 0.046, 0.005, 0.199, 0, -0.003), (0.050, 0.046, 0.005, 0.205, 0, -0.003), (0.030, 0.026, 0.004, 0.213, 0, -0.003)], "madera_obj", "nogal", 1, suave=25)
    an = lambda z: 0.0515 - 0.0345 * (z - 0.02) / 0.176
    o.malla([(-0.036, an(0.030) + 0.0008, 0.030), (0.036, an(0.030) + 0.0008, 0.030), (0.0125, an(0.188) + 0.0008, 0.188), (-0.0125, an(0.188) + 0.0008, 0.188)], [(0, 2, 1), (0, 3, 2)], "satinado", "#2b2320", 0)
    o.malla([(-0.010, an(0.034) + 0.0013, 0.034), (0.010, an(0.034) + 0.0013, 0.034), (0.0062, an(0.184) + 0.0013, 0.184), (-0.0062, an(0.184) + 0.0013, 0.184)], [(0, 2, 1), (0, 3, 2)], "laton", None, 0)
    for k in range(18 if o.fino else 6):
        z = 0.050 + (0.128 / (17 if o.fino else 5)) * k
        with o.en(0, an(z) + 0.0018, z): o.caja(0.0085 if k % 3 else 0.012, 0.0003, 0.0008, "satinado", "#2b2320")
    with o.en(0.0, an(0.03) + 0.004, 0.026, rx=11.1, ry=14):
        o.cilindro(0.0014, 0.172, "acero_pulido", 5)
        with o.en(0, 0, 0.098): F.apila(o, [(0.012, 0.006, 0.0015, 0), (0.020, 0.0075, 0.0018, 0.013), (0.019, 0.0068, 0.0015, 0.0165)], "laton", None, 1, fondo=True)
    for s in (-1, 1):
        for y in (-0.04, 0.04):
            with o.en(s * 0.045, y, 0): o.cilindro(0.0062, 0.0045, "laton", 8)
    with o.en(0.054, -0.01, 0.055, ry=79): F.torno(o, [(0.0028, 0), (0.0028, 0.010), (0.0060, 0.011), (0.0060, 0.014), (0, 0.0145)], "laton", 8)


@hor("palomitas", "Caja de palomitas", "mesa entre butacas del cine", 900)
def palomitas(o):
    w0, w1, h = 0.05, 0.065, 0.17; u0, v0, u1, v1 = ATLAS.uv("bote_palomitas"); m = 8 if o.fino else 3
    for k in range(4):                                                                  # cartón con orilla ondulada; por dentro, blanco
        with o.en(0, 0, 0, rz=90 * k):
            alto = lambda t: h + 0.007 * math.sin(PI * t) ** 0.6; ts = [i / m for i in range(m + 1)]
            P = [(-(w0 + (w1 - w0) * z) + 2 * (w0 + (w1 - w0) * z) * t, w0 + (w1 - w0) * z, z * alto(t)) for z in (0, 1) for t in ts]; U = [(u1 - (u1 - u0) * t, v1 - (v1 - v0) * z) for z in (0, 1) for t in ts]; q = m + 1
            T = np.array([t for i in range(m) for t in ((i, q + i + 1, i + 1), (i, q + i, q + i + 1))]); o.malla(np.array(P), T, IMP, None, 0, np.array(U))
            o.malla(np.array([(x, y - 0.0012, z) for x, y, z in P]), T[:, [0, 2, 1]], "papel", "#f1ebdd", 0)
            if o.fino: o.tubo([(w0, w0, 0), (w1, w1, h)], 0.0007, "papel", 4, "#9a2420", tapas=False)      # el doblez de la esquina
    n = 36 if o.fino else 14
    for i in range(n):                                                                  # cada una reventó a su modo: tres o cuatro lóbulos y su cascarita
        a, r = i * 2.39996, 0.048 * math.sqrt((i + 0.4) / n); z = h - 0.008 + 0.034 * (1 - (r / 0.056) ** 2); c = mezcla("#f1e4bd", "#fbf6e6", F.azar(i))
        with o.en(r * math.cos(a), r * math.sin(a), z, rz=i * 71, rx=60 * (F.azar(i, 1) - 0.5)):
            if not o.fino:
                o.esfera(0.0135 + 0.003 * F.azar(i, 2), "comida", 5, 3, c, sz=0.8, z=0); continue
            for k in range(4): 
                b = k * 1.7 + i; g = 0.0068 + 0.0022 * F.azar(i, k + 3)
                with o.en(0.0062 * math.cos(b), 0.0062 * math.sin(b), 0.003 * math.sin(k * 2.2 + i)): o.esfera(g, "comida", 4, 3, mezcla(c, "#e6c878", 0.25 * F.azar(i, k)), sz=0.9, z=0)
            with o.en(0, 0, 0.0052): o.esfera(0.0026, "comida", 4, 3, "#c98a3a", z=0)


@hor("proyector", "Proyector de cine en su repisa", "muro trasero del cine", 720)
def proyector(o):
    c = "#28282b"
    F.apila(o, [(0.392, 0.332, 0.034, 0.008), (0.412, 0.352, 0.044, 0.016), (0.42, 0.36, 0.048, 0.036), (0.42, 0.36, 0.048, 0.098), (0.408, 0.348, 0.042, 0.122), (0.380, 0.320, 0.030, 0.130)], "satinado", c, 3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            with o.en(sx * 0.16, sy * 0.13, 0): o.cilindro(0.014, 0.012, "satinado", 9, "#141416")
    with o.en(-0.09, 0.166, 0.068, rx=-90):                                             # lente: barril, anillos y cristales con reflejo
        _cuerpo(o, [(0.056, 0), (0.058, 0.014), (0.055, 0.018), (0.050, 0.018), (0.050, 0.040), (0.048, 0.044), (0.0445, 0.044), (0.0425, 0.036), (0.0385, 0.026)], "satinado", 22, "#3a3a3e")
        with o.en(0, 0, 0.022): F.aro(o, 0.0512, 0.0016, "laton", 22, 4)
        with o.en(0, 0, 0.024): F.torno(o, [(0.0390, 0), (0.024, 0.0048), (0, 0.0066)], "vidrio_oscuro", 18, suave=180)
        with o.en(0, 0, 0.0312): F.torno(o, [(0.014 if not o.fino else 0.0045, -0.0004), (0, 0.0006)], "luz_pantalla", 13, "#cfe0ff" if not o.fino else "#5a6a9a")
    for i in range(12 if o.fino else 6):
        with o.en(0.055 + i * (0.0105 if o.fino else 0.021), 0.1803, 0.040): o.caja(0.0055 if o.fino else 0.011, 0.0008, 0.050, "satinado", "#0c0c0e")
    with o.en(0.15, 0.10, 0.1301):
        for i in range(3):
            with o.en(-i * 0.026, 0, 0): F.torno(o, [(0.0078, 0), (0.0074, 0.0010), (0, 0.0013)], "satinado", 9, "#4a4a4e")
    with o.en(0.118, 0.1806, 0.100): o.caja(0.036, 0.0006, 0.005, "laton")
    if o.fino:
        o.tubo([(x, y, 0.1015) for x, y in rect_redondo(0.4175, 0.3575, 0.047, 7)], 0.0010, "satinado", 4, "#0c0c0e", cerrado=True)      # la junta de la tapa
        with o.en(0.02, 0.166, 0.112, rx=-90): F.torno(o, [(0.0046, 0.013), (0.0046, 0.0162), (0, 0.0168)], "vidrio_oscuro", 10)
        for i in range(14):                                                             # rejillas de los costados
            for s in (-1, 1):
                with o.en(s * 0.2101, -0.090 + i * 0.0135, 0.046): o.caja(0.0006, 0.0060, 0.042, "satinado", "#0c0c0e")
        for i, (w, h) in enumerate(((0.016, 0.006), (0.016, 0.006), (0.010, 0.010), (0.020, 0.013))):      # conexiones atrás
            with o.en(-0.06 + i * 0.036, -0.1802, 0.056): o.caja(w, 0.0008, h, "satinado", "#0a0a0c")


@hor("cobija_cine", "Cobija doblada y cojín para la función", "butacas del cine", 620)
def cobija_cine(o):
    """Cobija de lana en tres dobleces, con su ribete, y encima un cojín acostado."""
    c = "#7c3f38"; z = 0.0; g = 0.026
    for i in range(3):
        def f(u, v, i=i):
            y = (v - 0.5) * 0.30; e = math.sqrt(max(0.0, 1 - max(0.0, (abs(y) - 0.136) / 0.0142) ** 2)); q = 4 * u
            if q < 1.5: x, s = 0.196 - q / 1.5 * 0.384, 1.0
            elif q < 2.5: b = (q - 1.5) * PI; x, s = -0.188 - 0.0125 * math.sin(b), math.cos(b)
            else: x, s = -0.188 + (q - 2.5) / 1.5 * 0.384, -1.0
            return (x, y, g / 2 + s * (g / 2 - 0.001) * (0.3 + 0.7 * e) + (0.0024 * math.sin(x * 23 + y * 15 + i * 2) if s > 0.5 else 0))
        with o.en(0.004 * math.sin(i * 2.2), 0.003 * math.cos(i * 2), z, rz=0.9 * math.sin(i * 2.4)):
            F.tela(o, f, [0, 0.19, 0.375, 0.44, 0.5, 0.56, 0.625, 1] if not o.fino else list(np.linspace(0, 0.375, 14)) + list(np.linspace(0.40, 0.625, 10)) + [1.0], [0, 0.02, 0.05, 0.5, 0.95, 0.98, 1] if not o.fino else [0, 0.006, 0.02, 0.05] + list(np.linspace(0.1, 0.9, 13)) + [0.95, 0.98, 0.994, 1], "textil", mezcla(c, "#000000", 0.05 * (i % 2)))
            for x in ((0.196,)): o.tubo([(x, y, g * 0.5) for y in (-0.144, 0.0, 0.144)], g * 0.36, "textil", 5, mezcla(c, "#d9b48a", 0.22))
        z += g - 0.0015
    with o.en(0.0, 0.118, z + 0.016, rx=90): F.cojin(o, 0.34, 0.24, 0.085, "#c9b594", "#7c3f38", "textil", 0.008, 5, 7)


@hor("laptop", "Computadora portátil abierta", "escritorio", 420, None)
def laptop(o):
    F.bloque(o, 0.32, 0.22, 0.0115, 0.013, "acero_cepillado", None, 0.003, 3)
    with o.en(0, 0.036, 0.0116): F.bloque(o, 0.284, 0.106, 0.0002, 0.004, "satinado", "#8f9092", 0.00008, 2, abajo=False)
    if o.fino:                                                                          # tecla por tecla
        for j in range(5):
            n = 14 if j < 4 else 8; x = -0.139
            for i in range(n):
                w = 0.0168 if j < 4 else (0.0168 if i not in (3,) else 0.0980)
                with o.en(x + w / 2, 0.078 - j * 0.0205, 0.0117): F.apila(o, [(w, 0.0172, 0.0018, 0), (w - 0.0006, 0.0166, 0.0016, 0.0010)], "satinado", "#26272a", 1)
                x += w + 0.0030
    else:
        with o.en(0, 0.036, 0.0121): o.lamina(0.28, 0.102, IMP, uv=ATLAS.uv("teclas"))
    with o.en(0, -0.066, 0.0116): F.bloque(o, 0.108, 0.068, 0.0003, 0.005, "satinado", "#a9aaaa", 0.0001, 2, abajo=False)
    with o.en(0, 0.108, 0.0115, rx=-16):
        with o.en(0, 0.0005, 0.103, rx=90):                                             # la pantalla mira a −Y, hacia quien escribe
            with o.en(0, 0, -0.0045): F.bloque(o, 0.32, 0.206, 0.0060, 0.013, "acero_cepillado", None, 0.002, 3, fondo=True)
            with o.en(0, 0, 0.0014): F.bloque(o, 0.316, 0.202, 0.0005, 0.0115, "brillo", "#0f1012", 0.0002, 3, abajo=False)
            with o.en(0, 0.002, 0.0022): o.lamina(0.302, 0.186, IMP, uv=ATLAS.uv("v_trabajo"))
    with o.en(0, 0.108, 0.0118, ry=90):
        with o.en(0, 0, -0.115): o.cilindro(0.0042, 0.23, "satinado", 7, "#3a3b3e", fondo=True)


@hor("lampara_banquero", "Lámpara de escritorio con pantalla verde", "escritorio y sala de lectura", 680, None)
def lampara_banquero(o):
    _cuerpo(o, [(0.076, 0), (0.0800, 0.0015), (0.0800, 0.0080), (0.0760, 0.0115), (0.0680, 0.0125), (0.0400, 0.0175), (0.0200, 0.0270), (0.0105, 0.0420), (0.0125, 0.0520), (0.0125, 0.0570), (0.0082, 0.0640), (0.0078, 0.2700), (0.0125, 0.2760), (0.0125, 0.2860), (0.0075, 0.2920), (0.0075, 0.3130)], "laton", 18)
    F.hilo(o, [(-0.105, 0, 0.336), (0.105, 0, 0.336)], 0.0055, "laton", 6)
    m, n = (22, 14) if o.fino else (9, 3)
    def concha(u, v, r=0.0):                                                            # cristal soplado: medio cilindro que se cierra en las puntas
        x = 0.130 * math.sin(PI / 2 * (2 * v - 1)); k = (1 - (abs(x) / 0.1325) ** 5) ** 0.32; a = PI * (0.985 - 0.97 * u)
        return (x, (0.0660 - r) * k * math.cos(a), 0.3180 + (0.0600 - r) * k * math.sin(a) ** 0.85)
    us, vs = np.linspace(0, 1, m + 1), np.linspace(0, 1, 2 * n + 1)
    F.tela(o, lambda u, v: concha(u, v), us, vs, "brillo", lambda u, v: mezcla("#1f5a40", "#2f7a58", math.sin(PI * u)), voltea=False)
    F.tela(o, lambda u, v: concha(u, v, 0.0030), us, vs, "brillo", "#e9e6da", voltea=True)
    if o.fino:                                                                          # las puntas se cierran, redondas
        for v in (0, 1): F.tela(o, lambda u, q, v=v: (lambda p: (p[0] + (0.0035 if v else -0.0035) * math.sin(q * PI / 2), p[1] * (1 - q), 0.336 + (p[2] - 0.336) * (1 - q)))(concha(u, v)), us, (0, 0.35, 0.7, 1), "brillo", "#1f5a40", voltea=not v)
    F.hilo(o, [concha(0, v, 0.0015) for v in vs[1:-1]], 0.0021, "brillo", 4, "#1b4f38", 1); F.hilo(o, [concha(1, v, 0.0015) for v in vs[1:-1]], 0.0021, "brillo", 4, "#1b4f38", 1)
    for s in (-1, 1):
        with o.en(s * 0.127, 0, 0.336, ry=90 * s): F.torno(o, [(0.0050, 0), (0.0110, 0.0020), (0.0115, 0.0060), (0.0080, 0.0100), (0, 0.0110)], "laton", 9)
        F.hilo(o, [(0, 0, 0.306), (s * 0.03, 0, 0.312), (s * 0.055, 0, 0.330)], 0.0036, "laton", 5, n=1)
    with o.en(-0.09, 0, 0.336, ry=90): o.cilindro(0.0105, 0.18, "luz_pantalla", 7, "#ffe0a8", fondo=True)
    F.hilo(o, [(0.03, 0.012, 0.330), (0.0302, 0.012, 0.27), (0.03, 0.012, 0.2215)], 0.0009, "laton", 3, n=1, tapas=False)
    with o.en(0.03, 0.012, 0.206): F.torno(o, [(0, 0), (0.0036, 0.002), (0.0040, 0.007), (0.0018, 0.015), (0, 0.016)], "laton", 7)


@hor("carpeta_piel", "Carpeta de piel con papel de carta y pluma", "escritorio", 380, None)
def carpeta_piel(o):
    c, d = "#3f4d47", "#2e3a35"
    F.bloque(o, 0.5, 0.36, 0.005, 0.007, "cuero", c, 0.0018, 2)
    for s in (-1, 1):
        with o.en(s * 0.224, 0, 0.0046): F.bloque(o, 0.050, 0.352, 0.0022, 0.004, "cuero", d, 0.0009, 1, abajo=False)
        if o.fino:
            for x in (0.2025, 0.2455): F.puntadas(o, [(s * x, -0.17, 0.0068), (s * x, 0.17, 0.0068)], "cuero", "#b8a47c", 0.0032, 0.0052, 0.0009)
    for k in range(4 if o.fino else 1):
        with o.en(0.02 + 0.002 * k, 0.0015 * k, 0.0053 + 0.0004 * k, rz=3 - 1.1 * k): o.lamina(0.22, 0.3, "papel", ("#ece5d3", "#efe9da", "#f1ebdd", "#f3eee2")[k if o.fino else 3], nx=4 if o.fino else 1, ny=5 if o.fino else 1, f=lambda x, y, k=k: 0.0030 * max(0.0, (x / 0.11 + y / 0.15) / 2 - 0.45) * (k + 1) / 2)
    with o.en(0.02, 0.02, 0.0072, rz=0.5): o.lamina(0.19, 0.13, IMP, uv=ATLAS.uv("planta_villa"))
    with o.en(0.15, 0.02, 0.0072, rz=20): _pluma(o)


def _pluma(o, c="#1f1f22"):
    """Pluma fuente acostada a lo largo de Y, con capuchón encajado, clip y anillos."""
    F.hilo(o, [(0, -0.070, 0.0055), (0, -0.0675, 0.0055), (0, -0.040, 0.0055), (0, -0.012, 0.0055), (0, 0.030, 0.0055), (0, 0.052, 0.0055)], [0.0028, 0.0046, 0.0056, 0.0058, 0.0050, 0.0038], "brillo", 7, c, 1)
    with o.en(0, 0.050, 0.0055, rx=-90): F.torno(o, [(0.0040, 0), (0.0042, 0.0012), (0.0032, 0.0028), (0.0030, 0.0080), (0.0004, 0.0220)], "laton", 7)
    with o.en(0, -0.0125, 0.0055, rx=-90): o.cilindro(0.0062, 0.0028, "laton", 9, fondo=True)
    F.hilo(o, [(0, -0.066, 0.0100), (0, -0.060, 0.0122), (0, -0.030, 0.0118), (0, -0.026, 0.0122)], [0.0011, 0.0010, 0.0008, 0.0014], "laton", 4, n=1)


@hor("portaplumas", "Portaplumas de piedra con pluma fuente", "escritorio", 480)
def portaplumas(o):
    F.bloque(o, 0.18, 0.08, 0.022, 0.007, "piedra_obj", "#4d5b56", 0.003, 2)
    with o.en(0.05, 0, 0.0205, rx=24):
        _cuerpo(o, [(0.0075, 0), (0.0095, 0.004), (0.0085, 0.010), (0.0115, 0.024), (0.0125, 0.0265), (0.0112, 0.0270), (0.0085, 0.018)] if not o.fino else [(0.0112, -0.002), (0.0112, 0.0012), (0.0092, 0.003), (0.0084, 0.008), (0.0092, 0.016), (0.0112, 0.0235), (0.0126, 0.0262), (0.0128, 0.0275), (0.0118, 0.0282), (0.0106, 0.0274), (0.0090, 0.022), (0.0072, 0.014)], "laton", 11 if not o.fino else 24)
        F.hilo(o, [(0, 0, 0.012), (0, 0, 0.035), (0, 0, 0.080), (0, 0, 0.128), (0, 0, 0.152), (0, 0, 0.1545)], [0.0036, 0.0054, 0.0062, 0.0052, 0.0036, 0.0018], "brillo", 8, "#1f1f22", 1)
        with o.en(0, 0, 0.066): o.cilindro(0.0066, 0.0026, "laton", 10, fondo=True)
    with o.en(-0.045, 0, 0.0215):
        F.apila(o, [(0.044, 0.044, 0.006, 0), (0.048, 0.048, 0.008, 0.002), (0.048, 0.048, 0.008, 0.028), (0.040, 0.040, 0.010, 0.034), (0.026, 0.026, 0.012, 0.037)], "vidrio_color", "#5a6f86", 2)
        with o.en(0, 0, 0.0040): F.apila(o, [(0.040, 0.040, 0.005, 0), (0.040, 0.040, 0.005, 0.017)], "liquido", "#1c2a44", 2)
        with o.en(0, 0, 0.0365): _cuerpo(o, [(0.0130, 0), (0.0150, 0.0010), (0.0155, 0.0030), (0.0155, 0.0110), (0.0140, 0.0130), (0, 0.0136)], "laton", 13)
    with o.en(0.0, 0.0402, 0.011, rx=90, rz=180): o.lamina(0.030, 0.006, "laton")


@hor("pisapapeles", "Pisapapeles de cristal con burbuja azul", "escritorio y librero", 540)
def pisapapeles(o):
    """Media esfera de cristal macizo con una medusa de vidrio azul atrapada y burbujas de aire."""
    _cuerpo(o, [(0.026, 0), (0.0325, 0.0012), (0.0385, 0.0080), (0.0415, 0.0200), (0.0400, 0.0340), (0.0320, 0.0480), (0.0180, 0.0570), (0, 0.0600)], "cristal", 44, None, 180, 2)
    with o.en(0, 0, 0.004):
        _cuerpo(o, [(0.031, 0.0005), (0.022, 0.0009), (0.010, 0.0014), (0, 0.0015)] if o.fino else [(0.031, 0.0005), (0, 0.0006)], "vidrio_color", 40 if o.fino else 14, ["#f0f8f7", "#cfe6e8", "#9ccbd3", "#7db7c4"] if o.fino else "#a9d0d8", 180)
        _cuerpo(o, [(0.0040, 0.0140), (0.0170, 0.0180), (0.0195, 0.0250), (0.0165, 0.0340), (0.0090, 0.0400), (0, 0.0415)], "vidrio_color", 36 if o.fino else 14, ["#d9ecee", "#8ac4cc", "#3f93a8", "#1f6a88", "#1f5f80", "#1a5574"], 180, 2)
        for i in range(11 if o.fino else 4):                                            # tentáculos: nacen adentro de la campana, ondulan sin quiebres y acaban en nada
            N, a, L = 30 if o.fino else 4, i * 2 * PI / (11 if o.fino else 4), 0.0150 + 0.0035 * F.azar(i, 4); w = 0.9 + 0.5 * F.azar(i, 6); lado = -1 if i % 2 else 1
            def q(t): r = 0.0118 - 0.0030 * math.sin(PI * t) + 0.0075 * t * t; b = a + lado * w * 0.42 * math.sin(t * 5.4 + i) * (0.25 + 0.75 * t); return (r * math.cos(b), r * math.sin(b), 0.0200 - L * t + 0.0012 * math.sin(t * 7 + i))
            o.tubo([q(k / N) for k in range(N + 1)], [0.0003 + 0.00085 * (1 - k / N) ** 0.8 * min(1.0, 0.04 + k / N * 4) for k in range(N + 1)], "vidrio_color", 6 if o.fino else 4, "#4fa9b6", suave=180)
        for i in range(12 if o.fino else 4):
            with o.en(0.026 * math.cos(i * 2.4) * F.azar(i, 2), 0.026 * math.sin(i * 2.4) * F.azar(i, 2), 0.010 + 0.034 * F.azar(i)): o.esfera(0.0008 + 0.0011 * F.azar(i, 1), "vidrio_color", 5, 4, "#eef6f6", z=0)


@hor("telefono_mesa", "Teléfono de disco crema", "escritorio y buró", 1000)
def telefono_mesa(o):
    c = "#ded3bd"
    F.apila(o, [(0.160, 0.184, 0.026, 0.004), (0.176, 0.200, 0.034, 0.008), (0.180, 0.204, 0.036, 0.022), (0.172, 0.194, 0.034, 0.040, 0, 0.002), (0.146, 0.160, 0.032, 0.058, 0, 0.008), (0.118, 0.118, 0.028, 0.076, 0, 0.018), (0.104, 0.092, 0.024, 0.090, 0, 0.022), (0.096, 0.080, 0.022, 0.0945, 0, 0.022)], "brillo", c, 4)
    for sx in (-1, 1):
        for sy in (-1, 1):
            with o.en(sx * 0.066, sy * 0.076, 0): o.cilindro(0.008, 0.006, "satinado", 8, "#2a2a2a")
        F.hilo(o, [(sx * 0.044, -0.004, 0.092), (sx * 0.050, 0.002, 0.107), (sx * 0.0505, 0.008, 0.1115)], 0.0050, "brillo", 6, c, 1); F.hilo(o, [(sx * 0.044, 0.044, 0.092), (sx * 0.050, 0.038, 0.107), (sx * 0.0505, 0.032, 0.1115)], 0.0050, "brillo", 6, c, 1)     # la horquilla
    with o.en(0, -0.062, 0.0575, rx=42):                                                # disco: diez agujeros, tope y centro
        _cuerpo(o, [(0.0440, -0.010), (0.0440, 0.0030), (0.0415, 0.0050)], "brillo", 22, c)
        _cuerpo(o, [(0.0410, 0.0045), (0.0400, 0.0062), (0, 0.0062)], "laton", 22)
        for i in range(10):
            a = 0.9 + i * 0.52
            with o.en(0.0290 * math.cos(a), 0.0290 * math.sin(a), 0.0064):
                F.torno(o, [(0.0056, 0.0), (0.0050, 0.0005), (0.0044, 0.0001), (0, 0.0001)], "satinado", 9, "#2e2622")
                if o.fino:
                    with o.en(0, 0, 0.0002): F.torno(o, [(0.0036, 0), (0, 0.0001)], "satinado", 8, "#e9e2d2")
        F.torno(o, [(0.0165, 0.0064), (0.0155, 0.0080), (0, 0.0084)], "satinado", 14, "#efe8d8")
        F.hilo(o, [(0.0415 * math.cos(0.42), 0.0415 * math.sin(0.42), 0.0070), (0.0270 * math.cos(0.36), 0.0270 * math.sin(0.36), 0.0086)], 0.0013, "acero_pulido", 5)
    F.hilo(o, [(-0.092, 0.020, 0.104), (-0.088, 0.020, 0.118), (-0.068, 0.020, 0.1275), (-0.030, 0.020, 0.1315), (0.030, 0.020, 0.1315), (0.068, 0.020, 0.1275), (0.088, 0.020, 0.118), (0.092, 0.020, 0.104)], [0.0125, 0.0120, 0.0098, 0.0092, 0.0092, 0.0098, 0.0120, 0.0125], "brillo", 9, c, 1)
    for s in (-1, 1):
        with o.en(s * 0.0925, 0.020, 0.090, ry=-4 * s): F.torno(o, [(0, 0.0015), (0.0130, 0), (0.0215, 0.0020), (0.0235, 0.0070), (0.0215, 0.0140), (0.0140, 0.0195), (0.0100, 0.0210)], "brillo", 15, c)
    m = 26 if o.fino else 7                                                             # cordón trenzado que sale por atrás y vuelve a la bocina
    if o.fino: F.rizo(o, [(-0.093, 0.022, 0.090), (-0.112, 0.026, 0.050), (-0.126, 0.045, 0.0075), (-0.112, 0.084, 0.0050), (-0.074, 0.112, 0.0050), (-0.030, 0.104, 0.012)], 0.0038, 0.0012, "textil", "#4a3a2c", 44)
    else: F.hilo(o, [(-0.093, 0.020, 0.088), (-0.108, 0.024, 0.045), (-0.124, 0.045, 0.006), (-0.110, 0.084, 0.0035), (-0.070, 0.112, 0.0035), (-0.030, 0.106, 0.012)], 0.0024, "textil", 4 if not o.fino else 6, "#4a3a2c", 1)


@hor("maqueta_villa", "Maqueta de la villa en madera y acrílico", "oficina y galería", 1100)
def maqueta_villa(o):
    """Maqueta de concurso: base de nogal, curvas de nivel de abedul, losas voladas, ventanales de acrílico, alberca y palmeras de alambre."""
    F.bloque(o, 0.62, 0.46, 0.026, 0.006, "madera_obj", "nogal", 0.003, 1)
    bl, ab = "#ece7dc", "#cfae80"
    with o.en(0, 0, 0.026): F.bloque(o, 0.588, 0.428, 0.006, 0.004, "madera_obj", ab, 0.0008, 1, abajo=False)
    for k, (a, b) in enumerate(((0.26, 0.17), (0.20, 0.13), (0.14, 0.085)) if o.fino else ((0.26, 0.17), (0.16, 0.10))):          # el terreno, por curvas de nivel
        P = [(0.294 - max(0.0, a * (1 + 0.12 * math.sin(3 * t + k)) * math.sin(t)), 0.214 - max(0.0, b * (1 + 0.10 * math.sin(4 * t + k)) * math.cos(t))) for t in [PI / 2 * i / (14 if o.fino else 6) for i in range((14 if o.fino else 6) + 1)]]
        with o.en(0, 0, 0.032 + 0.0035 * k): o.extrusion([(0.294, 0.214)] + [(x, y) for x, y in P], 0.0035, "madera_obj", mezcla(ab, "#8a6a40", 0.12 * k))
    z0 = 0.032
    def losa(x, y, z, w, d, h, c, mat="satinado"):
        with o.en(x, y, z): F.bloque(o, w, d, h, 0.0012, mat, c, 0.0007, 1, fondo=True) if o.fino else o.caja(w, d, h, mat, c)
    losa(-0.02, -0.06, z0, 0.42, 0.21, 0.006, "#d9d2c4", "piedra_obj"); losa(-0.02, -0.075, z0 + 0.066, 0.44, 0.23, 0.007, bl); losa(-0.09, -0.100, z0 + 0.131, 0.29, 0.18, 0.007, bl)
    losa(-0.205, -0.075, z0 + 0.006, 0.007, 0.17, 0.125, "teca", "madera_obj"); losa(0.165, -0.075, z0 + 0.006, 0.007, 0.17, 0.060, bl); losa(-0.02, -0.156, z0 + 0.006, 0.37, 0.006, 0.060, bl); losa(-0.1, -0.156, z0 + 0.073, 0.22, 0.006, 0.058, bl); losa(0.02, -0.110, z0 + 0.006, 0.006, 0.09, 0.060, bl); losa(0.012, -0.100, z0 + 0.073, 0.006, 0.105, 0.058, "teca", "madera_obj")
    for x0, x1, y, z, h in ((-0.200, 0.160, 0.004, z0 + 0.006, 0.060), (-0.200, 0.008, -0.050, z0 + 0.073, 0.058)):               # ventanales con su perfilería
        with o.en((x0 + x1) / 2, y, z): o.caja(x1 - x0, 0.0014, h, "vidrio_color", "#b9d0ce")
        n = 9 if o.fino else 4
        for i in range(n + 1):
            with o.en(x0 + (x1 - x0) * i / n, y + 0.001, z): o.caja(0.0016, 0.0022, h, "satinado", "#3a3a3c")
    for x, y in ((0.185, 0.024), (-0.02, 0.030), (-0.225, 0.024)):
        with o.en(x, y, z0 + 0.006): o.cilindro(0.0022, 0.060, "laton", 5)
    if o.fino:
        for i in range(9): losa(0.075 + i * 0.010, -0.02, z0 + 0.0732, 0.004, 0.115, 0.004, "teca", "madera_obj")                # la pérgola
        for i in range(5): losa(0.100, -0.140 + i * 0.009, z0 + 0.006 + i * 0.012, 0.040, 0.009, 0.002, bl)                       # la escalera
    with o.en(-0.08, 0.108, z0): 
        F.apila(o, [(0.262, 0.136, 0.004, 0), (0.262, 0.136, 0.004, 0.003), (0.244, 0.118, 0.003, 0.003), (0.244, 0.118, 0.003, 0.0012)], "piedra_obj", "#d9d2c4", 1, tapa=False)
        with o.en(0, 0, 0.0022): o.lamina(0.244, 0.118, "brillo", "#4f9aa2")
    for i in range(6):
        x, y = (0.24, -0.255, 0.225, -0.26, 0.10, 0.25)[i], (0.10, 0.155, -0.02, -0.02, 0.17, -0.165)[i]; h = 0.050 + 0.016 * F.azar(i)
        with o.en(x, y, z0 + (0.007 if i in (0,) else 0.0), rz=i * 50):
            F.hilo(o, [(0, 0, 0), (0.003, 0, h * 0.5), (0.001, 0, h)], [0.0017, 0.0013, 0.0010], "laton", 4, n=1)
            for k in range(9 if o.fino else 6):
                with o.en(0.001, 0, h, rz=k * (40 if o.fino else 60)): F.tela(o, lambda u, v: ((2 * u - 1) * 0.0042 * math.sin(PI * min(1, 0.12 + 0.88 * v)), 0.026 * v, 0.007 * v - 0.016 * v * v), (0, 0.5, 1) if o.fino else (0, 1), np.linspace(0, 1, 5 if o.fino else 3), "mate", mezcla("#5f7a4c", "#86a06a", F.azar(k, i)))


@hor("mapa_enrollado", "Planos enrollados en su bote", "oficina", 560)
def mapa_enrollado(o):
    c = "#7d5236"
    F.vasija(o, [(0.098, 0), (0.1035, 0.002), (0.1045, 0.010), (0.1045, 0.356)], 0.005, "cuero", 22, c, 0.018)
    for z in (0.028, 0.330):
        with o.en(0, 0, z): F.torno(o, [(0.1048, 0), (0.1064, 0.0015), (0.1064, 0.0165), (0.1048, 0.018)], "cuero", 22, mezcla(c, "#000000", 0.35))
    if o.fino:
        for z in (0.0305, 0.0435, 0.3325, 0.3455): F.puntadas(o, [(0.1066 * math.cos(a), 0.1066 * math.sin(a), z) for a in np.linspace(0, 2 * PI, 60)], "textil", "#d9c39a", 0.0045, 0.0075, 0.0011, 0.0, (0, 0, 1))
        o.tubo([(0, 0.1047, 0.050), (0, 0.1047, 0.326)], 0.0009, "cuero", 4, mezcla(c, "#000000", 0.45), tapas=False)      # la unión de la piel, cerrada con puntada cruzada
        for z in range(18):
            for s in (-1, 1): o.tubo([(-0.0048 * s, 0.1046, 0.055 + z * 0.015), (0, 0.1060 + 0.0004 * s, 0.0605 + z * 0.015), (0.0048 * s, 0.1046, 0.066 + z * 0.015)], 0.0008, "textil", 3, "#d9c39a", tapas=False)
    for i in range(5):
        r, L, cc = 0.020 + 0.004 * F.azar(i), 0.50 + 0.05 * (i % 3), ("#ddd0ae", "#ece4d0", "#d6c8a6", "#e8dfc9", "#cfd8d6")[i]
        with o.en(0.047 * math.cos(i * 1.26), 0.047 * math.sin(i * 1.26), 0.019, rx=4.5 * math.sin(i * 2), ry=4.5 * math.cos(i * 2), rz=i * 70):
            m = 30 if o.fino else 10; vu = 2.4 if o.fino else 1.25                      # papel en espiral: la punta se ve por arriba
            f = lambda u, v, r=r, vu=vu: ((r * (1 - 0.42 * u)) * math.cos(2 * PI * vu * u), (r * (1 - 0.42 * u)) * math.sin(2 * PI * vu * u), v)
            F.tela(o, f, np.linspace(0, 1, int(m * vu) + 1), (0.0, L), "papel", cc)
            if i % 2 == 0:
                with o.en(0, 0, L * 0.72): F.aro(o, r + 0.0006, 0.0014, "textil", 12, 4, "#a8573f")
