# RLR · Isla La Encantada — Ricardo López Reyero
# Sala de la selva: los que viven entre las hojas, y las hojas.
import numpy as np
from salas import obra
from taller import PENDULO, PI, bloque, bola, curva, esfera_fibo, gira, hacia, hoja, junta, lleva, placa, reparte, torno, tubo, unitario

_RLR = "Ricardo López Reyero"


def baja(n, de, a):
    """n radios que van de uno a otro."""
    return np.linspace(de, a, n)


def peana(D, r=0.17, alto=0.03):
    return torno([(r, 0), (r, alto * 0.6), (r * 0.86, alto), (r * 0.10, alto * 1.15)], D.n(30))


@obra("iguana", "La que toma el sol", "bronce_patina+madera", "M", 0.72, "Lleva ahí desde antes de que llegáramos.", "selva")
def iguana(D):
    B = D.masa((-0.42, 0.50), (-0.26, 0.26), (0, 1.0), 150); rama = curva([(-0.05, 0.02, 0.0), (-0.08, 0.02, 0.22), (0.02, 0.0, 0.45), (0.20, 0, 0.66), (0.34, 0, 0.74)], D.n(22)); corteza = lambda t, a: 1 + 0.07 * np.sin(a * 4 + t * 9) + 0.04 * np.sin(a * 9 - t * 31); D.pon(tubo(rama, baja(len(rama), 0.088, 0.056), D.n(14, 6), relieve=corteza), ac=1); D.pon(tubo(curva([(-0.05, 0.02, 0.30), (-0.13, 0.05, 0.42), (-0.24, 0.07, 0.62)], D.n(9)), baja(D.n(9), 0.052, 0.028), D.n(9, 5), relieve=corteza), ac=1)
    lomo = curva([(-0.21, -0.07, 0.24), (-0.15, -0.09, 0.36), (-0.06, -0.08, 0.54), (0.07, -0.05, 0.74), (0.20, -0.03, 0.87), (0.31, -0.025, 0.92)], 20); r = np.interp(np.linspace(0, 1, 20), [0, 0.18, 0.45, 0.72, 0.88, 1], [0.036, 0.054, 0.080, 0.062, 0.044, 0.050]); B.cuerda(lomo, r, k=0.012)
    cola = curva([(-0.21, -0.07, 0.24), (-0.22, 0.08, 0.12), (-0.04, 0.17, 0.12), (0.10, 0.06, 0.16), (0.06, -0.10, 0.19), (-0.09, -0.115, 0.21), (-0.18, -0.02, 0.26)], 40); B.cuerda(cola, baja(40, 0.040, 0.008), k=0.008)
    D.pon(peana(D, 0.20), (-0.05, 0.02, 0), ac=1)
    h = np.array([0.355, -0.025, 0.925]); B.elipse(h, (0.080, 0.048, 0.046), gira(0, -12), k=0.03); B.elipse(h + (0.065, 0, 0.004), (0.050, 0.034, 0.028), gira(0, -12), k=0.02); B.elipse(h + (-0.012, 0, -0.065), (0.045, 0.013, 0.048), gira(0, 20), k=0.015)
    for s in (-1, 1):
        B.elipse(h + (0.018, s * 0.040, 0.014), 0.014, k=0.004)
        for base, codo, mano in (((0.11, -0.04 + s * 0.05, 0.77), (0.13, -0.02 + s * 0.155, 0.71), (0.24, s * 0.070, 0.665)), ((-0.12, -0.08 + s * 0.05, 0.43), (-0.02, -0.04 + s * 0.165, 0.46), (-0.035, 0.01 + s * 0.105, 0.34))):
            B.hueso(base, codo, 0.042, 0.031, k=0.03); B.hueso(codo, mano, 0.030, 0.020, k=0.012)
            for a in (-0.5, 0, 0.5): B.hueso(mano, np.array(mano) + (0.045 * np.cos(a) - 0.01, -s * 0.045, 0.05 * np.sin(a) - 0.015), 0.011, 0.005, k=0.008)
    D.talla(B, 5000); q, va = curva(lomo, D.n(24, 10)), None
    for i, p in enumerate(q[:-1]):                                               # la cresta, espina por espina
        va = unitario(q[i + 1] - p); n = unitario(np.array([-va[2], 0, va[0]])); g = np.interp(i / len(q), [0, 0.2, 0.5, 0.8, 1], [0.030, 0.055, 0.085, 0.062, 0.045]); D.pon(tubo([p + n * g, p + n * (g + 0.035) - va * 0.004, p + n * (g + 0.060) - va * 0.022], [0.013, 0.009, 0.001], 4, punta=False))


@obra("colibri", "Un sorbo", "bronce+coral", "C", 0.34, "Ochenta aletazos por segundo para quedarse quieto.", "selva flor")
def colibri(D):
    tallo = curva([(0.02, 0, 0), (-0.05, 0, 0.18), (0.0, 0, 0.36), (0.10, 0, 0.47)], D.n(18)); D.pon(tubo(tallo, baja(len(tallo), 0.017, 0.010), D.n(7, 4))); D.pon(peana(D, 0.15)); eje = hacia((-0.55, 0, 0.42))
    corola = torno([(0.014, 0), (0.030, 0.05), (0.036, 0.12), (0.060, 0.19), (0.115, 0.235), (0.108, 0.243), (0.050, 0.20), (0.028, 0.12), (0.004, 0.06)], D.n(30, 10), lambda R, Z, a: (R * (1 + 0.24 * np.cos(5 * a) * np.clip((Z - 0.14) * 9, 0, 1)), Z - 0.02 * np.cos(5 * a) * np.clip((Z - 0.16) * 10, 0, 1))); D.pon(corola, tallo[-1] - (0.01, 0, 0.005), eje, ac=1)
    for a in range(3): D.pon(hoja(lambda u, v: (0.045 * np.sin(PI * u ** 0.8) * (v - 0.5) * 2, 0.19 * u, 0.05 * np.sin(PI * u * 0.9) - 0.02 * np.abs(v - 0.5)), D.n(10, 5), 4, 0.006), tallo[int(len(tallo) * (0.30 + 0.16 * a))], gira(0, 0, 100 + 150 * a))
    boca = tallo[-1] + np.array([-0.13, 0, 0.10]); cara = np.array([-0.80, 0, 0.42]); cara = unitario(cara); cab = boca + cara * 0.13; D.pon(tubo([boca - cara * 0.03, boca + cara * 0.06, cab], [0.004, 0.007, 0.012], D.n(6, 4))); D.pon(bola(0.052, D.n(16, 7)), cab + cara * 0.03)
    c = curva([cab + cara * 0.02, cab + (-0.075, 0, 0.005), cab + (-0.14, 0, -0.085), cab + (-0.17, 0, -0.19)], D.n(14)); D.pon(tubo(c, np.interp(np.linspace(0, 1, len(c)), [0, 0.35, 0.7, 1], [0.044, 0.064, 0.050, 0.020]), D.n(12, 6))); fin = c[-1]
    for s in (-1, 1):
        D.pon(bola(0.010, D.n(7, 5)), cab + cara * 0.02 + (0.012, s * 0.045, 0.016))
        def ala(u, v): largo = 0.34 * u; an = 0.082 * (1 - u) ** 0.45 * (0.55 + 0.9 * u) + 0.004; return -0.03 - 0.12 * u ** 1.5 + an * (v - 0.4) * 1.6 - 0.05 * u * v, s * (0.03 + largo * 0.86), 0.33 * u - 0.14 * u * u + 0.012 * np.cos(v * 34) * u
        D.pon(hoja(ala, D.n(12, 5), D.n(18, 5), lambda u, v: 0.013 - 0.008 * u), cab + (-0.085, 0, 0.03), liso=60)
    for j in range(-2, 3): D.pon(tubo([fin + (0, 0.004 * j, 0.03), fin + (-0.006, 0.020 * j, -0.05), fin + (0.018, 0.036 * j, -0.13 + 0.008 * j * j)], [0.010, 0.017, 0.010], seccion=[(1, 0), (0, 0.25), (-1, 0), (0, -0.25)], arriba=(0, 1, 0)))


@obra("rana", "Rana después de la lluvia", "ceramica_celadon+negro", "C", 0.19, "Canta sólo cuando cree que nadie la oye.", "selva agua")
def rana(D):
    B = D.masa((-0.58, 0.58), (-0.60, 0.52), (0, 1.0), 140); B.elipse((0, 0.10, 0.36), (0.29, 0.40, 0.24), gira(-26)); B.elipse((0, -0.22, 0.56), (0.265, 0.24, 0.175), gira(-10), k=0.12); B.elipse((0, -0.20, 0.33), (0.20, 0.17, 0.16), k=0.12)
    for s in (-1, 1):
        B.elipse((s * 0.175, -0.24, 0.72), (0.105, 0.105, 0.105), k=0.035); B.cuerda(curva([(s * 0.20, 0.30, 0.26), (s * 0.44, 0.02, 0.36), (s * 0.40, -0.10, 0.22), (s * 0.34, 0.26, 0.10), (s * 0.42, 0.10, 0.045), (s * 0.45, -0.12, 0.035)], 18), np.interp(reparte(18), [0, 0.2, 0.45, 0.7, 1], [0.13, 0.13, 0.085, 0.060, 0.045]), k=0.05)
        B.cuerda(curva([(s * 0.20, -0.20, 0.36), (s * 0.31, -0.26, 0.24), (s * 0.24, -0.36, 0.06)], 9), baja(9, 0.075, 0.045), k=0.05)
        for o, R, n in (((s * 0.24, -0.36, 0.04), 0.135, 4), ((s * 0.45, -0.12, 0.035), 0.155, 4)):
            for j in range(n): a = np.radians(-90 + s * 18 + (j - 1.5) * 34); q = np.array(o) + (R * np.cos(a), R * np.sin(a), -0.012); B.hueso(o, q, 0.020, 0.015, k=0.02); B.elipse(q, (0.034, 0.034, 0.022), k=0.012)
    B.cuerda(curva([(-0.225, -0.27, 0.53), (-0.12, -0.425, 0.555), (0, -0.462, 0.545), (0.12, -0.425, 0.555), (0.225, -0.27, 0.53)], 14), 0.007, k=0.012, quita=True); B.piso(); D.talla(B, 4000)
    for s in (-1, 1): D.pon(bola(0.078, D.n(16, 8)), (s * 0.212, -0.275, 0.735), ac=1)


@obra("culebra", "Culebra de agua", "cantera_rosa", "G", 3.0, "Se enrosca para guardar el calor de la tarde.", "selva honor")
def culebra(D):
    t = reparte(D.n(190, 60)); a = 3.6 * 2 * PI * t; R = np.interp(t, [0, 0.70, 1], [0.33, 0.215, 0.135]); c = np.stack([R * np.cos(a), R * np.sin(a), 0.058 + 0.420 * t], -1)
    u = unitario(c[-1] - c[-3]); cuello = curva([c[-1], c[-1] + u * 0.11 + (0, 0, 0.035), (-0.02, 0.10, 0.60), (-0.03, 0.09, 0.76), (0.0, 0.05, 0.90), (0.0, -0.05, 0.965), (0.0, -0.17, 0.935)], D.n(40, 14))[1:]; c = np.concatenate([c, cuello]); q = np.linspace(0, 1, len(c)); r = np.interp(q, [0, 0.05, 0.25, 0.72, 0.90, 0.94, 0.97, 0.99, 1], [0.008, 0.030, 0.060, 0.058, 0.040, 0.042, 0.068, 0.048, 0.028])
    D.pon(tubo(c, r, D.n(12, 6), relieve=(lambda w, an: 1 + 0.10 * np.sin(w * 150 + an * 2) * np.sin(w * 150 - an * 2) * (w < 0.93) * (w > 0.03)) if D.cerca else None), liso=75)
    for s in (-1, 1): D.pon(bola(0.017, D.n(8, 5)), (s * 0.046, -0.105, 0.995)); D.pon(tubo(curva([(0, -0.18, 0.93), (0, -0.24, 0.925), (s * 0.022, -0.28, 0.94)], D.n(6)), 0.005, 4))
    D.pon(torno([(0.42, -0.04), (0.42, 0.0), (0.39, 0.012), (0.05, 0.014)], D.n(36)))


@obra("mono", "El que se cuelga de todo", "parota", "M", 0.95, "Con la cola en la rama y las manos libres para lo que venga.", "selva")
def mono(D):
    c = curva([(-0.40, 0, 0.0), (-0.42, 0, 0.35), (-0.36, 0, 0.74), (-0.14, 0, 0.93), (0.14, 0, 0.90), (0.34, 0, 0.955)], D.n(34)); D.pon(tubo(c, baja(len(c), 0.050, 0.026), D.n(10, 5), relieve=lambda t, a: 1 + 0.10 * np.sin(a * 3 + t * 22) + 0.05 * np.sin(t * 70))); D.pon(torno([(0.22, 0), (0.22, 0.02), (0.13, 0.045), (0.05, 0.06)], D.n(28)), (-0.40, 0, 0))
    B = D.masa((-0.20, 0.36), (-0.24, 0.24), (0.06, 0.98), 140); cola = curva([(0.09, 0.055, 0.60), (0.12, 0.09, 0.74), (0.10, 0.045, 0.90), (0.09, -0.02, 0.965), (0.075, -0.055, 0.91), (0.065, -0.01, 0.855), (0.055, 0.048, 0.89), (0.045, 0.02, 0.955), (0.035, -0.045, 0.93)], 40); B.cuerda(cola, baja(40, 0.026, 0.013), k=0.004)
    B.elipse((0.08, 0.02, 0.48), (0.078, 0.070, 0.135), gira(-8), k=0.02); B.elipse((0.08, 0.0, 0.36), (0.085, 0.072, 0.075), k=0.05); h = np.array([0.075, -0.055, 0.235]); B.elipse(h, (0.073, 0.070, 0.076), k=0.03); B.elipse(h + (0, -0.055, -0.012), (0.045, 0.034, 0.038), k=0.015); B.elipse(h + (0, -0.050, 0.028), (0.052, 0.024, 0.016), k=0.012)
    for s in (-1, 1):
        B.elipse(h + (s * 0.080, 0.005, 0.005), (0.013, 0.026, 0.030), k=0.008); B.elipse(h + (s * 0.021, -0.076, 0.010), 0.0085, k=0.003, quita=True)
        brazo = curva([(0.08 + s * 0.075, 0, 0.375), (0.08 + s * 0.175, -0.05, 0.31), (0.08 + s * (0.155 if s > 0 else 0.09), -0.11, 0.16 if s > 0 else 0.20)], 12); B.cuerda(brazo, baja(12, 0.031, 0.021), k=0.02); B.elipse(brazo[-1], (0.028, 0.024, 0.030), k=0.015)
        pata = curva([(0.08 + s * 0.045, 0.01, 0.58), (0.08 + s * 0.15, -0.07, 0.56), (0.08 + s * 0.11, -0.05, 0.70), (0.08 + s * 0.10, -0.06, 0.735)], 12); B.cuerda(pata, baja(12, 0.040, 0.021), k=0.02)
    D.talla(B, 5600, mv=PENDULO)


@obra("tucan", "Tucán de sobremesa", "barro_negro+oro", "C", 0.32, "Todo lo que piensa lo lleva por delante.", "selva mesa")
def tucan(D):
    B = D.masa((-0.34, 0.60), (-0.22, 0.22), (0, 1.0), 140); B.elipse((-0.04, 0, 0.58), (0.155, 0.135, 0.225), gira(0, 20)); B.elipse((0.045, 0, 0.80), (0.115, 0.105, 0.105), k=0.09); B.elipse((-0.17, 0, 0.36), (0.055, 0.075, 0.20), gira(0, 28), k=0.05)
    for s in (-1, 1): B.elipse((-0.085, s * 0.115, 0.55), (0.085, 0.030, 0.20), gira(0, 24), k=0.012); [B.cuerda([(-0.03 - 0.03 * j, s * 0.150, 0.66 - 0.05 * j), (-0.14 - 0.012 * j, s * 0.138, 0.42 - 0.012 * j)], 0.006, k=0.008, quita=True) for j in range(3)]; B.hueso((0.01, s * 0.045, 0.40), (0.02, s * 0.045, 0.315), 0.020, 0.015); [B.hueso((0.02, s * 0.045, 0.31), (0.02 + 0.055 * np.cos(a), s * 0.045 + 0.02 * np.sin(a), 0.297), 0.013, 0.008) for a in (-0.7, 0.7, 3.1)]
    B.cuerda(curva([(-0.20, 0, 0.27), (0.05, 0, 0.275), (0.26, 0, 0.30)], 8), baja(8, 0.034, 0.024), k=0.01); B.hueso((-0.02, 0, 0.0), (0.0, 0, 0.27), 0.055, 0.036, k=0.04); B.elipse((-0.02, 0, 0.0), (0.17, 0.15, 0.040), k=0.05); B.piso(); D.talla(B, 3900)
    pico = curva([(0.11, 0, 0.80), (0.25, 0, 0.845), (0.41, 0, 0.82), (0.53, 0, 0.715)], D.n(18)); D.pon(tubo(pico, np.interp(np.linspace(0, 1, len(pico)), [0, 0.12, 0.6, 0.92, 1], [0.070, 0.078, 0.064, 0.026, 0.008]), seccion=[(np.cos(a), 0.62 * np.sin(a)) for a in np.arange(D.n(14, 6)) / D.n(14, 6) * 2 * PI], arriba=(0, 0, 1)), ac=1, liso=60)
    for s in (-1, 1): D.pon(lleva(torno([(0.036, 0), (0.030, 0.010), (0.021, 0.006), (0.018, 0.012), (0.004, 0.016)], D.n(14, 7))), (0.075, s * 0.098, 0.835), hacia((0.25, s, 0.12)), ac=1)


@obra("polilla", "Polilla de medianoche", "cobre+azul", "M", 0.78, "Busca la luna y siempre encuentra un farol.", "selva noche")
def polilla(D):
    g = 0.0085
    for s in (-1, 1):
        for forma, o, venas, ojo in (([(0.03, 0.62), (0.20, 0.86), (0.44, 1.00), (0.57, 0.95), (0.52, 0.80), (0.42, 0.62), (0.22, 0.53)], (0.04, 0.60), 7, (0.335, 0.795, 0.062)), ([(0.03, 0.56), (0.22, 0.53), (0.37, 0.46), (0.39, 0.32), (0.30, 0.20), (0.235, 0.06), (0.20, 0.20), (0.08, 0.36)], (0.04, 0.54), 7, (0.235, 0.375, 0.050))):
            p = curva(np.array(forma), D.n(46, 16), True); P = np.stack([s * p[:, 0], -0.05 - 0.22 * np.abs(p[:, 0]) + 0.35 * p[:, 0] ** 2, p[:, 1]], -1); D.pon(tubo(P, g * 1.25, D.n(6, 4), cerrada=True)); n = len(P); alza = lambda x, z: np.array([s * x, -0.05 - 0.22 * x + 0.35 * x * x, z])
            for j in range(venas):
                f = P[int(n * (0.10 + 0.72 * j / (venas - 1)))]; a = alza(*o); m = (a + f) / 2 + (0, 0, 0.022 * (j - venas / 2) / venas); D.pon(tubo(curva([a, m, f], D.n(8)), [g * (1 - 0.45 * k / (D.n(8) - 1)) for k in range(D.n(8))], 4))
            c0 = alza(ojo[0], ojo[1]); G = hacia(unitario(np.array([s * (-0.22 + 0.7 * ojo[0]), -1.0, 0])))
            D.pon(tubo(c0 + (np.stack([np.cos(q := np.arange(D.n(18, 8)) / D.n(18, 8) * 2 * PI), np.sin(q), 0 * q], -1) * ojo[2]) @ G.T, g * 1.1, 4, cerrada=True)); D.pon(torno([(ojo[2] * 0.97, -0.004), (ojo[2] * 0.97, 0.004), (ojo[2] * 0.45, 0.010), (0.001, 0.011)], D.n(18, 8)), c0, G, ac=1); D.pon(bola(ojo[2] * 0.36, D.n(10, 6), 0.7), c0 + G @ np.array([0, 0, 0.010]), G)
        D.pon(tubo(curva([(s * 0.012, -0.075, 0.74), (s * 0.05, -0.12, 0.84), (s * 0.13, -0.15, 0.90)], D.n(8)), 0.005, 4)); [D.pon(tubo([(s * (0.012 + 0.118 * w ** 1.4), -0.075 - 0.075 * w, 0.74 + 0.16 * w), (s * (0.052 + 0.118 * w ** 1.4), -0.085 - 0.075 * w, 0.755 + 0.16 * w)], [0.0032, 0.0012], 3, punta=False)) for w in (reparte(7, 0.25, 0.95) if D.cerca else [])]
    c = curva([(0, -0.055, 0.735), (0, -0.075, 0.66), (0, -0.055, 0.58), (0, -0.045, 0.44), (0, -0.04, 0.32)], D.n(26)); D.pon(tubo(c, np.interp(np.linspace(0, 1, len(c)), [0, 0.12, 0.34, 0.42, 0.62, 1], [0.030, 0.042, 0.052, 0.034, 0.044, 0.010]), D.n(12, 6), relieve=lambda t, a: 1 + 0.07 * np.cos(t * 78) * (t > 0.4)))
    D.pon(tubo([(0, 0.0, 0), (0, -0.01, 0.30), (0, -0.045, 0.50)], [0.018, 0.014, 0.012], D.n(8, 4))); D.pon(peana(D, 0.17))


@obra("hormigas", "El trabajo de las hormigas", "corten+verde", "M", 0.92, "Once obreras y un muro. Nadie les avisó que era imposible.", "selva")
def hormigas(D):
    muro = lambda z: 0.055 + 0.05 * np.sin(z * 2.6); D.pon(hoja(lambda u, v: (0.21 * (v - 0.5) * 2 * (1 - 0.16 * u) + 0.03 * np.sin(u * 4), muro(u) + 0.045 * ((v - 0.5) * 2) ** 2, u), D.n(26, 8), D.n(10, 5), 0.050)); D.pon(bloque(0.52, 0.30, 0.045, 0.008), (0, 0.06, 0.022)); r = D.r
    z = reparte(11, 0.09, 0.95); x = 0.085 * np.sin(z * 8.5)
    cuerpo = junta(lleva(bola(0.024, D.n(9, 5)), (0, 0.052, 0), esc=(0.9, 1, 0.8)), lleva(bola(0.015, D.n(7, 5)), (0, 0.012, 0.002)), lleva(bola(0.019, D.n(8, 5)), (0, -0.022, 0.004)), *[lleva(tubo([(0, 0.012 + 0.008 * j, 0), (s * 0.034, 0.012 + 0.024 * j, 0.022), (s * 0.055, 0.012 + 0.040 * j, -0.026)], [0.0045, 0.0045, 0.0025], 3, punta=False)) for s in (-1, 1) for j in (-1, 0, 1)], *[lleva(tubo([(s * 0.008, -0.036, 0.010), (s * 0.026, -0.058, 0.022)], 0.0030, 3, punta=False)) for s in (-1, 1)])
    silueta = np.array([(0, -0.055), (0.030, -0.030), (0.034, 0.005), (0.012, 0.050), (-0.016, 0.040), (-0.036, 0.0), (-0.026, -0.036)])
    for i in range(11):                                                          # cada una con su pedazo de hoja, como vela
        zi = z[i]; va = unitario(np.array([0.085 * 8.5 * np.cos(zi * 8.5), 0.05 * 2.6 * np.cos(zi * 2.6), 1])); fuera = unitario(np.array([0, -1, 0.13 * np.cos(zi * 2.6)])); fuera = unitario(fuera - (fuera @ va) * va); G = np.stack([np.cross(-va, fuera), -va, fuera], 1); o = np.array([x[i] + 0.03 * np.sin(zi * 4), muro(zi) - 0.025, zi]) + fuera * 0.026; D.pon(cuerpo, o, G, 1.15)
        if i % 4 != 3: D.pon(lleva(placa(silueta * (0.9 + 0.5 * r.random()), 0.004), giro=gira(90, 0, 70 + 40 * r.random())), o + fuera * 0.055 + va * 0.02, G, ac=1)


@obra("caracol_casa", "Casa propia", "terracota+luz", "C", 0.24, "Nunca llega tarde: siempre está en su casa.", "selva mesa")
def caracol_casa(D):
    B = D.masa((-0.62, 0.60), (-0.26, 0.26), (0, 1.0), 150); B.cuerda(curva([(-0.55, 0, 0.03), (-0.30, 0, 0.065), (0.05, 0, 0.085), (0.32, 0, 0.13), (0.44, 0, 0.30)], 18), np.interp(reparte(18), [0, 0.3, 0.7, 1], [0.022, 0.085, 0.105, 0.080]), k=0.03)
    for s in (-1, 1): B.cuerda(curva([(0.46, s * 0.035, 0.33), (0.49, s * 0.07, 0.43), (0.50, s * 0.085, 0.51)], 6), baja(6, 0.022, 0.014), k=0.02); B.elipse((0.50, s * 0.087, 0.525), 0.026, k=0.01); B.hueso((0.50, s * 0.03, 0.26), (0.565, s * 0.055, 0.235), 0.018, 0.010, k=0.02)
    B.piso(); t = reparte(64); a = -PI * 0.42 + t * 2.55 * 2 * PI; e = np.exp(-0.165 * (a - a[0])); c0 = np.array([-0.10, 0, 0.485]); c = c0 + np.stack([0.285 * e * np.cos(a), -0.10 * t, 0.285 * e * np.sin(a)], -1); B.cuerda(c, 0.158 * e, k=0.008); B.graba(lambda X, Y, Z: 0.0055 * np.cos(np.arctan2(Z - c0[2], X - c0[0]) * 21) * (np.hypot(X - c0[0], Z - c0[2]) > 0.12) * (Z > 0.17)); B.hueso((-0.14, -0.02, 0.70), (-0.15, -0.02, 0.86), 0.030, 0.030, k=0.02); B.hueso((-0.15, -0.02, 0.855), (-0.15, -0.02, 0.875), 0.041, 0.041, k=0.002); D.talla(B, 3700)
    puerta = np.array([(-0.052, 0), (0.052, 0), (0.052, 0.10), (0.034, 0.142), (0, 0.158), (-0.034, 0.142), (-0.052, 0.10)]); D.pon(lleva(placa(puerta * 1.28, 0.030, 0.006), giro=gira(90)), (-0.05, -0.128, 0.150)); D.pon(lleva(placa(puerta, 0.016), giro=gira(90)), (-0.05, -0.150, 0.158), ac=1)
    for x, z in ((0.125, 0.50), (-0.10, 0.655)): D.pon(torno([(0.052, 0), (0.052, 0.022), (0.036, 0.026)], D.n(14, 8)), (x, -0.092 - 0.028 * (x > 0), z), gira(90)); D.pon(torno([(0.035, 0), (0.035, 0.030)], D.n(12, 8)), (x, -0.092 - 0.028 * (x > 0), z), gira(90), ac=1)


@obra("hoja_rota", "Hoja con ventanas", "bronce_patina", "G", 3.1, "La hoja se rompe a propósito: así deja pasar la luz a las de abajo.", "selva")
def hoja_rota(D):
    eje = lambda t: np.stack([0.05 * np.sin(PI * t) - 0.02, -0.16 * np.sin(PI * t * 0.95) + 0.10 * t, 0.36 + 0.60 * t], -1); n = 5
    D.pon(tubo(curva([(0.0, 0.10, 0), (-0.03, 0.10, 0.16), (-0.03, 0.03, 0.30), (-0.02, 0, 0.36)], D.n(16)), baja(D.n(16), 0.026, 0.016), D.n(9, 5))); q = eje(reparte(D.n(18))); D.pon(tubo(q, baja(len(q), 0.017, 0.004), D.n(7, 4)))
    def lobo(u, v, s, k):                                                        # un dedo de la hoja: junto a la costilla están unidos, hacia el borde se separan
        t0 = k / n; ancho = 0.42 * (np.sin(PI * (0.20 + 0.72 * t0)) ** 0.8) * (1.06 if k else 0.92); abre = np.clip((u - 0.26) / 0.34, 0, 1); abre = abre * abre * (3 - 2 * abre); punta = np.sqrt(np.clip(1 - np.clip((u - 0.70) / 0.31, 0, 1) ** 2, 0, 1)); w = (v - 0.5) * (1.04 - 0.17 * abre) * (0.10 + 0.90 * punta) / n
        t = t0 + 0.5 / n + w; p = eje(np.clip(t, 0, 1)); sesgo = (-0.17 + 0.42 * t0) * u ** 1.25; return p[..., 0] + s * ancho * u, p[..., 1] - 0.20 * u * u + 0.05 * np.sin(PI * u) + 0.05 * np.abs(v - 0.5) * np.sin(PI * u), p[..., 2] + sesgo + 0.64 * (t - np.clip(t, 0, 1))
    for s in (-1, 1):
        for k in range(n):
            f = lambda u, v, s=s, k=k: lobo(u, v, s, k); D.pon(hoja(f, D.n(14, 6), D.n(6, 4), lambda u, v: 0.013 - 0.006 * u), liso=60); u = reparte(D.n(6, 4), 0, 0.90); m = np.stack(np.broadcast_arrays(*f(u, 0 * u + 0.5)), -1) + (0, -0.006, 0); D.pon(tubo(m, baja(len(m), 0.0095, 0.004), 4))
    D.pon(torno([(0.21, 0), (0.21, 0.016), (0.16, 0.030), (0.03, 0.038)], D.n(34)), (0, 0.06, 0))


@obra("helecho", "Helecho que despierta", "cobre", "G", 3.3, "Primero aprende a enrollarse; luego, a soltarse.", "selva honor")
def helecho(D):
    def brote(o, alto, R, mira, vueltas, lados, hojas):
        G = gira(0, 0, mira); t = reparte(D.n(8 * lados, 30)); s = np.clip(t / 0.42, 0, 1); a = np.clip((t - 0.42) / 0.58, 0, 1) * vueltas * 2 * PI; e = np.exp(-0.205 * a); sube = np.stack([-0.10 * np.sin(PI * s * 0.9) * alto, 0 * s, (alto - R) * s], -1); cen = np.array([sube[-1][0] + R, 0, alto - R]); rizo = cen + np.stack([-R * e * np.cos(a), 0.10 * R * a / 6, R * e * np.sin(a)], -1); c = np.where((t <= 0.42)[:, None], sube, rizo)
        g = np.interp(t, [0, 0.42, 1], [0.040, 0.030, 0.006]) * alto; D.pon(tubo(c @ G.T + o, g, D.n(lados, 5)))
        for j in range(D.n(hojas, 8)):                                             # las pinnas, todavía cerradas en puño
            w = 0.30 + 0.64 * j / (D.n(hojas, 8) - 1); i = int(w * (len(t) - 1)); va = unitario(c[min(i + 1, len(c) - 1)] - c[i - 1]); fuera = unitario(np.array([-va[2], 0, va[0]])); fuera = -fuera if (fuera @ (c[i] - cen)) < 0 else fuera; l = 0.125 * alto * (1 - 0.70 * max(0, (w - 0.42) / 0.58)) * min(1, (w - 0.22) * 5)
            for lado in (-1, 1): y = np.array([0, lado, 0]); p = np.array([c[i] + fuera * g[i] * 0.5, c[i] + fuera * l * 0.52 + y * l * 0.50, c[i] + fuera * l * 0.98 + va * l * 0.16 + y * l * 0.52, c[i] + fuera * l * 0.92 + va * l * 0.50 + y * l * 0.36]); D.pon(tubo(curva(p, 6 if D.cerca else 4) @ G.T + o, np.interp(reparte(6 if D.cerca else 4), [0, 0.5, 1], [0.006, 0.013, 0.004]) * alto ** 0.6, seccion=[(1, 0), (0, 0.45), (-1, 0), (0, -0.45)]), liso=100)
    brote(np.array([0.0, 0, 0]), 1.0, 0.205, 0, 2.1, 9, 17); brote(np.array([0.10, 0.10, 0]), 0.62, 0.125, 150, 1.9, 7, 11); brote(np.array([0.06, -0.10, 0]), 0.36, 0.080, 262, 1.7, 6, 7)
    D.pon(torno([(0.25, -0.02), (0.25, 0.004), (0.17, 0.022), (0.02, 0.030)], D.n(32)), (0.04, 0, 0))


@obra("mangle", "Arriba es igual que abajo", "teca", "M", 0.90, "Las raíces del mangle son ramas que también quisieron ver el mar.", "selva mar")
def mangle(D):
    r = D.r
    for s in (-1, 1):
        for i in range(13):
            a = 2 * PI * i / 13 + 0.35 * r.random(); u = np.array([np.cos(a), np.sin(a), 0]); R = 0.20 + 0.19 * r.random(); z0 = 0.045 + 0.13 * r.random(); w = np.array([-u[1], u[0], 0]) * 0.07 * (r.random() - 0.5); fin = 0.5 * (1 if s < 0 else 0.86 + 0.14 * r.random())
            p = curva([np.array([0, 0, s * z0 * 0.3]) + u * 0.028, u * R * 0.42 + w + (0, 0, s * (z0 + 0.06)), u * R * 0.82 + w * 1.6 + (0, 0, s * (fin * 0.52 + 0.03)), u * R * 1.02 + (0, 0, s * fin)], D.n(13, 6)); D.pon(tubo(p + (0, 0, 0.5), baja(len(p), 0.024, 0.0105 if s < 0 else 0.007), D.n(6, 4)))
            if i % 2 == 0: b = p[int(len(p) * 0.52)]; f = u * R * 1.25 + w * -4 + (0, 0, s * fin * 0.93); D.pon(tubo(curva([b, (b + f) / 2 + u * 0.05 - (0, 0, s * 0.02), f + (0, 0, s * 0.035 if s < 0 else 0)], D.n(8, 4)) + (0, 0, 0.5), baja(D.n(8, 4), 0.012, 0.006), D.n(5, 4)))
    D.pon(tubo([(0, 0, 0.36), (0.006, 0, 0.44), (0, 0, 0.5), (-0.006, 0, 0.56), (0, 0, 0.64)], [0.038, 0.050, 0.047, 0.050, 0.038], D.n(12, 6), relieve=lambda t, a: 1 + 0.10 * np.cos(a * 5 + t * 5)))


@obra("nido", "Nido de alambre", "hierro+azul", "M", 0.62, "Tres huevos, noventa y dos alambres y ninguna prisa.", "selva calma")
def nido(D):
    r = D.r; o = np.array([0, 0, 0.70])
    for i in range(D.n(92, 40)):
        a0 = r.random() * 2 * PI; largo = 1.4 + 1.5 * r.random(); f = r.random(); t = reparte(D.n(9, 5)); a = a0 + largo * t; sube = r.random() * 0.9 - 0.30; R = 0.285 + 0.075 * f + 0.035 * np.sin(t * PI * 2 + r.random() * 6); z = -0.15 + 0.21 * np.clip(f + sube * (t - 0.5), 0, 1.1) + 0.02 * np.sin(t * 7 + i); R = R - 0.13 * np.clip(-z / 0.15, 0, 1); D.pon(tubo(o + np.stack([R * np.cos(a), R * np.sin(a), z], -1), 0.0062 + 0.003 * r.random(), 3, punta=False), liso=130)
    for i in range(12): a = 2 * PI * i / 12; D.pon(tubo(curva([o + (0.30 * np.cos(a), 0.30 * np.sin(a), -0.09), o + (0.10 * np.cos(a + 0.6), 0.10 * np.sin(a + 0.6), -0.165), o + (-0.18 * np.cos(a - 0.3), -0.18 * np.sin(a - 0.3), -0.150)], D.n(8, 4)), 0.007, 3, punta=False), liso=130)
    for i in range(3): a = 2 * PI * i / 3 + 0.4; D.pon(lleva(torno([(0.001, -0.115), (0.050, -0.098), (0.080, -0.050), (0.086, 0.0), (0.070, 0.060), (0.040, 0.105), (0.001, 0.125)], D.n(18, 7))), o + (0.095 * np.cos(a), 0.095 * np.sin(a), -0.005), hacia((np.cos(a + 1), np.sin(a + 1), 0.55)), ac=1)
    for i in range(3): a = 2 * PI * i / 3; D.pon(tubo(curva([(0.05 * np.cos(a), 0.05 * np.sin(a), 0), (0.035 * np.cos(a), 0.035 * np.sin(a), 0.26), (0.10 * np.cos(a + 0.4), 0.10 * np.sin(a + 0.4), 0.46), (0.31 * np.cos(a + 0.6), 0.31 * np.sin(a + 0.6), 0.70)], D.n(14)), baja(D.n(14), 0.026, 0.012), D.n(8, 4)))
    D.pon(peana(D, 0.19))


@obra("armadillo", "Armadillo con prisa", "barro_claro", "C", 0.17, "Trae la casa puesta y aun así va tarde.", "selva mesa")
def armadillo(D):
    c = curva([(-0.62, 0, 0.46), (-0.38, 0, 0.56), (0, 0, 0.62), (0.36, 0, 0.55), (0.56, 0, 0.45)], D.n(74, 22)); t = np.linspace(0, 1, len(c)); r = 0.40 * np.sin(PI * np.clip(0.07 + 0.86 * t, 0, 1)) ** 0.62; D.pon(tubo(c, r, D.n(26, 10), arriba=(0, 0, 1), relieve=lambda w, a: (1 + np.where((w > 0.30) & (w < 0.70), 0.045 * (((w - 0.30) / 0.40 * 9) % 1), 0.018 * np.sign(np.sin(w * 60)) * np.sign(np.sin(a * 9)))) * (1 - 0.22 * np.clip(-np.cos(a) - 0.2, 0, 1))), liso=36)
    D.pon(tubo(curva([(0.50, 0, 0.42), (0.68, 0, 0.40), (0.84, 0, 0.30), (0.98, 0, 0.21)], D.n(12)), np.interp(np.linspace(0, 1, D.n(12)), [0, 0.3, 0.7, 1], [0.13, 0.135, 0.075, 0.034]), D.n(12, 6))); D.pon(tubo(curva([(-0.55, 0, 0.40), (-0.82, 0, 0.26), (-1.05, 0.05, 0.10), (-1.24, 0.14, 0.05)], D.n(26, 9)), baja(D.n(26, 9), 0.100, 0.014), D.n(10, 5), relieve=lambda w, a: 1 + 0.10 * ((w * 11) % 1)))
    for s in (-1, 1):
        D.pon(hoja(lambda u, v: (0.05 * np.sin(PI * np.clip(u, 0.03, 0.97)) * (v - 0.5) * 2 - 0.05 * u, s * 0.03 * np.sin(PI * u) * (v - 0.5) ** 2 * 4, 0.20 * u), D.n(8, 5), 5, 0.022), (0.64, s * 0.085, 0.50), gira(-s * 14)); D.pon(bola(0.018, D.n(7, 5)), (0.785, s * 0.074, 0.385))
        for x, avance in ((-0.34, 0.10 * s), (0.34, -0.10 * s)): p = np.array([x + avance, s * 0.20, 0.03]); D.pon(tubo([(x, s * 0.19, 0.32), (x + avance * 0.5, s * 0.215, 0.16), p + (0, 0, 0.02)], [0.105, 0.070, 0.052], D.n(8, 5))); [D.pon(tubo([p + (0.02, 0.030 * j, 0.012), p + (0.10, 0.042 * j, -0.022)], [0.021, 0.005], 4)) for j in (-1, 0, 1)]


@obra("garza", "Garza que no tiene prisa", "aluminio+oro", "G", 3.3, "Una pata en el agua y la otra en la duda.", "selva agua honor")
def garza(D):
    D.pon(tubo(curva([(0.03, 0, 0.0), (0.025, 0, 0.20), (0.0, 0, 0.215), (0.02, 0, 0.44)], D.n(14)), 0.0085, D.n(7, 4)), ac=1); D.pon(bola(0.016, D.n(8, 5)), (0.012, 0, 0.212), ac=1); D.pon(tubo(curva([(0.0, 0.03, 0.44), (0.10, 0.035, 0.34), (0.015, 0.035, 0.275), (-0.01, 0.035, 0.225)], D.n(12)), 0.008, D.n(6, 4)), ac=1)
    for a in (-35, 0, 35, 180): D.pon(tubo([(0.03, 0, 0.032), (0.03 + 0.085 * np.cos(np.radians(a)), 0.085 * np.sin(np.radians(a)), 0.026)], [0.007, 0.0035], 4), ac=1)
    c = curva([(-0.25, 0, 0.40), (-0.12, 0, 0.475), (0.04, 0, 0.535), (0.13, 0, 0.60), (0.115, 0, 0.70), (0.035, 0, 0.775), (0.035, 0, 0.88), (0.095, 0, 0.945), (0.155, 0, 0.955)], D.n(48, 18)); D.pon(tubo(c, np.interp(np.linspace(0, 1, len(c)), [0, 0.12, 0.27, 0.40, 0.52, 0.85, 0.94, 1], [0.004, 0.060, 0.090, 0.056, 0.026, 0.017, 0.030, 0.018]), D.n(14, 6), arriba=(0, 1, 0))); D.pon(tubo([(0.15, 0, 0.955), (0.24, 0, 0.945), (0.36, 0, 0.915)], [0.017, 0.010, 0.002], D.n(7, 4)), ac=1)
    for s in (-1, 1):
        for j in range(5): D.pon(tubo(curva([(0.05 - 0.015 * j, s * (0.075 - 0.006 * j), 0.56 - 0.020 * j), (-0.09 - 0.01 * j, s * 0.093, 0.500 - 0.022 * j), (-0.27 - 0.025 * j, s * (0.030 + 0.004 * j), 0.395 - 0.012 * j)], D.n(10, 5)), np.interp(np.linspace(0, 1, D.n(10, 5)), [0, 0.35, 1], [0.012, 0.027, 0.003]), seccion=[(1, 0), (0.5, 0.18), (-0.5, 0.18), (-1, 0), (-0.5, -0.18), (0.5, -0.18)], arriba=(0, 0, 1)), liso=60)
    for s in (-1, 1): D.pon(tubo(curva([(0.105, s * 0.008, 0.970), (0.03, s * 0.016, 0.985), (-0.06, s * 0.026, 0.955)], D.n(8, 4)), baja(D.n(8, 4), 0.006, 0.0015), 4)); D.pon(bola(0.007, 6), (0.135, s * 0.022, 0.964), ac=1)
    D.pon(torno([(0.20, 0), (0.20, 0.012), (0.185, 0.020), (0.135, 0.012), (0.125, 0.020), (0.075, 0.013), (0.066, 0.022), (0.004, 0.026)], D.n(36, 14)), (0.0, 0, 0))


@obra("tecolote", "Tecolote en un solo tronco", "parota+oro", "M", 0.74, "Se talló de noche, para que saliera con los ojos abiertos.", "selva noche")
def tecolote(D):
    B = D.masa((-0.36, 0.36), (-0.34, 0.34), (0, 1.0), 150); B.elipse((0, 0.0, 0.40), (0.255, 0.225, 0.42)); B.elipse((0, -0.01, 0.74), (0.265, 0.215, 0.185), k=0.10)
    for s in (-1, 1):
        B.hueso((s * 0.17, -0.02, 0.86), (s * 0.245, -0.02, 0.975), 0.055, 0.012, k=0.05); B.elipse((s * 0.118, -0.225, 0.745), (0.118, 0.060, 0.125), k=0.02, quita=True); B.elipse((s * 0.235, 0.0, 0.40), (0.065, 0.175, 0.31), gira(0, s * -4), k=0.015)
        for j in range(4): B.cuerda(curva([(s * 0.31, -0.13 + 0.05 * j, 0.50 - 0.02 * j), (s * 0.31, -0.06 + 0.06 * j, 0.30), (s * 0.25, 0.02 + 0.05 * j, 0.12)], 8), 0.009, k=0.008, quita=True)
        for j in (-1, 0, 1): B.hueso((s * 0.095 + j * 0.034, -0.12, 0.045), (s * 0.095 + j * 0.044, -0.215, 0.026), 0.026, 0.018, k=0.01)
    B.elipse((0, -0.235, 0.705), (0.032, 0.055, 0.075), gira(18), k=0.012)
    def plumas(X, Y, Z): f = Z * 17; x = X * 17 + 0.5 * (np.floor(f) % 2); u = (x % 1) - 0.5; return 0.011 * np.clip(((f % 1) - 0.5 + 1.6 * u * u), -0.5, 0.5) * (Y < -0.10) * (Z < 0.60) * (Z > 0.09) * (np.abs(X) < 0.175)
    B.graba(plumas); B.piso(); D.talla(B, 7300, alisa=0.5)
    for s in (-1, 1): D.pon(lleva(torno([(0.074, 0), (0.074, 0.012), (0.058, 0.024), (0.050, 0.018), (0.034, 0.016), (0.026, 0.026), (0.002, 0.030)], D.n(22, 9))), (s * 0.115, -0.175, 0.745), gira(90, 0, s * 8), ac=1)
