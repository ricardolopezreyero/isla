# RLR · Isla La Encantada — Ricardo López Reyero
# Sala del viento: lo que gira, lo que suena y lo que se deja llevar. Aquí el movimiento es parte de la pieza (`mv`), no un adorno.
import numpy as np
from salas import obra
from taller import GIRA, GIRA_AL_REVES, GIRA_LENTO, GIRA_LENTO_AL_REVES, GIRA_VIVO, GIRA_VIVO_AL_REVES, JUNCO, PENDULO, PENDULO_B, PENDULO_C, PI, VELETA, VELETA_CORTA, bloque, bola, curva, gira, hacia, hoja, junta, lleva, placa, reparte, torno, tubo, unitario

_RLR = "Ricardo López Reyero"
V = lambda *a: np.array(a, float)


@obra("vainas", "Sobremesa de tabachín", "hierro+laton", "M", 0.92, "Tres pisos de vainas secas; cada uno conversa a su paso.", "flor calma")
def vainas(D):
    D.pon(tubo([(0, 0, 0.02), (0, 0, 0.55), (0, 0, 0.97)], [0.013, 0.010, 0.007], D.n(8, 4))); D.pon(torno([(0.18, 0), (0.18, 0.016), (0.13, 0.034), (0.016, 0.048)], D.n(32))); D.pon(bola(0.020, D.n(9, 5)), (0, 0, 0.985), ac=1)
    for piso, (z, R, m, mv) in enumerate(((0.92, 0.23, 3, GIRA_AL_REVES), (0.76, 0.37, 4, GIRA_LENTO), (0.60, 0.29, 3, GIRA))):
        D.pon(torno([(0.020, -0.014), (0.024, 0), (0.020, 0.014)], D.n(10, 5)), (0, 0, z), mv=mv)
        for i in range(m):
            G = gira(0, 0, 360 * i / m + 40 * piso); R1 = R * (1 - 0.13 * (i % 2)); c = curva([(0.016, 0, 0), (R1 * 0.45, 0, 0.045), (R1, 0, 0.0)], D.n(10, 4)); D.pon(tubo(c, 0.0055, D.n(5, 3)), (0, 0, z), G, mv=mv)
            l = 0.205 + 0.05 * ((i + piso) % 3); e = lambda u: (0.085 * np.sin(PI * u * 0.9), 0.020 * np.sin(2 * PI * u), -0.022 - l * u); anc = lambda u: 0.004 + 0.026 * np.sin(PI * np.clip(u, 0, 1)) ** 0.55 * (1 + 0.10 * np.cos(u * 2 * PI * 7)); u = reparte(D.n(22, 7)); p = np.stack(e(u), -1)
            D.pon(tubo(p, anc(u), arriba=(0, 1, 0), seccion=[(0.95, 0), (0, 0.33), (-0.95, 0), (0, -0.33)]), (0, 0, z) + G @ V(R1, 0, 0), G, ac=1, mv=mv, liso=70); D.pon(tubo([(0, 0, 0.004), (0, 0, -0.024)], 0.0032, 3), (0, 0, z) + G @ V(R1, 0, 0), G, mv=mv)


@obra("veleta_pez", "El que huele la tormenta", "bronce_patina+laton", "G", 3.3, "Si mira a la montaña, mete la ropa.", "mar llegada")
def veleta_pez(D):
    D.pon(tubo([(0, 0, 0), (0, 0, 0.36), (0, 0, 0.70)], [0.026, 0.020, 0.013], D.n(12, 5))); D.pon(torno([(0.20, 0), (0.20, 0.018), (0.12, 0.034), (0.050, 0.055), (0.030, 0.11)], D.n(36))); [D.pon(torno([(0.022, -0.02), (0.034, 0), (0.022, 0.02)], D.n(14, 6)), (0, 0, z)) for z in (0.40, 0.50)]
    for i, letra in enumerate("NESO"):                                          # los cuatro rumbos, con sus letras de alambre
        a = PI / 2 - i * PI / 2; d = V(np.cos(a), np.sin(a), 0); D.pon(tubo([d * 0.02 + (0, 0, 0.45), d * 0.185 + (0, 0, 0.45)], 0.0062, D.n(6, 3))); o = d * 0.225 + (0, 0, 0.45); e = 0.030
        tr = dict(N=[(-0.7, -1), (-0.7, 1), (0.7, -1), (0.7, 1)], E=None, S=curva([(0.7, 0.75), (0, 1), (-0.7, 0.6), (0, 0), (0.7, -0.6), (0, -1), (-0.7, -0.75)], D.n(14, 7)), O=None)[letra]
        if letra == "O": q = np.arange(D.n(14, 7)) / D.n(14, 7) * 2 * PI; D.pon(tubo(np.stack([0.75 * np.cos(q), 0 * q, np.sin(q)], -1) * e, 0.0052, 4, cerrada=True), o, ac=1)
        elif letra == "E": [D.pon(tubo(np.array([(x, 0, z), (x2, 0, z2)]) * e, 0.0052, 4), o, ac=1) for x, z, x2, z2 in ((-0.6, -1, -0.6, 1), (-0.6, 1, 0.7, 1), (-0.6, 0, 0.5, 0), (-0.6, -1, 0.7, -1))]
        else: tr = np.array(tr, float); D.pon(tubo(np.stack([tr[:, 0], 0 * tr[:, 0], tr[:, 1]], -1) * e, 0.0052, 4), o, ac=1)
    o = V(0, 0, 0.80); L = 0.31                                                    # el pez, en lámina: dos caras embutidas, escamas y aletas aparte
    alto = lambda x: 0.105 * np.clip(1 - ((x + 0.02) / 0.30) ** 2, 0, 1) ** 0.62 + 0.004
    for s in (-1, 1): D.pon(hoja(lambda u, v: ((-0.31 + 0.56 * u), s * (0.030 * np.sqrt(np.clip(1 - (2 * v - 1) ** 2, 0, 1)) * np.sin(PI * u) ** 0.5 + 0.001), alto(-0.31 + 0.56 * u) * (2 * v - 1)), D.n(24, 9), D.n(11, 5), 0.006), o, mv=VELETA)
    for f in range(6 if D.cerca else 0):
        x = -0.12 + 0.062 * f; h = alto(x)
        for k in range(5): z = (k - 2 + 0.5 * (f % 2)) * 0.034; [D.pon(tubo(np.stack([x + 0.026 * np.cos(q := reparte(6, -1.25, 1.25)), 0 * q + s * (0.029 * np.sqrt(max(0, 1 - (z / h) ** 2)) * np.sin(PI * np.clip((x + 0.31) / 0.56, 0, 1)) ** 0.5 + 0.005), z + 0.016 * np.sin(q)], -1), 0.0030, 3), o, mv=VELETA) for s in (-1, 1) if abs(z) < h * 0.80]
    for pol in ([(0.235, 0.012), (0.36, 0.115), (0.335, 0.0), (0.36, -0.115), (0.235, -0.012)], [(-0.10, 0.092), (-0.01, 0.170), (0.08, 0.150), (0.15, 0.075), (0.05, 0.095)], [(0.02, -0.092), (0.10, -0.150), (0.15, -0.075)]): D.pon(lleva(placa(pol, 0.010, 0.002), (0, 0.005, 0), gira(90)), o, mv=VELETA)
    [D.pon(torno([(0.017, 0), (0.014, 0.006), (0.004, 0.008)], D.n(12, 6)), o + (-0.215, s * 0.022, 0.030), hacia((0, s, 0)), ac=1, mv=VELETA) for s in (-1, 1)]; D.pon(tubo([o + (-0.31, 0, 0), o + (-0.43, 0, 0)], 0.007, 5), mv=VELETA); D.pon(torno([(0.026, 0), (0.001, 0.060)], D.n(10, 5)), o + (-0.42, 0, 0), hacia((-1, 0, 0)), ac=1, mv=VELETA); D.pon(torno([(0.019, 0.66), (0.022, 0.70), (0.012, 0.73)], D.n(12, 5)), ac=1, mv=VELETA)


@obra("molino_velas", "Molino de seis velas", "aluminio+blanco", "G", 3.9, "No muele nada. Con el viento le basta.", "llegada mar")
def molino_velas(D):
    D.pon(tubo([(0, 0, 0), (0, 0, 0.5), (0, 0, 0.985)], [0.026, 0.020, 0.012], D.n(12, 5))); D.pon(torno([(0.20, 0), (0.20, 0.014), (0.16, 0.026), (0.036, 0.034), (0.030, 0.06)], D.n(36))); D.pon(bola(0.020, D.n(10, 5)), (0, 0, 0.995))
    for z, mv, n in ((0.27, GIRA_LENTO_AL_REVES, 3), (0.66, GIRA, 3)):
        h = 0.33
        for zz in (z - h * 0.42, z + h * 0.42): D.pon(torno([(0.024, -0.018), (0.034, 0), (0.024, 0.018)], D.n(14, 6)), (0, 0, zz), mv=mv)
        for i in range(n):                                                        # cada vela: mástil curvo por fuera y lona henchida entre él y el eje
            G = gira(0, 0, 120 * i); borde = lambda v: 0.075 + 0.185 * np.sin(PI * np.clip(0.10 + 0.80 * v, 0, 1)) ** 0.8
            def lona(u, v): R = 0.035 + (borde(v) - 0.035) * u; a = 0.85 * np.sin(PI * 0.5 * u) * u; return R * np.cos(a), R * np.sin(a), (v - 0.5) * h * (1 + 0.10 * u)
            D.pon(hoja(lona, D.n(9, 4), D.n(13, 5), 0.006), (0, 0, z), G, ac=1, mv=mv, liso=60); v = reparte(D.n(14, 6), 0.0, 1.0); D.pon(tubo(np.stack(np.broadcast_arrays(*lona(1.0 + 0 * v, v)), -1), 0.0085, D.n(6, 4)), (0, 0, z), G, mv=mv)
            for vv in (0.0, 0.33, 0.67, 1.0): u = reparte(D.n(7, 3), 0, 1); D.pon(tubo(np.stack(np.broadcast_arrays(*lona(u, vv + 0 * u)), -1), 0.0055 if vv in (0, 1) else 0.0035, 4), (0, 0, z), G, mv=mv)


@obra("arpa", "Arpa para el alisio", "corten+plata", "G", 3.2, "La afina el sol y la toca el que pase primero: casi siempre el viento.", "calma mar")
def arpa(D):
    c = curva([(-0.30, 0, 0.02), (-0.345, 0, 0.36), (-0.22, 0, 0.74), (0.06, 0, 0.94), (0.30, 0, 0.90), (0.36, 0, 0.78)], D.n(44, 14)); w = np.interp(reparte(len(c)), [0, 0.5, 1], [0.052, 0.036, 0.020]); D.pon(tubo(c, w, seccion=[(0.8, 1.1), (-0.8, 1.1), (-1.0, 0), (-0.8, -1.1), (0.8, -1.1), (1.0, 0)], arriba=(0, 1, 0)), liso=50); D.pon(bola(0.034, D.n(14, 6)), c[-1])
    b = curva([(-0.31, 0, 0.055), (0.0, 0, 0.115), (0.29, 0, 0.055)], D.n(20, 7)); D.pon(tubo(b, np.interp(reparte(len(b)), [0, 0.5, 1], [0.050, 0.060, 0.034]), seccion=[(0.55, 1.5), (-0.55, 1.5), (-0.55, -1.5), (0.55, -1.5)], arriba=(0, 0, 1)), liso=30); q = lambda t, s: s[np.argmin(np.abs(s[:, 0] - t))]
    for i in range(15):
        x = -0.235 + 0.031 * i; a = V(*[np.interp(x, b[:, 0], b[:, k]) for k in range(3)]) + (0, 0, 0.02); j = np.argsort(c[:, 0]); xt = -0.262 + 0.0405 * i; alto = c[(c[:, 2] > 0.35)]; z = np.interp(xt, alto[:, 0], alto[:, 2]); t = V(xt, 0, z)
        D.pon(tubo([a, t], 0.0036, 4 if D.cerca else 3, punta=False), ac=1, liso=130); D.pon(tubo([t + (0, -0.052, 0), t + (0, 0.052, 0)], 0.0075, D.n(6, 3)), ac=1); D.pon(bola(0.0085, 6), a, ac=1) if D.cerca else None
    D.pon(torno([(0.22, -0.03), (0.22, 0.0), (0.20, 0.012), (0.02, 0.014)], D.n(38)), esc=(1.75, 0.80, 1))


@obra("organo_bambu", "Órgano de bambú", "teca+cuerda", "G", 2.8, "Nueve notas. El norte sólo se sabe tres.", "selva")
def organo_bambu(D):
    for i in range(9):
        a = np.radians(-72 + 18 * i); o = V(0.36 * np.sin(a), 0.20 - 0.36 * np.cos(a) * 0.62, 0); h = [0.62, 0.76, 0.90, 0.985, 0.86, 0.95, 0.80, 0.69, 0.54][i]; r = 0.036 + 0.006 * h; n = max(3, int(h / 0.17)); perf = []
        for k in range(n): z0, z1 = h * k / n, h * (k + 1) / n; perf += [(r * 1.0, z0 + 0.012), (r * 0.965, (z0 + z1) / 2), (r * 1.0, z1 - 0.010), (r * 1.13, z1 - 0.002)]
        perf = perf[:-1] + [(r, h), (r * 0.78, h), (r * 0.78, h - 0.05), (0.002, h - 0.05)]; chaf = lambda R, Z, q: (R, Z - np.where(Z > h - 0.02, (R * np.cos(q - (a + 1.2)) + r) * 0.75, 0)); D.pon(torno([(r, 0)] + perf, D.n(14, 6), chaf), o)
        d = V(np.sin(a) * 0.4, -1, 0); d /= np.linalg.norm(d); zb = h * (0.30 + 0.05 * (i % 3)); D.pon(torno([(0.020, 0), (0.024, 0.004), (0.017, 0.007), (0.013, -0.004), (0.001, -0.004)], D.n(10, 5)), o + d * r * 0.93 + (0, 0, zb), hacia(d), ac=1)      # la boca por donde canta
    for z, g in ((0.12, 0.010), (0.145, 0.010), (0.42, 0.010), (0.445, 0.010)):
        for s in (-1, 1): q = np.radians(reparte(D.n(34, 12), -80, 80)); R = 0.36 + s * 0.046; D.pon(tubo(np.stack([R * np.sin(q), 0.20 - (0.36 * np.cos(q)) * 0.62 + s * 0.046 * -np.cos(q), 0 * q + z], -1), g, D.n(6, 3)), ac=1)
    D.pon(bloque(0.90, 0.36, 0.05, 0.012), (0, 0.06, -0.022))


@obra("campanas", "Cinco campanas para llamar a comer", "terracota+madera", "M", 0.86, "La de en medio desafina. Es la que más queremos.", "calma")
def campanas(D):
    for s in (-1, 1): D.pon(tubo(curva([(s * 0.42, 0, 0.03), (s * 0.40, 0, 0.45), (s * 0.375, 0, 0.93)], D.n(9, 4)), [0.030, 0.026, 0.024] if False else 0.026, D.n(10, 5)), ac=1); D.pon(tubo([(s * 0.42, -0.15, 0.022), (s * 0.42, 0.15, 0.022)], 0.024, D.n(8, 4)), ac=1)
    D.pon(tubo(curva([(-0.50, 0, 0.885), (-0.2, 0, 0.905), (0.2, 0, 0.905), (0.50, 0, 0.885)], D.n(16, 5)), 0.024, D.n(10, 5)), ac=1); D.pon(tubo([(-0.41, 0, 0.17), (0.41, 0, 0.17)], 0.016, D.n(7, 4)), ac=1); D.pon(bola(0.022, D.n(8, 5)), (-0.375, 0, 0.978), ac=1); D.pon(bola(0.022, D.n(8, 5)), (0.375, 0, 0.978), ac=1)
    for i, (x, e) in enumerate(((-0.29, 0.72), (-0.155, 0.92), (0.0, 1.18), (0.165, 0.98), (0.295, 0.78))):
        mv = (PENDULO, PENDULO_B, PENDULO_C)[i % 3]; top = 0.88 - 0.13 - 0.05 * (i % 2); D.pon(tubo([(x, 0, 0.90), (x, 0, top - 0.01)], 0.0055, 4), ac=1, mv=mv)
        D.pon(torno([(0.080, -0.170), (0.088, -0.172), (0.086, -0.160), (0.070, -0.120), (0.060, -0.060), (0.046, -0.020), (0.020, 0.0), (0.012, 0.018), (0.003, 0.020)], D.n(24, 8), lambda R, Z, a: (R * (1 + 0.012 * np.cos(a * 10) * (np.abs(Z + 0.115) < 0.03)), Z)), (x, 0, top), gira(0, 0, 31 * i), e, mv=mv); D.pon(torno([(0.002, -0.150), (0.060, -0.148), (0.075, -0.166)], D.n(16, 6)), (x, 0, top), None, e * 0.98, mv=mv)
        D.pon(tubo([(x, 0, top - 0.10 * e), (x, 0, top - 0.205 * e)], 0.0045, 4), ac=1, mv=mv); D.pon(bola(0.019 * e, D.n(9, 5)), (x, 0, top - 0.205 * e), ac=1, mv=mv); D.pon(hoja(lambda u, v: (0.026 * np.sin(PI * u ** 0.7) * (v - 0.5) * 2, 0.012 * np.sin(PI * u * 2), -0.115 * u), D.n(7, 4), 3, 0.005), (x, 0, top - 0.215 * e), gira(0, 0, 25 * (i - 2)), mv=mv)


@obra("silbato", "Silbato de agua", "barro_negro", "C", 0.26, "Se llena a la mitad, se inclina y contesta un pájaro.", "agua mesa")
def silbato(D):
    B = D.masa((-0.50, 0.50), (-0.28, 0.28), (0, 1.0), 140)                        # dos ollas que se pasan el agua por un puente; el aire que sobra canta
    for s, r, z in ((-1, 0.225, 0.26), (1, 0.200, 0.235)): B.elipse((s * 0.235, 0, z), (r, r, r * 1.05), k=0.01)
    B.hueso((-0.10, 0, 0.17), (0.10, 0, 0.17), 0.075, 0.070, k=0.06); B.cuerda(curva([(-0.235, 0, 0.44), (-0.12, 0, 0.66), (0.06, 0, 0.66), (0.17, 0, 0.50)], 16), 0.034, k=0.04); B.hueso((-0.235, 0, 0.42), (-0.255, 0, 0.90), 0.060, 0.050, k=0.05); B.elipse((-0.256, 0, 0.925), (0.070, 0.070, 0.026), k=0.02); B.hueso((-0.256, 0, 0.80), (-0.257, 0, 1.0), 0.036, 0.042, k=0.006, quita=True)
    B.elipse((0.245, 0, 0.525), (0.135, 0.095, 0.095), gira(0, 14), k=0.05); B.elipse((0.345, 0, 0.640), (0.070, 0.064, 0.066), k=0.045); B.hueso((0.395, 0, 0.640), (0.470, 0, 0.622), 0.026, 0.008, k=0.012); B.hueso((0.13, 0, 0.545), (0.02, 0, 0.60), 0.038, 0.018, k=0.03)
    for s in (-1, 1): B.elipse((0.225, s * 0.088, 0.540), (0.100, 0.022, 0.058), gira(0, 16), k=0.008); B.elipse((0.362, s * 0.056, 0.660), 0.013, k=0.003)
    B.graba(lambda X, Y, Z: -0.0040 * (np.abs(((np.arctan2(Y, np.abs(X) - 0.235) * 6 / PI + np.where(Z > 0.27, Z * 20, -Z * 20)) % 1) - 0.5) < 0.16) * (Z > 0.17) * (Z < 0.36) * (np.abs(X) > 0.09)); B.piso(0.012); D.talla(B, 5000)


@obra("tambor", "Tambor de tronco", "parota+cuerda", "M", 0.58, "Dos lenguas, dos tonos y todo el pueblo enterado.", "selva honor")
def tambor(D):
    B = D.masa((-0.62, 0.62), (-0.28, 0.28), (0.12, 0.80), 160); o = 0.50; B.forma(lambda X, Y, Z: np.maximum(np.hypot(Y, Z - o) - (0.215 + 0.012 * np.cos(X * 5) + 0.006 * np.sin(np.arctan2(Y, Z - o) * 5 + X * 7)), np.abs(X) - 0.56), (-0.62, -0.28, 0.2), (0.62, 0.28, 0.78), k=0.0)
    B.caja((0, 0, 0.54), (0.42, 0.135, 0.145), redondo=0.05, k=0.01, quita=True); B.forma(lambda X, Y, Z: np.hypot(Y, Z - o) - 0.205, (-0.45, -0.13, 0.60), (0.45, 0.13, 0.80), k=0.0) if False else None
    B.caja((0, 0, 0.695), (0.44, 0.150, 0.022), redondo=0.01, k=0.01)              # la tapa, y en ella la H que hace las dos lenguas
    for y in (-0.085, 0.085): B.caja((0, y, 0.72), (0.36, 0.013, 0.12), redondo=0.004, k=0.004, quita=True)
    B.caja((0.05, 0, 0.72), (0.013, 0.085, 0.12), redondo=0.004, k=0.004, quita=True)
    for s in (-1, 1): B.graba(lambda X, Y, Z: -0.007 * np.clip(np.cos(np.arctan2(Y, Z - o) * 14 + np.where(np.abs(X) > 0.485, PI, 0)), 0, 1) * (np.abs(np.abs(X) - 0.485) < 0.045) - 0.006 * (np.abs(np.abs(np.abs(X) - 0.485) - 0.052) < 0.006)) if s > 0 else None; B.graba(lambda X, Y, Z: -0.007 * (np.cos(np.hypot(Y, Z - o) * 95) > 0.55) * (np.abs(X) > 0.545))
    D.talla(B, 6000)
    for s in (-1, 1):
        for y in (-1, 1): D.pon(tubo(curva([(s * 0.40, y * 0.25, 0.0), (s * 0.36, y * 0.21, 0.20), (s * 0.34, y * 0.13, 0.33)], D.n(7, 4)), 0.026, D.n(8, 4)))
        D.pon(tubo([(s * 0.38, -0.235, 0.10), (s * 0.38, 0.235, 0.10)], 0.018, D.n(7, 4)))
        a = V(0.16 * s - 0.02, -0.06 * s, 0.735); b = V(0.16 * s + 0.36, -0.06 * s + 0.10 * s, 0.775); D.pon(tubo([a, b], 0.0105, D.n(6, 4))); D.pon(bola(0.036, D.n(14, 6), 1.15), a, hacia(b - a), ac=1)


@obra("samaras", "Las que se van", "laton", "C", 0.34, "Caen girando para tener tiempo de escoger dónde.", "flor mesa")
def samaras(D):
    D.pon(tubo([(0, 0, 0.0), (0, 0, 0.5), (0, 0, 1.0)], [0.009, 0.007, 0.005], D.n(7, 4))); D.pon(torno([(0.17, 0), (0.17, 0.018), (0.12, 0.032), (0.012, 0.040)], D.n(30)))
    for i, z in enumerate((0.20, 0.36, 0.52, 0.68, 0.83, 0.965)):
        mv = (GIRA_VIVO, GIRA_AL_REVES, GIRA_LENTO, GIRA_VIVO_AL_REVES, GIRA, GIRA_LENTO_AL_REVES)[i]; e = 1.0 - 0.08 * i
        for s in range(2):
            G = gira(0, 0, 63 * i + 180 * s); L = 0.33 * e
            def ala(u, v): x = 0.045 + L * u; an = 0.058 * e * np.sin(PI * np.clip(u * 0.86 + 0.07, 0, 1)) ** 0.75 * (0.55 + 0.65 * u); c = 0.055 * u ** 1.4; return x, c + an * (v - 0.35) * 2, 0.10 * e * u ** 1.3 + 0.020 * (v - 0.5) + 0.0045 * np.sin(v * 16 + u * 7) * u
            D.pon(hoja(ala, D.n(14, 5), D.n(9, 4), lambda u, v: 0.010 - 0.006 * v), (0, 0, z), G, mv=mv, liso=70); D.pon(bola(0.030 * e, D.n(11, 5), 0.72), (0, 0, z) + G @ V(0.030 * e, 0, 0.0), G, mv=mv); u = reparte(D.n(8, 4)); D.pon(tubo(np.stack(np.broadcast_arrays(*ala(u, 0 * u)), -1), np.interp(u, [0, 1], [0.010, 0.004]), 4), (0, 0, z), G, mv=mv)


@obra("papalote", "Se me va, se me va", "hierro+coral", "G", 3.6, "El carrete se quedó; el niño y el papalote, no.", "juego")
def papalote(D):
    hilo = curva([(-0.26, 0, 0.17), (-0.10, 0.0, 0.30), (0.06, 0.0, 0.52), (0.13, 0, 0.74)], D.n(26, 9)); D.pon(tubo(hilo, 0.0055, D.n(6, 3))); D.pon(torno([(0.17, 0), (0.17, 0.014), (0.14, 0.024), (0.01, 0.026)], D.n(34)), (-0.06, 0, 0), esc=(2.0, 1.0, 1))
    for y in (-0.055, 0.055): D.pon(lleva(placa([(-0.055, 0.02), (0.055, 0.02), (0.018, 0.19), (-0.018, 0.19)], 0.010, 0.002), giro=gira(90)), (-0.26, y + 0.005, 0))
    D.pon(torno([(0.052, -0.044), (0.052, -0.036), (0.022, -0.030), (0.034, -0.012), (0.036, 0.0), (0.034, 0.012), (0.022, 0.030), (0.052, 0.036), (0.052, 0.044)], D.n(22, 8)), (-0.26, 0, 0.155), gira(90), ac=1); D.pon(tubo([(-0.26, -0.05, 0.155), (-0.26, -0.085, 0.155), (-0.20, -0.085, 0.185), (-0.20, -0.125, 0.185)], 0.0065, D.n(6, 3)))
    G = gira(0, 28, -24); o = V(0.13, 0, 0.74); P = lambda x, y, z: V(x, y, z); e = [V(0, 0, 0.215), V(0.165, 0, 0.06), V(0, 0, -0.215), V(-0.165, 0, 0.06)]
    def lona(u, v): q = 2 * PI * v; k = (v * 4) % 1; i = np.minimum((v * 4).astype(int), 3); E = np.array(e); a, b = E[i], E[(i + 1) % 4]; p = (a * (1 - k)[..., None] + b * k[..., None]); f = 1 - 0.13 * np.sin(PI * k); return p[..., 0] * u * f, -0.055 * (1 - u ** 2) - 0.05 * u * u * (np.abs(p[..., 0]) / 0.165), 0.06 * (1 - u) + p[..., 2] * u * f
    D.pon(hoja(lona, D.n(7, 4), D.n(32, 12), 0.007, cierra_v=True, u=(0.02, 1)), o, G, ac=1, mv=VELETA_CORTA, liso=40)
    D.pon(tubo([e[0] * 1.03, V(0, -0.045, 0.06), e[2] * 1.03], 0.0085, D.n(6, 3)), o, G, mv=VELETA_CORTA); D.pon(tubo([e[1] * 1.03 + (0, -0.05, 0), V(0, -0.045, 0.06), e[3] * 1.03 + (0, -0.05, 0)], 0.0085, D.n(6, 3)), o, G, mv=VELETA_CORTA)
    cola = curva([o + G @ e[2], o + (-0.02, 0.06, -0.27), o + (0.13, 0.11, -0.30), o + (0.20, 0.10, -0.42), o + (0.33, 0.08, -0.40)], D.n(30, 10)); D.pon(tubo(cola, 0.0045, 4), mv=VELETA_CORTA)
    for i in range(5): j = int((0.2 + 0.19 * i) * (len(cola) - 1)); t = unitario(cola[min(j + 1, len(cola) - 1)] - cola[j - 1]); H = hacia(t); [D.pon(lleva(placa([(0, -0.004), (0.046, -0.024), (0.046, 0.024), (0, 0.004)], 0.006, 0.001), giro=gira(90, 0, 0 if s > 0 else 180)), cola[j], H, ac=1, mv=VELETA_CORTA) for s in (-1, 1)]


@obra("sabana", "Lunes de lavar", "marmol+madera", "M", 0.78, "Pesa cuarenta kilos y nadie lo cree.", "calma")
def sabana(D):
    for s in (-1, 1): D.pon(tubo([(s * 0.47, 0, 0.0), (s * 0.46, 0, 0.5), (s * 0.45, 0, 0.985)], [0.024, 0.021, 0.018], D.n(9, 5)), ac=1); D.pon(torno([(0.095, 0), (0.095, 0.022), (0.03, 0.040)], D.n(20, 8)), (s * 0.47, 0, 0), ac=1); D.pon(tubo([(s * 0.452, -0.07, 0.93), (s * 0.452, 0.07, 0.93)], 0.012, D.n(6, 4)), ac=1)
    linea = lambda x: 0.925 - 0.035 * (1 - (x / 0.45) ** 2); x = reparte(D.n(24, 8), -0.45, 0.45); D.pon(tubo(np.stack([x, 0 * x, linea(x)], -1), 0.0055, 4), ac=1)
    def tela(u, v):                                                              # dobla por encima del lazo; el viento la empuja por abajo
        X = -0.375 + 0.75 * v + 0.03 * np.sin(u * 3) * u; caida = np.clip((u - 0.16) / 0.84, 0, 1); atras = np.clip((0.16 - u) / 0.16, 0, 1); viento = 0.17 * np.sin(PI * 0.5 * caida) ** 1.6 * (0.75 + 0.35 * np.sin(v * PI)); pl = 0.034 * np.sin(v * 21 + 1.5 * caida) * (0.25 + caida); return X, -viento + pl * np.where(u > 0.16, 1, 0.5) + 0.018 * atras - 0.010 * (u > 0.16), linea(np.clip(X, -0.45, 0.45)) + 0.012 - 0.70 * caida * (1 - 0.10 * caida * np.sin(v * PI)) - 0.10 * atras + 0.035 * np.sin(v * 9) * caida ** 2
    D.pon(hoja(tela, D.n(32, 11), D.n(52, 17), 0.013), liso=70)
    for q in (-0.35, -0.12, 0.12, 0.35): D.pon(bloque(0.017, 0.046, 0.062, 0.004), (q, 0, linea(q) + 0.012), ac=1)


@obra("pendulo", "Lo que dura una siesta", "acero_espejo+negro", "M", 0.92, "Traza la misma línea desde que lo soltaron. No tiene prisa de equivocarse.", "calma")
def pendulo(D):
    top = V(0, 0, 0.985)
    for i in range(3): a = 2 * PI * i / 3 + PI / 2; p = V(0.40 * np.cos(a), 0.40 * np.sin(a), 0.0); D.pon(tubo(curva([p, p * 0.80 + (0, 0, 0.42), p * 0.30 + (0, 0, 0.82), (0, 0, 0.90), ], D.n(18, 7)), np.interp(reparte(D.n(18, 7)), [0, 1], [0.017, 0.011]), D.n(8, 4))); D.pon(torno([(0.034, 0), (0.030, 0.012), (0.012, 0.018)], D.n(12, 6)), p, ac=1)
    D.pon(torno([(0.030, 0.875), (0.036, 0.900), (0.022, 0.925), (0.009, 0.945), (0.001, 0.985)], D.n(18, 7))); D.pon(tubo([(0, 0, 0.90), (0, 0, 0.30)], 0.0036, 4), mv=PENDULO_B); D.pon(bola(0.088, D.n(28, 9)), (0, 0, 0.245), mv=PENDULO_B); D.pon(torno([(0.001, 0.088), (0.010, 0.125), (0.022, 0.160)], D.n(12, 5)), mv=PENDULO_B)
    pl = [(0.33, 0.012), (0.33, 0.045), (0.318, 0.050), (0.305, 0.040)] + [(r, 0.034 + 0.0045 * np.cos(r * 210)) for r in reparte(D.n(44, 5), 0.295, 0.02)]; D.pon(torno(pl, D.n(48, 16)), ac=1)
