# RLR · Isla La Encantada — Ricardo López Reyero
# De la parrilla: hamburguesa, cortes, costillas y lo que va en pan. No se corre: lo recorre fabrica.py.
import math
import numpy as np
from masa import *  # noqa: F401,F403
from despensa import *  # noqa: F401,F403
from despensa import g, guarda, pol, rad
from receta import platillo

_RLR = "Ricardo López Reyero"


def ovala(f, sx=1.07, sy=.965): return lambda P: f(P / np.array([sx, sy, 1], F)) * .965


def pan_piel(z0, h, k=0):
    """Brioche: cobrizo arriba, dorado a media altura, claro abajo (se lee el radio de la celda «bollo»)."""
    def uv(P, N): a = np.arctan2(P[:, 1], P[:, 0]); t = np.clip((P[:, 2] - z0) / h, 0, 1); r = np.sqrt(np.clip(1 - t, 0, 1)) * .98; return np.stack([.5 + .5 * r * np.cos(a), .5 + .5 * r * np.sin(a)], 1)
    return Piel("bollo", uv, jugo=lambda P, N: .75 * np.clip((P[:, 2] - z0) / h * 1.5, 0, 1) * (.75 + .5 * nubes(P, 60, 2, k)))


MOLIDO = dict(det=lambda P: .0022 * (.75 - bolitas(P + .002 * nubes(P, 300, 2)[..., None], 210)) + .0009 * nubes(P, 480, 2), amp=.0026)


def carne(p, z, quita, r=.054, h=.021, k=0, tris=3400):
    """Medallón: costra tostada por fuera, molido rosado por dentro, jugo que asoma en el corte."""
    f0 = ovala(disco(r, h, .0085, onda=lambda A: .0016 * np.sin(A * 3 + k) + .0011 * np.sin(A * 7 + 2) + .0008 * np.sin(A * 11))); f = lambda P: f0(P - np.array([0, 0, z], F)); f_l = f
    def centro(P, N): t = np.clip(-f_l(P.astype(F)) / .0085 + .14 * nubes(P, 260, 2, 4), 0, 1); return np.stack([np.interp(t, [0, .18, .5, 1], [.62, .84, 1.0, 1.0]), np.interp(t, [0, .18, .5, 1], [.50, .74, .92, .84]), np.interp(t, [0, .18, .5, 1], [.40, .62, .84, .78])], 1)
    return p.solido(f, ([-r * 1.12, -r * 1.05, z], [r * 1.12, r * 1.05, z + h]), .00125, Piel("costra", m=.062, tinte=varia("#ffffff", "#ffe6cc", "#ffd8b8", f=45, k=k), jugo=moja(.15, .95, 95, k + 2)), tris, Piel("molido", m=.034, tinte=centro, jugo=moja(.35, 1.0, 180, 8)), quita, error=.012, det_corte=lambda P: .0014 * (.7 - bolitas(P, 260, 3)), **MOLIDO), f


def queso(p, f, ztapa, quita, k=0, tinte="#ffa216", cae=.011, tris=900, r=.054):
    """Rebanada derretida: envuelve lo de abajo, cuelga más en las cuatro puntas y termina en gota."""
    def capa(P):
        a = np.arctan2(P[..., 1], P[..., 0]) + .5; d = f(P); borde = ztapa - cae * (.35 + .75 * np.abs(np.cos(2 * a)) ** 3 + .30 * np.sin(a * 5 + k) * np.abs(np.sin(a * 3))); c = np.abs(d - .0012) - .0016; b = (borde - P[..., 2]) * .8; h = np.clip(.5 + .5 * (c - b) / .0018, 0, 1); return b * (1 - h) + c * h + .0018 * h * (1 - h)
    return p.solido(capa, ([-r * 1.2, -r * 1.12, ztapa - .024], [r * 1.2, r * 1.12, ztapa + .005]), .0013, Piel("queso", m=.05, tinte=tinte, jugo=.55), tris, Piel("queso", m=.05, tinte="#ffb63e", jugo=.3), quita, error=.010, det=lambda P: .0005 * nubes(P, 90, 2, k), amp=.0006)


def salsa_en_orilla(p, z, r, quita, piel, k=0, chorros=((-105, .012), (-62, .007), (160, .008), (20, .006)), a0=0, a1=360, gordo=.0042, tris=700, sx=1.07):
    """Cátsup, mostaza o alioli: un cordón que se asoma entre capas y escurre en gotas gordas."""
    q = g(k); A = np.radians(np.linspace(a0, a1, 40)); R = r + .0022 * np.sin(A * 5 + k) + .0016 * np.sin(A * 9); c = np.stack([R * np.cos(A) * sx, R * np.sin(A) * .965, np.full(40, z) + .0009 * np.sin(A * 6 + k)], 1); partes = [tubo(c, gordo * (.78 + .30 * np.sin(A * 7 + k) ** 2))]
    for an, L in chorros: x, y = (r + .0030) * math.cos(rad(an)) * sx, (r + .0030) * math.sin(rad(an)) * .965; u = np.array([math.cos(rad(an)), math.sin(rad(an))]) * .0016; partes.append(tubo([(x, y, z), (x + u[0], y + u[1], z - L * .5), (x + u[0] * 1.2, y + u[1] * 1.2, z - L)], [gordo * .85, gordo * .52, gordo * .80]))
    m = r * sx + .012; bajo = max([L for _, L in chorros] + [0]) + .008; return p.solido(funde(.003, *partes), ([-m, -m, z - bajo], [m, m, z + .008]), .0014, piel, tris, piel, quita, error=.012)


CATSUP = Piel("lisa", m=.04, tinte="#cc1c0a", jugo=.75)
MOSTAZA = Piel("lisa", m=.04, tinte="#f6bc10", jugo=.7)
ALIOLI = Piel("crema", m=.05, tinte="#fff4d4", jugo=.6)


def hamburguesa(p, x, y, z, bocas=(), semillas=120):
    """La hamburguesa sola, ya armada, con lo mordido fuera."""
    h = Plato(); q = list(bocas) or None; miga = Piel("miga", m=.046, tinte="#fff0d6", jugo=.05)
    # pan de abajo
    f = ovala(disco(.0535, .0185, .0075, onda=lambda A: .0010 * np.sin(A * 2 + 1) + .0006 * np.sin(A * 5))); h.solido(f, ([-.061, -.056, 0], [.061, .056, .0185]), .0016, pan_piel(-.012, .046), 700, miga, q, det=lambda P: .0004 * nubes(P, 70, 2), amp=.0005, error=.01)
    salsa_en_orilla(h, .0195, .046, q, ALIOLI, 3, ((-128, .006), (-40, .005), (95, .006)), gordo=.0034, tris=420)
    lechuga(h, 5, 0, 0, .0215, -95, q, arco=235, r1=.0665, rizo=.0095); lechuga(h, 9, 0, 0, .0205, 80, q, arco=205, r1=.064, rizo=.0085, nu=84)
    _, fc = carne(h, .0235, q); queso(h, fc, .0445, q)
    # encima del queso: cátsup, jitomate, cebolla, pepinillo, mostaza
    salsa_en_orilla(h, .0480, .0505, q, CATSUP, 1, ((-104, .0165), (-84, .008), (-150, .010), (-34, .0125), (70, .009), (160, .012)), gordo=.0040, tris=900)
    for i, (dx, dy, dz, rx) in enumerate(((-.0170, -.012, .0480, 3), (.0175, .009, .0500, -4))):
        t = en(disco(.0355, .0066, .0011, onda=lambda A, i=i: .0008 * np.sin(A * 5 + i)), dx, dy, dz, rx, 0); h.solido(t, ([dx - .038, dy - .038, dz - .004], [dx + .038, dy + .038, dz + .011]), .0013, Piel("jitomate", "arriba", m=.0722, centro=(dx, dy), gira=i * 50, jugo=moja(.3, .7, 200, i)), 520, quita=q, error=.012)
    for i, (dx, dy, r, a) in enumerate(((.012, -.022, .026, 0), (-.018, .012, .030, 0), (.020, .010, .019, 0))):
        an = lambda P, r=r: np.hypot(np.hypot(P[..., 0], P[..., 1] / .94) - r, (P[..., 2] - .0015) * 1.5) - .0021; h.solido(en(an, dx, dy, .0560 + i * .0010, 2, -2), ([dx - r - .003, dy - r - .003, .053], [dx + r + .003, dy + r + .003, .063]), .0012, Piel("cebolla", uv=lambda P, N, dx=dx, dy=dy, r=r: np.stack([np.mod(np.arctan2(P[:, 1] - dy, P[:, 0] - dx), 1), np.clip(.5 + (np.hypot(P[:, 0] - dx, (P[:, 1] - dy) / .94) - r) / .0044, 0, 1)], 1), jugo=.7), 360, quita=q, error=.02)
    for i, (dx, dy) in enumerate(((-.030, -.030), (.034, -.026), (.004, .034), (-.006, -.036))): h.solido(en(disco(.0150, .0032, .0006, onda=lambda A: .0006 * np.sin(A * 12)), dx, dy, .0585 + .0007 * i, 6, 5 - 4 * i), ([dx - .017, dy - .017, .055], [dx + .017, dy + .017, .066]), .0011, Piel("pepino", "arriba", m=.0312, centro=(dx, dy), gira=40 * i, tinte="#dfe07a", jugo=.8), 170, quita=q, error=.02)
    salsa_en_orilla(h, .0628, .0475, q, MOSTAZA, 5, ((-70, .0170), (-120, .0130), (-20, .010), (178, .010), (40, .012)), gordo=.0040, tris=800)
    # pan de arriba: cúpula barnizada
    e = elipsoide(.0560, .0560, .0345); cup = ovala(lambda P: funde(.004, lambda Q: e(Q), lambda Q: e(Q) + .0004)(P)); base = lambda P: -(P[..., 2] + .0020); f2 = lambda P: (lambda a, b, k: np.maximum(a, b) + np.maximum(k - np.abs(a - b), 0) ** 2 / (4 * k))(cup(P), base(P), .007); z1 = .0668; inc = lambda f: en(f, .0012, .001, z1, -2.5, 2)
    piel = pan_piel(z1 + .004, .0305, 1); h.solido(inc(f2), ([-.063, -.058, z1 - .005], [.063, .058, z1 + .037]), .0016, piel, 1500, miga, q, det=lambda P: .0005 * nubes(P, 55, 2) + .00022 * nubes(P, 260, 2, 5), amp=.0008, error=.006, det_corte=lambda P: .0012 * nubes(P, 330, 2))
    fc = inc(f2); r_ = g(12); n = 0
    while n < semillas:
        a, b = r_.random() * 2 * PI, math.sqrt(r_.random()) * .050; X, Y = b * math.cos(a) * 1.07, b * math.sin(a) * .965; n += 1; Z = np.linspace(z1 + .04, z1, 90); d = fc(np.stack([np.full(90, X), np.full(90, Y), Z], 1).astype(F)); i = np.argmax(d < 0)
        if not i or r_.random() < (b / .05) ** 4 * .8: continue
        P = np.array([[X, Y, Z[i]]], F)
        if q and une(*q)(P)[0] < .0022: continue
        N = gradiente(fc, P, .001)[0]; ry = math.degrees(math.atan2(N[0], N[2])); rx = -math.degrees(math.asin(np.clip(N[1], -1, 1))); s = Plato().pon(ajonjoli(), rx=90, rz=r_.random() * 360, s=1.25 + .3 * r_.random()); h.pon(s, X, Y, Z[i] + .0003, 0, rx, ry)
    return p.pon(h, x, y, z)


BOCAS = [lambda: mordida(-.020, -.056, 92, .0225, 7, 1, .10, .004), lambda: mordida(.024, -.046, 100, .0245, 8, 2, .10, .005), lambda: mordida(-.002, -.018, 84, .0290, 9, 3, .10, .004)]


@platillo("burger_wagyu", "Burger de wagyu con trufa", mano=True, vapor=True)
def burger_wagyu(p, e):
    pl, z = plato(.150, "crema", "coupe"); p.pon(pl); q = g(3)
    if e < 4: hamburguesa(p, -.034, -.006, z, [b() for b in BOCAS[:e]])
    # papas: en su vasito y recargadas junto
    p.pon(vasito(), .083, .042, z); n = (19, 14, 9, 4, 0)[e]
    for i in range(n): a = i * 137.5; r = .021 * math.sqrt((i + .5) / 19); dx, dy = pol(r, a); p.pon(papa_frita(i % 5), .083 + dx, .042 + dy, z + .044 + .012 * q.random() + (.006 if e < 2 else -.010), q.random() * 90, -dy * 520 + q.normal(0, 4), dx * 520 + q.normal(0, 4))
    for i, (x, y, a) in enumerate(((.074, -.028, 60), (.092, -.018, 100), (.083, -.040, 20), (.066, -.052, 130))[:(4, 3, 2, 1, 1)[e]]): p.pon(papa_frita(i % 5), x, y, z + .005 + .006 * (i == 1), a, 90, 0, (1, 1, 1 if e < 4 else .45))
    s, _ = salsero("negra", .023, .018); p.pon(s, .036, .098, z)
    if e < 4: charco(p, .0185, .0016, CATSUP, z + .0145 - .0025 * e, .036, .098, 5, 30, rizo=.5)
    else: charco(p, orilla(.012, 4, .25), .0010, CATSUP, z + .0040, .036, .098, 4, 24)
    r_ = g(8); sal(p, [(.083 + r_.normal(0, .02), -.025 + r_.normal(0, .02), z + .0006) for _ in range(22)], 2)
    if e: migas(p, (0, 10, 18, 28, 34)[e], .055, z, "miga", 4, (.0012, .0040), "#ffe9c0", -.030, -.040, .7); gotas(p, [(-.050, -.072, .0040), (-.030, -.078, .0024), (.012, -.070, .0030), (-.060, -.060, .0018)][:e + 1], Piel("caldo", tinte="#b8683a", jugo=1), z, .16)
    if e == 4:
        embarrada(p, -.070, -.010, .004, .022, .022, CATSUP, z, 3, 4); embarrada(p, -.050, -.036, .006, -.030, .016, MOSTAZA, z, 6, 3); f = Plato(); lechuga(f, 21, arco=60, r0=.004, r1=.030, rizo=.005, nu=22, nv=5); p.pon(f, -.062, .034, z + .002, 30); p.pon(rodaja("pepino", .0145, .003, "#dfe07a"), -.012, .040, z + .0004); p.pon(ajonjoli(), -.02, .01, z + .001, 0, 90, 0, 1.3); picado(p, ajonjoli(), 9, .05, z + .001, 5, -.03, -.01, incl=90); p.pon(servilleta(), .095, -.040, z + .004, 25, s=.62)


@guarda
def ramito(k=0, que="romero"):
    """Ramita de romero o tomillo."""
    p = Plato(); t = np.linspace(0, 1, 9); c = np.stack([t * .06, .006 * np.sin(t * 3 + k), .002 + .010 * t * t], 1); p.tira(c, .0009, Piel("semilla", m=.03, tinte="#8a6a3c"), 5); q = g(k)
    for i in range(26): u = i / 26; j = int(u * 8); a = i * 137.5; L = .010 * (1 - .4 * u); x, y, z = c[j]; d = np.array([.55, .83 * math.cos(rad(a)), .83 * math.sin(rad(a))]) * L; p.tira([(x, y, z), tuple(np.array([x, y, z]) + d * .6 + [0, 0, .0006]), tuple(np.array([x, y, z]) + d)], [.0004, .0009, .0003], Piel("hierba", tinte="#b8d8a0"), 4, .5)
    return p


def jugos(p, x, y, r, z, k=0, tinte="#a83a1c"): return charco(p, orilla(r, k, .28), .0011, Piel("caldo", m=.06, tinte=tinte, jugo=1), z, x, y, 4, 34, sy=.6)


@platillo("rib_eye", "Rib eye USDA Prime a la parrilla", vapor=True)
def rib_eye(p, e):
    pl, z = plato(.155, "negra", "coupe"); p.pon(pl); c = ribeye(.080, .050); taj = [-.052, -.036, -.020, -.004, .012]; n = (6, 5, 3, 1, 0)[e]
    if e < 4:
        cc = c.copy(); jugos(p, -.02, -.026, .070, z, 4); a = taj[6 - n - 1] if n < 6 else -.2
        C = Plato(); corte(C, cc, .030, taj, 0, k=2, abre=.0036, tris=430, desde=6 - n)
        p.pon(C, -.012, -.022, z, 14)
        if e < 3:
            m = Plato(); m.solido(cruza(infla(caja(.026, .024, .010, .003), .0006), lambda P: P[..., 2] - .0095), ([-.015, -.014, -.001], [.015, .014, .011]), .0014, Piel("queso", m=.04, tinte=varia("#ffeeb0", "#ffe07c", f=90), jugo=.8), 200, det=lambda P: .0010 * nubes(P, 130, 2), amp=.0012); picado(m, lambda i: hojita(i, .0045, .003), 9, .010, .0098, 3); s = (1, .8, .55)[e]; p.pon(m, .022, -.014, z + .0300, 20, 0, 0, (1, 1, s)); charco(p, orilla(.024, 2, .2), .0014, Piel("lisa", tinte="#f0c040", jugo=1), z + .0298, .022, -.014, 4, 26)
        p.pon(ramito(1), -.018, .006, z + .0305, 20); sal(p, [(-.01 + g(i).normal(0, .032), -.022 + g(i + 60).normal(0, .018), z + .0312) for i in range(24)] if e < 2 else [], 4, (.0009, .0018))
    for i in range((6, 4, 3, 1, 0)[e]): p.pon(esparrago(i % 4, .115), -.030 + .006 * (i % 2), .060 + .0100 * i - .0100 * 2.5 * (i > 3) - .008, z + .001 + .0075 * (i > 3), 6 + 2 * (i % 3) - 3)
    m = (0, 1, 2, 3, 4)[e]
    if m < 4: monte(p, .085, .050, z, .036, .020, Piel("crema", m=.05, tinte="#fbe6ae", jugo=.35), [cucharada(.070, .035, z + .014, .019), cucharada(.094, .044, z + .013, .020), cucharada(.082, .062, z + .013, .018)][:m] or None, 5, .92, 800, .0016, 120); charco(p, orilla(.010, 3, .2), .0012, Piel("lisa", tinte="#f0c040", jugo=1), z + .0188, .085, .050, 4, 20) if m == 0 else None; picado(p, anillito(), 9 - 3 * m, .02, z + .018 - .003 * m, 4, .085, .05)
    s, ri = salsero("crema", .024, .019); p.pon(s, .088, -.040, z); charco(p, ri(.013) if e < 4 else orilla(.012, 2, .2), .0013, Piel("mole", m=.05, tinte="#ffdcb8", jugo=.9), z + (.0145, .012, .009, .006, .004)[e], .088, -.040, 5, 26, rizo=.2)
    if e == 4: jugos(p, -.02, -.02, .050, z, 6); embarrada(p, -.05, -.03, .03, .0, .03, Piel("caldo", tinte="#a83a1c", jugo=1), z, 3, 4); embarrada(p, .06, .04, .10, .06, .03, Piel("crema", tinte="#fbe6ae"), z, 4, 4); p.pon(trozo("tocino", 1, .022, .010, .006, "#ffe0c0", .7), -.045, .012, z + .003, 30); p.pon(ramito(1), -.02, .035, z, 20); cruzados(p, z, .015, -.012, que=("tenedor", "cuchillo"))


def costilla(p, x, y, z, rz=0, l=.105, quita=None, k=0):
    """Una costilla: carne lacada de barbecue y la punta del hueso asomada."""
    f0 = lambda P: smax((np.abs(P[..., 0] / (.0138 + .0016 * np.sin(P[..., 1] * 48 + k * 2.1))) ** 3 + np.abs((P[..., 2] - .0128 - .0014 * np.sin(P[..., 1] * 30 + k)) / (.0128 + .0010 * np.sin(P[..., 1] * 37 + k * 1.7))) ** 3) ** (1 / 3) * .0125 - .0125, np.abs(P[..., 1] + .004) - l / 2 + .006, .005); Q = Plato(); Q.solido(f0, ([-.0165, -l / 2 - .003, -.002], [.0165, l / 2, .031]), .0016, Piel("costra", m=.07, tinte=varia("#ffe0b0", "#f8b878", "#c87c4c", f=55, k=k), jugo=moja(.45, .95, 90, k)), 560, Piel("hebra", m=.03, tinte=lambda P, N: np.where((np.hypot(P[:, 0], P[:, 2] - .0135) > .0098)[:, None], rgb("#c8604a"), rgb("#e0ac88")), jugo=.6, gira=90), quita, det=lambda P: .0024 * nubes(P * np.array([1, .6, 1], F), 95, 3, k), amp=.003, error=.012, det_corte=lambda P: .0016 * nubes(P, 300, 2, k))
    Q.tira([(0, -l / 2 + .004, .0135), (0, 0, .0135), (0, l / 2 - .004, .0140), (.0006, l / 2 + .011, .0150)], [.0046, .0044, .0048, .0058], Piel("crema", m=.05, tinte=varia("#ead2ac", "#c89a68", f=70), jugo=.3), 9, .75); return p.pon(Q, x, y, z, rz)


@platillo("costillas_bbq", "Costillas BBQ ahumadas lentamente", mano=True, vapor=True)
def costillas_bbq(p, e):
    pl, z = tabla(.34, .205, .016, False); p.pon(pl); p.pon(papelito(.25, .19), -.03, 0, z - .0008); z += .003; n = (6, 5, 3, 1, 0)[e]; jugos(p, -.04, -.03, .055, z + .0008, 3, "#7a2410") if e < 4 else None
    for i in range(n):
        j = 5 - i if e else i; b = [mordida(0, -.062, 90, .0165, 6, 3 + i, .05), mordida(.001, -.030, 90, .0165, 6, 4, .05)][:(0, 1, 1, 2)[e]] if i == n - 1 and e else None; costilla(p, -.102 + j * .0262 + (.0 if b is None else .004), -.004 + .003 * (j % 2), z + .0008, (0 if b is None else 8) + (j % 3 - 1) * 1.5, quita=b, k=j)
    for i in range((0, 1, 3, 4, 6)[e]): p.pon(hueso(.105, .0052), .060 + .016 * (i % 3) - (.09 if e == 4 else 0), -.055 + .012 * (i // 3) + .004 * i, z + .001 + .007 * (i // 3), 70 + 26 * i)
    c, ri = cuenco(.036, .032, "crema"); p.pon(c, .100, .054, z - .002); m = (1, .8, .5, .25, 0)[e]
    if m: _col(p, .100, .054, z + .006, .030, .030 * m, int(46 * m))
    s, ri = salsero("negra", .024, .019); p.pon(s, .100, -.012, z - .002) if e < 2 else p.pon(s, .108, .002, z - .002); charco(p, ri(.013) if e < 4 else orilla(.012, 2, .2), .0013, Piel("mole", m=.05, tinte="#ff9a60", jugo=1), z + (.013, .011, .008, .005, .003)[e], .100 if e < 2 else .108, -.012 if e < 2 else .002, 5, 26, rizo=.3)
    if e < 4: picado(p, anillito(), 26 - 4 * e, .05, z + .028, 5, -.036, 0, 1.2); picado(p, ajonjoli(), 20 - 3 * e, .05, z + .0285, 6, -.036, 0, 1.2, s=(1, 1.4), incl=90)
    if e: gotas(p, [(-.08, .03, .006), (-.05, -.05, .004), (.0, .04, .005), (-.02, -.02, .007)][:e], Piel("mole", tinte="#ff9a60", jugo=1), z + .001, .3); migas(p, 6 * e, .06, z + .001, "costra", 3, (.0015, .005))
    if e == 4: embarrada(p, -.10, -.02, .02, .03, .05, Piel("mole", tinte="#ff9a60", jugo=1), z + .0014, 4, 5)
def _col(p, x, y, z, r, h, n, k=3):
    """Ensalada de col: tiritas moradas, blancas y zanahoria con su aderezo."""
    q = g(k); monte(p, x, y, z - .002, r * .9, h * .7, Piel("crema", m=.03, tinte="#f4efd4", jugo=.5), None, k, 1, 240)
    for i in range(n): dx, dy = pol(r * math.sqrt(q.random()) * .92, q.random() * 360); a = q.random() * 6.28; L = .018 + .012 * q.random(); t = np.linspace(-.5, .5, 5); zz = z + h * (.55 + .5 * q.random()) * (1 - (math.hypot(dx, dy) / r) ** 2 * .7); p.tira(np.stack([x + dx + t * L * math.cos(a), y + dy + t * L * math.sin(a), zz + .003 * np.sin(t * 5 + i)], 1), .0015, Piel("lisa", tinte=("#7c2a6a", "#eef0d0", "#f08a28", "#d8e4b0")[i % 4], jugo=.6), 4, .4)


@platillo("new_york", "New York con salsa de pimienta", vapor=True)
def new_york(p, e):
    pl, z = plato(.150, "crema", "coupe"); p.pon(pl); t = np.linspace(0, 2 * PI, 34, endpoint=False); c = np.stack([.074 * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .75, .034 * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .8 * (1 + .18 * np.cos(t))], 1); SP = Piel("crema", m=.06, tinte="#d8b088", jugo=.85); taj = [-.050, -.036, -.022, -.008, .006]; n = (6, 5, 3, 1, 0)[e]
    if e < 4:
        charco(p, orilla(.068, 6, .12), .0032, SP, z, -.020, -.030, 6, 48, sy=.72, rizo=.2); a = taj[5 - n] if n < 6 else -.2; C = Plato(); corte(C, c, .032, taj, 0, k=6, abre=.0042, tris=440, desde=6 - n)
        p.pon(C, -.022, -.020, z + .002, -10); charco(p, orilla(.026, 8, .22), .0030, SP, z + .0338, .012, -.026, 5, 32, sy=.8); picado(p, lambda i: bola(.0017, "lisa", "#241a14", .3, 30, rug=.2, k=i % 3), 26 - 6 * e, .05, z + .005, 7, -.02, -.045, .5); picado(p, lambda i: bola(.0017, "lisa", "#241a14", .3, 30, rug=.2, k=i % 3), 9, .018, z + .037, 8, .012, -.026); p.pon(ramito(2), -.045, -.004, z + .035, 60)
    q = g(4)
    for i in range((16, 11, 7, 3, 0)[e]): p.pon(papa_frita(i % 5, .066, .0115), .045 + q.normal(0, .015), .062 + q.normal(0, .012), z + .007 + .0095 * (i // 4), q.normal(20, 40), 90, 0, (1, 1, .9 + .2 * q.random()))
    if e < 4: sal(p, [(.045 + g(i).normal(0, .02), .062 + g(i + 60).normal(0, .015), z + .040 - .008 * e) for i in range(24)], 3); microhojas(p, -.062, .054, z + .003, 9 - 2 * e, .020, 5)
    else: embarrada(p, -.07, -.05, .03, -.02, .05, SP, z, 4, 6); jugos(p, -.02, -.01, .03, z, 5); p.pon(papa_frita(2, .02), .05, .06, z + .005, 30, 90); migas(p, 8, .05, z, "papa", 3); p.pon(trozo("tocino", 1, .024, .009, .006, "#ffe0c0", .7), -.055, .02, z + .003, 20); cruzados(p, z, .015, -.012)


@platillo("lobster_roll", "Lobster roll estilo Nueva Inglaterra", mano=True)
def lobster_roll(p, e):
    pl, z = plato(.150, "mar", "coupe"); p.pon(pl); x0, y0 = -.028, -.008; b = [mordida(-.082, 0, 0, .0225, 7, 3, .08), mordida(-.054, .002, 0, .0235, 7, 4, .08), mordida(-.020, 0, 0, .0245, 8, 5, .08)][e - 1:e] + [medio([-1, 0, 0], -(-.078, -.048, -.013)[e - 1])] if 0 < e < 4 else None
    if e < 4:
        Q = Plato(); cu = lambda P: smax(smax((np.abs(P[..., 1] / .0285) ** 2.6 + np.abs((P[..., 2] - .024) / .0245) ** 2.6) ** (1 / 2.6) * .025 - .025, np.abs(P[..., 0]) - .079, .008), -(np.abs(P[..., 1]) * 1.0 - np.clip((P[..., 2] - .012) * .62, 0, .0150)), .004)
        def uv(P, N): t = np.clip(P[:, 2] / .05, 0, 1); a = np.arctan2(P[:, 1], P[:, 0]); r = np.where(np.abs(P[:, 1]) > .024, .92 - .22 * t, .46 + .4 * (1 - t)); return np.stack([.5 + .5 * r * np.cos(P[:, 0] * 40), .5 + .5 * r * np.sin(P[:, 0] * 40)], 1)
        dentro_ = lambda P, N: np.where((np.abs(P[:, 1]) < .0165)[:, None] & (P[:, 2] > .014)[:, None], rgb("#fff0d0"), rgb("#ffffff"))
        Q.solido(cu, ([-.081, -.030, 0], [.081, .030, .050]), .0019, Piel("bollo", uv, tinte=dentro_, jugo=lambda P, N: .6 * (np.abs(P[:, 1]) > .020)), 1500, Piel("miga", m=.046, tinte="#fff0d6"), b, det=lambda P: .0006 * nubes(P, 60, 2), amp=.0008, error=.01)
        R = Plato(); q = g(4); lechuga(R, 31, -.05, 0, .024, 90, r0=.004, r1=.036, arco=170, rizo=.007, nu=50, nv=5); lechuga(R, 33, .03, 0, .024, -90, r0=.004, r1=.036, arco=170, rizo=.007, nu=50, nv=5)
        for i in range(24): u = (i % 12) / 11; R.pon(trozo("blanco_mar" if i % 5 else "camaron", i % 5, .021, .016, .013, varia("#fffaf0", "#ffb898", "#f07850", f=120, k=i % 5, c=2.2) if False else ("#fff6ea", "#ffd8c4", "#ffc0a4", "#fff0e0")[i % 4], .7, 110, .04), -.068 + u * .136 + q.normal(0, .002), q.normal(0, .0065), .036 + .010 * (i // 12) + .003 * q.random(), q.random() * 360, q.normal(0, 20), q.normal(0, 20))
        for i in range(7): R.pon(loncha(i % 4, "langosta", .017, .008, "#ff9a78", .8), -.06 + i * .02, q.normal(0, .008), .0535, q.random() * 180)
        for i in range(9): dx = q.uniform(-.065, .065); charco(R, orilla(.007, i, .25), .0022, Piel("crema", tinte="#fff6e0", jugo=.7), .0530 - abs(dx) * .01, dx, q.normal(0, .007), 4, 16)
        picado(R, anillito(), 34, .068, .0560, 6, 0, 0, .16); picado(R, lambda i: cubito("pulpa", .004, i % 4, "#c8dc8c", .6), 12, .062, .0555, 7, 0, 0, .18); R.muerde(b); p.pon(Q.pon(R), x0, y0, z, 16)
    c, ri = cuenco(.030, .026, "crema"); q = g(5)
    for i in range((15, 11, 7, 3, 0)[e]): p.pon(papa_frita(i % 5, .060, .0115), .058 + q.normal(0, .014), .064 + q.normal(0, .010) - .0, z + .007 + .0095 * (i // 4), q.normal(-30, 35), 90, 0)
    limones(p, [(.085, -.030, 70)][:e < 3], z + .001, "amarillo")
    if e: migas(p, 9 * e, .06, z, "miga", 4, (.0012, .0042), "#ffe9c0", -.05, -.02)
    if e == 4: embarrada(p, -.06, -.02, .02, .02, .03, Piel("crema", tinte="#fff0d8"), z, 3); p.pon(trozo("blanco_mar", 1, .012, .010, .008, "#ffd0b8", .6), -.03, .02, z + .004); picado(p, anillito(), 8, .05, z + .001, 6); p.pon(papa_frita(1, .02), .05, .05, z + .005, 20, 90); p.pon(media_luna("amarillo"), .08, -.03, z + .012, 70, -60); p.pon(servilleta(), .02, -.055, z + .004, 25, s=.62)


def triangulo_club(p, x, y, z, rz, quita=None, k=0):
    """Un cuarto de club sándwich, con su palillo: pan, pavo, tocino, jitomate, lechuga y mayonesa."""
    L = .092; tri = [(0, -L / 2), (0, L / 2), (.046, 0)]; Q = Plato(); h = 0; pan = lambda P, N: np.where((np.abs(N[:, 2]) > .6)[:, None], rgb("#f4d8a8"), np.where((P[:, 0] < .003)[:, None], rgb("#a86830"), rgb("#ffffff")))
    def capa(gr, piel, tri_=tri, tris=150, det=None, den=None): nonlocal h; Q.solido(en(prisma(tri_, gr, min(.0018, gr * .4)), 0, 0, h), ([-.003, -L / 2 - .003, h], [.050, L / 2 + .003, h + gr]), .0016, piel, tris, den, quita, det=det, amp=.0014 if det else 0, error=.02); h += gr
    T = Piel("tostado", m=.05, tinte=pan); M = Piel("miga", m=.04); ond = lambda a, f, k_: (lambda P: a * nubes(P, f, 2, k_))
    capa(.010, T, det=ond(.0006, 200, 1), den=M); capa(.0024, Piel("crema", m=.03, tinte="#fff4d8", jugo=.6)); h2 = h; Q2 = Plato(); lechuga(Q2, 50 + k, .012, 0, h, 0, quita, r0=.0, r1=.043, arco=200, rizo=.0035, nu=46, nv=4); Q.pon(Q2); h += .003
    for i in range(3): capa(.0028, Piel("hebra", m=.05, tinte=varia("#f8e4cc", "#eccbaa", f=90, k=i), jugo=.4), tri, 120, ond(.0012, 130, i + k))
    capa(.0085, T, det=ond(.0006, 200, 1), den=M)
    for i, dy in enumerate((-.021, .017)): Q.solido(cruza(en(disco(.021, .0055, .001), .021, dy, h), en(prisma(tri, .02, .001), 0, 0, h - .005)), ([0, dy - .022, h], [.045, dy + .022, h + .0056]), .0014, Piel("jitomate", "arriba", m=.043, centro=(.021, dy), jugo=.6), 150, quita=quita, error=.02)
    h += .0052; T3 = Plato()
    for i in range(3): T3.pon(tocino(i, .080 - .02 * i, .011), .008 + .011 * i, 0, h, 90)
    Q.pon(T3.muerde(quita)); h += .0075; capa(.0022, Piel("crema", m=.03, tinte="#fff4d8", jugo=.6)); capa(.010, T, det=ond(.0006, 200, 1), den=M)
    if not quita: Q.tira([(.018, 0, h - .03), (.018, 0, h + .030)], .0011, Piel("semilla", m=.04, tinte="#e8c890"), 6); Q.pon(bola(.0062, "lisa", "#7a8c2a", .8, 90, sx=1.2), .018, 0, h + .012, 0, 0, 90); Q.pon(bola(.0021, "lisa", "#d8301c", .8, 40), .018, 0, h + .0205)
    return p.pon(Q, x, y, z, rz)


@platillo("club_sandwich", "Sándwich club de pavo y tocino", mano=True)
def club_sandwich(p, e):
    pl, z = plato(.150, "crema", "coupe"); p.pon(pl); n = (4, 3, 2, 1, 0)[e]; b = [mordida(.050, 0, 180, .019, 7, 4, .1), mordida(.030, .024, 200, .019, 7, 5, .1)][:(0, 1, 1, 2, 0)[e]] or None
    for i in range(n): a = 45 + i * 90 + 180; dx, dy = pol(.024, a); triangulo_club(p, -.026 + dx * 2.0, .008 + dy * 2.0, z, a + 180, b if i == n - 1 else None, i)
    q = g(5)
    for i in range((15, 11, 7, 3, 0)[e]): p.pon(papa_frita(i % 5, .058), .088 + q.normal(0, .010), -.030 + q.normal(0, .018), z + .006 + .0080 * (i // 5), q.normal(70, 35), 90, 0)
    s, ri = salsero("negra", .021, .017); p.pon(s, .088, .044, z); charco(p, ri(.012) if e < 4 else orilla(.010, 2, .2), .0013, Piel("lisa", tinte="#cc1c0a", jugo=.75), z + (.013, .011, .009, .006, .004)[e], .088, .044, 5, 24, rizo=.3)
    if e: migas(p, 12 * e, .07, z, "tostado", 4, (.0012, .0045), "#ffe9c0", -.02, 0)
    if e == 4: embarrada(p, -.05, .0, .02, .03, .025, Piel("crema", tinte="#fff4d8"), z, 3, 3); p.tira([(-.05, .03, z + .001), (.0, .045, z + .001)], .0011, Piel("semilla", tinte="#e8c890"), 6); p.tira([(-.05, -.02, z + .001), (-.01, -.045, z + .001)], .0011, Piel("semilla", tinte="#e8c890"), 6); p.pon(trozo("tocino", 1, .014, .008, .003, "#ffe0c0", .7), .02, -.02, z + .002, 40); p.pon(papa_frita(3, .02), .08, -.03, z + .005, 60, 90); f = Plato(); lechuga(f, 21, arco=60, r0=.004, r1=.026, rizo=.004, nu=20, nv=4); p.pon(f, -.04, .05, z + .002, 200)
