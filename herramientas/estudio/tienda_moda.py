# RLR · Isla La Encantada — Ricardo López Reyero
# «Casa Marea», la tienda de ropa de cuatro pisos que está junto al Muelle de Bienvenida, sobre el mar. Aquí va el edificio con sus muebles, luces y
# espejos; la ropa NO: percheros, repisas, mesas y pedestales van vacíos y dicen dónde cabe cada cosa con sus anclas.
#   Cómo se rehace: python3 herramientas/estudio/fabrica.py tienda_moda  ·  luego su luz: python3 herramientas/estudio/luz.py tienda_moda
#   Dónde está:     data/mundo.json (pieza «tienda_moda»). Su frente (+Y) ve al deck; el puente llega hasta la orilla del deck (radio 12, centro en y = 35).
# Pisos: 0 ropa interior (z 3.25) · 1 casual, la entrada (7.25) · 2 trajes de baño (11.25) · 3 fiesta (15.25). Al centro, una escalera de caracol amplia con el elevador en el ojo.
# Anclas propias (todas con `piso`; `sexo` = 'f' | 'm'):
#   ropa      tipo barra (x, y, z del tubo · largo · caras · cabe) | repisa, mesa, cajon (centro de la superficie · largo · fondo · alto libre) | maniqui (centro del pedestal)
#   probador · caja · vendedor · elevador · entrada (ancho)
# Partes: __base y __base_lisa (obra: se ven siempre) · __det (plaza, letrero, escalera, candil) · __fino0…3 (muebles de cada piso: sólo se dibuja aquel en que uno está)
#   · __fino (elevador) · __choque (lo que se pisa y lo que detiene; no se dibuja)
import math

import kit as K
from base import Pieza
from llegada import mapa
from yates import hoja, tubo

_RLR = "Ricardo López Reyero"
PI, G = math.pi, math.radians
NOMBRE = "CASA MAREA"
Z = (3.25, 7.25, 11.25, 15.25)                       # el piso de cada nivel
LOSA, TECHO, AZOTEA = 0.40, 19.55, 20.05              # grueso de las losas · plafón del último piso · nivel de la azotea
W, F = 10.0, 7.5                                      # medio ancho y medio fondo por dentro
M = 0.30                                              # grueso de los muros de afuera
CY = -4.0                                             # centro de la escalera (x = 0)
RE, RI, RH = 3.20, 1.28, 3.34                          # escalera: radio de afuera, radio del cubo del elevador y radio del hueco en las losas
NE, DESDE, VUELTA = 24, 135.0, 270.0                  # peraltes por nivel; arranca a 135° (del lado −X) y sube 270°, hasta 45°: el cuarto que falta es el descanso
PUENTE, DECK, DECK_Y = 1.5, 12.0, 35.0                # medio ancho del puente · radio del deck y dónde queda su centro
PX, PY = 9.6, 14.9                                    # la plaza: medio ancho y hasta dónde llega


def _p(a, r, cx=0.0, cy=CY):
    """Ángulo en grados (0 = +X, 90 = +Y) y radio desde el centro de la escalera → x, y."""
    return cx + r * math.cos(G(a)), cy + r * math.sin(G(a))


def _arco(a0, a1, r, paso=11.25, cx=0.0, cy=CY):
    n = max(1, round(abs(a1 - a0) / paso)); return [_p(a0 + (a1 - a0) * i / n, r, cx, cy) for i in range(n + 1)]


def _faja(P, pts, z0, z1, mat, fuera=True, suave=True):
    """Pared que sigue una línea en planta (antihoraria = se ve desde afuera). z0 y z1 pueden ser listas, una altura por punto."""
    n = len(pts); a = z0 if isinstance(z0, (list, tuple)) else [z0] * n; b = z1 if isinstance(z1, (list, tuple)) else [z1] * n
    co = [(x, y, a[i]) for i, (x, y) in enumerate(pts)] + [(x, y, b[i]) for i, (x, y) in enumerate(pts)]
    hoja(P, co, [((i, i + 1, n + i + 1, n + i) if fuera else (i, n + i, n + i + 1, i + 1)) for i in range(n - 1)], mat, suave)


def _anillo(P, r0, r1, a0, a1, z, mat, abajo=False, paso=11.25, cx=0.0, cy=CY):
    """Pedazo de anillo acostado, del ángulo a0 al a1."""
    p, q = _arco(a0, a1, r0, paso, cx, cy), _arco(a0, a1, r1, paso, cx, cy); n = len(p)
    hoja(P, [(*v, z) for v in p] + [(*v, z) for v in q], [((i, i + 1, n + i + 1, n + i) if abajo else (i, n + i, n + i + 1, i + 1)) for i in range(n - 1)], mat, False)


def _aro(P, x, y, z, r, mat, a=0.02, h=0.02, seg=32, medio=False):
    """Aro de sección cuadrada, acostado: a = ancho, h = alto. `medio` = sólo por fuera y por arriba (el que va pegado a algo)."""
    c = [[(x + q * math.cos(2 * PI * i / seg), y + q * math.sin(2 * PI * i / seg), zz) for i in range(seg)] for q, zz in ((r, z), (r, z + h), (r - a, z + h), (r - a, z))]
    co = [p for f in c for p in f]; hoja(P, co, [(k * seg + i, k * seg + (i + 1) % seg, ((k + 1) % 4) * seg + (i + 1) % seg, ((k + 1) % 4) * seg + i) for k in range(2 if medio else 4) for i in range(seg)], mat, True)


def _losa(P, z, mat, abajo=False, hueco="escalera", x=W, y=F):
    """Piso o plafón de todo el nivel, con el hueco de la escalera (270° de radio RH), de un círculo completo o sólo del elevador."""
    esq = [math.degrees(math.atan2(s * y - CY, c * x)) % 360 for s in (1, -1) for c in (1, -1)]
    an = sorted({round(11.25 * i, 4) for i in range(33)} | {round(a, 4) for a in esq})

    def borde(a):
        c, s = math.cos(G(a)), math.sin(G(a)); t = min(x / abs(c) if abs(c) > 1e-9 else 1e9, ((y - CY) if s > 0 else (y + CY)) / abs(s) if abs(s) > 1e-9 else 1e9); return c * t, CY + s * t
    for a, b in zip(an, an[1:]):
        m = (a + b) / 2; r = RH if hueco == "todo" or (hueco == "escalera" and not 45 < m < 135) else RI
        q = [(*_p(a, r), z), (*borde(a), z), (*borde(b), z), (*_p(b, r), z)]; P.quad(*(q[::-1] if abajo else q), mat)


class Obra:
    """Las piezas del edificio y las herramientas para llenarlas. `s.C` es lo que se toca."""

    def __init__(s):
        n = "tienda_moda"; s.B, s.L, s.D, s.E, s.C = Pieza(n + "__base"), Pieza(n + "__base_lisa"), Pieza(n + "__det"), Pieza(n + "__fino"), Pieza(n + "__choque"); s.F = [Pieza(f"{n}__fino{i}") for i in range(4)]
        s.C.recalcula = False

    def topa(s, x0, x1, y0, y1, z0, z1): s.C.caja(x0, x1, y0, y1, z0, z1, "teca", sin="z")

    def pon(s, i, x, y, rz, f, *a, **k):
        """Pone un mueble (función de este archivo) en el piso i: se arma en su propio marco, con el muro en −Y, y se lleva a su lugar con su choque."""
        P = s.F[i]; g, c = P.inicio(), s.C.inicio(); f(P, s.C, *a, **k); P.mueve_desde(g, (x, y, Z[i]), rz); s.C.mueve_desde(c, (x, y, Z[i]), rz)

    def mueble(s, i, f, x, y, rz=0.0, caja=None, **k):
        """Pone un mueble del kit en el piso i. caja = (medio ancho, atrás, adelante, alto) de lo que detiene, en el marco del mueble."""
        f(s.F[i], x, y, Z[i], rz=rz, **k)
        if caja: c = s.C.inicio(); s.C.caja(-caja[0], caja[0], caja[1], caja[2], 0, caja[3], "teca", sin="z"); s.C.mueve_desde(c, (x, y, Z[i]), rz)

    def pared(s, eje, lado, a0, a1, z0, z1, vanos, afuera, adentro, canto="laton", P=None):
        """Muro de afuera con sus vanos [(a0, a1, z0, z1)]: cara de afuera, forro de adentro, mochetas y choque. eje 'x' = corre a lo largo de X; lado = ±1."""
        P = P or s.B; f = (F if eje == "x" else W) * lado; g = f + M * lado
        A, B = sorted({a0, a1, *(v for q in vanos for v in q[:2] if a0 < v < a1)}), sorted({z0, z1, *(v for q in vanos for v in q[2:4] if z0 < v < z1)})
        cara = {("x", 1): K.frente, ("x", -1): K.atras}.get((eje, lado)) or (lambda P, a, b, x, *r: (K.derecha if lado > 0 else K.izquierda)(P, x, a, b, *r))
        dentro = {("x", 1): K.atras, ("x", -1): K.frente}.get((eje, lado)) or (lambda P, a, b, x, *r: (K.izquierda if lado > 0 else K.derecha)(P, x, a, b, *r))
        for c, d in zip(B, B[1:]):
            fila = [[a, b] for a, b in zip(A, A[1:]) if not any(q[0] < (a + b) / 2 < q[1] and q[2] < (c + d) / 2 < q[3] for q in vanos)]; une = []
            for t in fila:                                                                                     # los tramos vecinos se juntan: menos triángulos
                if une and abs(une[-1][1] - t[0]) < 1e-6: une[-1][1] = t[1]
                else: une.append(t)
            for a, b in une:
                cara(P, a, b, g, c, d, afuera); t = (W if eje == "x" else F) + M - 0.04; dentro(P, max(a, -t), min(b, t), g - 0.02 * lado, c, d, "travertino")                # la segunda, dentro del muro, detiene el sol: con una sola cara a 30 cm se cuela una raya de luz junto al zoclo
                t -= M - 0.04; dentro(s.L, max(a, -t), min(b, t), f, c, d, adentro) if adentro else None      # el forro llega a la esquina de adentro: si sale a la fachada, de noche se ve su canto
                l, h = sorted((f, g)); s.C.caja(*((a, b, l, h) if eje == "x" else (l, h, a, b)), c, d, "teca", sin="zZ")
        for a, b, c, d, *_ in vanos:                                                                           # mochetas
            l, h = sorted((f, g))
            if eje == "x": P.piso(a, b, l, h, c, canto); P.piso(a, b, l, h, d, canto, abajo=True); K.derecha(P, a, l, h, c, d, canto); K.izquierda(P, b, l, h, c, d, canto)
            else: P.piso(l, h, a, b, c, canto); P.piso(l, h, a, b, d, canto, abajo=True); K.frente(P, l, h, a, c, d, canto); K.atras(P, l, h, b, c, d, canto)

    def ventana(s, eje, lado, a0, a1, z0, z1, nx=1, zs=(), mat="bronce_oscuro", toca=True):
        """Cristal con sus montantes, a la mitad del muro; `zs` = alturas de los travesaños."""
        m = ((F if eje == "x" else W) + M * 0.55) * lado; q = (lambda a, b, d: (a, b, m - d, m + d)) if eje == "x" else (lambda a, b, d: (m - d, m + d, a, b)); va = "xX" if eje == "x" else "yY"
        s.L.caja(*q(a0, a1, 0.012), z0, z1, "vidrio", sin="zZ" + va)
        for i in range(nx + 1): a = a0 + (a1 - a0) * i / nx; s.D.caja(*q(max(a0, a - 0.03), min(a1, a + 0.03), 0.045), z0, z1, mat, sin="zZ")
        for z in (z0, *zs, z1): s.D.caja(*q(a0, a1, 0.045), max(z0, z - 0.03), min(z1, z + 0.03), mat, sin=va)
        if toca: s.C.caja(*q(a0, a1, 0.05), z0, z1, "teca", sin="zZ")

    def baranda(s, pts, z, P=None, poste=1.6, alto=1.05, pasamanos="teca", zeta=None, toca=True):
        """Baranda de cristal con pasamanos; `zeta` = altura de cada punto cuando sube (escalera)."""
        P = P or s.D; zz = zeta or [z] * len(pts); tubo(P, [(x, y, h + alto) for (x, y), h in zip(pts, zz)], 0.026, pasamanos, 5); d = poste
        n = len(pts); hoja(P, [(x, y, h + 0.06) for (x, y), h in zip(pts, zz)] + [(x, y, h + alto - 0.04) for (x, y), h in zip(pts, zz)], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], "vidrio_baranda", True)
        for i, (p, h) in enumerate(zip(pts, zz)):
            if i: d += math.dist(p, pts[i - 1])
            if d >= poste - 1e-6 or i == n - 1: P.cilindro(*p, h, h + alto, 0.016, "laton", seg=6, tapas=False); d = 0
        if toca: _faja(s.C, pts, [h - 0.05 for h in zz], [h + 1.15 for h in zz], "teca", suave=False)


# ── Muebles de la tienda: en su marco el muro queda en −Y, el cliente llega por +Y y z = 0 es el piso ──────────────────────────────────────────
def _hueco(P, h, fondo, alto, mat="nogal", espalda="madera_clara", zoclo="laton", remate=True):
    """El cuerpo de un mueble de muro: dos costados, techo con luz escondida, espalda y zoclo."""
    for c in (-1, 1): P.caja(c * h, c * (h + 0.04), 0.0, fondo, 0.0, alto, mat, sin="yzZ")
    P.caja(-h - 0.04, h + 0.04, 0.0, fondo, alto, alto + 0.05, mat, sin="y"); K.frente(P, -h, h, 0.02, 0.10, alto, espalda); P.caja(-h, h, 0.0, fondo - 0.03, 0.0, 0.10, mat, sin="yzxX"); K.frente(P, -h, h, fondo - 0.028, 0.0, 0.05, zoclo)
    P.piso(-h + 0.03, h - 0.03, fondo - 0.09, fondo - 0.05, alto - 0.002, "luz_indirecta", abajo=True)
    for c in (-1, 1): K.frente(P, min(c * h, c * (h + 0.04)), max(c * h, c * (h + 0.04)), fondo + 0.001, 0.10, alto, zoclo) if remate else None


def perchero_muro(P, C, largo, piso, sexo, cabe="largo", doble=False, alto=2.62, mat="nogal", espalda="madera_clara", arriba=True):
    """Perchero de muro: un tubo a 1.75 con su repisa iluminada arriba, o dos tubos (2.05 y 1.30) sobre una cajonera baja."""
    h, f = largo / 2, 0.58; _hueco(P, h, f, alto, mat, espalda); tubos = (2.05, 1.30) if doble else (1.75,)
    for z in tubos:
        K._tubo(P, -h, h, 0.30, z, 0.016, "laton", seg=8, tapas=False); P.ancla("ropa", 0, 0.30, z, rz=0, tipo="barra", largo=round(largo - 0.10, 2), caras=1, cabe="corto" if doble else cabe, piso=piso, sexo=sexo)
        for c in (-1, 1): P.cilindro(c * (h - 0.012), 0.30, z - 0.03, z + 0.03, 0.026, "laton", seg=8)
    if doble:
        P.caja(-h, h, 0.02, f - 0.05, 0.10, 0.42, mat, sin="xXyzZ"); P.bloque(-h, h, 0.02, f - 0.04, 0.42, 0.45, "marmol", r=0.006, sin="xXyz"); frentes(P, -h + 0.01, h - 0.01, f - 0.049, 0.11, 0.41, max(2, round(largo / 0.85)), 1, mat=mat)
    elif arriba:
        P.caja(-h, h, 0.02, f - 0.04, 1.99, 2.02, mat, sin="xXy"); K.frente(P, -h, h, f - 0.039, 1.99, 2.02, "laton"); P.piso(-h + 0.03, h - 0.03, f - 0.12, f - 0.08, 1.988, "luz_indirecta", abajo=True)
        P.ancla("ropa", 0, 0.28, 2.02, rz=0, tipo="repisa", largo=round(largo - 0.08, 2), fondo=0.46, alto=0.52, piso=piso, sexo=sexo, alta=1)
    C.caja(-h - 0.04, h + 0.04, 0, f, 0, alto, "teca", sin="z")


def repisas(P, C, largo, piso, sexo, zs=(0.58, 1.04, 1.50), alto=2.62, mat="nogal", espalda="lambrin", fondo=0.44, tapa=None, cajon=True):
    """Repisero de muro con luz bajo cada repisa y cajones abajo."""
    h = largo / 2; _hueco(P, h, fondo, alto, mat, espalda); zs = list(zs); n = max(2, round(largo / 0.8))
    if cajon: P.caja(-h, h, 0.02, fondo - 0.05, 0.10, zs[0] - 0.03, mat, sin="xXyzZ"); frentes(P, -h + 0.01, h - 0.01, fondo - 0.049, 0.11, zs[0] - 0.035, n, 1 if zs[0] < 0.62 else 2, mat=mat)
    for k, z in enumerate(zs + [alto - 0.56]):
        ult = k == len(zs); sube = (zs + [alto - 0.56, alto])[k + 1] - z - 0.04
        if k == 0 and cajon: P.bloque(-h, h, 0.02, fondo - 0.03, z - 0.03, z, tapa or "marmol", r=0.006, sin="xXyz")
        else: P.caja(-h, h, 0.02, fondo - 0.03, z - 0.028, z, mat, sin="xXy"); K.frente(P, -h, h, fondo - 0.029, z - 0.028, z, "laton"); P.piso(-h + 0.03, h - 0.03, fondo - 0.10, fondo - 0.06, z - 0.030, "luz_indirecta", abajo=True)
        P.ancla("ropa", 0, 0.21, z, rz=0, tipo="repisa", largo=round(largo - 0.06, 2), fondo=round(fondo - 0.08, 2), alto=round(sube, 2), piso=piso, sexo=sexo, **({"alta": 1} if ult else {}))
    C.caja(-h - 0.04, h + 0.04, 0, fondo, 0, alto, "teca", sin="z")


def perchero_isla(P, C, largo, piso, sexo, cabe="largo", z=1.75, base="marmol"):
    """Perchero suelto de latón sobre una losa de piedra: se ve por los dos lados."""
    h = largo / 2; K.sombra(P, -h, h, -0.26, 0.26); P.bloque(-h - 0.06, h + 0.06, -0.27, 0.27, 0.0, 0.07, base, r=0.012, sin="z"); _q = 0.014
    for c in (-1, 1):
        for y in (-0.17, 0.17): P.caja(c * h - _q, c * h + _q, y - _q, y + _q, 0.07, z + 0.16, "laton", sin="zZ")
        for zz in (z + 0.13, 0.30): P.caja(c * h - _q, c * h + _q, -0.17 + _q, 0.17 - _q, zz, zz + 0.03, "laton", sin="yY")
        P.caja(c * h - 0.01, c * h + 0.01, -_q, _q, z, z + 0.13, "laton", sin="zZ")
    K._tubo(P, -h, h, 0.0, z, 0.016, "laton", seg=8); [P.bloque(-h + 0.02, h - 0.02, -0.15, 0.15, 0.30, 0.33, "nogal", r=0.006), P.ancla("ropa", 0, 0, 0.33, rz=0, tipo="repisa", largo=round(largo - 0.10, 2), fondo=0.28, alto=0.34, piso=piso, sexo=sexo)] if cabe == "corto" else None
    P.ancla("ropa", 0, 0, z, rz=0, tipo="barra", largo=round(largo - 0.10, 2), caras=2, cabe=cabe, piso=piso, sexo=sexo); C.caja(-h - 0.05, h + 0.05, -0.27, 0.27, 0, z + 0.1, "teca", sin="z")


def perchero_gala(P, C, largo, piso, sexo, seccion, z=1.80, base="marmol_verde"):
    """Isla de gala: dos barras de latón espalda con espalda, cada una viendo a su pasillo, sobre una losa de piedra y con un hilo de luz arriba."""
    h, o = largo / 2, 0.31; K.sombra(P, -h, h, -0.56, 0.56); P.bloque(-h - 0.06, h + 0.06, -0.58, 0.58, 0.0, 0.07, base, r=0.014, sin="z"); q = 0.014; t = z + 0.30
    for c in (-1, 1):
        for y in (-o, o): P.caja(c * h - q, c * h + q, y - q, y + q, 0.07, t, "laton", sin="zZ")
        for zz in (0.24, t - 0.03): P.caja(c * h - q, c * h + q, -o + q, o - q, zz, zz + 0.03, "laton", sin="yY")
    P.bloque(-h - 0.02, h + 0.02, -o - 0.03, o + 0.03, t, t + 0.035, "nogal", r=0.008); P.piso(-h + 0.04, h - 0.04, -0.03, 0.03, t - 0.002, "luz_indirecta", abajo=True)
    for y, rz in ((o, 0), (-o, PI)): K._tubo(P, -h, h, y, z, 0.016, "laton", seg=8); P.ancla("ropa", 0, y, z, rz=rz, tipo="barra", largo=round(largo - 0.08, 2), caras=1, cabe="largo", piso=piso, sexo=sexo, seccion=seccion)
    C.caja(-h - 0.05, h + 0.05, -0.55, 0.55, 0, t, "teca", sin="z")


def rotulo(P, texto, alto, cuelga, mat="laca_negra"):
    """Letrero colgado del techo: tablero con filo de latón y las letras por los dos lados."""
    g = P.inicio(); w = letrero(P, texto, alto, gordo=0.13, hondo=0.018) / 2; P.mueve_desde(g, (0, 0.022, 0), 0); g = P.inicio(); letrero(P, texto, alto, gordo=0.13, hondo=0.018); P.mueve_desde(g, (0, -0.022, 0), PI); m, a, b = 0.20, -alto * 0.62, alto * 1.95
    P.bloque(-w - m, w + m, -0.021, 0.021, a, b, mat, r=0.006)
    for zz in (a, b - 0.012): P.caja(-w - m - 0.004, w + m + 0.004, -0.027, 0.027, zz, zz + 0.012, "laton")
    for c in (-1, 1): P.caja(c * w - 0.006, c * w + 0.006, -0.006, 0.006, b, cuelga, "laton", sin="zZ")


def mesa(P, C, largo, ancho, piso, sexo, alto=0.84, piedra="marmol", pata="laton", abajo=True):
    """Mesa de exhibición: cubierta de piedra, patas de latón y entrepaño."""
    h, a = largo / 2, ancho / 2; K.sombra(P, -h, h, -a, a); P.bloque(-h, h, -a, a, alto - 0.05, alto, piedra, r=0.010); P.caja(-h + 0.05, h - 0.05, -a + 0.05, a - 0.05, alto - 0.10, alto - 0.05, "nogal", sin="zZ")
    for cx in (-1, 1):
        for cy in (-1, 1): P.caja(cx * (h - 0.09) - 0.018, cx * (h - 0.09) + 0.018, cy * (a - 0.09) - 0.018, cy * (a - 0.09) + 0.018, 0, alto - 0.10, pata, sin="zZ")
    P.ancla("ropa", 0, 0, alto, rz=0, tipo="mesa", largo=round(largo - 0.10, 2), fondo=round(ancho - 0.10, 2), alto=1.2, piso=piso, sexo=sexo)
    if abajo: P.bloque(-h + 0.10, h - 0.10, -a + 0.10, a - 0.10, 0.24, 0.27, "nogal", r=0.006); P.ancla("ropa", 0, 0, 0.27, rz=0, tipo="repisa", largo=round(largo - 0.26, 2), fondo=round(ancho - 0.26, 2), alto=0.44, piso=piso, sexo=sexo)
    C.caja(-h, h, -a, a, 0, 1.05, "teca", sin="z")


def cajonera(P, C, largo, ancho, piso, sexo, mat="nogal", tapa="marmol_verde"):
    """Isla de cajones: por cada lado, dos cajones abiertos forrados de terciopelo; encima, piedra."""
    h, a = largo / 2, ancho / 2; K.sombra(P, -h, h, -a - 0.2, a + 0.2); P.caja(-h + 0.05, h - 0.05, -a + 0.05, a - 0.05, 0, 0.08, "negro", sin="zZ"); P.caja(-h, h, -a, a, 0.08, 0.90, mat, sin="zZyY"); P.bloque(-h - 0.02, h + 0.02, -a - 0.02, a + 0.02, 0.90, 0.94, tapa, r=0.008)
    P.ancla("ropa", 0, 0, 0.94, rz=0, tipo="mesa", largo=round(largo - 0.10, 2), fondo=round(ancho - 0.10, 2), alto=1.2, piso=piso, sexo=sexo)
    for giro in (0.0, PI):
        g = P.inicio(); frentes(P, -h, h, a, 0.08, 0.62, 2, 2, mat=mat); K.frente(P, -h, h, a, 0.62, 0.90, "negro")
        for c in (-1, 1):
            x0, x1 = sorted((c * 0.02, c * (h - 0.02))); y1 = a + 0.36; P.piso(x0 + 0.02, x1 - 0.02, a - 0.05, y1 - 0.02, 0.70, "terciopelo_vino")
            P.bloque(x0, x1, y1 - 0.022, y1, 0.63, 0.87, mat, r=0.004); K.jaladera(P, (x0 + x1) / 2, y1, 0.75, largo=0.18, mat="laton")
            for q in (x0, x1 - 0.018): P.caja(q, q + 0.018, a, y1 - 0.02, 0.63, 0.82, mat, sin="yY")
            P.piso(x0, x1, a, y1 - 0.01, 0.632, mat, abajo=True)
            P.ancla("ropa", (x0 + x1) / 2, a + 0.155, 0.70, rz=0, tipo="cajon", largo=round(x1 - x0 - 0.06, 2), fondo=0.34, alto=0.17, piso=piso, sexo=sexo)
        P.mueve_desde(g, (0, 0, 0), giro)
    C.caja(-h, h, -a - 0.36, a + 0.36, 0, 1.05, "teca", sin="z")


def pedestal(P, C, piso, sexo, r=0.42, alto=0.16, piedra="travertino"):
    """Pedestal redondo para un maniquí, con un hilo de luz al pie."""
    P.cilindro(0, 0, 0.03, alto, r, piedra, seg=24); P.cilindro(0, 0, 0.0, 0.03, r - 0.03, "luz_indirecta", seg=16, tapas=False); _aro(P, 0, 0, alto - 0.035, r + 0.006, "laton", 0.008, 0.02, 24, True); K.sombra(P, -r, r, -r, r, m=0.12)
    P.ancla("ropa", 0, 0, alto, rz=0, tipo="maniqui", piso=piso, sexo=sexo); C.caja(-0.34, 0.34, -0.34, 0.34, 0, 1.9, "teca", sin="z")


def espejo_pared(P, C, ancho=1.25, alto=2.30, marco="laton"):
    K.espejo(P, 0, 0, 0.10, alto, ancho, marco_mat=marco, luz=True); C.caja(-ancho / 2, ancho / 2, 0, 0.06, 0, alto, "teca", sin="z")


def probadores(P, C, piso, n=3, tela="terciopelo_vino", mat="nogal", forro="tela_arena", tope=2.55):
    """Cabinas de 1.60 × 1.80 m contra el muro: cortina pesada recogida, banca, ganchos y espejo adentro."""
    w, f, e = 1.60, 1.80, 0.06; T = n * w + (n + 1) * e; x0 = -T / 2
    for k in range(n + 1): x = x0 + k * (w + e); P.caja(x, x + e, 0, f, 0, tope, mat, sin="yzZ"); C.caja(x, x + e, 0, f, 0, tope, "teca", sin="z")
    P.caja(x0 - 0.03, -x0 + 0.03, f - 0.10, f + 0.03, tope - 0.22, tope + 0.06, mat, sin="z"); P.piso(x0, -x0, f - 0.10, f + 0.03, tope - 0.22, mat, abajo=True); K.frente(P, x0 - 0.03, -x0 + 0.03, f + 0.032, tope - 0.20, tope - 0.18, "laton"); P.piso(x0, -x0, 0, f - 0.10, tope, "plafon", abajo=True); P.piso(x0, -x0, 0, f, tope + 0.05, mat)
    for k in range(n):
        a = x0 + e + k * (w + e); b = a + w; c = (a + b) / 2
        K.frente(P, a, b, 0.012, 0, tope, forro); K.derecha(P, a + 0.004, 0, f - 0.1, 0, tope, forro); K.izquierda(P, b - 0.004, 0, f - 0.1, 0, tope, forro); P.piso(a, b, 0, f, 0.014, "moqueta")
        K.espejo(P, c + 0.22, 0.014, 0.12, 2.15, 0.90, marco_mat="laton", luz=True)
        P.bloque(a, a + 0.38, 0.16, 1.16, 0.40, 0.46, mat, r=0.008, sin="x"); P.mullido(a + 0.01, a + 0.37, 0.18, 1.14, 0.455, 0.52, tela, r=0.025, infla=0.008, n=(1, 1, 1), sin="z"); P.caja(a, a + 0.30, 0.22, 1.10, 0.0, 0.40, mat, sin="xzZ"); C.caja(a, a + 0.38, 0.16, 1.16, 0, 0.9, "teca", sin="z")
        P.ancla("asiento", a + 0.20, 0.66, 0.52, rz=-PI / 2, tipo="banco")
        for y in (0.45, 0.66, 0.87): P.caja(a + 0.004, a + 0.016, y - 0.018, y + 0.018, 1.62, 1.72, "laton", sin="x"); P.caja(a + 0.016, a + 0.075, y - 0.008, y + 0.008, 1.64, 1.656, "laton", sin="x"); P.caja(a + 0.063, a + 0.075, y - 0.008, y + 0.008, 1.656, 1.69, "laton", sin="z")
        K.focos(P, [(c, 0.62), (c, 1.25)], tope, d=0.12)
        K._onda(P, b - 0.46, b - 0.03, f - 0.045, 0.02, tope - 0.22, "x", tela, 5, 0.075, k=4, filas=2); K._tubo(P, a, b, f - 0.045, tope - 0.235, 0.012, "laton", seg=6, tapas=False)
        P.caja(b - 0.44, b - 0.05, f - 0.115, f + 0.022, 1.02, 1.06, "laton", sin=""); C.caja(b - 0.42, b, f - 0.10, f, 0, 2.2, "teca", sin="z")
        P.ancla("probador", c + 0.12, 0.98, 0.0, rz=0, piso=piso)


def mostrador(P, C, largo, piso, caja=False, piedra="marmol", fondo=0.72):
    """Mostrador de mármol y nogal: el cliente llega por +Y."""
    h, a = largo / 2, fondo / 2; K.sombra(P, -h, h, -a, a); P.caja(-h + 0.06, h - 0.06, -a + 0.08, a - 0.08, 0, 0.08, "laton", sin="zZ"); P.caja(-h + 0.02, h - 0.02, -a + 0.02, a - 0.04, 0.08, 0.98, "nogal", sin="zZY")
    K.frente(P, -h + 0.02, h - 0.02, a - 0.04, 0.08, 0.98, "lambrin"); P.bloque(-h, h, -a, a, 0.98, 1.04, piedra, r=0.010); P.bloque(-h, -h + 0.07, -a, a, 0.0, 0.98, piedra, r=0.008, sin="zZ"); P.bloque(h - 0.07, h, -a, a, 0.0, 0.98, piedra, r=0.008, sin="zZ")
    K.frente(P, -h + 0.07, h - 0.07, a - 0.035, 0.95, 0.975, "luz_indirecta"); K.frente(P, -h + 0.07, h - 0.07, a - 0.036, 0.50, 0.515, "laton"); C.caja(-h, h, -a, a, 0, 1.06, "teca", sin="z")
    if caja:
        K.conjunto(P, "resort_boutique_mostrador", h * 0.30, 0.0, 1.04, var="A"); [bolsa(P, x, y, 1.04, k, g) for x, y, k, g in ((-h * 0.45, 0.02, 1.0, 0.2), (-h * 0.62, -0.10, 0.75, -0.3))]; _cajas(P, -h * 0.82, 0.02, 1.04)
    else: K.florero(P, h * 0.62, 0.0, 1.04, h=0.46); _cajas(P, -h * 0.55, 0.0, 1.04)


def bolsa(P, x, y, z, k=1.0, rz=0.0):
    """Bolsa de la tienda: papel marfil, franja de latón y asas."""
    g = P.inicio(); a, b, h = 0.15, 0.06, 0.34; P.caja(-a, a, -b, b, 0, h, "blanco_laca", sin="zZ"); P.piso(-a + 0.004, a - 0.004, -b + 0.004, b - 0.004, h - 0.03, "tela_arena")
    for c in (-1, 1):
        (K.frente if c > 0 else K.atras)(P, -a, a, c * (b + 0.001), 0.13, 0.15, "laton"); [P.quad((q + 0.004, c * b, h - 0.01), (q - 0.004, c * b, h - 0.01), (q - 0.004, c * b, h + 0.10), (q + 0.004, c * b, h + 0.10), "tela_marina") for q in (-0.055, 0.055)]; P.quad((0.059, c * b, h + 0.094), (-0.059, c * b, h + 0.094), (-0.059, c * b, h + 0.102), (0.059, c * b, h + 0.102), "tela_marina")
    P.mueve_desde(g, (x, y, z), rz, k)


def frentes(P, x0, x1, y, z0, z1, n, filas=1, mat="nogal"):
    """Frentes de cajón que ven a +Y: junta de sombra y jaladera de una barra. Son adorno: no se abren."""
    K.frente(P, x0, x1, y, z0, z1, mat); w = (x1 - x0) / n
    for i in range(1, n): K.frente(P, x0 + i * w - 0.003, x0 + i * w + 0.003, y + 0.0008, z0, z1, "negro")
    for k in range(filas):
        zt = z1 - k * (z1 - z0) / filas; K.frente(P, x0, x1, y + 0.0008, zt - 0.003, zt + 0.003, "negro") if k else None
        for i in range(n): c = x0 + (i + 0.5) * w; a = min(0.11, w * 0.22); P.caja(c - a, c + a, y, y + 0.022, zt - 0.062, zt - 0.050, "laton", sin="y")


def tiesto(P, x, y, z, r, alto, planta, h, mat="ceramica"):
    """Maceta torneada de pocas caras; la planta la pone el conjunto «jardin_maceta», a escala de `h`."""
    K.tubo_perfil(P, x, y, z, alto, r, ((0, 0.64), (0.82, 0.95), (1.0, 1.0), (1.0, 0.90), (0.90, 0.88)), mat, seg=14); P.disco(x, y, z + alto * 0.91, r * 0.89, "tierra", seg=12); K.sombra(P, x - r * 0.6, x + r * 0.6, y - r * 0.6, y + r * 0.6, z, m=r * 0.6)
    K.conjunto(P, "jardin_maceta", x, y, z + alto * 0.90, rz=(x * 5.1 + y * 2.3) % (2 * PI), var=planta, esc=round(h / 1.9, 2))


def puf(P, x, y, z, r=0.30, tela="tela_arena"):
    """Puf redondo con canto boleado y aro de latón al pie."""
    K.sombra(P, x - r * 0.7, x + r * 0.7, y - r * 0.7, y + r * 0.7, z, m=0.10); P.cilindro(x, y, z, z + 0.05, r * 0.94, "laton", seg=20, tapas=False); K.tubo_perfil(P, x, y, z + 0.05, 0.37, r, ((0, 0.97), (0.06, 1.0), (0.84, 1.0), (0.96, 0.95), (1.0, 0.84)), tela, seg=20); P.disco(x, y, z + 0.42, r * 0.84, tela, seg=20)
    P.ancla("asiento", x, y, z + 0.42, rz=0, tipo="banco")


def _cajas(P, x, y, z, n=3):
    """Torre de cajas con listón."""
    for i, (a, h, m) in enumerate(((0.16, 0.11, "blanco_laca"), (0.13, 0.09, "tela_turquesa"), (0.10, 0.08, "blanco_laca"))[:n]):
        g = P.inicio(); P.caja(-a, a, -a * 0.75, a * 0.75, 0, h, m, sin="z"); P.caja(-0.012, 0.012, -a * 0.75 - 0.002, a * 0.75 + 0.002, 0, h + 0.002, "laton", sin="z"); P.mueve_desde(g, (x, y, z), G((-7, 9, -3)[i])); z += h


def trastienda(P, C, largo, alto=2.62):
    """Mueble detrás de la caja: casilleros con bolsas y cajas listas, y el nombre de la casa arriba."""
    h, f = largo / 2, 0.42; _hueco(P, h, f, alto, "nogal", "madera_clara"); P.caja(-h, h, 0.02, f - 0.04, 0.10, 0.86, "nogal", sin="xXyz"); frentes(P, -h + 0.01, h - 0.01, f - 0.039, 0.11, 0.84, 4, 3); P.bloque(-h, h, 0.02, f - 0.02, 0.86, 0.89, "marmol", r=0.006, sin="xXyz")
    for z in (1.34, 1.79): P.caja(-h, h, 0.02, f - 0.06, z - 0.025, z, "nogal", sin="xXy"); P.piso(-h + 0.03, h - 0.03, f - 0.13, f - 0.09, z - 0.027, "luz_indirecta", abajo=True)
    for k in range(7):
        x = -h + (k + 0.5) * largo / 7; z = (0.89, 1.34, 1.79)[k % 3]; bolsa(P, x, 0.20, z, 0.95, 0.1 * ((k * 5) % 3 - 1)); _cajas(P, x + 0.02, 0.19, (1.34, 1.79, 0.89)[k % 3], 2 + k % 2)
    C.caja(-h - 0.04, h + 0.04, 0, f, 0, alto, "teca", sin="z")


def letrero(P, texto, alto, gordo=0.13, hondo=0.05, mat="laton", aire=0.34):
    """Letras de latón de trazo parejo, centradas en x = 0, con base en z = 0 y de frente a +Y (quien lee ve +X a su izquierda). Cada trazo es una barra; los curvos, varias."""
    def arco(cx, cz, rx, rz_, a, b, n): return [(cx + rx * math.cos(G(a + (b - a) * i / n)), cz + rz_ * math.sin(G(a + (b - a) * i / n))) for i in range(n + 1)]
    L = {"C": (0.86, [arco(0.47, 0.5, 0.47, 0.5, 48, 312, 12)]), "A": (0.84, [[(0, 0), (0.42, 1), (0.84, 0)], [(0.14, 0.30), (0.70, 0.30)]]),
         "S": (0.60, [arco(0.30, 0.745, 0.28, 0.255, 30, 270, 7) + arco(0.30, 0.245, 0.30, 0.245, 90, -150, 7)[1:]]), "M": (1.0, [[(0, 0), (0.06, 1), (0.50, 0.16), (0.94, 1), (1.0, 0)]]),
         "R": (0.64, [[(0, 0), (0, 1), (0.34, 1)] + arco(0.34, 0.735, 0.27, 0.265, 90, -90, 6)[1:] + [(0, 0.47)], [(0.30, 0.47), (0.64, 0)]]), "E": (0.56, [[(0.56, 1), (0, 1), (0, 0), (0.56, 0)], [(0, 0.52), (0.46, 0.52)]]),
         "L": (0.52, [[(0, 1), (0, 0), (0.52, 0)]]), "N": (0.76, [[(0, 0), (0, 1), (0.76, 0), (0.76, 1)]]), "D": (0.78, [[(0.26, 0), (0, 0), (0, 1), (0.26, 1)] + arco(0.26, 0.5, 0.52, 0.5, 90, -90, 9)[1:]]), "H": (0.72, [[(0, 0), (0, 1)], [(0.72, 0), (0.72, 1)], [(0, 0.52), (0.72, 0.52)]]),
         "O": (1.0, [arco(0.5, 0.5, 0.5, 0.5, 90, 450, 18)]), "Ó": (1.0, [arco(0.5, 0.5, 0.5, 0.5, 90, 450, 18), [(0.44, 1.14), (0.64, 1.34)]])}
    total = sum((0.62 if c == " " else L[c][0]) for c in texto) + aire * (len(texto) - 1); u = -total / 2; g = gordo / 2
    for c in texto:
        if c == " ": u += 0.62 + aire; continue
        ancho, trazos = L[c]
        for j, t in enumerate(trazos):
            f = hondo - 0.006 * j                                                                              # el travesaño, un pelo atrás: dos caras en el mismo plano parpadean
            q = [((u + a) * alto, b * alto) for a, b in t]; n = len(q); iz, de = [], []; w = g * alto
            for i, (a, b) in enumerate(q):                                                                     # orillas del trazo, a inglete en los quiebres
                d0 = (a - q[i - 1][0], b - q[i - 1][1]) if i else None; d1 = (q[i + 1][0] - a, q[i + 1][1] - b) if i < n - 1 else None
                un = lambda d: (d[0] / math.hypot(*d), d[1] / math.hypot(*d)); d0, d1 = un(d0) if d0 else None, un(d1) if d1 else None; d0, d1 = d0 or d1, d1 or d0
                nx, nz = -(d0[1] + d1[1]), d0[0] + d1[0]; l = math.hypot(nx, nz) or 1; nx, nz = nx / l, nz / l; k = w / max(0.45, nx * -d0[1] + nz * d0[0]); iz.append((a + nx * k, b + nz * k)); de.append((a - nx * k, b - nz * k))
            v = lambda p, y: (-p[0], y, p[1])
            cara = lambda p0, p1, p2, p3, m: P.quad(p3, p2, p1, p0, m)                                         # al voltear x para que se lea de frente, las caras también se voltean
            for i in range(n - 1):
                a, b, c2, d = iz[i], iz[i + 1], de[i + 1], de[i]; cara(v(a, f), v(b, f), v(c2, f), v(d, f), mat); cara(v(a, 0), v(b, 0), v(b, f), v(a, f), mat); cara(v(c2, 0), v(d, 0), v(d, f), v(c2, f), mat)
            for a, d, o in ((iz[0], de[0], 1), (iz[-1], de[-1], -1)): r = [v(d, 0), v(a, 0), v(a, f), v(d, f)]; cara(*(r if o > 0 else r[::-1]), mat)
        u += ancho + aire
    return total * alto


def nube(P, x0, x1, y0, y1, z, zona, baja=0.16, mat="plafon", filo="laton", dibujo=None, focos=None, fuerza="indirecta"):
    """Plafón que flota bajo la losa, con la luz escondida en su orilla; `dibujo` = duelas o casetones de madera por abajo."""
    zb = z - baja; P.piso(x0, x1, y0, y1, zb, mat, abajo=True); d = 0.06; e = 0.5
    for a, b, c, h, f in ((x0, x1, y1, None, K.frente), (x0, x1, y0, None, K.atras)): f(P, a, b, c, zb, zb + 0.05, filo); f(P, a + d, b - d, c - (d if f is K.frente else -d), zb + 0.05, z, "luz_indirecta")
    K.derecha(P, x1, y0, y1, zb, zb + 0.05, filo); K.izquierda(P, x0, y0, y1, zb, zb + 0.05, filo); K.derecha(P, x1 - d, y0 + d, y1 - d, zb + 0.05, z, "luz_indirecta"); K.izquierda(P, x0 + d, y0 + d, y1 - d, zb + 0.05, z, "luz_indirecta")
    zz = z - 0.004; A, B, C_, D_ = (x0, y0), (x1, y0), (x1, y1), (x0, y1); A2, B2, C2, D2 = (x0 - e, y0 - e), (x1 + e, y0 - e), (x1 + e, y1 + e), (x0 - e, y1 + e)
    for p, q, r, t in ((A2, B2, B, A), (B2, C2, C_, B), (C2, D2, D_, C_), (D2, A2, A, D_)): P.quad((*t, zz), (*r, zz), (*q, zz), (*p, zz), "luz_degradada", uv=((0, 1), (1, 1), (1, 0), (0, 0)))
    if dibujo == "duelas":
        n = round((x1 - x0) / 0.30)
        for i in range(n): x = x0 + (i + 0.5) * (x1 - x0) / n; P.caja(x - 0.045, x + 0.045, y0 + 0.02, y1 - 0.02, zb - 0.05, zb, "nogal" if mat != "madera_clara" else "teca", sin="Z")
    if dibujo == "casetones":
        nx, ny = max(1, round((x1 - x0) / 1.5)), max(1, round((y1 - y0) / 1.5)); g = 0.05
        for i in range(nx + 1): x = x0 + (x1 - x0) * i / nx; P.caja(max(x0, x - g), min(x1, x + g), y0, y1, zb - 0.07, zb, "nogal", sin="Z")
        for j in range(ny + 1): y = y0 + (y1 - y0) * j / ny; P.caja(x0, x1, max(y0, y - g), min(y1, y + g), zb - 0.069, zb, "nogal", sin="Z")
        for i in range(nx):
            for j in range(ny):
                a, b, c, h = x0 + (x1 - x0) * i / nx + 0.17, x0 + (x1 - x0) * (i + 1) / nx - 0.17, y0 + (y1 - y0) * j / ny + 0.17, y0 + (y1 - y0) * (j + 1) / ny - 0.17
                for p, q, r, t in ((a, b, c, c + 0.02), (a, b, h - 0.02, h), (a, a + 0.02, c, h), (b - 0.02, b, c, h)): P.piso(p, q, r, t, zb - 0.006, "laton", abajo=True)
    zf = zb - (0.052 if dibujo == "duelas" else 0.0); K.focos(P, focos, zf - (0.0 if dibujo != "casetones" else 0.004), d=0.13) if focos else None; P.ancla("luz", (x0 + x1) / 2, (y0 + y1) / 2, zb - 0.9, zona=zona, tipo=fuerza)


def candil(P, x, y, z, zona, r=1.55):
    """Candil grande de latón y cristal: tres aros de donde cuelgan gotas, con la luz adentro. z = el plafón."""
    P.cilindro(x, y, z - 0.05, z, 0.22, "laton", seg=20); P.cilindro(x, y, z - 1.15, z - 0.05, 0.016, "laton", seg=6, tapas=False); zc = z - 1.05
    for k, (rr, dz, n, l) in enumerate(((r, 0.0, 44, 0.42), (r * 0.70, -0.20, 32, 0.50), (r * 0.40, -0.42, 20, 0.58))):
        zz = zc + dz; _aro(P, x, y, zz, rr, "laton", 0.035, 0.05, 36); K.corona(P, x, y, zz + 0.051, rr - 0.03, rr - 0.005, "luz_foco", seg=24)
        co, ca = [], []
        for i in range(n):                                                                                      # cada gota: un ocho de cristal alargado
            a = 2 * PI * i / n; ux, uy = math.cos(a), math.sin(a); cx, cy = x + (rr - 0.017) * ux, y + (rr - 0.017) * uy; w = 0.030; b = len(co); q = l * (0.86 + 0.14 * (i % 2))
            co += [(cx, cy, zz), (cx, cy, zz - q)] + [(cx + w * math.cos(a + PI / 2 * j), cy + w * math.sin(a + PI / 2 * j), zz - q * 0.70) for j in range(4)]; ca += [(b, b + 2 + j, b + 2 + (j + 1) % 4) for j in range(4)] + [(b + 1, b + 2 + (j + 1) % 4, b + 2 + j) for j in range(4)]
        P.malla(co, ca, "cristal", suave=False)
        for j in range(3): a = 2 * PI * j / 3 + k; tubo(P, [(x + rr * math.cos(a), y + rr * math.sin(a), zz + 0.05), (x, y, z - 0.35 - 0.10 * k)], 0.006, "laton", 4)
    P.ancla("luz", x, y, zc - 0.5, zona=zona, tipo="colgante")


# ── El edificio ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def _escalera(s):
    """La escalera de caracol: 24 peraltes por nivel, intradós liso, zanca de latón, baranda de cristal. Se dibuja por escalones y se pisa como rampa."""
    P = s.D; C = s.C; p = 4.0 / NE; da = VUELTA / NE; n = NE
    for i in range(3):
        za = Z[i]
        for k in range(n):
            a, b = DESDE + k * da, DESDE + (k + 1) * da; z = za + (k + 1) * p; m = (a + b) / 2; a_ = a - 0.5
            hoja(P, [(*_p(a_, RI), z), (*_p(a_, RE), z), (*_p(m, RE), z), (*_p(b, RE), z), (*_p(b, RI), z), (*_p(m, RI), z)], [(0, 1, 2, 5), (5, 2, 3, 4)], "marmol", False)
            hoja(P, [(*_p(a_, RI), z - p), (*_p(a_, RE), z - p), (*_p(a_, RE), z), (*_p(a_, RI), z)], [(0, 1, 2, 3)], "marmol", False)
            hoja(P, [(*_p(a_ - 0.15, RI + 0.10), z - 0.040), (*_p(a_ - 0.15, RE - 0.10), z - 0.040), (*_p(a_ - 0.15, RE - 0.10), z - 0.026), (*_p(a_ - 0.15, RI + 0.10), z - 0.026)], [(0, 1, 2, 3)], "luz_cortesia", False)
        A = [DESDE + k * da for k in range(n + 1)]; zr = [za + 4.0 * k / n for k in range(n + 1)]; ab, ar = [max(za, z - 0.26) for z in zr], [z + p + 0.03 for z in zr]; ar[-1] = za + 4.0; ab[-1] = za + 4.0 - 0.26
        ex, ix = [_p(a, RE) for a in A], [_p(a, RI) for a in A]; nn = n + 1
        hoja(P, [(*v, h) for v, h in zip(ix, ab)] + [(*v, h) for v, h in zip(ex, ab)], [(k, k + 1, nn + k + 1, nn + k) for k in range(n)], "blanco_laca", True)
        ez = [_p(a, RE + 0.025) for a in A]; _faja(P, ez, ab, ar, "laton"); _faja(P, ex, ab, ar, "laton", fuera=False); hoja(P, [(*v, h) for v, h in zip(ex, ar)] + [(*v, h) for v, h in zip(ez, ar)], [(k, nn + k, nn + k + 1, k + 1) for k in range(n)], "laton", True)
        zb = [z + 0.10 for z in zr]; zb[-1] = zr[-1] + 0.02; s.baranda([_p(a, RE - 0.02) for a in A], 0, P, poste=1.5, alto=0.98, pasamanos="nogal", zeta=zb, toca=False)
        tubo(P, [(*_p(a, RI + 0.07), z + 0.98) for a, z in zip(A, zb)], 0.022, "nogal", 5)
        hoja(C, [(*v, h) for v, h in zip(ix, zr)] + [(*_p(a, RH), h) for a, h in zip(A, zr)], [(k, nn + k, nn + k + 1, k + 1) for k in range(n)], "teca", False)
        _faja(C, [_p(a, RE - 0.02) for a in A], [h - 0.1 for h in zr], [h + 1.15 for h in zr], "teca", suave=False)
    # el hueco en cada losa: canto, filo de luz y baranda
    for i in (1, 2, 3):
        z = Z[i]; A = _arco(135, 405, RH); _faja(s.L, A, z - LOSA, z, "blanco_laca", fuera=False); _faja(P, [_p(135 + 11.25 * k, RH - 0.004) for k in range(25)], z - 0.06, z + 0.012, "laton", fuera=False)
        for a, o in ((45, 1), (135, -1)): q = [(*_p(a, RI), z - LOSA), (*_p(a, RH), z - LOSA), (*_p(a, RH), z), (*_p(a, RI), z)]; s.L.quad(*(q[::-1] if o > 0 else q), "blanco_laca")
        s.baranda(_arco(135, 405, RH + 0.05), z, P, poste=1.9, pasamanos="nogal")
    _anillo(s.L, RH, RH + 0.28, 0, 360, TECHO - 0.10, "laton", abajo=True); z = Z[3]; r = [_p(135, RI + 0.05), _p(135, RH + 0.05)]; s.baranda(r, z, P, poste=1.0, pasamanos="nogal")
    _faja(C, _arco(135, 405, RH), Z[0], Z[0] + 1.15, "teca", suave=False); _faja(C, [_p(45, RI), _p(45, RH)], Z[0], Z[0] + 2.3, "teca", suave=False)
    # bajo la escalera, en el piso de abajo: un jardín de piedra detrás de un cristal
    P = s.F[0]; z = Z[0]; a0, a1 = 262, 405; _anillo(P, RI, RH, a0, a1, z + 0.30, "tierra"); _faja(P, _arco(a0, a1, RH), z, z + 0.36, "marmol_verde"); _anillo(P, RH - 0.10, RH, a0, a1, z + 0.36, "marmol_verde"); _faja(P, _arco(a0, a1, RH - 0.10), z + 0.28, z + 0.36, "marmol_verde", fuera=False)
    q = [(*_p(45, RI), z), (*_p(45, RH), z), (*_p(45, RH), z + 0.36), (*_p(45, RI), z + 0.36)]; P.quad(*q[::-1], "marmol_verde")
    P.quad((*_p(45, RI), z + 0.36), (*_p(45, RH), z + 0.36), (*_p(45, RH), z + 1.95), (*_p(45, RI), z + 1.95), "vidrio_baranda"); tubo(P, [(*_p(45, RI), z + 1.95), (*_p(45, RH), z + 1.95)], 0.014, "laton", 6)
    for a, rr, h, m in ((392, 2.3, 0.62, "hoja"), (372, 2.75, 0.50, "hoja_clara"), (352, 2.2, 0.55, "hoja"), (332, 2.7, 0.42, "flor_blanca"), (310, 2.3, 0.36, "hoja"), (286, 2.6, 0.26, "hoja_clara")): K.mata(P, *_p(a, rr), z + 0.24, h, m)
    _faja(P, _arco(135, a0, RH - 0.01), z, [max(z + 0.05, min(z + 1.9, z + 4.0 * (a - 135) / 270 - 0.26)) for a in [135 + (a0 - 135) * k / round((a0 - 135) / 11.25) for k in range(round((a0 - 135) / 11.25) + 1)]], "marmol_verde")


def _elevador(s):
    """Cubo de cristal y latón en el ojo de la escalera; en cada piso, la cabina con su puerta abierta."""
    E, C = s.E, s.C; r = RI - 0.06; puerta = 25.0; z0, z1 = Z[0], Z[3] + 3.05
    _faja(E, _arco(90 + puerta, 450 - puerta, r, 15.5), z0, z1, "vidrio_interior", fuera=True)
    for k in range(9): a = 90 + puerta + (360 - 2 * puerta) * k / 8; g = E.inicio(); E.caja(r - 0.025, r + 0.03, -0.02, 0.02, z0, z1, "laton", sin="zZ"); E.mueve_desde(g, (0, CY, 0), G(a))
    _faja(C, _arco(90 + puerta, 450 - puerta, RI, 15.5), z0, z1, "teca", suave=False)
    E.cilindro(0, CY, z1, z1 + 0.14, r + 0.06, "laton", seg=32); E.cilindro(0, CY, z1 + 0.14, z1 + 0.34, r * 0.55, "laton", seg=24, r2=0.10)
    for i, z in enumerate(Z):
        P = s.F[i]; P.cilindro(0, CY, z - 0.12, z + 0.006, r - 0.03, "marmol_verde", seg=32); _aro(P, 0, CY, z - 0.01, r + 0.03, "laton", 0.10, 0.018, 32, True); K.corona(P, 0, CY, z + 0.009, 0.60, 0.62, "laton", seg=24)
        s.C.cilindro(0, CY, z - 0.12, z, RI + 0.02, "teca", seg=16)
        zc = z + 2.42; P.cilindro(0, CY, zc, zc + 0.10, r - 0.03, "laton", seg=32); g = P.inicio(); K.corona(P, 0, 0, 0, 0.0, 0.50, "luz_foco", seg=20); P.mueve_desde(g, (0, CY, zc - 0.004), 0, rx=PI)
        _faja(E, _arco(90 - puerta, 90 + puerta, r, 12.5), z + 2.42, (Z[i + 1] - 0.0) if i < 3 else z1, "vidrio_interior"); _faja(P, _arco(90 - puerta, 90 + puerta, r + 0.02, 12.5), z + 2.34, z + 2.44, "laton"); _faja(P, _arco(90 - puerta, 90 + puerta, r - 0.03, 12.5), z + 2.34, z + 2.44, "laton", fuera=False)
        tubo(P, [(*_p(a, r - 0.10), z + 0.95) for a in range(150, 391, 24)], 0.018, "laton", 5)
        for a in (152, 210, 270, 330, 388): x, y = _p(a, r - 0.10); P.cilindro(x, y, z + 0.0, z + 0.95, 0.010, "laton", seg=5, tapas=False)
        for o in (-1, 1):                                                                                       # las dos hojas de la puerta, corridas a los lados
            A = [_p(90 + o * (puerta + 3 + 9 * k), r - 0.05) for k in range(4)]; A = A if o > 0 else A[::-1]; _faja(P, A, z + 0.02, z + 2.34, "vidrio_interior"); x, y = _p(90 + o * (puerta + 2), r - 0.05); P.cilindro(x, y, z + 0.01, z + 2.34, 0.016, "laton", seg=6, tapas=False)
        g = P.inicio(); P.bloque(-0.09, 0.09, 0, 0.025, 1.02, 1.42, "laton", r=0.006, sin="y")
        for k in range(4): P.caja(-0.02, 0.02, 0.025, 0.032, 1.08 + 0.08 * k, 1.12 + 0.08 * k, "luz_cortesia" if k == i else "negro", sin="y")
        P.mueve_desde(g, (*_p(153.75, r - 0.045), z), G(243.75)); g = P.inicio(); P.bloque(-0.05, 0.05, 0, 0.02, 1.02, 1.22, "laton", r=0.005, sin="y"); P.caja(-0.018, 0.018, 0.02, 0.028, 1.10, 1.136, "luz_cortesia", sin="y"); P.mueve_desde(g, (*_p(90 - puerta, r + 0.03), z), G(-puerta))
        P.ancla("elevador", 0, CY, z, rz=0, piso=i)


def _obra(s):
    """Basamento, muros, losas, ventanas, cornisa y azotea."""
    B, L, D, C = s.B, s.L, s.D, s.C; X, Y = W + M, F + M
    # ── Basamento y pilotes ──
    B.caja(-X - 0.35, X + 0.35, -Y - 0.35, Y, 2.35, 2.95, "piedra_oscura")
    for x in (-8.6, -3.0, 3.0, 8.6):
        for y in (-6.2, 0.0, 6.2): B.cilindro(x, y, -8, 2.36, 0.42, "piedra_oscura", seg=14, tapas=False)
    for l in (-1, 1): s.pared("y", l, -F - M, F + M, 2.95, 7.05, [(a, b, 6.06, 6.52) for a, b in ((-6.4, -2.2), (-1.4, 2.8), (3.6, 6.8))], "piedra_muro", "piedra_muro", "bronce_oscuro")
    s.pared("x", -1, -W - M, W + M, 2.95, 7.05, [(-9.0, -4.4, 6.06, 6.52), (-3.2, 3.2, 5.35, 6.52), (4.4, 9.0, 6.06, 6.52)], "piedra_muro", "piedra_muro", "bronce_oscuro"); s.pared("x", 1, -W - M, W + M, 2.95, 7.25, [], "piedra_muro", "piedra_muro", "bronce_oscuro")
    for l in (-1, 1):
        for a, b in ((-6.4, -2.2), (-1.4, 2.8), (3.6, 6.8)): s.ventana("y", l, a, b, 6.06, 6.52, 2)
    for a, b, c, d, n in ((-9.0, -4.4, 6.06, 6.52, 2), (-3.2, 3.2, 5.35, 6.52, 3), (4.4, 9.0, 6.06, 6.52, 2)): s.ventana("x", -1, a, b, c, d, n)
    # ── Cuerpo: travertino, con fajas de bronce en cada losa ──
    frente_ = [(-1.7, 1.7, 7.25, 10.62), (-8.7, -2.4, 7.45, 10.62), (2.4, 8.7, 7.45, 10.62), (-8.7, 8.7, 11.25, 14.62), (-8.7, 8.7, 15.42, 19.20)]
    s.pared("x", 1, -W - M, W + M, 7.25, TECHO, frente_, "travertino", "interior"); s.pared("x", -1, -W - M, W + M, 7.05, TECHO, [(-3.45, 3.45, 7.50, 19.10)], "travertino", "interior")
    lado = [(4.7, 6.9, 11.65, 14.45), (4.7, 6.9, 15.65, 19.0)]
    for l in (-1, 1): s.pared("y", l, -F - M, F + M, 7.05, TECHO, lado, "travertino", "interior")
    for l in (-1, 1): s.ventana("y", l, 4.7, 6.9, 11.65, 14.45, 2); s.ventana("y", l, 4.7, 6.9, 15.65, 19.0, 2)
    for o in (-1, 1): s.ventana("x", 1, min(o * 2.4, o * 8.7), max(o * 2.4, o * 8.7), 7.45, 10.62, 3, (), "laton")
    s.ventana("x", 1, -8.7, -1.25, 11.25, 14.62, 4); s.ventana("x", 1, 1.25, 8.7, 11.25, 14.62, 4); s.ventana("x", 1, -1.25, 1.25, 13.75, 14.62, 1, toca=False); s.ventana("x", 1, -8.7, 8.7, 15.42, 19.20, 8, (16.6,)); s.ventana("x", -1, -3.45, 3.45, 7.50, 19.10, 4, (11.25, 15.25, 9.2, 13.2, 17.2))
    for z in (7.05, 11.05, 15.05):                                                                             # fajas que marcan cada losa por fuera
        for l in (-1, 1): K.derecha(D, X + 0.012, -Y, Y, z, z + 0.05, "laton") if l > 0 else K.izquierda(D, -X - 0.012, -Y, Y, z, z + 0.05, "laton")
        K.atras(D, -X, X, -Y - 0.012, z, z + 0.05, "laton"); z > 8 and [K.frente(D, a, b, Y + 0.012, z, z + 0.05, "laton") for a, b in ((-X, -8.72), (8.72, X))]
    for l in (-1, 1):                                                                                          # tableros de duela en los costados y atrás, con su marco (al girarse a cada lado, lo de adelante queda al revés)
        for z0, z1 in ((7.55, 10.75), (11.55, 14.75), (15.55, 19.15)):
            a, b = (-6.4, 3.7) if l < 0 else (-3.7, 6.4); g = B.inicio(); K.frente(B, a, b, 0.016, z0, z1, "lambrin"); D_ = D.inicio()
            for p, q, r, t in ((a, b, z0 - 0.05, z0), (a, b, z1, z1 + 0.05), (a - 0.05, a, z0 - 0.05, z1 + 0.05), (b, b + 0.05, z0 - 0.05, z1 + 0.05)): D.caja(p, q, 0, 0.05, r, t, "bronce", sin="y")
            B.mueve_desde(g, (l * X, 0, 0), -l * PI / 2); D.mueve_desde(D_, (l * X, 0, 0), -l * PI / 2)
            K.atras(B, min(l * 4.3, l * 9.5), max(l * 4.3, l * 9.5), -Y - 0.016, z0, z1, "lambrin")
    # aletas de latón delante del cristal del piso de fiesta: de lejos es un velo dorado; de cerca, deja ver el candil
    for i in range(35):
        x = -8.5 + i * 0.5; D.caja(x - 0.014, x + 0.014, Y - 0.02, Y + 0.20, 15.42, 19.20, "laton", sin="yzZ") if abs(x) > 2.3 or i % 2 == 0 else None
    for z in (15.40, 19.18): D.caja(-8.75, 8.75, Y - 0.02, Y + 0.23, z, z + 0.05, "laton", sin="y")
    # ── Losas: piso y plafón de cada nivel ──
    L.piso(-W, W, -F, F, Z[0] - 0.02, "madera_oscura"); pisos = ("travertino", "marmol_piso", "madera_clara", "duela")
    for i in range(4):
        _losa(L, Z[i], pisos[i], hueco="escalera" if i else "foso"); _losa(L, (Z[i + 1] - LOSA) if i < 3 else TECHO, "plafon", abajo=True, hueco="escalera" if i < 3 else "todo")
        _losa(C, Z[i], "teca", hueco="escalera" if i else "foso")
    for z, h in ((Z[1], "escalera"), (Z[2], "escalera"), (Z[3], "escalera"), (AZOTEA, "todo")): _losa(B, z - 0.03, "travertino", abajo=True, hueco=h, x=W + M - 0.04, y=F + M - 0.04)                         # dentro de cada losa, nadie la ve: detiene el sol (ver `pared`)
    # ── Cornisa y azotea ──
    for a, b, c, d in ((-X - 0.75, X + 0.75, Y, Y + 1.0), (-X - 0.75, X + 0.75, -Y - 0.75, -Y), (-X - 0.75, -X, -Y, Y), (X, X + 0.75, -Y, Y)): B.caja(a, b, c, d, TECHO + 0.10, AZOTEA + 0.22, "travertino"); D.piso(a + 0.06, b - 0.06, c + 0.04, d - 0.06, TECHO + 0.095, "teca", abajo=True)
    for p, q in (((-X - 0.78, X + 0.78, Y + 1.0, Y + 1.03), 0), ((-X - 0.78, X + 0.78, -Y - 0.78, -Y - 0.75), 0), ((-X - 0.78, -X - 0.75, -Y - 0.75, Y + 1.0), 0), ((X + 0.75, X + 0.78, -Y - 0.75, Y + 1.0), 0)): D.caja(*p, TECHO + 0.30, TECHO + 0.36, "laton")
    D.piso(-8.6, 8.6, Y + 0.30, Y + 0.34, TECHO + 0.093, "luz_cortesia", abajo=True)
    for a, b, c, d in ((-X, X, RH + CY, Y), (-X, X, -Y, CY - RH), (-X, -RH, CY - RH, CY + RH), (RH, X, CY - RH, CY + RH)): B.caja(a, b, c, d, TECHO + 0.02, AZOTEA, "travertino"); C.caja(a, b, c, d, TECHO, AZOTEA, "teca", sin="")
    # tragaluz sobre la escalera: brocal de piedra y cúpula de cristal con costillas de latón
    _faja(L, [_p(a, RH) for a in range(0, 361, 15)], TECHO, AZOTEA + 0.55, "blanco_laca", fuera=False); _faja(B, [_p(a, RH + 0.22) for a in range(0, 361, 15)], AZOTEA, AZOTEA + 0.55, "travertino"); _anillo(B, RH - 0.02, RH + 0.26, 0, 360, AZOTEA + 0.55, "laton", paso=15)
    for a in range(45, 360, 90):                                                                                # las esquinas que deja el círculo en la losa cuadrada
        q = [_p(a - 45 + 7.5 * k, RH) for k in range(13)]; e = _p(a, RH * math.sqrt(2))
        for p1, p2 in zip(q, q[1:]):                                                                            # con `quad`, que respeta para dónde ve cada cara: sueltas, unas salían al revés y se veía el hueco
            m = ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2); L.quad(*((*c, TECHO - 0.001) for c in (e, p1, m, p2)), "plafon"); B.quad(*((*c, AZOTEA) for c in (e, p2, m, p1)), "travertino")
    filas = [[(*_p(15 * i, RH * math.cos(G(t))), AZOTEA + 0.56 + 1.75 * math.sin(G(t))) for i in range(25)] for t in (0, 22, 45, 68, 89)]; K.tira(D, filas, "vidrio")
    for i in range(12): tubo(D, [(*_p(30 * i, RH * math.cos(G(t))), AZOTEA + 0.56 + 1.75 * math.sin(G(t))) for t in (0, 22, 45, 68, 89)], 0.028, "laton", 5)
    _aro(D, 0, CY, AZOTEA + 2.26, 0.30, "laton", 0.30, 0.10, 16); _aro(D, 0, CY, AZOTEA + 0.56 + 1.75 * math.sin(G(45)) - 0.02, RH * math.cos(G(45)) + 0.03, "laton", 0.04, 0.04, 24)
    # pérgola y jardineras que cuelgan (las máquinas, sus patios y el sol: `servicio_tienda_moda`, en azoteas.py)
    for x in (-7.6, -2.55, 2.55, 7.6):
        for y in (1.5, 6.3): B.caja(x - 0.10, x + 0.10, y - 0.10, y + 0.10, AZOTEA, AZOTEA + 2.55, "teca", sin="zZ")
    for y in (1.5, 6.3): B.caja(-8.2, 8.2, y - 0.08, y + 0.08, AZOTEA + 2.55, AZOTEA + 2.80, "teca")
    for i in range(33): x = -8.0 + i * 0.5; D.caja(x - 0.03, x + 0.03, 0.8, 7.0, AZOTEA + 2.80, AZOTEA + 2.93, "teca", sin="z")
    for a, b in ((-9.6, -5.2), (-4.4, 4.4), (5.2, 9.6)): K.jardinera(D, a, b, Y + 0.10, Y + 0.72, AZOTEA + 0.20, alto=0.38, planta="flor_buganvilia" if abs(a) != 4.4 else "hoja", cuelga=1.15 if abs(a) != 4.4 else 0.0, obra="travertino", y_cuelga=Y + 1.05)
    for l in (-1, 1):
        tiesto(D, l * 6.0, 4.2, AZOTEA, 0.45, 0.7, "B", 2.2, "ceramica")


def _fachada(s):
    """Portal, marquesina que es la terraza del piso 2, letrero, plaza, mapa y puente."""
    B, L, D, C = s.B, s.L, s.D, s.C; Y = F + M; z = Z[1]; T = Z[2]
    # ── Portal de latón con sus hojas de cristal corridas ──
    for o in (-1, 1):
        D.bloque(min(o * 1.5, o * 1.72), max(o * 1.5, o * 1.72), F - 0.10, Y + 0.22, z, 10.44, "laton", r=0.015, sin="zZ"); C.caja(min(o * 1.5, o * 2.4), max(o * 1.5, o * 2.4), F - 0.1, Y + 0.2, z, 10.6, "teca", sin="zZ")
        a, b = sorted((o * 1.62, o * 3.05)); D.caja(a, b, F - 0.055, F - 0.035, z + 0.05, 10.3, "vidrio_interior", sin="zZxX")
        for p, q, r, t in ((a, a + 0.05, z + 0.02, 10.32), (b - 0.05, b, z + 0.02, 10.32), (a, b, z + 0.02, z + 0.09), (a, b, 10.26, 10.32)): D.caja(p, q, F - 0.07, F - 0.02, r, t, "laton")
        x = o * 1.72; D.cilindro(x, F - 0.13, z + 0.75, z + 1.75, 0.018, "laton", seg=8); [D.caja(x - 0.008, x + 0.008, F - 0.13, F - 0.06, q, q + 0.02, "laton") for q in (z + 0.85, z + 1.63)]
    D.bloque(-1.72, 1.72, F - 0.10, Y + 0.22, 10.44, 10.64, "laton", r=0.015); D.piso(-1.45, 1.45, F + 0.02, Y + 0.05, 10.438, "luz_indirecta", abajo=True); L.piso(-1.5, 1.5, F - 0.02, Y + 0.02, z + 0.003, "laton")
    for a_, q in ((2.3, z), (1.25, T)): C.caja(-a_, a_, F - 0.05, Y + 0.02, q - 0.3, q, "teca", sin="")                    # los dos umbrales se pisan: la puerta y la de la terraza
    s.F[1].ancla("entrada", 0, F + M / 2, z, rz=0, ancho=3.0, piso=1)
    # ── Marquesina: por arriba, terraza del piso 2 ──
    a, y1 = 6.3, 10.55; B.caja(-a, a, Y - 0.01, y1, 10.72, T - 0.06, "travertino", sin="yZz"); B.piso(-a, a, Y, y1, 10.72, "lambrin", abajo=True); B.caja(-a - 0.12, a + 0.12, y1 - 0.02, y1 + 0.13, 10.56, 11.50, "travertino")
    for o in (-1, 1): B.caja(o * a, o * (a + 0.12), Y, y1 - 0.02, 10.56, 11.50, "travertino", sin="yY"); D.caja(o * (a + 0.10), o * (a + 0.135), Y, y1 + 0.13, 10.56, 10.60, "laton")
    L.piso(-a, a, Y - 0.02, y1 - 0.02, T, "deck"); L.piso(-1.25, 1.25, F - 0.02, Y, T + 0.002, "laton"); D.caja(-a - 0.135, a + 0.135, y1 + 0.13, y1 + 0.145, 10.56, 10.60, "laton"); D.caja(-a - 0.135, a + 0.135, y1 + 0.13, y1 + 0.145, 11.46, 11.50, "laton")
    for k in range(6): K.luminaria(D, "oculta", -5.0 + 2.0 * k, 9.3, 10.70, alto=3.45, dibuja=False, zona="terraza")
    K.focos(D, [(-5.0 + 2.0 * k, 9.3) for k in range(6)], 10.72, d=0.16)
    D.caja(-4.3, 4.3, y1 + 0.13, y1 + 0.165, 10.66, 11.40, "nogal", sin="y"); [D.caja(-4.32, 4.32, y1 + 0.13, y1 + 0.185, a_, a_ + 0.02, "laton", sin="y") for a_ in (10.64, 11.40)]      # tablero oscuro: el latón se lee a cualquier hora
    g = D.inicio(); letrero(D, NOMBRE, 0.50, gordo=0.155); D.mueve_desde(g, (0, y1 + 0.20, 10.78), 0); g = D.inicio(); letrero(D, NOMBRE, 0.50, gordo=0.27, hondo=0.008, mat="luz_cortesia"); D.mueve_desde(g, (0, y1 + 0.168, 10.78), 0)      # y detrás, su halo: de noche se lee a contraluz
    g = D.inicio(); D.caja(-4.2, 4.2, 0, 0.05, 0, 0.018, "luz_cortesia", sin="y"); D.mueve_desde(g, (0, y1 + 0.165, 10.675), 0)
    C.caja(-a - 0.12, a + 0.12, Y, y1 + 0.13, 10.56, T, "teca", sin=""); r = [(-a, Y + 0.02), (-a, y1 + 0.05), (a, y1 + 0.05), (a, Y + 0.02)]; s.baranda(r, T + 0.20, D, poste=2.0, alto=0.90); _faja(C, r, T, T + 1.15, "teca", suave=False)
    for p, q in zip(r, r[1:]):                                                                                  # postes a cada 1.6 m
        n = max(1, round(math.dist(p, q) / 1.6)); [D.cilindro(p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n, T + 0.2, T + 1.10, 0.016, "laton", seg=6, tapas=False) for k in range(1, n)]
    for o in (-1, 1):
        for x in (2.95, 4.25): K.camastro(D, o * x, 9.25, T, cojin="tela_blanca"); C.caja(o * x - 0.34, o * x + 0.34, 8.3, 10.2, T, T + 0.7, "teca", sin="z")
        K.mesa_lateral(D, o * 3.6, 9.9, T, r=0.20, alto=0.42, mat="teca"); K.conjunto(D, "villa_mesita_sol", o * 3.6, 9.9, T + 0.42)
        K.jardinera(D, min(o * 5.15, o * 6.15), max(o * 5.15, o * 6.15), 7.95, 10.35, T, alto=0.50, planta="hoja", obra="travertino"); C.caja(min(o * 5.15, o * 6.2), max(o * 5.15, o * 6.2), 7.9, 10.4, T, T + 1.0, "teca", sin="z"); K.mata(D, o * 5.65, 8.5, T + 0.42, 0.46, "flor_blanca"); K.mata(D, o * 5.65, 9.8, T + 0.42, 0.46, "flor_buganvilia")
    K.luminaria(D, "farolillo", -1.9, 10.2, T, zona="terraza"); K.luminaria(D, "farolillo", 1.9, 10.2, T, zona="terraza")
    # ── La plaza ──
    B.caja(-PX, PX, Y - 0.05, PY, z - 0.55, z - 0.004, "travertino", sin="yZ"); B.caja(-PX + 0.5, PX - 0.5, Y, PY - 0.5, z - 1.05, z - 0.55, "piedra_muro", sin="yZ"); D.caja(-PX - 0.02, PX + 0.02, Y, PY + 0.02, z - 0.60, z - 0.55, "bronce_oscuro")
    L.piso(-PX, PX, Y - 0.02, PY, z, "travertino"); C.caja(-PX, PX, Y - 0.1, PY, z - 0.5, z, "teca", sin="")
    for x in (-8.2, -2.8, 2.8, 8.2): B.cilindro(x, 12.9, -8, z - 1.0, 0.34, "piedra_oscura", seg=12, tapas=False)
    for a_, b_, c_, d_ in ((-1.6, 1.6, 8.3, 14.8), (-4.6, -1.9, 8.3, 12.9), (1.9, 4.4, 8.3, 12.9)):              # tapetes de piedra con filo de latón: guían del puente a la puerta
        L.piso(a_, b_, c_, d_, z + 0.003, "marmol_piso" if a_ == -1.6 else "caliza")
        for p, q, r_, t in ((a_, b_, c_, c_ + 0.03), (a_, b_, d_ - 0.03, d_), (a_, a_ + 0.03, c_, d_), (b_ - 0.03, b_, c_, d_)): D.piso(p, q, r_, t, z + 0.006, "laton")
    s.baranda([(PUENTE, PY - 0.08), (PX - 0.08, PY - 0.08), (PX - 0.08, Y + 0.05)], z, D, poste=99, alto=1.03); s.baranda([(-PX + 0.08, Y + 0.05), (-PX + 0.08, PY - 0.08), (-PUENTE, PY - 0.08)], z, D, poste=99, alto=1.03)
    for o in (-1, 1):
        for k in range(1, 6): D.cilindro(o * (PUENTE + (PX - PUENTE) * k / 6), PY - 0.08, z, z + 1.03, 0.016, "laton", seg=6, tapas=False)
        for k in range(1, 5): D.cilindro(o * (PX - 0.08), Y + (PY - Y) * k / 5, z, z + 1.03, 0.016, "laton", seg=6, tapas=False)
        K.antorcha(D, o * 2.08, Y + 0.55, z); C.caja(o * 2.08 - 0.14, o * 2.08 + 0.14, Y + 0.4, Y + 0.7, z, z + 1.7, "teca", sin="z")
        if o < 0: tiesto(D, o * 9.0, Y + 0.65, z, 0.42, 0.72, "A", 2.3, "ceramica"); C.caja(o * 9.0 - 0.36, o * 9.0 + 0.36, Y + 0.3, Y + 1.0, z, z + 1.2, "teca", sin="z")
        x0, x1 = sorted((o * 2.2, o * 4.6)); K.jardinera(D, x0, x1, 13.95, 14.65, z, alto=0.48, planta="hoja_clara", obra="travertino"); C.caja(x0, x1, 13.95, 14.65, z, z + 1.0, "teca", sin="z"); K.mata(D, (x0 + x1) / 2, 14.3, z + 0.42, 0.46, "flor_blanca")
        K.antorcha(D, o * 1.85, 14.5, z); C.caja(o * 1.85 - 0.12, o * 1.85 + 0.12, 14.38, 14.62, z, z + 1.7, "teca", sin="z")
    for o in (-1, 1):                                                                                          # bancas de piedra y teca, una a cada lado, viendo al paso
        x = o * 3.3; yb = 13.0; D.bloque(x - 0.95, x + 0.95, yb - 0.24, yb + 0.24, z + 0.40, z + 0.46, "teca", r=0.012); [D.bloque(x + q * 0.68 - 0.14, x + q * 0.68 + 0.14, yb - 0.20, yb + 0.20, z, z + 0.40, "marmol", r=0.012, sin="z") for q in (-1, 1)]; K.sombra(D, x - 0.9, x + 0.9, yb - 0.2, yb + 0.2, z)
        C.caja(x - 0.95, x + 0.95, yb - 0.24, yb + 0.24, z, z + 0.7, "teca", sin="z"); [D.ancla("asiento", x + q, yb, z + 0.46, rz=PI, tipo="banco") for q in (-0.45, 0.45)]
    # espejo de agua con su escultura de tres olas de latón
    x0, x1, y0, yf = -9.2, -6.2, 9.7, 13.5; h = 0.42; g = 0.36
    for a_, b_, c_, d_ in ((x0, x1, y0, y0 + g), (x0, x1, yf - g, yf), (x0, x0 + g, y0 + g, yf - g), (x1 - g, x1, y0 + g, yf - g)): B.caja(a_, b_, c_, d_, z, z + h, "travertino", sin="z")
    D.piso(x0 + g, x1 - g, y0 + g, yf - g, z + 0.05, "mosaico"); L.piso(x0 + g, x1 - g, y0 + g, yf - g, z + h - 0.05, "agua_alberca"); C.caja(x0, x1, y0, yf, z, z + 1.0, "teca", sin="z")
    K.derecha(D, x1 + 0.004, y0 + 0.1, yf - 0.1, z + 0.02, z + 0.05, "luz_cortesia"); [D.ancla("asiento", x1 - 0.18, q, z + h, rz=-PI / 2, tipo="banco") for q in (10.6, 11.6, 12.6)]
    for k, (rr, dx) in enumerate(((0.95, 0.0), (0.68, 0.10), (0.42, 0.20))): tubo(D, [(-7.7 + dx, 11.6 + rr * math.cos(G(t)), z + h - 0.10 + rr * 1.15 * math.sin(G(t))) for t in range(0, 181, 15)], 0.035, "laton", 7)
    D.cilindro(-7.55, 11.6, z + 0.05, z + h + 0.02, 0.62, "marmol_verde", seg=24)
    # el mapa gigante, del lado derecho de quien sale: viendo al paso, sin estorbarlo
    mx, my, mr = 8.30, 11.65, G(90); mapa(B, D, mx, my, z, rz=mr, hondo=0.42, r=2.65); c = C.inicio(); C.caja(-2.5, 2.5, -0.62, 0.14, 0, 5.7, "teca", sin="z"); C.cilindro(0, 0.9, 0.0, 0.10, 2.75, "teca", seg=24)
    [C.caja(o * 2.92 - 0.26, o * 2.92 + 0.26, 0.29, 0.81, 0, 1.2, "teca", sin="z") for o in (-1, 1)]; C.mueve_desde(c, (mx, my, z), mr)
    # ── El puente: sigue la curva del deck para juntarse con él sin encimarse ──
    orilla = lambda x: DECK_Y - math.sqrt(DECK ** 2 - x * x); xs = [-PUENTE + PUENTE * 2 * k / 6 for k in range(7)]; fin = [(x, orilla(x)) for x in xs]
    planta = [(x, PY - 0.01, z) for x in xs] + [(x, y, z) for x, y in fin]; ca = [(k, k + 1, 8 + k, 7 + k) for k in range(6)]
    hoja(L, planta, ca, "travertino", False); hoja(C, planta, ca, "teca", False); hoja(B, [(x, y, z - 0.42) for x, y, _ in planta], [q[::-1] for q in ca], "teca", False)
    L.piso(-0.9, 0.9, PY, orilla(0.9) - 0.25, z + 0.004, "deck"); [D.piso(o * 0.9 - 0.012, o * 0.9 + 0.012, PY, orilla(0.9) - 0.25, z + 0.006, "laton") for o in (-1, 1)]
    for o in (-1, 1):
        x = o * PUENTE; (K.derecha if o > 0 else K.izquierda)(B, x, PY, orilla(PUENTE), z - 0.42, z, "travertino"); D.caja(x - 0.02 * (o < 0) - 0.0, x + 0.02 * (o > 0), PY, orilla(PUENTE) - 0.02, z - 0.46, z - 0.40, "bronce_oscuro"); (K.derecha if o > 0 else K.izquierda)(D, x + o * 0.022, PY + 0.1, orilla(PUENTE) - 0.1, z - 0.395, z - 0.375, "luz_cortesia")
        q = [(o * (PUENTE - 0.06), PY - 0.08 + (orilla(PUENTE) - 0.02 - PY + 0.08) * k / 6) for k in range(7)]; s.baranda(q, z, D, poste=1.3, alto=1.03)
        for k in range(3): K.luminaria(D, "bolardo", o * (PUENTE - 0.24), PY + 1.4 + 2.9 * k, z, zona="muelle") if (k + (o > 0)) % 2 == 0 else None
    for y in (17.2, 20.6):
        for o in (-1, 1): B.cilindro(o * 1.05, y, -8, z - 0.40, 0.22, "piedra_oscura", seg=10, tapas=False)
    C.caja(-PUENTE, PUENTE, PY, 22.9, z - 0.4, z - 0.02, "teca", sin="Z")


def _comun(s, i, plafon, dibujo, muro=None):
    """Lo que lleva todo piso: plafones con luz, zoclos, ficha del cuarto y apagadores."""
    P = s.F[i]; z = Z[i]; zt = (Z[i + 1] - LOSA) if i < 3 else TECHO; zona = f"moda{i}"; P.ancla("cuarto", 0, 0, z, zona=zona, an=W, y0=-F, y1=F, alto=round(zt - z, 2)); f = []
    for o in (-1, 1):
        x0, x1 = sorted((o * 2.5, o * 9.1)); q = [(o * x, y) for x in (3.6, 5.8, 8.0) for y in (1.0, 3.4, 5.8)]; nube(P, x0, x1, 0.1, 6.7, zt, zona, mat=plafon, dibujo=dibujo, focos=q, baja=0.16 if i < 3 else 0.30)
        a, b = sorted((o * 4.4, o * 9.4)); nube(P, a, b, -6.9 if i == 0 else -5.2, -1.0, zt, zona, mat=plafon, dibujo=dibujo if i == 0 else None, focos=[(o * 5.7, -2.2), (o * 8.1, -2.2), (o * 5.7, -4.3), (o * 8.1, -4.3)])
        K.apagador(P, *((o * 2.05, F) if i < 2 else (o * W, 7.2)), z, rz=PI if i < 2 else o * PI / 2, zona=zona)
    m = ("nogal", "laton", "blanco_laca", "laton")[i]
    for o in (-1, 1): K.zoclo(P, -F, F, o * W, z, eje="y", cara=-o, mat=m); K.zoclo(P, min(o * 3.5, o * W), max(o * 3.5, o * W), -F, z, cara=1, mat=m)
    for o in (-1, 1): K.zoclo(P, min(o * 8.72, o * W), max(o * 8.72, o * W), F, z, cara=-1, mat=m) if i else K.zoclo(P, 0, o * W, F, z, cara=-1, mat=m)


def _tablero(P, x0, x1, z0, z1, mat, filo="laton"):
    """Tablero de muro con filete: en su marco ve a +Y."""
    K.frente(P, x0, x1, 0.022, z0, z1, mat)
    for a, b, c, d in ((x0, x1, z0, z0 + 0.015), (x0, x1, z1 - 0.015, z1), (x0, x0 + 0.015, z0, z1), (x1 - 0.015, x1, z0, z1)): K.frente(P, a, b, 0.026, c, d, filo)


def cuadro(P, C, var, z0=1.62):
    """Obra enmarcada con su lámpara de latón."""
    K.conjunto(P, "villa_cuadro", 0, 0.0, z0, var=var); K.luz_cuadro(P, 0, 0.0, z0 + 0.62, ancho=0.7)


IZ, DE = -PI / 2, PI / 2                                   # un mueble pegado al muro −X ve a +X (IZ) y uno del muro +X ve a −X (DE)


def _piso0(s):
    """Ropa interior: piedra, nogal y terciopelo; repiseros de piso a techo, cajones abiertos y dos salas para platicar. Aquí nada se prueba: ni espejos ni probadores."""
    i = 0; _comun(s, i, "nogal", "duelas"); P = s.F[i]; z = Z[i]; ms, zs = {1: "f", -1: "m"}, (0.50, 0.90, 1.30, 1.70)
    for o in (1, -1):
        sx, gz = ms[o], DE if o > 0 else IZ
        for y in (5.0, 1.8): s.pon(i, o * W, y, gz, repisas, 2.8, i, sx, zs=zs, espalda="terciopelo_vino", fondo=0.46, alto=2.72)
        s.pon(i, o * W, -3.9, gz, perchero_muro, 2.9, i, sx, cabe="corto", doble=True, espalda="terciopelo_vino", alto=2.72)
        s.pon(i, o * 7.0, -F, 0, repisas, 3.4, i, sx, zs=zs, espalda="terciopelo_vino", fondo=0.46, alto=2.72)
        s.pon(i, o * 5.7, 4.5, 0, cajonera, 2.1, 0.86, i, sx); s.pon(i, o * 5.7, 1.2, 0, mesa, 2.0, 0.95, i, sx, piedra="marmol_verde"); s.pon(i, o * 6.6, -3.9, 0, cajonera, 1.9, 0.86, i, sx)
        K.tapete(P, o * 5.7 - 1.9, o * 5.7 + 1.9, 0.0, 5.9, z)
        for x in (4.15, 8.6): g = P.inicio(); _tablero(P, -0.55, 0.55, 0.5, 2.7, "terciopelo_vino"); P.mueve_desde(g, (o * x, F, z), PI)
        tiesto(P, o * 9.45, 6.95, z, 0.30, 0.55, "D", 1.5, "ceramica"); tiesto(P, o * 4.45, -7.0, z, 0.28, 0.5, "C", 1.4, "ceramica")
        P.ancla("vendedor", o * 3.1, 3.9 if o > 0 else 6.1, z, rz=o * G(40) if o > 0 else PI * 0.95, piso=i)
    # al centro, una sala redonda frente a la escalera
    K.tapete(P, -1.9, 1.9, 0.6, 4.4, z, mat="tapete"); K.sofa(P, 0, 4.15, z, largo=2.2, rz=PI, tela="terciopelo_vino", cojines=("tela_arena", "tela_coral"), corrido=True); s.topa(-1.1, 1.1, 3.7, 4.62, z, z + 0.9); K.mesa_lateral(P, -1.45, 4.25, z, vestir="A"); s.topa(-1.65, -1.25, 4.05, 4.45, z, z + 0.7)
    for o in (-1, 1): puf(P, o * 0.75, 2.55, z, r=0.30, tela="tela_coral" if o > 0 else "tela_arena"); s.topa(o * 0.75 - 0.27, o * 0.75 + 0.27, 2.28, 2.82, z, z + 0.7)
    s.pon(i, -1.0, 6.55, PI, mostrador, 2.2, i, piedra="marmol_verde", fondo=0.60); g = P.inicio(); _tablero(P, -2.6, 2.6, 0.5, 2.9, "nogal"); P.mueve_desde(g, (0, F, z), PI)
    K.conjunto(P, "villa_jarron_piso", 1.75, 6.95, z, rz=PI); K.lampara_mesa(P, -0.3, 6.6, z + 1.04, zona="moda0", alto=0.42)
    for o in (-1, 1): K.lampara_colgante(P, o * 1.15, 2.4, Z[1] - LOSA, cuelga=1.15, r=0.20, mat="laton", zona="moda0", ancla=o > 0)


def _piso1(s):
    """Casual, la entrada: aparadores con maniquíes, mujeres del lado +X y hombres del −X; la caja junto a la salida y los probadores al fondo."""
    i = 1; _comun(s, i, "plafon", None); P = s.F[i]; z = Z[i]
    for o, sx in ((1, "f"), (-1, "m")):
        for x in (3.0, 4.75): s.pon(i, o * x, 6.55, 0, pedestal, i, sx)
        s.pon(i, o * 3.15, 0.05, 0, pedestal, i, sx)
    # mujeres
    s.pon(i, W, 5.7, DE, repisas, 2.8, i, "f"); s.pon(i, W, 2.15, DE, perchero_muro, 3.5, i, "f"); s.pon(i, 6.35, 4.75, 0, mesa, 1.9, 0.95, i, "f"); s.pon(i, 6.35, 2.55, 0, perchero_isla, 2.3, i, "f"); s.pon(i, 6.35, 0.35, 0, perchero_isla, 2.3, i, "f", cabe="corto", z=1.45)
    # probadores y su sala: dos espejos grandes con aire enfrente
    s.pon(i, 7.43, -F, 0, probadores, i, tela="tela_arena", forro="lino"); [s.pon(i, W, y, DE, espejo_pared) for y in (-2.05, -4.15)]; K.sofa(P, 5.15, -3.15, z, largo=1.9, rz=IZ, tela="lino", cojines=("tela_arena", "tela_coral"), corrido=True); s.topa(4.66, 5.64, -4.1, -2.2, z, z + 0.9)
    K.tapete(P, 4.9, 9.2, -4.9, -1.3, z); puf(P, 6.6, -1.75, z, r=0.28, tela="tela_coral"); s.topa(6.35, 6.85, -2.0, -1.5, z, z + 0.7); tiesto(P, 9.55, -0.35, z, 0.28, 0.5, "C", 1.7, "ceramica"); tiesto(P, 4.25, -6.9, z, 0.34, 0.6, "A", 2.0, "ceramica"); s.topa(4.0, 4.5, -7.2, -6.6, z, z + 1.0)
    # caja, junto a la salida
    s.pon(i, -7.55, 5.0, IZ, mostrador, 3.2, i, caja=True); s.pon(i, -W, 5.0, IZ, trastienda, 3.6); P.ancla("caja", -6.55, 5.0, z, rz=PI / 2, piso=i); P.ancla("vendedor", -8.55, 5.0, z, rz=-PI / 2, piso=i); P.ancla("vendedor", 2.1, 4.1, z, rz=G(12), piso=i)
    for o in (-1, 1): K.lampara_colgante(P, -7.55, 5.0 + o * 0.85, Z[2] - LOSA - 0.16, cuelga=1.20, r=0.16, mat="laton", zona="moda1", ancla=o > 0)
    # hombres
    s.pon(i, -W, 1.15, IZ, espejo_pared); s.pon(i, -4.95, 3.35, 0, mesa, 1.9, 0.95, i, "m", piedra="marmol_verde"); s.pon(i, -5.3, 0.85, 0, perchero_isla, 2.3, i, "m", cabe="corto", z=1.45)
    s.pon(i, -W, -3.1, IZ, perchero_muro, 3.5, i, "m", doble=True); s.pon(i, -8.2, -F, 0, repisas, 2.7, i, "m"); s.pon(i, -5.3, -F, 0, perchero_muro, 2.7, i, "m"); s.pon(i, -6.6, -3.7, 0, mesa, 1.9, 0.95, i, "m", piedra="marmol_verde")
    K.tapete(P, -7.9, -5.3, -5.1, -2.3, z); K.sillon(P, -4.45, -1.35, z, rz=G(150), tela="cuero_miel"); s.topa(-4.85, -4.05, -1.75, -0.95, z, z + 0.8)
    s.pon(i, -W, 2.48, IZ, cuadro, "E")
    # al centro: la mesa redonda que recibe, con flores, y las lámparas
    K.tapete(P, -1.45, 1.45, 0.4, 6.2, z); K.mesa_recibidor(P, 0, 3.0, z, r=0.68, C=None, var="A"); s.topa(-0.55, 0.55, 2.45, 3.55, z, z + 1.0)
    for k, (x, c) in enumerate(((-0.42, 1.05), (0.0, 0.75), (0.42, 1.25))): K.lampara_colgante(P, x, 3.0 + 0.25 * (k - 1), Z[2] - LOSA, cuelga=c, r=0.17, mat="laton", zona="moda1", ancla=k == 1)


def _piso2(s):
    """Trajes de baño: madera clara, lino y turquesa; la terraza al frente, sobre la marquesina."""
    i = 2; _comun(s, i, "madera_clara", "duelas"); P = s.F[i]; z = Z[i]; cl = dict(mat="madera_clara", espalda="lino")
    for o, sx in ((1, "f"), (-1, "m")):
        gz = DE if o > 0 else IZ
        for x in (3.1, 5.0): s.pon(i, o * x, 6.35, 0, pedestal, i, sx, piedra="marmol")
        s.pon(i, o * 3.15, 0.05, 0, pedestal, i, sx, piedra="marmol")
        s.pon(i, o * W, 3.25, gz, repisas, 2.3, i, sx, **cl); s.pon(i, o * W, 0.45, gz, perchero_muro, 2.8, i, sx, doble=True, **cl)
        s.pon(i, o * 6.3, 3.85, 0, perchero_isla, 2.3, i, sx, cabe="corto", z=1.45, base="travertino"); s.pon(i, o * 6.3, 1.25, 0, mesa, 1.9, 0.95, i, sx, piedra="travertino")
        tiesto(P, o * 9.4, 6.9, z, 0.34, 0.6, "A" if o > 0 else "B", 2.1, "barro"); K.tapete(P, o * 6.3 - 1.7, o * 6.3 + 1.7, 0.1, 4.9, z, mat="tapete_fibra")
    # mujeres, al fondo: más percheros, mesa y su espejo
    s.pon(i, 8.3, -F, 0, repisas, 2.7, i, "f", **cl); s.pon(i, 5.4, -F, 0, perchero_muro, 2.7, i, "f", doble=True, **cl); s.pon(i, W, -3.6, DE, espejo_pared, marco="teca"); s.pon(i, 5.6, -2.9, PI / 2, mesa, 1.7, 0.9, i, "f", piedra="travertino"); tiesto(P, 9.5, -5.6, z, 0.28, 0.5, "D", 1.4, "barro")
    # probadores del lado de los hombres, con su sala y dos espejos
    s.pon(i, -7.43, -F, 0, probadores, i, tela="tela_turquesa", mat="madera_clara", forro="lino"); [s.pon(i, -W, y, IZ, espejo_pared, marco="teca") for y in (-2.05, -4.15)]; K.sofa(P, -5.15, -3.15, z, largo=1.9, rz=DE, tela="tela_blanca", base="teca", cojines=("tela_turquesa", "tela_arena"), corrido=True); s.topa(-5.64, -4.66, -4.1, -2.2, z, z + 0.9)
    puf(P, -6.6, -1.75, z, r=0.28, tela="tela_turquesa"); s.topa(-6.85, -6.35, -2.0, -1.5, z, z + 0.7); tiesto(P, -4.25, -6.9, z, 0.34, 0.6, "B", 2.0, "barro"); s.topa(-4.5, -4.0, -7.2, -6.6, z, z + 1.0)
    s.pon(i, W, -1.85, DE, cuadro, "B"); s.pon(i, W, -5.5, DE, cuadro, "G")
    # al centro: el mostrador
    s.pon(i, 0, 2.9, PI, mostrador, 2.0, i, piedra="travertino", fondo=0.64); P.ancla("vendedor", 0, 3.75, z, rz=PI, piso=i); P.ancla("vendedor", 1.9, 5.2, z, rz=G(-60), piso=i); K.conjunto(P, "villa_paddle", -9.55, 5.9, z, rz=IZ)
    for x in (-0.55, 0.55): K.lampara_colgante(P, x, 2.9, Z[3] - LOSA, cuelga=1.15, r=0.26, mat="ratan", zona="moda2", ancla=x > 0)


def _piso3(s):
    """Fiesta: techo alto de casetones, el candil, bar de champaña, salas para quien espera y el estrado del espejo triple."""
    i = 3; _comun(s, i, "interior", "casetones"); P = s.F[i]; z = Z[i]
    P.caja(3.36, 4.30, -2.67, -1.73, TECHO - 0.03, TECHO, "laton", sin="Z"); P.caja(3.41, 4.25, -2.62, -1.78, TECHO - 0.036, TECHO, "plafon", sin="Z")      # la escotilla a la azotea, vista desde abajo
    ne = dict(mat="laca_negra", espalda="capitone", alto=2.90)
    for o, sx in ((1, "f"), (-1, "m")):
        for x in (3.05, 4.75): s.pon(i, o * x, 6.45, 0, pedestal, i, sx, piedra="marmol_verde")
        s.pon(i, o * 4.05, 0.35, 0, pedestal, i, sx, piedra="marmol_verde")
    s.pon(i, 8.55, 6.45, G(20), pedestal, i, "f", piedra="marmol_verde"); s.pon(i, -8.55, 6.45, G(-20), pedestal, i, "m", piedra="marmol_verde")
    # mujeres
    s.pon(i, W, 1.20, DE, perchero_muro, 2.5, i, "f", **ne); s.pon(i, W, 3.33, DE, repisas, 1.6, i, "f", mat="laca_negra", espalda="capitone", alto=2.90, tapa="marmol_verde"); s.pon(i, W, -1.36, DE, perchero_muro, 2.5, i, "f", **ne)
    # el Salón de Noche: tres islas de gala sobre su tapete, con su letrero viendo al candil (aquí van los cortes noche_* de data/ropa.json)
    K.tapete(P, 4.62, 7.98, -1.62, 4.98, z, "moqueta")
    for y in (4.15, 1.70, -0.75): s.pon(i, 6.3, y, 0, perchero_gala, 2.9, i, "f", "noche")
    g = P.inicio(); rotulo(P, "SALÓN DE NOCHE", 0.21, TECHO - z - 2.64); P.mueve_desde(g, (4.55, 1.70, z + 2.62), DE)
    s.pon(i, 7.43, -F, 0, probadores, i, tela="terciopelo_vino", mat="nogal", forro="tela_arena", tope=2.75); s.pon(i, W, -4.0, DE, espejo_pared, alto=2.5)
    K.sofa(P, 5.05, -3.55, z, largo=1.9, rz=IZ, tela="terciopelo_vino", cojines=("tela_arena", "tela_coral"), corrido=True); s.topa(4.56, 5.54, -4.5, -2.6, z, z + 0.9); tiesto(P, 4.25, -6.9, z, 0.34, 0.6, "B", 2.1, "ceramica"); s.topa(4.0, 4.5, -7.2, -6.6, z, z + 1.0)
    # hombres
    s.pon(i, -W, 3.42, IZ, repisas, 2.4, i, "m", mat="laca_negra", espalda="capitone", alto=2.90, tapa="marmol_verde"); s.pon(i, -W, 0.55, IZ, perchero_muro, 3.0, i, "m", **ne); s.pon(i, -6.3, 3.75, 0, mesa, 1.9, 0.95, i, "m", piedra="marmol_verde"); s.pon(i, -6.3, 1.45, 0, perchero_isla, 2.3, i, "m", base="marmol_verde")
    # el estrado: tarima redonda frente al espejo triple
    xe, ye = -6.9, -6.05; s.pon(i, xe, -F + 0.10, 0, lambda P, C: (K.espejo(P, 0, 0, 0.16, 2.95, 1.30, marco_mat="laton", luz=True), C.caja(-0.7, 0.7, 0, 0.08, 0, 2.9, "teca", sin="z")))
    for o in (-1, 1): s.pon(i, xe + o * 1.28, -F + 0.42, o * G(32), lambda P, C: (K.espejo(P, 0, 0, 0.16, 2.95, 1.10, marco_mat="laton", luz=True), P.caja(-0.58, 0.58, -0.05, 0.0, 0.0, 3.0, "laca_negra"), C.caja(-0.6, 0.6, -0.05, 0.08, 0, 2.9, "teca", sin="z")))
    P.cilindro(xe, -4.55, z, z + 0.14, 0.95, "marmol_verde", seg=36); P.cilindro(xe, -4.55, z + 0.14, z + 0.155, 0.86, "moqueta", seg=36); _aro(P, xe, -4.55, z + 0.10, 0.96, "laton", 0.012, 0.03, 32, True); s.C.cilindro(xe, -4.55, z, z + 0.15, 0.95, "teca", seg=18)
    s.pon(i, -W, -3.2, IZ, perchero_muro, 3.0, i, "m", **ne); K.sillon(P, -4.45, -2.1, z, rz=G(120), tela="terciopelo_vino"); s.topa(-4.85, -4.05, -2.5, -1.7, z, z + 0.8); K.mesa_lateral(P, -4.4, -1.25, z, vestir="B"); s.topa(-4.6, -4.2, -1.45, -1.05, z, z + 0.7)
    tiesto(P, -4.2, -6.9, z, 0.34, 0.6, "C", 2.1, "ceramica"); s.topa(-4.45, -3.95, -7.2, -6.6, z, z + 1.0)
    K.pedestal(P, -9.45, -6.95, z, var="A", mat="laca_negra"); s.topa(-9.65, -9.25, -7.15, -6.75, z, z + 1.3)
    # el gran salón: candil, tapete, dos sofás frente a frente y el bar de champaña junto al ventanal
    K.tapete(P, -2.3, 2.3, 0.35, 4.35, z); candil(s.D, 0, 2.3, TECHO, "moda3")
    for o in (-1, 1): K.sillon(P, o * 1.55, 1.55, z, rz=o * PI / 2, tela="terciopelo_vino"); K.sillon(P, o * 1.55, 2.85, z, rz=o * PI / 2, tela="terciopelo_vino"); s.topa(o * 1.55 - 0.42, o * 1.55 + 0.42, 1.1, 3.3, z, z + 0.8)
    K.mesa_centro(P, 0, 2.2, z, 0.7, 1.2, mat="marmol_verde", decor=False); K.conjunto(P, "resort_mesa_sala", 0, 2.2, z + 0.372, rz=PI / 2, var="B"); s.topa(-0.35, 0.35, 1.6, 2.8, z, z + 0.7)
    K.barra_villa(P, 0, 5.75, z, rz=PI, largo=2.4, bancos=3, conj="villa_bar", var="A"); s.topa(-1.2, 1.2, 5.45, 6.05, z, z + 1.1); s.topa(-1.1, 1.1, 4.92, 5.38, z, z + 0.8); K.conjunto(P, "bienvenida_champana", -0.85, 5.75, z + 1.065, rz=PI); P.ancla("vendedor", 0, 6.65, z, rz=PI, piso=i); P.ancla("vendedor", 2.2, 5.0, z, rz=G(-110), piso=i)


def tienda_moda():
    """Origen al centro del edificio, al nivel del mar; +Y ve al deck del Muelle de Bienvenida."""
    s = Obra(); _obra(s); _escalera(s); _elevador(s); _fachada(s)
    for f in (_piso0, _piso1, _piso2, _piso3): f(s)
    return [s.B, s.L, s.D, s.E, *s.F, s.C]


MODELOS = {"tienda_moda": tienda_moda}
BISEL = {}
