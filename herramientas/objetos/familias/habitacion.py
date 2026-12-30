# RLR · Isla La Encantada — Ricardo López Reyero
# Familia HABITACIÓN: lo que hace que un cuarto de hotel se vea servido y habitado. Aquí viven el atlas de impresos
# (lo comparte la familia «bano»), las ayudas de modelado y las secciones «puerta» y «recibidor». Las demás:
# habitacion_closet.py, habitacion_cama.py, habitacion_mesa.py (buró, minibar, consola, escritorio, salita) y
# habitacion_terraza.py. Medidas reales en metros; todos los textos, nombres y etiquetas son inventados.
import math

import numpy as np

from lib import PI, Atlas, circulo, color, curva, fuente, mezcla, objeto, rect_redondo, texto_centrado
from telas import _malla_rejilla, anillo, bordado, borla, doblada, enrollada, flecos, grava, lofta, losa, pespunte, ralo, redondo

_RLR = "Ricardo López Reyero"
ATLAS = Atlas("habitacion", lado=2048)
IMP = ATLAS.material
ISLA, ORO, TINTA, HUESO, NOCHE = "ISLA LA ENCANTADA", "#b8975a", "#23323a", "#f4efe2", "#16333c"
CUERO, CUERO_OSC, TEJIDO = "#a8703f", "#4a2f1e", "#c9ab78"


# ── Atlas ───────────────────────────────────────────────────────────────────────────────────────────────────
def volcan(d, x, y, r, c=ORO, g=2):
    """El sello de la isla: círculo con el volcán y dos olas. Se pinta cuatro veces más grande y se achica: así el trazo queda liso."""
    if r < 60:
        from PIL import Image, ImageDraw
        k, m = max(4, int(60 / r) + 1), int(r + g + 2); x0, y0 = int(x) - m, int(y) - m; caja = (x0, y0, x0 + 2 * m, y0 + 2 * m); im = d._image.crop(caja).resize((2 * m * k, 2 * m * k), Image.BICUBIC)
        volcan(ImageDraw.Draw(im), (x - x0) * k, (y - y0) * k, r * k, c, max(1, int(g * k * 0.8))); d._image.paste(im.resize((2 * m, 2 * m), Image.LANCZOS), caja[:2])
        return
    d.ellipse([x - r, y - r, x + r, y + r], outline=c, width=g)
    d.polygon([(x - r * 0.52, y + r * 0.2), (x - r * 0.1, y - r * 0.5), (x + r * 0.1, y - r * 0.5), (x + r * 0.52, y + r * 0.2)], fill=c)
    for k in (0.36, 0.58):
        d.arc([x - r * 0.5, y + r * k - r * 0.12, x, y + r * k + r * 0.12], 180, 360, fill=c, width=g); d.arc([x, y + r * k - r * 0.12, x + r * 0.5, y + r * k + r * 0.12], 0, 180, fill=c, width=g)


def impreso(titulo="", renglones=(), fondo=HUESO, tinta=TINTA, oro=ORO, sello=True, pie=ISLA, marco=True, t=None, estilo="serif_b", cuerpo=None):
    """Pintor de impresos: sello, título, renglones centrados y pie. Los tamaños salen del ancho de la celda."""
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill=fondo)
        m = max(4, int(w * 0.04))
        if marco:
            d.rectangle([m, m, w - m - 1, h - m - 1], outline=oro, width=max(1, w // 160))
        y = h * 0.10
        if sello:
            r = min(w, h) * 0.12
            volcan(d, w / 2, y + r, r, oro, max(1, int(r / 9))); y += 2 * r + h * 0.05
        T = t or max(9, int(w * 0.095))
        for li in titulo.split("|") if titulo else []:
            f = fuente(estilo, T)
            while d.textlength(li, font=f) > w - 3.8 * m and T > 7:
                T -= 1; f = fuente(estilo, T)
            texto_centrado(d, w / 2, y, li, f, tinta); y += T * 1.25
        if titulo:
            d.line([w * 0.36, y + T * 0.2, w * 0.64, y + T * 0.2], fill=oro, width=max(1, w // 200)); y += T * 0.55
        q = cuerpo or max(7, int(w * 0.05)); paso = min(q * 1.5, (h - m - max(6, int(w * 0.034)) * (2.1 if pie else 0.6) - y) / max(1, len(renglones)))
        while q > 6 and (paso < q * 1.12 or any(d.textlength(li.lstrip("#").upper() if li[:1] == "#" else li, font=fuente("sans_b" if li[:1] == "#" else "serif", int(q * (0.85 if li[:1] == "#" else 1)))) > w - 3.4 * m for li in renglones)):
            q -= 0.5
        for li in renglones:
            chico = li.startswith("#")
            f = fuente("sans_b" if chico else "serif", int(q * (0.85 if chico else 1)))
            texto_centrado(d, w / 2, y + (paso * 0.18 if chico else 0), li[1:].upper() if chico else li, f, oro if chico else tinta); y += paso
        if pie:
            f = fuente("sans", max(6, int(w * 0.034)))
            texto_centrado(d, w / 2, h - m - max(6, int(w * 0.034)) * 1.7, pie, f, oro)
    return pinta


def frasco_et(nombre, sub, fondo="#f3efe6", tinta=TINTA):
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill=fondo)
        volcan(d, w / 2, h * 0.2, w * 0.13, ORO, 2)
        L = nombre.split("|"); T = int(w * (0.150 if len(L) == 1 else 0.125)); f = fuente("serif_b", T); G = int(w * 0.095)      # todo cabe en el frente del envase: lo que da la vuelta no se lee
        while max(d.textlength(q, font=f) for q in L) > w * 0.58 and T > 8:
            T -= 1; f = fuente("serif_b", T)
        while d.textlength(sub, font=fuente("cursiva", G)) > w * 0.58 and G > 7:
            G -= 1
        for k, q in enumerate(L):
            texto_centrado(d, w / 2, h * (0.38 if len(L) == 1 else 0.345 + 0.105 * k), q, f, tinta)
        texto_centrado(d, w / 2, h * (0.54 if len(L) == 1 else 0.57), sub, fuente("cursiva", G), tinta)
        d.line([w * 0.3, h * 0.69, w * 0.7, h * 0.69], fill=ORO, width=1)
        texto_centrado(d, w / 2, h * 0.76, "ISLA LA", fuente("sans", int(w * 0.07)), tinta); texto_centrado(d, w / 2, h * 0.84, "ENCANTADA", fuente("sans", int(w * 0.07)), tinta)
    return pinta


def paisaje(k=0, titulo="", sub=""):
    """Foto pintada de la isla (portadas, postales, fotos, pantallas): cielo, volcán, mar y playa según `k`."""
    cielos = [("#2f86b8", "#cfe9ee"), ("#3a2f5c", "#f5a45c"), ("#8fc3cf", "#f7e9cf"), ("#0f2036", "#3f6c86")]

    def pinta(d, w, h):
        from PIL import Image
        a, b = (np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float) for c in cielos[k % 4])
        Y, X = np.mgrid[0:h, 0:w]; X = X / w; Y = Y / h
        im = a * (1 - np.clip(Y / 0.5, 0, 1))[..., None] + b * np.clip(Y / 0.5, 0, 1)[..., None]
        cx = (0.62, 0.35, 0.5, 0.7)[k % 4]
        sol = np.hypot((X - (1 - cx)) * w / h, Y - 0.24) < 0.06
        im[sol] = (255, 244, 214)
        cono = 0.20 + np.maximum(0, np.abs(X - cx) - 0.05) * 0.9 + 0.012 * np.sin(X * 60)
        m = (Y > cono) & (Y < 0.5); im[m] = np.array([58, 92, 84]) * 0.5 + b * 0.35
        m = (Y > cono + 0.02) & (Y < 0.5) & (X > cx + 0.03); im[m] = im[m] * 0.8
        mar = Y >= 0.5
        t = np.clip((Y - 0.5) / 0.3, 0, 1)[..., None]
        agua = np.array([18, 92, 122.]) * (1 - t) + np.array([92, 206, 200.]) * t
        agua = agua + (np.sin(Y * 210 + np.sin(X * 14) * 3) > 0.72)[..., None] * 34
        im = np.where(mar[..., None], agua, im)
        playa = Y > 0.80 + 0.05 * np.sin(X * 4 + k)
        im[playa] = (236, 217, 178); im[playa & (Y < 0.825 + 0.05 * np.sin(X * 4 + k))] = (250, 250, 246)
        d._image.paste(Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)), (0, 0))
        if k % 2 == 0:                                              # palma en primer plano
            x0 = w * 0.16
            d.line([(x0, h * 0.95), (x0 + w * 0.03, h * 0.7), (x0 + w * 0.09, h * 0.42)], fill="#4a3526", width=max(2, w // 60))
            for g in range(8):
                g_ = -PI + PI * 1.15 * g / 7; L = w * 0.17
                p = [(x0 + w * 0.09 + math.cos(g_) * L * q, h * 0.42 + math.sin(g_) * L * q * 0.7 + (q ** 2) * L * 0.55) for q in (0, 0.35, 0.7, 1)]
                d.line(p, fill="#22492c", width=max(2, w // 45))
        if titulo:
            T = int(w * 0.135); f = fuente("serif_b", T)
            while d.textlength(titulo, font=f) > w * 0.9:
                T -= 1; f = fuente("serif_b", T)
            texto_centrado(d, w / 2, h * 0.05, titulo, f, "#ffffff")
        if sub:
            texto_centrado(d, w / 2, h * 0.9, sub, fuente("sans_b", max(7, int(w * 0.045))), "#23323a")
    return pinta


def _digito(n):
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill="#1d1a17")
        texto_centrado(d, w / 2, h * 0.08, n, fuente("serif_b", int(h * 0.70)), "#e6c98c")
    return pinta


def _teclado(fondo, tecla, tinta, filas, cols, letras=None):
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill=fondo)
        a, b = w / cols, h / filas
        for i in range(filas):
            for j in range(cols):
                d.rounded_rectangle([j * a + a * 0.1, i * b + b * 0.12, (j + 1) * a - a * 0.1, (i + 1) * b - b * 0.12], max(2, int(min(a, b) * 0.18)), fill=tecla)
                if letras:
                    k = i * cols + j
                    if k < len(letras):
                        T = int(min(a, b) * (0.44 if len(letras[k]) < 2 else 0.28)); texto_centrado(d, (j + 0.5) * a, i * b + b * (0.24 if len(letras[k]) < 2 else 0.33), letras[k], fuente("sans_b", T), tinta)
    return pinta


def _tableta(d, w, h):
    paisaje(2)(d, w, h)
    d.rectangle([0, 0, w, h * 0.16], fill="#10282f")
    d.text((w * 0.04, h * 0.045), "Isla La Encantada", font=fuente("serif_b", int(h * 0.08)), fill="#e8d5a8")
    for i, t in enumerate(("Cortinas", "Luz", "Clima 23°", "Comer", "Spa", "Mi carrito")):
        x, y = w * 0.05 + (i % 3) * w * 0.31, h * 0.30 + (i // 3) * h * 0.33
        d.rounded_rectangle([x, y, x + w * 0.28, y + h * 0.27], 8, fill="#f7f3ea")
        d.ellipse([x + w * 0.115, y + h * 0.04, x + w * 0.165, y + h * 0.12], fill=("#c98a3a", "#e0b040", "#3a9aa0", "#c4643f", "#6f8a6a", "#24424e")[i])
        texto_centrado(d, x + w * 0.14, y + h * 0.155, t, fuente("sans_b", int(h * 0.055)), "#23323a")


def _laptop(d, w, h):
    paisaje(1)(d, w, h)
    d.rounded_rectangle([w * 0.18, h * 0.14, w * 0.82, h * 0.86], 6, fill="#fbfaf6"); d.rectangle([w * 0.18, h * 0.14, w * 0.82, h * 0.23], fill="#dfe3e4")
    for i in range(9):
        d.line([w * 0.23, h * (0.32 + i * 0.055), w * (0.77 - 0.09 * ((i * 7) % 4)), h * (0.32 + i * 0.055)], fill="#6d777b" if i else "#23323a", width=2 if i else 4)


def _reloj_d(d, w, h):
    d.rectangle([0, 0, w, h], fill="#0b0f10"); texto_centrado(d, w / 2, h * 0.10, "7:42", fuente("sans_b", int(h * 0.60)), "#f2e7c9")
    texto_centrado(d, w / 2, h * 0.74, "domingo · 27°", fuente("sans", int(h * 0.15)), "#8fb8b8")


def _diario(d, w, h):
    d.rectangle([0, 0, w, h], fill="#eee9dd")
    texto_centrado(d, w / 2, h * 0.02, "El Faro", fuente("serif_b", int(w * 0.15)), "#1c1c1c")
    d.line([w * 0.04, h * 0.155, w * 0.96, h * 0.155], fill="#1c1c1c", width=2); texto_centrado(d, w / 2, h * 0.163, "Diario de Isla La Encantada · edición de la mañana", fuente("serif", int(w * 0.034)), "#333333")
    from PIL import Image, ImageDraw
    f = Image.new("RGB", (int(w * 0.6), int(h * 0.28))); paisaje(0)(ImageDraw.Draw(f), *f.size); d._image.paste(f, (int(w * 0.04), int(h * 0.30)))
    T = int(w * 0.058)
    while d.textlength("Hoy, mar en calma y luna llena", font=fuente("serif_b", T)) > w * 0.92:
        T -= 1
    d.text((w * 0.04, h * 0.215), "Hoy, mar en calma y luna llena", font=fuente("serif_b", T), fill="#1c1c1c")
    for x0, y0, n in ((0.67, 0.31, 14), (0.04, 0.61, 18), (0.36, 0.61, 18), (0.67, 0.61, 18)):
        for i in range(n):
            y = h * (y0 + i * 0.019)
            if y < h * 0.97:
                d.line([w * x0, y, w * (x0 + 0.29 - 0.05 * ((i * 5) % 3 == 0)), y], fill="#8b877c", width=1)


def nitido(pinta, k=3):
    """Pinta la celda `k` veces más grande y la achica: líneas y dibujos sin dientes."""
    def f(d, w, h):
        from PIL import Image, ImageDraw
        im = Image.new("RGB", (w * k, h * k)); pinta(ImageDraw.Draw(im), w * k, h * k); d._image.paste(im.resize((w, h), Image.LANCZOS), (0, 0))
    return f


def _mapa(d, w, h):
    """El mapa que se lleva en la bolsa: bajos del arrecife, playa, selva punteada, cráter con sus curvas, vereda, rosa de los vientos y dobleces."""
    d.rectangle([0, 0, w, h], fill="#a9d3d6")
    for e, t in ((1.30, "#b9dcdc"), (1.18, "#c8e5e1"), (1.08, "#d9eeea")):      # el agua clarea hacia la playa
        d.polygon([(w * (0.5 + e * (0.36 + 0.05 * math.sin(3 * a) + 0.03 * math.cos(5 * a)) * math.cos(a)), h * (0.54 + e * (0.32 + 0.05 * math.cos(2 * a)) * math.sin(a))) for a in np.linspace(0, 2 * PI, 90)], fill=t)
    pts = [(w * (0.5 + (0.36 + 0.05 * math.sin(3 * a) + 0.03 * math.cos(5 * a)) * math.cos(a)), h * (0.54 + (0.32 + 0.05 * math.cos(2 * a)) * math.sin(a))) for a in np.linspace(0, 2 * PI, 120)]
    d.polygon(pts, fill="#efe2bf", outline="#b8975a"); c = [(w * 0.5 + (x - w * 0.5) * 0.82, h * 0.54 + (y - h * 0.54) * 0.82) for x, y in pts]
    d.polygon(c, fill="#bcd0a0")
    g = np.random.default_rng(12)
    for _ in range(420):                                           # copas de árboles
        a, q = g.uniform(0, 2 * PI), 0.78 * math.sqrt(g.uniform(0.05, 1)); i = int(a / (2 * PI) * 119); x, y, r = w * 0.5 + (pts[i][0] - w * 0.5) * q, h * 0.54 + (pts[i][1] - h * 0.54) * q, w * g.uniform(0.004, 0.009)
        d.ellipse([x - r, y - r, x + r, y + r], fill=("#a3bd86", "#93b07a", "#b0c894", "#86a56e")[g.integers(4)])
    for q, t in ((0.085, "#a79a7e"), (0.070, "#998c72"), (0.054, "#8a7d66"), (0.040, "#7b6f5b")):      # curvas de nivel del volcán
        d.polygon([(w * (0.52 + q * (1 + 0.09 * math.sin(4 * a + q * 40)) * math.cos(a)), h * (0.488 + 1.22 * q * (1 + 0.08 * math.cos(3 * a)) * math.sin(a))) for a in np.linspace(0, 2 * PI, 60)], fill=t, outline="#6d6250")
    d.ellipse([w * 0.494, h * 0.455, w * 0.546, h * 0.522], fill="#5fb0b4", outline="#e6dcc0")
    d.line(c + [c[0]], fill="#fbf6e6", width=max(1, w // 260))
    q = [(0.28, 0.5), (0.36, 0.72), (0.62, 0.74), (0.72, 0.5), (0.5, 0.3)]
    for (x0, y0), (x1, y1) in zip(q, q[1:] + q[:1]):               # vereda punteada entre los cinco números
        for t in np.linspace(0.06, 0.94, 17):
            k = 1 + 0.16 * math.sin(PI * t); x, y = 0.5 + (x0 + (x1 - x0) * t - 0.5) * k, 0.52 + (y0 + (y1 - y0) * t + 0.018 * math.sin(t * 9 + x0 * 20) - 0.52) * k
            d.ellipse([w * x - w * 0.0022, h * y - w * 0.0022, w * x + w * 0.0022, h * y + w * 0.0022], fill="#8a5a34")
    x, y, r = w * 0.90, h * 0.82, w * 0.045                        # rosa de los vientos
    for k in range(8):
        a, l = k * PI / 4 - PI / 2, r * (1 if k % 2 == 0 else 0.55)
        for s in (-1, 1):
            d.polygon([(x, y), (x + l * math.cos(a), y + l * math.sin(a)), (x + r * 0.20 * math.cos(a + s * 0.6), y + r * 0.20 * math.sin(a + s * 0.6))], fill="#16333c" if s > 0 else "#e8d5a8")
    texto_centrado(d, x, y - r * 1.62, "N", fuente("serif_b", int(w * 0.026)), "#16333c")
    for x, y, r in ((0.10, 0.36, 0.020), (0.15, 0.84, 0.026), (0.90, 0.33, 0.017)):      # velitas
        x, y, r = w * x, h * y, w * r; d.polygon([(x - r, y), (x + r, y), (x + r * 0.6, y + r * 0.35), (x - r * 0.6, y + r * 0.35)], fill="#8a5a34"); d.polygon([(x - r * 0.1, y - r * 0.12), (x - r * 0.1, y - r * 1.5), (x + r * 0.85, y - r * 0.12)], fill="#fdfaf2"); d.polygon([(x - r * 0.2, y - r * 0.12), (x - r * 0.2, y - r * 1.2), (x - r * 0.8, y - r * 0.12)], fill="#f0dca8")
    for i, (x, y) in enumerate(((0.28, 0.5), (0.36, 0.72), (0.62, 0.74), (0.72, 0.5), (0.5, 0.3))):
        r = w * 0.018; d.ellipse([w * x - r, h * y - r, w * x + r, h * y + r], fill="#c4643f", outline="#fbf6e6", width=max(1, w // 400)); texto_centrado(d, w * x, h * y - r * 0.86, str(i + 1), fuente("sans_b", int(w * 0.0235)), "#ffffff")
    texto_centrado(d, w / 2, h * 0.045, "Isla La Encantada", fuente("serif_b", int(w * 0.068)), "#16333c")
    m = w * 0.018; d.rectangle([m, m, w - m, h - m], outline="#16333c", width=max(1, w // 400))
    from PIL import Image, ImageDraw                               # dobleces: una raya clara y su sombra
    v = Image.new("RGBA", d._image.size, (0, 0, 0, 0)); e = ImageDraw.Draw(v); q = max(1, w // 330)
    for u in (0.25, 0.5, 0.75):
        e.line([w * u - q, 0, w * u - q, h], fill=(255, 255, 255, 62), width=q); e.line([w * u + q, 0, w * u + q, h], fill=(60, 80, 80, 44), width=q)
    e.line([0, h * 0.5 - q, w, h * 0.5 - q], fill=(255, 255, 255, 62), width=q); e.line([0, h * 0.5 + q, w, h * 0.5 + q], fill=(60, 80, 80, 44), width=q)
    d._image.paste(Image.alpha_composite(d._image.convert("RGBA"), v).convert("RGB"), (0, 0))


def _partitura_lomo(cols):
    def pinta(d, w, h):
        a = w / len(cols)
        for i, (c, t) in enumerate(cols):
            d.rectangle([i * a, 0, (i + 1) * a, h], fill=c); d.rectangle([i * a + a * 0.2, h * 0.1, (i + 1) * a - a * 0.2, h * 0.12], fill=t); d.rectangle([i * a + a * 0.35, h * 0.2, i * a + a * 0.65, h * 0.75], fill=t)
    return pinta


C = ATLAS.celda
for _n in "0123456789":
    C("n" + _n, 64, 88, _digito(_n))
C("no_molestar", 110, 300, impreso("Shhh…|estamos|soñando", ("por favor,", "no molestar"), NOCHE, "#f1e6cc", t=18, cuerpo=12))
C("arreglar", 110, 300, impreso("Estamos|en la|playa", ("por favor,", "arreglar", "el cuarto"), "#e9d9b6", TINTA, "#a8602c", t=18, cuerpo=12))
C("tarjeta", 190, 120, impreso("Isla La Encantada", ("acerca tu llave",), NOCHE, "#f1e6cc", pie="", t=17, cuerpo=11))
C("bienvenida", 220, 300, impreso("Bienvenidos|a casa", ("Su cuarto los esperaba.", "El mar está a treinta pasos", "y la cena se sirve", "cuando ustedes digan.", "", "Con cariño,", "la gente de la isla"), t=23, cuerpo=12.5, pie=""))
C("menu_almohadas", 180, 250, impreso("Menú de|almohadas", ("#pluma de ganso", "suave y alta", "#lino y lavanda", "para dormir ya", "#cervical", "firme", "#marque el 7", ""), "#efe6d2", t=18, cuerpo=11, pie=""))
C("carta_minibar", 180, 300, impreso("Minibar", ("#con cortesía de la casa", "Café de altura y tés", "Agua de manantial", "Frutas de temporada", "#para antojarse", "Cacao de la isla", "Nueces con sal de mar", "Plátano con limón", "#para brindar", "Mezcal Volcán Dormido", "Ron Arrecife", "Ginebra Laguna Clara"), t=20, cuerpo=10, pie=""))
C("lista_lavado", 180, 250, impreso("Lavandería", ("Camisa ........ 1  2  3", "Vestido ....... 1  2  3", "Pantalón ...... 1  2  3", "Lino .............. 1  2  3", "Traje de baño  1  2  3", "", "lista en cuatro horas"), "#ffffff", t=20, cuerpo=11))
C("bolsa_lavado", 200, 160, impreso("lavandería", (), "#efe8d8", TINTA, TINTA, pie="", marco=False, t=24, estilo="cursiva"))
C("bolsa_compras", 200, 260, impreso("La Tiendita", ("cosas bonitas de la isla",), "#f3e6d2", "#c4643f", "#c4643f", t=26, cuerpo=12))
C("diario", 300, 400, _diario)
C("guia", 220, 300, impreso("Guía del|huésped", ("Todo lo que puede", "hacer hoy y lo que", "no tiene que hacer"), NOCHE, "#f1e6cc", t=26, cuerpo=13))
C("hoja_carta", 210, 300, impreso("", (), "#fbf8f0", pie=ISLA, marco=False))
C("sobre", 220, 120, impreso("", (), "#f6f0e0", marco=False, pie=""))
C("cuaderno_l", 180, 250, impreso("Bitácora|de viaje", (), "#c4643f", "#f6ead2", "#f0cf96", t=22))
C("mapa", 400, 300, nitido(_mapa))
C("revista_a", 210, 280, paisaje(0, "ORILLA", "La vida lenta · núm. 12"))
C("revista_b", 210, 280, paisaje(1, "MAREA ALTA", "Atardeceres para perderse"))
C("revista_c", 210, 280, paisaje(2, "Mesa & Mar", "Doce cocinas de la isla"))
C("libro_mar", 240, 300, impreso("El arrecife|encantado", ("fotografías",), "#1f7f86", "#f6f0e0", "#f0dca8", t=28, cuerpo=13))
C("libro_arq", 240, 300, impreso("Casas que|miran al mar", ("arquitectura tropical",), "#efe7d6", TINTA, "#c4643f", t=26, cuerpo=13))
C("libro_flora", 240, 300, impreso("Jardines|del volcán", ("plantas y pájaros",), "#3f5a3c", "#f3ead2", "#d9c07a", t=28, cuerpo=13))
C("novela_a", 150, 220, impreso("La isla que|no estaba", ("novela",), "#d8573a", "#fdf3df", "#fdf3df", t=18, cuerpo=11, pie=""))
C("novela_b", 150, 220, impreso("Cartas al|faro", ("novela",), "#24506a", "#f2e8cf", "#e5c680", t=18, cuerpo=11, pie=""))
C("novela_c", 150, 220, impreso("Sal, limón|y luna", ("cuentos",), "#e8c25a", "#3a2a18", "#a8461e", t=18, cuerpo=11, pie=""))
C("postal_a", 170, 115, paisaje(0, "", "")); C("postal_b", 170, 115, paisaje(1)); C("postal_c", 170, 115, paisaje(3))
C("foto_a", 150, 200, paisaje(2)); C("foto_b", 150, 200, paisaje(1))
C("tableta", 300, 210, _tableta); C("laptop", 300, 190, _laptop); C("reloj", 160, 84, _reloj_d)
C("teclas", 260, 110, _teclado("#c9ccce", "#26282a", "#e8e8e8", 5, 13))
C("telefono", 96, 128, _teclado("#1c1e20", "#eceae4", "#23323a", 5, 3, ["1", "2", "3", "4", "5", "6", "7", "8", "9", "*", "0", "#", "SOS", "BAR", "SPA"]))
C("botones", 60, 170, _teclado("#1b1d1f", "#3c4246", "#f0f0f0", 8, 3, ["◦", "", "", "1", "2", "3", "4", "5", "6", "7", "8", "9", "+", "", "+", "-", "", "-"]))
C("papel_liso", 40, 40, impreso("", (), "#f7f3e8", sello=False, marco=False, pie=""))
C("paginas", 220, 150, lambda d, w, h: (d.rectangle([0, 0, w, h], fill="#f6f0e1"), [d.line([w * (0.06 + 0.5 * q), h * (0.12 + i * 0.055), w * (0.44 + 0.5 * q - 0.12 * ((i * 7 + q) % 5 == 0)), h * (0.12 + i * 0.055)], fill="#77736a", width=1) for q in (0, 1) for i in range(15)]))
for _k, (_a, _b, _f, _t) in {
    "champu": ("Champú", "flor de sal", "#f3efe6", TINTA), "acond": ("Bálsamo", "coco y neroli", "#e6ece6", TINTA), "gel": ("Gel|de baño", "vetiver y lima", "#dfe9ea", TINTA),
    "crema": ("Crema|corporal", "cacao y mango", "#f0e2cf", TINTA), "jabon_l": ("Jabón|de manos", "hoja de limón", "#eef0dc", TINTA), "sales": ("Sales|de mar", "lavanda isleña", "#e8e2ee", TINTA),
    "aceite_c": ("Aceite", "coco y romero", "#f3e8cc", TINTA), "bloqueador": ("Sol|amable", "protector FPS 50", "#f6c86a", "#7a3a12"), "bruma": ("Bruma", "para almohada", "#dfe6ef", TINTA), "repelente": ("Noche|sin zum", "citronela", "#cfe0c0", TINTA),
}.items():
    C("et_" + _k, 120, 150, frasco_et(_a, _b, _f, _t))
for _k, (_a, _b, _f, _t) in {
    "platano": ("Plátano|macho", "sal y limón", "#f0c94a", "#4a2a10"), "nuez": ("Nuez|y miel", "tostada en leña", "#a8643a", "#fbeed2"), "cacao": ("Cacao 70 %", "sal de mar", "#3a2018", "#e9c98a"),
    "galleta": ("Galletas", "de coco", "#e8efe6", "#2f5a4a"), "yuca": ("Yuca|crujiente", "chile y piña", "#d8573a", "#fdf0d8"), "mango": ("Mango|seco", "del huerto", "#ee8f2a", "#4a1f08"),
    "te_verde": ("Té verde", "hoja entera", "#7fa06a", "#fbf6e6"), "te_negro": ("Té negro", "vainilla", "#5a2f2a", "#f3e0c0"), "manzanilla": ("Manzanilla", "y miel", "#e8c65a", "#4a3a10"),
    "agua_coco": ("Agua|de coco", "bien fría", "#e6f1ee", "#2a6a5a"), "quina": ("Tónica", "de quina", "#24424e", "#e9d9b0"), "refresco": ("Tamarindo", "con gas", "#b9512f", "#fdf0d8"),
}.items():
    C("sn_" + _k, 110, 140, frasco_et(_a, _b, _f, _t))
C("lomos", 200, 160, _partitura_lomo([("#1f7f86", "#f0dca8"), ("#efe7d6", "#c4643f"), ("#3f5a3c", "#d9c07a"), ("#d8573a", "#fdf3df"), ("#24506a", "#e5c680")]))
for _k, (_a, _b, _f, _t) in {"mezcal": ("Volcán|Dormido", "mezcal joven", "#efe6d0", "#3a2a18"), "ron": ("Arrecife", "ron añejo", "#24302f", "#ecd6a0"), "ginebra": ("Laguna|Clara", "ginebra seca", "#f4f6f2", "#1f5f68")}.items():
    C("et_" + _k, 180, 200, frasco_et(_a, _b, _f, _t))
C("tes", 230, 136, impreso("Infusiones", ("del huerto de la isla",), "#efe6d2", TINTA, pie="", t=26, cuerpo=14))


def _faja_menta(d, w, h):
    """Lo impreso en la pasta de dientes: se lee a lo largo del tubo."""
    d.rectangle([0, 0, w, h], fill="#e6f2ee"); d.rectangle([0, h * 0.90, w, h], fill="#1f7f86"); volcan(d, h * 0.42, h * 0.45, h * 0.27, "#1f7f86", 2)
    d.text((h * 0.86, h * 0.20), "Menta marina", font=fuente("serif_b", int(h * 0.235)), fill="#1f5f68"); d.text((h * 0.88, h * 0.55), "pasta de dientes", font=fuente("cursiva", int(h * 0.19)), fill="#3f7a78")


C("et_pasta", 250, 90, _faja_menta)
C("et_perfume", 112, 120, impreso("Bruma|de coral", (), "#f6f1e6", t=17, pie=""))
C("et_vela", 160, 200, frasco_et("Brisa tibia", "higo y sal", "#f1ebdf", TINTA))
C("et_difusor", 130, 170, frasco_et("Selva", "cedro y lluvia", "#eef0e4", "#2f4a34"))


# Bolsitas y latas del minibar: sello, nombre grande y, abajo, el dibujo de lo que traen
def _golosina(nombre, sub, fondo, tinta, dibujo, peso="45 g"):
    osc = lambda c, k: tuple(int(int(c[i:i + 2], 16) * k) for i in (1, 3, 5))

    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill=fondo); t_ = np.linspace(0, 1, 40)
        for y, a, f, k in ((0.60, 0.030, 1, 0.86), (0.68, 0.035, 3, 0.72)):
            d.polygon([(0, h)] + [(w * t, h * (y + a * math.sin(t * 6.5 + f))) for t in t_] + [(w, h)], fill=osc(fondo, k))
        volcan(d, w / 2, h * 0.115, w * 0.075, tinta, max(1, w // 170)); L = nombre.split("|"); T = int(w * 0.150)
        while max(d.textlength(q, font=fuente("serif_b", T)) for q in L) > w * 0.60:
            T -= 1
        y = h * 0.205
        for q in L:
            texto_centrado(d, w / 2, y, q, fuente("serif_b", T), tinta); y += T * 1.08
        texto_centrado(d, w / 2, y + h * 0.012, sub, fuente("cursiva", int(w * 0.080)), tinta); dibujo(d, w, h); texto_centrado(d, w / 2, h * 0.930, peso, fuente("sans", int(w * 0.050)), tinta)
    return nitido(pinta)


def _rueda(d, x, y, r, orilla, carne, centro, gajos=0):
    d.ellipse([x - r, y - r, x + r, y + r], fill=orilla); q = r * 0.87; d.ellipse([x - q, y - q, x + q, y + q], fill=carne)
    for k in range(gajos):
        a = 2 * PI * k / gajos; d.line([(x, y), (x + q * math.cos(a), y + q * math.sin(a))], fill=orilla, width=max(1, int(r * 0.06)))
    if not gajos:
        q = r * 0.20; d.ellipse([x - q, y - q, x + q, y + q], fill=centro)


def _dib_platano(d, w, h):
    for x, y, r in ((0.27, 0.80, 0.115), (0.50, 0.74, 0.125), (0.72, 0.81, 0.110), (0.44, 0.86, 0.105)):
        x, y, r = w * x, h * y, w * r; _rueda(d, x, y, r, "#b9822c", "#f7dc7c", "#eec257")
        for k in range(3):
            a = 2 * PI * k / 3 + x; d.line([(x + r * 0.10 * math.cos(a), y + r * 0.10 * math.sin(a)), (x + r * 0.34 * math.cos(a), y + r * 0.34 * math.sin(a))], fill="#7a4f1c", width=max(1, int(r * 0.07)))
    _rueda(d, w * 0.66, h * 0.70, w * 0.070, "#5c8f34", "#cfe39a", "#ffffff", 8)


def _dib_nuez(d, w, h):
    for x, y, a in ((0.28, 0.79, 0.5), (0.50, 0.73, -0.4), (0.72, 0.80, 0.9), (0.42, 0.86, -0.9), (0.60, 0.86, 0.2)):
        E = lambda u, v: (w * x + w * (0.105 * u * math.cos(a) - 0.062 * v * math.sin(a)), h * y + w * (0.105 * u * math.sin(a) + 0.062 * v * math.cos(a))); Q = np.linspace(0, 2 * PI, 40)
        d.polygon([E(math.cos(q), math.sin(q)) for q in Q], fill="#6a3a1c"); d.polygon([E(0.88 * math.cos(q), 0.88 * math.sin(q)) for q in Q], fill="#d79a58")
        for s in (-0.45, 0, 0.45):
            d.line([E(u, s * (1 - u * u)) for u in np.linspace(-0.75, 0.75, 9)], fill="#a96a32", width=max(1, w // 150))
    d.polygon([(w * 0.86, h * 0.60), (w * 0.90, h * 0.68), (w * 0.86, h * 0.72), (w * 0.82, h * 0.68)], fill="#f4b53a")


def _dib_yuca(d, w, h):
    for x, y, a in ((0.24, 0.80, 1.2), (0.38, 0.77, 1.75), (0.52, 0.78, 1.35), (0.66, 0.79, 1.9), (0.45, 0.85, 0.25), (0.62, 0.86, -0.2)):
        L, g = w * 0.150, w * 0.030; R = lambda u, v: (w * x + u * math.cos(a) - v * math.sin(a), h * y + u * math.sin(a) + v * math.cos(a))
        d.polygon([R(-L, -g), R(L, -g), R(L, g), R(-L, g)], fill="#c98a34"); d.polygon([R(-L, -g), R(L, -g), R(L, g * 0.35), R(-L, g * 0.35)], fill="#f3d58c")
    for x, y, s in ((0.80, 0.70, 1), (0.16, 0.71, -1)):            # chilito
        d.polygon([(w * (x + s * 0.09 * t), h * (y + 0.075 * t ** 1.5)) for t in np.linspace(0, 1, 12)] + [(w * (x - 0.030 + s * 0.09 * t), h * (y + 0.010 + 0.070 * t ** 1.3)) for t in np.linspace(1, 0, 12)], fill="#a81f1a"); d.line([(w * (x - 0.012), h * y), (w * (x - 0.02 * s), h * (y - 0.028))], fill="#4f7a34", width=max(1, w // 90))


def _dib_mango(d, w, h):
    for q, c in (((0.30, 0.665, 0.62, 0.875), "#d8502a"), ((0.33, 0.69, 0.62, 0.87), "#f3a02c"), ((0.40, 0.71, 0.56, 0.80), "#f8c04a")):
        d.ellipse([w * q[0], h * q[1], w * q[2], h * q[3]], fill=c)
    d.polygon([(w * 0.46, h * 0.672), (w * 0.60, h * 0.615), (w * 0.69, h * 0.64), (w * 0.57, h * 0.675)], fill="#4f7f38")
    for x, y, a in ((0.72, 0.80, 0.9), (0.80, 0.83, 1.3), (0.24, 0.83, 2.1)):
        for c, g, e in (("#e87a1c", 0.042, 0.0), ("#f6a838", 0.020, -0.006)):
            d.line([(w * (x + e + 0.16 * (t - 0.5) * math.cos(a) + 0.02 * math.sin(t * 5)), h * (y + 0.12 * (t - 0.5) * math.sin(a))) for t in np.linspace(0, 1, 12)], fill=c, width=max(1, int(w * g)))


def _dib_coco(d, w, h):
    for x, y, r in ((0.40, 0.765, 0.150), (0.64, 0.825, 0.115)):
        _rueda(d, w * x, h * y, w * r, "#7a4f2c", "#fffdf6", "#ffffff"); q = w * r * 0.60; d.ellipse([w * x - q, h * y - q, w * x + q, h * y + q], fill="#dff0ec")
    d.polygon([(w * (0.60 + 0.26 * t), h * (0.70 - 0.07 * math.sin(PI * t) - 0.03 * t)) for t in np.linspace(0, 1, 12)] + [(w * (0.60 + 0.26 * t), h * (0.70 + 0.02 * math.sin(PI * t) - 0.03 * t)) for t in np.linspace(1, 0, 12)], fill="#4f8a5a")


def _dib_quina(d, w, h):
    for x, y, a in ((0.38, 0.80, -0.9), (0.56, 0.76, -1.9), (0.62, 0.86, -0.4)):
        R = lambda t, e: (w * x + w * (0.30 * (t - 0.5) * math.cos(a) - 0.055 * e * math.sin(PI * t) * math.sin(a)), h * y + w * (0.30 * (t - 0.5) * math.sin(a) + 0.055 * e * math.sin(PI * t) * math.cos(a)))
        d.polygon([R(t, 1) for t in np.linspace(0, 1, 16)] + [R(t, -1) for t in np.linspace(1, 0, 16)], fill="#5f9a72"); d.line([R(0, 0), R(1, 0)], fill="#cfe0b0", width=max(1, w // 130))
    for k in range(16):
        x, y, r = w * (0.18 + 0.66 * ((k * 0.618) % 1)), h * (0.66 + 0.24 * ((k * 0.383) % 1)), w * (0.008 + 0.005 * (k % 3)); d.ellipse([x - r, y - r, x + r, y + r], outline="#e9d9b0", width=max(1, w // 260))


def _dib_tamarindo(d, w, h):
    for x, y, a in ((0.36, 0.77, 0.5), (0.62, 0.79, -0.7), (0.48, 0.87, 0.05)):
        for k in range(-2, 3):
            t = k * 0.070; r = w * (0.050 if abs(k) < 2 else 0.040); X, Y = w * (x + t * math.cos(a)), h * y + w * (t * math.sin(a) + 2.8 * t * t); d.ellipse([X - r, Y - r * 0.86, X + r, Y + r * 0.86], fill="#e0a868"); d.ellipse([X - r * 0.84, Y - r * 0.70, X + r * 0.84, Y + r * 0.70], fill="#7a441f"); d.ellipse([X - r * 0.62, Y - r * 0.58, X + r * 0.30, Y + r * 0.02], fill="#b4733c")


for _k, _a in {
    "platano": ("Plátano|macho", "sal y limón", "#f0c94a", "#4a2a10", _dib_platano), "nuez": ("Nuez|y miel", "tostada en leña", "#a8643a", "#fbeed2", _dib_nuez),
    "yuca": ("Yuca|crujiente", "chile y piña", "#d8573a", "#fdf0d8", _dib_yuca), "mango": ("Mango|seco", "del huerto", "#ee8f2a", "#4a1f08", _dib_mango),
}.items():
    C("bt_" + _k, 200, 240, _golosina(*_a))
for _k, _a in {"coco": ("Agua|de coco", "bien fría", "#e6f1ee", "#2a6a5a", _dib_coco), "quina": ("Tónica", "de quina", "#24424e", "#e9d9b0", _dib_quina), "tamarindo": ("Tamarindo", "con gas", "#b9512f", "#fdf0d8", _dib_tamarindo)}.items():
    C("lt_" + _k, 190, 240, _golosina(*_a, peso="355 ml"))


def _tejuelo(txt, fondo, oro):
    """Título del lomo de un libro, a lo largo, entre dos filetes."""
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill=fondo); T = int(h * 0.60)
        while d.textlength(txt, font=fuente("serif_b", T)) > w * 0.90:
            T -= 1
        texto_centrado(d, w / 2, (h - T * 1.22) / 2, txt, fuente("serif_b", T), oro)
        for y in (0.06, 0.94):
            d.line([0, h * y, w, h * y], fill=oro, width=max(1, int(h * 0.035)))
    return nitido(pinta)


for _i, _a in enumerate((("El arrecife encantado", "#123f44", "#f0dca8"), ("Casas que miran al mar", "#8a4a2a", "#f6e8cc"), ("Jardines del volcán", "#22361f", "#e6cf8a"), ("La isla que no estaba", "#6e2414", "#f6dfb0"),
                         ("Cartas al faro", "#122c3c", "#e9d08a"), ("Sal, limón y luna", "#6a3a1a", "#fbecc0"), ("Bitácora de viaje", "#3c2119", "#e6c98a"))):
    C(f"tejuelo_{_i}", 230, 30, _tejuelo(*_a))


def _pantalla(d, w, h):
    """El teléfono dormido: la hora sobre la noche de la isla y un recado del cuarto."""
    paisaje(3)(d, w, h); texto_centrado(d, w / 2, h * 0.052, "7:42", fuente("sans_b", int(w * 0.23)), "#fdf6e4"); texto_centrado(d, w / 2, h * 0.020, "domingo", fuente("sans", int(w * 0.085)), "#dfe9ea")
    d.rounded_rectangle([w * 0.07, h * 0.60, w * 0.93, h * 0.73], int(w * 0.06), fill="#e9efee"); d.ellipse([w * 0.12, h * 0.635, w * 0.24, h * 0.635 + w * 0.12], fill="#c98a3a")
    d.text((w * 0.29, h * 0.622), "Su desayuno", font=fuente("sans_b", int(w * 0.078)), fill="#23323a"); d.text((w * 0.29, h * 0.668), "va en camino", font=fuente("sans", int(w * 0.074)), fill="#4a5a60"); d.rounded_rectangle([w * 0.34, h * 0.955, w * 0.66, h * 0.965], 3, fill="#ffffff")


C("pantalla", 100, 212, nitido(_pantalla))


# ── Ayudas de modelado ──────────────────────────────────────────────────────────────────────────────────────
def hoja(o, celda, w, h, z=0.0, x=0.0, y=0.0, rz=0.0, comba=0.0):
    """Impreso acostado (la imagen se lee desde −Y)."""
    with o.en(x, y, z, rz=rz):
        o.lamina(w, h, IMP, uv=ATLAS.uv(celda), nx=4 if comba else 1, ny=1, f=(lambda a, b: comba * (2 * a / w) ** 2) if comba else None)


def cara(o, celda, w, h, x=0.0, y=0.0, z=0.0, rx=0.0, rz=0.0):
    """Impreso de pie, que ve hacia +Y; (x, y, z) = centro de su canto inferior. `rx` lo inclina hacia atrás."""
    with o.en(x, y, z, rz=rz + 180, rx=90 - rx):
        with o.en(0, h / 2, 0):
            o.lamina(w, h, IMP, uv=ATLAS.uv(celda))


def etiqueta(o, celda, r, z0, z1, ang=None, seg=6, r2=None, marco=True):
    """Etiqueta curva pegada a un frasco redondo, con el frente hacia +Y. El ángulo sale del papel: así la letra no se estira.
    De cerca se le ve el grueso, y un respaldo claro que asoma como margen."""
    u0, v0, u1, v1 = ATLAS.uv(celda); rm = (r + (r2 or r)) / 2
    if ang is None:
        ang = min(170.0, math.degrees((z1 - z0) * (u1 - u0) / (v1 - v0) / rm))
    seg = max(seg, int(ang / 14)) if o.fino else seg
    if marco and o.fino:
        m = math.degrees(0.0006 / rm)
        o.revolucion([(r + 0.0001, z0 - 0.0008), (r + 0.0004, z0 - 0.0006), ((r2 or r) + 0.0004, z1 + 0.0006), ((r2 or r) + 0.0001, z1 + 0.0008)], IMP, seg, arco_=(90 - ang / 2 - m, 90 + ang / 2 + m), uv=ATLAS.uv("papel_liso"), suave=180)
    k = 1 / math.cos(math.radians(ang / seg / 2)); r, r2 = (r + 0.0004) * k, ((r2 or r) + 0.0004) * k     # el cristal tiene menos lados que un círculo: el papel pasa por fuera de sus esquinas
    o.revolucion([(r, z0), (r2, z1)], IMP, seg, arco_=(90 - ang / 2, 90 + ang / 2), uv=(u0, v0, u1, v1), suave=180)


def frasco(o, r, h, celda, color_, mat="satinado", tapa="bomba", c_tapa="laton", hombro=0.88, seg=16):
    """Frasco cilíndrico con hombro redondo, etiqueta y tapa: «bomba» (dosificador), «rosca», «bruma», «gotero» o «corcho»."""
    z1 = h * hombro
    pf = [(0, 0.0015), (r * 0.80, 0.0012), (r * 0.88, 0), (r * 0.95, 0.0008), (r, r * 0.13), (r, z1 - r * 0.32), (r * 0.955, z1 - r * 0.12), (r * 0.84, z1 + r * 0.02), (r * 0.50, z1 + r * 0.13), (r * 0.40, z1 + r * 0.22), (r * 0.385, h)]
    o.revolucion(pf if o.fino else [pf[i] for i in (2, 4, 5, 7, 8, 10)], mat, seg, color_, suave=48)
    if celda:
        etiqueta(o, celda, r, h * 0.12, z1 - r * 0.42)
    met = c_tapa in ("laton", "bronce", "negro", "acero_pulido")
    M, K = (c_tapa, None) if met else ("satinado", c_tapa)
    with o.en(0, 0, h - 0.002):
        if tapa == "bomba":                                        # collar, vástago, cabeza redonda y pico que baja un poco
            g = max(8, seg - 5)
            o.revolucion([(r * 0.485, 0), (r * 0.485, 0.0115), (r * 0.44, 0.0135), (0.0045, 0.0160), (0.0042, 0.0330)], M, g, K, suave=45)
            o.revolucion([(0.0046, 0.0315), (0.0102, 0.0335), (0.0102, 0.0400), (0.0085, 0.0427), (0, 0.0432)], M, g, K, suave=50)
            o.tubo(curva([(0, 0.004, 0.0375), (0, 0.024, 0.0385), (0, 0.0335, 0.0365), (0, 0.0365, 0.0305)], 2 if o.fino else 1), [0.0046, 0.0044, 0.0042, 0.0040, 0.0037, 0.0034, 0.0031] if o.fino else [0.0046, 0.0042, 0.0037, 0.0031], M, 5, K)
        elif tapa == "bruma":                                      # atomizador con su capuchón
            o.cilindro(r * 0.50, 0.007, M, 14, K, bisel=0.001, tapa=True)
            with o.en(0, 0, 0.007):
                o.revolucion([(r * 0.46, 0), (r * 0.47, 0.001), (r * 0.47, 0.022), (r * 0.42, 0.0245), (0, 0.0250)], "satinado", 14, "#f4f1ea", suave=50)
        elif tapa == "rosca":
            o.revolucion([(r * 0.52, 0), (r * 0.52, 0.0180), (r * 0.47, 0.0200), (0, 0.0202)], M, max(9, seg - 4), K, suave=50)
            if o.fino:                                             # moleteado de la rosca
                for i in range(20):
                    a = 2 * PI * i / 20
                    with o.en(r * 0.522 * math.cos(a), r * 0.522 * math.sin(a), 0.0028, rz=math.degrees(a)):
                        o.caja(0.0006, 0.0010, 0.0135, M, K)
        elif tapa == "corcho":
            o.cilindro(r * 0.44, 0.022, "mate", 12, "corcho", bisel=0.002, r2=r * 0.47)
        else:
            o.cilindro(r * 0.42, 0.016, M, 12, K, bisel=0.002); o.esfera(r * 0.30, "mate", 10, 6, "#2a2a2c", sz=1.7, z=0.032)


def libro(o, w, h, e, portada, tapa_, z=0.0, x=0.0, y=0.0, rz=0.0, hojas="#efe6d2", usado=0.0):
    """Libro acostado de pasta dura: tapas con ceja, lomo redondo, canto de hojas cóncavo y cabezada; la portada se lee desde −Y."""
    t = 0.0028
    with o.en(x, y, z, rz=rz):
        for zz in (0, e - t):
            with o.en(0.0015, 0, zz):
                o.caja(w - 0.003, h, t, "papel", tapa_, r=0.0008 if o.fino else 0.0)
        n = 6 if o.fino else 3; b = min(0.006, e * 0.28)              # lomo: media caña que asoma, con su hendidura
        L = [(-w / 2 + 0.004, 0.0004)] + [(-w / 2 + 0.0015 - b * math.sin(PI * i / n), e / 2 - (e / 2 - 0.0002) * math.cos(PI * i / n)) for i in range(n + 1)] + [(-w / 2 + 0.004, e - 0.0004)]
        P = [(px, s * h / 2, pz) for s in (-1, 1) for px, pz in L]; m = len(L)
        o.malla(P, [q for i in range(m - 1) for q in ((i, m + i + 1, m + i), (i, i + 1, m + i + 1))] + [(0, i + 1, i) for i in range(1, m - 1)] + [(m, m + i, m + i + 1) for i in range(1, m - 1)], "papel", mezcla(tapa_, "#000000", 0.08), 60)
        a, d = w / 2 - 0.004, h / 2 - 0.004                          # hojas: el canto de enfrente se hunde
        F = [(-w / 2 + 0.002, t), (a, t), (a - 0.0028, e / 2), (a, e - t), (-w / 2 + 0.002, e - t)]
        P = [(px, s * d, pz) for s in (-1, 1) for px, pz in F]
        o.malla(P, [(0, 1, 2), (0, 2, 4), (2, 3, 4), (5, 7, 6), (5, 9, 7), (7, 9, 8), (1, 6, 7), (1, 7, 2), (2, 7, 8), (2, 8, 3)], "papel", hojas, 12)
        if o.fino:                                                 # renglones de hojas y listón
            for i in range(3):
                zz = t + (e - 2 * t) * (i + 1) / 4
                for s in (-1, 1):
                    with o.en(0, s * (d + 0.0002), zz):
                        o.caja(w - 0.010, 0.0003, 0.0004, "papel", mezcla(hojas, "#6a5a40", 0.35))
        if o.fino and e > 0.022:                                   # listón de seda, que sale por abajo, y la cabezada
            c_ = mezcla(tapa_, "#e8c25a", 0.70); x_ = -w * 0.12
            o.malla([(x_ + s * 0.0028 + 0.006 * q * q, -h / 2 + 0.004 - 0.030 * q, max(0.0006, e * 0.55 - e * 0.55 * min(1, q * 1.5) ** 1.6)) for q in (0, 0.2, 0.45, 0.7, 1.0) for s in (-1, 1)], [t_ for i in range(4) for t_ in ((2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2))], "papel", c_, 180)
            for s in (-1, 1):
                o.tubo([(-w / 2 + 0.0035, s * (h / 2 - 0.004), t), (-w / 2 + 0.0012, s * (h / 2 - 0.004), e / 2), (-w / 2 + 0.0035, s * (h / 2 - 0.004), e - t)], 0.0010, "papel", 4, c_)
        if portada:
            hoja(o, portada, w - 0.006, h - 0.004, e + 0.0004, x=0.0015)


def gancho_alambre(o, ancho=0.42, mat="madera_obj", c="nogal"):
    """Gancho de ropa ancho con gancho de latón; origen = el punto donde cuelga de la barra (a z = 0). Va en el plano XZ."""
    r = 0.0195                                                    # el arco abraza la barra; el vástago baja recto a su casquillo
    pts = [(-r * 1.02, 0, -0.004), (-r * 0.96, 0, 0.005), (-r * 0.62, 0, 0.015), (0, 0, r), (r * 0.70, 0, 0.0135), (r, 0, 0.0), (r * 0.80, 0, -0.0125), (r * 0.28, 0, -0.024), (0, 0, -0.038), (0, 0, -0.088)]
    o.tubo(curva([(x, y, z - 0.011) for x, y, z in pts], 2 if o.fino else 1), 0.0021, "laton", seg=6)
    with o.en(0, 0, -0.0935):
        o.revolucion([(0.0062, 0), (0.0062, 0.0035), (0.0046, 0.0052), (0.0026, 0.0056)], "laton", 9)
    n = 15 if o.fino else 9; q = np.linspace(-1, 1, n); A = np.abs(q)  # hombros anchos y redondos, el centro angosto y alto
    h = [(t * ancho / 2, 0, -0.0935 - 0.012 * a - 0.060 * a ** 1.7) for t, a in zip(q, A)]
    o.tubo(h, [0.0105 + 0.0040 * a ** 2 - 0.0065 * max(0, (a - 0.90) / 0.10) for a in A], mat, seg=8, color_=c, aplasta=0.62)
    if o.fino:                                                     # chapita de latón con el sello, por los dos lados
        for s in (-1, 1):
            with o.en(0, s * 0.0062, -0.0985, rx=-s * 90):
                o.revolucion([(0.0056, 0), (0.0052, 0.0008), (0, 0.0009)], "laton", 12)


def hojas_planta(o, n, largo, ancho, alto0, color_, caida=0.5, semilla=0, sube=0.9, partida=False):
    """Roseta de hojas arqueadas (plantas de interior): `n` hojas de `largo` desde (0, 0, alto0)."""
    for i in range(n):
        a = i * 137.5 + semilla * 23
        k = 0.65 + 0.35 * ((i * 7 + semilla) % 5) / 4
        s = sube * (1.0 - 0.55 * i / max(1, n - 1)) + 0.12
        L, W = largo * k, ancho * (0.8 + 0.2 * k)

        def f(u, v, L=L, W=W, s=s):
            t = v; w = W * math.sin(PI * min(1, t * 0.93 + 0.07)) ** 0.8 * (0.55 + 0.45 * abs(math.cos(t * 9)) if partida else 1)
            x = (u - 0.5) * w
            y = L * t * math.cos(s * 1.2) + L * 0.25 * t * t
            z = L * t * math.sin(s * 1.2) - caida * L * t * t * t + abs(u - 0.5) * w * 0.35
            return (x, y, z)
        with o.en(0, 0, alto0, rz=a):
            c = mezcla(color_, "#a8c060", 0.10 * (i % 4))
            o.rejilla(f, 2, 6, "mate", c); o.rejilla(f, 2, 6, "mate", mezcla(color_, "#1c3a18", 0.25), voltea=True)


def ala_sombrero(o, ala=0.19, copa=0.085, alto=0.11, color_=TEJIDO, cinta="#2a2a2c"):
    """Sombrero de palma: copa con su quiebre y dos pellizcos al frente, ala que ondula y baja adelante, cinta con moño."""
    nu = 40 if o.fino else 20; pf = [(0.0, 0.93), (0.45, 0.955), (0.80, 1.0), (0.93, 0.96), (0.985, 0.80), (1.02, 0.42), (1.06, 0.06), (1.12, 0.012)]; pf = pf if o.fino else [pf[k] for k in (0, 1, 2, 4, 6, 7)]
    P, C = [], []; m = len(pf) + (5 if o.fino else 2); cc = mezcla(color_, "#8a6a3a", 0.28)
    for k in range(m):
        for i in range(nu):
            a = 2 * PI * i / nu; ca, sa = math.cos(a), math.sin(a); fr = max(0.0, sa)
            if k < len(pf):
                q, h = pf[k]; r = copa * q; pel = 0.13 * h * math.exp(-((abs(ca) - 0.62) / 0.26) ** 2) * fr * (q > 0.5)
                z = alto * h - (0.026 * math.exp(-(ca * q / 0.42) ** 2) * (1 - 0.55 * fr) if q < 0.75 else 0.012 * math.exp(-(ca / 0.35) ** 2) * (h > 0.9)); r *= 1 - pel
                x, y = r * ca * 0.96, r * sa * 1.08
            else:
                t = (k - len(pf) + 1) / (m - len(pf)); r = copa * 1.12 + (ala - copa * 1.12) * t
                x, y = r * ca, r * sa * 1.08; z = 0.012 + 0.016 * t * t * (0.55 - 1.1 * fr + 0.5 * math.sin(a * 2 + 0.7)) + 0.004 * t * math.sin(a * 5)
            P.append((x, y, z)); C.append(mezcla(color_, cc, 0.55 * (k % 2) + 0.25 * math.sin(a * 9 + k)))
    P = np.array(P); P[:, 2] = np.maximum(P[:, 2], 0.0012); T = _malla_rejilla(m, nu, True); T = T if np.cross(P[T[2 * nu, 1]] - P[T[2 * nu, 0]], P[T[2 * nu, 2]] - P[T[2 * nu, 0]])[2] > 0 else T[:, [0, 2, 1]]
    o.malla(P, T, "mimbre", np.array(C), 70)
    o.tubo(P[-nu:], 0.0024, "mimbre", 3, cc, cerrado=True)
    for k in range(len(pf), m, 2):                                 # la palma va cosida en espiral: una hilera de puntadas sí y otra no
        q = P[k * nu:(k + 1) * nu] + [0, 0, 0.0008]; pespunte(o, np.vstack([q, q[:1]]), mezcla(color_, "#6a4a22", 0.45), r=0.0006, paso=0.010, mat="mimbre")
    o.revolucion([(copa * 1.050, 0.0150), (copa * 1.060, 0.0165), (copa * 1.030, 0.0405), (copa * 1.018, 0.042)], "textil", nu, cinta, suave=50, sy=1.124)
    with o.en(copa * 1.03, 0, 0.029):                              # moño plano, del lado izquierdo
        for s_ in (-1, 1):
            o.malla([(0.001, 0, -0.006), (0.003, s_ * 0.026, -0.010), (0.004, s_ * 0.028, 0.010), (0.001, 0, 0.006), (0.007, s_ * 0.013, 0.0)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)] if s_ > 0 else [(1, 0, 4), (2, 1, 4), (3, 2, 4), (0, 3, 4)], "textil", cinta, 40)
        with o.en(0.004, 0, -0.006):
            o.caja(0.006, 0.009, 0.012, "textil", mezcla(cinta, "#ffffff", 0.08))


def suela(w, l, pie=1, n=2):
    """Contorno (x, y) de una suela con la punta en +Y; pie = ±1 (derecho/izquierdo)."""
    p = [(-0.30, -0.5), (0.30, -0.5), (0.42, -0.34), (0.34, -0.05), (0.46, 0.20), (0.44, 0.38), (0.22, 0.5), (-0.10, 0.5), (-0.36, 0.40), (-0.50, 0.18), (-0.38, -0.05), (-0.42, -0.34)]
    q = curva([(x * w * pie, y * l) for x, y in p][::pie], n, cerrada=True)
    return [tuple(v) for v in q]


# ── Puerta ──────────────────────────────────────────────────────────────────────────────────────────────────
def plancha_(o, x, y, z, w, h, e, mat, c=None, re=0.004, canto=0.0012, n=2):
    """Placa pegada al muro: centro en (x, z), espesor `e` hacia +Y desde y."""
    with o.en(x, y, z, rx=-90):
        losa(o, w, h, e, mat, c, re=re, canto=canto, n=n if o.fino else min(n, 2), fondo=False)


def _placa(num):
    def f(o):
        plancha_(o, 0, 0, 0.075, 0.20, 0.15, 0.0115, "madera_obj", "nogal", re=0.008, canto=0.003, n=3)
        plancha_(o, 0, 0.0112, 0.075, 0.180, 0.130, 0.0045, "laton", None, re=0.006, canto=0.0015, n=3)
        plancha_(o, 0, 0.0155, 0.075, 0.168, 0.118, 0.0030, "satinado", "#1d1a17", re=0.004, canto=0.0008)
        for i, n in enumerate(num):
            cara(o, "n" + n, 0.046, 0.066, x=-(i - 1) * 0.047, y=0.0192, z=0.044)
        with o.en(0, 0.0188, 0.032):
            o.caja(0.10, 0.0012, 0.0018, "laton")
        for s in (-1, 1):                                          # tornillitos de latón
            for z in ((0.024, 0.126) if o.fino else ()):
                with o.en(s * 0.0775, 0.0184, z, rx=-90):
                    o.revolucion([(0.0024, 0), (0.0020, 0.0010), (0, 0.0013)], "laton", 5)
    return f


NUMEROS = ["100"] + [f"{p}{i:02d}" for p in range(1, 5) for i in range(1, 11)]
objeto("placa_numero", "Placa con el número de cuarto", "puerta", medidas=(0.20, 0.022, 0.15), donde="junto a cada puerta del pasillo", max_tris=210, v=2)(_placa("305"))


@objeto("cerradura_tarjeta", "Lector de llave", "puerta", medidas=(0.075, 0.028, 0.19), donde="arriba de la manija, por el pasillo", max_tris=350, v=3)
def cerradura_tarjeta(o):
    """Cuerpo negro de cantos redondos, ventana de vidrio donde se acerca la llave, su luz y la chapita de latón."""
    plancha_(o, 0, 0, 0.095, 0.075, 0.190, 0.0040, "laton", None, re=0.0190, canto=0.0010, n=4 if o.fino else 3)
    plancha_(o, 0, 0.0035, 0.095, 0.0715, 0.1865, 0.0205, "negro", None, re=0.0175, canto=0.0050, n=4 if o.fino else 3)
    plancha_(o, 0, 0.0238, 0.1245, 0.0535, 0.0860, 0.0018, "vidrio_oscuro", None, re=0.0100, canto=0.0006, n=3)
    with o.en(0, 0.0255, 0.1250, rx=-90):                          # ondas de «acerca tu llave»
        for r in (0.006, 0.0115, 0.017):
            o.tubo([(r * math.cos(q), -0.004 - r * math.sin(q), 0) for q in np.linspace(PI * 0.22, PI * 0.78, 7 if o.fino else 4)], 0.0006, "laton", 3)
    with o.en(0, 0.0238, 0.066):
        o.caja(0.030, 0.0018, 0.0032, "luz_pantalla", "#4fd08a")
    with o.en(0, 0.0236, 0.034, rx=-90):                           # el volcán, en su medalla
        o.revolucion([(0.0100, 0), (0.0096, 0.0010), (0.0084, 0.0006), (0, 0.0006)], "laton", 8)
        if o.fino:
            o.malla([(-0.0052, 0.0030, 0.0009), (-0.0012, -0.0044, 0.0011), (0.0012, -0.0044, 0.0011), (0.0052, 0.0030, 0.0009)], [(0, 1, 2), (0, 2, 3)], "negro", None, 180)
    if o.fino:                                                     # la llave de emergencia: tapita abajo, con su ranura
        with o.en(0, 0.0236, 0.0165, rx=-90):
            o.revolucion([(0.0042, 0), (0.0040, 0.0006), (0, 0.0007)], "negro", 14); o.caja(0.0050, 0.0008, 0.0009, "negro")


@objeto("mirilla", "Mirilla de latón", "puerta", medidas=(0.026, 0.008, 0.026), donde="a la altura de los ojos, por los dos lados", max_tris=180, v=3)
def mirilla(o):
    with o.en(0, 0, 0.013, rx=-90):
        o.revolucion(ralo(o, [(0.0130, 0), (0.0130, 0.0022), (0.0118, 0.0036), (0.0088, 0.0078), (0.0066, 0.0080), (0.0056, 0.0058)], 2), "laton", 18, suave=40); o.revolucion(ralo(o, [(0.0060, 0.0058), (0.0034, 0.0068), (0, 0.0072)], 1), "vidrio_oscuro", 18, suave=180)
        if o.fino:
            anillo(o, 0.0100, 0.0004, "laton", "#8a6a34", n=20, lados=3, z=0.0062)
            for s in (-1, 1):                                      # las dos muescas para apretarla con moneda
                with o.en(s * 0.0078, 0, 0.00765):
                    o.caja(0.0015, 0.0010, 0.0004, "negro")


@objeto("tope_puerta", "Tope de puerta", "puerta", medidas=(0.044, 0.044, 0.036), donde="en el piso, tras la puerta", max_tris=260, v=3)
def tope_puerta(o):
    o.revolucion([(0.0220, 0), (0.0220, 0.0022), (0.0175, 0.0042), (0.0150, 0.0090), (0.0150, 0.0180), (0.0175, 0.0200)], "laton", 15, suave=45); o.revolucion([(0.0172, 0.0198), (0.0205, 0.0220), (0.0210, 0.0290), (0.0185, 0.0345), (0, 0.0360)], "mate", 15, "#1c1c1c", suave=60)
    if o.fino:
        for z in (0.0245, 0.0272):                                 # ranuras del hule
            anillo(o, 0.0208, 0.0004, "mate", "#3a3a3a", n=18, lados=3, z=z)
        for r in (0.0150, 0.0100):                                 # aros del molde en la cara de arriba
            anillo(o, r, 0.0003, "mate", "#2a2a2a", n=20, lados=3, z=0.0345 + 0.0015 * (1 - r / 0.0185))


def _tarjeton(celda, borla_):
    """Tarjetón de piel cosida con su asa para la manija y una borla abajo; la base es la punta de la borla."""
    def f(o):
        w, h = 0.088, 0.1927
        with o.en(0, 0, 0.045):
            with o.en(0, 0.0014, h / 2, rx=90):
                losa(o, w + 0.004, h + 0.004, 0.0028, "cuero", CUERO_OSC, re=0.006, canto=0.0008, n=2)
            for s in (0, 180):
                with o.en(rz=s):
                    cara(o, celda, w - 0.004, h - 0.004, y=0.0018, z=0.002)
                    if o.fino:
                        pespunte(o, [(x, 0.0020, z + h / 2) for x, z in [*rect_redondo(w - 0.0005, h - 0.0005, 0.005, 2), rect_redondo(w - 0.0005, h - 0.0005, 0.005, 2)[0]]], "#e6cf9a", r=0.0005, paso=0.0052, mat="cuero")
            o.tubo(curva([(-0.026, 0, h - 0.002), (-0.027, 0, h + 0.022), (-0.016, 0, h + 0.039), (0, 0, h + 0.0425), (0.016, 0, h + 0.039), (0.027, 0, h + 0.022), (0.026, 0, h - 0.002)], 5 if o.fino else 2), 0.0030, "cuero", 5, CUERO_OSC, aplasta=0.5)
            with o.en(0, 0, 0.0015):
                borla(o, 0.0465, 0.0062, "textil", borla_, mezcla(borla_, "#ffffff", 0.25))
    return f


objeto("tarjeton_no_molestar", "Tarjetón «Shhh… estamos soñando»", "puerta", donde="colgado de la manija", max_tris=360, v=3)(_tarjeton("no_molestar", "#c4643f"))
objeto("tarjeton_arreglar", "Tarjetón «Estamos en la playa»", "puerta", donde="colgado de la manija", max_tris=360, v=3)(_tarjeton("arreglar", "#1f7f86"))


@objeto("ranura_llave", "Ranura de llave con luz", "puerta", medidas=(0.086, 0.026, 0.12), donde="en el recibidor, junto al apagador", max_tris=240, v=2)
def ranura_llave(o):
    plancha_(o, 0, 0, 0.060, 0.086, 0.120, 0.0090, "satinado", "#f2efe8", re=0.009, canto=0.0030, n=3)
    plancha_(o, 0, 0.0085, 0.0385, 0.068, 0.040, 0.0170, "satinado", "#f2efe8", re=0.008, canto=0.0035, n=3)
    with o.en(0, 0.0172, 0.0585):                                  # la boca de la ranura y la tarjeta metida
        o.caja(0.0575, 0.0044, 0.0003, "satinado", "#2a2a2c")
    with o.en(0, 0.0172, 0.070, rx=-90):
        losa(o, 0.0540, 0.0640, 0.0009, "satinado", NOCHE, re=0.0035, canto=0.0003, n=2)
    with o.en(0, 0.0183, 0.090):
        o.caja(0.018, 0.0004, 0.0016, "laton")
    with o.en(0, 0.0255, 0.0290):
        o.caja(0.030, 0.0008, 0.0026, "luz_pantalla", "#ffd48a")
    if o.fino:                                                     # filete de latón alrededor de la boca, y los tornillos de la placa
        o.tubo([(x, 0.0174 + (0.0024 if y > 0 else -0.0024), 0.0588) for x, y in ((-0.030, -1), (0.030, -1), (0.030, 1), (-0.030, 1))], 0.0005, "laton", 4, cerrado=True)
        for z in (0.0088, 0.1112):
            with o.en(0, 0.0091, z, rx=-90):
                o.revolucion([(0.0030, 0), (0.0026, 0.0007), (0, 0.0009)], "laton", 10); o.caja(0.0042, 0.0006, 0.0010, "laton", "#6a4c22")


@objeto("tapete_entrada", "Tapete de fibra con guarda", "puerta", medidas=(0.80, 0.50, 0.014), donde="frente a la puerta", max_tris=420, v=3)
def tapete_entrada(o):
    """Fibra tejida con guarda de dos tonos y fleco corto en las cabeceras."""
    nx, ny = (24, 14) if o.fino else (8, 5)
    losa(o, 0.764, 0.500, 0.0115, "mimbre", "#b89a68", re=0.004, canto=0.0035, n=1)
    for k, (w, h, c) in enumerate(((0.700, 0.436, "#2f5a5e"), (0.668, 0.404, "#c9ab78"), (0.640, 0.376, "#a9532f"), (0.632, 0.368, "#c9ab78"))):
        with o.en(0, 0, 0.0118 + 0.0005 * k):
            o.lamina(w, h, "mimbre", c)
    if o.fino:                                                     # surcos del tejido, por hilera
        for i in range(17):
            with o.en(0, -0.176 + i * 0.022, 0.0134):
                o.caja(0.628, 0.0150, 0.0011, "mimbre", mezcla("#c9ab78", "#a88a54", 0.35 * (i % 2)))
    for s in (-1, 1):
        if o.fino:                                                 # fleco tupido: hebras de fibra, unas más largas que otras, que se acuestan en el piso
            for i in range(64):
                y = -0.2445 + 0.489 * i / 63; h = 0.0165 + 0.0025 * math.sin(i * 2.7 + s); o.tubo([(s * 0.379, y, 0.0062), (s * (0.382 + h * 0.4), y + 0.0008 * math.sin(i * 1.9), 0.0050), (s * (0.382 + h), y + 0.0026 * math.sin(i * 1.3 + s), 0.0014)], [0.0026, 0.0024, 0.0013], "mimbre", 3, mezcla("#c2a468", "#8a6c3c", 0.5 + 0.5 * math.sin(i * 4.3)), tapas=False)
        else:                                                      # de lejos: una sola tira peinada, con su orilla despareja
            n = 24; P = [(s * (0.380 + e * (0.0190 + 0.0016 * math.sin(i * 2.7))), -0.2445 + 0.489 * i / n, 0.0085 - 0.0070 * e + 0.0012 * (i % 2)) for i in range(n + 1) for e in (0, 1)]
            o.malla(P, [t for i in range(n) for t in (((2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2)) if s > 0 else ((2 * i, 2 * i + 3, 2 * i + 1), (2 * i, 2 * i + 2, 2 * i + 3)))], "mimbre", np.array([color(("#c2a468", "#86683a")[i % 2]) for i in range(n + 1) for e in (0, 1)]), 180)


# ── Recibidor ───────────────────────────────────────────────────────────────────────────────────────────────
@objeto("perchero_pared", "Perchero de nogal con cinco ganchos", "recibidor", medidas=(0.80, 0.075, 0.14), donde="muro del recibidor, a 1.70 m", max_tris=940, v=3)
def perchero_pared(o):
    plancha_(o, 0, 0, 0.085, 0.80, 0.110, 0.0240, "madera_obj", "nogal", re=0.012, canto=0.005, n=3)
    for i in range(5):
        x = -0.32 + i * 0.16
        with o.en(x, 0.0235, 0.092, rx=-90):
            o.revolucion([(0.0150, 0), (0.0148, 0.0022), (0.0105, 0.0042), (0.0070, 0.0090)], "laton", 8, suave=60)
        o.tubo(curva([(x, 0.026, 0.092), (x, 0.044, 0.084), (x, 0.052, 0.050), (x, 0.055, 0.018), (x, 0.064, 0.006), (x, 0.0705, 0.0165)], 2 if o.fino else 1), np.linspace(0.0062, 0.0044, 11 if o.fino else 6), "laton", 5)
        with o.en(x, 0.0705, 0.0190):
            o.esfera(0.0066, "laton", 6, 4)
    if o.fino:
        for x in (-0.24, 0.24):                                    # tapones de ébano que esconden los taquetes
            with o.en(x, 0.0239, 0.085, rx=-90):
                o.revolucion([(0.0062, 0), (0.0058, 0.0008), (0, 0.0014)], "madera_obj", 12, "ebano", suave=60)
        for i in range(5):                                         # dos tornillos de cabeza ranurada por gancho
            for z in (0.0815, 0.1025):
                with o.en(-0.32 + i * 0.16, 0.0262 - 0.0002, z, rx=-90, rz=0):
                    o.revolucion([(0.0024, 0), (0.0020, 0.0008), (0, 0.0010)], "laton", 8); o.caja(0.0036, 0.0005, 0.0012, "satinado", "#5e431c")
        for z in (0.0345, 0.1355):                                 # filete rebajado a lo largo de la tabla
            with o.en(0, 0.0238, z):
                o.caja(0.770, 0.0004, 0.0012, "madera_obj", mezcla("nogal", "#000000", 0.45))


@objeto("repisa_llaves", "Repisa de entrada", "recibidor", medidas=(0.55, 0.20, 0.05), donde="muro del recibidor, a 0.95 m", max_tris=230, v=2)
def repisa_llaves(o):
    with o.en(0, 0.10, 0.0140):
        losa(o, 0.55, 0.20, 0.0260, "madera_obj", "nogal", re=0.010, canto=0.0045, n=3)
    plancha_(o, 0, 0, 0.0250, 0.50, 0.050, 0.0200, "madera_obj", mezcla("nogal", "#000000", 0.12), re=0.003, canto=0.0015, n=1)
    o.tubo([(-0.255, 0.188, 0.0425), (0.255, 0.188, 0.0425)], 0.0036, "laton", 5)
    for x in (-0.255, 0, 0.255):                                   # barandilla fina, para que nada se caiga
        o.tubo([(x, 0.188, 0.038), (x, 0.188, 0.0425)], 0.0028, "laton", 5, tapas=False)
    if o.fino:
        for x in (-0.255, 0.255):                                  # remates de la barandilla y tapones de ébano
            with o.en(x, 0.188, 0.0425):
                o.esfera(0.0056, "laton", 10, 7)
        for x in (-0.18, 0.18):
            with o.en(x, 0.0202, 0.050, rx=-90):
                o.cilindro(0.0050, 0.0008, "madera_obj", 10, "ebano")


@objeto("maletero", "Maletero de madera y cuero", "recibidor", medidas=(0.68, 0.44, 0.50), donde="recibidor o al pie de la cama", max_tris=660, v=2)
def maletero(o):
    """Tijera de nogal con pernos de latón y tres cinchos de cuero cosidos que se vencen al centro."""
    for s in (-1, 1):
        for y in (-0.19, 0.19):
            o.tubo([(-0.312 * s, y + 0.007 * s, 0.0), (-0.300 * s, y + 0.007 * s, 0.014), (0.300 * s, y + 0.007 * s, 0.474)], [0.0115, 0.0145, 0.0145], "madera_obj", 6, "nogal", suave=60)
        o.tubo([(0.308 * s, -0.22, 0.477), (0.308 * s, -0.215, 0.477), (0.308 * s, 0.215, 0.477), (0.308 * s, 0.22, 0.477)], [0.0125, 0.0165, 0.0165, 0.0125], "madera_obj", 7, "nogal")
        o.tubo([(0.232 * s, -0.19, 0.066), (0.232 * s, 0.19, 0.066)], 0.0095, "madera_obj", 7, "nogal", tapas=False)
        for y in (-0.19, 0.19):
            with o.en(0, y + math.copysign(0.0215, y), 0.244, rx=-90 if y > 0 else 90):
                o.revolucion([(0.0095, 0), (0.0088, 0.0030), (0, 0.0048)], "laton", 7, suave=60)
    for y in (-0.15, 0, 0.15):
        with o.en(0, y, 0, rz=90):
            X = [(-0.3265, 0.474), (-0.3200, 0.4900), (-0.3040, 0.4955), (-0.22, 0.4875), (-0.10, 0.4800), (0, 0.4780), (0.10, 0.4800), (0.22, 0.4875), (0.3040, 0.4955), (0.3200, 0.4900), (0.3265, 0.474)]
            o.cinta(X, 0.046, 0.0036, "cuero", CUERO)
        if o.fino:
            for e in (-0.0195, 0.0195):
                pespunte(o, [(x, y + e, z + 0.0021) for x, z in X[2:9]], "#e6cf9a", r=0.0007, paso=0.0080, mat="cuero")


def equipaje(o, x, y, z, gira=0.0, c=CUERO, largo=0.062, acuesta=-8):
    """Etiqueta de equipaje: tarjeta con el nombre en su ventana de piel cosida, colgada del asa con un cincho y su hebilla.
    (x, y, z) = donde el cincho abraza el asa; cae hacia −Z viendo a +Y (`acuesta` = 90 la deja tendida). Sólo en la versión fina."""
    if not o.fino:
        return
    with o.en(x, y, z, rz=gira):
        o.tubo(curva([(0, -0.0010, -0.013), (-0.004, -0.0075, 0.000), (0, 0.0, 0.0085), (0.004, 0.0085, 0.000), (0.0015, 0.0060, -0.010)], 4), 0.0030, "cuero", 4, mezcla(c, "#000000", 0.25), aplasta=0.35)
        with o.en(0, 0.0052, -0.006, rx=acuesta, ry=6):
            o.tubo([(0, 0, 0.003), (0, 0.0024, -0.010)], 0.0030, "cuero", 4, mezcla(c, "#000000", 0.25), aplasta=0.35)
            with o.en(0, 0, -largo / 2 - 0.004, rx=-90):
                losa(o, 0.040, largo, 0.0030, "cuero", c, re=0.007, canto=0.0009, n=3); q = rect_redondo(0.0350, largo - 0.005, 0.005, 3); pespunte(o, [(a, b, 0.0031) for a, b in [*q, q[0]]], "#e6cf9a", r=0.0005, paso=0.0045, mat="cuero")
                with o.en(0, 0.004, 0.0030):
                    losa(o, 0.0290, 0.040, 0.0005, "papel", "#f4eedd", re=0.002, canto=0.0001, n=1)
                    for k in range(4):                             # el nombre y la dirección, a mano
                        with o.en(-0.002 * (k % 2), -0.010 + k * 0.0075, 0.0005):
                            o.caja(0.021 - 0.004 * (k % 3), 0.0008, 0.0001, "papel", "#2b4a66")
            with o.en(0, 0.0018, -0.006, rx=-90):
                o.revolucion([(0.0034, 0), (0.0030, 0.0008), (0.0016, 0.0008)], "laton", 12)


def _concha(o, w, d, h, c, m):
    """Media maleta rígida (la de atrás se voltea): borde redondo, costillas que nacen y mueren suaves."""
    k = 5 if o.fino else 2; R = lambda q, y: [(x, y, z + h / 2) for x, z in rect_redondo(w - q, h - q, max(0.012, 0.052 - q / 2), k)]
    lofta(o, [R(0.0, 0.0), R(0.0, d * 0.70), R(0.012, d * 0.88), R(0.040, d)], "satinado", c, 70, tapas=(False, True))
    nz = 4 if o.fino else 3; n = m * 4; W = w - 0.085; P, C = [], []
    for j in range(nz + 1):
        t = j / nz; z = 0.050 + (h - 0.100) * (0, 0.045, 0.955, 1)[j] if nz == 3 else 0.050 + (h - 0.100) * (0, 0.03, 0.5, 0.97, 1)[j]
        for i in range(n + 1):
            f = i % 4; alto = 0.0046 * (f in (2, 3)) * (0 < j < nz); P.append((-W / 2 + W * (i // 4 + (0, 0.42, 0.56, 0.86)[f]) / m, d + 0.0004 + alto, z)); C.append(mezcla(c, "#ffffff", 0.07 * (f in (2, 3))))
    T = _malla_rejilla(nz + 1, n + 1); q = np.array(P); T = T if np.cross(q[T[0, 1]] - q[T[0, 0]], q[T[0, 2]] - q[T[0, 0]])[1] > 0 else T[:, [0, 2, 1]]
    o.malla(q, T, "satinado", np.array(C), 40)


def _maleta(w, d, h, c):
    def f(o):
        b = 0.030
        with o.en(0, 0, b):
            _concha(o, w, d / 2, h, c, 6 if o.fino else 5)
            with o.en(rz=180):
                _concha(o, w, d / 2, h, c, 6 if o.fino else 5)
            lofta(o, [[(x, y, z + h / 2) for x, z in rect_redondo(w + e, h + e, 0.052, 5 if o.fino else 2)] for y, e in ((-0.0055, 0.0), (-0.0040, 0.0046), (0.0040, 0.0046), (0.0055, 0.0))], "satinado", "#22262a", 40, tapas=(False, False))      # cierre
            for s in (-1, 1):                                      # jaladeras del cierre
                with o.en(w / 2 + 0.0030, s * 0.0035, h * 0.56 + s * 0.010):
                    o.caja(0.0022, 0.0050, 0.026, "laton")
            with o.en(w / 2 - 0.0005, 0.045, h * 0.62, ry=90):     # chapa de combinación
                losa(o, 0.070, 0.026, 0.0035, "satinado", "#2b2f33", re=0.004, canto=0.001, n=2)
                if o.fino:
                    for i in range(3):
                        with o.en(-0.018 + i * 0.012, 0, 0.0030):
                            o.caja(0.007, 0.012, 0.0014, "laton")
            for x, y, z, ry in ((0, 0.030, h, 0), (w / 2, -0.030, h * 0.50, 90)):      # asas
                with o.en(x, y, z, ry=ry):
                    o.tubo(curva([(-0.066, 0, 0.000), (-0.060, 0, 0.013), (-0.030, 0, 0.0165), (0.030, 0, 0.0165), (0.060, 0, 0.013), (0.066, 0, 0.000)], 2), 0.0068, "satinado", 6, "#2b2f33", aplasta=0.75)
            with o.en(0, -d / 2 + 0.034, h - 0.0015):              # asa telescópica, guardada
                losa(o, w * 0.46, 0.030, 0.0050, "satinado", "#2b2f33", re=0.008, canto=0.0015, n=2)
                with o.en(0, 0, 0.0045):
                    losa(o, w * 0.40, 0.020, 0.0110, "satinado", "#3a3f44", re=0.008, canto=0.004, n=2)
            equipaje(o, w / 2 + 0.0160, -0.030, h * 0.50 + 0.030, -90 + 8)
            if o.fino:                                             # el sello de la marca, un botón de latón con el volcán, y las raspaduras del aeropuerto
                with o.en(w / 2 - 0.066, d / 2 + 0.0002, 0.040, rx=-90):
                    losa(o, 0.034, 0.013, 0.0016, "laton", None, re=0.003, canto=0.0005, n=2); o.malla([(-0.0052, 0.0030, 0.0018), (-0.0012, -0.0034, 0.0018), (0.0012, -0.0034, 0.0018), (0.0052, 0.0030, 0.0018)], [(0, 1, 2), (0, 2, 3)], "satinado", "#6a4c22", 180)
                for i in range(12):
                    with o.en((0.5 - 0.13) * w * math.sin(i * 7.3), d / 2 + 0.00025, 0.030 + 0.012 * (i % 3) + (h - 0.09) * (i % 2), rx=-90, rz=35 * math.sin(i * 3.1)):
                        o.lamina(0.012 + 0.010 * abs(math.sin(i * 2.2)), 0.0006, "satinado", mezcla(c, "#ffffff", 0.45))
        for sx in (-1, 1):                                         # ruedas dobles con su horquilla
            for sy in (-1, 1):
                with o.en(sx * (w / 2 - 0.052), sy * (d / 2 - 0.050), 0):
                    with o.en(0, 0, 0.0240):
                        o.revolucion([(0.0160, 0), (0.0205, 0.0030), (0.0225, 0.0130)], "satinado", 7, "#2b2f33")
                    for e in (-1, 1) if o.fino else (1,):
                        with o.en(e * 0.0045 * o.fino - 0.0055 * (not o.fino), 0.004, 0.0190, ry=e * 90):
                            o.revolucion([(0.0190, 0), (0.0190, 0.0070), (0.0165, 0.0090), (0.0080, 0.0092), (0, 0.0080)], "mate", 8, ["#1c1c1c", "#1c1c1c", "#1c1c1c", "#8a8f93", "#8a8f93"], suave=45)
    return f


objeto("maleta_rigida", "Maleta rígida verde agua", "recibidor", medidas=(0.45, 0.26, 0.692), donde="de pie en el recibidor", max_tris=1450, v=3)(_maleta(0.45, 0.2508, 0.640, "#4a8a86"))
objeto("maleta_cabina", "Maleta de cabina arena", "recibidor", medidas=(0.37, 0.22, 0.572), donde="de pie junto a la grande", max_tris=1450, v=3)(_maleta(0.37, 0.2108, 0.520, "#d8c5a0"))


@objeto("maleta_cuero", "Maleta clásica de cuero", "recibidor", medidas=(0.60, 0.213, 0.43), donde="sobre el maletero", max_tris=1250, v=3)
def maleta_cuero(o):
    """De las de antes: cuero cosido con cantoneras, dos correas con hebilla, chapas de latón y asa forrada."""
    c, c2 = "#9a5f34", mezcla("#9a5f34", "#1a0f08", 0.45); w, d, h, k = 0.596, 0.200, 0.400, 5 if o.fino else 2
    with o.en(0, 0.100, h / 2, rx=90):
        losa(o, w, h, d, "cuero", c, re=0.030, canto=0.010, n=k, nc=1 + o.fino)
    lofta(o, [[(x, y, z + h / 2) for x, z in rect_redondo(w + e, h + e, 0.030, k)] for y, e in ((0.0310, 0.0), (0.0315, 0.0030), (0.0355, 0.0030), (0.0360, 0.0))], "laton", None, 40, tapas=(False, False))       # aro de la tapa
    for sx in (-1, 1):
        for sz in (-1, 1):                                         # cantoneras cosidas
            A = [(0.030 * math.cos(q), 0.030 * math.sin(q)) for q in np.linspace(0, PI / 2, k + 1)]
            P2 = [(0.0315 / 0.030 * x, 0.0315 / 0.030 * y) for x, y in A] + [(-0.030, 0.0315)] + [(-0.030 + 0.026 * math.sin(q), -0.030 + 0.026 * math.cos(q) + 0.0) for q in np.linspace(0, PI / 2, k + 1)] + [(0.0315, -0.030)]
            q2 = [(sx * (x + w / 2 - 0.030), sz * (y + h / 2 - 0.030)) for x, y in P2]; q2 = q2 if sx * sz > 0 else q2[::-1]
            with o.en(0, d / 2 + 0.0018, h / 2, rx=90):
                o.extrusion(q2, d + 0.0036, "cuero", c2, fondo=True)
    for s in (-1, 1):
        k2 = 4 if o.fino else 2; R = lambda x, e: [(x, y, z + h / 2 + 0.0005) for y, z in rect_redondo(d + e, h + e, 0.013, k2)]
        x0 = s * w * 0.25; lofta(o, [R(x0 - 0.0165, 0.0004), R(x0 - 0.0155, 0.0060), R(x0 + 0.0155, 0.0060), R(x0 + 0.0165, 0.0004)], "cuero", c2, 30, tapas=(False, False))
        with o.en(x0, d / 2 + 0.0034, h * 0.60):                   # hebilla y trabilla
            q = rect_redondo(0.042, 0.034, 0.005, 2); o.tubo([(x, 0, z) for x, z in q], 0.0021, "laton", 4, cerrado=True); o.tubo([(0, 0.0006, -0.017), (0, 0.0022, 0.016)], 0.0016, "laton", 4)
        with o.en(x0, d / 2 + 0.0046, h * 0.60 - 0.040):
            o.caja(0.037, 0.0030, 0.010, "cuero", mezcla(c2, "#ffffff", 0.10))
        with o.en(s * 0.075, d / 2 - 0.018, h, rz=0):              # chapas
            losa(o, 0.030, 0.026, 0.0035, "laton", re=0.003, canto=0.001, n=1)
    for s in (-1, 1):
        with o.en(s * 0.060, 0, h):
            losa(o, 0.024, 0.018, 0.0050, "laton", re=0.004, canto=0.0012, n=1)
    o.tubo(curva([(-0.060, 0, h + 0.003), (-0.056, 0, h + 0.018), (-0.030, 0, h + 0.0232), (0.030, 0, h + 0.0232), (0.056, 0, h + 0.018), (0.060, 0, h + 0.003)], 2), [0.0045, 0.0055, 0.0065, 0.0072, 0.0075, 0.0078, 0.0075, 0.0072, 0.0065, 0.0055, 0.0045], "cuero", 7, CUERO_OSC)
    if o.fino:
        q = [(x, z + h / 2) for x, z in rect_redondo(w - 0.030, h - 0.030, 0.018, 3)]
        for y in (d / 2 + 0.0004, -d / 2 - 0.0004):
            pespunte(o, [(x, y, z) for x, z in [*q, q[0]]], "#e6cf9a", r=0.0008, paso=0.0085, mat="cuero")
        for sx in (-1, 1):
            for sz in (-1, 1):                                     # cantoneras: su costura y un remache; el cuero ya se peló en la mera punta
                for y in (d / 2 + 0.0038,):
                    pespunte(o, [(sx * (w / 2 - 0.0565 + 0.0225 * math.sin(a)), y, h / 2 + sz * (h / 2 - 0.0565 + 0.0225 * math.cos(a))) for a in np.linspace(0, PI / 2, 9)], "#e6cf9a", r=0.0008, paso=0.0060, mat="cuero")
                    with o.en(sx * (w / 2 - 0.018), y - 0.0004, h / 2 + sz * (h / 2 - 0.018), rx=-90):
                        o.revolucion([(0.0042, 0), (0.0036, 0.0016), (0, 0.0022)], "laton", 12, suave=60)
                    for i in range(5):
                        a = PI / 4 + (i - 2) * 0.20; o.tubo([(sx * (w / 2 - 0.030 + 0.0316 * math.cos(a) - 0.004), y - 0.0003, h / 2 + sz * (h / 2 - 0.030 + 0.0316 * math.sin(a) - 0.004)), (sx * (w / 2 - 0.030 + 0.0318 * math.cos(a + 0.12)), y - 0.0012, h / 2 + sz * (h / 2 - 0.030 + 0.0318 * math.sin(a + 0.12)))], 0.0007, "cuero", 3, "#b98a5c")
        for s in (-1, 1):                                          # hoyos de la correa y su punta
            for k in range(4):
                with o.en(s * w * 0.25, d / 2 + 0.0031, h * 0.60 - 0.062 - k * 0.022, rx=-90):
                    o.revolucion([(0.0019, 0), (0.0018, 0.0002), (0, 0.0002)], "cuero", 8, "#1c120b")
        equipaje(o, -0.036, 0.0, h + 0.0225, 24, mezcla(CUERO, "#c98a52", 0.5), acuesta=74)


@objeto("bolso_viaje", "Bolso de lona y piel", "recibidor", medidas=(0.52, 0.27, 0.39), donde="sobre el maletero o la cama", max_tris=1210, v=3)
def bolso_viaje(o):
    """Bolso de fin de semana: lona que se vence entre las costuras, fondo de piel, cierre de latón y asas remachadas."""
    m, n = (30, 12) if o.fino else (18, 7); W = 0.250

    def sec(x, sale=0.0, a0=None, a1=None, mm=m, cierra=True):
        t = x / W; fin = 1 - 0.10 * abs(t) ** 6; A = np.linspace(0, 2 * PI, mm + 1)[:-1] if cierra else np.linspace(a0, a1, mm + 1); out = []
        for a in A:
            ca, sa = math.cos(a), math.sin(a); y = (0.122 + sale) * fin * math.copysign(abs(ca) ** 0.62, ca); z = 0.134 + (0.134 + sale) * math.copysign(abs(sa) ** 0.58, sa)
            if sa > 0:
                z -= 0.020 * sa * (1 - t * t) + 0.004 * math.sin(x * 38) * sa; y *= 1 - 0.20 * max(0, sa - 0.45)
            y += 0.0040 * math.sin(x * 30 + a * 3) * abs(ca); out.append((x, y, max(0.0005 if not sale else 0.0, z)))
        return out
    X = W * np.sin(np.linspace(-PI / 2, PI / 2, n)) * 0.985
    lofta(o, [sec(x) for x in X], "textil", "#cdbb93", 70)
    mm = 16 if o.fino else 9; F = [sec(x * 1.008, 0.0050, -PI - 0.22, 0.22, mm, False) for x in X]; P = np.array([p for r in F for p in r]); T = _malla_rejilla(n, mm + 1); q = P[T]; nn = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); T = T if (nn * (q.mean(1) - [0, 0, 0.13])).sum() > 0 else T[:, [0, 2, 1]]
    o.malla(P, T, "cuero", CUERO, 70)
    for j in (0, mm):                                              # vivo donde se une la piel con la lona
        o.tubo([r[j] for r in F], 0.0024, "cuero", 4, CUERO_OSC)
    for s in (-1, 1):                                              # costura cordón de las cabeceras
        r = sec(s * W * 0.985, 0.0015, mm=16); o.tubo(r, 0.0032, "cuero", 4, CUERO_OSC, cerrado=True)
        o.tubo(curva([(-0.115, s * 0.1235, 0.045), (-0.112, s * 0.1265, 0.180), (-0.088, s * 0.112, 0.290), (-0.045, s * 0.075, 0.372), (0.045, s * 0.075, 0.372), (0.088, s * 0.112, 0.290), (0.112, s * 0.1265, 0.180), (0.115, s * 0.1235, 0.045)], 5 if o.fino else 2), 0.0095, "cuero", 5, CUERO, aplasta=0.42)
        for x in (-0.114, 0.114):
            with o.en(x, s * 0.1275, 0.115, rx=-90 * s):
                o.revolucion([(0.0052, 0), (0.0045, 0.0022), (0, 0.0028)], "laton", 7)
    zx = [max(p[2] for p in sec(x)) for x in X]; zt = lambda x: float(np.interp(x, X, zx)) + 0.0014; Z = np.unique(np.concatenate([[-0.205, 0.205], X[np.abs(X) < 0.205]])); nz = len(Z) - 1
    for e, c, dz in ((0.0125, mezcla("#cdbb93", "#6a5a3a", 0.35), 0.0), (0.0032, "#b8923f", 0.0012)):
        o.malla([(x, y, zt(x) + dz) for x in Z for y in (-e, e)], [t for i in range(nz) for t in ((2 * i, 2 * i + 2, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 1))], "textil" if dz == 0 else "laton", c if dz == 0 else None, 60)
    with o.en(0.196, 0.004, zt(0.196) + 0.003, rz=14):
        o.caja(0.036, 0.008, 0.0030, "cuero", CUERO)
    if o.fino:
        for s in (-1, 1):                                          # jareta cosida en cada cabecera, con su argolla para la correa
            for k in (0.90, 0.80):
                r = sec(s * W * 0.985, -0.0135 * (1 if k > 0.85 else 2.2), mm=22); pespunte(o, [(x + s * 0.0012, y, z) for x, y, z in [*r, r[0]]], "#8a764c", r=0.0008, paso=0.008)
            with o.en(s * (W + 0.0015), 0, 0.176, ry=90 * s):
                losa(o, 0.034, 0.024, 0.0040, "cuero", CUERO, re=0.004, canto=0.001, n=1)
            o.tubo([(s * (W + 0.0050 + 0.0100 * math.sin(q) ** 2), 0.0130 * math.cos(q), 0.180 - 0.0130 * math.sin(q)) for q in np.linspace(0, 2 * PI, 15)[:-1]], 0.0016, "laton", 5, cerrado=True)
        for s in (-1, 1):                                          # doble costura a lo largo de las asas y del fondo de piel
            for e in (-0.0060, 0.0060):
                pespunte(o, [(x + e * (1 if abs(x) > 0.08 else 0), s * (y + 0.0042), z + (e if abs(x) <= 0.08 else 0)) for x, y, z in curva([(-0.112, 0.1265, 0.180), (-0.088, 0.112, 0.290)], 4)], "#e6cf9a", r=0.0007, paso=0.007, mat="cuero")


@objeto("charola_llaves", "Charolita de piel", "recibidor", medidas=(0.20, 0.15, 0.025), donde="repisa de entrada o consola", max_tris=330, v=2)
def charola_llaves(o):
    """Piel doblada en las esquinas y sujeta con broches: el fondo queda plano y las paredes se abren."""
    k = 5 if o.fino else 3; al = lambda x, y, w, d: 1.0 + 0.16 * (abs(x) / (w / 2) * abs(y) / (d / 2)) ** 3
    R = lambda w, d, r, z: [(x, y, z * al(x, y, w, d) if z > 0.006 else z) for x, y in rect_redondo(w, d, r, k)]
    lofta(o, [R(0.166, 0.116, 0.010, 0.0), R(0.174, 0.124, 0.012, 0.0014), R(0.1960, 0.1460, 0.019, 0.0195), R(0.2000, 0.1500, 0.020, 0.0212), R(0.1975, 0.1475, 0.020, 0.0220), R(0.1720, 0.1220, 0.012, 0.0050), R(0.1640, 0.1140, 0.010, 0.0036)], "cuero", [CUERO_OSC, CUERO_OSC, CUERO_OSC, CUERO_OSC, CUERO, CUERO, CUERO], 50)
    for sx in (-1, 1):
        for sy in (-1, 1):
            with o.en(sx * 0.0880, sy * 0.0630, 0.0135, rz=math.degrees(math.atan2(sy, sx)), ry=62):
                o.revolucion([(0.0042, 0), (0.0036, 0.0018), (0, 0.0024)], "laton", 7)
    if o.fino:
        q = rect_redondo(0.1905, 0.1405, 0.018, 4); pespunte(o, [(x, y, 0.0182 * al(x, y, 0.1905, 0.1405)) for x, y in [*q, q[0]]], "#e6cf9a", r=0.0006, paso=0.0055, mat="cuero")


@objeto("tarjeta_llave", "Llave del cuarto en su funda", "recibidor", medidas=(0.092, 0.062, 0.004), donde="charolita, buró, consola", max_tris=80, v=2)
def tarjeta_llave(o):
    with o.en(0.002, 0.002, 0):                                    # funda de papel con su muesca para el dedo
        P = [(-0.044, -0.029), (0.044, -0.029), (0.044, -0.009), *[(0.044 - 0.007 * math.sin(q), -0.009 * math.cos(q)) for q in np.linspace(0, PI, 5)[1:-1]], (0.044, 0.009), (0.044, 0.029), (-0.044, 0.029)]
        o.extrusion(P, 0.0015, "papel", "#e9dfc6")
    with o.en(0, 0, 0.0016, rz=3):
        o.extrusion(rect_redondo(0.086, 0.054, 0.0040, 3), 0.0011, IMP, uv=ATLAS.uv("tarjeta"))
    if o.fino:                                                     # pestañas pegadas de la funda y su filete dorado
        for y in (-0.0245, 0.0245):
            with o.en(0.002, y + 0.002, 0.0015):
                o.caja(0.084, 0.0004, 0.0002, "papel", "#c9b98f")


@objeto("llavero_borla", "Llavero con borla", "recibidor", donde="charolita o manija", max_tris=530, v=3)
def llavero_borla(o):
    anillo(o, 0.0140, 0.0013, "laton", n=14, lados=5, z=0.0022)
    for i in range(3):                                             # cadenita
        with o.en(0.0180 + i * 0.0062, 0.0008 * i, 0.0024, rx=90 * (i % 2)):
            q = [(0.0042 * math.cos(a), 0.0026 * math.sin(a), 0) for a in np.linspace(0, 2 * PI, 8)[:-1]]; o.tubo(q, 0.0008, "laton", 3, cerrado=True)
    with o.en(0.0340, 0.0030, 0.0078, ry=-90, rx=0):
        borla(o, 0.052, 0.0072, "textil", "coral", mezcla("coral", "#ffffff", 0.30))
    with o.en(-0.0310, -0.0040, 0):                                # medalla con el volcán
        o.revolucion([(0, 0.0004), (0.0160, 0), (0.0172, 0.0008), (0.0172, 0.0024), (0.0160, 0.0032), (0.0148, 0.0026), (0, 0.0026)], "laton", 12, suave=40)
        o.malla([(-0.0090, -0.0050, 0.0030), (-0.0018, 0.0070, 0.0034), (0.0018, 0.0070, 0.0034), (0.0090, -0.0050, 0.0030)], [(0, 3, 2), (0, 2, 1)], "laton", "#7a5a28", 180)
    o.tubo([(-0.0150, -0.0015, 0.0022), (-0.0118, 0.0, 0.0030)], 0.0012, "laton", 4)


@objeto("paraguas", "Paraguas de bastón", "recibidor", medidas=(0.086, 0.11, 0.90), donde="paragüero o perchero", max_tris=560, v=2)
def paraguas(o):
    """Cerrado y enrollado: ocho gajos que se tuercen, cincho con botón, contera de latón y puño de nogal en gancho."""
    n = 32 if o.fino else 12; Z = [(0.062, 0.0045), (0.115, 0.020), (0.20, 0.0290), (0.36, 0.0370), (0.52, 0.0400), (0.575, 0.0330), (0.62, 0.0370), (0.672, 0.0300), (0.700, 0.0110)]
    A = []
    for z, r in Z:
        A.append([(r * (1 + 0.16 * math.cos((8 if o.fino else 6) * a)) * math.cos(a + z * 2.4), r * (1 + 0.16 * math.cos((8 if o.fino else 6) * a)) * math.sin(a + z * 2.4), z) for a in np.linspace(0, 2 * PI, n + 1)[:-1]])
    lofta(o, A, "textil", "#24424e", 45)
    o.revolucion([(0.0350, 0.566), (0.0365, 0.568), (0.0365, 0.583), (0.0350, 0.585)], "textil", 14, "#1b323b")
    with o.en(0.0362, 0, 0.5755, ry=90):
        o.revolucion([(0.0062, 0), (0.0055, 0.0020), (0, 0.0026)], "laton", 8)
    o.tubo([(0, 0, 0), (0, 0, 0.002), (0, 0, 0.066)], [0.0026, 0.0036, 0.0052], "laton", 7); o.tubo([(0, 0, 0.695), (0, 0, 0.712), (0, 0, 0.716), (0, 0, 0.735)], [0.0120, 0.0125, 0.0098, 0.0098], "laton", 7)
    p = curva([(0, 0, 0.73), (0, 0, 0.82), (0, 0.004, 0.858), (0, 0.022, 0.886), (0, 0.044, 0.888), (0, 0.060, 0.868), (0, 0.0625, 0.835)], 3 if o.fino else 1); o.tubo(p, np.linspace(0.0090, 0.0108, len(p)), "madera_obj", 6, "nogal")


@objeto("paraguero", "Paragüero de latón y fibra", "recibidor", medidas=(0.23, 0.23, 0.50), donde="rincón del recibidor", max_tris=560, v=3)
def paraguero(o):
    n = 22
    redondo(o, [(0.1020, 0.012), (0.1055, 0.20), (0.1110, 0.484)], "mimbre", n, TEJIDO, suave=80); redondo(o, [(0.1070, 0.486), (0.0990, 0.020), (0, 0.020)], "mimbre", n, mezcla(TEJIDO, "#2a1a0a", 0.4))
    o.revolucion([(0, 0.001), (0.1000, 0), (0.1045, 0.0020), (0.1055, 0.0180), (0.1035, 0.0200)], "laton", n, suave=40); o.revolucion([(0.1115, 0.4780), (0.1145, 0.4800), (0.1150, 0.4960), (0.1120, 0.5000), (0.1075, 0.4985), (0.1065, 0.4840)], "laton", n, suave=45)
    if o.fino:                                                     # trenza de amarre
        for z in (0.06, 0.43):
            r = 0.1052 + 0.0065 * z / 0.48
            for f in (0, PI):                                      # dos cabos que se cruzan
                o.tubo([((r + 0.0012 * math.cos(q * 26 + f)) * math.cos(q), (r + 0.0012 * math.cos(q * 26 + f)) * math.sin(q), z + 0.0032 * math.sin(q * 26 + f)) for q in np.linspace(0, 2 * PI, 157)[:-1]], 0.0026, "mimbre", 4, mezcla(TEJIDO, "#6a4a24", 0.25 if f else 0.5), cerrado=True)


@objeto("periodico", "Periódico del día doblado", "recibidor", medidas=(0.31, 0.235, 0.02), donde="afuera de la puerta o en la mesa", max_tris=340, v=3)
def periodico(o):
    doblada(o, 0.31, 0.232, 0.0165, "papel", "#ddd6c6", capas=4, nx=3 if o.fino else 1, sem=2, arruga=0.0012, vence=0.0014)
    u = ATLAS.uv("diario"); w, l = 0.31, 0.232; m = 10 if o.fino else 3
    f = lambda x, y: 0.0168 + 0.0012 * (np.sin(x / w * 2 * 2.6 + 3.4) + 0.7 * np.sin(y / l * 2 * 3.3 + x / w * 2 * 1.4 + 5.8)) - 0.0014 * np.abs(x / w * 2) ** 3 - 0.00084 * np.clip(-y / l * 2, 0, 1) ** 3
    o.lamina(0.302, 0.219, IMP, uv=(u[0], u[1], u[2], u[1] + (u[3] - u[1]) * 0.54), nx=m, ny=m, f=f, suave=60)


@objeto("bolsa_compras", "Bolsa de La Tiendita", "recibidor", medidas=(0.26, 0.12, 0.42), donde="recibidor, sobre el maletero o la cama", max_tris=450, v=3)
def bolsa_compras(o):
    """Papel grueso con fuelles marcados a los lados, boca doblada hacia adentro, cordón torcido y papel de china que asoma."""
    c, c2 = "#f3e6d2", "#dcc9ac"
    A = lambda q, z, k=0.0: [(0.130 - k, -0.060, z), (0.130 - k, 0.060, z), (-0.130 + k, 0.060, z), (-0.130 + k, -0.060, z)] if q is None else [(0.130 - k, -0.060 + k, z), (0.130 - k - q, 0, z), (0.130 - k, 0.060 - k, z), (0, 0.0600 - k, z), (-0.130 + k, 0.060 - k, z), (-0.130 + k + q, 0, z), (-0.130 + k, -0.060 + k, z), (0, -0.0600 + k, z)]
    def B(q, z, k=0.0):                                            # el papel no es tabla: las caras se vencen un poco hacia adentro y la boca ondula
        t = z / 0.330; return [(x * (1 - 0.006 * t), y - math.copysign(0.0042 * math.sin(PI * min(1, t) ** 0.8), y) * (abs(x) < 0.01), h + (0.0045 * t * (-1 if abs(x) < 0.01 else 0.4 if y > 0 else 0.8) if t > 0.8 else 0)) for x, y, h in A(q, z, k)]
    lofta(o, [B(0.0, 0.0), B(0.004, 0.08), B(0.014, 0.20), B(0.020, 0.330)], "papel", c, 28, tapas=(True, False)); lofta(o, [B(0.020, 0.330), B(0.020, 0.3302, 0.0016), B(0.020, 0.296, 0.0034)], "papel", [c, c, c2], 28, tapas=(False, False))
    for s in (0, 180):
        with o.en(rz=s):
            cara(o, "bolsa_compras", 0.246, 0.315, y=0.0607, z=0.008)
    for s in (-1, 1):                                              # cordón torcido, con sus ojillos
        p = curva([(-0.050, s * 0.0540, 0.300), (-0.050, s * 0.0540, 0.345), (-0.032, s * 0.0540, 0.400), (0, s * 0.0540, 0.4165), (0.032, s * 0.0540, 0.400), (0.050, s * 0.0540, 0.345), (0.050, s * 0.0540, 0.300)], 2); o.tubo(p, 0.0032, "textil", 5, "#c4643f", tapas=False)
        if o.fino:
            L = np.linspace(0, len(p) - 1, 60); q = np.array([[np.interp(t, range(len(p)), np.asarray(p)[:, k]) for k in range(3)] for t in L]); o.tubo([a_ + [0.0022 * math.cos(i * 1.3), 0.0022 * math.sin(i * 1.3), 0] for i, a_ in enumerate(q)], 0.0016, "textil", 3, "#e08a5f", tapas=False)
    g = np.random.default_rng(6); n = 34 if o.fino else 12         # papel de china: puntas flojas que se abren hacia afuera, cada una a su altura
    for k, (cc, y0) in enumerate((("#f7f2e6", 0.018), ("#f3c9b2", -0.016))):
        W = (0.285, 0.322, 0.350, 1) if o.fino else (0.285, 0.328, 1); f = len(W); lado = 1 if y0 > 0 else -1; P = []
        for i in range(n + 1):
            u = i / n; al = 0.344 + 0.030 * abs(math.sin(u * 7.2 + 1.3 * k)) ** 1.6 + 0.008 * math.sin(u * 23 + k) + g.uniform(-0.002, 0.002); on = 0.011 * math.sin(u * 19 + k) + 0.007 * math.sin(u * 41 + 2 * k) + 0.004 * math.sin(u * 8)
            for z in W:
                z = al if z == 1 else min(z, al - 0.006); q = max(0.0, (z - 0.322) / 0.05); P.append(((-0.108 + 0.216 * u) * (1 + 0.05 * q), y0 + on * (1 + 0.3 * q) + lado * 0.022 * q * q, z))
        o.malla(P, [t for i in range(n) for j in range(f - 1) for t in ((i * f + j, (i + 1) * f + j, (i + 1) * f + j + 1), (i * f + j, (i + 1) * f + j + 1, i * f + j + 1))], "papel", cc, 50)


@objeto("sombrero_palma", "Sombrero de palma", "recibidor", medidas=(0.384, 0.415, 0.11), donde="perchero, cama, terraza", max_tris=570, v=2)
def sombrero_palma(o):
    ala_sombrero(o)


@objeto("bolsa_playa", "Bolsa de playa tejida", "recibidor", medidas=(0.46, 0.20, 0.52), donde="perchero, clóset, terraza", max_tris=1200, v=3)
def bolsa_playa(o):
    """Palma tejida con franja, boca que cuelga un poco al centro, asas de piel cosidas y la toalla enrollada adentro."""
    k = 7 if o.fino else 2; c, c2 = "#d8bf8c", "#1f7f86"

    def R(z, q=0.0):
        t = z / 0.33; w, d = 0.375 + 0.085 * t - 2 * q, 0.150 + 0.046 * t - 2 * q
        return [(x + 0.003 * math.sin(z * 40 + y * 30), y * (1 + 0.035 * math.sin(PI * min(1, t)) * (1 - abs(x) / (w / 2))), z - 0.016 * max(0, t - 0.6) / 0.4 * (1 - (2 * x / w) ** 2)) for x, y in rect_redondo(w, d, 0.052, k)]
    Z = [(0.0, 0.010, c), (0.005, 0.002, c), (0.099, 0, c), (0.101, -0.0008, c2), (0.159, -0.0008, c2), (0.161, 0, c), (0.171, -0.0008, c2), (0.183, -0.0008, c2), (0.185, 0, c), (0.326, 0, c), (0.330, 0.003, c)]
    lofta(o, [R(z, q) for z, q, _ in Z], "mimbre", [q for *_, q in Z], 60, tapas=(True, False)); lofta(o, [R(0.330, 0.003), R(0.320, 0.007), R(0.20, 0.009)], "mimbre", mezcla(c, "#5a4020", 0.45), 60, tapas=(False, False))
    o.tubo([(x, y, z + 0.001) for x, y, z in R(0.3285)], 0.0048, "mimbre", 3, mezcla(c, "#8a6a3a", 0.35), cerrado=True)
    for s in (-1, 1):
        o.tubo(curva([(-0.100, s * 0.0985, 0.235), (-0.100, s * 0.1010, 0.330), (-0.066, s * 0.066, 0.455), (0, s * 0.034, 0.5125), (0.066, s * 0.066, 0.455), (0.100, s * 0.1010, 0.330), (0.100, s * 0.0985, 0.235)], 5 if o.fino else 2), 0.0068, "cuero", 5 if o.fino else 4, CUERO, aplasta=0.6)
        for x in (-0.100, 0.100):
            with o.en(x, s * 0.0955, 0.245, rx=-90 * s):
                losa(o, 0.028, 0.046, 0.0050, "cuero", CUERO, re=0.008, canto=0.001, n=2)
                if o.fino:
                    pespunte(o, [(a_, b_, 0.0052) for a_, b_ in [*rect_redondo(0.022, 0.040, 0.006, 2), rect_redondo(0.022, 0.040, 0.006, 2)[0]]], "#e6cf9a", r=0.0006, paso=0.005, mat="cuero")
    with o.en(0.040, 0.004, 0.262, ry=-7, rz=3):
        enrollada(o, 0.055, 0.290, "rizo", "#f3ead8", 2.0, nx=1, sem=3, seg=5, cenefa=("#c4643f", 0.012))
    with o.en(-0.150, 0.0940, 0.330):                              # borla de adorno
        borla(o, 0.085, 0.0095, "textil", "#c4643f", "#e8a27a")


@objeto("espejito_sol", "Espejo de sol en fibra", "recibidor", medidas=(0.46, 0.016, 0.46), donde="muro del recibidor", max_tris=1010, v=2)
def espejito_sol(o):
    """Rayos de fibra de dos largos, aro trenzado y luna biselada."""
    with o.en(0, 0, 0.23, rx=-90):
        n = 40 if o.fino else 32
        for i in range(n):
            a = 2 * PI * i / n; L = (0.2290, 0.1900, 0.2110, 0.1900)[i % 4]; ca, sa = math.cos(a), math.sin(a)
            o.tubo([(0.120 * ca, 0.120 * sa, 0.0062), (0.165 * ca, 0.165 * sa, 0.0072), (L * ca, L * sa, 0.0056)], [0.0062, 0.0066, 0.0022], "mimbre", 3, mezcla(TEJIDO, "#8a5f2f", 0.30 * (i % 3) / 2), aplasta=0.75, tapas=False)
        for f in (0, PI):                                          # trenza de dos cabos
            o.tubo([((0.1240 + 0.0050 * math.cos(q * 17 + f)) * math.cos(q), (0.1240 + 0.0050 * math.cos(q * 17 + f)) * math.sin(q), 0.0120 + 0.0040 * math.sin(q * 17 + f)) for q in np.linspace(0, 2 * PI, (102 if o.fino else 34) + 1)[:-1]], 0.0056, "mimbre", 3, mezcla(TEJIDO, "#6a4420", 0.35), cerrado=True)
        o.revolucion([(0.1190, 0.0130), (0.1150, 0.0150), (0.1115, 0.0135)], "madera_obj", 22, "nogal", suave=60); o.revolucion([(0.1125, 0.0128), (0.1040, 0.0142), (0, 0.0143)], "espejo", 22, suave=8)
