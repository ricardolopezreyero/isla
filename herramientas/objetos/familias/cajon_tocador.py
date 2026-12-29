# RLR · Isla La Encantada — Ricardo López Reyero
# Familia CAJÓN · lo del tocador y el baño: arreglarse sin prisa. Se genera con ../fabrica_objetos.py --familia cajon
import math

from .cajon import *  # noqa: F401,F403  (el atlas, los colores y las formas de la familia)

_RLR = "Ricardo López Reyero"
CAREY, MARFIL = "#6a3416", "#ece2cc"


def _cerdas(o, w, l, h, col, nx=9, ny=5, sy=1.0, r=0.0012, mat="mate"):
    for i in range(nx):
        for j in range(ny):
            u, v = (i + .5) / nx * 2 - 1, (j + .5) / ny * 2 - 1
            if u * u + v * v < 1.05:
                with o.en(u * w / 2, v * l / 2, 0, rx=-6 * v, ry=6 * u):
                    o.revolucion([(r, 0), (r * .8, h)], mat, 4, col); o.revolucion([(r * .8, h), (0, h + r * .4)], mat, 4, col)


@pieza("cepillo_carey", "el cepillo de carey", "Cien pasadas antes de dormir, decían las abuelas. Aquí con veinte basta: el mar ya hizo lo demás.", "tocador")
def cepillo_carey(o):
    P = curva([(0.0, -0.110), (0.0105, -0.104), (0.0095, -0.060), (0.0085, -0.028), (0.020, 0.0), (0.0315, 0.040), (0.028, 0.080), (0.0, 0.098), (-0.028, 0.080), (-0.0315, 0.040), (-0.020, 0.0), (-0.0085, -0.028), (-0.0095, -0.060), (-0.0105, -0.104)], 3, cerrada=True)
    o.extrusion(P, 0.0105, "brillo", CAREY, bisel=0.0032, fondo=True)
    with o.en(0, 0.042, 0.0105):
        o.revolucion([(0.0265, -0.0008), (0.025, 0.0026), (0.012, 0.0046), (0, 0.005)], "cuero", 24, "#d9a78a", sy=1.55)
        with o.en(0, 0, 0.0028):
            _cerdas(o, 0.044, 0.070, 0.0125, "#e8d9b8", 7, 9, r=0.00085)
    o.tubo([(0, -0.094, 0.0108), (0, -0.040, 0.0108)], 0.0008, "metal", 5, M_ORO)


@pieza("peine_carey", "el peine de carey", "Dientes anchos, pulidos uno por uno. No jala, convence.", "tocador")
def peine_carey(o):
    losa(o, -0.082, 0.082, 0.010, 0.021, 0, 0.0040, "brillo", CAREY, r=0.0016)
    for i in range(30):
        x = -0.0775 + i * 0.00535
        o.malla([(x - .0016, .011, .0002), (x + .0016, .011, .0002), (x + .0005, -.0190, .0010), (x - .0005, -.0190, .0010), (x - .0016, .011, .0038), (x + .0016, .011, .0038), (x + .0005, -.0190, .0028), (x - .0005, -.0190, .0028)],
                [(4, 7, 6), (4, 6, 5), (0, 1, 2), (0, 2, 3), (0, 3, 7), (0, 7, 4), (1, 5, 6), (1, 6, 2), (3, 2, 6), (3, 6, 7)], "brillo", CAREY, 30)
    for s in (-1, 1):
        losa(o, *sorted((s * 0.0835, s * 0.0795)), -0.019, 0.0215, -0.0002, 0.0042, "brillo", CAREY, r=0.0014)
    with o.en(0, 0.0155, 0.0041):
        o.extrusion(circulo(0.0034, 14), 0.0003, "metal", M_ORO)


@pieza("espejo_mano", "", "De los que hacen que uno levante la ceja sin querer.", "tocador", {"plata": ("el espejo de mano de plata", (M_PLATA, "#e9e6dc")), "nacar": ("el espejo de mano de nácar", (M_ORO, "#efe4dc"))}, gracia="voltea")
def espejo_mano(o, d):
    m, c = d
    with o.en(0, 0.045, 0):
        o.revolucion([(0, 0.0010), (0.030, 0.0010), (0.046, 0.0022), (0.0490, 0.0055), (0.0462, 0.0088), (0.0432, 0.0088), (0.0425, 0.0072)], "metal", 36, m, sy=1.12); o.revolucion([(0.0428, 0.0074), (0, 0.0074)], "espejo", 32, sy=1.12)
        for i in range(24):
            a = i * PI / 12
            with o.en(0.0472 * math.cos(a), 0.0472 * 1.12 * math.sin(a), 0.0072):
                o.esfera(0.0013, "metal", 6, 4, m)
    with o.en(0, -0.007, 0.0052, rx=90):
        o.revolucion([(0.0040, -0.004), (0.0065, 0.002), (0.0048, 0.008), (0.0060, 0.014)], "metal", 14, m, sy=0.7); o.revolucion([(0.0060, 0.014), (0.0074, 0.030), (0.0082, 0.056), (0.0066, 0.078)], "brillo", 16, c, sy=0.7); o.revolucion([(0.0070, 0.078), (0.0078, 0.081), (0.0055, 0.087), (0.0062, 0.091), (0, 0.097)], "metal", 14, m, sy=0.7)


@pieza("brochas_rollo", "el rollo de brochas", "Pelo suavísimo y mango de ébano. Se desenrolla y ya parece camerino.", "tocador")
def brochas_rollo(o):
    w, d = 0.170, 0.205
    bisel(o, w, d, 0.0026, "cuero", "#d8a99a", r=0.006, b=0.0008); puntadas(o, rect_redondo(w - .008, d - .008, .004, 2), "#f4e6da", .008, .0045, 0.0027)
    losa(o, -w / 2 + .002, w / 2 - .002, -d / 2 + .003, -d / 2 + .088, 0.0026, 0.0050, "cuero", "#cf9c8c", r=0.0008)
    for i, (r, L, c, f) in enumerate(((.0110, .034, "#3a2418", 1.0), (.0085, .030, "#e9dcc8", .8), (.0070, .028, "#3a2418", .6), (.0050, .024, "#5a3420", .45), (.0034, .020, "#2a1a12", .3), (.0020, .015, "#2a1a12", .2))):
        x = (-.068, -.041, -.018, .003, .021, .037)[i] * 1.14; y0 = -d / 2 + .012
        with o.en(x, y0, 0.0078 if i < 2 else 0.0066, rx=-90, rz=(-1, 1, 0, 1, -1, 0)[i]):
            o.revolucion([(0, 0), (.0022, .001), (.0034, .012), (.0044, .070), (.0034, .108 + .006 * (i % 2))], "brillo", 12, EBANO); z = .108 + .006 * (i % 2); o.revolucion([(.0040, z), (.0046 + .15 * r, z + .018)], "metal", 14, M_ROSA); z += .018
            o.revolucion([(.0044 + .15 * r, z), (r * .95, z + L * .45), (r * .88, z + L * .8), (r * .4, z + L * .97), (0, z + L)], "terciopelo", 14, c, sy=.62)
    for i in range(1, 6):
        x = (-.0545, -.0295, -.0075, .012, .029)[i - 1] * 1.14
        with o.en(x, -d / 2 + .045, 0.0051):
            o.lamina(0.0008, 0.078, "textil", "#f4e6da")


def _perfume(o, forma, col, liq, tap, cel):
    if forma == "cuadro":
        o.extrusion(rect_redondo(.058, .026, .004, 4), .066, "vidrio_color", col, bisel=.003, fondo=True)
        with o.en(0, 0, .007):
            o.extrusion(rect_redondo(.049, .017, .002, 3), .050, "liquido", liq, bisel=.0006, fondo=True)
        with o.en(0, -.0133, .034, rx=90):
            o.lamina(.034, .036, IMP, None, ATLAS.uv(cel))
        zc = .066
    elif forma == "gota":
        o.revolucion([(0, 0), (.016, 0), (.026, .008), (.029, .022), (.024, .040), (.012, .054), (.0075, .062)], "vidrio_color", 28, col, sy=.72); o.revolucion([(0, .005), (.015, .005), (.023, .012), (.0245, .022), (.020, .035), (0, .035)], "liquido", 22, liq, sy=.70)
        en_faja(o, .0296, .014, .030, cel, -125, -55, 10, .72); zc = .062
    else:
        o.revolucion([(.021, 0), (.021, .060)], "vidrio_color", 8, col, suave=10); o.revolucion([(0, 0), (.021, 0)], "vidrio_color", 8, col); o.revolucion([(.021, .060), (.010, .066)], "vidrio_color", 8, col, suave=10); o.revolucion([(0, .005), (.017, .005), (.017, .046), (0, .046)], "liquido", 8, liq, suave=10)
        with o.en(0, -.0197, .030, rx=90, rz=0):
            o.lamina(.0155, .028, IMP, None, ATLAS.uv(cel))
        zc = .066
    with o.en(0, 0, zc):
        o.cilindro(.0080, .004, "metal", 16, tap, bisel=.0008); o.cilindro(.0045, .012, "metal", 12, tap, bisel=.001)
        with parte(o, "tapon", (0, 0, 0), corre=(.040, 0, -zc + .001)):
            with o.en(0, 0, .0042):
                if forma == "gota":
                    o.revolucion([(.0085, 0), (.0105, .003), (.0120, .012), (.0085, .022), (0, .026)], "brillo", 18, "#e9ded0")
                else:
                    o.extrusion(rect_redondo(.020, .020, .003, 3) if forma == "cuadro" else circulo(.0115, 8), .020, "metal" if forma == "cuadro" else "madera_obj", tap if forma == "cuadro" else NOGAL, bisel=.0022, fondo=True)


_PERF = {"azahar": ("el perfume «Azahar de noche»", ("cuadro", "#efe6d0", "#e8c98a", M_ORO, "pf_azahar")), "marea": ("el perfume «Marea alta»", ("gota", "#cfe0e4", "#7fb7c4", M_PLATA, "pf_marea")), "cedro": ("la colonia «Cedro y sal»", ("oct", "#cdbb98", "#9a6a34", M_BRONCE, "pf_cedro"))}
for _k, _t, _s in (("azahar", "AZAHAR", "de noche"), ("marea", "MAREA", "alta"), ("cedro", "CEDRO", "y sal")):
    celda(f"pf_{_k}", 110, 126, etiqueta(_t, _s, "#f7f0e0", "#3a2a20", t=0.13))


@pieza("perfume", "", "Hecho en la isla, en lotes de treinta y tres. Una gota y se queda en la memoria de los demás.", "tocador", _PERF, gracia="rocia", sale=(0, -0.004, 0.080), sonido="rocio", mano="pie", acostada=True)
def perfume(o, d):
    _perfume(o, *d)


@pieza("labial", "", "Terso, sin prisa y a prueba de copas de vino.", "tocador", {"coral": ("el labial coral", "#d8483a"), "vino": ("el labial vino", "#7a1428"), "rosa": ("el labial rosa viejo", "#c06a6e")}, mano="pie", acostada=True, gracia="labial")
def labial(o, c):
    o.revolucion([(0, 0), (.0095, 0), (.0100, .0008), (.0100, .030), (.0085, .030)], "brillo", 20, "#1c1a1e"); o.revolucion([(.0101, .026), (.0103, .027), (.0101, .029)], "metal", 20, M_ORO); o.revolucion([(.0082, .030), (.0082, .042), (.0074, .042), (.0074, .038)], "metal", 18, M_ORO)
    with parte(o, "barra", (0, 0, 0), corre=(0, 0, .014), tarda=.35):
        n = 16
        o.rejilla(lambda u, v: (.0060 * math.cos(2 * PI * u) * min(1, 3 * (1 - v) + .55), .0060 * math.sin(2 * PI * u) * min(1, 3 * (1 - v) + .55), .034 + (.0060 if v < .2 else .0095 if v < .8 else .0110) * (v > 0) + (.0028 * math.sin(2 * PI * u) if v > .4 else 0)), n, 5, "satinado", c, voltea=False)
        o.malla([(0, 0, .0455)] + [(.0033 * math.cos(2 * PI * i / n), .0033 * math.sin(2 * PI * i / n), .0450 + .0028 * math.sin(2 * PI * i / n)) for i in range(n)], [(0, i + 1, (i + 1) % n + 1) for i in range(n)], "satinado", c)
    with parte(o, "tapa", (0, 0, 0), corre=(.030, 0, -.030)):
        o.revolucion([(.0090, .0305), (.0100, .0305), (.0100, .066), (.0092, .0672), (0, .0672)], "brillo", 20, "#1c1a1e"); o.revolucion([(.0101, .0310), (.0103, .032), (.0101, .033)], "metal", 20, M_ORO)


@pieza("polvera", "la polvera de nácar", "Hace clic al cerrar, y ese clic ya vale la visita.", "tocador", sonido="clic")
def polvera(o):
    o.revolucion([(0, 0), (.030, 0), (.0345, .0020), (.0352, .0055), (.0345, .0068), (.0325, .0068), (.0320, .0052), (0, .0052)], "metal", 32, M_ORO); o.revolucion([(.0300, .0053), (.0290, .0064), (.012, .0060), (0, .0062)], "mate", 28, "#e2b594")
    with o.en(.008, -.006, .0062):
        o.revolucion([(.0185, 0), (.0192, .0020), (.0170, .0036), (0, .0040)], "terciopelo", 22, "#f3e6da")
    with parte(o, "tapa", (0, .0345, .0072), (1, 0, 0), -112):
        o.revolucion([(.0350, .0072), (.0352, .0095), (.0320, .0112)], "metal", 32, M_ORO); o.revolucion([(.0320, .0112), (.020, .0124), (0, .0128)], "brillo", 30, "#e9e2dc"); o.revolucion([(0, .0088), (.0325, .0086)], "espejo", 28); o.revolucion([(.0325, .0086), (.0350, .0072)], "metal", 30, M_ORO)
        with o.en(0, 0, .0126):
            for i in range(8):
                a = i * PI / 4; o.malla([(0, 0, .0004), (.0052 * math.cos(a - .3), .0052 * math.sin(a - .3), .0003), (.0135 * math.cos(a), .0135 * math.sin(a), -.0002), (.0052 * math.cos(a + .3), .0052 * math.sin(a + .3), .0003)], [(0, 1, 2), (0, 2, 3)], "metal", M_ORO)


@pieza("navaja_afeitar", "la navaja de barbero", "Cerrada y con su seguro: aquí es puro recuerdo de barbería, con cachas de cuerno.", "baño")
def navaja_afeitar(o):
    def cacha(z):
        P = curva([(-.074, 0), (-.060, -.0085), (-.010, -.0078), (.045, -.0098), (.074, -.0060), (.078, .001), (.070, .0068), (.030, .0058), (-.020, .0078), (-.062, .0078)], 3, cerrada=True)
        with o.en(0, 0, z):
            o.extrusion(P, .0022, "brillo", "#c9a878", bisel=.0007, fondo=True)
    cacha(0); cacha(.0066); losa(o, -.050, .066, -.0045, .0095, .0024, .0064, "metal", M_PLATA, r=.0014)
    o.tubo([(-.066, 0, .0044), (-.082, .001, .0044), (-.092, .005, .0044), (-.098, .012, .0044)], [.0030, .0024, .0020, .0014], "metal", 6, M_PLATA)
    for x in (-.064, 0.0, .068):
        with o.en(x, 0, -.0004):
            o.cilindro(.0022, .0098, "metal", 10, M_ORO, bisel=.0005)


@pieza("brocha_afeitar", "la brocha de afeitar", "Hace una espuma que parece ola chiquita.", "baño", mano="pie")
def brocha_afeitar(o):
    o.revolucion([(0, 0), (.0150, 0), (.0165, .003), (.0150, .014), (.0098, .024), (.0105, .034), (.0130, .042), (.0128, .046)], "brillo", 22, "#1e2a2c"); o.revolucion([(.0131, .044), (.0134, .046), (.0131, .049)], "metal", 22, M_ORO)
    o.revolucion([(.0112, .047), (.0125, .056), (.0168, .074), (.0165, .084), (.0110, .092), (0, .0945)], "terciopelo", 24, ["#4a3a2c", "#6a5644", "#b9a68c", "#e9dfcc", "#f4ecdc", "#f8f2e6"])


@pieza("jabon_afeitar", "el tazón de jabón para afeitar", "Sándalo en tazón de olivo. Dura un verano de los largos.", "baño")
def jabon_afeitar(o):
    o.revolucion([(0, 0), (.032, 0), (.0385, .006), (.0400, .018), (.0395, .024), (.0370, .024), (.0365, .018), (0, .017)], "madera_obj", 30, OLIVO); o.revolucion([(.0362, .0175), (.0340, .0215), (.016, .0225), (0, .0225)], "cera", 26, "#efe6cc")
    with o.en(0, 0, .0226):
        o.tubo([(x, y, 0) for x, y in arco(.013, 0, 360, 26)[:-1]], .0007, "cera", 4, "#d8caa4", cerrado=True); o.malla([(-.007, -.003, .0004), (.007, -.003, .0004), (.0018, .007, .0004), (-.0018, .007, .0004)], [(0, 1, 2), (0, 2, 3)], "cera", "#d8caa4")


@pieza("cepillos_dientes", "los cepillos de dientes en su estuche", "Bambú y cerda suave, uno azul y uno coral. Nadie pelea por el suyo.", "baño")
def cepillos_dientes(o):
    z = estuche(o, .198, .052, .022, "madera_obj", "#caa36a", "#f2ead8", tapa=.35, ang=112, r=.005)
    for s, c in ((-1, "#2f8fa3"), (1, "#e0705a")):
        with o.en(0, s * .0095, z + .0004):
            P = curva([(-.088, -.0045), (-.088, .0045), (-.030, .0050), (.030, .0030), (.056, .0038), (.082, .0052), (.086, 0), (.082, -.0052), (.056, -.0038), (.030, -.0030), (-.030, -.0050)], 2, cerrada=True); o.extrusion(P, .0045, "madera_obj", "#d8b071", bisel=.0012, fondo=True)
            losa(o, -.030, -.024, -.0053, .0053, .0002, .0048, "satinado", c)
            for i in range(6):
                losa(o, .061 + i * .0036, .0637 + i * .0036, -.0036, .0036, .0045, .0125, "mate", ("#f6f2e8", c)[i in (2, 3)], r=.0006)


@pieza("algodon_frasco", "el frasco de algodones", "Motas de algodón en cristal soplado, con tapa que canta.", "baño", mano="pie", sonido="cristal")
def algodon_frasco(o):
    o.revolucion([(0, 0), (.034, 0), (.036, .002), (.036, .046), (.034, .048), (.0335, .046), (.0335, .004), (0, .003)], "cristal", 28)
    for i in range(17):
        a = i * 2.4; r = .021 if i % 5 else .004; k = i // 7
        with o.en(r * math.cos(a), r * math.sin(a), .004 + k * .013):
            o.esfera(.0088, "rizo", 9, 6, "#fbf8f0")
    with parte(o, "tapa", (0, 0, 0), corre=(.075, 0, -.047)):
        o.revolucion([(.0365, .047), (.0372, .048), (.0372, .051), (.026, .055), (.008, .057)], "metal", 28, M_ORO)
        with o.en(0, 0, .0565):
            o.esfera(.0060, "metal", 14, 8, M_ORO)


@pieza("vela_bano", "la vela de tina", "Higuera y sal. Se prende sola cuando alguien la mira con ganas de quedarse.", "baño", mano="pie", gracia="prende", sonido="cerillo")
def vela_bano(o):
    o.revolucion([(0, 0), (.029, 0), (.031, .002), (.0315, .044), (.0300, .044), (.0295, .038)], "loza", 28, "#23474c"); o.revolucion([(.0297, .037), (0, .0362)], "cera", 26, "#f3e8d2"); o.tubo([(0, 0, .036), (.0006, 0, .043)], .0008, "mate", 5, "#2a1c12")
    en_faja(o, .0316, .010, .034, "et_vela", -122, -58, 10)
    with parte(o, "foco", (0, 0, .044)):
        with o.en(.0006, 0, .0425):
            o.revolucion([(0, 0), (.0022, .0030), (.0026, .0060), (.0014, .0110), (0, .0165)], "luz_pantalla", 10, ["#3a2a10", "#ffb24a", "#ffd27a", "#ffe9b0", "#fff3d0"])


celda("et_vela", 120, 88, etiqueta("HIGUERA Y SAL", "", "#f3ecdc", "#23474c", sello=True, t=.12))
celda("et_sales", 130, 130, etiqueta("SALES|DE BAÑO", "lavanda del volcán", "#f3ecdc", "#4a3a5a", t=.13))


@pieza("sales_frasco", "el frasco de sales de baño", "Tres cucharadas, agua tibia y la puerta cerrada.", "baño", mano="pie", acostada=True)
def sales_frasco(o):
    o.revolucion([(0, 0), (.026, 0), (.0275, .002), (.0275, .066), (.0235, .072), (.0235, .076)], "cristal", 26)
    o.revolucion([(0, .003), (.0255, .003), (.0262, .005), (.0262, .056), (.012, .058), (0, .0575)], "piedra_obj", 24, ["#cfc2dd", "#cfc2dd", "#cfc2dd", "#e6dcea", "#efe8f0", "#efe8f0"]); en_faja(o, .0276, .014, .052, "et_sales", -140, -40, 12)
    o.revolucion([(.0225, .074), (.0245, .075), (.0245, .086), (.0232, .088), (0, .088)], "mate", 24, "#b9864e")
    with o.en(0, 0, .0700):
        o.tubo([(.0246 * math.cos(a), .0246 * math.sin(a), 0) for a in [2 * PI * i / 26 for i in range(26)]], .0010, "textil", 5, "#d9c39a", cerrado=True)


@pieza("jabon_envuelto", "", "Aceite de coco y envoltura doblada a mano, como regalo.", "baño", {"coco": ("el jabón de coco", ("#efe4cf", "jb_coco")), "limon": ("el jabón de limón real", ("#dfe3b4", "jb_limon")), "carbon": ("el jabón de carbón de palma", ("#4a4c4e", "jb_carbon"))})
def jabon_envuelto(o, d):
    c, k = d
    o.mullido(.078, .054, .024, "papel", c, r=.0055, n=(3, 3, 1), infla=.0012, fondo=True)
    o.rejilla(lambda u, v: ((v - .5) * .044, .0282 * max(-1, min(1, 1.3 * math.cos(2 * PI * u))), .0120 + .0129 * max(-1, min(1, 1.3 * math.sin(2 * PI * u)))), 28, 1, "papel", "#f8f2e4")
    with o.en(0, 0, .0262):
        o.lamina(.043, .046, IMP, None, ATLAS.uv(k))
    for s in (-1, 1):
        for q in (-1, 1):
            o.malla([(s * .0394, q * .025, .003), (s * .0394, q * .025, .021), (s * .0397, 0, .012)], [(0, 1, 2)], "papel", mezcla(c, "#ffffff", .25))


for _k, _t, _s, _c in (("coco", "COCO", "de la playa larga", "#5a3a22"), ("limon", "LIMÓN REAL", "y hojas de naranjo", "#5a6a1c"), ("carbon", "CARBÓN", "de palma y menta", "#26282a")):
    celda(f"jb_{_k}", 124, 132, etiqueta(_t, _s, "#f8f2e4", _c, t=.13))


@pieza("costurero", "el costurero de viaje", "Ocho hilos, cuatro botones y una aguja ya enhebrada. Eso sí es servicio.", "baño")
def costurero(o):
    z = estuche(o, .100, .070, .020, "textil", "#2f5a5e", "#f1e8d8", tapa=.35, ang=118, forro_mat="textil")
    for i, c in enumerate(("#f4f0e6", "#c9b38e", "#8a6a48", "#26282c", "#1f3a5a", "#7a1f2a", "#2f6a4a", "#d98a4a")):
        with o.en(-.0385 + i * .0084, .017, z + .0034, rx=90):
            with o.en(0, 0, -.006):
                o.revolucion([(.0034, 0), (.0038, .0010), (.0038, .0110), (.0034, .012)], "seda", 10, c); o.cilindro(.0039, .0008, "madera_obj", 10, HAYA, fondo=True)
                with o.en(0, 0, .0116):
                    o.cilindro(.0039, .0008, "madera_obj", 10, HAYA)
    for i, c in enumerate(("#efe9da", "#efe9da", "#3a2418", "#c9a24a")):
        with o.en(-.034 + i * .0125, -.004, z):
            o.revolucion([(.0048, 0), (.0050, .0010), (.0042, .0018), (.0036, .0014), (0, .0014)], "brillo", 14, c)
            for a in range(4):
                with o.en(.0012 * math.cos(a * PI / 2 + .8), .0012 * math.sin(a * PI / 2 + .8), .00145):
                    o.lamina(.0007, .0007, "mate", "#1c1410")
    with o.en(.026, -.006, z + .0008, rz=68):
        o.tubo([(-.016, 0, 0), (.016, 0, 0), (.021, 0, 0)], [.00045, .0004, .0001], "metal", 5, M_PLATA); o.tubo(curva([(-.015, 0, .0002), (-.020, .006, .0002), (-.012, .012, .0002), (-.002, .010, .0002), (.004, .015, .0002)], 4), .0003, "seda", 4, "#7a1f2a")
    with o.en(-.012, -.022, z):
        o.mullido(.030, .011, .006, "terciopelo", "#c0483a", r=.0026, n=(2, 1, 1))
        for i in range(5):
            o.tubo([(-.010 + i * .005, .0, .005), (-.0098 + i * .005, .002, .0125)], .00028, "metal", 4, M_PLATA)
            with o.en(-.0098 + i * .005, .002, .0123):
                o.esfera(.0011, "brillo", 6, 4, ("#f2c230", "#e8604a", "#2f8fa3", "#f4f0e6", "#7a3a7a")[i])


@pieza("ligas_seda", "las ligas de seda", "Tres para el pelo: champaña, ostión y noche. No dejan marca ni en la memoria.", "tocador")
def ligas_seda(o):
    for i, (x, y, c) in enumerate(((-.030, .010, "#d9bd94"), (.026, .016, "#d9d4c8"), (.002, -.022, "#243352"))):
        with o.en(x, y, .0085 + .0022 * i, rz=i * 40):
            def f(u, v):
                a, b = 2 * PI * u, 2 * PI * v; p = .0076 * (1 + .20 * math.sin(a * 13 + 2 * math.sin(b)) + .08 * math.sin(a * 7)); R = .0215 + p * math.cos(b); return (R * math.cos(a), R * math.sin(a), p * math.sin(b) * .95)
            o.rejilla(f, 60, 6, "seda", c, voltea=False)


@pieza("manicure", "el estuche de manicure", "Cinco piezas de acero y un pulidor. Las manos también vacacionan.", "tocador")
def manicure(o):
    z = estuche(o, .112, .074, .019, "cuero", "#7a2f3a", "#efe0d2", tapa=.38, ang=118)
    for i, (x, L) in enumerate(((-.043, .054), (-.030, .050), (-.017, .052))):
        with o.en(x, 0, z + .0012):
            o.tubo([(0, -L / 2, 0), (0, L / 2 - .014, 0), (0, L / 2, 0)], [.0021, .0016, (.0006, .0024, .0010)[i]], "metal", 7, M_PLATA, aplasta=1 if i == 0 else .9); losa(o, -.0022, .0022, -L / 2 - .001, -L / 2 + .016, -.0018, .0020, "metal", M_ORO, r=.0008)
    with o.en(.006, .004, z + .0014):
        for s in (-1, 1):
            o.tubo(curva([(s * .0065, -.026, 0), (s * .0050, -.012, 0), (-s * .0008, .006, .0004), (-s * .0014, .022, .0004)], 3), .0014, "metal", 6, M_PLATA); o.tubo([(s * .0068 + .0048 * math.cos(a), -.0270 + .0062 * math.sin(a), 0) for a in [2 * PI * k / 14 for k in range(14)]], .0010, "metal", 5, M_ORO, cerrado=True)
    with o.en(.026, .002, z):
        losa(o, -.0048, .0048, -.022, .022, 0, .0040, "metal", M_PLATA, r=.0014)
        with o.en(0, -.002, .0042, rx=6):
            losa(o, -.0040, .0040, -.020, .016, 0, .0018, "metal", M_ORO, r=.0008)
    losa(o, .037, .047, -.027, .027, z, z + .0044, "mate", "#e9c9b8", r=.0016)


@pieza("rodillo_jade", "el rodillo de jade", "Frío como la poza a las seis de la mañana. De la barbilla hacia arriba, sin apuro.", "tocador", gracia="rueda")
def rodillo_jade(o):
    J = "#7fae94"
    with o.en(0, .038, .0085, rx=90):
        o.revolucion([(.0040, .024), (.0062, .028), (.0076, .058), (.0070, .090), (.0040, .096), (0, .0965)], "brillo", 16, J); o.revolucion([(.0036, .018), (.0046, .019), (.0046, .025)], "metal", 14, M_ORO)
    for s in (-1, 1):
        o.tubo(curva([(0, .020, .0085), (s * .012, .024, .0085), (s * .0270, .034, .0085), (s * .0272, .052, .0085), (s * .0225, .052, .0085)], 4), .0012, "metal", 6, M_ORO)
    with parte(o, "gira", (0, .052, .0085), (1, 0, 0)):
        with o.en(-.0215, .052, .0085, ry=90):
            o.revolucion([(0, 0), (.0060, .0010), (.0086, .010), (.0088, .0215), (.0086, .033), (.0060, .042), (0, .043)], "brillo", 20, ["#8fbda2", "#7fae94", "#6f9f86", "#95c2a8", "#74a48b", "#86b59b", "#7fae94"])


@pieza("lima_vidrio", "la lima de cristal", "Cristal templado en funda de terciopelo. Suena a grillo educado.", "tocador")
def lima_vidrio(o):
    losa(o, -.007, .007, -.072, .030, .0012, .0042, "vidrio_color", "#a8d0d4", r=.0012); losa(o, -.0066, .0066, .012, .072, .0008, .0046, "vidrio_color", "#e9c0b8", r=.0014)
    with parte(o, "funda", (0, 0, 0), corre=(0, -.050, 0)):
        o.mullido(.022, .098, .0066, "terciopelo", "#5a2a4a", r=.0028, n=(2, 4, 1), infla=.0004)
        with o.en(0, .046, 0):
            losa(o, -.0113, .0113, -.002, .002, -.0001, .0070, "metal", M_ORO, r=.0008)


@pieza("diadema", "la diadema de terciopelo", "Con un nudito. Convierte cualquier peinado en intención.", "tocador")
def diadema(o):
    P = [(.064 * math.sin(a), .060 * math.cos(a) - .010, .013) for a in [math.radians(-118 + 236 * i / 40) for i in range(41)]]; n = len(P)
    o.tubo(P, [.0052 + .0075 * math.sin(PI * i / (n - 1)) ** 1.5 for i in range(n)], "terciopelo", 9, "#7a2436", aplasta=.55)
    with o.en(0, .050, .0005):
        o.mullido(.021, .017, .0265, "terciopelo", "#8a2c40", r=.007, n=(3, 3, 3), infla=.0016)


celda("et_aceitec", 120, 150, etiqueta("ACEITE|DE CUERPO", "coco y vainilla", "#f6eedc", "#5a3a1c", t=.13))


@pieza("aceite_cuerpo", "el aceite de cuerpo", "Coco prensado en frío y vaina de vainilla entera. Huele a domingo.", "baño", mano="pie", acostada=True)
def aceite_cuerpo(o):
    frasco(o, .0195, .108, "#e6e2cc", "#d9a93a", hombro=.8, cuello=.42, nivel=.92, seg=22); en_faja(o, .0195, .022, .068, "et_aceitec", -160, -20, 12); o.tubo([(-.006, .003, .006), (.004, .005, .045), (.002, -.002, .076)], .0014, "mate", 5, "#2e1a10")
    with o.en(0, 0, .106):
        o.revolucion([(.0092, 0), (.0105, .002), (.0105, .012), (.0080, .015), (0, .016)], "mate", 16, "#b9864e")


@pieza("mascarilla", "la mascarilla de barro volcánico", "Diez minutos con cara de estatua y sales diez años más descansado.", "baño")
def mascarilla(o):
    o.revolucion([(0, 0), (.0310, 0), (.0330, .002), (.0335, .022), (.0318, .022), (.0312, .016)], "loza", 28, "#3f4a48"); o.revolucion([(.0314, .0165), (.022, .0185), (.012, .0170), (.005, .0192), (0, .0200)], "comida_brillo", 26, "#6a625a")
    with parte(o, "tapa", (0, 0, 0), corre=(.058, .010, -.0215)):
        with o.en(0, 0, .0222):
            o.revolucion([(0, 0), (.0338, 0), (.0342, .0008), (.0342, .0080), (.0325, .0098), (0, .0098)], "madera_obj", 28, NOGAL)
            with o.en(0, 0, .0099):
                o.extrusion(circulo(.0235, 26), .0002, IMP, None, uv=ATLAS.uv("et_barro"))


celda("et_barro", 150, 150, etiqueta("BARRO", "del volcán dormido", "#3f4a48", "#efe2c4", "#d9b36a", marco=False, t=.14))


@pieza("secadora_viaje", "la secadora de pelo", "Muda y rapidísima, con cable forrado. El único huracán permitido en la isla.", "baño", sonido="viento")
def secadora_viaje(o):
    C, D = "#e9dfcd", "#2a2a2c"
    with o.en(-.034, .034, .0290, ry=90):
        o.revolucion([(.0150, -.004), (.0270, -.002), (.0285, .006), (.0285, .060), (.0265, .074), (.0225, .080)], "satinado", 26, C); o.revolucion([(.0228, .078), (.0205, .100), (.0190, .108), (.0172, .108), (.0172, .100)], "satinado", 22, D); o.revolucion([(0, -.0045), (.0262, -.0035)][::-1], "metal", 26, M_ORO); o.revolucion([(.0288, .054), (.0291, .0555), (.0288, .057)], "metal", 26, M_ORO)
        for r in (.007, .013, .019):
            o.revolucion([(r + .0010, -.0040), (r, -.0062), (r - .0010, -.0040)][::-1], "mate", 22, D)
    o.tubo([(-.004, .022, .029), (-.004, .000, .028), (-.006, -.040, .024), (-.007, -.076, .021)], [.0150, .0142, .0130, .0126], "satinado", 14, C, aplasta=.86); o.tubo([(-.007, -.074, .0210), (-.0072, -.081, .0208)], [.0130, .0118], "metal", 14, M_ORO)
    P = curva([(-.007, -.080, .020), (-.004, -.092, .010), (.020, -.092, .0035), (.052, -.074, .0035), (.060, -.040, .0035), (.040, -.018, .0035), (.022, -.036, .0060), (.034, -.062, .0060), (.056, -.058, .0070), (.070, -.030, .0035)], 5); o.tubo(P, .0025, "textil", 6, "#c9a878")


@pieza("rizadora", "la tenaza para rizos", "Para rizos de ola mediana. El calor se queda en su funda.", "tocador")
def rizadora(o):
    with o.en(-.105, 0, .0135, ry=90):
        o.revolucion([(0, 0), (.0050, .001), (.0105, .006), (.0112, .050), (.0100, .092)], "satinado", 18, "#1f2022"); o.revolucion([(.0112, .090), (.0118, .093), (.0112, .097)], "metal", 18, M_ROSA); o.revolucion([(.0098, .096), (.0098, .190)], "metal", 20, M_ROSA); o.revolucion([(.0070, .190), (.0076, .194), (.0066, .204), (0, .206)], "satinado", 16, "#1f2022")
    o.rejilla(lambda u, v: (-.010 + .094 * v, .0108 * math.cos(math.radians(35 + 110 * u)), .0135 + .0108 * math.sin(math.radians(35 + 110 * u))), 7, 1, "metal", M_ROSA, voltea=True); o.tubo([(-.012, 0, .024), (-.022, 0, .029), (-.036, 0, .030)], [.0022, .0030, .0034], "satinado", 7, "#1f2022")


@pieza("esponja_luffa", "la esponja de mar", "La trajo la marea. Con tres gotas de jabón hace una nube entera.", "baño")
def esponja_luffa(o):
    def f(P):
        P = P.copy(); q = P * 100; k = 1 + .07 * np.sin(q[:, 0] * 1.1 + 1) * np.cos(q[:, 1] * 1.3) + .03 * np.sin(q[:, 2] * 2.1 + q[:, 0] * 2.2); P[:, :2] *= k[:, None]; P[:, 2] = np.maximum(0, P[:, 2] * k); return P
    o.mullido(.092, .072, .046, "piedra_obj", "#e2b868", r=.022, n=(12, 10, 6), infla=.006, forma=f)


@pieza("banda_toallitas", "las toallitas enrolladas", "Algodón peinado, calientitas de tan suaves. Se gastan de una en una.", "baño")
def banda_toallitas(o):
    for i, (x, z, c) in enumerate(((-.036, 0, "#f6f1e6"), (0, 0, "#e3d3b8"), (.036, 0, "#f6f1e6"))):
        with o.en(x, 0, .0165, rx=90):
            with o.en(0, 0, -.055):
                esp = [(.0165 * (1 - .82 * t) * math.cos(t * 6 * PI), .0165 * (1 - .82 * t) * math.sin(t * 6 * PI)) for t in [k / 30 for k in range(31)]]
                o.revolucion([(.0125, 0), (.0160, .0018), (.0166, .006), (.0166, .104), (.0160, .108), (.0125, .110)], "rizo", 20, c)
                for zz, s in ((.0006, -1), (.1094, 1)):
                    o.revolucion([(.0135, zz), (0, zz)] if s > 0 else [(0, zz), (.0135, zz)], "rizo", 16, mezcla(c, "#8a7a60", .25)); o.tubo([(a * .92, b * .92, zz + s * .0010) for a, b in esp], .0014, "rizo", 4, c)
    losa(o, -.0535, .0535, -.008, .008, .0330, .0336, "seda", "#b99a5e")
    for s in (-1, 1):
        o.rejilla(lambda u, v: (s * (.036 + .0172 * math.sin(PI * u)), (v - .5) * .016, .0165 + .0172 * math.cos(PI * u)), 10, 1, "seda", "#b99a5e")


@pieza("esmaltes", "los tres esmaltes", "Coral vivo, arena rosa y rojo de fiesta. Secan en lo que dura una ola.", "tocador")
def esmaltes(o):
    for i, c in enumerate(("#e2553f", "#dcae9c", "#8f1226")):
        with o.en(-.030 + i * .030, .012, .0098, rx=90):
            o.extrusion(rect_redondo(.0215, .0185, .0045, 3), .026, "vidrio_color", mezcla(c, "#ffffff", .15), bisel=.003, fondo=True)
            with o.en(0, 0, .002):
                o.extrusion(rect_redondo(.0180, .0150, .0035, 2), .020, "liquido", c, bisel=.001, fondo=True)
            with o.en(0, 0, .026):
                o.revolucion([(.0060, 0), (.0068, .002), (.0052, .030), (.0040, .032), (0, .0325)], "brillo", 14, "#f0e7d8"); o.revolucion([(.0069, .0015), (.0072, .003), (.0068, .0045)], "metal", 14, M_ORO)


@pieza("joyero_viaje", "el joyero de viaje", "Dos anillos, unos aretes y un compartimiento para lo que se encuentre en la playa.", "tocador")
def joyero_viaje(o):
    z = estuche(o, .096, .096, .042, "cuero", "#c9b0a0", "#f3e6da", tapa=.40, ang=108, r=.010)
    for i in range(4):
        with o.en(-.0165, .034 - i * .0110, z):
            o.mullido(.050, .0104, .0092, "terciopelo", "#ead6c8", r=.0044, n=(3, 1, 1))
    for x, i, g, c in ((-.028, 0, "#2f8a6a", M_ORO), (-.006, 1, "#e9eef2", M_PLATA)):
        with o.en(x, .0285 - i * .0110, z + .0092, rx=90):
            o.tubo([(.0085 * math.cos(a), .0085 * math.sin(a), 0) for a in [2 * PI * k / 22 for k in range(22)]], .0010, "metal", 6, c, cerrado=True)
            with o.en(0, .0093, 0, rx=-90):
                o.revolucion([(.0012, -.0012), (.0036, .0014), (.0024, .0028), (0, .0028)], "brillo", 8, g, suave=10)
    for s in (-1, 1):
        with o.en(.028, .018 + s * .011, z + .0028):
            o.esfera(.0042, "brillo", 14, 8, "#f6efe6")
            with o.en(0, 0, .0080):
                o.cilindro(.0014, .0008, "metal", 8, M_ORO)
    losa(o, .0125, .0140, -.044, .044, z, z + .010, "terciopelo", "#e2ccbc"); losa(o, -.044, .0125, -.0150, -.0136, z, z + .010, "terciopelo", "#e2ccbc")
    with o.en(-.016, -.030, z + .0005, rz=30):
        o.rejilla(lambda u, v: (.013 * v * math.cos(math.radians(20 + 140 * u)), .013 * v * math.sin(math.radians(20 + 140 * u)) - .006, .0050 * math.sin(PI * min(1, v * .9 + .05)) + .0006 * math.cos(u * 44)), 24, 5, "brillo", "#efc9b0", voltea=False)
