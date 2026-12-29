# RLR · Isla La Encantada — Ricardo López Reyero
# Sala de la gente: figuras vestidas y sin rostro. No son nadie; por eso pueden ser cualquiera.
import numpy as np
from salas import obra
from taller import GIRA_LENTO, PENDULO, PI, bloque, bola, curva, esfera_fibo, gira, hacia, hoja, junta, lleva, placa, reparte, torno, tubo, unitario

_RLR = "Ricardo López Reyero"
V = lambda *a: np.array(a, float)


def persona(B, o, h, cadera, pecho, cabeza, brazos, piernas=(), falda=None, k=0.03, ancho=1.0, manga=1.0):
    """Una persona de alto h parada en o. Todo en fracciones de su alto: brazos y piernas son listas de (hombro, codo, mano) y
    (cadera, rodilla, pie); la falda, [(radio, altura)…] de la cintura al suelo. La ropa va holgada: se modela la tela, no el cuerpo."""
    o = V(*o); P = lambda q: o + V(*q) * h; c, p, t = P(cadera), P(pecho), P(cabeza)
    B.hueso(c, p, 0.088 * h * ancho, 0.100 * h * ancho, k=k * h); B.hueso(p, t + (p - t) * 0.25, 0.060 * h, 0.034 * h, k=0.07 * h)
    for (a, b, m) in brazos: B.hueso(p + (P(a) - p) * 0.55, P(a), 0.055 * h, 0.050 * h, k=0.05 * h); B.hueso(P(a), P(b), 0.047 * h * manga, 0.040 * h * manga, k=0.03 * h); B.hueso(P(b), P(m), 0.036 * h * manga, 0.026 * h, k=0.02 * h); B.elipse(P(m), 0.027 * h, k=0.015 * h)
    for (a, b, m) in piernas: r, t9 = P(b), P(b) + (P(m) - P(b)) * 0.72; B.hueso(P(a), r, 0.076 * h, 0.064 * h, k=0.05 * h); B.hueso(r, t9, 0.064 * h, 0.060 * h, k=0.025 * h); B.hueso(t9, P(m), 0.034 * h, 0.032 * h, k=0.004 * h); B.elipse(P(m) + V(0, -0.030, -0.010) * h, V(0.034, 0.066, 0.026) * h, k=0.02 * h)
    if piernas and not falda:                                                    # la camisa, suelta por fuera del pantalón, con su orilla
        e = unitario(p - c); f = c - e * 0.055 * h; B.hueso(f + e * 0.02 * h, p, 0.112 * h * ancho, 0.102 * h * ancho, k=0.02 * h); B.elipse(f, V(0.122, 0.116, 0.020) * h * ancho, hacia(e), k=0.012 * h)
    if falda: q = [(r, P((cadera[0], cadera[1], z))) for r, z in falda]; [B.hueso(q[i][1], q[i + 1][1], q[i][0] * h, q[i + 1][0] * h, k=0.02 * h) for i in range(len(q) - 1)]
    B.elipse(t, V(0.062, 0.070, 0.080) * h, k=0.012 * h); return t


@obra("pescador", "La red y el alba", "bronce", "G", 3.0, "Lanza la red como quien extiende un mantel.", "mar honor")
def pescador(D):
    B = D.masa((-0.52, 0.12), (-0.30, 0.30), (0, 0.98), 150)
    persona(B, (-0.22, 0, 0.03), 0.86, (-0.02, 0, 0.50), (0.05, 0, 0.735), (0.075, -0.005, 0.925), [((0.03, -0.12, 0.775), (0.16, -0.13, 0.80), (0.27, -0.09, 0.90)), ((0.03, 0.12, 0.775), (0.13, 0.17, 0.70), (0.26, 0.12, 0.735))], [((0.03, -0.055, 0.49), (0.12, -0.08, 0.27), (0.10, -0.09, 0.035)), ((-0.05, 0.055, 0.49), (-0.12, 0.08, 0.26), (-0.26, 0.09, 0.035))])
    D.talla(B, 4800)
    D.pon(torno([(0.145, 0), (0.140, 0.010), (0.075, 0.030), (0.062, 0.075), (0.040, 0.092), (0.002, 0.095)], D.n(28)), (-0.155, -0.004, 0.862), gira(0, 14))       # sombrero de palma
    cen, G = V(0.42, -0.02, 0.62), hacia(unitario(V(0.80, -0.35, 0.42))); R = 0.40; cae = lambda q: -0.11 * q ** 2 + 0.03 * np.cos(q * 9)
    def red(q, a): q, a = np.broadcast_arrays(np.asarray(q, float), np.asarray(a, float)); return cen + np.stack([R * q * np.cos(a), R * q * np.sin(a) * (1 + 0.05 * np.sin(3 * a)), cae(q) * R * 1.6 + 0.035 * np.sin(a * 6) * q ** 2], -1) @ G.T
    for i in range(18): q = reparte(D.n(9, 4), 0.05, 1); D.pon(tubo(red(q, q * 0 + 2 * PI * i / 18), 0.0036, 3, punta=False), liso=130)
    for q in (0.2, 0.36, 0.52, 0.68, 0.84, 1.0): a = np.arange(D.n(36, 14)) / D.n(36, 14) * 2 * PI; D.pon(tubo(red(a * 0 + q, a), 0.0036 if q < 1 else 0.0070, 3 if q < 1 else 5, cerrada=True), liso=130)
    for i in range(18): D.pon(bola(0.012, 6), red(1.0, 2 * PI * (i + 0.5) / 18))
    for m in (V(0.27, -0.09, 0.90), V(0.26, 0.12, 0.735)): D.pon(tubo(curva([V(-0.22, 0, 0.03) + m * 0.86, V(0.10, 0.02, 0.76), red(0.05, 3.0)], D.n(9)), 0.0060, 4))
    D.pon(torno([(0.22, 0), (0.22, 0.022), (0.18, 0.038), (0.02, 0.044)], D.n(30)), (-0.25, 0, 0))


@obra("tejedora", "La que teje la tarde", "terracota+cuerda", "M", 0.62, "Cada hilo es una tarde; cada tarde, un renglón.", "calma")
def tejedora(D):
    B = D.masa((-0.62, 0.20), (-0.36, 0.36), (0, 1.0), 140); B.elipse((-0.26, 0, 0.13), (0.30, 0.31, 0.17)); B.elipse((-0.12, 0, 0.12), (0.24, 0.27, 0.115), k=0.06); B.hueso((-0.30, 0, 0.25), (-0.27, 0, 0.58), 0.135, 0.120, k=0.10); B.hueso((-0.27, 0, 0.58), (-0.24, 0, 0.74), 0.062, 0.044, k=0.09); B.elipse((-0.225, 0, 0.835), (0.092, 0.085, 0.105), k=0.015); B.elipse((-0.335, 0, 0.84), (0.055, 0.058, 0.055), k=0.012)
    for s in (-1, 1): B.hueso((-0.27, s * 0.10, 0.60), (-0.22, s * 0.175, 0.60), 0.066, 0.062, k=0.05); B.cuerda([(-0.22, s * 0.175, 0.60), (-0.11, s * 0.225, 0.42), (0.03, s * 0.17, 0.40)], [0.060, 0.046, 0.030], k=0.03)
    
    B.forma(lambda X, Y, Z: (np.sqrt(((X + 0.27) / (0.085 + 0.24 * np.clip(0.745 - Z, 0, 1) ** 0.8)) ** 2 + (Y / (0.080 + 0.36 * np.clip(0.745 - Z, 0, 1) ** 0.75)) ** 2) - 1) * 0.10, (-0.52, -0.30, 0.42), (-0.02, 0.30, 0.735), k=0.05)      # el huipil
    B.graba(lambda X, Y, Z: -0.004 * (np.abs(((Z - 0.42) % 0.075) - 0.0375) < 0.006) * (Z > 0.42) * (Z < 0.68) * (X < 0.02)); B.cuerda(curva([(-0.38, 0.05, 0.82), (-0.42, 0.045, 0.66), (-0.42, 0.03, 0.48)], 12), 0.026, k=0.004); B.graba(lambda X, Y, Z: 0.006 * np.sin(np.arctan2(Y, X + 0.26) * 26) * (Z < 0.24)); B.piso(); D.talla(B, 5000)
    a, b = V(-0.13, 0, 0.36), V(0.46, 0, 0.76); D.pon(tubo([(0.50, 0, 0), (0.49, 0, 0.45), (0.475, 0, 0.86)], [0.034, 0.030, 0.024], D.n(9, 5))); D.pon(torno([(0.13, 0), (0.13, 0.025), (0.04, 0.045)], D.n(22)), (0.50, 0, 0))
    for q, w in ((a, 0.205), (a * 0.62 + b * 0.38, 0.215), (b, 0.195)): D.pon(tubo([q - (0, w, 0), q, q + (0, w, 0)], 0.0145, D.n(7, 4)))
    for y in reparte(D.n(22, 11), -0.160, 0.160): m = (a * 0.62 + b * 0.38); D.pon(tubo([m + (0, y, 0), m * 0.4 + b * 0.6 + (0, y * 0.95, 0.010 * (1 if int(round(y * 1e4)) % 2 else -1)), b + (0, y * 0.90, 0)], 0.0030, 3, punta=False), ac=1, liso=130)
    D.pon(hoja(lambda u, v: (a[0] + (b - a)[0] * 0.38 * u, 0.165 * (v - 0.5) * 2, a[2] + (b - a)[2] * 0.38 * u - 0.012 * np.sin(PI * u) + 0.0035 * np.cos(u * 44)), D.n(42, 6), 4, 0.010), ac=1); D.pon(tubo(curva([a + (0, -0.2, 0), (-0.36, -0.15, 0.40), (-0.42, 0, 0.40), (-0.36, 0.15, 0.40), a + (0, 0.2, 0)], D.n(18)), 0.012, 4), ac=1)


@obra("flautista", "Una canción en voz baja", "barro_negro", "M", 0.70, "Se oye mejor si uno se queda quieto.", "noche calma")
def flautista(D):
    B = D.masa((-0.36, 0.36), (-0.42, 0.30), (0, 1.0), 140); B.hueso((0, 0.08, 0.0), (0, 0.08, 0.25), 0.185, 0.165); B.graba(lambda X, Y, Z: 0.008 * np.sin(np.arctan2(Y - 0.08, X) * 13 + 2 * np.sin(Z * 9)) * (Z < 0.26))
    B.hueso((0, 0.08, 0.36), (0, 0.02, 0.62), 0.130, 0.118, k=0.05); B.hueso((0, 0.02, 0.64), (0.0, -0.025, 0.77), 0.060, 0.045, k=0.08); B.elipse((0.0, -0.045, 0.865), (0.080, 0.092, 0.103), gira(16), k=0.015)
    for s in (-1, 1): B.hueso((s * 0.075, 0.03, 0.33), (s * 0.135, -0.24, 0.33), 0.092, 0.075, k=0.07); B.hueso((s * 0.135, -0.24, 0.33), (s * 0.095, -0.20, 0.05), 0.070, 0.055, k=0.03); B.elipse((s * 0.10, -0.25, 0.035), (0.045, 0.090, 0.035), k=0.02)
    B.hueso((-0.115, 0.02, 0.64), (-0.19, -0.05, 0.52), 0.064, 0.055, k=0.05); B.hueso((-0.19, -0.05, 0.52), (-0.055, -0.20, 0.665), 0.052, 0.034, k=0.03); B.hueso((0.115, 0.02, 0.64), (0.22, -0.06, 0.55), 0.064, 0.055, k=0.05); B.hueso((0.22, -0.06, 0.55), (0.105, -0.235, 0.60), 0.052, 0.034, k=0.03)
    B.forma(lambda X, Y, Z: (np.sqrt((X / (0.10 + 0.62 * np.clip(0.735 - Z, 0, 1) ** 0.9)) ** 2 + ((Y - 0.035) / (0.085 + 0.42 * np.clip(0.735 - Z, 0, 1) ** 0.9)) ** 2) - 1) * 0.09 + 0.006 * np.cos(np.arctan2(Y, X) * 9), (-0.30, -0.20, 0.47), (0.30, 0.26, 0.735), k=0.012)      # el jorongo
    B.forma(lambda X, Y, Z: np.minimum(np.abs(Z - 0.515), np.abs(Z - 0.535)) - 0.003, (-0.32, -0.22, 0.50), (0.32, 0.28, 0.55), k=0.006, quita=True); B.piso(); D.talla(B, 6200); d = unitario(V(0.24, -0.20, -0.115)); p = V(-0.03, -0.125, 0.815)
    D.pon(tubo([p, p + d * 0.24, p + d * 0.46], [0.019, 0.021, 0.026], D.n(12, 5))); [D.pon(torno([(0.012, 0), (0.007, 0.006), (0.001, 0.002)], D.n(8, 5)), p + d * (0.16 + 0.04 * i) + unitario(V(0.3, -0.75, 0.75)) * 0.019, hacia((0.3, -0.75, 0.75))) for i in range(6)]


@obra("ronda", "Ronda", "bronce", "M", 0.52, "Siete niños y ningún último lugar. Gira cuando hay brisa.", "juego")
def ronda(D):
    n = 7; R = 0.62; r = D.r
    for i in range(n):
        a = 2 * PI * i / n; o = V(R * np.cos(a), R * np.sin(a), 0.10 + 0.035 * np.sin(3 * a)); al = 0.70 + 0.10 * r.random(); lad = 0.10 * np.sin(2.1 * i); G = gira(0, 0, np.degrees(a) + 90) @ gira(0, 8 * np.sin(2.1 * i)); nina = i % 2 == 0; pon = lambda m, en: D.pon(m, o + G @ (V(*en) * al), G, al, mv=GIRA_LENTO)
        pon(torno([(0.16, 0.20), (0.165, 0.215), (0.125, 0.34), (0.080, 0.50), (0.085, 0.62), (0.050, 0.695), (0.025, 0.74)] if nina else [(0.105, 0.22), (0.110, 0.235), (0.092, 0.42), (0.092, 0.62), (0.050, 0.695), (0.025, 0.74)], D.n(16, 6), (lambda R_, Z, q: (R_ * (1 + 0.10 * np.cos(q * 7) * np.clip((0.42 - Z) * 5, 0, 1)), Z)) if nina else None), (0, 0, 0)); pon(bola(0.098, D.n(14, 7), 1.05), (0, 0, 0.845))
        if nina: [pon(bola(0.034, D.n(7, 5)), (s * 0.105, 0.03, 0.87)) for s in (-1, 1)]
        else: pon(torno([(0.150, 0), (0.145, 0.010), (0.080, 0.018), (0.070, 0.055), (0.002, 0.075)], D.n(14, 7)), (0, 0, 0.90))
        for s in (-1, 1): alza = 0.05 if (s > 0) == (i % 2 == 0) else 0; pon(tubo([(s * 0.050, 0, 0.26), (s * 0.055, -0.03 - alza, 0.13 + alza), (s * 0.055, 0.02 + alza, 0.0 + alza)], [0.036, 0.030, 0.026], D.n(7, 4)), (0, 0, 0)); pon(bola(0.036, 6, 0.7), (s * 0.055, -0.015 + alza, alza))
        b = a + 2 * PI / n; m0, m1 = o + G @ V(0.085, 0, 0.60 * 1.0) * 0.98 * al, None; sig = V(R * np.cos(b), R * np.sin(b), 0.10 + 0.035 * np.sin(3 * b)); G2 = gira(0, 0, np.degrees(b) + 90) @ gira(0, 8 * np.sin(2.1 * (i + 1))); m1 = sig + G2 @ V(-0.085, 0, 0.60) * 0.74; medio = (m0 + m1) / 2 * V(1.05, 1.05, 1) + (0, 0, 0.055)
        D.pon(tubo(curva([m0, (m0 + medio) / 2 - (0, 0, 0.012), medio, (m1 + medio) / 2 - (0, 0, 0.012), m1], D.n(11, 5)), 0.024, D.n(7, 4)), mv=GIRA_LENTO); D.pon(bola(0.032, 6), medio, mv=GIRA_LENTO)
    D.pon(torno([(0.80, 0.045), (0.80, 0.070), (0.76, 0.080), (0.46, 0.080), (0.44, 0.070), (0.44, 0.045)], D.n(48, 18)), mv=GIRA_LENTO); D.pon(torno([(0.66, 0), (0.66, 0.040), (0.60, 0.048)], D.n(40, 16)))
    for i in range(3): a = 2 * PI * i / 3; D.pon(tubo([(0, 0, 0.055), (0.24 * np.cos(a), 0.24 * np.sin(a), 0.060), (0.46 * np.cos(a), 0.46 * np.sin(a), 0.060)], 0.017, 4), mv=GIRA_LENTO)


@obra("familia", "Retrato de familia", "travertino", "G", 2.3, "El río los redondeó; la isla los juntó.", "llegada")
def familia(D):
    B = D.masa((-0.62, 0.62), (-0.30, 0.34), (0, 1.02), 170)
    for x, y, h, g, lad in ((-0.24, 0.07, 0.98, 0.165, 3), (0.07, 0.10, 0.86, 0.170, -5), (0.33, -0.01, 0.62, 0.125, -7), (-0.45, -0.07, 0.45, 0.110, 8), (0.09, -0.15, 0.35, 0.098, 2)):
        G = gira(0, lad, 0); o = V(x, y, 0); d = G @ V(0, 0, 1); B.elipse(o + d * h * 0.36, (g, g * 0.86, h * 0.40), G, k=0.008); B.hueso(o + (0, 0, 0.0), o + d * h * 0.30, g * 1.02, g * 0.92, k=0.05); r = 0.52 * g * (1.25 if h < 0.5 else 1.0); B.elipse(o + d * (h * 0.76 + r * 1.05), (r, r * 0.92, r * 1.14), G, k=0.006)
        B.forma(lambda X, Y, Z, o=o, h=h, g=g: np.abs((Z - h * 0.60) + 0.75 * np.abs(X - o[0]) * (1 if h > 0.5 else 0.4) + 0.02 * np.sin((X - o[0]) * 20)) - 0.0065, (x - g * 1.2, y - g, h * 0.3), (x + g * 1.2, y + g * 0.2, h * 0.72), k=0.008, quita=True) if D.cerca else None
    B.piso(); D.talla(B, 7600)


@obra("cargadora", "El agua viene cantando", "barro_claro", "G", 2.9, "Trae el río en la cabeza y no derrama ni una gota.", "agua honor")
def cargadora(D):
    B = D.masa((-0.30, 0.30), (-0.28, 0.28), (0, 1.02), 170); o = V(0, 0, 0)
    pf = [(0.175, 0.0), (0.150, 0.14), (0.115, 0.34), (0.088, 0.44), (0.066, 0.50), (0.076, 0.57), (0.070, 0.62)]; z = np.array([q[1] for q in pf]); eje = lambda h: 0.030 * np.sin(h * 5.5); [B.hueso((eje(b[1]) * 1, 0, a[1] + 0), (eje(b[1]), 0, b[1]), a[0], b[0], k=0.03) for a, b in zip(pf[:-1], pf[1:])]
    B.graba(lambda X, Y, Z: (0.012 * np.sin(np.arctan2(Y, X) * 11 + 5 * Z) + 0.005 * np.sin(np.arctan2(Y, X) * 23 - 8 * Z)) * np.clip((0.44 - Z) * 4, 0, 1)); B.hueso((0, 0, 0.62), (0, 0, 0.69), 0.032, 0.026, k=0.05); B.elipse((0, -0.004, 0.735), (0.046, 0.052, 0.060), k=0.008); B.elipse((0, 0.035, 0.745), (0.047, 0.040, 0.052), k=0.012)
    B.cuerda([(0.065, 0, 0.605), (0.175, 0.0, 0.675), (0.115, -0.01, 0.845)], [0.034, 0.027, 0.018], k=0.02); B.cuerda([(-0.065, 0, 0.605), (-0.135, -0.02, 0.49), (-0.085, -0.075, 0.42)], [0.034, 0.028, 0.019], k=0.02); B.cuerda(curva([(-0.02, -0.09, 0.60), (0.09, -0.05, 0.50), (0.10, 0.06, 0.40), (0.07, 0.10, 0.26)], 14), np.linspace(0.028, 0.044, 14), k=0.03)
    B.piso(); D.talla(B, 5600)
    D.pon(torno([(0.050, 0.785), (0.052, 0.800), (0.040, 0.812)], D.n(20))); D.pon(torno([(0.030, 0.805), (0.075, 0.830), (0.108, 0.875), (0.112, 0.915), (0.088, 0.955), (0.048, 0.975), (0.044, 0.990), (0.066, 1.010), (0.058, 1.012), (0.036, 0.990), (0.036, 0.965), (0.004, 0.955)], D.n(32), lambda R, Z, a: (R * (1 + 0.012 * np.cos(a * 16) * (np.abs(Z - 0.90) < 0.03)), Z)))


@obra("lectora", "Capítulo doce", "marmol", "M", 0.68, "No la interrumpas: está por saber quién fue.", "calma")
def lectora(D):
    B = D.masa((-0.34, 0.34), (-0.46, 0.34), (0, 1.0), 150); B.caja((0, 0.10, 0.14), (0.27, 0.17, 0.14), redondo=0.015); B.hueso((0, 0.08, 0.37), (0, 0.03, 0.62), 0.125, 0.112, k=0.03); B.hueso((0, 0.02, 0.64), (0, -0.035, 0.77), 0.056, 0.042, k=0.08); B.elipse((0, -0.065, 0.865), (0.078, 0.092, 0.100), gira(28), k=0.012); B.elipse((0, 0.02, 0.905), (0.060, 0.058, 0.058), k=0.02)
    B.hueso((0, 0.04, 0.345), (0, -0.23, 0.345), 0.135, 0.120, k=0.06); B.hueso((-0.03, -0.24, 0.335), (-0.06, -0.19, 0.06), 0.115, 0.130, k=0.05); B.graba(lambda X, Y, Z: 0.007 * np.sin(X * 60 + 4 * Z) * (Y < -0.18) * (Z < 0.36)); [B.elipse((-0.06 + s * 0.05, -0.33, 0.035), (0.037, 0.075, 0.030), k=0.012) for s in (-1, 1)]
    for s in (-1, 1): B.cuerda([(s * 0.115, 0.03, 0.62), (s * 0.195, -0.06, 0.48), (s * 0.085, -0.265, 0.535)], [0.060, 0.050, 0.030], k=0.03); B.caja((s * 0.072, -0.285, 0.575), (0.074, 0.010, 0.098), gira(-58, 0, 0) @ gira(0, 0, s * -16), redondo=0.004, k=0.004)
    B.piso(); D.talla(B, 7800, alisa=0.6)


@obra("columpio", "Más alto", "hierro+coral", "M", 0.95, "Alguien la empujó en 1987 y todavía no se detiene.", "juego")
def columpio(D):
    for s in (-1, 1):
        for y in (-1, 1): D.pon(tubo([(s * 0.36, y * 0.17, 0), (s * 0.34, y * 0.03, 0.90)], 0.0135, D.n(8, 4)))
        D.pon(tubo([(s * 0.357, -0.125, 0.25), (s * 0.357, 0.125, 0.25)], 0.009, D.n(6, 4))); D.pon(bola(0.022, D.n(9, 5)), (s * 0.34, 0, 0.905))
    D.pon(tubo([(-0.40, 0, 0.90), (0.40, 0, 0.90)], 0.015, D.n(9, 5))); D.pon(torno([(0.34, 0), (0.34, 0.012), (0.33, 0.018)], D.n(40, 14)), esc=(1.25, 0.72, 1)); arco = np.stack([0.34 * np.cos(q := reparte(D.n(26), PI, 0)), 0 * q, 0.90 + 0.085 * np.sin(q)], -1); D.pon(tubo(arco, 0.008, D.n(6, 4))); D.pon(bola(0.017, D.n(9, 5)), (0, 0, 0.983), ac=1)
    piv = V(0, 0, 0.90); G = gira(0, 16); lleva_ = lambda q: piv + G @ (V(*q) - piv)
    for y in (-0.085, 0.085): D.pon(tubo([lleva_((0, y, 0.90)), lleva_((0, y * 1.05, 0.60)), lleva_((0, y * 1.05, 0.34))], 0.0045, 4), mv=PENDULO)
    D.pon(bloque(0.10, 0.24, 0.014, 0.004), lleva_((0, 0, 0.335)), G, mv=PENDULO)
    B = D.masa((-0.20, 0.42), (-0.15, 0.15), (0.12, 0.88), 120); q = lambda *a: lleva_(a); B.hueso(q(0.0, 0, 0.375), q(0.045, 0, 0.55), 0.044, 0.042, k=0.02); B.hueso(q(0.045, 0, 0.56), q(0.06, 0, 0.62), 0.024, 0.018, k=0.04); B.elipse(q(0.075, 0, 0.668), (0.043, 0.040, 0.047), G, k=0.006); B.cuerda(curva([q(0.105, 0, 0.685), q(0.155, 0, 0.67), q(0.215, 0.01, 0.70)], 8), np.linspace(0.024, 0.004, 8), k=0.01)
    for s in (-1, 1): B.hueso(q(0.0, s * 0.028, 0.372), q(-0.12, s * 0.036, 0.372), 0.040, 0.028, k=0.02); B.hueso(q(-0.12, s * 0.036, 0.37), q(-0.195, s * 0.036, 0.285), 0.018, 0.013, k=0.01); B.cuerda([q(0.045, s * 0.035, 0.545), q(0.05, s * 0.085, 0.50), q(0.004, s * 0.090, 0.535)], [0.020, 0.016, 0.012], k=0.01)
    B.elipse(q(-0.03, 0, 0.366), (0.118, 0.078, 0.036), G, k=0.02); B.elipse(q(-0.10, 0, 0.352), (0.052, 0.074, 0.040), G, k=0.03); D.talla(B, 3400, ac=1, mv=PENDULO)


@obra("acrobatas", "Los de abajo confían", "laca_coral", "G", 3.6, "La torre no se sostiene con fuerza: se sostiene con confianza.", "juego honor")
def acrobatas(D):
    B = D.masa((-0.36, 0.36), (-0.14, 0.14), (0, 1.03), 170); h = 0.46
    for s in (-1, 1):
        persona(B, (s * 0.135, 0, 0.012), h, (s * 0.02, 0, 0.50), (0, 0, 0.74), (0, 0, 0.93), [((s * 0.13, 0, 0.79), (s * 0.33, 0, 0.72), (s * 0.44, 0, 0.90)), ((-s * 0.13, 0, 0.79), (-s * 0.21, -0.05, 0.62), (-s * 0.285, -0.02, 0.76))], [((0.06, 0, 0.48), (0.10, -0.01, 0.26), (0.105, 0, 0.03)), ((-0.06, 0, 0.48), (-0.10, -0.01, 0.26), (-0.105, 0, 0.03))], manga=0.9)
    persona(B, (0, 0, 0.385), h, (0, 0, 0.50), (0, 0, 0.74), (0, 0, 0.93), [((0.13, 0, 0.79), (0.25, 0, 0.94), (0.16, 0, 1.13)), ((-0.13, 0, 0.79), (-0.25, 0, 0.94), (-0.16, 0, 1.13))], [((0.05, 0, 0.48), (0.16, -0.03, 0.27), (0.235, 0, 0.055)), ((-0.05, 0, 0.48), (-0.16, -0.03, 0.27), (-0.235, 0, 0.055))], manga=0.9)
    D.talla(B, 7000); a = np.arange(D.n(40, 16)) / D.n(40, 16) * 2 * PI; D.pon(tubo(np.stack([0.095 * np.cos(a), 0 * a, 0.965 + 0.095 * np.sin(a)], -1), 0.0095, D.n(8, 4), cerrada=True)); D.pon(torno([(0.26, -0.03), (0.26, -0.006), (0.22, 0.006), (0.02, 0.010)], D.n(36)))


@obra("manos", "Lo que cabe en dos manos", "alabastro+luz", "M", 0.50, "Una luciérnaga, un secreto o la tarde completa.", "noche calma")
def manos(D):
    B = D.masa((-0.46, 0.46), (-0.34, 0.34), (0, 0.98), 150)
    for s in (-1, 1):
        B.hueso((s * 0.075, 0.05, 0.0), (s * 0.115, 0.045, 0.30), 0.105, 0.078, k=0.05); B.elipse((s * 0.165, 0.02, 0.44), (0.055, 0.135, 0.165), gira(0, s * 24, s * -10), k=0.07)
        for j, (y, l) in enumerate(((0.135, 0.80), (0.055, 0.93), (-0.030, 0.90), (-0.110, 0.76))):
            b = V(s * 0.205, y * 0.85 + 0.01, 0.555); p = curva([b, b + (s * 0.075 * l, 0, 0.12 * l), b + (s * 0.080 * l, y * 0.15, 0.24 * l), b + (s * 0.035 * l, y * 0.2, 0.345 * l)], 9); B.cuerda(p, np.linspace(0.040, 0.027, 9), k=0.022)
        p = curva([(s * 0.150, -0.10, 0.40), (s * 0.165, -0.20, 0.50), (s * 0.120, -0.235, 0.62), (s * 0.085, -0.215, 0.70)], 9); B.cuerda(p, np.linspace(0.050, 0.030, 9), k=0.035)
    B.elipse((0, 0.0, 0.66), (0.170, 0.175, 0.185), k=0.03, quita=True); B.hueso((0, 0.05, 0.0), (0, 0.05, 0.06), 0.17, 0.155, k=0.05); B.piso(); D.talla(B, 6600); D.pon(bola(0.110, D.n(22, 9)), (0, 0.0, 0.590), ac=1)


@obra("mascara", "Máscara para que llueva", "cedro+azul", "M", 0.78, "Se usa sólo en mayo, y sólo si nadie se ríe.", "selva")
def mascara(D):
    B = D.masa((-0.34, 0.34), (-0.26, 0.20), (0.18, 0.90), 150); B.elipse((0, 0.06, 0.54), (0.235, 0.215, 0.325)); B.elipse((0, 0.13, 0.53), (0.20, 0.20, 0.29), k=0.01, quita=True); B.caja((0, 0.23, 0.54), (0.4, 0.16, 0.5), k=0.005, quita=True)
    for s in (-1, 1):                                                            # ojos cerrados en media luna y, en cada mejilla, la onda que deja una gota
        B.cuerda(curva([(s * 0.040, -0.18, 0.640), (s * 0.095, -0.17, 0.605), (s * 0.160, -0.12, 0.655)], 10), np.r_[np.linspace(0.006, 0.014, 5), np.linspace(0.014, 0.005, 5)], k=0.008, quita=True)
    B.cuerda([(0, -0.10, 0.850), (0, -0.165, 0.66), (0, -0.178, 0.50)], [0.004, 0.012, 0.017], k=0.02); B.hueso((0, -0.30, 0.375), (0, 0, 0.375), 0.026, k=0.012, quita=True)
    B.graba(lambda X, Y, Z: -0.0055 * np.cos(np.hypot(np.abs(X) - 0.110, (Z - 0.470)) * 170) * (np.hypot(np.abs(X) - 0.110, Z - 0.470) < 0.092) * (Y < 0.02) - 0.005 * np.cos(np.hypot(X, Z - 0.375) * 170) * (np.hypot(X, Z - 0.375) < 0.073) * (Y < 0.02)); D.talla(B, 4000)
    for i, a in enumerate(reparte(13, -78, 78)):                                 # corona de hojas; entre una y otra cuelga una gota
        l = 0.225 - 0.0007 * abs(a); G = gira(0, a, 0); o = V(0.225 * np.sin(np.radians(a)), 0.05 - 0.02 * (i % 2), 0.54 + 0.30 * np.cos(np.radians(a))); D.pon(hoja(lambda u, v: (0.036 * np.sin(PI * np.clip(u * 0.92 + 0.06, 0, 1) ** 0.7) * (v - 0.5) * 2, -0.030 * np.sin(PI * u) - 0.05 * np.abs(v - 0.5) * np.sin(PI * u), l * u), D.n(6, 4), 4 if D.cerca else 3, 0.010), o - G @ V(0, 0, 0.02), G)
    for i, x in enumerate(reparte(7, -0.165, 0.165)): z = 0.545 - 0.325 * np.sqrt(max(0, 1 - (x / 0.235) ** 2)); D.pon(tubo([(x, 0.02, z + 0.02), (x, 0.015, z - 0.055 - 0.02 * (i % 2))], 0.0032, 3)); D.pon(torno([(0.001, -0.030), (0.017, -0.012), (0.014, 0.006), (0.001, 0.036)], D.n(9, 5)), (x, 0.015, z - 0.080 - 0.02 * (i % 2)), ac=1)
    D.pon(tubo([(0, 0.10, 0.02), (0, 0.10, 0.40), (0, 0.06, 0.62)], 0.017, D.n(8, 4))); D.pon(torno([(0.17, 0), (0.17, 0.02), (0.13, 0.035), (0.02, 0.040)], D.n(28)), (0, 0.10, 0))


@obra("vuelta_falda", "Vuelta de falda", "ceramica+coral", "C", 0.33, "El giro se acabó; la falda no se ha enterado.", "juego mesa")
def vuelta_falda(D):
    def falda(u, v): a = v * 2 * PI + 0.9 * u; R = 0.055 + 0.47 * u ** 1.15; return R * np.cos(a), R * np.sin(a), 0.500 - 0.16 * u ** 1.7 + (0.085 * np.sin(8 * a - 2.2 * u) + 0.02 * np.sin(3 * a)) * u ** 1.6
    D.pon(hoja(falda, D.n(10, 5), D.n(96, 32), lambda u, v: 0.020 - 0.008 * u, cierra_v=True), liso=80); borde = np.stack(falda(V(1.0) + 0 * (v := np.arange(D.n(96, 32)) / D.n(96, 32)), v), -1); D.pon(tubo(borde, 0.0125, 4, cerrada=True), ac=1); D.pon(torno([(0.20, 0), (0.20, 0.015), (0.12, 0.035), (0.055, 0.10), (0.036, 0.24), (0.030, 0.44)], D.n(28), lambda R, Z, a: (R * (1 + 0.05 * np.cos(a * 9 + Z * 14)), Z)))
    B = D.masa((-0.36, 0.36), (-0.16, 0.16), (0.42, 1.02), 120); B.hueso((0, 0, 0.47), (0.015, 0, 0.535), 0.062, 0.044, k=0.02); B.hueso((0.015, 0, 0.535), (0.005, 0, 0.665), 0.043, 0.060, k=0.03); B.hueso((0.005, 0, 0.69), (-0.008, 0, 0.77), 0.028, 0.021, k=0.05); B.elipse((-0.018, -0.004, 0.830), (0.046, 0.050, 0.060), gira(0, -10), k=0.008); B.elipse((0.005, 0.045, 0.850), (0.032, 0.032, 0.030), k=0.01)
    B.cuerda(curva([(0.055, 0, 0.695), (0.155, 0.01, 0.735), (0.215, 0, 0.865), (0.150, -0.01, 0.975)], 12), np.linspace(0.027, 0.014, 12), k=0.02); B.cuerda(curva([(-0.050, 0, 0.690), (-0.140, -0.02, 0.625), (-0.245, -0.05, 0.655), (-0.315, -0.06, 0.735)], 12), np.linspace(0.027, 0.014, 12), k=0.02); D.talla(B, 1500); D.pon(bola(0.022, D.n(8, 5)), (0.030, 0.0, 0.885), ac=1)


@obra("remeros", "Seis que van para allá", "teca", "M", 0.46, "Nadie sabe a dónde; todos reman parejo.", "mar")
def remeros(D):
    L = 0.92; manga = lambda x: 0.135 * (1 - np.abs(x / L) ** 2.6) ** 0.8 + 0.003; quilla = lambda x: 0.40 + 0.16 * np.abs(x / L) ** 3.2; borda = lambda x: 0.555 + 0.17 * np.abs(x / L) ** 2.8
    def casco(u, v): x = L * (2 * u - 1) * 0.999; a = (v - 0.5) * PI; return x, manga(x) * np.sin(a) * (1.0 + 0.1 * np.cos(a)), borda(x) - (borda(x) - quilla(x)) * np.cos(a) ** 0.75
    D.pon(hoja(casco, D.n(30, 13), D.n(13, 7), 0.020), liso=70)
    for i, x in enumerate(reparte(6, -0.60, 0.60)):
        z, s = borda(x) - 0.055, (-1) ** i; D.pon(bloque(0.050, 2 * manga(x), 0.014, 0.004), (x, 0, z)); d = V(0.115, 0, 0.26); p, q = V(x, 0, z + 0.03), V(x, 0, z + 0.03) + d
        D.pon(tubo([p, p + d * 0.5, q], [0.052, 0.050, 0.056], D.n(10, 5))); D.pon(bola(0.044, D.n(11, 6), 1.12), q + (0.032, 0, 0.088)); D.pon(torno([(0.075, 0), (0.072, 0.006), (0.036, 0.012), (0.030, 0.034), (0.002, 0.040)], D.n(12, 6)), q + (0.034, 0, 0.112), gira(0, 14))
        m, t, f = V(x + 0.215, s * 0.075, z + 0.150), V(x + 0.09, s * (manga(x) + 0.02), z + 0.075), V(x - 0.16, s * (manga(x) + 0.245), 0.20)
        for k in (-1, 1): D.pon(tubo(curva([q + (0, k * 0.046, -0.008), q + (0.055, k * 0.080 + s * 0.02, -0.085), m + (0, -s * 0.02 + k * 0.022, 0)], D.n(7, 4)), [0.022 - 0.008 * j / (D.n(7, 4) - 1) for j in range(D.n(7, 4))], D.n(6, 4))); D.pon(tubo([p + (0, k * 0.03, 0), p + (0.12, k * 0.045, 0.035), p + (0.20, k * 0.045, -0.02)], [0.032, 0.026, 0.020], D.n(6, 4)))
        D.pon(tubo([m, t, f], 0.0085, D.n(5, 4))); va = unitario(f - t); D.pon(hoja(lambda u, v: (f[0] + va[0] * 0.17 * u + 0.036 * (v - 0.5) * 2 * np.sin(PI * (0.2 + 0.72 * u)), f[1] + va[1] * 0.17 * u, f[2] + va[2] * 0.17 * u + 0.010 * (v - 0.5)), D.n(6, 4), 3, 0.009))
    for x in (-0.42, 0.42): D.pon(tubo([(x, -0.13, 0), (x * 0.95, 0, quilla(x) + 0.005), (x, 0.13, 0)], 0.018, D.n(7, 4))); D.pon(tubo([(x, -0.13, 0.012), (x, 0.13, 0.012)], 0.014, D.n(6, 4)))
    D.pon(tubo([(-0.42, 0, 0.10), (0.42, 0, 0.10)], 0.011, D.n(6, 4))); [D.pon(tubo([(x, 0, 0.10), (x * 0.95, 0, quilla(x))], 0.011, D.n(6, 4))) for x in (-0.42, 0.42)]


@obra("buzo", "Primer paseo por el fondo", "cobre+laton", "M", 0.92, "Bajó por una moneda y se quedó por la vista.", "mar")
def buzo(D):
    B = D.masa((-0.36, 0.36), (-0.26, 0.26), (0, 0.80), 140); B.hueso((0, 0.0, 0.42), (0, 0, 0.62), 0.150, 0.150); B.elipse((0, 0, 0.70), (0.165, 0.140, 0.060), k=0.04)
    for s in (-1, 1):
        B.cuerda([(s * 0.075, 0, 0.40), (s * 0.105, -0.02 - 0.03 * s, 0.24), (s * 0.110, 0.0 - 0.05 * s, 0.09)], [0.105, 0.090, 0.080], k=0.05); B.cuerda([(s * 0.155, 0, 0.665), (s * 0.255, -0.02, 0.52), (s * 0.225, -0.10 - 0.03 * s, 0.39)], [0.070, 0.066, 0.056], k=0.04); B.elipse((s * 0.220, -0.115 - 0.03 * s, 0.355), (0.048, 0.054, 0.058), k=0.02)
        for z in (0.19, 0.30): B.forma(lambda X, Y, Z, z=z, s=s: np.abs(Z - z - 0.02 * np.sin(X * 40)) - 0.004, (s * 0.10 - 0.11, -0.16, z - 0.03), (s * 0.10 + 0.11, 0.12, z + 0.03), k=0.016, quita=True)
    B.graba(lambda X, Y, Z: 0.0045 * np.sin(Z * 95 + 5 * np.sin(np.arctan2(Y, X) * 3)) * (Z < 0.62) * (Z > 0.10)); D.talla(B, 3800)
    for s in (-1, 1): y = -0.05 * s; D.pon(lleva(placa(curva([(-0.075, 0.09), (-0.085, -0.02), (-0.070, -0.15), (0, -0.19), (0.070, -0.15), (0.085, -0.02), (0.075, 0.09), (0, 0.11)], D.n(22, 10), True), 0.075, 0.014)), (s * 0.112, y, 0.0), ac=1); D.pon(torno([(0.060, 0), (0.060, 0.034), (0.050, 0.040)], D.n(12, 6)), (s * 0.218, -0.108 - 0.028 * s, 0.392), hacia((s * 0.15, 0.4, 1)), ac=1)
    D.pon(torno([(0.150, 0.690), (0.165, 0.700), (0.165, 0.722), (0.125, 0.738), (0.128, 0.760)], D.n(28)), ac=1); c = V(0, 0, 0.862); D.pon(bola(0.142, D.n(26, 10)), c)
    for d in ((0, -1, 0.02), (-1, -0.12, 0.05), (1, -0.12, 0.05), (0, -0.55, 0.85)):
        G = hacia(unitario(V(*d))); e = 1 if d[0] == 0 and d[2] < 0.5 else 0.74; D.pon(torno([(0.074 * e, 0.116), (0.082 * e, 0.136), (0.078 * e, 0.154), (0.060 * e, 0.156), (0.056 * e, 0.140), (0.002, 0.144)], D.n(20, 8)), c, G, ac=1)
        for j in (-1, 0, 1): D.pon(tubo([c + G @ V(j * 0.026 * e, -0.055 * e, 0.150), c + G @ V(j * 0.026 * e, 0.055 * e, 0.150)], 0.0042, 4), ac=1)
    for a in range(8): q = 2 * PI * (a + 0.5) / 8; D.pon(bola(0.012, 6), (0.148 * np.cos(q), 0.148 * np.sin(q), 0.724), ac=1)
    D.pon(tubo(curva([(0, 0.13, 0.90), (0.02, 0.24, 0.90), (0.14, 0.26, 0.72), (0.20, 0.20, 0.50), (0.08, 0.20, 0.36), (-0.12, 0.17, 0.40)], D.n(34, 12)), 0.014, D.n(7, 4))); D.pon(torno([(0.024, 0), (0.024, 0.03), (0.016, 0.034)], D.n(9, 5)), (0, 0.13, 0.90), gira(-90), ac=1); D.pon(torno([(0.26, -0.03), (0.26, -0.008), (0.22, 0.004), (0.02, 0.006)], D.n(32)))


@obra("paraguas", "La misma lluvia", "bronce+azul", "M", 0.96, "Cabían los dos si caminaban despacio.", "agua")
def paraguas(D):
    B = D.masa((-0.26, 0.26), (-0.16, 0.16), (0, 0.84), 150); persona(B, (-0.085, 0, 0.022), 0.80, (0, 0, 0.50), (0, 0, 0.74), (0.02, 0, 0.93), [((-0.11, 0, 0.79), (-0.155, -0.02, 0.62), (-0.10, -0.075, 0.49)), ((0.11, 0, 0.79), (0.15, -0.10, 0.70), (0.107, -0.12, 0.86))], [((0.045, 0, 0.48), (0.055, -0.045, 0.27), (0.05, -0.06, 0.03)), ((-0.045, 0, 0.48), (-0.050, 0.03, 0.26), (-0.055, 0.085, 0.04))], falda=[(0.100, 0.52), (0.112, 0.38), (0.118, 0.33)])
    persona(B, (0.095, 0.01, 0.022), 0.735, (0, 0, 0.50), (-0.02, 0, 0.72), (-0.055, 0, 0.92), [((0.105, 0, 0.77), (0.13, -0.03, 0.60), (0.05, -0.10, 0.53)), ((-0.11, 0, 0.77), (-0.17, -0.06, 0.66), (-0.13, -0.10, 0.74))], falda=[(0.085, 0.52), (0.120, 0.32), (0.160, 0.12)]); [B.elipse((0.095 + s * 0.035, -0.045 + 0.05 * s, 0.045), (0.022, 0.045, 0.022), k=0.01) for s in (-1, 1)]; [B.hueso((0.095 + s * 0.035, 0.05 * s, 0.05), (0.095 + s * 0.030, 0.01, 0.16), 0.026, 0.030, k=0.01) for s in (-1, 1)]
    B.cuerda(curva([(0.045, 0.06, 0.72), (0.055, 0.085, 0.62), (0.075, 0.095, 0.48)], 8), np.linspace(0.030, 0.012, 8), k=0.02); D.talla(B, 5200); o = V(0.0, -0.095, 0)
    D.pon(tubo([o + (0, 0, 0.66), o + (0.005, 0.02, 0.80), o + (0.012, 0.055, 0.985)], 0.0070, D.n(7, 4))); G = gira(-11, 3); n = 8
    def tela(u, v): a = v * 2 * PI; q = (v * n) % 1; hunde = np.sin(PI * q); R = 0.375 * u * (1 - 0.055 * hunde * u); return R * np.cos(a), R * np.sin(a), 0.135 * (1 - u ** 2.1) - 0.020 * hunde * u ** 2
    D.pon(hoja(tela, D.n(9, 5), D.n(48, 16), 0.009, cierra_v=True, u=(0.02, 1)), (0.01, 0.045, 0.835), G, ac=1, liso=30)
    for i in range(n): u = reparte(D.n(7, 4), 0.03, 1.03); D.pon(tubo(V(0.01, 0.045, 0.827) + np.stack(np.broadcast_arrays(*tela(u, 0 * u + i / n)), -1) @ G.T, 0.0045, 4))
    D.pon(torno([(0.25, -0.02), (0.25, 0.006), (0.21, 0.018), (0.02, 0.024)], D.n(34)))
