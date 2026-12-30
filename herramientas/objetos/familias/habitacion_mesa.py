# RLR · Isla La Encantada — Ricardo López Reyero
# Familia HABITACIÓN, sección mesas: lo que vive sobre el buró, el minibar, la consola de la tele, el escritorio y la
# salita. Las tazas, vasos, botellas y cubiteras se reúsan de la familia «mesa».
import json
import math
import pathlib

import numpy as np

from familias.habitacion import ATLAS, CUERO, CUERO_OSC, IMP, NOCHE, ORO, cara, etiqueta, hoja, libro
from lib import PI, circulo, color, curva, mezcla, objeto, rect_redondo
from telas import anillo, bordado, flecos, grava, lofta, losa, pespunte, ralo, redondo

_RLR = "Ricardo López Reyero"


# ── Buró ────────────────────────────────────────────────────────────────────────────────────────────────────
@objeto("reloj_buro", "Reloj despertador de nogal", "buró", medidas=(0.135, 0.056, 0.080), donde="buró", max_tris=310, v=2)
def reloj_buro(o):
    with o.en(0, -0.026, 0.0035, rx=-90):                          # bloque de nogal de cantos redondos, acostado sobre su espalda
        with o.en(0, -0.036, 0):
            losa(o, 0.135, 0.072, 0.050, "madera_obj", "nogal", re=0.016, canto=0.0035, n=3)
    for s in (-1, 1):
        with o.en(s * 0.048, 0, 0):
            losa(o, 0.014, 0.040, 0.0045, "madera_obj", "ebano", re=0.003, canto=0.001, n=1)
    with o.en(0, 0.0245, 0.010, rx=0):
        o.caja(0.117, 0.0012, 0.058, "vidrio_oscuro")
    cara(o, "reloj", 0.112, 0.052, y=0.0256, z=0.013)
    with o.en(0, 0.0, 0.0748):                                     # botón de «cinco minutos más»
        losa(o, 0.050, 0.013, 0.0035, "madera_obj", "ebano", re=0.006, canto=0.0014, n=3)
    if o.fino:                                                     # bisel de ébano alrededor de la carátula
        a, z0, z1 = 0.0585, 0.0100, 0.0680
        o.tubo([(-a, 0.0252, z0), (a, 0.0252, z0), (a, 0.0252, z1), (-a, 0.0252, z1)], 0.0009, "madera_obj", 4, "ebano", cerrado=True)


@objeto("base_carga", "Base de carga con teléfono", "buró", medidas=(0.106, 0.185, 0.019), donde="buró, escritorio", max_tris=400, v=3)
def base_carga(o):
    """Disco de cuero cosido con aro de latón y un teléfono de cantos redondos, cámara abajo y pantalla de vidrio."""
    o.revolucion([(0.050, 0), (0.0525, 0.0012), (0.0530, 0.0050), (0.0515, 0.0066)], "laton", 20, suave=60); o.revolucion([(0.0518, 0.0064), (0.0500, 0.0078), (0, 0.0080)], "cuero", 18, CUERO_OSC)
    with o.en(0.002, 0.004, 0.0081, rz=9):
        losa(o, 0.0715, 0.1480, 0.0078, "satinado", "#2b2f33", re=0.0110, canto=0.0026, n=4 if o.fino else 3)
        with o.en(0, 0, 0.00785):
            o.extrusion(rect_redondo(0.0672, 0.1437, 0.0092, 4 if o.fino else 3), 0.0003, "vidrio_oscuro")
        hoja(o, "pantalla", 0.0628, 0.1332, z=0.00835)             # la hora en la pantalla dormida
        if o.fino:                                                 # la cámara de enfrente
            with o.en(0, 0.0692, 0.00815):
                o.cilindro(0.0014, 0.0001, "satinado", 12, "#05080a")
        for z in (0.026, 0.040):                                   # botones del costado
            with o.en(0.0358, z, 0.0030):
                o.caja(0.0010, 0.0100, 0.0018, "satinado", "#565c62")
    o.tubo(curva([(0.0, -0.050, 0.0036), (0.004, -0.066, 0.0032), (0.018, -0.078, 0.0024), (0.036, -0.0830, 0.0022), (0.050, -0.0895, 0.0022)], 3 if o.fino else 1), 0.0019, "textil", 4, "#e8e0d0")
    if o.fino:
        pespunte(o, [(0.0475 * math.cos(q), 0.0475 * math.sin(q), 0.0082) for q in np.linspace(0, 2 * PI, 50)], "#d9b98a", paso=0.0042, mat="textil")


@objeto("telefono_cuarto", "Teléfono de disco y teclas", "buró", medidas=(0.21, 0.19, 0.112), donde="buró, escritorio", max_tris=1150, v=3)
def telefono_cuarto(o):
    MA = "#efe9dc"; n = 28 if o.fino else 18                       # cuerpo en cuña: más alto atrás, donde descansa el auricular
    def aro(w, d, y0, za, zb, r):
        P = rect_redondo(w, d, r, 6 if o.fino else 4); return [(x, y + y0, za + (zb - za) * (0.5 - y / d)) for x, y in P]
    lofta(o, [aro(0.158, 0.178, 0, 0.0, 0.0, 0.026), aro(0.165, 0.186, 0, 0.0035, 0.0035, 0.030), aro(0.166, 0.187, 0, 0.012, 0.018, 0.030), aro(0.160, 0.180, 0, 0.026, 0.044, 0.028), aro(0.150, 0.168, -0.001, 0.0300, 0.0500, 0.024)], "brillo", MA, 55)
    with o.en(0, 0.026, 0.0400, rx=-7.2):
        with o.en(0, 0, -0.0022):
            losa(o, 0.088, 0.106, 0.0025, "laton", re=0.007, canto=0.0008, n=2)
        with o.en(0, 0, 0.0006):
            with o.en(rz=180):
                o.lamina(0.078, 0.098, IMP, uv=ATLAS.uv("telefono"))
    for s in (-1, 1):                                              # cuna
        with o.en(s * 0.050, -0.052, 0.0440):
            losa(o, 0.020, 0.040, 0.0120, "brillo", MA, re=0.007, canto=0.004, n=2)
    A = []                                                         # auricular: arco que ensancha en las dos puntas
    for t in (-1, -0.985, -0.95, -0.88, -0.78, -0.62, -0.42, -0.2, 0, 0.2, 0.42, 0.62, 0.78, 0.88, 0.95, 0.985, 1) if o.fino else (-1, -0.95, -0.80, -0.55, -0.2, 0.2, 0.55, 0.80, 0.95, 1):
        x = 0.100 * math.sin(t * PI / 2 * 0.985); e = abs(t) ** 3
        w, h, z = 0.0125 + 0.0095 * e, 0.0085 + 0.0045 * e, 0.0985 - 0.022 * abs(t) ** 2.4
        f = math.sqrt(max(0.10, 1 - max(0.0, (abs(t) - 0.80) / 0.205) ** 2)); w, h = w * f, h * (0.35 + 0.65 * f)      # las puntas se cierran redondas, no cortadas
        A.append([(x, -0.052 + w * math.copysign(abs(math.cos(q)) ** 0.8, math.cos(q)), z + h * math.copysign(abs(math.sin(q)) ** 0.8, math.sin(q))) for q in np.linspace(0, 2 * PI, (16 if o.fino else 10) + 1)[:-1]])
    lofta(o, A, "brillo", MA, 80)
    for s in (-1, 1):                                              # bocina y micrófono
        with o.en(s * 0.086, -0.052, 0.0565):
            o.revolucion([(0.0165, 0.0022), (0.0200, 0.0), (0.0215, 0.0045), (0.0205, 0.0130), (0.0180, 0.0190), (0.0130, 0.0225)], "brillo", 14, MA, suave=80); o.revolucion([(0, 0.0030), (0.0165, 0.0022)], "laton", 12)
    p = [(-0.092 - 0.004 + 0.0050 * math.cos(t * (2.3 if o.fino else 1.6)), -0.050 + t * 0.0043, 0.0085 + 0.0050 * math.sin(t * (2.3 if o.fino else 1.6)) + 0.042 * max(0, 1 - t / 5) ** 1.5) for t in np.linspace(0, 28, 110 if o.fino else 26)]
    o.tubo(p, 0.0019, "satinado", 3, "#d8cfba", tapas=False)


@objeto("libreta_pluma", "Libreta de notas con pluma", "buró", medidas=(0.115, 0.155, 0.020), donde="buró, junto al teléfono", max_tris=310, v=2)
def libreta_pluma(o):
    losa(o, 0.107, 0.150, 0.0032, "cuero", CUERO_OSC, re=0.005, canto=0.001, n=2)
    for i in range(3):                                             # el bloc: capas que no caen exactas
        with o.en(0.0004 * i, -0.0006 * i, 0.0032 + i * 0.0021, rz=0.4 * (i - 1)):
            o.caja(0.099, 0.142, 0.0020, "papel", ("#efe9da", "#f7f3e8", "#f2ecde")[i])
    hoja(o, "hoja_carta", 0.099, 0.142, 0.0097, comba=0.0008)
    with o.en(0, 0.0705, 0.0032):                                  # lomo encintado
        o.caja(0.0996, 0.0040, 0.0068, "cuero", CUERO)
    with o.en(0.026, -0.004, 0.0136, rz=22):
        o.tubo([(0, -0.0665, 0), (0, -0.0655, 0), (0, -0.0560, 0), (0, -0.0550, 0), (0, 0.0040, 0)], [0.0003, 0.0009, 0.0031, 0.0040, 0.0043], "brillo", 7, NOCHE, suave=30)
        o.tubo([(0, 0.0040, 0), (0, 0.0060, 0), (0, 0.0620, 0), (0, 0.0650, 0)], [0.0047, 0.0047, 0.0042, 0.0028], "laton", 7)
        o.tubo([(0, 0.0610, 0.0040), (0, 0.0590, 0.0062), (0, 0.0300, 0.0056), (0, 0.0270, 0.0046)], [0.0011, 0.0011, 0.0010, 0.0014], "laton", 5)
    if o.fino:
        pespunte(o, [(x, y, 0.0033) for x, y in ((-0.0515, -0.073), (0.0515, -0.073), (0.0515, 0.073), (-0.0515, 0.073), (-0.0515, -0.073))], "#c9a878", r=0.0004, paso=0.0050, mat="cuero")
        with o.en(0.026, -0.004, 0.0136, rz=22, rx=-90):
            with o.en(0, 0, 0.0050):
                anillo(o, 0.0048, 0.0004, "laton", n=12, lados=4)


@objeto("jarra_noche", "Jarra de noche con su vaso", "buró", medidas=(0.095, 0.095, 0.226), donde="buró", max_tris=640, v=4)
def jarra_noche(o):
    """Jarra soplada con fondo grueso y el vaso boca abajo sobre el cuello; el agua llega al hombro."""
    o.revolucion(ralo(o, [(0, 0.0012), (0.032, 0.0012), (0.037, 0), (0.0435, 0.0045), (0.0465, 0.020), (0.0472, 0.050), (0.0445, 0.085), (0.0380, 0.110), (0.0290, 0.128), (0.0252, 0.140), (0.0246, 0.152), (0.0262, 0.158), (0.0240, 0.1585)], 1, 2, 4, 7, 9), "cristal", 21, suave=70)
    o.revolucion([(0.040, 0.0062), (0.0440, 0.022), (0.0447, 0.050), (0.0418, 0.0840), (0.0385, 0.0985)], "vidrio_color", 14, "#b9dcd8", suave=80); o.revolucion([(0.0385, 0.0985), (0, 0.0980)], "vidrio_color", 14, "#d3ebe6")
    with o.en(0, 0, 0.1390):                                       # vaso: pared con grueso y fondo de lente
        o.revolucion(ralo(o, [(0.0296, 0.0004), (0.0306, 0), (0.0318, 0.0012), (0.0338, 0.0780), (0.0325, 0.0855), (0.0290, 0.0868), (0, 0.0860)], 1), "cristal", 19, suave=60)
        o.revolucion([(0, 0.0740), (0.0290, 0.0755), (0.0318, 0.0720), (0.0296, 0.0004)], "cristal", 14)
    if o.fino:                                                     # tres hilos de vidrio en el cuello
        for z in (0.1300, 0.1325, 0.1350):
            anillo(o, 0.0286 - (z - 0.1280) * 0.32, 0.0006, "cristal", n=20, lados=4, z=z)
        for i in range(26):                                        # burbujitas pegadas al vidrio, de agua que lleva rato quieta
            a, z = i * 2.4, 0.012 + 0.078 * ((i * 0.618) % 1)
            with o.en(0.0400 * math.cos(a), 0.0400 * math.sin(a), z):
                o.esfera(0.0007 + 0.0004 * (i % 3), "cristal", 5, 4)


@objeto("lentes_lectura", "Lentes de carey", "buró", medidas=(0.142, 0.145, 0.045), donde="sobre un libro o el buró", max_tris=610, v=3)
def lentes_lectura(o):
    _lentes(o, "#6a3a1c", "cristal")


def _lentes(o, c, mat, r=0.024):
    """Armazón de acetato con canto, puente en silla, mica curva, bisagras y patillas que se curvan tras la oreja."""
    n = 28 if o.fino else 21 if mat == "cristal" else 19; c2 = mezcla(c, "#d99a4a", 0.35)
    for s in (-1, 1):
        with o.en(s * 0.033, 0.06, 0.021, rx=90):
            p = np.array([(r * 1.14 * math.copysign(abs(math.cos(a)) ** 0.80, math.cos(a)) + s * 0.0010 * math.sin(a), r * 0.88 * math.copysign(abs(math.sin(a)) ** 0.88, math.sin(a)) * (1.0 + 0.05 * math.sin(a)), -0.0016 * abs(math.cos(a))) for a in np.linspace(0, 2 * PI, n + 1)[:-1]])
            q = p * [0.90, 0.885, 1]; P = np.vstack([p + [0, 0, -0.0017], p + [0, 0, 0.0017], q + [0, 0, 0.0020], q + [0, 0, -0.0017]]); C = np.vstack([mezcla(c, c2, 0.5 + 0.5 * math.sin(i * 2.6 + s)) for i in range(n)] * 4)
            T = [t for k in range(4) for i in range(n) for t in ((k * n + i, k * n + (i + 1) % n, ((k + 1) % 4) * n + (i + 1) % n), (k * n + i, ((k + 1) % 4) * n + (i + 1) % n, ((k + 1) % 4) * n + i))]
            o.malla(P, T, "brillo", C, 40)
            m = np.vstack([[0, 0, 0.0016], q + [0, 0, 0.0002]]); o.malla(m, [(0, i + 1, (i + 1) % n + 1) for i in range(n)] + ([(0, (i + 1) % n + 1, i + 1) for i in range(n)] if o.fino or mat != "cristal" else []), mat)
        with o.en(s * 0.0625, 0.0575, 0.030):                      # bisagra
            o.caja(0.0040, 0.0050, 0.0030, "laton")
        o.tubo(curva([(s * 0.0635, 0.0605, 0.0315), (s * 0.0675, 0.050, 0.0315), (s * 0.0675, 0.0, 0.0305), (s * 0.0665, -0.045, 0.0285), *([(s * 0.0660, -0.0585, 0.0250)] if mat == "cristal" else []), (s * 0.0650, -0.068, 0.0190), (s * 0.0640, -0.0800, 0.0050)], 2 if o.fino else 1), 0.0028, "brillo", 4, c, aplasta=0.55)
    o.tubo(curva([(-0.0090, 0.0600, 0.0265), (-0.0040, 0.0612, 0.0305), (0.0040, 0.0612, 0.0305), (0.0090, 0.0600, 0.0265)], 2), 0.0021, "brillo", 4, c)
    if o.fino:                                                     # remaches de las charnelas, al frente
        for s in (-1, 1):
            for dz in (-0.0012, 0.0012):
                with o.en(s * (0.033 + r * 1.06), 0.0620, 0.0300 + dz):
                    o.esfera(0.0006, "laton", 6, 4)
    for s in (-1, 1):                                              # plaquetas
        o.tubo([(s * 0.0085, 0.0585, 0.0200), (s * 0.0060, 0.0545, 0.0170)], [0.0010, 0.0022], "brillo", 5, c2)


@objeto("lentes_sol", "Lentes de sol", "buró", medidas=(0.142, 0.145, 0.05), donde="consola, terraza, recibidor", max_tris=610, v=3)
def lentes_sol(o):
    _lentes(o, "#1c1a18", "vidrio_oscuro", 0.026)


@objeto("novelas_buro", "Dos novelas con separador", "buró", medidas=(0.155, 0.225, 0.058), donde="buró", max_tris=130, v=2)
def novelas_buro(o):
    libro(o, 0.142, 0.208, 0.030, "novela_b", "#24506a"); libro(o, 0.132, 0.198, 0.024, "novela_a", "#d8573a", z=0.0305, x=0.004, rz=7)
    p = curva([(0.030, -0.080, 0.0420), (0.032, -0.099, 0.0422), (0.034, -0.110, 0.0360), (0.035, -0.113, 0.0200)], 2)     # listón que asoma y cae
    o.malla([(x + s * 0.0055, y + s * 0.0006, z) for x, y, z in p for s in (-1, 1)], [t for i in range(len(p) - 1) for t in ((2 * i, 2 * i + 2, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 1))], "textil", "#b8975a", 180)


@objeto("novela_boca_abajo", "Novela abierta boca abajo", "buró", medidas=(0.27, 0.198, 0.038), donde="cama, buró, camastro, sofá", max_tris=160, v=2)
def novela_boca_abajo(o):
    """Rústica abierta en techito: lomo marcado con sus arrugas, tapas que se arquean, el bloque de hojas debajo."""
    m = 18 if o.fino else 10; X = np.concatenate([-np.linspace(0.135, 0.009, m // 2 + 1), np.linspace(0.009, 0.135, m // 2 + 1)]); f = lambda x: 0.0045 + 0.0315 * (1 - (max(0, abs(x) - 0.006) / 0.129) ** 1.75) + 0.0016 * (abs(x) < 0.010); D = 0.099
    P = [(x, y, f(x) + dz) for x in X for y, dz in ((-D, -0.0012), (-D, 0.0), (D, 0.0), (D, -0.0012))]; k = 4
    T = [t for i in range(len(X) - 1) for j in range(3) for t in ((i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1), (i * k + j, (i + 1) * k + j + 1, i * k + j + 1))]
    o.malla(P, T, "papel", "#e8c25a", 60)
    u0, v0, u1, v1 = ATLAS.uv("novela_c"); n = 8 if o.fino else 4  # la portada, pegada a la curva de la tapa derecha
    o.rejilla(lambda u, v: (0.0125 + 0.1215 * u, (0.5 - v) * 2 * (D - 0.0012) * -1, f(0.0125 + 0.1215 * u) + 0.0005), n, 1, IMP, uv=(u0, v0, u1, v1))
    for s in (-1, 1):                                              # hojas: se abren en abanico bajo la tapa
        for q in range(3 if o.fino else 1):
            Q = [(s * (0.004 + (0.130 - 0.004 * q) * t), y, max(0.0, f(0.135 * t) - 0.0025 - (0.0045 + 0.0040 * q) * math.sin(PI * min(1, t * 1.05 + 0.02)))) for t in np.linspace(0, 1, 7) for y in (-0.0965, 0.0965)]
            o.malla(Q, [t for i in range(6) for t in ((2 * i, 2 * i + 2, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 1))], "papel", ("#efe6cf", "#f6efdd", "#e9dfc6")[q], 180)
        for y in (-0.0965, 0.0965):                                # canto: del bloque a la tapa
            B = [(s * (0.004 + 0.130 * t), y, z) for t in np.linspace(0, 1, 7) for z in (f(0.135 * t) - 0.0010, max(0.0, f(0.135 * t) - 0.0025 - 0.0045 * math.sin(PI * min(1, t * 1.05 + 0.02))))]
            o.malla(B, [t for i in range(6) for t in ((2 * i, 2 * i + 2, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 1))], "papel", "#ddd0b0", 180)


@objeto("difusor_varas", "Difusor de varitas", "buró", medidas=(0.086, 0.079, 0.26), donde="buró, lavabo, consola", max_tris=430, v=3)
def difusor_varas(o):
    o.revolucion(ralo(o, [(0, 0.001), (0.0270, 0.001), (0.0305, 0), (0.0330, 0.0028), (0.0335, 0.0100), (0.0335, 0.0520), (0.0310, 0.0600), (0.0220, 0.0660), (0.0145, 0.0700), (0.0130, 0.0760), (0.0130, 0.0830), (0.0150, 0.0850), (0.0120, 0.0852)], 1, 6, 9), "vidrio_color", 14, "#c89a5a", suave=60)
    etiqueta(o, "et_difusor", 0.0336, 0.0110, 0.0500)
    g = np.random.default_rng(5)
    for i in range(7):                                             # varitas de ratán: cada una con su inclinación y su largo
        a = math.radians(i * 51.4 + g.uniform(-12, 12)); r = 0.030 + 0.016 * g.random(); h = 0.232 + 0.026 * g.random()
        o.tubo([(-0.008 * math.cos(a), -0.008 * math.sin(a), 0.010), (0.0095 * math.cos(a), 0.0095 * math.sin(a), 0.084), (r * math.cos(a), r * math.sin(a) * 0.85, h)], 0.0014, "madera_obj", 4, mezcla("#c9a36a", "#8a6034", 0.35 * g.random()))
    if o.fino:                                                     # collarín de ébano
        with o.en(0, 0, 0.0765):
            o.revolucion([(0.0133, 0), (0.0142, 0.0006), (0.0142, 0.0052), (0.0133, 0.0058)], "madera_obj", 18, "ebano", suave=40)


@objeto("bocina_tela", "Bocina forrada de tela", "buró", medidas=(0.17, 0.085, 0.104), donde="consola, buró", max_tris=830, v=3)
def bocina_tela(o):
    C_ = lambda w, d, z: [(x, y, z) for x, y in rect_redondo(w, d, d * 0.48, 9 if o.fino else 6)]
    lofta(o, [C_(0.150, 0.066, 0.0), C_(0.156, 0.072, 0.0026)], "satinado", "#22262a", 50); lofta(o, [C_(0.1655, 0.0815, 0.0026), C_(0.170, 0.085, 0.0070), C_(0.170, 0.085, 0.0860), C_(0.166, 0.081, 0.0910)], "textil", "#8a9a98", 60, tapas=(True, False))
    lofta(o, [C_(0.1645, 0.0795, 0.0905), C_(0.1645, 0.0795, 0.0965), C_(0.1605, 0.0755, 0.0995), C_(0.1420, 0.0570, 0.0998)], "madera_obj", "nogal", 40, tapas=(False, True))
    for i, x in enumerate((-0.030, 0, 0.030)):                     # tres botones con su aro
        with o.en(x, 0, 0.0996):
            o.revolucion([(0.0072, 0), (0.0070, 0.0010), (0.0052, 0.0012), (0, 0.0009)], "satinado", 10, "#e8e0d0", suave=40)
            with o.en(0, 0, 0.0014):                               # menos, prender y más, con su signo grabado
                if i == 1:
                    anillo(o, 0.0025, 0.0004, "satinado", "#3a4248", n=14 if o.fino else 8, lados=3)
                else:
                    o.lamina(0.0058, 0.0011, "satinado", "#3a4248"); o.lamina(0.0011, 0.0058, "satinado", "#3a4248") if i == 0 else None
    o.tubo(curva([(0.082, -0.006, 0.080), (0.094, -0.004, 0.075), (0.096, 0.0, 0.055), (0.093, 0.004, 0.042), (0.084, 0.006, 0.040)], 2), 0.0032, "cuero", 5, CUERO, aplasta=0.5)
    with o.en(-0.058, 0.0424, 0.014):
        o.caja(0.018, 0.0010, 0.007, "laton")
    with o.en(0.066, 0.0425, 0.080, rx=-90):                       # lucecita de que está conectada
        o.cilindro(0.0014, 0.0008, "luz_pantalla", 6, "#8fe0c8")
    if o.fino:                                                     # costura de la funda, por la orilla de arriba y la de abajo
        for z in (0.0105, 0.0845):
            q = rect_redondo(0.1706, 0.0856, 0.0411, 9); pespunte(o, [(x, y, z) for x, y in [*q, q[0]]], "#5f706e", r=0.0005, paso=0.0050)


# ── Minibar y café ──────────────────────────────────────────────────────────────────────────────────────────
@objeto("cafetera_capsulas", "Cafetera de cápsulas", "minibar", medidas=(0.13, 0.30, 0.27), donde="minibar", max_tris=1250, v=2)
def cafetera_capsulas(o):
    """Cuerpo esmaltado de una pieza que vuela sobre la charola, palanca de acero, tanque de agua atrás y rejilla."""
    MA = "#f1ede3"; k = 6 if o.fino else 3
    R = lambda w, d, y0, z, r: [(x, y + y0, z) for x, y in rect_redondo(w, d, r, k)]
    lofta(o, [*([R(0.112, 0.196, -0.036, 0.0, 0.028)] if o.fino else []), R(0.116, 0.200, -0.036, 0.004, 0.030), R(0.114, 0.190, -0.040, 0.060, 0.030), R(0.110, 0.180, -0.044, 0.120, 0.030)], "brillo", MA, 60, tapas=(True, False))        # columna
    lofta(o, [*([R(0.060, 0.086, 0.070, 0.1290, 0.022)] if o.fino else []), R(0.084, 0.140, 0.046, 0.1300, 0.026), R(0.104, 0.232, 0.000, 0.1360, 0.034), R(0.112, 0.256, -0.008, 0.1500, 0.038), R(0.114, 0.258, -0.008, 0.1800, 0.038), R(0.110, 0.250, -0.010, 0.2080, 0.036), R(0.098, 0.226, -0.012, 0.2260, 0.034), R(0.070, 0.180, -0.014, 0.2350, 0.030)], "brillo", MA, 70)   # cabeza
    with o.en(0, 0.092, 0.110):                                    # salida del café
        o.revolucion([(0.0045, 0.0010), (0.0060, 0), (0.0088, 0.0030), (0.0130, 0.0060), (0.0145, 0.0100), (0.0145, 0.0220)], "acero_pulido", 9, suave=50)
    with o.en(0, 0.078, 0):                                        # charola de goteo con rejilla
        losa(o, 0.112, 0.142, 0.0165, "satinado", "#2a2a2c", re=0.022, canto=0.003, n=4)
        for i in range(7 if o.fino else 5):
            with o.en(0, -0.040 + i * (0.0155 if o.fino else 0.0232), 0.0163):
                o.caja(0.090 - 0.004 * abs(i - 3) * o.fino, 0.0062, 0.0022, "acero_cepillado")
    p = curva([(-0.0590, -0.030, 0.188), (-0.0605, -0.008, 0.226), (-0.0575, 0.034, 0.2490), (-0.0440, 0.0480, 0.2500), (0.0440, 0.0480, 0.2500), (0.0575, 0.034, 0.2490), (0.0605, -0.008, 0.226), (0.0590, -0.030, 0.188)], 3 if o.fino else 1)      # palanca en U, recostada sobre la cabeza
    o.tubo(p, 0.0062, "acero_pulido", 6)
    for s in (-1, 1):
        with o.en(s * 0.0555, -0.030, 0.188, ry=s * 90):
            o.revolucion([(0.0125, 0), (0.0122, 0.0055), (0, 0.0074)], "acero_pulido", 10)
    with o.en(0, -0.140 + 0.008, 0.012):                           # tanque con su agua y tapa
        lofta(o, [R(0.104, 0.036, 0, 0.0, 0.014), R(0.108, 0.040, 0, 0.004, 0.016), R(0.108, 0.040, 0, 0.196, 0.016)], "cristal", None, 50, tapas=(True, False)); lofta(o, [R(0.102, 0.034, 0, 0.006, 0.013), R(0.102, 0.034, 0, 0.128, 0.013)], "cristal", None, 50, tapas=(False, True))
        lofta(o, [R(0.110, 0.042, 0, 0.196, 0.016), R(0.111, 0.043, 0, 0.199, 0.016), R(0.108, 0.040, 0, 0.206, 0.015)], "satinado", "#2a2a2c", 40)
    for s in (-1, 1):                                              # corto y largo, arriba: al frente parecían una cara
        with o.en(s * 0.017, -0.050, 0.2348):
            o.revolucion([(0.0095, 0), (0.0092, 0.0026), (0.0074, 0.0030), (0, 0.0026)], "laton", 8, suave=40)


@objeto("capsulas_cafe", "Cápsulas de café en su caja", "minibar", medidas=(0.21, 0.125, 0.053), donde="minibar, junto a la cafetera", max_tris=1010, v=3)
def capsulas_cafe(o):
    losa(o, 0.21, 0.125, 0.0225, "madera_obj", "nogal", re=0.006, canto=0.002, n=2)
    for i, c in enumerate(("#8a5a2a", "#24506a", "#7a1f1f", "#c9a24a", "#2f5a4a", "#1f1f22", "#b9512f", "#8a7a9a", "#c9a24a", "#24506a")):
        x, y = -0.078 + (i % 5) * 0.039, -0.027 + (i // 5) * 0.054
        with o.en(x, y, 0.0226):                                   # el hueco donde encaja, y la cápsula con su reborde
            o.revolucion([(0.0190, 0.0001), (0, 0.0002)], "madera_obj", 12, "#24130a") if o.fino else None
            o.revolucion(ralo(o, [(0.0176, 0.0), (0.0182, 0.0008), (0.0178, 0.0018), (0.0148, 0.0024), (0.0142, 0.0060), (0.0118, 0.0245), (0.0090, 0.0282), (0.0060, 0.0276), (0, 0.0280)], 0, 3, 4, 7), "brillo", 11, [c, c, mezcla(c, "#ffffff", 0.10)] + [c] * 5 + [mezcla(c, "#ffffff", 0.15)] if o.fino else c, suave=50)


@objeto("hervidor", "Hervidor de cuello de cisne", "minibar", medidas=(0.27, 0.165, 0.192), donde="minibar", max_tris=1060, v=3)
def hervidor(o):
    o.revolucion([(0.074, 0), (0.0800, 0.0022), (0.0805, 0.0120), (0.0770, 0.0170), (0.0600, 0.0182)], "satinado", 18, "#2a2a2c", suave=50)
    with o.en(0, 0, 0.018):
        o.revolucion(ralo(o, [(0.0710, 0), (0.0745, 0.0012), (0.0765, 0.0055), (0.0750, 0.0220), (0.0690, 0.0580), (0.0590, 0.0960), (0.0505, 0.1230), (0.0475, 0.1310), (0.0475, 0.1345), (0.0445, 0.1350)], 1, 3, 6), "acero_cepillado", 20, suave=60)
        o.revolucion([(0.0450, 0.1340), (0.0440, 0.1400), (0.0360, 0.1460), (0.0180, 0.1495), (0, 0.1500)], "acero_cepillado", 18, suave=60)
        with o.en(0, 0, 0.1490):
            o.revolucion([(0.0050, 0), (0.0045, 0.0045), (0.0092, 0.0090), (0.0112, 0.0150), (0.0088, 0.0205), (0, 0.0225)], "madera_obj", 12, "nogal", suave=80)
        q = curva([(-0.064, 0, 0.028), (-0.092, 0, 0.034), (-0.106, 0, 0.066), (-0.110, 0, 0.108), (-0.124, 0, 0.143), (-0.144, 0, 0.150), (-0.155, 0, 0.143)], 3 if o.fino else 2)
        o.tubo(q, [0.0118 - 0.0066 * (i / (len(q) - 1)) ** 0.6 for i in range(len(q))], "acero_cepillado", 7, tapas=False)
        o.tubo(curva([(0.049, 0, 0.122), (0.076, 0, 0.138), (0.103, 0, 0.134), (0.113, 0, 0.108), (0.110, 0, 0.066), (0.098, 0, 0.040)], 4 if o.fino else 2), np.interp(np.linspace(0, 10, 21 if o.fino else 11), range(11), [0.0060, 0.0075, 0.0088, 0.0098, 0.0105, 0.0108, 0.0106, 0.0104, 0.0100, 0.0092, 0.0070]), "madera_obj", 7, "nogal", aplasta=0.8, suave=80)
        with o.en(0.0715, 0, 0.0040):
            o.caja(0.010, 0.016, 0.012, "satinado", "#2a2a2c", r=0.002)
        if o.fino:
            anillo(o, 0.0478, 0.0010, "acero_cepillado", n=36, lados=4, z=0.1325)


@objeto("caja_tes", "Caja de tés abierta", "minibar", medidas=(0.24, 0.148, 0.155), donde="minibar", max_tris=820, v=2)
def caja_tes(o):
    N2 = mezcla("nogal", "#000000", 0.18)
    for dx, dy, x, y, g in ((0.24, 0.008, 0, 0.066, 0), (0.24, 0.008, 0, -0.066, 0), (0.008, 0.124, 0.116, 0, 1), (0.008, 0.124, -0.116, 0, 1)):
        with o.en(x, y, 0):
            o.caja(dx, dy, 0.072, "madera_obj", N2 if g else "nogal", r=0.0012)
    for x in (-0.039, 0.039):
        with o.en(x, 0, 0.005):
            o.caja(0.004, 0.124, 0.058, "madera_obj", N2)
    with o.en(0, 0, 0.001):
        o.caja(0.236, 0.130, 0.005, "madera_obj", mezcla("nogal", "#000000", 0.35))
    with o.en(0, -0.0705, 0.0705, rx=14):                          # tapa abierta, con marco y su tarjeta por dentro
        with o.en(0, 0, 0):
            losa(o, 0.24, 0.007, 0.086, "madera_obj", "nogal", re=0.0015, canto=0.001, n=1)
        for dx, dz, x, z in ((0.24, 0.010, 0, 0), (0.24, 0.010, 0, 0.076), (0.010, 0.066, 0.115, 0.010), (0.010, 0.066, -0.115, 0.010)):
            with o.en(x, 0.0075, z):
                o.caja(dx, 0.009, dz, "madera_obj", N2)
        cara(o, "tes", 0.112, 0.066, y=0.0042, z=0.0105)
    for x in (-0.085, 0.085):                                      # bisagras
        o.tubo([(x - 0.010, -0.0705, 0.0725), (x + 0.010, -0.0705, 0.0725)], 0.0026, "laton", 6)
    with o.en(0, 0.0702, 0.052):
        o.caja(0.016, 0.0016, 0.012, "laton")
    g = np.random.default_rng(3)
    for k, cel in enumerate(("sn_te_verde", "sn_te_negro", "sn_manzanilla")):
        c = ("#7fa06a", "#5a2f2a", "#e8c65a")[k]
        for i in range(8):                                         # sobres: unos más altos, otros ladeados
            with o.en(-0.0775 + k * 0.0775 + g.uniform(-0.0015, 0.0015), -0.052 + i * 0.0138, 0.006, rx=-7 + g.uniform(-2, 3), ry=g.uniform(-1.6, 1.6)):
                o.caja(0.064, 0.0022, 0.066 + g.uniform(-0.002, 0.004), "papel", mezcla(c, "#ffffff", 0.10 * (i % 2)))
        cara(o, cel, 0.062, 0.066, x=-0.0775 + k * 0.0775, y=0.0490, z=0.0065, rx=7)
    if o.fino:                                                     # tornillos de las bisagras, y los hilos de los sobres del frente
        for x in (-0.085, 0.085):
            for d in (-0.006, 0.006):
                with o.en(x + d, -0.0665, 0.0722):
                    o.esfera(0.0012, "laton", 8, 5)
        for k in range(3):
            x = -0.0775 + k * 0.0775; o.tubo([(x - 0.012, 0.0402, 0.0722), (x - 0.004, 0.0440, 0.0735), (x + 0.007, 0.0445, 0.0690)], 0.0004, "papel", 3, "#fbf8f0", tapas=False)
            with o.en(x + 0.007, 0.0440, 0.0610, rx=7):
                o.caja(0.009, 0.0004, 0.009, "papel", "#fbf8f0")


@objeto("hielera_cuarto", "Hielera de latón y piel", "minibar", medidas=(0.222, 0.165, 0.238), donde="minibar", max_tris=960, v=3)
def hielera_cuarto(o):
    o.revolucion([(0.0680, 0), (0.0750, 0.0010), (0.0765, 0.0045), (0.0765, 0.0100)], "laton", 17, suave=50); o.revolucion([(0.0772, 0.0085), (0.0778, 0.0095), (0.0800, 0.1690), (0.0790, 0.1705)], "cuero", 17, CUERO, suave=50)
    o.revolucion([(0.0790, 0.1700), (0.0815, 0.1715), (0.0820, 0.1800), (0.0800, 0.1830), (0.0760, 0.1830)], "laton", 17, suave=50)
    o.revolucion(ralo(o, [(0.0790, 0.1832), (0.0822, 0.1850), (0.0815, 0.1920), (0.0700, 0.2010), (0.0450, 0.2085), (0.0120, 0.2105), (0, 0.2105)], 5), "laton", 17, suave=60)
    with o.en(0, 0, 0.2100):
        o.revolucion([(0.0052, 0), (0.0045, 0.0050), (0.0100, 0.0095), (0.0128, 0.0165), (0.0100, 0.0235), (0, 0.0260)], "madera_obj", 10, "nogal", suave=80)
    for s in (-1, 1):                                              # asas con su placa
        with o.en(s * 0.0800, 0, 0.130, ry=s * 90):
            losa(o, 0.052, 0.020, 0.0025, "laton", re=0.008, canto=0.0008, n=1)
        o.tubo(curva([(s * 0.080, 0, 0.146), (s * 0.097, 0, 0.146), (s * 0.1065, 0, 0.138), (s * 0.1065, 0, 0.122), (s * 0.097, 0, 0.114), (s * 0.080, 0, 0.114)], 4 if o.fino else 2), 0.0042, "laton", 6 if o.fino else 4, suave=80)
    if o.fino:
        for z in (0.0150, 0.1640):
            pespunte(o, [((0.0779 + 0.0020 * z / 0.17) * math.cos(q), (0.0779 + 0.0020 * z / 0.17) * math.sin(q), z) for q in np.linspace(0, 2 * PI, 70)], "#e6cf9a", paso=0.0062, mat="cuero")


def _bolsa_botana(cel, c):
    """Bolsita inflada: panza irregular, arrugas que nacen en los sellos y los sellos planos con su dentado."""
    def f(o):
        w, h = 0.115, 0.165; nu, nv = (16, 18) if o.fino else (8, 9); cc = mezcla(c, "#ffffff", 0.18)

        def g(u, v, s, sale=0.0):
            a = 2 * u - 1; q = min(1.0, max(0.0, (v - 0.075) / 0.85)); pan = math.sin(PI * q) ** 0.55 if 0 < q < 1 else 0.0; e = (1 - abs(a) ** 3.2) * pan
            ar = 0.0022 * math.sin(a * 17 + s) * (math.exp(-(q / 0.16) ** 2) + math.exp(-((1 - q) / 0.16) ** 2)) * (1 - a * a) * (0 < q < 1)
            return (a * w / 2 * (1 - 0.075 * pan * abs(a)), s * (0.0235 * e * (1 + 0.10 * math.sin(a * 3 + v * 5)) + ar + 0.0005 + sale), v * h)
        for s in (1, -1):
            o.rejilla(lambda u, v, s=s: g(u, v, s), nu, nv, "brillo", lambda P: np.where(((P[:, 2] < 0.011) | (P[:, 2] > 0.155))[:, None], cc[None], mezcla(c, c, 0)[None]), voltea=s > 0)
        u0, v0, u1, v1 = ATLAS.uv(cel)
        j0, j1 = round(nv * 0.09), round(nv * 0.92)              # lo impreso calca los mismos renglones de la bolsa: así ningún pliegue lo atraviesa
        o.rejilla(lambda u, v: g(u, (j0 + v * (j1 - j0)) / nv, 1, 0.0012), nu, j1 - j0, IMP, uv=(u1, v0, u0, v1), voltea=True)
        n = 38                                                     # dentado de los sellos
        for z, d in ((0.0, -0.0022), (h, 0.0022)):
            o.malla([(-w / 2 + w * i / n, 0.0004, z + (d if i % 2 else 0)) for i in range(n + 1)] + [(-w / 2, 0.0004, z - d * 0.2), (w / 2, 0.0004, z - d * 0.2)], [(i, i + 1, i + 2) for i in range(0, n - 1, 2)], "brillo", cc) if o.fino else None
    return f


objeto("botana_platano", "Bolsita de plátano con limón", "minibar", medidas=(0.115, 0.05, 0.165), donde="minibar", max_tris=480, v=3)(_bolsa_botana("bt_platano", "#f0c94a"))
objeto("botana_nuez", "Bolsita de nuez y miel", "minibar", medidas=(0.115, 0.05, 0.165), donde="minibar", max_tris=480, v=3)(_bolsa_botana("bt_nuez", "#a8643a"))
objeto("botana_yuca", "Bolsita de yuca crujiente", "minibar", medidas=(0.115, 0.05, 0.165), donde="minibar", max_tris=480, v=3)(_bolsa_botana("bt_yuca", "#d8573a"))
objeto("botana_mango", "Bolsita de mango seco", "minibar", medidas=(0.115, 0.05, 0.165), donde="minibar", max_tris=480, v=3)(_bolsa_botana("bt_mango", "#ee8f2a"))


@objeto("barra_cacao", "Barras de cacao de la isla", "minibar", medidas=(0.090, 0.170, 0.031), donde="minibar, buró", max_tris=220, v=3)
def barra_cacao(o):
    for i, (cel, c) in enumerate((("sn_galleta", "#e8efe6"), ("sn_cacao", "#3a2018"))):
        with o.en(0.003 * i, 0, i * 0.0146, rz=5 * i):             # papel doblado sobre papel dorado; la de arriba ya se probó
            if i:
                losa(o, 0.0710, 0.148, 0.0098, "comida", "#4a2816", re=0.0015, canto=0.0010, n=1) if o.fino else o.caja(0.0710, 0.148, 0.0098, "comida", "#4a2816")
                for q in range(4):                                 # los cuadritos, cada uno con su canto matado
                    with o.en(-0.0264 + 0.0176 * q, 0.0665, 0.0096):
                        o.extrusion([(-0.0078, -0.0066), (0.0078, -0.0066), (0.0078, 0.0066), (-0.0078, 0.0066)], 0.0022, "comida", "#5a3420", bisel=0.0012) if o.fino else o.caja(0.0152, 0.0130, 0.0020, "comida", "#5a3420")
                n = 17 if o.fino else 7; X = np.linspace(-0.0372, 0.0372, n); D = [0.0585 + 0.0024 * math.sin(k * 2.9) + 0.0012 * math.sin(k * 5.3) for k in range(n)]      # el dorado, roto a mano
                for z, s in ((0.0126, 1), (0.0, -1)):
                    o.malla([(x, y, z + 0.0006 * math.sin(k * 2.1 + y * 90) * (y > 0.05)) for k, x in enumerate(X) for y in (0.040, D[k])], [t for k in range(n - 1) for t in (((2 * k, 2 * k + 2, 2 * k + 3), (2 * k, 2 * k + 3, 2 * k + 1)) if s > 0 else ((2 * k, 2 * k + 3, 2 * k + 2), (2 * k, 2 * k + 1, 2 * k + 3)))], "satinado", ORO, 25)
                for s in (-1, 1):
                    o.malla([(s * 0.0372, 0.040, 0), (s * 0.0372, D[0], 0), (s * 0.0372, D[0], 0.0126), (s * 0.0372, 0.040, 0.0126)], [(0, 1, 2), (0, 2, 3)] if s > 0 else [(0, 2, 1), (0, 3, 2)], "satinado", ORO)
            else:
                losa(o, 0.0745, 0.160, 0.0128, "satinado", ORO, re=0.002, canto=0.002, n=1) if o.fino else o.caja(0.0745, 0.160, 0.0128, "satinado", ORO)
            with o.en(0, -0.010, -0.0002):
                losa(o, 0.0780, 0.134, 0.0142, "papel", c, re=0.0018, canto=0.0018, n=1)
            hoja(o, cel, 0.074, 0.094, 0.0144, y=-0.026)
            with o.en(0, 0.040, 0.0140):
                o.caja(0.0786, 0.016, 0.0006, "papel", mezcla(c, ORO, 0.55))
            if o.fino and not i:                                   # el dorado de la punta va doblado en sobre: dos solapas al sesgo
                for s in (-1, 1):
                    o.malla([(s * 0.0355, 0.0590, 0.0129), (s * 0.0355, 0.0790, 0.0129), (0.0, 0.0790, 0.0134), (s * 0.0040, 0.0660, 0.0134)], [(0, 1, 2), (0, 2, 3)] if s > 0 else [(0, 2, 1), (0, 3, 2)], "satinado", mezcla(ORO, "#ffffff", 0.18), 15)


@objeto("tarro_galletas", "Tarro de galletas de coco", "minibar", medidas=(0.128, 0.128, 0.205), donde="minibar", max_tris=1210, v=4)
def tarro_galletas(o):
    for i in range(8):                                             # galletas de canto irregular, acomodadas como caen
        a, k = i * 2.4, i // 3; n = 16 if o.fino else 9; r = 0.0265; c = mezcla("#dcae68", "#9a5f24", 0.10 * (i % 3))
        with o.en(0.023 * math.cos(a), 0.023 * math.sin(a), 0.009 + k * 0.0225 + 0.004 * (i % 3), rz=i * 40, rx=(12, -9, 15, -14, 8, 18, -11, 13, -7, 22)[i]):
            o.revolucion(ralo(o, [(r * 0.80, 0), (r * 0.99, 0.0028), (r, 0.0055), (r * 0.90, 0.0090), (r * 0.55, 0.0108), (0, 0.0100)], 4), "comida", n, ralo(o, [mezcla(c, "#7a4418", 0.35), mezcla(c, "#7a4418", 0.25), c, mezcla(c, "#f0d298", 0.35), mezcla(c, "#f0d298", 0.55), mezcla(c, "#f0d298", 0.45)], 4), suave=180)
            if o.fino:
                for q in range(9):                                 # chispas de coco
                    w = q * 2.4; e = r * 0.85 * math.sqrt((q + 0.5) / 9)
                    with o.en(e * math.cos(w), e * math.sin(w), 0.0102 - 0.0015 * (e / r) ** 4, rz=q * 70):
                        o.caja(0.0050, 0.0012, 0.0010, "comida", "#fbf3df")
    o.revolucion(ralo(o, [(0, 0.001), (0.050, 0.001), (0.0555, 0), (0.0605, 0.0045), (0.0620, 0.0160), (0.0620, 0.1180), (0.0590, 0.1330), (0.0530, 0.1440), (0.0520, 0.1500), (0.0545, 0.1540), (0.0545, 0.1570), (0.0510, 0.1575)], 1, 3, 8), "cristal", 17, suave=60)
    with o.en(0, 0, 0.1560):
        o.revolucion([(0.0480, -0.0060), (0.0490, 0), (0.0565, 0.0004), (0.0580, 0.0030), (0.0575, 0.0140), (0.0530, 0.0190), (0.0300, 0.0205), (0, 0.0205)], "madera_obj", 19, "teca", suave=45)
        with o.en(0, 0, 0.0200):
            o.revolucion([(0.0070, 0), (0.0062, 0.0045), (0.0110, 0.0095), (0.0135, 0.0165), (0.0105, 0.0240), (0, 0.0265)], "madera_obj", 14, "teca", suave=80)
    etiqueta(o, "sn_galleta", 0.0621, 0.030, 0.100, seg=8)
    if o.fino:                                                     # cordel de ixtle en el cuello, con su moño
        for z in (0.1465, 0.1485, 0.1505):
            anillo(o, 0.0533, 0.0011, "mate", "#b79a62", n=30, lados=4, z=z)
        for s in (-1, 1):
            o.tubo(curva([(0, 0.0545, 0.1485), (s * 0.012, 0.0600, 0.1540), (s * 0.019, 0.0610, 0.1480), (s * 0.010, 0.0590, 0.1440), (0, 0.0545, 0.1485)], 4), 0.0011, "mate", 4, "#b79a62", tapas=False); o.tubo(curva([(0, 0.0550, 0.1485), (s * 0.006, 0.0620, 0.1380), (s * 0.010, 0.0640, 0.1240)], 4), 0.0011, "mate", 4, "#b79a62")


@objeto("frutero_cuarto", "Frutero con fruta de la isla", "minibar", medidas=(0.29, 0.29, 0.172), donde="minibar, mesa de centro", max_tris=1900, v=3)
def frutero_cuarto(o):
    """Frutero torneado de olivo; naranja con poro y ombligo, manzanas con hombros y hoyo, y un racimo de plátanos con su cabo."""
    o.revolucion(ralo(o, [(0, 0.001), (0.050, 0.001), (0.0555, 0), (0.0590, 0.0030), (0.0550, 0.0075), (0.0470, 0.0130), (0.0560, 0.0185), (0.0980, 0.0320), (0.1300, 0.0530), (0.1425, 0.0690), (0.1435, 0.0730), (0.1405, 0.0745), (0.1250, 0.0590), (0.0900, 0.0400), (0.0400, 0.0290), (0, 0.0275)], 1, 3, 10), "madera_obj", 21, "olivo", suave=60)
    fr = [(0.060, 0.030, 0.0420, 0.041, "#e08a3a", 0), (-0.045, 0.058, 0.0430, 0.040, "#c9382a", 1), (-0.058, -0.036, 0.0420, 0.041, "#d9a23a", 1), (0.036, -0.056, 0.0420, 0.039, "#e08a3a", 0), (0.004, 0.010, 0.0860, 0.040, "#a9b84a", 1)]
    for i, (x, y, z, r, c, man) in enumerate(fr):
        with o.en(x, y, z, rz=i * 50, rx=(12, -16, 20, -10, 14)[i]):
            nu, nv = (26, 18) if o.fino else (11, 8)
            def g(u, v, r=r, man=man, i=i):
                a, b = 2 * PI * u, PI * (1 - v); h = -math.cos(b); q = math.sin(b)
                if man:
                    k = r * (1 + 0.035 * math.sin(a * 5 + i) * (abs(h) ** 2)); hoyo = 0.30 * math.exp(-((1 - abs(h)) / 0.035)) * (1 if h > 0 else 0.7)
                    return (k * q ** 0.82 * math.cos(a) * (1 + 0.06 * h), k * q ** 0.82 * math.sin(a) * (1 + 0.06 * h), r * 0.92 * (1 + h * (0.93 - hoyo)))
                return (r * q * math.cos(a), r * q * math.sin(a), r * 0.96 * (1 + h * (1 - 0.10 * math.exp(-((1 - abs(h)) / 0.02)))))
            def col(P, r=r, c=c, man=man, i=i):
                h = P[:, 2:3] / (2 * r); a = np.arctan2(P[:, 1:2], P[:, 0:1]); t = np.clip(0.42 + 0.32 * np.sin(a * 1 + i) + 0.20 * np.sin(a * 13 + h * 5) * o.fino - 0.5 * (h - 0.5) + 0.7 * np.exp(-((1 - h) / 0.10) ** 2), 0, 1) if man else np.clip(0.25 + 0.2 * np.sin(a * 2 + h * 4), 0, 1)
                return mezcla(c, c, 0)[None] * (1 - t * 0.55) + mezcla("#d9c25a" if man else "#f0a03a", "#d9c25a" if man else "#f0a03a", 0)[None] * t * 0.55
            o.rejilla(g, nu, nv, "comida_brillo", col, voltea=True)
            if man:
                o.tubo([(0, 0, r * 1.52), (0.0015, 0, r * 1.80), (0.0050, 0.001, r * 2.10)], [0.0010, 0.0011, 0.0017], "mate", 5, "#4a3420")
            else:
                with o.en(0, 0, r * 1.83):
                    o.revolucion([(0.0042, 0), (0.0030, 0.0016), (0, 0.0014)], "mate", 6, "#6a7a34")
    cabo = np.array([-0.128, -0.052, 0.110])                      # racimo: los tres nacen del mismo cabo
    for i in range(3):
        p = curva([cabo, cabo + [0.018, -0.006 - 0.004 * i, 0.004 + 0.004 * i], (-0.060, -0.092 + 0.020 * i, 0.120 + 0.009 * i), (0.010, -0.104 + 0.026 * i, 0.108 + 0.010 * i), (0.066, -0.098 + 0.028 * i, 0.084 + 0.008 * i), (0.082, -0.094 + 0.028 * i, 0.076 + 0.008 * i)], 3 if o.fino else 2); n = len(p); t = np.linspace(0, 1, n)
        rr = np.interp(t, [0, 0.10, 0.22, 0.40, 0.70, 0.90, 0.965, 1], [0.0046, 0.0048, 0.0095, 0.0162, 0.0165, 0.0095, 0.0042, 0.0036])
        o.tubo(p, rr, "comida_brillo", 6 if not o.fino else 5, "#ecc23a", suave=45 if o.fino else 75); o.tubo([p[-1] - (p[-1] - p[-2]) * 0.3, p[-1] + (p[-1] - p[-2]) * 0.25], rr[-2:] * 1.05, "mate", 5, "#4a3a20")
    o.tubo([cabo + [-0.016, 0.002, 0.004], cabo + [0.004, 0, 0]], [0.0060, 0.0078], "mate", 6, "#6a5a26")


def _lata(cel, c, abajo):
    def f(o):
        n = 21
        o.revolucion([(0, 0.0030), (0.0200, 0.0030), (0.0222, 0), (0.0245, 0.0015), (0.0285, 0.0090), (0.0287, 0.0105)], "satinado", n, "#cfd2d4", suave=50); o.revolucion([(0.0287, 0.0105), (0.0287, 0.0481)], "satinado", n, abajo); o.revolucion([(0.0287, 0.0481), (0.0287, 0.1255), (0.0282, 0.1284), (0.0272, 0.1312)], "satinado", n, c, suave=70)
        o.revolucion(ralo(o, [(0.0272, 0.1312), (0.0252, 0.1375), (0.0258, 0.1395), (0.0256, 0.1410), (0.0240, 0.1410), (0.0232, 0.1368), (0, 0.1366)], 2), "satinado", n, "#d8dadc", suave=60)
        etiqueta(o, cel, 0.0287, 0.0130, 0.1240, seg=13, marco=False)
        with o.en(0, 0.003, 0.1367):                               # abrefácil con su ojo y la boca marcada
            o.tubo([(0.0050 * math.cos(q), 0.0062 + 0.0048 * math.sin(q), 0.0012) for q in np.linspace(0, 2 * PI, 8)[:-1]], 0.0009, "acero_pulido", 3, cerrado=True)
            with o.en(0, -0.0030, 0.0004):
                losa(o, 0.0110, 0.0100, 0.0012, "acero_pulido", re=0.0040, canto=0.0004, n=2)
        if o.fino:
            for q in range(46):                                    # rocío: viene del frío; las gotas gordas dejan su rastro
                a = q * 2.4 + 0.3 * math.sin(q * 5); z = 0.016 + 0.108 * ((q * 0.618) % 1); r = 0.0291; t = 0.0004 + 0.0004 * ((q * 7) % 5) / 4
                with o.en(r * math.cos(a), r * math.sin(a), z):
                    o.esfera(t * 1.5, "cristal", 3, 2, sz=1.25)
                if q % 13 == 0:
                    o.tubo([(r * math.cos(a), r * math.sin(a), z), (r * math.cos(a + 0.02), r * math.sin(a + 0.02), z + 0.009), (r * math.cos(a), r * math.sin(a), z + 0.017)], [0.0007, 0.0004, 0.0001], "cristal", 3, tapas=False)
    return f


objeto("lata_coco", "Lata de agua de coco", "minibar", medidas=(0.0575, 0.0575, 0.141), donde="minibar", max_tris=700, v=4)(_lata("lt_coco", "#e6f1ee", "#b0b7b4"))
objeto("lata_quina", "Lata de tónica de quina", "minibar", medidas=(0.0575, 0.0575, 0.141), donde="minibar", max_tris=700, v=4)(_lata("lt_quina", "#24424e", "#162f39"))
objeto("lata_tamarindo", "Lata de tamarindo con gas", "minibar", medidas=(0.0575, 0.0575, 0.141), donde="minibar", max_tris=700, v=4)(_lata("lt_tamarindo", "#b9512f", "#873b1d"))


def _mini(c, cel, tipo):
    """Botellita: el ron en frasco de hombros cuadrados, el mezcal en garrafa con corcho y la ginebra alta y delgada."""
    def f(o):
        pf = {"mezcal": [(0, 0.001), (0.0150, 0.001), (0.0168, 0), (0.0180, 0.0025), (0.0178, 0.0400), (0.0160, 0.0520), (0.0105, 0.0650), (0.0076, 0.0720), (0.0072, 0.0870), (0.0084, 0.0880), (0.0084, 0.0910), (0.0060, 0.0912)],
              "ron": [(0, 0.001), (0.0150, 0.001), (0.0165, 0), (0.0180, 0.0020), (0.0180, 0.0560), (0.0165, 0.0600), (0.0085, 0.0660), (0.0072, 0.0700), (0.0070, 0.0860), (0.0080, 0.0870), (0.0080, 0.0890), (0.0060, 0.0890)],
              "ginebra": [(0, 0.001), (0.0140, 0.001), (0.0155, 0), (0.0168, 0.0020), (0.0172, 0.0600), (0.0150, 0.0680), (0.0090, 0.0740), (0.0070, 0.0780), (0.0068, 0.0880), (0.0078, 0.0890), (0.0078, 0.0905), (0.0060, 0.0905)]}[tipo]
        o.revolucion(ralo(o, pf, 1, 9, 10), "vidrio_color", 18 if tipo == "mezcal" else 20, c, suave=60)
        etiqueta(o, cel, 0.0181 if tipo != "ginebra" else 0.0173, 0.010, 0.0445 if tipo != "ginebra" else 0.050, seg=6)
        with o.en(0, 0, pf[-1][1] - 0.006):
            if tipo == "mezcal":
                o.revolucion([(0.0060, 0), (0.0062, 0.0062), (0.0088, 0.0066), (0.0092, 0.0145), (0.0075, 0.0165), (0, 0.0168)], "mate", 12, "corcho", suave=45)
                if o.fino:                                         # cordel de ixtle en el cuello
                    for z in (-0.0030, -0.0014, 0.0002):
                        anillo(o, 0.0078, 0.0009, "mate", "#b79a62", n=12, lados=4, z=z - 0.004)
            else:
                o.revolucion([(0.0086, -0.006), (0.0088, 0.0080), (0.0074, 0.0096), (0, 0.0098)], "laton", 15, suave=45)
                if o.fino:                                         # la tira que se rompe al abrir, y la estría de la tapa
                    for z in (-0.0022, -0.0004):
                        anillo(o, 0.0088, 0.0003, "laton", "#6a4c22", n=16, lados=3, z=z)
                    for i in range(16):
                        with o.en(0.0088 * math.cos(i * PI / 8), 0.0088 * math.sin(i * PI / 8), 0.0012, rz=i * 22.5):
                            o.caja(0.0004, 0.0009, 0.0062, "laton")
    return f


objeto("mini_mezcal", "Botellita de mezcal", "minibar", medidas=(0.0365, 0.0365, 0.102), donde="minibar", max_tris=400, v=4)(_mini("#e8e2c8", "et_mezcal", "mezcal"))
objeto("mini_ron", "Botellita de ron", "minibar", medidas=(0.0365, 0.0365, 0.093), donde="minibar", max_tris=400, v=4)(_mini("#b5651d", "et_ron", "ron"))
objeto("mini_ginebra", "Botellita de ginebra", "minibar", medidas=(0.035, 0.035, 0.0945), donde="minibar", max_tris=400, v=4)(_mini("#a9cdd2", "et_ginebra", "ginebra"))


@objeto("sacacorchos_mesero", "Sacacorchos de mesero", "minibar", medidas=(0.125, 0.052, 0.014), donde="minibar", max_tris=640, v=2)
def sacacorchos_mesero(o):
    """Mango de nogal entre dos placas de acero, con la espiral abierta, la palanca de dos tiempos y la navajita."""
    m = 9 if o.fino else 6; Y = np.linspace(-0.058, 0.058, 11 if o.fino else 8)
    for z, h, k, mt, cc in ((0.0014, 0.0030, 1.0, "madera_obj", "nogal"), (0.0044, 0.0040, 0.90, "acero_pulido", None), (0.0084, 0.0036, 1.0, "madera_obj", "nogal")):
        c = [(x, (0.0085 - 0.0014 * math.cos(x * 60) - (0.0025 if abs(x) > 0.055 else 0)) * k + 0.0022 * math.sin(x * 26)) for x in Y] + [(x, (-0.0085 + 0.0012 * math.cos(x * 60) + (0.0025 if abs(x) > 0.055 else 0)) * k + 0.0022 * math.sin(x * 26)) for x in Y[::-1]]
        with o.en(0, 0, z):
            o.extrusion(c[::-1], h, mt, cc, bisel=0.0009 if mt == "madera_obj" and o.fino else 0, fondo=True)
    n = 60 if o.fino else 26; p = [(0.022, 0.006, 0.0064), (0.022, 0.011, 0.0064)] + [(0.022 + 0.0038 * math.cos(t * 2 * PI * 4.5) * min(1, (1 - t) * 6), 0.013 + 0.029 * t, 0.0064 + 0.0038 * math.sin(t * 2 * PI * 4.5) * min(1, (1 - t) * 6)) for t in np.linspace(0, 1, n)]
    o.tubo(p, [0.0013] * (len(p) - 3) + [0.0010, 0.0007, 0.0002], "acero_pulido", 4)
    with o.en(-0.052, 0.004, 0.0046, rz=28):                       # palanca con sus dos apoyos
        o.extrusion([(-0.004, 0), (0.004, 0), (0.0045, 0.012), (0.0028, 0.016), (0.0045, 0.020), (0.0040, 0.030), (0.0060, 0.0345), (-0.0050, 0.0345), (-0.0045, 0.012)], 0.0036, "acero_pulido", fondo=True)
    for x in (-0.050, 0.020, 0.050):
        with o.en(x, 0.0022 * math.sin(x * 26), 0.0120):
            o.revolucion([(0.0022, 0), (0.0018, 0.0008), (0, 0.0011)], "acero_pulido", 8)


@objeto("carta_minibar", "Carta del minibar", "minibar", medidas=(0.125, 0.045, 0.202), donde="minibar", max_tris=90, v=3)
def carta_minibar(o):
    losa(o, 0.120, 0.044, 0.0095, "madera_obj", "nogal", re=0.004, canto=0.002, n=2)
    with o.en(0, 0.0045, 0.0050, rx=7):
        with o.en(0, 0, 0):
            o.caja(0.122, 0.0014, 0.198, "papel", "#efe6d2")
    cara(o, "carta_minibar", 0.1215, 0.1975, y=0.0056, z=0.0052, rx=7)


@objeto("charola_cafe", "Charola de laca para café", "minibar", medidas=(0.40, 0.26, 0.022), donde="minibar", max_tris=370, v=2)
def charola_cafe(o):
    c = rect_redondo(0.386, 0.246, 0.030, 3 if not o.fino else 9)
    R = lambda k, z: [(x * (1 - k / 0.193), y * (1 - k / 0.123), z) for x, y in c]
    lofta(o, [R(0.004, 0.0), R(0.0, 0.0012), R(0.0, 0.0062), R(0.0035, 0.0072)], "brillo", NOCHE, 40)
    o.tubo([(x * 1.008, y * 1.012, 0.0130) for x, y in c], 0.0088, "madera_obj", 7, "nogal", cerrado=True, aplasta=0.42)
    if o.fino:                                                     # filete dorado en la laca
        o.tubo([(x * 0.93, y * 0.89, 0.0072) for x, y in c], 0.0007, "madera_obj", 4, "#c9a24a", cerrado=True)


@objeto("bote_utensilios", "Vasito con cucharitas y agitadores", "minibar", medidas=(0.072, 0.072, 0.168), donde="minibar", max_tris=720, v=3)
def bote_utensilios(o):
    o.revolucion(ralo(o, [(0, 0.001), (0.0275, 0.001), (0.0300, 0), (0.0328, 0.0030), (0.0335, 0.0400), (0.0330, 0.0830), (0.0318, 0.0855), (0.0303, 0.0835), (0.0300, 0.0080), (0, 0.0065)], 1), "loza", 18, "#efe7d6", suave=60)
    for i in range(7):
        a = math.radians(i * 51.4 + 8); ca, sa = math.cos(a), math.sin(a); h = 0.128 + 0.008 * (i % 3); r = 0.0275
        q = [(-0.012 * ca, -0.012 * sa, 0.010), (0.004 * ca, 0.004 * sa, 0.045), (r * ca, r * sa, h)]
        if i % 2:                                                  # cucharita: mango con cintura y cuenco de verdad
            o.tubo(q, [0.0024, 0.0014, 0.0017], "laton", 5, aplasta=0.6)
            with o.en(r * 1.10 * ca, r * 1.10 * sa, h + 0.013, rz=math.degrees(a), ry=16):
                nu, nv = (18, 7) if o.fino else (8, 4)
                o.rejilla(lambda u, v: (0.0042 * (1 - (v * math.cos(2 * PI * u) * 0 + v ** 2)) - 0.001, 0.0082 * v * math.sin(2 * PI * u), 0.0145 * v * math.cos(2 * PI * u)), nu + 1, nv - 2, "laton"); o.rejilla(lambda u, v: (0.0042 * (1 - v ** 2) + 0.0002, 0.0084 * v * math.sin(2 * PI * u), 0.0148 * v * math.cos(2 * PI * u)), nu + 1, nv - 2, "laton", voltea=True)
        else:
            o.tubo(q[:2] + [(r * ca, r * sa, h + 0.022)], [0.0026, 0.0028, 0.0026], "madera_obj", 6 if o.fino else 5, mezcla("#d2ae76", "#a87a44", 0.2 * (i % 3)), aplasta=0.62)


# ── Consola de la tele ──────────────────────────────────────────────────────────────────────────────────────
@objeto("control_tele", "Control de la tele", "consola", medidas=(0.048, 0.18, 0.017), donde="consola, buró, sofá", max_tris=260, v=3)
def control_tele(o):
    k = 6 if o.fino else 2; R = lambda w, l, z: [(x, y, z) for x, y in rect_redondo(w, l, w * 0.42, k)]
    lofta(o, [R(0.036, 0.166, 0.0), R(0.045, 0.177, 0.0030), R(0.048, 0.180, 0.0080), R(0.0465, 0.1785, 0.0125), R(0.042, 0.174, 0.0142)], "satinado", "#232629", 60)
    hoja(o, "botones", 0.033, 0.140, 0.0149, y=-0.004)
    with o.en(0, 0.056, 0.0152):                                   # rueda de mando
        o.revolucion([(0.0125, 0), (0.0120, 0.0012), (0.0072, 0.0010), (0.0065, 0.0002), (0.0055, 0.0012), (0, 0.0014)], "satinado", 14, "#3a4046", suave=40)
    if o.fino:                                                     # teclas de hule con su relieve
        for i in range(6):
            for j in range(3):                                     # cada tecla lleva arriba su pedazo del impreso, con su número
                u0, v0, u1, v1 = ATLAS.uv("botones"); du, dv = (u1 - u0) / 3, (v1 - v0) / 8; f = i + 2; y = -0.004 + 0.070 - (f + 0.5) * 0.0175
                with o.en(-0.011 + j * 0.011, y, 0.0149):
                    losa(o, 0.0084, 0.0128, 0.0011, "satinado", "#3c4246", re=0.0022, canto=0.0005, n=2, fondo=False)
                    with o.en(0, 0, 0.00115):
                        o.lamina(0.0070, 0.0112, IMP, uv=(u0 + du * (j + 0.5 - 0.32), v0 + dv * (f + 0.5 - 0.32), u0 + du * (j + 0.5 + 0.32), v0 + dv * (f + 0.5 + 0.32)))
        with o.en(0, 0.0845, 0.0104, rx=-90):                      # ojo infrarrojo
            o.extrusion(rect_redondo(0.012, 0.0032, 0.0015, 3), 0.0044, "satinado", "#1a0a0c")
        with o.en(0.0120, 0.0735, 0.0142):
            o.cilindro(0.0011, 0.0003, "satinado", 9, "#c4503a")


@objeto("libros_arte", "Pila de libros de arte", "consola", medidas=(0.33, 0.254, 0.093), donde="consola, mesa de centro", max_tris=170, v=2)
def libros_arte(o):
    libro(o, 0.30, 0.25, 0.034, "libro_mar", "#1f7f86"); libro(o, 0.28, 0.235, 0.030, "libro_arq", "#efe7d6", z=0.0345, x=0.006, rz=4); libro(o, 0.24, 0.205, 0.028, "libro_flora", "#3f5a3c", z=0.0650, x=-0.012, rz=-7)


@objeto("libros_sujetos", "Libros de pie con sujetalibros", "consola", medidas=(0.30, 0.165, 0.235), donde="consola", max_tris=1100, v=3)
def libros_sujetos(o):
    """Lomos redondos con sus nervios y títulos dorados, uno ladeado; los detienen dos piedras partidas."""
    x = -0.105; n = 7 if o.fino else 4
    for i, (w, h, c) in enumerate(((0.030, 0.225, "#1f7f86"), (0.024, 0.205, "#efe7d6"), (0.034, 0.230, "#3f5a3c"), (0.020, 0.195, "#d8573a"), (0.028, 0.215, "#24506a"), (0.022, 0.200, "#e8c25a"), (0.030, 0.222, "#7a4a3a"))):
        d = 0.140 + 0.006 * ((i * 3) % 4) / 3; t = 0.0024; g = 0.0045
        with o.en(x + w / 2, 0.072 - d / 2 - 0.004 * ((i * 5) % 3) / 2, 0, ry=2.6 if i == 6 else 0):
            for s in (-1, 1):                                      # tapas
                with o.en(s * (w / 2 - t / 2 - 0.0003), 0, 0):
                    o.caja(t, d, h, "papel", c)
            with o.en(0, -0.002, 0.004):                           # hojas, con ceja
                o.caja(w - 2 * t, d - 0.006, h - 0.008, "papel", "#ece2c9")
            L = [((w / 2 - 0.0004) * math.cos(a), d / 2 - 0.001 + g * math.sin(a)) for a in np.linspace(0, PI, n + 1)]
            o.malla([(px, py, z) for z in (0, h) for px, py in L], [q for k in range(n) for q in ((k, k + n + 2, k + n + 1), (k, k + 1, k + n + 2))] + [(n + 1, n + 1 + k, n + 2 + k) for k in range(1, n)], "papel", mezcla(c, "#000000", 0.06), 60)
            oro = "#c9a24a" if i not in (1, 5) else "#7a4a2a"
            for z, a in ((0.16, 0.0014), (0.19, 0.0014), (0.80, 0.0014), (0.83, 0.0014)) if o.fino else ((0.17, 0.0024), (0.82, 0.0024)):
                o.malla([(px * 1.01, py + 0.0004, h * z + e * a) for e in (-1, 1) for px, py in L], [q for k in range(n) for q in ((k, k + n + 2, k + n + 1), (k, k + 1, k + n + 2))], "laton", oro, 180)
            with o.en(0, d / 2 - 0.001 + g + 0.0005, h * 0.495, rz=180, rx=90):      # el tejuelo con su título
                with o.en(rz=90):
                    o.lamina(h * 0.50, min(w * 0.52, h * 0.066), IMP, uv=ATLAS.uv(f"tejuelo_{i}"))
        x += w
    for s, x0 in ((-1, -0.1265), (1, x + 0.0235)):
        q = np.random.default_rng(3 + s); m = 11 if o.fino else 7
        def f(u, v, s=s, k=q.uniform(0, 6, 4)):
            a = 2 * PI * u; b = PI * v; r = 1 + 0.10 * math.sin(a * 2 + k[0]) * math.sin(b) + 0.07 * math.sin(a * 3 + b * 4 + k[1]) + 0.04 * math.sin(a * 7 + b * 5 + k[2])
            px, py, pz = 0.022 * r * math.sin(b) ** 0.6 * math.cos(a), 0.050 * r * math.sin(b) ** 0.6 * math.sin(a), 0.044 * (1 - math.cos(b) * r)
            return (max(-0.018, min(px, 0.018)) if s * px < 0 else px * 1.0, py, max(0.0, pz))
        with o.en(x0, 0, 0):
            o.rejilla(f, m + 5, m, "piedra_obj", "#d8cdb8", voltea=True)


@objeto("caja_nacar", "Cajita forrada de nácar", "consola", medidas=(0.183, 0.123, 0.077), donde="consola, tocador", max_tris=1010, v=3)
def caja_nacar(o):
    """Caja y tapa aparte con su rendija; las teselas forran los cuatro lados y la tapa, cada una con su tono."""
    with o.en(0, 0, 0.002):
        o.caja(0.178, 0.118, 0.046, "madera_obj", "ebano", r=0.001 if o.fino else 0)
    with o.en(0, 0, 0.0495):
        o.caja(0.180, 0.120, 0.0255, "madera_obj", "ebano", r=0.0015)
    o.caja(0.170, 0.110, 0.003, "madera_obj", "ebano")
    g = np.random.default_rng(8); tono = lambda: mezcla(mezcla("#efeae0", ("#a9d6cf", "#f0c3bb", "#e6d59c", "#bdb8e4", "#b8d0ea")[g.integers(5)], g.uniform(0.15, 0.85)), "#ffffff", g.uniform(0, 0.25))      # cada esquina con su tono: el nácar cambia de color a lo largo de la misma placa
    P, T, C = [], [], []

    def tesela(cen, a, b, nn, la, lb):                             # placa plana con canto matado: 5 caras
        k = len(P); u = 8 if o.fino else 4; cen, a, b, nn = (np.array(q, float) for q in (cen, a, b, nn)); base = tono(); cs = [mezcla(base, tono(), 0.62) for _ in range(4)]
        for z, e in ((0, 0.0), (0.0008, 0.0), (0.0012, 0.0007)) if o.fino else ((0, 0.0), (0.0010, 0.0)):
            for (sa, sb), c in zip(((-1, -1), (1, -1), (1, 1), (-1, 1)), cs):
                P.append(cen + a * sa * (la / 2 - e) + b * sb * (lb / 2 - e) + nn * z); C.append(c)
        T.extend([t for r in ((0, 4) if o.fino else (0,)) for i in range(4) for t in ((k + r + i, k + r + (i + 1) % 4, k + r + 4 + (i + 1) % 4), (k + r + i, k + r + 4 + (i + 1) % 4, k + r + 4 + i))] + [(k + u, k + u + 1, k + u + 2), (k + u, k + u + 2, k + u + 3)])
    for i in range(6):
        for j in range(4):
            tesela((-0.0735 + i * 0.0294, -0.0435 + j * 0.0290, 0.0750), (1, 0, 0), (0, 1, 0), (0, 0, 1), 0.0278, 0.0274)
        for z, h in ((0.0145, 0.0208), (0.0362, 0.0200), (0.0620, 0.0210)):
            for s in (-1, 1):
                tesela((s * (-0.0735 + i * 0.0294), s * (0.0590 if z < 0.05 else 0.0600), z), (-s, 0, 0), (0, 0, 1), (0, s, 0), 0.0278, h)
    for j in range(4):
        for z, h in ((0.0145, 0.0208), (0.0362, 0.0200), (0.0620, 0.0210)):
            for s in (-1, 1):
                tesela((s * (0.0890 if z < 0.05 else 0.0900), s * (-0.0435 + j * 0.0290), z), (0, s, 0), (0, 0, 1), (s, 0, 0), 0.0274, h)
    o.malla(np.array(P), T, "brillo", np.array(C), 10)
    with o.en(0, 0.0610, 0.0500):                                  # broche
        o.revolucion([(0.0042, -0.0020), (0.0050, 0.0), (0.0040, 0.0022), (0, 0.0028)], "brillo", 9, "#c9a24a")


@objeto("caracol_rosa", "Caracol rosado", "consola", medidas=(0.21, 0.137, 0.099), donde="consola, mesa de centro, baño", max_tris=1310, v=3)
def caracol_rosa(o):
    """Caracol de labio ancho: espira con su punta, cuerpo con hombros de nudos, y el labio rosa que se abre como abanico."""
    seg, n, V = (28, 92, 5.4) if o.fino else (13, 46, 4.4); P, C = [], []
    for i in range(n + 1):
        t = i / n; a = 2 * PI * V * (t - 1) + 0.35; k = math.exp(0.42 * V * (t - 1)); L = max(0.0, (t - (1 - 0.20 / V)) / (0.20 / V)) ** 1.6      # L: el último tramo, donde se abre el labio
        for j in range(seg):
            b = 2 * PI * j / seg; hombro = math.exp(-((b - 1.15) / 0.42) ** 2); nudo = 0.30 * hombro * max(0, math.sin(a * 4.0)) ** 2 * (1 - L)
            r = 0.0310 * k * (1 + nudo); ex = 1.0 + 0.95 * L * max(0.0, math.cos(b)) + 0.40 * L * max(0, -math.sin(b)) + 0.05 * L * math.sin(b * 6 + 1) * o.fino
            px = 0.032 * k + r * math.cos(b) * ex; pz = -0.108 * k + 0.088 + (-r * 1.55 * math.sin(b) * (1.0 + 0.55 * (math.sin(b) < 0)) * -1) * (1 + 0.30 * L)
            P.append((-pz * 1.0, px * math.cos(a), px * math.sin(a)))
            est = 0.5 + 0.5 * math.sin(b * 9 + math.sin(a * 6)); base = mezcla(mezcla("#f6e8d2", "#cf8f64", 0.50 * est * (0.4 + 0.6 * abs(math.sin(a * 2)))), "#fff6e8", 0.35 * hombro)
            C.append(mezcla(base, "#f3b3a0", 0.75 * L ** 3))
    m = seg; T = [t for i in range(n) for j in range(m) for t in ((i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m), (i * m + j, (i + 1) * m + (j + 1) % m, (i + 1) * m + j))]
    P, C = np.array(P), np.array(C); u = len(P); fin = P[-m:]; cen = fin.mean(0); hacia = P[-m - 1 - 3 * m:-1 - 3 * m].mean(0) - cen
    aros = [fin * 0.985 + cen * 0.015 + hacia * 0.02, fin * 0.72 + cen * 0.28 + hacia * 0.45, fin * 0.36 + cen * 0.64 + hacia * 1.1, np.tile(cen + hacia * 1.5, (m, 1))]
    Q = np.vstack([P, *aros]); CQ = np.vstack([C, *[np.tile(mezcla(c_, c_, 0), (m, 1)) for c_ in ("#f7b5a2", "#f0907c", "#c9604f", "#8a3a30")]])
    T += [t for i in range(4) for j in range(m) for t in (((u - m if i == 0 else u + (i - 1) * m) + j, (u - m if i == 0 else u + (i - 1) * m) + (j + 1) % m, u + i * m + (j + 1) % m), ((u - m if i == 0 else u + (i - 1) * m) + j, u + i * m + (j + 1) % m, u + i * m + j))]
    Q[:, 2] -= Q[:, 2].min(); Q[:, :2] -= (Q[:, :2].max(0) + Q[:, :2].min(0)) / 2
    o.malla(Q, np.array(T)[:, [0, 2, 1]], "brillo", CQ, 70)


@objeto("coral_escultura", "Coral blanco en su base", "consola", medidas=(0.158, 0.09, 0.30), donde="consola, repisas", max_tris=1500, v=3)
def coral_escultura(o):
    losa(o, 0.112, 0.090, 0.032, "madera_obj", "ebano", re=0.006, canto=0.003, n=2)
    with o.en(0, 0.0456, 0.0095):
        o.caja(0.040, 0.0010, 0.012, "laton")
    g = np.random.default_rng(21)

    def rama(p, ang, L, r, niv):                                   # abanico: ramas que se arquean, se bifurcan y acaban en botón
        n = 4 if o.fino else 3; q = [np.array(p)]; a = ang
        for i in range(n):
            a += g.uniform(-0.10, 0.10) - ang * 0.05; q.append(q[-1] + np.array([math.sin(a), g.uniform(-0.10, 0.10), math.cos(a)]) * L / n)
        fin = niv == 0; R = [r * (1 - 0.24 * i / n) * (1 + 0.10 * math.sin(i * 2.7 + r * 900)) for i in range(n + 1)]
        if fin:
            R[-1] = r * 1.02; e = (q[-1] - q[-2]) / np.linalg.norm(q[-1] - q[-2]) * r; q += [q[-1] + e * 0.55, q[-1] + e * 0.92] if o.fino else [q[-1] + e * 0.75]; R += [r * 0.86, r * 0.42] if o.fino else [r * 0.55]
        o.tubo(q, R, "piedra_obj", 7 if o.fino else 5, mezcla("#f6f1e5", "#e2d4bd", 0.5 * niv / 3), suave=80, tapas=fin)
        if niv:
            for d in ((-0.52, 0.10, 0.58) if niv > 1 else (-0.38, 0.40)):
                rama(q[-1], a * 0.78 + d + g.uniform(-0.10, 0.10), L * g.uniform(0.62, 0.80), r * 0.70, niv - 1)
    rama((0, 0, 0.028), 0.05, 0.090, 0.0130, 3)


def _marco_foto(cel, c):
    """Marco moldurado con sus ingletes, marialuisa biselada, vidrio y pata de atrás."""
    def f(o):
        c2 = mezcla(c, "#000000", 0.12); w, h, m = 0.17, 0.22, 0.020
        with o.en(0, 0, 0, rx=12):
            pf = [(0.0, -0.007), (0.0, 0.0050), (0.0030, 0.0078), (0.0085, 0.0070), (0.0130, 0.0040), (m, 0.0030), (m, -0.002)]
            for k, (L, T_, cx, cz, rot) in enumerate(((w, h, 0, 0, 0), (h, w, w / 2, h / 2, 90), (w, h, 0, h, 180), (h, w, -w / 2, h / 2, 270))):
                a = math.radians(rot); u, n_ = np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)]); P = [np.array([cx, 0, cz]) + u * s * (L / 2 - q) + n_ * q + np.array([0, y, 0]) for q, y in pf for s in (-1, 1)]
                o.malla(P, [t for i in range(len(pf) - 1) for t in ((2 * i, 2 * i + 2, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 1))], "madera_obj", c if k % 2 == 0 else c2, 35)
            with o.en(0, -0.0052, 0.002):
                o.caja(w - 0.004, 0.003, h - 0.004, "madera_obj", "ebano")
            with o.en(0, 0.0, 0.018):
                o.caja(w - 0.036, 0.0012, h - 0.036, "papel", "#f7f3ea")
            for y, a, col in ((0.0008, 0.0032, "#e2dccc"),):       # bisel de la marialuisa
                with o.en(0, y, 0.040 - a):
                    o.caja(0.105 + 2 * a, 0.0004, 0.140 + 2 * a, "papel", col)
            cara(o, cel, 0.105, 0.140, y=0.0014, z=0.040)
            if o.fino:                                             # filete dorado, por dentro de la moldura
                a = w / 2 - m - 0.0008; o.tubo([(-a, 0.0030, m + 0.0008), (a, 0.0030, m + 0.0008), (a, 0.0030, h - m - 0.0008), (-a, 0.0030, h - m - 0.0008)], 0.0009, "papel", 4, ORO, cerrado=True)
        with o.en(0, -0.0445, 0.168, rx=-14.5):
            with o.en(0, 0, -0.172):
                o.caja(0.030, 0.003, 0.166, "madera_obj", "ebano")
    return f


objeto("foto_volcan", "Foto enmarcada del volcán", "consola", medidas=(0.17, 0.096, 0.22), donde="consola, buró", max_tris=130, v=2)(_marco_foto("foto_a", "nogal"))
objeto("foto_atardecer", "Foto enmarcada del atardecer", "consola", medidas=(0.17, 0.096, 0.22), donde="consola, buró", max_tris=130, v=2)(_marco_foto("foto_b", "teca"))


@objeto("vela_aromatica", "Vela aromática en barro negro", "consola", medidas=(0.085, 0.085, 0.09), donde="consola, baño, mesa de centro", max_tris=330, v=3)
def vela_aromatica(o):
    from familias.mesa import _llama
    o.revolucion(ralo(o, [(0, 0.001), (0.0340, 0.001), (0.0370, 0), (0.0410, 0.0040), (0.0420, 0.0200), (0.0418, 0.0770), (0.0405, 0.0805), (0.0385, 0.0800), (0.0375, 0.0770), (0.0370, 0.0610)], 1, 3, 6, 8), "loza", 18, "#2c2a2b", suave=60)
    o.revolucion([(0.0372, 0.0640), (0.0340, 0.0620), (0.0180, 0.0600), (0.0080, 0.0590), (0, 0.0588)], "cera", 12, ["#efe3cb", "#f3e8d2", "#f0dfb8", "#e6c98a", "#e2bf78"], suave=180)       # la cera se hunde y clarea junto a la mecha
    etiqueta(o, "et_vela", 0.0420, 0.018, 0.064)
    with o.en(0, 0, 0.0590):
        o.tubo([(0, 0, 0), (0.0002, 0, 0.0065), (0.0014, 0, 0.0100)], 0.0009, "mate", 5, "#1c1c1c"); _llama(o, 0.008)
    if o.fino:                                                     # dos rayas bruñidas en el barro
        for z in (0.0695, 0.0725):
            anillo(o, 0.0420, 0.0005, "loza", "#6a6664", n=30, lados=3, z=z)


@objeto("florero_consola", "Florero con anturios y hojas", "consola", medidas=(0.416, 0.402, 0.52), donde="consola, escritorio, lavabo de la suite", max_tris=1900, v=3)
def florero_consola(o):
    """Anturios con espata acorazonada, venas y espádice; hojas de filodendro con su nervadura. Un florero de hombros llenos."""
    o.revolucion(ralo(o, [(0, 0.001), (0.0420, 0.001), (0.0465, 0), (0.0520, 0.0050), (0.0640, 0.0500), (0.0672, 0.0850), (0.0620, 0.1250), (0.0470, 0.1580), (0.0330, 0.1780), (0.0300, 0.1890), (0.0345, 0.1985), (0.0360, 0.2010), (0.0335, 0.2015), (0.0285, 0.1890), (0.0290, 0.1750), (0, 0.170)], 1, 10), "loza", 20, "#e9e1d0", suave=70)
    nu, nv = (10, 20) if o.fino else (6, 8)
    for i in range(6):
        a, inc, L = i * 61 + 10, 10 + 6 * (i % 3), 0.24 + 0.022 * (i % 4)
        with o.en(0, 0, 0.16, rz=a, rx=-inc):
            o.tubo(curva([(0, -0.004, 0), (0, 0.006, L * 0.5), (0, 0.004, L * 0.85), (0, 0, L)], 2), [0.0026, 0.0025, 0.0024, 0.0022, 0.0021, 0.0020, 0.0022], "mate", 5, "#56803e", tapas=False)
            if i % 2 == 0:                                         # espata: corazón brilloso con el canto ondeado
                def esp(u, v):
                    x = 2 * u - 1; y = -0.030 + 0.112 * v + 0.020 * abs(x) ** 1.6 * (1 - v) ** 2 * -1.6; w = 0.046 * math.sin(PI * min(1, 0.17 + v * 0.80)) ** 0.62 * (1.12 - 0.42 * v)
                    return (x * w, y, 0.0075 * (1 - x * x) * math.sin(PI * v) - 0.004 * x * x + 0.0035 * math.sin(v * 9 + x * 3) * x * x + 0.016 * v * v)
                cc = lambda P: (lambda t: mezcla("#d23a34", "#d23a34", 0)[None] * (1 - t) + mezcla("#f07a62", "#f07a62", 0)[None] * t)(np.clip(0.30 * np.exp(-(P[:, :1] / 0.0035) ** 2) + 0.35 * np.clip((P[:, 1:2] - 0.03) / 0.05, 0, 1) + 0.10 * np.sin(P[:, 1:2] * 260 + np.abs(P[:, :1]) * 210), 0, 1))
                with o.en(0, 0, L, rx=28):
                    o.rejilla(esp, nu, nv, "brillo", cc)
                    o.tubo([(0, 0.002, 0.004), (0, 0.010, 0.022), (0, 0.022, 0.044), (0, 0.031, 0.058), (0, 0.033, 0.062)], [0.0036, 0.0042, 0.0038, 0.0026, 0.0010], "mate", 6, "#f1d982")
            else:
                def hj(u, v):
                    x = 2 * u - 1; w = 0.050 * math.sin(PI * min(1, v * 0.88 + 0.09)) ** 0.70 * (1.08 - 0.30 * v)
                    return (x * w, 0.178 * v - 0.016 * abs(x) * (1 - v) ** 3, abs(x) * w * 0.32 - 0.052 * v * v + (0.0030 * math.sin(v * 22 + abs(x) * 5) if o.fino else 0.0020 * math.sin(v * 8)) * abs(x))
                cv = lambda P: (lambda t: mezcla("#3b7539", "#3b7539", 0)[None] * (1 - t) + mezcla("#9cc07a", "#9cc07a", 0)[None] * t)(np.clip(0.75 * np.exp(-(P[:, :1] / 0.0030) ** 2) + 0.16 * (np.sin(P[:, 1:2] * 230 - np.abs(P[:, :1]) * 190) > 0.6), 0, 1))
                with o.en(0, 0, L * 0.86, rx=42):
                    o.rejilla(hj, nu, nv, "mate", cv)


@objeto("orquidea_maceta", "Orquídea blanca en barro", "consola", medidas=(0.343, 0.256, 0.50), donde="consola, lavabo, mesa de centro", max_tris=2400, v=2)
def orquidea_maceta(o):
    """Phalaenopsis: dos varas arqueadas con su tutor, flores de tres sépalos, dos pétalos anchos y labio, y botones en la punta."""
    o.revolucion(ralo(o, [(0, 0.001), (0.0380, 0.001), (0.0420, 0), (0.0460, 0.0035), (0.0530, 0.0740), (0.0570, 0.0760), (0.0580, 0.0800), (0.0580, 0.0900), (0.0560, 0.0935), (0.0525, 0.0925), (0.0505, 0.0800)], 1, 5, 8), "loza", 17, "#c9794f", suave=50)
    o.rejilla(lambda u, v: (0.0508 * v * math.cos(2 * PI * u), 0.0508 * v * math.sin(2 * PI * u), 0.0865 - 0.006 * v + 0.0032 * math.sin(u * 60 + v * 17)), 14, 3, "mate", "#6a5236")      # corteza
    for i in range(6):                                             # hojas carnosas, acostadas
        L = 0.155 - 0.010 * (i // 2); w = 0.055
        with o.en(0, 0, 0.082, rz=i * 180 + 22 * (i // 2) + 12):
            o.rejilla(lambda u, v, L=L: ((2 * u - 1) * w / 2 * math.sin(PI * min(1, 0.20 + v * 0.74)) ** 0.7, L * v * (1 - 0.12 * v), 0.010 + L * (0.62 * v - 0.86 * v * v) + 0.010 * abs(2 * u - 1) ** 1.5), 4, 8 if o.fino else 5, "mate", lambda P: (lambda t: mezcla("#3f7a3c", "#3f7a3c", 0)[None] * (1 - t) + mezcla("#86ad62", "#86ad62", 0)[None] * t)(np.clip(0.8 * np.exp(-(P[:, :1] / 0.004) ** 2), 0, 1)))
    PET = [(90, 0.034, 0.024, 0.0), (90 + 130, 0.034, 0.022, -0.002), (90 - 130, 0.034, 0.022, -0.002), (90 + 68, 0.036, 0.044, 0.0025), (90 - 68, 0.036, 0.044, 0.0025)]
    for k, (lado, alto, nfl) in enumerate(((1, 0.40, 5), (-1, 0.32, 4))):
        p = curva([(0, 0, 0.08), (0.012 * lado, 0.0, 0.08 + alto * 0.55), (0.040 * lado, 0.010, 0.08 + alto * 0.92), (0.095 * lado, 0.022, 0.08 + alto), (0.140 * lado, 0.030, 0.08 + alto * 0.90)], 3)
        o.tubo(p, np.linspace(0.0028, 0.0014, len(p)), "mate", 5, "#6a7a3a")
        with o.en(p[-1][0] + 0.006 * lado, p[-1][1], p[-1][2] - 0.008):
            o.esfera(0.0068, "mate", 7, 5, "#dfe6c4", sz=1.35)
        for i in range(nfl):
            q = p[len(p) - 1 - i * 2]
            o.tubo([tuple(q), (q[0], q[1] + 0.008, q[2] - 0.004), (q[0], q[1] + 0.013, q[2] - 0.012)], 0.0010, "mate", 3, "#8a9a5a", tapas=False)
            with o.en(q[0], q[1] + 0.014, q[2] - 0.012, rz=180 + 14 * lado * (i - 2), rx=78 + 5 * math.sin(i * 2 + k)):
                for j, (g_, l, w, z) in enumerate(PET):
                    def pet(u, v, l=l, w=w, z=z, j=j):
                        x = 2 * u - 1; an = w / 2 * math.sin(PI * min(1, 0.10 + v * 0.80)) ** 0.62
                        return (x * an, l * v, z + 0.0045 * math.sin(v * 2.6) - 0.0040 * x * x * (1 if j < 3 else -0.6) + 0.0012 * math.sin(x * 4 + v * 7) * v)
                    with o.en(rz=g_ - 90):
                        o.rejilla(pet, 4 if o.fino else 2, 5 if o.fino else 3, "mate", lambda P: (lambda t: mezcla("#fdfaf7", "#fdfaf7", 0)[None] * (1 - t) + mezcla("#f0cfdc", "#f0cfdc", 0)[None] * t)(np.clip(1 - P[:, 1:2] / 0.018, 0, 1)))
                with o.en(0, -0.003, 0.003):                       # labio y columna
                    o.rejilla(lambda u, v: (0.0085 * (2 * u - 1) * math.sin(PI * min(1, 0.2 + v * 0.75)), -0.016 * v, 0.003 + 0.010 * v - 0.012 * v * v + 0.006 * (2 * u - 1) ** 2), 2, 3, "mate", lambda P: (lambda t: mezcla("#e8b84a", "#e8b84a", 0)[None] * (1 - t) + mezcla("#c23f74", "#c23f74", 0)[None] * t)(np.clip(-P[:, 1:2] / 0.006, 0, 1)))
                    with o.en(0, 0.002, 0.003):
                        o.esfera(0.0032, "mate", 6, 4, "#fbeef0", sz=1.3)


# ── Escritorio ──────────────────────────────────────────────────────────────────────────────────────────────
@objeto("lampara_escritorio", "Lámpara de brazo de latón", "escritorio", medidas=(0.16, 0.343, 0.44), donde="escritorio", max_tris=1110, v=3)
def lampara_escritorio(o):
    o.revolucion(ralo(o, [(0, 0.001), (0.0700, 0.001), (0.0750, 0), (0.0780, 0.0025), (0.0775, 0.0080), (0.0730, 0.0125), (0.0180, 0.0160), (0.0095, 0.0200), (0.0080, 0.0290)], 1), "laton", 21, suave=50)
    p = curva([(0, 0, 0.012), (0, 0, 0.16), (0, 0.002, 0.30), (0, 0.022, 0.385), (0, 0.068, 0.418), (0, 0.112, 0.406), (0, 0.126, 0.396)], 2)
    o.tubo(p, 0.0052, "laton", 6)
    with o.en(0, 0.146, 0.300, rx=12):                             # pantalla con pared y filo; por dentro, blanca cálida
        o.revolucion([(0.0735, 0.0), (0.0742, 0.0012), (0.0700, 0.0160), (0.0590, 0.0490), (0.0420, 0.0720), (0.0240, 0.0840), (0.0125, 0.0880)], "satinado", 18, "#24424e", suave=60); o.revolucion([(0.0120, 0.0850), (0.0400, 0.0690), (0.0565, 0.0480), (0.0680, 0.0150), (0.0735, 0.0)], "satinado", 18, "#f6ecd2", suave=70)
        o.revolucion([(0.0128, 0.0860), (0.0130, 0.0960), (0.0100, 0.1000), (0.0055, 0.1010)], "laton", 14, suave=50)
        with o.en(0, 0, 0.018):
            o.esfera(0.020, "luz_pantalla", 9, 6, "#ffdf9f")
    with o.en(0.045, 0.020, 0.0138):                               # apagador
        o.revolucion([(0.0070, 0), (0.0066, 0.0040), (0.0050, 0.0052), (0, 0.0054)], "laton", 12, suave=50)
    o.tubo(curva([(0, -0.074, 0.0045), (0.001, -0.090, 0.0026), (0.004, -0.108, 0.0022), (0.005, -0.124, 0.0022)], 2 if o.fino else 1), 0.0022, "satinado", 4, "#2b2f33")


@objeto("carpeta_piel", "Carpeta de piel del huésped", "escritorio", medidas=(0.33, 0.245, 0.016), donde="escritorio", max_tris=430, v=2)
def carpeta_piel(o):
    losa(o, 0.330, 0.245, 0.0035, "cuero", CUERO, re=0.010, canto=0.0014, n=2)
    with o.en(0.0025, 0, 0.0035):
        o.caja(0.318, 0.236, 0.0060, "papel", "#f3ecda")
    with o.en(0, 0, 0.0092):
        losa(o, 0.330, 0.245, 0.0042, "cuero", CUERO, re=0.010, canto=0.0020, n=2)
    L = [(-0.1625, 0.0010), (-0.1665, 0.0040), (-0.1668, 0.0085), (-0.1635, 0.0125)]       # lomo
    o.malla([(x, s * 0.1205, z) for s in (-1, 1) for x, z in L], [t for i in range(3) for t in ((i, 4 + i, 5 + i), (i, 5 + i, 1 + i))], "cuero", mezcla(CUERO, "#000000", 0.12), 80)
    with o.en(0, 0, 0.0134):                                       # medallón con el volcán
        o.revolucion([(0.0240, 0), (0.0238, 0.0012), (0.0215, 0.0016), (0.0205, 0.0010), (0, 0.0010)], "laton", 18, suave=40)
        o.malla([(-0.0115, -0.0045, 0.0013), (-0.0022, 0.0105, 0.0013), (0.0022, 0.0105, 0.0013), (0.0115, -0.0045, 0.0013)], [(0, 3, 2), (0, 2, 1)], "laton", "#8a6a34")
    if o.fino:                                                     # costura a mano todo alrededor
        pespunte(o, [(x, y, 0.0135) for x, y in [*rect_redondo(0.314, 0.229, 0.008, 3), rect_redondo(0.314, 0.229, 0.008, 3)[0]]], "#e6cf9a", r=0.0006, paso=0.0055)
    else:
        for s in (-1, 1):
            with o.en(0, s * 0.1145, 0.0133):
                o.caja(0.306, 0.0010, 0.0003, "textil", "#e6cf9a")
            with o.en(s * 0.157, 0, 0.0133):
                o.caja(0.0010, 0.222, 0.0003, "textil", "#e6cf9a")


@objeto("papeleria", "Papel carta, sobres y postales", "escritorio", medidas=(0.33, 0.275, 0.006), donde="escritorio", max_tris=190, v=2)
def papeleria(o):
    for i in range(3):
        hoja(o, "hoja_carta", 0.17, 0.245, 0.0006 + i * 0.0010, x=-0.055 + 0.002 * i, rz=-3 + i * 2.5, comba=0.0018 * (i == 2) + 0.0002)
    for i in range(2):                                             # sobres con la solapa en pico y su forro
        with o.en(0.080, 0.062, 0.0008 + i * 0.0020, rz=6 * i - 2):
            o.caja(0.16, 0.088, 0.0013, "papel", "#f6f0e0")
            o.malla([(-0.079, 0.0435, 0.0014), (0.079, 0.0435, 0.0014), (0.006, -0.010, 0.0019), (-0.006, -0.010, 0.0019)], [(0, 3, 2), (0, 2, 1)], "papel", "#ece3cd")
            if i:
                with o.en(0, -0.004, 0.0016):
                    o.revolucion([(0.0088, 0), (0.0082, 0.0011), (0.0060, 0.0009), (0, 0.0008)], "papel", 14, "#a8382a")
                    if o.fino:                                     # el volcán, estampado en el lacre
                        anillo(o, 0.0052, 0.0003, "papel", "#c4543f", n=14, lados=3, z=0.0010); o.malla([(-0.0032, -0.0018, 0.0012), (-0.0007, 0.0024, 0.0013), (0.0007, 0.0024, 0.0013), (0.0032, -0.0018, 0.0012)], [(0, 3, 2), (0, 2, 1)], "papel", "#c4543f", 180)
    for i, k in enumerate("abc"):
        hoja(o, "postal_" + k, 0.108, 0.073, 0.0012 + i * 0.0012, x=0.085 + i * 0.008, y=-0.055 - i * 0.010, rz=-10 + i * 13, comba=0.0011)


@objeto("portaplumas", "Portaplumas de mármol con lápices", "escritorio", medidas=(0.08, 0.08, 0.190), donde="escritorio", max_tris=640, v=2)
def portaplumas(o):
    o.revolucion(ralo(o, [(0, 0.001), (0.0330, 0.001), (0.0365, 0), (0.0385, 0.0025), (0.0385, 0.0920), (0.0370, 0.0945), (0.0350, 0.0945), (0.0335, 0.0920), (0.0325, 0.0080), (0, 0.0070)], 1), "piedra_obj", 18, "#e6e0d4", suave=50)
    for i, c in enumerate(("#c4643f", "#1f7f86", "#e8c25a", "#24424e", "#b8975a", "#efe7d6")):
        a = i * 1.05 + 0.3; ca, sa = math.cos(a), math.sin(a); h = 0.150 + 0.007 * ((i * 5) % 4); d = np.array([0.036 * ca, 0.036 * sa, h - 0.008]); d /= np.linalg.norm(d); q = np.array([-0.008 * ca, -0.008 * sa, 0.0085]); L = np.linalg.norm([0.036 * ca, 0.036 * sa, h - 0.008])
        o.tubo([q, q + d * L], 0.0036, "madera_obj", 5, c, suave=20, tapas=False); o.tubo([q + d * L, q + d * (L + 0.0155)], [0.0035, 0.0008], "madera_obj", 5, "#dcb986"); o.tubo([q + d * (L + 0.0135), q + d * (L + 0.0200)], [0.0012, 0.0002], "mate", 3, "#1c1c1c" if i % 2 else c)
        if o.fino:                                                 # filete dorado y marca junto a la punta
            for s in (0.012, 0.016):
                o.tubo([q + d * (L - s - 0.0012), q + d * (L - s)], 0.0038, "laton", 6, tapas=False)


@objeto("tableta_cuarto", "Tableta del cuarto en su base", "escritorio", medidas=(0.25, 0.115, 0.185), donde="escritorio, buró, consola", max_tris=300, v=2)
def tableta_cuarto(o):
    with o.en(0, 0.004, 0):                                        # cuña de nogal con su ranura
        losa(o, 0.140, 0.095, 0.0175, "madera_obj", "nogal", re=0.012, canto=0.003, n=3)
    with o.en(0, 0.022, 0.0165):
        losa(o, 0.140, 0.010, 0.0065, "madera_obj", "nogal", re=0.003, canto=0.002, n=1)
    with o.en(0, 0.012, 0.0120, rx=22):
        with o.en(0, -0.0035, 0.091, rx=-90):
            losa(o, 0.250, 0.182, 0.0080, "satinado", "#2b2f33", re=0.013, canto=0.0022, n=3)
            with o.en(0, 0, 0.0080):
                o.extrusion(rect_redondo(0.2450, 0.1770, 0.0112, 3), 0.0003, "vidrio_oscuro")
        cara(o, "tableta", 0.230, 0.161, y=0.0051, z=0.0105)
    if o.fino:                                                     # cámara, botón de lado y el cable forrado que se va por atrás
        with o.en(0, 0.012, 0.0120, rx=22):
            with o.en(0, 0.0052, 0.1755, rx=-90):
                o.revolucion([(0.0017, 0), (0.0012, 0.0003), (0, 0.0002)], "satinado", 10, "#0c0e10")
            with o.en(0.1252, 0.0005, 0.140):
                o.caja(0.0012, 0.0024, 0.018, "satinado", "#4a4f54")
        o.tubo(curva([(0.030, -0.040, 0.0080), (0.034, -0.050, 0.0060), (0.044, -0.0545, 0.0022), (0.066, -0.0548, 0.0018)], 3), 0.0017, "satinado", 6, "#c9b38e")


@objeto("papelera_piel", "Papelera de piel", "escritorio", medidas=(0.262, 0.262, 0.282), donde="junto al escritorio", max_tris=520, v=2)
def papelera_piel(o):
    n = 24
    o.revolucion([(0, 0.001), (0.0960, 0.001), (0.1010, 0), (0.1280, 0.2700)], "cuero", n, CUERO_OSC, suave=50); o.revolucion([(0.1275, 0.2690), (0.1312, 0.2750), (0.1280, 0.2810), (0.1235, 0.2710)], "cuero", n, "#c9a24a", suave=70); o.revolucion([(0.1238, 0.2715), (0.1000, 0.0100), (0, 0.0100)], "cuero", n, "#d9cbad", suave=40)
    o.revolucion([(0.1082, 0.0480), (0.1095, 0.0492), (0.1115, 0.0700), (0.1106, 0.0716)], "cuero", n, mezcla(CUERO_OSC, "#a8703f", 0.35))
    if o.fino:
        a0 = math.radians(-90); pespunte(o, [(((0.1036 + 0.0244 * t) * math.cos(a0 + 0.02)), ((0.1036 + 0.0244 * t) * math.sin(a0 + 0.02)), 0.008 + 0.255 * t) for t in np.linspace(0, 1, 12)], "#e6cf9a", paso=0.0070, mat="cuero")
        pespunte(o, [(((0.1036 + 0.0244 * t) * math.cos(a0 - 0.02)), ((0.1036 + 0.0244 * t) * math.sin(a0 - 0.02)), 0.008 + 0.255 * t) for t in np.linspace(0, 1, 12)], "#e6cf9a", paso=0.0070, mat="cuero")


@objeto("laptop_abierta", "Computadora abierta", "escritorio", medidas=(0.31, 0.29, 0.21), donde="escritorio", max_tris=520, v=3)
def laptop_abierta(o):
    k = 6 if o.fino else 2; R = lambda w, d, z, r: [(x, y, z) for x, y in rect_redondo(w, d, r, k)]
    lofta(o, [R(0.300, 0.205, 0.0012, 0.012), R(0.308, 0.213, 0.0040, 0.013), R(0.310, 0.215, 0.0090, 0.013), R(0.3090, 0.2140, 0.0112, 0.0125), R(0.3070, 0.2120, 0.0118, 0.0115)], "acero_cepillado", None, 50)
    hoja(o, "teclas", 0.268, 0.108, 0.0121, y=0.030)
    if o.fino:                                                     # teclas con cuerpo
        for i in range(5):
            for j in range(13):
                with o.en(-0.1237 + j * 0.02062, 0.0732 - i * 0.0216, 0.0120):
                    o.caja(0.0168, 0.0166, 0.0009, "satinado", "#24272a")
    with o.en(0, -0.064, 0.01185):
        o.extrusion(rect_redondo(0.112, 0.068, 0.004, 2), 0.0002, "acero_cepillado", "#aeb4b9")
    for x in (-0.12, 0.12):
        for y in (-0.085, 0.085):
            with o.en(x, y, 0):
                o.cilindro(0.0055, 0.0016, "satinado", 8, "#1c1c1c", tapa=False, fondo=True)
    o.tubo([(-0.120, 0.1010, 0.0125), (0.120, 0.1010, 0.0125)], 0.0042, "satinado", 6, "#2b2f33")
    with o.en(0, 0.104, 0.0130, rx=-20):
        with o.en(0, 0.0058, 0.1015, rx=90):
            losa(o, 0.310, 0.2030, 0.0058, "acero_cepillado", re=0.012, canto=0.0022, n=3)
        with o.en(0, 0.0060, 0.108, rx=-90), o.en(0, 0, 0, rz=180):    # el volcán en la tapa
            anillo(o, 0.0150, 0.0008, "satinado", "#5a6166", n=40 if o.fino else 12, lados=3); o.malla([(-0.0085, -0.0030, 0.0004), (-0.0018, 0.0080, 0.0004), (0.0018, 0.0080, 0.0004), (0.0085, -0.0030, 0.0004)], [(0, 3, 2), (0, 2, 1)], "satinado", "#5a6166", 180)
            for y in (-0.0055, -0.0085):
                o.tubo([(x, y + 0.0008 * math.sin(x * 900), 0.0003) for x in np.linspace(-0.0085, 0.0085, 14 if o.fino else 2)], 0.0006, "satinado", 3, "#5a6166", tapas=False)
        with o.en(0, -0.0003, 0.1015, rx=90):
            o.extrusion(rect_redondo(0.304, 0.197, 0.0095, 3), 0.0003, "satinado", "#0f1113")
        with o.en(0, 0, 0, rz=180):
            cara(o, "laptop", 0.290, 0.183, y=0.0012, z=0.0095)


@objeto("cuaderno_viaje", "Bitácora de viaje con cinta", "escritorio", medidas=(0.155, 0.225, 0.018), donde="escritorio, terraza", max_tris=120, v=2)
def cuaderno_viaje(o):
    libro(o, 0.148, 0.205, 0.016, "cuaderno_l", "#c4643f")
    for z in (0.0166, -0.0002):
        with o.en(0.056, 0, z):
            o.caja(0.0055, 0.2064, 0.0007, "textil", "#24424e")
    for s in (-1, 1):
        with o.en(0.056, s * 0.1032, 0):
            o.caja(0.0055, 0.0007, 0.0170, "textil", "#24424e")
    o.malla([(-0.020 + x, -0.100 - 0.016 * t, 0.0060 - 0.0055 * t * t + 0.0) for t in (0, 0.5, 1) for x in (-0.003, 0.003)], [(0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4)], "textil", "#d8573a", 180)
    if o.fino:                                                     # pespunte junto al lomo y esquinas
        pespunte(o, [(-0.062, -0.098, 0.0168), (-0.062, 0.098, 0.0168)], "#f0cf96", r=0.0005, paso=0.0055)


@objeto("guia_huesped", "Guía del huésped", "escritorio", medidas=(0.225, 0.305, 0.014), donde="escritorio, mesa de centro", max_tris=60, v=2)
def guia_huesped(o):
    libro(o, 0.225, 0.305, 0.014, "guia", NOCHE)
    if o.fino:                                                     # cantoneras de latón
        for sx, sy in ((1, 1), (1, -1)):
            x, y = sx * 0.1112, sy * 0.1523
            o.malla([(x, y, 0.0146), (x - sx * 0.015, y, 0.0146), (x, y - sy * 0.015, 0.0146)], [(0, 1, 2) if sx * sy > 0 else (0, 2, 1)], "laton", None, 60)


@objeto("mapa_isla", "Mapa de la isla desdoblado", "escritorio", medidas=(0.42, 0.315, 0.013), donde="escritorio, mesa de centro", max_tris=140, v=3)
def mapa_isla(o):
    """Mapa en acordeón: cuatro dobleces a lo ancho y uno al centro que no acaban de aplanarse, con una esquina levantada."""
    nx, ny = (32, 10) if o.fino else (16, 4)
    def f(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); q = np.abs(((x + 0.21) / 0.105) % 2 - 1)
        return 0.0010 + 0.0072 * q ** 1.25 * (1 - 0.35 * np.abs(y) / 0.1575) + 0.0022 * np.exp(-(y / 0.006) ** 2) + 0.012 * np.clip((x + y - 0.30) / 0.067, 0, 1) ** 2
    o.lamina(0.42, 0.315, IMP, uv=ATLAS.uv("mapa"), nx=nx, ny=ny, f=f, suave=25)


# ── Salita ──────────────────────────────────────────────────────────────────────────────────────────────────
@objeto("revistas_abanico", "Revistas en abanico", "salita", medidas=(0.37, 0.345, 0.018), donde="mesa de centro", max_tris=100, v=2)
def revistas_abanico(o):
    for i, k in enumerate("abc"):
        with o.en(-0.055 + i * 0.055, 0.012 * (1 - abs(i - 1)), i * 0.0050, rz=11 - i * 11):
            m = 6 if o.fino else 3; X = np.linspace(-0.1025, 0.1025, m + 1); cur = lambda x: 0.0048 + (0.0016 * ((x + 0.1025) / 0.205) ** 2 if i == 2 else 0.0)
            with o.en(0, 0, 0):                                    # bloque de hojas, apenas más chico, y lomo grapado
                o.caja(0.202, 0.272, 0.0042, "papel", "#ece6d8")
            u0, v0, u1, v1 = ATLAS.uv("revista_" + k); o.rejilla(lambda u, v: (-0.1025 + 0.205 * u, -0.1375 + 0.275 * v, cur(-0.1025 + 0.205 * u)), m, 1, IMP, uv=(u0, v0, u1, v1))
            with o.en(-0.1024, 0, 0.0001):
                o.caja(0.0012, 0.275, 0.0047, "papel", ("#1f7f86", "#d8573a", "#c9a24a")[i])
            if o.fino:
                for y in (-0.06, 0.06):
                    with o.en(-0.1031, y, 0.0022):
                        o.caja(0.0004, 0.012, 0.0005, "papel", "#b9bdc0")


@objeto("cuenco_conchas", "Cuenco con conchas y piedras", "salita", medidas=(0.21, 0.21, 0.066), donde="mesa de centro, consola", max_tris=1900, v=2)
def cuenco_conchas(o):
    o.revolucion(ralo(o, [(0, 0.001), (0.0440, 0.001), (0.0480, 0), (0.0500, 0.0025), (0.0540, 0.0060), (0.0840, 0.0300), (0.1010, 0.0530), (0.1040, 0.0590), (0.1025, 0.0608), (0.0985, 0.0595), (0.0800, 0.0350), (0.0500, 0.0140), (0, 0.0120)], 1, 3, 8), "loza", 25, "#e6dcc6", suave=60)
    g = np.random.default_rng(4); nr = 34 if o.fino else 14

    def concha(R, c):                                              # abanico con costillas, orejas y anillos de crecimiento
        def f(u, v):
            t = PI * (0.07 + 0.86 * u); cos_ = math.cos(u * 2 * PI * 8); q = R * v * (1 + 0.035 * cos_ * v) * (1 - 0.10 * abs(2 * u - 1) ** 3)
            return (q * math.cos(t) * 1.04, q * math.sin(t) - R * 0.45, R * 0.42 * math.sin(PI * min(1, 0.10 + v * 0.72)) + 0.035 * R * cos_ * v ** 0.7)
        col = lambda P: (lambda t: mezcla(c, c, 0)[None] * (1 - t) + mezcla("#fdf4e6", "#fdf4e6", 0)[None] * t)(np.clip(0.5 + 0.5 * np.sin(np.hypot(P[:, :1], P[:, 1:2] + R * 0.45) / R * 21), 0, 1) * 0.55)
        o.rejilla(f, nr - 1, 7 if o.fino else 4, "brillo", col)
        for s in (-1, 1):
            o.malla([(0, -R * 0.45, R * 0.12), (s * R * 0.36, -R * 0.47, R * 0.06), (s * R * 0.30, -R * 0.24, R * 0.14)], [(0, 1, 2)], "brillo", c)

    def torrecita(L, c):                                           # caracolito en espiral
        n = 34 if o.fino else 18; p = [(L * (0.02 + 0.13 * (1 - q) * 1.6) * math.cos(q * 2 * PI * 4.2), L * (0.02 + 0.13 * (1 - q) * 1.6) * math.sin(q * 2 * PI * 4.2), L * (0.12 + 0.86 * q ** 0.85)) for q in np.linspace(0, 1, n)]
        o.tubo(p, [L * (0.018 + 0.165 * (1 - q) ** 1.1) for q in np.linspace(0, 1, n)], "brillo", 6, c, suave=80)
    for i in range(11):
        a, r = i * 2.4, 0.060 * math.sqrt((i + 0.4) / 11); c = ("#f0dcc6", "#e6b59a", "#d9d3c4", "#f6efe2", "#c9a88a")[i % 5]
        with o.en(r * math.cos(a), r * math.sin(a), 0.022 + 0.020 * (1 - r / 0.06) + (r / 0.06) * 0.014, rz=i * 77, rx=(14, -8, 20, -12, 6)[i % 5]):
            if i in (0, 3, 6, 9):
                concha(0.029 + 0.003 * (i % 2), c)
            elif i in (2, 7):
                with o.en(0, 0, 0.007, rx=78):
                    torrecita(0.040, c)
            else:                                                  # canto rodado: ninguno igual
                k = g.uniform(0, 6, 3); e = g.uniform(0.8, 1.15, 3)
                def pi_(u, v, k=k, e=e):
                    A, B = 2 * PI * u, PI * v; q = 1 + 0.09 * math.sin(A * 2 + k[0]) * math.sin(B) + 0.06 * math.sin(A * 3 + B * 2 + k[1])
                    return (0.0185 * e[0] * q * math.sin(B) * math.cos(A), 0.0145 * e[1] * q * math.sin(B) * math.sin(A), 0.0092 * e[2] * (1 - q * math.cos(B)))
                o.rejilla(pi_, 16 if o.fino else 9, 9 if o.fino else 5, "piedra_obj" if i % 2 else "brillo", mezcla(c, "#8f8878", 0.35), voltea=True)


@objeto("camara_retro", "Cámara de fotos clásica", "salita", medidas=(0.19, 0.13, 0.088), donde="consola, mesa de centro, terraza", max_tris=1440, v=2)
def camara_retro(o):
    """Telemétrica de los cincuenta: cuerpo de puntas redondas forrado de piel, tapa de metal con visor, y objetivo con sus aros."""
    k = 7 if o.fino else 3; R = lambda w, d, z, r=0.017: [(x, y, z) for x, y in rect_redondo(w, d, r, k)]
    lofta(o, [R(0.138, 0.034, 0.0, 0.0165), R(0.140, 0.036, 0.0012), R(0.140, 0.036, 0.0075)], "acero_cepillado", None, 45, tapas=(True, False)); lofta(o, [R(0.1405, 0.0365, 0.0075), R(0.1405, 0.0365, 0.0540)], "cuero", "#2a2624", 45, tapas=(False, False))
    lofta(o, [R(0.140, 0.036, 0.0540), R(0.140, 0.036, 0.0685), R(0.1380, 0.034, 0.0700, 0.0165)], "acero_cepillado", None, 45, tapas=(False, True))
    with o.en(0.004, 0, 0.0695):                                   # joroba del visor
        lofta(o, [[(x, y, z) for x, y in rect_redondo(w, d, 0.004, 2)] for w, d, z in ((0.074, 0.030, 0), (0.073, 0.029, 0.0075), (0.069, 0.025, 0.0092))], "acero_cepillado", None, 40, tapas=(False, True))
    for x, w, h, z in ((0.032, 0.013, 0.0085, 0.0625), (0.006, 0.008, 0.0070, 0.0635), (-0.020, 0.011, 0.0085, 0.0625)):
        with o.en(x, 0.0182, z):
            o.caja(w + 0.003, 0.0010, h + 0.003, "negro")
            with o.en(0, 0.0007, 0.0015):
                o.caja(w, 0.0008, h, "vidrio_oscuro")
    with o.en(-0.004, 0.018, 0.0325, rx=-90):
        o.revolucion([(0.0265, 0), (0.0265, 0.0030), (0.0250, 0.0040)], "acero_pulido", 20, suave=40); o.revolucion([(0.0245, 0.0035), (0.0245, 0.0120), (0.0225, 0.0126), (0.0225, 0.0210), (0.0238, 0.0214), (0.0238, 0.0300), (0.0215, 0.0312)], "negro", 20, suave=40)
        o.revolucion([(0.0218, 0.0306), (0.0218, 0.0345), (0.0200, 0.0352), (0.0190, 0.0345), (0.0165, 0.0300)], "acero_pulido", 18, suave=40); o.revolucion([(0.0168, 0.0302), (0.0110, 0.0322), (0, 0.0330)], "vidrio_oscuro", 14, suave=180)
        if o.fino:
            for z0 in (0.0142, 0.0232):                            # moleteado de los aros
                r = 0.0227 if z0 < 0.02 else 0.0240
                for i in range(36):
                    with o.en(r * math.cos(i * PI / 18), r * math.sin(i * PI / 18), z0, rz=i * 10):
                        o.caja(0.0006, 0.0018, 0.0052, "negro")
    for x, r, h, z in ((-0.052, 0.0110, 0.0075, 0.0698), (0.052, 0.0095, 0.0060, 0.0698), (-0.034, 0.0045, 0.0042, 0.0698)):
        with o.en(x, 0, z):
            o.revolucion([(r, 0), (r, h * 0.72), (r * 0.90, h), (0, h * 0.94)], "acero_pulido", 14, suave=40)
    with o.en(0.052, 0, 0.0758):
        o.cilindro(0.0036, 0.0030, "acero_pulido", 10, bisel=0.0008)
    for s in (-1, 1):
        with o.en(s * 0.0715, 0, 0.056, ry=s * 90):
            o.revolucion([(0.0042, 0), (0.0036, 0.0016), (0, 0.0020)], "acero_pulido", 9)
    p = curva([(-0.0725, 0, 0.055), (-0.088, 0.012, 0.030), (-0.082, 0.050, 0.004), (-0.020, 0.092, 0.0035), (0.045, 0.086, 0.0035), (0.088, 0.050, 0.004), (0.090, 0.012, 0.028), (0.0725, 0, 0.055)], 4 if o.fino else 3)
    o.tubo(p, 0.0040, "cuero", 5, CUERO, aplasta=0.42)


@objeto("domino_isla", "Dominó en su caja", "salita", medidas=(0.30, 0.20, 0.03), donde="mesa de centro", max_tris=1500, v=2)
def domino_isla(o):
    N2 = mezcla("nogal", "#000000", 0.15)
    for dx, dy, x, y, c in ((0.196, 0.006, -0.05, 0.045, "nogal"), (0.196, 0.006, -0.05, -0.045, "nogal"), (0.006, 0.084, -0.145, 0, N2), (0.006, 0.084, 0.045, 0, N2)):
        with o.en(x, y, 0):
            o.caja(dx, dy, 0.026, "madera_obj", c, r=0.0010)
    with o.en(-0.05, 0, 0):
        o.caja(0.186, 0.086, 0.004, "madera_obj", mezcla("nogal", "#000000", 0.30))
    pz = [(-0.128 + i * 0.0265, 0.0015 * math.sin(i * 2.3), 0.004, 90 + 2.0 * math.sin(i * 3.1)) for i in range(6)] + [(0.085, -0.04, 0, 20), (0.105, 0.015, 0, 75), (0.075, 0.068, 0, -35), (0.128, -0.070, 0, 100)]
    P5 = {0: [], 1: [(0, 0)], 2: [(-1, 1), (1, -1)], 3: [(-1, 1), (0, 0), (1, -1)], 4: [(-1, 1), (1, 1), (-1, -1), (1, -1)], 5: [(-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)], 6: [(-1, 1), (-1, 0), (-1, -1), (1, 1), (1, 0), (1, -1)]}
    par = [(6, 5), (3, 1), (4, 4), (2, 6), (1, 5), (3, 2), (5, 4), (4, 1), (1, 0), (6, 3)]
    for i, (x, y, z, a) in enumerate(pz):
        with o.en(x, y, z, rz=a):
            losa(o, 0.046, 0.023, 0.009, "brillo", mezcla("#f6f0e2", "#e6d6b4", 0.35 * ((i * 7) % 5) / 4), re=0.0030, canto=0.0014, n=2 if o.fino else 1)
            o.caja(0.0009, 0.0185, 0.0093, "mate", "#1c1c1c")
            with o.en(0, 0, 0.0088):
                o.revolucion([(0.0016, 0), (0.0012, 0.0008), (0, 0.0010)], "mate", 6, "#b8975a")
            for s, n in zip((-1, 1), par[i]):
                for px, py in P5[n]:
                    c = (s * 0.0115 + px * 0.0050, py * 0.0058); m = 9 if o.fino else 5
                    o.malla([(c[0], c[1], 0.0091)] + [(c[0] + 0.0016 * math.cos(2 * PI * k / m), c[1] + 0.0016 * math.sin(2 * PI * k / m), 0.00915) for k in range(m)], [(0, k + 1, (k + 1) % m + 1) for k in range(m)], "mate", "#1c1c1c", 180)


def _azulejo(nombre):
    """Dónde está cada hoja en la lámina de la flora: (u, v, ancho, alto)."""
    global _LAMINA
    if _LAMINA is None:
        _LAMINA = json.loads((pathlib.Path(__file__).resolve().parents[3] / "web/mundo/tex/flora/hojas.json").read_text())
    return _LAMINA[nombre]


_LAMINA = None


def _hoja_viva(o, largo, ancho, a0, cae, pliegue, tinte, sem):
    """Hoja de platanillo con su contorno hecho de verdad (no recortado de la foto): orilla limpia de lejos y de cerca, lomo hundido y orilla que ondula."""
    u0, v0, w, h = _azulejo("platano"); n = 26 if o.fino else 7; S = (-1, -0.72, -0.36, 0, 0.36, 0.72, 1) if o.fino else (-1, 0, 1); m = len(S); P, UV, eje = [], [], []; y = z = 0.0; T = np.linspace(0, 1, n + 1) ** (1.0 if o.fino else 0.92); a = math.radians(a0)
    for i, t in enumerate(T):
        d = 0.340 * min(1.0, 2.247 * t ** 0.55 * (1 - t) ** 0.62) if 0 < t < 1 else 0.0; eje.append((0, y, z))
        for s in S:
            e = ancho * d * (pliegue * abs(s) * (1.35 - 0.35 * abs(s)) + (0.055 * math.sin(t * 17 + sem * 1.7 + (s > 0) * 2.0) + 0.030 * math.sin(t * 31 + sem + s)) * abs(s) ** 3 * (1 if o.fino else 0.6))
            P.append((s * d * ancho, y - math.sin(a) * e, z + math.cos(a) * e)); UV.append((u0 + w * (0.085 + 0.88 * t), v0 + h * (0.5 + s * d)) if sem % 5 == 3 else (u0 + w * (0.42 + 0.545 * t), v0 + h * (0.522 + abs(s) * d * 0.74)))      # una de cada cinco trae sus rasgaduras; las demás, sanas
        if i < n:
            k = T[i + 1] - t; a -= math.radians(cae * k) / 2; y += largo * k * math.cos(a); z += largo * k * math.sin(a); a -= math.radians(cae * k) / 2
    o.malla(P, [q for i in range(n) for j in range(m - 1) for b in [i * m + j] for q in ((b, b + 1, b + m + 1), (b, b + m + 1, b + m))], "follaje", tinte, 180, UV)
    if o.fino:                                                     # la nervadura, gorda en la base
        o.tubo([(x, y_, z_ - 0.0008) for x, y_, z_ in eje[:-1:2]], [0.0062 * (1 - 0.86 * k / 12) for k in range(13)], "mate", 5, mezcla("#9ab45e", "#d8a860", 0.6 if tinte == "#f2cf86" else 0.0), tapas=False, aplasta=0.8)


def _fronda_viva(o, largo, ancho, a0, cae, pliegue, tinte, sem):
    """Fronda con cada hojita aparte: nace del raquis, se angosta en punta y se vence con su peso."""
    u0, v0, w, h = _azulejo("platano"); n = 34; a = math.radians(a0); y = z = 0.0; E, D = [], []; N = 40; g = np.random.default_rng(300 + sem)
    for i in range(N + 1):
        E.append((0, y, z)); D.append(a); y += largo / N * math.cos(a); z += largo / N * math.sin(a); a -= math.radians(cae / N)
    E, D = np.array(E), np.array(D); q = np.linspace(0, 1, N + 1); en = lambda t: (np.array([np.interp(t, q, E[:, k]) for k in range(3)]), float(np.interp(t, q, D)))
    o.tubo([tuple(p) for p in E[::4]], [0.0050 * (1 - 0.84 * k / 10) for k in range(11)], "mate", 5, mezcla("#8aa852", "#c79a58", 0.7 if tinte == "#e8c98a" else 0.0), tapas=False)
    P, UV, T = [], [], []
    for i in range(2 * n):
        s = 1 if i % 2 else -1; t = 0.12 + 0.875 * ((i // 2 + 0.25 * (s > 0)) / n) + g.uniform(-0.004, 0.004); p, b = en(min(t, 0.999)); ta, no = np.array([0, math.cos(b), math.sin(b)]), np.array([0, -math.sin(b), math.cos(b)])
        fi = math.radians(64 - 40 * t + g.uniform(-4, 4)); L = 0.50 * ancho * np.interp(t, [0.12, 0.22, 0.42, 0.62, 0.82, 1.0], [0.62, 0.86, 1.0, 0.95, 0.70, 0.30]) * g.uniform(0.92, 1.05) / max(0.62, math.sin(fi)); la = np.array([s, 0, 0]) * math.cos(pliegue) + no * math.sin(pliegue)
        di = ta * math.cos(fi) + la * math.sin(fi); cr = np.cross(di, no); cr /= np.linalg.norm(cr); gi = g.uniform(-0.35, 0.35); cr = cr * math.cos(gi) + no * math.sin(gi); an = 0.0062 * (0.75 + 0.25 * math.sin(PI * t)); c0 = g.uniform(0.25, 0.42); k = len(P)
        for e, r in ((0.0, 0.22), (0.34, 1.0), (0.70, 0.78), (1.0, 0.0)):
            c = p + di * L * e - np.array([0, 0, 1.0]) * L * 0.20 * e * e
            for l in ((-1, 1) if r else (0,)):
                P.append(tuple(c + cr * an * r * l)); UV.append((u0 + w * (c0 + 0.034 * e + 0.004 * l * r), v0 + h * (0.455 - 0.31 * e)))
        T += [(k, k + 1, k + 3), (k, k + 3, k + 2), (k + 2, k + 3, k + 5), (k + 2, k + 5, k + 4), (k + 4, k + 5, k + 6)]
    o.malla(P, T, "follaje", tinte, 180, UV)


def _plato(o, r, c, sal=None):
    """Plato de la maceta, con la marca de sal que deja el riego."""
    o.revolucion([(r + 0.028, 0), (r + 0.040, 0.0215), (r + 0.036, 0.0225), (r + 0.024, 0.0050), (r - 0.012, 0.0050)], "loza", 23 if o.fino else 14, [c, c, mezcla(sal or c, "#ffffff", 0.10), sal or mezcla(c, "#8a7a60", 0.25), c], suave=50)


def _tierra(o, r, z, sem):
    """Tierra de la maceta: grumosa, más alta junto al tronco, y húmeda (oscura) en el centro."""
    g = np.random.default_rng(60 + sem); f = g.uniform(0, 6.3, 4)
    o.rejilla(lambda u, v: (r * v * math.cos(2 * PI * u), r * v * math.sin(2 * PI * u), z - 0.008 * v * v + (0.0045 * math.sin(6 * PI * u + f[0] + 7 * v) + 0.0030 * math.sin(14 * PI * u + f[1] - 9 * v)) * min(1, 3 * v) * (1 - 0.6 * v)), 26 if o.fino else 14, 6 if o.fino else 1, "mate", lambda P: (lambda q: color("#33261a")[None] * (1 - q) + color("#5c4833")[None] * q)(np.clip(np.hypot(P[:, 0], P[:, 1]) / r, 0, 1)[:, None]))


@objeto("platanillo_maceta", "Planta de hojas grandes en maceta", "salita", medidas=(1.19, 1.24, 1.35), donde="rincón junto al ventanal", max_tris=910, v=4)
def platanillo_maceta(o):
    o.revolucion(ralo(o, [(0, 0.001), (0.1160, 0.001), (0.1260, 0), (0.1360, 0.0100), (0.1720, 0.2900), (0.1770, 0.3180), (0.1760, 0.3340), (0.1700, 0.3400), (0.1620, 0.3380), (0.1560, 0.3050)], 1, 4), "loza", 23, "#e3d9c6", suave=60); _plato(o, 0.130, "#d8cdb8")
    _tierra(o, 0.157, 0.314, 1)
    for i in range(10):
        a, L, inc = i * 137.5, 0.385 + 0.075 * (i % 4), 4 + 3.6 * (i % 5); vieja = i == 4      # la de abajo ya se está secando
        with o.en(0.02 * math.cos(a), 0.02 * math.sin(a), 0.30, rz=a, rx=-inc):
            o.tubo([(0, 0, 0), (0, 0.010, L * 0.5), (0, 0, L)], [0.0135, 0.0095, 0.0060], "mate", 6, mezcla("#7a9a4a", "#9aa860", 0.3 * (i % 3)), tapas=False)
            with o.en(0, 0, L - 0.02):
                _hoja_viva(o, 0.67 + 0.05 * (i % 3), (0.220 + 0.015 * (i % 3)) * (0.86 if vieja else 1), 84, 128 if vieja else 70 + 9 * (i % 4), 0.62 if vieja else 0.30, "#f2cf86" if vieja else ("#ffffff", "#ecf5d8", "#dcebd0")[i % 3], i)
    grava(o, 0.148, 0.312, n=44, hueco=0.045, sem=1, d=0.012)


@objeto("palmita_maceta", "Palmita en maceta de barro", "salita", medidas=(1.32, 1.2, 1.15), donde="rincón junto al ventanal, baño", max_tris=900, v=4)
def palmita_maceta(o):
    o.revolucion(ralo(o, [(0, 0.001), (0.1140, 0.001), (0.1220, 0), (0.1310, 0.0080), (0.1650, 0.2480), (0.1680, 0.2560), (0.1790, 0.2600), (0.1810, 0.2660), (0.1800, 0.2960), (0.1760, 0.3010), (0.1660, 0.3000), (0.1600, 0.2660)], 1, 5, 7), "loza", 21, ralo(o, ["#a8583a", "#c79a80", "#c79a80", "#c08260", "#b8653f", "#b8653f", "#b8653f", "#b8653f", "#bb6c47", "#c98a68", "#c98a68", "#9a4f34"], 1, 5, 7), suave=50); _plato(o, 0.126, "#b0603c", "#c79a80")
    _tierra(o, 0.161, 0.275, 2)
    with o.en(0, 0, 0.262):                                        # cepa con sus vainas viejas
        o.revolucion([(0.046, 0), (0.050, 0.014), (0.036, 0.032), (0.040, 0.040), (0.026, 0.062), (0.012, 0.074)], "mate", 9, ["#6a4c2e", "#8a6a42", "#5a4028", "#8a6a42", "#6a7a3a", "#7a9a4a"], suave=40)
    for i in range(15):
        with o.en(0.02 * math.cos(i * 2.4), 0.02 * math.sin(i * 2.4), 0.265, rz=i * 137.5, ry=6 * (i % 3 - 1)):
            L, a0, cae, ti = 0.92 + 0.05 * (i % 4) - 0.022 * i, 88 - 2.0 * i, (66 + 5 * (i % 4)) * (1.4 if i == 13 else 1), "#e8c98a" if i == 13 else ("#ffffff", "#e4f2d6", "#f4ffe0")[i % 3]
            _fronda_viva(o, L, 0.30 + 0.024 * (i % 3), a0, cae, 0.24, ti if i == 13 else ("#a6cc8c", "#93bd7a", "#b2d290")[i % 3], i) if o.fino else o.follaje("fronda", L, 0.30 + 0.024 * (i % 3), a0=a0, cae=cae, pliegue=0.24, n=6, tinte=ti)
    grava(o, 0.150, 0.272, n=40, hueco=0.055, sem=2, d=0.012)


@objeto("sansevieria", "Lengua de suegra en maceta alta", "salita", medidas=(0.25, 0.25, 1.12), donde="rincón, baño", max_tris=2000, v=3)
def sansevieria(o):
    redondo(o, ralo(o, [(0, 0.001), (0.1100, 0.001), (0.1190, 0), (0.1240, 0.0060), (0.1250, 0.0200), (0.1250, 0.4250), (0.1220, 0.4370), (0.1150, 0.4400), (0.1100, 0.4350), (0.1085, 0.4080)], 1, 3, 6), "piedra_obj", 21, "#cfc6b4", trama=0.30, suave=60)
    _tierra(o, 0.109, 0.414, 3)
    nv = 40 if o.fino else 18; U = (0.0, 0.10, 0.5, 0.90, 1.0) if o.fino else (0.0, 0.12, 0.88, 1.0); m = len(U)
    for i in range(12):
        a, r = i * 137.5, 0.016 + 0.0055 * i; L, tz = 0.68 - 0.030 * i, i * 0.6

        def f(u, v, L=L, tz=tz):                                   # hoja acanalada que tuerce y acaba en púa
            w = 0.060 * (math.sin(PI * min(1, 0.32 + 0.66 * v)) ** 0.7 + 0.012); t = tz + v * 0.9; x = 2 * u - 1
            return (x / 2 * w * math.cos(t) - 0.012 * x * x * math.sin(t), x / 2 * w * math.sin(t) + 0.06 * v * v + 0.012 * x * x * math.cos(t), L * v)
        P, C = [], []
        for j in range(nv + 1):
            for u in U:                  # orilla amarilla, bandas de dos verdes con el filo quebrado
                P.append(f(u, j / nv)); z = j / nv * L
                b = 0.5 + 0.5 * math.sin(z * 105 + 1.5 * math.sin(u * 7 + i) + i); C.append(mezcla("#d9cf7a", "#c2bd62", b) if u in (0.0, 1.0) else mezcla("#2f5a37", "#93b07c", b ** 1.6))
        T = [t for j in range(nv) for k in range(m - 1) for t in ((j * m + k, j * m + k + 1, j * m + k + m + 1), (j * m + k, j * m + k + m + 1, j * m + k + m))]
        with o.en(r * math.cos(a), r * math.sin(a), 0.40, rz=a):
            o.malla(P, T, "mate", np.array(C), 180)
    grava(o, 0.102, 0.410, n=34, hueco=0.050, sem=3, d=0.010)


@objeto("manta_brazo", "Manta tejida en el brazo del sofá", "salita", donde="brazo del sofá o sillón", max_tris=1450, v=4)
def manta_brazo(o):
    """Origen = arriba del brazo (20 cm de ancho en X); cae por fuera y por dentro, con pliegues que nacen en el doblez y flecos anudados."""
    c, c2 = "#d8c8a4", "#b98a5c"; nv = 34 if o.fino else 14; R = 0.027; x0 = 0.1185 - R; w = x0 + R * PI / 2      # arriba plano, la orilla del brazo redonda y de ahí cae sola
    k = 1 if o.fino else 0; U = np.concatenate([np.linspace(-0.372, -w - 0.03, (6, 13)[k])[:-1], [-w - 0.03], np.linspace(-w, -x0, (4, 7)[k]), np.linspace(-x0, x0, (3, 7)[k])[1:-1], np.linspace(x0, w, (4, 7)[k]), [w + 0.03], np.linspace(w + 0.03, 0.252, (4, 9)[k])[1:]]); nu = len(U) - 1; sab = np.unique(np.round(np.concatenate([np.linspace(0, 1, nv + 1), *[[q - 0.0055, q - 0.0045, q + 0.0045, q + 0.0055] for q in (0.09, 0.125, 0.875, 0.91)]]), 4))

    def f(u, v):
        s = float(np.interp(u, np.linspace(0, 1, nu + 1), U)); q = (v - 0.5) * 2; sg = -1 if s > 0 else 1; b = max(0.0, abs(s) - x0); cae = max(0.0, abs(s) - w); k = min(1.0, cae / 0.17); k = k * k * (3 - 2 * k)      # las ondas nacen en el doblez y se abren hacia abajo
        fa = v * 15.0 + (0.5 if sg > 0 else 2.6) + 0.9 * cae / 0.25 * math.sin(v * 3 + sg); on = 0.5 + 0.5 * math.sin(fa); on = 0.62 * on + 0.38 * on * on      # lomos anchos, valles suaves
        y = q * 0.215 * (1 - 0.085 * k) - 0.0085 * k * math.cos(fa) * (1 - q * q) + 0.004 * math.sin(s * 9 + 1); a = min(b / R, PI / 2)
        return (sg * (min(abs(s), x0) + R * math.sin(a) + k * (0.002 + 0.0185 * on)), y, 0.0180 - R * (1 - math.cos(a)) - cae + 0.0012 * math.sin(v * 7 + s * 14) * (1 - min(1, b / R)) + k * (0.007 * math.sin(v * 4.6 + 1.1 * sg) - 0.003 * on))
    P, C = [], []
    for v in sab:
        for i in range(nu + 1):
            P.append(f(i / nu, v)); C.append(mezcla(c2, c2, 0) if any(abs(v - q) < 0.0050 for q in (0.09, 0.125, 0.875, 0.91)) else mezcla(c, "#f4ead0", 0.18 * (0.5 + 0.5 * math.sin(v * 50))))
    n = nu + 1; T = [t for j in range(len(sab) - 1) for i in range(nu) for t in ((j * n + i, j * n + i + 1, (j + 1) * n + i + 1), (j * n + i, (j + 1) * n + i + 1, (j + 1) * n + i))]
    P = np.array(P); T = np.array(T); a = P[T[:, 0]]; nn = np.cross(P[T[:, 1]] - a, P[T[:, 2]] - a); T = T if nn[:, 2].sum() > 0 else T[:, [0, 2, 1]]
    o.malla(P, T, "textil", np.array(C), 180)
    if o.fino:                                                     # orilla cosida, por el lado largo
        for v in (0.012, 0.988):
            pespunte(o, [np.array(f(u, v)) + [0, 0, 0.0008] for u in np.linspace(0, 1, 40)], c2, r=0.0011, paso=0.009)
    for u in (0.0, 1.0):
        Q = [np.array(f(u, v)) + [0, 0, 0.002] for v in np.linspace(0.004, 0.996, 13)]      # el fleco sigue la orilla ondulada de la tela
        for k, (a, b) in enumerate(zip(Q, Q[1:])):
            flecos(o, a, b, 4, 0.060, c2, r=0.0014, cae=(0.03 * np.sign(a[0]), 0, -1), sem=u * 3 + k * 1.7, tupido=True)
