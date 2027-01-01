# RLR · Isla La Encantada — Ricardo López Reyero
# «Casa Marea», la tienda de ropa de seis pisos que está junto al Muelle de Bienvenida, sobre el mar. Aquí va el edificio con sus muebles, luces y
# espejos; la ropa NO: percheros, repisas, mesas y pedestales van vacíos y dicen dónde cabe cada cosa con sus anclas.
#   Cómo se rehace: python3 herramientas/estudio/fabrica.py tienda_moda  ·  luego su luz: python3 herramientas/estudio/luz.py tienda_moda
#   Dónde está:     data/mundo.json (pieza «tienda_moda»). Su frente (+Y) ve al deck; el puente llega hasta la orilla del deck (radio 12, centro en y = 35).
# Pisos: 0 Salón de los Espejos y zapatos (z −0.75: el mar le llega a la ventana) · 1 ropa interior (3.25) · 2 casual, la entrada (7.25) · 3 trajes de baño (11.25)
#        4 fiesta (15.25) · 5 Salón de Noche (19.25). Al centro, una escalera de caracol amplia con el elevador en el ojo.
# Anclas propias (todas con `piso`; `sexo` = 'f' | 'm'; rz = hacia dónde ve: 0 = +Y, 90 = −X):
#   ropa       tipo barra (x, y, z del tubo · largo · caras · cabe) | repisa, mesa, cajon (centro de la superficie · largo · fondo · alto libre) | maniqui (centro del pedestal) · `seccion` = 'noche' | 'zapatos'
#   seccion    (id, nombre, sexo): a dónde conviene llegar, parado y viendo lo bueno · directorio: la placa del mapa (su cara es el material «directorio») · pasarela (largo): de donde se sale a caminar hacia el espejo
#   probador · caja · vendedor · elevador · entrada (ancho) · espejo (`triple` = la hoja del centro de las de tres · `tocador` = el de sentarse)
# Partes: __base y __base_lisa (obra: se ven siempre) · __det (plaza, letrero, escalera, candiles) · __fino0…5 (muebles de cada piso: sólo se dibuja aquel en que uno está)
#   · __fino (elevador) · __choque (lo que se pisa y lo que detiene; no se dibuja)
import math

import kit as K
from base import Pieza
from llegada import mapa
from yates import hoja, tubo

_RLR = "Ricardo López Reyero"
PI, G = math.pi, math.radians
NOMBRE = "CASA MAREA"
Z = (-0.75, 3.25, 7.25, 11.25, 15.25, 19.25)         # el piso de cada nivel
ULT = len(Z) - 1                                      # el último
LOSA, TECHO, AZOTEA = 0.40, 24.35, 24.85              # grueso de las losas · plafón del último piso · nivel de la azotea
W, F, FA = 14.0, 7.5, 11.5                            # por dentro: medio ancho, hasta dónde llega al frente (+Y) y hasta dónde atrás (−Y)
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


def _losa(P, z, mat, abajo=False, hueco="escalera", x=W, y=F, ya=FA):
    """Piso o plafón de todo el nivel, con el hueco de la escalera (270° de radio RH), de un círculo completo o sólo del elevador."""
    esq = [math.degrees(math.atan2((y if s > 0 else -ya) - CY, c * x)) % 360 for s in (1, -1) for c in (1, -1)]
    an = sorted({round(11.25 * i, 4) for i in range(33)} | {round(a, 4) for a in esq})

    def borde(a):
        c, s = math.cos(G(a)), math.sin(G(a)); t = min(x / abs(c) if abs(c) > 1e-9 else 1e9, ((y - CY) if s > 0 else (ya + CY)) / abs(s) if abs(s) > 1e-9 else 1e9); return c * t, CY + s * t
    for a, b in zip(an, an[1:]):
        m = (a + b) / 2; r = RH if hueco == "todo" or (hueco == "escalera" and not 45 < m < 135) else RI
        q = [(*_p(a, r), z), (*borde(a), z), (*borde(b), z), (*_p(b, r), z)]; P.quad(*(q[::-1] if abajo else q), mat)


class Obra:
    """Las piezas del edificio y las herramientas para llenarlas. `s.C` es lo que se toca."""

    def __init__(s):
        n = "tienda_moda"; s.B, s.L, s.D, s.E, s.C = Pieza(n + "__base"), Pieza(n + "__base_lisa"), Pieza(n + "__det"), Pieza(n + "__fino"), Pieza(n + "__choque"); s.F = [Pieza(f"{n}__fino{i}") for i in range(len(Z))]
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
        P = P or s.B; f = ((F if lado > 0 else FA) if eje == "x" else W) * lado; g = f + M * lado; t0, t1 = (-W, W) if eje == "x" else (-FA, F)
        Xs, Zs = sorted({a0, a1, *(v for q in vanos for v in q[:2] if a0 < v < a1)}), sorted({z0, z1, *(v for q in vanos for v in q[2:4] if z0 < v < z1)})
        cara = {("x", 1): K.frente, ("x", -1): K.atras}.get((eje, lado)) or (lambda P, a, b, x, *r: (K.derecha if lado > 0 else K.izquierda)(P, x, a, b, *r))
        dentro = {("x", 1): K.atras, ("x", -1): K.frente}.get((eje, lado)) or (lambda P, a, b, x, *r: (K.izquierda if lado > 0 else K.derecha)(P, x, a, b, *r))
        for c, d in zip(Zs, Zs[1:]):
            fila = [[a, b] for a, b in zip(Xs, Xs[1:]) if not any(q[0] < (a + b) / 2 < q[1] and q[2] < (c + d) / 2 < q[3] for q in vanos)]; une = []
            for t in fila:                                                                                     # los tramos vecinos se juntan: menos triángulos
                if une and abs(une[-1][1] - t[0]) < 1e-6: une[-1][1] = t[1]
                else: une.append(t)
            for a, b in une:
                cara(P, a, b, g, c, d, afuera); e = M - 0.04; dentro(P, max(a, t0 - e), min(b, t1 + e), g - 0.02 * lado, c, d, "travertino")                # la segunda, dentro del muro, detiene el sol: con una sola cara a 30 cm se cuela una raya de luz junto al zoclo
                dentro(s.L, max(a, t0), min(b, t1), f, c, d, adentro) if adentro else None      # el forro llega a la esquina de adentro: si sale a la fachada, de noche se ve su canto
                l, h = sorted((f, g)); s.C.caja(*((a, b, l, h) if eje == "x" else (l, h, a, b)), c, d, "teca", sin="zZ")
        for a, b, c, d, *_ in vanos:                                                                           # mochetas
            l, h = sorted((f, g))
            if eje == "x": P.piso(a, b, l, h, c, canto); P.piso(a, b, l, h, d, canto, abajo=True); K.derecha(P, a, l, h, c, d, canto); K.izquierda(P, b, l, h, c, d, canto)
            else: P.piso(l, h, a, b, c, canto); P.piso(l, h, a, b, d, canto, abajo=True); K.frente(P, l, h, a, c, d, canto); K.atras(P, l, h, b, c, d, canto)

    def ventana(s, eje, lado, a0, a1, z0, z1, nx=1, zs=(), mat="bronce_oscuro", toca=True):
        """Cristal con sus montantes, a la mitad del muro; `zs` = alturas de los travesaños."""
        m = (((F if lado > 0 else FA) if eje == "x" else W) + M * 0.55) * lado; q = (lambda a, b, d: (a, b, m - d, m + d)) if eje == "x" else (lambda a, b, d: (m - d, m + d, a, b)); va = "xX" if eje == "x" else "yY"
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


def perchero_muro(P, C, largo, piso, sexo, cabe="largo", doble=False, alto=2.62, mat="nogal", espalda="madera_clara", arriba=True, **de):
    """Perchero de muro: un tubo a 1.75 con su repisa iluminada arriba, o dos tubos (2.05 y 1.30) sobre una cajonera baja."""
    h, f = largo / 2, 0.58; _hueco(P, h, f, alto, mat, espalda); tubos = (2.05, 1.30) if doble else (1.75,)
    for z in tubos:
        K._tubo(P, -h, h, 0.30, z, 0.016, "laton", seg=8, tapas=False); P.ancla("ropa", 0, 0.30, z, rz=0, tipo="barra", largo=round(largo - 0.10, 2), caras=1, cabe="corto" if doble else cabe, piso=piso, sexo=sexo, **de)
        for c in (-1, 1): P.cilindro(c * (h - 0.012), 0.30, z - 0.03, z + 0.03, 0.026, "laton", seg=8)
    if doble:
        P.caja(-h, h, 0.02, f - 0.05, 0.10, 0.42, mat, sin="xXyzZ"); P.bloque(-h, h, 0.02, f - 0.04, 0.42, 0.45, "marmol", r=0.006, sin="xXyz"); frentes(P, -h + 0.01, h - 0.01, f - 0.049, 0.11, 0.41, max(2, round(largo / 0.85)), 1, mat=mat)
    elif arriba:
        P.caja(-h, h, 0.02, f - 0.04, 1.99, 2.02, mat, sin="xXy"); K.frente(P, -h, h, f - 0.039, 1.99, 2.02, "laton"); P.piso(-h + 0.03, h - 0.03, f - 0.12, f - 0.08, 1.988, "luz_indirecta", abajo=True)
        P.ancla("ropa", 0, 0.28, 2.02, rz=0, tipo="repisa", largo=round(largo - 0.08, 2), fondo=0.46, alto=0.52, piso=piso, sexo=sexo, alta=1)
    C.caja(-h - 0.04, h + 0.04, 0, f, 0, alto, "teca", sin="z")


def repisas(P, C, largo, piso, sexo, zs=(0.58, 1.04, 1.50), alto=2.62, mat="nogal", espalda="lambrin", fondo=0.44, tapa=None, cajon=True, **de):
    """Repisero de muro con luz bajo cada repisa y cajones abajo."""
    h = largo / 2; _hueco(P, h, fondo, alto, mat, espalda); zs = list(zs); n = max(2, round(largo / 0.8))
    if cajon: P.caja(-h, h, 0.02, fondo - 0.05, 0.10, zs[0] - 0.03, mat, sin="xXyzZ"); frentes(P, -h + 0.01, h - 0.01, fondo - 0.049, 0.11, zs[0] - 0.035, n, 1 if zs[0] < 0.62 else 2, mat=mat)
    for k, z in enumerate(zs + [alto - 0.56]):
        ult = k == len(zs); sube = (zs + [alto - 0.56, alto])[k + 1] - z - 0.04
        if k == 0 and cajon: P.bloque(-h, h, 0.02, fondo - 0.03, z - 0.03, z, tapa or "marmol", r=0.006, sin="xXyz")
        else: P.caja(-h, h, 0.02, fondo - 0.03, z - 0.028, z, mat, sin="xXy"); K.frente(P, -h, h, fondo - 0.029, z - 0.028, z, "laton"); P.piso(-h + 0.03, h - 0.03, fondo - 0.10, fondo - 0.06, z - 0.030, "luz_indirecta", abajo=True)
        P.ancla("ropa", 0, 0.21, z, rz=0, tipo="repisa", largo=round(largo - 0.06, 2), fondo=round(fondo - 0.08, 2), alto=round(sube, 2), piso=piso, sexo=sexo, **({"alta": 1} if ult and not de else {}), **de)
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


def perchero_gala(P, C, largo, piso, sexo, seccion, z=1.80, base="laca_negra"):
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


def mesa(P, C, largo, ancho, piso, sexo, alto=0.84, piedra="marmol", pata="laton", abajo=True, **de):
    """Mesa de exhibición: cubierta de piedra, patas de latón y entrepaño."""
    h, a = largo / 2, ancho / 2; K.sombra(P, -h, h, -a, a); P.bloque(-h, h, -a, a, alto - 0.05, alto, piedra, r=0.010); P.caja(-h + 0.05, h - 0.05, -a + 0.05, a - 0.05, alto - 0.10, alto - 0.05, "nogal", sin="zZ")
    for cx in (-1, 1):
        for cy in (-1, 1): P.caja(cx * (h - 0.09) - 0.018, cx * (h - 0.09) + 0.018, cy * (a - 0.09) - 0.018, cy * (a - 0.09) + 0.018, 0, alto - 0.10, pata, sin="zZ")
    P.ancla("ropa", 0, 0, alto, rz=0, tipo="mesa", largo=round(largo - 0.10, 2), fondo=round(ancho - 0.10, 2), alto=1.2, piso=piso, sexo=sexo, **de)
    if abajo: P.bloque(-h + 0.10, h - 0.10, -a + 0.10, a - 0.10, 0.24, 0.27, "nogal", r=0.006); P.ancla("ropa", 0, 0, 0.27, rz=0, tipo="repisa", largo=round(largo - 0.26, 2), fondo=round(ancho - 0.26, 2), alto=0.44, piso=piso, sexo=sexo, **de)
    C.caja(-h, h, -a, a, 0, 1.05, "teca", sin="z")


def cajonera(P, C, largo, ancho, piso, sexo, mat="nogal", tapa="marmol"):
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
    P.cilindro(0, 0, 0.03, alto, r, piedra, seg=20); P.cilindro(0, 0, 0.0, 0.03, r - 0.03, "luz_indirecta", seg=12, tapas=False); _aro(P, 0, 0, alto - 0.035, r + 0.010, "laton", 0.008, 0.02, 20, True); K.sombra(P, -r, r, -r, r, m=0.12)
    P.ancla("ropa", 0, 0, alto, rz=0, tipo="maniqui", piso=piso, sexo=sexo); C.caja(-0.34, 0.34, -0.34, 0.34, 0, 1.9, "teca", sin="z")


def espejo_pared(P, C, ancho=1.25, alto=2.30, marco="laton"):
    K.espejo(P, 0, 0, 0.10, alto, ancho, marco_mat=marco, luz=True); C.caja(-ancho / 2, ancho / 2, 0, 0.06, 0, alto, "teca", sin="z")


def probadores(P, C, piso, n=3, tela="terciopelo_vino", mat="nogal", forro="tela_arena", tope=2.55, ancho=1.60, hondo=1.80):
    """Cabinas de `ancho` × `hondo` contra el muro: cortina pesada recogida, banca, ganchos y espejo adentro."""
    w, f, e = ancho, hondo, 0.06; T = n * w + (n + 1) * e; x0 = -T / 2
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
        K._onda(P, b - 0.46, b - 0.03, f - 0.045, 0.02, tope - 0.22, "x", tela, 5, 0.075, k=3, filas=1); K._tubo(P, a, b, f - 0.045, tope - 0.235, 0.012, "laton", seg=5, tapas=False)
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
    K.sombra(P, x - r * 0.7, x + r * 0.7, y - r * 0.7, y + r * 0.7, z, m=0.10); P.cilindro(x, y, z, z + 0.05, r * 0.94, "laton", seg=14, tapas=False); K.tubo_perfil(P, x, y, z + 0.05, 0.37, r, ((0, 0.97), (0.06, 1.0), (0.84, 1.0), (0.96, 0.95), (1.0, 0.84)), tela, seg=14); P.disco(x, y, z + 0.42, r * 0.84, tela, seg=14)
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


def letrero(P, texto, alto, gordo=0.13, hondo=0.05, mat="laton", aire=0.34, plano=False):
    """Letras de latón de trazo parejo, centradas en x = 0, con base en z = 0 y de frente a +Y (quien lee ve +X a su izquierda). Cada trazo es una barra; los curvos, varias."""
    def arco(cx, cz, rx, rz_, a, b, n): return [(cx + rx * math.cos(G(a + (b - a) * i / n)), cz + rz_ * math.sin(G(a + (b - a) * i / n))) for i in range(n + 1)]
    L = {"C": (0.86, [arco(0.47, 0.5, 0.47, 0.5, 48, 312, 12)]), "A": (0.84, [[(0, 0), (0.42, 1), (0.84, 0)], [(0.14, 0.30), (0.70, 0.30)]]),
         "S": (0.60, [arco(0.30, 0.745, 0.28, 0.255, 30, 270, 7) + arco(0.30, 0.245, 0.30, 0.245, 90, -150, 7)[1:]]), "M": (1.0, [[(0, 0), (0.06, 1), (0.50, 0.16), (0.94, 1), (1.0, 0)]]),
         "R": (0.64, [[(0, 0), (0, 1), (0.34, 1)] + arco(0.34, 0.735, 0.27, 0.265, 90, -90, 6)[1:] + [(0, 0.47)], [(0.30, 0.47), (0.64, 0)]]), "E": (0.56, [[(0.56, 1), (0, 1), (0, 0), (0.56, 0)], [(0, 0.52), (0.46, 0.52)]]),
         "L": (0.52, [[(0, 1), (0, 0), (0.52, 0)]]), "N": (0.76, [[(0, 0), (0, 1), (0.76, 0), (0.76, 1)]]), "D": (0.78, [[(0.26, 0), (0, 0), (0, 1), (0.26, 1)] + arco(0.26, 0.5, 0.52, 0.5, 90, -90, 9)[1:]]), "H": (0.72, [[(0, 0), (0, 1)], [(0.72, 0), (0.72, 1)], [(0, 0.52), (0.72, 0.52)]]),
         "P": (0.62, [[(0, 0), (0, 1), (0.34, 1)] + arco(0.34, 0.735, 0.27, 0.265, 90, -90, 6)[1:] + [(0, 0.47)]]), "B": (0.64, [[(0, 0.5), (0, 1), (0.30, 1)] + arco(0.30, 0.755, 0.25, 0.245, 90, -90, 6)[1:] + [(0, 0.51)], [(0, 0.5), (0, 0), (0.33, 0)] + arco(0.33, 0.25, 0.29, 0.25, -90, 90, 6)[1:]]),
         "J": (0.48, [[(0.48, 1), (0.48, 0.24)] + arco(0.24, 0.24, 0.24, 0.24, 0, -165, 6)[1:]]), "T": (0.66, [[(0, 1), (0.66, 1)], [(0.33, 1), (0.33, 0)]]), "I": (0.06, [[(0.03, 0), (0.03, 1)]]), "F": (0.54, [[(0.54, 1), (0, 1), (0, 0)], [(0, 0.52), (0.44, 0.52)]]), "Z": (0.66, [[(0, 1), (0.66, 1), (0, 0), (0.66, 0)]]),
         "Ñ": (0.76, [[(0, 0), (0, 1), (0.76, 0), (0.76, 1)], [(0.20, 1.18), (0.56, 1.24)]]), "O": (1.0, [arco(0.5, 0.5, 0.5, 0.5, 90, 450, 18)]), "Ó": (1.0, [arco(0.5, 0.5, 0.5, 0.5, 90, 450, 18), [(0.44, 1.14), (0.64, 1.34)]])}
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
                a, b, c2, d = iz[i], iz[i + 1], de[i + 1], de[i]; cara(v(a, f), v(b, f), v(c2, f), v(d, f), mat)
                if plano: continue                                                                             # letra chica: sólo su cara
                cara(v(a, 0), v(b, 0), v(b, f), v(a, f), mat); cara(v(c2, 0), v(d, 0), v(d, f), v(c2, f), mat)
            for a, d, o in () if plano else ((iz[0], de[0], 1), (iz[-1], de[-1], -1)): r = [v(d, 0), v(a, 0), v(a, f), v(d, f)]; cara(*(r if o > 0 else r[::-1]), mat)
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
        for y in (y0, y1 - 0.045): P.caja(x0, x1, y, y + 0.045, zb - 0.056, zb, "nogal" if mat != "madera_clara" else "teca", sin="Z")
    if dibujo == "casetones":
        nx, ny = max(1, round((x1 - x0) / 1.5)), max(1, round((y1 - y0) / 1.5)); g = 0.05
        for i in range(nx + 1): x = x0 + (x1 - x0) * i / nx; P.caja(max(x0, x - g), min(x1, x + g), y0, y1, zb - 0.07, zb, "nogal", sin="Z")
        for j in range(ny + 1): y = y0 + (y1 - y0) * j / ny; P.caja(x0, x1, max(y0, y - g), min(y1, y + g), zb - 0.069, zb, "nogal", sin="Z")
        for i in range(nx):
            for j in range(ny):
                a, b, c, h = x0 + (x1 - x0) * i / nx + 0.17, x0 + (x1 - x0) * (i + 1) / nx - 0.17, y0 + (y1 - y0) * j / ny + 0.17, y0 + (y1 - y0) * (j + 1) / ny - 0.17
                for p, q, r, t in ((a, b, c, c + 0.02), (a, b, h - 0.02, h), (a, a + 0.02, c, h), (b - 0.02, b, c, h)): P.piso(p, q, r, t, zb - 0.006, "laton", abajo=True)
    zf = zb - (0.052 if dibujo == "duelas" else 0.0); K.focos(P, focos, zf - (0.0 if dibujo != "casetones" else 0.004), d=0.13) if focos else None; P.ancla("luz", (x0 + x1) / 2, (y0 + y1) / 2, zb - 0.9, zona=zona, tipo=fuerza)


def candil(P, x, y, z, zona, r=1.55, cae=1.05, gota=1.0):
    """Candil grande de latón y cristal: tres aros de donde cuelgan gotas, con la luz adentro. z = el plafón."""
    P.cilindro(x, y, z - 0.05, z, 0.22, "laton", seg=20); P.cilindro(x, y, z - cae - 0.10, z - 0.05, 0.016, "laton", seg=6, tapas=False); zc = z - cae
    for k, (rr, dz, n, l) in enumerate(((r, 0.0, 44, 0.42), (r * 0.70, -0.20, 32, 0.50), (r * 0.40, -0.42, 20, 0.58))):
        zz = zc + dz * gota; _aro(P, x, y, zz, rr, "laton", 0.035, 0.05, 36); K.corona(P, x, y, zz + 0.051, rr - 0.03, rr - 0.005, "luz_foco", seg=24)
        co, ca = [], []
        for i in range(n):                                                                                      # cada gota: un ocho de cristal alargado
            a = 2 * PI * i / n; ux, uy = math.cos(a), math.sin(a); cx, cy = x + (rr - 0.017) * ux, y + (rr - 0.017) * uy; w = 0.030; b = len(co); q = l * gota * (0.86 + 0.14 * (i % 2))
            co += [(cx, cy, zz), (cx, cy, zz - q)] + [(cx + w * math.cos(a + PI / 2 * j), cy + w * math.sin(a + PI / 2 * j), zz - q * 0.70) for j in range(4)]; ca += [(b, b + 2 + j, b + 2 + (j + 1) % 4) for j in range(4)] + [(b + 1, b + 2 + (j + 1) % 4, b + 2 + j) for j in range(4)]
        P.malla(co, ca, "cristal", suave=False)
        for j in range(3): a = 2 * PI * j / 3 + k; tubo(P, [(x + rr * math.cos(a), y + rr * math.sin(a), zz + 0.05), (x, y, z - 0.33 * cae - 0.10 * k)], 0.006, "laton", 4)
    P.ancla("luz", x, y, zc - 0.5, zona=zona, tipo="colgante")


# ── El edificio ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def _escalera(s):
    """La escalera de caracol: 24 peraltes por nivel, intradós liso, zanca de latón, baranda de cristal. Se dibuja por escalones y se pisa como rampa."""
    P = s.D; C = s.C; p = 4.0 / NE; da = VUELTA / NE; n = NE
    for i in range(ULT):
        za = Z[i]
        for k in range(n):
            a, b = DESDE + k * da, DESDE + (k + 1) * da; z = za + (k + 1) * p; m = (a + b) / 2; a_ = a - 0.5
            hoja(P, [(*_p(a_, RI), z), (*_p(a_, RE), z), (*_p(m, RE), z), (*_p(b, RE), z), (*_p(b, RI), z), (*_p(m, RI), z)], [(0, 1, 2, 5), (5, 2, 3, 4)], "marmol", False)
            hoja(P, [(*_p(a_, RI), z - p), (*_p(a_, RE), z - p), (*_p(a_, RE), z), (*_p(a_, RI), z)], [(0, 1, 2, 3)], "marmol", False)
            hoja(P, [(*_p(a_ - 0.15, RI + 0.10), z - 0.040), (*_p(a_ - 0.15, RE - 0.10), z - 0.040), (*_p(a_ - 0.15, RE - 0.10), z - 0.026), (*_p(a_ - 0.15, RI + 0.10), z - 0.026)], [(0, 1, 2, 3)], "luz_cortesia", False)
        H = [DESDE + k * da for k in range(n + 1)]; zr = [za + 4.0 * k / n for k in range(n + 1)]; ab, ar = [max(za, z - 0.26) for z in zr], [z + p + 0.03 for z in zr]; ar[-1] = za + 4.0; ab[-1] = za + 4.0 - 0.26
        ex, ix = [_p(a, RE) for a in H], [_p(a, RI) for a in H]; nn = n + 1
        hoja(P, [(*v, h) for v, h in zip(ix, ab)] + [(*v, h) for v, h in zip(ex, ab)], [(k, k + 1, nn + k + 1, nn + k) for k in range(n)], "blanco_laca", True)
        ez = [_p(a, RE + 0.025) for a in H]; _faja(P, ez, ab, ar, "laton"); _faja(P, ex, ab, ar, "laton", fuera=False); hoja(P, [(*v, h) for v, h in zip(ex, ar)] + [(*v, h) for v, h in zip(ez, ar)], [(k, nn + k, nn + k + 1, k + 1) for k in range(n)], "laton", True)
        zb = [z + 0.10 for z in zr]; zb[-1] = zr[-1] + 0.02; s.baranda([_p(a, RE - 0.02) for a in H], 0, P, poste=1.5, alto=0.98, pasamanos="nogal", zeta=zb, toca=False)
        tubo(P, [(*_p(a, RI + 0.07), z + 0.98) for a, z in zip(H, zb)], 0.022, "nogal", 5)
        hoja(C, [(*v, h) for v, h in zip(ix, zr)] + [(*_p(a, RH), h) for a, h in zip(H, zr)], [(k, nn + k, nn + k + 1, k + 1) for k in range(n)], "teca", False)
        _faja(C, [_p(a, RE - 0.02) for a in H], [h - 0.1 for h in zr], [h + 1.15 for h in zr], "teca", suave=False)
    # el hueco en cada losa: canto, filo de luz y baranda
    for i in range(1, ULT + 1):
        z = Z[i]; Q = _arco(135, 405, RH); _faja(s.L, Q, z - LOSA, z, "blanco_laca", fuera=False); _faja(P, [_p(135 + 11.25 * k, RH - 0.004) for k in range(25)], z - 0.06, z + 0.012, "laton", fuera=False)
        for a, o in ((45, 1), (135, -1)): q = [(*_p(a, RI), z - LOSA), (*_p(a, RH), z - LOSA), (*_p(a, RH), z), (*_p(a, RI), z)]; s.L.quad(*(q[::-1] if o > 0 else q), "blanco_laca")
        s.baranda(_arco(135, 405, RH + 0.05), z, P, poste=1.9, pasamanos="nogal")
    _anillo(s.L, RH, RH + 0.28, 0, 360, TECHO - 0.10, "laton", abajo=True); z = Z[ULT]; r = [_p(135, RI + 0.05), _p(135, RH + 0.05)]; s.baranda(r, z, P, poste=1.0, pasamanos="nogal")
    _faja(C, _arco(135, 405, RH), Z[0], Z[0] + 1.15, "teca", suave=False); _faja(C, [_p(45, RI), _p(45, RH)], Z[0], Z[0] + 2.3, "teca", suave=False)
    # bajo la escalera, en el piso de abajo: un jardín de piedra detrás de un cristal
    P = s.F[0]; z = Z[0]; a0, a1 = 262, 405; _anillo(P, RI, RH, a0, a1, z + 0.30, "tierra"); _faja(P, _arco(a0, a1, RH), z, z + 0.36, "marmol"); _anillo(P, RH - 0.10, RH, a0, a1, z + 0.36, "marmol"); _faja(P, _arco(a0, a1, RH - 0.10), z + 0.28, z + 0.36, "marmol", fuera=False)
    q = [(*_p(45, RI), z), (*_p(45, RH), z), (*_p(45, RH), z + 0.36), (*_p(45, RI), z + 0.36)]; P.quad(*q[::-1], "marmol_verde")
    P.quad((*_p(45, RI), z + 0.36), (*_p(45, RH), z + 0.36), (*_p(45, RH), z + 1.95), (*_p(45, RI), z + 1.95), "vidrio_baranda"); tubo(P, [(*_p(45, RI), z + 1.95), (*_p(45, RH), z + 1.95)], 0.014, "laton", 6)
    for a, rr, h, m in ((392, 2.3, 0.62, "hoja"), (372, 2.75, 0.50, "hoja_clara"), (352, 2.2, 0.55, "hoja"), (332, 2.7, 0.42, "flor_blanca"), (310, 2.3, 0.36, "hoja"), (286, 2.6, 0.26, "hoja_clara")): K.mata(P, *_p(a, rr), z + 0.24, h, m)
    _faja(P, _arco(135, a0, RH - 0.01), z, [max(z + 0.05, min(z + 1.9, z + 4.0 * (a - 135) / 270 - 0.26)) for a in [135 + (a0 - 135) * k / round((a0 - 135) / 11.25) for k in range(round((a0 - 135) / 11.25) + 1)]], "marmol_verde")


def _elevador(s):
    """Cubo de cristal y latón en el ojo de la escalera; en cada piso, la cabina con su puerta abierta."""
    E, C = s.E, s.C; r = RI - 0.06; puerta = 25.0; z0, z1 = Z[0], Z[ULT] + 3.05
    _faja(E, _arco(90 + puerta, 450 - puerta, r, 15.5), z0, z1, "vidrio_interior", fuera=True)
    for k in range(9): a = 90 + puerta + (360 - 2 * puerta) * k / 8; g = E.inicio(); E.caja(r - 0.025, r + 0.03, -0.02, 0.02, z0, z1, "laton", sin="zZ"); E.mueve_desde(g, (0, CY, 0), G(a))
    _faja(C, _arco(90 + puerta, 450 - puerta, RI, 15.5), z0, z1, "teca", suave=False)
    E.cilindro(0, CY, z1, z1 + 0.14, r + 0.06, "laton", seg=32); E.cilindro(0, CY, z1 + 0.14, z1 + 0.34, r * 0.55, "laton", seg=24, r2=0.10)
    for i, z in enumerate(Z):
        P = s.F[i]; P.cilindro(0, CY, z - 0.12, z + 0.006, r - 0.03, "marmol_verde", seg=32); _aro(P, 0, CY, z - 0.01, r + 0.03, "laton", 0.10, 0.018, 32, True); K.corona(P, 0, CY, z + 0.009, 0.60, 0.62, "laton", seg=24)
        s.C.cilindro(0, CY, z - 0.12, z, RI + 0.02, "teca", seg=16)
        zc = z + 2.42; P.cilindro(0, CY, zc, zc + 0.10, r - 0.03, "laton", seg=32); g = P.inicio(); K.corona(P, 0, 0, 0, 0.0, 0.50, "luz_foco", seg=20); P.mueve_desde(g, (0, CY, zc - 0.004), 0, rx=PI)
        _faja(E, _arco(90 - puerta, 90 + puerta, r, 12.5), z + 2.42, (Z[i + 1] - 0.0) if i < ULT else z1, "vidrio_interior"); _faja(P, _arco(90 - puerta, 90 + puerta, r + 0.02, 12.5), z + 2.34, z + 2.44, "laton"); _faja(P, _arco(90 - puerta, 90 + puerta, r - 0.03, 12.5), z + 2.34, z + 2.44, "laton", fuera=False)
        tubo(P, [(*_p(a, r - 0.10), z + 0.95) for a in range(150, 391, 24)], 0.018, "laton", 5)
        for a in (152, 210, 270, 330, 388): x, y = _p(a, r - 0.10); P.cilindro(x, y, z + 0.0, z + 0.95, 0.010, "laton", seg=5, tapas=False)
        for o in (-1, 1):                                                                                       # las dos hojas de la puerta, corridas a los lados
            Q = [_p(90 + o * (puerta + 3 + 9 * k), r - 0.05) for k in range(4)]; Q = Q if o > 0 else Q[::-1]; _faja(P, Q, z + 0.02, z + 2.34, "vidrio_interior"); x, y = _p(90 + o * (puerta + 2), r - 0.05); P.cilindro(x, y, z + 0.01, z + 2.34, 0.016, "laton", seg=6, tapas=False)
        g = P.inicio(); P.bloque(-0.09, 0.09, 0, 0.025, 0.98, 1.50, "laton", r=0.006, sin="y")
        for k in range(len(Z)): P.caja(-0.02, 0.02, 0.025, 0.032, 1.02 + 0.075 * k, 1.06 + 0.075 * k, "luz_cortesia" if k == i else "negro", sin="y")
        P.mueve_desde(g, (*_p(153.75, r - 0.045), z), G(243.75)); g = P.inicio(); P.bloque(-0.05, 0.05, 0, 0.02, 1.02, 1.22, "laton", r=0.005, sin="y"); P.caja(-0.018, 0.018, 0.02, 0.028, 1.10, 1.136, "luz_cortesia", sin="y"); P.mueve_desde(g, (*_p(90 - puerta, r + 0.03), z), G(-puerta))
        P.ancla("elevador", 0, CY, z, rz=0, piso=i)


def _obra(s):
    """Basamento, muros, losas, ventanas, cornisa y azotea."""
    B, L, D, C = s.B, s.L, s.D, s.C; X, Y, YA = W + M, F + M, FA + M; z0, z1 = Z[0], Z[1]
    # ── Basamento y pilotes: el piso 0 tiene el mar a la altura de la cintura; de ahí para abajo, muro macizo ──
    B.caja(-X - 0.35, X + 0.35, -YA - 0.35, Y + 0.35, -1.75, -1.20, "piedra_oscura"); C.caja(-X, X, -YA, Y, -1.25, z0 - 0.002, "teca", sin="")
    for x in (-12.4, -6.2, 0.0, 6.2, 12.4):
        for y in (-9.8, -2.0, 5.8): B.cilindro(x, y, -8, -1.74, 0.42, "piedra_oscura", seg=12, tapas=False)
    BAJO, ALTO = 0.42, 2.50                                                                                       # las ventanas del piso 0: el antepecho queda a 1.17 m del piso y a 0.42 del mar
    lado0 = [(-2.6, 2.6, BAJO, ALTO)]; atras0 = [(-3.2, 3.2, BAJO, ALTO), (-13.3, -11.3, BAJO, ALTO), (11.3, 13.3, BAJO, ALTO)]
    lado1 = [(a, b, 6.06, 6.52) for a, b in ((-10.6, -6.6), (-5.6, -1.6), (-0.6, 3.0), (4.0, 7.0))]; atras1 = [(-12.9, -8.9, 6.06, 6.52), (-8.0, -4.2, 6.06, 6.52), (-3.2, 3.2, 5.35, 6.52), (4.2, 8.0, 6.06, 6.52), (8.9, 12.9, 6.06, 6.52)]
    for l in (-1, 1): s.pared("y", l, -YA, Y, -1.25, 7.05, lado0 + lado1, "piedra_muro", None, "bronce_oscuro")
    s.pared("x", -1, -X, X, -1.25, 7.05, atras0 + atras1, "piedra_muro", None, "bronce_oscuro"); s.pared("x", 1, -X, X, -1.25, 7.25, [], "piedra_muro", None, "bronce_oscuro")
    for l in (-1, 1):                                                                                            # por dentro, cada piso con su forro: estuco y mármol abajo, piedra en el íntimo
        g = lambda P, a, b, c, d, m: (K.izquierda if l > 0 else K.derecha)(P, l * W, a, b, c, d, m)
        for a, b, v in ((-FA, -2.6, None), (-2.6, 2.6, 1), (2.6, F, None)): [g(L, a, b, c, d, "marmol") for c, d in (((z0, BAJO), (ALTO, z1)) if v else ((z0, z1),))]
        q = sorted({-FA, F, *(v for t in lado1 for v in t[:2])}); [[g(L, a, b, c, d, "piedra_muro") for c, d in (((z1, 6.06), (6.52, 7.05)) if any(t[0] < (a + b) / 2 < t[1] for t in lado1) else ((z1, 7.05),))] for a, b in zip(q, q[1:])]
    for vs, c0, c1, m in ((atras0, z0, z1, "marmol"), (atras1, z1, 7.05, "piedra_muro")):
        q = sorted({-W, W, *(v for t in vs for v in t[:2])})
        for a, b in zip(q, q[1:]):
            t = next((t for t in vs if t[0] < (a + b) / 2 < t[1]), None); [K.frente(L, a, b, -FA, c, d, m) for c, d in (((c0, t[2]), (t[3], c1)) if t else ((c0, c1),))]
    K.atras(L, -W, W, F, z0, z1, "marmol"); K.atras(L, -W, W, F, z1, 7.25, "piedra_muro")
    for l in (-1, 1): s.ventana("y", l, -2.6, 2.6, BAJO, ALTO, 3, (), "laton"); [s.ventana("y", l, *t, 2) for t in lado1]
    for t in atras0: s.ventana("x", -1, *t, 4 if t[0] == -3.2 else 1, (), "laton")
    for t in atras1: s.ventana("x", -1, *t, 3 if t[0] == -3.2 else 2)
    for l in (-1, 1): g = (K.derecha if l > 0 else K.izquierda); g(D, l * (X + 0.012), -YA, Y, 2.95, 3.03, "bronce_oscuro"); g(D, l * (X + 0.014), -YA, Y, 0.20, 0.30, "laton")      # una faja en la losa y otra que marca el agua
    for a, b, m in ((2.95, 3.03, "bronce_oscuro"), (0.20, 0.30, "laton")): K.atras(D, -X, X, -YA - 0.013, a, b, m); K.frente(D, -X, X, Y + 0.013, a, b, m)
    # ── Cuerpo: travertino, con fajas de latón en cada losa ──
    V = 12.7; alto = {3: (11.25, 14.62), 4: (15.42, 18.62), 5: (19.42, 23.90)}
    frente_ = [(-1.7, 1.7, 7.25, 10.62), (-V, -2.4, 7.45, 10.62), (2.4, V, 7.45, 10.62)] + [(-V, V, *q) for q in alto.values()]
    s.pared("x", 1, -X, X, 7.25, TECHO, frente_, "travertino", "interior"); s.pared("x", -1, -X, X, 7.05, TECHO, [(-3.45, 3.45, 7.50, 23.80)], "travertino", "interior")
    lado = [(4.7, 6.9, 7.65, 10.45), (4.7, 6.9, 11.65, 14.45), (4.7, 6.9, 15.65, 18.45), (4.7, 6.9, 19.65, 23.70)]
    for l in (-1, 1): s.pared("y", l, -YA, Y, 7.05, TECHO, lado, "travertino", "interior"); [s.ventana("y", l, *t, 2) for t in lado]
    for o in (-1, 1): s.ventana("x", 1, min(o * 2.4, o * V), max(o * 2.4, o * V), 7.45, 10.62, 5, (), "laton"); s.ventana("x", 1, min(o * 1.25, o * V), max(o * 1.25, o * V), *alto[3], 6)
    s.ventana("x", 1, -1.25, 1.25, 13.75, 14.62, 1, toca=False); s.ventana("x", 1, -V, V, *alto[4], 12); s.ventana("x", 1, -V, V, *alto[5], 12, (21.2,)); s.ventana("x", -1, -3.45, 3.45, 7.50, 23.80, 4, (9.2, 11.25, 13.2, 15.25, 17.2, 19.25, 21.5))
    for z in (7.05, 11.05, 15.05, 19.05):
        for l in (-1, 1): (K.derecha if l > 0 else K.izquierda)(D, l * (X + 0.012), -YA, Y, z, z + 0.05, "laton")
        K.atras(D, -X, X, -YA - 0.012, z, z + 0.05, "laton"); z > 8 and [K.frente(D, a, b, Y + 0.012, z, z + 0.05, "laton") for a, b in ((-X, -V - 0.02), (V + 0.02, X))]
    # Costados y fondo: paños de duela corridos, de la faja de piedra a la cornisa, con aletas de latón como las del frente: se leen altos, no como cajones
    c, d = 7.50, 24.02
    def pano(a, b, x, y, rz):
        g, h = B.inicio(), D.inicio(); K.frente(B, a, b, 0.016, c, d, "lambrin"); n = round((b - a) / 0.62)
        for k in range(n + 1): q = a + (b - a) * k / n; D.caja(q - 0.016, q + 0.016, 0, 0.13, c, d, "laton" if k in (0, n) or k % 2 == 0 else "bronce", sin="yzZ")
        for z in (c - 0.05, d): D.caja(a - 0.016, b + 0.016, 0, 0.14, z, z + 0.05, "laton", sin="y")
        B.mueve_desde(g, (x, y, 0), rz); D.mueve_desde(h, (x, y, 0), rz)
    for l in (-1, 1):
        for a, b in ((-10.6, -3.7), (-3.0, 3.9)): a, b = (a, b) if l < 0 else (-b, -a); pano(a, b, l * X, 0, -l * PI / 2)
        pano(*sorted((l * 4.3, l * 13.4)), 0, -YA, PI)
    # aletas de latón delante del cristal de los dos pisos de gala: de lejos, un velo dorado de ocho metros; de cerca, dejan ver los candiles
    for i in range(51):
        x = -12.5 + i * 0.5; D.caja(x - 0.014, x + 0.014, Y - 0.02, Y + 0.20, 15.42, 23.90, "laton", sin="yzZ") if abs(x) > 2.3 or i % 2 == 0 else None
    for z in (15.40, 18.60, 19.38, 23.88): D.caja(-V - 0.05, V + 0.05, Y - 0.02, Y + 0.23, z, z + 0.05, "laton", sin="y")
    # ── Losas: piso y plafón de cada nivel ──
    L.piso(-W, W, -FA, F, z0 - 0.02, "madera_oscura"); pisos = ("marmol_piso", "travertino", "marmol_piso", "madera_clara", "duela", "marmol_piso")
    for i in range(len(Z)):
        u = i == ULT; _losa(L, Z[i], pisos[i], hueco="escalera" if i else "foso"); _losa(L, TECHO if u else Z[i + 1] - LOSA, "plafon", abajo=True, hueco="todo" if u else "escalera")
        _losa(C, Z[i], "teca", hueco="escalera" if i else "foso")
    for z, h in (*((z, "escalera") for z in Z[1:]), (AZOTEA, "todo")): _losa(B, z - 0.03, "travertino", abajo=True, hueco=h, x=W + M - 0.04, y=F + M - 0.04, ya=FA + M - 0.04)                         # dentro de cada losa, nadie la ve: detiene el sol (ver `pared`)
    # ── Cornisa y azotea ──
    for a, b, c, d in ((-X - 0.75, X + 0.75, Y, Y + 1.0), (-X - 0.75, X + 0.75, -YA - 0.75, -YA), (-X - 0.75, -X, -YA, Y), (X, X + 0.75, -YA, Y)): B.caja(a, b, c, d, TECHO + 0.10, AZOTEA + 0.22, "travertino"); D.piso(a + 0.06, b - 0.06, c + 0.04, d - 0.06, TECHO + 0.095, "teca", abajo=True)
    for p in ((-X - 0.78, X + 0.78, Y + 1.0, Y + 1.03), (-X - 0.78, X + 0.78, -YA - 0.78, -YA - 0.75), (-X - 0.78, -X - 0.75, -YA - 0.75, Y + 1.0), (X + 0.75, X + 0.78, -YA - 0.75, Y + 1.0)): D.caja(*p, TECHO + 0.30, TECHO + 0.36, "laton")
    D.piso(-12.6, 12.6, Y + 0.30, Y + 0.34, TECHO + 0.093, "luz_cortesia", abajo=True)
    for a, b, c, d in ((-X, X, RH + CY, Y), (-X, X, -YA, CY - RH), (-X, -RH, CY - RH, CY + RH), (RH, X, CY - RH, CY + RH)): B.caja(a, b, c, d, TECHO + 0.02, AZOTEA, "travertino"); C.caja(a, b, c, d, TECHO, AZOTEA, "teca", sin="")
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
    for x in (-10.8, -6.5, -2.2, 2.2, 6.5, 10.8):
        for y in (1.5, 6.3): B.caja(x - 0.10, x + 0.10, y - 0.10, y + 0.10, AZOTEA, AZOTEA + 2.55, "teca", sin="zZ")
    for y in (1.5, 6.3): B.caja(-11.4, 11.4, y - 0.08, y + 0.08, AZOTEA + 2.55, AZOTEA + 2.80, "teca")
    for i in range(45): x = -11.0 + i * 0.5; D.caja(x - 0.03, x + 0.03, 0.8, 7.0, AZOTEA + 2.80, AZOTEA + 2.93, "teca", sin="z")
    for a, b in ((-13.4, -7.6), (-6.4, 6.4), (7.6, 13.4)): K.jardinera(D, a, b, Y + 0.10, Y + 0.72, AZOTEA + 0.20, alto=0.38, planta="flor_buganvilia" if abs(a) != 6.4 else "hoja", cuelga=1.15 if abs(a) != 6.4 else 0.0, obra="travertino", y_cuelga=Y + 1.05)
    for l in (-1, 1): tiesto(D, l * 8.6, 4.2, AZOTEA, 0.45, 0.7, "B", 2.2, "ceramica"); tiesto(D, l * 4.4, 3.2, AZOTEA, 0.38, 0.6, "A", 1.8, "ceramica")


def _fachada(s):
    """Portal, marquesina que es la terraza del piso 3, letrero, plaza, mapa y puente."""
    B, L, D, C = s.B, s.L, s.D, s.C; Y = F + M; z = Z[2]; T = Z[3]
    # ── Portal de latón con sus hojas de cristal corridas ──
    for o in (-1, 1):
        D.bloque(min(o * 1.5, o * 1.72), max(o * 1.5, o * 1.72), F - 0.10, Y + 0.22, z, 10.44, "laton", r=0.015, sin="zZ"); C.caja(min(o * 1.5, o * 2.4), max(o * 1.5, o * 2.4), F - 0.1, Y + 0.2, z, 10.6, "teca", sin="zZ")
        a, b = sorted((o * 1.62, o * 3.05)); D.caja(a, b, F - 0.055, F - 0.035, z + 0.05, 10.3, "vidrio_interior", sin="zZxX")
        for p, q, r, t in ((a, a + 0.05, z + 0.02, 10.32), (b - 0.05, b, z + 0.02, 10.32), (a, b, z + 0.02, z + 0.09), (a, b, 10.26, 10.32)): D.caja(p, q, F - 0.07, F - 0.02, r, t, "laton")
        x = o * 1.72; D.cilindro(x, F - 0.13, z + 0.75, z + 1.75, 0.018, "laton", seg=8); [D.caja(x - 0.008, x + 0.008, F - 0.13, F - 0.06, q, q + 0.02, "laton") for q in (z + 0.85, z + 1.63)]
    D.bloque(-1.72, 1.72, F - 0.10, Y + 0.22, 10.44, 10.64, "laton", r=0.015); D.piso(-1.45, 1.45, F + 0.02, Y + 0.05, 10.438, "luz_indirecta", abajo=True); L.piso(-1.5, 1.5, F - 0.02, Y + 0.02, z + 0.003, "laton")
    for a_, q in ((2.3, z), (1.25, T)): C.caja(-a_, a_, F - 0.05, Y + 0.02, q - 0.3, q, "teca", sin="")                    # los dos umbrales se pisan: la puerta y la de la terraza
    s.F[2].ancla("entrada", 0, F + M / 2, z, rz=0, ancho=3.0, piso=2)
    # ── Marquesina: por arriba, terraza del piso 3 ──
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


def _tablero(P, x0, x1, z0, z1, mat, filo="laton"):
    """Tablero de muro con filete: en su marco ve a +Y."""
    K.frente(P, x0, x1, 0.022, z0, z1, mat)
    for a, b, c, d in ((x0, x1, z0, z0 + 0.015), (x0, x1, z1 - 0.015, z1), (x0, x0 + 0.015, z0, z1), (x1 - 0.015, x1, z0, z1)): K.frente(P, a, b, 0.026, c, d, filo)


def cuadro(P, C, var, z0=1.62):
    """Obra enmarcada con su lámpara de latón."""
    K.conjunto(P, "villa_cuadro", 0, 0.0, z0, var=var); K.luz_cuadro(P, 0, 0.0, z0 + 0.62, ancho=0.7)


IZ, DE = -PI / 2, PI / 2                                   # un mueble pegado al muro −X ve a +X (IZ) y uno del muro +X ve a −X (DE)


# ── Lo que hace de la tienda un acto de vanidad ───────────────────────────────────────────────────────────────────────────────────────
def _marca(P, clase, **datos):
    """Le suma datos a la última ancla de esa clase (las pone el kit sin ellos)."""
    next(a for a in reversed(P._anclas) if a[0] == clase)[3].update(datos)


def triple(P, C, ancho=1.70, alto=2.80, ala=1.12, giro=34, mat="laca_negra", tocado=True):
    """Espejo de tres hojas sobre su zócalo de mármol, con luz en los cantos y remate de latón. Ve a +Y; su respaldo también está terminado."""
    K.espejo(P, 0, 0.06, 0.16, alto, ancho, marco_mat="laton", luz=True); _marca(P, "espejo", triple=1); P.caja(-ancho / 2 - 0.10, ancho / 2 + 0.10, 0.0, 0.058, 0.0, alto + 0.06, mat, sin="z")
    C.caja(-ancho / 2 - 0.1, ancho / 2 + 0.1, 0, 0.12, 0, alto, "teca", sin="z"); c, s_ = math.cos(G(giro)), math.sin(G(giro))
    for o in (-1, 1):
        g, k = P.inicio(), C.inicio(); K.espejo(P, 0, 0.0, 0.16, alto, ala, marco_mat="laton", luz=True); P.caja(-ala / 2 - 0.06, ala / 2 + 0.06, -0.055, -0.001, 0.0, alto + 0.06, mat, sin="z"); C.caja(-ala / 2 - 0.05, ala / 2 + 0.05, -0.06, 0.06, 0, alto, "teca", sin="z")
        x, y = o * (ancho / 2 + 0.12 + ala / 2 * c), 0.07 + ala / 2 * s_; P.mueve_desde(g, (x, y, 0), o * G(giro)); C.mueve_desde(k, (x, y, 0), o * G(giro))
    P.bloque(-ancho / 2 - 0.04, ancho / 2 + 0.04, 0.06, 0.24, 0.0, 0.11, "marmol", r=0.008, sin="z"); P.caja(-ancho / 2 - 0.12, ancho / 2 + 0.12, -0.01, 0.10, alto + 0.06, alto + 0.11, "laton")
    if tocado: P.caja(-ancho / 2, ancho / 2, 0.02, 0.05, alto + 0.11, alto + 0.13, "luz_indirecta", sin="z")


def espejo_pie(P, C, ancho=1.20, alto=2.35, marco="laton", dos=True):
    """Espejo de pie, de cuerpo entero, sobre una losa de mármol: por los dos lados, o con el respaldo forrado de capitoné."""
    h = ancho / 2; P.bloque(-h - 0.10, h + 0.10, -0.24, 0.24, 0.0, 0.09, "marmol", r=0.012, sin="z"); K.sombra(P, -h, h, -0.22, 0.22)
    for rz in (0, PI) if dos else (0,): g = P.inicio(); K.espejo(P, 0, 0.015, 0.14, alto, ancho, marco_mat=marco, luz=False); P.mueve_desde(g, (0, 0, 0), rz)
    if not dos: P.caja(-h, h, -0.03, 0.01, 0.14, alto, "laca_negra"); K.atras(P, -h + 0.05, h - 0.05, -0.032, 0.20, alto - 0.05, "capitone")
    for o in (-1, 1): P.cilindro(o * (h + 0.055), 0, 0.09, alto + 0.08, 0.020, "laton", seg=8); P.cilindro(o * (h + 0.055), 0, alto + 0.08, alto + 0.14, 0.032, "laton", seg=8, r2=0.008); P.caja(o * (h + 0.085) - 0.012, o * (h + 0.085) + 0.012, -0.012, 0.012, 0.14, alto, "luz_cortesia", sin="zZ")
    C.caja(-h - 0.1, h + 0.1, -0.24, 0.24, 0, alto, "teca", sin="z")


def frasco(P, x, y, z, k=1.0, mat="vidrio_color", forma=0):
    """Perfume: un frasco de cristal con tapón de latón."""
    a = 0.030 * k; P.cilindro(x, y, z, z + 0.075 * k, a, mat, seg=6 if forma else 10, suave=not forma); P.cilindro(x, y, z + 0.075 * k, z + 0.088 * k, a * 0.42, "laton", seg=8, tapas=False); P.cilindro(x, y, z + 0.088 * k, z + 0.115 * k, a * 0.58, "laton", seg=8)


def bolso(P, x, y, z, rz=0.0, k=1.0, piel="cuero_miel"):
    """Bolso de mano: cuerpo de piel, solapa, broche de latón y su asa."""
    g = P.inicio(); a, b, h = 0.15, 0.055, 0.19; P.malla([(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a * 0.82, -b * 0.55, h), (a * 0.82, -b * 0.55, h), (a * 0.82, b * 0.55, h), (-a * 0.82, b * 0.55, h)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)], piel, suave=False)
    for c in (-1, 1): P.malla([(-a * 0.86, c * b * 0.63, h + 0.002), (a * 0.86, c * b * 0.63, h + 0.002), (a * 0.70, c * (b * 0.86 + 0.004), h * 0.42), (-a * 0.70, c * (b * 0.86 + 0.004), h * 0.42)], [(0, 1, 2, 3)], piel, suave=False); P.caja(-0.014, 0.014, c * b * 0.84 - 0.006, c * b * 0.84 + 0.006, h * 0.38, h * 0.52, "laton")
    tubo(P, [(0.085 * math.cos(G(t)), 0, h + 0.115 * math.sin(G(t))) for t in range(0, 181, 30)], 0.006, piel, 5); P.mueve_desde(g, (x, y, z), rz, k)


def tocador(P, C, piso, tela="terciopelo_vino", flor=True):
    """Tocador de camerino: cubierta de mármol, espejo con doce focos alrededor, perfumes en su charola y banquito."""
    h = 0.68; P.bloque(-h, h, 0.0, 0.48, 0.74, 0.78, "marmol", r=0.008, sin="y"); P.caja(-h + 0.03, h - 0.03, 0.0, 0.45, 0.60, 0.74, "blanco_laca", sin="yZ"); K.frente(P, -h + 0.03, h - 0.03, 0.452, 0.66, 0.668, "laton"); K.frente(P, -0.003, 0.003, 0.452, 0.60, 0.74, "negro")
    for o in (-1, 1):
        for y in (0.05, 0.42): P.cilindro(o * (h - 0.07), y, 0.0, 0.60, 0.016, "laton", seg=6, tapas=False)
        P.caja(o * 0.34 - 0.05, o * 0.34 + 0.05, 0.452, 0.470, 0.694, 0.706, "laton", sin="y")
    P.caja(-0.62, 0.62, 0.0, 0.035, 0.86, 2.02, "blanco_laca", sin="y"); [K.frente(P, a, b, 0.0365, c, d, "laton") for a, b, c, d in ((-0.62, 0.62, 0.86, 0.875), (-0.62, 0.62, 2.005, 2.02), (-0.62, -0.605, 0.86, 2.02), (0.605, 0.62, 0.86, 2.02))]
    K.espejo(P, 0, 0.036, 1.00, 1.88, 0.90, marco_mat="laton"); _marca(P, "espejo", tocador=1)
    for x, z in [(o * 0.545, 0.98 + 0.235 * k) for o in (-1, 1) for k in range(5)] + [(x, 1.95) for x in (-0.27, 0.0, 0.27)]:                # los focos: un casquillo y su bulbo
        g = P.inicio(); P.cilindro(0, 0, 0.0, 0.05, 0.032, "luz_foco", seg=7, r2=0.018); P.mueve_desde(g, (x, 0.036, z), 0, rx=-PI / 2)
    P.cilindro(0.36, 0.26, 0.78, 0.792, 0.13, "laton", seg=16); [frasco(P, 0.36 + dx, 0.26 + dy, 0.792, k, m, f) for dx, dy, k, m, f in ((-0.06, 0.0, 1.15, "vidrio_color", 0), (0.03, 0.05, 0.9, "cristal", 1), (0.045, -0.05, 1.0, "vidrio_color", 1))]
    K.florero(P, -0.46, 0.20, 0.78, h=0.26) if flor else _cajas(P, -0.44, 0.22, 0.78, 2)
    P.ancla("luz", 0, 0.55, 1.70, zona=f"moda{piso}", tipo="lampara") if flor else None
    g = P.inicio(); puf(P, 0, 0, 0, r=0.24, tela=tela); P._anclas.pop(); P.ancla("asiento", 0, 0, 0.42, rz=PI, tipo="banco"); P.mueve_desde(g, (0, 0.86, 0), 0); C.caja(-h, h, 0, 0.48, 0, 2.0, "teca", sin="z"); C.caja(-0.20, 0.20, 0.66, 1.06, 0, 0.7, "teca", sin="z")


def vitrina_isla(P, C, largo=1.5, ancho=0.70, mat="nogal", que="joyas"):
    """Vitrina de isla: cuerpo de madera con zócalo de latón y capelo de cristal; adentro, perfumes y joyas o bolsos."""
    h, a = largo / 2, ancho / 2; K.sombra(P, -h, h, -a, a); P.caja(-h + 0.05, h - 0.05, -a + 0.05, a - 0.05, 0, 0.08, "laton", sin="zZ"); P.caja(-h, h, -a, a, 0.08, 0.86, mat, sin="zZ"); P.bloque(-h - 0.015, h + 0.015, -a - 0.015, a + 0.015, 0.86, 0.90, "marmol", r=0.008)
    for c, f in ((1, K.frente), (-1, K.atras)): f(P, -h + 0.05, h - 0.05, c * (a + 0.0015), 0.12, 0.82, "lambrin"); f(P, -h + 0.05, h - 0.05, c * (a + 0.002), 0.83, 0.845, "laton")
    t = 1.30; P.caja(-h + 0.04, h - 0.04, -a + 0.04, a - 0.04, 0.90, t, "vidrio_interior", sin="z")
    for x in (-h + 0.04, h - 0.04):
        for y in (-a + 0.04, a - 0.04): P.caja(x - 0.008, x + 0.008, y - 0.008, y + 0.008, 0.90, t, "laton", sin="zZ")
    for y in (-a + 0.04, a - 0.04): P.caja(-h + 0.032, h - 0.032, y - 0.008, y + 0.008, t, t + 0.014, "laton"); P.caja(-h + 0.06, h - 0.06, y * 0.93 - 0.006, y * 0.93 + 0.006, t - 0.014, t - 0.002, "luz_cortesia")
    for x in (-h + 0.04, h - 0.04): P.caja(x - 0.008, x + 0.008, -a + 0.05, a - 0.05, t, t + 0.014, "laton")
    if que == "joyas": K.conjunto(P, "villa_vestidor_isla", 0, 0, 0.901)
    else:
        for k in range(3): x = (k - 1) * (largo - 0.35) / 2.6; P.cilindro(x, 0, 0.90, 0.95, 0.17, "terciopelo_vino", seg=16); bolso(P, x, 0, 0.95, 0.25 * (k - 1), 1.0, ("cuero_negro", "terciopelo_vino", "cuero_miel")[k])
    C.caja(-h, h, -a, a, 0, 1.3, "teca", sin="z")


def pasarela(P, C, piso, largo, ancho=2.0, piedra="marmol", alto=0.12):
    """Pasarela de mármol con filo de latón y luz en los dos cantos; se sube de un paso. Empieza en y = 0 y corre hacia −Y, hacia el espejo."""
    h = ancho / 2; P.caja(-h, h, -largo, 0, 0.035, alto, piedra, sin="z"); P.caja(-h + 0.05, h - 0.05, -largo + 0.05, -0.05, 0.0, 0.036, "luz_indirecta", sin="zZ"); K.sombra(P, -h, h, -largo, 0, m=0.14)
    for o in (-1, 1): P.piso(min(o * (h - 0.07), o * (h - 0.10)), max(o * (h - 0.07), o * (h - 0.10)), -largo + 0.1, -0.1, alto + 0.002, "luz_cortesia"); P.caja(o * h - 0.008, o * h + 0.008, -largo, 0, alto - 0.03, alto + 0.003, "laton", sin="z")
    P.caja(-h, h, -0.008, 0.008, alto - 0.03, alto + 0.003, "laton", sin="z"); P.piso(-h * 0.62, h * 0.62, -largo + 0.15, -0.15, alto + 0.003, "moqueta")
    for o in (-1, 1): P.piso(min(o * h * 0.62, o * (h * 0.62 + 0.02)), max(o * h * 0.62, o * (h * 0.62 + 0.02)), -largo + 0.15, -0.15, alto + 0.004, "laton")
    P.ancla("pasarela", 0, -0.35, alto, rz=PI, piso=piso, largo=round(largo - 0.5, 2)); C.caja(-h, h, -largo, 0, 0, alto, "teca", sin="z")


def directorio(P, C, piso):
    """Atril del mapa: pie de mármol, asta de latón y placa inclinada de 0.90 × 0.60. Se lee parado en +Y; la cara es el material «directorio» (uv 0–1, al derecho)."""
    P.bloque(-0.27, 0.27, -0.20, 0.20, 0.0, 0.07, "laca_negra", r=0.010, sin="z"); K.sombra(P, -0.26, 0.26, -0.2, 0.2); P.bloque(-0.10, 0.10, -0.06, 0.06, 0.07, 0.94, "marmol", r=0.010, sin="zZ"); P.caja(-0.13, 0.13, -0.09, 0.09, 0.90, 0.94, "laton"); P.caja(-0.13, 0.13, -0.09, 0.09, 0.07, 0.10, "laton")
    t, zc = G(42), 1.12; u = (0, math.cos(t), -math.sin(t)); n = (0, math.sin(t), math.cos(t)); q = lambda x, v, e: (x, v * u[1] + e * n[1], zc + v * u[2] + e * n[2])
    def losa(x, v, a, b, m): P.malla([q(c * x, d * v, e) for e in (a, b) for c, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, suave=False)
    losa(0.50, 0.35, -0.045, -0.006, "marmol"); losa(0.475, 0.325, -0.006, 0.0, "laton"); P.quad(q(0.45, 0.30, 0.002), q(-0.45, 0.30, 0.002), q(-0.45, -0.30, 0.002), q(0.45, -0.30, 0.002), "directorio", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    for a, b in (((0.47, 0.36), (-0.47, 0.36)),): P.malla([q(a[0], a[1] - 0.012, 0.004), q(b[0], b[1] - 0.012, 0.004), q(b[0], b[1] + 0.004, 0.004), q(a[0], a[1] + 0.004, 0.004)], [(0, 1, 2, 3)], "luz_cortesia", suave=False)
    P.ancla("directorio", *q(0, 0, 0.002), rz=0, piso=piso); C.caja(-0.48, 0.48, -0.26, 0.26, 0, 1.3, "teca", sin="z")


def nube_redonda(P, x, y, r, z, zona, baja=0.18, mat="plafon", aros=1, focos=8, fuerza="indirecta", ancla=True, seg=40):
    """Plafón redondo que flota, con la luz en su orilla y aros de latón por abajo."""
    seg = min(seg, max(24, round(r * 15)))
    zb = z - baja; g = P.inicio(); K.corona(P, 0, 0, 0, 0.0, r, mat, seg=seg); P.mueve_desde(g, (x, y, zb), 0, rx=PI); c = [(x + r * math.cos(2 * PI * i / seg), y + r * math.sin(2 * PI * i / seg)) for i in range(seg + 1)]; _faja(P, c, zb, zb + 0.05, "laton"); c = [(x + (r - 0.07) * math.cos(2 * PI * i / seg), y + (r - 0.07) * math.sin(2 * PI * i / seg)) for i in range(seg + 1)]; _faja(P, c, zb + 0.05, z, "luz_indirecta")
    co = [(x + q * math.cos(2 * PI * i / seg), y + q * math.sin(2 * PI * i / seg)) for q in (r, r + 0.5) for i in range(seg + 1)]; n = seg + 1
    for i in range(seg): P.quad((*co[i], z - 0.004), (*co[n + i], z - 0.004), (*co[n + i + 1], z - 0.004), (*co[i + 1], z - 0.004), "luz_degradada", uv=((0, 1), (0, 0), (1, 0), (1, 1)))
    for k in range(aros): g = P.inicio(); q = r * (0.86 - 0.28 * k); K.corona(P, 0, 0, 0, q - 0.03, q, "laton", seg=seg); P.mueve_desde(g, (x, y, zb - 0.003), 0, rx=PI)
    K.focos(P, [(x + r * 0.70 * math.cos(2 * PI * (k + 0.5) / focos), y + r * 0.70 * math.sin(2 * PI * (k + 0.5) / focos)) for k in range(focos)], zb, d=0.13) if focos else None; P.ancla("luz", x, y, zb - 0.9, zona=zona, tipo=fuerza) if ancla else None


def panel_muro(P, x0, x1, z0=0.35, z1=2.75, mat=None):
    """Moldura de muro: un marco fino de latón (y, si se pide, su tablero). En su marco ve a +Y."""
    K.frente(P, x0, x1, 0.008, z0, z1, mat) if mat else None
    for a, b, c, d in ((x0, x1, z0, z0 + 0.014), (x0, x1, z1 - 0.014, z1), (x0, x0 + 0.014, z0, z1), (x1 - 0.014, x1, z0, z1)): K.frente(P, a, b, 0.012, c, d, "laton")


def _comun(s, i, caja_luz=True):
    """Lo que lleva todo piso: ficha del cuarto, zoclos, apagadores, el atril del mapa junto al elevador y quien recibe."""
    P = s.F[i]; z = Z[i]; zt = TECHO if i == ULT else Z[i + 1] - LOSA; zona = f"moda{i}"; P.ancla("cuarto", 0, 0, z, zona=zona, an=W, y0=-FA, y1=F, alto=round(zt - z, 2)); m = ("marmol_verde", "nogal", "laton", "blanco_laca", "laton", "laton")[i]
    for o in (-1, 1):
        K.zoclo(P, -FA, F, o * W, z, eje="y", cara=-o, mat=m); K.zoclo(P, min(o * 3.5, o * W), max(o * 3.5, o * W), -FA, z, cara=1, mat=m); K.zoclo(P, min(o * 12.72, o * W), max(o * 12.72, o * W), F, z, cara=-1, mat=m) if i > 1 else K.zoclo(P, 0, o * W, F, z, cara=-1, mat=m)
        K.apagador(P, *((o * 2.05, F) if i in (1, 2) else (o * W, 7.2)), z, rz=PI if i in (1, 2) else o * PI / 2, zona=zona)
    _remata(P, i, z, zt); s.pon(i, 2.55, 0.55, G(152), directorio, i); P.ancla("vendedor", -2.75, 0.55, z, rz=G(-150), piso=i)
    return P, z, zt, zona


def _remata(P, i, z, zt):
    """Cornisa alrededor del cuarto y un junquillo en cada esquina: terminan el muro contra el plafón (y tapan la junta, por donde de lejos se colaba un punto de cielo)."""
    a, m = (0.16 if i == ULT else 0.12), "marmol" if i == 0 else "nogal" if i == 1 else "blanco_laca"
    for b, h, q in ((a, a * 0.5, m), (a * 0.55, a, m), (a * 0.58, a * 1.16, "laton")):
        za = zt - h; zb = zt if q != "laton" else zt - a
        for o in (-1, 1): P.caja(min(o * W, o * (W - b)), max(o * W, o * (W - b)), -FA, F, za, zb, q, sin="yYZ" + ("X" if o > 0 else "x"))
        for o in (-1, 1): P.caja(min(o * (3.5 if i > 1 else 0), o * W), max(o * (3.5 if i > 1 else 0), o * W), -FA, -FA + b, za, zb, q, sin="yZ")
        P.caja(-W, W, F - b, F, za, zb, q, sin="YZxX")
    for ox in (-1, 1):
        for y0, y1 in ((-FA, -FA + 0.05), (F - 0.05, F)): P.caja(min(ox * W, ox * (W - 0.05)), max(ox * W, ox * (W - 0.05)), y0, y1, z, zt, "laton" if i != 1 else "nogal", sin="zZ")


def _marcos(P, i, tramos, c, d, mat=None):
    """Molduras de latón sobre el muro: tramos = (lado, a, b); lado 'x' = +X, '-x' = −X, 'y' = frente, '-y' = fondo."""
    z = Z[i]
    for l, a, b in tramos:
        g = P.inicio(); rz, x, y = {"x": (DE, W, 0), "-x": (IZ, -W, 0), "y": (PI, 0, F), "-y": (0, 0, -FA)}[l]; u, v = (a, b) if l in ("x", "-y") else (-b, -a); panel_muro(P, u, v, c, d, mat); P.mueve_desde(g, (x, y, z), rz)


def _lugar(P, i, id_, nombre, x, y, rz, sexo=None): P.ancla("seccion", x, y, Z[i], rz=rz, id=id_, nombre=nombre, piso=i, **({"sexo": sexo} if sexo else {}))


def _atiende(P, i, *ps): [P.ancla("vendedor", x, y, Z[i], rz=rz, piso=i) for x, y, rz in ps]


def _cabinas(s, i, o, x, n=4, letras=True, **k):
    """Probadores contra el muro del fondo, con su nombre en latón sobre el dintel."""
    P = s.F[i]; t = k.get("tope", 2.55); s.pon(i, x, -FA, 0, probadores, i, n=n, **k); g = P.inicio(); letrero(P, "PROBADORES", 0.105, gordo=0.15, hondo=0.008, plano=True); P.mueve_desde(g, (x, -FA + k.get("hondo", 1.80) + 0.034, Z[i] + t - 0.155), 0)


def _sofa(s, i, x, y, rz, largo=2.2, tela="lino", cojines=("tela_arena", "tela_coral"), **k):
    K.sofa(s.F[i], x, y, Z[i], largo=largo, rz=rz, tela=tela, cojines=cojines, corrido=True, **k); c = s.C.inicio(); s.C.caja(-largo / 2, largo / 2, -0.49, 0.49, 0, 0.9, "teca", sin="z"); s.C.mueve_desde(c, (x, y, Z[i]), rz)


def _divan(s, i, x, y, rz, largo=1.9, tela="terciopelo_vino", ve=(-0.45, 0.45)):
    """Diván sin respaldo: cojín corrido sobre base de nogal y patas de latón, con un rollo en la punta."""
    P = s.F[i]; g, c = P.inicio(), s.C.inicio(); h = largo / 2; K.sombra(P, -h, h, -0.32, 0.32); P.bloque(-h, h, -0.33, 0.33, 0.17, 0.25, "nogal", r=0.012); P.mullido(-h + 0.01, h - 0.01, -0.32, 0.32, 0.25, 0.43, tela, r=0.05, infla=0.015, n=(3, 1, 1), sin="z"); P.caja(-h - 0.003, h + 0.003, -0.333, 0.333, 0.205, 0.215, "laton", sin="zZ")
    for a in (-1, 1):
        for b in (-1, 1): P.cilindro(a * (h - 0.12), b * 0.24, 0.0, 0.17, 0.018, "laton", seg=6, tapas=False, r2=0.028)
    k = P.inicio(); P.cilindro(0, 0, -0.27, 0.27, 0.085, tela, seg=12); P.mueve_desde(k, (-h + 0.14, 0, 0.505), 0, rx=PI / 2); [P.ancla("asiento", q * largo / 1.9, 0, 0.43, rz=0, tipo="banco") for q in ve]
    P.mueve_desde(g, (x, y, Z[i]), rz); s.C.caja(-h, h, -0.33, 0.33, 0, 0.8, "teca", sin="z"); s.C.mueve_desde(c, (x, y, Z[i]), rz)


def _sillon(s, i, x, y, rz, tela="terciopelo_vino"): K.sillon(s.F[i], x, y, Z[i], rz=rz, tela=tela); s.topa(x - 0.40, x + 0.40, y - 0.40, y + 0.40, Z[i], Z[i] + 0.8)


def _puf(s, i, x, y, r=0.30, tela="tela_arena"): puf(s.F[i], x, y, Z[i], r=r, tela=tela); s.topa(x - r * 0.9, x + r * 0.9, y - r * 0.9, y + r * 0.9, Z[i], Z[i] + 0.7)


def _planta(s, i, x, y, h=2.0, var="A", mat="ceramica", r=0.32): tiesto(s.F[i], x, y, Z[i], r, 0.58, var, h, mat); s.topa(x - r * 0.8, x + r * 0.8, y - r * 0.8, y + r * 0.8, Z[i], Z[i] + 1.0)


def _flores(s, i, x, y, que="servicio_florero", r=0.22): K.conjunto(s.F[i], que, x, y, Z[i]); s.topa(x - r, x + r, y - r, y + r, Z[i], Z[i] + 1.0)


def _caja_(s, i, x, y, rz, largo, piedra="marmol", fondo=0.72):
    """La caja de un piso: su mostrador con terminal, dónde se para el cliente y quién cobra."""
    P = s.F[i]; s.pon(i, x, y, rz, mostrador, largo, i, caja=True, piedra=piedra, fondo=fondo); d = lambda q: (x - math.sin(rz) * q, y + math.cos(rz) * q); P.ancla("caja", *d(fondo / 2 + 0.64), Z[i], rz=rz + PI, piso=i); P.ancla("vendedor", *d(-fondo / 2 - 0.44), Z[i], rz=rz, piso=i)


def _piso0(s):
    """Salón de los Espejos: la pasarela, los tocadores, la zapatería y seis probadores amplios, con el mar a la altura de la cintura."""
    i = 0; P, z, zt, zona = _comun(s, i); v = "terciopelo_vino"
    # la pasarela sale del pie de la escalera y acaba en el espejo de tres hojas; a los lados, seis maniquíes y dos sofás para el público
    g = P.inicio(); c = s.C.inicio(); pasarela(P, s.C, i, 4.9, 2.1); P.mueve_desde(g, (0, 0.95, z), PI); s.C.mueve_desde(c, (0, 0.95, z), PI)
    s.pon(i, 0, F - 0.02, PI, triple, 2.0, 3.0, 1.25, 32); nube(P, -2.2, 2.2, 0.9, 6.6, zt, zona, baja=0.16, mat="interior", dibujo="casetones", focos=[(x, y) for x in (-1.47, 1.47) for y in (1.6, 3.0, 4.5, 5.9)])
    K.atras(P, -3.15, 3.15, F - 0.006, z + 0.12, z + 3.42, "marmol_verde"); _marcos(P, i, [("y", -3.15, -2.25), ("y", 2.25, 3.15), ("y", -3.15, 3.15)], 0.12, 3.42); _marcos(P, i, [("y", a, b) for a, b in ((-5.45, -3.35), (3.35, 5.45))], 0.30, 3.20)
    for o in (-1, 1):                                                                                            # dos columnas de mármol con basa y capitel de latón a los lados del espejo
        x, y = o * 2.72, F - 0.62; P.cilindro(x, y, z + 0.10, zt - 0.14, 0.17, "marmol", seg=18, tapas=False); [P.cilindro(x, y, a, b, q, "laton", seg=18, r2=q2) for a, b, q, q2 in ((z, z + 0.10, 0.24, 0.20), (zt - 0.14, zt, 0.19, 0.25))]; s.topa(x - 0.18, x + 0.18, y - 0.18, y + 0.18, z, zt)
    for l in ("x", "-x"): _marcos(P, i, [(l, -11.1, -6.9), (l, -6.55, -2.95), (l, 2.85, 6.25)], 2.86, 3.38)
    for l in (-1, 1): _marcos(P, i, [("-y", *sorted((l * 4.4, l * 10.7)))], 2.90, 3.38)
    for o, sx in ((1, "f"), (-1, "m")):
        for y in (1.55, 3.30, 5.05): s.pon(i, o * 1.95, y, o * PI / 2, pedestal, i, sx, piedra="marmol_rosa")
        _sofa(s, i, o * 4.65, 3.3, o * PI / 2, 2.6, v, ("tela_arena", "tela_coral")); K.mesa_lateral(P, o * 4.65, 1.65, z, vestir="AB"[o > 0]); s.topa(o * 4.65 - 0.22, o * 4.65 + 0.22, 1.43, 1.87, z, z + 0.7); _flores(s, i, o * 4.65, 5.0)
        # los tocadores, en fila contra el muro del frente
        K.atras(P, min(o * 5.6, o * 13.2), max(o * 5.6, o * 13.2), F - 0.006, z + 0.12, z + 2.72, "capitone"); [K.atras(P, min(o * 5.6, o * 13.2), max(o * 5.6, o * 13.2), F - 0.010, z + q, z + q + 0.02, "laton") for q in (0.12, 2.72)]
        for k, x in enumerate((6.6, 8.4, 10.2, 12.0)): s.pon(i, o * x, F - 0.01, PI, tocador, i, tela=v if k % 2 else "tela_arena", flor=k % 2 == 0)
        nube(P, min(o * 5.4, o * 13.4), max(o * 5.4, o * 13.4), 4.9, 7.1, zt, zona, baja=0.14, focos=[(o * x, 6.2) for x in (6.6, 8.4, 10.2, 12.0)])
        # zapatería: tres muros de repisas iluminadas y dos mesas; en medio, la sala para probárselos
        gz = DE if o > 0 else IZ; zap = dict(seccion="zapatos")
        for y, l in ((4.55, 3.5), (-4.75, 3.7), (-9.0, 4.2)): s.pon(i, o * W, y, gz, repisas, l, i, sx, zs=(0.46, 0.82, 1.18, 1.54, 1.90), espalda="lino", mat="blanco_laca", fondo=0.40, alto=2.72, **zap)
        K.tapete(P, min(o * 6.1, o * 12.3), max(o * 6.1, o * 12.3), -3.2, 2.9, z, "moqueta"); nube_redonda(P, o * 9.2, -0.2, 2.9, zt, zona, aros=2, focos=10)
        _divan(s, i, o * 9.2, 1.9, PI, 2.5, "tela_arena"); _divan(s, i, o * 9.2, -2.3, 0, 2.5, "tela_arena"); K.mesa_centro(P, o * 9.2, -0.2, z, 1.2, 0.7, mat="marmol", decor=False); K.conjunto(P, "resort_mesa_sala", o * 9.2, -0.2, z + 0.372, var="BD"[o > 0]); s.topa(o * 9.2 - 0.6, o * 9.2 + 0.6, -0.55, 0.15, z, z + 0.7)
        for q in (7.0, 11.4): _puf(s, i, o * q, -0.2, 0.32, v)
        s.pon(i, o * 5.2, -4.6, -gz, espejo_pie, 1.3, 2.4, dos=False); s.pon(i, o * 9.2, -4.9, 0, mesa, 1.9, 0.90, i, sx, piedra="marmol_rosa", **zap)
        # probadores amplios con su sala, y un espejo de cuerpo entero a cada lado
        _cabinas(s, i, o, o * 7.55, n=3, ancho=1.90, hondo=2.10, tela=v, mat="blanco_laca", forro="lino", tope=2.70); nube(P, min(o * 4.5, o * 13.3), max(o * 4.5, o * 13.3), -9.0, -4.2, zt, zona, baja=0.16, focos=[(o * x, y) for x in (5.6, 8.9, 12.2) for y in (-8.3, -6.6, -4.9)])
        _puf(s, i, o * 9.2, -7.3, 0.34, v); _puf(s, i, o * 6.6, -7.2, 0.28, "tela_coral"); _planta(s, i, o * 13.45, 1.95, 1.9, "BA"[o > 0]); _planta(s, i, o * 3.9, -10.95, 1.8, "C", r=0.26)
    # al fondo, frente a la ventana del mar: la caja de un lado y una banca para ver el agua
    _sofa(s, i, 0, -8.55, PI, 2.6, v, ("tela_arena", "tela_coral")); K.tapete(P, -2.4, 2.4, -10.8, -7.9, z); [_puf(s, i, o * 1.7, -10.2, 0.30, "tela_arena") for o in (-1, 1)]
    _caja_(s, i, -5.35, 0.1, IZ, 2.0, "marmol_rosa", 0.62)
    _atiende(P, i, (1.5, 6.25, G(150)), (8.0, -6.3, 0), (-8.0, -6.3, 0))
    _lugar(P, i, "pasarela0", "Espejos y pasarela", 0, 0.45, 0); _lugar(P, i, "tocadores", "Tocadores", 8.4, 4.2, 0); _lugar(P, i, "zapatos_f", "Zapatos de mujer", 11.6, -6.2, G(-65), "f"); _lugar(P, i, "zapatos_m", "Zapatos de hombre", -11.6, -6.2, G(65), "m")
    _lugar(P, i, "prob0", "Probadores", 7.6, -8.4, PI); _lugar(P, i, "mar0", "La ventana al mar", -3.0, -9.3, G(150)); _lugar(P, i, "caja0", "Caja", -3.6, -0.55, G(66))


def _piso1(s):
    """Ropa interior: piedra, nogal y terciopelo; repiseros de piso a techo, cajones abiertos y una sala para platicar. Aquí nada se prueba: ni probadores ni maniquíes ni espejos."""
    i = 1; P, z, zt, zona = _comun(s, i); ms, zs, v = {1: "f", -1: "m"}, (0.50, 0.90, 1.30, 1.70), "terciopelo_vino"
    for o in (1, -1):
        sx, gz = ms[o], DE if o > 0 else IZ; rp = dict(zs=zs, espalda=v, fondo=0.46, alto=2.72)
        for a, b, c, d in ((3.9, 8.1, 0.2, 6.9), (8.7, 13.2, 0.2, 6.9), (4.3, 8.1, -6.6, -0.4), (8.7, 13.2, -6.6, -0.4), (4.3, 13.2, -10.9, -7.2)): nube(P, min(o * a, o * b), max(o * a, o * b), c, d, zt, zona, mat="nogal", dibujo="duelas", focos=[(o * (a + (b - a) * q), c + (d - c) * k) for q in (0.25, 0.75) for k in (0.2, 0.5, 0.8)])
        for y, l in ((5.55, 3.0), (2.35, 3.0), (-8.9, 3.4)): s.pon(i, o * W, y, gz, repisas, l, i, sx, **rp)
        s.pon(i, o * W, -1.0, gz, perchero_muro, 3.3, i, sx, cabe="corto", doble=True, espalda=v, alto=2.72); s.pon(i, o * W, -4.75, gz, perchero_muro, 3.7, i, sx, cabe="corto", doble=True, espalda=v, alto=2.72)
        for x, l in ((5.7, 3.4), (9.9, 3.4)): s.pon(i, o * x, -FA, 0, repisas, l, i, sx, **rp)
        for x, y, q in ((6.25, 4.7, 1), (10.5, 4.7, 0), (6.25, 1.9, 0), (10.5, 1.9, 1), (10.5, -1.3, 0), (6.45, -1.4, 1), (6.45, -5.2, 0), (10.5, -4.4, 1)):
            s.pon(i, o * x, y, 0, cajonera, 2.1, 0.86, i, sx) if q else s.pon(i, o * x, y, 0, mesa, 2.1, 0.95, i, sx, piedra="marmol_rosa" if o > 0 else "marmol")
        K.tapete(P, min(o * 4.9, o * 11.9), max(o * 4.9, o * 11.9), 0.7, 5.9, z)
        for x in (4.15, 7.4, 10.6, 13.3): g = P.inicio(); _tablero(P, -0.55 if x < 13 else -0.40, 0.55 if x < 13 else 0.40, 0.5, 2.7, v); P.mueve_desde(g, (o * x, F, z), PI)
        for x in (5.75, 9.0, 12.1): g = P.inicio(); _tablero(P, -0.9, 0.9, 0.5, 2.7, "capitone", "laton"); P.mueve_desde(g, (o * x, F, z), PI)
        _sofa(s, i, o * 7.9, -8.35, PI, 2.2, v, ("tela_arena", "tela_coral")); _puf(s, i, o * 9.9, -8.1, 0.30, "tela_coral" if o > 0 else "tela_arena"); _planta(s, i, o * 13.4, -11.0, 1.5, "D"); _planta(s, i, o * 3.75, -10.9, 1.5, "C")
    # al centro, una sala redonda frente a la escalera y el mostrador
    nube_redonda(P, 0, 3.0, 2.6, zt, zona, mat="nogal", aros=2, focos=8); K.tapete(P, -2.3, 2.3, 1.0, 4.6, z, "moqueta"); _sofa(s, i, 0, 4.25, PI, 2.4, v, ("tela_arena", "tela_coral")); K.mesa_lateral(P, -1.60, 4.3, z, vestir="A"); s.topa(-1.80, -1.40, 4.1, 4.5, z, z + 0.7); _flores(s, i, 1.62, 4.3)
    [_puf(s, i, o * 0.85, 2.6, 0.32, "tela_coral" if o > 0 else "tela_arena") for o in (-1, 1)]; g = P.inicio(); _tablero(P, -3.0, 3.0, 0.4, 2.9, "nogal"); P.mueve_desde(g, (0, F, z), PI)
    _caja_(s, i, 0, 6.35, PI, 2.8, "marmol_verde", 0.62); K.lampara_mesa(P, 1.15, 6.4, z + 1.04, zona=zona, alto=0.42)
    # atrás, bajo la ventana: bolsas de regalo y perfumes
    s.pon(i, 0, -9.6, 0, vitrina_isla, 1.9, 0.75, que="joyas"); K.tapete(P, -2.2, 2.2, -11.0, -8.2, z, "moqueta"); [_planta(s, i, o * 2.5, -11.0, 1.4, "D") for o in (-1, 1)]
    for o in (-1, 1): K.lampara_colgante(P, o * 0.6, -9.6, zt, cuelga=1.15, r=0.20, mat="laton", zona=zona, ancla=o > 0)
    _atiende(P, i, (8.35, 3.3, G(-60)), (-8.35, 3.3, G(60)))
    _lugar(P, i, "intima_f", "Ropa interior de mujer", 8.4, 0.4, G(-60), "f"); _lugar(P, i, "intima_m", "Ropa interior de hombre", -8.4, 0.4, G(60), "m"); _lugar(P, i, "cajones", "Cajones de encaje", 4.3, 3.3, G(-60), "f"); _lugar(P, i, "regalos", "Perfumes y regalos", 1.9, -8.2, G(130)); _lugar(P, i, "caja1", "Caja", 2.9, 5.3, G(60))


def _piso2(s):
    """Casual, la entrada: aparadores con maniquíes, mujeres del lado +X y hombres del −X; la caja junto a la salida y los probadores al fondo."""
    i = 2; P, z, zt, zona = _comun(s, i)
    for o, sx in ((1, "f"), (-1, "m")):
        gz = DE if o > 0 else IZ
        for x in (4.2, 6.7, 9.2, 11.7): s.pon(i, o * x, 6.55, 0, pedestal, i, sx)
        s.pon(i, o * 3.3, 3.1 if o > 0 else 1.5, 0, pedestal, i, sx)
        for x, y, r in ((6.3, 3.6, 2.0), (11.0, 3.6, 2.0), (10.6, -2.2, 2.6), (6.3, -1.6, 1.5), (7.4, -7.4, 2.4), (11.6, -7.6, 1.6)): nube_redonda(P, o * x, y, r, zt, zona, aros=1, focos=8 if r > 1.7 else 5)
        # probadores y su sala: dos espejos grandes con aire enfrente
        _cabinas(s, i, o, o * 10.6, tela="tela_arena", forro="lino"); [s.pon(i, o * W, y, gz, espejo_pared, 1.35, 2.4) for y in (-7.05, -8.85)]; _divan(s, i, o * 9.0, -7.35, PI, 2.1, "tela_arena"); K.tapete(P, min(o * 7.4, o * 12.9), max(o * 7.4, o * 12.9), -9.5, -6.6, z); _puf(s, i, o * 7.35, -8.3, 0.28, "tela_coral"); _planta(s, i, o * 6.97, -10.9, 1.8, "C", r=0.24)
        s.pon(i, o * 5.25, -FA, 0, perchero_muro, 2.9, i, sx)
    # mujeres
    s.pon(i, W, 2.95, DE, repisas, 2.8, i, "f"); s.pon(i, W, -0.40, DE, perchero_muro, 3.6, i, "f", doble=True); s.pon(i, W, -4.12, DE, perchero_muro, 3.5, i, "f")
    for x, y, q in ((6.35, 4.2, 0), (10.45, 4.2, 1), (6.35, 1.9, 1), (10.45, 1.9, 0), (6.45, -0.4, 2), (10.45, -0.4, 1), (6.45, -2.7, 1), (10.45, -2.7, 2), (6.45, -5.0, 1), (10.45, -5.0, 1)):
        s.pon(i, x, y, 0, perchero_isla, 2.4, i, "f", **({} if q == 1 else dict(cabe="corto", z=1.45))) if q else s.pon(i, x, y, 0, mesa, 2.0, 0.95, i, "f")
    # caja, junto a la salida, con su trastienda; a espaldas de ella, repisas de hombre
    _caja_(s, i, -5.55, 4.0, IZ, 3.2); s.pon(i, -7.45, 4.0, IZ, trastienda, 3.4); s.pon(i, -7.45, 4.0, DE, repisas, 3.4, i, "m")
    for o in (-1, 1): K.lampara_colgante(P, -5.55, 4.0 + o * 0.85, zt, cuelga=1.30, r=0.16, mat="laton", zona=zona, ancla=o > 0)
    # hombres
    s.pon(i, -W, 2.95, IZ, repisas, 2.8, i, "m"); s.pon(i, -W, -0.40, IZ, perchero_muro, 3.6, i, "m", doble=True); s.pon(i, -W, -4.12, IZ, perchero_muro, 3.5, i, "m", doble=True)
    for x, y, q in ((-10.75, 4.2, 1), (-10.75, 1.9, 0), (-10.6, -0.4, 2), (-6.45, -0.4, 2), (-10.6, -2.7, 1), (-6.45, -2.7, 0), (-10.6, -5.0, 2), (-6.45, -5.0, 2)):
        s.pon(i, x, y, 0, perchero_isla, 2.2 if y > 1 else 2.4, i, "m", **({} if q == 1 else dict(cabe="corto", z=1.45)), base="laca_negra") if q else s.pon(i, x, y, 0, mesa, 1.9, 0.95, i, "m")
    # al centro: la mesa redonda que recibe, con flores, bajo su candil
    K.tapete(P, -1.9, 1.9, 0.9, 6.3, z); K.mesa_recibidor(P, 0, 3.5, z, r=0.80, C=None, var="A"); s.topa(-0.66, 0.66, 2.84, 4.16, z, z + 1.0); nube_redonda(P, 0, 3.5, 2.3, zt, zona, aros=1, focos=8, ancla=False); candil(P, 0, 3.5, zt - 0.18, zona, r=1.0, cae=0.55, gota=0.62)
    # atrás de la escalera, frente al mar: sala para quien espera
    _sofa(s, i, 0, -8.5, PI, 2.8, "lino"); K.tapete(P, -2.9, 2.9, -11.1, -7.9, z); [_sillon(s, i, o * 2.3, -9.9, o * G(70), "cuero_miel") for o in (-1, 1)]; K.mesa_centro(P, 0, -10.0, z, 1.1, 0.65, mat="marmol", decor=False); K.conjunto(P, "resort_mesa_sala", 0, -10.0, z + 0.372, var="A"); s.topa(-0.55, 0.55, -10.35, -9.65, z, z + 0.7)
    _atiende(P, i, (8.4, 3.05, G(-70)), (-8.5, -3.9, G(110)), (8.0, -6.2, PI))
    _lugar(P, i, "casual_f", "Ropa casual de mujer", 8.4, 0.75, G(-70), "f"); _lugar(P, i, "casual_m", "Ropa casual de hombre", -8.5, 0.75, G(110), "m"); _lugar(P, i, "aparador", "Aparadores", 4.4, 5.3, G(-65)); _lugar(P, i, "prob2", "Probadores", 10.9, -8.55, PI)
    _lugar(P, i, "espejos2", "Espejos", 11.9, -7.9, G(-90)); _lugar(P, i, "caja2", "Caja", -4.0, 2.4, G(45)); _lugar(P, i, "salida", "Salida y mapa de la isla", 1.35, 5.9, 0)


def _piso3(s):
    """Trajes de baño: madera clara, lino y turquesa; la terraza al frente, sobre la marquesina."""
    i = 3; P, z, zt, zona = _comun(s, i); cl = dict(mat="madera_clara", espalda="lino")
    for o, sx in ((1, "f"), (-1, "m")):
        gz = DE if o > 0 else IZ
        for x in (4.2, 6.7, 9.2, 11.7): s.pon(i, o * x, 6.45, 0, pedestal, i, sx, piedra="marmol")
        s.pon(i, o * 3.3, 3.4, 0, pedestal, i, sx, piedra="marmol")
        for a, b, c, d in ((4.0, 8.2, 0.3, 6.9), (8.8, 13.2, 0.3, 6.9), (4.3, 8.2, -6.2, -0.3), (8.8, 13.2, -6.2, -0.3), (4.3, 13.2, -9.5, -6.8)): nube(P, min(o * a, o * b), max(o * a, o * b), c, d, zt, zona, mat="madera_clara", dibujo="duelas", focos=[(o * (a + (b - a) * q), c + (d - c) * k) for q in (0.25, 0.75) for k in (0.2, 0.5, 0.8)])
        s.pon(i, o * W, 2.95, gz, repisas, 2.8, i, sx, **cl); s.pon(i, o * W, -0.40, gz, perchero_muro, 3.6, i, sx, doble=True, **cl); s.pon(i, o * W, -4.12, gz, perchero_muro, 3.5, i, sx, doble=True, **cl); s.pon(i, o * 5.25, -FA, 0, perchero_muro, 2.9, i, sx, doble=True, **cl)
        for x, y, q in ((6.35, 4.1, 1), (10.45, 4.1, 0), (6.35, 1.8, 0), (10.45, 1.8, 1), (6.45, -0.6, o > 0), (10.45, -0.6, o > 0), (6.45, -2.9, 0), (10.45, -2.9, 1), (6.45, -5.1, 1), (10.45, -5.1, 0)):
            s.pon(i, o * x, y, 0, perchero_isla, 2.4, i, sx, cabe="corto", z=1.45, base="travertino") if q else s.pon(i, o * x, y, 0, mesa, 2.0, 0.95, i, sx, piedra="travertino")
        K.tapete(P, min(o * 4.9, o * 11.9), max(o * 4.9, o * 11.9), 0.9, 5.0, z, mat="tapete_fibra")
        _cabinas(s, i, o, o * 10.6, tela="tela_turquesa", mat="madera_clara", forro="lino"); [s.pon(i, o * W, y, gz, espejo_pared, 1.35, 2.4, marco="teca") for y in (-7.05, -8.85)]; _divan(s, i, o * 9.0, -7.35, PI, 2.1, "tela_turquesa"); _puf(s, i, o * 7.35, -8.3, 0.28, "tela_turquesa"); _planta(s, i, o * 6.97, -10.9, 1.8, "C", "barro", 0.24); _planta(s, i, o * 13.4, 6.95, 2.1, "AB"[o > 0], "barro")
    _caja_(s, i, 0, 3.4, PI, 2.3, "travertino", 0.68)
    for x in (-0.65, 0.65): K.lampara_colgante(P, x, 3.4, zt, cuelga=1.25, r=0.28, mat="ratan", zona=zona, ancla=x > 0)
    # atrás, frente al mar: camastros, tabla y toallas
    K.tapete(P, -2.9, 2.9, -11.1, -7.9, z, "tapete_fibra"); _sofa(s, i, 0, -8.5, PI, 2.6, "tela_blanca", ("tela_turquesa", "tela_arena"), base="teca"); [_puf(s, i, o * 1.9, -10.1, 0.34, "tela_turquesa") for o in (-1, 1)]; K.mesa_centro(P, 0, -10.0, z, 1.1, 0.65, mat="teca", decor=False); K.conjunto(P, "resort_mesa_sala", 0, -10.0, z + 0.372, var="C"); s.topa(-0.55, 0.55, -10.35, -9.65, z, z + 0.7)
    K.conjunto(P, "villa_paddle", -13.35, -6.05, z, rz=IZ); K.conjunto(P, "villa_toallas", 3.3, 5.2, z, rz=PI, var="A"); s.topa(2.8, 3.8, 4.95, 5.45, z, z + 0.7)
    _atiende(P, i, (8.4, 2.95, G(-70)), (-8.5, -1.7, G(110)))
    _lugar(P, i, "bano_f", "Trajes de baño de mujer", 8.4, 0.6, G(-70), "f"); _lugar(P, i, "bano_m", "Trajes de baño de hombre", -8.4, 0.6, G(70), "m"); _lugar(P, i, "terraza", "Terraza al mar", 0, 6.1, 0); _lugar(P, i, "prob3", "Probadores", 10.9, -8.55, PI); _lugar(P, i, "espejos3", "Espejos", 11.9, -7.9, G(-90)); _lugar(P, i, "caja3", "Caja", -1.5, 1.6, G(-30))


def _piso4(s):
    """Fiesta: casetones, candil, bar de champaña, dos estrados con espejo triple y una sala al centro para quien espera."""
    i = 4; P, z, zt, zona = _comun(s, i); v = "terciopelo_vino"; ne = dict(mat="laca_negra", espalda="capitone", alto=2.80)
    for o, sx in ((1, "f"), (-1, "m")):
        gz = DE if o > 0 else IZ
        for x in (4.2, 6.7, 9.2, 11.7): s.pon(i, o * x, 6.45, 0, pedestal, i, sx, piedra="laca_negra")
        s.pon(i, o * 3.5, 5.0, 0, pedestal, i, sx, piedra="laca_negra")
        for a, b, c, d in ((4.1, 8.3, 0.2, 6.8), (8.9, 13.2, 0.2, 6.8), (4.3, 8.3, -6.2, -0.4), (8.9, 13.2, -6.2, -0.4)): nube(P, min(o * a, o * b), max(o * a, o * b), c, d, zt, zona, mat="interior", dibujo="casetones", focos=[(o * (a + (b - a) * q), c + (d - c) * k) for q in (0.167, 0.833) for k in (0.125, 0.5, 0.875)])
        s.pon(i, o * W, 2.95, gz, repisas, 2.8, i, sx, mat="laca_negra", espalda="capitone", alto=2.80, tapa="marmol"); s.pon(i, o * W, -0.40, gz, perchero_muro, 3.6, i, sx, doble=o < 0, **ne); s.pon(i, o * W, -4.12, gz, perchero_muro, 3.5, i, sx, doble=o < 0, **ne)
        # el estrado: tarima redonda frente al espejo de tres hojas
        xe = o * 6.25; s.pon(i, xe, -FA, 0, triple, 1.7, 2.9, 1.15); ye = -9.1; nube_redonda(P, xe, ye + 0.2, 1.9, zt, zona, aros=2, focos=8)
        P.cilindro(xe, ye, z, z + 0.14, 1.10, "laca_negra", seg=36); P.cilindro(xe, ye, z + 0.14, z + 0.155, 1.0, "moqueta", seg=36); _aro(P, xe, ye, z + 0.10, 1.11, "laton", 0.012, 0.03, 32, True); P.cilindro(xe, ye, z, z + 0.03, 1.115, "luz_cortesia", seg=32, tapas=False); s.C.cilindro(xe, ye, z, z + 0.15, 1.10, "teca", seg=18)
        _cabinas(s, i, o, o * 11.38, n=3, tela=v, mat="nogal", forro="tela_arena", tope=2.70); [s.pon(i, o * W, y, gz, espejo_pared, 1.35, 2.5) for y in (-7.05, -8.85)]; nube(P, min(o * 9.0, o * 13.3), max(o * 9.0, o * 13.3), -9.5, -6.8, zt, zona, mat="interior", focos=[(o * x, y) for x in (10.0, 12.3) for y in (-8.9, -7.4)])
        _divan(s, i, o * 9.6, -7.2, PI, 1.9, v); _planta(s, i, o * 3.85, -10.95, 1.9, "BC"[o > 0], r=0.26)
    # mujeres: cóctel
    for x, y, q in ((6.35, 4.1, 1), (10.45, 4.1, 1), (6.45, 1.7, 0), (10.45, 1.8, 1), (6.45, -0.7, 1), (10.45, -0.5, 2), (6.45, -3.0, 1), (10.45, -2.8, 1), (6.45, -5.3, 1), (10.45, -5.1, 0)):
        if q == 2: s.pon(i, x, y, 0, vitrina_isla, 1.7, 0.75, mat="laca_negra", que="bolsos")
        else: s.pon(i, x, y, 0, perchero_isla, 2.4, i, "f", base="laca_negra") if q else s.pon(i, x, y, 0, mesa, 1.9, 0.95, i, "f", piedra="marmol")
    # hombres: trajes
    _caja_(s, i, -6.35, 3.9, PI, 2.4, "laca_negra", 0.68)
    for x, y, q in ((-10.45, 4.1, 1), (-10.45, 1.8, 0), (-6.45, 1.4, 1), (-6.45, -0.9, 2), (-10.45, -0.5, 1), (-6.45, -3.1, 1), (-10.45, -2.8, 0), (-6.45, -5.3, 0), (-10.45, -5.1, 1)):
        if q == 2: s.pon(i, x, y, 0, vitrina_isla, 1.7, 0.75, mat="laca_negra", que="joyas")
        else: s.pon(i, x, y, 0, perchero_isla, 2.4, i, "m", base="laca_negra") if q else s.pon(i, x, y, 0, mesa, 1.9, 0.95, i, "m", piedra="marmol")
    # el salón: candil, sillones frente a frente y el bar de champaña junto al ventanal
    K.tapete(P, -2.3, 2.3, 1.0, 4.3, z); nube_redonda(P, 0, 2.7, 2.5, zt, zona, aros=2, focos=0, ancla=False); candil(s.D, 0, 2.7, zt - 0.18, zona, r=1.25, cae=0.62, gota=0.66)
    for o in (-1, 1): [_sillon(s, i, o * 1.55, y, o * PI / 2) for y in (2.05, 3.35)]
    K.mesa_centro(P, 0, 2.7, z, 0.7, 1.2, mat="marmol", decor=False); K.conjunto(P, "resort_mesa_sala", 0, 2.7, z + 0.372, rz=PI / 2, var="B"); s.topa(-0.35, 0.35, 2.1, 3.3, z, z + 0.7)
    K.barra_villa(P, 0, 5.95, z, rz=PI, largo=2.6, bancos=3, conj="villa_bar", var="A"); s.topa(-1.3, 1.3, 5.65, 6.25, z, z + 1.1); s.topa(-1.2, 1.2, 5.12, 5.58, z, z + 0.8); K.conjunto(P, "bienvenida_champana", -0.95, 5.95, z + 1.065, rz=PI)
    # atrás, frente al mar: la sala de los espejos de pie
    _sofa(s, i, 0, -8.5, PI, 2.4, v, ("tela_arena", "tela_coral")); K.tapete(P, -2.7, 2.7, -11.1, -7.9, z, "moqueta"); [_sillon(s, i, o * 1.9, -10.2, o * G(60)) for o in (-1, 1)]; _flores(s, i, 0, -10.9, "villa_jarron_piso")
    _atiende(P, i, (0, 6.85, PI), (8.4, 3.0, G(-70)), (-8.5, -4.3, G(110)))
    _lugar(P, i, "coctel", "Vestidos de cóctel", 8.45, 0.65, G(-70), "f"); _lugar(P, i, "sastres", "Trajes y esmóquines", -8.45, 0.65, G(110), "m"); _lugar(P, i, "estrado_f", "Espejo triple de mujer", 6.25, -7.45, PI, "f"); _lugar(P, i, "estrado_m", "Espejo triple de hombre", -6.25, -7.45, PI, "m")
    _lugar(P, i, "prob4", "Probadores", 11.4, -8.5, PI); _lugar(P, i, "champana", "Bar de champaña", 2.3, 4.4, G(45)); _lugar(P, i, "caja4", "Caja", -4.5, 2.5, G(45))


def _piso5(s):
    """El Salón de Noche: los vestidos largos en islas de gala, techo alto de casetones, el gran candil y la pasarela que acaba en el espejo de tres hojas. Aquí van los cortes noche_* de data/ropa.json."""
    i = 5; P, z, zt, zona = _comun(s, i); v = "terciopelo_vino"; ne = dict(mat="laca_negra", espalda="capitone", alto=3.0, seccion="noche")
    for l in ("x", "-x"): _marcos(P, i, [(l, -5.85, -2.40), (l, -2.20, 1.40), (l, 1.60, 4.35)], 3.30, 4.40); _marcos(P, i, [(l, -9.60, -6.20)], 2.85, 4.40)
    for l in (-1, 1): _marcos(P, i, [("-y", *sorted((l * 3.85, l * 6.70))), ("-y", *sorted((l * 7.0, l * 10.45))), ("-y", *sorted((l * 10.65, l * 13.80)))], 3.30, 4.40)
    P.caja(3.36, 4.30, -2.67, -1.73, TECHO - 0.03, TECHO, "laton", sin="Z"); P.caja(3.41, 4.25, -2.62, -1.78, TECHO - 0.036, TECHO, "plafon", sin="Z")      # la escotilla a la azotea, vista desde abajo
    for o in (1, -1):
        gz = DE if o > 0 else IZ
        for x in (4.2, 6.7, 9.2, 11.7): s.pon(i, o * x, 6.45, 0, pedestal, i, "f", piedra="laca_negra")
        s.pon(i, o * 1.75, 6.10, 0, pedestal, i, "f", piedra="laca_negra")
        for a, b, c, d in ((4.5, 8.3, 0.2, 6.8), (9.1, 13.2, 0.2, 6.8), (4.9, 8.3, -6.2, -0.4), (9.1, 13.2, -6.2, -0.4)): nube(P, min(o * a, o * b), max(o * a, o * b), c, d, zt, zona, mat="interior", dibujo="casetones", baja=0.34, focos=[(o * (a + (b - a) * q), c + (d - c) * k) for q in (0.167, 0.833) for k in (0.125, 0.5, 0.875)]); P.ancla("luz", o * (a + b) / 2, (c + d) / 2, z + 2.6, zona=zona, tipo="lampara")
        s.pon(i, o * W, 2.95, gz, repisas, 2.8, i, "f", mat="laca_negra", espalda="capitone", alto=3.0, tapa="marmol"); s.pon(i, o * W, -0.40, gz, perchero_muro, 3.6, i, "f", **ne); s.pon(i, o * W, -4.12, gz, perchero_muro, 3.5, i, "f", **ne); s.pon(i, o * 5.25, -FA, 0, perchero_muro, 2.9, i, "f", **ne)
        for x, y in ((6.45, 3.75), (10.45, 3.75), (6.5, 0.95), (10.45, 0.95), (6.5, -1.85), (10.45, -1.85), (6.5, -4.65), (10.45, -4.65)):
            if (o, x, y) == (-1, 6.45, 3.75): continue
            if (x, y) == (10.45, 0.95): s.pon(i, o * x, y, 0, vitrina_isla, 1.9, 0.80, mat="laca_negra", que="bolsos" if o > 0 else "joyas"); continue
            s.pon(i, o * x, y, 0, perchero_gala, 2.5, i, "f", "noche")
        K.tapete(P, min(o * 4.9, o * 12.0), max(o * 4.9, o * 12.0), -5.5, 4.7, z, "moqueta")
        _cabinas(s, i, o, o * 10.6, tela=v, mat="nogal", forro="tela_arena", tope=2.75); [s.pon(i, o * W, y, gz, espejo_pared, 1.40, 2.6) for y in (-7.05, -8.85)]; _divan(s, i, o * 9.0, -7.55, PI, 2.1, v); _puf(s, i, o * 7.2, -8.4, 0.28, "tela_arena"); nube(P, min(o * 4.6, o * 13.3), max(o * 4.6, o * 13.3), -9.5, -6.9, zt, zona, mat="interior", baja=0.34, focos=[(o * x, y) for x in (6.0, 9.0, 12.0) for y in (-8.9, -7.5)]); P.ancla("luz", o * 9.0, -8.2, z + 2.6, zona=zona, tipo="lampara")
        _sofa(s, i, o * 2.75, 3.0, o * PI / 2, 2.4, v, ("tela_arena", "tela_coral")); _flores(s, i, o * 2.75, 4.7)
    # la pasarela, su rotonda y el espejo; encima, el gran candil y el nombre del salón
    g = P.inicio(); c = s.C.inicio(); pasarela(P, s.C, i, 3.6, 1.7, "laca_negra"); P.mueve_desde(g, (0, 1.0, z), PI); s.C.mueve_desde(c, (0, 1.0, z), PI)
    P.cilindro(0, 5.0, z, z + 0.12, 1.15, "laca_negra", seg=36); P.cilindro(0, 5.0, z + 0.12, z + 0.128, 1.02, "moqueta", seg=36); _aro(P, 0, 5.0, z + 0.09, 1.16, "laton", 0.012, 0.03, 32, True); P.cilindro(0, 5.0, z, z + 0.03, 1.165, "luz_cortesia", seg=32, tapas=False); s.C.cilindro(0, 5.0, z, z + 0.12, 1.15, "teca", seg=18)
    s.pon(i, 0, F - 0.25, PI, triple, 1.9, 3.1, 0.95, 30); candil(s.D, 0, 3.0, TECHO, zona, r=1.9, cae=1.15, gota=1.15); nube_redonda(P, 0, 3.0, 2.7, zt, zona, baja=0.10, aros=3, focos=0, ancla=False); P.ancla("luz", 0, 2.6, z + 2.4, zona=zona, tipo="colgante")
    g = P.inicio(); rotulo(P, "SALÓN DE NOCHE", 0.24, TECHO - z - 3.05); P.mueve_desde(g, (0, 0.25, z + 3.05), PI)
    _caja_(s, i, -6.45, 3.75, PI, 2.4, "laca_negra", 0.68)
    # atrás, frente al mar: el piano de cola
    K.piano(P, 1.0, -9.75, z, rz=PI / 2); s.topa(-0.95, 1.45, -10.55, -8.95, z, z + 1.0); s.topa(1.45, 2.0, -10.1, -9.4, z, z + 0.7); [_planta(s, i, o * 2.95, -10.9, 2.2, "CB"[o > 0]) for o in (-1, 1)]
    _atiende(P, i, (1.0, 0.25, G(20)), (8.4, 2.35, G(-70)), (-8.5, -3.2, G(110)))
    _lugar(P, i, "noche", "Vestidos de noche", 4.4, -0.4, G(-90), "f"); _lugar(P, i, "gala", "Vestidos de gala", -4.4, -0.4, G(90), "f"); _lugar(P, i, "pasarela5", "Espejo triple y pasarela", 0, 0.35, 0, "f"); _lugar(P, i, "prob5", "Probadores", 10.9, -8.75, PI, "f"); _lugar(P, i, "espejos5", "Espejos", 11.9, -7.9, G(-90), "f"); _lugar(P, i, "bolsos", "Bolsos de noche", 10.45, 2.3, PI, "f"); _lugar(P, i, "caja5", "Caja", -4.6, 2.3, G(45))


def tienda_moda():
    """Origen al centro de la entrada, al nivel del mar; +Y ve al deck del Muelle de Bienvenida."""
    s = Obra(); _obra(s); _escalera(s); _elevador(s); _fachada(s)
    for f in (_piso0, _piso1, _piso2, _piso3, _piso4, _piso5): f(s)
    return [s.B, s.L, s.D, s.E, *s.F, s.C]


MODELOS = {"tienda_moda": tienda_moda}
BISEL = {}
