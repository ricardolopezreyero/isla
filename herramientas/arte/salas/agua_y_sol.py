# RLR · Isla La Encantada — Ricardo López Reyero
# Sala del agua y del cielo: fuentes que de veras corren (acento «agua»), relojes que de veras marcan y cosas que caen de arriba.
import numpy as np
from salas import obra
from taller import GIRA_LENTO, JUNCO, PI, bloque, bola, curva, esfera_fibo, gira, hacia, hoja, junta, lleva, placa, reparte, torno, tubo, unitario

_RLR = "Ricardo López Reyero"
V = lambda *a: np.array(a, float)


def chorro(D, de, rumbo, cae, ancho, fuerza=0.16, lados=9):
    """Agua que sale por un labio y cae en parábola: lámina que se angosta y se vuelve hilo."""
    de, d = V(*de), unitario(V(*rumbo, 0)); t = reparte(D.n(12, 6)); c = de + d * (fuerza * t)[:, None] - np.outer(cae * t ** 2, (0, 0, 1)); lado = np.cross(d, (0, 0, 1)); return tubo(c, np.interp(t, [0, 0.3, 1], [1.0, 0.72, 0.42]) * ancho, D.n(lados, 5), arriba=lado, seccion=[(np.cos(q), 0.38 * np.sin(q)) for q in np.arange(D.n(lados, 5)) / D.n(lados, 5) * 2 * PI])


def espejo(D, r, z, en=(0, 0)):
    """La superficie del agua en una pila redonda."""
    return lleva(torno([(r, z - 0.012), (r, z), (r * 0.55, z + 0.001), (0.004, z + 0.001)], D.n(32, 10)), (*en, 0))


@obra("tres_tazas", "Una le cuenta a la otra", "basalto+agua", "G", 2.3, "La primera taza siempre está llena de noticias.", "agua llegada")
def tres_tazas(D):
    B = D.masa((-0.50, 0.50), (-0.46, 0.46), (0, 1.0), 170); tazas = ((0.05, 0.10, 0.90, 0.190, 215), (-0.16, -0.05, 0.62, 0.225, 330), (0.10, -0.12, 0.34, 0.275, 250))
    for (x, y, z, r, a) in tazas:
        G = gira(0, 0, a); d = V(np.cos(np.radians(a)), np.sin(np.radians(a)), 0); c = V(x, y, z); B.elipse(c, (r, r, r * 0.52), k=0.03); B.hueso(c + d * r * 0.7 + (0, 0, -0.012), c + d * (r + 0.035) + (0, 0, -0.010), 0.062, 0.046, k=0.04)
        B.caja(c + (0, 0, 0.082), (r * 1.4, r * 1.4, 0.070), k=0.006, quita=True); B.elipse(c + (0, 0, 0.01), (r * 0.86, r * 0.86, r * 0.40), k=0.008, quita=True); B.hueso(c + d * r * 0.5 + (0, 0, 0.008), c + d * (r + 0.10) + (0, 0, 0.0), 0.030, 0.024, k=0.012, quita=True)
    for (x, y, z, r, a) in tazas: B.cuerda(curva([(x * 0.5 + 0.02, y * 0.6 + 0.02, 0.0), (x * 0.45 + 0.03, y * 0.9 + 0.06, z * 0.5), (x + 0.0, y + 0.02, z - r * 0.44)], 10), [0.060, 0.056, 0.052, 0.048, 0.046, 0.045, 0.045, 0.046, 0.050, 0.058], k=0.03)      # tres tallos que suben juntos
    B.piso(); D.talla(B, 7000); [D.pon(espejo(D, r * 0.835, z - 0.018, (x, y)), ac=1) for (x, y, z, r) in ((0.05, 0.10, 0.90, 0.190), (-0.16, -0.05, 0.62, 0.225), (0.10, -0.12, 0.34, 0.275))]
    for (x, y, z, r, a, cae, f) in ((0.05, 0.10, 0.90, 0.190, 215, 0.285, 0.06), (-0.16, -0.05, 0.62, 0.225, 330, 0.285, 0.07), (0.10, -0.12, 0.34, 0.275, 250, 0.315, 0.06)): d = V(np.cos(np.radians(a)), np.sin(np.radians(a)), 0); D.pon(chorro(D, V(x, y, z - 0.013) + d * (r + 0.006), d[:2], cae, 0.024, f), ac=1)
    D.pon(torno([(0.47, 0.0), (0.49, 0.03), (0.47, 0.055), (0.445, 0.055), (0.435, 0.022), (0.02, 0.018)], D.n(44, 16)), (0.02, -0.04, 0)); D.pon(espejo(D, 0.440, 0.040, (0.02, -0.04)), ac=1)


@obra("cantaro_vuelca", "El cántaro que no se acaba", "barro_claro+agua", "G", 1.9, "Lo encontraron tirado. Nadie se atrevió a pararlo.", "agua calma")
def cantaro_vuelca(D):
    G = gira(0, 101, 0); G = hacia(unitario(V(-0.97, -0.10, -0.20))); o = V(0.36, 0.03, 0.54); D.pon(torno([(0.12, -0.02), (0.155, 0.02), (0.255, 0.16), (0.290, 0.32), (0.262, 0.46), (0.170, 0.575), (0.120, 0.635), (0.122, 0.700), (0.170, 0.745), (0.166, 0.765), (0.140, 0.755), (0.098, 0.700), (0.098, 0.640), (0.150, 0.565), (0.235, 0.45), (0.10, 0.20), (0.004, 0.18)], D.n(44, 12), lambda R, Z, a: (R * (1 + 0.010 * np.cos(a * 22) * (np.abs(Z - 0.40) < 0.05)), Z)), o, G)
    for s in (-1, 1): D.pon(tubo(curva([(0, s * 0.128, 0.655), (0, s * 0.255, 0.640), (0, s * 0.300, 0.540), (0, s * 0.262, 0.440)], D.n(14, 6)), 0.024, D.n(9, 5)), o, G)
    B = D.masa((-0.62, 0.62), (-0.46, 0.46), (0, 0.42), 150); [B.elipse(c, r, gira(0, 0, a), k=0.012) for c, r, a in (((0.36, -0.05, 0.13), (0.24, 0.21, 0.155), 12), ((0.07, 0.16, 0.12), (0.20, 0.17, 0.140), -20), ((0.20, -0.02, 0.28), (0.17, 0.15, 0.085), 30), ((0.48, 0.18, 0.09), (0.13, 0.14, 0.11), 5))]; B.piso(); D.talla(B, 2600)
    boca = o + G @ V(0, 0, 0.755); D.pon(chorro(D, boca + (0.045, 0, -0.090), (-1, -0.10), 0.29, 0.072, 0.20, 11), ac=1); D.pon(torno([(0.46, 0.0), (0.49, 0.03), (0.475, 0.075), (0.445, 0.078), (0.43, 0.035), (0.02, 0.03)], D.n(44, 14)), (-0.40, -0.02, 0), esc=(0.95, 0.90, 1)); D.pon(lleva(espejo(D, 0.44, 0.058), esc=(0.95, 0.90, 1)), (-0.40, -0.02, 0), ac=1)


@obra("arco_espejo", "La mitad que pone el agua", "cantera_rosa+agua", "G", 2.2, "El arco es medio. El otro medio está abajo, y se mueve.", "agua calma noche")
def arco_espejo(D):
    n = 13                                                                       # dovelas de verdad: cada piedra se aprieta con la siguiente
    for i in range(n):
        a0, a1 = PI * i / n + 0.007, PI * (i + 1) / n - 0.007; q = reparte(D.n(4, 2), a0, a1); R0, R1 = 0.385, 0.520 + (0.035 if i == n // 2 else 0.012 * (i % 2)); p = np.concatenate([np.stack([R1 * np.cos(q), R1 * np.sin(q)], -1), np.stack([R0 * np.cos(q[::-1]), R0 * np.sin(q[::-1])], -1)]); g = 0.150 + 0.022 * (i % 2); D.pon(lleva(placa(p, g, 0.009), (0, 0, -g / 2), None), (0, 0, 0.42), gira(90))
    for s in (-1, 1): [D.pon(bloque(0.155 + 0.02 * (k % 2), 0.175 + 0.012 * ((k + 1) % 2), 0.108, 0.010), (s * 0.455, 0, 0.115 + 0.112 * k + 0.0), gira(0, 0, s * 1.5 * (k - 1))) for k in range(3)]
    D.pon(torno([(0.70, 0.0), (0.72, 0.03), (0.70, 0.075), (0.655, 0.078), (0.64, 0.02), (0.02, 0.016)], D.n(56, 18)), esc=(1, 0.62, 1)); D.pon(lleva(espejo(D, 0.65, 0.052), esc=(1, 0.62, 1)), ac=1)


@obra("muro_llora", "El muro que llora de gusto", "marmol_negro+agua", "G", 2.7, "Acércate: suena a que está lloviendo en otra parte.", "agua noche")
def muro_llora(D):
    def cara(x, z): return -0.060 - 0.030 * np.sin(z * 26 + 2.2 * np.sin(x * 5 + z * 3)) * (0.6 + 0.4 * np.cos(x * 7)) - 0.012 * np.sin(x * 34 + z * 5)
    lomo = lambda u: 0.93 + 0.055 * np.sin(u * PI * 1.3 + 0.4)                                # losa ondulada como duna; el filo de arriba también
    def losa(u, v): a = v * 2 * PI; x = 0.36 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.28; frente = np.sin(a) < 0; z = 0.05 + (lomo((x + 0.36) / 0.72) - 0.05) * u; return x, np.where(frente, cara(x, z) * np.abs(np.sin(a)) ** 0.28, 0.06 * np.abs(np.sin(a)) ** 0.28), z
    D.pon(hoja(losa, D.n(44, 14), D.n(56, 16), 0.012, cierra_v=True), liso=60); x = reparte(D.n(14, 6), -0.345, 0.345); D.pon(hoja(lambda u, v: (-0.345 + 0.69 * v, 0.055 - 0.115 * u - 0.0 * v, lomo((-0.345 + 0.69 * v + 0.36) / 0.72) - 0.004), 4, D.n(16, 6), 0.012))
    for k in range(3): a, b = ((-0.31, -0.13), (-0.075, 0.10), (0.155, 0.315))[k]; D.pon(hoja(lambda u, v: (a + (b - a) * v, cara(a + (b - a) * v, 0.05 + (lomo((a + (b - a) * v + 0.36) / 0.72) - 0.05) * (1 - u)) - 0.012, 0.05 + (lomo((a + (b - a) * v + 0.36) / 0.72) - 0.045) * (1 - u)), D.n(30, 9), D.n(7, 3), 0.004), ac=1, liso=70)
    D.pon(bloque(0.90, 0.44, 0.035, 0.010), (0, -0.06, 0.0)); [D.pon(bloque(*m, 0.008), p) for m, p in (((0.90, 0.035, 0.075), (0, -0.265, 0.045)), ((0.035, 0.44, 0.075), (-0.435, -0.06, 0.045)), ((0.035, 0.44, 0.075), (0.435, -0.06, 0.045)), ((0.90, 0.035, 0.075), (0, 0.145, 0.045)))]; D.pon(lleva(espejo(D, 0.5, 0.060), esc=(0.83, 0.38, 1)), (0, -0.06, 0), ac=1)


@obra("reloj_ecuatorial", "Aquí son las que diga el sol", "bronce_patina+oro", "G", 2.3, "Atrasa cuando hay nubes. Adelanta cuando estás contento.", "sol llegada")
def reloj_ecuatorial(D):
    o = V(0, 0, 0.60); eje = unitario(V(0, 0.94, 0.342)); G = hacia(eje); R = 0.335        # el estilo apunta al norte y se inclina lo que la latitud: 20°
    q = reparte(D.n(46, 16), PI * 1.0, PI * 2.0); b = [(0.013, 0.070), (-0.013, 0.070), (-0.013, -0.070), (0.013, -0.070)]; D.pon(tubo(np.stack([R * np.cos(q), R * np.sin(q), 0 * q], -1) @ G.T + o, 1.0, seccion=b, arriba=eje, punta=False), liso=30) if False else None
    D.pon(hoja(lambda u, v: tuple(np.moveaxis(np.stack([R * np.cos(PI + PI * u), R * np.sin(PI + PI * u), (v - 0.5) * 0.150], -1) @ G.T + o, -1, 0)), D.n(46, 14), 3, 0.024))
    for h in range(13):                                                          # las horas, de seis a seis, por dentro de la banda
        a = PI + PI * h / 12; p = V(np.cos(a), np.sin(a), 0) * (R - 0.017); largo = 0.110 if h % 3 == 0 else 0.066; D.pon(bloque(0.010, 0.012 if h % 3 else 0.017, largo, 0.003), o + G @ p, G @ gira(0, 0, np.degrees(a)), ac=1)
    a = np.arange(D.n(56, 18)) / D.n(56, 18) * 2 * PI; m = np.stack([0 * a, 0.362 * np.cos(a), 0.362 * np.sin(a)], -1); D.pon(tubo(m + o, 0.0135, D.n(9, 4), cerrada=True)); D.pon(tubo([o - eje * 0.40, o, o + eje * 0.41], 0.0085, D.n(8, 4)), ac=1); D.pon(torno([(0.026, 0), (0.001, 0.085)], D.n(12, 5)), o + eje * 0.40, G, ac=1)
    for i in range(3): L = hacia(-eje); k = 2 * PI * i / 3; D.pon(hoja(lambda u, v: (0.030 * np.sin(PI * u) * (v - 0.5) * 2 * np.cos(k) + 0.015 * np.sin(PI * u) * np.sin(k), 0.030 * np.sin(PI * u) * (v - 0.5) * 2 * np.sin(k), 0.095 * u), 5, 3, 0.006), o - eje * 0.36, L, ac=1)
    D.pon(torno([(0.20, 0), (0.20, 0.02), (0.13, 0.045), (0.060, 0.075), (0.045, 0.13), (0.062, 0.165), (0.040, 0.20), (0.028, 0.232), (0.02, 0.25)], D.n(36, 12)))


@obra("cuenco_horas", "Cuenco de las horas", "travertino+laton", "M", 0.60, "La sombra camina por dentro como si buscara agua.", "sol calma")
def cuenco_horas(D):
    o = V(0, 0, 0.74); R = 0.40; pf = [(0.02, -0.41)] + [(0.425 * np.cos(a), 0.425 * np.sin(a)) for a in reparte(D.n(12, 6), -1.30, -0.04)] + [(0.425, 0.0), (R - 0.03, 0.004)] + [((R - 0.035) * np.cos(a), (R - 0.035) * np.sin(a)) for a in reparte(D.n(13, 5), -0.05, -1.5)]; D.pon(torno(pf, D.n(52, 14)), o, liso=45)
    eje = unitario(V(0, 0.94, 0.342)); G = hacia(eje, (1, 0, 0)); r = R - 0.037
    for h in range(-5, 6):                                                      # líneas de hora: cortes de la esfera por planos que contienen el eje del mundo
        w = np.radians(15 * h); d = V(np.sin(w), 0, 0) + np.cos(w) * unitario(np.cross(V(1, 0, 0), eje)) * 1.0; d = d if d[2] < 0 else d * V(1, -1, -1); q = reparte(D.n(12, 5), -0.42, 0.42); p = (np.cos(q)[:, None] * d + np.sin(q)[:, None] * eje) * r; p = p[p[:, 2] < -0.015]; D.pon(tubo(p + o, 0.0048 if h % 3 else 0.0075, 4), ac=1) if len(p) > 2 else None
    for dec in (-0.40, 0.0, 0.40): w = np.radians(reparte(D.n(26, 9), -78, 78)); u1 = unitario(np.cross(V(1, 0, 0), eje)); u1 = u1 if u1[2] < 0 else -u1; p = (np.cos(dec) * (np.sin(w)[:, None] * V(1, 0, 0) + np.cos(w)[:, None] * u1) + np.sin(dec) * eje) * r; p = p[p[:, 2] < -0.012]; D.pon(tubo(p + o, 0.0040, 4), ac=1)
    D.pon(tubo(curva([(0, 0.375, 0.0), (0, 0.34, 0.12), (0, 0.17, 0.16), (0, 0.0, 0.0)], D.n(14, 6)) + o, np.interp(reparte(D.n(14, 6)), [0, 1], [0.014, 0.006]), D.n(7, 4)), ac=1); D.pon(bola(0.022, D.n(12, 6)), o, ac=1); D.pon(torno([(0.25, 0), (0.25, 0.03), (0.17, 0.06), (0.105, 0.13), (0.10, 0.22), (0.16, 0.34), (0.19, 0.38)], D.n(40, 12), lambda A, Z, a: (A * (1 + 0.03 * np.cos(a * 12) * np.clip(1 - np.abs(Z - 0.17) * 8, 0, 1)), Z)))


@obra("reloj_arena", "Lo que tarda un abrazo", "vidrio_ambar+madera", "C", 0.28, "Tres minutos, si nadie tiene prisa.", "calma mesa")
def reloj_arena(D):
    for z, s in ((0.0, 1), (0.93, 1)): D.pon(lleva(placa([(0.235 * (1 + 0.06 * np.cos(5 * a)) * np.cos(a), 0.235 * (1 + 0.06 * np.cos(5 * a)) * np.sin(a)) for a in np.arange(D.n(50, 20)) / D.n(50, 20) * 2 * PI], 0.07, 0.014)), (0, 0, z), ac=1)
    z = reparte(D.n(34, 12)); r = 0.018 + 0.150 * np.abs(np.sin(PI * (z - 0.0) * 1.0 - PI / 2)) ** 1.0 * 0 + 0.018; r = 0.020 + 0.152 * np.sin(np.clip(np.abs(z - 0.5) * 2, 0, 1) * PI * 0.80) ** 0.80 / 0.98; D.pon(torno(np.stack([r, 0.075 + 0.85 * z], -1), D.n(32, 10)))
    for i in range(5): a = 2 * PI * i / 5; p = V(0.195 * np.cos(a), 0.195 * np.sin(a), 0); D.pon(torno([(0.013, 0.05), (0.022, 0.12), (0.012, 0.20), (0.016, 0.36), (0.026, 0.50), (0.016, 0.64), (0.012, 0.80), (0.022, 0.88), (0.013, 0.95)], D.n(9, 4)), p, ac=1)


@obra("trece_lunas", "Trece lunas", "hierro+blanco", "M", 0.80, "Un año contado por las mareas.", "noche")
def trece_lunas(D):
    pt = [];  a = np.radians(reparte(13, 188, -8)); D.pon(tubo(np.stack([0.60 * np.cos(q := np.radians(reparte(D.n(50, 16), 192, -12))), 0 * q, 0.34 + 0.56 * np.sin(q)], -1), 0.0095, D.n(6, 4)))
    for i in range(13):                                                         # nueva, creciente, llena, menguante: la parte iluminada es de porcelana
        c = V(0.60 * np.cos(a[i]), 0, 0.34 + 0.56 * np.sin(a[i])); f = i / 12; R = 0.052 + 0.024 * np.sin(PI * f); q = reparte(D.n(16, 7), -PI / 2, PI / 2); k = np.cos(2 * PI * f); D.pon(torno([(R, -0.006), (R, 0.006)], D.n(24, 9)), c, gira(90)); s = 1 if f <= 0.5 else -1
        fuera = np.stack([s * R * 0.90 * np.cos(q), R * 0.90 * np.sin(q)], -1); dentro = np.stack([s * R * 0.90 * k * np.cos(q[::-1]), R * 0.90 * np.sin(q[::-1])], -1)[1:-1]; pol = np.concatenate([fuera, dentro]); D.pon(lleva(placa(pol, 0.012, 0.002), giro=gira(90)), c + (0, -0.004, 0), ac=1) if 0 < i < 12 else None
    D.pon(tubo([(0, 0, 0.02), (0, 0, 0.45), (0, 0, 0.895)], 0.0100, D.n(7, 4))); D.pon(tubo(curva([(-0.587, 0, 0.225), (-0.30, 0, 0.12), (0, 0, 0.09), (0.30, 0, 0.12), (0.587, 0, 0.225)], D.n(20, 8)), 0.0080, D.n(6, 4))); D.pon(torno([(0.20, 0), (0.20, 0.018), (0.15, 0.03), (0.014, 0.034)], D.n(34, 10)))


@obra("sol_dormido", "El sol a mediodía", "terracota+oro", "M", 0.70, "También cierra los ojos cuando nadie lo ve.", "sol")
def sol_dormido(D):
    B = D.masa((-0.36, 0.36), (-0.16, 0.12), (0.20, 0.92), 150); o = V(0, 0, 0.56); B.elipse(o, (0.285, 0.105, 0.285)); B.caja(o + (0, 0.13, 0), (0.4, 0.10, 0.4), k=0.01, quita=True); B.hueso(o + (0, -0.095, 0.045), o + (0, -0.128, -0.045), 0.016, 0.030, k=0.035); B.elipse(o + (0, -0.075, -0.195), (0.050, 0.030, 0.035), k=0.05)
    for s in (-1, 1): B.elipse(o + (s * 0.130, -0.070, -0.055), (0.070, 0.042, 0.060), k=0.05); B.cuerda(curva([o + (s * 0.035, -0.105, 0.065), o + (s * 0.105, -0.112, 0.030), o + (s * 0.185, -0.070, 0.075)], 10), 0.0080, k=0.006, quita=True); B.cuerda(curva([o + (s * 0.030, -0.100, 0.110), o + (s * 0.105, -0.095, 0.145), o + (s * 0.200, -0.055, 0.120)], 10), 0.014, k=0.018)
    B.cuerda(curva([o + (-0.085, -0.105, -0.108), o + (0, -0.118, -0.140), o + (0.085, -0.105, -0.108)], 10), 0.0085, k=0.008, quita=True); B.cuerda(curva([o + (-0.055, -0.100, -0.140), o + (0, -0.112, -0.163), o + (0.055, -0.100, -0.140)], 8), 0.016, k=0.014); D.talla(B, 3800)
    for i in range(24):                                                         # rayos rectos y rayos de flama, uno y uno
        a = 2 * PI * i / 24; G = gira(0, np.degrees(-a) + 90); L = 0.155 if i % 2 else 0.120; onda = (lambda u: 0.022 * np.sin(u * 2 * PI)) if i % 2 else (lambda u: 0 * u); D.pon(hoja(lambda u, v: (onda(u) + (0.034 * (1 - u ** 1.4) + 0.001) * (v - 0.5) * 2, -0.010 * (1 - np.abs(2 * v - 1)), 0.270 + L * u), D.n(9, 4) if i % 2 else 3, 3, 0.022), o + (0, 0.018, 0), G, ac=i % 2)
    D.pon(tubo([(0, 0.055, 0.02), (0, 0.055, 0.40)], 0.022, D.n(9, 5))); D.pon(torno([(0.19, 0), (0.19, 0.022), (0.15, 0.040), (0.024, 0.045)], D.n(34, 10)), (0, 0.055, 0))


@obra("eclipse", "Cuatro minutos de noche", "marmol_negro+oro", "G", 2.9, "Los gallos cantaron dos veces ese día.", "noche honor")
def eclipse(D):
    o = V(0, 0, 0.56); a = np.arange(D.n(64, 20)) / D.n(64, 20) * 2 * PI; D.pon(torno([(0.02, -0.050), (0.18, -0.046), (0.30, -0.020), (0.322, 0.0), (0.30, 0.020), (0.18, 0.046), (0.02, 0.050)], D.n(56, 18)), o + (0, -0.030, 0), gira(90)); q = lambda r, s: np.stack([(r) * np.cos(a) + s, 0 * a, (r) * np.sin(a) + s], -1)
    D.pon(tubo(np.stack([0.355 * np.cos(a) + 0.030, 0 * a + 0.040, 0.355 * np.sin(a) + 0.030], -1) + o, 0.010 + 0.024 * np.clip(np.cos(a - PI / 4), 0, 1) ** 1.5, D.n(10, 5), cerrada=True), ac=1)
    for i in range(36): b = 2 * PI * i / 36 + PI / 4; L = 0.045 + 0.085 * max(0, np.cos(b - PI / 4)) ** 2 + 0.022 * (i % 3); d = V(np.cos(b), 0, np.sin(b)); p = o + (0.030, 0.040, 0.030) + d * 0.365; D.pon(tubo([p, p + d * L], [0.0075, 0.0012], 4, punta=False), ac=1)
    D.pon(tubo([(0, 0.045, 0.02), (0, 0.045, 0.24)], 0.036, D.n(12, 5))); D.pon(tubo([(0, 0.045, 0.22), (0, 0.0, 0.33)], 0.026, D.n(10, 5))); D.pon(bloque(0.46, 0.26, 0.055, 0.010), (0, 0.03, 0.0))


@obra("nube", "Nube de bolsillo", "aluminio+azul", "M", 0.84, "Para los días en que hace falta.", "agua juego")
def nube(D):
    B = D.masa((-0.44, 0.44), (-0.26, 0.26), (0.58, 1.02), 150); [B.elipse(c, r, k=0.035) for c, r in (((-0.24, 0.0, 0.735), (0.155, 0.145, 0.105)), ((-0.09, -0.04, 0.80), (0.170, 0.160, 0.150)), ((0.09, 0.02, 0.835), (0.165, 0.165, 0.160)), ((0.25, -0.02, 0.745), (0.150, 0.140, 0.110)), ((0.03, 0.10, 0.76), (0.20, 0.12, 0.11)), ((0.02, -0.12, 0.735), (0.16, 0.10, 0.095)))]; B.caja((0, 0, 0.55), (0.6, 0.5, 0.125), redondo=0.0, k=0.05, quita=True); D.talla(B, 3400)
    for i, x in enumerate(reparte(9, -0.30, 0.30)):
        for y in (-0.085, 0.075):
            j = 2 * i + (y > 0); z0 = 0.685; z1 = 0.16 + 0.20 * ((j * 7) % 10) / 10; X = x + 0.017 * (1 if y > 0 else -1); D.pon(tubo([(X, y, z0), (X, y, z1)], 0.0022, 3, punta=False), liso=130)
            for k in range(2 + j % 2): zz = z1 + (z0 - 0.06 - z1) * k / 2.6; D.pon(torno([(0.001, -0.026), (0.013, -0.013), (0.0145, -0.002), (0.008, 0.014), (0.001, 0.034)], D.n(8, 4)), (X, y, zz), ac=1)
    D.pon(tubo([(0.0, 0.0, 0.03), (0, 0, 0.72)], 0.0100, D.n(8, 4))); D.pon(torno([(0.30, 0), (0.30, 0.016), (0.26, 0.026), (0.22, 0.018), (0.02, 0.016)], D.n(40, 12)), esc=(1.15, 0.75, 1)); D.pon(lleva(torno([(0.235, 0.012), (0.23, 0.022), (0.02, 0.023)], D.n(36, 10)), esc=(1.12, 0.72, 1)), ac=1)


@obra("fulgurita", "Donde cayó el rayo", "vidrio_ambar", "M", 0.86, "La arena guardó el susto: esto es un relámpago, enterrado y vuelto vidrio.", "noche")
def fulgurita(D):
    r = D.r; B = D.masa((-0.34, 0.34), (-0.34, 0.34), (0, 1.0), 170); puntas = []
    def rama(p, d, l, g, n):                                                     # de arriba hacia abajo, a saltos, como busca tierra un rayo
        q = [p]
        for i in range(max(3, int(l / 0.075))): d = unitario(d + r.normal(0, 0.42, 3) * (1, 1, 0.5) - q[-1] * (1.6, 1.6, 0)); d[2] = -abs(d[2]) - 0.12; q.append(q[-1] + unitario(d) * 0.075)
        q = np.array(q); m = len(q); puntas.append(q[-1]) if n == 2 else None; g = g * np.interp(reparte(m), [0, 0.8, 1], [1, 0.62, 0.30]); B.cuerda(q, g, k=0.016)
        if n: [rama(q[j], unitario(V(np.cos(b := r.random() * 2 * PI), np.sin(b), -0.55)), l * (1 - j / m) * 0.75 + 0.08, g[j] * 0.72, n - 1) for j in range(1, m - 1, 2 if n > 1 else 3)]
    rama(V(0.02, 0, 0.965), V(-0.1, 0, -1), 0.86, 0.036, 2); f = puntas[0]; B.cuerda([f, (f + V(f[0], f[1], 0)) / 2 + (0.02, -0.01, 0), (f[0] * 0.7, f[1] * 0.7, 0.03)], [0.016, 0.030, 0.050], k=0.03); B.graba(lambda X, Y, Z: 0.0045 * np.sin(X * 90 + Z * 40) * np.sin(Y * 85 - Z * 55)); B.elipse((f[0] * 0.5, f[1] * 0.5, 0.0), (0.24, 0.22, 0.060), k=0.05); B.piso(); D.talla(B, 7600)


@obra("constelacion", "La Red", "hierro+luz", "M", 0.88, "Doce estrellas que los pescadores juntaron con el dedo.", "noche mar")
def constelacion(D):
    E = V((-0.36, 0.05, 0.52), (-0.21, -0.07, 0.70), (-0.05, 0.02, 0.86), (0.12, -0.06, 0.92), (0.27, 0.06, 0.78), (0.37, -0.03, 0.60), (0.24, 0.03, 0.44), (0.07, -0.05, 0.34), (-0.12, 0.04, 0.40), (-0.02, -0.01, 0.62), (0.13, 0.05, 0.64), (-0.40, -0.05, 0.30)); L = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 0), (1, 9), (9, 10), (10, 4), (8, 9), (6, 10), (2, 9), (10, 3), (7, 9), (0, 11)]
    for i, e in enumerate(E): g = 0.020 + 0.011 * ((i * 5) % 3); D.pon(bola(g * 0.80, D.n(12, 6)), e, ac=1); [D.pon(tubo([e - d * g * 1.7, e, e + d * g * 1.7], [0.0008, g * 0.30, 0.0008], 4, punta=False), ac=1) for d in np.eye(3)]
    for a, b in L: d = unitario(E[b] - E[a]); D.pon(tubo([E[a] + d * 0.030, E[b] - d * 0.030], 0.0036, 4, punta=False), liso=130)
    for i in (11, 8, 7, 6, 5): e = E[i]; D.pon(tubo(curva([(e[0] * 0.62, e[1], 0.018), (e[0] * 0.85, e[1], e[2] * 0.5), e - (0, 0, 0.022)], D.n(10, 4)), 0.0058, D.n(6, 3)))
    D.pon(torno([(0.30, 0), (0.30, 0.014), (0.27, 0.024), (0.02, 0.026)], D.n(40, 12)), esc=(1.1, 0.62, 1))
