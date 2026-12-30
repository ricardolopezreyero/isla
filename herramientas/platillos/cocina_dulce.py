# RLR · Isla La Encantada — Ricardo López Reyero
# Postres, fruta y lo dulce del desayuno. No se corre: lo recorre fabrica.py.
from despensa import *  # noqa: F401,F403
from despensa import g, guarda, pol, rad
from receta import platillo

_RLR = "Ricardo López Reyero"
CHOC = Piel("mole", m=.07, tinte="#ffe8d8", jugo=.9); CARA = Piel("lisa", m=.06, tinte="#b85a10", jugo=1); BATIDA = Piel("crema", m=.05, tinte="#fffaf0", jugo=.25); ROJO = Piel("lisa", m=.05, tinte="#c0142c", jugo=.95)


def rebanada_pastel(p, x, y, z, rz, capas, fuera, L=.105, w=.062, h=.072, quita=None, tris=1300, k=0, det=.0004):
    """Cuña de pastel: capas = [(alto acumulado, celda-tinte)…] que se ven en los costados y donde pasó el tenedor."""
    c = [(0, 0), (L, -w / 2), (L * 1.04, -w / 4), (L * 1.055, 0), (L * 1.04, w / 4), (L, w / 2)]; f = prisma(c, h, .0022); alt = np.array([a for a, _ in capas]); col = np.array([rgb(t) for _, t in capas])
    ti = lambda P, N: col[0] * (.90 + .20 * np.clip(nubes(P, 260, 2, k) + .5, 0, 1))[:, None]; miga = Piel("bizcocho", uv=lambda P, N: np.stack([P[:, 0] / .115 + .01, np.where(np.abs(N[:, 2]) > .7, P[:, 1] + w / 2, P[:, 2]) / .115 + .01], 1), tinte=ti, jugo=.06)
    Q = Plato(); Q.solido(f, ([0, -w / 2, 0], [L * 1.06, w / 2, h]), .0020, miga, tris, miga, quita, det=lambda P: det * nubes(P, 330, 2, k), amp=det, error=.008)
    # el relleno: cada franja es su propia lámina, apenas salida, para que la raya quede derecha y limpia
    ancha = infla(prisma(c, h, .0022), .0005)
    for (a, _), (b, t) in zip(capas[:-1], capas[1:]):
        if b - a > .009 or b > h: continue
        Q.solido(lambda P, a=a, b=b: smax(ancha(P), np.abs(P[..., 2] - (a + b) / 2 - .0005 * nubes(P * [1, 1, 0], 120, 2, k)) - (b - a) / 2, .0012), ([-.001, -w / 2 - .001, a - .001], [L * 1.06, w / 2 + .001, b + .001]), .0018, Piel("mole", m=.05, tinte="#ffe6d6", jugo=.7), 150, None, quita, error=.01)
    # la cubierta: un forro liso arriba y atrás
    cub = lambda P: smax(np.abs(smax(P[..., 2] - h - .0002, P[..., 0] - L * 1.05 + .0018 + 2.2 * P[..., 1] ** 2 * 3.2, .006)) - .0024, np.maximum(prisma_lados(P, L, w), -P[..., 2]), .0012); Q.solido(cub, ([-.002, -w / 2 - .002, -.002], [L * 1.08, w / 2 + .002, h + .004]), .0019, fuera, 700, fuera, quita, error=.008); return Q, lambda G=None: p.pon(Q if G is None else Q.pon(G), x, y, z, rz)
def prisma_lados(P, L, w): n = np.array([w / 2, L]) / math.hypot(w / 2, L); return np.abs(P[..., 1]) * n[1] - P[..., 0] * n[0]


@guarda
def rosa_crema(tinte="#fffaf0", r=.010):
    """Copete de crema con duya de estrella."""
    def f(U, V): A = U * 2 * PI; rr = r * np.interp(V, [0, .16, .34, .5, .66, .82, 1], [.80, 1.0, .80, .82, .55, .50, .02]) * (1 + .13 * np.cos(A * 7 + V * 7)); return rr * np.cos(A), rr * np.sin(A), 1.5 * r * V
    return Plato().hoja(f, 35, 12, Piel("crema", m=.04, tinte=tinte, jugo=.25), doble=False)


@platillo("pastel_chocolate", "Pastel de chocolate con frutos rojos", "postre")
def pastel_chocolate(p, e):
    pl, z = plato(.135, "blanca", "coupe"); p.pon(pl); B, G_ = "#aa6840", "#5e2c1a"; H = .070; q = {0: None, 1: [medio([-1, 0, -.12], -.030)], 2: [medio([-1, 0, -.12], -.056)], 3: [medio([-1, 0, -.12], -.080)]}.get(e)
    embarrada(p, -.085, .045, .080, .070, .030, CHOC, z, 4, 1) if e < 4 else embarrada(p, -.05, -.02, .04, .02, .05, CHOC, z, 4, 6)
    if e < 4:
        Q, pon = rebanada_pastel(p, -.052, -.026, z, 16, [(.012, B), (.018, G_), (.030, B), (.036, G_), (.048, B), (.054, G_), (.064, B), (H + .01, G_)], CHOC, h=H, quita=q); T = Plato(); T.pon(fresa(1, False, 1.05), .080, .004, H + .017, 20, 14); T.pon(frambuesa(), .058, -.006, H + .001); T.pon(arandano(), .064, .012, H + .006, 0, 20); T.pon(perejil(2, .9), .070, .010, H + .002, 60); [T.pon(loncha(i, "mole", .024, .009, "#ffd8c0", .5), .036 + .008 * i, .004 * (-1) ** i, H + .002, 60 * i + 20) for i in range(3)]
        for a, l in ((.0, .020), (.45, .012), (.9, .026)): x0 = .020 + a * .08; chorreo(T, [(x0, -x0 * .295 + .002, H + .0022), (x0, -x0 * .295 - .0014, H - .001), (x0, -x0 * .295 - .0018, H - l * .5), (x0, -x0 * .295 - .0016, H - l)], .0030, CHOC)
        T.muerde(q); pon(T)
    f = (1, .8, .5, .3, 0)[e]
    for i in range(int(7 * f)): p.pon((frambuesa(i % 2), arandano(), arandano())[i % 3], *[a + b for a, b in zip((-.072, .058), pol(.018 * math.sqrt((i + .5) / 7), 137 * i))], z + (.0005 if i % 3 == 0 else .0055), 30 * i)
    if e < 3: p.pon(rosa_crema(), .076, .058, z, 0, 0, 0, 1.25); p.pon(perejil(1, .8), .078, .056, z + .018)
    gotas(p, [(*pol(.090, 230 + 13 * i), .0055 - .0005 * i) for i in range(8)][:8 - e], ROJO, z, .4)
    if e: migas(p, 12 * e, .045, z, "bizcocho", 3, (.0014, .0055), "#5a2c18", -.03, -.02)
    if e == 4: p.pon(cubierto("tenedor"), .03, -.01, z + .001, 48); p.pon(arandano(), -.05, .05, z + .0055)


@platillo("tres_leches", "Pastel de tres leches", "postre")
def tres_leches(p, e):
    pl, z = plato(.130, "azul", "hondo"); p.pon(pl); z += .003; LE = Piel("crema", m=.07, tinte="#fff2d8", jugo=.95); H = .046; BI = "#f8d488"; q = {0: None, 1: [medio([.35, -.94, -.1], .012)], 2: [medio([.35, -.94, -.1], -.008)], 3: [medio([.35, -.94, -.1], -.026)]}.get(e)
    charco(p, (.074, .068, .060, .050, .026)[e], .0036 if e < 4 else .0012, LE, z, 0, 0, 7, 56)
    if e < 4:
        a, b = .078, .070; hb = H - .010; f = caja(a, b, hb, .0015, (0, 0, 0)); ti = lambda P, N: np.where(((np.abs(P[:, 2] - .018 - .0006 * nubes(P, 160, 2)) < .0014))[:, None], rgb("#fff6e0"), varia("#ffe6a4", "#ffd88c", f=80)(P, N)); Q = Plato(); Q.solido(f, ([-a / 2, -b / 2, 0], [a / 2, b / 2, hb]), .0018, Piel("miga", m=.045, tinte=ti, jugo=.4), 900, Piel("miga", m=.045, tinte=ti, jugo=.55), q, det=lambda P: .0006 * nubes(P, 330, 2), amp=.0008, error=.008)
        Q.solido(caja(a + .003, b + .003, .0125, .0045, (0, 0, hb - .002)), ([-a / 2 - .002, -b / 2 - .002, hb - .002], [a / 2 + .002, b / 2 + .002, H + .003]), .0016, BATIDA, 900, BATIDA, q, det=lambda P: .0014 * np.sin(P[..., 0] * 240 + np.sin(P[..., 1] * 90) * 2) * (P[..., 2] > H - .004) + .0007 * nubes(P, 120, 2), amp=.0022, error=.006); T = Plato()
        for i, (x, y) in enumerate(((-.026, .022), (.026, .022), (-.026, -.022), (.026, -.022))): T.pon(rosa_crema(), x, y, H - .001)
        T.pon(fresa(2, True, 1.15), .002, .004, H + .010, 30, -64); T.pon(fresa(3, False, .95), -.012, -.006, H + .013, 0, 24); T.pon(arandano(), .013, -.006, H + .006); T.pon(frambuesa(), .011, .012, H); T.pon(perejil(0, .95), .001, .012, H + .002); picado(T, migaja("cacao", 1, "#ffb878"), 50, .036, H + .0012, 5, s=(.0010, .0020)); T.muerde(q); p.pon(Q.pon(T), 0, 0, z, 18)
        for i, x in enumerate((-.022, .006)): p.tira([(x, -.030 + .012 * i, z + .004)] * 1 + [(x + .001, -.052, z + .003)], .002, LE, 5) if False else None
    p.pon(fresa(4, True, 1.1), .058, .052, z + .012, 40, -60) if e < 2 else None; picado(p, migaja("cacao", 1, "#ffb878"), 40, .08, z + .001, 7, s=(.0008, .0016))
    if e: migas(p, 9 * e, .04, z + .002, "bizcocho", 3, (.0014, .0055), BI, 0, -.03)
    if e == 4: p.pon(cubierto("cuchara"), .02, -.004, z + .003, 48); embarrada(p, -.05, -.02, .03, .03, .05, LE, z + .0006, 4, 5); p.pon(aro(.004, .0015, .001, "hierba"), .04, .04, z + .002)


@platillo("flan", "Flan napolitano con cajeta", "postre")
def flan(p, e):
    pl, z = plato(.120, "crema", "coupe"); p.pon(pl); H = .040; q = {0: None, 1: [cucharada(.028, -.034, z + .026, .024)], 2: [medio([.4, -.92, -.15], -.008)], 3: [medio([.4, -.92, -.15], -.028)]}.get(e); charco(p, orilla((.072, .070, .064, .056, .044)[e], 3, .07), .0030 if e < 4 else .0010, CARA, z, 0, 0, 7, 60)
    if e < 4:
        f = en(lambda P: smax(np.hypot(P[..., 0], P[..., 1]) - .046 + .22 * P[..., 2] - .0011 * np.sin(np.arctan2(P[..., 1], P[..., 0]) * 16) * np.clip(1 - P[..., 2] / .034, 0, 1), np.abs(P[..., 2] - H / 2) - H / 2, .006), 0, 0, z)
        ti = lambda P, N: (lambda t: np.stack([np.interp(t, [0, .72, .90, 1], [1.0, .98, .86, .60]), np.interp(t, [0, .72, .90, 1], [.84, .76, .46, .24]), np.interp(t, [0, .72, .90, 1], [.52, .40, .12, .04])], 1))((P[:, 2] - z) / H + .05 * nubes(P, 70, 2)); p.solido(f, ([-.049, -.049, z], [.049, .049, z + H]), .0018, Piel("lisa", m=.09, tinte=ti, jugo=.9), 1700, Piel("lisa", m=.06, tinte="#ffd888", jugo=.7), q, error=.006, det=lambda P: .0004 * nubes(P, 60, 2), amp=.0005, det_corte=lambda P: .0012 * nubes(P, 210, 2)); T = Plato(); zt = z + H; T.pon(rosa_crema(), 0, .002, zt - .001, 0, 0, 0, 1.2); T.pon(fresa(1, True, 1.0), .013, -.004, zt + .010, 30, -58); T.pon(perejil(1, .95), -.010, .006, zt + .003); T.pon(arandano(), -.006, -.012, zt + .005)
        for a, l in ((-100, .028), (-60, .018), (-140, .022), (20, .024), (170, .020), (95, .026)): chorreo(T, [(*pol(.031, a), zt - .0008), (*pol(.0365, a), zt - .003), (*pol(.0375 + .11 * l, a), zt - l * .5), (*pol(.0374 + .22 * l, a), zt - l)], .0036, CARA)
        T.muerde(q); p.pon(T)
        if e: picado(p, lambda i: trozo("lisa", i % 3, .008, .007, .005, "#ffd888", .8), 2 * e, .02, z + .004, 5, .02, -.045, .5)
    else: embarrada(p, -.04, -.02, .04, .02, .05, CARA, z + .0008, 4, 5); p.pon(trozo("lisa", 1, .010, .008, .006, "#ffd888", .8), -.01, .01, z + .004); p.pon(cubierto("cuchara"), .02, -.004, z + .001, 48)
    if e < 3: [p.pon(trozo("semilla", i % 4, .013, .010, .007, "#ffdca0", .4), *pol(.080, 200 + 24 * i), z + .003, 60 * i) for i in range(5)]


@platillo("helado", "Helado de la casa: vainilla, fresa y chocolate", "postre")
def helado(p, e):
    pl, zb = plato(.085, "blanca", "coupe"); p.pon(pl); zb -= .001; c, ri = cuenco(.056, .042, "mar"); p.pon(c, 0, 0, zb); SA = (("#fff0c8", "#ffe4a4"), ("#ff9cac", "#f27a90"), ("#7a4426", "#5c2e18")); PO = [(-.020, .012), (.020, .014), (.001, -.019)]; r = .0235; zz = zb + .036; dr = (0, .002, .006, .012, 0)[e]
    charco(p, ri((.014, .019, .022, .025, .0085)[e]) * .97, .0012, Piel("crema", m=.06, tinte=varia("#ffeec8", "#ffc0c0", "#c08a68", f=40), jugo=.9), zb + (.014, .019, .022, .025, .0085)[e] - .001, 0, 0, 5, 36)
    if e < 4:
        for i, (x, y) in enumerate(PO):
            if e == 3 and i == 0: continue
            rr = r - dr * .55; cz = zz + .004 - dr * .8; q = [cucharada(x + .006, y - .020, cz + .014, .017), cucharada(x - .010, y - .012, cz + .016, .017)][:max(0, min(2, e - (i + 1) % 3))] or None; a, b = SA[i]; f = lambda P, x=x, y=y, cz=cz, rr=rr: np.minimum(esfera(rr, (x, y, cz))(P), np.hypot(np.hypot(P[..., 0] - x, P[..., 1] - y) - rr * .90, (P[..., 2] - cz + rr * .42) * 1.1) - .0042 * (1 + .6 * nubes(P, 120, 2, i)))
            p.solido(f, ([x - rr - .006, y - rr - .006, cz - rr], [x + rr + .006, y + rr + .006, cz + rr]), .0015, Piel("crema", m=.04, tinte=varia(a, b, f=130, k=i), jugo=moja(.0, .35 + .15 * e, 120, i)), 1900, Piel("crema", m=.03, tinte=a, jugo=.45), q, det=lambda P, i=i: .0022 * nubes(P * np.array([1, 1, 2.6], F), 170, 3, i) - .0022 * np.abs(nubes(P * np.array([1, 1, 1.8], F), 300, 2, i)), amp=.003, error=.004)
            if i == 0: picado(p, lambda j: bola(.0004, "lisa", "#20140c", .1, 8), 0, .02, cz + rr, 3)
        T = Plato(); Zt = lambda x, y: max([z_ for z_ in [zz + .004 - dr * .8 + math.sqrt(max(0, (r - dr * .55) ** 2 - (x - a) ** 2 - (y - b) ** 2)) if (x - a) ** 2 + (y - b) ** 2 < (r - dr * .55) ** 2 else 0 for a, b in PO]] + [zz])
        if e < 2:
            charco(T, orilla(.0135, 3, .25), .0024, CHOC, Zt(-.020, .012) - .0014, -.020, .012, 5, 28); [T.tira([(-.020 + .010 * math.cos(rad(a)), .012 + .010 * math.sin(rad(a)), zz + .0245), (-.020 + .0185 * math.cos(rad(a)), .012 + .0185 * math.sin(rad(a)), zz + .0185), (-.020 + .0230 * math.cos(rad(a)), .012 + .0230 * math.sin(rad(a)), zz + .010)], [.0036, .0028, .0036], CHOC, 7) for a in ()]; [chorreo(T, [(-.020 + rr_ * math.cos(rad(a)), .012 + rr_ * math.sin(rad(a)), zz + .0036 + math.sqrt(max(0, .0240 ** 2 - rr_ ** 2))) for rr_ in (.009, .013, .0165, .0195, .0220, .0235)][:n_], .0032, CHOC) for a, n_ in ((195, 6), (232, 5), (270, 6), (140, 4), (165, 5))]; picado(T, lambda i: trozo("semilla", i % 4, .006, .005, .004, "#ffdca0", .2), 16, .012, zz + .029, 5, -.020, .012); T.pon(frambuesa(), .020, .014, zz + .0265); T.pon(perejil(1, .9), .014, .018, zz + .0255)
        if e < 3:
            for i in range(2): T.tira([(.010 + .010 * i, .030, zz + .004), (.030 + .010 * i, .046, zz + .058)], .0045, Piel("waffle", m=.02), 12, uv=lambda s, a: np.stack([np.mod(s * 5 + a * 2, 1), np.mod(a * 3, 1)], 1))
        p.pon(T)
    else: embarrada(p, -.02, -.01, .02, .012, .022, Piel("crema", tinte="#f0c8a8", jugo=.9), zb + .0085, 4, 3); cuchara_en(p, .056, .042, zb, 110, s=.8); migas(p, 14, .06, zb + .0085, "waffle", 3, (.0014, .0045))
    if 0 < e: gotas(p, [(.062, -.02, .003), (-.03, -.06, .0025), (.05, .045, .002)][:e], Piel("crema", tinte="#ffd8c8", jugo=.9), zb + .009, .3)


def churro(p, x, y, z, rz, l=.115, quita=None, k=0, ry=0):
    """Churro de estrella con azúcar y canela."""
    q = g(k); f = lambda P: smax(np.hypot(P[..., 1] - .004 * np.sin(P[..., 0] * 22 + k), P[..., 2] - .0095) - .0082 - .0026 * np.cos(6 * np.arctan2(P[..., 2] - .0095, P[..., 1] - .004 * np.sin(P[..., 0] * 22 + k)) + P[..., 0] * 30), np.abs(P[..., 0]) - l / 2, .003); Q = Plato().solido(f, ([-l / 2, -.016, -.002], [l / 2, .016, .021]), .00130, Piel("frito", m=.05, tinte=varia("#ffffff", "#f4cc94", f=60, k=k), jugo=.1), 1450, Piel("miga", m=.04, tinte="#ffeab8"), quita, det=lambda P: .0004 * nubes(P, 420, 2, k), amp=.0005, error=.01); G = Plato()
    for i in range(26): X = q.uniform(-l / 2, l / 2); a = q.uniform(.15, 2.99); G.pon(_sal_(), X, .004 * math.sin(X * 22 + k) + .0100 * math.cos(a), .0095 + .0100 * math.sin(a), q.random() * 90, q.random() * 90, 0, .0006 + .0007 * q.random())
    return p.pon(Q.pon(G.muerde(quita)), x, y, z, rz, 0, ry)
from piezas import _sal as _sal_  # noqa: E402


@platillo("churros", "Churros con chocolate y cajeta", "postre", mano=True, vapor=True)
def churros(p, e):
    pl, z = plato(.140, "terracota", "coupe"); p.pon(pl); p.pon(papelito(.17, .13, 2), -.022, -.010, z, 14); z += .003; S = [(-.028, -.040, 8, 0), (-.026, -.018, -4, 0), (-.030, .004, 6, 0), (-.026, .026, -6, 0), (-.026, -.028, 24, 1), (-.030, .010, -22, 1), (-.026, -.008, 4, 2)]; n = (7, 5, 3, 1, 0)[e]
    for i, (x, y, a, c) in enumerate(S[:n]): churro(p, x, y, z + .0175 * c, a, .120 - .008 * (i % 3), [mordida(.054, 0, 180, .0145, 5, 3, .06), mordida(.036, 0, 180, .0145, 5, 4, .06)][:(0, 1, 1, 2)[e]] or None if i == n - 1 and e else None, i)
    for j, (x, y, pi, m) in enumerate(((.090, .034, Piel("mole", "arriba", m=.07, tinte="#ffe8d8", jugo=.95), 1), (.092, -.034, Piel("lisa", "arriba", m=.07, tinte="#c8701c", jugo=.95), .9))): s, ri = salsero("crema", .030, .026); p.pon(s, x, y, z - .003); charco(p, ri(.018) * .97 if e < 4 else orilla(.016, 2 + j, .2), .0016, pi, z - .003 + (.0200, .017, .013, .009, .0045)[e], x, y, 5, 28, rizo=.25)
    sal(p, [(-.025 + g(i).normal(0, .045), -.008 + g(i + 90).normal(0, .035), z + .0008) for i in range(40 + 10 * e)], 3, (.0007, .0013))
    if e: migas(p, 9 * e, .055, z, "frito", 3, (.0014, .005), x=-.02); gotas(p, [(.060, .020, .004), (.050, -.02, .003), (.040, .01, .0025), (.02, -.03, .004)][:e], CHOC, z, .3)
    if e == 4: churro(p, -.03, .01, z, 30, .030, [mordida(.022, 0, 180, .0145, 5, 3, .06)], 2)


@platillo("plato_fruta", "Fruta fresca de la isla", "desayuno", "desayuno comida", mano=True)
def plato_fruta(p, e):
    pl, z = plato(.155, "blanca", "coupe"); p.pon(pl); f = (1, .74, .48, .2, 0)[e]; q = g(3)
    for i in range((4, 3, 2, 1, 0)[e]): sandia(p, -.062 + .017 * i, .034 + .004 * i, z + .004 + .003 * i, -26 + 9 * i, .066, .012, [mordida(0, -.004, 90, .019, 6, 3, .06)] if e in (1, 3) and i == (4, 3, 2, 1, 0)[e] - 1 else None, i)
    for i in range((5, 4, 2, 1, 0)[e]): p.pon(_pina(i % 3), .046 + .013 * i, .062 - .012 * i, z + .004 + .003 * (i % 2), -40 + 9 * i, 10)
    for i in range((3, 2, 2, 1, 0)[e]): _papaya(p, .066 + .004 * i, -.006 - .023 * i, z + .003, 14 + 12 * i, i)
    if e < 3: _mango(p, -.074, -.034, z, 30, e)
    for i in range((5, 4, 2, 1, 0)[e]): p.pon(rodaja("kiwi", .0205, .0055, k=i % 3), -.026 + .0165 * i, -.074 + .003 * i, z + .003 + .0022 * i, 50 * i, 14, -12)
    for i in range(int(6 * f)): dx, dy = pol(.024 * math.sqrt((i + .5) / 6), 137 * i); p.pon(fresa(i % 4, i % 3 == 1, 1.05), .002 + dx, -.016 + dy, z + .013, 60 * i, 96 if i % 3 != 1 else -80, 20)
    for i in range(int(13 * f)): dx, dy = pol(.034 * math.sqrt(q.random()), 137 * i); p.pon((arandano(), arandano(), frambuesa(i % 2))[i % 3], .004 + dx, .012 + dy, z + (.0058 if i % 3 < 2 else .001) + .010 * (i % 4 == 0), 30 * i)
    if e < 3: microhojas(p, .004, .010, z + .014, 4 - e, .012, 5); p.pon(flor(), -.012, .016, z + .020, 0, 20); limones(p, [(.022, -.112, 0)], z + .003)
    if e: charco(p, orilla(.018 + .006 * e, 5, .3), .0009, Piel("caldo", tinte="#ff7a5c", jugo=1), z, -.030, .010, 4, 28)
    if e > 2: [p.pon(Plato().solido(cruza(prisma([(.063 * math.sin(a), .063 * math.cos(a) - .055) for a in np.linspace(-.5, .5, 9)] + [(.056 * math.sin(a), .056 * math.cos(a) - .055) for a in np.linspace(.5, -.5, 9)], .012, .001), lambda P: P[..., 2] - .02), ([-.034, -.010, 0], [.034, .010, .012]), .0015, Piel("pulpa", m=.04, tinte=lambda P, N: np.where((np.hypot(P[:, 0], P[:, 1] + .055) > .0605)[:, None], rgb("#3f7a2c"), rgb("#e4f0b8")), jugo=.5), 160, error=.01), -.055 + .012 * i, .020 + .024 * i, z, 40 * i - 30) for i in range(e - 1)]; [p.pon(bola(.0016, "lisa", "#1c0f0a", .6, 30, sx=1.5, sz=.55), *pol(.05, 50 * i), z + .001, 40 * i) for i in range(6)]
    if e == 4: p.pon(rodaja("citrico", .02, .003, medio_=True), .04, -.07, z, 20); p.pon(aro(.004, .0015, .001, "hierba"), .0, .0, z + .001); p.pon(cubierto("tenedor"), .05, .0, z + .001, 30)
@guarda
def _pina(k):
    c = [(.0, -.004), (.030, -.017), (.034, -.010), (.036, 0), (.034, .010), (.030, .017), (0, .004)]; return Plato().solido(prisma(c, .010, .0012), ([0, -.018, 0], [.037, .018, .010]), .0014, Piel("lisa", m=.035, tinte=lambda P, N: np.where((P[:, 0] > .0335 - 6 * P[:, 1] ** 2 * 2)[:, None], rgb("#b88a34"), varia("#ffdc38", "#ffcc18", "#ffec80", f=140, k=k)(P * np.array([.3, 1, 1]), N)), jugo=.6), 220, det=lambda P: .0006 * nubes(P * np.array([.35, 1, 1], F), 420, 2, k), amp=.0008, error=.012)
def _papaya(p, x, y, z, rz, k):
    f = lambda P: smax(np.maximum(np.hypot(P[..., 0] * .62, P[..., 1] + .010) - .0300, -(np.hypot(P[..., 0] * .66, P[..., 1] + .012) - .0165)), np.maximum(np.abs(P[..., 2] - .0085) - .0085, -P[..., 1] - .004), .0016); p.pon(Plato().solido(f, ([-.05, -.006, 0], [.05, .022, .017]), .0017, Piel("lisa", m=.05, tinte=lambda P, N: np.where((np.hypot(P[:, 0] * .62, P[:, 1] + .010) > .0288)[:, None], rgb("#e8a83c"), varia("#ff8a4c", "#ff7434", "#ffa468", f=80, k=k)(P, N)), jugo=.75), 420, error=.01), x, y, z, rz); [p.pon(bola(.0021, "mora", "#d0d0d8", .9, 36), x + .008 * (i - 1.5) * math.cos(rad(rz)), y + .008 * (i - 1.5) * math.sin(rad(rz)) + .0055, z + .017) for i in range(4)] if k == 0 else None
def _mango(p, x, y, z, rz, e):
    """Mango en flor: los cubos se abren sobre su cáscara."""
    Q = Plato().solido(lambda P: smax(elipsoide(.040, .027, .018, (0, 0, .018))(P), P[..., 2] - .0145, .002), ([-.041, -.028, 0], [.041, .028, .016]), .0018, Piel("lisa", m=.06, tinte=lambda P, N: np.where((elipsoide(.040, .027, .018, (0, 0, .018))(P.astype(F)) > -.0014)[:, None], varia("#e88a24", "#d8502c", "#a8a830", f=30)(P, N), rgb("#ffb428")), jugo=.5), 520, error=.01); r_ = g(4)
    for i in range(7):
        for j in range(5):
            X, Y = (i - 3) * .0108, (j - 2) * .0106
            if (X / .037) ** 2 + (Y / .0245) ** 2 > 1 or r_.random() < (0, .22, .55)[e]: continue
            Q.pon(cubito("lisa", .0092, (i + j) % 5, ("#ffb01c", "#ffc030")[(i + j) % 2], .75, .03, .0012, .0090, .013), X * 1.10, Y * 1.12, .0185 + .003 * (1 - (X / .037) ** 2), 0, -Y * 900, X * 700)
    return p.pon(Q, x, y, z, rz)


def torre_hotcakes(p, z, n, q, celda="hotcake", tinte="#ffffff", r=.053, k=0):
    for i in range(n): dx, dy = g(k + i).normal(0, .0022, 2); f = en(disco(r, .0125, .0055, onda=lambda A, i=i: .0010 * np.sin(A * 3 + i)), dx, dy, z + .0118 * i); p.solido(f, ([dx - r - .002, dy - r - .002, z + .0118 * i], [dx + r + .002, dy + r + .002, z + .0118 * i + .0125]), .0019, Piel(celda, "arriba", m=r * 2.04, centro=(dx, dy), tinte=lambda P, N: np.where((np.abs(N[:, 2]) < .55)[:, None], rgb("#ffe8bc"), rgb(tinte)), jugo=.12), 420, Piel("miga", m=.05, tinte="#ffe8b0", jugo=.1), q, det=lambda P: .0006 * nubes(P, 160, 2, i), amp=.0008, error=.01)
    return z + .0118 * n + .0006


@platillo("hot_cakes_elote", "Hot cakes de elote", "desayuno", "desayuno", vapor=True)
def hot_cakes_elote(p, e):
    pl, z = plato(.145, "salvia", "coupe"); p.pon(pl); q = {0: None, 1: [medio([.5, -.87, 0], .030)], 2: [medio([.5, -.87, 0], .002)], 3: [medio([.5, -.87, 0], -.028)]}.get(e); MI = Piel("lisa", "arriba", m=.16, tinte="#d07a12", jugo=1); charco(p, orilla((.076, .072, .064, .054, .036)[e], 5, .10), .0026 if e < 4 else .0010, MI, z, 0, -.004, 7, 60)
    if e < 4:
        zt = torre_hotcakes(p, z + .001, 5, q); T = Plato(); charco(T, orilla(.034, 7, .20), .0026, MI, zt - .0004, 0, 0, 6, 44)
        for a, l in ((-105, .050), (-70, .034), (-140, .026), (-30, .042), (60, .030), (160, .044)): chorreo(T, [(*pol(.030, a), zt + .0002), (*pol(.0480, a), zt + .0004), (*pol(.0535, a), zt - .005), (*pol(.0540, a), zt - l * .5), (*pol(.0540, a), zt - l)], .0044, Piel("lisa", tinte="#c06a0c", jugo=1))
        m = Plato().solido(caja(.026, .024, .0095, .003), ([-.013, -.012, 0], [.013, .012, .0095]), .0014, Piel("queso", m=.04, tinte=varia("#fff0b8", "#ffe48c", f=90), jugo=.8), 200, det=lambda P: .0009 * nubes(P, 130, 2), amp=.0011); T.pon(m, .0, .006, zt + .0015, 24, 0, 3); T.pon(rosa_crema(), -.022, .018, zt, 0, 0, 0, 1.2); T.pon(fresa(1, False, 1.0), .022, .016, zt + .013, 0, 30); T.pon(fresa(2, True, 1.0), .028, -.006, zt + .010, 0, -60); T.pon(arandano(), .016, -.014, zt + .0056); T.pon(arandano(1), -.012, -.014, zt + .0056); T.pon(frambuesa(), -.024, -.004, zt); T.pon(perejil(1), -.014, .022, zt + .004); picado(T, lambda i: cubito("elote", .0058, i % 4, "#ffffff", .5, .03), 14, .040, zt + .002, 5); T.muerde(q); p.pon(T)
    for i in range((4, 3, 2, 1, 0)[e]): p.pon((fresa(i % 4, i == 1, .95), arandano(), frambuesa())[i % 3], .088 - .012 * i, .052 + .010 * (i % 2), z + (.012 if i % 3 == 0 else .0055 if i % 3 == 1 else 0), 60 * i, 90 if i % 3 == 0 else 0)
    c, ri = cuenco(.021, .028, "crema", 26); p.pon(c, -.090, .046, z); charco(p, ri(.021) * .97 if e < 4 else .010, .0010, Piel("lisa", tinte="#d07a12", jugo=1), z + (.022, .018, .013, .009, .004)[e], -.090, .046, 4, 22)
    if e: migas(p, 9 * e, .045, z + .001, "miga", 3, (.0014, .0050), "#f0c888", .02, -.05)
    if e == 4: embarrada(p, -.04, -.02, .04, .03, .05, MI, z + .0008, 4, 5); cruzados(p, z, .015, -.012); picado(p, lambda i: cubito("elote", .0058, i % 4, "#ffffff", .5, .03), 4, .05, z + .003, 5)


@platillo("chicken_waffles", "Chicken & waffles de lujo", "desayuno", "desayuno comida", mano=True, vapor=True)
def chicken_waffles(p, e):
    pl, z = plato(.150, "blanca", "coupe"); p.pon(pl); q = {0: None, 1: [medio([.4, -.92, 0], .036)], 2: [medio([.4, -.92, 0], .004)], 3: [medio([.4, -.92, 0], -.030)]}.get(e); MI = Piel("lisa", "arriba", m=.16, tinte="#b85c0e", jugo=1); charco(p, orilla((.080, .076, .068, .056, .036)[e], 9, .10), .0024 if e < 4 else .0010, MI, z, 0, 0, 7, 56); R = .064
    if e < 4:
        for j in range(2):
            w = lambda P: np.minimum(np.abs(np.mod(P[..., 0] / .0165 + .5, 1) - .5), np.abs(np.mod(P[..., 1] / .0165 + .5, 1) - .5)) * .0165; f = lambda P: smax(smax(np.hypot(P[..., 0], P[..., 1]) - R, np.abs(P[..., 2] - .0085) - .0085, .003), np.minimum(w(P) - .0024, np.minimum(np.abs(P[..., 2] - .0085) - .0036, 1)), .0016); p.solido(en(f, .003 * j, .002 * j, z + .001 + .0165 * j, 0, 0, 22 * j), ([-R - .004, -R - .004, z], [R + .006, R + .006, z + .019 + .0165 * j]), .0019, Piel("waffle", m=.05, tinte=varia("#ffffff", "#f4cc94", f=40, k=j), jugo=.1), 1700, Piel("miga", m=.05, tinte="#ffe8b0"), q, error=.006)
        zt = z + .0345; T = Plato(); piezas_ = ((-.022, .012, 20, 1), (.020, .020, -40, 2), (.004, -.022, 80, 3)); Q2 = Plato()
        for i, (x, y, a, k) in enumerate(piezas_[:(3, 3, 2, 1)[e]]): _pollo(Q2, x, y, zt + .001 + .010 * (i == 2), a, k, [(lambda b: lambda P: b(P))(b) for b in ([mordida(-.028, 0, 0, .016, 6, 3, .1)] if e and i == (3, 3, 2, 1)[e] - 1 else [])] or None)
        charco(T, orilla(.020, 4, .3), .0020, MI, zt + .027, -.010, .006, 5, 30); [chorreo(T, [(*pol(.044, a), zt + .0004), (*pol(.0615, a), zt + .0004), (*pol(.0650, a), zt - .004), (*pol(.0655, a), zt - l)], .0042, Piel("lisa", tinte="#b85c0e", jugo=1)) for a, l in ((-70, .026), (205, .018), (-25, .020), (250, .012), (120, .024))]; m = Plato().solido(caja(.020, .019, .008, .0028), ([-.010, -.010, 0], [.010, .010, .008]), .0013, Piel("queso", m=.04, tinte="#ffe894", jugo=.8), 150); T.pon(m, .002, .004, zt + .031, 20, 6); microhojas(T, .010, .016, zt + .026, 4, .010, 5); sal(T, [(g(i).normal(0, .022), g(i + 30).normal(0, .02), zt + .030) for i in range(12)], 4); T.muerde(q); p.pon(Q2).pon(T)
    c, ri = cuenco(.021, .028, "azul", 26); p.pon(c, .094, .050, z); charco(p, ri(.021) * .97 if e < 4 else .010, .0010, Piel("lisa", tinte="#b85c0e", jugo=1), z + (.022, .018, .013, .009, .004)[e], .094, .050, 4, 22)
    if e: migas(p, 11 * e, .05, z + .001, "frito", 3, (.0014, .0055), x=.02, y=-.05)
    if e == 4: embarrada(p, -.04, -.02, .04, .03, .05, MI, z + .0008, 4, 5); p.pon(hueso(.07, .0045), -.03, .03, z, 30); cruzados(p, z, .015, -.012)
def _pollo(p, x, y, z, rz, k, quita):
    q = g(k); a, b, h = .058, .038, .024; f = lambda P: smax((np.abs(P[..., 0] / (a / 2)) ** 2.3 + np.abs(P[..., 1] / (b / 2) * (1 + .5 * P[..., 0] / a)) ** 2.3 + np.abs((P[..., 2] - h / 2) / (h / 2)) ** 2.3) ** (1 / 2.3) * h / 2 - h / 2, -P[..., 2] - .002, .002); p.pon(Plato().solido(f, ([-a * .6, -b * .8, -.002], [a * .6, b * .8, h + .004]), .0014, Piel("frito", m=.042, tinte=varia("#ffffff", "#ffdca8", "#e8a868", f=70, k=k), jugo=moja(.05, .6, 120, k)), 760, Piel("hebra", m=.03, tinte="#fff4e4", jugo=.6), quita, det=lambda P: .0030 * (.62 - bolitas(P + .002 * nubes(P, 200, 2, k)[..., None], 150, k)) + .0012 * nubes(P, 330, 2, k), amp=.0032, error=.01, det_corte=lambda P: .0014 * nubes(P, 320, 2)), x, y, z, rz)


@platillo("botanero", "Botana de la casa: nueces, aceitunas y habas", "botana", "comida cena", mano=True)
def botanero(p, e):
    f = (1, .75, .5, .2, .0)[e]; q = g(6); c, ri = cuenco(.044, .032, "crema"); p.pon(c, -.030, 0, 0); c2, _ = cuenco(.034, .028, "azul"); p.pon(c2, .052, .012, 0)
    for i in range(int(92 * f)): u = i / 92; r = (.018 + .016 * u) * math.sqrt(q.random()); dx, dy = pol(r, q.random() * 360); p.pon(trozo("semilla", i % 4, *((.018, .010, .007), (.015, .011, .008), (.011, .010, .008))[i % 3], ("#fff0cc", "#e8a868", "#c87c48")[i % 3], .3), -.030 + dx, dy, .012 + .022 * u + .005 * (1 - r / .034), q.random() * 360, q.normal(0, 30), q.normal(0, 30))
    for i in range(int(16 * f)): u = i / 16; r = (.012 + .012 * u) * math.sqrt(q.random()); dx, dy = pol(r, i * 137); p.pon(bola(.0082, "lisa", ("#8a9a34", "#6a7a24", "#4a1e34")[i % 3], .9, 110, sx=1.25), .052 + dx, .012 + dy, .0145 + .013 * u, q.random() * 360, q.normal(0, 30)); p.pon(bola(.0022, "lisa", "#d8301c", .8, 40), .052 + dx + .009, .012 + dy, .0145 + .013 * u) if i % 3 < 2 else None
    sal(p, [(-.030 + q.normal(0, .016), q.normal(0, .016), .036 * f + .004) for _ in range(20)] if f else [], 3); p.pon(ramito(2), -.050, -.010, .034, 30) if e < 2 else None
    if e: migas(p, 6 * e, .07, .0002, "semilla", 3, (.0014, .004)); [p.pon(bola(.0036, "semilla", "#a86a3c", .4, 50, sx=1.6), .052 + .010 * math.cos(i * 2), .012 + .010 * math.sin(i * 2), .008, 60 * i) for i in range(e + 1)]
from cocina_parrilla import ramito  # noqa: E402
