# RLR · Isla La Encantada — Ricardo López Reyero
# Familia CAJÓN · lo de la consola: juegos, música y mirar lejos. Se genera con ../fabrica_objetos.py --familia cajon
import math
import random

from .cajon import *  # noqa: F401,F403  (el atlas, los colores y las formas de la familia)

_RLR = "Ricardo López Reyero"


@pieza("domino", "el dominó de hueso y ébano", "Veintiocho fichas y una regla de la casa: el que pierde sirve el café.", "consola", sonido="fichas")
def domino(o):
    w, d, h = .185, .118, .024
    marco_abierto(o, w, d, h, .006, "madera_obj", NOGAL); losa(o, -w / 2 + .001, w / 2 - .001, -d / 2 + .001, d / 2 - .001, 0, .004, "madera_obj", NOGAL); losa(o, -w / 2 + .006, w / 2 - .006, -d / 2 + .006, d / 2 - .006, .004, .0050, "terciopelo", BOTELLA)
    g = random.Random(7); pares = [(a, b) for a in range(7) for b in range(a, 7)]; g.shuffle(pares)
    for i in range(14):
        x, y = -.0735 + (i % 7) * .0245, (-.0262, .0262)[i // 7]
        with o.en(x, y, .0050):
            o.caja(.0222, .0465, .0090, "brillo", "#f1e8d2", r=.0016); losa(o, -.0085, .0085, -.0005, .0005, .0089, .0092, "mate", "#1c1613")
            for s, n in zip((-1, 1), pares[i]):
                P = {0: [], 1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, 1), (-1, 1), (1, -1)], 5: [(-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)], 6: [(-1, -1), (1, 1), (-1, 1), (1, -1), (-1, 0), (1, 0)]}[n]
                for a, b in P:
                    with o.en(a * .0058, s * .0118 + b * .0060, .00905):
                        o.extrusion(circulo(.0019, 7), .00015, "mate", "#1c1613")


def _naipe(d, w, h):
    d.rectangle([0, 0, w, h], fill="#fbf7ec"); d.rectangle([w * .06, h * .045, w * .94, h * .955], fill="#1f4a55")
    for i in range(11):
        for j in range(16):
            x, y = w * (.10 + .08 * i), h * (.075 + .0567 * j); r = w * .030; d.polygon([(x, y - r), (x + r * .7, y), (x, y + r), (x - r * .7, y)], fill="#c9a35a" if (i + j) % 2 else "#2f6a75")
    d.ellipse([w * .28, h * .5 - w * .22, w * .72, h * .5 + w * .22], fill="#1f4a55", outline="#c9a35a", width=5); volcan(d, w / 2, h / 2, w * .17, "#e2c07a")


def _as(d, w, h):
    d.rectangle([0, 0, w, h], fill="#fbf7ec"); f = letra("serif_b", w * .17); d.text((w * .07, h * .03), "A", font=f, fill="#9a1f2a"); d.text((w * .80, h * .84), "A", font=f, fill="#9a1f2a"); c, r = w / 2, w * .20; y = h * .47
    d.pieslice([c - r * 1.05, y - r, c + r * .02, y + r * .05], 180, 360, fill="#9a1f2a"); d.pieslice([c - r * .02, y - r, c + r * 1.05, y + r * .05], 180, 360, fill="#9a1f2a"); d.polygon([(c - r * 1.05, y - r * .48), (c + r * 1.05, y - r * .48), (c, y + r * 1.15)], fill="#9a1f2a")


celda("naipe_dorso", 120, 172, _naipe)
celda("naipe_as", 120, 172, _as)


@pieza("baraja", "la baraja de la casa", "Orilla dorada y dorso con el volcán. Trae un as de más, pero es de adorno.", "consola", sonido="cartas", gracia="voltea")
def baraja(o):
    losa(o, -.0315, .0315, -.0440, .0440, 0, .0155, "metal", M_ORO, r=.0008)
    with o.en(0, 0, .0158):
        o.lamina(.0615, .0865, IMP, None, ATLAS.uv("naipe_dorso"))
    for i, a in enumerate((-16, 13)):
        with parte(o, "carta", (0, -.030, .017), (0, 0, 1), a):
            with o.en(0, 0, .0164 + i * .0007):
                bisel(o, .0630, .0880, .0005, "papel", "#fbf7ec", r=.0035, b=.0001, fondo=False)
                with o.en(0, 0, .00058):
                    o.extrusion(rect_redondo(.0618, .0868, .0030, 3), .00005, IMP, None, uv=ATLAS.uv("naipe_as" if i else "naipe_dorso"))
                with o.en(0, 0, -.0001, ry=180):
                    o.lamina(.0618, .0868, IMP, None, ATLAS.uv("naipe_dorso"))


def _torneada(o, P, col, seg=12):
    o.revolucion(P, "madera_obj", seg, col)


def _pieza_ajedrez(o, k, col):
    b = [(0, 0), (.0068, 0), (.0072, .0012), (.0060, .0028), (.0036, .0042)]
    if k == "p":
        _torneada(o, b + [(.0024, .0085), (.0040, .0095), (.0020, .0105), (.0038, .0140), (.0034, .0165), (0, .0180)], col, 8)
    elif k == "t":
        _torneada(o, b + [(.0032, .0115), (.0050, .0135), (.0050, .0180), (.0036, .0180), (.0034, .0166), (0, .0166)], col, 8)
    elif k == "a":
        _torneada(o, b + [(.0024, .0120), (.0044, .0132), (.0022, .0144), (.0042, .0178), (.0022, .0215), (.0012, .0228), (0, .0236)], col, 8)
    elif k in "dr":
        _torneada(o, b + [(.0026, .0150), (.0048, .0164), (.0026, .0176), (.0048, .0225), (.0030, .0242), (.0014, .0254), (0, .0262)], col, 8)
        if k == "r":
            losa(o, -.0006, .0006, -.0006, .0006, .0255, .0300, "madera_obj", col); losa(o, -.0018, .0018, -.0006, .0006, .0276, .0288, "madera_obj", col)
    else:
        _torneada(o, b + [(.0034, .0065), (0, .0068)], col, 8); o.tubo([(0, .0010, .006), (0, .0022, .012), (0, .0004, .0175), (0, -.0034, .0170), (0, -.0062, .0138)], [.0036, .0033, .0030, .0027, .0017], "madera_obj", 5, col, aplasta=.62)
        for s in (-1, 1):
            o.tubo([(s * .0012, .0014, .0190), (s * .0014, .0020, .0222)], [.0010, .0002], "madera_obj", 4, col)


@pieza("ajedrez_viaje", "el ajedrez de viaje", "Las blancas ya movieron. Le toca a usted, y nadie tiene prisa.", "consola")
def ajedrez_viaje(o):
    w = .156; marco_abierto(o, w, w, .018, .006, "madera_obj", NOGAL); losa(o, -w / 2 + .001, w / 2 - .001, -w / 2 + .001, w / 2 - .001, 0, .0155, "madera_obj", NOGAL); q = .0178
    for i in range(8):
        for j in range(8):
            with o.en((i - 3.5) * q, (j - 3.5) * q, .0157):
                o.lamina(q, q, "madera_obj", "#e6cfa4" if (i + j) % 2 else "#6a3e22")
    orden = "tcadract"
    for i in range(8):
        for j, c, k in ((0, "#ead6ae", orden[i]), (7, "#2c1a12", orden[i])):
            with o.en((i - 3.5) * q, (j - 3.5) * q, .0157, rz=180 if j else 0):
                _pieza_ajedrez(o, k, c)
        if i % 2 == 0:
            with o.en((i - 3.5) * q, ((3 if i == 4 else 1) - 3.5) * q, .0157):
                _pieza_ajedrez(o, "p", "#ead6ae")
            with o.en((i - 2.5) * q, (6 - 3.5) * q, .0157):
                _pieza_ajedrez(o, "p", "#2c1a12")


@pieza("backgammon", "el backgammon enrollable", "Piel cosida y fichas de resina. Se juega mejor con brisa.", "consola", sonido="fichas")
def backgammon(o):
    w, d = .260, .185; bisel(o, w, d, .0042, "cuero", "#2a3f4a", r=.006, b=.0012); puntadas(o, rect_redondo(w - .008, d - .008, .004, 2), "#d9b36a", .009, .005, .0043); losa(o, -.0065, .0065, -d / 2 + .010, d / 2 - .010, .0042, .0052, "cuero", "#1c2c34")
    for lado in (-1, 1):
        for i in range(6):
            x = lado * (.0195 + i * .0185)
            for s in (-1, 1):
                o.malla([(x - .0084, s * .0815, .00445), (x + .0084, s * .0815, .00445), (x, s * .0165, .00445)], [(0, 1, 2)] if s < 0 else [(0, 2, 1)], "cuero", ("#c98a4a", "#e9d9b8")[(i + (s > 0)) % 2])
    for x, y0, s, n, c in ((-.112, -.074, 1, 4, 0), (.112, -.074, 1, 4, 1), (-.112, .074, -1, 3, 1), (.112, .074, -1, 3, 0), (-.038, -.074, 1, 2, 1), (.0565, .074, -1, 3, 1), (.038, -.074, 1, 2, 0)):
        for i in range(n):
            with o.en(x, y0 + s * i * .0168, .0042):
                o.revolucion([(.0080, 0), (.0083, .0010), (.0083, .0040), (.0074, .0050), (.0052, .0044), (0, .0044)], "brillo", 14, ("#f0e4ca", "#7a2a2a")[c])
    for i, (x, y) in enumerate(((.004, .012), (-.006, -.010))):
        with o.en(x, y, .0052, rz=20 + 40 * i):
            o.caja(.0085, .0085, .0085, "brillo", "#f4ecd8", r=.0012)
            for a, b in ((-1, -1), (1, 1), (0, 0)):
                with o.en(a * .0022, b * .0022, .00855):
                    o.lamina(.0014, .0014, "mate", "#1c1613")


@pieza("cubilete", "el cubilete con dados", "Cinco dados de hueso. Saben guardar secretos, pero hacen ruido.", "consola", sonido="dados")
def cubilete(o):
    with o.en(-.030, .008, .0345, rx=90, rz=-18):
        with o.en(0, 0, -.040):
            o.revolucion([(0, 0), (.0290, 0), (.0305, .002), (.0325, .076), (.0335, .080), (.0300, .080), (.0285, .010), (0, .009)], "cuero", 26, "#7a4524"); o.revolucion([(.0337, .0785), (.0342, .0805), (.0320, .0818), (.0300, .0805)], "metal", 26, M_ORO); o.tubo([(.0308 * math.cos(a), .0308 * math.sin(a), .012) for a in [2 * PI * i / 24 for i in range(24)]], .0011, "textil", 5, "#e0c79a", cerrado=True)
    for i, (x, y) in enumerate(((.026, -.018), (.044, .004), (.034, .026), (.058, -.022), (.060, .022))):
        with o.en(x, y, 0, rz=(12, -20, 40, 65, -8)[i]):
            o.caja(.0130, .0130, .0130, "brillo", "#f3ead4", r=.0018)
            P = [[(0, 0)], [(-1, -1), (1, 1)], [(-1, -1), (0, 0), (1, 1)], [(-1, -1), (1, 1), (-1, 1), (1, -1)], [(-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)]][(i * 2) % 5]
            for a, b in P:
                with o.en(a * .0032, b * .0032, .01305):
                    o.extrusion(circulo(.0012, 7), .0001, "mate", "#1c1613")
                with o.en(a * .0032, -.00655, .0065 + b * .0032, rx=90):
                    o.extrusion(circulo(.0011, 6), .0001, "mate", "#1c1613")


_LOT = [("LA LUNA", 5), ("LA PALMERA", 1), ("EL VOLCÁN", 2), ("EL PESCADO", 3), ("EL VELERO", 4), ("EL SOL", 0)]


def _loteria(d, w, h):
    d.rectangle([0, 0, w, h], fill="#f6e9c8"); a, b = w / 3, h / 2
    for i, (t, k) in enumerate(_LOT):
        x, y = (i % 3) * a, (i // 3) * b; im = Image.new("RGB", (int(a * .86), int(b * .72))); estampa(k)(ImageDraw.Draw(im), *im.size); d._image.paste(im, (int(x + a * .07), int(y + b * .07))); d.rectangle([x + a * .04, y + b * .04, x + a * .96, y + b * .96], outline="#7a2a1c", width=4); centra(d, x + a / 2, y + b * .815, t, letra("serif_b", b * .095), "#5a1c14", 1)


celda("loteria", 240, 210, _loteria)


@pieza("loteria", "la lotería de la isla", "La luna, el volcán, el pescado… Se marca con frijoles y se grita cuando se gana.", "consola")
def loteria(o):
    for i, r in enumerate((6, -4, 0)):
        with o.en(.004 * (i - 1), .003 * (1 - i), i * .0026, rz=r):
            bisel(o, .172, .150, .0024, "papel", "#c9a878", r=.003, b=.0004)
            with o.en(0, 0, .0025):
                o.lamina(.166, .144, IMP, None, ATLAS.uv("loteria"))
    g = random.Random(3)
    for i in range(9):
        x, y = ((-.054, .040), (.002, .038), (.056, -.036), (.004, -.040), (.076, .064), (.083, .052), (.070, .055), (-.080, -.066), (-.074, -.058))[i]
        with o.en(x, y, .0080, rz=g.uniform(0, 180)):
            o.esfera(.0042, "brillo", 8, 5, ("#6a2a1c", "#2a1a14")[i % 2], sy=.62, sz=.6)


@pieza("palillos_chinos", "los palillos de colores", "Cuarenta y uno, y el pulso de un cirujano. El que mueve, pierde.", "consola")
def palillos_chinos(o):
    with o.en(0, 0, .0215, ry=90):
        with o.en(0, 0, -.100):
            o.revolucion([(0, 0), (.0195, 0), (.0205, .002), (.0205, .118), (.0190, .120), (.0190, .010)], "madera_obj", 24, HAYA); o.revolucion([(.0207, .010), (.0209, .012), (.0207, .014)], "metal", 24, M_ORO)
            g = random.Random(9)
            for i in range(19):
                a, r = i * 2.4, .0036 * math.sqrt(i); e = .182 + g.uniform(-.006, .008); c = ("#c0302a", "#1f5a8a", "#2f8a4a", "#e2a82a", "#2a2422")[i % 5]; x, y = r * math.cos(a), r * math.sin(a)
                o.tubo([(x, y, .020), (x * 1.06, y * 1.06, e), (x * 1.06, y * 1.06, e + .012)], [.0013, .0013, .0002], "madera_obj", 5, "#e6c890"); o.tubo([(x * 1.05, y * 1.05, e - .030), (x * 1.055, y * 1.055, e - .018)], .00145, "satinado", 5, c, tapas=False); o.tubo([(x * 1.05, y * 1.05, e - .012), (x * 1.055, y * 1.055, e - .007)], .00145, "satinado", 5, c, tapas=False)


@pieza("prismaticos", "los binoculares de latón", "Para ballenas en enero, veleros en marzo y vecinos nunca.", "consola", gracia="lupa")
def prismaticos(o):
    for s in (-1, 1):
        with o.en(s * .0310, .058, .0265, rx=90):
            o.revolucion([(.0165, 0), (.0178, .001), (.0178, .010), (.0150, .013)], "metal", 22, M_ORO); o.revolucion([(.0150, .013), (.0160, .016), (.0185, .040), (.0240, .058), (.0255, .064), (.0255, .100)], "cuero", 24, "#3a2115"); o.revolucion([(.0255, .098), (.0268, .100), (.0268, .112), (.0245, .114), (.0240, .110)], "metal", 24, M_ORO); o.revolucion([(.0242, .109), (.012, .1115), (0, .1122)], "vidrio_color", 22, "#3a5a7a"); o.revolucion([(0, .003), (.0160, .003)], "mate", 18, "#14161a"); o.revolucion([(0, .1050), (.0242, .1050)][::-1], "mate", 18, "#14161a")
    losa(o, -.020, .020, .010, .034, .0235, .0300, "metal", M_ORO, r=.0015); losa(o, -.014, .014, -.040, -.026, .0245, .0290, "metal", M_ORO, r=.0015)
    with o.en(0, .044, .0275, rx=90):
        o.revolucion([(0, 0), (.0070, 0)] + [(.0074 + .0006 * (i % 2), .001 + i * .0014) for i in range(12)] + [(.0060, .018), (.0034, .019), (.0034, .070)], "metal", 18, "#c99a45", suave=30)


@pieza("catalejo", "el catalejo", "Se estira en tres tiempos. En el último ya se ve el otro lado del mar.", "consola", gracia="lupa")
def catalejo(o):
    with o.en(-.070, 0, .0195, ry=90):
        o.revolucion([(.0188, .0), (.0195, .001), (.0195, .008), (.0180, .010)], "metal", 26, M_ORO); o.revolucion([(.0180, .010), (.0180, .098)], "cuero", 26, "#5a2c18"); o.revolucion([(.0180, .097), (.0190, .099), (.0190, .107), (.0170, .109)], "metal", 26, M_ORO); o.revolucion([(0, .0030), (.0100, .0022), (.0188, .0010)], "vidrio_color", 22, "#4a6a88"); o.revolucion([(0, .0060), (.0185, .0060)][::1], "mate", 18, "#14161a")
        for z in (.022, .086):
            o.tubo([(.0184 * math.cos(a), .0184 * math.sin(a), z) for a in [2 * PI * i / 24 for i in range(24)]], .0008, "textil", 4, "#d9b98a", cerrado=True)
        with parte(o, "tramo1", (0, 0, 0), corre=(0, 0, .058)):
            o.revolucion([(.0152, .040), (.0152, .112), (.0162, .113), (.0162, .118), (.0145, .120)], "metal", 24, "#e8c070")
        with parte(o, "tramo2", (0, 0, 0), corre=(0, 0, .112), tarda=.15):
            o.revolucion([(.0122, .050), (.0122, .121), (.0136, .123), (.0140, .134), (.0125, .137), (.0080, .137), (.0076, .133), (0, .133)], "metal", 22, M_ORO)


@pieza("armonica", "la armónica", "En do. No hace falta saber: con soplar cerca del mar ya suena a película.", "consola", gracia="suena", sale=(0, 0, .02), sonido="armonica")
def armonica(o):
    losa(o, -.050, .050, -.0125, .0125, .0070, .0125, "madera_obj", "#8a4a24", r=.0006)
    for z, s in ((0, -1), (.0125, 1)):
        with o.en(0, 0, z):
            o.extrusion(rect_redondo(.102, .0270, .004, 3), .0070, "metal", M_PLATA, bisel=.0030 if s > 0 else .0004, fondo=True)
    for i in range(10):
        losa(o, -.0415 + i * .0088 - .0029, -.0415 + i * .0088 + .0029, -.0132, -.0124, .0072, .0122, "mate", "#120e0c")
    with o.en(0, .001, .0196):
        o.lamina(.052, .013, IMP, None, ATLAS.uv("et_armonica"))
    for s in (-1, 1):
        with o.en(s * .046, 0, .0195):
            o.cilindro(.0020, .0008, "metal", 10, M_ORO, bisel=.0002)


celda("et_armonica", 200, 50, lambda d, w, h: (d.rectangle([0, 0, w, h], fill="#d6d6d3"), centra(d, w / 2, h * .10, "SIRENA DE LATA", letra("serif_b", h * .42), "#23344e", h * .04), centra(d, w / 2, h * .62, "diez voces · do mayor", letra("fina_i", h * .30), "#23344e")))


@pieza("disco_vinil", "", "Lado A: la tarde. Lado B: lo que pasa después.", "consola", {"bolero": ("el disco «Boleros del muelle»", 0), "brisa": ("el disco «Brisa y percusiones»", 1)})
def disco_vinil(o, k):
    w = .178
    with parte(o, "disco", (0, 0, 0), corre=(.092, 0, 0)):
        with o.en(0, 0, .0016):
            o.revolucion([(.0850, 0), (.0860, .0006), (.0850, .0012)], "brillo", 44, "#141416"); o.revolucion([(.0850, .0012)] + [(.0835 - i * .0048, .0012 + .00022 * (i % 2)) for i in range(11)] + [(.0305, .0012), (0, .0012)], "brillo", 44, "#17171a", suave=5)
            with o.en(0, 0, .0013):
                o.extrusion(circulo(.0285, 26), .00015, "papel", ("#a8322a", "#1f7f86")[k]); o.extrusion(circulo(.0032, 10), .0003, "metal", M_PLATA)
    bisel(o, w, w, .0010, "papel", "#e9dfca", r=.0015, b=.0003)
    with o.en(0, 0, .0036):
        bisel(o, w, w, .0008, "papel", "#e9dfca", r=.0015, b=.0003)
        with o.en(0, 0, .0009):
            o.lamina(w - .001, w - .001, IMP, None, ATLAS.uv(f"disco_{k}"))
    losa(o, -w / 2, -w / 2 + .0008, -w / 2, w / 2, 0, .0044, "papel", "#d8ccb2")


def _disco(k):
    def pinta(d, w, h):
        estampa(0 if k == 0 else 1)(d, w, h); c = "#fff2d6" if k == 0 else "#163a3a"
        for i, t in enumerate((("BOLEROS", "DEL MUELLE"), ("BRISA Y", "PERCUSIONES"))[k]):
            centra(d, w / 2, h * (.06 + .105 * i), t, letra("serif_b", h * .095), c, w * .012)
        centra(d, w / 2, h * .90, ("con el trío La Resaca", "marimba, agua y paciencia")[k], letra("fina_i", h * .055), "#fff2d6")
    return pinta


celda("disco_0", 190, 190, _disco(0)); celda("disco_1", 190, 190, _disco(1))


@pieza("control_piel", "el control de la tele", "Forrado en piel y con sólo siete botones. Alguien por fin entendió.", "consola", sonido="clic")
def control_piel(o):
    bisel(o, .042, .165, .0125, "cuero", "#3a2115", r=.012, b=.003); bisel_z = .0125
    with o.en(0, 0, bisel_z):
        bisel(o, .033, .155, .0012, "metal", "#3a3a3e", r=.010, b=.0004)
        with o.en(0, .038, .0012):
            o.revolucion([(.0125, 0), (.0128, .0012), (.0118, .0016), (.0072, .0012), (.0068, .0004)], "metal", 26, M_ORO); o.cilindro(.0060, .0014, "metal", 18, M_ORO, bisel=.0004)
        for i, (x, y) in enumerate(((-.0085, .010), (.0085, .010), (-.0085, -.008), (.0085, -.008))):
            with o.en(x, y, .0012):
                o.cilindro(.0044, .0012, "satinado", 14, "#e9e0cc", bisel=.0004)
        with o.en(0, -.034, .0012):
            bisel(o, .0085, .026, .0014, "satinado", "#e9e0cc", r=.0042, b=.0005)
        with o.en(0, .066, .0012):
            o.cilindro(.0034, .0012, "satinado", 14, "#c0402e", bisel=.0004)


@pieza("planisferio", "el planisferio de estrellas", "Se pone la fecha, se apunta al norte y aparece el cielo de esta noche.", "consola", gracia="rueda")
def planisferio(o):
    with parte(o, "gira", (0, 0, .0010), (0, 0, 1)):
        with o.en(0, 0, .0006):
            o.extrusion(circulo(.074, 44), .0012, IMP, None, uv=ATLAS.uv("planisferio"), fondo=True)
    o.revolucion([(.0740, .0024), (.0720, .0032), (.0560, .0032), (.0540, .0024)], "papel", 44, "#23344e")
    for i in range(24):
        a = i * PI / 12
        with o.en(.0645 * math.cos(a), .0645 * math.sin(a), .0033, rz=math.degrees(a)):
            o.lamina(.0060 if i % 6 == 0 else .0034, .0008, "metal", M_ORO)
    o.tubo([(x, y, .0032) for x, y in arco(.0545, 0, 360, 40)[:-1]], .0008, "metal", 4, M_ORO, cerrado=True)
    with o.en(0, 0, .0016):
        o.cilindro(.0032, .0022, "metal", 14, M_ORO, bisel=.0006)


def _planisferio(d, w, h):
    c = w / 2; d.rectangle([0, 0, w, h], fill="#101c3a"); g = random.Random(21)
    for r in (.14, .27, .40):
        d.ellipse([c - w * r, c - w * r, c + w * r, c + w * r], outline="#2f4474", width=2)
    for i in range(12):
        a = i * PI / 6; d.line([c, c, c + math.cos(a) * w * .46, c + math.sin(a) * w * .46], fill="#22335c", width=2)
    for _ in range(130):
        a, r = g.uniform(0, 6.28), w * .44 * math.sqrt(g.random()); q = g.uniform(1, 3.2); d.ellipse([c + r * math.cos(a) - q, c + r * math.sin(a) - q, c + r * math.cos(a) + q, c + r * math.sin(a) + q], fill="#f3ecd0")
    for k in range(6):
        a, r = k * 1.05 + .3, w * (.18 + .035 * k); P = [(c + r * math.cos(a), c + r * math.sin(a))]
        for _ in range(4):
            P.append((P[-1][0] + g.uniform(-.075, .075) * w, P[-1][1] + g.uniform(-.075, .075) * w))
        d.line(P, fill="#c9a35a", width=3)
        for x, y in P:
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill="#ffe9b0")


celda("planisferio", 200, 200, _planisferio)


@pieza("rompecabezas_nudo", "el nudo de madera", "Seis piezas que se abrazan. Desarmarlo toma un minuto; armarlo, unas vacaciones.", "consola", gracia="gira")
def rompecabezas_nudo(o):
    a, L = .0105, .074; Z = .037
    for i, (dx, dy, dz, rz, ry, c) in enumerate(((0, -a, 0, 0, 0, "#c08a4c"), (0, a, 0, 0, 0, "#8a5228"), (-a, 0, 0, 0, 90, "#6a3a1e"), (a, 0, 0, 0, 90, "#d8ae70"), (0, 0, -a, 90, 0, "#4a2a18"), (0, 0, a, 90, 0, "#a86c3a"))):
        with o.en(dx if ry else 0, 0 if ry else dy, Z + (0 if ry else dz), rz=rz, ry=ry):
            if ry == 0:
                with o.en(0, 0, -a):
                    o.caja(L, 2 * a * .985, 2 * a * .985, "madera_obj", c, r=.0014)
            else:
                with o.en(0, 0, -a):
                    o.caja(L, 2 * a * .985, 2 * a * .985, "madera_obj", c, r=.0014)


@pieza("balero", "el balero", "Se ve fácil. Todos dicen que a la primera… y ahí siguen, intentando.", "consola", gracia="mece")
def balero(o):
    with o.en(-.052, -.022, .0125, ry=90):
        o.revolucion([(0, 0), (.0075, 0), (.0085, .002), (.0070, .010), (.0062, .040), (.0085, .062), (.0105, .068), (.0060, .076), (.0040, .092), (0, .094)], "madera_obj", 18, ["#c23a2a", "#c23a2a", "#c23a2a", "#e6b04a", "#e6b04a", "#1f7f86", "#1f7f86", "#d9b071", "#d9b071", "#d9b071"])
    with o.en(.036, .024, .0290, ry=90, rz=20):
        with o.en(0, 0, -.034):
            o.revolucion([(0, .012), (.0075, .012), (.0085, 0), (.0200, .002), (.0280, .014), (.0290, .036), (.0240, .054), (.0120, .064), (0, .066)], "brillo", 24, ["#3a2014", "#3a2014", "#c23a2a", "#c23a2a", "#e6b04a", "#1f7f86", "#1f7f86", "#c23a2a", "#c23a2a"])
    o.tubo(curva([(.022, -.022, .012), (.052, -.034, .0016), (.074, -.018, .0016), (.060, -.004, .0016), (.078, .012, .0016), (.074, .034, .010)], 5), .0010, "textil", 5, "#f1e4c8")


@pieza("maracas", "el par de maracas", "Semilla de río adentro. Dos sacudidas y ya hay fiesta; con tres, vecinos.", "consola", sonido="maraca", gracia="mece")
def maracas(o):
    for s, c in ((-1, "#d9553a"), (1, "#1f7f86")):
        with o.en(s * .030, -.092, .0270, rx=-90, rz=s * 5):
            o.revolucion([(0, 0), (.0060, 0), (.0075, .003), (.0062, .012), (.0066, .070), (.0090, .092)], "madera_obj", 14, "#a86c3a"); o.revolucion([(.0088, .090), (.0180, .100), (.0262, .122), (.0268, .140), (.0205, .162), (.0090, .174), (0, .176)], "brillo", 24, [c, c, c, mezcla(c, "#ffffff", .1), c, c, c])
            for z, r in ((.112, .0236), (.150, .0254)):
                P = [(r * 1.0 * math.cos(a), r * 1.0 * math.sin(a), z + .0020 * math.sin(a * 9)) for a in [2 * PI * i / 40 for i in range(40)]]; o.tubo(P, .0009, "satinado", 4, "#f3e2b4", cerrado=True)
            for i in range(8):
                a = i * PI / 4
                with o.en(.0264 * math.cos(a), .0264 * math.sin(a), .131, ry=90, rz=math.degrees(a)):
                    o.extrusion(circulo(.0036, 8), .0009, "satinado", "#f0b84a")
