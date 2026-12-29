# RLR · Isla La Encantada — Ricardo López Reyero
# Sala de los números: ideas exactas que se pueden tocar. Cada pieza es la forma verdadera de su ecuación, no una parecida.
import numpy as np
from salas import obra
from taller import GIRA_LENTO, PI, bloque, bola, curva, gira, hacia, hoja, junta, lleva, placa, reparte, torno, tubo, unitario

_RLR = "Ricardo López Reyero"
V = lambda *a: np.array(a, float)
AUREO = (1 + 5 ** 0.5) / 2


def vuelta(n):
    return np.arange(n) / n * 2 * PI


def solido(cual):
    """Vértices y aristas de los sólidos regulares, con radio 1."""
    p = AUREO; sg = (-1, 1)
    v = {"cubo": [(a, b, c) for a in sg for b in sg for c in sg], "octaedro": [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], "tetraedro": [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)],
         "icosaedro": [q for a in sg for b in sg for q in ((0, a, b * p), (a, b * p, 0), (b * p, 0, a))], "dodecaedro": [(a, b, c) for a in sg for b in sg for c in sg] + [q for a in sg for b in sg for q in ((0, a / p, b * p), (a / p, b * p, 0), (b * p, 0, a / p))]}[cual]
    v = unitario(np.array(v, float)); d = np.linalg.norm(v[:, None] - v[None], axis=-1); m = d[d > 1e-6].min(); return v, [(i, j) for i in range(len(v)) for j in range(i) if d[i, j] < m * 1.01]


@obra("borromeo", "Tres que no se sueltan", "acero_espejo", "G", 2.7, "Quita uno y los otros dos se van. Juntos no hay quien los separe.", "llegada")
def borromeo(D):
    G = hacia(V(0.45, 0.35, 0.82))
    for k in range(3):
        a = vuelta(D.n(56)); e = 0.86; p = np.stack([0.50 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** e, 0.285 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** e, 0 * a], -1); p = p[:, [(0, 1, 2), (2, 0, 1), (1, 2, 0)][k]]; nor = V(*[(0, 0, 1), (1, 0, 0), (0, 1, 0)][k])
        b = np.concatenate([[(np.cos(q) * 0.25 + c * 0.75, np.sin(q) * 0.25 + d * 0.75) for q in np.linspace(q0, q0 + PI / 2, D.n(3, 2))] for q0, c, d in ((0, 1, 1), (PI / 2, -1, 1), (PI, -1, -1), (1.5 * PI, 1, -1))]); D.pon(tubo(p @ G.T + (0, 0, 0.55), 0.040, cerrada=True, seccion=b * (1, 1.15), arriba=G @ nor), liso=50)
    D.pon(tubo([(0, 0, -0.02), (0, 0, 0.09)], 0.05, D.n(12, 6))); D.pon(torno([(0.22, -0.03), (0.22, 0.0), (0.19, 0.012), (0.04, 0.02)], D.n(34)))


@obra("hipercubo", "Cubo con memoria", "laton", "M", 0.80, "La sombra de un cubo de cuatro dimensiones, sentada en tres.", "")
def hipercubo(D):
    v = np.array(list(np.ndindex(2, 2, 2, 2))) * 2 - 1.0; a = 0.42; R = np.eye(4); c, s = np.cos(a), np.sin(a); R[0, 0], R[0, 3], R[3, 0], R[3, 3] = c, -s, s, c; q = v @ R.T; e = 2.6 / (4.0 - q[:, 3]); p = q[:, :3] * e[:, None] * 0.335; G = hacia(V(1, 1, 1)).T; p = p @ G.T; p = p - (0, 0, p[:, 2].min() - 0.13); w = 0.016
    for i in range(16):
        D.pon(bola(0.030 * e[i], D.n(12, 6)), p[i])
        for j in range(i):
            if np.abs(v[i] - v[j]).sum() == 2: D.pon(tubo([p[i], p[j]], [w * e[i], w * e[j]], 6 if D.cerca else 4, punta=False), liso=70)
    b = p[p[:, 2].argmin()]; D.pon(tubo([(b[0], b[1], 0.0), b], 0.020, D.n(9, 5))); D.pon(torno([(0.19, 0), (0.19, 0.018), (0.16, 0.030), (0.02, 0.034)], D.n(32)), (b[0], b[1], 0))


@obra("enneper", "Silla de viento", "marmol", "M", 0.68, "Se cruza consigo misma y aun así es la que menos piel gasta.", "calma")
def enneper(D):
    def f(u, v): r = 1.36 * u; a = v * 2 * PI; x, y = r * np.cos(a), r * np.sin(a); return (x - x ** 3 / 3 + x * y * y) * 0.21, (x * x - y * y) * 0.21, 0.52 - (y - y ** 3 / 3 + y * x * x) * 0.21
    D.pon(hoja(f, D.n(15, 7), D.n(84, 32), lambda u, v: 0.040 - 0.016 * u, cierra_v=True, u=(0.002, 1)), giro=gira(0, 0, 25), liso=70); z = min(q[0][:, 2].min() for q in D.partes); D.pon(torno([(0.17, z - 0.05), (0.17, z - 0.02), (0.12, z + 0.0), (0.045, z + 0.05), (0.026, 0.36), (0.018, 0.512)], D.n(28)))


@obra("scherk", "Torre de túneles", "corten", "G", 3.4, "Ningún tramo es recto y ninguno sobra: es lo mínimo que hace falta.", "")
def scherk(D):
    B = D.masa((-0.29, 0.29), (-0.29, 0.29), (0, 1.0), 170); w = 15.0
    def f(X, Y, Z): g = 0.62 * (Z - 0.5); x, y = X * np.cos(g) - Y * np.sin(g), X * np.sin(g) + Y * np.cos(g); q = np.sinh(np.clip(x * w, -4.4, 4.4)) * np.sinh(np.clip(y * w, -4.4, 4.4)) - np.sin(Z * w * 1.257); n = w * np.sqrt((np.cosh(np.clip(x * w, -4.4, 4.4)) * np.sinh(np.clip(y * w, -4.4, 4.4))) ** 2 + (np.sinh(np.clip(x * w, -4.4, 4.4)) * np.cosh(np.clip(y * w, -4.4, 4.4))) ** 2 + np.cos(Z * w * 1.257) ** 2 * 1.5) + 1.0; return np.maximum(np.abs(q) / n - 0.0095, np.hypot(X, Y) - 0.265)
    B.forma(f, (-0.29, -0.29, 0.02), (0.29, 0.29, 0.985), k=0.0); D.talla(B, 9000, alisa=0.5); D.pon(torno([(0.285, -0.02), (0.285, 0.018), (0.265, 0.03), (0.02, 0.03)], D.n(40)))


@obra("girasol", "Ciento cincuenta semillas", "bronce", "M", 0.86, "Cada una se aparta de la anterior 137.5 grados. Por eso todas ven el sol.", "flor")
def girasol(D):
    G = hacia(V(-0.10, -0.92, 0.36)); o = V(0, -0.03, 0.66); n = 150 if D.cerca else 90; i = np.arange(n) + 0.5; r = 0.245 * np.sqrt(i / n); a = i * PI * (3 - 5 ** 0.5)
    D.pon(torno([(0.255, -0.045), (0.268, -0.010), (0.258, 0.008), (0.12, 0.022), (0.002, 0.012)], D.n(40)), o, G)
    for k in range(n): t = 0.35 + 0.65 * r[k] / 0.245; h = 0.020 + 0.030 * (r[k] / 0.245) ** 2; g = 0.245 / np.sqrt(n) * 0.88; D.pon(torno([(g * 0.9, 0), (g * 0.80, h * 0.7), (g * 0.05, h * 1.25)], 5 if D.cerca else 4), o + G @ V(r[k] * np.cos(a[k]), r[k] * np.sin(a[k]), 0.018 - 0.012 * (r[k] / 0.245) ** 2), G, liso=180)
    for k in range(21): b = 2 * PI * k / 21; l = 0.105 + 0.018 * (k % 3); H = G @ gira(0, 0, np.degrees(b)); D.pon(hoja(lambda u, v: (0.250 + l * u, 0.040 * np.sin(PI * np.clip(0.18 + 0.80 * u, 0, 1)) * (v - 0.5) * 2, 0.022 * np.sin(PI * u) - 0.02 * u + (0.012 if k % 2 else -0.004)), 4, 3, 0.008), o, H)
    D.pon(tubo(curva([(0.04, 0.05, 0), (0.05, 0.05, 0.24), (0.0, 0.08, 0.50), (0, 0.02, 0.655)], D.n(16)), 0.020, D.n(9, 5))); D.pon(torno([(0.18, 0), (0.18, 0.018), (0.14, 0.032), (0.02, 0.036)], D.n(30)), (0.04, 0.05, 0))
    D.pon(hoja(lambda u, v: (0.26 * u, 0.085 * np.sin(PI * u ** 0.8) * (v - 0.5) * 2, 0.10 * np.sin(PI * u * 0.8) + 0.05 * np.abs(v - 0.5) * np.sin(PI * u)), D.n(9, 5), 5, 0.009), (0.045, 0.05, 0.27), gira(0, 0, 20))


@obra("cinco_solidos", "Los cinco de siempre", "laton+negro", "C", 0.30, "No hay un sexto. Ya buscamos.", "")
def cinco_solidos(D):
    R = 0.40; o = V(0, 0, 0.55); r = R
    for k, (cual, e) in enumerate((("dodecaedro", 1), ("icosaedro", 0.755), ("octaedro", 0.72), ("cubo", 0.60), ("tetraedro", 0.60))):
        r = R if k == 0 else r * e; v, ar = solido(cual); G = gira(0, 0, 18 * k) @ (hacia(v[0]).T if k in (0,) else gira(12 * k, 9 * k)); p = o + v @ G.T * r; g = 0.0105 * (0.62 + 0.38 * r / R); [D.pon(tubo([p[i], p[j]], g, 5 if D.cerca else 3, punta=False), ac=k % 2) for i, j in ar]; [D.pon(bola(g * 1.7, 6 if k else 7), q, ac=k % 2) for q in (p if D.cerca else [])]
    D.pon(bola(0.030, D.n(12, 6)), o, ac=1); D.pon(tubo([(0, 0, 0.02), (0, 0, 0.155)], 0.012, D.n(8, 4))); D.pon(torno([(0.16, 0), (0.16, 0.02), (0.13, 0.035), (0.015, 0.04)], D.n(30)))


@obra("menger", "Casa de nadie", "yeso", "M", 0.50, "Tiene puertas infinitas y ningún cuarto.", "noche")
def menger(D):
    n = 9 if D.cerca else 3; k = 2 if D.cerca else 1; L = np.ones((n, n, n), bool); i = np.stack(np.meshgrid(*[np.arange(n)] * 3, indexing="ij"))
    for e in range(k): q = (i // 3 ** e) % 3; L &= (q == 1).sum(0) < 2
    L &= ~((i[0] + (n - 1 - i[1]) + i[2] + 2.2 * D.r.random(L.shape) > n * 2.32) if D.cerca else np.zeros_like(L)); h = 0.86 / n; P = np.pad(L, 1); v, f = [], []; ejes = np.eye(3, dtype=int)      # sólo las caras que dan al aire; una esquina se la llevó el tiempo
    for e in range(3):
        a, b = ejes[(e + 1) % 3], ejes[(e + 2) % 3]
        for s in (-1, 1):
            c = np.argwhere(P & ~np.roll(P, -s, e)) - 1
            for q in c: o = q + ejes[e] * (s > 0); m = len(v); v += [o, o + a, o + a + b, o + b]; f += [(m, m + 1, m + 2), (m, m + 2, m + 3)] if s > 0 else [(m, m + 2, m + 1), (m, m + 3, m + 2)]
    v = (np.array(v, float) * h - 0.43) @ gira(0, 0, -14).T; D.pon((v + (0, 0, 0.50), np.array(f)), liso=5); D.pon(bloque(0.66, 0.66, 0.07, 0.008), (0, 0, 0.035), gira(0, 0, -14))


@obra("hilbert", "Un solo camino", "cobre", "M", 0.62, "Entra por una esquina, visita los sesenta y cuatro cuartos y sale por la otra.", "")
def hilbert(D):
    # curva de Hilbert por su regla de bits: sin saltos, siempre al cuarto de junto
    def punto(h, orden=2):
        x = [0, 0, 0]; b = [(h >> (3 * orden - 1 - i)) & 1 for i in range(3 * orden)]; x = [int("".join(str(b[i]) for i in range(j, 3 * orden, 3)), 2) for j in range(3)]; t = x[2] >> 1; x[2] ^= x[1]; x[1] ^= x[0]; x[0] ^= t; q = 2
        while q != 2 << (orden - 1):
            p = q - 1
            for i in (2, 1, 0):
                if x[i] & q: x[0] ^= p
                else: t = (x[0] ^ x[i]) & p; x[0] ^= t; x[i] ^= t
            q <<= 1
        return x
    p = np.array([punto(h) for h in range(64)], float); assert np.allclose(np.abs(np.diff(p, axis=0)).sum(1), 1); h = 0.215; r = 0.23 * h; c = [p[0]]
    for i in range(1, 63):                                                       # las esquinas se doblan como un tubo de cobre, no se cortan
        a, b = unitario(p[i - 1] - p[i]), unitario(p[i + 1] - p[i])
        if abs(a @ b + 1) < 1e-6: continue
        for t in reparte(D.n(5, 2)): e = 0.40; c.append(p[i] + a * e * (1 - t) ** 2 + b * e * t ** 2)
    c = (np.array(c + [p[63]]) - (1.5, 1.5, 0)) * h; D.pon(tubo(c + (0, 0, 0.155), r * 0.92, D.n(9, 4)), giro=gira(0, 0, 20), liso=60)
    for q in (0, 3): D.pon(torno([(0.052, 0), (0.052, 0.012), (0.030, 0.022), (0.022, 0.095)], D.n(14, 6)), (V(q, 0, 0) - (1.5, 1.5, 0)) * h @ gira(0, 0, 20).T * V(1, 1, 0) + (0, 0, 0.018))
    D.pon(bloque(0.92, 0.92, 0.030, 0.006), (0, 0, 0.012), gira(0, 0, 20))


@obra("klein", "Botella sin adentro", "vidrio_mar", "C", 0.34, "Por más que la llenes, el agua siempre está afuera.", "mesa agua")
def klein(D):
    # el cuello sube, se dobla, atraviesa la panza y se abre hacia abajo hasta volverse el fondo
    t = np.linspace(0, 1, D.n(96, 40), endpoint=False); eje = curva([(0, 0, 0.055), (0, 0, 0.22), (0, 0, 0.42), (0.01, 0, 0.62), (0.05, 0, 0.80), (0.16, 0, 0.925), (0.285, 0, 0.86), (0.305, 0, 0.70), (0.235, 0, 0.53), (0.10, 0, 0.40), (0.015, 0, 0.27), (0, 0, 0.14)], len(t)); w = np.linspace(0, 1, len(t)); r = np.interp(w, [0, 0.05, 0.12, 0.22, 0.34, 0.46, 0.60, 0.80, 0.90, 0.96, 1], [0.165, 0.245, 0.285, 0.255, 0.125, 0.062, 0.054, 0.054, 0.070, 0.105, 0.150]); r = np.convolve(np.pad(r, 2, "edge"), [0.1, 0.2, 0.4, 0.2, 0.1], "valid")
    c = eje; tn = unitario(np.gradient(c, axis=0)); y = V(0, 1, 0); n = np.cross(tn, y); g = 0.009
    def fn(u, v): i = u * (len(t) - 1); a = v * 2 * PI; q = lambda z: np.interp(i, np.arange(len(t)), z); R = q(r); return q(c[:, 0]) + R * np.cos(a) * q(n[:, 0]), R * np.sin(a), q(c[:, 2]) + R * np.cos(a) * q(n[:, 2])
    D.pon(hoja(fn, len(t), D.n(22, 9), g, cierra_v=True), liso=180); D.pon(tubo(np.stack([0.158 * np.cos(vuelta(D.n(34, 14))), 0.158 * np.sin(vuelta(D.n(34, 14))), 0 * vuelta(D.n(34, 14)) + 0.062], -1), 0.022, D.n(8, 5), cerrada=True))


@obra("caracol_escalera", "Escalera para mirar", "travertino", "G", 3.7, "No lleva a ninguna parte. Es para subir los ojos.", "llegada honor")
def caracol_escalera(D):
    n = 26; vueltas = 1.75; R0, R1 = 0.045, 0.215; D.pon(tubo([(0, 0, 0), (0, 0, 0.5), (0, 0, 1.0)], [0.055, 0.050, 0.045], D.n(18, 8), punta=False)); D.pon(bola(0.056, D.n(16, 7)), (0, 0, 1.02))
    for i in range(n):
        a = 2 * PI * vueltas * i / n; da = 2 * PI * vueltas / n * 1.16; q = reparte(D.n(5, 3), 0, da); R = R1 * (1 - 0.22 * i / n); p = np.concatenate([np.stack([R * np.cos(q), R * np.sin(q)], -1), np.stack([R0 * np.cos(q[::-1]), R0 * np.sin(q[::-1])], -1)]); z = 0.03 + 0.90 * i / n; D.pon(lleva(placa(p, 0.036, 0.004), giro=gira(0, 0, np.degrees(a))), (0, 0, z))
        am = a + da * 0.5; D.pon(tubo([(R * 0.94 * np.cos(am), R * 0.94 * np.sin(am), z + 0.03), (R * 0.94 * np.cos(am), R * 0.94 * np.sin(am), z + 0.105)], 0.0055, 4, punta=False))
    t = reparte(D.n(80, 26)); a = 2 * PI * vueltas * (t * (n - 1) + 0.58) / n; R = R1 * (1 - 0.22 * t * (n - 1) / n) * 0.94; D.pon(tubo(np.stack([R * np.cos(a), R * np.sin(a), 0.03 + 0.90 * t * (n - 1) / n + 0.110], -1), 0.0105, D.n(8, 4))); D.pon(torno([(0.27, -0.02), (0.27, 0.012), (0.255, 0.022), (0.05, 0.030)], D.n(40)))


@obra("pitagoras", "Árbol de cuadrados", "cedro", "M", 0.74, "Cada rama carga a dos hijas que pesan lo mismo que ella.", "selva")
def pitagoras(D):
    def rama(p, a, l, n):
        c, s = np.cos(a), np.sin(a); u, w = V(c, 0, s), V(-s, 0, c); g = 0.05 + 0.75 * l; D.pon(bloque(l * 0.985, g, l * 0.985, min(0.007, l * 0.10)), p + (u + w) * l / 2, gira(0, -np.degrees(a)))
        if n and (D.cerca or n > 3): b = np.radians(52 if n % 2 else 38); q = p + w * l; rama(q, a + b, l * np.cos(b), n - 1); rama(q + (u * np.cos(b) + w * np.sin(b)) * l * np.cos(b), a + b - PI / 2, l * np.sin(b), n - 1)
    rama(V(-0.115, 0, 0.045), 0.0, 0.23, 6); D.pon(bloque(0.42, 0.26, 0.05, 0.010), (0, 0, 0.025))


@obra("villarceau", "Veinticuatro anillos", "oro", "C", 0.30, "Veinticuatro círculos perfectos se ponen de acuerdo para inventar una dona.", "mesa")
def villarceau(D):
    R, r, n = 0.32, 0.155, 24; G = gira(68, 0, 20); c0 = V(0, 0, 0.50); al = np.arcsin(r / R); a = vuelta(D.n(40, 18))
    for k in range(n): f = 2 * PI * k / n; p = np.stack([R * np.cos(a) * 1.0, r + R * np.sin(a) * 1.0 * 1.0, 0 * a], -1); p = np.stack([p[:, 0] * np.cos(al), p[:, 1], p[:, 0] * np.sin(al)], -1); D.pon(tubo(p @ gira(0, 0, np.degrees(f)).T @ G.T + c0, 0.0090, D.n(5, 3), cerrada=True))
    D.pon(torno([(0.14, 0), (0.14, 0.018), (0.11, 0.03), (0.035, 0.034), (0.030, 0.05)], D.n(26))); D.pon(tubo([(0, 0, 0.03), (0, 0, 0.06)], 0.03, D.n(8, 4)))


@obra("lorenz", "Pronóstico del tiempo", "hierro+oro", "M", 0.72, "Un aleteo aquí, una tormenta allá. El alambre nunca pasa dos veces por el mismo punto.", "noche")
def lorenz(D):
    p = V(1.0, 1.0, 22.0); dt = 0.0045; c = []
    for i in range(5200): x, y, z = p; p = p + dt * V(10 * (y - x), x * (28 - z) - y, x * y - 8 / 3 * z); c.append(p) if i > 600 else None
    c = np.array(c); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; m = D.n(620, 260); s = np.linspace(0, L[-1], m); q = np.stack([np.interp(s, L, c[:, i]) for i in range(3)], -1); q = np.stack([q[:, 0] * 0.70 + q[:, 1] * 0.30, (q[:, 1] - q[:, 0]) * 0.55, q[:, 2]], -1) * 0.0215 + (0, 0, 0.0); q -= (0, 0, q[:, 2].min() - 0.10)
    D.pon(tubo(q, 0.0068, 4), liso=130); D.pon(bola(0.030, D.n(14, 7)), q[-1], ac=1); D.pon(bola(0.019, D.n(10, 6)), q[0], ac=1); b = q[q[:, 2].argmin()]; D.pon(tubo([(b[0], b[1], 0.01), b], 0.009, D.n(7, 4))); D.pon(torno([(0.20, 0), (0.20, 0.016), (0.17, 0.028), (0.012, 0.032)], D.n(32)), (b[0], b[1], 0))


@obra("gota", "Una gota en el patio", "aluminio", "G", 1.5, "El instante exacto en que la lluvia toca el agua, contado con barras.", "agua")
def gota(D):
    n = 15 if D.cerca else 11; p = 1.06 / n
    for i in range(n):
        for j in range(n):
            x, y = (i - (n - 1) / 2) * p, (j - (n - 1) / 2) * p; r = np.hypot(x, y)
            if r > 0.555: continue
            z = 0.24 + 0.19 * np.cos(r * 19) * np.exp(-r * 1.5) + 0.06 * np.exp(-(r / 0.05) ** 2); D.pon(lleva(bloque(p * 0.80, p * 0.80, z, 0.008) if D.cerca else torno([(p * 0.52, -z / 2), (p * 0.52, z / 2)], 4), (0, 0, z / 2)), (x, y, 0), liso=100 if D.cerca else 20)
    D.pon(torno([(0.60, -0.03), (0.60, 0.012), (0.58, 0.022), (0.02, 0.022)], D.n(44, 18))); D.pon(torno([(0.001, 0.655), (0.030, 0.670), (0.040, 0.700), (0.028, 0.745), (0.010, 0.790), (0.001, 0.820)], D.n(18, 8))); D.pon(tubo([(0, 0, 0.42), (0, 0, 0.66)], 0.004, 4))


@obra("tensegridad", "Nada se toca", "acero_espejo+hierro", "G", 3.4, "Las barras flotan; el cable es el que carga. Así también se sostiene una casa.", "llegada")
def tensegridad(D):
    pisos = 3; h = 0.36; R = 0.200; anillos = []
    for k in range(pisos):
        s = 1 if k % 2 == 0 else -1; z0 = 0.03 + k * h * 0.86; e = 1 - 0.14 * k; f = 0.62 * k; a = [f + 2 * PI * i / 3 for i in range(3)]; b = [q + s * np.radians(150) for q in a]; A = [V(R * e * np.cos(q), R * e * np.sin(q), z0) for q in a]; B = [V(R * e * 0.94 * np.cos(q), R * e * 0.94 * np.sin(q), z0 + h) for q in b]; anillos.append((A, B, s))
        for p, q in zip(A, B): D.pon(tubo([p, (p + q) / 2, q], [0.0125, 0.0180, 0.0125], D.n(12, 5))); [D.pon(bola(0.0175, D.n(9, 5)), w) for w in (p, q)]
        c = lambda p, q: D.pon(tubo([p, q], 0.0030, 3, punta=False), ac=1, liso=130)
        for i in range(3):
            c(B[i], B[(i + 1) % 3]); c(A[i], A[(i + 1) % 3]); j = min(range(3), key=lambda w: np.linalg.norm(A[i] - B[w]) if np.linalg.norm(A[i] - B[w]) > 1e-3 and w != i else 9); c(A[i], B[j])
        if k: [[c(p, q) for q in sorted(anillos[k - 1][1], key=lambda w: np.linalg.norm(p - w))[:2]] for p in A]
    D.pon(torno([(0.27, -0.02), (0.27, 0.006), (0.25, 0.016), (0.02, 0.018)], D.n(36)))
