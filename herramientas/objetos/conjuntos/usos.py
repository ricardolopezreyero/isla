# RLR · Isla La Encantada — Ricardo López Reyero
# Conjuntos de la familia USOS: las piezas que sólo aparecen cuando alguien abre, prende o sirve algo (la puerta de
# la caja fuerte, el disco que gira, la taza recién servida). Las coloca
# web/mundo/js/objetos/capa_usos.js según su tabla (usos_tabla.js); ningún edificio las declara como ancla.
#   python3 herramientas/objetos/fabrica_objetos.py --familia usos
#
# Marco local: EL MISMO del conjunto u objeto sobre el que se abren (la caja fuerte, el tocadiscos…), así caen en su
# lugar sin más cuentas. Lo que se mueve va en su propio conjunto: el hueco por un lado, el cajón o la puerta por otro.
# Los cajones y las puertas de los muebles NO van aquí: los abre web/mundo/js/objetos/cajones.js y su contenido está en
# herramientas/objetos/contenido_cajones.py.
from familias.habitacion import cara
from familias.villa import ATLAS as VILLA
from lib import circulo, conjunto

_RLR = "Ricardo López Reyero"


def _losa(c, x0, x1, y0, y1, z0, z1, mat, col=None, r=0.0):
    """Caja por sus seis límites (la primitiva `caja` se da centrada y apoyada)."""
    with c.en((x0 + x1) / 2, (y0 + y1) / 2, z0):
        c.caja(x1 - x0, y1 - y0, z1 - z0, mat, col, r=r)


def _hueco(c, x0, x1, z0, z1, y, fondo, mat, col=None, g=0.004):
    """El interior de un mueble: piso, techo, costados y fondo, vistos desde el frente (que está en `y` y ve a +Y)."""
    a, b = y - fondo, y - 0.0015
    _losa(c, x0 - g, x1 + g, a - g, a, z0 - g, z1 + g, mat, col)
    _losa(c, x0 - g, x0, a, b, z0 - g, z1 + g, mat, col); _losa(c, x1, x1 + g, a, b, z0 - g, z1 + g, mat, col)
    _losa(c, x0, x1, a, b, z0 - g, z0, mat, col); _losa(c, x0, x1, a, b, z1, z1 + g, mat, col)


@conjunto("uso_caja_hueco", "Interior de la caja fuerte", variantes="AB", radio=6, donde="aparece al abrir la caja fuerte")
def uso_caja_hueco(c, var):
    x0, x1, z0, z1, y = -0.180, 0.180, 0.026, 0.204, 0.185
    _hueco(c, x0, x1, z0, z1, y, 0.31, "textil", "#2f5561")
    _losa(c, x0, x1, y - 0.30, y - 0.03, 0.118, 0.123, "textil", "#386673")
    c.pon("villa_relojes_caja", -0.06, 0.03, z0, s=0.62, rz=0)
    for i, col in enumerate(("#1f3a5a", "#6b1f2a")):                  # pasaportes sobre la repisa
        with c.en(-0.08 + 0.012 * i, 0.075 - 0.01 * i, 0.123 + 0.006 * i, rz=8 - 14 * i):
            c.caja(0.088, 0.125, 0.005, "cuero", col, r=0.001)
    if var == "A":
        with c.en(0.075, 0.08, 0.123, rz=-6):
            c.caja(0.11, 0.075, 0.014, "papel", "#efe6d2"); c.caja(0.024, 0.077, 0.0146, "papel", "#c4643f")
    else:
        c.pon("lentes_sol", 0.075, 0.09, 0.123, rz=6, s=0.8)


@conjunto("uso_caja_puerta", "Puerta de la caja fuerte", radio=6, donde="gira al abrir la caja fuerte")
def uso_caja_puerta(c, var):
    _losa(c, -0.196, 0.196, 0.160, 0.1845, 0.014, 0.216, "satinado", "#3d4146", r=0.003); _losa(c, -0.172, 0.172, 0.150, 0.160, 0.034, 0.196, "acero_cepillado")
    for zz in (0.07, 0.16):
        with c.en(0.172, 0.155, zz, ry=90):
            c.cilindro(0.006, 0.014, "acero_pulido", 8)
    cara(c, "telefono", 0.070, 0.092, x=-0.08, y=0.1850, z=0.055)
    _losa(c, -0.121, -0.039, 0.1845, 0.1860, 0.158, 0.184, "luz_pantalla", "#a8f0c8")
    with c.en(0.09, 0.1845, 0.115, rx=-90, rz=0):
        c.revolucion([(0.030, 0), (0.028, 0.003), (0.013, 0.004), (0.012, 0.001)], "acero_cepillado", 14); c.caja(0.075, 0.012, 0.012, "acero_pulido", r=0.003)


# ── La regadera ─────────────────────────────────────────────────────────────────────
@conjunto("uso_regadera", "Regadera de cobre", radio=6, donde="aparece sobre la planta que alguien riega; origen en la roseta, el cuerpo hacia +X")
def uso_regadera(c, var):
    with c.en(0.31, 0, -0.215):                                       # así el origen queda en la roseta, que es de donde cae el agua y sobre lo que se inclina
        c.revolucion([(0.001, 0), (0.078, 0), (0.082, 0.006), (0.080, 0.012), (0.066, 0.150), (0.068, 0.156), (0.060, 0.160), (0.046, 0.166)], "cobre", 22)
        c.tubo([(-0.070, 0, 0.040), (-0.125, 0, 0.075), (-0.190, 0, 0.150), (-0.270, 0, 0.206)], 0.0095, "cobre", 8)
        with c.en(-0.268, 0, 0.204, ry=-52):
            c.revolucion([(0.010, 0), (0.026, 0.026), (0.027, 0.030), (0.024, 0.033), (0.001, 0.036)], "laton", 16)
        c.tubo([(0.064, 0, 0.140), (0.098, 0, 0.168), (0.118, 0, 0.120), (0.104, 0, 0.060), (0.076, 0, 0.034)], 0.0065, "laton", 8)
        c.tubo([(-0.052, 0, 0.158), (-0.030, 0, 0.205), (0.020, 0, 0.214), (0.056, 0, 0.158)], 0.0055, "laton", 8)
        with c.en(0, 0, 0.066):
            c.revolucion([(0.0765, 0), (0.0785, 0.004), (0.0757, 0.008)], "laton", 22)


# ── Lo que gira, lo que se hojea y lo que se sirve ──────────────────────────────────────────────────────
@conjunto("uso_disco", "Disco girando en el tocadiscos", radio=8, donde="sobre el plato del tocadiscos; origen en su eje")
def uso_disco(c, var):
    c.extrusion(circulo(0.1495, 28), 0.0016, "impreso_villa", uv=VILLA.uv("vinilo"))
    with c.en(0, 0, 0.0016):                                          # etiqueta de color: por ella se nota que da vueltas
        c.extrusion(circulo(0.047, 20), 0.0004, "satinado", "#c4643f"); c.cilindro(0.0035, 0.008, "acero_pulido", 8)
        with c.en(0.024, 0, 0.0004):
            c.caja(0.026, 0.006, 0.0003, "satinado", "#f2e6cc")
        with c.en(-0.024, 0.006, 0.0004):
            c.caja(0.020, 0.003, 0.0003, "satinado", "#f2e6cc")


@conjunto("uso_hoja", "Hoja del libro que se pasa", radio=6, donde="sobre el libro abierto; origen en el lomo, la hoja hacia +X")
def uso_hoja(c, var):
    u0, v0, u1, v1 = VILLA.uv("paginas")
    um = (u0 + u1) / 2
    with c.en(0.072, 0, 0.0014):
        c.lamina(0.142, 0.198, "impreso_villa", uv=(um, v0, u1, v1), nx=8, ny=1)
    with c.en(0.072, 0, 0.0010, ry=180):
        c.lamina(0.142, 0.198, "impreso_villa", uv=(u0, v0, um, v1), nx=8, ny=1)


TRAGO = {"A": "cafe_servido", "B": "old_fashioned", "C": "margarita", "D": "copa_espumoso_servida", "E": "limonada", "F": "copa_agua_servida", "G": "espresso_servido"}


@conjunto("uso_trago", "Lo que uno se sirve: café, whisky, margarita, espumoso, limonada o agua", variantes="ABCDEFG", radio=8, donde="junto a la cafetera, la licorera o la hielera")
def uso_trago(c, var):
    c.pon(TRAGO[var])
