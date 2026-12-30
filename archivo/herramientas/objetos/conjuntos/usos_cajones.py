# RLR · Isla La Encantada — Ricardo López Reyero
# ARCHIVADO (29 de diciembre de 2026). Los primeros cajones que se abrieron: buró, consola de la tele, clóset, minibar y refrigerador, cada uno
# con su conjunto hecho a mano. Los reemplazó el sistema de todos los cajones: web/mundo/js/objetos/cajones.js con contenido_cajones.py.
# Era parte de herramientas/objetos/conjuntos/usos.py; sus modelos (uso_*.glb) están en archivo/web/mundo/modelos/objetos/.
from conjuntos.usos import _hueco, _losa
from lib import conjunto

_RLR = "Ricardo López Reyero"


def _jaladera(c, x, y, z, largo, mat="bronce", parada=False):
    """La misma barra delgada de kit.jaladera, despegada 2 cm del frente."""
    dx, dz = (0.012, largo) if parada else (largo, 0.012)
    _losa(c, x - dx / 2, x + dx / 2, y + 0.018, y + 0.030, z - dz / 2, z + dz / 2, mat)
    for s in (-1, 1):
        px, pz = (x, z + s * largo * 0.36) if parada else (x + s * largo * 0.36, z)
        _losa(c, px - 0.004, px + 0.004, y, y + 0.02, pz - 0.004, pz + 0.004, mat)


def _cajon(c, x0, x1, z0, z1, y, fondo, mat="nogal", jala=0.13, zj=None, xj=None):
    """Cajón cerrado: frente a paño con el mueble, caja de roble con costados de 1 cm y fondo forrado de lino. Deja el marco
    listo para acomodar cosas: devuelve la altura del fondo."""
    _losa(c, x0 + 0.001, x1 - 0.001, y - 0.018, y + 0.001, z0 + 0.001, z1 - 0.001, mat)
    xa, xb, za, zb = x0 + 0.012, x1 - 0.012, z0 + 0.012, z1 - 0.022
    _losa(c, xa, xa + 0.010, y - fondo, y - 0.018, za, zb, "madera_obj", "#d2ab7c"); _losa(c, xb - 0.010, xb, y - fondo, y - 0.018, za, zb, "madera_obj", "#d2ab7c")
    _losa(c, xa, xb, y - fondo, y - fondo + 0.010, za, zb, "madera_obj", "#d2ab7c"); _losa(c, xa + 0.010, xb - 0.010, y - 0.030, y - 0.018, za, zb, "madera_obj", "#d2ab7c")
    _losa(c, xa + 0.010, xb - 0.010, y - fondo + 0.010, y - 0.030, za, za + 0.006, "textil", "#dccfb6")
    _jaladera(c, (x0 + x1) / 2 if xj is None else xj, y + 0.001, z1 - 0.045 if zj is None else zj, jala)
    return za + 0.0062


# ── Cajones ─────────────────────────────────────────────────────────────────────────────────────────────
BURO = (-0.258, 0.258, -0.174, -0.034, 0.231)                         # el cajón de arriba, medido desde la cubierta del buró
CONSOLA = (-0.327, 0.327, -0.408, -0.036, 0.186)                      # el de en medio de los tres de la consola de la tele
CLOSET = (-0.535, 0.535, -0.222, -0.011, 0.251)                       # el de arriba del tramo abierto


@conjunto("uso_buro_hueco", "Interior del cajón del buró", radio=8, donde="aparece al abrir el cajón del buró")
def uso_buro_hueco(c, var):
    _hueco(c, *BURO, 0.42, "madera_obj", "nogal")


@conjunto("uso_buro_cajon", "Cajón del buró con sus cosas", variantes="ABC", radio=8, donde="sale del buró")
def uso_buro_cajon(c, var):
    z = _cajon(c, *BURO, 0.40)
    if var == "A":                                                    # quien lee en la cama
        c.pon("novelas_buro", -0.13, 0.03, z, rz=82, s=0.92); c.pon("lentes_lectura", 0.06, 0.09, z, rz=-18); c.pon("antifaz", 0.13, -0.03, z, rz=12, s=0.95)
    elif var == "B":                                                  # recuerdos del viaje
        c.pon("mapa_isla", -0.11, 0.04, z, rz=6, s=0.62); c.pon("binoculares", 0.13, 0.03, z, rz=84, s=0.78); c.pon("caracol_rosa", -0.04, 0.10, z + 0.004, rz=40, s=0.8)
    else:                                                             # la noche: chocolates, bruma y una libreta
        c.pon("libreta_pluma", -0.12, 0.05, z, rz=8, s=0.9); c.pon("chocolates_almohada", 0.06, 0.09, z, rz=-14); c.pon("panuelos_caja", 0.14, -0.05, z, rz=90, s=0.72)


@conjunto("uso_consola_hueco", "Interior del cajón de la consola", radio=8, donde="aparece al abrir el cajón de los juegos")
def uso_consola_hueco(c, var):
    _hueco(c, *CONSOLA, 0.35, "madera_obj", "nogal")


@conjunto("uso_consola_cajon", "Cajón de los juegos de mesa", variantes="AB", radio=8, donde="sale de la consola de la tele")
def uso_consola_cajon(c, var):
    _cajon(c, *CONSOLA, 0.33, jala=0.16, zj=-0.085)
    x0, x1, _, z1, y = CONSOLA; z = z1 - 0.150                         # el cajón es hondo: los juegos van en una charola alta, que si no, desde de pie no se ven
    _losa(c, x0 + 0.023, x1 - 0.023, y - 0.319, y - 0.031, z - 0.008, z, "textil", "#dccfb6")
    c.pon("villa_baraja_fichas", -0.19, 0.03, z, rz=8); c.pon("villa_torre_bloques" if var == "A" else "villa_ajedrez", 0.20, 0.02, z, rz=4, s=0.86 if var == "A" else 0.6)
    c.pon("domino_isla", 0.01, 0.02, z, rz=84, s=0.9); c.pon("villa_cubilete", -0.09, 0.10, z, rz=20)


@conjunto("uso_closet_hueco", "Interior del cajón del clóset", radio=8, donde="aparece al abrir el cajón del clóset")
def uso_closet_hueco(c, var):
    _hueco(c, *CLOSET, 0.46, "madera_obj", "nogal")


@conjunto("uso_closet_cajon", "Cajón del clóset con ropa doblada", variantes="AB", radio=8, donde="sale del clóset")
def uso_closet_cajon(c, var):
    z = _cajon(c, *CLOSET, 0.44, jala=0.22, zj=-0.058, xj=0.011)
    c.pon("ropa_doblada", -0.34, 0.03, z, rz=2, s=0.92); c.pon("cobija_extra" if var == "A" else "ropa_doblada", 0.02, 0.03, z, rz=0, s=0.62 if var == "A" else 0.92)
    c.pon("cinturones", 0.27, 0.10, z, rz=10, s=0.9); c.pon("traje_bano_coral" if var == "A" else "short_bano", 0.40, 0.0, z, rz=88, s=0.8)


# ── Minibar, refrigerador y caja fuerte ─────────────────────────────────────────────────────────────────
MINI = (-0.402, 0.022, -0.835, -0.045, 0.234)


@conjunto("uso_minibar_hueco", "Interior del minibar, surtido", variantes="AB", radio=9, donde="aparece al abrir el minibar")
def uso_minibar_hueco(c, var):
    x0, x1, z0, z1, y = MINI
    _hueco(c, x0, x1, z0, z1, y, 0.40, "satinado", "#eef2f1")
    _losa(c, x0 + 0.02, x1 - 0.02, y - 0.10, y - 0.06, z1 - 0.006, z1 - 0.001, "luz_pantalla", "#fff6e4")
    for zz in (-0.60, -0.36):
        _losa(c, x0 + 0.002, x1 - 0.002, y - 0.385, y - 0.055, zz - 0.006, zz, "cristal"); _losa(c, x0 + 0.002, x1 - 0.002, y - 0.055, y - 0.048, zz - 0.012, zz + 0.012, "acero_pulido")
    q = -0.19
    for i, id_ in enumerate(("lata_coco", "lata_quina", "lata_tamarindo", "lata_coco", "lata_quina")):
        c.pon(id_, q - 0.15 + i * 0.075, y - 0.12, -0.36, rz=20 * i); c.pon(id_, q - 0.15 + i * 0.075, y - 0.21, -0.36, rz=50 * i, ligero=True)
    for i, id_ in enumerate(("botella_cerveza", "botella_cerveza_oscura", "botella_cerveza", "botella_cerveza_oscura") if var == "A" else ("botella_agua_mesa", "botella_agua_mesa", "botella_cerveza", "botella_cerveza")):
        c.pon(id_, q - 0.14 + i * 0.09, y - 0.13, -0.60, rz=30 * i, s=0.86)
    c.pon("botella_vino_blanco", q - 0.12, y - 0.15, z0, s=0.72, rz=10); c.pon("botella_espumoso", q - 0.01, y - 0.17, z0, s=0.70, rz=-20)
    c.pon("botana_mango" if var == "A" else "botana_nuez", q + 0.11, y - 0.13, z0, rz=12); c.pon("barra_cacao", q + 0.11, y - 0.24, z0, rz=80)


@conjunto("uso_minibar_puerta", "Puerta de cristal del minibar", radio=9, donde="gira al abrir el minibar")
def uso_minibar_puerta(c, var):
    x0, x1, z0, z1, y = MINI
    _losa(c, x0, x1, y - 0.018, y + 0.001, z0, z1, "vidrio_oscuro")
    for a, b in ((z0, z0 + 0.015), (z1 - 0.015, z1)):
        _losa(c, x0, x1, y, y + 0.0035, a, b, "bronce")
    _losa(c, x0 + 0.012, x1 - 0.012, y - 0.027, y - 0.018, z0 + 0.012, z1 - 0.012, "satinado", "#e9edec")
    _jaladera(c, x1 - 0.032, y + 0.001, -0.42, 0.34, parada=True)


REFRI = (-2.046, -1.134, 0.0, 1.674, 0.650)                           # medido desde el conjunto villa_cocina_prep


@conjunto("uso_refri_hueco", "Interior del refrigerador de la villa", radio=12, donde="aparece al abrir el refrigerador")
def uso_refri_hueco(c, var):
    x0, x1, z0, z1, y = REFRI
    _hueco(c, x0 + 0.004, x1 - 0.004, z0 + 0.004, z1 - 0.004, y, 0.56, "satinado", "#f1f4f3")
    xm = (x0 + x1) / 2
    _losa(c, x0 + 0.05, x1 - 0.05, y - 0.13, y - 0.08, z1 - 0.012, z1 - 0.005, "luz_pantalla", "#fff6e4")
    for s in (x0 + 0.0045, x1 - 0.0085):
        _losa(c, s, s + 0.004, y - 0.10, y - 0.085, z0 + 0.35, z1 - 0.10, "luz_pantalla", "#fff6e4")
    for zz in (0.36, 0.70, 1.04, 1.38):
        _losa(c, x0 + 0.012, x1 - 0.012, y - 0.54, y - 0.12, zz - 0.007, zz, "cristal"); _losa(c, x0 + 0.012, x1 - 0.012, y - 0.12, y - 0.112, zz - 0.014, zz + 0.010, "acero_pulido")
    for k in (0, 1):                                                  # cajones de la verdura
        a = x0 + 0.02 + k * 0.442
        _losa(c, a, a + 0.43, y - 0.13, y - 0.122, 0.03, 0.31, "cristal"); _losa(c, a + 0.14, a + 0.29, y - 0.122, y - 0.112, 0.27, 0.285, "acero_pulido")
    c.pon("canasta_verduras", xm - 0.23, y - 0.33, 0.012, s=0.85); c.pon("frutero_citricos", xm + 0.22, y - 0.32, 0.012, s=0.9)
    c.pon("villa_jarra_limonada", xm - 0.32, y - 0.27, 0.36); c.pon("jarra_agua_fresca", xm - 0.14, y - 0.28, 0.36, s=0.9)
    for i, id_ in enumerate(("botella_vino_blanco", "botella_vino_rosado", "botella_espumoso", "botella_agua_mesa")):
        c.pon(id_, xm + 0.04 + i * 0.105, y - 0.26, 0.36, rz=25 * i, s=0.90)
    c.pon("villa_charola_carnes", xm - 0.22, y - 0.32, 0.70, s=0.8); c.pon("villa_canasta_huevos", xm + 0.20, y - 0.32, 0.70, s=0.9)
    c.pon("plato_fruta", xm - 0.24, y - 0.30, 1.04); c.pon("flan", xm + 0.02, y - 0.28, 1.04); c.pon("mantequillera", xm + 0.26, y - 0.28, 1.04)
    for i in range(6):
        c.pon(("botella_cerveza", "lata_coco", "lata_tamarindo")[i % 3], xm - 0.36 + i * 0.09, y - 0.24, 1.38, s=0.9)
    c.pon("coco_frio", xm + 0.27, y - 0.30, 1.38, s=0.9)


def _hoja(c, x0, x1, xj):
    _, _, z0, z1, y = REFRI
    _losa(c, x0, x1, y - 0.022, y + 0.001, z0, z1, "nogal"); _losa(c, x0 + 0.012, x1 - 0.012, y - 0.050, y - 0.022, z0 + 0.012, z1 - 0.012, "satinado", "#eef1f0")
    for zz in (0.42, 0.86, 1.28):                                     # anaqueles de la puerta
        _losa(c, x0 + 0.03, x1 - 0.03, y - 0.135, y - 0.050, zz - 0.006, zz, "satinado", "#e4e9e8"); _losa(c, x0 + 0.03, x1 - 0.03, y - 0.137, y - 0.132, zz, zz + 0.07, "cristal")
    _jaladera(c, xj, y + 0.001, 0.51, 0.72, "laton", parada=True)


@conjunto("uso_refri_izq", "Hoja izquierda del refrigerador", radio=12, donde="gira al abrir el refrigerador")
def uso_refri_izq(c, var):
    _hoja(c, -2.046, -1.592, -1.635)
    for i, id_ in enumerate(("botella_salsa", "botella_amargo", "aceitera", "botella_salsa")):
        c.pon(id_, -1.97 + i * 0.095, 0.557, 0.86, rz=180, s=0.85)
    c.pon("lata_quina", -1.95, 0.557, 1.28); c.pon("lata_coco", -1.86, 0.557, 1.28); c.pon("lata_tamarindo", -1.77, 0.557, 1.28)


@conjunto("uso_refri_der", "Hoja derecha del refrigerador", radio=12, donde="gira al abrir el refrigerador")
def uso_refri_der(c, var):
    _hoja(c, -1.588, -1.134, -1.545)
    for i in range(4):
        c.pon("botella_cerveza" if i % 2 else "botella_cerveza_oscura", -1.50 + i * 0.09, 0.557, 0.42, rz=180, s=0.9)
    c.pon("salsas_mesa", -1.36, 0.557, 0.86, rz=180, s=0.62)
