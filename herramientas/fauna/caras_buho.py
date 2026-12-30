# RLR · Isla La Encantada — Ricardo López Reyero
# La pintura fina de los búhos: media cara, nuca, ojos y doce plumas sueltas por especie. La llama aves.py; aquí no se corre nada.
# Media cara (256 × 256): x del centro a la orilla, y de la frente a la barba. La otra mitad es su espejo. Plumas sueltas (56 × 128): nacen arriba, la punta abajo.
# Los lugares en la lámina y el orden de las plumas son los mismos de web/mundo/js/naturaleza/cuerpo_buho.js. Todo es pintura propia.
import cv2
import numpy as np

from aves import h, mez, ruido, sm

_RLR = "Ricardo López Reyero"
CASA = {"cornudo": 0, "anteojos": 1, "bajeno": 2}
PLUMAS = ["pecho", "pecho", "pecho", "dorso", "dorso", "dorso", "nuca", "borde", "garganta", "ceja", "penacho", "plumon"]
TONOS = {
    "cornudo": dict(iris="#ffc414", parpado="#a9865a", dorso="#7b5e42", oscuro="#2c1f16", claro="#d9c29c", pecho="#dcc7a2", barra="#3b2a1e", rojizo="#b9783c", blanco="#f3ead8", plumon="#d8bd90"),
    "anteojos": dict(iris="#ff9d16", parpado="#4d3524", dorso="#4b3423", oscuro="#26180f", claro="#6b4d34", pecho="#f0cd90", barra="#d9ad6c", rojizo="#5a3f2a", blanco="#fbf5e8", plumon="#f3dcae"),
    "bajeno": dict(iris="#ffd42a", parpado="#a98256", dorso="#8b5c37", oscuro="#5a381f", claro="#e6cda4", pecho="#f7f0e3", barra="#7d4e2c", rojizo="#a86e42", blanco="#fbf7ee", plumon="#efe2ca"),
}


def _tira(C, m, col, k=1.): m = (np.clip(m, 0, 1) * k)[..., None]; return C * (1 - m) + (h(col) if isinstance(col, str) else col) * m


def _trazo(x, y, pts, an):
    """Qué tan cerca está cada punto de una línea quebrada (1 = encima)."""
    d = np.full(x.shape, 9., np.float32)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]): dx, dy = x1 - x0, y1 - y0; t = np.clip(((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy), 0, 1); d = np.minimum(d, np.hypot(x - x0 - t * dx, y - y0 - t * dy))
    return 1 - sm(.45, 1.15, d / an)


def cara(e, sem):
    """El plato de la cara: filamentos que salen del ojo, cerco oscuro y las cejas blancas de cada especie."""
    n, T, C_ = 768, TONOS[e["id"]], e["cabeza"]; r_ = np.random.default_rng(sem); s0 = np.sin(C_["disco"]); ex, ey, er = C_["ojo"][0] / (C_["r"][0] * s0), C_["ojo"][1] / (C_["r"][1] * s0), C_["ojo"][2] / (C_["r"][0] * s0)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32); x = (x + .5) / n; y = 1 - 2 * (y + .5) / n; a, r = np.arctan2(y - ey, x - ex), np.hypot(x - ex, y - ey); ro = np.hypot(x, y)
    N = ruido(r_, 96, 1400, 4.5, 34); N[:, -40:] = N[:, -40:] * np.linspace(1, 0, 40) + N[:, :1] * np.linspace(0, 1, 40); heb = cv2.remap(N, ((a + np.pi) / (2 * np.pi) * 1399 + 5 * np.sin(r * 9)).astype(np.float32), np.clip(r * 60, 0, 95).astype(np.float32), cv2.INTER_CUBIC); ond = ruido(r_, n, n, 90, 90) * .05 + heb * .035
    if e["id"] == "cornudo":
        C = mez(h("#cfa871"), h("#a5622c"), sm(er, .55, r + ond)[..., None]); C = _tira(C, sm(.62, .84, r + ond), "#7d4822", .55); C *= (1 + .34 * heb)[..., None]; gris = (1 - sm(.20, .42, x + ond)) * sm(-.75, -.45, y) * (1 - sm(.02, .22, y)); C = _tira(C, gris * (.62 + .5 * heb), "#e6dcc8", .9)
        C = _tira(C, _trazo(x, y, [(.02, .02), (.15, .36), (.42, .62), (.80, .74)], .125 + ond * .9), T["blanco"], .95); C = _tira(C, sm(.55, .9, y - .55 * x + ond * 2), "#4a3222", .9); C = _tira(C, sm(.80, .92, ro + ond * 1.2) * sm(.38, .62, x) * (1 - sm(.55, .85, -y)), "#150e0a", .96); C = _tira(C, sm(.70, .86, -y + ond), T["blanco"], .9)
    elif e["id"] == "anteojos":
        C = np.ones((n, n, 3), np.float32) * h("#3f2b1d"); C *= (1 + .30 * heb)[..., None]; C = _tira(C, sm(.86, .97, ro + ond), "#20140c", .8)
        C = _tira(C, _trazo(x, y, [(.03, -.08), (.12, .20), (.30, .44), (.58, .56), (.88, .50)], .150 * (1 - .35 * x) + ond), T["blanco"], .97); C = _tira(C, _trazo(x, y, [(.05, -.20), (.17, -.46), (.38, -.70), (.62, -.76)], .115 + ond), T["blanco"], .97); C = _tira(C, _trazo(x, y, [(.0, .10), (.0, .9)], .055 + ond * .5), "#2c1c12", .9)
    else:
        C = mez(h("#c49a6a"), h("#a06c42"), sm(.2, .7, r)[..., None]) * (1 + .22 * heb)[..., None]; C = _tira(C, sm(.15, .55, heb) * sm(er * 1.3, .4, r), "#f2e4c8", .60); C = _tira(C, (np.abs(np.sin(r * 26 + ond * 40)) > .8) * sm(.3, .4, r) * 1., "#7a4c2b", .35)
        C = _tira(C, _trazo(x, y, [(.03, -.02), (.12, .30), (.34, .52), (.66, .56)], .115 + ond), T["blanco"], .96); C = _tira(C, _trazo(x, y, [(.06, -.30), (.26, -.62), (.60, -.66)], .13 + ond), T["blanco"], .85); C = _tira(C, sm(.55, .85, y - .2 * x + ond), T["dorso"], .9)
    C *= (1 - .42 * np.exp(-((r - er * 1.05) / (er * .55))**2))[..., None]; C = _tira(C, 1 - sm(er * 1.12, er * 1.42, r + ond * .4), "#17100c", .93)      # el pellejo oscuro alrededor del ojo
    ojo_ = ojo(T, 200)[..., :3]; q = np.clip((x - ex) / er * .5 + .5, 0, .999), np.clip(.5 - (y - ey) / er * .5 * (C_["r"][1] / C_["r"][0]), 0, .999); O = ojo_[(q[1] * 200).astype(int), (q[0] * 200).astype(int)]; m = (1 - sm(.88, 1., np.hypot((x - ex) / er, (y - ey) / er * C_["r"][1] / C_["r"][0])))[..., None]; C = C * (1 - m) + O * m
    return cv2.resize(np.dstack([np.clip(C, 0, 1), np.ones((n, n), np.float32)]), (256, 256), interpolation=cv2.INTER_AREA)


def ojo(T, n=84):
    k = 4; N = n * k; y, x = np.mgrid[0:N, 0:N].astype(np.float32); x = (x + .5) / N * 2 - 1; y = 1 - (y + .5) / N * 2; d = np.hypot(x, y) * 42 / 39; a = np.arctan2(y, x); r = np.random.default_rng(9); fib = np.interp(a, np.linspace(-np.pi, np.pi, 160), r.standard_normal(160)) * .5 + .5 * np.interp(a, np.linspace(-np.pi, np.pi, 60), r.standard_normal(60))
    c = h(T["iris"]) * (1.10 - .30 * sm(.55, .86, d) + .07 * fib * sm(.45, .6, d))[..., None]; c = c * (1 - (.55 * np.exp(-((d - .56) / .05)**2))[..., None] * h("#0f6fff") * .5); c = _tira(c, sm(.80, .90, d), "#100b08"); c = _tira(c, 1 - sm(.52, .55, d), "#040303"); return cv2.resize(np.dstack([np.clip(c, 0, 1), np.ones((N, N), np.float32)]), (n, n), interpolation=cv2.INTER_AREA)


def parpado(T, n=84):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32); x = (x + .5) / n * 2 - 1; y = 1 - (y + .5) / n * 2; r = np.random.default_rng(4); c = h(T["parpado"]) * (1 + .16 * ruido(r, n, n, 3, 14) - .25 * sm(.55, 1, np.hypot(x, y)))[..., None]; return np.dstack([np.clip(c, 0, 1), np.ones((n, n), np.float32)])


def nuca(e, sem):
    """La cabeza por atrás (media): el centro de la nuca a la izquierda, arriba la coronilla."""
    n, T = 480, TONOS[e["id"]]; r = np.random.default_rng(sem); y, x = np.mgrid[0:n, 0:n].astype(np.float32); x = (x + .5) / n; y = 1 - 2 * (y + .5) / n; C = np.ones((n, n, 3), np.float32) * h(T["dorso"]) * .8
    if e["id"] == "cornudo": C = _tira(C, sm(-.1, .5, ruido(r, n, n, 40, 60)), T["oscuro"], .75); C = _tira(C, sm(.2, .6, ruido(r, n, n, 22, 40)), T["claro"], .5)
    elif e["id"] == "bajeno":
        C = _tira(C, sm(.35, .7, ruido(r, n, n, 14, 60)) * sm(-.1, .2, y), T["claro"], .85); o = np.hypot((x - .40) / .17, (y + .16) / .19); C = _tira(C, 1 - sm(1.0, 1.35, np.hypot((x - .40) / .19, (y + .20) / .24)), T["blanco"], .95); C = _tira(C, 1 - sm(.85, 1.05, o), "#140d09", .97)       # los ojos falsos de la nuca
    C *= (1 + .12 * ruido(r, n, n, 5, 26))[..., None]; return cv2.resize(np.dstack([np.clip(C, 0, 1), np.ones((n, n), np.float32)]), (160, 160), interpolation=cv2.INTER_AREA)


def pluma(clase, T, sem, quien):
    """Una pluma suelta con sus barbas y su orilla deshilachada."""
    W, A = 280, 640; r = np.random.default_rng(sem); y, x = np.mgrid[0:A, 0:W].astype(np.float32); t = (y + .5) / A; x = ((x + .5) / W * 2 - 1) * 1.03; ax = np.abs(x); lado = (x > 0).astype(int)
    fina, desh = {"penacho": (.86, .30), "ceja": (.72, .50), "plumon": (.94, .46), "garganta": (.86, .52), "borde": (.80, .50), "nuca": (.84, .36), "pecho": (.90, .40), "dorso": (.94, .24)}.get(clase, (.95, .3)); tope = .25 if clase == "penacho" else .60 if clase != "ceja" else .5
    w = np.where(t < tope, mez(.50, fina, sm(0, .42, t)), fina * np.sqrt(np.clip(1 - np.maximum(0, (t - tope) / (.985 - tope))**(1.15 if clase == "penacho" else 1.5 if clase == "ceja" else 2.1), 0, 1))); b = t - .30 * ax * (1.4 if clase == "penacho" else 1); f = np.clip(b * 74, 0, 90); j = f.astype(int); al = r.random((2, 100)) * .75 + .25 * r.random((2, 100)); peine = al[lado, j] * (.4 + .6 * np.abs(f - j - .5) * 2)
    alfa = (ax < w * (1 - desh * peine)) & (t < .99 - desh * .16 * r.random(60)[np.clip(((x + 1.05) * 28).astype(int), 0, 59)]); barba = 1 + .10 * np.sin(b * 74 * 2 * np.pi) + .16 * (r.random((2, 100))[lado, j] - .5) - .16 * (ax / np.maximum(w, .05))**3
    o = ruido(r, A, W, 70, 60) * .05 + .022 * np.sin(b * 74 * 6.28); C = np.ones((A, W, 3), np.float32); cn = "#c9b48e"
    if clase == "pecho":
        C *= h(T["pecho"])
        if quien == "cornudo":
            C = _tira(C, sm(.1, .55, ruido(r, A, W, 120, 90)), T["rojizo"], .42)
            for k, g in ((.28, .030), (.46, .036), (.64, .040), (.83, .046)): C = _tira(C, 1 - sm(g * .7, g * 1.25, np.abs(t + .10 * ax * ax - k + o)), T["barra"], .92)
        elif quien == "anteojos": C = _tira(C, sm(.55, .95, t + o), "#f8e2b4", .7); C = _tira(C, sm(.2, .6, ruido(r, A, W, 90, 40)), T["barra"], .25)
        else: C = _tira(C, (1 - sm(.30, .46, ax + o + .10 * np.abs(t - .6))) * (1 - sm(.88, .96, t)), T["barra"], .95)
    elif clase in ("dorso", "nuca"):
        C *= h(T["dorso"])
        if quien == "cornudo": C = _tira(C, 1 - sm(.18, .42, ax + 1.6 * o + .25 * np.abs(np.sin(t * 13))), T["oscuro"], .92); C = _tira(C, sm(.05, .45, ruido(r, A, W, 26, 14)) * sm(.35, .7, ax), T["claro"], .75); C = _tira(C, sm(.86, .95, t + o), T["claro"], .55)
        elif quien == "anteojos": C = _tira(C, sm(.55, .95, np.maximum(ax / np.maximum(w, .1), t) + o), T["claro"], .6); C = _tira(C, 1 - sm(.05, .3, ax), T["oscuro"], .5)
        elif clase == "nuca": C = _tira(C, (1 - sm(.13, .24, ax + o)) * sm(.45, .6, t), T["blanco"], .9)
        else: C = _tira(C, 1 - sm(.7, 1.05, np.hypot((ax - .42) / .26, (t - .72) / .10) + o), T["blanco"], .85); C = _tira(C, sm(.88, .97, t), T["oscuro"], .4)
    elif clase == "borde":
        base = {"cornudo": "#8a5227", "anteojos": "#3a2718", "bajeno": "#9a6a42"}[quien]; C *= h(base); C = _tira(C, sm(.30, .55, t + o * 2), {"cornudo": "#130d09", "anteojos": "#1d120b", "bajeno": "#6a4326"}[quien], .97); C = _tira(C, sm(.80, .92, t + o * 2), T["dorso"], .85)
    elif clase == "garganta": C *= h(T["blanco"]); C = _tira(C, 1 - sm(.02, .06, np.abs(t - .86 + o)), T["barra"], .55 if quien == "cornudo" else .0)
    elif clase == "ceja": C *= h(T["blanco"]); C = _tira(C, sm(.70, .95, t + o * 2), T["oscuro"] if quien == "cornudo" else T["blanco"], .55)
    elif clase == "penacho": C *= h("#2a1b12"); C = _tira(C, sm(.34, .66, ax / np.maximum(w, .1) + o * 2) * (1 - sm(.80, 1., t)), "#a9743f", .9); cn = "#0c0806"
    else: C *= h(T["plumon"]); C = _tira(C, 1 - sm(.018, .05, np.abs(((t * 3.2) % 1) - .5) * .3 + o), T["barra"], .40 if quien == "cornudo" else .0)
    C *= (barba * (.80 + .20 * sm(.0, .5, t)))[..., None]; can = np.exp(-(x / (.030 * (1.1 - t)))**2) * (1 - sm(.88, .97, t)); C = _tira(C, can, cn, .35 if clase not in ("ceja", "plumon", "garganta") else .0)
    a = cv2.resize(alfa.astype(np.float32), (56, 128), interpolation=cv2.INTER_AREA); C = cv2.resize(np.clip(C, 0, 1), (56, 128), interpolation=cv2.INTER_AREA); return np.dstack([C, np.clip(a * 1.25, 0, 1)])                       # el color va completo hasta la orilla: de lejos no sale halo


def laminas(especies):
    """Dos cuadros de 512: las caras (con ojos y párpados) y las plumas sueltas."""
    K, S = np.zeros((512, 512, 4), np.float32), np.zeros((512, 512, 4), np.float32)
    for e in especies:
        if e["id"] not in CASA: continue
        q, T = CASA[e["id"]], TONOS[e["id"]]; x, y = q % 2 * 256, q // 2 * 256; K[y:y + 256, x:x + 256] = cara(e, 40 + q); K[256:340, 256 + q * 84:340 + q * 84] = ojo(T); K[340:424, 256 + q * 84:340 + q * 84] = parpado(T)
        for i, c in enumerate(PLUMAS): a, b = q * 170 + i % 3 * 56, i // 3 * 128; S[b:b + 128, a:a + 56] = pluma(c, T, 100 * q + i, e["id"])
    return K, S
