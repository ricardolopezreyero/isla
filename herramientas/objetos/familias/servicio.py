# RLR · Isla La Encantada — Ricardo López Reyero
# Familia SERVICIO: lo que un anfitrión ENTREGA en la mano. Este archivo trae el atlas de impresos de la familia y la CASA DE LA
# ALBERCA: toallas, almohadas, sombreros, sombrillas, batas, protector, lecturas, juegos, flotadores, agua y fruta.
# Lo del restaurante vive en servicio_restaurante.py y servicio_carros.py. Los acomodos (repisas, mostrador, carros) en conjuntos/servicio*.py.
# Paleta: hueso, lino, arena, teca, latón y azul de noche; el turquesa y el coral, sólo de acento.
import math

import numpy as np

from lib import PI, Atlas, circulo, curva, fuente, objeto, rect_redondo, texto_centrado

_RLR = "Ricardo López Reyero"
ATLAS = Atlas("servicio", lado=1024)
IMP = ATLAS.material
NOCHE, HUESO, LINO, ARENA, ORO, MAR, CORAL, OLIVO, BLANCO = "#1b2d33", "#f0e9da", "#d8ccb6", "#c6ae87", "#d9b77a", "#2f7f8a", "#cf6f4e", "#6d7350", "#f6f3ec"
CUERO = "#8a5632"


# ── Impresos ──────────────────────────────────────────────────────────────────
def _hoja(lineas, fondo=HUESO, tinta=NOCHE, marco=0):
    """Celda con renglones centrados: (texto, pixeles, estilo)."""
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill=fondo)
        if marco:
            d.rectangle([marco, marco, w - marco - 1, h - marco - 1], outline=tinta)
        y = h / 2 - sum(p * 1.3 for _, p, _ in lineas) / 2
        for txt, px, est in lineas:
            texto_centrado(d, w / 2, y, txt, fuente(est, px), tinta)
            y += px * 1.3
    return pinta


def _rayas(fondo, tinta, n, grueso):
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill=fondo)
        for k in range(n):
            x = (k + 0.5) * w / n
            d.rectangle([x - grueso * w / n / 2, 0, x + grueso * w / n / 2, h], fill=tinta)
    return pinta


def _portada(titulo, fondo, tinta, dibujo):
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill=fondo)
        dibujo(d, w, h)
        texto_centrado(d, w / 2, h * 0.07, titulo, fuente("serif", int(w * 0.17)), tinta)
        texto_centrado(d, w / 2, h * 0.9, "Isla La Encantada", fuente("cursiva", int(w * 0.075)), tinta)
    return pinta


def _sol(d, w, h):
    d.ellipse([w * 0.28, h * 0.32, w * 0.72, h * 0.32 + w * 0.44], fill="#e9b25c")
    d.rectangle([0, h * 0.6, w, h * 0.86], fill="#2f7f8a")


def _palma(d, w, h):
    for k in range(9):
        a = PI * (0.08 + 0.84 * k / 8)
        d.polygon([(w * 0.5, h * 0.62), (w * (0.5 + 0.42 * math.cos(a)), h * 0.6 - w * 0.5 * math.sin(a)), (w * (0.5 + 0.36 * math.cos(a + 0.16)), h * 0.62 - w * 0.4 * math.sin(a + 0.16))], fill="#56704a")
    d.rectangle([w * 0.485, h * 0.6, w * 0.515, h * 0.85], fill="#8a6a45")


def _concha(d, w, h):
    for k in range(7):
        a = PI * (0.12 + 0.76 * k / 6)
        d.line([w * 0.5, h * 0.72, w * (0.5 + 0.34 * math.cos(a)), h * 0.72 - w * 0.5 * math.sin(a)], fill="#b06a4e", width=max(2, int(w * 0.02)))
    d.arc([w * 0.14, h * 0.72 - w * 0.52, w * 0.86, h * 0.72 + w * 0.3], 198, 342, fill="#b06a4e", width=3)


def _reservas(d, w, h):
    d.rectangle([0, 0, w, h], fill="#f6f0e0")
    d.line([w / 2, 0, w / 2, h], fill="#cdbf9f", width=3)
    f, g = fuente("cursiva", 11), fuente("serif", 15)
    texto_centrado(d, w * 0.25, 8, "Comida", g, NOCHE); texto_centrado(d, w * 0.75, 8, "Cena", g, NOCHE)
    for lado, renglones in ((0, ("1:00  Terraza · dos", "1:30  Junto al agua · cuatro", "2:00  Salón · dos", "2:15  Terraza · seis", "3:00  Barra · uno", "3:30  Mirador · dos")),
                            (1, ("7:30  Terraza · dos", "8:00  Mesa del chef · ocho", "8:15  Salón · cuatro", "8:30  Aniversario · dos", "9:00  Junto al agua · dos", "9:30  Salón · seis"))):
        for k, t in enumerate(renglones):
            y = 36 + k * 24
            d.text((w * 0.5 * lado + 14, y), t, font=f, fill="#33454c"); d.line([w * 0.5 * lado + 10, y + 17, w * 0.5 * (lado + 1) - 10, y + 17], fill="#d9ceb4")


def _tablero(d, w, h):
    d.rectangle([0, 0, w, h], fill="#d9c7a3")
    for k in range(12):
        x = 6 + (k % 6) * (w / 2 - 14) / 6 + (k // 6) * (w / 2 + 4); a = (w / 2 - 14) / 6
        d.polygon([(x, 4), (x + a, 4), (x + a / 2, h * 0.43)], fill=(NOCHE, CORAL)[k % 2]); d.polygon([(x, h - 5), (x + a, h - 5), (x + a / 2, h * 0.57)], fill=(CORAL, NOCHE)[k % 2])
    d.rectangle([w / 2 - 5, 0, w / 2 + 5, h], fill="#6a4630")


def _infantil(d, w, h):
    d.rectangle([0, 0, w, h], fill="#fbf7ec")
    texto_centrado(d, w / 2, 8, "Mi menú de la isla", fuente("serif", 17), MAR)
    d.ellipse([20, 48, 92, 92], outline=NOCHE, width=2); d.polygon([(90, 70), (116, 52), (116, 88)], outline=NOCHE); d.ellipse([34, 62, 40, 68], fill=NOCHE)
    d.polygon([(130, 104), (200, 104), (186, 124), (146, 124)], outline=NOCHE); d.line([165, 104, 165, 46], fill=NOCHE, width=2); d.polygon([(168, 48), (168, 98), (198, 98)], outline=NOCHE, fill="#f2c9a8")
    d.arc([216, 44, 262, 90], 0, 360, fill=ORO, width=3)
    texto_centrado(d, w / 2, h - 34, "Pescadito · Pasta · Paleta de mango", fuente("cursiva", 12), NOCHE)


def _platillos(d, w, h):
    """El interior de la carta: dos páginas, sin precios."""
    q = h / 240
    d.rectangle([0, 0, w, h], fill="#f8f3e6"); d.line([w / 2, 6, w / 2, h - 6], fill="#d5c8aa", width=2)
    for lado, (titulo, renglones) in enumerate((("Del mar", ("Ceviche de corvina", "Tiradito de la isla", "Pulpo al olivo", "Pesca a la brasa")), ("De la tierra", ("Mole con pato", "Chile en nogada", "Rib eye al carbón", "Tarta de limón")))):
        x = w * (0.25 + 0.5 * lado); texto_centrado(d, x, 19 * q, titulo, fuente("serif", round(23 * q)), "#33443c")
        for k, t in enumerate(renglones):
            y = (67 + k * 38) * q
            texto_centrado(d, x, y, t, fuente("cursiva", round(18 * q)), "#3b3a34"); d.line([x - 11 * q, y + 28 * q, x + 11 * q, y + 28 * q], fill=ORO)


ATLAS.celda("casa", 420, 64, _hoja([("Casa de la Alberca", 36, "serif")], "#7a5233", ORO))
ATLAS.celda("agua_hoy", 240, 160, _hoja([("Hoy en el agua", 20, "cursiva"), ("Alberca 28°", 25, "serif"), ("Mar 27°", 25, "serif"), ("Brisa suave", 15, "cursiva")], "#26333a", HUESO, 7))
ATLAS.celda("chef", 300, 64, _hoja([("Mesa del Chef", 34, "serif")], "#5a3a26", ORO))
for k_, (a_, b_) in enumerate((("Sol", "50"), ("Sol", "30"), ("Sol", "niños"), ("Aloe", "y pepino"), ("Bruma", "mineral"), ("Aceite", "de coco"))):
    ATLAS.celda(f"crema{k_}", 84, 104, _hoja([(a_, 22, "serif"), (b_, 19, "cursiva")], HUESO, NOCHE, 4))
ATLAS.celda("revista_sol", 120, 160, _portada("Brisa", "#f3e6cc", NOCHE, _sol))
ATLAS.celda("revista_palma", 120, 160, _portada("Palmar", "#e6e4d2", NOCHE, _palma))
ATLAS.celda("revista_concha", 120, 160, _portada("Nácar", "#ecdccb", "#7a3f2c", _concha))
ATLAS.celda("libro_marea", 104, 156, _hoja([("Marea", 21, "serif"), ("alta", 21, "serif"), ("novela", 12, "cursiva")], MAR, HUESO, 6))
ATLAS.celda("libro_faro", 104, 156, _hoja([("Cartas", 20, "serif"), ("al faro", 20, "serif"), ("cuentos", 12, "cursiva")], "#efe6d2", "#a5452f", 6))
ATLAS.celda("libro_noche", 104, 156, _hoja([("Doce", 21, "serif"), ("noches", 21, "serif"), ("de agosto", 12, "cursiva")], NOCHE, ORO, 6))
ATLAS.celda("rayas_mar", 128, 96, _rayas("#efe8d8", "#54858c", 9, 0.36))
ATLAS.celda("rayas_arena", 128, 96, _rayas("#f3eee2", "#c9ac80", 14, 0.42))
ATLAS.celda("rayas_noche", 128, 96, _rayas("#efe8d8", "#2b4048", 5, 0.16))
ATLAS.celda("reservas", 380, 190, _reservas)
ATLAS.celda("tablero", 260, 190, _tablero)
ATLAS.celda("carta_menu", 130, 184, _hoja([("Carta", 27, "serif"), ("Isla", 14, "cursiva"), ("La Encantada", 14, "cursiva")], "#33443c", ORO, 8))
ATLAS.celda("carta_vinos", 130, 184, _hoja([("Vinos", 27, "serif"), ("de la cava", 14, "cursiva")], "#4a1c22", ORO, 8))
ATLAS.celda("infantil", 280, 170, _infantil)
ATLAS.celda("graduacion", 300, 26, _hoja([("+1.0     +1.5     +2.0     +2.5     +3.0", 15, "serif")], NOCHE, ORO))
ATLAS.celda("fichas", 200, 40, _hoja([("7    12    18    24", 22, "serif")], "#c9a25a", NOCHE))
for k_, t_ in enumerate(("Limón", "Jazmín", "Menta", "Hibisco")):
    ATLAS.celda(f"te{k_}", 96, 72, _hoja([(t_, 20, "serif"), ("té de la isla", 11, "cursiva")], (HUESO, "#dfe2cf", "#cfdccf", "#ecd3c6")[k_], NOCHE, 4))
for k_, t_ in enumerate(("Oliva", "Ajo", "Chile")):
    ATLAS.celda(f"aceite{k_}", 64, 84, _hoja([(t_, 19, "serif"), ("aceite", 11, "cursiva")], HUESO, NOCHE, 3))
ATLAS.celda("tallas", 200, 40, _hoja([("56    58    60", 22, "serif")], "#7a5233", ORO))
ATLAS.celda("baraja", 64, 92, _hoja([("Isla", 18, "cursiva")], MAR, HUESO, 5))
ATLAS.celda("platillos", 360, 196, _platillos)
ATLAS.celda("petacas", 230, 40, _hoja([("Toallas para lavar", 21, "serif")], "#7a5233", ORO))


def cosa(sub):
    def f(id_, nombre, donde, tris=500, medidas=None):
        return objeto("servicio_" + id_, nombre, sub, medidas=medidas, donde=donde, max_tris=tris)
    return f


def _al_frente(o, w, h, celda, x=0.0, y=0.0, z=0.0, incl=0.0, mat=None):
    """Impreso parado que ve a +Y; z = su orilla de abajo; `incl` lo recarga hacia atrás."""
    with o.en(x, y, z, rz=180, rx=90 - incl):
        with o.en(0, h / 2, 0):
            o.lamina(w, h, mat or IMP, uv=ATLAS.uv(celda))


def _rodeo(o, w, h, r, grosor, mat, c=None, z=0.0, seg=4):
    """Aro que sigue un rectángulo redondo (bies de un cojín, cincho de un bulto)."""
    o.tubo([(x, y, z) for x, y in rect_redondo(w, h, r, 3)], grosor, mat, seg, c, cerrado=True)


# ── Toallas ───────────────────────────────────────────────────────────────────
toa = cosa("toallas")


@toa("toalla_rollo", "Toalla de alberca enrollada con cinta de piel", "repisa de la Casa de la Alberca", 260)
def toalla_rollo(o):
    o.rollo(0.062, 0.36, "rizo", BLANCO, vueltas=2.3, seg=8)
    with o.en(0, 0, 0.062, ry=90):
        o.revolucion([(0.0632, -0.011), (0.0645, -0.009), (0.0645, 0.009), (0.0632, 0.011)], "cuero", 14, CUERO)


@toa("toalla_rollo_arena", "Toalla de alberca enrollada, color arena", "repisa de la Casa de la Alberca", 260)
def toalla_rollo_arena(o):
    o.rollo(0.062, 0.36, "rizo", "#cdb893", vueltas=2.3, seg=8)
    with o.en(0, 0, 0.062, ry=90):
        o.revolucion([(0.0632, -0.011), (0.0645, -0.009), (0.0645, 0.009), (0.0632, 0.011)], "textil", 14, BLANCO)


@toa("toalla_grande", "Toalla de alberca extra grande, doblada", "repisa de la Casa de la Alberca", 420, (0.40, 0.30, 0.062))
def toalla_grande(o):
    o.doblada(0.40, 0.30, 4, 0.0142, "rizo", BLANCO, holgura=0.0016)
    for y in (0.105, 0.118):
        with o.en(0, y - 0.03, 0.0622):
            o.caja(0.401, 0.005, 0.0012, "textil", ARENA)


@toa("toalla_mediana", "Toalla de baño ligera con bordado de ola", "repisa de la Casa de la Alberca", 420, (0.32, 0.24, 0.046))
def toalla_mediana(o):
    o.doblada(0.32, 0.24, 3, 0.0142, "rizo", BLANCO, holgura=0.0016)
    o.cinta([(-0.121, 0.0), (-0.1225, 0.024)], 0.03, 0.001, "textil", ORO)
    o.tubo([(-0.05 + 0.0125 * k, 0.03 + 0.007 * math.sin(k * PI / 2), 0.0462) for k in range(9)], 0.0016, "textil", 4, MAR)


@toa("toalla_cara", "Toallitas de cara en rollo, media docena", "charola del mostrador de la alberca", 900)
def toalla_cara(o):
    o.extrusion(rect_redondo(0.30, 0.15, 0.02), 0.012, "madera_obj", "teca", bisel=0.003)
    for i, (x, y, z) in enumerate(((-0.092, 0, 0), (-0.031, 0, 0), (0.031, 0, 0), (0.092, 0, 0), (-0.031, 0, 0.049), (0.031, 0, 0.049))):
        with o.en(x, y, 0.012 + z, rz=90):
            o.rollo(0.028, 0.115, "rizo", BLANCO if i != 4 else "#dfe6e2", vueltas=1.8, seg=7)


@toa("toalla_nino", "Toalla de niño con capucha, doblada", "repisa baja de la Casa de la Alberca", 700)
def toalla_nino(o):
    o.doblada(0.28, 0.22, 3, 0.015, "rizo", "#f3e3cc", holgura=0.0016)
    with o.en(0, -0.01, 0.049):                                    # la capucha doblada encima, con sus dos orejitas
        o.extrusion([(-0.105, -0.07), (0.105, -0.07), (0.0, 0.085)], 0.012, "rizo", CORAL, bisel=0.004)
        for s in (-1, 1):
            with o.en(s * 0.058, 0.035, 0.004, rz=-s * 30):
                o.extrusion(circulo(0.026, 10, 1.25), 0.012, "rizo", "#f3e3cc", bisel=0.004)


@toa("toallas_hielo", "Toallas frías sobre hielo en charola de plata", "mostrador de la Casa de la Alberca", 1880)
def toallas_hielo(o):
    o.revolucion([(0, 0.004), (0.15, 0.004), (0.185, 0.030), (0.205, 0.034), (0.205, 0.037), (0.183, 0.034), (0.147, 0.009), (0, 0.009)], "plata", 28, sy=0.68)
    r = np.random.default_rng(4)
    for i in range(17):                                              # cubos de hielo que asoman en la orilla
        a = i * 2.39996
        q = 0.62 + 0.3 * (i / 24)
        with o.en(0.165 * q * math.cos(a), 0.112 * q * math.sin(a), 0.012 + r.uniform(0, 0.008), rz=r.uniform(0, 90), rx=r.uniform(-18, 18)):
            o.caja(0.026, 0.026, 0.022, "cristal", r=0.004)
    for i in range(5):
        with o.en(-0.096 + i * 0.048, 0, 0.026, rz=90):
            o.rollo(0.0215, 0.125, "rizo", BLANCO, vueltas=1.7, seg=7)
    for i in range(2):
        with o.en(-0.024 + i * 0.048, 0, 0.0625, rz=90):
            o.rollo(0.0215, 0.12, "rizo", BLANCO, vueltas=1.7, seg=7)
    with o.en(0.004, 0.0, 0.106, rz=35):
        for a in (0, 58, -52):
            with o.en(0, 0, 0, rz=a):
                o.barrido([(0, 0, 0.002, 0.001), (0.016, 0.004, 0.0095, 0.0014), (0.034, 0.002, 0.001, 0.001)], "mate", color_="#54793f", suave=180)


@toa("pinza_toallas", "Pinza de latón para las toallas frías", "junto a la charola de toallas frías", 160)
def pinza_toallas(o):
    for s in (-1, 1):
        o.cinta([(-0.095, 0.010 + s * 0.0008), (-0.06, 0.010 + s * 0.006), (0.04, 0.010 + s * 0.0085), (0.09, 0.010 + s * 0.005)], [0.012, 0.012, 0.016, 0.026], 0.0014, "laton")


@toa("cesto_usadas", "Cesto de teca con tapa para la toalla usada", "junto a los camastros y las regaderas", 1420, (0.44, 0.44, 0.76))
def cesto_usadas(o):
    for i in range(28):                                               # duelas de teca paradas, con su sombra entre una y otra
        a = 2 * PI * i / 28
        with o.en(0.20 * math.cos(a), 0.20 * math.sin(a), 0.03, rz=math.degrees(a) + 90):
            o.caja(0.036, 0.014, 0.67, "madera_obj", "#a97645")
    o.cilindro(0.193, 0.69, "textil", 20, "#4a3a2c", tapa=False)
    for z in (0.09, 0.62):
        o.revolucion([(0.2085, z), (0.2105, z + 0.004), (0.2105, z + 0.018), (0.2085, z + 0.022)], "laton", 24)
    o.revolucion([(0.12, 0.725), (0.215, 0.725), (0.22, 0.73), (0.22, 0.742), (0.212, 0.748), (0.13, 0.748), (0.115, 0.735), (0.11, 0.70)], "madera_obj", 28, "#a97645")
    o.revolucion([(0.2125, 0.0), (0.2125, 0.028), (0.18, 0.03)], "madera_obj", 24, "#6f4a2c")
    with o.en(0, 0.02, 0.735, rx=6):                                 # una punta de toalla que asoma por la boca
        o.mullido(0.15, 0.12, 0.05, "rizo", BLANCO, r=0.02, n=(2, 2, 1), infla=0.008, arruga=0.004)
    with o.en(0, 0.2125, 0.40):
        o.caja(0.115, 0.004, 0.024, "laton", r=0.001)
        _al_frente(o, 0.108, 0.0188, "petacas", 0, 0.0026, 0.0026)


# ── Almohadas ─────────────────────────────────────────────────────────────────
alm = cosa("almohadas")


def _almohada(o, w, d, h, c, bies, mat="textil"):
    o.cojin(w, d, h, mat, c, n=7)
    pts = []
    for s in range(20):
        a = 2 * PI * s / 20
        cx, cy = math.cos(a), math.sin(a)
        m = max(abs(cx), abs(cy))
        x, y = cx / m, cy / m
        k = 1 - 0.05 * (1 - abs(x * y))
        pts.append((x * w / 2 * k, y * d / 2 * k, h / 2))
    o.tubo(pts, 0.0035, "textil", 4, bies, cerrado=True)


@alm("almohada_lino", "Almohadita de hamaca, lino crudo con bies arena", "repisa de almohadas de la Casa de la Alberca", 480, (0.42, 0.28, 0.13))
def almohada_lino(o):
    _almohada(o, 0.42, 0.28, 0.13, "#ece3d0", ARENA)


@alm("almohada_mar", "Almohadita de hamaca, azul mar lavado", "repisa de almohadas de la Casa de la Alberca", 480, (0.42, 0.28, 0.13))
def almohada_mar(o):
    _almohada(o, 0.42, 0.28, 0.13, "#7fa3a6", "#ece3d0")


@alm("almohada_coral", "Almohadita de hamaca, terracota suave", "repisa de almohadas de la Casa de la Alberca", 480, (0.42, 0.28, 0.13))
def almohada_coral(o):
    _almohada(o, 0.42, 0.28, 0.13, "#cd8a6c", "#ece3d0")


@alm("almohada_rayas", "Almohada cuadrada de rayas finas", "camas balinesas y camastros", 520, (0.40, 0.40, 0.14))
def almohada_rayas(o):
    n, u = 7, ATLAS.uv("rayas_arena")
    for s in (1, -1):
        def f(a, b, s=s):
            x, y = 2 * a - 1, 2 * b - 1
            i = (1 - x ** 4) ** 0.5 * (1 - y ** 4) ** 0.5
            k = 1 - 0.06 * (1 - abs(x * y))
            return (x * 0.2 * k, y * 0.2 * k, 0.07 + s * 0.07 * i)
        o.rejilla(f, n, n, IMP, voltea=s < 0, uv=u)
    for s in (-1, 1):                                                 # flecos cortos en dos orillas
        for k in range(9):
            with o.en(s * 0.196, -0.16 + k * 0.04, 0.07, rz=90 if s < 0 else -90):
                o.barrido([(0, 0, 0.006, 0.002), (0.022, -0.004, 0.009, 0.002)], "textil", color_="#e8dcc2")


@alm("almohada_rulo", "Rulo para la nuca con correa de piel", "cabecera de los camastros", 480, (0.44, 0.15, 0.15))
def almohada_rulo(o):
    with o.en(0, 0, 0.0735, ry=90):
        o.revolucion([(0, -0.215), (0.05, -0.214), (0.068, -0.205), (0.0735, -0.18), (0.0735, 0.18), (0.068, 0.205), (0.05, 0.214), (0, 0.215)], "textil", 18, "#ece3d0", suave=70)
        for s in (-1, 1):
            o.revolucion([(0.0738, s * 0.13 - 0.009), (0.0755, s * 0.13 - 0.007), (0.0755, s * 0.13 + 0.007), (0.0738, s * 0.13 + 0.009)], "cuero", 18, CUERO)
            o.revolucion([(0.012, s * 0.2165), (0, s * 0.2175)][::s], "cuero", 8, CUERO)


@alm("almohada_cuello", "Almohadilla de cuello en media luna", "repisa de almohadas de la Casa de la Alberca", 420)
def almohada_cuello(o):
    pts = [(0.095 * math.cos(math.radians(a)), 0.105 * math.sin(math.radians(a)), 0.05) for a in range(-62, 243, 19)]
    n = len(pts)
    o.tubo(pts, [0.046 * (0.72 + 0.34 * math.sin(PI * k / (n - 1))) for k in range(n)], "rizo", 10, "#dfe3dc", suave=180)


@alm("almohada_palma", "Cabezal tejido de palma", "repisa de almohadas de la Casa de la Alberca", 460, (0.36, 0.20, 0.10))
def almohada_palma(o):
    o.cojin(0.36, 0.20, 0.10, "mimbre", "#dcc394", n=7)
    for s in (-1, 1):
        _cx = s * 0.155
        o.tubo([(_cx, -0.078, 0.052), (_cx * 0.985, -0.04, 0.081), (_cx * 0.98, 0, 0.090), (_cx * 0.985, 0.04, 0.081), (_cx, 0.078, 0.052)], 0.003, "cuero", 4, CUERO)


# ── Sombreros ─────────────────────────────────────────────────────────────────
som = cosa("sombreros")


def _sombrero(o, ala, copa, alto, c, banda, caida=0.012, hundido=0.010, ovalo=1.14, seg=28, mat="mimbre", ondula=0.0, ancho_banda=0.026):
    """Ala con grosor y caída, copa con pellizco arriba y su cinta. El frente ve a +Y."""
    pf = [(copa * 0.97, 0.001), (ala * 0.7, -caida * 0.25), (ala, -caida), (ala + 0.002, -caida + 0.0022), (ala * 0.7, -caida * 0.25 + 0.0045), (copa * 1.05, 0.006), (copa * 1.0, 0.012),
          (copa * 0.985, alto * 0.5), (copa * 0.93, alto * 0.86), (copa * 0.80, alto), (copa * 0.45, alto - hundido * 0.6), (0, alto - hundido)]

    def f(u, v):
        t = v * (len(pf) - 1); i = min(int(t), len(pf) - 2); q = t - i
        r, z = pf[i][0] * (1 - q) + pf[i + 1][0] * q, pf[i][1] * (1 - q) + pf[i + 1][1] * q
        a = 2 * PI * u
        w = max(0.0, (r - copa * 1.1) / max(1e-6, ala - copa))
        z += ondula * w * math.sin(a * 3 + 0.7) - (0.010 * w * math.cos(a) ** 2 if ondula else 0)
        if z > alto * 0.8:                                                   # el pellizco: dos hundidos al frente y la canal del centro
            z -= hundido * 0.9 * math.exp(-(r * math.cos(a) / (copa * 0.24)) ** 2) * (r / copa < 0.9)
        return (r * math.cos(a), ovalo * r * math.sin(a), z + caida)
    o.rejilla(f, seg, len(pf) - 1, mat, c, suave=62, cierra_u=True)
    if banda:
        b0, b1 = copa * 1.012, copa * 0.998
        o.revolucion([(b0, caida + 0.010), (b1, caida + 0.010 + ancho_banda)], "textil", seg, banda, sy=ovalo)
        with o.en(copa * 1.006, 0.0, caida + 0.010 + ancho_banda / 2, rz=90, rx=90):
            o.extrusion([(-0.017, -0.009), (0.0, -0.004), (0.017, -0.009), (0.017, 0.009), (0.0, 0.004), (-0.017, 0.009)], 0.003, "textil", banda)


@som("sombrero_isleno", "Sombrero de palma fina, ala media", "percheros de la Casa de la Alberca", 800)
def sombrero_isleno(o):
    _sombrero(o, 0.150, 0.083, 0.112, "#ecdfc0", NOCHE)


@som("sombrero_dorado", "Sombrero de palma tostada con cinta de lino", "percheros de la Casa de la Alberca", 800)
def sombrero_dorado(o):
    _sombrero(o, 0.158, 0.084, 0.116, "#cfa968", HUESO, caida=0.016)


@som("sombrero_pamela", "Pamela de ala ancha, palma natural", "percheros de la Casa de la Alberca", 950)
def sombrero_pamela(o):
    with o.en(0, 0, 0.022):                                                       # el ala cae por debajo de la copa
        _sombrero(o, 0.235, 0.082, 0.098, "#e6d3a6", "#7a4a33", caida=0.030, hundido=0.003, ondula=0.014, seg=32)


@som("sombrero_pamela_noche", "Pamela azul de noche con ala caída", "percheros de la Casa de la Alberca", 950)
def sombrero_pamela_noche(o):
    _sombrero(o, 0.215, 0.082, 0.096, "#31444c", ORO, caida=0.042, hundido=0.003, ondula=0.009, seg=32, ancho_banda=0.012)


@som("sombrero_nino", "Sombrerito de niño con barbiquejo", "repisa baja de la Casa de la Alberca", 900)
def sombrero_nino(o):
    _sombrero(o, 0.118, 0.070, 0.082, "#ead9b0", CORAL, caida=0.010, ovalo=1.1, seg=24)
    o.tubo(curva([(-0.069, 0, 0.010), (-0.06, 0.02, 0.003), (0, 0.13, 0.004), (0.06, 0.02, 0.003), (0.069, 0, 0.010)], 3), 0.0016, "cuero", 4, CUERO)


@som("visera_palma", "Visera de palma con forro de algodón", "repisa de sombreros", 420)
def visera_palma(o):
    o.rejilla(lambda u, v: ((0.088 + 0.088 * v * math.sin(PI * u) ** 0.7) * math.cos(PI * u), (0.1 + 0.085 * v * math.sin(PI * u) ** 0.7) * math.sin(PI * u), 0.018 - 0.014 * v), 20, 3, "mimbre", "#dcc394")
    o.revolucion([(0.088, 0.012), (0.090, 0.014), (0.087, 0.050), (0.084, 0.050), (0.085, 0.014)], "textil", 24, "#ece3d0", sy=1.13)


@som("gorro_lino", "Gorro de lino lavado, de ala corta", "repisa de sombreros", 640)
def gorro_lino(o):
    o.revolucion([(0.088, 0.018), (0.135, 0.0), (0.137, 0.002), (0.092, 0.022), (0.088, 0.06), (0.080, 0.092), (0.066, 0.098), (0, 0.099)], "textil", 24, "#cbbf9f", sy=1.12, suave=48)
    for r, z in ((0.104, 0.0165), (0.120, 0.0098)):
        o.tubo([(r * math.cos(a), 1.12 * r * math.sin(a), z) for a in np.linspace(0, 2 * PI, 24, endpoint=False)], 0.0009, "textil", 3, "#a99b78", cerrado=True)


@som("horma", "Horma de teca para exhibir sombreros", "percheros de la Casa de la Alberca", 340)
def horma(o):
    o.revolucion([(0.0, 0.0), (0.055, 0.0), (0.057, 0.004), (0.055, 0.010), (0.012, 0.016), (0.009, 0.05), (0.009, 0.10), (0.03, 0.115), (0.074, 0.12), (0.079, 0.135), (0.079, 0.175), (0.070, 0.205), (0.04, 0.215), (0, 0.216)], "madera_obj", 13, "teca", sy=1.0)


# ── Sombra ────────────────────────────────────────────────────────────────────
smb = cosa("sombrillas")


def _varilla(o, alto, puno="recto"):
    o.tubo([(0, 0, 0), (0, 0, alto)], 0.0072, "madera_obj", 6, "#a97645")
    o.revolucion([(0.0, -0.028), (0.0045, -0.026), (0.0075, 0.0), (0.0085, 0.012), (0.0072, 0.014)], "laton", 8)
    if puno == "curvo":
        o.tubo([(0, 0.052 - 0.052 * math.cos(math.radians(a)), alto + 0.052 * math.sin(math.radians(a))) for a in range(0, 200, 22)], 0.0098, "madera_obj", 7, "#6f4a2c")
        o.revolucion([(0.0085, alto - 0.022), (0.0105, alto - 0.018), (0.0105, alto + 0.002), (0.0085, alto + 0.004)], "laton", 8)
    else:
        o.revolucion([(0.0085, alto - 0.004), (0.0125, alto), (0.0135, alto + 0.05), (0.0115, alto + 0.10), (0.0128, alto + 0.118), (0.0, alto + 0.122)], "madera_obj", 9, "#6f4a2c")


def _cerrada(o, z0, z1, r, c, cinta, n=8):
    """Tela recogida alrededor de la varilla, con sus gajos y su cinta."""
    def f(u, v):
        a = 2 * PI * u
        k = r * (0.30 + 0.70 * math.sin(PI * min(1.0, 0.16 + v * 0.74)) ** 0.8) * (0.80 + 0.20 * math.cos(a * n + v * 1.4))
        return (k * math.cos(a), k * math.sin(a), z0 + (z1 - z0) * v)
    o.rejilla(f, n * 3, 6, "textil", c, cierra_u=True, suave=70)
    zc = z0 + (z1 - z0) * 0.62
    o.revolucion([(r * 0.93, zc - 0.009), (r * 0.955, zc), (r * 0.93, zc + 0.009)], "cuero", 14, cinta)


@smb("sombrilla_mano", "Sombrilla de mano de lino hueso, cerrada", "paragüero de la Casa de la Alberca", 760)
def sombrilla_mano(o):
    with o.en(0, 0, 0.028):
        _varilla(o, 0.74, "curvo"); _cerrada(o, 0.03, 0.60, 0.034, HUESO, CUERO)


@smb("sombrilla_mano_mar", "Sombrilla de mano azul mar, cerrada", "paragüero de la Casa de la Alberca", 760)
def sombrilla_mano_mar(o):
    with o.en(0, 0, 0.028):
        _varilla(o, 0.74, "curvo"); _cerrada(o, 0.03, 0.60, 0.034, "#5b878b", CUERO)


@smb("sombrilla_sol", "Sombrilla de sol para caminar entre dos", "paragüero de la Casa de la Alberca", 760)
def sombrilla_sol(o):
    with o.en(0, 0, 0.028):
        _varilla(o, 0.90); _cerrada(o, 0.03, 0.74, 0.046, "#d9c9a8", NOCHE)


@smb("sombrilla_abierta", "Sombrilla de mano abierta, de lino y varillas de bambú", "en la mano del huésped; mostrador de la Casa de la Alberca", 900)
def sombrilla_abierta(o):
    n, R, H = 10, 0.46, 0.70
    def f(u, v):
        a = 2 * PI * u; g = abs(math.cos(a * n / 2)) ** 0.8
        r = R * v * (0.955 + 0.045 * g)
        return (r * math.cos(a), r * math.sin(a), H + 0.14 * (1 - v ** 1.7) - 0.010 * v * (1 - g))
    o.rejilla(f, n * 2, 4, "textil", lambda P: np.where((np.hypot(P[:, 0], P[:, 1]) > R * 0.86)[:, None], np.array([[0.78, 0.68, 0.52]]), np.array([[0.945, 0.92, 0.86]])), voltea=False)
    for k in range(n):
        a = 2 * PI * k / n
        o.tubo([(R * v * math.cos(a), R * v * math.sin(a), H - 0.006 + 0.14 * (1 - v ** 1.7)) for v in (0.03, 0.4, 0.72, 1.0)], 0.0028, "madera_obj", 3, "#c79a5c", tapas=False)
        o.tubo([(0.010 * math.cos(a), 0.010 * math.sin(a), H - 0.10), (R * 0.5 * math.cos(a), R * 0.5 * math.sin(a), H - 0.008 + 0.14 * (1 - 0.5 ** 1.7))], 0.0022, "madera_obj", 3, "#c79a5c", tapas=False)
    o.tubo([(0, 0, 0.0), (0, 0, H + 0.165)], 0.0075, "madera_obj", 7, "#a97645")
    with o.en(0, 0, H - 0.115):
        o.cilindro(0.0135, 0.026, "laton", 10, bisel=0.002, fondo=True)
    o.revolucion([(0.0, -0.002), (0.0125, 0.0), (0.0135, 0.05), (0.0115, 0.11), (0.0085, 0.118)], "madera_obj", 9, "#6f4a2c")


@smb("paraguero", "Paragüero de teca y latón", "a un costado de la Casa de la Alberca", 900, (0.46, 0.26, 0.56))
def paraguero(o):
    o.extrusion(rect_redondo(0.46, 0.26, 0.03), 0.05, "madera_obj", "#6f4a2c", bisel=0.005)
    with o.en(0, 0, 0.05):
        o.extrusion(rect_redondo(0.40, 0.20, 0.02), 0.006, "laton", bisel=0.002)
    for x in (-0.205, 0.205):
        for y in (-0.105, 0.105):
            with o.en(x, y, 0.05):
                o.caja(0.022, 0.022, 0.485, "madera_obj", "#a97645", r=0.003)
    for z in (0.30, 0.54):
        for y in (-0.105, 0.105):
            with o.en(0, y, z):
                o.caja(0.432, 0.012, 0.018, "laton", r=0.002)
        for x in (-0.205, -0.068, 0.068, 0.205):
            with o.en(x, 0, z):
                o.caja(0.012, 0.21, 0.018, "laton", r=0.002)


# ── Para ponerse ──────────────────────────────────────────────────────────────
pon = cosa("batas, pareos y sandalias")


def _gancho(o):
    o.tubo([(0, 0.012, 0.0)] + [(0, 0.026 * math.sin(math.radians(a)) * 0 + 0.0, 0) for a in ()] + [(0, -0.012, -0.005), (0, -0.017, -0.02), (0, 0, -0.045), (0, 0, -0.06)], 0.0022, "laton", 5)


@pon("bata_lino", "Bata ligera de lino para la alberca", "perchero de la Casa de la Alberca (cuelga de su origen)", 1060)
def bata_lino(o):
    _gancho(o)
    o.tubo(curva([(-0.205, 0, -0.125), (-0.10, 0, -0.082), (0, 0, -0.06), (0.10, 0, -0.082), (0.205, 0, -0.125)], 3), 0.009, "madera_obj", 6, "teca")

    def cuerpo(lado):
        def f(u, v):
            x = (2 * u - 1)
            w = 0.205 + 0.055 * v ** 1.2
            hombro = -0.062 - 0.062 * abs(x) ** 1.5
            z = hombro * (1 - v) - 1.06 * v
            y = lado * (0.028 + 0.028 * v * (0.55 + 0.45 * math.cos(x * 9 + lado)) + 0.012 * math.sin(PI * v)) * (1 - abs(x) ** 3.5)
            return (x * w, y, z)
        return f
    o.rejilla(cuerpo(1), 14, 7, "textil", "#efe7d6", voltea=True); o.rejilla(cuerpo(-1), 14, 7, "textil", "#e8dfcc")
    for s in (-1, 1):                                                 # mangas, solapas y la bolsa
        o.rejilla(lambda u, v, s=s: (s * (0.19 + 0.055 * v + 0.045 * math.cos(2 * PI * u) * (1 - 0.1 * v)), 0.036 * math.sin(2 * PI * u), -0.115 - 0.45 * v + 0.02 * math.cos(2 * PI * u) * (1 - v)), 10, 4, "textil", "#ebe2cf", cierra_u=True, voltea=s > 0)
        o.cinta([(0.052, -0.066), (0.062, -0.30), (0.070, -0.62)], [0.030, 0.034, 0.030], 0.003, "textil", ARENA) if s > 0 else None
        with o.en(s * 0.125, 0.052, -0.74, rx=90, rz=180):
            o.extrusion(rect_redondo(0.12, 0.13, 0.012), 0.004, "textil", "#e3d8c0")
    o.revolucion([(0.236, -0.545), (0.240, -0.53), (0.236, -0.512)], "textil", 20, ARENA, sy=0.27)
    for s in (-1, 1):
        o.tubo([(s * 0.008, 0.066, -0.528), (s * 0.024, 0.074, -0.62), (s * 0.03, 0.078, -0.76)], 0.006, "textil", 5, ARENA)


@pon("pareo_colgado", "Pareo de gasa en degradado de mar", "perchero de la Casa de la Alberca (cuelga de su origen)", 600)
def pareo_colgado(o):
    _gancho(o)
    o.tubo([(-0.15, 0, -0.066), (0.15, 0, -0.066)], 0.007, "madera_obj", 6, "teca"); o.tubo([(0, 0, -0.045), (0, 0, -0.066)], 0.002, "laton", 4)
    A, B = np.array([0.93, 0.90, 0.82]), np.array([0.26, 0.50, 0.53])
    with o.en(0, 0, -0.06):
        o.colgada(0.27, 0.98, "textil", lambda P: A + (B - A) * np.clip(-(P[:, 2] + 0.12) / 0.86, 0, 1)[:, None] ** 1.4, pliegues=4, fondo=0.026, sep=0.018, atras=0.86, nv=6)


@pon("pareos_doblados", "Tres pareos doblados con anilla de coco", "repisa de la Casa de la Alberca", 780)
def pareos_doblados(o):
    for i, c in enumerate(("#d99b7e", "#7fa3a6", "#e8d9b8")):
        with o.en(0, 0, i * 0.030, rz=(-2, 1.5, 0)[i]):
            o.mullido(0.26, 0.19, 0.029, "textil", c, r=0.011, n=(3, 2, 1), infla=0.003, arruga=0.0014, semilla=i)
    with o.en(0.02, 0.0, 0.091, rx=8):
        o.tubo([(0.030 * math.cos(a), 0.030 * math.sin(a), 0.005) for a in np.linspace(0, 2 * PI, 14, endpoint=False)], 0.005, "madera_obj", 6, "#4a3020", cerrado=True)


def _suela(o, l, c, tira, x, talla=1.0):
    pts = [(0.036, 0.13), (0.045, 0.09), (0.043, 0.03), (0.033, -0.03), (0.034, -0.09), (0.026, -0.125), (0.0, -0.134), (-0.026, -0.125), (-0.034, -0.09), (-0.036, -0.03), (-0.040, 0.03), (-0.036, 0.09), (-0.016, 0.132), (0.012, 0.142)]
    with o.en(x, 0, 0, s=talla):
        o.extrusion([(l * a, b) for a, b in (pts if l > 0 else pts[::-1])][::-1], 0.014, "mate", "#b58a5a", bisel=0.003)
        with o.en(0, 0, 0.014):
            o.extrusion([(l * a * 0.93, b * 0.96) for a, b in (pts if l > 0 else pts[::-1])][::-1], 0.003, "textil", c)
        for s in (-1, 1):
            o.tubo(curva([(l * 0.004, 0.088, 0.016), (s * 0.020, 0.062, 0.040), (s * 0.038, 0.012, 0.018)], 3), 0.0055, "cuero", 5, tira, aplasta=0.45)


@pon("sandalias_par", "Sandalias de yute y piel, un par", "mostrador de la Casa de la Alberca", 700)
def sandalias_par(o):
    _suela(o, 1, "#e3d6bd", CUERO, 0.052); _suela(o, -1, "#e3d6bd", CUERO, -0.052)


@pon("sandalias_cesta", "Cesta de sandalias por talla, atadas con listón", "repisa baja de la Casa de la Alberca", 1900)
def sandalias_cesta(o):
    o.revolucion([(0, 0.002), (0.13, 0.0), (0.155, 0.02), (0.165, 0.10), (0.170, 0.105), (0.164, 0.108), (0.150, 0.022), (0, 0.012)], "mimbre", 24, "#c9a368", sy=0.78, suave=55)
    for i, (x, c, t) in enumerate(((-0.092, "#e3d6bd", CUERO), (-0.032, "#9fb6b2", NOCHE), (0.030, "#e3d6bd", CUERO), (0.092, "#d9b08f", "#5a3820"))):
        with o.en(x, 0.0, 0.155, ry=-90 + (i - 1.5) * 5, rx=0, rz=0):
            with o.en(0, 0, -0.018):
                _suela(o, 1, c, t, 0.0, 0.92)
    with o.en(0, 0.131, 0.055, rx=-8):
        with o.en(0, 0, 0):
            o.caja(0.10, 0.004, 0.024, "laton", r=0.001)
        _al_frente(o, 0.094, 0.0188, "tallas", 0, 0.0026, 0.0026)


# ── Piel y ojos ───────────────────────────────────────────────────────────────
pie = cosa("sol y piel")


def _frasco(o, x, celda, c, alto=0.15, r=0.034, vidrio=False):
    with o.en(x, 0, 0):
        o.revolucion([(0, 0), (r - 0.004, 0), (r, 0.004), (r, alto - 0.012), (r - 0.010, alto), (0.012, alto + 0.004), (0.012, alto + 0.010)], "vidrio_color" if vidrio else "loza", 20, c, suave=55)
        with o.en(0, 0, alto + 0.006):
            o.cilindro(0.0135, 0.016, "laton", 14, bisel=0.002); o.tubo([(0, 0, 0.012), (0, 0, 0.040), (0, 0.010, 0.044), (0, 0.040, 0.040)], [0.004, 0.004, 0.0045, 0.0032], "laton", 7)
            with o.en(0, 0, 0.040):
                o.cilindro(0.010, 0.006, "laton", 12, bisel=0.002, fondo=True)
        o.revolucion([(r + 0.0006, alto * 0.24), (r + 0.0006, alto * 0.24 + 0.066)], IMP, 10, arco_=(48, 132), uv=(lambda u: (u[2], u[1], u[0], u[3]))(ATLAS.uv(celda)))


@pie("protector_trio", "Protector solar en tres frascos de cerámica, con su charola", "mostrador de la Casa de la Alberca", 1500)
def protector_trio(o):
    o.extrusion(rect_redondo(0.30, 0.115, 0.014), 0.012, "madera_obj", "#6f4a2c", bisel=0.003)
    with o.en(0, 0, 0.012):
        _frasco(o, -0.092, "crema0", HUESO); _frasco(o, 0.0, "crema1", "#e4d6bc"); _frasco(o, 0.092, "crema2", "#cfe0da")


@pie("despues_del_sol", "Aloe y pepino para después del sol, en vidrio verde", "mostrador de la Casa de la Alberca", 700)
def despues_del_sol(o):
    _frasco(o, 0, "crema3", "#8fb08c", 0.165, 0.036, vidrio=True)
    o.revolucion([(0, 0.004), (0.0325, 0.004), (0.0325, 0.125), (0, 0.125)], "liquido", 14, "#a9c79a")


@pie("aceite_coco", "Aceite de coco en botella con corcho", "mostrador de la Casa de la Alberca", 480)
def aceite_coco(o):
    o.revolucion([(0, 0), (0.029, 0), (0.032, 0.004), (0.032, 0.085), (0.024, 0.108), (0.012, 0.120), (0.012, 0.142), (0.0145, 0.144), (0.0145, 0.150), (0.010, 0.151)], "vidrio_color", 18, "#ead9a6", suave=55)
    o.revolucion([(0, 0.004), (0.0285, 0.004), (0.0285, 0.076), (0, 0.076)], "liquido", 14, "#e2c878")
    o.revolucion([(0.0095, 0.138), (0.0095, 0.150), (0.0125, 0.152), (0.0125, 0.166), (0, 0.167)], "mate", 10, "corcho")
    o.revolucion([(0.0326, 0.018), (0.0326, 0.078)], IMP, 10, arco_=(48, 132), uv=(lambda u: (u[2], u[1], u[0], u[3]))(ATLAS.uv("crema5")))


@pie("bruma_mineral", "Bruma de agua mineral en atomizador", "mostrador y mesitas de la alberca", 520)
def bruma_mineral(o):
    o.revolucion([(0, 0), (0.020, 0), (0.022, 0.003), (0.022, 0.105), (0.017, 0.118), (0.013, 0.120)], "satinado", 18, "#eef0ea", suave=50)
    o.revolucion([(0.0145, 0.119), (0.0145, 0.140), (0.0128, 0.143), (0, 0.143)], "laton", 14)
    with o.en(0, 0.0138, 0.133, rx=-90):
        o.cilindro(0.0026, 0.0024, "negro", 8)
    o.revolucion([(0.0226, 0.020), (0.0226, 0.084)], IMP, 10, arco_=(25, 155), uv=(lambda u: (u[2], u[1], u[0], u[3]))(ATLAS.uv("crema4")))


def _lentes(o, c, mica, forma=0):
    for s in (-1, 1):
        p = [(s * 0.034 + 0.0245 * math.copysign(abs(math.cos(a)) ** (0.75 if forma else 1), math.cos(a)), 0.0, 0.022 + (0.019 if forma else 0.0225) * math.copysign(abs(math.sin(a)) ** (0.75 if forma else 1), math.sin(a))) for a in np.linspace(0, 2 * PI, 16, endpoint=False)]
        o.tubo(p, 0.0021, "brillo", 5, c, cerrado=True)
        with o.en(s * 0.034, 0.0, 0.022, rx=90, rz=180):
            o.extrusion([(q[0] - s * 0.034, q[2] - 0.022) for q in p][::1], 0.0008, "vidrio_oscuro")
        o.tubo([(s * 0.058, 0, 0.031), (s * 0.066, -0.006, 0.031), (s * 0.066, -0.09, 0.030), (s * 0.063, -0.125, 0.014)], [0.0024, 0.0024, 0.0019, 0.0024], "brillo", 4, c)
    o.tubo([(-0.011, 0, 0.028), (0, 0.001, 0.031), (0.011, 0, 0.028)], 0.0018, "laton", 5)


@pie("lentes_charola", "Tres pares de lentes de sol en charola de piel", "mostrador de la Casa de la Alberca", 1700)
def lentes_charola(o):
    o.extrusion(rect_redondo(0.42, 0.18, 0.016), 0.008, "madera_obj", "#6f4a2c", bisel=0.002)
    with o.en(0, 0, 0.008):
        o.extrusion(rect_redondo(0.40, 0.16, 0.012), 0.003, "cuero", "#c9a27a")
    for i, (c, f) in enumerate(((NOCHE, 1), ("#7a4a26", 0), ("#d8c8a8", 1))):
        with o.en(-0.138 + i * 0.138, 0.052, 0.012):
            _lentes(o, c, None, f)


@pie("limpialentes", "Paños de seda y rocío para limpiar lentes", "mostrador de la Casa de la Alberca", 520)
def limpialentes(o):
    o.extrusion(rect_redondo(0.12, 0.09, 0.01), 0.018, "madera_obj", "teca", bisel=0.003)
    for i, c in enumerate(("#9fb6b2", "#e8dcc2", "#cd8a6c")):
        with o.en(-0.022, -0.006 + i * 0.002, 0.018 + i * 0.004, rz=i * 4 - 4):
            o.mullido(0.06, 0.06, 0.004, "textil", c, r=0.0018, n=(1, 1, 1))
    with o.en(0.036, 0, 0.018):
        o.cilindro(0.010, 0.052, "vidrio_color", 12, "#cfe3e6", bisel=0.002); o.revolucion([(0.0085, 0.052), (0.0085, 0.068), (0, 0.069)], "laton", 10)


# ── Leer, oír, jugar ──────────────────────────────────────────────────────────
ocio = cosa("lecturas y juegos")


def _tapa(o, w, h, g, celda, lomo):
    o.caja(w - 0.006, h - 0.006, g, "papel", "#f1ead8")
    with o.en(-w / 2 + 0.0015, 0, 0):
        o.caja(0.003, h, g + 0.002, "papel", lomo)
    with o.en(0, 0, g):
        o.caja(w, h, 0.002, "papel", lomo)
        with o.en(0, 0, 0.0022):
            o.lamina(w, h, IMP, uv=ATLAS.uv(celda))


@ocio("novelas", "Tres novelas de la isla", "repisa de lecturas de la Casa de la Alberca", 200)
def novelas(o):
    for i, (c, l) in enumerate((("libro_noche", NOCHE), ("libro_faro", "#efe6d2"), ("libro_marea", MAR))):
        with o.en(0.004 * i, 0.003 * (i % 2), i * 0.0295, rz=(3, -5, 9)[i]):
            _tapa(o, 0.13, 0.195, 0.026, c, l)


@ocio("novela_parada", "Novela «Marea alta», de canto", "repisa de lecturas", 120)
def novela_parada(o):
    with o.en(0, 0, 0.0, rx=78):
        with o.en(0, 0.098, 0, rz=0):
            with o.en(0, 0, 0, ry=180):
                _tapa(o, 0.13, 0.195, 0.024, "libro_marea", MAR)


@ocio("revistero", "Revistero de teca con tres revistas inventadas", "a un costado del mostrador de la alberca", 420, (0.36, 0.30, 0.40))
def revistero(o):
    for s in (-1, 1):
        with o.en(s * 0.172, 0, 0):
            o.extrusion([(-0.006, -0.14), (0.006, -0.14), (0.006, 0.14), (-0.006, 0.14)], 0.34, "madera_obj", "#a97645")
        o.tubo([(s * 0.172, -0.10, 0.34), (s * 0.172, -0.06, 0.385), (s * 0.172, 0.06, 0.385), (s * 0.172, 0.10, 0.34)], 0.008, "laton", 7)
    for y in (-0.12, 0.0, 0.12):
        with o.en(0, y, 0.05):
            o.caja(0.336, 0.012, 0.06, "madera_obj", "#a97645")
    with o.en(0, 0, 0.03):
        o.caja(0.336, 0.27, 0.012, "madera_obj", "#6f4a2c")
    for i, c in enumerate(("revista_sol", "revista_palma", "revista_concha")):
        y = 0.085 - i * 0.085
        with o.en((-0.03, 0.035, -0.01)[i], y, 0.044 + i * 0.012, rx=-0):
            with o.en(0, -0.003, 0):
                o.caja(0.225, 0.005, 0.30, "papel", "#efe8d6")
            _al_frente(o, 0.225, 0.30, c, 0, 0.0002, 0)


@ocio("revistas", "Revistas de la isla en abanico", "repisas y mesas de la alberca", 160)
def revistas(o):
    for i, c in enumerate(("revista_concha", "revista_palma", "revista_sol")):
        with o.en((i - 1) * 0.045, 0, i * 0.0062, rz=(1 - i) * 13):
            o.caja(0.21, 0.28, 0.006, "papel", "#efe8d6")
            with o.en(0, 0, 0.0063):
                o.lamina(0.21, 0.28, IMP, uv=ATLAS.uv(c))


@ocio("fundas_telefono", "Fundas a prueba de agua para el teléfono", "mostrador de la Casa de la Alberca", 820)
def fundas_telefono(o):
    o.extrusion(rect_redondo(0.24, 0.13, 0.012), 0.05, "madera_obj", "#a97645", bisel=0.003)
    for i, c in enumerate(("#e8dcc2", MAR, "#e8dcc2", CORAL, NOCHE)):
        with o.en(-0.085 + i * 0.042, 0, 0.03, ry=6):
            o.caja(0.007, 0.10, 0.145, "satinado", c, r=0.002)
            with o.en(0.0045, 0, 0.018):
                o.caja(0.001, 0.074, 0.095, "vidrio_oscuro")
            with o.en(0, 0, 0.145):
                o.caja(0.011, 0.105, 0.012, "brillo", BLANCO, r=0.002)
            o.tubo([(0, -0.012, 0.157), (0, -0.016, 0.178), (0, 0, 0.188), (0, 0.016, 0.178), (0, 0.012, 0.157)], 0.0016, "cuero", 4, CUERO)


@ocio("cargadores", "Baterías de cortesía en base de nogal", "mostrador de la Casa de la Alberca", 520)
def cargadores(o):
    o.extrusion(rect_redondo(0.22, 0.10, 0.012), 0.03, "madera_obj", "nogal", bisel=0.004)
    for i in range(4):
        with o.en(-0.075 + i * 0.05, 0, 0.018, rx=-12):
            o.caja(0.017, 0.064, 0.105, "satinado", (HUESO, NOCHE, HUESO, "#a9bdb8")[i], r=0.006)
            with o.en(0, 0.0, 0.1035):
                o.caja(0.006, 0.010, 0.0025, "luz_pantalla", "#9fd9b0")
    with o.en(0, 0.0512, 0.013):
        o.caja(0.06, 0.002, 0.010, "laton")


@ocio("audifonos", "Audífonos de diadema en su base de latón", "mostrador y mesas de la alberca", 900)
def audifonos(o):
    o.cilindro(0.055, 0.012, "laton", 22, bisel=0.003); o.tubo([(0, 0, 0.01), (0, 0, 0.235)], 0.006, "laton", 8)
    o.tubo([(0.045 * math.sin(math.radians(a)), 0, 0.200 + 0.045 * math.cos(math.radians(a)) - 0.0) for a in range(-60, 61, 20)], 0.008, "laton", 6)
    with o.en(0, 0, 0.0):
        o.tubo([(0.083 * math.sin(math.radians(a)), 0, 0.166 + 0.092 * math.cos(math.radians(a))) for a in range(-100, 101, 20)], 0.009, "cuero", 7, "#d9c9a8", aplasta=1.6)
    for s in (-1, 1):
        with o.en(s * 0.080, 0, 0.125, ry=s * 90):
            o.revolucion([(0, -0.030), (0.022, -0.030), (0.038, -0.022), (0.038, -0.002)], "cuero", 18, NOCHE)
            o.revolucion([(0.038, -0.002), (0.036, 0.012), (0.026, 0.018), (0, 0.018)], "satinado", 18, HUESO)
            o.revolucion([(0.020, 0.0182), (0.017, 0.0195), (0, 0.0195)], "laton", 14)


@ocio("backgammon", "Backgammon de piel abierto, a media partida", "mesas de cortesía y salas de la alberca", 1720)
def backgammon(o):
    for s in (-1, 1):
        for y in (-0.143, 0.143):
            with o.en(s * 0.105, y, 0):
                o.caja(0.21, 0.014, 0.034, "madera_obj", "nogal", r=0.002)
        with o.en(s * 0.2035, 0, 0):
            o.caja(0.014, 0.30, 0.034, "madera_obj", "nogal", r=0.002)
    with o.en(0, 0, 0):
        o.caja(0.40, 0.28, 0.012, "madera_obj", "nogal")
    with o.en(0, 0, 0.0126):
        o.lamina(0.394, 0.274, IMP, uv=ATLAS.uv("tablero"))
    for k, (col, n, lado) in enumerate(((0, 4, 1), (4, 3, 1), (7, 3, 1), (11, 2, 1), (0, 3, -1), (5, 5, -1), (8, 2, -1), (10, 3, -1))):
        x = -0.176 + col * 0.0295 + (0.027 if col > 5 else 0)
        for j in range(n):
            with o.en(x, lado * (0.120 - j * 0.0262), 0.013):
                o.cilindro(0.0125, 0.007, "brillo", 9, (HUESO, "#7a2f22")[k % 2], bisel=0.0015)
    for i in range(2):
        with o.en(0.05 + i * 0.03, 0.004 * i, 0.013, rz=20 + 40 * i):
            o.caja(0.012, 0.012, 0.012, "brillo", HUESO, r=0.002)
    with o.en(-0.09, 0, 0.013):
        o.revolucion([(0.018, 0), (0.021, 0.003), (0.019, 0.055), (0.022, 0.06), (0.018, 0.059), (0.016, 0.004), (0, 0.003)], "cuero", 14, CUERO)


@ocio("domino", "Dominó de hueso en su caja de nogal", "repisa de juegos de la alberca", 1320)
def domino(o):
    for x, y, a, b in ((0, -0.041, 0.20, 0.008), (0, 0.041, 0.20, 0.008), (-0.096, 0, 0.008, 0.09), (0.096, 0, 0.008, 0.09)):
        with o.en(x, y, 0):
            o.caja(a, b, 0.036, "madera_obj", "nogal", r=0.0015)
    o.caja(0.19, 0.08, 0.004, "madera_obj", "nogal")
    for i in range(14):
        with o.en(-0.083 + i * 0.0128, 0, 0.004, rx=0):
            o.caja(0.0098, 0.050, 0.030 + 0.0, "brillo", HUESO, r=0.0012)
            with o.en(0, 0, 0.0301):
                o.caja(0.0086, 0.0014, 0.0004, "mate", NOCHE)
    for x, y, g in ((0.03, 0.085, 20), (-0.03, 0.092, 75)):
        with o.en(x, y, 0, rz=g):
            o.caja(0.050, 0.025, 0.009, "brillo", HUESO, r=0.0014)
            with o.en(0, 0, 0.0091):
                o.caja(0.0014, 0.021, 0.0004, "mate", NOCHE)
            for px, py in ((-0.017, 0.006), (-0.008, -0.006), (0.0125, 0.0), (0.0195, 0.007), (0.0055, -0.007)):
                with o.en(px, py, 0.0091):
                    o.cilindro(0.0022, 0.0005, "mate", 6, NOCHE)


@ocio("baraja", "Dos barajas de la isla en estuche de piel", "repisa de juegos de la alberca", 260)
def baraja(o):
    o.extrusion(rect_redondo(0.16, 0.115, 0.008), 0.014, "cuero", CUERO, bisel=0.003)
    for i in (0, 1):
        with o.en(-0.038 + i * 0.076, 0, 0.0135):
            o.caja(0.063, 0.090, 0.015, "papel", BLANCO, r=0.001)
            with o.en(0, 0, 0.0152):
                o.lamina(0.063, 0.090, IMP, uv=ATLAS.uv("baraja"))


@ocio("pizarra_agua", "Pizarra con la temperatura del agua", "mostrador de la Casa de la Alberca", 160)
def pizarra_agua(o):
    with o.en(0, 0, 0.0):
        o.caja(0.22, 0.06, 0.014, "madera_obj", "teca", r=0.003)
    with o.en(0, -0.002, 0.012, rx=8):
        o.caja(0.215, 0.012, 0.146, "madera_obj", "nogal", r=0.002)
        _al_frente(o, 0.20, 0.132, "agua_hoy", 0, 0.0064, 0.007)


# ── Agua y juego ──────────────────────────────────────────────────────────────
agu = cosa("flotadores y nado")


@agu("aro_rayas", "Aro flotador de rayas hueso y arena", "colgado en la Casa de la Alberca (cuelga de su origen)", 900, (0.80, 0.20, 0.80))
def aro_rayas(o):
    R, r = 0.30, 0.10
    for k in range(8):
        a0, a1 = k * PI / 4, (k + 1) * PI / 4
        o.rejilla(lambda u, v, a0=a0, a1=a1: ((R + r * math.cos(2 * PI * v)) * math.cos(a0 + (a1 - a0) * u), r * math.sin(2 * PI * v), -0.40 + (R + r * math.cos(2 * PI * v)) * math.sin(a0 + (a1 - a0) * u)), 4, 12, "satinado", (HUESO, "#cdb084")[k % 2])


@agu("flotador_concha", "Flotador de concha nácar", "en el agua o recargado en la Casa de la Alberca", 1040)
def flotador_concha(o):
    n = 9
    def f(u, v):
        a = PI * (0.04 + 0.92 * u)
        R = 0.70 * (0.12 + 0.88 * v)
        g = abs(math.sin(PI * u * n)) ** 0.7
        return (R * math.cos(a), R * math.sin(a) * 0.92 - 0.30, 0.075 + 0.055 * g * math.sin(PI * min(1, v * 0.96 + 0.02)) ** 0.5 + 0.02 * v)
    o.rejilla(f, n * 4, 6, "satinado", "#efd6c8")
    o.rejilla(lambda u, v: (lambda p: (p[0], p[1], 0.075 - (p[2] - 0.075) * 0.75))(f(u, v)), n * 4, 6, "satinado", "#e6c6b6", voltea=True)
    with o.en(0, -0.33, 0.03):
        o.mullido(0.46, 0.17, 0.12, "satinado", "#f5e6da", r=0.055, n=(2, 1, 1))


@agu("churros", "Churros de alberca en cesta alta", "costado de la Casa de la Alberca", 900, (0.34, 0.34, 1.32))
def churros(o):
    o.revolucion([(0, 0.004), (0.14, 0.0), (0.155, 0.03), (0.165, 0.42), (0.17, 0.43), (0.162, 0.435), (0.15, 0.03), (0, 0.02)], "mimbre", 22, "#c9a368", suave=55)
    for z in (0.10, 0.30):
        o.revolucion([(0.160 + z * 0.012, z), (0.164 + z * 0.012, z + 0.008), (0.160 + z * 0.012, z + 0.016)], "cuero", 22, CUERO)
    for i, (a, c) in enumerate(((0.4, HUESO), (1.9, "#8fb0ae"), (3.1, "#dcb99a"), (4.4, HUESO), (5.5, "#8fb0ae"))):
        x, y = 0.085 * math.cos(a), 0.085 * math.sin(a)
        o.tubo([(x * 0.8, y * 0.8, 0.02), (x * 1.0, y * 1.0, 0.7), (x * 1.35, y * 1.35, 1.28 + 0.02 * (i % 3))], 0.034, "mate", 9, c)


@agu("tabla_patada", "Tabla de nado de corcho y lino", "repisa baja de la Casa de la Alberca", 220, (0.28, 0.42, 0.035))
def tabla_patada(o):
    p = [(-0.14, -0.21), (-0.05, -0.185), (0.05, -0.185), (0.14, -0.21), (0.14, 0.08)] + arco_(0.14, 0.08)
    o.extrusion(p, 0.030, "mate", "#c49a68", bisel=0.006, fondo=True)
    with o.en(0, 0.02, 0.0302):
        o.extrusion(rect_redondo(0.16, 0.02, 0.008), 0.0015, "textil", HUESO)
    with o.en(0, 0.05, 0.0302):
        o.extrusion(rect_redondo(0.16, 0.006, 0.002), 0.0015, "textil", NOCHE)


def arco_(r, y0):
    return [(r * math.cos(math.radians(a)), y0 + 0.13 * math.sin(math.radians(a))) for a in range(20, 180, 20)] + [(-r, y0)]


def _visor(o, c, sc=1.0):
    with o.en(0, 0, 0, s=sc):
        for s in (-1, 1):
            p = [(s * 0.030 + 0.024 * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a)), 0.0, 0.020 + 0.017 * math.copysign(abs(math.sin(a)) ** 0.8, math.sin(a))) for a in np.linspace(0, 2 * PI, 14, endpoint=False)]
            o.tubo(p, 0.0048, "brillo", 6, c, cerrado=True)
            with o.en(s * 0.030, 0.002, 0.020, rx=90, rz=180):
                o.extrusion([(q[0] - s * 0.030, q[2] - 0.020) for q in p], 0.002, "vidrio_color", "#5c8f98")
        o.tubo([(-0.006, 0.0, 0.021), (0.006, 0.0, 0.021)], 0.003, "brillo", 5, c)
        o.tubo(curva([(0.056, -0.002, 0.020), (0.066, -0.04, 0.018), (0.045, -0.085, 0.014), (0, -0.097, 0.012), (-0.045, -0.085, 0.014), (-0.066, -0.04, 0.018), (-0.056, -0.002, 0.020)], 2), 0.0035, "satinado", 4, c, aplasta=0.35)


@agu("gafas_nado", "Gafas de natación infantiles, tres tallas", "repisa baja de la Casa de la Alberca", 1700)
def gafas_nado(o):
    o.extrusion(rect_redondo(0.44, 0.15, 0.014), 0.010, "madera_obj", "teca", bisel=0.002)
    for i, c in enumerate((CORAL, MAR, "#e2b44e")):
        with o.en(-0.14 + i * 0.14, 0.045, 0.012):
            _visor(o, c, 0.92 + 0.06 * i)


@agu("visor_nino", "Visor y tubo de niño en bolsa de red", "repisa baja de la Casa de la Alberca", 800)
def visor_nino(o):
    with o.en(0, 0.02, 0.0):
        p = [(0.066 * math.copysign(abs(math.cos(a)) ** 0.55, math.cos(a)), 0.0, 0.045 + 0.040 * math.copysign(abs(math.sin(a)) ** 0.6, math.sin(a)) - (0.012 if abs(math.cos(a)) < 0.25 and math.sin(a) < 0 else 0) * -1) for a in np.linspace(0, 2 * PI, 22, endpoint=False)]
        o.tubo(p, 0.0085, "satinado", 7, "#e2b44e", cerrado=True)
        with o.en(0, 0.002, 0.045, rx=90, rz=180):
            o.extrusion([(q[0], q[2] - 0.045) for q in p], 0.003, "vidrio_color", "#8fc0c6")
    o.tubo(curva([(0.095, 0.02, 0.006), (0.12, 0.02, 0.02), (0.125, 0.015, 0.10), (0.118, -0.01, 0.30)], 3), 0.0105, "satinado", 8, "#e2b44e")
    with o.en(0.118, -0.0105, 0.292, rx=7):
        o.cilindro(0.0125, 0.03, "satinado", 9, CORAL, bisel=0.002)


@agu("brazaletes_nino", "Bracitos flotadores de niño", "repisa baja de la Casa de la Alberca", 600)
def brazaletes_nino(o):
    for i, x in enumerate((-0.085, 0.085)):
        with o.en(x, 0, 0.0, rz=12 - 24 * i):
            o.revolucion([(0.042, 0.02), (0.045, 0.005), (0.062, 0.0), (0.077, 0.018), (0.080, 0.075), (0.077, 0.132), (0.062, 0.150), (0.045, 0.145), (0.042, 0.13), (0.042, 0.02)], "satinado", 13, (CORAL, HUESO)[i], sy=0.86, suave=70)
            o.revolucion([(0.0805, 0.068), (0.0815, 0.075), (0.0805, 0.082)], "satinado", 13, (HUESO, CORAL)[i], sy=0.86)


# ── Fresco ────────────────────────────────────────────────────────────────────
fre = cosa("agua, fruta y paletas")


def _vitrolero(o, liquido, dentro):
    o.revolucion([(0, 0.0), (0.085, 0.0), (0.085, 0.09), (0.09, 0.095), (0.09, 0.105), (0, 0.105)], "madera_obj", 20, "teca")
    with o.en(0, 0, 0.105):
        o.revolucion([(0, 0.0), (0.075, 0.0), (0.085, 0.010), (0.088, 0.03), (0.088, 0.21), (0.070, 0.235), (0.070, 0.25)], "cristal", 24, suave=60)
        o.revolucion([(0, 0.006), (0.078, 0.008), (0.084, 0.03), (0.084, 0.19), (0, 0.19)], "vidrio_color", 20, liquido)
        o.revolucion([(0.074, 0.248), (0.074, 0.262), (0.02, 0.272), (0.012, 0.29), (0.014, 0.302), (0, 0.306)], "laton", 18)
        dentro()
        with o.en(0, 0.086, 0.034, rx=-90):
            o.cilindro(0.008, 0.03, "laton", 8)
        o.tubo([(0, 0.112, 0.034), (0, 0.122, 0.032), (0, 0.124, 0.014)], 0.006, "laton", 7)
        with o.en(0, 0.108, 0.040):
            o.caja(0.030, 0.007, 0.005, "laton", r=0.0015)


@fre("agua_pepino", "Agua de pepino y menta en vitrolero", "mostrador de la Casa de la Alberca", 1700)
def agua_pepino(o):
    def dentro():
        r = np.random.default_rng(3)
        for i in range(8):
            a = i * 2.4
            with o.en(0.055 * math.cos(a), 0.055 * math.sin(a), 0.03 + i * 0.019, rx=90 + r.uniform(-20, 20), rz=math.degrees(a) + 90):
                o.cilindro(0.020, 0.003, "comida_brillo", 10, "#d7e6b8", fondo=True)
                o.revolucion([(0.0203, 0.0), (0.0208, 0.0015), (0.0203, 0.003)], "comida_brillo", 10, "#4d7a3a")
        for i in range(7):
            with o.en(0.03 * math.cos(i * 2), 0.03 * math.sin(i * 2), 0.175 + 0.004 * (i % 3), rz=i * 51):
                o.barrido([(0, 0, 0.002, 0.001), (0.014, 0.003, 0.009, 0.001), (0.03, 0, 0.001, 0.001)], "mate", color_="#4f8a45")
    _vitrolero(o, "#e3eed8", dentro)


@fre("agua_sandia", "Agua de sandía y albahaca en vitrolero", "mostrador de la Casa de la Alberca", 1300)
def agua_sandia(o):
    def dentro():
        for i in range(7):
            a = i * 2.4
            with o.en(0.050 * math.cos(a), 0.050 * math.sin(a), 0.03 + i * 0.021, rz=math.degrees(a), rx=20 * (i % 3 - 1)):
                o.caja(0.024, 0.024, 0.022, "comida_brillo", "#d8483c", r=0.003)
        for i in range(6):
            with o.en(0.03 * math.cos(i * 2), 0.03 * math.sin(i * 2), 0.176 + 0.004 * (i % 3), rz=i * 57):
                o.barrido([(0, 0, 0.002, 0.001), (0.014, 0.004, 0.011, 0.001), (0.032, 0, 0.001, 0.001)], "mate", color_="#3f7a3c")
    _vitrolero(o, "#eca79a", dentro)


@fre("vasos_boca_abajo", "Vasos de cristal boca abajo sobre lino", "junto al agua fresca", 1000)
def vasos_boca_abajo(o):
    o.extrusion(rect_redondo(0.30, 0.20, 0.012), 0.010, "madera_obj", "teca", bisel=0.002)
    with o.en(0, 0, 0.010):
        o.extrusion(rect_redondo(0.27, 0.17, 0.004), 0.002, "textil", BLANCO)
    for i in range(6):
        with o.en(-0.088 + (i % 3) * 0.088, -0.042 + (i // 3) * 0.084, 0.012):
            o.revolucion([(0.034, 0.0), (0.036, 0.0), (0.031, 0.105), (0.028, 0.109), (0, 0.109)], "vidrio_color", 18, "#d3e4e0")


def _paleta(o, c, c2=None):
    """Paleta helada acostada a lo largo de Y (el palito hacia −Y)."""
    o.mullido(0.045, 0.082, 0.020, "comida_brillo", c, r=0.009, n=(2, 2, 1), forma=lambda P: np.column_stack([P[:, 0] * (1 - 0.18 * np.clip((P[:, 1] - 0.015) / 0.03, 0, 1) ** 2), P[:, 1] + 0.045, P[:, 2]]))
    if c2:
        for k in range(3):
            with o.en((-0.011, 0.010, 0.0)[k], (0.03, 0.045, 0.066)[k], 0.0185):
                o.cilindro(0.0075, 0.0022, "comida_brillo", 9, c2)
    with o.en(0, -0.022, 0.0082):
        o.caja(0.010, 0.056, 0.0035, "madera_obj", "#e3c79a", r=0.0015)


@fre("paletas_hielo", "Paletas heladas de fruta sobre hielo picado", "mostrador de la Casa de la Alberca", 2600)
def paletas_hielo(o):
    o.extrusion(rect_redondo(0.46, 0.26, 0.03), 0.055, "madera_obj", "#a97645", bisel=0.005)
    with o.en(0, 0, 0.0545):
        o.extrusion(rect_redondo(0.42, 0.22, 0.02), 0.004, "plata", bisel=0.001)
    r = np.random.default_rng(9)
    o.rejilla(lambda u, v: ((u - 0.5) * 0.405, (v - 0.5) * 0.205, 0.058 + 0.020 * (math.sin(PI * u) * math.sin(PI * v)) ** 0.4 + 0.005 * math.sin(u * 47 + v * 13) * math.sin(v * 31 + u * 9)), 24, 12, "comida", "#eef5f6", suave=30)
    for i, (c, c2) in enumerate((("#f2b84c", None), ("#d8483c", "#f7e9d8"), ("#f6efe2", "#7a3f2c"), ("#a9c47a", "#e6f0d0"), ("#b85a78", None))):
        with o.en(-0.16 + i * 0.08, -0.025, 0.078, rx=7, rz=(i * 37) % 9 - 4):
            _paleta(o, c, c2)


@fre("paleta_mango", "Paleta de mango con chile", "en la mano del huésped", 300)
def paleta_mango(o):
    _paleta(o, "#f0ac3c", "#b8391f")


@fre("fruta_hielo", "Sandía, piña y mango en cuencos sobre hielo", "mostrador de la Casa de la Alberca", 3080)
def fruta_hielo(o):
    o.revolucion([(0, 0.004), (0.17, 0.004), (0.205, 0.045), (0.215, 0.048), (0.203, 0.050), (0.166, 0.010), (0, 0.010)], "plata", 30, sy=0.66)
    r = np.random.default_rng(12)
    for i in range(18):
        a = i * 2.39996; q = 0.45 + 0.48 * (i / 18)
        with o.en(0.185 * q * math.cos(a), 0.122 * q * math.sin(a), 0.012 + r.uniform(0, 0.012), rz=r.uniform(0, 90), rx=r.uniform(-20, 20)):
            o.caja(0.025, 0.025, 0.021, "cristal", r=0.004)
    for k, (x, c) in enumerate(((-0.118, "#d8483c"), (0.0, "#f0cf5a"), (0.118, "#f0a236"))):
        with o.en(x, 0, 0.026):
            o.revolucion([(0, 0), (0.026, 0.0), (0.045, 0.022), (0.052, 0.046), (0.050, 0.047), (0.043, 0.024), (0.024, 0.004), (0, 0.004)], "porcelana", 18)
            for i in range(9):
                a = i * 2.4; q = 0.030 * math.sqrt(i / 9)
                with o.en(q * math.cos(a), q * math.sin(a), 0.026 + 0.017 * (1 - i / 9), rz=i * 33, rx=(i % 3 - 1) * 16):
                    o.caja(0.019, 0.019, 0.017, "comida_brillo", c, r=0.0025)
            if k == 0:
                with o.en(0.004, 0.0, 0.064, rz=40):
                    o.barrido([(0, 0, 0.002, 0.001), (0.013, 0.004, 0.009, 0.001), (0.028, 0, 0.001, 0.001)], "mate", color_="#4f8a45")


@fre("brochetas_fruta", "Brochetas de fruta en copa de cristal", "mesa de cortesía", 1500)
def brochetas_fruta(o):
    o.revolucion([(0, 0.0), (0.045, 0.0), (0.047, 0.003), (0.010, 0.010), (0.010, 0.03), (0.045, 0.05), (0.056, 0.10), (0.053, 0.10), (0.042, 0.054), (0, 0.040)], "cristal", 20)
    for i in range(6):
        a = i * PI / 3
        with o.en(0.018 * math.cos(a), 0.018 * math.sin(a), 0.045, rz=math.degrees(a) - 90, rx=-(14 + 4 * (i % 2))):
            o.tubo([(0, 0, 0), (0, 0, 0.19)], 0.0014, "madera_obj", 4, "#e3c79a")
            for k, c in enumerate((("#d8483c", "#f0cf5a", "#a9c47a"), ("#f0a236", "#8a2f4a", "#f0cf5a"))[i % 2]):
                with o.en(0, 0, 0.07 + k * 0.026, rz=30 * k):
                    o.esfera(0.0128, "comida_brillo", 9, 6, c) if k == 1 else o.caja(0.021, 0.021, 0.020, "comida_brillo", c, r=0.003)


@fre("aguas_hielera", "Aguas minerales en hielera de teca y latón", "costado del mostrador de la alberca", 1600)
def aguas_hielera(o):
    o.revolucion([(0, 0.004), (0.145, 0.0), (0.15, 0.004), (0.165, 0.20), (0.160, 0.202), (0.147, 0.02)], "madera_obj", 26, "#a97645", sy=0.74)
    for z in (0.035, 0.165):
        o.revolucion([(0.1525 + z * 0.075, z), (0.1545 + z * 0.075, z + 0.008), (0.1525 + z * 0.075, z + 0.016)], "laton", 26, sy=0.74)
    o.rejilla(lambda u, v: (0.156 * v * math.cos(2 * PI * u), 0.115 * v * math.sin(2 * PI * u), 0.172 + 0.02 * (1 - v ** 2) + 0.006 * math.sin(u * 60) * math.sin(v * 17)), 24, 5, "comida", "#eaf3f5", suave=30, cierra_u=True)
    for i, (x, y) in enumerate(((-0.095, 0.0), (-0.034, 0.038), (0.034, 0.038), (0.095, 0.0), (0.0, -0.035))):
        with o.en(x, y, 0.105, rx=(y > 0.02) * -5, ry=x * 80):
            o.revolucion([(0, 0), (0.027, 0), (0.027, 0.115), (0.013, 0.155), (0.0125, 0.18)], "vidrio_color", 14, ("#7fb4ae", "#cfe3e6")[i % 2])
            o.revolucion([(0.0135, 0.176), (0.0135, 0.194), (0, 0.195)], "laton", 10)
    for s in (-1, 1):
        o.tubo([(s * 0.160, -0.03, 0.15), (s * 0.19, -0.022, 0.158), (s * 0.19, 0.022, 0.158), (s * 0.160, 0.03, 0.15)], 0.005, "laton", 6)


# ── Atención ──────────────────────────────────────────────────────────────────
ate = cosa("atención")


@ate("timbre_sol", "Timbre de servicio de latón, con su sol grabado", "mesita de cada camastro", 460)
def timbre_sol(o):
    o.cilindro(0.036, 0.012, "madera_obj", 22, "teca", bisel=0.003)
    with o.en(0, 0, 0.012):
        o.revolucion([(0.029, 0.0), (0.029, 0.004), (0.024, 0.010), (0.013, 0.013), (0.013, 0.017), (0.010, 0.019), (0, 0.0195)], "laton", 20)
        for k in range(8):
            with o.en(0, 0, 0.0085, rz=45 * k):
                with o.en(0, 0.0215, 0, rx=-28):
                    o.caja(0.0016, 0.006, 0.0014, "negro")


@ate("banderin", "Banderín de lino para llamar al anfitrión", "mesita de cada camastro", 220)
def banderin(o):
    o.cilindro(0.026, 0.014, "madera_obj", 16, "teca", bisel=0.003); o.tubo([(0, 0, 0.012), (0, 0, 0.225)], 0.0022, "laton", 5)
    with o.en(0, 0, 0.226):
        o.esfera(0.0045, "laton", 8, 5)
    o.rejilla(lambda u, v: (0.002 + 0.088 * u, 0.005 * math.sin(u * 6), 0.215 - 0.058 * (v * (1 - u * 0.5) + u * 0.25)), 6, 2, "textil", "#cd8a6c"); o.rejilla(lambda u, v: (0.002 + 0.088 * u, 0.005 * math.sin(u * 6), 0.215 - 0.058 * (v * (1 - u * 0.5) + u * 0.25)), 6, 2, "textil", "#cd8a6c", voltea=True)


@ate("placa_casa", "Letrero de teca «Casa de la Alberca»", "sobre las repisas de la casa de la alberca (contra el muro)", 80)
def placa_casa(o):
    with o.en(0, 0.006, 0):
        o.caja(1.34, 0.014, 0.215, "laton", r=0.002)
    _al_frente(o, 1.32, 0.201, "casa", 0, 0.0136, 0.007)


@ate("charola_teca", "Charola de teca con asas de latón", "mostradores y camastros", 360, (0.44, 0.30, 0.045))
def charola_teca(o):
    o.extrusion(rect_redondo(0.44, 0.30, 0.03), 0.010, "madera_obj", "#a97645", bisel=0.002)
    for s in (-1, 1):
        with o.en(0, s * 0.144, 0):
            o.caja(0.38, 0.010, 0.030, "madera_obj", "#a97645", r=0.002)
        with o.en(s * 0.214, 0, 0):
            o.caja(0.010, 0.24, 0.030, "madera_obj", "#a97645", r=0.002)
        o.tubo([(s * 0.214, -0.05, 0.029), (s * 0.214, -0.045, 0.043), (s * 0.214, 0.045, 0.043), (s * 0.214, 0.05, 0.029)], 0.0035, "laton", 5)


@ate("baul_alberca", "Baúl de teca de la alberca, abierto y surtido", "junto a la alberca de villas y suites", 1900, (1.10, 0.53, 0.94))
def baul_alberca(o):
    T, N = "#a97645", "#6f4a2c"
    for y in (-0.24, 0.24):                                             # caja de tablas
        with o.en(0, y, 0.05):
            o.caja(1.06, 0.022, 0.42, "madera_obj", T, r=0.003)
        for z in (0.185, 0.325):
            with o.en(0, y + math.copysign(0.0112, y), z):
                o.caja(1.06, 0.001, 0.004, "madera_obj", N)
    for x in (-0.519, 0.519):
        with o.en(x, 0, 0.05):
            o.caja(0.022, 0.46, 0.42, "madera_obj", T, r=0.003)
        o.tubo([(math.copysign(0.53, x), -0.06, 0.34), (math.copysign(0.548, x), -0.05, 0.325), (math.copysign(0.548, x), 0.05, 0.325), (math.copysign(0.53, x), 0.06, 0.34)], 0.006, "laton", 6)
    with o.en(0, 0, 0.33):
        o.caja(1.02, 0.46, 0.012, "textil", "#d8ccb6")
    for x in (-0.49, 0.49):
        for y in (-0.21, 0.21):
            with o.en(x, y, 0):
                o.caja(0.05, 0.05, 0.055, "madera_obj", N, r=0.004)
            with o.en(x * 1.04, y * 1.15, 0.44):
                o.caja(0.05, 0.034, 0.031, "laton", r=0.002)
    with o.en(0, -0.25, 0.47, rx=-12):                                   # tapa abierta, forrada de lino, con su correa
        with o.en(0, -0.011, 0):
            o.caja(1.08, 0.024, 0.48, "madera_obj", T, r=0.004)
        with o.en(0, 0.0025, 0.03):
            o.caja(0.99, 0.004, 0.42, "textil", "#e8dfcc")
        for z in (0.17,):
            with o.en(0, 0.006, z):
                o.caja(0.98, 0.003, 0.022, "cuero", CUERO)


@ate("baul_plano", "Baúl de teca de la alberca, cerrado", "terrazas de suite, como banca", 520, (0.95, 0.48, 0.46))
def baul_plano(o):
    with o.en(0, 0, 0.05):
        o.caja(0.92, 0.45, 0.33, "madera_obj", "#a97645", r=0.004)
    with o.en(0, 0, 0.383):
        o.caja(0.95, 0.48, 0.032, "madera_obj", "#a97645", r=0.005)
    with o.en(0, 0, 0.415):
        o.mullido(0.90, 0.43, 0.045, "textil", "#ece3d0", r=0.016, n=(3, 2, 1), infla=0.004)
    for x in (-0.42, 0.42):
        for y in (-0.19, 0.19):
            with o.en(x, y, 0):
                o.caja(0.05, 0.05, 0.05, "madera_obj", "#6f4a2c", r=0.004)
    with o.en(0, 0.228, 0.31):
        o.caja(0.05, 0.006, 0.06, "laton", r=0.002)


@ate("abanico_palma", "Abanico de palma tejida con mango forrado", "mostradores de la alberca y mesas de terraza", 260)
def abanico_palma(o):
    o.rejilla(lambda u, v: (0.115 * v * math.sin(PI * (u * 1.16 - 0.08) - PI / 2) * (1.0), 0.12 * v * math.cos(PI * (u * 1.16 - 0.08) - PI / 2) * 1.12 + 0.02, 0.006 + 0.003 * math.sin(u * 40)), 20, 3, "mimbre", "#dcc394")
    o.tubo([(0, 0.03, 0.004), (0, -0.16, 0.004)], [0.004, 0.006], "madera_obj", 6, "#6f4a2c")
    o.tubo([(0, -0.04, 0.004), (0, -0.13, 0.004)], 0.0075, "cuero", 6, CUERO)
