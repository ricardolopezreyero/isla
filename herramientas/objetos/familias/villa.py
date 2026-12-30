# RLR · Isla La Encantada — Ricardo López Reyero
# Familia VILLA: lo que hace que las 80 villas y Villa Horizonte se vean habitadas y servidas (no en venta).
# Este archivo trae el atlas de impresos de la familia (cuadros, portadas, tableros, tarjetas), las ayudas de modelado
# y las secciones «recibidor» y «sala». Las demás secciones viven en villa_cocina.py, villa_libreria.py (libros,
# juegos y arte), villa_recamara.py (vestidor, oficina, cine y música) y villa_exterior.py (terraza, alberca, asador).
# Medidas reales en metros; impresos y nombres INVENTADOS para la isla. La vajilla y las copas se reúsan de «mesa».
import functools
import math

import numpy as np

from lib import PI, Atlas, circulo, color, curva, fuente, mezcla, objeto, rect_redondo, texto_centrado
from familias import villa_forma as F, villa_impresos
from familias.mesa import _llama

_RLR = "Ricardo López Reyero"
ATLAS = Atlas("villa", lado=2048)
IMP = ATLAS.material
ISLA = "Isla La Encantada"


# ── Atlas: cuadros pintados con numpy, portadas, tableros y tarjetas ────────────────────────────────────────
def _ruido(w, h, esc, k=0):
    """Ruido suave (0..1) a partir de una rejilla interpolada: base de brochazos y celajes."""
    r = np.random.default_rng(1812 + k * 97 + w)
    gh, gw = max(2, int(h / esc) + 2), max(2, int(w / esc) + 2)
    g = r.random((gh, gw))
    y, x = np.linspace(0, gh - 1.001, h), np.linspace(0, gw - 1.001, w)
    yi, xi = y.astype(int), x.astype(int)
    fy, fx = (y - yi)[:, None], (x - xi)[None, :]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a, b, c, d = g[yi][:, xi], g[yi][:, xi + 1], g[yi + 1][:, xi], g[yi + 1][:, xi + 1]
    return a * (1 - fy) * (1 - fx) + b * (1 - fy) * fx + c * fy * (1 - fx) + d * fy * fx


def _hexa(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], dtype=float)


def _oleo(f):
    """Celda de cuadro: `f(X, Y, w, h)` devuelve la imagen (h, w, 3) en 0..255 y aquí se le da textura de óleo."""
    def pinta(d, w, h):
        from PIL import Image
        Y, X = np.mgrid[0:h, 0:w]
        im = f(X / w, Y / h, w, h)
        pinc = (_ruido(w, h, 3, 1) - 0.5) * 16 + (_ruido(w * 1, h, 9, 2) - 0.5) * 14
        im = np.clip(im + pinc[..., None], 0, 255).astype(np.uint8)
        d._image.paste(Image.fromarray(im), (0, 0))
    return pinta


def _capas(X, Y, bandas, ondas, k):
    """Bandas horizontales de color con borde ondulado: mares, dunas y celajes."""
    im = np.tile(_hexa(bandas[0][1]), (*X.shape, 1))
    for i, (y0, c) in enumerate(bandas[1:]):
        borde = y0 + ondas * np.sin(X * (5 + i * 1.7) + i * 1.3 + k) + ondas * 0.5 * np.sin(X * (13 + i) + i)
        m = np.clip((Y - borde) * 90, 0, 1)[..., None]
        im = im * (1 - m) + _hexa(c) * m
    return im


def _a_marea(X, Y, w, h):
    return _capas(X, Y, [(0, "#efe6d4"), (0.2, "#d8dcd2"), (0.32, "#9cc6c4"), (0.42, "#4aa3a8"), (0.54, "#1c7886"), (0.68, "#0f4f63"), (0.82, "#d9bf94"), (0.9, "#ecdcbc")], 0.018, 0)


def _a_volcan(X, Y, w, h):
    t = Y[..., None]
    im = _hexa("#f2b48a") * (1 - t) + _hexa("#f6dcae") * t
    sol = np.hypot(X - 0.68, (Y - 0.3) * h / w) < 0.11
    im[sol] = _hexa("#f7efdc")
    cono = np.where(np.abs(X - 0.44) < 0.05, 0.31 + 0.012 * np.sin(X * 90), 0.31 + (np.abs(X - 0.44) - 0.05) * 0.95)
    im[Y > cono] = _hexa("#5b4a5e")
    im[(Y > cono) & (X > 0.44 + (Y - 0.3) * 0.35)] = _hexa("#463a50")
    mar = Y > 0.72
    im[mar] = (_hexa("#2a6d7e") * (1 - (Y[mar] - 0.72)[..., None] * 2) + _hexa("#d99a72") * (Y[mar] - 0.72)[..., None] * 2)
    im[(Y > 0.72) & (np.abs(X - 0.68) < 0.1) & (np.sin(Y * 220) > 0.2)] = _hexa("#f3d9b0")
    return im


def _a_azul(X, Y, w, h):
    im = np.tile(_hexa("#24424e"), (h, w, 1))
    for (y0, y1, c) in ((0.07, 0.46, "#2f7f8a"), (0.5, 0.72, "#d8a45e"), (0.76, 0.94, "#b9512f")):
        b = 1 / (1 + np.exp(-(np.minimum(Y - y0, y1 - Y)) * 90)) * 1 / (1 + np.exp(-(np.minimum(X - 0.08, 0.92 - X)) * 90))
        im = im * (1 - b[..., None]) + (_hexa(c) + (_ruido(w, h, 40, 5)[..., None] - 0.5) * 40) * b[..., None]
    return im


def _a_arcos(X, Y, w, h):
    im = np.tile(_hexa("#ece3d0"), (h, w, 1))
    for cx, cy, r0, cs in ((0.36, 0.98, 0.62, ("#c4643f", "#ece3d0", "#d99a5a", "#ece3d0", "#24424e")), (0.78, 0.42, 0.34, ("#24424e", "#ece3d0", "#6f8a6a", "#ece3d0"))):
        r = np.hypot(X - cx, (Y - cy) * h / w)
        for i, c in enumerate(cs):
            im[(r < r0 * (1 - i * 0.2)) & (Y < cy)] = _hexa(c)
    return im


def _a_lineas(X, Y, w, h):
    im = np.tile(_hexa("#f1ebdd"), (h, w, 1))
    for i in range(16):
        y = 0.1 + i * 0.052 + 0.05 * np.sin(X * 6 + i * 0.35) * np.exp(-((X - 0.5) ** 2) * 9)
        im[np.abs(Y - y) < 0.0045 + 0.003 * (i % 3 == 0)] = _hexa("#22343a" if i % 5 else "#c4643f")
    return im


def _a_ola(X, Y, w, h):
    n = _ruido(w, h, 26, 7) * 0.6 + _ruido(w, h, 8, 8) * 0.3 + _ruido(w, h, 3, 9) * 0.1
    cresta = 0.42 + 0.16 * np.sin(X * 3.4 + 0.6)
    g = np.where(Y < cresta, 214 - Y * 60, 70 + 60 * (Y - cresta))
    esp = np.exp(-np.abs(Y - cresta) * 11) * n * 300
    return np.repeat(np.clip(g + esp + (n - 0.5) * 60, 10, 250)[..., None], 3, axis=2) * np.array([1.0, 0.98, 0.94])


def _a_palmar(X, Y, w, h):
    im = _capas(X, Y, [(0, "#e9d8b8"), (0.5, "#d9c29a"), (0.7, "#7fa79a"), (0.8, "#2c5f5c")], 0.01, 2)
    for cx, alto in ((0.24, 0.62), (0.52, 0.78), (0.78, 0.54)):
        tronco = cx + 0.03 * np.sin((1 - Y) * 3)
        im[(np.abs(X - tronco) < 0.008) & (Y > 1 - alto) & (Y < 0.95)] = _hexa("#4a3527")
        px, py = X - (cx + 0.03 * math.sin(alto * 3)), (Y - (1 - alto)) * h / w
        a, r = np.arctan2(py, px), np.hypot(px, py)
        hoja = (np.abs(np.sin(a * 4.5 + r * 5)) < 0.42 * (1 - r / 0.2)) & (r < 0.19) & (a < 1.2) | (np.abs(np.sin(a * 4.5 + r * 5)) < 0.42 * (1 - r / 0.2)) & (r < 0.19) & (a > 2)
        im[hoja] = _hexa("#2f4a34")
    return im


def _a_peces(X, Y, w, h):
    im = np.tile(_hexa("#1d4a57"), (h, w, 1))
    u, v = (X * 5) % 1 - 0.5, ((Y * 7 + np.floor(X * 5) * 0.5) % 1) - 0.5
    cuerpo = (u + 0.05) ** 2 / 0.09 + v ** 2 / 0.05 < 1
    cola = (u > 0.18) & (u < 0.4) & (np.abs(v) < (u - 0.16) * 0.9)
    tono = np.where(np.floor(X * 5) % 2 == 0, 1.0, 0.0)[..., None]
    im = np.where((cuerpo | cola)[..., None], _hexa("#ecdcbc") * tono + _hexa("#d9774f") * (1 - tono), im)
    im[(u + 0.2) ** 2 + (v + 0.04) ** 2 < 0.0016] = _hexa("#1d4a57")
    return im


CUADROS = {"marea": (320, 400, _a_marea), "volcan": (400, 300, _a_volcan), "azul": (300, 400, _a_azul), "arcos": (320, 400, _a_arcos), "lineas": (300, 400, _a_lineas),
           "ola": (400, 260, _a_ola), "palmar": (400, 300, _a_palmar), "peces": (300, 300, _a_peces)}
for _k, (_w, _h, _f) in CUADROS.items():
    ATLAS.celda("cuadro_" + _k, _w, _h, _oleo(_f))


def _sello(d, x, y, r, c="#b8975a"):
    """El sello de la casa: el volcán dentro de un círculo."""
    d.ellipse([x - r, y - r, x + r, y + r], outline=c, width=max(1, r // 9))
    d.polygon([(x - r * 0.55, y + r * 0.42), (x, y - r * 0.6), (x + r * 0.55, y + r * 0.42)], fill=c)


def _mapa(d, w, h):
    d.rectangle([0, 0, w, h], fill="#e9dcbd")
    for i in range(0, w, 40):
        d.line([i, 0, i, h], fill="#d6c59c"); d.line([0, i, w, i], fill="#d6c59c")
    cx, cy = w * 0.52, h * 0.52
    for k, c in enumerate(("#a9c3b4", "#bfd0b0", "#d8c48e", "#c9a56a", "#b1814c")):
        p = [(cx + (1 - k * 0.17) * w * 0.36 * (1 + 0.13 * math.sin(3 * a + 1) + 0.07 * math.sin(5 * a)) * math.cos(a), cy + (1 - k * 0.17) * h * 0.3 * (1 + 0.1 * math.cos(2 * a + k)) * math.sin(a)) for a in [i * PI / 24 for i in range(48)]]
        d.polygon(p, fill=c, outline="#7a5a34")
    _sello(d, w - 44, 48, 26, "#7a5a34")
    texto_centrado(d, w / 2, h - 48, ISLA, fuente("serif_b", 20), "#4a3420")
    texto_centrado(d, w / 2, h - 24, "carta de navegación", fuente("cursiva", 12), "#6a4a2a")
    d.rectangle([5, 5, w - 6, h - 6], outline="#7a5a34", width=2)


ATLAS.celda("cuadro_mapa", 320, 300, _mapa)


def _portada(titulo, sub, fondo, tinta, motivo=0):
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill=fondo)
        for i in range(6):
            if motivo == 0:
                d.arc([w * 0.1 + i * 9, h * 0.36 + i * 9, w * 0.9 - i * 9, h * 1.1 - i * 9], 180, 360, fill=tinta, width=2)
            elif motivo == 1:
                d.line([w * 0.15, h * 0.42 + i * 12, w * 0.85, h * 0.42 + i * 12 + (i % 2) * 8], fill=tinta, width=3)
            else:
                d.ellipse([w * 0.2 + i * 6, h * 0.42 + i * 8, w * 0.5 + i * 8, h * 0.62 + i * 8], outline=tinta, width=2)
        for i, p in enumerate(titulo.split("|")):
            texto_centrado(d, w / 2, 14 + i * 22, p, fuente("serif_b", 19), tinta)
        texto_centrado(d, w / 2, h - 22, sub, fuente("sans", 9), tinta)
    return pinta


PORTADAS = {"arquitectura": ("Casas|del Trópico", "ISLA LA ENCANTADA", "#e8e2d4", "#24424e", 1), "mar": ("Mar|adentro", "fotografía", "#1d4a57", "#ecdcbc", 0), "cocina": ("La mesa|de la isla", "recetas", "#c4643f", "#f6ead2", 2),
            "jardin": ("Jardín|volcánico", "botánica", "#5d7452", "#f1ebdd", 2), "arte": ("Arcos", "cuaderno de arte", "#d9a45e", "#2a1e18", 0), "viaje": ("Bitácora|de navegación", ISLA, "#2a2a2c", "#d9b77a", 1)}
for _k, _v in PORTADAS.items():
    ATLAS.celda("portada_" + _k, 150, 190, _portada(*_v))


def _hojas_texto(titulo, renglones=14, manuscrito=False, foto=None):
    """Doble página de libro: texto en renglones y, si acaso, una lámina en la página derecha."""
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill="#f7f2e4")
        d.rectangle([w / 2 - 5, 0, w / 2 + 5, h], fill="#e6dcc4")
        d.line([w / 2, 0, w / 2, h], fill="#bba98a", width=2)
        texto_centrado(d, w / 4, 10, titulo, fuente("cursiva" if manuscrito else "serif_b", 13), "#3a3026")
        for i in range(renglones):
            y = 34 + i * (h - 50) / renglones
            for lado in (0, 1):
                if foto and lado:
                    continue
                x0, largo = lado * w / 2 + 14, (w / 2 - 28) * (0.55 + 0.45 * abs(math.sin(i * 2.3 + lado)))
                if manuscrito:
                    d.line([(x0 + q * largo / 18, y + 3 * math.sin(q * 2.1 + i)) for q in range(19)], fill="#2a4a6a", width=1)
                else:
                    d.line([x0, y, x0 + largo, y], fill="#9a8f7c", width=2)
        if foto:
            d.rectangle([w / 2 + 14, 16, w - 14, h - 16], fill=foto[0]); d.ellipse([w * 0.66, h * 0.3, w * 0.86, h * 0.7], fill=foto[1])
    return pinta


ATLAS.celda("visitas", 256, 170, _hojas_texto("Libro de visitas · " + ISLA, 10, True))
ATLAS.celda("paginas", 256, 170, _hojas_texto("Capítulo tres"))
ATLAS.celda("receta", 256, 170, _hojas_texto("Pescado a la talla", 11, False, ("#d9774f", "#f3d9b0")))


def _tarjeta(lineas, fondo="#f6f1e4", tinta="#24424e"):
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill=fondo)
        d.rectangle([5, 5, w - 6, h - 6], outline="#b8975a", width=1)
        _sello(d, w / 2, 28, 14)
        for i, t_ in enumerate(lineas):
            texto_centrado(d, w / 2, 50 + i * 17, t_, fuente("serif_b" if i == 0 else "cursiva", 14 if i == 0 else 11), tinta)
    return pinta


ATLAS.celda("bienvenida", 160, 116, _tarjeta(("Bienvenidos", "su villa los espera", "Isla La Encantada")))
ATLAS.celda("menu_villa", 150, 220, _tarjeta(("Esta noche", "ceviche de corvina", "·", "pulpo al olivo", "·", "mole con pato", "·", "flan de la casa", "Isla La Encantada")))
ATLAS.celda("lugar", 90, 60, _tarjeta(("",)))


def _tablero(d, w, h):
    n = w / 8
    for i in range(8):
        for j in range(8):
            d.rectangle([i * n, j * n, (i + 1) * n, (j + 1) * n], fill="#e6d0a2" if (i + j) % 2 else "#5a3a26")


def _backgammon(d, w, h):
    d.rectangle([0, 0, w, h], fill="#2f5a52")
    a = w / 13
    for i in range(12):
        x = (i + (1 if i > 5 else 0)) * a
        c = ("#e6d0a2", "#c4643f")[i % 2]
        d.polygon([(x + 2, 0), (x + a - 2, 0), (x + a / 2, h * 0.43)], fill=c); d.polygon([(x + 2, h), (x + a - 2, h), (x + a / 2, h * 0.57)], fill=("#c4643f", "#e6d0a2")[i % 2])
    d.rectangle([6 * a, 0, 7 * a, h], fill="#5a3a26")


def _naipe(palo, c):
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill="#fbf8ef"); d.rectangle([1, 1, w - 2, h - 2], outline="#b0a890")
        d.text((5, 3), palo, font=fuente("serif_b", 16), fill=c)
        d.polygon([(w / 2, h * 0.3), (w * 0.72, h * 0.52), (w / 2, h * 0.74), (w * 0.28, h * 0.52)], fill=c)
    return pinta


def _dorso(d, w, h):
    d.rectangle([0, 0, w, h], fill="#24424e"); d.rectangle([4, 4, w - 5, h - 5], outline="#d9b77a", width=2); _sello(d, w / 2, h / 2, 14, "#d9b77a")


ATLAS.celda("tablero", 160, 160, _tablero)
ATLAS.celda("backgammon", 260, 170, _backgammon)
ATLAS.celda("naipe_a", 60, 86, _naipe("A", "#b3201a")); ATLAS.celda("naipe_k", 60, 86, _naipe("K", "#1c1c1e")); ATLAS.celda("naipe_dorso", 60, 86, _dorso)


def _globo(d, w, h):
    d.rectangle([0, 0, w, h], fill="#7fa7a8")
    for cx, cy, rx, ry in ((0.2, 0.35, 0.09, 0.2), (0.28, 0.68, 0.06, 0.2), (0.52, 0.55, 0.07, 0.22), (0.56, 0.3, 0.1, 0.12), (0.75, 0.36, 0.14, 0.18), (0.87, 0.72, 0.06, 0.08)):
        d.polygon([(w * (cx + rx * (1 + 0.25 * math.sin(4 * a)) * math.cos(a)), h * (cy + ry * (1 + 0.2 * math.cos(3 * a)) * math.sin(a))) for a in [i * PI / 9 for i in range(18)]], fill="#d9c08a", outline="#8a6a3a")
    for i in range(1, 12):
        d.line([w * i / 12, 0, w * i / 12, h], fill="#6d9596")
    for i in range(1, 6):
        d.line([0, h * i / 6, w, h * i / 6], fill="#6d9596")


def _cara_reloj(d, w, h):
    d.rectangle([0, 0, w, h], fill="#f4eedd"); d.ellipse([2, 2, w - 3, h - 3], outline="#8a6a3a", width=3)
    for i in range(12):
        a = i * PI / 6
        d.line([w / 2 + w * 0.38 * math.cos(a), h / 2 + h * 0.38 * math.sin(a), w / 2 + w * 0.44 * math.cos(a), h / 2 + h * 0.44 * math.sin(a)], fill="#2a1e18", width=3)
    d.line([w / 2, h / 2, w * 0.68, h * 0.34], fill="#2a1e18", width=4); d.line([w / 2, h / 2, w * 0.4, h * 0.16], fill="#2a1e18", width=2)


def _vinilo(d, w, h):
    d.rectangle([0, 0, w, h], fill="#151517")
    for r in range(18, 60, 3):
        d.ellipse([w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r], outline="#2c2c30")
    d.ellipse([w / 2 - 19, h / 2 - 19, w / 2 + 19, h / 2 + 19], fill="#c4643f"); d.ellipse([w / 2 - 2, h / 2 - 2, w / 2 + 2, h / 2 + 2], fill="#eee")


def _teclado(d, w, h):
    d.rectangle([0, 0, w, h], fill="#d6d6d4")
    for j in range(5):
        for i in range(14):
            d.rounded_rectangle([3 + i * (w - 6) / 14, 3 + j * (h - 6) / 5, 3 + (i + 0.86) * (w - 6) / 14, 3 + (j + 0.82) * (h - 6) / 5], 2, fill="#26282c")


def _pantalla(titulo, c="#1f9aa0"):
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill="#10202a"); d.rectangle([0, 0, w, h * 0.16], fill=c)
        d.text((8, 4), titulo, font=fuente("sans_b", 12), fill="#fff")
        for i in range(6):
            x, y = 8 + (i % 3) * (w - 12) / 3, h * 0.24 + (i // 3) * h * 0.36
            d.rounded_rectangle([x, y, x + (w - 12) / 3 - 8, y + h * 0.3], 6, fill=("#d9b77a", "#2f6f78", "#c8553d", "#39505a", "#6f8a6a", "#b98a5c")[i])
    return pinta


def _partitura(d, w, h):
    d.rectangle([0, 0, w, h], fill="#faf6ea"); d.line([w / 2, 0, w / 2, h], fill="#c9bfa6", width=2)
    texto_centrado(d, w / 4, 6, "Vals de la isla", fuente("cursiva", 12), "#2a2a2a")
    for s in range(6):
        for lado in (0, 1):
            y = 30 + s * (h - 40) / 6
            for k in range(5):
                d.line([lado * w / 2 + 10, y + k * 3.4, (lado + 1) * w / 2 - 10, y + k * 3.4], fill="#555")
            for q in range(9):
                x = lado * w / 2 + 18 + q * (w / 2 - 34) / 9; yy = y + 6 + 5 * math.sin(q * 1.7 + s + lado)
                d.ellipse([x, yy, x + 5, yy + 4], fill="#111"); d.line([x + 5, yy + 1, x + 5, yy - 10], fill="#111")


def _plano(d, w, h):
    d.rectangle([0, 0, w, h], fill="#f3efe2")
    for x0, y0, x1, y1 in ((20, 20, 120, 80), (120, 20, 200, 110), (20, 80, 120, 130), (60, 80, 60, 130), (120, 60, 200, 60)):
        d.rectangle([x0, y0, x1, y1], outline="#24424e", width=2)
    texto_centrado(d, w / 2, h - 18, "Villa Horizonte · planta", fuente("sans", 9), "#24424e")


def _boleto(texto, fondo, tinta):
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill=fondo)
        for i in range(0, w, 16):
            d.rectangle([i, 0, i + 8, h], fill=tinta if fondo != tinta else "#fff") if texto == "PALOMITAS" else None
        d.rectangle([4, h / 2 - 13, w - 5, h / 2 + 13], fill=fondo, outline=tinta)
        texto_centrado(d, w / 2, h / 2 - 7, texto, fuente("sans_b", 11), tinta)
    return pinta


ATLAS.celda("globo", 256, 128, _globo); ATLAS.celda("reloj", 96, 96, _cara_reloj); ATLAS.celda("vinilo", 124, 124, _vinilo); ATLAS.celda("teclado", 170, 64, _teclado)
ATLAS.celda("p_casa", 180, 120, _pantalla("Villa · luces y clima")); ATLAS.celda("p_mayordomo", 180, 120, _pantalla("Mayordomo · servicio", "#8a5a2a")); ATLAS.celda("p_trabajo", 240, 140, _pantalla("Horizonte · agenda del anfitrión", "#24424e"))
ATLAS.celda("partitura", 256, 170, _partitura); ATLAS.celda("plano_villa", 220, 150, _plano)
ATLAS.celda("palomitas", 128, 90, _boleto("PALOMITAS", "#f6ead2", "#b3201a")); ATLAS.celda("et_bloqueador", 80, 70, _boleto("SOL · 50", "#e8a23a", "#24424e")); ATLAS.celda("et_carbon", 110, 90, _boleto("ENCINO", "#d9c59c", "#2a1e18"))
ATLAS.celda("et_puros", 110, 70, _boleto("Casa Encantada", "#5a2a1a", "#d9b77a")); ATLAS.celda("et_jabon", 60, 60, _boleto("JABÓN", "#eef0ea", "#24424e")); ATLAS.celda("et_cerillos", 70, 40, _boleto("CERILLOS", "#c4643f", "#f6ead2"))
ATLAS.celda("foto_1", 90, 110, _oleo(lambda X, Y, w, h: _a_volcan(X, Y, w, h))); ATLAS.celda("foto_2", 90, 110, _oleo(lambda X, Y, w, h: _a_ola(X, Y, w, h)))
def _ficha(d, w, h):
    d.rectangle([0, 0, w, h], fill="#fbfaf6")
    d.text((8, 7), "Marea alta", font=fuente("serif_b", 13), fill="#222222"); d.text((8, 25), "óleo sobre lino", font=fuente("cursiva", 10), fill="#555555"); d.text((8, 40), "Taller de la isla", font=fuente("sans", 9), fill="#777777")


ATLAS.celda("ficha_arte", 90, 60, _ficha)
villa_impresos.agrega(ATLAS)                                                            # los impresos finos: reloj, portadas, páginas, naipes, pantallas y lomos


# ── Ayudas de modelado (el oficio de tornear, tapizar y encuadernar vive en villa_forma.py) ─────────────────
def _cosa(sub):
    """objeto(...) con la subfamilia ya puesta; el id lleva el prefijo «villa_» para no chocar con otras familias: @cosa('id', 'Nombre', 'dónde', tope de triángulos, medidas)."""
    def f(id_, nombre, donde, tris=400, medidas=None, v=2):
        registra = objeto("villa_" + id_, nombre, sub, medidas=medidas, donde=donde, max_tris=tris, v=v)
        def con(g):
            @functools.wraps(g)
            def hace(o): F.sobria(o); g(o); F.acaba(o)
            return registra(hace)
        return con
    return f


def _impresa(o, w, h, celda, z=0.0):
    """Hoja del atlas acostada a la altura z."""
    with o.en(0, 0, z):
        o.lamina(w, h, IMP, uv=ATLAS.uv(celda))


def _de_pie(o, w, h, celda, y=0.0, z=0.0, incl=0.0):
    """Hoja del atlas parada, viendo a +Y (incl = cuánto se recarga hacia atrás, en grados)."""
    with o.en(0, y, z, rx=90 - incl, rz=180):
        with o.en(0, h / 2, 0):
            o.lamina(w, h, IMP, uv=ATLAS.uv(celda))


def _libro(o, w, l, g, c, hojas="#ece2cb", celda=None, mat="papel", liston=None, k=0):
    """Libro cerrado acostado, el lomo en −X; `celda` = portada del atlas."""
    F.libro(o, w, l, g, c, hojas, (IMP, ATLAS.uv(celda)) if celda else None, mat, liston, k)


def _abierto(o, w, l, g, celda, pasta="#5a3a26"):
    F.abierto(o, w, l, g, (IMP, ATLAS.uv(celda)), pasta, "cuero")


_hoja, _maceta, _flor = F.hoja, F.maceta, F.flor


def _cuerpo(o, perfil, mat, seg, c=None, suave=50, n=1, **k):
    """Pieza torneada: los puntos del perfil son los de siempre; de cerca, entre punto y punto corre una curva lisa."""
    F.torno(o, perfil, mat, seg, c, n, suave=suave, **k)


# ── Recibidor ───────────────────────────────────────────────────────────────────────────────────────────────
rec = _cosa("recibidor")


@rec("libro_visitas", "Libro de visitas abierto con pluma", "sobre la mesa redonda del recibidor", 260, (0.44, 0.3, 0.03))
def libro_visitas(o):
    _abierto(o, 0.44, 0.3, 0.022, "hojas_visitas", "#24424e")
    with o.en(0.125, -0.05, 0.0245, rz=35, rx=-1):                                     # pluma fuente: cuerpo, anillo, clip y plumilla
        F.hilo(o, [(0, -0.07, 0.0045), (0, -0.066, 0.0045), (0, 0.01, 0.0045), (0, 0.048, 0.0045), (0, 0.055, 0.0045)], [0.0032, 0.0047, 0.0054, 0.0042, 0.0034], "brillo", 6, "negro", 1)
        with o.en(0, 0.052, 0.0045, rx=-90): F.torno(o, [(0.0033, 0), (0.0028, 0.006), (0.0004, 0.019)], "laton", 6)
        if o.fino:
            for y in (-0.012, -0.009, 0.0475):
                with o.en(0, y, 0.0045, rx=-90): o.cilindro(0.0057 if y < 0 else 0.0044, 0.0014, "laton", 9, fondo=True)
            o.tubo([(0, -0.012, 0.0102), (0, -0.045, 0.0106), (0, -0.05, 0.0098)], [0.0012, 0.0009, 0.0013], "laton", 4)
    if o.fino: F.hilo(o, [(0.0, 0.142, 0.007), (0.004, 0.156, 0.004), (0.012, 0.17, 0.0012), (0.009, 0.185, 0.001)], 0.0016, "cuero", 4, "#b5643c")    # el listón que marca la página


@rec("charola_bienvenida", "Charola de madera con asas de latón", "consola del recibidor, con bebidas y toallas frías", 300, (0.56, 0.36, 0.06))
def charola_bienvenida(o):
    F.apila(o, [(0.488, 0.348, 0.034, 0), (0.5, 0.36, 0.04, 0.005), (0.5, 0.36, 0.04, 0.030), (0.494, 0.354, 0.037, 0.034), (0.486, 0.346, 0.033, 0.034), (0.480, 0.340, 0.030, 0.030), (0.478, 0.338, 0.029, 0.012)], "madera_obj", "nogal", 3)
    for s in (-1, 1):
        F.hilo(o, [(s * 0.246, -0.062, 0.022), (s * 0.262, -0.060, 0.028), (s * 0.272, -0.046, 0.05), (s * 0.274, 0, 0.056), (s * 0.272, 0.046, 0.05), (s * 0.262, 0.060, 0.028), (s * 0.246, 0.062, 0.022)], 0.0052, "laton", 5, n=1)
        for y in (-0.062, 0.062):
            with o.en(s * 0.2495, y, 0.022, ry=90 * s): o.cilindro(0.011, 0.0025, "laton", 8, bisel=0.0008)


@rec("toallas_frias", "Toallas frías enrolladas con flor", "en la charola de bienvenida, para refrescarse al llegar", 700, (0.3, 0.14, 0.073))
def toallas_frias(o):
    F.apila(o, [(0.284, 0.124, 0.016, 0), (0.3, 0.14, 0.022, 0.004), (0.3, 0.14, 0.022, 0.0095), (0.296, 0.136, 0.02, 0.0105), (0.288, 0.128, 0.017, 0.0085)], "piedra_obj", "#55585a", 3)
    for i, (x, g) in enumerate(((-0.088, 88), (0.0, 91.5), (0.0875, 89))):
        with o.en(x, 0.002 * (i - 1), 0.0085, rz=g):
            F.rollo(o, 0.0245, 0.112, "rizo", ("#f4f1ea", "#dbe3dd", "#f4f1ea")[i], 1.7, 9, i)
    with o.en(0.004, -0.006, 0.055, rx=6, ry=-8):
        _flor(o, 0.034, "#f3c9b4", "#e2a02c", 5, 0.62, "#fbf1e4")                         # flor de mayo


@rec("cuenco_llaves", "Cuenco de piedra con las llaves de la villa", "mesa del recibidor", 420, (0.24, 0.24, 0.06))
def cuenco_llaves(o):
    F.torno(o, [(0.052, 0), (0.06, 0.002), (0.098, 0.024), (0.118, 0.054), (0.119, 0.058), (0.116, 0.060), (0.111, 0.057), (0.09, 0.030), (0.045, 0.013), (0, 0.011)], "piedra_obj", 18, "#77746d")
    with o.en(0.02, -0.012, 0.0165, rz=30, rx=3, ry=-3):
        with o.en(0, -0.022, 0): F.bloque(o, 0.036, 0.072, 0.007, 0.0165, "madera_obj", "teca", 0.0015)        # llavero de teca
        with o.en(0, 0.022, 0.004): F.aro(o, 0.013, 0.0012, "laton", 9, 4)
        for g, k in ((24, 0), (-38, 1)):
            with o.en(0, 0.033, 0.0035 + k * 0.0024, rz=g):                             # dos llaves de cabeza redonda, con su paletón
                F.aro(o, 0.0085, 0.0021, "laton" if k else "acero_pulido", 9, 4)
                with o.en(0, 0.029, -0.0014): o.caja(0.0046, 0.04, 0.0028, "laton" if k else "acero_pulido")
                for q, y in enumerate((0.038, 0.0445) if not o.fino else (0.036, 0.040, 0.0435, 0.047)):
                    with o.en(0.0036 + 0.0006 * (q % 2), y, -0.0012): o.caja(0.0045 + 0.0015 * (q % 2), 0.0026, 0.0024, "laton" if k else "acero_pulido")
        if o.fino:
            with o.en(0, -0.022, 0.0072): F.aro(o, 0.009, 0.0004, "laton", 10, 3)


@rec("paraguero", "Paragüero de latón con tres paraguas", "junto a la puerta principal", 760)
def paraguero(o):
    _cuerpo(o, [(0.108, 0), (0.114, 0.004), (0.115, 0.02), (0.112, 0.2), (0.119, 0.5), (0.1225, 0.508), (0.1195, 0.514), (0.115, 0.508), (0.108, 0.2), (0.108, 0.03), (0, 0.03)], "laton", 18)
    for i, c in enumerate(("#2b3f47", "#bfae90", "#1c1c1e")):                          # se recargan en el labio, cruzados, sin tocarse
        a0 = i * 2 * PI / 3 + 0.4; p, q = (0.066 * math.cos(a0), 0.066 * math.sin(a0)), (0.074 * math.cos(a0 + 1.45), 0.074 * math.sin(a0 + 1.45)); dx, dy = q[0] - p[0], q[1] - p[1]
        with o.en(*p, 0.032, rz=math.degrees(math.atan2(dy, dx)) - 90, rx=-math.degrees(math.atan2(math.hypot(dx, dy), 0.48))), o.en(rz=(200, 95, 330)[i]):
            def plegado(u, v, k=i):                                                     # la tela enrollada en su varilla: nervaduras que giran al subir
                a = 2 * PI * u; q = v
                r = 0.005 + 0.022 * math.sin(PI * min(1, 0.08 + q * 0.86)) ** 0.7 * (1 + 0.13 * math.cos(8 * a + 5 * q + k)) if o.fino else 0.005 + 0.022 * math.sin(PI * min(1, 0.08 + q * 0.86)) ** 0.7
                return (r * math.cos(a), r * math.sin(a), 0.05 + 0.6 * q)
            F.tela(o, plegado, np.linspace(0, 1, 33 if o.fino else 8), np.linspace(0, 1, 13 if o.fino else 5), "textil", lambda u, v, c=c: mezcla(c, "#000000", 0.0 if not o.fino else 0.14 * (0.5 - 0.5 * math.cos(16 * PI * u + 5 * v))))
            o.cilindro(0.003, 0.06, "acero_pulido", 5)
            with o.en(0, 0, 0.44): F.aro(o, 0.0265, 0.0022, "textil", 8, 3, mezcla(c, "#ffffff", 0.12))
            if o.fino:
                with o.en(0, 0.0275, 0.44, rx=-90): F.torno(o, [(0.0046, 0), (0.0042, 0.0016), (0, 0.0021)], "acero_pulido", 8)
            F.hilo(o, [(0, 0, 0.64), (0, 0, 0.78), (0, 0.008, 0.812), (0, 0.033, 0.83), (0, 0.06, 0.815), (0, 0.067, 0.785)], [0.007, 0.0085, 0.009, 0.009, 0.009, 0.0085], "madera_obj", 6, "nogal", 1)
            with o.en(0, 0, 0.655): o.cilindro(0.0105, 0.022, "laton", 8, bisel=0.001)
            if o.fino:                                                                  # las puntas de las varillas asoman bajo el puño
                for k in range(8):
                    a = k * PI / 4 + 0.3; o.tubo([(0.0135 * math.cos(a), 0.0135 * math.sin(a), 0.628), (0.0125 * math.cos(a), 0.0125 * math.sin(a), 0.652)], 0.0012, "acero_pulido", 4)


@rec("perchero_pie", "Perchero de pie de nogal", "junto a la entrada", 460, (0.437, 0.48, 1.75))
def perchero_pie(o):
    _cuerpo(o, [(0.194, 0), (0.2, 0.004), (0.2, 0.020), (0.192, 0.026), (0.06, 0.034), (0.024, 0.05), (0.018, 0.10), (0.0155, 0.9), (0.0165, 1.60), (0.024, 1.68), (0.0225, 1.73), (0.012, 1.747), (0, 1.75)], "madera_obj", 10, "nogal")
    for i in range(6):
        with o.en(0, 0, 1.44 + 0.13 * (i % 2), rz=i * 60):
            F.hilo(o, [(0, 0.01, 0), (0, 0.09, 0.034), (0, 0.18, 0.046), (0, 0.232, 0.058 + 0.01 * (i % 2)), (0, 0.241, 0.088)], [0.0105, 0.009, 0.008, 0.0085, 0.0105], "madera_obj", 5, "nogal", 1)
    if o.fino:
        for z in (0.055, 1.40, 1.62):
            with o.en(0, 0, z): F.aro(o, 0.0172 if z > 1 else 0.0225, 0.0016, "madera_obj", 12, 4, "#3a2618")
        for i in range(6):                                                              # cada gancho remata en una bola torneada
            with o.en(0, 0, 1.44 + 0.13 * (i % 2), rz=i * 60), o.en(0, 0.2415, 0.0935): F.torno(o, [(0.0072, -0.006), (0.0128, 0.001), (0.0140, 0.008), (0.0110, 0.0165), (0.0050, 0.0205), (0, 0.0212)], "madera_obj", 12, "nogal", 2, suave=180)


def _sombrero(o, ala, copa, alto, c, cinta, onda=0.0, pellizco=0.0):
    """Sombrero tejido: ala que ondea con su propio peso y la copa pellizcada al frente."""
    oscuro = mezcla(c, "#7a5a30", 0.28)
    def f(u, v):
        a = 2 * PI * u
        if v < 0.5:                                                                     # el ala, de la orilla hacia adentro
            q = 1 - v * 2; r = copa * 1.02 + (ala - copa * 1.02) * q
            return (r * math.cos(a), 0.94 * r * math.sin(a), 0.004 + onda * q * q * (0.75 + 0.75 * math.sin(2 * a + 0.6) + 0.18 * math.sin(5 * a)) + 0.006 * (1 - q))
        q = (v - 0.5) * 2; t = min(1.0, q / 0.62); r, z = copa * (1.02 - 0.13 * t ** 1.6), 0.010 + alto * 0.92 * t
        if q > 0.62:
            s = (q - 0.62) / 0.38; r = copa * 0.89 * math.cos(s * PI / 2) ** 0.8; z = 0.010 + alto * (0.92 + 0.08 * math.sin(s * PI) - 0.10 * s)
        x, y = r * math.cos(a), 0.94 * r * math.sin(a)
        y *= 1 - pellizco * 0.55 * max(0.0, x / copa) * t ** 3; z -= pellizco * alto * 0.62 * math.exp(-(y / (copa * 0.30)) ** 2) * t ** 3 * (0.75 + 0.25 * x / copa) * (1 if q > 0.62 else t ** 6)
        return (x, y, z)
    vs = [0, 0.25, 0.5, 0.74, 0.81, 0.90, 1] if not o.fino else [0, 0.012, 0.03] + list(np.linspace(0.06, 1, 40))
    F.tela(o, f, np.linspace(0, 1, 57 if o.fino else 16), vs, "mimbre", lambda u, v: oscuro if v < 0.02 else c)
    F.tela(o, lambda u, v: (lambda p: (p[0] * 1.022, p[1] * 1.022, p[2]))(f(u, 0.507 + 0.10 * v)), np.linspace(0, 1, 49 if o.fino else 15), (0, 1), "textil", cinta)
    if o.fino:                                                                          # el moño de la cinta, a un lado
        with o.en(copa * 1.035, 0, 0.012 + alto * 0.17, rz=-90, rx=90):
            o.caja(0.012, 0.024, 0.005, "textil", cinta)
            for s in (-1, 1):
                F.tela(o, lambda u, v, s=s: (s * 0.03 * u, (v - 0.5) * (0.014 + 0.016 * u), 0.003 + 0.005 * math.sin(PI * u)), np.linspace(0, 1, 5), (0, 0.5, 1), "textil", cinta, voltea=s < 0)


@rec("sombrero_palma", "Sombrero de palma fina con cinta", "perchero, consola y asoleadero", 460, (0.35, 0.33, 0.13))
def sombrero_palma(o):
    _sombrero(o, 0.175, 0.088, 0.12, "#e6d7b6", "negro", 0.012, 0.35)


@rec("sombrero_playa", "Sombrero de playa de ala ancha", "perchero y asoleadero", 460, (0.48, 0.45, 0.12))
def sombrero_playa(o):
    _sombrero(o, 0.24, 0.09, 0.11, "#d6be90", "#8f5a44", 0.02, 0.12)


@rec("caracola", "Caracola rosada", "mesa del recibidor, repisas y baño", 420, None)
def caracola(o):
    """Caracol de verdad: un tubo que gira en espiral, crece al bajar y abre su labio rosado. Está acostado, con la punta hacia +Y."""
    vueltas, nu, nv = 4.2, (34 if o.fino else 7), (124 if o.fino else 27)
    def eje(v):
        a = 2 * PI * vueltas * v; k = math.exp(1.9 * (v - 1)); return a, k
    def f(u, v):
        a, k = eje(v); R, r = 0.034 * k, 0.040 * k; b = 2 * PI * u
        esp = 1 + (0.26 if o.fino else 0.2) * max(0.0, math.cos(b - 0.9)) ** 5 * (0.5 + 0.5 * math.cos(a * 4.0)) * min(1, k * 1.4)      # las puntas del hombro
        labio = 1 + 0.75 * max(0.0, (v - 0.93) / 0.07) ** 1.5 * max(0.0, math.cos(b)) if v > 0.93 else 1.0
        esp *= 1 + (0.016 * math.sin(b * 13) + 0.007 * math.sin(a * 24)) * min(1, k * 2) * (v < 0.985) if o.fino else 1
        rr = R + r * math.cos(b) * esp * labio * 0.86; h = 0.095 - 0.155 * k ** 0.9 + r * 1.25 * math.sin(b) * (1 + 0.5 * max(0.0, -math.sin(b)) * k)
        return (rr * math.cos(a) * 1.02, h, 0.058 + rr * math.sin(a) * 0.86)
    F.tela(o, f, np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1) ** 0.8, "satinado", lambda u, v: mezcla(mezcla("#efe0c8", "#d8a88a", (0.5 + 0.5 * math.sin(v * 95 + 3 * math.sin(u * 6.3))) * (0.62 + 0.38 * math.sin(u * 2 * PI * 13) if o.fino else 1)), "#eaa493", max(0.0, (v - 0.955) / 0.045)))
    if o.fino: F.hilo(o, [(0, 0.070, 0.058), (0, 0.030, 0.058), (0.001, -0.012, 0.058), (0.005, -0.036, 0.057), (0.006, -0.050, 0.056), (0.006, -0.056, 0.056)], [0.0012, 0.0040, 0.0110, 0.0190, 0.0150, 0.0010], "satinado", 16, "#e6c4ac", 1)      # la columela: cierra el ombligo
    F.tela(o, lambda u, v: tuple(f(u, 1.0)[i] * (1 - 0.72 * v) + (0.013, -0.045, 0.05)[i] * 0.72 * v for i in range(3)), np.linspace(0, 1, nu + 1), np.linspace(0, 1, 3), "satinado", lambda u, v: mezcla("#f0b09c", "#b85f54", v))


@rec("tarjeta_bienvenida", "Tarjeta de bienvenida en su atril", "recibidor, bar y burós", 110, (0.13, 0.05, 0.1))
def tarjeta_bienvenida(o):
    F.bloque(o, 0.13, 0.05, 0.013, 0.006, "madera_obj", "nogal", 0.002, 2)
    with o.en(0, 0.0055, 0.0125, rx=12): o.caja(0.122, 0.0009, 0.0885, "papel", "#efe8d8")
    with o.en(0, 0.0055, 0.0125, rx=12): _de_pie(o, 0.12, 0.087, "tarjeta_bienvenida", 0.0007, 0.0008)


@rec("arreglo_tropical", "Arreglo alto de heliconias y hoja de plátano", "mesa redonda del recibidor", 1300)
def arreglo_tropical(o):
    _cuerpo(o, [(0.066, 0), (0.074, 0.003), (0.098, 0.05), (0.115, 0.15), (0.102, 0.24), (0.078, 0.30), (0.080, 0.325), (0.084, 0.332), (0.080, 0.335), (0.074, 0.328), (0.068, 0.28)], "loza", 18, "#ddd5c4")
    for i in range(7):
        with o.en(0, 0, 0.28, rz=i * 51 + 10):
            _hoja(o, 0.62 - 0.05 * (i % 3), 0.17, 70 + 12 * (i % 2), ("#35653a", "#4c8142", "#2b5a33")[i % 3], tallo=0.14, a0=74 - 6 * (i % 3), n=5, onda=0.05)
    for i in range(6):
        with o.en(0, 0, 0.28, rz=i * 60 + 35, rx=-(7 + 5 * (i % 3))):
            L = 0.62 + 0.09 * (i % 3); c = ("#c9402a", "#d9773a")[i % 2]
            F.hilo(o, [(0, 0, 0), (0, 0.004, L * 0.6), (0.003, 0, L - 0.2), (-0.004, 0, L - 0.1), (0, 0, L + 0.02)], [0.006, 0.0055, 0.005, 0.004, 0.002], "mate", 4 if not o.fino else 6, "#5f7f3a", 1, tapas=False)
            for k in range(6):                                                          # brácteas de heliconia: barquitas que se achican hacia la punta
                s = 1 if k % 2 else -1; g = 1 - 0.12 * k
                with o.en(0, 0, L - 0.2 + k * 0.042, rz=90 * s, rx=38):
                    F.tela(o, lambda u, v, g=g: ((2 * u - 1) * 0.017 * g * math.sin(PI * min(1, 0.12 + 0.88 * v)) ** 0.7, 0.115 * g * v, 0.02 * g * v * v + 0.02 * g * (2 * u - 1) ** 2 * (1 - 0.7 * v)),
                           np.linspace(0, 1, 7 if o.fino else 3), np.linspace(0, 1, 9 if o.fino else 4), "satinado", lambda u, v, c=c: mezcla(mezcla(c, "#e8c060", 0.55 * abs(2 * u - 1) ** 3), "#7a9a3a", max(0, v - 0.75) * 1.8))


@rec("arreglo_ramas", "Arreglo de ramas secas y pampas", "mesa del recibidor y rincones altos", 1180)
def arreglo_ramas(o):
    _cuerpo(o, [(0.076, 0), (0.084, 0.003), (0.118, 0.045), (0.131, 0.11), (0.104, 0.18), (0.056, 0.235), (0.045, 0.27), (0.049, 0.30), (0.056, 0.311), (0.052, 0.314), (0.043, 0.302), (0.038, 0.27)], "loza", 18, "#3f3c39")
    for i in range(9):
        L = 0.55 + 0.1 * (i % 4); c = ("#e2d3b4", "#d3bf98", "#eadfc8")[i % 3]
        with o.en(0, 0, 0.27, rz=i * 40, rx=-(8 + 4 * (i % 4))):
            cam = [(0, 0, 0), (0, -0.015, L * 0.45), (0, -0.045, L * 0.8), (0, -0.10, L * 1.02), (0, -0.17, L * 1.10)]
            F.hilo(o, cam, [0.0024, 0.002, 0.0017, 0.0012, 0.0006], "mate", 3, "#b39a6a", 1, tapas=False)
            esp = curva(cam, 6)[13:]; m = 30 if o.fino else 7                           # el plumero: mechones que caen hacia un lado
            for k in range(m):
                q = k / (m - 1); p = esp[min(len(esp) - 1, int(q * (len(esp) - 1)))]; g = (0.10 if o.fino else 0.13) * (0.55 + 0.45 * math.sin(PI * (0.15 + 0.8 * q))); w = 0.007 if o.fino else 0.019
                with o.en(p[0], p[1], p[2], rz=(k * 137.5) % 200 - 100 + 180, rx=-50 + 30 * F.azar(k, i)):
                    F.tela(o, lambda u, v, g=g, w=w: ((2 * u - 1) * w * math.sin(PI * (0.15 + 0.85 * v)), g * v, 0.035 * g / 0.1 * v * (1 - 1.4 * v)), (0, 0.5, 1), np.linspace(0, 1, 5 if o.fino else 4), "mate", lambda u, v, c=c: mezcla("#b99f70", c, 0.35 + 0.65 * v))


@rec("arreglo_orquideas", "Orquídea phalaenopsis blanca en maceta", "mesas, consolas y baño", 1100)
def arreglo_orquideas(o):
    _cuerpo(o, [(0.056, 0), (0.062, 0.003), (0.074, 0.03), (0.080, 0.09), (0.0785, 0.128), (0.0755, 0.131), (0.0725, 0.128), (0.070, 0.112)], "loza", 16, "#e4dfd2")
    _cuerpo(o, [(0.071, 0.113), (0.03, 0.119), (0, 0.120)], "mate", 12, "#6b5a3a")
    for i in range(5):
        with o.en(0, 0, 0.11, rz=i * 72):
            _hoja(o, 0.17, 0.062, 95, ("#3f6b3a", "#4a7a40")[i % 2], a0=48, n=4, canal=0.35)
    for s in (-1, 1):
        cam = curva([(0, 0, 0.11), (0.02 * s, 0, 0.34), (0.07 * s, 0.01, 0.52), (0.19 * s, 0.02, 0.56), (0.27 * s, 0.03, 0.48)], 9 if o.fino else 3)
        o.tubo(cam, 0.0026, "mate", 6 if o.fino else 3, "#5f7a3f", tapas=False)
        if o.fino: o.tubo([(0.004 * s, 0.003, 0.11), (0.02 * s, 0.004, 0.36)], 0.0018, "mate", 4, "#c9a878")   # la varita que la sostiene
        for k in range(5):
            p = cam[-1 - k * (3 if o.fino else 1)]; g = 1 - 0.10 * (k == 0) - 0.04 * (k % 2)
            with o.en(p[0], p[1] + 0.012, p[2] - 0.015, rx=-70 + 8 * (k % 2), rz=12 * (k - 2)):
                for q in range(5):                                                      # dos pétalos anchos y tres sépalos
                    ancho = q in (1, 4)
                    with o.en(0, 0, 0.0008 * ancho, rz=72 * q): F.petalo(o, 0.037 * g, (0.043 if ancho else 0.024) * g, "#f3ead9", "#fdfbf6", 0.2, 0.12)
                with o.en(0, 0, 0.002, rz=180): F.petalo(o, 0.016, 0.013, "#e0a63a", "#b8406c", 0.9, 0.5)
                o.esfera(0.0035, "mate", 5, 3, "#f6e6c8", z=0.004)
        if o.fino:
            for k in range(3):                                                          # botones por abrir, en la punta
                p = cam[-1]; q = 0.012 + k * 0.013
                with o.en(p[0] + s * q * 0.8, p[1] + 0.003 * k, p[2] - q * 1.2): o.esfera(0.0075 - 0.0016 * k, "mate", 7, 5, "#c9d0a0", sy=0.85, z=0)


@rec("campanilla", "Campanilla de latón para el mayordomo", "recibidor, burós y mesas", 260, (0.07, 0.07, 0.14))
def campanilla(o):
    _cuerpo(o, [(0.030, 0.003), (0.0345, 0), (0.035, 0.0025), (0.029, 0.012), (0.0235, 0.026), (0.021, 0.040), (0.016, 0.050), (0.006, 0.055), (0.005, 0.058)], "laton", 16)
    _cuerpo(o, [(0.0045, 0.055), (0.008, 0.060), (0.0065, 0.068), (0.0092, 0.088), (0.0072, 0.108), (0.0060, 0.116), (0.0098, 0.128), (0.0070, 0.138), (0, 0.14)] if not o.fino else [(0.0048, 0.055), (0.0078, 0.0575), (0.0084, 0.0605), (0.0074, 0.0640), (0.0064, 0.0690), (0.0070, 0.0760), (0.0084, 0.0840), (0.0092, 0.0920), (0.0088, 0.1000), (0.0076, 0.1080), (0.0064, 0.1140), (0.0066, 0.1185), (0.0084, 0.1235), (0.0099, 0.1285), (0.0096, 0.1335), (0.0074, 0.1378), (0.0036, 0.1397), (0, 0.14)], "madera_obj", 13 if o.fino else 9, "ebano", 180)
    if o.fino:
        for z, r in ((0.0085, 0.0312), (0.0105, 0.0300)):
            with o.en(0, 0, z): F.aro(o, r, 0.0006, "laton", 18, 4)
        with o.en(0, 0, 0.0635): F.aro(o, 0.0074, 0.001, "laton", 10, 4)
        o.esfera(0.006, "laton", 8, 6, z=0.007)


@rec("tapete_entrada", "Tapete de fibra de la entrada", "por fuera de la puerta principal", 260, (1.2, 0.7, 0.018))
def tapete_entrada(o):
    def f(u, v):
        x, y = (u - 0.5) * 1.2, (v - 0.5) * 0.7; b = min(0.6 - abs(x), 0.35 - abs(y))
        return (x, y, 0.0165 * min(1.0, b / 0.006) + 0.0012 * math.sin(x * 9 + y * 4) * min(1.0, b / 0.05))
    a, b, c, d = 0.055 / 1.2, 0.07 / 1.2, 0.055 / 0.7, 0.07 / 0.7
    us = [0, 0.005] + F.franjas(4, (a, b, 1 - b, 1 - a), 0.03, 0.97) + [0.995, 1]; vs = [0, 0.0086] + F.franjas(2, (c, d, 1 - d, 1 - c), 0.03, 0.97) + [0.9914, 1]
    def raya(u, v):
        fu, fv = min(u, 1 - u), min(v, 1 - v); dentro = fu >= a and fv >= c
        return "#5c4a34" if dentro and (fu <= b or fv <= d) else "#a88d60"
    F.tela(o, f, us, vs, "mimbre", raya, suave=60)
    if o.fino:
        P = [(-0.597, -0.347, 0.009), (0.597, -0.347, 0.009), (0.597, 0.347, 0.009), (-0.597, 0.347, 0.009)]
        F.puntadas(o, P + P[:1], "mimbre", "#5c4a34", 0.012, 0.02, 0.006, 0.004)


@rec("maletas_viaje", "Juego de dos maletas de cuero", "recibidor el día de la llegada; vestidor", 760)
def maletas_viaje(o):
    for x, y, w, h, c, rz in ((0, 0, 0.56, 0.4, "#7d5030", 0), (0.09, 0.23, 0.44, 0.3, "#8f6038", -7)):
        with o.en(x, y, 0, rz=rz):
            with o.en(0, 0.09, 0.004, rx=90):                                           # acostada en la base: la cara grande ve a +Y y a −Y
                with o.en(0, (h - 0.004) / 2, 0): F.apila(o, [(w - 0.03, h - 0.034, 0.03, 0), (w - 0.008, h - 0.012, 0.04, 0.005), (w, h - 0.004, 0.045, 0.02), (w, h - 0.004, 0.045, 0.16), (w - 0.008, h - 0.012, 0.04, 0.175), (w - 0.03, h - 0.034, 0.03, 0.18)], "cuero", c, 2, fondo=True)
                for z in (0.0885, 0.0915) if o.fino else ():                             # el cierre a media maleta
                    o.tubo([(x, (h - 0.004) / 2 + y, z) for x, y in rect_redondo(w + 0.0005, h - 0.0035, 0.045, 9)], 0.0013, "laton" if z < 0.09 else "cuero", 4, None if z < 0.09 else "#3a2a1c", cerrado=True)
            for s in (-0.3, 0.3):                                                       # cinchos con su hebilla
                L, T = h / 2, 0.0935
                P = [(s * w, sy * (T - e), L + sz * (L - e2)) for sy, sz, e, e2 in ((1, -1, 0.028, -0.0015), (1, -1, -0.0015, 0.028), (1, 1, -0.0015, 0.028), (1, 1, 0.028, -0.0015), (-1, 1, 0.028, -0.0015), (-1, 1, -0.0015, 0.028), (-1, -1, -0.0015, 0.028), (-1, -1, 0.028, -0.0015))]
                for q in range(8):
                    a_, b_ = P[q], P[(q + 1) % 8]; e = 0.013
                    o.malla([(a_[0] - e, a_[1], a_[2]), (a_[0] + e, a_[1], a_[2]), (b_[0] + e, b_[1], b_[2]), (b_[0] - e, b_[1], b_[2])], [(0, 1, 2), (0, 2, 3)], "cuero", "#4a2f1e", 0)
                with o.en(s * w, 0.0955, h * 0.62, rx=90):
                    F.hilo(o, [(-0.017, -0.012, 0), (0.017, -0.012, 0), (0.017, 0.012, 0), (-0.017, 0.012, 0)], 0.0018, "laton", 4, None, 1, cerrado=True)
                if o.fino:
                    for e in (-0.0105, 0.0105): F.puntadas(o, [(s * w + e, 0.0952, 0.04), (s * w + e, 0.0952, h - 0.04)], "cuero", "#d9c39a", 0.005, 0.008, 0.001, arriba=(0, 1, 0))
            for s in (-1, 1):
                with o.en(s * 0.062, 0, h - 0.004): F.bloque(o, 0.022, 0.03, 0.006, 0.004, "laton", None, 0.0015, 1)
            F.hilo(o, [(-0.062, 0, h), (-0.060, 0, h + 0.022), (-0.045, 0, h + 0.034), (0.045, 0, h + 0.034), (0.060, 0, h + 0.022), (0.062, 0, h)], [0.005, 0.0065, 0.0095, 0.0095, 0.0065, 0.005], "cuero", 6, "#4a2f1e", 1)
            for sx in (-1, 1):                                                          # cantoneras cosidas
                for sz in (0, 1):
                    with o.en(sx * (w / 2 - 0.026), 0, 0.026 + sz * (h - 0.052)):
                        for sy in (-1, 1) if o.fino else (1,):
                            with o.en(0, sy * 0.0895, 0, rx=-90 * sy): o.cilindro(0.021, 0.0025, "cuero", 7 if o.fino else 5, "#5a3822", bisel=0.001)
            if o.fino:
                with o.en(0.04, 0.01, h + 0.02, rx=80, rz=20): F.bloque(o, 0.032, 0.055, 0.003, 0.004, "cuero", "#c9a070", 0.0008)   # la etiqueta con el nombre
            else:
                with o.en(0.04, 0.01, h + 0.02, rx=80, rz=20): o.caja(0.032, 0.055, 0.003, "cuero", "#c9a070")


# ── Sala ────────────────────────────────────────────────────────────────────────────────────────────────────
sala = _cosa("sala")

#  id, nombre, ancho, alto, grueso, color, vivo, tela, bordado (color, renglones), flecos
COJINES = [
    ("cojin_lino_arena", "Cojín de lino arena con vivo", 0.5, 0.5, 0.18, "#cdbb9e", "#8f7350", "textil", None, None),
    ("cojin_turquesa", "Cojín turquesa con vivo crudo", 0.45, 0.45, 0.165, "#567f81", "#e9e1cf", "textil", None, None),
    ("cojin_coral", "Cojín coral con vivo crudo", 0.45, 0.45, 0.165, "#b07360", "#ece2cf", "textil", None, None),
    ("cojin_bordado", "Cojín bordado a mano", 0.45, 0.45, 0.155, "#ebe3d3", "#33505a", "textil", ("#33505a", 4), None),
    ("cojin_lumbar", "Cojín lumbar con flecos", 0.6, 0.32, 0.14, "#d6c5a6", None, "textil", ("#a8643f", 2), "#a8643f"),
    ("cojin_piel", "Cojín de piel miel", 0.45, 0.45, 0.145, "#8c6446", "#5a3f2c", "cuero", None, None),
    ("cojin_rizo", "Cojín de rizo marfil", 0.5, 0.5, 0.185, "#ece6d9", None, "rizo", None, None),
    ("cojin_olivo", "Cojín olivo con vivo", 0.5, 0.5, 0.17, "#82856a", "#dfd7c0", "textil", None, None),
]


def _cojin(o, k, w, h, g, c, vivo=None, mat="textil", bordado=None, flecos=None):
    """Cojín de la casa: el relleno es de villa_forma; aquí van su bordado, sus flecos y el cierre escondido."""
    sup = F.cojin(o, w, h, g, c, vivo, mat, 0.010 if mat == "cuero" else 0.016 if h < 0.4 else 0.024, k, 9, 0.7 if mat == "rizo" else 0.55 if bordado and o.fino else 1.0)
    if bordado:
        for i in range(bordado[1]):
            b0 = (i - (bordado[1] - 1) / 2) * 0.42
            for j in range(7):                                                          # rombos bordados en hilera; de cerca, a puntada de satín
                a0 = (j - 3) * 0.24 + (0.12 if i % 2 else 0)
                if abs(a0) > 0.86: continue
                if not o.fino:
                    o.malla([sup(a0 - 0.07, b0, 1, 0.003), sup(a0, b0 - 0.1, 1, 0.003), sup(a0 + 0.07, b0, 1, 0.003), sup(a0, b0 + 0.1, 1, 0.003)], [(0, 2, 1), (0, 3, 2)], mat, bordado[0])
                    continue
                for q in range(9):
                    t = (q - 4) / 4.5; e = 0.1 * (1 - abs(t)); x = a0 + 0.07 * t
                    o.tubo([sup(x, b0 - e, 1, 0.0002), sup(x, b0, 1, 0.0016), sup(x, b0 + e, 1, 0.0002)] if abs(b0) < 0.5 else [sup(x, b0 + e * r, 1, (0.0050 if b0 < 0 and abs(a0) > 0.45 else 0.0022) + 0.0014 * (1 - abs(r))) for r in (-1, -0.5, 0, 0.5, 1)], 0.0011, mat, 3, mezcla(bordado[0], "#ffffff", 0.10 * (q % 2)), tapas=False)
    if flecos:
        m = 26 if o.fino else 9
        for s in (-1, 1):
            for i in range(m):
                p = sup(s, (i - (m - 1) / 2) * 1.84 / (m - 1)); j = F.azar(i, s + 2) - 0.5
                pts = [(p[0] - s * 0.002, 0, p[2]), (p[0] + s * 0.022, 0.004 * j, p[2] - 0.003), (p[0] + s * 0.044, 0.010 * j, p[2] - 0.012 - 0.006 * j)]
                if o.fino: pts = [(p[0] - s * 0.002, 0, p[2]), (p[0] + s * 0.009, 0.003 * j, p[2] - 0.004), (p[0] + s * 0.016, 0.006 * j, p[2] - 0.019), (p[0] + s * (0.018 + 0.004 * j), 0.010 * j, max(0.004 - p[2] * 0, p[2] - 0.040 - 0.006 * j))]      # caen por su peso
                o.tubo(pts if o.fino else pts[::2], [0.0016, 0.002, 0.0019, 0.0013] if o.fino else 0.0034, mat, 4 if o.fino else 3, mezcla(flecos, "#000000", 0.12 * (i % 2)), tapas=False)


def _reg_cojin(k, id_, nombre, w, h, g, c, vivo, mat, bordado, flecos):
    @sala(id_, nombre, "sofás, sillones, bancas y camas", 500, None)
    def _f(o):
        _cojin(o, k, w, h, g, c, vivo, mat, bordado, flecos)


for _k, _c in enumerate(COJINES):
    _reg_cojin(_k, *_c)


@sala("manta_brazo", "Manta de algodón con flecos sobre el brazo", "brazo del sofá (20 cm de ancho)", 480)
def manta_brazo(o):
    with o.en(0, 0, 0.445):                      # el origen queda en la base: el conjunto la baja para que el lomo toque el brazo
        F.manta(o, 0.5, 0.36, 0.22, "#e3dac7", "#a8643f", k=0)


@sala("manta_brazo_azul", "Manta de lana ligera azul humo", "brazo del sofá y de la butaca de lectura", 480)
def manta_brazo_azul(o):
    with o.en(0, 0, 0.485):
        F.manta(o, 0.46, 0.4, 0.2, "#75898f", "#e6decd", k=1.7)


@sala("manta_doblada", "Manta doblada de punto grueso", "banco al pie de la cama, canasta y repisas", 500, (0.45, 0.34, 0.13))
def manta_doblada(o):
    """Cuatro dobleces de punto grueso: cada uno un poco corrido, el lomo gordo en −X y las cuerdas del tejido a la vista."""
    c, z, g = "#cbbda2", 0.0, 0.033
    for i in range(4):
        def f(u, v, i=i):                                                               # u: por arriba de la orilla al lomo y de regreso por abajo
            y = (v - 0.5) * 0.336; e = math.sqrt(max(0.0, 1 - max(0.0, (abs(y) - 0.154) / 0.0142) ** 2)); q = 4 * u
            if q < 1.5: px, pz = 0.214 - q / 1.5 * 0.42, 1.0
            elif q < 2.5: s = (q - 1.5) * PI; px, pz = -0.206 - 0.0150 * math.sin(s), math.cos(s)
            elif q < 3.5: px, pz = -0.206 + (q - 2.5) * 0.42, -1.0
            else: s = (q - 3.5) * 2 * PI; px, pz = 0.214 + 0.0125 * math.sin(s) * (0.55 + 0.45 * abs(math.cos(s))), -math.cos(s) * (0.35 + 0.65 * abs(math.cos(s)))
            onda = 0.0018 * math.sin(px * 27 + y * 13 + i * 2) + (0.0020 * abs(math.sin(y * PI / 0.0168)) if o.fino else 0)
            return (px + 0.0025 * math.sin(y * 21 + i), y, g / 2 + pz * (g / 2 - 0.002) * (0.30 + 0.70 * e) + (onda if pz > 0.5 else 0))
        us = [0, 0.19, 0.375, 0.44, 0.5, 0.56, 0.625, 0.875, 0.92, 0.96, 1] if not o.fino else list(np.linspace(0, 0.375, 14 if i == 3 else 5)) + list(np.linspace(0.40, 0.625, 10)) + list(np.linspace(0.875, 1, 11))
        vs = [0, 0.012, 0.04, 0.5, 0.96, 0.988, 1] if not o.fino else np.linspace(0, 1, 81)
        with o.en(0.004 * math.sin(i * 2.1), 0.003 * math.cos(i * 1.7), z, rz=0.8 * math.sin(i * 1.9)): F.tela(o, f, us, vs, "textil", lambda u, v, i=i: mezcla(c, "#6a5a40", 0.05 * (i % 2)))
        z += g - 0.0022


@sala("canasta_mantas", "Canasta tejida con mantas enrolladas", "junto al sofá, a la chimenea o al fuego de la azotea", 900)
def canasta_mantas(o):
    if o.fino:                                                                          # de cerca se ve cada cuerda enrollada
        filas = 22; pf = [(0.19, 0)]
        for i in range(filas):
            z = 0.352 * i / filas; r = 0.205 + 0.036 * math.sin(PI * min(1, z / 0.40) ** 0.8); h = 0.352 / filas
            pf += [(r - 0.004, z + h * 0.02), (r + 0.002, z + h * 0.25), (r + 0.0035, z + h * 0.5), (r + 0.002, z + h * 0.75)]
        pf += [(0.222, 0.354), (0.218, 0.356), (0.212, 0.35), (0.205, 0.1)]; o.revolucion(pf, "mimbre", 18, lambda P: np.stack([mezcla("#bf9f6c", "#8a6a3c", 0.25 + 0.25 * math.sin(math.atan2(p[1], p[0]) * 40 + p[2] * 196)) for p in P]), suave=80)
    else:
        _cuerpo(o, [(0.196, 0), (0.218, 0.05), (0.24, 0.17), (0.232, 0.30), (0.224, 0.352), (0.218, 0.356), (0.212, 0.35), (0.205, 0.1)], "mimbre", 15, "#b3925e")
    for i, c in enumerate(("#e9e1d1", "#a8643f", "#75898f", "#d2c2a3")):
        with o.en(0.098 * math.cos(i * 1.57 + 0.5), 0.098 * math.sin(i * 1.57 + 0.5), 0.09 + 0.02 * F.azar(i), rx=9 * math.sin(i * 2.2), ry=8 * math.cos(i * 1.7), rz=i * 75):
            with o.en(0, 0, 0.215, ry=90):
                with o.en(0, 0, -0.078): F.rollo(o, 0.076, 0.43, "textil", c, 2.3, 8, i)
    for s in (-1, 1):
        F.hilo(o, [(s * 0.232, -0.066, 0.29), (s * 0.244, -0.060, 0.36), (s * 0.256, -0.03, 0.408), (s * 0.258, 0, 0.415), (s * 0.256, 0.03, 0.408), (s * 0.244, 0.060, 0.36), (s * 0.232, 0.066, 0.29)], 0.0085, "cuero", 5, "#7a4f30", 1)


@sala("libros_mesa", "Tres libros de arte apilados", "mesa de centro", 200, (0.36, 0.3, 0.1))
def libros_mesa(o):
    _libro(o, 0.34, 0.27, 0.034, "#ddd5c5", k=1)
    with o.en(0.005, 0, 0.034, rz=6):
        _libro(o, 0.31, 0.25, 0.028, "#2f4a54", k=2, liston="#b5643c")
    with o.en(-0.01, 0.004, 0.062, rz=-9):
        _libro(o, 0.27, 0.215, 0.03, "#e2dccf", celda="tapa_arquitectura", k=3)


@sala("libros_mesa_dos", "Dos libros de arte con portada", "mesa de centro y otomanas", 160, (0.32, 0.26, 0.065))
def libros_mesa_dos(o):
    _libro(o, 0.32, 0.26, 0.036, "#b59c78", k=4)
    with o.en(0.0, 0, 0.036, rz=12):
        _libro(o, 0.25, 0.2, 0.028, "#1d4a57", celda="tapa_mar", k=5)


@sala("libro_abierto", "Libro abierto a media lectura", "mesa lateral, cama y camastro", 200, (0.3, 0.21, 0.022))
def libro_abierto(o):
    _abierto(o, 0.3, 0.21, 0.016, "hojas_novela", "#7a4034")


@sala("revistas", "Abanico de revistas", "mesa de centro y salita", 220)
def revistas(o):
    for i, (c, g, f) in enumerate((("jardin", 14, "#5d7452"), ("arte", 0, "#d9a45e"), ("viaje", -14, "#2a2a2c"))):
        with o.en(0.03 * (i - 1), 0, i * 0.0052, rz=g):
            if o.fino:                                                                  # hojas de papel couché, lomo con grapas y la portada que ya no cierra
                for k in range(5): 
                    with o.en(0.0006 * math.sin(k * 2.3), 0.0005 * math.cos(k * 3.1), 0.0002 + k * 0.00082): o.caja(0.2085 - 0.0004 * k, 0.2735, 0.0007, "papel", ("#f3efe5", "#e3ddd0")[k % 2])
                u0, v0, u1, v1 = ATLAS.uv("tapa_" + c); nu, nv = 14, 12; G = [(p / nu, q / nv) for q in range(nv + 1) for p in range(nu + 1)]
                alza = lambda u, v: 0.0045 + (0.0085 + 0.004 * i) * max(0.0, u - 0.35) ** 2.2 * (0.35 + 0.65 * (1 - v)) + 0.0010 * math.exp(-((u - 0.035) / 0.03) ** 2)
                V = np.array([(-0.105 + 0.21 * u, -0.1375 + 0.275 * v, alza(u, v)) for u, v in G]); T = np.array([t for q in range(nv) for p in range(nu) for a in [q * (nu + 1) + p] for t in ((a, a + 1, a + nu + 2), (a, a + nu + 2, a + nu + 1))])
                o.malla(V, T, IMP, None, 180, np.array([(u0 + (u1 - u0) * u, v1 + (v0 - v1) * v) for u, v in G])); o.malla(V - (0, 0, 0.0003), T[:, [0, 2, 1]], "papel", "#f6f2e8", 180)
                F.tela(o, lambda u, v: (-0.105 - 0.0023 * math.sin(PI * v), -0.1375 + 0.275 * u, 0.0002 + 0.0045 * v), (0, 1), np.linspace(0, 1, 7), "papel", f, voltea=True)
                for y in (-0.07, 0.07): o.tubo([(-0.1076, y - 0.006, 0.0024), (-0.1076, y + 0.006, 0.0024)], 0.0004, "papel", 4, "#a8a59c")
            else: o.caja(0.21, 0.275, 0.0045, "papel", "#efe6d2"); _impresa(o, 0.21, 0.275, "tapa_" + c, 0.0048)


@sala("charola_laton", "Charola de latón redonda", "mesa de centro: junta velas, flores y control", 400, (0.42, 0.42, 0.03))
def charola_laton(o):
    _cuerpo(o, [(0.192, 0), (0.204, 0.002), (0.2085, 0.008), (0.21, 0.024), (0.2094, 0.0275), (0.2066, 0.028), (0.2055, 0.025), (0.2035, 0.009), (0.199, 0.005), (0.12, 0.0045), (0, 0.0045)], "laton", 28)
    if o.fino:
        for r in (0.115, 0.1175, 0.19):
            with o.en(0, 0, 0.0046): F.aro(o, r, 0.0005, "laton", 32, 4)


def _cera(o, r, h, c="#efe6d3", hueco=0.006, derrame=0.0, k=0, seg=14, mecha=True):
    """Vela con su orilla boleada, el charco hundido junto a la mecha y, si se pide, cera que se escurrió por fuera."""
    F.torno(o, [(r * 0.97, 0), (r, 0.002), (r, h - 0.006), (r * 0.975, h - 0.0012), (r * 0.93, h), (r * 0.86, h - 0.0015), (r * 0.62, h - hueco * 0.8), (r * 0.22, h - hueco), (0, h - hueco)], "cera", seg, c)
    if mecha:
        with o.en(0, 0, h - hueco): _mecha(o)
    if derrame:
        for i in range(3):
            a = 2.1 * i + k; L = derrame * (0.55 + 0.45 * F.azar(i, k)) * h; x, y = math.cos(a), math.sin(a)
            F.hilo(o, [(x * r * 0.93, y * r * 0.93, h - 0.0015), (x * r * 1.0, y * r * 1.0, h - 0.008), (x * r * 1.005, y * r * 1.005, h - L * 0.6), (x * r * 1.0, y * r * 1.0, h - L)], [0.0022, 0.0028, 0.0024, 0.0042], "cera", 5, c, 1)


def _mecha(o, r=0.010, alto=0.024):
    """Mecha quemada y su flama, que se prende y se apaga con el resto de las velas."""
    o.tubo([(0, 0, -0.002), (0.0004, 0, 0.008), (0.0018, 0, 0.0125)] if o.fino else [(0, 0, -0.002), (0.0012, 0, 0.012)], 0.0011, "mate", 4, "#2a2320")
    _llama(o, r, alto)


@sala("vela_tres_mechas", "Vela grande de tres mechas", "mesa de centro, tina y consolas", 420, (0.15, 0.15, 0.115))
def vela_tres_mechas(o):
    _cuerpo(o, [(0.066, 0), (0.072, 0.0015), (0.075, 0.006), (0.075, 0.087), (0.0742, 0.0900), (0.0722, 0.0900), (0.0712, 0.087), (0.0712, 0.066)], "loza", 20, "#ded6c6")
    _cuerpo(o, [(0.0712, 0.0705), (0.066, 0.0690), (0.05, 0.0682), (0, 0.0680)], "cera", 16, "#efe5d0")
    for i in range(3):
        with o.en(0.032 * math.cos(i * 2.09), 0.032 * math.sin(i * 2.09), 0.0685, rz=i * 70): _mecha(o)
    if o.fino:
        with o.en(0, 0, 0.0868): F.aro(o, 0.0746, 0.0007, "loza", 28, 4, "#b8a888")


@sala("velas_pilar", "Tres velas pilar de distinta altura", "chimenea, consolas y piso", 640)
def velas_pilar(o):
    for i, (x, y, r, h) in enumerate(((-0.06, 0, 0.038, 0.24), (0.035, 0.03, 0.038, 0.17), (0.02, -0.055, 0.038, 0.1))):
        with o.en(x, y, 0, rz=i * 100):
            _cera(o, r, h, ("#efe6d3", "#ece1cb", "#f1e9d8")[i], 0.007, 0.34 if i < 2 else 0.0, i, 13)


@sala("cerillos", "Caja de cerillos largos", "junto a las velas y la chimenea", 60, (0.11, 0.06, 0.02))
def cerillos(o):
    F.bloque(o, 0.11, 0.06, 0.0195, 0.001, "papel", "#b35a3c", 0.0006, 1); _impresa(o, 0.106, 0.056, "marca_cerillos", 0.0197)
    for s in (-1, 1):
        with o.en(0, s * 0.03008, 0.0035): o.caja(0.1, 0.0003, 0.012, "mate", "#4a3428")   # la lija
    if o.fino:
        with o.en(0.0115, 0, 0.0016):                                                   # la gaveta de cartón, abierta un dedo
            for x, y, w, l, h in ((0, 0, 0.108, 0.054, 0.0008), (0.0536, 0, 0.0009, 0.054, 0.0152), (0, 0.0266, 0.108, 0.0009, 0.0152), (0, -0.0266, 0.108, 0.0009, 0.0152)):
                with o.en(x, y, 0): o.caja(w, l, h, "papel", "#e9e0cc")
            for i in range(16):
                with o.en(-0.002 + 0.002 * F.azar(i), -0.0232 + (i % 8) * 0.0064, 0.0012 + 0.0042 * (i // 8) + 0.0062, rz=1.6 * (F.azar(i, 1) - 0.5)):
                    o.caja(0.098, 0.0023, 0.0023, "mate", ("#dcc090", "#d2b27e")[i % 2])
                    with o.en(0.0492, 0, 0.0012): o.esfera(0.0023, "mate", 7, 5, ("#8a3026", "#7c2a22")[i % 2], sx=1.6, z=0)
        for i in range(3):
            with o.en(0.012 + i * 0.006, -0.04 - i * 0.004, 0.0012, rz=84 + i * 7):
                o.caja(0.0023, 0.09, 0.0023, "mate", "#dcc090")
                with o.en(0, 0.046, 0.0012): o.esfera(0.0021, "mate", 6, 4, "#8a3026", sy=1.6, z=0)


@sala("control_tele", "Control remoto delgado", "mesa de centro o consola de la tele", 240, (0.036, 0.16, 0.012))
def control_tele(o):
    F.bloque(o, 0.036, 0.16, 0.0095, 0.009, "satinado", "#232325", 0.003, 3)
    with o.en(0, 0.05, 0.0094):
        F.torno(o, [(0.0125, 0), (0.0122, 0.0011), (0.0078, 0.0011), (0.0074, 0.0004), (0.0070, 0.0011), (0, 0.0013)], "satinado", 14, "#4d4d50")
    for i in range(4):
        for x in (-0.0085, 0.0085) if i else (0,):
            with o.en(x, 0.020 - i * 0.017, 0.0094): F.torno(o, [(0.0046, 0), (0.0044, 0.0008), (0, 0.0011)], "satinado", 7, "#6a6a6c" if i else "#a8573f")
    if o.fino:
        with o.en(0, -0.062, 0.0095): F.bloque(o, 0.010, 0.0016, 0.0002, 0.0007, "satinado", "#c9c6c0", 0.00008, 1)
        with o.en(0, 0.0742, 0.0096): o.cilindro(0.0008, 0.0002, "satinado", 6, "#7a7a7c")
        def seña(x, y, *trazos):                                                        # cada botón con su símbolo impreso
            for q in trazos: o.tubo([(x + a, y + b, 0.01052) for a, b in q], 0.00022, "satinado", 4, "#efece4")
        seña(0, 0.020, [(0.0017 * math.sin(q), 0.0017 * math.cos(q)) for q in np.linspace(0.75, 2 * PI - 0.75, 12)], [(0, 0.0004), (0, 0.0021)])
        for x, y, t in ((-0.0085, 0.003, "+"), (-0.0085, -0.014, "-"), (0.0085, 0.003, "^"), (0.0085, -0.014, "v"), (-0.0085, -0.031, "<"), (0.0085, -0.031, "o")):
            e = 0.0016; seña(x, y, *{"+": ([(-e, 0), (e, 0)], [(0, -e), (0, e)]), "-": ([(-e, 0), (e, 0)],), "^": ([(-e, -e / 2), (0, e / 2), (e, -e / 2)],), "v": ([(-e, e / 2), (0, -e / 2), (e, e / 2)],), "<": ([(e / 2, e), (-e / 2, 0), (e / 2, -e)],), "o": ([(-e, -e), (-e, e * 0.2), (0, e), (e, e * 0.2), (e, -e), (-e, -e)],)}[t])


@sala("bocina_portatil", "Bocina portátil de tela con asa de cuero", "mesas, azotea y alberca", 420, (0.2, 0.09, 0.15))
def bocina_portatil(o):
    F.apila(o, [(0.180, 0.070, 0.034, 0), (0.194, 0.084, 0.041, 0.004), (0.2, 0.09, 0.044, 0.012), (0.2, 0.09, 0.044, 0.110), (0.196, 0.086, 0.042, 0.117), (0.188, 0.078, 0.038, 0.121)], "textil", "#66726f", 4)
    with o.en(0, 0, 0.1205): F.bloque(o, 0.13, 0.05, 0.0022, 0.024, "satinado", "#2a2a2c", 0.0008, 3)
    for i in range(3):
        with o.en(-0.035 + i * 0.035, 0, 0.1226): F.torno(o, [(0.0075, 0), (0.0072, 0.0006), (0.0058, 0.0004), (0, 0.0003)], "satinado", 8, "#4a4a4d")
    F.hilo(o, [(-0.099, 0, 0.088), (-0.103, 0, 0.108), (-0.094, 0, 0.134), (-0.06, 0, 0.1445), (0.06, 0, 0.1445), (0.094, 0, 0.134), (0.103, 0, 0.108), (0.099, 0, 0.088)], 0.0078, "cuero", 6, "#96673f", 1, aplasta=0.36)
    for s in (-1, 1):
        with o.en(s * 0.1005, 0, 0.088, ry=90 * s): o.cilindro(0.0055, 0.0035, "laton", 8, bisel=0.001)
    if o.fino:
        for z in (0.0075, 0.1145): F.hilo(o, [(x * 0.988, y * 0.988, z) for x, y in rect_redondo(0.2, 0.09, 0.044, 4)], 0.0011, "textil", 4, "#4c5754", 1, cerrado=True)
        with o.en(0.055, 0.0452, 0.022): o.caja(0.022, 0.0009, 0.006, "laton")


@sala("bocina_torre", "Bocina de torre de nogal", "a los lados de la tele y del piano", 620, (0.24, 0.3, 1.05))
def bocina_torre(o):
    F.bloque(o, 0.24, 0.3, 0.018, 0.02, "satinado", "#1c1c1e", 0.004, 2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            with o.en(sx * 0.08, sy * 0.105, 0.018): o.cilindro(0.012, 0.012, "acero_cepillado", 8)
    with o.en(0, 0, 0.03): F.bloque(o, 0.22, 0.276, 1.02, 0.028, "madera_obj", "nogal", 0.006, 2, fondo=True)
    with o.en(0, 0.1375, 0.085, rx=90, rz=180):
        with o.en(0, 0.465, -0.001): F.bloque(o, 0.186, 0.93, 0.005, 0.012, "satinado", "#242426", 0.0015, 2)
    for z, r in ((0.3, 0.080), (0.50, 0.080), (0.70, 0.062), (0.86, 0.028)):
        with o.en(0, 0.1415, z, rx=-90):                                                # aro, borde de hule, cono y tapa
            F.torno(o, [(r, 0), (r * 0.985, 0.0035), (r * 0.93, 0.0035)], "acero_cepillado", 16)
            F.torno(o, [(r * 0.93, 0.0032), (r * 0.88, 0.0055), (r * 0.83, 0.0025), (r * 0.36, 0.0006), (r * 0.34, 0.0015), (r * 0.2, 0.0055), (0, 0.0068)], "satinado", 16, "#3a3a3d", suave=80)
    if o.fino:
        for x in (-0.085, 0.085):
            for z in (0.10, 0.60, 0.99):
                with o.en(x, 0.1422, z, rx=-90): o.cilindro(0.0028, 0.0012, "acero_cepillado", 7, bisel=0.0004)
        with o.en(0, 0.1424, 0.155): o.caja(0.028, 0.0008, 0.006, "acero_cepillado")


@sala("tocadiscos", "Tocadiscos con disco puesto", "consola de la sala", 640, (0.44, 0.36, 0.13))
def tocadiscos(o):
    with o.en(0, 0, 0.018): F.bloque(o, 0.44, 0.36, 0.066, 0.010, "madera_obj", "nogal", 0.003, 2)
    with o.en(0, 0, 0.0835): F.bloque(o, 0.424, 0.344, 0.0025, 0.007, "satinado", "#26262a", 0.0008, 2, abajo=False)
    for sx in (-1, 1):
        for sy in (-1, 1):
            with o.en(sx * 0.18, sy * 0.14, 0): F.torno(o, [(0.017, 0), (0.020, 0.003), (0.020, 0.012), (0.015, 0.018)], "satinado", 10, "negro")
    with o.en(-0.05, 0, 0.086):
        F.torno(o, [(0.148, 0), (0.1525, 0.002), (0.1525, 0.009), (0.150, 0.0115), (0.146, 0.0115), (0.146, 0.0112)], "acero_cepillado", 26)
        with o.en(0, 0, 0.0112):
            o.extrusion(circulo(0.1495, 64 if o.fino else 26), 0.002, IMP, uv=ATLAS.uv("disco"))
            F.torno(o, [(0.0032, 0), (0.0030, 0.010), (0.0018, 0.0125), (0, 0.013)], "acero_pulido", 7)
    with o.en(0.165, 0.11, 0.086):                                                      # brazo en S con su contrapeso
        F.torno(o, [(0.027, 0), (0.026, 0.004), (0.017, 0.006), (0.0165, 0.026), (0.014, 0.029), (0, 0.030)], "acero_pulido", 12)
        F.hilo(o, [(0, 0.052, 0.034), (0, 0, 0.034), (0.004, -0.07, 0.033), (0.002, -0.13, 0.030), (-0.028, -0.175, 0.0245), (-0.046, -0.200, 0.0215)], [0.0036, 0.0036, 0.0034, 0.0032, 0.0032, 0.0032], "acero_pulido", 6, None, 1)
        with o.en(0, 0.066, 0.034, rx=90): F.torno(o, [(0, 0), (0.011, 0.0005), (0.0125, 0.003), (0.0125, 0.021), (0.011, 0.024), (0.004, 0.0245)], "acero_cepillado", 11)
        with o.en(-0.050, -0.208, 0.0145, rz=-30): F.bloque(o, 0.013, 0.026, 0.0085, 0.003, "satinado", "negro", 0.0015, 1)
        with o.en(0.004, -0.225, 0): F.torno(o, [(0.012, 0), (0.0115, 0.008), (0.0105, 0.0095), (0, 0.0098)], "acero_cepillado", 12)
        if o.fino:
            with o.en(0.004, -0.255, 0): F.bloque(o, 0.018, 0.009, 0.0022, 0.002, "acero_cepillado", None, 0.0006, 1)
            for i in range(2):
                with o.en(0.014 + 0.012 * i - 0.01, -0.268, 0): o.cilindro(0.0018, 0.0012, "satinado", 7, "#b5643c" if i else "#d9d4c8")
    if o.fino:
        with o.en(-0.18, -0.1805, 0.05, rx=90): F.bloque(o, 0.034, 0.008, 0.0008, 0.002, "acero_cepillado", None, 0.0003, 1)


@sala("discos", "Caja de madera con discos de vinilo", "junto al tocadiscos", 480, (0.36, 0.34, 0.33))
def discos(o):
    o.caja(0.336, 0.33, 0.008, "madera_obj", "teca")
    for x in (-0.172, 0.172):
        with o.en(x, 0, 0): F.bloque(o, 0.014, 0.34, 0.235, 0.002, "madera_obj", "teca", 0.0015, 1) if o.fino else o.caja(0.014, 0.34, 0.235, "madera_obj", "teca")
    for y in (-0.163, 0.163):                                                           # testeras con agarradera calada
        for z0, z1 in ((0, 0.155), (0.195, 0.235)):
            with o.en(0, y, z0): o.caja(0.33, 0.014, z1 - z0, "madera_obj", "teca")
        for s in (-1, 1):
            with o.en(s * 0.1125, y, 0.155): o.caja(0.105, 0.014, 0.04, "madera_obj", "teca")
    tonos = ("#a8573f", "#2f4a54", "#ddd5c5", "#c79a5e", "#66785a", "#26262a", "#cbbfa8", "#6f5a4c")
    n = 26 if o.fino else 13
    for i in range(n):
        t = i / (n - 1); inc = 3 + 7 * F.azar(i // 3, 4); al = 0.306 + 0.010 * F.azar(i, 2)
        with o.en(-0.148 + 0.255 * t, 0.004 * (F.azar(i, 6) - 0.5), 0.009, ry=inc):
            o.caja(0.0032 if o.fino else 0.0052, 0.306, al, "papel", tonos[(i * 5 + i // 7) % 8])
            if o.fino and i % 3 == 0:                                                   # el filo del disco asomado de su funda
                with o.en(0, 0.012, 0.012): F.bloque(o, 0.0012, 0.30, 0.300, 0.0005, "papel", "#151517", 0.0004, 1)
            if i == n - 1:
                with o.en(0.0019 if o.fino else 0.0029, 0, 0, rz=-90): _de_pie(o, 0.300, 0.300, "cuadro_arcos", 0.0002, 0.003)


@sala("coral_blanco", "Coral de cerámica blanca sobre base", "mesa de centro y libreros", 820)
def coral_blanco(o):
    F.bloque(o, 0.1, 0.1, 0.028, 0.004, "piedra_obj", "#4c4c4c", 0.002, 1)
    def rama(p, d, r, L, nivel, k):                                                     # cada rama se tuerce, se adelgaza y se abre en dos
        q = [p]
        n = 3; tu = 0.5 if o.fino else 0.22
        for i in range(n):
            d = (d[0] + tu * (F.azar(k, i) - 0.5), d[1] + tu * (F.azar(k, i + 5) - 0.5), d[2] + 0.12); m = math.sqrt(sum(x * x for x in d)); d = tuple(x / m for x in d)
            p = tuple(p[j] + d[j] * L / 3 for j in range(3)); q.append(p)
        fin = nivel == 0
        if o.fino:                                                                      # nudosa y con sus muñones; la punta, roma y más clara
            C = curva(q, 5); m = len(C); b = lambda t: r * (1 - (0.34 if fin else 0.20) * t) * (1 + 0.10 * math.sin(t * 13 + k) + 0.06 * math.sin(t * 29 + k * 2)) * (math.sqrt(max(0.02, 1 - max(0.0, (t - 0.86) / 0.14) ** 2)) if fin else 1)
            o.tubo(C, [b(i / (m - 1)) for i in range(m)], "satinado", 5, lambda P: np.stack([mezcla("#e4ddcf", "#f7f3ea", min(1.0, max(0.0, (p[2] - 0.05) / 0.13)) + 0.0) for p in P]), liso_ya=True)
            for i in range(2):
                a = 2.4 * i + k; p = C[int(m * (0.28 + 0.27 * i)) % m]; e = np.array([math.cos(a), math.sin(a), 0.55]) / 1.14; o.tubo([tuple(np.array(p) + e * r * s) for s in (0.4, 1.5, 2.1, 2.3)], [r * 0.55, r * 0.50, r * 0.36, r * 0.10], "satinado", 4, "#f1ece1", liso_ya=True)
        else: F.hilo(o, q, [r, r * 0.93, r * 0.86, r * (0.62 if fin else 0.8)], "satinado", 4 if nivel < 2 else 5, "#ece7dc", 1)
        if fin: return
        a = 2 * PI * F.azar(k, 9); ab = 0.62
        for s in (-1, 1): rama(q[-1], (d[0] + s * ab * math.cos(a), d[1] + s * ab * math.sin(a), d[2]), r * 0.78, L * 0.80, nivel - 1, k * 2 + (s > 0) + 7)
    for i in range(5):
        a = i * 1.2566 + 0.3
        rama((0.014 * math.cos(a), 0.014 * math.sin(a), 0.026), (0.5 * math.cos(a), 0.5 * math.sin(a), 0.85), 0.0062, 0.058, 2, i + 1)
    F.torno(o, [(0.036, 0.0275), (0.030, 0.034), (0.018, 0.040), (0, 0.041)], "satinado", 9, "#ece7dc", suave=80)


@sala("cuenco_madera", "Cuenco de madera torneada con esferas de fibra", "mesa de centro y comedor", 760, (0.32, 0.32, 0.116))
def cuenco_madera(o):
    F.torno(o, [(0.052, 0), (0.058, 0.002), (0.062, 0.008), (0.108, 0.030), (0.146, 0.066), (0.158, 0.086), (0.1595, 0.0895), (0.157, 0.091), (0.153, 0.088), (0.138, 0.066), (0.100, 0.037), (0.05, 0.019), (0, 0.016)], "madera_obj", 20, "teca")
    for i in range(5):
        a = i * 1.256; r = 0.043 + 0.004 * (i % 3); c = ("#cdb78f", "#8a6a44", "#ded1b5")[i % 3]
        with o.en(0.066 * math.cos(a), 0.066 * math.sin(a), 0.066 + 0.004 * (i % 2), rz=i * 77, rx=i * 40):
            o.esfera(r * (0.955 if o.fino else 1), "mimbre", 9, 6, c, z=0)
            if o.fino:                                                                  # la fibra enrollada, vuelta sobre vuelta
                for q in range(7):
                    with o.en(rz=q * 47, rx=q * 67): F.aro(o, r * 0.97, 0.0022, "mimbre", 9, 3, mezcla(c, "#5a4020", 0.10 + 0.12 * (q % 2)))


@sala("jarron_gres", "Jarrón de gres con boca angosta", "repisas, consolas y mesa de centro", 440, (0.18, 0.18, 0.28))
def jarron_gres(o):
    a, b, d = "#85765f", "#cfc1a5", "#e2d9c6"
    _cuerpo(o, [(0.044, 0), (0.049, 0.0015), (0.062, 0.014), (0.0845, 0.064), (0.09, 0.106), (0.081, 0.156), (0.052, 0.202), (0.028, 0.228), (0.0215, 0.248), (0.0225, 0.268), (0.0275, 0.2785), (0.0262, 0.280), (0.0215, 0.275), (0.0165, 0.25)], "loza", 20,
            [a, a, a, b, d, d, d, d, d, d, a, a, "#5f5140", "#5f5140"])


@sala("jarron_pareja", "Pareja de jarrones escultóricos", "librero y consola", 760)
def jarron_pareja(o):
    _cuerpo(o, [(0.036, 0), (0.041, 0.002), (0.057, 0.030), (0.059, 0.056), (0.043, 0.092), (0.031, 0.118), (0.038, 0.148), (0.054, 0.186), (0.053, 0.214), (0.036, 0.246), (0.0255, 0.270), (0.0285, 0.288), (0.0268, 0.290), (0.0220, 0.284), (0.019, 0.26)], "loza", 16, "#e6e0d3")
    with o.en(0.14, 0.02, 0):
        _cuerpo(o, [(0.041, 0), (0.046, 0.002), (0.066, 0.028), (0.0745, 0.060), (0.066, 0.094), (0.043, 0.122), (0.031, 0.140), (0.0325, 0.156), (0.0345, 0.1595), (0.0322, 0.161), (0.0275, 0.155), (0.025, 0.138)], "loza", 16, "#3f3d3b")


@sala("jarron_piso", "Jarrón de barro de piso con palma seca", "esquinas de la sala y del balcón", 820)
def jarron_piso(o):
    a, b, d = "#a08a68", "#c4ae88", "#d3c2a2"
    _cuerpo(o, [(0.122, 0), (0.130, 0.004), (0.160, 0.06), (0.198, 0.17), (0.210, 0.27), (0.194, 0.38), (0.150, 0.48), (0.098, 0.553), (0.080, 0.59), (0.087, 0.618), (0.099, 0.631), (0.0965, 0.634), (0.084, 0.626), (0.068, 0.59), (0.066, 0.55)], "loza", 22,
            [a, a, a, b, d, d, d, d, d, b, a, a, "#6a5a44", "#4a3a2a", "#4a3a2a"])
    m = 13 if o.fino else 6
    for i in range(7):                                                                  # abanicos de palma seca, plegados y recortados en picos
        c = ("#c4ad7a", "#b39a68", "#cdb98c")[i % 3]; R, L = 0.27 + 0.05 * F.azar(i), 0.36 + 0.10 * (i % 3) + 0.04 * F.azar(i, 1)
        with o.en(0, 0, 0.56, rz=i * 360 / 7 + 12, rx=-(9 + 7 * ((i * 3) % 4))):
            o.tubo([(0, 0, 0), (0, 0.010, L * 0.5), (0, 0, L)], 0.0042, "comida", 5 if o.fino else 3, "#9a8250", tapas=False)
            with o.en(0, 0, L, rx=-(18 + 12 * (i % 3))):
                P, C, T = [], [], []
                for k in range(2 * m + 1):
                    a = math.radians(-82 + 164 * k / (2 * m)); r = R * (0.80 + 0.20 * math.cos(a)) * (1 if k % 2 else 0.62) * (1 - 0.10 * F.azar(k, i)); g = 0.012 * (1 if k % 2 else -1)
                    for q, h in ((0.03, 0.0), (0.45, g), (1.0, g * 0.5)): d = r * q; P.append((d * math.sin(a), h - 0.10 * R * (d / R) ** 2 * (1 + abs(math.sin(a))), d * math.cos(a))); C.append(mezcla(c, "#7d6238" if q < 0.1 else "#efe2bf", 0.35 if q < 0.1 else 0.30 * q))
                for k in range(2 * m):
                    for h in (0, 1): q = 3 * k + h; T += [(q, q + 3, q + 4), (q, q + 4, q + 1)]
                o.malla(np.array(P), np.array(T), "comida", np.array(C), 60)


@sala("geoda", "Geoda de amatista", "librero, consola y escritorio", 620)
def geoda(o):
    """Media piedra cortada, viendo a +Y: costra rugosa, anillos de ágata en el corte y la cueva llena de cristales."""
    forma = lambda a: 1 + 0.07 * math.sin(2 * a + 1.1) + 0.04 * math.sin(3 * a) + 0.018 * math.sin(7 * a)
    def concha(k, hondo, rug=0.0):
        def f(u, v):
            a = 2 * PI * u; s = math.sin(PI * v / 2); r = 0.086 * k * s * forma(a)
            g = rug * (math.sin(11 * a + 7 * v) * math.sin(9 * v * PI + 2 * a)) * (1 - v ** 6)
            return ((r + g) * math.cos(a), -(hondo + g) * math.cos(PI * v / 2), 0.084 + (r + g) * math.sin(a) * 0.98)
        return f
    us = np.linspace(0, 1, 49 if o.fino else 13)
    F.tela(o, concha(1.0, 0.075, 0.003), us, np.linspace(0, 1, 15 if o.fino else 5), "piedra_obj", lambda u, v: mezcla("#6f685e", "#8f8676", 0.5 + 0.5 * math.sin(u * 40 + v * 23)), voltea=True)
    bandas = (("#8f8676", 0.0), ("#d9d3c8", 0.03), ("#a9a0a6", 0.055), ("#eee9e6", 0.075), ("#c5b6cf", 0.10), ("#efe9f0", 0.125))
    cortes = [b for _, b in bandas[1:]] if o.fino else [0.03, 0.10]
    F.tela(o, lambda u, v: concha(1.0 - v, 0.0)(u, 1.0), us, F.franjas(1, cortes, 0.0, 0.16), "brillo", lambda u, v: [c for c, b in bandas if v >= b][-1])
    F.tela(o, concha(0.84, 0.056, 0.0), us, np.linspace(0, 1, 9 if o.fino else 4), "brillo", lambda u, v: mezcla("#4a2a66", "#d6c6e2", v ** 3))
    n = 90 if o.fino else 14
    for i in range(n):                                                                  # cristales de seis caras, unos claros y otros hondos
        q = (i + 0.5) / n; b = i * 2.39996; v = math.acos(max(0.0, 1 - q * 0.93)) / (PI / 2); p = concha(0.835, 0.0555)(b / (2 * PI), v)
        g = (0.72 + 0.6 * F.azar(i, 1)) * (0.8 if o.fino else 1.35); ap = math.degrees(v * PI / 2) * 0.62
        with o.en(p[0], p[1], p[2], rz=0): 
            with o.en(0, 0, 0, rx=-90 + ap * math.sin(b) + 18 * (F.azar(i, 2) - 0.5), rz=ap * math.cos(b) + 18 * (F.azar(i, 3) - 0.5)):
                c = mezcla(mezcla("#5a3585", "#a884cf", F.azar(i, 4)), "#efe6f6", 0.25 * F.azar(i, 5))
                r = 0.0068 * g; F.facetas(o, [(r, -0.004), (r * 0.94, 0.010 * g), (0.0003, 0.019 * g)], 6 if o.fino else 5, "brillo", c, i, 0.86)


@sala("caja_hueso", "Caja de hueso con incrustación", "mesa de centro, buró y librero", 420, (0.2, 0.14, 0.08))
def caja_hueso(o):
    F.bloque(o, 0.196, 0.136, 0.008, 0.003, "madera_obj", "ebano", 0.001, 1)
    with o.en(0, 0, 0.007): F.bloque(o, 0.2, 0.14, 0.046, 0.003, "satinado", "#e6dcc6", 0.0012, 1)
    with o.en(0, 0, 0.0545): F.bloque(o, 0.2, 0.14, 0.0235, 0.003, "satinado", "#e6dcc6", 0.0015, 1, fondo=True)
    def cuadros(w, h, nx, ny, por=1.0):                                                 # tablero de rombos de ébano embutidos
        dx, dy = w / nx, h / ny
        P, T = [], []
        for i in range(nx):
            for j in range(ny):
                x, y, k = (i + 0.5) * dx - w / 2, (j + 0.5) * dy - h / 2, len(P)
                P += [(x - dx * 0.40, y, 0), (x, y - dy * 0.40, 0), (x + dx * 0.40, y, 0), (x, y + dy * 0.40, 0)]; T += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
        o.malla(P, T, "satinado", "#33261e", 0)
    for g, L in ((0, 0.2), (180, 0.2), (90, 0.14), (270, 0.14)):
        with o.en(0, 0, 0.030, rz=g):
            with o.en(0, -(0.34 - L) / 2 - 0.0003, 0, rx=90):
                cuadros(L * 0.92, 0.030, int(L * 60), 2)
                for y in (-0.0195, 0.0195):
                    with o.en(0, y, 0): o.lamina(L * 0.94, 0.0016, "satinado", "#33261e")
    with o.en(0, 0, 0.0783):
        cuadros(0.150, 0.090, 10, 6)
        for sx, w, h in ((1, 0.168, 0.0018), (0, 0.0018, 0.108)):
            for s in (-1, 1):
                with o.en(0 if sx else s * 0.084, s * 0.054 if sx else 0, 0): o.lamina(w, h, "satinado", "#33261e")
    with o.en(0, 0.0705, 0.0535, rx=-90): F.torno(o, [(0.006, 0), (0.0055, 0.001), (0.003, 0.0025), (0.0042, 0.006), (0, 0.008)] if not o.fino else [(0.0064, 0), (0.0064, 0.0007), (0.0050, 0.0013), (0.0028, 0.0026), (0.0030, 0.0042), (0.0042, 0.0060), (0.0038, 0.0077), (0.0020, 0.0088), (0, 0.0091)], "laton", 9 if not o.fino else 18, n=1 if not o.fino else 2)


@sala("portarretratos", "Pareja de portarretratos", "librero, consola y escritorio", 300)
def portarretratos(o):
    for x, y, w, h, c, rz, mat, m in ((-0.06, 0, 0.15, 0.2, "foto_1", 12, "laton", None), (0.09, 0.03, 0.12, 0.16, "foto_2", -14, "madera_obj", "ebano")):
        with o.en(x, y, 0, rz=rz):
            with o.en(0, 0, 0.002, rx=12):
                with o.en(0, 0.004, 0, rx=90, rz=180):                                   # marco con bisel, marialuisa y foto hundida
                    a, b = 0.011, 0.0035
                    with o.en(0, h / 2, 0): F.apila(o, [(w - 0.004, h - 0.004, 0.0015, -0.006), (w, h, 0.002, -0.004), (w, h, 0.002, 0.0045), (w - 0.003, h - 0.003, 0.0012, 0.006), (w - 2 * a, h - 2 * a, 0.001, 0.0045), (w - 2 * a - 0.001, h - 2 * a - 0.001, 0.0008, 0.0015)], mat, m, 1, fondo=True, tapa=False)
                    if o.fino:                                                          # respaldo forrado de terciopelo, con su filo de marco alrededor
                        with o.en(0, h / 2, -0.0062, rx=180): F.bloque(o, w - 0.012, h - 0.012, 0.0010, 0.003, "textil", "#3a3632", 0.0004, 2, abajo=False)
                    with o.en(0, h / 2, 0.0016): o.lamina(w - 2 * a, h - 2 * a, "papel", "#efeae0")
                    with o.en(0, h / 2, 0.0022): o.lamina(w - 2 * a - 0.030, h - 2 * a - 0.032, IMP, uv=ATLAS.uv(c))
                with o.en(0, -0.002, h * 0.62, rx=-28): 
                    with o.en(0, -0.002, -h * 0.60): o.caja(w * 0.3, 0.003, h * 0.60, "textil", "#2f2c2a")


@sala("difusor_varitas", "Difusor de aroma con varitas", "repisas, baño y recibidor", 380)
def difusor_varitas(o):
    _cuerpo(o, [(0.030, 0), (0.035, 0.0015), (0.0378, 0.007), (0.038, 0.060), (0.034, 0.072), (0.019, 0.081), (0.0135, 0.086), (0.0135, 0.094)], "vidrio_color", 16, "#c98f4a")
    _cuerpo(o, [(0.033, 0.004), (0.0345, 0.008), (0.0345, 0.046), (0, 0.046)], "liquido", 12, "#a8662a")
    with o.en(0, 0, 0.090): F.torno(o, [(0.0155, 0), (0.0158, 0.002), (0.0158, 0.011), (0.0148, 0.0125), (0.0125, 0.0125), (0.0125, 0.003)], "laton", 12)
    for i in range(7):
        with o.en(0, 0, 0.012, rz=i * 51.4, rx=7.5 + 3 * (i % 2) + F.azar(i) * 2 if not o.fino else 3.6 + 1.3 * (i % 2) + 1.4 * F.azar(i)):
            o.cilindro(0.0016, 0.225 + 0.012 * F.azar(i, 2), "madera_obj", 4, ("#cdb184", "#b8986a")[i % 2])
    if o.fino: F.rotulo(o, 0.034, 0.024, 0.0396, ATLAS.uv("tarjeta_sello"), IMP, 0.021)
    else: _de_pie(o, 0.03, 0.022, "tarjeta_sello", 0.0385, 0.022)


@sala("reloj_mesa", "Reloj de latón para mesa", "escritorio, librero y buró", 420, (0.13, 0.05, 0.14))
def reloj_mesa(o):
    F.bloque(o, 0.1, 0.05, 0.014, 0.006, "madera_obj", "nogal", 0.002, 2)
    with o.en(0, -0.012, 0.0755, rx=-90):                                               # la caja mira a +Y: canto torneado, bisel y carátula hundida
        F.torno(o, [(0, -0.002), (0.052, -0.001), (0.060, 0.002), (0.0645, 0.008), (0.065, 0.014), (0.0635, 0.0245), (0.0605, 0.0285), (0.0575, 0.0280), (0.0555, 0.0235)], "laton", 26)
        with o.en(0, 0, 0.0236, rz=180): o.extrusion(circulo(0.0556, 40 if o.fino else 26), 0.0003, IMP, uv=ATLAS.uv("caratula"))
        F.torno(o, [(0.0555, 0.0268), (0.03, 0.0292), (0, 0.0300)] if o.fino else [(0.0555, 0.0270), (0, 0.0285)], "cristal", 20, suave=180)
    for s in (-1, 1):
        with o.en(s * 0.034, 0, 0.012): F.torno(o, [(0.007, 0), (0.0055, 0.003), (0.0055, 0.010)], "laton", 8)


@sala("tableta_casa", "Tableta de la villa en su base", "consola: luces, clima, música y mayordomo", 220, (0.24, 0.1, 0.17))
def tableta_casa(o):
    F.bloque(o, 0.12, 0.1, 0.012, 0.012, "madera_obj", "nogal", 0.003, 3)
    with o.en(0, 0.0, 0.009, rx=16):
        with o.en(0, 0.0045, 0.083, rx=90, rz=180):
            F.bloque(o, 0.24, 0.165, 0.0085, 0.012, "acero_cepillado", None, 0.0022, 3, fondo=True)
            with o.en(0, 0, 0.0083): F.bloque(o, 0.236, 0.161, 0.0006, 0.0105, "brillo", "#101012", 0.0003, 3, abajo=False)
        with o.en(0, 0.0045, 0.083, rx=90, rz=180):
            with o.en(0, 0, 0.0091): o.lamina(0.220, 0.147, IMP, uv=ATLAS.uv("v_casa"))


@sala("lentes_lectura", "Lentes de lectura doblados", "sobre el libro abierto", 420)
def lentes_lectura(o):
    """Armazón de carey, recargado en sus patas dobladas: aros de forma, puente, bisagras de latón y cristales con brillo."""
    carey = lambda P: np.stack([mezcla("#4a2c1a", "#9a6234", max(0.0, math.sin(p[0] * 420 + p[2] * 260)) * 0.7) for p in P])
    m = 52 if o.fino else 12
    for s in (-1, 1):
        aro = []
        for i in range(m):                                                              # más ancho arriba, como un pantos
            a = 2 * PI * i / m; q = 1 + 0.07 * math.sin(a)
            aro.append((s * 0.0345 + 0.0235 * q * math.cos(a), 0.0, 0.0205 + 0.0195 * math.sin(a) + 0.0006 * math.cos(2 * a)))
        o.tubo(aro, 0.0020, "brillo", 6 if o.fino else 4, carey, cerrado=True)
        c = np.array([(s * 0.0345, 0.0008, 0.0205)] + [(x, 0, z) for x, _, z in aro]); T = [(0, 1 + i, 1 + (i + 1) % m) for i in range(m)]
        o.malla(c, np.array(T)[:, [0, 2, 1]], "cristal", None, 180)
        y = -0.010 - 0.005 * (s + 1) / 2
        F.hilo(o, [(s * 0.0585, -0.0005, 0.0285), (s * 0.0605, -0.006, 0.028), (s * 0.054, y, 0.0265), (0, y - 0.0015, 0.0170), (-s * 0.048, y - 0.001, 0.0085), (-s * 0.062, y, 0.0022)], [0.0021, 0.0021, 0.0019, 0.0017, 0.0021, 0.0026], "brillo", 4 if not o.fino else 6, carey, 1)
        if o.fino:
            with o.en(s * 0.0598, -0.0025, 0.0268): o.cilindro(0.0011, 0.0034, "brillo", 6, "#b89350")
            with o.en(s * 0.0125, -0.0035, 0.0175, rx=20, ry=12 * s): o.esfera(0.0033, "cristal", 7, 5, sx=0.5, sz=1.5, z=0)
    F.hilo(o, [(-0.0125, 0, 0.0262), (-0.005, 0.0006, 0.0288), (0.005, 0.0006, 0.0288), (0.0125, 0, 0.0262)], 0.0020, "brillo", 5, carey, 1)


@sala("escultura_nudo", "Nudo escultórico de madera clara", "mesa de centro y librero", 620)
def escultura_nudo(o):
    """Nudo de trébol tallado en una pieza: grueso donde respira y delgado donde cruza."""
    m, seg = (110, 16) if o.fino else (33, 6); P, R = [], []
    for i in range(m):
        t = 2 * PI * i / m; q = 0.05 + 0.028 * math.cos(3 * t)
        P.append((q * math.cos(2 * t), 0.052 * math.sin(3 * t) * 0.8, 0.0935 + q * math.sin(2 * t))); R.append(0.0148 + 0.0022 * math.cos(3 * t + 0.6))
    P = np.array(P); g = np.roll(P, -1, 0) - np.roll(P, 1, 0); g /= np.linalg.norm(g, axis=1)[:, None]; u = np.cross(g[0], (0, 1.0, 0)); U = []
    for k in list(range(m)) + [0]: u = u - g[k] * np.dot(u, g[k]); u = u / np.linalg.norm(u); U.append(u)
    falta = math.atan2(float(np.dot(np.cross(U[m], U[0]), g[0])), float(np.dot(U[m], U[0])))      # lo que se torció al dar la vuelta se reparte: el final cae justo sobre el principio
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(P, -1, 0) - P, axis=1))]); vetas = round(s[-1] * 1.5 / 0.22) * 0.22 / s[-1]; V, UV, C = [], [], []
    for k in range(m + 1):                                                              # la veta corre a lo largo, como si la pieza se hubiera curvado con ella: sin cortes en ningún lado
        q = k % m; n = U[k] * math.cos(falta * k / m) + np.cross(g[q], U[k]) * math.sin(falta * k / m); b = np.cross(g[q], n)
        for j in range(seg + 1): a = 2 * PI * (j % seg) / seg; V.append(P[q] + R[q] * (math.cos(a) * n + math.sin(a) * b)); UV.append((s[k] * vetas, 0.22 * j / seg)); C.append(color(mezcla("#c9b69a", "#b89f7c", 0.30 + 0.30 * math.sin(6 * PI * k / m + a))))
    T = [t for k in range(m) for j in range(seg) for q in [k * (seg + 1) + j] for t in ((q, q + 1, q + seg + 2), (q, q + seg + 2, q + seg + 1))]
    o.malla(np.array(V), np.array(T), "madera_obj", np.array(C), 180, np.array(UV))


# — Plantas de interior con hojas de verdad (sustituyen a las láminas cruzadas cuando se ven de cerca) —
@sala("planta_monstera", "Oreja de elefante en maceta de gres", "esquinas con luz de la sala y del balcón", 900)
def planta_monstera(o):
    _maceta(o, 0.21, 0.38, "#cfc5b1", seg=18)
    for i in range(15):
        L = 0.40 + 0.075 * (i % 6)
        with o.en(0.04 * math.cos(i), 0.04 * math.sin(i), 0.35, rz=i * 137.5):
            a = math.radians(84 - 7.5 * (i % 6))
            p1 = (0, L * math.cos(a) + 0.03, L * math.sin(a))
            F.hilo(o, [(0, 0, 0), (0, p1[1] * 0.35, p1[2] * 0.6), p1], [0.007, 0.0055, 0.004], "mate", 4, "#5a7a42", 1, tapas=False)
            g = 0.30 + 0.045 * (i % 4)
            with o.en(0, p1[1] - g * 0.27 * math.cos(math.radians(8)), p1[2] + 0.03, ry=9 * (i % 3 - 1)):
                o.follaje("monstera" if i % 2 else "orejaB", g, g, a0=6 - 5 * (i % 3), cae=46 + 7 * (i % 3), pliegue=0.16, n=8 if o.fino else 4, tinte=("#ffffff", "#dfe8d2", "#eef2dc")[i % 3])


@sala("planta_ficus", "Ficus lyrata de 1.7 m en canasta", "esquinas altas de la sala", 1400)
def planta_ficus(o):
    _cuerpo(o, [(0.184, 0), (0.194, 0.004), (0.218, 0.07), (0.228, 0.18), (0.222, 0.30), (0.213, 0.352), (0.207, 0.36), (0.200, 0.354), (0.198, 0.30)], "mimbre", 18, "#ad8a58")
    if o.fino:
        for i in range(17):
            z = 0.012 + i * 0.0205; r = 0.186 + 0.042 * math.sin(PI * min(1, (z + 0.03) / 0.41) ** 0.9)
            with o.en(0, 0, z): F.aro(o, r, 0.0052, "mimbre", 18, 4, ("#ad8a58", "#9a7746")[i % 2])
    o.revolucion([(0.2, 0.312), (0, 0.325)], "mate", 14, "#33241a")
    for s, ax in ((0, 0.05), (2.4, -0.07), (4.4, 0.03)):
        cam = curva([(0.02 * math.cos(s), 0.02 * math.sin(s), 0.3), (ax, 0.05 * math.sin(s), 0.9), (ax * 2.4, 0.09 * math.sin(s), 1.42)], 3)
        o.tubo(cam, [0.013 - 0.0011 * k for k in range(len(cam))], "madera_obj", 5, "#7a6a54", tapas=False)
        for k in range(15):
            t = 0.30 + 0.70 * k / 14; q = t * (len(cam) - 1); j = min(len(cam) - 2, int(q)); f = q - j
            p = [cam[j][c] * (1 - f) + cam[j + 1][c] * f for c in range(3)]
            with o.en(p[0], p[1], p[2], rz=k * 137.5 + s * 60, ry=10 * (k % 3 - 1)):
                o.follaje("anturioB", 0.33 + 0.035 * (k % 3) - 0.10 * (t > 0.93), 0.165 + 0.015 * (k % 2), a0=22 + 48 * t - 9 * (k % 3), cae=48, pliegue=0.2, n=6 if o.fino else 3,
                          tinte=("#ffffff", "#e6ffd8", "#f4ffe0")[k % 3])


@sala("planta_sansevieria", "Sansevieria en maceta negra", "consolas bajas, baño y pasillos", 520)
def planta_sansevieria(o):
    """Lengua de suegra: hojas en canal, tiesas, con su orilla amarilla y las bandas claras que las cruzan."""
    _maceta(o, 0.13, 0.24, "#343331")
    for i in range(12):
        L = 0.42 + 0.05 * (i % 4) - 0.012 * i; c = ("#4a6640", "#587650", "#3d5a39")[i % 3]
        with o.en(0.05 * math.cos(i * 2.4) * (0.3 + 0.7 * i / 12), 0.05 * math.sin(i * 2.4) * (0.3 + 0.7 * i / 12), 0.205, rz=i * 137.5, rx=-(3 + i * 0.9)):
            def f(u, v, L=L, i=i):
                e = 2 * u - 1; w = 0.030 * (0.62 + 0.38 * math.sin(PI * min(1, v * 1.25))) * (1 - max(0.0, (v - 0.72) / 0.28) ** 1.7) + 0.0005; g = 0.35 * math.sin(v * 2.4 + i)
                x, y = e * w, 0.32 * w * e * e; return (x * math.cos(g) - y * math.sin(g), x * math.sin(g) + y * math.cos(g), L * v)
            us = F.franjas(4, (0.09, 0.91)) if o.fino else F.franjas(1, (0.12, 0.88)); vs = np.linspace(0, 1, 25 if o.fino else 5)
            F.tela(o, f, us, vs, "satinado", lambda u, v, c=c, i=i: "#c5bf78" if min(u, 1 - u) < (0.09 if o.fino else 0.12) else mezcla(c, "#a3b58c", (0.55 if o.fino else 0.2) * max(0.0, math.sin(v * 46 + 2.4 * math.sin(u * 9 + i)))))


@sala("planta_palma", "Palma kentia de 1.9 m", "junto a los ventanales", 760)
def planta_palma(o):
    _maceta(o, 0.23, 0.42, "#7a776f", "piedra_obj", 18)
    for i in range(14):
        with o.en(0.025 * math.cos(i * 2.4), 0.025 * math.sin(i * 2.4), 0.38, rz=i * 137.5, ry=6 * (i % 3 - 1)):
            L = 1.45 + 0.14 * (i % 4) - 0.030 * i
            o.follaje("fronda", L, 0.60 + 0.04 * (i % 3), a0=87 - 2.3 * i, cae=62 + 5 * (i % 4), pliegue=0.24, n=14 if o.fino else 7, tinte=("#ffffff", "#e9f5dc", "#f6ffe6")[i % 3])
