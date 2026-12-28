# RLR · Isla La Encantada — Ricardo López Reyero
# Familia HABITACIÓN: lo que hace que un cuarto de hotel se vea servido y habitado. Aquí viven el atlas de impresos
# (lo comparte la familia «bano»), las ayudas de modelado y las secciones «puerta» y «recibidor». Las demás:
# habitacion_closet.py, habitacion_cama.py, habitacion_mesa.py (buró, minibar, consola, escritorio, salita) y
# habitacion_terraza.py. Medidas reales en metros; todos los textos, nombres y etiquetas son inventados.
import math

import numpy as np

from lib import PI, Atlas, circulo, curva, fuente, mezcla, objeto, rect_redondo, texto_centrado

_RLR = "Ricardo López Reyero"
ATLAS = Atlas("habitacion", lado=2048)
IMP = ATLAS.material
ISLA, ORO, TINTA, HUESO, NOCHE = "ISLA LA ENCANTADA", "#b8975a", "#23323a", "#f4efe2", "#16333c"
CUERO, CUERO_OSC, TEJIDO = "#a8703f", "#4a2f1e", "#c9ab78"


# ── Atlas ───────────────────────────────────────────────────────────────────────────────────────────────────
def volcan(d, x, y, r, c=ORO, g=2):
    """El sello de la isla: círculo con el volcán y dos olas."""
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
            while d.textlength(li, font=f) > w - 2.6 * m and T > 7:
                T -= 1; f = fuente(estilo, T)
            texto_centrado(d, w / 2, y, li, f, tinta); y += T * 1.25
        if titulo:
            d.line([w * 0.36, y + T * 0.2, w * 0.64, y + T * 0.2], fill=oro, width=max(1, w // 200)); y += T * 0.55
        q = cuerpo or max(7, int(w * 0.05))
        for li in renglones:
            if y > h - m - q * 2.4:
                break
            chico = li.startswith("#")
            f = fuente("sans_b" if chico else "serif", int(q * (0.85 if chico else 1)))
            texto_centrado(d, w / 2, y, li[1:].upper() if chico else li, f, oro if chico else tinta); y += q * 1.5
        if pie:
            f = fuente("sans", max(6, int(w * 0.034)))
            texto_centrado(d, w / 2, h - m - max(6, int(w * 0.034)) * 1.7, pie, f, oro)
    return pinta


def frasco_et(nombre, sub, fondo="#f3efe6", tinta=TINTA):
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill=fondo)
        volcan(d, w / 2, h * 0.2, w * 0.13, ORO, 2)
        T = int(w * 0.15); f = fuente("serif_b", T)
        while d.textlength(nombre, font=f) > w * 0.86:
            T -= 1; f = fuente("serif_b", T)
        texto_centrado(d, w / 2, h * 0.38, nombre, f, tinta)
        texto_centrado(d, w / 2, h * 0.54, sub, fuente("cursiva", int(w * 0.095)), tinta)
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
                        texto_centrado(d, (j + 0.5) * a, i * b + b * 0.24, letras[k], fuente("sans_b", int(min(a, b) * 0.44)), tinta)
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
    d.text((w * 0.04, h * 0.215), "Hoy, mar en calma y luna llena", font=fuente("serif_b", int(w * 0.058)), fill="#1c1c1c")
    for x0, y0, n in ((0.67, 0.31, 14), (0.04, 0.61, 18), (0.36, 0.61, 18), (0.67, 0.61, 18)):
        for i in range(n):
            y = h * (y0 + i * 0.019)
            if y < h * 0.97:
                d.line([w * x0, y, w * (x0 + 0.29 - 0.05 * ((i * 5) % 3 == 0)), y], fill="#8b877c", width=1)


def _mapa(d, w, h):
    d.rectangle([0, 0, w, h], fill="#cfe6e4")
    pts = [(w * (0.5 + (0.36 + 0.05 * math.sin(3 * a) + 0.03 * math.cos(5 * a)) * math.cos(a)), h * (0.54 + (0.32 + 0.05 * math.cos(2 * a)) * math.sin(a))) for a in np.linspace(0, 2 * PI, 60)]
    d.polygon(pts, fill="#efe2bf", outline="#b8975a"); c = [(w * 0.5 + (x - w * 0.5) * 0.82, h * 0.54 + (y - h * 0.54) * 0.82) for x, y in pts]
    d.polygon(c, fill="#bcd0a0")
    d.ellipse([w * 0.44, h * 0.40, w * 0.60, h * 0.58], fill="#9a8f78"); d.ellipse([w * 0.49, h * 0.455, w * 0.55, h * 0.52], fill="#5fb0b4")
    d.line(c + [c[0]], fill="#ffffff", width=3)
    for i, (x, y) in enumerate(((0.28, 0.5), (0.36, 0.72), (0.62, 0.74), (0.72, 0.5), (0.5, 0.3))):
        d.ellipse([w * x - 7, h * y - 7, w * x + 7, h * y + 7], fill="#c4643f"); texto_centrado(d, w * x, h * y - 6, str(i + 1), fuente("sans_b", 9), "#ffffff")
    texto_centrado(d, w / 2, h * 0.03, "Isla La Encantada", fuente("serif_b", int(w * 0.075)), "#16333c")


def _partitura_lomo(cols):
    def pinta(d, w, h):
        a = w / len(cols)
        for i, (c, t) in enumerate(cols):
            d.rectangle([i * a, 0, (i + 1) * a, h], fill=c); d.rectangle([i * a + a * 0.2, h * 0.1, (i + 1) * a - a * 0.2, h * 0.12], fill=t); d.rectangle([i * a + a * 0.35, h * 0.2, i * a + a * 0.65, h * 0.75], fill=t)
    return pinta


C = ATLAS.celda
for _n in "0123456789":
    C("n" + _n, 64, 88, _digito(_n))
C("no_molestar", 110, 300, impreso("Shhh…|estamos|soñando", ("por favor,", "no molestar"), NOCHE, "#f1e6cc", t=20, cuerpo=13))
C("arreglar", 110, 300, impreso("Estamos|en la|playa", ("por favor,", "arreglar el cuarto"), "#e9d9b6", TINTA, "#a8602c", t=20, cuerpo=11))
C("tarjeta", 190, 120, impreso("Isla La Encantada", ("acerca tu llave",), NOCHE, "#f1e6cc", pie="", t=17, cuerpo=11))
C("bienvenida", 220, 300, impreso("Bienvenidos|a casa", ("Su cuarto los esperaba.", "El mar está a treinta pasos", "y la cena se sirve", "cuando ustedes digan.", "", "Con cariño,", "la gente de la isla"), t=24, cuerpo=13))
C("menu_almohadas", 180, 250, impreso("Menú de|almohadas", ("#pluma de ganso", "suave y alta", "#lino y lavanda", "para dormir ya", "#cervical", "firme", "#marque el 7"), "#efe6d2", t=20, cuerpo=11))
C("carta_minibar", 180, 300, impreso("Minibar", ("#con cortesía de la casa", "Café de altura y tés", "Agua de manantial", "Frutas de temporada", "#para antojarse", "Cacao de la isla", "Nueces con sal de mar", "Plátano con limón", "#para brindar", "Mezcal Volcán Dormido", "Ron Arrecife", "Ginebra Laguna Clara"), t=22, cuerpo=11))
C("lista_lavado", 180, 250, impreso("Lavandería", ("Camisa ........ 1  2  3", "Vestido ....... 1  2  3", "Pantalón ...... 1  2  3", "Lino .............. 1  2  3", "Traje de baño  1  2  3", "", "lista en cuatro horas"), "#ffffff", t=20, cuerpo=11))
C("bolsa_lavado", 200, 160, impreso("lavandería", (), "#efe8d8", TINTA, TINTA, pie="", marco=False, t=24, estilo="cursiva"))
C("bolsa_compras", 200, 260, impreso("La Tiendita", ("cosas bonitas de la isla",), "#f3e6d2", "#c4643f", "#c4643f", t=26, cuerpo=12))
C("diario", 300, 400, _diario)
C("guia", 220, 300, impreso("Guía del|huésped", ("Todo lo que puede", "hacer hoy y lo que", "no tiene que hacer"), NOCHE, "#f1e6cc", t=26, cuerpo=13))
C("hoja_carta", 210, 300, impreso("", (), "#fbf8f0", pie=ISLA, marco=False))
C("sobre", 220, 120, impreso("", (), "#f6f0e0", marco=False, pie=""))
C("cuaderno_l", 180, 250, impreso("Bitácora|de viaje", (), "#c4643f", "#f6ead2", "#f0cf96", t=22))
C("mapa", 400, 300, _mapa)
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
C("telefono", 96, 128, _teclado("#1c1e20", "#eceae4", "#23323a", 5, 3, ["1", "2", "3", "4", "5", "6", "7", "8", "9", "*", "0", "#", "✆", "☼", "♨"]))
C("botones", 60, 170, _teclado("#1b1d1f", "#3c4246", "#f0f0f0", 8, 3, ["◦", "", "", "1", "2", "3", "4", "5", "6", "7", "8", "9", "+", "", "+", "-", "", "-"]))
C("papel_liso", 40, 40, impreso("", (), "#f7f3e8", sello=False, marco=False, pie=""))
C("paginas", 220, 150, lambda d, w, h: (d.rectangle([0, 0, w, h], fill="#f6f0e1"), [d.line([w * (0.06 + 0.5 * q), h * (0.12 + i * 0.055), w * (0.44 + 0.5 * q - 0.12 * ((i * 7 + q) % 5 == 0)), h * (0.12 + i * 0.055)], fill="#77736a", width=1) for q in (0, 1) for i in range(15)]))
for _k, (_a, _b, _f, _t) in {
    "champu": ("Champú", "flor de sal", "#f3efe6", TINTA), "acond": ("Acondicionador", "coco y neroli", "#e6ece6", TINTA), "gel": ("Gel de baño", "vetiver y lima", "#dfe9ea", TINTA),
    "crema": ("Crema corporal", "cacao y mango", "#f0e2cf", TINTA), "jabon_l": ("Jabón de manos", "hoja de limón", "#eef0dc", TINTA), "sales": ("Sales de mar", "lavanda isleña", "#e8e2ee", TINTA),
    "aceite_c": ("Aceite", "coco y romero", "#f3e8cc", TINTA), "bloqueador": ("Sol amable", "protector FPS 50", "#f6c86a", "#7a3a12"), "bruma": ("Bruma", "para almohada", "#dfe6ef", TINTA), "repelente": ("Noche sin zum", "citronela", "#cfe0c0", TINTA),
}.items():
    C("et_" + _k, 120, 150, frasco_et(_a, _b, _f, _t))
for _k, (_a, _b, _f, _t) in {
    "platano": ("Plátano macho", "sal y limón", "#f0c94a", "#4a2a10"), "nuez": ("Nuez y miel", "tostada en leña", "#a8643a", "#fbeed2"), "cacao": ("Cacao 70 %", "sal de mar", "#3a2018", "#e9c98a"),
    "galleta": ("Galletas", "de coco", "#e8efe6", "#2f5a4a"), "yuca": ("Yuca crujiente", "chile y piña", "#d8573a", "#fdf0d8"), "mango": ("Mango seco", "del huerto", "#ee8f2a", "#4a1f08"),
    "te_verde": ("Té verde", "hoja entera", "#7fa06a", "#fbf6e6"), "te_negro": ("Té negro", "vainilla", "#5a2f2a", "#f3e0c0"), "manzanilla": ("Manzanilla", "y miel", "#e8c65a", "#4a3a10"),
    "agua_coco": ("Agua de coco", "bien fría", "#e6f1ee", "#2a6a5a"), "quina": ("Tónica", "de quina", "#24424e", "#e9d9b0"), "refresco": ("Tamarindo", "con gas", "#b9512f", "#fdf0d8"),
}.items():
    C("sn_" + _k, 110, 140, frasco_et(_a, _b, _f, _t))
C("lomos", 200, 160, _partitura_lomo([("#1f7f86", "#f0dca8"), ("#efe7d6", "#c4643f"), ("#3f5a3c", "#d9c07a"), ("#d8573a", "#fdf3df"), ("#24506a", "#e5c680")]))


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


def etiqueta(o, celda, r, z0, z1, ang=130, seg=6, r2=None):
    """Etiqueta curva pegada a un frasco redondo, con el frente hacia +Y."""
    u0, v0, u1, v1 = ATLAS.uv(celda)
    o.revolucion([(r + 0.0006, z0), ((r2 or r) + 0.0006, z1)], IMP, seg, arco_=(90 - ang / 2, 90 + ang / 2), uv=(u0, v0, u1, v1), suave=180)


def frasco(o, r, h, celda, color_, mat="satinado", tapa="bomba", c_tapa="laton", hombro=0.88):
    """Frasco cilíndrico con hombro, etiqueta y tapa: «bomba» (dosificador), «rosca», «gotero» o «corcho»."""
    o.revolucion([(0, 0), (r * 0.94, 0), (r, 0.003), (r, h * hombro - 0.006), (r * 0.86, h * hombro), (r * 0.36, h * hombro + 0.008), (r * 0.34, h)], mat, 14, color_, suave=48)
    if celda:
        etiqueta(o, celda, r, h * 0.12, h * hombro - 0.012)
    met = c_tapa in ("laton", "bronce", "negro", "acero_pulido")
    M, K = (c_tapa, None) if met else ("satinado", c_tapa)
    with o.en(0, 0, h - 0.002):
        if tapa == "bomba":
            o.cilindro(r * 0.42, 0.014, M, 10, K, bisel=0.002); o.cilindro(0.004, 0.036, M, 6, K, tapa=False)
            with o.en(0, 0.012, 0.034):
                o.caja(0.013, 0.046, 0.008, M, K, r=0.003)
        elif tapa == "rosca":
            o.cilindro(r * 0.52, 0.020, M, 12, K, bisel=0.002)
        elif tapa == "corcho":
            o.cilindro(r * 0.44, 0.022, "mate", 10, "corcho", bisel=0.002)
        else:
            o.cilindro(r * 0.42, 0.016, M, 10, K, bisel=0.002); o.esfera(r * 0.30, "mate", 8, 5, "#2a2a2c", sz=1.7, z=0.032)


def libro(o, w, h, e, portada, tapa_, z=0.0, x=0.0, y=0.0, rz=0.0, hojas="#efe6d2"):
    """Libro acostado de pasta dura: tapas, lomo y canto de hojas; la portada se lee desde −Y."""
    with o.en(x, y, z, rz=rz):
        for zz in (0, e - 0.003):
            with o.en(0, 0, zz):
                o.caja(w, h, 0.003, "papel", tapa_)
        with o.en(-w / 2 + 0.0015, 0, 0.0005):
            o.caja(0.003, h, e - 0.001, "papel", tapa_)
        with o.en(0.001, 0, 0.003):
            o.caja(w - 0.010, h - 0.010, e - 0.006, "papel", hojas)
        if portada:
            hoja(o, portada, w - 0.004, h - 0.004, e + 0.0004)


def gancho_alambre(o, ancho=0.42, mat="madera_obj", c="nogal"):
    """Gancho de ropa ancho con gancho de latón; origen = el punto donde cuelga de la barra (a z = 0). Va en el plano XZ."""
    pts = [(0.0, 0, -0.012 + 0.02), (0.018, 0, 0.012), (0.022, 0, -0.008), (0.006, 0, -0.030), (0.0, 0, -0.05), (0, 0, -0.085)]
    o.tubo(curva(pts, 3), 0.0022, "laton", seg=5)
    h = [(-ancho / 2, 0, -0.165), (-ancho * 0.3, 0, -0.122), (0, 0, -0.088), (ancho * 0.3, 0, -0.122), (ancho / 2, 0, -0.165)]
    o.tubo(curva(h, 2), [0.009, 0.011, 0.012, 0.012, 0.012, 0.012, 0.012, 0.011, 0.009], mat, seg=6, color_=c, aplasta=0.6)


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
    o.revolucion([(0.0, 0.002), (copa, 0.002), (ala, 0.010), (ala + 0.002, 0.013), (ala, 0.016), (copa + 0.004, 0.009), (copa, 0.016), (copa * 0.94, alto * 0.86), (copa * 0.82, alto), (copa * 0.3, alto - 0.012), (0, alto - 0.014)], "mimbre", 22, color_, suave=60, sy=1.08)
    o.revolucion([(copa + 0.003, 0.012), (copa + 0.001, 0.036)], "textil", 22, cinta, suave=180, sy=1.08)


def suela(w, l, pie=1):
    """Contorno (x, y) de una suela con la punta en +Y; pie = ±1 (derecho/izquierdo)."""
    p = [(-0.30, -0.5), (0.30, -0.5), (0.42, -0.34), (0.34, -0.05), (0.46, 0.20), (0.44, 0.38), (0.22, 0.5), (-0.10, 0.5), (-0.36, 0.40), (-0.50, 0.18), (-0.38, -0.05), (-0.42, -0.34)]
    q = curva([(x * w * pie, y * l) for x, y in p][::pie], 2, cerrada=True)
    return [tuple(v) for v in q]


# ── Puerta ──────────────────────────────────────────────────────────────────────────────────────────────────
def _placa(num):
    def f(o):
        with o.en(0, 0.006, 0):
            o.caja(0.20, 0.012, 0.15, "madera_obj", "nogal", r=0.003)
        with o.en(0, 0.014, 0.010):
            o.caja(0.18, 0.006, 0.13, "laton", r=0.002)
        with o.en(0, 0.0165, 0.016):
            o.caja(0.168, 0.004, 0.118, "satinado", "#1d1a17")
        for i, n in enumerate(num):
            cara(o, "n" + n, 0.046, 0.066, x=-(i - 1) * 0.047, y=0.0192, z=0.044)
        with o.en(0, 0.0188, 0.032):
            o.caja(0.10, 0.0012, 0.002, "laton")
    return f


NUMEROS = ["100"] + [f"{p}{i:02d}" for p in range(1, 5) for i in range(1, 11)]
objeto("placa_numero", "Placa con el número de cuarto", "puerta", medidas=(0.20, 0.022, 0.15), donde="junto a cada puerta del pasillo", max_tris=290)(_placa("305"))


@objeto("cerradura_tarjeta", "Lector de llave", "puerta", medidas=(0.075, 0.028, 0.19), donde="arriba de la manija, por el pasillo", max_tris=350)
def cerradura_tarjeta(o):
    with o.en(0, 0.012, 0):
        o.caja(0.075, 0.024, 0.19, "negro", r=0.008)
    with o.en(0, 0.0252, 0.10):
        o.caja(0.052, 0.003, 0.060, "vidrio_oscuro", r=0.0012)
    with o.en(0, 0.0255, 0.055):
        o.caja(0.030, 0.002, 0.004, "luz_pantalla", "#4fd08a")


@objeto("mirilla", "Mirilla de latón", "puerta", medidas=(0.026, 0.008, 0.026), donde="a la altura de los ojos, por los dos lados", max_tris=100)
def mirilla(o):
    with o.en(0, 0, 0.013, rx=-90):
        o.revolucion([(0.013, 0), (0.013, 0.005), (0.009, 0.008), (0.006, 0.006)], "laton", 12); o.revolucion([(0.006, 0.006), (0, 0.0075)], "vidrio_oscuro", 12)


@objeto("tope_puerta", "Tope de puerta", "puerta", medidas=(0.044, 0.044, 0.036), donde="en el piso, tras la puerta", max_tris=160)
def tope_puerta(o):
    o.cilindro(0.022, 0.030, "laton", 14, bisel=0.004)
    with o.en(0, 0, 0.030):
        o.cilindro(0.017, 0.006, "mate", 12, "#1c1c1c", bisel=0.002)


def _tarjeton(celda, borla):
    def f(o):                                                     # la borla cuelga: la base es su punta
        with o.en(0, 0, 0.045):
            cuerpo(o)

    def cuerpo(o):
        w, h = 0.088, 0.235
        for s in (0, 180):
            with o.en(0, 0, 0, rz=s):
                cara(o, celda, w, h * 0.82, y=0.0016)
        with o.en(0, 0, 0):
            o.caja(w, 0.003, h * 0.82, "cuero", CUERO_OSC)
        with o.en(0, 0, h * 0.82):
            o.tubo(curva([(-0.026, 0, 0), (-0.024, 0, 0.03), (0, 0, h * 0.18), (0.024, 0, 0.03), (0.026, 0, 0)], 3), 0.0022, "cuero", 5, CUERO_OSC)
        with o.en(0, 0, -0.045):
            o.cilindro(0.004, 0.045, "textil", 6, borla, r2=0.006); o.esfera(0.007, "textil", 7, 5, borla, z=0.044)
    return f


objeto("tarjeton_no_molestar", "Tarjetón «Shhh… estamos soñando»", "puerta", donde="colgado de la manija", max_tris=310)(_tarjeton("no_molestar", "#c4643f"))
objeto("tarjeton_arreglar", "Tarjetón «Estamos en la playa»", "puerta", donde="colgado de la manija", max_tris=310)(_tarjeton("arreglar", "#1f7f86"))


@objeto("ranura_llave", "Ranura de llave con luz", "puerta", medidas=(0.086, 0.030, 0.12), donde="en el recibidor, junto al apagador", max_tris=240)
def ranura_llave(o):
    with o.en(0, 0.006, 0):
        o.caja(0.086, 0.012, 0.12, "satinado", "#f2efe8", r=0.004)
    with o.en(0, 0.018, 0.022):
        o.caja(0.066, 0.016, 0.034, "satinado", "#f2efe8", r=0.004)
    with o.en(0, 0.018, 0.045):
        o.caja(0.054, 0.0016, 0.055, "satinado", NOCHE)
    with o.en(0, 0.0262, 0.036):
        o.caja(0.030, 0.001, 0.003, "luz_pantalla", "#ffd48a")


@objeto("tapete_entrada", "Tapete de fibra con guarda", "puerta", medidas=(0.80, 0.50, 0.014), donde="frente a la puerta", max_tris=270)
def tapete_entrada(o):
    o.mullido(0.80, 0.50, 0.012, "mimbre", "#b89a68", r=0.006, n=(1, 1, 1), fondo=False)
    for w, h, c in ((0.70, 0.40, "#2f5a5e"), (0.66, 0.36, "#c9ab78")):
        with o.en(0, 0, 0.0126 if w > 0.68 else 0.0132):
            o.lamina(w, h, "mimbre", c)


# ── Recibidor ───────────────────────────────────────────────────────────────────────────────────────────────
@objeto("perchero_pared", "Perchero de nogal con cinco ganchos", "recibidor", medidas=(0.80, 0.075, 0.14), donde="muro del recibidor, a 1.70 m", max_tris=940)
def perchero_pared(o):
    with o.en(0, 0.012, 0.03):
        o.caja(0.80, 0.024, 0.11, "madera_obj", "nogal", r=0.005)
    for i in range(5):
        x = -0.32 + i * 0.16
        o.tubo(curva([(x, 0.022, 0.095), (x, 0.045, 0.080), (x, 0.055, 0.040), (x, 0.064, 0.012), (x, 0.074, 0.030)], 2), 0.005, "laton", 5)
        with o.en(x, 0.020, 0.095, rx=-90):
            o.revolucion([(0.014, 0), (0.014, 0.004), (0.010, 0.007), (0, 0.008)], "laton", 10)


@objeto("repisa_llaves", "Repisa de entrada", "recibidor", medidas=(0.55, 0.20, 0.05), donde="muro del recibidor, a 0.95 m", max_tris=130)
def repisa_llaves(o):
    with o.en(0, 0.10, 0.012):
        o.caja(0.55, 0.20, 0.028, "madera_obj", "nogal", r=0.006)
    with o.en(0, 0.012, 0):
        o.caja(0.50, 0.024, 0.05, "madera_obj", "nogal", r=0.003)


@objeto("maletero", "Maletero de madera y cuero", "recibidor", medidas=(0.68, 0.44, 0.50), donde="recibidor o al pie de la cama", max_tris=750)
def maletero(o):
    for s in (-1, 1):
        o.tubo([(-0.30 * s, -0.19, 0.0), (0.30 * s, -0.19, 0.47)], 0.014, "madera_obj", 6, "nogal"); o.tubo([(-0.30 * s, 0.19, 0.0), (0.30 * s, 0.19, 0.47)], 0.014, "madera_obj", 6, "nogal")
        o.tubo([(0.31 * s, -0.22, 0.475), (0.31 * s, 0.22, 0.475)], 0.016, "madera_obj", 8, "nogal")
        o.tubo([(0.24 * s, -0.19, 0.055), (0.24 * s, 0.19, 0.055)], 0.009, "madera_obj", 6, "nogal")
    for y in (-0.15, 0, 0.15):
        with o.en(0, y, 0, rz=90):
            o.cinta([(-0.325, 0.468), (-0.31, 0.494), (-0.2, 0.484), (0, 0.478), (0.2, 0.484), (0.31, 0.494), (0.325, 0.468)], 0.045, 0.004, "cuero", CUERO)


def _maleta(w, d, h, c, mat, correas=False, ruedas=True):
    def f(o):
        b = 0.022 if ruedas else 0.0
        with o.en(0, 0, b):
            o.caja(w, d, h, mat, c, r=0.028, suave=60)
            if ruedas:                                              # costillas de la concha y cierre
                for i in range(7):
                    x = -w * 0.38 + i * w * 0.76 / 6
                    for s in (-1, 1):
                        with o.en(x, s * d / 2, h * 0.07):
                            o.caja(0.010, 0.005, h * 0.86, mat, mezcla(c, "#ffffff", 0.10))
                with o.en(0, 0, 0.012):
                    o.caja(w + 0.003, 0.006, h - 0.02, "satinado", "#22262a", r=0.002)
            else:
                for s in (-1, 1):
                    for zz in (0.01, h - 0.05):                      # cantoneras
                        with o.en(s * (w / 2 - 0.028), 0, zz):
                            o.caja(0.062, d + 0.006, 0.042, "cuero", mezcla(c, "#1a0f08", 0.45), r=0.008)
                with o.en(0, 0, h * 0.62):
                    o.caja(w + 0.003, d + 0.003, 0.006, "laton")
            if correas:
                for s in (-1, 1):
                    with o.en(s * w * 0.25, 0, -0.001):
                        o.caja(0.032, d + 0.010, h + 0.004, "cuero", mezcla(c, "#1a0f08", 0.45), r=0.003)
                    with o.en(s * w * 0.25, d / 2 + 0.005, h * 0.55):
                        o.caja(0.044, 0.006, 0.036, "laton", r=0.002)
            o.tubo(curva([(-0.055, 0, h), (-0.05, 0, h + 0.022), (0, 0, h + 0.030), (0.05, 0, h + 0.022), (0.055, 0, h)], 2), 0.007, "cuero", 6, CUERO_OSC)
        if ruedas:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    with o.en(sx * (w / 2 - 0.05), sy * (d / 2 - 0.045), 0.020, ry=90):
                        with o.en(0, 0, -0.010):
                            o.cilindro(0.020, 0.020, "mate", 10, "#1c1c1c", fondo=True, bisel=0.003)
    return f


objeto("maleta_rigida", "Maleta rígida verde agua", "recibidor", medidas=(0.45, 0.26, 0.692), donde="de pie en el recibidor", max_tris=1210)(_maleta(0.45, 0.26, 0.64, "#4a8a86", "satinado"))
objeto("maleta_cabina", "Maleta de cabina arena", "recibidor", medidas=(0.37, 0.22, 0.572), donde="de pie junto a la grande", max_tris=1210)(_maleta(0.37, 0.22, 0.52, "#d8c5a0", "satinado"))
objeto("maleta_cuero", "Maleta clásica de cuero", "recibidor", medidas=(0.60, 0.213, 0.43), donde="sobre el maletero", max_tris=830)(_maleta(0.60, 0.20, 0.40, "#9a5f34", "cuero", correas=True, ruedas=False))


@objeto("bolso_viaje", "Bolso de lona y piel", "recibidor", medidas=(0.52, 0.27, 0.39), donde="sobre el maletero o la cama", max_tris=940)
def bolso_viaje(o):
    o.mullido(0.50, 0.25, 0.27, "textil", "#cdbb93", r=0.09, n=(4, 2, 2), infla=0.015, arruga=0.004)
    with o.en(0, 0, -0.0):
        o.mullido(0.485, 0.235, 0.10, "cuero", CUERO, r=0.075, n=(3, 2, 1))
    for s in (-1, 1):
        o.tubo(curva([(-0.12, s * 0.118, 0.10), (-0.10, s * 0.118, 0.24), (-0.05, s * 0.09, 0.36), (0.05, s * 0.09, 0.36), (0.10, s * 0.118, 0.24), (0.12, s * 0.118, 0.10)], 2), 0.008, "cuero", 5, CUERO)
    with o.en(0, 0, 0.268):
        o.caja(0.36, 0.012, 0.005, "laton")


@objeto("charola_llaves", "Charolita de piel", "recibidor", medidas=(0.20, 0.15, 0.025), donde="repisa de entrada o consola", max_tris=270)
def charola_llaves(o):
    o.extrusion(rect_redondo(0.18, 0.13, 0.015, 2), 0.004, "cuero", CUERO, fondo=True)
    c = rect_redondo(0.20, 0.15, 0.02, 2); b = rect_redondo(0.18, 0.13, 0.015, 2)
    n = len(c); P = [(x, y, 0.002) for x, y in b] + [(x, y, 0.025) for x, y in c]
    T = [t for i in range(n) for t in ((i, (i + 1) % n, n + (i + 1) % n), (i, n + (i + 1) % n, n + i))]
    o.malla(P, T, "cuero", CUERO_OSC); o.malla(P, [(a, c_, b_) for a, b_, c_ in T], "cuero", CUERO)


@objeto("tarjeta_llave", "Llave del cuarto en su funda", "recibidor", medidas=(0.092, 0.062, 0.004), donde="charolita, buró, consola", max_tris=80)
def tarjeta_llave(o):
    with o.en(0.002, 0.002, 0):
        o.caja(0.088, 0.058, 0.0016, "papel", "#e9dfc6")
    with o.en(0, 0, 0.0016, rz=3):
        o.extrusion(rect_redondo(0.086, 0.054, 0.004, 2), 0.0012, IMP, uv=ATLAS.uv("tarjeta"))


@objeto("llavero_borla", "Llavero con borla", "recibidor", donde="charolita o manija", max_tris=350)
def llavero_borla(o):
    with o.en(0, 0, 0.002):
        o.tubo([(0.014 * math.cos(a), 0.014 * math.sin(a), 0) for a in np.linspace(0, 2 * PI, 12)[:-1]], 0.0014, "laton", 4, cerrado=True)
    with o.en(0.05, 0.005, 0.006, rz=8):
        o.mullido(0.05, 0.016, 0.011, "textil", "coral", r=0.005, n=(1, 1, 1))
    with o.en(0.020, 0.001, 0.002):
        o.esfera(0.006, "laton", 7, 4)
    with o.en(-0.034, -0.004, 0):
        o.extrusion(circulo(0.017, 12), 0.003, "laton")


@objeto("paraguas", "Paraguas de bastón", "recibidor", medidas=(0.086, 0.11, 0.90), donde="paragüero o perchero", max_tris=440)
def paraguas(o):
    o.revolucion([(0.003, 0), (0.004, 0.06), (0.026, 0.12), (0.040, 0.50), (0.030, 0.66), (0.012, 0.70), (0.010, 0.72)], "textil", 8, "#24424e", suave=20)
    o.tubo(curva([(0, 0, 0.70), (0, 0, 0.84), (0, 0.018, 0.885), (0, 0.045, 0.888), (0, 0.062, 0.86), (0, 0.062, 0.83)], 2), 0.010, "madera_obj", 6, "nogal")


@objeto("paraguero", "Paragüero de latón y fibra", "recibidor", medidas=(0.23, 0.23, 0.50), donde="rincón del recibidor", max_tris=400)
def paraguero(o):
    o.revolucion([(0.10, 0), (0.105, 0.01), (0.115, 0.48)], "mimbre", 18, TEJIDO); o.revolucion([(0.109, 0.48), (0.099, 0.02), (0, 0.02)], "mimbre", 18, mezcla(TEJIDO, "#2a1a0a", 0.4))
    for z, r in ((0.0, 0.106), (0.485, 0.1145)):
        with o.en(0, 0, z):
            o.revolucion([(r, 0), (r + 0.0005, 0.015), (r - 0.007, 0.015)], "laton", 18)


@objeto("periodico", "Periódico del día doblado", "recibidor", medidas=(0.31, 0.235, 0.02), donde="afuera de la puerta o en la mesa", max_tris=180)
def periodico(o):
    o.mullido(0.31, 0.22, 0.016, "papel", "#ddd6c6", r=0.007, n=(2, 1, 1), arruga=0.001)
    u = ATLAS.uv("diario")
    with o.en(0, 0.002, 0.0172, rz=1):
        o.lamina(0.30, 0.215, IMP, uv=(u[0], u[1], u[2], u[1] + (u[3] - u[1]) * 0.54))


@objeto("bolsa_compras", "Bolsa de La Tiendita", "recibidor", medidas=(0.26, 0.12, 0.42), donde="recibidor, sobre el maletero o la cama", max_tris=390)
def bolsa_compras(o):
    o.caja(0.26, 0.12, 0.33, "papel", "#f3e6d2")
    cara(o, "bolsa_compras", 0.25, 0.32, y=0.0606, z=0.005)
    with o.en(0, 0, 0, rz=180):
        cara(o, "bolsa_compras", 0.25, 0.32, y=0.0606, z=0.005)
    for s in (-1, 1):
        o.tubo(curva([(-0.05, s * 0.05, 0.325), (-0.045, s * 0.052, 0.39), (0, s * 0.054, 0.417), (0.045, s * 0.052, 0.39), (0.05, s * 0.05, 0.325)], 2), 0.003, "textil", 4, "#c4643f")
    with o.en(0.01, 0, 0.322):
        o.mullido(0.20, 0.09, 0.05, "papel", "#f7f2e6", r=0.02, n=(3, 2, 1), arruga=0.010)


@objeto("sombrero_palma", "Sombrero de palma", "recibidor", medidas=(0.384, 0.415, 0.11), donde="perchero, cama, terraza", max_tris=750)
def sombrero_palma(o):
    ala_sombrero(o)


@objeto("bolsa_playa", "Bolsa de playa tejida", "recibidor", medidas=(0.46, 0.20, 0.52), donde="perchero, clóset, terraza", max_tris=1030)
def bolsa_playa(o):
    def f(P):
        k = P[:, 2] / 0.33
        P[:, 0] *= 0.80 + 0.20 * k; P[:, 1] *= 0.85 + 0.15 * k
        return P
    o.mullido(0.46, 0.18, 0.33, "mimbre", "#d8bf8c", r=0.045, n=(5, 2, 3), infla=0.012, forma=f)
    with o.en(0, 0, 0.10):
        o.mullido(0.410, 0.172, 0.05, "mimbre", "#1f7f86", r=0.024, n=(3, 1, 1), infla=0.012)
    for s in (-1, 1):
        o.tubo(curva([(-0.10, s * 0.085, 0.26), (-0.09, s * 0.08, 0.40), (0, s * 0.03, 0.515), (0.09, s * 0.08, 0.40), (0.10, s * 0.085, 0.26)], 3), 0.007, "cuero", 5, CUERO)
    with o.en(0.05, 0.0, 0.29, rx=12):
        o.mullido(0.26, 0.09, 0.09, "rizo", "#f3ead8", r=0.035, n=(3, 2, 1), arruga=0.006)


@objeto("espejito_sol", "Espejo de sol en fibra", "recibidor", medidas=(0.46, 0.022, 0.46), donde="muro del recibidor", max_tris=560)
def espejito_sol(o):
    with o.en(0, 0, 0.23, rx=-90):
        for i in range(24):
            with o.en(0, 0, 0, rz=i * 15):
                with o.en(0.165, 0, 0.004):
                    o.caja(0.13 if i % 2 else 0.10, 0.016, 0.010, "mimbre", TEJIDO)
        o.revolucion([(0.125, 0), (0.13, 0.018), (0.108, 0.022), (0.105, 0.014)], "madera_obj", 24, "nogal"); o.revolucion([(0.106, 0.0145), (0, 0.0145)], "espejo", 24)
