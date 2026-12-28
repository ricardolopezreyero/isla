# RLR · Isla La Encantada — Ricardo López Reyero
# Familia MESA, segunda parte: servicio de sala, botellas (etiquetas INVENTADAS), utensilios de bar, bebidas ya
# servidas y la cocina a la vista. Todo a medida real, en metros, con la base en z = 0 y el frente hacia +Y.
import math

from lib import PI, arco, circulo, curva, objeto, rect_redondo
from familias.mesa import ATLAS, IMP, _asa, _copa, _cuenco, _hielos, _liquido, _llama, _plato, _vaso

_RLR = "Ricardo López Reyero"


# ── Botellas ────────────────────────────────────────────────────────────────────────────────────────────
# Perfil de cada forma: (radio como fracción del radio mayor, altura como fracción del alto del vidrio)
FORMAS = {
    "bordelesa": [(0.82, 0), (1, 0.014), (1, 0.60), (0.86, 0.68), (0.40, 0.77), (0.34, 0.81), (0.34, 1)],
    "borgona": [(0.82, 0), (1, 0.014), (1, 0.42), (0.80, 0.58), (0.42, 0.78), (0.33, 0.85), (0.33, 1)],
    "champana": [(0.80, 0), (1, 0.016), (1, 0.40), (0.82, 0.55), (0.45, 0.74), (0.36, 0.83), (0.36, 1)],
    "tequila": [(0.90, 0), (1, 0.012), (1, 0.57), (0.90, 0.63), (0.36, 0.71), (0.30, 0.75), (0.30, 1)],
    "mezcal": [(0.90, 0), (1, 0.014), (1, 0.52), (0.88, 0.60), (0.44, 0.70), (0.38, 0.75), (0.38, 1)],
    "whisky": [(0.92, 0), (1, 0.012), (1, 0.60), (0.94, 0.66), (0.40, 0.76), (0.32, 0.80), (0.32, 1)],
    "ron": [(0.90, 0), (1, 0.014), (0.95, 0.30), (1, 0.55), (0.70, 0.68), (0.33, 0.78), (0.30, 0.82), (0.30, 1)],
    "ginebra": [(0.92, 0), (1, 0.012), (1, 0.72), (0.90, 0.78), (0.38, 0.85), (0.33, 0.88), (0.33, 1)],
    "licor": [(0.70, 0), (0.95, 0.02), (1, 0.26), (0.80, 0.47), (0.36, 0.62), (0.30, 0.68), (0.30, 1)],
    "cerveza": [(0.86, 0), (1, 0.014), (1, 0.46), (0.78, 0.58), (0.44, 0.76), (0.40, 0.86), (0.40, 1)],
    "gotero": [(0.90, 0), (1, 0.02), (1, 0.56), (0.70, 0.68), (0.40, 0.76), (0.40, 1)],
}


def _botella(o, alto, d, forma, vidrio, et=None, tapa=("rosca", "negro"), liquido=None, nivel=0.86, et_z=(0.14, 0.52), et_ancho=120, seg=10):
    """Botella de `alto` total. `vidrio` = color del vidrio; con `liquido` el vidrio es claro y se ve el líquido hasta
    `nivel`. `tapa` = (rosca | corona | capsula | corcho, color). `et` = celda del atlas con su etiqueta."""
    tipo, ctapa = tapa
    hv = alto - {"corcho": 0.022, "corona": 0.003, "rosca": 0.004, "capsula": 0.002}[tipo]
    R = d / 2
    pf = [(R * r, hv * z) for r, z in FORMAS[forma]]
    if liquido is not None:
        cols = [liquido if z <= nivel else "botella_clara" for _, z in FORMAS[forma]]
        o.revolucion(pf, "vidrio_color", seg, cols)
    else:
        o.revolucion(pf, "vidrio_color", seg, vidrio)
    rn = pf[-1][0]
    if tipo == "corcho":                                   # tapón de madera torneada sobre corcho
        o.revolucion([(rn * 0.92, hv - 0.002), (rn * 1.5, hv + 0.003), (rn * 1.5, hv + 0.02), (rn * 1.2, hv + 0.022), (0, hv + 0.022)], "madera_obj", 8, ctapa)
    elif tipo == "corona":                                 # corcholata
        o.revolucion([(rn + 0.0018, hv - 0.006), (rn + 0.0012, hv + 0.002), (0, hv + 0.003)], "brillo", 8, ctapa)
    elif tipo == "capsula":                                # cápsula de estaño que baja por el cuello
        o.revolucion([(rn + 0.0009, hv * 0.86), (rn + 0.0012, hv + 0.001), (0, hv + 0.002)], "satinado", 8, ctapa)
    else:                                                  # tapa de rosca
        o.revolucion([(rn + 0.0015, hv - 0.022), (rn + 0.0015, hv + 0.003), (0, hv + 0.004)], "satinado", 8, ctapa)
    if et:
        o.revolucion([(R + 0.0007, hv * et_z[0]), (R + 0.0007, hv * et_z[1])], IMP, 5, arco_=(90 - et_ancho / 2, 90 + et_ancho / 2), uv=ATLAS.uv("et_" + et))


#  id, nombre, forma, alto, diámetro, vidrio, líquido, etiqueta, tapa, dónde, zona de etiqueta
BOTELLAS = [
    ("botella_tequila_blanco", "Tequila blanco «Sal y Luna»", "tequila", 0.30, 0.085, None, "#e9eef0", "tequila_blanco", ("corcho", "olivo"), "contrabarra y mesas de degustación", (0.14, 0.5)),
    ("botella_tequila_reposado", "Tequila reposado «Casa Encantada»", "tequila", 0.30, 0.085, None, "#e3c478", "tequila_reposado", ("corcho", "nogal"), "contrabarra", (0.14, 0.5)),
    ("botella_tequila_anejo", "Tequila añejo «Casa Encantada»", "licor", 0.24, 0.105, None, "#b8742a", "tequila_anejo", ("corcho", "ebano"), "repisa alta de la contrabarra", (0.1, 0.42)),
    ("botella_mezcal", "Mezcal espadín «Volcán Dormido»", "mezcal", 0.25, 0.09, None, "#eef0ea", "mezcal", ("corcho", "corcho"), "contrabarra y mezcalería", (0.12, 0.46)),
    ("botella_mezcal_ancestral", "Mezcal ancestral «Humo Viejo» en barro negro", "mezcal", 0.23, 0.095, "#1c1c1e", None, "mezcal_ancestral", ("corcho", "corcho"), "repisa alta de la contrabarra", (0.14, 0.46)),
    ("botella_whisky", "Whisky «Cráter Doce»", "whisky", 0.27, 0.09, None, "whisky", "whisky", ("rosca", "negro"), "contrabarra", (0.12, 0.52)),
    ("botella_ron", "Ron añejo «Arrecife»", "ron", 0.29, 0.085, None, "#7a3a14", "ron", ("rosca", "#6a1a14"), "contrabarra y bar de playa", (0.2, 0.5)),
    ("botella_ginebra", "Ginebra «Laguna Clara»", "ginebra", 0.28, 0.08, "#8fd0cf", None, "ginebra", ("rosca", "#c8ccd0"), "contrabarra", (0.2, 0.62)),
    ("botella_vodka", "Vodka «Brisa Norte»", "bordelesa", 0.32, 0.075, "#dfeaf0", None, "vodka", ("rosca", "#c8ccd0"), "contrabarra", (0.16, 0.5)),
    ("botella_licor_naranja", "Licor de naranja «Naranjo Real»", "licor", 0.22, 0.095, None, "#e08a2a", "licor_naranja", ("rosca", "oro"), "contrabarra: para margaritas", (0.1, 0.42)),
    ("botella_licor_cafe", "Licor de café «Bruma»", "whisky", 0.25, 0.08, "#2a160c", None, "licor_cafe", ("rosca", "negro"), "contrabarra: para carajillos", (0.12, 0.52)),
    ("botella_vino_tinto", "Vino tinto «Viña del Cráter»", "bordelesa", 0.30, 0.075, "#1e2a1a", None, "vino_tinto", ("capsula", "#5a1420"), "cava, estación de meseros y mesas", (0.14, 0.5)),
    ("botella_vino_blanco", "Vino blanco «Risco Blanco»", "borgona", 0.30, 0.078, "#b9b862", None, "vino_blanco", ("capsula", "#d8cfa0"), "cava y cubiteras", (0.1, 0.36)),
    ("botella_vino_rosado", "Vino rosado «Coralina»", "borgona", 0.30, 0.078, None, "vino_rosado", "vino_rosado", ("capsula", "#e8b8a8"), "cava y cubiteras", (0.1, 0.36)),
    ("botella_espumoso", "Espumoso «Espuma de Isla»", "champana", 0.31, 0.09, "#23381f", None, "espumoso", ("capsula", "oro"), "cubiteras y celebraciones", (0.1, 0.34)),
    ("botella_cerveza", "Cerveza clara «Faro»", "cerveza", 0.235, 0.062, None, "cerveza", "cerveza", ("corona", "oro"), "barras, bar de playa y cubetas con hielo", (0.14, 0.42)),
    ("botella_cerveza_oscura", "Cerveza oscura «Manglar»", "cerveza", 0.235, 0.062, "botella_ambar", None, "cerveza_oscura", ("corona", "#1c1c1c"), "barras y cubetas con hielo", (0.14, 0.42)),
    ("botella_amargo", "Amargo de angostura «Amargo del Puerto»", "gotero", 0.14, 0.046, "botella_ambar", None, "amargo", ("rosca", "#e8c23a"), "estación del cantinero", (0.1, 0.62)),
    ("botella_salsa", "Salsa picante de la casa «Fuego Lento»", "gotero", 0.15, 0.045, None, "salsa_roja", "salsa", ("rosca", "#1e5a2a"), "mesas informales y bar de playa", (0.12, 0.5)),
]


def _registra_botella(id_, nombre, forma, alto, d, vidrio, liq, et, tapa, donde, et_z):
    @objeto(id_, nombre, "botellas", medidas=(d, d, alto), donde=donde, max_tris=250)
    def _f(o):
        _botella(o, alto, d, forma, vidrio, et, tapa, liq, et_z=et_z)


for _b in BOTELLAS:
    _registra_botella(*_b)


# ── Servicio de sala ────────────────────────────────────────────────────────────────────────────────────
@objeto("charola_redonda", "Charola de mesero antiderrapante", "servicio", medidas=(0.4, 0.4, 0.02), donde="estación de meseros; en la mano del mesero", max_tris=180)
def charola_redonda(o):
    o.revolucion([(0.19, 0), (0.2, 0.005), (0.2, 0.02), (0.192, 0.02), (0.188, 0.008), (0, 0.007)], "mate", 20, ["#1a1a1c", "#1a1a1c", "#1a1a1c", "#1a1a1c", "#3a2a1e", "#4a3626"])


@objeto("charola_plata", "Charola de plata con asas", "servicio", medidas=(0.52, 0.32, 0.03), donde="servicio de café y desayunos", max_tris=260)
def charola_plata(o):
    o.extrusion(rect_redondo(0.46, 0.32, 0.04, 3), 0.008, "plata", bisel=0.003, fondo=True)
    for s in (-1, 1):
        o.tubo([(s * 0.225, -0.06, 0.008), (s * 0.255, -0.05, 0.026), (s * 0.255, 0.05, 0.026), (s * 0.225, 0.06, 0.008)], 0.004, "plata", 5)


@objeto("cubitera", "Cubitera de plata con espumoso en hielo", "servicio", medidas=(0.25, 0.22, 0.4), donde="en la mesa o en su pie, junto a la mesa que celebra", max_tris=800)
def cubitera(o):
    o.revolucion([(0.07, 0), (0.08, 0.006), (0.105, 0.2), (0.11, 0.205), (0.104, 0.205), (0.1, 0.19)], "plata", 14)
    o.revolucion([(0.1, 0.176), (0.05, 0.186), (0, 0.182)], "satinado", 12, "#e6f1f4")
    _hielos(o, 6, 0.13, 0.178, lado=0.026)
    for s in (-1, 1):
        o.tubo([(s * 0.106, 0, 0.17), (s * 0.126, 0, 0.165), (s * 0.126, 0, 0.14), (s * 0.106, 0, 0.135)], 0.004, "plata", 5, tapas=False)
    o.pon("botella_espumoso", 0.012, 0.0, 0.085, rx=-13, rz=20)
    with o.en(0, -0.106, 0.2, rx=8):
        o.colgada(0.16, 0.1, "textil", "blanco", pliegues=2, atras=0.03, nv=3)


@objeto("cubitera_pie", "Cubitera con pie de piso", "servicio", medidas=(0.3, 0.3, 1.0), donde="de pie junto a la mesa", max_tris=920)
def cubitera_pie(o):
    o.revolucion([(0.14, 0), (0.15, 0.008), (0.03, 0.03), (0.014, 0.06), (0.014, 0.52), (0.05, 0.585), (0.09, 0.6)], "plata", 10)
    o.pon("cubitera", 0, 0, 0.6)


@objeto("hielera", "Hielera de acero con pinzas", "servicio", medidas=(0.16, 0.16, 0.195), donde="barra y servicio a la habitación", max_tris=420)
def hielera(o):
    o.revolucion([(0.06, 0), (0.07, 0.004), (0.078, 0.15), (0.08, 0.152), (0.074, 0.152), (0.072, 0.14)], "acero_cepillado", 12)
    o.revolucion([(0.072, 0.128), (0.03, 0.136), (0, 0.132)], "satinado", 10, "#e6f1f4")
    _hielos(o, 5, 0.09, 0.13)
    o.pon("pinzas_hielo", 0.02, 0.0, 0.142, rz=35, rx=-28)


@objeto("panera", "Panera de mimbre con pan de la casa", "servicio", medidas=(0.26, 0.19, 0.086), donde="al centro de la mesa servida", max_tris=520)
def panera(o):
    o.revolucion([(0.09, 0), (0.1, 0.004), (0.128, 0.062), (0.13, 0.066), (0.124, 0.066), (0.1, 0.012), (0, 0.01)], "mimbre", 14, "#b08a52", sy=0.72)
    o.revolucion([(0.132, 0.07), (0.12, 0.058), (0.06, 0.03), (0, 0.028)], "textil", 10, "blanco", sy=0.72, suave=180)
    for x, y, r, c, sx in ((-0.05, 0.01, 0.034, "pan", 1.3), (0.045, 0.025, 0.036, "#b8743a", 1.0), (0.03, -0.04, 0.03, "#d9a05a", 1.5), (-0.03, -0.045, 0.028, "#a86a34", 1.0)):
        with o.en(x, y, 0.028):
            o.esfera(r, "comida", 8, 4, c, sx=sx, sz=0.8)


@objeto("cloche", "Campana de plata", "servicio", medidas=(0.29, 0.29, 0.165), donde="sobre el plato fuerte al salir de cocina y en servicio a la habitación", max_tris=280)
def cloche(o):
    o.revolucion([(0.145, 0), (0.145, 0.008), (0.132, 0.066), (0.09, 0.115), (0.03, 0.138), (0.011, 0.14), (0.009, 0.15), (0.017, 0.158), (0.012, 0.165), (0, 0.166)], "plata", 16)


@objeto("cafetera", "Cafetera de plata", "servicio", medidas=(0.2, 0.11, 0.21), donde="servicio de café en la mesa y en la estación", max_tris=420)
def cafetera(o):
    o.revolucion([(0.045, 0), (0.05, 0.005), (0.055, 0.06), (0.042, 0.14), (0.04, 0.17), (0.043, 0.174), (0.03, 0.192), (0.008, 0.198), (0.011, 0.207), (0, 0.21)], "plata", 12)
    o.tubo(curva([(-0.045, 0, 0.05), (-0.075, 0, 0.09), (-0.085, 0, 0.14), (-0.1, 0, 0.165)], 2), [0.013, 0.01, 0.008, 0.007, 0.006, 0.006, 0.005], "plata", 6)
    _asa(o, 0.045, 0.06, 0.16, "negro", vuelo=0.05, r=0.006)


@objeto("tetera", "Tetera de porcelana", "servicio", medidas=(0.23, 0.13, 0.135), donde="servicio de té", max_tris=420)
def tetera(o):
    o.revolucion([(0.04, 0), (0.045, 0.004), (0.065, 0.05), (0.055, 0.095), (0.035, 0.108), (0.036, 0.112), (0.012, 0.118), (0.012, 0.128), (0, 0.135)], "porcelana", 12)
    o.tubo(curva([(-0.055, 0, 0.04), (-0.085, 0, 0.06), (-0.1, 0, 0.1), (-0.115, 0, 0.108)], 2), [0.012, 0.01, 0.008, 0.007, 0.006, 0.006, 0.005], "porcelana", 6)
    _asa(o, 0.058, 0.035, 0.095, "porcelana", vuelo=0.045, r=0.006)


@objeto("azucarera", "Azucarera con terrones", "servicio", medidas=(0.09, 0.09, 0.06), donde="con el café", max_tris=260)
def azucarera(o):
    _cuenco(o, 0.09, 0.05, seg=12, pie=0.6)
    for i, (x, y, c) in enumerate(((-0.014, 0.008, "#f6f3ea"), (0.014, -0.006, "#c9a06a"), (0.002, 0.018, "#f6f3ea"), (0.0, -0.02, "#f6f3ea"))):
        with o.en(x, y, 0.036 + 0.004 * (i % 2), rz=i * 31, rx=10):
            o.caja(0.014, 0.014, 0.012, "mate", c)


@objeto("cremera", "Jarrita de leche", "servicio", medidas=(0.09, 0.06, 0.075), donde="con el café", max_tris=260)
def cremera(o):
    o.revolucion([(0.02, 0), (0.024, 0.003), (0.03, 0.03), (0.024, 0.06), (0.03, 0.075), (0.027, 0.075), (0.021, 0.06), (0.026, 0.03), (0, 0.006)], "porcelana", 10)
    o.revolucion([(0.024, 0.058), (0, 0.056)], "liquido", 8, "#f4eedf")
    _asa(o, 0.027, 0.018, 0.06, "porcelana", vuelo=0.026, r=0.004)


@objeto("mantequillera", "Mantequilla de la casa", "servicio", medidas=(0.07, 0.07, 0.04), donde="junto a la panera", max_tris=200)
def mantequillera(o):
    _cuenco(o, 0.07, 0.028, seg=10, pie=0.8)
    with o.en(0, 0, 0.012):
        o.revolucion([(0.024, 0), (0.022, 0.012), (0.012, 0.022), (0, 0.028)], "comida_brillo", 8, "#f3df8e")


@objeto("salsas_mesa", "Trío de salsas en cazuelitas", "servicio", medidas=(0.3, 0.1, 0.05), donde="al centro de la mesa con los tacos", max_tris=520)
def salsas_mesa(o):
    o.extrusion(rect_redondo(0.3, 0.1, 0.015, 2), 0.012, "madera_obj", "olivo", bisel=0.002)
    for x, c in ((-0.095, "salsa_roja"), (0.0, "salsa_verde"), (0.095, "#d24a2a")):
        with o.en(x, 0, 0.012):
            _cuenco(o, 0.08, 0.036, mat="loza", seg=10, color_="barro", pie=0.6, dentro="#8a4630")
            o.revolucion([(0.033, 0.027), (0.015, 0.03), (0, 0.029)], "comida_brillo", 8, c)


@objeto("tortillero", "Tortillero de palma con servilleta bordada", "servicio", medidas=(0.23, 0.23, 0.09), donde="en la mesa con los platos mexicanos", max_tris=320)
def tortillero(o):
    o.revolucion([(0.09, 0), (0.098, 0.004), (0.1, 0.06), (0.094, 0.062)], "mimbre", 14, "#c9a868")
    o.revolucion([(0.1, 0.058), (0.092, 0.07), (0.05, 0.078), (0, 0.085)], "textil", 12, ["blanco", "coral", "blanco", "blanco"], suave=180)
    with o.en(0.06, -0.06, 0.064, rz=40, rx=-25):
        o.cilindro(0.07, 0.003, "comida", 10, "masa", fondo=True)


@objeto("canasta_totopos", "Canasta de totopos", "servicio", medidas=(0.2, 0.2, 0.1), donde="al llegar a la mesa, con el guacamole", max_tris=320)
def canasta_totopos(o):
    o.revolucion([(0.06, 0), (0.07, 0.004), (0.098, 0.055), (0.1, 0.058), (0.093, 0.058), (0.066, 0.008), (0, 0.006)], "mimbre", 12, "#a8824a")
    o.revolucion([(0.094, 0.056), (0.05, 0.04), (0, 0.04)], "papel", 10, "#f3ecd8")
    for i in range(9):
        a = i * 2.4
        with o.en(0.045 * math.cos(a), 0.045 * math.sin(a), 0.05 + 0.006 * (i % 3), rz=math.degrees(a), rx=35 + 9 * (i % 4)):
            o.malla([(-0.028, 0, 0), (0.028, 0, 0), (0, 0.05, 0.004)], [(0, 1, 2), (0, 2, 1)], "comida", "#e0b455" if i % 2 else "#d49a3e", suave=0)


@objeto("terminal_cobro", "Terminal de cobro", "servicio", medidas=(0.08, 0.17, 0.041), donde="la lleva el mesero a la mesa; descansa en la estación", max_tris=200)
def terminal_cobro(o):
    with o.en(0, 0, 0.009, rx=6):
        o.caja(0.078, 0.165, 0.022, "satinado", "#1c1d20", r=0.006)
        with o.en(0, 0.03, 0.0222):
            o.lamina(0.062, 0.062, "luz_pantalla", "#9fd8e6")
        for i in range(12):
            with o.en(-0.02 + 0.02 * (i % 3), -0.03 - 0.013 * (i // 3), 0.022):
                o.caja(0.013, 0.008, 0.002, "mate", "#4a4c52")
    with o.en(0, 0.082, 0.02, rx=55):
        o.lamina(0.056, 0.05, "papel", "#f6f3ea", doble=True)


@objeto("pantalla_pos", "Pantalla de comandas", "servicio", medidas=(0.34, 0.2, 0.31), donde="estación de meseros y barra", max_tris=220)
def pantalla_pos(o):
    o.extrusion(rect_redondo(0.2, 0.2, 0.02, 2), 0.012, "satinado", "#1c1d20", bisel=0.002)
    with o.en(rz=180):                                         # la pantalla ve hacia +Y (el frente)
        with o.en(0, 0.03, 0.012, rx=-12):
            o.caja(0.05, 0.02, 0.2, "satinado", "#1c1d20")
        with o.en(0, -0.01, 0.2, rx=62):
            o.caja(0.34, 0.24, 0.016, "satinado", "#1c1d20", r=0.004)
            with o.en(0, 0, 0.0165):
                o.lamina(0.31, 0.21, IMP, uv=ATLAS.uv("pantalla_pos"))


@objeto("pincho_comandas", "Pincho de comandas", "servicio", medidas=(0.11, 0.125, 0.15), donde="pase de cocina y barra", max_tris=170)
def pincho_comandas(o):
    o.revolucion([(0.04, 0), (0.045, 0.004), (0.04, 0.008), (0.004, 0.012), (0.0012, 0.02), (0.0012, 0.146), (0, 0.15)], "acero_pulido", 8)
    for i in range(5):
        with o.en(0, 0, 0.014 + i * 0.004, rz=i * 37):
            o.lamina(0.075, 0.1, IMP, uv=ATLAS.uv("comanda"), nx=2, ny=2, f=lambda x, y: 0.006 * abs(x) / 0.04, doble=True)


@objeto("timbre", "Timbre del pase", "servicio", medidas=(0.085, 0.085, 0.06), donde="pase de cocina: «¡sale!»", max_tris=160)
def timbre(o):
    o.revolucion([(0.04, 0), (0.0425, 0.004), (0.04, 0.008)], "negro", 12)
    o.revolucion([(0.039, 0.008), (0.037, 0.03), (0.022, 0.046), (0.006, 0.05), (0.006, 0.056), (0, 0.058)], "acero_pulido", 12)


@objeto("pila_platos", "Pila de platos limpios", "servicio", medidas=(0.27, 0.27, 0.13), donde="estación de meseros y pase de cocina", max_tris=560)
def pila_platos(o):
    pf = []
    for i in range(9):
        z = i * 0.0125
        pf += [(0.085, z + 0.002), (0.135, z + 0.019)]
    pf += [(0.105, 0.108), (0.09, 0.105), (0, 0.104)]
    o.revolucion(pf, "porcelana", 14, suave=30)


@objeto("pila_servilletas", "Pila de servilletas de lino", "servicio", medidas=(0.21, 0.21, 0.082), donde="estación de meseros", max_tris=400)
def pila_servilletas(o):
    o.doblada(0.21, 0.21, 12, 0.0055, "textil", "hueso", lomo=2)


@objeto("rollo_cubiertos", "Cubiertos envueltos en servilleta", "servicio", medidas=(0.043, 0.24, 0.04), donde="mesas informales, bar de playa y estación", max_tris=420)
def rollo_cubiertos(o):
    with o.en(0, -0.02, 0, rz=90):
        o.rollo(0.02, 0.17, "textil", "hueso", vueltas=2.0, seg=8)
    o.pon("tenedor_mesa", -0.006, 0.014, 0.016)
    o.pon("cuchillo_mesa", 0.008, 0.0, 0.016)
    with o.en(0, -0.03, 0.02, rx=90):
        o.revolucion([(0.0215, -0.012), (0.0215, 0.012)], "papel", 10, "turquesa")


@objeto("pizarra_especiales", "Pizarra de especiales del día", "servicio", medidas=(0.56, 0.52, 1.0), donde="entrada del restaurante y bar de playa", max_tris=300)
def pizarra_especiales(o):
    for s in (-1, 1):
        with o.en(0, s * 0.25, 0, rx=s * 14.5):
            o.caja(0.56, 0.03, 1.02, "madera_obj", "nogal", r=0.004)
            with o.en(0, s * 0.0155, 0.56, rx=90, rz=0 if s < 0 else 180):
                o.lamina(0.48, 0.78, IMP, uv=ATLAS.uv("pizarra"))


@objeto("servilletero_barra", "Organizador de barra: servilletas, popotes y agitadores", "servicio", medidas=(0.24, 0.14, 0.2), donde="sobre la barra, cada dos o tres bancos", max_tris=320)
def servilletero_barra(o):
    o.caja(0.24, 0.14, 0.012, "satinado", "#18181a")
    for x, w in ((-0.118, 0.006), (0.118, 0.006), (0.02, 0.006)):
        with o.en(x, 0, 0.012):
            o.caja(w, 0.14, 0.09, "satinado", "#18181a")
    for y in (-0.067, 0.067):
        with o.en(0, y, 0.012):
            o.caja(0.24, 0.006, 0.09, "satinado", "#18181a")
    with o.en(-0.05, 0, 0.012):
        o.caja(0.12, 0.12, 0.06, "papel", "#f6f3ea")
    for i in range(7):
        with o.en(0.05 + 0.012 * (i % 3), -0.03 + 0.014 * (i // 2), 0.012, rx=6 * (i % 3 - 1), ry=5 * (i % 2)):
            o.cilindro(0.0032, 0.19, "mate", 5, ("#f6f3ea", "turquesa", "#1c1c1c")[i % 3])


@objeto("jarra_cafe", "Jarra térmica de café", "servicio", medidas=(0.195, 0.13, 0.25), donde="desayunos y estación de café", max_tris=320)
def jarra_cafe(o):
    o.revolucion([(0.055, 0), (0.062, 0.006), (0.065, 0.14), (0.05, 0.2), (0.046, 0.21)], "acero_cepillado", 12)
    o.revolucion([(0.048, 0.208), (0.05, 0.225), (0.03, 0.24), (0.012, 0.243), (0, 0.25)], "negro", 10)
    _asa(o, 0.06, 0.06, 0.19, "negro", vuelo=0.05, r=0.008)
    o.tubo([(-0.046, 0, 0.2), (-0.066, 0, 0.214), (-0.076, 0, 0.212)], 0.008, "acero_cepillado", 5)


# ── Utensilios de bar ───────────────────────────────────────────────────────────────────────────────────
@objeto("coctelera", "Coctelera de tres piezas", "bar", medidas=(0.085, 0.085, 0.24), donde="estación del cantinero", max_tris=220)
def coctelera(o):
    o.revolucion([(0.03, 0), (0.034, 0.004), (0.0425, 0.15), (0.042, 0.155), (0.03, 0.195), (0.02, 0.2), (0.02, 0.232), (0.014, 0.24), (0, 0.24)], "acero_pulido", 12)


@objeto("vaso_mezclador", "Vaso mezclador tallado con cuchara", "bar", medidas=(0.1, 0.1, 0.31), donde="estación del cantinero", max_tris=420)
def vaso_mezclador(o):
    _vaso(o, 0.15, 0.095, 0.09, seg=12, culo=0.016, liquido="#b3401e", nivel=0.45)
    _hielos(o, 4, 0.06, 0.04)
    o.pon("cuchara_bar", 0.02, 0.0, 0.16, rx=82, rz=20)


@objeto("jigger", "Medidor doble (jigger)", "bar", medidas=(0.045, 0.045, 0.11), donde="estación del cantinero", max_tris=160)
def jigger(o):
    o.revolucion([(0.019, 0), (0.019, 0.001), (0.006, 0.048), (0.006, 0.052), (0.0225, 0.11), (0.021, 0.11), (0.005, 0.054)], "acero_pulido", 10)


@objeto("colador_coctel", "Colador de gusanillo", "bar", medidas=(0.1, 0.16, 0.014), donde="estación del cantinero", max_tris=200)
def colador_coctel(o):
    o.cilindro(0.045, 0.002, "acero_pulido", 12, fondo=True)
    o.tubo([(0.045 * math.cos(a), 0.045 * math.sin(a), 0.006 + 0.003 * (i % 2)) for i, a in enumerate([k * PI / 9 for k in range(4, 15)])], 0.005, "acero_pulido", 5)
    o.barrido([(-0.115, 0.004, 0.006, 0.002), (-0.045, 0.002, 0.009, 0.002)], "acero_pulido")


@objeto("cuchara_bar", "Cuchara de bar trenzada", "bar", medidas=(0.022, 0.3, 0.008), donde="estación del cantinero", max_tris=120)
def cuchara_bar(o):
    o.tubo([(0, -0.15, 0.003), (0, 0.11, 0.003)], 0.002, "acero_pulido", 5)
    o.barrido([(0.108, 0.003, 0.003, 0.0015), (0.125, 0.003, 0.011, 0.0015, 0.004), (0.142, 0.003, 0.009, 0.0015, 0.004), (0.15, 0.004, 0.003, 0.0012)], "acero_pulido", k=3)
    with o.en(0, -0.15, 0.003):
        o.esfera(0.004, "acero_pulido", 6, 3, z=0)


@objeto("mortero_bar", "Mortero de madera para macerar", "bar", medidas=(0.035, 0.035, 0.22), donde="estación del cantinero: mojitos", max_tris=120)
def mortero_bar(o):
    o.revolucion([(0, 0), (0.016, 0), (0.0175, 0.02), (0.012, 0.05), (0.014, 0.16), (0.0165, 0.2), (0.012, 0.22), (0, 0.22)], "madera_obj", 8, "olivo")


def _rodaja(o, r, piel="limon", pulpa="#dfe8a8", g=0.004, seg=10):
    """Rodaja de cítrico acostada: pulpa clara al centro y cáscara al canto."""
    o.revolucion([(0, 0), (r, 0), (r, g), (0, g)], "comida_brillo", seg, [pulpa, piel, piel, pulpa])


def _gajo(o, r, piel="limon", pulpa="#dfe8a8", ancho=60):
    """Gajo de limón: cuña de esfera."""
    o.revolucion([(0, -r), (r * 0.7, -r * 0.7), (r, 0), (r * 0.7, r * 0.7), (0, r)], "comida_brillo", 3, piel, arco_=(-ancho / 2, ancho / 2), suave=180)
    for s in (-1, 1):
        a = math.radians(s * ancho / 2)
        P = [(0, 0, -r), (r * math.cos(a), r * math.sin(a), 0), (0, 0, r)]
        o.malla(P, [(0, 1, 2), (0, 2, 1)], "comida_brillo", pulpa, suave=0)


def _citrico(o, r, piel="limon", sz=1.0, sx=1.0):
    o.esfera(r, "comida", 8, 5, piel, sz=sz, sx=sx)


def _hojas(o, n, largo=0.03, c="#3f8a3a", z=0.0, abre=0.6):
    """Ramito: n hojas en abanico (hierbabuena, albahaca, cilantro)."""
    for i in range(n):
        a = 360 * i / n
        with o.en(0, 0, z, rz=a, rx=40 + 14 * (i % 3)):
            o.barrido([(0, 0, 0.001, 0.001), (largo * 0.45, 0.002, largo * 0.3 * abre, 0.001, 0.002), (largo, 0.0, 0.001, 0.001)], "comida", k=1, color_=c if i % 2 else "#57a548")


@objeto("tabla_bar", "Tabla de corte con limones y cuchillo", "bar", medidas=(0.3, 0.2, 0.067), donde="estación del cantinero", max_tris=520)
def tabla_bar(o):
    o.extrusion(rect_redondo(0.3, 0.2, 0.012, 2), 0.018, "madera_obj", "teca", bisel=0.002)
    with o.en(-0.08, 0.03, 0.018):
        _citrico(o, 0.026, "limon", sz=0.95)
    with o.en(-0.02, 0.05, 0.018):
        _citrico(o, 0.026, "lima", sz=0.5)
        with o.en(0, 0, 0.026):
            _rodaja(o, 0.025, "lima", g=0.0005)
    for i in range(4):
        with o.en(0.03 + i * 0.022, -0.04 + 0.01 * (i % 2), 0.018 + 0.0005, rz=i * 20):
            _rodaja(o, 0.024)
    with o.en(0.07, 0.055, 0.02, rz=-70):
        o.pon("cuchillo_mantequilla", 0, 0, 0, s=1.15)


@objeto("exprimidor", "Exprimidor de limones", "bar", medidas=(0.075, 0.22, 0.06), donde="estación del cantinero y cocina", max_tris=260)
def exprimidor(o):
    o.revolucion([(0.012, 0.006), (0.034, 0.012), (0.037, 0.03), (0.035, 0.03), (0.03, 0.016), (0, 0.012)], "satinado", 10, "limon")
    with o.en(0, 0, 0.022):
        o.revolucion([(0.036, 0.014), (0.033, 0.03), (0.012, 0.038), (0, 0.036)], "satinado", 10, "limon")
    for z in (0.02, 0.04):
        o.barrido([(-0.19, z + 0.004, 0.009, 0.006), (-0.034, z, 0.011, 0.006)], "satinado", color_="limon")


@objeto("pala_hielo", "Pala para hielo", "bar", medidas=(0.085, 0.22, 0.035), donde="en el pozo de hielo de la barra", max_tris=160)
def pala_hielo(o):
    o.rejilla(lambda u, v: ((u - 0.5) * 0.08 * (0.75 + 0.25 * v), -0.03 + v * 0.14, 0.004 + 0.03 * (2 * u - 1) ** 2 * (1 - 0.35 * v)), 6, 3, "acero_cepillado")
    o.rejilla(lambda u, v: ((u - 0.5) * 0.08 * (0.75 + 0.25 * v), -0.03 + v * 0.14, 0.004 + 0.03 * (2 * u - 1) ** 2 * (1 - 0.35 * v)), 6, 3, "acero_cepillado", voltea=True)
    o.tubo([(0, -0.11, 0.03), (0, -0.03, 0.02)], 0.011, "acero_cepillado", 6)


@objeto("tapete_barra", "Tapete escurridor de barra", "bar", medidas=(0.45, 0.1, 0.012), donde="canto de trabajo de la barra", max_tris=80)
def tapete_barra(o):
    o.extrusion(rect_redondo(0.45, 0.1, 0.008, 2), 0.01, "mate", "#141416", bisel=0.002)
    with o.en(0, 0, 0.0102):
        o.lamina(0.42, 0.07, "mate", "#232326")


@objeto("caja_guarniciones", "Caja de guarniciones", "bar", medidas=(0.46, 0.15, 0.103), donde="estación del cantinero: limón, naranja, cerezas, aceitunas, hierbabuena", max_tris=800)
def caja_guarniciones(o):
    o.caja(0.46, 0.15, 0.07, "satinado", "#18181a", r=0.004)
    cosas = ("limon", "naranja", "#8a0f1e", "#6b7a2a", "#3f8a3a", "#f6f3ea")
    for i, c in enumerate(cosas):
        x = -0.1875 + i * 0.075
        with o.en(x, 0, 0.0702):
            o.lamina(0.066, 0.13, "acero_cepillado")
        with o.en(x, 0, 0.071):
            if i < 2:
                for k in range(4):
                    with o.en(0.012 * (k % 2 * 2 - 1), -0.04 + k * 0.026, 0.002 + 0.002 * k, rx=20, rz=k * 40):
                        _rodaja(o, 0.024 if i == 0 else 0.03, c, "#dfe8a8" if i == 0 else "#f6c26a", seg=8)
            elif i < 4:
                for k in range(7):
                    with o.en(0.016 * (k % 3 - 1), -0.045 + (k // 3) * 0.04 + 0.01 * (k % 2), 0):
                        o.esfera(0.009, "comida_brillo", 6, 3, c)
            elif i == 4:
                for k in range(3):
                    with o.en(0, -0.04 + k * 0.04, 0.004):
                        _hojas(o, 5, 0.03)
            else:
                o.revolucion([(0.028, 0), (0.02, 0.012), (0, 0.016)], "mate", 8, c, sy=1.8)


@objeto("licuadora", "Licuadora de barra", "bar", medidas=(0.23, 0.2, 0.45), donde="barra: margaritas frozen y piñas coladas", max_tris=420)
def licuadora(o):
    o.revolucion([(0.1, 0), (0.1, 0.01), (0.085, 0.13), (0.06, 0.15)], "satinado", 4, "#1a1a1c", suave=30)
    with o.en(0, 0, 0.15):
        o.revolucion([(0.05, 0), (0.055, 0.004), (0.078, 0.25), (0.08, 0.255)], "cristal", 8)
        _liquido(o, [(0.05, 0.004), (0.078, 0.25)], "#b8d86a", 0.55, 8)
        o.revolucion([(0.082, 0.25), (0.082, 0.27), (0.04, 0.275), (0.04, 0.295), (0, 0.297)], "negro", 8)
        _asa(o, 0.07, 0.05, 0.22, "negro", vuelo=0.05, r=0.009)
    with o.en(0, -0.071, 0.06, rx=85):
        o.cilindro(0.016, 0.006, "acero_cepillado", 8)


@objeto("maquina_espresso", "Máquina de espresso de dos grupos", "bar", medidas=(0.72, 0.52, 0.5), donde="estación de café y contrabarra", max_tris=800)
def maquina_espresso(o):
    with o.en(rz=180):                                         # el frente (lo que ve quien lo usa o lo mira) hacia +Y
        with o.en(0, 0.03, 0.03):
            o.caja(0.72, 0.46, 0.4, "acero_pulido", r=0.02)
        for x in (-0.3, 0.3):
            for y in (-0.15, 0.2):
                with o.en(x, y, 0):
                    o.cilindro(0.02, 0.03, "negro", 6)
        with o.en(0, -0.1, 0.03):
            o.caja(0.6, 0.24, 0.035, "satinado", "#1a1a1c", r=0.004)
        for x in (-0.16, 0.16):
            with o.en(x, -0.14, 0.24):
                o.cilindro(0.034, 0.06, "acero_cepillado", 10, fondo=True)
                with o.en(0, 0, -0.03):
                    o.cilindro(0.036, 0.03, "acero_cepillado", 10, fondo=True)
                o.tubo([(0, -0.02, -0.018), (0, -0.16, -0.03)], 0.011, "negro", 6)
            with o.en(x, -0.14, 0.065):
                o.revolucion([(0.022, 0), (0.03, 0.05), (0.027, 0.05), (0.02, 0.006), (0, 0.004)], "porcelana", 8)
        o.tubo([(0.31, -0.16, 0.34), (0.33, -0.2, 0.3), (0.33, -0.22, 0.12)], 0.006, "acero_pulido", 5)
        with o.en(0, -0.201, 0.36, rx=90):
            o.lamina(0.2, 0.05, "luz_pantalla", "#f0b860")
        for i in range(8):
            with o.en(-0.26 + (i % 4) * 0.075, 0.0 + (i // 4) * 0.09, 0.43):
                o.revolucion([(0.03, 0.05), (0.022, 0), (0, 0.002)], "porcelana", 8)
        o.tubo([(-0.34, -0.19, 0.45), (0.34, -0.19, 0.45), (0.34, 0.24, 0.45), (-0.34, 0.24, 0.45)], 0.005, "acero_pulido", 4, cerrado=True)


@objeto("molino_cafe", "Molino de café", "bar", medidas=(0.2, 0.35, 0.55), donde="junto a la máquina de espresso", max_tris=320)
def molino_cafe(o):
    o.caja(0.2, 0.3, 0.3, "satinado", "#1a1a1c", r=0.015)
    with o.en(0, 0.03, 0.3):
        o.revolucion([(0.05, 0), (0.09, 0.2), (0.09, 0.24), (0, 0.25)], "cristal", 10)
        o.revolucion([(0.048, 0.002), (0.075, 0.12), (0, 0.13)], "satinado", 10, "cafe")
    with o.en(0, -0.1, 0.16):
        o.tubo([(0, -0.03, 0), (0, -0.1, -0.02)], 0.012, "acero_cepillado", 6)


@objeto("torre_cerveza", "Torre de cerveza de barril con tres grifos", "bar", medidas=(0.3, 0.22, 0.5), donde="sobre la barra", max_tris=520)
def torre_cerveza(o):
    o.revolucion([(0.06, 0), (0.065, 0.008), (0.045, 0.02), (0.04, 0.3), (0.05, 0.32)], "laton", 12)
    with o.en(0, 0, 0.32, ry=90):
        o.revolucion([(0, -0.13), (0.045, -0.13), (0.045, 0.13), (0, 0.13)], "laton", 10)
    for i, c in enumerate(("oro", "#1c1c1c", "coral")):
        x = (i - 1) * 0.09
        o.tubo([(x, -0.04, 0.32), (x, -0.08, 0.31), (x, -0.085, 0.27)], 0.009, "acero_pulido", 5)
        with o.en(x, -0.07, 0.33, rx=-12):
            o.revolucion([(0.008, 0), (0.016, 0.03), (0.02, 0.12), (0.016, 0.17), (0, 0.17)], "satinado", 6, c)
    with o.en(0, -0.07, 0):
        o.caja(0.3, 0.14, 0.015, "acero_cepillado", r=0.003)


@objeto("cubeta_cervezas", "Cubeta de cervezas en hielo", "bar", medidas=(0.26, 0.26, 0.3), donde="mesas de la terraza, bar de alberca y club de playa", max_tris=1000)
def cubeta_cervezas(o):
    o.revolucion([(0.085, 0), (0.095, 0.006), (0.125, 0.17), (0.13, 0.174), (0.122, 0.174), (0.118, 0.16)], "acero_cepillado", 12)
    o.revolucion([(0.118, 0.15), (0.05, 0.158), (0, 0.154)], "satinado", 10, "#e6f1f4")
    _hielos(o, 6, 0.16, 0.15, lado=0.026)
    for i in range(5):
        a = i * 2 * PI / 5 + 0.3
        o.pon("botella_cerveza" if i % 2 == 0 else "botella_cerveza_oscura", 0.055 * math.cos(a), 0.055 * math.sin(a), 0.05, rz=math.degrees(a) + 90, rx=-14, ligero=True)
    o.tubo([(0.127 * math.cos(a), 0, 0.165 + 0.08 * math.sin(a)) for a in [k * PI / 8 for k in range(9)]], 0.003, "acero_cepillado", 4, tapas=False)


@objeto("botanero", "Botana de la casa", "bar", medidas=(0.11, 0.11, 0.05), donde="con cada trago en la barra", max_tris=340)
def botanero(o):
    _cuenco(o, 0.11, 0.04, mat="loza", seg=12, color_="#2c3a40", pie=0.55)
    o.revolucion([(0.048, 0.03), (0.03, 0.04), (0, 0.044)], "comida", 10, "#b8823a")
    for i in range(8):
        a = i * 2.4
        with o.en(0.028 * math.cos(a), 0.028 * math.sin(a), 0.038 + 0.003 * (i % 2)):
            o.esfera(0.006, "comida", 5, 3, "#c99a4a" if i % 2 else "#8a5a2a", sx=1.5)


@objeto("plato_limones", "Platito de limones y sal", "bar", medidas=(0.13, 0.13, 0.022), donde="con el tequila y la cerveza", max_tris=320)
def plato_limones(o):
    _plato(o, 0.13, 0.014, seg=12)
    for i in range(4):
        with o.en(-0.02 + 0.022 * i, 0.012 * (i % 2) - 0.015, 0.022, rz=30 * i, ry=90):
            _gajo(o, 0.018)
    with o.en(0.02, 0.035, 0.005):
        o.revolucion([(0.018, 0), (0.008, 0.008), (0, 0.01)], "mate", 6, "#f6f3ea")


@objeto("frutero_citricos", "Frutero de cítricos", "bar", medidas=(0.26, 0.26, 0.14), donde="sobre la barra y en la cocina", max_tris=620)
def frutero_citricos(o):
    o.revolucion([(0.05, 0), (0.055, 0.004), (0.03, 0.012), (0.03, 0.03), (0.125, 0.07), (0.13, 0.072), (0.12, 0.072), (0, 0.04)], "madera_obj", 12, "olivo")
    for i, (r, a, d, c, z) in enumerate(((0.032, 0, 0.06, "naranja", 0.05), (0.032, 2.1, 0.065, "naranja", 0.05), (0.026, 4.2, 0.07, "limon", 0.052), (0.026, 1.0, 0.07, "lima", 0.052), (0.026, 3.2, 0.06, "limon", 0.05), (0.026, 5.3, 0.07, "lima", 0.052), (0.03, 0.5, 0.01, "naranja", 0.08))):
        with o.en(d * math.cos(a), d * math.sin(a), z):
            _citrico(o, r, c)


@objeto("popotero", "Vaso de popotes de papel", "bar", medidas=(0.08, 0.07, 0.21), donde="barra y bar de playa", max_tris=200)
def popotero(o):
    o.revolucion([(0.03, 0), (0.034, 0.003), (0.037, 0.11), (0.035, 0.11), (0.031, 0.006), (0, 0.005)], "acero_cepillado", 10)
    for i in range(8):
        a = i * 2.4
        with o.en(0.016 * math.cos(a), 0.016 * math.sin(a), 0.006, rx=7 * math.sin(a), ry=7 * math.cos(a)):
            o.cilindro(0.003, 0.2, "mate", 4, ("#f6f3ea", "turquesa", "coral")[i % 3])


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


# ── Cocina a la vista ───────────────────────────────────────────────────────────────────────────────────
def _sarten(o, d, h, mat, mango=0.2, mango_mat=None, dentro=None):
    R = d / 2
    o.revolucion([(R * 0.8, 0), (R, h), (R - 0.004, h), (R * 0.8 - 0.003, 0.005), (0, 0.004)], mat, 14)
    o.barrido([(-R - mango, h + 0.03, 0.011, 0.008), (-R - mango * 0.4, h + 0.012, 0.009, 0.007), (-R + 0.004, h - 0.006, 0.012, 0.006)], mango_mat or mat)
    if dentro:
        dentro(o, R * 0.78)


@objeto("sarten", "Sartén de acero con verduras salteadas", "cocina", medidas=(0.28, 0.5, 0.08), donde="fuegos de la cocina a la vista", max_tris=520)
def sarten(o):
    def salteado(o, r):
        o.revolucion([(r, 0.005), (r * 0.5, 0.014), (0, 0.016)], "comida_brillo", 10, "#c98a2a")
        for i in range(10):
            a = i * 2.4
            with o.en(r * 0.6 * math.cos(a) * (0.4 + 0.06 * (i % 5)), r * 0.6 * math.sin(a) * (0.4 + 0.06 * (i % 5)), 0.014, rz=i * 50, rx=12):
                o.caja(0.03, 0.008, 0.006, "comida_brillo", ("#c8281c", "#e8b82a", "#3f8a3a", "#f0e0b0")[i % 4])
    _sarten(o, 0.28, 0.05, "acero_cepillado", dentro=salteado)


@objeto("sarten_hierro", "Sartén de hierro con rib eye", "cocina", medidas=(0.3, 0.5, 0.08), donde="parrilla de la cocina a la vista", max_tris=520)
def sarten_hierro(o):
    def carne(o, r):
        with o.en(0, 0, 0.005, rz=25):
            o.extrusion(curva([(-0.07, -0.03), (-0.02, -0.055), (0.06, -0.04), (0.08, 0.01), (0.03, 0.05), (-0.05, 0.045)], 2, cerrada=True), 0.024, "comida_brillo", "#5a2a18", bisel=0.006)
        with o.en(0.08, 0.06, 0.006):
            _hojas(o, 4, 0.04, "#3a6a2a")
        with o.en(-0.07, 0.07, 0.005):
            o.esfera(0.014, "comida", 6, 4, "#f0e6c8")
    _sarten(o, 0.3, 0.045, "hierro", mango=0.18, dentro=carne)


def _olla(o, d, h, mat, dentro=None, asas=True, seg=14):
    R = d / 2
    o.revolucion([(R * 0.94, 0), (R, 0.008), (R, h), (R + 0.004, h + 0.003), (R - 0.004, h + 0.003), (R - 0.004, h * 0.75)], mat, seg)
    if dentro:
        o.revolucion([(R - 0.004, h * 0.8), (0, h * 0.8)], "comida_brillo", seg, dentro)
    if asas:
        for s in (-1, 1):
            o.tubo([(s * R, -0.03, h * 0.78), (s * (R + 0.03), -0.025, h * 0.8), (s * (R + 0.03), 0.025, h * 0.8), (s * R, 0.03, h * 0.78)], 0.005, mat, 5)


@objeto("olla", "Olla de acero con caldo", "cocina", medidas=(0.31, 0.25, 0.17), donde="fuegos de la cocina a la vista", max_tris=420)
def olla(o):
    _olla(o, 0.25, 0.16, "acero_cepillado", dentro="#c8742a")


@objeto("olla_barro", "Olla de barro con frijoles", "cocina", medidas=(0.3, 0.29, 0.42), donde="cocina a la vista y estación del comal", max_tris=420)
def olla_barro(o):
    o.revolucion([(0.07, 0), (0.09, 0.01), (0.15, 0.1), (0.13, 0.19), (0.1, 0.215), (0.115, 0.24), (0.105, 0.24), (0.09, 0.215)], "loza", 14, "barro")
    o.revolucion([(0.092, 0.2), (0, 0.2)], "comida_brillo", 12, "#3a1e16")
    with o.en(0.03, 0, 0.2, rx=-50, rz=20):
        o.pon("cucharon", 0, -0.12, 0)


@objeto("cacerola_cobre", "Cacerola de cobre con salsa", "cocina", medidas=(0.2, 0.4, 0.1), donde="fuegos de la cocina a la vista", max_tris=420)
def cacerola_cobre(o):
    _olla(o, 0.2, 0.09, "cobre", dentro="mole", asas=False)
    o.barrido([(-0.3, 0.1, 0.01, 0.007), (-0.1, 0.08, 0.012, 0.006)], "laton")


@objeto("cucharon", "Cucharón", "cocina", medidas=(0.09, 0.33, 0.062), donde="cocina a la vista", max_tris=200)
def cucharon(o):
    o.barrido([(-0.165, 0.06, 0.008, 0.003), (0.08, 0.012, 0.006, 0.003)], "acero_cepillado")
    with o.en(0, 0.12, 0):
        o.revolucion([(0, 0), (0.03, 0.008), (0.045, 0.035), (0.042, 0.035), (0.028, 0.01), (0, 0.004)], "acero_cepillado", 10)


@objeto("espatula", "Espátula de cocina", "cocina", medidas=(0.08, 0.34, 0.035), donde="plancha y parrilla", max_tris=120)
def espatula(o):
    o.barrido([(-0.17, 0.03, 0.012, 0.012), (-0.03, 0.022, 0.011, 0.011)], "satinado", color_="#1c1c1c")
    o.barrido([(-0.03, 0.022, 0.006, 0.003), (0.04, 0.006, 0.008, 0.002)], "acero_cepillado")
    o.barrido([(0.04, 0.005, 0.03, 0.0015), (0.17, 0.002, 0.04, 0.0015)], "acero_cepillado")


@objeto("pinzas_cocina", "Pinzas de cocina", "cocina", medidas=(0.024, 0.3, 0.03), donde="plancha, parrilla y comal", max_tris=120)
def pinzas_cocina(o):
    for s in (-1, 1):
        o.barrido([(-0.15, 0.016, 0.008, 0.0015, 0, 0), (0.0, 0.016 + s * 0.012, 0.008, 0.0015, 0, 0), (0.13, 0.016 + s * 0.014, 0.009, 0.0015, 0, 0), (0.15, 0.016 + s * 0.012, 0.012, 0.0015, 0, 0)], "acero_cepillado")


@objeto("batidor", "Batidor de globo", "cocina", medidas=(0.061, 0.3, 0.061), donde="cocina a la vista", max_tris=320)
def batidor(o):
    o.tubo([(0, -0.15, 0.035), (0, -0.03, 0.035)], 0.009, "acero_cepillado", 6)
    for i in range(4):
        with o.en(0, 0, 0.035, ry=45 * i):
            o.tubo(curva([(0, -0.03, 0), (0.03, 0.06, 0), (0.02, 0.13, 0), (0, 0.15, 0), (-0.02, 0.13, 0), (-0.03, 0.06, 0), (0, -0.03, 0)], 2), 0.0012, "acero_pulido", 3, tapas=False)


@objeto("cuchillo_chef", "Cuchillo de chef", "cocina", medidas=(0.05, 0.33, 0.02), donde="sobre la tabla de la cocina", max_tris=120)
def cuchillo_chef(o):
    o.barrido([(-0.165, 0.009, 0.012, 0.016), (-0.05, 0.009, 0.013, 0.018)], "satinado", color_="#1a1a1c")
    o.barrido([(-0.05, 0.004, 0.024, 0.003, 0, 0.011), (0.06, 0.003, 0.022, 0.0022, 0, 0.009), (0.13, 0.003, 0.014, 0.002, 0, 0.002), (0.165, 0.003, 0.002, 0.0015, 0, -0.008)], "acero_pulido")


@objeto("tabla_cortar", "Tabla de cocina con picado", "cocina", medidas=(0.46, 0.33, 0.085), donde="mesa de trabajo de la cocina a la vista", max_tris=700)
def tabla_cortar(o):
    o.extrusion(rect_redondo(0.46, 0.32, 0.015, 2), 0.03, "madera_obj", "olivo", bisel=0.003)
    with o.en(-0.12, 0.03, 0.03):
        o.revolucion([(0.06, 0), (0.03, 0.014), (0, 0.018)], "comida", 8, "#f0e8d8", sy=0.8)          # cebolla picada
    with o.en(0.0, 0.07, 0.03):
        o.revolucion([(0.05, 0), (0.025, 0.012), (0, 0.016)], "comida", 8, "#3f8a3a", sy=0.8)          # cilantro
    with o.en(-0.02, -0.07, 0.03):
        o.esfera(0.032, "comida_brillo", 8, 5, "jitomate", sz=0.85)
    with o.en(0.05, -0.05, 0.03):
        o.esfera(0.03, "comida_brillo", 8, 4, "jitomate", sz=0.5)
    with o.en(-0.15, -0.09, 0.03, rz=30):
        o.esfera(0.03, "comida", 8, 5, "#3a4a22", sx=1.5, sz=0.9)                                    # aguacate
    with o.en(0.17, 0.0, 0.031, rz=-6):
        o.pon("cuchillo_chef", 0, 0, 0)


def _molcajete(o, d=0.2, dentro="salsa_roja"):
    R = d / 2
    o.revolucion([(R * 0.5, 0.03), (R * 0.8, 0.045), (R, 0.1), (R - 0.012, 0.105), (R * 0.7, 0.06), (0, 0.05)], "piedra_obj", 10, "basalto", suave=75)
    for i in range(3):
        a = i * 2 * PI / 3 + 0.5
        with o.en(R * 0.55 * math.cos(a), R * 0.55 * math.sin(a), 0):
            o.cilindro(0.02, 0.04, "piedra_obj", 5, "basalto", r2=0.026)
    if dentro:
        o.revolucion([(R * 0.82, 0.082), (R * 0.4, 0.085), (0, 0.084)], "comida_brillo", 10, dentro)


@objeto("molcajete", "Molcajete con salsa martajada", "cocina", medidas=(0.2, 0.2, 0.13), donde="cocina a la vista y mesas con platos mexicanos", max_tris=420)
def molcajete(o):
    _molcajete(o)
    with o.en(0.03, 0.02, 0.085, rx=55, rz=30):
        o.revolucion([(0, 0), (0.022, 0.01), (0.026, 0.04), (0.018, 0.07), (0, 0.075)], "piedra_obj", 6, "basalto")


@objeto("comal", "Comal de barro con tortillas", "cocina", medidas=(0.5, 0.5, 0.036), donde="estación de tortillas de la cocina a la vista", max_tris=420)
def comal(o):
    o.revolucion([(0.2, 0), (0.25, 0.03), (0.245, 0.036), (0.2, 0.014), (0, 0.01)], "loza", 16, ["#6a3a2a", "#8a4a34", "#8a4a34", "#4a2a20", "#2a1a16"])
    for i, (x, y) in enumerate(((-0.09, 0.06), (0.09, 0.07), (0.0, -0.09), (0.11, -0.07))):
        with o.en(x, y, 0.016 + 0.002 * i, rz=i * 40):
            o.revolucion([(0.07, 0), (0.07, 0.003), (0.03, 0.006 + 0.004 * (i % 2)), (0, 0.004)], "comida", 10, ["masa", "masa", "#d8b86a", "#c9a050"])


@objeto("prensa_tortillas", "Prensa de tortillas", "cocina", medidas=(0.24, 0.36, 0.23), donde="estación de tortillas", max_tris=380)
def prensa_tortillas(o):
    with o.en(0, -0.03, 0):
        o.extrusion(circulo(0.115, 14), 0.02, "hierro", bisel=0.003, fondo=True)
    with o.en(0, 0.085, 0.022, rx=-62):
        with o.en(0, -0.115, 0):
            o.extrusion(circulo(0.115, 14), 0.018, "hierro", bisel=0.003, fondo=True)
    o.barrido([(-0.2, 0.1, 0.012, 0.012), (-0.02, 0.06, 0.012, 0.012), (0.1, 0.03, 0.014, 0.014)], "hierro")
    with o.en(0.07, -0.16, 0, rz=20):
        for i in range(5):
            with o.en(0.03 * (i % 2), 0.035 * i - 0.04, 0):
                o.esfera(0.02, "comida", 6, 4, "masa", sz=0.85)


@objeto("especiero", "Frascos de especias y chiles secos", "cocina", medidas=(0.44, 0.09, 0.13), donde="repisa de la cocina a la vista", max_tris=620)
def especiero(o):
    for i, c in enumerate(("#8a1e14", "#c9a03a", "#3a2a1a", "#6a7a2a", "#b8501e")):
        with o.en(-0.176 + i * 0.088, 0, 0):
            o.revolucion([(0.036, 0), (0.04, 0.004), (0.04, 0.085), (0.032, 0.1)], "cristal", 8)
            o.revolucion([(0.037, 0.003), (0.037, 0.07), (0, 0.072)], "comida", 8, c)
            o.revolucion([(0.034, 0.098), (0.034, 0.12), (0.02, 0.128), (0, 0.128)], "madera_obj", 8, "corcho")


@objeto("tazon_acero", "Tazón de acero con preparación", "cocina", medidas=(0.24, 0.24, 0.1), donde="mesa de trabajo de la cocina a la vista", max_tris=320)
def tazon_acero(o):
    o.revolucion([(0.05, 0), (0.09, 0.03), (0.118, 0.09), (0.12, 0.094), (0.114, 0.092), (0.088, 0.035), (0, 0.006)], "acero_pulido", 14)
    o.revolucion([(0.108, 0.07), (0.05, 0.078), (0, 0.08)], "comida_brillo", 12, "aguacate")


@objeto("insertos_cocina", "Insertos de mise en place", "cocina", medidas=(0.53, 0.33, 0.07), donde="línea fría de la cocina a la vista", max_tris=420)
def insertos_cocina(o):
    o.caja(0.53, 0.33, 0.062, "acero_cepillado", r=0.006)
    cs = ("jitomate", "#f0e8d8", "#3f8a3a", "aguacate", "queso", "#c8742a")
    for i, c in enumerate(cs):
        with o.en(-0.17 + (i % 3) * 0.17, -0.078 + (i // 3) * 0.156, 0.0625):
            o.lamina(0.15, 0.14, "negro")
            o.revolucion([(0.07, 0.0005), (0.04, 0.008), (0, 0.011)], "comida_brillo" if i in (0, 3, 5) else "comida", 4, c, suave=30)


@objeto("trapo_cocina", "Trapo de cocina doblado", "cocina", medidas=(0.16, 0.24, 0.022), donde="canto de la mesa de trabajo y hombro del cocinero", max_tris=300)
def trapo_cocina(o):
    o.doblada(0.16, 0.24, 3, 0.006, "textil", "#f1ece0", lomo=3)
    for y in (-0.06, 0.06):
        with o.en(0, y, 0.0185):
            o.lamina(0.158, 0.012, "textil", "turquesa")


@objeto("parrilla_fuegos", "Parrilla de cuatro fuegos encendidos", "cocina", medidas=(0.8, 0.62, 0.062), donde="empotrada en la barra de la cocina a la vista", max_tris=700)
def parrilla_fuegos(o):
    o.caja(0.8, 0.62, 0.03, "acero_cepillado", r=0.004)
    for i in range(4):
        x, y = (i % 2 - 0.5) * 0.38, (i // 2 - 0.5) * 0.28
        with o.en(x, y, 0.03):
            o.revolucion([(0.05, 0), (0.05, 0.012), (0.03, 0.016), (0, 0.016)], "hierro", 10)
            o.revolucion([(0.052, 0.004), (0.064, 0.03), (0.05, 0.012)], "luz_vela", 10, suave=180)
            for a in (0, 90):
                with o.en(0, 0, 0.02, rz=a + 45):
                    o.caja(0.26, 0.012, 0.01, "hierro")
    for i in range(4):
        with o.en(-0.3 + i * 0.2, -0.312, 0.015, rx=90):
            o.cilindro(0.013, 0.02, "negro", 8)


@objeto("plancha", "Plancha con tacos al momento", "cocina", medidas=(0.7, 0.5, 0.09), donde="cocina a la vista", max_tris=700)
def plancha(o):
    o.caja(0.7, 0.5, 0.05, "acero_cepillado", r=0.004)
    with o.en(0, 0.01, 0.05):
        o.caja(0.64, 0.42, 0.012, "hierro")
    for i in range(6):
        with o.en(-0.22 + (i % 3) * 0.16, 0.1 - (i // 3) * 0.15, 0.062, rz=i * 23):
            o.revolucion([(0.06, 0), (0.06, 0.003), (0, 0.004)], "comida", 8, "masa")
            o.revolucion([(0.04, 0.003), (0.02, 0.014), (0, 0.016)], "comida_brillo", 6, ("#8a3a1e", "#a8501e", "#6a2a18")[i % 3])
    with o.en(0.26, -0.02, 0.064, rz=10):
        o.pon("espatula", 0, 0, 0)


@objeto("trompo_pastor", "Trompo de pastor con su piña", "cocina", medidas=(0.42, 0.4, 0.85), donde="esquina de la cocina a la vista: se ve desde el salón", max_tris=800)
def trompo_pastor(o):
    with o.en(rz=180):                                         # el frente (lo que ve quien lo usa o lo mira) hacia +Y
        o.revolucion([(0.2, 0), (0.2, 0.03), (0.17, 0.04), (0, 0.04)], "acero_cepillado", 14)
        o.cilindro(0.006, 0.84, "acero_pulido", 5)
        carne = [(0.05, 0.08), (0.075, 0.12), (0.1, 0.22), (0.13, 0.36), (0.15, 0.5), (0.155, 0.58), (0.12, 0.62), (0, 0.63)]
        o.revolucion(carne, "comida_brillo", 14, ["#7a2a14", "#8a3216", "#a03c18", "#b0481c", "#b8501e", "#a8421a", "#7a2a14", "#7a2a14"], suave=80)
        for i in range(5):                                           # capas marcadas
            z = 0.16 + i * 0.09
            r = 0.086 + (z - 0.12) * 0.155
            o.revolucion([(r + 0.004, z), (r + 0.007, z + 0.006), (r + 0.005, z + 0.012)], "comida", 14, "#5a1e10")
        with o.en(0, 0, 0.63):
            o.revolucion([(0.05, 0), (0.06, 0.03), (0.055, 0.08), (0.03, 0.1), (0, 0.1)], "comida", 8, "#d8a02a", suave=80)
            with o.en(0, 0, 0.1):
                _hojas(o, 6, 0.1, "#4a7a2a", abre=0.25)
        with o.en(0, 0.19, 0.04):
            o.caja(0.3, 0.02, 0.62, "hierro")
            for i in range(4):
                with o.en(0, -0.011, 0.08 + i * 0.14, rx=90):
                    o.lamina(0.26, 0.09, "luz_vela")


@objeto("canasta_verduras", "Canasta de jitomates, chiles y aguacates", "cocina", medidas=(0.36, 0.26, 0.14), donde="barra de la cocina a la vista", max_tris=700)
def canasta_verduras(o):
    o.revolucion([(0.12, 0), (0.13, 0.004), (0.175, 0.07), (0.18, 0.074), (0.17, 0.074), (0.125, 0.01), (0, 0.008)], "mimbre", 14, "#9a7442", sy=0.72)
    cosas = ((-0.09, 0.02, "jitomate", 0.034, 1, 0.9), (-0.03, -0.03, "jitomate", 0.034, 1, 0.9), (0.04, 0.03, "#3a4a22", 0.03, 1.45, 0.9), (0.1, -0.02, "#3a4a22", 0.03, 1.45, 0.9),
             (-0.04, 0.05, "jitomate", 0.032, 1, 0.9), (0.02, -0.01, "limon", 0.025, 1, 1), (0.09, 0.045, "#e8b82a", 0.034, 1, 1.1), (-0.1, -0.035, "limon", 0.025, 1, 1))
    for i, (x, y, c, r, sx, sz) in enumerate(cosas):
        with o.en(x, y, 0.045 + 0.016 * (i % 3), rz=i * 50):
            o.esfera(r, "comida_brillo" if c in ("jitomate", "#e8b82a") else "comida", 8, 4, c, sx=sx, sz=sz)
    for i in range(4):
        with o.en(0.0 + 0.03 * i, 0.07 - 0.012 * i, 0.09, rz=20 + 14 * i, rx=6):
            o.barrido([(-0.06, 0.006, 0.004, 0.006), (-0.02, 0.008, 0.011, 0.016), (0.05, 0.006, 0.006, 0.01), (0.075, 0.008, 0.002, 0.004)], "comida_brillo", color_=("#1e6a2a", "chile")[i % 2])


@objeto("bloque_cuchillos", "Barra imantada con cuchillos", "cocina", medidas=(0.5, 0.05, 0.36), donde="respaldo de la cocina a la vista", max_tris=520)
def bloque_cuchillos(o):
    with o.en(0, 0.015, 0.31):
        o.caja(0.5, 0.02, 0.045, "madera_obj", "nogal", r=0.003)
    for i in range(4):
        with o.en(-0.17 + i * 0.115, -0.002, 0.17 + 0.015 * (i % 2), rx=90, rz=0, s=1.0 - 0.1 * (i % 2)):
            o.pon("cuchillo_chef", 0, 0, 0, rz=180)


@objeto("lampara_calor", "Lámpara de calor del pase", "cocina", medidas=(0.26, 0.26, 0.6), donde="de pie sobre el pase de cocina: mantiene caliente el plato", max_tris=320)
def lampara_calor(o):
    o.revolucion([(0.08, 0), (0.085, 0.006), (0.02, 0.016)], "laton", 12)
    o.tubo([(0, 0.06, 0.01), (0, 0.075, 0.5), (0, 0.04, 0.58), (0, 0.0, 0.58)], 0.007, "laton", 6)
    with o.en(0, 0, 0.44):
        o.revolucion([(0.02, 0.14), (0.05, 0.12), (0.12, 0.02), (0.13, 0), (0.125, 0), (0.05, 0.1)], "cobre", 12)
        o.revolucion([(0.045, 0.03), (0.03, 0.005), (0, 0)], "luz_vela", 8, suave=180)
