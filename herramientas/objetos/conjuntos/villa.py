# RLR · Isla La Encantada — Ricardo López Reyero
# Conjuntos de la familia VILLA: cómo se acomoda la vida en la planta baja y la planta alta de las 80 villas.
# Tres decoraciones con paleta propia: A = laguna (turquesa, latón y nogal), B = buganvilia (coral, crudo y teca),
# C = volcán (arena, olivo y piedra negra). kit.trio() reparte la que le toca a cada modelo de villa.
#
# Marcos locales: sobre mesa → origen al centro de la cubierta; contra muro → origen en el muro, +Y al frente;
# de piso → origen en el piso; cuadros → origen en el muro, al CENTRO del cuadro.
import math

import numpy as np

from lib import OBJETOS, conjunto, mezcla
from familias import villa_forma as F

_RLR = "Ricardo López Reyero"


SUELTAS = {"limonada", "mojito", "paloma", "margarita", "negroni", "old_fashioned", "vaso_old", "vaso_alto", "copa_tinto_servida", "copa_blanco_servida", "copa_rosado_servida", "cerveza_servida", "jarron_gres",
           "cuenco_llaves", "platos_gres", "vasos_villa", "sifon", "utensilios_jarra", "difusor_varitas", "frutero_citricos", "botanero", "coctelera", "jigger", "cubilete", "salero", "pimentero"}


def _p(c, id_, *a, **k):
    """Pone un objeto; los de la familia villa se piden sin su prefijo. Lo que se deja a mano (vasos, frascos, copas) nunca queda igual de derecho dos veces."""
    if id_ in SUELTAS and "rz" not in k: k["rz"] = 46 * (F.azar(round(97 * a[0] + 31 * a[1], 3), len(id_)) - 0.5)
    c.pon("villa_" + id_ if "villa_" + id_ in OBJETOS else id_, *a, **k)


def _de(c, *mats):
    """El primero de esos materiales que el conjunto ya usa: así un detalle chico no agrega ni una llamada de dibujo."""
    return next((m for m in mats if m in c.partes), None)


def _caidos(c, x, y, z, n, color, largo=0.026, radio=0.09, k=0):
    """Pétalos que se soltaron del arreglo y nadie ha recogido."""
    m = _de(c, "mate", "comida", "seda", "textil")
    for i in range(n if m else 0):
        a, r = i * 2.39996 + k, radio * math.sqrt((i + 0.6) / n); t = largo * (0.8 + 0.4 * F.azar(i, k)); cc = mezcla(color, "#ffffff", 0.25 * F.azar(i, k + 1))
        with c.en(x + r * math.cos(a), y + r * math.sin(a), z + 0.0012, rz=math.degrees(a) * 1.7):
            f = lambda u, v: ((u - 0.5) * t * 0.72 * math.sin(math.pi * (0.12 + 0.80 * v)) ** 0.7, (v - 0.5) * t, t * (0.16 * (2 * u - 1) ** 2 + 0.20 * (2 * v - 1) ** 2))
            F.tela(c, f, (0, 0.25, 0.5, 0.75, 1) if c.fino else (0, 1), (0, 0.2, 0.5, 0.8, 1) if c.fino else (0, 0.55, 1), m, cc)


def _migas(c, x, y, z, n, color, radio=0.07, tam=0.0026, k=0, mats=("comida",)):
    """Migas, granos o sal que se cayeron. Sólo de cerca: a tres pasos no se verían."""
    m = _de(c, *mats)
    for i in range(n if c.fino and m else 0):
        a, r = i * 2.39996 + k, radio * F.azar(i, k) ** 0.7; s = tam * (0.6 + 0.8 * F.azar(i, k + 2))
        with c.en(x + r * math.cos(a), y + r * 0.7 * math.sin(a), z, rz=i * 53): c.esfera(s, m, 6, 4, mezcla(color, "#3a2414", 0.35 * F.azar(i, k + 3)), z=s * 0.55, sz=0.7)


def _gotas(c, x, y, z, n, radio=0.10, k=0):
    """Gotas que escurrieron del hielo."""
    m = _de(c, "cristal", "vidrio_color")
    for i in range(n if c.fino and m else 0):
        a, r = i * 2.39996 + k, radio * (0.35 + 0.65 * F.azar(i, k)); s = 0.0022 + 0.0038 * F.azar(i, k + 1) ** 2
        with c.en(x + r * math.cos(a), y + r * math.sin(a), z): F.torno(c, [(s, 0), (s * 0.82, s * 0.30), (s * 0.45, s * 0.46), (0, s * 0.5)], m, 9)


def _corcho(c, x, y, z, rz, vino="#6a2436"):
    """El corcho, acostado y manchado de un lado."""
    m = _de(c, "mate", "madera_obj", "comida", "papel") or "mate"
    with c.en(x, y, z + 0.0115, rz=rz, rx=90): F.torno(c, [(0.0104, -0.022), (0.0116, -0.020), (0.0114, 0.0), (0.0116, 0.021), (0.0106, 0.0225), (0, 0.0225)] if c.fino else [(0.0114, -0.0225), (0.0114, 0.0225), (0, 0.0225)], m, 9 if c.fino else 6, ["#c9a77a"] * 4 + [vino, vino] if c.fino else ["#c9a77a", "#c9a77a", vino])


# ── Recibidor ───────────────────────────────────────────────────────────────────────────────────────────────
@conjunto("villa_recibidor", "Mesa redonda del recibidor", variantes="ABC", radio=18, donde="mesa redonda de 1.3 m al entrar a la villa")
def villa_recibidor(c, var):
    _p(c, {"A": "arreglo_tropical", "B": "arreglo_orquideas", "C": "arreglo_ramas"}[var], 0, 0, 0, s=1.0 if var != "B" else 1.2)
    _p(c, "libro_visitas", 0.05, -0.41, 0, rz=8 if var != "B" else -6)
    _p(c, "cuenco_llaves", -0.40, -0.12, 0, rz=30)
    _p(c, "vela_tres_mechas", 0.38, 0.18, 0)
    _p(c, "caracola" if var != "C" else "geoda", 0.41, -0.10, 0, rz=60)
    _p(c, "libros_mesa_dos", -0.22, 0.38, 0, rz=70)
    if var != "C": _caidos(c, 0.20, -0.17, 0, 4, "#f2e7ea" if var == "B" else "#d9663c", 0.030, 0.08, 1)


@conjunto("villa_consola_entrada", "Consola del recibidor con bebidas de bienvenida", variantes="ABC", radio=16, donde="consola de 1.5 m junto a la puerta")
def villa_consola_entrada(c, var):
    _p(c, "charola_bienvenida", 0.02, 0.19, 0)
    _p(c, "toallas_frias", -0.08, 0.13, 0.012, rz=4)
    for i, d in enumerate({"A": ("limonada", "limonada"), "B": ("mojito", "mojito"), "C": ("paloma", "paloma")}[var]):
        _p(c, d, 0.13 + 0.03 * i, 0.12 + i * 0.13, 0.012)
    _p(c, "tarjeta_bienvenida", 0.43, 0.24, 0, rz=-14)
    _p(c, "tableta_casa", -0.60, 0.2, 0, rz=12)
    _gotas(c, 0.15, 0.19, 0.012, 7, 0.07)
    _p(c, "jarron_gres" if var == "C" else "difusor_varitas", 0.62, 0.14, 0)


@conjunto("villa_percheros", "Perchero con sombreros, paragüero y maletas", variantes="ABC", radio=16, donde="rincón de la entrada, de piso")
def villa_percheros(c, var):
    _p(c, "perchero_pie", 0, 0.28, 0)
    _p(c, "sombrero_palma", 0.19, 0.38, 1.50, rx=-62, rz=-60)
    _p(c, "sombrero_playa", -0.18, 0.40, 1.42, rx=-66, rz=30)
    _p(c, "paraguero", 0.48, 0.18, 0)
    if var != "B":
        _p(c, "maletas_viaje", -0.62, 0.18, 0, rz=6)


@conjunto("villa_tapete", "Tapete de la entrada con sandalias", variantes="AB", radio=18, donde="por fuera de la puerta principal")
def villa_tapete(c, var):
    _p(c, "tapete_entrada", 0, 0, 0)
    if var == "B":
        _p(c, "sandalias_playa", 0.95, 0.1, 0, rz=80)


# ── Sala ────────────────────────────────────────────────────────────────────────────────────────────────────
@conjunto("villa_sala_mesa", "Mesa de centro de la sala", variantes="ABC", radio=18, donde="mesa de centro de 1.6 × 0.9 m (el largo en X)")
def villa_sala_mesa(c, var):
    _p(c, "charola_laton", -0.33, 0.0, 0)
    _p(c, "vela_tres_mechas", -0.42, 0.06, 0.007, s=0.9)
    _p(c, "jarron_gres" if var != "B" else "arreglo_orquideas", -0.27, 0.04, 0.007, s=0.85)
    _p(c, "cerillos", -0.33, -0.12, 0.007, rz=20)
    _p(c, "libros_mesa" if var != "C" else "libros_mesa_dos", 0.24, 0.17, 0, rz=8)
    _p(c, {"A": "coral_blanco", "B": "caja_hueso", "C": "escultura_nudo"}[var], 0.23, 0.17, 0.092 if var != "C" else 0.064, rz=25)
    _p(c, "control_tele", 0.54, -0.18, 0, rz=62); _p(c, "control_tele", 0.60, -0.13, 0, rz=70, ligero=True)
    _p(c, "revistas", 0.17, -0.25, 0, rz=-6)
    if var == "A":
        _p(c, "servilleta_coctel", -0.04, -0.28, 0, rz=11); _p(c, "copa_blanco_servida", -0.036, -0.284, 0.002); _p(c, "botanero", -0.1, -0.1, 0)
    else:
        _p(c, "cafe_servido", -0.04, -0.30, 0, rz=40)


def _par_cojines(c, a, b, peq=None, y=0.245):
    """Dos o tres cojines recargados en el rincón del sofá: origen = asiento, junto al brazo izquierdo, frente al respaldo."""
    _p(c, a, 0.27, 0.129, 0.0, rx=11, rz=-6)         # recostados con el respaldo del sofá, que se echa 10° hacia atrás; el segundo descansa en el primero
    _p(c, b, 0.60, y, 0.0, rx=13, rz=7)
    if peq:
        _p(c, peq, 0.42, 0.378, 0.002, rx=14, rz=-3)


COJ = {"A": ("cojin_turquesa", "cojin_bordado", "cojin_lumbar"), "B": ("cojin_coral", "cojin_rizo", "cojin_bordado"), "C": ("cojin_olivo", "cojin_piel", "cojin_lino_arena")}


@conjunto("villa_cojines_izq", "Cojines del rincón izquierdo del sofá", variantes="ABC", radio=22, donde="asiento del sofá, junto al brazo izquierdo")
def villa_cojines_izq(c, var):
    _par_cojines(c, "cojin_lino_arena" if var != "C" else "cojin_rizo", COJ[var][0], COJ[var][2] if var == "A" else None, 0.258 if var == "C" else 0.245)


@conjunto("villa_cojines_der", "Cojines del rincón derecho del sofá", variantes="ABC", radio=22, donde="asiento del sofá, junto al brazo derecho (origen en el brazo)")
def villa_cojines_der(c, var):
    _p(c, COJ[var][1], -0.27, {"A": 0.116, "B": 0.126, "C": 0.109}[var], 0.0, rx=11, rz=6)
    _p(c, COJ[var][0], -0.60, {"A": 0.215, "B": 0.243, "C": 0.213}[var], 0.0, rx=13, rz=-7)


@conjunto("villa_manta", "Manta sobre el brazo del sofá", variantes="ABC", radio=20, donde="arriba del brazo del sofá (20 cm de ancho), cae hacia afuera por +X")
def villa_manta(c, var):
    _p(c, "manta_brazo_azul" if var == "A" else "manta_brazo", 0, 0, -0.41 if var != "A" else -0.45)


@conjunto("villa_musica", "Consola de la sala: tocadiscos, bocinas y arte", variantes="ABC", radio=17, donde="consola de la tele de 2.8 m, contra el muro")
def villa_musica(c, var):
    _p(c, "tocadiscos", -0.98, 0.20, 0)
    _p(c, "portarretratos" if var != "C" else "escultura_ave", 0.42, 0.20, 0, rz=-6)
    _p(c, "jarron_pareja", 1.08, 0.18, 0)
    _p(c, "libros_acostados", 0.78, 0.2, 0, rz=8)
    _p(c, "bocina_portatil", -0.44, 0.22, 0)
    _p(c, "reloj_mesa" if var == "A" else "velas_pilar" if var == "B" else "geoda", 0.04, 0.22, 0)


@conjunto("villa_musica_piso", "Bocina de torre y caja de discos", variantes="AB", radio=16, donde="a un lado de la consola, de piso")
def villa_musica_piso(c, var):
    _p(c, "bocina_torre", 0, 0.17, 0)
    if var == "A":
        _p(c, "discos", 0.42, 0.2, 0)


@conjunto("villa_canasta", "Canasta con mantas junto al sofá", variantes="AB", radio=16, donde="de piso, junto al sofá o al fuego")
def villa_canasta(c, var):
    _p(c, "canasta_mantas", 0, 0, 0, rz=0 if var == "A" else 70)


PLANTAS = {"A": "planta_monstera", "B": "planta_ficus", "C": "planta_palma", "D": "planta_sansevieria"}


@conjunto("villa_planta", "Planta de interior con hojas de verdad", variantes="ABCD", radio=28, donde="esquinas de la sala, de la recámara y del baño, de piso")
def villa_planta(c, var):
    _p(c, PLANTAS[var], 0, 0, 0)


@conjunto("villa_jarron_piso", "Jarrón de piso con palma seca", variantes="A", radio=22, donde="esquinas y remates de muro")
def villa_jarron_piso(c, var):
    _p(c, "jarron_piso", 0, 0, 0)


# ── Sala de lectura ─────────────────────────────────────────────────────────────────────────────────────────
#  Un tramo de librero abierto por los dos lados: 0.86 m libres de ancho, 0.34 de fondo, entrepaños a 0, 0.42, 0.84, 1.22 y 1.58 m
NIVELES = (0.0, 0.42, 0.84, 1.22, 1.58)


@conjunto("villa_librero", "Tramo de librero con libros y objetos por los dos lados", variantes="ABCDEF", radio=14, donde="tramo de 90 cm del librero que divide la sala; origen en el entrepaño de abajo")
def villa_librero(c, var):
    # (objeto, x, giro, escala[, altura sobre el entrepaño]) por nivel; n = libros claros / d = dos colores / f = fila
    n, d, f, a = "libros_fila_clara", "libros_fila_dos", "libros_fila", "libros_acostados"
    tramos = {
        "A": ([(f, -0.1, 180, 1)], [(d, -0.2, 0, 1), ("globo_terraqueo", 0.21, 20, 0.95)], [(n, 0.2, 180, 1), ("jarron_gres", -0.2, 0, 1)], [("velero_modelo", 0, 8, 0.75)], [(d, 0.19, 0, 1), ("caracola", -0.2, 30, 1)]),
        "B": ([("canasta_mantas", 0, 0, 0.82)], [("escultura_nudo", -0.2, 15, 1), (n, 0.2, 0, 1)], [(d, -0.2, 180, 1), ("reloj_arena", 0.12, 0, 1), ("caja_hueso", 0.28, 90, 0.8)], [(n, -0.19, 0, 1), ("coral_blanco", 0.2, 0, 1)], [("sujetalibros", 0, 0, 1), (f, 0, 0, 0.8)]),
        "C": ([(d, 0.1, 0, 1)], [(a, -0.2, 80, 1), ("catalejo", -0.2, 60, 0.8, 0.112), (f, 0.2, 180, 1)], [("escultura_ave", -0.2, 180, 0.8), (n, 0.2, 0, 1)], [(d, 0.0, 180, 1), ("portarretratos", 0.32, 0, 0.8)], [("jarron_pareja", -0.12, 0, 1), (a, 0.2, 95, 1)]),
        "D": ([(n, -0.1, 180, 1)], [("jarron_pareja", 0.2, 0, 1), (d, -0.2, 180, 1)], [("sujetalibros", 0, 180, 1), (f, 0, 180, 0.8)], [("geoda", -0.22, 0, 1), (n, 0.19, 0, 1)], [("globo_terraqueo", -0.18, 200, 1), (d, 0.2, 180, 1)]),
        "E": ([("canasta_mantas", 0, 0, 0.82)], [(n, -0.19, 180, 1), ("caja_hueso", 0.2, 0, 1)], [(a, 0.18, 85, 1), ("caracola", 0.18, 0, 1, 0.112), ("escultura_nudo", -0.2, 0, 0.9)], [(d, -0.19, 0, 1), ("reloj_arena", 0.18, 0, 1)], [(f, 0.1, 180, 1), ("jarron_gres", -0.3, 0, 0.8)]),
        "F": ([(f, 0.0, 0, 1)], [("escultura_ave", 0.2, 0, 0.8), (d, -0.2, 0, 1)], [("portarretratos", -0.26, 0, 1), ("coral_blanco", -0.05, 0, 0.9), (n, 0.22, 180, 1)], [("jarron_gres", 0.22, 0, 1), (d, -0.18, 180, 1)], [("velero_modelo", 0, 185, 0.95)]),
    }[var]
    for z, cosas in zip(NIVELES, tramos):
        for id_, x, giro, s, *alto in cosas:
            _p(c, id_, x, 0, z + (alto[0] if alto else 0), rz=giro, s=s)


@conjunto("villa_lectura", "Mesita de lectura", variantes="ABCD", radio=15, donde="mesa auxiliar redonda de 46 cm entre dos sillones")
def villa_lectura(c, var):
    _p(c, "libro_abierto", -0.03, -0.09, 0, rz=12)
    _p(c, "lentes_lectura", -0.02, -0.07, 0.018, rz=30)
    if var == "A":
        _p(c, "whisky_servido" if "whisky_servido" in OBJETOS else "old_fashioned", 0.12, 0.08, 0)
    elif var == "B":
        _p(c, "cafe_servido", 0.1, 0.09, 0, rz=-30)
    elif var == "C":
        _p(c, "copa_tinto_servida", 0.12, 0.08, 0)
    else:
        _p(c, "arreglo_orquideas", 0.09, 0.1, 0, s=0.7)
    _p(c, "vela_votiva", -0.13, 0.1, 0)
    if var == "A":
        _p(c, "cenicero_piedra", 0.02, 0.13, 0, s=0.8)


@conjunto("villa_juegos", "Mesa de juegos", variantes="ABC", radio=15, donde="mesa cuadrada de 90 cm con cuatro sillas")
def villa_juegos(c, var):
    if var == "A":
        _p(c, "ajedrez", 0, 0, 0); _p(c, "old_fashioned", 0.33, -0.27, 0); _p(c, "cafe_servido", -0.33, 0.25, 0, rz=200)
    elif var == "B":
        _p(c, "domino", 0, 0, 0); _p(c, "cubilete", 0.28, 0.24, 0); _p(c, "baraja_fichas", -0.27, 0.27, 0, rz=90); _p(c, "margarita", 0.33, -0.25, 0)
    else:
        _p(c, "backgammon_mesa", 0, 0, 0); _p(c, "torre_bloques", -0.34, 0.3, 0, rz=20); _p(c, "servilleta_coctel", 0.36, -0.3, 0, rz=-17); _p(c, "copa_tinto_servida", 0.363, -0.296, 0.002); _p(c, "baraja_fichas", 0.26, 0.29, 0)


# ── Bar de casa ─────────────────────────────────────────────────────────────────────────────────────────────
@conjunto("villa_bar", "Barra del bar de la villa", variantes="ABC", radio=17, donde="barra de 1.5 m; origen al centro, el cantinero en −Y")
def villa_bar(c, var):
    _p(c, "charola_espejo", -0.42, 0.02, 0)
    _p(c, "licorera", -0.52, 0.05, 0.0085); _p(c, "licorera" if var != "B" else "sifon", -0.38, 0.06, 0.0085)
    _p(c, "vaso_old" if "vaso_old" in OBJETOS else "old_fashioned", -0.44, -0.06, 0.0085)
    _p(c, "tabla_bar", 0.16, -0.08, 0); _p(c, "coctelera", 0.40, -0.10, 0); _p(c, "jigger", 0.33, -0.04, 0)
    _p(c, "humidor" if var == "C" else "frutero_citricos", 0.56, 0.02, 0, s=0.8 if var == "C" else 0.75, rz=180 if var == "C" else 0)
    _p(c, {"A": "margarita", "B": "negroni", "C": "old_fashioned"}[var], 0.02, 0.17, 0); _p(c, "botanero", -0.1, 0.12, 0)
    _p(c, "libro_cocteles", 0.28, 0.17, 0, rz=-12); _p(c, "sacacorchos", 0.43, 0.12, 0.0); _corcho(c, 0.455, 0.055, 0, 34)
    _gotas(c, 0.02, 0.17, 0, 9, 0.075); _migas(c, -0.1, 0.12, 0, 9, "#c8a468", 0.10, 0.0024, 2, ("comida", "comida_brillo"))


@conjunto("villa_vitrina_copas", "Entrepaño de vitrina con copas (1 m)", variantes="AB", radio=15, donde="vitrina del bar, origen al centro del entrepaño")
def villa_vitrina_copas(c, var):
    ids = ("copa_tinto", "copa_blanco", "copa_flauta", "copa_agua") if var == "A" else ("vaso_alto" if "vaso_alto" in OBJETOS else "copa_agua", "copa_flauta", "copa_tinto", "copa_blanco")
    for i in range(8):
        _p(c, ids[i // 2], -0.42 + i * 0.12, 0.03 * (1 if i % 2 else -1), 0, ligero=True)


# ── Cocina ──────────────────────────────────────────────────────────────────────────────────────────────────
@conjunto("villa_cocina_cafe", "Rincón del café", variantes="ABC", radio=16, donde="cubierta de la cocina contra el muro (0.9 m)")
def villa_cocina_cafe(c, var):
    _p(c, "cafetera_casa", -0.2, 0.22, 0)
    _p(c, "tostador" if var != "C" else "bascula_cocina", 0.2, 0.2, 0, rz=-6)
    if var == "A":
        _p(c, "canasta_huevos", 0.52, 0.24, 0)
    _migas(c, -0.02, 0.34, 0, 7, "#3c2415", 0.05, 0.0042, 3, ("comida", "comida_brillo", "madera_obj")); _migas(c, 0.22, 0.31, 0, 12 if var != "C" else 0, "#c89a5a", 0.09, 0.0018, 5)


@conjunto("villa_cocina_tarja", "Tarja con llave, jabón, escurridor y hierbas", variantes="ABCD", radio=17, donde="tarja de la cocina; origen en el muro, al centro de la tarja")
def villa_cocina_tarja(c, var):
    if var == "D":                                              # la tarja ya trae su caño (kit.tarja_bar): sólo lo de alrededor
        _p(c, "jabon_platos", 0.42, 0.14, 0); _p(c, "escurridor", -0.62, 0.27, 0); return
    _p(c, "llave_cocina", 0, 0.09, 0)
    _p(c, "jabon_platos", 0.32, 0.14, 0)
    if var != "B":
        _p(c, "escurridor", -0.58, 0.27, 0)
    else:
        _p(c, "papel_cocina", -0.42, 0.16, 0); _p(c, "tazones_gres", -0.62, 0.22, 0)


@conjunto("villa_cocina_fuegos", "Parrilla con cacerola y tetera", variantes="ABC", radio=17, donde="parrilla de 90 cm; origen en el muro, al centro")
def villa_cocina_fuegos(c, var):
    _p(c, "cacerola_esmaltada" if var != "C" else "cacerola_cobre", -0.22, 0.36, 0.034, rz=20)
    if "negro" in c.partes:                                                             # el ojo del mango, de cerca: pasa a un material que el arreglo ya usa, para no agregar otra llamada de dibujo
        q = c.partes.pop("negro"); i0 = sum(len(i) for i in c._parte("mate")["I"]); n = sum(len(i) for i in q["I"])
        for a in zip(q["P"], q["N"], q["UV"], q["C"], q["I"]): c._crudo("mate", a[0], a[1], a[2], a[3], a[4] - a[4].min(), np.eye(4))
        c.puestos[:] = [(k, M, {("mate" if m == "negro" else m): ((i0, n) if m == "negro" else t) for m, t in tr.items()}) for k, M, tr in c.puestos]
    _p(c, "tetera_estufa", 0.24, 0.24, 0.034, rz=200)
    _p(c, "utensilios_jarra", 0.56, 0.16, 0); _p(c, "aceites", -0.62, 0.12, 0); _p(c, "molinos_sal_pimienta", -0.60, 0.26, 0, rz=20)


@conjunto("villa_cocina_prep", "Cubierta de preparación", variantes="ABC", radio=16, donde="cubierta de la cocina contra el muro (0.8 m)")
def villa_cocina_prep(c, var):
    _p(c, "bloque_madera_cuchillos", -0.26, 0.17, 0, rz=180)
    _p(c, "batidora_pedestal" if var != "B" else "papel_cocina", 0.2, 0.22, 0, rz=0)
    if var != "A":
        _p(c, "hierbas_maceta", 0.0, 0.42, 0, s=0.8)


@conjunto("villa_cocina_repisa", "Repisa de la cocina (1 m)", variantes="ABCD", radio=20, donde="repisa abierta de la cocina, 26 cm de fondo; origen en el muro")
def villa_cocina_repisa(c, var):
    if var == "A":
        _p(c, "platos_gres", -0.3, 0.14, 0, ligero=True); _p(c, "tazones_gres", 0.05, 0.14, 0); _p(c, "jarron_gres", 0.36, 0.13, 0, s=0.9)
    elif var == "B":
        _p(c, "frascos_despensa", -0.2, 0.13, 0); _p(c, "especias_villa", 0.28, 0.16, 0, s=0.9)
    elif var == "C":
        _p(c, "vasos_villa", -0.18, 0.13, 0); _p(c, "tazones_gres", 0.3, 0.14, 0)
    else:
        _p(c, "hierbas_maceta", -0.2, 0.13, 0); _p(c, "libros_acostados", 0.24, 0.14, 0, rz=0); _p(c, "molcajete", 0.42, 0.13, 0, s=0.8)


@conjunto("villa_cocina_isla", "Isla de la cocina con fruta, quesos y agua fresca", variantes="ABC", radio=20, donde="isla de 2.6 × 1 m; origen al centro, los bancos en +Y")
def villa_cocina_isla(c, var):
    _p(c, "frutero_tropical", -0.75 if var != "B" else 0.72, 0.05, 0)
    _p(c, "tabla_quesos" if var != "C" else "tabla_pan", 0.0, 0.06, 0, rz=6)   # la tabla de quesos, viva: se va acabando
    _p(c, "jarra_limonada" if var != "C" else "jarra_talavera", 0.42, 0.16, 0); _p(c, "limonada", 0.56, 0.24, 0); _p(c, "limonada", 0.60, 0.08, 0)
    _gotas(c, 0.50, 0.15, 0, 12, 0.13); _migas(c, 0.02, -0.10, 0, 12, "#d8b071", 0.12, 0.0022, 4)
    if var == "A":
        _p(c, "recetario", 0.95, -0.12, 0, rz=170); _p(c, "tabla_cortar", 0.35, -0.24, 0)
    elif var == "B":
        _p(c, "galletas_horno", -0.7, 0.0, 0, rz=12); _p(c, "recetario", -0.1, -0.28, 0, rz=175); _p(c, "servilleta_usada", -0.38, 0.12, 0, rz=35); _migas(c, -0.42, 0.02, 0, 10, "#a8713c", 0.08, 0.0026, 6)
    else:
        _p(c, "canasta_verduras", 0.98, -0.05, 0); _p(c, "botella_vino_blanco", -0.3, 0.2, 0); _p(c, "copa_blanco_servida", -0.36, 0.3, 0)


@conjunto("villa_trapo", "Trapo de lino en la jaladera del horno", variantes="A", radio=15, donde="jaladera del horno; origen en la jaladera")
def villa_trapo(c, var):
    _p(c, "trapo_colgado", 0, 0, -0.42)


@conjunto("villa_mandil", "Mandil y guantes en su gancho", variantes="A", radio=15, donde="muro junto al horno o el asador; origen en el gancho")
def villa_mandil(c, var):
    _p(c, "mandil_colgado", 0, 0.012, -1.0); _p(c, "guantes_horno", 0.30, 0.008, -0.34)


# ── Comedor ─────────────────────────────────────────────────────────────────────────────────────────────────
@conjunto("villa_comedor_centro", "Centro largo del comedor", variantes="ABC", radio=24, esencial=True, donde="mesa de 2.8 a 3.6 m (el largo en X)")
def villa_comedor_centro(c, var):
    _p(c, "mantel_largo", 0, 0, 0, rz=90)
    _p(c, "centro_flores_bajo" if var != "C" else "cuenco_madera", 0, 0, 0.003)
    for s in (-1, 1):
        if var == "A":
            _p(c, "candelabro_triple", s * 0.62, 0, 0.003, rz=90 * 0)
        elif var == "B":
            for k in (0, 1):
                _p(c, "vela_fanal", s * (0.55 + 0.2 * k), 0.03 * (1 - 2 * k), 0.003)
        else:
            _p(c, "velas_pilar", s * 0.55, 0, 0.003, rz=40 * s)
    _p(c, "salero", 0.98, 0.05, 0.003); _p(c, "pimentero", 0.975, -0.045, 0.003)
    if var != "C": _caidos(c, 0.27, 0.05, 0.003, 3, "#e6c1ae", 0.022, 0.05, 2); _caidos(c, -0.29, -0.04, 0.003, 2, "#c9785c", 0.022, 0.04, 5)


@conjunto("villa_menu", "Menú de la noche en su atril", variantes="A", radio=16, donde="cabecera del comedor")
def villa_menu(c, var):
    _p(c, "menu_atril", 0, 0, 0)


@conjunto("villa_mayordomo", "Carrito del mayordomo", variantes="AB", radio=17, donde="de piso, escondido junto a la cocina; origen al centro del carrito")
def villa_mayordomo(c, var):
    _p(c, "carrito_servicio", 0, 0, 0)
    z = 0.8225
    if var == "A":
        _p(c, "servicio_te", -0.12, 0.05, z); _p(c, "campanilla", 0.3, -0.14, z); _p(c, "tableta_mayordomo", 0.27, 0.08, z, rz=80)
    else:
        _p(c, "cubitera", -0.25, 0.04, z); _p(c, "botella_espumoso", -0.04, 0.12, z); _p(c, "cloche", 0.18, 0.0, z); _p(c, "campanilla", -0.05, -0.15, z)
    _p(c, "uniforme_doblado", -0.2, 0, 0.183); _p(c, "servilleta_doblada", 0.2, 0.0, 0.183)


# ── Arte ────────────────────────────────────────────────────────────────────────────────────────────────────
OBRAS = {"A": ("cuadro_marea", 1.5), "B": ("cuadro_volcan", 1.2), "C": ("cuadro_campos", 1.6), "D": ("cuadro_arcos", 1.0), "E": ("cuadro_lineas", 1.0), "F": ("cuadro_ola", 0.91),
         "G": ("cuadro_palmar", 0.9), "H": ("cuadro_peces", 0.8), "I": ("cuadro_isla", 1.0), "J": ("tapiz_tejido", 1.25)}


@conjunto("villa_cuadro", "Obra enmarcada en el muro", variantes="ABCDEFGHIJ", radio=32, esencial=True, donde="muros; origen en el muro, al centro de la obra")
def villa_cuadro(c, var):
    id_, h = OBRAS[var]
    _p(c, id_, 0, 0, -h / 2)


@conjunto("villa_ficha", "Ficha técnica de la obra", variantes="A", radio=12, donde="a un lado de cada cuadro, a 1.3 m")
def villa_ficha(c, var):
    _p(c, "ficha_sala", 0, 0, 0)


# ── Recámara principal ──────────────────────────────────────────────────────────────────────────────────────
@conjunto("villa_vanidad", "Tocador con espejo, joyero y perfumes", variantes="ABC", radio=15, donde="mesa de tocador de 1.1 m contra el muro")
def villa_vanidad(c, var):
    _p(c, "espejo_tocador", 0, 0.14, 0)
    _p(c, "joyero", -0.34, 0.22, 0, rz=10); _p(c, "perfumes", 0.33, 0.18, 0, rz=-8)
    _p(c, "brochas_maquillaje", 0.17, 0.33, 0)
    if var != "B":
        _p(c, "busto_collar", -0.12, 0.10, 0)
    else:
        _p(c, "arreglo_orquideas", -0.14, 0.1, 0, s=0.7)


@conjunto("villa_cama_desayuno", "Desayuno en la cama", variantes="ABC", radio=15, donde="sobre la cama; origen en el edredón, los comensales en −Y")
def villa_cama_desayuno(c, var):
    _p(c, "charola_cama", 0, 0, -0.012)
    z = 0.203
    _p(c, "plato_fruta", -0.1, 0.0, z, s=0.8); _p(c, "cafe_servido", 0.13, -0.07, z, rz=30); _p(c, "jugo_naranja" if "jugo_naranja" in OBJETOS else "limonada", 0.2, 0.09, z)
    _p(c, "arreglo_orquideas" if var == "B" else "florero_mesa", 0.08, 0.1, z, s=0.55 if var == "B" else 0.8)
    if var != "C":
        _p(c, "libro_abierto", 0.52, -0.05, 0.004, rz=24)
    _p(c, "servilleta_doblada", -0.235, -0.05, z, rz=4); _caidos(c, 0.03, 0.10, z, 2, "#f0dcd6", 0.016, 0.03, 4)


@conjunto("villa_telescopio", "Telescopio y binoculares en el balcón", variantes="AB", radio=20, donde="balcón de la recámara o azotea, viendo al mar por +Y")
def villa_telescopio(c, var):
    _p(c, "telescopio", 0, 0, 0)
    if var == "B":
        _p(c, "farol_mimbre", 0.6, -0.1, 0)


@conjunto("villa_bano_rincon", "Escalera de toallas y banca de teca", variantes="ABC", radio=16, donde="muro libre del baño; origen en el piso, contra el muro")
def villa_bano_rincon(c, var):
    _p(c, "escalera_toallas", 0, 0, 0)
    if var != "C":
        _p(c, "banca_teca", 0.85, 0.2, 0)
        _p(c, "escultura_piedras" if var == "A" else "vela_tres_mechas", 0.68, 0.2, 0.44); _p(c, "difusor_varitas", 1.04, 0.2, 0.44)


@conjunto("villa_escalera", "Escalera de nogal recargada en el librero", variantes="A", radio=22, donde="de piso, recargada en el librero (−Y)")
def villa_escalera(c, var):
    _p(c, "escalera_librero", 0, 0, 0)


@conjunto("villa_carrito", "Carrito de bar con licoreras y copas", variantes="ABC", radio=17, donde="de piso, sala de lectura, azotea y gala; origen al centro")
def villa_carrito(c, var):
    _p(c, "carrito_bar", 0, 0, 0)
    _p(c, "licorera", -0.24, 0.06, 0.732); _p(c, "sifon" if var == "B" else "licorera", -0.10, 0.06, 0.732); _p(c, "old_fashioned", -0.17, -0.09, 0.732)
    _p(c, "hielera_metal" if "hielera_metal" in OBJETOS else "coctelera", 0.2, 0.03, 0.732); _p(c, "cenicero_piedra", 0.18, -0.13, 0.732, s=0.8)
    _p(c, "libro_cocteles", -0.18, 0, 0.232, rz=80); _p(c, "manta_doblada" if var == "C" else "frutero_citricos", 0.16, 0, 0.232, s=0.75)


@conjunto("villa_tazas", "Tazas colgadas de ganchos bajo la repisa", variantes="A", radio=16, donde="cara de abajo de la repisa de la cocina; origen en la repisa")
def villa_tazas(c, var):
    _p(c, "tazas_ganchos", 0, 0, -0.116)


@conjunto("villa_copas_riel", "Copas colgadas boca abajo de su riel", variantes="A", radio=16, donde="techo de la vitrina o repisa sobre la barra; origen en la cara de abajo")
def villa_copas_riel(c, var):
    _p(c, "espejo_copas", 0, 0, -0.24)


@conjunto("villa_tarjeta", "Tarjeta del invitado", variantes="A", radio=15, donde="arriba de cada plato en la mesa de gala")
def villa_tarjeta(c, var):
    _p(c, "tarjeta_lugar", 0, 0, 0)
