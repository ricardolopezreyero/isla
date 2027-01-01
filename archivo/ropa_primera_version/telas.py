#!/usr/bin/env python3
# RLR · Isla La Encantada — Ricardo López Reyero
# Las telas y los estampados de toda la ropa, dibujados con código. Cada uno es un mosaico que se repite sin que se note.
#   estampados.webp  rojo: cuánto va del segundo color · verde: cuánto del tercero · azul: claro y oscuro
#   tramas.webp      rojo y verde: relieve del hilo · azul: sombra entre hilos · (lo que brilla y lo que pesa cada tela va en data/ropa.json)
#   python3 herramientas/ropa/telas.py [foto.png]      escribe web/mundo/ropa/*.webp y data/ropa_telas.json
import json, sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom

_RLR = "Ricardo López Reyero"
RAIZ = Path(__file__).resolve().parents[2]
N, S = 256, 3                                                                    # puntos por mosaico · cuántas veces más fino se dibuja
M = N * S
U, V = np.meshgrid((np.arange(M) + .5) / M, 1 - (np.arange(M) + .5) / M)
pi2 = 2 * np.pi


def g(w=1.0): return 1.2 / M * w
def borde(d, w=1.0): return np.clip(0.5 - d / g(w) / 2, 0, 1)                      # 1 adentro (d<0), con orilla suave
def envuelve(x): return x - np.round(x)
def ruido(semilla, *esc):
    """Ruido que se repite en el mosaico, −1 a 1."""
    r = np.random.default_rng(semilla); z = np.zeros((M, M)); a = 1.0; tot = 0
    for e in esc: q = r.normal(size=(e, e)); q = np.pad(q, 4, "wrap"); q = zoom(q, M / e, order=3)[: int(M * (e + 8) / e) + 2]; k = round(4 * M / e); q = q[k:k + M, k:k + M]; z += a * q; tot += a; a *= .55
    z -= z.mean(); return z / (abs(z).max() + 1e-9)
def raya(x, n, grueso): return borde(abs(envuelve(x * n)) / n - grueso / n / 2)
def puestos(semilla, n, dmin):
    """n lugares repartidos parejo en el mosaico."""
    r = np.random.default_rng(semilla); P = []
    for _ in range(9000):
        q = r.random(2)
        if all(np.hypot(*envuelve(q - p[:2])) > dmin for p in P): P.append(np.r_[q, r.random(4)])
        if len(P) == n: break
    return P
def en(p, giro=0.0, esc=1.0):
    x, y = envuelve(U - p[0]), envuelve(V - p[1]); c, s = np.cos(giro), np.sin(giro); return (x * c + y * s) / esc, (-x * s + y * c) / esc
def hoja(x, y, largo, ancho):
    """Una hoja que nace en (0,0) y crece hacia +y. Distancia aproximada a su orilla."""
    t = np.clip(y / largo, 0, 1); return np.where((y < 0) | (y > largo), np.hypot(x, y - np.clip(y, 0, largo)), abs(x) - ancho * np.sin(np.pi * t ** .75) * (1 - .25 * t))
def pinta(*capas, b=None):
    z = np.zeros((M, M, 3)); z[..., 2] = .5 if b is None else np.clip(b, 0, 1)
    for c, m in capas: z[..., 0] *= 1 - m; z[..., 1] *= 1 - m; z[..., c - 1] += m if c else 0
    return z


def palma(semilla, n, esc, hojas=11):
    a = np.zeros((M, M)); b = a.copy()
    for k, p in enumerate(puestos(semilla, n, .30)):
        gi = p[2] * pi2; q = np.zeros((M, M)); e = esc * (.8 + .4 * p[3])
        for i in range(hojas):
            t = i / (hojas - 1); x, y = en(p, gi, e); y0 = -.5 + t * .9; lar = .46 * np.sin(np.pi * (.15 + .8 * t)) ** .7
            for l in (-1, 1): an = l * (1.15 - .75 * t); xx, yy = x - .05 * np.sin(t * 2), y - y0; c, s = np.cos(an), np.sin(an); q = np.maximum(q, borde(hoja(xx * c - yy * s, xx * s + yy * c, lar, .035) * e))
        x, y = en(p, gi, e); q = np.maximum(q, borde((abs(x) - .012) * e) * (abs(y) < .5)); (a if k % 2 else b)[:] = np.maximum(a if k % 2 else b, q)
    return pinta((2, b), (1, a))
def monstera(semilla, n, esc):
    a = np.zeros((M, M)); b = a.copy()
    for k, p in enumerate(puestos(semilla, n, .33)):
        x, y = en(p, p[2] * pi2, esc * (.8 + .35 * p[3])); r, t = np.hypot(x, y), np.arctan2(x, y); R = .46 * (1 - .30 * abs(t / np.pi) ** 3) * (1 - .55 * np.exp(-((abs(t) - np.pi) / .35) ** 2)); cor = np.clip((np.cos(t * 9) - .55) * 3, 0, 1) * np.clip((r - .18) * 9, 0, 1) * (abs(t) < 2.7); m = borde((r - R) * esc) * (1 - cor); m *= 1 - .8 * borde(abs(x) * esc - .006) * (r < .42); (a if k % 2 else b)[:] = np.maximum(a if k % 2 else b, m)
    return pinta((2, b), (1, a))
def flores(semilla, n, esc, petalos=5, hondo=.28, centro=.22, hojas=True):
    a, b, h = (np.zeros((M, M)) for _ in range(3))
    for p in puestos(semilla, n, .82 / np.sqrt(n)):
        e = esc * (.7 + .6 * p[3]); x, y = en(p, p[2] * pi2, e); r, t = np.hypot(x, y), np.arctan2(x, y)
        if hojas:
            for an in (0.6, 2.9): c, s = np.cos(an), np.sin(an); h = np.maximum(h, borde(hoja(x * c - y * s, x * s + y * c - .30, .55, .13) * e))
        R = .42 * (1 - hondo + hondo * abs(np.cos(t * petalos / 2)) ** .6); m = borde((r - R) * e); h *= 1 - m; a = np.maximum(a, m * (1 - .35 * np.clip(1 - abs(np.sin(t * petalos / 2)) * 6, 0, 1) * (r < .36))); c_ = borde((r - .42 * centro) * e); a *= 1 - c_; b = np.maximum(b, c_)
    return pinta((2, np.maximum(b, h)), (1, a))
def lunares(n, r, tresbol=True): x, y = U * n, V * n; f = np.floor(y); x = x + (.5 * (f % 2) if tresbol else 0); return pinta((1, borde((np.hypot(envuelve(x - .5), envuelve(y - .5)) - r) / n)))
def olas(n, al): y = V * n + al * np.sin(U * pi2 * 2) + .3 * al * np.sin(U * pi2 * 5 + 1); return pinta((1, borde((abs(envuelve(y)) - .20) / n)), (2, borde((abs(envuelve(y + .5)) - .05) / n)))
def ikat(): x, y = U * 2, V * 2; d = abs(envuelve(x)) + abs(envuelve(y)) * .8 + .05 * ruido(5, 48, 96) * .8 + .03 * np.sin(U * pi2 * 60); return pinta((1, borde((abs(d - .32) - .07) / 2, 8)), (2, borde((d - .14) / 2, 8)))
def chevron(n, z=4): y = V * n + .5 * abs(envuelve(U * z)) * 2; return pinta((1, borde((abs(envuelve(y)) - .25) / n)))
def espiga(n=16): c = np.floor(U * 4) % 2; d = (V * n + np.where(c > 0, 1, -1) * U * n) ; return pinta((1, .75 * borde((abs(envuelve(d)) - .25) / n, 1.5)))
def vichy(n): a, b = (raya(U, n, .5), raya(V, n, .5)); return pinta((1, (a + b) / 2))
def madras(): a = .55 * raya(U, 2, .36) + .45 * raya(V, 2, .36); b = np.maximum(.6 * raya(U + .25, 2, .05), .6 * raya(V + .25, 2, .05)); c = .5 * raya(U + .13, 2, .12) ; return pinta((1, np.clip(a + c * .3, 0, 1)), (2, b))
def gales(): f = ((np.floor(U * 64) + np.floor(V * 64)) % 4 < 2) * 1.0; z = (raya(U, 2, .5) + raya(V, 2, .5)) / 2; return pinta((1, gaussian_filter(f, .8) * (.25 + .6 * z)), (2, .5 * np.maximum(raya(U + .25, 2, .025), raya(V + .25, 2, .025))))
def leopardo():
    a, b = np.zeros((M, M)), np.zeros((M, M)); w = .012 * ruido(9, 16, 32)
    for p in puestos(21, 34, .125): x, y = en(p, p[2] * pi2); r, t = np.hypot(x, y * 1.25) + w, np.arctan2(x, y); R = .040 + .012 * p[3]; a = np.maximum(a, borde(abs(r - R) - .012 * np.clip(.8 + np.cos(3 * t + p[4] * 9), 0, 1.5), 2)); b = np.maximum(b, borde(r - R, 2) * .7)
    return pinta((2, b), (1, a))
def azulejo(): x, y = envuelve(U * 2), envuelve(V * 2); r, t = np.hypot(x, y), np.arctan2(x, y); a = borde((abs(r - .30 - .07 * np.cos(4 * t)) - .035) / 2); b = borde((r - .13 - .05 * np.cos(8 * t)) / 2); x2, y2 = envuelve(U * 2 + .5), envuelve(V * 2 + .5); c = borde((np.hypot(x2, y2) - .17 - .06 * np.cos(4 * np.arctan2(x2, y2))) / 2); return pinta((1, np.maximum(a, c)), (2, b))
def tenido(): x, y = U - .5, V - .5; r, t = np.hypot(x, y), np.arctan2(y, x); z = np.sin(r * 42 + 3.5 * ruido(11, 8, 16, 32) + np.sin(t * 9) * .7); f = np.clip(1.15 - r * 2.1, 0, 1); return pinta((1, np.clip(.5 + .55 * z, 0, 1) * f))
def acuarela(): a, b = ruido(31, 3, 6, 12), ruido(32, 3, 6, 12); return pinta((1, np.clip(a * 2.2 + .1, 0, 1)), (2, np.clip(b * 2.4 - .5, 0, 1)))
def pinceladas():
    a, b = np.zeros((M, M)), np.zeros((M, M))
    for k, p in enumerate(puestos(41, 26, .15)): x, y = en(p, .6 + .8 * p[2], 1); d = np.maximum(abs(x) - .07, abs(y + .02 * np.sin(x * 40)) - .016 - .004 * ruido(7, 64)); (a if k % 3 else b)[:] = np.maximum(a if k % 3 else b, borde(d, 2))
    return pinta((1, a), (2, b))
def geometrico(): x, y = envuelve(U * 4), envuelve(V * 4); i, j = np.floor(U * 4 + .5), np.floor(V * 4 + .5); k = (i * 3 + j * 5) % 4; a = borde((np.hypot(x, y) - .34) / 4) * (np.where(k < 2, x, y) * np.where(k % 2, 1, -1) > 0); return pinta((1, a * (k != 3)), (2, a * (k == 3)))
def mascada(): d = np.maximum(abs(envuelve(U)), abs(envuelve(V))); a = borde(abs(d - .42) - .035); c = borde(abs(d - .36) - .008); x, y = envuelve(U), envuelve(V); r, t = np.hypot(x, y), np.arctan2(x, y); f = borde(abs(r - .22 - .05 * np.cos(8 * t)) - .012) + borde(r - .07 - .03 * np.cos(8 * t)); return pinta((1, np.clip(a + f, 0, 1)), (2, c))
def brocado(): x, y = envuelve(U * 2), envuelve(V * 2 + .5 * (np.floor(U * 2 + .5) % 2)); r, t = np.hypot(x, y * .8), np.arctan2(x, y); a = borde((r - .26 - .10 * np.cos(6 * t) * np.cos(2 * t)) / 2); b = borde((abs(r - .38 - .03 * np.cos(12 * t)) - .018) / 2); return pinta((1, .85 * a), (1, .85 * b), b=.5 + .12 * (a + b))
def lentejuela(): n = 32; f = np.floor(V * n); x, y = envuelve(U * n + .5 * (f % 2)), V * n - f; r = np.hypot(x, y - .9); b = np.clip(1 - r, 0, 1); z = np.random.default_rng(3).random((n, n + 1)); k = z[f.astype(int) % n, np.floor(U * n + .5 * (f % 2)).astype(int) % n]; return pinta((1, k * .55), b=.25 + .5 * b + .25 * k)
def jaspe(): return pinta((1, np.clip(.35 + .5 * ruido(51, 128, 192) + .3 * ruido(52, 96), 0, 1)))
def deslave(): a = ruido(61, 128, 200) ; return pinta((1, np.clip(.28 + .25 * a + .10 * ruido(62, 6, 12), 0, 1)))
def conchas(): n = 6; f = np.floor(V * n * 2); x, y = envuelve(U * n + .5 * (f % 2)), (V * n * 2 - f) / 2; r = np.hypot(x, y); a = sum(borde((abs(r - q) - .022) / n) for q in (.46, .34, .22, .10)); return pinta((1, np.clip(a, 0, 1)))
def anclas():
    a = np.zeros((M, M))
    for i in range(4):
        for j in range(4): x, y = envuelve(U - (i + .5 * (j % 2)) / 4) * 4, envuelve(V - j / 4) * 4; d = np.minimum.reduce([np.maximum(abs(x) - .025, abs(y) - .24), np.maximum(abs(x) - .11, abs(y - .13) - .022), abs(np.hypot(x, y - .27) - .045) - .018, np.maximum(abs(np.hypot(x, y + .06) - .19) - .026, y + .05)]); a = np.maximum(a, borde(d / 4))
    return pinta((1, a))
def estrellas():
    a = np.zeros((M, M))
    for p in puestos(71, 26, .15): x, y = en(p, p[2] * pi2); r, t = np.hypot(x, y), np.arctan2(x, y); q = abs(((t * 5 / pi2) % 1) - .5) * 2; a = np.maximum(a, borde(r - (.012 + .020 * q ** 1.5) * (1 + .6 * p[3]), 1.5))
    return pinta((1, a))

def rosas(semilla=101, n=5):
    """Rosas grandes: pétalos en espiral, uno sobre otro, con sus hojas."""
    a, b, l = (np.zeros((M, M)) for _ in range(3)); l += .5
    for p in puestos(semilla, n, .36):
        e = .40 * (.75 + .5 * p[3]); x, y = en(p, p[2] * pi2, e); r, t = np.hypot(x, y), np.arctan2(x, y); h = np.zeros((M, M))
        for an in (.4, 2.5, 4.4): c, s = np.cos(an), np.sin(an); h = np.maximum(h, borde(hoja(x * c - y * s, x * s + y * c - .34, .36, .10) * e))
        R = .40 * (1 - .10 * abs(np.sin(t * 2.5))); m = borde((r - R) * e); h *= 1 - m; esp = (r * 7 - t / pi2 * 2 + .35 * np.sin(t * 5)) % 1; a = np.maximum(a * (1 - m), m * (.62 + .38 * esp)); l = np.where(m > .5, .36 + .30 * esp, l); b = np.maximum(b * (1 - m), h)
    return pinta((1, a), (2, b), b=l)
def cachemira():
    """Gotas curvas con su orilla de puntos."""
    a, b = np.zeros((M, M)), np.zeros((M, M))
    for i, p in enumerate(puestos(111, 12, .22)):
        x, y = en(p, p[2] * .9 - .45 + np.pi * (i % 2), .24 * (.85 + .3 * p[3])); x = x + .9 * np.maximum(0, y + .05) ** 2; w = .30 * np.sqrt(np.clip(1 - ((y + .12) / .36) ** 2, 0, 1)) * np.where(y > -.12, np.clip((.62 - y) / .74, 0, 1) ** .55, 1); w = np.where((y > -.12) & (y < .6), .30 * np.clip((.6 - y) / .72, 0, 1) ** .8, w); d = (abs(x) - w) * .30; f = (w > 0)
        a = np.maximum(a, (borde(abs(d) - .005) + borde(d + .022) * (.45 + .55 * (np.cos(np.hypot(x, y + .12) * 60) > 0)) * .9) * f); b = np.maximum(b, borde(np.hypot(x, y + .12) * .30 - .020) + borde(abs(d - .012) - .003) * (np.sin(np.arctan2(x, y + .1) * 26) > 0) * f)
    return pinta((1, np.clip(a, 0, 1)), (2, np.clip(b, 0, 1)))
def encaje_flor():
    """Encaje sobre forro: la red fina y las flores, del segundo color."""
    x, y = envuelve(U * 2), envuelve(V * 2 + .5 * (np.floor(U * 2 + .5) % 2)); r, t = np.hypot(x, y), np.arctan2(x, y); red = np.maximum(raya(U + V, 40, .16), raya(U - V, 40, .16)) * .7; f = borde((r - .30 - .07 * np.cos(6 * t)) / 2) * (.72 + .28 * (np.cos(t * 6 + np.pi) > -.6)) * (1 - .6 * borde((abs(r - .19) - .010) / 2)); o = borde((abs(r - .43 - .03 * np.cos(12 * t)) - .014) / 2); return pinta((1, np.clip(np.maximum(np.maximum(red, f), o), 0, 1)), b=.46 + .12 * f)
def pedreria():
    """Cristales: uno grande cada tanto y muchos chiquitos, en abanicos."""
    a, b = np.zeros((M, M)), np.full((M, M), .44)
    for p in puestos(121, 150, .05): d = np.hypot(envuelve(U - p[0]), envuelve(V - p[1])); q = borde(d - .008 - .006 * p[2]); a = np.maximum(a, q); b = np.where(q > .5, .62 + .38 * p[3], b)
    x, y = envuelve(U * 4 + .5 * (np.floor(V * 4) % 2)), (V * 4) % 1; r = np.hypot(x, y)
    for k in (.32, .55, .78, .98): t = np.arctan2(x, y); q = borde((np.hypot(r - k, k * envuelve(t * 9 * k) / (9 * k)) - .026) / 4) * (abs(t) < 1.2); a = np.maximum(a, q); b = np.where(q > .5, .75, b)
    return pinta((1, a), b=b)
def vitral(): z = ruido(131, 4, 7, 11); k = abs((z * 3.2) % 1 - .5); return pinta((1, np.clip(1.4 * (np.sin(z * 9) * .5 + .5) - .2, 0, 1)), (2, borde((k - .05) * .09)))
def plisado(): n = 20; f = (U * n) % 1; return pinta((1, .22 * (f < .5)), b=.5 + .30 * np.where(f < .72, f / .72 - .5, .5 - (f - .72) / .28))


# nombre: (metros que mide el mosaico, dibujo)
ESTAMPADOS = {
    "liso": (.3, lambda: pinta()), "raya_fina": (.10, lambda: pinta((1, raya(U, 12, .30)))), "raya_ancha": (.24, lambda: pinta((1, raya(U, 4, .5)))), "marinera": (.12, lambda: pinta((1, raya(V, 4, .36)))), "raya_doble": (.20, lambda: pinta((1, raya(V, 2, .45)), (2, raya(V + .25, 2, .10)))),
    "diplomatica": (.12, lambda: pinta((1, .6 * raya(U, 6, .05)))), "vichy": (.10, lambda: vichy(8)), "cuadros": (.24, madras), "gales": (.20, gales), "espiga": (.05, espiga), "chevron": (.24, lambda: chevron(6)), "lunar": (.16, lambda: lunares(4, .22)), "lunar_chico": (.08, lambda: lunares(6, .17)),
    "palma": (.42, lambda: palma(3, 7, .36)), "monstera": (.44, lambda: monstera(8, 7, .36)), "hibisco": (.40, lambda: flores(12, 7, .40, 5, .30, .20)), "florecita": (.16, lambda: flores(14, 13, .17, 5, .35, .28)), "margarita": (.26, lambda: flores(16, 9, .28, 11, .45, .34, False)), "botanico": (.34, lambda: flores(18, 9, .30, 6, .5, .18)),
    "olas": (.22, lambda: olas(5, .22)), "ikat": (.26, ikat), "azulejo": (.24, azulejo), "geometrico": (.24, geometrico), "conchas": (.18, conchas), "anclas": (.20, anclas), "estrellas": (.30, estrellas), "leopardo": (.28, leopardo), "tenido": (.60, tenido), "acuarela": (.70, acuarela), "pincelada": (.30, pinceladas),
    "mascada": (.50, mascada), "brocado": (.16, brocado), "lentejuela": (.16, lentejuela), "jaspe": (.12, jaspe), "deslave": (.30, deslave),
    "rosas": (.52, rosas), "cachemira": (.36, cachemira), "encaje_flor": (.13, encaje_flor), "pedreria": (.15, pedreria), "vitral": (.48, vitral), "plisado": (.20, plisado),
}


def relieve(h, fuerza):
    """De una altura que se repite, el relieve y la sombra."""
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * fuerza, (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * fuerza; s = np.clip(.5 + (h - gaussian_filter(h, 6, mode="wrap")) * .9, 0, 1); return np.stack([np.clip(.5 - gx, 0, 1), np.clip(.5 - gy, 0, 1), s], -1)
def tejido(nx, ny, salto=1, irreg=.15, sube=1):
    """Urdimbre y trama: `salto` 1 es tafetán; 3, sarga (mezclilla); 5, satín."""
    i, j = np.floor(U * nx), np.floor(V * ny); x, y = (U * nx) % 1, (V * ny) % 1; ar = ((i * sube + j) % (salto + 1)) > 0 if salto > 1 else (i + j) % 2 > 0; w = 1 + irreg * ruido(81, 64, 128); a = np.sqrt(np.clip(1 - ((x - .5) * 2) ** 2, 0, 1)) * (.65 + .35 * np.sin(np.pi * y)); b = np.sqrt(np.clip(1 - ((y - .5) * 2) ** 2, 0, 1)) * (.65 + .35 * np.sin(np.pi * x)); return np.where(ar, a * w, b * (2 - w) * .85)
def punto(n=22, m=28): x, y = (U * n) % 1 - .5, (V * m) % 1; y = (y + abs(x) * .9) % 1; return np.sqrt(np.clip(1 - ((abs(x) - .24) / .24) ** 2, 0, 1)) * (.55 + .45 * np.sin(np.pi * y))
def encaje(): n = 3; x, y = envuelve(U * n + .5 * (np.floor(V * n) % 2)), envuelve(V * n - .5); r, t = np.hypot(x, y), np.arctan2(x, y); f = np.exp(-((r - .28 - .10 * np.cos(6 * t)) / .035) ** 2) + np.exp(-(r / .08) ** 2) + np.exp(-((r - .46) / .03) ** 2); red = np.maximum(raya(U + V, 24, .3), raya(U - V, 24, .3)) * .5; return np.clip(f + red, 0, 1)
TRAMAS = {"lino": (.022, lambda: relieve(tejido(30, 30, 1, .45), .9)), "algodon": (.016, lambda: relieve(tejido(36, 36, 1, .12), .7)), "punto": (.026, lambda: relieve(punto(), .8)), "mezclilla": (.020, lambda: relieve(tejido(32, 32, 3, .2), .9)), "saten": (.016, lambda: relieve(.35 * tejido(28, 56, 5, .05, 2), .25)), "lycra": (.012, lambda: relieve(punto(32, 40) * .5, .35)),
          "lana": (.030, lambda: relieve(tejido(30, 30, 3, .35) * .7 + .3 * ruido(91, 128, 200), .6)), "encaje": (.045, lambda: relieve(encaje(), .8)), "pique": (.022, lambda: relieve(np.clip(np.cos(U * pi2 * 14) * np.cos(V * pi2 * 14) + .3 * np.cos(U * pi2 * 28), -1, 1) * .5 + .5, .6)), "terciopelo": (.020, lambda: relieve(.5 + .5 * ruido(95, 160, 220), .25))}


def main():
    # cada mosaico lleva arriba y abajo 16 renglones repetidos: así, al comprimir, su vecino no lo mancha y la tela no muestra rayitas donde se repite
    def guarda(d, f, q):
        L = []
        for n, (m, dib) in d.items(): z = np.clip(dib(), 0, 1); L.append(z.reshape(N, S, N, S, 3).mean((1, 3)))
        L = [np.vstack([m[-16:], m, m[:16]]) for m in L]; im = (np.vstack(L) * 255 + .5).astype(np.uint8); Image.fromarray(im).save(f, "WEBP", quality=q, method=6); print(f.name, len(L), f.stat().st_size // 1024, "KB"); return L
    sal = RAIZ / "web/mundo/ropa"; sal.mkdir(parents=True, exist_ok=True); E = guarda(ESTAMPADOS, sal / "estampados.webp", 82); T = guarda(TRAMAS, sal / "tramas.webp", 84)
    (RAIZ / "data/ropa_telas.json").write_text(json.dumps({"_": "Lo escribe herramientas/ropa/telas.py: en qué orden vienen y cuántos metros mide cada mosaico", "estampados": {n: m for n, (m, _) in ESTAMPADOS.items()}, "tramas": {n: m for n, (m, _) in TRAMAS.items()}}, ensure_ascii=False, indent=1) + "\n")
    if len(sys.argv) > 1:
        A, B_, C = np.array([.93, .90, .82]), np.array([.10, .32, .42]), np.array([.85, .42, .25]); W = []
        for z in E: c = A * (1 - z[..., :1] - z[..., 1:2]) + B_ * z[..., :1] + C * z[..., 1:2]; W.append((c * (.6 + .8 * z[..., 2:]))[16:-16])
        W += [t[16:-16] for t in T]; W += [np.ones((N, N, 3))] * (-len(W) % 9); Image.fromarray((np.clip(np.vstack([np.hstack(W[i:i + 9]) for i in range(0, len(W), 9)]), 0, 1) * 255).astype(np.uint8)).save(sys.argv[1])


if __name__ == "__main__": main()
