# RLR · Isla La Encantada — Ricardo López Reyero
# Conjuntos de la familia VILLA, segunda parte: azotea, terraza, alberca privada, asador, y los salones de
# Villa Horizonte (piano, cine, oficina, vestidor y galería). Mismos marcos que conjuntos/villa.py.
import math

from lib import OBJETOS, conjunto
from conjuntos.villa import _caidos, _corcho, _gotas, _migas, _p

_RLR = "Ricardo López Reyero"


# ── Azotea ──────────────────────────────────────────────────────────────────────────────────────────────────
@conjunto("villa_azotea_mesa", "Mesa baja de la azotea al atardecer", variantes="ABC", radio=17, donde="mesa de centro de teca de 1.2 × 0.7 m")
def villa_azotea_mesa(c, var):
    _p(c, "farol_mimbre", -0.4, 0.08, 0, s=0.8)
    _p(c, "tabla_quesos" if var != "B" else "guacamole", -0.03, 0.08, 0, rz=10, s=0.85)
    _p(c, {"A": "copa_rosado_servida", "B": "margarita", "C": "copa_tinto_servida"}[var], 0.36, 0.16, 0); _p(c, {"A": "copa_rosado_servida", "B": "margarita", "C": "copa_tinto_servida"}[var], 0.3, -0.18, 0)
    _p(c, "bocina_portatil", -0.1, -0.22, 0, rz=12); _p(c, "cerillos", 0.12, -0.24, 0, rz=-20)
    _migas(c, 0.02, 0.0, 0, 12, "#d8b071", 0.14, 0.0022, 1); _gotas(c, 0.33, 0.0, 0, 6, 0.10)


@conjunto("villa_azotea_bar", "Barra de la azotea", variantes="ABC", radio=17, donde="barra de 1.8 m; origen al centro, el cantinero en −Y")
def villa_azotea_bar(c, var):
    _p(c, "hielera", -0.62, 0.0, 0, s=0.9); _p(c, "botella_" + {"A": "tequila_blanco", "B": "ginebra", "C": "mezcal"}[var], -0.33, 0.06, 0); _p(c, "botella_ron", -0.24, -0.02, 0); _p(c, "botella_licor_naranja", -0.15, 0.08, 0)
    _p(c, "caja_guarniciones", 0.1, -0.12, 0); _p(c, "coctelera", 0.36, -0.08, 0); _p(c, "frutero_citricos", 0.62, 0.0, 0, s=0.85)
    _p(c, {"A": "paloma", "B": "mojito", "C": "negroni"}[var], 0.24, 0.18, 0); _p(c, "botanero", 0.42, 0.17, 0)
    _gotas(c, 0.24, 0.18, 0, 8, 0.07); _gotas(c, -0.52, 0.12, 0, 9, 0.09, 3)


@conjunto("villa_jacuzzi", "Toallas y champaña junto al jacuzzi", variantes="ABC", radio=17, donde="brocal del jacuzzi (55 cm de ancho); +Y hacia afuera del agua")
def villa_jacuzzi(c, var):
    _p(c, "champana_hielera", -0.1, 0.02, 0, rz=180 * (var == "B")); _gotas(c, -0.1, 0.02, 0, 12, 0.17)
    if var != "C":
        _p(c, "vela_tres_mechas", 0.42, -0.04, 0)


@conjunto("villa_toallas", "Toallas enrolladas sobre banca de teca", variantes="AB", radio=17, donde="de piso, junto al jacuzzi o la regadera exterior")
def villa_toallas(c, var):
    _p(c, "banca_teca", 0, 0, 0); _p(c, "toallas_rollo", -0.12, 0, 0.44, s=0.75)
    _p(c, "vela_tres_mechas" if var == "A" else "bloqueador", 0.26, 0.02, 0.44); _p(c, "sandalias_playa", 0.1, 0.42, 0)


@conjunto("villa_fuego", "Leña y cobijas junto al fuego", variantes="AB", radio=17, donde="de piso, a un lado del brasero")
def villa_fuego(c, var):
    _p(c, "canasta_mantas", 0, 0, 0); _p(c, "lena_apilada", 0.62, 0, 0, rz=8, s=0.8)


@conjunto("villa_planta_exterior", "Maceta de azotea y terraza", variantes="ABCD", radio=30, donde="orillas de la azotea y la terraza, de piso")
def villa_planta_exterior(c, var):
    if var == "A":
        _p(c, "bugambilia_maceta", 0, 0, 0)
    elif var == "B":
        _p(c, "agave_maceta", 0, 0, 0)
    elif var == "C":
        _p(c, "planta_palma", 0, 0, 0)
    else:
        _p(c, "agave_maceta", 0, 0, 0, s=0.85); _p(c, "bugambilia_maceta", 0.62, 0.08, 0, s=0.8)


# ── Terraza y alberca ───────────────────────────────────────────────────────────────────────────────────────
@conjunto("villa_mesita_sol", "Mesita entre camastros", variantes="ABC", radio=18, donde="mesa auxiliar de teca de 46 cm")
def villa_mesita_sol(c, var):
    _p(c, "bloqueador", -0.1, 0.08, 0, rz=180); _p(c, "lentes_sol", 0.1, -0.09, 0, rz=160)
    _p(c, {"A": "coco_frio", "B": "limonada", "C": "mojito"}[var], 0.09, 0.08, 0); _gotas(c, 0.09, 0.08, 0, 7, 0.07)
    if var == "B":
        _p(c, "libro_playa", -0.08, -0.1, 0, rz=20)
    elif var == "C":
        _p(c, "binoculares", -0.07, -0.08, 0, rz=25)


@conjunto("villa_camastro", "Toalla, libro y sombrero en el camastro", variantes="ABC", radio=17, donde="sobre el cojín del camastro, a los pies; +Y hacia la cabeza")
def villa_camastro(c, var):
    if var == "A":
        _p(c, "sombrero_playa", 0.05, 0.1, 0, rz=20); _p(c, "libro_playa", -0.12, -0.25, 0, rz=70)
    elif var == "B":
        _p(c, "toallas_rollo", 0, -0.2, 0, s=0.6, rz=90)
    else:
        _p(c, "bolsa_playa", 0.02, 0.0, 0, rz=90, s=0.9)


@conjunto("villa_alberca_borde", "Cesto de toallas, sandalias y bolsa junto a la alberca", variantes="ABC", radio=19, donde="deck, de piso")
def villa_alberca_borde(c, var):
    _p(c, "cesto_toallas", 0, 0, 0); _p(c, "sandalias_playa", 0.6, 0.1, 0, rz=20)
    if var != "B":
        _p(c, "bolsa_playa", -0.52, 0.05, 0, rz=12)
    _p(c, "pelota_playa", 0.5, -0.45, 0) if var != "C" else _p(c, "palas_playa", 0.5, -0.4, 0, rz=30)


@conjunto("villa_flotadores", "Flotadores en el agua", variantes="ABC", radio=30, donde="alberca; origen en la línea del agua")
def villa_flotadores(c, var):
    if var == "A":
        _p(c, "flotador_dona", 0, 0, -0.06); _p(c, "pelota_playa", 1.1, 0.6, -0.05)
    elif var == "B":
        _p(c, "colchon_agua", 0, 0, -0.04, rz=30)
    else:
        _p(c, "flotador_dona", 0.9, 0.2, -0.06, rz=40); _p(c, "colchon_agua", -0.5, 0, -0.04, rz=70)


@conjunto("villa_snorkel", "Equipo de snorkel, paddle y palas", variantes="AB", radio=20, donde="contra un muro de la terraza; origen en el piso")
def villa_snorkel(c, var):
    _p(c, "caja_snorkel", 0.35, 0.34, 0)
    _p(c, "palas_playa", 0.1, 0.8, 0.0, rz=30) if var == "A" else _p(c, "aletas_buceo", 0.3, 0.95, 0, rz=170)


@conjunto("villa_paddle", "Tabla de paddle recargada", variantes="A", radio=28, donde="muro exterior; origen en el piso, a 45 cm del muro")
def villa_paddle(c, var):
    _p(c, "tabla_paddle", 0, 0, 0)


@conjunto("villa_jabonera", "Repisa de la regadera exterior", variantes="A", radio=15, donde="muro de la regadera exterior; origen en el muro")
def villa_jabonera(c, var):
    _p(c, "jabonera_exterior", 0, 0, 0)


# ── Asador ──────────────────────────────────────────────────────────────────────────────────────────────────
@conjunto("villa_parrilla", "Parrilla encendida con la comida puesta", variantes="A", radio=19, donde="rejilla del asador de 80 × 50 cm; origen al centro")
def villa_parrilla(c, var):
    _p(c, "parrillada", 0.02, 0, 0)


@conjunto("villa_asador_barra", "Barra del asador", variantes="ABC", radio=18, donde="cubierta junto al asador (1.2 m); origen al centro, el parrillero en +Y")
def villa_asador_barra(c, var):
    _p(c, "charola_carnes", -0.25, 0.08, 0, rz=8); _p(c, "canasta_elotes" if var != "C" else "molcajete", 0.25, 0.0, 0)
    _p(c, "molinos_sal_pimienta", -0.02, -0.18, 0); _p(c, "aceites", -0.3, -0.2, 0, rz=180)
    _p(c, "cerveza_servida" if var != "B" else "margarita", 0.5, 0.16, 0); _gotas(c, 0.5, 0.16, 0, 7, 0.07); _migas(c, 0.0, -0.09, 0, 16, "#3a3028", 0.10, 0.0014, 2, ("comida", "comida_brillo"))


@conjunto("villa_asador_muro", "Herramientas del asador colgadas", variantes="A", radio=16, donde="muro o canto del asador; origen en los ganchos")
def villa_asador_muro(c, var):
    _p(c, "juego_asador", 0, 0, -0.45)


@conjunto("villa_asador_bajo", "Carbón y leña", variantes="A", radio=16, donde="nicho abierto bajo el asador; origen en el piso")
def villa_asador_bajo(c, var):
    _p(c, "saco_carbon", -0.42, 0, 0); _p(c, "lena_apilada", 0.18, 0.0, 0, s=0.8)


@conjunto("villa_terraza_centro", "Centro de la mesa de la terraza", variantes="ABC", radio=24, esencial=True, donde="mesa de teca de 3.6 m (el largo en X)")
def villa_terraza_centro(c, var):
    _p(c, "mantel_largo", 0, 0, 0, rz=90)
    _p(c, "jarra_talavera", 0.42, 0.0, 0.003); _p(c, "farol_mimbre", 0, 0, 0.003, s=0.85); _p(c, "farol_mimbre", -0.95, 0, 0.003, s=0.7); _p(c, "farol_mimbre", 0.95, 0, 0.003, s=0.7)
    _p(c, "guacamole", -0.45, 0, 0.003, s=0.9)
    cual, x, y, rz, s = {"A": ("paella", 0.70, -0.06, 90, 0.75), "B": ("pizza_lena", 0.56, 0.16, 0, 0.75), "C": ("pesca_talla", 0.66, 0, 150, 0.85)}[var]
    c.pon(cual, x, y, 0.003, rz=rz, s=s)      # lo de compartir: aparece a la hora de comer (capa_platillos.js)


@conjunto("villa_antorcha", "Antorcha de la terraza", variantes="A", radio=34, donde="esquinas de la terraza, de piso")
def villa_antorcha(c, var):
    _p(c, "antorcha", 0, 0, 0)


# ── Villa Horizonte ─────────────────────────────────────────────────────────────────────────────────────────
@conjunto("villa_piano", "Sobre el piano de cola: candelabro, metrónomo y portarretratos", variantes="A", radio=22, donde="tapa del piano; origen al centro")
def villa_piano(c, var):
    _p(c, "candelabro_triple", -0.2, 0.0, 0, rz=20); _p(c, "portarretratos", 0.18, 0.1, 0, rz=170); _p(c, "copa_tinto_servida", 0.42, -0.1, 0); _p(c, "metronomo", -0.5, 0.02, 0, rz=160)


@conjunto("villa_partitura", "Partitura en el atril", variantes="A", radio=20, donde="atril del piano; origen al pie del atril, +Y hacia el pianista")
def villa_partitura(c, var):
    _p(c, "partitura", 0, 0, 0)


@conjunto("villa_cine", "Mesita entre butacas: palomitas y copa", variantes="ABC", radio=16, donde="mesa entre dos butacas; origen al centro")
def villa_cine(c, var):
    _p(c, "palomitas", 0, 0.05, 0, rz=10)
    _p(c, {"A": "copa_tinto_servida", "B": "cerveza_servida", "C": "limonada"}[var], 0.0, -0.1, 0)


@conjunto("villa_cobija", "Cobija doblada sobre la butaca", variantes="A", radio=16, donde="asiento o brazo de la butaca")
def villa_cobija(c, var):
    _p(c, "cobija_cine", 0, 0, 0)


@conjunto("villa_proyector", "Proyector en su repisa", variantes="A", radio=18, donde="repisa del muro trasero del cine")
def villa_proyector(c, var):
    _p(c, "proyector", 0, 0.2, 0)


@conjunto("villa_escritorio", "Escritorio del anfitrión", variantes="A", radio=17, donde="escritorio de 2.2 m; origen al centro, quien trabaja en −Y")
def villa_escritorio(c, var):
    _p(c, "laptop", 0.0, -0.08, 0); _p(c, "carpeta_piel", 0.55, -0.16, 0, rz=-6); _p(c, "lampara_banquero", -0.78, 0.18, 0)
    _p(c, "telefono_mesa", -0.55, -0.12, 0, rz=170); _p(c, "portaplumas", 0.1, 0.28, 0, rz=180); _p(c, "pisapapeles", 0.42, 0.24, 0); _p(c, "globo_terraqueo", 0.86, 0.22, 0, rz=200)
    _p(c, "portarretratos", -0.36, 0.26, 0, rz=175)


@conjunto("villa_oficina_piso", "Planos enrollados y maqueta de la villa", variantes="AB", radio=17, donde="A = planos, de piso; B = maqueta, sobre mesa")
def villa_oficina_piso(c, var):
    _p(c, "mapa_enrollado" if var == "A" else "maqueta_villa", 0, 0, 0)


@conjunto("villa_vestidor", "Tramo de vestidor con ropa, zapatos y cajas (1 m)", variantes="ABC", radio=15, donde="tramo abierto de 1 m; origen = tubo a 1.75 m del piso, al centro")
def villa_vestidor(c, var):
    if var == "A":
        _p(c, "vestidos_colgados", -0.22, 0, -1.4, rz=0); _p(c, "vestidos_colgados", 0.18, 0, -1.4, rz=180); _p(c, "sandalias_dama", 0, 0.0, -1.67)
    elif var == "B":
        _p(c, "camisas_colgadas", -0.2, 0, -0.95); _p(c, "sacos_colgados", 0.22, 0, -1.0); _p(c, "zapatos_caballero", 0, 0.0, -1.67)
    else:
        _p(c, "camisas_colgadas", 0.2, 0, -0.95); _p(c, "bolso_mano", -0.25, 0.05, -1.67); _p(c, "maletas_viaje", 0.12, 0, -1.67, s=0.85)
    _p(c, "sombrereras" if var != "B" else "sombrero_palma", -0.2, 0, 0.17); _p(c, "sombrero_playa" if var == "A" else "bolso_mano", 0.24, 0, 0.17)


@conjunto("villa_vestidor_isla", "Isla del vestidor: relojes, joyero y perfumes", variantes="A", radio=16, donde="isla del vestidor de 1.6 × 0.7 m")
def villa_vestidor_isla(c, var):
    _p(c, "relojes_caja", -0.45, 0.02, 0); _p(c, "joyero", 0.0, 0.05, 0); _p(c, "perfumes", 0.38, 0.12, 0); _p(c, "busto_collar", 0.62, -0.12, 0)


@conjunto("villa_pedestal", "Escultura sobre pedestal", variantes="ABCD", radio=26, donde="pedestal de la galería (30 cm); origen arriba, al centro")
def villa_pedestal(c, var):
    _p(c, {"A": "escultura_bronce", "B": "escultura_nudo", "C": "escultura_ave", "D": "coral_blanco"}[var], 0, 0, 0, s=1.0 if var == "A" else 1.4)


@conjunto("villa_mascara", "Máscara de madera en el muro", variantes="A", radio=22, donde="muro; origen al pie de la máscara")
def villa_mascara(c, var):
    _p(c, "mascara_madera", 0, 0.0, 0)


@conjunto("villa_vino_mesa", "Mesa de cata de la cava", variantes="A", radio=17, donde="mesa alta junto a la cava; origen al centro")
def villa_vino_mesa(c, var):
    _p(c, "botella_vino_tinto", -0.12, 0.05, 0); _p(c, "copa_tinto_servida", 0.06, 0.1, 0); _p(c, "copa_tinto_servida", 0.12, -0.06, 0); _p(c, "tabla_quesos", -0.02, -0.2, 0, s=0.7); _p(c, "sacacorchos", -0.22, -0.05, 0.0); _corcho(c, -0.20, 0.13, 0, 62)


@conjunto("villa_gala_centro", "Centro de la mesa de gala (1.8 m)", variantes="AB", radio=30, esencial=True, donde="mesa de gala de Horizonte; se repite a lo largo (X)")
def villa_gala_centro(c, var):
    _p(c, "centro_flores_bajo", 0, 0, 0); _caidos(c, 0.27, 0.06, 0, 3, "#e6c1ae", 0.022, 0.05, 2)
    for s in (-1, 1):
        _p(c, "candelabro_triple" if var == "A" else "vela_fanal", s * 0.58, 0, 0)
