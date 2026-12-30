# RLR · Isla La Encantada — Ricardo López Reyero
# DESPENSA: las piezas que se repiten entre platillos (vajilla, papas, limones, hierbas, camarones, salsas, migas…). No se corre: la usan cocina_*.py.
# Cada pieza se amasa una vez (se guarda en memoria) y se repite con `p.pon(pieza, x, y, z, rz, …)`. Medidas en metros, +Z arriba, el comensal en −Y.
import functools
import math
import numpy as np
from masa import (MM, PI, Piel, Plato, bolitas, caja, cruza, disco, elipsoide, en, esfera, funde, infla, largo, medio, menos, mordida, nubes, prisma, rgb, ruido, tubo, une)

_RLR = "Ricardo López Reyero"
guarda = functools.lru_cache(maxsize=None)
def g(k): return np.random.default_rng(k)
def rad(a): return math.radians(a)
def pol(r, a): return r * math.cos(math.radians(a)), r * math.sin(math.radians(a))


def varia(*colores, f=90, k=0, c=1.6):
    """Tinte que cambia de un lado a otro: nada en un plato es de un solo color."""
    t = np.array([rgb(q) for q in colores])
    def h(P, N): x = np.clip(0.5 + nubes(P, f, 3, k) * c * 0.5, 0, 1) * (len(t) - 1); return np.stack([np.interp(x, np.arange(len(t)), t[:, i]) for i in range(3)], -1)
    return h


def moja(a, b, f=120, k=3): return lambda P, N: a + (b - a) * np.clip(0.5 + 1.4 * nubes(P, f, 2, k), 0, 1)            # jugo disparejo: brilla a trechos


# ══ Vajilla ═══════════════════════════════════════════════════════════════════════════════════════════════
LOZAS = {"crema": ("gres", "#f3ebdd"), "negra": ("gres", "#3a3634"), "arena": ("gres", "#d9c6a6"), "mar": ("gres", "#8fb0ae"), "blanca": ("esmalte", "#fbf9f4"), "azul": ("gres", "#5b7c93"), "terracota": ("barro", "#ffffff"), "salvia": ("gres", "#a9b495")}


@guarda
def plato(r=0.14, loza="crema", tipo="coupe", sy=1.0, seg=60):
    """Plato con espesor y pie. tipo: coupe (sin ala), ala (con ala ancha), hondo, talavera. Devuelve (Plato, altura del fondo)."""
    ce, ti = LOZAS.get(loza, LOZAS["crema"]); p = Plato(); pie = r * 0.58; mano = lambda A: 0.004 * np.sin(A * 2 + 1) + 0.003 * np.sin(A * 3 + .4) if ce != "esmalte" else 0 * A
    if tipo == "coupe": f, pf = 0.0075, [(pie - .002, 0), (pie, 0), (pie + .003, .003), (r * .86, .0075), (r - .001, .0175), (r, .0192), (r - .0012, .0202), (r - .0035, .0196), (r * .90, .0125), (r * .80, .0085), (r * .6, .0075), (0, .0075)]
    elif tipo == "ala": f, pf = 0.007, [(pie - .002, 0), (pie, 0), (pie + .002, .003), (r * .70, .009), (r - .002, .0185), (r, .0198), (r - .001, .0208), (r - .003, .0206), (r * .76, .0165), (r * .72, .0145), (r * .67, .0085), (r * .60, .007), (0, .007)]
    else: f, pf = 0.010, [(pie * .7 - .002, 0), (pie * .7, 0), (pie * .7 + .002, .004), (r * .72, .014), (r * .92, .034), (r - .001, .049), (r, .052), (r - .0015, .0535), (r - .0036, .0525), (r * .90, .038), (r * .72, .019), (r * .5, .0115), (0, .010)]
    if loza == "talavera":
        def uv(q): return np.stack([np.abs((q[:, 0] * 10 % 1) * 2 - 1) if False else q[:, 0] * 10 % 1, q[:, 1]], 1)
        n = 8 if tipo == "ala" else len(pf); lis = Piel("esmalte", m=.3, tinte="#f4efdf"); p.torno(pf[:7], lis, seg, sy=sy); a = Piel("talavera"); u = lambda q: np.stack([q[:, 0], q[:, 1]], 1); G = 10; k = seg // G
        for i in range(G): p.hoja(lambda U, V, i=i: ((lambda A, R, Z: (R * np.cos(A), R * np.sin(A) * sy, Z))((i + U) / G * 2 * PI, np.interp(1 - V, np.linspace(0, 1, 5), [r - .003, r * .88, r * .80, r * .74, r * .70]), np.interp(1 - V, np.linspace(0, 1, 5), [.0206, .0187, .0174, .0160, .0120]))), 8, 6, a, doble=False)
        p.torno([(r * .70, .0120), (r * .67, .0085), (r * .60, .007), (0, .007)], lis, seg, sy=sy); return p, .007
    p.torno(pf, Piel(ce, "arriba", m=r * 2.02, tinte=ti), seg, sy=sy, onda=mano, suave=50); return p, f


@guarda
def cuenco(r=0.075, h=0.055, loza="crema", seg=56, ala=0.0):
    """Tazón. Devuelve (Plato, función altura → radio de adentro)."""
    ce, ti = LOZAS.get(loza, LOZAS["crema"]); t = np.linspace(0, 1, 7); fuera = [(r * (.42 + .58 * math.sin(a * PI / 2) ** .8), h * (.10 + .90 * a ** 1.5)) for a in t]; e = .0032; den = [(max(x - e, 0), z + e * (1 - a) * .9) for (x, z), a in zip(fuera, t)]
    pf = [(r * .40, 0), (r * .44, 0), (r * .44, h * .07)] + fuera + [(r - e * .4, h + .0012)] + den[::-1] + [(0, den[0][1])]; p = Plato().torno(pf, Piel(ce, m=.26, tinte=ti), seg, onda=lambda A: .005 * np.sin(A * 2 + 1), suave=55); zs, rs = [z for _, z in den], [x for x, _ in den]; return p, lambda z: float(np.interp(z, zs, rs))


@guarda
def salsero(loza="negra", r=0.026, h=0.02): return cuenco(r, h, loza, 28)


@guarda
def tabla(a=0.34, b=0.20, h=0.016, mango=True):
    f = caja(a, b, h, .006); q = (lambda P: np.maximum(funde(.02, f, en(caja(.10, .045, h, .006), a / 2 + .035))(P), -(np.hypot(P[..., 0] - a / 2 - .062, P[..., 1]) - .009))) if mango else f
    return Plato().solido(q, ([-a / 2, -b / 2, 0], [a / 2 + .09, b / 2, h]), .003, Piel("madera", lambda P, N: np.stack([.5 + (P[:, 0] - .03 + N[:, 0] * (h - P[:, 2])) / (a + .24), .5 + (P[:, 1] + N[:, 1] * (h - P[:, 2])) / (b * 1.24)], 1)), 900, error=.004), h


@guarda
def pizarra(a=0.30, b=0.16): return Plato().solido(caja(a, b, .008, .0015), ([-a / 2, -b / 2, 0], [a / 2, b / 2, .008]), .002, Piel("hierro", m=.34, tinte="#e4e6ec"), 300, det=lambda P: .0007 * nubes(P, 120, 3) * (np.abs(P[..., 0]) > a / 2 - .004), amp=.001, error=.004), .008


@guarda
def sarten(r=0.095, h=0.034):
    """Sartencito de hierro con mango."""
    p = Plato().torno([(0, .0), (r * .80, .0), (r * .84, .002), (r, h), (r + .0012, h + .001), (r - .003, h + .001), (r * .82, .006), (0, .0055)], Piel("hierro", "arriba", m=r * 2.5, tinte="#d8d8dc"), 52, suave=45); m = en(funde(.006, tubo([(0, 0, 0), (.04, 0, .004), (.10, 0, .008)], [.008, .0065, .010]), esfera(.001)), r - .004, 0, h - .008); q = lambda P: np.maximum(m(P), -(np.hypot(P[..., 0] - r - .093, P[..., 1]) - .0045))
    p.solido(q, ([r - .012, -.014, h - .02], [r + .112, .014, h + .012]), .0022, Piel("hierro", m=.09), 260); return p, .0055


@guarda
def cazuela(r=0.08, h=0.045, loza="terracota"):
    p, f = cuenco(r, h, loza); q = Plato().pon(p)
    for s in (-1, 1): q.tira([(s * (r - .003), -.018, h - .008), (s * (r + .012), -.012, h - .006), (s * (r + .014), .012, h - .006), (s * (r - .003), .018, h - .008)], .0052, Piel(LOZAS[loza][0], m=.1, tinte=LOZAS[loza][1]), 8, .7)
    return q, f


@guarda
def vasito(r=0.034, h=0.062):
    """Vasito de peltre blanco con el filo azul, para las papas."""
    return Plato().torno([(0, .002), (r * .78, .002), (r * .80, 0), (r * .84, .001), (r * .995, h * .96), (r, h), (r + .0012, h + .0008), (r, h + .0016), (r - .0014, h), (r * .80, .003), (0, .003)], Piel("esmalte", m=.1, tinte=lambda P, N: np.where((P[:, 2] > h * .965)[:, None], rgb("#2c4a86"), rgb("#fbf6ea")), jugo=.5), 40, suave=40)


@guarda
def cubierto(que="tenedor"):
    """Cubierto de acero cepillado, a lo largo de Y (el mango hacia −Y, 19 cm)."""
    p = Plato(); ac = Piel("acero", uv=lambda P, N: np.stack([np.clip(.5 + P[:, 0] * 14, 0, 1), np.clip(.5 + P[:, 1] * 4, 0, 1)], 1), tinte="#d2d2d4", jugo=.5); L = .19
    def barra(anch, z, y0, y1, n, esp=.0011, k=8):
        def f(U, V): y = y0 + (y1 - y0) * V; a = 2 * PI * U; w = np.interp(V, np.linspace(0, 1, len(anch)), anch); return w * np.cos(a), y, np.interp(V, np.linspace(0, 1, len(z)), z) + esp * np.sin(a) * np.minimum(1, w / .0025)
        p.hoja(f, k, n, ac, doble=False)
    if que == "cuchillo": barra([.001, .0075, .0078, .0062, .0055, .0060], [.0022] * 6, -L / 2, .012, 6); barra([.0050, .0085, .0098, .0098, .0085, .001], [.0022] * 6, .012, .115, 8, .0008)
    else:
        barra([.001, .0085, .0080, .0052, .0032, .0030, .0040], [.0016, .0018, .0030, .0058, .0072, .0060, .0040], -L / 2, .045, 9)
        if que == "cuchara": p.hoja(lambda U, V: ((lambda a, r: (.0205 * r * np.cos(a), .068 + .029 * r * np.sin(a), .0010 + .0046 * r ** 2.2))(2 * PI * U, V)), 18, 5, ac, grosor=.0009)
        else:
            barra([.0040, .0105, .0118, .0116], [.0040, .0022, .0018, .0020], .045, .068, 4)
            for x in (-.0098, -.0033, .0033, .0098): p.tira([(x, .066, .0020), (x, .078, .0024), (x * .97, .092, .0048), (x * .95, .102, .0082)], [.0019, .0018, .0015, .0007], ac, 6, .6)
    return p


def cuchara_en(p, r, h, zb, giro=118, x=0, y=0, s=1.0):
    """Cuchara recargada en un tazón vacío: la pala en el fondo y el mango sobre la orilla."""
    ux, uy = -math.sin(rad(giro)), math.cos(rad(giro)); t = math.atan2(h - .006, r * 1.30); d = r * .16 - .068 * s * math.cos(t); return p.pon(cubierto("cuchara"), x + ux * d, y + uy * d, zb + .0165 + .068 * s * math.sin(t), giro, -math.degrees(t), 0, s)


def cruzados(p, z, x=0.02, y=-0.01, giro=0, que=("tenedor", "cuchillo")):
    """Cubiertos juntos sobre el plato, como se deja cuando ya se acabó."""
    for i, q in enumerate(que): p.pon(cubierto(q), x + i * .022 * math.cos(rad(giro)), y + i * .022 * math.sin(rad(giro)), z + .0008, 38 + giro + i * 4)
    return p


@guarda
def servilleta(c="#efe6d6"): return Plato().hoja(lambda U, V: ((U - .5) * .13, (V - .5) * .13, .0012 + .0045 * np.clip(nubes(np.stack([U * .13, V * .13, U * 0], -1), 38, 3, 4) + .35, 0, 1) + .012 * np.clip(U - .82, 0, 1) * V), 16, 16, Piel("lino", m=.03, tinte=c), doble=False)


@guarda
def papelito(a=.20, b=.16, k=1): return Plato().hoja(lambda U, V: ((U - .5) * a + .006 * np.sin(V * 9 + k), (V - .5) * b + .005 * np.sin(U * 8 + k), .0012 + .0030 * np.clip(nubes(np.stack([U * a, V * b, U * 0 + k], -1), 30, 3, k) + .3, 0, 1) + .010 * (np.abs(U - .5) * 2) ** 8), 22, 18, Piel("papel", m=.06), doble=False)


# ══ Salsas y líquidos ═════════════════════════════════════════════════════════════════════════════════════
def charco(p, contorno, h, piel, z=0.0, x=0, y=0, aros=6, seg=48, sy=1.0, rizo=0.0, k=0, giro=0.0):
    """Salsa servida: lente con el borde redondo y vivo (menisco). contorno = radio, o función ángulo → radio. rizo = lomos de la cuchara."""
    R = contorno if callable(contorno) else (lambda A: contorno); gi = rad(giro)
    def f(U, V):
        A = U * 2 * PI; r = 1 - (1 - V) ** 1.6; ra = R(A) * r; X, Y = ra * np.cos(A), ra * np.sin(A) * sy; q = np.stack([X + x, Y + y, X * 0 + k], -1); alto = h * np.sqrt(np.clip(1 - r ** 5, 0, 1)) * (1 + rizo * nubes(q, 70, 2, k)) + rizo * .0012 * np.sin((X * math.cos(1) + Y) * 420 + 6 * nubes(q, 40, 2, k + 1)) * (1 - r ** 4) * (rizo > .3); return x + X * math.cos(gi) - Y * math.sin(gi), y + X * math.sin(gi) + Y * math.cos(gi), z + alto
    n = len(p.partes); p.hoja(f, seg, aros, piel, doble=False, uv=lambda u, v: ((lambda r, A: np.stack([.5 + r * np.cos(A) * .5, .5 + r * np.sin(A) * .5], 1))(1 - (1 - v) ** 1.6, u * 2 * PI)))
    if seg >= 24 and len(p.partes) > n: q = p.partes[-1]; q["fijo"] = np.arange(len(q["P"])) % (aros + 1) == aros                   # la orilla de la salsa se queda redonda al aligerar
    return p


def orilla(r, k=0, a=0.10, n=3):
    """Contorno disparejo de radio r."""
    q = g(k); w = [(i + 2, q.normal(0, a / (i + 1.5)), q.random() * 6.28) for i in range(n + 2)]; return lambda A: r * (1 + sum(b * np.sin(m * A + c) for m, b, c in w))


def chorreo(p, pts, r, piel):
    """Lo que escurre por una orilla: nace ancho, se adelgaza y termina en gota."""
    c = np.asarray(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; t = np.linspace(0, s[-1], 9); q = np.stack([np.interp(t, s, c[:, i]) for i in range(3)], 1); q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    return p.tira(q, r * np.array([1.15, .95, .78, .66, .60, .66, .86, 1.0, .62]), piel, 8, .8)


def gotas(p, puntos, piel, z=0.0, h=.45):
    for i, (x, y, r) in enumerate(puntos): charco(p, orilla(r, i, .05), r * h, piel, z, x, y, 4, 14)
    return p


def hilo(p, pts, r, piel, m=.03, lados=7, n=None):
    """Salsa en hilo (crema, mostaza, miel): curva suave por los puntos."""
    return p.tira(curva(pts, n or len(pts) * 5), r, piel, lados, .75, m)


def hilo_sobre(p, xy, zf, r, piel, n=None, lados=6, alto=.45):
    """Hilo de crema o salsa que cae sobre lo que haya: la altura la dice zf(x, y)."""
    c = curva([(x, y, 0) for x, y in xy], n or len(xy) * 6); z = np.array([zf(x, y) for x, y, _ in c]); z = np.convolve(np.pad(z, 2, mode="edge"), [.12, .22, .32, .22, .12], "valid"); c[:, 2] = z + r * alto; R = r * (1 + .28 * np.sin(np.arange(len(c)) * 1.3)); R[0] *= .4; R[-1] *= .5; return p.tira(c, R, piel, lados, .72)


def curva(pts, n):
    c = np.asarray(pts, float); t = np.linspace(0, len(c) - 1, n); i = np.clip(t.astype(int), 0, len(c) - 2); f = (t - i)[:, None]; q = lambda j: c[np.clip(j, 0, len(c) - 1)]
    a, b, d, e = q(i - 1), q(i), q(i + 1), q(i + 2); return .5 * ((2 * b) + (d - a) * f + (2 * a - 5 * b + 4 * d - e) * f ** 2 + (3 * b - a - 3 * d + e) * f ** 3)


def embarrada(p, x0, y0, x1, y1, w, piel, z=0.0, k=0, hilos=5):
    """Lo que queda en el plato: pasadas de pan o de tenedor, disparejas y delgadas."""
    q = g(k); d = np.array([x1 - x0, y1 - y0]); L = np.hypot(*d); u = d / L; n = np.array([-u[1], u[0]])
    for i in range(hilos):
        o = (i - (hilos - 1) / 2) * w / hilos + q.normal(0, w * .04); a, b = q.random() * .25, .65 + q.random() * .35; ww = w / hilos * (.35 + .5 * q.random()); c = q.normal(0, .12)
        def f(U, V, o=o, a=a, b=b, ww=ww, c=c): s = a + (b - a) * U; e = np.sin(PI * np.clip(U, .004, .996)) ** .5 * ww * (V - .5) * 2 * (1 + .22 * np.sin(U * 7 + o * 900) + .10 * np.sin(U * 17 + o * 500)); l = o + e + c * L * (U - .5) ** 2; return x0 + d[0] * s + n[0] * l, y0 + d[1] * s + n[1] * l, z + .0002 + .0007 * (1 - (2 * V - 1) ** 2) * np.ones_like(U)
        p.hoja(f, 30, 4, piel, doble=False)
    return p


@guarda
def migaja(celda="tostado", k=0, tinte="#ffffff"):
    return Plato().solido(esfera(.5), ([-.6] * 3, [.6] * 3), .22, Piel(celda, m=4, tinte=tinte), 26, det=lambda P: .16 * nubes(P, 2.2, 2, k), amp=.2, error=.2)


def migas(p, n, r, z, celda="tostado", k=0, tam=(.0012, .0038), tinte="#ffffff", x=0, y=0, sy=1.0):
    q = g(k)
    for i in range(n): a, d, s = q.random() * 360, r * math.sqrt(q.random()), tam[0] + (tam[1] - tam[0]) * q.random() ** 2; dx, dy = pol(d, a); p.pon(migaja(celda, i % 3, tinte), x + dx, y + dy * sy, z + s * .3, q.random() * 360, q.random() * 90, 0, s)
    return p


def sal(p, pts, k=0, tam=(.0005, .0011)):
    q = g(k)
    for x, y, z in pts: s = tam[0] + (tam[1] - tam[0]) * q.random(); p.pon(_sal(), x, y, z, q.random() * 90, q.random() * 40, 0, s)
    return p
@guarda
def _sal(): return Plato().tira([(0, 0, -.5), (0, 0, .5)], [.6, .6], Piel("lisa", m=9, tinte="#ffffff", jugo=.2), 4, punta=True)


# ══ Guarniciones ══════════════════════════════════════════════════════════════════════════════════════════
@guarda
def papa_frita(k=0, l=.066, a=.0085):
    q = g(k); b = q.normal(0, .004); f0 = caja(a * 1.05, a * .95, l, .0016, (0, 0, -l / 2)); f = lambda P: f0(P - np.stack([b * np.cos(P[..., 2] / l * PI) , P[..., 0] * 0, P[..., 0] * 0], -1).astype(np.float32))
    return Plato().solido(f, ([-a, -a, -l / 2], [a, a, l / 2]), .0016, Piel("papa", uv=lambda P, N: np.stack([np.clip(.5 + np.where(np.abs(N[:, 0]) > np.abs(N[:, 1]), P[:, 1], P[:, 0]) / a * .9, 0, 1), np.abs(np.mod(P[:, 2] * 22 + k * .37, 2) - 1)], 1), tinte=lambda P, N: np.where((np.abs(np.abs(P[:, 2]) - l / 2) < .006)[:, None], rgb("#f0c07a"), rgb("#ffffff")), jugo=moja(.0, .5, 200, k)), 90, det=lambda P: .0008 * nubes(P, 260, 2, k), amp=.001, error=.02)


LIMA = "#c6de74"
@guarda
def media_luna(que="limon", r=.022):
    """Gajo de limón: la cáscara curva y las dos caras con pulpa."""
    ti = {"limon": ("#5fa028", LIMA), "amarillo": ("#f7cf24", "#ffe874"), "naranja": ("#f58a1c", "#ffb04a")}[que]; f = cruza(elipsoide(r * 1.14, r, r), medio([0, 0, -1], 0)); c = cruza(f, medio([0, 1, 0], 0.0))
    p = Plato(); p.solido(elipsoide(r * 1.14, r, r), ([-r * 1.2, -r, -r], [r * 1.2, r, r]), .0014, Piel("cascara", m=.03, tinte=ti[0], jugo=.25), 420, dentro=Piel("citrico", uv=lambda P, N: np.stack([.5 + P[:, 0] / r / 2.28, np.where(np.abs(N[:, 1]) > np.abs(N[:, 2]), .5 + P[:, 2] / r / 2, .5 + P[:, 1] / r / 2)], 1), tinte=ti[1], jugo=.55), quita=[lambda P: -P[..., 2], lambda P: P[..., 1]], det=lambda P: .0003 * nubes(P, 900, 1), amp=.0004); return p


@guarda
def rodaja(celda="citrico", r=.022, h=.004, tinte="#ffffff", medio_=False, k=0):
    if celda == "citrico" and tinte == "#ffffff": tinte = LIMA
    """Rebanada redonda (cítrico, jitomate, pepino, kiwi, trufa, betabel)."""
    p = Plato(); q = [lambda P: P[..., 1]] if medio_ else None
    p.solido(disco(r, h, min(h * .3, .0009), onda=lambda A: r * .02 * np.sin(A * 3 + k)), ([-r * 1.05, -r * 1.05, 0], [r * 1.05, r * 1.05, h]), max(h * .28, r / 18), Piel(celda, "arriba", m=r * 2.02, tinte=tinte, jugo=moja(.35, .9, 160, k)), 320 if r > .012 else 90, quita=q); return p


@guarda
def perejil(k=0, s=1.0, n=7):
    """Ramita de hoja menuda: cada hojita es una lámina curva con su nervio."""
    p = Plato(); q = g(k); ho = Piel("hierba", tinte=varia("#ffffff", "#cfe89a", f=200, k=k), jugo=.25); p.tira([(0, 0, 0), (.004, .001, .007), (.007, .003, .016)], [.0009, .0008, .0004], ho, 4)
    for i in range(n):
        a, e, L = i * 137 + q.normal(0, 12), .010 + .0035 * q.random(), .010 + .005 * q.random(); t = i / n; bx, by, bz = .007 * t, .003 * t, .016 * t + .001; up = .15 + .75 * t + q.normal(0, .1)
        def f(U, V, a=a, e=e, L=L, up=up, bx=bx, by=by, bz=bz): w = e * .5 * np.sin(PI * np.clip(V, 0, 1) ** .75) ** .8 * (1 + .28 * np.abs(np.sin(V * PI * 3.3))) * (U - .5) * 2; l = L * V; c, s_ = math.cos(rad(a)), math.sin(rad(a)); h = bz + l * up - 28 * l * l * (1.1 - up) + np.abs(U - .5) * 2 * e * .22; r = l * math.sqrt(max(.1, 1 - up * up * .6)); return bx + r * c - w * s_, by + r * s_ + w * c, h
        p.hoja(f, 4, 6, ho, grosor=.0002)
    if s == 1.0: return p
    return Plato().pon(p, s=s)


@guarda
def hojita(k=0, l=.018, a=.010, celda="hierba", tinte="#ffffff"):
    """Una hoja sola (albahaca, arúgula, cilantro), acostada y con comba."""
    q = g(k); c = 18 + 12 * q.random(); return Plato().hoja(lambda U, V: ((U - .5) * a * np.sin(PI * np.clip(V, 0.001, 1) ** .8) ** .75 * (1 + .10 * np.sin(V * 19 + k)) * 2 * .5, (V - .5) * l, .0015 + c * ((V - .5) * l) ** 2 * (1 if k % 2 else -.5) + np.abs(U - .5) * a * .35 + .0008 * np.sin(V * 9 + U * 5 + k)), 6, 9, Piel(celda, tinte=tinte, jugo=.3), grosor=.0003)


def picado(p, pieza, n, r, z, k=0, x=0, y=0, sy=1.0, s=(.8, 1.2), incl=40, zf=None, tinte=None):
    """Riega n piezas al azar dentro de un círculo. zf(x, y) = altura donde caen."""
    q = g(k)
    for i in range(n): dx, dy = pol(r * math.sqrt(q.random()), q.random() * 360); X, Y = x + dx, y + dy * sy; p.pon(pieza(i) if callable(pieza) else pieza, X, Y, zf(X, Y) if zf else z, q.random() * 360, (q.random() - .5) * 2 * incl, 0, s[0] + (s[1] - s[0]) * q.random(), tinte)
    return p


@guarda
def aro(r=.022, a=.0035, h=.003, celda="cebolla", tinte="#ffffff", arco=1.0, k=0):
    """Aro o media luna de cebolla: la telilla morada por fuera y por dentro."""
    def f(U, V): A = U * 2 * PI * arco; B = V * 2 * PI; rr = r * (1 + .06 * np.sin(2 * A + k)) + a / 2 * np.cos(B); return rr * np.cos(A), rr * np.sin(A) * .9, h / 2 + h / 2 * np.sin(B) + .0012 * np.sin(A * 3 + k)
    return Plato().hoja(f, max(6, int(26 * arco)), 7, Piel(celda, tinte=tinte, jugo=.6), doble=False, uv=lambda u, v: np.stack([np.abs(np.mod(u * 4, 2) - 1), .5 + .5 * np.cos(v * 2 * PI)], 1))


@guarda
def cubito(celda="pulpa", a=.008, k=0, tinte="#ffffff", jugo=.5, m=.02, canto=.0012, b=None, c=None):
    """Cubo irregular cortado a cuchillo (fruta, pescado, aguacate, queso, papa)."""
    q = g(k); e = a * (1 + q.normal(0, .08, 3)); e[1] = b or e[1]; e[2] = c or e[2]; sg = q.normal(0, .10, 2); f = caja(*e, canto, (0, 0, -e[2] / 2))
    return Plato().solido(lambda P: f(np.stack([P[..., 0] + sg[0] * P[..., 2], P[..., 1] + sg[1] * P[..., 0], P[..., 2]], -1)), (-e * .62, e * .62), max(a / 7, .0009), Piel(celda, m=m, tinte=tinte, jugo=jugo, gira=float(q.random() * 360)), 70, det=lambda P: a * .035 * nubes(P, 1.2 / a, 2, k), amp=a * .05, error=.03)


@guarda
def bola(r=.004, celda="lisa", tinte="#c01020", jugo=.6, tris=60, m=.02, sx=1.0, sz=1.0, rug=0.0, k=0):
    """Bolita (chícharo, granada, arándano, aceituna, semilla)."""
    return Plato().solido(elipsoide(r * sx, r, r * sz), ([-r * sx, -r, -r * sz], [r * sx, r, r * sz]), r / 4, Piel(celda, m=m, tinte=tinte, jugo=jugo), tris, det=(lambda P: r * rug * nubes(P, 1.4 / r, 2, k)) if rug else None, amp=r * rug, error=.08)


@guarda
def ajonjoli(): return Plato().torno([(0, -.0009), (.0007, -.0004), (.0010, .0004), (.0006, .0014), (0, .0019)], Piel("semilla", m=.02, tinte="#fff4dc", jugo=.25), 6, sy=.55, suave=89)


@guarda
def hoja_lechuga(k=0, r0=.012, r1=.066, arco=200, rizo=.010, nu=104, nv=6, verde="#ffffff", sube=.006):
    """Hoja rizada en abanico: la orilla mide más que su base y por eso se enchina."""
    q = g(k); fa = q.random(6) * 6.28
    def f(U, V):
        A = math.radians(arco) * (U - .5); w = V ** 1.7; w2 = V ** 4; h = rizo * (w * (.55 * np.sin(A * 7 + fa[0]) + .35 * np.sin(A * 11.3 + fa[1])) + w2 * .72 * np.sin(A * 20 + fa[2] + 1.6 * np.sin(A * 5))); r = r0 + (r1 * (1 + .05 * np.sin(A * 4 + fa[4]) + .035 * np.sin(A * 9 + fa[5])) - r0) * V + rizo * .55 * w2 * np.cos(A * 20 + fa[2] + 1.6 * np.sin(A * 5)); a2 = A + w2 * .045 * np.cos(A * 20 + fa[2] + 1.6 * np.sin(A * 5)); return r * np.cos(a2), r * np.sin(a2), h + sube * V - .010 * w2
    n = max(1, round(arco / 95)); return f, Piel("lechuga", tinte=lambda P, N: rgb(verde) * (1 + .10 * nubes(P, 60, 2, k))[:, None], jugo=moja(.05, .55, 150, k)), nu, nv, (lambda u, v: np.stack([np.abs(np.mod(u * n + .13, 2) - 1) * .96 + .02, v ** .85], 1))


def lechuga(p, k=0, x=0, y=0, z=0, rz=0, quita=None, **o):
    f, piel, nu, nv, uv = hoja_lechuga(k, **o); c, s = math.cos(rad(rz)), math.sin(rad(rz))
    def h(U, V): X, Y, Z = f(U, V); return x + X * c - Y * s, y + X * s + Y * c, z + Z
    return p.hoja(h, nu, nv, piel, uv, grosor=.0005, quita=quita)
