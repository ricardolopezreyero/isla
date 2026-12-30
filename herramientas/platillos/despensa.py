# RLR · Isla La Encantada — Ricardo López Reyero
# DESPENSA, segunda parte: lo que se come (carnes, mar, maíz, panes, huevos, frutas y dulces). No se corre: la usan cocina_*.py.
# Lo que se muerde recibe `quita` (los huecos de masa.mordida); lo que se repite se guarda en memoria y se pone con `p.pon`.
import math
import numpy as np
from masa import *  # noqa: F401,F403
from piezas import *  # noqa: F401,F403
from piezas import g, guarda, pol, rad

_RLR = "Ricardo López Reyero"
smax = lambda a, b, k: np.maximum(a, b) + np.maximum(k - np.abs(a - b), 0) ** 2 / (4 * k)


# ══ Maíz y panes ══════════════════════════════════════════════════════════════════════════════════════════
def taco(p, x, y, z, rz=0, r=.066, abre=.0165, quita=None, azul=False, k=0, tris=620):
    """Tortilla doblada en U, con su grueso, sus manchas del comal y la orilla dispareja. El doblez corre a lo largo de X. Devuelve la altura interior."""
    w = abre
    def perfil(P):
        ay, zz = np.abs(P[..., 1]), P[..., 2]; d1 = np.abs(np.hypot(ay, zz - w) - w); s1 = np.arctan2(ay, w - zz) * w; q = np.array([math.sin(rad(82)), -math.cos(rad(82))]); ini = np.array([w * math.sin(rad(98)), w - w * math.cos(rad(98))]); t = np.array([math.cos(rad(82)), math.sin(rad(82))]); u = (ay - ini[0]) * t[0] + (zz - ini[1]) * t[1]; d2 = np.abs((ay - ini[0]) * q[0] + (zz - ini[1]) * q[1]); rec = u > 0; return np.where(rec, d2, d1), np.where(rec, rad(98) * w + u, s1)
    def f(P): d, s = perfil(P); a = np.arctan2(s * np.sign(P[..., 1] + 1e-9), P[..., 0]); R = r * (1 + .018 * np.sin(5 * a + k) + .012 * np.sin(9 * a)); return smax(d - .0012, (np.hypot(P[..., 0], s) - R) * .9, .001)
    def uv(P, N): d, s = perfil(P); return np.stack([.5 + P[:, 0] / r / 2.06, .5 + s * np.sign(P[:, 1]) / r / 2.06], 1)
    Q = Plato(); Q.solido(f, ([-r * 1.03, -.036, -.002], [r * 1.03, .036, r]), .0015, Piel("tortilla", uv, tinte="#6a74bc" if azul else varia("#ffffff", "#ffe9c4", f=40, k=k)), tris, Piel("tortilla", uv, tinte="#8088c8" if azul else "#fff4da"), quita, det=lambda P: .0005 * nubes(P, 130, 2, k), amp=.0006, error=.012); return p.pon(Q, x, y, z + .0012, rz)


@guarda
def tortilla(r=.066, azul=False, k=0, celda="tortilla", dobla=0.0):
    """Tortilla plana (o tostada, con celda «totopo»), ondulada."""
    def f(U, V): R = V * r * (1 + .02 * np.sin(U * 31 + k)); A = U * 2 * PI; X, Y = R * np.cos(A), R * np.sin(A); return X, Y, .0012 + .0016 * nubes(np.stack([X, Y, X * 0 + k], -1), 26, 2, k) * V + dobla * (X / r) ** 2 + .0012 * V
    return Plato().hoja(f, 40, 8, Piel(celda, tinte="#6a74bc" if azul else "#ffffff"), uv=lambda u, v: np.stack([.5 + v * .485 * np.cos(u * 2 * PI), .5 + v * .485 * np.sin(u * 2 * PI)], 1), grosor=.0018)


@guarda
def totopo(k=0, a=.034, tinte="#ffffff"):
    """Triángulo de tortilla frita: combado y con ampollas."""
    q = g(k); c1, c2 = q.normal(0, 7, 2)
    def f(U, V): x = (U - .5) * V * a * 1.12; y = (V - .62) * a; return x, y, .001 + (c1 + 6) * x * x * .9 + c2 * y * y * .9 + .0014 * nubes(np.stack([x, y, x * 0 + k], -1), 120, 2, k)
    return Plato().hoja(f, 7, 7, Piel("totopo", tinte=tinte), uv=lambda u, v: np.stack([.5 + (u - .5) * v * .96, .02 + v * .96], 1), grosor=.0014)


def rebanada_pan(p, x, y, z, rz=0, rx=0, ry=0, a=.10, b=.062, h=.014, quita=None, k=0, celda="tostado", tris=520):
    """Rebanada de masa madre, tostada: corteza café, miga con marcas del grill."""
    f = lambda P: smax(np.hypot(P[..., 0] / (a / 2), P[..., 1] / (b / 2)) * .0 + (np.abs(P[..., 0] / (a / 2)) ** 2.6 + np.abs(P[..., 1] / (b / 2)) ** 2.6) ** (1 / 2.6) * b / 2 - b / 2 + .0012 * nubes(P, 60, 2, k), np.abs(P[..., 2] - h / 2) - h / 2, .003)
    def ti(P, N): c = np.abs(N[:, 2]) < .55; r = np.abs(np.mod((P[:, 0] * .8 + P[:, 1] * .6) / .017, 1) - .5) < .13; return np.where(c[:, None], rgb("#b8773c"), np.where((r & (N[:, 2] > .5))[:, None], rgb("#a5642e"), rgb("#ffffff")))
    Q = Plato().solido(f, ([-a / 2, -b / 2, 0], [a / 2, b / 2, h]), .0017, Piel(celda, lambda P, N: .5 + (P[:, :2] + N[:, :2] * (h - P[:, 2:]) * .8) / (a * 1.22), tinte=ti), tris, Piel("miga", m=.045), quita, det=lambda P: .0010 * nubes(P, 300, 2, k), amp=.0012, error=.012); return p.pon(Q, x, y, z, rz, rx, ry)


def panecillo(p, x, y, z, rz=0, a=.045, b=.034, h=.034, quita=None, k=0, tipo="brioche", tris=620):
    """Bolillo o bollito, con su greña."""
    e = elipsoide(a, b, h * .62, (0, 0, h * .42)); f = lambda P: smax(e(P), -P[..., 2], .006); greña = (lambda P: .0014 * nubes(P, 60, 2, k)) if tipo == "brioche" else (lambda P: .0014 * nubes(P, 60, 2, k) - .005 * np.clip(1 - np.abs(P[..., 1] + .10 * P[..., 0]) / .005, 0, 1) * (P[..., 2] > h * .5) * np.clip(1 - np.abs(P[..., 0]) / a * 1.2, 0, 1))
    def uv(P, N): an = np.arctan2(P[:, 1], P[:, 0]); r = np.sqrt(np.clip(1 - P[:, 2] / h, 0, 1)) * .97; return np.stack([.5 + .5 * r * np.cos(an), .5 + .5 * r * np.sin(an)], 1)
    Q = Plato().solido(f, ([-a, -b, 0], [a, b, h * 1.05]), .0017, Piel("bollo", uv, jugo=.55) if tipo == "brioche" else Piel("tostado", m=.06, jugo=.05), tris, Piel("miga", m=.045), quita, det=greña, amp=.0055, error=.01); return p.pon(Q, x, y, z, rz)


# ══ Carnes ════════════════════════════════════════════════════════════════════════════════════════════════
def corte(p, contorno, h, tajos, z=0, x=0, y=0, rz=0, abre=.004, k=0, tris=420, cocida=1.0, jugo=.75, desde=0):
    """Corte de carne ya rebanado: contorno visto de arriba, tajos = lista de x donde se cortó; quedan las rebanadas separadas y ladeadas, con el centro rosado."""
    c = np.asarray(contorno, float); pr = prisma(c, h, .006); x0, x1 = c[:, 0].min(), c[:, 0].max(); y0, y1 = c[:, 1].min(), c[:, 1].max(); L = [x0 - .01] + list(tajos) + [x1 + .01]; Q = Plato()
    fuera = Piel("asado", lambda P, N: np.where((np.abs(N[:, 2]) > .5)[:, None], np.stack([.5 + P[:, 0] / .19, .5 + P[:, 1] / .19], 1), np.stack([np.mod(np.abs(P[:, 0] + P[:, 1]) * 6, 1) * .6 + .2, .30 + P[:, 2] / .19], 1)), tinte="#fff0e0", jugo=moja(.25, .95, 80, k)); den = Piel("res", lambda P, N: np.stack([np.clip((P[:, 1] - y0) / (y1 - y0) * .9 + .05, 0, 1), np.clip(P[:, 2] / h, 0, 1)], 1), tinte="#ffffff", jugo=moja(.45, 1, 150, k + 1))
    for i in range(desde, len(L) - 1):
        a, b = L[i], L[i + 1]; q = g(k * 31 + i); R = Plato().solido(pr, ([max(a, x0) - .002, y0, 0], [min(b, x1) + .002, y1, h]), .0016, fuera, tris if 0 < i < len(L) - 2 else tris + 160, den, [medio([-1, 0, -.10], -a), medio([1, 0, .10], b)], det=lambda P: .0012 * nubes(P, 120, 3, k), amp=.0016, error=.012)
        Q.pon(R, i * abre, q.normal(0, .0012), 0, q.normal(0, 1.5))
    return p.pon(Q, x, y, z, rz)


def ribeye(a=.085, b=.056): t = np.linspace(0, 2 * PI, 40, endpoint=False); return np.stack([a * np.cos(t) * (1 + .10 * np.sin(t * 2) + .05 * np.cos(t * 3)), b * np.sin(t) * (1 + .14 * np.cos(t + .6) - .06 * np.sin(t * 3))], 1)


@guarda
def trozo(celda="adobada", k=0, a=.012, b=.009, c=.006, tinte="#ffffff", jugo=.5, tris=80, m=.035):
    """Trocito de carne o pescado, irregular."""
    q = g(k); f = elipsoide(a / 2, b / 2, c / 2); return Plato().solido(lambda P: f(P) * .8 + .2 * (np.abs(P[..., 0]) / a + np.abs(P[..., 1]) / b - .5) * b, ([-a * .7, -b * .7, -c * .7], [a * .7, b * .7, c * .7]), min(a, b, c) / 5, Piel(celda, m=m, tinte=tinte, jugo=moja(jugo * .5, min(1, jugo * 1.5), 200, k), gira=float(q.random() * 90)), tris, det=lambda P: c * .16 * nubes(P, 1.1 / c, 3, k), amp=c * .2, error=.03)


@guarda
def deshebrada(k=0, l=.026, celda="hebra", tinte="#ffffff", n=5, r=.0016, jugo=.35):
    """Mechón de carne deshebrada."""
    q = g(k); p = Plato()
    for i in range(n): a = q.normal(0, .35); c = np.array([[(t - .5) * l * math.cos(a) + q.normal(0, .0008), q.normal(0, .003) + (t - .5) * l * math.sin(a), .0018 + .0035 * q.random() + .003 * math.sin(t * PI)] for t in np.linspace(0, 1, 5)]); p.tira(curva(c, 7), r * np.array([.4, .9, 1.1, 1.1, 1, .8, .3]) * (.8 + .5 * q.random()), Piel(celda, tinte=tinte, jugo=jugo), 5, .6, .05)
    return p


@guarda
def hueso(l=.10, r=.006): t = np.linspace(-.5, .5, 9); return Plato().tira(np.stack([t * l, .10 * l * (t * 2) ** 2 * .3, r + t * 0], 1), r * np.array([1.25, 1.15, .95, .9, .9, .9, .95, 1.2, 1.3]), Piel("crema", m=.05, tinte="#ecd6b4", jugo=.35), 9, .7, .05)


@guarda
def tocino(k=0, l=.10, w=.012):
    q = g(k); f1, f2 = q.random(2) * 6; return Plato().hoja(lambda U, V: ((U - .5) * l, (V - .5) * w * (1 + .12 * np.sin(U * 13 + f1)), .0045 + .0042 * np.sin(U * 17 + f2 + (V - .5) * .8)), 26, 3, Piel("tocino", tinte="#ffe8da", jugo=.75), uv=lambda u, v: np.stack([u, v], 1), grosor=.0018)


@guarda
def loncha(k=0, celda="jamon", a=.05, b=.03, tinte="#ffffff", jugo=.45):
    """Lonja delgada y ondulada: jamón, salmón ahumado, carpaccio."""
    q = g(k); f1, f2 = q.random(2) * 6; return Plato().hoja(lambda U, V: ((U - .5) * a, (V - .5) * b * (1 + .15 * np.sin(U * 6 + f1)), b * (.10 + .14 * np.clip(np.sin(U * 9 + f2 + V * 2) + .4 * np.sin(V * 7 + f1), -.6, 2))), 14, 6, Piel(celda, tinte=tinte, jugo=jugo), grosor=.0007)


# ══ Mar ═══════════════════════════════════════════════════════════════════════════════════════════════════
@guarda
def camaron(k=0, s=1.0, cola=True, arco=235, tinte="#ffffff", jugo=.65):
    """Camarón pelado en su punto: cuerpo en C con anillos, cola roja abierta. Acostado; unos 45 mm."""
    p = Plato(); R = .0135; n = 22; t = np.linspace(0, 1, n); A = np.radians(-20 + arco * t); Rr = R * (1 - .15 * t); c = np.stack([Rr * np.cos(A), Rr * np.sin(A), .0075 - .003 * t], 1); r = np.interp(t, [0, .08, .3, .7, .92, 1], [.0052, .0078, .0080, .0058, .0034, .0024]) * (1 + .05 * np.sin(t * 2 * PI * 6.5))
    p.tira(c, r, Piel("camaron", tinte=tinte, jugo=jugo), 11, .92, uv=lambda s_, a: np.stack([np.mod(a + .22, 1), s_], 1))
    if cola:
        e, d = c[-1], c[-1] - c[-3]; an = math.degrees(math.atan2(d[1], d[0]))
        for da, L in ((-26, .011), (0, .013), (26, .011)): a = rad(an + da); p.hoja(lambda U, V, a=a, L=L: (e[0] + V * L * math.cos(a) - (U - .5) * .0062 * np.sin(PI * (.12 + .8 * V)) * math.sin(a), e[1] + V * L * math.sin(a) + (U - .5) * .0062 * np.sin(PI * (.12 + .8 * V)) * math.cos(a), e[2] + .0018 * V + .0012 * (1 - (2 * U - 1) ** 2)), 3, 4, Piel("langosta", tinte="#ff9a7a", jugo=.6), grosor=.0005)
    return Plato().pon(p, s=s) if s != 1 else p


@guarda
def mejillon(k=0):
    """Mejillón abierto: concha negra azulada y la carne naranja adentro."""
    p = Plato()
    def valva(U, V, s=1): A = U * 2 * PI; r = V; X = .021 * r * np.cos(A) * (1 - .22 * np.cos(A)); Y = .0115 * r * np.sin(A) * (1 - .25 * np.cos(A)); return X, Y, .0090 * (r ** 2 - .0) * s
    p.hoja(valva, 22, 5, Piel("concha", tinte="#cfd6ff", jugo=.7), grosor=.0012, uv=lambda u, v: np.stack([.5 + .48 * v * np.cos(u * 2 * PI), .5 + .48 * v * np.sin(u * 2 * PI)], 1)); T = Plato().pon(p); q = Plato().pon(p, 0, 0, 0); q2 = Plato().pon(q, -.002, .010, .016, 0, 118)
    m = Plato().solido(funde(.004, elipsoide(.012, .0065, .0045), elipsoide(.006, .004, .003, (.007, .002, .001))), ([-.014, -.008, -.006], [.016, .008, .006]), .0011, Piel("lisa", tinte=varia("#f0962e", "#f6b25a", "#c8641e", f=220, k=k), jugo=.9), 150, det=lambda P: .0008 * nubes(P, 420, 2, k), amp=.001, error=.03); return T.pon(q2).pon(m, .001, 0, .0055)


@guarda
def tentaculo(k=0, l=.11, r0=.0105, gira=1.0, tajada=False):
    """Tentáculo de pulpo a las brasas, enroscado en la punta y con sus ventosas."""
    p = Plato(); t = np.linspace(0, 1, 30); an = 2.2 * PI * t ** 2.6 * gira + .5 * np.sin(t * 5 + k); d = np.stack([np.cos(an), np.sin(an)], 1) * l / 29; c = np.concatenate([[[0, 0]], np.cumsum(d, 0)[:-1]]); r = r0 * (1 - t) ** .75 + .0012; pts = np.column_stack([c, r * .95 + .002 * np.sin(t * 6)]); nm = np.stack([-np.sin(an), np.cos(an)], 1)
    p.solido(tubo(pts, r), (pts.min(0) - r0, pts.max(0) + r0), .0017, Piel("pulpo", m=.05, tinte=varia("#fff0ea", "#ffd0c4", f=60, k=k), jugo=moja(.3, .95, 110, k)), 900, det=lambda P: .0008 * nubes(P, 200, 2, k), amp=.001, error=.01)
    v = Plato().torno([(0, .0004), (.0016, .0002), (.0026, .0012), (.0030, .0004), (.0026, -.0014)], Piel("lisa", m=.02, tinte="#e9b7ac", jugo=.7), 9, suave=80)
    for i in range(3, 28):
        for s in (-1, 1):
            if r[i] < .0022: continue
            e = r[i] / r0; q = pts[i] + np.array([nm[i, 0], nm[i, 1], 0]) * r[i] * -.80 * (1 if gira > 0 else -1) + np.array([0, 0, s * r[i] * .42]); p.pon(v, *q, math.degrees(an[i]), 90 if gira > 0 else -90, 0, .55 + .75 * e)
    return p


def filete(p, x, y, z, rz=0, a=.115, b=.050, h=.022, quita=None, k=0, celda="piel_pez", tinte="#ffffff", dtinte="#ffffff", dcelda="blanco_mar", tris=900, jugo=.5):
    """Filete de pescado sellado: costra dorada y lascas blancas por dentro."""
    e = lambda P: smax((np.abs(P[..., 0] / (a / 2)) ** 2.8 + np.abs(P[..., 1] / (b / 2) * (1 + .5 * P[..., 0] / a)) ** 2.4) ** .4 * b / 2 - b / 2, np.abs(P[..., 2] - h / 2) - h / 2 * (1 - .35 * (P[..., 0] / a + .5) ** 2), .007)
    Q = Plato().solido(e, ([-a / 2, -b * .72, 0], [a / 2, b * .72, h]), .0017, Piel(celda, m=.075, tinte=tinte, jugo=moja(jugo * .4, min(1, jugo * 1.5), 90, k)), tris, Piel(dcelda, m=.040, tinte=dtinte, jugo=.5, gira=80), quita, det=lambda P: .0011 * nubes(P, 130, 3, k), amp=.0014, error=.01, det_corte=lambda P: .0018 * np.abs(np.sin(P[..., 0] * 480 + 3 * nubes(P, 60, 2)))); return p.pon(Q, x, y, z, rz)


# ══ Huevos, verduras, granos ══════════════════════════════════════════════════════════════════════════════
def huevo(p, x, y, z, k=0, r=.042, yema=1.0, zf=None):
    """Huevo estrellado: clara con encaje dorado y la yema redonda y brillosa. yema 0 = ya se rompió y escurrió."""
    R = orilla(r, k + 5, .10); ye = Piel("lisa", tinte="#ff9d0e", jugo=.95)
    def f(U, V): A = U * 2 * PI; rr = R(A) * V; X, Y = x + rr * np.cos(A), y + rr * np.sin(A); return X, Y, z + (zf(X, Y) if zf else 0) + .0050 * np.sqrt(np.clip(1 - V ** 4, 0, 1)) * (1 + .3 * nubes(np.stack([X, Y, X * 0 + k], -1), 110, 2, k)) + .0024 * np.exp(-(V / .5) ** 2)
    p.hoja(f, 44, 9, Piel("clara", tinte="#fffdf6", jugo=.45), doble=False, uv=lambda u, v: np.stack([.5 + .5 * v * np.cos(u * 2 * PI), .5 + .5 * v * np.sin(u * 2 * PI)], 1)); h = zf(x, y) if zf else 0
    if yema > 0: p.solido(elipsoide(.0165, .0165, .0105, (x, y, z + h + .0060)), ([x - .017, y - .017, z + h - .004], [x + .017, y + .017, z + h + .017]), .0014, ye, 260)
    else: charco(p, orilla(.017, k, .3), .0020, ye, z + h + .0062, x, y, 5, 30); embarrada(p, x, y, x + .03, y - .022, .012, ye, z + h + .0042, k, 3)
    return p


@guarda
def laja_aguacate(r=.026, h=.0036):
    """Tajada de aguacate: media luna de mantequilla con la orilla verde."""
    f = lambda P: smax(np.maximum(np.hypot(P[..., 0] / 1.28, P[..., 1]) - r, -(np.hypot(P[..., 0] / 1.1, P[..., 1] + .006) - r * .50)), np.abs(P[..., 2] - h / 2) - h / 2, .0010); g_ = lambda P: np.maximum(f(P), -(P[..., 1] + .004))
    return Plato().solido(g_, ([-r * 1.3, -.006, 0], [r * 1.3, r * 1.02, h]), .0012, Piel("aguacate", lambda P, N: np.stack([np.mod(P[:, 0] * 18 + .5, 1), np.clip(1 - (r - np.hypot(P[:, 0] / 1.28, P[:, 1])) / (r * .52), 0, 1) * np.where(np.abs(N[:, 2]) < .4, 1.0, .97)], 1), jugo=.45), 150, error=.012)


def aguacate(p, x, y, z, rz=0, n=7, paso=.0062, incl=58, s=1.0):
    """Abanico de aguacate."""
    Q = Plato()
    for i in range(n): u = i - (n - 1) / 2; Q.pon(laja_aguacate(), .0006 * u * u, u * paso, .0020, 4 * u, incl * -.38)
    return p.pon(Q, x, y, z, rz, s=s)


@guarda
def esparrago(k=0, l=.12, r=.0042):
    """Espárrago asado, con su punta apretada y manchas de la parrilla."""
    q = g(k); t = np.linspace(0, 1, 12); c = np.stack([(t - .5) * l, .004 * np.sin(t * 3 + k), r + t * 0], 1); p = Plato().tira(c, r * np.interp(t, [0, .1, .72, .80, .9, 1], [.85, 1, .9, 1.12, 1.0, .15]), Piel("nopal", tinte=varia("#ffffff", "#d8f0a0", "#9cba60", f=60, k=k), jugo=.55), 9, .95, .05)
    for i in range(12): a, u = i * 137.5, i / 12; p.pon(_brote(), (.24 + .26 * u) * l, r * .82 * (1 - .75 * u) * math.cos(rad(a)) + .004 * math.sin((.74 + .26 * u) * 3 + k), r + r * .82 * (1 - .75 * u) * math.sin(rad(a)), 0, a, 0, 1 - .4 * u)
    return p
@guarda
def _brote(): return Plato().hoja(lambda U, V: ((V - .3) * .012, (U - .5) * .0040 * np.sin(PI * (.1 + .85 * V)), .0008 * (1 - (2 * U - 1) ** 2)), 2, 3, Piel("hierba", tinte="#c8d890"), doble=False)


def monte(p, x, y, z, r, h, piel, quita=None, k=0, sy=1.0, tris=900, rug=.0012, f_=300, paso=.0016, plano=.0, dentro=None, granos_=0.0, rz=0):
    """Montoncito servido (arroz, puré, guacamole, frijoles): domo disparejo que se puede cucharear."""
    e = elipsoide(r, r * sy, h) if not plano else (lambda P: smax((np.hypot(P[..., 0] / r, P[..., 1] / (r * sy)) - 1) * r * min(1, sy), P[..., 2] - h, plano)); f = lambda P: smax(e(P), -P[..., 2], .002); det = (lambda P: rug * nubes(P, f_, 3, k) + (granos_ * (.6 - bolitas(P, 190, k)) if granos_ else 0))
    Q = Plato().solido(f, ([-r, -r * sy, 0], [r, r * sy, h]), paso, piel, tris, dentro or piel, quita, det=det, amp=rug + granos_ * .6, error=.012, det_corte=(lambda P: rug * nubes(P, f_, 2, k + 1))); return p.pon(Q, x, y, z, rz)


def cucharada(x, y, z, r=.018): return lambda P: np.hypot(np.hypot(P[..., 0] - x, (P[..., 1] - y) * .9), (P[..., 2] - z) * 1.1) - r + (ruido(P, 220) - .5) * .003


def nido(p, x, y, z, n, r, h, piel, grueso=.0013, k=0, aplana=1.0, lados=5, orden=1.0, vueltas=1.6, m=.03):
    """Pasta o fideos: hebras largas que se cruzan. orden 1 = nido enrollado, 0 = ya revuelto."""
    q = g(k)
    for i in range(n):
        u = i / max(1, n - 1); a0 = q.random() * 6.28; R = r * (.25 + .75 * math.sqrt(q.random())) * (1 - .45 * u * orden); T = np.linspace(0, 1, 26); A = a0 + T * 2 * PI * vueltas * (.6 + .6 * q.random()) * (1 if q.random() < .5 + .5 * orden else -1); rr = R * (1 + .22 * np.sin(T * 9 + a0) + (1 - orden) * .35 * np.sin(T * 6 + i)); X, Y = rr * np.cos(A), rr * np.sin(A); base = h * math.sqrt(u) * (.35 + .65 * orden); Z = np.clip(base * np.clip(1.15 - (np.hypot(X, Y) / r) ** 2 * .9, .05, 1.2) + .0024 * np.sin(T * 17 + a0) + .002, grueso * .8, None); p.tira(np.stack([x + X, y + Y, z + Z], 1), grueso, piel, lados, aplana, m, torcido=3 if aplana < 1 else 0)
    return p


@guarda
def fresa(k=0, media=False, s=1.0):
    """Fresa con su corona (o partida a la mitad)."""
    f = lambda P: smax(largo(P / np.array([.0115, .0115, .0150], F) * np.stack([1 + .28 * P[..., 2] / .015 * -1, 1 + .28 * P[..., 2] / .015 * -1, np.ones(P.shape[:-1])], -1).astype(F)) * .0115 - .0115, P[..., 2] - .0125, .002)
    fu = Piel("fresa", lambda P, N: np.stack([np.mod(np.arctan2(P[:, 1], P[:, 0]) / PI, 1), np.clip(.5 - P[:, 2] / .032, 0, 1)], 1), jugo=.65); de = Piel("pulpa", m=.03, tinte=lambda P, N: np.stack([np.full(len(P), 1.0), np.clip(1.0 - np.hypot(P[:, 0], P[:, 1]) / .0085, .22, .95), np.clip(.95 - np.hypot(P[:, 0], P[:, 1]) / .0085, .16, .85)], 1), jugo=.6)
    p = Plato().solido(f, ([-.014, -.014, -.017], [.014, .014, .014]), .0014, fu, 300, de, [lambda P: P[..., 1] * -1] if media else None, error=.015)
    for i in range(0 if media else 6): a = rad(i * 60 + 9 * k); p.hoja(lambda U, V, a=a: (V * .009 * math.cos(a) - (U - .5) * .004 * np.sin(PI * (.2 + .78 * V)) * math.sin(a), V * .009 * math.sin(a) + (U - .5) * .004 * np.sin(PI * (.2 + .78 * V)) * math.cos(a), .0128 + .0035 * V * V), 2, 3, Piel("hierba", jugo=.2), grosor=.0002)
    return Plato().pon(p, s=s) if s != 1 else p


@guarda
def arandano(k=0): return Plato().pon(bola(.0058, "mora", "#a8b4e8", .15, 90, .02, k=k)).pon(aro(.0021, .0011, .0008, "mora", "#7080b0"), 0, 0, .0052)


@guarda
def frambuesa(k=0):
    p = Plato()
    for i in range(24): u = (i + .5) / 24; ph = math.acos(1 - 1.7 * u); a = i * 2.39996; p.pon(bola(.0025, "pulpa", "#dc1c3c", .7, 26), .0062 * math.sin(ph) * math.cos(a), .0062 * math.sin(ph) * math.sin(a), .0060 + .0068 * math.cos(ph))
    return p


def sandia(p, x, y, z, rz=0, r=.060, h=.013, quita=None, k=0):
    """Rebanada triangular de sandía: pulpa roja con semillas, blanco y cáscara."""
    c = [(0, 0)] + [(r * math.sin(a), r * math.cos(a)) for a in np.linspace(-.48, .48, 9)]; f = prisma(c, h, .0018)
    def ti(P, N): d = np.hypot(P[:, 0], P[:, 1]) / r; return np.stack([np.interp(d, [0, .78, .86, .93, .945, 1], [1, .98, .96, .92, .22, .14]), np.interp(d, [0, .78, .86, .93, .945, 1], [.26, .30, .82, .95, .50, .36]), np.interp(d, [0, .78, .86, .93, .945, 1], [.22, .28, .68, .78, .20, .12])], 1)
    Q = Plato().solido(f, ([-r * .5, 0, 0], [r * .5, r, h]), .0015, Piel("pulpa", m=.04, tinte=ti, jugo=.7), 420, Piel("pulpa", m=.03, tinte=ti, jugo=.9), quita, det=lambda P: .0004 * nubes(P, 260, 2, k), amp=.0005, error=.01); q = g(k)
    for i in range(9): d, a = r * (.30 + .42 * q.random()), (q.random() - .5) * .75; Q.pon(bola(.0016, "lisa", "#1c0f0a", .6, 30, sx=1.5, sz=.55), d * math.sin(a), d * math.cos(a), h - .0002, q.random() * 180)
    if quita: Q.muerde(quita)
    return p.pon(Q, x, y, z, rz)


def limones(p, pts, z, que="limon"):
    for i, (x, y, a) in enumerate(pts): p.pon(media_luna(que), x, y, z + .013, a, -38 - 6 * (i % 2))
    return p


@guarda
def tallito(k=0, l=.03, r=.0009, tinte="#ffffff"): q = g(k); t = np.linspace(0, 1, 6); return Plato().tira(np.stack([(t - .5) * l, .004 * np.sin(t * 4 + k), .0012 + .003 * np.sin(t * PI) * q.random()], 1), r, Piel("hierba", tinte=tinte, jugo=.3), 5)


@guarda
def anillito(tinte="#ffffff"): return Plato().pon(aro(.0021, .0008, .0016, "lisa", "#86b83e"))                                                  # cebollín picado


def microhojas(p, x, y, z, n, r, k=0, zf=None, s=(.7, 1.1)):
    """Copete de brotes y hojitas: volumen y frescura."""
    q = g(k + 77)
    for i in range(n): dx, dy = pol(r * math.sqrt(q.random()), q.random() * 360); p.pon(perejil(i % 4), x + dx, y + dy, (zf(x + dx, y + dy) if zf else z) + .0005, q.random() * 360, q.normal(0, 22), q.normal(0, 22), s[0] + (s[1] - s[0]) * q.random())
    return p


@guarda
def flor(c="#e8559a"):
    """Flor comestible."""
    p = Plato()
    for i in range(5): a = rad(72 * i); p.hoja(lambda U, V, a=a: (V * .0095 * math.cos(a) - (U - .5) * .0085 * np.sin(PI * (.08 + .72 * V)) * math.sin(a), V * .0095 * math.sin(a) + (U - .5) * .0085 * np.sin(PI * (.08 + .72 * V)) * math.cos(a), .001 + .0032 * V ** 1.5), 4, 4, Piel("lisa", tinte=lambda P, N: rgb(c) * (.72 + .28 * np.clip(np.hypot(P[:, 0], P[:, 1]) / .008, 0, 1))[:, None], jugo=.05), grosor=.0002)
    return p.pon(bola(.0016, "lisa", "#f4c430", .1, 40), 0, 0, .0018)


def tuetano(p, x, y, z, rz=0, l=.115, lleno=1.0):
    """Hueso partido a lo largo, con su tuétano dorado y tembloroso."""
    ej = [(-l / 2, 0, .0175), (0, .003, .0165), (l / 2, 0, .0175)]; o = tubo(ej, [.0180, .0162, .0185]); i = tubo([(-l, 0, .0185), (0, .003, .0175), (l, 0, .0185)], [.0112, .0100, .0115]); f = lambda P: smax(smax(o(P), P[..., 2] - .0215, .003), np.abs(P[..., 0]) - l / 2, .002)
    Q = Plato().solido(f, ([-l / 2, -.02, -.002], [l / 2, .024, .0225]), .0018, Piel("crema", m=.06, tinte=varia("#efdcbc", "#d9b98c", f=70), jugo=.35), 700, Piel("crema", m=.05, tinte="#f3e4c8", jugo=.4), [i], det=lambda P: .0007 * nubes(P, 90, 2), amp=.0009, error=.01)
    if lleno > .1: m = lambda P: smax(smax(infla(i, .0006)(P), P[..., 2] - .0225 - .0018 * nubes(P, 90, 2, 4), .003), np.abs(P[..., 0] + l * (1 - lleno) / 2) - l * lleno / 2 + .004, .003); Q.solido(m, ([-l / 2, -.013, .004], [l / 2, .016, .026]), .0016, Piel("lisa", m=.05, tinte=varia("#f8e2b0", "#eab870", "#b8702c", "#7a3c14", f=80, k=3, c=1.3), jugo=.95), 460, det=lambda P: .0010 * nubes(P, 170, 2, 2), amp=.0012, error=.012)
    return p.pon(Q, x, y, z, rz)


@guarda
def grano(k=0, tinte="#fffaf0", l=.0036, r=.00105): return Plato().solido(elipsoide(l, r, r * .9), ([-l, -r, -r], [l, r, r]), .0011, Piel("lisa", m=.05, tinte=tinte, jugo=.35), 16, error=.2)


def arroz(p, x, y, z, r, h, tinte="#fffaf0", quita=None, k=0, sy=1.0, n=70, jugo=.15, tris=700, **o):
    """Montoncito de arroz: el bulto y, encima, granos sueltos de verdad."""
    monte(p, x, y, z, r, h, Piel("arroz", m=.040, tinte=tinte, jugo=jugo), quita, k, sy, tris, .0010, 420, **o); q = g(k + 3); G = Plato()
    for i in range(n):
        dx, dy = pol(r * .94 * math.sqrt(q.random()), q.random() * 360); u = math.hypot(dx, dy) / r; zz = h * math.sqrt(max(0, 1 - u * u)) if not o.get("plano") else h * (1 - max(0, u - .85) * 3)
        G.pon(grano(0, tinte), x + dx, y + dy * sy, z + zz + .0006, q.random() * 360, q.normal(0, 22), q.normal(0, 22), .85 + .3 * q.random())
    return p.pon(G.muerde(quita))
