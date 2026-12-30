# RLR · Isla La Encantada — Ricardo López Reyero
# Arquitectura de los LUGARES DONDE SE ENTREGA ALGO: la Casa de la Alberca (pabellón), sus versiones chicas (armarios del club de
# playa y del spa), la hamaca de arco, la regadera de cortesía, la mesa del atardecer, y en el restaurante el aparador de té,
# la banca de la brisa y la mesa del chef. Aquí va el mueble; lo que lleva encima son conjuntos de la fábrica de objetos
# (herramientas/objetos/conjuntos/servicio*.py). Lo llaman las funciones de arquitectura.py. Se corre con ellas: fabrica.py <modelo>.
# Marco: x a la derecha, +Y al frente (donde se para el huésped), z arriba. Cada función se arma en el origen y se lleva a su sitio.
import math

import kit as K

_RLR = "Ricardo López Reyero"
TABLAS = (0.12, 0.56, 1.00, 1.44, 1.88)          # altura de las tablas: las mismas de herramientas/objetos/conjuntos/servicio.py
VANO, HONDO = 1.56, 0.44


def _grupo(*piezas):
    return [(P, P.inicio()) for P in piezas]


def _lleva(gs, x, y, z, rz):
    for P, g in gs:
        P.mueve_desde(g, (x, y, z), rz)


def _estante(Ls, D, x0, x1, tablas, alto=2.34, fondo="nogal"):
    """Un vano de repisas: respaldo de nogal, tablas de teca y luz tibia bajo cada una."""
    K.frente(Ls, x0, x1, 0.02, 0.10, alto, fondo)
    for z in tablas:
        Ls.caja(x0, x1, 0.02, HONDO, z - 0.034, z, "teca", sin="yxX")
        if z > TABLAS[0] + 0.1:
            D.quad((x0 + 0.03, 0.045, z - 0.036), (x1 - 0.03, 0.045, z - 0.036), (x1 - 0.03, 0.075, z - 0.036), (x0 + 0.03, 0.075, z - 0.036), "luz_indirecta")


def casa_alberca(Ls, D, x, y, z, rz=0.0, zona="casa_sol"):
    """Pabellón de 8.4 × 3.6 m donde se entregan toallas, almohadas, sombreros, sombra, protector, agua y fruta. Cinco vanos de
    repisa al fondo, mostrador de mármol al frente con paso libre de 1.3 m a cada lado, techo delgado de listones de teca que
    vuela sobre el mostrador, cortinas de lino recogidas en las esquinas. Origen: el piso, al centro del muro de atrás."""
    gs = _grupo(Ls, D)
    L, F, T = 4.2, 3.3, 2.78                                          # medio largo, fondo de columna a columna, altura del techo
    # Piso: tarima de teca a ras, con su filo de piedra
    Ls.caja(-L - 0.05, L + 0.05, -0.12, F + 0.15, -0.02, 0.022, "deck", sin="z")
    Ls.caja(-L - 0.13, L + 0.13, F + 0.15, F + 0.23, -0.02, 0.022, "piedra_oscura", sin="z")
    for s in (-1, 1):
        Ls.caja(min(s * (L + 0.05), s * (L + 0.13)), max(s * (L + 0.05), s * (L + 0.13)), -0.12, F + 0.15, -0.02, 0.022, "piedra_oscura", sin="z")
    # Columnas gemelas de teca con zapata de latón
    for px in (-L, L):
        for py in (0.04, F):
            for d in (0.0, 0.16):
                qx = px - math.copysign(d, px)
                Ls.caja(qx - 0.045, qx + 0.045, py - 0.045, py + 0.045, 0.20, T, "teca", sin="zZ")
                D.caja(qx - 0.049, qx + 0.049, py - 0.049, py + 0.049, 0.02, 0.21, "laton", sin="z")
    # Techo: dos vigas, listones y una losa delgada con filo de latón
    for py in (0.04, F):
        Ls.caja(-L - 0.35, L + 0.35, py - 0.05, py + 0.05, T, T + 0.17, "teca", sin="")
    n = 27
    for i in range(n):
        qx = -L - 0.25 + i * (2 * L + 0.5) / (n - 1)
        Ls.caja(qx - 0.019, qx + 0.019, -0.35, F + 0.95, T + 0.17, T + 0.29, "teca", sin="Z")
    Ls.caja(-L - 0.42, L + 0.42, -0.42, F + 1.02, T + 0.29, T + 0.345, "estuco")
    for a, b, c, d in ((-L - 0.43, L + 0.43, F + 1.02, F + 1.03), (-L - 0.43, L + 0.43, -0.43, -0.42)):
        D.caja(a, b, c, d, T + 0.285, T + 0.35, "laton")
    for s in (-1, 1):
        a, b = sorted((s * (L + 0.42), s * (L + 0.43)))
        D.caja(a, b, -0.42, F + 1.02, T + 0.285, T + 0.35, "laton")
    # Muro del fondo: cinco vanos; el del centro es un nicho de mármol con luz
    x0 = -2.5 * VANO
    Ls.caja(x0 - 0.05, -x0 + 0.05, -0.08, 0.02, 0.0, 2.52, "nogal", sin="zY")
    for i in range(6):
        qx = x0 + i * VANO
        Ls.caja(qx - 0.024, qx + 0.024, 0.0, HONDO + 0.02, 0.02, 2.44, "teca", sin="zZ")
    Ls.caja(x0 - 0.05, -x0 + 0.05, -0.04, HONDO + 0.05, 2.40, 2.52, "teca", sin="")
    Ls.caja(x0, -x0, 0.0, HONDO - 0.03, 0.02, 0.086, "negro", sin="zZxX")
    D.quad((x0, HONDO - 0.05, 2.396), (-x0, HONDO - 0.05, 2.396), (-x0, HONDO, 2.396), (x0, HONDO, 2.396), "luz_indirecta")
    D.caja(x0 - 0.052, -x0 + 0.052, HONDO + 0.05, HONDO + 0.058, 2.43, 2.445, "laton", sin="y")
    vanos = (("servicio_repisa_sombreros", TABLAS), ("servicio_repisa_toallas", TABLAS[:4]), ("servicio_repisa_ocio", TABLAS[:3]), ("servicio_repisa_almohadas", TABLAS), ("servicio_repisa_batas", TABLAS[:2]))
    for i, (cual, tablas) in enumerate(vanos):
        a = x0 + i * VANO + 0.024; b = a + VANO - 0.048
        _estante(Ls, D, a, b, tablas, fondo="marmol" if i == 2 else "nogal")
        if i == 4:                                                    # barra de latón para batas y pareos
            D.caja(a, b, 0.24, 0.262, 2.012, 2.034, "laton", sin="xX")
        if i == 2:
            Ls.caja(a, b, 0.02, HONDO + 0.05, 0.965, 1.0, "marmol", sin="yxX")
            D.quad((a + 0.08, 0.03, 1.86), (b - 0.08, 0.03, 1.86), (b - 0.08, 0.05, 1.86), (a + 0.08, 0.05, 1.86), "luz_indirecta")
        K.conjunto(D, cual, (a + b) / 2, 0.0 if i != 2 else 0.022, 0.0)
    # Mostrador: duelas de teca, cubierta de mármol, zócalo de latón y una línea de luz bajo la cubierta
    m0, m1, h = -2.1, 2.1, 1.02
    Ls.caja(m0 + 0.04, m1 - 0.04, F - 0.86, F - 0.38, 0.02, h - 0.04, "nogal", sin="z")
    k = 42
    for i in range(k):
        qx = m0 + 0.05 + (i + 0.5) * (m1 - m0 - 0.1) / k
        D.caja(qx - 0.038, qx + 0.038, F - 0.38, F - 0.355, 0.10, h - 0.075, "teca", sin="yzZ")
    for s in (m0, m1):
        a, b = sorted((s + math.copysign(0.0, s), s - math.copysign(0.04, s)))
        Ls.caja(a, b, F - 0.88, F - 0.36, 0.02, h - 0.04, "teca", sin="z")
    D.caja(m0 + 0.04, m1 - 0.04, F - 0.38, F - 0.366, 0.022, 0.09, "laton", sin="yz")
    D.quad((m0 + 0.06, F - 0.345, h - 0.046), (m1 - 0.06, F - 0.345, h - 0.046), (m1 - 0.06, F - 0.315, h - 0.046), (m0 + 0.06, F - 0.315, h - 0.046), "luz_indirecta")
    Ls.bloque(m0 - 0.06, m1 + 0.06, F - 0.92, F - 0.29, h - 0.042, h, "marmol", r=0.010, sin="")
    K.conjunto(D, "servicio_mostrador_alberca", 0, F - 0.605, h)
    K.conjunto(D, "servicio_mostrador_piel", 0, F - 0.605, h)
    # A los costados: sombra y flotadores
    K.conjunto(D, "servicio_sombrillas", L - 0.42, F - 0.40, 0.022, rz=0)
    K.conjunto(D, "servicio_revistero", -L + 0.40, F - 0.42, 0.022, rz=0.15)
    K.conjunto(D, "servicio_nado", -L + 0.42, 0.62, 0.022, rz=0); K.conjunto(D, "servicio_cesto", L - 0.42, 0.90, 0.022)
    # Lino recogido en las esquinas y lámparas de fibra sobre el mostrador
    for px in (-L, L):
        s = math.copysign(1, px)
        K.cortina(D, px - s * 0.27, px - s * 0.52, F, 0.06, T - 0.01, mat="gasa", pliegues=3, fondo=0.09, baston=False)
    for qx in (-1.35, 0.0, 1.35):
        K.lampara_colgante(D, qx, F - 0.60, T + 0.17, cuelga=0.72, r=0.19, zona=zona, ancla=(qx == 0))
    D.ancla("luz", 0, 1.9, 2.35, zona=zona, tipo="foco")            # de noche, luz de lámpara: corta y tibia, sin quemar el mármol
    K.apagador(D, x0 - 0.05 + 0.0, 0.3, 0.02, rz=K.PI / 2, zona=zona)
    _lleva(gs, x, y, z, rz)


def armario(Ls, D, x, y, z, rz=0.0, conj="servicio_armario_playa", barra=False):
    """La Casa de la Alberca en chico: armario de teca y nogal de 2.86 m, tres vanos, con luz tibia. `barra`: el vano del centro
    lleva colgador para batas. Origen: el piso, al centro del respaldo."""
    gs = _grupo(Ls, D)
    v, x0 = 0.94, -1.41
    Ls.caja(x0 - 0.03, -x0 + 0.03, -0.05, 0.02, 0.0, 2.30, "nogal", sin="zY")
    for i in range(4):
        qx = x0 + i * v
        Ls.caja(qx - 0.022, qx + 0.022, 0.0, HONDO + 0.02, 0.02, 2.22, "teca", sin="zZ")
    Ls.caja(x0 - 0.05, -x0 + 0.05, -0.05, HONDO + 0.05, 2.20, 2.30, "teca", sin="")
    Ls.caja(x0, -x0, 0.0, HONDO - 0.03, 0.0, 0.086, "negro", sin="zZxX")
    D.quad((x0, HONDO - 0.05, 2.196), (-x0, HONDO - 0.05, 2.196), (-x0, HONDO, 2.196), (x0, HONDO, 2.196), "luz_indirecta")
    for i in range(3):
        a = x0 + i * v + 0.022; b = a + v - 0.044
        _estante(Ls, D, a, b, TABLAS[:1] if barra and i == 1 else TABLAS[:4], alto=2.2)
        if barra and i == 1:
            D.caja(a, b, 0.24, 0.262, 2.012, 2.034, "bronce", sin="xX")
    K.conjunto(D, conj, 0, 0, 0)
    _lleva(gs, x, y, z, rz)


def hamaca_arco(Ls, D, x, y, z, rz=0.0, tela="tela_blanca"):
    """Hamaca de lino en su arco de teca laminada: no necesita palmas. Se acuesta a lo largo de Y, la cabeza hacia +Y."""
    gs = _grupo(Ls, D)
    pts = [(-1.78, 1.30), (-1.62, 0.92), (-1.34, 0.56), (-0.94, 0.29), (-0.48, 0.13), (0.0, 0.075), (0.48, 0.13), (0.94, 0.29), (1.34, 0.56), (1.62, 0.92), (1.78, 1.30)]
    for (a, za), (b, zb) in zip(pts[:-1], pts[1:]):                   # arco laminado de 7 × 11 cm
        q = math.atan2(zb - za, b - a); nx, nz = -math.sin(q) * 0.055, math.cos(q) * 0.055
        c = [(a - nx, za - nz), (b - nx, zb - nz), (b + nx, zb + nz), (a + nx, za + nz)]
        for s in (-1, 1):
            p = [(s * 0.035, u, w) for u, w in c]
            Ls.quad(*(p if s > 0 else p[::-1]), "teca")
        Ls.quad((-0.035, c[3][0], c[3][1]), (0.035, c[3][0], c[3][1]), (0.035, c[2][0], c[2][1]), (-0.035, c[2][0], c[2][1]), "teca")
        Ls.quad((0.035, c[0][0], c[0][1]), (-0.035, c[0][0], c[0][1]), (-0.035, c[1][0], c[1][1]), (0.035, c[1][0], c[1][1]), "teca")
    for s in (-1, 1):
        Ls.caja(-0.62, 0.62, s * 0.70 - 0.045, s * 0.70 + 0.045, 0.0, 0.10, "teca", sin="z")
        Ls.caja(-0.036, 0.036, s * 0.70 - 0.05, s * 0.70 + 0.05, 0.10, 0.22, "teca", sin="zZ")
        D.caja(-0.42, 0.42, s * 1.13 - 0.018, s * 1.13 + 0.018, 0.80, 0.836, "teca", sin="")       # el palo que abre la tela
        K.manguera(D, [(0, s * 1.75, 1.27), (0, s * 1.60, 1.17)], 0.008, mat="bronce_oscuro", seg=4)
        for i in range(7):                                             # cordeles
            K.manguera(D, [(0, s * 1.60, 1.17), (-0.39 + i * 0.13, s * 1.14, 0.83)], 0.0035, mat="tela_arena", seg=3)
    nu, nv = 8, 14
    co = [((u / nu - 0.5) * 0.84 * (1 - 0.05 * math.sin(math.pi * v / nv)), (v / nv - 0.5) * 2.24, 0.45 + 0.36 * (2 * v / nv - 1) ** 2 + 0.085 * (2 * u / nu - 1) ** 2 * math.sin(math.pi * v / nv)) for v in range(nv + 1) for u in range(nu + 1)]
    ca = [(v * (nu + 1) + u, v * (nu + 1) + u + 1, (v + 1) * (nu + 1) + u + 1, (v + 1) * (nu + 1) + u) for v in range(nv) for u in range(nu)]
    D.malla(co, ca, tela); D.malla([(a, b, c - 0.012) for a, b, c in co], [q[::-1] for q in ca], tela)
    K.conjunto(D, "servicio_hamaca", 0, 0, 0.455)
    D.ancla("asiento", 0, -0.05, 0.47, rz=K.PI, tipo="hamaca")
    _lleva(gs, x, y, z, rz)


def regadera_cortesia(Ls, D, x, y, z, rz=0.0):
    """Regadera al pie de la alberca: tótem de teca y latón con disco de lluvia, sobre un plato de piedra de río."""
    gs = _grupo(Ls, D)
    Ls.cilindro(0, 0.42, 0.0, 0.03, 0.62, "piedra_oscura", seg=28); Ls.cilindro(0, 0.42, 0.03, 0.036, 0.55, "piedra_bola", seg=28)
    Ls.bloque(-0.10, 0.10, -0.06, 0.06, 0.0, 2.34, "teca", r=0.012, sin="z")
    D.caja(-0.106, 0.106, -0.066, 0.066, 0.0, 0.10, "laton", sin="z"); D.caja(-0.104, 0.104, -0.064, 0.064, 2.33, 2.35, "laton")
    K.manguera(D, [(0, 0.055, 2.22), (0, 0.42, 2.22)], 0.014, mat="laton", seg=8)
    D.cilindro(0, 0.42, 2.185, 2.205, 0.14, "laton", seg=22)
    D.cilindro(0, 0.075, 1.06, 1.12, 0.026, "laton", seg=10); D.caja(-0.05, 0.05, 0.06, 0.085, 1.08, 1.10, "laton")
    for s in (-1, 1):
        D.caja(s * 0.115 - 0.012, s * 0.115 + 0.012, -0.012, 0.012, 1.62, 1.644, "laton"); D.caja(s * 0.145 - 0.02, s * 0.145 + 0.02, -0.010, 0.010, 1.62, 1.66, "laton")
    _lleva(gs, x, y, z, rz)


def mesa_atardecer(Ls, D, x, y, z, rz=0.0):
    """Mesa de cortesía de 2.2 × 0.8 m: teca, camino de lino que cae por los extremos y lo que se ofrece al ponerse el sol."""
    gs = _grupo(Ls, D)
    Ls.bloque(-1.10, 1.10, -0.40, 0.40, 0.70, 0.75, "teca", r=0.008, sin="")
    for sx in (-0.98, 0.98):
        for sy in (-0.32, 0.32):
            Ls.caja(sx - 0.035, sx + 0.035, sy - 0.035, sy + 0.035, 0.0, 0.70, "teca", sin="zZ")
    Ls.caja(-0.95, 0.95, -0.30, 0.30, 0.18, 0.205, "teca")
    D.piso(-1.106, 1.106, -0.24, 0.24, 0.7525, "tela_blanca")
    for s in (-1, 1):
        a, b = sorted((s * 1.102, s * 1.108))
        D.caja(a, b, -0.24, 0.24, 0.40, 0.7525, "tela_blanca", sin="Z")
    K.conjunto(D, "servicio_cortesia", 0, 0, 0.754)
    _lleva(gs, x, y, z, rz)


def vistas(D, x, y, z, i):
    """Camastros del frente y su mesita: rulo, toalla y timbre, cada par a su manera (`i` = cuál par)."""
    K.conjunto(D, "servicio_camastro", x, y, z + 0.44, rz=K.PI, var="ABCD"[i % 4]); K.conjunto(D, "servicio_camastro", x + 1.15, y, z + 0.44, rz=K.PI, var="CDAB"[i % 4])
    D.caja(x + 0.42, x + 0.73, y + 0.35, y + 0.65, z, z + 0.36, "teca", sin="z"); K.conjunto(D, "servicio_mesita_sol", x + 0.575, y + 0.50, z + 0.36, rz=K.PI, var="ABCD"[(i * 3) % 4])


# ── Restaurante ───────────────────────────────────────────────────────────────
def aparador(D, x, y, z, rz, conj, abajo=None):
    """Aparador de 1.5 × 0.5 m con cubierta de mármol y una repisa abierta abajo (el muro o el cristal en −Y)."""
    g = D.inicio()
    D.caja(-0.78, 0.78, 0.0, 0.53, 0.88, 0.92, "marmol"); D.caja(-0.75, 0.75, 0.02, 0.50, 0.74, 0.88, "nogal", sin="Z")
    D.caja(-0.75, 0.75, 0.02, 0.50, 0.42, 0.45, "nogal", sin=""); D.caja(-0.70, 0.70, 0.05, 0.47, 0.0, 0.06, "negro", sin="zZ"); D.caja(-0.75, 0.75, 0.02, 0.50, 0.06, 0.09, "nogal", sin="z")
    for a, b in ((-0.75, -0.72), (0.72, 0.75)):
        D.caja(a, b, 0.02, 0.50, 0.09, 0.74, "nogal", sin="zZ")
    D.caja(-0.72, 0.72, 0.02, 0.035, 0.09, 0.74, "nogal", sin="zZxX")
    for sx in (-0.375, 0.375):
        D.caja(sx - 0.07, sx + 0.07, 0.50, 0.515, 0.80, 0.812, "laton", sin="y")
    K.conjunto(D, conj, 0, 0.265, 0.92)
    if abajo:
        K.conjunto(D, abajo, 0, 0.265, 0.45)
    D.mueve_desde(g, (x, y, z), rz)


def mesa_chef(D, x, y, z):
    """Mesa del chef: 2.6 × 1.05 m de nogal macizo, paralela al pase, con tres lugares a cada lado."""
    D.bloque(x - 1.3, x + 1.3, y - 0.525, y + 0.525, z + 0.69, z + 0.75, "nogal", r=0.010, sin="")
    for sx in (-0.86, 0.86):
        D.caja(x + sx - 0.05, x + sx + 0.05, y - 0.36, y + 0.36, z + 0.05, z + 0.69, "nogal", sin="zZ"); D.caja(x + sx - 0.07, x + sx + 0.07, y - 0.42, y + 0.42, z, z + 0.05, "laton", sin="z")
    K.conjunto(D, "servicio_mesa_chef", x, y, z + 0.7515)
    for i in range(3):
        for s in (-1, 1):
            sx = x + (i - 1) * 0.82
            K.silla(D, sx, y + s * 0.80, z, rz=0 if s < 0 else K.PI, cojin="cuero_miel")
            K.conjunto(D, "puesto_cena", sx, y + s * 0.315, z + 0.7515, rz=0 if s < 0 else K.PI, var="B")


def detalle_mesa(D, x, y, z, r, giro, brisa=False):
    """A las mesas para dos que están puestas les agrega UN detalle en el lado libre del mantel (lámpara, toallitas, abanicos,
    caviar…) y, a unas pocas, el banquito de la bolsa o la canasta de cobijas en el piso. `brisa` = terraza."""
    u, w = K.azar(x, y, 1), K.azar(x, y, 7)
    if u < 0.36:                                                      # servida o en la cuenta: ya está llena
        return
    a = giro + K.PI / 2
    var = "AAACABDE"[int(w * 8)] if not brisa else "AAAAHFGC"[int(w * 8)]
    K.conjunto(D, "servicio_mesa_lado", x + (r - 0.15) * math.cos(a), y + (r - 0.15) * math.sin(a), z + 0.7515, rz=a - K.PI / 2, var=var)
    v = K.azar(x, y, 8)
    if v < 0.42:
        b = giro - K.PI / 2 if v < 0.21 else giro + K.PI / 2
        d = r + 0.42
        K.conjunto(D, "servicio_cobijas" if brisa and v < 0.30 else "servicio_banquito", x + d * math.cos(b), y + d * math.sin(b), z, rz=b - K.PI / 2)
    elif brisa and v > 0.72:                                          # cobija en el respaldo de una silla
        K.conjunto(D, "servicio_cobija_silla", *K._gira(x + (r + 0.30) * math.cos(giro), y + (r + 0.30) * math.sin(giro), 0, -0.296, giro + K.PI / 2), z + 0.927, rz=giro + K.PI / 2)


def salon(D, z):
    """Todo el servicio del salón: recepción y guardarropa en cada puerta, carros contra el cristal, té, banca de la brisa
    junto a la salida a las terrazas y mesa del chef frente al pase. Pasos libres de 90 cm o más."""
    for s in (-1, 1):
        K.conjunto(D, "servicio_atril", s * 17.15, -18.45, z, rz=s * K.G(130), var="A")
        K.conjunto(D, "servicio_guardarropa", s * 22.72 if s > 0 else -22.95, -19.64, z, var="BA"[s < 0]); K.conjunto(D, "servicio_florero", s * 18.45, -19.55, z)
    K.conjunto(D, "servicio_carro_vinos", -22.32, -15.2, z, rz=-K.PI / 2)
    K.conjunto(D, "servicio_carro_cafe", -23.66, -5.1, z, rz=-K.PI / 2)
    K.conjunto(D, "servicio_carro_quesos", -8.9, -2.62, z, rz=K.PI); aparador(D, -6.3, -2.32, z, K.PI, "servicio_te")
    aparador(D, 6.3, -2.32, z, K.PI, "servicio_brisa", "servicio_cartas"); K.conjunto(D, "servicio_carro_postres", 8.9, -2.62, z, rz=K.PI); K.conjunto(D, "servicio_carro_panes", 11.3, -2.60, z, rz=K.PI)
    mesa_chef(D, 10.0, -15.55, z)
    # Un gueridón con campana junto a dos mesas, y una mesa con lugar de niño y periquera
    for x, y, v in ((-3.95, -9.15, "A"), (4.05, -8.95, "B")):
        D.disco(x, y, z + 0.752, 0.30, "marmol", seg=20); D.cilindro(x, y, z + 0.728, z + 0.752, 0.302, "laton", seg=20); D.cilindro(x, y, z, z + 0.73, 0.022, "laton", seg=8, tapas=False); D.cilindro(x, y, z, z + 0.018, 0.17, "laton", seg=16)
        K.conjunto(D, "servicio_gueridon", x, y, z + 0.753, var=v)


def lugar_nino(D, x, y, z, r, giro):
    """En el lado libre de una mesa para dos: el juego de colores sobre el mantel y la periquera arrimada."""
    a = giro + K.PI / 2
    K.conjunto(D, "servicio_nino", x + (r - 0.17) * math.cos(a), y + (r - 0.17) * math.sin(a), z + 0.7515, rz=a + K.PI / 2)
    K.conjunto(D, "servicio_periquera", x + (r + 0.42) * math.cos(a), y + (r + 0.42) * math.sin(a), z, rz=a + K.PI / 2)
