# RLR · Isla La Encantada — Ricardo López Reyero
# Familia BUCEO: lo que hace falta para bajar al agua, a medida real: chaleco con su tanque y reguladores, traje, aletas, visor, lámpara y
# propulsor submarino, más las piezas de teca donde descansan. Sin marcas. Se arman en conjuntos/buceo.py.
#   <python> herramientas/objetos/fabrica_objetos.py --familia buceo
import math

from lib import curva, objeto

_RLR = "Ricardo López Reyero"
PI = math.pi
NEGRO, GRAFITO, HUESO, TURQ, ORO, TECA, TECA2 = "#17191b", "#2c3033", "#ece6d8", "#1f9aa0", "#d9b77a", "#b9824e", "#a06c3c"


def _tira(o, camino, ancho, grosor, mat, c=None):
    """Correa o cincho por un camino de puntos en el espacio: sección plana de `ancho` × `grosor`."""
    o.tubo(camino, ancho / 2, mat, 6, c, aplasta=grosor / ancho * 1.6, suave=50)


@objeto("buceo_chaleco", "Chaleco de buceo con tanque y reguladores", "buceo", medidas=(0.50, 0.42, 0.86), donde="rack de teca", max_tris=4800)
def buceo_chaleco(o):
    with o.en(0, -0.07, 0.03):                                            # tanque de aluminio, casquillo y válvula
        o.revolucion([(0.001, 0), (0.078, 0.004), (0.092, 0.03), (0.092, 0.50), (0.086, 0.555), (0.062, 0.605), (0.030, 0.632), (0.024, 0.655)], "satinado", 22,
                     [HUESO, HUESO, HUESO, HUESO, TURQ, TURQ, TURQ, TURQ])
        o.revolucion([(0.096, -0.03), (0.099, 0.0), (0.099, 0.055), (0.093, 0.06)], "mate", 22, NEGRO)
        for z in (0.17, 0.40):
            o.revolucion([(0.0925, z - 0.024), (0.0965, z - 0.022), (0.0965, z + 0.022), (0.0925, z + 0.024)], "textil", 22, NEGRO)
        with o.en(0, 0, 0.655):
            o.cilindro(0.017, 0.07, "acero_pulido", 12)
            with o.en(0, 0, 0.045, ry=90): o.cilindro(0.012, 0.06, "acero_pulido", 10)
            with o.en(0.06, 0, 0.045, ry=90): o.cilindro(0.021, 0.026, "mate", 12, NEGRO, bisel=0.004)
            with o.en(0, 0.045, 0.045, rx=90): o.cilindro(0.026, 0.06, "acero_pulido", 14, bisel=0.005)                    # primera etapa
    # chaleco: espaldar, bolsas laterales y hombros acolchados
    with o.en(0, 0.055, 0.10):
        o.mullido(0.30, 0.05, 0.50, "textil", GRAFITO, r=0.022, n=(4, 2, 5), infla=0.012, arruga=0.003)
    for s in (-1, 1):
        with o.en(s * 0.165, 0.095, 0.08, rz=s * -24):
            o.mullido(0.15, 0.115, 0.29, "textil", NEGRO, r=0.035, n=(3, 3, 4), infla=0.02, arruga=0.004, semilla=s + 2)
        with o.en(s * 0.17, 0.165, 0.12, rz=s * -24):
            o.mullido(0.12, 0.03, 0.15, "textil", TURQ, r=0.012, n=(3, 1, 3), infla=0.006)
            with o.en(0, 0.016, 0.135): o.caja(0.10, 0.004, 0.008, "satinado", ORO)
        o.tubo(curva([(s * 0.10, 0.05, 0.58), (s * 0.115, 0.075, 0.655), (s * 0.125, 0.14, 0.62), (s * 0.14, 0.175, 0.50), (s * 0.155, 0.16, 0.37)], 3), 0.030, "textil", 8, GRAFITO, aplasta=0.55)
        _tira(o, [(s * 0.135, 0.192, 0.50), (s * 0.147, 0.185, 0.43), (s * 0.155, 0.172, 0.36)], 0.028, 0.004, "textil", TURQ)
        with o.en(s * 0.142, 0.190, 0.455, rx=90): o.cilindro(0.012, 0.008, "acero_pulido", 8)
    with o.en(0, 0.17, 0.20): o.caja(0.20, 0.007, 0.038, "textil", NEGRO, r=0.003)
    with o.en(0, 0.178, 0.198): o.caja(0.05, 0.012, 0.045, "satinado", ORO, r=0.004)
    # mangueras y reguladores
    y0 = -0.02
    o.tubo(curva([(0.02, y0, 0.735), (0.14, 0.0, 0.77), (0.225, 0.09, 0.66), (0.20, 0.19, 0.52), (0.09, 0.215, 0.44)], 4), 0.0075, "mate", 7, NEGRO)
    o.tubo(curva([(-0.02, y0, 0.735), (-0.15, 0.0, 0.76), (-0.235, 0.09, 0.62), (-0.225, 0.18, 0.46), (-0.15, 0.225, 0.36)], 4), 0.0075, "mate", 7, "#d8b021")
    o.tubo(curva([(-0.03, y0, 0.72), (-0.17, -0.01, 0.70), (-0.245, 0.06, 0.50), (-0.24, 0.15, 0.30), (-0.17, 0.215, 0.19)], 4), 0.0062, "mate", 7, NEGRO)
    for x, z, c, t in ((0.075, 0.435, GRAFITO, TURQ), (-0.145, 0.345, "#d8b021", NEGRO)):
        with o.en(x, 0.215, z, rx=-90):                                    # segunda etapa: caja redonda, tapa y boquilla
            o.revolucion([(0.001, 0.034), (0.024, 0.033), (0.037, 0.022), (0.039, 0.006), (0.034, 0.0), (0.001, 0.0)][::-1], "satinado", 18, c)
            o.revolucion([(0.001, 0.036), (0.020, 0.0355), (0.0225, 0.031)][::-1], "satinado", 16, t)
        with o.en(x, 0.212, z - 0.026, rx=-68): o.caja(0.036, 0.022, 0.028, "mate", NEGRO, r=0.007)
        for s in (-1, 1):
            with o.en(x + s * 0.026, 0.215, z - 0.034, ry=s * 28): o.caja(0.022, 0.022, 0.022, "mate", NEGRO, r=0.006)
    with o.en(-0.165, 0.218, 0.125):                                       # consola: manómetro y profundidad
        o.caja(0.062, 0.028, 0.125, "mate", NEGRO, r=0.012)
        for z in (0.034, 0.092):
            with o.en(0, 0.0145, z, rx=-90):
                o.cilindro(0.024, 0.004, "acero_pulido", 16); o.cilindro(0.021, 0.0046, "mate", 16, HUESO)
            with o.en(0, 0.020, z, ry=38): o.caja(0.0022, 0.001, 0.016, "mate", "#c8281c")


@objeto("buceo_traje", "Traje de neopreno en su gancho", "buceo", medidas=(0.62, 0.15, 1.62), donde="barra de latón", max_tris=3200)
def buceo_traje(o, c1="#1b1f23", c2=TURQ):
    # cuelga: z = 0 es la barra; el cuerpo baja 1.6 m
    o.tubo(curva([(0, 0, -0.012), (0.018, 0, 0.012), (0, 0, 0.026), (-0.020, 0, 0.006), (0, 0, -0.045), (0, 0, -0.075)], 3), 0.0032, "laton", 6)
    o.tubo(curva([(-0.205, 0, -0.135), (-0.10, 0, -0.088), (0, 0, -0.072), (0.10, 0, -0.088), (0.205, 0, -0.135)], 3), 0.012, "madera_obj", 7, TECA)

    def forma(zs, cx, mat, c):                                             # tramo de cuerpo: (z, medio ancho, medio fondo, corrimiento x)
        o.rejilla(lambda u, v: _aro(zs, u, v, cx), 16, len(zs) * 2, mat, c, suave=80, cierra_u=True)
    torso = [(-0.085, 0.052, 0.040, 0), (-0.115, 0.075, 0.048, 0), (-0.150, 0.205, 0.058, 0), (-0.24, 0.215, 0.066, 0), (-0.42, 0.185, 0.066, 0), (-0.58, 0.170, 0.060, 0), (-0.74, 0.190, 0.062, 0), (-0.84, 0.185, 0.058, 0)]
    forma(torso, 0, "mate", c1)
    for s in (-1, 1):
        forma([(-0.80, 0.096, 0.056, 0), (-1.0, 0.086, 0.050, 0), (-1.2, 0.070, 0.042, 0), (-1.4, 0.058, 0.036, 0), (-1.60, 0.046, 0.030, 0)], s * 0.094, "mate", c1)
        forma([(-0.150, 0.048, 0.044, 0), (-0.25, 0.056, 0.044, s * 0.030), (-0.45, 0.047, 0.038, s * 0.050), (-0.65, 0.040, 0.034, s * 0.056), (-0.80, 0.034, 0.028, s * 0.058)], s * 0.198, "mate", c1)
        forma([(-0.27, 0.030, 0.0665, 0), (-0.42, 0.028, 0.0675, 0), (-0.58, 0.026, 0.0615, 0), (-0.78, 0.030, 0.0625, 0)], s * 0.142, "mate", c2)
        with o.en(s * 0.094, 0.040, -1.17): o.mullido(0.10, 0.016, 0.16, "mate", GRAFITO, r=0.007, n=(3, 1, 3), infla=0.004)
    o.tubo([(0, 0.052, -0.12), (0, 0.068, -0.24), (0, 0.069, -0.42), (0, 0.063, -0.60)], 0.004, "satinado", 5, ORO)


def _aro(zs, u, v, cx):
    q = v * (len(zs) - 1); i = min(len(zs) - 2, int(q)); f = q - i; f = f * f * (3 - 2 * f)
    z, a, b, d = (zs[i][k] * (1 - f) + zs[i + 1][k] * f for k in range(4)); t = u * 2 * PI
    return (cx + d + a * math.copysign(abs(math.cos(t)) ** 0.8, math.cos(t)), b * math.copysign(abs(math.sin(t)) ** 0.9, math.sin(t)), z)


@objeto("buceo_aletas", "Par de aletas", "buceo", medidas=(0.46, 0.15, 0.62), donde="repisa o rack", max_tris=1850)
def buceo_aletas(o, c=TURQ):
    # paradas, con la pala hacia arriba y el empeine al frente
    for s in (-1, 1):
        with o.en(s * 0.115, 0, 0, rz=s * 3):
            def pala(u, v):
                a = 0.062 + 0.045 * min(1, v * 1.5) - 0.010 * max(0, v - 0.8) * 5; x = (u * 2 - 1) * a
                return (x, -0.012 - 0.030 * v * v + 0.008 * abs(math.cos(u * 3 * PI)) * (0.3 + v), 0.20 + 0.42 * v - 0.020 * (1 - (u * 2 - 1) ** 2) * (v > 0.95) * -1)
            o.rejilla(pala, 10, 7, "satinado", c, suave=50)
            o.rejilla(lambda u, v: tuple(p + d for p, d in zip(pala(u, v), (0, -0.006, 0))), 10, 7, "satinado", c, suave=50, voltea=True)
            for q in (-1, 1):
                o.tubo([(q * 0.060, -0.012, 0.16), (q * 0.095, -0.018, 0.34), (q * 0.108, -0.035, 0.60)], [0.009, 0.007, 0.004], "mate", 6, NEGRO)
            with o.en(0, 0.018, 0.0): o.mullido(0.122, 0.095, 0.235, "mate", NEGRO, r=0.036, n=(3, 3, 4), infla=0.008)
            with o.en(0, 0.066, 0.11, rx=-8): o.mullido(0.075, 0.012, 0.10, "mate", GRAFITO, r=0.005, n=(2, 1, 2))
            _tira(o, [(-0.060, 0.0, 0.05), (-0.052, -0.045, 0.045), (0, -0.062, 0.042), (0.052, -0.045, 0.045), (0.060, 0.0, 0.05)], 0.022, 0.005, "mate", GRAFITO)


@objeto("buceo_visor", "Visor de cristal templado", "buceo", medidas=(0.19, 0.15, 0.115), donde="repisa", max_tris=1200)
def buceo_visor(o, c=TURQ):
    marco = [(math.copysign(abs(math.cos(t)) ** 0.62, math.cos(t)) * 0.082, 0.056 + math.copysign(abs(math.sin(t)) ** 0.75, math.sin(t)) * 0.040 - 0.020 * max(0, math.cos(t * 2 - PI)) ** 4 * (math.sin(t) < 0)) for t in [2 * PI * k / 28 for k in range(28)]]
    o.tubo([(x, 0.030 - 1.6 * x * x, z) for x, z in marco], 0.0068, "satinado", 7, c, cerrado=True)
    o.tubo([(x * 0.94, 0.012 - 1.6 * x * x, 0.056 + (z - 0.056) * 0.94) for x, z in marco], 0.012, "mate", 7, NEGRO, cerrado=True)
    o.malla([(0, 0.032, 0.056)] + [(x * 0.96, 0.031 - 1.6 * x * x, z) for x, z in marco], [(0, 1 + k, 1 + (k + 1) % 28) for k in range(28)], "vidrio_oscuro", None, 180)
    with o.en(0, 0.012, 0.020): o.mullido(0.030, 0.036, 0.040, "mate", NEGRO, r=0.012, n=(2, 2, 2))
    _tira(o, curva([(-0.084, 0.014, 0.060), (-0.078, -0.052, 0.050), (-0.03, -0.098, 0.036), (0.03, -0.098, 0.036), (0.078, -0.052, 0.050), (0.084, 0.014, 0.060)], 3), 0.022, 0.004, "mate", GRAFITO)


@objeto("buceo_lampara", "Lámpara de buceo", "buceo", medidas=(0.062, 0.19, 0.115), donde="repisa", max_tris=520)
def buceo_lampara(o):
    with o.en(0, -0.085, 0.031, rx=-90):
        o.revolucion([(0.001, 0), (0.020, 0.001), (0.0225, 0.008), (0.0225, 0.115), (0.031, 0.135), (0.031, 0.172), (0.028, 0.175)], "satinado", 18, [GRAFITO, GRAFITO, GRAFITO, GRAFITO, TURQ, TURQ, ORO])
        with o.en(0, 0, 0.170): o.cilindro(0.027, 0.003, "luz_pantalla", 16, "#fff2d8")
    o.tubo(curva([(0, -0.06, 0.050), (0, -0.055, 0.098), (0, -0.02, 0.108), (0, 0.028, 0.100), (0, 0.040, 0.055)], 3), 0.0085, "mate", 7, NEGRO)


@objeto("buceo_propulsor", "Propulsor submarino", "buceo", medidas=(0.52, 0.80, 0.30), donde="cuna de teca", max_tris=2600)
def buceo_propulsor(o):
    # nariz hacia +Y; el origen es el piso de la cuna y el eje va a 16 cm
    with o.en(0, -0.40, 0.17, rx=-90):
        o.revolucion([(0.062, 0.16), (0.098, 0.19), (0.112, 0.27), (0.115, 0.42), (0.108, 0.56), (0.088, 0.68), (0.058, 0.755), (0.026, 0.79), (0.001, 0.80)], "brillo", 26,
                     [NEGRO, HUESO, HUESO, HUESO, HUESO, TURQ, TURQ, TURQ, TURQ])
        o.revolucion([(0.1158, 0.36), (0.1175, 0.365), (0.1175, 0.385), (0.1158, 0.39)], "laton", 26)
        o.revolucion([(0.122, 0.005), (0.133, 0.0), (0.138, 0.02), (0.134, 0.13), (0.128, 0.135), (0.122, 0.13), (0.122, 0.005)], "satinado", 26, NEGRO)            # tobera
        o.revolucion([(0.001, 0.02), (0.020, 0.03), (0.030, 0.06), (0.045, 0.16), (0.001, 0.165)], "satinado", 14, GRAFITO)
        for k in range(6):                                                   # aletas de la tobera
            with o.en(0, 0, 0.055, rz=k * 60 + 30):
                with o.en(0.082, 0, 0): o.caja(0.098, 0.004, 0.075, "satinado", NEGRO)
        for k in range(4):                                                   # hélice
            with o.en(0, 0, 0.03, rz=k * 90):
                o.rejilla(lambda u, v: (0.022 + 0.092 * v, (u - 0.5) * (0.050 + 0.02 * math.sin(v * PI)) * math.cos(0.9 - 0.5 * v), (u - 0.5) * 0.055 * math.sin(0.9 - 0.5 * v) + 0.012), 3, 4, "acero_cepillado", None, suave=80)
    for s in (-1, 1):                                                        # manubrios envueltos con gatillo
        o.tubo(curva([(s * 0.09, 0.02, 0.20), (s * 0.17, -0.02, 0.235), (s * 0.225, -0.06, 0.25)], 3), 0.014, "acero_cepillado", 8)
        o.tubo(curva([(s * 0.225, -0.06, 0.25), (s * 0.238, -0.12, 0.248), (s * 0.236, -0.20, 0.236)], 2), 0.0185, "mate", 9, NEGRO)
        o.tubo([(s * 0.212, -0.085, 0.226), (s * 0.206, -0.115, 0.216)], 0.0065, "satinado", 6, ORO)
        with o.en(s * 0.115, 0.05, 0.09, ry=s * 28): o.caja(0.010, 0.20, 0.05, "satinado", NEGRO, r=0.004)
    with o.en(0, -0.02, 0.268):                                              # lomo con pantalla
        o.mullido(0.075, 0.20, 0.034, "satinado", GRAFITO, r=0.013, n=(2, 3, 1))
        with o.en(0, -0.062, 0.034, rx=14): o.caja(0.050, 0.052, 0.006, "vidrio_oscuro", None)
        with o.en(0, -0.050, 0.0405, rx=14): o.caja(0.034, 0.005, 0.001, "luz_pantalla", "#62e8d8")
        with o.en(0, -0.068, 0.0365, rx=14): o.caja(0.020, 0.012, 0.0025, "luz_pantalla", "#f4e2b4")
    with o.en(0, 0.335, 0.265, rx=-90):                                      # faro
        o.revolucion([(0.001, 0), (0.024, 0.002), (0.029, 0.02), (0.029, 0.055), (0.026, 0.058)], "satinado", 14, NEGRO)
        with o.en(0, 0, 0.054): o.cilindro(0.024, 0.003, "luz_pantalla", 14, "#fff2d8")


# ── Teca: rack, barra, repisas, cuna, tarima ──
def _viga(o, a, b, w, h, c=TECA):
    """Viga de sección w × h entre dos puntos."""
    o.tubo([a, b], w / 2 * 1.4142, "madera_obj", 4, c, aplasta=h / w, suave=20)


@objeto("buceo_rack", "Rack de teca para tres equipos", "buceo", medidas=(1.90, 0.46, 1.30), donde="tarima", max_tris=1100)
def buceo_rack(o):
    for s in (-1, 1):
        with o.en(s * 0.91, -0.17, 0): o.caja(0.07, 0.07, 1.30, "madera_obj", TECA2, r=0.006)
        with o.en(s * 0.91, 0.21, 0): o.caja(0.07, 0.07, 0.34, "madera_obj", TECA2, r=0.006)
        with o.en(s * 0.91, 0.02, 0.10): o.caja(0.05, 0.40, 0.07, "madera_obj", TECA2, r=0.005)
        with o.en(s * 0.91, -0.17, 1.30): o.caja(0.082, 0.082, 0.012, "laton")
    for z, y, dy in ((0.10, -0.17, 0.05), (0.60, -0.17, 0.05), (1.18, -0.17, 0.05), (0.24, 0.21, 0.045)):
        with o.en(0, y, z): o.caja(1.77, dy, 0.09, "madera_obj", TECA, r=0.006)
    for k in range(5):
        with o.en(0, -0.12 + k * 0.075, 0.165): o.caja(1.80, 0.064, 0.024, "madera_obj", (TECA, "#c08a55", "#b27a46")[k % 3], r=0.004)
    for x in (-0.60, 0, 0.60):
        _tira(o, [(x - 0.12, -0.14, 0.64), (x - 0.10, -0.02, 0.64), (x, 0.03, 0.64), (x + 0.10, -0.02, 0.64), (x + 0.12, -0.14, 0.64)], 0.04, 0.006, "cuero", "#6a4630")
        with o.en(x, -0.142, 1.205, rx=-90): o.cilindro(0.017, 0.05, "laton", 10, bisel=0.003)
        with o.en(x, -0.142, 1.255): o.caja(0.16, 0.006, 0.030, "laton")


@objeto("buceo_barra", "Barra de latón para trajes", "buceo", medidas=(1.90, 0.52, 1.92), donde="tarima", max_tris=700)
def buceo_barra(o):
    for s in (-1, 1):
        with o.en(s * 0.91, 0, 0): o.caja(0.07, 0.07, 1.92, "madera_obj", TECA2, r=0.006)
        with o.en(s * 0.91, 0, 0): o.caja(0.08, 0.52, 0.07, "madera_obj", TECA2, r=0.008)
        with o.en(s * 0.91, 0, 1.92): o.caja(0.082, 0.082, 0.012, "laton")
    with o.en(-0.90, 0, 1.80, ry=90): o.cilindro(0.016, 1.80, "laton", 12)
    with o.en(0, 0, 1.86): o.caja(1.77, 0.05, 0.05, "madera_obj", TECA, r=0.006)
    for k in range(4):
        with o.en(0, -0.12 + k * 0.08, 0.05): o.caja(1.77, 0.068, 0.022, "madera_obj", (TECA, "#c08a55")[k % 2], r=0.004)


@objeto("buceo_repisa", "Repisa de teca", "buceo", medidas=(1.60, 0.40, 1.24), donde="tarima", max_tris=760)
def buceo_repisa(o):
    for s in (-1, 1):
        for y in (-0.17, 0.17):
            with o.en(s * 0.77, y, 0): o.caja(0.055, 0.055, 1.24, "madera_obj", TECA2, r=0.006)
    for z in (0.12, 0.78, 1.12):
        for k in range(4):
            with o.en(0, -0.135 + k * 0.09, z): o.caja(1.55, 0.080, 0.024, "madera_obj", ("#c08a55", TECA, "#b27a46")[(k + int(z * 10)) % 3], r=0.004)
    with o.en(0, -0.185, 0.82): o.caja(1.50, 0.012, 0.05, "madera_obj", TECA2)


@objeto("buceo_cuna", "Cuna de teca para propulsor", "buceo", medidas=(0.42, 0.66, 0.60), donde="tarima", max_tris=420)
def buceo_cuna(o):
    for y in (-0.20, 0.20):
        for s in (-1, 1):
            _viga(o, (s * 0.18, y, 0.0), (s * 0.10, y, 0.56), 0.05, 0.05, TECA2)
        with o.en(0, y, 0.44): o.caja(0.24, 0.045, 0.06, "madera_obj", TECA, r=0.006)
        _tira(o, [(-0.125, y, 0.60), (-0.085, y, 0.525), (0, y, 0.50), (0.085, y, 0.525), (0.125, y, 0.60)], 0.05, 0.008, "cuero", "#6a4630")
    for s in (-1, 1):
        with o.en(s * 0.165, 0, 0.08): o.caja(0.04, 0.66, 0.05, "madera_obj", TECA, r=0.006)


@objeto("buceo_tarima", "Tarima de teca", "buceo", medidas=(6.4, 3.0, 0.16), donde="arena o roca", max_tris=1300)
def buceo_tarima(o):
    n = 21
    for k in range(n):
        with o.en(0, -1.5 + (k + 0.5) * 3.0 / n, 0.12): o.caja(6.4, 3.0 / n - 0.008, 0.04, "madera_obj", ("#b9824e", "#c08a55", "#ad7743", "#b57d4a")[(k * 7) % 4], r=0.004)
    for y in (-1.46, 1.46):
        with o.en(0, y, 0): o.caja(6.38, 0.06, 0.12, "madera_obj", TECA2)
    for x in (-3.16, 3.16):
        with o.en(x, 0, 0): o.caja(0.06, 2.9, 0.12, "madera_obj", TECA2)


@objeto("buceo_toldo", "Toldo de lino sobre postes de teca", "buceo", medidas=(6.7, 3.3, 2.95), donde="tarima de playa", max_tris=2300)
def buceo_toldo(o):
    for x in (-3.05, 3.05):
        for y in (-1.32, 1.32):
            with o.en(x, y, 0): o.caja(0.09, 0.09, 2.62 if y < 0 else 2.40, "madera_obj", TECA2, r=0.008)
            with o.en(x, y, 0.10): o.revolucion([(0.068, 0), (0.070, 0.01), (0.070, 0.05), (0.066, 0.055)], "laton", 8)
        _viga(o, (x, -1.60, 2.655), (x, 1.60, 2.40), 0.07, 0.09, TECA)
    for y, z in ((-1.32, 2.70), (1.32, 2.49)):
        with o.en(0, y, z - 0.05): o.caja(6.6, 0.07, 0.09, "madera_obj", TECA, r=0.008)
    alto = lambda x, y: 2.79 - (y + 1.6) * 0.080 - 0.055 * (0.5 - 0.5 * math.cos(x / 3.3 * 3 * PI)) - 0.02 * math.sin((y + 1.6) * 2)
    for v in (0, 1):
        o.rejilla(lambda u, w: (-3.3 + 6.6 * u, -1.62 + 3.24 * w, alto(-3.3 + 6.6 * u, -1.62 + 3.24 * w) - 0.006 * v), 30, 8, "textil", "#efe8da", suave=120, voltea=bool(v))
    o.rejilla(lambda u, w: (-3.3 + 6.6 * u, 1.62 + 0.012 * math.sin(u * 60), alto(-3.3 + 6.6 * u, 1.62) - 0.17 * w - 0.02 * abs(math.sin(u * 11 * PI)) * w), 44, 2, "textil", "#efe8da", suave=120)
    o.rejilla(lambda u, w: (-3.3 + 6.6 * u, 1.615 + 0.012 * math.sin(u * 60), alto(-3.3 + 6.6 * u, 1.62) - 0.17 * w - 0.02 * abs(math.sin(u * 11 * PI)) * w), 44, 2, "textil", "#efe8da", suave=120, voltea=True)


@objeto("buceo_farol", "Farol de latón de la tarima", "buceo", medidas=(0.20, 0.20, 0.42), donde="tarima", max_tris=420)
def buceo_farol(o):
    with o.en(0, 0, 0): o.caja(0.20, 0.20, 0.03, "laton", r=0.004)
    for x in (-0.085, 0.085):
        for y in (-0.085, 0.085):
            with o.en(x, y, 0.03): o.caja(0.012, 0.012, 0.26, "laton")
    with o.en(0, 0, 0.29): o.revolucion([(0.098, 0), (0.100, 0.012), (0.05, 0.075), (0.02, 0.09), (0.001, 0.092)], "laton", 4)
    o.tubo(curva([(-0.05, 0, 0.375), (0, 0, 0.42), (0.05, 0, 0.375)], 4), 0.005, "laton", 6)
    with o.en(0, 0, 0.03): o.cilindro(0.035, 0.12, "cera", 12, "#f4e8cf")
    with o.en(0, 0, 0.15): o.esfera(0.018, "luz_vela", 8, 6, sz=1.9)


@objeto("buceo_brazos", "Brazos con guantes de neopreno", "buceo", medidas=(0.85, 0.75, 0.33), donde="en los manubrios del propulsor", max_tris=3500)
def buceo_brazos(o):
    # en el mismo plano que buceo_propulsor: las manos cierran sobre sus manubrios (x ±0.237, z 0.24) y los codos salen hacia abajo y atrás
    GUANTE = "#3a4247"
    for s in (-1, 1):
        o.tubo(curva([(s * 0.36, -0.86, 0.065), (s * 0.335, -0.60, 0.115), (s * 0.290, -0.36, 0.185), (s * 0.254, -0.205, 0.240)], 4), [0.062, 0.060, 0.058, 0.056, 0.054, 0.051, 0.048, 0.045, 0.042, 0.039, 0.036, 0.035, 0.034][:13], "mate", 12, "#31383d", tapas=False)
        o.tubo([(s * 0.300, -0.385, 0.176), (s * 0.288, -0.352, 0.187)], 0.0465, "mate", 12, TURQ)                       # puño del traje
        with o.en(s * 0.252, -0.175, 0.243, rz=s * 5, rx=4): o.mullido(0.052, 0.115, 0.040, "mate", GUANTE, r=0.018, n=(3, 4, 2), infla=0.007)      # dorso
        for k in range(4):                                                    # cuatro dedos que abrazan el manubrio por fuera
            y, g = -0.128 - k * 0.0235, (0.0112, 0.0118, 0.0112, 0.0098)[k]
            o.tubo(curva([(s * 0.262, y, 0.272), (s * 0.240, y + 0.006, 0.2835), (s * 0.214, y + 0.006, 0.270), (s * 0.205, y + 0.004, 0.244), (s * 0.217, y, 0.222), (s * 0.236, y - 0.002, 0.215)], 3), g, "mate", 7, GUANTE)
            o.tubo([(s * 0.232, y + 0.006, 0.2852), (s * 0.219, y + 0.006, 0.2775)], g * 1.10, "mate", 7, GRAFITO)
        o.tubo(curva([(s * 0.262, -0.205, 0.250), (s * 0.236, -0.150, 0.272), (s * 0.224, -0.104, 0.268)], 3), [0.0165, 0.015, 0.014, 0.0135, 0.013, 0.0125, 0.0115], "mate", 7, GUANTE)      # pulgar
