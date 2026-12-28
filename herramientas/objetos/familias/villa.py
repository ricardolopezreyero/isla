# RLR · Isla La Encantada — Ricardo López Reyero
# Familia VILLA: lo que hace que las 80 villas y Villa Horizonte se vean habitadas y servidas (no en venta).
# Este archivo trae el atlas de impresos de la familia (cuadros, portadas, tableros, tarjetas), las ayudas de modelado
# y las secciones «recibidor» y «sala». Las demás secciones viven en villa_cocina.py, villa_libreria.py (libros,
# juegos y arte), villa_recamara.py (vestidor, oficina, cine y música) y villa_exterior.py (terraza, alberca, asador).
# Medidas reales en metros; impresos y nombres INVENTADOS para la isla. La vajilla y las copas se reúsan de «mesa».
import math

import numpy as np

from lib import PI, Atlas, circulo, curva, fuente, mezcla, objeto, rect_redondo, texto_centrado
from familias.mesa import _cuenco, _llama, _vela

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


# ── Ayudas de modelado ──────────────────────────────────────────────────────────────────────────────────────
def _cosa(sub):
    """objeto(...) con la subfamilia ya puesta; el id lleva el prefijo «villa_» para no chocar con otras familias: @cosa('id', 'Nombre', 'dónde', tope de triángulos, medidas)."""
    def f(id_, nombre, donde, tris=400, medidas=None, v=1):
        return objeto("villa_" + id_, nombre, sub, medidas=medidas, donde=donde, max_tris=tris, v=v)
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


def _libro(o, w, l, g, c, hojas="#efe6d2", celda=None, mat="papel"):
    """Libro cerrado acostado: pastas que vuelan 3 mm, lomo en −X y el corte de hojas a la vista."""
    with o.en(0.002, 0, 0.002):
        o.caja(w - 0.007, l - 0.007, g - 0.004, "papel", hojas)
    o.caja(w, l, 0.002, mat, c)
    with o.en(0, 0, g - 0.002):
        o.caja(w, l, 0.002, mat, c)
    with o.en(-w / 2 + 0.0012, 0, 0):
        o.caja(0.0025, l, g, mat, c)
    if celda:
        _impresa(o, w * 0.98, l * 0.98, celda, g + 0.0006)


def _abierto(o, w, l, g, celda, pasta="#5a3a26"):
    """Libro abierto: dos bloques de hojas que caen hacia el lomo, con su doble página impresa."""
    o.caja(w, l, 0.003, "cuero", pasta)

    def f(x, y):
        return g - 0.55 * g * (1 - min(1.0, abs(x) / (w * 0.16))) ** 2 - 0.35 * g * (abs(x) / (w / 2)) ** 3
    with o.en(0, 0, 0.003):
        o.lamina(w * 0.96, l * 0.95, IMP, uv=ATLAS.uv(celda), nx=10, ny=1, f=f)
    with o.en(0, 0, 0.003):
        o.caja(w * 0.95, l * 0.94, g * 0.5, "papel", "#efe6d2")


def _hoja(o, largo, ancho, cae, c, mat="comida", n=4, tallo=0.0, a0=35):
    """Hoja de planta que nace en el origen, sube en +Y/+Z con inclinación a0 y se dobla `cae` grados hasta la punta."""
    e, y, z, a = [], 0.0, 0.0, math.radians(a0)
    if tallo:
        with o.en():
            o.tubo([(0, 0, 0), (0, tallo * math.cos(a), tallo * math.sin(a))], 0.004, "mate", 3, "#4a7a3a", tapas=False)
        y, z = tallo * math.cos(a), tallo * math.sin(a)
    for i in range(n + 1):
        u = i / n
        e.append((y, z, max(0.0008, ancho / 2 * math.sin(PI * min(1, 0.06 + u * 0.94)) ** 0.8), 0.001))
        y += largo / n * math.cos(a); z += largo / n * math.sin(a); a -= math.radians(cae / n)
    o.barrido(e, mat, k=1, color_=c, suave=180)


def _maceta(o, r, alto, c="barro", mat="loza", seg=14):
    o.revolucion([(r * 0.7, 0), (r * 0.74, 0.008), (r * 0.97, alto * 0.86), (r, alto * 0.88), (r, alto), (r * 0.92, alto), (r * 0.9, alto * 0.9)], mat, seg, c)
    o.revolucion([(r * 0.91, alto * 0.91), (0, alto * 0.93)], "mate", seg, "#3a2a1e")


def _flor(o, r, c, centro="#e8b020", petalos=5, abre=0.35):
    """Flor abierta viendo a +Z."""
    for i in range(petalos):
        with o.en(0, 0, 0, rz=360 * i / petalos, rx=20):
            o.barrido([(0.001, 0, 0.001, 0.0008), (r * 0.55, r * abre * 0.4, r * 0.34, 0.0008), (r, r * abre * 0.2, 0.001, 0.0008)], "mate", k=1, color_=c, suave=180)
    o.esfera(r * 0.16, "mate", 5, 3, centro, z=r * 0.06)


def _cuerpo(o, perfil, mat, seg, c=None, suave=50):
    o.revolucion(perfil, mat, seg, c, suave=suave)


# ── Recibidor ───────────────────────────────────────────────────────────────────────────────────────────────
rec = _cosa("recibidor")


@rec("libro_visitas", "Libro de visitas abierto con pluma", "sobre la mesa redonda del recibidor", 160, (0.44, 0.3, 0.03))
def libro_visitas(o):
    _abierto(o, 0.44, 0.3, 0.022, "visitas", "#24424e")
    with o.en(0.13, -0.05, 0.022, rz=35):
        o.tubo([(0, -0.07, 0.003), (0, 0.05, 0.003), (0, 0.068, 0.002)], [0.005, 0.0045, 0.001], "brillo", 6, "negro")


@rec("charola_bienvenida", "Charola de madera con asas de latón", "consola del recibidor, con bebidas y toallas frías", 260, (0.56, 0.36, 0.06))
def charola_bienvenida(o):
    o.extrusion(rect_redondo(0.5, 0.36, 0.03), 0.012, "madera_obj", "nogal", bisel=0.002)
    for s in (-1, 1):
        with o.en(0, s * 0.172, 0.012):
            o.caja(0.44, 0.012, 0.022, "madera_obj", "nogal", r=0.003)
        o.tubo([(s * 0.24, -0.06, 0.012), (s * 0.268, -0.05, 0.052), (s * 0.27, 0.05, 0.052), (s * 0.24, 0.06, 0.012)], 0.006, "laton", 5)


@rec("toallas_frias", "Toallas frías enrolladas con flor", "en la charola de bienvenida, para refrescarse al llegar", 560, (0.3, 0.14, 0.073))
def toallas_frias(o):
    o.extrusion(rect_redondo(0.3, 0.14, 0.02), 0.01, "piedra_obj", "#55585a", bisel=0.002)
    for i in range(3):
        with o.en(-0.088 + i * 0.088, 0, 0.01, rz=90):
            o.rollo(0.024, 0.11, "rizo", ("#f4f2ec", "#cfe3e0", "#f4f2ec")[i], vueltas=1.6, seg=7)
    with o.en(0.0, 0.0, 0.06):
        _flor(o, 0.032, "#f6e9ee", "#d8447a")


@rec("cuenco_llaves", "Cuenco de piedra con las llaves de la villa", "mesa del recibidor", 340, (0.24, 0.24, 0.06))
def cuenco_llaves(o):
    _cuenco(o, 0.24, 0.06, "piedra_obj", 14, "#6a6864", grosor=0.012)
    with o.en(0.02, -0.01, 0.022, rz=30):
        o.extrusion(rect_redondo(0.05, 0.09, 0.012), 0.006, "madera_obj", "teca")
        o.tubo([(0.012 * math.cos(a), 0.058 + 0.014 * math.sin(a), 0.004) for a in [i * PI / 4 for i in range(8)]], 0.0014, "laton", 4, cerrado=True)
        with o.en(0.01, 0.09, 0.004, rz=20):
            o.caja(0.012, 0.05, 0.002, "laton"); o.cilindro(0.011, 0.002, "laton", 8)


@rec("paraguero", "Paragüero de latón con tres paraguas", "junto a la puerta principal", 620)
def paraguero(o):
    _cuerpo(o, [(0.11, 0), (0.115, 0.01), (0.12, 0.5), (0.126, 0.51), (0.116, 0.51), (0.11, 0.03), (0, 0.03)], "laton", 14)
    for i, (c, g) in enumerate((("#24424e", 8), ("#c9b38e", -9), ("#1c1c1e", 5))):
        with o.en(0.05 * math.cos(i * 2.1), 0.05 * math.sin(i * 2.1), 0.03, rx=g, ry=g * 0.6, rz=i * 100):
            _cuerpo(o, [(0.004, 0), (0.016, 0.1), (0.03, 0.42), (0.022, 0.62), (0.008, 0.66)], "textil", 8, c)
            o.tubo(curva([(0, 0, 0.64), (0, 0, 0.78), (0, 0.02, 0.83), (0, 0.055, 0.83), (0, 0.07, 0.79)], 2), 0.009, "madera_obj", 5, "nogal")


@rec("perchero_pie", "Perchero de pie de nogal", "junto a la entrada", 420, (0.5, 0.5, 1.75))
def perchero_pie(o):
    _cuerpo(o, [(0.2, 0), (0.2, 0.02), (0.05, 0.05), (0.018, 0.08), (0.016, 1.6), (0.026, 1.66), (0.02, 1.72), (0, 1.75)], "madera_obj", 8, "nogal")
    for i in range(6):
        with o.en(0, 0, 1.44 + 0.13 * (i % 2), rz=i * 60):
            o.tubo([(0, 0.01, 0), (0, 0.12, 0.05), (0, 0.24, 0.045 + 0.02 * (i % 2)), (0, 0.245, 0.08)], 0.009, "madera_obj", 5, "nogal")


def _sombrero(o, ala, copa, alto, c, cinta, onda=0.0):
    with o.en(0, 0, 0.002):
        o.rejilla(lambda u, v: ((copa + (ala - copa) * v) * math.cos(2 * PI * u), 0.94 * (copa + (ala - copa) * v) * math.sin(2 * PI * u), 0.012 + v * onda * math.sin(4 * PI * u) + onda * v * 0.6), 20, 2, "mimbre", c)
        _cuerpo(o, [(copa * 1.02, 0.01), (copa, alto * 0.5), (copa * 0.86, alto * 0.94), (copa * 0.5, alto), (0, alto * 0.9)], "mimbre", 14, c, 80)
        _cuerpo(o, [(copa * 1.035, 0.012), (copa * 1.02, 0.042)], "textil", 14, cinta)


@rec("sombrero_palma", "Sombrero de palma fina con cinta", "perchero, consola y asoleadero", 220, (0.35, 0.33, 0.112))
def sombrero_palma(o):
    _sombrero(o, 0.175, 0.088, 0.12, "#e8d8b4", "negro", 0.012)


@rec("sombrero_playa", "Sombrero de playa de ala ancha", "perchero y asoleadero", 220, (0.48, 0.45, 0.104))
def sombrero_playa(o):
    _sombrero(o, 0.24, 0.09, 0.11, "#d9bd86", "coral", 0.018)


@rec("caracola", "Caracola rosada", "mesa del recibidor, repisas y baño", 420, None)
def caracola(o):
    def f(u, v):
        a, r = 2 * PI * u, 0.055 * (1 - v) ** 0.9 * (1 + 0.16 * math.sin(7 * 2 * PI * u) * (1 - v)) + 0.002
        return (r * math.cos(a) * 1.15, -0.02 + 0.17 * v - 0.05 * max(0, math.cos(a)) * (1 - v), 0.05 + r * math.sin(a) * 0.86 + 0.012 * math.sin(v * 24) * (1 - v))
    o.rejilla(f, 14, 9, "satinado", lambda P: np.stack([mezcla("#f0b9a2", "#f1e2c8", min(1, max(0, (p[1] + 0.06) / 0.14))) for p in P]))
    o.rejilla(lambda u, v: (0.03 + 0.05 * v * math.sin(PI * u), -0.07 + 0.11 * u, 0.022 + 0.05 * v ** 2), 5, 3, "satinado", "#ee9a8c")


@rec("tarjeta_bienvenida", "Tarjeta de bienvenida en su atril", "recibidor, bar y burós", 60, (0.13, 0.05, 0.1))
def tarjeta_bienvenida(o):
    o.caja(0.13, 0.05, 0.012, "madera_obj", "nogal", r=0.002)
    _de_pie(o, 0.12, 0.087, "bienvenida", 0.0, 0.01, 12)


@rec("arreglo_tropical", "Arreglo alto de heliconias y hoja de plátano", "mesa redonda del recibidor", 1160)
def arreglo_tropical(o):
    _cuerpo(o, [(0.07, 0), (0.09, 0.02), (0.115, 0.16), (0.075, 0.3), (0.085, 0.33), (0.075, 0.33), (0.065, 0.28)], "loza", 16, "#e4ddcd")
    for i in range(7):
        with o.en(0, 0, 0.28, rz=i * 51 + 10):
            _hoja(o, 0.62 - 0.05 * (i % 3), 0.17, 70 + 12 * (i % 2), ("#2f6a34", "#4a8a3c", "#24562c")[i % 3], tallo=0.14, a0=74 - 6 * (i % 3), n=5)
    for i in range(6):
        with o.en(0, 0, 0.28, rz=i * 60 + 35, rx=-(7 + 5 * (i % 3))):
            L = 0.62 + 0.09 * (i % 3)
            o.tubo([(0, 0, 0), (0, 0, L)], 0.005, "mate", 4, "#4a7a3a", tapas=False)
            for k in range(5):                                              # brácteas alternadas de heliconia
                with o.en(0, 0, L - 0.2 + k * 0.05, rz=90, rx=(50 if k % 2 else -50)):
                    o.barrido([(0, 0, 0.006, 0.006), (0.05, 0.012, 0.016, 0.012), (0.105 - k * 0.012, 0.03, 0.001, 0.001)], "satinado", color_="#e0482a" if i % 2 else "#e8862a", k=2)


@rec("arreglo_ramas", "Arreglo de ramas secas y pampas", "mesa del recibidor y rincones altos", 700)
def arreglo_ramas(o):
    _cuerpo(o, [(0.08, 0), (0.12, 0.03), (0.13, 0.12), (0.05, 0.24), (0.045, 0.3), (0.055, 0.31), (0.04, 0.3)], "loza", 16, "#3a3a3c")
    for i in range(9):
        L = 0.55 + 0.1 * (i % 4)
        with o.en(0, 0, 0.27, rz=i * 40, rx=-(8 + 4 * (i % 4))):
            o.tubo([(0, 0, 0), (0, -0.02, L * 0.5), (0, -0.06, L)], 0.002, "mate", 3, "#b39a6a", tapas=False)
            with o.en(0, -0.045, L * 0.78, rx=8):
                _cuerpo(o, [(0.004, 0), (0.024, 0.07), (0.018, 0.16), (0.002, 0.26)], "mate", 6, ("#e8d8b8", "#d9c39a", "#efe4cc")[i % 3], 180)


@rec("arreglo_orquideas", "Orquídea phalaenopsis blanca en maceta", "mesas, consolas y baño", 940)
def arreglo_orquideas(o):
    _cuerpo(o, [(0.06, 0), (0.075, 0.02), (0.08, 0.13), (0.07, 0.13), (0.066, 0.11), (0, 0.115)], "loza", 14, "#e8e4d8")
    for i in range(5):
        with o.en(0, 0, 0.11, rz=i * 72):
            _hoja(o, 0.17, 0.06, 95, "#3a6a34", a0=48, n=3)
    for s in (-1, 1):
        cam = curva([(0, 0, 0.11), (0.02 * s, 0, 0.34), (0.07 * s, 0.01, 0.52), (0.19 * s, 0.02, 0.56), (0.27 * s, 0.03, 0.48)], 3)
        o.tubo(cam, 0.0028, "mate", 3, "#5a7a3a", tapas=False)
        for k in range(5):
            p = cam[-1 - k * 1]
            with o.en(p[0], p[1] + 0.01, p[2] - 0.015, rx=-70, rz=12 * (k - 2)):
                _flor(o, 0.034, "#fbf7f2", "#d8447a", 5)


@rec("campanilla", "Campanilla de latón para el mayordomo", "recibidor, burós y mesas", 200, (0.07, 0.07, 0.14))
def campanilla(o):
    _cuerpo(o, [(0.035, 0), (0.033, 0.006), (0.024, 0.03), (0.014, 0.05), (0.004, 0.055)], "laton", 12)
    _cuerpo(o, [(0.005, 0.055), (0.009, 0.075), (0.006, 0.1), (0.01, 0.13), (0, 0.14)], "madera_obj", 8, "ebano")


@rec("tapete_entrada", "Tapete de fibra de la entrada", "por fuera de la puerta principal", 60, (1.2, 0.7, 0.018))
def tapete_entrada(o):
    o.caja(1.2, 0.7, 0.015, "mimbre", "#b0925e", r=0.004)
    with o.en(0, 0, 0.0155):
        o.lamina(1.06, 0.56, "mimbre", "#5a4630"); 
    with o.en(0, 0, 0.017):
        o.lamina(1.02, 0.52, "mimbre", "#b0925e")


@rec("maletas_viaje", "Juego de dos maletas de cuero", "recibidor el día de la llegada; vestidor", 420)
def maletas_viaje(o):
    for x, w, h, c, rz in ((0, 0.56, 0.4, "#7a4a2a", 0), (0.1, 0.44, 0.3, "#8a5a34", 0)):
        with o.en(x, 0 if h > 0.35 else 0.24, 0, rz=rz):
            o.caja(w, 0.18, h, "cuero", c, r=0.02)
            for s in (-0.3, 0.3):
                with o.en(s * w, 0, -0.001):
                    o.caja(0.03, 0.187, h + 0.004, "cuero", "#3a2416", r=0.004)
            o.tubo([(-0.07, 0, h), (-0.06, 0, h + 0.04), (0.06, 0, h + 0.04), (0.07, 0, h)], 0.009, "cuero", 5, "#3a2416")
            for s in (-1, 1):
                with o.en(s * w * 0.18, 0.092, h * 0.62):
                    o.caja(0.04, 0.006, 0.03, "laton")


# ── Sala ────────────────────────────────────────────────────────────────────────────────────────────────────
sala = _cosa("sala")


def _cojin(o, w, h, g, c, vivo=None, mat="textil", bordado=None, flecos=None):
    """Cojín parado, viendo a +Y: bien relleno al centro, esquinas en pico, vivo de otro color en la costura."""
    def sup(a, b, signo=1, sobre=0.0):
        k = 1 - 0.07 * (1 - abs(a * b)) * max(abs(a), abs(b))
        infla = max(0.0, (1 - a * a) * (1 - b * b)) ** 0.42
        return (a * w / 2 * k, signo * (g / 2 * infla + sobre), h / 2 + b * h / 2 * k)
    n = 7
    q = lambda t: math.sin((2 * t - 1) * PI / 2)                                      # más malla hacia las orillas, donde curva
    o.rejilla(lambda u, v: sup(q(u), q(v)), n, n, mat, c, voltea=True)
    o.rejilla(lambda u, v: sup(q(u), q(v), -1), n - 2, n - 2, mat, c)
    if vivo:
        m = 6
        ps = [(-1 + 2 * i / m, -1) for i in range(m)] + [(1, -1 + 2 * i / m) for i in range(m)] + [(1 - 2 * i / m, 1) for i in range(m)] + [(-1, 1 - 2 * i / m) for i in range(m)]
        o.tubo([sup(a_, b_) for a_, b_ in ps], 0.0045, mat, 4, vivo, cerrado=True)
    if bordado:
        for i in range(bordado[1]):
            b0 = (i - (bordado[1] - 1) / 2) * 0.42
            for k in range(7):                                                         # rombos bordados en hilera
                a0 = (k - 3) * 0.24 + (0.12 if i % 2 else 0)
                o.malla([sup(a0 - 0.07, b0, 1, 0.004), sup(a0, b0 - 0.1, 1, 0.004), sup(a0 + 0.07, b0, 1, 0.004), sup(a0, b0 + 0.1, 1, 0.004)], [(0, 2, 1), (0, 3, 2)], mat, bordado[0])
    if flecos:
        for s in (-1, 1):
            for i in range(9):
                p = sup(s, (i - 4) * 0.23)
                with o.en(p[0] + s * 0.02, 0, p[2]):
                    o.caja(0.05, 0.005, 0.006, mat, flecos)


#  id, nombre, ancho, alto, grueso, color, vivo, tela, bordado (color, renglones), flecos
COJINES = [
    ("cojin_lino_arena", "Cojín de lino arena con vivo", 0.5, 0.5, 0.16, "#cbb594", "#8a6a44", "textil", None, None),
    ("cojin_turquesa", "Cojín turquesa con vivo crudo", 0.45, 0.45, 0.15, "#2c8a90", "#efe6d2", "textil", None, None),
    ("cojin_coral", "Cojín coral con vivo crudo", 0.45, 0.45, 0.15, "#d06a4c", "#f1e6d2", "textil", None, None),
    ("cojin_bordado", "Cojín bordado a mano", 0.45, 0.45, 0.14, "#efe7d6", "#24424e", "textil", ("#24424e", 4), None),
    ("cojin_lumbar", "Cojín lumbar con flecos", 0.6, 0.32, 0.13, "#d9c4a0", None, "textil", ("#b5643c", 2), "#b5643c"),
    ("cojin_piel", "Cojín de piel miel", 0.45, 0.45, 0.13, "#9a6236", "#5a3820", "cuero", None, None),
    ("cojin_rizo", "Cojín de rizo marfil", 0.5, 0.5, 0.17, "#f0eadc", None, "rizo", None, None),
    ("cojin_olivo", "Cojín olivo con vivo", 0.5, 0.5, 0.15, "#77804f", "#e6dcc2", "textil", None, None),
]


def _reg_cojin(id_, nombre, w, h, g, c, vivo, mat, bordado, flecos):
    @sala(id_, nombre, "sofás, sillones, bancas y camas", 420, None)
    def _f(o):
        _cojin(o, w, h, g, c, vivo, mat, bordado, flecos)


for _c in COJINES:
    _reg_cojin(*_c)


def _manta(o, ancho, cae_f, cae_a, c, franja, lomo=0.2):
    """Manta echada sobre un brazo de sofá de `lomo` de ancho (origen = arriba del brazo, al centro; cruza en X)."""
    def f(u, v):
        s = v * (cae_f + lomo + cae_a) - cae_a
        w = (u - 0.5) * ancho * (1 + 0.05 * math.sin(v * 9)) + 0.012 * math.sin(v * 7)
        on = 0.006 * math.sin(u * 5 * PI)
        if s < 0:
            return (-lomo / 2 - 0.008 - abs(on), w, 0.006 + s)
        if s > lomo:
            return (lomo / 2 + 0.008 + abs(on) * 1.6, w, 0.006 - (s - lomo))
        return (s - lomo / 2, w, 0.008 + 0.004 * math.sin(PI * s / lomo))
    L = cae_f + lomo + cae_a
    o.rejilla(f, 10, 12, "textil", lambda P: np.stack([mezcla(c, franja, 1.0 if (p[2] < -cae_f + 0.1 and p[2] > -cae_f + 0.04 and p[0] > 0) else 0.0) for p in P]))
    for i in range(14):
        p = f((i + 0.5) / 14, 1.0)
        with o.en(p[0], p[1], p[2] - 0.05):
            o.caja(0.004, 0.01, 0.052, "textil", c)


@sala("manta_brazo", "Manta de algodón con flecos sobre el brazo", "brazo del sofá (20 cm de ancho)", 480)
def manta_brazo(o):
    with o.en(0, 0, 0.41):                       # el origen queda en la base: el conjunto la baja para que el lomo toque el brazo
        _manta(o, 0.5, 0.36, 0.22, "#e6dcc6", "#b5643c")


@sala("manta_brazo_azul", "Manta de lana ligera azul humo", "brazo del sofá y de la butaca de lectura", 480)
def manta_brazo_azul(o):
    with o.en(0, 0, 0.45):
        _manta(o, 0.46, 0.4, 0.2, "#6f8f98", "#efe6d2")


@sala("manta_doblada", "Manta doblada de punto grueso", "banco al pie de la cama, canasta y repisas", 260, (0.44, 0.34, 0.12))
def manta_doblada(o):
    o.doblada(0.44, 0.34, 4, 0.028, "textil", "#cfc0a4", lomo=4)


@sala("canasta_mantas", "Canasta tejida con mantas enrolladas", "junto al sofá, a la chimenea o al fuego de la azotea", 700)
def canasta_mantas(o):
    _cuerpo(o, [(0.2, 0), (0.24, 0.12), (0.23, 0.34), (0.245, 0.36), (0.225, 0.36), (0.2, 0.1)], "mimbre", 16, "#c09a62")
    for i, c in enumerate(("#efe6d2", "#b5643c", "#6f8f98", "#d9c4a0")):
        with o.en(0.1 * math.cos(i * 1.57 + 0.5), 0.1 * math.sin(i * 1.57 + 0.5), 0.1, rx=10 * math.sin(i), ry=8 * math.cos(i)):
            with o.en(0, 0, 0.21, ry=90):
                o.rollo(0.072, 0.42, "textil", c, vueltas=1.8, seg=7)
    for s in (-1, 1):
        o.tubo([(s * 0.235, -0.06, 0.32), (s * 0.27, -0.04, 0.42), (s * 0.27, 0.04, 0.42), (s * 0.235, 0.06, 0.32)], 0.009, "cuero", 5, "#7a4a2a")


@sala("libros_mesa", "Tres libros de arte apilados", "mesa de centro", 200, (0.36, 0.3, 0.1))
def libros_mesa(o):
    _libro(o, 0.34, 0.27, 0.034, "#e8e2d4")
    with o.en(0.005, 0, 0.034, rz=6):
        _libro(o, 0.31, 0.25, 0.028, "#1d4a57")
    with o.en(-0.01, 0.004, 0.062, rz=-9):
        _libro(o, 0.27, 0.215, 0.03, "#c4643f", celda="portada_arquitectura")


@sala("libros_mesa_dos", "Dos libros de arte con portada", "mesa de centro y otomanas", 160, (0.32, 0.26, 0.065))
def libros_mesa_dos(o):
    _libro(o, 0.32, 0.26, 0.036, "#d9a45e")
    with o.en(0.0, 0, 0.036, rz=12):
        _libro(o, 0.25, 0.2, 0.028, "#1d4a57", celda="portada_mar")


@sala("libro_abierto", "Libro abierto a media lectura", "mesa lateral, cama y camastro", 140, (0.3, 0.21, 0.022))
def libro_abierto(o):
    _abierto(o, 0.3, 0.21, 0.016, "paginas", "#8a3a2a")


@sala("revistas", "Abanico de revistas", "mesa de centro y salita", 120)
def revistas(o):
    for i, (c, g) in enumerate((("jardin", 14), ("arte", 0), ("viaje", -14))):
        with o.en(0.03 * (i - 1), 0, i * 0.005, rz=g):
            o.caja(0.21, 0.275, 0.004, "papel", "#efe6d2"); _impresa(o, 0.21, 0.275, "portada_" + c, 0.0046)


@sala("charola_laton", "Charola de latón redonda", "mesa de centro: junta velas, flores y control", 230, (0.42, 0.42, 0.03))
def charola_laton(o):
    _cuerpo(o, [(0.2, 0), (0.21, 0.004), (0.21, 0.026), (0.206, 0.028), (0.203, 0.006), (0, 0.006)], "laton", 24)


@sala("vela_tres_mechas", "Vela grande de tres mechas", "mesa de centro, tina y consolas", 300, (0.15, 0.15, 0.115))
def vela_tres_mechas(o):
    _cuerpo(o, [(0.072, 0), (0.075, 0.004), (0.075, 0.09), (0.07, 0.09), (0.069, 0.07)], "loza", 16, "#e8e0d0")
    _cuerpo(o, [(0.07, 0.072), (0, 0.071)], "cera", 14, "#f3ead6")
    for i in range(3):
        with o.en(0.032 * math.cos(i * 2.09), 0.032 * math.sin(i * 2.09), 0.07):
            o.cilindro(0.001, 0.012, "mate", 4, "negro", tapa=False); _llama(o, 0.01, 0.024)


@sala("velas_pilar", "Tres velas pilar de distinta altura", "chimenea, consolas y piso", 330)
def velas_pilar(o):
    for x, y, r, h in ((-0.06, 0, 0.038, 0.24), (0.035, 0.03, 0.038, 0.17), (0.02, -0.055, 0.038, 0.1)):
        with o.en(x, y, 0):
            _vela(o, r, h)


@sala("cerillos", "Caja de cerillos largos", "junto a las velas y la chimenea", 40, (0.11, 0.06, 0.02))
def cerillos(o):
    o.caja(0.11, 0.06, 0.02, "papel", "#c4643f"); _impresa(o, 0.108, 0.058, "et_cerillos", 0.0206)


@sala("control_tele", "Control remoto delgado", "mesa de centro o consola de la tele", 160, (0.036, 0.16, 0.012))
def control_tele(o):
    o.caja(0.036, 0.16, 0.01, "satinado", "#1c1c1e", r=0.003)
    with o.en(0, 0.05, 0.01):
        o.cilindro(0.011, 0.002, "satinado", 10, "#4a4a4e")
    for i in range(4):
        with o.en(0, 0.018 - i * 0.018, 0.01):
            o.cilindro(0.004, 0.0015, "satinado", 6, "#8c8c8a" if i else "coral")


@sala("bocina_portatil", "Bocina portátil de tela con asa de cuero", "mesas, azotea y alberca", 260, (0.2, 0.09, 0.15))
def bocina_portatil(o):
    o.extrusion(rect_redondo(0.2, 0.09, 0.042, 4), 0.12, "textil", "#5a6a6c", bisel=0.008)
    with o.en(0, 0, 0.12):
        o.lamina(0.13, 0.05, "satinado", "#1c1c1e", f=lambda x, y: 0.0012)
    o.tubo([(-0.085, 0, 0.1), (-0.075, 0, 0.142), (0.075, 0, 0.142), (0.085, 0, 0.1)], 0.006, "cuero", 5, "#9a6236", aplasta=0.5)


@sala("bocina_torre", "Bocina de torre de nogal", "a los lados de la tele y del piano", 440, (0.24, 0.3, 1.05))
def bocina_torre(o):
    with o.en(0, 0, 0.03):
        o.caja(0.22, 0.28, 1.02, "madera_obj", "nogal", r=0.012)
    o.caja(0.24, 0.3, 0.03, "satinado", "#1c1c1e", r=0.006)
    with o.en(0, 0.141, 0.07):
        o.caja(0.2, 0.006, 0.94, "textil", "#26282a")
    for z, r in ((0.3, 0.085), (0.52, 0.085), (0.74, 0.06), (0.9, 0.022)):
        with o.en(0, 0.145, z, rx=-90):
            _cuerpo(o, [(r, 0), (r * 0.94, 0.006), (r * 0.8, 0.002), (r * 0.3, -0.0), (0, 0.004)], "satinado", 12, "#3a3a3e", 60)


@sala("tocadiscos", "Tocadiscos con disco puesto", "consola de la sala", 420, (0.44, 0.36, 0.13))
def tocadiscos(o):
    with o.en(0, 0, 0.018):
        o.caja(0.44, 0.36, 0.07, "madera_obj", "nogal", r=0.006)
    for sx in (-1, 1):
        for sy in (-1, 1):
            with o.en(sx * 0.18, sy * 0.14, 0):
                o.cilindro(0.02, 0.018, "satinado", 8, "negro")
    with o.en(-0.05, 0, 0.088):
        o.cilindro(0.152, 0.012, "acero_cepillado", 20)
        with o.en(0, 0, 0.0125):
            o.extrusion(circulo(0.15, 20), 0.002, IMP, uv=ATLAS.uv("vinilo"))
    with o.en(0.165, 0.11, 0.088):
        o.cilindro(0.024, 0.035, "acero_pulido", 10)
        o.tubo([(0, 0, 0.034), (0.005, -0.12, 0.03), (-0.045, -0.19, 0.02)], 0.004, "acero_pulido", 5)
        with o.en(-0.048, -0.195, 0.014):
            o.caja(0.016, 0.03, 0.01, "satinado", "negro")


@sala("discos", "Caja de madera con discos de vinilo", "junto al tocadiscos", 240, (0.36, 0.34, 0.33))
def discos(o):
    for x in (-0.172, 0.172):
        with o.en(x, 0, 0):
            o.caja(0.014, 0.34, 0.24, "madera_obj", "teca")
    for y in (-0.163, 0.163):
        with o.en(0, y, 0):
            o.caja(0.33, 0.014, 0.24, "madera_obj", "teca")
    for i in range(12):
        with o.en(-0.14 + i * 0.024, 0, 0.012, ry=5):
            o.caja(0.004, 0.3, 0.3, "papel", ("#c4643f", "#24424e", "#e8e2d4", "#d9a45e", "#5d7452", "#1c1c1e")[i % 6])


@sala("coral_blanco", "Coral de cerámica blanca sobre base", "mesa de centro y libreros", 760)
def coral_blanco(o):
    o.caja(0.1, 0.1, 0.03, "piedra_obj", "#55585a", r=0.004)
    for i in range(9):
        a, inc = i * 40, 10 + 12 * (i % 3)
        with o.en(0, 0, 0.028, rz=a, rx=inc):
            h = 0.13 + 0.02 * (i % 4)
            o.tubo([(0, 0, 0), (0.006, 0, h * 0.5), (-0.004, 0, h)], [0.009, 0.007, 0.004], "satinado", 5, "#f4f0e6")
            for k, z in ((1, 0.5), (-1, 0.68)):
                o.tubo([(0, 0, h * z), (0.03 * k, 0, h * z + 0.03), (0.036 * k, 0, h * z + 0.06)], [0.006, 0.005, 0.003], "satinado", 4, "#f4f0e6")


@sala("cuenco_madera", "Cuenco de madera torneada con esferas de fibra", "mesa de centro y comedor", 620, (0.32, 0.32, 0.136))
def cuenco_madera(o):
    _cuenco(o, 0.32, 0.09, "madera_obj", 18, "teca", grosor=0.01)
    for i in range(5):
        a = i * 1.256
        with o.en(0.07 * math.cos(a), 0.07 * math.sin(a), 0.03):
            o.esfera(0.045 + 0.004 * (i % 3), "mimbre", 8, 6, ("#d9c39a", "#8a6a44", "#efe4cc")[i % 3])


@sala("jarron_gres", "Jarrón de gres con boca angosta", "repisas, consolas y mesa de centro", 240, (0.18, 0.18, 0.28))
def jarron_gres(o):
    _cuerpo(o, [(0.05, 0), (0.065, 0.008), (0.09, 0.11), (0.06, 0.2), (0.022, 0.24), (0.028, 0.28), (0.02, 0.278), (0.016, 0.24)], "loza", 16, ["#8a7a62", "#8a7a62", "#c9b99a", "#e4dac4", "#e4dac4", "#e4dac4", "#6a5a44", "#6a5a44"])


@sala("jarron_pareja", "Pareja de jarrones escultóricos", "librero y consola", 320)
def jarron_pareja(o):
    _cuerpo(o, [(0.04, 0), (0.06, 0.05), (0.03, 0.12), (0.055, 0.2), (0.025, 0.27), (0.03, 0.29), (0.02, 0.285)], "loza", 14, "#efe9dc")
    with o.en(0.14, 0.02, 0):
        _cuerpo(o, [(0.045, 0), (0.07, 0.04), (0.072, 0.08), (0.03, 0.14), (0.034, 0.16), (0.024, 0.155)], "loza", 14, "#3a3a3c")


@sala("jarron_piso", "Jarrón de barro de piso con palma seca", "esquinas de la sala y del balcón", 620)
def jarron_piso(o):
    _cuerpo(o, [(0.13, 0), (0.16, 0.02), (0.21, 0.26), (0.15, 0.48), (0.08, 0.58), (0.1, 0.63), (0.08, 0.625), (0.06, 0.56)], "loza", 18, ["#a8906c", "#a8906c", "#c9b18a", "#d9c6a2", "#d9c6a2", "#b89a70", "#6a5a44", "#4a3a2a"])
    for i in range(9):
        with o.en(0, 0, 0.56, rz=i * 40 + 12):
            _hoja(o, 0.62, 0.13, 40 + 10 * (i % 3), ("#c9b078", "#b89a62", "#d9c493")[i % 3], tallo=0.22, a0=78 - 5 * (i % 3), n=4)


@sala("geoda", "Geoda de amatista", "librero, consola y escritorio", 480)
def geoda(o):
    def concha(k, y0):
        return lambda u, v: ((0.085 * k) * math.sin(PI * v / 2) * math.cos(2 * PI * u) * (1 + 0.1 * math.sin(6 * PI * u + 1)), y0 - 0.07 * k * math.cos(PI * v / 2),
                             0.088 + 0.088 * k * math.sin(PI * v / 2) * math.sin(2 * PI * u) * (1 + 0.06 * math.sin(4 * PI * u)))
    o.rejilla(concha(1.0, 0.0), 14, 4, "piedra_obj", "#6a645c", voltea=True)
    o.rejilla(concha(0.86, 0.0), 14, 3, "satinado", "#7a4a9a", suave=0)
    o.rejilla(lambda u, v: concha(1.0 - 0.14 * v, 0.0)(u, 1.0), 14, 1, "satinado", "#e9e2ee")
    for i in range(18):
        a, r = i * 2.4, 0.066 * math.sqrt((i + 0.5) / 18)
        with o.en(r * math.cos(a), -0.055 * math.sqrt(max(0.0, 1 - (r / 0.073) ** 2)) + 0.004, 0.088 + r * math.sin(a), rx=-90 + 30 * math.sin(a) * r / 0.066, ry=0, rz=30 * math.cos(a) * r / 0.066):
            _cuerpo(o, [(0.009, 0), (0.008, 0.02), (0, 0.034)], "vidrio_color", 5, "#8a5ab0" if i % 3 else "#d9bcec", 0)


@sala("caja_hueso", "Caja de hueso con incrustación", "mesa de centro, buró y librero", 180, (0.2, 0.14, 0.08))
def caja_hueso(o):
    o.caja(0.2, 0.14, 0.055, "satinado", "#efe6d0", r=0.003)
    with o.en(0, 0, 0.056):
        o.caja(0.2, 0.14, 0.024, "satinado", "#efe6d0", r=0.003)
    for i in range(6):
        with o.en(-0.075 + i * 0.03, 0.0705, 0.012 if i % 2 else 0.02):
            o.caja(0.018, 0.002, 0.03, "satinado", "#2a1e18")
    with o.en(0, 0, 0.0802):
        o.lamina(0.15, 0.09, "satinado", "#2a1e18"); 
    with o.en(0, 0, 0.0806):
        o.lamina(0.13, 0.07, "satinado", "#efe6d0")


@sala("portarretratos", "Pareja de portarretratos", "librero, consola y escritorio", 160)
def portarretratos(o):
    for x, y, w, h, c, rz in ((-0.06, 0, 0.15, 0.2, "foto_1", 12), (0.09, 0.03, 0.12, 0.16, "foto_2", -14)):
        with o.en(x, y, 0, rz=rz):
            with o.en(0, 0, 0.0, rx=12):
                o.caja(w, 0.014, h, "madera_obj", "ebano" if x < 0 else "olivo", r=0.003)
                _de_pie(o, w * 0.76, h * 0.8, c, 0.0082, h * 0.1)


@sala("difusor_varitas", "Difusor de aroma con varitas", "repisas, baño y recibidor", 220)
def difusor_varitas(o):
    _cuerpo(o, [(0.035, 0), (0.038, 0.004), (0.038, 0.07), (0.014, 0.085), (0.014, 0.1)], "vidrio_color", 10, "#c9883a")
    for i in range(7):
        with o.en(0, 0, 0.02, rz=i * 51, rx=9 + 3 * (i % 2)):
            o.cilindro(0.0015, 0.23, "madera_obj", 4, "#c9a878")


@sala("reloj_mesa", "Reloj de latón para mesa", "escritorio, librero y buró", 200, (0.13, 0.05, 0.14))
def reloj_mesa(o):
    o.caja(0.1, 0.05, 0.012, "madera_obj", "nogal", r=0.003)
    with o.en(0, 0.012, 0.075, rx=90):
        o.cilindro(0.065, 0.024, "laton", 18, bisel=0.004)
    with o.en(0, -0.002, 0.075, rx=-90):
        with o.en(0, 0, 0.0145):
            o.extrusion(circulo(0.056, 18), 0.001, IMP, uv=ATLAS.uv("reloj"))


@sala("tableta_casa", "Tableta de la villa en su base", "consola: luces, clima, música y mayordomo", 100, (0.24, 0.1, 0.17))
def tableta_casa(o):
    o.caja(0.12, 0.1, 0.012, "madera_obj", "nogal", r=0.003)
    with o.en(0, 0.0, 0.008, rx=16):
        o.caja(0.24, 0.009, 0.165, "satinado", "#1c1c1e", r=0.003)
        _de_pie(o, 0.222, 0.148, "p_casa", 0.0052, 0.008)


@sala("lentes_lectura", "Lentes de lectura doblados", "sobre el libro abierto", 240)
def lentes_lectura(o):
    for s in (-1, 1):
        o.tubo([(s * 0.034 + 0.024 * math.cos(a), 0.0, 0.02 + 0.019 * math.sin(a)) for a in [i * PI / 5 for i in range(10)]], 0.0018, "brillo", 4, "#5a3820", cerrado=True)
        o.tubo([(s * 0.058, 0, 0.026), (s * 0.05, -0.012, 0.024), (-s * 0.03, -0.016 - 0.004 * (s + 1), 0.004)], 0.0018, "brillo", 4, "#5a3820")
    o.tubo([(-0.01, 0, 0.024), (0.01, 0, 0.024)], 0.0018, "brillo", 4, "#5a3820")


@sala("escultura_nudo", "Nudo escultórico de madera clara", "mesa de centro y librero", 420)
def escultura_nudo(o):
    p = [((0.05 + 0.028 * math.cos(3 * t)) * math.cos(2 * t), 0.052 * math.sin(3 * t) * 0.8, 0.085 + (0.05 + 0.028 * math.cos(3 * t)) * math.sin(2 * t)) for t in [2 * PI * i / 32 for i in range(32)]]
    o.tubo(p, 0.0145, "madera_obj", 6, "olivo", cerrado=True, suave=180)


# — Plantas de interior con hojas de verdad (sustituyen a las láminas cruzadas cuando se ven de cerca) —
@sala("planta_monstera", "Monstera en maceta de gres", "esquinas con luz de la sala y del balcón", 800)
def planta_monstera(o):
    _maceta(o, 0.21, 0.38, "#d9cfbb")
    for i in range(13):
        L = 0.42 + 0.07 * (i % 5)
        with o.en(0.03 * math.cos(i), 0.03 * math.sin(i), 0.35, rz=i * 137.5):
            a = math.radians(82 - 7 * (i % 5))
            p1 = (0, L * math.cos(a), L * math.sin(a))
            o.tubo([(0, 0, 0), (0, p1[1] * 0.35, p1[2] * 0.6), p1], 0.005, "mate", 3, "#3f6a34", tapas=False)
            w = 0.15 + 0.02 * (i % 3)
            with o.en(*p1, rx=-28 - 6 * (i % 4)):
                pts = [(0, -0.02)]
                for k in range(1, 8):                                          # contorno con las hendiduras de la monstera
                    t = k / 8
                    pts.append((w * math.sin(PI * t) ** 0.7 * (0.62 if k in (3, 5) else 1.0), 0.36 * t - 0.05))
                cont = pts + [(0, 0.31)] + [(-x, y) for x, y in pts[:0:-1]]
                n = len(cont)
                P = [(0, 0.12, -0.012)] + [(x, y, 0.018 * (abs(x) / w) - 0.12 * max(0, y - 0.1)) for x, y in cont]
                T = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
                c = ("#2f6a38", "#3f7f42", "#255a30")[i % 3]
                o.malla(P, T, "comida", c, suave=180); 
    # el envés no se dibuja aparte: el material es de dos caras


@sala("planta_ficus", "Ficus lyrata de 1.7 m en canasta", "esquinas altas de la sala", 900)
def planta_ficus(o):
    _cuerpo(o, [(0.19, 0), (0.22, 0.05), (0.225, 0.32), (0.21, 0.36), (0.2, 0.36), (0.2, 0.3), (0, 0.31)], "mimbre", 14, "#b8925a")
    for s, ax in ((0, 0.04), (2.4, -0.05), (4.4, 0.02)):
        cam = curva([(0.02 * math.cos(s), 0.02 * math.sin(s), 0.3), (ax, 0.05 * math.sin(s), 0.9), (ax * 2.2, 0.08 * math.sin(s), 1.36)], 3)
        o.tubo(cam, 0.011, "madera_obj", 4, "#7a6248", tapas=False)
        for k in range(11):
            p = cam[min(len(cam) - 1, 2 + (k * 5) // 11)]
            with o.en(p[0], p[1], p[2] + 0.02 * (k % 3), rz=k * 137.5 + s * 60):
                _hoja(o, 0.27 + 0.03 * (k % 3), 0.17, 55, ("#3a6e34", "#4c8440", "#2c5a2a")[k % 3], a0=48 - 9 * (k % 4), n=3, tallo=0.03)


@sala("planta_sansevieria", "Sansevieria en maceta negra", "consolas bajas, baño y pasillos", 420)
def planta_sansevieria(o):
    _maceta(o, 0.13, 0.24, "#2c2c2e")
    for i in range(12):
        with o.en(0.05 * math.cos(i * 2.4) * (i / 12), 0.05 * math.sin(i * 2.4), 0.21, rz=i * 137.5):
            _hoja(o, 0.42 + 0.05 * (i % 4), 0.06, 14, ("#4a6a3a", "#5f7f46", "#3a5a34")[i % 3], a0=84 - 2 * (i % 5), n=4)


@sala("planta_palma", "Palma kentia de 1.9 m", "junto a los ventanales", 800)
def planta_palma(o):
    _maceta(o, 0.23, 0.42, "#6a6864", "piedra_obj")
    for i in range(9):
        with o.en(0, 0, 0.38, rz=i * 137.5):
            L, a = 1.15 + 0.12 * (i % 4), math.radians(80 - 4 * (i % 4))
            cam = [(0, L * u * math.cos(a) + 0.5 * u ** 2.4 * 0.5, L * u * math.sin(a) - 0.3 * u ** 3) for u in (0, 0.3, 0.55, 0.78, 1)]
            o.tubo(cam, [0.007, 0.006, 0.005, 0.004, 0.002], "mate", 3, "#5a7a3a", tapas=False)
            for k in range(8):
                u = 0.36 + k * 0.085
                j = min(3, int(u * 4)); t = u * 4 - j
                p = [cam[j][q] * (1 - t) + cam[j + 1][q] * t for q in range(3)]
                for s in (-1, 1):
                    l = 0.34 * math.sin(PI * min(1, 0.25 + k / 9)) + 0.05
                    o.malla([(0, p[1], p[2]), (s * l * 0.5, p[1] + 0.10 * l + 0.02, p[2] + 0.02), (s * l, p[1] + l * 0.55, p[2] - l * 0.34), (s * l * 0.45, p[1] + 0.10 * l - 0.03, p[2] - 0.0)],
                            [(0, 1, 3), (1, 2, 3)], "comida", ("#3f7a38", "#528c44", "#2f6430")[(i + k) % 3], suave=180)
