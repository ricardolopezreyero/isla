# RLR · Isla La Encantada — Ricardo López Reyero
# ARCHIVADO (no se corre): las 21 bebidas de la primera versión, que vivían en herramientas/objetos/familias/mesa_bar.py, y el conjunto
# «uso_trago» de conjuntos/usos.py. Las cambió data/bebidas.json + web/mundo/js/objetos/bebidas_*.js: 131 bebidas que se van bajando.
from lib import conjunto, objeto  # noqa: F401
from familias.mesa_bar import _gajo, _hojas, _rodaja  # noqa: F401
from familias.mesa import _asa, _copa, _hielos, _plato, _vaso  # noqa: F401
import math  # noqa: F401

_RLR = "Ricardo López Reyero"


# ── Bebidas servidas ────────────────────────────────────────────────────────────────────────────────────
def _popote(o, x, z0, alto, c="#f6f3ea", incl=10):
    with o.en(x, 0, z0, ry=incl):
        o.cilindro(0.003, alto, "mate", 5, c)


def _escarcha(o, r, z, c="#f6f3ea"):
    o.revolucion([(r - 0.0005, z - 0.008), (r + 0.0015, z - 0.004), (r + 0.001, z + 0.0008), (r - 0.0015, z + 0.0005)], "mate", 12, c)


def _en_borde(o, rb, z, que, a=40, **k):
    """Guarnición montada en el borde del vaso."""
    with o.en(rb * math.cos(math.radians(a)), rb * math.sin(math.radians(a)), z, rz=a, ry=90):
        que(o, **k)


def _bebida(id_, nombre, medidas, donde, max_tris=480):
    return objeto(id_, nombre, "bebidas servidas", medidas=medidas, donde=donde, max_tris=max_tris)


@_bebida("margarita", "Margarita con escarcha de sal", (0.125, 0.12, 0.165), "barra, bar de playa y mesas")
def margarita(o):
    _copa(o, 0.16, 0.115, 0.115, tallo=0.45, forma="margarita", seg=12, liquido="#cfe08a", nivel=0.82)
    _escarcha(o, 0.0575, 0.16)
    _en_borde(o, 0.0575, 0.162, _rodaja, r=0.02)


@_bebida("martini", "Martini con aceituna", (0.115, 0.115, 0.17), "barra del restaurante")
def martini(o):
    _copa(o, 0.17, 0.115, 0.115, tallo=0.56, forma="martini", seg=12, liquido="#e8eee2", nivel=0.8)
    with o.en(-0.035, 0, 0.14, ry=70):
        o.cilindro(0.001, 0.08, "acero_pulido", 4)
        with o.en(0, 0, 0.012):
            o.esfera(0.008, "comida_brillo", 6, 4, "#6b7a2a", z=0)


@_bebida("mojito", "Mojito", (0.075, 0.075, 0.2), "barra, alberca y club de playa")
def mojito(o):
    _vaso(o, 0.15, 0.068, 0.062, liquido="#d6e6b0", nivel=0.88)
    _hielos(o, 4, 0.045, 0.06)
    with o.en(0.008, 0.008, 0.13):
        _hojas(o, 6, 0.032)
    with o.en(-0.012, 0, 0.09, ry=80, rz=30):
        _rodaja(o, 0.022, "lima")
    _popote(o, -0.012, 0.02, 0.18, "#1c1c1c")


@_bebida("old_fashioned", "Old fashioned con hielo grande", (0.09, 0.085, 0.1), "barra del restaurante")
def old_fashioned(o):
    _vaso(o, 0.09, 0.085, 0.078, culo=0.014, liquido="#b3541e", nivel=0.5)
    with o.en(0, 0, 0.016, rz=20):
        o.caja(0.046, 0.046, 0.046, "cristal", r=0.004)
    with o.en(0.02, -0.01, 0.06, rz=40, rx=70):
        o.barrido([(-0.03, 0, 0.007, 0.001), (0, 0.004, 0.009, 0.001), (0.03, 0, 0.007, 0.001)], "comida_brillo", k=1, color_="naranja")


@_bebida("paloma", "Paloma con escarcha de chile", (0.08, 0.075, 0.2), "barra, alberca y club de playa")
def paloma(o):
    _vaso(o, 0.15, 0.068, 0.062, liquido="#f2b6a0", nivel=0.9)
    _hielos(o, 4, 0.045, 0.07)
    _escarcha(o, 0.034, 0.15, "#b8401e")
    _en_borde(o, 0.034, 0.152, _rodaja, r=0.024, piel="#e8843a", pulpa="#f2a08a")
    _popote(o, -0.01, 0.02, 0.18, "coral")


@_bebida("negroni", "Negroni", (0.09, 0.085, 0.1), "barra del restaurante")
def negroni(o):
    _vaso(o, 0.09, 0.085, 0.078, culo=0.014, liquido="#b3201a", nivel=0.6)
    _hielos(o, 3, 0.05, 0.02, lado=0.028)
    with o.en(0.018, 0, 0.066, rx=20):
        _rodaja(o, 0.026, "naranja", "#f6c26a", g=0.003)


@_bebida("cerveza_servida", "Cerveza de barril con espuma", (0.085, 0.085, 0.165), "barras y terrazas")
def cerveza_servida(o):
    _vaso(o, 0.16, 0.085, 0.06, liquido="cerveza", nivel=0.86)
    o.revolucion([(0.039, 0.139), (0.04, 0.156), (0.02, 0.163), (0, 0.164)], "mate", 10, "#f6f0dc", suave=180)


@_bebida("michelada", "Michelada en tarro escarchado", (0.125, 0.09, 0.15), "bar de playa y alberca")
def michelada(o):
    _vaso(o, 0.14, 0.09, 0.086, seg=12, culo=0.016, liquido="#b8501e", nivel=0.88)
    _asa(o, 0.043, 0.03, 0.115, "cristal", vuelo=0.036, r=0.007, n=5)
    _hielos(o, 3, 0.05, 0.09)
    _escarcha(o, 0.045, 0.14, "#a8301a")
    _en_borde(o, 0.045, 0.142, _rodaja, a=120, r=0.02)


@_bebida("copa_tinto_servida", "Copa de vino tinto servida", (0.095, 0.095, 0.225), "mesas servidas")
def copa_tinto_servida(o):
    _copa(o, 0.225, 0.095, 0.07, d_pie=0.08, tallo=0.42, liquido="vino_tinto", nivel=0.36)


@_bebida("copa_blanco_servida", "Copa de vino blanco servida", (0.08, 0.08, 0.205), "mesas servidas")
def copa_blanco_servida(o):
    _copa(o, 0.205, 0.08, 0.06, d_pie=0.072, tallo=0.45, liquido="vino_blanco", nivel=0.4)


@_bebida("copa_rosado_servida", "Copa de vino rosado servida", (0.08, 0.08, 0.205), "terrazas y club de playa")
def copa_rosado_servida(o):
    _copa(o, 0.205, 0.08, 0.06, d_pie=0.072, tallo=0.45, liquido="vino_rosado", nivel=0.4)


@_bebida("copa_espumoso_servida", "Flauta de espumoso servida", (0.07, 0.07, 0.23), "brindis")
def copa_espumoso_servida(o):
    _copa(o, 0.23, 0.058, 0.05, d_pie=0.07, tallo=0.42, forma="flauta", liquido="#f1e2a0", nivel=0.75)


@_bebida("copa_agua_servida", "Copa de agua servida", (0.085, 0.085, 0.17), "mesas servidas")
def copa_agua_servida(o):
    _copa(o, 0.17, 0.085, 0.076, tallo=0.3, forma="balon", liquido="agua", nivel=0.7)


@_bebida("tequila_derecho", "Tequila derecho con su sangrita", (0.11, 0.05, 0.085), "barra y sobremesa")
def tequila_derecho(o):
    with o.en(-0.03, 0, 0):
        _vaso(o, 0.085, 0.045, 0.036, seg=8, culo=0.012, liquido="#e3c478", nivel=0.8)
    with o.en(0.03, 0, 0):
        _vaso(o, 0.085, 0.045, 0.036, seg=8, culo=0.012, liquido="#b8281a", nivel=0.8)


@_bebida("mezcal_servido", "Mezcal con naranja y sal de gusano", (0.19, 0.12, 0.062), "barra, mezcalería y sobremesa")
def mezcal_servido(o):
    with o.en(-0.055, 0, 0):
        _vaso(o, 0.06, 0.058, 0.04, seg=10, culo=0.01, liquido="#eef0e6", nivel=0.7)
    with o.en(0.04, 0, 0):
        _plato(o, 0.11, 0.012, mat="loza", seg=12, color_="barro")
        for i in range(3):
            with o.en(-0.015 + i * 0.016, 0.008, 0.024, rz=20 * i - 20, ry=90):
                _gajo(o, 0.02, "naranja", "#f6c26a", ancho=50)
        with o.en(0.01, -0.03, 0.005):
            o.revolucion([(0.014, 0), (0.006, 0.006), (0, 0.008)], "mate", 6, "#b85a2a")


@_bebida("coco_frio", "Coco frío con popote", (0.17, 0.17, 0.26), "playa, alberca y club de playa", 320)
def coco_frio(o):
    o.revolucion([(0.03, 0), (0.07, 0.03), (0.085, 0.09), (0.07, 0.15), (0.045, 0.165), (0.035, 0.15), (0, 0.15)], "mate", 10, ["#5a7a2a", "#6a8a34", "#7a9a3c", "#8aa646", "#e8e0c8", "#f4f0e4", "#f4f0e4"])
    _popote(o, 0.01, 0.1, 0.16, "turquesa", incl=14)
    with o.en(-0.03, 0, 0.158, rz=30):
        o.esfera(0.012, "comida_brillo", 6, 4, "#d8284a")


@_bebida("carajillo", "Carajillo shakeado", (0.085, 0.085, 0.092), "sobremesa")
def carajillo(o):
    _vaso(o, 0.09, 0.085, 0.078, culo=0.014, liquido="#3a1e10", nivel=0.62)
    o.revolucion([(0.037, 0.06), (0.038, 0.068), (0, 0.07)], "mate", 10, "#c9a070")
    _hielos(o, 3, 0.05, 0.03, lado=0.026)


@_bebida("cafe_servido", "Café americano servido", (0.16, 0.16, 0.075), "sobremesa y desayunos", 520)
def cafe_servido(o):
    o.pon("plato_taza", 0, 0, 0)
    o.pon("taza_cafe", 0, 0, 0.008)
    o.revolucion([(0.036, 0.062), (0, 0.062)], "liquido", 10, "cafe")
    o.pon("cucharita_cafe", 0.055, -0.01, 0.012, rz=-35)


@_bebida("espresso_servido", "Espresso servido", (0.12, 0.12, 0.06), "sobremesa", 480)
def espresso_servido(o):
    o.pon("plato_espresso", 0, 0, 0)
    o.pon("taza_espresso", 0, 0, 0.007)
    o.revolucion([(0.024, 0.046), (0, 0.046)], "liquido", 8, "#6a3a1a")
    o.pon("cucharita_espresso", 0.042, -0.008, 0.01, rz=-35)


@_bebida("limonada", "Limonada con hierbabuena", (0.075, 0.075, 0.2), "alberca, playa y desayunos")
def limonada(o):
    _vaso(o, 0.15, 0.068, 0.062, liquido="#c8dc7a", nivel=0.9)
    _hielos(o, 4, 0.045, 0.08)
    with o.en(0, 0.01, 0.135):
        _hojas(o, 4, 0.028)
    _popote(o, -0.012, 0.02, 0.18, "#f6f3ea")


@_bebida("agua_jamaica", "Agua de jamaica", (0.085, 0.085, 0.16), "comidas mexicanas")
def agua_jamaica(o):
    _vaso(o, 0.16, 0.085, 0.06, liquido="#8a0f2a", nivel=0.85)
    _hielos(o, 4, 0.05, 0.09)


TRAGO = {"A": "cafe_servido", "B": "old_fashioned", "C": "margarita", "D": "copa_espumoso_servida", "E": "limonada", "F": "copa_agua_servida", "G": "espresso_servido"}


@conjunto("uso_trago", "Lo que uno se sirve: café, whisky, margarita, espumoso, limonada o agua", variantes="ABCDEFG", radio=8, donde="junto a la cafetera, la licorera o la hielera")
def uso_trago(c, var):
    c.pon(TRAGO[var])
