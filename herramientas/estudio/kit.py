# RLR · Isla La Encantada — Ricardo López Reyero
# El «kit» de construcción: piezas repetibles (podio con alberca, cristal, baranda, techo de paja, luz)
# y mobiliario a medida de la biblia (camastro 2.0 × 0.7, cama king a 58 cm, mesa a 75 cm, silla a 45 cm).
# Marco local de todos los modelos: +Y = frente (hacia la vista), +X = derecha, Z = arriba, metros.
import math

_RLR = "Ricardo López Reyero"


# ── Obra ────────────────────────────────────────────────────────────────────────────────────
def marco(P, X0, X1, Y0, Y1, x0, x1, y0, y1, z0, z1, mat):
    """Losa X0..X1 × Y0..Y1 con un hueco rectangular x0..x1 × y0..y1 (el hueco puede tocar un borde)."""
    for a, b, c, d in ((X0, X1, Y0, y0), (X0, X1, y1, Y1), (X0, x0, y0, y1), (x1, X1, y0, y1)):
        if b - a > 0.01 and d - c > 0.01:
            P.caja(a, b, c, d, z0, z1, mat)


def alberca(P, x0, x1, y0, y1, z, prof=1.35, luz=True):
    """Vaso de alberca con mosaico, espejo de agua al ras y luces sumergidas."""
    g = 0.25
    P.caja(x0 - g, x1 + g, y0 - g, y1 + g, z - prof - 0.25, z - prof, "mosaico")
    P.caja(x0 - g, x0, y0 - g, y1 + g, z - prof, z - 0.02, "mosaico")
    P.caja(x1, x1 + g, y0 - g, y1 + g, z - prof, z - 0.02, "mosaico")
    P.caja(x0, x1, y0 - g, y0, z - prof, z - 0.02, "mosaico")
    P.caja(x0, x1, y1, y1 + g, z - prof, z - 0.02, "mosaico")
    P.cara([(x0, y0, z - 0.05), (x1, y0, z - 0.05), (x1, y1, z - 0.05), (x0, y1, z - 0.05)], "agua_alberca")
    if luz:
        n = max(2, int((x1 - x0) / 4))
        for i in range(n):
            x = x0 + (i + 0.5) * (x1 - x0) / n
            P.caja(x - 0.12, x + 0.12, y0 + 0.01, y0 + 0.05, z - 0.75, z - 0.55, "luz_alberca")


def podio(P, X0, X1, Y0, Y1, z, hueco=None, fondo=-3.0, piso="travertino", lados="piedra_muro", vuelo=0.12):
    """Plataforma: cuerpo de piedra hasta `fondo` y piso encima; con hueco para la alberca."""
    h = hueco or (X0, X0, Y0, Y0)
    marco(P, X0, X1, Y0, Y1, h[0] - 0.25, h[1] + 0.25, h[2] - 0.25, h[3] + 0.25, fondo, z - 0.12, lados)
    marco(P, X0 - vuelo, X1 + vuelo, Y0 - vuelo, Y1 + vuelo, h[0], h[1], h[2], h[3], z - 0.12, z, piso)
    if hueco:
        P.caja(h[0] - 0.25, h[1] + 0.25, h[2] - 0.25, h[3] + 0.25, fondo, z - 1.7, lados)


def cristal(P, D, a0, a1, fijo, z0, z1, eje="x", paso=2.4, marco_mat="negro"):
    """Muro de cristal de piso a techo a lo largo de `eje`, con montantes delgados (en D, la pieza de detalle)."""
    if eje == "x":
        P.caja(a0, a1, fijo - 0.015, fijo + 0.015, z0, z1, "vidrio")
    else:
        P.caja(fijo - 0.015, fijo + 0.015, a0, a1, z0, z1, "vidrio")
    n = max(1, round((a1 - a0) / paso))
    for i in range(n + 1):
        a = a0 + i * (a1 - a0) / n
        if eje == "x":
            D.caja(a - 0.03, a + 0.03, fijo - 0.04, fijo + 0.04, z0, z1, marco_mat)
        else:
            D.caja(fijo - 0.04, fijo + 0.04, a - 0.03, a + 0.03, z0, z1, marco_mat)
    for zz in (z0 + 0.03, z1 - 0.03):
        if eje == "x":
            D.caja(a0, a1, fijo - 0.04, fijo + 0.04, zz - 0.03, zz + 0.03, marco_mat)
        else:
            D.caja(fijo - 0.04, fijo + 0.04, a0, a1, zz - 0.03, zz + 0.03, marco_mat)


def baranda(P, a0, a1, fijo, z, eje="x", alto=1.05):
    """Baranda de cristal con pasamanos de acero."""
    if eje == "x":
        P.caja(a0, a1, fijo - 0.01, fijo + 0.01, z + 0.04, z + alto, "vidrio_baranda")
        P.caja(a0, a1, fijo - 0.025, fijo + 0.025, z + alto, z + alto + 0.04, "acero")
    else:
        P.caja(fijo - 0.01, fijo + 0.01, a0, a1, z + 0.04, z + alto, "vidrio_baranda")
        P.caja(fijo - 0.025, fijo + 0.025, a0, a1, z + alto, z + alto + 0.04, "acero")


def celosia(P, a0, a1, fijo, z0, z1, eje="x", paso=0.14, mat="teca"):
    """Celosía de listones verticales de madera."""
    n = int((a1 - a0) / paso)
    for i in range(n + 1):
        a = a0 + i * (a1 - a0) / max(n, 1)
        if eje == "x":
            P.caja(a - 0.025, a + 0.025, fijo - 0.04, fijo + 0.04, z0, z1, mat)
        else:
            P.caja(fijo - 0.04, fijo + 0.04, a - 0.025, a + 0.025, z0, z1, mat)


def plafon(P, x0, x1, y0, y1, z, margen=0.6):
    """Plafón luminoso cálido (2700 K) pegado al techo: de noche enciende el interior."""
    P.caja(x0 + margen, x1 - margen, y0 + margen, y1 - margen, z - 0.03, z - 0.01, "luz_calida")


def techo_paja(P, x0, x1, y0, y1, z, alto, vuelo=1.2, cumbrera=0.35):
    """Techo de palma a cuatro aguas (palapa) con cumbrera."""
    X0, X1, Y0, Y1 = x0 - vuelo, x1 + vuelo, y0 - vuelo, y1 + vuelo
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    lx, ly = (X1 - X0), (Y1 - Y0)
    if lx >= ly:
        r = (lx - ly) / 2 * cumbrera + 0.4
        a, b = (cx - r, cy, z + alto), (cx + r, cy, z + alto)
    else:
        r = (ly - lx) / 2 * cumbrera + 0.4
        a, b = (cx, cy - r, z + alto), (cx, cy + r, z + alto)
    q = [(X0, Y0, z), (X1, Y0, z), (X1, Y1, z), (X0, Y1, z)]
    if lx >= ly:
        P.cara([q[0], q[1], b, a], "paja"); P.cara([q[2], q[3], a, b], "paja")
        P.cara([q[1], q[2], b], "paja"); P.cara([q[3], q[0], a], "paja")
    else:
        P.cara([q[1], q[2], b, a], "paja"); P.cara([q[3], q[0], a, b], "paja")
        P.cara([q[0], q[1], a], "paja"); P.cara([q[2], q[3], b], "paja")
    P.cara(q[::-1], "paja_bajo")
    P.caja(X0, X1, Y0, Y1, z - 0.18, z, "paja_borde")


def pergola(P, x0, x1, y0, y1, z0, z1, mat="teca", paso=0.45):
    for x in (x0 + 0.1, x1 - 0.1):
        for y in (y0 + 0.1, y1 - 0.1):
            P.caja(x - 0.09, x + 0.09, y - 0.09, y + 0.09, z0, z1, mat)
    P.caja(x0, x1, y0, y0 + 0.14, z1, z1 + 0.22, mat)
    P.caja(x0, x1, y1 - 0.14, y1, z1, z1 + 0.22, mat)
    n = int((x1 - x0) / paso)
    for i in range(n + 1):
        x = x0 + i * (x1 - x0) / n
        P.caja(x - 0.035, x + 0.035, y0 - 0.3, y1 + 0.3, z1 + 0.22, z1 + 0.36, mat)


def escalones(P, x0, x1, y_alto, z_alto, n, dir_y=-1, huella=0.34, peralte=0.15, mat="travertino"):
    """Escalinata que baja desde (y_alto, z_alto) en la dirección dir_y."""
    for i in range(n):
        ya = y_alto + dir_y * i * huella
        yb = y_alto + dir_y * (i + 1) * huella
        P.caja(x0, x1, ya, yb, z_alto - (i + 1) * peralte - 2.0, z_alto - (i + 1) * peralte, mat)


def jardinera(P, x0, x1, y0, y1, z, alto=0.5, planta="hoja"):
    P.caja(x0, x1, y0, y1, z, z + alto, "estuco")
    P.caja(x0 + 0.06, x1 - 0.06, y0 + 0.06, y1 - 0.06, z + alto - 0.04, z + alto + 0.02, "tierra")
    n = max(1, int((x1 - x0) / 0.7))
    for i in range(n):
        x = x0 + (i + 0.5) * (x1 - x0) / n
        k = 0.8 + 0.4 * ((i * 37) % 10) / 10
        P.esfera(x, (y0 + y1) / 2, z + alto + 0.28 * k, 0.42 * k, planta, sz=0.85, sub=1)


# ── Mobiliario ──────────────────────────────────────────────────────────────────────────────
def camastro(P, x=0, y=0, z=0, rz=0.0, cojin="tela_blanca"):
    """Camastro de teca 2.0 × 0.7 m con respaldo reclinado y colchoneta."""
    m = P.inicio()
    for lx in (-0.3, 0.3):
        P.caja(lx - 0.03, lx + 0.03, -0.95, 0.95, 0.24, 0.30, "teca")
    for ly in (-0.85, 0.0, 0.85):
        P.caja(-0.33, 0.33, ly - 0.03, ly + 0.03, 0.0, 0.24, "teca")
    P.caja(-0.35, 0.35, -0.98, 0.45, 0.30, 0.33, "teca")
    P.caja(-0.33, 0.33, -0.96, 0.45, 0.33, 0.43, cojin)
    P.caja(-0.35, 0.35, 0.45, 1.15, 0.30, 0.33, "teca", rx=math.radians(38), pivote=(0, 0.45, 0.31))
    P.caja(-0.33, 0.33, 0.45, 1.13, 0.33, 0.43, cojin, rx=math.radians(38), pivote=(0, 0.45, 0.31))
    P.mueve_desde(m, (x, y, z), rz)


def sombrilla(P, x=0, y=0, z=0, r=1.6, tela="tela_blanca", alto=2.5):
    P.cilindro(x, y, z, z + alto, 0.03, "teca", seg=8)
    P.cilindro(x, y, z, z + 0.08, 0.28, "concreto", seg=12)
    P.cilindro(x, y, z + alto - 0.55, z + alto + 0.05, r, tela, seg=8, r2=0.05, tapas=False, suave=False)


def palapa(P, x=0, y=0, z=0, r=2.1, alto=2.7):
    """Sombrilla de palma de playa."""
    P.cilindro(x, y, z, z + alto, 0.07, "madera_oscura", seg=8)
    P.cilindro(x, y, z + alto - 0.75, z + alto + 0.45, r, "paja", seg=12, r2=0.08, tapas=False)
    P.cilindro(x, y, z + alto - 0.95, z + alto - 0.75, r * 1.02, "paja_borde", seg=12, r2=r, tapas=False)


def sofa(P, x=0, y=0, z=0, largo=2.4, rz=0.0, tela="lino", base="teca"):
    """Sofá con frente hacia +Y."""
    m = P.inicio()
    h = largo / 2
    P.caja(-h, h, -0.45, 0.45, 0.10, 0.24, base)
    P.caja(-h + 0.04, h - 0.04, -0.30, 0.45, 0.24, 0.44, tela)
    P.caja(-h, h, -0.45, -0.25, 0.24, 0.80, tela)
    for s in (-1, 1):
        P.caja(s * h, s * (h - 0.18), -0.45, 0.45, 0.24, 0.62, tela)
    n = max(2, round(largo / 0.8))
    for i in range(n):
        cx = -h + 0.2 + (i + 0.5) * (largo - 0.4) / n
        P.caja(cx - 0.3, cx + 0.3, -0.26, -0.10, 0.46, 0.78, "tela_arena" if i % 2 else tela, rx=math.radians(-12))
    P.mueve_desde(m, (x, y, z), rz)


def mesa_centro(P, x=0, y=0, z=0, a=1.2, b=0.7, mat="madera_oscura"):
    P.caja(x - a / 2, x + a / 2, y - b / 2, y + b / 2, z + 0.32, z + 0.38, mat)
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.caja(x + sx * (a / 2 - 0.08) - 0.025, x + sx * (a / 2 - 0.08) + 0.025, y + sy * (b / 2 - 0.08) - 0.025, y + sy * (b / 2 - 0.08) + 0.025, z, z + 0.32, mat)


def silla(P, x=0, y=0, z=0, rz=0.0, mat="teca", cojin="tela_blanca"):
    """Silla con asiento a 45 cm; el respaldo queda en −Y (mira hacia +Y)."""
    m = P.inicio()
    for sx in (-0.2, 0.2):
        for sy in (-0.2, 0.2):
            P.caja(sx - 0.02, sx + 0.02, sy - 0.02, sy + 0.02, 0, 0.42, mat)
    P.caja(-0.23, 0.23, -0.23, 0.23, 0.40, 0.44, mat)
    P.caja(-0.21, 0.21, -0.20, 0.22, 0.44, 0.49, cojin)
    P.caja(-0.23, 0.23, -0.25, -0.21, 0.44, 0.88, mat, rx=math.radians(8), pivote=(0, -0.23, 0.44))
    P.mueve_desde(m, (x, y, z), rz)


def mesa_redonda(P, x=0, y=0, z=0, r=0.55, sillas=2, mantel=True, vela=True):
    """Mesa a 75 cm con mantel de lino, sillas y vela."""
    P.cilindro(x, y, z, z + 0.72, 0.05, "negro", seg=8)
    P.cilindro(x, y, z, z + 0.03, 0.26, "negro", seg=12)
    if mantel:
        P.cilindro(x, y, z + 0.34, z + 0.75, r + 0.03, "tela_blanca", seg=20, r2=r, tapas=True)
    else:
        P.cilindro(x, y, z + 0.71, z + 0.75, r, "madera_oscura", seg=20)
    for i in range(sillas):
        a = 2 * math.pi * i / sillas + 0.4
        silla(P, x + (r + 0.32) * math.cos(a), y + (r + 0.32) * math.sin(a), z, rz=a + math.pi / 2)
        P.cilindro(x + (r - 0.25) * math.cos(a), y + (r - 0.25) * math.sin(a), z + 0.75, z + 0.765, 0.13, "ceramica", seg=12)
    if vela:
        P.cilindro(x, y, z + 0.75, z + 0.87, 0.04, "vidrio_baranda", seg=8)
        P.cilindro(x, y, z + 0.77, z + 0.83, 0.02, "luz_vela", seg=6)


def cama_king(P, x=0, y=0, z=0, rz=0.0):
    """Cama king 2.0 × 2.0: colchón a 58 cm, cabecera, almohadas y pie de cama. La cabecera queda en −Y."""
    m = P.inicio()
    P.caja(-1.05, 1.05, -1.05, 1.05, 0.06, 0.30, "madera_oscura")
    P.caja(-1.0, 1.0, -1.0, 1.0, 0.30, 0.58, "tela_blanca")
    P.caja(-1.02, 1.02, -0.2, 1.02, 0.50, 0.61, "lino")
    P.caja(-1.02, 1.02, 0.55, 1.03, 0.58, 0.63, "tela_turquesa")
    P.caja(-1.5, 1.5, -1.17, -1.05, 0.0, 1.35, "teca")
    for sx in (-0.52, 0.52):
        P.caja(sx - 0.38, sx + 0.38, -0.98, -0.55, 0.58, 0.74, "tela_blanca", rx=math.radians(-18))
        P.caja(sx - 0.26, sx + 0.26, -0.62, -0.38, 0.60, 0.74, "tela_arena", rx=math.radians(-25))
    for sx in (-1.38, 1.38):
        P.caja(sx - 0.25, sx + 0.25, -1.0, -0.55, 0.0, 0.5, "madera_oscura")
        P.cilindro(sx, -0.78, 0.5, 0.74, 0.035, "bronce", seg=8)
        P.cilindro(sx, -0.78, 0.74, 0.98, 0.15, "pantalla_luz", seg=12, r2=0.11)
    P.caja(-0.8, 0.8, 1.12, 1.55, 0.0, 0.42, "lino")
    P.mueve_desde(m, (x, y, z), rz)


def farol(P, x=0, y=0, z=0, alto=3.2):
    """Farol de camino: poste oscuro con linterna cálida."""
    P.cilindro(x, y, z, z + alto, 0.045, "negro", seg=8)
    P.caja(x - 0.13, x + 0.13, y - 0.13, y + 0.13, z + alto, z + alto + 0.34, "luz_farol")
    P.caja(x - 0.17, x + 0.17, y - 0.17, y + 0.17, z + alto + 0.34, z + alto + 0.40, "negro")
    P.caja(x - 0.15, x + 0.15, y - 0.15, y + 0.15, z + alto - 0.04, z + alto, "negro")


def brasero(P, x=0, y=0, z=0, r=0.6):
    """Fogatero de piedra con fuego."""
    P.cilindro(x, y, z, z + 0.42, r, "concreto", seg=16)
    P.cilindro(x, y, z + 0.42, z + 0.44, r * 0.78, "negro", seg=16)
    P.esfera(x, y, z + 0.52, r * 0.42, "luz_fuego", sz=1.1, sub=1)
