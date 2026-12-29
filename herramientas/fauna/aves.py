# RLR · Isla La Encantada — Ricardo López Reyero
# El taller de las aves: pinta el plumaje de cada especie de data/aves.json y lo deja en una sola lámina para el mundo.
#   python3 herramientas/fauna/aves.py                 → web/mundo/tex/fauna/plumas.webp (y _baja) + web/mundo/datos/aves.json
#   python3 herramientas/fauna/aves.py --lamina /ruta  → además una lámina con los cuadros en grande, para mirarlos
# Una especie nueva: su renglón en data/aves.json (la forma) y aquí una función con su mismo id (el plumaje). Todo es pintura propia: no se bajó nada.
# Cada especie ocupa un cuadro de 512 (medidas en AREAS): el cuerpo extendido (a lo largo, de la cola al pico; de arriba abajo, del lomo al vientre), los parches
# (ojo, pata, párpado, pico de búho), el ala por arriba y por abajo (del hombro a la punta; del borde de ataque al de salida), el ala plegada y media cola por arriba y por abajo.
# En el cuerpo la transparencia guarda el tornasol (1 = mate, 0.6 = tornasol completo); en alas y cola, la silueta de las plumas.
import json
import os
import sys
import zlib

import cv2
import numpy as np
from PIL import Image

_RLR = "Ricardo López Reyero"
RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
L, COL, FIL = 512, 5, 5
AREAS = {"cuerpo": (0, 0, 512, 160), "parches": (0, 160, 512, 32), "ala": (0, 192, 256, 160), "ala_abajo": (256, 192, 256, 160), "plegada": (0, 352, 256, 160), "cola": (256, 352, 128, 160), "cola_abajo": (384, 352, 128, 160)}


def h(t): t = t.lstrip("#"); return np.array([int(t[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mez(a, b, t): return a + (b - a) * t


def ruido(r, alto, ancho, gx, gy):
    """Ruido suave de −1 a 1, con granos de gx × gy del cuadro."""
    a = r.standard_normal((max(2, int(alto / gy)) + 2, max(2, int(ancho / gx)) + 2)).astype(np.float32); return np.clip(cv2.resize(a, (ancho, alto), interpolation=cv2.INTER_CUBIC) * .6, -1, 1)


class Cuerpo:
    """El cuerpo extendido. u: 0 cola … 0.5 cuello … 0.82 base del pico … 1 punta del pico. v: 0 lomo … 1 vientre."""
    def __init__(s, base, sem):
        s.H, s.W = 320, 1024; s.v, s.u = np.mgrid[0:s.H, 0:s.W].astype(np.float32); s.u = (s.u + .5) / s.W; s.v = (s.v + .5) / s.H
        s.C = np.ones((s.H, s.W, 3), np.float32) * h(base); s.I = np.zeros((s.H, s.W), np.float32); s.r = np.random.default_rng(sem); s.onda = ruido(s.r, s.H, s.W, 60, 40) * .012 + ruido(s.r, s.H, s.W, 12, 5) * .006
    def z(s, u0=-1, u1=2, v0=-1, v1=2, b=.03):
        u, v = s.u + s.onda, s.v + s.onda; return sm(u0 - b, u0 + b, u) * (1 - sm(u1 - b, u1 + b, u)) * sm(v0 - b, v0 + b, v) * (1 - sm(v1 - b, v1 + b, v))
    def m(s, u, v, ru, rv, b=.25, limpio=False):
        k = 0 if limpio else 1; d = np.hypot((s.u + s.onda * k - u) / ru, (s.v + s.onda * k - v) / rv); return 1 - sm(1 - b, 1 + b, d)
    def pon(s, m, col, k=1): m = np.broadcast_to(np.float32(m * k), (s.H, s.W))[..., None]; s.C = s.C * (1 - m) + (h(col) if isinstance(col, str) else col) * m; return s
    def iris(s, m, k=1): s.I = np.maximum(s.I, m * k); return s
    def plumas(s, k=.16, nu=24, nv=13, filo=None, kf=.3, hasta=.80):
        """Plumitas traslapadas como tejas; en la cabeza, más chicas. filo: color de la orilla de cada pluma."""
        U = s.u * nu + np.maximum(s.u - .46, 0) * nu * 2.2; f = np.floor(U); V = s.v * nv * (1 + .8 * sm(.45, .6, s.u)) + .5 * (f % 2) + ruido(s.r, s.H, s.W, 40, 40) * .12; x = V - np.floor(V) - .5; y = U - f; borde = y - 1.3 * x * x * 1.6
        orilla = np.exp(-((borde - .10) / .10)**2); sombra = np.exp(-((borde + .06) / .12)**2); raya = ruido(s.r, s.H, s.W, 22, 2.2); az = np.random.default_rng(5).random((200, 90))[f.astype(int) % 200, np.floor(V).astype(int) % 90]
        cuerpo = 1 - sm(hasta - .03, hasta, s.u); fino = 1 - .55 * sm(.5, .68, s.u); s.C = s.C * (1 + cuerpo * fino * (k * (.7 * orilla - 1.0 * sombra) + k * .55 * (az - .5) + k * .35 * raya))[..., None]
        if filo: s.pon(orilla * cuerpo * fino * kf, filo)
        return s
    def barras(s, m, col, nu=20, nv=9, k=.8, grueso=.32):
        """Barras cortas atravesadas, pluma por pluma (búhos, pechos barreteados)."""
        U = (s.u + s.onda * .6) * nu + .35 * np.sin(s.v * nv * 6.28 * 1.0); y = U - np.floor(U); return s.pon(m * (1 - sm(grueso - .10, grueso + .10, np.abs(y - .5) * 2)), col, k)
    def rayas(s, m, col, nv=14, nu=11, k=.8, grueso=.30):
        """Rayitas a lo largo (pechos rayados)."""
        f = np.floor(s.v * nv); U = s.u * nu + .5 * (f % 2); x = np.abs(s.v * nv - f - .5) * 2; y = np.abs(U - np.floor(U) - .5) * 2; return s.pon(m * (1 - sm(grueso - .12, grueso + .12, x + .55 * np.maximum(y - .45, 0))), col, k)
    def pico(s, col, punta=None, raya=True, de=.815):
        m = sm(de - .004, de + .004, s.u); brillo = 1 + .20 * np.exp(-((s.v - .20) / .12)**2) - .12 * sm(.6, 1, s.v); s.C = s.C * (1 - m[..., None]) + (h(col) * brillo[..., None]) * m[..., None]
        if punta: s.pon(m * sm(.93, .97, s.u), punta)
        if raya: s.pon(m * np.exp(-((s.v - .56) / .018)**2) * (1 - sm(.95, .99, s.u)), "#1a1310", .65)
        return s
    def acaba(s):
        s.I *= 1 - sm(.80, .82, s.u); im = np.dstack([np.clip(s.C, 0, 1), 1 - .4 * np.clip(s.I, 0, 1)]); return cv2.resize(im, (512, 160), interpolation=cv2.INTER_AREA)


class Hoja:
    """Un lienzo de plumas sueltas (ala o cola); medidas de 0 a 1."""
    def __init__(s, w, a, sem, x3=3): s.w, s.a, s.k = w * x3, a * x3, x3; s.C = np.zeros((s.a, s.w, 3), np.float32); s.A = np.zeros((s.a, s.w), np.float32); s.r = np.random.default_rng(sem); s.y, s.x = np.mgrid[0:s.a, 0:s.w].astype(np.float32); s.x = (s.x + .5) / s.w; s.y = (s.y + .5) / s.a
    def pluma(s, p0, p1, an, col, curva=0., dedo=0., canon="#2b2420", kc=.35, sombra=.30, punta=.16, vel=1.):
        """Una pluma de p0 a p1, ancho `an`, con su cañón, su sombra sobre la de abajo y la punta redonda. col: color o función (a lo largo, a lo ancho) → color."""
        asp = s.a / s.w; dx, dy = p1[0] - p0[0], (p1[1] - p0[1]) * asp; l = np.hypot(dx, dy) or 1; tx, ty = dx / l, dy / l; o = an * 2.2 + abs(curva) * l + .01                     # sólo se toca el pedazo de lienzo que ocupa
        i0, i1 = [int(np.clip(v * s.w, 0, s.w)) for v in (min(p0[0], p1[0]) - o, max(p0[0], p1[0]) + o)]; j0, j1 = [int(np.clip(v * s.a, 0, s.a)) for v in (min(p0[1], p1[1]) - o / asp, max(p0[1], p1[1]) + o / asp)]
        if i1 <= i0 or j1 <= j0: return s
        z = (slice(j0, j1), slice(i0, i1)); sC, sA = s.C[z], s.A[z]; X, Y = s.x[z] - p0[0], (s.y[z] - p0[1]) * asp; t = (X * tx + Y * ty) / l; q = (X * -ty + Y * tx) - curva * l * np.sin(np.clip(t, 0, 1) * np.pi)
        perfil = np.sqrt(np.clip(1 - np.clip((t - (1 - punta)) / punta, 0, 1)**2.2, 0, 1)) * sm(-.02, .10, t) * (1 - dedo * sm(.45, .75, t)); w = q / (an * np.maximum(perfil, 1e-3)); px = 1.2 / s.w / an
        m = (1 - sm(1 - px, 1 + px, np.abs(w))) * (t > -.02) * (t < 1.0) * vel; som = np.exp(-np.maximum(np.abs(q) / an - 1, 0) * 3.2) * (t > 0) * (t < 1.03) * sombra
        sC *= (1 - som * (sA > .5))[..., None]; c = col(np.clip(t, 0, 1), np.clip(w, -1, 1)) if callable(col) else np.broadcast_to(h(col), sC.shape)
        barba = 1 + .05 * np.sin((t * 90 + np.abs(w) * 9)) * (np.abs(w) > .06) + .10 * np.clip(w, -1, 1) - .16 * np.clip(np.abs(w), 0, 1)**3 + (s.r.random() - .5) * .07; c = c * barba[..., None]; cn = np.exp(-(np.abs(q) / (.0028 + .004 * (1 - np.clip(t, 0, 1))))**2)[..., None] * kc * (1 - sm(.92, 1, t))[..., None]; c = c * (1 - cn) + h(canon) * cn
        m3 = m[..., None]; sC[:] = sC * (1 - m3) + np.clip(c, 0, 1) * m3; sA[:] = np.maximum(sA, m); return s
    def acaba(s):
        m = (s.A > .6).astype(np.uint8); _d, et = cv2.distanceTransformWithLabels(1 - m, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); y, x = np.nonzero(m); tb = np.zeros((et.max() + 1, 2), int); tb[et[y, x]] = np.c_[y, x]; q = tb[et]; C = np.where(m[..., None] > 0, s.C, s.C[q[..., 0], q[..., 1]])
        return cv2.resize(np.dstack([np.clip(C, 0, 1), s.A]), (s.w // s.k, s.a // s.k), interpolation=cv2.INTER_AREA)


def grad(a, b, d=.0, e=1.): a, b = h(a), h(b); return lambda t, w: a + (b - a) * sm(d, e, t)[..., None]
def orla(base, filo, k=.8, a=.72): base, filo = h(base), h(filo); return lambda t, w: base + (filo - base) * (np.maximum(sm(a, 1, np.abs(w)), sm(.90, .98, t)) * k)[..., None]
def barrada(base, bar, n=6, k=.85, g=.36, punta=None):
    base, bar = h(base), h(bar)
    def f(t, w):
        y = t * n + .18 * np.abs(w); y = np.abs(y - np.floor(y) - .5) * 2; c = base + (bar - base) * ((1 - sm(g - .12, g + .12, y)) * k)[..., None]; return c if punta is None else c + (h(punta) - c) * sm(.90, .96, t)[..., None]
    return f
def dos(a, b, donde): a, b = h(a), h(b); return lambda t, w: a + (b - a) * donde(t, w)[..., None]
def segun(c, x): return c(x) if callable(c) and c.__code__.co_argcount == 1 else c                      # un color que cambia a lo largo del ala: lambda x: …


def ala(sem, prim, sec, cob, dedo=.0, n=10, w=256, a=160):
    """prim(i 0…1) y sec(i 0…1): color de cada pluma de vuelo · cob: colores de las hileras de cobertoras, de la de atrás a la del borde de ataque."""
    H = Hoja(w, a, sem); r = H.r
    for j in range(9, -1, -1): t = j / 9; H.pluma((.50 + .07 * t, .44 - .34 * t), (.585 + .41 * t, .995 - .46 * t**3), .036 + .010 * (1 - t), prim(t), curva=-.03 * t, dedo=dedo * sm(.25, .8, t))
    for i in range(n - 1, -1, -1): t = i / (n - 1); H.pluma((.015 + .50 * t, .30), (.02 + .545 * t, .975 + .02 * r.random()), .040, sec(t), curva=.01)
    filas = [(.60, .30, 13), (.44, .20, 15), (.30, .15, 18), (.19, .12, 21), (.09, .10, 24)]
    for k, (yb, lar, nn) in enumerate(filas):
        c = cob[min(len(cob) - 1, k)]
        for i in range(nn - 1, -1, -1): t = (i + .5 * (k % 2)) / nn; x = t * (.98 - .10 * (k == 0)); baja = 1 - .50 * sm(.50, 1., x); H.pluma((x - .01, max(-.05, (yb - lar) * baja)), (x + .016 + .02 * x, yb * baja + .03 * r.random()), .62 / nn + .012, segun(c, x), kc=.14, sombra=.20, punta=.45)
    m = H.y < .06; H.C = np.where((H.A < .5)[..., None] & m[..., None], h(cob[-1]) if isinstance(cob[-1], str) else np.float32(.4), H.C); H.A = np.where(m & (H.x < .97), 1, H.A); return H.acaba()


def plegada(sem, prim, sec, cob, w=256, a=160):
    H = Hoja(w, a, sem); r = H.r
    for j in range(9, -1, -1): t = j / 9; H.pluma((.30, .72 - .15 * t), (.62 + .375 * t, .66 - .34 * t), .036, prim(t), curva=.03, sombra=.4)
    for i in range(9): t = i / 9; H.pluma((.20, .80 - .55 * t), (.52 + .12 * t, .86 - .62 * t), .050, sec(1 - t), curva=.02, sombra=.35)
    filas = [(.44, .22, 9), (.33, .18, 10), (.23, .16, 11), (.14, .14, 11), (.07, .12, 10)]
    for k, (xb, lar, nn) in enumerate(filas):
        c = cob[min(len(cob) - 1, k)]
        for i in range(nn): t = (i + .5 * (k % 2)) / (nn - .5); y = .90 - .80 * t; e = 1 - .55 * abs(t - .45)**1.5; H.pluma((xb - lar, .5 + (y - .5) * .75), (xb * (.75 + .30 * e) + .02 * r.random() + .02, y), .60 / nn * .62 + .012, segun(c, 1 - t), kc=.14, sombra=.24, punta=.45)
    return H.acaba()


def cola(sem, col, n=6, w=128, a=160):
    H = Hoja(w, a, sem)
    for k in range(n - 1, -1, -1): t = k / (n - 1); H.pluma((.06 + .74 * t, -.06), ((k + .45) / n, .97 + .028 * H.r.random()), .60 / n + .02, col(t), punta=.08, kc=.4)
    return H.acaba()


def parches(ojo="#1a120c", pupila=.62, aro=None, pata="#3a332c", parpado="#8a8378", pico="#5a5348", pluma="#6b5a45", extra="#d9cfb8"):
    P = np.ones((64, 1024, 4), np.float32); y, x = np.mgrid[0:64, 0:64].astype(np.float32); d = np.hypot(x - 31.5, y - 31.5) / 32
    o = np.ones((64, 64, 3), np.float32) * h(aro or "#14100d"); ir = 1 - sm(.80, .88, d); rad = 1 + .10 * np.sin(np.arctan2(y - 31.5, x - 31.5) * 22); o = o * (1 - ir[..., None]) + (h(ojo) * (rad * (1.12 - .45 * d))[..., None]) * ir[..., None]; pu = 1 - sm(pupila - .06, pupila + .04, d); o = o * (1 - pu[..., None]) + .015 * pu[..., None]
    br = np.exp(-((x - 23)**2 + (y - 21)**2) / 16); o = o * (1 - br[..., None]) + br[..., None]; P[:, :64, :3] = np.clip(o, 0, 1); r = np.random.default_rng(3)
    for k, c in enumerate([pata, parpado, pico, pluma, extra, "#ffffff"], 1): P[:, k * 64:k * 64 + 64, :3] = np.clip(h(c) * (1 + .10 * ruido(r, 64, 64, 20, 6)[..., None]), 0, 1) if c != "#ffffff" else 1
    return cv2.resize(P, (512, 32), interpolation=cv2.INTER_AREA)


# ── Un plumaje por especie ───────────────────────────────────────────────────────────────────
# Cada función regresa: cuerpo, ala por arriba, ala por abajo, cola por arriba, cola por abajo, parches (y la plegada sale de la de arriba)
K = lambda c: (lambda t: c)


def pelicano(s):
    c = Cuerpo("#6f6358", s).pon(1, "#6f6358"); c.pon(c.z(.0, .52, .0, .45), "#857a6e"); c.pon(c.z(.0, .5, .55, 1), "#4a3d33"); c.plumas(.26, 26, 13, "#c9bfae", .32); c.pon(c.z(.44, .84, -.1, 1.1, .02), "#efe6d2"); c.pon(c.z(.44, .62, .0, .34, .04), "#5a2f1c", .92); c.pon(c.m(.70, .10, .13, .30), "#f0d98a", .85); c.pon(c.m(.79, .42, .05, .22), "#8d8a86", .7)
    c.pico("#b9ab8c", "#d08a3c"); c.pon(c.z(.815, .97, .58, 1.1, .02), "#5b5348"); r = lambda t: grad("#5b5148", "#241d19", .2, .8)
    return c, ala(s, r, lambda t: grad("#7a6f63", "#3a312a", .3, .9), [orla("#8a8073", "#cfc6b6"), orla("#94897b", "#d8cfbe"), "#8c8174", "#7f7467"], .55), ala(s + 1, r, K("#6d6257"), ["#8b8074", "#a3988a", "#877c70"], .55), cola(s, K("#7d7469")), cola(s + 1, K("#61574d")), parches("#c9b98a", .5, "#a07868", "#2f2b28", "#b9a99a")


def fragata(s):
    c = Cuerpo("#17171d", s); c.plumas(.5, 24, 12, "#3a3f55", .25); c.pon(c.z(.18, .48, .0, .35), "#1f2a38", .7); c.iris(c.z(.15, .5, .0, .45, .1), .5); g = c.m(.60, 1.0, .16, .42); c.pon(g, "#c4241b"); c.pon(g * sm(.0, .6, np.abs(np.sin(c.u * 160 + c.v * 30))), "#e2402c", .35); c.pico("#8f9298", "#5c5e63")
    r = lambda t: grad("#1d1c22", "#0e0d11", .1, .8); return c, ala(s, r, lambda t: orla("#2a2526", "#4a403b", .5), ["#241f20", "#3a302b", "#2a2526", "#17161b"], .25), ala(s + 1, r, K("#1a191e"), ["#1d1c21", "#18171c"], .25), cola(s, K("#15141a")), cola(s + 1, K("#121116")), parches("#1b1310", .7, "#2a3d63", "#6a3a35")


def gaviota(s):
    c = Cuerpo("#f6f6f3", s); c.pon(c.z(.10, .50, .0, .42, .05), "#7f868e"); c.plumas(.07, 24, 13); cab = c.z(.60, .9, -.1, 1.1, .02) + 0 * c.u; c.pon(cab, "#2a2527"); c.pon(c.m(.735, .20, .030, .07), "#f4f4f0"); c.pon(c.m(.735, .56, .028, .06), "#f4f4f0"); c.pico("#7c1f1c", "#4a1412"); n = "#17161a"
    return c, ala(s, lambda t: grad("#6d737b" if t < .45 else "#3a3b40", n, .0 if t > .4 else .55, .5 if t > .4 else .8), lambda t: dos("#7d848c", "#f3f3f0", lambda a, w: sm(.80, .90, a)), ["#80878f", "#858c94", "#7f868e"], .2), ala(s + 1, lambda t: grad("#c5c8cb", "#2b2a2e", .25, .7), K("#e4e6e7"), ["#eceded", "#f3f3f2"], .2), cola(s, K("#f7f7f4")), cola(s + 1, K("#ededea")), parches("#241512", .72, "#7c1f1c", "#7a231f", "#2a2527")


def guacamaya(s):
    c = Cuerpo("#c8161a", s); c.plumas(.22, 22, 12, "#e8452f", .25); c.pon(c.z(.0, .17, -.1, .55, .04), "#4aa3dd", .92); car = c.m(.745, .46, .068, .40); c.pon(car, "#f3e9dd"); 
    for v in (.34, .44, .54, .64): c.pon(np.exp(-((c.v - v - .02 * np.sin(c.u * 60)) / .010)**2) * c.m(.735, .5, .045, .3) * (np.sin(c.u * 420) > -.2), "#b8201c", .8)
    c.pico("#ead9bd", None); c.pon(c.z(.815, 1.1, .60, 1.1, .012), "#1c1917"); c.pon(c.z(.93, 1.1, -.1, 1.1, .02), "#2a2522", .9); az, am, ro = "#1c4fb4", "#f4bc1c", "#c4161a"
    pr = lambda t: dos("#1d57c0", "#123a8c", lambda a, w: sm(.3, 1, a)); return c, ala(s, pr, lambda t: dos("#1c55bd", "#2f86cf", lambda a, w: sm(.2, .9, np.abs(w))), [lambda x: orla(am, "#3f9a3c", .8, .85) if x < .72 else "#2467c4", lambda x: am if x < .74 else "#2a6cc6", lambda x: ro if x < .80 else "#2a6cc6", ro], .5), ala(s + 1, K("#b5311d"), K("#c43c1f"), ["#cf3a22", "#d2261d", ro], .5), cola(s, lambda t: grad("#c4161a", "#2f6fc4" if t > .45 else "#b81a1c", .55, .95)), cola(s + 1, K("#a82a1e")), parches("#efe6a0", .42, "#f3e9dd", "#4a443e", "#f0e6da")


def loro(s):
    c = Cuerpo("#3f9a34", s); c.pon(c.z(.0, .5, .55, 1), "#66b544"); c.plumas(.26, 24, 13, "#173f16", .30); cab = c.z(.55, .9, -.1, 1.1, .035); c.pon(cab, "#f6d23a"); c.plumas(.04); c.pon(c.m(.74, .38, .024, .10, limpio=True), "#e9e2d2"); c.pico("#e9dcc0", None); ve = "#3d9433"
    return c, ala(s, lambda t: grad("#2f8a35", "#1d3f8f" if t > .2 else "#1f5f6a", .15, .75), lambda t: grad("#3a9234" if t < .45 else "#c2261f", "#23408f", .5, .95), [ve, "#46a03a", "#419a36", "#4da53c", lambda x: "#d23322" if x < .5 else ve], .3), ala(s + 1, K("#3f8f86"), K("#5aa88c"), ["#5fae5a", "#55a743"], .3), cola(s, lambda t: grad("#3f9a34", "#a6cf4a" if t < .4 else "#c0482a", .45, .95)), cola(s + 1, lambda t: grad("#7cb84c", "#c5d65a", .4, .9)), parches("#e08a2a", .5, "#ece4d4", "#b9a894", "#e8d27a")


def tucan(s):
    c = Cuerpo("#121015", s); c.plumas(.5, 24, 13, "#3a2230", .30); c.pon(c.z(.52, .60, .0, .4, .05), "#5a1a22", .7); pe = c.z(.42, .86, .42, 1.1, .03); c.pon(pe, "#f7dc2c"); c.pon(c.z(.415, .445, .5, 1.1, .012), "#c81e1c"); c.pon(c.z(.0, .13, .45, 1.1, .03), "#c4201d"); c.pon(c.z(.0, .10, -.1, .45, .02), "#f4f0e2"); c.pon(c.m(.735, .40, .034, .17, limpio=True), "#8fc73e"); c.pon(c.m(.735, .38, .021, .10, limpio=True), "#4fb3a0", .8)
    c.pico("#7fbf3a", None, False); u, v = c.u, c.v; p = sm(.812, .818, u); c.pon(p * (1 - sm(.10, .22, v)), "#d9d63a"); c.pon(p * np.exp(-((v - .42) / .10)**2) * (1 - sm(.90, .95, u)), "#f08a1e"); c.pon(p * sm(.58, .72, v) * (1 - sm(.93, .96, u)), "#4aa7c9"); c.pon(p * sm(.925, .955, u), "#a81e2a"); c.pon(p * np.exp(-((v - .56) / .014)**2), "#1a1712", .9); c.pon(p * (1 - sm(.822, .829, u)), "#14110f")
    for k in range(6): c.pon(p * np.exp(-((u - .845 - k * .014) / .0022)**2) * np.exp(-((v - .56) / .07)**2), "#241c14", .75)
    n = "#141217"; return c, ala(s, K(n), K("#17151b"), ["#19161d", "#1d1920", n], .15), ala(s + 1, K("#26232a"), K("#2a272e"), ["#1c1a20", n], .15), cola(s, K("#131116")), cola(s + 1, K("#1d1b21")), parches("#3d5f2a", .6, "#5fb890", "#5f8fb5", "#7fb84a")


def garza(s):
    c = Cuerpo("#fbfbf8", s); c.plumas(.06, 26, 12); c.pon(c.z(.0, .5, .6, 1.1, .1), "#e3e8ec", .6); c.pon(c.m(.80, .38, .035, .16), "#c8cf62", .9); c.pico("#f0b01c", "#c98a14", True); b = "#fbfbf9"
    return c, ala(s, K(b), K(b), ["#f6f7f7", b], .2), ala(s + 1, K("#eef1f3"), K("#f1f3f4"), ["#f6f7f7", b], .2), cola(s, K(b)), cola(s + 1, K("#eef0f1")), parches("#f2d84a", .45, "#c8cf62", "#151414", "#e8e6d8")


def espatula(s):
    c = Cuerpo("#f08fa8", s); c.pon(c.z(.0, .5, .5, 1.1, .1), "#ee7f9c"); c.pon(c.z(.0, .13, -.1, 1.1, .04), "#e8893a", .9); c.pon(c.z(.40, .70, -.1, 1.1, .05), "#fbf1ef"); c.plumas(.10, 24, 12, "#fbd0d8", .3); c.pon(c.z(.735, .9, -.1, 1.1, .02), "#b9bd8e"); c.pon(c.z(.715, .745, -.1, 1.1, .012), "#2d2726"); c.pico("#9fa18c", None, True); c.pon(c.z(.815, 1.1, .1, .6, .1) * (ruido(c.r, c.H, c.W, 22, 22) > .25), "#6f7160", .5)
    return c, ala(s, lambda t: grad("#f39ab2", "#f5abc0"), K("#f5a6bb"), ["#f08aa6", "#ee6f92", lambda x: "#e0245a" if x < .62 else "#ef86a3", "#e3295e", "#f08aa6"], .25), ala(s + 1, K("#f58fae"), K("#f599b4"), ["#ef6f96", "#e84a7c", "#f08aa6"], .25), cola(s, K("#e98a3e")), cola(s + 1, K("#ea9450")), parches("#c4201d", .45, "#b9bd8e", "#a8485a", "#c5c79c")


def golondrina(s):
    c = Cuerpo("#17264f", s); c.iris(c.z(.05, .72, .0, .5, .05), .8); c.plumas(.4, 22, 12, "#3458a8", .45); c.pon(c.z(.0, .50, .50, 1.1, .03), "#eec79c"); c.pon(c.z(.50, .565, .42, 1.1, .015), "#16234a"); c.pon(c.z(.565, .84, .52, 1.1, .02), "#a8431f"); c.pon(c.z(.755, .84, .0, .36, .015), "#a8431f"); c.pico("#1a1716"); n = "#1a1b26"
    return c, ala(s, K(n), K("#1c1f2e"), ["#1b2748", "#1d3060", "#1b2a55"], .0), ala(s + 1, K("#4a4a52"), K("#54545a"), ["#e2b98f", "#eac39a"], .0), cola(s, lambda t: dos("#171a26", "#f1efe8", lambda a, w: np.exp(-((a - .52) / .07)**2) * (t > .15))), cola(s + 1, lambda t: dos("#33343c", "#f1efe8", lambda a, w: np.exp(-((a - .52) / .08)**2) * (t > .15))), parches("#16100d", .7, None, "#2a2320", "#17264f")


def aguila(s):
    c = Cuerpo("#4b3a2d", s); c.plumas(.30, 24, 12, "#8d7a63", .4); c.pon(c.z(.0, .52, .46, 1.1, .03), "#f5f2ea"); c.pon(c.z(.52, .9, -.1, 1.1, .03), "#f6f3ec"); c.plumas(.07); c.rayas(c.z(.44, .52, .5, 1, .03), "#6b5542", 18, 16, .7); c.pon(np.exp(-((c.v - .37 - .10 * (c.u - .74)) / .055)**2) * c.z(.50, .80, -1, 2, .02), "#3a2a20", .95); c.rayas(c.z(.60, .74, .0, .16, .02), "#4b3a2d", 16, 18, .7); c.pico("#26221f", "#141210"); r = lambda t: barrada("#5a4838", "#2a1f18", 7, .8, .4) if t < .6 else grad("#4b3a2d", "#1d1612", .3, .7)
    return c, ala(s, r, lambda t: barrada("#54412f", "#30241b", 6, .7, .4, "#a08a6c"), [orla("#56432f", "#a5906f"), orla("#59462f", "#a5906f", .6), "#4d3b2c", "#453427"], .85), ala(s + 1, lambda t: barrada("#d9d1c0", "#4a3a2c", 7, .85, .42) if t < .7 else grad("#c9beaa", "#231a14", .35, .6), lambda t: barrada("#d5ccba", "#5c4a39", 6, .8, .45), [barrada("#6a5744", "#3b2c21", 2, .8), "#efe9dc", "#f5f1e8"], .85), cola(s, K(barrada("#6b5946", "#2f231a", 7, .85, .45, "#d9cdb4"))), cola(s + 1, K(barrada("#ddd3bf", "#4a3a2c", 7, .85, .4, "#efe6d2"))), parches("#f0c22c", .5, "#26221f", "#a9b4b8", "#d8d0c0")


def calandria(s):
    c = Cuerpo("#f59412", s); c.plumas(.14, 22, 13, "#ffb84a", .3); c.pon(c.z(.33, .52, .0, .40, .025), "#15120f"); c.pon(c.z(.60, .84, .54, 1.1, .02), "#15110f"); c.pon(c.z(.745, .84, .30, 1.1, .012), "#15110f"); c.pico("#26262a", "#15151a"); c.pon(c.z(.815, .86, .6, 1.1, .01), "#8a97a8"); n = "#17130f"; fi = orla(n, "#e9e2d2", .85, .80)
    return c, ala(s, K(fi), K(fi), [orla(n, "#f2ecdc", .9, .55), n, "#f59412", "#f29010"], .0), ala(s + 1, K("#5a534c"), K("#645d55"), ["#e8c06a", "#f3a93a"], .0), cola(s, K(n)), cola(s + 1, K("#2a2520")), parches("#1c130d", .7, None, "#6c7480", "#2a1a10")


def cardenal(s):
    c = Cuerpo("#cf1a16", s); c.pon(c.z(.0, .5, .0, .40, .06), "#a81c18"); c.plumas(.20, 22, 13, "#e85a44", .28); c.pon(c.z(.765, .84, .22, .90, .012), "#17100f"); c.pon(c.m(.755, .62, .040, .20), "#17100f"); c.pico("#ee6a24", "#d9541a"); r = "#8f1a17"
    return c, ala(s, K(orla("#7d1a17", "#d4302a", .8)), K(orla("#84201c", "#d4302a", .8)), [orla("#9c1f1b", "#c94a3c"), "#b01e1a", "#c01d19", "#c81c18"], .0), ala(s + 1, K("#a85a50"), K("#b4645a"), ["#d8483e", "#d63a30"], .0), cola(s, K(orla(r, "#cf2a24"))), cola(s + 1, K("#a83a32")), parches("#1c110d", .7, None, "#7a4a3a", "#a8241e", "#ee6a24", "#d6201a")


def reinita(s):
    c = Cuerpo("#f6f8fa", s); c.pon(c.z(.0, .84, .0, .48, .025), "#3f86c9"); c.plumas(.18, 24, 13, "#8cc0ea", .3); c.rayas(c.z(.12, .48, .04, .34, .03), "#1c3558", 14, 12, .75); c.pon(c.z(.500, .535, .44, 1.1, .010), "#1c2f55"); c.rayas(c.z(.12, .48, .50, .72, .02), "#2a4a7c", 15, 10, .75); c.pico("#4a525c"); g = "#3a4656"
    return c, ala(s, K(orla(g, "#7ab0dc", .7)), K(orla(g, "#7ab0dc", .7)), [orla(g, "#fbfcfc", .95, .5), orla("#3f5a7c", "#fbfcfc", .95, .5), "#3f80c0", "#3f86c9"], .0), ala(s + 1, K("#8e98a2"), K("#a2abb4"), ["#dfe5ea", "#eef2f5"], .0), cola(s, lambda t: dos(g, "#f7f9fa", lambda a, w: np.exp(-((a - .74) / .10)**2) * (t > .3))), cola(s + 1, K("#d5dce2")), parches("#17110e", .7, None, "#5a626c", "#3f86c9")


def zorzal(s):
    c = Cuerpo("#8a6a48", s); c.pon(c.z(.0, .5, .46, 1.1, .08), "#c49a68"); c.plumas(.20, 24, 13, "#c0a07a", .22); c.rayas(c.z(.55, .70, .62, 1.1, .03), "#5c4630", 16, 16, .6); c.pico("#b9ab48", "#8f8a3c"); b = "#6e5439"
    return c, ala(s, K(orla(b, "#a08058", .7)), K(orla(b, "#a08058", .7)), [orla("#765a3d", "#a88a62"), "#80613f", "#866644"], .0), ala(s + 1, K("#9c8468"), K("#ab9274"), ["#c9985c", "#cf9e62"], .0), cola(s, K("#6f5539")), cola(s + 1, K("#8f7658")), parches("#a8542a", .55, "#6a4f34", "#a08a70", "#b0946c")


def chipe(s):
    c = Cuerpo("#f7d428", s); c.pon(c.z(.0, .56, .0, .42, .06), "#a9ad36"); c.plumas(.14, 24, 13, "#fff08a", .3); c.rayas(c.z(.16, .56, .56, 1.1, .03), "#a8461f", 15, 10, .8); c.pico("#4a4640"); g = "#6c7130"
    return c, ala(s, K(orla(g, "#f0d93a", .9)), K(orla(g, "#f0d93a", .9)), [orla(g, "#f7e25a", .9, .5), "#a0a438", "#b9b636"], .0), ala(s + 1, K("#c9b84a"), K("#d6c456"), ["#eed84a", "#f5dc3a"], .0), cola(s, lambda t: orla("#6c6c2c", "#f3dc3a", .95, .3 if t > .3 else .8)), cola(s + 1, K("#f3dc3a")), parches("#17110e", .7, None, "#a5844a", "#f0d23a")


def paloma(s):
    c = Cuerpo("#8d6470", s); c.pon(c.z(.0, .34, -.1, 1.1, .08), "#7e8794"); c.plumas(.13, 24, 13, "#b893a0", .2); c.pon(c.z(.22, .46, .0, .34, .05), "#5f5a52"); c.pon(c.z(.52, .84, -.1, 1.1, .05), "#9a6a78"); c.iris(c.z(.46, .62, -.1, 1.1, .05), .75); c.pico("#f0dfc0", None); c.pon(c.z(.815, .86, -.1, 1.1, .01), "#d0403c"); g = "#575049"
    return c, ala(s, K(orla("#4a4541", "#9a948a", .5)), K("#5a534c"), ["#645d56", "#6c5a56", "#7c545c", "#86555f"], .0), ala(s + 1, K("#7c8290"), K("#868d9a"), ["#8b93a0", "#8b93a0"], .0), cola(s, K(grad("#6f7480", "#474a54", .4, .9))), cola(s + 1, K("#7f8591")), parches("#e0762a", .5, "#c4403c", "#c4404a", "#b08a92")


def _colibri(s, dorso, vientre, garganta, corona, pico, ala_c="#4a4450", rabad=None, punta_pico=None, cinta=None):
    c = Cuerpo(dorso, s); c.iris(c.z(.0, .84, -.1, 1.1, .02), .85); c.pon(c.z(.0, .50, .50, 1.1, .06), vientre[0]); c.I *= 1 - c.z(.0, .5, .52, 1.1, .05) * (1 - vientre[1])
    if rabad: c.pon(c.z(.0, .16, -.1, .6, .04), rabad)
    c.plumas(.34, 26, 14, "#d8ffe8", .16); g = c.z(.52, .84, .50, 1.1, .02); c.pon(g, garganta); k = c.z(.62, .84, -.1, .32, .02); c.pon(k, corona); c.iris(np.maximum(g, k), 1)
    U, V = c.u * 70, c.v * 26; f = np.floor(U); q = V + .5 * (f % 2); e = np.hypot(U - f - .5, q - np.floor(q) - .5); lent = 1 + .45 * (.42 - e) * np.maximum(g, k); c.C *= lent[..., None]; c.pon(c.m(.755, .36, .012, .10, limpio=True), "#f6f6f2", .95 if cinta else .75); c.pico(pico, punta_pico); return c


def fandanguero(s):
    c = _colibri(s, "#1f6a4a", ("#4a1f96", 1), "#5a22c0", "#4a24a8", "#18151a"); c.pon(c.z(.26, .56, .30, 1.1, .05), "#5426b4"); c.plumas(.20, 26, 14, "#9a6cff", .18); a = "#3a3444"
    return c, ala(s, K(a), K(a), ["#2f4a4c", "#25603f", "#2a6e46"], 0), ala(s + 1, K("#56506a"), K("#5a546e"), ["#4a3a8c", "#4d2fa0"], 0), cola(s, lambda t: dos("#1c1a30", "#fbfbf8", lambda a, w: sm(.52, .60, a) * (t > .42))), cola(s + 1, lambda t: dos("#1a1828", "#fbfbf8", lambda a, w: sm(.50, .58, a) * (t > .42))), parches("#120d0c", .75, None, "#1c1818", "#2a2450")


def magnifico(s):
    c = _colibri(s, "#1f5c3a", ("#131814", .3), "#19c98a", "#6a24c8", "#151315"); c.pon(c.z(.22, .52, .42, 1.1, .05), "#10130f"); c.pon(c.z(.0, .10, .55, 1.1, .03), "#b9b4a8", .8); a = "#3b3638"
    return c, ala(s, K(a), K(a), ["#2f4a38", "#235c38", "#286a40"], 0), ala(s + 1, K("#5a5456"), K("#605a5c"), ["#2f4034", "#24402e"], 0), cola(s, K(grad("#2f7a4a", "#1c4a34"))), cola(s + 1, K("#23362a")), parches("#120d0c", .75, None, "#1c1818", "#1f3a2a")


def esmeralda(s):
    c = _colibri(s, "#22a24a", ("#2cc05a", 1), "#2fe07a", "#3ad860", "#d6322a", punta_pico="#1a1414"); a = "#46403f"
    return c, ala(s, K(a), K(a), ["#2f6a44", "#25904a", "#2aa050"], 0), ala(s + 1, K("#605a5a"), K("#666060"), ["#2f8a4a", "#2f9a50"], 0), cola(s, K("#141a2c")), cola(s + 1, K("#10141f")), parches("#120d0c", .75, None, "#1c1818", "#2a8a4a")


def canelo(s):
    c = _colibri(s, "#3a8f4a", ("#d08a52", 0), "#d8955c", "#3f9a50", "#d8402c", rabad="#b0622c", punta_pico="#1c1414"); c.I *= 1 - .9 * c.z(.0, .84, .48, 1.1, .03); c.plumas(.10, 26, 14, "#f0c090", .3); a = "#4a4240"
    return c, ala(s, K(a), K(a), ["#3f6a44", "#378048", "#3a8c4c"], 0), ala(s + 1, K("#6a5f58"), K("#70655e"), ["#c08a58", "#c98f5c"], 0), cola(s, lambda t: grad("#c0601f", "#6e4a20", .62, .95)), cola(s + 1, K("#cf7a34")), parches("#120d0c", .75, None, "#1c1818", "#b07a48")


def _disco(c, col, borde, cu=.755, ru=.115, rv=.36, barra=None, ceja=None):
    """Disco de la cara: un plato por ojo, a los dos lados de la línea del frente (v = 1)."""
    d = np.hypot((c.u - cu) / ru, (c.v - .80) / rv); m = 1 - sm(.90, 1.02, d); c.C = c.C * (1 - m[..., None]) + h(col) * m[..., None]; an = np.arctan2((c.v - .80) / rv, (c.u - cu) / ru); fi = .5 + .5 * np.sin(an * 46 + ruido(c.r, c.H, c.W, 30, 30) * 2); c.C *= (1 - m * .20 * fi * sm(.2, .8, d))[..., None]
    if barra: c.pon(m * (1 - sm(.18, .42, np.abs(d - np.floor(d / .26) * .26 - .13) / .13)), barra, .45)
    c.pon(np.exp(-((d - 1.0) / .085)**2), borde, .95); c.pon(1 - sm(.24, .36, d), "#1a1411", .85)
    if ceja: c.pon(np.exp(-((c.u - (cu + .030 + .16 * np.abs(c.v - .98))) / .017)**2) * sm(.60, .70, c.v), ceja, .95)
    return c


def cornudo(s):
    c = Cuerpo("#8b6c4c", s); r = ruido(c.r, c.H, c.W, 26, 9); c.pon(sm(.0, .5, r) * c.z(.0, .66, .0, .55, .05), "#3a2a1e", .8); c.pon(sm(.1, .6, ruido(c.r, c.H, c.W, 14, 8)) * c.z(.0, .66, .0, .6, .05), "#cdb796", .55); vi = c.z(.0, .56, .52, 1.1, .05); c.pon(vi, "#d2b78f"); c.barras(vi, "#3d2c20", 30, 5, .85, .34); c.pon(c.z(.555, .610, .60, 1.1, .015), "#f6f0e2"); c.pon(c.m(.46, 1.0, .07, .5), "#3d2c20", .35); c.plumas(.22, 22, 12, "#e6d6ba", .15, 1.)
    c.pon(c.z(.60, 1.1, .0, .5, .03) * sm(-.1, .5, ruido(c.r, c.H, c.W, 16, 7)), "#33251b", .7); _disco(c, "#b8793f", "#1c1410", ceja="#efe4cc"); b = lambda t: barrada("#9a7a55", "#3a2a1e", 7, .85, .42)
    return c, ala(s, b, b, [barrada("#8b6c4c", "#33251b", 3, .8, .4, "#e9dcc2"), barrada("#7d6044", "#33251b", 2, .8, .4), "#6b5138", "#5c4530"], .5), ala(s + 1, lambda t: barrada("#d6c09a", "#5a4430", 7, .7, .35), lambda t: barrada("#dcc8a4", "#6a523a", 7, .6, .35), [barrada("#e0cda8", "#5a4430", 2, .6), "#dcc49a"], .5), cola(s, K(barrada("#9a7a55", "#3a2a1e", 7, .85, .42, "#d9c8a6"))), cola(s + 1, K(barrada("#d6c09a", "#5a4430", 7, .7, .35))), parches("#f7c21a", .50, "#120d0b", "#cdb48a", "#a8794a", "#2a2624", "#3a2a1e", "#efe4cc")


def anteojos(s):
    c = Cuerpo("#4a3322", s); c.plumas(.30, 22, 12, "#7a5c3e", .25, 1.); vi = c.z(.0, .53, .52, 1.1, .03); c.pon(vi, "#efc988"); c.plumas(.08, 22, 12, hasta=1.); c.pon(c.z(.53, .60, .50, 1.1, .015), "#3c281a"); c.pon(c.z(.605, .640, .56, 1.1, .010), "#fbf6ea"); _disco(c, "#3b281b", "#2c1d13", ceja="#fdf9ee"); d = np.hypot((c.u - .755) / .115, (c.v - .80) / .36); c.pon(np.exp(-((d - .92) / .10)**2) * sm(.80, .93, c.v), "#fdf9ee", .95); b = lambda t: barrada("#5c432d", "#2c1d13", 6, .7, .4)
    return c, ala(s, b, b, ["#4f3826", "#4a3423", "#442f20"], .5), ala(s + 1, lambda t: barrada("#d6b27a", "#6a4c32", 6, .7, .35), lambda t: barrada("#dcb980", "#7a5a3c", 6, .6, .35), ["#e6c288", "#ecc68a"], .5), cola(s, K(barrada("#5c432d", "#c0a078", 6, .6, .2))), cola(s + 1, K(barrada("#c9a672", "#5c432d", 6, .7, .35))), parches("#ffa01e", .52, "#120d0b", "#d9c19a", "#5a4230", "#d9d2a8", "#4a3322", "#fdf9ee")


def bajeno(s):
    c = Cuerpo("#8a5a34", s); c.plumas(.20, 20, 12, "#b98654", .2, 1.); vi = c.z(.0, .56, .54, 1.1, .03); c.pon(vi, "#f6efe2"); c.rayas(vi, "#7a4c2b", 13, 9, .92, .42); c.pon(c.z(.52, .565, .55, 1.1, .015), "#8a5a34"); c.pon(c.z(.570, .61, .62, 1.1, .015), "#faf5ea")
    for v in (.10, .22, .34, .46): c.pon(np.exp(-((c.v - v) / .012)**2) * c.z(.64, .97, -1, 2, .02), "#e6cda4", .8)
    c.pon(c.m(.70, .20, .045, .13, limpio=True), "#f3e6cc"); c.pon(c.m(.705, .20, .030, .085, limpio=True), "#17100c"); _disco(c, "#b58a62", "#6a4427", ceja="#fbf6ea", ru=.10, rv=.32); b = lambda t: barrada("#8a5a34", "#d9b98c", 7, .8, .28)
    return c, ala(s, b, b, [orla("#8a5a34", "#e9d6b4", .5), barrada("#855631", "#efe0c4", 2, .8, .25), "#80522f", "#7a4e2c"], .2), ala(s + 1, lambda t: barrada("#d9c4a2", "#7a5232", 7, .7, .35), lambda t: barrada("#dfccac", "#8a6040", 7, .6, .35), ["#e6d2b0", "#e2caa2"], .2), cola(s, K(barrada("#6a4427", "#e0a868", 7, .9, .26))), cola(s + 1, K(barrada("#8a6040", "#e6c090", 7, .8, .3))), parches("#ffd21c", .48, "#120d0b", "#d9c48a", "#a87a50", "#d8d090", "#8a5a34", "#fbf6ea")


def cuadro(e):
    sem = zlib.crc32(e["id"].encode()) % 100000; T = np.zeros((L, L, 4), np.float32); alas_ = {}
    global ala
    original = ala
    def espia(s, *a, **k): alas_.setdefault("arriba", (a, k)); return original(s, *a, **k)              # la plegada se pinta con las mismas plumas que la abierta por arriba
    ala = espia
    try: c, ar, ab, co, cb, pa = globals()[e["id"]](sem)
    finally: ala = original
    a, k = alas_["arriba"]; pl = plegada(sem + 7, *a[:3])
    if e["id"] == "garza":                                                 # en lo blanco la sombra entre pluma y pluma casi no se nota
        for t in (pl, ar, ab, co, cb): t[..., :3] = 1 - (1 - t[..., :3]) * np.float32([.36, .33, .30])
    for n, im in (("cuerpo", c.acaba()), ("parches", pa), ("ala", ar), ("ala_abajo", ab), ("plegada", pl), ("cola", co), ("cola_abajo", cb)): x, y, w, al = AREAS[n]; T[y:y + al, x:x + w] = im[:al, :w]
    return (np.clip(T, 0, 1) * 255 + .5).astype(np.uint8)


def main():
    D = json.load(open(f"{RAIZ}/data/aves.json")); im = np.zeros((L * FIL, L * COL, 4), np.uint8); lam = sys.argv[sys.argv.index("--lamina") + 1] if "--lamina" in sys.argv else None
    for i, e in enumerate(D["especies"]): x, y = i % COL * L, i // COL * L; im[y:y + L, x:x + L] = cuadro(e); e["k"] = i
    S = f"{RAIZ}/web/mundo/tex/fauna"; I = Image.fromarray(im); I.save(f"{S}/plumas.webp", quality=90, method=6, exact=True, alpha_quality=92); I.resize((L * COL // 2, L * FIL // 2), Image.LANCZOS).save(f"{S}/plumas_baja.webp", quality=88, method=6, exact=True, alpha_quality=90)
    json.dump({"_": "RLR · lo escribe herramientas/fauna/aves.py; se edita data/aves.json", "columnas": COL, "filas": FIL, "especies": D["especies"], "buhos": D["buhos"]}, open(f"{RAIZ}/web/mundo/datos/aves.json", "w"), ensure_ascii=False, separators=(",", ":"))
    if lam: f = Image.new("RGB", I.size, (120, 150, 175)); a = im.copy(); a[:, :, 3] = np.where(np.indices((L * FIL, L * COL))[0] % L < 192, 255, a[:, :, 3]); f.paste(Image.fromarray(a), mask=Image.fromarray(a[..., 3])); f.save(f"{lam}/lam_plumas.png")
    print(len(D["especies"]), "aves ·", os.path.getsize(f"{S}/plumas.webp") // 1024, "KB ·", os.path.getsize(f"{S}/plumas_baja.webp") // 1024, "KB")


if __name__ == "__main__": main()
