# RLR · Isla La Encantada — Ricardo López Reyero
# Taller de blancos y ropa: toallas dobladas de verdad (una sola tela que da la vuelta), enrolladas y colgadas, almohadas
# con su costura, prendas con hombros, bolsas y solapa, flecos, borlas, pespuntes; y la `losa`, una caja de esquinas y
# cantos redondos para todo lo que se fabrica en molde. Lo usan las familias «habitacion» y «bano»; se importa, no se corre.
# Regla de la casa: la silueta es la misma en la versión normal y en la fina; `o.fino` sólo agrega puntos y puntadas.
import math

import numpy as np

from lib import PI, color, curva, mezcla

_RLR = "Ricardo López Reyero"


def _malla_rejilla(m, n, cierra=False):
    """Triángulos de una rejilla de m renglones × n columnas; `cierra` une la última columna con la primera."""
    nn = n if cierra else n - 1
    i, j = np.meshgrid(np.arange(m - 1), np.arange(nn), indexing="ij")
    j2 = (j + 1) % n
    a, b, c, d = i * n + j, i * n + j2, (i + 1) * n + j2, (i + 1) * n + j
    return np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)])


# ── Piezas de molde ─────────────────────────────────────────────────────────────────────────────────────────
def losa(o, w, d, h, mat, c=None, re=0.010, canto=0.002, n=2, nc=1, boca=1.0, fondo=True, panza=0.0):
    """Caja de w × d × h con las cuatro esquinas de radio `re` y los cantos de arriba y abajo redondeados `canto`: teléfonos,
    maletas, estuches, frascos cuadrados. `boca` = cuánto abre (o cierra) arriba; `panza` (m) la abomba a media altura."""
    if o.fino:
        n, nc = n + 2, nc + 1
    re = min(max(re, canto * 1.05), w / 2 * 0.999, d / 2 * 0.999); canto = min(canto, h * 0.49, re * 0.95)
    canto_ = [(canto, 0.0), (0.0, canto)]; aros = [(canto * (1 - math.sin(PI / 2 * k / nc)), canto * (1 - math.cos(PI / 2 * k / nc))) for k in range(nc + 1)]
    aros = aros if o.fino or panza or nc > 1 or boca != 1 else [(0, 0)]                                          # de lejos, el canto de abajo no se ve
    aros = aros + ([(-panza, h / 2)] if panza else []) + [(q, h - z) for q, z in (canto_ if len(aros) == 1 else aros)[::-1]]
    P = []
    for q, z in aros:
        k = 1 + (boca - 1) * z / h
        for cx, cy, a0 in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):
            for i in range(n + 1):
                a = math.radians(a0 + 90 * i / n)
                P.append((k * (cx * (w / 2 - re) + (re - q) * math.cos(a)), k * (cy * (d / 2 - re) + (re - q) * math.sin(a)), z))
    m = 4 * (n + 1); T = list(_malla_rejilla(len(aros), m, True)); u = (len(aros) - 1) * m
    T += [(u, u + i, u + i + 1) for i in range(1, m - 1)] + ([(0, i + 1, i) for i in range(1, m - 1)] if fondo else [])
    o.malla(np.array(P), np.array(T), mat, c, 52)


def anillo(o, r, g, mat, c=None, n=14, lados=6, x=0.0, y=0.0, z=0.0, rx=0.0, ry=0.0):
    """Argolla de radio r y grueso g (radio del alambre), acostada en XY."""
    if o.fino:
        n = int(n * 1.7)
    with o.en(x, y, z, rx=rx, ry=ry):
        o.tubo([(r * math.cos(2 * PI * i / n), r * math.sin(2 * PI * i / n), 0) for i in range(n)], g, mat, lados, c, cerrado=True)


# ── Tela con grueso ─────────────────────────────────────────────────────────────────────────────────────────
def tela(o, camino, ancho, g, mat, c, nx=3, bandas=(), forma=None, colores=None):
    """Tela GRUESA que sigue una poligonal [(y, z), …] y se extiende ±ancho/2 en X, con las orillas redondas: es una sola
    tela, así que los dobleces se ven como dobleces. `bandas` = [(s0, s1, color, cuánto adelgaza), …] en metros sobre el camino:
    la cenefa tejida cae exacta, sin orilla borrosa. `forma(P, s)` la deforma al final (s = 0..1 a lo largo)."""
    if o.fino:
        nx = nx + 2
    q = np.asarray(camino, float); largo = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); L = largo[-1]
    S = [*largo, g * 0.35, L - g * 0.35]
    for s0, s1, *_ in bandas:
        S += [s0 - 0.0006, s0 + 0.0006, s1 - 0.0006, s1 + 0.0006]
    S = np.unique(np.round(np.clip(S, 0, L), 5)); S = S[np.concatenate([[True], np.diff(S) > 0.0008])]
    y, z = np.interp(S, largo, q[:, 0]), np.interp(S, largo, q[:, 1])
    e = max(g * 0.8, 0.002); ta = np.stack([np.interp(S + e, largo, q[:, 0]) - np.interp(S - e, largo, q[:, 0]), np.interp(S + e, largo, q[:, 1]) - np.interp(S - e, largo, q[:, 1])], 1)
    ta /= np.maximum(np.linalg.norm(ta, axis=1, keepdims=True), 1e-12); no = np.stack([-ta[:, 1], ta[:, 0]], 1)
    G = np.full(len(S), g); C = np.tile(color(c), (len(S), 1))
    for s0, s1, cb, k in bandas:
        d = (S > s0) & (S < s1); C[d] = color(cb); G[d] *= k
    G[0] = G[-1] = g * 0.30
    W = np.array([ancho(s / L) for s in S]) if callable(ancho) else np.full(len(S), float(ancho))
    xs = np.linspace(-1, 1, nx + 1); P, UV, CC = [], [], []
    for k in range(len(S)):
        h = G[k] / 2; w = W[k] / 2
        for x, a in [*((t * (w - h), 1.0) for t in xs), (w, 0.0), *((t * (w - h), -1.0) for t in xs[::-1]), (-w, 0.0)]:
            P.append((x, y[k] + no[k, 0] * h * a, z[k] + no[k, 1] * h * a)); UV.append((x + 0.3 * h * a, S[k])); CC.append(C[k])
    P = np.array(P); m = 2 * (nx + 1) + 2
    if forma is not None:
        P = np.asarray(forma(P, np.repeat(np.clip(S / L, 0, 1), m)), float)
    T = list(_malla_rejilla(len(S), m, True)); u = (len(S) - 1) * m; z2 = 2 * nx + 2
    for i in range(nx):                                            # tapas de las dos orillas cortas
        T += [(z2 - i, z2 - i - 1, i + 1), (z2 - i, i + 1, i), (u + i, u + i + 1, u + z2 - i - 1), (u + i, u + z2 - i - 1, u + z2 - i)]
    T += [(nx + 2, nx + 1, nx), (0, m - 1, z2), (u + nx, u + nx + 1, u + nx + 2), (u + z2, u + m - 1, u)]
    o.malla(P, np.array(T), mat, np.array(CC), 180, np.array(UV), cerrada=True)


def doblez(l, g, capas=4, lomo=5, aire=0.0006, corta=0.012):
    """Camino (y, z) de una tela doblada en `capas` (2, 4 o 6) con el lomo entero hacia +Y: la de afuera abraza a las de adentro,
    como dobla un hotel. Devuelve el camino; el grueso total es capas · g."""
    p = g + aire; y1, y0 = l / 2, -l / 2; H = capas * p; pts = []
    # de afuera hacia adentro: abajo i, arriba capas-1-i
    def arco(y, z, r, a0, a1, n):
        return [(y + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), z + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    mitad = capas // 2
    R = H / 2 - p / 2; cy = y1 - H / 2; cz = H / 2
    pts += [(y0 + corta * 0.4, p / 2), (0.0, p / 2)] + arco(cy, cz, R, -90, 90, lomo + mitad) + [(0.0, H - p / 2)]
    z_ = H - p / 2
    for i in range(1, mitad):                                      # da la vuelta atrás y entra otra vez
        r = R - i * p
        pts += arco(y0 + p / 2 + 0.002 * i, z_ - p / 2, p / 2, 90, 270, 3); z_ -= p
        pts += [(0.0, z_)] + arco(cy, cz, r, 90, -90, max(3, lomo - 1)) + [(0.0, cz - r)]
        pts += [(y0 + corta * (1 + i), cz - r)]
        break                                                      # con cuatro capas a la vista basta: más adentro no se ve
    else:
        pts += [(y0 + corta, H - p / 2)]
    return pts


def doblada(o, w, l, h, mat, c, capas=4, nx=2, cenefa=None, sem=0, arruga=0.0012, vence=0.0):
    """Una pieza doblada de w × l × h (toalla, cobija, playera): apoyada en z = 0, el lomo hacia +Y. `cenefa` = (color, ancho):
    dos franjas tejidas a lo ancho, sobre la cara de arriba. `vence` (m) = cuánto se vencen los costados."""
    capas = 4 if capas >= 4 else 2; g = h / capas - 0.0006
    cam = doblez(l, g, capas, 10 if o.fino else 4); ban = ()
    q = np.asarray(cam); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    k = int(np.argmax((q[:, 1] > h - g * 0.9) & (np.arange(len(q)) > 2)))      # donde empieza la cara de arriba
    if cenefa:
        cb, an = cenefa[:2]; s = L[k] + 0.030
        ban = [(s, s + an, cb, 0.62), (s + an * 1.9, s + an * 2.9, cb, 0.62)]

    def forma(P, s):
        x, y = P[:, 0] / w * 2, P[:, 1] / l * 2; t = P[:, 2] / h
        P[:, 2] += t * (arruga * (np.sin(x * 2.6 + sem * 1.7) + 0.7 * np.sin(y * 3.3 + x * 1.4 + sem * 2.9)) - vence * np.abs(x) ** 3 - vence * 0.6 * np.clip(-y, 0, 1) ** 3)
        P[:, 0] += 0.0020 * np.sin(t * 5 + sem + y * 1.5) * np.sign(x) * np.abs(x)
        P[:, 1] += 0.0022 * np.sin(x * 2.2 + sem * 2.3) * t
        P[:, 2] = np.maximum(P[:, 2], 0.0)
        return P
    tela(o, cam, w, g, mat, c, nx=nx, bandas=ban, forma=forma)


def enrollada(o, r, largo, mat, c, vueltas=2.5, nx=2, cenefa=None, sem=0, seg=10, listas=None):
    """Tela enrollada, acostada a lo largo de X y apoyada en z = 0: la espiral se ve en las puntas, el centro asoma un poco y la
    orilla de afuera muere pegada al rollo. `cenefa` = (color, ancho): franjas a lo largo, junto a la orilla."""
    if o.fino:
        seg = int(seg * 1.7)
    g = r / (vueltas + 0.55); n = max(8, int(vueltas * seg)); pts = []
    for i in range(n + 1):
        t = i / n; rr = g * 0.42 + (r - g / 2 - g * 0.42) * t
        if t > 0.94:
            rr -= g * 0.45 * ((t - 0.94) / 0.06) ** 2              # la orilla se adelgaza y se mete contra la vuelta de abajo
        a = 2 * PI * vueltas * (t - 1) - math.radians(28)
        pts.append((rr * math.cos(a), r + rr * math.sin(a)))
    q = np.asarray(pts); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])[-1]; ban = []
    if cenefa:
        cb, an = cenefa[:2]; ban = [(L - r * 1.25 - an, L - r * 1.25, cb, 0.7), (L - r * 1.25 - an * 2.7, L - r * 1.25 - an * 1.7, cb, 0.7)]
    if listas:
        ban = [(L - s1, L - s0, cb, 1.0) for s0, s1, cb in listas]

    def forma(P, s):
        lado = P[:, 0] / largo * 2
        P[:, 0] += lado * 0.007 * (1 - s) ** 1.3 + 0.0016 * np.sin(s * 23 + sem)
        k = 1 + 0.012 * np.sin(P[:, 0] * 34 + sem) - 0.035 * np.abs(lado) ** 4
        P[:, 1] *= k; P[:, 2] *= k; P[:, 2] -= P[:, 2].min()
        return P
    tela(o, pts, largo, g, mat, c, nx=nx, bandas=ban, forma=forma)


def colgada(o, w, alto, mat, c, g=0.012, atras=0.86, barra=0.011, nx=4, nz=4, cenefa=None, ondas=0.010, sem=0, capas=2, listas=None, fleco=None):
    """Tela doblada a lo largo que cuelga de una barra que pasa por el origen (eje X): el frente cae `alto` y atrás un poco menos.
    La de adentro asoma por la orilla; se abre en ondas suaves hacia abajo y pesa: la orilla no queda recta."""
    for k in range(capas):
        s = 1 - 0.028 * k; R = barra + g * (0.5 + (capas - 1 - k) * 1.02); al, at = alto - 0.012 * k, alto * atras - 0.020 * k
        arco = [(R * math.sin(a), R * math.cos(a)) for a in np.linspace(-PI / 2, PI / 2, 8 if o.fino else 6)]
        cam = [(-R, -z) for z in np.linspace(at, 0, nz + (2 if o.fino else 0), endpoint=False)] + arco + [(R, -z) for z in np.linspace(0, al, nz + 1 + (2 if o.fino else 0))[1:]]
        q = np.asarray(cam); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])[-1]; ban = []
        if cenefa and k == 0:
            cb, an = cenefa[:2]
            for e in (0, 1):
                for a0, a1 in ((0.052, 0.052 + an), (0.052 + an * 1.8, 0.052 + an * 2.8)):
                    ban.append((L - a1, L - a0, cb, 0.62) if e else (a0, a1, cb, 0.62))
        if listas:
            ban += [(L - s1, L - s0, cb, 1.0) for s0, s1, cb in listas] + [(s0, s1, cb, 1.0) for s0, s1, cb in listas]

        def forma(P, t, k=k):
            caida = np.clip(-P[:, 2] / alto, 0, 1); x = P[:, 0] / w * 2; f = np.where(P[:, 1] >= 0, 1.0, -0.7)
            P[:, 1] += f * (ondas * caida ** 1.25 * (0.62 + 0.62 * np.sin(x * 3.6 + sem) + 0.38 * np.sin(x * 6.9 + sem * 2.1)) - 0.004 * caida * (1 - caida))
            P[:, 0] *= 1 - 0.030 * caida * (1 - 0.6 * caida); P[:, 0] += 0.004 * np.sin(caida * 4.2 + sem) * caida
            P[:, 2] += 0.0045 * np.sin(x * 2.4 + sem * 1.3) * caida - 0.0015 * np.abs(x) ** 3
            return P
        tela(o, cam, w * s, g, mat, c, nx=nx, bandas=ban, forma=forma)


# ── Almohadas ───────────────────────────────────────────────────────────────────────────────────────────────
def almohada(o, w, h, g, c, mat="lino_cama", nu=12, nv=9, sem=0, hunde=0.0, ceja=0.0, vivo=None, mat_vivo="textil", r_vivo=0.0042, lleno=3.4, meta=0.030, base=0.10, franjas=()):
    """Almohada o cojín PARADO (ancho X, alto Z, frente +Y): dos telas cosidas en la orilla que se inflan rápido y quedan llenas,
    pesadas abajo, con los costados un poco metidos, las esquinas romas y las arrugas que nacen en las esquinas. `hunde` = golpe
    de mano arriba (0.1 apenas, 0.5 marcado). `franjas` = [(a0, a1, color), …] en |a| 0..1: listones verticales a los dos lados. `ceja` = holán plano alrededor (funda Oxford). `vivo` = cordón exacto en la costura."""
    if o.fino:
        nu, nv = nu + 5, nv + 4
    es = lambda n: np.sin(np.linspace(-1, 1, n + 1) * PI / 2 * 0.80) / math.sin(PI / 2 * 0.80)
    us, vs = es(nu), es(nv)
    if franjas:                                                    # una columna a cada lado del cambio de color: la franja sale nítida
        k = [s * (q + d) for a0, a1, _ in franjas for q in (a0, a1) for d in (-0.002, 0.002) for s in (-1, 1)]
        us = np.array(sorted([q for q in us if min(abs(q - t) for t in k) > 0.018 or abs(q) > 0.999] + k))
    nu = len(us) - 1; wi, hi = w - 2 * ceja, h - 2 * ceja

    def orilla(a, b):                                              # (a, b) en −1..1 → dónde cae ese punto de la tela, ya cosida
        ro = 1 - 0.045 * (a * a * b * b) ** 2.2                    # esquina roma
        x = a * wi / 2 * (1 - meta * (1 - b * b)) * ro; z = b * hi / 2 * (1 - meta * 1.25 * (1 - a * a)) * ro
        z -= hunde * hi * 0.17 * math.exp(-(a / 0.46) ** 2) * max(0.0, (b + 0.5) / 1.5) ** 1.6
        x *= 1 + base * 0.10 * (1 - b)
        return x, z + h / 2

    tinte = lambda a: next((color(cf) for a0, a1, cf in franjas if a0 < abs(a) < a1), color(c))
    for s in (1, -1):
        def cara(a, b, s=s):                                       # el punto de la tela inflada, de este lado
            x, z = orilla(a, b)
            e = ((1 - abs(a) ** lleno) * (1 - abs(b) ** lleno)) ** 0.60
            qa, qb = 1 - abs(a), 1 - abs(b); d2 = qa * qa + qb * qb
            esq = math.sin(math.atan2(qb, qa + 1e-6) * 9.5 + sem * 1.7 + (a > 0) * 2.1 + (b > 0) * 1.3 + (s > 0) * 0.8) * math.exp(-d2 * 4.2) * 0.13 * min(1.0, d2 * 14)
            ond = 0.045 * math.sin(a * 4.4 + sem) * math.sin(b * 3.7 + sem * 2.0 + s)
            hd = hunde * math.exp(-(a / 0.46) ** 2) * max(0.0, (b + 0.25) / 1.25) ** 1.4
            y = s * g / 2 * e * (1 + ond + esq + base * (0.25 - b) - 0.42 * hd)
            return (x, y, z)
        if s > 0:
            orilla.cara = cara
        ia, ib = ([0, *range(nu + 1), nu], [0, *range(nv + 1), nv]) if ceja else (range(nu + 1), range(nv + 1)); P, C = [], []
        for j, q in enumerate(ib):
            for i, p in enumerate(ia):
                x, y, z = cara(us[p], vs[q]); C.append(tinte(us[p]))
                if ceja:                                           # funda Oxford: la tela sigue más allá de la costura y ondea apenas
                    fx, fz = ((i == len(ia) - 1) - (i == 0)), ((j == len(ib) - 1) - (j == 0))
                    if fx or fz:
                        x += fx * ceja; z += fz * ceja; y = 0.0040 * math.sin(p * 1.25 + q * 1.9 + sem) + s * 0.0008
                    elif p in (0, nu) or q in (0, nv):
                        y = s * 0.0010
                P.append((x, y, z))
        n, T = len(ia), []
        for j in range(len(ib) - 1):
            for i in range(n - 1):                                 # la diagonal de cada cuadro sale de la esquina de la almohada: así no queda un pico plano
                a, b, c_, d = j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i
                T += [(a, b, c_), (a, c_, d)] if (i < (n - 1) / 2) == (j < (len(ib) - 1) / 2) else [(a, b, d), (b, c_, d)]
        T = np.array(T)
        o.malla(np.array(P), T if s < 0 else T[:, [0, 2, 1]], mat, np.array(C), 180)
    vuelta = [(a, -1.0) for a in us[:-1]] + [(1.0, b) for b in vs[:-1]] + [(a, 1.0) for a in us[:0:-1]] + [(-1.0, b) for b in vs[:0:-1]]
    bor = [orilla(a, b) for a, b in vuelta]
    if vivo:
        if ceja:
            bor = [(x + (ceja * np.sign(a) if abs(a) > 0.999 else 0), z + (ceja * np.sign(b) if abs(b) > 0.999 else 0)) for (a, b), (x, z) in zip(vuelta, bor)]
        o.tubo([(x, 0.0035 * math.sin(i * 1.15 + sem) if ceja else 0.0, z) for i, (x, z) in enumerate(bor)], r_vivo, mat_vivo, 5 if o.fino else 3, vivo, cerrado=True)
    return orilla


# ── Flores y hojas ──────────────────────────────────────────────────────────────────────────────────────────
def petalo(o, largo, ancho, forma, mat, tinte, nu=2, nv=4, uv=None):
    """Pétalo u hoja que nace en el origen y crece hacia +Y viendo hacia arriba. `forma(u, v)` → (medio ancho relativo 0..1, z) con
    u en −1..1 y v en 0..1; `tinte(u, v)` → color. Una sola cara: los materiales mates se ven por los dos lados."""
    if o.fino:
        nu, nv = nu * 2, nv + 3
    P, C = [], []
    for v in 1 - (1 - np.linspace(0, 1, nv + 1)) ** 1.4:           # más hileras hacia la punta, que es donde se redondea
        for u in np.linspace(-1, 1, nu + 1):
            a, z = forma(u, v); P.append((u * a * ancho / 2, largo * v, z)); C.append(color(tinte(u, v)))
    o.malla(np.array(P), _malla_rejilla(nv + 1, nu + 1), mat, np.array(C), 180, uv)


# ── Remates ─────────────────────────────────────────────────────────────────────────────────────────────────
def borla(o, largo, r, mat, c, c2=None, hilos=7):
    """Borla que cuelga de z = 0 hacia abajo: cabeza amarrada y falda acanalada, un surco por mechón; en la fina, la punta
    despareja y unos cuantos hilos que se escapan."""
    c2 = mezcla(c, "#000000", 0.25) if c2 is None else c2; n = 11 if o.fino else 5; hondo = mezcla(c, "#000000", 0.42)
    o.revolucion(ralo(o, [(r * 0.60, -r * 1.75), (r * 0.55, -r * 1.45), (r * 0.80, -r * 0.95), (r * 0.72, -r * 0.30), (r * 0.40, -r * 0.05), (0, 0)], 4), mat, 10 if o.fino else 6, c, suave=80)
    with o.en(0, 0, -r * 1.72):
        o.cilindro(r * 0.66, r * 0.34, mat, 10 if o.fino else 6, c2, tapa=False)
    P, C = [], []; Z = ((r * 0.62, -r * 1.70), (r * 0.92, -largo * 0.52), (r * 1.02, -largo * 0.80), (r * 0.97, -largo)) if o.fino else ((r * 0.62, -r * 1.70), (r * 1.02, -largo * 0.72), (r * 0.97, -largo))
    for k, (q, z) in enumerate(Z):
        for i in range(2 * n):                                     # lomo y surco, y cada mechón baja torciéndose un poco
            a = PI * i / n + 0.22 * k; s = i % 2; e = q * (1 - (0.17 if o.fino else 0.22) * s); P.append((e * math.cos(a), e * math.sin(a), z + (k == len(Z) - 1) * largo * (0.035 * math.sin(i * 2.3) + 0.05 * s))); C.append(mezcla(c, hondo, 0.75) if s else mezcla(c, "#ffffff", 0.07 * ((i // 2) % 3)))
    m = len(P); P.append((0, 0, -largo * 0.93)); C.append(hondo); u = m - 2 * n
    o.malla(np.array(P), np.vstack([_malla_rejilla(len(Z), 2 * n, True)[:, [0, 2, 1]], [(m, u + (i + 1) % (2 * n), u + i) for i in range(2 * n)]]), mat, np.array([color(q) for q in C]), 70)
    if o.fino:
        for i in range(hilos + 2):
            a = i * 2.4; k = 0.80 + 0.20 * math.sin(i * 5.1)
            o.tubo([(r * k * math.cos(a), r * k * math.sin(a), -largo * 0.93), (r * k * 1.10 * math.cos(a + 0.1), r * k * 1.10 * math.sin(a + 0.1), -largo * (1.02 + 0.035 * math.sin(i * 3)))], r * 0.055, mat, 3, mezcla(c, "#ffffff", 0.12 * (i % 3)), tapas=False)


def redondo(o, perfil, mat, seg, c=None, trama=0.045, **k):
    """Como `revolucion`, pero la trama da la vuelta completa y cierra exacta: sin la costura que deja proyectarla de frente y de
    lado. Para canastos, macetas y piedra torneada (`trama` = metros que mide un cuadro del dibujo)."""
    q = np.asarray(perfil, float); alto = np.linalg.norm(np.diff(q, axis=0), axis=1).sum(); vuelta = max(1, round(2 * PI * q[:, 0].max() / trama)) * trama
    n = len(o.partes[mat]["UV"]) if mat in o.partes else 0
    o.revolucion(perfil, mat, seg, c, uv=(0, 0, 1, 1), **k)
    for i in range(n, len(o.partes[mat]["UV"])):
        o.partes[mat]["UV"][i] = o.partes[mat]["UV"][i] * [vuelta, alto]


def ralo(o, perfil, *quita):
    """El mismo perfil con menos puntos en la versión normal: `quita` = los que sólo se notan de cerca."""
    return perfil if o.fino else [p for i, p in enumerate(perfil) if i not in quita]


def lofta(o, anillos, mat, c, suave=60, tapas=(True, True), cierra=True):
    """Piel que pasa por una fila de contornos del mismo número de puntos (tubos de pasta, bolsas, maletas, cascos): cada
    anillo es una lista de (x, y, z). `c` = un color o uno por anillo. Los contornos van en sentido antihorario vistos desde
    donde avanza la fila; `tapas` cierra el principio y el final."""
    A = [np.asarray(a, float) for a in anillos]; n = len(A[0]); P = np.vstack(A); T = np.array(_malla_rejilla(len(A), n, cierra)[:, [0, 2, 1]]); cen = np.array([a.mean(0) for a in A])
    if cierra:                                                     # hacia afuera de su eje, venga como venga el contorno
        q = T[:, 0] // n; nn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); T = T if (nn * (P[T].mean(1) - cen[q])).sum() > 0 else T[:, [0, 2, 1]]
    C = np.vstack([np.tile(color(q), (n, 1)) for q in c]) if isinstance(c, (list, tuple)) and len(c) == len(A) and not isinstance(c[0], (int, float)) else np.tile(color(c), (len(P), 1))
    for k, v, si in ((0, 1, tapas[0]), (len(A) - 1, len(A) - 2, tapas[1])):
        if si:
            i0 = len(P); Q = np.array([(i0, i0 + i, i0 + i + 1) for i in range(1, n - 1)]); P = np.vstack([P, A[k]]); C = np.vstack([C, C[k * n:(k + 1) * n]]); d = cen[k] - cen[v]
            d = d if np.linalg.norm(d) > 1e-7 else (cen[-1] - cen[0]) * (1 if k else -1); nn = np.cross(P[Q[:, 1]] - P[Q[:, 0]], P[Q[:, 2]] - P[Q[:, 0]]).sum(0); T = np.vstack([T, Q if nn @ d > 0 else Q[:, [0, 2, 1]]])
    o.malla(P, T, mat, C, suave)


def crin(o, rx, ry, z0, z1, n, claro, oscuro, abre=0.17, mat="mate", px=0.55, py=0.75, hondo=0.0014, mata=0.42):
    """Cerdas de un cepillo: un solo cuerpo de mechones claros y oscuros, que en la punta (z1) se abren y quedan disparejos."""
    P, C = [], []; d = 1 if z1 > z0 else -1
    if o.fino:                                                     # de cerca son mechones: matas en hileras, cada una abierta en la punta y a su altura
        q = max(min(rx, ry) * mata, math.sqrt(rx * ry / 70)); nx, ny = max(1, round(rx / q)), max(1, round(ry / q)); T = []; T_ = []
        for i in range(-nx, nx + 1):
            for j in range(-ny, ny + 1):
                x, y = (i + 0.5 * (j % 2)) * rx / (nx + 0.35), j * ry / (ny + 0.35)
                if abs(x / rx) ** 3 + abs(y / ry) ** 3 > 1.02:
                    continue
                g = 0.5 + 0.5 * math.sin(i * 12.9 + j * 78.2); b = min(rx / (nx + 0.35), ry / (ny + 0.35)) * 0.46; k = len(P); zf = z1 - d * abs(z1 - z0) * 0.10 * g; m = 5
                for t, w in ((0.0, 0.62), (1.0, 1.25)):
                    for a in range(m):
                        an = 2 * PI * a / m + g * 6; P.append((x * (1 + abre * t) + b * w * math.cos(an), y * (1 + abre * t * rx / ry * 0.6) + b * w * math.sin(an), z0 + (zf - z0) * t - d * t * abs(z1 - z0) * 0.05 * (a % 2))); C.append(mezcla(mezcla(oscuro, claro, 0.35 * g), claro, t * (0.70 + 0.30 * g)))
                P.append((x * (1 + abre), y * (1 + abre * rx / ry * 0.6), zf - d * abs(z1 - z0) * 0.10)); C.append(mezcla(oscuro, claro, 0.45))
                for a in range(m):
                    e = (a + 1) % m; T += [(k + a, k + e, k + m + e), (k + a, k + m + e, k + m + a), (k + m + a, k + m + e, k + 2 * m)]
        T = np.array(T); o.malla(np.array(P), T if d > 0 else T[:, [0, 2, 1]], mat, np.array([color(q) for q in C]), 60)
        return
    for t in (0.0, 0.55, 1.0):
        k = 1 + abre * t
        for i in range(n):
            a = 2 * PI * i / n; r = hondo * (i % 2) * (0.4 + t)
            P.append(((rx * k - r) * math.copysign(abs(math.cos(a)) ** px, math.cos(a)), (ry * (1 + (k - 1) * rx / ry) - r) * math.copysign(abs(math.sin(a)) ** py, math.sin(a)), z0 + (z1 - z0) * t - d * (0.022 * abs(z1 - z0) * ((i * 7) % 3) if t == 1 else 0)))
            C.append(mezcla((oscuro, claro)[i % 2], claro, 0.80 * (t == 1)))
    T = _malla_rejilla(3, n, True); T = T if d < 0 else T[:, [0, 2, 1]]; P.append((0, 0, z1 - d * 0.0006)); C.append(mezcla(oscuro, claro, 0.62))
    cap = [(3 * n, 2 * n + i, 2 * n + (i + 1) % n) if d > 0 else (3 * n, 2 * n + (i + 1) % n, 2 * n + i) for i in range(n)]
    o.malla(np.array(P), np.vstack([T, cap]), mat, np.array(C), 45)


def pespunte(o, pts, c, r=0.0007, paso=0.0075, mat="textil", luz=0.55):
    """Puntadas a lo largo de una poligonal 3D. Sólo se cosen en la versión fina: de lejos no se verían."""
    if not o.fino:
        return
    q = np.asarray(pts, float); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    n = max(1, int(L[-1] / paso / 1.5))
    en = lambda s: np.array([np.interp(s, L, q[:, k]) for k in range(3)])
    P, T = [], []
    for i in range(n):
        a, b = en((i + 0.5 - luz / 2) * L[-1] / n), en((i + 0.5 + luz / 2) * L[-1] / n); d = b - a; d /= max(np.linalg.norm(d), 1e-9)
        u = np.cross(d, (0.13, 0.27, 0.95)); u /= max(np.linalg.norm(u), 1e-9); v = np.cross(d, u); k = len(P)
        P += [a + u * r, a - u * r * 0.5 + v * r * 0.87, a - u * r * 0.5 - v * r * 0.87, b + u * r, b - u * r * 0.5 + v * r * 0.87, b - u * r * 0.5 - v * r * 0.87]
        T += [(k, k + 1, k + 4), (k, k + 4, k + 3), (k + 1, k + 2, k + 5), (k + 1, k + 5, k + 4), (k + 2, k, k + 3), (k + 2, k + 3, k + 5)]
    o.malla(np.array(P), np.array(T), mat, c, 180)


def bordado(o, en, r, c, mat="textil", hilo=0.0008):
    """El volcán de la isla a punto de realce: aro, laderas rellenas en puntada diagonal y dos olas. `en(x, z)` dice dónde cae cada
    punto sobre la tela (en metros desde el centro). Sólo en la versión fina."""
    if not o.fino:
        return
    o.tubo([en(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, 2 * PI, 21)[:-1]], hilo, mat, 3, c, cerrado=True)
    for i in range(11):                                            # las laderas: once puntadas, más altas al centro
        x = (i / 10 - 0.5) * 1.06 * r; alto = min(0.46, 0.52 - abs(x) / r) * r * 1.35
        o.tubo([en(x - 0.04 * r, -0.16 * r), en(x + 0.04 * r, -0.16 * r + max(0.05 * r, alto))], hilo * 1.15, mat, 3, c, tapas=False)
    for k in (0, 1):
        o.tubo([en(x * r, (-0.36 - 0.20 * k + 0.055 * math.sin(x * 9 + k)) * r) for x in np.linspace(-0.62 + 0.14 * k, 0.62 - 0.14 * k, 9)], hilo, mat, 3, c, tapas=False)


def grava(o, r, z, n=26, claro="#cfc4ae", oscuro="#8d8270", hueco=0.0, sem=0, d=0.011):
    """Piedritas sobre la tierra de una maceta. Sólo en la versión fina."""
    if not o.fino:
        return
    g = np.random.default_rng(40 + sem)
    for i in range(n):
        a, q = i * 2.39996, hueco + (r - hueco) * math.sqrt((i + 0.5) / n); k = d * g.uniform(0.65, 1.25)
        with o.en(q * math.cos(a), q * math.sin(a), z + k * 0.12, rz=g.uniform(0, 180)):
            o.esfera(k, "mate", 6, 4, mezcla(oscuro, claro, g.random()), sx=g.uniform(0.8, 1.2), sy=g.uniform(0.6, 0.9), sz=0.55)


def flecos(o, a, b, n, largo, c, r=0.0022, mat="textil", cae=(0, 0, -1), sem=0, nudo=True, tupido=False):
    """Hilera de `n` flecos torcidos entre los puntos a y b, que caen hacia `cae`, cada uno con su nudo. `tupido` = hebras juntas, sin
    nudo: de lejos es una sola tira peinada de orilla despareja; de cerca, hebra por hebra."""
    a, b, d = np.array(a, float), np.array(b, float), np.array(cae, float); lado = (b - a) / max(np.linalg.norm(b - a), 1e-9)
    if tupido:
        cl, os_ = color(mezcla(c, "#ffffff", 0.16)), color(mezcla(c, "#000000", 0.16)); fuera = np.cross(lado, d); m = n * 3 if o.fino else n
        if o.fino:
            for i in range(m):
                p = a + (b - a) * (i + 0.5) / m; k = largo * (0.93 + 0.09 * math.sin(i * 2.7 + sem)); w = lado * 0.10 * k * math.sin(i * 1.3 + sem) + fuera * 0.05 * k * math.sin(i * 2.1)
                o.tubo([p, p + d * k * 0.45 + w * 0.3, p + d * k + w], [r, r * 0.95, r * 0.55], mat, 3, mezcla(c, "#000000" if i % 3 else "#ffffff", 0.05 + 0.13 * abs(math.sin(i * 4.3))), tapas=False)
            return
        P, C = [], []
        for i in range(m + 1):
            q = a + (b - a) * i / m; k = largo * ((0.88, 1.0)[i % 2] + 0.05 * math.sin(i * 2.7 + sem)); P += [q, q + d * k + lado * 0.0012 * math.sin(i * 1.9)]; C += [(cl, os_)[i % 2]] * 2
        o.malla(np.array(P), _malla_rejilla(m + 1, 2), mat, np.array(C), 180)
        return
    for i in range(n):
        p = a + (b - a) * (i + 0.5) / n; k = largo * (0.90 + 0.13 * math.sin(i * 2.7 + sem)); m = lado * 0.10 * k * math.sin(i * 1.9 + sem)
        if nudo and o.fino:
            o.tubo([p, p + d * k * 0.13, p + d * k * 0.20, p + d * k * 0.28], [r * 0.75, r * 0.8, r * 1.6, r * 0.8], mat, 4, c, tapas=False)
            for e in (-1, 0, 1):                                   # del nudo salen tres hebras que se abren y no miden igual
                h = k * (1 + 0.07 * math.sin(i * 3.1 + e * 2)); o.tubo([p + d * k * 0.25, p + d * k * 0.55 + m * 0.4 + lado * r * 0.9 * e, p + d * h + m + lado * r * (1.7 * e + 0.5 * math.sin(i * 2.3 + e))], [r * 0.55, r * 0.62, r * 0.42], mat, 3, mezcla(c, "#000000", 0.10 * (e == 0) + 0.05 * (i % 2)), tapas=False)
        else:
            o.tubo([p, p + d * k * 0.2, p + d * k + m], [r * 0.8, r * 1.5, r * 1.3], mat, 3, c, tapas=False)


# ── Prendas colgadas ────────────────────────────────────────────────────────────────────────────────────────
class Prenda:
    """Cuerpo de una prenda en su gancho: hombros caídos, cuello, frente abierto o cerrado, vuelo y pliegues. Origen en la barra
    (z = 0), va en el plano XZ con el frente hacia +Y. `medio(v)` y `fondo(v)` = medio ancho y medio grueso a cada altura
    (v = 0 hombro, 1 dobladillo). `escote(v)` = medio ancho de la abertura del frente (0 = cerrada). `frente(x, v, sale)` da un
    punto de la tela, para coser encima bolsas, botones, cinturón y solapas sin que floten."""

    def __init__(self, medio, fondo, largo, z0=-0.079, hombro=0.070, cuello=0.062, escote=None, pliegues=4, hondo=0.010, sem=0, baja=0.0):
        self.medio, self.fondo, self.largo, self.z0, self.hombro, self.cuello, self.sem = medio, fondo, largo, z0, hombro, cuello, sem
        self.escote, self.pliegues, self.hondo, self.baja = escote or (lambda v: 0.0), pliegues, hondo, baja

    def punto(self, x, v, lado=1.0, sale=0.0):
        """x en metros sobre el ancho; lado = +1 frente, −1 espalda."""
        w = self.medio(v); t = min(1.0, abs(x) / w); a = x / w
        nace = min(1.0, v / 0.10); d = self.fondo(v) * (0.22 + 0.78 * nace ** 0.7) * (1 - t ** 2.6) ** 0.55
        ola = self.hondo * v ** 1.15 * (math.sin(a * PI * self.pliegues / 2 + lado * 0.9 + self.sem) + 0.45 * math.sin(a * PI * self.pliegues + 1.3 * self.sem + lado))
        y = lado * (d + ola * (1 - t ** 6) + sale)
        cae = self.hombro * min(1.0, max(0.0, abs(x) - self.cuello) / max(1e-6, w - self.cuello)) ** 1.15 * (1 - v)
        nuca = (0.012 if lado < 0 else self.baja) * max(0.0, 1 - (abs(x) / self.cuello) ** 2) * max(0.0, 1 - v * 6)
        return np.array([x, y, self.z0 - cae - nuca - self.largo * v - 0.006 * v * math.sin(a * 4 + self.sem)])

    def frente(self, x, v, sale=0.0):
        return self.punto(x, v, 1.0, sale)

    def cuerpo(self, o, mat, c, nu=9, nv=11, forro=None, filas=None):
        """Las dos hojas del frente y la espalda, en una sola tela abierta por el escote."""
        if o.fino:
            nu, nv = nu + 4, nv + 5
        vs = np.linspace(0, 1, nv + 1) ** 1.12; P = []
        if filas:                                                  # filas puestas a mano (donde ciñe un cinturón); en la fina, una más entre cada dos
            vs = np.array(filas) if not o.fino else np.unique(np.concatenate([filas, [(a + b) / 2 for a, b in zip(filas, filas[1:]) if b - a > 0.035]]))
        su = np.sin(np.linspace(0, 1, nu + 1) * PI / 2)            # más puntos hacia el costado
        sb = np.sin(np.linspace(-1, 1, 2 * nu - 1) * PI / 2)
        for v in vs:
            w, e = self.medio(v), self.escote(v)
            P += [self.punto(e + (w - e) * s, v, 1.0) for s in su] + [self.punto(w * s, v, -1.0) for s in sb[-2:0:-1]] + [self.punto(-e - (w - e) * s, v, 1.0) for s in su[::-1]]
        n = len(P) // len(vs)
        o.malla(np.array(P), _malla_rejilla(len(vs), n), mat, c, 180)
        self._n = n
        if self.hombro > 0:                                        # el lomo del hombro: la tela pasa por encima del gancho, del frente a la espalda
            k = 7 if o.fino else 4; F = np.linspace(self.cuello * 0.80, self.medio(0.0) * 0.999, k)
            for s in (-1, 1):
                Q = []
                for x in F:
                    a, b = self.punto(s * x, 0.0, 1), self.punto(s * x, 0.0, -1); y = a[1]; a = self.punto(s * x, 0.004, 1); b = self.punto(s * x, 0.004, -1); b[2] = min(b[2], a[2]) if x < self.cuello else b[2]
                    Q += [a, (a + b) / 2 + [0, 0, 0.0035 + 0.22 * y], b]
                T = _malla_rejilla(k, 3); o.malla(np.array(Q), T if s < 0 else T[:, [0, 2, 1]], mat, c, 180)
                if o.fino:
                    pespunte(o, [q + [0, 0.0006, 0.0010] for q in Q[0::3]], mezcla(c, "#5a5040", 0.25), r=0.0005, paso=0.0055, mat=mat)
        if not o.ligero:                                           # dobladillo: la tela da la vuelta hacia adentro
            fin = np.array(P[-n:]); cen = np.array([0, 0, 0.0]); ad = fin * np.array([0.965, 0.80, 1.0]) + np.array([0, 0, 0.018])
            o.malla(np.vstack([fin, ad]), _malla_rejilla(2, n), mat, mezcla(c, "#2a241c", 0.30), 180)

    def parche(self, o, x0, x1, v0, v1, mat, c, sale=0.005, nu=2, nv=2, tapa=True):
        """Pieza cosida sobre el frente (bolsa, tapeta, pechera), con canto: sigue la tela de abajo."""
        if o.fino:
            nu, nv = nu * 2 if nu > 1 else 1, nv + 2
        us, vs = np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1); P = []
        for j, v in enumerate([v0, *(v0 + (v1 - v0) * vs), v1]):
            for i, u in enumerate([0.0, *us, 1.0]):
                hundido = j in (0, nv + 2) or i in (0, nu + 2)
                P.append(self.frente(x0 + (x1 - x0) * u, v, 0.0006 if hundido else sale))
        n = nu + 3; T = _malla_rejilla(nv + 3, n)
        o.malla(np.array(P), T if x1 > x0 else T[:, [0, 2, 1]], mat, c, 70)

    def linea(self, x, v0, v1, n=6, sale=0.004):
        return [self.frente(x(v) if callable(x) else x, v, sale) for v in np.linspace(v0, v1, n + 1)]


def manga(o, pr, lado, largo, r, mat, c, abre=0.075, puno=None, sale=0.012, nz=6, seg=9, dobla=0.0, plano=0.52):
    """Manga que sale del hombro de la prenda `pr` (Prenda) y cae a su lado, aplastada, con el quiebre del codo. `r` = (arriba, abajo)."""
    w = pr.medio(0.0); r0, r1 = r; k = r0 * 0.66; x0, z0 = w - k, pr.z0 - pr.hombro - k      # la boca de la manga nace pegada al hombro y lo sigue hacia abajo
    p = curva([(lado * x0, 0, z0), (lado * (x0 + r0 * 0.50), 0.0, z0 - r0 * 0.62), (lado * (x0 + r0 * 0.70 + abre * 0.35), sale * 0.3, z0 - largo * 0.34),
               (lado * (x0 + r0 * 0.70 + abre * 0.72), sale, z0 - largo * 0.66), (lado * (x0 + r0 * 0.70 + abre), sale * 1.5 + dobla, z0 - largo)], 3 if o.fino else 2)
    n = len(p); t = np.linspace(0, 1, n)
    rs = [(r0 * 0.90 + (r0 * 0.10) * min(1, q / 0.18)) * (1 - q) + (r1 * q) + 0.0035 * math.sin(q * 15 + lado + pr.sem) * q for q in t]
    o.tubo(p, rs, mat, seg, c, aplasta=plano, tapas=False)
    d = np.array(p[-1]) - np.array(p[-2]); d /= np.linalg.norm(d); q = np.array(p[-1]); rb = rs[-1]
    if puno is not None:
        an = 0.060
        o.tubo([q - d * an, q - d * an * 0.96, q - d * 0.004, q + d * 0.003, q - d * 0.012], [rb * 0.98, rb * 1.16, rb * 1.20, rb * 1.06, rb * 0.90], mat, seg, puno, aplasta=plano + 0.05, tapas=False)
    o.tubo([q, q - d * 0.05], [rb * 0.94, rb * 0.80], mat, seg, mezcla(c, "#2a241c", 0.40), aplasta=plano, tapas=False, suave=180)
    return p


def cuello(o, pr, mat, c, alto=0.034, pico=0.062, abre=0.010, n=8):
    """Cuello de camisa: pie parado, la vuelta hacia afuera y sus dos picos al frente. Una sola tira de tela alrededor de la nuca."""
    if o.fino:
        n = int(n * 1.8)
    rx, ry, F = pr.cuello + 0.002, 0.040, []
    for i in range(n + 1):
        t = i / n; a = math.radians(90 - 8 - (344) * t); f = abs(2 * t - 1)       # del frente, por la espalda, al frente
        x, y = rx * math.cos(a), ry * math.sin(a) + 0.002; s = 1 if x > 0 else -1; p = max(0.0, (f - 0.62) / 0.38) ** 1.6
        x += s * abre * p; zb = pr.z0 - 0.012 - (pr.baja * 0.8 + 0.006) * p
        F.append([(x * 0.97, y * 0.95, zb), (x, y, zb + alto * (1 - 0.45 * p)), (x * 1.06 + s * 0.004 * p, y * 1.10 + 0.004 * p, zb + alto * (0.93 - 0.50 * p)),
                  (x * (1.20 + 0.10 * (1 - p)) + s * (0.026 * p), y * 1.28 + 0.007 * p, zb - 0.004 - pico * 0.72 * p + 0.004 * (1 - p)), (x * 1.18 + s * 0.024 * p, y * 1.22 + 0.004 * p, zb - 0.003 - pico * 0.70 * p + 0.004 * (1 - p))])
    P = np.array([q for r in F for q in r])
    o.malla(P, _malla_rejilla(n + 1, 5)[:, [0, 2, 1]], mat, c, 75)
    return F


def solapa(o, pr, v1, ancho, mat, c, n=9, grueso=0.007):
    """Cuello chal: una sola tira que baja por un lado del escote, rodea la nuca y baja por el otro, doblada hacia afuera."""
    if o.fino:
        n = int(n * 1.7)
    E = []
    for v in np.linspace(v1, 0.0, n + 1):                          # lado derecho, de abajo hacia el hombro
        k = min(1.0, (v1 - v) / v1 * 3.0); W = ancho * (0.42 + 0.58 * k ** 0.8) * (1 - 0.18 * max(0, 1 - v / v1 * 3))
        e = max(pr.escote(v), 0.0); a = pr.frente(e - 0.004, v, 0.001); b = pr.frente(e + 0.004, v, grueso * 1.6); m = pr.frente(e + W * 0.55, v, grueso * 1.35); f = pr.frente(e + W, v, grueso * 0.8); g_ = pr.frente(e + W - 0.003, v, 0.0004)
        E.append([a, b, m, f, g_])
    nu = 5 if o.fino else 3; top = E[-1]; N = []
    for i in range(1, nu + 1):                                     # la nuca: sube, pasa por atrás del cuello
        t = PI / 2 * i / nu; cx = pr.cuello
        fila = []
        for q, (dx, up) in zip(top, ((-0.004, 0.0), (0.0, 0.020), (0.014, 0.014), (0.022, -0.022), (0.018, -0.026))):
            xe = (cx + dx) * math.cos(t); ye = -(0.034 + max(0, dx) * 0.9) * math.sin(t); z = pr.z0 + up * math.sin(t) + (q[2] - pr.z0) * math.cos(t) - 0.006 * math.sin(t)
            fila.append(np.array([xe, ye + q[1] * math.cos(t), z]))
        N.append(fila)
    medio = E + N; espejo = [[np.array([-q[0], q[1], q[2]]) for q in f] for f in medio[:-1]][::-1]
    R = medio + espejo; P = np.array([q for f in R for q in f])
    o.malla(P, _malla_rejilla(len(R), 5)[:, [0, 2, 1]], mat, c, 180)


def cinto(o, pr, v, alto, mat, c, sale=0.006, n=16, suelta=0.0):
    """Cinturón de tela: abraza a la prenda a la altura v, por delante y por atrás."""
    if o.fino:
        n = int(n * 1.6)
    dv = alto / pr.largo; F = []
    for i in range(n):
        a = 2 * PI * i / n; w = pr.medio(v); x = w * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a)); lado = 1.0 if math.sin(a) >= 0 else -1.0
        fila = []
        for q, s in ((0.0, 0.001), (0.10, sale), (0.90, sale), (1.0, 0.001)):
            p = pr.punto(x * 0.999, v + dv * q, lado, s); p[0] += math.copysign(s, x) * abs(math.cos(a)) ** 4
            fila.append(p)
        F.append(fila)
    P = np.array([F[i][k] for k in range(4) for i in range(n)])
    o.malla(P, _malla_rejilla(4, n, True), mat, c, 180)
