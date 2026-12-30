# RLR · Isla La Encantada — Ricardo López Reyero
# Del mar: ceviches, tiraditos, pulpo, langosta, pesca a la talla, sushi, paella. No se corre: lo recorre fabrica.py.
from despensa import *  # noqa: F401,F403
from despensa import g, guarda, pol, rad
from receta import platillo
from cocina_mexicana import cilantro, cebollita, curtida, salsita, tazon

_RLR = "Ricardo López Reyero"
ACEITE = Piel("caldo", m=.05, tinte="#e8c23c", jugo=1); TIGRE = Piel("caldo", "arriba", m=.18, tinte="#fff8dc", jugo=.7)


def cama(p, piezas_, n, r, z, h, k=0, x=0, y=0, sy=1.0, incl=26, s=(.9, 1.15)):
    """Montoncito de cosas: lo de adentro alto, lo de afuera a ras."""
    q = g(k)
    for i in range(n): u = i / max(1, n - 1); d = r * math.sqrt(1 - u) * (.55 + .5 * q.random()); dx, dy = pol(d, i * 137.5); p.pon(piezas_(i) if callable(piezas_) else piezas_, x + dx, y + dy * sy, z + h * u * (.75 + .25 * q.random()), q.random() * 360, q.normal(0, incl), q.normal(0, incl), s[0] + (s[1] - s[0]) * q.random())
    return p


@platillo("ceviche_acapulco", "Ceviche de pescado estilo Acapulco", "crudo")
def ceviche_acapulco(p, e):
    pl, zb = plato(.120, "mar", "coupe"); p.pon(pl); c, ri = cuenco(.066, .050, "blanca"); p.pon(c, -.012, 0, zb); x, z = -.012, zb + (.040, .033, .025, .017, .009)[e]; R = ri(z - zb)
    if e < 4:
        charco(p, R * .99, .0010, Piel("caldo", "arriba", m=.13, tinte="#f0a078", jugo=1), z - .001, x, 0, 6, 44); f = (1, .72, .46, .2)[e]
        cama(p, lambda i: cubito("blanco_mar", .0100, i % 5, "#ffffff", .75, .03), int(46 * f), R * .82, z, .014 * f, 3, x); cama(p, lambda i: cubito("pulpa", .0080, i % 5, "#e8301c", .85), int(24 * f), R * .85, z + .002, .013 * f, 5, x); cama(p, lambda i: cubito("aguacate", .0095, i % 5, "#f4ffd8", .5, .024), int(15 * f), R * .75, z + .003, .014 * f, 7, x)
        G = lambda X, Y: z + .004 + .014 * f * max(0, 1 - (math.hypot(X - x, Y) / R) ** 2); curtida(p, int(12 * f), R * .8, 0, 8, x, 0, G); cebollita(p, int(18 * f), R * .8, 0, 9, x, 0, G); cilantro(p, int(20 * f), R * .85, 0, 11, x, 0, G); picado(p, lambda i: rodaja("pepino", .0042, .0012, "#6aa84a", k=i % 3), int(8 * f), R * .7, 0, 12, x, 0, zf=G)
        if e < 2: aguacate(p, x + .006, -.018, z + .014, 14, 5 - 2 * e, .0050, s=.8)
    else: charco(p, orilla(.030, 3, .2), .0012, Piel("caldo", tinte="#f0a078", jugo=1), zb + .0055, x, 0, 5, 28); cilantro(p, 4, .02, zb + .008, 5, x); p.pon(cubito("pulpa", .006, 2, "#e8301c", .8), x + .01, .01, zb + .009); cuchara_en(p, .066, .050, zb, 118, x)
    for i in range((7, 5, 3, 1, 0)[e]): p.pon(totopo(i % 6, .038), .086 - .004 * (i // 3), -.044 + .015 * i, zb + .006 + .003 * (i % 2), 50 + 24 * i, 14, 0)
    limones(p, [(.040, -.080, 10), (-.020, -.086, 170)][:(2, 1, 1, 0, 0)[e]], zb + .004)
    if e: migas(p, 7 * e, .03, zb + .002, "totopo", 3, (.0014, .005), x=.08)


@platillo("ceviche_corvina", "Ceviche clásico peruano de corvina", "crudo")
def ceviche_corvina(p, e):
    pl, z = plato(.142, "negra", "hondo"); p.pon(pl); z += .004; f = (1, .72, .46, .2, 0)[e]
    if e < 4:
        charco(p, orilla((.092, .086, .078, .066)[e], 3, .03), .0040, TIGRE.con(m=.2), z, 0, 0, 7, 56); cama(p, lambda i: cubito("blanco_mar", .0155, i % 6, "#fffdf8", .8, .035, .0022, .0125, .0110), int(26 * f), .046, z + .006, .026 * f, 3, -.012, .004, incl=18); G = lambda X, Y: z + .012 + .026 * f * max(0, 1 - (math.hypot(X + .012, Y - .004) / .050) ** 2)
        for i in range(int(17 * f)): dx, dy = pol(.028 * math.sqrt(g(i).random()), i * 137); p.pon(aro(.021, .0024, .0024, "cebolla", "#ffc8e4", .52, i % 4), -.012 + dx * .7, dy * .7, G(dx * .7 - .012, dy * .7) + .002 + .0012 * (i % 5), i * 67, g(i).normal(0, 18), g(i + 9).normal(0, 18))
        picado(p, lambda i: rodaja("lisa", .0030, .0010, ("#e83a14", "#f6a010")[i % 2]), int(14 * f), .045, 0, 5, -.012, 0, zf=lambda X, Y: G(X, Y) + .003); cilantro(p, int(16 * f), .044, 0, 6, -.012, 0, lambda X, Y: G(X, Y) + .003); microhojas(p, -.012, .004, z + .044, 4 if e == 0 else 0, .008, 2)
        for i in range((3, 2, 1, 1)[e]): p.pon(rodaja("pulpa", .021, .0095, "#f08a28"), .058 + .006 * i, .040 - .024 * i, z + .004 + .0035 * i, 20 * i, 14, -12)
        for i in range((12, 8, 5, 2)[e]): dx, dy = pol(.012, i * 137); p.pon(_choclo(i % 4), -.066 + dx, -.030 + dy * 1.3, z + .006 + .005 * (i % 3), i * 50, 20)
        picado(p, lambda i: bola(.0036, "tostado", "#ffd890", .2, 50, rug=.12, k=i % 3), (12, 8, 5, 2)[e], .015, z + .006, 9, -.040, -.062)
    else: charco(p, orilla(.040, 5, .2), .0012, TIGRE, z, .01, 0, 5, 34); curtida(p, 4, .03, z + .002, 5); cilantro(p, 5, .035, z + .002, 6); p.pon(_choclo(1), .03, .01, z + .004); cruzados(p, z + .001, .015, -.01, que=("tenedor", "cuchara"))
    limones(p, [(.062, -.046, 60)][:e < 2], z + .004)
@guarda
def _choclo(k): return Plato().solido(funde(.002, elipsoide(.0066, .0058, .0044), elipsoide(.003, .003, .003, (0, -.005, 0))), ([-.007, -.009, -.005], [.007, .007, .005]), .0014, Piel("lisa", tinte=varia("#ffe88c", "#fbd45c", f=160, k=k), jugo=.5), 74, error=.03)


@platillo("tiradito", "Tiradito de atún con ají amarillo", "crudo")
def tiradito(p, e):
    pl, z = plato(.150, "negra", "coupe"); p.pon(pl); AJI = Piel("crema", m=.06, tinte="#ffc23a", jugo=.85); n = (9, 7, 4, 2, 0)[e]
    if e < 4:
        charco(p, orilla((.088, .084, .076, .066)[e], 4, .06), .0036, AJI, z, 0, 0, 7, 60, sy=.78, rizo=.35)
        for i in range(n): j = i - 4; p.pon(_lamina("atun"), .0180 * j, .002 - .0018 * j * j * .35, z + .0066, 90 - 4 * j, -20, 0, 1, ("#ffffff", "#ffe4e0", "#fff4ee")[i % 3]); X, Y = .0175 * j + .003, .014 * (-1) ** i; p.pon(rodaja("lisa", .0085, .0010, "#fff4f6", k=i % 3), X, Y, z + .0105, 0, 8, -12); p.pon(aro(.0084, .0009, .0011, "lisa", "#d81c50"), X, Y, z + .0105, 0, 8, -12)
        picado(p, ajonjoli(), 7 * n, .06, z + .0105, 5, -.012 * (9 - n) * .7, 0, .5, s=(1.1, 1.5), incl=90); cilantro(p, 2 * n, .06, z + .0115, 6, -.012 * (9 - n) * .7, 0, sy=.5); gotas(p, [(.085 * math.cos(a), .068 * math.sin(a), .0034 - .0012 * (i % 3) / 2) for i, a in enumerate(np.linspace(3.4, 6.0, 12))][:12 - 3 * e], ACEITE, z + .0012, .4); microhojas(p, .010, .004, z + .011, 3 if e < 2 else 0, .008, 3)
        for i in range((5, 4, 2, 1)[e]): p.pon(aro(.012, .0018, .0018, "cebolla", "#ff9ac8", .5, i % 4), -.02 + .014 * i, .020 * (-1) ** i, z + .0125, 70 * i, 20)
    else: embarrada(p, -.07, -.02, .06, .02, .06, AJI, z, 3, 8); embarrada(p, -.03, -.04, .04, -.03, .02, AJI, z, 5, 3); picado(p, ajonjoli(), 12, .06, z + .001, 5, incl=90); cruzados(p, z, .015, -.012)
@guarda
def _lamina(celda, a=.062, b=.030, h=.0036, tinte="#ffffff"): return Plato().solido(lambda P: smax((np.abs(P[..., 0] / (a / 2)) ** 3 + np.abs(P[..., 1] / (b / 2)) ** 3) ** (1 / 3) * b / 2 - b / 2, np.abs(P[..., 2] - h / 2 - 6 * P[..., 0] ** 2 * .6) - h / 2, .0014), ([-a / 2, -b / 2, -.001], [a / 2, b / 2, h + .005]), .0016, Piel(celda, "arriba", m=.066, tinte=tinte, jugo=.8), 260, det=lambda P: .0003 * nubes(P, 200, 2), amp=.0004, error=.01)


@platillo("pulpo_olivo", "Pulpo a las brasas al olivo", vapor=True)
def pulpo_olivo(p, e):
    pl, z = plato(.150, "crema", "coupe"); p.pon(pl); OLI = Piel("crema", m=.07, tinte="#a88098", jugo=.6)
    if e < 4:
        charco(p, orilla(.080, 7, .08), .0040, OLI, z, -.004, .0, 7, 56, sy=.72, rizo=.4)
        for i, (x, y) in enumerate(((-.055, .012), (-.028, -.022), (.0, .020), (.028, -.020), (.050, .014), (-.012, .0), (.030, .018))[:(7, 5, 3, 1)[e]]): p.pon(rodaja("pulpa", .0165, .0085, "#ffd878", k=i % 3), x, y, z + .003, 40 * i, 4, 3); p.pon(rodaja("tostado", .0150, .0009, "#ffc060", k=i % 3), x, y, z + .0112, 40 * i, 4, 3)
        T = ((tentaculo(1, .150, .0125), -.062, -.026, 14), (tentaculo(2, .135, .0115, -1.0), -.050, .024, -8), (tentaculo(4, .105, .0100), -.010, .006, 30))
        for i, (t, x, y, a) in enumerate(T[:(3, 2, 2, 1)[e]]): p.pon(t, x, y, z + .012 + .006 * (i == 2), a) if not (e == 2 and i == 1) else p.pon(_medio_tent(), x, y, z + .012, a)
        G = z + .026; gotas(p, [(-.075 + .0, -.030, .004), (.060, -.040, .005), (.074, -.010, .003), (.02, -.056, .004), (-.03, .052, .0045), (.05, .046, .003)], ACEITE, z + .001, .4); picado(p, lambda i: bola(.0050, "lisa", "#3a1c30", .8, 70, sx=1.25), (7, 5, 3, 1)[e], .062, z + .008, 5, sy=.7); cilantro(p, 14 - 4 * e, .05, G, 6, sy=.5); picado(p, lambda i: trozo("frito", i % 3, .0050, .0042, .0020, "#ffe0a0"), 14 - 4 * e, .05, G, 8, sy=.45); microhojas(p, .02, .01, z + .028, 5 - e, .014, 7); sal(p, [(g(i).normal(0, .035), g(i + 30).normal(0, .015), G) for i in range(16)], 2)
    else: embarrada(p, -.07, -.03, .05, .03, .06, OLI, z, 3, 8); p.pon(tentaculo(5, .032, .0055), .02, .035, z, 40); gotas(p, [(-.06, .03, .005), (.05, -.04, .006), (.02, .05, .003)], ACEITE, z, .3); p.pon(bola(.005, "lisa", "#3a1c30", .8, 70, sx=1.25), -.04, .03, z + .005); cruzados(p, z, .015, -.012)
@guarda
def _medio_tent(): t = Plato().pon(tentaculo(2, .135, .0115, -1.0)); t.partes = [{**q, "T": q["T"][q["P"][q["T"]].mean(1)[:, 0] > .055]} for q in t.partes]; t.partes = [q for q in t.partes if len(q["T"])]; return t.pon(rodaja("blanco_mar", .0072, .0012, "#fff4f0"), .0545, .010, .0105, 0, 0, -90)


@platillo("causa", "Causa limeña de camarón", "entrada")
def causa(p, e):
    pl, z = plato(.140, "azul", "coupe"); p.pon(pl); R, H = .038, .050; q = {0: None, 1: [medio([.45, -.89, 0], .014)], 2: [medio([.45, -.89, 0], -.004)], 3: [medio([.45, -.89, 0], -.020)]}.get(e); CA = Piel("lisa", tinte="#ff9a4a", jugo=.8)
    def ti(P, N): c = np.array([rgb("#f6c338")] * len(P)); w = P[:, 2] - z + .0010 * nubes(P, 160, 2); c[(w > .017) & (w < .0225)] = rgb("#b4c85c"); c[(w > .0225) & (w < .030)] = rgb("#ffe2cc"); return c * (.94 + .10 * nubes(P, 300, 2, 3))[:, None]
    if e < 4:
        f = en(lambda P: disco(R, H, .0035)(P), 0, 0, z); p.solido(f, ([-R, -R, z], [R, R, z + H]), .0016, Piel("crema", m=.05, tinte=ti, jugo=.3), 1500, Piel("crema", m=.04, tinte=ti, jugo=.45), q, det=lambda P: .0008 * nubes(P, 200, 3) + .0014 * nubes(P, 160, 2, 4) * ((P[..., 2] > z + .017) & (P[..., 2] < z + .030)), amp=.0018, error=.008, det_corte=lambda P: .0012 * nubes(P, 260, 2)); T = Plato(); zt = z + H
        charco(T, orilla(.028, 3, .06), .0030, CA.con(tinte="#ffb060"), zt - .0006, 0, 0, 5, 34)
        for i in range(3): dx, dy = pol(.012, 90 + 120 * i); T.pon(camaron(i % 2, .92), dx, dy, zt + .010, 100 + 120 * i, 58, 0)
        T.pon(rodaja("lisa", .008, .001, "#fff4f6"), .010, -.018, zt + .004, 0, 20); aguacate(T, -.016, -.012, zt + .002, 30, 4, .004, s=.62); microhojas(T, 0, .002, zt + .010, 4, .007, 3); picado(T, lambda i: bola(.0019, "lisa", "#ff7a1c", .9, 30), 14, .018, zt + .004, 5); T.muerde(q); p.pon(T)
        C = Plato(); [C.pon(camaron(i % 2, 1.0), *pol(.064, a), z + .001, a + 90) for i, a in enumerate((20, 60, 100, 150)[:(4, 3, 2, 1)[e]])]; p.pon(C)
        if e: picado(p, lambda i: trozo("crema", i % 3, .010, .008, .006, "#f6c338", .3), 3 * e, .02, z + .003, 5, .012, -.045, .5)
    gotas(p, [(*pol(.074 + .006 * (i % 2), 190 + i * 17), .0058 - .0004 * i) for i in range(10)][:10 - e], CA, z, .45); gotas(p, [(*pol(.090, 198 + i * 17), .0022) for i in range(8)], Piel("lisa", tinte="#6a9a2c", jugo=.8), z, .45)
    if e == 4: embarrada(p, -.03, -.02, .03, .02, .05, Piel("crema", tinte="#f6c338", jugo=.4), z, 3, 6); embarrada(p, -.01, -.03, .03, .0, .02, CA, z + .0004, 5, 3); p.pon(_cola(), .05, .03, z + .002, 30); p.pon(_cola(), .058, .018, z + .002, 80); cruzados(p, z, .010, -.01)
@guarda
def _cola():
    """La cola del camarón, lo único que se deja."""
    p = Plato().tira([(0, 0, .0022), (.005, 0, .0024)], [.0024, .0030], Piel("langosta", tinte="#ff9a7a"), 7)
    for da in (-26, 0, 26): a = rad(180 + da); p.hoja(lambda U, V, a=a: (V * .012 * math.cos(a) - (U - .5) * .0062 * np.sin(PI * (.12 + .8 * V)) * math.sin(a), V * .012 * math.sin(a) + (U - .5) * .0062 * np.sin(PI * (.12 + .8 * V)) * math.cos(a), .002 + .001 * V), 3, 4, Piel("langosta", tinte="#ff9a7a", jugo=.6), grosor=.0005)
    return p


def nigiri(p, x, y, z, rz, celda="salmon", tinte="#ffffff", quita=None, k=0, kobi=None):
    """Nigiri: arroz apretado a mano y la lámina de pescado que lo abraza."""
    Q = Plato(); ar = lambda P: smax((np.abs(P[..., 0] / .0235) ** 2.6 + np.abs(P[..., 1] / .0110) ** 2.6 + np.abs((P[..., 2] - .0095) / .0098) ** 2.6) ** (1 / 2.6) * .0110 - .0110, -P[..., 2], .002); Q.solido(ar, ([-.025, -.012, 0], [.025, .012, .021]), .0013, Piel("arroz", m=.036, tinte="#fffdf4", jugo=.2), 420, quita=quita, det=lambda P: .0010 * nubes(P, 420, 2, k), amp=.0012, error=.012); r_ = g(k)
    G = Plato()
    for i in range(26): a = r_.random() * 360; G.pon(grano(0), .0225 * math.cos(rad(a)), .0112 * math.sin(rad(a)), .002 + .012 * r_.random(), a + 90 + r_.normal(0, 40), r_.normal(0, 40), r_.normal(0, 30))
    ls = lambda P: smax(np.abs(smax(lambda_n(P), 0 * P[..., 0] - 9, .001)) - .0022, np.maximum(np.maximum(np.abs(P[..., 0]) - .0295, np.abs(P[..., 1]) - .0130), .0125 + 5 * P[..., 0] ** 2 * -1.2 - P[..., 2]), .002); lambda_n = lambda P: (np.abs(P[..., 0] / .0330) ** 2.4 + np.abs(P[..., 1] / .0140) ** 2.4 + np.abs((P[..., 2] - .0085) / .0135) ** 2.4) ** (1 / 2.4) * .0135 - .0135
    Q.solido(ls, ([-.031, -.0145, .004], [.031, .0145, .0265]), .0013, Piel(celda, lambda P, N: np.stack([.5 + P[:, 0] / .066, .5 + P[:, 1] / .040], 1), tinte=tinte, jugo=.8), 420, quita=quita, error=.01); Q.pon(G.muerde(quita))
    if kobi == "alga" and not quita: Q.tira([(0, -.0135, .001), (0, -.0148, .012), (0, -.010, .0235), (0, 0, .0252), (0, .010, .0235), (0, .0148, .012), (0, .0135, .001)], .0042, Piel("alga", m=.03), 6, .14)
    if kobi == "ikura" and not quita: picado(Q, lambda i: bola(.0021, "lisa", "#ff6a14", .95, 36), 9, .007, .0265, k)
    if kobi == "cebollin" and not quita: picado(Q, anillito(), 6, .006, .0262, k)
    return p.pon(Q, x, y, z, rz)


@guarda
def maki(rel="salmon", k=0):
    """Maki: alga, arroz y el centro."""
    r, h = .0155, .020; p = Plato(); p.torno([(0, 0), (r - .001, 0), (r, .001), (r, h - .001), (r - .0012, h), (r - .0014, h - .0006)], Piel("alga", m=.05, jugo=.15), 26, suave=50); p.solido(lambda P: disco(r - .001, .003, .0012, (0, 0, h - .0032))(P), ([-r, -r, h - .004], [r, r, h + .001]), .0013, Piel("arroz", m=.030, tinte="#fffdf4", jugo=.2), 260, det=lambda P: .0009 * nubes(P, 420, 2, k), amp=.001, error=.012); q = g(k)
    for i in range(16): d, a = .0068 + .0062 * q.random(), i * 137.5; p.pon(grano(0), *pol(d, a), h + .0002, q.random() * 360, q.normal(0, 14))
    a = .0085; p.pon(cubito({"salmon": "salmon", "atun": "atun", "aguacate": "aguacate"}[rel], a, k, "#ffffff", .8, .03, .001, a * .8, .006), .0008, .0012, h - .0008); p.pon(cubito("aguacate", .0055, k + 1, "#eaffc0", .5, .02, .001, .006, .006), -.0050, -.0042, h - .0010); return p


@platillo("sushi_omakase", "Sushi omakase de la isla", "crudo", mano=True)
def sushi_omakase(p, e):
    pl, z = tabla(.31, .165, .014, False); p.pon(pl); PZ = [("salmon", "#ffffff", "ikura"), ("atun", "#ffffff", None), ("blanco_mar", "#fff6ea", "cebollin"), ("camaron", "#fff4ee", "alga"), ("salmon", "#ffd8a8", None)]; orden = [4, 0, 2, 1, 3]; n = (5, 4, 2, 1, 0)[e]; quedan = sorted(orden[5 - n:]) if n else []
    for i in quedan: ce, ti, ko = PZ[i]; nigiri(p, -.116 + i * .044, .030, z, 78, ce, ti, [mordida(-.026, 0, 0, .0125, 5, 3, .04)] if e in (1, 3) and i == orden[5 - n] else None, i, ko)
    for i in range((6, 5, 3, 1, 0)[e]): p.pon(maki(("salmon", "atun", "aguacate")[i % 3], i % 3), -.118 + (i % 6) * .034 + (0 if i < 6 else .01), -.040, z, 60 * i)
    for i in range((4, 3, 2, 1, 1)[e]): dx, dy = pol(.009, i * 95); p.pon(loncha(i % 5, "lisa", .030, .020, "#ffc4b4", .7), .122 + dx, .044 + dy, z + .002 * i, 60 * i, 14)
    monte(p, .124, .006, z, .0125, .013 if e < 4 else .005, Piel("crema", m=.03, tinte="#a9c266", jugo=.2), [cucharada(.116, .0, z + .012, .008)] if e else None, 3, 1, 300, .0012, 300); s, ri = salsero("negra", .025, .014); p.pon(s, .122, -.046, z); charco(p, ri(.009) if e < 4 else orilla(.012, 2, .2), .0009, Piel("caldo", "arriba", m=.06, tinte="#4a1c0c", jugo=1), z + (.0095, .008, .0065, .005, .0035)[e], .122, -.046, 5, 26)
    if e < 4: hj = Plato(); [hj.pon(hojita(i, .050, .018, tinte="#b8e080"), .148 - .012 * i, .066, z + .002 + .002 * i, 60 + 24 * i) for i in range(2)]; p.pon(hj)
    else: picado(p, grano(0), 16, .06, z + .001, 5, -.03, .01, s=(1, 1.2)); gotas(p, [(-.05, .02, .003), (.0, -.03, .002), (.06, -.05, .004)], Piel("caldo", tinte="#4a1c0c", jugo=1), z, .2); p.pon(bola(.0021, "lisa", "#ff6a14", .95, 36), -.02, .01, z + .002)
    if e: [p.tira([(-.10, -.070 - .006 * i, z + .003), (.09, -.074 - .003 * i, z + .003)], [.0030, .0017], Piel("madera", m=.1, tinte="#c8906a" if False else "#7a3a22", jugo=.4), 7) for i in range(2)] if e == 4 else picado(p, grano(0), 5 * e, .05, z + .001, 5, -.05, 0)


@platillo("coctel_camaron", "Coctel de camarón estilo cantina", "crudo")
def coctel_camaron(p, e):
    """La copa es de cristal (material «cristal» del mundo)."""
    pl, zb = plato(.095, "blanca", "coupe"); p.pon(pl); zb -= .001; perf = [(0, .004), (.026, .004), (.031, .0012), (.030, 0), (.0305, .0024), (.012, .0062), (.0055, .012), (.0050, .030), (.0085, .036), (.026, .046), (.040, .068), (.0455, .098), (.0462, .100), (.0450, .1004), (.0385, .069), (.0245, .049), (0, .044)]; p.torno([(r, z + zb) for r, z in perf], None, 40, mat="cristal", suave=70); ri = lambda h: float(np.interp(h, [.045, .049, .069, .100], [.010, .0238, .0378, .0442])); hh = (.090, .080, .069, .058, .0475)[e]; z = zb + hh; R = ri(hh) * .985; SA = Piel("salsa_roja", "arriba", m=.10, tinte="#ffe0d0", jugo=1)
    perf_ = [(ri(h) * .985, zb + h) for h in np.linspace(.0445, hh, 7)]; p.torno([(0, zb + .0445)] + perf_, Piel("salsa_roja", m=.05, tinte="#ffd8c4", jugo=.9), 36, suave=80); charco(p, R, .0012, SA, z - .0006, 0, 0, 6, 40)
    if e < 4:
        f = (1, .7, .45, .2)[e]; cama(p, lambda i: camaron(i % 2, .80, cola=False), int(9 * f), R * .55, z + .003, .010, 3); cama(p, lambda i: cubito("aguacate", .0085, i % 5, "#f4ffd8", .5, .022), int(9 * f), R * .75, z + .003, .010, 5); cebollita(p, int(14 * f), R * .8, z + .007, 6); cilantro(p, int(12 * f), R * .8, z + .012, 7); picado(p, lambda i: cubito("pulpa", .0060, i % 4, "#e8301c", .8), int(10 * f), R * .8, z + .006, 8)
        for i in range((4, 3, 2, 1)[e]): a = 40 + 74 * i; dx, dy = pol(R + .004, a); p.pon(camaron(i % 2, 1.12), dx * .93, dy * .93, zb + .100 - .004, a + 90, 90, 0)
    for i in range((3, 2, 1, 1, 0)[e]): p.pon(_salada(i % 2), .070 - .004 * i, -.030 + .012 * i, zb + .008 + .003 * i, 20 * i, 10)
    limones(p, [(-.062, -.036, 130)][:e < 3], zb + .004)
    if e == 4: p.pon(cubierto("cuchara"), .066, -.004, zb + .004, 14, 0, 0, .8); [p.pon(_cola(), *pol(.062, 200 + 26 * i), zb + .009, 50 * i) for i in range(3)]; migas(p, 10, .02, zb + .008, "tostado", 2, x=.06, y=-.02)
@guarda
def _salada(k):
    f = lambda P: smax(np.maximum(np.abs(P[..., 0]), np.abs(P[..., 1])) - .024, np.abs(P[..., 2] - .002) - .0018, .001) + .0016 * np.maximum.reduce([np.clip(1 - np.hypot(P[..., 0] - x, P[..., 1] - y) / .0016, 0, 1) for x in (-.014, 0, .014) for y in (-.014, 0, .014)]); return Plato().solido(f, ([-.025, -.025, 0], [.025, .025, .005]), .0016, Piel("tostado", m=.06, tinte="#fff0d0"), 220, det=lambda P: .0007 * nubes(P, 120, 2, k), amp=.001, error=.01)


@platillo("paella", "Paella mixta de mariscos", "centro", vapor=True)
def paella(p, e):
    R = .150; p.torno([(0, 0), (R * .86, 0), (R * .90, .002), (R, .030), (R + .0025, .031), (R + .001, .0325), (R - .002, .031), (R * .89, .005), (0, .004)], Piel("hierro", "arriba", m=.36, tinte="#d8d8de", jugo=.12), 72, suave=40)
    for s in (-1, 1): p.tira([(s * R, -.026, .029), (s * (R + .017), -.020, .036), (s * (R + .020), .020, .036), (s * R, .026, .029)], .0042, Piel("acero", m=.05, tinte="#f2c860", jugo=.5), 8)
    q = {0: None, 1: [medio([0, -1, 0], .062)], 2: [medio([-.25, -1, 0], .010)], 3: [medio([-.25, -1, 0], -.062)], 4: None}[e]; z = .004; AZ = "#ffb82c"; h = .014
    if e < 4:
        f = en(lambda P: disco(R * .90, h, .004)(P), 0, 0, z); p.solido(f, ([-R * .9, -R * .9, z], [R * .9, R * .9, z + h]), .0026, Piel("arroz", m=.038, tinte=varia("#ffb62a", "#ff9e14", "#ffc850", f=40), jugo=.4), 2100, Piel("arroz", m=.05, tinte="#ffcf5c", jugo=.35), q, det=lambda P: .0022 * nubes(P, 70, 3) + .0012 * nubes(P, 330, 2, 4), amp=.003, error=.008); T = Plato(); zt = z + h; r_ = g(7)
        for i in range(120): dx, dy = pol(R * .86 * math.sqrt(r_.random()), r_.random() * 360); T.pon(grano(0, AZ, .0040, .0012), dx, dy, zt + .0006, r_.random() * 360, r_.normal(0, 20), r_.normal(0, 20))
        for i in range(10): a = 18 + i * 36; dx, dy = pol(.092, a); T.pon(camaron(i % 2, 1.35), dx, dy, zt + .003, a + 100, 14, 0)
        for i in range(9): a = 36 * i + 4; dx, dy = pol(.115 if i % 2 else .058, a); T.pon(mejillon(i % 3), dx, dy, zt + .001, a + 200, 0, 0, 1.15)
        for i in range(7): a = 51 * i + 20; dx, dy = pol(.030 + .035 * (i % 2), a); T.pon(aro(.0125, .0056, .0060, "lisa", "#fff0e4", 1.0, i % 3), dx, dy, zt + .003, a, 14)
        picado(T, bola(.0036, "lisa", "#6fae34", .6, 40), 34, R * .8, zt + .002, 5); picado(T, lambda i: cubito("pulpa", .0085, i % 4, "#d8241a", .8, .02, .001, .0045, .003), 26, R * .8, zt + .002, 6); cilantro(T, 34, R * .8, zt + .003, 7)
        for i in range(6): a = 60 * i; dx, dy = pol(R * .80, a); T.pon(media_luna("amarillo", .024), dx, dy, zt + .012, a + 90, -36)
        T.muerde([(lambda a: lambda P: a(P) - .004)(a) for a in q] if q else None); p.pon(T)
    if e:
        y0 = {1: -.10, 2: -.06, 3: -.02, 4: 0}[e]; embarrada(p, -.07, y0, .07, y0 - .01, .06, Piel("arroz", m=.05, tinte="#c87a28", jugo=.5), z + .0004, 3, 7); picado(p, grano(0, AZ, .0040, .0012), 16 * e, .07, z + .001, 5, 0, y0, .6)
        for i in range((0, 1, 2, 4, 6)[e]): a = 200 + 28 * i; dx, dy = pol(.10 if e < 4 else .06 + .05 * (i % 2), a + (50 * i if e == 4 else 0)); p.pon(_concha_vacia(), dx, dy, z + .001, 70 * i)
        if e == 4: [p.pon(_cola(), *pol(.09, 60 * i), z + .001, 50 * i) for i in range(4)]; p.pon(rodaja("citrico", .020, .003, "#ffe84a", True), .06, .06, z, 40); p.pon(cubierto("cuchara"), -.02, .02, z + .003, 60, 0, 0, 1.2)
@guarda
def _concha_vacia(): p = Plato(); p.partes = Plato().pon(mejillon(0)).partes[:4]; return p


@platillo("langosta", "Langosta a la mantequilla y limón", vapor=True)
def langosta(p, e):
    pl, z = plato(.165, "crema", "coupe"); p.pon(pl); CA = Piel("langosta", m=.07, jugo=moja(.45, 1, 70, 2)); L = Plato(); q = g(3)
    # caparazón: cabeza, cola partida por el lomo con la carne afuera, tenazas, patas y antenas
    cab = lambda P: smax(elipsoide(.046, .0215, .0195, (-.052, 0, .018))(P) + .0012 * np.sin(P[..., 0] * 260) * (P[..., 2] > .02), -P[..., 2], .003); L.solido(cab, ([-.10, -.023, 0], [-.005, .023, .039]), .0018, CA, 760, det=lambda P: .0008 * nubes(P, 230, 2), amp=.001, error=.01)
    anc = lambda x: np.interp(x, [-.012, .03, .075], [.0235, .0215, .0145]); anillos = lambda x: .0016 * np.abs(np.sin((x + .012) * 2 * PI / .0290))
    cola = lambda P: smax(smax(np.abs((np.hypot(P[..., 1], (P[..., 2] - .013) * 1.15) - anc(P[..., 0]) - anillos(P[..., 0]))) - .0016, P[..., 2] - .0175, .001), np.abs(P[..., 0] - .032) - .046, .002); L.solido(cola, ([-.016, -.028, -.011], [.080, .028, .02]), .0017, CA, 1100, error=.01, det=lambda P: .0004 * nubes(P, 230, 2), amp=.0006); L.partes[-1]["P"][:, 2] = np.maximum(L.partes[-1]["P"][:, 2], .0004)
    b = {0: None, 1: [medio([1, 0, .2], .054)], 2: [medio([1, 0, .2], .030)], 3: [medio([1, 0, .2], .008)]}.get(e)
    if e < 4:
        car = lambda P: smax(funde(.003, *[elipsoide(.0135, .0185 - .0022 * i, .0150 - .0012 * i, (-.002 + i * .0165, 0, .0170)) for i in range(5)])(P), -P[..., 2] + .004, .002); L.solido(car, ([-.018, -.021, .003], [.080, .021, .034]), .0016, Piel("blanco_mar", m=.05, tinte=varia("#fff8ee", "#ffdcc4", "#ff8a5c", f=90, k=5, c=2.2), jugo=.85), 1100, Piel("hebra", m=.03, tinte="#fff6ec", jugo=.7, gira=90), b, det=lambda P: .0009 * nubes(P, 260, 3), amp=.0012, error=.01, det_corte=lambda P: .0016 * nubes(P, 320, 2)); M = Plato(); hilo_sobre(M, [(-.008 + .0095 * i, .009 * (-1) ** i) for i in range(9)], lambda X, Y: .0305 - .06 * max(0, X - .03) - Y * Y * 20, .0024, Piel("lisa", tinte="#f6c640", jugo=1)); cilantro(M, 18, .036, .032, 5, .030, 0, sy=.22); picado(M, anillito(), 14, .036, .032, 6, .030, 0, .22); M.muerde([(lambda a: lambda P: a(P) - .002)(a) for a in b] if b else None); L.pon(M)
    for i in range(5): a = rad(-50 + 25 * i); L.hoja(lambda U, V, a=a: (.077 + V * .030 * math.cos(a) - (U - .5) * .017 * np.sin(PI * (.16 + .66 * V)) * math.sin(a), V * .030 * math.sin(a) + (U - .5) * .017 * np.sin(PI * (.16 + .66 * V)) * math.cos(a), .005 + .003 * (1 - (2 * U - 1) ** 2) + .002 * V), 5, 6, CA.con(), uv=lambda u, v: np.stack([.2 + .3 * u, .2 + .4 * v], 1), grosor=.0012)
    for s in (-1, 1):
        L.tira([(-.066, s * .016, .014), (-.080, s * .036, .013), (-.074, s * .052, .012)], [.0048, .0056, .0060], CA, 8); te = lambda P, s=s: funde(.004, elipsoide(.026, .0135, .0090, (.012, 0, .009)), en(elipsoide(.0175, .0052, .0062), .040, .0056, .0085, 0, 0, -14), en(elipsoide(.0150, .0042, .0052), .038, -.0070, .0085, 0, 0, 16))(P); T = Plato().solido(te, ([-.018, -.016, 0], [.060, .016, .019]), .0018, CA, 520, det=lambda P: .0007 * nubes(P, 230, 2), amp=.0009, error=.012); L.pon(T, -.080 if s > 0 else -.076, s * .060, .001, 158 if s > 0 else 202, 0, 0, (1, s, 1) if False else 1)
        for i in range(4): x = -.050 + i * .014; L.tira([(x, s * .018, .012), (x - .004 + .004 * i, s * .036, .018), (x - .006 + .008 * i, s * .054, .003)], [.0024, .0020, .0008], CA, 6)
        L.tira(curva([(-.094, s * .006, .022), (-.112, s * .022, .036), (-.100, s * .056, .030), (-.050, s * .084, .012), (.010, s * .094, .010)], 18), np.linspace(.0016, .0005, 18), CA, 5); L.pon(bola(.0028, "lisa", "#140a08", .9, 50), -.086, s * .011, .030)
    p.pon(L, -.002, .006, z, -12); s, ri = salsero("negra", .026, .020); p.pon(s, .098, .060, z); charco(p, ri(.014) if e < 4 else orilla(.012, 2, .2), .0010, Piel("caldo", "arriba", m=.06, tinte="#ffd24a", jugo=1), z + (.0155, .013, .010, .007, .004)[e], .098, .060, 5, 26); limones(p, [(.078, -.070, 30), (.040, -.098, 0)][:(2, 1, 1, 0, 0)[e]], z + .001, "amarillo")
    if e < 4: charco(p, orilla(.030, 5, .3), .0010, Piel("lisa", tinte="#f2c23c", jugo=1), z, .036, -.040, 4, 30, sy=.6); microhojas(p, -.020, .070, z + .001, 3, .008, 4)
    else: embarrada(p, .0, -.05, .07, -.03, .03, Piel("lisa", tinte="#f2c23c", jugo=1), z, 3, 4); p.pon(rodaja("citrico", .02, .003, "#ffe84a", True), .07, -.07, z, 30); p.pon(cubierto("tenedor"), .070, .0, z + .001, 60)


def pez(p, x, y, z, rz, quita=None):
    """Pescado entero a la talla: mitad adobo rojo, mitad mantequilla y chile guajillo, piel tatemada, y abajo la carne blanca."""
    alto = lambda X: np.interp(X, [-.125, -.105, -.07, -.02, .04, .085, .10], [.012, .024, .034, .038, .029, .013, .011]); f = lambda P: smax(((P[..., 1] / alto(P[..., 0])) ** 2 + ((P[..., 2] - .014) / (.0165 * alto(P[..., 0]) / .036 + .003)) ** 2) ** .5 * .016 - .016, np.abs(P[..., 0] + .0125) - .1125, .004); Q = Plato(); ti = lambda P, N: np.where((P[:, 1] + .004 * nubes(P, 60, 2) > 0)[:, None], varia("#ff7a3c", "#f4551c", "#ff9a50", f=50)(P, N), varia("#ffb45a", "#f08a34", "#ffd08a", f=50)(P, N))
    taj = lambda P: -.0030 * np.maximum.reduce([np.clip(1 - np.abs(P[..., 0] + .35 * np.abs(P[..., 1]) - c) / .0030, 0, 1) for c in (-.045, -.018, .010, .038)]) * (P[..., 2] > .014)
    Q.solido(f, ([-.126, -.040, -.004], [.102, .040, .035]), .0019, Piel("piel_pez", m=.11, tinte=ti, jugo=moja(.35, 1, 60, 3)), 1900, Piel("blanco_mar", m=.035, tinte="#fffaf0", jugo=.6, gira=70), quita, det=lambda P: taj(P) + .0010 * nubes(P, 110, 3), amp=.004, error=.008, det_corte=lambda P: .0020 * np.abs(np.sin(P[..., 0] * 420 + 3 * nubes(P, 60, 2)))); AL = Piel("piel_pez", tinte="#ffc890", jugo=.4); _cola_pez(Q, AL)
    for s, c0, c1, h in ((1, -.055, .045, .018), (-1, .010, .050, .012)): Q.hoja(lambda U, V, s=s: (c0 + (c1 - c0) * U + .010 * V, s * (alto(c0 + (c1 - c0) * U) * .92 + h * V * (.55 + .45 * np.sin(U * 26) ** 2) * np.sin(PI * (.15 + .8 * U))), .014 + .002 * np.sin(U * 40)), 26, 3, AL, grosor=.0010)
    Q.pon(aro(.0050, .0022, .0014, "lisa", "#f6ead0"), -.103, .006, .0245); Q.pon(bola(.0040, "lisa", "#f4f0e4", .8, 60, sz=.5), -.103, .006, .0252); Q.tira([(-.092, .024, .018), (-.084, .012, .0270), (-.083, -.004, .0290), (-.089, -.020, .020)], [.0007, .0014, .0014, .0007], Piel("piel_pez", tinte="#b8683a"), 5); return p.pon(Q, x, y, z, rz)
def _cola_pez(Q, AL):
    for s in (-1, 1): Q.hoja(lambda U, V, s=s: (.094 + V * .036, s * V * (.008 + .026 * U) * (1 - .10 * np.sin(U * 30)), .014 + .0014 * np.sin(U * 30)), 12, 5, AL, grosor=.0012)


@platillo("pesca_talla", "Pesca del día a la talla", vapor=True)
def pesca_talla(p, e):
    pl, z = tabla(.36, .200, .016, False); p.pon(pl); h = Plato(); h.hoja(lambda U, V: ((U - .5) * .310, (V - .5) * .150 * np.sin(PI * (.06 + .88 * U)) ** .5, .0012 + .0016 * np.abs(np.sin(V * 60)) + .004 * (np.abs(V - .5) * 2) ** 3), 24, 14, Piel("hierba", m=.1, tinte="#a8c888", jugo=.35), uv=lambda u, v: np.stack([v, u], 1), grosor=.0006); p.pon(h, 0, 0, z, 6); zp = z + .002; lomo = lambda x0: (lambda P: np.maximum(np.maximum(-(P[..., 2] - .0125), np.abs(P[..., 1]) - .05), np.maximum(-P[..., 0] - .078, P[..., 0] - x0) if True else 0)); b = {0: None, 1: [lomo(-.030)], 2: [lomo(.022)], 3: [lomo(.080)]}.get(e)
    if e < 4: pez(p, .004, .0, zp, 8, b)
    if e:
        E = Plato(); HU = Piel("crema", m=.04, tinte="#f6ead2", jugo=.3); x1 = {1: -.030, 2: .022, 3: .080, 4: .085}[e]
        E.tira([(-.080, 0, .0140), (x1, 0, .0140)] if e < 4 else [(-.080, 0, .008), (0, .001, .008), (.092, 0, .008)], .0021, HU, 6)
        for i in range(int((x1 + .075) / .0085)):
            for s in (-1, 1): x = -.074 + i * .0085; l = .026 * (1 - .55 * (x + .08) / .17); E.tira([(x, 0, .0140 if e < 4 else .008), (x + .006, s * l * .6, .0146 if e < 4 else .007), (x + .011, s * l, .0135 if e < 4 else .003)], [.0010, .0008, .0004], HU, 4)
        if e == 4:
            cb = lambda P: smax(((P[..., 1] / .030) ** 2 + ((P[..., 2] - .012) / .014) ** 2 + (np.minimum(P[..., 0] + .086, 0) / .040) ** 2) ** .5 * .014 - .014, P[..., 0] + .084, .003); E.solido(cb, ([-.128, -.032, -.002], [-.082, .032, .027]), .0019, Piel("piel_pez", m=.11, tinte="#ffb070", jugo=.5), 420, Piel("blanco_mar", m=.04), det=lambda P: .001 * nubes(P, 110, 2), amp=.0012); E.pon(bola(.0040, "lisa", "#f4f0e4", .8, 60, sz=.5), -.104, .008, .0250); A = Plato(); _cola_pez(A, Piel("piel_pez", tinte="#ffc890")); E.pon(A, -.004, 0, -.006); picado(E, lambda i: trozo("blanco_mar", i % 3, .009, .007, .005, "#fff6ea", .4), 9, .06, .004, 3)
        p.pon(E, .004, 0, zp, 8)
    if e < 4: T = Plato(); curtida(T, 12, .06, .031, 4, sy=.35); cilantro(T, 14, .07, .0315, 5, sy=.35); T.muerde([(lambda a: lambda P: a(P) - .003)(a) for a in b] if b else None); p.pon(T, .004, 0, zp, 8)
    limones(p, [(.140, -.055, 60), (-.140, .062, 200), (.120, -.074, 20)][:(3, 2, 1, 1, 0)[e]], z + .001); salsita(p, .146, .062, z, Piel("salsa_roja", m=.05, jugo=.8), (1, .8, .55, .3, .1)[e], "negra", .024)
    for i in range((3, 2, 1, 1, 0)[e]): p.pon(tortilla(.045, k=i), -.128, -.050, z + .001 + .0034 * i, 50 * i)
    if e == 4: p.pon(rodaja("citrico", .02, .003, medio_=True), .12, -.05, z, 30); migas(p, 10, .10, z + .003, "tortilla", 3)
