# RLR · Isla La Encantada — Ricardo López Reyero
# Familia RESORT: lo que viste los lugares de todos —recepción, boutique, spa, alberca grande, playa y marina—.
# Lo que ya existe en otras familias (libros, toallas, copas, vestidos, caracolas…) se reúsa desde los conjuntos.
import math

import numpy as np

from lib import PI, Atlas, circulo, curva, fuente, objeto, rect_redondo, texto_centrado
from familias.mesa import _cuenco, _llama

_RLR = "Ricardo López Reyero"
ATLAS = Atlas("resort", lado=1024)
IMP = ATLAS.material
ISLA = "Isla La Encantada"
NOCHE, HUESO, ORO, MAR, CORAL = "#1b2d33", "#f3ecdc", "#d9b77a", "#2f7f8a", "#d9714c"


# ── Impresos ──────────────────────────────────────────────────────────────────
def _letrero(lineas, fondo=NOCHE, tinta=ORO, marco=True):
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill=fondo)
        if marco:
            d.rectangle([5, 5, w - 6, h - 6], outline=tinta)
        y = h / 2 - sum(p * 1.25 for _, p, _ in lineas) / 2
        for txt, px, est in lineas:
            texto_centrado(d, w / 2, y + px * 0.62, txt, fuente(est, px), tinta)
            y += px * 1.25
    return pinta


def _carta_nautica(d, w, h):
    d.rectangle([0, 0, w, h], fill="#dfe9e4")
    for i in range(1, 9):
        d.line([w * i / 9, 0, w * i / 9, h], fill="#b9cbc6"); d.line([0, h * i / 9, w, h * i / 9], fill="#b9cbc6")
    for k, c in enumerate(("#c3dcdc", "#a9cdd0", "#e9d9ac", "#c9b784", "#a08d62")):
        r = 0.36 - k * 0.062
        p = [(w * (0.52 + r * (1 + 0.14 * math.sin(3 * a + 1) + 0.07 * math.sin(7 * a)) * math.cos(a)),
              h * (0.5 + r * 1.1 * (1 + 0.12 * math.sin(2 * a) + 0.06 * math.sin(5 * a + 2)) * math.sin(a))) for a in np.linspace(0, 2 * PI, 60)]
        d.polygon(p, fill=c, outline="#5c7f86")
    cx, cy = w * 0.12, h * 0.8
    for i in range(8):
        a, r = i * PI / 4, h * (0.13 if i % 2 == 0 else 0.07)
        d.line([cx, cy, cx + r * math.cos(a), cy + r * math.sin(a)], fill="#8a3b2a", width=2)
    d.rectangle([w * 0.03, h * 0.04, w * 0.36, h * 0.17], fill="#f4efdf", outline="#5c7f86")
    texto_centrado(d, w * 0.195, h * 0.105, ISLA, fuente("serif", int(h * 0.055)), NOCHE)


def _bandera(d, w, h):
    d.rectangle([0, 0, w, h], fill=MAR); d.rectangle([0, h * 0.36, w, h * 0.64], fill=HUESO)
    texto_centrado(d, w / 2, h * 0.5, ISLA, fuente("serif", int(h * 0.15)), NOCHE)


def _aro(d, w, h):
    d.rectangle([0, 0, w, h], fill="#f6f2e8")
    for k in range(2):
        texto_centrado(d, w * (0.25 + 0.5 * k), h / 2, "ISLA LA ENCANTADA", fuente("serif", int(h * 0.5)), NOCHE)


ATLAS.celda("recepcion", 256, 72, _letrero([("Recepción", 34, "serif")]))
ATLAS.celda("concierge", 256, 72, _letrero([("Concierge", 34, "serif")]))
ATLAS.celda("carta_nautica", 420, 300, _carta_nautica)
ATLAS.celda("etiqueta", 120, 120, _letrero([("Isla", 26, "serif"), ("La Encantada", 14, "serif")], HUESO, NOCHE))
ATLAS.celda("menu_spa", 170, 240, _letrero([("Spa", 34, "serif"), ("Piedras de volcán", 13, "serif"), ("Coco y sal de mar", 13, "serif"), ("Ritual de luna", 13, "serif"), ("Cacao y vainilla", 13, "serif")], "#f1eadb", "#3c4a3f"))
ATLAS.celda("bandera", 240, 150, _bandera)
ATLAS.celda("aro", 512, 40, _aro)
ATLAS.celda("salidas", 230, 300, _letrero([("Hoy en el muelle", 21, "serif"), ("8:00  Buceo en el arrecife", 13, "serif"), ("10:30  Velero de barlovento", 13, "serif"), ("13:00  Kayak de cristal", 13, "serif"), ("18:15  Atardecer a vela", 13, "serif")], "#22313a", HUESO))
ATLAS.celda("ola", 128, 320, lambda d, w, h: ([d.rectangle([0, 0, w, h], fill="#f2ead6")] + [d.polygon([(0, h * (0.55 + k * 0.09)), (w * 0.3, h * (0.47 + k * 0.09)), (w * 0.65, h * (0.6 + k * 0.09)), (w, h * (0.5 + k * 0.09)), (w, h * (0.58 + k * 0.09)), (w * 0.65, h * (0.67 + k * 0.09)), (w * 0.3, h * (0.55 + k * 0.09)), (0, h * (0.62 + k * 0.09))], fill=c) for k, c in enumerate(("#2f7f8a", "#5fb0ae", "#d9714c", "#e9b86a"))]))


def cosa(sub):
    def f(id_, nombre, donde, tris=600, medidas=None):
        return objeto("resort_" + id_, nombre, sub, medidas=medidas, donde=donde, max_tris=tris)
    return f


def _parada(o, w, h, celda, y=0.0, z=0.0, incl=12.0):
    """Hoja impresa parada, viendo a +Y."""
    with o.en(0, y, z, rx=90 - incl, rz=180):
        with o.en(0, h / 2, 0):
            o.lamina(w, h, IMP, uv=ATLAS.uv(celda))


# ── Recepción ─────────────────────────────────────────────────────────────────
rec = cosa("recepción")


def _placa(celda):
    def f(o):
        o.caja(0.27, 0.055, 0.018, "madera_obj", "nogal", r=0.004)
        with o.en(0, 0.002, 0.016, rx=-12):
            o.caja(0.25, 0.006, 0.072, "laton", r=0.002)
        _parada(o, 0.244, 0.067, celda, y=0.0065, z=0.018)
    return f


rec("placa_recepcion", "Placa de latón «Recepción»", "mostrador del lobby", 300)(_placa("recepcion"))
rec("placa_concierge", "Placa de latón «Concierge»", "escritorio del concierge", 300)(_placa("concierge"))


@rec("pantalla", "Pantalla delgada de recepción con teclado", "mostrador del lobby, del lado del anfitrión", 420)
def pantalla(o):
    o.extrusion(rect_redondo(0.22, 0.16, 0.02), 0.008, "acero_cepillado", bisel=0.002)
    o.tubo([(0, 0.02, 0.008), (0, 0.03, 0.14), (0, 0.01, 0.23)], 0.011, "acero_cepillado", 8)
    with o.en(0, 0.0, 0.12):
        o.caja(0.56, 0.014, 0.33, "satinado", "#dcd9d2", r=0.005)
        with o.en(0, -0.0078, 0.17, rx=90):
            o.lamina(0.54, 0.31, "luz_pantalla", "#31525a")
    with o.en(0, -0.2, 0):
        o.caja(0.36, 0.12, 0.009, "satinado", "#e6e3dc", r=0.003)
        for k in range(4):
            with o.en(0, -0.036 + k * 0.024, 0.009):
                o.caja(0.33, 0.018, 0.003, "satinado", "#f7f5f0", r=0.001)


@rec("bandeja_llaves", "Bandeja de nogal con brazaletes de bienvenida", "mostrador del lobby", 1300)
def bandeja_llaves(o):
    o.extrusion(rect_redondo(0.34, 0.2, 0.02), 0.012, "madera_obj", "nogal", bisel=0.003)
    with o.en(0, 0, 0.012):
        o.extrusion(rect_redondo(0.32, 0.18, 0.016), 0.002, "textil", "#cbbf9f")
    for i in range(6):
        with o.en(-0.105 + (i % 3) * 0.105, -0.042 + (i // 3) * 0.084, 0.022, rz=20 * i):
            c = [(0.031 * math.cos(a), 0.026 * math.sin(a), 0) for a in np.linspace(0, 2 * PI, 14, endpoint=False)]
            o.tubo(c, 0.0042, "cuero", 5, (MAR, "#a5603a", HUESO)[i % 3], cerrado=True)
            with o.en(0, 0.026, -0.006):
                o.cilindro(0.009, 0.011, "laton", 10, bisel=0.002)


@rec("esfera_flores", "Esfera de orquídeas blancas en cuenco de piedra", "mostrador y mesas del lobby", 3300)
def esfera_flores(o):
    _cuenco(o, 0.26, 0.13, "piedra_obj", 18, "#57534c", pie=0.5, grosor=0.012)
    o.esfera(0.112, "mate", 12, 8, "#5d7a46", z=0.185)
    r = np.random.default_rng(7)
    for i in range(46):
        z = 1 - (i + 0.5) / 46 * 1.35
        a = i * 2.39996
        s = math.sqrt(max(0, 1 - z * z))
        with o.en(0.125 * s * math.cos(a), 0.125 * s * math.sin(a), 0.19 + 0.115 * z, rz=math.degrees(a) - 90, rx=-math.degrees(math.acos(max(-1, min(1, z))))):
            for p in range(5):
                with o.en(0, 0, 0, rz=72 * p + r.uniform(-9, 9), rx=22):
                    o.barrido([(0.002, 0, 0.002, 0.0008), (0.02, 0.004, 0.0125, 0.0008), (0.036, 0.0, 0.001, 0.0008)], "mate", k=1, color_=("#fbf7ee", "#f6efe2", "#f3dfe0")[i % 3], suave=180)
            o.esfera(0.0045, "mate", 5, 3, "#d9a13a", z=0.005)


# ── Boutique ──────────────────────────────────────────────────────────────────
bou = cosa("boutique")


@bou("sombrero_pie", "Sombrero de palma en pie de latón", "mesas y repisas de la boutique", 900)
def sombrero_pie(o):
    o.cilindro(0.075, 0.01, "laton", 20, bisel=0.002)
    o.tubo([(0, 0, 0.01), (0, 0, 0.27)], 0.006, "laton", 8)
    with o.en(0, 0, 0.27, rx=-10):
        o.revolucion([(0.085, 0.0), (0.12, 0.004), (0.19, -0.012), (0.2, -0.008), (0.19, -0.004), (0.12, 0.012), (0.095, 0.014), (0.09, 0.05), (0.082, 0.1), (0.06, 0.117), (0.02, 0.108), (0, 0.106)], "mimbre", 26, "#e3c894", sy=1.12, suave=70)
        o.revolucion([(0.0965, 0.014), (0.0945, 0.038)], "textil", 26, NOCHE, sy=1.12)


@bou("bolsa_palma", "Bolsa tejida de palma con asas de cuero", "repisas de la boutique", 1050)
def bolsa_palma(o):
    def f(u, v):
        a = 2 * PI * u
        k = 0.78 + 0.22 * v
        return (0.19 * k * math.copysign(abs(math.cos(a)) ** 0.7, math.cos(a)), 0.075 * k * math.copysign(abs(math.sin(a)) ** 0.8, math.sin(a)), 0.27 * v + 0.012 * v * math.cos(2 * a))
    o.rejilla(f, 26, 7, "mimbre", "#cfa968", cierra_u=True)
    o.rejilla(lambda u, v: tuple(np.array(f(1 - u, 1 - v * 0.7)) * (0.965, 0.93, 1.0)), 26, 4, "mimbre", "#a8854e", cierra_u=True)
    o.rejilla(lambda u, v: tuple(np.array(f(u, 0.62 + 0.2 * v)) * (1.012, 1.03, 1.0)), 26, 1, "mimbre", CORAL, cierra_u=True)
    for s in (-1, 1):
        o.tubo(curva([(-0.085, s * 0.07, 0.24), (-0.07, s * 0.075, 0.38), (0, s * 0.06, 0.43), (0.07, s * 0.075, 0.38), (0.085, s * 0.07, 0.24)], 4), 0.006, "cuero", 6, "#7a4526")


@bou("playeras_pila", "Playeras de algodón dobladas", "repisas y mesas de la boutique", 1350)
def playeras_pila(o):
    for i, c in enumerate(("#f4f1ea", "#a9c4cc", "#e9d6b4", MAR, "#f4f1ea", CORAL)):
        with o.en(0.004 * ((i * 7) % 3 - 1), 0.004 * ((i * 5) % 3 - 1), i * 0.028, rz=(i * 37) % 5 - 2):
            o.mullido(0.25, 0.32, 0.028, "textil", c, r=0.012, n=(3, 3, 1), infla=0.003, arruga=0.0012, semilla=i)


@bou("collares", "Busto de lino con collar de coral", "mostrador y mesas de la boutique", 1500)
def collares(o):
    def f(u, v):
        a = 2 * PI * u
        r = 0.05 + 0.055 * (1 - v) ** 0.8 * (1 if v < 0.72 else 0.4) - 0.012 * v
        return (r * 1.15 * math.cos(a), r * 0.62 * math.sin(a) - 0.02 * v, 0.02 + 0.25 * v)
    o.extrusion(rect_redondo(0.17, 0.11, 0.02), 0.02, "madera_obj", "nogal", bisel=0.003)
    o.rejilla(f, 20, 9, "textil", "#e8dfcc", cierra_u=True)
    with o.en(0, -0.02, 0.268):
        o.extrusion([(x * 1.15, y * 0.62) for x, y in circulo(0.041, 16)], 0.006, "textil", "#e8dfcc", bisel=0.002)
    for i in range(23):
        t = i / 22
        a = PI * (0.0 + t)
        v = 0.72 - 0.42 * math.sin(a)
        x, y, z = f(a / (2 * PI), v)
        with o.en(x, y + 0.004, z):
            o.esfera(0.0055 + 0.0035 * math.sin(a), "brillo", 7, 4, CORAL if i % 4 else "#e9c46a")


@bou("caja_regalo", "Cajas de regalo con listón", "mostrador de la boutique", 760)
def caja_regalo(o):
    for x, y, z, w, h, c, l, g in ((0, 0, 0, 0.22, 0.09, NOCHE, ORO, 0), (0.01, 0.005, 0.09, 0.15, 0.07, HUESO, MAR, 14)):
        with o.en(x, y, z, rz=g):
            o.caja(w, w, h, "papel", c, r=0.003)
            with o.en(0, 0, h * 0.62):
                o.caja(w + 0.006, w + 0.006, h * 0.385, "papel", c, r=0.003)
            for r in (0, 90):
                with o.en(0, 0, 0, rz=r):
                    o.caja(0.018, w + 0.009, h + 0.0035, "satinado", l)
            for s in (-1, 1):
                o.tubo(curva([(0, 0, h + 0.004), (s * 0.03, 0.012, h + 0.028), (s * 0.05, 0, h + 0.012), (0, 0, h + 0.004)], 4), 0.004, "satinado", 5, l, aplasta=0.4)


@bou("lentes_exhibidor", "Exhibidor de lentes de sol", "mostrador de la boutique", 1500)
def lentes_exhibidor(o):
    o.extrusion(rect_redondo(0.2, 0.14, 0.012), 0.016, "madera_obj", "nogal", bisel=0.002)
    for s in (-1, 1):
        o.tubo([(s * 0.085, 0, 0.016), (s * 0.085, -0.03, 0.4)], 0.005, "laton", 6)
    for k in range(4):
        z, y = 0.07 + k * 0.095, -0.004 - k * 0.0075
        o.tubo([(-0.085, y, z), (0.085, y, z)], 0.004, "laton", 6)
        cm, cl = (("#5a3018", "#2a2420"), ("#1c1c1e", "#25343a"), ("#e8dcc4", "#6a4a34"), ("#2f6a72", "#1f3036"))[k]
        with o.en(0, y + 0.012, z + 0.006):
            for s in (-1, 1):
                c = [(s * 0.034 + 0.027 * math.cos(a), 0.004 * math.sin(a), 0.021 * math.sin(a)) for a in np.linspace(0, 2 * PI, 14, endpoint=False)]
                o.tubo(c, 0.0026, "brillo", 4, cm, cerrado=True)
                o.malla(np.array([(s * 0.034, 0.002, 0)] + c), np.array([(0, 1 + (i + 1) % 14, 1 + i) for i in range(14)]), "brillo", cl, suave=180)
                o.tubo([(s * 0.061, 0, 0.004), (s * 0.063, -0.06, 0.002), (s * 0.06, -0.1, -0.02)], 0.0024, "brillo", 4, cm)
            o.tubo([(-0.009, 0.001, 0.006), (0.009, 0.001, 0.006)], 0.0024, "brillo", 4, cm)


# ── Spa ───────────────────────────────────────────────────────────────────────
spa = cosa("spa")


@spa("piedras_calientes", "Piedras de volcán tibias en charola de bambú", "mueble de las salas de masaje", 1400)
def piedras_calientes(o):
    o.extrusion(rect_redondo(0.34, 0.2, 0.015), 0.016, "madera_obj", "#c79a5e", bisel=0.003)
    with o.en(0, 0, 0.016):
        o.mullido(0.3, 0.165, 0.012, "rizo", "#f4f0e6", r=0.005, n=(3, 2, 1))
    for i, (x, y, r) in enumerate(((-0.1, -0.03, 0.036), (-0.09, 0.045, 0.03), (-0.02, 0.0, 0.04), (0.06, -0.04, 0.034), (0.055, 0.04, 0.037), (0.12, 0.0, 0.028))):
        with o.en(x, y, 0.028, rz=i * 47):
            o.esfera(r, "piedra_obj", 12, 7, ("#2e2d2f", "#3b3a3a", "#262629")[i % 3], sx=1.0, sy=0.74, sz=0.42, z=r * 0.42)
    for r, z in ((0.03, 0.061), (0.021, 0.083)):
        with o.en(-0.02, 0, z, rz=30):
            o.esfera(r, "piedra_obj", 12, 6, "#34343a", sy=0.8, sz=0.4, z=r * 0.4)


@spa("aceites", "Aceites de coco, vainilla y flor de mayo", "mueble de las salas de masaje", 900)
def aceites(o):
    o.extrusion(rect_redondo(0.25, 0.1, 0.012), 0.012, "piedra_obj", "#4b4a48", bisel=0.002)
    for i, (h, c) in enumerate(((0.13, "#c98a3a"), (0.105, "#8a5a24"), (0.145, "#d8b45a"))):
        with o.en(-0.078 + i * 0.078, 0, 0.012):
            o.revolucion([(0.027, 0), (0.029, 0.004), (0.029, h * 0.66), (0.022, h * 0.8), (0.0095, h * 0.86), (0.0095, h)], "vidrio_color", 14, c)
            with o.en(0, 0, h - 0.002):
                o.cilindro(0.0125, 0.022, "madera_obj", 10, "olivo", bisel=0.002)
            with o.en(0, 0.0296, h * 0.36, rx=90, rz=180):
                o.lamina(0.034, 0.034, IMP, uv=ATLAS.uv("etiqueta"))


@spa("cuenco_petalos", "Cuenco de piedra con agua y flores de mayo", "piso y muebles del spa", 1300)
def cuenco_petalos(o):
    o.revolucion([(0.09, 0), (0.1, 0.006), (0.17, 0.06), (0.195, 0.11), (0.2, 0.12), (0.185, 0.12), (0.178, 0.105)], "piedra_obj", 26, "#6a675f")
    o.revolucion([(0.18, 0.1), (0, 0.1)], "liquido", 26, "#5f8f8a", suave=180)
    for i in range(7):
        a, r = i * 2.4, 0.03 + 0.017 * i
        with o.en(r * math.cos(a), r * math.sin(a), 0.103, rz=i * 40):
            for p in range(5):
                with o.en(0, 0, 0, rz=72 * p, rx=16):
                    o.barrido([(0.001, 0, 0.002, 0.0008), (0.016, 0.004, 0.0115, 0.0008), (0.03, 0.002, 0.002, 0.0008)], "mate", k=1, color_=("#fdf8ec", "#f6c9c0", "#fdf3d8")[i % 3], suave=180)
            o.esfera(0.0045, "mate", 6, 3, "#e5b03a", z=0.004)


@spa("cuenco_tibetano", "Cuenco de bronce con mazo sobre cojín", "mueble de las salas de masaje", 700)
def cuenco_tibetano(o):
    o.mullido(0.18, 0.18, 0.035, "textil", "#7a3a2c", r=0.016, n=(4, 4, 1), infla=0.006)
    with o.en(0, 0, 0.036):
        _cuenco(o, 0.15, 0.075, "bronce", 22, pie=0.45, grosor=0.005, panza=0.14)
    with o.en(0.03, 0.02, 0.115, rz=35, ry=78):
        o.cilindro(0.011, 0.16, "madera_obj", 10, "#6b4226", bisel=0.003)


@spa("incienso", "Incensario de madera con vara encendida", "mueble de las salas de masaje", 160)
def incienso(o):
    o.barrido([(-0.13, 0.012, 0.014, 0.006), (-0.1, 0.004, 0.02, 0.006), (0.09, 0.004, 0.02, 0.006), (0.13, 0.016, 0.015, 0.006)], "madera_obj", color_="#8a5a34")
    o.tubo([(0, -0.11, 0.014), (0, 0.09, 0.085)], 0.0013, "mate", 4, "#5b4632")
    with o.en(0, 0.0905, 0.0852):
        o.esfera(0.002, "luz_vela", 5, 3)


@spa("menu_rituales", "Carta de rituales del spa", "recepción del spa", 100)
def menu_rituales(o):
    o.extrusion(rect_redondo(0.16, 0.05, 0.008), 0.016, "madera_obj", "olivo", bisel=0.002)
    with o.en(0, -0.001, 0.014, rx=-12):
        o.caja(0.146, 0.003, 0.205, "papel", HUESO)
    _parada(o, 0.142, 0.2, "menu_spa", y=0.0012, z=0.016)


@spa("fuente_bambu", "Fuente de bambú y piedra de río", "rincones del spa", 2100)
def fuente_bambu(o):
    o.revolucion([(0.2, 0), (0.24, 0.02), (0.29, 0.2), (0.3, 0.24), (0.27, 0.24), (0.255, 0.19)], "piedra_obj", 24, "#5d5b55")
    o.revolucion([(0.262, 0.2), (0, 0.2)], "liquido", 24, "#4f7f7c", suave=180)
    for i in range(9):
        a = i * 0.72 + 1.9
        with o.en(0.19 * math.cos(a), 0.19 * math.sin(a), 0.18, rz=i * 50):
            o.esfera(0.035 + 0.012 * (i % 3), "piedra_obj", 9, 6, ("#8d897e", "#6e6b64", "#a39c8c")[i % 3], sy=0.75, sz=0.6)
    for x, h in ((-0.21, 0.92), (-0.155, 0.74)):
        with o.en(x, -0.06, 0.16):
            p = []
            for k in range(6):
                z = h * k / 5
                p += [(0.026, z), (0.0285, z + 0.005), (0.026, z + 0.012)]
            o.revolucion(p[:-2] + [(0.018, h), (0.016, h - 0.03)], "satinado", 12, "#b9a35a")
    o.tubo([(-0.2, -0.06, 0.8), (0.05, 0.02, 0.72)], 0.02, "satinado", 10, "#a8934c", tapas=False)
    o.tubo(curva([(0.05, 0.02, 0.715), (0.075, 0.028, 0.66), (0.08, 0.03, 0.2)], 4), 0.006, "cristal", 6)


# ── Alberca grande ────────────────────────────────────────────────────────────
alb = cosa("alberca grande")


@alb("dispensador", "Agua fresca de cítricos en vitrolero", "estación de la alberca", 1500)
def dispensador(o):
    o.cilindro(0.1, 0.13, "madera_obj", 18, "teca", bisel=0.004)
    with o.en(0, 0, 0.13):
        o.revolucion([(0.09, 0), (0.115, 0.01), (0.125, 0.06), (0.12, 0.24), (0.09, 0.28), (0.09, 0.295)], "cristal", 22)
        o.revolucion([(0.0, 0.006), (0.106, 0.012), (0.117, 0.06), (0.113, 0.225), (0, 0.225)], "vidrio_color", 20, "#cfe3b8")
        for i in range(9):
            a = i * 2.4
            with o.en(0.085 * math.cos(a), 0.085 * math.sin(a), 0.03 + i * 0.021, rz=math.degrees(a), ry=75):
                o.cilindro(0.027, 0.005, "comida_brillo", 12, ("#f2a13a", "#d8d24a", "#f0c93c")[i % 3], fondo=True)
        with o.en(0, 0, 0.292):
            o.cilindro(0.097, 0.016, "madera_obj", 18, "teca", bisel=0.004); o.esfera(0.014, "laton", 8, 5, z=0.028)
        o.tubo([(0, 0.115, 0.035), (0, 0.155, 0.035), (0, 0.16, 0.018)], 0.008, "laton", 8)


@alb("mueble_toallas", "Mueble de toallas con toldo de lino", "orilla de la alberca principal", 5600)
def mueble_toallas(o):
    for z in (0.12, 0.52, 0.92):
        with o.en(0, 0, z):
            o.caja(1.5, 0.5, 0.035, "madera_obj", "teca", r=0.006)
    for x in (-0.72, 0.72):
        for y in (-0.22, 0.22):
            with o.en(x, y, 0):
                o.caja(0.05, 0.05, 2.1 if y < 0 else 1.95, "madera_obj", "teca", r=0.004)
    o.rejilla(lambda u, v: (-0.86 + 1.72 * u, -0.34 + 0.86 * v, 2.12 - 0.17 * v - 0.03 * math.sin(PI * v)), 8, 5, "textil", "#f1ead9", suave=180)
    o.rejilla(lambda u, v: (-0.86 + 1.72 * u, 0.52 + 0.004 * math.sin(u * 40), 1.95 - (0.15 + 0.03 * math.cos(u * 2 * PI * 7)) * v), 42, 1, "textil", MAR, suave=180)
    for fila, z in enumerate((0.155, 0.555)):
        for i in range(9):
            for k in range(2 if fila == 0 else 3):
                with o.en(-0.6 + i * 0.15 + (0.075 if k == 1 else 0), 0.0, z + 0.065 + k * 0.112, rx=90):
                    if k != 1 or i < 8:
                        with o.en(0, 0, -0.2):
                            o.revolucion([(0.062, 0.0), (0.066, 0.02), (0.066, 0.38), (0.062, 0.4), (0.045, 0.396), (0.04, 0.388), (0.02, 0.394), (0, 0.39)], "rizo", 9, (HUESO, HUESO, "#5fb0ae")[(i + k) % 3])


# ── Playa ─────────────────────────────────────────────────────────────────────
pla = cosa("playa")


@pla("castillo_arena", "Castillo de arena con conchas", "arena mojada, cerca de la orilla", 1800)
def castillo_arena(o):
    A = "#d8bd8c"
    o.revolucion([(0.62, 0), (0.5, 0.05), (0.4, 0.1), (0.36, 0.16), (0, 0.17)], "mate", 22, A, suave=70)
    for i in range(4):
        a = i * PI / 2 + PI / 4
        with o.en(0.27 * math.cos(a), 0.27 * math.sin(a), 0.14):
            o.revolucion([(0.085, 0), (0.07, 0.17), (0.082, 0.175), (0.08, 0.205), (0.055, 0.205), (0.055, 0.19), (0, 0.19)], "mate", 12, A)
            for k in range(5):
                with o.en(0.068 * math.cos(k * 1.257), 0.068 * math.sin(k * 1.257), 0.2):
                    o.caja(0.026, 0.026, 0.024, "mate", A)
    with o.en(0, 0, 0.16):
        o.revolucion([(0.14, 0), (0.115, 0.2), (0.13, 0.205), (0.128, 0.235), (0.09, 0.235), (0.085, 0.26), (0.0, 0.42)], "mate", 16, "#d2b683")
    for i in range(4):
        with o.en(0, 0, 0.14, rz=90 * i):
            with o.en(0, 0.19, 0):
                o.caja(0.27, 0.05, 0.09, "mate", A, r=0.006)
    o.tubo([(0, 0, 0.56), (0, 0, 0.72)], 0.003, "madera_obj", 5, "teca")
    for s in (-1, 1):
        o.malla(np.array([(0, s * 0.001, 0.71), (0.09, 0.01 + s * 0.001, 0.68), (0, s * 0.001, 0.65)]), np.array([(0, 1, 2) if s < 0 else (0, 2, 1)]), "textil", CORAL, suave=180)
    for i in range(9):
        a = i * 0.698
        with o.en(0.43 * math.cos(a), 0.43 * math.sin(a), 0.085, rz=math.degrees(a), ry=30):
            o.esfera(0.026, "loza", 8, 4, ("#f3e3d0", "#e8b89a", "#f7f1e4")[i % 3], sy=1.15, sz=0.45)


@pla("cubeta_pala", "Cubeta y pala de madera", "junto al castillo de arena", 420)
def cubeta_pala(o):
    o.revolucion([(0.075, 0), (0.08, 0.003), (0.105, 0.19), (0.109, 0.196), (0.103, 0.196), (0.077, 0.01), (0, 0.01)], "satinado", 18, MAR)
    o.tubo(curva([(-0.105, 0, 0.185), (-0.1, 0.07, 0.26), (0, 0.1, 0.285), (0.1, 0.07, 0.26), (0.105, 0, 0.185)], 4), 0.003, "acero_cepillado", 5)
    with o.en(0.2, 0.05, 0.02, rz=25):
        o.barrido([(-0.2, 0.01, 0.011, 0.014), (0.02, 0.006, 0.011, 0.014), (0.05, 0.0, 0.035, 0.006), (0.14, 0.004, 0.04, 0.005), (0.17, 0.008, 0.02, 0.004)], "madera_obj", color_="#c79a5e")


@pla("toalla_tendida", "Toalla de rayas tendida en la arena", "arena, viendo al mar", 520)
def toalla_tendida(o):
    n = 9
    for i in range(n):
        x0, x1 = -0.45 + 0.9 * i / n, -0.45 + 0.9 * (i + 1) / n
        o.rejilla(lambda u, v, a=x0, b=x1: (a + (b - a) * u, -0.9 + 1.8 * v, 0.014 + 0.007 * math.sin((a + (b - a) * u) * 9 + v * 7) + 0.006 * math.sin(v * 17 + a * 3)), 1, 14, "rizo", (HUESO, "#5fb0ae", HUESO, MAR)[i % 4], suave=180)


@pla("bandera_playa", "Bandera de la isla en asta de bambú", "entrada de la playa", 420)
def bandera_playa(o):
    o.tubo([(0, 0, 0), (0, 0, 3.1)], 0.022, "satinado", 8, "#b9a35a")
    f = lambda u, v: (0.024 + 0.95 * u, 0.07 * math.sin(u * 7) * u, 3.02 - 0.6 * v - 0.05 * u * u)
    o.rejilla(f, 14, 5, IMP, suave=180, uv=ATLAS.uv("bandera"))
    def reves(u, v):
        x, y, z = f(1 - u, v)
        return (x, y + 0.006, z)
    o.rejilla(reves, 14, 5, IMP, suave=180, uv=ATLAS.uv("bandera"))


# ── Marina y club náutico ─────────────────────────────────────────────────────
mar = cosa("marina")


@mar("tabla_surf", "Tabla de surf pintada a mano", "terraza del club náutico y playa", 620)
def tabla_surf(o):
    L, W = 1.05, 0.255
    def w(t):
        return W * max(0.0, 1 - abs(t) ** 2.7) ** 0.5
    f = lambda s: (lambda u, v: (lambda t: ((2 * u - 1) * w(t), 0.05 * abs(t) ** 3 + s * 0.03 * (1 - (2 * u - 1) ** 2) ** 0.5 * (1 - abs(t) ** 6) ** 0.5, 1.05 + L * t))((2 * v - 1) * 0.999))
    o.rejilla(f(1), 6, 20, IMP, suave=180, uv=ATLAS.uv("ola"), voltea=True)
    o.rejilla(f(-1), 6, 20, "brillo", HUESO, suave=180)
    for x, h in ((0, 0.12), (-0.09, 0.075), (0.09, 0.075)):
        z = 0.2 if x == 0 else 0.32
        P = np.array([(x, -0.02, z), (x, -0.02, z + 0.11), (x, -0.02 - h, z - 0.02)])
        for s in (-1, 1):
            o.malla(P + (s * 0.004, 0, 0), np.array([(0, 1, 2) if s < 0 else (0, 2, 1)]), "brillo", NOCHE, suave=180)


@mar("salvavidas", "Aro salvavidas «Isla La Encantada»", "muro y postes del muelle", 1500)
def salvavidas(o):
    R, r = 0.29, 0.065
    c = [(R * math.cos(a), 0, R * math.sin(a)) for a in np.linspace(0, 2 * PI, 32, endpoint=False)]
    o.tubo(c, r, "satinado", 12, "#f6f2e8", cerrado=True)
    for i in range(4):
        a0 = i * PI / 2 + PI / 4
        c2 = [(R * math.cos(a), 0, R * math.sin(a)) for a in np.linspace(a0 - 0.16, a0 + 0.16, 5)]
        o.tubo(c2, r * 1.03, "satinado", 12, CORAL, tapas=False)
    o.rejilla(lambda u, v: ((R - 0.025 + 0.05 * v) * math.cos(PI - PI * 2 * u), 0.0665 - 0.004 * (2 * v - 1) ** 2, (R - 0.025 + 0.05 * v) * math.sin(PI - PI * 2 * u)), 32, 1, IMP, suave=180, uv=ATLAS.uv("aro"), voltea=True)
    cu = [((R + r + 0.012 + 0.02 * math.sin(4 * a + PI / 2) ** 2) * math.cos(a), 0, (R + r + 0.012 + 0.02 * math.sin(4 * a + PI / 2) ** 2) * math.sin(a)) for a in np.linspace(0, 2 * PI, 32, endpoint=False)]
    o.tubo(cu, 0.006, "textil", 4, "#cbb68e", cerrado=True)


@mar("cabo_enrollado", "Cabo adujado en espiral", "muelle, junto a la bita", 1900)
def cabo_enrollado(o):
    p = []
    for k in range(3):
        for i in range(24):
            a = i * 2 * PI / 24
            t = (k + i / 24)
            p.append(((0.25 - 0.056 * t) * math.cos(a), (0.25 - 0.056 * t) * math.sin(a), 0.016))
    o.tubo(p, 0.0165, "textil", 6, "#d8c9a4")
    p = [((0.225 - 0.056 * t) * math.cos(a), (0.225 - 0.056 * t) * math.sin(a), 0.044) for t, a in ((i / 24, i * 2 * PI / 24) for i in range(44))]
    o.tubo(p + [(0.3, 0.12, 0.02), (0.55, 0.05, 0.016)], 0.0165, "textil", 6, "#d8c9a4")


@mar("bita", "Cornamusa de bronce", "orilla del muelle", 420)
def bita(o):
    o.extrusion(rect_redondo(0.24, 0.09, 0.03), 0.012, "bronce", bisel=0.003)
    for s in (-1, 1):
        o.tubo([(s * 0.05, 0, 0.012), (s * 0.045, 0, 0.075)], 0.017, "bronce", 8)
    o.tubo([(-0.19, 0, 0.1), (-0.12, 0, 0.088), (0.12, 0, 0.088), (0.19, 0, 0.1)], [0.01, 0.018, 0.018, 0.01], "bronce", 8)


@mar("tanque_buceo", "Tanque de buceo con chaleco y regulador", "club náutico", 1500)
def tanque_buceo(o):
    o.revolucion([(0.07, 0), (0.09, 0.01), (0.092, 0.06), (0.092, 0.52), (0.07, 0.585), (0.022, 0.61), (0.022, 0.65)], "satinado", 18, "#e8c23a")
    o.revolucion([(0.094, 0), (0.096, 0.09), (0.092, 0.095)], "mate", 18, "#1c1c1e")
    with o.en(0, 0, 0.65):
        o.cilindro(0.028, 0.035, "acero_pulido", 12, bisel=0.004)
    o.tubo([(0.02, 0, 0.668), (0.075, 0, 0.668)], 0.013, "mate", 8, "#1c1c1e")
    for s in (-1, 1):
        with o.en(s * 0.085, 0.105, 0.17, rz=s * -8):
            o.mullido(0.15, 0.06, 0.38, "textil", "#1f2b33", r=0.025, n=(3, 2, 4), infla=0.01, arruga=0.002, semilla=3 + s)
            with o.en(0, 0.035, 0.12):
                o.caja(0.1, 0.012, 0.13, "textil", MAR, r=0.004)
    for z in (0.22, 0.44):
        with o.en(0, 0, z):
            o.revolucion([(0.0955, 0), (0.0955, 0.045)], "textil", 18, "#1f2b33")
    o.tubo(curva([(-0.02, 0, 0.67), (-0.16, 0.02, 0.68), (-0.23, 0.08, 0.5), (-0.17, 0.15, 0.34)], 5), 0.0075, "mate", 6, "#1c1c1e")
    with o.en(-0.17, 0.155, 0.32, rx=90):
        o.cilindro(0.033, 0.032, "satinado", 14, "#26282b", bisel=0.006)


@mar("chaleco", "Chaleco salvavidas colgado", "club náutico", 1100)
def chaleco(o):
    for s in (-1, 1):
        with o.en(s * 0.115, 0.03, -0.56):
            o.mullido(0.2, 0.06, 0.46, "textil", CORAL, r=0.025, n=(3, 2, 4), infla=0.008, arruga=0.002, semilla=5 + s)
        o.tubo([(s * 0.13, 0.03, -0.11), (s * 0.1, 0.0, -0.02), (s * 0.13, -0.04, -0.11)], 0.018, "textil", 6, NOCHE)
    with o.en(0, -0.045, -0.56):
        o.mullido(0.42, 0.05, 0.47, "textil", CORAL, r=0.022, n=(4, 1, 4), infla=0.006, semilla=2)
    for z in (-0.46, -0.3):
        with o.en(0, 0.064, z):
            o.caja(0.4, 0.004, 0.028, "textil", NOCHE); o.caja(0.05, 0.016, 0.036, "satinado", "#1c1c1e", r=0.003)


@mar("carta_nautica", "Carta náutica de la isla con compás y pesas de latón", "club náutico", 520)
def carta_nautica(o):
    with o.en(0, 0, 0.002):
        o.lamina(0.7, 0.5, IMP, uv=ATLAS.uv("carta_nautica"), nx=8, ny=2, f=lambda x, y: 0.0015 + 0.035 * max(0, abs(x) - 0.3) ** 1.3)
    for x, y in ((-0.28, 0.19), (0.28, -0.19)):
        with o.en(x, y, 0.004):
            o.cilindro(0.022, 0.018, "laton", 14, bisel=0.003)
    with o.en(0.12, -0.06, 0.006, rz=20):
        for s in (-1, 1):
            o.tubo([(0, 0.13, 0.004), (s * 0.045, -0.02, 0.003)], 0.003, "laton", 6)
        with o.en(0, 0.13, 0):
            o.cilindro(0.008, 0.01, "laton", 10)
    with o.en(-0.1, 0.13, 0.004, rz=-12):
        o.caja(0.32, 0.035, 0.004, "cristal")


@mar("timon", "Timón de caoba y latón", "muro del club náutico", 1700)
def timon(o):
    for R, r, m in ((0.31, 0.02, "madera_obj"), (0.285, 0.006, "laton")):
        c = [(R * math.cos(a), 0.05, R * math.sin(a)) for a in np.linspace(0, 2 * PI, 28, endpoint=False)]
        o.tubo(c, r, m, 7, "#6b3a22", cerrado=True)
    with o.en(0, 0.02, 0, rx=-90):
        o.cilindro(0.06, 0.06, "madera_obj", 16, "#6b3a22", bisel=0.008, fondo=True)
        with o.en(0, 0, 0.058):
            o.cilindro(0.032, 0.01, "laton", 14, bisel=0.004)
    for i in range(8):
        a = i * PI / 4
        q = lambda r: (r * math.cos(a), 0.05, r * math.sin(a))
        o.tubo([q(0.05), q(0.16), q(0.29), q(0.34), q(0.39), q(0.43)], [0.011, 0.015, 0.011, 0.011, 0.017, 0.009], "madera_obj", 7, "#7a4428")


@mar("pizarra_salidas", "Pizarra con las salidas del día", "entrada del muelle y club náutico", 300)
def pizarra_salidas(o):
    for s in (-1, 1):
        with o.en(0, s * 0.2, 0, rx=s * 11):
            for x in (-0.31, 0.31):
                with o.en(x, 0, 0):
                    o.caja(0.035, 0.022, 1.12, "madera_obj", "teca", r=0.003)
            if s > 0:
                for z in (0.22, 1.06):
                    with o.en(0, 0, z):
                        o.caja(0.6, 0.022, 0.04, "madera_obj", "teca", r=0.003)
                with o.en(0, 0, 0.255):
                    o.caja(0.59, 0.012, 0.81, "satinado", "#22313a")
                    with o.en(0, 0.0068, 0.405, rx=90, rz=180):
                        o.lamina(0.58, 0.8, IMP, uv=ATLAS.uv("salidas"))


@mar("remos", "Remos de cedro recargados", "club náutico y renta de kayaks", 420)
def remos(o):
    for i, x in enumerate((-0.12, 0.1)):
        with o.en(x, 0.28, 0.02, rx=8 + i * 2, ry=3 - i * 5):
            o.tubo([(0, 0, 0.3), (0, 0, 1.95)], 0.017, "madera_obj", 8, "#c08a4e")
            with o.en(0, 0, 0.0, rx=90):
                o.barrido([(0.0, 0, 0.055, 0.008), (0.1, 0, 0.082, 0.01), (0.32, 0, 0.06, 0.014), (0.42, 0, 0.018, 0.026)], "madera_obj", color_=(MAR, CORAL)[i])
            with o.en(0, 0, 1.93, ry=90):
                with o.en(0, 0, -0.06):
                    o.cilindro(0.015, 0.12, "madera_obj", 8, "#7a4428", fondo=True)


# ── Jardineras: matas de follaje escaneado (cubren las bolas de lejos que pone K.mata en los edificios) ──
def _mata(o, rama, tintes, flor=None, tf=()):
    for i in range(34):
        t = (i + 0.5) / 34
        a, b = i * 2.39996, math.acos(1 - 0.92 * t)
        f = flor and i % 2 == 0
        with o.en(0.09 * math.sin(b) * math.cos(a), 0.09 * math.sin(b) * math.sin(a), 0.05 + 0.12 * math.cos(b), rz=math.degrees(a) - 90, ry=30 * (i % 3 - 1)):
            o.follaje(flor if f else rama, 0.32 + 0.045 * (i % 4), 0.32, a0=90 - math.degrees(b) * 0.92, cae=30, pliegue=0.1, n=2, tinte=tf[i % len(tf)] if f else tintes[i % len(tintes)])


@objeto("mata_verde", "Mata de arbusto verde", "jardín", medidas=(0.95, 0.95, 0.60), donde="jardineras", max_tris=300)
def mata_verde(o):
    _mata(o, "ramaChica", ("#ffffff", "#e8f4dc", "#f6ffe8"))


@objeto("mata_clara", "Mata de hoja clara", "jardín", medidas=(0.95, 0.95, 0.60), donde="jardineras", max_tris=300)
def mata_clara(o):
    _mata(o, "ramaArbusto", ("#ffffff", "#f4ffd8", "#fffbe0"))


@objeto("mata_buganvilia", "Mata de buganvilia", "jardín", medidas=(0.95, 0.95, 0.60), donde="jardineras", max_tris=300)
def mata_buganvilia(o):
    _mata(o, "ramaArbusto", ("#ffffff", "#e8f4dc"), "florBugan", ("#e0287a", "#f0488e", "#c81e6a"))


@objeto("mata_blanca", "Mata de flor blanca", "jardín", medidas=(0.95, 0.95, 0.60), donde="jardineras", max_tris=300)
def mata_blanca(o):
    _mata(o, "ramaChica", ("#ffffff", "#e8f4dc"), "florMasa", ("#ffffff", "#fff8e8"))


# ── Plantas grandes de maceta, sin maceta (la pone K.maceta): 1.9 m de follaje, se escalan con el ancla ──
@objeto("follaje_platanera", "Platanera de maceta grande", "jardín", medidas=(1.9, 1.9, 1.60), donde="macetas grandes", max_tris=700)
def follaje_platanera(o):
    for i in range(11):
        L, inc = 0.45 + 0.13 * (i % 5), 3 + 3.6 * (i % 5)
        with o.en(0.05 * math.cos(i * 2.4), 0.05 * math.sin(i * 2.4), 0.01, rz=i * 137.5, rx=-inc):
            o.tubo([(0, 0, 0), (0, 0.02, L * 0.5), (0, 0, L)], [0.024, 0.019, 0.012], "mate", 6, "#7f9a52", tapas=False)
            with o.en(0, 0, L - 0.04):
                o.follaje("platano", 0.98 + 0.09 * (i % 3), 0.30 + 0.02 * (i % 3), a0=85, cae=58 + 11 * (i % 4), pliegue=0.2, n=7, tinte=("#ffffff", "#ecf5d8", "#dcebd0")[i % 3])


@objeto("follaje_kentia", "Kentia de maceta grande", "jardín", medidas=(3.0, 2.7, 1.9), donde="macetas grandes", max_tris=700)
def follaje_kentia(o):
    for i in range(17):
        with o.en(0.04 * math.cos(i * 2.4), 0.04 * math.sin(i * 2.4), 0.04, rz=i * 137.5, ry=6 * (i % 3 - 1)):
            o.follaje("fronda", 2.15 + 0.12 * (i % 4) - 0.055 * i, 0.74 + 0.05 * (i % 3), a0=88 - 2.0 * i, cae=58 + 6 * (i % 4), pliegue=0.24, n=8, tinte=("#ffffff", "#e9f5dc", "#f6ffe6")[i % 3])


@objeto("follaje_ficus", "Ficus lyrata de maceta grande", "jardín", medidas=(1.1, 1.1, 1.9), donde="macetas grandes", max_tris=1300)
def follaje_ficus(o):
    for s, ax in ((0, 0.09), (1.7, -0.12), (3.3, 0.05), (4.9, -0.05)):
        cam = curva([(0.05 * math.cos(s), 0.05 * math.sin(s), 0.005), (ax, 0.10 * math.sin(s), 0.8), (ax * 2.4, 0.24 * math.sin(s), 1.55)], 3)
        o.tubo(cam, [0.022 - 0.0018 * k for k in range(len(cam))], "madera_obj", 6, "#7a6248", tapas=False)
        for k in range(17):
            t = 0.28 + 0.72 * k / 16; q = t * (len(cam) - 1); j = min(len(cam) - 2, int(q)); f = q - j
            p = [cam[j][c] * (1 - f) + cam[j + 1][c] * f for c in range(3)]
            with o.en(p[0], p[1], p[2], rz=k * 137.5 + s * 60, ry=10 * (k % 3 - 1)):
                o.follaje("anturioB", 0.40 + 0.04 * (k % 3) - 0.10 * (t > 0.93), 0.21 + 0.02 * (k % 2), a0=20 + 50 * t - 9 * (k % 3), cae=46, pliegue=0.2, n=3, tinte=("#ffffff", "#e6ffd8", "#f4ffe0")[k % 3])


@objeto("follaje_oreja", "Oreja de elefante de maceta grande", "jardín", medidas=(2.35, 2.0, 1.29), donde="macetas grandes", max_tris=900)
def follaje_oreja(o):
    for i in range(17):
        L, a = 0.62 + 0.15 * (i % 6), math.radians(86 - 6.5 * (i % 6))
        with o.en(0.06 * math.cos(i), 0.06 * math.sin(i), 0.01, rz=i * 137.5):
            p1 = (0, L * math.cos(a) + 0.05, L * math.sin(a))
            o.tubo([(0, 0, 0), (0, p1[1] * 0.35, p1[2] * 0.6), p1], [0.016, 0.012, 0.007], "mate", 5, "#5a7a42", tapas=False)
            g = 0.50 + 0.06 * (i % 4)
            with o.en(0, p1[1] - g * 0.27, p1[2] + 0.05, ry=9 * (i % 3 - 1)):
                o.follaje("monstera" if i % 2 else "orejaB", g, g, a0=8 - 5 * (i % 3), cae=48 + 8 * (i % 3), pliegue=0.16, n=5, tinte=("#ffffff", "#dfe8d2", "#eef2dc")[i % 3])
