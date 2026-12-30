# RLR · Isla La Encantada — Ricardo López Reyero
# Cocina mexicana: tacos, enchiladas, moles, sopas y antojitos. No se corre: lo recorre fabrica.py.
from despensa import *  # noqa: F401,F403
from despensa import g, guarda, pol, rad
from receta import platillo

_RLR = "Ricardo López Reyero"
SR = Piel("salsa_roja", m=.05, jugo=.8); SV = Piel("salsa_verde", m=.05, jugo=.8); CREMA = Piel("crema", m=.05, jugo=.55); GUACA = Piel("crema", m=.05, tinte=varia("#c3d46a", "#a9c24e", "#d6e08c", f=120, k=2), jugo=.35); MOLE = Piel("mole", m=.09, tinte="#ffe8dc", jugo=.9); FRIJOL = Piel("frijol", m=.05, jugo=.5)
FRESCO = "#fffaf0"


def queso_fresco(p, n, r, z, k=0, x=0, y=0, zf=None, s=(.6, 1.2)): return picado(p, lambda i: trozo("queso", i % 4, .0056, .0046, .0036, FRESCO, .06, 44), n, r, z, k, x, y, s=s, incl=70, zf=zf)
def cilantro(p, n, r, z, k=0, x=0, y=0, zf=None, sy=1.0): return picado(p, lambda i: hojita(i % 5, .0085, .0075), n, r, z, k, x, y, incl=50, zf=zf, sy=sy)
def cebollita(p, n, r, z, k=0, x=0, y=0, zf=None, tinte="#ffffff"): return picado(p, lambda i: cubito("cebolla", .0040, i % 4, tinte, .6, .02), n, r, z, k, x, y, incl=60, zf=zf)
def curtida(p, n, r, z, k=0, x=0, y=0, zf=None, sy=1.0): return picado(p, lambda i: aro(.010, .0022, .0020, "cebolla", "#ff8fc0", .42, i % 4), n, r, z, k, x, y, incl=35, zf=zf, sy=sy)
def salsita(p, x, y, z, piel, nivel=1.0, loza="negra", r=.025): s, ri = salsero(loza, r, .019); p.pon(s, x, y, z); h = .004 + .0105 * nivel; return charco(p, ri(h) * .985 if nivel > .15 else orilla(ri(h) * .8, 3, .2), .0014, piel, z + h, x, y, 5, 26, rizo=.25)


def comidos(n, e, bocas=True):
    """De n piezas que se comen con la mano: cuáles quedan enteras, cuál va mordida y cuánto."""
    q = [(n, 0), (n - 1 if n > 1 else 1, 2 if n > 1 else 1), (max(1, n // 2) if n > 2 else 1, 1), (0, 2) if n > 1 else (0, 3), (0, 0)][e]; return q


def boca_taco(cuantas, r=.066): return [mordida(r * 1.00, 0, 180, .021, 6, 4, .06, 0), mordida(r * .58, 0, 180, .022, 7, 5, .06, 0), mordida(r * .1, 0, 180, .023, 7, 6, .06, 0)][:cuantas] or None


def fila_tacos(p, e, z, relleno, azul=False, n=3, sep=.047, rz=8, abre=.0165):
    ent, mord = comidos(n, e); ys = [(i - (n - 1) / 2) * sep for i in range(n)]; quedan = ys[::-1][:ent + (1 if mord else 0)][::-1] if e < 4 else []
    for j, y in enumerate(quedan):
        b = boca_taco(mord) if mord and j == 0 else None; T = Plato(); taco(T, 0, 0, 0, 0, abre=abre, quita=b, azul=azul, k=j); R = Plato(); relleno(R, j, b); R.muerde([(lambda f: lambda P: f(P) - .001)(q) for q in b] if b else None); T.pon(R); p.pon(T, .004 * (j % 2), y + .002, z, rz + 3 * j)
    return p


@platillo("tacos_camaron_pastor", "Taco de camarón al pastor", "entrada", mano=True)
def tacos_camaron_pastor(p, e):
    pl, z = pizarra(.27, .185); p.pon(pl)
    def rel(R, j, b):
        lechuga(R, 40 + j, -.045, 0, .020, 0, r0=.004, r1=.040, arco=150, rizo=.006, nu=34, nv=4)
        q = g(j)
        for i in range(4): R.pon(camaron(i % 2, 1.05, tinte="#ffb48a", jugo=.8), -.038 + i * .025, q.normal(0, .002), .033 + .003 * (i % 2), 90 + 40 * i, 62, 0)
        picado(R, lambda i: cubito("pulpa", .0068, i % 4, "#ffd23a", .7), 9, .045, .044, j, sy=.22); curtida(R, 7, .045, .045, j + 3, sy=.25); cilantro(R, 7, .045, .048, j + 5, sy=.25)
        hilo(R, [(-.045, .006, .047), (-.02, -.006, .050), (.005, .006, .049), (.03, -.005, .050), (.045, .004, .047)], .0014, Piel("lisa", tinte="#d8451a", jugo=.9))
    fila_tacos(p, e, z, rel); salsita(p, .098, .060, z, SR, (1, .8, .6, .35, .12)[e]); limones(p, [(.100, -.012, 20), (.103, -.052, 70)][:(2, 2, 1, 1, 0)[e]], z)
    if e: migas(p, 6 * e, .06, z, "tortilla", 2); gotas(p, [(-.02, -.05, .004), (.02, -.062, .0028), (-.05, -.03, .002)][:e], Piel("lisa", tinte="#d8451a", jugo=.9), z)
    if e == 4: p.pon(rodaja("citrico", .018, .003, medio_=True), .10, -.03, z, 40); cilantro(p, 4, .05, z + .001, 9); curtida(p, 3, .05, z + .001, 4); embarrada(p, -.04, .01, .03, .03, .016, SR, z, 3)


@platillo("tacos_rib_eye_tuetano", "Taco de rib eye con tuétano", "entrada", mano=True)
def tacos_rib_eye(p, e):
    pl, z = tabla(.28, .185, .015, False); p.pon(pl)
    def rel(R, j, b):
        monte(R, 0, 0, .012, .044, .020, GUACA, None, j, .26, 220, .0009)
        for i in range(12): q = g(j * 20 + i); R.pon(cubito("res" if i % 3 == 0 else "asado", .013, i % 5, "#f0c4ac" if i % 3 == 0 else "#ffe8d4", .75, .020 if i % 3 == 0 else .05, .0022, .010, .0085), -.042 + i * .0076, q.normal(0, .004), .035 + .005 * q.random() + .004 * (i % 2), q.random() * 180, q.normal(0, 25))
        for i in range(3): R.pon(trozo("lisa", i, .013, .009, .006, "#eebf78", 1.0, m=.03), -.028 + i * .026, .002, .046, 40 * i)
        cebollita(R, 6, .040, .049, j, tinte="#ffe2b8"); cilantro(R, 6, .040, .050, j + 5, sy=.25)
    fila_tacos(p, e, z, rel, True, 2, .060, 6); q = (1, .8, .55, .3, .1)[e]
    tuetano(p, .104, 0, z, 90, .118, (1, .75, .45, .2, 0)[e])
    if e < 3: sal(p, [(.104 + g(i).normal(0, .004), -.045 + i * .006, z + .0235) for i in range(14)], 1); microhojas(p, .104, .030, z + .022, 2, .006, 2)
    if e == 4: embarrada(p, -.05, -.02, .04, .03, .02, GUACA, z, 2); migas(p, 14, .07, z, "tortilla", 2, tinte="#8f9fd0")
    salsita(p, -.098, .066, z, SV, q, "negra", .020)
    if 0 < e < 4: migas(p, 5 * e, .06, z, "tortilla", 2, tinte="#8f9fd0")


@platillo("tacos_al_pastor", "Tacos al pastor del trompo", "entrada", mano=True)
def tacos_al_pastor(p, e):
    pl, z = plato(.135, "talavera", "ala"); p.pon(pl); ent, mord = comidos(4, e); sitios = [(-.046, .040), (.046, .044), (-.044, -.044), (.046, -.040)]; quedan = sitios[:ent + (1 if mord else 0)] if e < 4 else []
    for j, (x, y) in enumerate(quedan):
        T = Plato(); b = [mordida(.044, -.004, 180, .017, 6, 4, .06), mordida(.018, -.010, 180, .018, 6, 5, .06), medio([1, 0, 0], .024)][:mord + (mord > 1)] if mord and j == len(quedan) - 1 else None
        for h in (0, .0016): T.solido(disco(.0455, .0018, .0008, onda=lambda A: .0010 * np.sin(5 * A + j)), ([-.047, -.047, 0], [.047, .047, .0018]), .0014, Piel("tortilla", "arriba", m=.093, gira=j * 50, tinte="#fff6e2"), 210, quita=b, error=.02); ondea(T, lambda X: h + .0008 * np.sin(X * 90) + .0008)
        R = Plato(); q = g(j)
        for i in range(22): dx, dy = pol(.030 * math.sqrt(q.random()), q.random() * 360); R.pon(loncha(i % 5, "adobada", .023, .014, "#ffe6cc", .7), dx, dy, .003 + .008 * (1 - math.hypot(dx, dy) / .034) * q.random() + .003, q.random() * 360, q.normal(0, 22), q.normal(0, 22))
        picado(R, lambda i: cubito("pulpa", .0062, i % 4, "#ffcf30", .7), 6, .024, .014, j); cebollita(R, 10, .026, .014, j + 2); cilantro(R, 8, .026, .015, j + 4); R.muerde(b); p.pon(T.pon(R), x, y, z + .0005, 20 * j)
    p.pon(salsero("negra", .021, .017)[0], 0, 0, z); charco(p, .017, .0012, SR if e < 4 else SR.con(tinte="#e8d0c0"), z + (.0125, .011, .009, .006, .0035)[e], 0, 0, 4, 24, rizo=.2)
    if e < 3: limones(p, [(.004, .072, 10), (-.004, -.076, 190)][:2 - e // 2], z + .001)
    if e: migas(p, 7 * e, .07, z, "tortilla", 2); picado(p, lambda i: cubito("cebolla", .004, i % 4), 3 * e, .07, z + .002, 6)
    if e == 4: embarrada(p, -.06, .03, -.01, .055, .018, SR, z, 1); gotas(p, [(.04, .03, .005), (.055, -.02, .003), (-.03, -.05, .004)], Piel("caldo", tinte="#e07a2a", jugo=1), z, .2); p.pon(rodaja("citrico", .018, .003, medio_=True), .04, -.05, z, 70); cilantro(p, 6, .06, z + .001, 9); p.pon(servilleta(), .03, .02, z + .002, 30, s=.6)


@platillo("tostadas_atun", "Tostadas de atún fresco estilo Baja", "crudo", mano=True)
def tostadas_atun(p, e):
    pl, z = plato(.140, "negra", "coupe"); p.pon(pl); ent, mord = comidos(3, e); sit = [(-.050, .026), (.052, .034), (.004, -.050)]; quedan = sit[:ent + (1 if mord else 0)] if e < 4 else []
    for j, (x, y) in enumerate(quedan):
        b = [mordida(.052, -.004, 180, .019, 6, 4, .06), mordida(.026, -.012, 180, .019, 6, 5, .06), medio([1, 0, 0], .031)][:mord + (mord > 1)] if mord and j == len(quedan) - 1 else None; T = Plato(); T.solido(disco(.050, .0022, .0009, onda=lambda A: .0014 * np.sin(4 * A + j)), ([-.052, -.052, 0], [.052, .052, .0022]), .0015, Piel("totopo", "arriba", m=.104, gira=j * 40), 330, quita=b, error=.02); ondea(T, lambda X: .0012 * np.sin(X * 80 + j) + .0014)
        R = Plato(); charco(R, orilla(.043, j, .05), .0018, Piel("lisa", tinte="#f0a070", jugo=.5), .003, seg=30); q = g(j)
        for i in range(6): a = i * 60 + 10 * j; dx, dy = pol(.030, a); R.pon(rodaja("pepino", .0120, .0014, k=i % 3), dx, dy, .0052, a, 9, 0)
        for i in range(15): u = i / 14; dx, dy = pol(.024 * (1 - u) ** .6, i * 137.5); R.pon(cubito("atun", .0118, i % 5, "#ffffff", .85, .035), dx, dy, .0095 + .013 * u, q.random() * 90, q.normal(0, 14), q.normal(0, 14))
        for i in range(3): R.pon(laja_aguacate(), -.016 + .010 * i, .019, .0105 + .001 * i, 20 * i - 20, -24, 0, .62)
        for i in range(7): dx, dy = pol(.016 * math.sqrt(q.random()), q.random() * 360); R.pon(aro(.0065, .0016, .0018, "frito", "#ffd9a0", .7, i % 4), dx, dy, .0265, q.random() * 360, q.normal(0, 40))
        picado(R, ajonjoli(), 12, .028, .024, j, incl=90); microhojas(R, 0, 0, .028, 3, .006, j); hilo(R, [(-.03, -.02, .014), (-.012, .008, .024), (.004, -.014, .024), (.018, .010, .022), (.03, -.012, .013)], .0012, Piel("lisa", tinte="#e8803c", jugo=.8)); R.muerde(b); p.pon(T.pon(R), x, y, z + .0004, 25 * j)
    limones(p, [(.086, -.040, 60)][:e < 3], z + .002)
    if e: migas(p, 9 * e, .07, z, "totopo", 2, (.0015, .006)); picado(p, ajonjoli(), 5 * e, .07, z + .001, 5, incl=90)
    if e == 4: embarrada(p, -.05, .0, .02, .035, .02, Piel("lisa", tinte="#f0a070", jugo=.6), z, 3); gotas(p, [(-.03, -.03, .006), (.03, -.02, .004), (.05, .03, .003)], Piel("caldo", tinte="#7a3a1a", jugo=1), z, .15); p.pon(totopo(2, .022), .02, .02, z + .001, 40); p.pon(rodaja("citrico", .018, .003, medio_=True), .075, -.035, z, 60)


@platillo("enchiladas_suizas", "Enchiladas suizas de pollo orgánico", vapor=True)
def enchiladas_suizas(p, e):
    pl, z = plato(.150, "terracota", "ala"); p.pon(pl); n = 3; quita = {0: [], 1: [medio([0, -1, 0], .030)], 2: [medio([0, -1, 0], -.005)], 3: [medio([0, -1, 0], -.040)], 4: None}[e]; salsa = Piel("salsa_verde", m=.05, tinte="#fff4c8", jugo=.85)
    charco(p, orilla(.098, 2, .05), .0042, salsa, z, -.012, 0, 6, 56, sy=.86, rizo=.2) if e < 4 else [embarrada(p, -.09, -.02, .05, .05, .05, salsa, z, 3, 6), embarrada(p, -.05, -.06, .04, -.02, .03, salsa, z, 5, 4)]
    def ench(P): return np.minimum.reduce([smax(np.hypot((P[..., 0] - x) / 1.12, P[..., 2] - .0135) - .0150, np.abs(P[..., 1]) - .070 + .003 * np.sin(x * 300), .006) for x in (-.056, -.018, .020)])
    if quita is not None:
        x = lambda P: smax(ench(P), -P[..., 2] - .0005, .003); rel = lambda P, N: np.where((np.abs(np.minimum.reduce([np.hypot((P[:, 0] - q) / 1.12, P[:, 2] - .0135) for q in (-.056, -.018, .020)]) - .0130) < .0011)[:, None], rgb("#d9b468"), rgb("#fff2dc"))
        p.solido(en(x, 0, 0, z + .001), ([-.08, -.075, z], [.042, .075, z + .032]), .0020, Piel("tortilla", m=.08, tinte="#f6e2a0", jugo=.4), 900, Piel("hebra", m=.03, tinte=rel, jugo=.35), quita, error=.012)
        capa = lambda P: smax(np.abs(ench(P - np.array([0, 0, z + .001], F)) - .0016) - .0021, np.maximum(np.abs(P[..., 1]) - .060 - .007 * np.sin(P[..., 0] * 130) - .006 * nubes(P, 90, 2), z + .0090 + .006 * nubes(P, 80, 2, 4) - P[..., 2]), .002)
        p.solido(capa, ([-.082, -.078, z + .002], [.046, .078, z + .036]), .0019, Piel("gratin", m=.07, tinte="#ffe6b4", jugo=lambda P, N: .25 + .5 * np.clip(nubes(P, 60, 2) + .4, 0, 1)), 1500, Piel("queso", m=.05, tinte="#ffe9ac", jugo=.6), quita, det=lambda P: .0011 * nubes(P, 170, 3, 2), amp=.0014, error=.01)
        G = Plato(); zf = lambda X, Y: z + .001 - float(np.argmax(ench(np.stack([np.full(60, X), np.full(60, Y), np.linspace(.034, .0, 60)], 1).astype(F)) < 0)) * .034 / 59 + .034 + .0035
        hilo_sobre(G, [(-.070 + t * .0115, .046 * (-1) ** t) for t in range(10)], lambda X, Y: max(zf(X, 0), z + .012) if abs(X + .018) < .056 else z + .006, .0019, CREMA, 90)
        curtida(G, 9, .035, 0, 3, -.018, .0, zf); cilantro(G, 12, .040, 0, 5, -.018, .0, zf); p.pon(G.muerde([(lambda f: lambda P: f(P) - .002)(q) for q in quita]))
    m = (0, 0, 0, 1, 2)[e]
    if m < 2: monte(p, .086, .034, z, .031, .017, FRIJOL.con(tinte="#ffe8dc"), [cucharada(.07, .02, z + .012, .022)] if m else None, 2, 1.1, 500, .0014, 160); queso_fresco(p, 14 - 8 * m, .018, z + .017 - .004 * m, 4, .088, .038)
    else: embarrada(p, .06, .02, .10, .05, .03, FRIJOL, z, 4)
    if 0 < e < 4: embarrada(p, -.07, -.062 + .0, .02, -.055, .02, salsa, z + .0005, 2, 3)
    if e == 4: picado(p, lambda i: deshebrada(i % 3, .012, n=2), 4, .05, z + .001, 3); cilantro(p, 5, .06, z + .001, 5); cruzados(p, z, .015, -.01)


@platillo("mole_pato", "Mole poblano con pechuga de pato", vapor=True)
def mole_pato(p, e):
    pl, z = plato(.150, "crema", "coupe"); p.pon(pl); R = orilla(.082, 5, .09)
    if e < 4: charco(p, R, .0050, MOLE, z, -.012, -.006, 8, 64, sy=.86, rizo=.35, k=2)
    else: embarrada(p, -.08, -.03, .05, .02, .06, MOLE, z, 3, 8); embarrada(p, -.03, .03, .04, .05, .025, MOLE, z, 5, 4)
    n = (7, 5, 3, 1, 0)[e]
    for i in range(n):
        j = 6 - i; an = -24 + j * 8; t = (j - 3) / 3; S = _rebanada_pato(j % 3); p.pon(S, -.012 + .052 * t, .002 - .012 * t * t, z + .0130, 82 - 9 * t, -56, 0)
    if e < 4: picado(p, ajonjoli(), (46, 34, 22, 12)[e], .050, z + .0048, 4, -.012, -.030, .6, s=(1.1, 1.5), incl=90)
    m = (0, 0, 1, 2, 3)[e]
    if m < 3: arroz(p, .066, .064, z, .031, .023, quita=[cucharada(.045, .048, z + .015, .021), cucharada(.066, .062, z + .016, .023)][:m] or None, k=4)
    for i in range((4, 3, 2, 1, 0)[e]): p.pon(_platano(i % 2), .012 + i * .014, .083 - .004 * i, z + .004 + .002 * i, 20 * i, 14, 0)
    if e < 4: microhojas(p, -.004, .018, z + .030 if n > 2 else z + .006, 4, .008, 2)
    else: migas(p, 7, .05, z, "arroz", 3, (.002, .0045), x=.05, y=.05); picado(p, ajonjoli(), 9, .06, z + .001, 5, incl=90); cruzados(p, z, .02, -.012)
@guarda
def _rebanada_pato(k):
    c = [(.029 * math.cos(t) * (1 + .10 * math.sin(t)), .0135 * math.sin(t) + .003 * math.cos(t) ** 2) for t in np.linspace(0, 2 * PI, 22, endpoint=False)]; f = prisma(c, .0085, .0016)
    def uv(P, N): return np.stack([np.clip(.5 + P[:, 0] / .07, 0, 1), np.clip(.5 + P[:, 1] / .0275, 0, 1)], 1)
    return Plato().solido(lambda P: f(np.stack([P[..., 0], P[..., 2], P[..., 1] + .00425], -1)), ([-.034, -.005, -.018], [.034, .005, .020]), .0014, Piel("pato", lambda P, N: np.stack([np.clip(.5 + P[:, 0] / .07, 0, 1), np.clip(.5 + P[:, 2] / .0285, 0, 1)], 1), jugo=moja(.5, 1, 200, k)), 420, det=lambda P: .0004 * nubes(P, 260, 2, k), amp=.0005, error=.012)
@guarda
def _platano(k): return Plato().solido(lambda P: elipsoide(.021, .0115, .0055)(P), ([-.021, -.012, -.006], [.021, .012, .006]), .0012, Piel("tostado", m=.03, tinte=varia("#ffcf6a", "#e8962e", "#a85a18", f=130, k=k), jugo=.85), 180, det=lambda P: .0006 * nubes(P, 200, 2, k), amp=.0008, error=.02)


@platillo("chile_nogada", "Chile en nogada")
def chile_nogada(p, e):
    pl, z = plato(.150, "talavera", "ala"); p.pon(pl); t = np.linspace(0, 1, 9); eje = np.stack([-.072 + .135 * t, .010 * np.sin(t * 3), .024 + 0 * t], 1); r = np.interp(t, [0, .10, .3, .55, .8, .95, 1], [.014, .025, .031, .029, .020, .009, .004]); f0 = tubo(eje, r); f = lambda P: smax(f0(P * np.array([1, .92, 1.12], F)), -P[..., 2], .004); q = {0: None, 1: [medio([1, 0, .1], .034)], 2: [medio([1, 0, .1], .002)], 3: [medio([1, 0, .1], -.036)]}.get(e)
    if e < 4:
        P_ = Piel("poblano", m=.07, tinte="#eaffd8", jugo=.65); rel = lambda P, N: np.where((-(f(P.astype(F) - np.array([0, 0, z], F))) < .0026)[:, None], rgb("#4f7a2c"), varia("#c98a58", "#a8623a", "#e0b070", f=260, k=3)(P, N)); fz = en(f, 0, 0, z); p.solido(fz, ([-.105, -.038, z], [.07, .042, z + .055]), .0019, P_, 1100, Piel("molido", m=.03, tinte=rel, jugo=.5), q, det=lambda P: .0014 * nubes(P, 55, 3, 2), amp=.0016, error=.01, det_corte=lambda P: .0016 * nubes(P, 330, 2))
        capa = lambda P: smax(np.abs(fz(P) - .0014) - .0027, np.maximum(np.hypot((P[..., 0] + .012) / 1.55, P[..., 1]) - .037 + .008 * np.sin(np.arctan2(P[..., 1], P[..., 0]) * 5 + 1), z + .004 - P[..., 2]), .003); p.solido(capa, ([-.085, -.046, z], [.058, .046, z + .062]), .0019, Piel("crema", m=.07, tinte="#fff6e6", jugo=.75), 1100, quita=q, det=lambda P: .0008 * nubes(P, 60, 2, 3), amp=.001, error=.01); charco(p, orilla(.074, 3, .10), .0036, Piel("crema", m=.07, tinte="#fff6e6", jugo=.8), z, -.004, -.004, 6, 52, sy=.66, rizo=.15)
        G = Plato(); zc = lambda X, Y: z + .060 - float(np.argmax(capa(np.stack([np.full(80, X), np.full(80, Y), np.linspace(z + .060, z, 80)], 1).astype(F)) < 0)) * .060 / 79; r_ = g(4)
        for i in range(74):
            X, Y = -.014 + r_.normal(0, .028), r_.normal(0, .016); h = zc(X, Y)
            if h > z + .06 - 1e-6: continue
            G.pon(bola(.0031, "pulpa", ("#e01434", "#c80e2c", "#f0304a")[i % 3], .9, 44, sx=1.15), X, Y, h + .0014, r_.random() * 180, r_.random() * 60)
        for i in range(6): X, Y = -.05 + i * .018, .010 * (-1) ** i; G.pon(perejil(i % 4), X, Y, zc(X, Y), 60 * i, 12, 0, .85)
        for i in range(5): X, Y = -.044 + i * .018, -.010 * (-1) ** i; G.pon(trozo("semilla", i, .012, .009, .006, "#ffe6b8", .2), X, Y, zc(X, Y) + .002, 50 * i)
        p.pon(G.muerde([(lambda a: lambda P: a(P) - .002)(a) for a in q] if q else None))
        p.tira([(-.082, .000, z + .026), (-.098, -.002, z + .030), (-.110, -.008, z + .037)], [.0060, .0032, .0038], Piel("hierba", tinte="#cfe09a"), 8)
        if e: p.pon(bola(.003, "pulpa", "#d81030", .9, 44), .05, -.02, z + .003); picado(p, lambda i: trozo("molido", i % 3, .007, .006, .005, "#d8a070", .4), 4 * e, .018, z + .004, 5, .052 - .028 * e, -.004)
    else:
        embarrada(p, -.07, -.02, .05, .02, .05, Piel("crema", tinte="#fff6e6", jugo=.7), z, 2, 7); picado(p, lambda i: bola(.0031, "pulpa", "#d81030", .9, 44), 9, .05, z + .003, 3); p.tira([(-.055, .020, z + .006), (-.075, .022, z + .006), (-.090, .015, z + .012)], [.0095, .0040, .0040], Piel("hierba", tinte="#b8d080"), 8); picado(p, lambda i: trozo("molido", i % 3, .006, .005, .004, "#d8a070", .4), 6, .05, z + .002, 5); p.pon(perejil(1), .03, .03, z, 40, s=.8); cruzados(p, z, .02, -.012)


def ondea(T, alza):
    """Levanta y alabea lo que se acaba de poner (una tortilla nunca está plana), con todo y su mordida."""
    for w in T.partes:
        if not w.get("ya"): w["P"][:, 2] += alza(w["P"][:, 0]); w["ya"] = True


def tazon(p, e, r, h, loza, piel, niveles=(.80, .62, .44, .26, .06), plato_=True, k=0, marca="#d8a878"):
    """Sopa en tazón sobre plato base: baja el nivel y deja su marca. Devuelve (altura del caldo, radio, altura de la base)."""
    zb = 0
    if plato_: pl, zb = plato(r * 1.42, loza, "coupe"); p.pon(pl); zb -= .001
    c, ri = cuenco(r, h, loza); p.pon(c, 0, 0, zb); z = zb + h * niveles[e]; R = ri(z - zb) * .992
    if e == 4: charco(p, orilla(R * .8, k + 2, .2), .0022, piel, zb + .0045, .004, -.003, 5, 36)
    else: charco(p, R, .0011, piel, z - .0006, 0, 0, 8, 56)
    if e:                                                                    # la marca que deja al bajar
        z0 = zb + h * niveles[0]; za = (z if e < 4 else zb + .010); m = Piel(piel.celda, m=.05, tinte=marca, jugo=.7); q = g(k)
        w = q.random(6) * 6.28; p.hoja(lambda U, V: ((lambda A, Z: ((np.interp(Z - zb, np.linspace(.004, h, 12), [ri(t) for t in np.linspace(.004, h, 12)]) - .0004) * np.cos(A), (np.interp(Z - zb, np.linspace(.004, h, 12), [ri(t) for t in np.linspace(.004, h, 12)]) - .0004) * np.sin(A), Z))(U * 2 * PI, z0 - .0015 * np.sin(U * 19 + w[0]) - V * (.0045 + .004 * np.abs(np.sin(U * 13 + w[1]))))), 60, 1, m, doble=False); p.partes[-1]["N"] *= 1; q2 = p.partes[-1]; q2["T"] = q2["T"][:, ::-1] if (np.cross(q2["P"][q2["T"][:, 1]] - q2["P"][q2["T"][:, 0]], q2["P"][q2["T"][:, 2]] - q2["P"][q2["T"][:, 0]])[0, :2] @ q2["P"][q2["T"][0, 0], :2]) > 0 else q2["T"]; q2["N"] = -np.column_stack([q2["P"][:, 0], q2["P"][:, 1], 0 * q2["P"][:, 0]]) / np.maximum(np.hypot(q2["P"][:, 0], q2["P"][:, 1]), 1e-6)[:, None]
    return z, R, zb


@platillo("sopa_tortilla", "Sopa de tortilla ahumada", "sopa", vapor=True)
def sopa_tortilla(p, e):
    z, R, zb = tazon(p, e, .078, .060, "terracota", Piel("caldo", "arriba", m=.17, tinte="#e0501c", jugo=1)); q = g(6)
    if e < 4:
        n = (30, 21, 12, 5)[e]
        for i in range(n): dx, dy = pol(.036 * math.sqrt(q.random()), q.random() * 360); a = q.random() * 180; t = np.linspace(-.5, .5, 7); L = .034 + .014 * q.random(); w = q.normal(0, .003, 7); p.tira(np.stack([dx + t * L * math.cos(a) - w * math.sin(a), dy + t * L * math.sin(a) + w * math.cos(a), z + .003 + .014 * (1 - math.hypot(dx, dy) / .04) * q.random() * (n / 30) + .004 * np.sin(t * 9 + i)], 1), .0021, Piel("totopo", m=.03), 4, .42)
        for i in range((9, 6, 4, 2)[e]): dx, dy = pol(.040 + .010 * (i % 2), i * 41 + 15); p.pon(cubito("aguacate", .0105, i % 4, "#f4ffd8", .5, .024), dx, dy, z + .003, 30 * i, 8, 5)
        for i in range((9, 6, 4, 1)[e]): dx, dy = pol(.045, i * 41 + 36); p.pon(trozo("queso", i % 4, .0115, .0095, .0085, FRESCO, .1, 70), dx, dy, z + .003, 40 * i, 10, 5)
        for i in range((5, 4, 2, 1)[e]): dx, dy = pol(.022, i * 72); t = np.linspace(-.5, .5, 7); p.tira(np.stack([dx + t * .040 * math.cos(i), dy + t * .040 * math.sin(i), z + .016 * (1 if e < 2 else .5) + .005 * np.cos(t * 5)], 1), .0018, Piel("lisa", tinte="#6a1410", jugo=.7), 5, .4)
        if e < 3: [charco(p, orilla(.0065 - .0007 * i, i, .22), .0014, CREMA, z + .0009, *pol(.052 - .003 * (i % 2), 196 + i * 21), 4, 18, sy=1.25) for i in range(6)]; cilantro(p, 9 - 2 * e, .020, z + .018 - .004 * e, 3)
    else: p.pon(cubito("aguacate", .009, 1), .012, .01, zb + .009); cilantro(p, 3, .02, zb + .007, 4); cuchara_en(p, .078, .060, zb); migas(p, 6, .10, zb + .001, "totopo", 3)
    if 0 < e < 4: gotas(p, [(.088, -.03, .003), (-.03, -.09, .0025), (.06, .07, .002)][:e], Piel("caldo", tinte="#e0501c", jugo=1), zb + .004, .3)


@platillo("pozole", "Pozole rojo de cerdo estilo Guerrero", "sopa", vapor=True)
def pozole(p, e):
    z, R, zb = tazon(p, e, .088, .066, "terracota", Piel("caldo", "arriba", m=.19, tinte="#c8341a", jugo=1), k=3); q = g(9)
    if e < 4:
        for i in range((44, 30, 18, 8)[e]): dx, dy = pol(R * .92 * math.sqrt(q.random()), q.random() * 360); p.pon(_cacahuazintle(i % 4), dx, dy, z + .0016, q.random() * 360, q.normal(0, 30), 0, .9 + .3 * q.random())
        for i in range((8, 6, 4, 2)[e]): dx, dy = pol(.030 + .02 * q.random(), 130 + i * 24); p.pon(deshebrada(i % 4, .034, tinte="#e0a07a", n=6, r=.0021, jugo=.7), dx, dy, z + .002, q.random() * 180)
        for i in range((34, 24, 12, 4)[e]): dx, dy = pol(.024 * math.sqrt(q.random()), q.random() * 360); t = np.linspace(-.5, .5, 5); a = q.random() * 180; L = .026; p.tira(np.stack([.020 + dx + t * L * math.cos(a), -.014 + dy + t * L * math.sin(a), z + .004 + .013 * (1 - math.hypot(dx, dy) / .027) * (1 if e < 2 else .5) + .003 * np.sin(t * 7 + i)], 1), .0017, Piel("lechuga", m=.05, tinte="#f6ffd8", jugo=.4), 4, .3)
        for i in range((7, 5, 3, 1)[e]): dx, dy = pol(.036, -120 + i * 34); p.pon(rodaja("lisa", .0105, .0012, "#fff6f4"), dx, dy, z + .004 + .0014 * i, 0, 16, 6); p.pon(aro(.0104, .0010, .0013, "lisa", "#d81848"), dx, dy, z + .004 + .0014 * i, 0, 16, 6)
        cebollita(p, 14 - 4 * e, .02, z + .006, 4, -.032, -.030); cilantro(p, 5, .02, z + .015 - .003 * e, 4, .018, -.012)
    else: picado(p, lambda i: _cacahuazintle(i % 4), 5, .024, zb + .008, 3); cuchara_en(p, .088, .066, zb)
    for i in range((3, 2, 1, 1, 0)[e]): p.pon(tortilla(.040, k=i, celda="totopo"), .118, -.030 + .003 * i, zb + .003 + .0035 * i, 40 * i)
    for i, (x, y) in enumerate(((-.112, .050), (-.120, .010))[:(2, 1, 1, 0, 0)[e]]): p.pon(media_luna(), x, y, zb + .016, 40 + 60 * i, -38)
    if e: migas(p, 6 * e, .03, zb + .004, "totopo", 2, x=.112, y=-.035)
@guarda
def _cacahuazintle(k): q = g(k); return Plato().solido(funde(.003, elipsoide(.0068, .0058, .0046), elipsoide(.0040, .0042, .0036, (.0042, .002, .0012)), elipsoide(.0036, .004, .0034, (-.003, -.0032, .0014))), ([-.008, -.008, -.005], [.009, .008, .006]), .0014, Piel("lisa", tinte=varia("#f8ecd2", "#eccfa4", "#fff6e4", f=200, k=k), jugo=.45), 80, det=lambda P: .0006 * nubes(P, 300, 2, k), amp=.0008, error=.03)


@platillo("guacamole", "Guacamole de molcajete con totopos", "botana", mano=True)
def guacamole(p, e):
    pl, z = plato(.150, "arena", "coupe"); p.pon(pl); mo = Plato().torno([(0, .012), (.030, .012), (.050, .020), (.0625, .042), (.064, .050), (.061, .0525), (.056, .050), (.050, .036), (.034, .024), (0, .020)], Piel("piedra", m=.055, tinte="#e6e2de"), 34, onda=lambda A: .012 * np.sin(A * 3) + .006 * np.sin(A * 7), suave=80)
    for i in range(3): x, y = pol(.038, 90 + i * 120); mo.tira([(x, y, .024), (x * 1.14, y * 1.14, .010), (x * 1.18, y * 1.18, 0)], [.013, .010, .0085], Piel("piedra", m=.055, tinte="#d8d4d0"), 8)
    p.pon(mo, -.038, .022, z); x, y, zg = -.038, .022, z + .030; niv = (1, .8, .55, .3, 0)[e]
    if e < 4:
        monte(p, x, y, zg, .0535 - .004 * e, .029 * niv + .003, GUACA, [cucharada(x - .014, y - .018, zg + .024 * niv, .017), cucharada(x + .020, y - .010, zg + .022 * niv, .016), cucharada(x, y + .02, zg + .018 * niv, .018)][:e] or None, 3, 1, 2300, .0022, 170, granos_=.0022)
        e_ = elipsoide(.0535, .0535, .029 * niv + .003); zf = lambda X, Y: zg + (.029 * niv + .003) * math.sqrt(max(0, 1 - ((X - x) ** 2 + (Y - y) ** 2) / .0535 ** 2)) + .0006
        G = Plato(); picado(G, lambda i: cubito("pulpa", .0062, i % 4, "#e8301c", .8), 20 - 4 * e, .036, 0, 3, x, y, zf=zf); cebollita(G, 20 - 4 * e, .036, 0, 5, x, y, zf); cilantro(G, 14 - 3 * e, .034, 0, 7, x, y, zf); queso_fresco(G, 16 - 4 * e, .030, 0, 9, x, y, zf); picado(G, lambda i: bola(.0030, "pulpa", "#d81030", .9, 44), 10 - 3 * e, .03, 0, 11, x, y, zf=zf); p.pon(G.muerde([cucharada(x - .014, y - .018, zg + .024 * niv, .018), cucharada(x + .020, y - .010, zg + .022 * niv, .017), cucharada(x, y + .02, zg + .018 * niv, .019)][:e] or None))
    else: charco(p, orilla(.026, 3, .25), .0016, GUACA, z + .0205, x, y, 4, 24); cilantro(p, 3, .02, z + .023, 4, x, y)
    q = g(5); n = (24, 17, 10, 4, 0)[e]
    for i in range(n):
        a = -118 + 158 * (i % 12) / 11 + q.normal(0, 4); r = .088 + .020 * (i // 12) + q.normal(0, .004); dx, dy = pol(r, a); p.pon(totopo(i % 6, .036, "#6f78b4" if i % 5 == 2 else "#ffffff"), -.018 + dx, .006 + dy, z + .008 + .010 * q.random() + .006 * (i % 2), q.random() * 360, q.normal(0, 24) + 14, q.normal(0, 20))
    limones(p, [(.028, .098, 30), (.062, .086, -20)][:(2, 2, 1, 0, 0)[e]], z + .001)
    if e: migas(p, 9 * e, .10, z, "totopo", 2, (.0014, .006), y=-.03)
    if e == 4: p.pon(totopo(1, .020), .05, -.05, z + .001, 30); p.pon(rodaja("citrico", .018, .003, medio_=True), .06, .07, z, 20); gotas(p, [(.02, -.06, .006), (.05, -.01, .004)], GUACA, z)


@platillo("chilaquiles", "Chilaquiles verdes con pollo", "desayuno", "desayuno", vapor=True)
def chilaquiles(p, e):
    pl, z = plato(.145, "azul", "coupe"); p.pon(pl); salsa = SV.con(tinte="#fdffd8", jugo=.95); q = g(3)
    if e < 4: charco(p, orilla((.098, .092, .080, .060)[e], 2, .07), .0050, salsa, z, 0, 0, 7, 56, rizo=.2)
    else: embarrada(p, -.08, -.02, .06, .04, .07, salsa, z, 3, 8)
    n = (58, 42, 26, 11, 2)[e]; rad_ = (.082, .076, .064, .044, .05)[e]
    for i in range(n):
        dx, dy = pol(rad_ * math.sqrt(q.random()), q.random() * 360)
        if 0 < e < 4 and dy < -.020 - .02 * (3 - e) and dx > -.03: dy = -dy * .6
        h = (1 - math.hypot(dx, dy) / (rad_ * 1.15)) * .026 * (n / 58) ** .5; moj = i % 3; p.pon(totopo(i % 6, .033), dx, dy, z + .0045 + h * (.3 + .7 * i / max(n, 1)), q.random() * 360, q.normal(0, 20), q.normal(0, 20), 1, ("#dfe88a", "#f4f0b0", "#ffffff")[moj])
    zf = lambda X, Y: z + .012 + .028 * (n / 58) ** .5 * max(0, 1 - math.hypot(X, Y) / (rad_ * 1.05))
    if e < 4:
        for i in range((9, 6, 4, 1)[e]): dx, dy = pol(.05 * q.random(), i * 51); charco(p, orilla(.016 + .006 * q.random(), i, .28), .0040, salsa, zf(dx, dy) + .0005, dx, dy, 4, 20)
        for i in range((12, 8, 5, 2)[e]): dx, dy = pol(.034 * math.sqrt(q.random()), q.random() * 360); p.pon(deshebrada(i % 4, .032, tinte="#fff2e0", n=6, r=.0019), dx, dy + .008, zf(dx, dy) + .003, q.random() * 180)
        hilo_sobre(p, [(-.060 + .0135 * i, .034 * (-1) ** i) for i in range(10)][:10 - e * 2], lambda X, Y: zf(X, Y) + .0040, .0021, CREMA, 80); queso_fresco(p, 34 - 9 * e, .055, 0, 6, zf=lambda X, Y: zf(X, Y) + .005); curtida(p, 11 - 3 * e, .045, 0, 8, zf=lambda X, Y: zf(X, Y) + .006); cilantro(p, 12 - 3 * e, .05, 0, 10, zf=lambda X, Y: zf(X, Y) + .007)
        if e < 3: aguacate(p, .052, .046, z + .018 - .003 * e, 20, 6 - 2 * e, .0056)
        if e < 3: huevo(p, -.034, .034, z + .030 - .005 * e, 3, .036, 1.0 if e == 0 else 0)
    else: queso_fresco(p, 9, .06, z + .001, 6); curtida(p, 3, .05, z + .001, 8); cilantro(p, 4, .06, z + .001, 9); cruzados(p, z, .015, -.01)


@platillo("huevos_rancheros", "Huevos rancheros", "desayuno", "desayuno", vapor=True)
def huevos_rancheros(p, e):
    pl, z = plato(.145, "talavera", "ala"); p.pon(pl); q = {0: None, 1: [medio([.6, -.8, 0], .038)], 2: [medio([.6, -.8, 0], .004)], 3: [medio([.6, -.8, 0], -.034)], 4: None}[e]
    if e < 4:
        B = Plato()
        for i, (x, y) in enumerate(((-.034, .010), (.034, -.010))): B.solido(en(disco(.056, .0026, .001, onda=lambda A: .0014 * np.sin(5 * A)), x, y, z + .001 + .0026 * i), ([x - .058, y - .058, z], [x + .058, y + .058, z + .007]), .0018, Piel("tortilla", "arriba", m=.115, centro=(x, y), jugo=.35), 420, quita=q, error=.02)
        S = Plato(); charco(S, orilla(.080, 4, .10), .0060, SR.con(m=.06), z + .0045, 0, 0, 8, 60, sy=.62, rizo=.3, giro=-16); zf = lambda X, Y: .0100
        huevo(S, -.030, .010, z, 1, .040, 1.0 if e < 2 else 0, zf); huevo(S, .034, -.010, z, 2, .041, 1.0 if e < 1 else 0, zf); charco(S, orilla(.016, 6, .3), .0036, SR, z + .014, .002, .016, 4, 22); queso_fresco(S, 26, .055, z + .016, 5); cilantro(S, 12, .050, z + .0165, 6); sal(S, [(-.03 + g(i).normal(0, .009), .01 + g(i + 50).normal(0, .009), z + .0262) for i in range(10)], 2)
        if q: S.partes = [{**a, "T": a["T"][une(*q)(a["P"][a["T"]].mean(1).astype(F)) >= 0]} for a in S.partes]; S.partes = [a for a in S.partes if len(a["T"])]
        p.pon(B).pon(S)
        if e: embarrada(p, .02, -.05, .06, .02, .03, SR, z, 4, 4); embarrada(p, -.02, -.04, .02, -.055, .012, Piel("lisa", tinte="#ff9d0e", jugo=.9), z + .0006, 2, 3)
    else: embarrada(p, -.07, -.01, .05, .03, .06, SR, z, 4, 7); embarrada(p, -.03, -.03, .04, -.01, .02, Piel("lisa", tinte="#ff9d0e", jugo=.9), z + .0006, 2, 4); queso_fresco(p, 6, .05, z + .001, 5); migas(p, 12, .06, z, "tortilla", 2); cruzados(p, z, .015, -.01)
    m = (0, 0, 1, 2, 3)[e]
    if m < 3: monte(p, -.066, .062, z + .002, .026, .014, FRIJOL.con(tinte="#ffe8dc"), [cucharada(-.05, .05, z + .012, .02)] if m else None, 2, .8, 380, .0014, 160); queso_fresco(p, 9 - 4 * m, .012, z + .016 - .004 * m, 4, -.068, .064); aguacate(p, .066, .066, z + .003, -40, (6, 6, 3, 2)[e], .0056)


@platillo("panera", "Pan de la casa con mantequilla", "centro", "desayuno comida cena", mano=True)
def panera(p, e):
    c = Plato(); r = .098
    for j in range(5): z = .006 + j * .0105; R = r * (.80 + .20 * (j / 4) ** .7); t = np.linspace(0, 1, 41); a = t * 2 * PI; c.tira(np.stack([R * np.cos(a) * 1.18, R * np.sin(a) * .86, z + .0022 * np.sin(a * 14 + j * PI)], 1), .0050, Piel("semilla", m=.05, tinte=("#c89a5c", "#b98a4c")[j % 2]), 7, punta=False)
    c.torno([(0, .003), (r * .78, .003), (r * .80, 0), (0, 0)], Piel("semilla", m=.03, tinte="#b0834a"), 30, sy=.74, uv=None); p.pon(c, s=(1, 1, 1)); f1 = np.random.default_rng(3).random(4) * 6
    p.hoja(lambda U, V: ((U - .5) * .235, (V - .5) * .170, .012 + .046 * ((np.abs(U - .5) * 2) ** 3 + (np.abs(V - .5) * 2) ** 3) * .62 + .005 * np.sin(U * 13 + V * 5 + f1[0]) + .004 * np.sin(V * 15 + f1[1])), 26, 20, Piel("lino", m=.03, tinte="#f6eddc"), uv=lambda u, v: np.stack([np.abs(np.mod(u * 5, 2) - 1), np.abs(np.mod(v * 4, 2) - 1)], 1), grosor=.0006)
    q = [mordida(.0, -.085, 90, .020, 7, 3, .1)]
    piezas_ = [lambda b=None: panecillo(p, -.052, .022, .022, 30, quita=b, k=1), lambda b=None: panecillo(p, .046, .030, .024, -30, .050, .029, .032, k=2, tipo="bolillo"), lambda b=None: rebanada_pan(p, .058, -.028, .030, 20, 34, 0, k=3), lambda b=None: rebanada_pan(p, .010, -.010, .040, -14, 48, 0, k=4), lambda b=None: rebanada_pan(p, -.034, -.032, .032, 10, 40, 0, k=5, quita=[mordida(-.02, -.030, 80, .017, 6, 3, .1)] if b else None), lambda b=None: panecillo(p, .000, .044, .036, 80, .040, .030, .032, k=6)]
    n = (6, 5, 3, 1, 0)[e]
    for i in range(n): piezas_[(4, 0, 2, 3, 1, 5)[i]](1 if i == 0 and e in (1, 2, 3) else None)
    if e: migas(p, 10 * e, .07, .014, "tostado", 3, (.0014, .005))
    s, ri = salsero("crema", .026, .016); p.pon(s, .140, .02, 0)
    if e < 4: monte(p, .140, .02, .006, .020, .015 - .003 * e, Piel("queso", m=.05, tinte="#ffe88c", jugo=.35), [cucharada(.128, .01, .019, .010)] if e else None, 3, 1, 260, .0008); sal(p, [(.140 + g(i).normal(0, .007), .02 + g(i + 9).normal(0, .007), .0205 - .003 * e) for i in range(14)], 3)


@platillo("canasta_totopos", "Totopos con salsas de molcajete", "botana", "comida cena", mano=True)
def canasta_totopos(p, e):
    c, ri = cuenco(.085, .058, "terracota", ); p.pon(c); q = g(4); n = (44, 32, 20, 8, 0)[e]
    for i in range(n): u = i / 44; r = .066 * math.sqrt(q.random()); a = q.random() * 360; dx, dy = pol(r, a); p.pon(totopo(i % 6, .040, "#6f78b4" if i % 6 == 2 else "#ffffff"), dx, dy, .022 + .046 * u + .012 * (1 - r / .066) * (u > .5), q.random() * 360, q.normal(0, 32), q.normal(0, 32))
    salsita(p, .118, .032, 0, SR, (1, .8, .6, .35, .1)[e], "negra", .032); salsita(p, .118, -.040, 0, SV, (1, .85, .6, .3, .1)[e], "negra", .032); migas(p, 8 * e + 2, .035, .0125 if e == 4 else .010, "totopo", 2, (.0014, .006)); migas(p, 4 * e, .10, .0003, "totopo", 6, (.0014, .005))
