# RLR · Isla La Encantada — Ricardo López Reyero
# Familia CAJÓN · la ropa que se dobla y se enrolla: lino, seda, piel. Se genera con ../fabrica_objetos.py --familia cajon
import math

from .cajon import *  # noqa: F401,F403  (el atlas, los colores y las formas de la familia)

_RLR = "Ricardo López Reyero"


def _botones(o, x, ys, z, col="#efe6d2", r=.0052):
    for y in ys:
        with o.en(x, y, z):
            o.revolucion([(r, 0), (r, .0010), (r * .8, .0018), (0, .0015)], "brillo", 10, col)


def _cuello(o, y, z, col, mat="textil", w=.062, alto=.017):
    """Cuello de camisa doblada: la banda en herradura y las dos puntas que caen al frente."""
    def banda(u, v):
        a = math.radians(-30 + 240 * u); return (w * math.cos(a) * (1 - .06 * v), y + .034 * math.sin(a) * (1 - .10 * v), z + alto * v * (1 - .25 * max(0, -math.sin(a))))
    o.rejilla(banda, 22, 2, mat, col); o.rejilla(lambda u, v: (banda(u, 1)[0] * (1 + .10 * v), y + (banda(u, 1)[1] - y) * (1 + .22 * v), banda(u, 1)[2] - alto * .92 * v + .0022 * math.sin(PI * v)), 22, 3, mat, col)
    for s in (-1, 1):
        o.malla([(s * .004, y - .022, z + alto * .80), (s * .056, y - .020, z + alto * .55), (s * .046, y - .062, z + .0025), (s * .012, y - .040, z + .0060)], [(0, 3, 2), (0, 2, 1)] if s > 0 else [(0, 2, 3), (0, 1, 2)], mat, mezcla(col, "#ffffff", .10))
    o.malla([(-.050, y + .004, z + .0010), (.050, y + .004, z + .0010), (0, y - .030, z + .0010)], [(0, 2, 1)], mat, mezcla(col, "#2a2420", .30))


@pieza("camisa_doblada", "", "Lino lavado al sol y doblado con regla. La arruga que tenga es suya, no de la camisa.", "clóset",
       {"blanca": ("la camisa de lino blanca", ("#f3efe5", None)), "azul": ("la camisa de lino azul cielo", ("#a9c3d6", None)), "rayas": ("la camisa de rayas marineras", ("#eef0ee", "#2f4a6a")), "arena": ("la camisa de lino arena", ("#cdb792", None))})
def camisa_doblada(o, d):
    c, r = d; w, l, h = .235, .315, .034
    tela(o, w, l, h, c, "textil", 3, arruga=.0016, semilla=len(c) + int(c[1:3], 16)); z = h * .99
    if r:
        for i in range(11):
            if abs(i - 5) > 0:
                with o.en(-.100 + i * .020, -.012, z + .0018):
                    o.lamina(.0042, l - .034, "textil", r)
    losa(o, -.011, .011, -l / 2 + .010, l / 2 - .066, z - .0006, z + .0010, "textil", mezcla(c, "#ffffff", .22), r=.0004); _botones(o, 0, [-.120, -.068, -.016, .036], z + .0010)
    _cuello(o, l / 2 - .046, z - .001, c); losa(o, .040, .092, -.010, .046, z - .0004, z + .0009, "textil", mezcla(c, "#ffffff", .08), r=.0004)


@pieza("pareo_doblado", "", "Algodón de la India teñido en la isla: falda, vestido, toalla o vela de emergencia.", "clóset",
       {"mar": ("el pareo de olas", ("#e9f1ee", "#1f7f8c", "#0f4f66")), "sol": ("el pareo de sol", ("#f7e3b8", "#e0703a", "#b8402f"))})
def pareo_doblado(o, d):
    a, b, c = d; w, l, h = .220, .250, .022; tela(o, w, l, h, a, "seda", 3, arruga=.0014, semilla=9); z = h
    for k in range(9):
        y = -l / 2 + .022 + k * .0255
        o.rejilla(lambda u, v: ((u - .5) * (w - .014), y + .0052 * math.sin(u * 5 * PI + k) + (v - .5) * (.012 if k % 3 else .005), z + .0008), 30, 1, "seda", b if k % 3 else c)
    for i in range(20):
        with o.en(-w / 2 + .008 + i * .0107, -l / 2 - .002, .0010, rz=4 * math.sin(i * 3)):
            o.tubo([(0, 0, .002), (0, -.012, .0004)], .0010, "seda", 4, b)


def _espiral(r0, r1, vueltas, n):
    return [((r0 + (r1 - r0) * t) * math.cos(t * vueltas * 2 * PI), (r0 + (r1 - r0) * t) * math.sin(t * vueltas * 2 * PI)) for t in [i / n for i in range(n + 1)]]


@pieza("corbata", "", "Seda de siete dobleces. Para la única cena en que hace falta… o para quitársela.", "clóset",
       {"vino": ("la corbata vino", ("#5e1426", "#d9b36a", 0)), "marino": ("la corbata azul de anclas", ("#1a2c4c", "#e8e2d0", 1)), "verde": ("la corbata verde palma", ("#1f4a3a", "#cfe0a8", 0)), "plata": ("la corbata gris perla", ("#a9abb0", "#5a5e66", 1))})
def corbata(o, d):
    c, p, k = d; H = .050; E = _espiral(.0050, .0300, 4.2, 74)
    o.rejilla(lambda u, v: (*E[min(74, round(u * 74))], v * H), 74, 1, "seda", c); o.rejilla(lambda u, v: (E[min(74, round(u * 74))][0] * (1 - .05), E[min(74, round(u * 74))][1] * (1 - .05), .0006 + v * (H - .0012)), 74, 1, "seda", mezcla(c, "#000000", .25))
    for z in (H, 0.0):
        o.rejilla(lambda u, v: (E[min(74, round(u * 74))][0] * (.95 + .05 * v), E[min(74, round(u * 74))][1] * (.95 + .05 * v), z), 74, 1, "seda", mezcla(c, "#ffffff", .10))
    for z in (H - .0035, .0035):                                   # la entretela llena los huecos: no se ve al otro lado
        with o.en(0, 0, z):
            o.extrusion(circulo(.0276, 30), .0002, "seda", mezcla(c, "#000000", .55))
    for i in range(26):
        t = 1 - i * .0112; a = t * 4.2 * 2 * PI; r = .005 + .025 * t + .0004
        for q in range(3):
            with o.en(r * math.cos(a), r * math.sin(a), .010 + q * .015 + (.0075 if i % 2 else 0) - .002, rz=math.degrees(a) + 90, rx=90):
                o.lamina(.0024 if k else .0030, .0024 if k else .0048, "seda", p) if k else o.malla([(-.0015, -.0024, 0), (0, -.0034, 0), (.0015, .0024, 0), (0, .0034, 0)], [(0, 1, 2), (0, 2, 3)], "seda", p)
    a0 = E[-1]; o.malla([(a0[0], a0[1], 0), (a0[0], a0[1], H), (a0[0] + .001, a0[1] + .016, H * .5)], [(0, 2, 1)], "seda", c)


@pieza("panuelos_bolsillo", "los pañuelos de bolsillo", "Tres linos con la orilla enrollada a mano. Uno para lucir, uno para prestar y uno para secar una lágrima.", "clóset")
def panuelos_bolsillo(o):
    for i, (c, f) in enumerate((("#f4f0e6", "#2f4a6a"), ("#e6b7a2", "#8a3a30"), ("#8fa7a0", "#f4f0e6"))):
        with o.en(-.062 + i * .062, .004 * (i % 2), 0, rz=(-3, 2, -1)[i]):
            o.mullido(.056, .100, .0070, "textil", c, r=.0030, n=(3, 4, 1), arruga=.0006, semilla=i)
            for s in (-1, 1):
                losa(o, *sorted((s * .0262, s * .0238)), -.046, .046, .0070, .0076, "textil", f)
            with o.en(.013, -.034, .0080):
                o.tubo(curva([(-.004, -.005, 0), (-.001, .005, 0), (.002, -.003, 0), (.005, .006, 0)], 3), .0006, "seda", 4, f)


@pieza("mancuernillas", "", "Se ponen en pareja y se pierden de una en una. Aquí vienen las dos.", "clóset", {"ancla": ("las mancuernillas de lapislázuli", ("#1f3f8a", M_ORO)), "nacar": ("las mancuernillas de nácar", ("#efe8e2", M_PLATA))})
def mancuernillas(o, d):
    c, m = d; z = estuche(o, .068, .056, .032, "cuero", MARINO if m == M_ORO else "#6a2430", "#f0e8dc", tapa=.42, ang=108, r=.006)
    for s in (-1, 1):
        with o.en(s * .0145, .002, z + .001, rx=14):
            o.revolucion([(0, 0), (.0062, 0), (.0066, .001), (.0030, .003), (.0022, .008)], "metal", 14, m); o.revolucion([(.0070, .0080), (.0088, .0090), (.0092, .0110), (.0082, .0126), (.0078, .0122)], "metal", 22, m); o.revolucion([(.0079, .0122), (.0050, .0134), (0, .0138)], "brillo", 20, c)


@pieza("cinturon", "", "Piel que se va poniendo mejor con los años. Como los buenos.", "clóset", {"cafe": ("el cinturón de piel café", ("#6a3a1e", M_ORO)), "negro": ("el cinturón negro de gala", ("#1c1a1a", M_PLATA)), "trenzado": ("el cinturón trenzado", ("#b98a52", M_BRONCE))})
def cinturon(o, d):
    c, m = d; H = .034; N = 90; E = _espiral(.0150, .0470, 3.3, N); tr = m == M_BRONCE
    f = lambda k, e: tuple(np.array(E[k]) * (1 + e / max(.001, math.hypot(*E[k]))))
    for e, col in ((.0014, c), (-.0014, mezcla(c, "#d9b88a", .35))):
        o.rejilla(lambda u, v, e=e: (*f(min(N, round(u * N)), e + (.0010 * math.sin(u * N * 1.6 + v * 9) if tr else 0)), v * H), N, 4 if tr else 1, "cuero", col)
    for z in (0, H):
        o.rejilla(lambda u, v: (*f(min(N, round(u * N)), -.0014 + .0028 * v), z), N, 1, "cuero", mezcla(c, "#000000", .3))
    x, y = E[-1]; an = math.degrees(math.atan2(y, x)) + 90
    with o.en(x, y, H / 2, rz=an):
        with o.en(.014, -.0008, 0, rx=90):
            P = rect_redondo(.036, .044, .005, 3); o.tubo([(a, b, 0) for a, b in P], .0024, "metal", 7, m, cerrado=True); o.tubo([(-.016, 0, .0005), (.017, 0, .0034)], .0018, "metal", 6, m)


@pieza("banador", "", "Seca en lo que se piensa el siguiente chapuzón.", "clóset", {"palmas": ("el traje de baño de palmas", ("#1f5a5c", "#7fc0a4")), "coral": ("el traje de baño coral", ("#d8553c", "#f6d9b8")), "rayado": ("el traje de baño a rayas", ("#f1ece0", "#2a4a7a"))})
def traje_bano(o, d):
    a, b = d; w, l, h = .200, .165, .026; tela(o, w, l, h, a, "satinado", 2, arruga=.0018, semilla=int(a[1:3], 16)); z = h * .985
    if b == "#2a4a7a":
        for i in range(8):
            with o.en(-.0875 + i * .025, -.012, z + .0019):
                o.lamina(.0095, l - .036, "satinado", b)
    else:
        import random
        g = random.Random(5)
        for i in range(9):
            with o.en(-.075 + (i % 3) * .072 + g.uniform(-.008, .008), -.054 + (i // 3) * .046 + g.uniform(-.004, .004), z + .0019, rz=g.uniform(-50, 50)):
                for k in range(-3, 4):
                    t = k * .42; o.malla([(0, -.006, 0), (.018 * math.sin(t) + .0024 * math.cos(t), .015 * math.cos(t) - .0024 * math.sin(t), 0), (.021 * math.sin(t), .018 * math.cos(t), 0), (.018 * math.sin(t) - .0024 * math.cos(t), .015 * math.cos(t) + .0024 * math.sin(t), 0)], [(0, 1, 2), (0, 2, 3)], "satinado", b)
    losa(o, -w / 2 + .003, w / 2 - .003, l / 2 - .024, l / 2 - .003, z - .0004, z + .0016, "satinado", mezcla(a, "#000000", .15), r=.0006)
    for s in (-1, 1):
        o.tubo(curva([(s * .006, l / 2 - .013, z + .0020), (s * .020, l / 2 - .034, z + .0016), (s * .012, l / 2 - .062, z + .0014), (s * .017, l / 2 - .076, z + .0014)], 4), .0015, "textil", 5, "#f6f1e4")


@pieza("bikini", "", "Doblado chiquito, como los secretos.", "clóset", {"negro": ("el bikini negro con aro dorado", ("#1c1d22", M_ORO)), "terracota": ("el bikini terracota", ("#b5563a", M_ORO))})
def bikini(o, d):
    c, m = d
    for s in (-1, 1):
        o.rejilla(lambda u, v: (s * (.010 + .078 * u), .030 - .050 * v * (1 - .55 * abs(u - .45)) + .030 * math.sin(PI * u) * (1 - v), .003 + .016 * math.sin(PI * u) * math.sin(PI * (.15 + .75 * v))), 9, 7, "satinado", c)
        o.tubo(curva([(s * .050, .060, .006), (s * .070, .085, .002), (s * .030, .098, .002), (s * .010, .088, .003)], 5), .0016, "satinado", 5, c); o.tubo(curva([(s * .088, .014, .003), (s * .108, .000, .002), (s * .098, -.018, .002)], 4), .0016, "satinado", 5, c)
    with o.en(0, .012, .0050):
        o.tubo([(.0095 * math.cos(a), .0095 * math.sin(a), 0) for a in [2 * PI * i / 20 for i in range(20)]], .0017, "metal", 6, m, cerrado=True)
    with o.en(0, -.052, 0):
        def forma(P):
            P = P.copy(); P[:, 0] *= 1 - .45 * (.5 - P[:, 1] / .066).clip(0, 1); return P
        o.mullido(.150, .066, .010, "satinado", c, r=.0045, n=(8, 5, 1), arruga=.0010, infla=.001, forma=forma)
        for s in (-1, 1):
            o.tubo([(s * .066 + .0060 * math.cos(a), .022 + .0060 * math.sin(a), .0112) for a in [2 * PI * i / 16 for i in range(16)]], .0012, "metal", 5, m, cerrado=True)


@pieza("sueter_cachemira", "", "Para cuando baja el fresco del volcán y nadie quiere irse de la terraza.", "clóset", {"avena": ("el suéter de cachemira avena", "#d3bf9d"), "marino": ("el suéter de cachemira marino", "#26344e")})
def sueter_cachemira(o, c):
    w, l, h = .250, .290, .052; tela(o, w, l, h, c, "rizo", 2, arruga=.0026, semilla=4); z = h
    o.tubo([(.052 * math.cos(a), l / 2 - .054 + .030 * math.sin(a), z + .0030 + .0035 * math.sin(a)) for a in [2 * PI * i / 30 for i in range(30)]], .0062, "rizo", 7, mezcla(c, "#000000", .08), cerrado=True, aplasta=.7); o.malla([(0, l / 2 - .054, z + .0012)] + [(.048 * math.cos(a), l / 2 - .054 + .026 * math.sin(a), z + .0014) for a in [2 * PI * i / 18 for i in range(18)]], [(0, i + 1, (i + 1) % 18 + 1) for i in range(18)], "rizo", mezcla(c, "#000000", .35))
    for k in range(3):
        x = (-1, 0, 1)[k] * .040
        for s in (0, PI):
            o.tubo([(x + .0075 * math.sin(t * 5 * PI + s), -l / 2 + .012 + t * .150, z + .0010 + .0028 * math.cos(t * 5 * PI + s + PI / 2)) for t in [i / 20 for i in range(21)]], .0048, "rizo", 5, c)


@pieza("pijama_seda", "", "Con ribete y con moño. Uno se siente en película apenas la desdobla.", "clóset", {"marfil": ("la pijama de seda marfil", ("#efe4cc", "#23344e")), "noche": ("la pijama de seda noche", ("#1f2e4c", "#e8d6ac"))})
def pijama_seda(o, d):
    c, r = d; w, l, h = .225, .270, .034; tela(o, w, l, h, c, "seda", 3, arruga=.0022, semilla=6); z = h
    for s in (-1, 1):
        o.malla([(s * .005, l / 2 - .100, z + .0022), (s * .060, l / 2 - .034, z + .0024), (s * .048, l / 2 - .010, z + .0050), (s * .022, l / 2 - .008, z + .0070)], [(0, 1, 2), (0, 2, 3)] if s > 0 else [(0, 2, 1), (0, 3, 2)], "seda", mezcla(c, "#ffffff", .10))
        o.tubo([(s * .005, l / 2 - .100, z + .0026), (s * .060, l / 2 - .034, z + .0028), (s * .048, l / 2 - .010, z + .0054)], .0010, "seda", 5, r)
    losa(o, -w / 2 - .0008, w / 2 + .0008, -.052, -.030, z + .0010, z + .0018, "seda", r)
    for s in (-1, 1):
        losa(o, *sorted((s * (w / 2 + .0002), s * (w / 2 + .0011))), -.052, -.030, 0, z + .0018, "seda", r)
    with o.en(0, -.041, 0):
        monio(o, .074, r, z=z + .0016)
    _botones(o, 0, [.004], z + .0014, r, .0045)


@pieza("calcetines_hilo", "los calcetines de hilo de Escocia", "Dos pares hechos rollito: uno serio y uno que no tanto.", "clóset")
def calcetines_hilo(o):
    for i, (c, k) in enumerate((("#23344e", "#d9b36a"), ("#7a2a34", "#f0e2c8"))):
        with o.en(0, -.034 + i * .068, 0):
            o.mullido(.096, .060, .046, "textil", c, r=.021, n=(6, 5, 4), arruga=.0016, semilla=i, infla=.003)
            for q in range(5):
                x = -.034 + q * .017; o.rejilla(lambda u, v: (x + (v - .5) * .0042, .0336 * math.cos(PI * (.06 + .88 * u)), .0238 + .0282 * math.sin(PI * (.06 + .88 * u))), 14, 1, "textil", k, voltea=True)


_MASC = {"arrecife": ("la mascada «Arrecife»", ("#f3e9d2", "#1f7f8c", "#e0603c")), "jardin": ("la mascada «Jardín de noche»", ("#1d2a44", "#d98a9a", "#d9b36a")), "volcan": ("la mascada «Volcán»", ("#e8c9a0", "#8a2a24", "#2a2422")), "palma": ("la mascada «Palma real»", ("#eef0e0", "#2f6a4a", "#d9a03a"))}


def _mascada(k, a, b, c):
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill=b); d.rectangle([w * .06, h * .06, w * .94, h * .94], fill=c); d.rectangle([w * .08, h * .08, w * .92, h * .92], fill=a); m = w / 2
        if k in ("arrecife", "volcan"):
            for i in range(24):
                t = i * PI / 12; d.polygon([(m + math.cos(t) * w * .12, m + math.sin(t) * w * .12), (m + math.cos(t - .10) * w * .33, m + math.sin(t - .10) * w * .33), (m + math.cos(t) * w * .39, m + math.sin(t) * w * .39), (m + math.cos(t + .10) * w * .33, m + math.sin(t + .10) * w * .33)], fill=b if i % 2 else c)
            d.ellipse([m - w * .14, m - w * .14, m + w * .14, m + w * .14], fill=a, outline=c, width=3); volcan(d, m, m, w * .11, b)
        else:
            for i in range(5):
                for j in range(5):
                    x, y = w * (.16 + .17 * i), h * (.16 + .17 * j); q = b if (i + j) % 2 else c
                    for p in range(5):
                        t = p * 1.257 + i; r = w * .032; d.ellipse([x + math.cos(t) * r - r * .8, y + math.sin(t) * r - r * .8, x + math.cos(t) * r + r * .8, y + math.sin(t) * r + r * .8], fill=q)
                    d.ellipse([x - w * .016, y - w * .016, x + w * .016, y + w * .016], fill=a)
    return pinta


for _k, (_n, (_a, _b, _c)) in _MASC.items():
    celda(f"masc_{_k}", 150, 150, _mascada(_k, _a, _b, _c))


@pieza("mascada", "", "Seda pintada a mano de noventa por noventa. En el cuello, en el pelo o amarrada a la bolsa.", "vestidor", _MASC)
def mascada(o, d):
    k = next(i for i, v in _MASC.items() if v[1] is d); u0, v0, u1, v1 = ATLAS.uv(f"masc_{k}"); m = (u0 + u1) / 2; n = (v0 + v1) / 2
    for i in range(3):
        with o.en(0, 0, i * .0042, rz=(1.2, -1, .4)[i]):
            o.mullido(.158 - .002 * i, .158 - .002 * i, .0044, "seda", d[1], r=.0020, n=(4, 4, 1), infla=0.0, arruga=.0006, semilla=i + len(k))
    with o.en(0, 0, .0146):
        o.lamina(.150, .150, IMP, None, (u0, v0, u1, v1), 8, 8, lambda x, y: .0006 * math.sin(x * 60 + 1) * math.cos(y * 50) - .0008 * (max(abs(x), abs(y)) / .075) ** 6)
    o.malla([(.079, .079, .0133), (.020, .079, .0148), (.079, .020, .0148), (.046, .046, .0172)], [(0, 1, 3), (0, 3, 2)], "seda", d[2]); o.malla([(.020, .079, .0148), (.079, .020, .0148), (.030, .030, .0166), (.046, .046, .0172)], [(0, 2, 3), (2, 1, 3)], "seda", mezcla(d[0], "#ffffff", .3))


@pieza("monio_gala", "el moño de gala", "Terciopelo negro y para amarrar de verdad. Hay instrucciones… y hay espejo.", "clóset")
def monio_gala(o):
    z = estuche(o, .140, .078, .030, "papel", "#23242a", "#f0e6d4", tapa=.40, ang=108, forro_mat="seda", bot=False)
    with o.en(0, 0, z + .001):
        for s in (-1, 1):
            def forma(P):
                P = P.copy(); k = (s * P[:, 0] / .050 + .5).clip(0, 1); P[:, 1] *= .42 + .58 * k ** .8; P[:, 2] *= .55 + .45 * k; return P
            with o.en(s * .027, 0, 0):
                o.mullido(.050, .040, .012, "terciopelo", "#191a20", r=.004, n=(5, 4, 1), infla=.001, forma=forma)
        o.mullido(.015, .019, .0145, "terciopelo", "#23242c", r=.004, n=(2, 2, 1), infla=.001)


@pieza("saquitos_lavanda", "los saquitos de lavanda", "Lavanda del jardín alto. Para que la ropa sueñe bonito y las polillas se vayan de viaje.", "clóset")
def saquitos_lavanda(o):
    for i, (x, y, c) in enumerate(((-.032, .008, "#b9a9cf"), (.032, .000, "#efe6d6"))):
        with o.en(x, y, 0, rz=(-10, 8)[i]):
            def forma(P):
                P = P.copy(); k = (P[:, 1] / .078 + .5).clip(0, 1); q = np.exp(-((k - .74) / .07) ** 2); P[:, 0] *= 1 - .60 * q; P[:, 2] *= 1 - .45 * q; return P
            o.mullido(.056, .078, .026, "textil", c, r=.012, n=(6, 8, 2), arruga=.0014, infla=.002, semilla=i, forma=forma)
            with o.en(0, .0190, .0205):
                monio(o, .040, "#6a4a8a" if i else "#f4ecda")
            for q in range(3):
                o.tubo([(-.004 + q * .004, .014, .024), (-.010 + q * .010, -.004, .0275), (-.012 + q * .012, -.012, .0265)], .0006, "mate", 4, "#6a7a4a")
                for e in range(4):
                    with o.en(-.0105 + q * .0105 + .0006 * e, -.004 - e * .0030, .0262):
                        o.esfera(.0017, "mate", 6, 4, "#7a5aa8")


@pieza("calzador_cuerno", "el calzador de cuerno", "Convierte ponerse los zapatos en un gesto elegante.", "clóset")
def calzador(o):
    o.rejilla(lambda u, v: ((u - .5) * (.036 - .018 * math.sin(PI * min(1, v * .72)) - .004 * (v > .95)), -.090 + .165 * v, .0030 + .0075 * (1 - math.cos(PI * (u - .5))) * -1 * (1 - v * .7) + .0075 + .006 * v), 10, 14, "brillo", lambda P: np.outer(np.ones(len(P)), [.72, .52, .30]) * (1 + .22 * np.sin(P[:, 1:2] * 70 + P[:, 0:1] * 60)))
    with o.en(0, .070, .0126):
        o.tubo([(.0055 * math.cos(a), .0075 + .0055 * math.sin(a), 0) for a in [2 * PI * i / 14 for i in range(14)]], .0009, "metal", 5, M_ORO, cerrado=True)
    o.tubo(curva([(0, .082, .0126), (.010, .092, .006), (.004, .106, .003), (-.006, .112, .003)], 4), .0013, "cuero", 5, CUERO)


@pieza("cepillo_saco", "el cepillo de ropa", "Cerda natural y lomo de nogal. Tres pasadas y el saco vuelve a creer en sí mismo.", "clóset")
def cepillo_ropa(o):
    with o.en(0, 0, .0140):
        P = curva([(-.084, -.004), (-.070, -.021), (0, -.0245), (.070, -.021), (.084, -.004), (.084, .004), (.070, .021), (0, .0245), (-.070, .021), (-.084, .004)], 3, cerrada=True); o.extrusion(P, .017, "madera_obj", NOGAL, bisel=.006, fondo=True)
    for i in range(17):
        for j in range(5):
            x, y = -.072 + i * .009, -.0145 + j * .00725
            with o.en(x, y, 0):
                o.revolucion([(.0020, 0), (.0027, .0148)], "mate", 5, "#2a1d14" if j not in (2,) else "#d9c39a", suave=80)
    with o.en(0, 0, .0311):
        o.extrusion(circulo(.0085, 18), .0002, "metal", M_ORO)


@pieza("kimono_seda", "el kimono de seda", "Cae como agua. Para el café de las siete en la terraza, sin haber prometido nada a nadie.", "clóset")
def kimono_seda(o):
    w, l, h = .240, .300, .036; tela(o, w, l, h, "#9fb8ae", "seda", 3, arruga=.0024, semilla=12); z = h
    for s in (-1, 1):
        o.malla([(s * .001, -.030, z + .0020), (s * .024, -.040, z + .0020), (s * .064, l / 2 - .012, z + .0022), (s * .038, l / 2 - .006, z + .0030)], [(0, 1, 2), (0, 2, 3)] if s > 0 else [(0, 2, 1), (0, 3, 2)], "seda", "#28405a")
    import random
    g = random.Random(2)
    for i in range(7):
        x, y = ((-.080, -.090), (.075, -.110), (.090, .010), (-.092, .040), (.020, -.095), (-.040, -.120), (.088, .100))[i]
        with o.en(x, y, z + .0012, rz=g.uniform(0, 70)):
            for p in range(5):
                a = p * 1.2566; o.malla([(0, 0, .0006), (.0085 * math.cos(a - .45), .0085 * math.sin(a - .45), .0004), (.0125 * math.cos(a), .0125 * math.sin(a), .0003), (.0085 * math.cos(a + .45), .0085 * math.sin(a + .45), .0004)], [(0, 1, 2), (0, 2, 3)], "seda", ("#f3dfd8", "#e6a8a0")[i % 2])
            with o.en(0, 0, .0007):
                o.lamina(.0036, .0036, "seda", "#d9b36a")
    losa(o, -w / 2 - .0006, w / 2 + .0006, -.075, -.055, z + .0012, z + .0021, "seda", "#28405a")


@pieza("guayabera_doblada", "", "Alforzas cosidas en la costa y cuatro bolsas, por si trae sueños sueltos.", "clóset", {"blanca": ("la guayabera blanca", "#f4f0e6"), "menta": ("la guayabera menta", "#bcd3c4")})
def guayabera_doblada(o, c):
    w, l, h = .240, .320, .036; tela(o, w, l, h, c, "textil", 3, arruga=.0014, semilla=3); z = h * .99
    for s in (-1, 1):
        for k in range(6):
            x = s * (.030 + k * .0072); o.tubo([(x, -l / 2 + .012, z + .0006), (x, l / 2 - .072, z + .0006)], .0010, "textil", 4, mezcla(c, "#ffffff", .15))
        losa(o, *sorted((s * .074, s * .112)), -.020, .034, z - .0002, z + .0012, "textil", mezcla(c, "#ffffff", .12), r=.0005); losa(o, *sorted((s * .074, s * .112)), .024, .036, z + .0010, z + .0022, "textil", mezcla(c, "#ffffff", .20), r=.0005); _botones(o, s * .093, [.028], z + .0022, r=.0040)
    losa(o, -.0085, .0085, -l / 2 + .010, l / 2 - .066, z - .0006, z + .0010, "textil", mezcla(c, "#ffffff", .25), r=.0004); _botones(o, 0, [-.128, -.082, -.036, .010, .056], z + .0010, r=.0044); _cuello(o, l / 2 - .046, z - .001, c)


@pieza("alpargatas", "las alpargatas de lona", "Suela de yute y lona color coral. Saben el camino a la playa solas.", "clóset")
def alpargatas(o):
    for s in (-1, 1):
        with o.en(s * .047, 0, 0, rz=-s * 2):
            P = curva([(0, -.128), (.030, -.112), (.034, -.040), (.028, .020), (.033, .080), (.018, .124), (0, .130), (-.018, .124), (-.031, .080), (-.026, .020), (-.033, -.040), (-.030, -.112)], 2, cerrada=True); P = [(x * 1.10, y) for x, y in P]
            o.extrusion(P, .016, "mimbre", "#d9b97a", bisel=.003, fondo=True)
            def f(u, v):
                a = PI * u; y0 = -.122 + .108 * v; w = .036 * (1 - .75 * (1 - v) ** 3); return (w * math.cos(a), y0, .015 + (.030 + .008 * v) * math.sin(a) ** .8 * (1 - (1 - v) ** 3 * .9))
            o.rejilla(f, 12, 8, "textil", "#d9604a", voltea=False); o.rejilla(lambda u, v: ((.034 + .002 * v) * math.cos(PI + PI * u) * 1.0, .084 - .042 * math.sin(PI + PI * u) * 1 * 1.0, .015 + .036 * v), 14, 2, "textil", "#d9604a")
            for q in (-1, 1):
                o.rejilla(lambda u, v: (q * (.0365 - .002 * math.sin(PI * u)), -.016 + .102 * u, .015 + v * (.026 + .010 * u)), 5, 1, "textil", "#d9604a")
            with o.en(0, .02, .0162):
                o.extrusion([(x * .86, y * .92 - .02) for x, y in P], .0004, "textil", "#efe2c4")


@pieza("bolsa_zapatos", "la bolsa para zapatos", "Algodón grueso con jareta: la arena se queda adentro y el vestido lo agradece.", "clóset")
def bolsa_zapatos(o):
    def forma(P):
        P = P.copy(); k = (P[:, 1] / .240 + .5).clip(0, 1); q = np.exp(-((k - .86) / .05) ** 2); P[:, 0] *= 1 - .22 * q; P[:, 2] *= 1 - .3 * q; return P
    o.mullido(.180, .240, .030, "textil", "#d8c8a6", r=.012, n=(8, 10, 2), arruga=.0024, infla=.004, semilla=5, forma=forma)
    o.tubo(curva([(-.075, .086, .026), (0, .088, .034), (.075, .086, .026), (.092, .060, .012), (.080, .030, .010)], 5), .0024, "textil", 6, "#23344e")
    with o.en(0, -.022, .0368):
        o.lamina(.070, .070, IMP, None, ATLAS.uv("sello_oro"))


@pieza("panama_plegable", "el sombrero que se enrolla", "Palma tan fina que cabe en un puño. Se sacude y recuerda su forma.", "clóset")
def panama_plegable(o):
    def f(u, v):
        a = 2 * PI * u; r = .118 * v if v > .52 else .118 * .52; z = .0045 + (.010 + .009 * math.cos(2 * a)) * max(0, v - .5) * 2 if v > .52 else .0045 + .060 * min(1, (.52 - v) / .30); r = r if v > .22 else .118 * .52 * (v / .22) ** .7 * .9 + .002
        z -= .010 * math.exp(-((math.cos(a)) / .30) ** 2) * (v < .22) * (1 - v / .22); return (r * math.cos(a) * .92, r * math.sin(a) * 1.08, max(.0012, z))
    o.rejilla(f, 36, 16, "mimbre", "#e9d9b0", voltea=True); o.rejilla(lambda u, v: (.0565 * 1.03 * math.cos(2 * PI * u), .0665 * 1.03 * math.sin(2 * PI * u), .006 + .018 * v), 34, 1, "seda", "#23242a", voltea=False)
