# RLR · Isla La Encantada — Ricardo López Reyero
# Familia HABITACIÓN, sección cama: ropa de cama king (colchón de 2.00 × 2.00) y lo que el equipo deja sobre ella.
# Los edredones y sábanas tienen el origen al centro de su tapa, con la cabecera en −Y; almohadas y cojines nacen
# parados (ancho en X, alto en Z) para recargarse con `rx`.
import math

import numpy as np

from familias.habitacion import HUESO, cara, frasco
from lib import PI, color, curva, mezcla, objeto
from telas import almohada, anillo, bordado, borla, flecos, grava, losa, pespunte, petalo

_RLR = "Ricardo López Reyero"


def _pliegues(k, w, h, n=26, lado=0.0, alto=(0.004, 0.011)):
    """Campo de arrugas de tela pesada sobre una hoja de w × h m: crestas curvas que nacen en las orillas y mueren hacia
    adentro, más unas cuantas cruzadas donde alguien alisó con la mano. Devuelve f(u, v) → metros, para arreglos."""
    g = np.random.default_rng(100 + k)
    L = []
    for q in range(n):
        orilla = q % 3
        if orilla == 0:                                            # de los costados hacia el centro
            x, y, a = g.choice([-1, 1]) * w / 2 * g.uniform(0.80, 1.0), g.uniform(-h / 2, h / 2), g.uniform(-0.45, 0.45)
        elif orilla == 1:                                          # de los pies hacia arriba
            x, y, a = g.uniform(-w / 2, w / 2), h / 2 * g.uniform(0.7, 1.0), PI / 2 + g.uniform(-0.5, 0.5)
        else:
            x, y, a = g.uniform(-w / 2, w / 2) * 0.85, g.uniform(-h / 2, h / 2), g.uniform(0, PI)
        L.append((x, y, a, g.uniform(0.18, 0.46), g.uniform(0.026, 0.050), g.uniform(*alto), g.uniform(-0.9, 0.9)))

    def f(u, v):
        z = np.zeros(np.broadcast(u, v).shape)
        for x, y, a, lar, anc, al, cu in L:
            s_, t_ = (u - x) * math.cos(a) + (v - y) * math.sin(a), -(u - x) * math.sin(a) + (v - y) * math.cos(a)
            t_ = t_ - cu * s_ * s_
            ab = anc * (0.65 + 0.9 * np.abs(s_) / lar)             # la arruga nace angosta y se abre
            z += al * np.exp(-(s_ / lar) ** 2 * 1.6) * (np.exp(-(t_ / ab) ** 2) - 0.35 * np.exp(-((t_ - 1.7 * ab) / (1.3 * ab)) ** 2))
        return z
    return f


def _tendida(o, ancho, largo, caida, c, pie=None, nu=54, nv=36, nc=5, cuerpo=None, pasos=None, hondo=None, k=0, r=0.075, vuelo=0.045, labio=0.0, mat="lino_cama", vivo=None, cortes=(), tono=None):
    """Ropa de cama con cuerpo: hoja de tela con grueso que cubre la tapa, dobla con radio amplio y cae por los lados (y
    por los pies) en pliegues irregulares, con la orilla metida hacia adentro para que se vea el grueso. `pasos` = (paso u, paso v, dónde nace v): la malla cae exacta sobre las costuras;
    `hondo(u, v)` = 0..1, cuánto se oscurece ahí la tela. `cuerpo(u, v)`
    levanta la tela en su propia normal; `labio` redondea la orilla de la cabecera (el doblez de una sábana). `cortes` = alturas v
    donde cambia el color (`tono(u, v)` → máscara y color): ahí caen renglones exactos y la franja tejida sale nítida. `vivo` = ribete."""
    W, La, Lp = ancho / 2, largo / 2, pie or 0.0
    g = np.random.default_rng(40 + k)
    f1, f2, f3 = g.uniform(0, 6.3, 3)
    caen = np.linspace(0, 1, nc + 1)[1:] ** 0.8
    dob = r * PI / 2 * np.linspace(0, 1, 5)[1:]                    # el doblez lleva sus propios puntos: la orilla del colchón cae redonda
    fin = np.linspace(0, 1, nc)[1:]; lados = lambda M, ca: np.concatenate([M - r + dob, M - r + dob[-1] + (r - dob[-1] + ca) * fin])
    sx = lados(W, caida); su = np.concatenate([-sx[::-1], np.linspace(-(W - r), W - r, nu - 3), sx])
    sv = np.linspace(-La, La, nv + 1) if not Lp else np.concatenate([np.linspace(-La, La - r, nv - 1), lados(La, Lp)])
    if pasos:
        pu, pv, v0 = pasos; en = lambda p, q, a, b: p * np.arange(math.ceil((a - q) / p + 0.35), math.floor((b - q) / p - 0.35) + 1) + q
        su = np.concatenate([-sx[::-1], [-(W - r)], en(pu, 0.0, -(W - r), W - r), [W - r], sx]); sv = np.concatenate([[-La], en(pv, v0, -La, La - r), [La - r], lados(La, Lp)])
    if cortes:
        k_ = np.array([q + d for q in cortes for d in (-0.0007, 0.0007)]); sv = np.sort(np.concatenate([[q for q in sv if np.abs(k_ - q).min() > 0.011 or abs(abs(q) - La) < 1e-9], k_]))
    if vivo:                                                       # ribete cosido: el último centímetro y medio de tela, de otro color
        R = W + caida - 0.015; su = np.sort(np.concatenate([su, [-R, -R - 0.0008, R, R + 0.0008]]))
        if Lp:
            sv = np.concatenate([sv[:-1], [La + Lp - 0.015, La + Lp - 0.0142], sv[-1:]])
    U, V = np.meshgrid(su, sv)
    ex, ey = np.maximum(np.abs(U) - (W - r), 0.0), np.maximum(V - (La - r), 0.0) if Lp else np.zeros_like(U)

    def baja(e):
        a = np.minimum(e / r, PI / 2)
        return r * np.sin(a), r * (1 - np.cos(a)) + np.maximum(0.0, e - r * PI / 2)
    ox, zx = baja(ex); oy, zy = baja(ey)
    X = np.sign(U) * (np.minimum(np.abs(U), W - r) + ox); Y = np.minimum(V, La - r) + oy if Lp else V.copy()
    Z = -np.maximum(zx * (1 - (1 - Lp / caida) * np.clip(zy / Lp, 0, 1)) if Lp and Lp < caida else zx, zy)      # en la esquina, el costado sube a la altura de los pies: no cuelga un pico
    kx, ky = np.clip(zx / caida, 0, 1.2), np.clip(zy / max(Lp, 1e-6), 0, 1.2)
    ola = lambda t, f: 0.55 * np.sin(t * 11.0 + f) + 0.40 * np.sin(t * 19.0 + f * 1.7 + 0.8 * np.sin(t * 4.0)) + 0.25 * np.sin(t * 33.0 + f * 2.3)
    X += np.sign(U) * kx * (vuelo * 0.45 + vuelo * 0.42 * ola(V + (U > 0) * 1.7, f1))
    Y += ky * (vuelo * 0.45 + vuelo * 0.42 * ola(U, f2))
    esq = np.minimum(kx, ky)                                       # la esquina de los pies cae en un pliegue suelto
    X += np.sign(U) * esq * 0.030; Y += esq * 0.030
    Z += np.maximum(kx, ky) * 0.010 * np.sin((U + V) * 6.0 + f3)
    P = np.stack([X, Y, Z], -1)
    N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
    H = cuerpo(U, V) if cuerpo else np.zeros_like(U)
    if labio:
        H = H - labio * np.clip(1 - (V + La) / 0.035, 0, 1) ** 2
    P = P + N * H[..., None]; C = np.tile(color(c), P.shape[:2] + (1,))
    if hondo:
        C = C * (1 - np.clip(hondo(U, V), 0, 1)[..., None] * np.array([0.15, 0.17, 0.20]))
    if tono:
        for ma, ct in tono(U, V):
            C[ma] = color(ct)
    if vivo:
        C[(np.abs(U) > W + caida - 0.0146) | ((V > La + Lp - 0.0146) if Lp else np.zeros_like(U, bool))] = color(vivo)
    # Orillas metidas: un renglón más, hacia adentro y abajo, para que la tela tenga canto
    n0 = len(su)
    if Lp:
        P = np.concatenate([P, (P[-1:] + np.array([0, -0.022, -0.004]))], 0); C = np.concatenate([C, C[-1:]], 0)
    izq, der = P[:, :1] + np.array([0.022, 0, -0.004]), P[:, -1:] + np.array([-0.022, 0, -0.004])
    P = np.concatenate([izq, P, der], 1); C = np.concatenate([C[:, :1], C, C[:, -1:]], 1)
    m, n = P.shape[:2]
    i, j = np.meshgrid(np.arange(m - 1), np.arange(n - 1), indexing="ij")
    a, b, c_, d = i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j
    o.malla(P.reshape(-1, 3), np.concatenate([np.stack([a, b, c_], -1).reshape(-1, 3), np.stack([a, c_, d], -1).reshape(-1, 3)]), mat, C.reshape(-1, 3), 180)
    if vivo and o.fino:                                            # pespunte junto al ribete
        R = 3; q = P + np.array([0, 0, 0.0008])
        for l in ([q[:, R]], [q[:, n - 1 - R]], [q[m - 1 - R, 2:n - 2]] if Lp else []):
            for r_ in l:
                pespunte(o, r_ + np.array([np.sign(r_[len(r_) // 2, 0]) * 0.0016 if abs(r_[0, 0] - r_[-1, 0]) < 0.3 else 0, 0, 0]), mezcla(c, "#6a5a40", 0.30), paso=0.018)


def _edredon(c, k=0, rombos=False, vivo=None):
    arr = _pliegues(k, 2.5, 1.7, 30); s_ = lambda t: 0.5 + 0.5 * np.tanh(t / 0.022)
    peso = lambda v: 1 - 0.40 * s_(v - 0.045) * s_(0.590 - v) - 0.64 * s_(-0.570 - v)      # la manta de los pies y el doblez de la sábana aplastan la pluma: por eso no asoma a través de ellos

    def cuerpo(u, v):
        if rombos:                                                 # colcha acolchada: rombos cosidos, cada uno inflado
            return 0.003 + 0.027 * peso(v) * np.abs(np.sin((u + v) * PI / 0.30)) ** 0.55 * np.abs(np.sin((u - v) * PI / 0.30)) ** 0.55 + 0.35 * arr(u, v)
        qu, qv = np.abs(np.sin(u * PI / 0.42 + 0.5 * PI)), np.abs(np.sin((v + 0.09) * PI / 0.47))      # pluma en cuadros: se hincha entre costura y costura
        junto = np.exp(-(qu / 0.30) ** 2) + np.exp(-(qv / 0.30) ** 2)                                  # y junto a la costura la tela se frunce
        return 0.002 + 0.036 * peso(v) * (qu * qv) ** 0.40 + 0.9 * arr(u, v) * peso(v) + 0.0050 * peso(v) * junto * np.sin((u + v) * 47 + 2 * np.sin(u * 9)) * (qu * qv) ** 0.25

    def hondo(u, v):                                               # la costura jala la tela y ahí no entra luz
        if rombos:
            return np.exp(-(np.minimum(np.abs(np.sin((u + v) * PI / 0.30)), np.abs(np.sin((u - v) * PI / 0.30))) / 0.42) ** 2)
        qu, qv = np.abs(np.cos(u * PI / 0.42)), np.abs(np.sin((v + 0.09) * PI / 0.47)); return np.maximum(np.exp(-(qu / 0.26) ** 2), np.exp(-(qv / 0.26) ** 2)) * (0.75 + 0.25 * np.sin((u + v) * 47))

    def f(o):
        p = ((0.0335, 0.0335) if o.fino else (0.0375, 0.0375)) + (0.0,) if rombos else ((0.42 / 12, 0.47 / 12) if o.fino else (0.42 / 8, 0.47 / 9)) + (-0.09,)
        _tendida(o, 2.10, 1.42, 0.30, c, pie=0.27, cuerpo=cuerpo, k=k, vivo=vivo, pasos=p, hondo=hondo)
        if o.fino:                                                 # las puntadas de cada costura, hundidas en la tela
            z = lambda x, y: cuerpo(np.array([x]), np.array([y]))[0] + 0.0006; hilo = mezcla(c, "#5a4a30", 0.30)
            L = [[(s * t + q * 0.30 - (0 if s > 0 else 0), t) for t in np.linspace(-0.70, 0.62, 54) if abs(s * t + q * 0.30) < 0.97] for s in (-1, 1) for q in range(-6, 7)] if rombos else [[(x, t) for t in np.linspace(-0.70, 0.62, 50)] for x in (-0.63, -0.21, 0.21, 0.63)] + [[(t, y) for t in np.linspace(-0.97, 0.97, 74)] for y in (-0.56, -0.09, 0.38)]
            for l in L:
                if len(l) > 3:
                    pespunte(o, [(x, y, z(x, y)) for x, y in l], hilo, r=0.0007, paso=0.032 if rombos else 0.012)
    return f


D_ED = "sobre el colchón"
objeto("edredon_blanco", "Edredón de lino blanco", "cama", donde=D_ED, max_tris=5130, v=3)(_edredon("#f7f5ef", 1, vivo="#e3dccb"))
objeto("edredon_arena", "Edredón de lino arena", "cama", donde=D_ED, max_tris=5130, v=3)(_edredon("#dccfb4", 4, vivo="#f3ecdc"))
objeto("colcha_acolchada", "Colcha acolchada en rombos", "cama", donde=D_ED, max_tris=9900, v=3)(_edredon("#f3efe5", 2, rombos=True, vivo="#d9cdb2"))
objeto("edredon_celeste", "Edredón celeste lavado", "cama", donde=D_ED, max_tris=5130, v=3)(_edredon("#c3d6d8", 7, vivo="#eef2ee"))


@objeto("sabana_vuelta", "Doblez de sábana con vivo", "cama", donde="en la orilla del edredón, hacia las almohadas", max_tris=1470, v=3)
def sabana_vuelta(o):
    arr = _pliegues(21, 2.4, 0.4, 14, alto=(0.003, 0.007))
    cu = lambda u, v: 0.010 + 0.007 * np.sin(np.clip((v + 0.18) / 0.36, 0, 1) * PI) + arr(u, v) - 0.012 * np.clip((v - 0.15) / 0.03, 0, 1) ** 2
    vai = (0.106, 0.110, 0.122, 0.126)                             # doble vainica bordada: dos listones tejidos en la misma tela
    _tendida(o, 2.125, 0.36, 0.28, "#fbfaf6", nu=56 if o.fino else 32, nv=16 if o.fino else 8, cuerpo=cu, k=3, labio=0.018, cortes=vai, tono=lambda u, v: [((v > vai[0]) & (v < vai[1]), "#b8975a"), ((v > vai[2]) & (v < vai[3]), "#b8975a")])
    if o.fino:                                                     # la calada: hilos atravesados entre los dos listones
        xs = np.linspace(-0.97, 0.97, 130)
        for y in (0.112, 0.120):
            z = cu(xs, np.full_like(xs, y)); pespunte(o, [(x, y, q + 0.0011) for x, q in zip(xs, z)], "#c9b184", r=0.0008, paso=0.0085)
        for y in (0.040, 0.0615):                                  # y arriba, la greca de la casa: olas a punto de cordón entre dos hilos
            z = cu(xs, np.full_like(xs, y)); pespunte(o, [(x, y, q + 0.0014) for x, q in zip(xs, z)], "#b8975a", r=0.0008, paso=0.0060)
        xs = np.linspace(-0.97, 0.97, 400); y = 0.0508 + 0.0062 * np.sin(xs * 2 * PI / 0.0485) + 0.0016 * np.sin(xs * 4 * PI / 0.0485); z = cu(xs, y); o.tubo(np.column_stack([xs, y, z + 0.0014]), 0.0010, "textil", 2, "#b8975a", tapas=False)


def _almohada(w, h, g, c, vivo=None, bordado=False, k=0, hunde=0.0, ceja=0.0, lleno=3.4):
    def f(o):
        orilla = almohada(o, w, h, g, c, sem=k, hunde=hunde, ceja=ceja, vivo=vivo, lleno=lleno)
        if ceja and o.fino:                                        # la costura que separa el holán
            a, b = w / 2 - ceja, h / 2 - ceja
            for s in (-1, 1):
                pespunte(o, [(-a * 0.985, s * 0.0042, ceja * 1.12), (0, s * 0.0042, ceja * 1.42), (a * 0.985, s * 0.0042, ceja * 1.12)], "#d8cdb6", paso=0.010)
        if bordado:                                                # monograma de la isla: el volcán y su ola, a punto de realce
            wi, hi = w / 2 - ceja, h / 2 - ceja
            en = lambda x, z: tuple(np.array(orilla.cara(x / wi, -0.42 + z / hi)) + [0, 0.0012, 0])
            o.tubo([en(0.030 * math.cos(2 * PI * i / 12), 0.030 * math.sin(2 * PI * i / 12)) for i in range(12)], 0.0020, "textil", 3, "#b8975a", cerrado=True)
            o.tubo([en(x, z) for x, z in ((-0.018, -0.004), (-0.005, 0.015), (0.005, 0.015), (0.018, -0.004))], 0.0020, "textil", 3, "#b8975a", tapas=False)
            o.tubo([en(x, -0.013 + 0.003 * math.sin(x * 380)) for x in np.linspace(-0.021, 0.021, 7)], 0.0016, "textil", 3, "#b8975a", tapas=False)
    return f


objeto("almohada_king", "Almohada king de pluma", "cama", donde="contra la cabecera", max_tris=790, v=2)(_almohada(0.94, 0.54, 0.25, "#f8f6f1", bordado=True, hunde=0.10, k=1, ceja=0.045))
objeto("almohada_std", "Almohada de lino lavado", "cama", donde="delante de las king", max_tris=730, v=2)(_almohada(0.80, 0.46, 0.22, "#efe8da", vivo="#b8975a", hunde=0.14, k=4))
objeto("cojin_turquesa", "Cojín turquesa con vivo", "cama", donde="al centro de la cama", max_tris=730, v=2)(_almohada(0.50, 0.48, 0.19, "#2f8f94", vivo="#f1ebdc", hunde=0.27, k=6))
objeto("cojin_coral", "Cojín coral con vivo", "cama", donde="al centro de la cama", max_tris=730, v=2)(_almohada(0.50, 0.48, 0.19, "#dd7a5e", vivo="#f1ebdc", hunde=0.27, k=6))
objeto("cojin_arena", "Cojín arena con vivo", "cama", donde="al centro de la cama", max_tris=730, v=2)(_almohada(0.46, 0.44, 0.18, "#cdb68f", vivo="#f7f2e6", hunde=0.27, k=6))


def _lumbar(c, c2):
    """Cojín lumbar de telar: listones tejidos a los lados y fleco corto en las dos orillas."""
    def f(o):
        orilla = almohada(o, 0.62, 0.30, 0.15, c, mat="textil", nu=10, nv=8, sem=2, hunde=0.05, franjas=[(0.50, 0.56, c2), (0.61, 0.74, c2), (0.79, 0.81, c2)])
        for s in (-1, 1):
            a, b = orilla(s, -0.86), orilla(s, 0.86)
            flecos(o, (a[0] - s * 0.002, 0, a[1]), (b[0] - s * 0.002, 0, b[1]), 30, 0.034, c2, r=0.0013, cae=(s * 0.86, 0, -0.51), sem=s, tupido=True)
    return f


objeto("cojin_lumbar_mar", "Cojín lumbar tejido, mar", "cama", donde="al frente de la cama", max_tris=1450, v=3)(_lumbar("#f1ebdc", "#1f7f86"))
objeto("cojin_lumbar_barro", "Cojín lumbar tejido, barro", "cama", donde="al frente de la cama", max_tris=1450, v=3)(_lumbar("#e9dcc2", "#c4643f"))


@objeto("rulo_lino", "Rulo de lino", "cama", medidas=(0.72, 0.17, 0.17), donde="al frente de la cama o sofá", max_tris=720, v=3)
def rulo_lino(o):
    n, m = (40, 22) if o.fino else (20, 13)
    t = np.concatenate([np.linspace(0, 0.10, m // 3 + 1)[:-1], np.linspace(0.10, 0.90, m - 2 * (m // 3)), np.linspace(0.90, 1, m // 3 + 1)[1:]])

    def f(u, v):                                                   # tela fruncida hacia el botón en cada punta
        q = t[int(round(v * (len(t) - 1)))]; a = 2 * PI * u; e = min(q, 1 - q) / 0.10
        R = 0.085 if e >= 1 else 0.012 + 0.073 * math.sqrt(max(0.0, 1 - (1 - e) ** 2.4))
        R *= 1 + (0.13 * math.sin(a * 10) * (1 - e) ** 0.7 * min(1, e * 6) if e < 1 else 0.010 * math.sin(a * 2 + q * 9)) - (0.030 * max(0.0, -math.sin(a)) if e >= 1 else 0)
        x = -0.36 + 0.72 * q + (0.010 * (1 - e) ** 2 * (1 if q < 0.5 else -1) if e < 1 else 0)
        return (x, R * math.cos(a), 0.0825 + R * math.sin(a))
    def frunce(P):                                                 # el fondo de cada pliegue, más oscuro: de lejos basta con eso
        a = np.arctan2(P[:, 2] - 0.0825, P[:, 1]); e = np.clip((0.36 - np.abs(P[:, 0])) / 0.072, 0, 1); w = np.clip((1 - e) * 1.5, 0, 1) * (np.hypot(P[:, 1], P[:, 2] - 0.0825) > 0.016); s = np.sin(a * 10) if o.fino else np.cos(a * 10)
        return color("#d8c9a8") * (1 - (0.20 * w * (0.5 - 0.5 * s))[:, None])
    o.rejilla(f, n, len(t) - 1, "textil", frunce, voltea=False)
    for s in (-1, 1):
        with o.en(s * 0.349, 0, 0.0825, ry=s * 90):
            o.esfera(0.0135, "textil", 10, 4, "#b8975a", sz=0.42, z=0.003)
        if o.fino:                                                 # el vivo cosido antes del fruncido
            o.tubo([(s * 0.292, 0.0852 * math.cos(a), 0.0825 + 0.0852 * math.sin(a)) for a in np.linspace(0, 2 * PI, 33)[:-1]], 0.0026, "textil", 4, "#b8975a", cerrado=True)


def _manta(c, c2, k):
    """Manta tejida al pie: cruza la cama, cae por los lados y termina en flecos anudados. Las franjas son hilo de otro color."""
    fr = [(-0.228, -0.216), (-0.190, -0.146), (-0.132, -0.126), (-0.020, -0.013), (0.013, 0.020), (0.126, 0.132), (0.146, 0.190), (0.216, 0.228)]

    def f(o):
        arr = _pliegues(50 + k, 2.4, 0.5, 10, alto=(0.003, 0.007))
        cu = lambda u, v: 0.013 + 0.003 * np.sin(u * 7 + k) + arr(u, v) - 0.004 * np.clip((np.abs(v) - 0.225) / 0.025, 0, 1) ** 2
        _tendida(o, 2.215, 0.50, 0.24, c, nu=46 if o.fino else 22, nv=12 if o.fino else 6, cuerpo=cu, k=60 + k, vuelo=0.020, mat="textil", cortes=[q for f_ in fr for q in f_], tono=lambda u, v: [((v > a) & (v < b), c2) for a, b in fr])
        for s in (-1, 1):
            flecos(o, (s * 1.121, -0.245, -0.214), (s * 1.121, 0.245, -0.214), 22 if o.fino else 18, 0.085, c2, r=0.0034, sem=k + s)
        if o.fino:                                                 # dos grecas bordadas en zigzag, y la hilera de punto que remata cada franja ancha
            xs = np.linspace(-1.02, 1.02, 256)
            for y0 in (-0.076, 0.076):
                y = y0 + 0.0125 * (2 * np.abs(np.arange(256) % 4 / 2 - 1) - 1); z = cu(xs, y); o.tubo(np.column_stack([xs, y, z + 0.0016]), 0.0014, "textil", 2, c2, tapas=False)
                y = np.full(128, y0); x2 = np.linspace(-1.012, 1.020, 128); pespunte(o, np.column_stack([x2, y, cu(x2, y) + 0.0012]), c2, r=0.0015, paso=0.0106, luz=0.35)
            for y0 in (-0.168, 0.168):
                y = np.full(256, y0); pespunte(o, np.column_stack([xs, y, cu(xs, y) + 0.0012]), c, r=0.0012, paso=0.0070)
    return f


objeto("manta_mar", "Manta tejida al pie, mar", "cama", donde="al pie de la cama", max_tris=3900, v=3)(_manta("#2f8f94", "#e9e2cf", 1))
objeto("manta_coral", "Manta tejida al pie, coral", "cama", donde="al pie de la cama", max_tris=3900, v=3)(_manta("#d9785c", "#f2e6cf", 2))
objeto("manta_arena", "Manta tejida al pie, arena", "cama", donde="al pie de la cama", max_tris=3900, v=3)(_manta("#c2a878", "#f2ead8", 3))
objeto("manta_noche", "Manta tejida al pie, azul noche", "cama", donde="al pie de la cama", max_tris=3900, v=3)(_manta("#2a4a5a", "#d8c9a6", 5))


# ── Detalles que deja el equipo ─────────────────────────────────────────────────────────────────────────────
@objeto("tarjeta_bienvenida", "Tarjeta de bienvenida escrita a mano", "cama", medidas=(0.125, 0.075, 0.165), donde="sobre la cama o la consola", max_tris=50, v=2)
def tarjeta_bienvenida(o):
    """Cartulina gruesa doblada en tienda: el canto se ve y el doblez queda redondo."""
    H, y0, t = 0.164, 0.036, math.degrees(math.atan2(0.0328, 0.160))
    cara(o, "bienvenida", 0.1245, 0.1655, y=y0 + 0.0016, rx=t)
    cam = [(y0, 0.0), (0.0032, H - 0.004), (0.0016, H - 0.0006), (-0.0016, H - 0.0006), (-0.0032, H - 0.004), (-y0, 0.0)]
    o.cinta(cam, 0.125, 0.0011, "papel", HUESO)


@objeto("chocolates_almohada", "Dos chocolates en su platito", "cama", medidas=(0.12, 0.12, 0.019), donde="sobre la cama, al abrir la noche", max_tris=800, v=3)
def chocolates_almohada(o):
    o.revolucion([(0, 0.0012), (0.027, 0.0012), (0.028, 0.0), (0.031, 0.0), (0.033, 0.003), (0.047, 0.0062), (0.0585, 0.0100), (0.0602, 0.0116), (0.0585, 0.0122), (0.046, 0.0084), (0.034, 0.0054), (0.028, 0.0046), (0, 0.0044)], "porcelana", 21, suave=60)
    if o.fino:                                                     # filete de oro en el filo, y virutas del mismo chocolate
        anillo(o, 0.0594, 0.0005, "comida_brillo", "#c9a24a", n=48, lados=4, z=0.0121)
        for i in range(14):
            a = i * 2.4; r = 0.020 + 0.0016 * i
            with o.en(r * math.cos(a), r * math.sin(a), 0.0050 + 0.0040 * max(0, r - 0.031) / 0.012, rz=i * 47, rx=8):
                o.caja(0.0022 - 0.0001 * i, 0.0007, 0.0005, "comida_brillo", ("#3a1e12", "#5a2f1c", "#e0b87a")[i % 3])
    for x, y, a, c, ador in ((-0.0165, 0.006, 20, "#3a1e12", 0), (0.0185, -0.008, -33, "#5a2f1c", 1)):
        with o.en(x, y, 0.0044, rz=a):
            losa(o, 0.027, 0.027, 0.0135, "comida_brillo", c, re=0.0042, canto=0.0030, n=2, nc=1, boca=0.95)
            if ador:                                               # uno rayado a mano con cacao claro; el otro, con sus granos de sal
                for i in range(3 if o.fino else 2):
                    o.tubo([(-0.0105, -0.007 + i * 0.0065, 0.0130), (0.0, -0.0055 + i * 0.0065, 0.0142), (0.0105, -0.0085 + i * 0.0065, 0.0130)], 0.0007, "comida_brillo", 3, "#e0b87a", tapas=False)
            else:
                for i in range(6 if o.fino else 3):
                    with o.en(0.0062 * math.cos(i * 2.4) * (0.5 + 0.13 * i), 0.0062 * math.sin(i * 2.4) * (0.5 + 0.13 * i), 0.0132, rz=i * 37):
                        o.caja(0.0016, 0.0013, 0.0011, "comida_brillo", "#fbf7ee")


@objeto("flor_plumeria", "Flor de mayo", "cama", medidas=(0.078, 0.078, 0.009), donde="cama, toallas, lavabo, charolas", max_tris=250, v=2)
def flor_plumeria(o):
    """Cinco pétalos gruesos que se montan uno en otro como molinete, blancos con el corazón amarillo."""
    am, bl = color("#f4b01e"), color("#fffaf0")

    def tinte(u, v):
        k = min(1.0, max(0.0, (v - 0.10 - 0.05 * abs(u)) / 0.42)); k = k * k * (3 - 2 * k)
        c = am * (1 - k) + bl * k
        return c * (1 - 0.05 * (u < -0.5)) + np.array([0.02, -0.02, -0.03]) * max(0, v - 0.7) * (u < 0)

    def forma(u, v):
        a = 0.26 + 0.74 * math.sin(PI * min(1.0, v * 0.60 + 0.12)) ** 1.1 if v < 0.72 else math.sqrt(max(0.0, 1 - ((v - 0.60) / 0.40) ** 2)) * 0.985
        return a, 0.0030 + 0.0150 * v - 0.0110 * v ** 2.6 + 0.0040 * u * math.sin(PI * min(1, v * 1.05)) + 0.0012 * u * u
    for i in range(5):
        with o.en(rz=i * 72 + 4):
            petalo(o, 0.0395, 0.0300, forma, "mate", tinte, nu=4, nv=5)


@objeto("flor_hibisco", "Hibisco rojo", "cama", medidas=(0.115, 0.115, 0.055), donde="cama, toallas, lavabo", max_tris=420, v=2)
def flor_hibisco(o):
    """Pétalos grandes de orilla rizada, con las venas hacia el centro oscuro, y el pistilo largo con su polen."""
    cen, med, ori = color("#5e0f1c"), color("#c92f38"), color("#e8605a")

    def tinte(u, v):
        k = min(1.0, v / 0.30); c = cen * (1 - k) + med * k; q = max(0.0, (v - 0.55) / 0.45)
        return (c * (1 - q) + ori * q) * (0.94 + 0.06 * math.cos(u * 9.4))
    for i in range(5):
        def forma(u, v, i=i):
            a = 0.16 + 0.84 * math.sin(PI * min(1.0, v * 0.62 + 0.03)) ** 0.9 if v < 0.70 else math.sqrt(max(0.0, 1 - ((v - 0.52) / 0.485) ** 2)) * 1.0
            return max(a, 0.05), max(0.0012, 0.003 + 0.030 * v - 0.026 * v ** 2.8 + (0.0042 * math.sin(u * 5.5 + i * 1.3) * v ** 2 + 0.0030 * u * v) * min(1, a) ** 2)      # el rizo se calma en la punta, que es angosta: ahí se veían mordidas
        with o.en(rz=i * 72 + 8, z=0.0005 * i):
            petalo(o, 0.0575, 0.058, forma, "mate", tinte, nu=4, nv=5)
    p = curva([(0, 0, 0.004), (0.003, 0.002, 0.022), (0.010, 0.004, 0.040), (0.0185, 0.006, 0.0525)], 2)
    o.tubo(p, [0.0024, 0.0021, 0.0018, 0.0016, 0.0014, 0.0012, 0.0010], "mate", 5, "#f0a39c")
    for i in range(14 if o.fino else 8):                           # estambres en espiral y cinco estigmas
        k = 0.42 + 0.50 * i / (13 if o.fino else 7); q = p[min(len(p) - 1, int(k * (len(p) - 1)))]; a = i * 2.4
        with o.en(q[0] + 0.0036 * math.cos(a), q[1] + 0.0036 * math.sin(a), q[2] + 0.001):
            o.caja(0.0017, 0.0017, 0.0017, "mate", "#f3c23a")


@objeto("rama_hoja", "Ramita de hoja de palma", "cama", donde="cama, toallas, charolas", max_tris=320, v=2)
def rama_hoja(o):
    eje = curva([(0, -0.10, 0.003), (0.005, -0.02, 0.008), (0.004, 0.05, 0.012), (-0.002, 0.098, 0.009)], 2)
    o.tubo(eje, [0.0021, 0.0020, 0.0018, 0.0016, 0.0013, 0.0010, 0.0006], "mate", 4, "#6f9a48", tapas=False)
    for i in range(9):
        v = i / 8; q = eje[0] * 0 + np.array([np.interp(0.34 + 0.62 * v, np.linspace(0, 1, len(eje)), eje[:, k]) for k in range(3)])
        for s in (-1, 1):
            L = 0.062 * (0.72 + 0.6 * v - 1.05 * v * v) + 0.010; ver = mezcla("#3b7a3a", "#7fae4e", 0.55 * v)
            with o.en(q[0], q[1] + s * 0.002, q[2], rz=-s * (66 - 40 * v)):
                petalo(o, L, 0.0125, lambda u, t: (max(0.04, math.sin(PI * min(1, t * 0.86 + 0.10)) ** 0.8), 0.010 * t - 0.018 * t * t - 0.0022 * (1 - abs(u))), "mate", lambda u, t, ver=ver: ver if abs(u) > 0.1 else mezcla(ver, "#dfe8a8", 0.35), nu=2, nv=3)


@objeto("charola_cama", "Charola de cama con patas", "cama", medidas=(0.62, 0.38, 0.265), donde="sobre la cama, con el desayuno", max_tris=1100, v=2)
def charola_cama(o):
    """Teca con marco de esquinas redondas y muescas de asa a los lados; las patas doblan y se afinan hacia abajo."""
    with o.en(0, 0, 0.200):
        losa(o, 0.606, 0.366, 0.010, "madera_obj", "teca", re=0.022, canto=0.002)
        n = 6 if o.fino else 3; W, D = 0.310, 0.190; q = []
        for cx, cy, a0 in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):
            q += [(cx * (W - 0.026) + 0.026 * math.cos(math.radians(a0 + 90 * i / n)), cy * (D - 0.026) + 0.026 * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
        q = np.array(q); k = 1 - 0.014 / np.array([W, D]); m = len(q)
        alto = np.where(np.abs(q[:, 0]) > W - 0.001, 0.046, 0.034); P = []
        for esc, z in ((1.0, 0.0), (1.0, alto - 0.003), (1 - (1 - k) * 0.25, alto), (1 - (1 - k) * 0.75, alto), (k, alto - 0.003), (k, 0.004)):
            P.append(np.column_stack([q * esc, np.broadcast_to(z, m)]))
        i, j = np.meshgrid(np.arange(5), np.arange(m), indexing="ij"); j2 = (j + 1) % m
        o.malla(np.vstack(P), np.concatenate([np.stack([i * m + j, i * m + j2, (i + 1) * m + j2], -1).reshape(-1, 3), np.stack([i * m + j, (i + 1) * m + j2, (i + 1) * m + j], -1).reshape(-1, 3)]), "madera_obj", "teca", 50)
        for s in (-1, 1):
            o.tubo(curva([(s * 0.303, -0.066, 0.040), (s * 0.303, -0.058, 0.056), (s * 0.303, 0, 0.0605), (s * 0.303, 0.058, 0.056), (s * 0.303, 0.066, 0.040)], 2), 0.0052, "laton", 6)
            for y in (-0.066, 0.066):
                with o.en(s * 0.303, y, 0.0445):
                    o.cilindro(0.0085, 0.004, "laton", 10, bisel=0.0012)
    for s in (-1, 1):
        for y in (-0.15, 0.15):
            o.tubo([(s * 0.262, y, 0.0), (s * 0.264, y, 0.004), (s * 0.284, y, 0.20)], [0.0060, 0.0072, 0.0115], "madera_obj", 8, "teca")
            with o.en(s * 0.283, y + math.copysign(0.010, y), 0.186, rx=-math.copysign(90, y)):
                o.cilindro(0.0055, 0.003, "laton", 8, bisel=0.001)
        o.tubo([(s * 0.2675, -0.15, 0.045), (s * 0.2675, 0.15, 0.045)], 0.0058, "madera_obj", 6, "teca", tapas=False)


@objeto("menu_almohadas", "Menú de almohadas", "cama", medidas=(0.118, 0.045, 0.152), donde="buró", max_tris=90, v=3)
def menu_almohadas(o):
    losa(o, 0.118, 0.042, 0.013, "madera_obj", "nogal", re=0.006, canto=0.0022)
    cara(o, "menu_almohadas", 0.106, 0.144, y=0.0052, z=0.0062, rx=8)
    with o.en(0, 0.0044, 0.0058, rx=8):
        o.caja(0.110, 0.0013, 0.1465, "papel", "#efe6d2")


@objeto("antifaz", "Antifaz de seda", "cama", medidas=(0.215, 0.12, 0.022), donde="buró o almohada", max_tris=650, v=3)
def antifaz(o):
    """Seda acolchada con ribete: la muesca de la nariz es una curva y la cinta se queda suelta como cayó."""
    nu, nv = (26, 10) if o.fino else (14, 6)

    def borde(a):                                                  # contorno: a en −1..1 → (y de abajo, y de arriba)
        q = abs(a); arr = 0.040 * (1 - q ** 3.2) ** 0.55; aba = -0.047 * (1 - q ** 2.8) ** 0.55 + 0.026 * math.exp(-(a / 0.20) ** 2)
        return aba, arr
    us = np.sin(np.linspace(-1, 1, nu + 1) * PI / 2)
    for s in (1, -1):
        def f(u, v, s=s):
            a = us[int(round(u * nu))]; b0, b1 = borde(a); t = math.sin((v - 0.5) * PI) * 0.5 + 0.5
            e = (4 * t * (1 - t)) ** 0.55 * (1 - abs(a) ** 6) ** 0.5
            z = 0.0075 + 0.004 * (1 - a * a) + s * 0.0058 * e * (1 + 0.10 * math.sin(a * 17) * (1 - e))
            return (a * 0.1025, b0 + (b1 - b0) * t, z)
        o.rejilla(f, nu, nv, "textil", "#24424e" if s > 0 else "#1a2f38", voltea=s < 0)
    lado = [(a * 0.1025, borde(a)[0], 0.0075 + 0.004 * (1 - a * a)) for a in us] + [(a * 0.1025, borde(a)[1], 0.0075 + 0.004 * (1 - a * a)) for a in us[-2:0:-1]]
    o.tubo(lado, 0.0019, "textil", 4 if o.fino else 3, "#c9a55e", cerrado=True)
    if o.fino:                                                     # dos ojos dormidos bordados en hilo de oro, y el acolchado que los rodea
        def en(x, y, sale=0.0009):
            a = x / 0.1025; b0, b1 = borde(a); t = min(1, max(0, (y - b0) / (b1 - b0))); e = (4 * t * (1 - t)) ** 0.55 * (1 - abs(a) ** 6) ** 0.5; return (x, y, 0.0075 + 0.004 * (1 - a * a) + 0.0058 * e * (1 + 0.10 * math.sin(a * 17) * (1 - e)) + sale)
        for s in (-1, 1):
            ce = [(s * 0.046 + 0.021 * math.cos(q), 0.004 + 0.0135 * math.sin(q)) for q in np.linspace(PI * 1.06, PI * 1.94, 13)]; o.tubo([en(*p) for p in ce], [0.0005, *[0.0009] * 11, 0.0005], "textil", 4, "#d9b872")
            for k in range(6):
                q = PI * (1.14 + 0.72 * k / 5); d = 0.0068 + 0.0018 * math.sin(PI * k / 5); x, y = s * 0.046 + 0.021 * math.cos(q), 0.004 + 0.0135 * math.sin(q); o.tubo([en(x, y), en(x + d * 0.5 * math.cos(q) * 0.8, y + d * 0.55 * math.sin(q)), en(x + d * math.cos(q), y + d * math.sin(q) * 0.88)], [0.0008, 0.0006, 0.0002], "textil", 3, "#d9b872", tapas=False)
        pespunte(o, [en(a * 0.1025 * 0.955, borde(a * 0.98)[k] * 0.90 + (0.0002 if k else 0)) for k, L_ in ((0, np.linspace(-0.97, 0.97, 46)), (1, np.linspace(0.97, -0.97, 46))) for a in L_], "#3f6474", r=0.0005, paso=0.0050)
    o.tubo(curva([(-0.100, -0.002, 0.0075), (-0.096, 0.030, 0.004), (-0.060, 0.060, 0.0032), (0.005, 0.054, 0.0030), (0.060, 0.066, 0.0032), (0.098, 0.034, 0.004), (0.100, -0.002, 0.0075)], 6 if o.fino else 3), 0.0042, "textil", 4, "#16262e", aplasta=0.35)


@objeto("bruma_almohada", "Bruma para almohada", "cama", donde="buró", max_tris=360, v=3)
def bruma_almohada(o):
    frasco(o, 0.019, 0.095, "et_bruma", "#9fb4c8", mat="satinado", tapa="bruma")
