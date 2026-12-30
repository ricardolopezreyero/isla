# RLR · Isla La Encantada — Ricardo López Reyero
# ATLAS DE LA COMIDA: una sola lámina con todas las texturas de los platillos (costra de carne, miga, lechuga, jitomate, queso, caldo…).
# Todo está pintado aquí con números: nada se bajó de ningún lado. Una lámina para todo = una sola llamada de dibujo para todo lo que se come.
#   python3 herramientas/platillos/atlas.py            escribe web/mundo/tex/comida/comida.webp (color), comida_n.webp (relieve en rojo y verde, aspereza en azul)
#                                                      y web/mundo/js/materiales/comida_tabla.js (qué tanto deja pasar la luz cada celda y cuáles son metal)
#   python3 herramientas/platillos/atlas.py --ver x.png   además, una hoja para revisarlas
# Para celular: node herramientas/materiales/ktx2.mjs
# Agregar una celda: una función con @celda(nombre, lado, luz=…). Devuelve color (n, n, 3) de 0 a 1, altura en pixeles y aspereza de 0 a 1.
import json
import math
import pathlib
import sys
import numpy as np

_RLR = "Ricardo López Reyero"
RAIZ = pathlib.Path(__file__).resolve().parents[2]
SAL = RAIZ / "web/mundo/tex/comida"
TABLA = RAIZ / "web/mundo/js/materiales/comida_tabla.js"
LADO, MARGEN, PASO = 2048, 6, 128
CELDAS, _PINTA = {}, {}                                                     # nombre → (x, y, lado, luz, metal)
_libre = np.ones((LADO // PASO, LADO // PASO), bool)


def celda(nombre, lado, luz=0.3, metal=0.0):
    """luz: cuánto se le mete la luz (0 porcelana, 0.3 pan, 0.6 pescado, 1 gelatina)."""
    def deco(f):
        k = lado // PASO; n = _libre.shape[0]
        for j in range(0, n - k + 1, k):
            for i in range(0, n - k + 1, k):
                if _libre[j:j + k, i:i + k].all(): _libre[j:j + k, i:i + k] = False; CELDAS[nombre] = (i * PASO, j * PASO, lado, luz, metal); _PINTA[nombre] = f; return f
        raise ValueError(f"el atlas de comida está lleno: no cabe {nombre}")
    return deco


# ── Pinceles ──────────────────────────────────────────────────────────────────────────────────────────────
def azar(k): return np.random.default_rng(k)
def xy(n): a = (np.arange(n) + 0.5) / n; return np.meshgrid(a, a)
def suave(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def hx(c): return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)])
def pinta(t, *paradas):
    """Degradado: pinta(valor, (0, '#…'), (0.5, '#…'), (1, '#…'))."""
    x = [p[0] for p in paradas]; c = np.array([hx(p[1]) for p in paradas]); return np.stack([np.interp(t, x, c[:, i]) for i in range(3)], -1)
def mez(a, b, t): return a + (b - a) * np.asarray(t)[..., None]


def ruido(n, celdas, k, cy=None):
    """Ruido suave de 0 a 1; `celdas` manchas a lo ancho (cy a lo alto)."""
    import cv2
    cy = cy or celdas; g = azar(k).random((int(cy) + 4, int(celdas) + 4), dtype=np.float32); L = cv2.resize(g, (int(n * (celdas + 4) / celdas), int(n * (cy + 4) / cy)), interpolation=cv2.INTER_CUBIC); a, b = int(n / cy * 2), int(n / celdas * 2); return np.clip(L[a:a + n, b:b + n], 0, 1)


def nubes(n, celdas, k, oct_=5, gana=0.5):
    s, a, t = 0, 1, 0
    for o in range(oct_):
        c = celdas * 2 ** o
        if c > n / 1.5: break
        s = s + a * ruido(n, c, k + o * 17); t += a; a *= gana
    return s / t


def granos(n, celdas, k, X=None, Y=None):
    """Granos sueltos: (distancia al centro del más cercano, distancia al segundo menos la del primero, número del grano)."""
    x, y = xy(n); x, y = (x if X is None else X) * celdas, (y if Y is None else Y) * celdas; g = azar(k); m = int(celdas) + 6; O = g.random((m, m, 2)); I = g.random((m, m)); i, j = np.floor(x).astype(int), np.floor(y).astype(int); d1, d2, q = np.full(x.shape, 9.0), np.full(x.shape, 9.0), np.zeros(x.shape)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            u, v = (i + a + 2) % m, (j + b + 2) % m; d = np.hypot(i + a + O[v, u, 0] - x, j + b + O[v, u, 1] - y); c = d < d1; d2 = np.where(c, d1, np.minimum(d2, d)); q = np.where(c, I[v, u], q); d1 = np.where(c, d, d1)
    return d1, d2 - d1, q


def vetas(n, k, nx, ny, tuerce=0.02):
    """Fibras a lo largo de X: ruido muy estirado, con algo de torcedura."""
    import cv2
    x, y = xy(n); y2 = y + (nubes(n, 3, k + 5, 3) - 0.5) * tuerce * 2; a = ruido(n, nx, k, ny); b = ruido(n, nx * 2, k + 1, ny * 2.1); im = (a * 0.6 + b * 0.4).astype(np.float32)
    return cv2.remap(im, (x * n - 0.5).astype(np.float32), (y2 * n - 0.5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def puntos(n, cuantos, k, r0, r1, deja=0):
    """Manchitas redondas de borde suave: (cuánto cubre 0–1, número de mancha)."""
    g = azar(k); M = np.zeros((n, n)); Q = np.zeros((n, n))
    for _ in range(cuantos):
        x, y, r = g.random() * n, g.random() * n, r0 + (r1 - r0) * g.random() ** 1.6; e = 0.7 + 0.6 * g.random(); a = g.random() * 3.14; q = g.random(); R = int(r * 1.8) + 2; i0, i1, j0, j1 = max(0, int(x) - R), min(n, int(x) + R + 1), max(0, int(y) - R), min(n, int(y) + R + 1)
        if i0 >= i1 or j0 >= j1: continue
        u, v = np.meshgrid(np.arange(i0, i1) - x, np.arange(j0, j1) - y); p, w = (u * math.cos(a) + v * math.sin(a)) / e, (-u * math.sin(a) + v * math.cos(a)) * e; m = 1 - suave(r - 1.2, r + 0.6, np.hypot(p, w)); s = M[j0:j1, i0:i1]; Q[j0:j1, i0:i1] = np.where(m > s, q, Q[j0:j1, i0:i1]); np.maximum(s, m, out=s)
    return M, Q


# ══ Carnes ════════════════════════════════════════════════════════════════════════════════════════════════
@celda("costra", 512, 0.18)
def costra(n):                                                             # molido a la plancha: granos tostados, grietas hondas con jugo y puntas casi negras
    x, y = xy(n); w, w2 = (nubes(n, 14, 3, 4) - .5) * 0.16, (nubes(n, 14, 4, 4) - .5) * 0.16; d, e, q = granos(n, 15, 5, x + w, y + w2); d2, e2, _ = granos(n, 38, 9, x - w * .6, y + w2 * .6); m = nubes(n, 4, 11); f = nubes(n, 60, 21, 3); honda = suave(.30, .62, nubes(n, 11, 15, 3)); alto = np.clip(1 - d * 1.05, 0, 1) ** 0.8 * .6 + nubes(n, 22, 17, 4) * .5; g = 1 - (1 - suave(0.0, 0.16, e)) * honda
    t = 0.06 + 0.50 * alto * (.35 + .65 * g) + 0.42 * (m - 0.4) + 0.08 * (q - 0.5) + 0.22 * (f - 0.5) + 0.12 * (1 - d2); c = pinta(t, (0, "#1f0c06"), (0.18, "#43190c"), (0.42, "#74331a"), (0.62, "#97502a"), (0.85, "#b8733f"), (1, "#cf9258"))
    quem = suave(0.60, 0.78, nubes(n, 7, 31, 4)) * suave(0.35, 0.7, alto); c = mez(c, hx("#1c0d08"), quem * 0.72); gra, _ = puntos(n, 220, 33, 1.5, 4.5); c = mez(c, hx("#d69c66"), gra * 0.45)
    return c, alto * g * 15 + (1 - d2) * 4 + f * 3, 0.62 - 0.30 * suave(0.35, 0.65, nubes(n, 9, 41)) - 0.12 * (1 - g)


@celda("molido", 256, 0.45)
def molido(n):                                                             # interior de la hamburguesa: hebras de molido, grasa y huequitos con jugo
    x, y = xy(n); w, w2 = (nubes(n, 11, 53, 4) - .5) * 0.22, (nubes(n, 11, 54, 4) - .5) * 0.22; d, e, q = granos(n, 11, 55, x + w, y + w2); f = nubes(n, 26, 57, 4); hu = suave(.62, .74, nubes(n, 15, 58, 3)); t = 0.52 + 0.22 * (q - 0.5) + 0.60 * (f - 0.5) - 0.22 * suave(0.14, 0.0, e) * suave(.4, .6, nubes(n, 7, 60)) - .45 * hu
    c = pinta(t, (0, "#93402f"), (0.25, "#bd6350"), (0.5, "#db8873"), (0.75, "#e9a791"), (1, "#f7d2bf")); g, _ = puntos(n, 60, 59, 1.2, 4.2); c = mez(c, hx("#f0d2bc"), g * 0.6); return c, (1 - d) * 5 * suave(0, .2, e) + f * 9 - hu * 6, 0.42 - 0.22 * suave(0.4, 0.7, nubes(n, 6, 61))


@celda("asado", 512, 0.18)
def asado(n):                                                              # corte a la parrilla: fibra, costra y marcas cruzadas de la rejilla
    x, y = xy(n); fib = vetas(n, 71, 14, 90, 0.05); m = nubes(n, 5, 73); f = nubes(n, 50, 75, 3); t = 0.34 + 0.40 * (fib - 0.5) + 0.42 * (m - 0.5) + 0.20 * (f - 0.5)
    def raya(a, sep, k): u = (x * math.cos(a) + y * math.sin(a)) / sep + (nubes(n, 4, k, 2) - 0.5) * 0.10; v = np.abs(u - np.floor(u) - 0.5); return 1 - suave(0.10, 0.20, v + (f - 0.5) * 0.08)
    r = np.maximum(raya(0.9, 0.135, 77), 0.42 * raya(0.9 - 1.25, 0.135, 78) * suave(0.35, .6, m)); c = pinta(t, (0, "#2e120a"), (0.25, "#5b2915"), (0.5, "#8a4a29"), (0.75, "#ab6a3f"), (1, "#c98c5c")); c = mez(c, hx("#1a0b06"), r * 0.88); s, _ = puntos(n, 90, 79, 1.2, 3.0); c = mez(c, hx("#f3e6d2"), s * 0.35)
    p, _ = puntos(n, 130, 80, 1.0, 2.8); c = mez(c, hx("#22140d"), p * 0.8); return c, fib * 6 + f * 4 - r * 7 + p * 3 + s * 3, 0.50 - 0.24 * suave(0.4, 0.62, nubes(n, 7, 81)) + r * 0.12


@celda("res", 256, 0.55)
def res(n):                                                                # res término medio, vista en el corte: orilla café, franja rosa, centro rojo. v = del borde de abajo al de arriba
    x, y = xy(n); fib = vetas(n, 91, 40, 9, 0.03); b = np.minimum(y, 1 - y) + (nubes(n, 6, 93, 3) - 0.5) * 0.07; c = pinta(b, (0, "#4a2314"), (0.045, "#8b5138"), (0.10, "#b9806a"), (0.17, "#cf7f74"), (0.27, "#d3605c"), (0.40, "#c8444a"), (0.5, "#c03a43"))
    c = c * (0.86 + 0.28 * fib[..., None]); g = (1 - suave(.0, .022, np.abs(nubes(n, 5, 95, 4) - .5))) * suave(.52, .62, nubes(n, 4, 96)) * suave(0.05, 0.12, b); c = mez(c, hx("#f4d8c6"), g * 0.62); return c, fib * 4 + g * 2, 0.34 - 0.14 * suave(0.4, 0.7, nubes(n, 5, 97)) + 0.3 * suave(0.10, 0.02, b)


@celda("pato", 128, 0.5)
def pato(n): x, y = xy(n); fib = vetas(n, 101, 20, 8, 0.03); b = y + (nubes(n, 5, 103, 3) - 0.5) * 0.08; c = pinta(b, (0, "#7a4638"), (0.10, "#b57565"), (0.3, "#c96a5c"), (0.6, "#c25f54"), (0.76, "#cf9078"), (0.82, "#f0dcc0"), (0.93, "#e8c48c"), (1, "#7a3a18")) * (0.9 + 0.2 * fib[..., None]); return c, fib * 3, np.full((n, n), 0.30)


@celda("adobada", 256, 0.35)
def adobada(n):                                                            # pastor, birria, pollo en adobo: rojo naranja, orillas tostadas, hebra
    fib = vetas(n, 111, 9, 34, 0.08); m = nubes(n, 5, 113); f = nubes(n, 30, 115, 3); t = 0.5 + 0.5 * (fib - 0.5) + 0.5 * (m - 0.5) + 0.25 * (f - 0.5); c = pinta(t, (0, "#5a1a0a"), (0.3, "#a33a14"), (0.55, "#cc5a20"), (0.8, "#e07d34"), (1, "#f0a45c")); q = suave(0.62, 0.74, nubes(n, 6, 117)); c = mez(c, hx("#2c100a"), q * 0.75); return c, fib * 7 + f * 4, 0.42 - 0.2 * suave(0.4, 0.65, nubes(n, 6, 119))


@celda("hebra", 256, 0.5)
def hebra(n):                                                              # carne deshebrada clara (pollo, cerdo, cangrejo); se tiñe
    fib = vetas(n, 121, 6, 44, 0.12); f = vetas(n, 123, 12, 90, 0.05); t = 0.15 + 0.6 * fib + 0.3 * f; c = pinta(t, (0, "#a8764e"), (0.35, "#dab58c"), (0.6, "#efd9ba"), (1, "#fbf2e2")); return c, fib * 10 + f * 3, np.full((n, n), 0.50)


@celda("tocino", 128, 0.45)
def tocino(n): x, y = xy(n); u = y + (nubes(n, 4, 131, 3) - 0.5) * 0.30; b = 0.5 + 0.5 * np.sin(u * 22); f = nubes(n, 18, 133, 3); c = mez(pinta(f, (0, "#6a1c10"), (0.5, "#a83420"), (1, "#c95a38")), pinta(f, (0, "#d99a62"), (1, "#f5d6a8")), suave(0.45, 0.8, b)); c = mez(c, hx("#4a180c"), suave(0.6, 0.8, nubes(n, 6, 135)) * 0.6); return c, b * 3 + f * 3, np.full((n, n), 0.32)


@celda("jamon", 256, 0.6)
def jamon(n):                                                              # jamón serrano y embutido: rojo vino con vetas de grasa
    v = np.abs(vetas(n, 141, 3, 9, 0.25) - 0.5); g = 1 - suave(0.012, 0.055, v); f = nubes(n, 26, 143, 3); m = nubes(n, 3, 145); c = pinta(0.3 + 0.5 * m + 0.3 * (f - 0.5), (0, "#6e1a1c"), (0.4, "#a02c2c"), (0.7, "#bd4840"), (1, "#d97a68")); c = mez(c, hx("#f3d8c4"), g * 0.85); c = mez(c, hx("#f0d0b4"), suave(0.10, 0.04, xy(n)[1]) * 0.95); return c, f * 2 + g * 1.5, np.full((n, n), 0.36)


@celda("salami", 128, 0.5)
def salami(n): x, y = xy(n); r = np.hypot(x - .5, y - .5) * 2; f = nubes(n, 20, 151, 3); g, _ = puntos(n, 80, 153, 1.5, 5); c = pinta(f, (0, "#8a1c10"), (0.5, "#b8351c"), (1, "#d25a30")); c = mez(c, hx("#f0c8a0"), g * 0.75); c = mez(c, hx("#3f0f08"), suave(0.82, 1.0, r) * 0.85); return c, f * 3 + g * 2 + suave(.7, 1, r) * 5, 0.30 + 0.15 * r


# ══ Mar ═══════════════════════════════════════════════════════════════════════════════════════════════════
@celda("camaron", 256, 0.65)
def camaron(n):                                                            # camarón cocido: v a lo largo; franjas coral sobre carne blanca
    x, y = xy(n); s = 0.5 + 0.5 * np.sin((y + (nubes(n, 5, 161, 3) - 0.5) * 0.05) * 2 * math.pi * 6.5); lomo = 0.5 + 0.5 * np.cos((x - 0.25) * 2 * math.pi); f = nubes(n, 30, 163, 3); t = 0.18 + 0.55 * s ** 1.4 * (0.35 + 0.65 * lomo) + 0.2 * lomo + 0.2 * (f - .5); c = pinta(t, (0, "#fdf1e4"), (0.25, "#fbdcc4"), (0.5, "#f6ab82"), (0.75, "#ee7c4e"), (1, "#dd5527")); return c, s * 3 + f * 2, 0.24 + 0.1 * f


@celda("langosta", 256, 0.25)
def langosta(n):                                                           # caparazón cocido: rojo encendido, moteado naranja y puntitos
    m = nubes(n, 7, 171); f = nubes(n, 34, 173, 3); g, _ = puntos(n, 260, 175, 1.2, 3.4); t = 0.42 + 0.7 * (m - 0.5) + 0.25 * (f - 0.5); c = pinta(t, (0, "#8c1408"), (0.35, "#c42a10"), (0.6, "#e2491a"), (0.85, "#f2782e"), (1, "#f9b264")); c = mez(c, hx("#fbd09a"), g * 0.40); return c, g * 5 + f * 3, 0.22 + 0.18 * m


@celda("blanco_mar", 256, 0.75)
def blanco_mar(n):                                                         # carne blanca de pescado o langosta, cocida: lascas y brillo de perla; se tiñe
    x, y = xy(n); v = vetas(n, 181, 5, 12, 0.18); l = 1 - suave(0.0, 0.05, np.abs(np.sin(v * 13)) ); f = nubes(n, 24, 183, 3); c = pinta(0.55 + 0.45 * (v - 0.5) + 0.2 * (f - .5), (0, "#eadbc4"), (0.5, "#f8efe0"), (1, "#fffaf1")); c = mez(c, hx("#d9bd98"), l * 0.45); return c, v * 6 - l * 4 + f * 2, 0.36 - 0.12 * suave(.4, .7, nubes(n, 6, 185))


@celda("salmon", 256, 0.75)
def salmon(n):                                                             # salmón crudo: naranja con vetas de grasa en arco
    x, y = xy(n); u = y * 9 + 1.4 * (x - .5) ** 2 * 4 + (nubes(n, 3, 191, 3) - .5) * 1.6; v = np.abs(u - np.floor(u) - .5) * 2; g = suave(0.74, 0.97, v); f = nubes(n, 30, 193, 3); c = pinta(0.45 + 0.5 * (f - .5) + 0.2 * (nubes(n, 4, 195) - .5), (0, "#e4602c"), (0.5, "#f27c42"), (1, "#f9a06a")); c = mez(c, hx("#fde0c4"), g * 0.8); return c, f * 1.5 + g * 2, 0.16 + 0.08 * f


@celda("atun", 256, 0.7)
def atun(n):                                                               # atún crudo: rojo rubí, fibra fina
    v = vetas(n, 201, 8, 26, 0.10); f = nubes(n, 24, 203, 3); m = nubes(n, 3, 205); c = pinta(0.5 + 0.5 * (v - .5) + 0.3 * (f - .5) + 0.3 * (m - .5), (0, "#7c1420"), (0.4, "#b3222f"), (0.65, "#cc3a40"), (1, "#e2696a")); return c, v * 2.5 + f, 0.16 + 0.1 * f


@celda("pulpo", 256, 0.45)
def pulpo(n):                                                              # pulpo a las brasas: vino y morado, con las puntas quemadas
    m = nubes(n, 5, 211); f = nubes(n, 28, 213, 3); t = 0.42 + 0.7 * (m - .5) + 0.35 * (f - .5); c = pinta(t, (0, "#2c0f16"), (0.3, "#6d2433"), (0.55, "#9c4450"), (0.8, "#c77a78"), (1, "#eabfae")); c = mez(c, hx("#1c0a0a"), suave(.6, .75, nubes(n, 6, 215)) * .7); return c, f * 5, 0.32 - 0.12 * m


@celda("piel_pez", 256, 0.35)
def piel_pez(n):                                                           # piel de pescado dorada a la talla: escama fina, adobo y tostado
    x, y = xy(n); j = np.floor(y * 34); e = np.hypot(((x * 30 + (j % 2) * .5) % 1) - .5, ((y * 34) % 1) - .2); m = nubes(n, 4, 221); f = nubes(n, 22, 223, 3); t = 0.45 + 0.7 * (m - .5) + 0.3 * (f - .5) - 0.2 * suave(.35, .7, e); c = pinta(t, (0, "#8a4a24"), (0.3, "#c98444"), (0.55, "#e8b070"), (0.8, "#f6d09c"), (1, "#fde8c4")); c = mez(c, hx("#2a140a"), suave(.64, .80, nubes(n, 6, 225)) * .62); return c, (1 - e) * 4 + f * 3, 0.36 + 0.12 * f


@celda("concha", 128, 0.05)
def concha(n): x, y = xy(n); r = np.hypot(x - .5, y - 1.05); a = 0.5 + 0.5 * np.sin(r * 60 + nubes(n, 4, 231) * 6); c = pinta(a * .6 + .4 * nubes(n, 6, 233), (0, "#0e0f18"), (0.5, "#20222e"), (1, "#4a4c5c")); return c, a * 3, np.full((n, n), 0.22)


# ══ Panes y maíz ══════════════════════════════════════════════════════════════════════════════════════════
@celda("bollo", 512, 0.30)
def bollo(n):                                                              # brioche barnizado con huevo: cobre arriba, dorado a los lados, arruguitas y poros
    x, y = xy(n); r = np.hypot(x - .5, y - .5) * 2; m = nubes(n, 5, 241); f = nubes(n, 70, 243, 3); a = nubes(n, 16, 245, 4); t = r + (m - .5) * 0.26 + (f - .5) * 0.10; c = pinta(t, (0, "#9a4a12"), (0.30, "#b25d1a"), (0.55, "#c97726"), (0.75, "#dc9640"), (0.90, "#ebb966"), (1.0, "#f4d596"), (1.3, "#f7e2b2")); p, _ = puntos(n, 260, 247, 0.8, 2.2); c = mez(c, hx("#7a3a0e"), p * .35)
    ar = np.abs(a - .5); g = 1 - suave(0, .035, ar); return mez(c, hx("#8a4312"), g * .07), a * 3 + f * 1.4 - p * 2 - g * .15, 0.30 + 0.18 * suave(.7, 1, r) + 0.06 * f


@celda("miga", 256, 0.75)
def miga(n):                                                               # miga de brioche tostada: panal de poros disparejos
    f = nubes(n, 40, 251, 3); d, e, q = granos(n, 17, 253); d2, e2, q2 = granos(n, 38, 255); h = suave(0.36, 0.12, d) * (q > .42) * .9 + suave(0.34, 0.15, d2) * (q2 > .45) * .6; h = np.clip(h, 0, 1); c = pinta(0.55 + .4 * (nubes(n, 6, 257) - .5) + .4 * (f - .5), (0, "#efc985"), (.5, "#fbe3b0"), (1, "#fff3d6")); c = mez(c, hx("#cf9a55"), h * .55); return c, -h * 9 + f * 4, np.full((n, n), 0.88)


@celda("tostado", 256, 0.4)
def tostado(n):                                                            # pan tostado o masa dorada: burbujas y zonas café
    m = nubes(n, 5, 261); f = nubes(n, 36, 263, 3); d, e, q = granos(n, 24, 265); p = suave(.32, .1, d) * (q > .6); t = .45 + .9 * (m - .5) + .3 * (f - .5); c = pinta(t, (0, "#8a4a18"), (.25, "#b8742c"), (.5, "#d9a04e"), (.75, "#ecc684"), (1, "#f7e2b4")); return mez(c, hx("#8a5422"), p * .5), f * 4 - p * 5 + m * 4, 0.78 - .1 * f


@celda("masa_horno", 256, 0.35)
def masa_horno(n):                                                         # orilla de pizza de leña: harina, burbujas y manchas de leopardo
    m = nubes(n, 5, 271); f = nubes(n, 30, 273, 3); t = .55 + .8 * (m - .5) + .25 * (f - .5); c = pinta(t, (0, "#b87a34"), (.35, "#dcae66"), (.6, "#efd39a"), (1, "#faedcc")); d, e, q = granos(n, 7, 275); q2 = suave(.45, .12, d + (f - .5) * .3) * (q > .45); c = mez(c, hx("#2a130a"), q2 * .86); c = mez(c, hx("#8a4a1c"), suave(.75, .35, d) * (q > .45) * .35); return c, m * 8 + f * 3, np.full((n, n), 0.82)


@celda("tortilla", 256, 0.45)
def tortilla(n):                                                           # tortilla de maíz hecha a mano: manchas del comal
    m = nubes(n, 6, 281); f = nubes(n, 50, 283, 3); c = pinta(.5 + .5 * (m - .5) + .45 * (f - .5), (0, "#dcb260"), (.5, "#efd391"), (1, "#f9ebc2")); d, e, q = granos(n, 9, 285); b = suave(.42, .10, d + (f - .5) * .35) * (q > .5); c = mez(c, hx("#7e4a1c"), b * .62); c = mez(c, hx("#3a1c0c"), suave(.22, .05, d + (f - .5) * .25) * (q > .68) * .7); s, _ = puntos(n, 200, 287, .7, 1.8); return mez(c, hx("#b98a3c"), s * .5), f * 3 + b * 4, np.full((n, n), 0.84)


@celda("totopo", 128, 0.4)
def totopo(n): m = nubes(n, 4, 291); f = nubes(n, 24, 293, 3); d, e, q = granos(n, 10, 295); b = suave(.4, .1, d) * (q > .45); c = pinta(.5 + .6 * (m - .5) + .3 * (f - .5), (0, "#b06a1c"), (.4, "#dc9c3c"), (.7, "#efc066"), (1, "#f9e0a0")); s, _ = puntos(n, 60, 297, .6, 1.4); c = mez(c, hx("#fff6e0"), s * .7); return c, b * 6 + f * 2, 0.55 - .1 * f


@celda("papa", 256, 0.5)
def papa(n):                                                               # papa frita: ampollas doradas, orillas más tostadas (u a lo ancho)
    x, y = xy(n); f = nubes(n, 40, 301, 3); d, e, q = granos(n, 22, 303); b = suave(.42, .15, d) * (q > .4); m = nubes(n, 6, 305); o = suave(.30, .5, np.abs(x - .5)); t = .62 + .5 * (m - .5) + .25 * (f - .5) - .22 * o - .08 * b; c = pinta(t, (0, "#a85f14"), (.3, "#d08a28"), (.55, "#ecb347"), (.8, "#f8d06e"), (1, "#fde8a0")); s, _ = puntos(n, 70, 307, .7, 1.7); return mez(c, hx("#fffaf0"), s * .75), b * 6 + f * 3 + s * 3, 0.50 - .14 * suave(.45, .65, nubes(n, 8, 309))


@celda("frito", 256, 0.35)
def frito(n):                                                              # empanizado, churro, pollo frito: crestas crujientes
    w = nubes(n, 6, 311) * .08; x, y = xy(n); d, e, q = granos(n, 15, 313, x + w, y - w); f = nubes(n, 44, 315, 3); t = .2 + .6 * (1 - d) + .3 * (f - .5) + .4 * (nubes(n, 5, 317) - .5); c = pinta(t, (0, "#5e2a0a"), (.25, "#96501a"), (.5, "#c17c30"), (.75, "#dfa656"), (1, "#f4d290")); return c, (1 - d) * 13 + f * 5, 0.58 - .1 * f


@celda("waffle", 128, 0.35)
def waffle(n): m = nubes(n, 4, 321); f = nubes(n, 26, 323, 3); c = pinta(.5 + .8 * (m - .5) + .3 * (f - .5), (0, "#8c4b16"), (.4, "#c27c2e"), (.7, "#dda552"), (1, "#f2cd88")); return c, f * 4 + m * 3, 0.62 - .1 * f


@celda("hotcake", 256, 0.4)
def hotcake(n):                                                            # hot cake visto de arriba: cara dorada pareja con su encaje y orilla clara
    x, y = xy(n); r = np.hypot(x - .5, y - .5) * 2; f = nubes(n, 40, 331, 3); m = nubes(n, 7, 333); d, e, q = granos(n, 26, 335); p = suave(.35, .1, d) * (q > .55); t = np.where(r < .9, .5 + .7 * (m - .5) - .1 * r, .5) + (f - .5) * .15; c = pinta(t, (0, "#94501a"), (.35, "#b86d26"), (.6, "#cf8a3a"), (1, "#e6b468")); c = mez(c, hx("#f4d798"), suave(.86, .95, r)); return mez(c, hx("#8a4a18"), p * .25), f * 2 - p * 2, np.full((n, n), 0.7)


@celda("arroz", 256, 0.75)
def arroz(n):                                                              # arroz cocido: granos largos en todas direcciones; se tiñe
    g = azar(341); H = np.zeros((n, n)); V = np.zeros((n, n))
    for k in range(1500):
        x, y, a, l, w, v = g.random() * n, g.random() * n, g.random() * 3.14159, 10 + g.random() * 4, 3.4 + g.random(), g.random(); R = 16; i0, i1, j0, j1 = max(0, int(x) - R), min(n, int(x) + R), max(0, int(y) - R), min(n, int(y) + R)
        if i0 >= i1 or j0 >= j1: continue
        u, t = np.meshgrid(np.arange(i0, i1) - x, np.arange(j0, j1) - y); p, q = u * math.cos(a) + t * math.sin(a), -u * math.sin(a) + t * math.cos(a); h = np.sqrt(np.clip(1 - (p / l) ** 2 - (q / w) ** 2, 0, 1)) * .55 + k / 1500 * .45; m = (p / l) ** 2 + (q / w) ** 2 < 1; H[j0:j1, i0:i1] = np.where(m, h, H[j0:j1, i0:i1]); V[j0:j1, i0:i1] = np.where(m, v, V[j0:j1, i0:i1])
    c = pinta(H * .8 + V * .2, (0, "#b9a27a"), (.35, "#e6d8b8"), (.7, "#f9f3e2"), (1, "#fffdf6")); return c, H * 12, 0.42 + .1 * V


@celda("pasta", 128, 0.6)
def pasta(n): f = nubes(n, 20, 351, 3); v = vetas(n, 353, 3, 16); c = pinta(.55 + .35 * (f - .5) + .3 * (v - .5), (0, "#d9a83e"), (.5, "#f0cd76"), (1, "#fbe8ae")); p, _ = puntos(n, 22, 355, .6, 1.5); return mez(c, hx("#3a2c1a"), p * .7), f * 1.5, 0.30 + .1 * f


# ══ Verduras y frutas ═════════════════════════════════════════════════════════════════════════════════════
@celda("lechuga", 512, 0.85)
def lechuga(n):                                                            # hoja rizada: v = 0 en la penca, 1 en la orilla; nervaduras que se ramifican
    x, y = xy(n); V = np.zeros((n, n)); a = nubes(n, 9, 361, 4); d, e, q = granos(n, 22, 363); f = nubes(n, 50, 365, 3)
    def nervio(x0, y0, an, l, w, prof):
        g = azar(int(x0 * 911 + y0 * 1777 + prof * 31)); p = [(x0, y0)]
        for i in range(12): an += g.normal(0, .10); x0 += math.cos(an) * l / 12; y0 += math.sin(an) * l / 12; p.append((x0, y0))
        for i in range(12):
            (ax, ay), (bx, by) = p[i], p[i + 1]; ww = w * (1 - i / 13); t = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / max((bx - ax) ** 2 + (by - ay) ** 2, 1e-9), 0, 1); dd = np.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)); np.maximum(V, (1 - suave(ww * .35, ww, dd)) * (1 - prof * .22), out=V)
            if prof < 2 and i % 2 == 1 and i > 1:
                for s in (-1, 1): nervio(bx, by, an + s * (.55 + .2 * g.random()), l * .42 * (1 - i / 18), ww * .55, prof + 1)
    for i, x0 in enumerate((.10, .30, .5, .70, .90)): nervio(x0, -.02, 1.5708 + (x0 - .5) * -.25, 1.05, .020 if i == 2 else .014, 0)
    t = y * .75 + (a - .5) * .42 + (f - .5) * .12 + .10 * suave(.05, .4, e); c = pinta(t, (0, "#eef3c8"), (.18, "#d3e58c"), (.40, "#abd158"), (.65, "#86bd3f"), (.88, "#66a531"), (1.1, "#4c8a26")); c = mez(c, hx("#dfeaaa"), V * .72)
    return c, a * 9 + suave(0, .35, e) * 3 + V * 5 + f * 1, 0.36 + .12 * f


@celda("jitomate", 256, 0.95)
def jitomate(n):                                                           # rebanada de jitomate: piel, pulpa, bolsas de gelatina con semillas y corazón claro
    x, y = xy(n); u, v = x * 2 - 1, y * 2 - 1; r = np.hypot(u, v); a = np.arctan2(v, u) + .3; f = nubes(n, 22, 371, 3); w = (nubes(n, 4, 373) - .5); k = 5; s = np.cos(a * k + w * 1.6); bolsa = suave(-.25, .10, s) * suave(.24, .34, r + w * .1) * suave(.84, .74, r + w * .1); c = pinta(r + (f - .5) * .2, (0, "#f0a07c"), (.18, "#ea7258"), (.4, "#dd3f2b"), (.8, "#d22c1c"), (.94, "#c01d10"), (1, "#9c1008")); c = mez(c, pinta(f, (0, "#c93a12"), (1, "#ee8a3a")), bolsa * .82)
    g = azar(375); S = np.zeros((n, n))
    for i in range(46):
        an, ro = g.random() * 6.283, .40 + g.random() * .32
        if math.cos(an * k) < -.1: continue
        an -= .3; cx, cy = ro * math.cos(an), ro * math.sin(an); q = an + g.normal(0, .5); p1, p2 = (u - cx) * math.cos(q) + (v - cy) * math.sin(q), -(u - cx) * math.sin(q) + (v - cy) * math.cos(q); np.maximum(S, 1 - suave(.6, 1.05, np.hypot(p1 / .052, p2 / .030)), out=S)
    c = mez(c, pinta(f, (0, "#e9c878"), (1, "#fbeab4")), S * .95); return c, bolsa * -5 + S * 7 + f * 2 + suave(.9, 1, r) * 3, 0.20 + .12 * f - .06 * bolsa


@celda("cebolla", 128, 0.9)
def cebolla(n): x, y = xy(n); v = vetas(n, 381, 2, 22, .02); c = pinta(y + (v - .5) * .25, (0, "#7c1f5c"), (.10, "#a83c80"), (.22, "#dca0c4"), (.5, "#f7e6ee"), (.86, "#eec4d8"), (1, "#b45a92")); return c, v * 3, np.full((n, n), 0.24)


@celda("pepino", 128, 0.9)
def pepino(n):                                                             # rebanada de pepino o pepinillo
    x, y = xy(n); u, v = x * 2 - 1, y * 2 - 1; r = np.hypot(u, v); a = np.arctan2(v, u); f = nubes(n, 14, 391, 3); c = pinta(r + (f - .5) * .1, (0, "#d8e69a"), (.4, "#c7da82"), (.55, "#dbe8a8"), (.84, "#bcd272"), (.92, "#5f8a2c"), (1, "#2f5a18")); S = suave(.5, .9, np.cos(a * 3)) * suave(.1, .2, r) * suave(.62, .5, r); c = mez(c, hx("#aec45e"), S * .6); s = suave(.55, .9, np.cos(a * 21)) * S * suave(.25, .35, r); c = mez(c, hx("#f5f3cc"), s * .8); return c, s * 4 - S * 3, np.full((n, n), 0.20)


@celda("citrico", 256, 0.95)
def citrico(n):                                                            # rebanada de limón: cáscara, blanco y gajos con pulpa; se tiñe para naranja o amarillo
    x, y = xy(n); u, v = x * 2 - 1, y * 2 - 1; r = np.hypot(u, v); a = np.arctan2(v, u); k = 10; s = np.abs(((a / (2 * math.pi) * k) % 1) - .5) * 2; an = np.floor(a / (2 * math.pi) * k); pul = vetas(n, 401, 20, 20); rr = nubes(n, 26, 403, 3); g = suave(.0, .12 / np.maximum(r, .12), 1 - s) * suave(.84, .80, r) * suave(.05, .10, r); fib = .5 + .5 * np.sin(a * 90 + rr * 7 + an * 2) * suave(0, .6, r); c = pinta(.35 + .45 * fib + .25 * (rr - .5), (0, "#c9c493"), (.5, "#e9e6bd"), (1, "#fffde2")); c = mez(np.broadcast_to(hx("#fffffa"), c.shape), c, g); c = mez(c, pinta(rr, (0, "#86907a"), (1, "#c8d0b0")), suave(.91, .96, r)); return c, g * (3 + fib * 4), 0.20 + .25 * (1 - g)


@celda("cascara", 128, 0.4)
def cascara(n): d, e, q = granos(n, 22, 411); f = nubes(n, 6, 413); c = pinta(.5 + .5 * (f - .5) + .25 * (d - .4), (0, "#bcbcb0"), (.5, "#dcdcd0"), (1, "#f8f8ee")); return c, -suave(.3, 0, d) * 4, np.full((n, n), 0.30)


@celda("aguacate", 256, 0.7)
def aguacate(n):                                                           # aguacate: v = 0 centro mantequilla, 1 orilla verde
    x, y = xy(n); f = nubes(n, 26, 421, 3); m = nubes(n, 4, 423); c = pinta(y + (m - .5) * .14 + (f - .5) * .05, (0, "#f2e58e"), (.45, "#e6e285"), (.72, "#c6d862"), (.90, "#92bd42"), (1, "#5d9430")); return c, f * 2 + m * 2, 0.34 + .1 * f


@celda("hierba", 256, 0.8)
def hierba(n):                                                             # hoja fina (perejil, cilantro, albahaca): v a lo largo, nervio al centro
    x, y = xy(n); f = nubes(n, 24, 431, 3); c0 = np.abs(x - .5); l = 0.5 + 0.5 * np.cos((y * 1.0 - c0 * 1.1) * 2 * math.pi * 6); ne = 1 - suave(.008, .022, c0); ve = suave(.86, .99, l) * suave(.02, .06, c0); c = pinta(.5 + .5 * (f - .5) + .2 * (y - .5), (0, "#357a1e"), (.5, "#58a532"), (1, "#8fcb52")); c = mez(c, hx("#cfe89a"), np.maximum(ne * .8, ve * .40)); return c, -ve * 3 - ne * 4 + f * 3, np.full((n, n), 0.38)


@celda("nopal", 128, 0.6)
def nopal(n): f = nubes(n, 12, 441, 3); m = nubes(n, 4, 443); c = pinta(.5 + .5 * (m - .5) + .3 * (f - .5), (0, "#2a5414"), (.5, "#527f26"), (1, "#8bb048")); return mez(c, hx("#241a0c"), suave(.62, .74, nubes(n, 5, 445)) * .7), f * 3, np.full((n, n), 0.36)


@celda("poblano", 256, 0.4)
def poblano(n):                                                            # chile poblano asado: verde hondo, piel lisa con tatemado
    f = nubes(n, 20, 451, 3); m = nubes(n, 4, 453); c = pinta(.45 + .7 * (m - .5) + .2 * (f - .5), (0, "#142c0c"), (.4, "#27501a"), (.7, "#40702a"), (1, "#6c9340")); c = mez(c, hx("#150f08"), suave(.58, .74, nubes(n, 7, 455)) * .75); return c, f * 3 + m * 4, 0.26 + .12 * f


@celda("elote", 128, 0.6)
def elote(n):                                                              # elote asado: hileras de granos
    x, y = xy(n); u, v = x * 10, y * 12; j = np.floor(u); d = np.maximum(np.abs(u % 1 - .5), np.abs((v + (j % 2) * .5) % 1 - .5) * .95); q = azar(461).random((20, 20))[np.floor(v + (j % 2) * .5).astype(int) % 20, j.astype(int) % 20]; h = 1 - suave(.30, .5, d); c = pinta(.3 + .55 * h + .3 * (q - .5), (0, "#a86a10"), (.4, "#e8ab26"), (.7, "#f8cc48"), (1, "#fde88a")); return mez(c, hx("#3a1a08"), (suave(.72, .95, q) * .6)), h * 9, np.full((n, n), 0.32)


@celda("pulpa", 256, 0.95)
def pulpa(n):                                                              # pulpa jugosa y neutra (mango, sandía, papaya, piña): se tiñe
    v = vetas(n, 471, 6, 20, .12); f = nubes(n, 36, 473, 3); m = nubes(n, 5, 475); t = .72 + .30 * (v - .5) + .28 * (f - .5) + .2 * (m - .5); c = np.repeat(np.clip(t, 0, 1)[..., None], 3, 2); return c, v * 3 + f * 3, 0.20 + .14 * f


@celda("fresa", 128, 0.8)
def fresa(n):                                                              # fresa y frambuesa por fuera: semillitas hundidas
    x, y = xy(n); u, v = x * 9, y * 9; j = np.floor(v); a, b = (u + (j % 2) * .5) % 1 - .5, v % 1 - .5; d = np.hypot(a / .7, b); f = nubes(n, 12, 481, 3); c = pinta(.5 + .5 * (f - .5) + .3 * (y - .5), (0, "#8c0a12"), (.5, "#c81a22"), (1, "#e5463c")); c = mez(c, hx("#5c070c"), suave(.30, .14, d) * .6); c = mez(c, hx("#f0c860"), suave(.15, .09, d)); return c, suave(.12, .36, d) * 6, np.full((n, n), 0.22)


@celda("kiwi", 128, 0.95)
def kiwi(n): x, y = xy(n); u, v = x * 2 - 1, y * 2 - 1; r = np.hypot(u, v); a = np.arctan2(v, u); f = nubes(n, 16, 491, 3); ra = .5 + .5 * np.sin(a * 34 + f * 3); c = pinta(r + (f - .5) * .1, (0, "#f3f3cc"), (.18, "#eaf0b4"), (.30, "#9cc23c"), (.7, "#76ab2a"), (.93, "#6b9a2a"), (1, "#6a4a20")); c = mez(c, hx("#c9de7c"), ra * suave(.2, .4, r) * suave(.95, .6, r) * .4); s = suave(.4, .8, np.cos(a * 26)) * suave(.27, .32, r) * suave(.47, .40, r); c = mez(c, hx("#140c08"), s); return c, ra * 2 + s * 3, np.full((n, n), 0.20)


@celda("mora", 128, 0.6)
def mora(n): d, e, q = granos(n, 9, 501); f = nubes(n, 10, 503); c = pinta(.8 - d + .2 * (q - .5), (0, "#0c0618"), (.4, "#231140"), (.8, "#43246c"), (1.1, "#8f7ab8")); return c, (1 - d) * 7, 0.24 + .2 * f


@celda("semilla", 128, 0.5)
def semilla(n): f = nubes(n, 14, 511, 3); v = vetas(n, 513, 4, 14); c = pinta(.55 + .4 * (f - .5) + .3 * (v - .5), (0, "#8a5a28"), (.5, "#cfa262"), (1, "#f1d9a6")); return c, f * 3, np.full((n, n), 0.45)       # nuez, almendra, ajonjolí


@celda("hongo", 128, 0.5)
def hongo(n): x, y = xy(n); f = nubes(n, 14, 521, 3); l = .5 + .5 * np.sin(x * 90 + f * 5); c = pinta(y * .8 + .3 * (f - .5) + .1, (0, "#f1dfbe"), (.35, "#d9b27e"), (.7, "#96602e"), (1, "#5a3014")); return mez(c, hx("#7a4c26"), l * suave(.35, .55, y) * suave(.75, .6, y) * .5), f * 3 + l * 1.5, np.full((n, n), 0.34)


# ══ Salsas, quesos, dulces ════════════════════════════════════════════════════════════════════════════════
@celda("salsa_roja", 256, 0.30)
def salsa_roja(n):                                                         # salsa de molcajete: trocitos, semillas, aceite
    x, y = xy(n); d, e, q = granos(n, 15, 531, x + (nubes(n, 14, 532, 3) - .5) * .12, y + (nubes(n, 14, 534, 3) - .5) * .12); f = nubes(n, 28, 533, 3); m = nubes(n, 5, 535); t = .45 + .16 * (q - .5) * suave(0, .3, e) + .35 * (nubes(n, 12, 536, 3) - .5) + .3 * (f - .5) + .4 * (m - .5); c = pinta(t, (0, "#5e0f06"), (.35, "#a32410"), (.6, "#c63c18"), (1, "#e9742e")); s, _ = puntos(n, 34, 537, 1.4, 2.8); c = mez(c, hx("#f3d080"), s * .85); p, _ = puntos(n, 24, 539, 1, 2.4); c = mez(c, hx("#22100a"), p * .7); return c, (1 - d) * 5 + s * 4 + f * 2, 0.24 + .12 * f


@celda("salsa_verde", 256, 0.6)
def salsa_verde(n): x, y = xy(n); d, e, q = granos(n, 16, 541, x + (nubes(n, 14, 542, 3) - .5) * .12, y + (nubes(n, 14, 544, 3) - .5) * .12); f = nubes(n, 28, 543, 3); m = nubes(n, 5, 545); t = .45 + .16 * (q - .5) * suave(0, .3, e) + .35 * (nubes(n, 12, 546, 3) - .5) + .3 * (f - .5) + .4 * (m - .5); c = pinta(t, (0, "#3a5210"), (.35, "#6a8a20"), (.6, "#8fae36"), (1, "#c6d672")); s, _ = puntos(n, 40, 547, 1, 2.2); c = mez(c, hx("#eee7b0"), s * .7); p, _ = puntos(n, 36, 549, 1, 2.6); return mez(c, hx("#24480e"), p * .7), (1 - d) * 5 + s * 3, 0.26 + .1 * f


@celda("mole", 256, 0.25)
def mole(n): f = nubes(n, 26, 551, 3); m = nubes(n, 3, 553); c = pinta(.45 + .5 * (m - .5) + .2 * (f - .5), (0, "#1e0a05"), (.5, "#451a0c"), (1, "#7a3a1c")); return c, m * 5 + f * .8, 0.20 + .08 * f


@celda("crema", 256, 0.8)
def crema(n): f = nubes(n, 20, 561, 3); m = nubes(n, 3, 563); c = pinta(.6 + .5 * (m - .5) + .2 * (f - .5), (0, "#e9dcc2"), (.5, "#f7efdf"), (1, "#fffbf2")); return c, m * 6 + f * 1.2, 0.26 + .1 * f            # crema, nogada, puré, helado: se tiñe


@celda("lisa", 128, 0.7)
def lisa(n): f = nubes(n, 8, 571, 3); m = nubes(n, 3, 573); c = np.repeat((.90 + .16 * (m - .5) + .05 * (f - .5))[..., None], 3, 2); return np.clip(c, 0, 1), m * 3, 0.14 + .06 * f          # cátsup, mostaza, yema, miel: todo el color lo pone el tinte


@celda("caldo", 256, 0.18)
def caldo(n):                                                              # caldo: gotas de grasa que hacen lentes; se tiñe
    m = nubes(n, 4, 581); c = np.repeat((.78 + .24 * (m - .5))[..., None], 3, 2); g, q = puntos(n, 95, 583, 2, 13); g2, _ = puntos(n, 140, 585, 1, 3.5); b = np.maximum(g, g2 * .8); an = np.clip(b * (1 - b) * 4, 0, 1); c = c * (1 + .22 * b[..., None]) + an[..., None] * np.array([.16, .10, .02]); return np.clip(c, 0, 1), b * 3 + m, 0.10 + .04 * m


@celda("queso", 256, 0.75)
def queso(n):                                                              # queso derretido: liso, con brillo de aceite; se tiñe (cheddar, manchego, feta)
    m = nubes(n, 4, 591); f = nubes(n, 22, 593, 3); c = np.repeat((.86 + .20 * (m - .5) + .12 * (f - .5))[..., None], 3, 2); g, _ = puntos(n, 40, 595, 1, 3); return np.clip(mez(c, np.ones(3), g * .3), 0, 1), m * 6 + f * 1.5, 0.30 - .1 * suave(.4, .7, m) + .06 * f


@celda("gratin", 256, 0.6)
def gratin(n):                                                             # queso gratinado: burbujas y manchas doradas
    f = nubes(n, 30, 601, 3); m = nubes(n, 5, 603); d, e, q = granos(n, 8, 605); c = pinta(.6 + .4 * (m - .5) + .25 * (f - .5), (0, "#e9b858"), (.5, "#f8e1a2"), (1, "#fff6dc")); b = suave(.55, .1, d + (f - .5) * .35) * (q > .42); c = mez(c, hx("#c4762a"), b * .62); c = mez(c, hx("#7c3a10"), suave(.28, .05, d + (f - .5) * .3) * (q > .62) * .75); return c, b * 6 + m * 5 + f * 2, 0.36 - .08 * m


@celda("azul", 128, 0.55)
def azul(n): f = nubes(n, 16, 611, 3); v = suave(.60, .72, nubes(n, 6, 613)); c = pinta(.6 + .5 * (f - .5), (0, "#e4d6b0"), (1, "#fdf7e4")); return mez(c, hx("#4d6b78"), v * .8), f * 3 - v * 4, np.full((n, n), 0.48)


@celda("frijol", 128, 0.35)
def frijol(n): d, e, q = granos(n, 8, 621); f = nubes(n, 20, 623, 3); c = pinta(.4 + .4 * (1 - d) + .4 * (q - .5) + .2 * (f - .5), (0, "#170806"), (.4, "#341512"), (.8, "#5a2a22"), (1, "#8a5244")); return c, (1 - d) * 8 + f * 2, 0.32 + .1 * f


@celda("bizcocho", 128, 0.3)
def bizcocho(n): f = nubes(n, 24, 631, 3); d, e, q = granos(n, 18, 633); h = suave(.4, .1, d) * (q > .5); c = np.repeat((.78 + .35 * (f - .5) - .30 * h)[..., None], 3, 2); return np.clip(c, 0, 1), -h * 8 + f * 5, np.full((n, n), 0.82)      # pastel (chocolate, tres leches): se tiñe


@celda("clara", 256, 0.75)
def clara(n):                                                              # huevo estrellado: clara con ampollas y encaje dorado en la orilla (r desde el centro)
    x, y = xy(n); r = np.hypot(x - .5, y - .5) * 2 + (nubes(n, 6, 641) - .5) * .22; f = nubes(n, 26, 643, 3); d, e, q = granos(n, 13, 645); c = pinta(.7 + .35 * (f - .5), (0, "#f0e8d6"), (1, "#fffefa")); o = suave(.74, .98, r); c = mez(c, pinta(f, (0, "#8a4a14"), (.5, "#cf8a36"), (1, "#efc27a")), o * .92); return c, (1 - d) * 4 * suave(.3, .7, r) + f * 2 + o * 4, 0.26 + .22 * o


@celda("alga", 128, 0.3)
def alga(n): f = nubes(n, 30, 651, 3); v = vetas(n, 653, 14, 30); c = pinta(.5 + .5 * (v - .5) + .3 * (f - .5), (0, "#07100a"), (.5, "#152a1a"), (1, "#34543a")); return c, v * 4 + f * 3, np.full((n, n), 0.38)


@celda("trufa", 128, 0.4)
def trufa(n): x, y = xy(n); r = np.hypot(x - .5, y - .5) * 2; w = nubes(n, 6, 661, 3); v = 1 - suave(.0, .09, np.abs(np.sin(w * 26))); c = pinta(nubes(n, 14, 663, 3), (0, "#1c120c"), (1, "#4a3424")); c = mez(c, hx("#cdb090"), v * .75 * suave(.96, .8, r)); return mez(c, hx("#120a06"), suave(.90, .97, r)), v * 2, np.full((n, n), 0.42)


@celda("cacao", 128, 0.25)
def cacao(n): f = nubes(n, 30, 671, 4, .7); c = pinta(f, (0, "#2a120a"), (.5, "#4c2413"), (1, "#7e4a2c")); return c, f * 6, np.full((n, n), 0.9)


# ══ Vajilla ═══════════════════════════════════════════════════════════════════════════════════════════════
@celda("esmalte", 128, 0.05)
def esmalte(n): f = nubes(n, 4, 681, 3); return np.repeat((.965 + .03 * (f - .5))[..., None], 3, 2), f * .4, np.full((n, n), 0.13)                       # porcelana; se tiñe


@celda("gres", 256, 0.05)
def gres(n):                                                               # gres mate de taller: pecas y barniz disparejo; se tiñe
    f = nubes(n, 30, 691, 3); m = nubes(n, 4, 693); p, _ = puntos(n, 200, 695, .6, 1.8); c = np.repeat((.93 + .12 * (m - .5) + .06 * (f - .5))[..., None], 3, 2); return np.clip(mez(c, np.array([.40, .32, .26]), p * .45), 0, 1), f * 1.5 + m * 1.5, 0.42 + .12 * m


@celda("talavera", 256, 0.05)
def talavera(n):                                                           # orilla de talavera: u da la vuelta (se repite), v del pozo al filo
    x, y = xy(n); f = nubes(n, 8, 701, 3); c = np.broadcast_to(hx("#f6f1e2"), (n, n, 3)).copy(); az, am, na, ve = hx("#1d3f94"), hx("#e6a820"), hx("#c4501c"), hx("#3f8a4a"); s = lambda d: 1 - suave(-.006, .006, d)
    for a, b in ((.0, .05), (.90, 1.0)): c = mez(c, az, s(np.maximum(a - y, y - b)))
    c = mez(c, am, s(np.abs(y - .085) - .014)); c = mez(c, az, s(np.abs(y - .85) - .008)); cx, cy = .5, .47; r, t = np.hypot((x - cx), (y - cy)), np.arctan2(y - cy, x - cx); c = mez(c, az, s(r - (.17 + .055 * np.cos(8 * t)))); c = mez(c, hx("#5f86d0"), s(r - (.115 + .035 * np.cos(8 * t)))); c = mez(c, am, s(r - .062)); c = mez(c, na, s(r - .030))
    for sx in (-1, 1):
        for k, (dx, dy, an) in enumerate(((.27, -.10, .5), (.27, .12, -.5), (.40, .0, 0))): u, v = (x - cx) * sx - dx, y - cy - dy; p, q = u * math.cos(an) + v * math.sin(an), -u * math.sin(an) + v * math.cos(an); c = mez(c, ve if k < 2 else na, s(np.hypot(p / .085, q / .034) * .034 - .034)); c = mez(c, az, s(np.abs(np.hypot(p / .085, q / .034) * .034 - .036) - .003))
    return c * (0.96 + .08 * f[..., None]), f * .8, 0.34 + .05 * f


@celda("madera", 256, 0.05)
def madera(n): v = vetas(n, 711, 2, 26, .10); f = vetas(n, 713, 5, 110, .02); c = pinta(.5 + .7 * (v - .5) + .35 * (f - .5), (0, "#6a3f1e"), (.4, "#9b6636"), (.7, "#bd8a52"), (1, "#dbb27c")); return c, f * 2.5 + v * 1.5, 0.48 + .1 * f


@celda("acero", 128, 0.0, 1.0)
def acero(n): v = vetas(n, 721, 2, 90, .0); return np.repeat((.86 + .06 * (v - .5))[..., None], 3, 2), v * .25, 0.27 + .05 * v


@celda("hierro", 128, 0.0, 0.35)
def hierro(n): f = nubes(n, 30, 731, 3); m = nubes(n, 4, 733); return np.repeat((.115 + .05 * (f - .5) + .05 * (m - .5))[..., None], 3, 2), f * 3, 0.46 - .14 * m


@celda("barro", 128, 0.05)
def barro(n): f = nubes(n, 24, 741, 3); m = nubes(n, 4, 743); c = pinta(.5 + .5 * (m - .5) + .4 * (f - .5), (0, "#7a3a1e"), (.5, "#a85a32"), (1, "#c98058")); return c, f * 2.5, 0.40 + .2 * m


@celda("piedra", 128, 0.0)
def piedra(n): f = nubes(n, 30, 751, 3); d, e, q = granos(n, 16, 753); h = suave(.4, .1, d) * (q > .35); c = np.repeat((.30 + .16 * (f - .5) - .17 * h)[..., None], 3, 2) * np.array([1, .97, .94]); return np.clip(c, 0, 1), -h * 10 + f * 4, np.full((n, n), 0.9)


@celda("lino", 128, 0.3)
def lino(n): x, y = xy(n); a, b = .5 + .5 * np.sin(x * 2 * math.pi * 26), .5 + .5 * np.sin(y * 2 * math.pi * 26); f = nubes(n, 20, 761, 3); h = np.maximum(a, b) * .6 + a * b * .4; return np.repeat((.78 + .16 * h + .1 * (f - .5))[..., None], 3, 2), h * 3, np.full((n, n), 0.92)


@celda("papel", 128, 0.4)
def papel(n): f = nubes(n, 20, 771, 3); m = nubes(n, 5, 773); c = pinta(.6 + .4 * (m - .5) + .2 * (f - .5), (0, "#c8a878"), (1, "#ecd9b4")); g, _ = puntos(n, 12, 775, 3, 9); return mez(c, hx("#a87c44"), g * .35), m * 4, 0.75 - .3 * g


# ── Escribir ──────────────────────────────────────────────────────────────────────────────────────────────
def _pintada(nombre, l):
    """Cada celda se guarda ya pintada fuera del repositorio: cambiar una no obliga a repintar las 72."""
    import hashlib, inspect, tempfile
    base = "".join(inspect.getsource(f) for f in (ruido, nubes, granos, vetas, puntos, pinta, mez, suave)); f = pathlib.Path(tempfile.gettempdir()) / "isla_atlas_comida" / (hashlib.sha1((base + inspect.getsource(_PINTA[nombre]) + str(l)).encode()).hexdigest() + ".npz")
    if f.exists(): z = np.load(f); return z["c"], z["h"], z["r"]
    c, h, r = _PINTA[nombre](l); q = [np.asarray(c, np.float32), np.asarray(h, np.float32), np.broadcast_to(r, (l, l)).astype(np.float32)]; f.parent.mkdir(exist_ok=True); np.savez(f, c=q[0], h=q[1], r=q[2]); return q


def arma():
    color = np.full((LADO, LADO, 3), .5); dato = np.zeros((LADO, LADO, 3)); dato[...] = (.5, .5, .6)
    for nombre, (x, y, l, _, _) in CELDAS.items():
        c, h, r = _pintada(nombre, l); h = np.asarray(h, float); gx, gy = np.gradient(h, axis=1) * .5, np.gradient(h, axis=0) * .5; q = 1 / np.sqrt(gx * gx + gy * gy + 1); color[y:y + l, x:x + l] = np.clip(c, 0, 1); dato[y:y + l, x:x + l] = np.stack([.5 - .5 * gx * q, .5 - .5 * gy * q, np.clip(np.broadcast_to(r, (l, l)), .04, 1)], -1)
    return (color * 255 + .5).astype(np.uint8), (dato * 255 + .5).astype(np.uint8)


def tabla():
    k = LADO // PASO; luz, metal = np.zeros((k, k)), np.zeros((k, k))
    for x, y, l, a, m in CELDAS.values(): luz[y // PASO:(y + l) // PASO, x // PASO:(x + l) // PASO] = a; metal[y // PASO:(y + l) // PASO, x // PASO:(x + l) // PASO] = m
    f = lambda M: ", ".join(f"{v:.2f}" for v in M.ravel())
    TABLA.write_text(f"""// RLR · Isla La Encantada — Ricardo López Reyero
// Lo escribe herramientas/platillos/atlas.py: no se edita a mano. Por cada cuadro de {PASO} px del atlas de la comida: cuánto se le mete la luz y si es metal.
export const CUADROS = {k};
export const LUZ = [{f(luz)}];
export const METAL = [{f(metal)}];
// El centro de dos cuadros, para lo que arma la web: el cubierto y el bocado (capa_platillos.js)
export const SITIO = {json.dumps({n: [round((CELDAS[n][0] + CELDAS[n][2] / 2) / LADO, 5), round((CELDAS[n][1] + CELDAS[n][2] / 2) / LADO, 5)] for n in ("acero", "lisa")})};
""")


if __name__ == "__main__":
    from PIL import Image
    a, b = arma(); SAL.mkdir(parents=True, exist_ok=True); Image.fromarray(a).save(SAL / "comida.webp", quality=88, method=4); Image.fromarray(b).save(SAL / "comida_n.webp", quality=90, method=4); tabla()
    print(f"✓ {len(CELDAS)} celdas · color {(SAL / 'comida.webp').stat().st_size >> 10} KB · relieve {(SAL / 'comida_n.webp').stat().st_size >> 10} KB · libre {int(_libre.sum())} cuadros de {PASO}")
    if "--ver" in sys.argv: Image.fromarray(a).resize((1400, 1400), Image.LANCZOS).save(sys.argv[sys.argv.index("--ver") + 1])
