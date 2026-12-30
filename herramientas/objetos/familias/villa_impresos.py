# RLR · Isla La Encantada — Ricardo López Reyero
# Impresos finos de la villa: carátula del reloj, portadas, páginas con texto de verdad, naipes, lomos, pantallas sobrias, etiquetas…
# Se pintan al triple y se reducen, para que la letra y la línea salgan limpias cuando alguien se acerca. `agrega(atlas)` pone las celdas
# al final del atlas de la villa (las anteriores no se mueven). Textos, títulos y marcas inventados para la isla.
import math

import numpy as np

from lib import PI, fuente, mezcla, texto_centrado

_RLR = "Ricardo López Reyero"
K = 3                                                                                   # cuántas veces más grande se pinta
TINTA, HUESO, LATON, NOCHE, BARRO, SALVIA = "#2a2622", "#f4eee0", "#a98a52", "#1f343c", "#a9573a", "#6f8069"


def _fino(f):
    """La función pinta en un lienzo K veces mayor; aquí se reduce con filtro."""
    def pinta(d, w, h):
        from PIL import Image, ImageDraw
        im = Image.new("RGB", (w * K, h * K), HUESO); f(ImageDraw.Draw(im), w * K, h * K); d._image.paste(im.resize((w, h), Image.LANCZOS), (0, 0))
    return pinta


def _pega(d, arr, x=0, y=0):
    from PIL import Image
    d._image.paste(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), (int(x), int(y)))


def _hx(c): return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], dtype=float)


def _nube(w, h, paso, k=0):
    """Ruido suave de 0 a 1 (papel, óleo, costas)."""
    r = np.random.default_rng(4100 + k); g = r.random((int(h / paso) + 3, int(w / paso) + 3)); y, x = np.mgrid[0:h, 0:w] / paso; i, j = y.astype(int), x.astype(int); v, u = y - i, x - j
    v, u = v * v * (3 - 2 * v), u * u * (3 - 2 * u); return (g[i, j] * (1 - u) + g[i, j + 1] * u) * (1 - v) + (g[i + 1, j] * (1 - u) + g[i + 1, j + 1] * u) * v


def _sello(d, x, y, r, c=LATON):
    d.ellipse([x - r, y - r, x + r, y + r], outline=c, width=max(1, int(r / 11))); d.polygon([(x - r * 0.52, y + r * 0.36), (x - r * 0.08, y - r * 0.42), (x + r * 0.08, y - r * 0.42), (x + r * 0.52, y + r * 0.36)], fill=c)


def _reparte(d, txt, f, ancho):
    """Parte un texto en renglones que caben en `ancho`."""
    ren, act = [], ""
    for p in txt.split():
        if d.textlength((act + " " + p).strip(), font=f) > ancho and act: ren.append(act); act = p
        else: act = (act + " " + p).strip()
    return ren + [act]


# ── Reloj, disco y globo ────────────────────────────────────────────────────────────────────
def _reloj(d, w, h):
    """Carátula color marfil: doce índices finos, minutero y horario de hoja; son las diez y diez."""
    c, R = w / 2, w / 2; d.rectangle([0, 0, w, h], fill="#efe8d8"); d.ellipse([0, 0, w, h], fill="#f3ecdd")
    en = lambda a, r: (c + r * R * math.sin(a), c - r * R * math.cos(a))
    for i in range(60):
        a = i * PI / 30
        if i % 5: d.line([en(a, 0.90), en(a, 0.925)], fill="#8a8274", width=K)
        else: d.line([en(a, 0.78 if i % 15 else 0.72), en(a, 0.925)], fill="#2c2824", width=K * (2 if i % 15 else 3))
    texto_centrado(d, c, h * 0.27, "ENCANTADA", fuente("serif", int(h * 0.050)), "#4a443a"); texto_centrado(d, c, h * 0.68, "hora de isla", fuente("cursiva", int(h * 0.040)), "#8a8274")
    for a, L, g in ((2 * PI * 10.17 / 12, 0.50, 0.040), (2 * PI * 10 / 60, 0.74, 0.028)):
        s, co = math.sin(a), -math.cos(a); p = lambda t, q: (c + (s * t - co * q) * R, c + (co * t + s * q) * R); d.polygon([p(-0.10, 0), p(0.12, g), p(L, 0), p(0.12, -g)], fill="#1f1c19")
    a = 2 * PI * 36 / 60; d.line([en(a + PI, 0.16), en(a, 0.80)], fill=BARRO, width=K); d.ellipse([c - 0.035 * R, c - 0.035 * R, c + 0.035 * R, c + 0.035 * R], fill=LATON)


def _vinilo(d, w, h):
    """Surcos con brillo en abanico, silencio entre canciones y su etiqueta."""
    y, x = np.mgrid[0:h, 0:w]; x, y = (x - w / 2) / (w / 2), (y - h / 2) / (h / 2); r, a = np.hypot(x, y), np.arctan2(y, x)
    v = 20 + 5 * np.sin(r * 420) + 46 * np.abs(np.cos(a - 0.6)) ** 26 + 26 * np.abs(np.cos(a + 0.9)) ** 40
    for q in (0.47, 0.60, 0.71, 0.86): v = np.where(np.abs(r - q) < 0.008, 13, v)
    im = np.repeat(np.where(r > 0.97, 17, v)[..., None], 3, 2) * np.array([1, 1, 1.05]); m = r < 0.36; im[m] = _hx("#b9674a"); im[np.abs(r - 0.33) < 0.006] = _hx("#ecdcbc"); im[r < 0.10] = _hx("#b05f43"); im[r < 0.022] = 235; _pega(d, im)
    texto_centrado(d, w / 2, h * 0.375, "VALS DE LA ISLA", fuente("serif_b", int(h * 0.030)), "#f3e6cc"); texto_centrado(d, w / 2, h * 0.415, "lado A", fuente("cursiva", int(h * 0.028)), "#f3e6cc")
    for i, t in enumerate(("Marea · Farol · Sal", "33 revoluciones")): texto_centrado(d, w / 2, h * (0.575 + 0.036 * i), t, fuente("sans", int(h * 0.021)), "#f3e6cc")


def _globo(d, w, h):
    """Globo de estudio, papel viejo: continentes de costa quebrada, mares con profundidad, meridianos finos y su rosa de los vientos."""
    y, x = np.mgrid[0:h, 0:w]; u, v = x / w, y / h; n = 0.62 * _nube(w, h, w / 26, 1) + 0.26 * _nube(w, h, w / 70, 2) + 0.12 * _nube(w, h, w / 200, 3); t = np.full((h, w), -1.0)
    for cx, cy, rx, ry, g in ((0.19, 0.30, 0.095, 0.17, 0.3), (0.245, 0.50, 0.030, 0.07, 0.9), (0.295, 0.67, 0.052, 0.18, -0.15), (0.355, 0.155, 0.035, 0.065, 0), (0.515, 0.29, 0.055, 0.095, 0.3), (0.545, 0.54, 0.062, 0.19, 0.1), (0.665, 0.29, 0.135, 0.145, 0.1),
                              (0.715, 0.46, 0.026, 0.085, 0.2), (0.795, 0.455, 0.034, 0.075, -0.3), (0.880, 0.70, 0.056, 0.080, 0.1), (0.840, 0.565, 0.048, 0.022, 0.2)):
        dx, dy = u - cx, v - cy; t = np.maximum(t, 1 - np.hypot((dx * math.cos(g) + dy * math.sin(g) * 0.5) / rx, (dy * math.cos(g) - dx * math.sin(g) * 2) / ry))
    t = t + (n - 0.5) * 1.05; tierra = t > 0.04; costa = np.exp(-np.abs(t - 0.04) * 16)
    mar = _hx("#7d9c9c") + (_hx("#a9bfb8") - _hx("#7d9c9c")) * costa[..., None]; sue = _hx("#cdb98c") + (_hx("#a08a58") - _hx("#cdb98c")) * np.clip((n - 0.42) * 3, 0, 1)[..., None]
    im = np.where(tierra[..., None], sue, mar); im[np.abs(t - 0.04) < 0.022] = _hx("#6a5636"); im *= (0.95 + 0.10 * _nube(w, h, w / 120, 5))[..., None]; _pega(d, im)
    for i in range(1, 12): d.line([w * i / 12, 0, w * i / 12, h], fill="#8f9c8a", width=K - 1)
    for i in range(1, 6): d.line([0, h * i / 6, w, h * i / 6], fill="#6f8580" if i != 3 else BARRO, width=K - 1 if i != 3 else K)
    for cx, cy, r in ((0.42, 0.74, 0.045),):
        for k in range(8): a = k * PI / 4; q = r if k % 2 == 0 else r * 0.6; d.polygon([(w * cx + w * q * math.sin(a), h * cy - w * q * math.cos(a)), (w * cx + w * r * 0.16 * math.sin(a + 0.8), h * cy - w * r * 0.16 * math.cos(a + 0.8)), (w * cx, h * cy)], fill="#5a4a30")


# ── Páginas ─────────────────────────────────────────────────────────────────────────────────
def _papel(d, w, h, c="#f5efe0"):
    n = _nube(w, h, 5 * K, 9); x = np.abs(np.mgrid[0:h, 0:w][1] / w - 0.5); _pega(d, (_hx(c) * (0.985 + 0.03 * n[..., None])) * (1 - 0.26 * np.exp(-x * 46))[..., None])


def _paginas(d, w, h):
    """Doble página de novela: capítulo con letra capital y texto que sí se lee."""
    _papel(d, w, h); f, g = fuente("serif", int(h * 0.034)), fuente("cursiva", int(h * 0.034)); m = w * 0.055; an = w / 2 - 2.2 * m
    texto_centrado(d, w * 0.25, h * 0.10, "Capítulo tres", fuente("cursiva", int(h * 0.060)), "#4a3f34"); d.line([w * 0.22, h * 0.195, w * 0.28, h * 0.195], fill=LATON, width=K)
    A = "Amaneció sin viento y con el mar tan quieto que parecía otra habitación de la casa. Dejamos la puerta abierta toda la mañana. Alguien cortó mangos, alguien puso café, y durante un buen rato nadie dijo nada, porque no hacía falta. A lo lejos una lancha cruzó de lado a lado, sin prisa, como quien pasa una página."
    B = "A mediodía subimos por el camino de piedra. El volcán estaba despejado y la selva sonaba a agua. Contamos las aves hasta perder la cuenta. De regreso encontramos la mesa puesta bajo la pérgola, el pan todavía tibio, una jarra con hielo y limón. Esa tarde entendí que hay lugares que no se visitan: se habitan, aunque sea unos días. Y que uno se los lleva puestos."
    d.text((m, h * 0.245), A[0], font=fuente("serif_b", int(h * 0.112)), fill=BARRO); y = h * 0.262; ren = _reparte(d, A[1:9999], f, an - h * 0.10)[:2]; resto = A[1 + len(" ".join(ren)):]
    for t in ren: d.text((m + h * 0.105, y), t, font=f, fill="#3a332b"); y += h * 0.052
    for t in _reparte(d, resto, f, an): d.text((m, y), t, font=f, fill="#3a332b"); y += h * 0.052
    y = h * 0.10
    for t in _reparte(d, B, f, an): d.text((w / 2 + m * 1.2, y), t, font=f, fill="#3a332b"); y += h * 0.052
    texto_centrado(d, w * 0.25, h * 0.93, "46", f, "#7a6f60"); texto_centrado(d, w * 0.76, h * 0.93, "47", f, "#7a6f60")


def _visitas(d, w, h):
    """Libro de visitas: recados a mano, cada uno con su tinta y su firma."""
    _papel(d, w, h, "#f7f2e6"); m = w * 0.05; texto_centrado(d, w * 0.25, h * 0.055, "Libro de visitas", fuente("cursiva", int(h * 0.062)), "#6a5a40")
    for i in range(13):
        for x in (m, w / 2 + m): d.line([x, h * (0.20 + i * 0.058), x + w / 2 - 2 * m, h * (0.20 + i * 0.058)], fill="#e2d8c2", width=K - 1)
    R = ((m, 0.156, "#2c4560", "Llegamos por tres días y pedimos|otros dos. Gracias por el café|de las seis y por no apurarnos.", "Lucía y Tomás"), (m, 0.505, "#3a3a3c", "Los niños ya saben decir los|nombres de todos los peces.", "Familia del 12"),
         (w / 2 + m, 0.098, "#6a3426", "La alberca de noche. Con eso|les digo todo.", "M."), (w / 2 + m, 0.39, "#2c4560", "Volveremos en mayo, cuando|florezca la bugambilia del|muro. Guárdennos la mesa.", "Elena R."))
    for k, (x, y, c, t, fi) in enumerate(R):
        f = fuente("cursiva", int(h * 0.041))
        for i, r in enumerate(t.split("|")): d.text((x + w * 0.006 * math.sin(i * 2 + k), h * (y + i * 0.058)), r, font=f, fill=c)
        yy = h * (y + (len(t.split("|")) + 0.25) * 0.058); d.text((x + w * 0.20, yy), fi, font=fuente("cursiva", int(h * 0.050)), fill=c); d.line([(x + w * (0.19 + 0.013 * q), yy + h * (0.068 + 0.007 * math.sin(q * 1.9 + k))) for q in range(14)], fill=c, width=K - 1)


def _receta(d, w, h):
    """Recetario: la página escrita y, enfrente, el plato visto desde arriba."""
    _papel(d, w, h); m = w * 0.045; f, b = fuente("serif", int(h * 0.031)), fuente("sans_b", int(h * 0.026)); d.text((m, h * 0.07), "Pescado", font=fuente("serif_b", int(h * 0.066)), fill=BARRO); d.text((m, h * 0.145), "a la talla", font=fuente("cursiva", int(h * 0.060)), fill=BARRO); y = h * 0.26
    d.text((m, y), "PARA SEIS", font=b, fill=SALVIA); y += h * 0.048
    for t in ("1 huachinango abierto, de 2 kg", "4 chiles guajillo, sin semilla", "3 dientes de ajo asados", "½ taza de mayonesa de casa", "Limón, sal gruesa, comino"): d.text((m, y), t, font=f, fill="#3a332b"); y += h * 0.046
    y += h * 0.022; d.text((m, y), "MODO", font=b, fill=SALVIA); y += h * 0.048
    for t in _reparte(d, "Untar el pescado por la carne con el adobo. Brasa mediana, piel abajo, doce minutos sin moverlo. Voltear una sola vez. Servir en la mesa, con tortillas y limón.", f, w / 2 - 2.0 * m): d.text((m, y), t, font=f, fill="#3a332b"); y += h * 0.046
    x0, y0, W, H = int(w * 0.54), int(h * 0.06), int(w * 0.42), int(h * 0.88); yy, xx = np.mgrid[0:H, 0:W]; X, Y = (xx - W * 0.5) / W, (yy - H * 0.50) / W; r = np.hypot(X, Y); n = _nube(W, H, 9 * K, 4)
    im = _hx("#8d6a48") * (0.90 + 0.12 * _nube(W, H, 4 * K, 6)[..., None] + 0.05 * np.sin(yy / K * 0.9 + 5 * n)[..., None]); som = np.exp(-np.maximum(0, np.hypot(X - 0.02, Y - 0.03) - 0.40) * 30)[..., None]; im = im * (1 - 0.45 * som); im[r < 0.40] = _hx("#ece6d8"); im[(r < 0.40) & (r > 0.385)] = _hx("#d8d0be"); im[(r < 0.30) & (r > 0.294)] = _hx("#d6cdba")
    a = math.radians(-32); p, q = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a); cu = 0.115 * np.sqrt(np.clip(1 - ((p + 0.03) / 0.26) ** 2, 0, 1)); pez = (np.abs(q) < cu) | ((p > 0.19) & (p < 0.32) & (np.abs(q) < (p - 0.17) * 0.75)); im[pez] = (_hx("#b5522c") * (0.80 + 0.45 * n[..., None]))[pez]
    im[pez & (np.abs(np.sin(p * 52)) > 0.965) & (np.abs(p) < 0.2)] = _hx("#4a2214"); im[np.abs(q) < 0.006] = np.where(pez[np.abs(q) < 0.006][:, None], _hx("#e2b58c"), im[np.abs(q) < 0.006])
    for cx, cy, c1, c2 in ((0.20, 0.20, "#d6c24a", "#efe6a8"), (0.27, 0.10, "#d6c24a", "#efe6a8"), (-0.24, -0.16, "#8f9f42", "#dfe6b0")): z = np.hypot(X - cx, Y - cy); im[z < 0.055] = _hx(c1); im[z < 0.046] = _hx(c2); im[(z < 0.044) & (np.abs(np.sin(4 * np.arctan2(Y - cy, X - cx))) < 0.10)] = _hx("#fbf8e2")
    for k in range(26): z = np.hypot((X + 0.16 * math.cos(k * 2.4) * (0.4 + (k % 5) / 6)) * 1.0, (Y + 0.17 * math.sin(k * 2.4) * (0.4 + (k % 4) / 5)) * 1.5); im[z < 0.011] = _hx("#54703a")
    _pega(d, im, x0, y0)


def _partitura(d, w, h):
    """Vals a dos páginas: pentagramas con clave, compases, plicas unidas y ligaduras."""
    _papel(d, w, h, "#f7f3e7"); texto_centrado(d, w * 0.25, h * 0.045, "Vals de la isla", fuente("serif_b", int(h * 0.052)), TINTA); texto_centrado(d, w * 0.25, h * 0.110, "para piano", fuente("cursiva", int(h * 0.034)), "#5a5348"); e = h * 0.0125
    for lado in (0, 1):
        for s in range(5 if not lado else 6):
            y = h * ((0.205 if not lado else 0.075) + s * 0.150); x0, x1 = lado * w / 2 + w * 0.035, (lado + 1) * w / 2 - w * 0.035
            for k in range(5): d.line([x0, y + k * e, x1, y + k * e], fill="#4a453d", width=1)
            for b in range(4): xb = x0 + (x1 - x0) * (0.10 + 0.30 * b); d.line([xb if b else x0, y, xb if b else x0, y + 4 * e], fill="#4a453d", width=K - 1)
            d.arc([x0 + e * 0.8, y - e * 0.6, x0 + e * 3.0, y + e * 3.2], 40, 330, fill="#1c1a17", width=K); d.line([x0 + e * 1.9, y - e * 1.2, x0 + e * 1.9, y + e * 5.0], fill="#1c1a17", width=K)
            for b in range(3):
                pts = []
                for q in range(3 if (b + s) % 3 else 5):
                    m = 3 if (b + s) % 3 else 5; x = x0 + (x1 - x0) * (0.13 + 0.30 * b + 0.25 * (q + 0.3) / m); yy = y + e * (2 + round(3.6 * math.sin(q * 1.3 + s * 1.7 + b * 2.1 + lado)) / 2); pts.append((x, yy)); d.ellipse([x - e * 0.66, yy - e * 0.48, x + e * 0.66, yy + e * 0.48], fill="#1c1a17")
                tope = min(p[1] for p in pts) - e * 3.0
                for i, (x, yy) in enumerate(pts): d.line([x + e * 0.6, yy, x + e * 0.6, tope if len(pts) > 3 else yy - e * 3.2], fill="#1c1a17", width=K - 1)
                if len(pts) > 3: d.line([pts[0][0] + e * 0.6, tope, pts[-1][0] + e * 0.6, tope], fill="#1c1a17", width=int(e * 0.5))
                elif s % 2: d.arc([pts[0][0], y - e * 2.8, pts[-1][0], y + e * 0.4], 200, 340, fill="#1c1a17", width=K - 1)


def _plano(d, w, h):
    """Planta de la villa: muros llenos, puertas con su arco, muebles en línea fina, cotas y norte."""
    d.rectangle([0, 0, w, h], fill="#f1ede1"); m, c = K * 4, "#2b4048"; X, Y = lambda q: w * (0.07 + 0.80 * q), lambda q: h * (0.09 + 0.70 * q)
    for a in ((0, 0, 1, 0), (0, 1, 0.62, 1), (0.62, 0.62, 0.62, 1), (0.62, 0.62, 1, 0.62), (0, 0, 0, 1), (1, 0, 1, 0.62), (0.38, 0, 0.38, 0.30), (0.38, 0.46, 0.38, 1), (0.70, 0, 0.70, 0.44), (0, 0.55, 0.22, 0.55), (0.32, 0.55, 0.38, 0.55)): d.line([X(a[0]), Y(a[1]), X(a[2]), Y(a[3])], fill=c, width=m)
    for x, y, a0 in ((0.38, 0.30, 0), (0.22, 0.55, 270), (0.70, 0.44, 0)): r = w * 0.055; d.arc([X(x) - r, Y(y) - r, X(x) + r, Y(y) + r], a0, a0 + 90, fill="#8a949a", width=K - 1)
    for a in ((0.06, 0.10, 0.24, 0.36), (0.06, 0.66, 0.20, 0.90), (0.44, 0.08, 0.64, 0.16), (0.44, 0.60, 0.56, 0.90), (0.76, 0.10, 0.94, 0.34), (0.46, 0.28, 0.60, 0.40)): d.rounded_rectangle([X(a[0]), Y(a[1]), X(a[2]), Y(a[3])], K * 2, outline="#8a949a", width=K - 1)
    d.rounded_rectangle([X(0.68), Y(0.72), X(0.99), Y(0.98)], K * 4, outline="#6f9aa0", width=K); texto_centrado(d, X(0.835), Y(0.81), "alberca", fuente("cursiva", int(h * 0.036)), "#6f9aa0")
    for x0, x1 in ((0, 0.38), (0.38, 0.70), (0.70, 1)): d.line([X(x0), h * 0.845, X(x1), h * 0.845], fill="#a09a8c", width=1); [d.line([X(x), h * 0.832, X(x), h * 0.858], fill="#a09a8c", width=K - 1) for x in (x0, x1)]
    d.text((w * 0.07, h * 0.89), "VILLA HORIZONTE", font=fuente("sans_b", int(h * 0.042)), fill=c); d.text((w * 0.42, h * 0.895), "planta baja · 1:100", font=fuente("sans", int(h * 0.034)), fill="#7a7466"); d.polygon([(w * 0.93, h * 0.84), (w * 0.95, h * 0.94), (w * 0.93, h * 0.915), (w * 0.91, h * 0.94)], fill=c)


# ── Portadas ──────────────────────────────────────────────────────────────────────────────
def _portada(tit, sub, fondo, tinta, dibujo):
    """Portada de editorial: mucho aire, un solo dibujo y tipografía chica."""
    def pinta(d, w, h):
        _pega(d, _hx(fondo) * (0.97 + 0.05 * _nube(w, h, 3 * K, len(tit))[..., None])); dibujo(d, w, h, tinta, fondo)
        for i, t in enumerate(tit.split("|")): d.text((w * 0.09, h * (0.065 + 0.082 * i)), t, font=fuente("serif", int(h * 0.074)), fill=tinta)
        d.text((w * 0.09, h * 0.925), sub, font=fuente("sans", int(h * 0.030)), fill=tinta)
    return pinta


def _d_casa(d, w, h, t, f):
    for k, (x0, x1, y) in enumerate(((0.09, 0.91, 0.62), (0.22, 0.91, 0.52))): d.rectangle([w * x0, h * y, w * x1, h * (y + 0.022)], fill=t)
    for i in range(9): x = w * (0.13 + 0.092 * i); d.line([x, h * 0.642, x, h * 0.80], fill=t, width=K)
    d.rectangle([w * 0.09, h * 0.80, w * 0.91, h * 0.808], fill=t); d.ellipse([w * 0.60, h * 0.34, w * 0.76, h * 0.34 + w * 0.16], fill="#c08a5c")


def _d_mar(d, w, h, t, f):
    for i in range(15): y = h * (0.40 + 0.030 * i); d.line([(w * (0.09 + 0.82 * q / 40), y + h * 0.013 * math.sin(q * 0.42 + i * 0.55) * (1 - i / 22)) for q in range(41)], fill=mezcla_hex(t, f, i / 24), width=max(1, K - i // 6))


def _d_mesa(d, w, h, t, f):
    c, r = (w * 0.5, h * 0.585), w * 0.29; d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=t); d.ellipse([c[0] - r * 0.72, c[1] - r * 0.72, c[0] + r * 0.72, c[1] + r * 0.72], outline=f, width=K)
    for s in (-1, 1): d.pieslice([c[0] + s * r * 0.10 - r * 0.42, c[1] - r * 0.42, c[0] + s * r * 0.10 + r * 0.42, c[1] + r * 0.42], 90 if s < 0 else 270, 270 if s < 0 else 450, fill=f)


def _d_hoja(d, w, h, t, f):
    x, y = w * 0.5, h * 0.86; d.line([x, y, x, h * 0.36], fill=t, width=K)
    for i in range(7):
        for s in (-1, 1): z = y - h * (0.07 + 0.066 * i); L = w * 0.33 * math.sin(PI * (0.30 + 0.09 * i)); d.polygon([(x, z), (x + s * L * 0.5, z - h * 0.062), (x + s * L, z - h * 0.070), (x + s * L * 0.55, z - h * 0.022)], fill=t)


def _d_arcos(d, w, h, t, f):
    for i in range(5): r = w * (0.39 - 0.075 * i); d.pieslice([w / 2 - r, h * 0.84 - r, w / 2 + r, h * 0.84 + r], 180, 360, fill=(t, f)[i % 2])


def _d_ruta(d, w, h, t, f):
    for i in range(7): d.line([w * 0.09, h * (0.36 + 0.085 * i), w * 0.91, h * (0.36 + 0.085 * i)], fill=mezcla_hex(t, f, 0.72), width=1); d.line([w * (0.09 + 0.1367 * i), h * 0.36, w * (0.09 + 0.1367 * i), h * 0.87], fill=mezcla_hex(t, f, 0.72), width=1)
    P = [(w * (0.15 + 0.68 * q / 24), h * (0.80 - 0.36 * (q / 24) ** 1.4 + 0.035 * math.sin(q * 0.8))) for q in range(25)]
    for i in range(0, 24, 2): d.line([P[i], P[i + 1]], fill=t, width=K)
    for p in (P[0], P[-1]): d.ellipse([p[0] - K * 3, p[1] - K * 3, p[0] + K * 3, p[1] + K * 3], fill=t)


def mezcla_hex(a, b, t):
    c = _hx(a) * (1 - t) + _hx(b) * t; return "#%02x%02x%02x" % tuple(int(q) for q in c)


# ── Naipes ───────────────────────────────────────────────────────────────────────────────
def _palo(d, x, y, r, p, c):
    if p == "d": d.polygon([(x, y - r), (x + r * 0.74, y), (x, y + r), (x - r * 0.74, y)], fill=c); return
    s = 1 if p == "p" else -1                                                           # pica de cabeza = corazón
    d.ellipse([x - r * 0.88, y - r * 0.42 + (r * 0.10 if s > 0 else -r * 0.22), x, y + r * 0.46 + (r * 0.10 if s > 0 else -r * 0.22)], fill=c); d.ellipse([x, y - r * 0.42 + (r * 0.10 if s > 0 else -r * 0.22), x + r * 0.88, y + r * 0.46 + (r * 0.10 if s > 0 else -r * 0.22)], fill=c)
    d.polygon([(x - r * 0.84, y + s * r * 0.02), (x, y - s * r), (x + r * 0.84, y + s * r * 0.02), (x, y + s * r * 0.45)], fill=c)
    if p == "p": d.polygon([(x, y + r * 0.2), (x + r * 0.34, y + r), (x - r * 0.34, y + r)], fill=c)


def _naipe(n, p):
    c = "#a8261e" if p in "cd" else "#1d1d20"
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill="#fbf9f2"); d.rounded_rectangle([K, K, w - K, h - K], K * 6, outline="#d3ccbb", width=1); f = fuente("serif", int(h * 0.135))
        for q in (0, 1):
            im = d._image if q == 0 else None
            if q: d._image.paste(d._image.rotate(180), (0, 0)) if False else None
            x = w * 0.135 if q == 0 else w * 0.865; y = h * 0.045 if q == 0 else h * 0.80; texto_centrado(d, x, y, n, f, c); _palo(d, x, h * (0.225 if q == 0 else 0.775), h * 0.036, p, c)
        if n == "A": _palo(d, w / 2, h / 2, h * 0.15, p, c)
        elif n == "10": [_palo(d, w * x, h * y, h * 0.052, p, c) for x in (0.34, 0.66) for y in (0.16, 0.385, 0.615, 0.84)]; [_palo(d, w * 0.5, h * y, h * 0.052, p, c) for y in (0.27, 0.73)]
        else:                                                                           # las figuras, a línea: corona y manto en espejo
            d.rectangle([w * 0.25, h * 0.13, w * 0.75, h * 0.87], outline=LATON, width=K - 1); _palo(d, w * 0.33, h * 0.19, h * 0.035, p, c); _palo(d, w * 0.67, h * 0.81, h * 0.035, p, c)
            for s in (-1, 1):
                Y = lambda q: h / 2 - s * h * q; d.polygon([(w * 0.27, Y(0)), (w * 0.73, Y(0)), (w * 0.62, Y(0.17)), (w * 0.38, Y(0.17))], fill=(NOCHE, BARRO, SALVIA)["KQJ".index(n)]); d.polygon([(w * 0.46, Y(0)), (w * 0.54, Y(0)), (w * 0.52, Y(0.17)), (w * 0.48, Y(0.17))], fill="#d0a95c")
                r = w * 0.105; d.ellipse([w / 2 - r, Y(0.225) - r, w / 2 + r, Y(0.225) + r], fill="#ecdcc0", outline="#5a4a38", width=1); d.polygon([(w * 0.39, Y(0.265)), (w * 0.37, Y(0.34)), (w * 0.44, Y(0.30)), (w * 0.5, Y(0.35)), (w * 0.56, Y(0.30)), (w * 0.63, Y(0.34)), (w * 0.61, Y(0.265))], fill="#d0a95c")
    return pinta


def _dorso(d, w, h):
    d.rectangle([0, 0, w, h], fill="#fbf9f2"); d.rounded_rectangle([w * 0.06, h * 0.045, w * 0.94, h * 0.955], K * 4, fill=NOCHE)
    for i in range(-16, 30):
        for s in (-1, 1): a, b = (w * 0.06 * i, 0), (w * 0.06 * i + s * h * 0.55, h); d.line([a, b], fill="#3a545c", width=1)
    for q in (np.array([0, 0, w, h * 0.045]), np.array([0, h * 0.955, w, h]), np.array([0, 0, w * 0.06, h]), np.array([w * 0.94, 0, w, h])): d.rectangle(list(q), fill="#fbf9f2")
    d.rounded_rectangle([w * 0.12, h * 0.085, w * 0.88, h * 0.915], K * 3, outline="#c9ad72", width=K - 1); d.ellipse([w * 0.27, h / 2 - w * 0.23, w * 0.73, h / 2 + w * 0.23], fill=NOCHE); _sello(d, w / 2, h / 2, w * 0.19, "#c9ad72")


# ── Tarjetas y etiquetas ────────────────────────────────────────────────────────────────────
def _marco(d, w, h, c=LATON, m=0.05): q = int(min(w, h) * m); d.rectangle([q, q, w - q, h - q], outline=c, width=max(1, K - 1))


def _menu(d, w, h):
    d.rectangle([0, 0, w, h], fill="#f6f1e5"); _marco(d, w, h, LATON, 0.045); _sello(d, w / 2, h * 0.115, h * 0.045); texto_centrado(d, w / 2, h * 0.185, "Esta noche", fuente("serif", int(h * 0.066)), NOCHE); y = 0.31
    for t, s in (("Ceviche de corvina", "toronja, hoja santa"), ("Pulpo al olivo", "papa de la huerta"), ("Mole con pato", "plátano macho"), ("Flan de la casa", "sal de mar")): texto_centrado(d, w / 2, h * y, t, fuente("serif", int(h * 0.041)), TINTA); texto_centrado(d, w / 2, h * (y + 0.050), s, fuente("cursiva", int(h * 0.032)), "#7a7060"); y += 0.135
    texto_centrado(d, w / 2, h * 0.895, "Isla La Encantada", fuente("cursiva", int(h * 0.031)), LATON)


def _bienvenida(d, w, h):
    d.rectangle([0, 0, w, h], fill="#f6f1e5"); _marco(d, w, h); _sello(d, w / 2, h * 0.24, h * 0.10); texto_centrado(d, w / 2, h * 0.39, "Bienvenidos", fuente("serif", int(h * 0.135)), NOCHE)
    for i, t in enumerate(("su villa los esperaba", "Isla La Encantada")): texto_centrado(d, w / 2, h * (0.60 + 0.145 * i), t, fuente("cursiva", int(h * (0.088 if not i else 0.066))), "#5a5348" if not i else LATON)


def _lugar(d, w, h): d.rectangle([0, 0, w, h], fill="#f6f1e5"); _marco(d, w, h, LATON, 0.07); _sello(d, w / 2, h / 2, h * 0.20)


def _ficha(d, w, h):
    d.rectangle([0, 0, w, h], fill="#fbfaf6")
    for y, t, e, z, c in ((0.12, "Marea alta", "serif_b", 0.18, "#26231f"), (0.36, "óleo sobre lino, 160 × 200 cm", "cursiva", 0.088, "#5a5348"), (0.52, "Taller de la isla", "sans", 0.088, "#5a5348"), (0.74, "Colección de la villa", "sans", 0.070, "#8a8274")): d.text((w * 0.08, h * y), t, font=fuente(e, int(h * z)), fill=c)


def _et_sol(d, w, h):
    d.rectangle([0, 0, w, h], fill="#efe6d2"); r = h * 0.17; d.ellipse([w / 2 - r, h * 0.26 - r, w / 2 + r, h * 0.26 + r], fill="#c98a4a"); texto_centrado(d, w / 2, h * 0.46, "SOL 50", fuente("sans_b", int(h * 0.17)), NOCHE)
    for i, t in enumerate(("protector mineral", "coco · óxido de zinc")): texto_centrado(d, w / 2, h * (0.68 + 0.12 * i), t, fuente("sans", int(h * 0.085)), "#5a5348")


def _et_jabon(d, w, h): d.rectangle([0, 0, w, h], fill="#f1ede1"); _marco(d, w, h, "#b8ab90", 0.06); texto_centrado(d, w / 2, h * 0.24, "jabón", fuente("cursiva", int(h * 0.20)), NOCHE); d.line([w * 0.40, h * 0.53, w * 0.60, h * 0.53], fill=LATON, width=K - 1); texto_centrado(d, w / 2, h * 0.60, "limón y romero", fuente("sans", int(h * 0.092)), "#5a5348"); texto_centrado(d, w / 2, h * 0.75, "250 ml", fuente("sans", int(h * 0.075)), "#8a8274")


def _et_cerillos(d, w, h): d.rectangle([0, 0, w, h], fill=BARRO); d.rectangle([w * 0.04, h * 0.07, w * 0.96, h * 0.93], outline="#ecd9b8", width=K - 1); d.text((w * 0.34, h * 0.26), "Farol", font=fuente("cursiva", int(h * 0.30)), fill="#f3e6cc"); d.text((w * 0.35, h * 0.64), "CERILLOS LARGOS", font=fuente("sans_b", int(h * 0.105)), fill="#f3e6cc"); x, y = w * 0.19, h * 0.5; d.polygon([(x, y - h * 0.30), (x + h * 0.15, y + h * 0.08), (x, y + h * 0.28), (x - h * 0.15, y + h * 0.08)], fill="#e9b45c"); d.polygon([(x, y - h * 0.02), (x + h * 0.07, y + h * 0.13), (x, y + h * 0.24), (x - h * 0.07, y + h * 0.13)], fill="#f7e6b8")


def _et_puros(d, w, h):
    d.rectangle([0, 0, w, h], fill="#4a2418"); _marco(d, w, h, "#c9a566", 0.06); _marco(d, w, h, "#c9a566", 0.10); _sello(d, w / 2, h * 0.30, h * 0.12, "#d9b97a"); texto_centrado(d, w / 2, h * 0.47, "Casa Encantada", fuente("serif", int(h * 0.145)), "#ecd6a4"); texto_centrado(d, w / 2, h * 0.68, "ENROLLADOS A MANO · 25", fuente("sans", int(h * 0.070)), "#c9a566")


def _palomitas(d, w, h):
    n = 7
    for i in range(n): d.rectangle([w * i / n, 0, w * (i + 1) / n, h], fill="#efe4cc" if i % 2 else "#9c3226")
    r = w * 0.36; c = (w / 2, h * 0.52); d.ellipse([c[0] - r, c[1] - r * 0.84, c[0] + r, c[1] + r * 0.84], fill="#f3e9d2", outline="#c9a566", width=K); texto_centrado(d, w / 2, h * 0.435, "Palomitas", fuente("cursiva", int(w * 0.118)), "#8a2a20"); texto_centrado(d, w / 2, h * 0.535, "CINE DE LA VILLA", fuente("sans_b", int(w * 0.050)), NOCHE)


# ── Pantallas: de noche no deslumbran y de día se leen ───────────────────────────────────────────
def _casa(d, w, h):
    """Control de la casa: hora, clima y tres escenas, sobre una foto oscura del mar."""
    y, x = np.mgrid[0:h, 0:w]; v = y / h; im = _hx("#24323a") * (1 - v[..., None]) + _hx("#6a5548") * v[..., None]; im += (np.exp(-np.hypot(x / w - 0.72, (v - 0.62) * h / w) * 6)[..., None] * _hx("#8a5a3a")) * 0.8; mar = v > 0.66 + 0.004 * np.sin(x / w * 40); im[mar] = (_hx("#16242b") + 24 * (np.sin(v * 420 + 3 * np.sin(x / w * 30)) > 0.7)[..., None])[mar]; _pega(d, im)
    c = "#f3ead8"; d.text((w * 0.07, h * 0.09), "19:40", font=fuente("sans", int(h * 0.20)), fill=c); d.text((w * 0.075, h * 0.325), "Buenas tardes", font=fuente("sans", int(h * 0.062)), fill="#d3c6b0"); d.text((w * 0.78, h * 0.11), "26°", font=fuente("sans", int(h * 0.115)), fill=c); d.text((w * 0.78, h * 0.25), "brisa", font=fuente("sans", int(h * 0.048)), fill="#d3c6b0")
    for i, (t, s) in enumerate((("Atardecer", "encendida"), ("Cena", "20:30"), ("Dormir", "—"))): x0 = w * (0.07 + 0.295 * i); d.rounded_rectangle([x0, h * 0.70, x0 + w * 0.27, h * 0.90], h * 0.035, fill="#e9dcc2" if not i else "#33434a"); d.text((x0 + w * 0.022, h * 0.735), t, font=fuente("sans_b", int(h * 0.052)), fill=NOCHE if not i else c); d.text((x0 + w * 0.022, h * 0.815), s, font=fuente("sans", int(h * 0.040)), fill="#5a5348" if not i else "#a9b2ae")


def _mayordomo(d, w, h):
    """La lista del día del mayordomo."""
    d.rectangle([0, 0, w, h], fill="#f1ece0"); d.rectangle([0, 0, w * 0.26, h], fill=NOCHE); _sello(d, w * 0.13, h * 0.16, h * 0.062, "#c9ad72")
    for i, t in enumerate(("Hoy", "Mañana", "Cocina", "Paseos")): d.text((w * 0.05, h * (0.32 + 0.10 * i)), t, font=fuente("sans_b" if not i else "sans", int(h * 0.050)), fill="#f3ead8" if not i else "#93a09f")
    d.text((w * 0.31, h * 0.075), "Hoy en la villa", font=fuente("serif", int(h * 0.082)), fill=NOCHE)
    for i, (a, b, ya) in enumerate((("08:00", "Desayuno en la terraza", 1), ("11:30", "Lancha al arrecife", 1), ("14:00", "Mesa para seis, pérgola", 1), ("18:15", "Copas en la azotea", 0), ("20:30", "Cena · fogón encendido", 0))):
        y = h * (0.245 + 0.140 * i); d.line([w * 0.31, y + h * 0.112, w * 0.95, y + h * 0.112], fill="#dcd4c2", width=1); d.text((w * 0.31, y + h * 0.020), a, font=fuente("sans", int(h * 0.044)), fill="#8a8274"); d.text((w * 0.43, y + h * 0.014), b, font=fuente("sans", int(h * 0.050)), fill="#8a8274" if ya else TINTA); r = h * 0.020; q = (w * 0.925, y + h * 0.047); d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=SALVIA if ya else None, outline=SALVIA if ya else "#b8ab90", width=K - 1)


def _trabajo(d, w, h):
    """Computadora de trabajo: un escrito a medias y, al lado, la foto del lugar."""
    y, x = np.mgrid[0:h, 0:w]; v = y / h; _pega(d, _hx("#33464c") * (1 - v[..., None]) + _hx("#8a7a68") * v[..., None]); d.rectangle([0, 0, w, h * 0.045], fill="#1c2426"); d.text((w * 0.02, h * 0.006), "Escritorio", font=fuente("sans", int(h * 0.026)), fill="#c9c4b8"); d.text((w * 0.93, h * 0.006), "10:12", font=fuente("sans", int(h * 0.026)), fill="#c9c4b8")
    d.rounded_rectangle([w * 0.05, h * 0.10, w * 0.62, h * 0.94], h * 0.014, fill="#f8f5ee"); d.rounded_rectangle([w * 0.05, h * 0.10, w * 0.62, h * 0.155], h * 0.014, fill="#e3ddd0"); [d.ellipse([w * (0.065 + 0.018 * i), h * 0.118, w * (0.065 + 0.018 * i) + h * 0.019, h * 0.137], fill="#b8ab90") for i in range(3)]
    d.text((w * 0.11, h * 0.21), "Notas de la terraza", font=fuente("serif", int(h * 0.060)), fill=TINTA); f = fuente("sans", int(h * 0.030)); yy = h * 0.32
    for t in _reparte(d, "La sombra de la pérgola llega a la mesa a la una. Mover los camastros un metro hacia el muro para que la tarde les dé de lado. Dejar libre la vista desde la cama: que lo primero de la mañana sea el agua. Pedir más lino, menos cojines, una sola lámpara por rincón.", f, w * 0.45): d.text((w * 0.11, yy), t, font=f, fill="#4a443a"); yy += h * 0.052
    x0, y0, W, H = int(w * 0.66), int(h * 0.10), int(w * 0.29), int(h * 0.46); q, z = np.mgrid[0:H, 0:W]; q = q / H; im = _hx("#e6cfae") * (1 - q[..., None]) + _hx("#c98f6a") * q[..., None]; m = q > 0.55; im[m] = (_hx("#2f5a62") * (1.25 - 0.5 * q[..., None]))[m]; mo = (q > 0.55 - 0.30 * np.exp(-((z / W - 0.62) / 0.17) ** 2)) & ~m; im[mo] = _hx("#5a4a50"); _pega(d, im, x0, y0)
    d.rounded_rectangle([w * 0.66, h * 0.62, w * 0.95, h * 0.94], h * 0.014, fill="#f8f5ee"); d.text((w * 0.68, h * 0.65), "Jueves", font=fuente("sans_b", int(h * 0.036)), fill=BARRO)
    for i, t in enumerate(("9:00  llamada corta", "12:00  nadar", "17:00  revisar planos")): d.text((w * 0.68, h * (0.72 + 0.062 * i)), t, font=fuente("sans", int(h * 0.029)), fill="#4a443a")


def _esfera(marcas, unidad, aguja):
    """Carátula chica de instrumento (báscula, manómetro): tres cuartos de vuelta, números y su aguja."""
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill="#f3ecdd"); c = w / 2; en = lambda q, r: (c + r * c * math.cos(math.radians(135 + 270 * q)), c + r * c * math.sin(math.radians(135 + 270 * q)))
        for i in range(31): d.line([en(i / 30, 0.92), en(i / 30, 0.84 if i % 5 else 0.76)], fill="#2c2824", width=K - 2 + (i % 5 == 0))
        for i, t in enumerate(marcas): x, y = en(i / (len(marcas) - 1), 0.58); texto_centrado(d, x, y - h * 0.075, t, fuente("sans", int(h * 0.12)), "#2c2824")
        texto_centrado(d, c, h * 0.68, unidad, fuente("sans", int(h * 0.10)), "#7a7060"); d.line([en(aguja, -0.16), en(aguja, 0.80)], fill=BARRO, width=K); d.ellipse([c - w * 0.05, c - w * 0.05, c + w * 0.05, c + w * 0.05], fill="#2c2824")
    return pinta


def _teclado(d, w, h):
    d.rectangle([0, 0, w, h], fill="#b9babb"); F = ("1234567890'¿", "qwertyuiop´+", "asdfghjklñ{}", "zxcvbnm,.-")
    for j in range(5):
        u = (w - 4 * K) / 14; y0, y1 = 2 * K + j * (h - 4 * K) / 5, 2 * K + (j + 0.86) * (h - 4 * K) / 5
        T = [1] * 14 if j < 4 else [1.2, 1.2, 1.3, 5.4, 1.3, 1.2, 1.2, 1.2]; x = 2 * K
        for i, a in enumerate(T):
            d.rounded_rectangle([x, y0, x + (a - 0.14) * u, y1], K * 1.6, fill="#242528")
            if j < 4 and 0 < i <= len(F[j]): texto_centrado(d, x + 0.43 * u, y0 + (y1 - y0) * 0.14, F[j][i - 1].upper(), fuente("sans", int((y1 - y0) * 0.56)), "#c9cacb")
            x += a * u


# ── Lomos ────────────────────────────────────────────────────────────────────────────────
TITULOS = ("Mareas", "El faro y la sal", "Viento del sur", "Cuaderno de selva", "Las islas", "Orquídeas", "Barro y fuego", "La pesca", "Volcanes", "Cartas de navegar", "Casa con patio", "Luz de tarde",
           "Historia del café", "Aves del manglar", "La mesa larga", "Madera", "Un año en el mar", "El jardín lento", "Boleros", "Piedra", "Doce tormentas", "La siesta", "Hilo y telar", "Agua dulce")


def _lomo(i, t):
    f, c = ((NOCHE, "#d9bd84"), ("#ece4d2", "#4a3a2a"), ("#5a2e22", "#e6cd98"), ("#26282a", "#d9cfba"))[i % 4]
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill=f); d.line([0, h * 0.10, w, h * 0.10], fill=c, width=K - 1); d.line([0, h * 0.90, w, h * 0.90], fill=c, width=K - 1); z = int(h * 0.56)
        while d.textlength(t, font=fuente(("serif", "cursiva")[i % 2], z)) > w * 0.90: z -= 1
        texto_centrado(d, w / 2, h * 0.5 - z * 0.62, t, fuente(("serif", "cursiva")[i % 2], z), c)
    return pinta


def agrega(A):
    """Celdas nuevas, siempre al final del atlas."""
    pon = lambda n, w, h, f: A.celda(n, w, h, _fino(f))
    for n, p in (("A", "c"), ("K", "p"), ("Q", "c"), ("J", "p"), ("10", "c")): pon("carta_" + n.lower(), 96, 138, _naipe(n, p))
    pon("carta_dorso", 96, 138, _dorso); pon("marca_sol", 110, 96, _et_sol); pon("marca_jabon", 90, 90, _et_jabon); pon("marca_cerillos", 130, 76, _et_cerillos)
    pon("globo_papel", 456, 228, _globo); pon("hojas_visitas", 342, 228, _visitas); pon("hojas_novela", 342, 228, _paginas); pon("hojas_receta", 342, 228, _receta); pon("disco", 228, 228, _vinilo); pon("caratula", 228, 228, _reloj)
    for k, v in dict(arquitectura=("Casas|del trópico", "Editorial Pérgola", "#e4ddcd", "#2e4249", _d_casa), mar=("Mar adentro", "fotografías", "#1f434d", "#e6dcc4", _d_mar), cocina=("La mesa|de la isla", "cien recetas", "#a4553a", "#f0e4cb", _d_mesa),
                     jardin=("Jardín|volcánico", "láminas de botánica", "#56664f", "#ece6d6", _d_hoja), arte=("Arcos", "cuaderno de arte", "#c79a63", "#33261d", _d_arcos), viaje=("Bitácora", "rutas de navegación", "#27292b", "#cdb27c", _d_ruta)).items(): pon("tapa_" + k, 180, 228, _portada(*v))
    pon("hojas_vals", 342, 228, _partitura); pon("carta_menu", 150, 220, _menu); pon("planta_villa", 300, 204, _plano); pon("tarjeta_sello", 130, 87, _lugar)
    pon("v_trabajo", 370, 216, _trabajo); pon("v_casa", 324, 216, _casa); pon("v_mayordomo", 324, 216, _mayordomo); pon("bote_palomitas", 160, 216, _palomitas); pon("tarjeta_bienvenida", 240, 174, _bienvenida); pon("marca_puros", 180, 115, _et_puros); pon("ficha_obra", 150, 100, _ficha); pon("teclas", 256, 96, _teclado)
    for i, t in enumerate(TITULOS): pon(f"lomo_{i}", 150, 24, _lomo(i, t))
    x, y, _, alto, _ = A.celdas["teclas"]                                               # el hueco bajo el teclado: dos carátulas de instrumento
    for i, (n, f) in enumerate((("esfera_kilos", _esfera("0 1 2 3 4 5".split(), "kg", 0.0)), ("esfera_bar", _esfera("0 4 8 12 16".split(), "bar", 0.56)))): A.celdas[n] = (x + i * 114, y + alto + 6, 108, 108, _fino(f))
