# RLR · Isla La Encantada — Ricardo López Reyero
# Cocina del mundo: pastas, arroces, wok, ensaladas, pizza del horno de leña y tablas. No se corre: lo recorre fabrica.py.
from despensa import *  # noqa: F401,F403
from despensa import g, guarda, pol, rad
from receta import platillo
from cocina_mexicana import cilantro, cebollita, curtida, tazon
from cocina_mar import ACEITE, cama

_RLR = "Ricardo López Reyero"


@guarda
def tira_res(k=0): q = g(k); t = np.linspace(-.5, .5, 7); c = np.stack([t * .046, .006 * np.sin(t * 5 + k), .006 + .003 * np.cos(t * 6 + k)], 1); p = Plato().solido(tubo(c, [.0055, .0072, .0078, .0072, .0075, .0068, .005]), ([-.031, -.017, -.004], [.031, .017, .019]), .0016, Piel("asado", m=.07, tinte=varia("#fff0dc", "#ffd0a0", f=90, k=k), jugo=moja(.35, .9, 140, k)), 170, det=lambda P: .0011 * nubes(P, 200, 3, k), amp=.0014, error=.015); return p


@guarda
def gajo_jitomate(k=0, r=.018):
    f = lambda P: smax(elipsoide(r, r, r)(P), np.maximum(P[..., 1] * .92 - P[..., 2] * .38, -P[..., 1] * .92 - P[..., 2] * .38), .0006); return Plato().solido(f, ([-r, -r, 0], [r, r, r]), .0014, Piel("pulpa", m=.03, tinte=lambda P, N: np.where((largo(P) > r * .93)[:, None], rgb("#dc2414"), np.where((largo(P) > r * .62)[:, None], rgb("#f05a3c"), rgb("#f58a4c"))), jugo=.8), 190, error=.012)


@platillo("lomo_saltado", "Lomo saltado clásico", vapor=True)
def lomo_saltado(p, e):
    pl, z = plato(.150, "arena", "coupe"); p.pon(pl); f = (1, .72, .46, .18, 0)[e]; x, y = -.026, -.016; q = g(3)
    if e < 4:
        charco(p, orilla(.066 * (.75 + .25 * f), 4, .10), .0024, Piel("caldo", "arriba", m=.15, tinte="#8a3e18", jugo=1), z, x, y, 6, 44, sy=.9); H = .026 * f
        cama(p, lambda i: tira_res(i % 6), int(19 * f), .046, z + .003, H, 3, x, y, incl=20); cama(p, lambda i: gajo_jitomate(i % 3), int(8 * f) or 1, .050, z + .006, H * .9, 5, x, y, incl=30)
        for i in range(int(12 * f)): dx, dy = pol(.044 * math.sqrt(q.random()), i * 137); p.pon(aro(.019, .0062, .0062, "cebolla", "#ffe4ee", .36, i % 4), x + dx - .01, y + dy, z + .010 + H * (1 - math.hypot(dx, dy) / .055), q.random() * 360, q.normal(0, 28), q.normal(0, 28))
        for i in range(int(8 * f)): dx, dy = pol(.040 * math.sqrt(q.random()), i * 100); t = np.linspace(-.5, .5, 6); a = q.random() * 6.28; p.tira(np.stack([x + dx + t * .034 * math.cos(a), y + dy + t * .034 * math.sin(a), z + .013 + H * (1 - math.hypot(dx, dy) / .06) + .004 * np.cos(t * 4)], 1), .0034, Piel("lisa", tinte="#f6a81c", jugo=.8), 6, .35)
        for i in range(int(8 * f)): dx, dy = pol(.054 * math.sqrt(q.random()), i * 60 + 200); p.pon(papa_frita(i % 5, .060, .0100), x + dx, y + dy, z + .012 + H * (1.05 - math.hypot(dx, dy) / .06), q.random() * 180, 82 + q.normal(0, 9), 0)
        cilantro(p, int(24 * f), .046, z + .016 + H * .8, 6, x, y); G = z + H + .012; picado(p, lambda i: anillito(), int(12 * f), .04, G, 7, x, y)
    m = (0, 0, 1, 2, 3)[e]
    if m < 3: arroz(p, .078, .046, z, .034, .032, quita=[cucharada(.060, .030, z + .02, .023), cucharada(.086, .036, z + .018, .024)][:m] or None, k=4, n=80); p.pon(ajonjoli(), .078, .046, z + .033, 0, 90) if m == 0 else None; microhojas(p, .078, .046, z + .032, 2, .003, 3) if m == 0 else None
    if e == 4: embarrada(p, -.07, -.03, .04, .01, .05, Piel("caldo", tinte="#8a3e18", jugo=1), z, 3, 6); picado(p, grano(0), 14, .05, z + .001, 5, .04, .03); p.pon(aro(.016, .006, .006, "cebolla", "#ffe4ee", .36), -.03, .02, z + .002, 30); p.pon(tira_res(2), .01, .035, z + .002, 40, 0, 0, .55); cilantro(p, 4, .05, z + .001, 6); cruzados(p, z, .015, -.012)


def en_hondo(e, niveles=(1, .74, .48, .2)): return (*niveles, 0)[e]


@platillo("risotto", "Risotto de hongos porcini", vapor=True)
def risotto(p, e):
    pl, z = plato(.142, "blanca", "hondo"); p.pon(pl); z += .002; CR = Piel("arroz", m=.034, tinte="#ffeec4", jugo=.75)
    if e < 4:
        h = .013; q = [cucharada(.030, -.056, z + .008, .034), cucharada(-.012, -.052, z + .008, .036), cucharada(.058, -.012, z + .008, .036), cucharada(-.046, -.010, z + .008, .037), cucharada(.010, -.012, z + .008, .034)][:(0, 1, 3, 5)[e]] or None
        monte(p, 0, 0, z, .076, h, CR, q, 3, 1, 1900, .0016, 260, .0022, plano=.007); charco(p, .079, .0030, Piel("crema", m=.08, tinte="#ffeecc", jugo=.9), z, 0, 0, 5, 50); T = Plato(); zt = z + h; r_ = g(6)
        for i in range(90): dx, dy = pol(.068 * math.sqrt(r_.random()), r_.random() * 360); T.pon(grano(0, "#ffeec8", .0036, .0014), dx, dy, zt + .0008, r_.random() * 360, r_.normal(0, 18), r_.normal(0, 18))
        for i in range(9): dx, dy = pol(.034 * math.sqrt((i + .5) / 9), i * 137.5); T.pon(hongo_laja(i % 4), dx - .006, dy + .008, zt + .004 + .005 * (i < 4), 47 * i, 18, r_.normal(0, 14))
        for i in range(6): dx, dy = pol(.020 + .02 * r_.random(), i * 61 + 30); T.pon(loncha(i % 4, "queso", .026, .013, "#ffeab0", .2), dx, dy, zt + .010, 70 * i, r_.normal(0, 16))
        gotas(T, [(*pol(.030 + .034 * r_.random(), r_.random() * 360), .002 + .0024 * r_.random()) for _ in range(14)], ACEITE, zt + .0004, .4); microhojas(T, 0, .004, zt + .012, 5, .014, 3); picado(T, lambda i: bola(.0010, "lisa", "#2a1c14", .2, 20), 24, .06, zt + .002, 5); T.muerde(q); p.pon(T)
    else: embarrada(p, -.05, -.02, .04, .03, .06, Piel("crema", tinte="#ffeecc", jugo=.7), z + .0004, 3, 7); picado(p, grano(0, "#ffeec8", .0036, .0014), 18, .05, z + .002, 5); p.pon(hongo_laja(1), .02, .02, z + .003, 40, 0, 0, .6); cruzados(p, z + .002, .012, -.012, que=("tenedor", "cuchara"))
@guarda
def hongo_laja(k=0):
    """Lámina de porcini dorada: sombrero y pie."""
    c = [(-.017, .004), (-.013, .013), (-.004, .0175), (.006, .017), (.014, .012), (.017, .004), (.012, .001), (.0060, .001), (.0058, -.008), (.0078, -.016), (.002, -.0190), (-.0050, -.0175), (-.0058, -.008), (-.0056, .001), (-.012, .001)]; q = g(k); c = [(x * (1 + q.normal(0, .06)), y * (1 + q.normal(0, .06))) for x, y in c]; return Plato().solido(prisma(c, .0034, .0012), ([-.020, -.022, 0], [.020, .020, .0034]), .0013, Piel("hongo", lambda P, N: np.stack([.5 + P[:, 0] / .040, np.clip(.45 + P[:, 1] / .040, 0, 1)], 1), tinte="#ffe8c8", jugo=.65), 170, det=lambda P: .0005 * nubes(P, 200, 2, k), amp=.0007, error=.012)


@platillo("pasta_tartufo", "Pasta fresca al tartufo", vapor=True)
def pasta_tartufo(p, e):
    pl, z = plato(.145, "negra", "hondo"); p.pon(pl); z += .002; f = en_hondo(e); PA = Piel("pasta", m=.04, tinte="#fff0c8", jugo=.65)
    if e < 4:
        charco(p, orilla(.064 * (.7 + .3 * f), 3, .10), .0024, Piel("crema", m=.07, tinte="#ffe9b4", jugo=.95), z, 0, 0, 5, 44); nido(p, 0, 0, z + .002, int(30 * f) + 1, .052 * (.72 + .28 * f), .040 * f, PA, .0036, 3, .22, 4, (1, .75, .4, 0)[e], 1.5); G = lambda X, Y: z + .008 + .038 * f * max(0, 1 - (math.hypot(X, Y) / .056) ** 2)
        for i in range((11, 8, 5, 2)[e]): dx, dy = pol(.036 * math.sqrt((i + .5) / 11), i * 137.5); p.pon(rodaja("trufa", .0125 + .002 * (i % 3), .0011, k=i % 3), dx, dy, G(dx, dy) + .003, 40 * i, (-1) ** i * 20 * math.hypot(dx, dy) / .03, 14)
        for i in range((8, 6, 4, 1)[e]): dx, dy = pol(.042 * math.sqrt((i + .5) / 8), i * 100 + 40); p.pon(loncha(i % 4, "queso", .020, .010, "#fff0bc", .2), dx, dy, G(dx, dy) + .004, 50 * i, 20)
        picado(p, lambda i: bola(.0010, "lisa", "#2a1c14", .2, 20), int(30 * f), .05, 0, 5, zf=lambda X, Y: G(X, Y) + .001); picado(p, migaja("queso", 1, "#fff2c8"), int(40 * f), .05, 0, 6, s=(.0012, .0026), zf=lambda X, Y: G(X, Y) + .002); microhojas(p, 0, 0, G(0, 0) + .004, 3 if e < 2 else 0, .006, 4); gotas(p, [(*pol(.066, 30 * i), .0030 - .0007 * (i % 3)) for i in range(9)], ACEITE, z + .0015, .4)
    else: embarrada(p, -.045, -.02, .04, .03, .05, Piel("crema", tinte="#ffe9b4", jugo=.9), z + .0004, 3, 6); t = np.linspace(0, 1, 16); p.tira(np.stack([.03 * np.cos(t * 4) - .01, .02 * np.sin(t * 5) + .01, z + .002 + 0 * t], 1), .0036, PA, 4, .22); p.pon(rodaja("trufa", .010, .0011), .022, .012, z + .002, 0, 0, 0, .7); picado(p, migaja("queso", 1, "#fff2c8"), 12, .05, z + .002, 6, s=(.0012, .0026)); cruzados(p, z + .002, .012, -.012, que=("tenedor", "cuchara"))


@platillo("ramen", "Ramen de mariscos", "sopa", vapor=True)
def ramen(p, e):
    z, R, zb = tazon(p, e, .092, .072, "negra", Piel("caldo", "arriba", m=.19, tinte="#e8a24c", jugo=1), plato_=False, marca="#c88a48"); PA = Piel("pasta", m=.04, tinte="#ffe2a0", jugo=.8); f = en_hondo(e)
    if e < 4:
        nido(p, .010 * f, -.010 * f, z - .008 * f, int(22 * f) + 2, min(.056, R * .66), .014 * f + .003, PA, .0019, 4, 1, 5, .8 if e < 2 else .2, 1.7)
        for i in range((3, 2, 1, 0)[e]): dx, dy = pol(.044, 200 + 40 * i); p.pon(camaron(i % 2, 1.25), dx, dy, z + .002, 150 + 70 * i, 14, 0)
        for i in range((2, 2, 1, 1)[e]): dx, dy = pol(.045, 38 + 46 * i); p.pon(medio_huevo(), dx, dy, z - .003, 40 * i, 10, 8)
        for i in range((3, 2, 1, 0)[e]): p.hoja(lambda U, V, i=i: (-.066 + .006 * i + .046 * (U - .5) * .5 - .010 * V, .030 + .040 * (U - .5) + .004 * i, z - .010 + .062 * V + .002 * np.sin(U * 5)), 6, 6, Piel("alga", tinte="#dff0dc", jugo=.2), grosor=.0006)
        for i in range((4, 3, 2, 1)[e]): dx, dy = pol(.038 + .006 * (i % 2), 118 + 17 * i); p.pon(loncha(i, "hebra", .038, .026, "#f0c8a4", .7), dx, dy + .004, z + .001 + .0014 * i, 60 + 16 * i, 6)
        picado(p, anillito(), int(46 * f), .030, z + .004 + .006 * f, 5, .014, -.012, s=(1, 1.7)); picado(p, lambda i: cubito("elote", .0062, i % 4, "#ffffff", .5, .03), int(18 * f), .016, z + .004, 6, -.034, -.040); gotas(p, [(*pol(R * (.3 + .65 * g(i).random()), 41 * i), .0022 + .002 * g(i + 5).random()) for i in range(16)], Piel("lisa", tinte="#d8441a", jugo=1), z + .0003, .22); picado(p, ajonjoli(), int(20 * f), .05, z + .003, 8, incl=90)
        for i in range((2, 1, 1, 0)[e]): p.pon(rodaja("lisa", .0135, .0036, "#fff4f4", k=i), -.010 + .022 * i, .058 - .012 * i, z + .002, 0, 10); p.tira([(-.010 + .022 * i + .0075 * math.cos(a) * a / 6, .058 - .012 * i + .0075 * math.sin(a) * a / 6, z + .0062) for a in np.linspace(1, 9, 14)], .0010, Piel("lisa", tinte="#f0709a"), 4)
    else: picado(p, anillito(), 9, .026, zb + .008, 5, s=(1, 1.6)); t = np.linspace(0, 1, 18); p.tira(np.stack([.02 * np.cos(t * 5), .018 * np.sin(t * 5), zb + .009 + 0 * t], 1), .0019, PA, 5)
    [p.tira([(-.13 if e == 4 else .055 + .008 * i, -.02 + .010 * i if e == 4 else -.125, .074 if e < 4 else .076), (.13 if e == 4 else .062 + .006 * i, -.026 + .010 * i if e == 4 else .115, .078 if e < 4 else .076)], [.0019, .0032], Piel("madera", m=.1, tinte="#9a4a2c", jugo=.4), 7) for i in range(2)]
@guarda
def medio_huevo():
    """Huevo marinado, partido: clara color té y yema de miel."""
    f = lambda P: elipsoide(.0205, .0155, .0155)(P); return Plato().solido(f, ([-.022, -.017, -.017], [.022, .017, .017]), .0013, Piel("lisa", tinte="#c88e54", jugo=.6), 260, Piel("lisa", m=.04, tinte=lambda P, N: np.where((np.hypot((P[:, 0] + .002) / 1.12, P[:, 1]) < .0098)[:, None], varia("#ff8a0c", "#ffa820", f=200)(P, N), np.where((f(P.astype(F)) > -.0011)[:, None], rgb("#d8a468"), rgb("#fff8ec"))), jugo=lambda P, N: np.where(np.hypot(P[:, 0], P[:, 1]) < .0105, .95, .4)), [lambda P: -(P[..., 2] - .002)], error=.01)


@platillo("ensalada_griega", "Ensalada griega fresca", "entrada")
def ensalada_griega(p, e):
    pl, z = plato(.142, "azul", "hondo"); p.pon(pl); z += .003; f = en_hondo(e); q = g(5)
    if e < 4:
        H = .034 * f; R = .070 * (.75 + .25 * f)
        for i in range(int(5 * f) + 1): lechuga(p, 60 + i, *pol(.020, 72 * i), z + .003, 72 * i, r0=.004, r1=.056, arco=120, rizo=.007, nu=36, nv=5, sube=.016)
        cama(p, lambda i: gajo_jitomate(i % 3, .021), int(12 * f), R, z + .004, H, 3, incl=34); cama(p, lambda i: rodaja("pepino", .0175, .0058, "#f4ffd8", i % 2 == 0, i % 3), int(15 * f), R, z + .006, H, 5, incl=38); cama(p, lambda i: bola(.0088, "lisa", "#3c1a30", .85, 110, sx=1.35), int(11 * f), R * .95, z + .012, H, 7, incl=20)
        for i in range(int(12 * f)): dx, dy = pol(R * .8 * math.sqrt(q.random()), i * 137); p.pon(aro(.0165, .0030, .0030, "cebolla", "#ffffff", .9, i % 4), dx, dy, z + .012 + H * (1 - math.hypot(dx, dy) / .08), q.random() * 360, q.normal(0, 26), q.normal(0, 26))
        cama(p, lambda i: aro(.0135, .0052, .0040, "pulpa", ("#6cae34", "#f0c020")[i % 2], 1, i % 3), int(6 * f), R * .8, z + .016, H, 9, incl=20)
        if e < 3: fe = cubito("queso", .044, 3, FETA, .12, .03, .003, .040, .014); p.pon(fe, .002, .004, z + H + .015, 24, 6, -5, (1, (1, .75, .5)[e], 1)); picado(p, lambda i: migaja("hierba", i % 3, "#a8b86a"), 24 - 6 * e, .017, z + H + .0225, 6, .002, .004, s=(.0014, .003)); hilo(p, [(-.014, -.004, z + H + .0235), (.0, .008, z + H + .0240), (.014, -.004, z + H + .0235)], .0014, ACEITE)
        cama(p, lambda i: trozo("queso", i % 4, .014, .012, .010, FETA, .12), int(7 * f), R * .8, z + .016, H, 11); gotas(p, [(*pol(.076, 24 * i), .0036 - .0008 * (i % 3)) for i in range(11)], ACEITE, z + .001, .35); cilantro(p, int(16 * f), R * .8, z + H + .012, 8)
    else: charco(p, orilla(.034, 5, .25), .0010, ACEITE, z, .0, 0, 5, 34); picado(p, lambda i: trozo("queso", i % 4, .006, .005, .004, FETA, .3), 9, .04, z + .002, 6); [p.pon(bola(.0040, "semilla", "#a86a3c", .3, 60, sx=1.6), *pol(.045, 40 + 24 * i), z + .003, 50 * i) for i in range(5)]; p.pon(aro(.0165, .003, .003, "cebolla", "#ffffff", .7), .01, .02, z + .002); cruzados(p, z + .002, .012, -.012)
FETA = "#fffcf4"


@platillo("carpaccio", "Carpaccio de res con arúgula", "crudo")
def carpaccio(p, e):
    pl, z = plato(.155, "blanca", "coupe"); p.pon(pl); q = g(4); PO = [(*pol(.078, 45 * i), 45 * i) for i in range(8)] + [(*pol(.038, 60 * i + 20), 60 * i) for i in range(6)] + [(0, 0, 10)]; n = {0: 15, 1: 11, 2: 7, 3: 3, 4: 0}[e]; PO.sort(key=lambda a: a[1] - .4 * a[0])
    for i, (x, y, a) in enumerate(PO[15 - n:]): p.pon(_laja_res(i % 4), x, y, z + .0007 + .0006 * (i % 3) - (.0 if math.hypot(x, y) < .07 else 0), a + 20 * (i % 3), 0, 0)
    if e < 4:
        c = np.array(PO[15 - n:])[:, :2].mean(0) if n else np.zeros(2); f = n / 15
        for i in range(int(26 * f)): dx, dy = pol(.034 * math.sqrt(q.random()), q.random() * 360); p.pon(arugula(i % 5), c[0] + dx, c[1] + dy, z + .006 + .016 * (1 - math.hypot(dx, dy) / .036) * q.random(), q.random() * 360, q.normal(0, 26), q.normal(0, 20))
        for i in range(int(13 * f)): dx, dy = pol(.062 * math.sqrt(q.random()), i * 137); p.pon(loncha(i % 4, "queso", .030, .014, "#fff0bc", .2), c[0] + dx, c[1] + dy, z + .006 + .014 * max(0, 1 - math.hypot(dx, dy) / .04), q.random() * 360, q.normal(0, 16))
        picado(p, lambda i: bola(.0030, "lisa", "#6c7c2c", .7, 50, rug=.1, k=i % 3), int(26 * f), .080, z + .0050, 6, *(c * .6)); gotas(p, [(c[0] * .7 + a, c[1] * .7 + b, r) for a, b, r in [(q.normal(0, .045), q.normal(0, .045), .0022 + .003 * q.random()) for _ in range(int(26 * f))]], ACEITE, z + .0034, .35); p.pon(media_luna("amarillo"), .104, -.052, z + .015, 40, -38) if e < 3 else None
    else: gotas(p, [(q.normal(0, .05), q.normal(0, .05), .003 + .004 * q.random()) for _ in range(14)], ACEITE, z, .2); p.pon(arugula(1), .02, .03, z + .001, 40); picado(p, lambda i: bola(.003, "lisa", "#6c7c2c", .7, 50), 4, .06, z + .003, 5); p.pon(loncha(1, "queso", .02, .012, "#fff0bc", .2), -.04, .01, z, 20); cruzados(p, z, .015, -.012)
@guarda
def _laja_res(k): q = g(k); f1 = q.random(3) * 6; return Plato().hoja(lambda U, V: ((lambda A, R: (R * np.cos(A), R * np.sin(A), .0008 + .0030 * V ** 3 * np.clip(np.sin(A * 3 + f1[1]) + .3, 0, 1.3) + .0012 * np.sin(A * 2 + V * 4 + f1[2]) * V))(U * 2 * PI, V * .037 * (1 + .08 * np.sin(U * 2 * PI * 3 + f1[0]) + .05 * np.sin(U * 2 * PI * 5)))), 26, 5, Piel("jamon", tinte=lambda P, N: rgb("#ff9a94") * (1 - .22 * np.clip(np.hypot(P[:, 0], P[:, 1]) / .034 - .7, 0, 1))[:, None], jugo=.75), doble=False, uv=lambda u, v: np.stack([.5 + .44 * v * np.cos(u * 6.2832 + k), .56 + .40 * v * np.sin(u * 6.2832 + k)], 1))
@guarda
def arugula(k=0):
    q = g(k); c = 14 + 14 * q.random(); s = 1 if k % 2 else -1; return Plato().hoja(lambda U, V: ((U - .5) * 2 * .0095 * np.interp(V, [0, .30, .36, .46, .52, .64, .70, .86, 1], [.10, .10, .55, .75, .34, .85, .55, 1.05, .12]), V * .044 - .020, .0015 + s * c * .5 * (V * .044 - .02) ** 2 * 2 + .0014 * np.sin(V * 14 + k) + np.abs(U - .5) * .004), 4, 14, Piel("hierba", tinte=varia("#ffffff", "#e0f0b0", f=120, k=k), jugo=.35), grosor=.0003)


@platillo("pizza_lena", "Pizza del horno de leña con jamón y arúgula", mano=True, vapor=True)
def pizza_lena(p, e):
    t, z = tabla(.32, .32, .014, False); R = .142; p.torno([(R + .012, 0), (R + .016, .002), (R + .016, .012), (R + .014, .014), (0, .014)], Piel("madera", "arriba", m=.33), 64); z = .014; q = g(8); vivas = {0: 8, 1: 6, 2: 4, 3: 1, 4: 0}[e]
    ang = lambda P: np.mod(np.arctan2(P[..., 1], P[..., 0]) + PI / 2 + PI / 8 + 0, 2 * PI)
    hue = [] if vivas == 8 else [lambda P: np.maximum(-(PI - .0 - np.abs(np.mod(ang(P) - vivas * PI / 8 + 2 * PI, 2 * PI) - PI) - vivas * PI / 8) * 0 + (vivas * PI / 8 - (PI - np.abs(np.abs(np.mod(ang(P) - vivas * PI / 8, 2 * PI) - PI)))) * np.hypot(P[..., 0], P[..., 1]), -9)]
    # se quitan las rebanadas de vivas en adelante; tajos finos entre las que quedan
    def fuera_(P): a = ang(P); r = np.hypot(P[..., 0], P[..., 1]); lim = vivas * PI / 4; return np.where(a > lim, -np.minimum(a - lim, 2 * PI - a) * r, np.minimum(lim - a, a) * r)
    def tajos(P): a = np.mod(ang(P), PI / 4); r = np.hypot(P[..., 0], P[..., 1]); return np.minimum(a, PI / 4 - a) * r - .0011 + .0006 * nubes(P, 90, 2)
    b = [lambda P: np.maximum(tajos(P), -(P[..., 2] - z - .0005))] if vivas else []
    if vivas < 8 and vivas: b.append(fuera_)
    if e == 3: b.append(mordida(.012 * math.cos(-PI / 2 - PI / 8 + PI / 8), -.030, 0 if False else -90, .024, 7, 3, .1))
    if vivas:
        cor = lambda P: funde(.006, lambda Q: smax(np.hypot(Q[..., 0], Q[..., 1]) - R + .004, np.abs(Q[..., 2] - .003) - .003, .002), lambda Q: np.hypot(np.hypot(Q[..., 0], Q[..., 1]) - R + .012 + .003 * np.sin(np.arctan2(Q[..., 1], Q[..., 0]) * 7), Q[..., 2] - .0088) - .0092 * (1 + .22 * nubes(Q, 34, 2, 3)))(P - np.array([0, 0, z], F))
        p.solido(cor, ([-R - .008, -R - .008, z - .001], [R + .008, R + .008, z + .024]), .0024, Piel("masa_horno", m=.11), 2300, Piel("miga", m=.05, tinte="#fff4dc"), b, det=lambda P: .0014 * nubes(P, 90, 3), amp=.002, error=.008); Z = z + .0062; T = Plato()
        T.hoja(lambda U, V: ((lambda A, r: (r * np.cos(A), r * np.sin(A), Z + .0012 + .0008 * nubes(np.stack([r * np.cos(A), r * np.sin(A), 0 * r], -1), 80, 2)))(U * 2 * PI, V * (R - .019) * (1 + .02 * np.sin(U * 40)))), 96, 9, Piel("salsa_roja", m=.09, tinte="#fff0e0", jugo=.7), doble=False, uv=lambda u, v: np.stack([np.abs(np.mod(.5 + 1.4 * v * np.cos(u * 6.2832) + 2, 2) - 1), np.abs(np.mod(.5 + 1.4 * v * np.sin(u * 6.2832) + 2, 2) - 1)], 1))
        for i in range(17): d, a = (R - .034) * math.sqrt((i + .5) / 17), i * 137.5; x, y = pol(d, a); charco(T, orilla(.0225 + .006 * q.random(), i, .20), .0042, Piel("gratin", m=.09, tinte="#fff6e6", jugo=.35), Z + .0014, x, y, 5, 26, rizo=.2)
        for i in range(8): a = 45 * i + 2; x, y = pol(.066 + .026 * (i % 2), a - 90); T.pon(loncha(i % 5, "jamon", .066, .038, "#ffe8e0", .4), x, y, Z + .0065, a + 60 * q.random(), q.normal(0, 6))
        for i in range(12): x, y = pol(.030 + .080 * q.random(), 30 * i + 8); T.pon(Plato().pon(bola(.0105, "pulpa", "#e8341c", .8, 120, sz=.62), 0, 0, 0), x, y, Z + .006, 0)
        for i in range(34): x, y = pol(.098 * math.sqrt(q.random()), q.random() * 360); T.pon(arugula(i % 5), x, y, Z + .009 + .010 * q.random(), q.random() * 360, q.normal(0, 24), q.normal(0, 24))
        for i in range(12): x, y = pol(.10 * math.sqrt(q.random()), q.random() * 360); T.pon(loncha(i % 4, "queso", .026, .013, "#fff0bc", .2), x, y, Z + .014, q.random() * 360, q.normal(0, 18))
        T.partes = [w for w in [{**w, "T": w["T"][une(*[(lambda a: lambda P: a(P) - .0004)(a) for a in b[1:]])(w["P"][w["T"]].mean(1).astype(F)) > 0]} if len(b) > 1 else w for w in T.partes] if len(w["T"])]; p.pon(T)
    if e:
        migas(p, 9 * e, .09, z, "masa_horno", 3, (.0015, .005)); gotas(p, [(.05, -.05, .004), (-.04, -.08, .003), (.02, .06, .005), (-.07, .02, .003)][:e], Piel("salsa_roja", jugo=.7), z, .2)
        for i in range((0, 1, 2, 4, 5)[e]): x, y = pol(.085, -150 + 47 * i if e > 1 else 150); _orillita(p, x, y, z, 60 * i + 40, i)
        if e > 2: embarrada(p, -.05, .02, .05, .05, .04, Piel("salsa_roja", jugo=.6), z, 3, 4); p.pon(arugula(2), .03, .02, z + .001, 30)
def _orillita(p, x, y, z, rz, k):
    """La orilla que siempre se queda en el plato."""
    a = np.linspace(-.36, .36, 7); R = .10; pts = np.stack([R * np.cos(a) - R, R * np.sin(a), .0095 + 0 * a], 1); Q = Plato().solido(tubo(pts, [.0085, .0100, .0092, .0104, .0096, .0100, .0080]), ([-.022, -.050, -.002], [.014, .050, .022]), .0020, Piel("masa_horno", m=.08), 260, Piel("miga", m=.04, tinte="#fff4dc"), [mordida(-.032, 0, 0, .024, 8, k, .1)], det=lambda P: .0014 * nubes(P, 90, 3, k), amp=.002, error=.01); return p.pon(Q, x, y, z, rz)


@platillo("tabla_quesos", "Tabla de quesos y jamón serrano", "centro", mano=True)
def tabla_quesos(p, e):
    t, z = tabla(.38, .215, .018); p.pon(t); q = g(5); f = (1, .75, .5, .22, 0)[e]
    def cuña(x, y, rz, celda, tinte, corteza, h=.034, L=.074, w=.034, qu=None, hoyos=False, jugo=.15):
        c = [(0, 0), (L, -w / 2), (L * 1.03, 0), (L, w / 2)]; g_ = prisma(c, h, .0016); F_ = (lambda P: np.maximum(g_(P), -np.minimum.reduce([largo(P - np.array(o, F)) - r for o, r in (((.030, -.010, .024), .0055), ((.052, -.015, .012), .0070), ((.046, .004, .034), .006), ((.062, .006, .035), .005))]))) if hoyos else g_
        co = lambda P, N: np.where(((P[:, 0] > L * .965) | (((P[:, 2] < .0014) | (P[:, 2] > h - .0014)) & (corteza is not None and corteza[1])))[:, None], rgb(corteza[0]) if corteza else rgb(tinte), rgb(tinte)); p.pon(Plato().solido(F_, ([0, -w / 2, 0], [L * 1.03, w / 2, h]), .0017, Piel(celda, m=.05, tinte=co, jugo=jugo), 560, Piel(celda, m=.05, tinte=tinte, jugo=jugo), qu, det=lambda P: .0006 * nubes(P, 160, 3), amp=.0008, error=.01), x, y, z, rz)
    ta = lambda c: [medio([-1, 0, 0], -c)] if c else None
    if e < 4: cuña(-.150, .046, -8, "queso", "#ffcf6c", ("#8a5a24", False), qu=ta((0, .018, .036, .052)[e])); cuña(-.060, .062, 14, "azul", "#ffffff", ("#d8c8a0", False), .030, qu=ta((0, 0, .024, .050)[e]), jugo=.3)
    if e < 3: cuña(-.156, -.040, 10, "crema", "#fff2cc", ("#fffdf6", True), .024, .070, .040, ta((0, .020, .044)[e]), jugo=.45)
    for i in range(int(7 * f)): p.pon(cubito("queso", .0135, i % 5, "#ffdf94", .1, .04, .0014), -.056 + .015 * (i % 4), .012 + .014 * (i // 4), z + .0068, 14 * i)
    for i in range(int(11 * f)): p.pon(loncha(i % 6, "jamon", .058, .032, "#ffe4da", .5), -.052 + .0165 * (i % 6), -.056 + .026 * (i // 6), z + .003 + .004 * (i // 6), 60 + 23 * i, q.normal(0, 14), q.normal(0, 8))
    for i in range(int(8 * f)): p.pon(rodaja("salami", .0180, .0016, k=i % 3), .062 + .0125 * i * math.cos(.5), -.070 + .0070 * i, z + .003 + .0010 * i, 40 * i, 12, -8)
    for i in range(int(30 * f)): u = i / 30; a = i * 137.5; d = .030 * math.sqrt(1 - u); dx, dy = pol(d, a); p.pon(uva(i % 3), .058 + dx * 1.25, .062 + dy * .8, z + .009 + .018 * u, 30 * i)
    if e < 4: p.tira([(.050, .062, z + .026), (.044, .072, z + .036), (.030, .080, z + .034)], .0017, Piel("semilla", tinte="#9a7a3c"), 6)
    for i in range(int(7 * f)): p.pon(rebanada_pan_(i % 3), .120 + .004 * (i % 2), -.012 + .0125 * i, z + .012, 6 * i - 20, 62, 0)
    for i in range(int(15 * f)): dx, dy = pol(.016 * math.sqrt(q.random()), q.random() * 360); p.pon(trozo("semilla", i % 4, .017, .012, .008, "#ffe0b0", .2), .002 + dx, .010 + dy, z + .005 + .004 * (i % 3), i * 50, 20)
    for i in range((3, 2, 1, 1)[e] if e < 4 else 0): p.pon(_higo(), .128 - .030 * i, -.058 + .010 * (i % 2) - (.0 if i < 2 else -.004), z + .0005, 80 * i)
    s, ri = salsero("crema", .024, .020); p.pon(s, .166, -.046, z); charco(p, ri(.014) * .97 if e < 4 else orilla(.012, 2, .2), .0014, Piel("lisa", "arriba", m=.06, tinte="#f0a020", jugo=1), z + (.0150, .013, .010, .007, .004)[e], .166, -.046, 5, 26); p.pon(ramito(3), .030, -.030, z + .010, 30) if e < 3 else None
    if e: migas(p, 9 * e, .13, z, "tostado", 3, (.0014, .005), sy=.5); picado(p, lambda i: trozo("queso", i % 4, .007, .006, .005, "#ffd888", .1), 3 * e, .10, z + .002, 5, -.05, .02, .4)
    if e == 4: cu = [(-.150, .045), (-.060, .070)]; [p.pon(Plato().solido(caja(.004, .036, .030, .001), ([-.003, -.019, 0], [.003, .019, .030]), .0014, Piel("queso", m=.04, tinte="#a8783c"), 90), x + .06, y, z, 10 * i) for i, (x, y) in enumerate(cu)]; p.tira([(.050, .062, z + .003), (.044, .078, z + .003), (.026, .082, z + .003)], .0017, Piel("semilla", tinte="#9a7a3c"), 6); p.pon(uva(1), .07, .05, z + .008); embarrada(p, .10, -.05, .15, -.03, .02, Piel("lisa", tinte="#f0a020", jugo=1), z, 3, 3)
@guarda
def uva(k=0): return Plato().pon(bola(.0092, "pulpa", ("#6a1e3c", "#7c2848", "#54183a")[k], .55, 110, sx=1.12, k=k))
@guarda
def rebanada_pan_(k=0): return rebanada_pan(Plato(), 0, 0, 0, a=.066, b=.040, h=.0085, k=k, tris=240)
@guarda
def _higo():
    f = lambda P: smax(largo(P / np.array([1, 1, 1.12 + 0], F) * np.stack([1 + .20 * P[..., 0] / .018, np.ones(P.shape[:-1]), np.ones(P.shape[:-1])], -1).astype(F)) - .0175, -P[..., 2] * 0 - 1, .001); de = lambda P, N: (lambda d: np.stack([np.interp(d, [0, .55, .72, .9, 1], [.86, .82, .98, .92, .36]), np.interp(d, [0, .55, .72, .9, 1], [.34, .22, .72, .84, .16]), np.interp(d, [0, .55, .72, .9, 1], [.26, .22, .50, .60, .30])], 1))(np.hypot(P[:, 0], P[:, 1]) / .0175); return Plato().pon(Plato().solido(f, ([-.022, -.018, -.02], [.022, .018, .02]), .0015, Piel("mora", m=.07, tinte="#d8c0e0", jugo=.2), 240, Piel("fresa", m=.045, tinte=de, jugo=.7), [lambda P: -(P[..., 2] - .002)], error=.012), 0, 0, .0165)
from cocina_parrilla import ramito  # noqa: E402


@platillo("shakshuka", "Shakshuka mediterránea", "desayuno", "desayuno", vapor=True)
def shakshuka(p, e):
    t, z0 = tabla(.24, .22, .012, False); p.pon(t); s, z = sarten(.098, .036); p.pon(s, 0, 0, z0, 128); z += z0; q = {0: None, 1: [cucharada(.030, -.055, z + .01, .036)], 2: [cucharada(.030, -.055, z + .01, .036), cucharada(-.022, -.052, z + .01, .036), cucharada(.055, -.015, z + .01, .034)], 3: [cucharada(.030, -.055, z + .01, .036), cucharada(-.022, -.052, z + .01, .036), cucharada(.055, -.015, z + .01, .036), cucharada(-.056, -.020, z + .01, .036), cucharada(.004, -.008, z + .01, .036), cucharada(.05, .034, z + .01, .03)]}.get(e)
    if e < 4:
        monte(p, 0, 0, z, .082, .015, Piel("salsa_roja", m=.06, tinte="#fff0dc", jugo=.9), q, 3, 1, 1900, .0024, 120, .0022, plano=.004); embarrada(p, -.05, -.05, .05, -.03, .06, Piel("salsa_roja", m=.05, tinte="#e8c0a8", jugo=.7), z + .0004, 4, 6) if e else None; T = Plato(); zt = z + .015
        for i, (x, y) in enumerate(((-.036, .020), (.034, .030), (.004, -.034))): huevo(T, x, y, zt - .001, i + 2, .031, 1.0 if e == 0 or i == 0 and e < 3 else 0)
        for i in range(16): dx, dy = pol(.070 * math.sqrt(g(i).random()), 137 * i); T.pon(aro(.013, .0044, .0044, "pulpa", ("#d8301a", "#f0a81c")[i % 2], .4, i % 4), dx, dy, zt + .001, 50 * i, 12)
        picado(T, lambda i: trozo("queso", i % 4, .009, .008, .006, FETA, .12), 14, .068, zt + .002, 5); cilantro(T, 30, .072, zt + .004, 6); T.muerde(q); p.pon(T)
    else: embarrada(p, -.06, -.03, .06, .03, .11, Piel("salsa_roja", m=.05, tinte="#e8c0a8", jugo=.7), z, 4, 9); picado(p, lambda i: trozo("queso", i % 4, .006, .005, .004, FETA, .12), 6, .05, z + .002, 5); cilantro(p, 5, .06, z + .001, 6)
    for i in range((2, 2, 1, 1, 0)[e]): rebanada_pan(p, .118 - .016 * i, -.070 + .034 * i, z0 + .010 + .012 * i, 30 + 20 * i, 14, 10, .092, .054, .013, [mordida(-.040, 0, 0, .020, 7, 3, .1)] if e in (1, 3) else None, i)
    if e: migas(p, 9 * e, .05, z0, "tostado", 3, (.0014, .005), x=.09, y=-.06)
    if e == 4: p.pon(cubierto("cuchara"), -.01, .0, z + .003, 40)


@platillo("desayuno_isla", "Desayuno de la isla", "desayuno", "desayuno", vapor=True)
def desayuno_isla(p, e):
    pl, z = plato(.155, "crema", "coupe"); p.pon(pl); n = (2, 2, 1, 1, 0)[e]
    if e < 4:
        qb = [mordida(-.050, 0, 0, .021, 7, 3, .1), mordida(-.026, -.002, 0, .022, 7, 4, .1)][:(0, 1, 1, 2)[e]] or None; T = Plato(); rebanada_pan(T, 0, 0, 0, a=.112, b=.070, h=.014, quita=qb, k=2, tris=640); M = Plato(); monte(M, 0, 0, .0128, .047, .010, Piel("crema", m=.05, tinte=varia("#c3d46a", "#a9c24e", "#d6e08c", f=120, k=2), jugo=.35), qb, 4, .60, 620, .0020, 170, .0016); huevo(M, .010, .002, .0215, 4, .027, 1.0 if e < 2 else 0); picado(M, ajonjoli(), 16, .036, .0235, 5, sy=.6, incl=90); picado(M, lambda i: migaja("salsa_roja", i % 3), 18, .034, .0238, 6, sy=.6, s=(.0014, .0028)); microhojas(M, -.020, .006, .0225, 3, .006, 2); M.muerde(qb); T.pon(M); p.pon(T, -.030, -.026, z, 14)
        for i in range((4, 3, 2, 1)[e]): p.pon(tocino(i % 4, .100, .015), .014 + .003 * i, .052 + .0135 * i, z + .002 + .003 * (i % 2), -10 + 5 * i, 8)
        for i in range((4, 3, 2, 1)[e]): dx, dy = pol(.012, 90 * i); p.pon(bola(.0110, "pulpa", ("#e8301a", "#f05a20")[i % 2], .85, 130), .088 + dx, .014 + dy, z + .0105); p.pon(aro(.003, .0012, .001, "hierba"), .088 + dx, .014 + dy, z + .0212)
        for i in range((6, 4, 3, 1)[e]): dx, dy = pol(.017 * math.sqrt((i + .5) / 6), 137 * i); p.pon(trozo("papa", i % 4, .021, .017, .014, "#ffe8c0", .3, 100, .05), -.086 + dx, .058 + dy, z + .0075, 50 * i)
        for i in range((3, 2, 1, 0)[e]): p.pon(hongo_laja(i), .082 + .010 * i, -.050 + .013 * i, z + .002 + .003 * i, 40 * i, 10)
        microhojas(p, .050, -.070, z + .001, 7 - 2 * e, .016, 8); sal(p, [(-.02 + g(i).normal(0, .02), -.024 + g(i + 40).normal(0, .012), z + .0365) for i in range(10)] if e < 2 else [], 3)
    else: embarrada(p, -.05, -.04, .02, -.01, .03, Piel("lisa", tinte="#ff9d0e", jugo=.9), z, 3, 4); embarrada(p, -.06, .0, .0, .02, .03, Piel("crema", tinte="#b9cf5a"), z, 5, 4); p.pon(trozo("tocino", 1, .018, .010, .003, "#ffe0c0", .7), .04, .05, z + .002, 40); [p.pon(aro(.003, .0012, .001, "hierba"), .08, .01 + .008 * i, z + .001) for i in range(3)]; cruzados(p, z, .015, -.012)
    if e: migas(p, 10 * e, .06, z, "tostado", 3, (.0014, .005), x=-.03, y=-.03)
