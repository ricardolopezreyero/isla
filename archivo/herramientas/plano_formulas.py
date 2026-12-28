# RLR · Isla La Encantada — Ricardo López Reyero
# ARCHIVO: las fórmulas con las que se repartió la isla la primera vez. Hoy manda data/mundo.json (una línea por edificio).
# Plano v3: dónde va cada edificio de la isla. 20 alas de hotel × 40 habitaciones = 800 habitaciones,
# 80 villas con alberca privada y Villa Horizonte en la península norte, más lobby, alberca principal,
# club de playa, spa, restaurante, marina, pista, staff y mirador del cráter.
# Todo determinista. Coordenadas de mapa (e, n) en metros; «mira» = hacia dónde ve el frente (θ desde el norte).
import numpy as np

import geo   # (mover a herramientas/estudio para correrlo)

_RLR = "Ricardo López Reyero"

HAB_POR_ALA = 40
ALAS = 20
VILLAS = 80


def r_costa(T, theta):
    """Radio donde la tierra toca el mar en la dirección θ (buscando desde fuera hacia dentro)."""
    for r in np.arange(1900.0, 900.0, -2.0):
        e, n = geo.pol(theta, r)
        if T._bil(T.D, e, n) > 0:
            return float(r)
    return 1500.0


def plano(T):
    """Devuelve la lista de piezas y aplica sus plataformas al terreno T."""
    P = []

    def pon(tipo, e, n, mira, r_in, r_out, jardin=0.0, h=None, sube=0.0, **kw):
        if h is None:
            h = max(float(T.alt(e, n)), 2.6) + sube
        h = T.plataforma(e, n, r_in, r_out, h=h, jardin=jardin)
        P.append(dict(tipo=tipo, e=float(e), n=float(n), h=float(h), mira=float(mira), **kw))
        return h

    # ── Hotel: 20 alas en dos arcos sobre la bahía sur ─────────────────────────────────────
    k = 0
    for fila, atras in ((0, 255.0), (1, 395.0)):
        for th in (150, 156, 162, 168, 174, 186, 192, 198, 204, 210):
            r = r_costa(T, th) - atras
            e, n = geo.pol(th, r)
            k += 1
            pon("ala", e, n, th, 36, 62, jardin=85, sube=1.0 + 4.5 * fila, nombre=f"Ala {k}", fila=fila)
    rc = r_costa(T, 180)
    e, n = geo.pol(180, rc - 330)
    pon("lobby", e, n, 180, 44, 70, jardin=95, sube=1.5)
    e, n = geo.pol(180, rc - 175)
    pon("alberca", e, n, 180, 52, 80, jardin=100, sube=0.4)
    e, n = geo.pol(180, rc - 70)
    pon("club_playa", e, n, 180, 16, 30, h=3.0)
    for i, th in enumerate((176.2, 183.8, 177.2)):
        e, n = geo.pol(th, rc - (300 if i < 2 else 262))
        pon("tienda", e, n, 180, 13, 24, jardin=40, nombre=("Orillas del Mar", "Joya del Océano", "Gabinete de La Encantada")[i])
    e, n = geo.pol(171.2, r_costa(T, 171.2) - 118)
    pon("suite", e, n, 171.2, 16, 28, jardin=50, sube=0.8)

    # ── Spa ───────────────────────────────────────────────────────────────────────────────
    rs = r_costa(T, 224)
    e, n = geo.pol(224, rs - 210)
    pon("spa", e, n, 224, 26, 44, jardin=75, sube=1.0)
    for i in range(8):
        th = 224 + (i - 3.5) * 2.1
        e, n = geo.pol(th, rs - 150 + 14 * (i % 2))
        pon("cabina_spa", e, n, th, 6, 12, jardin=22)

    # ── Restaurante principal (península oeste-suroeste) ──────────────────────────────────
    pon("restaurante", geo.REST[0], geo.REST[1], geo.TH_REST, 62, 96, h=9.0)

    # ── 80 villas ─────────────────────────────────────────────────────────────────────────
    filas = []
    filas += [(th, 120.0, 0) for th in np.linspace(264, 316, 18)]
    filas += [(th, 250.0, 1) for th in np.linspace(266, 314, 14)]
    filas += [(th, 380.0, 2) for th in np.linspace(264, 316, 16)]
    filas += [(th, 120.0, 0) for th in np.linspace(60, 90, 10)]
    filas += [(th, 250.0, 1) for th in np.linspace(62, 88, 8)]
    filas += [(th, 120.0, 0) for th in np.linspace(104, 126, 8)]
    filas += [(th, 250.0, 1) for th in np.linspace(106, 124, 6)]
    assert len(filas) == VILLAS, len(filas)
    for i, (th, atras, fila) in enumerate(filas):
        r = r_costa(T, th) - atras
        e, n = geo.pol(th, r)
        pon("villa", e, n, th, 21, 38, jardin=44, sube=1.2 + 3.0 * fila, nombre=f"Villa {i + 1}", variante=i % 3)

    # ── Villa Horizonte ───────────────────────────────────────────────────────────────────
    pon("horizonte", geo.HORIZONTE[0], geo.HORIZONTE[1] - 8, 0, 96, 138, h=15.0, jardin=150)

    # ── Marina ────────────────────────────────────────────────────────────────────────────
    rm = r_costa(T, 140)
    e, n = geo.pol(140, rm - 46)
    pon("club_nautico", e, n, 140, 20, 36, jardin=55, sube=0.6)
    P.append(dict(tipo="marina", e=float(geo.pol(140, rm)[0]), n=float(geo.pol(140, rm)[1]), h=0.0, mira=140.0, r=rm))

    # ── Pista aérea sobre el mar, al este ─────────────────────────────────────────────────
    rp = r_costa(T, 97)
    e0, n0 = geo.pol(97, rp - 30)
    P.append(dict(tipo="pista", e=2330.0, n=-380.0, h=3.2, mira=0.0, largo=1800.0, ancho=45.0, calzada=(float(e0), float(n0))))

    # ── Staff village (oculta detrás del volcán) ──────────────────────────────────────────
    for i in range(6):
        e, n = geo.pol(34 + (i % 3) * 3.4, 1130 + (i // 3) * 62)
        pon("staff", e, n, 34, 20, 34, jardin=0)

    # ── Mirador del cráter ────────────────────────────────────────────────────────────────
    e, n = geo.VOLCAN[0] + geo.pol(196, 153)[0], geo.VOLCAN[1] + geo.pol(196, 153)[1]
    pon("mirador", e, n, 196, 9, 16)

    # ── Caminos (polilíneas) ──────────────────────────────────────────────────────────────
    C = []

    def arco(a0, a1, atras, ancho, paso=1.5, nombre="", luz=True):
        pts = [geo.pol(th, r_costa(T, th) - atras) for th in np.arange(a0, a1 + 0.01, paso)]
        C.append(dict(nombre=nombre, pts=[(float(a), float(b)) for a, b in pts], ancho=ancho, luz=luz))

    arco(146, 214, 205, 5.0, nombre="Paseo del hotel")
    arco(148, 212, 353, 5.0, nombre="Calle de las alas")
    arco(100, 130, 185, 4.0, nombre="Villas sureste")
    arco(58, 92, 185, 4.0, nombre="Villas este")
    arco(262, 318, 185, 4.0, nombre="Villas oeste baja")
    arco(262, 318, 315, 4.0, nombre="Villas oeste alta")
    arco(214, 262, 240, 4.5, nombre="Paseo del spa")
    arco(130, 146, 150, 4.5, nombre="Paseo de la marina")
    # Ramales
    def recta(a, b, ancho, nombre, luz=True, tramos=40):
        pts = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in np.linspace(0, 1, tramos)]
        C.append(dict(nombre=nombre, pts=[(float(x), float(y)) for x, y in pts], ancho=ancho, luz=luz))

    def poli(puntos, ancho, nombre, luz=True, cada=6.0):
        pts = []
        for a, b in zip(puntos[:-1], puntos[1:]):
            n = max(2, int(np.hypot(b[0] - a[0], b[1] - a[1]) / cada))
            pts += [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in np.linspace(0, 1, n, endpoint=False)]
        pts.append(puntos[-1])
        C.append(dict(nombre=nombre, pts=[(float(x), float(y)) for x, y in pts], ancho=ancho, luz=luz))

    # El eje del resort: llegada → lobby → alberca (se rodea por ambos lados) → playa. Nada cruza un edificio.
    recta((0, -(rc - 410)), (0, -(rc - 353)), 6.0, "Llegada al lobby", tramos=10)
    recta((0, -(rc - 311)), (0, -(rc - 200)), 6.0, "Eje del lobby a la alberca", tramos=20)
    poli([(0, -(rc - 200)), (-43, -(rc - 200)), (-43, -(rc - 149)), (0, -(rc - 149)), (0, -(rc - 62))], 5.0, "Andador poniente de la alberca al hotel y la playa")
    poli([(0, -(rc - 200)), (43, -(rc - 200)), (43, -(rc - 149)), (0, -(rc - 149))], 5.0, "Andador oriente de la alberca del hotel")
    recta(geo.pol(geo.TH_REST, r_costa(T, geo.TH_REST) - 240), geo.pol(geo.TH_REST, 1919), 4.5, "Al restaurante")
    recta(geo.pol(0, r_costa(T, 0) - 330), (0, 2044), 5.0, "A Villa Horizonte")
    recta(geo.pol(318, r_costa(T, 318) - 315), geo.pol(0, r_costa(T, 0) - 330), 4.0, "Camino norte", luz=False, tramos=60)
    recta(geo.pol(92, r_costa(T, 92) - 185), geo.pol(100, r_costa(T, 100) - 185), 4.0, "Enlace este")
    # Calzada elevada sobre el mar hasta la terminal de la pista
    recta(geo.pol(97, rp - 185), (2330.0 - 22.5 - 60.0, -380.0), 7.0, "Calzada del aeropuerto", tramos=30)
    C[-1]["puente"] = 2.95
    return P, C
