# RLR · Isla La Encantada — Ricardo López Reyero
# Las series de la colección: cada función pinta UNA obra original (nada copiado de nadie) y devuelve
# (color H×W×3, relieve H×W, título, técnica). Los temas salen de la propia isla: su mar, su volcán, su selva y su topografía.
import json
import math
import pathlib
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "estudio"))
import alturas as relieve  # noqa: E402
import pincel as P
from pincel import hx, malla, mezcla, oleo, paleta, papel, paso, rampa, ruido, difumina

_RLR = "Ricardo López Reyero"
RAIZ = pathlib.Path(__file__).resolve().parents[2]
WEB = RAIZ / "web/mundo"

# ── Materia prima de la isla ──────────────────────────────
_hojas = None


def hoja(n):
    """Una hoja escaneada del atlas de flora: (color, alfa)."""
    global _hojas
    if _hojas is None:
        im = np.asarray(Image.open(WEB / "tex/flora/hojas.webp").convert("RGBA"), np.float32) / 255
        _hojas = (im, json.loads((WEB / "tex/flora/hojas.json").read_text()))
    im, idx = _hojas
    u, v, a, b = idx[n]
    H, W = im.shape[:2]
    t = im[int(v * H):int((v + b) * H), int(u * W):int((u + a) * W)]
    return t[..., :3], t[..., 3]


def alturas():
    m = json.loads((WEB / "datos/plano.json").read_text())["meta"]
    a = relieve.lee().astype(np.float32).reshape(m["k"], m["k"])
    return a / 65535 * m["hrango"] + m["hmin"]


def pega(lien, alfa, col, a, cx, cy, largo, giro, tinte=None, op=1.0, espejo=False):
    """Coloca un recorte girado y escalado sobre el lienzo; (cx, cy) y largo en px. Devuelve la máscara puesta."""
    H, W = alfa.shape
    if espejo:
        col, a = col[:, ::-1], a[:, ::-1]
    h, w = a.shape
    k = largo / max(h, w)
    M = cv2.getRotationMatrix2D((w / 2, h / 2), giro, k)
    M[0, 2] += cx - w / 2; M[1, 2] += cy - h / 2
    fl = cv2.INTER_AREA if k < 0.7 else cv2.INTER_CUBIC
    c2 = cv2.warpAffine(col * a[..., None], M, (W, H), flags=fl); a2 = np.clip(cv2.warpAffine(a, M, (W, H), flags=fl), 0, 1)
    c2 = np.clip(c2 / np.maximum(a2, 1e-3)[..., None], 0, 1)
    if tinte is not None:
        c2 = np.clip(c2 * tinte, 0, 1)
    q = a2 * op
    lien[:] = mezcla(lien, c2, q); alfa[:] = np.maximum(alfa, a2)
    return a2


def tam(aspecto, lado):
    """aspecto = ancho/alto → (h, w) con el lado mayor = lado."""
    return (lado, int(lado * aspecto)) if aspecto < 1 else (int(lado / aspecto), lado)


# ── Paisajes de referencia (se pintan después) ────────────
def cielo(h, w, pal, r, hz, sol=None, nubes=0.6):
    X, Y = malla(h, w); v = np.arange(h, dtype=np.float32)[:, None] / h * np.ones((1, w), np.float32)
    t = np.clip(v / hz, 0, 1)
    c = rampa(pal, 0.12 + 0.80 * t ** 1.25)
    n = ruido(h, w, min(h, w) * 0.34, r, 5, 2.6); n2 = ruido(h, w, min(h, w) * 0.16, r, 5, 3.6)
    m = paso(0.50, 0.74, n * 0.65 + n2 * 0.35) * nubes * paso(1.02, 0.75, t)
    luz = rampa(pal, np.clip(0.70 + 0.35 * (n2 - 0.4) + 0.2 * t, 0, 1))
    c = mezcla(c, luz, m)
    sombra = np.clip(np.roll(m, -int(h * 0.02), 0) - m, 0, 1)
    c = c * (1 - 0.35 * sombra[..., None])
    if sol:
        d = np.hypot((np.arange(w)[None, :] - sol[0] * w), (np.arange(h)[:, None] - sol[1] * h)) / min(h, w)
        c = c + np.exp(-d / 0.22)[..., None] * (pal[-1] - 0.25) * 0.5
        c = mezcla(c, pal[-1] * 1.0, paso(0.052, 0.046, d))
    return np.clip(c, 0, 1).astype(np.float32)


def mar(c, pal, r, hz, sol=None, olas=1.0):
    """Pinta el mar de la mitad de abajo, reflejando lo que ya hay arriba del horizonte."""
    h, w = c.shape[:2]; y0 = int(h * hz)
    H = h - y0
    if H < 4: return c
    v = np.linspace(0, 1, H, dtype=np.float32)[:, None] * np.ones((1, w), np.float32)
    ref = c[:y0][::-1]
    ref = cv2.resize(ref, (w, H)) if ref.shape[0] else np.ones((H, w, 3), np.float32)
    ondas = np.zeros((H, w), np.float32)
    for k in range(4):
        n = ruido(h, w, 10 + 16 * k, r, 3, 5)[:H]
        ondas += (n - 0.5) * (0.4 + 0.6 * v)
    agua = rampa(pal[:4], np.clip(0.75 - 0.62 * v + ondas * 0.5 * olas, 0, 1))
    m = mezcla(agua, ref, np.clip(0.55 - 0.40 * v + ondas * 0.5, 0, 0.9))
    cresta = paso(0.62, 0.72, ruido(h, w, 26, r, 4, 6)[:H] + 0.10 * v) * (0.15 + 0.6 * v) * olas
    m = mezcla(m, pal[-1], np.clip(cresta, 0, 0.85))
    if sol:
        dx = np.abs(np.arange(w)[None, :] / w - sol[0] + (ruido(h, w, 14, r, 3, 8)[:H] - 0.5) * 0.24 * (0.3 + v))
        cam = np.exp(-dx / (0.035 + 0.10 * v)) * (0.55 + 0.9 * (ruido(h, w, 9, r, 2, 9)[:H] > 0.5))
        m = mezcla(m, pal[-1], np.clip(cam * 0.75, 0, 1))
    c[y0:] = np.clip(m, 0, 1)
    return c


def sierra(c, r, hz, col, alto, rugo=0.5, centro=None, bruma=None):
    h, w = c.shape[:2]; x = np.linspace(0, 1, w)
    p = np.zeros(w)
    for k in range(1, 7):
        p += np.sin(x * 2 * np.pi * k * (0.6 + 0.5 * r.random()) + r.random() * 6.3) / k ** 1.25
    p = (p - p.min()) / (np.ptp(p) + 1e-6)
    if centro is not None:
        p = p * 0.35 + 0.9 * np.exp(-np.abs(x - centro) / 0.17) * (1 - 0.12 * np.exp(-((x - centro) / 0.022) ** 2) * 2)
    p += ruido(4, w, 30, r, 5)[1] * rugo * 0.12
    top = hz - alto * p
    Y = np.arange(h)[:, None] / h
    m = paso(0.0, 0.004, Y - top[None, :]) * (Y < hz)
    n = ruido(h, w, 40, r, 5, 0.7)
    cc = col * (0.72 + 0.55 * n[..., None])
    if bruma is not None:
        cc = mezcla(cc, bruma, paso(0, 1, (Y - top[None, :]) / np.maximum(hz - top[None, :], 0.01)) * 0.75)
    c[:] = mezcla(c, np.clip(cc, 0, 1), m.astype(np.float32))
    return c


def palma(c, r, x, y0, alto, col, incl=0.0, n=13):
    """Palmera dibujada a pincel sobre la referencia (px)."""
    h, w = c.shape[:2]; m = np.zeros((h, w), np.float32)
    pts = [(x + incl * alto * (t ** 1.7), y0 - alto * t) for t in np.linspace(0, 1, 18)]
    for i in range(17):
        cv2.line(m, tuple(int(v * 8) for v in pts[i]), tuple(int(v * 8) for v in pts[i + 1]), 1.0, max(2, int(alto * 0.026 * (1.25 - 0.5 * i / 17))), cv2.LINE_AA, 3)
    cx, cy = pts[-1]
    for k in range(n):
        a = -np.pi / 2 + (k / (n - 1) - 0.5) * 3.9 + (r.random() - 0.5) * 0.30; L = alto * (0.34 + 0.14 * r.random())
        q = [(cx + math.cos(a) * L * t, cy + math.sin(a) * L * t + L * 0.74 * t * t * (0.55 + 0.6 * abs(math.cos(a)))) for t in np.linspace(0, 1, 16)]
        for i in range(1, 16):
            (ax, ay), (bx, by) = q[i - 1], q[i]; t = i / 15
            cv2.line(m, (int(ax * 8), int(ay * 8)), (int(bx * 8), int(by * 8)), 1.0, max(1, int(alto * 0.008)), cv2.LINE_AA, 3)
            d = math.atan2(by - ay, bx - ax); f = L * 0.15 * math.sin(np.pi * min(1, t * 0.92 + 0.08)) ** 0.7
            for s in (-1, 1):
                for u in (0.0, 0.5):
                    px, py = ax + (bx - ax) * u, ay + (by - ay) * u; e = d + s * 0.70
                    cv2.line(m, (int(px * 8), int(py * 8)), (int((px + math.cos(e) * f) * 8), int((py + math.sin(e) * f + f * 0.55) * 8)), 1.0, max(1, int(alto * 0.005)), cv2.LINE_AA, 3)
    c[:] = mezcla(c, col, np.clip(m, 0, 1))
    return c


# ── Series ────────────────────────────────────────────────
PAL_MAR = ["atardecer", "laguna", "noche", "coral", "porcelana", "arena", "ceniza", "bugambilia", "jade", "ocre"]


def marina(i, r, asp, L):
    h, w = tam(asp, L); n = PAL_MAR[i % len(PAL_MAR)]; pal = paleta(n)
    hz = [0.42, 0.55, 0.34, 0.62, 0.48][i % 5]; sol = None if i % 4 == 3 else (0.2 + 0.6 * r.random(), hz * (0.45 + 0.45 * r.random()))
    c = mar(cielo(h, w, pal, r, hz, sol, 0.4 + 0.6 * r.random()), pal, r, hz, sol)
    c, a = oleo(c, r, (L * 0.034, L * 0.017, L * 0.0085, L * 0.0045), largo=8, varia=0.20, cuerpo=1.15)
    t = ["Primera luz", "Laguna quieta", "Marea de medianoche", "El sol se mete al agua", "Mañana azul", "Bajamar", "Antes de la lluvia", "Hora violeta", "Agua verde", "Oro viejo"][i % 10]
    return c, a, t, "Óleo sobre lino"


def isla(i, r, asp, L):
    h, w = tam(asp, L); pal = paleta(["atardecer", "laguna", "jade", "coral", "noche", "ocre", "porcelana", "bugambilia"][i % 8])
    hz = 0.60 + 0.08 * r.random(); sol = (0.15 + 0.7 * r.random(), hz * 0.55); ce = 0.3 + 0.4 * r.random()
    c = cielo(h, w, pal, r, hz, sol, 0.7)
    for k in range(3):
        sierra(c, r, hz, mezcla(pal[3], pal[1], np.float32(k / 2.2)), 0.42 - 0.10 * k, 0.4 + 0.3 * k, ce if k == 0 else None, pal[4])
    mar(c, pal, r, hz, sol, 0.7)
    o = pal[0] * 0.8
    for k in range(2 + i % 3):
        s = -1 if (i + k) % 2 else 1; x = w * (0.5 - s * (0.40 - 0.08 * k + 0.05 * r.random()))
        palma(c, r, x, h * 1.03, h * (0.80 - 0.14 * k) * min(1.0, 1.4 * w / h), o, incl=s * (0.10 + 0.16 * r.random()))
    c, a = oleo(c, r, (L * 0.028, L * 0.013, L * 0.0065, L * 0.0034, L * 0.0022), largo=7, varia=0.18, umbral=0.08)
    return c, a, ["La Encantada", "El volcán al alba", "Dos palmas", "Isla de regreso", "Llegar de noche", "El cráter dormido", "Desde la lancha", "Bruma en la ladera"][i % 8], "Óleo sobre lino"


SELVA = ["monstera", "orejaB", "calatea", "platano", "helecho", "anturio", "hojaPapaya", "fronda", "helechoB", "anturioB"]


def selva(i, r, asp, L):
    h, w = tam(asp, L); pal = paleta(["selva", "jade", "noche", "cobre", "laguna", "bugambilia"][i % 6])
    c = np.ones((h, w, 3), np.float32) * pal[0] * 0.7; c *= 0.7 + 0.6 * ruido(h, w, 200, r)[..., None]
    A = np.zeros((h, w), np.float32); m = min(h, w)
    for k in range(70):
        f = k / 69; n = SELVA[int(r.integers(len(SELVA)))]; col, a = hoja(n)
        g = np.clip(cv2.cvtColor(col, cv2.COLOR_RGB2GRAY) * 1.7, 0, 1)
        t = np.clip(0.10 + 0.55 * f + 0.25 * (r.random() - 0.5), 0, 1)
        cc = np.clip(rampa(pal, np.clip(t * 0.9 + (g - 0.45) * 0.55, 0, 1)) * (0.45 + 0.75 * f), 0, 1)
        x, y = r.random() * w, r.random() * h; som = np.zeros((h, w), np.float32); aux = np.zeros((h, w, 3), np.float32)
        q = m * (0.35 + 0.40 * r.random()) * (1.0 + 0.3 * f); gi = r.random() * 360
        s = pega(aux, som, cc, a, x + m * 0.012, y + m * 0.018, q, gi)
        c *= 1 - 0.45 * difumina(s, m * 0.012)[..., None]
        pega(c, A, cc, a, x, y, q, gi)
    if i % 2 == 0:
        for k in range(5 + int(r.integers(6))):
            flor(c, r, r.random() * w, r.random() * h, m * (0.055 + 0.05 * r.random()), paleta(["coral", "bugambilia", "ocre"][k % 3]), 5)
    c, a = oleo(c, r, (L * 0.022, L * 0.011, L * 0.0055, L * 0.0028), largo=8, varia=0.15, umbral=0.07)
    return c, a, ["Selva adentro", "Verde sobre verde", "La siesta del jaguar", "Donde duerme la lluvia", "Sotobosque", "Hojas grandes"][i % 6], "Óleo sobre lino"


def flor(c, r, x, y, R, pal, n=5, capas=1, abre=1.0, giro=None):
    """Una flor de pétalos anchos con garganta y pistilo, dibujada sobre la referencia."""
    h, w = c.shape[:2]; x0, x1, y0, y1 = max(0, int(x - R * 1.4)), min(w, int(x + R * 1.4)), max(0, int(y - R * 1.4)), min(h, int(y + R * 1.4))
    if x1 - x0 < 3 or y1 - y0 < 3: return
    X, Y = np.meshgrid(np.arange(x0, x1, dtype=np.float32) - x, np.arange(y0, y1, dtype=np.float32) - y)
    sub = c[y0:y1, x0:x1]; g0 = r.random() * 6.28 if giro is None else giro
    ru = ruido(y1 - y0, x1 - x0, max(4, R * 0.25), r, 4)
    for q in range(capas):
        rad = R * (1 - 0.28 * q)
        for k in range(n):
            a0 = g0 + (k + 0.5 * (q % 2)) * 2 * np.pi / n + (r.random() - 0.5) * 0.2
            u = (X * math.cos(a0) + Y * math.sin(a0)) / rad; v = (-X * math.sin(a0) + Y * math.cos(a0)) / rad
            t = np.clip(u, 0, 1); an = 0.62 * (3.6 / n) ** 0.4 * np.clip(np.sin(np.pi * t ** 0.72), 0, 1) ** 0.62 + 0.03 * (ru - 0.5)
            m = paso(0.03, 0.0, np.abs(v) - an) * paso(0.0, 0.03, u) * paso(1.0, 0.97, u + 0.05 * (ru - 0.5))
            nerv = 0.5 + 0.5 * np.sin(v / np.maximum(an, 0.05) * 17); hu = np.abs(v) / np.maximum(an, 0.02)
            t2 = np.clip(0.30 + 0.52 * t + 0.10 * (nerv - 0.5) * (1 - t) - 0.22 * np.exp(-(v / 0.045) ** 2) + 0.16 * hu ** 3 - 0.10 * (v > 0), 0, 1)
            sub[:] *= 1 - 0.35 * (difumina(m, R * 0.05) * (1 - m))[..., None]
            sub[:] = mezcla(sub, rampa(pal, t2), m)
    d = np.hypot(X, Y) / R
    sub[:] = mezcla(sub, pal[0], paso(0.16, 0.05, d) * 0.85)
    a0 = g0 + 0.4
    for k in range(14):
        t = 0.10 + 0.42 * k / 13; px, py = math.cos(a0) * R * t, math.sin(a0) * R * t; e = R * 0.028 * (1 + 0.8 * (k > 8))
        jx, jy = (r.random() - 0.5) * R * 0.08 * (k > 7), (r.random() - 0.5) * R * 0.08 * (k > 7)
        sub[:] = mezcla(sub, hx("f6d77a") if k > 7 else pal[-1], paso(e, e * 0.6, np.hypot(X - px - jx, Y - py - jy)))


def flores(i, r, asp, L):
    h, w = tam(asp, L); m = min(h, w); pal = paleta(["coral", "bugambilia", "ocre", "porcelana", "perla", "atardecer", "jade"][i % 7]); fo = paleta(["selva", "noche", "ceniza", "cacao", "jade"][i % 5])
    c = rampa(fo, 0.05 + 0.35 * ruido(h, w, m * 0.5, r)); A = np.zeros((h, w), np.float32)
    for k in range(16):
        col, a = hoja(["orejaB", "calatea", "monstera", "anturio", "platano"][k % 5]); g = cv2.cvtColor(col, cv2.COLOR_RGB2GRAY)
        pega(c, A, rampa(paleta("selva"), np.clip(0.15 + g * 0.9 + 0.15 * k / 16, 0, 1)) * 0.8, a, r.random() * w, r.random() * h, m * (0.45 + 0.3 * r.random()), r.random() * 360)
    if i % 3 == 0:
        flor(c, r, w * (0.42 + 0.16 * r.random()), h * (0.42 + 0.16 * r.random()), m * 0.56, pal, 5, 1)
    else:
        for k in range(4 + i % 4):
            R = m * (0.32 - 0.03 * k) * (0.85 + 0.3 * r.random())
            flor(c, r, w * (0.15 + 0.7 * r.random()), h * (0.15 + 0.7 * r.random()), R, pal, [5, 6, 8][k % 3], 1 + (k + i) % 3)
    c, a = oleo(c, r, (L * 0.026, L * 0.013, L * 0.0065, L * 0.0032), largo=9, varia=0.12, umbral=0.06, cuerpo=1.2)
    return c, a, ["Hibisco abierto", "Bugambilias", "Flor de un día", "Azul de jardín", "Magnolia", "Fuego manso", "Flor de agua"][i % 7], "Óleo sobre lino"


def espatula(i, r, asp, L):
    h, w = tam(asp, L); m = min(h, w); n = list(P.PALETAS)[(i * 5 + 1) % len(P.PALETAS)]; pal = paleta(n); X, Y = malla(h, w)
    tipo = i % 4
    q = ruido(h, w, m * 0.7, r, 3, 1.8); q2 = ruido(h, w, m * 0.35, r, 3, 2.5)
    if tipo == 0: t = np.clip((Y + 0.5) * 0.9 + (q - 0.5) * 0.9, 0, 1)
    elif tipo == 1: t = np.clip(np.floor((q * 0.7 + q2 * 0.3) * 7) / 6, 0, 1)
    elif tipo == 2: t = np.clip(0.5 + 0.5 * np.sin((X * 0.8 + Y * 0.6 + (q - 0.5) * 1.6) * 5), 0, 1)
    else: t = np.clip(1.15 * np.exp(-np.hypot(X - 0.2 * (r.random() - 0.5), Y * 1.2) / 0.38) + (q2 - 0.5) * 0.6, 0, 1)
    c = rampa(pal, t)
    ac = paleta(["coral", "ocre", "laguna", "porcelana"][(i // 2) % 4])[3]
    c = mezcla(c, ac, paso(0.70, 0.76, ruido(h, w, m * 0.22, r, 3, 2.2)) * 0.9)
    ang = (np.float32([0.05, 0.9, -0.5, 1.45][tipo]) + (ruido(h, w, m * 0.6, r, 2) - 0.5) * [0.7, 2.6, 1.6, 3.0][tipo]).astype(np.float32)
    c, a = oleo(c, r, (L * 0.062, L * 0.040, L * 0.022), largo=5, umbral=0.05, ang=ang, seco=0.85, cuerpo=1.5, canto=0.9, varia=0.22, gira=0.35, conserva=0, cubre=1.25)
    return c, a, ["Estratos", "Muro de sal", "Corriente", "Rescoldo", "Tierra mojada", "Viento del sur", "Mineral", "Lo que deja la marea"][i % 8], "Espátula, óleo y cera"


def campos(i, r, asp, L):
    h, w = tam(asp, L); n = list(P.PALETAS)[(i * 3 + 2) % len(P.PALETAS)]; pal = paleta(n); X, Y = malla(h, w)
    ex, ey = np.abs(X).max(), np.abs(Y).max(); c = np.ones((h, w, 3), np.float32) * mezcla(pal[4], pal[5], np.float32(0.5)) if i % 3 else np.ones((h, w, 3), np.float32) * pal[1]
    k = 2 + i % 2; cortes = np.linspace(-1, 1, k + 1) + np.r_[0, (r.random(k - 1) - 0.5) * 0.35, 0]
    orden = r.permutation([1, 2, 3, 4, 0])[:k]
    for j in range(k):
        y0, y1 = cortes[j] * ey * 0.90, cortes[j + 1] * ey * 0.90
        for lav in range(9):
            b = 0.035 * (r.random(4) - 0.5); s = 0.010 + 0.02 * r.random(); g = (ruido(h, w, 60, r, 4) - 0.5) * 0.06
            mk = paso(-s, s, X + ex * 0.88 + b[0] + g) * paso(-s, s, ex * 0.88 + b[1] - X + g) * paso(-s, s, Y - y0 - 0.022 + b[2] + g) * paso(-s, s, y1 - 0.022 + b[3] - Y + g)
            tono = np.clip(pal[orden[j]] * (1 + 0.22 * (ruido(h, w, 180, r, 4) - 0.5))[..., None], 0, 1)
            c = mezcla(c, tono, mk * (0.20 + 0.12 * ruido(h, w, 40, r, 4)))
    t = P.lino(h, w, r, 3.0); c = np.clip(c * (0.95 + 0.08 * t[..., None]), 0, 1)
    return c, t * 0.35, ["Silencio", "Entre dos horas", "Horizonte interior", "Reposo", "Umbral", "La tarde larga", "Peso del aire"][i % 7], "Veladuras de óleo sobre lino"


def tinta(i, r, asp, L):
    h, w = tam(asp, L); m = min(h, w); c, a = papel(h, w, r, ["f4efe3", "efe7d6", "f7f4ec"][i % 3], 0.35); ne = hx(["1a1a1e", "14202c", "2a1a16"][i % 3]); tipo = i % 5
    lav = np.zeros((h, w), np.float32)
    if tipo == 0:                                       # círculo de un solo trazo
        R = m * 0.33; a0 = r.random() * 6.28; g = 5.7 + 0.3 * r.random(); cx, cy = w / 2, h / 2
        p = [(cx + math.cos(a0 + g * t) * R * (1 + 0.05 * math.sin(3 * t + a0)), cy + math.sin(a0 + g * t) * R * (1 - 0.03 * t)) for t in np.linspace(0, 1, 90)]
        P.trazo(c, a, p, m * 0.050, ne, r, seco=0.66); t = "Círculo de aliento"
    elif tipo == 1:                                     # montañas en bruma
        for k in range(5):
            y = 0.30 + 0.13 * k; aux = np.ones((h, w, 3), np.float32); sierra(aux, r, 1.0, np.zeros(3, np.float32), 1.0 - y, 0.9)
            mk = 1 - aux[..., 0] / 1.0; mk = (mk > 0.05).astype(np.float32); top = np.argmax(mk, 0)
            prof = np.clip((np.arange(h)[:, None] - top[None, :]) / (h * 0.20), 0, 1)
            lav = np.maximum(lav * (1 - 0.65 * mk * (1 - prof)), mk * np.exp(-prof * 2.6) * (0.25 + 0.15 * k) * (0.6 + 0.8 * ruido(h, w, 50, r, 5, 0.6)))
        c = mezcla(c, ne, np.clip(lav, 0, 0.95)); t = "Montañas que respiran"
    elif tipo == 2:                                     # bambú
        for k in range(3 + i % 3):
            x = w * (0.16 + 0.68 * (k + 0.6 * r.random()) / (3 + i % 3)); y = h * 1.02; e = m * (0.012 + 0.016 * r.random()); inc = (r.random() - 0.5) * 0.18; tono = mezcla(ne, hx("9a9a92"), np.float32(0.15 + 0.5 * r.random()))
            while y > -10:
                l = m * (0.17 + 0.05 * r.random()); P.trazo(c, a, [(x, y), (x + inc * l * 0.5, y - l * 0.5), (x + inc * l, y - l * 0.96)], e, tono, r, seco=0.8); x += inc * l; y -= l
                if r.random() < 0.75:
                    for q in range(int(r.integers(2, 6))):
                        an = 0.6 + (r.random() - 0.5) * 1.9 if r.random() < 0.5 else 2.5 + (r.random() - 0.5) * 1.9; ll = m * (0.10 + 0.10 * r.random())
                        P.trazo(c, a, [(x + math.cos(an) * ll * u, y + math.sin(an) * ll * u + ll * 0.2 * u * u) for u in np.linspace(0, 1, 6)], m * 0.010, tono * 0.8, r, seco=1.1)
        t = "Bambú con viento"
    elif tipo == 3:                                     # la ola
        for k in range(26):
            f = k / 25; R = m * (0.60 - 0.42 * f); cx, cy = w * 0.62 - f * m * 0.05, h * 0.66
            p = [(cx - math.cos(u) * R * 1.35, cy - math.sin(u) * R * (1.05 - 0.2 * f) + m * 0.10 * f) for u in np.linspace(0.05, 2.5 + 0.35 * r.random(), 26)]
            P.trazo(c, a, p, m * (0.006 + 0.014 * r.random()), mezcla(ne, hx("3b6a8c"), np.float32(r.random() * 0.8)), r, seco=1.2, opac=0.85)
        for k in range(150):
            u = 1.7 + r.random() * 1.2; R = m * (0.62 + 0.10 * r.random()); cv2.circle(c, (int(w * 0.62 - math.cos(u) * R * 1.35), int(h * 0.66 - math.sin(u) * R)), int(1 + r.random() * m * 0.007), tuple(float(v) for v in ne), -1, cv2.LINE_AA)
        t = "La ola de adentro"
    else:                                               # tres gestos
        for k in range(3):
            y = h * (0.28 + 0.22 * k); p = [(w * (0.14 + 0.72 * u), y + m * 0.10 * math.sin(u * (2.5 + k) + r.random() * 0.2 + k)) for u in np.linspace(0, 1, 40)]
            P.trazo(c, a, p, m * (0.075 - 0.02 * k), mezcla(ne, hx(["1a1a1e", "8a2f3c", "0c5b66"][(k + i // 5) % 3]), np.float32(0.6 * (k == 1))), r, seco=1.25)
        t = "Tres respiraciones"
    if tipo != 1:                                       # sello rojo, abstracto
        s = int(m * 0.045); x, y = int(w * 0.86), int(h * 0.88); q = ruido(s, s, s / 3.0, r, 2) > 0.46; q[:2] = q[-2:] = True; q[:, :2] = q[:, -2:] = True
        z = c[y:y + s, x:x + s]; z[:] = mezcla(z, hx("b3352b"), (q[:z.shape[0], :z.shape[1]] * 0.85).astype(np.float32))
    return np.clip(c, 0, 1), np.clip(a, 0, 1), t, "Tinta sobre papel de algodón"


LAMINAS = [("monstera", "Hoja de corazón"), ("orejaB", "Oreja de elefante"), ("calatea", "Calatea"), ("platano", "Helecho espada"), ("helecho", "Helecho de sombra"), ("anturio", "Hoja lanza"), ("hojaPapaya", "Hoja de papaya"), ("fronda", "Palma de coco"), ("helechoB", "Helecho de río"), ("anturioB", "Hoja de anturio"), ("ramaCroton", "Crotón"), ("ramaAncha", "Rama de higuera"), ("frondaDatil", "Palma datilera"), ("orquidea", "Orquídea blanca"), ("plumeria", "Flor de mayo")]


def letra(c, texto, x, y, px, col, centro=True):
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf", int(px))
    d.text((x, y), texto, fill=tuple(int(v * 255) for v in col), font=f, anchor="mm" if centro else "lm")
    return np.asarray(im, np.float32) / 255


def botanica(i, r, asp, L):
    h, w = tam(asp, L); m = min(h, w); n, nom = LAMINAS[i % len(LAMINAS)]; c, a = papel(h, w, r, ["f3ecda", "efe6d0", "f6f1e4"][i % 3], 0.35); col, al = hoja(n)
    g = cv2.cvtColor(col, cv2.COLOR_RGB2GRAY)[..., None]; col = np.clip(mezcla(col, g * hx("8d8a5a") * 2.0, np.float32(0.25 + 0.25 * r.random())) * 1.25 + 0.03, 0, 1)
    if n in ("orquidea", "plumeria"): col = np.clip(col * 1.1, 0, 1)
    ho, wo = al.shape; giro = 90 if wo > ho * 1.6 and h > w else (-32 + 14 * r.random() if wo > ho * 1.6 else r.random() * 30 - 15)
    piezas = [(0.5, 0.47, (0.80 if wo > ho * 1.6 else 0.70) * (h if giro == 90 else m), giro)]
    if i % 3 == 1: piezas = [(0.30, 0.46, 0.60 * m, giro - 8), (0.68, 0.48, 0.56 * m, giro + 14)]
    if i % 3 == 2 and wo < ho * 1.6: piezas = [(0.27 + 0.23 * k, 0.44 + 0.03 * (k % 2), 0.36 * m, giro + 12 * k) for k in range(3)]
    A = np.zeros((h, w), np.float32)
    for x, y, q, gi in piezas:
        aux, s0 = np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32); s = pega(aux, s0, col, al, x * w + m * 0.006, y * h + m * 0.009, q, gi)
        c *= 1 - 0.34 * difumina(s, m * 0.007)[..., None]; pega(c, A, col, al, x * w, y * h, q, gi, espejo=bool(r.integers(2)))
    gr = hx("6b6256")
    c = letra(c, nom, w / 2, h * 0.915, m * 0.034, gr); c = letra(c, f"lám. {i + 1}", w / 2, h * 0.952, m * 0.022, gr)
    b = int(m * 0.045); cv2.rectangle(c, (b, b), (w - b, h - b), tuple(float(v) for v in hx("b7a98c")), 1, cv2.LINE_AA)
    return np.clip(c, 0, 1), np.clip(a * 0.6 + 0.25 * A, 0, 1), f"{nom}, lámina {i + 1}", "Lámina botánica sobre papel de algodón"


def cianotipo(i, r, asp, L):
    h, w = tam(asp, L); m = min(h, w); c, a = papel(h, w, r, "f1efe6", 0.5); X, Y = malla(h, w); g = (ruido(h, w, 90, r, 5) - 0.5) * 0.09
    ex, ey = np.abs(X).max() - 0.07, np.abs(Y).max() - 0.07; mk = paso(-0.006, 0.010, ex - np.abs(X) + g) * paso(-0.006, 0.010, ey - np.abs(Y) + g)
    mk *= 0.90 + 0.10 * ruido(h, w, 30, r, 3, 7); az = rampa(np.stack([hx("0b2348"), hx("123a72"), hx("1f5596")]), ruido(h, w, 160, r, 5)); luz = np.zeros((h, w), np.float32)
    ns = ["helecho", "fronda", "monstera", "helechoB", "calatea", "hojaPapaya", "frondaDatil", "ramaFina", "platano"]
    for k in range(1 + i % 5):
        col, al = hoja(ns[(i + k * 2) % len(ns)]); aux, s0 = np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32); g2 = np.repeat((1 - 0.55 * cv2.cvtColor(col, cv2.COLOR_RGB2GRAY))[..., None], 3, 2)
        gi = (90 if h > w else 0) + (r.random() - 0.5) * 50; s = pega(aux, s0, g2, al, w * (0.5 + (r.random() - 0.5) * 0.12 * k), h * (0.5 + (r.random() - 0.5) * 0.10 * k), (0.82 - 0.05 * k) * max(h, w) if al.shape[1] > al.shape[0] * 1.6 else 0.72 * m, gi)
        luz = np.maximum(luz, difumina(s, 0.6 + 1.6 * (k % 2)) * (0.75 + 0.25 * aux[..., 0]) * (1 - 0.25 * (k % 2)))
    c = mezcla(c, mezcla(az, hx("e6eef0"), np.clip(luz, 0, 1) * 0.94), mk)
    return np.clip(c, 0, 1), a * 0.8, ["Azul de sol I", "Azul de sol II", "Azul de sol III", "Helecho a contraluz", "Sombra de palma"][i % 5], "Cianotipo sobre papel de algodón"


ORO = np.stack([hx(c) for c in ("6b4312 a8741f d9a441 f2cf7c fbe9b5".split())])


def marmoleado(i, r, asp, L):
    h, w = tam(asp, L); m = min(h, w); pal = paleta(list(P.PALETAS)[(i * 4 + 3) % len(P.PALETAS)]); X, Y = malla(h, w)
    for k in range(3):
        s = 0.55 / (1.7 ** k); X = X + (ruido(h, w, m * s, r, 3) - 0.5) * s * 1.5; Y = Y + (ruido(h, w, m * s, r, 3) - 0.5) * s * 1.5
    q = X * (0.9 if i % 2 else 0.2) + Y * (0.5 if i % 2 else 1.1); t = 0.5 + 0.5 * np.sin(q * (5.5 + i % 4) + 3 * (ruido(h, w, m * 0.6, r, 3) - 0.5))
    fino = 0.5 + 0.5 * np.sin(q * 62); c = rampa(pal, np.clip(t * 0.92 + 0.10 * (fino - 0.5), 0, 1))
    b = np.abs(np.sin(q * (5.5 + i % 4) * 0.5 + 0.8)); v = np.exp(-b * 46) * (0.4 + 0.6 * paso(0.35, 0.6, ruido(h, w, m * 0.25, r)))
    c = mezcla(c, rampa(ORO, 0.35 + 0.6 * ruido(h, w, 18, r)), np.clip(v * 1.5, 0, 1)); c *= 1 - 0.20 * (np.exp(-np.abs(b - 0.055) * 46) * (1 - v))[..., None]
    return np.clip(c, 0, 1), np.clip(0.25 + 0.6 * v + 0.08 * fino, 0, 1), ["Ágata", "Humo y oro", "Corrientes", "Deriva", "Río subterráneo", "Seda líquida"][i % 6], "Pigmento suspendido, resina y hoja de oro"


def topografia(i, r, asp, L):
    h, w = tam(asp, L); m = min(h, w); a0 = alturas(); k = a0.shape[0]; e = [1.0, 0.62, 0.45, 0.34][i % 4]
    H, W = (int(k * e), int(k * e * asp)) if asp < 1 else (int(k * e / asp), int(k * e)); cy, cx = k / 2 + (r.random() - 0.5) * k * (1 - e) * 0.7, k / 2 + (r.random() - 0.5) * k * (1 - e) * 0.7
    y0, x0 = int(np.clip(cy - H / 2, 0, k - H)), int(np.clip(cx - W / 2, 0, k - W)); z = difumina(cv2.resize(a0[y0:y0 + H, x0:x0 + W], (w, h), interpolation=cv2.INTER_CUBIC), 1.6)
    est = i % 3; gx, gy = np.gradient(z)[::-1]; g = np.hypot(gx, gy) + 1e-3
    def curvas(paso_m, px): d = np.abs((z / paso_m + 0.5) % 1 - 0.5) * paso_m / g; return np.clip(px + 0.5 - d, 0, 1) * np.clip(g * 3.0 / paso_m * 6, 0, 1)
    fina, gruesa = curvas(14.0, 0.45), curvas(70.0, 1.1)
    if est == 0: c = rampa(np.stack([hx("050b18"), hx("0c1f3c"), hx("14315a"), hx("1c3d63")]), np.clip((z + 60) / 420, 0, 1)); li = rampa(ORO, 0.4 + 0.5 * ruido(h, w, 60, r))
    elif est == 1: c, _ = papel(h, w, r, "f2ebdb"); c = mezcla(c, hx("9cc4c4"), (z < 0).astype(np.float32) * np.clip(0.25 - z / 90, 0, 0.8)); li = np.ones((h, w, 3), np.float32) * hx("6b4a34")
    else: c = rampa(np.stack([hx("0d3b45"), hx("2a7a7d"), hx("e9ddbf"), hx("7a9a55"), hx("3f6236"), hx("8a5a3c"), hx("f2ece0")]), np.clip(np.where(z < 0, 0.30 + z / 170, 0.32 + z / 420), 0, 1)); li = np.ones((h, w, 3), np.float32) * hx("fbf6ea")
    som = np.clip(1 + 0.9 * (gx + gy) / (g.mean() * 6 + 1), 0.55, 1.3); c = c * som[..., None]
    c = mezcla(c, li, np.clip(fina * 0.55 + gruesa, 0, 1)); gr = papel(h, w, r)[1]
    return np.clip(c, 0, 1), np.clip(gr * 0.3 + 0.6 * np.clip(gruesa + 0.5 * fina, 0, 1), 0, 1), ["Carta de la isla", "Curvas de nivel", "Batimetría", "Ladera norte"][i % 4], "Grabado y hoja de oro sobre papel"


def geometria(i, r, asp, L):
    h, w = tam(asp, L); m = min(h, w); pal = paleta(list(P.PALETAS)[(i * 3 + i // 5 * 5 + 4) % len(P.PALETAS)]); pp, a = papel(h, w, r, "f3ecdd", 0.5); X, Y = malla(h, w); c = pp.copy(); tipo = i % 5
    aa = 1.6 / m; relleno = lambda d: paso(aa, -aa, d)
    def pinta(d, col):
        nonlocal c
        c = mezcla(c, np.clip(col * (0.93 + 0.14 * ruido(h, w, 5, r, 3))[..., None], 0, 1), relleno(d) * (0.93 + 0.07 * (ruido(h, w, 2, r, 1) > 0.25)))
    ex, ey = np.abs(X).max(), np.abs(Y).max()
    if tipo == 0:                                       # soles y arcos
        for k in range(5): R = 0.44 - 0.075 * k; pinta(np.maximum(np.hypot(X, Y - 0.12) - R, Y - 0.12), pal[[1, 3, 4, 2, 5][k]])
        pinta(np.abs(Y - 0.125) - 0.004, pal[0]); pinta(np.hypot(X - 0.02, Y + ey * 0.72) - 0.075, pal[3])
        for k in range(4): pinta(np.maximum(np.abs(Y - 0.19 - 0.055 * k) - 0.012, np.abs(X) - 0.40 + 0.05 * k), pal[1 + k % 3])
    elif tipo == 1:                                     # losetas de cuarto de círculo
        q = 0.2 if m == w or m == h else 0.2; Gx, Gy = np.floor(X / q), np.floor(Y / q); fx, fy = X / q - Gx, Y / q - Gy; rot = (np.sin(Gx * 12.9898 + Gy * 78.233 + i) * 43758.5453) % 1; u = np.where(rot < 0.5, fx, 1 - fx); v = np.where((rot * 7) % 1 < 0.5, fy, 1 - fy)
        t1, t2 = (rot * 13) % 1, (rot * 29) % 1; f = rampa(pal, np.floor(t1 * 6) / 5); g = rampa(pal, np.floor(t2 * 6) / 5); c = mezcla(f, g, paso(1 + aa * 5, 1 - aa * 5, np.hypot(u, v))); c = mezcla(c, pal[-1], paso(0.5 + aa * 5, 0.5 - aa * 5, np.hypot(u, v)) * (t1 > 0.5)) * (0.94 + 0.12 * ruido(h, w, 5, r, 3))[..., None]
    elif tipo == 2:                                     # móviles en equilibrio
        for k in range(8): cx, cy, R = (r.random() - 0.5) * ex * 1.4, (r.random() - 0.5) * ey * 1.4, 0.05 + 0.15 * r.random(); an = r.random() * 6.28; d = np.hypot(X - cx, Y - cy) - R; pinta(np.maximum(d, (X - cx) * math.cos(an) + (Y - cy) * math.sin(an)) if k % 3 == 1 else d, pal[k % 5])
        for k in range(5): an = r.random() * 3.14; pinta(np.maximum(np.abs((X - 0.1) * math.sin(an) - Y * math.cos(an) - (r.random() - 0.5) * 0.5) - 0.0028, np.hypot(X, Y) - 0.55), pal[0])
    elif tipo == 3:                                     # olas de bandas
        for k in range(13): y0 = -ey + 2 * ey * k / 12; d = y0 + 0.055 * np.sin(X * (6 + i % 3) + k * 0.7) - Y; pinta(d, pal[[5, 4, 3, 2, 1, 0, 1, 2, 3, 4, 3, 2, 1][k]])
    else:                                               # piedras apiladas
        y = ey * 0.80
        for k in range(6): an, al = 0.34 - 0.035 * k + 0.05 * r.random(), 0.055 + 0.045 * r.random(); cx = (r.random() - 0.5) * 0.10; y -= al; pinta((np.abs((X - cx) / an) ** 2.6 + np.abs((Y - y) / al) ** 2.4 - 1) * al * 0.4, pal[[1, 4, 2, 3, 0, 3][k]]); y -= al * 0.98
        pinta(np.hypot(X - 0.22, Y + ey * 0.62) - 0.07, pal[3])
    if tipo != 1 and tipo != 3: b = 0.045; mk = relleno(np.maximum(np.abs(X) - ex + b, np.abs(Y) - ey + b)); c = mezcla(pp, c, mk)
    return np.clip(c, 0, 1), a * 0.7, ["Sol de mediodía", "Celosía", "Equilibrio", "Vaivén", "Piedras de río"][tipo], "Serigrafía sobre papel de algodón"


def hoja_oro(i, r, asp, L):
    h, w = tam(asp, L); m = min(h, w); X, Y = malla(h, w); q = 0.145; dx, dy = ((ruido(h, w, m * 0.12, r, 3) - 0.5) * 0.010), ((ruido(h, w, m * 0.12, r, 3) - 0.5) * 0.010); Gx, Gy = np.floor((X + dx) / q), np.floor((Y + dy) / q)
    fx, fy = np.abs((X + dx) / q - Gx - 0.5), np.abs((Y + dy) / q - Gy - 0.5); az = (np.sin(Gx * 12.9898 + Gy * 78.233 + i * 3) * 43758.5453) % 1; arr = ruido(h, w, m * 0.05, r, 5); t = 0.42 + 0.20 * (az - 0.5) + 0.5 * (arr - 0.5); junta = np.maximum(paso(0.478, 0.497, fx), paso(0.478, 0.497, fy)); t += 0.18 * junta
    pal = [ORO, np.stack([hx(c) for c in "4a4a4c 8a8c90 b9bcc0 dfe2e4 f7f8f8".split()]), np.stack([hx(c) for c in "3a1c12 7a3d24 b8653c e09a6c f6cda8".split()])][i % 3]; c = rampa(pal, t); roto = paso(0.80, 0.86, ruido(h, w, m * 0.10, r, 6)); bolo = hx(["6b1f16", "1a1c22", "2a1210"][i % 3]); c = mezcla(c, bolo, roto * 0.9)
    al = 0.35 + 0.35 * arr + 0.2 * junta - 0.25 * roto; tipo = i % 4; d = np.hypot(X, Y + (0.08 if tipo != 1 else 0))
    if tipo == 0: k = paso(0.302, 0.298, d); c = mezcla(c, hx("0b0d14") * (0.8 + 0.5 * arr[..., None]), k); al = al * (1 - k) + k * (0.15 + 0.3 * arr)
    elif tipo == 1: k = paso(0.30, 0.296, d) * paso(0.296, 0.30, np.hypot(X - 0.13, Y + 0.03)); c = mezcla(c, hx("f7f1e2"), k * 0.96); al = al * (1 - k) + 0.75 * k
    elif tipo == 2:
        g = np.abs(ruido(h, w, m * 0.42, r, 5) - 0.5); k = paso(0.012, 0.006, g); ba = hx(["11141c", "f1ece0", "10302f"][i % 3]); c = mezcla(ba * (0.93 + 0.14 * arr[..., None]), c, k); al = 0.2 + 0.7 * k
    else:
        k = paso(0.0, 0.01, Y - 0.02 - 0.05 * (ruido(h, w, m * 0.5, r, 4) - 0.5)); c = mezcla(c, hx("123047") * (0.7 + 0.7 * ruido(h, w, 30, r, 4, 6)[..., None]), k * 0.97)
    return np.clip(c, 0, 1), np.clip(al, 0, 1), ["Eclipse", "Luna nueva", "Reparar con oro", "Mar bajo el oro"][tipo], ["Hoja de oro sobre tabla", "Hoja de plata sobre tabla", "Hoja de cobre sobre tabla"][i % 3]


def textil(i, r, asp, L):
    h, w = tam(asp, L); m = min(h, w); pal = paleta(["cacao", "arena", "cobre", "jade", "porcelana", "perla", "ocre", "ceniza"][i % 8]); q = 7.0; X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); fila = np.floor(Y / (q * 0.62)); col = np.floor(X / q + 0.5 * (fila % 2)); cx, cy = (col - 0.5 * (fila % 2) + 0.5) * q, (fila + 0.5) * q * 0.62
    U, V = (cx - w / 2) / m, (cy - h / 2) / m; tipo = i % 4
    if tipo == 0: t = np.floor((np.abs(U) + np.abs(V)) * 9) % 5 / 5
    elif tipo == 1: t = np.floor((V + 0.10 * np.sin(U * 7 + i)) * 11) % 6 / 6
    elif tipo == 2: t = np.where(np.hypot(U, V + 0.06) < 0.27, 0.78, 0.18) + np.where(V > 0.22, 0.32 * (np.floor(V * 40) % 2), 0)
    else: t = np.floor(cv2.remap(ruido(h, w, m * 0.5, r, 3), cx, cy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) * 7) / 6
    az = (np.sin(col * 12.9898 + fila * 78.233) * 43758.5453) % 1; c = rampa(pal, np.clip(t + 0.10 * (az - 0.5), 0, 1)); fx, fy = (X - cx) / (q * 0.5), (Y - cy) / (q * 0.31)
    bulto = np.sqrt(np.clip(1 - 0.55 * fx * fx - 0.85 * fy * fy, 0, 1)); hilo = 0.5 + 0.5 * np.sin((X * 0.9 + Y * 2.2) * 1.5 + az * 6); c = c * (0.42 + 0.62 * bulto + 0.10 * hilo)[..., None] * (0.92 + 0.16 * ruido(h, w, 40, r, 4))[..., None]
    return np.clip(c, 0, 1), np.clip(bulto * 0.85 + 0.15 * hilo, 0, 1), ["Rombo de sal", "Surcos", "Luna tejida", "Tierra vista de lejos"][tipo], "Tapiz de lana y algodón tejido a mano"


def acuarela(i, r, asp, L):
    h, w = tam(asp, L); m = min(h, w); c, a = papel(h, w, r, "f8f5ec", 0.75); X, Y = malla(h, w); pal = paleta(["laguna", "coral", "porcelana", "jade", "atardecer", "bugambilia"][i % 6]); tipo = i % 5; gran = a / 0.75
    def mancha(d, col, fuerza=0.75, borde=0.006, sangra=0.05):
        nonlocal c
        d = d + (ruido(h, w, m * 0.10, r, 5) - 0.5) * sangra; k = paso(borde, -borde, d); den = 0.40 + 0.75 * ruido(h, w, m * 0.22, r, 5) + 0.55 * np.exp(-np.abs(d) / 0.010) * k + 0.30 * (gran - 0.5); q = np.clip(k * den * fuerza, 0, 1)[..., None]; c = c * (1 - q) + c * col * q * 1.05
    if tipo == 0:                                       # peces
        for k in range(5 + i % 5):
            cx, cy, s, an = (r.random() - 0.5) * 0.8 * w / m, (r.random() - 0.5) * 0.8 * h / m, 0.09 + 0.08 * r.random(), (r.random() - 0.5) * 0.7; u = ((X - cx) * math.cos(an) + (Y - cy) * math.sin(an)) / s; v = (-(X - cx) * math.sin(an) + (Y - cy) * math.cos(an)) / s
            mancha((np.hypot(u, v * 2.3) - 1) * s, pal[1 + k % 4], sangra=0.02); mancha(np.maximum(np.abs(v) - 0.62 * (u - 0.8), np.maximum(0.8 - u, u - 1.55)) * s, pal[k % 4], sangra=0.02); c = mezcla(c, hx("16181c"), paso(0.07, 0.05, np.hypot(u + 0.62, v + 0.08)))
        t = "Cardumen"
    elif tipo == 1:                                     # coral
        k0 = np.zeros((h, w), np.float32); pila = [(w / 2 + (r.random() - 0.5) * m * 0.3, h * 0.93, -np.pi / 2 + (r.random() - 0.5) * 0.4, m * 0.024, 0) for _ in range(3)]
        while pila:
            x, y, an, e, g = pila.pop()
            for _ in range(int(m * 0.16 / 4 * (0.86 ** g))): an += (r.random() - 0.5) * 0.22; x += math.cos(an) * 4; y += math.sin(an) * 4; cv2.circle(k0, (int(x), int(y)), max(1, int(e)), 1.0, -1, cv2.LINE_AA)
            if g < 6 and y > h * 0.06:
                for s in (-1, 1): pila.append((x, y, an + s * (0.25 + 0.3 * r.random()), e * 0.80, g + 1))
        d = (cv2.distanceTransform((k0 < 0.5).astype(np.uint8), cv2.DIST_L2, 5) - cv2.distanceTransform((k0 >= 0.5).astype(np.uint8), cv2.DIST_L2, 5)) / m; mancha(d, pal[2], 0.95, 0.004, 0.004); mancha(d + 0.004, pal[3], 0.5, 0.01, 0.03); t = "Coral"
    elif tipo == 2:                                     # horizonte lavado
        for k in range(7): y0 = -0.42 * h / m + 0.13 * k * h / m; mancha(np.abs(Y - y0) - (0.03 + 0.06 * r.random()) * h / m, pal[[5, 4, 3, 2, 1, 2, 1][k]], 0.55, 0.03, 0.05)
        mancha(np.hypot(X - 0.12, Y + 0.17) - 0.075, hx("f0a04a"), 0.8, 0.006, 0.01); t = "Aguada de la tarde"
    elif tipo == 3:                                     # caracol
        th = np.arctan2(Y, X); R = np.hypot(X, Y) + 1e-4
        for k in range(5): d = np.abs(((np.log(R / 0.40) / 0.32 - th / (2 * np.pi) + 0.2 * k) % 1) - 0.5); mancha(np.maximum((0.18 + 0.05 * k - d) * R * 0.8, R - 0.42), pal[1 + k % 4], 0.45, 0.01, 0.015)
        t = "Caracol"
    else:                                               # medusas
        for k in range(3 + i % 3):
            cx, cy, s = (r.random() - 0.5) * 0.7 * w / m, (r.random() - 0.75) * 0.6 * h / m, 0.10 + 0.09 * r.random(); mancha(np.maximum(np.hypot(X - cx, (Y - cy) * 1.15) - s, Y - cy - 0.25 * s), pal[1 + k % 4], 0.75, 0.006, 0.015); mancha(np.maximum(np.hypot(X - cx, (Y - cy) * 1.15) - s * 0.6, Y - cy), pal[k % 3], 0.4, 0.02, 0.02)
            for q in range(7): x0 = cx + s * (q / 3 - 1) * 0.75; mancha(np.maximum(np.abs(X - x0 - 0.025 * np.sin(Y * 22 + q + k)) - 0.0022, np.maximum(cy - Y, Y - cy - s * (2.2 + 1.2 * r.random()))), pal[1 + (q + k) % 3], 0.8, 0.003, 0.004)
        t = "Medusas"
    return np.clip(c, 0, 1), np.clip(a, 0, 1), t, "Acuarela sobre papel de algodón"


def cosmos(i, r, asp, L):
    h, w = tam(asp, L); m = min(h, w); X, Y = malla(h, w); tipo = i % 3; n = ruido(h, w, m * 0.5, r, 6); an = 0.5 * r.random() + 0.3; b = np.exp(-((X * math.sin(an) - Y * math.cos(an) + 0.25 * (n - 0.5)) / 0.16) ** 2); pal = paleta(["noche", "laguna", "bugambilia", "porcelana"][i % 4]); c = rampa(pal, 0.05 + 0.55 * b * (0.35 + n)) * 0.8
    al = np.full((h, w), 0.2, np.float32); N = int(9000 * h * w / 1e6)
    for k in range(N):
        x, y = r.random() * w, r.random() * h; p = b[int(y), int(x)]
        if tipo == 1 and y > h * 0.62: continue
        if r.random() > 0.25 + p: continue
        q = 0.6 + 3.2 * r.random() ** 6 + 0.8 * p; co = mezcla(pal[4], pal[5], np.float32(r.random())) * (0.55 + 0.45 * r.random()); z = (int(x * 8), int(y * 8)); cv2.circle(c, z, int(q * 8), tuple(float(v) for v in co), -1, cv2.LINE_AA, 3); cv2.circle(al, z, int(q * 8), 0.9, -1, cv2.LINE_AA, 3)
    if tipo == 1:
        y0 = int(h * 0.62); f = rampa(paleta("laguna"), 0.04 + 0.45 * ruido(h, w, 30, r, 4, 6) ** 2)[y0:]; c[y0:] = f * 0.6
        for k in range(int(N * 0.8)):
            y = y0 + (h - y0) * r.random() ** 0.8; x = r.random() * w; o = ruido_linea(x / w, y / h, i)
            if o < 0.55: continue
            z = (int(x * 8), int(y * 8)); cv2.ellipse(c, z, (int(8 * (1 + 3 * r.random())), 7), 0, 0, 360, tuple(float(v) for v in mezcla(hx("36c5c8"), hx("d9fff4"), np.float32(r.random()))), -1, cv2.LINE_AA, 3); cv2.circle(al, z, 9, 0.8, -1, cv2.LINE_AA, 3)
    if tipo == 2:
        for k in range(46): R = m * 0.02 * k + 6; a0 = r.random() * 360; cv2.ellipse(c, (int(w * 0.5), int(h * 0.62)), (int(R), int(R)), 0, a0, a0 + 60 + 120 * r.random(), tuple(float(v) for v in pal[3 + k % 3] * 0.9), 1, cv2.LINE_AA)
    return np.clip(c, 0, 1), al, ["Cielo sin ciudad", "Bioluminiscencia", "Rotación de estrellas"][tipo], "Puntos de esmalte sobre tabla"


def ruido_linea(u, v, i):
    return 0.5 + 0.5 * math.sin(v * 90 + 2.2 * math.sin(u * 9 + v * 30 + i) + 1.3 * math.sin(u * 23 + i))


def carbon(i, r, asp, L):
    h, w = tam(asp, L); m = min(h, w); pp, a = papel(h, w, r, ["f0ece2", "e4d9c4"][i % 2], 1.0); pal = paleta("ceniza"); hz = 0.40 + 0.15 * r.random(); tipo = i % 3
    if tipo == 0: g = mar(cielo(h, w, pal, r, hz, (0.6, hz * 0.6), 0.9), pal, r, hz, (0.6, hz * 0.6), 1.3); t = "Oleaje"
    elif tipo == 1:
        g = cielo(h, w, pal, r, 0.9, None, 0.5)
        for k in range(4): palma(g, r, w * (0.15 + 0.22 * k + 0.06 * r.random()), h * 1.02, h * (0.55 + 0.35 * r.random()) * min(1, 1.3 * w / h), pal[0], (r.random() - 0.3) * 0.3)
        t = "Palmas al viento"
    else:
        g = np.ones((h, w, 3), np.float32) * 0.95; A = np.zeros((h, w), np.float32); col, al = hoja(["monstera", "calatea", "orejaB", "hojaPapaya"][(i // 3) % 4]); q = np.repeat(np.clip(cv2.cvtColor(col, cv2.COLOR_RGB2GRAY) * 1.9 - 0.12, 0, 1)[..., None], 3, 2); pega(g, A, q, al, w * 0.5, h * 0.5, m * 0.9, r.random() * 60); t = "Estudio de hoja"
    g = cv2.cvtColor(g, cv2.COLOR_RGB2GRAY); g = np.clip((g - np.percentile(g, 2)) / (np.percentile(g, 97) - np.percentile(g, 2)), 0, 1); an = P.rumbo_de(np.repeat(g[..., None], 3, 2), m * 0.02); lic = r.random((h, w), np.float32); X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); s = np.zeros((h, w), np.float32)
    for sg in (-1, 1):
        x, y = X.copy(), Y.copy()
        for _ in range(11): q = cv2.remap(an, x, y, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REFLECT); x += sg * np.cos(q) * 1.1; y += sg * np.sin(q) * 1.1; s += cv2.remap(lic, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    s = np.clip((s - s.mean()) / (s.std() * 4) + 0.5, 0, 1); k = paso(-0.30, 0.42, (1 - g) * 1.15 - 0.55 * s - 0.35 * a); c = mezcla(pp, hx("17161a"), np.clip(k, 0, 1) * 0.94); c = mezcla(c, hx("17161a"), difumina(1 - g, m * 0.02) * 0.16)
    return np.clip(c, 0, 1), a * 0.6, t, "Carboncillo sobre papel de algodón"


def fotografia(i, r, asp, L):
    h, w = tam(asp, L); m = min(h, w); tipo = i % 4; hz = 0.46 + 0.12 * r.random(); v = np.arange(h, dtype=np.float32)[:, None] / h * np.ones((1, w), np.float32); n = ruido(h, w, m * 0.7, r, 5, 3.5)
    g = np.where(v < hz, 0.42 + 0.45 * (v / hz) ** 1.6 + 0.28 * (n - 0.5), 0.80 - 0.50 * ((v - hz) / (1 - hz)) ** 0.8 + 0.10 * (ruido(h, w, m * 0.2, r, 4, 9) - 0.5)).astype(np.float32); g = difumina(g, 1.0); g -= 0.10 * np.exp(-np.abs(v - hz) / 0.003)
    def refleja(k):                                     # sombra + reflejo sedoso
        nonlocal g
        y0 = int(h * hz); re = np.zeros_like(k); H = min(y0, h - y0); re[y0:y0 + H] = k[y0 - H:y0][::-1]; re = cv2.GaussianBlur(re, (0, 0), sigmaX=1.2, sigmaY=m * 0.02); g = g * (1 - 0.45 * re) ; g = g * (1 - k) + (0.045 + 0.10 * ruido(h, w, 14, r, 4)) * k
    k = np.zeros((h, w), np.float32)
    if tipo == 0:                                       # muelle viejo
        for q in range(11): t = q / 10; x = w * (0.18 + 0.60 * t ** 0.7); al = h * 0.24 * (1 - 0.82 * t); an = max(1, int(m * 0.016 * (1 - 0.8 * t))); yb = int(h * hz + h * 0.30 * (1 - t) ** 2 * 0.0); cv2.rectangle(k, (int(x - an), int(yb - al)), (int(x + an), yb), 1.0, -1); cv2.rectangle(k, (int(x + m * 0.10 * (1 - t) - an), int(yb - al * 0.92)), (int(x + m * 0.10 * (1 - t) + an), yb), 1.0, -1)
        t = "Muelle, 30 segundos"
    elif tipo == 1:                                     # farallones
        for q in range(3):
            cx = w * (0.25 + 0.27 * q + 0.08 * r.random()); an, al = m * (0.05 + 0.09 * r.random()), h * hz * (0.25 + 0.45 * r.random()); x = np.arange(w); pf = al * np.clip(1 - np.abs((x - cx) / an) ** 2.2, 0, 1) ** 0.55 * (0.80 + 0.4 * ruido(4, w, 34, r, 5)[1]); k = np.maximum(k, paso(-1, 1, np.arange(h)[:, None] - (h * hz - pf[None, :])) * (v <= hz) * (pf[None, :] > 1))
        t = "Farallones"
    elif tipo == 2:
        aux = np.zeros((h, w, 3), np.float32)
        for q in range(2 + i % 2): palma(aux, r, w * (0.25 + 0.28 * q), h * hz + 2, h * hz * (0.62 + 0.25 * r.random()), np.ones(3, np.float32), 0.12 + 0.2 * r.random())
        k = aux[..., 0] * (v <= hz); x = np.arange(w); base = h * 0.018 * np.clip(1 - np.abs((x / w - 0.42) / 0.36) ** 2, 0, 1); k = np.maximum(k, (np.arange(h)[:, None] > h * hz - base[None, :]) * (v <= hz) * (base[None, :] > 0.5)).astype(np.float32); t = "Islote"
    else:
        dn = np.sin((v * 9 + 1.7 * (n - 0.5) * 3 + np.arange(w)[None, :] / w * 1.3) * np.pi); g = 0.50 + 0.36 * dn * (0.4 + 0.6 * v) + 0.05 * (ruido(h, w, 5, r, 3, 7) - 0.5); g = difumina(g.astype(np.float32), 1.2); t = "Dunas"
    if tipo != 3: refleja(k.astype(np.float32))
    X, Y = malla(h, w); g = np.clip(g, 0, 1) * (1 - 0.35 * np.hypot(X, Y) ** 2.4) + (r.random((h, w), np.float32) - 0.5) * 0.045; g = paso(0.0, 1.04, np.clip(g, 0, 1)) * 0.65 + np.clip(g, 0, 1) * 0.35; c = rampa(np.stack([hx("0a0a0b"), hx("55544f") if i % 2 else hx("4e5359"), hx("f4f2ec")]), g)
    return c, np.full((h, w), 0.3, np.float32), t, "Fotografía de larga exposición, plata sobre gelatina"


def estratos(i, r, asp, L):
    h, w = tam(asp, L); m = min(h, w); pal = paleta(list(P.PALETAS)[(i * 3) % len(P.PALETAS)]); f = ruido(h, w, m * 0.62, r, 3); X, Y = malla(h, w)
    if i % 2: f = np.clip(f * 0.6 + 0.75 * np.exp(-np.hypot(X, Y) / 0.42) - 0.05, 0, 1)
    N = 11; c = np.ones((h, w, 3), np.float32) * pal[0]; al = np.zeros((h, w), np.float32)
    for k in range(1, N + 1):
        q = k / (N + 1); mk = paso(q - 0.0016, q + 0.0016, f); s = difumina(np.roll(mk, (int(m * 0.012), int(m * 0.008)), (0, 1)), m * 0.010); c *= 1 - 0.50 * (s * (1 - mk))[..., None]; tono = rampa(pal, np.float32([k / N]))[0] if i % 3 else pal[-1] * (0.86 + 0.14 * k / N); c = mezcla(c, np.clip(tono * (0.97 + 0.06 * ruido(h, w, 3, r, 2))[..., None], 0, 1), mk); al = np.maximum(al, mk * q)
    b = np.clip(1 + 9 * (difumina(al, 1.0) - np.roll(difumina(al, 1.0), (2, 2), (0, 1))), 0.7, 1.3); return np.clip(c * b[..., None], 0, 1), al, ["Cañón de papel", "Atolón", "Capas del tiempo", "Arrecife"][i % 4], "Papel cortado a mano, 11 capas"


def yeso(i, r, asp, L):
    h, w = tam(asp, L); m = min(h, w); tipo = i % 5; X, Y = malla(h, w); base = hx(["f2eee6", "e9e1d2", "f6f4ef", "d9cdb9", "ddd5c6"][i % 5])
    if tipo in (0, 3):                                  # coral cerebro (reacción y difusión)
        q = r.random((h // 2, w // 2), np.float32) - 0.5
        for _ in range(60): q = np.tanh((difumina(q, 3.0 + (i % 3)) - difumina(q, 5.6 + 1.6 * (i % 3))) * 14)
        a = cv2.resize(q, (w, h), interpolation=cv2.INTER_CUBIC) * 0.5 + 0.5
    elif tipo == 1: q = ruido(h, w, m * 0.6, r, 2); a = np.abs(((Y * 11 + (q - 0.5) * 9) % 1) - 0.5) * 2; a = np.sqrt(np.clip(1 - a * a, 0, 1))
    elif tipo == 2:                                     # abanico de palma
        R = np.hypot(X, Y - 0.62); th = np.arctan2(X, 0.62 - Y); a = (0.5 + 0.5 * np.cos(th * 34)) * paso(1.12, 1.08, R) * paso(0.10, 0.14, R) * (0.6 + 0.4 * R)
    else: a = np.zeros((h, w), np.float32); [np.maximum(a, np.sqrt(np.clip(1 - ((X - x) ** 2 + (Y - y) ** 2) / s ** 2, 0, 1)) * s * 7, out=a) for x, y, s in ((r.random() * 1.6 * w / m - 0.8 * w / m, r.random() * 1.6 * h / m - 0.8 * h / m, 0.025 + 0.07 * r.random() ** 2) for _ in range(260))]
    a = np.clip(a, 0, 1).astype(np.float32); hueco = np.clip(difumina(a, m * 0.012) - a, 0, 1); c = base * (1 - 0.9 * hueco)[..., None] * (0.97 + 0.05 * ruido(h, w, 6, r, 3))[..., None]
    return np.clip(c, 0, 1).astype(np.float32), np.clip(0.9 * a + 0.05 * ruido(h, w, 4, r, 2), 0, 1), ["Coral cerebro", "Arena peinada", "Abanico", "Laberinto", "Espuma"][tipo], "Bajorrelieve en yeso"


SERIES = [  # (función, cuántas, aspectos que rota)
    (marina, 26, (1.6, 1.0, 2.2, 0.75, 1.33)), (isla, 18, (1.6, 1.33, 0.75, 2.2, 1.0)), (selva, 18, (0.75, 1.33, 1.0, 1.6, 0.6)), (flores, 18, (1.0, 0.75, 1.33)),
    (espatula, 28, (1.0, 1.6, 0.75, 2.2, 1.33)), (campos, 20, (0.75, 1.0, 1.33, 0.6)), (tinta, 20, (0.6, 1.33, 0.6, 1.6, 0.75)), (botanica, 30, (0.75, 1.0, 1.0)), (cianotipo, 15, (0.75, 1.33, 0.6)),
    (marmoleado, 24, (1.0, 1.6, 0.75, 2.2)), (topografia, 12, (1.0, 1.33, 1.6)), (geometria, 25, (0.75, 1.0, 1.33)), (hoja_oro, 12, (1.0, 0.75, 1.6, 1.33)), (textil, 16, (0.75, 1.33, 1.0, 0.6)),
    (acuarela, 20, (0.75, 0.75, 1.33, 1.0, 0.6)), (cosmos, 12, (1.6, 1.33, 1.0)), (carbon, 12, (1.6, 0.75, 1.0)), (fotografia, 16, (1.6, 1.0, 1.33, 2.2)), (estratos, 14, (1.0, 0.75, 1.33)), (yeso, 15, (1.0, 1.6, 0.75)),
]
