# RLR · Isla La Encantada — Ricardo López Reyero
# Sala del mar: lo que nada, lo que se posa en el fondo y lo que el mar le presta a la gente.
import numpy as np
from salas import obra
from taller import PI, bola, bloque, curva, esfera_fibo, gira, hacia, hoja, junta, lleva, placa, reparte, torno, tubo, unitario

_RLR = "Ricardo López Reyero"


def pez(D, largo=1.0, lados=6, gordo=0.17):
    """Un pez sencillo que mira hacia +x: cuerpo ahusado y cola en media luna."""
    t = reparte(D.n(6, 5)); r = gordo * np.sin(PI * np.clip(0.06 + 0.90 * t, 0, 1) ** 0.8) ** 0.8 + 0.012; k = 6 if D.cerca else 4; a = np.arange(k) / k * 2 * PI
    cuerpo = tubo(np.stack([-0.32 + 0.80 * t, 0 * t, 0 * t], -1), r, seccion=np.stack([np.cos(a), 0.46 * np.sin(a)], -1), arriba=(0, 0, 1))
    cola = lleva(placa([(0.04, 0), (-0.21, 0.19), (-0.12, 0), (-0.21, -0.19)], 0.022), en=(-0.30, 0.011, 0), giro=gira(90))
    return lleva(junta(cuerpo, cola), esc=largo)


@obra("cardumen", "Cardumen", "aluminio", "G", 3.2, "Treinta y seis peces y ninguno manda: el remolino decide.", "mar")
def cardumen(D):
    una, r = pez(D, 0.205, gordo=0.165), D.r
    for k in range(3):
        ruta = lambda t: np.stack([(0.09 + 0.27 * np.sin(PI * t ** 0.85)) * np.cos(2.0944 * k + 1.5 * 2 * PI * t), (0.09 + 0.27 * np.sin(PI * t ** 0.85)) * np.sin(2.0944 * k + 1.5 * 2 * PI * t), 0.02 + 0.93 * t], -1)
        D.pon(tubo(ruta(reparte(D.n(36))), 0.0060, 4)); t = reparte(12, 0.06 + 0.03 * k, 0.94 + 0.03 * k); p, q = ruta(t), ruta(t + 0.004)
        for i in range(12):                                                      # cada pez va de canto, con el lomo hacia arriba y la panza en el alambre
            va = unitario(q[i] - p[i] + (0, 0, 0.0012)); lado = unitario(np.cross((0, 0, 1), va)); G = np.stack([va, lado, np.cross(va, lado)], 1); D.pon(una, p[i] + (0, 0, 0.022), G @ gira(0, 0, 16 * (r.random() - 0.5)), (0.82 + 0.40 * r.random()) * (1 - 0.25 * abs(2 * t[i] - 1)))
    D.pon(torno([(0.20, 0), (0.20, 0.02), (0.15, 0.035), (0.03, 0.045)], D.n(30)))


@obra("pulpo", "Pulpo que piensa", "bronce_patina", "M", 0.62, "Ocho brazos y una sola idea.", "mar")
def pulpo(D):
    B = D.masa((-0.56, 0.56), (-0.56, 0.56), (0, 0.98), 150); B.elipse((0.02, 0.06, 0.70), (0.165, 0.185, 0.245), gira(-24, 6)); B.elipse((0, -0.02, 0.46), (0.115, 0.115, 0.10), k=0.10)
    for s in (-1, 1): B.elipse((s * 0.088, -0.095, 0.525), (0.042, 0.036, 0.046), k=0.03); B.elipse((s * 0.097, -0.128, 0.530), (0.026, 0.008, 0.009), k=0.004, quita=True)
    for i in range(8):
        a = 2 * PI * (i + 0.5) / 8 + 0.15 * (D.r.random() - 0.5); u = np.array([np.cos(a), np.sin(a), 0]); w = np.array([-np.sin(a), np.cos(a), 0]) * (1 if i % 2 else -1); largo, riza = 0.30 + 0.07 * D.r.random(), 2.2 + 1.3 * D.r.random()
        t = reparte(15); sube = u * (0.07 + largo * t)[:, None] + np.array([0, 0, 1]) * (0.42 * (1 - t) ** 1.5 + 0.035 + 0.05 * np.sin(PI * t))[:, None] + w * (0.05 * np.sin(PI * t))[:, None]
        fin = sube[-1]; g = reparte(24, 0, 1)[1:]; R = 0.105 * (1 - 0.80 * g); c0 = fin + np.array([0, 0, 0.105]); an = -PI / 2 + riza * PI * g; rizo = c0 + u * (R * np.cos(an))[:, None] + np.array([0, 0, 1]) * (R * np.sin(an))[:, None] + w * (0.05 * g)[:, None]
        c = np.concatenate([sube, rizo]); r = 0.060 * (1 - np.linspace(0, 1, len(c)) * 0.82); B.cuerda(c, r, k=0.035)
        if D.cerca:                                                              # dos hileras de ventosas por dentro del rizo
            for j in range(6, len(c) - 4, 2):
                v = unitario(c[j + 1] - c[j - 1]); den = unitario(c0 - c[j]) if j >= 15 else np.array([0, 0, -1.0]); den = unitario(den - (den @ v) * v)
                for s in (-1, 1): B.elipse(c[j] + den * r[j] * 0.86 + np.cross(v, den) * s * r[j] * 0.45, r[j] * 0.34, k=0.004)
    B.piso(); D.talla(B, 8300)


@obra("pez_vela", "Pez vela", "acero_espejo", "G", 3.0, "Todo el salto cabe en una aleta abierta.", "mar honor")
def pez_vela(D):
    eje = lambda t: np.stack([-0.44 + 0.80 * t, 0 * t, 0.40 + 0.72 * t - 0.36 * t ** 2.2], -1); t = reparte(D.n(26)); r = 0.082 * np.sin(PI * np.clip(0.05 + 0.88 * t, 0, 1) ** 0.72) ** 0.85 + 0.008; a = np.arange(D.n(14, 6)) / D.n(14, 6) * 2 * PI
    D.pon(tubo(eje(t), r, seccion=np.stack([np.cos(a), 0.52 * np.sin(a)], -1), arriba=(0, 0, 1)), liso=70); fin, va = eje(np.array([1.0]))[0], unitario(eje(np.array([1.0]))[0] - eje(np.array([0.97]))[0])
    D.pon(tubo([fin - va * 0.04, fin + va * 0.10, fin + va * 0.30], [0.022, 0.012, 0.003], D.n(8, 5)))
    def vela(u, v): p = eje(0.24 + 0.60 * u); h = 0.30 * np.sin(PI * np.clip(u, 0, 1) ** 0.62) ** 0.75 * (1 + 0.05 * np.abs(np.sin(u * 28))); return p[..., 0] - 0.10 * v - 0.05 * v * v, 0.010 * np.sin(u * 56) * v ** 0.5 + 0.02 * v * v, p[..., 2] + 0.05 + h * v
    D.pon(hoja(vela, D.n(60), D.n(8, 4), lambda u, v: 0.013 - 0.007 * v), liso=60)
    for s in (-1, 1):                                                            # cola de hoz, pectorales y las dos aletas largas del vientre
        c = curva([(-0.42, 0, 0.41), (-0.50, 0, 0.41 + s * 0.10), (-0.63, 0, 0.42 + s * 0.24)], D.n(12)); D.pon(tubo(c, np.linspace(1, 0.12, len(c)) * 0.034, seccion=[(1, 0), (0, 0.22), (-1, 0), (0, -0.22)], arriba=(1, 0, 0)), liso=70)
        c = curva([(0.16, s * 0.035, 0.745), (0.08, s * 0.10, 0.66), (-0.04, s * 0.13, 0.60)], D.n(10)); D.pon(tubo(c, np.linspace(1, 0.1, len(c)) * 0.030, seccion=[(1, 0), (0, 0.2), (-1, 0), (0, -0.2)], arriba=(1, 0, 0)), liso=70)
        D.pon(tubo(curva([(0.18, s * 0.02, 0.72), (0.12, s * 0.03, 0.60), (0.02, s * 0.03, 0.52)], D.n(8)), 0.005, D.n(5)))
    c = curva([(-0.02, 0, 0.0), (-0.06, 0, 0.22), (-0.10, 0, 0.45), (-0.08, 0, 0.62)], D.n(16)); D.pon(tubo(c, np.linspace(0.032, 0.014, len(c)), D.n(10, 5))); D.pon(torno([(0.20, 0), (0.20, 0.018), (0.14, 0.032), (0.03, 0.040)], D.n(36)))


@obra("cangrejo", "Cangrejo de guardia", "cedro+negro", "M", 0.52, "Tallado por partes, con las juntas a la vista: por eso parece que se mueve.", "mar")
def cangrejo(D):
    B = D.masa((-0.42, 0.42), (-0.32, 0.32), (0.24, 0.62), 120); B.elipse((0, 0, 0.42), (0.30, 0.215, 0.105)); B.elipse((0, -0.03, 0.47), (0.22, 0.15, 0.085), k=0.05)
    for s in (-1, 1): B.elipse((s * 0.11, 0.02, 0.555), (0.05, 0.10, 0.02), gira(0, 0, s * 18), k=0.02, quita=True)
    for x in reparte(7, -0.23, 0.23): B.elipse((x, -0.195 * (1 - (x / 0.36) ** 2) ** 0.5 - 0.005, 0.425), 0.022, k=0.012)
    D.talla(B, 2300)
    for s in (-1, 1):
        D.pon(tubo([(s * 0.075, -0.17, 0.46), (s * 0.095, -0.215, 0.565)], 0.014, D.n(8, 4))); D.pon(bola(0.030, D.n(12, 6)), (s * 0.097, -0.220, 0.590), ac=1)
        for i, a in enumerate((-22, 2, 26, 50)):                                 # cuatro patas por lado, cada una de tres piezas
            u = np.array([s * np.cos(np.radians(a)), np.sin(np.radians(a)), 0]); p = [u * 0.25 + (0, 0, 0.40), u * (0.39 + 0.02 * i) + (0, 0, 0.52 - 0.02 * i), u * (0.53 + 0.015 * i) + (0, 0, 0.30), u * (0.555 + 0.02 * i) + (0, 0, 0.0)]
            for j, g in enumerate((0.036, 0.029, 0.021)): D.pon(tubo([p[j], (p[j] + p[j + 1]) / 2, p[j + 1]], [g * 0.75, g, g * (0.7 if j < 2 else 0.15)], D.n(8, 4), arriba=(0, 0, 1)))
            for j in (1, 2): D.pon(bola(0.027 - 0.004 * j, D.n(8, 4)), p[j])
        br = [np.array(q) * (s, 1, 1) for q in ((0.22, -0.13, 0.43), (0.40, -0.27, 0.50), (0.33, -0.36, 0.72))]
        for j in (0, 1): D.pon(tubo([br[j], (br[j] + br[j + 1]) / 2, br[j + 1]], [0.034, 0.046, 0.034], D.n(9, 5))); D.pon(bola(0.040, D.n(10, 5)), br[j + 1])
        g = 1.18 if s > 0 else 0.92; pinza = [(-0.05, 0), (0.06, -0.01), (0.115, 0.09), (0.11, 0.20), (0.055, 0.30), (0.05, 0.20), (0.025, 0.135), (0.0, 0.20), (-0.02, 0.285), (-0.075, 0.18), (-0.085, 0.08)]
        P = np.array(pinza); P = curva(P, D.n(34, 12), True); D.pon(lleva(placa(P, 0.085, 0.022), en=(0, 0, -0.042)), br[2] + (0, 0, 0.0), gira(90, 0, 0) @ gira(0, 0, -s * 12 + 4), (s * g, g, g), liso=50)


@obra("inmersion", "Inmersión", "basalto", "G", 3.4, "La ballena ya se fue; aquí se quedó el instante.", "mar honor")
def inmersion(D):
    B = D.masa((-0.66, 0.66), (-0.42, 0.42), (0, 1.12), 180)
    B.forma(lambda X, Y, Z: (Z - 0.045 - 0.034 * np.cos(np.hypot(X, Y) * 46) * np.clip(1.25 - np.hypot(X, Y) * 2.4, 0, 1)) * 0.8, (-0.40, -0.40, 0), (0.40, 0.40, 0.10));
    B.d = np.maximum(B.d, np.hypot(*np.meshgrid(B.ejes[0], B.ejes[1], indexing="ij"))[..., None] - 0.385)
    t = reparte(26); c = np.stack([0 * t, 0.07 * np.sin(PI * t * 0.9) - 0.05 * t, 0.0 + 0.80 * t], -1); B.cuerda(c, 0.150 * (1 - t) ** 0.8 + 0.040, k=0.09)
    for s in (-1, 1):                                                            # las dos palmas de la cola, caídas en la punta
        q = reparte(22); x = 0.60 * q; z = 0.80 + 0.16 * np.sin(PI * q ** 0.75) - 0.10 * q ** 2.4; ancho = 0.150 * (1 - q) ** 0.62 + 0.012; y = -0.02 - 0.05 * q
        for i in range(len(q) - 1): v = np.array([s * (x[i + 1] - x[i]), y[i + 1] - y[i], z[i + 1] - z[i]]); B.elipse((s * (x[i] + x[i + 1]) / 2, y[i] - 0.02 * q[i], z[i] - ancho[i] * 0.25), (np.linalg.norm(v) * 1.35, 0.034 * (1 - 0.72 * q[i]), ancho[i]), gira(0, 0, s * -5) @ gira(0, -s * np.degrees(np.arctan2(v[2], abs(v[0]))) * 0.8), k=0.030)
    B.elipse((0, -0.03, 1.0), (0.030, 0.10, 0.105), k=0.03, quita=True); B.piso(); D.talla(B, 7800)


@obra("costillar", "Casa de la ballena", "marmol", "G", 2.6, "Nueve costillas: se entra por la cola y se sale cantando.", "mar")
def costillar(D):
    x = reparte(10, -0.68, 0.68); lomo = lambda q: 0.92 - 0.13 * (q / 0.68) ** 2; vert = junta(bola(0.052, D.n(12, 6), 0.9), lleva(torno([(0.058, -0.028), (0.044, 0), (0.058, 0.028)], D.n(12, 6)), giro=gira(0, 90)), lleva(placa([(-0.028, 0), (0.030, 0), (0.012, 0.115), (-0.018, 0.10)], 0.022, 0.005), en=(0, 0.011, 0.03), giro=gira(90)))
    for i, q in enumerate(reparte(19, -0.80, 0.80)): e = 1 - 0.42 * abs(q / 0.80) ** 2.5; D.pon(vert, (q, 0, lomo(q)), gira(0, np.degrees(0.38 * q)), e)
    for i, q in enumerate(x[:9] + 0.075):
        e = 1 - 0.34 * abs(q / 0.68) ** 2
        for s in (-1, 1):
            z0 = lomo(q); c = curva([(q, s * 0.02, z0), (q + 0.02, s * 0.20 * e, z0 - 0.015), (q + 0.045, s * 0.375 * e, z0 - 0.21), (q + 0.05, s * 0.40 * e, z0 * 0.46), (q + 0.03, s * 0.33 * e, 0.15), (q, s * 0.235 * e, 0.0)], D.n(20)); t = np.linspace(0, 1, len(c))
            D.pon(tubo(c, 0.020 + 0.020 * np.sin(PI * t ** 0.7), seccion=[(np.cos(a), 0.62 * np.sin(a)) for a in np.arange(D.n(8, 4)) / D.n(8, 4) * 2 * PI], arriba=(1, 0, 0)), liso=80)


@obra("concha", "Lo que guarda", "ceramica+plata", "C", 0.24, "Una perla no se enseña: se deja ver.", "mar calma")
def concha(D):
    def valva(u, v):
        a = (v - 0.5) * 2.65; o = 0.040 * np.cos(v * 13 * 2 * PI) * u ** 1.2; R = u * (0.56 - 0.05 * np.abs(np.sin(v * 13 * PI)) * u ** 4); return R * np.sin(a), -R * np.cos(a) * 0.98, 0.21 * np.sin(PI * np.clip(u, 0, 1) ** 0.8 * 0.80) * (1 - 0.5 * (a / 1.4) ** 2) + o * 0.55
    m = hoja(valva, D.n(7, 5), D.n(79, 27), lambda u, v: 0.030 - 0.010 * u, u=(0.05, 1)); oreja = placa([(-0.17, -0.05), (0.17, -0.05), (0.20, 0.055), (-0.20, 0.055)], 0.03, 0.008)
    D.pon(lleva(m, esc=(1, 1, -1)), (0, 0.24, 0.205), gira(4), liso=60); D.pon(oreja, (0, 0.24, 0.175), gira(4)); D.pon(m, (0, 0.25, 0.235), gira(-58), liso=60); D.pon(oreja, (0, 0.25, 0.225), gira(-58)); D.pon(bola(0.105, D.n(20, 8)), (0.02, -0.03, 0.155), ac=1)


@obra("pez_globo", "Pez globo", "laton", "C", 0.30, "Se infló de orgullo y ya nadie lo pudo abrazar.", "mar")
def pez_globo(D):
    ex = np.array([0.42, 0.36, 0.37]); c0 = np.array([0, 0, 0.50]); g = 0.0062
    for k in range(9): a = PI * k / 9; t = np.arange(D.n(34)) / D.n(34) * 2 * PI; D.pon(tubo(c0 + np.stack([np.cos(t), np.sin(t) * np.cos(a), np.sin(t) * np.sin(a)], -1) * ex, g, 4, cerrada=True))
    for q in (-0.72, -0.40, 0, 0.40, 0.72): R = np.sqrt(1 - q * q); t = np.arange(D.n(32)) / D.n(32) * 2 * PI; D.pon(tubo(c0 + np.stack([0 * t + q, R * np.cos(t), R * np.sin(t)], -1) * ex, g, 4, cerrada=True))
    for d in esfera_fibo(56):
        if abs(d[0]) > 0.86: continue
        p = c0 + d * ex; D.pon(tubo([p, p + unitario(d / ex) * 0.075], [0.012, 0.0012], 3, punta=False))
    for s in (-1, 1):
        D.pon(lleva(torno([(0.052, 0), (0.058, 0.012), (0.045, 0.030), (0.020, 0.036)], D.n(16, 7))), c0 + (-0.27, s * 0.235, 0.12), hacia((-0.6, s * 1.4, 0.35)))
        for j in range(5): D.pon(tubo(curva([c0 + (0.02, s * 0.35, -0.02), c0 + (0.08 + 0.02 * j, s * 0.45, 0.06 - 0.035 * j), c0 + (0.17, s * 0.50, 0.10 - 0.055 * j)], D.n(8)), 0.005, 4))
    for z in (-1, 0, 1): D.pon(tubo(curva([c0 + (0.41, 0, 0.01 * z), c0 + (0.50, 0, 0.05 * z), c0 + (0.61, 0, 0.13 * z)], D.n(8)), 0.0075, D.n(5)))
    D.pon(tubo(curva([c0 + (0.61, 0, -0.13), c0 + (0.57, 0, 0), c0 + (0.61, 0, 0.13)], D.n(10)), 0.0065, D.n(5))); D.pon(lleva(torno([(0.040, 0), (0.055, 0.012), (0.040, 0.028), (0.018, 0.018)], D.n(14, 7))), c0 + (-0.415, 0, 0), gira(0, -90))
    D.pon(tubo([(0, 0, 0.02), (0, 0, 0.15)], 0.012, D.n(8, 4))); D.pon(torno([(0.15, 0), (0.15, 0.018), (0.12, 0.030), (0.015, 0.036)], D.n(28)))


@obra("ermitano", "Ermitaño con tetera", "esmalte_azul+coral", "C", 0.27, "No encontró caracol a su medida y se quedó con la tetera.", "mar mesa")
def ermitano(D):
    G = gira(0, 24, 0); o = np.array([0.10, 0.04, 0.17]); pon = lambda m, en=(0, 0, 0), giro=np.eye(3), **q: D.pon(m, o + G @ np.array(en, float), G @ giro, **q)
    pon(torno([(0.14, 0), (0.17, 0.012), (0.27, 0.10), (0.315, 0.22), (0.290, 0.35), (0.20, 0.445), (0.145, 0.465), (0.150, 0.485), (0.135, 0.50), (0.09, 0.535), (0.03, 0.555), (0.022, 0.575), (0.045, 0.60), (0.040, 0.632), (0.004, 0.645)], D.n(40)), liso=45)
    pico = curva([(0.24, 0, 0.17), (0.40, 0, 0.24), (0.44, 0, 0.36), (0.52, 0, 0.46)], D.n(16)); pon(tubo(pico, np.linspace(0.066, 0.028, len(pico)), D.n(14, 6)))
    asa = curva([(-0.25, 0, 0.36), (-0.42, 0, 0.42), (-0.47, 0, 0.27), (-0.38, 0, 0.13), (-0.26, 0, 0.12)], D.n(20)); pon(tubo(asa, 0.026, D.n(10, 5), arriba=(0, 1, 0)))
    for s in (-1, 1):                                                            # el inquilino
        for a, l in ((38, 0.40), (68, 0.43), (100, 0.38)): u = np.array([-np.sin(np.radians(a)) * 0.35 * s + 0.05, 0, 0]); d = np.array([s * np.sin(np.radians(a)), -np.cos(np.radians(a)), 0]); b = np.array([0.02, -0.17, 0.15]); D.pon(tubo([b + d * 0.05, b + d * l * 0.55 + (0, 0, 0.12), b + d * l + (0, 0, -0.14)], [0.034, 0.028, 0.006], D.n(8, 4)), ac=1)
        b = np.array([0.02 + s * 0.08, -0.24, 0.16]); m = b + (s * 0.13, -0.11, 0.06); f = m + (-s * 0.05, -0.12, 0.02); D.pon(tubo([b, m, f], [0.034, 0.040, 0.045], D.n(9, 5)), ac=1); g = 1.0 if s > 0 else 0.72
        D.pon(bola(0.070 * g, D.n(14, 6), 0.8), f, ac=1)
        for w in (-1, 1): D.pon(tubo(curva([f + (w * 0.035 * g, -0.03, 0), f + (w * 0.075 * g, -0.10 * g, 0.01), f + (w * 0.018 * g, -0.19 * g, 0.015)], D.n(8)), [0.036 * g * (1 - 0.9 * i / (D.n(8) - 1)) for i in range(D.n(8))], D.n(8, 4)), ac=1)
        D.pon(tubo([(0.02 + s * 0.035, -0.23, 0.22), (0.02 + s * 0.055, -0.29, 0.34)], 0.010, D.n(6, 4)), ac=1); D.pon(bola(0.024, D.n(10, 5)), (0.02 + s * 0.057, -0.295, 0.355), ac=0)
        D.pon(tubo(curva([(0.02 + s * 0.02, -0.27, 0.20), (0.02 + s * 0.10, -0.42, 0.33), (0.02 + s * 0.22, -0.50, 0.30)], D.n(12)), [0.007 * (1 - 0.8 * i / (D.n(12) - 1)) for i in range(D.n(12))], 4), ac=1)
    D.pon(bola(0.115, D.n(16, 7), 0.85), (0.02, -0.17, 0.165), ac=1)


@obra("estrella", "Estrella que camina", "terracota", "C", 0.30, "Bajó del cielo por el mar y siguió a pie.", "mar")
def estrella(D):
    B = D.masa((-0.52, 0.52), (-0.20, 0.20), (0, 1.02), 150); c0 = np.array([0, 0, 0.53]); an = [90, 20, -52, -122, 163]; largo = [0.46, 0.45, 0.58, 0.60, 0.44]
    B.elipse(c0, (0.17, 0.075, 0.17))
    for a, l in zip(an, largo):
        a = np.radians(a); u = np.array([np.cos(a), 0, np.sin(a)]); w = np.array([-u[2], 0, u[0]]); t = reparte(12); b = 0.055 * np.sin(PI * t) * (1 if a > 0 else -1.6 if u[0] > 0 else 0.6); c = c0 + u * (l * t)[:, None] + w * b[:, None] + np.array([0, -0.05, 0]) * np.sin(PI * t * 0.8)[:, None]; r = 0.100 * (1 - t) ** 0.7 + 0.030; B.cuerda(c, r, k=0.07)
        for j in range(1, 11): B.elipse(c[j] + (0, -r[j] * 0.92, 0), 0.019 * (1.2 - 0.5 * t[j]), k=0.008); [B.elipse(c[j] + w * s * r[j] * 0.62 + np.array([0, -r[j] * 0.66, 0]), 0.012, k=0.006) for s in (-1, 1)]
    for a in range(5): q = np.radians(18 + 72 * a + 36); B.elipse(c0 + (0.075 * np.cos(q), -0.078, 0.075 * np.sin(q)), 0.018, k=0.008)
    B.piso(); D.talla(B, 5000)


@obra("amarra", "Amarra", "hierro+cuerda", "M", 0.60, "Lo único que un barco extraña en altamar.", "mar")
def amarra(D):
    D.pon(torno([(0.34, 0), (0.34, 0.035), (0.31, 0.055), (0.20, 0.075), (0.165, 0.12), (0.150, 0.40), (0.150, 0.72), (0.175, 0.80), (0.235, 0.86), (0.245, 0.91), (0.21, 0.96), (0.10, 0.995), (0.004, 1.0)], D.n(32)), liso=30)
    for a in range(6): D.pon(bola(0.030, D.n(8, 5), 0.7), (0.265 * np.cos(a * PI / 3 + 0.3), 0.265 * np.sin(a * PI / 3 + 0.3), 0.060))
    t = reparte(D.n(170, 60)); v = 4.15; an = v * 2 * PI * t; R = 0.150 + 0.036 + 0.012 * np.sin(an * 0.5) ** 2; z = 0.215 + 0.075 * v * t + 0.012 * np.sin(an * 1.7); vuelta = np.stack([R * np.cos(an), R * np.sin(an), z], -1)
    u = unitario(vuelta[-1] - vuelta[-2]); cae = curva([vuelta[-1], vuelta[-1] + u * 0.10 + (0.02, 0, -0.01), (0.36, 0.20, 0.34), (0.40, 0.06, 0.09), (0.36, -0.16, 0.040), (0.12, -0.38, 0.036), (-0.16, -0.36, 0.036)], D.n(52, 24))[1:]
    s = np.array([(np.cos(a) * (0.78 + 0.26 * abs(np.cos(1.5 * a))), np.sin(a) * (0.78 + 0.26 * abs(np.cos(1.5 * a)))) for a in np.arange(D.n(9, 6)) / D.n(9, 6) * 2 * PI]); c = np.concatenate([vuelta, cae]); D.pon(tubo(c, 0.041, seccion=s, giro=58.0 if D.cerca else 0.0), ac=1, liso=62)


@obra("red_sol", "Red al sol", "bronce+azul", "G", 2.5, "Se seca despacio, como todo lo que trabajó de noche.", "mar")
def red_sol(D):
    a, b = np.array([-0.62, 0.04, 0]), np.array([0.62, -0.04, 0]); A, B = a + (-0.06, 0, 1.0), b + (0.05, 0, 0.93)
    for p, q in ((a, A), (b, B)): D.pon(tubo([p, (p + q) / 2 + (0.012, 0, 0), q], [0.024, 0.021, 0.016], D.n(9, 5))); D.pon(torno([(0.09, 0), (0.09, 0.02), (0.03, 0.035)], D.n(20)), p)
    def red(u, v): p = A[None] * (1 - u[:, None]) + B[None] * u[:, None]; cae = 0.20 * 4 * u * (1 - u); z = p[:, 2] - 0.03 - cae - v * (0.60 - 0.10 * np.sin(PI * u)); return np.stack([p[:, 0] * (1 - 0.10 * v), p[:, 1] + 0.13 * np.sin(u * 13 + 1.5 * v) * v * (0.4 + 0.6 * v) - 0.02 * v, z], -1)
    n, m = 15, 8
    for s in (-1, 1):
        for k in range(-m, n + 1):                                               # rombos: dos familias de hilos en diagonal
            t = reparte(D.n(18, 6)); u = (k + (t * m if s > 0 else m - t * m)) / n; ok = (u >= -1e-6) & (u <= 1 + 1e-6)
            if ok.sum() < 3: continue
            u0, u1 = max(0, u.min()), min(1, u.max()); u = np.linspace(u0, u1, max(3, int(D.n(18, 6) * (u1 - u0) * n / m))); v = (u * n - k) / m; v = v if s > 0 else 1 - v; D.pon(tubo(red(u, np.clip(v, 0, 1)), 0.0042, 4, punta=False))
    for v in (0, 1): D.pon(tubo(red(reparte(D.n(60)), np.full(D.n(60), float(v))), 0.0085, D.n(6, 4)))
    for u in reparte(9, 0.06, 0.94): D.pon(bola(0.036, D.n(14, 6)), red(np.array([u]), np.array([0.0]))[0] + (0, 0, 0.012), ac=1)


@obra("erizo_lapiz", "Erizo de lápices", "laca_coral", "C", 0.28, "Cada púa quiso escribir una carta distinta.", "mar")
def erizo_lapiz(D):
    c0 = np.array([0, 0, 0.50]); D.pon(bola(0.20, D.n(22, 9)), c0); r = D.r; k = D.n(8, 5)
    for d in esfera_fibo(46):
        l = 0.30 * (0.80 + 0.28 * r.random()) * (0.86 if d[2] < -0.5 else 1); g = 0.034 + 0.009 * r.random(); D.pon(torno([(g * 1.25, 0), (g * 1.15, 0.018), (g * 0.70, 0.032), (g * 1.06, l * 0.70), (g * 0.80, l * 0.95), (g * 0.30, l)], k), c0 + d * 0.190, hacia(d))


@obra("burbujas", "Aire que sube", "vidrio_cobalto", "M", 0.95, "La última respiración antes de ver la superficie.", "mar calma")
def burbujas(D):
    r = D.r; p = [np.array([0, 0, 0.17, 0.17])]; intentos = 0
    while len(p) < 52 and intentos < 6000:
        intentos += 1; b = p[int(r.random() * len(p))]; R = (0.040 + 0.105 * r.random() ** 2.2) * (1 - 0.34 * b[2]); a, f = r.random() * 2 * PI, 0.15 + 1.25 * r.random(); q = b[:3] + np.array([np.cos(a) * np.sin(f), np.sin(a) * np.sin(f), np.cos(f)]) * (b[3] + R) * 0.97; ruta = 0.10 * np.sin(q[2] * 3.4)
        if np.hypot(q[0] - ruta, q[1]) + R > 0.27 - 0.09 * q[2] or q[2] + R > 1.55 or any(np.linalg.norm(q - o[:3]) < (o[3] + R) * 0.90 for o in p): continue
        p.append(np.r_[q, R])
    for x, y, h, R in p: D.pon(bola(R, D.n(16 if R > 0.09 else 11, 6)), (x, y, h))
