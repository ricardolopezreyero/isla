# RLR · Isla La Encantada — Ricardo López Reyero
# Familia CAJÓN · la cocina ordenada: cubertería por tipo, cuchillos en su cuna, especias, utensilios. Se genera con ../fabrica_objetos.py --familia cajon
import math

from .cajon import *  # noqa: F401,F403  (el atlas, los colores y las formas de la familia)

_RLR = "Ricardo López Reyero"


def _mango(o, y0, L, w, m, col=None, z=0.0):
    """Mango de cubierto: angosto en el cuello y con cola de paleta."""
    P = curva([(-w * .22, y0), (-w * .24, y0 - L * .35), (-w * .46, y0 - L * .80), (-w * .40, y0 - L * .97), (0, y0 - L), (w * .40, y0 - L * .97), (w * .46, y0 - L * .80), (w * .24, y0 - L * .35), (w * .22, y0)], 2)
    with o.en(0, 0, z):
        o.extrusion(P, .0024, m, col, bisel=.0008, fondo=True)


def _cubierto(o, k, m, col):
    if k == "tenedor":
        _mango(o, -.010, .118, .016, m, col, .0010)
        o.rejilla(lambda u, v: ((u - .5) * (.007 + .017 * min(1, v * 2.0)), -.012 + .036 * v, .0022 + .0028 * math.sin(PI * v) * -1 + .0016 * v + .0012 * math.cos(PI * (u - .5) * 2) * -1), 6, 5, m, col)
        for i in range(4):
            x = -.0098 + i * .00653; o.tubo([(x, .022, .0024), (x * .97, .040, .0032), (x * .95, .058, .0062)], [.0019, .0016, .0008], m, 5, col, aplasta=1)
    elif k == "cuchara":
        _mango(o, -.008, .118, .016, m, col, .0010)
        o.rejilla(lambda u, v: (.0195 * v * math.cos(2 * PI * u), .022 + .032 * v * math.sin(2 * PI * u), .0010 + .0052 * v * v), 20, 4, m, col); o.rejilla(lambda u, v: (.0195 * v * math.cos(2 * PI * u), .022 + .032 * v * math.sin(2 * PI * u), .0002 + .0055 * v * v), 20, 3, m, col, voltea=True)
    elif k == "cuchillo":
        _mango(o, -.006, .104, .016, m, col, .0010); o.extrusion(curva([(-.0065, -.008), (.0060, -.008), (.0082, .040), (.0080, .080), (.0030, .1040), (-.0040, .1010), (-.0062, .060)], 2, cerrada=True), .0016, "metal", M_PLATA, bisel=.0005, fondo=True)
    else:
        _mango(o, -.004, .082, .012, m, col, .0008); o.rejilla(lambda u, v: (.0125 * v * math.cos(2 * PI * u), .014 + .0195 * v * math.sin(2 * PI * u), .0008 + .0040 * v * v), 16, 3, m, col); o.rejilla(lambda u, v: (.0125 * v * math.cos(2 * PI * u), .014 + .0195 * v * math.sin(2 * PI * u), .0001 + .0042 * v * v), 16, 2, m, col, voltea=True)


_CUB = {"tenedor": "los tenedores de mesa", "cuchara": "las cucharas soperas", "cuchillo": "los cuchillos de mesa", "cucharita": "las cucharitas de café"}


@pieza("cubiertos", "", "Seis de cada uno, alineados como para revista. Pesan lo que debe pesar un cubierto.", "cocina", {k: (n, k) for k, n in _CUB.items()}, sonido="copa_mesa")
def cubiertos(o, k):
    n = 6
    with o.ligero_en():
        for i in range(n):                                            # acostados uno sobre otro, corridos un poquito: así se ven los seis
            with o.en((i - (n - 1) / 2) * (.0085 if k != "cuchillo" else .0092), .0010 * math.sin(i * 2), i * .0011, ry=9 if k != "cuchillo" else 0):
                _cubierto(o, k, "metal", M_PLATA)


@pieza("cubiertos_laton", "los cubiertos de fiesta", "Baño de oro mate. Salen cuando hay algo que celebrar, o sea, seguido.", "cocina", sonido="copa_mesa")
def cubiertos_laton(o):
    losa(o, -.058, .058, -.135, .115, 0, .0016, "terciopelo", "#4d1220")
    for i, k in enumerate(("tenedor", "cuchillo", "cuchara", "cucharita")):
        with o.en(-.042 + i * .028, 0, .0018):
            _cubierto(o, k, "metal", M_ORO)
    losa(o, -.058, .058, -.075, -.063, .0050, .0058, "terciopelo", "#4d1220"); losa(o, -.058, .058, -.0705, -.0675, .0058, .0062, "metal", M_ORO)


def _cuchillo_cocina(o, L, h, col, punta=.35, alveolos=False):
    P = curva([(0, 0), (0, -h), (L * .55, -h * .98), (L * .92, -h * punta), (L, 0), (L * .5, .0010)], 4, cerrada=True); o.extrusion([(x, y) for x, y in P], .0020, "metal", M_PLATA, bisel=.0006, fondo=True)
    if alveolos:
        for i in range(8):
            with o.en(L * (.10 + .095 * i), -h * .55, .00202):
                o.extrusion(circulo(.0052, 10, 1.5), .0001, "metal", "#b9babb")
    losa(o, -.011, .001, -h * .62, .0015, -.0030, .0050, "metal", "#bfc0c0", r=.0014)
    P = curva([(-.011, .0030), (-.060, .0036), (-.108, .0052), (-.121, -.002), (-.119, -.021), (-.106, -.0205), (-.070, -.0150), (-.040, -.0185), (-.011, -.0150)], 3, cerrada=True)
    with o.en(0, 0, -.0062):
        o.extrusion(P, .0144, "madera_obj", col, bisel=.0032, fondo=True)
    for x in (-.028, -.062, -.098):
        with o.en(x, -.0075, .0081):
            o.cilindro(.0022, .0004, "metal", 10, M_ORO)


_CUCH = {"chef": ("el cuchillo del chef", (.200, .044, NOGAL, .35, False)), "santoku": ("el cuchillo santoku", (.165, .042, EBANO, .60, True)), "pan": ("el cuchillo del pan", (.215, .030, OLIVO, .70, False)), "mondador": ("el cuchillo mondador", (.090, .020, NOGAL, .40, False))}


@pieza("cuchillo_fino", "", "Acero al carbono con mango de madera noble. Se guarda acostado, con respeto y con el filo hacia el fondo.", "cocina", _CUCH, sonido="cuchillo")
def cuchillo(o, d):
    with o.en(-(d[0] - .120) / 2, .010, .0064):
        _cuchillo_cocina(o, *d)


@pieza("tijeras_cocina", "las tijeras de cocina", "Lo mismo cortan cebollín que el listón de un pastel.", "cocina", sonido="tijeras")
def tijeras_cocina(o):
    for s, z in ((1, .0030), (-1, .0056)):
        with parte(o, "hoja", (0, .004, z), (0, 0, 1), s * 15):
            with o.en(0, .004, z, rz=s * 3):
                P = [(x * s, -y) for x, y in ((-.0080, -.014), (.0066, -.014), (.0080, .004), (.0066, .050), (.0034, .084), (-.0010, .086), (-.0036, .050))]; o.extrusion(P if s < 0 else P[::-1], .0022, "metal", M_PLATA, bisel=.0005, fondo=True)
                o.tubo([(0, .010, .0010), (-s * .006, .028, .0012)], .0046, "metal", 7, M_PLATA)
                o.tubo([(-s * .019 + .0145 * math.cos(a), .060 + (.027 if s > 0 else .022) * math.sin(a), .0016) for a in [2 * PI * i / 26 for i in range(26)]], .0046, "satinado", 8, "#1f3a44", cerrado=True, aplasta=.9)
    with o.en(0, .004, .0070):
        o.cilindro(.0046, .0026, "metal", 14, M_ORO, bisel=.0008)


@pieza("sacacorchos_laton", "el sacacorchos de alas", "Sube los brazos, como quien celebra antes de tiempo.", "cocina", sonido="corcho")
def sacacorchos_laton(o):
    with o.en(0, -.030, .0125, rx=-90):
        o.revolucion([(.0110, 0), (.0125, .001), (.0125, .010), (.0108, .014), (.0108, .056), (.0090, .062), (.0045, .063)], "metal", 20, M_ORO); o.revolucion([(.0038, .060), (.0038, .080)], "metal", 10, M_PLATA); o.revolucion([(.0060, .079), (.0075, .081), (.0075, .084), (.0040, .087)], "metal", 14, M_ORO)
        o.tubo([(.0160 * math.cos(a), 0, .099 + .0130 * math.sin(a)) for a in [2 * PI * i / 24 for i in range(24)]], .0028, "metal", 7, M_ORO, cerrado=True); o.tubo([(.0034 * math.cos(i * .9), .0034 * math.sin(i * .9), -.034 + i * .0016) for i in range(24)], [.0002 + .0013 * min(1, i / 4) for i in range(24)], "metal", 6, M_PLATA)
    for s in (-1, 1):
        with parte(o, "brazo", (s * .0110, .018, .0125), (0, 0, 1), s * 95):
            o.tubo(curva([(s * .0105, .018, .0125), (s * .0170, .010, .0125), (s * .0195, -.012, .0125), (s * .0185, -.040, .0125)], 4), [.0040] * 5 + [.0034] * 5 + [.0044] * 3, "metal", 8, M_ORO, aplasta=.7)
            with o.en(s * .0110, .018, .0080):
                o.cilindro(.0062, .0090, "metal", 14, M_ORO, fondo=True, bisel=.001)


_ESP = (("CANELA", "#8a4a22"), ("CÚRCUMA", "#e0a020"), ("CHILE", "#a02a1c"), ("ORÉGANO", "#6a7a44"), ("PIMIENTA", "#3a302a"), ("SAL ROSA", "#e6b0a0"), ("CLAVO", "#4a2a1a"), ("ANÍS", "#a87a4a"), ("ACHIOTE", "#c2401c"), ("COMINO", "#a88850"), ("LAUREL", "#5a6a3c"), ("VAINILLA", "#2c1a12"))
for _n, _c in _ESP:
    celda(f"esp_{_n}", 92, 30, lambda d, w, h, n=_n: (d.rectangle([0, 0, w, h], fill="#f3ecdc"), centra(d, w / 2, h * .18, n, letra("serif_b", h * .52), "#3a2a1c", w * .012)))


@pieza("especias", "", "Tostadas y molidas en la isla. Se destapa una y toda la cocina voltea.", "cocina", {"calidas": ("las especias cálidas", 0), "hierbas": ("las especias del huerto", 6)})
def especias(o, k):
    w, d = .176, .120; losa(o, -w / 2, w / 2, -d / 2, d / 2, 0, .0060, "madera_obj", NOGAL, r=.0015)
    for i in range(6):
        n, c = _ESP[k + i]
        with o.en(-.058 + (i % 3) * .058, (.0285, -.0285)[i // 3], .0060):
            o.revolucion([(0, 0), (.0238, 0), (.0250, .001), (.0250, .022), (.0236, .022)], "metal", 22, M_PLATA); o.revolucion([(.0236, .0185), (.012, .0196), (0, .0190)], "piedra_obj", 18, c); o.revolucion([(.0238, .0222), (0, .0226)], "cristal", 20); o.revolucion([(.0252, .0196), (.0254, .0236), (.0226, .0240), (.0222, .0224)], "metal", 22, M_ORO)
            en_faja(o, .0250, .0045, .0170, f"esp_{n}", -128, -52, 8)
            with o.en(0, 0, .0229):
                o.lamina(.0300, .0098, IMP, None, ATLAS.uv(f"esp_{n}"))


@pieza("molino_pimienta", "el molino de pimienta", "Tres vueltas y listo. Cuatro si el que cocina está enamorado.", "cocina", mano="pie", acostada=True, gracia="muele")
def molino_pimienta(o):
    o.revolucion([(0, 0), (.0230, 0), (.0245, .002), (.0240, .012), (.0175, .028), (.0165, .052), (.0190, .070), (.0210, .078)], "madera_obj", 24, NOGAL)
    with parte(o, "gira", (0, 0, .078), (0, 0, 1)):
        o.revolucion([(.0212, .0785), (.0216, .080), (.0212, .0815)], "metal", 24, M_ORO); o.revolucion([(.0205, .082), (.0220, .092), (.0190, .108), (.0100, .116), (0, .117)], "madera_obj", 24, NOGAL); o.revolucion([(.0050, .1155), (.0066, .120), (.0058, .126), (0, .1275)], "metal", 14, M_ORO)


@pieza("rallador", "el rallador de cítricos", "Dientes finísimos. Le saca el perfume al limón y le deja lo amargo.", "cocina")
def rallador(o):
    o.rejilla(lambda u, v: ((u - .5) * .030, -.010 + .125 * v, .0030 + .0050 * math.sin(PI * u)), 8, 1, "metal", M_PLATA)
    for i in range(15):
        for j in range(4):
            x = -.0098 + j * .0065 + (.0032 if i % 2 else 0); u = x / .030 + .5; z = .0030 + .0050 * math.sin(PI * u)
            o.malla([(x - .0021, .000 + i * .0076, z), (x + .0021, .000 + i * .0076, z), (x, .0030 + i * .0076, z + .0015)], [(0, 1, 2)], "metal", "#8d8f92", 0)
    for s in (-1, 1):
        o.tubo([(s * .0150, -.012, .0030), (s * .0150, .116, .0030)], .0014, "metal", 5, M_PLATA)
    with o.en(0, -.010, .0075, rx=90):
        o.revolucion([(.0090, 0), (.0105, .004), (.0085, .030), (.0110, .080), (.0095, .100), (0, .103)], "madera_obj", 16, OLIVO, sy=.68)


@pieza("batidor_globo", "el batidor de globo", "Once alambres y mucho optimismo: con él las claras creen en el cielo.", "cocina")
def batidor_globo(o):
    with o.en(0, -.012, .0270, rx=-90):
        for i in range(9):
            a = i * PI / 9; o.tubo([(math.cos(a) * x, math.sin(a) * x, z) for x, z in curva([(-.0055, 0), (-.0150, .040), (-.0262, .085), (-.0180, .118), (0, .130), (.0180, .118), (.0262, .085), (.0150, .040), (.0055, 0)], 2)], .0009, "metal", 4, M_PLATA)
        o.revolucion([(.0085, -.010), (.0090, .002), (.0060, .006)], "metal", 14, M_ORO); o.revolucion([(0, -.112), (.0080, -.110), (.0105, -.090), (.0085, -.045), (.0088, -.010)], "madera_obj", 16, NOGAL)
    o.tubo([(.0055 * math.cos(a), -.129 + .0055 * math.sin(a), .0270) for a in [2 * PI * i / 14 for i in range(14)]], .0011, "metal", 5, M_ORO, cerrado=True)


@pieza("cucharas_madera", "las cucharas de olivo", "La plana, la honda y la que siempre desaparece.", "cocina")
def cucharas_madera(o):
    for i, (c, w, l, hoy) in enumerate(((OLIVO, .024, .034, 1), ("#8a5a30", .027, .038, 0), ("#c79a5c", .021, .030, 1))):
        with o.en(-.056 + i * .056, 0, 0, rz=(4, -2, -4)[i]):
            o.tubo([(0, -.140, .0070), (0, -.040, .0062), (0, .055, .0060)], [.0062, .0050, .0058], "madera_obj", 9, c, aplasta=1)
            o.rejilla(lambda u, v: (w * v * math.cos(2 * PI * u), .085 + l * v * math.sin(2 * PI * u), .0105 - (.0060 * (1 - v * v) if hoy else .0015 * (1 - v))), 22, 5, "madera_obj", c); o.rejilla(lambda u, v: (w * v * math.cos(2 * PI * u), .085 + l * v * math.sin(2 * PI * u), .0105 - .0100 * (1 - v ** 3)), 22, 4, "madera_obj", c, voltea=True)


@pieza("cucharas_medidoras", "las cucharas medidoras", "De una pizca a una cucharada. La pizca es la que hay que cuidar.", "cocina", sonido="llaves")
def cucharas_medidoras(o):
    for i in range(5):
        r = .0185 - i * .0026; a = -26 + i * 13
        with o.en(0, .055, .0012 + i * .0016, rz=a):
            with o.en(0, -.088 + i * .006, 0):
                o.revolucion([(0, 0), (r * .55, .0006), (r * .92, r * .28), (r, r * .52), (r * .94, r * .52), (r * .85, r * .28), (r * .50, .0018), (0, .0012)], "metal", 20, M_ROSA)
            L = -.088 + i * .006 + r * .9; losa(o, -.0032, .0032, L, .004, .0060, .0074, "metal", M_ROSA, r=.0005)
    o.tubo([(.0090 * math.cos(b), .0585 + .0090 * math.sin(b), .0090) for b in [2 * PI * i / 22 for i in range(22)]], .0010, "metal", 5, M_ORO, cerrado=True)


@pieza("rodillo", "el rodillo de mármol", "Frío y pesado: la masa se rinde sin discutir.", "cocina", gracia="rueda")
def rodillo(o):
    with parte(o, "gira", (0, 0, .0260), (1, 0, 0)):
        with o.en(-.090, 0, .0260, ry=90):
            o.revolucion([(0, 0), (.0235, 0), (.0260, .0025), (.0260, .1775), (.0235, .180), (0, .180)], "brillo", 28, lambda P: np.clip(np.outer(.90 + .05 * np.sin(P[:, 2] * 90 + 3 * np.arctan2(P[:, 1], P[:, 0])) - .16 * np.exp(-(np.sin(P[:, 2] * 38 + 2 * np.arctan2(P[:, 1], P[:, 0]) + 1) / .10) ** 2), [1, .985, .96]), 0, 1))
    for s in (-1, 1):
        with o.en(s * .090, 0, .0260, ry=90 * s):
            o.revolucion([(.0075, 0), (.0080, .004), (.0068, .012), (.0100, .032), (.0090, .046), (0, .049)], "madera_obj", 16, NOGAL)


@pieza("juego_quesos", "los cuchillos para queso", "Uno para el duro, uno para el suave y uno para el que se cree importante.", "cocina")
def juego_quesos(o):
    w, d = .150, .190; losa(o, -w / 2, w / 2, -d / 2, d / 2, 0, .0100, "madera_obj", OLIVO, r=.003)
    for i in range(3):
        x = -.046 + i * .046
        with o.en(x, 0, .0102):
            with o.en(0, -.012, .0055, rx=90):
                o.revolucion([(.0050, 0), (.0072, .006), (.0062, .030), (.0080, .062), (0, .068)], "madera_obj", 14, EBANO, sy=.72); o.revolucion([(.0054, -.004), (.0060, 0), (.0054, .003)], "metal", 14, M_ORO, sy=.8)
            P = ([(-.0040, -.010), (.0040, -.010), (.0165, .040), (.0140, .064), (-.0140, .064), (-.0165, .040)], [(-.0040, -.010), (.0040, -.010), (.0085, .050), (.0100, .074), (.0045, .066), (0, .058), (-.0060, .056), (-.0075, .040)], [(-.0040, -.010), (.0040, -.010), (.0110, .010), (.0095, .044), (0, .068), (-.0095, .044), (-.0110, .010)])[i]
            with o.en(0, 0, .0042):
                o.extrusion(P, .0016, "metal", M_PLATA, bisel=.0005, fondo=True)


@pieza("prensa_ajos", "el prensador de ajos", "Un apretón y la casa entera sabe qué hay de cenar.", "cocina")
def prensa_ajos(o):
    with parte(o, "brazo", (0, .062, .010), (1, 0, 0), -28):
        o.tubo([(0, .062, .0165), (0, .034, .0215), (0, -.030, .0200), (0, -.098, .0165)], [.0052, .0058, .0056, .0070], "metal", 10, M_PLATA, aplasta=.72)
        with o.en(0, .036, .0110):
            o.cilindro(.0092, .0090, "metal", 16, "#aeb0b2", fondo=True)
    o.tubo([(0, .062, .0085), (0, .050, .0070), (0, -.030, .0055), (0, -.098, .0072)], [.0052, .0050, .0052, .0070], "metal", 10, M_PLATA, aplasta=.72)
    with o.en(0, .036, 0):
        o.revolucion([(0, .0004), (.0125, .0004), (.0135, .0016), (.0135, .0155), (.0108, .0155), (.0108, .003), (0, .003)], "metal", 22, M_PLATA)
    with o.en(-.0085, .062, .0105, ry=90):
        o.cilindro(.0042, .017, "metal", 12, M_ORO, fondo=True, bisel=.001)


@pieza("pelador", "el pelador de rizos", "Hace listones de pepino, de coco y de casi cualquier pretexto.", "cocina")
def pelador(o):
    for s in (-1, 1):
        o.tubo(curva([(0, -.008, .0065), (s * .014, .004, .0065), (s * .0225, .022, .0065), (s * .0215, .040, .0065)], 4), .0026, "metal", 7, M_ORO)
    losa(o, -.0215, .0215, .0325, .0362, .0050, .0060, "metal", M_PLATA); losa(o, -.0215, .0215, .0385, .0420, .0062, .0072, "metal", M_PLATA)
    with o.en(0, -.006, .0075, rx=90):
        o.revolucion([(.0055, 0), (.0078, .008), (.0070, .036), (.0088, .074), (.0060, .086), (0, .088)], "madera_obj", 16, OLIVO, sy=.78)


@pieza("servilletas_lino", "", "Lino belga con deshilado. Aguantan mole, vino tinto y sobremesa larga.", "cocina", {"natural": ("las servilletas de lino natural", ("#ddcdae", M_ORO)), "indigo": ("las servilletas índigo", ("#2f466e", M_PLATA)), "terracota": ("las servilletas terracota", ("#b9603f", M_BRONCE))}, sonido="tela")
def servilletas_lino(o, d):
    c, m = d
    for i in range(4):
        with o.en(.0012 * math.sin(i * 2.4), .0012 * math.cos(i * 1.7), i * .0062, rz=.7 * math.sin(i * 3)):
            o.mullido(.120, .175, .0062, "textil", mezcla(c, "#ffffff", .05 * (i % 2)), r=.0028, n=(4, 5, 1), infla=0.0, arruga=.0006, semilla=i, fondo=i == 0)
    z = .0256
    for s in (-1, 1):
        for i in range(16):
            with o.en(s * .0535, -.078 + i * .0104, z):
                o.lamina(.0014, .0060, "textil", mezcla(c, "#ffffff", .55))
    losa(o, -.0615, .0615, -.011, .011, z - .0002, z + .0010, "cuero", "#6a3a1e", r=.0004)
    for s in (-1, 1):
        losa(o, *sorted((s * .0608, s * .0618)), -.011, .011, .0002, z + .0010, "cuero", "#6a3a1e")
    with o.en(0, 0, z + .0010):
        o.extrusion(circulo(.0060, 18), .0010, "metal", m, bisel=.0003)


@pieza("portavasos_piedra", "los portavasos de ónix", "Seis lajas con veta de mar. Ninguna mesa se ha vuelto a quejar.", "cocina")
def portavasos_piedra(o):
    for i in range(6):
        with o.en(.0010 * math.sin(i * 2), .0010 * math.cos(i * 3), i * .0074, rz=i * 23):
            o.revolucion([(0, 0), (.0430, 0), (.0450, .0010), (.0450, .0056), (.0435, .0068), (0, .0068)], "brillo", 44, lambda P, k=i: np.clip(np.outer(.66 + .10 * np.sin(P[:, 0] * 120 + P[:, 1] * 60 + k) + .22 * np.exp(-((np.sin(P[:, 0] * 46 + P[:, 1] * 80 + k)) / .22) ** 2), [.80, 1.02, .96]), 0, 1)); o.revolucion([(.0452, .0020), (.0454, .0033), (.0452, .0046)], "metal", 30, M_ORO)


@pieza("cerillos_largos", "los cerillos largos", "Para velas hondas y chimeneas tímidas. El tubo tiene el volcán, claro.", "cocina", mano="pie", acostada=True, gracia="prende", sonido="cerillo")
def cerillos_largos(o):
    o.revolucion([(0, 0), (.0200, 0), (.0205, .001), (.0205, .100), (.0190, .100), (.0190, .010)], "papel", 24, "#1f4a55"); en_faja(o, .0206, .030, .076, "et_cerillos", -135, -45, 10); o.revolucion([(.0207, .006), (.0207, .018)], "mate", 24, "#3a2a20")
    for i in range(16):
        a, r = i * 2.4, .0040 * math.sqrt(i); x, y = r * math.cos(a), r * math.sin(a); z = .116 + .003 * ((i * 7) % 5) / 5
        losa(o, x - .0011, x + .0011, y - .0011, y + .0011, .012, z, "madera_obj", "#e8cf9a")
        with o.en(x, y, z - .0014):
            o.esfera(.0019, "mate", 7, 5, "#b02a22", sz=1.3)
    with parte(o, "foco", (0, 0, .121)):
        with o.en(0, 0, .1205):
            o.revolucion([(0, 0), (.0024, .0034), (.0028, .0066), (.0015, .0120), (0, .0180)], "luz_pantalla", 10, ["#3a2a10", "#ffb24a", "#ffd27a", "#ffe9b0", "#fff3d0"])


celda("et_cerillos", 120, 122, etiqueta("CERILLOS", "de noche larga", "#1f4a55", "#f1e2b8", "#d9b36a", marco=True, t=.12))


@pieza("caja_te", "la caja de tés", "Ocho sobres: para dormir, para despertar, para perdonar…", "cocina")
def caja_te(o):
    z = estuche(o, .176, .096, .062, "madera_obj", EBANO, "#e6d6b6", tapa=.32, ang=108, r=.004, forro_mat="terciopelo")
    for i in range(8):
        x, y = -.0615 + (i % 4) * .0410, (.0205, -.0205)[i // 4]; c = ("#7a9a5a", "#c9773a", "#8a2a3a", "#e0b04a", "#3f6a7a", "#9a6aa0", "#2f5a3a", "#d98a7a")[i]
        for k in range(3):
            with o.en(x, y + .0110 - k * .0085, z - .006, rx=-12):
                losa(o, -.0175, .0175, -.0030, .0030, 0, .0260, "papel", c if k == 0 else mezcla(c, "#ffffff", .12 * k), r=.0008); losa(o, -.0175, .0175, -.0032, .0032, .0215, .0262, "papel", "#f3ead6", r=.0006)
    for x in (-.041, 0, .041):
        losa(o, x - .0008, x + .0008, -.043, .043, z - .006, z + .014, "madera_obj", EBANO)
    losa(o, -.084, .084, -.0008, .0008, z - .006, z + .014, "madera_obj", EBANO)


@pieza("tamper", "el prensador de café", "Nogal y acero. Veinte kilos de presión y ni una prisa.", "cocina", mano="pie")
def tamper(o):
    o.revolucion([(0, 0), (.0270, 0), (.0285, .0012), (.0285, .0100), (.0265, .0125), (.0100, .0155), (.0075, .0220)], "metal", 30, M_PLATA); o.revolucion([(.0072, .0215), (.0120, .0290), (.0165, .0480), (.0150, .0640), (.0080, .0700), (0, .0705)], "madera_obj", 24, NOGAL); o.revolucion([(.0076, .0205), (.0086, .0220), (.0076, .0235)], "metal", 20, M_ORO)


@pieza("molinillo_manual", "el molinillo de café", "Un minuto de manivela y el olor despierta hasta a los de la villa de enfrente.", "cocina", mano="pie", acostada=True, gracia="muele", sonido="muele")
def molinillo_manual(o):
    o.revolucion([(0, 0), (.0215, 0), (.0230, .0015), (.0230, .045), (.0215, .047)], "madera_obj", 24, NOGAL); o.revolucion([(.0225, .0465), (.0235, .048), (.0235, .052), (.0225, .0535)], "metal", 24, M_ORO); o.revolucion([(.0225, .053), (.0225, .116), (.0205, .119), (0, .1195)], "metal", 24, "#4a4c50")
    with parte(o, "gira", (0, 0, .1195), (0, 0, 1)):
        o.revolucion([(.0055, .1190), (.0055, .1245), (0, .1250)], "metal", 12, M_ORO); o.tubo([(0, 0, .1230), (.020, 0, .1245), (.0320, 0, .1235)], .0024, "metal", 6, M_PLATA, aplasta=1)
        with o.en(.0320, 0, .1230):
            o.revolucion([(.0030, 0), (.0062, .006), (.0052, .015), (0, .0175)], "madera_obj", 14, NOGAL)


@pieza("termometro", "el termómetro de cocina", "Sabe cuándo la carne está lista. Lo demás se lo pregunta al mar.", "cocina")
def termometro(o):
    with o.en(0, .052, .0070):
        o.revolucion([(0, 0), (.0210, .0006), (.0225, .0025), (.0225, .0075), (.0205, .0090), (.0200, .0078)], "metal", 28, M_ORO)
        with o.en(0, 0, .0078):
            o.extrusion(circulo(.0200, 26), .0002, IMP, None, uv=ATLAS.uv("car_termo"))
        with o.en(0, 0, .0082, rz=-38):
            o.malla([(-.0010, -.003, 0), (.0010, -.003, 0), (0, .0155, 0)], [(0, 1, 2)], "satinado", "#b02a22"); o.cilindro(.0020, .0008, "metal", 10, M_ORO)
    o.tubo([(0, .032, .0108), (0, -.080, .0060), (0, -.092, .0050)], [.0020, .0018, .0002], "metal", 7, M_PLATA)


def _termo(d, w, h):
    c = w / 2; d.rectangle([0, 0, w, h], fill="#fbf7ec")
    for a0, a1, col in ((150, 235, "#8fb7c4"), (235, 305, "#e2b04a"), (305, 390, "#c0402e")):
        d.arc([w * .06, w * .06, w * .94, w * .94], a0, a1, fill=col, width=int(w * .07))
    for i in range(25):
        a = math.radians(150 + i * 10); d.line([c + math.cos(a) * w * .32, c + math.sin(a) * w * .32, c + math.cos(a) * w * .38, c + math.sin(a) * w * .38], fill=TINTA, width=3)
    centra(d, c, w * .62, "AL PUNTO", letra("serif_b", w * .10), TINTA, 2)


celda("car_termo", 120, 120, _termo)


@pieza("molde_galletas", "los cortadores de galletas", "Un pez, una estrella y una palmera. La palmera siempre sale chueca y siempre es la primera que se comen.", "cocina")
def molde_galletas(o):
    est = [((.030 if i % 2 == 0 else .0135) * math.sin(i * PI / 5), (.030 if i % 2 == 0 else .0135) * math.cos(i * PI / 5)) for i in range(10)]
    pez = [tuple(p) for p in curva([(-.034, .014), (-.024, 0), (-.034, -.014), (-.014, -.007), (.010, -.017), (.032, 0), (.010, .017), (-.014, .007)], 3, cerrada=True)]
    pal = [tuple(p) for p in curva([(-.004, -.034), (.006, -.034), (.004, -.002), (.026, -.008), (.018, .010), (.024, .024), (.004, .018), (-.008, .030), (-.012, .014), (-.028, .010), (-.014, .002), (-.002, -.002)], 2, cerrada=True)]
    for (x, y, r), P, c in (((-.040, .026, 10), est, M_ROSA), ((.030, .034, -14), pez, M_ORO), ((.006, -.036, 100), pal, M_PLATA)):
        with o.en(x, y, 0, rz=r):
            n = len(P); Q = np.array(P)
            for k, inv in ((1.0, False), (.975, True)):
                o.malla([(*(q * k), z) for z in (0, .021) for q in Q], [t for i in range(n) for t in ((i, (i + 1) % n, n + (i + 1) % n), (i, n + (i + 1) % n, n + i))], "metal", c, 30)
            o.tubo([(*q, .0210) for q in Q], .0009, "metal", 4, c, cerrado=True)


def _mango_largo(o, r0, L, z, c, w=.0095):
    """Mango de sartén: remachado al borde, sube un poco y termina en ojo para colgar."""
    with o.en(0, 0, z - .0015):
        o.extrusion([(-.010, -r0 - .020), (.010, -r0 - .020), (.022, -r0 + .004), (-.022, -r0 + .004)], .0030, "metal", c, bisel=.0008, fondo=True)
    o.tubo([(0, -r0 - .012, z), (0, -r0 - L * .35, z + .012), (0, -r0 - L * .75, z + .024), (0, -r0 - L, z + .026)], [w * .75, w * .80, w, w * .92], "metal", 10, c, aplasta=.42)
    o.tubo([(.0085 * math.cos(a), -r0 - L - .008 + .0085 * math.sin(a), z + .026) for a in [i * PI / 7 for i in range(14)]], .0024, "metal", 5, c, cerrado=True)
    for s in (-1, 1):
        with o.en(s * .012, -r0 + .001, z + .0012):
            o.esfera(.0032, "metal", 8, 4, c)


@pieza("sarten_vacia", "", "Colgada se ve bien; en la lumbre, mejor. No se lava: se consiente.", "cocina",
       {"cobre": ("el sartén de cobre", ("metal", "#c97a52", "#e2ded2", M_ORO)), "hierro": ("el sartén de hierro negro", ("mate", "#1f2022", "#29292b", "#2a2a2d"))}, sonido="copa_mesa")
def sarten_vacia(o, k):
    m, fuera, dentro, mango = k; R = .112
    o.revolucion([(0, 0), (R * .74, 0), (R * .80, .003), (R * .93, .026), (R, .042), (R * 1.01, .0435)], m, 48, fuera, suave=70)
    o.revolucion([(R * 1.01, .0435), (R * .985, .0432), (R * .91, .027), (R * .775, .0052), (R * .72, .0032), (0, .0032)], "metal" if m == "metal" else m, 48, dentro, suave=70)
    _mango_largo(o, R, .185, .036, mango)


@pieza("cazuela_tapa", "", "Fuego bajito, tapa puesta y dejarla platicar sola toda la tarde.", "cocina",
       {"cobre": ("la cazuela de cobre", ("metal", "#c97a52", M_ORO)), "esmalte": ("la cazuela esmaltada", ("brillo", "#1f6f74", M_ORO))}, sonido="copa_mesa")
def cazuela_tapa(o, k):
    m, c, asa = k; R = .108; H = .088
    o.revolucion([(0, 0), (R * .90, 0), (R * .97, .004), (R, .014), (R, H - .006), (R * 1.025, H)], m, 44, c, suave=60)
    o.revolucion([(R * 1.03, H + .0004), (R * 1.03, H + .0040), (R * .97, H + .0085), (R * .62, H + .0170), (R * .16, H + .0215), (0, H + .0218)], m, 44, c, suave=60)
    o.tubo([(R * 1.028 * math.cos(a), R * 1.028 * math.sin(a), H + .0006) for a in [i * PI / 22 for i in range(44)]], .0012, "metal", 5, mezcla(c, "#ffffff", .45) if m == "brillo" else asa, cerrado=True)
    with o.en(0, 0, H + .0212):
        o.revolucion([(0, 0), (.0070, 0), (.0058, .007), (.0085, .012), (.0140, .0165), (.0140, .0195), (.0090, .0225), (0, .0230)], "metal", 24, asa)
    for s in (-1, 1):
        o.tubo(curva([(s * R * .98, -.030, H * .70), (s * (R + .020), -.026, H * .74), (s * (R + .028), 0, H * .75), (s * (R + .020), .026, H * .74), (s * R * .98, .030, H * .70)], 4), .0048, "metal", 9, asa)
        for y in (-.030, .030):
            with o.en(s * (R - .001), y, H * .70, ry=90 * s):
                o.cilindro(.0085, .0030, "metal", 14, asa)
