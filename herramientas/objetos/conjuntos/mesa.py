# RLR · Isla La Encantada — Ricardo López Reyero
# Conjuntos de la familia MESA: cómo se acomodan los objetos en cada puesto, centro de mesa, tramo de barra,
# estación de meseros y línea de cocina. Cada conjunto se exporta como un GLB y la web lo pone en cada ancla
# `conjunto` con su id (las anclas las declaran kit.py / arquitectura.py).
#
# Marcos locales (lo que significa el origen de cada conjunto):
#   puesto_*   origen = centro del plato; el comensal está en −Y viendo hacia +Y; el canto de la mesa queda en y = −0.215
#   centro_*   origen = centro de la mesa, sobre la cubierta; +X apunta al primer comensal
#   barra_*    origen = sobre la barra, en el canto del lado del cliente; +Y hacia el cantinero
#   repisa_*   origen = sobre la repisa, pegado al muro; +Y hacia el frente (quien mira)
import contextlib
import math

import lib
from lib import conjunto

_RLR = "Ricardo López Reyero"
Z_PLATO = 0.005          # el plato llano se asienta en el pozo del plato base


def _mano(c, var, id_, x, y, z=0.0, rz=0.0, giro=1.2, corre=0.0015, **k):
    """Puesto por una persona: el mismo lugar, corrido `corre` metros y girado `giro` grados a lo más. Sale de la letra y del objeto: siempre igual."""
    def azar(n):
        q = math.sin((ord(var) * 12.9898 + sum(map(ord, id_)) * 0.731 + n * 78.233 + x * 31.7)) * 43758.5453
        return 2 * (q - math.floor(q)) - 1
    c.pon(id_, x + corre * azar(1), y + corre * azar(2), z, rz=rz + giro * azar(3), **k)


@contextlib.contextmanager
def _lleno(por=1.55):
    """En la versión fina, las piezas de aquí adentro salen más sobrias (ver `sobrio` en familias/mesa_formas.py): un puesto de gala trae
    diecisiete cosas y en la mesa hay varios. En la mano, sola, cada pieza sigue siendo la más lisa."""
    if lib.FINO <= por:
        yield
        return
    antes = lib.FINO, lib._cache
    lib.FINO, lib._cache = por, lib._cache_fino.setdefault(por, {})
    try:
        yield
    finally:
        lib.FINO, lib._cache = antes


def _base(c, base="plato_base", plato="plato_llano"):
    if base:
        c.pon(base, 0, 0, 0)
    c.pon(plato, 0, 0, Z_PLATO if base else 0)
    return (Z_PLATO if base else 0)


def _cubiertos(c, var, entrada=True, sopa=True, pescado=False):
    """Tenedores a la izquierda, cuchillo y cuchara a la derecha, alineados por abajo a 2.5 cm del canto del plato."""
    pie = -0.138
    _mano(c, var, "tenedor_mesa", -0.186, pie + 0.1025, 0, rz=1.5)
    if entrada:
        _mano(c, var, "tenedor_ensalada", -0.216, pie + 0.09, 0, rz=1.0)
    if pescado:
        _mano(c, var, "tenedor_pescado", -0.246, pie + 0.0925, 0, rz=0.5)
    _mano(c, var, "cuchillo_mesa", 0.186, pie + 0.12, 0, rz=-1.0)
    x = 0.214
    if pescado:
        _mano(c, var, "cuchillo_pescado", x, pie + 0.1025, 0, rz=-0.5); x += 0.03
    if sopa:
        _mano(c, var, "cuchara_sopa", x + 0.004, pie + 0.0975, 0, rz=-1.5)


@conjunto("puesto_cena", "Puesto de cena", variantes="ABC", radio=30, esencial=True,
          donde="cada asiento de una mesa con mantel (cabe en mesas redondas de 1.10 m para cuatro)")
def puesto_cena(c, var):
    z = _base(c)
    _cubiertos(c, var, entrada=var != "C", sopa=var == "A")
    if var == "A":
        c.pon("servilleta_doblada", 0.004, -0.003, z + 0.0195, rz=5)
        _mano(c, var, "cuchara_postre", -0.02, 0.19, 0, rz=90)
    elif var == "B":
        c.pon("servilleta_piramide", 0, 0.005, z + 0.007)
    else:
        c.pon("servilleta_rollo", 0, 0, z + 0.006, rz=-20)
    c.pon("copa_agua", 0.115, 0.185, 0)
    c.pon("copa_tinto", 0.19, 0.14, 0)


@conjunto("puesto_gala", "Puesto de gala con plato de pan y tres copas", variantes="AB", radio=30, esencial=True,
          donde="mesas para dos, bancas y mesas largas (necesita 70 cm de ancho)")
def puesto_gala(c, var):
    with _lleno(1.55 if var == "B" else 1.577):                # con la carta y el pescado, B trae tres cosas más
        z = _base(c, base="plato_base_laton" if var == "B" else "plato_base", plato="plato_presentacion" if var == "B" else "plato_llano")
        _cubiertos(c, var, pescado=var == "B")
        if var == "A":
            c.pon("servilleta_piramide", 0, 0.005, z + 0.007)
        else:
            c.pon("servilleta_doblada", 0, 0, z + 0.0195, rz=0)
            c.pon("carta", 0.0, 0.0, z + 0.036, rz=-9, s=0.62)
        _mano(c, var, "tenedor_postre", 0.01, 0.185, 0, rz=-90)
        _mano(c, var, "cuchara_postre", -0.01, 0.212, 0, rz=90)
        c.pon("plato_pan", -0.225, 0.175, 0)
        c.pon("cuchillo_mantequilla", -0.215, 0.18, 0.014, rz=-55)
        c.pon("copa_agua", 0.125, 0.2, 0)
        c.pon("copa_tinto", 0.2, 0.155, 0)
        c.pon("copa_blanco", 0.265, 0.1, 0)


@conjunto("centro_mesa", "Centro de mesa", variantes="ABCD", radio=34, esencial=True,
          donde="centro de las mesas para cuatro o más (todo cabe en un círculo de 13 cm de radio)")
def centro_mesa(c, var):
    if var == "A":
        c.pon("vela_fanal", 0, 0, 0)
        c.pon("florero_mesa", -0.07, 0.065, 0, rz=40, s=0.8)
        _mano(c, var, "salero", 0.075, -0.035, 0, giro=70, corre=0.004); _mano(c, var, "pimentero", 0.085, 0.03, 0, giro=70, corre=0.004, s=0.8)
        c.pon("numero_mesa", -0.03, -0.1, 0, rz=205)
    elif var == "B":
        c.pon("florero_mesa", 0, 0, 0, rz=15)
        for a in (30, 150, 270):
            c.pon("vela_votiva", 0.09 * math.cos(math.radians(a)), 0.09 * math.sin(math.radians(a)), 0)
        _mano(c, var, "salero", -0.02, 0.105, 0, giro=70, corre=0.004); _mano(c, var, "pimentero", 0.03, 0.11, 0, giro=70, corre=0.004, s=0.8)
    elif var == "D":                                           # mesa apartada
        c.pon("vela_fanal", 0, 0, 0)
        c.pon("letrero_reservado", 0.0, -0.1, 0, rz=180); c.pon("letrero_reservado", 0.0, 0.1, 0)
        _mano(c, var, "salero", 0.1, -0.02, 0, giro=70, corre=0.004); _mano(c, var, "pimentero", 0.1, 0.04, 0, giro=70, corre=0.004, s=0.8)
    else:
        c.pon("candelabro", 0, 0, 0, s=0.9)
        c.pon("aceitera", 0.0, 0.085, 0, rz=10, s=0.85)
        _mano(c, var, "salero", -0.085, -0.03, 0, giro=70, corre=0.004); _mano(c, var, "pimentero", 0.08, -0.04, 0, giro=70, corre=0.004, s=0.8)
        c.pon("numero_mesa", 0.0, -0.105, 0, rz=170)


@conjunto("centro_lineal", "Centro de mesa para dos", variantes="AB", radio=34, esencial=True,
          donde="mesas para dos: los comensales quedan en ±X y el centro se acomoda a lo largo de Y")
def centro_lineal(c, var):
    c.pon("vela_votiva", 0, 0, 0)
    if var == "A":
        c.pon("florero_mesa", 0, 0.125, 0, rz=30, s=0.85)
        _mano(c, var, "salero", -0.012, -0.11, 0, giro=70, corre=0.004); _mano(c, var, "pimentero", 0.014, -0.155, 0, giro=70, corre=0.004, s=0.8)
    else:
        c.pon("vela_votiva", 0, 0.1, 0); c.pon("vela_votiva", 0, -0.1, 0)
        _mano(c, var, "salero", 0.0, 0.18, 0, giro=70, corre=0.004); _mano(c, var, "pimentero", 0.0, -0.185, 0, giro=70, corre=0.004, s=0.8)
        c.pon("numero_mesa", 0, 0.25, 0, rz=0)


# ── Mesas servidas ──────────────────────────────────────────────────────────────────────────────────────
#  variante → (platillo, bebida, cubiertos: «lados» = sobre el mantel, «carne», «sopa», «palillos»). El platillo y la bebida sólo apartan su lugar:
#  los dibujan capa_platillos.js y capa_bebidas.js, que además los varían según la hora. Por eso los cubiertos van a los lados, no dentro del plato.
SERVIDOS = {
    "A": ("mole_pato", "copa_tinto_servida", "lados"), "B": ("rib_eye", "copa_tinto_servida", "carne"),
    "C": ("ceviche_corvina", "copa_blanco_servida", "lados"), "D": ("tacos_camaron_pastor", "margarita", "lados"),
    "E": ("pasta_tartufo", "copa_blanco_servida", "lados"), "F": ("burger_wagyu", "cerveza_servida", "lados"),
    "G": ("sushi_omakase", "copa_blanco_servida", "palillos"), "H": ("chile_nogada", "copa_tinto_servida", "lados"),
    "I": ("pulpo_olivo", "copa_rosado_servida", "lados"), "J": ("enchiladas_suizas", "agua_jamaica", "lados"),
    "K": ("risotto", "copa_blanco_servida", "lados"), "L": ("lomo_saltado", "cerveza_servida", "lados"),
    "M": ("costillas_bbq", "cerveza_servida", "lados"), "N": ("tiradito", "copa_blanco_servida", "lados"),
    "O": ("carpaccio", "copa_tinto_servida", "lados"), "P": ("ramen", "agua_jamaica", "palillos"),
    "Q": ("lobster_roll", "copa_espumoso_servida", "lados"), "R": ("causa", "copa_blanco_servida", "lados"),
    "S": ("ensalada_griega", "copa_rosado_servida", "lados"), "T": ("sopa_tortilla", "tequila_derecho", "sopa"),
    "U": ("pozole", "cerveza_servida", "sopa"), "V": ("tacos_rib_eye_tuetano", "copa_tinto_servida", "lados"),
}


def _en_uso(c, var, modo):
    if modo == "sopa":
        _mano(c, var, "cuchara_consome", 0.19, -0.02, 0, rz=-2, giro=4, corre=0.006)
        _mano(c, var, "plato_limones", -0.22, 0.08, 0, giro=40, corre=0.006)
    elif modo == "palillos":
        _mano(c, var, "palillos", 0.205, -0.03, 0, giro=4, corre=0.006)
        _mano(c, var, "tenedor_mesa", -0.2, -0.035, 0, rz=3, giro=4, corre=0.006)
        _mano(c, var, "ramekin", 0.03, 0.2, 0, s=0.8, giro=40, corre=0.006)
    else:
        _mano(c, var, "tenedor_mesa", -0.2, -0.035, 0, rz=3, giro=4, corre=0.006)
        _mano(c, var, "cuchillo_carne" if modo == "carne" else "cuchillo_mesa", 0.204, -0.02, 0, rz=-3, giro=4, corre=0.006)


@conjunto("puesto_servido", "Puesto servido: platillo, cubiertos en uso y copas a medias", variantes="ABCDEFGHIJKLMNOPQRSTUV", radio=26, esencial=True,
          donde="asientos de las mesas que están comiendo (la web reparte los platillos por posición)")
def puesto_servido(c, var):
    plato, bebida, modo = SERVIDOS[var]
    c.pon(plato, 0, 0, 0, rz=(ord(var) * 37) % 360 if plato not in ("sushi_omakase", "tacos_camaron_pastor", "burger_wagyu") else 0)
    _en_uso(c, var, modo)
    c.pon("copa_agua_servida", 0.105 if modo != "palillos" else 0.13, 0.2, 0)
    c.pon(bebida, 0.2, 0.15, 0)


@conjunto("puesto_postre", "Puesto de sobremesa: postre y café", variantes="ABCD", radio=26, esencial=True,
          donde="asientos de las mesas que ya pidieron la cuenta")
def puesto_postre(c, var):
    postre, cafe, cub = {"A": ("pastel_chocolate", "cafe_servido", "tenedor_postre"), "B": ("flan", "espresso_servido", "cuchara_postre"),
                         "C": ("helado", "carajillo", "cuchara_postre"), "D": ("churros", "cafe_servido", None)}[var]
    c.pon(postre, 0, 0, 0, rz=20)
    if cub:
        _mano(c, var, cub, 0.165, -0.03, 0, rz=-6, giro=7, corre=0.006)
    c.pon(cafe, 0.175, 0.13, 0, rz=30)
    c.pon("copa_agua_servida", 0.06, 0.2, 0)
    _mano(c, var, "servilleta_usada", -0.2, 0.01, 0, rz=20, giro=60, corre=0.01)


@conjunto("puesto_casual", "Puesto informal sobre madera", variantes="ABCD", radio=26, esencial=True,
          donde="asientos de mesas sin mantel: terrazas, alberca y bar de playa")
def puesto_casual(c, var):
    if var == "A":
        c.pon("mantel_individual", 0, 0, 0)
        c.pon("rollo_cubiertos", 0.0, 0.0, 0.004, rz=-30)
        c.pon("vaso_agua", 0.12, 0.15, 0)
    elif var in "CD":                                          # ya con su plato (los yates reparten las cuatro; villas y club piden A o B por su letra)
        c.pon("mantel_individual" if var == "C" else "mantel_individual_cuero", 0, 0, 0)
        c.pon("ceviche_acapulco" if var == "C" else "langosta", 0, 0, 0.004)
        _mano(c, var, "tenedor_mesa", -0.2, -0.02, 0, giro=3, corre=0.004); _mano(c, var, "cuchillo_mesa", 0.2, -0.02, 0, giro=3, corre=0.004)
        c.pon("limonada" if var == "C" else "copa_blanco_servida", 0.18, 0.17, 0)
    else:
        c.pon("mantel_individual_cuero", 0, 0.0, 0)
        c.pon("servilleta_doblada", 0, 0, 0.003, rz=0)
        c.pon("tenedor_mesa", -0.085, 0, 0.003); c.pon("cuchillo_mesa", 0.085, 0.015, 0.003)
        c.pon("copa_agua", 0.15, 0.2, 0)


@conjunto("puesto_servido_casual", "Puesto informal servido", variantes="ABCDEF", radio=26, esencial=True,
          donde="mesas sin mantel que están comiendo: terrazas, alberca y bar de playa")
def puesto_servido_casual(c, var):
    plato, bebida = {"A": ("burger_wagyu", "cerveza_servida"), "B": ("tacos_camaron_pastor", "michelada"), "C": ("ceviche_acapulco", "limonada"),
                     "D": ("club_sandwich", "coco_frio"), "E": ("coctel_camaron", "paloma"), "F": ("tostadas_atun", "mojito")}[var]
    c.pon("mantel_individual", 0, 0, 0)
    c.pon(plato, 0, 0, 0.004)
    _mano(c, var, "rollo_cubiertos", -0.2, 0.0, 0, rz=4, giro=5, corre=0.004)
    c.pon("portavasos", 0.175, 0.17, 0)
    c.pon(bebida, 0.175, 0.17, 0.0035)


@conjunto("centro_servido", "Centro de mesa servida", variantes="ABCD", radio=30, esencial=True,
          donde="centro de las mesas para cuatro que están comiendo")
def centro_servido(c, var):
    if var == "A":                                             # pan, vino y agua
        c.pon("panera", 0.0, 0.08, 0, rz=30, s=0.85)
        c.pon("botella_vino_tinto", -0.12, -0.06, 0, rz=200)
        c.pon("botella_agua_mesa", 0.12, -0.07, 0, rz=140)
        c.pon("vela_votiva", 0.0, -0.05, 0)
        _mano(c, var, "salero", -0.16, 0.05, 0, giro=70, corre=0.004); _mano(c, var, "pimentero", -0.13, 0.1, 0, giro=70, corre=0.004, s=0.8)
    elif var == "B":                                           # a la mexicana
        c.pon("guacamole", 0.02, 0.1, 0, rz=30, s=0.8)
        c.pon("salsas_mesa", 0.02, -0.12, 0, rz=8)
        c.pon("canasta_totopos", -0.17, 0.0, 0, rz=90, s=0.7)
        c.pon("vela_votiva", 0.16, 0.0, 0)
        c.pon("botella_salsa", 0.2, 0.09, 0, rz=60)
    elif var == "D":                                           # paella al centro, para compartir
        c.pon("paella", 0.0, 0.0, 0.0, rz=35, s=0.85)
        c.pon("cuchara_servir", 0.06, -0.02, 0.03, rz=120, rx=-8)
    else:                                                      # de celebración
        c.pon("cubitera", 0.0, 0.03, 0, rz=30, s=0.9)
        c.pon("vela_votiva", -0.15, -0.09, 0); c.pon("vela_votiva", 0.15, -0.09, 0)
        c.pon("mentas", 0.0, -0.16, 0)


@conjunto("centro_servido_dos", "Centro de mesa servida para dos", variantes="AB", radio=30, esencial=True,
          donde="mesas para dos que están comiendo: los comensales en ±X, el centro a lo largo de Y")
def centro_servido_dos(c, var):
    c.pon("vela_votiva", 0, 0.0, 0)
    if var == "A":
        c.pon("panera", 0.0, 0.24, 0, rz=90, s=0.75)
        c.pon("botella_vino_tinto", 0.0, -0.15, 0, rz=250)
        c.pon("botella_agua_mesa", 0.02, -0.27, 0, rz=100)
    else:
        c.pon("guacamole", 0.0, 0.2, 0, s=0.8)
        c.pon("salsas_mesa", 0.0, -0.2, 0, rz=90)


@conjunto("centro_cuenta", "Centro de mesa con la cuenta", variantes="AB", radio=30, esencial=True,
          donde="mesas que ya pidieron la cuenta (A: para cuatro; B: para dos); +X apunta a quien paga")
def centro_cuenta(c, var):
    if var == "A":
        c.pon("vela_fanal", 0, 0, 0)
        c.pon("portacuentas", 0.19, 0.0, 0, rz=-80)
        c.pon("mentas", 0.04, 0.13, 0)
        c.pon("terminal_cobro", 0.06, -0.15, 0, rz=-60)
        c.pon("botella_agua_mesa", -0.13, 0.05, 0)
        c.pon("servilleta_usada", -0.1, -0.12, 0, rz=50)
    else:
        c.pon("vela_votiva", 0, 0, 0)
        c.pon("portacuentas", 0.02, 0.17, 0, rz=-70)
        c.pon("mentas", 0.0, -0.13, 0)
        c.pon("terminal_cobro", -0.01, -0.27, 0, rz=80)


@conjunto("centro_casual", "Centro de mesa informal", variantes="ABC", radio=30, esencial=True,
          donde="centro de mesas sin mantel: terrazas, alberca y bar de playa")
def centro_casual(c, var):
    if var == "A":
        c.pon("vela_votiva", 0, 0, 0)
        c.pon("botella_salsa", 0.07, 0.04, 0, rz=30)
        _mano(c, var, "salero", -0.06, 0.05, 0, giro=70, corre=0.004); _mano(c, var, "pimentero", -0.07, -0.02, 0, giro=70, corre=0.004, s=0.8)
        c.pon("servilletero_barra", 0.0, -0.12, 0, s=0.7)
    elif var == "B":
        c.pon("cubeta_cervezas", 0, 0.02, 0, s=0.85)
        c.pon("plato_limones", 0.0, -0.17, 0)
        c.pon("botanero", 0.09, 0.18, 0, rz=90, s=0.85)
    else:
        c.pon("florero_mesa", 0, 0.02, 0)
        c.pon("vela_votiva", 0.1, -0.06, 0)
        _mano(c, var, "salero", -0.09, -0.04, 0, giro=70, corre=0.004); _mano(c, var, "pimentero", -0.05, -0.09, 0, giro=70, corre=0.004, s=0.8)


# ── Barras ──────────────────────────────────────────────────────────────────────────────────────────────
def _trago(c, id_, x=0.0, y=0.15):
    c.pon(id_, x, y, 0, rz=(x * 900) % 60)                      # la bebida trae su portavasos o su servilleta (data/bebidas.json)


@conjunto("barra_puesto", "Puesto de barra", variantes="ABCDEFGHI", radio=22,
          donde="frente a cada banco de la barra del restaurante; origen en el canto del lado del cliente, +Y hacia el cantinero (ocupa 30 cm de fondo)")
def barra_puesto(c, var):
    if var == "A":
        _trago(c, "old_fashioned"); c.pon("botanero", 0.17, 0.2, 0)
    elif var == "B":
        _trago(c, "margarita"); c.pon("carta", -0.22, 0.17, 0, rz=12, s=0.8)
    elif var == "C":
        _trago(c, "cerveza_servida"); c.pon("plato_limones", 0.17, 0.2, 0)
    elif var == "D":
        _trago(c, "martini"); c.pon("botanero", -0.18, 0.2, 0)
    elif var == "E":                                           # quien cena en la barra
        c.pon("mantel_individual_cuero", 0, 0.17, 0)
        c.pon("carpaccio", 0.02, 0.17, 0.003, s=0.9)
        c.pon("rollo_cubiertos", -0.18, 0.17, 0.003, rz=0, s=0.9)
        c.pon("copa_agua_servida", 0.2, 0.26, 0)
    elif var == "F":                                           # pareja
        _trago(c, "negroni", -0.12); _trago(c, "mojito", 0.12, 0.18); c.pon("botanero", 0.0, 0.24, 0)
    elif var == "G":
        _trago(c, "copa_tinto_servida", -0.1); _trago(c, "copa_blanco_servida", 0.1, 0.2)
    elif var == "H":
        c.pon("mezcal_servido", 0.02, 0.16, 0); c.pon("portavasos", -0.2, 0.14, 0)
    else:                                                      # libre, lista para el siguiente
        c.pon("portavasos", 0, 0.15, 0); c.pon("carta", 0.2, 0.17, 0, rz=-10, s=0.8)


@conjunto("barra_puesto_playa", "Puesto de barra de playa", variantes="ABCDEF", radio=22,
          donde="frente a cada banco de los bares de alberca y playa; mismo marco que barra_puesto")
def barra_puesto_playa(c, var):
    if var == "A":
        _trago(c, "paloma"); c.pon("botanero", 0.17, 0.2, 0)
    elif var == "B":
        _trago(c, "michelada", 0.2, 0.17); c.pon("tostadas_atun", 0.0, 0.16, 0, s=0.9); c.pon("plato_limones", -0.22, 0.2, 0, s=0.9)
    elif var == "C":
        _trago(c, "coco_frio", -0.15, 0.18); c.pon("tacos_camaron_pastor", 0.1, 0.15, 0, s=0.9)
    elif var == "D":
        _trago(c, "mojito", -0.1); _trago(c, "limonada", 0.12, 0.2)
    elif var == "E":
        c.pon("cubeta_cervezas", 0, 0.18, 0, s=0.8); c.pon("plato_limones", 0.2, 0.14, 0, s=0.9)
    else:
        _trago(c, "margarita", -0.1); c.pon("guacamole", 0.14, 0.18, 0, s=0.75)


@conjunto("barra_estacion", "Estación del cantinero", variantes="ABCD", radio=22,
          donde="sobre la barra del lado de trabajo; origen al centro de un tramo de 1.1 × 0.5 m, +Y hacia el cantinero")
def barra_estacion(c, var):
    if var == "A":                                             # coctelería
        c.pon("tapete_barra", 0, 0.15, 0)
        c.pon("coctelera", -0.135, 0.158, 0.011); c.pon("jigger", -0.035, 0.135, 0.011); c.pon("vaso_mezclador", 0.1, 0.152, 0.011)
        c.pon("tabla_bar", -0.4, 0.04, 0, rz=4)
        c.pon("caja_guarniciones", 0.22, -0.13, 0)
        c.pon("colador_coctel", 0.33, 0.13, 0, rz=70)
        c.pon("botella_amargo", 0.47, 0.1, 0, rz=150); c.pon("mortero_bar", 0.5, -0.02, 0)
        for i, b in enumerate(("botella_ginebra", "botella_tequila_blanco", "botella_licor_naranja")):
            c.pon(b, -0.42 + i * 0.12, -0.17 + 0.012 * (i % 2), 0, rz=(168, 187, 176)[i])
    elif var == "B":                                           # café
        c.pon("maquina_espresso", -0.17, 0.0, 0)
        c.pon("molino_cafe", 0.38, 0.0, 0, rz=180)
        c.pon("azucarera", 0.52, 0.17, 0)
    elif var == "C":                                           # licuados, jugos y hielo
        c.pon("licuadora", -0.4, -0.02, 0, rz=180)
        c.pon("frutero_citricos", -0.08, -0.04, 0)
        c.pon("exprimidor", 0.05, 0.185, 0, rz=-96)
        c.pon("hielera", 0.42, 0.02, 0)
        c.pon("popotero", 0.24, -0.15, 0)
        c.pon("botella_ron", 0.2, 0.1, 0, rz=160); c.pon("botella_tequila_reposado", 0.3, 0.17, 0, rz=200)
        c.pon("pala_hielo", 0.45, 0.2, 0, rz=60)
    else:                                                      # barril
        c.pon("torre_cerveza", 0, -0.02, 0, rz=180)
        for i in range(5):
            _mano(c, var, "vaso_cervecero" if i < 3 else "tarro_cerveza", 0.3 + (i % 3) * 0.1, -0.12 + (i // 3) * 0.14, 0, giro=35, corre=0.006)
        c.pon("servilletero_barra", -0.38, 0.0, 0, rz=180)


@conjunto("barra_exhibidor", "Exhibidor de barra con botellas de reserva", variantes="AB", radio=28,
          donde="al centro de barras muy anchas: islote de dos niveles con las mejores botellas")
def barra_exhibidor(c, var):
    c.cilindro(0.5, 0.1, "madera_obj", 20, "nogal", bisel=0.008)
    with c.en(0, 0, 0.1):
        c.cilindro(0.27, 0.16, "madera_obj", 16, "nogal", bisel=0.008)
    bots = ("botella_tequila_anejo", "botella_mezcal_ancestral", "botella_whisky", "botella_tequila_reposado", "botella_ron", "botella_espumoso",
            "botella_mezcal", "botella_ginebra", "botella_vino_tinto", "botella_tequila_blanco")
    for i in range(10):
        a = i * 2 * math.pi / 10
        c.pon(bots[(i + (3 if var == "B" else 0)) % 10], 0.385 * math.cos(a), 0.385 * math.sin(a), 0.1, rz=math.degrees(a) - 90)
    if var == "A":
        c.pon("cubitera", 0, 0, 0.26, s=1.0)
    else:
        c.pon("frutero_citricos", 0, 0, 0.26, s=1.3)
        c.pon("vela_votiva", 0.2, 0.0, 0.26); c.pon("vela_votiva", -0.2, 0.0, 0.26)


REPISAS = {
    "A": ("tequila_blanco", "tequila_reposado", "tequila_anejo", "mezcal", "mezcal_ancestral", "tequila_blanco", "mezcal", "tequila_reposado", "tequila_anejo"),
    "B": ("whisky", "whisky", "ron", "ron", "ginebra", "vodka", "ginebra", "whisky", "vodka"),
    "C": ("vino_tinto", "vino_tinto", "vino_blanco", "vino_rosado", "espumoso", "vino_tinto", "vino_blanco", "espumoso", "vino_tinto"),
    "D": ("licor_naranja", "licor_cafe", "amargo", "licor_naranja", "ron", "licor_cafe", "tequila_anejo", "ginebra", "amargo"),
}


@conjunto("repisa_botellas", "Tramo de repisa de contrabarra (1 m)", variantes="ABCDEF", radio=30,
          donde="cada metro de repisa de la contrabarra; origen sobre la repisa, al centro del tramo; +Y es el frente")
def repisa_botellas(c, var):
    if var in REPISAS:
        for i, b in enumerate(REPISAS[var]):
            c.pon("botella_" + b, -0.44 + i * 0.11, 0.0 + 0.012 * (i % 2), 0, rz=((i * 23) % 40 - 20) * 0.45, ligero=True)          # etiquetas al frente, casi
    elif var == "E":                                           # cristalería limpia
        for i in range(10):
            c.pon(("copa_tinto", "copa_martini", "copa_flauta", "copa_cognac")[(i // 2) % 4 if i < 8 else 0], -0.42 + (i % 5) * 0.2 + (0.1 if i >= 5 else 0) * 0, -0.05 + (i // 5) * 0.1, 0, ligero=True)
    else:
        for i in range(8):
            c.pon("vaso_old_fashioned" if i < 5 else "vaso_highball", -0.42 + (i % 5) * 0.1 + (i // 5) * 0.03, -0.05 + (i // 5) * 0.1, 0, ligero=True)
        c.pon("decantador", 0.3, 0.0, 0, ligero=True)


@conjunto("cava_tramo", "Tramo de cava: botellas acostadas", variantes="AB", radio=18,
          donde="cada metro de repisa de la cava; origen al fondo de la repisa, +Y hacia quien mira (las botellas asoman el cuello)")
def cava_tramo(c, var):
    orden = ("vino_tinto", "vino_tinto", "vino_blanco", "vino_tinto", "espumoso", "vino_rosado", "vino_tinto", "vino_blanco", "vino_tinto")
    for i in range(9):
        b = orden[(i + (4 if var == "B" else 0)) % 9]
        c.pon("botella_" + b, -0.44 + i * 0.11, 0.004, 0.046, rx=-90, ry=(i * 47) % 360, ligero=True)


# ── Servicio y cocina ───────────────────────────────────────────────────────────────────────────────────
@conjunto("estacion_meseros", "Estación de meseros", variantes="AB", radio=24,
          donde="sobre el aparador de servicio (1.5 × 0.5 m); origen al centro de la cubierta, +Y al frente")
def estacion_meseros(c, var):
    c.pon("pila_platos", -0.56, -0.04, 0)
    c.pon("pila_servilletas", -0.3, 0.08, 0)
    if var == "A":
        for i in range(3):
            c.pon("rollo_cubiertos", -0.12 + i * 0.06, 0.05 + 0.006 * (i % 2), 0, rz=(2, -3, 5)[i])
        c.pon("jarra_agua", 0.12, -0.16, 0, rz=60)
        c.pon("botella_agua_mesa", -0.01, -0.165, 0); c.pon("botella_vino_tinto", -0.105, -0.17, 0, rz=170)
        c.pon("charola_redonda", 0.28, 0.1, 0)
        c.pon("copa_agua", 0.22, 0.12, 0.007, ligero=True); c.pon("copa_agua", 0.33, 0.14, 0.007, ligero=True); c.pon("copa_tinto", 0.29, 0.03, 0.007, ligero=True)
        c.pon("pantalla_pos", 0.56, -0.08, 0, rz=-12)
        c.pon("terminal_cobro", 0.58, 0.16, 0, rz=-70)
    else:
        c.pon("cafetera", -0.1, -0.1, 0, rz=20); c.pon("tetera", -0.1, 0.02, 0, rz=200, s=0.9)
        c.pon("charola_plata", 0.27, 0.04, 0)
        for i in range(4):
            c.pon("taza_cafe", 0.15 + (i % 2) * 0.12, -0.02 + (i // 2) * 0.11, 0.008, rz=40 * i, ligero=True)
        c.pon("azucarera", 0.41, 0.0, 0.008); c.pon("cremera", 0.41, 0.1, 0.008)
        c.pon("decantador", 0.64, -0.145, 0)
        c.pon("carta", 0.635, 0.105, 0, rz=3, s=0.85); c.pon("carta", 0.638, 0.108, 0.0087, rz=-2, s=0.85)
        c.pon("mentas", -0.09, 0.15, 0)


@conjunto("cocina_trompo", "Cocina a la vista: trompo de pastor", radio=30,
          donde="extremo de la barra caliente; origen al centro de un tramo de 1.4 × 0.78 m, +Y hacia el salón")
def cocina_trompo(c, var):
    c.pon("trompo_pastor", -0.3, -0.05, 0)
    c.pon("molcajete", 0.3, 0.14, 0)
    c.pon("tortillero", 0.35, -0.17, 0)
    c.pon("plato_limones", 0.0, 0.26, 0)
    c.pon("cuchillo_chef", 0.05, 0.1, 0, rz=70)


@conjunto("cocina_fuegos", "Cocina a la vista: fuegos", radio=30, donde="barra caliente; mismo marco que cocina_trompo")
def cocina_fuegos(c, var):
    c.pon("parrilla_fuegos", -0.1, 0, 0)
    c.pon("sarten", -0.29, 0.14, 0.0655, rz=-80)           # todo asienta sobre el hierro de la rejilla, no adentro
    c.pon("olla", 0.09, -0.14, 0.0655)
    c.pon("cacerola_cobre", 0.09, 0.14, 0.0655, rz=62)          # los mangos, hacia afuera y sin estorbarse
    c.pon("sarten_hierro", -0.29, -0.14, 0.0695, rz=-58)
    c.pon("pinzas_cocina", 0.42, 0.18, 0, rz=20)
    c.pon("cucharon", 0.5, 0.0, 0, rz=-10)
    c.pon("trapo_cocina", 0.55, -0.22, 0, rz=8)


@conjunto("cocina_plancha", "Cocina a la vista: plancha", radio=30, donde="barra caliente; mismo marco que cocina_trompo")
def cocina_plancha(c, var):
    c.pon("plancha", -0.28, 0, 0)
    c.pon("insertos_cocina", 0.44, 0.02, 0, rz=90)
    c.pon("pinzas_cocina", 0.14, 0.2, 0, rz=-15)
    c.pon("botella_salsa", 0.16, -0.25, 0); c.pon("aceitera", 0.2, -0.05, 0, rz=90, s=0.9)


@conjunto("cocina_comal", "Cocina a la vista: comal y tortillas", radio=30, donde="barra caliente; mismo marco que cocina_trompo")
def cocina_comal(c, var):
    c.pon("comal", -0.34, 0.0, 0)
    c.pon("prensa_tortillas", 0.14, 0.14, 0, rz=180)
    c.pon("tortillero", 0.18, -0.2, 0)
    c.pon("olla_barro", 0.5, -0.06, 0, rz=120)
    c.pon("salsas_mesa", 0.45, 0.28, 0)


@conjunto("cocina_prep", "Cocina a la vista: mesa de preparación", radio=30, donde="barra fría; mismo marco que cocina_trompo (los cuchillos van al muro de atrás)")
def cocina_prep(c, var):
    c.pon("tabla_cortar", -0.325, 0.1, 0)
    c.pon("tazon_acero", 0.1, 0.14, 0)
    c.pon("batidor", 0.16, 0.14, 0.1, rx=40, rz=40)
    c.pon("canasta_verduras", 0.46, 0.06, 0, rz=10)
    c.pon("especiero", 0.2, -0.28, 0)
    c.pon("frutero_citricos", -0.3, -0.24, 0)
    c.pon("trapo_cocina", -0.642, 0.26, 0, rz=-2)
    c.pon("bloque_cuchillos", -0.3, -0.385, 0.2)


@conjunto("cocina_pase", "Pase de cocina: platos listos para salir", variantes="ABC", radio=30,
          donde="sobre la barra del pase; origen al centro de un tramo de 1.6 × 0.4 m, +Y hacia el salón")
def cocina_pase(c, var):
    a, b = {"A": ("mole_pato", "rib_eye"), "B": ("tacos_camaron_pastor", "enchiladas_suizas"), "C": ("pulpo_olivo", "ceviche_corvina")}[var]
    c.pon(a, -0.25, 0.0, 0, rz=20)
    c.pon(b, 0.22, 0.0, 0, rz=-15)
    c.pon("lampara_calor", -0.02, -0.12, 0)
    c.pon("timbre", 0.52, 0.08, 0)
    c.pon("pincho_comandas", -0.55, 0.05, 0)
    if var == "A":
        c.pon("cloche", 0.22, 0.0, 0.014)
    if var != "B":
        c.pon("trapo_cocina", 0.6, -0.08, 0, rz=80, s=0.8)


@conjunto("puesto_desayuno", "Puesto de desayuno servido", variantes="ABCD", radio=26, esencial=True,
          donde="asientos de las mesas por la mañana (mismo marco que puesto_cena)")
def puesto_desayuno(c, var):
    plato = {"A": "huevos_rancheros", "B": "chilaquiles", "C": "hot_cakes_elote", "D": "plato_fruta"}[var]
    c.pon(plato, 0, 0, 0, rz=15)
    _mano(c, var, "tenedor_mesa", -0.194, -0.035, 0, rz=3, giro=4, corre=0.004); _mano(c, var, "cuchillo_mesa", 0.194, -0.02, 0, rz=-2, giro=4, corre=0.004)
    c.pon("cafe_servido", 0.17, 0.15, 0, rz=30)
    c.pon("limonada" if var in "AB" else "copa_agua_servida", 0.19, 0.26, 0)
    _mano(c, var, "servilleta_doblada", -0.272, -0.03, 0, rz=3, giro=6, corre=0.004, s=0.9)


@conjunto("servicio_junto_mesa", "Cubitera de pie junto a la mesa", variantes="A", radio=26,
          donde="en el piso, a 70 cm de una mesa que celebra")
def servicio_junto_mesa(c, var):
    c.pon("cubitera_pie", 0, 0, 0)


@conjunto("entrada_restaurante", "Pizarra de especiales a la entrada", variantes="A", radio=30,
          donde="en el piso, a un lado de la puerta del restaurante o del bar de playa; +Y es el frente")
def entrada_restaurante(c, var):
    c.pon("pizarra_especiales", 0, 0, 0)
