# RLR · Isla La Encantada — Ricardo López Reyero
# Conjuntos de la familia HABITACIÓN: cómo se acomoda lo chico en cada rincón del cuarto. Los piden kit.py (con el
# parámetro `vestir` de cada mueble) y arquitectura.py. El radio es corto (10–14 m): fuera del cuarto no se dibujan.
#
# Marcos locales (origen y orientación):
#   placa_cuarto, recibidor_cuarto, terraza_tendedero   muro a la espalda (−Y), frente a +Y
#   puerta_herrajes   centro de la manija; +Y = lado del cuarto, −Y = pasillo; la hoja se extiende hacia −X
#   pasillo_puerta    piso, al pie de la puerta; +Y hacia el pasillo
#   closet_vestido    centro del tramo abierto, sobre los cajones; barra a +1.28 m y repisa a +1.45 m
#   cama_*            centro de la cama a nivel de piso, cabecera en −Y (colchón a 58–61 cm)
#   buro_izq/_der     centro de la cubierta del buró; la lámpara ocupa el lado de afuera
#   minibar_cafe      sobre la cubierta; respaldo a −0.23 y repisa alta a +0.50 m
#   consola_tele, mesa_salita, escritorio_hab, mesita   centro de la cubierta (en el escritorio, quien escribe está en +Y)
#   sofa_manta        arriba del brazo derecho · divan_vestido y camastro_toalla: sobre la colchoneta
from familias.habitacion import NUMEROS, _placa
from lib import conjunto
from sombra import junta, viste

_RLR = "Ricardo López Reyero"
V4 = "ABCD"
viste("habitacion")                                                # pliegues, fondos y contactos con su sombra, en todos los objetos de la familia


# ── Puerta y pasillo ────────────────────────────────────────────────────────────────────────────────────────
@conjunto("placa_cuarto", "Placa con el número del cuarto", variantes=NUMEROS, radio=13, donde="muro del pasillo, junto a la puerta, a 1.52 m")
def placa_cuarto(c, var):
    _placa(var)(c)
    c.usados["placa_numero"] = 1


@conjunto("puerta_herrajes", "Lector, mirilla y tarjetón de la puerta", variantes=V4, radio=11, donde="en la manija de la puerta del cuarto")
def puerta_herrajes(c, var):
    c.pon("cerradura_tarjeta", 0, -0.024, 0.105, rz=180)
    for g, y in ((0, 0.024), (180, -0.024)):
        c.pon("mirilla", -0.38, y, 0.49, rz=g)
    if var != "D":
        c.pon("tarjeton_arreglar" if var == "B" else "tarjeton_no_molestar", -0.055, -0.082 if var != "C" else 0.082, -0.268, rz=180 if var != "C" else 0)
    if var in "BD":
        c.pon("llavero_borla", -0.085, 0.082, -0.040, ry=-80)


@conjunto("pasillo_puerta", "Lo que espera afuera de la puerta", variantes=V4, radio=12, donde="piso del pasillo, frente a la puerta")
def pasillo_puerta(c, var):
    c.pon("tapete_entrada", 0, 0.32, 0)
    if var == "A":
        c.pon("periodico", 0.12, 0.29, 0.014, rz=193)
    elif var == "B":
        c.pon("caja_boleado", 0.62, 0.42, 0, rz=8); c.pon("zapatos_cuero", 0.60, 0.17, 0, rz=-7)
    elif var == "C":
        c.pon("charola_redonda", -0.72, 0.22, 0); c.pon("cloche", -0.72, 0.22, 0.012); c.pon("copa_agua", -0.60, 0.30, 0.012)
    else:
        c.pon("bolsa_compras", 0.66, 0.12, 0, rz=8); c.pon("periodico", -0.05, 0.33, 0.014, rz=175)


# ── Recibidor y clóset ──────────────────────────────────────────────────────────────────────────────────────
@conjunto("recibidor_cuarto", "Recibidor con maletero, perchero y repisa", variantes=V4, radio=12, donde="muro del recibidor (1.5 m de largo)")
def recibidor_cuarto(c, var):
    s = 1 if var in "AC" else -1                                   # el maletero de un lado; repisa con espejo y maletas de pie del otro
    x, xm = s * 0.24, s * -0.45
    c.pon("maletero", x, 0.25, 0); c.pon("perchero_pared", x, 0, 1.62)
    c.pon("repisa_llaves", xm, 0, 0.95); c.pon("espejito_sol", xm, 0, 1.30)
    c.pon("charola_llaves", xm - 0.10, 0.10, 0.99, rz=6); c.pon("tarjeta_llave", xm - 0.10, 0.10, 0.996, rz=20)
    c.pon("ranura_llave", x + s * 0.50, 0, 1.12); c.pon("tope_puerta", s * -0.72, 0.03, 0) if var == "A" else None
    g = lambda i: x - 0.32 + i * 0.16                              # ganchos del perchero
    if var == "A":
        c.pon("maleta_cuero", x - 0.02, 0.24, 0.49, rz=-3)
        c.pon("maleta_cabina", xm, 0.16, 0, rz=84); c.pon("sombrero_palma", g(1), 0.085, 1.50, rx=82, rz=186); c.pon("bolsa_playa", g(3), 0.12, 1.16, s=0.9)
        c.pon("lentes_sol", xm + 0.13, 0.09, 0.99, rz=20)
    elif var == "B":
        c.pon("bolso_viaje", x, 0.24, 0.49, rz=4)
        c.pon("maleta_rigida", xm, 0.19, 0, rz=94); c.pon("sombrero_palma", g(3), 0.085, 1.50, rx=80, rz=180); c.pon("paraguas", g(0), 0.055, 0.835)
        c.pon("llavero_borla", xm + 0.12, 0.10, 0.99, rz=30)
    elif var == "C":
        c.pon("bolsa_compras", x - 0.12, 0.22, 0.49, rz=-6); c.pon("bolsa_compras", x + 0.17, 0.26, 0.49, rz=10, s=0.82)
        c.pon("maleta_rigida", xm, 0.18, 0, rz=93); c.pon("bolsa_playa", g(3) + 0.05, 0.12, 1.16, s=0.9); c.pon("sombrero_palma", g(0) + 0.06, 0.085, 1.50, rx=82, rz=180)
        c.pon("vela_aromatica", xm + 0.14, 0.10, 0.99, s=0.9)
    else:
        c.pon("maleta_cuero", x, 0.24, 0.49, rz=4, s=0.94)
        c.pon("paraguero", xm, 0.17, 0); c.pon("paraguas", xm - 0.04, 0.16, 0.04, rx=5, rz=30, s=0.94); c.pon("paraguas", xm + 0.04, 0.19, 0.04, rx=6, rz=200, s=0.94)
        c.pon("bolsa_playa", g(0), 0.12, 1.16, s=0.9); c.pon("sombrero_palma", g(2) + 0.03, 0.085, 1.50, rx=82, rz=180); c.pon("periodico", xm + 0.10, 0.10, 0.99, rz=95, s=0.6)


@conjunto("closet_vestido", "Clóset con batas, ganchos y caja fuerte", variantes=V4, radio=11, donde="tramo abierto del clóset")
@junta(celdas=110, fuerza=0.42)
def closet_vestido(c, var):
    B, R = 1.29, 1.452
    col = {"A": ("bata_blanca", "bata_blanca", "camisa_lino", "guayabera"), "B": ("bata_arena", "bata_arena", "vestido_coral", None),
           "C": ("bata_blanca", "bata_arena", "vestido_mar", "camisa_lino"), "D": ("bata_blanca", "bata_blanca", None, "guayabera")}[var]
    for i, id_ in enumerate(col):                                   # las prendas van de canto; se abren un poco para que se lean
        if id_:
            c.pon(id_, -0.40 + i * 0.165, 0, B, rz=90 + (22, 15, 19, 14)[i], s=0.98)
    for i in range(3):
        with c.en(0.20 + i * 0.085, 0, B, rz=84 + 5 * i):
            c.pon("gancho_faldas" if i == 2 else "gancho_madera", 0, 0, -0.21 if i == 2 else -0.177, rz=(-3, 4, 0)[i])
    c.pon("cobija_extra", -0.28, 0.0, R, rz=-2.5); c.pon("almohada_extra", 0.20, 0.01, R - 0.02, rz=3, s=0.92)
    c.pon("caja_fuerte", 0.29, -0.02, 0, s=0.92)
    pan = "pantuflas_blancas" if var in "AD" else "pantuflas_arena"
    c.pon(pan, -0.33, 0.06, 0, rz=4 if var in "AC" else -5, s=0.96)
    if var in "AC":
        c.pon("plancha_vapor", 0.23, 0.0, 0.214, rz=70); c.pon("cepillo_ropa", 0.39, 0.06, 0.214, rz=20, s=0.9)
        c.pon("lista_lavanderia", -0.06, 0.10, 0, rz=172); c.pon("calzador", 0.505, -0.20, 0.0)
    else:
        c.pon("bolsa_lavanderia", 0.29, -0.02, 0.214, s=0.80); c.pon("ropa_doblada", -0.06, 0.0, 0, rz=4, s=0.95); c.pon("cinturones", -0.055, 0.02, 0.115, rz=-9)
        c.pon("burro_planchar", 0.495, 0.0, 0.0, rz=90, s=0.98)
    c.pon("tenis_lona" if var in "AB" else "zapatos_cuero", -0.62, 0.52, -0.515, rz=-14)


# ── Cama ────────────────────────────────────────────────────────────────────────────────────────────────────
@conjunto("cama_ropa", "Ropa de cama", variantes=V4, radio=14, esencial=True, donde="cama king")
@junta(celdas=120, fuerza=0.40, alcance=0.25)
def cama_ropa(c, var):
    ed, m, coj, lum = {"A": ("edredon_blanco", "manta_mar", "cojin_turquesa", "cojin_lumbar_mar"), "B": ("edredon_arena", "manta_coral", "cojin_coral", "cojin_lumbar_barro"),
                       "C": ("edredon_celeste", "manta_arena", "cojin_arena", "rulo_lino"), "D": ("colcha_acolchada", "manta_noche", "cojin_arena", "cojin_lumbar_mar")}[var]
    c.pon(ed, 0, 0.385, 0.640)
    c.pon("sabana_vuelta", 0, -0.385, 0.652)
    with c.en(0.0, 0.70, 0.667, rz=0 if var != "C" else -2):
        c.pon(m, 0, 0, 0)
    for s in (-1, 1):                                               # la cabecera queda en −Y: con rx positivo se recuestan hacia ella, cada una en la de atrás, sin encimarse
        c.pon("almohada_king", s * 0.495, -0.822, 0.557, rx=14.5 + 0.5 * s, rz=s * 1.5 + 0.6)
        c.pon("almohada_std", s * 0.485 + 0.006, -0.537, 0.575, rx=24 - s * 0.6, rz=s * -2 + 1.1)
    if var in "AC":
        c.pon(coj, 0.0, -0.335, 0.655, rx=28, rz=3)
    else:
        c.pon(coj, -0.262, -0.335, 0.655, rx=27, rz=7); c.pon(coj, 0.268, -0.330, 0.655, rx=29, rz=-5)
    c.pon(lum, 0.0, -0.135, 0.662, rx=32) if lum != "rulo_lino" else c.pon(lum, 0, -0.175, 0.667)


@conjunto("cama_detalle", "Lo que deja el equipo sobre la cama", variantes="ABCDEF", radio=11, donde="tercio de abajo de la cama")
def cama_detalle(c, var):
    z = {"A": 0.677, "B": 0.666, "C": 0.675, "D": 0.677, "E": 0.673, "F": 0.677}[var]      # lo más alto que llega la pluma en ese lugar, con cualquiera de las cuatro ropas
    if var == "A":                                                 # desayuno en la cama
        c.pon("charola_cama", 0.38, 0.20, z - 0.004, rz=180 - 4)
        with c.en(0.38, 0.20, z + 0.211, rz=180 - 4):
            c.pon("plato_llano", -0.10, -0.03, 0)
            if "loza" in c.partes:                                 # aquí el plato va sin su hilo de platino, que sólo sale en la fina: así las dos versiones llevan los mismos materiales
                del c.partes["loza"]; c.puestos[-1][2].pop("loza", None)
            c.pon("cafe_servido", 0.17, 0.05, 0); c.pon("copa_agua", 0.24, -0.09, 0, s=0.8)
            c.pon("flor_hibisco", -0.22, 0.10, 0); c.pon("servilleta_doblada", -0.24, -0.06, 0, rz=90, s=0.8); c.pon("frutero_cuarto", -0.10, -0.03, 0.012, s=0.62)
    elif var == "B":                                               # bienvenida
        c.pon("tarjeta_bienvenida", 0.0, 0.28, z, rz=0); c.pon("chocolates_almohada", 0.14, 0.33, z); c.pon("flor_plumeria", -0.13, 0.34, z, rz=30); c.pon("flor_plumeria", -0.18, 0.28, z, rz=80, s=0.8)
        c.pon("rama_hoja", -0.02, 0.40, z, rz=80)
    elif var == "C":                                               # batas dobladas y pantuflas listas
        for s in (-1, 1):
            c.pon("toalla_bano_pila", s * 0.42, 0.18, z, s=0.86, rz=180); c.pon("flor_hibisco", s * 0.42, 0.18, z + 0.198, rz=40)
    elif var == "D":                                               # alguien se quedó leyendo
        c.pon("novela_boca_abajo", -0.42, 0.16, z, rz=24); c.pon("lentes_lectura", -0.16, 0.30, z - 0.014, rz=60); c.pon("control_tele", 0.36, 0.05, z, rz=-20)
    elif var == "E":
        c.pon("bolsa_playa", 0.50, 0.22, z, rz=-20); c.pon("sombrero_palma", 0.02, 0.20, z + 0.004, rz=10); c.pon("lentes_sol", -0.30, 0.32, z - 0.011, rz=20)
    else:
        c.pon("toalla_bano_rollo", 0.0, 0.26, z - 0.006); c.pon("toalla_bano_rollo", 0.0, 0.12, z); c.pon("flor_plumeria", 0.05, 0.19, z + 0.118); c.pon("rama_hoja", -0.05, 0.20, z + 0.112, rz=60)
        c.pon("chocolates_almohada", 0.32, 0.26, z - 0.008)


# ── Burós ───────────────────────────────────────────────────────────────────────────────────────────────────
@conjunto("buro_izq", "Buró del teléfono", variantes=V4, radio=11, donde="buró a la izquierda de quien ve la cabecera desde los pies")
def buro_izq(c, var):
    c.pon("telefono_cuarto", 0.150, -0.105, 0, rz=0, s=0.86)
    if var in "AC":
        c.pon("libreta_pluma", -0.135, 0.150, 0, rz=186, s=0.92); c.pon("reloj_buro", 0.040, 0.165, 0, rz=-4)
        c.pon("jarra_noche", 0.185, 0.115, 0)
    else:
        c.pon("tableta_cuarto", -0.02, 0.125, 0, rz=4, s=0.80); c.pon("vaso_agua", 0.200, 0.130, 0); c.pon("bruma_almohada", -0.205, 0.150, 0)
    if var == "D":
        c.pon("flor_plumeria", -0.21, 0.205, 0)


@conjunto("buro_der", "Buró de lectura", variantes=V4, radio=11, donde="buró a la derecha")
def buro_der(c, var):
    if var == "A":
        c.pon("novelas_buro", -0.10, 0.05, 0, rz=172); c.pon("lentes_lectura", -0.10, 0.03, 0.055, rz=200); c.pon("jarra_noche", -0.20, -0.14, 0); c.pon("base_carga", 0.13, 0.13, 0, rz=-15)
    elif var == "B":
        c.pon("menu_almohadas", -0.17, -0.10, 0, rz=8); c.pon("antifaz", -0.12, 0.13, 0, rz=170); c.pon("base_carga", 0.13, 0.13, 0, rz=20); c.pon("vaso_agua", -0.03, -0.05, 0)
    elif var == "C":
        c.pon("difusor_varas", -0.19, -0.13, 0); c.pon("reloj_buro", -0.06, 0.02, 0, rz=8); c.pon("novelas_buro", -0.11, 0.135, 0, rz=95, s=0.9); c.pon("chocolates_almohada", 0.15, 0.13, 0)
    else:
        c.pon("jarra_noche", -0.20, -0.13, 0); c.pon("novelas_buro", -0.06, 0.09, 0, rz=186); c.pon("antifaz", -0.06, 0.09, 0.056, rz=160); c.pon("base_carga", 0.16, 0.10, 0, rz=10)


# ── Minibar, consola y escritorio ───────────────────────────────────────────────────────────────────────────
@conjunto("minibar_cafe", "Minibar servido", variantes=V4, radio=12, donde="mueble de minibar (cubierta y repisa alta)")
def minibar_cafe(c, var):
    s = 1 if var in "AC" else -1
    c.pon("cafetera_capsulas", s * -0.29, -0.04, 0, rz=s * 6)
    c.pon("charola_cafe", s * 0.03, -0.075, 0)
    for i, dx in enumerate((-0.10, 0.03)):
        c.pon("plato_taza", s * (0.03 + dx), -0.075 + 0.02 * i, 0.009, s=0.86); c.pon("taza_cafe", s * (0.03 + dx), -0.075 + 0.02 * i, 0.014, rz=30 + 200 * i, s=0.86)
    c.pon("bote_utensilios", s * 0.165, -0.11, 0.009)
    c.pon("capsulas_cafe", s * 0.05, 0.145, 0, rz=2)
    c.pon("hervidor" if var in "AD" else "hielera_cuarto", s * 0.30, -0.09, 0, rz=180 if s > 0 else 0, s=0.92)
    c.pon("carta_minibar", s * 0.315, 0.13, 0, rz=s * -10, s=0.85)
    z = 0.50                                                       # repisa alta
    bot = {"A": ("mini_mezcal", "mini_ron", "mini_ginebra"), "B": ("lata_quina", "lata_coco", "lata_tamarindo"), "C": ("mini_ginebra", "mini_ginebra", "mini_mezcal"), "D": ("lata_coco", "lata_quina", "lata_coco")}[var]
    for i, b in enumerate(bot):
        c.pon(b, -0.36 + i * 0.065, -0.135, z)
    for i, b in enumerate(("botana_platano", "botana_nuez", "botana_yuca", "botana_mango")):
        c.pon(b, -0.13 + i * 0.075, -0.165 + 0.012 * (i % 2), z, rx=6, rz=(-12, 8, -6, 10)[i], s=0.92)
    for i in range(3):
        c.pon("vaso_old_fashioned" if i < 2 else "copa_agua", 0.215 + i * 0.080, -0.135, z, ligero=True)
    if var in "BC":
        c.pon("barra_cacao", s * -0.12, 0.165, 0, rz=80, s=0.9)
    else:
        c.pon("sacacorchos_mesero", s * -0.13, 0.17, 0, rz=30)


@conjunto("minibar_bajo", "Entrepaños del minibar", variantes="AB", radio=9, donde="lado abierto del minibar")
def minibar_bajo(c, var):
    """Origen = centro del hueco, sobre el entrepaño de abajo (0.40 × 0.40)."""
    c.pon("caja_tes" if var == "A" else "tarro_galletas", -0.02, 0.05, 0.56, s=0.9)
    for i in range(4):
        c.pon("botella_agua_mesa", -0.12 + i * 0.078, 0.06 - 0.03 * (i % 2), 0.29, s=0.80, ligero=True)
    c.pon("frutero_cuarto", 0, 0.03, 0, s=0.95)


@conjunto("consola_tele", "Consola bajo la tele", variantes=V4, radio=12, donde="cubierta de la consola de la tele (2 m)")
def consola_tele(c, var):
    s = 1 if var in "AC" else -1
    c.pon("control_tele", s * 0.16, 0.09, 0, rz=s * 24)
    if var == "A":
        c.pon("orquidea_maceta", 0.80, 0.0, 0, rz=20); c.pon("libros_arte", -0.70, 0.02, 0, rz=182); c.pon("caracol_rosa", -0.70, 0.02, 0.0935, rz=30, s=0.8); c.pon("bocina_tela", 0.42, -0.04, 0, rz=-8); c.pon("tarjeta_bienvenida", -0.30, 0.02, 0, rz=8)
    elif var == "B":
        c.pon("florero_consola", -0.80, 0.0, 0, rz=40); c.pon("libros_sujetos", 0.74, -0.02, 0); c.pon("caja_nacar", 0.36, 0.02, 0, rz=6); c.pon("vela_aromatica", -0.42, 0.03, 0)
    elif var == "C":
        c.pon("coral_escultura", -0.80, -0.02, 0, rz=8); c.pon("libros_arte", 0.72, 0.02, 0, rz=176); c.pon("vela_aromatica", 0.70, 0.02, 0.0935); c.pon("foto_atardecer", -0.46, -0.02, 0, rz=12); c.pon("bocina_tela", 0.36, -0.05, 0, rz=-6)
    else:
        c.pon("foto_volcan", -0.82, -0.02, 0, rz=16); c.pon("foto_atardecer", -0.62, 0.02, 0, rz=6, s=0.85); c.pon("caracol_rosa", -0.36, 0.03, 0, rz=-20); c.pon("orquidea_maceta", 0.82, 0.0, 0, rz=200); c.pon("caja_nacar", 0.46, 0.0, 0, rz=-5)


@conjunto("escritorio_hab", "Escritorio del cuarto", variantes=V4, radio=12, donde="cubierta del escritorio; quien escribe está en +Y")
def escritorio_hab(c, var):
    c.pon("lampara_escritorio", 0.46, -0.10, 0, rz=30)
    c.pon("portaplumas", -0.47, -0.14, 0)
    if var == "A":
        c.pon("carpeta_piel", 0.0, 0.02, 0, rz=182); c.pon("papeleria", -0.28, 0.10, 0, rz=172); c.pon("tableta_cuarto", -0.20, -0.15, 0, rz=-6, s=0.9); c.pon("cafe_servido", 0.27, 0.10, 0)
    elif var == "B":
        c.pon("laptop_abierta", 0.02, 0.0, 0, rz=176); c.pon("guia_huesped", -0.36, 0.08, 0, rz=170, s=0.8); c.pon("base_carga", 0.28, 0.12, 0, rz=8)
    elif var == "C":
        c.pon("mapa_isla", -0.02, 0.05, 0, rz=176, s=0.92); c.pon("cuaderno_viaje", -0.36, 0.09, 0, rz=196); c.pon("lentes_sol", 0.26, 0.10, 0, rz=150); c.pon("orquidea_maceta", -0.28, -0.13, 0, s=0.8)
    else:
        c.pon("guia_huesped", -0.02, 0.05, 0, rz=182); c.pon("papeleria", -0.36, 0.05, 0, rz=186, s=0.9); c.pon("caja_nacar", 0.10, -0.17, 0, s=0.8); c.pon("tableta_cuarto", -0.18, -0.15, 0, rz=-8, s=0.9); c.pon("camara_retro", 0.27, 0.10, 0, rz=165)
    c.pon("papelera_piel", 0.42, 0.02, -0.74, s=0.95)


# ── Salita ──────────────────────────────────────────────────────────────────────────────────────────────────
@conjunto("mesa_salita", "Mesa de centro de la salita", variantes=V4, radio=12, donde="mesa de centro de 1.0 × 0.6 m (a lo largo de X)")
def mesa_salita(c, var):
    if var == "A":
        c.pon("frutero_cuarto", 0.24, 0.02, 0); c.pon("revistas_abanico", -0.22, 0.0, 0, rz=184, s=0.85); c.pon("vela_aromatica", 0.03, 0.17, 0)
    elif var == "B":
        c.pon("libros_arte", -0.24, 0.0, 0, rz=178); c.pon("cuenco_conchas", -0.24, 0.0, 0.0935, s=0.8); c.pon("orquidea_maceta", 0.26, 0.02, 0, rz=60, s=0.92); c.pon("lentes_sol", 0.02, -0.12, 0, rz=30)
    elif var == "C":
        c.pon("domino_isla", 0.20, -0.02, 0, rz=8); c.pon("charola_redonda", -0.25, 0.02, 0, s=0.9); c.pon("jarra_agua_fresca", -0.29, 0.05, 0.012, s=0.9); c.pon("vaso_agua", -0.19, 0.065, 0.012); c.pon("vaso_agua", -0.205, -0.05, 0.012, rz=40)
    else:
        c.pon("cubitera", 0.25, 0.04, 0); c.pon("botella_espumoso", 0.255, 0.04, 0.045, rx=14, rz=30); c.pon("copa_flauta", 0.075, 0.10, 0); c.pon("copa_flauta", 0.05, -0.02, 0); c.pon("tarjeta_bienvenida", -0.06, -0.10, 0, rz=186)
        c.pon("libros_arte", -0.27, 0.02, 0, rz=183, s=0.92); c.pon("flor_hibisco", -0.27, 0.02, 0.0865)


@conjunto("sofa_manta", "Manta en el brazo del sofá", variantes="AB", radio=12, donde="brazo del sofá (20 cm de ancho)")
def sofa_manta(c, var):
    c.pon("manta_brazo", 0, 0.05 if var == "A" else -0.02, 0)
    if var == "B":
        c.pon("novela_boca_abajo", -0.52, 0.05, -0.165, rz=70)


@conjunto("mesita", "Mesita auxiliar", variantes=V4, radio=12, donde="mesa lateral de 40 cm, adentro o en la terraza")
def mesita(c, var):
    if var == "A":
        c.pon("linterna_teca", 0.0, -0.07, 0, s=0.48); c.pon("copa_blanco_servida", -0.09, 0.07, 0); c.pon("copa_blanco_servida", 0.09, 0.08, 0)
    elif var == "B":
        c.pon("novelas_buro", -0.05, 0.0, 0, rz=172, s=0.85); c.pon("lentes_lectura", -0.05, 0.0, 0.047, rz=190, s=0.95); c.pon("cafe_servido", 0.11, 0.06, 0, s=0.9)
    elif var == "C":
        c.pon("jarra_agua_fresca", -0.11, -0.09, 0, s=0.75); c.pon("vaso_highball", 0.02, -0.14, 0); c.pon("club_sandwich", 0.035, 0.05, 0, rz=20, s=0.72)          # lo que pidió al cuarto
    else:
        c.pon("binoculares", -0.03, 0.05, 0, rz=25, s=0.85); c.pon("cenicero_piedra", 0.10, -0.06, 0, s=0.85); c.pon("vaso_vela_barro", -0.08, -0.09, 0, s=0.85); c.pon("repelente", 0.02, -0.12, 0)


@conjunto("rincon_planta", "Rincón con planta", variantes=V4, radio=14, donde="esquina junto al ventanal (círculo de 40 cm)")
def rincon_planta(c, var):
    if var == "A":
        c.pon("platanillo_maceta", 0, 0, 0, s=0.92)
    elif var == "B":
        c.pon("palmita_maceta", 0, 0, 0)
    elif var == "C":
        c.pon("sansevieria", 0, 0, 0)
    else:
        c.pon("palmita_maceta", 0, 0, 0, s=0.88, rz=60)


@conjunto("bienvenida_champana", "Cubeta de bienvenida de la suite", variantes="A", radio=13, donde="barra o cubierta de la suite")
def bienvenida_champana(c, var):
    """Va en la orilla derecha de una cubierta de 1.2 m: no estorba al conjunto minibar_cafe."""
    c.pon("cubitera", -0.50, 0.03, 0); c.pon("botella_espumoso", -0.495, 0.03, 0.045, rx=14, rz=-30)
    c.pon("copa_flauta", 0.47, 0.02, 0); c.pon("copa_flauta", 0.54, 0.09, 0); c.pon("copa_flauta", 0.54, -0.05, 0)


# ── Terraza ─────────────────────────────────────────────────────────────────────────────────────────────────
@conjunto("divan_vestido", "Diván con toalla, libro y sombrero", variantes=V4, radio=13, donde="diván de la terraza")
def divan_vestido(c, var):
    if var in "AC":
        c.pon("toalla_playa_rollo", -0.62, 0.22, 0, rz=90); c.pon("novela_boca_abajo", 0.28, 0.18, 0, rz=30); c.pon("lentes_sol", 0.58, 0.24, 0, rz=-20)
        with c.en(0.52, 0.02, 0.022, rz=24, rx=90):                  # el protector, acostado como quedó
            c.pon("bloqueador_sol", 0, 0, 0, s=0.9)
    else:
        c.pon("toalla_playa_doblada", 0.66, 0.16, 0, rz=88, s=0.9); c.pon("sombrero_palma", 0.66, 0.16, 0.145, rz=30); c.pon("bolsa_playa", -0.62, 0.14, 0, rz=15, s=0.9)
    if var in "CD":
        c.pon("cuaderno_viaje", 0.02, 0.26, 0, rz=200)


@conjunto("terraza_rincon", "Rincón de la terraza", variantes=V4, radio=13, donde="esquina de la terraza (56 × 56 cm)")
def terraza_rincon(c, var):
    if var in "AC":
        c.pon("agave_maceta", -0.04, 0.08, 0); c.pon("linterna_teca", 0.26, -0.12, 0, s=0.8)
        c.pon("sandalias_cuero" if var == "A" else "sandalias_mar", 0.02, -0.42, 0, rz=170)
    else:
        c.pon("linterna_teca", -0.08, 0.10, 0, rz=8); c.pon("linterna_teca", 0.14, -0.08, 0, s=0.66, rz=30)
        c.pon("sandalias_mar" if var == "B" else "sandalias_cuero", 0.02, -0.44, 0, rz=195)


@conjunto("terraza_tendedero", "Barra con trajes de baño y toalla", variantes=V4, radio=13, donde="costado de la terraza, a nivel de piso")
@junta(celdas=100, fuerza=0.40)
def terraza_tendedero(c, var):
    H = 1.55
    c.pon("tendedero_teca", 0, 0, H)
    f = lambda i: (-0.36 + i * 0.18, 0.062, H + 0.085)
    x, y, z = f(0); c.pon("toalla_colgada_rayas", x, y - 0.02, z)
    if var in "AC":
        x, y, z = f(2); c.pon("traje_bano_coral", x, y - 0.01, z)
    if var in "ABD":
        x, y, z = f(3 if var != "B" else 2); c.pon("short_bano", x + 0.05, y - 0.01, z)
    if var in "BC":
        x, y, z = f(4); c.pon("sombrero_palma", x, y + 0.03, z - 0.20, rx=84, rz=180)


@conjunto("camastro_toalla", "Toalla en el camastro", variantes="AB", radio=14, donde="camastro; origen = centro de la colchoneta, pies en +Y")
def camastro_toalla(c, var):
    c.pon("toalla_playa_rollo", 0.03, 0.42, 0, rz=5)
    if var == "B":
        c.pon("novela_boca_abajo", 0.05, 0.05, 0, rz=20)


@conjunto("alberca_cesto", "Cesto de toallas de la alberca", variantes="A", radio=14, donde="junto a la alberca de la suite")
def alberca_cesto(c, var):
    c.pon("cesto_toallas", 0, 0, 0); c.pon("sandalias_cuero", -0.42, 0.05, 0, rz=20)
