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


# ── Remates de interior: lo que se repite en todos los cuartos ───────────────────────────────
def sombra(P, x0, x1, y0, y1, z=0.0, m=0.16):
    """Sombra de contacto: mancha suave en el piso alrededor de un mueble (2 triángulos). Va 3.6 cm arriba del
    piso terminado para quedar también sobre los tapetes; a esa altura no se nota la separación."""
    P.piso(min(x0, x1) - m, max(x0, x1) + m, min(y0, y1) - m, max(y0, y1) + m, z + 0.036, "sombra_suave", uv=True)


def zoclo(P, a0, a1, fijo, z, eje="x", cara=1, alto=0.12, esp=0.014, mat="blanco_laca"):
    """Zoclo de 12 cm al pie de un muro (4 triángulos): cara = +1 si ve hacia +Y (eje x) o hacia +X (eje y)."""
    c, z0, z1 = 1 if cara > 0 else -1, z + 0.012, z + alto
    a, b = min(a0, a1), max(a0, a1)
    f = fijo + esp * c
    y0, y1 = min(fijo, f), max(fijo, f)
    if eje == "x":
        (frente if c > 0 else atras)(P, a, b, f, z0, z1, mat); P.piso(a, b, y0, y1, z1, mat)
    else:
        (derecha if c > 0 else izquierda)(P, f, a, b, z0, z1, mat); P.piso(y0, y1, a, b, z1, mat)


def focos(P, puntos, z, d=0.13):
    """Focos empotrados en el plafón (aro blanco, embudo y lámpara): 2 triángulos cada uno. `z` = cara del plafón."""
    for x, y in puntos:
        P.piso(x - d / 2, x + d / 2, y - d / 2, y + d / 2, z - 0.004, "foco", uv=True, abajo=True)


def contacto(P, x, y, z, rz=0.0, cable=None):
    """Contacto doble con cargador (placa de 12 × 8 cm); (x, y) = punto del muro, z = altura del centro, rz = hacia dónde
    ve. `cable` = lista de puntos (marco del cuarto) de un cordón de lámpara que sale de él, pegado al muro."""
    P.panel(x, y, z - 0.041, z + 0.041, 0.118, "contacto", rz=rz, uv=True, sep=0.007)
    if cable:
        manguera(P, [(x - 0.02 * math.sin(rz), y + 0.02 * math.cos(rz), z)] + list(cable), 0.0028, mat="lino", seg=3)


def ventila(P, x, y, z, rz=0.0, ancho=0.9, alto=0.34, mat="teca", n=6):
    """Celosía de tablillas inclinadas sobre una puerta: por ahí cruza la brisa; el aire central (docs/19) sólo la ayuda."""
    g = P.inicio()
    h = ancho / 2
    frente(P, -h, h, 0.003, z, z + alto, "negro")
    for a, b, c, d in ((-h - 0.035, h + 0.035, z - 0.035, z), (-h - 0.035, h + 0.035, z + alto, z + alto + 0.035), (-h - 0.035, -h, z, z + alto), (h, h + 0.035, z, z + alto)):
        P.caja(a, b, 0.0, 0.032, c, d, mat, sin="y")
    p = alto / n
    for i in range(n):
        zz = z + p * i
        P.quad((h, 0.028, zz + 0.004), (-h, 0.028, zz + 0.004), (-h, 0.008, zz + p + 0.002), (h, 0.008, zz + p + 0.002), mat)
        frente(P, -h, h, 0.0282, zz - 0.003, zz + 0.004, mat)
    P.mueve_desde(g, (x, y, 0), rz)


def ventilador(P, x, y, z, zona=None, r=0.72, cuelga=0.36):
    """Ventilador de techo: sólo su lugar (z = plafón). Lo dibuja y lo hace girar capa_brisa.js, y sólo los de cerca."""
    P.ancla("ventilador", x, y, z, zona=zona, r=r, cuelga=cuelga)


def jaladera(P, x, y, z, largo=0.14, mat="bronce", parada=False):
    """Jaladera de barra delgada, despegada 2 cm del frente (que ve hacia +Y)."""
    if parada:
        P.caja(x - 0.006, x + 0.006, y + 0.018, y + 0.030, z - largo / 2, z + largo / 2, mat, sin="")
        for s in (-1, 1):
            P.caja(x - 0.004, x + 0.004, y, y + 0.02, z + s * largo * 0.36 - 0.004, z + s * largo * 0.36 + 0.004, mat, sin="yY")
    else:
        P.caja(x - largo / 2, x + largo / 2, y + 0.018, y + 0.030, z - 0.006, z + 0.006, mat, sin="")
        for s in (-1, 1):
            P.caja(x + s * largo * 0.36 - 0.004, x + s * largo * 0.36 + 0.004, y, y + 0.02, z - 0.004, z + 0.004, mat, sin="yY")


def guarda(P, clase, frentes_, fondo):
    """Declara los cajones y puertas de un mueble para que se puedan ABRIR (web/mundo/js/objetos/cajones.js). Se llama junto a
    donde se dibujan y en el mismo marco, así un cambio de medidas no deja un cajón fuera de su lugar. `clase` dice qué
    guarda (herramientas/objetos/contenido_cajones.py). Cada frente = (tipo, x0, x1, z0, z1, y, material, jaladera):
    tipo «c» cajón, «i» puerta con la bisagra en x0, «d» puerta con la bisagra en x1; y = cara del frente (ve a +Y);
    jaladera = (largo, z, material[, x]). `fondo` = metros libres detrás del frente. Lo escribe fabrica.py en modelos/cajones.json."""
    f = [[t, *(round(v, 4) for v in (x0, x1, z0, z1, y)), mat, [round(v, 4) if not isinstance(v, str) else v for v in j]] for t, x0, x1, z0, z1, y, mat, j in frentes_]
    P.ancla("cajones", 0.0, 0.0, 0.0, que=clase, lado=1, fondo=round(fondo, 3), f=f)


def marco_puerta(P, x, y, z, ancho=1.0, alto=2.3, fondo=0.22, rz=0.0, mat="nogal"):
    """Marco de madera de un vano: (x, y) = esquina izquierda del vano a medio muro; corre hacia +X local. La chambrana lleva el
    canto de adentro matado y se despega del muro con una línea de sombra; al pie, umbral de bronce."""
    g = P.inicio()
    t, v, f, k = 0.035, 0.058, fondo / 2 + 0.012, 0.006
    P.caja(0.0, t, -f, f, 0.012, alto, mat, sin="xzZ"); P.caja(ancho - t, ancho, -f, f, 0.012, alto, mat, sin="XzZ")
    P.caja(0.0, ancho, -f, f, alto - t, alto, mat, sin="ZxX")
    P.caja(t, ancho - t, -0.045, 0.045, 0.008, 0.0165, "bronce", sin="zxX")
    for s in (-1, 1):                                       # chambrana por las dos caras
        ym, yb = s * fondo / 2, s * (f + 0.008); ys = ym + s * 0.004; o = "y" if s > 0 else "Y"; F_ = frente if s > 0 else atras
        for x0, x1 in ((-v, 0.004), (ancho - 0.004, ancho + v)):
            P.caja(x0 + 0.004, x1 - 0.004, ym, ys, 0.012, alto + v - 0.004, "negro", sin="yYzZ"); P.caja(x0, x1, ys, yb - s * k, 0.012, alto + v, mat, sin="zyY"); F_(P, x0 + k, x1 - k, yb, 0.012, alto + v - k, mat)
            for xa, xb in ((x0, x0 + k), (x1, x1 - k)):         # cantos matados
                p, q = (xa, yb - s * k), (xb, yb); de = (p, q) if (xa < xb) == (s < 0) else (q, p)
                P.quad((*de[0], 0.012), (*de[1], 0.012), (*de[1], alto + v - k), (*de[0], alto + v - k), mat)
            P.quad(*[(xx, yy, zz) for xx, yy, zz in ((x1 - k, yb, alto + v - k), (x0 + k, yb, alto + v - k), (x0 + k, yb - s * k, alto + v), (x1 - k, yb - s * k, alto + v))][:: 1 if s > 0 else -1], mat)
        P.caja(0.004, ancho - 0.004, ys, yb - s * k, alto - 0.004, alto + v, mat, sin="xXyY"); F_(P, 0.004 - k, ancho - 0.004 + k, yb, alto - 0.004 + k, alto + v - k, mat)
        for za, zb_, ya, yc in ((alto - 0.004, alto - 0.004 + k, yb - s * k, yb), (alto + v - k, alto + v, yb, yb - s * k)):
            P.quad(*[(ancho - 0.004, ya, za), (0.004, ya, za), (0.004, yc, zb_), (ancho - 0.004, yc, zb_)][:: 1 if s > 0 else -1], mat)
    P.mueve_desde(g, (x, y, z), rz)


def manguera(P, puntos, r, mat="acero", seg=4):
    """Tubo flexible que sigue una lista de puntos (mangueras de teleducha, cordones). `seg` lados."""
    co, caras = [], []
    n = len(puntos)
    for i, (x, y, z) in enumerate(puntos):
        a, b = puntos[max(0, i - 1)], puntos[min(n - 1, i + 1)]
        t = [b[k] - a[k] for k in range(3)]
        L = math.sqrt(sum(v * v for v in t)) or 1.0
        t = [v / L for v in t]
        ref = (1.0, 0.0, 0.0) if abs(t[0]) < 0.8 else (0.0, 1.0, 0.0)
        u = (t[1] * ref[2] - t[2] * ref[1], t[2] * ref[0] - t[0] * ref[2], t[0] * ref[1] - t[1] * ref[0])
        lu = math.sqrt(sum(v * v for v in u)) or 1.0
        u = [v / lu for v in u]
        w = (t[1] * u[2] - t[2] * u[1], t[2] * u[0] - t[0] * u[2], t[0] * u[1] - t[1] * u[0])
        for s in range(seg):
            c, q = r * math.cos(2 * PI * s / seg), r * math.sin(2 * PI * s / seg)
            co.append((x + c * u[0] + q * w[0], y + c * u[1] + q * w[1], z + c * u[2] + q * w[2]))
    for i in range(n - 1):
        for s in range(seg):
            s2 = (s + 1) % seg
            caras.append((i * seg + s, i * seg + s2, (i + 1) * seg + s2, (i + 1) * seg + s))
    P.malla(co, caras, mat)


# ── Obra ────────────────────────────────────────────────────────────────────────────────────
def marco(P, X0, X1, Y0, Y1, x0, x1, y0, y1, z0, z1, mat):
    """Losa X0..X1 × Y0..Y1 con un hueco rectangular x0..x1 × y0..y1 (el hueco puede tocar un borde)."""
    for a, b, c, d in ((X0, X1, Y0, y0), (X0, X1, y1, Y1), (X0, x0, y0, y1), (x1, X1, y0, y1)):
        if b - a > 0.01 and d - c > 0.01:
            P.caja(a, b, c, d, z0, z1, mat)


def alberca(P, x0, x1, y0, y1, z, prof=1.35, luz=True, agua="agua_alberca"):
    """Vaso de alberca con mosaico, espejo de agua al ras y luces sumergidas, a ras del fondo: encienden el piso, no el cielo."""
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
            P.panel(x, y0 + 0.012, z - prof + 0.10, z - prof + 0.30, 0.34, "luz_alberca", rz=0)
            P.panel(x, y1 - 0.012, z - prof + 0.10, z - prof + 0.30, 0.34, "luz_alberca", rz=PI)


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
    for a, b, d, e in ((x0, x1, y0, y0 + c), (x0, x1, y1 - c, y1), (x0, x0 + c, y0 + c - 0.01, y1 - c + 0.01), (x1 - c, x1, y0 + c - 0.01, y1 - c + 0.01)):   # 1 cm de traslape: sin rendijas en las esquinas
        P.piso(a, b, d, e, z - baja, "plafon", abajo=True)
    frente(P, x0 + c, x1 - c, y0 + c, z - baja - 0.001, z - 0.012, "luz_indirecta"); atras(P, x0 + c, x1 - c, y1 - c, z - baja - 0.001, z - 0.012, "luz_indirecta")
    derecha(P, x0 + c, y0 + c, y1 - c, z - baja - 0.001, z - 0.012, "luz_indirecta"); izquierda(P, x1 - c, y0 + c, y1 - c, z - baja - 0.001, z - 0.012, "luz_indirecta")
    g, zg = min(1.5, 0.42 * min(x1 - x0 - 2 * c, y1 - y0 - 2 * c)), z - 0.0135                    # el baño de luz se va apagando hacia el centro
    X0, X1, Y0, Y1 = x0 + c, x1 - c, y0 + c, y1 - c
    P.quad((X0 + g, Y0 + g, zg), (X1 - g, Y0 + g, zg), (X1, Y0, zg), (X0, Y0, zg), "luz_degradada", uv=((0, 0), (1, 0), (1, 1), (0, 1)))
    P.quad((X1 - g, Y1 - g, zg), (X0 + g, Y1 - g, zg), (X0, Y1, zg), (X1, Y1, zg), "luz_degradada", uv=((0, 0), (1, 0), (1, 1), (0, 1)))
    P.quad((X1 - g, Y0 + g, zg), (X1 - g, Y1 - g, zg), (X1, Y1, zg), (X1, Y0, zg), "luz_degradada", uv=((0, 0), (1, 0), (1, 1), (0, 1)))
    P.quad((X0 + g, Y1 - g, zg), (X0 + g, Y0 + g, zg), (X0, Y0, zg), (X0, Y1, zg), "luz_degradada", uv=((0, 0), (1, 0), (1, 1), (0, 1)))
    if luz:                                                       # la luz real va a media altura: pegada al plafón lo quemaba
        P.ancla("luz", (x0 + x1) / 2, (y0 + y1) / 2, z - 1.60, zona=zona or "sala", tipo="indirecta")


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


def escalones(P, x0, x1, y_alto, z_alto, n, dir_y=-1, huella=0.34, peralte=0.15, mat="travertino", fondo=2.0, luz=True):
    """Escalinata que baja desde (y_alto, z_alto) en la dirección dir_y."""
    for i in range(n):
        ya = y_alto + dir_y * i * huella
        yb = y_alto + dir_y * (i + 1) * huella
        P.caja(x0, x1, ya, yb, z_alto - (i + 1) * peralte - fondo, z_alto - (i + 1) * peralte, mat)
    if luz:                                                                              # luz de escalón, con párpado: en el primer peralte y luego cada cinco
        for i in range(0, n, 5):
            k = max(1, round((x1 - x0) / 5.0))
            for q in range(k):
                luminaria(P, "escalon", x0 + (q + 0.5) * (x1 - x0) / k, y_alto + dir_y * (i * huella + 0.004), z_alto - i * peralte - 0.115, rz=PI if dir_y < 0 else 0.0, alto=0.36, zona="escalinata")


def mata(P, x, y, z, r=0.4, mat="hoja", alto=0.85):
    """Mata de follaje: de lejos, una bola de 80 triángulos; de cerca la cubre el conjunto «jardin_mata» con ramas
    escaneadas (la bola queda como corazón oscuro)."""
    var = {"hoja": "A", "hoja_clara": "B", "flor_buganvilia": "C", "flor_blanca": "D"}.get(mat)
    q = 0.62 if var else 1.0
    n, v = 9, 5                                  # bola a mano: las esferas de Blender invalidan las anclas ya puestas
    co = [(x + r * q * math.sin(PI * j / v) * math.cos(2 * PI * i / n), y + r * q * math.sin(PI * j / v) * math.sin(2 * PI * i / n), z + r * alto * (0.50 - q * math.cos(PI * j / v))) for j in range(1, v) for i in range(n)]
    k = len(co); co += [(x, y, z + r * alto * (0.50 - q)), (x, y, z + r * alto * (0.50 + q))]
    P.malla(co, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(v - 2) for i in range(n)]
            + [(k, (i + 1) % n, i) for i in range(n)] + [(k + 1, (v - 2) * n + i, (v - 2) * n + (i + 1) % n) for i in range(n)], mat, suave=True)
    if var:
        conjunto(P, "jardin_mata", x, y, z, rz=(x * 7.3 + y * 3.1) % (2 * PI), var=var)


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


def maceta(P, x=0, y=0, z=0, r=0.22, alto=0.45, planta=None, h=1.1, mat="barro"):
    """Maceta de barro torneada; la planta (hojas escaneadas) la pone el conjunto «jardin_maceta», a escala de `h`.
    `planta` fija la especie: A platanera, B kentia, C ficus, D oreja de elefante (si se omite, sale por posición)."""
    tubo_perfil(P, x, y, z, alto, r, [(0, 0.66), (0.03, 0.70), (0.80, 0.93), (0.82, 1.0), (0.97, 1.02), (1.0, 0.99), (1.0, 0.90), (0.92, 0.88)], mat, seg=20)
    P.disco(x, y, z + alto * 0.93, r * 0.89, "tierra", seg=16)
    sombra(P, x - r * 0.6, x + r * 0.6, y - r * 0.6, y + r * 0.6, z, m=r * 0.6)
    conjunto(P, "jardin_maceta", x, y, z + alto * 0.92, rz=(x * 5.1 + y * 2.3) % (2 * PI), var=planta or "ABCD"[int(abs(x) * 1.7 + abs(y) * 0.9 + h * 3) % 4], esc=round(h / 1.9, 2))


def florero(P, x=0, y=0, z=0, h=0.5, flores="flores", mat="ceramica"):
    """Florero de cerámica con ramo (orquídeas / flores tropicales)."""
    P.cilindro(x, y, z, z + h * 0.45, h * 0.11, mat, seg=6, r2=h * 0.07, tapas=False)
    w = h * 0.42
    for a in (0.5, 0.5 + PI / 2):
        dx, dy = math.cos(a) * w, math.sin(a) * w
        P.quad((x - dx, y - dy, z + h * 0.36), (x + dx, y + dy, z + h * 0.36), (x + dx, y + dy, z + h * 1.25), (x - dx, y - dy, z + h * 1.25), flores, uv=True)


# ── Lámparas ────────────────────────────────────────────────────────────────────────────────
def pantalla(P, x, y, z0, z1, r0, r1, seg=16):
    """Pantalla de lino: cuerpo translúcido (UV 0..1 a lo alto: el foco se adivina adentro), vivo arriba y abajo, y el
    foco con su arillo, que se ven si uno se asoma."""
    f = [[(x + r * math.cos(2 * PI * i / seg), y + r * math.sin(2 * PI * i / seg), z) for i in range(seg + 1)] for z, r in ((z0, r0), (z1, r1))]
    tira(P, f, "pantalla_lino", uv=lambda i, j: (j / seg, float(i)))
    for z, r in ((z0, r0), (z1, r1)):
        q = [[(x + rr * math.cos(2 * PI * i / seg), y + rr * math.sin(2 * PI * i / seg), zz) for i in range(seg + 1)] for zz, rr in ((z - 0.005, r + 0.0015), (z + 0.005, r + 0.0015))]
        tira(P, q, "lino")
    zb = z0 + (z1 - z0) * 0.40
    P.cilindro(x, y, zb - 0.05, zb - 0.015, 0.014, "bronce", seg=6, tapas=False)
    P.cilindro(x, y, zb - 0.015, zb + 0.045, 0.020, "luz_foco", seg=8, r2=0.028)
    for i in range(3):                                            # araña que sostiene la pantalla
        a = 2 * PI * i / 3
        P.quad((x, y, z1 - 0.020), (x + r1 * math.cos(a), y + r1 * math.sin(a), z1 - 0.006), (x + r1 * math.cos(a), y + r1 * math.sin(a), z1 - 0.003), (x, y, z1 - 0.016), "bronce")


def halo(P, x, y, z, ancho, alto, rz=0.0, mat="halo_lampara", sep=0.004):
    """Mancha de luz sobre un muro (2 triángulos, suma): `halo_lampara` = resplandor de una pantalla; `halo_foco` = la
    concha que dibuja un foco del plafón sobre el muro (z = su punta de arriba). De día no se ve."""
    if mat == "halo_foco":
        P.panel(x, y, z - alto, z, ancho, mat, rz=rz, uv=True, sep=sep)
    else:
        P.panel(x, y, z - alto / 2, z + alto / 2, ancho, mat, rz=rz, uv=True, sep=sep)


def lampara_mesa(P, x=0, y=0, z=0, zona=None, alto=0.46, ancla=True):
    """Lámpara de mesa: base de bronce, cuerpo de cerámica torneado, cuello de latón y pantalla cónica de lino."""
    P.cilindro(x, y, z, z + alto * 0.035, alto * 0.16, "bronce", seg=12, r2=alto * 0.15)
    tubo_perfil(P, x, y, z + alto * 0.035, alto * 0.42, alto * 0.18, ((0.0, 0.62), (0.18, 0.88), (0.38, 1.0), (0.60, 0.88), (0.82, 0.48), (1.0, 0.20)), "ceramica", 14)
    P.cilindro(x, y, z + alto * 0.44, z + alto * 0.62, alto * 0.020, "bronce", seg=6, tapas=False)
    pantalla(P, x, y, z + alto * 0.52, z + alto, alto * 0.34, alto * 0.25, seg=18)
    if ancla:
        P.ancla("luz", x, y, z + alto * 0.8, zona=zona or "sala", tipo="lampara")


def lampara_pie(P, x=0, y=0, z=0, zona=None, alto=1.6, ancla=True):
    sombra(P, x - 0.1, x + 0.1, y - 0.1, y + 0.1, z, m=0.13)
    P.cilindro(x, y, z, z + 0.025, 0.15, "bronce", seg=20, r2=0.14)
    P.cilindro(x, y, z, z + alto - 0.26, 0.012, "bronce", seg=8, tapas=False)
    pantalla(P, x, y, z + alto - 0.36, z + alto, 0.23, 0.17, seg=22)
    P.caja(x + 0.055, x + 0.059, y - 0.002, y + 0.002, z + alto - 0.52, z + alto - 0.34, "bronce", sin="Z"); P.cilindro(x + 0.057, y, z + alto - 0.545, z + alto - 0.52, 0.007, "bronce", seg=6)   # cadenita del apagador
    if ancla:
        P.ancla("luz", x, y, z + alto - 0.15, zona=zona or "sala", tipo="lampara")


AL_AIRE = ("terraza", "azotea", "gala", "bar_agua", "bar_alberca", "jardin", "muelle")      # zonas sin muros: ahí la luz sólo puede ir hacia abajo


def repisa_luz(P, x, y, z, ancho, rz=0.0, vuelo=0.09, mat="nogal"):
    """Ceja con la luz escondida abajo, para bañar un botellero o un mostrador al aire libre: la fuente mira al piso
    y desde enfrente sólo se ve la madera. (x, y) = pie del muro; rz = hacia dónde ve (0 = +Y); z = canto de arriba."""
    c, s = math.cos(rz), math.sin(rz); p = lambda u, v, h: (x + u * c - v * s, y + u * s + v * c, z + h); a = ancho / 2
    P.quad(p(-a, 0, 0), p(a, 0, 0), p(a, vuelo, 0), p(-a, vuelo, 0), mat)                                        # canto de arriba
    P.quad(p(a, vuelo, -0.055), p(-a, vuelo, -0.055), p(-a, vuelo, 0), p(a, vuelo, 0), mat)                      # frente, más bajo que la luz
    P.quad(p(-a, vuelo, -0.055), p(a, vuelo, -0.055), p(a, vuelo - 0.012, -0.055), p(-a, vuelo - 0.012, -0.055), mat)
    P.quad(p(-a, vuelo - 0.012, -0.055), p(a, vuelo - 0.012, -0.055), p(a, vuelo - 0.012, -0.018), p(-a, vuelo - 0.012, -0.018), mat)
    P.quad(p(-a, vuelo - 0.012, -0.018), p(a, vuelo - 0.012, -0.018), p(a, 0, -0.018), p(-a, 0, -0.018), "luz_botellero")

def luminaria(P, tipo, x, y, z, rz=0.0, alto=None, fuerza=None, dibuja=None, zona="terraza"):
    """Una luminaria de la familia de cielo oscuro. Aquí sólo se dice cuál y dónde: el cuerpo, la luz y el charco los pone la web
    (web/mundo/js/luz/luminarias.js, tabla TIPOS). (x, y, z) = su base si va parada, o la boca de la copa si cuelga; rz = hacia dónde ve;
    `alto` = metros de ese punto al piso que alumbra; dibuja=False si la lámpara ya está modelada en el edificio;
    `zona` = su circuito: todas las de una zona se prenden y se apagan juntas."""
    P.ancla("luminaria", x, y, z, rz=rz, tipo=tipo, alto=alto, fuerza=fuerza, dibuja=dibuja, zona=zona)


def campana(P, x, y, zl, r, zona="terraza", mat="bronce_oscuro", alto=2.2):
    """Copa de metal cerrada por arriba, con la fuente hundida: lo que cuelga al aire libre. `zl` = su boca."""
    h = r * 0.95
    tubo_perfil(P, x, y, zl, h, r, ((0.0, 1.0), (0.10, 0.98), (0.40, 0.80), (0.66, 0.46), (0.80, 0.20), (1.0, 0.13)), mat, 14)
    P.disco(x, y, zl + h, r * 0.14, mat, seg=8)
    P.disco(x, y, zl + h * 0.46, r * 0.50, "luz_foco", seg=10)
    luminaria(P, "oculta", x, y, zl, alto=alto, dibuja=False, zona=zona)


def lampara_colgante(P, x=0, y=0, z=0, cuelga=1.0, r=0.3, mat="ratan", zona=None, ancla=True):
    """Lámpara colgante de ratán tejido: `z` es el techo; la pantalla queda `cuelga` metros abajo. Cerrada por arriba siempre; al aire
    libre (AL_AIRE) es una campana de bronce que sólo alumbra hacia abajo."""
    zl = z - cuelga
    P.caja(x - 0.006, x + 0.006, y - 0.006, y + 0.006, zl + r * 0.8, z, "negro", sin="zZ")
    if zona in AL_AIRE:
        campana(P, x, y, zl, r, zona)
    else:
        P.cilindro(x, y, zl, zl + r * 0.9, r, mat, seg=8, r2=r * 0.35, tapas=False)
        P.disco(x, y, zl + r * 0.9, r * 0.36, "negro", seg=8)
        P.disco(x, y, zl + r * 0.3, r * 0.6, "luz_foco", seg=6)
    if ancla:
        P.ancla("luz", x, y, zl, zona=zona or "sala", tipo="colgante")


def linterna(P, x=0, y=0, z=0, alto=0.5, zona="terraza"):
    """Vela con capelo de latón (terrazas y andadores): el sombrero es más ancho que el cuerpo y tapa la flama desde arriba."""
    luminaria(P, "capelo" if alto < 0.4 else "farolillo", x, y, z, rz=(x * 7.1 + y * 3.3) % 6.28, zona=zona)


def farol(P, x=0, y=0, z=0, alto=3.2, rz=0.0, zona="jardin"):
    """Farol de camino o de muelle, de la misma familia: báculo con campana. Alumbra hacia donde ve `rz`."""
    luminaria(P, "poste" if alto > 2.8 else "baculo", x, y, z, rz=rz, zona=zona)


def antorcha(P, x, y, z, var="A", zona="fuego"):
    """Antorcha de latón de la villa con su sombrerete de cobre: el fuego se ve, el cielo no lo recibe."""
    conjunto(P, "villa_antorcha", x, y, z, var=var)
    luminaria(P, "antorcha", x, y, z + 1.52, rz=(x + y) % 6.28, alto=1.52, zona=zona)


def llama(P, x, y, z, alto=0.6):
    """Fuego: tres láminas cruzadas; las lenguas las mueve el sombreador «luz_fuego» de la web."""
    w = alto * 0.46
    for a in (0.4, 0.4 + PI / 3, 0.4 + 2 * PI / 3):
        dx, dy = math.cos(a) * w, math.sin(a) * w
        P.quad((x - dx, y - dy, z), (x + dx, y + dy, z), (x + dx, y + dy, z + alto), (x - dx, y - dy, z + alto), "luz_fuego", uv=[(0, 1), (1, 1), (1, 0), (0, 0)])


def brasero(P, x=0, y=0, z=0, r=0.6):
    """Fogatero de piedra con fuego."""
    P.cilindro(x, y, z, z + 0.42, r, "piedra_oscura", seg=14)
    P.cilindro(x, y, z + 0.42, z + 0.44, r * 0.78, "luz_brasa", seg=14)
    for i in range(5):                                          # leños recargados unos en otros sobre las brasas
        a, g = i * 2 * PI / 5 + 0.3, P.inicio()
        P.cilindro(0, 0, 0, r * 0.78, 0.05, "madera_oscura", seg=7, r2=0.036)
        P.mueve_desde(g, (x + math.sin(a) * r * 0.60, y - math.cos(a) * r * 0.60, z + 0.45), a, rx=-0.92)
    llama(P, x, y, z + 0.45, alto=r * 1.5)
    P.ancla("luz", x, y, z + 0.8, zona="fuego", tipo="fuego"); luminaria(P, "fogata", x, y, z, fuerza=round(min(1.0, 0.3 + r * 0.7), 2), dibuja=False, zona="fuego")


def apagador(P, x, y, z, rz=0.0, zona="sala"):
    """Placa de apagador en el muro (a 1.15 m del piso); rz = hacia dónde ve. Esta lámina es la de lejos: de cerca, las dos
    teclas de verdad las pone la web encima (luz/apagadores.js) y ahí se dice qué circuito prende cada una."""
    P.panel(x, y, z + 1.075, z + 1.225, 0.17, "apagador", rz=rz, uv=True, sep=0.006)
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
    """Ya no dibuja nada: las obras las cuelga capa_arte (todas distintas, con marco y luz) donde herramientas/arte/muros.py
    encuentra muro libre. La llamada se queda para marcar en el plano dónde se pensó un cuadro."""


def tira(P, filas, mat, suave=True, uv=None):
    """Superficie cosida fila por fila (cada fila, la misma cantidad de puntos). `uv(i, j)` = UV propias del punto."""
    mi = P._mi(mat)
    vs = [P._anota([P.bm.verts.new(p) for p in f]) for f in filas]
    for i in range(len(filas) - 1):
        for j in range(len(filas[0]) - 1):
            esq = ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))
            f = P.bm.faces.new([vs[a][b] for a, b in esq])
            f.material_index = mi; f.smooth = suave; f[P._fija] = 1
            if uv:
                f[P._uvf] = 1
                for lazo, (a, b) in zip(f.loops, esq):
                    lazo[P._uv].uv = uv(a, b)


def _onda(P, a0, a1, fijo, z0, z1, eje, mat, n, fondo, k=4, filas=2, omega=0.13):
    """Tela colgada en onda francesa: `n` pliegues parejos de `k` tramos. Arriba la onda la marca el carrito y es exacta;
    hacia abajo la tela pesa, los pliegues se abren, se desfasan tantito y se redondean en «omega». Con `filas` ≥ 4 lleva
    dobladillo de 10 cm (tela doble). `omega` = cuánto se dobla sobre sí mismo cada pliegue (la que se corre: menos de 0.08, o al estirarse enseña el doblez). Las UV van en metros de tela y la altura cuenta desde el riel (la brisa la usa)."""
    m, alto = n * k, z1 - z0
    paso = (a1 - a0) / n
    if filas <= 2:
        zs = [(z1, 0.0, 0.0), (z0, 1.0, 0.0)]
    else:
        zs = [(z1, 0.0, 0.0), (z1 - 0.10, 0.10, 0.0)] + [(z1 - 0.10 - (alto - 0.20) * q / (filas - 3), 0.10 + 0.86 * q / (filas - 3), 0.0) for q in range(1, filas - 3)]
        zs += [(z0 + 0.102, 0.96, 0.0), (z0 + 0.098, 0.96, 0.0045), (z0, 1.0, 0.0045)]
    puntos = []
    for z, h, gordo in zs:
        fila = []
        for i in range(m + 1):
            t = i / m
            c = 2 * PI * n * t
            vago = h * (0.30 * math.sin(n * t * 1.7 + a0 * 3.1) + 0.16 * math.sin(n * t * 4.1 + a0))     # cada pliegue cae a su manera
            amp = fondo * (0.80 + 0.30 * h) * (1 + 0.16 * h * math.sin(n * t * 2.3 + a0 * 5))
            s = math.sin(c + vago)
            d = amp * math.copysign(abs(s) ** 0.80, s)
            d += math.copysign(gordo, d)
            a = a0 + (a1 - a0) * t + paso * omega * h * math.sin(2 * (c + vago))
            fila.append((a, fijo + d, z) if eje == "x" else (fijo + d, a, z))
        puntos.append(fila)
    arco = [0.0]
    for p, q in zip(puntos[0], puntos[0][1:]):
        arco.append(arco[-1] + math.dist(p, q))
    tira(P, puntos[::-1], mat, uv=lambda i, j: (arco[j], puntos[::-1][i][j][2] - z1))


def tv(P, x, y, z, rz=0.0, ancho=1.45, consola=2.0, zona=None, vestir=None):
    """Pantalla delgada en el muro con el océano puesto (material «pantalla_mar») y consola debajo: cajones con frente
    de listones, cubierta de piedra a 62 cm y patas de bronce. `vestir` = variante (A…D, o "" para que la web elija)
    pone encima el control, la bocina, libros y flores (conjunto `consola_tele`)."""
    g = P.inicio()
    alto, a = ancho * 9 / 16, ancho / 2
    zc = 1.05
    P.caja(-a * 0.5, a * 0.5, 0.0, 0.022, zc + 0.12, zc + alto - 0.12, "negro", sin="yY")
    P.bloque(-a - 0.007, a + 0.007, 0.020, 0.045, zc - 0.010, zc + alto + 0.007, "negro", r=0.006, sin="")
    frente(P, -a, a, 0.0462, zc, zc + alto, "pantalla_mar", uv=True)
    if consola:
        c = consola / 2
        sombra(P, -c, c, 0.0, 0.40)
        P.caja(-c, c, 0.0, 0.40, 0.20, 0.594, "nogal", sin="yZY"); P.bloque(-c - 0.012, c + 0.012, 0.0, 0.43, 0.594, 0.62, "marmol", r=0.006, sin="y")
        n = max(2, round(consola / 0.72))
        for i in range(n):
            xa, xb = -c + i * consola / n, -c + (i + 1) * consola / n
            frente(P, xa + 0.006, xb - 0.006, 0.401, 0.212, 0.584, "lambrin" if i % 2 == 0 else "nogal")
            jaladera(P, (xa + xb) / 2, 0.40, 0.535, largo=0.16)
        guarda(P, "consola_tele", [("c", -c + i * consola / n + 0.006, -c + (i + 1) * consola / n - 0.006, 0.212, 0.584, 0.401, "lambrin" if i % 2 == 0 else "nogal", (0.16, 0.535, "bronce")) for i in range(n)], 0.38)
        frente(P, -c, c, 0.398, 0.20, 0.594, "negro")
        for sx in (-c + 0.10, c - 0.10):
            for sy in (0.05, 0.35):
                P.caja(sx - 0.014, sx + 0.014, sy - 0.014, sy + 0.014, 0.0, 0.20, "bronce", sin="zZ")
        if vestir is not None:
            conjunto(P, "consola_tele", 0, 0.215, 0.62, var=vestir or None)
    P.mueve_desde(g, (x, y, z), rz)


def cortina(P, a0, a1, fijo, z0, z1, eje="x", mat="cortina", pliegues=None, fondo=0.07, riel=False, velo=None, baston=True):
    """Cortina de onda francesa con caída de `z1` a `z0`: tela con peso, dobladillo, carritos y riel de bronce.
    `riel` = (a, b) dibuja el riel entre esas dos posiciones, con sus tapas; `velo` = (a, b) agrega el visillo
    translúcido corrido, 7 cm detrás (hacia el cristal) y con su propio riel. `baston` = varilla para correrla a mano."""
    n = pliegues or max(3, round(abs(a1 - a0) / 0.13))
    _onda(P, a0, a1, fijo, z0, z1 - 0.030, eje, mat, n, fondo * 0.75, k=6, filas=6)
    pasos = [(a0 + (a1 - a0) * (i + 0.25) / n, fijo) for i in range(n)]
    if velo:
        nv = max(3, round(abs(velo[1] - velo[0]) / 0.115))
        _onda(P, velo[0], velo[1], fijo + 0.075, z0 + 0.005, z1 - 0.030, eje, "velo", nv, 0.034, k=6 if nv <= 10 else 4, filas=6 if nv <= 10 else 4)
        pasos += [(velo[0] + (velo[1] - velo[0]) * (i + 0.25) / nv, fijo + 0.075) for i in range(nv)]
    q = (lambda a, f: (a, f)) if eje == "x" else (lambda a, f: (f, a))
    def barra(u0, u1, f0, f1, za, zb, m_, sin=""):
        (xa, ya), (xb, yb) = q(u0, f0), q(u1, f1)
        P.caja(xa, xb, ya, yb, za, zb, m_, sin=sin)
    for a, f in pasos:                                             # carritos: de cada uno nace una onda
        barra(a - 0.004, a + 0.004, f - 0.004, f + 0.004, z1 - 0.034, z1 - 0.003, "bronce", sin="zZ")
    if baston:
        u = a1 if abs(a1) < abs(a0) else a0
        barra(u - 0.004, u + 0.004, fijo - 0.066, fijo - 0.058, z1 - 1.25, z1 - 0.03, "bronce", sin="Z")
    if riel:
        for f in ((fijo, fijo + 0.075) if velo else (fijo,)):
            barra(riel[0], riel[1], f - 0.012, f + 0.012, z1 - 0.004, z1 + 0.018, "bronce")
            for u in riel:
                barra(u - 0.006, u + 0.006, f - 0.017, f + 0.017, z1 - 0.009, z1 + 0.020, "bronce", sin="Z")


# ── Vanos: cortinas, persianas y ventanales con motor ───────────────────────────────────────
# Las piezas de aquí abajo dibujan la mecánica (riel, tambor, cable, polea, carritos, guías) y declaran su ancla `vano`; quien las mueve es
# web/mundo/js/objetos/capa_vanos.js. Lo que corre va en `cortina`, `velo`, `persiana`, `vidrio_corre` y `bronce_corre`: sólo esos materiales saben
# moverse (materiales/mando.js). Marco propio: (x, y, z) = centro del hueco, en el piso; +Y = hacia el cristal; `rz` lo gira.
def _tubo(P, x0, x1, y, z, r, mat, seg=12, tapas=True):
    """Cilindro acostado a lo largo de X."""
    g = P.inicio(); P.cilindro(0, 0, 0, x1 - x0, r, mat, seg=seg, tapas=tapas); P.mueve_desde(g, (x0, y, z), rz=-PI / 2, rx=-PI / 2)


def _riel(P, h, y, zt, motor):
    """Riel con su cable de ida y vuelta: en una punta el motor (tubo colgado; su tambor lo pone y lo gira la web), en la otra la polea."""
    P.caja(-h, h, y - 0.012, y + 0.012, zt, zt + 0.022, "bronce")
    for s in (-1, 1): P.caja(s * h - 0.006, s * h + 0.006, y - 0.017, y + 0.017, zt - 0.004, zt + 0.025, "bronce", sin="Z")
    xm, xp = motor * (h - 0.036), -motor * (h - 0.036)
    for q in (-0.022, 0.022): P.caja(min(xm, xp), max(xm, xp), y + q - 0.0014, y + q + 0.0014, zt - 0.0195, zt - 0.0167, "acero", sin="xX")
    P.cilindro(xm, y, zt - 0.262, zt - 0.046, 0.021, "bronce", seg=12); P.cilindro(xm, y, zt - 0.268, zt - 0.262, 0.017, "bronce_oscuro", seg=12)
    P.cilindro(xm, y, zt - 0.046, zt - 0.040, 0.030, "bronce", seg=14)
    for a in (xm, xp): P.cilindro(a, y, zt - 0.003, zt, 0.030, "bronce", seg=14)


def _hojas_tela(P, h, y, zt, n, w, fondo, mat, k, filas, grueso, bajo):
    """Las dos hojas de una tela con sus carritos; el que va al frente de cada hoja muerde el cable (la izquierda el tramo de adelante, la derecha el de atrás)."""
    for s in (-1, 1):
        a = -h + 0.074 if s < 0 else h - 0.074 - w
        _onda(P, a, a + w, y, bajo, zt - 0.030, "x", mat, n, fondo, k=k, filas=filas, omega=0.05)
        for i in range(n):
            c = a + (i + 0.5) * w / n
            P.caja(c - grueso, c + grueso, y - grueso, y + grueso, zt - 0.034, zt - 0.001, "bronce_corre", sin="zZ")
        c = a + ((n - 0.5) if s < 0 else 0.5) * w / n
        P.caja(c - 0.007, c + 0.007, y - (0.027 if s < 0 else 0.004), y + (0.004 if s < 0 else 0.027), zt - 0.024, zt - 0.012, "bronce_corre")


def cortinaje(P, x, y, z, ancho, alto, rz=0.0, zona="", telas=("cortina", "velo"), motor=1):
    """Cortina de onda francesa en dos hojas, de muro a muro, con su velo atrás (10 cm hacia el cristal). Cada tela con su riel, su motor y su cable: un
    solo tambor junta o separa las dos hojas. La cortina nace recogida y el velo a media caída. `telas` = cuáles lleva (un spa, sólo el velo)."""
    g = P.inicio(); h = ancho / 2; zt = alto
    n = max(4, math.ceil((h + 0.03) / 0.205)); w = n * 0.047; fina = n <= 20
    if "cortina" in telas:
        _hojas_tela(P, h, 0.0, zt, n, w, 0.050, "cortina", 6 if fina else 5, 6 if fina else 4, 0.004, 0.0); _riel(P, h, 0.0, zt, motor)
        P.ancla("vano", 0, 0, 0, rz=0, zona=zona, tipo="cortina", h=round(h - 0.074, 4), alto=round(zt, 4), n=n, w=round(w, 4), wo=round(w, 4), m=round(h - 0.036, 4), lado=motor)
    if "velo" in telas:
        n = max(5, math.ceil((h + 0.02) / 0.165)); w = n * 0.082
        _hojas_tela(P, h, 0.10, zt, n, w, 0.032, "velo", 6 if fina else 5, 4, 0.003, 0.005); _riel(P, h, 0.10, zt, -motor)
        P.ancla("vano", 0, 0.10, 0, rz=0, zona=zona, tipo="velo", h=round(h - 0.074, 4), alto=round(zt, 4), n=n, w=round(w, 4), wo=round(n * 0.036, 4), m=round(h - 0.036, 4), lado=-motor)
    P.mueve_desde(g, (x, y, z), rz)


def persiana(P, x, y, z, ancho, alto, rz=0.0, zona="", pan=2.6, motor=1):
    """Persiana enrollable de lino técnico en paños: un solo tubo con su motor de punta a punta, la tela que baja por el lado del cristal con su
    contrapeso de bronce, y a cada lado de cada paño un cable de acero que la guía hasta el piso. Nace enrollada, con 20 cm a la vista."""
    g = P.inicio(); h = ancho / 2; m = max(1, round(ancho / pan)); a = (ancho - 0.12) / m; zc = alto - 0.075; yt = 0.040; cae, pesa = 0.20, 0.026
    _tubo(P, -h + 0.02, h - 0.02, 0, zc, 0.020, "bronce_oscuro", seg=10, tapas=False)
    _tubo(P, motor * (h - 0.050) - 0.030, motor * (h - 0.050) + 0.030, 0, zc, 0.032, "bronce", seg=14)                       # cabeza del motor
    for i in range(m + 1):                                         # ménsulas: abrazan el tubo y cuelgan del plafón
        c = -h + 0.06 + i * a; P.bloque(c - 0.006, c + 0.006, -0.040, 0.040, zc - 0.036, alto, "bronce", r=0.003, sin="Z")
    zb = zc - cae
    for i in range(m):
        x0, x1 = -h + 0.06 + i * a + 0.028, -h + 0.06 + (i + 1) * a - 0.028; v = cae / 0.35; L = (x1 - x0) / 0.35
        P.quad((x1, yt, zb), (x0, yt, zb), (x0, yt, zc), (x1, yt, zc), "persiana", uv=((L, 0), (0, 0), (0, v), (L, v)))
        P.bloque(x0 - 0.004, x1 + 0.004, yt - 0.010, yt + 0.010, zb - pesa, zb + 0.002, "bronce_corre", r=0.003)
        for s, c in ((1, x0 - 0.012), (-1, x1 + 0.012)):
            P.caja(c - 0.0014, c + 0.0014, yt - 0.0014, yt + 0.0014, 0.012, alto, "acero", sin="zZ"); P.cilindro(c, yt, 0.0, 0.014, 0.011, "bronce", seg=8)
            P.caja(min(c - s * 0.004, c + s * 0.014), max(c - s * 0.004, c + s * 0.014), yt - 0.005, yt + 0.005, zb - pesa + 0.006, zb - 0.004, "bronce_corre")      # orejita que corre por el cable
    P.ancla("vano", 0, yt, 0, rz=0, zona=zona, tipo="persiana", h=round(h, 4), alto=round(alto, 4), zc=round(zc, 4), a=cae, b=pesa, viaje=round(zb - pesa - 0.004, 4), pan=m, an=round(a, 4), lado=motor)
    P.mueve_desde(g, (x, y, z), rz)


def ventanal(P, x, y, z, hueco, alto, rz=0.0, zona="", hojas=2, lado=-1, tope=0.02, desde=0.075):
    """Cierra el hueco de un muro de cristal con hojas corredizas de piso a techo que se guardan sobre el paño fijo de junto. `hojas` = 2 (se
    encuentran en medio) o 1 (se guarda del `lado` −1 izquierdo o +1 derecho). Riel de piso al ras, riel de arriba con banda, motor y polea,
    ruedas a la vista y jaladera larga por las dos caras. (x, y) = centro del hueco en el plano del cristal; corren `desde` más afuera."""
    g = P.inicio(); q = hueco / 2; e = desde; zt, z0 = alto - 0.075, 0.016
    def hoja(a, b, canto):                                         # canto = la orilla que llega: ahí va la jaladera
        t = 0.042
        P.caja(a + t, b - t, e - 0.005, e + 0.005, z0 + 0.06, zt - t, "vidrio_corre", sin="xXzZ")
        for u in (a, b - t): P.bloque(u, u + t, e - 0.020, e + 0.020, z0, zt, "bronce_corre", r=0.004, sin="")
        P.caja(a + t, b - t, e - 0.020, e + 0.020, z0, z0 + 0.06, "bronce_corre", sin="xX"); P.caja(a + t, b - t, e - 0.020, e + 0.020, zt - t, zt, "bronce_corre", sin="xX")
        c = b - t / 2 if canto > 0 else a + t / 2
        for s in (-1, 1):
            P.bloque(c - 0.009, c + 0.009, e + s * 0.046 - 0.007, e + s * 0.046 + 0.007, 0.72, 1.42, "bronce_corre", r=0.004)
            for zz in (0.80, 1.34): P.caja(c - 0.006, c + 0.006, min(e + s * 0.018, e + s * 0.042), max(e + s * 0.018, e + s * 0.042), zz - 0.006, zz + 0.006, "bronce_corre", sin="yY")
        for u in (a + 0.16, b - 0.16):                             # carro con sus dos ruedas
            P.caja(u - 0.050, u + 0.050, e - 0.004, e + 0.004, zt - 0.002, zt + 0.030, "bronce_corre", sin="z")
    if hojas == 2:
        w = q + 0.05; hoja(-q - w, -q, 1); hoja(q, q + w, -1); X0, X1 = -q - w - 0.02, q + w + 0.02
        P.ancla("vano", 0, e, 0, rz=0, zona=zona, tipo="ventanal", a=round(q - 0.001, 4), b=round(q + w + 0.001, 4), viaje=round(-(q - 0.001), 4), par=1, alto=round(alto, 4), q=round(q, 4), z1=round(zt + 0.032, 4))
    else:
        w = hueco + 0.05 + tope; c = lado * (q + w / 2)
        hoja(c - w / 2, c + w / 2, -lado); X0, X1 = (c - w / 2 - 0.02, q + tope) if lado < 0 else (-q - tope, c + w / 2 + 0.02)
        P.ancla("vano", c, e, 0, rz=PI / 2 * lado, zona=zona, tipo="ventanal", a=round(-w / 2 - 0.001, 4), b=round(w / 2 + 0.001, 4), viaje=round(hueco + tope, 4), par=0, alto=round(alto, 4), q=round(q, 4), z1=round(zt + 0.032, 4))
    P.caja(X0, X1, e - 0.024, e + 0.024, 0.0, 0.010, "bronce_oscuro", sin="z"); P.caja(X0, X1, e - 0.003, e + 0.003, 0.010, 0.017, "bronce", sin="z")       # guía de piso
    P.caja(X0, X1, e - 0.030, e + 0.030, alto - 0.030, alto, "bronce_oscuro"); P.caja(X0, X1, e + 0.024, e + 0.030, alto - 0.062, alto - 0.030, "bronce_oscuro", sin="Z")
    P.caja(X0, X1, e - 0.006, e + 0.006, alto - 0.045, alto - 0.040, "bronce", sin="xX")                                                                # la vía donde ruedan
    P.caja(X0 + 0.03, X1 - 0.03, e - 0.0190, e - 0.0160, alto - 0.036, alto - 0.033, "acero", sin="xX"); P.caja(X0 + 0.03, X1 - 0.03, e - 0.0190, e - 0.0160, alto - 0.064, alto - 0.061, "acero", sin="xX")
    P.bloque(X0, X0 + 0.20, e - 0.030, e + 0.024, alto - 0.074, alto - 0.030, "bronce", r=0.004, sin="Z")                                              # motor
    P.mueve_desde(g, (x, y, z), rz)


def mando(P, x, y, z, rz=0.0, zona="", de=("cortina", "velo", "ventanal"), pie=False):
    """Botonera de los vanos de una zona, a la altura de la mano: (x, y, z) = el muro y su piso; rz = hacia dónde ve. Una columna por función,
    con su nombre arriba y sus dos botones; la dibuja la web (capa_vanos.js). Van dos por cuarto: junto a la ventana y junto a la cama o la entrada.
    `pie` = donde todo es cristal y no hay muro: un poste de bronce con su placa atrás."""
    if pie:
        g = P.inicio(); w = 0.055 * len(de) + 0.008
        P.cilindro(0, 0, 0, 0.012, 0.13, "bronce", seg=20); P.bloque(-0.018, 0.018, -0.012, 0.012, 0.012, 1.14, "bronce", r=0.004, sin="zZ"); P.bloque(-w, w, -0.012, 0.0, 1.115, 1.325, "nogal", r=0.004)
        P.mueve_desde(g, (x, y, z), rz)
    P.ancla("mando", x, y, z + 1.22, rz=rz, zona=zona, de=",".join(de))


def tapete(P, x0, x1, y0, y1, z, mat="tapete"):
    """Tapete tejido con 1 cm de grueso (canto propio) y flecos en los dos lados cortos."""
    zt = z + 0.012
    P.piso(x0, x1, y0, y1, zt, mat, uv=True)
    canto = "tapete_fibra"
    frente(P, x0, x1, y1, z - 0.01, zt, canto); atras(P, x0, x1, y0, z - 0.01, zt, canto)
    derecha(P, x1, y0, y1, z - 0.01, zt, canto); izquierda(P, x0, y0, y1, z - 0.01, zt, canto)
    if mat == "tapete":
        f, zf = 0.075, z + 0.004
        if x1 - x0 >= y1 - y0:
            L = (y1 - y0) / 0.24
            P.quad((x1, y1, zt - 0.003), (x1, y0, zt - 0.003), (x1 + f, y0, zf), (x1 + f, y1, zf), "flecos", uv=((0, 1), (L, 1), (L, 0), (0, 0)))
            P.quad((x0, y0, zt - 0.003), (x0, y1, zt - 0.003), (x0 - f, y1, zf), (x0 - f, y0, zf), "flecos", uv=((0, 1), (L, 1), (L, 0), (0, 0)))
        else:
            L = (x1 - x0) / 0.24
            P.quad((x0, y1, zt - 0.003), (x1, y1, zt - 0.003), (x1, y1 + f, zf), (x0, y1 + f, zf), "flecos", uv=((0, 1), (L, 1), (L, 0), (0, 0)))
            P.quad((x1, y0, zt - 0.003), (x0, y0, zt - 0.003), (x0, y0 - f, zf), (x1, y0 - f, zf), "flecos", uv=((0, 1), (L, 1), (L, 0), (0, 0)))


# ── Puertas ───────────────────────────────────────────────────────────────────────────────────────────────────
# Un solo diseño en cuatro tallas (la altura decide): canto matado, ranuras en V de verdad, filete de latón embutido, zoclo de
# bronce y barredera al pie. La hoja va en el edificio; los herrajes (5 bisagras macizas, chapa con cerrojo de 5 pernos y su
# contra) son objetos: herramientas/objetos/conjuntos/puerta.py, con las mismas medidas de aquí abajo.
#          alto hasta, letra, medio grueso, ranuras a lo alto,            zoclo, radio del perno de la bisagra
PUERTAS = ((2.45, 0, 0.024, (0.26, 0.60, 0.86), 0.13, 0.013),
           (2.90, 1, 0.027, (0.25, 0.50, 0.75), 0.16, 0.015),
           (3.90, 2, 0.032, (0.20, 0.40, 0.60, 0.80), 0.20, 0.018),
           (9.90, 3, 0.050, (0.125, 0.25, 0.375, 0.50, 0.625, 0.75, 0.875), 0.34, 0.032))


def talla_puerta(alto):
    return next(t for t in PUERTAS if alto <= t[0])


def _cara_puerta(P, x0, x1, z0, z1, y, s, ranuras, xf, mat, filete="laton"):
    """Una cara de la hoja en y (s = hacia dónde ve): tablas separadas por ranuras en V y un filete de latón de piso a techo en xf."""
    f = frente if s > 0 else atras
    w, h, q, hf = 0.0045, 0.0040, 0.0012, 0.0030                  # media ranura, su hondo, su fondo plano, medio filete
    cols = ((x0, xf - hf), (xf + hf, x1)); zs = [z0] + [r for r in ranuras] + [z1]
    for a, b in cols:
        for i in range(len(zs) - 1):
            za, zb = zs[i] + (w if i else 0), zs[i + 1] - (w if i < len(zs) - 2 else 0); f(P, a, b, y, za, zb, mat)
        for r in ranuras:
            yo = y - s * h; f(P, a, b, yo, r - q, r + q, "negro")
            for zu, zv, yu, yv in ((r - w, r - q, y, yo), (r + q, r + w, yo, y)):
                (P.quad((b, yu, zu), (a, yu, zu), (a, yv, zv), (b, yv, zv), mat) if s > 0 else P.quad((a, yu, zu), (b, yu, zu), (b, yv, zv), (a, yv, zv), mat))
    f(P, xf - hf, xf + hf, y - s * 0.0008, z0, z1, filete)


def puerta(P, x, y, z, ancho=1.0, alto=2.3, rz=0.0, abre=G(82), mat="nogal", vestir=None, doble=False, pasiva=False, tope=True):
    """Hoja de puerta: (x, y) = su canto de las bisagras, a medio grueso; cerrada corre hacia +X local y `abre` la gira
    alrededor del perno de sus bisagras. `vestir` pone lector de tarjeta, mirilla y tarjetón (conjunto `puerta_herrajes`).
    `doble` = es una de dos hojas (no hay jamba del otro lado); `pasiva` = la hoja que recibe los pernos de la otra."""
    _, letra, e, ranuras, zoc, rp = talla_puerta(alto)
    s = 1 if abre >= 0 else -1                                    # hacia qué cara abre: de ese lado van los pernos
    c, z0, zm, xf = 0.0035, 0.012, 1.02 if alto < 3.9 else 1.25, ancho * 0.16
    ax, ay = -0.002, s * (e + rp * 0.55)                          # el eje de giro es el perno, como en una bisagra de verdad
    g = P.inicio()
    for q in (-1, 1): _cara_puerta(P, c, ancho - c, z0, alto - c, q * e, q, [round(alto * r, 4) for r in ranuras], xf, mat)
    izquierda(P, 0.0, -e + c, e - c, z0, alto - c, mat); derecha(P, ancho, -e + c, e - c, z0, alto - c, mat); P.piso(c, ancho - c, -e + c, e - c, alto, mat)
    for q in (-1, 1):                                             # canto matado: agarra la luz en toda la orilla
        u, v = (c, q * e), (0.0, q * (e - c)); m, n = (ancho, q * (e - c)), (ancho - c, q * e)
        for (xa, ya), (xb, yb) in ((u, v), (m, n)) if q > 0 else ((v, u), (n, m)): P.quad((xa, ya, z0), (xb, yb, z0), (xb, yb, alto - c), (xa, ya, alto - c), mat)
        A, B, C, D_ = (c, q * e, alto - c), (ancho - c, q * e, alto - c), (ancho - c, q * (e - c), alto), (c, q * (e - c), alto)
        P.quad(*((B, A, D_, C) if q > 0 else (A, B, C, D_)), mat)
        yz, m_ = q * (e + 0.0016), 0.022                          # zoclo de bronce: cuida la madera de zapatos y maletas
        P.caja(m_, ancho - m_, q * e, yz, 0.020, 0.020 + zoc, "bronce", sin="yz" if q > 0 else "Yz")
    P.caja(0.006, ancho - 0.006, -0.007, 0.007, 0.0, z0 + 0.002, "negro", sin="zZxX")                          # barredera
    n = 5; lo, hi = (0.20, alto - 0.20) if alto < 3.9 else (0.42, alto - 0.42)
    zb = [lo + (hi - lo) * i / (n - 1) for i in range(n)]
    for zz in zb: conjunto(P, "puerta_bisagra", ax, ay, zz, var="ABCDEFGH"[letra + (0 if s > 0 else 4)])
    conjunto(P, "puerta_chapa", ancho, 0.0, zm, var="ABCDEFGH"[letra + (4 if pasiva else 0)])
    if vestir is not None:
        conjunto(P, "puerta_herrajes", ancho - 0.075, 0.0, zm, var=vestir or None)
    co, si = math.cos(rz), math.sin(rz); gx, gy = ax - (ax * math.cos(abre) - ay * math.sin(abre)), ay - (ax * math.sin(abre) + ay * math.cos(abre))
    P.mueve_desde(g, (x + gx * co - gy * si, y + gx * si + gy * co, z), rz + abre)
    # Lo que se queda en el marco: la otra ala de cada bisagra, la contra de los pernos y el tope con su empaque
    g = P.inicio(); hol = 0.004
    for zz in zb: conjunto(P, "puerta_ala", ax, ay, zz, var="ABCDEFGH"[letra + (0 if s > 0 else 4)])
    if not doble: conjunto(P, "puerta_contra", ancho + hol, 0.0, zm, var="ABCD"[letra])
    if tope:
        t, ya, yb = 0.013, -s * (e + 0.0045), -s * (e + 0.024); zt = alto + hol
        for x0, x1 in ((-hol, -hol + t),) + (() if doble else ((ancho + hol - t, ancho + hol),)): P.caja(x0, x1, ya, yb, z0, zt, mat, sin="zZ")
        P.caja(-hol, ancho + (0 if doble else hol), ya, yb, zt - t, zt, mat, sin="xXZ")
        f = frente if s > 0 else atras; yy = ya + s * 0.0022                                                   # empaque: la puerta cierra callada
        f(P, -hol + 0.003, -hol + 0.010, yy, z0, zt - 0.003, "negro"); f(P, 0.0, ancho, yy, zt - 0.010, zt - 0.003, "negro")
        if not doble: f(P, ancho + hol - 0.010, ancho + hol - 0.003, yy, z0, zt - 0.003, "negro")
    P.mueve_desde(g, (x, y, z), rz)


def portada(P, x, y, z, ancho, alto, fondo=0.20, rz=0.0, abre=G(84), lado=1, dos=True, mat="nogal", vestir=None):
    """Entrada completa: marco y una hoja (o dos). (x, y) = esquina izquierda del vano, a medio muro de grueso `fondo`; corre hacia +X.
    `lado` = hacia dónde abre (+1: +Y, −1: −Y). La hoja va al ras de la chambrana de ese lado: así el perno queda afuera y nada roza."""
    _, _, e, _, _, rp = talla_puerta(alto - 0.05); h, a, g = 0.039, abs(abre) * lado, P.inicio()
    yh = lado * (fondo / 2 + 0.020 - e - rp * 0.55); w = (ancho / 2 - h - 0.003) if dos else (ancho - 2 * h)
    marco_puerta(P, 0.0, 0.0, 0.0, ancho=ancho, alto=alto, fondo=fondo, mat=mat)
    puerta(P, h, yh, 0.0, ancho=w, alto=alto - 0.05, rz=0.0, abre=a, mat=mat, vestir=vestir, doble=dos)
    if dos: puerta(P, ancho - h, yh, 0.0, ancho=w, alto=alto - 0.05, rz=PI, abre=-a, mat=mat, doble=True, pasiva=True)
    P.mueve_desde(g, (x, y, z), rz)


def corrediza(P, x, y, z, ancho=1.0, alto=2.27, rz=0.0, asoma=0.17, mat="nogal"):
    """Puerta corrediza guardada en el muro: (x, y) = orilla del muro de donde sale; hacia +X asoma su canto con uñero de bronce
    por las dos caras, filete de latón, tirador de canto y guía de piso."""
    g = P.inicio(); e, c = 0.018, 0.003
    for q in (-1, 1): _cara_puerta(P, 0.0, asoma - c, 0.012, alto, q * e, q, [round(alto * r, 4) for r in PUERTAS[0][3]], asoma * 0.30, mat)
    derecha(P, asoma, -e + c, e - c, 0.012, alto, mat)
    P.quad((asoma, e - c, 0.012), (asoma - c, e, 0.012), (asoma - c, e, alto), (asoma, e - c, alto), mat); P.quad((asoma - c, -e, 0.012), (asoma, -e + c, 0.012), (asoma, -e + c, alto), (asoma - c, -e, alto), mat)
    P.caja(0.0, asoma + 0.02, -0.006, 0.006, 0.0, 0.012, "bronce", sin="zx")
    conjunto(P, "puerta_unero", asoma, 0.0, 1.02)
    P.mueve_desde(g, (x, y, z), rz)


def almohada(P, cx, y0, y1, z0, z1, ancho, mat, rx=0.0, fina=True):
    """Almohada recargada: mullida de cerca, o un bloque de cantos redondos si va debajo de ropa de cama de verdad."""
    if fina:
        P.mullido(cx - ancho / 2, cx + ancho / 2, y0, y1, z0, z1, mat, r=0.055, infla=0.035, n=(2, 1, 2), rx=rx)
    else:
        P.bloque(cx - ancho / 2 + 0.03, cx + ancho / 2 - 0.03, y0 + 0.02, y1 - 0.02, z0 + 0.02, z1 - 0.03, mat, r=0.05, rx=rx, sin="z")


# ── Mobiliario de interior ──────────────────────────────────────────────────────────────────
def cama_king(P, x=0, y=0, z=0, rz=0.0, acento="tela_turquesa", zona=None, banco=True, lamparas="mesa", cabecera=3.4, madera="nogal", cojin=True, ligera=False,
              vestir=None, buros=None, tapiz="lino", lados=(-1, 1)):
    """Cama king 2.0 × 2.0 sobre plataforma flotante con luz debajo: colchón a 58 cm, edredón con doblez, cuatro
    almohadas y cojín, cabecera acolchada en canales con luz indirecta detrás, burós de dos cajones con cubierta de
    mármol y lámpara, y banco al pie. La cabecera queda en −Y (quien se acuesta ve hacia +Y).
    `vestir` = variante A…D (o "" para que la web elija): de cerca, la ropa de cama es la de los conjuntos `cama_ropa`
    y `cama_detalle` (edredón con arrugas, sábana vuelta, almohadas mullidas, manta tejida). `buros` = variante de lo
    que hay sobre los burós (`buro_izq`, `buro_der`). `lados` = de qué lados lleva buró (−1 izquierda, 1 derecha)."""
    m = P.inicio()
    zona = zona or "recamara"
    fina = vestir is None
    sombra(P, -1.0, 1.0, -1.0, 1.08, m=0.22)
    if not ligera:
        P.caja(-0.86, 0.86, -0.9, 0.92, 0.0, 0.13, "madera_oscura", sin="zZ")
    P.caja(-0.88, 0.88, -0.92, 0.94, 0.0 if ligera else 0.085, 0.13 if ligera else 0.115, "luz_indirecta", sin="zZ")
    P.bloque(-1.09, 1.09, -1.04, 1.13, 0.13, 0.30, madera, r=0.014, sin="yz")
    P.bloque(-1.0, 1.0, -1.0, 1.03, 0.30, 0.56, "tela_blanca", r=0.045, sin="yz")
    for zz in (0.345, 0.515):                                                    # vivo del colchón
        P.caja(-1.004, 1.004, -0.98, 1.034, zz - 0.004, zz + 0.004, "lino", sin="yzZ")
    if fina:
        P.mullido(-1.045, 1.045, -0.36, 1.07, 0.38, 0.635, "sabana", r=0.055, infla=0.012, n=(6, 4, 1), sin="z")
        P.mullido(-1.052, 1.052, -0.62, -0.30, 0.44, 0.652, "tela_blanca", r=0.035, infla=0.006, n=(6, 1, 1), sin="z")
        P.bloque(-1.062, 1.062, 0.46, 0.94, 0.42, 0.652, acento, r=0.05, sin="z")
    else:
        P.bloque(-1.02, 1.02, -0.36, 1.045, 0.38, 0.612, "sabana", r=0.05, sin="z")
        P.bloque(-1.026, 1.026, 0.48, 0.92, 0.40, 0.617, acento, r=0.05, sin="z")
    for sx in (-0.5, 0.5):
        almohada(P, sx, -1.0, -0.80, 0.56, 1.04, 0.90, "tela_blanca", rx=G(13), fina=fina)
        almohada(P, sx, -0.75, -0.53, 0.56, 0.90, 0.80, "sabana", rx=G(24), fina=fina)
    if cojin and fina:
        P.mullido(-0.27, 0.27, -0.53, -0.37, 0.60, 0.90, acento, r=0.05, infla=0.03, n=(2, 1, 1), rx=G(28))
    # Cabecera: tablero de madera, canales acolchados con costura y un hilo de luz arriba y a los lados
    h = cabecera / 2
    P.bloque(-h, h, -1.17, -1.09, 0.0, 1.50, madera, r=0.010, sin="yz")
    n = 8
    for i in range(n):
        xa, xb = -1.06 + 2.12 * i / n, -1.06 + 2.12 * (i + 1) / n
        P.bloque(xa + 0.001, xb - 0.001, -1.09, -1.025, 0.40, 1.42, tapiz, r=0.024, sin="yz")
    for sx in (-1.066, 1.066):
        P.caja(sx - 0.006, sx + 0.006, -1.09, -1.050, 0.38, 1.426, "bronce", sin="yz")
    P.caja(-1.072, 1.072, -1.09, -1.050, 1.42, 1.430, "bronce", sin="yz")
    P.caja(-h - 0.03, h + 0.03, -1.19, -1.15, 0.0, 1.53, "luz_indirecta", sin="yz")
    for sx in lados:
        bx = sx * (1.09 + 0.30)
        sombra(P, bx - 0.25, bx + 0.25, -1.09, -0.62, m=0.12)
        P.caja(bx - 0.26, bx + 0.26, -1.09, -0.62, 0.17, 0.475, madera, sin="yZ")
        P.bloque(bx - 0.275, bx + 0.275, -1.09, -0.605, 0.475, 0.50, "marmol", r=0.006, sin="y")
        for z0, z1 in ((0.180, 0.318), (0.326, 0.466)):                          # dos cajones con junta y jaladera
            for za in (z0 - 0.004, z1):
                frente(P, bx - 0.26, bx + 0.26, -0.6192, za, za + 0.004, "negro")
            jaladera(P, bx, -0.62, z1 - 0.045, largo=0.13)
        guarda(P, "buro_el" if sx < 0 else "buro_ella", [("c", bx - 0.258, bx + 0.258, z0, z1, -0.619, madera, (0.13, z1 - 0.045, "bronce")) for z0, z1 in ((0.326, 0.466), (0.180, 0.318))], 0.44)
        for lx in (-0.22, 0.22):
            P.caja(bx + lx - 0.011, bx + lx + 0.011, -0.66, -0.638, 0.0, 0.17, "bronce", sin="zZ")
        if lamparas == "mesa" or ligera:         # una sola ancla de luz por cama: dos lámparas a 2 m queman el cuarto
            lampara_mesa(P, bx + sx * 0.085, -0.925, 0.50, zona=zona, ancla=False, alto=0.44)
            if sx == lados[0] and not ligera:                                        # la luz real sale 45 cm adelante del muro: pegada, lo quemaba
                P.ancla("luz", bx - sx * 0.10, -0.62, 0.98, zona=zona, tipo="lampara")
        else:
            lampara_colgante(P, bx, -0.86, 2.75, cuelga=1.55, r=0.17, zona=zona, ancla=sx == lados[0])
        if lamparas == "mesa" or ligera:                                         # resplandor en la cabecera y cordón que baja por detrás
            halo(P, bx + sx * 0.085, -1.09, 0.86, 1.05, 1.25)
            manguera(P, [(bx + sx * 0.085, -0.985, 0.506), (bx + sx * 0.10, -1.080, 0.506), (bx + sx * 0.115, -1.083, 0.40), (bx + sx * 0.115, -1.083, 0.12)], 0.0028, mat="lino", seg=3)
        contacto(P, bx - sx * 0.10, -1.09, 0.62)
        if buros is not None:
            conjunto(P, "buro_izq" if sx < 0 else "buro_der", bx, -0.85, 0.50, var=buros or None)
    if banco:
        sombra(P, -0.74, 0.74, 1.28, 1.66)
        P.mullido(-0.78, 0.78, 1.26, 1.68, 0.30, 0.44, "capitone", r=0.035, infla=0.012, n=(4, 1, 1), sin="z")
        P.bloque(-0.78, 0.78, 1.26, 1.68, 0.25, 0.31, madera, r=0.008)
        for lx in (-0.68, 0.68):
            for ly in (1.32, 1.62):
                P.caja(lx - 0.018, lx + 0.018, ly - 0.018, ly + 0.018, 0.0, 0.25, "bronce", sin="zZ")
        P.ancla("asiento", 0, 1.50, 0.44, rz=0, tipo="banco")
    P.ancla("asiento", -0.5, 0.15, 0.62, rz=0, tipo="cama")
    P.ancla("asiento", 0.5, 0.15, 0.62, rz=0, tipo="cama")
    if vestir is not None:
        conjunto(P, "cama_ropa", 0, 0, 0, var=vestir or None)
        conjunto(P, "cama_detalle", 0, 0, 0)
    P.mueve_desde(m, (x, y, z), rz)


def sofa(P, x=0, y=0, z=0, largo=2.4, rz=0.0, tela="lino", base="nogal", cojines=("tela_arena", "tela_turquesa"), fondo=0.95, asientos=True, corrido=False, manta=None):
    """Sofá de diseño con frente hacia +Y: patas remetidas, asiento a 42 cm, cojines con panza y costura, brazos bajos.
    `corrido` = un solo cojín de asiento (más ligero). `manta` = variante de la manta doblada en el brazo (`sofa_manta`)."""
    m = P.inicio()
    h, f = largo / 2, fondo / 2
    sombra(P, -h + 0.02, h - 0.02, -f, f - 0.02, m=0.2)
    P.caja(-h + 0.06, h - 0.06, -f + 0.06, f - 0.08, 0.0, 0.12, base, sin="zZ")
    P.bloque(-h, h, -f, f, 0.10, 0.27, tela, r=0.018)
    n = max(1, round((largo - 0.4) / 0.85))
    w = (largo - 0.40) / n
    if corrido:                                   # un solo cojín de asiento y dos de respaldo (habitaciones del hotel)
        P.mullido(-h + 0.205, h - 0.205, -f + 0.22, f + 0.025, 0.265, 0.435, tela, r=0.045, infla=0.014, n=(2, 1, 1), sin="z")
        for s in (-1, 1):
            P.mullido(min(0.004 * s, s * (h - 0.21)), max(0.004 * s, s * (h - 0.21)), -f + 0.20, -f + 0.41, 0.43, 0.83, tela, r=0.055, infla=0.018, n=(1, 1, 1), rx=G(10), sin="z")
    for i in range(n):
        cx = -h + 0.20 + (i + 0.5) * w
        if corrido:
            if asientos:
                P.ancla("asiento", cx, 0.12, 0.43, rz=0, tipo="sofa")
            continue
        P.mullido(cx - w / 2 + 0.004, cx + w / 2 - 0.004, -f + 0.22, f + 0.025, 0.265, 0.435, tela, r=0.045, infla=0.016, n=(2, 2, 1), sin="z")
        P.mullido(cx - w / 2 + 0.008, cx + w / 2 - 0.008, -f + 0.20, -f + 0.42, 0.42, 0.84, tela, r=0.06, infla=0.024, n=(2, 1, 2), rx=G(10), sin="z")
        if asientos:
            P.ancla("asiento", cx, 0.12, 0.43, rz=0, tipo="sofa")
    P.bloque(-h, h, -f, -f + 0.22, 0.26, 0.74, tela, r=0.04, sin="z")
    for s in (-1, 1):
        P.bloque(s * h, s * (h - 0.20), -f + 0.10, f, 0.26, 0.60, tela, r=0.04, sin="z")
    # Vivos cosidos: por ellos se lee la tapicería (orilla de los asientos, copete de los respaldos y frente de los brazos)
    vivo = "tela_arena" if tela != "tela_arena" else "lino"
    tramos = [(-h + 0.205, h - 0.205)] if corrido else [(-h + 0.20 + i * w + 0.004, -h + 0.20 + (i + 1) * w - 0.004) for i in range(n)]
    for xa, xb in tramos:
        for zz, yy in ((0.424, f + 0.016), (0.279, f + 0.016)):
            manguera(P, [(xa + 0.012, yy - 0.05, zz), (xa + 0.020, yy, zz), (xb - 0.020, yy, zz), (xb - 0.012, yy - 0.05, zz)], 0.0042, mat=vivo, seg=3)
    for s in (-1, 1):
        xa, xb = s * (h - 0.008), s * (h - 0.192)
        manguera(P, [(xa, f - 0.004, 0.275), (xa, f - 0.004, 0.572), (s * (h - 0.030), f - 0.004, 0.592), (s * (h - 0.170), f - 0.004, 0.592), (xb, f - 0.004, 0.572), (xb, f - 0.004, 0.45)], 0.0042, mat=vivo, seg=3)
    for i, c in enumerate(cojines):
        sx = (-1 if i % 2 == 0 else 1) * (h - 0.46 - 0.25 * (i // 2))
        P.mullido(sx - 0.22, sx + 0.22, -f + 0.465, -f + 0.605, 0.45, 0.87, c, r=0.045, infla=0.045, n=(2, 1, 2) if not corrido else (1, 1, 1), rx=G(14), rz=G(8 if i % 2 else -8))
    if manta is not None:
        conjunto(P, "sofa_manta", h - 0.10, 0.08, 0.60, var=manta or None)
    P.mueve_desde(m, (x, y, z), rz)


def sillon(P, x=0, y=0, z=0, rz=0.0, tela="tela_arena", madera="nogal", ancla=True):
    """Sillón lounge de madera con cojines (asiento a 40 cm), frente hacia +Y: patas ahusadas y brazo ancho."""
    m = P.inicio()
    sombra(P, -0.36, 0.36, -0.36, 0.34)
    for s in (-1, 1):
        for y0, incl in ((0.33, G(-4)), (-0.36, G(9))):
            P.caja(s * 0.355, s * 0.40, y0 - 0.02, y0 + 0.02, 0.0, 0.52, madera, sin="zZ", rx=incl, pivote=(0, y0, 0.52))
        P.bloque(s * 0.335, s * 0.42, -0.42, 0.40, 0.52, 0.55, madera, r=0.010)
        P.caja(s * 0.36, s * 0.395, -0.36, 0.35, 0.22, 0.28, madera, sin="yY")
    P.caja(-0.36, 0.36, 0.29, 0.33, 0.21, 0.28, madera, sin="xX")
    P.mullido(-0.35, 0.35, -0.32, 0.37, 0.265, 0.415, tela, r=0.04, infla=0.014, n=(1, 1, 1), sin="z")
    P.mullido(-0.345, 0.345, -0.42, -0.26, 0.36, 0.87, tela, r=0.045, infla=0.020, n=(1, 1, 1), rx=G(14))
    if ancla:
        P.ancla("asiento", 0, 0.06, 0.41, rz=0, tipo="silla")
    P.mueve_desde(m, (x, y, z), rz)


def puff(P, x=0, y=0, z=0, r=0.32, tela="tela_arena"):
    P.cilindro(x, y, z, z + 0.40, r, tela, seg=10)
    P.ancla("asiento", x, y, z + 0.40, rz=0, tipo="banco")


def mesa_centro(P, x=0, y=0, z=0, a=1.2, b=0.7, mat="nogal", decor=True, vestir=None):
    """Mesa de centro baja: cubierta de cantos matados a 37 cm sobre dos costados y entrepaño. Con `decor` lleva
    charola, libros y florero; con `vestir` = variante A…D (o "") lo de encima es el conjunto `mesa_salita`, que se
    acomoda a lo largo del lado largo."""
    sombra(P, x - a / 2 + 0.03, x + a / 2 - 0.03, y - b / 2 + 0.03, y + b / 2 - 0.03, z)
    P.bloque(x - a / 2, x + a / 2, y - b / 2, y + b / 2, z + 0.325, z + 0.37, mat, r=0.010)
    ejex = a >= b
    for s in (-1, 1):
        if ejex:
            P.caja(x + s * (a / 2 - 0.10) - 0.02, x + s * (a / 2 - 0.10) + 0.02, y - b / 2 + 0.06, y + b / 2 - 0.06, z, z + 0.325, mat, sin="zZ")
        else:
            P.caja(x - a / 2 + 0.06, x + a / 2 - 0.06, y + s * (b / 2 - 0.10) - 0.02, y + s * (b / 2 - 0.10) + 0.02, z, z + 0.325, mat, sin="zZ")
    if ejex:
        P.caja(x - a / 2 + 0.12, x + a / 2 - 0.12, y - b / 2 + 0.08, y + b / 2 - 0.08, z + 0.11, z + 0.13, mat, sin="xX")
    else:
        P.caja(x - a / 2 + 0.08, x + a / 2 - 0.08, y - b / 2 + 0.12, y + b / 2 - 0.12, z + 0.11, z + 0.13, mat, sin="yY")
    if vestir is not None:
        conjunto(P, "mesa_salita", x, y, z + 0.37, rz=0 if ejex else PI / 2, var=vestir or None)
    elif decor:
        P.caja(x - a * 0.36, x - a * 0.36 + 0.36, y - 0.13, y + 0.13, z + 0.37, z + 0.395, "bronce", sin="z")
        P.caja(x + a * 0.10, x + a * 0.10 + 0.24, y - 0.09, y + 0.08, z + 0.37, z + 0.42, "tela_arena", sin="z")
        florero(P, x - a * 0.36 + 0.18, y, z + 0.395, h=0.30)


def mesa_lateral(P, x=0, y=0, z=0, r=0.23, alto=0.5, mat="nogal", vestir=None):
    """Mesa auxiliar redonda con pie de bronce. `vestir` pone el conjunto `mesita` (copas, libro, flores)."""
    sombra(P, x - r * 0.6, x + r * 0.6, y - r * 0.6, y + r * 0.6, z, m=0.12)
    P.cilindro(x, y, z + alto - 0.028, z + alto - 0.006, r, mat, seg=20, r2=r)
    P.cilindro(x, y, z + alto - 0.006, z + alto, r, mat, seg=20, r2=r - 0.006)
    P.cilindro(x, y, z, z + alto - 0.028, 0.016, "bronce", seg=8, tapas=False)
    P.cilindro(x, y, z, z + 0.018, r * 0.68, "bronce", seg=16, r2=r * 0.66)
    if vestir is not None:
        conjunto(P, "mesita", x, y, z + alto, var=vestir or None)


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


def silla_comoda(P, x=0, y=0, z=0, rz=0.0, tela="tela_arena", mat="nogal", ancla=True, brazos=0.66):
    """Silla de escritorio tapizada con brazos y respaldo envolvente (mira hacia +Y); asiento a 46 cm. `brazos` = su altura."""
    m = P.inicio()
    sombra(P, -0.24, 0.24, -0.24, 0.24, m=0.12)
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.caja(sx * 0.215 - 0.015, sx * 0.215 + 0.015, sy * 0.20 - 0.015, sy * 0.20 + 0.015, 0.0, 0.34, mat, sin="zZ", rx=G(5 * sy), ry=G(-5 * sx), pivote=(sx * 0.215, sy * 0.20, 0.34))
    P.mullido(-0.26, 0.26, -0.24, 0.26, 0.33, 0.465, tela, r=0.04, infla=0.012, n=(1, 1, 1))
    P.mullido(-0.27, 0.27, -0.30, -0.20, 0.42, 0.86, tela, r=0.04, infla=0.012, n=(1, 1, 1), rx=G(9), pivote=(0, -0.25, 0.42))
    for sx in (-1, 1):
        P.bloque(sx * 0.25, sx * 0.31, -0.28, 0.14, 0.42, brazos, tela, r=0.024, sin="z")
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
    """Ancla de «conjunto»: ahí la capa de objetos (web/mundo/js/objetos/capa_objetos.js) coloca el arreglo de objetos chicos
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


def mantel_redondo(P, x, y, z, r, caida=0.39, n=28):
    """Mantel de lino de una mesa redonda: la cubierta, el canto matado y la caída en siete ondas, ninguna igual a la otra. `z` = la cubierta.
    Son decenas de mesas: cada raya de la tela baja derecha de la orilla al dobladillo, y con eso basta para que caiga como tela."""
    fase, onda = 2 * PI * azar(x, y, 7), []
    for i in range(n):
        onda.append(math.sin(2 * PI * 7 * i / n + 0.55) * (0.019 + 0.007 * math.sin(3 * 2 * PI * i / n + fase)) + 0.004 * math.sin(2 * PI * i / n + fase))
    def aro(radio, alto, w=0.0):
        F = [(x + (radio + w * o) * math.cos(fase + 2 * PI * i / n), y + (radio + w * o) * math.sin(fase + 2 * PI * i / n), z - alto - 0.18 * w * abs(o)) for i, o in enumerate(onda)]
        return F + F[:1]
    tira(P, [aro(r + 0.040, caida, 1.0), aro(r + 0.003, 0.010), aro(r - 0.006, 0.0)], "tela_blanca")
    P.malla(aro(r - 0.006, 0.0)[:-1], [range(n)], "tela_blanca", suave=False)


def mesa_redonda(P, x=0, y=0, z=0, r=0.55, sillas=2, mantel=True, vela=True, giro=0.4, silla_mat="nogal", servicio="auto", puestos=None, casual=False):
    """Mesa a 75 cm con mantel de lino y sillas. Con `servicio` (por omisión) la mesa se viste con objetos reales por
    medio de anclas `conjunto` (puestos, centro, platillos); con servicio=None quedan sólo unos platos simbólicos.
    `puestos` = ángulos de los comensales cuando las sillas se ponen aparte (bancas corridas)."""
    P.cilindro(x, y, z, z + 0.72, 0.045, "negro", seg=6, tapas=False)
    if mantel:
        mantel_redondo(P, x, y, z + 0.75, r)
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
    guarda(P, "estacion_meseros", [("d" if sx > 0 else "i", min(0, sx * 2) + 0.004, max(0, sx * 2) - 0.004, 0.09, 0.872, 0.4995, "nogal", (0.2, 0.5, "bronce", sx)) for sx in (-0.375, 0.375)], 0.46)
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
    n, xt = max(1, int((x1 - x0) / 1.4)), x1 - 0.62                                                      # el último medio metro es de la tarja
    for j in range(n):
        conjunto(P, orden[j % len(orden)], x0 + (xt - x0) * (j + 0.5) / n, y + 0.4, z + 0.92)
    tarja_bar(P, x1 - 0.32, y + 0.05, z + 0.92, ancho=0.50, fondo=0.40)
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


def escritorio(P, x=0, y=0, z=0, rz=0.0, largo=1.4, zona=None, mat="nogal", espejo_arriba=False, lampara=True, vestir=None, comoda=False):
    """Escritorio-tocador con cajón, pasacables, silla y lámpara; el usuario ve hacia −Y (el muro queda en −Y).
    `vestir` = variante A…D (o "") pone encima carpeta, papelería, tableta y lámpara (conjunto `escritorio_hab`);
    `comoda` cambia la silla por una tapizada con brazos."""
    m = P.inicio()
    h = largo / 2
    sombra(P, -h, h, 0.0, 0.46)
    P.bloque(-h, h, -0.02, 0.52, 0.71, 0.74, mat, r=0.008, sin="y")
    P.caja(-h + 0.05, h - 0.05, 0.0, 0.49, 0.61, 0.71, mat, sin="yZ")
    for xa, xb in ((-h + 0.06, -0.004), (0.004, h - 0.06)):
        for zz in (0.614, 0.704):
            frente(P, xa, xb, 0.4908, zz - 0.002, zz + 0.002, "negro")
        jaladera(P, (xa + xb) / 2, 0.49, 0.66, largo=0.14)
    frente(P, -0.004, 0.004, 0.4908, 0.61, 0.71, "negro")
    guarda(P, "escritorio", [("c", xa, xb, 0.616, 0.702, 0.4905, mat, (0.14, 0.66, "bronce")) for xa, xb in ((-h + 0.06, -0.004), (0.004, h - 0.06))], 0.46)
    for sx in (-1, 1):
        P.caja(sx * (h - 0.04) - 0.018, sx * (h - 0.04) + 0.018, 0.02, 0.055, 0.0, 0.71, "bronce", sin="zZ"); P.caja(sx * (h - 0.04) - 0.018, sx * (h - 0.04) + 0.018, 0.44, 0.475, 0.0, 0.71, "bronce", sin="zZ")
        P.caja(sx * (h - 0.04) - 0.010, sx * (h - 0.04) + 0.010, 0.055, 0.44, 0.10, 0.12, "bronce", sin="yY")
    P.disco(h - 0.12, 0.045, 0.7408, 0.03, "negro", seg=10)
    if vestir is not None:
        conjunto(P, "escritorio_hab", 0, 0.24, 0.74, var=vestir or None)
        if lampara and zona:
            P.ancla("luz", -h + 0.18, 0.14, 1.15, zona=zona, tipo="lampara")
    elif lampara:
        lampara_mesa(P, -h + 0.22, 0.18, 0.74, zona=zona, alto=0.42)
        P.bloque(h - 0.52, h - 0.22, 0.12, 0.34, 0.74, 0.752, "tela_arena", r=0.004, sin="z")
    if comoda:
        silla_comoda(P, 0.10, 0.77, 0, rz=PI - 0.10, brazos=0.595)      # los brazos pasan por debajo de los cajones, y el respaldo queda atrás de donde llegan abiertos
    else:
        silla(P, 0.12, 0.78, 0, rz=PI, mat=mat, cojin="tela_arena")
    P.mueve_desde(m, (x, y, z), rz)
    if espejo_arriba:
        espejo(P, x, y, z + 1.05, z + 1.85, largo * 0.55, rz=rz, luz=True)


def closet(P, x, y, z, largo=1.8, rz=0.0, alto=2.35, fondo=0.58, mat="nogal", vestir="", abierto=1.1):
    """Clóset de piso a techo, el frente ve hacia +Y. A la izquierda, puertas cerradas; a la derecha, un tramo abierto
    de `abierto` metros con interior claro e iluminado: repisa a 1.95 m, barra a 1.80 y dos cajones abajo (su cubierta
    a 0.52 m). `vestir` = variante del conjunto `closet_vestido` (batas, ganchos, caja fuerte…; "" = la elige la web,
    None = vacío)."""
    m = P.inicio()
    h, f = largo / 2, fondo
    xa = max(-h, h - abierto)
    e = 0.022
    sombra(P, -h, h, -f, 0.0, m=0.12)
    if xa > -h + 0.05:                                       # tramo cerrado: hojas con junta y jaladera larga
        P.caja(-h, xa, -f, 0.0, 0.06, alto, mat, sin="yz")
        n = max(1, round((xa + h) / 0.55))
        guarda(P, "closet_puerta", [("i", -h + i * (xa + h) / n + 0.003, -h + (i + 1) * (xa + h) / n - 0.003, 0.075, alto - 0.012, 0.0006, mat, (0.42, 1.10, "bronce", -h + (i + 1) * (xa + h) / n - 0.045)) for i in range(n)], f - 0.02)
        for i in range(n):
            xb = -h + (i + 1) * (xa + h) / n
            frente(P, xb - 0.003, xb + 0.003, 0.0008, 0.07, alto - 0.01, "negro")
            jaladera(P, xb - 0.045, 0.0, 1.10, largo=0.42, parada=True)
    P.caja(h - e, h, -f, 0.0, 0.06, alto, mat, sin="yz")
    P.caja(xa, h - e, -f, 0.0, alto - 0.03, alto, mat, sin="yxX")
    P.caja(xa, h, -f, 0.0, 0.06, 0.075, mat, sin="yzxX")
    frente(P, xa, h - e, -f + 0.012, 0.075, alto - 0.03, "madera_clara")
    derecha(P, xa + 0.001, -f, -0.004, 0.52, alto - 0.03, "madera_clara"); izquierda(P, h - e - 0.001, -f, -0.004, 0.52, alto - 0.03, "madera_clara")
    P.caja(xa + 0.002, h - e - 0.002, -f + 0.014, -0.03, 1.95, 1.972, "madera_clara", sin="xXy")
    P.piso(xa + 0.03, h - e - 0.03, -0.075, -0.045, 1.949, "luz_indirecta", abajo=True)
    P.piso(xa + 0.03, h - e - 0.03, -0.055, -0.03, alto - 0.031, "luz_indirecta", abajo=True)
    P.caja(xa + 0.002, h - e - 0.002, -f / 2 - 0.011, -f / 2 + 0.011, 1.79, 1.81, "bronce", sin="xX")
    P.caja(xa + 0.002, h - e - 0.002, -f + 0.014, -0.02, 0.075, 0.52, mat, sin="xXyz")
    for zz in (0.295, 0.512):
        frente(P, xa + 0.004, h - e - 0.004, -0.0192, zz - 0.003, zz + 0.003, "negro")
    for zz in (0.245, 0.462):
        jaladera(P, (xa + h) / 2, -0.02, zz, largo=0.22)
    guarda(P, "closet_cajon", [("c", xa + 0.004, h - e - 0.004, z0, z1, -0.0194, mat, (0.22, zj, "bronce", (xa + h) / 2)) for z0, z1, zj in ((0.299, 0.508, 0.462), (0.079, 0.291, 0.245))], f - 0.04)
    P.caja(-h + 0.02, h - 0.02, -f + 0.05, -0.05, 0.0, 0.06, "negro", sin="yzZ")
    if vestir is not None:
        conjunto(P, "closet_vestido", (xa + h - e) / 2, -f / 2, 0.52, var=vestir or None)
    P.mueve_desde(m, (x, y, z), rz)


def minibar(P, x, y, z, rz=0.0, largo=0.86, vestir=""):
    """Mueble de minibar y café (el muro queda en −Y): refrigerador con puerta de cristal, repisa abierta, cubierta de
    mármol a 92 cm, respaldo de listones y repisa alta iluminada a 1.42 m. Lo de encima es el conjunto `minibar_cafe`."""
    m = P.inicio()
    h, f = largo / 2, 0.46
    sombra(P, -h, h, 0.0, f, m=0.12)
    P.caja(-h + 0.02, h - 0.02, 0.03, f - 0.05, 0.0, 0.07, "negro", sin="yzZ")
    xr = -h + 0.46                                               # refrigerador a la izquierda, entrepaños a la derecha
    P.caja(-h, xr, 0.0, f - 0.004, 0.07, 0.89, "nogal", sin="yzZ")
    P.bloque(-h + 0.018, xr - 0.018, f - 0.004, f + 0.014, 0.085, 0.875, "vidrio_oscuro", r=0.004, sin="y")
    for a, b, c, d in ((-h + 0.018, xr - 0.018, 0.085, 0.10), (-h + 0.018, xr - 0.018, 0.86, 0.875)):
        P.caja(a, b, f + 0.013, f + 0.017, c, d, "bronce", sin="y")
    jaladera(P, xr - 0.05, f + 0.014, 0.50, largo=0.34, parada=True)
    guarda(P, "minibar", [("i", -h + 0.018, xr - 0.018, 0.085, 0.875, f + 0.014, "vidrio_oscuro", (0.34, 0.50, "bronce", xr - 0.05))], f - 0.03)
    P.caja(h - 0.02, h, 0.0, f, 0.07, 0.89, "nogal", sin="yzZ"); frente(P, xr, h - 0.02, 0.012, 0.07, 0.89, "madera_clara")
    for zz in (0.07, 0.36, 0.63):
        P.caja(xr, h - 0.02, 0.012, f - 0.02, zz, zz + 0.018, "nogal", sin="yxX")
    P.piso(xr + 0.02, h - 0.04, f - 0.07, f - 0.045, 0.886, "luz_indirecta", abajo=True)
    P.bloque(-h - 0.01, h + 0.01, 0.0, f + 0.025, 0.89, 0.92, "marmol", r=0.006, sin="y")
    frente(P, -h, h, 0.012, 0.92, 2.05, "lambrin")
    for s in (-1, 1):
        P.caja(s * h, s * (h + 0.02), 0.0, 0.20, 0.92, 2.05, "nogal", sin="yz")
    P.caja(-h - 0.02, h + 0.02, 0.0, 0.20, 2.05, 2.08, "nogal", sin="y")
    P.bloque(-h, h, 0.012, 0.19, 1.39, 1.42, "nogal", r=0.004, sin="yxX")
    P.piso(-h + 0.04, h - 0.04, 0.03, 0.05, 1.388, "luz_indirecta", abajo=True); P.piso(-h + 0.04, h - 0.04, 0.03, 0.05, 2.048, "luz_indirecta", abajo=True)
    if vestir is not None:
        conjunto(P, "minibar_cafe", 0, f / 2 + 0.01, 0.92, var=vestir or None)
        conjunto(P, "minibar_bajo", (xr + h - 0.02) / 2, f / 2, 0.088)
    P.mueve_desde(m, (x, y, z), rz)


def ovalin(P, cx, cy, z, ancho=0.50, fondo=0.36, alto=0.12, seg=30):
    """Lavabo de sobreponer con espesor y vaso de verdad, desagüe y caño de cuello alto (el muro en −Y).
    Se abre con dos palanquitas, caliente a la izquierda y fría a la derecha: las dibuja y las mueve la web."""
    k = fondo / ancho
    r = ancho / 2
    tubo(P, cx, cy, z, z + alto, r * 0.80, "ceramica", seg=seg, dentro=False, r2=r, sy=k)
    corona(P, cx, cy, z + alto, r * 0.945, r, "ceramica", seg=seg, sy=k)
    tubo(P, cx, cy, z + 0.035, z + alto, r * 0.66, "ceramica", seg=seg, dentro=True, r2=r * 0.945, sy=k)
    P.disco(cx, cy, z + 0.035, r * 0.67, "ceramica", seg=seg, sy=k)
    P.disco(cx, cy, z + 0.0358, 0.030, "bronce", seg=16); P.disco(cx, cy, z + 0.0362, 0.022, "negro", seg=14)   # contra con su tapón de resorte
    P.cilindro(cx, cy, z + 0.0362, z + 0.0385, 0.0175, "bronce", seg=14)
    P.ancla("lavabo", cx, cy, z, rz=0, r=round(r, 3), k=round(k, 3), by=round(-fondo / 2 - 0.055 + 0.137, 4), bz=0.225, py=round(-fondo / 2 - 0.055, 4), lado=1)      # py = dónde van sus dos palanquitas (edificios/capa_agua.js)
    yb = cy - fondo / 2 - 0.055
    P.cilindro(cx, yb, z, z + 0.012, 0.027, "bronce", seg=10); P.cilindro(cx, yb, z + 0.012, z + 0.265, 0.013, "bronce", seg=8, r2=0.012)
    P.caja(cx - 0.012, cx + 0.012, yb - 0.010, yb + 0.150, z + 0.245, z + 0.262, "bronce")
    P.caja(cx - 0.007, cx + 0.007, yb + 0.128, yb + 0.146, z + 0.225, z + 0.246, "bronce", sin="Z")


def tocador_doble(P, x, y, z, rz=0.0, largo=2.0, zona="bano", espejo_alto=1.1, piedra="marmol", sencillo=False, vestir=None):
    """Lavabo doble: cubierta de piedra a 88 cm con salpicadero, mueble flotante de madera con cuatro cajones y luz
    debajo, dos ovalines con vaso real, desagüe y monomando, y espejo iluminado por los costados. El muro queda en −Y.
    `vestir` = variante A…D (o "") del conjunto `lavabo_vestido` (dosificadores, vasos, toallas, orquídea, amenidades)."""
    m = P.inicio()
    h = largo / 2
    sombra(P, -h + 0.05, h - 0.05, 0.0, 0.46, m=0.10)
    P.bloque(-h, h, 0.0, 0.56, 0.835, 0.88, piedra, r=0.006, sin="y")
    P.bloque(-h, h, 0.0, 0.018, 0.88, 1.00, piedra, r=0.004, sin="yz")
    P.caja(-h + 0.03, h - 0.03, 0.0, 0.53, 0.40, 0.835, "nogal", sin="yZ")
    P.piso(-h + 0.06, h - 0.06, 0.02, 0.50, 0.396, "luz_indirecta", abajo=True)
    n = 2 if sencillo else 4
    for i in range(n):
        xa, xb = -h + 0.03 + (largo - 0.06) * i / n, -h + 0.03 + (largo - 0.06) * (i + 1) / n
        if i:
            frente(P, xa - 0.003, xa + 0.003, 0.5308, 0.40, 0.835, "negro")
        for zz in ((0.615,) if sencillo else (0.545, 0.690)):
            frente(P, xa, xb, 0.5308, zz - 0.003, zz + 0.003, "negro")
        for zz in ((0.785, 0.565) if sencillo else (0.785, 0.640, 0.495)):
            jaladera(P, (xa + xb) / 2, 0.53, zz, largo=0.18)
        guarda(P, f"tocador_{i % 2}" if sencillo else f"tocador_{i}", [("c", xa + 0.003, xb - 0.003, z0, z1, 0.5305, "nogal", (0.18, zj, "bronce"))
               for z0, z1, zj in (((0.618, 0.832, 0.785), (0.403, 0.612, 0.565)) if sencillo else ((0.693, 0.832, 0.785), (0.548, 0.687, 0.640), (0.403, 0.542, 0.495)))], 0.50)
    for sx in (-1, 1):
        ovalin(P, sx * largo * 0.25, 0.315, 0.88, ancho=0.50 if largo >= 1.8 else 0.42, seg=24 if sencillo else 30)
    P.quad((h, 0.018, 0.886), (-h, 0.018, 0.886), (-h, 0.024, 0.880), (h, 0.024, 0.880), "blanco_laca")                    # silicón entre cubierta y salpicadero
    contacto(P, h - 0.10 if not sencillo else -h + 0.10, 0.012, 1.09)
    if vestir is not None:
        conjunto(P, "lavabo_vestido", 0, 0.28, 0.88, var=vestir or None)
    elif not sencillo:
        P.mullido(h - 0.17, h - 0.03, 0.10, 0.40, 0.88, 0.96, "tela_blanca", r=0.03, infla=0.01, n=(1, 1, 1), sin="z")
    P.mueve_desde(m, (x, y, z), rz)
    espejo(P, x, y, z + 1.20, z + 1.20 + espejo_alto, largo - 0.16, rz=rz, luz=True)
    if not sencillo:
        P.ancla("luz", x - 0.4 * math.sin(rz), y + 0.4 * math.cos(rz), z + 2.0, zona=zona, tipo="indirecta")


def coladera(P, x, y, z, q=0.078, mat="bronce"):
    """Coladera cuadrada de piso con marco, rejilla ranurada y fondo oscuro; `z` = nivel al que llega el agua."""
    P.piso(x - q, x + q, y - q, y + q, z - 0.0065, "negro")
    m = 0.010
    for a, b, c, d in ((-q, q, -q, -q + m), (-q, q, q - m, q), (-q, -q + m, -q + m, q - m), (q - m, q, -q + m, q - m)):
        P.caja(x + a, x + b, y + c, y + d, z - 0.0065, z + 0.0008, mat, sin="z")
    n, L = 9, 2 * (q - m)
    for i in range(n):
        c = y - q + m + L * (i + 0.5) / n
        P.caja(x - q + m, x + q - m, c - L / n * 0.29, c + L / n * 0.29, z - 0.0065, z, mat, sin="zxX")
    P.caja(x - 0.004, x + 0.004, y - q + m, y + q - m, z - 0.0065, z + 0.0004, mat, sin="zyY")


def placa_lluvia(P, alto, fondo, muro=0.0, mat="bronce", lado=0.25):
    """La lluvia fuerte: tubo cuadrado de 6.4 cm (2½ pulgadas) que sale del muro, sube, dobla y sostiene una placa de 50 × 50 cm con su
    cuadrícula de salidas. Deja una franja seca de 30 cm junto al muro para alcanzar los botones. Devuelve (y del centro, medio lado)."""
    t, y1 = 0.032, muro + 0.050
    a = min(lado, fondo * 0.5 - 0.17); py = round(min(0.30 + a, fondo - 0.12 - a), 3); zt = alto - 0.139                      # zt = de donde sale el agua
    P.bloque(-t - 0.022, t + 0.022, muro, muro + 0.012, 1.560, 1.668, mat, r=0.004, sin="y")                                   # chapetón
    P.caja(-t, t, muro, y1 - t, 1.582, 1.646, mat, sin="yY"); P.bloque(-t, t, y1 - t, y1 + t, 1.582, alto - 0.012, mat, r=0.005)
    P.bloque(-t, t, y1 + t, py + t, alto - 0.076, alto - 0.012, mat, r=0.005, sin="y"); P.caja(-t, t, py - t, py + t, zt + 0.026, alto - 0.076, mat, sin="zZ")
    P.bloque(-a, a, py - a, py + a, zt + 0.001, zt + 0.026, mat, r=0.004)
    P.piso(-a + 0.006, a - 0.006, py - a + 0.006, py + a - 0.006, zt, "boquillas_cuadro", uv=True, abajo=True)
    return py, round(a, 3)


def tarja(P, x, y, z, ancho=0.34, y0=0.14, y1=0.53, zf=-0.22, caño=0.302, alto=0.25, py=0.102):
    """Declara que aquí sale agua: una tarja de cocina o de bar. (x, y, z) = el muro, al centro, a la altura de la cubierta; `ancho` = medio
    ancho del vaso, de y0 a y1; `zf` = su fondo; `caño` y `alto` = de dónde cae el agua; `py` = dónde van las dos palanquitas."""
    P.ancla("tarja", x, y, z, rz=0, an=round(ancho, 3), y0=round(y0, 3), y1=round(y1, 3), zf=round(zf, 4), by=round(caño, 4), bz=round(alto, 4), py=round(py, 4), px=0.115, lado=1)


def tarja_bar(P, x, y, z, rz=0.0, ancho=0.44, fondo=0.34, alto=0.13, mat="acero"):
    """Tarja de apoyo (barras y cocinas de servicio): vaso de acero sobre la cubierta, con espesor, contra y caño de cuello alto atrás.
    (x, y, z) = la cubierta, a media orilla de atrás; quien la usa queda en +Y."""
    m = P.inicio(); a, e = ancho / 2, 0.010; b0, b1 = 0.135, 0.135 + fondo
    P.bloque(-a, a, b0 - 0.075, b1, 0.0, alto - 0.018, mat, r=0.006, sin="zZ")
    P.quad((-a + e, b0, 0.020), (a - e, b0, 0.020), (a - e, b1 - e, 0.020), (-a + e, b1 - e, 0.020), mat)
    frente(P, -a + e, a - e, b0, 0.020, alto - 0.018, mat); atras(P, -a + e, a - e, b1 - e, 0.020, alto - 0.018, mat)
    derecha(P, -a + e, b0, b1 - e, 0.020, alto - 0.018, mat); izquierda(P, a - e, b0, b1 - e, 0.020, alto - 0.018, mat)
    P.bloque(-a - 0.006, a + 0.006, b0 - 0.081, b0, alto - 0.018, alto, mat, r=0.004); P.bloque(-a - 0.006, a + 0.006, b1 - e, b1 + 0.006, alto - 0.018, alto, mat, r=0.004)
    for s in (-1, 1):
        P.bloque(s * (a - e), s * (a + 0.006), b0, b1 - e, alto - 0.018, alto, mat, r=0.004, sin="yY")
    yc = (b0 + b1 - e) / 2
    P.disco(0, yc, 0.0212, 0.034, "bronce", seg=14); P.disco(0, yc, 0.0216, 0.024, "negro", seg=12)
    yb = b0 - 0.040
    P.cilindro(0, yb, alto, alto + 0.012, 0.024, "laton", seg=12)
    manguera(P, [(0, yb, alto + 0.01), (0, yb, alto + 0.20), (0, yb + 0.03, alto + 0.265), (0, yb + 0.085, alto + 0.285), (0, yb + 0.135, alto + 0.262), (0, yb + 0.150, alto + 0.205), (0, yb + 0.150, alto + 0.17)], 0.0115, mat="laton", seg=8)
    tarja(P, 0, 0, alto, ancho=a - e, y0=b0, y1=b1 - e, zf=0.020 - alto, caño=yb + 0.150, alto=0.168, py=yb)
    P.mueve_desde(m, (x, y, z), rz)


def regadera(P, x, y, z, rz=0.0, ancho=1.3, fondo=1.5, alto=2.3, muro=False, espejo_x=False, vestir=None):
    """Regadera de lluvia: muro de azulejo con nicho, tubo cuadrado de 6.4 cm con placa de lluvia de 50 cm, barra con teleducha, plato de piedra
    con desagüe lineal, banca de teca y cancel de cristal con bisagras y jaladera; abre hacia +Y por la derecha.
    `muro` = el costado izquierdo (−X) es un muro (va con azulejo); si no, lleva cristal. `espejo_x` la voltea.
    `vestir` = variante A…D (o "") de lo que se usa: `nicho_frascos`, `banca_regadera`, `tapete_regadera` y el
    jalador de vidrio colgado del cancel (`cancel_herraje`)."""
    m = P.inicio()
    h, zt = ancho / 2, 2.55
    ZB, ZD, yd, q = 0.032, 0.0135, round(fondo * 0.52, 3), 0.078                             # piso a cuatro aguas hacia la coladera (3 %)
    A, B_ = ((-h, 0.0), (h, 0.0), (h, fondo), (-h, fondo)), ((-q, yd - q), (q, yd - q), (q, yd + q), (-q, yd + q))
    for i in range(4):
        j = (i + 1) % 4
        P.quad((*A[i], ZB), (*A[j], ZB), (*B_[j], ZD), (*B_[i], ZD), "zellige_crudo")
    coladera(P, 0.0, yd, ZD, q)
    P.bloque(-h, h, fondo - 0.045, fondo + 0.045, 0.0, 0.066, "marmol", r=0.006, sin="z")      # sardinel: el agua no se sale
    P.bloque(h - 0.045, h + 0.045, 0.0, fondo + 0.045, 0.0, 0.066, "marmol", r=0.006, sin="zy")
    py, pa = placa_lluvia(P, alto, fondo, 0.012)
    P.ancla("regadera", 0, 0, 0, rz=0, h=round(h, 3), f=round(fondo, 3), alto=round(alto, 3), yd=yd, zb=ZB, zd=ZD, muro=1 if muro else 0, lado=1, py=py, pa=pa, bz=round(alto - 0.139, 4), px=0.41, pz=1.15, pm=0.0125)
    frente(P, -h, h, 0.012, 0.0, zt, "azulejo")
    frente(P, -h, h, 0.0125, zt, zt + 0.012, "bronce")
    if muro:
        derecha(P, -h + 0.012, 0.0, fondo, 0.0, zt, "azulejo")
    else:
        P.quad((-h, 0.0, 0.066), (-h, fondo, 0.066), (-h, fondo, alto), (-h, 0.0, alto), "vidrio_baranda")
    # Nicho con luz para frascos (repisa a 1.12 m), en medio: a su izquierda va el control de la presión y a su derecha el de la temperatura
    xn, wn = 0.0, 0.20
    frente(P, xn - wn, xn + wn, 0.0135, 1.12, 1.44, "piedra_oscura")
    for a, b, c, d in ((xn - wn - 0.015, xn + wn + 0.015, 1.105, 1.12), (xn - wn - 0.015, xn + wn + 0.015, 1.44, 1.452)):
        P.caja(a, b, 0.0, 0.085, c, d, "marmol", sin="y")
    for s in (-1, 1):
        P.caja(xn + s * wn, xn + s * (wn + 0.015), 0.0, 0.085, 1.12, 1.44, "marmol", sin="yzZ")
    P.piso(xn - wn + 0.01, xn + wn - 0.01, 0.02, 0.035, 1.438, "luz_indirecta", abajo=True)
    # Barra con teleducha, contra el costado (los controles de la regadera los pone la web: capa_agua.js)
    xb = -h + 0.105
    P.cilindro(xb, 0.055, 0.86, 1.86, 0.010, "bronce", seg=6)
    for zz in (0.90, 1.82):
        P.caja(xb - 0.008, xb + 0.008, 0.0, 0.05, zz - 0.008, zz + 0.008, "bronce", sin="yY")
    P.caja(xb - 0.014, xb + 0.014, 0.045, 0.105, 1.56, 1.59, "bronce"); P.caja(xb - 0.010, xb + 0.010, 0.09, 0.115, 1.40, 1.62, "bronce")
    P.cilindro(xb, 0.128, 1.585, 1.60, 0.044, "bronce", seg=12)
    # Banca de teca
    for i in range(4):
        P.bloque(-h + 0.03 + i * 0.09, -h + 0.112 + i * 0.09, fondo * 0.42, fondo * 0.94, 0.40, 0.425, "teca", r=0.005)
    for yy in (fondo * 0.48, fondo * 0.88):
        P.caja(-h + 0.03, -h + 0.38, yy - 0.02, yy + 0.02, 0.36, 0.40, "teca", sin="Z"); P.caja(-h + 0.34, -h + 0.375, yy - 0.018, yy + 0.018, 0.014, 0.36, "teca", sin="zZ")
        P.caja(-h + 0.035, -h + 0.07, yy - 0.018, yy + 0.018, 0.014, 0.36, "teca", sin="zZ")
    # Cancel: paño fijo al frente y costado con sus cinco herrajes, canto y jaladera
    P.quad((h, 0.0, 0.066), (h, fondo * 0.62, 0.066), (h, fondo * 0.62, alto), (h, 0.0, alto), "vidrio_baranda")
    P.quad((-h, fondo, 0.066), (h * 0.1, fondo, 0.066), (h * 0.1, fondo, alto), (-h, fondo, alto), "vidrio_baranda")
    P.caja(-h, h * 0.1, fondo - 0.008, fondo + 0.008, alto, alto + 0.016, "bronce"); P.caja(h - 0.008, h + 0.008, 0.0, fondo * 0.62, alto, alto + 0.016, "bronce", sin="y")
    for i in range(5):                                             # cinco pinzas de bronce macizo que abrazan el cristal contra el muro, parejas de abajo a arriba
        zz = 0.24 + i * (alto - 0.44) / 4
        P.bloque(h - 0.011, h + 0.011, 0.0, 0.06, zz - 0.045, zz + 0.045, "bronce", r=0.003, sin="y")
    yj = fondo * 0.62 - 0.075                                      # jaladera doble, de barra cuadrada de 2.4 cm: una por fuera y otra por dentro, con sus postes a través del cristal
    for s in (-1, 1):
        P.bloque(h + s * 0.045 - 0.012, h + s * 0.045 + 0.012, yj - 0.012, yj + 0.012, 0.84, 1.28, "bronce", r=0.003)
    for zz in (0.90, 1.22):
        P.caja(h - 0.034, h + 0.034, yj - 0.010, yj + 0.010, zz - 0.010, zz + 0.010, "bronce", sin="xX")
    manguera(P, [(xb, 0.05, 0.95), (xb + 0.02, 0.10, 0.84), (xb + 0.05, 0.13, 0.80), (xb + 0.08, 0.13, 0.88), (xb + 0.07, 0.12, 1.10), (xb + 0.03, 0.115, 1.32), (xb, 0.105, 1.41)], 0.007, seg=6)
    yc = fondo * 0.62                                              # canto pulido del cristal (verde), sello de silicón al pie y en la esquina
    P.caja(h - 0.005, h + 0.005, yc - 0.001, yc + 0.001, 0.066, alto, "canto_vidrio", sin="zZ"); P.caja(h * 0.1 - 0.001, h * 0.1 + 0.001, fondo - 0.005, fondo + 0.005, 0.066, alto, "canto_vidrio", sin="zZ")
    P.caja(h - 0.008, h + 0.008, 0.0, yc, 0.064, 0.072, "blanco_laca", sin="zy"); P.caja(-h, h * 0.1, fondo - 0.008, fondo + 0.008, 0.064, 0.072, "blanco_laca", sin="zx")
    P.quad((-h + 0.020, 0.012, ZB), (-h + 0.012, 0.020, ZB), (-h + 0.012, 0.020, zt), (-h + 0.020, 0.012, zt), "blanco_laca")
    P.quad((h, 0.012, ZB + 0.006), (-h, 0.012, ZB + 0.006), (-h, 0.018, ZB), (h, 0.018, ZB), "blanco_laca")
    if vestir is not None:
        conjunto(P, "nicho_frascos", xn, 0.045, 1.12, var=vestir or None, esc=0.92)
        conjunto(P, "banca_regadera", -h + 0.205, fondo * 0.68, 0.425, rz=-PI / 2, var=vestir or None)
        conjunto(P, "tapete_regadera", h * 0.62, fondo + 0.36, 0.024, var=vestir or None)
        conjunto(P, "cancel_herraje", h * 0.1 - 0.16, fondo - 0.006, 1.02, rz=PI)
    if espejo_x:
        P.espejo_x(m)
    P.mueve_desde(m, (x, y, z), rz)


def tina(P, x, y, z, rz=0.0, largo=1.75, ancho=0.82, vestir=None, banquito=True):
    """Tina exenta ovalada de piedra blanca con espesor y labio redondo, rebosadero, agua y llave de piso con
    teleducha; al lado, un banquito con toallas. `vestir` = variante del conjunto `tina_vestida` (puente con libro,
    vela y copa, sales, esponja, toallas de verdad en el banquito)."""
    m = P.inicio()
    k, sg = largo / ancho, 44
    sombra(P, -ancho * 0.36, ancho * 0.36, -largo * 0.38, largo * 0.38, m=0.2)
    R, r = ancho * 0.5, ancho * 0.445
    tubo(P, 0, 0, 0.0, 0.05, ancho * 0.39, "ceramica", seg=sg, dentro=False, r2=ancho * 0.385, sy=k)
    tubo(P, 0, 0, 0.05, 0.40, ancho * 0.385, "ceramica", seg=sg, dentro=False, r2=ancho * 0.455, sy=k)
    tubo(P, 0, 0, 0.40, 0.565, ancho * 0.455, "ceramica", seg=sg, dentro=False, r2=R, sy=k)
    tubo(P, 0, 0, 0.565, 0.580, R, "ceramica", seg=sg, dentro=False, r2=(R + r) / 2, sy=k)
    tubo(P, 0, 0, 0.565, 0.580, r, "ceramica", seg=sg, dentro=True, r2=(R + r) / 2, sy=k)
    tubo(P, 0, 0, 0.14, 0.565, ancho * 0.35, "ceramica", seg=sg, dentro=True, r2=r, sy=k)
    P.disco(0, 0, 0.14, ancho * 0.36, "ceramica", seg=sg, sy=k)
    yd = -largo * 0.27                                             # desagüe con su rejilla y rebosadero en la cabecera
    P.disco(0, yd, 0.1412, 0.036, "bronce", seg=16); P.disco(0, yd, 0.1416, 0.027, "negro", seg=14)
    for a in (-0.014, 0.0, 0.014):
        P.piso(a - 0.0032, a + 0.0032, yd - 0.026, yd + 0.026, 0.1421, "bronce")
    P.caja(-0.034, 0.034, -largo * 0.4345, -largo * 0.4345 + 0.006, 0.500, 0.516, "bronce")
    P.ancla("tina", 0, 0, 0, rz=0, largo=round(largo, 3), ancho=round(ancho, 3), yd=round(yd, 3), cx=round(ancho / 2 - 0.079, 3), cz=0.86, px=round(ancho / 2 + 0.12, 3), lado=1)
    xl = ancho / 2 + 0.12                                          # llave de piso: dos tubos, mezcladora, caño y teleducha
    P.cilindro(xl, 0, 0.0, 0.012, 0.055, "bronce", seg=14); P.cilindro(xl, 0, 0.012, 0.90, 0.015, "bronce", seg=8, tapas=False)
    P.bloque(xl - 0.022, xl + 0.022, -0.125, 0.125, 0.80, 0.84, "bronce", r=0.004)             # mezcladora: encima van las dos palanquitas (las mueve la web)
    P.caja(ancho / 2 - 0.09, xl + 0.012, -0.011, 0.011, 0.885, 0.907, "bronce"); P.caja(ancho / 2 - 0.09, ancho / 2 - 0.068, -0.011, 0.011, 0.86, 0.886, "bronce", sin="Z")
    P.cilindro(xl + 0.045, 0.06, 0.66, 0.90, 0.010, "bronce", seg=8); P.cilindro(xl + 0.045, 0.06, 0.90, 0.918, 0.030, "bronce", seg=14)
    manguera(P, [(xl + 0.012, -0.06, 0.80), (xl + 0.05, -0.05, 0.62), (xl + 0.075, 0.0, 0.50), (xl + 0.075, 0.045, 0.52), (xl + 0.045, 0.06, 0.66)], 0.0065, seg=5)
    if banquito:
        bx = ancho / 2 + 0.44
        sombra(P, bx - 0.14, bx + 0.14, -0.18, 0.18, m=0.10)
        P.bloque(bx - 0.16, bx + 0.16, -0.21, 0.21, 0.405, 0.44, "teca", r=0.008)
        for sx in (-1, 1):
            P.caja(bx + sx * 0.125 - 0.015, bx + sx * 0.125 + 0.015, -0.18, 0.18, 0.0, 0.405, "teca", sin="zZ")
        if vestir is None:
            for i in range(2):
                P.mullido(bx - 0.13, bx + 0.13, -0.16, 0.16, 0.44 + i * 0.062, 0.502 + i * 0.062, "tela_blanca", r=0.026, infla=0.004, n=(1, 1, 1), sin="z")
    if vestir is not None:
        conjunto(P, "tina_vestida", 0, 0, 0, var=vestir or None)
    P.mueve_desde(m, (x, y, z), rz)


def wc(P, x, y, z, rz=0.0, vestir=None, alto=2.6):
    """Sanitario suspendido con tapa de caída lenta y placa de doble botón; el muro queda en −Y.
    `vestir` = variante del conjunto `wc_vestido` (papel, repuestos, escobilla, bote, teléfono, revistero)."""
    m = P.inicio()

    def planta(w, y1, s=12):                                    # contorno: recto al muro, redondo al frente
        c = y1 - w
        return [(-w, 0.0)] + [(-w * math.cos(PI * i / s), c + w * math.sin(PI * i / s)) for i in range(s + 1)] + [(w, 0.0)]
    sombra(P, -0.13, 0.13, 0.0, 0.42, m=0.12)
    niveles = [(0.10, 0.27, 0.115), (0.135, 0.36, 0.14), (0.172, 0.475, 0.25), (0.185, 0.525, 0.375), (0.185, 0.525, 0.395)]
    pts = [[(px, py, zz) for px, py in planta(w, y1)] for w, y1, zz in niveles]
    np_ = len(pts[0])
    co = [p for fila in pts for p in fila]
    P.malla(co, [(a * np_ + i + 1, a * np_ + i, (a + 1) * np_ + i, (a + 1) * np_ + i + 1) for a in range(len(pts) - 1) for i in range(np_ - 1)], "ceramica")
    for z0, z1, w, y1 in ((0.397, 0.410, 0.187, 0.530), (0.413, 0.432, 0.189, 0.534)):            # asiento y tapa
        P.poligono(planta(w, y1)[::-1], z0, z1, "ceramica")
    P.caja(-0.10, 0.10, 0.0, 0.045, 0.40, 0.425, "ceramica", sin="yz")
    for s in (-1, 1):
        P.cilindro(s * 0.07, 0.045, 0.408, 0.436, 0.012, "acero", seg=8)                              # bisagras de la tapa
    P.bloque(-0.123, 0.123, 0.0, 0.010, 0.92, 1.085, "acero", r=0.003, sin="y")                     # placa con dos botones
    P.bloque(-0.110, 0.022, 0.0, 0.0145, 0.935, 1.07, "acero", r=0.003, sin="y"); P.bloque(0.030, 0.110, 0.0, 0.0145, 0.935, 1.07, "acero", r=0.003, sin="y")
    if vestir is not None:
        conjunto(P, "wc_vestido", 0, 0, 0, var=vestir or None)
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
    conjunto(P, "resort_mesa_sala", 0, 0.25, 0.372)
    tapete(P, -largo / 2 - 0.3, largo / 2 + 0.3, -0.9, 1.3, 0.0, mat="tapete_fibra")
    P.mueve_desde(m, (x, y, z), rz)


def sala_interior(P, x=0, y=0, z=0, rz=0.0, largo=3.0, tela="lino", acento="tela_turquesa", zona=None, lampara=True):
    """Sala de lobby: sofá largo, dos sillones enfrente, mesa de centro con flores, tapete y lámpara de pie."""
    m = P.inicio()
    sofa(P, 0, -1.55, 0, largo=largo, tela=tela, cojines=("tela_arena", acento, "capitone"))
    sillon(P, -0.75, 1.55, 0, rz=PI - 0.18); sillon(P, 0.75, 1.55, 0, rz=PI + 0.18)
    mesa_centro(P, 0, 0.05, 0, 1.5, 0.8, decor=False); conjunto(P, "resort_mesa_sala", 0, 0.05, 0.372)
    tapete(P, -largo / 2 - 0.4, largo / 2 + 0.4, -1.3, 1.5, 0.012)
    if lampara:
        lampara_pie(P, -largo / 2 - 0.45, -1.6, 0, zona=zona)
    P.mueve_desde(m, (x, y, z), rz)


def columna(P, x, y, z0, z1, r=0.3, mat="madera_oscura", basa="piedra_muro", seg=10):
    """Columna de madera sobre basa de piedra (sin bisel: va en la pieza lisa)."""
    P.cilindro(x, y, z0 + 0.55, z1, r, mat, seg=seg, tapas=False)
    P.cilindro(x, y, z0, z0 + 0.55, r * 1.55, basa, seg=seg)


def consola(P, x, y, z, rz=0.0, largo=1.6, mat="nogal", flores=True, lampara=False, zona=None):
    """Consola de muro (el muro queda en −Y) con dos cajones, patas de bronce y florero; sirve bajo un espejo de entrada."""
    m = P.inicio()
    h = largo / 2
    sombra(P, -h, h, 0.0, 0.34)
    P.bloque(-h, h, 0.0, 0.38, 0.77, 0.80, mat, r=0.008, sin="y")
    P.caja(-h + 0.03, h - 0.03, 0.0, 0.36, 0.63, 0.77, mat, sin="yZ")
    frente(P, -0.003, 0.003, 0.3608, 0.63, 0.77, "negro")
    guarda(P, "consola_entrada", [("c", min(0, s * (h - 0.03)) + 0.003, max(0, s * (h - 0.03)) - 0.003, 0.632, 0.768, 0.3605, mat, (0.16, 0.70, "bronce", s * h * 0.5)) for s in (-1, 1)], 0.34)
    for s in (-1, 1):
        jaladera(P, s * h * 0.5, 0.36, 0.70, largo=0.16)
        for yy in (0.04, 0.32):
            P.caja(s * (h - 0.07) - 0.014, s * (h - 0.07) + 0.014, yy - 0.014, yy + 0.014, 0.0, 0.63, "bronce", sin="zZ")
        P.caja(s * (h - 0.07) - 0.008, s * (h - 0.07) + 0.008, 0.054, 0.306, 0.12, 0.136, "bronce", sin="yY")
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
    k = max(1, round((largo - 0.1) / 0.56))                    # prendas de verdad (fábrica de objetos): un conjunto cada medio metro
    for i in range(k):
        conjunto(P, "resort_perchero", -h + 0.05 + (i + 0.5) * (largo - 0.1) / k, 0, 1.6, rz=0, var="ABCD"[(i + n) % 4])
    P.mueve_desde(m, (x, y, z), rz)


def mesa_exhibe(P, x, y, z, rz=0.0, largo=1.8, ancho=0.9, cubierta="marmol"):
    """Mesa de exhibición de boutique: prendas dobladas, sombrero y florero."""
    m = P.inicio()
    h, f = largo / 2, ancho / 2
    P.caja(-h, h, -f, f, 0.82, 0.88, cubierta); P.caja(-h + 0.08, h - 0.08, -f + 0.08, f - 0.08, 0.0, 0.82, "nogal", sin="zZ")
    conjunto(P, "resort_boutique_mesa", 0, 0, 0.88, var="A" if cubierta == "marmol" else "B")
    florero(P, 0.1, f - 0.22, 0.88, h=0.42)
    P.mueve_desde(m, (x, y, z), rz)


def camilla(P, x=0, y=0, z=0, rz=0.0, manta="tela_arena"):
    """Camilla de masaje de teca: patas torneadas, entrepaño con toallas, colchón con sábana que cae, manta al pie,
    almohada y cuna facial. La cabecera queda en +Y; el colchón, a 76 cm."""
    m = P.inicio()
    sombra(P, -0.40, 0.40, -1.0, 1.0)
    for sx in (-0.35, 0.35):
        for sy in (-0.88, 0.88):
            P.cilindro(sx, sy, 0.0, 0.58, 0.026, "teca", seg=8, r2=0.038, tapas=False)
        P.caja(sx - 0.02, sx + 0.02, -0.86, 0.86, 0.50, 0.58, "teca", sin="yYZ")
    for sy in (-0.88, 0.88):
        P.caja(-0.33, 0.33, sy - 0.02, sy + 0.02, 0.50, 0.58, "teca", sin="xXZ")
    P.bloque(-0.36, 0.36, -0.90, 0.90, 0.20, 0.225, "teca", r=0.006)
    for i, t in enumerate(("tela_blanca", "tela_blanca", "tela_turquesa", "tela_blanca")):
        for k in range(3 - i % 2):
            P.caja(-0.24, 0.24, -0.72 + i * 0.36, -0.44 + i * 0.36, 0.225 + k * 0.055, 0.277 + k * 0.055, t, sin="z", suave=True)
    P.caja(-0.42, 0.42, -1.0, 1.0, 0.58, 0.745, "tela_blanca", suave=True)
    P.caja(-0.435, 0.435, -1.012, 0.62, 0.44, 0.758, "tela_blanca", sin="z", suave=True)              # sábana que cae a los lados
    P.caja(-0.445, 0.445, -0.98, -0.42, 0.40, 0.772, manta, sin="z", suave=True)                       # manta tejida al pie
    P.caja(-0.26, 0.26, 0.50, 0.84, 0.745, 0.83, "tela_blanca", sin="z", suave=True)
    aro = [(0.15 * math.cos(a), 1.16 + 0.13 * math.sin(a)) for a in [i * PI / 5 for i in range(10)]]
    for i, (ax, ay) in enumerate(aro):                                                                  # cuna facial
        if i not in (7, 8):
            P.caja(ax - 0.055, ax + 0.055, ay - 0.05, ay + 0.05, 0.70, 0.775, "tela_blanca", suave=True)
    P.mueve_desde(m, (x, y, z), rz)


def daybed(P, x=0, y=0, z=0, rz=0.0, largo=1.9, tela="tela_blanca", acento="tela_arena", vestir=None):
    """Diván de terraza: tarima de teca de listones, colchoneta con panza y vivo, respaldo y tres cojines; frente a +Y.
    `vestir` = variante del conjunto `divan_vestido` (toalla enrollada, manta, libro, sombrero)."""
    m = P.inicio()
    h = largo / 2
    sombra(P, -h, h, -0.48, 0.48, m=0.18)
    P.bloque(-h, h, -0.5, 0.5, 0.16, 0.24, "teca", r=0.010)
    for sx in (-1, 1):
        for sy in (-0.42, 0.42):
            P.caja(sx * (h - 0.08) - 0.03, sx * (h - 0.08) + 0.03, sy - 0.03, sy + 0.03, 0.0, 0.16, "teca", sin="zZ")
    P.mullido(-h + 0.03, h - 0.03, -0.44, 0.48, 0.24, 0.42, tela, r=0.045, infla=0.012, n=(3, 1, 1), sin="z")
    for i in range(3):
        P.bloque(-h, h, -0.5, -0.468, 0.36 + i * 0.15, 0.46 + i * 0.15, "teca", r=0.006)
    for sx in (-h + 0.05, 0.0, h - 0.05):
        P.caja(sx - 0.02, sx + 0.02, -0.468, -0.445, 0.24, 0.78, "teca", sin="zy")
    for i, c in enumerate((acento, tela, acento)):
        sx = (i - 1) * (largo / 3.2)
        P.mullido(sx - 0.25, sx + 0.25, -0.36, -0.22, 0.42, 0.84, c, r=0.045, infla=0.038, n=(1, 1, 1), rx=G(14), rz=G((i - 1) * -5))
    P.ancla("asiento", -h / 2, 0.1, 0.42, rz=0, tipo="sofa")
    P.ancla("asiento", h / 2, 0.1, 0.42, rz=0, tipo="sofa")
    if vestir is not None:
        conjunto(P, "divan_vestido", 0, 0, 0.42, var=vestir or None)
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


# ── Villas y Villa Horizonte: mobiliario propio ───────────────────────────────────────────────────────────
#  Lo chico que va encima son anclas `conjunto` de la familia «villa» (herramientas/objetos/conjuntos/villa*.py).
#  `C`, donde aparece, es la pieza lisa de la obra: ahí van los núcleos que estorban el paso (una caja barata que
#  queda oculta dentro del mueble), porque el detalle no choca.
def trio(vars_):
    """Variante según la decoración: trio("ABC") = A en villa, B en villa_b, C en villa_c. arquitectura._variante la resuelve."""
    return "|".join(vars_)


def frentes(P, x0, x1, y, z0, z1, n, cajones=1, mat="nogal", tira="laton", parada=False, clase=None, fondo=0.5):
    """Frentes de mueble que ven a +Y: n hojas o columnas de `cajones`, con junta de sombra y jaladera. `clase` = qué guardan
    (ver `guarda`): con ella se pueden abrir; `fondo` = lo que hay libre detrás."""
    frente(P, x0, x1, y, z0, z1, mat)
    w = (x1 - x0) / n
    if clase and parada:
        guarda(P, clase, [("d" if i % 2 else "i", x0 + i * w + 0.003, x0 + (i + 1) * w - 0.003, z0, z1, y + 0.0005, mat, (0.18, z1 - 0.16, tira, x0 + (i + (0.10 if i % 2 else 0.90)) * w)) for i in range(n)], fondo)
    elif clase:
        guarda(P, clase, [("c", x0 + i * w + 0.003, x0 + (i + 1) * w - 0.003, z1 - (k + 1) * (z1 - z0) / cajones + 0.003, z1 - k * (z1 - z0) / cajones - 0.003, y + 0.0005, mat, (min(0.22, w * 0.45), z1 - k * (z1 - z0) / cajones - 0.055, tira))
                          for i in range(n) for k in range(cajones)], fondo)
    for i in range(n):
        if i:
            frente(P, x0 + i * w - 0.003, x0 + i * w + 0.003, y + 0.0008, z0, z1, "negro")
        cx = x0 + (i + 0.5) * w
        if parada:
            jaladera(P, x0 + (i + (0.90 if i % 2 == 0 else 0.10)) * w, y, z1 - 0.16, largo=0.18, mat=tira, parada=True)
            continue
        for k in range(cajones):
            zt = z1 - k * (z1 - z0) / cajones
            if k:
                frente(P, x0 + i * w, x0 + (i + 1) * w, y + 0.0008, zt - 0.003, zt + 0.003, "negro")
            jaladera(P, cx, y, zt - 0.055, largo=min(0.22, w * 0.45), mat=tira)


def banco_barra(P, x, y, z, alto=0.66, rz=0.0, tela="tela_arena", metal="laton"):
    """Banco de barra con asiento acojinado, respaldo bajo y descansapiés de latón; mira hacia +Y."""
    m = P.inicio()
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.caja(sx * 0.17 - 0.010, sx * 0.17 + 0.010, sy * 0.15 - 0.010, sy * 0.15 + 0.010, 0.0, alto - 0.07, metal, sin="zZ", rx=G(4 * sy), ry=G(-4 * sx), pivote=(sx * 0.17, sy * 0.15, alto))
    P.caja(-0.18, 0.18, 0.165, 0.180, 0.22, 0.236, metal, sin="xX")
    P.mullido(-0.21, 0.21, -0.19, 0.20, alto - 0.075, alto + 0.005, tela, r=0.032, infla=0.010, n=(1, 1, 1))
    P.bloque(-0.20, 0.20, -0.215, -0.165, alto + 0.02, alto + 0.20, tela, r=0.02, rx=G(8), pivote=(0, -0.19, alto))
    P.ancla("asiento", 0, 0, alto, rz=0, tipo="banco")
    P.mueve_desde(m, (x, y, z), rz)


def silla_villa(P, x=0, y=0, z=0, rz=0.0, tela="tela_arena", mat="nogal", ancla=True):
    """Silla de comedor tapizada: patas ahusadas, asiento con panza y respaldo curvo a 82 cm; mira hacia +Y."""
    m = P.inicio()
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.caja(sx * 0.195 - 0.014, sx * 0.195 + 0.014, sy * 0.185 - 0.014, sy * 0.185 + 0.014, 0.0, 0.40, mat, sin="zZ", rx=G(4 * sy), ry=G(-3 * sx), pivote=(sx * 0.195, sy * 0.185, 0.40))
    P.mullido(-0.235, 0.235, -0.225, 0.235, 0.385, 0.475, tela, r=0.032, infla=0.010, n=(1, 1, 1))
    P.bloque(-0.225, 0.225, -0.265, -0.205, 0.50, 0.84, tela, r=0.022, rx=G(9), pivote=(0, -0.23, 0.46))
    for sx in (-1, 1):
        P.caja(sx * 0.17 - 0.012, sx * 0.17 + 0.012, -0.245, -0.222, 0.40, 0.52, mat, sin="zZ")
    if ancla:
        P.ancla("asiento", 0, 0.02, 0.47, rz=0, tipo="silla")
    P.mueve_desde(m, (x, y, z), rz)


def mantel_lino(P, h, a, z, acento="tela_turquesa", caida=0.245, mat="lino"):
    """Mantel de mesa de gala (media mesa `h` × `a`): se dobla en el canto, cae en ondas suaves, en las esquinas junta la tela en
    pliegues que cuelgan más, y termina en listón de color y dobladillo. Encima, camino de mesa que cuelga por las cabeceras."""
    r = 0.028; borde = []                                      # (x, y, nx, ny, qué tan esquina, metros recorridos)
    def lado(x0, y0, x1, y1, nx, ny):
        L = math.hypot(x1 - x0, y1 - y0); n = max(6, round(L / 0.075))
        for i in range(n): q = i / n; d = min(q, 1 - q) * L; borde.append((x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, nx, ny, max(0.0, 1 - d / 0.20)))
    def esquina(cx, cy, a0):
        for i in range(6): q = a0 + PI / 2 * i / 6; borde.append((cx + r * math.cos(q), cy + r * math.sin(q), math.cos(q), math.sin(q), 1.0 + math.sin(PI * i / 6)))
    lado(-h + r, -a, h - r, -a, 0, -1); esquina(h - r, -a + r, -PI / 2); lado(h, -a + r, h, a - r, 1, 0); esquina(h - r, a - r, 0.0); lado(h - r, a, -h + r, a, 0, 1); esquina(-h + r, a - r, PI / 2); lado(-h, a - r, -h, -a + r, -1, 0); esquina(-h + r, -a + r, PI)
    m = len(borde); s, arco = 0.0, []
    for i in range(m): arco.append(s); s += math.dist(borde[i][:2], borde[(i + 1) % m][:2])
    vueltas = max(8, round(s / 0.40))
    def fila(v, sep=0.0):
        F = []
        for (x, y, nx, ny, c), u in zip(borde, arco):
            f = 2 * PI * vueltas * u / s; e = max(0.0, c - 1.0); k = min(1.0, c)
            d = 0.007 + v * (0.012 + 0.010 * math.sin(f) + 0.005 * math.sin(2.3 * f + 1.1) + 0.055 * e - 0.022 * k * (1 - e)) + sep; F.append((x + nx * d, y + ny * d, z - (0.004 if v > 0 else 0.0) - caida * v * (1 + 0.24 * k * k * (0.55 + 0.45 * e))))
        return F + F[:1]
    tira(P, [fila(v) for v in (1.0, 0.97, 0.90, 0.72, 0.45, 0.18, 0.045)] + [[(x - nx * 0.004, y - ny * 0.004, z) for x, y, nx, ny, _ in borde + borde[:1]]], mat)
    tira(P, [fila(1.0, 0.0022), fila(0.965, 0.0022)], mat); tira(P, [fila(0.915, 0.0020), fila(0.845, 0.0020)], acento); tira(P, [fila(0.825, 0.0018), fila(0.812, 0.0018)], "laton")      # dobladillo, listón y vivo
    P.piso(-h + 0.004, h - 0.004, -a + 0.004, a - 0.004, z, mat)
    w = 0.17; zc = z + 0.0008                                  # camino de mesa
    P.piso(-h, h, -w, w, zc, acento)
    for u in (-1, 1): P.piso(-h, h, *sorted((u * (w - 0.022), u * (w - 0.012))), zc + 0.0006, "laton")
    for u in (-1, 1):
        def cae(v, dy=0.0, w0=-w, w1=w): return [(u * (h + 0.0105 + v * (0.018 + 0.006 * math.sin(9 * q + 1)) + dy), (w0 + (w1 - w0) * q) * u, z + 0.0008 - 0.20 * v) for q in [i / 6 for i in range(7)]]
        tira(P, [cae(1.0), cae(0.5), cae(0.06), [(u * h, y, zc) for _, y, _ in cae(0)]], acento); tira(P, [cae(1.0, 0.0012), cae(0.94, 0.0012)], "laton")
        for i in range(9): y = u * (-w + 0.02 + (2 * w - 0.04) * i / 8); P.caja(u * (h + 0.030) - 0.004, u * (h + 0.030) + 0.004, y - 0.006, y + 0.006, z - 0.235, z - 0.198, acento)      # flecos


def mesa_villa(P, x=0, y=0, z=0, largo=2.8, ancho=1.05, rz=0.0, sillas=3, mat="nogal", tela="tela_arena", puesto="puesto_cena", centro="villa_comedor_centro", var=None, vars_puesto=None,
               cubierta=None, mantel=False, tarjetas=False):
    """Mesa de comedor servida: cubierta de cantos matados a 74 cm sobre dos pedestales, sillas tapizadas, un puesto
    completo por asiento y centro de mesa a lo largo."""
    m = P.inicio()
    h, a = largo / 2, ancho / 2
    sombra(P, -h + 0.1, h - 0.1, -a + 0.1, a - 0.1, m=0.3)
    P.bloque(-h, h, -a, a, 0.70, 0.74, cubierta or mat, r=0.010)
    P.caja(-h + 0.12, h - 0.12, -a + 0.12, a - 0.12, 0.665, 0.70, mat, sin="zZ")
    if isinstance(mantel, str): mantel_lino(P, h + 0.012, a + 0.012, 0.7415, mantel)      # mantel de lino con caída, pliegues y camino del color que se diga
    elif mantel:                                               # mantel largo de lino con caída de 28 cm
        P.caja(-h - 0.012, h + 0.012, -a - 0.012, a + 0.012, 0.735, 0.7415, "tela_blanca", sin="z")
        for f, u in ((frente, 1), (atras, -1)):
            f(P, -h - 0.012, h + 0.012, u * (a + 0.013), 0.46, 0.741, "tela_blanca")
        derecha(P, h + 0.013, -a - 0.013, a + 0.013, 0.46, 0.741, "tela_blanca"); izquierda(P, -h - 0.013, -a - 0.013, a + 0.013, 0.46, 0.741, "tela_blanca")
    for sx in (-1, 1):
        c = sx * (h - 0.55)
        P.bloque(c - 0.05, c + 0.05, -a + 0.22, a - 0.22, 0.03, 0.70, mat, r=0.012, sin="Z")
        P.bloque(c - 0.16, c + 0.16, -a + 0.14, a - 0.14, 0.0, 0.035, mat, r=0.008, sin="z")
    P.caja(-h + 0.55, h - 0.55, -0.03, 0.03, 0.18, 0.24, "laton", sin="xX")
    for i in range(sillas):
        sx = -h + (i + 0.5) * largo / sillas
        for s, giro in ((-1, 0.0), (1, PI)):
            silla_villa(P, sx, s * (a + 0.24), 0, rz=giro, mat=mat, tela=tela)
            if puesto:
                v = vars_puesto[(i * 2 + (s > 0)) % len(vars_puesto)] if vars_puesto else None
                conjunto(P, puesto, sx, s * (a - 0.215), 0.7425, rz=giro, var=v)
                if tarjetas:
                    conjunto(P, "villa_tarjeta", sx, s * (a - 0.215) - s * 0.22, 0.7425, rz=giro)
    if centro:
        conjunto(P, centro, 0, 0, 0.7425, var=var)
    P.mueve_desde(m, (x, y, z), rz)


def cocina_villa(P, x, y, z, C=None, rz=0.0, largo=5.9, alto=2.62, zona="cocina", piedra="marmol", muro="zellige"):
    """Cocina de autor: torre con refrigerador integrado de dos hojas y columna de hornos; cubierta con tarja y
    parrilla de cinco quemadores bajo la campana; repisas abiertas iluminadas con la vajilla; isla en cascada con
    cuatro bancos. El muro queda en −Y. De izquierda a derecha: refrigerador, hornos, preparación, parrilla, tarja, café."""
    m = P.inicio()
    h = largo / 2
    a, b = -h + 0.92, -h + 1.60                                # fin del refrigerador, fin de los hornos
    # Torre
    P.caja(-h, b, 0.0, 0.64, 0.10, alto, "nogal", sin="yz")
    P.caja(-h + 0.02, h - 0.02, 0.0, 0.57, 0.0, 0.10, "negro", sin="yzZ")
    for x0, x1 in ((-h + 0.004, -h + 0.458), (-h + 0.462, a - 0.004)):
        P.bloque(x0, x1, 0.64, 0.662, 0.94, alto - 0.004, "nogal", r=0.004, sin="y")
    for z0, z1 in ((0.105, 0.515), (0.521, 0.934)):
        P.bloque(-h + 0.004, a - 0.004, 0.64, 0.662, z0, z1, "nogal", r=0.004, sin="y"); jaladera(P, (-h + a) / 2, 0.662, z1 - 0.07, largo=0.5, mat="laton")
    for s in (-1, 1):
        jaladera(P, (-h + a) / 2 + s * 0.045, 0.662, 1.45, largo=0.72, mat="laton", parada=True)
    P.bloque(a + 0.004, b - 0.004, 0.64, 0.662, 0.105, 0.62, "nogal", r=0.004, sin="y"); jaladera(P, (a + b) / 2, 0.662, 0.55, largo=0.3, mat="laton")
    P.bloque(a + 0.004, b - 0.004, 0.64, 0.662, 1.86, alto - 0.004, "nogal", r=0.004, sin="y"); jaladera(P, (a + b) / 2, 0.662, 1.93, largo=0.3, mat="laton")
    guarda(P, "cocina_fria", [("c", -h + 0.004, a - 0.004, z0, z1, 0.662, "nogal", (0.5, z1 - 0.07, "laton")) for z0, z1 in ((0.521, 0.934), (0.105, 0.515))], 0.58)
    guarda(P, "cocina_horno", [("c", a + 0.004, b - 0.004, 0.105, 0.62, 0.662, "nogal", (0.3, 0.55, "laton"))], 0.58)
    guarda(P, "cocina_alta", [("i", a + 0.004, b - 0.004, 1.86, alto - 0.004, 0.662, "nogal", (0.3, 1.93, "laton", (a + b) / 2))], 0.58)
    guarda(P, "refrigerador", [("i", -h + 0.004, -h + 0.458, 0.94, alto - 0.004, 0.662, "nogal", (0.72, 1.45, "laton", (-h + a) / 2 - 0.045)), ("d", -h + 0.462, a - 0.004, 0.94, alto - 0.004, 0.662, "nogal", (0.72, 1.45, "laton", (-h + a) / 2 + 0.045))], 0.58)
    for z0, z1, panel in ((0.63, 1.22, 1.13), (1.24, 1.85, 1.76)):
        P.bloque(a + 0.03, b - 0.03, 0.64, 0.665, z0, z1, "vidrio_oscuro", r=0.006, sin="y")
        frente(P, a + 0.09, b - 0.09, 0.6658, z0 + 0.08, panel - 0.09, "luz_botellero" if z0 < 1 else "negro")
        P.caja(a + 0.07, b - 0.07, 0.69, 0.706, panel - 0.055, panel - 0.037, "laton", sin="")
        for xx in (a + 0.10, b - 0.10):
            P.caja(xx - 0.006, xx + 0.006, 0.664, 0.692, panel - 0.052, panel - 0.040, "laton", sin="yY")
    conjunto(P, "villa_trapo", (a + b) / 2 - 0.08, 0.698, 1.084, var="A")
    # Muebles bajos: cajones con junta; la cubierta deja el hueco de la tarja
    P.caja(b, h, 0.0, 0.60, 0.10, 0.90, "nogal", sin="yZx")
    cp, ct = b + 1.35, b + 2.66                                   # centros de parrilla y tarja
    frentes(P, b + 0.004, cp - 0.46, 0.602, 0.105, 0.895, 2, 3, clase="cocina_prep"); frentes(P, cp - 0.454, cp + 0.454, 0.602, 0.105, 0.895, 1, 2, clase="cocina_fuego")
    frentes(P, cp + 0.46, ct - 0.40, 0.602, 0.105, 0.895, 1, 3, clase="cocina_mesa"); frentes(P, ct - 0.394, ct + 0.394, 0.602, 0.105, 0.895, 2, 1, parada=True, clase="cocina_tarja"); frentes(P, ct + 0.40, h - 0.004, 0.602, 0.105, 0.895, 1, 3, clase="cocina_cafe")
    P.bloque(b, ct - 0.34, 0.0, 0.635, 0.90, 0.94, piedra, r=0.006, sin="yX"); P.bloque(ct + 0.34, h, 0.0, 0.635, 0.90, 0.94, piedra, r=0.006, sin="yx")
    P.caja(ct - 0.34, ct + 0.34, 0.0, 0.14, 0.90, 0.94, piedra, sin="yxX"); P.bloque(ct - 0.34, ct + 0.34, 0.53, 0.635, 0.90, 0.94, piedra, r=0.006, sin="xX")
    P.quad((ct - 0.34, 0.14, 0.72), (ct + 0.34, 0.14, 0.72), (ct + 0.34, 0.53, 0.72), (ct - 0.34, 0.53, 0.72), "acero")
    frente(P, ct - 0.34, ct + 0.34, 0.14, 0.72, 0.935, "acero"); atras(P, ct - 0.34, ct + 0.34, 0.53, 0.72, 0.935, "acero")
    derecha(P, ct - 0.34, 0.14, 0.53, 0.72, 0.935, "acero"); izquierda(P, ct + 0.34, 0.14, 0.53, 0.72, 0.935, "acero")
    P.disco(ct, 0.33, 0.7206, 0.040, "bronce", seg=16); P.disco(ct, 0.33, 0.7212, 0.030, "negro", seg=14); tarja(P, ct, 0, 0.94)
    frente(P, b, h, 0.012, 0.94, alto, muro)
    # Parrilla y campana
    P.bloque(cp - 0.45, cp + 0.45, 0.07, 0.56, 0.94, 0.952, "vidrio_oscuro", r=0.004, sin="z")
    for qx, qy, r in ((-0.30, 0.20, 0.07), (-0.30, 0.42, 0.055), (0.0, 0.30, 0.09), (0.30, 0.20, 0.055), (0.30, 0.42, 0.07)):
        P.cilindro(cp + qx, qy, 0.952, 0.962, r * 0.55, "negro", seg=10)
        for k in (0, 1):
            P.caja(cp + qx - r * 1.3, cp + qx + r * 1.3, qy - 0.006, qy + 0.006, 0.964, 0.974, "negro", rz=k * PI / 2 + PI / 4, sin="xX")
    for k in range(5):
        P.cilindro(cp - 0.16 + k * 0.08, 0.535, 0.952, 0.972, 0.014, "laton", seg=8)
    co = [(cp + sx * w, y_, z_) for z_, w, y1 in ((1.62, 0.52, 0.54), (1.76, 0.52, 0.54), (2.10, 0.24, 0.36), (alto, 0.22, 0.34)) for sx, y_ in ((-1, 0.0), (1, 0.0), (1, y1), (-1, y1))]
    P.malla(co, [(k * 4 + i, k * 4 + (i + 1) % 4, k * 4 + 4 + (i + 1) % 4, k * 4 + 4 + i) for k in range(3) for i in (1, 2, 3)], "interior")
    P.caja(cp - 0.53, cp + 0.53, 0.0, 0.55, 1.60, 1.635, "laton", sin="yz"); P.piso(cp - 0.48, cp + 0.48, 0.05, 0.50, 1.612, "luz_foco", abajo=True)
    # Repisas abiertas con luz abajo
    r0, r1 = cp + 0.62, h - 0.05
    for i, zz in enumerate((1.46, 1.92)):
        P.bloque(r0, r1, 0.012, 0.28, zz - 0.035, zz, "nogal", r=0.006, sin="y"); P.piso(r0 + 0.05, r1 - 0.05, 0.04, 0.10, zz - 0.036, "luz_indirecta", abajo=True)
        for k in range(2):
            conjunto(P, "villa_cocina_repisa", r0 + (r1 - r0) * (0.25 + 0.5 * k), 0.012, zz, var=trio(("ABC", "CDA", "BCD", "DAB")[i * 2 + k]))
    conjunto(P, "villa_tazas", r1 - 0.45, 0.16, 1.424, var="A")
    conjunto(P, "villa_cocina_prep", b + 0.45, 0.012, 0.94, var=trio("ABC")); conjunto(P, "villa_cocina_fuegos", cp, 0.012, 0.94, var=trio("ABC"))
    conjunto(P, "villa_cocina_tarja", ct, 0.012, 0.94, var=trio("ABC")); conjunto(P, "villa_cocina_cafe", h - 0.55, 0.012, 0.94, var=trio("ABC"))
    # Isla en cascada
    ix0, ix1, iy0, iy1 = -h + 1.45, h - 1.35, 1.75, 2.75
    P.bloque(ix0, ix1, iy0, iy1, 0.90, 0.95, piedra, r=0.008)
    for x0, x1 in ((ix0, ix0 + 0.05), (ix1 - 0.05, ix1)):
        P.bloque(x0, x1, iy0, iy1, 0.0, 0.902, piedra, r=0.008, sin="zZ")
    P.caja(ix0 + 0.05, ix1 - 0.05, iy0 + 0.03, iy1 - 0.30, 0.08, 0.90, "nogal", sin="xXzZ")
    frente(P, ix0 + 0.05, ix1 - 0.05, iy1 - 0.298, 0.08, 0.90, "lambrin")
    g = P.inicio(); frentes(P, ix0 + 0.054, ix1 - 0.054, 0.0, 0.085, 0.895, 4, 2, mat="teca", clase="cocina_isla", fondo=0.60); P.mueve_desde(g, (ix0 + ix1, iy0 + 0.028, 0), PI)
    P.caja(ix0 + 0.07, ix1 - 0.07, iy0 + 0.08, iy1 - 0.34, 0.0, 0.08, "negro", sin="zZ"); frente(P, ix0 + 0.06, ix1 - 0.06, iy1 - 0.296, 0.84, 0.86, "luz_indirecta")
    sombra(P, ix0, ix1, iy0, iy1, m=0.2)
    n = 4
    for i in range(n):
        banco_barra(P, ix0 + 0.42 + i * (ix1 - ix0 - 0.84) / (n - 1), iy1 + 0.22, 0, alto=0.68, rz=PI)
    conjunto(P, "villa_cocina_isla", (ix0 + ix1) / 2, (iy0 + iy1) / 2, 0.95, var=trio("ABC"))
    for i in range(3):
        lampara_villa(P, (ix0 + ix1) / 2 + (i - 1) * 0.95, 2.25, alto + 0.36, cuelga=1.02, r=0.17, mat="laton", zona=zona, ancla=(i == 1))
    P.mueve_desde(m, (x, y, z), rz)
    if C is not None:                                            # núcleos que sí estorban
        g = C.inicio()
        C.caja(-h + 0.03, b - 0.03, 0.02, 0.61, 0.0, alto - 0.03, "teca", sin="yz"); C.caja(b, h - 0.03, 0.02, 0.57, 0.0, 0.70, "teca", sin="yzx"); C.caja(ix0 + 0.07, ix1 - 0.07, iy0 + 0.08, iy1 - 0.34, 0.0, 0.88, "teca", sin="z")
        C.mueve_desde(g, (x, y, z), rz)


def vitrina(P, x, y, z, rz=0.0, ancho=1.45, alto=2.55, C=None):
    """Vitrina del bar: gabinete bajo de listones, espejo ahumado al fondo, cuatro entrepaños de cristal con luz:
    dos con botellas de verdad y dos con copas. El muro queda en −Y."""
    m = P.inicio()
    h = ancho / 2
    P.caja(-h, h, 0.0, 0.42, 0.08, 0.86, "nogal", sin="yz"); frente(P, -h + 0.03, h - 0.03, 0.4215, 0.10, 0.84, "lambrin"); P.caja(-h + 0.03, h - 0.03, 0.0, 0.37, 0.0, 0.08, "negro", sin="yzZ")
    frente(P, -0.003, 0.003, 0.4222, 0.10, 0.84, "negro")
    guarda(P, "vitrina", [("i" if s < 0 else "d", min(0, s * (h - 0.03)) + 0.003, max(0, s * (h - 0.03)) - 0.003, 0.10, 0.84, 0.422, "lambrin", (0.22, 0.60, "laton", s * 0.05)) for s in (-1, 1)], 0.40)
    for s in (-1, 1):
        jaladera(P, s * 0.05, 0.4215, 0.60, largo=0.22, mat="laton", parada=True)
    P.bloque(-h - 0.01, h + 0.01, 0.0, 0.44, 0.86, 0.89, "marmol_verde", r=0.006, sin="y")
    for s in (-1, 1):
        P.caja(s * h, s * (h - 0.035), 0.0, 0.36, 0.89, alto, "nogal", sin="yz")
    P.caja(-h, h, 0.0, 0.36, alto - 0.05, alto, "nogal", sin="yxX")
    frente(P, -h + 0.035, h - 0.035, 0.012, 0.89, alto - 0.05, "madera_clara")
    for s in (-1, 1):                                          # luz en los dos cantos y bajo cada entrepaño
        P.caja(s * (h - 0.036), s * (h - 0.048), 0.05, 0.065, 0.90, alto - 0.06, "luz_botellero", sin="zZy")
    for i, zz in enumerate((1.26, 1.66, 2.06)):
        P.caja(-h + 0.035, h - 0.035, 0.02, 0.33, zz - 0.014, zz, "vidrio_baranda", sin="xX"); P.caja(-h + 0.035, h - 0.035, 0.325, 0.335, zz - 0.016, zz + 0.002, "laton", sin="xX"); P.piso(-h + 0.05, h - 0.05, 0.03, 0.05, zz - 0.0165, "luz_indirecta", abajo=True)
    for sx in (-0.25, 0.25):
        conjunto(P, "villa_copas_riel", sx, 0.18, alto - 0.05, var="A")
    for i, zz in enumerate((0.89, 1.26, 1.66)):
        conjunto(P, "repisa_botellas" if i < 2 else "villa_vitrina_copas", 0, 0.11 if i < 2 else 0.18, zz + 0.001, var=trio("ABD" if i == 0 else "BCA") if i < 2 else trio("ABA"))
    P.mueve_desde(m, (x, y, z), rz)
    if C is not None:
        g = C.inicio(); C.caja(-h + 0.03, h - 0.03, 0.02, 0.38, 0.0, 0.84, "teca", sin="yz"); C.mueve_desde(g, (x, y, z), rz)


def barra_villa(P, x, y, z, rz=0.0, largo=1.7, bancos=3, C=None, conj="villa_bar", frente_mat="lambrin", piedra="marmol_verde", var=None):
    """Barra de bar de casa: frente de listones, cubierta de piedra verde en voladizo, descansapiés de latón y bancos
    del lado de +Y (el cantinero queda en −Y)."""
    m = P.inicio()
    h = largo / 2
    sombra(P, -h, h, -0.25, 0.25)
    P.caja(-h + 0.03, h - 0.03, -0.24, 0.16, 0.06, 1.02, "nogal", sin="zZY"); frente(P, -h + 0.03, h - 0.03, 0.161, 0.06, 1.02, frente_mat); P.caja(-h + 0.06, h - 0.06, -0.2, 0.12, 0.0, 0.06, "negro", sin="zZ")
    P.bloque(-h, h, -0.29, 0.31, 1.02, 1.065, piedra, r=0.008); frente(P, -h + 0.05, h - 0.05, 0.163, 0.985, 1.005, "luz_indirecta")
    P.caja(-h + 0.06, h - 0.06, 0.255, 0.280, 0.20, 0.225, "laton", sin="")
    for sx in (-h + 0.2, h - 0.2):
        P.caja(sx - 0.01, sx + 0.01, 0.16, 0.26, 0.205, 0.22, "laton", sin="yY")
    for i in range(bancos):
        banco_barra(P, -h + (i + 0.5) * largo / bancos, 0.62, 0, alto=0.76, rz=PI)
    conjunto(P, conj, 0, 0, 1.065, var=var or trio("ABC"))
    P.mueve_desde(m, (x, y, z), rz)
    if C is not None:
        g = C.inicio(); C.caja(-h + 0.06, h - 0.06, -0.2, 0.12, 0.0, 1.0, "teca", sin="z"); C.mueve_desde(g, (x, y, z), rz)


def librero(P, x, y, z, rz=0.0, tramos=3, vars_=("ABC", "BCD", "CDE", "DEF"), C=None, fondo=0.36, doble=True, mat="nogal"):
    """Librero de tramos de 90 cm y 2.14 m de alto, abierto por los dos lados (o con respaldo si doble=False): divide la
    sala de la zona de lectura. Los costados y entrepaños estorban el paso, así que van en la pieza `C`."""
    Q = C if C is not None else P
    f = fondo / 2
    h = tramos * 0.45
    for pieza, dibuja in ((Q, 1), (P, 2)):
        g = pieza.inicio()
        if dibuja == 1:
            for i in range(tramos + 1):
                xx = -h + i * 0.9
                pieza.caja(xx - 0.02, xx + 0.02, -f, f, 0.0, 2.14, mat if C is None else "teca", sin="z")
            for zz in (0.08, 0.50, 0.92, 1.30, 1.66, 2.14):
                pieza.caja(-h, h, -f, f, zz - 0.03, zz, mat if C is None else "teca", sin="xX")
            if not doble:
                frente(pieza, -h, h, -f + 0.01, 0.08, 2.11, "madera_clara")
        else:
            sombra(pieza, -h, h, -f, f)
            for i in range(tramos):
                conjunto(pieza, "villa_librero", -h + (i + 0.5) * 0.9, 0, 0.08, var=trio(vars_[i % len(vars_)]))
            for zz in (0.92, 1.66):
                for s in (-1, 1):
                    pieza.piso(-h + 0.04, h - 0.04, s * (f - 0.05), s * (f - 0.03), zz - 0.0305, "luz_indirecta", abajo=True) if s > 0 else pieza.piso(-h + 0.04, h - 0.04, -f + 0.03, -f + 0.05, zz - 0.0305, "luz_indirecta", abajo=True)
        pieza.mueve_desde(g, (x, y, z), rz)


def mesa_recibidor(P, x, y, z, r=0.65, C=None, conj="villa_recibidor", var=None, piedra="marmol"):
    """Mesa redonda del recibidor: cubierta de piedra de canto redondo sobre un tambor de listones con anillo de latón."""
    sombra(P, x - r * 0.7, x + r * 0.7, y - r * 0.7, y + r * 0.7, z, m=0.25)
    P.cilindro(x, y, z + 0.715, z + 0.735, r - 0.014, piedra, seg=36, r2=r); P.cilindro(x, y, z + 0.735, z + 0.758, r, piedra, seg=36, r2=r - 0.010, tapas=True)
    P.cilindro(x, y, z + 0.06, z + 0.72, r * 0.42, "lambrin", seg=24, tapas=False); P.cilindro(x, y, z, z + 0.06, r * 0.58, "laton", seg=24, r2=r * 0.56); P.cilindro(x, y, z + 0.69, z + 0.715, r * 0.50, "laton", seg=24)
    if conj:
        conjunto(P, conj, x, y, z + 0.758, var=var or trio("ABC"))
    if C is not None:
        C.cilindro(x, y, z, z + 0.70, r * 0.40, "teca", seg=8)


def mesa_juegos(P, x, y, z, rz=0.0, lado=0.95, tela="tela_arena"):
    """Mesa de juegos con paño y canto de madera, cuatro sillas tapizadas y un juego a media partida."""
    m = P.inicio()
    a = lado / 2
    sombra(P, -a, a, -a, a)
    P.bloque(-a, a, -a, a, 0.70, 0.745, "nogal", r=0.012); P.piso(-a + 0.07, a - 0.07, -a + 0.07, a - 0.07, 0.7462, "pano_verde")
    P.cilindro(0, 0, 0.05, 0.70, 0.07, "nogal", seg=12, r2=0.11, tapas=False); P.cilindro(0, 0, 0.0, 0.05, 0.30, "laton", seg=20, r2=0.27)
    for k in range(4):
        silla_villa(P, (a + 0.26) * math.sin(k * PI / 2), -(a + 0.26) * math.cos(k * PI / 2), 0, rz=k * PI / 2, tela=tela)
    conjunto(P, "villa_juegos", 0, 0, 0.7465, var=trio("ABC"))
    P.mueve_desde(m, (x, y, z), rz)


def dosel(P, x, y, z, rz=0.0, ancho=2.2, largo=2.2, alto=2.45):
    """Dosel ligero para la cama king: cuatro postes de bronce, bastidor y caída de velo recogida en las esquinas.
    Mismo origen que cama_king."""
    m = P.inicio()
    a, y0, y1 = ancho / 2, -1.02, largo - 1.02
    for sx in (-1, 1):
        for yy in (y0, y1):
            P.caja(sx * a - 0.018, sx * a + 0.018, yy - 0.018, yy + 0.018, 0.0, alto, "bronce", sin="zZ")
            _onda(P, yy + (0.03 if yy < 0 else -0.03), yy + (0.36 if yy < 0 else -0.36), sx * a, 0.03, alto - 0.03, "y", "velo", 3, 0.035, k=4)
        P.caja(sx * a - 0.018, sx * a + 0.018, y0, y1, alto - 0.036, alto, "bronce", sin="yY")
        _onda(P, sx * (a - 0.03), sx * (a - 0.30), y1, 0.03, alto - 0.03, "x", "velo", 2, 0.035, k=4)
    for yy in (y0, y1):
        P.caja(-a, a, yy - 0.018, yy + 0.018, alto - 0.036, alto, "bronce", sin="xX")
    for i in range(5):                                       # tela tendida entre los travesaños, con panza
        ya, yb = y0 + (y1 - y0) * i / 5, y0 + (y1 - y0) * (i + 1) / 5
        ym = (ya + yb) / 2
        P.quad((-a, ya, alto - 0.03), (a, ya, alto - 0.03), (a, ym, alto - 0.12), (-a, ym, alto - 0.12), "velo"); P.quad((-a, ym, alto - 0.12), (a, ym, alto - 0.12), (a, yb, alto - 0.03), (-a, yb, alto - 0.03), "velo")
    P.mueve_desde(m, (x, y, z), rz)


def tocador_vanidad(P, x, y, z, rz=0.0, largo=1.2):
    """Tocador de la recámara: mesa esbelta con cajón, espejo redondo de mesa, joyero y banco acojinado."""
    m = P.inicio()
    h = largo / 2
    sombra(P, -h, h, 0.0, 0.42)
    P.bloque(-h, h, 0.0, 0.46, 0.735, 0.765, "nogal", r=0.008, sin="y"); P.caja(-h + 0.03, h - 0.03, 0.0, 0.43, 0.63, 0.735, "nogal", sin="yZ")
    frentes(P, -h + 0.03, h - 0.03, 0.431, 0.635, 0.733, 2, 1, clase="vanidad", fondo=0.40)
    for s in (-1, 1):
        for yy in (0.04, 0.40):
            P.caja(s * (h - 0.05) - 0.012, s * (h - 0.05) + 0.012, yy - 0.012, yy + 0.012, 0.0, 0.63, "laton", sin="zZ")
    P.cilindro(0, 0.62, 0.0, 0.08, 0.17, "nogal", seg=16); P.cilindro(0, 0.62, 0.08, 0.38, 0.20, "tela_turquesa", seg=20, tapas=False); P.cilindro(0, 0.62, 0.38, 0.44, 0.215, "tela_turquesa", seg=20, r2=0.18)
    P.ancla("asiento", 0, 0.62, 0.44, rz=PI, tipo="banco")
    conjunto(P, "villa_vanidad", 0, 0, 0.765, var=trio("ABC"))
    P.mueve_desde(m, (x, y, z), rz)


def asador(P, x, y, z, rz=0.0, largo=2.7, C=None, piedra="laja", conjuntos=True):
    """Asador de obra: cuerpo de piedra, cubierta de granito, parrilla con brasas, campana baja de acero y nicho para
    carbón y leña. El parrillero se para en +Y."""
    m = P.inicio()
    h = largo / 2
    g0 = -h + 0.30                                             # la parrilla va de g0 a g0 + 0.84
    sombra(P, -h, h, -0.36, 0.36)
    P.caja(-h, h, -0.36, -0.30, 0.0, 0.86, piedra, sin="zZ")
    for x0, x1 in ((-h, -h + 0.14), (g0 + 0.96, g0 + 1.06), (h - 0.14, h)):
        P.caja(x0, x1, -0.30, 0.34, 0.0, 0.86, piedra, sin="zZy")
    P.caja(g0 + 1.06, h - 0.14, -0.30, 0.32, 0.06, 0.86, "teca", sin="yxXzZ"); frentes(P, g0 + 1.062, h - 0.142, 0.321, 0.07, 0.85, 2, 1, mat="teca", tira="acero", parada=True, clase="asador", fondo=0.58)
    for x0, x1, y0, y1 in ((-h - 0.03, g0, -0.39, 0.39), (g0 + 0.84, h + 0.03, -0.39, 0.39)):
        P.bloque(x0, x1, y0, y1, 0.86, 0.905, "piedra_oscura", r=0.008)
    P.caja(g0, g0 + 0.84, -0.39, -0.28, 0.86, 0.905, "piedra_oscura", sin="xX"); P.caja(g0, g0 + 0.84, 0.28, 0.39, 0.86, 0.905, "piedra_oscura", sin="xX")
    P.caja(g0, g0 + 0.84, -0.28, 0.28, 0.70, 0.715, "negro", sin=""); frente(P, g0, g0 + 0.84, -0.279, 0.715, 0.905, "negro"); atras(P, g0, g0 + 0.84, 0.279, 0.715, 0.905, "negro")
    P.piso(g0 + 0.03, g0 + 0.81, -0.25, 0.25, 0.76, "luz_brasa")
    for i in range(17):
        xx = g0 + 0.02 + i * 0.05
        P.caja(xx - 0.004, xx + 0.004, -0.28, 0.28, 0.890, 0.898, "acero", sin="yYz")
    for yy in (-0.15, 0.15):
        P.caja(g0, g0 + 0.84, yy - 0.006, yy + 0.006, 0.878, 0.890, "acero", sin="xXz")
    co = [(g0 + 0.42 + sx * w, y_, z_) for z_, w, ya, yb in ((1.62, 0.50, -0.36, 0.34), (1.72, 0.50, -0.36, 0.34), (2.02, 0.16, -0.34, -0.04), (2.55, 0.14, -0.33, -0.05)) for sx, y_ in ((-1, ya), (1, ya), (1, yb), (-1, yb))]
    P.malla(co, [(k * 4 + i, k * 4 + (i + 1) % 4, k * 4 + 4 + (i + 1) % 4, k * 4 + 4 + i) for k in range(3) for i in range(4)] + [(12, 13, 14, 15)], "acero")
    P.quad((g0 - 0.08, -0.36, 1.622), (g0 - 0.08, 0.34, 1.622), (g0 + 0.92, 0.34, 1.622), (g0 + 0.92, -0.36, 1.622), "negro")
    P.caja(g0 - 0.10, g0 + 0.94, -0.36, -0.32, 0.905, 1.72, "laja" if piedra == "laja" else piedra, sin="z")
    if conjuntos:
        conjunto(P, "villa_parrilla", g0 + 0.42, 0, 0.898, rz=PI, var="A"); conjunto(P, "villa_asador_barra", (g0 + 0.90 + h) / 2 + 0.02, 0, 0.905, var=trio("ABC"))
        conjunto(P, "villa_asador_bajo", g0 + 0.40, 0.02, 0.0, var="A"); conjunto(P, "villa_asador_muro", g0 + 0.42, -0.318, 1.44, var="A")
    P.mueve_desde(m, (x, y, z), rz)
    if C is not None:
        g = C.inicio(); C.caja(-h + 0.05, h - 0.05, -0.28, 0.28, 0.0, 0.69, "teca", sin="z"); C.mueve_desde(g, (x, y, z), rz)


def regadera_exterior(P, x, y, z, rz=0.0, ancho=1.3):
    """Regadera de jardín: mampara de listones de teca, tubo cuadrado y placa de lluvia de latón, piso de listones sobre piedra."""
    m = P.inicio()
    h = ancho / 2
    P.caja(-h, h, 0.0, ancho, 0.0, 0.075, "piedra_oscura", sin="z")
    for i in range(8):
        P.caja(-h + 0.04, h - 0.04, 0.09 + i * 0.145, 0.205 + i * 0.145, 0.075, 0.095, "teca", sin="z")
    P.caja(-h, h, -0.02, 0.02, 0.10, 2.25, "lambrin", sin="z")
    for s in (-1, 1):
        P.bloque(s * h, s * (h + 0.06), -0.05, 0.05, 0.0, 2.35, "teca", r=0.008, sin="z")
    P.bloque(-h - 0.06, h + 0.06, -0.06, 0.06, 2.25, 2.33, "teca", r=0.008)
    py, pa = placa_lluvia(P, 2.282, ancho, 0.021, mat="laton")
    P.bloque(-0.50, 0.50, 0.0215, 0.030, 0.96, 1.34, "piedra_oscura", r=0.004, sin="y")                # losa donde van los controles y la jabonera
    P.ancla("regadera", 0, 0, 0, rz=0, h=round(h, 3), f=round(ancho, 3), alto=2.282, yd=round(ancho / 2, 3), zb=0.0955, zd=0.0955, muro=0, lado=1, afuera=1, py=py, pa=pa, bz=2.143, px=0.41, pz=1.15, pm=0.0305)
    conjunto(P, "villa_jabonera", 0.0, 0.03, 1.12, var="A")
    P.mueve_desde(m, (x, y, z), rz)


def jacuzzi_villa(P, x, y, z, r=1.15, alto=0.7, prof=0.68, seg=44, faldon="lambrin", escalon=True, zg=0.0):
    """Jacuzzi redondo de azotea: faldón de listones, brocal de travertino con canto redondo, banca sumergida, chorros y
    luz bajo el agua. Mismas seis anclas de asiento que `jacuzzi`. `zg` = hacia dónde queda el escalón (radianes)."""
    R, zt = r + 0.42, z + alto
    sombra(P, x - R * 0.72, x + R * 0.72, y - R * 0.72, y + R * 0.72, z, m=0.5)
    tubo(P, x, y, z + 0.05, zt - 0.06, R - 0.05, faldon, seg=seg, dentro=False); tubo(P, x, y, z, z + 0.05, R - 0.08, "negro", seg=seg, dentro=False)
    corona(P, x, y, zt, r + 0.02, R - 0.016, "travertino", seg=seg)
    tubo(P, x, y, zt - 0.045, zt - 0.014, R, "travertino", seg=seg, dentro=False)
    def anillo(ra, za, rb, zb):
        co = [((rr * math.cos(2 * PI * i / seg) + x), (rr * math.sin(2 * PI * i / seg) + y), zz) for rr, zz in ((ra, za), (rb, zb)) for i in range(seg)]
        P.malla(co, [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)], "travertino")
    anillo(R, zt - 0.014, R - 0.016, zt); anillo(R - 0.05, zt - 0.045, R, zt - 0.045); anillo(r + 0.02, zt, r, zt - 0.020)
    tubo(P, x, y, zt - 0.40, zt - 0.02, r, "mosaico", seg=seg); corona(P, x, y, zt - 0.40, r - 0.42, r, "mosaico", seg=seg); tubo(P, x, y, zt - prof, zt - 0.40, r - 0.42, "mosaico", seg=seg)
    P.disco(x, y, zt - prof, r - 0.42, "mosaico", seg=seg); P.disco(x, y, zt - 0.075, r - 0.004, "agua_jacuzzi", seg=seg)
    for i in range(8):
        a = i * PI / 4 + 0.2
        P.panel(x + (r - 0.012) * math.cos(a), y + (r - 0.012) * math.sin(a), zt - 0.34, zt - 0.22, 0.14, "luz_alberca", rz=a + PI / 2)
    for i in range(6):
        a = i * PI / 3 + 0.5
        P.ancla("asiento", x + (r - 0.3) * math.cos(a), y + (r - 0.3) * math.sin(a), zt - 0.45, rz=a + PI / 2, tipo="banco")
    if escalon:
        g = P.inicio()
        for i, (d, h_) in enumerate(((0.62, 0.22), (0.31, 0.44))):
            P.caja(-0.45, 0.45, -d - R + 0.09, -d - R + 0.40, 0.0, h_ - 0.03, "teca", sin="zZ"); P.bloque(-0.47, 0.47, -d - R + 0.07, -d - R + 0.41, h_ - 0.03, h_, "deck", r=0.008)
        P.mueve_desde(g, (x, y, z), zg)


def lampara_villa(P, x=0, y=0, z=0, cuelga=1.0, r=0.3, mat="ratan", zona=None, ancla=True):
    """Lámpara colgante fina: canasta tejida abombada (ratán) o campana de metal, redonda de verdad, con su foco.
    Misma convención que `lampara_colgante`: `z` es el techo y la pantalla queda `cuelga` metros abajo."""
    zl = z - cuelga
    if zona in AL_AIRE:
        P.cilindro(x, y, zl + r * 0.95, z, 0.005, "negro", seg=5, tapas=False); campana(P, x, y, zl, r, zona)
        if ancla:
            P.ancla("luz", x, y, zl, zona=zona, tipo="colgante")
        return
    perfil = ((0.0, 0.62), (0.16, 0.86), (0.42, 1.0), (0.68, 0.92), (0.90, 0.62), (1.0, 0.20)) if mat == "ratan" else ((0.0, 1.0), (0.10, 0.98), (0.40, 0.80), (0.66, 0.46), (0.80, 0.20), (1.0, 0.13))
    alto = r * (1.05 if mat == "ratan" else 0.95)
    seg = 20 if r > 0.2 else 14
    P.cilindro(x, y, zl + alto, z, 0.005, "negro", seg=5, tapas=False); P.cilindro(x, y, z - 0.025, z, 0.055, "laton" if mat != "ratan" else "negro", seg=12)
    tubo_perfil(P, x, y, zl, alto, r, perfil, mat, seg)
    P.disco(x, y, zl + alto, r * 0.21, "negro", seg=8)                                     # tapa: ninguna lámpara queda abierta hacia arriba
    P.disco(x, y, zl + alto * (0.28 if mat == "ratan" else 0.46), r * (0.60 if mat == "ratan" else 0.50), "luz_foco", seg=12)
    if ancla:
        P.ancla("luz", x, y, zl, zona=zona or "sala", tipo="colgante")


def tubo_perfil(P, x, y, z, alto, r, perfil, mat, seg=20):
    """Cuerpo de revolución abierto: `perfil` = [(altura 0–1, radio 0–1), …]; caras suaves."""
    co = [(x + r * q * math.cos(2 * PI * i / seg), y + r * q * math.sin(2 * PI * i / seg), z + alto * h) for h, q in perfil for i in range(seg)]
    P.malla(co, [(k * seg + i, k * seg + (i + 1) % seg, (k + 1) * seg + (i + 1) % seg, (k + 1) * seg + i) for k in range(len(perfil) - 1) for i in range(seg)], mat, suave=True)


# ── Villa Horizonte ───────────────────────────────────────────────────────────────────────────────────────
def piano(P, x, y, z, rz=0.0):
    """Piano de cola de 2.15 m en laca negra: tapa abierta con su varilla, teclado de 52 blancas y 36 negras, atril,
    lira con tres pedales y banqueta. El pianista se sienta en −Y viendo hacia +Y."""
    m = P.inicio()
    borde = [(-0.75, -0.30), (0.75, -0.30), (0.75, 0.55), (0.71, 0.86), (0.58, 1.08), (0.36, 1.22), (0.16, 1.38), (0.02, 1.60), (-0.12, 1.76), (-0.32, 1.85), (-0.55, 1.83), (-0.70, 1.72), (-0.75, 1.55)]
    sombra(P, -0.7, 0.7, -0.3, 1.6, m=0.3)
    P.poligono(borde, 0.64, 0.985, "laca_negra")
    dentro = [(-0.71, 0.10), (0.71, 0.10)] + [(px * 0.95, 0.10 + (py - 0.10) * 0.96) for px, py in borde[2:]]
    P.poligono(dentro, 0.985, 0.987, "laton")
    for i in range(13):                                          # cuerdas sobre la tabla dorada
        xx = -0.62 + i * 0.10
        P.caja(xx - 0.002, xx + 0.002, 0.18, max(0.4, 1.66 - max(0, xx + 0.3) * 1.05), 0.990, 0.993, "acero", sin="zxXyY")
    # Tapa abierta 32° sobre el costado largo (graves, −X)
    g = P.inicio()
    P.poligono([(px + 0.76, py) for px, py in borde if py > 0.0] + [(0.0, 0.12), (1.51, 0.12)], 0.0, 0.022, "laca_negra")
    vs = P.cierra(g)
    import mathutils
    P.transforma(vs, mathutils.Matrix.Translation((-0.76, 0.0, 0.992)) @ mathutils.Matrix.Rotation(G(-34), 4, "Y"))
    P.caja(0.40, 0.416, 0.92, 0.936, 0.985, 1.78, "laca_negra", sin="zZ", ry=G(-4), pivote=(0.41, 0.93, 0.985))
    # Teclado, tapa y atril
    P.bloque(-0.75, 0.75, -0.52, -0.28, 0.64, 0.715, "laca_negra", r=0.010); P.piso(-0.62, 0.62, -0.49, -0.34, 0.7165, "ceramica")
    for i in range(1, 52):
        xx = -0.62 + i * 1.24 / 52
        P.piso(xx - 0.0008, xx + 0.0008, -0.49, -0.34, 0.7172, "negro")
    for i in range(51):
        if (i + 5) % 7 in (2, 6):
            continue
        xx = -0.62 + (i + 1) * 1.24 / 52
        P.caja(xx - 0.0055, xx + 0.0055, -0.435, -0.34, 0.717, 0.729, "laca_negra", sin="zY")
    for s in (-1, 1):
        P.bloque(s * 0.62, s * 0.75, -0.52, -0.28, 0.70, 0.80, "laca_negra", r=0.012)
    P.bloque(-0.62, 0.62, -0.335, -0.30, 0.70, 0.90, "laca_negra", r=0.006)
    P.bloque(-0.36, 0.36, -0.02, 0.00, 0.99, 1.24, "laca_negra", r=0.006, rx=G(-14), pivote=(0, 0, 0.99)); P.caja(-0.36, 0.36, -0.06, 0.0, 0.985, 1.00, "laca_negra")
    conjunto(P, "villa_partitura", 0, -0.045, 1.002, rz=PI, var="A")
    for px, py in ((-0.62, 0.0), (0.62, 0.0), (-0.38, 1.50)):
        P.cilindro(px, py, 0.05, 0.64, 0.034, "laca_negra", seg=10, r2=0.055, tapas=False); P.cilindro(px, py, 0.0, 0.05, 0.026, "laton", seg=10)
    P.bloque(-0.13, 0.13, 0.02, 0.06, 0.10, 0.64, "laca_negra", r=0.010, sin="Z")
    for i in range(3):
        P.caja(-0.07 + i * 0.07 - 0.012, -0.07 + i * 0.07 + 0.012, -0.10, 0.03, 0.055, 0.068, "laton", sin="Y")
    # Banqueta
    P.mullido(-0.38, 0.38, -1.10, -0.74, 0.42, 0.50, "cuero_negro", r=0.03, infla=0.01, n=(2, 1, 1)); P.bloque(-0.37, 0.37, -1.09, -0.75, 0.36, 0.42, "laca_negra", r=0.008)
    for sx in (-1, 1):
        for yy in (-1.04, -0.80):
            P.caja(sx * 0.32 - 0.018, sx * 0.32 + 0.018, yy - 0.018, yy + 0.018, 0.0, 0.36, "laca_negra", sin="zZ")
    P.ancla("asiento", 0, -0.90, 0.50, rz=0, tipo="banco")
    P.mueve_desde(m, (x, y, z), rz)


def butaca(P, x, y, z, rz=0.0, tela="terciopelo_azul", cobija=False):
    """Butaca reclinable de cine privado con brazos anchos y descansapiés extendido; mira hacia +Y."""
    m = P.inicio()
    sombra(P, -0.44, 0.44, -0.45, 0.45)
    P.caja(-0.40, 0.40, -0.40, 0.38, 0.0, 0.10, "negro", sin="zZ")
    P.bloque(-0.46, 0.46, -0.46, 0.42, 0.08, 0.30, tela, r=0.02)
    for s in (-1, 1):
        P.bloque(s * 0.30, s * 0.47, -0.42, 0.44, 0.28, 0.60, tela, r=0.045, sin="z")
    P.mullido(-0.295, 0.295, -0.24, 0.47, 0.28, 0.46, tela, r=0.05, infla=0.018, n=(2, 2, 1), sin="z")
    P.mullido(-0.32, 0.32, -0.46, -0.22, 0.36, 1.04, tela, r=0.06, infla=0.025, n=(2, 1, 2), rx=G(14), pivote=(0, -0.30, 0.36))
    P.mullido(-0.23, 0.23, -0.27, -0.16, 0.84, 1.04, tela, r=0.045, infla=0.015, n=(1, 1, 1), rx=G(14), pivote=(0, -0.30, 0.36))
    P.mullido(-0.29, 0.29, 0.44, 0.90, 0.28, 0.42, tela, r=0.045, infla=0.012, n=(1, 1, 1), rx=G(-6), pivote=(0, 0.44, 0.35))
    P.ancla("asiento", 0, 0.05, 0.46, rz=0, tipo="sofa")
    if cobija:
        conjunto(P, "villa_cobija", 0.0, 0.66, 0.44, var="A")
    P.mueve_desde(m, (x, y, z), rz)


def cava_muro(P, x, y, z, rz=0.0, ancho=5.0, alto=2.9, fondo=0.42, hileras=7):
    """Cava a la vista: marco de bronce con puertas de cristal, rejillas de latón y botellas acostadas; las tres hileras a
    la altura de los ojos son botellas de verdad (conjunto `cava_tramo`), las demás son fondos de botella pintados en
    geometría. El muro queda en −Y."""
    m = P.inicio()
    h = ancho / 2
    P.caja(-h, h, 0.0, fondo, 0.0, 0.12, "bronce_oscuro", sin="yz"); P.caja(-h, h, 0.0, fondo, alto - 0.10, alto, "bronce_oscuro", sin="y")
    frente(P, -h, h, 0.012, 0.12, alto - 0.10, "luz_cava")
    n = max(1, round(ancho))
    paso = (alto - 0.24) / hileras
    for i in range(n + 1):
        xx = -h + i * ancho / n
        P.caja(xx - 0.025, xx + 0.025, 0.0, fondo, 0.12, alto - 0.10, "bronce_oscuro", sin="yzZ")
    for k in range(hileras):
        zz = 0.14 + k * paso
        P.caja(-h, h, 0.10, 0.12, zz - 0.012, zz, "laton", sin="xXy"); P.caja(-h, h, 0.30, 0.32, zz - 0.012, zz, "laton", sin="xX")
        P.piso(-h, h, 0.02, 0.05, zz + paso - 0.02, "luz_indirecta", abajo=True)
        real = 2 <= k <= 4
        for i in range(n):
            cx = -h + (i + 0.5) * ancho / n
            if real:
                conjunto(P, "cava_tramo", cx, 0.02, zz, var="AB"[(i + k) % 2])
                continue
            for q in range(8):
                xq = cx + (q - 3.5) * 0.108
                g = P.inicio(); P.cilindro(0, 0, 0.0, 0.24, 0.037, "vidrio_oscuro", seg=6, tapas=True); P.cilindro(0, 0, 0.24, 0.31, 0.015, "laton" if (q + k) % 3 else "bronce", seg=5)
                vs = P.cierra(g)
                import mathutils
                P.transforma(vs, mathutils.Matrix.Translation((xq, 0.05, zz + 0.038)) @ mathutils.Matrix.Rotation(G(-90), 4, "X"))
    frente(P, -h, h, fondo + 0.004, 0.12, alto - 0.10, "vidrio_baranda")
    for i in range(n):
        jaladera(P, -h + (i + (0.90 if i % 2 == 0 else 0.10)) * ancho / n, fondo + 0.004, 1.15, largo=0.6, mat="laton", parada=True)
    P.mueve_desde(m, (x, y, z), rz)


def escritorio_direccion(P, x, y, z, rz=0.0, largo=2.2):
    """Escritorio del anfitrión con cubierta de piel, dos cajoneras y sillón giratorio; quien trabaja queda en −Y."""
    m = P.inicio()
    h = largo / 2
    sombra(P, -h, h, -0.45, 0.45)
    P.bloque(-h, h, -0.48, 0.48, 0.715, 0.76, "nogal", r=0.010); P.piso(-h + 0.10, h - 0.10, -0.38, 0.38, 0.7615, "pano_verde")
    for s in (-1, 1):
        a, b = sorted((s * (h - 0.06), s * (h - 0.56)))
        P.caja(a, b, -0.42, 0.42, 0.06, 0.715, "nogal", sin="zZ"); P.caja(a + 0.03, b - 0.03, -0.38, 0.38, 0.0, 0.06, "laton", sin="zZ")
        g = P.inicio(); frentes(P, -0.25, 0.25, 0.0, 0.07, 0.71, 1, 3, clase="direccion_izq" if s > 0 else "direccion_der", fondo=0.78); P.mueve_desde(g, ((a + b) / 2, -0.421, 0), PI)
    P.caja(-h + 0.56, h - 0.56, 0.30, 0.33, 0.20, 0.715, "lambrin", sin="xXz")
    P.cilindro(0, -0.92, 0.0, 0.05, 0.30, "laton", seg=16, r2=0.06); P.cilindro(0, -0.92, 0.05, 0.38, 0.03, "laton", seg=10, tapas=False)
    P.mullido(-0.29, 0.29, -1.20, -0.62, 0.37, 0.49, "cuero_miel", r=0.05, infla=0.015, n=(2, 2, 1)); P.mullido(-0.30, 0.30, -1.30, -1.14, 0.46, 1.10, "cuero_miel", r=0.055, infla=0.02, n=(2, 1, 2), rx=G(8), pivote=(0, -1.2, 0.46))
    for s in (-1, 1):
        P.bloque(s * 0.29, s * 0.36, -1.18, -0.72, 0.44, 0.68, "cuero_miel", r=0.025, sin="z")
    P.ancla("asiento", 0, -0.90, 0.49, rz=0, tipo="silla")
    conjunto(P, "villa_escritorio", 0, 0, 0.762, var="A")
    P.mueve_desde(m, (x, y, z), rz)


def closet_abierto(P, x, y, z, rz=0.0, tramos=3, vars_="ABC", alto=2.55, fondo=0.58):
    """Vestidor abierto de tramos de un metro: tubo a 1.75, entrepaño a 1.92, cajones bajos y luz en cada tramo.
    El muro queda en −Y."""
    m = P.inicio()
    h = tramos / 2
    P.caja(-h, h, 0.0, fondo, 0.0, 0.07, "negro", sin="yzZ"); P.caja(-h, h, 0.0, fondo, 0.055, 0.08, "nogal", sin="yz"); P.caja(-h, h, 0.0, fondo, alto - 0.04, alto, "nogal", sin="y")
    frente(P, -h, h, 0.012, 0.08, alto - 0.04, "madera_clara"); P.caja(-h, h, 0.0, fondo - 0.02, 1.895, 1.92, "nogal", sin="yxX")
    P.caja(-h, h, 0.27, 0.295, 1.74, 1.762, "laton", sin="xX")
    for i in range(tramos + 1):
        xx = -h + i
        P.caja(xx - 0.014, xx + 0.014, 0.0, fondo, 0.0, alto, "nogal", sin="yzZ")
    for i in range(tramos):
        P.piso(-h + i + 0.05, -h + i + 0.95, fondo - 0.07, fondo - 0.045, 1.8945, "luz_indirecta", abajo=True); P.piso(-h + i + 0.05, -h + i + 0.95, fondo - 0.07, fondo - 0.045, alto - 0.0405, "luz_indirecta", abajo=True)
        conjunto(P, "villa_vestidor", -h + i + 0.5, 0.285, 1.75, var=vars_[i % len(vars_)])
    P.mueve_desde(m, (x, y, z), rz)


def isla_vestidor(P, x, y, z, rz=0.0, largo=1.7, ancho=0.75):
    """Isla del vestidor: cajonera por los dos lados con cubierta de mármol y las joyas a la vista."""
    m = P.inicio()
    h, a = largo / 2, ancho / 2
    sombra(P, -h, h, -a, a)
    P.caja(-h + 0.02, h - 0.02, -a + 0.02, a - 0.02, 0.07, 0.88, "nogal", sin="zZ"); P.caja(-h + 0.06, h - 0.06, -a + 0.06, a - 0.06, 0.0, 0.07, "negro", sin="zZ"); P.bloque(-h, h, -a, a, 0.88, 0.92, "marmol", r=0.008)
    for giro in (0.0, PI):
        g = P.inicio(); frentes(P, -h + 0.02, h - 0.02, a - 0.018, 0.075, 0.875, 3, 4, clase="vestidor_joyas" if giro == 0.0 else "vestidor_ropa", fondo=(ancho - 0.04) / 2 - 0.01); P.mueve_desde(g, (0, 0, 0), giro)
    conjunto(P, "villa_vestidor_isla", 0, 0, 0.92, var="A")
    P.mueve_desde(m, (x, y, z), rz)


def pedestal(P, x, y, z, var="A", lado=0.36, alto=1.05, mat="blanco_laca", C=None):
    """Pedestal de galería con su escultura."""
    sombra(P, x - lado / 2, x + lado / 2, y - lado / 2, y + lado / 2, z)
    P.bloque(x - lado / 2, x + lado / 2, y - lado / 2, y + lado / 2, z, z + alto, mat, r=0.006, sin="z")
    conjunto(P, "villa_pedestal", x, y, z + alto, var=var)
    if C is not None:
        C.caja(x - lado / 2 + 0.02, x + lado / 2 - 0.02, y - lado / 2 + 0.02, y + lado / 2 - 0.02, z, z + alto - 0.03, "teca", sin="z")


def chimenea(P, x, y, z, rz=0.0, ancho=2.2, alto=2.9, fondo=0.42, piedra="laja"):
    """Chimenea lineal: tiro de piedra, boca horizontal con fuego y repisa corrida. El muro queda en −Y."""
    m = P.inicio()
    h = ancho / 2
    P.caja(-h, h, 0.0, fondo, 0.0, 0.42, piedra, sin="yzZ"); P.caja(-h, h, 0.0, fondo, 0.95, alto, piedra, sin="yzZ")
    for s in (-1, 1):
        P.caja(s * h, s * (h - 0.30), 0.0, fondo, 0.42, 0.95, piedra, sin="yzZ")
    P.bloque(-h - 0.12, h + 0.12, 0.0, fondo + 0.14, 0.36, 0.42, "piedra_oscura", r=0.010, sin="y")
    P.caja(-h + 0.30, h - 0.30, 0.02, 0.03, 0.42, 0.95, "negro", sin="yxXzZ"); derecha(P, -h + 0.30, 0.02, fondo, 0.42, 0.95, "negro"); izquierda(P, h - 0.30, 0.02, fondo, 0.42, 0.95, "negro"); P.piso(-h + 0.30, h - 0.30, 0.02, fondo, 0.949, "negro", abajo=True)
    P.piso(-h + 0.36, h - 0.36, 0.10, fondo - 0.10, 0.425, "luz_brasa")
    for i in range(5):
        llama(P, -h + 0.55 + i * (ancho - 1.1) / 4, fondo / 2, 0.42, 0.30 + 0.08 * (i % 2))
    P.mueve_desde(m, (x, y, z), rz)


def sala_azotea(P, x, y, z, rz=0.0, largo=2.6, fuego=False):
    """Sala de terraza vestida: sofá de teca con cojines sueltos y manta, dos sillones, mesa baja servida y tapete de fibra."""
    m = P.inicio()
    sofa(P, 0, -1.25, 0, largo=largo, tela="tela_blanca", base="teca", cojines=(), corrido=True)
    vestir_sofa(P, 0, -1.25, 0, largo)
    sillon(P, -largo / 2 - 0.15, 0.55, 0, rz=-PI / 2 - 0.25, tela="tela_blanca", madera="teca"); sillon(P, largo / 2 + 0.15, 0.55, 0, rz=PI / 2 + 0.25, tela="tela_blanca", madera="teca")
    mesa_centro(P, 0, 0.25, 0, 1.2, 0.7, mat="teca", decor=False); conjunto(P, "villa_azotea_mesa", 0, 0.25, 0.37, var=trio("ABC"))
    tapete(P, -largo / 2 - 0.3, largo / 2 + 0.3, -0.9, 1.3, 0.0, mat="tapete_fibra")
    P.mueve_desde(m, (x, y, z), rz)


def vestir_sofa(P, x, y, z, largo, rz=0.0, fondo=0.95, manta=True, var=None):
    """Cojines con vivo en los dos rincones de un sofá y manta en su brazo derecho (mismo origen y giro que `sofa`)."""
    m = P.inicio()
    h, f = largo / 2, fondo / 2
    conjunto(P, "villa_cojines_izq", -h + 0.20, -f + 0.42, 0.44, var=var or trio("ABC")); conjunto(P, "villa_cojines_der", h - 0.20, -f + 0.42, 0.44, var=var or trio("ABC"))
    if manta:
        conjunto(P, "villa_manta", h - 0.10, 0.10, 0.60, var=var or trio("ABC"))
    P.mueve_desde(m, (x, y, z), rz)


def sala_villa(P, x, y, z, rz=0.0, largo=3.2, tela="lino", var="A", zona=None, lampara=True):
    """La `sala_interior` vestida: mismos lugares y asientos, con cojines sueltos, manta y la mesa de centro servida."""
    m = P.inicio()
    sofa(P, 0, -1.55, 0, largo=largo, tela=tela, cojines=()); vestir_sofa(P, 0, -1.55, 0, largo, var=var)
    sillon(P, -0.75, 1.55, 0, rz=PI - 0.18); sillon(P, 0.75, 1.55, 0, rz=PI + 0.18)
    mesa_centro(P, 0, 0.05, 0, 1.6, 0.9, decor=False); conjunto(P, "villa_sala_mesa", 0, 0.05, 0.37, var=var)
    tapete(P, -largo / 2 - 0.4, largo / 2 + 0.4, -1.3, 1.5, 0.012)
    if lampara:
        lampara_pie(P, -largo / 2 - 0.45, -1.6, 0, zona=zona)
    P.mueve_desde(m, (x, y, z), rz)


def mesa_alta(P, x, y, z, rz=0.0, largo=1.9, ancho=0.8, conj="villa_vino_mesa", C=None):
    """Mesa alta de cata (1 m) de una sola losa, con cuatro bancos."""
    m = P.inicio()
    h, a = largo / 2, ancho / 2
    sombra(P, -h, h, -a, a)
    P.bloque(-h, h, -a, a, 0.95, 1.0, "nogal", r=0.012)
    for s in (-1, 1):
        P.bloque(s * (h - 0.28), s * (h - 0.36), -a + 0.12, a - 0.12, 0.0, 0.95, "laton" if s else "nogal", r=0.006, sin="zZ")
    P.caja(-h + 0.3, h - 0.3, -0.02, 0.02, 0.22, 0.26, "laton", sin="xX")
    for sx in (-0.42, 0.42):
        for s, g in ((-1, 0.0), (1, PI)):
            banco_barra(P, sx, s * (a + 0.16), 0, alto=0.70, rz=g, tela="cuero_miel")
    conjunto(P, conj, 0, 0, 1.0)
    P.mueve_desde(m, (x, y, z), rz)


def luz_cuadro(P, x, y, z, rz=0.0, ancho=0.6):
    """Lámpara de cuadro: brazo y tubo de latón sobre la obra. El muro queda en −Y; `z` = arriba del marco."""
    m = P.inicio()
    P.caja(-0.02, 0.02, 0.0, 0.012, 0.03, 0.09, "laton", sin="y"); P.caja(-0.006, 0.006, 0.0, 0.17, 0.10, 0.112, "laton", sin="y")
    P.caja(-ancho / 2, ancho / 2, 0.155, 0.185, 0.085, 0.112, "laton", sin="z"); P.piso(-ancho / 2 + 0.01, ancho / 2 - 0.01, 0.158, 0.182, 0.086, "luz_foco", abajo=True)
    P.mueve_desde(m, (x, y, z), rz)


def escalera_movil(P, x, y, z, rz=0.0):
    """Riel de latón a lo alto del librero y su escalera de nogal recargada (el librero queda en −Y)."""
    m = P.inicio()
    P.caja(-1.4, 4.6, -0.03, -0.012, 2.02, 2.04, "laton", sin="")
    conjunto(P, "villa_escalera", 0, 0, 0, var="A")
    P.mueve_desde(m, (x, y, z), rz)
