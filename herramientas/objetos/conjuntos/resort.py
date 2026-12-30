# RLR · Isla La Encantada — Ricardo López Reyero
# Conjuntos de la familia RESORT: recepción, boutique, spa, alberca grande, playa y marina.
# Marcos: sobre mueble → origen al centro de la cubierta; contra muro → origen en el muro, +Y al frente; de piso → en el piso.
import math

from lib import OBJETOS, conjunto

_RLR = "Ricardo López Reyero"


def _p(c, id_, *a, **k):
    """Pone un objeto; los de resort y villa se piden sin prefijo."""
    c.pon(next((p + id_ for p in ("resort_", "villa_") if p + id_ in OBJETOS), id_), *a, **k)


# ── Recepción ─────────────────────────────────────────────────────────────────
@conjunto("resort_recepcion", "Puesto de recepción", variantes="ABCD", radio=26, esencial=True, donde="mostrador del lobby y del spa; origen al centro de un tramo de 1.8 m; el huésped en +Y")
def resort_recepcion(c, var):
    _p(c, "pantalla", -0.42, -0.12, 0)
    _p(c, {"A": "placa_recepcion", "B": "bandeja_llaves", "C": "menu_rituales", "D": "placa_concierge"}[var], 0.0, 0.26, 0)
    _p(c, {"A": "toallas_frias", "B": "libro_visitas", "C": "difusor_varitas", "D": "mapa_isla"}[var], 0.46, 0.12, 0, rz=8)
    _p(c, "mentas" if var != "B" else "campanilla", 0.24, 0.24, 0)
    if var == "B":
        _p(c, "tarjeta_bienvenida", -0.3, 0.27, 0, rz=-8)


@conjunto("resort_flores", "Esfera de orquídeas", variantes="A", radio=34, esencial=True, donde="mostradores y mesas del lobby y del spa")
def resort_flores(c, var):
    _p(c, "esfera_flores", 0, 0, 0)


@conjunto("resort_mesa_sala", "Mesa de centro de las salas comunes", variantes="ABCD", radio=20, donde="mesas de centro de 1.2 a 1.5 m (el largo en X)")
def resort_mesa_sala(c, var):
    _p(c, {"A": "libros_mesa", "B": "libros_mesa_dos", "C": "revistas", "D": "libros_mesa"}[var], -0.42, 0.05, 0, rz=8)
    _p(c, {"A": "caracola", "B": "vela_tres_mechas", "C": "geoda", "D": "coral_blanco"}[var], 0.42, 0.16, 0, rz=30)
    _p(c, "esfera_flores" if var in "AC" else "florero_consola", 0.0, 0.06, 0, s=0.85 if var in "AC" else 1.0)
    for i, d in enumerate({"A": ("limonada", "agua_jamaica"), "B": ("cafe_servido", "espresso_servido"), "C": ("copa_espumoso_servida", "copa_espumoso_servida"), "D": ("coco_frio", "limonada")}[var]):
        _p(c, d, 0.24 + i * 0.13, -0.2, 0, rz=30 * i)


# ── Boutique ──────────────────────────────────────────────────────────────────
@conjunto("resort_boutique_repisa", "Repisa de la boutique", variantes="ABCDEF", radio=22, donde="cada 80 cm de repisa; origen al fondo, +Y al frente")
def resort_boutique_repisa(c, var):
    if var == "A":
        _p(c, "playeras_pila", -0.2, 0.18, 0, s=0.85); _p(c, "playeras_pila", 0.12, 0.18, 0, s=0.85, rz=180)
    elif var == "B":
        _p(c, "bolsa_palma", -0.18, 0.16, 0); _p(c, "sombrero_playa", 0.2, 0.17, 0, s=0.8)
    elif var == "C":
        _p(c, "perfumes", -0.2, 0.16, 0); _p(c, "caracola", 0.02, 0.17, 0); _p(c, "vela_tres_mechas", 0.24, 0.16, 0)
    elif var == "D":
        _p(c, "collares", -0.2, 0.16, 0); _p(c, "joyero", 0.14, 0.16, 0)
    elif var == "E":
        _p(c, "libros_acostados", -0.18, 0.16, 0); _p(c, "caja_regalo", 0.18, 0.16, 0)
    else:
        _p(c, "sandalias_dama", -0.2, 0.16, 0); _p(c, "playeras_pila", 0.16, 0.18, 0, s=0.8)


@conjunto("resort_boutique_mostrador", "Mostrador de la boutique", variantes="AB", radio=20, donde="mostrador de 2 a 3 m; origen al centro, el cliente en +Y")
def resort_boutique_mostrador(c, var):
    _p(c, "lentes_exhibidor", -0.35, 0.12, 0); _p(c, "caja_regalo", 0.32, -0.05, 0, rz=12)
    _p(c, "terminal_cobro", 0.02, 0.08, 0, rz=8); _p(c, "collares", 0.62 if var == "A" else -0.68, 0.1, 0)


@conjunto("resort_boutique_mesa", "Mesa de exhibición", variantes="AB", radio=22, donde="mesa de 1.8 × 0.9 m (el largo en X)")
def resort_boutique_mesa(c, var):
    _p(c, "playeras_pila", -0.68, -0.15, 0); _p(c, "playeras_pila", -0.36, -0.15, 0, rz=180)
    _p(c, "bolsa_palma", -0.5, 0.26, 0, rz=8); _p(c, "sombrero_pie", 0.6, 0.12, 0)
    _p(c, "collares" if var == "A" else "perfumes", 0.22, -0.18, 0); _p(c, "sandalias_dama", 0.62, -0.24, 0, rz=15)


@conjunto("resort_perchero", "Medio metro de perchero", variantes="ABCD", radio=22, donde="barra del perchero; origen en la barra; las prendas miran a ±X")
def resort_perchero(c, var):
    for i, p in enumerate({"A": ("vestido_coral", "vestido_mar", "vestido_coral"), "B": ("camisa_lino", "guayabera", "camisa_lino", "guayabera"), "C": ("vestido_mar", "guayabera", "vestido_mar"), "D": ("bata_arena", "vestido_coral", "camisa_lino")}[var]):
        _p(c, p, -0.2 + i * 0.14, 0, 0, rz=90 + (i * 5) % 9 - 4)


# ── Spa ───────────────────────────────────────────────────────────────────────
@conjunto("resort_spa_mueble", "Mueble de rituales", variantes="ABC", radio=20, donde="repisa de 1.6 m contra el muro; origen en el muro, +Y al frente; deja libre el centro para el florero")
def resort_spa_mueble(c, var):
    _p(c, "piedras_calientes" if var != "C" else "cuenco_tibetano", -0.54, 0.2, 0, s=0.95)
    _p(c, "aceites", 0.5, 0.17, 0); _p(c, "incienso", 0.28, 0.3, 0, rz=80)
    _p(c, "vela_tres_mechas", -0.26, 0.18, 0)


@conjunto("resort_spa_camilla", "Toallas y flores sobre la camilla", variantes="AB", radio=18, donde="sobre la camilla; origen al centro, la cabecera en +Y")
def resort_spa_camilla(c, var):
    _p(c, "toalla_bano_pila" if var == "A" else "toalla_bano_rollo", 0, 0.02, 0.015); _p(c, "flor_plumeria", 0.02, 0.04, 0.175 if var == "A" else 0.145, s=1.2)


@conjunto("resort_spa_piso", "Cuenco de flores y velas en el piso", variantes="AB", radio=24, esencial=True, donde="de piso, al pie de camillas, jacuzzis y espejos de agua")
def resort_spa_piso(c, var):
    _p(c, "cuenco_petalos", 0, 0, 0)
    for x, y, s in ((0.3, 0.06, 1.0), (0.38, -0.12, 0.8)):
        _p(c, "vela_tres_mechas" if var == "A" else "vela_fanal", x, y, 0, s=s)


@conjunto("resort_spa_fuente", "Fuente de bambú", variantes="A", radio=28, donde="de piso, rincones del spa")
def resort_spa_fuente(c, var):
    _p(c, "fuente_bambu", 0, 0, 0)


# ── Alberca grande y playa ────────────────────────────────────────────────────
@conjunto("resort_alberca_estacion", "Estación de toallas y agua fresca", variantes="A", radio=45, esencial=True, donde="orilla de la alberca principal, de piso; +Y al frente")
def resort_alberca_estacion(c, var):
    _p(c, "mueble_toallas", 0, 0, 0); _p(c, "dispensador", -0.4, 0.02, 0.955)
    for i in range(4):
        _p(c, "vaso_highball", -0.12 + i * 0.09, 0.02 + (i % 2) * 0.08, 0.955)
    _p(c, "bloqueador", 0.36, 0.02, 0.955); _p(c, "frutero_citricos", 0.58, 0.0, 0.955, s=0.85)


@conjunto("resort_playa_juego", "La tarde en la arena", variantes="ABC", radio=48, esencial=True, donde="sobre la arena; +Y hacia el mar")
def resort_playa_juego(c, var):
    if var == "A":
        _p(c, "castillo_arena", 0, 0.2, 0); _p(c, "cubeta_pala", 0.75, -0.2, 0, rz=30)
    elif var == "B":
        _p(c, "toalla_tendida", -0.55, 0, 0); _p(c, "toalla_tendida", 0.55, 0.12, 0, rz=4)
        _p(c, "libro_playa", -0.5, 0.35, 0.02, rz=20); _p(c, "sombrero_playa", 0.6, 0.5, 0.02); _p(c, "bolsa_playa", 1.2, -0.2, 0, rz=-30); _p(c, "sandalias_playa", -1.2, -0.5, 0, rz=12)
    else:
        _p(c, "toalla_tendida", 0, 0, 0); _p(c, "palas_playa", 0.75, 0.1, 0.01); _p(c, "pelota_playa", -0.95, 0.4, 0); _p(c, "bloqueador", 0.2, 0.55, 0.02)


@conjunto("resort_playa_tablas", "Tablas de surf clavadas en la arena", variantes="A", radio=60, esencial=True, donde="arena, junto al bar de playa")
def resort_playa_tablas(c, var):
    for i in range(4):
        _p(c, "tabla_surf", -1.05 + i * 0.7, 0.06 * (i % 2), -0.18, rz=(-8, 5, -3, 9)[i], rx=(3, -4, 2, -3)[i], s=(1.0, 1.08, 0.94, 1.04)[i])


@conjunto("resort_playa_bandera", "Bandera de la isla", variantes="A", radio=80, esencial=True, donde="entrada de la playa y del muelle")
def resort_playa_bandera(c, var):
    _p(c, "bandera_playa", 0, 0, 0)


@conjunto("resort_mesita_palapa", "Bebidas en la mesita de la palapa", variantes="ABC", radio=24, donde="mesa redonda abrazada al poste (deja libre el centro)")
def resort_mesita_palapa(c, var):
    _p(c, {"A": "coco_frio", "B": "margarita", "C": "michelada"}[var], -0.24, 0.06, 0); _p(c, {"A": "limonada", "B": "agua_jamaica", "C": "coco_frio"}[var], 0.04, 0.25, 0)
    _p(c, "lentes_sol", -0.12, -0.22, 0, rz=25)
    c.pon({"A": "coctel_camaron", "B": "guacamole", "C": "tacos_camaron_pastor"}[var], 0.23, -0.1, 0, rz=60, s=0.75)


# ── Marina y club náutico ─────────────────────────────────────────────────────
@conjunto("resort_muelle_bita", "Cornamusa con su cabo", variantes="AB", radio=26, donde="orilla del muelle, de piso; el agua en +Y")
def resort_muelle_bita(c, var):
    _p(c, "bita", 0, 0, 0); _p(c, "cabo_enrollado", 0.55 if var == "A" else -0.5, -0.28, 0, rz=40 if var == "A" else 200)


@conjunto("resort_muelle_entrada", "Entrada del muelle", variantes="A", radio=45, esencial=True, donde="de piso, a un lado de la pasarela; +Y al frente")
def resort_muelle_entrada(c, var):
    _p(c, "pizarra_salidas", 0, 0, 0); _p(c, "bandera_playa", -0.75, -0.2, 0)


@conjunto("resort_salvavidas", "Aro salvavidas", variantes="A", radio=45, esencial=True, donde="muros y postes; origen en el muro, al centro del aro")
def resort_salvavidas(c, var):
    _p(c, "salvavidas", 0, 0.07, 0)


@conjunto("resort_buceo", "Equipo de buceo listo", variantes="AB", radio=26, donde="de piso, contra un muro (−Y)")
def resort_buceo(c, var):
    for i in range(3):
        _p(c, "tanque_buceo", -0.75 + i * 0.5, 0.2, 0, rz=(4, -6, 3)[i])
    _p(c, "aletas_buceo", 0.72, 0.3, 0, rz=10); _p(c, "caja_snorkel", 1.15, 0.25, 0, rz=-6)


@conjunto("resort_nautico_muro", "Chalecos y remos en el muro", variantes="A", radio=26, donde="muro; origen en el piso")
def resort_nautico_muro(c, var):
    for i in range(4):
        _p(c, "chaleco", -0.75 + i * 0.5, 0.1, 1.85)
    _p(c, "remos", 1.35, 0.05, 0)


@conjunto("resort_nautico_timon", "Timón antiguo", variantes="A", radio=30, donde="muro del club náutico; origen en el muro, al centro")
def resort_nautico_timon(c, var):
    _p(c, "timon", 0, 0, 0, s=1.25)


@conjunto("resort_nautico_mesa", "Mesa del capitán", variantes="A", radio=20, donde="mesa de centro o consola de 1.5 m")
def resort_nautico_mesa(c, var):
    _p(c, "carta_nautica", 0, 0, 0, s=0.92); _p(c, "catalejo", 0.5, 0.12, 0, rz=70); _p(c, "ron_dummy" if "ron_dummy" in OBJETOS else "mini_ron", 0.5, -0.2, 0)


@conjunto("jardin_mata", "Mata de jardinera", variantes="ABCD", radio=46, donde="jardineras; origen en la tierra. A verde, B clara, C buganvilia, D flor blanca")
def jardin_mata(c, var):
    _p(c, {"A": "mata_verde", "B": "mata_clara", "C": "mata_buganvilia", "D": "mata_blanca"}[var], 0, 0, 0)


@conjunto("jardin_maceta", "Planta grande de maceta", variantes="ABCD", radio=130, esencial=True, donde="macetas de K.maceta; origen en la tierra. A platanera, B kentia, C ficus, D oreja de elefante")
def jardin_maceta(c, var):
    _p(c, {"A": "follaje_platanera", "B": "follaje_kentia", "C": "follaje_ficus", "D": "follaje_oreja"}[var], 0, 0, -0.04)
