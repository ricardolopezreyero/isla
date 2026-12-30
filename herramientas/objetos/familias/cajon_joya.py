# RLR · Isla La Encantada — Ricardo López Reyero
# Familia CAJÓN · joyas, relojes y lentes: lo que va sobre terciopelo. Se genera con ../fabrica_objetos.py --familia cajon
import math

from .cajon import *  # noqa: F401,F403  (el atlas, los colores y las formas de la familia)

_RLR = "Ricardo López Reyero"


def _aro(o, r, g, mat, col, z=0.0, sx=1.0, sy=1.0, n=32, seg=7, aplasta=1.0):
    o.tubo([(r * sx * math.cos(a), r * sy * math.sin(a), z) for a in [2 * PI * i / n for i in range(n)]], g, mat, seg, col, cerrado=True, aplasta=aplasta)


def _gema(o, r, col, z=0.0, seg=8, mat="brillo"):
    """Piedra tallada: corona facetada, mesa y culata."""
    with o.en(0, 0, z):
        o.revolucion([(r * .20, -r * .75), (r, 0)], mat, seg, col, suave=8); o.revolucion([(r, 0), (r * .66, r * .42)], mat, seg, mezcla(col, "#ffffff", .18), suave=8); o.revolucion([(r * .66, r * .42), (0, r * .42)], mat, seg, mezcla(col, "#ffffff", .30), suave=8)


for _k, _f, _t, _n, _s in (("marea", "#14304e", "#f2ead2", "palos", "MAREA · 200 M"), ("clasico", "#f7f1e0", "#2a2420", "romanos", "SUIZO DE CORAZÓN"), ("noche", "#15161a", "#e3b25a", "arabes", "FASE DE LUNA"), ("bolsillo", "#f3ead2", "#1f2a3a", "romanos", "FERROCARRIL DEL MAR")):
    celda(f"car_{_k}", 170, 170, caratula(_f, _t, num=_n, sub=_s))


@pieza("reloj_pulsera", "", "Va con la hora de la isla, que casi siempre es «todavía hay tiempo».", "vestidor",
       {"marea": ("el reloj de buzo", ("marea", M_PLATA, "#2a4a6a", "metal", "#f2ead2")), "clasico": ("el reloj de vestir", ("clasico", M_ORO, "#4a2412", "cuero", "#2a2420")), "noche": ("el reloj de media noche", ("noche", M_ROSA, "#1a1a1d", "cuero", "#e3b25a"))}, gracia="reloj", sonido="reloj")
def reloj_pulsera(o, d):
    k, m, c, tipo, ag = d
    def cojin(u, v):                                                    # un rollito de terciopelo, con las puntas redondas
        t = 2 * v - 1; f = max(0.0, 1 - abs(t) ** 3.2) ** .45; a = 2 * PI * u; return (.0300 * t, .0325 * f * math.sin(a), .0232 + .0232 * f * math.cos(a))
    o.rejilla(cojin, 26, 12, "terciopelo", "#efe6d6")
    def correa(u, v, e):
        a = math.radians(24 + 312 * u); r1, r2 = .0355 + e, .0262 + e; w = .0105 + .0012 * abs(math.cos(a)); return ((v - .5) * 2 * w, r1 * math.sin(a), .0232 + r2 * math.cos(a))
    if tipo == "metal":
        for i in range(20):
            u = (i + .5) / 20; p, q = np.array(correa(u - .021, .5, .001)), np.array(correa(u + .021, .5, .001)); g = math.degrees(math.atan2(q[2] - p[2], q[1] - p[1]))
            with o.en(0, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2, rx=g):
                o.caja(.0092, .0080, .0022, "metal", m, r=.0008)
                for s in (-1, 1):
                    with o.en(s * .0076, 0, .0002):
                        o.caja(.0056, .0062, .0018, "metal", mezcla(m, "#5a5a5a", .25))
    else:
        for e in (0, .0020):
            o.rejilla(lambda u, v: correa(u, v, e), 34, 1, "cuero", c, voltea=e == 0)
        for s in (0, 1):
            o.rejilla(lambda u, v: correa(u, s, .0020 * v), 34, 1, "cuero", mezcla(c, "#000000", .25))
            o.tubo([tuple(np.array(correa(u, .10 if s == 0 else .90, .0022))) for u in [i / 30 for i in range(31)]], .00035, "textil", 3, mezcla(c, "#e8d3a8", .6))
        with o.en(0, 0, -.0042):
            o.tubo([(x, y, 0) for x, y in rect_redondo(.0285, .014, .003, 2)], .0013, "metal", 6, m, cerrado=True)
    with o.en(0, 0, .0482):
        R = .0205; o.revolucion([(0, 0), (R * .86, 0), (R * .98, .0018), (R, .0050), (R * .97, .0078), (R * .90, .0088), (R * .86, .0080)], "metal", 36, m)
        if k == "marea":
            o.revolucion([(R * .985, .0074), (R * .97, .0092), (R * .86, .0094)], "brillo", 36, "#122a46")
            for i in range(12):
                a = i * PI / 6
                with o.en(R * .915 * math.sin(a), R * .915 * math.cos(a), .0095, rz=-math.degrees(a)):
                    o.lamina(.0008, .0020 if i else .0024, "mate", "#f2ead2")
        with o.en(0, 0, .0080):
            o.extrusion(circulo(R * .865, 34), .0002, IMP, None, uv=ATLAS.uv(f"car_{k}"))
        manecillas(o, .0084, R * .76, ag, ancho=.0012); o.revolucion([(R * .86, .0100), (R * .5, .0104), (0, .0105)], "cristal", 28)
        with o.en(R * .98, 0, .0044, ry=90):
            o.cilindro(.0024, .0034, "metal", 12, m, bisel=.0005)
        for s in (-1, 1):
            for q in (-1, 1):
                losa(o, *sorted((s * .0106, s * .0132)), *sorted((q * .0160, q * .0262)), .0008, .0050, "metal", m, r=.0010)


@pieza("reloj_bolsillo", "el reloj de bolsillo", "Fue de un capitán que nunca llegó tarde a una puesta de sol.", "vestidor", gracia="reloj", sonido="reloj")
def reloj_bolsillo(o):
    R = .0245; o.revolucion([(0, 0), (R * .7, .0006), (R * .96, .0030), (R, .0062), (R * .96, .0092), (R * .90, .0092), (R * .89, .0080), (0, .0080)], "metal", 36, M_ORO)
    with o.en(0, 0, .0082):
        o.extrusion(circulo(R * .885, 34), .0002, IMP, None, uv=ATLAS.uv("car_bolsillo"))
    manecillas(o, .0086, R * .80, "#1f2a3a", ancho=.0014)
    with o.en(0, R, .0050, rx=-90):
        o.revolucion([(.0024, -.001), (.0024, .003), (.0040, .0036), (.0040, .0074), (.0030, .0084), (0, .0084)], "metal", 14, M_ORO)
    with o.en(0, R + .0094, .0050):
        _aro(o, .0062, .0010, "metal", M_ORO, n=18)
    P = curva([(0, R + .016, .004), (.020, R + .020, .0016), (.036, R + .004, .0016), (.038, -.010, .0016), (.030, -.030, .0016), (.006, -.034, .0016)], 5)
    for i in range(0, len(P) - 1):
        a = math.degrees(math.atan2(*(P[i + 1] - P[i])[[1, 0]]))
        with o.en(*P[i], rz=a, rx=(0, 70)[i % 2]):
            _aro(o, .0021, .00050, "metal", M_ORO, sx=1.6, n=6, seg=3)
    with parte(o, "tapa", (0, -R, .0094), (1, 0, 0), 118):
        o.revolucion([(R * .97, .0094), (R * .98, .0104), (R * .80, .0124), (R * .4, .0132), (0, .0134)], "metal", 36, M_ORO); o.revolucion([(0, .0120), (R * .8, .0112), (R * .96, .0095)], "metal", 32, "#c9983f")
        o.tubo([(x, y, .0131) for x, y in arco(R * .42, 0, 360, 26)[:-1]], .0003, "metal", 4, "#9a6f30", cerrado=True)


def _perlas(o, P, r, col="#f4ece0"):
    P = np.asarray(P, float); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = int(L[-1] / (2 * r * 1.01))
    for i in range(n + 1):
        t = i / n * L[-1]; q = [np.interp(t, L, P[:, k]) for k in range(3)]; e = r * (.86 + .14 * math.sin(PI * i / n))
        with o.en(q[0], q[1], q[2] - e):
            o.esfera(e, "brillo", 9, 4, mezcla(col, ("#f2d9cc", "#dfe6e4")[i % 2], .25))


@pieza("collar_perlas", "", "Perla por perla, con un nudo entre cada una: si se rompe, sólo se pierde una historia.", "vestidor", {"blancas": ("el collar de perlas", "#f5eee2"), "gris": ("el collar de perlas grises", "#8f959c")})
def collar_perlas(o, c):
    P = [(.052 * math.cos(a) * (1 + .06 * math.sin(3 * a)), .066 * math.sin(a), .0042) for a in [math.radians(98 + 344 * i / 60) for i in range(61)]]; _perlas(o, P, .0040, c)
    for q in (P[0], P[-1]):
        with o.en(q[0], q[1], .0012):
            o.esfera(.0026, "metal", 10, 6, M_ORO)
    with o.en((P[0][0] + P[-1][0]) / 2, P[0][1] + .001, .0010):
        o.mullido(.0085, .0042, .0044, "metal", M_ORO, r=.0018, n=(1, 1, 1))


@pieza("gargantilla", "", "Cadena finita y una piedra que ya estaba en la isla cuando la isla no tenía nombre.", "vestidor", {"esmeralda": ("la gargantilla de esmeralda", ("#1f8a5a", M_ORO)), "zafiro": ("la gargantilla de zafiro", ("#2450a8", M_PLATA))})
def gargantilla(o, d):
    c, m = d; P = curva([(-.010, .078, .0012), (-.040, .060, .0012), (-.050, .020, .0012), (-.034, -.022, .0012), (0, -.046, .0016), (.034, -.022, .0012), (.050, .020, .0012), (.040, .060, .0012), (.010, .078, .0012)], 8)
    o.tubo(P, .00075, "metal", 5, m)
    for i in range(2, len(P) - 2, 3):
        with o.en(*P[i][:2], .0002):
            o.esfera(.0012, "metal", 6, 4, m)
    with o.en(0, -.0565, .0052):
        with o.en(0, 0, 0, s=(1, 1.35, 1)):
            _gema(o, .0066, c, seg=8); o.revolucion([(.0040, -.0050), (.0070, -.0012), (.0074, .0004), (.0066, .0006)], "metal", 16, m)
        for i in range(14):
            a = i * PI / 7
            with o.en(.0092 * math.cos(a), .0120 * math.sin(a), -.0022):
                o.esfera(.0014, "brillo", 7, 4, "#f4f7f8")
        o.revolucion([(0, -.0052), (.0100, -.0050), (.0104, -.0030)], "metal", 20, m, sy=1.28)
    with o.en(0, -.0425, .0040):
        _aro(o, .0022, .0006, "metal", m, n=12)


@pieza("anillos_rollo", "los anillos en su rollo", "Cinco anillos: uno por cada dedo o uno por cada promesa.", "vestidor")
def anillos_rollo(o):
    bisel(o, .110, .058, .006, "cuero", "#5a2a34", r=.006, b=.0015)
    for s in (-1, 1):
        with o.en(-.049, s * .0125, .0140, ry=90):
            o.cilindro(.0098, .098, "terciopelo", 18, "#efe2d4", fondo=True, bisel=.002)
    for i, (x, s, c, m) in enumerate(((-.032, 1, "#c02a3a", M_ORO), (0, 1, "#eef4f6", M_PLATA), (.032, 1, "#2a56b0", M_ORO), (-.017, -1, "#1f8a5a", M_ROSA), (.018, -1, "#e2a83a", M_ORO))):
        with o.en(x, s * .0125, .0140, ry=90):
            _aro(o, .0106, .0010, "metal", m, n=24)
        with o.en(x, s * .0125, .0272):
            o.revolucion([(.0016, -.0030), (.0042, -.0002), (.0040, .0006)], "metal", 12, m); _gema(o, .0040, c, z=.0004)


@pieza("aretes", "", "Los que se eligen al final y terminan llevándose la noche.", "vestidor", {"perla": ("los aretes de perla", (M_ORO, 0)), "aro": ("las arracadas de oro", (M_ORO, 1)), "gota": ("los aretes de aguamarina", (M_PLATA, 2))})
def aretes(o, d):
    m, k = d; bisel(o, .062, .050, .0085, "terciopelo", "#23344e" if k != 1 else "#e9dcc8", r=.005, b=.003)
    for s in (-1, 1):
        with o.en(s * .0145, .010, .0088):
            if k == 1:
                o.tubo([(.0100 * math.sin(a), -.0105 + .0125 * math.cos(a) * 1.05, .0022) for a in [math.radians(12 + 336 * i / 26) for i in range(27)]], [.0010 + .0013 * math.sin(PI * i / 26) for i in range(27)], "metal", 8, m)
            else:
                with o.en(0, 0, 0):
                    o.esfera(.0022, "metal", 9, 5, m); o.tubo([(0, 0, .002), (0, -.006, .0026), (0, -.010, .0028)], .0005, "metal", 4, m)
                if k == 0:
                    with o.en(0, -.0155, 0):
                        o.esfera(.0058, "brillo", 16, 9, "#f6efe4")
                    with o.en(0, -.0100, .0040):
                        for q in range(5):
                            with o.en((q - 2) * .0014, -.0004 * abs(q - 2), 0):
                                o.esfera(.0008, "brillo", 6, 4, "#f4f7f8")
                else:
                    with o.en(0, -.0175, .0036, s=(1, 1.7, 1)):
                        _gema(o, .0050, "#7fc6d4", seg=9); o.revolucion([(.0030, -.0034), (.0054, -.0004), (.0052, .0004)], "metal", 14, m)


@pieza("brazaletes", "los tres brazaletes", "Oro, plata y oro rosa. Suenan bonito cuando uno cuenta algo con las manos.", "vestidor", sonido="llaves")
def brazaletes(o):
    for i, (m, dx, dy, rx) in enumerate(((M_ORO, -.010, .004, 0), (M_PLATA, .012, -.004, 0), (M_ROSA, .001, .008, 0))):
        with o.en(dx, dy, .0030 + i * .0058, rz=i * 40):
            if i == 1:
                for s in (0, PI):
                    o.tubo([((.0330 + .0020 * math.cos(a * 16 + s)) * math.cos(a), (.0310 + .0020 * math.cos(a * 16 + s)) * math.sin(a), .0018 * math.sin(a * 16 + s)) for a in [2 * PI * k / 64 for k in range(64)]], .0014, "metal", 4, m, cerrado=True)
            else:
                _aro(o, .0330, .0030, "metal", m, sy=.94, n=44, seg=8, aplasta=.75)


@pieza("pulsera_tenis", "la pulsera de brillantes", "Treinta y seis piedras en fila. Ninguna quiso ser la última.", "vestidor")
def pulsera_tenis(o):
    with o.en(s=1.2):
        _tenis(o)


def _tenis(o):
    P = curva([(-.066, .008, 0), (-.040, -.010, 0), (-.012, .006, 0), (.016, -.008, 0), (.044, .008, 0), (.068, -.004, 0)], 7); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = 32
    for i in range(n):
        t = i / (n - 1) * L[-1]; x, y = np.interp(t, L, P[:, 0]), np.interp(t, L, P[:, 1])
        with o.en(x, y, .0022):
            o.revolucion([(.0014, -.0020), (.0024, .0002)], "metal", 8, M_PLATA, suave=10); o.revolucion([(.0022, .0002), (.0014, .0012), (0, .0012)], "brillo", 8, "#f2f7fa", suave=8)


@pieza("broche_libelula", "el broche de libélula", "Alas de esmalte y ojos de granate. Se posa en la solapa y ahí se queda.", "vestidor")
def broche_libelula(o):
    for s in (-1, 1):
        for a, L, w in ((14, .036, .0082), (-16, .031, .0078)):
            with o.en(s * .002, .006, .0050, rz=a * s if s > 0 else 180 + a * s):
                P = [(L * (.5 - .5 * math.cos(t)), w * math.sin(t) * (.45 + .55 * (.5 - .5 * math.cos(t)))) for t in [2 * PI * k / 26 for k in range(26)]]; o.extrusion(P, .0009, "brillo", ("#7fc4be", "#a9d6c4")[a > 0], bisel=.0002, fondo=True); o.tubo([(x, y, .0008) for x, y in P], .00055, "metal", 4, M_ORO, cerrado=True)
                for q in (-.4, 0, .4):
                    o.tubo([(.002, 0, .0011), (L * .92, q * w * 1.1, .0011)], .0002, "metal", 3, M_ORO)
    for i in range(9):
        with o.en(0, .010 - i * .0052, .0040 - .0002 * i):
            o.esfera(.0030 - .00016 * i, "metal", 9, 5, M_ORO, sy=1.15)
    with o.en(0, .0165, .0036):
        o.esfera(.0034, "metal", 10, 6, M_ORO)
    for s in (-1, 1):
        with o.en(s * .0024, .0180, .0050):
            o.esfera(.0018, "brillo", 8, 5, "#a01a2a")


_LEN = {"carey": ("los lentes de sol de carey", ("#5a2c12", "#3a2a1c", 0)), "aviador": ("los lentes de aviador", (M_ORO, "#4a5a4a", 1)), "marfil": ("los lentes ojo de gato", ("#efe4cc", "#5a3a4a", 2))}


@pieza("lentes_sol", "", "Para ver el mar sin que el mar se entere.", "vestidor", _LEN)
def lentes_sol(o, d):
    c, v, k = d; mat = "metal" if k == 1 else "brillo"; g = .0010 if k == 1 else .0030
    def aro(a, s):
        x, y = math.cos(a), math.sin(a)
        if k == 0:
            r = 1 + .05 * math.cos(4 * a); return (s * (.0350 + .0245 * x * r), .0205 * y * r)
        if k == 1:
            return (s * (.0340 + .0270 * x * (1 + .06 * y)), -.003 + .0235 * y * (1 - .18 * x * (y < 0)))
        return (s * (.0350 + .0260 * x + .0050 * max(0, x) * max(0, y)), .0185 * y + .0085 * max(0, x) ** 2 * max(0, y))
    for s in (-1, 1):
        P = [(*aro(2 * PI * i / 28, s), .0060) for i in range(28)]; o.tubo(P, g, mat, 6, c, cerrado=True)
        o.malla([(s * .035, 0, .0066)] + [(p[0], p[1], .0058) for p in P], [(0, i + 1, (i + 1) % 28 + 1) if s > 0 else (0, (i + 1) % 28 + 1, i + 1) for i in range(28)], "vidrio_color", v)
        x0 = s * .0615; z0 = .012
        o.tubo([(s * .0590, .0095, .0062), (s * .0640, .0110, .0052), (s * .0560, .0145, .0034)], g * .9 + .0002, mat, 6, c)
        P = [(s * .0600, .0130, .0030 + (.0022 if s > 0 else 0)), (0, .0215 + (.003 if s > 0 else 0), .0024 + (.0034 if s > 0 else 0)), (-s * .040, .0205 + (.003 if s > 0 else 0), .0024 + (.0034 if s > 0 else 0)), (-s * .058, .0085, .0024 + (.0010 if s > 0 else 0))]
        o.tubo(curva(P, 4), g * .85 + .0002, mat, 6, c)
    o.tubo(curva([(-.0110, .0050, .0060), (0, .0095, .0072), (.0110, .0050, .0060)], 4), g * .95, mat, 6, c)
    if k == 1:
        o.tubo([(-.020, .0185, .0060), (.020, .0185, .0060)], .0009, mat, 6, c)


@pieza("peineta_nacar", "la peineta de nácar", "La que usó la abuela en la única foto donde sale riéndose.", "vestidor")
def peineta_nacar(o):
    n = 9
    for i in range(n):
        a = math.radians(-52 + 104 * i / (n - 1))
        with o.en(.0, -.012, .0014, rz=-math.degrees(a)):
            P = [(0, .020), (.0062, .034), (.0070, .046), (0, .0545), (-.0070, .046), (-.0062, .034)]; o.extrusion(P, .0022, "brillo", ("#f0e6de", "#e4dfe6")[i % 2], bisel=.0007, fondo=True); o.tubo([(0, .023, .0024), (0, .050, .0024)], .0004, "metal", 4, M_ORO)
            with o.en(0, .0565, .0004):
                o.esfera(.0021, "brillo", 8, 5, "#f7f0e6")
    o.tubo([(.0265 * math.sin(a), -.012 + .0245 * math.cos(a), .0026) for a in [math.radians(-64 + 128 * i / 16) for i in range(17)]], .0022, "metal", 7, M_ORO)
    for i in range(11):
        x = -.0215 + i * .0043; y1 = -.012 + math.sqrt(max(0, .0245 ** 2 - (x * .92) ** 2)); o.tubo([(x, y1, .0026), (x * .92, -.020, .0022), (x * .88, -.040, .0016)], [.0013, .0011, .0004], "brillo", 5, "#efe4d8")


@pieza("guardapelo", "el guardapelo", "Se abre: de un lado, el volcán; del otro, el lugar para una foto que todavía no se toma.", "vestidor")
def guardapelo(o):
    o.revolucion([(0, 0), (.0110, .0002), (.0138, .0018), (.0142, .0036), (.0125, .0036), (.0120, .0026), (0, .0026)], "metal", 28, M_ORO, sy=1.25)
    with o.en(0, 0, .0028):
        o.extrusion(circulo(.0118, 24, 1.25), .0002, IMP, None, uv=ATLAS.uv("sello_oro"))
    with parte(o, "tapa", (-.0140, 0, .0040), (0, 1, 0), -165):
        o.revolucion([(.0142, .0040), (.0138, .0056), (.0110, .0072), (0, .0076)], "metal", 28, M_ORO, sy=1.25); o.revolucion([(0, .0050), (.0126, .0048), (.0142, .0040)], "metal", 24, "#c9983f", sy=1.25)
        with o.en(0, 0, .0074):
            for i in range(6):
                a = i * PI / 3; o.malla([(0, 0, .0010), (.0030 * math.cos(a - .5), .0030 * math.sin(a - .5), .0008), (.0072 * math.cos(a), .0072 * math.sin(a), .0), (.0030 * math.cos(a + .5), .0030 * math.sin(a + .5), .0008)], [(0, 1, 2), (0, 2, 3)], "metal", "#f2cf86")
    with o.en(0, .0205, .0036):
        _aro(o, .0030, .0007, "metal", M_ORO, n=14)
    o.tubo(curva([(0, .0225, .003), (-.022, .036, .0012), (-.034, .014, .0012), (-.030, -.016, .0012), (-.012, -.030, .0012), (.014, -.028, .0012), (.032, -.010, .0012), (.030, .018, .0012), (.018, .034, .0012), (.001, .0225, .003)], 6), .0008, "metal", 5, M_ORO)


@pieza("pisacorbatas", "el pisacorbatas", "Con forma de ola. Mantiene la corbata quieta y la conversación en marcha.", "vestidor")
def pisacorbatas(o):
    P = [(-.030 + .060 * t, .0016 * math.sin(t * 3 * PI) * 1.6) for t in [i / 30 for i in range(31)]]
    o.extrusion([(x, y - .0028) for x, y in P] + [(x, y + .0028) for x, y in reversed(P)], .0018, "metal", M_ORO, bisel=.0005, fondo=True); o.tubo([(.029, 0, .0004), (.0305, 0, -.0016), (.028, 0, -.0032), (-.020, 0, -.0026)], [.0022, .0022, .0020, .0016], "metal", 6, M_ORO, aplasta=.6)
    with o.en(-.022, .0012, .0018):
        _gema(o, .0016, "#2a56b0", z=.0006)


@pieza("cartera_noche", "la cartera de noche", "Malla de oro. Cabe un labial, una llave y una excusa.", "vestidor")
def cartera_noche(o):
    o.mullido(.150, .088, .026, "metal", "#cfa254", r=.010, n=(6, 5, 2), infla=.002)
    for i in range(20):
        for j in range(11):
            with o.en(-.0665 + i * .0070, -.036 + j * .0068 , .0272 + .0018 * (1 - (abs(i - 9.5) / 9.5) ** 2) * (1 - (abs(j - 5) / 5.5) ** 2), rz=45):
                o.lamina(.0044, .0044, "metal", ("#f0c878", "#dba94e", "#e8bc66")[(i * 3 + j) % 3])
    o.tubo([(-.074, .042, .014), (.074, .042, .014)], .0042, "metal", 8, M_ORO)
    for s in (-1, 1):
        with o.en(s * .0045, .046, .0140):
            o.esfera(.0050, "brillo", 12, 7, "#1f3f8a" if s < 0 else "#eef0f0")


@pieza("caja_relojes", "el cargador de relojes", "Da vueltas despacito para que el automático no se duerma.", "vestidor", gracia="rueda", mano="pie")
def caja_relojes(o):
    marco_abierto(o, .096, .090, .092, .006, "madera_obj", EBANO); losa(o, -.047, .047, -.044, .044, 0, .005, "madera_obj", EBANO); bisel_z = .092
    with o.en(0, 0, bisel_z):
        bisel(o, .098, .092, .006, "madera_obj", EBANO, r=.003, b=.0015)
    losa(o, -.0425, .0425, -.0400, -.0385, .004, .090, "terciopelo", "#2a2a2e")
    with o.en(0, -.0405, .047, rx=90):
        o.revolucion([(.034, 0), (.0350, .0010), (.0355, .0040), (.0330, .0052), (.0320, .0040)], "metal", 34, M_ORO)
        with parte(o, "gira", (0, 0, 0), (0, 0, 1)):
            o.revolucion([(.0320, .0030), (.0300, .0040), (0, .0040)], "terciopelo", 30, "#e6dac6"); o.revolucion([(.0165, .0050), (.0178, .0070), (.0172, .0095), (.0155, .0100)], "metal", 30, M_PLATA)
            with o.en(0, 0, .0094):
                o.extrusion(circulo(.0156, 28), .0002, IMP, None, uv=ATLAS.uv("car_marea"))
            for s in (-1, 1):
                losa(o, -.0085, .0085, *sorted((s * .0160, s * .0305)), .0044, .0072, "cuero", "#4a2412", r=.0012)
