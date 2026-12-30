# RLR · Isla La Encantada — Ricardo López Reyero
# Conjuntos de la familia SERVICIO, segunda parte: el RESTAURANTE. La recepción con su atril, el guardarropa, los carros que
# llegan a la mesa (vinos, quesos, postres, café, panes), el té, la banca de la brisa y la mesa del chef.
# Aquí se dice qué hay en cada carro y en cada tabla; en dónde se para cada uno lo dice herramientas/estudio/servicio.py.
from familias.servicio import ATLAS
from lib import OBJETOS, conjunto

_RLR = "Ricardo López Reyero"


def _p(c, id_, *a, **k):
    c.pon("servicio_" + id_ if "servicio_" + id_ in OBJETOS else id_, *a, **k)


@conjunto("servicio_atril", "Atril de recepción con su libro", variantes="A", radio=26, esencial=True, donde="entrada del restaurante, de piso; el huésped en +Y, el maître en −Y")
def servicio_atril(c, var):
    _p(c, "atril", 0, 0, 0)
    _p(c, "libro_reservas", 0.0, -0.01, 1.004, rx=9)
    _p(c, "pluma_fuente", 0.245, 0.10, 1.022, rx=9, s=0.8); _p(c, "lampara_atril", -0.235, 0.13, 1.026, rx=0, s=0.95)


@conjunto("servicio_guardarropa", "Guardarropa: burro de latón con abrigos y sombreros", variantes="AB", radio=20, donde="de piso, contra el muro (1.3 × 0.5 m), junto a la recepción")
def servicio_guardarropa(c, var):
    _p(c, "burro_laton", 0, 0, 0)
    for i, q in enumerate(("abrigo_lino", None, "mascada_colgada", None, "abrigo_lino", None) if var == "A" else ("mascada_colgada", "abrigo_lino", None, None, None, "abrigo_lino")):
        if q:
            _p(c, q, -0.42 + i * 0.17, 0, 1.605, rz=90 + (i * 11) % 13 - 6)
    for x, g in ((-0.33, 8), (0.05, -14)):
        _p(c, "panama_guardado", x, 0, 0.165, rz=g)
    _p(c, "fichas_guardarropa", 0.42, 0.0, 0.165, rz=6)


@conjunto("servicio_banquito", "Banquito para la bolsa, junto a la mesa", variantes="ABC", radio=15, donde="de piso, a un costado de la silla")
def servicio_banquito(c, var):
    _p(c, "banquito_bolsa", 0, 0, 0)
    _p(c, "bolsa_noche", 0, 0, 0.292, rz=6) if var == "A" else _p(c, "pashminas", 0, 0, 0.29, rz=3, s=0.92) if var == "B" else _p(c, "panama_guardado", 0, 0, 0.292, rz=20)


@conjunto("servicio_cobijas", "Canasta de cobijas para la brisa", variantes="A", radio=20, donde="de piso, en las terrazas donde se cena")
def servicio_cobijas(c, var):
    _p(c, "canasta_cobijas", 0, 0, 0)


@conjunto("servicio_cobija_silla", "Cobija en el respaldo de la silla", variantes="A", radio=16, donde="cuelga del respaldo; origen en el canto de arriba")
def servicio_cobija_silla(c, var):
    _p(c, "cobija_silla", 0, 0, 0)


@conjunto("servicio_mesa_lado", "Un detalle a un lado de la mesa para dos", variantes="ABCDEFGH", radio=15, donde="sobre el mantel, en el lado libre de una mesa para dos; +Y hacia afuera de la mesa")
def servicio_mesa_lado(c, var):
    if var == "A":
        _p(c, "lampara_mesa_sin_cable", 0, 0.0, 0, s=0.9)
    elif var == "B":
        _p(c, "lampara_lectura", -0.07, 0.02, 0); _p(c, "lupa_carta", 0.07, 0.0, 0, rz=12)
    elif var == "C":
        _p(c, "toallitas_calientes", 0, 0.0, 0, s=0.85)
    elif var == "D":
        _p(c, "abanicos_caja", 0, 0.0, 0, s=0.9)
    elif var == "E":
        _p(c, "caviar", 0, 0.0, 0, s=0.86)
    elif var == "F":
        _p(c, "cobertor_mesa", 0.10, 0.135, 0); _p(c, "enfriador_marmol", 0, 0.0, 0, s=0.95)
    elif var == "G":
        _p(c, "mariscos_juego", 0, 0.0, 0, rz=90, s=0.9)
    else:
        _p(c, "aceites_trio", 0, 0.02, 0, s=0.9)


@conjunto("servicio_nino", "Lugar de niño: juego de colores, cubiertos y vasito", variantes="A", radio=15, donde="sobre el mantel, en el lado libre de la mesa; +Y hacia el niño")
def servicio_nino(c, var):
    _p(c, "menu_infantil", 0, 0.0, 0, rz=180, s=0.8); _p(c, "cubiertos_nino", 0.17, 0.02, 0, rz=0, s=0.9); _p(c, "vasito_nino", -0.17, -0.02, 0)


@conjunto("servicio_periquera", "Periquera con su babero de lino", variantes="A", radio=18, donde="de piso, junto a la mesa; el niño ve hacia +Y")
def servicio_periquera(c, var):
    _p(c, "periquera", 0, 0, 0); _p(c, "babero_lino", 0.0, 0.17, 0.668, s=0.8)


# ── Los carros ────────────────────────────────────────────────────────────────
@conjunto("servicio_carro_vinos", "Carro de vinos y decantación", variantes="A", radio=20, donde="de piso, junto a la cava; el sommelier en −Y")
def servicio_carro_vinos(c, var):
    _p(c, "carro_vinos", 0, 0, 0)
    _p(c, "decantador_cisne", -0.30, 0.04, 0.84, rz=20); _p(c, "decantador_ancho", -0.05, 0.06, 0.84); _p(c, "cuna_botella", 0.12, -0.13, 0.84, rz=8); _p(c, "candil_decantar", 0.32, 0.09, 0.84)
    _p(c, "filtro_plata", -0.13, -0.14, 0.84); _p(c, "corchos_bandeja", -0.32, -0.14, 0.84)
    _p(c, "copas_colgadas", -0.20, 0.0, 0.50); _p(c, "copas_colgadas", 0.18, 0.0, 0.50)
    for i in range(6):
        c.pon("botella_vino_tinto", -0.31 + i * 0.124, 0.02 * (-1) ** i, 0.22, rz=180 + (i * 17) % 30 - 15, s=0.82, ligero=True)


@conjunto("servicio_carro_quesos", "Carro de quesos", variantes="A", radio=20, donde="de piso, contra un muro o junto a la mesa; el huésped en +Y")
def servicio_carro_quesos(c, var):
    _p(c, "carro_quesos", 0, 0, 0)
    _p(c, "campana_queso", -0.27, 0.0, 0.84); _p(c, "queso_azul", 0.02, 0.10, 0.84, rz=20, s=0.9); _p(c, "queso_ceniza", 0.05, -0.12, 0.86, rz=10); _p(c, "queso_hoja", 0.24, 0.10, 0.842); _p(c, "cuchillos_queso", 0.33, -0.09, 0.84, rz=4)
    _p(c, "queso_curado", -0.27, 0.0, 0.866, rz=30, s=0.82)
    _p(c, "frutas_queso", -0.24, 0.02, 0.54); _p(c, "miel_panal", 0.02, 0.0, 0.54); _p(c, "grisines", 0.24, 0.0, 0.54, s=0.9)
    for x in (-0.22, 0.10):
        _p(c, "pila_platos" if "pila_platos" in OBJETOS else "queso_hoja", x, 0, 0.24, s=0.8)


@conjunto("servicio_carro_postres", "Carro de postres", variantes="A", radio=20, donde="de piso, contra un muro; el huésped en +Y")
def servicio_carro_postres(c, var):
    _p(c, "carro_postres", 0, 0, 0)
    _p(c, "tarta_limon", -0.34, 0.05, 0.82, rz=20); _p(c, "macarons_torre", -0.09, -0.06, 0.82); _p(c, "milhojas", 0.12, 0.12, 0.82); _p(c, "copa_mousse", 0.13, -0.11, 0.82); _p(c, "fruta_glaseada", 0.38, 0.0, 0.82)
    _p(c, "opera", -0.30, 0.0, 0.42); _p(c, "campana_ovalada", 0.14, 0.0, 0.42, s=0.9)


@conjunto("servicio_carro_cafe", "Carro de café y digestivos", variantes="A", radio=20, donde="de piso, contra un muro; el huésped en +Y")
def servicio_carro_cafe(c, var):
    _p(c, "carro_cafe", 0, 0, 0)
    _p(c, "sifon_cafe", -0.29, 0.02, 0.84); _p(c, "prensa_cafe", -0.10, -0.08, 0.84, rz=30); _p(c, "digestivos_trio", 0.17, -0.09, 0.84); _p(c, "chocolates_caja", 0.04, 0.12, 0.84); _p(c, "azucarera_cristal", 0.28, 0.10, 0.84)
    _p(c, "copitas_licor", -0.20, 0.0, 0.55); 
    for i in range(6):
        c.pon("taza_cafe", 0.02 + (i % 3) * 0.125, -0.07 + (i // 3) * 0.13, 0.55, rz=40 * i)
    _p(c, "recogemigas", -0.24, 0, 0.26, rz=20); _p(c, "digestivos_trio", 0.12, 0.0, 0.26)


@conjunto("servicio_carro_panes", "Carro de panes, aceites y sales", variantes="A", radio=20, donde="de piso, contra un muro; el huésped en +Y")
def servicio_carro_panes(c, var):
    _p(c, "carro_panes", 0, 0, 0)
    _p(c, "pan_campo", -0.24, -0.06, 0.82, rz=25); _p(c, "pan_focaccia", 0.06, -0.09, 0.82, rz=-4); _p(c, "aceites_trio", 0.26, 0.05, 0.82, rz=90, s=0.9); _p(c, "grisines", 0.05, 0.12, 0.82, s=0.8); _p(c, "mantequilla_molde", -0.22, 0.14, 0.82, rz=6)
    _p(c, "bolillitos", -0.17, 0.0, 0.24); _p(c, "sales_trio", 0.19, 0.03, 0.24, rz=5)


# ── Aparadores, gueridón y mesa del chef ──────────────────────────────────────
@conjunto("servicio_te", "Estación de té", variantes="A", radio=22, esencial=True, donde="aparador de 1.5 × 0.5 m; origen al centro de la cubierta, +Y al frente")
def servicio_te(c, var):
    _p(c, "samovar", -0.52, -0.02, 0); _p(c, "latas_te", -0.14, -0.12, 0); _p(c, "tetera_hierro", -0.24, 0.10, 0, rz=25); _p(c, "reloj_te", -0.02, 0.07, 0, rz=-10)
    for i in range(4):
        c.pon("taza_cafe", 0.14 + (i % 2) * 0.13, -0.05 + (i // 2) * 0.13, 0, rz=40 + 25 * i)
    _p(c, "miel_panal", 0.42, 0.09, 0); _p(c, "azucarera_cristal", 0.44, -0.11, 0); _p(c, "difusor_mesa", 0.63, -0.10, 0)


@conjunto("servicio_brisa", "Banca de la brisa: cobijas, abanicos y lentes", variantes="A", radio=24, esencial=True, donde="aparador de 1.5 × 0.5 m junto a la salida a las terrazas; origen al centro de la cubierta, +Y al frente")
def servicio_brisa(c, var):
    _p(c, "cobija_brisa", -0.50, 0.0, 0, rz=1); _p(c, "cobija_brisa", -0.50, 0.0, 0.088, rz=-2); _p(c, "pashminas", -0.10, -0.02, 0)
    _p(c, "abanicos_caja", 0.21, 0.10, 0); _p(c, "lentes_estuche", 0.52, 0.07, 0); _p(c, "difusor_mesa", 0.22, -0.13, 0); _p(c, "lampara_mesa_sin_cable", 0.60, -0.14, 0)


@conjunto("servicio_cartas", "Cartas de piel y toallitas para llevar a la mesa", variantes="A", radio=20, donde="repisa baja del aparador (z 0.45); origen al centro, +Y al frente")
def servicio_cartas(c, var):
    _p(c, "menus_piel", -0.42, 0, 0, rz=183); _p(c, "carta_vinos", -0.10, 0, 0, rz=178); _p(c, "humidificador", 0.32, 0, 0)


@conjunto("servicio_gueridon", "Gueridón con la campana de plata", variantes="AB", radio=20, donde="mesita redonda de servicio de 0.6 m junto a la mesa; +Y hacia el huésped")
def servicio_gueridon(c, var):
    _p(c, "campana_grande", 0, 0.03, 0)
    if var == "A":
        _p(c, "abanico_sandalo", 0.0, -0.17, 0, rz=0, s=0.6)
    else:
        _p(c, "porta_menu", 0.0, -0.19, 0, rz=180, s=0.7)


@conjunto("servicio_mesa_chef", "Mesa del chef vestida", variantes="A", radio=22, donde="mesa de 2.6 × 1.05 m frente al pase; el chef en −Y")
def servicio_mesa_chef(c, var):
    _p(c, "placa_chef", 0.0, -0.13, 0, rz=0); _p(c, "hierbas_chef", 0.0, 0.10, 0); _p(c, "mortero", 0.36, 0.0, 0); _p(c, "lampara_mesa_sin_cable", -0.42, 0.0, 0); _p(c, "lampara_mesa_sin_cable", 0.72, 0.0, 0)
    _p(c, "cuchillos_chef", -1.02, 0.0, 0.0, rz=90, s=0.8); _p(c, "sales_trio", 1.06, 0.0, 0, rz=90)


@conjunto("servicio_florero", "Florero alto de piso", variantes="A", radio=30, esencial=True, donde="de piso, a los lados de la entrada")
def servicio_florero(c, var):
    _p(c, "florero_alto", 0, 0, 0)


# ── Lo que se toma en la mano o aparece al usarse (lo coloca web/mundo/js/objetos/usos_servicio.js) ─────
@conjunto("servicio_mano_carta", "La carta abierta", variantes="A", radio=8, donde="en la mano del huésped; el texto se lee desde −Y")
def servicio_mano_carta(c, var):
    u = ATLAS.uv("platillos"); m = (u[0] + u[2]) / 2
    for s in (-1, 1):
        with c.en(0, 0, 0, ry=-9 * s):
            with c.en(s * 0.122, 0, 0.0):
                c.caja(0.244, 0.34, 0.004, "cuero", "#33443c", r=0.001)
            with c.en(s * 0.118, 0, 0.0052):
                c.lamina(0.226, 0.316, ATLAS.material, uv=(m, u[1], u[2], u[3]) if s > 0 else (u[0], u[1], m, u[3]))


@conjunto("servicio_mano_bocado", "Un bocado: A paleta de mango, B queso, C chocolate, D macarrón, E pan", variantes="ABCDE", radio=8, donde="en la mano del huésped; aparece al probar")
def servicio_mano_bocado(c, var):
    if var == "A":
        _p(c, "paleta_mango", 0, 0, 0)
    elif var == "B":
        with c.en(0, 0, 0):
            c.extrusion([(-0.022, -0.012), (0.024, 0.0), (-0.022, 0.012)], 0.012, "comida", "#ecd08a", bisel=0.0015)
    elif var == "C":
        c.caja(0.024, 0.024, 0.014, "comida_brillo", "#4a2a1c", r=0.004)
    elif var == "D":
        for z, k in ((0.0, "#cfe0c4"), (0.009, "#f6efe0"), (0.0125, "#cfe0c4")):
            with c.en(0, 0, z):
                c.cilindro(0.020 if k != "#f6efe0" else 0.018, 0.009 if k != "#f6efe0" else 0.0036, "comida", 18, k)
    else:
        with c.en(0, 0, 0):
            c.caja(0.058, 0.040, 0.014, "comida", "#e6c58e", r=0.006); c.caja(0.060, 0.042, 0.006, "comida", "#a8682f", r=0.003)


@conjunto("servicio_bajo_campana", "Lo que hay bajo la campana", variantes="AB", radio=10, donde="mismo marco que servicio_campana_grande")
def servicio_bajo_campana(c, var):
    c.pon("plato_base_laton", 0, 0, 0, s=0.84)      # el platillo lo pone la web al levantar la campana (usos_servicio.js → capa_platillos.js)
