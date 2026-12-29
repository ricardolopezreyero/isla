# RLR · Isla La Encantada — Ricardo López Reyero
# Familia YATE: lo que sólo se ve a bordo —el nombre en la popa, la bitácora del puente, la torre de mariscos, el caviar,
# el propulsor submarino, la canasta para dejar los zapatos—. Copas, vajilla, blancos y botellas se reúsan de las demás familias.
#   Se corre con:  python3 herramientas/objetos/fabrica_objetos.py --familia yate
import math

import numpy as np

from lib import PI, Atlas, circulo, curva, fuente, objeto, rect_redondo

_RLR = "Ricardo López Reyero"
ATLAS = Atlas("yate", lado=1024)
IMP = ATLAS.material
NOCHE, HUESO, ORO, BLANCO = "#16293a", "#f3ecdc", "#c79a54", "#f4f3ef"
NOMBRES = {"a": "Luna Encantada", "b": "Laguna", "c": "Coral", "d": "Obsidiana", "e": "Volcán", "f": "Buganvilia", "g": "Brisa"}     # letra de cada yate en data/mundo.json


def _nombre(txt):
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill=NOCHE); d.rectangle([5, 5, w - 6, h - 6], outline=ORO, width=2); px = int(h * 0.54); f = fuente("serif", px)
        while d.textlength(txt, font=f) > w * 0.86: px -= 1; f = fuente("serif", px)
        d.text((w / 2, h * 0.39), txt, font=f, fill=HUESO, anchor="mm"); d.text((w / 2, h * 0.82), "ISLA  LA  ENCANTADA", font=fuente("sans", int(h * 0.12)), fill=ORO, anchor="mm")
        for s in (-1, 1): d.line([w / 2 + s * w * 0.16, h * 0.82, w / 2 + s * w * 0.30, h * 0.82], fill=ORO, width=2)
    return pinta


def _pagina(d, w, h):
    d.rectangle([0, 0, w, h], fill="#f7f1e2"); d.text((w / 2, h * 0.065), "Bitácora de navegación", font=fuente("serif", int(h * 0.05)), fill=NOCHE, anchor="mm")
    for i in range(14):
        y = h * (0.16 + i * 0.056); d.line([w * 0.07, y, w * 0.93, y], fill="#cfc3a6")
        if i < 9: d.text((w * 0.09, y - h * 0.043), ("06:10  zarpa con mar en calma", "07:25  delfines por estribor", "09:00  fondeado frente al arrecife", "11:40  buceo, doce metros de vista", "13:30  comida en cubierta", "15:33  parvada rumbo al cráter", "17:05  levantamos ancla", "18:20  atardecer por la amura", "19:00  amarrado en la marina")[i], font=fuente("cursiva" if i % 9 else "serif", int(h * 0.034)), fill="#2b3f56")


def _bienvenido(d, w, h):
    d.rectangle([0, 0, w, h], fill=NOCHE); d.rectangle([9, 9, w - 10, h - 10], outline=ORO, width=3)
    d.text((w / 2, h * 0.44), "Bienvenidos a bordo", font=fuente("serif", int(h * 0.21)), fill=HUESO, anchor="mm"); d.text((w / 2, h * 0.72), "ISLA  LA  ENCANTADA", font=fuente("sans", int(h * 0.09)), fill=ORO, anchor="mm")


def _descalzos(d, w, h):
    d.rectangle([0, 0, w, h], fill=HUESO); d.rectangle([5, 5, w - 6, h - 6], outline=ORO, width=2)
    d.text((w / 2, h * 0.40), "A bordo, descalzos", font=fuente("serif", int(h * 0.20)), fill=NOCHE, anchor="mm"); d.text((w / 2, h * 0.70), "Aquí cuidamos sus zapatos", font=fuente("sans", int(h * 0.11)), fill="#6f6552", anchor="mm")


def _extintor(d, w, h):
    d.rectangle([0, 0, w, h], fill="#f2efe8"); d.text((w / 2, h * 0.22), "EXTINTOR", font=fuente("sans", int(h * 0.13)), fill="#9c1c18", anchor="mm")
    for i in range(4): d.rectangle([w * 0.12, h * (0.44 + i * 0.12), w * (0.86 - 0.1 * (i % 2)), h * (0.48 + i * 0.12)], fill="#8c8478")


for k, v in NOMBRES.items():
    ATLAS.celda("nombre_" + k, 500, 100, _nombre(v))
ATLAS.celda("bitacora", 300, 400, _pagina)
ATLAS.celda("bienvenido", 420, 170, _bienvenido)
ATLAS.celda("descalzos", 260, 120, _descalzos)
ATLAS.celda("extintor", 120, 150, _extintor)


def cosa(id_, nombre, donde, tris=600, medidas=None):
    return objeto("yate_" + id_, nombre, "yates", medidas=medidas, donde=donde, max_tris=tris)


def _placa(k):
    @cosa("nombre_" + k, f"Nombre en la popa: «{NOMBRES[k]}»", "peto de popa del yate", 60)
    def f(o):
        with o.en(0, 0.004, 0.336, rx=90, rz=180): o.lamina(3.0, 0.60, IMP, uv=ATLAS.uv("nombre_" + k))
        for z in (-0.306, 0.306):
            with o.en(0, 0.004, 0.336 + z - 0.006): o.caja(3.012, 0.014, 0.012, "laton")
        for x in (-1.5, 1.5):
            with o.en(x, 0.004, 0.030): o.caja(0.012, 0.014, 0.612, "laton")
    return f


for _k in NOMBRES:
    _placa(_k)


@cosa("tapete_bordo", "Tapete «Bienvenidos a bordo»", "muelle, al pie de la pasarela", 60)
def tapete_bordo(o):
    o.caja(1.30, 0.58, 0.012, "textil", NOCHE, r=0.004)
    with o.en(0, 0, 0.0135, rz=180): o.lamina(1.22, 0.50, IMP, uv=ATLAS.uv("bienvenido"))


@cosa("canasta_zapatos", "Canasta de palma para dejar los zapatos", "muelle, junto a la pasarela", 1600)
def canasta_zapatos(o):
    o.revolucion([(0.20, 0), (0.255, 0.05), (0.275, 0.16), (0.27, 0.27), (0.255, 0.27), (0.255, 0.16), (0.19, 0.03), (0, 0.03)], "mate", 22, "#c39a62")
    for i in range(7):
        r = 0.232 + 0.045 * math.sin(PI * min(1, (i + 1) / 6) * 0.6); o.tubo([(r * math.cos(a), r * math.sin(a), 0.03 + i * 0.038) for a in np.linspace(0, 2 * PI, 22, endpoint=False)], 0.011, "mate", 4, "#b4884f" if i % 2 else "#cfa970", cerrado=True)
    with o.en(0, 0.285, 0.16, rx=80, rz=180): o.lamina(0.26, 0.12, IMP, uv=ATLAS.uv("descalzos"))


@cosa("bitacora", "Bitácora de navegación abierta con su pluma", "consola del puente", 420)
def bitacora(o):
    o.caja(0.46, 0.31, 0.008, "satinado", NOCHE, r=0.002)
    for s in (-1, 1):
        with o.en(s * 0.111, 0, 0.012, rz=180): o.lamina(0.215, 0.29, IMP, uv=ATLAS.uv("bitacora"), nx=6, ny=1, f=lambda x, y, s=s: 0.010 - 0.016 * abs(abs(x) - 0.03))
    o.tubo([(0.02, -0.10, 0.027), (0.15, 0.02, 0.027)], [0.0045, 0.006], "brillo", 8, "#101010"); o.tubo([(0.0, -0.118, 0.026), (0.02, -0.10, 0.027)], [0.001, 0.0045], "laton", 6)


@cosa("radio_vhf", "Radio marino con su micrófono", "consola del puente", 700)
def radio_vhf(o):
    o.caja(0.20, 0.09, 0.085, "satinado", "#1b1d20", r=0.006)
    with o.en(-0.03, 0.0465, 0.035, rx=90, rz=180): o.lamina(0.09, 0.038, "luz_pantalla", "#8fe3c0")
    for x in (0.045, 0.078):
        with o.en(x, 0.045, 0.045, rx=-90): o.cilindro(0.012, 0.014, "satinado", 12, "#3a3d42", bisel=0.002)
    o.tubo(curva([(0.10, 0.02, 0.03), (0.15, 0.10, 0.012), (0.19, 0.02, 0.012), (0.185, -0.03, 0.03)], 5), 0.005, "mate", 6, "#101113")
    with o.en(0.185, -0.04, 0): o.caja(0.055, 0.075, 0.034, "satinado", "#1b1d20", r=0.008)


@cosa("torre_mariscos", "Torre de mariscos sobre hielo", "barra o mesa de la cubierta", 3400)
def torre_mariscos(o):
    rng = np.random.default_rng(7)
    for r, z in ((0.19, 0.0), (0.135, 0.20)):
        with o.en(0, 0, z): o.revolucion([(r * 0.86, 0), (r, 0.03), (r + 0.006, 0.036), (r - 0.004, 0.036), (r * 0.84, 0.010), (0, 0.010)], "acero_pulido", 24)
        with o.en(0, 0, z + 0.012): o.revolucion([(r * 0.93, 0), (r * 0.90, 0.022), (r * 0.5, 0.036), (0, 0.040)], "comida", 18, "#e9f3f5")
        n = 9 if r > 0.15 else 7
        for i in range(n):
            a = i * 2 * PI / n; x, y = r * 0.74 * math.cos(a), r * 0.74 * math.sin(a)
            if i % 3 == 0:                                       # ostión en su concha
                with o.en(x, y, z + 0.034, rz=math.degrees(a), rx=6): o.revolucion([(0.004, 0), (0.030, 0.006), (0.036, 0.014), (0.026, 0.010), (0, 0.007)], "loza", 10, "#8d857a", sy=1.35); o.esfera(0.018, "comida_brillo", 8, 4, "#e6dcc8", sz=0.35, sy=1.3, z=0.010)
            elif i % 3 == 1:                                     # camarón
                with o.en(x, y, z + 0.052, rz=math.degrees(a) + 90): o.tubo([(0.030 * math.cos(t), 0.0, 0.030 * math.sin(t)) for t in np.linspace(-0.6, 3.6, 8)], [0.004, 0.009, 0.011, 0.012, 0.011, 0.009, 0.006, 0.003], "comida_brillo", 7, "#f08a62")
            else:                                                # rodaja de limón
                with o.en(x, y, z + 0.040, rx=55, rz=math.degrees(a) - 90): o.cilindro(0.024, 0.005, "comida_brillo", 12, "#f1d13a", bisel=0.001, fondo=True)
    o.tubo([(0, 0, 0.04), (0, 0, 0.20)], 0.007, "acero_pulido", 8); o.tubo([(0, 0, 0.235), (0, 0, 0.30)], 0.006, "acero_pulido", 8)
    o.tubo([(0.026 * math.cos(a), 0, 0.322 + 0.026 * math.sin(a)) for a in np.linspace(0, 2 * PI, 16, endpoint=False)], 0.004, "acero_pulido", 6, cerrado=True)
    for s in (-1, 1):                                            # pinzas de langosta
        with o.en(s * 0.05, 0.03, 0.235, rz=s * 24, rx=-12): o.esfera(0.030, "comida_brillo", 10, 6, "#c9371f", sy=1.9, sz=0.55); o.tubo([(0.012 * s, 0.045, 0.004), (0.022 * s, 0.078, 0.004), (0.006 * s, 0.098, 0.004)], [0.011, 0.009, 0.002], "comida_brillo", 7, "#d6452a")


@cosa("caviar", "Caviar en hielo con blinis y cucharitas de nácar", "barra o mesa de la cubierta", 1900)
def caviar(o):
    o.revolucion([(0.055, 0), (0.095, 0.035), (0.105, 0.062), (0.099, 0.062), (0.088, 0.036), (0, 0.018)], "cristal", 22)
    with o.en(0, 0, 0.026): o.revolucion([(0.085, 0), (0.092, 0.024), (0.045, 0.034), (0, 0.034)], "comida", 16, "#e9f3f5")
    with o.en(0, 0, 0.052): o.revolucion([(0.040, 0), (0.043, 0.022), (0.040, 0.022), (0.039, 0.016), (0, 0.016)], "plata", 18)
    with o.en(0, 0, 0.069): o.revolucion([(0.0385, 0), (0.028, 0.006), (0, 0.008)], "comida_brillo", 16, "#14161a")
    for i in range(6):
        a = PI + 0.35 + i * 0.49
        with o.en(0.17 * math.cos(a), 0.17 * math.sin(a), 0): o.cilindro(0.024, 0.008, "comida", 12, "#d9a35c", bisel=0.002); o.esfera(0.012, "comida_brillo", 8, 4, "#f7f3ea", sz=0.5, z=0.010); o.esfera(0.006, "comida_brillo", 7, 4, "#14161a", sz=0.7, z=0.016)
    for x in (0.15, 0.175):
        with o.en(x, 0.02, 0.003): o.tubo([(0, -0.05, 0), (0, 0.035, 0.001)], 0.0022, "brillo", 6, "#f1e6da"); o.esfera(0.010, "brillo", 8, 4, "#f1e6da", sy=1.4, sz=0.25)


@cosa("propulsor", "Propulsor submarino para dos manos", "club de playa del yate, en su cuna", 1500)
def propulsor(o):
    for s in (-1, 1):                                            # cuna de teca
        with o.en(0, s * 0.22, 0): o.caja(0.42, 0.05, 0.12, "madera_obj", "#a9713f", r=0.008)
    with o.en(0, -0.50, 0.24, rx=-90):
        o.revolucion([(0.02, 0), (0.11, 0.03), (0.155, 0.16), (0.165, 0.42), (0.14, 0.72), (0.085, 0.93), (0, 1.0)], "brillo", 22, "#f3f1ea", sy=0.72)
        o.revolucion([(0.1665, 0.36), (0.1665, 0.47)], "brillo", 22, "#1f9aa0", sy=0.72); o.revolucion([(0.10, 0.045), (0.02, 0.10)], "mate", 16, "#15171a", sy=0.72)
    for s in (-1, 1):
        with o.en(s * 0.13, -0.10, 0.27): o.caja(0.22, 0.34, 0.03, "brillo", NOCHE, r=0.012)
        o.tubo(curva([(s * 0.22, -0.26, 0.30), (s * 0.27, -0.28, 0.36), (s * 0.27, -0.10, 0.38), (s * 0.22, -0.02, 0.31)], 4), 0.014, "mate", 7, "#15171a")
    with o.en(0, 0.03, 0.352, rx=14): o.caja(0.10, 0.07, 0.012, "satinado", "#15171a", r=0.004)


@cosa("extintor", "Extintor con su soporte", "pasillo y zona de tripulación", 700)
def extintor(o):
    with o.en(0, 0.085, 0): o.revolucion([(0.05, 0), (0.062, 0.008), (0.064, 0.32), (0.045, 0.375), (0.020, 0.39), (0.020, 0.41)], "brillo", 18, "#b3201a"); o.revolucion([(0.0645, 0.10), (0.0645, 0.12)], "acero_pulido", 18)
    with o.en(0, 0.1505, 0.215, rx=90, rz=180): o.lamina(0.075, 0.10, IMP, uv=ATLAS.uv("extintor"))
    with o.en(0, 0.085, 0.405): o.caja(0.03, 0.05, 0.035, "satinado", "#1a1a1c", r=0.004); o.tubo([(0, 0.02, 0.045), (0, 0.10, 0.060)], 0.007, "acero_pulido", 6); o.tubo(curva([(0.012, 0, 0.02), (0.075, 0.01, -0.02), (0.078, 0.02, -0.20), (0.070, 0.02, -0.30)], 4), 0.009, "mate", 6, "#1a1a1c")
    o.caja(0.10, 0.012, 0.30, "acero_cepillado", r=0.003)
