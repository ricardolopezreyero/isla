# RLR · Isla La Encantada — Ricardo López Reyero
# ARCHIVADO en diciembre de 2026: los reemplaza herramientas/platillos/ (cada plato con sus cinco estados). Se conserva para consulta; ya no lo carga la fábrica.
# Familia MESA, tercera parte: los platillos de la carta (web/mundo/datos/menu.json) ya emplatados, y los postres.
# Cada platillo lleva su plato: se coloca tal cual en el centro del puesto. Tope: 600 triángulos por platillo.
import math

from lib import PI, curva, objeto, rect_redondo
from familias.mesa_bar import _gajo, _hojas, _molcajete, _rodaja

_RLR = "Ricardo López Reyero"
B, C = "comida_brillo", "comida"


def _platillo(id_, nombre, donde="", max_tris=600):
    return objeto(id_, nombre, "platillos", donde=donde or "en el puesto de quien lo pidió", max_tris=max_tris)


def _postre(id_, nombre, max_tris=420):
    return objeto(id_, nombre, "postres", donde="al final, con el café", max_tris=max_tris)


# — piezas de comida —
def _domo(o, r, h, z, c, mat=C, seg=10, sy=1.0):
    o.revolucion([(r, z), (r * 0.82, z + h * 0.55), (r * 0.45, z + h * 0.92), (0, z + h)], mat, seg, c, suave=180, sy=sy)


def _charco(o, r, z, c, sy=1.0, seg=12, mat=B):
    o.revolucion([(r, z), (r * 0.7, z + 0.0015), (0, z + 0.002)], mat, seg, c, suave=180, sy=sy)


def _espiral(n, r):
    """n puntos repartidos en un disco de radio r (siempre los mismos: nada de azar)."""
    return [(r * math.sqrt((i + 0.5) / n) * math.cos(i * 2.39996), r * math.sqrt((i + 0.5) / n) * math.sin(i * 2.39996)) for i in range(n)]


def _cubos(o, n, r, z, lado, colores, mat=C, alto=None):
    for i, (x, y) in enumerate(_espiral(n, r)):
        with o.en(x, y, z + (i % 3) * lado * 0.25, rz=i * 37, rx=(i % 3 - 1) * 14):
            o.caja(lado, lado * (1 + 0.3 * (i % 2)), alto or lado, mat, colores[i % len(colores)])


def _bolas(o, n, r, z, rad, colores, mat=B):
    for i, (x, y) in enumerate(_espiral(n, r)):
        with o.en(x, y, z):
            o.esfera(rad, mat, 5, 3, colores[i % len(colores)])


def _tiras(o, n, r, z, largo, colores, ancho=0.006, mat=C, para=0.0):
    for i, (x, y) in enumerate(_espiral(n, r)):
        with o.en(x, y, z + (i % 4) * 0.003, rz=i * 53, rx=para + (i % 3 - 1) * 16):
            o.caja(ancho, largo, ancho * 0.8, mat, colores[i % len(colores)])


def _camaron(o, s=1.0, c="camaron"):
    pts = [(0.016 * s * math.cos(a), 0.016 * s * math.sin(a), 0.006 * s) for a in [k * 0.75 for k in range(6)]]
    o.tubo(pts, [0.0075 * s, 0.0075 * s, 0.0065 * s, 0.005 * s, 0.0035 * s, 0.002 * s], B, 5, c)


def _huevo(o):
    o.revolucion([(0.045, 0), (0.035, 0.004), (0.016, 0.006), (0, 0.006)], B, 9, "#fbf8ee", sy=0.85, suave=180)
    with o.en(0.004, 0, 0.004):
        _domo(o, 0.016, 0.01, 0, "#f0a81e", B, 8)


def _taco(o, relleno, encima=("#f0e8d8", "#3f8a3a")):
    """Taco de pie: tortilla doblada en U, abierta hacia arriba, a lo largo de Y."""
    def f(u, v):
        w = math.sqrt(max(1 - (2 * u - 1) ** 2 * 0.85, 0.02))
        t = (2 * v - 1) * w
        return (0.03 * t * (0.55 + 0.45 * abs(t)), (u - 0.5) * 0.13, 0.003 + 0.045 * abs(t) ** 1.6)
    o.rejilla(f, 5, 4, C, "#e6cf8f")
    o.rejilla(f, 5, 4, C, "#d9bd78", voltea=True)
    with o.en(0, 0, 0.01):
        o.esfera(0.017, B, 5, 3, relleno, sx=0.85, sy=3.1, sz=0.95)
    for i in range(3):
        with o.en(0.004 * (i % 2 * 2 - 1), -0.03 + i * 0.03, 0.036, rz=i * 40):
            o.caja(0.008, 0.008, 0.005, C, encima[i % len(encima)])


def _papas(o, n, r, z, c="#e8b84a"):
    _tiras(o, n, r, z, 0.055, (c, "#d9a038"), ancho=0.007, para=12)


def _corte(o, pts, h, c, z=0.0, marcas=True, rz=0.0):
    with o.en(0, 0, z, rz=rz):
        o.extrusion(curva(pts, 2, cerrada=True), h, B, c, bisel=h * 0.3)
        if marcas:
            for i in range(4):
                with o.en(-0.036 + i * 0.024, 0, h + 0.0004, rz=35):
                    o.caja(0.004, 0.07, 0.0008, C, "#2a140c")


FILETE = [(-0.07, -0.025), (-0.02, -0.045), (0.05, -0.04), (0.075, 0.0), (0.04, 0.04), (-0.04, 0.042)]


# ── Cocina mexicana ─────────────────────────────────────────────────────────────────────────────────────
@_platillo("tacos_camaron_pastor", "Tacos de camarón al pastor", max_tris=660)
def tacos_camaron_pastor(o):
    o.pon("plato_talavera")
    for i in range(3):
        with o.en(-0.05 + i * 0.05, 0.005 * (i % 2), 0.006, rz=8 * (i - 1)):
            _taco(o, "#d9632a", ("#e8b82a", "#3f8a3a", "#f0e8d8"))
    with o.en(0.0, -0.085, 0.024, ry=90, rz=90):
        _gajo(o, 0.018)


@_platillo("tacos_rib_eye_tuetano", "Tacos de rib eye con tuétano")
def tacos_rib_eye_tuetano(o):
    o.pon("plato_rectangular")
    for i in range(2):
        with o.en(-0.1 + i * 0.055, 0, 0.012, rz=6 * (i * 2 - 1)):
            _taco(o, "#5a2a18", ("#f0e8d8", "#3f8a3a"))
    with o.en(0.07, 0, 0.012, rz=80):
        o.caja(0.042, 0.14, 0.018, C, "#efe6d2", r=0.008)
        with o.en(0, 0, 0.018):
            o.caja(0.024, 0.12, 0.002, B, "#b88a5a")
    with o.en(0.02, 0.045, 0.012):
        _charco(o, 0.016, 0, "salsa_verde", seg=8)


@_platillo("tostadas_atun", "Tostadas de atún estilo Baja")
def tostadas_atun(o):
    o.pon("plato_trinche_negro")
    for i in range(3):
        a = i * 2 * PI / 3 + 0.4
        with o.en(0.055 * math.cos(a), 0.055 * math.sin(a), 0.007, rz=i * 30):
            o.revolucion([(0.044, 0), (0.046, 0.004), (0, 0.004)], C, 10, "#d9a84a")
            _cubos(o, 5, 0.028, 0.005, 0.012, ("#a8283a", "#b8324a"), mat=B)
            _cubos(o, 2, 0.016, 0.014, 0.01, ("aguacate",), mat=B)
            _tiras(o, 2, 0.012, 0.022, 0.022, ("#c98a2a",), ancho=0.003)


@_platillo("ceviche_acapulco", "Ceviche Acapulco")
def ceviche_acapulco(o):
    o.pon("copa_coctel_mariscos")
    o.revolucion([(0.03, 0.068), (0.055, 0.1), (0.057, 0.128), (0, 0.13)], B, 12, "#c8321e")
    _cubos(o, 8, 0.04, 0.13, 0.012, ("#f4e6da", "aguacate", "#f0e8d8", "jitomate"), mat=B)
    for i in range(3):
        with o.en(0.03 * math.cos(i * 2.1), 0.03 * math.sin(i * 2.1), 0.134, rz=i * 120):
            _camaron(o, 0.9)
    with o.en(-0.05, 0.03, 0.15, rz=140, rx=-40):
        o.caja(0.045, 0.045, 0.004, C, "#e6cf9a")


@_platillo("enchiladas_suizas", "Enchiladas suizas")
def enchiladas_suizas(o):
    o.pon("plato_llano")
    for i in range(3):
        with o.en(-0.045 + i * 0.045, 0, 0.022, rx=90):
            o.revolucion([(0, -0.07), (0.019, -0.068), (0.02, 0.068), (0, 0.07)], B, 7, "#7f9a34", suave=60)
    with o.en(0, 0, 0.006):
        _charco(o, 0.092, 0, "salsa_verde", sy=0.85)
    with o.en(0, 0, 0.04):
        o.revolucion([(0.07, -0.012), (0.04, 0.002), (0, 0.004)], B, 8, ["#f0dc9a", "#e8c66a", "#f4e6b0"], sy=0.8, suave=180)
    for i in range(3):
        with o.en(-0.04 + i * 0.04, 0.0, 0.045, rz=35):
            o.caja(0.006, 0.09, 0.002, B, "crema_acida")


@_platillo("mole_pato", "Mole poblano con pato")
def mole_pato(o):
    o.pon("plato_presentacion")
    _charco(o, 0.085, 0.0055, "mole")
    _corte(o, [(-0.055, -0.02), (0.0, -0.035), (0.055, -0.02), (0.06, 0.015), (0.0, 0.03), (-0.055, 0.02)], 0.022, "#3a1a12", z=0.007, marcas=False, rz=20)
    with o.en(0, 0, 0.0295, rz=20):
        _charco(o, 0.05, 0, "#2a120c", sy=0.5)
        _bolas(o, 8, 0.04, 0.002, 0.002, ("#f0e6c8",), mat=C)
    with o.en(-0.045, 0.05, 0.007):
        _domo(o, 0.03, 0.022, 0, "#f4f0e4")


@_platillo("chile_nogada", "Chile en nogada")
def chile_nogada(o):
    o.pon("plato_talavera")
    with o.en(0, 0, 0.006, rz=25):
        o.esfera(0.036, B, 8, 5, "#2f5a2a", sx=2.2, sy=1.0, sz=0.8)
        with o.en(0.085, 0, 0.03, ry=60):
            o.cilindro(0.004, 0.03, C, 5, "#3a4a22")
        with o.en(-0.005, 0, 0.03):
            o.revolucion([(0.06, 0), (0.045, 0.024), (0, 0.03)], B, 10, "#f6f1e4", sy=0.62, suave=180)
            _bolas(o, 12, 0.04, 0.026, 0.004, ("#b0142a", "#c81e34"))
            with o.en(0.01, 0, 0.03):
                _hojas(o, 3, 0.018)


@_platillo("sopa_tortilla", "Sopa de tortilla")
def sopa_tortilla(o):
    o.pon("tazon_barro")
    o.revolucion([(0.066, 0.045), (0, 0.045)], B, 12, "#b8401e")
    _tiras(o, 9, 0.045, 0.046, 0.035, ("#d9a84a", "#c98a2a"), ancho=0.006)
    _cubos(o, 4, 0.03, 0.047, 0.012, ("aguacate", "queso"), mat=B)
    with o.en(0.015, -0.01, 0.047):
        _charco(o, 0.016, 0, "crema_acida", seg=8)


@_platillo("guacamole", "Guacamole en molcajete con totopos")
def guacamole(o):
    _molcajete(o, 0.2, None)
    o.revolucion([(0.082, 0.082), (0.06, 0.1), (0.02, 0.108), (0, 0.108)], B, 10, "aguacate", suave=180)
    _cubos(o, 6, 0.04, 0.104, 0.007, ("jitomate", "#f0e8d8", "#3f8a3a"))
    for i in range(4):
        a = 0.6 + i * 1.5
        with o.en(0.05 * math.cos(a), 0.05 * math.sin(a), 0.1, rz=math.degrees(a) - 90, rx=65):
            o.malla([(-0.03, 0, 0), (0.03, 0, 0), (0, 0.055, 0)], [(0, 1, 2), (0, 2, 1)], C, "#e0b455", suave=0)


@_platillo("pozole", "Pozole rojo")
def pozole(o):
    o.pon("tazon_barro")
    o.revolucion([(0.066, 0.045), (0, 0.045)], B, 12, "#a8301a")
    _bolas(o, 12, 0.05, 0.046, 0.006, ("#f4ecd8",), mat=C)
    with o.en(0.02, 0.015, 0.047):
        _domo(o, 0.024, 0.012, 0, "#8ab84a", seg=7)
    for i in range(4):
        with o.en(-0.03 + i * 0.012, -0.025, 0.048 + i * 0.001, rx=18):
            _rodaja(o, 0.011, "#d8284a", "#fbf4f0", g=0.002, seg=7)


@_platillo("chilaquiles", "Chilaquiles rojos con huevo")
def chilaquiles(o):
    o.pon("plato_llano")
    _charco(o, 0.088, 0.0055, "salsa_roja")
    for i, (x, y) in enumerate(_espiral(11, 0.07)):
        with o.en(x, y, 0.008 + (i % 3) * 0.006, rz=i * 67, rx=14 * (i % 3)):
            o.malla([(-0.026, -0.015, 0), (0.026, -0.015, 0), (0, 0.03, 0.003)], [(0, 1, 2), (0, 2, 1)], B, ("#b8401e", "#c9562a", "#a8301a")[i % 3], suave=0)
    with o.en(0.01, 0, 0.026):
        _huevo(o)
    _tiras(o, 5, 0.06, 0.028, 0.03, ("crema_acida",), ancho=0.004, mat=B)
    _bolas(o, 6, 0.065, 0.03, 0.004, ("queso",), mat=C)


@_platillo("huevos_rancheros", "Huevos rancheros")
def huevos_rancheros(o):
    o.pon("plato_talavera")
    for s in (-1, 1):
        with o.en(s * 0.036, 0.008, 0.006):
            o.revolucion([(0.058, 0), (0.058, 0.003), (0, 0.004)], C, 10, "masa")
            _charco(o, 0.05, 0.004, "salsa_roja", seg=9)
            with o.en(0, 0, 0.006, rz=s * 40):
                _huevo(o)
    with o.en(0, -0.06, 0.006):
        _domo(o, 0.03, 0.014, 0, "#3a1e16", B, 8, sy=0.6)


# ── Cortes y parrilla ───────────────────────────────────────────────────────────────────────────────────
@_platillo("burger_wagyu", "Burger de wagyu con trufa y papas", max_tris=660)
def burger_wagyu(o):
    o.pon("plato_trinche_negro")
    with o.en(-0.035, 0, 0.007):
        o.revolucion([(0.045, 0), (0.05, 0.008), (0.048, 0.016), (0, 0.016)], C, 12, "pan")
        o.revolucion([(0.052, 0.016), (0.054, 0.024), (0.05, 0.032), (0, 0.032)], B, 12, "#4a2216")
        with o.en(0, 0, 0.032, rz=20):
            o.caja(0.098, 0.098, 0.003, B, "#f0b82a")
        o.revolucion([(0.056, 0.036), (0.05, 0.04), (0, 0.04)], C, 9, "#6aa63a")
        o.revolucion([(0.05, 0.041), (0.052, 0.054), (0.036, 0.072), (0.012, 0.079), (0, 0.08)], B, 12, ["#c98a48", "#c98a48", "#b87434", "#b06a2c", "#b06a2c"], suave=180)
        _bolas(o, 5, 0.03, 0.072, 0.0022, ("#f4ecd0",), mat=C)
    with o.en(0.07, 0.01, 0.007):
        o.revolucion([(0.028, 0), (0.036, 0.07), (0.034, 0.07), (0.026, 0.004), (0, 0.003)], "acero_cepillado", 9)
        for i, (x, y) in enumerate(_espiral(6, 0.022)):
            with o.en(x, y, 0.03, rx=(i % 3 - 1) * 10, ry=(i % 2 * 2 - 1) * 9):
                o.caja(0.007, 0.007, 0.07, C, "#e8b84a" if i % 2 else "#d9a038")


@_platillo("rib_eye", "Rib eye Prime a la parrilla")
def rib_eye(o):
    o.pon("plato_trinche_negro")
    _corte(o, FILETE, 0.03, "#5a2a18", z=0.007, rz=15)
    for i in range(4):
        with o.en(0.03 + i * 0.012, 0.075 - i * 0.004, 0.012, rz=-60 + i * 4):
            o.barrido([(-0.045, 0, 0.004, 0.006), (0.035, 0, 0.004, 0.006), (0.048, 0, 0.006, 0.008)], C, color_="#4a8a34")
    with o.en(-0.07, -0.065, 0.007):
        o.pon("ramekin", 0, 0, 0, s=0.8)
        _charco(o, 0.022, 0.024, "#3a1a12", seg=8)
    with o.en(0.01, 0.0, 0.04):
        _domo(o, 0.014, 0.008, 0, "#f3df8e", B, 6)


@_platillo("costillas_bbq", "Costillas BBQ")
def costillas_bbq(o):
    o.pon("plato_rectangular")
    with o.en(-0.03, 0, 0.012):
        o.caja(0.19, 0.085, 0.03, B, "#5a1e10", r=0.012)
        for i in range(6):
            with o.en(-0.078 + i * 0.031, 0, 0.012, rx=90):
                o.revolucion([(0, -0.052), (0.005, -0.05), (0.005, 0.05), (0, 0.052)], C, 5, "#efe6d2")
            with o.en(-0.062 + i * 0.031, 0, 0.0302):
                o.caja(0.003, 0.08, 0.001, C, "#2a0e08")
    with o.en(0.105, 0.0, 0.034, rx=90, rz=15):
        o.revolucion([(0, -0.05), (0.02, -0.048), (0.022, 0.048), (0, 0.05)], B, 8, "#f0c832", suave=60)


@_platillo("lobster_roll", "Lobster roll")
def lobster_roll(o):
    o.pon("plato_llano")
    with o.en(-0.025, 0, 0.006, rz=15):
        for s in (-1, 1):
            with o.en(s * 0.02, 0, 0, ry=s * 14):
                o.caja(0.028, 0.14, 0.04, C, "#d9a05a", r=0.01)
        with o.en(0, 0, 0.028):
            o.esfera(0.016, B, 7, 4, "#f4d8c8", sx=1.1, sy=4.0, sz=1.0)
            _cubos(o, 5, 0.012, 0.022, 0.012, ("#e8604a", "#f4e6da"), mat=B)
            _tiras(o, 3, 0.01, 0.03, 0.012, ("#3f8a3a",), ancho=0.003)
    with o.en(0.065, 0.01, 0.01):
        _papas(o, 10, 0.03, 0)


# ── Cocina peruana ──────────────────────────────────────────────────────────────────────────────────────
@_platillo("ceviche_corvina", "Ceviche clásico de corvina")
def ceviche_corvina(o):
    o.pon("plato_hondo")
    _charco(o, 0.07, 0.008, "#f1ecd2")
    _cubos(o, 10, 0.04, 0.012, 0.016, ("#f6efe6", "#f1e4da"), mat=B)
    _tiras(o, 7, 0.035, 0.03, 0.04, ("#8a2a6a", "#a8408a"), ancho=0.003, para=0)
    with o.en(0.05, 0.025, 0.012, rx=20):
        _rodaja(o, 0.022, "#e8843a", "#f0a04a", g=0.012, seg=8)
    with o.en(-0.045, -0.03, 0.012):
        _bolas(o, 7, 0.018, 0.004, 0.006, ("#f4e08a",), mat=C)
    with o.en(0, 0, 0.04):
        _hojas(o, 3, 0.02)


@_platillo("tiradito", "Tiradito de la isla")
def tiradito(o):
    o.pon("plato_trinche_negro")
    _charco(o, 0.09, 0.0065, "#f0c02a", sy=0.5)
    for i in range(7):
        with o.en(-0.075 + i * 0.025, 0.006 * math.sin(i), 0.009, rz=20, ry=-14):
            o.caja(0.03, 0.05, 0.004, B, "#f4dccd" if i % 2 else "#f1c9b4", r=0.0015)
    _bolas(o, 5, 0.07, 0.01, 0.004, ("#c8281c", "#3f8a3a"))


@_platillo("lomo_saltado", "Lomo saltado")
def lomo_saltado(o):
    o.pon("plato_llano")
    with o.en(-0.035, 0.0, 0.006):
        _charco(o, 0.055, 0, "#5a2a14")
        _tiras(o, 9, 0.04, 0.004, 0.034, ("#4a2216", "#5a2a18", "#c8281c", "#8a2a6a"), ancho=0.011, mat=B)
        _papas(o, 6, 0.04, 0.016)
    with o.en(0.055, 0.01, 0.006):
        _domo(o, 0.034, 0.03, 0, "#f6f2e6")
    with o.en(0.055, 0.01, 0.036):
        _hojas(o, 3, 0.014)


@_platillo("pulpo_olivo", "Pulpo al olivo", max_tris=640)
def pulpo_olivo(o):
    o.pon("plato_presentacion")
    _charco(o, 0.07, 0.0055, "#6a3a5a", sy=0.7)
    for i in range(3):
        a = i * 2.1
        pts = [(0.012 * math.cos(a) + 0.02 * t * math.cos(a + t * 1.6), 0.012 * math.sin(a) + 0.02 * t * math.sin(a + t * 1.6), 0.014 + 0.006 * math.sin(t * 2)) for t in [k * 0.55 for k in range(7)]]
        o.tubo(pts, [0.011, 0.01, 0.009, 0.0075, 0.006, 0.004, 0.0025], B, 6, "#8a3a4a")
    _bolas(o, 5, 0.075, 0.008, 0.01, ("#e8c86a",), mat=C)
    with o.en(0, 0, 0.03):
        _hojas(o, 3, 0.016)


@_platillo("causa", "Causa limeña de camarón", max_tris=420)
def causa(o):
    o.pon("plato_postre")
    o.revolucion([(0.036, 0.005), (0.036, 0.02), (0.036, 0.03), (0.036, 0.045), (0, 0.045)], C, 12, ["#f0c832", "#f0c832", "aguacate", "#f0c832", "#f0c832"], suave=30)
    with o.en(0, 0, 0.046):
        _camaron(o, 1.1)
    with o.en(0.05, -0.03, 0.006):
        _charco(o, 0.012, 0, "#e8604a", seg=7)
    with o.en(-0.05, 0.03, 0.006):
        _charco(o, 0.009, 0, "#3f8a3a", seg=7)


# ── Cocina internacional ────────────────────────────────────────────────────────────────────────────────
@_platillo("risotto", "Risotto de hongos")
def risotto(o):
    o.pon("plato_hondo")
    _domo(o, 0.07, 0.014, 0.008, "#efe2c0", B, 12)
    _cubos(o, 7, 0.045, 0.02, 0.014, ("#7a5a3a", "#5a4028"), alto=0.004)
    for i in range(3):
        with o.en(0.012 * (i - 1), 0.01 * (i % 2), 0.026 + i * 0.002, rz=i * 50, rx=18):
            o.caja(0.03, 0.02, 0.0012, C, "#f4e9c2")
    with o.en(0, 0, 0.03):
        _hojas(o, 3, 0.014)


@_platillo("pasta_tartufo", "Pasta al tartufo")
def pasta_tartufo(o):
    o.pon("plato_hondo")
    o.revolucion([(0.06, 0.008), (0.058, 0.022), (0.04, 0.036), (0.016, 0.04), (0.008, 0.034)], B, 10, ["#f0d88a", "#e8cc78", "#f0d88a", "#e8cc78", "#d9b860"], suave=40)
    for i in range(5):
        with o.en(0.03 * math.cos(i * 1.3), 0.03 * math.sin(i * 1.3), 0.034 + 0.002 * i, rz=i * 40, rx=12):
            _rodaja(o, 0.013, "#2a1e16", "#5a4634", g=0.001, seg=7)


@_platillo("sushi_omakase", "Sushi omakase de la isla")
def sushi_omakase(o):
    o.pon("plato_rectangular")
    for i, c in enumerate(("#f08a5a", "#a8283a", "#f6ece2", "camaron", "#6a3a1e")):
        with o.en(-0.105 + i * 0.045, 0.01, 0.012, rz=20):
            o.esfera(0.012, C, 6, 4, "#fbf8f0", sx=1.0, sy=2.1, sz=0.9)
            with o.en(0, 0, 0.015):
                o.caja(0.024, 0.058, 0.006, B, c, r=0.0025)
    with o.en(0.12, -0.04, 0.012):
        _domo(o, 0.011, 0.012, 0, "#8ab84a", seg=6)
    with o.en(0.09, -0.045, 0.012):
        _domo(o, 0.014, 0.008, 0, "#f4b8a8", B, 6)


@_platillo("ramen", "Ramen tonkotsu")
def ramen(o):
    o.revolucion([(0.04, 0), (0.045, 0.006), (0.085, 0.075), (0.09, 0.08)], "loza", 14, "#1d1d1f")
    o.revolucion([(0.086, 0.08), (0.08, 0.072), (0.04, 0.012), (0, 0.01)], "loza", 14, "#2a2a2c")
    o.revolucion([(0.078, 0.066), (0, 0.066)], B, 12, "#e8cf9a")
    _domo(o, 0.04, 0.012, 0.066, "#f0dc8a", seg=8)
    for s in (-1, 1):
        with o.en(0.03, s * 0.03, 0.068, rz=s * 30):
            o.esfera(0.016, B, 7, 4, "#fbf8ee", sx=1.3, sz=0.6)
            with o.en(0, 0, 0.009):
                _domo(o, 0.008, 0.004, 0, "#f0901e", B, 6)
    for i in range(2):
        with o.en(-0.035, -0.02 + i * 0.04, 0.068, rz=20):
            _rodaja(o, 0.022, "#8a4a2a", "#c98a5a", g=0.004, seg=8)
    with o.en(-0.01, 0.07, 0.09, rx=-70):
        o.lamina(0.05, 0.06, C, "#14201a", doble=True)
    _bolas(o, 6, 0.02, 0.079, 0.003, ("#3f8a3a",), mat=C)


@_platillo("ensalada_griega", "Ensalada griega")
def ensalada_griega(o):
    o.pon("plato_hondo")
    _domo(o, 0.066, 0.02, 0.008, "#6aa63a", seg=9)
    _cubos(o, 9, 0.05, 0.026, 0.014, ("jitomate", "#8ab84a", "#fbf8f0", "#fbf8f0"), mat=B)
    _bolas(o, 5, 0.045, 0.034, 0.006, ("#2a1e2a",))
    _tiras(o, 4, 0.04, 0.036, 0.03, ("#8a2a6a",), ancho=0.003)


@_platillo("carpaccio", "Carpaccio de res")
def carpaccio(o):
    o.pon("plato_presentacion")
    o.revolucion([(0.092, 0.006), (0.05, 0.0075), (0, 0.007)], B, 14, ["#a8283a", "#b83244", "#a8283a"], suave=180)
    with o.en(0, 0, 0.008):
        _hojas(o, 7, 0.035, "#3f7a2c", abre=0.4)
    for i in range(4):
        with o.en(0.03 * math.cos(i * 1.7), 0.03 * math.sin(i * 1.7), 0.016, rz=i * 50, rx=20):
            o.caja(0.026, 0.016, 0.001, C, "#f4e9c2")
    _bolas(o, 6, 0.075, 0.008, 0.003, ("#3a4a22",))


@_platillo("paella", "Paella de mariscos", donde="al centro de la mesa, para compartir", max_tris=820)
def paella(o):
    o.revolucion([(0.14, 0), (0.17, 0.04), (0.166, 0.04), (0.138, 0.004), (0, 0.004)], "acero_cepillado", 16)
    for s in (-1, 1):
        o.tubo([(s * 0.168, -0.035, 0.036), (s * 0.2, -0.03, 0.042), (s * 0.2, 0.03, 0.042), (s * 0.168, 0.035, 0.036)], 0.005, "acero_cepillado", 5)
    o.revolucion([(0.156, 0.022), (0.08, 0.028), (0, 0.027)], C, 14, ["#e8b02a", "#f0bc34", "#e8b02a"], suave=180)
    for i in range(5):
        a = i * 2 * PI / 5
        with o.en(0.09 * math.cos(a), 0.09 * math.sin(a), 0.028, rz=math.degrees(a)):
            _camaron(o, 1.5)
    for i in range(4):
        a = i * 2 * PI / 4 + 0.6
        with o.en(0.12 * math.cos(a), 0.12 * math.sin(a), 0.03, rz=math.degrees(a), rx=30):
            o.esfera(0.014, B, 6, 4, "#1a1a22", sx=1.8, sz=0.6)
    _tiras(o, 6, 0.06, 0.03, 0.05, ("#c8281c", "#3f8a3a"), ancho=0.008, mat=B)
    for i in range(3):
        with o.en(0.03 * math.cos(i * 2.1), 0.03 * math.sin(i * 2.1), 0.046, rz=i * 120, ry=90):
            _gajo(o, 0.02, "#e8d02a", "#f4e88a")


@_platillo("coctel_camaron", "Coctel de camarón")
def coctel_camaron(o):
    o.pon("copa_coctel_mariscos")
    o.revolucion([(0.03, 0.068), (0.055, 0.1), (0.056, 0.122), (0, 0.124)], B, 12, "#b8321e")
    for i in range(5):
        a = i * 2 * PI / 5
        with o.en(0.05 * math.cos(a), 0.05 * math.sin(a), 0.14, rz=math.degrees(a) + 90, rx=80):
            _camaron(o, 1.2)
    _cubos(o, 4, 0.025, 0.125, 0.012, ("aguacate",), mat=B)
    with o.en(0, 0, 0.135):
        _hojas(o, 3, 0.016)


@_platillo("club_sandwich", "Sándwich club con papas")
def club_sandwich(o):
    o.pon("plato_llano")
    for i in range(2):
        with o.en(-0.05 + i * 0.045, 0.01 - i * 0.03, 0.006, rz=20 + i * 25):
            for k, (c, h, m) in enumerate((("#e8c88a", 0.012, C), ("#6aa63a", 0.004, C), ("#c8281c", 0.005, B), ("#e8c88a", 0.01, C), ("#f4dcc0", 0.008, B), ("#b8603a", 0.004, B), ("#e8c88a", 0.012, C))):
                z = sum(x[1] for x in (("", 0.012), ("", 0.004), ("", 0.005), ("", 0.01), ("", 0.008), ("", 0.004), ("", 0.012))[:k])
                with o.en(0, 0, z):
                    o.extrusion([(-0.04, -0.03), (0.04, -0.03), (-0.04, 0.045)], h, m, c)
            with o.en(-0.015, 0.0, 0.05):
                o.cilindro(0.001, 0.035, C, 4, "#e8d8a8")
    with o.en(0.055, 0.035, 0.01):
        _papas(o, 9, 0.03, 0)


@_platillo("hot_cakes_elote", "Hot cakes de elote", max_tris=480)
def hot_cakes_elote(o):
    o.pon("plato_postre")
    for i in range(3):
        with o.en(0.003 * (i % 2), 0.002 * i, 0.006 + i * 0.012):
            o.revolucion([(0.05, 0), (0.054, 0.006), (0.05, 0.012), (0, 0.012)], C, 12, ["#d9a04a", "#c98a34", "#e8b860", "#e8b860"], suave=60)
    with o.en(0, 0, 0.042):
        _charco(o, 0.04, 0, "#c8821e", seg=9)
        with o.en(0.004, 0, 0.002, rz=20):
            o.caja(0.018, 0.018, 0.008, B, "#f3df8e", r=0.002)
    _bolas(o, 5, 0.075, 0.012, 0.007, ("#3a2a6a", "#b0142a"))


# ── Postres ─────────────────────────────────────────────────────────────────────────────────────────────
@_postre("pastel_chocolate", "Pastel de chocolate con frambuesa")
def pastel_chocolate(o):
    o.pon("plato_postre")
    with o.en(-0.01, -0.02, 0.005, rz=20):
        for z, c, h in ((0, "#2a140e", 0.018), (0.018, "#5a2a1a", 0.004), (0.022, "#2a140e", 0.018), (0.04, "#1e0e0a", 0.004)):
            with o.en(0, 0, z):
                o.extrusion([(-0.03, -0.03), (0.03, -0.03), (0, 0.06)], h, B if h < 0.01 else C, c)
        with o.en(0, -0.012, 0.05):
            o.esfera(0.008, B, 6, 4, "#c8143a")
    with o.en(0.05, 0.03, 0.005):
        _charco(o, 0.02, 0, "#b0142a", sy=0.4, seg=8)


@_postre("flan", "Flan napolitano")
def flan(o):
    o.pon("plato_postre")
    _charco(o, 0.06, 0.005, "#a8581a")
    o.revolucion([(0.04, 0.006), (0.034, 0.036), (0.03, 0.038), (0, 0.038)], B, 12, ["#f0d488", "#e8c060", "#8a4a14", "#7a3e10"], suave=40)


@_postre("helado", "Helado de la casa")
def helado(o):
    o.revolucion([(0.03, 0), (0.032, 0.003), (0.008, 0.012), (0.007, 0.04), (0.03, 0.055), (0.05, 0.085), (0.052, 0.1)], "cristal", 12)
    for i, c in enumerate(("#f6ead0", "#5a2a1a", "#f0a8b8")):
        a = i * 2.1
        with o.en(0.018 * math.cos(a), 0.018 * math.sin(a), 0.07 + 0.006 * i):
            o.esfera(0.024, C, 8, 5, c)
    with o.en(0.02, 0.02, 0.12, rx=-20, ry=20):
        o.cilindro(0.004, 0.06, C, 5, "#d9a84a")
    with o.en(0, 0, 0.124):
        _hojas(o, 2, 0.016)


@_postre("churros", "Churros con chocolate")
def churros(o):
    o.pon("plato_postre")
    for i in range(4):
        with o.en(-0.03 + i * 0.012, 0.01, 0.01 + (i % 2) * 0.012, rz=70 + i * 9, rx=90):
            o.revolucion([(0, -0.06), (0.007, -0.058), (0.007, 0.058), (0, 0.06)], C, 5, "#c98a3a", suave=20)
    with o.en(0.05, -0.035, 0.005):
        o.pon("ramekin", 0, 0, 0, s=0.75)
        _charco(o, 0.02, 0.022, "chocolate", seg=8)


@_postre("plato_fruta", "Plato de fruta de temporada", max_tris=520)
def plato_fruta(o):
    o.pon("plato_llano")
    for i in range(4):                                         # sandía
        with o.en(-0.045, 0.02 + i * 0.013, 0.006, rx=62):
            o.extrusion([(-0.03, 0), (0.03, 0), (0, 0.05)], 0.008, B, "#e8344a", fondo=True)
    for i in range(4):                                         # mango
        with o.en(0.02 + i * 0.016, 0.035 - i * 0.004, 0.006, rz=-20):
            o.esfera(0.012, B, 6, 3, "#f0a81e", sx=0.5, sy=2.4, sz=1.0)
    for i in range(3):                                         # kiwi
        with o.en(-0.04 + i * 0.03, -0.04, 0.006 + i * 0.001, rx=14):
            _rodaja(o, 0.02, "#6a8a2a", "#d8e8a0", g=0.005, seg=8)
    with o.en(0.05, -0.035, 0.006):
        _bolas(o, 6, 0.02, 0.006, 0.007, ("#3a2a6a", "#b0142a", "#c8143a"))
    with o.en(0, 0, 0.02):
        _hojas(o, 3, 0.02)


# ── Lo que estaba en otros archivos ────────────────────────────────────────────────────────────────────


# (de familias/mesa_bar.py)
@objeto("panera", "Panera de mimbre con pan de la casa", "servicio", medidas=(0.26, 0.19, 0.086), donde="al centro de la mesa servida", max_tris=520)
def panera(o):
    o.revolucion([(0.09, 0), (0.1, 0.004), (0.128, 0.062), (0.13, 0.066), (0.124, 0.066), (0.1, 0.012), (0, 0.01)], "mimbre", 14, "#b08a52", sy=0.72)
    o.revolucion([(0.132, 0.07), (0.12, 0.058), (0.06, 0.03), (0, 0.028)], "textil", 10, "blanco", sy=0.72, suave=180)
    for x, y, r, c, sx in ((-0.05, 0.01, 0.034, "pan", 1.3), (0.045, 0.025, 0.036, "#b8743a", 1.0), (0.03, -0.04, 0.03, "#d9a05a", 1.5), (-0.03, -0.045, 0.028, "#a86a34", 1.0)):
        with o.en(x, y, 0.028):
            o.esfera(r, "comida", 8, 4, c, sx=sx, sz=0.8)


# (de familias/mesa_bar.py)
@objeto("canasta_totopos", "Canasta de totopos", "servicio", medidas=(0.2, 0.2, 0.1), donde="al llegar a la mesa, con el guacamole", max_tris=320)
def canasta_totopos(o):
    o.revolucion([(0.06, 0), (0.07, 0.004), (0.098, 0.055), (0.1, 0.058), (0.093, 0.058), (0.066, 0.008), (0, 0.006)], "mimbre", 12, "#a8824a")
    o.revolucion([(0.094, 0.056), (0.05, 0.04), (0, 0.04)], "papel", 10, "#f3ecd8")
    for i in range(9):
        a = i * 2.4
        with o.en(0.045 * math.cos(a), 0.045 * math.sin(a), 0.05 + 0.006 * (i % 3), rz=math.degrees(a), rx=35 + 9 * (i % 4)):
            o.malla([(-0.028, 0, 0), (0.028, 0, 0), (0, 0.05, 0.004)], [(0, 1, 2), (0, 2, 1)], "comida", "#e0b455" if i % 2 else "#d49a3e", suave=0)


# (de familias/mesa_bar.py)
@objeto("botanero", "Botana de la casa", "bar", medidas=(0.11, 0.11, 0.05), donde="con cada trago en la barra", max_tris=340)
def botanero(o):
    _cuenco(o, 0.11, 0.04, mat="loza", seg=12, color_="#2c3a40", pie=0.55)
    o.revolucion([(0.048, 0.03), (0.03, 0.04), (0, 0.044)], "comida", 10, "#b8823a")
    for i in range(8):
        a = i * 2.4
        with o.en(0.028 * math.cos(a), 0.028 * math.sin(a), 0.038 + 0.003 * (i % 2)):
            o.esfera(0.006, "comida", 5, 3, "#c99a4a" if i % 2 else "#8a5a2a", sx=1.5)


# (de familias/villa_cocina.py)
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
