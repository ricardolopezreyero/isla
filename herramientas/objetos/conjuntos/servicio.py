# RLR · Isla La Encantada — Ricardo López Reyero
# Conjuntos de la familia SERVICIO, primera parte: la CASA DE LA ALBERCA y lo que hay alrededor del agua.
# Los muebles (repisas, mostrador, armarios) los hace herramientas/estudio/servicio.py; aquí se dice qué va en cada tabla.
# Marco de las repisas: origen en el piso, al centro del vano y pegado al fondo; +Y al frente. TABLAS son las alturas de las
# cinco tablas, las mismas de servicio.py: si se mueven allá, se mueven aquí.
from lib import OBJETOS, conjunto

_RLR = "Ricardo López Reyero"
TABLAS = (0.12, 0.56, 1.00, 1.44, 1.88)
FONDO = 0.23                                                                     # centro de la tabla


def _p(c, id_, *a, **k):
    """Pone un objeto; los de servicio se piden sin prefijo."""
    c.pon("servicio_" + id_ if "servicio_" + id_ in OBJETOS else id_, *a, **k)


def _fila(c, ids, x0, x1, z, y=FONDO, giro=lambda i: 0.0, **k):
    for i, q in enumerate(ids):
        if q:
            _p(c, q, x0 + (x1 - x0) * (i / max(1, len(ids) - 1)), y, z, rz=giro(i), **k)


def _con_horma(c, id_, x, y, z, rz=0.0):
    _p(c, "horma", x, y, z, ligero=True); _p(c, id_, x, y, z + 0.103, rz=rz)


def _paradas(c, id_, xs, z, y=0.17):
    for i, x in enumerate(xs):                                                   # almohadas de canto, recargadas al fondo
        _p(c, id_, x, y + 0.02 * (i % 2), z + 0.135, rx=74, rz=(-2, 1.5, -1)[i % 3])


def _rollos(c, ids, x0, z, filas=(9, 8), paso=0.142):
    for f, n in enumerate(filas):
        for i in range(n):
            _p(c, ids[(i + f) % len(ids)], x0 + (i + 0.5 * f) * paso, FONDO, z + f * 0.112, rz=90, ligero=True)


# ── Repisas de la Casa de la Alberca (vanos de 1.5 m) ─────────────────────────
@conjunto("servicio_repisa_toallas", "Repisas de toallas por tamaño", variantes="AB", radio=34, tarde=True, esencial=True, donde="vano de 1.5 m de la Casa de la Alberca; origen en el piso, al fondo")
def servicio_repisa_toallas(c, var):
    a, b, m, n, _ = TABLAS
    for x in (-0.47, 0.0, 0.47):
        for k in range(4 if x else 3):
            _p(c, "toalla_grande", x, FONDO, a + k * 0.0645, rz=(k * 3) % 4 - 1.5)
    _rollos(c, ["toalla_rollo"], -0.57, b)
    for i, x in enumerate((-0.52, -0.175, 0.175, 0.52)):
        for k in range((4, 5, 4, 3)[i]):
            _p(c, "toalla_mediana" if i < 3 else "toalla_nino", x, FONDO, m + k * (0.049 if i < 3 else 0.066), rz=(k * 5) % 3 - 1)
    _rollos(c, ["toalla_rollo_arena"] if var == "A" else ["toalla_rollo", "toalla_rollo_arena"], -0.57, n, (9,))


@conjunto("servicio_repisa_almohadas", "Repisas de almohadas por color", variantes="AB", radio=34, tarde=True, esencial=True, donde="vano de 1.5 m de la Casa de la Alberca; origen en el piso, al fondo")
def servicio_repisa_almohadas(c, var):
    a, b, m, n, t = TABLAS
    for x in (-0.46, 0.02, 0.48):
        _p(c, "almohada_rulo", x, FONDO, a, ligero=True)
    _p(c, "almohada_rulo", -0.22, FONDO, a + 0.128, ligero=True); _p(c, "almohada_rulo", 0.25, FONDO, a + 0.128, ligero=True)
    o = ("almohada_lino", "almohada_mar", "almohada_coral") if var == "A" else ("almohada_mar", "almohada_lino", "almohada_coral")
    for z, q in zip((b, m, n), o):
        _paradas(c, q, (-0.47, 0.0, 0.47), z)
    _p(c, "almohada_palma", -0.47, FONDO, t); _p(c, "almohada_cuello", 0.0, FONDO - 0.03, t); _p(c, "almohada_palma", 0.47, FONDO, t)


@conjunto("servicio_repisa_sombreros", "Repisas de sombreros por talla", variantes="AB", radio=34, tarde=True, esencial=True, donde="vano de 1.5 m de la Casa de la Alberca; origen en el piso, al fondo")
def servicio_repisa_sombreros(c, var):
    a, b, m, n, t = TABLAS
    s = 1 if var == "A" else -1
    _p(c, "tabla_patada", -0.42 * s, FONDO + 0.02, a, rz=90, s=0.95); _p(c, "tabla_patada", 0.04 * s, FONDO + 0.02, a, rz=90, s=0.95); _p(c, "sombrero_nino", 0.52 * s, FONDO, a, rz=12)
    _p(c, "sombrero_nino", -0.50 * s, FONDO, b, rz=-8); _p(c, "visera_palma", -0.10 * s, FONDO - 0.05, b); _p(c, "visera_palma", -0.10 * s, FONDO - 0.05, b + 0.018); _p(c, "gorro_lino", 0.40 * s, FONDO, b, rz=20)
    _con_horma(c, "sombrero_isleno", -0.50 * s, FONDO, m, 6); _con_horma(c, "sombrero_pamela", 0.03 * s, FONDO + 0.03, m, -5); _con_horma(c, "sombrero_dorado", 0.53 * s, FONDO, m, -10)
    _con_horma(c, "sombrero_dorado", -0.53 * s, FONDO, n, -6); _con_horma(c, "sombrero_isleno", -0.10 * s, FONDO, n, 8); _con_horma(c, "sombrero_pamela_noche", 0.44 * s, FONDO + 0.02, n, 4)
    _con_horma(c, "gorro_lino", -0.45 * s, FONDO, t, 0); _con_horma(c, "sombrero_isleno", 0.42 * s, FONDO, t, -5)


@conjunto("servicio_repisa_batas", "Batas y pareos colgados, sandalias abajo", variantes="AB", radio=30, tarde=True, donde="vano de 1.5 m con barra a 2.02 m; origen en el piso, al fondo")
def servicio_repisa_batas(c, var):
    prendas = ("bata_lino", "bata_lino", "pareo_colgado", "bata_lino", "pareo_colgado")
    for i, q in enumerate(prendas if var == "A" else prendas[::-1]):
        _p(c, q, -0.50 + i * 0.25, FONDO + 0.02, 2.02, rz=90 + (i * 7) % 9 - 4)
    _p(c, "sandalias_cesta", -0.40, FONDO, TABLAS[1]); _p(c, "sandalias_cesta", 0.05, FONDO, TABLAS[1], rz=4); _p(c, "pareos_doblados", 0.48, FONDO, TABLAS[1])
    _p(c, "visor_nino", -0.42, FONDO, TABLAS[0]); _p(c, "brazaletes_nino", 0.02, FONDO, TABLAS[0]); _p(c, "gafas_nado", 0.46, FONDO, TABLAS[0])


@conjunto("servicio_repisa_ocio", "Nicho de mármol: música, lecturas y juegos", variantes="A", radio=26, tarde=True, donde="vano central de la Casa de la Alberca; origen en el piso, al fondo")
def servicio_repisa_ocio(c, var):
    a, b, m, n, t = TABLAS
    _p(c, "placa_casa", 0, 0.0, 1.90)
    _p(c, "audifonos", -0.52, FONDO, m, rz=8); _p(c, "audifonos", -0.24, FONDO, m, rz=-6); _p(c, "fundas_telefono", 0.13, FONDO + 0.02, m); _p(c, "cargadores", 0.51, FONDO + 0.02, m)
    _p(c, "novelas", -0.48, FONDO, b, rz=186); _p(c, "revistas", 0.0, FONDO, b, rz=180); _p(c, "novela_parada", 0.33, FONDO, b, rz=-12); _p(c, "novela_parada", 0.56, FONDO, b, rz=6)
    _p(c, "backgammon", -0.42, FONDO, a); _p(c, "domino", 0.12, FONDO, a); _p(c, "baraja", 0.50, FONDO, a, rz=180)


# ── Mostrador y costados ──────────────────────────────────────────────────────
@conjunto("servicio_mostrador_alberca", "Mostrador de la Casa de la Alberca: aguas y toallas frías", variantes="AB", radio=30, tarde=True, esencial=True, donde="cubierta de mármol de 4.2 × 0.6 m; origen al centro, el huésped en +Y")
def servicio_mostrador_alberca(c, var):
    _p(c, "agua_pepino", -1.80, 0.0, 0); _p(c, "agua_sandia", -1.53, -0.03, 0); _p(c, "vasos_boca_abajo", -1.20, 0.02, 0)
    _p(c, "toallas_hielo", -0.58, 0.04, 0); _p(c, "pinza_toallas", -0.31, 0.08, 0, rz=18)
    _p(c, "timbre_sol", 0.0, 0.15, 0)


@conjunto("servicio_mostrador_piel", "Mostrador de la Casa de la Alberca: sol, lentes y algo helado", variantes="AB", radio=26, tarde=True, donde="mismo marco que servicio_mostrador_alberca")
def servicio_mostrador_piel(c, var):
    _p(c, "pizarra_agua", -0.02, -0.13, 0)
    _p(c, "protector_trio", 0.44, -0.02, 0); _p(c, "despues_del_sol", 0.67, 0.0, 0, rz=-8); _p(c, "bruma_mineral", 0.75, 0.09, 0)
    _p(c, "lentes_charola", 1.10, 0.03, 0, rz=0); _p(c, "limpialentes", 1.39, 0.10, 0)
    _p(c, "fruta_hielo" if var == "A" else "paletas_hielo", 1.76, 0.0, 0)
    if var == "B":
        _p(c, "paleta_mango", 1.50, -0.14, 0, rz=70)


@conjunto("servicio_sombrillas", "Paragüero con sombrillas de mano y de sol", variantes="AB", radio=30, tarde=True, esencial=True, donde="de piso, junto a un mostrador de alberca o a una puerta")
def servicio_sombrillas(c, var):
    _p(c, "paraguero", 0, 0, 0)
    for i, q in enumerate(("sombrilla_mano", "sombrilla_sol", "sombrilla_mano_mar", "sombrilla_mano", None, "sombrilla_mano_mar") if var == "A" else ("sombrilla_mano_mar", None, "sombrilla_mano", "sombrilla_sol", "sombrilla_mano", None)):
        if q:
            _p(c, q, -0.137 + (i % 3) * 0.137, -0.045 + (i // 3) * 0.09, 0.056, rx=(3, -2.5)[i // 3], ry=((i % 3) - 1) * 2.5, rz=(i * 53) % 80 - 40, ligero=True)


@conjunto("servicio_nado", "Churros en cesta y aro colgado", variantes="A", radio=26, tarde=True, donde="contra un muro o celosía; origen en el piso, +Y al frente")
def servicio_nado(c, var):
    _p(c, "churros", 0, 0.22, 0); _p(c, "aro_rayas", 0.0, 0.035, 1.72, rz=0)


@conjunto("servicio_flotador", "Flotador de concha en el agua", variantes="A", radio=34, donde="sobre el agua de la alberca (z = nivel del agua)")
def servicio_flotador(c, var):
    _p(c, "flotador_concha", 0, 0, -0.03)


@conjunto("servicio_revistero", "Revistero con prensa de la isla", variantes="A", radio=22, tarde=True, donde="de piso, junto a un sillón o a un mostrador")
def servicio_revistero(c, var):
    _p(c, "revistero", 0, 0, 0)


@conjunto("servicio_cesto", "Cesto para la toalla usada", variantes="A", radio=30, tarde=True, esencial=True, donde="de piso, discreto, junto a camastros, regaderas y jacuzzis")
def servicio_cesto(c, var):
    _p(c, "cesto_usadas", 0, 0, 0)


def _tendida(c, plana, tela, greca):
    """Toalla de rizo extendida; sigue la colchoneta y dobla con el respaldo (o plana, para una cama)."""
    import math
    L, q = 1.70, math.radians(38)
    def f(u, v):                                                                 # sigue la colchoneta y dobla con el respaldo
        s = -0.86 + L * v
        y, z = (s, 0.0) if plana or s < 0.45 else (0.45 + (s - 0.45) * math.cos(q), (s - 0.45) * math.sin(q))
        onda = 0.004 * math.sin(9 * v + 2 * u) * math.sin(math.pi * v)
        return ((u - 0.5) * 0.60 + onda, y, z + 0.010 + 0.003 * math.sin(23 * v) * math.sin(5 * u))
    c.rejilla(f, 6, 26, "rizo", tela)
    for v in (0.045, 0.955):                                                     # la greca turquesa de la casa, en las dos cabeceras
        c.rejilla(lambda u, w, v=v: (lambda p: (p[0], p[1], p[2] + 0.002))(f(u, v - 0.010 + 0.020 * w)), 6, 1, "rizo", greca)


# ── Donde uno se tiende ───────────────────────────────────────────────────────
@conjunto("servicio_camastro", "Camastro vestido: rulo para la nuca y toalla", variantes="ABCD", radio=20, donde="sobre la colchoneta; origen al centro del camastro, +Y hacia la cabecera")
def servicio_camastro(c, var):
    # La toalla va tendida: quien se acuesta queda encima, sin atravesar nada. Lo suelto (sombrero, libros) vive en la mesita
    if var in "AC":
        _tendida(c, False, "#f4efe4", "#5fa3a0" if var == "A" else "#c6ae87")
    z = 0.390 if var in "AC" else 0.375
    _p(c, {"A": "almohada_rulo", "B": "almohada_rulo", "C": "almohada_palma", "D": "almohada_mar"}[var], 0, 0.90, z + (0.025 if var == "C" else 0), rx=38)
    if var in "BD":
        _p(c, "toalla_rollo", 0, -0.955, 0.0)


@conjunto("servicio_mesita_sol", "Mesita entre camastros, con su timbre", variantes="ABCD", radio=18, tarde=True, donde="mesa auxiliar de teca de 32 a 46 cm; +Y hacia el huésped")
def servicio_mesita_sol(c, var):
    _p(c, "timbre_sol", 0.10, 0.07, 0)
    if var == "A":
        _p(c, "bruma_mineral", -0.10, 0.06, 0); _p(c, "limonada", 0.02, -0.07, 0)
    elif var == "B":
        _p(c, "banderin", -0.10, -0.06, 0); _p(c, "agua_jamaica", 0.05, -0.06, 0)
    elif var == "C":
        _p(c, "despues_del_sol", -0.09, 0.04, 0); _p(c, "coco_frio", 0.05, -0.05, 0, s=0.9)
    else:
        _p(c, "aceite_coco", -0.10, 0.05, 0); _p(c, "limonada", 0.03, -0.08, 0)


@conjunto("servicio_balinesa", "Cama balinesa vestida", variantes="AB", radio=22, donde="sobre el colchón; origen al centro, la cabecera en −Y")
def servicio_balinesa(c, var):
    for x, g in ((-0.52, 4), (0.50, -5)):
        _p(c, "almohada_rayas", x, -0.60, 0.155, rx=-66, rz=g)
    _p(c, "cobija_brisa", 0.62, 0.72, 0.0, rz=8)
    _p(c, "charola_teca", -0.42, 0.62, 0.0, rz=-6); _p(c, "brochetas_fruta" if var == "A" else "agua_jamaica", -0.52, 0.62, 0.012); _p(c, "toallitas_calientes" if var == "A" else "abanico_palma", -0.32, 0.62, 0.012, s=0.8 if var == "A" else 0.7)


@conjunto("servicio_hamaca", "Almohaditas de la hamaca", variantes="ABC", radio=22, donde="sobre la tela de la hamaca; origen en el punto más bajo, +Y hacia la cabeza")
def servicio_hamaca(c, var):
    q = {"A": ("almohada_mar", "almohada_lino"), "B": ("almohada_coral", "almohada_lino"), "C": ("almohada_lino", "almohada_mar")}[var]
    _p(c, q[0], 0.03, 0.80, 0.155, rx=26, rz=3); _p(c, q[1], -0.05, 0.50, 0.085, rx=36, rz=-9)


@conjunto("servicio_cortesia", "Mesa de cortesía al atardecer", variantes="AB", radio=26, donde="mesa de 2.2 × 0.8 m (el largo en X); el huésped en +Y")
def servicio_cortesia(c, var):
    _p(c, "petits_piso", -0.72, 0.02, 0); _p(c, "brochetas_fruta", -0.36, 0.08, 0); _p(c, "toallitas_calientes", -0.36, -0.17, 0)
    for i in range(4):
        _p(c, "copa_espumoso_servida", -0.05 + (i % 2) * 0.10, 0.10 - (i // 2) * 0.11, 0)
    _p(c, "enfriador_marmol", 0.20, -0.06, 0); _p(c, "lampara_lectura", 0.38, -0.16, 0); _p(c, "aguas_hielera", 0.70, 0.0, 0, s=0.92)
    _p(c, "chocolates_caja" if var == "A" else "copitas_licor", 0.42, 0.14, 0)


@conjunto("servicio_charola_camastro", "Charola con toallas frías y agua", variantes="A", radio=14, donde="borde del jacuzzi y mesas bajas")
def servicio_charola_camastro(c, var):
    _p(c, "charola_teca", 0, 0, 0); _p(c, "toalla_cara", -0.05, 0.03, 0.011); _p(c, "bruma_mineral", 0.16, 0.05, 0.011); _p(c, "aceite_coco", 0.16, -0.05, 0.011)


# ── Versiones chicas: club de playa, spa, suites y villas ─────────────────────
@conjunto("servicio_armario_playa", "Armario del club de playa, surtido", variantes="A", radio=30, esencial=True, donde="armario de tres vanos (2.8 m) de servicio.py; origen en el piso, al fondo")
def servicio_armario_playa(c, var):
    a, b, m, n, t = TABLAS
    X = (-0.92, 0.0, 0.92)
    for k in range(4):
        _p(c, "toalla_grande", X[0] - 0.19, FONDO, a + k * 0.0645, rz=k % 2); _p(c, "toalla_mediana", X[0] + 0.22, FONDO, a + k * 0.049)
    _rollos(c, ["toalla_rollo", "toalla_rollo_arena"], X[0] - 0.355, b, (6, 5)); _con_horma(c, "sombrero_isleno", X[0] - 0.19, FONDO, m + 0.0); _con_horma(c, "sombrero_dorado", X[0] + 0.20, FONDO, m)
    _con_horma(c, "sombrero_pamela", X[0], FONDO + 0.02, n)
    _p(c, "sandalias_cesta", X[1] - 0.18, FONDO, a); _p(c, "gorro_lino", X[1] + 0.22, FONDO, a); _p(c, "novelas", X[1] - 0.22, FONDO, b, rz=184); _p(c, "domino", X[1] + 0.18, FONDO, b)
    _p(c, "protector_trio", X[1] - 0.22, FONDO + 0.06, m); _p(c, "lentes_charola", X[1] + 0.19, FONDO + 0.05, m, s=0.9)
    _p(c, "pizarra_agua", X[1], FONDO - 0.06, n)
    _paradas(c, "almohada_mar", (X[2] - 0.21, X[2] + 0.22), b); _paradas(c, "almohada_lino", (X[2] - 0.21, X[2] + 0.22), n); _p(c, "almohada_rulo", X[2] - 0.21, FONDO, a); _p(c, "almohada_rulo", X[2] + 0.22, FONDO, a)
    _p(c, "agua_sandia", X[2] - 0.22, FONDO + 0.05, m); _p(c, "vasos_boca_abajo", X[2] + 0.16, FONDO + 0.05, m)


@conjunto("servicio_armario_spa", "Armario del spa, surtido", variantes="A", radio=26, esencial=True, donde="armario de tres vanos (2.8 m) de servicio.py; origen en el piso, al fondo")
def servicio_armario_spa(c, var):
    a, b, m, n, t = TABLAS
    X = (-0.92, 0.0, 0.92)
    for k in range(4):
        _p(c, "toalla_grande", X[0], FONDO, a + k * 0.0645, rz=k % 2)
    _rollos(c, ["toalla_rollo"], X[0] - 0.355, b, (6, 5)); _rollos(c, ["toalla_rollo_arena"], X[0] - 0.355, n, (6,)); _p(c, "toalla_cara", X[0] - 0.18, FONDO + 0.03, m); _p(c, "despues_del_sol", X[0] + 0.12, FONDO + 0.05, m); _p(c, "bruma_mineral", X[0] + 0.24, FONDO + 0.05, m)
    for i in range(4):
        _p(c, "bata_lino", X[1] - 0.30 + i * 0.20, FONDO + 0.02, 2.02, rz=90 + (i * 5) % 7 - 3)
    _p(c, "sandalias_cesta", X[1] - 0.18, FONDO, a); _p(c, "sandalias_par", X[1] + 0.22, FONDO, a)
    _p(c, "agua_pepino", X[2] - 0.22, FONDO + 0.05, m); _p(c, "vasos_boca_abajo", X[2] + 0.16, FONDO + 0.05, m); _paradas(c, "almohada_lino", (X[2] - 0.21, X[2] + 0.22), b)
    _p(c, "almohada_cuello", X[2] - 0.20, FONDO, a); _p(c, "almohada_cuello", X[2] + 0.18, FONDO, a, rz=30); _p(c, "pashminas", X[2] - 0.18, FONDO, n); _p(c, "novelas", X[2] + 0.22, FONDO, n, rz=176)


@conjunto("servicio_baul", "Baúl de alberca abierto, surtido", variantes="ABC", radio=20, donde="de piso, junto a la alberca de la villa; +Y hacia el agua")
def servicio_baul(c, var):
    _p(c, "baul_alberca", 0, 0, 0)
    z = 0.342
    for i in range(3):
        for f in range(2):
            _p(c, "toalla_rollo" if (i + f) % 2 else "toalla_rollo_arena", -0.42 + i * 0.13, 0.0, z + f * 0.112, rz=90)
    _p(c, {"A": "almohada_mar", "B": "almohada_coral", "C": "almohada_lino"}[var], 0.13, -0.10, z + 0.135, rx=70); _p(c, {"A": "sombrero_isleno", "B": "sombrero_pamela", "C": "sombrero_dorado"}[var], 0.30, 0.0, z + 0.02, rz=14, s=0.74 if var == "B" else 0.92)
    _p(c, "protector_trio", 0.10, 0.12, z, s=0.8) if var != "B" else _p(c, "despues_del_sol", 0.02, 0.13, z)


@conjunto("servicio_banca_baul", "Banca-baúl de la suite con toallas y sombrero", variantes="AB", radio=16, donde="terraza de la suite, contra el muro o el barandal; +Y al frente")
def servicio_banca_baul(c, var):
    _p(c, "baul_plano", 0, 0, 0); _p(c, "toalla_grande", -0.22, 0, 0.462, rz=2); _p(c, "toalla_mediana", -0.22, 0, 0.526, rz=-2)
    _p(c, "sombrero_isleno" if var == "A" else "sombrero_pamela_noche", 0.22, 0.0, 0.458, rz=-12)


# ── Lo que el anfitrión pone en la mano (ningún edificio lo ancla: lo coloca web/mundo/js/objetos/usos_servicio.js) ─────
@conjunto("servicio_mano_toalla", "Toalla doblada, en la mano", variantes="A", radio=8, donde="en la mano del huésped; aparece al pedirla")
def servicio_mano_toalla(c, var):
    _p(c, "toalla_grande", 0, 0, 0)


@conjunto("servicio_mano_toalla_tendida", "Toalla tendida: A en camastro, B en cama balinesa o arena", variantes="AB", radio=20, donde="sobre la colchoneta; origen al centro del camastro, +Y hacia la cabecera")
def servicio_mano_toalla_tendida(c, var):
    _tendida(c, var == "B", "#f4efe4", "#5fa3a0")


@conjunto("servicio_mano_almohada", "Almohadita, en la mano o puesta", variantes="ABC", radio=20, donde="en la mano del huésped, o en la hamaca o el camastro de junto")
def servicio_mano_almohada(c, var):
    _p(c, {"A": "almohada_mar", "B": "almohada_lino", "C": "almohada_coral"}[var], 0, 0, 0)


@conjunto("servicio_mano_sombrero", "Sombrero, en la mano o puesto", variantes="ABC", radio=20, donde="en la mano del huésped, o en el camastro de junto")
def servicio_mano_sombrero(c, var):
    _p(c, {"A": "sombrero_isleno", "B": "sombrero_pamela", "C": "sombrero_dorado"}[var], 0, 0, 0)


@conjunto("servicio_mano_sombrilla", "Sombrilla de mano abierta", variantes="A", radio=20, donde="en la mano del huésped")
def servicio_mano_sombrilla(c, var):
    _p(c, "sombrilla_abierta", 0, 0, 0)


@conjunto("servicio_mano_cobija", "Cobija: A doblada, B sobre las piernas", variantes="AB", radio=12, donde="en la mano del huésped, o sobre las piernas al sentarse")
def servicio_mano_cobija(c, var):
    if var == "A":
        _p(c, "cobija_brisa", 0, 0, 0)
    else:
        import math
        c.rejilla(lambda u, v: ((u - 0.5) * 0.74, 0.42 * (1 - v) if v < 0.5 else 0.21 + 0.03 * math.sin(6 * v), 0.012 + 0.05 * math.sin(math.pi * u) - (max(0.0, v - 0.5) * 0.95)), 10, 14, "textil", "#e6dcc6")


@conjunto("servicio_mano_toallita", "Toallita en la mano: A fría, B caliente", variantes="AB", radio=8, donde="en la mano del huésped; aparece al tomarla")
def servicio_mano_toallita(c, var):
    with c.en(-0.075, 0, 0.022, ry=90):
        c.cilindro(0.022, 0.15, "rizo", 12, "#f4efe4" if var == "B" else "#e4efec")
    with c.en(-0.012, 0, 0.022, ry=90):
        c.cilindro(0.0228, 0.024, "rizo", 12, "#cf6f4e" if var == "B" else "#5fa3a0")
