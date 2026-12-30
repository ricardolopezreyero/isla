# RLR · Isla La Encantada — Ricardo López Reyero
# Familia VILLA, segunda parte: la cocina de verdad (aparatos, despensa, fruta, trapos, hierbas), el bar de casa,
# la mesa vestida y lo que usa el mayordomo. La batería de cocina profesional y la vajilla se reúsan de «mesa».
import math

from lib import PI, arco, circulo, curva, mezcla, rect_redondo
from familias.mesa import ATLAS as ATLAS_MESA
from familias.mesa import _asa, _cuenco, _liquido, _llama, _plato, _vaso, _vela
from familias.villa import ATLAS, IMP, _cosa, _cuerpo, _de_pie, _hoja, _impresa, _libro, _maceta

_RLR = "Ricardo López Reyero"
coc = _cosa("cocina de villa")


@coc("llave_cocina", "Llave de cocina de cuello alto", "tarja de la cocina", 270, (0.052, 0.24, 0.42))
def llave_cocina(o):                                            # sin manija: se abre con dos palanquitas (web/mundo/js/edificios/capa_agua.js)
    o.cilindro(0.026, 0.05, "laton", 10, bisel=0.004)
    o.tubo(curva([(0, 0, 0.04), (0, 0, 0.3), (0, 0.03, 0.39), (0, 0.1, 0.42), (0, 0.17, 0.39), (0, 0.2, 0.3), (0, 0.2, 0.25)], 2), 0.0115, "laton", 7)


@coc("jabon_platos", "Dosificador de jabón y cepillo de cerdas", "junto a la tarja", 340)
def jabon_platos(o):
    _cuerpo(o, [(0.032, 0), (0.035, 0.004), (0.035, 0.11), (0.014, 0.125), (0.014, 0.14)], "vidrio_color", 10, "botella_ambar")
    o.tubo([(0, 0, 0.138), (0, 0, 0.17), (0, 0.035, 0.172), (0, 0.045, 0.162)], 0.005, "laton", 5)
    with o.en(0.1, 0, 0):
        _cuenco(o, 0.09, 0.022, "loza", 10, "#e8e2d4")
        with o.en(0, 0, 0.012):
            o.cilindro(0.026, 0.024, "mate", 10, "#e6d8b4"); 
            with o.en(0, 0, 0.022):
                _cuerpo(o, [(0.029, 0), (0.029, 0.014), (0.012, 0.026), (0.011, 0.055), (0, 0.06)], "madera_obj", 10, "olivo")


@coc("escurridor", "Escurridor de latón con platos y copas", "a un lado de la tarja", 1040, (0.44, 0.3, 0.27))
def escurridor(o):
    for z in (0.02, 0.1):
        o.tubo([(x, y, z) for x, y in rect_redondo(0.44, 0.3, 0.03, 2)], 0.004, "laton", 4, cerrado=True)
    for i in range(7):
        with o.en(-0.18 + i * 0.06, 0, 0):
            o.tubo([(0, -0.148, 0.1), (0, -0.14, 0.022), (0, 0.14, 0.022), (0, 0.148, 0.1)], 0.0025, "laton", 3)
    for i in range(4):
        with o.en(-0.15 + i * 0.06, 0.0, 0.026, ry=80):
            with o.en(-0.125, 0, 0):
                _plato(o, 0.24, 0.018, mat="loza", seg=14, color_="#e4ddcd" if i % 2 else "#8aa6a0")
    for i in range(2):
        with o.en(0.14, -0.06 + i * 0.12, 0.13, rx=180):
            _vaso(o, 0.1, 0.075, 0.06)


@coc("cafetera_casa", "Cafetera de espresso para casa", "estación de café de la cocina", 560, (0.3, 0.36, 0.38))
def cafetera_casa(o):
    o.caja(0.28, 0.34, 0.07, "acero_cepillado", r=0.008)
    with o.en(0, -0.09, 0.06):
        o.caja(0.28, 0.16, 0.3, "satinado", "#e8e2d4", r=0.014)
    with o.en(0, 0.02, 0.27):
        o.caja(0.28, 0.3, 0.1, "satinado", "#e8e2d4", r=0.014)
    with o.en(0, 0.06, 0.07):
        o.caja(0.24, 0.17, 0.006, "hierro")
    with o.en(0, 0.07, 0.225):
        o.cilindro(0.036, 0.05, "acero_pulido", 12)
        o.tubo([(0, 0.03, 0.012), (0, 0.15, 0.004)], 0.012, "madera_obj", 6, "nogal")
    o.tubo([(0.11, 0.1, 0.28), (0.12, 0.13, 0.2), (0.115, 0.14, 0.12)], 0.004, "acero_pulido", 5)
    for x in (-0.09, -0.05):
        with o.en(x, 0.171, 0.32, rx=-90):
            o.cilindro(0.013, 0.012, "laton", 8)
    with o.en(0.06, 0.171, 0.32, rx=-90):
        o.cilindro(0.026, 0.006, "laton", 12); 
        with o.en(0, 0, 0.0062):
            o.cilindro(0.021, 0.0006, "satinado", 12, "#f4eedd")
    for i in range(3):
        with o.en(-0.08 + i * 0.08, -0.04, 0.37):
            _vaso(o, 0.05, 0.062, 0.04, 8, mat="loza", color_="#c4643f" if i == 1 else "#e4ddcd")


@coc("tostador", "Tostador de dos rebanadas con pan", "barra de la cocina", 260, (0.3, 0.18, 0.24))
def tostador(o):
    with o.en(0, 0, 0.012):
        o.extrusion(rect_redondo(0.29, 0.17, 0.05, 4), 0.165, "satinado", "#8aa6a0", bisel=0.02)
    o.caja(0.24, 0.13, 0.012, "satinado", "negro")
    for y in (-0.032, 0.032):
        with o.en(0, y, 0.1775):
            o.caja(0.16, 0.026, 0.001, "satinado", "#1c1c1e")
        with o.en(0, y, 0.15):
            o.extrusion([(x, z) for x, z in rect_redondo(0.115, 0.016, 0.003, 1)], 0.075, "comida", "#c98a48")
    with o.en(0.15, 0, 0.1):
        o.caja(0.02, 0.04, 0.012, "satinado", "#1c1c1e", r=0.003)


@coc("tetera_estufa", "Tetera de cobre para la estufa", "parrilla de la cocina", 420, (0.26, 0.19, 0.25))
def tetera_estufa(o):
    _cuerpo(o, [(0.085, 0), (0.095, 0.01), (0.093, 0.07), (0.06, 0.13), (0.04, 0.14), (0.012, 0.15), (0.014, 0.165), (0, 0.172)], "cobre", 14)
    o.tubo(curva([(0.075, 0, 0.05), (0.12, 0, 0.09), (0.145, 0, 0.14)], 2), [0.018, 0.015, 0.012, 0.011, 0.01], "cobre", 6)
    o.tubo(curva([(-0.07, 0, 0.12), (-0.075, 0, 0.21), (0, 0, 0.245), (0.06, 0, 0.21), (0.055, 0, 0.13)], 2), 0.007, "madera_obj", 5, "ebano")


@coc("batidora_pedestal", "Batidora de pedestal", "barra de la cocina", 500, (0.23, 0.37, 0.36))
def batidora_pedestal(o):
    c = "#c4643f"
    o.extrusion(rect_redondo(0.2, 0.34, 0.08, 4), 0.035, "brillo", c, bisel=0.008)
    with o.en(0, -0.11, 0.03):
        o.extrusion(rect_redondo(0.1, 0.1, 0.03, 3), 0.21, "brillo", c)
    with o.en(0, 0.02, 0.29, rx=0):
        o.rejilla(lambda u, v: ((0.058 * math.sin(PI * min(1, 0.12 + v * 0.88)) ** 0.6 + 0.002) * math.cos(2 * PI * u), -0.18 + 0.34 * v, (0.058 * math.sin(PI * min(1, 0.12 + v * 0.88)) ** 0.6 + 0.002) * math.sin(2 * PI * u)), 12, 8, "brillo", c, voltea=True)
    with o.en(0, 0.06, 0.035):
        _cuerpo(o, [(0.05, 0), (0.09, 0.05), (0.11, 0.17), (0.106, 0.17), (0.086, 0.052), (0, 0.01)], "acero_pulido", 14)
        o.cilindro(0.012, 0.22, "acero_pulido", 6)


@coc("bloque_madera_cuchillos", "Bloque de madera con seis cuchillos", "barra de la cocina, junto a la tabla", 330)
def bloque_madera_cuchillos(o):
    with o.en(0, 0, 0.026, rx=22):
        o.caja(0.12, 0.13, 0.2, "madera_obj", "nogal", r=0.006)
        for i in range(6):
            with o.en(-0.035 + (i % 3) * 0.035, -0.03 + (i // 3) * 0.055, 0.2):
                o.caja(0.018, 0.026, 0.09 + 0.015 * (i % 2), "satinado", "#1c1c1e", r=0.004)
    o.caja(0.12, 0.16, 0.014, "madera_obj", "nogal")


@coc("tabla_quesos", "Tabla de quesos, uvas y miel", "isla de la cocina y mesa de centro", 870, (0.48, 0.26, 0.068))
def tabla_quesos(o):
    o.extrusion(rect_redondo(0.48, 0.26, 0.05, 3), 0.018, "madera_obj", "olivo", bisel=0.003)
    with o.en(-0.13, 0.03, 0.018):
        o.revolucion([(0.06, 0), (0.062, 0.03), (0.055, 0.036), (0, 0.036)], "comida", 12, "#f0ead8", arco_=(40, 360))
        o.revolucion([(0.0, 0.002), (0.06, 0.002), (0.06, 0.034), (0, 0.034)], "comida", 1, "#f6e6b0", arco_=(39, 41))
    with o.en(0.02, 0.05, 0.018, rz=20):
        o.extrusion([(0, -0.03), (0.1, 0), (0, 0.045)], 0.05, "comida", "#e8b84a")
    for i in range(5):
        with o.en(-0.03 + i * 0.018, -0.07, 0.018, rz=80, ry=24):
            o.caja(0.035, 0.05, 0.003, "comida", "#efd9a4")
    for i in range(14):
        a, r = i * 2.4, 0.036 * math.sqrt(i / 14)
        with o.en(0.15 + r * math.cos(a), 0.02 + 1.3 * r * math.sin(a), 0.018 + 0.016 * (i < 5)):
            o.esfera(0.0105, "comida_brillo", 6, 4, "#5a2440" if i % 4 else "#7a3458")
    with o.en(0.17, -0.075, 0.018):
        _vaso(o, 0.045, 0.05, 0.04, 8, 0.006, "#d9921e", 0.7)
    with o.en(-0.13, -0.085, 0.02, rz=95):
        o.barrido([(-0.06, 0.004, 0.006, 0.006), (0, 0.004, 0.006, 0.006), (0.01, 0.003, 0.011, 0.002), (0.07, 0.003, 0.012, 0.0015)], "acero_pulido")


@coc("tabla_pan", "Tabla con hogaza rebanada", "isla de la cocina", 420, (0.42, 0.24, 0.13))
def tabla_pan(o):
    o.extrusion(rect_redondo(0.42, 0.24, 0.03, 3), 0.02, "madera_obj", "teca", bisel=0.003)
    with o.en(-0.05, 0.01, 0.02, rz=8):
        o.esfera(0.1, "comida", 14, 7, lambda P: [tuple(mezcla("#b06a30", "#e6b878", 0.5 + 0.5 * math.sin(p[0] * 90))) for p in P], sx=1.05, sy=0.72, sz=0.52)
    for i in range(3):
        with o.en(0.09 + i * 0.022, 0.0, 0.022, ry=68):
            o.extrusion([(x * 0.9 - 0.045, y) for x, y in circulo(0.05, 10, 1.35)], 0.011, "comida", "#f0dfb8")
    with o.en(0.02, -0.1, 0.02, rz=88):
        o.pon("cuchillo_chef", 0, 0, 0, s=0.9)


@coc("frutero_tropical", "Frutero de barro con fruta de la isla", "isla de la cocina y comedor", 1200, (0.38, 0.38, 0.3))
def frutero_tropical(o):
    _cuenco(o, 0.38, 0.1, "loza", 18, "#c9b89a", grosor=0.008)
    with o.en(-0.05, 0.05, 0.05, rx=-12, ry=-10):                                    # piña
        _cuerpo(o, [(0.03, 0), (0.05, 0.03), (0.053, 0.08), (0.04, 0.13), (0.02, 0.145)], "comida", 10, ["#b8741e", "#d99a2a", "#c98a24", "#d9a63a", "#b8741e"], 0)
        for i in range(12):
            with o.en(0, 0, 0.13, rz=i * 137.5):
                _hoja(o, 0.12 - 0.004 * i, 0.022, 40, "#4a7a3a" if i % 2 else "#6a9a4a", a0=52 + 3 * i, n=2)
    for i, (x, y, z, r, c, sz) in enumerate(((0.08, 0.06, 0.05, 0.048, "#e0662a", 1.15), (0.1, -0.05, 0.05, 0.045, "#d9a02a", 1.15), (0.0, -0.09, 0.05, 0.042, "#c8402a", 1.0), (-0.09, -0.06, 0.05, 0.043, "#8aa63a", 1.0), (0.02, -0.01, 0.075, 0.042, "#ee8a1c", 1.0))):
        with o.en(x, y, z, rz=i * 50):
            o.esfera(r, "comida", 9, 6, c, sx=1.15 if sz > 1 else 1.0, sz=0.95)
    for i in range(4):                                                               # plátanos
        with o.en(0.02 + 0.028 * i, 0.1 - 0.012 * i, 0.1, rz=-30 + 9 * i):
            o.tubo(curva([(-0.08, 0, 0.012), (-0.04, 0, -0.008), (0.03, 0, -0.006), (0.085, 0, 0.022)], 2), [0.005, 0.014, 0.017, 0.018, 0.016, 0.01, 0.004], "comida", 6, "#e8c23a")


@coc("canasta_huevos", "Canasta de huevos de rancho", "barra de la cocina", 630)
def canasta_huevos(o):
    _cuerpo(o, [(0.07, 0), (0.1, 0.03), (0.11, 0.075), (0.116, 0.08), (0.104, 0.078), (0.09, 0.03), (0, 0.025)], "mimbre", 14, "#c09a62")
    for i in range(8):
        a = i * 0.785 if i else 0
        with o.en(0.058 * math.cos(a) * (i > 0), 0.058 * math.sin(a) * (i > 0), 0.03):
            o.esfera(0.022, "comida", 7, 5, ("#e9cfae", "#f1e6d2", "#d9b48a")[i % 3], sz=1.25)


@coc("hierbas_maceta", "Tres hierbas en macetitas: albahaca, romero y hierbabuena", "junto a la ventana o a la tarja", 830, (0.44, 0.15, 0.24))
def hierbas_maceta(o):
    o.caja(0.44, 0.13, 0.012, "madera_obj", "teca", r=0.003)
    for i, (c, largo, ancho, n, a0) in enumerate((("#4f9a42", 0.07, 0.045, 14, 40), ("#5a7a5a", 0.13, 0.008, 18, 74), ("#3f8a4a", 0.055, 0.032, 14, 30))):
        with o.en(-0.14 + i * 0.14, 0, 0.012):
            _maceta(o, 0.055, 0.09, ("barro", "#e4ddcd", "barro")[i], seg=10)
            for k in range(n):
                with o.en(0.02 * math.cos(k * 2.4), 0.02 * math.sin(k * 2.4), 0.085 + (0.05 * (k % 3) if i != 1 else 0), rz=k * 137.5):
                    _hoja(o, largo, ancho, 45 if i != 1 else 15, c, a0=a0 - 6 * (k % 3), n=2)


@coc("utensilios_jarra", "Jarra con cucharas y espátulas de madera", "junto a la parrilla", 420)
def utensilios_jarra(o):
    _cuerpo(o, [(0.055, 0), (0.06, 0.006), (0.062, 0.15), (0.066, 0.16), (0.056, 0.16), (0.054, 0.02), (0, 0.02)], "loza", 12, "#e4ddcd")
    for i in range(6):
        with o.en(0.02 * math.cos(i * 1.05), 0.02 * math.sin(i * 1.05), 0.03, rz=i * 60, rx=-9):
            o.tubo([(0, 0, 0), (0, 0, 0.2)], 0.0055, "madera_obj", 4, ("olivo", "teca", "nogal")[i % 3], tapas=False)
            with o.en(0, 0, 0.2, rx=90):
                o.barrido([(-0.005, 0, 0.007, 0.007), (0.03, 0, 0.026, 0.007), (0.07, 0, 0.024 if i % 2 else 0.018, 0.005), (0.085, 0, 0.012, 0.004)], "madera_obj", color_=("olivo", "teca", "nogal")[i % 3])


@coc("papel_cocina", "Portarrollo de latón con papel", "barra de la cocina", 200, (0.15, 0.15, 0.32))
def papel_cocina(o):
    o.cilindro(0.075, 0.012, "laton", 14, bisel=0.003)
    with o.en(0, 0, 0.013):
        o.cilindro(0.058, 0.23, "papel", 14, "#f6f3ec")
        o.cilindro(0.008, 0.29, "laton", 6)
    with o.en(0, 0, 0.3):
        o.esfera(0.012, "laton", 8, 5)


@coc("trapo_colgado", "Trapo de lino colgado de la jaladera", "jaladera del horno o de la tarja", 200)
def trapo_colgado(o):
    with o.en(0, 0, 0.42):
        o.colgada(0.24, 0.4, "textil", lambda P: [tuple(mezcla("#f1ebdd", "#2f7f8a", 1.0 if abs((p[0] * 22) % 1 - 0.5) < 0.12 else 0.0)) for p in P], pliegues=2, fondo=0.006, sep=0.024, atras=0.3)


@coc("guantes_horno", "Guante y agarradera de horno", "gancho junto al horno", 220)
def guantes_horno(o):
    with o.en(0, 0, 0.0):
        o.extrusion([(-0.06, 0), (0.06, 0), (0.07, 0.14), (0.06, 0.24), (0.0, 0.29), (-0.06, 0.24), (-0.068, 0.17), (-0.1, 0.2), (-0.125, 0.18), (-0.1, 0.12), (-0.066, 0.08)], 0.022, "textil", "#b5643c", bisel=0.006)
    with o.en(0, 0.02, 0.023):
        o.lamina(0.122, 0.05, "textil", "#efe6d2")


@coc("molinos_sal_pimienta", "Molinos de sal y de pimienta", "isla y mesa", 360, (0.14, 0.06, 0.21))
def molinos_sal_pimienta(o):
    for x, c in ((-0.04, "olivo"), (0.04, "ebano")):
        with o.en(x, 0, 0):
            _cuerpo(o, [(0.028, 0), (0.028, 0.02), (0.019, 0.06), (0.024, 0.1), (0.016, 0.135), (0.025, 0.155), (0.022, 0.185), (0.006, 0.195), (0.007, 0.206), (0, 0.21)], "madera_obj", 10, c)


@coc("aceites", "Aceite de oliva y vinagre en charola", "junto a la parrilla", 420)
def aceites(o):
    o.extrusion(rect_redondo(0.2, 0.1, 0.02), 0.008, "piedra_obj", "#e6e0d2")
    for x, et, vid in ((-0.045, "aceite", "botella_verde"), (0.045, "salsa", "#5a1c12")):
        with o.en(x, 0, 0.008):
            _cuerpo(o, [(0.032, 0), (0.034, 0.004), (0.034, 0.16), (0.012, 0.2), (0.011, 0.25)], "vidrio_color", 10, vid)
            o.revolucion([(0.0346, 0.03), (0.0346, 0.13)], ATLAS_MESA.material, 5, arco_=(30, 150), uv=ATLAS_MESA.uv("et_" + et))
            o.tubo([(0, 0, 0.245), (0, 0, 0.265), (0, 0.02, 0.285)], 0.004, "acero_pulido", 5)


@coc("frascos_despensa", "Frascos de despensa con tapa de madera", "repisa de la cocina: pasta, arroz, café y frijol", 580, (0.46, 0.093, 0.25))
def frascos_despensa(o):
    for i, (h, c, n) in enumerate(((0.23, "#e8c878", 0.9), (0.18, "#f4efe0", 0.75), (0.2, "#3a2416", 0.8), (0.15, "#5a2a24", 0.7))):
        with o.en(-0.17 + i * 0.113, 0, 0):
            _cuerpo(o, [(0.046, 0), (0.049, 0.004), (0.049, h - 0.02), (0.044, h - 0.012)], "cristal", 10)
            _cuerpo(o, [(0.046, 0.005), (0.046, (h - 0.02) * n), (0, (h - 0.02) * n + 0.004)], "comida", 10, c)
            with o.en(0, 0, h - 0.014):
                o.cilindro(0.046, 0.022, "madera_obj", 10, "olivo", bisel=0.004)


@coc("especias_villa", "Hilera de especias en frasquitos", "repisa de la cocina", 700, (0.42, 0.048, 0.1))
def especias_villa(o):
    for i, c in enumerate(("#b8401e", "#d9a02a", "#7a4a1e", "#5f7a3a", "#e8dcb8", "#3a2416", "#c4643f")):
        with o.en(-0.18 + i * 0.06, 0, 0):
            _cuerpo(o, [(0.022, 0), (0.024, 0.003), (0.024, 0.075), (0.02, 0.08)], "cristal", 8)
            _cuerpo(o, [(0.0225, 0.003), (0.0225, 0.055), (0, 0.057)], "comida", 8, c)
            with o.en(0, 0, 0.079):
                o.cilindro(0.023, 0.018, "laton", 8)


@coc("platos_gres", "Pila de platos de gres en dos tonos", "repisa de la cocina", 890, (0.27, 0.27, 0.14))
def platos_gres(o):
    for i in range(8):
        with o.en(0, 0, i * 0.0155):
            _plato(o, 0.27 if i < 5 else 0.21, 0.022, mat="loza", seg=12, color_=("#e4ddcd", "#d4c9b2", "#8aa6a0")[i % 3 if i < 5 else 2])


@coc("tazones_gres", "Tazones de gres apilados", "repisa de la cocina", 820, (0.33, 0.16, 0.14))
def tazones_gres(o):
    for k, x in enumerate((-0.085, 0.085)):
        for i in range(3):
            with o.en(x, 0, i * 0.034):
                _cuenco(o, 0.155, 0.07, "loza", 12, ("#e4ddcd", "#c4643f", "#8aa6a0")[(i + k) % 3])


@coc("tazas_ganchos", "Tazas colgadas de ganchos", "bajo la repisa de la cocina", 870, None)
def tazas_ganchos(o):
    for i in range(5):
        with o.en(-0.24 + i * 0.12, 0, 0.0, rz=78):
            _vaso(o, 0.085, 0.085, 0.07, 9, 0.006, mat="loza", color_=("#e4ddcd", "#8aa6a0", "#c4643f", "#24424e", "#d9c4a0")[i])
            _asa(o, 0.041, 0.018, 0.07, "loza", 0.028, 0.0045, ("#e4ddcd", "#8aa6a0", "#c4643f", "#24424e", "#d9c4a0")[i])
            with o.en(0.06, 0, 0.066):
                o.tubo([(0, 0, 0), (0.008, 0, 0.012), (0, 0, 0.03), (0, 0, 0.05)], 0.002, "laton", 3)


@coc("vasos_villa", "Vasos y copas de diario en repisa", "repisa de la cocina", 700, (0.5, 0.2, 0.16))
def vasos_villa(o):
    for i in range(10):
        with o.en(-0.2 + (i % 5) * 0.1, -0.05 + (i // 5) * 0.1, 0):
            _vaso(o, 0.15 if i < 5 else 0.095, 0.078, 0.064, 8, mat="vidrio_color" if i >= 5 else "cristal", color_="#a9cfc8" if i % 2 else "#d9e6e0")


@coc("recetario", "Recetario abierto en su atril", "isla de la cocina", 200, (0.42, 0.2, 0.3))
def recetario(o):
    o.caja(0.32, 0.18, 0.014, "madera_obj", "nogal", r=0.003)
    with o.en(0, 0.04, 0.012, rx=22):
        o.caja(0.34, 0.012, 0.26, "madera_obj", "nogal")
        with o.en(0, 0.02, 0.012):
            o.caja(0.41, 0.016, 0.27, "papel", "#efe6d2")
        _de_pie(o, 0.42, 0.275, "receta", 0.0295, 0.01)
    with o.en(0, 0.085, 0.012):
        o.caja(0.34, 0.012, 0.022, "madera_obj", "nogal")


@coc("bascula_cocina", "Báscula de latón con charola", "barra de la cocina", 460)
def bascula_cocina(o):
    o.extrusion(rect_redondo(0.2, 0.2, 0.03), 0.02, "satinado", "#8aa6a0", bisel=0.004)
    with o.en(0, 0, 0.018):
        o.extrusion(rect_redondo(0.13, 0.1, 0.02), 0.13, "satinado", "#8aa6a0", bisel=0.006)
    with o.en(0, 0.051, 0.085, rx=-90):
        o.cilindro(0.046, 0.004, "laton", 14)
        with o.en(0, 0, 0.0042):
            o.extrusion(circulo(0.04, 14), 0.0004, IMP, uv=ATLAS.uv("reloj"))
    with o.en(0, 0, 0.15):
        o.cilindro(0.02, 0.02, "laton", 8)
        with o.en(0, 0, 0.018):
            _cuenco(o, 0.25, 0.05, "laton", 16)


@coc("cacerola_esmaltada", "Cacerola de hierro esmaltado", "parrilla o isla", 420, (0.35, 0.27, 0.17))
def cacerola_esmaltada(o):
    c = "#2f6f78"
    _cuerpo(o, [(0.115, 0), (0.13, 0.012), (0.133, 0.11), (0.136, 0.115), (0.12, 0.135), (0.04, 0.15), (0.012, 0.152), (0.012, 0.16), (0.022, 0.166), (0, 0.172)], "brillo", 18, [c, c, c, "#1d4a52", c, c, c, "oro", "oro", "oro"])
    for s in (-1, 1):
        o.tubo([(s * 0.128, -0.05, 0.095), (s * 0.168, -0.035, 0.1), (s * 0.168, 0.035, 0.1), (s * 0.128, 0.05, 0.095)], 0.0085, "brillo", 5, c)


@coc("galletas_horno", "Charola de galletas recién horneadas", "isla de la cocina por la tarde", 810, (0.4, 0.28, 0.023))
def galletas_horno(o):
    o.extrusion(rect_redondo(0.4, 0.28, 0.02), 0.005, "acero_cepillado")
    o.tubo([(x, y, 0.012) for x, y in rect_redondo(0.395, 0.275, 0.02, 2)], 0.005, "acero_cepillado", 4, cerrado=True)
    with o.en(0, 0, 0.0055):
        o.lamina(0.36, 0.24, "papel", "#efe4c8")
    for i in range(12):
        with o.en(-0.135 + (i % 4) * 0.09, -0.08 + (i // 4) * 0.08, 0.006, rz=i * 40):
            _cuerpo(o, [(0.03, 0), (0.034, 0.005), (0.022, 0.013), (0, 0.015)], "comida", 9, ["#a8662a", "#c98a48", "#d9a060", "#dba864"])
            for k in range(4):
                with o.en(0.015 * math.cos(k * 1.7), 0.015 * math.sin(k * 1.7), 0.0146, rz=k * 30):
                    o.lamina(0.007, 0.006, "comida_brillo", "chocolate")


@coc("jarra_limonada", "Jarra de agua fresca con cítricos", "isla, terraza y bar de alberca", 480)
def jarra_limonada(o):
    _cuerpo(o, [(0.052, 0), (0.056, 0.005), (0.068, 0.1), (0.056, 0.19), (0.062, 0.23)], "cristal", 12)
    _cuerpo(o, [(0.053, 0.007), (0.065, 0.1), (0.057, 0.17), (0, 0.17)], "liquido", 12, "#d9e08a")
    _asa(o, 0.058, 0.05, 0.2, "cristal", 0.05, 0.007)
    for i in range(4):
        with o.en(0.02 * math.cos(i * 1.6), 0.02 * math.sin(i * 1.6), 0.168, rx=20, rz=i * 90):
            _cuerpo(o, [(0, 0), (0.026, 0), (0.026, 0.004), (0, 0.004)], "comida_brillo", 8, ["#dfe8a8", "#e8c23a", "#e8c23a", "#f0e6a0"])


@coc("mandil_colgado", "Mandil de lino colgado", "gancho de la cocina o del asador", 260)
def mandil_colgado(o):
    with o.en(0, 0, 1.0):
        o.rejilla(lambda u, v: ((u - 0.5) * (0.24 + 0.36 * min(1, max(0, (v - 0.24) / 0.1))), 0.015 + 0.012 * math.sin(u * 4 * PI) * v, -0.12 - 0.86 * v), 12, 8, "textil", "#8a8f80")
        for s in (-1, 1):
            o.tubo([(s * 0.11, 0.015, -0.12), (s * 0.05, 0.01, -0.02), (0, 0.005, 0.0)], 0.005, "cuero", 4, "#7a4a2a")
        with o.en(0, 0.03, -0.66, rx=90):
            o.lamina(0.26, 0.17, "textil", "#7a8070")


# ── Bar de casa ─────────────────────────────────────────────────────────────────────────────────────────────
bar = _cosa("bar de villa")


@bar("licorera", "Licorera de cristal tallado", "barra y vitrina", 260, (0.1, 0.1, 0.25))
def licorera(o):
    _cuerpo(o, [(0.045, 0), (0.05, 0.006), (0.05, 0.13), (0.022, 0.155), (0.016, 0.175), (0.022, 0.19)], "cristal", 8, suave=20)
    _cuerpo(o, [(0.045, 0.01), (0.046, 0.095), (0, 0.095)], "liquido", 8, "whisky")
    with o.en(0, 0, 0.188):
        _cuerpo(o, [(0.012, 0), (0.024, 0.018), (0.02, 0.045), (0, 0.06)], "cristal", 6, suave=20)


@bar("charola_espejo", "Charola de espejo con filo de latón", "barra: junta licoreras y vasos", 100, (0.46, 0.3, 0.03))
def charola_espejo(o):
    o.caja(0.46, 0.3, 0.008, "laton")
    with o.en(0, 0, 0.0084):
        o.lamina(0.44, 0.28, "espejo")
    o.tubo([(x, y, 0.024) for x, y in rect_redondo(0.46, 0.3, 0.01, 1)], 0.003, "laton", 4, cerrado=True)


@bar("sifon", "Sifón de agua mineral", "barra", 220)
def sifon(o):
    _cuerpo(o, [(0.045, 0), (0.05, 0.01), (0.05, 0.19), (0.02, 0.24)], "vidrio_color", 10, "#8fc4c0")
    _cuerpo(o, [(0.022, 0.235), (0.024, 0.26), (0.012, 0.3), (0, 0.305)], "acero_pulido", 8)
    o.tubo([(0, 0.01, 0.28), (0, 0.05, 0.28), (0, 0.06, 0.26)], 0.006, "acero_pulido", 5); o.tubo([(0, -0.01, 0.295), (0, 0.06, 0.315)], 0.005, "acero_pulido", 4)


@bar("sacacorchos", "Sacacorchos de alas", "barra", 260)
def sacacorchos(o):
    _cuerpo(o, [(0.016, 0), (0.017, 0.03), (0.01, 0.045), (0.01, 0.09), (0.004, 0.095), (0.004, 0.13)], "acero_pulido", 8)
    for s in (-1, 1):
        o.tubo([(s * 0.01, 0, 0.085), (s * 0.032, 0, 0.06), (s * 0.036, 0, 0.012)], [0.005, 0.006, 0.008], "acero_pulido", 5)
    with o.en(0, 0, 0.13, ry=90):
        with o.en(0, 0, -0.03):
            o.cilindro(0.008, 0.06, "madera_obj", 6, "nogal", fondo=True)


@bar("humidor", "Humidor de cedro con puros", "barra, oficina y sala de lectura", 420, (0.32, 0.275, 0.24))
def humidor(o):
    o.caja(0.32, 0.22, 0.09, "madera_obj", "nogal", r=0.004)
    with o.en(0, 0, 0.0905):
        o.lamina(0.29, 0.19, "madera_obj", "#c98a5a")
    for i in range(8):
        with o.en(-0.12 + i * 0.034, 0, 0.1, rx=90):
            with o.en(0, 0, -0.075):
                o.cilindro(0.0095, 0.15, "mate", 6, "#6a3f22", fondo=True)
        with o.en(-0.12 + i * 0.034, 0.03, 0.1, rx=90):
            o.cilindro(0.0102, 0.018, "satinado", 6, "oro", tapa=False)
    with o.en(0, -0.11, 0.09, rx=16):
        o.caja(0.32, 0.03, 0.15, "madera_obj", "nogal", r=0.004)
        _de_pie(o, 0.15, 0.095, "et_puros", 0.0158, 0.02)


@bar("cenicero_piedra", "Cenicero de piedra con cortapuros", "terraza y sala de lectura", 260)
def cenicero_piedra(o):
    _cuerpo(o, [(0.075, 0), (0.08, 0.004), (0.08, 0.034), (0.07, 0.036), (0.06, 0.014), (0, 0.012)], "piedra_obj", 12, "#55585a")
    with o.en(0.12, 0.0, 0.004, rz=20):
        for s in (-1, 1):
            o.tubo([(s * 0.026 + 0.012 * math.cos(a), 0.012 * math.sin(a), 0) for a in [i * PI / 4 for i in range(8)]], 0.003, "acero_pulido", 4, cerrado=True)
        o.caja(0.03, 0.022, 0.004, "acero_pulido")


@bar("libro_cocteles", "Recetario de coctelería", "barra", 60, (0.17, 0.23, 0.026))
def libro_cocteles(o):
    _libro(o, 0.17, 0.23, 0.025, "#24424e", celda="portada_cocina")


@bar("espejo_copas", "Copas colgadas boca abajo de su riel", "techo de la vitrina o sobre la barra", 940, None)
def espejo_copas(o):
    for x in (-0.18, -0.06, 0.06, 0.18):
        with o.en(x, 0, 0.23):
            o.caja(0.05, 0.3, 0.01, "laton")
        for y in (-0.08, 0.06):
            with o.en(x, y, 0.23, rx=180):
                o.pon("copa_tinto" if y > 0 else "copa_blanco", 0, 0, 0, ligero=True)


@bar("carrito_bar", "Carrito de bar de latón con dos repisas", "sala de lectura y azotea", 620, (0.8, 0.46, 0.84))
def carrito_bar(o):
    for z in (0.22, 0.72):
        with o.en(0, 0, z):
            o.extrusion(rect_redondo(0.72, 0.42, 0.04), 0.012, "madera_obj", "nogal")
            o.tubo([(x, y, 0.04) for x, y in rect_redondo(0.73, 0.43, 0.04, 2)], 0.005, "laton", 4, cerrado=True)
    for sx in (-1, 1):
        for sy in (-1, 1):
            o.tubo([(sx * 0.35, sy * 0.205, 0.05), (sx * 0.35, sy * 0.205, 0.8)], 0.009, "laton", 5)
            with o.en(sx * 0.35 , sy * 0.205 - 0.01, 0.045, rx=-90):
                o.cilindro(0.045, 0.02, "satinado", 10, "#1c1c1e", fondo=True)
        o.tubo([(sx * 0.35, -0.205, 0.8), (sx * 0.4, -0.17, 0.82), (sx * 0.4, 0.17, 0.82), (sx * 0.35, 0.205, 0.8)], 0.009, "laton", 5)


# ── Mesa vestida ────────────────────────────────────────────────────────────────────────────────────────────
mes = _cosa("mesa de villa")


@mes("centro_flores_bajo", "Centro de flores bajo y largo", "al centro de mesas largas", 850, (0.6, 0.31, 0.18))
def centro_flores_bajo(o):
    o.extrusion([(x, y) for x, y in rect_redondo(0.46, 0.09, 0.04, 3)], 0.05, "loza", "#d9cfbb", bisel=0.004)
    for i in range(16):
        x = -0.21 + (i % 8) * 0.06
        with o.en(x, 0.02 * (1 if i % 2 else -1), 0.045, rz=i * 137.5):
            _hoja(o, 0.13 + 0.02 * (i % 3), 0.045, 70, ("#4a7a44", "#6a9a58", "#345f34")[i % 3], a0=45 - 8 * (i % 3), n=2)
    for i in range(11):
        with o.en(-0.2 + i * 0.04, 0.032 * math.sin(i * 2.2), 0.085 + 0.025 * (i % 3), rx=22 * math.sin(i * 2.2)):
            _cuerpo(o, [(0.0, 0), (0.028, 0.012), (0.034, 0.03), (0.02, 0.036), (0.012, 0.028), (0, 0.032)], "mate", 7, (["#f3dccb"] * 3 + ["#e9b79c"] * 3, ["#f7f1e6"] * 3 + ["#efe0c0"] * 3, ["#d9714c"] * 3 + ["#b8502e"] * 3)[i % 3], 30)


@mes("candelabro_triple", "Candelabro de tres brazos", "mesas largas, piano y chimenea", 740, (0.34, 0.1, 0.42))
def candelabro_triple(o):
    _cuerpo(o, [(0.05, 0), (0.05, 0.006), (0.014, 0.016), (0.008, 0.05), (0.013, 0.09), (0.007, 0.12), (0.007, 0.2)], "laton", 10)
    for s in (-1, 1):
        o.tubo(curva([(0, 0, 0.11), (s * 0.07, 0, 0.1), (s * 0.14, 0, 0.13), (s * 0.15, 0, 0.19)], 2), 0.0055, "laton", 5)
    for x in (-0.15, 0, 0.15):
        with o.en(x, 0, 0.19 if x else 0.2):
            _cuerpo(o, [(0.006, 0), (0.02, 0.006), (0.013, 0.012), (0.012, 0.02)], "laton", 8)
            with o.en(0, 0, 0.012):
                _vela(o, 0.0105, 0.18, "#f6f1e2")


@mes("menu_atril", "Menú de la noche impreso", "a la cabecera de la mesa", 60, (0.12, 0.05, 0.18))
def menu_atril(o):
    o.caja(0.12, 0.045, 0.012, "madera_obj", "olivo", r=0.002)
    _de_pie(o, 0.115, 0.168, "menu_villa", 0, 0.01, 8)


@mes("tarjeta_lugar", "Tarjeta con el lugar de cada invitado", "arriba del plato en la mesa de gala", 20, (0.075, 0.04, 0.045))
def tarjeta_lugar(o):
    for s in (0, 180):
        with o.en(0, 0, 0, rz=s):
            _de_pie(o, 0.075, 0.048, "lugar", 0.019, 0.0, 22)


@mes("mantel_largo", "Camino largo de lino con deshilado", "a lo largo de la mesa del comedor", 120, (0.42, 2.4, 0.004))
def mantel_largo(o):
    o.caja(0.42, 2.4, 0.002, "textil", "#e9e2d0")
    for s in (-1, 1):
        with o.en(0, s * 1.14, 0.0026):
            o.lamina(0.42, 0.035, "textil", "#b5643c")
        with o.en(0, s * 1.08, 0.0026):
            o.lamina(0.42, 0.012, "textil", "#b5643c")


@mes("jarra_talavera", "Jarra de talavera con agua fresca", "mesas de la terraza y desayunador", 380)
def jarra_talavera(o):
    _cuerpo(o, [(0.05, 0), (0.055, 0.008), (0.08, 0.09), (0.05, 0.18), (0.058, 0.22), (0.05, 0.218), (0.044, 0.18)], "loza", 14, ["#24427a", "#f2eee2", "#f2eee2", "#24427a", "#f2eee2", "#f2eee2", "#f2eee2"])
    _asa(o, 0.056, 0.05, 0.19, "loza", 0.05, 0.007, "#24427a")
    for i in range(6):
        with o.en(0, 0, 0.09, rz=i * 60):
            with o.en(0.0805, 0, 0, ry=90):
                o.extrusion(circulo(0.017, 7), 0.001, "loza", "#24427a")


# ── Mayordomo ───────────────────────────────────────────────────────────────────────────────────────────────
may = _cosa("mayordomo")


@may("carrito_servicio", "Carrito de servicio de nogal y latón", "estación del mayordomo, junto a la cocina", 620, (0.95, 0.52, 0.92))
def carrito_servicio(o):
    for z in (0.16, 0.8):
        with o.en(0, 0, z):
            o.extrusion(rect_redondo(0.84, 0.48, 0.03), 0.022, "madera_obj", "nogal", bisel=0.003)
    for sx in (-1, 1):
        for sy in (-1, 1):
            o.tubo([(sx * 0.39, sy * 0.21, 0.09), (sx * 0.39, sy * 0.21, 0.82)], 0.011, "laton", 6)
            with o.en(sx * 0.39, sy * 0.21 - 0.012, 0.05, rx=-90):
                o.cilindro(0.05, 0.024, "satinado", 10, "#1c1c1e", fondo=True); o.cilindro(0.02, 0.027, "laton", 8)
    o.tubo([(0.4, -0.19, 0.82), (0.465, -0.17, 0.91), (0.465, 0.17, 0.91), (0.4, 0.19, 0.82)], 0.011, "laton", 6)


@may("uniforme_doblado", "Uniforme doblado con guantes blancos", "repisa baja del carrito", 320)
def uniforme_doblado(o):
    o.doblada(0.32, 0.26, 3, 0.02, "textil", "#24424e", lomo=4)
    with o.en(0, 0.0, 0.066):
        o.doblada(0.28, 0.22, 2, 0.012, "textil", "#f1ebdd", lomo=3)
    for i in range(2):
        with o.en(-0.03 + i * 0.05, 0.02, 0.093, rz=16 * i - 8):
            o.extrusion([(-0.03, -0.06), (0.03, -0.06), (0.036, 0.0), (0.05, 0.02), (0.044, 0.035), (0.03, 0.02), (0.028, 0.075), (0.012, 0.085), (-0.004, 0.088), (-0.02, 0.08), (-0.034, 0.055)], 0.006, "textil", "#fbf9f4", bisel=0.002)


@may("tableta_mayordomo", "Tableta con los pedidos de la villa", "carrito de servicio", 60, (0.24, 0.165, 0.009))
def tableta_mayordomo(o):
    o.caja(0.24, 0.165, 0.008, "satinado", "#1c1c1e", r=0.002); _impresa(o, 0.225, 0.15, "p_mayordomo", 0.0086)


@may("servicio_te", "Servicio de té en charola", "carrito, terraza y sala de lectura", 800)
def servicio_te(o):
    o.pon("charola_plata", 0, 0, 0)
    o.pon("tetera", -0.09, 0.02, 0.008)
    o.pon("azucarera", 0.16, 0.07, 0.008, ligero=True)
