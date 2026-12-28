# RLR · Isla La Encantada — Ricardo López Reyero
# El taller: lienzos, ruido, color y, sobre todo, el pincel. Cada pincelada sigue la forma de lo que pinta, lleva cerdas,
# se va quedando seca y deja relieve (el relieve viaja en el canal alfa del cuadro y el mundo lo ilumina de verdad).
import math
import cv2
import numpy as np
from numba import njit

_RLR = "Ricardo López Reyero"


# ── Color y ruido ─────────────────────────────────────────
def hx(s):
    s = s.lstrip("#")
    return np.array([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


PALETAS = {
    "atardecer": "1b2238 5a3a5c b5485a e8804f f6bd6b fbe6c2", "laguna": "06303c 0c5b66 1f8f93 6cc4b8 cfe9dc f4efe0",
    "arena": "5b4636 8c6f52 b99a73 d9c19b ece0c8 faf5ea", "noche": "060a18 101c3a 1f3a68 41679b 9db8cf ecd9a4",
    "coral": "3b1f2b 8a2f3c d85a4a f08a6a f7bfa2 fbeee2", "selva": "0c1a12 1c3b26 3a6b3a 7a9a4a c3c77e efe9cd",
    "ceniza": "141416 34353a 63656b 9a9b9d cfcdc8 f3f0ea", "cobre": "1d1512 4a2a1c 8a4a2a c07a45 dcb184 f3e4cf",
    "porcelana": "16305c 2f5a94 7ea3c9 bcd0e0 e6ecee fbfaf5", "cacao": "211512 43291f 6e4632 a07a5c cdb59a f1e8dc",
    "bugambilia": "2a1030 6a1b52 b02a6c dd6a94 f0b6c0 fbeeea", "jade": "0e2422 1f4a44 3f7a6c 86ab97 c9d6c0 f3f0e2",
    "ocre": "2b1d10 6b4418 b0731f dba33c f0cf86 fbf1d8", "perla": "6f6a66 9b958f c2bcb4 dcd7cf ece8e1 f9f7f2",
}


def paleta(n):
    return np.stack([hx(c) for c in PALETAS[n].split()])


def rampa(pal, t):
    """Color suave de una paleta (N×3) en t ∈ 0..1."""
    t = np.nan_to_num(np.clip(t, 0, 1)) * (len(pal) - 1)
    i = np.minimum(t.astype(np.int32), len(pal) - 2)
    f = (t - i)[..., None]
    f = f * f * (3 - 2 * f)
    return (pal[i] * (1 - f) + pal[i + 1] * f).astype(np.float32)


def mezcla(a, b, k):
    k = k[..., None] if getattr(k, "ndim", 0) == 2 else k
    return a * (1 - k) + b * k


def paso(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ruido(h, w, celda, r, oct=5, anis=1.0, caida=0.5):
    """fbm 0..1. `celda` = tamaño del grumo mayor en px; `anis` > 1 estira a lo ancho."""
    sal, a, s = np.zeros((h, w), np.float32), 1.0, 0.0
    for _ in range(oct):
        gh, gw = max(2, int(h / celda) + 3), max(2, int(w / (celda * anis)) + 3)
        g = r.random((gh, gw), np.float32)
        ox, oy = r.random() * 0.9, r.random() * 0.9
        X, Y = np.meshgrid(np.arange(w, dtype=np.float32) / (celda * anis) + ox, np.arange(h, dtype=np.float32) / celda + oy)
        sal += a * cv2.remap(g, X, Y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        s += a; a *= caida; celda = max(1.2, celda / 2)
    sal /= s
    return np.clip((sal - sal.mean()) / (sal.std() * 5 + 1e-6) + 0.5, 0, 1)


def malla(h, w):
    """Coordenadas (x a la derecha, y hacia abajo) con el lado corto = 1 y el centro en 0."""
    k = 1 / min(h, w)
    X, Y = np.meshgrid((np.arange(w, dtype=np.float32) - w / 2) * k, (np.arange(h, dtype=np.float32) - h / 2) * k)
    return X, Y


def difumina(a, s):
    return cv2.GaussianBlur(a, (0, 0), s) if s > 0.3 else a


def relieve_luz(alt, k=1.0, az=-2.3):
    """Sombreado de un relieve (luz de arriba a la izquierda), centrado en 1."""
    gx, gy = cv2.Sobel(alt, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(alt, cv2.CV_32F, 0, 1, ksize=3) / 8
    return 1 + k * (gx * math.cos(az) + gy * math.sin(az)) * -1


# ── Soportes ──────────────────────────────────────────────
def lino(h, w, r, paso_px=3.4):
    """Relieve de la tela: urdimbre y trama."""
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    a = 0.5 + 0.5 * np.sin(X * 2 * np.pi / paso_px + 1.2 * ruido(h, w, 60, r, 2)); b = 0.5 + 0.5 * np.sin(Y * 2 * np.pi / paso_px + 1.2 * ruido(h, w, 60, r, 2))
    c = ((np.floor(X / paso_px) + np.floor(Y / paso_px)) % 2)
    return (a * c + b * (1 - c)).astype(np.float32) * (0.75 + 0.25 * ruido(h, w, 5, r, 2))


def papel(h, w, r, base="f3eee2", grano=0.5):
    """Papel de algodón: (color, relieve)."""
    a = ruido(h, w, 7, r, 3) * 0.6 + ruido(h, w, 2.2, r, 2) * 0.4
    n = ruido(h, w, 260, r, 3)
    col = hx(base) * (1 - 0.035 * (n - 0.5)[..., None]) * (1 + 0.03 * (a - 0.5)[..., None])
    return np.clip(col, 0, 1).astype(np.float32), (a * grano).astype(np.float32)


# ── El pincel ─────────────────────────────────────────────
@njit(cache=True, fastmath=True)
def _deja(lien, alt, xs, ys, n, R, col, cerda, seco, opac, cuerpo, canto):
    h, w = alt.shape
    x0 = max(0, int(min(xs[:n].min(), 1e9) - R - 2)); x1 = min(w - 1, int(xs[:n].max() + R + 2))
    y0 = max(0, int(ys[:n].min() - R - 2)); y1 = min(h - 1, int(ys[:n].max() + R + 2))
    L = np.zeros(n)
    for i in range(1, n):
        L[i] = L[i - 1] + math.hypot(xs[i] - xs[i - 1], ys[i] - ys[i - 1])
    tot = L[n - 1] + 1e-6
    nc = len(cerda)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            md = 1e18; lado = 0.0; av = 0.0
            for i in range(n - 1):
                ax = xs[i]; ay = ys[i]; bx = xs[i + 1] - ax; by = ys[i + 1] - ay
                l2 = bx * bx + by * by + 1e-9
                t = ((x - ax) * bx + (y - ay) * by) / l2
                if t < 0: t = 0.0
                elif t > 1: t = 1.0
                dx = x - ax - bx * t; dy = y - ay - by * t; d = dx * dx + dy * dy
                if d < md:
                    md = d; lado = (bx * dy - by * dx) / math.sqrt(l2); av = (L[i] + (L[i + 1] - L[i]) * t) / tot
            d = math.sqrt(md) / R
            if d >= 1.0: continue
            q = (lado / R * 0.5 + 0.5) * (nc - 1)
            if q < 0: q = 0.0
            if q > nc - 1.001: q = nc - 1.001
            k = int(q); c = cerda[k] * (1 - (q - k)) + cerda[k + 1] * (q - k)
            a = (1.0 - d) * R / 1.4
            if a > 1: a = 1.0
            falta = seco * av * av * 1.5 - c * 0.9 + 0.1
            if falta > 0: a *= max(0.0, 1.0 - falta * 5.0)
            a *= opac
            if a <= 0.003: continue
            z = 0.9 + 0.2 * c
            for j in range(3):
                v = col[j] * z
                lien[y, x, j] += ((v if v < 1 else 1.0) - lien[y, x, j]) * a
            borde = canto * math.exp(-((d - 0.86) / 0.10) ** 2)
            fin = canto * 1.3 * math.exp(-((av - 0.97) / 0.05) ** 2) * (1 - d)
            alt[y, x] += (cuerpo * (0.25 + 0.75 * c + borde + fin) + alt[y, x] * 0.35 - alt[y, x]) * a


@njit(cache=True, fastmath=True)
def _capa(ref, lien, alt, ang, R, largo, umbral, paso, sem, seco, opac, cuerpo, canto, varia, gira, conserva):
    np.random.seed(sem)
    h, w = alt.shape
    ny, nx = int(h / paso) + 1, int(w / paso) + 1
    orden = np.random.permutation(ny * nx)
    xs = np.zeros(24); ys = np.zeros(24); cerda = np.zeros(28); col = np.zeros(3)
    cuenta = 0
    for q in orden:
        cy = (q // nx + np.random.random()) * paso; cx = (q % nx + np.random.random()) * paso
        iy = min(h - 1, int(cy)); ix = min(w - 1, int(cx))
        e = abs(ref[iy, ix, 0] - lien[iy, ix, 0]) + abs(ref[iy, ix, 1] - lien[iy, ix, 1]) + abs(ref[iy, ix, 2] - lien[iy, ix, 2])
        if e < umbral: continue
        lum = (np.random.random() - 0.5) * varia
        for j in range(3):
            col[j] = min(1.0, max(0.0, ref[iy, ix, j] * (1 + lum) + (np.random.random() - 0.5) * varia * 0.35))
        n = 0; x = cx; y = cy; a0 = ang[iy, ix] + (np.random.random() - 0.5) * gira
        if np.random.random() < 0.5: a0 += math.pi
        lim = max(2, int(largo * (0.5 + 0.7 * np.random.random())))
        p = R * 0.9
        x -= math.cos(a0) * p * lim * 0.5; y -= math.sin(a0) * p * lim * 0.5
        while n < min(24, lim + 1):
            xs[n] = x; ys[n] = y; n += 1
            iy2 = min(h - 1, max(0, int(y))); ix2 = min(w - 1, max(0, int(x)))
            if conserva > 0 and n > 2:
                d1 = abs(ref[iy2, ix2, 0] - col[0]) + abs(ref[iy2, ix2, 1] - col[1]) + abs(ref[iy2, ix2, 2] - col[2])
                if d1 > conserva: break
            a = ang[iy2, ix2]
            if math.cos(a - a0) < 0: a += math.pi
            dd = math.atan2(math.sin(a - a0), math.cos(a - a0)); a0 += dd * 0.6
            x += math.cos(a0) * p; y += math.sin(a0) * p
        if n < 2: continue
        v = np.random.random()
        for i in range(28):
            v = v * 0.45 + np.random.random() * 0.55; cerda[i] = v
        _deja(lien, alt, xs, ys, n, R * (0.75 + 0.5 * np.random.random()), col, cerda, seco, opac, cuerpo, canto)
        cuenta += 1
    return cuenta


def rumbo_de(ref, s):
    """Dirección de la pincelada: a lo largo de las formas (tensor de estructura suavizado)."""
    g = cv2.cvtColor(ref.astype(np.float32), cv2.COLOR_RGB2GRAY)
    g = difumina(g, max(1.0, s * 0.35))
    gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)
    a, b, c = difumina(gx * gx, s), difumina(gx * gy, s), difumina(gy * gy, s)
    return (0.5 * np.arctan2(2 * b, a - c) + np.pi / 2).astype(np.float32)


def oleo(ref, r, pinceles=(26, 13, 6.5, 3.2), largo=7, umbral=0.10, ang=None, seco=0.55, cuerpo=1.0, canto=0.55, varia=0.16, gira=0.5, fondo=None, opac=0.96, conserva=0.5, cubre=0.95):
    """Pinta `ref` (H×W×3, 0..1) de lo grande a lo fino. Devuelve (color, relieve 0..1)."""
    h, w = ref.shape[:2]
    ref = np.clip(ref, 0, 1).astype(np.float32)
    tela = lino(h, w, r)
    lien = np.repeat((0.9 + 0.1 * tela)[..., None], 3, 2) * (hx(fondo) if fondo else ref.mean((0, 1)))
    lien = lien.astype(np.float32); alt = (tela * 0.10).astype(np.float32)
    for i, R in enumerate(pinceles):
        b = difumina(ref, R * 0.42)
        an = ang if ang is not None else rumbo_de(b, R * 1.4)
        _capa(b, lien, alt, an.astype(np.float32), float(R), float(largo), umbral * (0.0 if i == 0 else 1.0), R * (cubre if i else 0.7), int(r.integers(1 << 30)), seco, opac, cuerpo * (1.0 - 0.12 * i), canto, varia, gira, conserva)
    return np.clip(lien, 0, 1), np.clip(alt / 1.7, 0, 1)


def trazo(lien, alt, pts, R, col, r, seco=0.8, opac=0.95, cuerpo=0.5, canto=0.3):
    """Una sola pincelada gruesa por los puntos dados (px)."""
    pts = np.asarray(pts, np.float64)
    cerda = r.random(28) ** 0.8
    for i in range(1, 28):
        cerda[i] = cerda[i - 1] * 0.45 + cerda[i] * 0.55
    _deja(lien, alt, pts[:, 0].copy(), pts[:, 1].copy(), len(pts), float(R), np.asarray(col, np.float64), cerda, seco, opac, cuerpo, canto)
