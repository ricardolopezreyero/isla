# RLR · Isla La Encantada — Ricardo López Reyero
# El Muelle de Bienvenida (donde aparece quien entra por primera vez) y los mapas gigantes que llevan de un lado a otro de la isla.
#   muelle_llegada   deck redondo sobre el mar, frente a la marina: escalinata, espejos de agua, pérgola curva y un muelle que apunta al volcán
#   portal           el marco del mapa: la isla en relieve la pone la web (web/mundo/js/interfaz/capa_portales.js) sobre el ancla «portal»
# Dónde están: data/mundo.json (piezas «bienvenida» y «mapa_…»; el muelle trae su propio mapa). Cómo se rehacen: $PY herramientas/estudio/fabrica.py muelle_llegada portal
# El punto se midió: es desde donde se ven a la vez la cima, los siete yates, villas y toda la costa (docs/18, «La llegada»).
import math

import kit as K
from base import Pieza

_RLR = "Ricardo López Reyero"
G = math.radians
ALTO, R, LARGO = 7.25, 12.0, 100.0          # altura del deck · su radio · metros de su centro a la punta del muelle de la marina
AGUA, PASO = (9.0, 11.55), 1.25             # espejos de agua: de qué radio a qué radio · altura del muelle


def _pol(a, r):
    """Ángulo en grados desde el frente (+Y) hacia la derecha, y radio → x, y."""
    return r * math.sin(G(a)), r * math.cos(G(a))


def _gajo(P, r0, r1, a0, a1, z, mat, paso=5.0):
    """Pedazo de anillo que ve hacia arriba, del ángulo a0 al a1."""
    n = max(1, round((a1 - a0) / paso))
    for i in range(n):
        a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        p = [(*_pol(a, r1), z), (*_pol(a, r0), z), (*_pol(b, r0), z), (*_pol(b, r1), z)]
        P.quad(*p, mat) if r0 > 0.01 else P.quad(p[0], p[1], p[2], p[3], mat)


def _faja(P, r, a0, a1, z0, z1, mat, fuera=True, paso=5.0):
    """Pared curva de z0 a z1; `fuera` = se ve desde afuera del círculo."""
    n = max(1, round((a1 - a0) / paso)); co, ca = [], []
    for i in range(n + 1):
        x, y = _pol(a0 + (a1 - a0) * i / n, r); co += [(x, y, z0), (x, y, z1)]
    for i in range(n):
        q = (2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2); ca.append(q if fuera else q[::-1])
    P.malla(co, ca, mat, suave=True)


def _viga(P, r, ancho, z0, z1, a0, a1, mat, paso=5.0):
    """Viga curva de madera: arriba, abajo y sus dos costados."""
    _gajo(P, r - ancho / 2, r + ancho / 2, a0, a1, z1, mat, paso); _faja(P, r + ancho / 2, a0, a1, z0, z1, mat, True, paso); _faja(P, r - ancho / 2, a0, a1, z0, z1, mat, False, paso)
    n = max(1, round((a1 - a0) / paso))
    for i in range(n):
        a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        P.quad((*_pol(b, r + ancho / 2), z0), (*_pol(b, r - ancho / 2), z0), (*_pol(a, r - ancho / 2), z0), (*_pol(a, r + ancho / 2), z0), mat)
    for a, s in ((a0, 1), (a1, -1)):
        p, q = _pol(a, r - ancho / 2), _pol(a, r + ancho / 2); c = [(*p, z0), (*q, z0), (*q, z1), (*p, z1)]
        P.quad(*(c if s < 0 else c[::-1]), mat)


def _rosa(P, z, r):
    """Rosa de los vientos incrustada en el piso, donde se aparece: ocho puntas partidas en claro y oscuro."""
    for i in range(8):
        a, largo, w = i * 45.0, r if i % 2 == 0 else r * 0.62, 0.17 * r
        p, c = _pol(a, largo), (0, 0); iz, de = _pol(a - 22.5, w), _pol(a + 22.5, w); zz = z + (0.004 if i % 2 else 0.007)
        P.malla([(*c, zz), (*iz, zz), (*p, zz)], [(0, 2, 1)], "marmol", suave=False); P.malla([(*c, zz), (*p, zz), (*de, zz)], [(0, 2, 1)], "marmol_verde", suave=False)
    for r0, r1 in ((r * 0.70, r * 0.725), (r * 1.06, r * 1.12)):
        _gajo(P, r0, r1, 0, 360, z + 0.002, "laton", 7.5)


def _cristal(P, p, q):
    """Hoja de cristal entre dos orillas (x, y, abajo, arriba), por los dos lados: detiene a quien camina y no tapa la vista."""
    a, b, c, d = (p[0], p[1], p[2]), (q[0], q[1], q[2]), (q[0], q[1], q[3]), (p[0], p[1], p[3])
    P.quad(a, b, c, d, "vidrio_baranda"); P.quad(b, a, d, c, "vidrio_baranda")


def muelle_llegada():
    """Origen en el centro del deck, al nivel del mar; +Y mira a la marina y al volcán. Quien llega aparece sobre la rosa, a 5.5 m del centro hacia atrás."""
    B, D = Pieza("muelle_llegada__base"), Pieza("muelle_llegada__det"); z = ALTO; r0, r1 = AGUA
    # ── El cuerpo: losa de piedra, canto de travertino y pilotes ──
    B.cilindro(0, 0, z - 0.95, z - 0.45, R - 0.25, "piedra_muro", seg=48); _faja(B, R, 0, 360, z - 0.55, z, "travertino"); _faja(B, R - 0.02, 0, 360, z - 0.60, z - 0.55, "bronce_oscuro")
    for k in range(10):
        x, y = _pol(k * 36 + 18, R - 1.6); B.cilindro(x, y, -8, z - 0.9, 0.32, "piedra_oscura", seg=12)
    B.cilindro(0, 0, -8, z - 0.9, 0.55, "piedra_oscura", seg=14)
    # ── El piso: teca al centro, anillo de travertino y un filo de latón entre los dos ──
    _gajo(B, 0.0, 8.30, 0, 360, z, "deck", 7.5); _gajo(B, 8.30, 8.38, 0, 360, z, "laton"); _gajo(B, 8.38, r0, 0, 360, z, "travertino")
    F0, F1 = 19.5, 106.0                                                        # los espejos de agua: a cada lado de la escalinata
    for s in (1, -1):
        a0, a1 = (F0, F1) if s > 0 else (-F1, -F0)
        _gajo(B, r0, r1, a0, a1, z - 0.40, "mosaico"); _gajo(B, r0, r1 + 0.06, a0, a1, z - 0.035, "agua_alberca")
        _faja(B, r0, a0, a1, z - 0.40, z, "mosaico"); _faja(B, r1, a0, a1, z - 0.40, z - 0.05, "mosaico", False)
        _gajo(B, r1, R, a0, a1, z - 0.05, "piedra_oscura")                                                      # la orilla del borde infinito queda bajo el agua: el espejo se junta con el mar
        for a in (a0, a1):                                                                                      # testeros
            p, q = _pol(a, r0), _pol(a, r1); D.quad((*p, z - 0.40), (*q, z - 0.40), (*q, z), (*p, z), "mosaico"); D.quad((*q, z - 0.40), (*p, z - 0.40), (*p, z), (*q, z), "mosaico")
        for k in range(5):                                                                                      # luces sumergidas, a ras del fondo: encienden el piso y no el cielo
            a = a0 + (a1 - a0) * (k + 0.5) / 5; x, y = _pol(a, r0 + 0.012); D.panel(x, y, z - 0.34, z - 0.18, 0.34, "luz_alberca", rz=-G(a))
    _gajo(B, r0, R, -F0, F0, z, "travertino"); _gajo(B, r0, R, F1, 360 - F1, z, "travertino")
    g = D.inicio(); _rosa(D, 0, 1.55); D.mueve_desde(g, (0, -5.5, z), 0)
    # ── Baranda de cristal: atrás con pasamanos; al frente, sólo una hoja baja en el borde del agua, para que mande la vista ──
    for s in (1, -1):
        N = 14; L = [_pol(s * (F0 + (F1 - F0) * k / N), r1 - 0.02) for k in range(N + 1)]
        for p, q in zip(L, L[1:]): _cristal(B, (*p, z - 0.40, z + 0.62), (*q, z - 0.40, z + 0.62))
        _cristal(B, (s * 3.30, 11.50, z + 0.02, z + 0.95), (*L[0], z - 0.05, z + 0.62)); _cristal(B, (*L[-1], z - 0.05, z + 0.62), (*_pol(s * (F1 + 1), R - 0.12), z + 0.02, z + 1.02))
    V0, V1 = 108.75, 123.25                                                     # el vano por donde sale el puente a la tienda (tienda_moda.py: 3 m a 116°)
    for a, b in [(F1 + 1, V0)] + [(V1 + (359 - F1 - V1) * k / 19, V1 + (359 - F1 - V1) * (k + 1) / 19) for k in range(19)]:
        p, q = _pol(a, R - 0.12), _pol(b, R - 0.12)
        B.quad((*p, z + 0.02), (*q, z + 0.02), (*q, z + 1.02), (*p, z + 1.02), "vidrio_baranda"); B.quad((*q, z + 0.02), (*p, z + 0.02), (*p, z + 1.02), (*q, z + 1.02), "vidrio_baranda")
    for a, b in ((F1 + 1, V0), (V1, 359 - F1)): _viga(B, R - 0.12, 0.07, z + 1.02, z + 1.07, a, b, "teca")
    for a in (V0, V1): B.cilindro(*_pol(a, R - 0.12), z, z + 1.02, 0.022, "bronce_oscuro", seg=8)
    # ── Pérgola curva: nueve columnas, dos anillos, viguetas al centro y buganvilia que cuelga ──
    A0, A1, zp = 128.0, 232.0, z + 3.25
    for k in range(9):
        a = A0 + (A1 - A0) * k / 8; x, y = _pol(a, 10.55); g = B.inicio()
        B.caja(-0.13, 0.13, -0.13, 0.13, 0.30, 3.25, "teca", sin="zZ"); B.bloque(-0.20, 0.20, -0.20, 0.20, 0, 0.30, "travertino", r=0.015, sin="z"); B.caja(-0.14, 0.14, -0.14, 0.14, 0.30, 0.34, "bronce", sin="z"); B.mueve_desde(g, (x, y, z), -G(a))
    _viga(B, 10.55, 0.16, zp, zp + 0.24, A0 - 2.5, A1 + 2.5, "teca"); _viga(B, 7.55, 0.14, zp + 0.02, zp + 0.22, A0 - 2.5, A1 + 2.5, "teca")
    for k in range(9):
        a = A0 + (A1 - A0) * k / 8; g = B.inicio(); B.caja(-0.07, 0.07, 6.95, 11.15, zp + 0.22, zp + 0.42, "teca"); B.mueve_desde(g, (0, 0, 0), -G(a))
    for k in range(41):
        a = A0 - 1.5 + (A1 - A0 + 3) * k / 40; g = D.inicio(); D.caja(-0.025, 0.025, 7.05, 11.05, zp + 0.42, zp + 0.50, "teca", sin="z"); D.mueve_desde(g, (0, 0, 0), -G(a))
    for k in range(4):                                                                                          # las columnas de adentro: sólo cuatro, para no tapar
        a = A0 + (A1 - A0) * (k + (0.0 if k < 2 else 1.0)) / 4; x, y = _pol(a, 7.55); g = B.inicio(); B.caja(-0.10, 0.10, -0.10, 0.10, 0.26, 3.27, "teca", sin="zZ"); B.bloque(-0.16, 0.16, -0.16, 0.16, 0, 0.26, "travertino", r=0.015, sin="z"); B.mueve_desde(g, (x, y, z), -G(a))
    for k in range(8):                                                                                          # cortina de buganvilia por fuera, y matas encima
        a = A0 + (A1 - A0) * (k + 0.5) / 8; g = D.inicio(); w = 1.15; h = 0.95 + 0.35 * ((k * 37) % 10) / 10
        D.quad((-w, 11.02, zp + 0.52 - h), (w, 11.02, zp + 0.52 - h), (w, 11.02, zp + 0.52), (-w, 11.02, zp + 0.52), "enredadera", uv=[(0, 0), (1.3, 0), (1.3, 1), (0, 1)]); D.mueve_desde(g, (0, 0, 0), -G(a))
        for da, rr in ((-3.5, 10.4), (2.8, 9.7)):
            K.mata(D, *_pol(a + da, rr), zp + 0.40, 0.42, "flor_buganvilia" if (k + (da > 0)) % 3 else "hoja")
    for k in range(4):                                                                                          # campanas de bronce, bajo la pérgola
        a = A0 + (A1 - A0) * (k + 0.5) / 4; K.lampara_colgante(D, *_pol(a, 9.05), zp + 0.22, cuelga=0.85, r=0.24, zona="muelle")
    # ── Sombra: la bienvenida al centro y dos rincones para quedarse a ver ──
    K.mesa_centro(D, 0, -9.35, z, 1.9, 0.8, mat="teca", decor=False); K.conjunto(D, "resort_mesa_sala", -0.45, -9.35, z + 0.372); K.conjunto(D, "resort_mesa_sala", 0.55, -9.35, z + 0.372, rz=K.PI)
    for a in (146, 214):
        x, y = _pol(a, 9.15); K.daybed(D, x, y, z, rz=-G(a) + K.PI, largo=2.1, acento="tela_turquesa" if a < 180 else "tela_coral", vestir="A" if a < 180 else "B")
    x, y = _pol(86, 6.3); K.sala_exterior(D, x, y, z, rz=G(-28) + K.PI * 0, tela="tela_blanca", largo=2.4); K.brasero(D, *_pol(47, 7.55), z, r=0.42)
    # ── Verde y fuego ──
    for a, rr, q, h in ((104, 8.0, "A", 1.4), (136, 11.2, "B", 1.9), (242, 11.2, "D", 1.5), (248, 8.2, "B", 1.9)):
        K.maceta(D, *_pol(a, rr), z, r=0.34, alto=0.62, planta=q, h=h, mat="barro")
    for s in (-1, 1):
        K.antorcha(D, s * 3.35, 11.05, z, var="A"); K.linterna(D, s * 2.55, -6.9, z, alto=0.5)
    # ── Escalinata de 6 m de ancho: cuarenta peldaños con un descanso a la mitad ──
    n, hu, pe = 20, 0.34, 0.15; y0 = 11.62; w = 3.0
    K.escalones(B, -w, w, y0, z, n, 1, hu, pe, fondo=0.5); ym, zm = y0 + n * hu, z - n * pe
    B.caja(-w, w, ym - 0.01, ym + 2.4, zm - 0.6, zm, "travertino"); K.escalones(B, -w, w, ym + 2.4, zm, n, 1, hu, pe, fondo=0.5); y1 = ym + 2.4 + n * hu
    for s in (-1, 1):                                                                                           # alfardas de piedra con pasamanos de latón, y una jardinera en el descanso
        x = s * (w + 0.18)
        for ya, za in ((y0, z), (ym + 2.4, zm)):
            yb, zb = ya + n * hu, za - n * pe; c = [(x - 0.18, ya, za - 1.1), (x + 0.18, ya, za - 1.1), (x + 0.18, yb, zb - 1.1), (x - 0.18, yb, zb - 1.1)]
            B.malla(c + [(p[0], p[1], p[2] + 1.22) for p in c], [(4, 5, 6, 7), (0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "piedra_muro", suave=False)
            for t in (0.06, 0.5, 0.94): B.cilindro(x, ya + (yb - ya) * t, za + (zb - za) * t + 0.1, za + (zb - za) * t + 0.98, 0.022, "bronce_oscuro", seg=8)
            _cristal(B, (x, ya, za + 0.10, za + 0.95), (x, yb, zb + 0.10, zb + 0.95))
            g = B.inicio(); L = math.hypot(yb - ya, zb - za); K._tubo(B, 0, L, 0, 0, 0.032, "teca", seg=10); q = B.cierra(g); from mathutils import Matrix
            B.transforma(q, Matrix.Translation((x, ya, za + 0.98)) @ Matrix.Rotation(-math.atan2(za - zb, yb - ya), 4, 'X') @ Matrix.Rotation(K.PI / 2, 4, 'Z'))
        B.caja(x - 0.18, x + 0.18, ym, ym + 2.4, zm - 1.1, zm + 0.12, "piedra_muro"); _cristal(B, (x, ym, zm + 0.10, zm + 0.95), (x, ym + 2.4, zm + 0.10, zm + 0.95)); K.maceta(D, s * 2.45, ym + 1.2, zm, r=0.36, alto=0.6, planta="C", h=1.5, mat="ceramica")
        for ya in (ym + 0.4, y1 - 0.3): B.cilindro(s * 2.4, ya, -8, zm - 0.55 if ya < ym + 2 else PASO - 0.1, 0.26, "piedra_oscura", seg=10)
    # ── El muelle hasta la marina ──
    y2 = LARGO - 1.45; a = 1.9
    B.caja(-w, w, y1 - 0.01, y1 + 4.5, PASO - 0.3, PASO, "travertino"); B.caja(-a, a, y1 + 4.5, y2, PASO - 0.25, PASO, "deck"); B.caja(0.0, a, y2, y2 + 2.9, PASO - 0.25, PASO, "deck")
    for i in range(int((y2 - y1 - 4.5) // 8) + 1):
        y = y1 + 5.0 + i * 8
        for s in (-1, 1): B.cilindro(s * (a - 0.18), y, -8, PASO + 0.42, 0.16, "madera_oscura", seg=8); D.cilindro(s * (a - 0.18), y, PASO + 0.42, PASO + 0.45, 0.175, "laton", seg=8)
        K.luminaria(D, "bolardo", (a - 0.42) * (1 if i % 2 else -1), y + 4.0, PASO, zona="muelle")
    for s in (-1, 1):
        K.antorcha(D, s * 2.6, y1 + 4.0, PASO, var="A"); K.maceta(D, s * 2.45, y1 + 1.2, PASO, r=0.36, alto=0.6, planta="B", h=1.7, mat="ceramica")
        for y in (y1 + 14, y1 + 38): K.conjunto(D, "resort_salvavidas", s * (a - 0.1), y, PASO + 0.12, rz=-s * K.PI / 2)
    mapa(B, D, -6.68, 1.67, z, rz=-G(137), hondo=0.42, r=2.65)                                                        # el mapa gigante, a la izquierda de quien llega: junto a la vista, no enfrente
    return B, D


LADO, PIE = 4.6, 0.80          # el mapa: metros por lado · altura de su orilla de abajo


def mapa(B, D, x=0, y=0, z=0, rz=0.0, hondo=1.6, r=3.55):
    """El mapa gigante con su plataforma. (x, y, z) = su piso, al centro; rz = hacia donde ve. La isla va en el ancla «portal» (lado, incl)."""
    a = LADO / 2; m = 0.17; h = PIE + LADO; todo = B.inicio(), D.inicio()
    B.cilindro(0, 0.9, -hondo, 0.0, r, "piedra_muro", seg=36); B.cilindro(0, 0.9, 0.0, 0.10, r + 0.10, "travertino", seg=36)
    for r0, r1 in ((r - 0.37, r - 0.31), (1.02, 1.07)):
        g = D.inicio(); _gajo(D, r0, r1, 0, 360, 0, "laton", 7.5); D.mueve_desde(g, (0, 0.9 if r0 > 2 else r - 0.65, 0.103), 0)
    g, q = B.inicio(), D.inicio()                                                # todo el bastidor se recarga 5° hacia atrás
    B.caja(-a - 0.02, a + 0.02, -0.16, -0.05, PIE, h, "nogal")                                                   # la espalda
    for s in (-1, 1): B.bloque(s * (a + m / 2) - m / 2, s * (a + m / 2) + m / 2, -0.20, 0.14, PIE - m, h + m, "teca", r=0.02); D.bloque(s * a - 0.022, s * a + 0.022, 0.13, 0.155, PIE, h, "laton", r=0.004)
    for zz, s in ((PIE - m, 1), (h, -1)): B.bloque(-a - 0.01, a + 0.01, -0.20, 0.14, zz, zz + m, "teca", r=0.02); D.bloque(-a, a, 0.13, 0.155, zz + (m if s > 0 else 0) - 0.022, zz + (m if s > 0 else 0) + 0.022, "laton", r=0.004)
    B.bloque(-a - m - 0.12, a + m + 0.12, -0.26, 0.52, h + m, h + m + 0.10, "teca", r=0.02); K.repisa_luz(D, 0, 0.40, h + m, LADO + 0.1, rz=0.0, vuelo=0.10, mat="teca")    # cornisa con la luz escondida
    for i in (-1, 0, 1): K.luminaria(D, "oculta", i * 1.5, 0.45, h + m - 0.05, alto=h + m, dibuja=False, zona="muelle")
    D.ancla("portal", 0, 0.0, PIE + a, rz=0.0, lado=LADO, incl=5)
    B.mueve_desde(g, (0, 0, 0), 0, rx=G(5)); D.mueve_desde(q, (0, 0, 0), 0, rx=G(5))
    for s in (-1, 1):
        B.bloque(s * (a - 0.5) - 0.16, s * (a - 0.5) + 0.16, -0.62, 0.12, 0.10, PIE - m + 0.03, "piedra_oscura", r=0.02); D.bloque(s * (a - 0.5) - 0.05, s * (a - 0.5) + 0.05, -0.55, -0.45, 0.10, 2.6, "bronce_oscuro", r=0.01, rx=G(8), pivote=(s * (a - 0.5), -0.5, 0.1))
        K.maceta(D, s * (a + 0.62), 0.55, 0.10, r=0.30, alto=0.55, planta="B" if s > 0 else "C", h=1.5, mat="barro")
    B.mueve_desde(todo[0], (x, y, z), rz); D.mueve_desde(todo[1], (x, y, z), rz)


def portal():
    """Un mapa gigante suelto, para donde haga falta: origen en el piso, al centro; +Y = hacia donde ve."""
    B, D = Pieza("portal__base"), Pieza("portal__det"); mapa(B, D)
    return B, D


MODELOS = {"muelle_llegada": muelle_llegada, "portal": portal}
BISEL = {}
