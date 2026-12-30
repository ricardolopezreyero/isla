# RLR · Isla La Encantada — Ricardo López Reyero
"""La segunda lámina de hojas de la flora: las que hacían falta para pasar de treinta a más de setenta especies.

  python3 herramientas/materiales/flora_hojas.py            arma la lámina (color, relieve y sus versiones ligeras)
  python3 herramientas/materiales/flora_hojas.py mira x.png  además deja una vista sobre fondo gris para revisarla

No baja nada. Cada hoja se dibuja con su botánica —contorno, nervio central, venas que se curvan hacia la orilla, tejido que se
abomba entre vena y vena— y el grano de su piel sale del escaneo CC0 que ya está en hojas.webp (anturio de Poly Haven). Con esas hojas
se arman ramas, abanicos y racimos, igual que en flora.py pero en dos dimensiones y sin Blender.
Sale: hojas2.webp y hojas2_n.webp (2048×1152), sus «_baja», y los azulejos nuevos dentro de hojas.json con v de 1 a 2 (segunda lámina).
La primera lámina no se toca: también la usan las macetas de los objetos, las casas del árbol y otras capas.
Para agregar una hoja: su receta en AZULEJOS, abajo; y para usarla, su nombre en web/mundo/js/naturaleza/flora.js.
"""
import json, math, os, sys
import cv2
import numpy as np
from PIL import Image
_RLR = "Ricardo López Reyero"
AQUI = os.path.dirname(os.path.abspath(__file__)); SALE = os.path.normpath(os.path.join(AQUI, '../../web/mundo/tex/flora'))
W, H, F = 2048, 1152, 2                                      # lámina y cuántas veces más grande se dibuja antes de reducir

# ── Piel escaneada ──────────────────────────────────────────────────────────────────────────
_a = np.array(Image.open(SALE + '/hojas.webp').convert('RGBA')).astype(np.float32); _j = json.load(open(SALE + '/hojas.json')); _t = _j['anturioB']
_p = _a[int((_t[1] + _t[3] * .30) * 2048):int((_t[1] + _t[3] * .46) * 2048), int((_t[0] + _t[2] * .35) * 2048):int((_t[0] + _t[2] * .75) * 2048), :3] @ np.array([.3, .6, .1], np.float32)
_p = _p / cv2.GaussianBlur(_p, (0, 0), 9); PIEL = np.hstack([np.vstack([_p, _p[::-1]]), np.vstack([_p, _p[::-1]])[:, ::-1]])


def piel(h, w, dx=0): r = int(math.ceil(h / PIEL.shape[0])), int(math.ceil((w + dx) / PIEL.shape[1])); return np.tile(PIEL, r)[:h, dx:dx + w]


def ruido(h, w, esc, r):
    """Manchas suaves de −1 a 1, del tamaño de `esc` pixeles."""
    n = r.randn(max(2, int(h / esc) + 2), max(2, int(w / esc) + 2)).astype(np.float32); return np.clip(cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC) * .6, -1, 1)


def relieve(alto, k):
    """Normal de una superficie a partir de su altura (x a la derecha, y hacia arriba)."""
    alto = alto.astype(np.float32); gx, gy = cv2.Sobel(alto, cv2.CV_32F, 1, 0, ksize=3) * k, -cv2.Sobel(alto, cv2.CV_32F, 0, 1, ksize=3) * k; n = np.dstack([-gx, -gy, np.ones_like(gx)]); return n / np.linalg.norm(n, axis=2, keepdims=True)


# ── Una hoja ────────────────────────────────────────────────────────────────────────────────
def hoja(largo, ancho, perfil, r, verde=(52, 84, 30), vena=(118, 142, 74), venas=9, curva=.55, fuerza=.55, orilla=None, brillo=1.0, peciolo=.0, seco=.0, hoyos=None, paralelas=False, nervio=1.0, grano=1.0):
    """Hoja acostada: base a la izquierda, punta a la derecha. `perfil(t)` = medio ancho de 0 a 1 · `venas` por lado · `curva`: cuánto se
    arquean hacia la punta · `paralelas`: fibras a lo largo (agave, bromelia). Devuelve color con alfa y relieve, en pixeles de trabajo."""
    L, A = int(largo * F), int(ancho * F); x = (np.arange(L, dtype=np.float32) + .5) / L; y = (np.arange(A, dtype=np.float32) + .5) / A * 2 - 1; X, Y = np.meshgrid(x, y)
    t = np.clip((X - peciolo) / (1 - peciolo), 0, 1); m = np.maximum(1e-3, np.array([perfil(v) for v in np.clip((x - peciolo) / (1 - peciolo), 0, 1)], np.float32))[None, :]; s = np.abs(Y) / m
    al = np.clip((1 - s) * m * A / 2 / 1.6, 0, 1) * (X >= peciolo)
    if peciolo > 0: al = np.maximum(al, np.clip((.030 * (1.3 - X) * largo / ancho * 2 - np.abs(Y)) * A / 2, 0, 1) * (X < peciolo + .05))
    pi = 1 + (piel(A, L, r.randint(0, 60)) - 1) * grano; man = ruido(A, L, A * .4, r) * grano
    if paralelas:
        g = r.randn(A).astype(np.float32); g = cv2.GaussianBlur(g[:, None], (0, 0), 1.2)[:, 0] * 1.4; lin = np.repeat(g[:, None], L, 1); v2 = np.clip(lin, 0, 1) * .35; alt = lin * .5; v1 = np.exp(-(Y * A / 2 / (2.2 * F)) ** 2) * .35 * nervio
    else:
        f = (t - curva * .34 * s ** 1.5) * venas; d = np.abs(f - np.round(f)); an = (.9 * F) * venas / L; v2 = np.exp(-(d / an) ** 2) * np.clip(1.15 - s, 0, 1) * (t < .97); alt = np.cos(f * 2 * math.pi) * -.5 * np.clip(1.1 - s, 0, 1)
        fin = np.abs((t * venas * 5 + s * 7) % 1 - .5); v2 = v2 + .12 * (fin < .08); v1 = np.exp(-(Y * A / 2 / (1.5 * F * (1.25 - .9 * t) * nervio + .3)) ** 2)
    ver, ven = np.array(verde, np.float32), np.array(vena, np.float32); k = np.clip(v1 * .85 + v2 * fuerza, 0, 1)[..., None]
    c = ver * (pi * .55 + .45)[..., None] * (1 + .13 * man + .10 * alt * .8)[..., None]; c = c * np.dstack([1 + .10 * man, np.ones_like(man), 1 - .10 * man]); c = c * (1 - k) + ven * k
    if orilla is not None: o = np.clip((s - .80) / .2, 0, 1)[..., None] ** 2; c = c * (1 - o) + np.array(orilla, np.float32) * o
    if seco: o = np.clip(ruido(A, L, 9 * F, r) - (1 - seco) + .8 * s ** 6, 0, 1)[..., None]; c = c * (1 - o) + np.array((132, 92, 48), np.float32) * o
    if hoyos is not None: al = al * hoyos(t, s, X, Y, A, L)
    n = relieve(cv2.GaussianBlur((alt * 1.1 - v1 * 1.2 - v2 * .5) * 2.0 * F + (pi - 1) * 3, (0, 0), 1.0 * F), .16 * brillo)
    lado = np.sign(Y) * np.clip(s, 0, 1) * .22; n[..., 1] -= lado; n /= np.linalg.norm(n, axis=2, keepdims=True)              # las dos alas se abren en V
    return np.dstack([np.clip(c, 0, 255), al * 255]).astype(np.float32), n.astype(np.float32)


OVAL = lambda a=.5, b=1.0: (lambda t: max(0, math.sin(math.pi * min(1, t ** b))) ** a)
LANZA = lambda t: max(0, math.sin(math.pi * t ** .8)) ** .8 * (1 - .15 * t)
REDONDA = lambda t: math.sqrt(max(0, 1 - (2 * t - 1) ** 2)) ** .9
CORAZON = lambda t: min(1, (max(0, t + .01) * 7) ** .5) * max(0, 1 - t ** 1.9) ** .72
CUCHARA = lambda t: max(0, math.sin(math.pi * min(1, .04 + .96 * t ** 1.55))) ** .62


# ── Una lámina de trabajo: pega hojas unas sobre otras ──────────────────────────────────────
class Lienzo:
    def __init__(s, w, h, semilla): s.w, s.h = w * F, h * F; s.c = np.zeros((s.h, s.w, 3), np.float32); s.a = np.zeros((s.h, s.w), np.float32); s.n = np.zeros((s.h, s.w, 3), np.float32); s.n[..., 2] = 1; s.r = np.random.RandomState(semilla)

    def u(s, a=0., b=1.): return a + (b - a) * s.r.rand()

    def pega(s, h, x, y, grados, esc=1.0, tono=(1, 1, 1), aplasta=1.0, sombra=.38, inclina=0.0, corre=0.0):
        """Pone la hoja con su base en (x, y) —fracciones del azulejo, y hacia abajo—, girada (0 = derecha, 90 = arriba). `aplasta`: vista de lado."""
        rgba, n = h; A, L = rgba.shape[:2]; g = math.radians(grados); c, q = math.cos(g), math.sin(g); X, Y = x * s.w, y * s.h; k = esc
        M = np.array([[c * k, q * k * aplasta, X - q * k * aplasta * A / 2 - c * k * L * corre], [-q * k, c * k * aplasta, Y - c * k * aplasta * A / 2 + q * k * L * corre]], np.float32)
        t = [np.array(p) @ M[:, :2].T + M[:, 2] for p in ((0, 0), (L, 0), (0, A), (L, A))]; x0, y0 = np.floor(np.min(t, 0)).astype(int) - 6; x1, y1 = np.ceil(np.max(t, 0)).astype(int) + 7; x0, y0, x1, y1 = max(0, x0), max(0, y0), min(s.w, x1), min(s.h, y1)
        if x1 <= x0 or y1 <= y0: return
        M[:, 2] -= (x0, y0); tam = (int(x1 - x0), int(y1 - y0)); mo = cv2.INTER_AREA if k < .7 else cv2.INTER_LINEAR
        pm = np.dstack([rgba[..., :3] * rgba[..., 3:] / 255, rgba[..., 3]]); o = cv2.warpAffine(pm, M, tam, flags=mo if mo == cv2.INTER_LINEAR else cv2.INTER_LINEAR); al = np.clip(o[..., 3] / 255, 0, 1); co = o[..., :3] / np.maximum(al, 1e-3)[..., None]
        nn = cv2.warpAffine(n, M, tam, flags=cv2.INTER_LINEAR); nx, ny = nn[..., 0] * c - nn[..., 1] * q, nn[..., 0] * q + nn[..., 1] * c; nn = np.dstack([nx - q * inclina, ny + c * inclina, np.maximum(nn[..., 2], .05)]); nn /= np.maximum(np.linalg.norm(nn, axis=2, keepdims=True), 1e-4)
        S = np.s_[y0:y1, x0:x1]
        if sombra: so = cv2.GaussianBlur(al, (0, 0), 3.2 * F); so = np.roll(so, (int(2 * F), int(-1 * F)), (0, 1)); s.c[S] *= (1 - sombra * so * (1 - al))[..., None]
        b = al[..., None]; s.c[S] = s.c[S] * (1 - b) + np.clip(co * np.array(tono, np.float32), 0, 255) * b; s.n[S] = s.n[S] * (1 - b) + nn * b; s.a[S] = s.a[S] * (1 - al) + al

    def vara(s, pts, g0, g1, color=(92, 74, 52)):
        """Ramita: línea que se afina, con lomo claro y su lado en sombra."""
        P = np.array(pts, float) * (s.w, s.h); N = 60; q = np.linspace(0, len(P) - 1, N); i = np.minimum(q.astype(int), len(P) - 2); f = (q - i)[:, None]; Q = P[i] * (1 - f) + P[i + 1] * f; m = np.zeros((s.h, s.w), np.float32); lomo = np.zeros_like(m)
        for k in range(N - 1): g = (g0 + (g1 - g0) * k / N) * F; cv2.line(m, tuple(np.int32(Q[k] * 16)), tuple(np.int32(Q[k + 1] * 16)), 1.0, max(1, int(round(g))), cv2.LINE_AA, 4); cv2.line(lomo, tuple(np.int32((Q[k] - (0, g * .2)) * 16)), tuple(np.int32((Q[k + 1] - (0, g * .2)) * 16)), 1.0, max(1, int(round(g * .4))), cv2.LINE_AA, 4)
        c = np.array(color, np.float32) * (.72 + .5 * cv2.GaussianBlur(lomo, (0, 0), 1.2))[..., None] * piel(s.h, s.w)[..., None]; b = m[..., None]; s.c = s.c * (1 - b) + c * b; s.a = s.a * (1 - m) + m; s.n = s.n * (1 - b) + relieve(cv2.GaussianBlur(m, (0, 0), 1.5) * 4, .3) * b

    def listo(s):
        """Reduce al tamaño final, con el color derramado bajo lo transparente para que las orillas no se ensucien de lejos."""
        w, h = s.w // F, s.h // F; a = cv2.resize(s.a, (w, h), interpolation=cv2.INTER_AREA); c = cv2.resize(s.c * s.a[..., None], (w, h), interpolation=cv2.INTER_AREA) / np.maximum(a, 1e-3)[..., None]; n = cv2.resize(s.n, (w, h), interpolation=cv2.INTER_AREA); n[a < .05] = (0, 0, 1); n /= np.linalg.norm(n, axis=2, keepdims=True); return c, a, n


def derrama(c, a):
    niveles = [(c * (a ** 2)[..., None], a ** 2)]
    while min(niveles[-1][1].shape) > 2: x, w = niveles[-1]; niveles.append((cv2.pyrDown(x), cv2.pyrDown(w)))
    f = niveles[-1][0] / np.maximum(niveles[-1][1], 1e-4)[..., None]
    for x, w in niveles[-2::-1]: f = cv2.resize(f, (w.shape[1], w.shape[0]), interpolation=cv2.INTER_LINEAR); k = np.clip(w * 4, 0, 1)[..., None]; f = x / np.maximum(w, 1e-4)[..., None] * k + f * (1 - k)
    k = np.clip(a * 1.02, 0, 1)[..., None] ** .3; return np.where(a[..., None] > .5, c, f * (1 - k) + c * k)


# ── Recetas ─────────────────────────────────────────────────────────────────────────────────
def tonos(l, lo=.74, hi=1.18, am=.10): k = l.u(lo, hi); y = l.u(-am, am); return (k * (1 + y), k * (1 + y * .2), k * (1 - y))


def rama(l, hojas, n_ram=9, por=6, tam=1.0, abre=(66, 24), largo=.40, roseta=5, capas=2, separa=55, madera=(92, 74, 52), tono=tonos, cuelga=0.0, caida=(.55, 1.0)):
    """Rama en abanico: eje a la derecha, ramitas alternas y hojas por pares; una capa de atrás en penumbra y otra adelante."""
    fase = l.u(0, 6); borde = lambda x, y: .80 + .13 * math.sin(3 * math.atan2(y - .5, x - .5) + fase) + .11 * math.sin(7 * math.atan2(y - .5, x - .5) - fase * 2); eje = lambda t: (.012 + .80 * t, .5 - .022 * math.sin(t * 4 + fase) * t)
    for cp in range(capas):
        fondo = cp < capas - 1; k0 = .62 if fondo else 1.0; todo = []; l.vara([eje(k / 8) for k in range(9)], 4.6, 1.6, madera)
        for i in range(n_ram):
            t = .10 + .90 * (i + l.u()) / n_ram; lado = 1 if (i + cp) % 2 else -1; g = (abre[0] + (abre[1] - abre[0]) * t + l.u(-12, 12)) * lado; L = largo * (.5 + .72 * math.sin(math.pi * min(1, .18 + .78 * t))) * l.u(.7, 1.15); a = eje(t); b = (a[0] + math.cos(math.radians(g)) * L, a[1] - math.sin(math.radians(g)) * L)
            for _ in range(9):
                if (b[0] - .52) ** 2 + (b[1] - .5) ** 2 < (.42 * borde(*b)) ** 2: break
                b = (a[0] + (b[0] - a[0]) * .88, a[1] + (b[1] - a[1]) * .88)
            c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + .02); l.vara([a, c, b], 2.4, 1.0, madera); m = max(1, int(por * L / largo))
            for j in range(m): f = (j + .6) / m; todo.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, g + separa * (1 if j % 2 else -1) * l.u(.7, 1.25)))
            for j in range(roseta): todo.append((b[0], b[1], g + (j - (roseta - 1) / 2) * 140 / max(1, roseta - 1) + l.u(-14, 14)))
        for j in range(roseta + 2): todo.append((*eje(1), (j - (roseta + 1) / 2) * 34 + l.u(-10, 10)))
        for j in range(por): todo.append((*eje(.35 + .6 * j / por), 55 * (1 if j % 2 else -1) + l.u(-12, 12)))
        l.r.shuffle(todo)
        for x, y, g in todo:
            h = hojas[l.r.randint(len(hojas))]; e = tam * l.u(.70, 1.08); Lp = h[0].shape[1] * e
            if cuelga: g = g * (1 - cuelga) - 74 * cuelga + l.u(-10, 10) * cuelga
            for _ in range(4):
                xx, yy = x * l.w + math.cos(math.radians(g)) * Lp, y * l.h - math.sin(math.radians(g)) * Lp
                if ((xx / l.w - .52) / .475) ** 2 + ((yy / l.h - .5) / .49) ** 2 < l.u(.86, 1.12) * borde(xx / l.w, yy / l.h): break                  # contorno con entradas y salidas: ninguna rama es cuadrada ni redonda como plato
                Lp *= .78; e *= .78
            else: continue
            tn = tono(l); l.pega(h, x, y, g, e, tuple(v * k0 for v in tn), l.u(*caida), .42, l.u(-.35, .35))


def r_abanico(l):                                            # palma de abanico: segmentos plegados que nacen de un punto y se separan en la punta
    h = [hoja(300, 26, lambda t: min(1, .40 + 1.5 * t) * (1 - max(0, t - .45) / .55) ** .8, np.random.RandomState(k), (72, 100, 44), (142, 152, 88), venas=2, fuerza=.05, nervio=1.4, seco=.10 if k else .2) for k in range(5)]
    l.vara([(0, .5), (.36, .5)], 7, 6, (112, 122, 66)); N = 46
    for i in np.argsort([-abs(i - (N - 1) / 2) for i in range(N)]):
        g = (i - (N - 1) / 2) / (N - 1) * 2 * 138; R = (.62 * (.80 + .20 * math.cos(math.radians(g * .72)))) * .80 * l.w / (300 * F); l.pega(h[i % 5], .37, .5, g, R * l.u(.92, 1.03) * (1 if abs(g) < 96 else .84), tonos(l, .80, 1.12, .07), 1.12, .5, .30 * (1 if i % 2 else -1))
    l.pega(hoja(60, 34, OVAL(), l.r, (110, 124, 62), venas=5), .335, .5, 0, 1.0)


def r_guarumo(l):                                            # guarumo: nueve lóbulos de cuchara alrededor del peciolo, con las venas bien marcadas
    lb = [hoja(230, 88, lambda t: (.16 + .84 * max(0, math.sin(math.pi * min(1, .02 + .93 * t ** 1.5))) ** .75) * (1 if t < .93 else max(0, 1 - ((t - .93) / .07) ** 2) ** .5), np.random.RandomState(9 + k), (66, 98, 44), (176, 186, 118), venas=15, curva=.4, fuerza=.50, nervio=1.7) for k in range(4)]
    c = (.47, .5); l.vara([(0, .5), c], 7, 6, (142, 130, 80))
    for i in np.argsort([-abs(i - 4) for i in range(9)]): g = (i - 4) * 38.5 + l.u(-5, 5); l.pega(lb[i % 4], *c, g, (.50 if abs(g) < 30 else .46) * l.w / (230 * F), tonos(l, .86, 1.10, .06), 1.0, .45, .1)
    l.pega(hoja(34, 34, REDONDA, l.r, (150, 160, 96), venas=3), .45, .5, 0, 1.0)


def r_uva(l):                                                # uva de mar: hoja redonda y gruesa, de 15 a 20 cm; la vena rojiza apenas se nota y una de cada diez ya madura
    H = [hoja(104, 100, REDONDA, np.random.RandomState(20 + k), v, vena, venas=5, curva=.9, fuerza=f, nervio=1.5, orilla=o) for k, (v, vena, f, o) in enumerate([((58, 98, 50), (128, 106, 68), .34, (84, 104, 56)), ((68, 110, 56), (138, 112, 72), .34, (94, 114, 60)), ((50, 88, 48), (118, 96, 62), .34, (78, 92, 52)), ((100, 98, 46), (138, 82, 54), .45, (122, 84, 46))])]
    rama(l, [H[0], H[1], H[2]] * 3 + [H[3]], 9, 3, .56, (62, 22), .40, 3, separa=66, madera=(122, 104, 86), caida=(.60, 1.0))


def r_mangle(l):                                             # mangle y chicozapote: hoja de cuero, elíptica, de 8 a 12 cm, en rosetas en la punta de cada ramita
    H = [hoja(92, 40, OVAL(.72, .92), np.random.RandomState(30 + k), v, (128, 146, 78), venas=7, fuerza=.10, nervio=1.1) for k, v in enumerate([(66, 104, 44), (80, 118, 50), (56, 92, 43), (114, 126, 52)])]
    rama(l, [H[0], H[1], H[2]] * 5 + [H[3]], 14, 5, .37, (66, 24), .38, 5, separa=52, madera=(110, 84, 66), caida=(.55, 1.0))


def r_larga(l):                                              # hoja larga que cuelga: chicozapote, adelfa, yaca, brote de mango
    H = [hoja(150, 32, LANZA, np.random.RandomState(40 + k), v, (150, 160, 86), venas=16, curva=.35, fuerza=.28, nervio=1.4) for k, v in enumerate([(54, 88, 34), (66, 100, 40), (46, 78, 34), (88, 112, 44)])]
    rama(l, H, 12, 5, .62, (62, 22), .38, 5, separa=44, cuelga=.30, caida=(.5, 1.0))


def r_almendro(l):                                           # almendro de playa: hoja grande de cuchara; unas ya rojas y naranjas antes de caer
    H = [hoja(100, 56, CUCHARA, np.random.RandomState(50 + k), v, (176, 170, 96), venas=8, fuerza=.42, nervio=1.6) for k, v in enumerate([(66, 104, 40), (80, 120, 46), (56, 92, 38), (150, 62, 34), (166, 122, 48)])]
    rama(l, [H[0], H[1], H[2]] * 5 + [H[3], H[4]], 6, 1, .66, (58, 18), .34, 7, separa=50, madera=(118, 100, 82), caida=(.7, 1.0))


def r_bambu(l):                                              # bambú: hojas angostas, en abanico, que cuelgan de varas finas
    H = [hoja(92, 13, LANZA, np.random.RandomState(60 + k), v, (150, 166, 90), venas=3, fuerza=.05, nervio=.8, seco=.1) for k, v in enumerate([(84, 118, 44), (98, 130, 50), (72, 104, 42), (150, 142, 66)])]
    rama(l, [H[0], H[1], H[2], H[0], H[1], H[3]], 11, 5, .92, (48, 14), .44, 6, separa=34, madera=(140, 138, 70), cuelga=.35, caida=(.55, 1.0))


def r_cafe(l):                                               # cafeto, laurel y ramón: hoja ovalada, lustrosa, de orilla ondulada, por pares; unas tiernas y otras hechas
    H = [hoja(100, 40, lambda t: OVAL(.8, .85)(t) * (.93 + .07 * math.sin(t * 60)), np.random.RandomState(70 + k), v, (84, 116, 52), venas=9, curva=.6, fuerza=.30, brillo=1.25, nervio=1.0) for k, v in enumerate([(56, 92, 36), (68, 104, 40), (48, 82, 34), (88, 120, 46)])]
    rama(l, H, 15, 6, .27, (64, 24), .39, 4, separa=62, madera=(96, 82, 60), caida=(.50, 1.0))


def r_racimo(l):                                             # lluvia de oro: racimo que cuelga (azulejo parado), abierto arriba y en botón abajo
    p = hoja(26, 20, CUCHARA, l.r, (240, 196, 40), (214, 150, 24), venas=5, fuerza=.3); b = hoja(15, 12, REDONDA, l.r, (186, 176, 52), (150, 140, 40), venas=3); l.vara([(.5, 0), (.52, .5), (.49, 1)], 2.4, 1.2, (120, 130, 60))
    for i in range(78):
        t = (i + l.u()) / 78; x = .5 + .02 * math.sin(t * 5); y = .02 + .94 * t; g = l.u(0, 360); R = (.40 if t < .7 else .40 * (1 - t) / .3 + .04) * l.u(.35, 1.05); X, Y = x + math.cos(math.radians(g)) * R, y + abs(math.sin(math.radians(g))) * .02 + .01
        l.vara([(x, y), (X, Y)], 1.0, .8, (150, 150, 66))
        if t < .74:
            for q in range(5): l.pega(p, X, Y, q * 72 + g + l.u(-14, 14), l.u(.75, 1.05), tuple(v * l.u(.86, 1.06) for v in (1, 1, 1)), l.u(.6, 1), .3)
        else: l.pega(b, X, Y, g, l.u(.6, 1.1))


def r_monstera(l):                                           # costilla de Adán: corazón con cortes hondos entre las venas y hoyos junto al nervio
    def corta(t, s, X, Y, A, L):
        a = np.ones_like(t); f = (t - .16 * s ** 1.3 + .02) * 8.2; d = np.abs(f - np.round(f)); k = np.round(f); hondo = np.where((k + (Y > 0)) % 2 == 0, .30, .40)
        a *= 1 - (np.abs(Y) < .20 - X * 1.5).astype(np.float32); a *= 1 - ((d < .13 * np.clip((s - hondo) * 4, 0, 1) + .02 * (s > hondo + .05)) & (s > hondo) & (t > .10) & (t < .93)).astype(np.float32); g = (t - .02) * 8.2; dg = np.abs(g - np.round(g)); a *= 1 - (((dg / .15) ** 2 + ((s - .19) / .07) ** 2 < 1) & (t > .2) & (t < .72)).astype(np.float32); return cv2.GaussianBlur(a, (0, 0), 1.0)
    l.pega(hoja(228, 224, lambda t: CORAZON(t), np.random.RandomState(80), (46, 86, 32), (128, 156, 76), venas=8, curva=.5, fuerza=.34, brillo=1.5, nervio=2.0, hoyos=corta), .045, .5, 0, .98); l.vara([(0, .5), (.10, .5)], 5, 4, (110, 134, 60))


def r_cuerno(l):                                             # cuerno de alce: frondas que se bifurcan como astas, cubiertas de vello gris
    m = np.zeros((l.h, l.w), np.float32)
    def asta(x, y, g, L, w, nivel):
        P = [(x, y)]; w1 = w * (.80 if nivel else 1.5)
        for k in range(8):
            q = math.radians(g + (k - 4) * dobla); x += math.cos(q) * L / 8; y -= math.sin(q) * L / 8; P.append((x, y)); a, b = P[-2:]; e = (w + (w1 - w) * k / 7) * (1 if nivel < 3 else 1 - .1 * k); cv2.line(m, (int(a[0] * l.w * 16), int(a[1] * l.h * 16)), (int(b[0] * l.w * 16), int(b[1] * l.h * 16)), 1.0, max(2, int(e * l.w)), cv2.LINE_AA, 4)
        if nivel < 3:
            for s in (1, -1): asta(x, y, g + s * l.u(17, 30), L * l.u(.62, .80), w1 * .60, nivel + 1)
    for g in (54, 27, 0, -27, -54): dobla = l.u(-2, 2); asta(.05, .5, g, .235 if abs(g) < 40 else .19, .045, 0)
    m = np.clip(cv2.GaussianBlur(m, (0, 0), 2.2) * 2 - .5, 0, 1); lomo = cv2.GaussianBlur(np.sqrt(cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5)), (0, 0), 2.0); c = np.array((108, 134, 86), np.float32) * (.72 + .10 * lomo)[..., None] * (1 + .12 * ruido(l.h, l.w, 40, l.r))[..., None] * (piel(l.h, l.w) * .4 + .6)[..., None]; l.c[:] = c; l.a[:] = m; l.n[:] = relieve(lomo * 3, .3)


def r_umbela(l):                                             # papiro: el plumero visto de lado, cientos de hebras que se vencen
    for i in range(230):
        g = l.u(-24, 204); L = l.u(.38, .54); q = math.radians(g); x, y = .5, .60; k = l.u(.75, 1.2); c = (112 * k, 140 * k, 62 * k); P = [(x + math.cos(q) * L * t * .86, y - math.sin(q) * L * t + .26 * t * t * abs(math.cos(q)) ** .6) for t in np.linspace(0, 1, 6)]; l.vara(P, 1.7, .9, c)
        if l.u() < .4: l.pega(hoja(10, 6, OVAL(), l.r, (168, 128, 70), venas=2), *P[-1], g, 1.0, sombra=0)
    for i in range(9): l.pega(hoja(46, 8, LANZA, l.r, (96, 126, 52), venas=2, fuerza=.1), .5, .605, i * 45 / 2 - 0, 1.0)


def r_arbor(l):                                              # helecho arborescente: fronda dos veces dividida
    p = [hoja(20, 7, LANZA, np.random.RandomState(90 + k), v, (120, 146, 70), venas=5, fuerza=.2) for k, v in enumerate([(70, 112, 40), (82, 124, 46), (60, 98, 38)])]; prop = l.h / l.w; l.vara([(0, .5), (.5, .5), (.995, .5)], 4, 1.2, (110, 92, 50))
    for i in range(21):                                      # las pinas van separadas: por entre ellas se ve el cielo, y así se lee helecho y no plátano
        t = (i + .5) / 21; x = .075 + .90 * t; R = .475 * math.sin(math.pi * (.10 + .87 * t)) ** .75
        for s in (1, -1):
            g = (80 - 30 * t + l.u(-3, 3)) * s; q = math.radians(g); L = R / max(.3, abs(math.sin(q))); N = max(5, int(22 * L / .48)); B = lambda f: (x + math.cos(q) * L * f * prop, .5 - math.sin(q) * L * f); l.vara([(x, .5), B(1)], 1.4, .7, (104, 118, 52)); k = l.u(.84, 1.12)
            for j in range(N):
                f = (j + .5) / N; e = .60 * math.sin(math.pi * min(1, .30 + .66 * f)) ** .8
                for z in (1, -1): l.pega(p[(i + j) % 3], *B(f), g + z * 62, e, (k, k, k), 1.0, .2)


def r_bejuco(l):                                             # bejuco con hojas (azulejo parado): cuelga del dosel
    h = [hoja(27, 20, CORAZON, np.random.RandomState(100 + k), v, (140, 160, 84), venas=5, fuerza=.4) for k, v in enumerate([(66, 100, 38), (80, 116, 44), (54, 88, 36)])]; C = lambda t, f: (.5 + .16 * math.sin(t * 7 + f), t)
    for f in (0, 2.4): l.vara([C(t, f) for t in np.linspace(0, 1, 16)], 2.6, 1.8, (104, 86, 58))
    for i in range(54): t = (i + l.u()) / 54 * .96; x, y = C(t, 0 if i % 2 else 2.4); l.pega(h[i % 3], x, y, -90 + 72 * (1 if i % 4 < 2 else -1) + l.u(-22, 22), l.u(.7, 1.12), tonos(l), l.u(.6, 1))


def r_cinta(l):                                              # hoja en tira, opaca: bromelia, piña, pandano, lirio, cordilina. El ancho y la punta los da la geometría
    w, h = l.w // F, l.h // F; l.pega(hoja(w * 1.02, h * 1.1, lambda t: 1, np.random.RandomState(110), (176, 186, 164), (216, 222, 200), paralelas=True, nervio=1.2, grano=.25), -.01, .5, 0, 1.0); l.a[:] = 1


def r_agave(l):                                              # penca de agave: azul ceniza, con su espina en la punta y dientes en la orilla
    per = lambda t: (.62 + .38 * math.sin(math.pi * min(1, .15 + t * .95))) * (1 - t ** 3.2) ** .9; esp = hoja(15, 8, lambda t: (1 - t) ** .9, l.r, (74, 44, 30), (100, 60, 40), venas=2)
    for i in range(24):
        t = .10 + .82 * i / 24
        for s in (1, -1): l.pega(esp, .01 + .93 * t, .5 - s * per(t) * .40, s * 62, l.u(.8, 1.1), sombra=0)
    l.pega(hoja(l.w / F * .94, l.h / F * .88, per, np.random.RandomState(111), (118, 146, 128), (146, 172, 152), paralelas=True, nervio=.6, orilla=(150, 160, 112)), .005, .5, 0, 1.0); l.pega(hoja(24, 9, lambda t: (1 - t) ** .8, l.r, (60, 36, 26), venas=2), .925, .5, 0, 1.0)


def r_clara(l):                                              # hoja ancha en gris claro: se tiñe del color que haga falta (cordilina, brácteas grandes)
    l.pega(hoja(l.w / F * .99, l.h / F * .96, OVAL(.72, .82), np.random.RandomState(112), (196, 198, 190), (240, 240, 232), venas=20, curva=.6, fuerza=.42, nervio=1.4, grano=.25), .004, .5, 0, 1.0)


def r_espinas(l):                                            # piel de cacto, opaca: verde cenizo con sus areolas y sus espinas
    c = np.array((98, 128, 78), np.float32); l.c[:] = c * (piel(l.h, l.w) * .5 + .5)[..., None] * (1 + .12 * ruido(l.h, l.w, 40, l.r))[..., None]; l.a[:] = 1
    for i in range(3):
        for j in range(4):
            x, y = (i + .5 + .5 * (j % 2)) / 3 % 1, (j + .5) / 4; cv2.circle(l.c, (int(x * l.w), int(y * l.h)), 3 * F, (196, 180, 140), -1, cv2.LINE_AA)
            for k in range(9): g = k * 40 + l.u(-15, 15); q = math.radians(g); L = l.u(.05, .12); l.vara([(x, y), (x + math.cos(q) * L, y + math.sin(q) * L)], .9, .6, (226, 214, 178))
    l.a[:] = 1


def r_pezuna(l): l.pega(hoja(108, 106, lambda t: REDONDA(min(1, t * .97)) if t < .82 else REDONDA(.8) * (1 - ((t - .82) / .18) ** 2 * .45), np.random.RandomState(113), (76, 118, 48), (170, 184, 104), venas=6, curva=.8, fuerza=.45, nervio=1.4, hoyos=lambda t, s, X, Y, A, L: 1 - ((X > .80 + np.abs(Y) * .75) & (X > .8)).astype(np.float32)), .02, .5, 0, 1.0)      # riñonina: hoja partida en la punta, como huella de cabra


def r_espata(l): l.pega(hoja(108, 106, CORAZON, np.random.RandomState(114), (206, 202, 198), (236, 232, 226), venas=6, curva=.9, fuerza=.30, brillo=1.8, nervio=1.0, grano=.25, hoyos=lambda t, s, X, Y, A, L: 1 - (np.abs(Y) < .20 - X * 1.35).astype(np.float32)), .02, .5, 0, 1.0)                                                                                                                 # la «flor» del anturio, en blanco para teñirla


def r_citrico(l):                                            # limonero, mandarino y toronjo: hoja elíptica, gruesa y lustrosa, con su peciolo de alita; unas tiernas, casi amarillas
    def per(t): return .20 * math.sin(math.pi * min(1, t / .15)) ** .7 if t < .15 else max(.03, OVAL(.74, .88)((t - .15) / .85) * (.97 + .03 * math.sin(t * 46)))
    H = [hoja(112, 50, per, np.random.RandomState(120 + k), v, w, venas=8, curva=.55, fuerza=f, brillo=1.7, nervio=1.35, grano=.7) for k, (v, w, f) in enumerate([((50, 92, 30), (132, 156, 70), .24), ((60, 104, 34), (142, 164, 76), .24), ((42, 80, 28), (118, 144, 64), .22), ((106, 142, 48), (170, 186, 98), .20)])]
    rama(l, [H[0], H[1], H[2]] * 4 + [H[3]], 8, 3, .60, (64, 22), .38, 4, separa=58, madera=(96, 104, 56), caida=(.58, 1.0))


def r_manzano(l):                                            # manzano: hoja ovalada, mate, de orilla dentada, en rosetas sobre espolones; algunas dejan ver el envés cenizo
    def per(t): return OVAL(.62, .80)(t) * (1 - .055 * ((t * 24) % 1))
    H = [hoja(100, 58, per, np.random.RandomState(130 + k), v, w, venas=8, curva=.75, fuerza=f, brillo=.85, nervio=1.15, peciolo=.20, grano=1.25) for k, (v, w, f) in enumerate([((78, 108, 50), (138, 154, 92), .36), ((90, 120, 56), (150, 164, 100), .36), ((66, 96, 46), (126, 142, 84), .36), ((132, 150, 108), (166, 176, 134), .45)])]
    rama(l, [H[0], H[1], H[2]] * 3 + [H[3]], 8, 3, .54, (60, 22), .38, 5, separa=60, madera=(112, 88, 70), caida=(.52, 1.0))


def r_aguacate(l):                                           # aguacate: hoja larga de un palmo, verde muy oscuro, que cuelga en ramilletes de la punta; el brote nuevo sale cobrizo
    H = [hoja(150, 56, lambda t: OVAL(.80, .84)(t) * (.97 + .03 * math.sin(t * 38)), np.random.RandomState(140 + k), v, w, venas=9, curva=.62, fuerza=.34, brillo=1.35, nervio=1.5, peciolo=.13, grano=.8) for k, (v, w) in enumerate([((40, 74, 32), (128, 146, 78)), ((50, 88, 36), (142, 160, 86)), ((34, 64, 30), (112, 132, 70)), ((122, 96, 48), (170, 142, 84))])]
    rama(l, [H[0], H[1], H[2]] * 6 + [H[3]], 7, 2, .72, (56, 18), .36, 6, separa=46, cuelga=.24, madera=(108, 112, 66), caida=(.55, 1.0))


# nombre: (ancho, alto, receta, cuánta luz deja pasar)
AZULEJOS = {
    'abanico': (360, 360, r_abanico, .7), 'guarumo': (360, 360, r_guarumo, .9), 'ramaUva': (360, 360, r_uva, .35), 'ramaMangle': (360, 360, r_mangle, .6), 'ramaLarga': (360, 360, r_larga, .8), 'racimoOro': (144, 360, r_racimo, .9),
    'ramaAlmendro': (232, 232, r_almendro, 1.0), 'ramaBambu': (232, 232, r_bambu, 1.0), 'ramaCafe': (232, 232, r_cafe, .6), 'monsteraD': (232, 232, r_monstera, .7), 'cuerno': (232, 232, r_cuerno, .5), 'umbela': (232, 232, r_umbela, .8), 'frondaArbor': (440, 176, r_arbor, .7),
    'ramaCitrico': (360, 360, r_citrico, .62), 'ramaManzano': (360, 360, r_manzano, .85), 'ramaAguacate': (360, 360, r_aguacate, .55),
    'bejuco': (88, 232, r_bejuco, .9), 'cinta': (368, 104, r_cinta, .5), 'pencaAgave': (368, 104, r_agave, .1), 'hojaClara': (240, 104, r_clara, .8), 'espinas': (104, 104, r_espinas, .02), 'pezuna': (112, 112, r_pezuna, .9), 'espata': (112, 112, r_espata, .7),
}


def acomoda():
    """Lugar de cada azulejo: por renglones, de los altos a los bajos."""
    sitio, renglones = {}, []                                # renglón: [y, alto, x libre]
    for n, (w, h, *_) in sorted(AZULEJOS.items(), key=lambda q: (-q[1][1], -q[1][0])):
        w2, h2 = w + 16, h + 16; r = next((r for r in renglones if r[1] >= h2 and r[2] + w2 <= W and r[1] - h2 < 90), None)
        if r is None: r = [sum(q[1] for q in renglones), h2, 0]; renglones.append(r)
        assert r[0] + r[1] <= H, f'no cabe {n}'; sitio[n] = (r[2] + 8, r[0] + 8); r[2] += w2
    print('ocupado hasta', sum(q[1] for q in renglones), 'de', H, renglones); return sitio


def main():
    C, A, N, G = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32), np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32); N[..., 2] = 1; J = {k: v for k, v in _j.items() if v[1] < 1}
    for n, (x, y) in acomoda().items():
        w, h, receta, luz = AZULEJOS[n]; l = Lienzo(w, h, sum(map(ord, n))); receta(l); c, a, nn = l.listo(); S = np.s_[y:y + h, x:x + w]; C[S], A[S], N[S], G[S] = c, a, nn, luz
        J[n] = [round((x + .5) / W, 6), round(1 + (y + .5) / H, 6), round((w - 1) / W, 6), round((h - 1) / H, 6)]
        if n in ('cinta', 'espinas'): S2 = np.s_[y - 8:y + h + 8, x - 8:x + w + 8]; C[S2] = np.pad(c, ((8, 8), (8, 8), (0, 0)), 'edge'); A[S2] = 1; G[S2] = luz                                   # opacos: el margen repite la orilla
    lum = (C @ np.array([.3, .6, .1], np.float32))[..., None]; C = lum + (C - lum) * .86                  # sobrias, como la primera lámina: el revelado de la isla ya aviva
    C = derrama(C, A); G = np.maximum(G, cv2.dilate(G, np.ones((17, 17)))); col = np.dstack([np.clip(C, 0, 255), A * 255]).astype(np.uint8); nor = np.dstack([N[..., 0] * 127.5 + 127.5, N[..., 1] * 127.5 + 127.5, G * 255]).clip(0, 255).astype(np.uint8)
    c, n = Image.fromarray(col), Image.fromarray(nor)
    c.save(SALE + '/hojas2.webp', quality=86, method=6, exact=True, alpha_quality=80); n.save(SALE + '/hojas2_n.webp', quality=78, method=6)
    c2 = cv2.resize(col.astype(np.float32), (W // 2, H // 2), interpolation=cv2.INTER_AREA).astype(np.uint8); Image.fromarray(c2).save(SALE + '/hojas2_baja.webp', quality=76, method=6, exact=True, alpha_quality=60); n.resize((W // 4, H // 4), Image.BOX).save(SALE + '/hojas2_n_baja.webp', quality=74, method=6)
    json.dump(J, open(SALE + '/hojas.json', 'w'), separators=(',', ':'))
    if 'mira' in sys.argv: f = Image.new('RGBA', c.size, (150, 156, 168, 255)); f.alpha_composite(c); f.convert('RGB').save(sys.argv[sys.argv.index('mira') + 1]); n.save(sys.argv[sys.argv.index('mira') + 1].replace('.png', '_n.png'))
    for q in sorted(os.listdir(SALE)): print(f'{os.path.getsize(os.path.join(SALE, q)) / 1024:8.0f} KB  {q}')


if __name__ == '__main__': main()
