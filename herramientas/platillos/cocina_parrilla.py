# RLR · Isla La Encantada — Ricardo López Reyero
# De la parrilla: hamburguesa, cortes, costillas y lo que va en pan. No se corre: lo recorre fabrica.py.
import math
import numpy as np
from masa import *  # noqa: F401,F403
from piezas import *  # noqa: F401,F403
from piezas import g, pol, rad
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


CATSUP = Piel("lisa", m=.04, tinte="#cc1c0a", jugo=.95)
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
    if e < 4: charco(p, .0195, .0016, CATSUP, z + .0145 - .0025 * e, .036, .098, 5, 30, rizo=.5)
    else: charco(p, orilla(.012, 4, .25), .0010, CATSUP, z + .0040, .036, .098, 4, 24)
    r_ = g(8); sal(p, [(.083 + r_.normal(0, .02), -.025 + r_.normal(0, .02), z + .0006) for _ in range(22)], 2)
    if e: migas(p, (0, 10, 18, 28, 34)[e], .055, z, "miga", 4, (.0012, .0040), "#ffe9c0", -.030, -.040, .7); gotas(p, [(-.050, -.072, .0040), (-.030, -.078, .0024), (.012, -.070, .0030), (-.060, -.060, .0018)][:e + 1], Piel("caldo", tinte="#b8683a", jugo=1), z, .16)
    if e == 4:
        embarrada(p, -.070, -.010, .004, .022, .022, CATSUP, z, 3, 4); embarrada(p, -.050, -.036, .006, -.030, .016, MOSTAZA, z, 6, 3); f = Plato(); lechuga(f, 21, arco=60, r0=.004, r1=.030, rizo=.005, nu=22, nv=5); p.pon(f, -.062, .034, z + .002, 30); p.pon(rodaja("pepino", .0145, .003, "#dfe07a"), -.012, .040, z + .0004); p.pon(ajonjoli(), -.02, .01, z + .001, 0, 90, 0, 1.3); picado(p, ajonjoli(), 9, .05, z + .001, 5, -.03, -.01, incl=90); p.pon(servilleta(), .095, -.040, z + .004, 25, s=.62)
