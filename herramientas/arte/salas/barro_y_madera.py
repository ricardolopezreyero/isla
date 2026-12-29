# RLR · Isla La Encantada — Ricardo López Reyero
# Sala de la casa: lo que hay en cualquier cocina, patio o muelle, hecho en serio. Humor sí; chiste no.
import numpy as np
from salas import obra
from taller import GIRA_VIVO, JUNCO, JUNCO_B, PENDULO, PI, bloque, bola, curva, esfera_fibo, gira, hacia, hoja, junta, lleva, placa, reparte, torno, tubo, unitario

_RLR = "Ricardo López Reyero"
V = lambda *a: np.array(a, float)
aro = lambda n: np.arange(n) / n * 2 * PI
GRANO = (np.array([(0, -1, -1), (0, 1, -1), (0, 1, 1), (0, -1, 1), (1, -0.55, -0.6), (1, 0.55, -0.6), (1, 0.55, 0.6), (1, -0.55, 0.6)], float), np.array([(0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7), (4, 5, 6), (4, 6, 7)]))      # un grano de maíz
ESPINA = (np.array([(0.0045, 0, 0), (-0.0025, 0.004, 0), (-0.0025, -0.004, 0), (0, 0, 0.030)]), np.array([(0, 1, 3), (1, 2, 3), (2, 0, 3), (0, 2, 1)]))


@obra("vecinos", "Columna de vecinos", "cedro+oro", "G", 4.2, "El de abajo dice que no pesa. El de arriba dice que se ve el mar.", "selva llegada honor")
def vecinos(D):
    B = D.masa((-0.20, 0.20), (-0.20, 0.20), (0, 1.0), 220)                       # un solo tronco: tortuga, sapo, tapir y búho, cada uno sentado en el de abajo
    B.elipse((0, 0.01, 0.105), (0.155, 0.150, 0.085), k=0.01); B.graba(lambda X, Y, Z: -0.0055 * (np.abs(((np.arctan2(X, -Y) * 9 / (2 * PI)) % 1) - 0.5) > 0.44) * (Z > 0.09) * (Z < 0.19) - 0.005 * (np.abs(Z - 0.095) < 0.005)); B.elipse((0, -0.150, 0.080), (0.046, 0.055, 0.044), k=0.02)
    for s in (-1, 1): B.elipse((s * 0.120, -0.095, 0.035), (0.050, 0.050, 0.035), k=0.02); B.elipse((s * 0.115, 0.095, 0.035), (0.050, 0.045, 0.035), k=0.02)
    B.elipse((0, 0.0, 0.285), (0.135, 0.125, 0.110), k=0.012); B.elipse((0, -0.055, 0.330), (0.122, 0.090, 0.070), k=0.03); B.cuerda(curva([(-0.110, -0.085, 0.315), (0, -0.150, 0.300), (0.110, -0.085, 0.315)], 12), 0.0060, k=0.005, quita=True)
    for s in (-1, 1): B.elipse((s * 0.070, -0.070, 0.398), (0.034, 0.032, 0.030), k=0.012); B.elipse((s * 0.120, -0.050, 0.225), (0.046, 0.072, 0.050), k=0.018); B.hueso((s * 0.075, -0.115, 0.260), (s * 0.055, -0.140, 0.195), 0.024, 0.026, k=0.012)
    B.elipse((0, 0.015, 0.535), (0.115, 0.110, 0.135), k=0.014); B.elipse((0, -0.045, 0.630), (0.082, 0.090, 0.070), k=0.03); B.cuerda(curva([(0, -0.100, 0.640), (0, -0.155, 0.600), (0, -0.165, 0.530)], 10), np.linspace(0.044, 0.022, 10), k=0.022)
    for s in (-1, 1): B.elipse((s * 0.076, -0.005, 0.690), (0.024, 0.018, 0.036), gira(0, s * 22), k=0.01); B.hueso((s * 0.082, -0.050, 0.560), (s * 0.060, -0.095, 0.425), 0.034, 0.028, k=0.015); B.elipse((s * 0.100, 0.0, 0.445), (0.040, 0.075, 0.040), k=0.015)
    B.elipse((0, 0.005, 0.815), (0.100, 0.092, 0.115), k=0.014); B.elipse((0, -0.012, 0.915), (0.098, 0.082, 0.070), k=0.02); [B.elipse((s * 0.042, -0.078, 0.925), (0.040, 0.026, 0.040), k=0.008) for s in (-1, 1)]; [B.hueso((s * 0.062, -0.020, 0.955), (s * 0.088, -0.028, 0.998), 0.024, 0.006, k=0.015) for s in (-1, 1)]
    for s in (-1, 1): B.elipse((s * 0.094, 0.005, 0.800), (0.026, 0.074, 0.105), gira(8), k=0.008)
    B.graba(lambda X, Y, Z: -0.0045 * (np.abs(((Z * 26 + np.abs(((X * 24) % 1) - 0.5) * 1.1) % 1) - 0.5) < 0.12) * (Z > 0.72) * (Z < 0.87) * (Y < 0.03)); B.piso(); D.talla(B, 9200, alisa=0.6)
    D.pon(torno([(0.020, 0), (0.001, 0.045)], D.n(8, 4)), (0, -0.092, 0.902), hacia((0, -0.8, -0.6)), ac=1)
    for x, y, z, g in ((0.042, -0.104, 0.926, 0.016), (0.070, -0.100, 0.402, 0.014), (0.046, -0.118, 0.660, 0.0105), (0.030, -0.194, 0.092, 0.0080)): [D.pon(bola(g, D.n(9, 5)), (s * x, y, z), ac=1) for s in (-1, 1)]


@obra("caserio", "Todos quieren ver el mar", "barro_claro+azul", "M", 0.72, "Cada quien subió su casa un poquito más que el vecino.", "mar honor")
def caserio(D):
    r = D.r; B = D.masa((-0.42, 0.42), (-0.34, 0.34), (0, 0.72), 130); B.forma(lambda X, Y, Z: np.maximum(np.hypot(X * 0.95, Y * 1.1) - (0.40 - 0.42 * Z + 0.022 * np.sin(np.arctan2(Y, X) * 7 + Z * 9)), Z - 0.62), (-0.42, -0.34, 0), (0.42, 0.34, 0.66), k=0.0); B.graba(lambda X, Y, Z: 0.006 * np.sin(Z * 70 + 3 * np.sin(X * 9))); B.piso(); D.talla(B, 1600)
    for i in range(19 if D.cerca else 13):
        t = i / 18; a = 2.399 * i + 0.3; R = 0.375 * (1 - t) ** 0.62 * (0.94 + 0.06 * np.cos(i)); z = 0.08 + 0.60 * t; w, d, h = 0.105 + 0.035 * r.random(), 0.105 + 0.03 * r.random(), 0.095 + 0.055 * r.random(); G = gira(0, 0, np.degrees(a) + 90 + 9 * np.sin(i * 2.0)); o = V(R * 0.86 * np.cos(a), R * 0.80 * np.sin(a), z); pon = lambda m, e, H=None, **k: D.pon(m, o + G @ V(*e), G if H is None else G @ H, **k)
        pon(bloque(w, d, h * 1.7, 0.006), (0, 0, -h * 0.35)); tipo = i % 3
        if tipo == 0: pon(hoja(lambda u, v: ((u - 0.5) * w * 1.0, d * 0.5 * np.cos(PI * v), d * 0.42 * np.sin(PI * v)), 3, D.n(8, 4), 0.010), (0, 0, h * 0.5))      # bóveda
        elif tipo == 1: pon(lleva(placa([(-d * 0.60, 0), (d * 0.60, 0), (0, d * 0.42)], w * 1.12, 0.003), (0, 0, -w * 0.56), gira(90, 0, 90)), (0, 0, h * 0.495))
        else: [pon(bloque(*m, 0.003), e) for m, e in (((w, 0.012, 0.020), (0, d / 2 - 0.006, h * 0.5 + 0.008)), ((w, 0.012, 0.020), (0, -d / 2 + 0.006, h * 0.5 + 0.008)), ((0.012, d, 0.020), (w / 2 - 0.006, 0, h * 0.5 + 0.008)), ((0.012, d, 0.020), (-w / 2 + 0.006, 0, h * 0.5 + 0.008)))]
        if D.cerca: pon(bloque(0.026, 0.008, 0.050, 0.002), (-w * 0.20, -d / 2 - 0.001, -h * 0.20), ac=1); pon(bloque(0.024, 0.008, 0.024, 0.002), (w * 0.22, -d / 2 - 0.001, h * 0.12), ac=1)
    D.pon(torno([(0.036, 0.62), (0.036, 0.90), (0.044, 0.905), (0.044, 0.915), (0.030, 0.920), (0.028, 0.955), (0.012, 0.990), (0.001, 0.998)], D.n(14, 7)), (0.0, 0, 0)); D.pon(bloque(0.018, 0.080, 0.032, 0.002), (0, 0, 0.86), ac=1)


@obra("barco_papel", "Tarea de tercero de primaria", "ceramica+azul", "C", 0.24, "Aguantó tres charcos y un aguacero.", "juego mesa mar")
def barco_papel(D):
    L, A, h = 0.62, 0.23, 0.36                                                     # cada cara es un doblez recto: papel, pero de porcelana
    p = dict(pr=V(L, 0, 0.62), po=V(-L, 0, 0.62), q1=V(0.30, 0, 0.055), q2=V(-0.30, 0, 0.055), a=V(0, -A, 0.42), b=V(0, A, 0.42), m=V(0, 0, 1.0), a0=V(0, -A * 0.62, 0.07), b0=V(0, A * 0.62, 0.07), v1=V(0.27, 0, 0.45), v2=V(-0.27, 0, 0.45))
    def cara(*k, g=0.018):
        P = [p[i] if isinstance(i, str) else i for i in k]; n = unitario(np.cross(P[1] - P[0], P[2] - P[0])) * g / 2; v = np.array([q + n for q in P] + [q - n for q in P]); m = len(P); f = [(0, i, i + 1) for i in range(1, m - 1)] + [(m, m + i + 1, m + i) for i in range(1, m - 1)] + [t for i in range(m) for t in ((i, m + i, m + (i + 1) % m), (i, m + (i + 1) % m, (i + 1) % m))]; D.pon((v, np.array(f)), liso=5)
    for s in ("a", "b"): s0 = s + "0"; cara("pr", s, s0, "q1"); cara("po", s, s0, "q2"); cara("q1", s0, "q2"); w = V(0, 0.018 if s == "a" else -0.018, 0); cara("m", V(0.27, 0, 0.44) + (p[s] * V(0, 0.55, 0)), p[s] * V(1, 0.72, 1) + (0, 0, -0.06), V(-0.27, 0, 0.44) + (p[s] * V(0, 0.55, 0)))
    for s in ("a", "b"): d = V(0, -0.012 if s == "a" else 0.012, 0); [D.pon(tubo([p[s] * V(1, 1, 1) + d + (0, 0, -0.045), p[e] * V(0.94, 1, 1) + d + (0, 0, -0.048)], 0.0075, 4), ac=1) for e in ("pr", "po")]
    for i in range(4): z = 0.86 - 0.085 * i; w = (1.0 - z) * 0.40; y = -(1.0 - z) / 0.56 * A * 0.55 - 0.017; D.pon(tubo([(-w, y * 0.96, z), (w, y * 0.96, z)], 0.0045, 4), ac=1)
    D.pon(torno([(0.20, 0), (0.20, 0.018), (0.12, 0.034), (0.06, 0.06), (0.05, 0.075)], D.n(32, 10)), esc=(1.6, 0.85, 1))


@obra("tres_bocas", "El que nunca se pone de acuerdo", "barro_negro", "C", 0.30, "Tres bocas y una sola panza. En la familia todos conocemos uno.", "mesa")
def tres_bocas(D):
    B = D.masa((-0.42, 0.42), (-0.42, 0.42), (0, 1.0), 150); B.elipse((0, 0, 0.29), (0.32, 0.32, 0.275), k=0.01); B.hueso((0, 0, 0.02), (0, 0, 0.05), 0.15, 0.14, k=0.05)
    for i, (h, g) in enumerate(((0.99, 0.058), (0.80, 0.066), (0.68, 0.074))):
        a = PI / 6 + 2 * PI * i / 3; d = V(np.cos(a), np.sin(a), 0); c = curva([d * 0.10 + (0, 0, 0.46), d * 0.125 + (0, 0, 0.60), d * (0.15 + 0.03 * i) + (0, 0, h - 0.09), d * (0.21 + 0.07 * i) + (0, 0, h - 0.015)], 14); B.cuerda(c, np.interp(reparte(14), [0, 0.3, 0.8, 1], [g * 1.5, g, g * 0.92, g * 1.28]), k=0.07); e = unitario(c[-1] - c[-3]); B.cuerda([c[-6], c[-1], c[-1] + e * 0.10], [g * 0.52, g * 0.86, g * 1.25], k=0.006, quita=True)
    B.graba(lambda X, Y, Z: -0.0050 * (np.abs(((np.arctan2(Y, X) * 3 / PI + 0.35 * np.sin(Z * 26)) % 0.5) - 0.25) < 0.045) * (Z > 0.13) * (Z < 0.42) - 0.005 * ((np.abs(Z - 0.44) < 0.006) | (np.abs(Z - 0.115) < 0.006))); B.piso(0.01); D.talla(B, 5000)


@obra("canasta", "Canasta que aprendió a pararse", "bronce+cuerda", "M", 0.66, "La tejieron al revés y le gustó.", "")
def canasta(D):
    perfil = lambda z: 0.17 + 0.17 * np.sin(PI * np.clip(z, 0, 1) ** 0.85) ** 1.1 + 0.055 * np.clip(z - 0.78, 0, 1) / 0.22; n = 13
    for s in (-1, 1):                                                           # trece tiras de ida y trece de vuelta, por arriba y por abajo
        for i in range(n):
            z = reparte(D.n(34, 14)); a = 2 * PI * i / n + s * 1.35 * z; f = 0.0125 * s * np.cos(1.35 * n * z); R = perfil(z) + f; c = np.stack([R * np.cos(a), R * np.sin(a), 0.03 + 0.93 * z], -1); D.pon(tubo(c, 1.0, seccion=[(0.0062, 0.0185), (-0.0062, 0.0185), (-0.0062, -0.0185), (0.0062, -0.0185)], arriba=np.stack([np.cos(a), np.sin(a), 0 * a], -1), punta=False), ac=1 if (i % 5 == 0) else 0, liso=30)
    for z in (0.02, 0.965): R = perfil(np.clip((z - 0.03) / 0.93, 0, 1)); a = aro(D.n(60, 20)); [D.pon(tubo(np.stack([(R + 0.012 * np.cos(a * 15 + p)) * np.cos(a), (R + 0.012 * np.cos(a * 15 + p)) * np.sin(a), z + 0.012 * np.sin(a * 15 + p)], -1), 0.0125, D.n(6, 3), cerrada=True)) for p in ((0, PI) if D.cerca else (0,))]


@obra("dos_sillas", "Silla para dos lunas", "parota+oro", "G", 2.5, "Una para la que se va y otra para la que llega.", "noche calma")
def dos_sillas(D):
    for s in (-1, 1):
        G = gira(0, 0, s * 17); o = V(s * 0.215, 0, 0); pon = lambda m, e, H=None, **k: D.pon(m, o + G @ V(*e), G if H is None else G @ H, **k)
        for x in (-1, 1): pon(tubo(curva([(x * 0.125, -0.135, 0.0), (x * 0.118, -0.125, 0.16), (x * 0.120, -0.120, 0.285)], D.n(7, 4)), [0.017 + 0.007 * q for q in reparte(D.n(7, 4))], D.n(9, 4)), (0, 0, 0)); pon(tubo(curva([(x * 0.130, 0.155, 0.0), (x * 0.116, 0.125, 0.28), (x * 0.108, 0.150, 0.52), (x * 0.055, 0.185, 0.70)], D.n(14, 6)), np.interp(reparte(D.n(14, 6)), [0, 0.4, 1], [0.017, 0.024, 0.016]), D.n(9, 4)), (0, 0, 0))
        pon(hoja(lambda u, v: ((v - 0.5) * 0.31 * (1 - 0.08 * u), -0.155 + 0.31 * u, 0.300 - 0.020 * np.sin(PI * u) * np.sin(PI * v)), D.n(9, 4), D.n(9, 4), 0.032), (0, 0, 0)); [pon(tubo([(x0, y0, z), (x1, y1, z)], 0.0095, D.n(6, 4)), (0, 0, 0)) for x0, y0, x1, y1, z in ((-0.12, -0.127, 0.12, -0.127, 0.13), (-0.12, 0.135, 0.12, 0.135, 0.17), (-0.121, -0.127, -0.121, 0.140, 0.10), (0.121, -0.127, 0.121, 0.140, 0.10))]
        c = V(0, 0.190, 0.830 if s < 0 else 0.795); q = reparte(D.n(26, 9), 0.42, 2 * PI - 0.42); R = 0.165; ext = np.stack([R * np.cos(q), R * np.sin(q)], -1); k0 = np.arctan2(R * np.sin(0.42), R * np.cos(0.42) - 0.060); r1 = np.hypot(R * np.sin(0.42), R * np.cos(0.42) - 0.060); q2 = reparte(D.n(26, 9), 2 * PI - k0, k0)[1:-1]; inte = np.stack([0.060 + r1 * np.cos(q2), r1 * np.sin(q2)], -1)
        pon(lleva(placa(np.concatenate([ext, inte]) * (1, 1), 0.034, 0.006), (0, 0, -0.017), gira(82, 0, 0)), c, gira(0, -34 if s < 0 else 34, 0) @ gira(0, 0 if s < 0 else 180, 0)); pon(bola(0.017, D.n(10, 5)), c + (0.03 * -s, -0.028, 0.0), ac=1)
    D.pon(torno([(0.44, -0.03), (0.44, 0.0), (0.42, 0.010), (0.02, 0.010)], D.n(50, 16)), esc=(1, 0.62, 1))


@obra("llave", "La llave de la casa de antes", "hierro+oro", "G", 2.6, "La casa ya no está. La llave todavía abre.", "llegada honor")
def llave(D):
    G = gira(0, 13); o = V(0, 0, 0); pon = lambda m, e=(0, 0, 0), H=None, **k: D.pon(m, G @ V(*e), G if H is None else G @ H, **k)
    pon(torno([(0.030, 0.02), (0.030, 0.30), (0.026, 0.52), (0.040, 0.545), (0.040, 0.565), (0.028, 0.58), (0.042, 0.60), (0.046, 0.62), (0.030, 0.645), (0.026, 0.68)], D.n(18, 7)))
    for (x0, x1, z0, z1) in ((0.02, 0.165, 0.055, 0.115), (0.02, 0.120, 0.135, 0.175), (0.02, 0.175, 0.195, 0.255), (0.115, 0.175, 0.105, 0.130), (0.130, 0.175, 0.175, 0.200)): pon(bloque(x1 - x0, 0.034, z1 - z0, 0.005), ((x0 + x1) / 2, 0, (z0 + z1) / 2))
    a = [(-0.150, 0.66), (0.150, 0.66), (0.150, 0.86), (0.190, 0.86), (0.0, 1.0), (-0.190, 0.86), (-0.150, 0.86)]; b = V(*[(x, 0, z) for x, z in a]); m = len(b)                             # el ojo de la llave es una casa
    for i in range(m): p, q = b[i], b[(i + 1) % m]; pon(tubo([p, q], 0.0215, D.n(9, 5)))
    [pon(bola(0.0245, D.n(9, 5)), p) for p in b]; pon(tubo([(0.095, 0, 0.93), (0.095, 0, 1.0)], 0.017, D.n(8, 4))); pon(lleva(placa([(-0.034, 0), (0.034, 0), (0.034, 0.095), (0.0, 0.125), (-0.034, 0.095)], 0.020, 0.003), giro=gira(90)), (0, 0.010, 0.675), ac=1)
    pon(tubo([(-0.150, 0, 0.790), (0.150, 0, 0.790)], 0.0045, 4), ac=1)
    for x in (-0.085, 0.085): [pon(tubo([(x - 0.026, 0, z), (x + 0.026, 0, z)], 0.0060, 4), ac=1) for z in (0.765, 0.815)]; [pon(tubo([(x + s * 0.026, 0, 0.765), (x + s * 0.026, 0, 0.815)], 0.0060, 4), ac=1) for s in (-1, 1)]
    D.pon(bloque(0.40, 0.24, 0.07, 0.012), (0.03, 0, 0.0)); D.pon(torno([(0.055, 0.03), (0.050, 0.045), (0.034, 0.050)], D.n(16, 6)))


@obra("libro_ola", "Página 114", "travertino", "M", 0.52, "En esa página empezó a subir la marea.", "mar calma")
def libro_ola(D):
    for s in (-1, 1):
        for k in range(9 if D.cerca else 4):                                       # las hojas de la derecha se levantan y rompen como ola
            t = k / (8 if D.cerca else 3); L = 0.56
            if s < 0: fn = lambda u, v: (-L * u, (v - 0.5) * 0.72, 0.070 + 0.022 * k * (1 if D.cerca else 2.6) * (1 - 0.35 * u) + 0.050 * np.sin(PI * np.clip(u * 1.1, 0, 1)) - 0.030 * u)
            else:
                w = 0.10 + 2.75 * t ** 1.4; fn = lambda u, v: (lambda a: (L * u * (1 - 0.28 * t) * np.cos(a * u) * (1 - 0.18 * t * u), (v - 0.5) * 0.72 * (1 - 0.05 * t * u), 0.075 + 0.010 * k + L * u * np.sin(np.minimum(a * u, 2.2) * 0.86) * (0.96) + 0.030 * np.sin(PI * u) + 0.012 * t * np.sin(v * 9) * u))(w)
            D.pon(hoja(fn, D.n(17, 7), D.n(6, 3), 0.0125), liso=60)
    D.pon(bloque(1.22, 0.78, 0.030, 0.008), (0, 0, 0.050)); D.pon(bloque(0.09, 0.78, 0.060, 0.014), (0, 0, 0.045)); D.pon(bloque(1.02, 0.60, 0.05, 0.010), (0, 0, 0.012))


@obra("almohada", "Domingo por la tarde", "marmol+negro", "C", 0.22, "La piedra es la almohada. El descanso es la bola.", "calma mesa")
def almohada(D):
    def alm(u, v): x, y = 2 * u - 1, 2 * v - 1; e = (1 - np.abs(x) ** 3.2) * (1 - np.abs(y) ** 3.2); return x, y, e
    hunde = lambda x, y: 0.30 * np.exp(-((x * 0.62 - 0.06) ** 2 + (y * 0.46 + 0.0) ** 2) / 0.030)
    for s in (-1, 1):
        def f(u, v): x, y, e = alm(u, v); pin = 1 - 0.10 * (1 - x * x) * (np.abs(y) ** 3) ; pin2 = 1 - 0.10 * (1 - y * y) * (np.abs(x) ** 3); arr = 0.016 * np.sin(np.arctan2(y, x) * 14) * np.clip(np.hypot(x, y) - 0.35, 0, 1) * np.clip(e * 2, 0, 1); return x * 0.62 * pin2, y * 0.46 * pin, 0.30 + s * (0.27 if s > 0 else 0.29) * np.clip(e, 0, 1) ** 0.62 + arr - (hunde(x, y) if s > 0 else 0)
        D.pon(hoja(f, D.n(34, 12), D.n(28, 10), 0.012), liso=100)
    q = reparte(D.n(18, 6), -1, 1); b = np.concatenate([np.stack([q, -1 + 0 * q], -1)[:-1], np.stack([1 + 0 * q, q], -1)[:-1], np.stack([-q, 1 + 0 * q], -1)[:-1], np.stack([-1 + 0 * q, -q], -1)[:-1]]); x, y = b.T; c = np.stack([x * 0.62 * (1 - 0.10 * (1 - y * y) * np.abs(x) ** 3), y * 0.46 * (1 - 0.10 * (1 - x * x) * np.abs(y) ** 3), 0 * x + 0.30], -1); D.pon(tubo(c, 0.016, D.n(6, 4), cerrada=True)); D.pon(bola(0.235, D.n(34, 12)), (0.06, 0, 0.60), ac=1)


@obra("mazorca", "La primera del año", "onix+verde", "M", 0.66, "Doscientos cincuenta soles chiquitos, formados.", "selva sol")
def mazorca(D):
    rad = lambda t: 0.115 * np.sin(PI * (0.20 + 0.76 * t)) ** 0.62; D.pon(torno([(rad(t) * 0.93, 0.13 + 0.80 * t) for t in reparte(D.n(16, 7))], D.n(20, 8))); f, m = (21, 12) if D.cerca else (8, 6)
    for i in range(f):
        t = (i + 0.5) / f; R = rad(t); z = 0.13 + 0.80 * t; h = 0.80 / f
        for j in range(m): a = 2 * PI * j / m; w = R * 2 * PI / m; d = V(np.cos(a), np.sin(a), 0); D.pon(GRANO, d * R * 0.90 + (0, 0, z), gira(0, 0, np.degrees(a)), (0.026, w * 0.50, h * 0.52), liso=180)
    for k in range(6):
        a = 2 * PI * k / 6 + 0.3; L = 0.60 - 0.09 * (k % 3); G = gira(0, 0, np.degrees(a)); abre = 0.16 + 0.17 * (k % 3); D.pon(hoja(lambda u, v: (0.05 + 0.095 * np.sin(PI * 0.5 * np.clip(u * 3, 0, 1)) + abre * u ** 2.2 - 0.05 * (np.abs(2 * v - 1)) ** 2 * (1 - u), (0.115 * np.sin(PI * np.clip(0.16 + 0.83 * u, 0, 1)) ** 0.7) * (v - 0.5) * 2, 0.07 + L * u - 0.16 * abre * u ** 5), D.n(14, 6), D.n(9, 4), 0.010), (0, 0, 0), G, ac=1, liso=70)
    for k in range(16 if D.cerca else 5): a = 2.4 * k; D.pon(tubo(curva([(0.012 * np.cos(a), 0.012 * np.sin(a), 0.92), (0.03 * np.cos(a), 0.03 * np.sin(a), 0.98), (0.09 * np.cos(a), 0.09 * np.sin(a), 0.985 - 0.02 * (k % 3))], 5), 0.0036, 3), ac=0)
    D.pon(torno([(0.17, 0), (0.17, 0.02), (0.10, 0.04), (0.055, 0.075), (0.050, 0.12)], D.n(30, 10)), ac=1)


@obra("biznagas", "Cumpleaños en el desierto", "ceramica_celadon+coral", "C", 0.26, "Florecen un solo día y ese día invitan a todos.", "flor mesa")
def biznagas(D):
    D.pon(torno([(0.30, 0.0), (0.36, 0.03), (0.39, 0.14), (0.41, 0.17), (0.385, 0.185), (0.365, 0.165), (0.02, 0.160)], D.n(32, 14)), esc=(1.12, 0.80, 1))
    for (x, y, r, h, n, fl) in ((-0.16, 0.06, 0.155, 0.82, 11, 1), (0.17, 0.05, 0.175, 0.40, 13, 3), (0.02, -0.17, 0.115, 0.27, 9, 1), (0.33, -0.10, 0.065, 0.17, 7, 0)):
        t = reparte(D.n(11, 6), 0, 1); al = h if h > 0.5 else h; pf = [(r * np.clip(np.sin(PI * (0.14 + 0.86 * q)) if h < 0.5 else min(1, 0.72 + q * 2) * np.clip((1 - q) * 5, 0, 1) ** 0.5, 0.02, 1), 0.155 + al * q * (0.98)) for q in t]; D.pon(torno(pf, n * (3 if D.cerca else 2), lambda R, Z, a: (R * (1 + 0.115 * np.cos(a * n)), Z)), (x, y, 0), liso=60)
        for k in range(0, n if D.cerca else 0):
            for q in reparte(4 if h > 0.5 else 3, 0.14 + 0.08 * (k % 2), 0.78 + 0.08 * (k % 2)): R = np.interp(q, t, [p[0] for p in pf]) * 1.10; a = 2 * PI * k / n; p = V(x + R * np.cos(a), y + R * np.sin(a), 0.155 + al * q); d = V(np.cos(a), np.sin(a), 0.4); D.pon(ESPINA, p - d * 0.003, hacia(d), liso=180)
        for k in range(fl): c = V(x + (0.055 * np.cos(2.1 * k + 0.4) if fl > 1 else 0), y + (0.055 * np.sin(2.1 * k + 0.4) if fl > 1 else 0), 0.155 + al * 0.965); e = 1.0 if fl == 1 else 0.70; D.pon(torno([(0.012, -0.01), (0.030, 0.015), (0.085, 0.055), (0.080, 0.062), (0.026, 0.030), (0.003, 0.024)], D.n(14, 7), lambda R, Z, a: (R * (1 + 0.22 * np.cos(a * 7) * (R > 0.05)), Z)), c, gira(0, 14 * (k - 1) if fl > 1 else 0), e, ac=1); D.pon(bola(0.018, D.n(8, 5)), c + (0, 0, 0.040 * e), None, e)


@obra("arbol_pajaros", "Cuando aplaudes", "corten+negro", "G", 3.5, "Parecen hojas hasta que alguien aplaude.", "selva llegada")
def arbol_pajaros(D):
    r = D.r; puntas = []
    def rama(p, d, l, g, n):
        q = curva([p, p + d * l * 0.5 + r.normal(0, 0.022, 3), p + unitario(d + V(0, 0, 0.18)) * l], D.n(8, 4)); D.pon(tubo(q, np.linspace(g, g * 0.62, len(q)), D.n(9 if n > 2 else 6, 4))); e = unitario(q[-1] - q[-2])
        if n == 0: puntas.append((q[-1], e)); return
        m = 3 if n == 3 else 2; b = r.random() * 6; X, Y = hacia(e)[:, 0], hacia(e)[:, 1]
        for i in range(m): a = b + 2 * PI * i / m; rama(q[-1], unitario(e + (X * np.cos(a) + Y * np.sin(a)) * (0.62 + 0.18 * r.random())), l * 0.74, g * 0.62, n - 1)
    rama(V(0, 0, 0.0), V(0.05, 0, 1.0), 0.36, 0.036, 3); D.pon(torno([(0.18, -0.02), (0.18, 0.004), (0.10, 0.016), (0.045, 0.05), (0.035, 0.09)], D.n(32, 10)))
    for i, (p, e) in enumerate(puntas):                                          # unos posados, otros ya abriendo las alas
        for j in range(3 if D.cerca else 2):
            a = 2.1 * i + 2.3 * j; f = unitario(V(np.cos(a), np.sin(a), 0.25)); o = p + f * (0.020 + 0.055 * j) + (0, 0, 0.020 + 0.030 * j); G = hacia(f); s = 0.72 + 0.12 * (j % 2); D.pon(tubo([o - f * 0.045 * s, o - f * 0.012 * s, o + f * 0.020 * s, o + f * 0.042 * s], np.array([0.0025, 0.0125, 0.0130, 0.0035]) * s, 5 if D.cerca else 3, punta=False), ac=(i + j) % 2, liso=100)
            for k in (-1, 1): al = (0.35 + 0.75 * ((i * 3 + j) % 4) / 3); w = [V(0, 0, 0.020), V(0.030 * k, 0.012, 0.012), V(0.074 * k * np.cos(al), 0.074 * np.sin(al), -0.018), V(0.022 * k, 0.004, -0.018)]; w = np.array(w) * s; v = np.concatenate([w + (0, 0.0018, 0), w - (0, 0.0018, 0)]); D.pon((v, np.array([(0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6), (0, 4, 5), (0, 5, 1), (1, 5, 6), (1, 6, 2), (2, 6, 7), (2, 7, 3), (3, 7, 4), (3, 4, 0)])), o, G, ac=(i + j) % 2, liso=130)


@obra("farito", "El último en dormirse", "yeso+luz", "M", 0.82, "Le quedó chica la isla y se subió a una piedra.", "mar noche")
def farito(D):
    B = D.masa((-0.34, 0.34), (-0.30, 0.30), (0, 0.42), 130); r = D.r; [B.caja((0.215 * np.cos(a := 2.4 * i) * (0.45 + 0.55 * (i % 3) / 2), 0.185 * np.sin(a) * (0.45 + 0.55 * (i % 3) / 2), 0.05 + 0.055 * (2 - i % 3)), (0.085 + 0.03 * r.random(), 0.075, 0.075 + 0.04 * r.random()), gira(38 * r.random() - 12, 34 * r.random() - 17, 90 * r.random()), redondo=0.014, k=0.010) for i in range(12)]; B.elipse((0, 0, 0.10), (0.18, 0.17, 0.13), k=0.02); B.graba(lambda X, Y, Z: 0.004 * np.sin(Z * 110 + 14 * X) + 0.004 * np.sin(X * 60) * np.sin(Y * 70)); B.piso(); D.talla(B, 2800)
    D.pon(torno([(0.095, 0.20), (0.088, 0.30), (0.070, 0.52), (0.060, 0.74), (0.066, 0.755), (0.092, 0.775), (0.092, 0.790), (0.050, 0.792)], D.n(28, 9))); [D.pon(torno([(np.interp(z, [0.3, 0.74], [0.088, 0.060]) + 0.003, z), (np.interp(z, [0.3, 0.74], [0.088, 0.060]) + 0.0055, z + 0.010), (np.interp(z, [0.3, 0.74], [0.088, 0.060]) + 0.003, z + 0.020)], D.n(28, 9))) for z in (0.38, 0.50, 0.62)]
    D.pon(torno([(0.038, 0.792), (0.042, 0.80), (0.042, 0.875), (0.036, 0.885)], D.n(18, 7)), ac=1); D.pon(torno([(0.056, 0.882), (0.058, 0.892), (0.040, 0.930), (0.014, 0.950), (0.008, 0.985), (0.001, 0.998)], D.n(22, 8))); a = aro(D.n(28, 10)); [D.pon(tubo(np.stack([0.088 * np.cos(a), 0.088 * np.sin(a), 0 * a + z], -1), 0.0040, 4, cerrada=True)) for z in (0.815, 0.838)]
    for i in range(12): b = 2 * PI * i / 12; D.pon(tubo([(0.088 * np.cos(b), 0.088 * np.sin(b), 0.785), (0.088 * np.cos(b), 0.088 * np.sin(b), 0.838)], 0.0034, 3)); D.pon(tubo([(0.045 * np.cos(b), 0.045 * np.sin(b), 0.79), (0.045 * np.cos(b), 0.045 * np.sin(b), 0.888)], 0.0034, 3)) if i % 2 else None
    for i, (z, b) in enumerate(((0.44, -1.2), (0.56, -2.0), (0.68, -1.4))): R = np.interp(z, [0.3, 0.74], [0.088, 0.060]); D.pon(bloque(0.022, 0.012, 0.034, 0.003), (R * np.cos(b), R * np.sin(b), z), gira(0, 0, np.degrees(b) + 90), ac=1)
    D.pon(lleva(placa([(-0.024, 0), (0.024, 0), (0.024, 0.05), (0.014, 0.068), (-0.014, 0.068), (-0.024, 0.05)], 0.014, 0.003), giro=gira(90)), (0.0, -0.083, 0.262))


@obra("huaraches", "Vuelvo en diez minutos", "cedro+cuerda", "C", 0.16, "Los dejó en la orilla. Eso fue ayer.", "mar mesa")
def huaraches(D):
    for s, o, g in ((-1, V(-0.42, 0.05, 0), 10), (1, V(0.40, -0.12, 0.0), -24)):
        G = gira(0, 0, g); pol = curva([(-0.19 * s, 0.86), (0.10 * s, 0.98), (0.30 * s, 0.70), (0.29 * s, 0.30), (0.19 * s, -0.18), (0.24 * s, -0.66), (0.10 * s, -0.94), (-0.14 * s, -0.90), (-0.22 * s, -0.52), (-0.17 * s, -0.08), (-0.29 * s, 0.42)], D.n(44, 16), True) * 0.78; suela = placa(pol, 0.10, 0.018); D.pon(suela, o, G @ gira(0, 0, 180)); D.pon(lleva(placa(pol * 0.93, 0.035, 0.010), (0, 0, 0.098)), o, G @ gira(0, 0, 180))
        pon = lambda pts, r, ac=1: D.pon(tubo(curva([o + G @ V(-x, -y, z) for x, y, z in pts], D.n(14, 6)), r, D.n(6, 4), ), ac=ac)
        for k in range(5): y0 = 0.12 + 0.105 * k; h = 0.36 - 0.035 * k; w = 0.225; pon([(-w * s, y0 + (0.10 if k % 2 else -0.02), 0.10), (-w * 0.6 * s, y0 + 0.05, h * 0.85), (0, y0 + 0.02, h + 0.02 * (k % 2)), (w * 0.62 * s, y0 + 0.0, h * 0.85), (w * s, y0 + (-0.02 if k % 2 else 0.10), 0.10)], 0.024)
        for k in range(3): y0 = 0.14 + 0.16 * k; pon([(-0.17 * s, y0 - 0.02, 0.22), (0.0, y0 + 0.10, 0.375 - 0.05 * k), (0.17 * s, y0 + 0.02, 0.22)], 0.021)
        pon([(-0.21 * s, 0.10, 0.12), (-0.225 * s, -0.20, 0.30), (-0.16 * s, -0.58, 0.40), (0.02 * s, -0.72, 0.42), (0.17 * s, -0.56, 0.40), (0.225 * s, -0.20, 0.30), (0.21 * s, 0.10, 0.12)], 0.027); pon([(-0.15 * s, -0.55, 0.10), (-0.165 * s, -0.57, 0.39)], 0.020); pon([(0.15 * s, -0.55, 0.10), (0.170 * s, -0.55, 0.39)], 0.020)


@obra("trompo", "Dormido no es quieto", "parota+coral", "C", 0.24, "Un trompo dormido es el que gira tan bien que parece que no.", "juego mesa")
def trompo(D):
    D.pon(torno([(0.0015, 0.035), (0.014, 0.075), (0.020, 0.125)], D.n(12, 5)), mv=GIRA_VIVO); pf = [(0.040, 0.120), (0.080, 0.165), (0.200, 0.300), (0.300, 0.440), (0.335, 0.545), (0.318, 0.640), (0.235, 0.725), (0.120, 0.775), (0.062, 0.815), (0.050, 0.865), (0.066, 0.905), (0.055, 0.945), (0.020, 0.965)]; D.pon(torno(curva([(r, 0, z) for r, z in pf], D.n(34, 12))[:, [0, 2]], D.n(40, 12)), mv=GIRA_VIVO)
    for z, r, k in ((0.545, 0.336, 0), (0.480, 0.316, 1), (0.655, 0.312, 2)):
        a = aro(D.n(48, 16)); on = 0.016 * np.sin(a * 8) if k == 0 else 0 * a; D.pon(tubo(np.stack([r * np.cos(a), r * np.sin(a), z + on], -1), 0.0125 if k == 0 else 0.0085, D.n(6, 4), cerrada=True), ac=1, mv=GIRA_VIVO)
    for i in range(8): a = 2 * PI * i / 8; D.pon(bola(0.024, D.n(8, 5), 0.6), (0.262 * np.cos(a), 0.262 * np.sin(a), 0.700), hacia((np.cos(a) * 0.6, np.sin(a) * 0.6, 0.8)), ac=1, mv=GIRA_VIVO)
    D.pon(torno([(0.30, 0), (0.30, 0.016), (0.25, 0.034), (0.10, 0.030), (0.02, 0.028)], D.n(40, 12))); c = curva([(0.02, -0.24, 0.045), (0.24, -0.27, 0.045), (0.36, -0.10, 0.018), (0.42, 0.06, 0.016), (0.50, -0.06, 0.016), (0.42, -0.20, 0.016), (0.54, -0.30, 0.016)], D.n(44, 14)); D.pon(tubo(c, 0.0125, D.n(6, 4), relieve=lambda t, a: 1 + 0.18 * np.cos(2 * a + t * 120)), ac=1)


@obra("bambu", "Después de la lluvia", "bronce_patina", "G", 3.9, "Si guardas silencio, se oye cómo crece.", "selva agua")
def bambu(D):
    r = D.r
    for i, (x, y, h, g, lx) in enumerate(((0.0, 0.02, 1.0, 0.026, 0.05), (-0.09, -0.04, 0.80, 0.023, -0.10), (0.10, -0.03, 0.88, 0.024, 0.11), (0.03, 0.10, 0.62, 0.021, 0.02), (-0.05, 0.08, 0.46, 0.019, -0.05), (0.13, 0.06, 0.24, 0.024, 0.01))):
        mv = JUNCO if i % 2 == 0 else JUNCO_B; n = max(3, int(h / 0.105)); z = []; gr = []
        for k in range(n): a, b = h * k / n, h * (k + 1) / n; q = 1 - 0.45 * k / n; z += [a + 0.010, (a + b) / 2, b - 0.012, b - 0.002]; gr += [g * q, g * q * 0.93, g * q, g * q * 1.20]
        z, gr = np.array(z), np.array(gr); eje = lambda s: np.stack(np.broadcast_arrays(x + lx * (s / h) ** 2.0 * h, y + 0 * s, s), -1); D.pon(tubo(eje(z), gr, D.n(10, 5), punta=False), mv=mv, liso=60)
        if i == 5: D.pon(torno([(g * 1.0, 0.18), (g * 0.8, 0.235), (0.001, 0.30)], D.n(9, 5)), (x, y, 0), mv=mv); continue
        for k in range(3, n + 1):
            for j in range(2):
                a = 2.4 * k + PI * j + i; s0 = eje(np.array(h * k / n - 0.004)); G = gira(0, 0, np.degrees(a)); L = 0.105 + 0.03 * ((k + j) % 3); D.pon(hoja(lambda u, v: (0.008 + L * u, 0.0135 * np.sin(PI * np.clip(0.10 + 0.88 * u, 0, 1)) ** 0.8 * (v - 0.5) * 2, 0.050 * np.sin(PI * 0.72 * u) - 0.045 * u * u - 0.004 * np.abs(v - 0.5)), D.n(6, 3), 3, 0.0045), s0, G, mv=mv, liso=110)
    D.pon(torno([(0.22, -0.02), (0.23, 0.0), (0.20, 0.012), (0.02, 0.014)], D.n(36, 12)), esc=(1.1, 0.95, 1))


@obra("siesta", "Hamaca ocupada", "bronce+blanco", "M", 0.62, "No molestar hasta que se mueva la sombra.", "calma")
def siesta(D):
    for s in (-1, 1): D.pon(tubo(curva([(s * 0.86, 0, 0.0), (s * 0.80, 0.01, 0.35), (s * 0.76, -0.01, 0.70), (s * 0.77, 0, 0.98)], D.n(12, 5)), np.interp(reparte(D.n(12, 5)), [0, 1], [0.040, 0.026]), D.n(10, 5), relieve=lambda t, a: 1 + 0.05 * np.sin(5 * a + 9 * t))); D.pon(torno([(0.16, 0), (0.16, 0.022), (0.05, 0.05)], D.n(22, 8)), (s * 0.86, 0, 0)); [D.pon(tubo(np.stack([s * 0.765 + 0.036 * np.cos(a := aro(D.n(12, 6))), 0.036 * np.sin(a), 0 * a + 0.72 + 0.016 * k], -1), 0.0085, 4, cerrada=True), ac=1) for k in range(3)]
    def tela(u, v): x = -0.55 + 1.10 * u; q = 2 * v - 1; c = np.cos(PI * x / 1.24); w = 0.05 + 0.24 * c ** 0.6; return x, q * w * (1 - 0.12 * q * q), 0.555 - 0.300 * c + (0.21 * np.abs(q) ** 2.4) * c ** 0.5 + 0.004 * np.sin(q * 30)
    D.pon(hoja(tela, D.n(30, 10), D.n(17, 7), 0.012), ac=1, liso=70)
    for s in (-1, 1): [D.pon(tubo([V(*[float(t) for t in tela(np.array(0.0 if s < 0 else 1.0), np.array(v))]), (s * 0.74, 0, 0.735)], 0.0042, 3), ac=1) for v in reparte(D.n(9, 4))]
    B = D.masa((-0.52, 0.56), (-0.36, 0.26), (0.20, 0.72), 140); B.hueso((-0.20, 0, 0.385), (0.06, 0, 0.335), 0.092, 0.090, k=0.05); B.elipse((-0.375, 0, 0.490), (0.075, 0.068, 0.072), k=0.03); B.hueso((0.07, 0.03, 0.345), (0.26, 0.055, 0.475), 0.074, 0.056, k=0.05); B.hueso((0.26, 0.055, 0.475), (0.42, 0.05, 0.42), 0.054, 0.036, k=0.02); B.hueso((0.07, -0.04, 0.340), (0.30, -0.055, 0.375), 0.072, 0.052, k=0.05); B.hueso((0.30, -0.055, 0.375), (0.46, -0.03, 0.455), 0.050, 0.036, k=0.02); [B.elipse((x, y, z), (0.032, 0.030, 0.056), gira(0, 24), k=0.02) for x, y, z in ((0.445, 0.05, 0.450), (0.485, -0.03, 0.485))]
    B.hueso((-0.20, 0, 0.402), (0.02, 0, 0.365), 0.100, 0.112, k=0.004); B.hueso((0.26, 0.055, 0.475), (0.36, 0.052, 0.442), 0.062, 0.056, k=0.004); B.hueso((0.28, -0.055, 0.385), (0.39, -0.042, 0.430), 0.060, 0.054, k=0.004)      # camisa suelta y pantalón arremangado
    def bajo_la_tela(X, Y, Z): c = np.cos(PI * np.clip(X, -0.55, 0.55) / 1.24); return Z - 0.567 + 0.300 * c - 0.21 * np.minimum(np.abs(Y) / (0.05 + 0.24 * c ** 0.6), 1.2) ** 2.4 * c ** 0.5
    B.forma(bajo_la_tela, (-0.52, -0.26, 0.20), (0.56, 0.26, 0.72), k=0.004, quita=True)      # el cuerpo descansa en la hamaca, no la atraviesa
    B.cuerda([(-0.24, -0.085, 0.440), (-0.15, -0.205, 0.545), (-0.09, -0.290, 0.500), (-0.06, -0.305, 0.375)], [0.045, 0.037, 0.032, 0.026], k=0.02); B.cuerda([(-0.24, 0.095, 0.415), (-0.12, 0.135, 0.470), (-0.06, 0.02, 0.455)], [0.045, 0.038, 0.030], k=0.03); D.talla(B, 3000)
    D.pon(torno([(0.175, 0), (0.168, 0.012), (0.080, 0.026), (0.074, 0.075), (0.050, 0.092), (0.002, 0.095)], D.n(28, 9)), (-0.395, 0, 0.555), gira(0, -22), ac=1)      # el sombrero, en la cara


@obra("tazas", "Lavar los trastes mañana", "ceramica+azul", "C", 0.36, "Lleva así desde el café de las cinco. Nadie respira cerca.", "mesa juego")
def tazas(D):
    x, z = 0.0, 0.055; D.pon(torno([(0.13, 0.0), (0.24, 0.028), (0.245, 0.040), (0.12, 0.022), (0.02, 0.020)], D.n(38, 12)), (0, 0, 0)); D.pon(torno([(0.11, 0.0), (0.20, 0.022), (0.205, 0.034), (0.10, 0.018), (0.02, 0.016)], D.n(34, 12)), (0.012, 0, 0.030), gira(0, 1))
    for i, (r, h, dx, inc, az) in enumerate(((0.135, 0.150, 0.0, 0, 20), (0.125, 0.140, 0.020, 3, 160), (0.140, 0.120, 0.012, -4, 275), (0.110, 0.150, -0.030, -6, 60), (0.122, 0.125, -0.038, 5, 200), (0.095, 0.125, 0.030, 9, 330))):
        x += dx; G = gira(0, inc, 0) @ gira(0, 0, az); panza = [(0.62, 0), (0.70, 0.04), (0.92, 0.35), (1.0, 0.75), (1.0, 1.0), (0.93, 1.0), (0.92, 0.75), (0.80, 0.25), (0.05, 0.12)] if i % 2 == 0 else [(0.70, 0), (0.95, 0.05), (1.0, 0.30), (0.96, 0.70), (1.02, 1.0), (0.95, 1.0), (0.89, 0.70), (0.92, 0.28), (0.05, 0.12)]; D.pon(torno([(r * a, h * b) for a, b in panza], D.n(34, 10)), (x, 0, z), G)
        e = r * 0.96; D.pon(tubo(curva([(e, 0, h * 0.78), (e + 0.062, 0, h * 0.80), (e + 0.070, 0, h * 0.42), (e * 0.97, 0, h * 0.22)], D.n(11, 5)), 0.0125, D.n(7, 4)), (x, 0, z), G); a = aro(D.n(40, 12)); [D.pon(tubo(np.stack([(r * (1.0 if i % 2 == 0 else 0.985) + 0.002) * np.cos(a), (r * (1.0 if i % 2 == 0 else 0.985) + 0.002) * np.sin(a), 0 * a + h * q + (0.010 * np.sin(a * 9) if q < 0.8 else 0)], -1), 0.0050, 4, cerrada=True), (x, 0, z), G, ac=1) for q in ((0.60, 0.99) if i % 2 == 0 else (0.99,))]; z += h * 0.965
    p = V(x + 0.02, 0, z); D.pon(tubo(curva([p + (-0.03, 0, -0.09), p + (0.03, 0.0, 0.02), p + (0.075, 0, 0.09)], D.n(10, 4)), 0.0075, D.n(6, 4)), ac=1); D.pon(bola(0.024, D.n(10, 5)), p + (0.082, 0, 0.100), hacia((0.4, -0.6, 0.6)), (1, 1.35, 0.5), ac=1)


@obra("velero", "Regata de uno", "laton+blanco", "C", 0.34, "Va ganando.", "mar mesa juego")
def velero(D):
    G = gira(9, 0, 0); pon = lambda m, e=(0, 0, 0), H=None, **k: D.pon(m, G @ V(*e) + (0, 0, 0.16), G if H is None else G @ H, **k)
    man = lambda x: 0.085 * np.clip(1 - ((x + 0.06) / 0.42) ** 2, 0, 1) ** 0.62 + 0.002; pon(hoja(lambda u, v: (lambda x, a: (x, man(x) * np.sin(a), 0.085 + 0.05 * (x / 0.36) ** 2 - (0.105 * np.clip(1 - (x / 0.40) ** 2, 0, 1) ** 0.6) * np.cos(a) ** 0.7))(-0.40 + 0.76 * u, (v - 0.5) * PI * 0.998), D.n(26, 10), D.n(13, 6), 0.012), liso=70)
    pon(hoja(lambda u, v: (-0.395 + 0.745 * u, man(-0.395 + 0.745 * u) * (2 * v - 1) * 0.97, 0.078 + 0.05 * ((-0.40 + 0.76 * u) / 0.36) ** 2), D.n(20, 8), 4, 0.008)); pon(tubo([(0.02, 0, 0.06), (0.02, 0, 0.45), (0.02, 0, 0.84)], [0.0095, 0.008, 0.005], D.n(7, 4))); pon(tubo([(0.02, 0, 0.165), (-0.335, 0.10, 0.175)], 0.0070, D.n(6, 4)))
    pon(hoja(lambda u, v: (lambda b: (0.012 - b * v, 0.10 * v * (1 - u) + 0.075 * np.sin(PI * v) * (0.45 + 0.55 * np.sin(PI * np.clip(u + 0.1, 0, 1))), 0.180 + 0.645 * u))(0.350 * (1 - u) ** 0.80 + 0.004), D.n(18, 7), D.n(10, 5), 0.0065), ac=1, liso=70); pon(hoja(lambda u, v: (0.355 * (1 - u) + 0.028 * u - (0.285 * (1 - u) ** 0.9) * v, 0.085 * np.sin(PI * v) * (1 - u) + 0.050 * v * (1 - u), 0.135 + 0.61 * u + 0.02 * v * (1 - u)), D.n(14, 6), D.n(8, 4), 0.0065), ac=1, liso=70)
    pon(tubo([(0.352, 0, 0.13), (0.026, 0, 0.77)], 0.0026, 3)); pon(tubo([(-0.395, 0, 0.14), (0.018, 0, 0.83)], 0.0026, 3)); pon(lleva(placa([(0, 0), (-0.085, 0.022), (0, 0.045)], 0.004), giro=gira(90)), (0.02, 0, 0.80), ac=0)
    D.pon(hoja(lambda u, v: (-0.44 + 0.88 * u, -0.17 + 0.34 * v, 0.120 + 0.030 * np.sin(u * 13 + v * 2.2) * np.sin(PI * np.clip(u, 0, 1)) ** 0.4 + 0.012 * np.sin(v * 9 + u * 4)), D.n(30, 10), D.n(10, 5), 0.030), liso=80); [D.pon(tubo([(s * 0.25, 0, 0.02), (s * 0.24, 0, 0.115)], 0.0125, D.n(7, 4))) for s in (-1, 1)]; D.pon(bloque(0.72, 0.24, 0.036, 0.008), (0, 0, 0.0))
