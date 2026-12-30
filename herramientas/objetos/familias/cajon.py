# RLR · Isla La Encantada — Ricardo López Reyero
# Familia CAJÓN: lo que se guarda en los cajones de cuartos, suites y villas, hecho para verse a 25 cm y tomarse con la mano.
# Aquí viven el atlas de impresos de la familia, las ayudas de modelado y `pieza`, con la que se registra cada cosa. Las cosas:
#   cajon_noche.py (buró) · cajon_papel.py (escritorio) · cajon_tocador.py (tocador y baño) · cajon_ropa.py (clóset) ·
#   cajon_joya.py (vestidor) · cajon_juego.py (consola) · cajon_cocina.py (cocina)
# Qué va en qué cajón: ../contenido_cajones.py. Se exportan una por una a web/mundo/modelos/objetos/cajones/<id>.glb.
#
# Marco: como en la mano o sobre la mesa. Quien mira está en −Y: +X a su derecha, +Y se aleja (en un papel, arriba), +Z sube.
# Marcas, títulos y textos son inventados. Colores en sRGB.
import contextlib
import math
import pathlib

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from lib import PI, Atlas, arco, circulo, curva, mezcla, objeto, rect_redondo  # noqa: F401  (las usan las hermanas)

_RLR = "Ricardo López Reyero"
ATLAS = Atlas("cajon", lado=2048)
IMP = ATLAS.material
FICHAS = {}                                                   # id → {n: nombre con artículo, t: frase, …}: lo que la web necesita saber de cada cosa
ISLA, ORO, TINTA, HUESO, NOCHE = "ISLA LA ENCANTADA", "#b08a4c", "#22303a", "#f5f0e4", "#14262f"
M_ORO, M_ROSA, M_PLATA, M_NEGRO, M_BRONCE = "#e3b25a", "#dd9d80", "#d9d9d6", "#2a2a2d", "#a8763c"      # color del material «metal»
CUERO, CHOCOLATE, MARINO, VINO, BOTELLA, ARENA, CAMEL = "#8a4f28", "#3a2115", "#1b2a40", "#4d1220", "#1c3a30", "#c9b38e", "#b07c48"
NOGAL, OLIVO, EBANO, HAYA = "#5a3721", "#a9804c", "#261a14", "#c79b68"


# ── Registro ────────────────────────────────────────────────────────────────────────────────────────────
def pieza(id_, nombre, frase, sub, colores=None, **ficha):
    """Registra una cosa que se toma. `nombre` con su artículo («la pluma fuente»: así sale el aviso «Tomar la pluma fuente»),
    `frase` = la ficha que se lee con ella en la mano. `colores` = {"vino": ("la corbata vino", dato), …} hace una por color:
    los ids salen «corbata_vino» y la función recibe (o, dato). `acostada` = se modela de pie y se guarda acostada, con la etiqueta
    hacia arriba (frascos y botellas que no caben parados en un cajón). Lo demás va a la ficha: `gracia` (qué hace: rocia, brujula,
    reloj, lupa, suena, prende, gira), `sale` (punto de donde rocía o suena), `sonido`, `mano` («pie» = se ve parada, «plano» = de cara)."""
    acuesta = ficha.pop("acostada", False)
    if acuesta and "sale" in ficha:
        x, y, z = ficha["sale"]; ficha["sale"] = (x, z, -y)

    def modela(o, f, args):
        if acuesta:
            with o.en(rx=-90):
                f(o, *args)
        else:
            f(o, *args)

    def deco(f):
        for suf, (n, dato) in (colores or {"": (nombre, None)}).items():
            i = f"{id_}_{suf}" if suf else id_
            limpio = n.split(" ", 1)[1]
            FICHAS[i] = dict(n=n, t=frase, base=id_, **ficha)
            objeto(i, limpio[0].upper() + limpio[1:], sub)(lambda o, a=(dato,) if colores else (): modela(o, f, a))
        return f
    return deco


@contextlib.contextmanager
def parte(o, nombre, pivote=(0, 0, 0), eje=(1, 0, 0), ang=0.0, corre=None, tarda=0.0):
    """Lo que se modele dentro se MUEVE con el objeto en la mano: gira `ang` grados alrededor de `eje` en `pivote`, o se `corre` un
    vector (metros), empezando a la fracción `tarda` del gesto. Los nombres hora, min, seg y aguja los mueve la web según el caso."""
    antes = {m: sum(len(i) for i in p["I"]) for m, p in o.partes.items()}
    yield
    M = o._pila[-1]
    tramos = {m: (antes.get(m, 0), sum(len(i) for i in p["I"]) - antes.get(m, 0)) for m, p in o.partes.items()}
    if not hasattr(o, "moviles"):
        o.moviles = []
    o.moviles.append(dict(nombre=nombre, tramos={m: t for m, t in tramos.items() if t[1]}, pivote=(M @ [*pivote, 1])[:3], eje=M[:3, :3] @ np.array(eje, float), ang=ang,
                          corre=None if corre is None else M[:3, :3] @ np.array(corre, float), tarda=tarda))


# ── Impresos ─────────────────────────────────────────────────────────────────────────────────────────────
_LETRAS = {"serif": "crosextra/Caladea-Regular", "serif_b": "crosextra/Caladea-Bold", "cursiva": "crosextra/Caladea-Italic", "fina": "freefont/FreeSerif", "fina_i": "freefont/FreeSerifItalic",
           "sans": "crosextra/Carlito-Regular", "sans_b": "crosextra/Carlito-Bold", "mano": "freefont/FreeSerifBoldItalic"}


def letra(estilo, px):
    ruta = pathlib.Path("/usr/share/fonts/truetype") / f"{_LETRAS[estilo]}.ttf"
    if ruta.exists():
        return ImageFont.truetype(str(ruta), int(px))
    from lib import fuente
    return fuente({"fina": "serif", "fina_i": "cursiva", "mano": "cursiva"}.get(estilo, estilo), int(px))


def centra(d, cx, y, txt, f, tinta, abre=0):
    """Texto centrado con las letras separadas `abre` pixeles (los títulos de lujo respiran)."""
    w = sum(d.textlength(c, font=f) + abre for c in txt) - abre
    x = cx - w / 2
    for c in txt:
        d.text((x, y), c, font=f, fill=tinta); x += d.textlength(c, font=f) + abre


def celda(nombre, w, h, pinta, q=3):
    """Celda del atlas pintada `q` veces más grande y reducida: círculos y diagonales salen lisos."""
    def g(d, w_, h_):
        im = Image.new("RGB", (w_ * q, h_ * q), HUESO)
        pinta(ImageDraw.Draw(im), w_ * q, h_ * q)
        d._image.paste(im.resize((w_, h_), Image.LANCZOS))
    return ATLAS.celda(nombre, w, h, g)


def volcan(d, x, y, r, c=ORO, g=None):
    """El sello de la isla: volcán y dos olas en un círculo."""
    g = g or max(1, int(r / 12))
    d.ellipse([x - r, y - r, x + r, y + r], outline=c, width=g)
    d.polygon([(x - r * 0.52, y + r * 0.2), (x - r * 0.1, y - r * 0.5), (x + r * 0.1, y - r * 0.5), (x + r * 0.52, y + r * 0.2)], fill=c)
    for k in (0.36, 0.58):
        d.arc([x - r * 0.5, y + r * k - r * 0.12, x, y + r * k + r * 0.12], 180, 360, fill=c, width=g); d.arc([x, y + r * k - r * 0.12, x + r * 0.5, y + r * k + r * 0.12], 0, 180, fill=c, width=g)


def etiqueta(titulo, sub="", fondo=HUESO, tinta=TINTA, oro=ORO, sello=True, marco=True, pie="", t=0.13):
    """Etiqueta sobria: filo dorado, sello, nombre y un renglón."""
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill=fondo)
        u = min(w, h)
        if marco:
            m = u * 0.05; d.rectangle([m, m, w - m, h - m], outline=oro, width=max(2, int(u * 0.012)))
        y = h * (0.14 if sello else 0.26)
        if sello:
            volcan(d, w / 2, y + u * 0.11, u * 0.11, oro); y += u * 0.29
        T = w * t
        for li in titulo.split("|"):
            f = letra("serif", T)
            while sum(d.textlength(c, font=f) + T * 0.08 for c in li) > w * 0.84 and T > 8:
                T *= 0.95; f = letra("serif", T)
            centra(d, w / 2, y, li, f, tinta, T * 0.08); y += T * 1.18
        if sub:
            q = min(T * 0.62, w * 0.075); f = letra("fina_i", q)
            for li in sub.split("|"):
                centra(d, w / 2, y + q * 0.4, li, f, tinta); y += q * 1.25
        if pie:
            centra(d, w / 2, h * 0.88 - w * 0.02, pie, letra("sans", w * 0.05), oro, w * 0.008)
    return pinta


def estampa(k):
    """Vistas de la isla pintadas a planos de color, como cartel de viaje: 0 atardecer · 1 palmar · 2 volcán · 3 fondo del mar · 4 velero · 5 noche."""
    cielos = [("#f6b35c", "#d9573c"), ("#bfe3df", "#f3e3bd"), ("#f2c9a0", "#7f9fb0"), ("#0f5f77", "#0a3650"), ("#8fd0dc", "#e9efe0"), ("#101c3a", "#3a4a78")]

    def pinta(d, w, h):
        a, b = (np.array(tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)), float) for c in cielos[k])
        for y in range(h):
            d.line([0, y, w, y], fill=tuple(int(v) for v in a + (b - a) * y / h))
        S = lambda *p: [(x * w, y * h) for x, y in p]
        ola = lambda y0, c, f=0.0, am=0.008: d.polygon(S(*[(i / 40, y0 + am * math.sin(i * 0.9 + f)) for i in range(41)], (1, 1), (0, 1)), fill=c)
        if k == 0:
            d.ellipse([w * 0.36, h * 0.30, w * 0.36 + h * 0.34, h * 0.64], fill="#ffe6a6"); ola(0.58, "#a8405a"); ola(0.68, "#7a2f55", 2); ola(0.80, "#46224a", 4)
            for i in range(5):
                d.line([w * (0.40 + 0.01 * i), h * (0.62 + i * 0.05), w * (0.62 - 0.01 * i), h * (0.62 + i * 0.05)], fill="#ffd58a", width=max(2, h // 130))
        elif k == 1:
            ola(0.62, "#2fa7a8"); ola(0.74, "#f0dcae", 1)
            for x0, al, s in ((0.22, 0.16, 1), (0.78, 0.26, -1), (0.62, 0.36, 1)):
                pts = [(x0 + s * 0.05 * (t / 10) ** 2, 0.82 - (0.82 - al) * t / 10) for t in range(11)]
                d.line(S(*pts), fill="#5b3c26", width=max(3, w // 50))
                cx, cy = pts[-1]
                for g in range(9):
                    an = PI * (0.02 + g / 8 * 0.96) + 0.2
                    d.line(S(*[(cx + math.cos(an) * 0.20 * t, cy - math.sin(an) * 0.13 * t + 0.16 * t * t) for t in np.linspace(0, 1, 9)]), fill="#1f5b3b" if g % 2 else "#2f7a48", width=max(3, w // 45))
        elif k == 2:
            d.polygon(S((0.02, 0.72), (0.40, 0.22), (0.47, 0.25), (0.54, 0.22), (0.98, 0.72)), fill="#4b5a52"); d.polygon(S((0.54, 0.22), (0.98, 0.72), (0.60, 0.72), (0.50, 0.40)), fill="#35443f")
            d.polygon(S((0.0, 0.72), (0.2, 0.56), (0.36, 0.66), (0.62, 0.58), (1, 0.72)), fill="#2f5b3c"); ola(0.71, "#2c8b93"); ola(0.82, "#1d6673", 2)
        elif k == 3:
            for i in range(7):
                d.polygon(S((0.1 + i * 0.13, 0), (0.16 + i * 0.13, 0), (0.05 + i * 0.16, 1), (-0.06 + i * 0.16, 1)), fill="#176f86" if i % 2 else "#13657c")
            for x, y, s, c in ((0.3, 0.3, 0.10, "#f3b23c"), (0.62, 0.42, 0.13, "#ef7b52"), (0.42, 0.56, 0.08, "#f6e6c0"), (0.75, 0.22, 0.07, "#8fe0d6")):
                d.ellipse([(x - s) * w, (y - s * 0.42) * h, (x + s * 0.7) * w, (y + s * 0.42) * h], fill=c); d.polygon(S((x + s * 0.5, y), (x + s * 1.2, y - s * 0.4), (x + s * 1.2, y + s * 0.4)), fill=c); d.ellipse([(x - s * 0.68) * w, (y - s * 0.12) * h, (x - s * 0.52) * w, (y + s * 0.02) * h], fill="#10222c")
            for i in range(16):
                x = i / 15; d.line(S((x, 1), (x + 0.02 * math.sin(i), 0.80 - 0.07 * (i % 3))), fill=("#e2685e", "#f0a35a", "#7a4f8f")[i % 3], width=max(4, w // 32))
        elif k == 4:
            ola(0.66, "#2b93a6"); ola(0.78, "#1b7186", 3)
            d.polygon(S((0.50, 0.16), (0.50, 0.62), (0.76, 0.62)), fill="#fbf6ea"); d.polygon(S((0.48, 0.24), (0.48, 0.62), (0.30, 0.62)), fill="#e2684a"); d.polygon(S((0.26, 0.65), (0.78, 0.65), (0.70, 0.72), (0.34, 0.72)), fill="#6b3f26")
        else:
            rn = np.random.default_rng(8)
            for _ in range(90):
                x, y, r = rn.random() * w, rn.random() * h * 0.6, rn.random() * w * 0.004 + 1
                d.ellipse([x - r, y - r, x + r, y + r], fill="#f6f0d8")
            d.ellipse([w * 0.66, h * 0.12, w * 0.66 + h * 0.16, h * 0.28], fill="#fdf6df"); d.polygon(S((0.0, 0.76), (0.32, 0.42), (0.42, 0.42), (0.8, 0.76)), fill="#0c1428"); ola(0.74, "#1c2c58"); ola(0.85, "#142044", 2)
    return pinta


def postal(k, titulo):
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill="#fbf7ec"); m = int(min(w, h) * 0.055)
        im = Image.new("RGB", (w - 2 * m, h - 2 * m)); estampa(k)(ImageDraw.Draw(im), *im.size); d._image.paste(im, (m, m))
        centra(d, w / 2, h - m - h * 0.13, titulo, letra("serif_b", h * 0.085), "#fbf7ec", h * 0.012)
    return pinta


# ── Formas que se repiten ────────────────────────────────────────────────────────────────────────────────
def losa(o, x0, x1, y0, y1, z0, z1, mat, col=None, r=0.0):
    with o.en((x0 + x1) / 2, (y0 + y1) / 2, z0):
        o.caja(x1 - x0, y1 - y0, z1 - z0, mat, col, r=r)


def bisel(o, w, d, h, mat, col=None, r=0.004, b=0.001, fondo=True, n=3):
    """Losa de esquinas redondas y canto matado: tapas, estuches, cajitas."""
    o.extrusion(rect_redondo(w, d, r, n), h, mat, col, bisel=b, fondo=fondo)


def marco_abierto(o, w, d, h, g, mat, col=None, r=0.004):
    """Las cuatro paredes de una cajita (sin tapa ni piso), de grueso g."""
    for s in (-1, 1):
        losa(o, *sorted((s * w / 2, s * (w / 2 - g))), -d / 2, d / 2, 0, h, mat, col, r=min(0.0012, g * 0.3)); losa(o, -w / 2 + g, w / 2 - g, *sorted((s * d / 2, s * (d / 2 - g))), 0, h, mat, col, r=min(0.0012, g * 0.3))


def estuche(o, w, d, h, mat, col, forro="#e8dcc6", tapa=0.4, ang=112, r=0.006, g=0.0035, filo=M_ORO, bot=True, forro_mat="terciopelo"):
    """Estuche con bisagra atrás: base con cama forrada (z de la cama = lo que devuelve) y tapa que abre sola en la mano."""
    hb = h * (1 - tapa)
    marco_abierto(o, w, d, hb, g, mat, col); losa(o, -w / 2 + g * 0.5, w / 2 - g * 0.5, -d / 2 + g * 0.5, d / 2 - g * 0.5, 0, 0.002, mat, col)
    cama = max(0.0025, hb - max(0.012, hb * 0.55))
    with o.en(0, 0, 0.0015):
        o.mullido(w - 2 * g, d - 2 * g, cama - 0.0015, forro_mat, forro, r=0.0012, n=(3, 3, 1), infla=0.0004, fondo=False)
    if filo:
        for s in (-1, 1):
            losa(o, -w / 2 - 0.0003, w / 2 + 0.0003, *sorted((s * (d / 2 + 0.0003), s * (d / 2 - 0.0004))), hb - 0.0012, hb, "metal", filo)
    with parte(o, "tapa", (0, d / 2, hb), (1, 0, 0), -ang):
        with o.en(0, 0, hb):
            marco_abierto(o, w, d, h - hb - 0.002, g, mat, col)
            with o.en(0, 0, h - hb - 0.003):
                bisel(o, w, d, 0.003, mat, col, r=r, b=0.0012)
            losa(o, -w / 2 + g, w / 2 - g, -d / 2 + g, d / 2 - g, h - hb - 0.0045, h - hb - 0.003, forro_mat, forro)
            if bot:
                with o.en(0, -d / 2, 0.003, rx=90):
                    o.cilindro(0.0025, 0.002, "metal", 8, filo or M_ORO, bisel=0.0006)
    return cama


def tela(o, w, d, h, col, mat="textil", capas=2, r=None, arruga=0.0012, semilla=0):
    """Prenda doblada: capas gruesas con su doblez redondo hacia quien mira, apenas desfasadas."""
    e = h / capas
    for i in range(capas):
        with o.en(0.0015 * math.sin(semilla + i * 2.3), 0.001 * math.cos(semilla * 1.7 + i), i * e * 0.985, rz=0.5 * math.sin(semilla + i * 3.1)):
            o.mullido(w * (1 - 0.006 * i), d * (1 - 0.008 * i), e, mat, col, r=r or e * 0.48, n=(5, 5, 1), infla=0.0, arruga=arruga, semilla=semilla + i, fondo=i == 0)


def puntadas(o, pts, col="#d8c49a", paso=0.0055, largo=0.0032, z=0.0, r=0.00028):
    """Costura a mano sobre una poligonal cerrada (x, y) a la altura z."""
    p = np.array(list(pts) + [pts[0]], float); L = np.linalg.norm(np.diff(p, axis=0), axis=1); ac = np.concatenate([[0], np.cumsum(L)])
    for k in range(int(ac[-1] / paso)):
        a, b = k * paso, k * paso + largo
        A, B = (np.array([np.interp(t, ac, p[:, i]) for i in (0, 1)]) for t in (a, b)); v = B - A; n = np.linalg.norm(v)
        if n < 1e-6:
            continue
        with o.en(*(A + B) / 2, z, rz=math.degrees(math.atan2(v[1], v[0]))):
            o.lamina(n, r * 3, "textil", col)


def libro(o, w, d, h, portada, col, hojas="#efe6d2", lomo=None, senal=None, dorado=True, ang=150, dentro=None):
    """Libro empastado que se abre: tapa de abajo, lomo, bloque de hojas con canto y tapa de arriba impresa (la bisagra, a la izquierda)."""
    g = 0.0028
    bisel(o, w, d, g, "cuero" if lomo else "textil", col, r=0.0015, b=0.0006)
    losa(o, -w / 2 + 0.003, w / 2 - 0.004, -d / 2 + 0.004, d / 2 - 0.004, g, h - g, "metal" if dorado == "todo" else "papel", M_ORO if dorado == "todo" else hojas, r=0.0006)
    with o.en(0.0005, 0, h - g + 0.0002):
        o.lamina(w - 0.009, d - 0.010, IMP if dentro else "papel", None if dentro else "#f6efdf", ATLAS.uv(dentro) if dentro else None)
    with o.en(-w / 2 + 0.0012, 0, h / 2, ry=0):
        o.rejilla(lambda u, v: (-0.0035 * math.sin(PI * u), (v - 0.5) * d, (u - 0.5) * h), 6, 1, "cuero" if lomo else "textil", lomo or col, voltea=True)
    if senal:
        o.cinta([(-d / 2 - 0.016, 0.0014), (-d / 2 - 0.006, 0.004), (-d / 2 + 0.002, h * 0.5), (-d / 2 + 0.006, h * 0.52)], 0.006, 0.0005, "seda", senal)
    with parte(o, "tapa", (-w / 2, 0, h - g), (0, 1, 0), -ang):
        with o.en(0, 0, h - g + 0.0006):
            bisel(o, w, d, g - 0.0004, "cuero" if lomo else "textil", col, r=0.0015, b=0.0006)
            with o.en(0, 0, g - 0.0002):
                o.lamina(w - 0.002, d - 0.002, IMP, None, ATLAS.uv(portada))
            with o.en(0, 0, -0.0001, ry=180):
                o.lamina(w - 0.006, d - 0.006, "papel", mezcla(col, "#efe6d2", 0.55))


def frasco(o, r, h, col="#dfe9ea", liquido=None, sy=1.0, seg=20, hombro=0.25, cuello=0.4, nivel=0.7, mat="vidrio_color", alto_cuello=0.12):
    """Frasco de vidrio grueso con su contenido: cuerpo, hombro y cuello. Devuelve la altura de la boca."""
    hc = h * (1 - alto_cuello)
    pf = [(0, 0), (r * 0.94, 0), (r, r * 0.08), (r, hc - r * hombro), (r * (1 - hombro * 0.4), hc - r * hombro * 0.25), (r * cuello, hc), (r * cuello, h)]
    o.revolucion(pf, mat, seg, col, sy=sy, suave=60)
    if liquido:
        k = 0.88; z0 = r * 0.16; z1 = z0 + (hc - r * hombro - z0) * nivel
        o.revolucion([(0, z0), (r * k, z0), (r * k, z1), (0, z1)], "liquido", max(10, seg - 6), liquido, sy=sy, suave=40)
    return h


def en_faja(o, r, z0, z1, celda_, a0=-150, a1=-30, seg=10, sy=1.0):
    """Etiqueta curva pegada al frente (−Y) de un frasco."""
    o.revolucion([(r + 0.0004, z0), (r + 0.0004, z1)], IMP, seg, None, arco_=(a0, a1), uv=ATLAS.uv(celda_), sy=sy)


def cojin(o, w, d, h, col="#efe6d6", mat="terciopelo", n=5):
    o.mullido(w, d, h, mat, col, r=h * 0.48, n=(n, n, 1), infla=h * 0.10)


def liston(o, camino, ancho, col, mat="seda", g=0.0005):
    """Cinta plana sobre un camino 3D; el ancho queda horizontal y perpendicular al avance."""
    c = np.asarray(camino, float); t = np.gradient(c, axis=0); lado = np.cross(t, [0, 0, 1.0]); lado /= np.maximum(np.linalg.norm(lado, axis=1, keepdims=True), 1e-9)
    n = len(c); o.rejilla(lambda u, v: tuple(c[min(n - 1, round(v * (n - 1)))] + lado[min(n - 1, round(v * (n - 1)))] * (u - 0.5) * ancho), 1, n - 1, mat, col)


def monio(o, ancho, col, mat="seda", z=0.0):
    """Moño de senal aplanado: dos lazos, dos puntas y el nudo."""
    a = ancho / 2
    for s in (-1, 1):
        o.rejilla(lambda u, v: (s * a * (0.5 - 0.5 * math.cos(2 * PI * u)) * 1.0, (v - 0.5) * ancho * 0.30 * (0.4 + 0.6 * abs(math.sin(PI * u))), z + ancho * 0.045 + ancho * 0.085 * math.sin(2 * PI * u) * (0.5 - 0.5 * math.cos(2 * PI * u))), 14, 2, mat, col)
        o.rejilla(lambda u, v: (s * a * (0.1 + 0.75 * u) + (v - 0.5) * ancho * 0.12, -a * 0.85 * u, z + ancho * 0.03 * (1 - u) + 0.0006), 5, 1, mat, col)
    with o.en(0, 0, z):
        o.mullido(ancho * 0.16, ancho * 0.20, ancho * 0.12, mat, col, r=ancho * 0.05, n=(2, 2, 1))


def caratula(fondo, tinta, marca="ENCANTADA", num="palos", aro=None, sub="AUTOMÁTICO"):
    """Carátula de reloj sin manecillas (las de verdad se mueven)."""
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill=aro or fondo); c = w / 2; d.ellipse([w * 0.03, w * 0.03, w * 0.97, w * 0.97], fill=fondo)
        for i in range(60):
            a = i * PI / 30; r0, r1 = (0.40, 0.455) if i % 5 == 0 and num != "romanos" else (0.435, 0.455)
            d.line([c + math.sin(a) * w * r0, c - math.cos(a) * w * r0, c + math.sin(a) * w * r1, c - math.cos(a) * w * r1], fill=tinta, width=max(2, int(w * (0.020 if i % 5 == 0 else 0.006))))
        if num != "palos":
            R = ["XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI"] if num == "romanos" else [str(i or 12) for i in range(12)]
            f = letra("serif", w * (0.085 if num == "romanos" else 0.105))
            for i, t in enumerate(R):
                a = i * PI / 6; x, y = c + math.sin(a) * w * 0.345, c - math.cos(a) * w * 0.345; d.text((x, y), t, font=f, fill=tinta, anchor="mm")
        volcan(d, c, w * 0.31, w * 0.035, tinta, 2); centra(d, c, w * 0.355, marca, letra("serif_b", w * 0.045), tinta, w * 0.006); centra(d, c, w * 0.64, sub, letra("sans", w * 0.030), tinta, w * 0.006)
    return pinta


def manecillas(o, z, L, col=M_ORO, seg="#a33a2a", ancho=0.0016):
    """Las tres manecillas sobre el eje Z a la altura z, apuntando a las 12 (+Y). La web las pone a la hora del mundo."""
    for n, l, w, dz in (("hora", 0.58, 1.35, 0), ("min", 0.86, 1.0, 0.0004)):
        with parte(o, n, (0, 0, z), (0, 0, 1)):
            with o.en(0, 0, z + dz):
                o.malla([(-ancho * w / 2, -L * 0.12, 0), (ancho * w / 2, -L * 0.12, 0), (ancho * w * 0.5, L * l * 0.7, 0), (0, L * l, 0), (-ancho * w * 0.5, L * l * 0.7, 0)], [(0, 1, 2), (0, 2, 4), (4, 2, 3)], "metal", col)
    with parte(o, "seg", (0, 0, z), (0, 0, 1)):
        with o.en(0, L * 0.30, z + 0.0008):
            o.lamina(ancho * 0.32, L * 1.15, "brillo", seg)
        with o.en(0, 0, z + 0.0006):
            o.cilindro(ancho * 0.9, 0.0008, "metal", 8, col)
