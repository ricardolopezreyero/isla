# RLR · Isla La Encantada — Ricardo López Reyero
# El «kit» de construcción: obra repetible (podio con alberca, cristal, baranda, techo de paja, forros de luz)
# y mobiliario de diseño a medida real (camastro 2.0 × 0.7, cama king 2.0 × 2.0 con colchón a 58 cm, mesa a 74 cm,
# asiento a 42–45 cm, puerta de 2.3 m). Cada mueble declara sus «anclas» (asiento, luz, espejo, apagador) para que
# otras capas sienten gente, pongan espejos con reflejo real y enciendan luces con los apagadores.
# Marco local de todos los modelos: +Y = frente (hacia la vista), +X = derecha, Z = arriba, metros.
# Los muebles se arman en el origen viendo hacia +Y y se llevan a su sitio con (x, y, z, rz).
import math

_RLR = "Ricardo López Reyero"
PI = math.pi
G = math.radians


def frente(P, x0, x1, y, z0, z1, mat, uv=False):
    """Rectángulo vertical que ve hacia +Y."""
    return P.quad((x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1), mat, uv=uv)


def atras(P, x0, x1, y, z0, z1, mat, uv=False):
    """Rectángulo vertical que ve hacia −Y."""
    return P.quad((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), mat, uv=uv)


def derecha(P, x, y0, y1, z0, z1, mat, uv=False):
    """Rectángulo vertical que ve hacia +X."""
    return P.quad((x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1), mat, uv=uv)


def izquierda(P, x, y0, y1, z0, z1, mat, uv=False):
    """Rectángulo vertical que ve hacia −X."""
    return P.quad((x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1), mat, uv=uv)


def tubo(P, x, y, z0, z1, r, mat, seg=24, dentro=True, r2=None, sy=1.0):
    """Pared cilíndrica de una sola cara y sombreado suave: `dentro` = se ve desde adentro (jacuzzis, tinas, pozos)."""
    r2 = r if r2 is None else r2
    mi = P._mi(mat)
    a0 = [P.bm.verts.new((x + r * math.cos(2 * PI * i / seg), y + sy * r * math.sin(2 * PI * i / seg), z0)) for i in range(seg)]
    a1 = [P.bm.verts.new((x + r2 * math.cos(2 * PI * i / seg), y + sy * r2 * math.sin(2 * PI * i / seg), z1)) for i in range(seg)]
    P._anota(a0 + a1)
    for i in range(seg):
        j = (i + 1) % seg
        f = P.bm.faces.new((a0[j], a0[i], a1[i], a1[j]) if dentro else (a0[i], a0[j], a1[j], a1[i]))
        f.material_index = mi
        f.smooth = True
        f[P._fija] = 1


def corona(P, x, y, z, r0, r1, mat, seg=24, sy=1.0):
    """Anillo horizontal (brocal) viendo hacia arriba, entre los radios r0 < r1."""
    for i in range(seg):
        a, b = 2 * PI * i / seg, 2 * PI * (i + 1) / seg
        P.quad((x + r0 * math.cos(a), y + sy * r0 * math.sin(a), z), (x + r1 * math.cos(a), y + sy * r1 * math.sin(a), z),
               (x + r1 * math.cos(b), y + sy * r1 * math.sin(b), z), (x + r0 * math.cos(b), y + sy * r0 * math.sin(b), z), mat)


# ── Obra ────────────────────────────────────────────────────────────────────────────────────
def marco(P, X0, X1, Y0, Y1, x0, x1, y0, y1, z0, z1, mat):
    """Losa X0..X1 × Y0..Y1 con un hueco rectangular x0..x1 × y0..y1 (el hueco puede tocar un borde)."""
    for a, b, c, d in ((X0, X1, Y0, y0), (X0, X1, y1, Y1), (X0, x0, y0, y1), (x1, X1, y0, y1)):
        if b - a > 0.01 and d - c > 0.01:
            P.caja(a, b, c, d, z0, z1, mat)


def alberca(P, x0, x1, y0, y1, z, prof=1.35, luz=True, agua="agua_alberca"):
    """Vaso de alberca con mosaico, espejo de agua al ras y luces sumergidas en los cuatro lados."""
    g = 0.25
    P.caja(x0 - g, x1 + g, y0 - g, y1 + g, z - prof - 0.25, z - prof, "mosaico")
    P.caja(x0 - g, x0, y0 - g, y1 + g, z - prof, z - 0.02, "mosaico")
    P.caja(x1, x1 + g, y0 - g, y1 + g, z - prof, z - 0.02, "mosaico")
    P.caja(x0, x1, y0 - g, y0, z - prof, z - 0.02, "mosaico")
    P.caja(x0, x1, y1, y1 + g, z - prof, z - 0.02, "mosaico")
    P.cara([(x0, y0, z - 0.05), (x1, y0, z - 0.05), (x1, y1, z - 0.05), (x0, y1, z - 0.05)], agua)
    if luz:
        n = max(2, int((x1 - x0) / 4))
        for i in range(n):
            x = x0 + (i + 0.5) * (x1 - x0) / n
            P.panel(x, y0 + 0.012, z - 0.78, z - 0.52, 0.34, "luz_alberca", rz=0)
            P.panel(x, y1 - 0.012, z - 0.78, z - 0.52, 0.34, "luz_alberca", rz=PI)


def podio(P, X0, X1, Y0, Y1, z, hueco=None, fondo=-3.0, piso="travertino", lados="piedra_muro", vuelo=0.12):
    """Plataforma: cuerpo de piedra hasta `fondo` y piso encima; con hueco para la alberca."""
    h = hueco or (X0, X0, Y0, Y0)
    marco(P, X0, X1, Y0, Y1, h[0] - 0.25, h[1] + 0.25, h[2] - 0.25, h[3] + 0.25, fondo, z - 0.12, lados)
    marco(P, X0 - vuelo, X1 + vuelo, Y0 - vuelo, Y1 + vuelo, h[0], h[1], h[2], h[3], z - 0.12, z, piso)
    if hueco:
        P.caja(h[0] - 0.25, h[1] + 0.25, h[2] - 0.25, h[3] + 0.25, fondo, z - 1.7, lados)


def cristal(P, D, a0, a1, fijo, z0, z1, eje="x", paso=2.4, marco_mat="bronce_oscuro"):
    """Muro de cristal de piso a techo a lo largo de `eje`, con montantes delgados (en D, la pieza de detalle)."""
    if eje == "x":
        P.caja(a0, a1, fijo - 0.015, fijo + 0.015, z0, z1, "vidrio")
    else:
        P.caja(fijo - 0.015, fijo + 0.015, a0, a1, z0, z1, "vidrio")
    n = max(1, round((a1 - a0) / paso))
    for i in range(n + 1):
        a = a0 + i * (a1 - a0) / n
        if eje == "x":
            D.caja(a - 0.03, a + 0.03, fijo - 0.045, fijo + 0.045, z0, z1, marco_mat, sin="zZ")
        else:
            D.caja(fijo - 0.045, fijo + 0.045, a - 0.03, a + 0.03, z0, z1, marco_mat, sin="zZ")
    for zz in (z0 + 0.03, z1 - 0.03):
        if eje == "x":
            D.caja(a0, a1, fijo - 0.045, fijo + 0.045, zz - 0.03, zz + 0.03, marco_mat, sin="xX")
        else:
            D.caja(fijo - 0.045, fijo + 0.045, a0, a1, zz - 0.03, zz + 0.03, marco_mat, sin="yY")


def baranda(P, a0, a1, fijo, z, eje="x", alto=1.05):
    """Baranda de cristal con pasamanos de madera."""
    if eje == "x":
        P.caja(a0, a1, fijo - 0.01, fijo + 0.01, z + 0.04, z + alto, "vidrio_baranda")
        P.caja(a0, a1, fijo - 0.03, fijo + 0.03, z + alto, z + alto + 0.04, "teca")
    else:
        P.caja(fijo - 0.01, fijo + 0.01, a0, a1, z + 0.04, z + alto, "vidrio_baranda")
        P.caja(fijo - 0.03, fijo + 0.03, a0, a1, z + alto, z + alto + 0.04, "teca")


def celosia(P, a0, a1, fijo, z0, z1, eje="x", paso=0.14, mat="teca"):
    """Celosía de listones verticales de madera (geometría real: para pocas piezas vistas de cerca)."""
    n = int((a1 - a0) / paso)
    for i in range(n + 1):
        a = a0 + i * (a1 - a0) / max(n, 1)
        if eje == "x":
            P.caja(a - 0.025, a + 0.025, fijo - 0.04, fijo + 0.04, z0, z1, mat, sin="zZ")
        else:
            P.caja(fijo - 0.04, fijo + 0.04, a - 0.025, a + 0.025, z0, z1, mat, sin="zZ")


def celosia_plana(P, a0, a1, fijo, z0, z1, eje="x", mat="celosia"):
    """Celosía de madera como una sola lámina calada (textura con huecos): 4 triángulos por las dos caras."""
    if eje == "x":
        P.quad((a0, fijo, z0), (a1, fijo, z0), (a1, fijo, z1), (a0, fijo, z1), mat)
    else:
        P.quad((fijo, a0, z0), (fijo, a1, z0), (fijo, a1, z1), (fijo, a0, z1), mat)


def plafon(P, x0, x1, y0, y1, z, margen=0.6, mat="luz_calida"):
    """Plafón luminoso cálido (2700 K) pegado al techo: de noche enciende el interior."""
    P.caja(x0 + margen, x1 - margen, y0 + margen, y1 - margen, z - 0.03, z - 0.01, mat)


def cielo_raso(P, x0, x1, y0, y1, z, cajillo=0.45, zona=None, luz=True, baja=0.14):
    """Plafón de interior con cajillo perimetral de luz indirecta: una franja baja junto a los muros y, en su canto
    interior, el hilo de luz que baña el plafón central. 18 triángulos."""
    c = cajillo
    P.piso(x0 + c, x1 - c, y0 + c, y1 - c, z - 0.012, "plafon", abajo=True)
    for a, b, d, e in ((x0, x1, y0, y0 + c), (x0, x1, y1 - c, y1), (x0, x0 + c, y0 + c, y1 - c), (x1 - c, x1, y0 + c, y1 - c)):
        P.piso(a, b, d, e, z - baja, "plafon", abajo=True)
    frente(P, x0 + c, x1 - c, y0 + c, z - baja, z - 0.012, "luz_indirecta"); atras(P, x0 + c, x1 - c, y1 - c, z - baja, z - 0.012, "luz_indirecta")
    derecha(P, x0 + c, y0 + c, y1 - c, z - baja, z - 0.012, "luz_indirecta"); izquierda(P, x1 - c, y0 + c, y1 - c, z - baja, z - 0.012, "luz_indirecta")
    if luz:
        P.ancla("luz", (x0 + x1) / 2, (y0 + y1) / 2, z - 0.35, zona=zona or "sala", tipo="indirecta")


def forro(P, a0, a1, fijo, z0, z1, eje="x", cara=1, mat="interior", zocalo=False):
    """Forro interior de un muro (una sola cara, 2 triángulos): estuco cálido que de noche recoge la luz del cuarto.
    cara = +1 si el forro ve hacia +Y (eje x) o hacia +X (eje y). `zocalo` le pone un hilo de luz indirecta al pie."""
    f = {("x", 1): frente, ("x", -1): atras, ("y", 1): derecha, ("y", -1): izquierda}[(eje, 1 if cara > 0 else -1)]
    if eje == "x":
        f(P, a0, a1, fijo + 0.012 * cara, z0, z1, mat)
        if zocalo:
            f(P, a0, a1, fijo + 0.02 * cara, z0 + 0.02, z0 + 0.07, "luz_indirecta")
    else:
        f(P, fijo + 0.012 * cara, a0, a1, z0, z1, mat)
        if zocalo:
            f(P, fijo + 0.02 * cara, a0, a1, z0 + 0.02, z0 + 0.07, "luz_indirecta")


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
            P.caja(x - 0.09, x + 0.09, y - 0.09, y + 0.09, z0, z1, mat, sin="zZ")
    P.caja(x0, x1, y0, y0 + 0.14, z1, z1 + 0.22, mat)
    P.caja(x0, x1, y1 - 0.14, y1, z1, z1 + 0.22, mat)
    n = int((x1 - x0) / paso)
    for i in range(n + 1):
        x = x0 + i * (x1 - x0) / n
        P.caja(x - 0.035, x + 0.035, y0 - 0.3, y1 + 0.3, z1 + 0.22, z1 + 0.36, mat, sin="z")


def escalones(P, x0, x1, y_alto, z_alto, n, dir_y=-1, huella=0.34, peralte=0.15, mat="travertino", fondo=2.0):
    """Escalinata que baja desde (y_alto, z_alto) en la dirección dir_y."""
    for i in range(n):
        ya = y_alto + dir_y * i * huella
        yb = y_alto + dir_y * (i + 1) * huella
        P.caja(x0, x1, ya, yb, z_alto - (i + 1) * peralte - fondo, z_alto - (i + 1) * peralte, mat)


def mata(P, x, y, z, r=0.4, mat="hoja", alto=0.85):
    """Mata redonda de follaje (20 triángulos)."""
    P.esfera(x, y, z + r * alto * 0.7, r, mat, sz=alto, sub=1)


def jardinera(P, x0, x1, y0, y1, z, alto=0.5, planta="hoja", cuelga=0.0, obra="estuco", y_cuelga=None):
    """Jardinera de obra con matas; `cuelga` > 0 deja caer una cortina de buganvilia por el frente (+Y),
    pegada a la jardinera o en `y_cuelga` (p. ej. por fuera del canto de la losa)."""
    P.caja(x0, x1, y0, y1, z, z + alto, obra, sin="z")
    P.piso(x0 + 0.06, x1 - 0.06, y0 + 0.06, y1 - 0.06, z + alto - 0.03, "tierra")
    n = max(1, int((x1 - x0) / 0.75))
    for i in range(n):
        x = x0 + (i + 0.5) * (x1 - x0) / n
        k = 0.8 + 0.4 * ((i * 37) % 10) / 10
        mata(P, x, (y0 + y1) / 2 + 0.06 * ((i * 13) % 3 - 1), z + alto - 0.08, 0.40 * k, planta)
    if cuelga > 0:
        n = max(1, round((x1 - x0) / 1.7))
        frente(P, x0, x1, y1 + 0.03 if y_cuelga is None else y_cuelga, z + alto + 0.12 - cuelga, z + alto + 0.12, "enredadera", uv=[(0, 0), (n, 0), (n, 1), (0, 1)])


def maceta(P, x=0, y=0, z=0, r=0.22, alto=0.45, planta="planta", h=1.1, mat="barro"):
    """Maceta de barro con planta tropical (dos láminas cruzadas con hojas pintadas)."""
    P.cilindro(x, y, z, z + alto, r * 0.72, mat, seg=8, r2=r, tapas=False)
    P.disco(x, y, z + alto - 0.03, r * 0.94, "tierra", seg=8)
    w = h * 0.42
    for a in (0.3, 0.3 + PI / 2):
        dx, dy = math.cos(a) * w, math.sin(a) * w
        P.quad((x - dx, y - dy, z + alto - 0.05), (x + dx, y + dy, z + alto - 0.05), (x + dx, y + dy, z + alto - 0.05 + h), (x - dx, y - dy, z + alto - 0.05 + h), planta, uv=True)


def florero(P, x=0, y=0, z=0, h=0.5, flores="flores", mat="ceramica"):
    """Florero de cerámica con ramo (orquídeas / flores tropicales)."""
    P.cilindro(x, y, z, z + h * 0.45, h * 0.11, mat, seg=6, r2=h * 0.07, tapas=False)
    w = h * 0.42
    for a in (0.5, 0.5 + PI / 2):
        dx, dy = math.cos(a) * w, math.sin(a) * w
        P.quad((x - dx, y - dy, z + h * 0.36), (x + dx, y + dy, z + h * 0.36), (x + dx, y + dy, z + h * 1.25), (x - dx, y - dy, z + h * 1.25), flores, uv=True)


# ── Lámparas ────────────────────────────────────────────────────────────────────────────────
def lampara_mesa(P, x=0, y=0, z=0, zona=None, alto=0.46, ancla=True):
    P.cilindro(x, y, z, z + alto * 0.55, 0.035, "bronce", seg=6, r2=0.02, tapas=False)
    P.cilindro(x, y, z + alto * 0.5, z + alto, 0.15, "pantalla_luz", seg=8, r2=0.11, tapas=False)
    if ancla:
        P.ancla("luz", x, y, z + alto * 0.8, zona=zona or "sala", tipo="lampara")


def lampara_pie(P, x=0, y=0, z=0, zona=None, alto=1.6):
    P.cilindro(x, y, z, z + 0.03, 0.15, "bronce", seg=8)
    P.cilindro(x, y, z, z + alto - 0.3, 0.014, "bronce", seg=5, tapas=False)
    P.cilindro(x, y, z + alto - 0.34, z + alto, 0.21, "pantalla_luz", seg=10, r2=0.16, tapas=False)
    P.ancla("luz", x, y, z + alto - 0.15, zona=zona or "sala", tipo="lampara")


def lampara_colgante(P, x=0, y=0, z=0, cuelga=1.0, r=0.3, mat="ratan", zona=None, ancla=True):
    """Lámpara colgante de ratán tejido: `z` es el techo; la pantalla queda `cuelga` metros abajo."""
    zl = z - cuelga
    P.caja(x - 0.006, x + 0.006, y - 0.006, y + 0.006, zl + r * 0.8, z, "negro", sin="zZ")
    P.cilindro(x, y, zl, zl + r * 0.9, r, mat, seg=8, r2=r * 0.35, tapas=False)
    P.disco(x, y, zl + r * 0.3, r * 0.6, "luz_foco", seg=6)
    if ancla:
        P.ancla("luz", x, y, zl, zona=zona or "sala", tipo="colgante")


def linterna(P, x=0, y=0, z=0, alto=0.5):
    """Linterna de piso con vela (terrazas y andadores)."""
    a = alto * 0.28
    P.caja(x - a, x + a, y - a, y + a, z, z + alto * 0.8, "linterna", sin="zZ")
    P.caja(x - a * 1.12, x + a * 1.12, y - a * 1.12, y + a * 1.12, z + alto * 0.8, z + alto * 0.86, "negro", sin="z")
    P.caja(x - a * 0.3, x + a * 0.3, y - 0.008, y + 0.008, z + alto * 0.86, z + alto, "negro", sin="zZ")


def farol(P, x=0, y=0, z=0, alto=3.2):
    """Farol de camino: poste oscuro con linterna cálida."""
    P.cilindro(x, y, z, z + alto, 0.045, "negro", seg=8)
    P.caja(x - 0.13, x + 0.13, y - 0.13, y + 0.13, z + alto, z + alto + 0.34, "luz_farol")
    P.caja(x - 0.17, x + 0.17, y - 0.17, y + 0.17, z + alto + 0.34, z + alto + 0.40, "negro")
    P.caja(x - 0.15, x + 0.15, y - 0.15, y + 0.15, z + alto - 0.04, z + alto, "negro")


def llama(P, x, y, z, alto=0.6):
    """Fuego: dos láminas cruzadas con la llama pintada (parpadea de noche)."""
    w = alto * 0.42
    for a in (0.4, 0.4 + PI / 2):
        dx, dy = math.cos(a) * w, math.sin(a) * w
        P.quad((x - dx, y - dy, z), (x + dx, y + dy, z), (x + dx, y + dy, z + alto), (x - dx, y - dy, z + alto), "luz_fuego", uv=True)


def brasero(P, x=0, y=0, z=0, r=0.6):
    """Fogatero de piedra con fuego."""
    P.cilindro(x, y, z, z + 0.42, r, "piedra_oscura", seg=14)
    P.cilindro(x, y, z + 0.42, z + 0.44, r * 0.78, "negro", seg=14)
    llama(P, x, y, z + 0.43, alto=r * 1.25)
    P.ancla("luz", x, y, z + 0.8, zona="fuego", tipo="fuego")


def apagador(P, x, y, z, rz=0.0, zona="sala"):
    """Placa de apagador en el muro (a 1.15 m del piso); rz = hacia dónde ve. Otra capa la hace clicable."""
    P.panel(x, y, z + 1.09, z + 1.21, 0.085, "apagador", rz=rz, uv=True, sep=0.006)
    P.ancla("apagador", x, y, z + 1.15, rz=rz, zona=zona)


def espejo(P, x, y, z0, z1, ancho, rz=0.0, marco_mat="bronce", luz=False):
    """Espejo de muro con marco delgado; (x, y) = punto del muro, rz = hacia dónde ve. Declara su ancla
    (centro de la luna, ancho y alto) para que otra capa le ponga reflejo real."""
    g = P.inicio()
    m, h = 0.03, ancho / 2
    P.caja(-h - m, h + m, 0.0, 0.025, z0 - m, z1 + m, marco_mat, sin="y")
    frente(P, -h, h, 0.028, z0, z1, "espejo")
    if luz:
        for s in (-1, 1):
            frente(P, s * (h + m + 0.035) - 0.02, s * (h + m + 0.035) + 0.02, 0.01, z0, z1, "luz_indirecta")
    P.ancla("espejo", 0, 0.03, (z0 + z1) / 2, rz=0, ancho=round(ancho, 2), alto=round(z1 - z0, 2))
    P.mueve_desde(g, (x, y, 0), rz)


def cuadro(P, x, y, z0, z1, ancho, rz=0.0, arte="arte_mar", marco_mat="madera_oscura"):
    """Cuadro enmarcado colgado en el muro; (x, y) = punto del muro, rz = hacia dónde ve."""
    g = P.inicio()
    m, h = 0.035, ancho / 2
    P.caja(-h - m, h + m, 0.0, 0.035, z0 - m, z1 + m, marco_mat, sin="y")
    frente(P, -h, h, 0.038, z0, z1, arte, uv=True)
    P.mueve_desde(g, (x, y, 0), rz)


def tv(P, x, y, z, rz=0.0, ancho=1.45, consola=2.0, zona=None):
    """Pantalla en el muro con el océano puesto (material «pantalla_mar») y consola flotante debajo."""
    g = P.inicio()
    alto = ancho * 9 / 16
    zc = 1.05
    P.caja(-ancho / 2 - 0.015, ancho / 2 + 0.015, 0.0, 0.04, zc - 0.015, zc + alto + 0.015, "negro", sin="y")
    frente(P, -ancho / 2, ancho / 2, 0.043, zc, zc + alto, "pantalla_mar", uv=True)
    if consola:
        P.caja(-consola / 2, consola / 2, 0.0, 0.42, 0.28, 0.62, "nogal", sin="y")
        P.piso(-consola / 2 + 0.05, consola / 2 - 0.05, 0.02, 0.38, 0.27, "luz_indirecta", abajo=True)
    P.mueve_desde(g, (x, y, z), rz)


def cortina(P, a0, a1, fijo, z0, z1, eje="x", mat="cortina", pliegues=None, fondo=0.07):
    """Cortina con caída: una cinta en zigzag (2 triángulos por pliegue) colgada de `z1` a `z0`."""
    n = pliegues or max(3, round(abs(a1 - a0) / 0.14))
    for i in range(n):
        ta, tb = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        da, db = (fondo if i % 2 else -fondo), (-fondo if i % 2 else fondo)
        if eje == "x":
            P.quad((ta, fijo + da, z0), (tb, fijo + db, z0), (tb, fijo + db, z1), (ta, fijo + da, z1), mat)
        else:
            P.quad((fijo + da, ta, z0), (fijo + db, tb, z0), (fijo + db, tb, z1), (fijo + da, ta, z1), mat)


def tapete(P, x0, x1, y0, y1, z, mat="tapete"):
    P.piso(x0, x1, y0, y1, z + 0.012, mat, uv=True)


def puerta(P, x, y, z, ancho=1.0, alto=2.3, rz=0.0, abre=G(82), mat="nogal"):
    """Hoja de puerta con su bisagra en (x, y); cerrada corre hacia +X local; `abre` la gira hacia +Y."""
    g = P.inicio()
    P.caja(0.0, ancho, -0.022, 0.022, 0.01, alto, mat)
    P.caja(ancho - 0.13, ancho - 0.09, -0.05, 0.05, 0.98, 1.10, "bronce", sin="zZ")
    P.mueve_desde(g, (x, y, z), rz + abre)


# ── Mobiliario de interior ──────────────────────────────────────────────────────────────────
def cama_king(P, x=0, y=0, z=0, rz=0.0, acento="tela_turquesa", zona=None, banco=True, lamparas="mesa", cabecera=3.4, madera="nogal", cojin=True, ligera=False):
    """Cama king 2.0 × 2.0 sobre plataforma flotante con luz debajo: colchón a 58 cm, edredón con doblez, cuatro
    almohadas y cojín, cabecera tapizada con luz indirecta detrás, burós con lámpara y banco al pie.
    La cabecera queda en −Y (quien se acuesta ve hacia +Y)."""
    m = P.inicio()
    zona = zona or "recamara"
    if not ligera:
        P.caja(-0.86, 0.86, -0.9, 0.92, 0.0, 0.13, "madera_oscura", sin="zZ")
    P.caja(-0.88, 0.88, -0.92, 0.94, 0.0 if ligera else 0.085, 0.13 if ligera else 0.115, "luz_indirecta", sin="zZ")
    P.caja(-1.09, 1.09, -1.04, 1.13, 0.13, 0.30, madera, sin="z")
    P.caja(-1.0, 1.0, -1.0, 1.03, 0.30, 0.56, "tela_blanca", sin="z")
    P.caja(-1.03, 1.03, -0.32, 1.06, 0.42, 0.62, "sabana", sin="z")
    P.caja(-1.035, 1.035, -0.50, -0.28, 0.50, 0.645, "lino", sin="z")
    P.caja(-1.04, 1.04, 0.46, 0.96, 0.52, 0.635, acento, sin="z")
    for sx in (-0.5, 0.5):
        P.caja(sx - 0.43, sx + 0.43, -1.0, -0.80, 0.56, 1.04, "tela_blanca", rx=G(-13), sin="z", suave=True)
        P.caja(sx - 0.37, sx + 0.37, -0.82, -0.56, 0.56, 0.76, "lino", rx=G(-20), sin="z", suave=True)
    if cojin:
        P.caja(-0.26, 0.26, -0.60, -0.48, 0.58, 0.90, acento, rx=G(-22), sin="z", suave=True)
    # Cabecera: tablero de madera, dos paños tapizados y un hilo de luz arriba y a los lados
    h = cabecera / 2
    P.caja(-h, h, -1.17, -1.09, 0.0, 1.50, madera, sin="yz")
    for sx in (-0.52, 0.52):
        P.caja(sx - 0.5, sx + 0.5, -1.09, -1.03, 0.42, 1.36, "capitone", sin="yz")
    P.caja(-h - 0.035, h + 0.035, -1.19, -1.14, 0.0, 1.535, "luz_indirecta", sin="yz")
    for sx in (-1, 1):
        bx = sx * (1.09 + 0.30)
        P.caja(bx - 0.27, bx + 0.27, -1.09, -0.62, 0.24, 0.50, madera, sin="y")
        frente(P, bx - 0.25, bx + 0.25, -0.615, 0.365, 0.375, "negro")
        if ligera:                               # arbotante de pantalla sobre el buró
            P.caja(bx - 0.09, bx + 0.09, -1.09, -0.93, 0.92, 1.16, "pantalla_luz", sin="y")
        elif lamparas == "mesa":                 # una sola ancla de luz por cama: dos lámparas a 2 m queman el cuarto
            lampara_mesa(P, bx, -0.86, 0.50, zona=zona, ancla=sx < 0)
        else:
            lampara_colgante(P, bx, -0.86, 2.75, cuelga=1.55, r=0.17, zona=zona, ancla=sx < 0)
    if banco:
        P.caja(-0.78, 0.78, 1.26, 1.68, 0.17, 0.44, "capitone", sin="z", suave=True)
        P.caja(-0.70, 0.70, 1.32, 1.62, 0.0, 0.17, "madera_oscura", sin="zZ")
        P.ancla("asiento", 0, 1.50, 0.44, rz=0, tipo="banco")
    P.ancla("asiento", -0.5, 0.15, 0.62, rz=0, tipo="cama")
    P.ancla("asiento", 0.5, 0.15, 0.62, rz=0, tipo="cama")
    P.mueve_desde(m, (x, y, z), rz)


def sofa(P, x=0, y=0, z=0, largo=2.4, rz=0.0, tela="lino", base="nogal", cojines=("tela_arena", "tela_turquesa"), fondo=0.95, asientos=True, corrido=False):
    """Sofá de diseño con frente hacia +Y: zócalo de madera remetido, asiento a 42 cm, cojines sueltos y brazos bajos."""
    m = P.inicio()
    h, f = largo / 2, fondo / 2
    P.caja(-h + 0.06, h - 0.06, -f + 0.06, f - 0.08, 0.0, 0.12, base, sin="zZ")
    P.caja(-h, h, -f, f, 0.12, 0.26, tela, sin="z")
    n = max(1, round((largo - 0.4) / 0.85))
    w = (largo - 0.40) / n
    if corrido:                                   # un solo cojín de asiento y uno de respaldo (habitaciones del hotel)
        P.caja(-h + 0.21, h - 0.21, -f + 0.22, f + 0.02, 0.26, 0.43, tela, sin="zxX")
        P.caja(-h + 0.22, h - 0.22, -f + 0.20, -f + 0.42, 0.42, 0.84, tela, rx=G(-10), sin="z")
    for i in range(n):
        cx = -h + 0.20 + (i + 0.5) * w
        if corrido:
            if asientos:
                P.ancla("asiento", cx, 0.12, 0.43, rz=0, tipo="sofa")
            continue
        P.caja(cx - w / 2 + 0.01, cx + w / 2 - 0.01, -f + 0.22, f + 0.02, 0.26, 0.43, tela, sin="z", suave=True)
        P.caja(cx - w / 2 + 0.02, cx + w / 2 - 0.02, -f + 0.20, -f + 0.42, 0.42, 0.84, tela, rx=G(-10), sin="z", suave=True)
        if asientos:
            P.ancla("asiento", cx, 0.12, 0.43, rz=0, tipo="sofa")
    P.caja(-h, h, -f, -f + 0.22, 0.26, 0.74, tela, sin="z")
    for s in (-1, 1):
        P.caja(s * h, s * (h - 0.20), -f + 0.22, f, 0.26, 0.60, tela, sin="z")
    for i, c in enumerate(cojines):
        sx = (-1 if i % 2 == 0 else 1) * (h - 0.46 - 0.25 * (i // 2))
        P.caja(sx - 0.21, sx + 0.21, -f + 0.40, -f + 0.53, 0.45, 0.84, c, rx=G(-18), rz=G(8 if i % 2 else -8), sin="z", suave=True)
    P.mueve_desde(m, (x, y, z), rz)


def sillon(P, x=0, y=0, z=0, rz=0.0, tela="tela_arena", madera="nogal", ancla=True):
    """Sillón lounge de madera con cojines (asiento a 40 cm), frente hacia +Y."""
    m = P.inicio()
    for s in (-1, 1):
        P.caja(s * 0.36, s * 0.41, -0.40, 0.38, 0.0, 0.56, madera, sin="z")
    P.caja(-0.36, 0.36, -0.36, 0.36, 0.20, 0.27, madera, sin="xX")
    P.caja(-0.35, 0.35, -0.30, 0.38, 0.27, 0.41, tela, sin="z", suave=True)
    P.caja(-0.35, 0.35, -0.40, -0.27, 0.36, 0.86, tela, rx=G(-14), sin="z", suave=True)
    if ancla:
        P.ancla("asiento", 0, 0.06, 0.41, rz=0, tipo="silla")
    P.mueve_desde(m, (x, y, z), rz)


def puff(P, x=0, y=0, z=0, r=0.32, tela="tela_arena"):
    P.cilindro(x, y, z, z + 0.40, r, tela, seg=10)
    P.ancla("asiento", x, y, z + 0.40, rz=0, tipo="banco")


def mesa_centro(P, x=0, y=0, z=0, a=1.2, b=0.7, mat="nogal", decor=True):
    """Mesa de centro baja: cubierta gruesa sobre dos costados, con charola, libros y florero."""
    P.caja(x - a / 2, x + a / 2, y - b / 2, y + b / 2, z + 0.30, z + 0.37, mat)
    for sx in (-1, 1):
        P.caja(x + sx * (a / 2 - 0.10) - 0.03, x + sx * (a / 2 - 0.10) + 0.03, y - b / 2 + 0.06, y + b / 2 - 0.06, z, z + 0.30, mat, sin="zZ")
    if decor:
        P.caja(x - a * 0.36, x - a * 0.36 + 0.36, y - 0.13, y + 0.13, z + 0.37, z + 0.395, "bronce", sin="z")
        P.caja(x + a * 0.10, x + a * 0.10 + 0.24, y - 0.09, y + 0.08, z + 0.37, z + 0.42, "tela_arena", sin="z")
        florero(P, x - a * 0.36 + 0.18, y, z + 0.395, h=0.30)


def mesa_lateral(P, x=0, y=0, z=0, r=0.23, alto=0.5, mat="nogal"):
    P.caja(x - r, x + r, y - r, y + r, z + alto - 0.04, z + alto, mat)
    P.caja(x - 0.03, x + 0.03, y - 0.03, y + 0.03, z, z + alto - 0.04, "bronce", sin="zZ")
    P.caja(x - r * 0.7, x + r * 0.7, y - r * 0.7, y + r * 0.7, z, z + 0.02, "bronce", sin="z")


def silla(P, x=0, y=0, z=0, rz=0.0, mat="nogal", cojin="tela_blanca", ancla=True):
    """Silla de comedor con asiento tapizado a 45 cm; el respaldo queda en −Y (mira hacia +Y). 36 triángulos."""
    m = P.inicio()
    for sx, cara in ((-0.2, "X"), (0.2, "x")):                    # patas esbeltas (sin la cara que no se ve)
        P.caja(sx - 0.02, sx + 0.02, 0.17, 0.21, 0.0, 0.40, mat, sin="zZ" + cara)
        P.caja(sx - 0.02, sx + 0.02, -0.24, -0.20, 0.0, 0.62, mat, sin="zZ" + cara, rx=G(5), pivote=(0, -0.22, 0.40))
    P.caja(-0.23, 0.23, -0.22, 0.23, 0.39, 0.46, cojin, suave=True)
    P.caja(-0.23, 0.23, -0.26, -0.21, 0.55, 0.92, cojin, rx=G(9), pivote=(0, -0.23, 0.46))
    if ancla:
        P.ancla("asiento", 0, 0.02, 0.46, rz=0, tipo="silla")
    P.mueve_desde(m, (x, y, z), rz)


def taburete(P, x=0, y=0, z=0, alto=0.76, mat="teca", rz=0.0):
    """Banco alto de barra: asiento de madera sobre dos costados de bronce oscuro. 26 triángulos."""
    P.caja(x - 0.19, x + 0.19, y - 0.17, y + 0.17, z + alto - 0.06, z + alto, mat, sin="")
    for sx in (-0.15, 0.15):
        P.caja(x + sx - 0.012, x + sx + 0.012, y - 0.14, y + 0.14, z, z + alto - 0.06, "bronce_oscuro", sin="zZyY")
    P.caja(x - 0.15, x + 0.15, y + 0.11, y + 0.13, z + 0.24, z + 0.27, "bronce_oscuro", sin="xX")
    P.ancla("asiento", x, y, z + alto, rz=rz, tipo="banco")


def azar(x, y, k=0):
    """Número fijo entre 0 y 1 a partir de una posición: para variar (mesas servidas, tragos, botellas) sin que
    el resultado cambie de una corrida a otra."""
    v = math.sin(x * 12.9898 + y * 78.233 + k * 37.719) * 43758.5453
    return v - math.floor(v)


def conjunto(P, id_, x, y, z, rz=0.0, var=None, **datos):
    """Ancla de «conjunto»: ahí la capa de objetos (web/mundo/js/capa_objetos.js) coloca el arreglo de objetos chicos
    `id_` hecho por herramientas/objetos (mesa puesta, tramo de barra, toallas…). rz en radianes, como todo el kit;
    `var` fija la variante (A, B, C…): si se omite, la web elige una por posición."""
    P.ancla("conjunto", x, y, z, rz=rz, id=id_, var=var, **datos)


def servicio_mesa(P, x, y, z, r, angulos, estado="auto", mantel=True, giro=0.0, casual=False):
    """Viste una mesa redonda con objetos de verdad: un centro de mesa y un puesto por comensal (ver
    herramientas/objetos/conjuntos/mesa.py). `z` = altura de la cubierta; `angulos` = dónde se sienta cada quien
    (radianes desde +X). `estado`: 'puesta' (lista para recibir), 'servida' (con platillos y copas a medias),
    'cuenta' (postre, café y la cuenta) o 'auto' (reparto fijo por posición: casi todas puestas, algunas servidas)."""
    n = len(angulos)
    if estado == "auto":
        u = azar(x, y, 1)
        estado = "servida" if u < 0.27 else "cuenta" if u < 0.36 else "puesta"
    za = z + 0.0015
    a0 = angulos[0] if n else giro
    informal = casual or not mantel
    if estado == "puesta":
        centro, vc = ("centro_casual" if informal else "centro_lineal" if n <= 2 else "centro_mesa"), None
    elif estado == "servida":
        centro, vc = ("centro_casual" if informal else "centro_servido_dos" if n <= 2 else "centro_servido"), None
    else:
        centro, vc = "centro_cuenta", ("A" if n > 2 else "B")
    conjunto(P, centro, x, y, za, rz=a0 if n <= 2 or estado == "cuenta" else giro, var=vc)
    if estado == "servida" and n >= 2 and not informal and azar(x, y, 3) < 0.3:      # algunas mesas celebran: cubitera de pie al lado
        ac = angulos[0] + PI / n
        conjunto(P, "servicio_junto_mesa", x + (r + 0.5) * math.cos(ac), y + (r + 0.5) * math.sin(ac), z - 0.75)
    gala = n <= 2 and r >= 0.5 and not informal
    u = azar(x, y, 2)
    for a in angulos:
        px, py = x + (r - 0.215) * math.cos(a), y + (r - 0.215) * math.sin(a)
        if estado == "servida":                       # cada quien pidió lo suyo: la web reparte las variantes por posición
            id_, v = ("puesto_servido_casual" if informal else "puesto_servido"), None
        elif estado == "cuenta":
            id_, v = "puesto_postre", None
        elif informal:
            id_, v = "puesto_casual", "AB"[int(u * 2) % 2]
        elif gala:
            id_, v = "puesto_gala", "AB"[int(u * 2) % 2]
        else:                                         # toda la mesa con el mismo montaje; en mesas chicas, sin cubiertos de postre
            id_, v = "puesto_cena", ("ABC"[int(u * 3) % 3] if r >= 0.5 else "BC"[int(u * 2) % 2])
        conjunto(P, id_, px, py, za, rz=a + PI / 2, var=v)


def mesa_redonda(P, x=0, y=0, z=0, r=0.55, sillas=2, mantel=True, vela=True, giro=0.4, silla_mat="nogal", servicio="auto", puestos=None, casual=False):
    """Mesa a 75 cm con mantel de lino y sillas. Con `servicio` (por omisión) la mesa se viste con objetos reales por
    medio de anclas `conjunto` (puestos, centro, platillos); con servicio=None quedan sólo unos platos simbólicos.
    `puestos` = ángulos de los comensales cuando las sillas se ponen aparte (bancas corridas)."""
    P.cilindro(x, y, z, z + 0.72, 0.045, "negro", seg=6, tapas=False)
    if mantel:
        P.cilindro(x, y, z + 0.36, z + 0.75, r + 0.04, "tela_blanca", seg=20, r2=r, tapas=False)
        P.disco(x, y, z + 0.75, r, "tela_blanca", seg=20)
    else:
        P.cilindro(x, y, z + 0.70, z + 0.75, r, "nogal", seg=12)
        P.cilindro(x, y, z, z + 0.02, 0.24, "negro", seg=8)
    angulos = [2 * PI * i / sillas + giro for i in range(sillas)]
    for a in angulos:
        silla(P, x + (r + 0.30) * math.cos(a), y + (r + 0.30) * math.sin(a), z, rz=a + PI / 2, mat=silla_mat)
        if not servicio:
            P.disco(x + (r - 0.24) * math.cos(a), y + (r - 0.24) * math.sin(a), z + 0.757, 0.13, "ceramica", seg=8)
    if servicio:
        servicio_mesa(P, x, y, z + 0.75, r, list(puestos) if puestos is not None else angulos, estado=servicio, mantel=mantel, giro=giro, casual=casual)
    elif vela:
        P.cilindro(x, y, z + 0.75, z + 0.87, 0.04, "vidrio_baranda", seg=6, tapas=False)
        P.cilindro(x, y, z + 0.76, z + 0.83, 0.02, "luz_vela", seg=5, tapas=False)


def _gira(x, y, lx, ly, rz):
    return x + lx * math.cos(rz) - ly * math.sin(rz), y + lx * math.sin(rz) + ly * math.cos(rz)


def puestos_barra(P, cx, cy, z, r, angulos, id_="barra_puesto"):
    """Un puesto de barra frente a cada banco de una barra curva de centro (cx, cy): `r` = radio del canto del lado
    del cliente, `angulos` = dónde está cada banco. El cantinero queda hacia el centro."""
    for a in angulos:
        conjunto(P, id_, cx + r * math.cos(a), cy + r * math.sin(a), z, rz=a + PI / 2)


def estacion_meseros(P, x, y, z, rz=0.0, var=None):
    """Aparador de servicio de 1.5 × 0.5 m (el muro queda en −Y) con todo lo que el mesero necesita encima
    (ancla `conjunto` estacion_meseros: platos, servilletas, cubiertos, jarras, la pantalla de comandas)."""
    m = P.inicio()
    P.caja(-0.75, 0.75, 0.02, 0.5, 0.08, 0.88, "nogal", sin="z")
    P.caja(-0.78, 0.78, 0.0, 0.53, 0.88, 0.92, "marmol")
    P.caja(-0.7, 0.7, 0.05, 0.47, 0.0, 0.08, "negro", sin="zZ")
    for sx in (-0.375, 0.375):
        P.caja(sx - 0.012, sx + 0.012, 0.5, 0.515, 0.4, 0.6, "bronce", sin="y")
    P.mueve_desde(m, (x, y, z), rz)
    ax, ay = _gira(x, y, 0.0, 0.265, rz)
    conjunto(P, "estacion_meseros", ax, ay, z + 0.92, rz=rz, var=var)


def cocina_vista(P, x0, x1, y, z, fondo=2.35):
    """Cocina a la vista contra un muro (el muro en −Y, el salón en +Y): barra caliente de 0.78 m con campana,
    pasillo para los cocineros y barra de pase de 1.14 m de alto hacia el salón. Lo que hay encima (fuegos, plancha,
    comal, trompo, tablas, platos listos) son anclas `conjunto` cocina_* de la fábrica de objetos."""
    P.caja(x0, x1, y, y + 0.78, z, z + 0.88, "nogal", sin="zy")
    P.caja(x0 - 0.02, x1 + 0.02, y, y + 0.8, z + 0.88, z + 0.92, "marmol", sin="y")
    frente(P, x0, x1, y + 0.012, z + 0.92, z + 2.2, "marmol")
    P.caja(x0 + 0.2, x1 - 0.2, y, y + 0.9, z + 2.2, z + 2.75, "bronce_oscuro", sin="y")
    P.caja(x0 + 0.3, x1 - 0.3, y + 0.05, y + 0.85, z + 2.185, z + 2.2, "luz_indirecta", sin="yZ")
    yp = y + fondo
    P.caja(x0, x1, yp - 0.36, yp, z, z + 1.08, "piedra_muro", sin="z")
    P.caja(x0 - 0.03, x1 + 0.03, yp - 0.42, yp + 0.04, z + 1.08, z + 1.14, "nogal")
    orden = ("cocina_trompo", "cocina_fuegos", "cocina_plancha", "cocina_comal", "cocina_prep")
    n = max(1, int((x1 - x0) / 1.4))
    for j in range(n):
        conjunto(P, orden[j % len(orden)], x0 + (x1 - x0) * (j + 0.5) / n, y + 0.4, z + 0.92)
    m = max(1, int((x1 - x0) / 1.7))
    for j in range(m):
        conjunto(P, "cocina_pase", x0 + (x1 - x0) * (j + 0.5) / m, yp - 0.19, z + 1.14, var="ABC"[j % 3])
    P.ancla("luz", (x0 + x1) / 2, y + 0.5, z + 2.1, zona="cocina", tipo="indirecta")


def mesa_comedor(P, x=0, y=0, z=0, largo=2.6, ancho=1.05, rz=0.0, sillas=3, mat="nogal", cojin="tela_arena"):
    """Mesa de comedor de madera maciza (a 74 cm) con sillas a los dos lados, camino de mesa y floreros."""
    m = P.inicio()
    h = largo / 2
    P.caja(-h, h, -ancho / 2, ancho / 2, 0.68, 0.74, mat)
    for sx in (-1, 1):
        P.caja(sx * (h - 0.35) - 0.04, sx * (h - 0.35) + 0.04, -ancho / 2 + 0.12, ancho / 2 - 0.12, 0.0, 0.68, mat, sin="zZ")
    P.piso(-h + 0.25, h - 0.25, -0.16, 0.16, 0.745, "lino")
    florero(P, 0, 0, 0.745, h=0.34)
    for i in range(sillas):
        sx = -h + (i + 0.5) * largo / sillas
        silla(P, sx, -ancho / 2 - 0.22, 0, rz=0, mat=mat, cojin=cojin)
        silla(P, sx, ancho / 2 + 0.22, 0, rz=PI, mat=mat, cojin=cojin)
        for sy in (-1, 1):
            P.disco(sx, sy * (ancho / 2 - 0.2), 0.747, 0.13, "ceramica", seg=8)
    P.mueve_desde(m, (x, y, z), rz)


def escritorio(P, x=0, y=0, z=0, rz=0.0, largo=1.4, zona=None, mat="nogal", espejo_arriba=False, lampara=True):
    """Escritorio-tocador flotante con silla y lámpara; el usuario ve hacia −Y (el muro queda en −Y)."""
    m = P.inicio()
    h = largo / 2
    P.caja(-h, h, -0.02, 0.52, 0.68, 0.74, mat)
    P.caja(-h + 0.05, -h + 0.5, 0.0, 0.48, 0.50, 0.68, mat, sin="yZ")
    P.caja(h - 0.05, h, 0.0, 0.5, 0.0, 0.68, mat, sin="zZ")
    if lampara:
        lampara_mesa(P, -h + 0.22, 0.18, 0.74, zona=zona, alto=0.42)
        P.caja(h - 0.5, h - 0.24, 0.12, 0.30, 0.74, 0.77, "tela_arena", sin="z")
    silla(P, 0.12, 0.72, 0, rz=PI, mat=mat, cojin="tela_arena")
    P.mueve_desde(m, (x, y, z), rz)
    if espejo_arriba:
        espejo(P, x, y, z + 1.05, z + 1.85, largo * 0.55, rz=rz, luz=True)


def closet(P, x, y, z, largo=1.8, rz=0.0, alto=2.35, fondo=0.58, mat="nogal"):
    """Clóset de piso a techo con una hoja abierta que deja ver batas colgadas; el frente ve hacia +Y."""
    m = P.inicio()
    h = largo / 2
    P.caja(-h, h, -fondo, 0.0, 0.06, alto, mat, sin="yz")
    frente(P, -h, h, 0.004, 0.0, 0.06, "luz_indirecta")
    for i in range(1, 3):
        xx = -h + i * largo / 3
        frente(P, xx - 0.006, xx + 0.006, 0.004, 0.08, alto - 0.02, "negro")
    # tercio derecho abierto: nicho con luz y dos batas
    xa, xb = h - largo / 3 + 0.03, h - 0.03
    frente(P, xa, xb, 0.006, 0.10, alto - 0.05, "nicho", uv=True)
    P.mueve_desde(m, (x, y, z), rz)


def tocador_doble(P, x, y, z, rz=0.0, largo=2.0, zona="bano", espejo_alto=1.1, piedra="piedra_oscura", sencillo=False):
    """Lavabo doble: cubierta de piedra a 88 cm, mueble flotante de madera con luz debajo, dos ovalines de piedra
    con monomando y espejo de muro a muro iluminado por los costados. El muro queda en −Y."""
    m = P.inicio()
    h = largo / 2
    P.caja(-h, h, 0.0, 0.56, 0.80, 0.88, piedra, sin="y")
    P.caja(-h + 0.04, h - 0.04, 0.0, 0.52, 0.36, 0.80, "nogal", sin="yZ")
    P.piso(-h + 0.06, h - 0.06, 0.02, 0.50, 0.352, "luz_indirecta", abajo=True)
    for sx in (-1, 1):
        cx = sx * largo * 0.24
        if sencillo:
            P.caja(cx - 0.24, cx + 0.24, 0.12, 0.48, 0.88, 0.99, "ceramica", sin="z")
            P.caja(cx - 0.015, cx + 0.015, 0.04, 0.16, 0.88, 1.12, "bronce", sin="z", rx=G(-18))
            continue
        P.cilindro(cx, 0.30, 0.88, 1.0, 0.15, "ceramica", seg=8, r2=0.21, tapas=False)
        P.disco(cx, 0.30, 0.90, 0.15, "ceramica", seg=8)
        P.caja(cx - 0.015, cx + 0.015, 0.03, 0.06, 0.88, 1.13, "bronce", sin="z")
        P.caja(cx - 0.012, cx + 0.012, 0.06, 0.20, 1.10, 1.125, "bronce", sin="y")
    if not sencillo:
        P.caja(h - 0.30, h - 0.08, 0.08, 0.40, 0.88, 0.96, "tela_blanca", sin="z", suave=True)
    P.mueve_desde(m, (x, y, z), rz)
    espejo(P, x, y, z + 1.20, z + 1.20 + espejo_alto, largo - 0.16, rz=rz, luz=True)
    if not sencillo:
        P.ancla("luz", x - 0.4 * math.sin(rz), y + 0.4 * math.cos(rz), z + 2.2, zona=zona, tipo="indirecta")


def regadera(P, x, y, z, rz=0.0, ancho=1.3, fondo=1.5, alto=2.3):
    """Regadera de lluvia con cancel de cristal, plato de piedra y banca. Esquina del muro en (−ancho/2, 0); abre hacia +Y."""
    m = P.inicio()
    h = ancho / 2
    P.piso(-h, h, 0.0, fondo, 0.012, "piedra_oscura")
    P.quad((h, 0.0, 0.0), (h, fondo * 0.62, 0.0), (h, fondo * 0.62, alto), (h, 0.0, alto), "vidrio_baranda")
    P.quad((-h, fondo, 0.0), (h * 0.1, fondo, 0.0), (h * 0.1, fondo, alto), (-h, fondo, alto), "vidrio_baranda")
    P.caja(-0.02, 0.02, 0.0, 0.34, alto - 0.03, alto, "bronce", sin="y")
    P.caja(-0.17, 0.17, 0.20, 0.54, alto - 0.06, alto - 0.03, "bronce", sin="Z")
    P.caja(-h + 0.02, -h + 0.38, 0.08, 0.95, 0.40, 0.46, "teca", sin="x")
    P.mueve_desde(m, (x, y, z), rz)


def tina(P, x, y, z, rz=0.0, largo=1.75, ancho=0.82):
    """Tina exenta ovalada de piedra blanca, con agua, llave de piso y banquito con toallas."""
    m = P.inicio()
    k = largo / ancho
    tubo(P, 0, 0, 0.0, 0.58, ancho * 0.40, "ceramica", seg=12, dentro=False, r2=ancho * 0.5, sy=k)
    tubo(P, 0, 0, 0.14, 0.58, ancho * 0.36, "ceramica", seg=12, dentro=True, r2=ancho * 0.455, sy=k)
    corona(P, 0, 0, 0.58, ancho * 0.455, ancho * 0.5, "ceramica", seg=12, sy=k)
    P.disco(0, 0, 0.14, ancho * 0.36, "ceramica", seg=12, sy=k)
    P.disco(0, 0, 0.50, ancho * 0.44, "agua_tina", seg=12, sy=k)
    P.caja(ancho / 2 + 0.10, ancho / 2 + 0.13, -0.015, 0.015, 0.0, 0.92, "bronce", sin="z")
    P.caja(ancho / 2 - 0.08, ancho / 2 + 0.13, -0.012, 0.012, 0.90, 0.925, "bronce", sin="X")
    P.caja(ancho / 2 + 0.30, ancho / 2 + 0.62, -0.2, 0.2, 0.0, 0.44, "nogal", sin="z")
    P.caja(ancho / 2 + 0.33, ancho / 2 + 0.59, -0.15, 0.15, 0.44, 0.54, "tela_blanca", sin="z", suave=True)
    P.mueve_desde(m, (x, y, z), rz)


def wc(P, x, y, z, rz=0.0):
    """Sanitario suspendido; el muro queda en −Y."""
    m = P.inicio()
    P.caja(-0.19, 0.19, 0.0, 0.52, 0.12, 0.40, "ceramica", sin="y", suave=True)
    P.caja(-0.20, 0.20, 0.02, 0.54, 0.40, 0.43, "ceramica", sin="z")
    P.panel(0, 0.008, 0.92, 1.02, 0.24, "acero", rz=0)
    P.mueve_desde(m, (x, y, z), rz)


def cocina(P, x, y, z, rz=0.0, largo=5.0, alto=2.4, zona="cocina"):
    """Cocina de villa: muro de gabinetes de madera con nicho iluminado y barra-isla de mármol con bancos."""
    m = P.inicio()
    h = largo / 2
    P.caja(-h, h, 0.0, 0.60, 0.0, 0.90, "nogal", sin="yz")
    P.caja(-h, h, 0.0, 0.62, 0.90, 0.94, "marmol", sin="y")
    P.caja(-h, h, 0.0, 0.36, 1.50, alto, "nogal", sin="yZ")
    frente(P, -h, h, 0.01, 0.94, 1.50, "marmol")
    P.piso(-h + 0.05, h - 0.05, 0.03, 0.33, 1.495, "luz_indirecta", abajo=True)
    frente(P, -h, h, 0.605, 0.02, 0.08, "luz_indirecta")
    P.caja(-0.45, 0.45, 0.10, 0.52, 0.94, 0.955, "negro", sin="z")
    # Isla
    P.caja(-h + 0.5, h - 0.5, 1.75, 2.75, 0.0, 0.90, "marmol", sin="z")
    P.caja(-h + 0.42, h - 0.42, 1.68, 2.82, 0.90, 0.95, "marmol")
    for i in range(4):
        taburete(P, -h + 1.1 + i * (largo - 2.2) / 3, 3.15, 0, alto=0.68, mat="nogal", rz=PI)
    for i in range(3):
        lampara_colgante(P, -1.2 + i * 1.2, 2.25, alto + 0.6, cuelga=1.25, r=0.19, mat="laton", zona=zona, ancla=(i == 1))
    florero(P, -h + 1.0, 2.2, 0.95, h=0.42)
    P.caja(h - 1.5, h - 1.05, 2.0, 2.4, 0.95, 0.99, "nogal", sin="z")
    P.esfera(h - 1.28, 2.2, 1.0, 0.11, "fruta", sz=0.6, sub=1)
    P.mueve_desde(m, (x, y, z), rz)


def barra_botellas(P, x0, x1, y, z, niveles=3, rz=0.0, alto=0.42, reales=False):
    """Repisas de bar con botellas a contraluz. Por omisión, una lámina pintada por nivel sobre repisa iluminada;
    con reales=True las botellas son objetos de verdad: un ancla `repisa_botellas` por cada metro de repisa."""
    for k in range(niveles):
        zz = z + k * alto
        P.caja(x0, x1, y - 0.01, y + 0.24, zz - 0.035, zz, "nogal", sin="y")
        frente(P, x0, x1, y + 0.02, zz, zz + alto - 0.06, "luz_botellero")
        if reales:
            m = max(1, round(x1 - x0))
            for j in range(m):
                conjunto(P, "repisa_botellas", x0 + (x1 - x0) * (j + 0.5) / m, y + 0.125, zz, var="ABCDEFABDC"[(j * 3 + k * 5 + (j * k) % 3) % 10])
            continue
        n = max(1, round((x1 - x0) / 1.4))
        frente(P, x0, x1, y + 0.13, zz, zz + alto - 0.08, "botellas", uv=[(0, 0), (n, 0), (n, 1), (0, 1)])


# ── Mobiliario de exterior ──────────────────────────────────────────────────────────────────
def camastro(P, x=0, y=0, z=0, rz=0.0, cojin="tela_blanca", toalla=True, ancla=True):
    """Camastro de teca 2.0 × 0.7 m con respaldo reclinado, colchoneta gruesa y toalla enrollada (los pies en −Y)."""
    m = P.inicio()
    for lx in (-0.31, 0.31):
        P.caja(lx - 0.03, lx + 0.03, -0.98, 0.50, 0.22, 0.30, "teca", sin="")
    for ly in (-0.85, 0.30):
        P.caja(-0.33, 0.33, ly - 0.035, ly + 0.035, 0.0, 0.22, "teca", sin="zZ")
    P.caja(-0.35, 0.35, -1.0, 0.45, 0.30, 0.33, "teca", sin="Z")
    P.caja(-0.33, 0.33, -0.98, 0.45, 0.33, 0.44, cojin, sin="z", suave=True)
    P.caja(-0.35, 0.35, 0.45, 1.15, 0.30, 0.33, "teca", rx=G(38), pivote=(0, 0.45, 0.31), sin="Z")
    P.caja(-0.33, 0.33, 0.45, 1.13, 0.33, 0.44, cojin, rx=G(38), pivote=(0, 0.45, 0.31), sin="z", suave=True)
    if toalla:
        P.caja(-0.22, 0.22, -0.90, -0.72, 0.44, 0.56, "tela_arena", sin="z", suave=True)
    if ancla:
        P.ancla("asiento", 0, -0.05, 0.44, rz=PI, tipo="camastro")
    P.mueve_desde(m, (x, y, z), rz)


def camastro_agua(P, x=0, y=0, z=0, rz=0.0):
    """Camastro blanco de resina para la plataforma asoleadero (dentro del agua somera)."""
    m = P.inicio()
    P.caja(-0.36, 0.36, -1.0, 0.42, 0.10, 0.30, "blanco_laca", sin="z", suave=False)
    P.caja(-0.30, 0.30, -0.9, 0.3, 0.0, 0.10, "blanco_laca", sin="zZ")
    P.caja(-0.36, 0.36, 0.42, 1.08, 0.18, 0.30, "blanco_laca", rx=G(32), pivote=(0, 0.42, 0.29))
    P.caja(-0.31, 0.31, -0.95, 0.40, 0.30, 0.36, "tela_blanca", sin="z", suave=True)
    P.caja(-0.31, 0.31, 0.44, 1.04, 0.30, 0.36, "tela_blanca", rx=G(32), pivote=(0, 0.42, 0.29), sin="z", suave=True)
    P.ancla("asiento", 0, -0.05, 0.36, rz=PI, tipo="camastro")
    P.mueve_desde(m, (x, y, z), rz)


def sombrilla(P, x=0, y=0, z=0, r=1.6, tela="tela_blanca", alto=2.5):
    P.cilindro(x, y, z, z + alto, 0.03, "teca", seg=6, tapas=False)
    P.caja(x - 0.25, x + 0.25, y - 0.25, y + 0.25, z, z + 0.07, "piedra_oscura", sin="z")
    P.cilindro(x, y, z + alto - 0.55, z + alto + 0.05, r, tela, seg=8, r2=0.05, tapas=False, suave=False)
    P.cilindro(x, y, z + alto - 0.67, z + alto - 0.55, r, tela, seg=8, tapas=False, suave=False)


def palapa(P, x=0, y=0, z=0, r=2.1, alto=2.7):
    """Sombrilla de palma de playa."""
    P.cilindro(x, y, z, z + alto, 0.07, "madera_oscura", seg=8)
    P.cilindro(x, y, z + alto - 0.75, z + alto + 0.45, r, "paja", seg=12, r2=0.08, tapas=False)
    P.cilindro(x, y, z + alto - 0.95, z + alto - 0.75, r * 1.02, "paja_borde", seg=12, r2=r, tapas=False)


def cama_balinesa(P, x=0, y=0, z=0, rz=0.0, tela="tela_blanca", acento="tela_turquesa"):
    """Cama balinesa de 2.2 × 2.2 m: tarima de teca, colchón, dosel de lino y cortinas recogidas en los postes."""
    m = P.inicio()
    P.caja(-1.15, 1.15, -1.15, 1.15, 0.12, 0.30, "teca", sin="z")
    P.caja(-1.0, 1.0, -1.0, 1.0, 0.0, 0.12, "madera_oscura", sin="zZ")
    P.caja(-1.05, 1.05, -1.05, 1.05, 0.30, 0.48, tela, sin="z", suave=True)
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.caja(sx * 1.10 - 0.05, sx * 1.10 + 0.05, sy * 1.10 - 0.05, sy * 1.10 + 0.05, 0.30, 2.35, "teca", sin="zZ")
            cortina(P, sx * 1.10 - 0.16, sx * 1.10 + 0.16, sy * 1.02, 0.5, 2.30, mat="gasa", pliegues=3, fondo=0.06)
    for s in (-1, 1):
        P.caja(-1.15, 1.15, s * 1.10 - 0.05, s * 1.10 + 0.05, 2.35, 2.45, "teca")
        P.caja(s * 1.10 - 0.05, s * 1.10 + 0.05, -1.05, 1.05, 2.35, 2.45, "teca", sin="yY")
    P.quad((-1.1, -1.1, 2.40), (1.1, -1.1, 2.40), (1.1, 1.1, 2.40), (-1.1, 1.1, 2.40), "gasa")
    for i, c in enumerate((tela, acento, "tela_arena", tela)):
        sx = -0.75 + i * 0.5
        P.caja(sx - 0.22, sx + 0.22, -1.0, -0.84, 0.48, 0.86, c, rx=G(-16), sin="z", suave=True)
    P.ancla("asiento", -0.45, 0.1, 0.48, rz=0, tipo="cama")
    P.ancla("asiento", 0.45, 0.1, 0.48, rz=0, tipo="cama")
    P.mueve_desde(m, (x, y, z), rz)


def sala_exterior(P, x=0, y=0, z=0, rz=0.0, tela="tela_blanca", largo=2.6):
    """Sala de terraza: sofá de teca, dos sillones enfrentados, mesa baja con linterna y tapete de fibra."""
    m = P.inicio()
    sofa(P, 0, -1.25, 0, largo=largo, tela=tela, base="teca", cojines=("tela_arena", "tela_coral"))
    sillon(P, -largo / 2 - 0.15, 0.55, 0, rz=-PI / 2 - 0.25, tela=tela, madera="teca")
    sillon(P, largo / 2 + 0.15, 0.55, 0, rz=PI / 2 + 0.25, tela=tela, madera="teca")
    mesa_centro(P, 0, 0.25, 0, 1.2, 0.7, mat="teca", decor=False)
    linterna(P, 0.25, 0.25, 0.37, alto=0.32)
    tapete(P, -largo / 2 - 0.3, largo / 2 + 0.3, -0.9, 1.3, 0.0, mat="tapete_fibra")
    P.mueve_desde(m, (x, y, z), rz)


def sala_interior(P, x=0, y=0, z=0, rz=0.0, largo=3.0, tela="lino", acento="tela_turquesa", zona=None, lampara=True):
    """Sala de lobby: sofá largo, dos sillones enfrente, mesa de centro con flores, tapete y lámpara de pie."""
    m = P.inicio()
    sofa(P, 0, -1.55, 0, largo=largo, tela=tela, cojines=("tela_arena", acento, "capitone"))
    sillon(P, -0.75, 1.55, 0, rz=PI - 0.18); sillon(P, 0.75, 1.55, 0, rz=PI + 0.18)
    mesa_centro(P, 0, 0.05, 0, 1.5, 0.8)
    tapete(P, -largo / 2 - 0.4, largo / 2 + 0.4, -1.3, 1.5, 0.012)
    if lampara:
        lampara_pie(P, -largo / 2 - 0.45, -1.6, 0, zona=zona)
    P.mueve_desde(m, (x, y, z), rz)


def columna(P, x, y, z0, z1, r=0.3, mat="madera_oscura", basa="piedra_muro", seg=10):
    """Columna de madera sobre basa de piedra (sin bisel: va en la pieza lisa)."""
    P.cilindro(x, y, z0 + 0.55, z1, r, mat, seg=seg, tapas=False)
    P.cilindro(x, y, z0, z0 + 0.55, r * 1.55, basa, seg=seg)


def consola(P, x, y, z, rz=0.0, largo=1.6, mat="nogal", flores=True, lampara=False, zona=None):
    """Consola de muro (el muro queda en −Y) con florero; sirve bajo un espejo de entrada."""
    m = P.inicio()
    h = largo / 2
    P.caja(-h, h, 0.0, 0.38, 0.74, 0.80, mat)
    for sx in (-h + 0.06, h - 0.06):
        P.caja(sx - 0.04, sx + 0.04, 0.03, 0.35, 0.0, 0.74, mat, sin="zZ")
    if flores:
        florero(P, -h * 0.45, 0.2, 0.80, h=0.55)
    if lampara:
        lampara_mesa(P, h * 0.55, 0.2, 0.80, zona=zona)
    P.mueve_desde(m, (x, y, z), rz)


def perchero(P, x, y, z, rz=0.0, largo=1.8, n=7, telas=("tela_blanca", "tela_coral", "tela_turquesa", "tela_arena", "lino")):
    """Perchero de boutique: barra de bronce sobre dos pies y prendas colgadas."""
    m = P.inicio()
    h = largo / 2
    P.caja(-h, h, -0.012, 0.012, 1.6, 1.63, "bronce")
    for sx in (-h, h):
        P.caja(sx - 0.012, sx + 0.012, -0.012, 0.012, 0.0, 1.6, "bronce", sin="zZ"); P.caja(sx - 0.02, sx + 0.02, -0.25, 0.25, 0.0, 0.03, "bronce", sin="z")
    for i in range(n):
        cx = -h + 0.14 + i * (largo - 0.28) / max(1, n - 1)
        largo_p = 0.7 + ((i * 7) % 5) * 0.12
        P.caja(cx - 0.02, cx + 0.02, -0.21, 0.21, 1.56 - largo_p, 1.56, telas[i % len(telas)], sin="Z")
    P.mueve_desde(m, (x, y, z), rz)


def mesa_exhibe(P, x, y, z, rz=0.0, largo=1.8, ancho=0.9, cubierta="marmol"):
    """Mesa de exhibición de boutique: prendas dobladas, sombrero y florero."""
    m = P.inicio()
    h, f = largo / 2, ancho / 2
    P.caja(-h, h, -f, f, 0.82, 0.88, cubierta); P.caja(-h + 0.08, h - 0.08, -f + 0.08, f - 0.08, 0.0, 0.82, "nogal", sin="zZ")
    for i, t in enumerate(("tela_turquesa", "tela_blanca", "tela_coral")):
        for k in range(3 - i % 2):
            P.caja(-h + 0.12 + i * 0.42, -h + 0.44 + i * 0.42, -f + 0.1, -f + 0.42, 0.88 + k * 0.04, 0.915 + k * 0.04, t if k != 1 else "tela_arena", sin="z")
    P.cilindro(h - 0.32, 0.12, 0.88, 0.9, 0.21, "paja", seg=10); P.cilindro(h - 0.32, 0.12, 0.9, 1.0, 0.1, "paja", seg=8)
    florero(P, 0.1, f - 0.22, 0.88, h=0.42)
    P.mueve_desde(m, (x, y, z), rz)


def daybed(P, x=0, y=0, z=0, rz=0.0, largo=1.9, tela="tela_blanca", acento="tela_arena"):
    """Diván de terraza con respaldo y cojines; frente hacia +Y."""
    m = P.inicio()
    h = largo / 2
    P.caja(-h, h, -0.5, 0.5, 0.06, 0.24, "teca", sin="z")
    P.caja(-h + 0.03, h - 0.03, -0.46, 0.48, 0.24, 0.42, tela, sin="z", suave=True)
    P.caja(-h, h, -0.5, -0.42, 0.24, 0.78, "teca", sin="z")
    for i, c in enumerate((acento, tela, acento)):
        sx = (i - 1) * (largo / 3.2)
        P.caja(sx - 0.24, sx + 0.24, -0.42, -0.28, 0.42, 0.80, c, rx=G(-14), sin="z", suave=True)
    P.ancla("asiento", -h / 2, 0.1, 0.42, rz=0, tipo="sofa")
    P.ancla("asiento", h / 2, 0.1, 0.42, rz=0, tipo="sofa")
    P.mueve_desde(m, (x, y, z), rz)


def jacuzzi(P, x, y, z, r=3.0, alto=0.45, prof=0.95, piedra="piedra_bola", seg=24, luz=True, fondo=0.6):
    """Jacuzzi redondo de piedra: brocal ancho, banca sumergida, agua encendida. `z` = piso de la terraza."""
    R, zt = r + 0.55, z + alto
    tubo(P, x, y, z - fondo, zt, R, piedra, seg=seg, dentro=False)
    corona(P, x, y, zt, r, R, "travertino", seg=seg)
    tubo(P, x, y, zt - 0.45, zt, r, "mosaico", seg=seg)
    corona(P, x, y, zt - 0.45, r - 0.5, r, "mosaico", seg=seg)
    tubo(P, x, y, zt - prof, zt - 0.45, r - 0.5, "mosaico", seg=seg)
    P.disco(x, y, zt - prof, r - 0.5, "mosaico", seg=seg)
    P.disco(x, y, zt - 0.06, r - 0.005, "agua_jacuzzi", seg=seg)
    if luz:
        for i in range(8):
            a = i * PI / 4 + 0.2
            P.panel(x + (r - 0.015) * math.cos(a), y + (r - 0.015) * math.sin(a), zt - 0.40, zt - 0.20, 0.3, "luz_alberca", rz=a + PI / 2)
    for i in range(6):
        a = i * PI / 3 + 0.5
        P.ancla("asiento", x + (r - 0.3) * math.cos(a), y + (r - 0.3) * math.sin(a), zt - 0.45, rz=a + PI / 2, tipo="banco")
