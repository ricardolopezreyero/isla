# RLR · Isla La Encantada — Ricardo López Reyero
# Familia CAJÓN · lo del escritorio: escribir cartas, sellarlas y saber hacia dónde queda el norte. Se genera con ../fabrica_objetos.py --familia cajon
import math

from .cajon import *  # noqa: F401,F403  (el atlas, los colores y las formas de la familia)

_RLR = "Ricardo López Reyero"


def _hoja(d, w, h):
    d.rectangle([0, 0, w, h], fill="#fbf7ec"); volcan(d, w / 2, h * 0.085, w * 0.055); centra(d, w / 2, h * 0.135, ISLA, letra("serif", w * 0.038), TINTA, w * 0.012)
    d.line([w * 0.42, h * 0.172, w * 0.58, h * 0.172], fill=ORO, width=2); centra(d, w / 2, h * 0.945, "Costa del volcán · donde el mar sabe su nombre", letra("fina_i", w * 0.026), ORO)


celda("hoja_membrete", 180, 254, _hoja)


@pieza("papel_membrete", "el papel de carta con membrete", "Algodón de ciento veinte gramos, con el volcán en relieve. Una carta de verdad tarda más y dura mucho más.", "escritorio")
def papel_membrete(o):
    for i in range(3):
        with o.en(0.0010 * math.sin(i * 2), 0.0010 * math.cos(i * 3), i * 0.0030, rz=0.5 * math.sin(i * 4)):
            bisel(o, 0.148, 0.210, 0.0029, "papel", ("#f3ecda", "#f8f2e4", "#fbf7ec")[i], r=0.0006, b=0.0002)
    with o.en(0, 0, 0.0091):
        o.lamina(0.146, 0.208, IMP, None, ATLAS.uv("hoja_membrete"))
    with o.en(0, -0.062, 0):
        for z in (0.0096,):
            losa(o, -0.0752, 0.0752, -0.004, 0.004, z - 0.0004, z, "seda", MARINO)
        for s in (-1, 1):
            losa(o, *sorted((s * 0.0746, s * 0.0754)), -0.004, 0.004, 0, 0.0096, "seda", MARINO)
        monio(o, 0.042, MARINO, z=0.0096)


@pieza("sobres", "los sobres forrados", "Por dentro llevan el mapa de las corrientes. Sólo se entera quien los abre.", "escritorio")
def sobres(o):
    for i in range(5):
        with o.en(0.001 * math.sin(i * 3), 0.0012 * math.cos(i * 2), i * 0.0022):
            bisel(o, 0.176, 0.118, 0.0020, "papel", "#f6efe0", r=0.001, b=0.0004)
    z = 0.0110
    for a in ((-0.088, -0.059), (0.088, -0.059)):
        o.malla([(a[0], -0.0585, z), (a[0], 0.0585, z), (0, -0.002, z + 0.0003)], [(0, 2, 1) if a[0] < 0 else (0, 1, 2)], "papel", "#efe6d2")
    o.malla([(-0.088, -0.0585, z + 0.0002), (0.088, -0.0585, z + 0.0002), (0, 0.010, z + 0.0006)], [(0, 1, 2)], "papel", "#f8f2e6")
    with parte(o, "solapa", (0, 0.0585, z), (1, 0, 0), -165):
        o.malla([(-0.088, 0.0585, z + 0.0004), (0.088, 0.0585, z + 0.0004), (0.004, -0.010, z + 0.0012), (-0.004, -0.010, z + 0.0012)], [(0, 3, 2), (0, 2, 1)], "papel", "#fbf6ea")
        u = ATLAS.uv("forro_mar"); o.malla([(-0.078, 0.0575, z + 0.0001), (0.078, 0.0575, z + 0.0001), (0, -0.004, z + 0.0008)], [(0, 1, 2)], IMP, None, uv=[(u[0], u[1]), (u[2], u[1]), ((u[0] + u[2]) / 2, u[3])])


def _forro(d, w, h):
    d.rectangle([0, 0, w, h], fill="#1f4d5c")
    for i in range(16):
        y = h * i / 15; d.line([(x, y + h * 0.03 * math.sin(x / w * 14 + i)) for x in range(0, w, 4)], fill="#c9a35a" if i % 3 == 0 else "#3d7685", width=3)


celda("forro_mar", 180, 90, _forro)
for _k, _t in enumerate(("ATARDECER", "EL PALMAR", "EL VOLCÁN", "EL ARRECIFE", "LA REGATA", "LUNA LLENA")):
    celda(f"postal_{_k}", 210, 146, postal(_k, _t))


def _reverso(d, w, h):
    d.rectangle([0, 0, w, h], fill="#fbf7ec"); d.line([w * 0.54, h * 0.12, w * 0.54, h * 0.88], fill="#b9a987", width=3); d.rectangle([w * 0.80, h * 0.10, w * 0.93, h * 0.32], outline=ORO, width=3); volcan(d, w * 0.865, h * 0.21, h * 0.07)
    for i in range(4):
        d.line([w * 0.60, h * (0.50 + i * 0.12), w * 0.93, h * (0.50 + i * 0.12)], fill="#b9a987", width=2)
    f = letra("mano", h * 0.085)
    for i, t in enumerate(("Querida abuela:", "aquí el mar se oye", "hasta en los sueños.", "Ya casi vuelvo…", "o casi no.")):
        d.text((w * 0.06, h * (0.14 + i * 0.13)), t, font=f, fill="#2c3f6a")


celda("postal_reverso", 210, 146, _reverso)


@pieza("postales", "", "Pintadas a mano en la isla. La de atrás ya trae escrita la primera línea, por si cuesta empezar.", "escritorio",
       {"mar": ("las postales del mar", (0, 3, 4)), "tierra": ("las postales de tierra adentro", (2, 1, 5))}, gracia="voltea")
def postales(o, ks):
    for i, k in enumerate(reversed(ks)):
        with o.en(0.004 * (i - 1), 0.005 * (1 - i), i * 0.0013, rz=(-7, 5, 0)[i]):
            bisel(o, 0.148, 0.103, 0.0011, "papel", "#f6efe0", r=0.001, b=0.0002)
            with o.en(0, 0, 0.00125):
                o.lamina(0.1475, 0.1025, IMP, None, ATLAS.uv(f"postal_{k}"))
            if i == 0:
                with o.en(0, 0, -0.0001, ry=180):
                    o.lamina(0.1475, 0.1025, IMP, None, ATLAS.uv("postal_reverso"))


@pieza("lacre", "las barras de lacre", "Rojo para el amor, azul para los negocios, oro para lo que no se perdona perder.", "escritorio")
def lacre(o):
    for i, c in enumerate(("#8a1420", "#1c3355", "#b58a36")):
        with o.en(0, -0.016 + i * 0.016, 0.0055, ry=90, rz=(-1, 1.5, 0.4)[i]):
            with o.en(0, 0, -0.045):
                o.extrusion(rect_redondo(0.0105, 0.0105, 0.0022, 2), 0.082, "satinado", c, bisel=0.0012, fondo=True)
                o.tubo([(0, 0, 0.080), (0.0012, 0, 0.088), (-0.0006, 0, 0.094)], 0.0011, "textil", 5, "#efe6d2")
                losa(o, -0.0056, 0.0056, -0.0056, 0.0056, 0.030, 0.052, "papel", "#efe2c4")


@pieza("sello_lacre", "el sello para lacrar", "Bronce y ébano, con el volcán al revés para que quede al derecho.", "escritorio", mano="pie", acostada=True)
def sello_lacre(o):
    o.revolucion([(0, 0.0008), (0.0095, 0.0008), (0.0100, 0), (0.0122, 0), (0.0126, 0.001), (0.0126, 0.007), (0.0110, 0.009), (0.0058, 0.012), (0.0050, 0.017), (0.0066, 0.021), (0.0070, 0.024)], "metal", 24, M_ORO)
    o.revolucion([(0.0068, 0.0240), (0.0085, 0.028), (0.0108, 0.040), (0.0112, 0.052), (0.0092, 0.062), (0.0060, 0.0675), (0.0085, 0.072), (0.0100, 0.078), (0.0085, 0.085), (0.0040, 0.0885), (0, 0.089)], "brillo", 20, EBANO)
    o.revolucion([(0.0062, 0.0665), (0.0071, 0.0675), (0.0062, 0.0685)], "metal", 18, M_ORO)


@pieza("abrecartas", "", "Sin filo: lo que abre es la curiosidad.", "escritorio", {"nacar": ("el abrecartas de nácar", ("#e6e2dc", "brillo")), "olivo": ("el abrecartas de olivo", (OLIVO, "madera_obj"))})
def abrecartas(o, d):
    P = [(0.0, -0.105), (0.0052, -0.085), (0.0078, -0.050), (0.0085, 0.012), (-0.0085, 0.012), (-0.0078, -0.050), (-0.0052, -0.085)]
    with o.en(0, 0, 0.0030):
        o.malla([(x, y, 0.0004) for x, y in P] + [(0, -0.09, 0.0016), (0, 0.012, 0.0022)] + [(x, y, -0.0004) for x, y in P], [(0, 1, 7), (1, 2, 7), (2, 3, 8), (2, 8, 7), (8, 4, 5), (8, 5, 7), (7, 5, 6), (7, 6, 0)] + [(9 + a, 9 + b, 9 + c) for a, b, c in ((0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 5, 4), (0, 6, 5))], "metal", M_PLATA, 25)
        with o.en(0, 0.012, 0, rx=-90):
            o.revolucion([(0.0, 0), (0.0088, 0), (0.0092, 0.001), (0.0088, 0.004), (0.0060, 0.0055)], "metal", 16, M_ORO, sy=0.45); o.revolucion([(0.0058, 0.0055), (0.0076, 0.016), (0.0086, 0.036), (0.0080, 0.056), (0.0062, 0.066)], d[1], 16, d[0], sy=0.45); o.revolucion([(0.0066, 0.066), (0.0070, 0.068), (0.0055, 0.074), (0, 0.0755)], "metal", 16, M_ORO, sy=0.45)


@pieza("lapices_color", "los lápices de color", "Doce colores de la isla: azul poza, verde iguana, coral, arena mojada…", "escritorio")
def lapices_color(o):
    w, d, h = 0.112, 0.196, 0.013
    marco_abierto(o, w, d, h - 0.003, 0.003, "madera_obj", HAYA); losa(o, -w / 2 + 0.001, w / 2 - 0.001, -d / 2 + 0.001, d / 2 - 0.001, 0, 0.002, "madera_obj", HAYA)
    for i, c in enumerate(("#f2c230", "#ee8a2a", "#dd4a38", "#b22a4a", "#7a3a7a", "#3a4a9a", "#1f7fae", "#1fa0a0", "#2f8a4a", "#8aa83a", "#8a5a34", "#2a2a2c")):
        with o.en(-0.0462 + i * 0.0084, -0.088, 0.0060, rx=-90, rz=0):
            o.revolucion([(0, 0), (0.0036, 0), (0.0036, 0.150)], "satinado", 6, c, suave=20); o.revolucion([(0.0036, 0.150), (0.0014, 0.166)], "madera_obj", 6, "#e4bd86", suave=20); o.revolucion([(0.0014, 0.166), (0, 0.173)], "satinado", 6, c)
    with parte(o, "tapa", (0, 0, h), corre=(0, 0.125, 0)):
        losa(o, -w / 2 + 0.0005, w / 2 - 0.0005, -d / 2, d / 2, h - 0.003, h, "madera_obj", HAYA, r=0.0008)
        with o.en(0, 0.0, h + 0.0001):
            o.lamina(0.090, 0.060, IMP, None, ATLAS.uv("et_lapices"))


celda("et_lapices", 180, 120, etiqueta("COLORES|DE LA ISLA", "doce lápices", "#d8ad72", "#3a2412", "#3a2412", t=0.10))


@pieza("regla_laton", "la regla de latón", "Treinta centímetros de paciencia. Por un lado centímetros; por el otro, olas.", "escritorio")
def regla_laton(o):
    bisel(o, 0.205, 0.024, 0.0022, "metal", M_ORO, r=0.002, b=0.0005)
    for i in range(41):
        l = 0.0070 if i % 10 == 0 else 0.0050 if i % 5 == 0 else 0.0032
        with o.en(-0.098 + i * 0.0049, 0.0115 - l / 2, 0.00225):
            o.lamina(0.0005, l, "mate", "#3a2a14")
    P = [(-0.098 + i * 0.0049, -0.0068 + 0.0016 * math.sin(i * 1.1), 0.00235) for i in range(41)]
    o.tubo(P, 0.0003, "mate", 4, "#3a2a14", aplasta=0.4)


@pieza("engrapadora", "la engrapadora de latón", "Suena a que algo quedó firmado.", "escritorio", sonido="clic")
def engrapadora(o):
    bisel(o, 0.034, 0.124, 0.0055, "metal", M_ORO, r=0.010, b=0.0018); losa(o, -0.008, 0.008, -0.055, 0.050, 0.0055, 0.0085, "metal", M_PLATA, r=0.001)
    with o.en(0, -0.050, 0.0058):
        bisel(o, 0.014, 0.012, 0.0012, "metal", "#8a8a88", r=0.003, b=0.0003)
    with parte(o, "brazo", (0, 0.050, 0.016), (1, 0, 0), -9):
        with o.en(0, 0, 0.0125, rx=-5.5):
            o.extrusion(rect_redondo(0.019, 0.118, 0.008, 4), 0.0145, "metal", M_ORO, bisel=0.0045); losa(o, -0.0072, 0.0072, -0.056, 0.050, -0.0035, 0.0005, "metal", M_PLATA)
    for s in (-1, 1):
        with o.en(s * 0.0098, 0.050, 0.016, ry=90 * s):
            o.cilindro(0.0055, 0.0018, "metal", 12, "#c99a4a", bisel=0.0006)


@pieza("clips_dorados", "la cajita de clips", "Con forma de pez, de pluma y de concha. Los de concha son los que siempre se pierden.", "escritorio")
def clips_dorados(o):
    z = estuche(o, 0.066, 0.052, 0.020, "brillo", VINO, "#e8dcc6", tapa=0.34, ang=112)
    import random
    a = random.Random(4)
    for i in range(13):
        with o.en(a.uniform(-0.021, 0.021), a.uniform(-0.014, 0.014), z + 0.0008 + i * 0.00022, rz=a.uniform(0, 360)):
            p = [(-0.009, 0.0026), (0.006, 0.0026), (0.0088, 0), (0.006, -0.0026), (-0.007, -0.0026), (-0.009, -0.0008), (-0.007, 0.0010), (0.004, 0.0010)]
            o.tubo([(x, y, 0) for x, y in curva(p, 2)], 0.00042, "metal", 4, (M_ORO, M_ROSA)[i % 2])


celda("et_tinta", 130, 130, etiqueta("TINTA", "azul de poza honda", "#f3ecdc", "#1f3a5a", t=0.15))


@pieza("tintero", "el tintero azul", "Azul de poza honda: se seca despacio, como las buenas noticias.", "escritorio", mano="pie")
def tintero(o):
    o.extrusion(rect_redondo(0.050, 0.050, 0.007, 4), 0.030, "vidrio_color", "#dfe8ec", bisel=0.004, fondo=True)
    with o.en(0, 0, 0.004):
        o.extrusion(rect_redondo(0.041, 0.041, 0.006, 4), 0.017, "liquido", "#16305c", bisel=0.001, fondo=True)
    o.revolucion([(0.012, 0.030), (0.0115, 0.036)], "vidrio_color", 18, "#dfe8ec")
    with o.en(0, -0.0252, 0.0145, rx=90):
        o.lamina(0.030, 0.022, IMP, None, ATLAS.uv("et_tinta"))
    with parte(o, "tapa", (0, 0, 0.034), corre=(0.034, 0.006, -0.031), tarda=0.1):
        with o.en(0, 0, 0.0335):
            o.revolucion([(0, 0), (0.0142, 0), (0.0148, 0.0008)] + [(0.0148 - 0.0005 * (i % 2), 0.0015 + i * 0.0011) for i in range(11)] + [(0.0140, 0.0145), (0.0100, 0.0155), (0, 0.0155)], "metal", 24, M_ORO, suave=30)


@pieza("secante", "el secante de balancín", "Se mece sobre la firma y la tinta se queda quieta.", "escritorio", mano="pie", gracia="mece")
def secante(o):
    R = 0.075; A = 48
    p = [(R * math.sin(math.radians(a)), R - R * math.cos(math.radians(a))) for a in [-A + 2 * A * i / 18 for i in range(19)]]
    for y0, y1, mat, c, e in ((-0.034, 0.034, "papel", "#f1ead8", 0.0), (-0.034, 0.034, "madera_obj", NOGAL, 0.0015)):
        q = [(x, z + e) for x, z in p]; tapa = [(q[-1][0], q[-1][1] + 0.004), (q[0][0], q[0][1] + 0.004)]
        with o.en(0, y1, 0, rx=90):
            if mat == "madera_obj":
                o.extrusion(q + tapa, y1 - y0, mat, c, fondo=True)
            else:
                o.extrusion(q + [(x, z + 0.0013) for x, z in reversed(q)], y1 - y0, mat, c, fondo=True)
    zt = p[0][1] + 0.0055; losa(o, -0.060, 0.060, -0.035, 0.035, zt - 0.0005, zt + 0.004, "madera_obj", NOGAL, r=0.0012)
    with o.en(0, 0, zt + 0.004):
        o.revolucion([(0.012, 0), (0.0085, 0.002), (0.0070, 0.008), (0.0105, 0.014), (0.0125, 0.020), (0.0095, 0.026), (0, 0.028)], "metal", 20, M_ORO)


@pieza("lupa", "la lupa", "Para leer la letra chica… o para ver de qué están hechas las alas de una mariposa.", "escritorio", gracia="lupa")
def lupa(o):
    with o.en(0, 0.042, 0.0045):
        o.tubo([(0.0385 * math.cos(a), 0.0385 * math.sin(a), 0) for a in [2 * PI * i / 40 for i in range(40)]], 0.0036, "metal", 8, M_ORO, cerrado=True); o.revolucion([(0.0368, -0.0008), (0.022, -0.0024), (0, -0.0030)], "cristal", 28); o.revolucion([(0.0368, 0.0008), (0.022, 0.0026), (0, 0.0032)], "cristal", 28)
    with o.en(0, 0.0015, 0.0045, rx=90):
        o.revolucion([(0.0032, -0.003), (0.0040, 0.006), (0.0058, 0.009), (0.0062, 0.013), (0.0050, 0.015)], "metal", 14, M_ORO); o.revolucion([(0.0050, 0.015), (0.0062, 0.030), (0.0074, 0.055), (0.0066, 0.078), (0.0050, 0.084)], "brillo", 16, "#5a2c12"); o.revolucion([(0.0054, 0.084), (0.0062, 0.087), (0.0050, 0.092), (0, 0.094)], "metal", 14, M_ORO)


def _rosa(d, w, h):
    c = w / 2; d.rectangle([0, 0, w, h], fill="#f3e8cc"); d.ellipse([w * .02, w * .02, w * .98, w * .98], fill="#f3e8cc", outline="#6a4a20", width=max(2, w // 60))
    for i in range(72):
        a = i * PI / 36; r = 0.40 if i % 2 == 0 else 0.43; d.line([c + math.sin(a) * w * r, c - math.cos(a) * w * r, c + math.sin(a) * w * .46, c - math.cos(a) * w * .46], fill="#6a4a20", width=2)
    for i in range(16):
        a = i * PI / 8; L = (0.30, 0.13, 0.20, 0.13)[i % 4]; l = 0.055
        p, q, r = (c + math.sin(a) * w * L, c - math.cos(a) * w * L), (c + math.sin(a + .39) * w * l, c - math.cos(a + .39) * w * l), (c + math.sin(a - .39) * w * l, c - math.cos(a - .39) * w * l)
        d.polygon([p, q, (c, c)], fill="#1f4a55"); d.polygon([p, r, (c, c)], fill="#c49a4a" if i % 4 else "#a3322a")
    f = letra("serif_b", w * .10)
    for t, x, y in (("N", .5, .13), ("E", .87, .5), ("S", .5, .87), ("O", .13, .5)):
        d.text((x * w, y * w), t, font=f, fill="#3a2412", anchor="mm")


celda("rosa_vientos", 190, 190, _rosa)


@pieza("brujula", "la brújula", "Marca el norte de verdad: gírela y verá. Dicen que cerca del volcán duda un poquito.", "escritorio", gracia="brujula")
def brujula(o):
    o.revolucion([(0, 0), (0.024, 0), (0.0285, 0.002), (0.0300, 0.006), (0.0300, 0.012), (0.0285, 0.0145), (0.0268, 0.0145), (0.0264, 0.0090), (0, 0.0090)], "metal", 32, M_ORO)
    with o.en(0, 0, 0.0092):
        o.extrusion(circulo(0.0262, 32), 0.0002, IMP, None, uv=ATLAS.uv("rosa_vientos"))
    with parte(o, "aguja", (0, 0, 0.0115), (0, 0, 1)):
        for s, c in ((1, "#b02a22"), (-1, "#dfe2e2")):
            o.malla([(-0.0026, 0, 0.0112), (0.0026, 0, 0.0112), (0, s * 0.0200, 0.0112), (0, 0, 0.0124)], [(0, 3, 2), (3, 1, 2)] if s > 0 else [(0, 2, 3), (3, 2, 1)], "satinado", c, 0)
        with o.en(0, 0, 0.0115):
            o.cilindro(0.0018, 0.0014, "metal", 10, M_ORO, bisel=0.0005)
    o.revolucion([(0.0268, 0.0140), (0.014, 0.0149), (0, 0.0152)], "cristal", 28)
    with o.en(0, 0.0330, 0.008):
        o.tubo([(0.0060 * math.cos(a), 0.0060 * math.sin(a), 0) for a in [2 * PI * i / 16 for i in range(16)]], 0.0011, "metal", 6, M_ORO, cerrado=True)
    with parte(o, "tapa", (0, -0.0300, 0.0145), (1, 0, 0), 128):
        with o.en(0, 0, 0.0152):
            o.revolucion([(0.0300, 0), (0.0300, 0.0018), (0.0270, 0.0042), (0.0150, 0.0056), (0, 0.0060)], "metal", 32, M_ORO); o.revolucion([(0, 0.0045), (0.0265, 0.0030), (0.0296, 0)], "metal", 28, "#c9983f")
            o.tubo([(x, y, 0.0062) for x, y in arco(0.013, 0, 360, 24)[:-1]], 0.0004, "metal", 4, "#9a6f30", cerrado=True)


def _mapa(d, w, h):
    d.rectangle([0, 0, w, h], fill="#bfd6cf")
    for i in range(9):
        d.line([(x, h * (i + .5) / 9 + 4 * math.sin(x / 20 + i)) for x in range(0, w, 5)], fill="#a5c4be", width=2)
    P = [(w * (0.5 + (0.31 + 0.05 * math.sin(3 * a) + 0.03 * math.cos(5 * a)) * math.cos(a)), h * (0.52 + (0.30 + 0.05 * math.cos(2 * a)) * math.sin(a))) for a in [2 * PI * i / 90 for i in range(90)]]
    d.polygon(P, fill="#efdcae", outline="#8a6a3a"); s = lambda k, c: d.polygon([(w * .5 + (x - w * .5) * k, h * .5 + (y - h * .5) * k) for x, y in P], fill=c)
    s(.86, "#a9bf7f"); s(.60, "#8aa866"); s(.30, "#8a7a5a"); s(.12, "#5a4436")
    d.line([(w * (0.22 + .06 * i), h * (.70 - .05 * math.sin(i))) for i in range(10)], fill="#a03a2a", width=4)
    for x, y in ((.30, .38), (.68, .36), (.62, .70), (.40, .66)):
        d.ellipse([w * x - 6, h * y - 6, w * x + 6, h * y + 6], fill="#a03a2a")
    d.rectangle([w * .02, h * .02, w * .98, h * .98], outline="#6a4a20", width=4); centra(d, w / 2, h * .05, ISLA, letra("serif_b", h * .065), "#5a3a1a", w * .012)
    im = Image.new("RGB", (int(h * .22),) * 2); _rosa(ImageDraw.Draw(im), *im.size); d._image.paste(im, (int(w * .04), int(h * .73)))


celda("mapa_plegado", 300, 220, _mapa)


@pieza("mapa_plegado", "el mapa plegado de la isla", "Los senderos a pie, las playas y dónde se ve mejor el atardecer. Lo demás lo cuenta el camino.", "escritorio")
def mapa_plegado(o):
    u0, v0, u1, v1 = ATLAS.uv("mapa_plegado"); n = 4; w, h = 0.285 / n, 0.209
    for i in range(n):                                               # acordeón: cada pliego gira sobre su doblez
        x0 = 0.0; a = u0 + (u1 - u0) * i / n; b = u0 + (u1 - u0) * (i + 1) / n; z = 0.0010 + 0.0011 * i
        with parte(o, "pliego", (0, 0, z), corre=((i - 1.5) * w, 0, -z + 0.0012)):
            with o.en(0, 0, z):
                o.lamina(w, h, IMP, None, (a, v0, b, v1), doble=False)
                with o.en(0, 0, -0.0006):
                    bisel(o, w, h, 0.0005, "papel", "#efe6d0", r=0.0004, b=0.0001)


def _timbres(d, w, h):
    d.rectangle([0, 0, w, h], fill="#fbf7ec"); a, b = w / 3, h / 2
    for i in range(6):
        x, y = (i % 3) * a, (i // 3) * b; im = Image.new("RGB", (int(a * .78), int(b * .74))); estampa(i)(ImageDraw.Draw(im), *im.size); d._image.paste(im, (int(x + a * .11), int(y + b * .10)))
        centra(d, x + a / 2, y + b * .83, f"{(5, 10, 20, 25, 50, 80)[i]} OLAS", letra("sans_b", b * .085), TINTA, 2)
    for i in range(1, 3):
        for y in range(0, h, 12):
            d.ellipse([i * a - 3, y, i * a + 3, y + 6], fill="#8a7a5a")
    for x in range(0, w, 12):
        d.ellipse([x, b - 3, x + 6, b + 3], fill="#8a7a5a")


celda("timbres", 240, 190, _timbres)


@pieza("timbres", "la planilla de timbres", "Seis estampas de la isla. Valen en olas, que es una moneda que nunca baja.", "escritorio")
def timbres(o):
    bisel(o, 0.112, 0.090, 0.0010, "papel", "#d8ccb2", r=0.001, b=0.0002)
    with o.en(0.001, 0.001, 0.0012, rz=1.2):
        o.lamina(0.104, 0.082, IMP, None, ATLAS.uv("timbres"), 6, 4, lambda x, y: 0.0010 * (abs(x) / 0.052) ** 3)


@pieza("sujetapapeles", "el sujetapapeles de concha", "Una vieira de bronce que muerde quedito.", "escritorio")
def sujetapapeles(o):
    n = 26
    def f(u, v, e=0.0):
        a = math.radians(-62 + 124 * u); r = 0.006 + 0.040 * v * (1 + 0.03 * math.cos(u * 13 * PI * 2) * v); return (r * math.sin(a), r * math.cos(a) - 0.018, 0.004 + (0.012 * math.sin(PI * min(1, v * 0.86 + .1)) + 0.0018 * v * math.cos(u * 11 * PI * 2)) + e)
    o.rejilla(lambda u, v: f(u, v), n * 2, 6, "metal", M_BRONCE, voltea=True); o.rejilla(lambda u, v: (f(u, v)[0], f(u, v)[1], 0.0014), n, 3, "metal", "#8a6030", voltea=True)
    o.rejilla(lambda u, v: (f(u, 1)[0], f(u, 1)[1], 0.0014 + (f(u, 1)[2] - 0.0014) * v), n * 2, 1, "metal", M_BRONCE)
    with o.en(-0.013, -0.018, 0.006, ry=90):
        o.cilindro(0.0042, 0.026, "metal", 12, M_ORO, bisel=0.001, fondo=True)


@pieza("pisapapeles_mar", "el pisapapeles de cristal", "Adentro hay una burbuja que lleva ahí desde que el vidrio era líquido.", "escritorio", gracia="gira")
def pisapapeles_mar(o):
    o.revolucion([(0, 0), (0.022, 0), (0.030, 0.006), (0.033, 0.018), (0.030, 0.032), (0.020, 0.043), (0.008, 0.0475), (0, 0.048)], "cristal", 28)
    o.revolucion([(0, 0.004), (0.024, 0.005), (0.026, 0.010), (0.017, 0.013), (0.008, 0.012), (0, 0.014)], "vidrio_color", 24, "#1f8a98")
    for i in range(9):
        a, r = i * 2.4, 0.004 + 0.0016 * i
        with o.en(r * math.cos(a), r * math.sin(a), 0.014 + 0.0022 * ((i * 5) % 9)):
            o.esfera(0.0008 + 0.0004 * (i % 3), "brillo", 8, 5, "#f2fbfb")
    with o.en(0, 0, 0.011):
        for i in range(5):
            N = 14; brazo = lambda t: (0.0125 * t ** 1.35 * math.cos(i * 1.256 + 0.55 * t * t), 0.0125 * t ** 1.35 * math.sin(i * 1.256 + 0.55 * t * t), (0.017 + 0.002 * (i % 2)) * math.sin(PI / 2 * t) ** 0.9 + 0.0006 * math.sin(t * 9 + i))      # curvo de punta a punta, sin codos
            o.tubo([brazo(k / N) for k in range(N + 1)], [0.0004 + 0.0017 * (1 - k / N) ** 0.75 for k in range(N + 1)], "brillo", 6, ("#e8705a", "#f0a35a")[i % 2], suave=180)


@pieza("tijeras_papel", "las tijeras de sastre", "Punta redonda y ojos dorados. Cortan listón, papel y despedidas largas.", "escritorio", sonido="tijeras")
def tijeras_papel(o):
    for s, z in ((1, 0.0024), (-1, 0.0046)):
        with parte(o, "hoja", (0, 0.004, z), (0, 0, 1), s * 13):
            with o.en(0, 0.004, z, rz=s * 2):
                P = [(-0.0060, -0.010), (0.0050, -0.010), (0.0062, 0.004), (0.0042, 0.050), (0.0018, 0.082), (-0.0014, 0.084), (-0.0030, 0.050)]; P = [(x * s, -y) for x, y in P]
                o.extrusion(P if s < 0 else P[::-1], 0.0018, "metal", M_PLATA, bisel=0.0004, fondo=True)
                o.tubo(curva([(0, 0.004, 0.0009), (-s * 0.006, 0.022, 0.0012), (-s * 0.012, 0.034, 0.0014)], 3), [0.0034, 0.0031, 0.0029, 0.0028, 0.0027, 0.0026, 0.0026], "metal", 7, M_ORO)
                o.tubo([(-s * 0.0185 + 0.0115 * math.cos(a), 0.052 + 0.019 * math.sin(a), 0.0015) for a in [2 * PI * i / 24 for i in range(24)]], 0.0026, "metal", 7, M_ORO, cerrado=True)
    with o.en(0, 0.004, 0.0060):
        o.cilindro(0.0034, 0.0022, "metal", 14, M_ORO, bisel=0.0008)


@pieza("sacapuntas", "el sacapuntas de bronce", "Pesa como una promesa y saca una sola viruta, entera.", "escritorio")
def sacapuntas(o):
    o.extrusion([(-0.0125, -0.007), (0.0125, -0.0085), (0.0125, 0.0085), (-0.0125, 0.007)], 0.0115, "metal", M_BRONCE, bisel=0.0010, fondo=True)
    with o.en(0.0000, 0, 0.0116, rz=4):
        bisel(o, 0.021, 0.0085, 0.0009, "metal", M_PLATA, r=0.0008, b=0.0003); o.cilindro(0.0022, 0.0018, "metal", 10, M_ORO, bisel=0.0004)
    with o.en(0.0126, 0, 0.0058, ry=90):
        o.revolucion([(0.0042, 0), (0.0036, 0.0002), (0, -0.0004)], "mate", 14, "#1a120a")
    o.rejilla(lambda u, v: ((0.004 + 0.007 * v) * math.cos(u * 5.2) + 0.030, (0.004 + 0.007 * v) * math.sin(u * 5.2) - 0.004, 0.0012 + 0.006 * (1 - v) + 0.0010 * math.sin(u * 26) * v), 26, 2, "madera_obj", "#e4bd86")


@pieza("agenda", "", "Con cinta y canto dorado. Mañana está en blanco a propósito.", "escritorio", {"vino": ("la agenda color vino", (VINO, M_ORO)), "verde": ("la agenda verde botella", (BOTELLA, M_ORO))})
def agenda(o, d):
    c = f"agenda_{'vino' if d[0] == VINO else 'verde'}"
    libro(o, 0.112, 0.158, 0.020, c, d[0], dorado="todo", lomo=d[0], senal=M_ORO, dentro="pagina_agenda", ang=160)


for _c, _f in (("vino", VINO), ("verde", BOTELLA)):
    celda(f"agenda_{_c}", 150, 210, lambda d, w, h, f=_f: (d.rectangle([0, 0, w, h], fill=f), d.rectangle([w * .07, w * .07, w * .93, h - w * .07], outline="#d0a75c", width=4), volcan(d, w / 2, h * .36, w * .17, "#d0a75c"), centra(d, w / 2, h * .56, "AGENDA", letra("serif", w * .10), "#d0a75c", w * .03), centra(d, w / 2, h * .64, "de días buenos", letra("fina_i", w * .075), "#d0a75c")))


def _agenda(d, w, h):
    d.rectangle([0, 0, w, h], fill="#f8f1e0"); centra(d, w / 2, h * .05, "MAÑANA", letra("serif", w * .075), "#7a2f2a", w * .02)
    f, g = letra("fina", w * .05), letra("mano", w * .058)
    for i in range(12):
        y = h * (.16 + i * .067); d.line([w * .08, y + h * .045, w * .93, y + h * .045], fill="#d8caa8", width=2); d.text((w * .08, y), f"{7 + i}:00", font=f, fill="#a08a60")
    for i, t in ((0, "nadar"), (3, "nada"), (6, "comer en la playa"), (9, "ver caer el sol")):
        d.text((w * .27, h * (.153 + i * .067)), t, font=g, fill="#2c3f6a")


celda("pagina_agenda", 150, 210, _agenda)


@pieza("tarjetero", "el tarjetero de plata", "Tarjetas en blanco para inventarse un oficio nuevo durante las vacaciones.", "escritorio")
def tarjetero(o):
    z = estuche(o, 0.094, 0.060, 0.011, "metal", M_PLATA, "#d8d8d6", tapa=0.30, ang=118, r=0.005, g=0.0010, forro_mat="metal", filo=None, bot=False)
    for i in range(3):
        with o.en(0.0006 * (i - 1), 0, z - 0.0004 + i * 0.0010):
            bisel(o, 0.086, 0.052, 0.0009, "papel", "#fbf6ea", r=0.0005, b=0.0002)
    with o.en(0.0006, 0, z + 0.0027):
        o.lamina(0.085, 0.051, IMP, None, ATLAS.uv("tarjeta_oficio"))


celda("tarjeta_oficio", 170, 102, lambda d, w, h: (d.rectangle([0, 0, w, h], fill="#fbf6ea"), centra(d, w / 2, h * .20, "Contador de olas", letra("cursiva", h * .17), TINTA), d.line([w * .4, h * .48, w * .6, h * .48], fill=ORO, width=2), centra(d, w / 2, h * .56, "ISLA LA ENCANTADA", letra("sans", h * .095), ORO, 4), centra(d, w / 2, h * .73, "se atiende con cita del viento", letra("fina_i", h * .10), TINTA)))


@pieza("reloj_arena", "el reloj de arena", "Tres minutos exactos de arena de la playa de poniente. Se voltea y vuelve a empezar.", "escritorio", mano="pie", gracia="gira", acostada=True)
def reloj_arena(o):
    H = 0.112
    for z in (0, H - 0.008):
        with o.en(0, 0, z):
            o.revolucion([(0, 0), (0.0235, 0), (0.0250, 0.0015), (0.0250, 0.0055), (0.0225, 0.0080), (0, 0.0080)], "madera_obj", 24, NOGAL)
    for i in range(3):
        a = i * 2 * PI / 3 + PI / 6
        with o.en(0.0205 * math.cos(a), 0.0205 * math.sin(a), 0.008):
            o.revolucion([(0.0022, 0), (0.0014, 0.010), (0.0020, 0.048), (0.0014, 0.086), (0.0022, 0.096)], "metal", 8, M_ORO)
    m = H / 2; pf = [(0, 0.009), (0.0135, 0.011), (0.0165, 0.022), (0.0130, 0.040), (0.0030, m - 0.003), (0.0018, m), (0.0030, m + 0.003), (0.0130, H - 0.040), (0.0165, H - 0.022), (0.0135, H - 0.011), (0, H - 0.009)]
    o.revolucion([(r, z) for r, z in pf], "cristal", 20)
    o.revolucion([(0, 0.0105), (0.0125, 0.012), (0.0150, 0.020), (0.0140, 0.026), (0.006, 0.031), (0, 0.034)], "mate", 16, "#e6cfa0"); o.revolucion([(0, m + 0.002), (0.0026, m + 0.005), (0.0098, H - 0.044), (0.0060, H - 0.045), (0, H - 0.047)], "mate", 16, "#e6cfa0")


@pieza("cortapuros", "el cortapuros de acero", "Un corte limpio y al bolsillo. El puro lo pone la conversación.", "escritorio", sonido="clic")
def cortapuros(o):
    P = [(x * 0.050, y * 0.0195) for x, y in circulo(1, 30)]
    o.extrusion([(x, y * (1 - 0.18 * (abs(x) < .018))) for x, y in P], 0.0052, "metal", "#8d9094", bisel=0.0014, fondo=True)
    o.revolucion([(0.0118, 0.0053), (0.0126, 0.0062), (0.0134, 0.0053)], "metal", 26, M_ORO); o.revolucion([(0.0118, 0.0054), (0, 0.0054)], "mate", 24, "#1c1815")
    for s in (-1, 1):
        with parte(o, "navaja", (0, 0, 0), corre=(s * 0.010, 0, 0)):
            o.malla([(s * 0.0004, -0.0112, 0.0056), (s * 0.0116, -0.0030, 0.0056), (s * 0.0116, 0.0030, 0.0056), (s * 0.0004, 0.0112, 0.0056)], [(0, 1, 2), (0, 2, 3)] if s > 0 else [(0, 2, 1), (0, 3, 2)], "metal", M_PLATA)
            o.tubo([(s * 0.036 + 0.0088 * math.cos(a), 0.0088 * math.sin(a), 0.0058) for a in [2 * PI * i / 18 for i in range(18)]], 0.0012, "metal", 5, M_ORO, cerrado=True)
            with o.en(s * 0.036, 0, 0.0055):
                o.cilindro(0.0082, 0.0002, "mate", 18, "#1c1815")


@pieza("llavero_maestro", "el llavero de la isla", "Siete llaves viejas. Seis ya se sabe qué abren.", "escritorio", sonido="llaves")
def llavero_maestro(o):
    with o.en(0, 0.030, 0.003):
        o.tubo([(0.022 * math.cos(a), 0.022 * math.sin(a), 0) for a in [2 * PI * i / 32 for i in range(32)]], 0.0016, "metal", 7, M_BRONCE, cerrado=True)
        for i in range(7):
            a = math.radians(200 + i * 23); c = (M_BRONCE, "#7d7f80", M_ORO)[i % 3]; L = 0.046 + 0.004 * ((i * 3) % 4)
            with o.en(0.0205 * math.cos(a), 0.0205 * math.sin(a), 0.0008 + 0.0012 * (i % 3), rz=math.degrees(a) + 90 + 8 * math.sin(i * 5)):
                o.tubo([(0.0068 * math.cos(b), -0.0068 + 0.0068 * math.sin(b), 0) for b in [2 * PI * k / 14 for k in range(14)]], 0.0013, "metal", 5, c, cerrado=True); o.tubo([(0, -0.0135, 0), (0, -L, 0)], 0.0017, "metal", 6, c)
                for k in range(2 + i % 2):
                    losa(o, 0, 0.0055 - 0.001 * (k % 2), -L + 0.001 + k * 0.0042, -L + 0.0036 + k * 0.0042, -0.0008, 0.0008, "metal", c)


@pieza("carpeta_menu", "la carpeta de piel", "Para los papeles importantes. Hoy trae un plano para no hacer nada.", "escritorio")
def carpeta_menu(o):
    w, d = 0.170, 0.225
    bisel(o, w, d, 0.0022, "cuero", CHOCOLATE, r=0.004, b=0.0007)
    with o.en(0.002, 0, 0.0026):
        o.lamina(w - 0.016, d - 0.016, IMP, None, ATLAS.uv("hoja_membrete"))
    with parte(o, "tapa", (-w / 2, 0, 0.003), (0, 1, 0), -165):
        with o.en(0, 0, 0.0034):
            bisel(o, w, d, 0.0024, "cuero", CHOCOLATE, r=0.004, b=0.0009); puntadas(o, rect_redondo(w - 0.010, d - 0.010, 0.003, 2), "#c99a5a", paso=0.0075, largo=0.0042, z=0.00245)
            with o.en(0, 0.020, 0.0025):
                o.extrusion(circulo(0.016, 26), 0.0003, "metal", M_ORO); o.malla([(-0.0085, -0.0035, 0.0005), (0.0085, -0.0035, 0.0005), (0.0020, 0.0085, 0.0005), (-0.0020, 0.0085, 0.0005)], [(0, 1, 2), (0, 2, 3)], "cuero", CHOCOLATE)
