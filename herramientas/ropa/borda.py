# RLR · Isla La Encantada — Ricardo López Reyero
# Lo que hace que una tela parezca ropa: pliegues, costuras, pretinas, bolsas, botones, cuellos, solapas y cinturones.
# Todo se escribe en las medidas de la pieza de patrón (metros a lo ancho y a lo alto), como lo haría una costurera. No se corre solo: lo usa cose.py.
import numpy as np

from corte import normales, orilla, suave, usa

_RLR = "Ricardo López Reyero"
TELA, VIVO, FORRO, METAL, PIEL = 0, 1, 2, 3, 4                                 # de qué es cada parte: tela con su estampado · segundo color · camisa blanca · botón o hebilla · cuero


class Patron:
    """Pasa de un punto del cuerpo a su pieza de patrón: cuál es y sus dos medidas en metros. T0 frente, T1 espalda, S± mangas, P±0/P±1 piernas."""
    def __init__(s, M, r, p):
        s.M, s.c, s.r = M, M.c, r; h = M.c.h; s.y0 = h["entrepierna"] - r.get("tiro", 0.015) if r.get("pierna") else -1; c = s.c
        s.manga = r.get("manga") is not None; zc = c.torso.centro(h["cintura"])[1]; s.zc = lambda y: c.torso.centro(np.clip(y, h["cadera"] - 0.01 if r.get("falda") else 0.03, h["axila"]))[1]
        m = M.es_manga(p) if s.manga else np.zeros(len(p), bool); t = ~m & (p[:, 1] > s.y0); s.Y = np.arange(0, 1.8, 0.02)
        rr = np.hypot(p[:, 0], p[:, 2] - s.zc(p[:, 1])); s.R = s._media(p[t, 1], rr[t], s.Y); A, B, C = (c.H[k] for k in ("brazo_i", "antebrazo_i", "mano_i")); s.A, s.B, s.C = A, B, C
        s.T = np.arange(-0.2, 0.9, 0.02); s.Rm = s._media(*[v[m] for v in c.manga(p)], s.T) if m.any() else np.full(len(s.T), 0.05)
        q = p[:, 1] <= s.y0; s.Rp = s._media(p[q, 1], c.pi[1].polar(abs(p[q, 0]), p[q, 1], p[q, 2])[0], s.Y) if q.any() else np.full(len(s.Y), 0.08)

    @staticmethod
    def _media(y, r, Y):
        k = np.digitize(y, Y) - 1; n = np.bincount(np.clip(k, 0, len(Y) - 1), minlength=len(Y)); v = np.bincount(np.clip(k, 0, len(Y) - 1), r, minlength=len(Y)) / np.maximum(n, 1); b = n > 3
        if not b.any(): return np.full(len(Y), 0.1)
        v = np.interp(Y, Y[b] + 0.01, v[b]); w = np.ones(5) / 5; return np.convolve(np.pad(v, 2, "edge"), w, "valid")

    def piezas(s, p):
        """A qué pieza toca cada punto."""
        ang = s._torso(p)[0]; k = np.where(abs(ang) < np.pi / 2, 0, 1)
        if s.manga: m = s.M.es_manga(p); k = np.where(m, np.where(p[:, 0] > 0, 2, 3), k)
        q = p[:, 1] < s.y0; a = s._pierna(p)[0]; return np.where(q, np.where(p[:, 0] > 0, 4, 6) + (abs(a) > np.pi / 2), k)

    def _torso(s, p): return np.arctan2(p[:, 0], p[:, 2] - s.zc(p[:, 1])), p[:, 1]
    def _pierna(s, p, lado=None): cx, cz = s.c.pi[1].centro(p[:, 1]); return np.arctan2(p[:, 0] - (np.sign(p[:, 0]) if lado is None else lado) * cx, p[:, 2] - cz), p[:, 1]
    def _brazo(s, p):
        t, _ = s.c.manga(p); q = np.c_[abs(p[:, 0]), p[:, 1:]]; u = (s.C - s.A) / np.linalg.norm(s.C - s.A); arr = np.array([0, 1, 0]) - u * u[1]; arr /= np.linalg.norm(arr); fr = np.cross(u, arr); L = np.linalg.norm(s.B - s.A)
        e = np.where((t < L)[:, None], s.A + (s.B - s.A) / L * t[:, None], s.B + (s.C - s.B) / np.linalg.norm(s.C - s.B) * (t - L)[:, None]); d = q - e; return np.arctan2(d @ fr * np.sign(p[:, 0]), d @ arr), t                 # 0 arriba del brazo; la costura queda abajo

    def medidas(s, p, k):
        """(u, v) en metros de cada punto en la pieza k (arreglo). u corre a lo ancho con el cero al centro de la pieza; v, a lo alto."""
        u, v = np.zeros(len(p)), np.zeros(len(p)); giro = lambda a: (a + np.pi) % (2 * np.pi) - np.pi
        for j in np.unique(k):
            m = k == j; q = p[m]
            if j < 2: a, y = s._torso(q); a = giro(a - np.pi * j); u[m], v[m] = a * np.interp(y, s.Y, s.R), y
            elif j < 4: a, t = s._brazo(q); u[m], v[m] = a * np.interp(t, s.T, s.Rm), -t
            else: a, y = s._pierna(q, 1 if j < 6 else -1); a = giro(a - np.pi * (j % 2)); u[m], v[m] = a * np.interp(y, s.Y, s.Rp), y
        return u, v


# ── Pliegues ───────────────────────────────────────────────────────────────────────────────────────────────────────
def pliegues(P, r, azar):
    """La lista de arrugas de esta prenda: (pieza, u, v, rumbo en grados, medio largo, medio ancho, alto). `suelta`: qué tanto se arruga (0 a 1.5)."""
    h, s = P.c.h, r.get("suelta", 0.7); L = []; a = lambda x, y: azar.uniform(min(x, y), max(x, y))
    if s <= 0: return L
    def pon(k, u, v, g, l, w, al): L.append((k, u, v, np.radians(g), l, w, al * s))
    tiene_torso = r.get("holgura") and not r.get("solo_abajo"); R = lambda y: np.interp(y, P.Y, P.R)
    if tiene_torso:
        cin = h["cintura"]; hay = r.get("bajo", 0) < cin - 0.02
        for lado in (-1, 1):
            for k in (0, 1):
                W = R(cin) * 1.5
                for i in range(6): pon(k, lado * W * a(0.45, 1.02), cin + a(-0.05, 0.06), lado * a(8, 34) * (1 if i % 2 else -1), a(0.03, 0.075), a(0.006, 0.011), a(0.0016, 0.0034))
                for i in range(3): pon(k, lado * R(h["axila"]) * a(0.75, 1.2), h["axila"] - a(0.00, 0.06), -lado * a(35, 65), a(0.03, 0.07), a(0.006, 0.010), a(0.0015, 0.003))
            for i in range(3): pon(0, lado * a(0.05, 0.11), h["axila"] - a(0.10, 0.19), 90 + lado * a(-12, 22), a(0.05, 0.11), a(0.010, 0.018), a(0.001, 0.0028))
        for i in range(5): pon(1, a(-0.10, 0.10), cin + a(-0.06, 0.09), a(-18, 18), a(0.04, 0.09), a(0.007, 0.012), a(0.0016, 0.0032))
        if hay and not r.get("falda"):
            for k in (0, 1):
                for i in range(7): pon(k, a(-1, 1) * R(h["cadera"]) * 1.4, r["bajo"] + a(0.02, 0.10), 90 + a(-10, 10), a(0.05, 0.12), a(0.010, 0.020), a(0.0015, 0.0038))
    if r.get("manga"):
        Lb = P.c.largo_brazo; lar = r["manga"] * Lb; cod = np.linalg.norm(P.B - P.A)
        for k in (2, 3):
            for i in range(4): pon(k, a(-0.06, 0.06), -a(0.02, 0.10), 90 + a(-38, 38), a(0.03, 0.06), a(0.006, 0.010), a(0.0015, 0.003))
            if lar > cod + 0.05:
                for i in range(9): pon(k, a(-0.07, 0.07), -(cod + a(-0.06, 0.06)), a(-26, 26), a(0.025, 0.055), a(0.005, 0.009), a(0.002, 0.0042))
                for i in range(7): pon(k, a(-0.06, 0.06), -(lar - a(0.03, 0.13)), a(-20, 20), a(0.02, 0.05), a(0.005, 0.009), a(0.0014, 0.003))
    if r.get("pierna"):
        ca, ro, en, ba = h["cadera"], h["rodilla"], h["entrepierna"], r["bajo"]
        for lado in (-1, 1):
            if ba < en - 0.06:
                for i in range(5): pon(0, lado * a(0.02, 0.10), en + a(0.01, 0.09), lado * a(12, 42), a(0.03, 0.065), a(0.005, 0.009), a(0.0015, 0.0032))
                for i in range(4): pon(1, lado * a(0.02, 0.11), en + a(0.00, 0.06), -lado * a(10, 35), a(0.03, 0.07), a(0.006, 0.010), a(0.0018, 0.0036))
                for k in (4, 5) if lado > 0 else (6, 7):
                    for i in range(4): pon(k, a(-0.07, 0.07), en - a(0.02, 0.10), a(-30, 30), a(0.03, 0.06), a(0.006, 0.010), a(0.0014, 0.003))
                    if ba < ro - 0.05:
                        for i in range(7): pon(k, a(-0.07, 0.07), ro + a(-0.07, 0.07), a(-22, 22), a(0.025, 0.055), a(0.006, 0.010), a(0.0016, 0.0034) * (1.3 if k % 2 else 0.8))
                    if ba < 0.16:
                        for i in range(8): pon(k, a(-0.07, 0.07), ba + a(0.01, 0.11), a(-16, 16), a(0.03, 0.06), a(0.006, 0.011), a(0.0018, 0.0042))
                    for i in range(3): pon(k, a(-0.06, 0.06), a(ba + 0.05, en - 0.05), 90 + a(-7, 7), a(0.08, 0.16), a(0.009, 0.016), a(0.0012, 0.003))
    if r.get("falda"):
        ca = h["cadera"]; ba = r["bajo"]
        for k in (0, 1):
            for i in range(r.get("caidas", 9)): pon(k, a(-1, 1) * R(ba) * 1.45, a(ba - 0.02, (ba + ca) / 2), 90 + a(-5, 5), a(0.10, 0.26) * min(1, (ca - ba) / 0.4), a(0.010, 0.022), a(0.002, 0.0055))
            for i in range(5): pon(k, a(-0.16, 0.16), ca + a(-0.03, 0.07), a(-24, 24), a(0.03, 0.06), a(0.006, 0.010), a(0.001, 0.0026))
    return L


def arruga(k, u, v, L, h):
    """Cuánto sale o entra la tela en cada punto por sus pliegues."""
    d = np.zeros(len(u))
    for q, u0, v0, g, l, w, al in L:
        m = np.flatnonzero((k == q) & (abs(u - u0) < 2.4 * (l + w)) & (abs(v - v0) < 2.4 * (l + w)))
        if not len(m): continue
        x, y = u[m] - u0, v[m] - v0; c, s = np.cos(g), np.sin(g); t, n = x * c + y * s, -x * s + y * c; n = n + 2.2 * w * np.sin(t / l * 1.1) * 0.35; d[m] += al * np.exp(-(t / l) ** 2) * (np.exp(-(n / w) ** 2) - 0.55 * np.exp(-((n + 1.7 * w) / (1.3 * w)) ** 2))
    return d


# ── Costuras y parches: alturas en metros que se dibujan en el relieve ───────────────────────────────────────────────
def _ruido(u, v, paso, n=0):
    """Ruido parejo y suave de −1 a 1, siempre el mismo para el mismo lugar."""
    x, y = u / paso + 31.7 * n, v / paso + 17.3 * n; i, j = np.floor(x), np.floor(y); a, b = x - i, y - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); g = lambda p, q: (np.sin(p * 127.1 + q * 311.7 + n * 7.7) * 43758.5453) % 1 * 2 - 1
    return (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b


def arruguitas(u, v, fuerza, paso=0.030):
    """Las arrugas chiquitas del lino y del algodón: crestas finas que se cruzan. Devuelve metros."""
    x, y = u + 0.008 * _ruido(u, v, 0.045, 1), v + 0.008 * _ruido(u, v, 0.045, 2); h = np.zeros(len(u))
    for n, (p, a) in enumerate(((paso, 1.0), (paso * 0.48, 0.45))): h += a * (1 - np.minimum(1, abs(_ruido(x * 1.5, y * 0.8, p, n + 3)) * 2.2)) ** 2 * np.clip(0.5 + _ruido(u, v, 0.09, n + 9), 0, 1)
    return h * fuerza * 0.55


def dibuja(T, k, u, v, borde, fino=0.0, P=None, hilo=1.0):
    """T: lista de trazos. Devuelve (altura en m, sombra 0..1, de qué es o −1, hilo 0..1). `borde`: metros a la orilla de la prenda. `fino`: cuánto se arruga de cerca."""
    h, s, q, hi = np.zeros(len(u)), np.zeros(len(u)), np.full(len(u), -1), np.zeros(len(u)); PASO, PUN = 0.0042, 0.0029; frunce = lambda a, d, an: 0.00042 * np.sin(2 * np.pi * a / 0.0125 + 2.2 * _ruido(u, v, 0.02, 5)) * np.exp(-(d / an) ** 2)
    def puntada(n, a, d):                                                   # cada puntada, un hilito que se hunde en sus dos puntas
        nonlocal h, s, hi; f = (a % PASO) / PUN; w = np.exp(-(n / (0.00062 * hilo)) ** 2) * d; en = f < 1; h += w * np.where(en, 0.00042 * np.sin(np.pi * np.clip(f, 0, 1)) ** 0.5, -0.00030); hi = np.maximum(hi, np.minimum(1, 1.25 * np.exp(-(n / (0.00058 * hilo)) ** 2)) * d * en); s = np.maximum(s, 0.45 * np.where(en, np.exp(-((abs(n) - 0.0012 * hilo) / 0.0005) ** 2) * 0.6, w) * d)
    if fino: h += arruguitas(u, v, fino) * np.clip(borde / 0.03, 0.25, 1)
    for t in T:
        z = t[0]; m = np.isin(k, t[1])
        if z == "caja":                                                     # parche: bolsa, tapeta, pretina
            _, _, u0, u1, v0, v1, al, slot = t; bu, bv = np.minimum(u - u0, u1 - u), np.minimum(v - v0, v1 - v); b = np.minimum(bu, bv); a = np.where(bu < bv, v, u); ad = suave(-0.0008, 0.0012, b) * m; h += al * ad + frunce(a, b - 0.006, 0.008) * m * (b > 0); s = np.maximum(s, 0.60 * np.exp(-(np.minimum(b + 0.0004, 0.01) / 0.0014) ** 2) * m * (b > -0.004)); puntada(b - 0.0030, a, m * (b > 0))
            if slot is not None: q = np.where((b > 0) & m, slot, q)
        elif z == "pico":                                                   # bolsa de parche con la punta abajo; con `tapa`, su cartera y su ojal
            _, _, uc, vc, w, al_, pico, tapa, slot = t; x, y = u - uc, v - vc; b = np.minimum(np.minimum(w - abs(x), al_ - y), y + al_ + pico * (1 - abs(x) / w) - pico); a = np.where(w - abs(x) < np.minimum(al_ - y, y + al_), v, u); ad = suave(-0.0008, 0.0012, b) * m; h += 0.0011 * ad + frunce(a, b - 0.006, 0.008) * m * (b > 0); s = np.maximum(s, 0.60 * np.exp(-(np.minimum(b + 0.0004, 0.01) / 0.0014) ** 2) * m * (b > -0.004)); puntada(b - 0.0030, a, m * (b > 0))
            if not tapa: puntada(al_ - 0.016 - y, u, m * (b > 0))
            else: c = np.minimum(w + 0.002 - abs(x), np.minimum(al_ + 0.004 - y, y - al_ + tapa + 0.010 * (1 - abs(x) / w))); ad = suave(-0.0008, 0.0012, c) * m; h += 0.0013 * ad; s = np.maximum(s, 0.65 * np.exp(-(np.minimum(c + 0.0004, 0.01) / 0.0015) ** 2) * m * (c > -0.004)); puntada(c - 0.0030, u, m * (c > 0))
            if slot is not None: q = np.where((b > 0) & m, slot, q)
        elif z == "linea":                                                  # costura: surco con su puntada a un lado (x0,y0)-(x1,y1), y la tela apenas fruncida a los lados
            _, _, u0, v0, u1, v1, punt = t; L = np.hypot(u1 - u0, v1 - v0) + 1e-9; tx, ty = (u1 - u0) / L, (v1 - v0) / L; a = (u - u0) * tx + (v - v0) * ty; n = -(u - u0) * ty + (v - v0) * tx; d = suave(-0.003, 0.0, a) * suave(L + 0.003, L, a) * m
            g = np.exp(-(n / 0.0011) ** 2) * d; h += frunce(a, n, 0.011) * d - 0.0008 * g; s = np.maximum(s, 0.65 * g)
            for o in punt: puntada(n - o, a, d)
        elif z == "costado":                                                # la costura de los lados, donde se juntan las piezas del patrón
            _, _, punt = t; b = np.where(k < 2, np.interp(v, P.Y, P.R) * np.pi / 2, np.where(k < 4, np.interp(-v, P.T, P.Rm) * np.pi, np.interp(v, P.Y, P.Rp) * np.pi / 2)) - abs(u); g = np.exp(-(b / 0.0012) ** 2) * m; h += frunce(v, b, 0.012) * m - 0.0009 * g; s = np.maximum(s, 0.65 * g)
            for o in punt: puntada(b - o, v, m)
        elif z == "ojal":                                                   # ojales: u, alturas, largo, acostado o parado
            _, _, u0, V, la, aco = t
            for v0 in V: x, y = (u - u0, v - v0) if aco else (v - v0, u - u0); d = np.hypot(np.maximum(0, abs(x) - la / 2), y); g = np.exp(-((d - 0.0011) / 0.0006) ** 2) * m; hi = np.maximum(hi, g * (np.sin(x * 2 * np.pi / 0.0011) > -0.4)); h += 0.0003 * g; s = np.maximum(s, 0.9 * (d < 0.0005) * m)
        elif z == "filo":                                                   # raya planchada del pantalón
            _, _, u0, v0, v1, al = t; h += al * np.exp(-(abs(u - u0) / 0.006) ** 1.2) * suave(v0 - 0.02, v0 + 0.05, v) * suave(v1, v1 - 0.06, v) * m
        elif z == "orilla":                                                 # dobladillo o cuello tejido, a tantos metros de la orilla
            _, _, an, al, punt, slot = t; a = np.where((k > 1) | (v < 1.0), u, u + v); h += al * suave(an + 0.001, an - 0.001, borde) * m + frunce(a, borde - an * 0.8, 0.012) * m * (1 if punt else 0); g = np.exp(-((borde - an) / 0.0011) ** 2) * m; s = np.maximum(s, 0.5 * g)
            for o in punt: puntada(borde - o, a, m)
            if slot is not None: q = np.where((borde < an) & m, slot, q)
        elif z == "ribete":                                                 # una franja paralela a la orilla, de tal a tal distancia: vivos, bies y cenefas
            _, _, b0, b1, al, slot = t; b = np.minimum(borde - b0, b1 - borde); h += al * suave(-0.0006, 0.0008, b) * m; s = np.maximum(s, 0.45 * np.exp(-((b + 0.0002) / 0.0010) ** 2) * m)
            if slot is not None: q = np.where((b > 0) & m, slot, q)
        elif z == "ondita":                                                 # festón: la orilla en medias lunas, del segundo color y con su ojito
            _, _, an, paso, slot = t; f = (u + 0.0 * v) / paso % 1 - 0.5; c = an * (0.62 + 0.38 * np.sqrt(np.clip(1 - (2 * f) ** 2, 0, 1))); b = c - borde; h += 0.0009 * suave(-0.0006, 0.0010, b) * m; s = np.maximum(s, 0.55 * np.exp(-(b / 0.0010) ** 2) * m); o = np.hypot(f * paso, borde - an * 0.45); s = np.maximum(s, 0.7 * (o < 0.0022) * m); h -= 0.0009 * np.exp(-(o / 0.0022) ** 2) * m
            if slot is not None: q = np.where((b > 0) & m, slot, q)
        elif z == "canale":                                                 # tejido acanalado junto a la orilla
            _, _, an, paso = t; b = suave(an + 0.002, an - 0.002, borde) * m; c = np.cos(2 * np.pi * u / paso); h += 0.0007 * c * b; s = np.maximum(s, 0.38 * np.maximum(0, -c) * b)
        elif z == "acanalado":                                              # todo el cuerpo acanalado
            _, _, paso, al = t; c = np.cos(2 * np.pi * u / paso); h += al * np.sign(c) * abs(c) ** 0.6 * m; s = np.maximum(s, 0.42 * np.maximum(0, -c) * m)
        elif z == "trenza":                                                 # trenzas de suéter, con su canal a los lados y punto de arroz en medio
            _, _, centros, w, paso = t; fue = np.ones(len(u), bool)
            for c0 in centros:
                x = u - c0; d = abs(x) < w; fue &= abs(x) > w * 1.35; r = np.full(len(u), -1.0)
                for i in range(3): f = 2 * np.pi * (v / paso + i / 3); xc = w * 0.52 * np.sin(f); al = np.sqrt(np.clip(1 - ((x - xc) / (w * 0.46)) ** 2, 0, 1)) * (0.72 + 0.28 * np.cos(2 * f)); r = np.maximum(r, al)
                h += np.where(d & m, 0.0030 * np.maximum(r, 0), 0); s = np.maximum(s, np.where(d & m, 0.60 * np.clip(1 - 2.2 * r, 0, 1), 0)); g = np.exp(-((abs(x) - w * 1.16) / 0.0016) ** 2) * m; s = np.maximum(s, 0.45 * g); h -= 0.0010 * g
            g = np.cos(2 * np.pi * u / 0.0085) * np.cos(2 * np.pi * v / 0.0085) * fue * m; h += 0.0006 * g; s = np.maximum(s, 0.28 * np.maximum(0, -g))
        elif z == "tablas":                                                 # tablones o plisado
            _, _, paso, al, v1 = t; f = (u / paso) % 1; b = suave(v1, v1 - 0.03, v) * m; h += al * (f - 0.5) * b; s = np.maximum(s, 0.5 * np.exp(-(np.minimum(f, 1 - f) * paso / 0.002) ** 2) * b)
        elif z == "alforzas":                                               # alforcitas al pecho: (u0, u1, v0, v1, cuántas)
            _, _, u0, u1, v0, v1, n = t; f = (u - u0) / (u1 - u0) * n; d = m * (u > u0) * (u < u1) * suave(v0 - 0.004, v0 + 0.004, v) * (v < v1); g = np.exp(-(((f % 1) - 0.5) / 0.16) ** 2) * d; h += 0.0010 * g; s = np.maximum(s, 0.5 * np.exp(-(((f % 1) - 0.82) / 0.10) ** 2) * d)
        elif z == "frunce":                                                 # fruncido: la tela recogida entre v0 y v1 (o a lo alto si `alto`), en pliegues finos que nacen ahí
            _, _, u0, u1, v0, v1, al, alto = t; x, y = (v, u) if alto else (u, v); a0, a1, b0, b1 = (v0, v1, u0, u1) if alto else (u0, u1, v0, v1); d = m * suave(a0 - 0.008, a0 + 0.008, x) * suave(a1 + 0.008, a1 - 0.008, x) * np.clip(1 - abs((y - (b0 + b1) / 2) / ((b1 - b0) / 2)), 0, 1) ** 0.6; c = np.sin(2 * np.pi * x / 0.0115 + 2.6 * _ruido(x, y * 0.25, 0.016, 8)) * (0.65 + 0.35 * _ruido(x, y, 0.03, 4)); h += al * c * d; s = np.maximum(s, 0.40 * np.maximum(0, -c) * d)
        elif z == "bordado":                                                # cenefa bordada: flores y hojas del segundo color entre v0 y v1 (o pegada a la orilla si son distancias negativas)
            _, _, b0, b1, paso, slot = t; y = (borde if b0 >= 0 and b1 < 0.2 else v); f = np.minimum(y - b0, b1 - y); x = (u / paso) % 1 - 0.5; c, al = (b0 + b1) / 2, (b1 - b0) / 2; yy = (y - c) / al; r, an = np.hypot(x * paso / al, yy), np.arctan2(yy, x * paso / al); fl = r < 0.44 + 0.22 * np.cos(5 * an); ho = (abs(yy - 0.45 * np.sin(2 * np.pi * u / paso)) < 0.10) | (np.hypot((abs(x) - 0.5) * paso / al * 1.3, yy * 2.0) < 0.42); g = (fl | ho) & (f > 0) & m; ce = (r < 0.13) & m; h += np.where(g, 0.0008 + 0.0002 * np.sin((u + v) * 2 * np.pi / 0.0016), 0) - 0.0005 * ce; s = np.maximum(s, 0.5 * ce); q = np.where(g & ~ce, slot, q)
        elif z == "encaje":                                                 # calado: anillos y flores
            _, _, paso, al = t; x, y = (u / paso) % 1 - 0.5, (v / paso + 0.5 * (np.floor(u / paso) % 2)) % 1 - 0.5; rr, an = np.hypot(x, y), np.arctan2(y, x); f = 0.30 + 0.09 * np.cos(6 * an); g = np.exp(-((rr - f) / 0.05) ** 2) + np.exp(-(rr / 0.09) ** 2); h += al * g * m; s = np.maximum(s, 0.55 * (1 - np.clip(g, 0, 1)) * m)
        elif z == "panel":                                                  # una parte de la prenda del segundo color, con la orilla que diga la función(u, v) → metros hacia adentro
            _, _, fun, slot = t; b = fun(u, v); q = np.where((b > 0) & m, slot, q); g = np.exp(-(b / 0.0012) ** 2) * m; s = np.maximum(s, 0.5 * g); h -= 0.0006 * g
    return h, np.clip(s, 0, 1), q, np.clip(hi, 0, 1)


# ── Piezas cosidas encima: cada una devuelve (puntos, triángulos, de qué es) ─────────────────────────────────────────────
def boton(c, n, r=0.0058, alto=0.0024, lados=12):
    n = n / np.linalg.norm(n); a = np.cross(n, [0, 1, 0.01]); a /= np.linalg.norm(a); b = np.cross(n, a); th = np.arange(lados) / lados * 2 * np.pi; an = np.cos(th)[:, None] * a + np.sin(th)[:, None] * b
    P = np.vstack([c + an * r - n * 0.001, c + an * r + n * alto * 0.7, c + an * r * 0.78 + n * alto, c + an * r * 0.55 + n * alto * 0.65, [c + n * alto * 0.65]]); T = []
    for k in range(3): T += [[k * lados + i, k * lados + (i + 1) % lados, (k + 1) * lados + (i + 1) % lados] for i in range(lados)] + [[k * lados + i, (k + 1) * lados + (i + 1) % lados, (k + 1) * lados + i] for i in range(lados)]
    T += [[3 * lados + i, 3 * lados + (i + 1) % lados, 4 * lados] for i in range(lados)]; T = np.array(T); f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); return P, (T if (f @ n).sum() > 0 else T[:, ::-1])


def lazo(p, t, cual):
    """Las orillas de la prenda como vueltas cerradas ordenadas; se escoge una con `cual` (función de la vuelta → número; gana la mayor)."""
    e = orilla(t); sig = {int(a): int(b) for a, b in e}; V = []
    while sig:
        a = next(iter(sig)); l = [a]
        while l[-1] in sig:
            b = sig.pop(l[-1])
            if b == l[0]: break
            l.append(b)
        if len(l) > 12: V.append(l)
    return max(V, key=lambda l: cual(p[l])) if V else []


def remuestrea(q, n, cerrada=True):
    if cerrada: q = np.vstack([q, q[:1]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; x = np.linspace(0, s[-1], n + (1 if cerrada else 0)); r = np.stack([np.interp(x, s, q[:, k]) for k in range(3)], 1); return r[:-1] if cerrada else r


def tira(F, cara=1):
    """Una superficie de una rejilla de puntos [filas, columnas, 3]."""
    n, m = F.shape[:2]; i = np.arange((n - 1) * m).reshape(n - 1, m)[:, :-1].ravel(); T = np.vstack([np.c_[i, i + 1, i + m + 1], np.c_[i, i + m + 1, i + m]]); return F.reshape(-1, 3), T if cara > 0 else T[:, ::-1]


def cuello_camisa(p, t, M, alto=0.030, hoja=0.044, punta=0.022, pico=0.030, abre=0.010, n=72, parado=False):
    """Pie de cuello y hoja doblada, alrededor del escote: abraza la nuca, se dobla parejo y baja al frente con sus dos picos recostados en la camisa."""
    l = lazo(p, t, lambda q: q[:, 1].mean()); q = p[l]; c = q.mean(0); a = np.arctan2(q[:, 0] - c[0], q[:, 2] - c[2]); i = int(np.argmin(abs(a))); q = np.roll(q, -i, 0)
    if (np.roll(a, -i)[3] < 0): q = np.roll(q[::-1], 1, 0)
    q = remuestrea(np.vstack([q, q[:1]]), n, False); s = np.linspace(0, 1, n); lado = np.where(s < 0.5, 1.0, -1.0); fr = np.maximum(suave(0.20, 0.0, s), suave(0.80, 1.0, s)); y, x = np.array([0, 1.0, 0]), np.array([1.0, 0, 0])
    def pareja(v, veces):                                                                      # alisa a lo largo sin mover las puntas
        for _ in range(veces): v[1:-1] = (v[:-2] + 2 * v[1:-1] + v[2:]) / 4
        return v
    b = pareja(q.copy(), 6); b[:, 0] += lado * abre * 0.25 * fr; lin = pareja(b.copy(), 60)[:, 1]; lin = np.maximum(lin, b[:, 1] - alto * 0.5) * (1 - fr) + b[:, 1] * fr         # lo alto del pie va parejo aunque el escote suba en los hombros
    f = b - c; f[:, 1] = 0; f /= np.linalg.norm(f, axis=1, keepdims=True) + 1e-9; f = pareja(f, 10); al = (lin + alto * (1 - 0.25 * fr) - b[:, 1])[:, None]
    def fuera(v, sale):                                                                        # nunca adentro del cuello de quien la trae
        for _ in range(3): v = v + f * np.clip(sale - M.c.piel(v), 0, 0.02)[:, None]
        return v
    A = [b - f * 0.001 - y * 0.005, fuera(b - f * 0.003 + y * al * 0.5, 0.004), pareja(fuera(b - f * 0.008 + y * al, 0.005), 4)]
    if not parado:
        d0 = A[-1]; A += [d0 + f * 0.0015 + y * 0.0028, d0 + f * 0.0048 + y * 0.0012]; o = A[-1]; w = (hoja + punta * fr ** 1.5)[:, None]; kd = M.kprenda
        d = f * (0.62 - 0.30 * fr)[:, None] - y * (0.78 + 0.17 * fr)[:, None] + x * (lado * pico / 0.060 * fr ** 2)[:, None]; d /= np.linalg.norm(d, axis=1, keepdims=True); N = None
        for g, sale in ((0.2, 0.004), (0.45, 0.0055), (0.72, 0.0065), (1.0, 0.0070)):
            v = o + d * w * g
            for _ in range(3): e, k = kd.query(v, 24); N = M.nprenda[k].mean(1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; h = ((v[:, None] - M.pprenda[k]) * N[:, None]).sum(2).min(1); v = v + N * np.maximum(0, sale - h)[:, None] * (e[:, :1] < 0.05); v = pareja(v, 2)
            A.append(v)
        A += [v - N * 0.0026, A[-2] - N * 0.0026]                                              # el grueso de la orilla y su vuelta por abajo
    return tira(np.array(A), -1)


def solapa(p, t, M, y0, ancho=0.075, n=44, chal=False, muesca=0.72, pasos=8):
    """La solapa: sigue la orilla del escote del saco desde el botón (altura y0) hasta la nuca y se recuesta en el saco, caminando sobre la tela."""
    l = lazo(p, t, lambda q: q[:, 1].mean()); q = p[l]; c = M.c.H["cuello"]; S = []
    for lado in (1, -1):
        k = q[(q[:, 0] * lado > -0.002) & (q[:, 1] > y0)]; k = remuestrea(k[np.argsort(_avance(k, M))], n, False); k = suaviza_linea(k, 3); s = np.linspace(0, 1, n); d = np.gradient(k, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
        w = ancho * np.clip(s / 0.16, 0, 1) ** 0.8 * (1 - 0.45 * suave(0.6, 0.85, s))
        if not chal: w = w * (1 - 0.50 * np.exp(-((s - muesca) / 0.026) ** 2)) * (1 + 0.24 * np.exp(-((s - muesca + 0.085) / 0.06) ** 2))
        fuera = k - [0, 0, c[2]]; fuera[:, 1] *= 0.0; x, F, u = k.copy(), [], None
        for g in range(pasos + 1):
            dist, i = M.kprenda.query(x, 6); nn = M.nprenda[i].mean(1); nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9; base = M.pprenda[i[:, 0]]; x = x - nn * ((x - base) * nn).sum(1, keepdims=True)
            if u is None:
                u = np.cross(nn, d); u *= 1 if (u * fuera).sum() > 0 else -1; u = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 4, "edge"), np.ones(9) / 9, "valid"), 0, u); F += [k - nn * 0.003, k + nn * 0.004]
            else: F.append(x + nn * (0.0065 - 0.0025 * g / pasos))
            v = u - nn * (u * nn).sum(1, keepdims=True); v /= np.linalg.norm(v, axis=1, keepdims=True) + 1e-9; u = v; x = x + v * (w / pasos)[:, None]
        F.append(x - nn * 0.001 - v * (w / pasos)[:, None]); S.append(tira(np.array(F), -lado))
    return S


def suaviza_linea(k, veces):
    for _ in range(veces): k = np.vstack([k[:1], k[1:-1] * 0.5 + (k[:-2] + k[2:]) * 0.25, k[-1:]])
    return k


def _avance(k, M):
    """Orden a lo largo de la solapa: sube por el frente y luego va a la nuca."""
    return k[:, 1] - np.where(k[:, 2] < M.c.H["cuello"][2] + 0.02, -(M.c.H["cuello"][2] + 0.02 - k[:, 2]) * 3, 0)


def frente(M, t, x, y):
    """Qué tan al frente está la tela en ese punto."""
    p = t["p"]; k = np.flatnonzero((np.hypot(p[:, 0] - x, p[:, 1] - y) < 0.02) & (p[:, 2] > M.c.torso.centro(y)[1])); return float(np.percentile(p[k, 2], 80)) if len(k) else float(M.c.torso.centro(y)[1] + 0.1)


def corbata(M, t, y0, y1, n=22):
    """La corbata: su nudo y la pala, recargada en la camisa."""
    Y = np.linspace(y0 - 0.014, y1, n); s = np.linspace(0, 1, n); w = 0.013 + 0.030 * s ** 0.8; Z = np.array([frente(M, t, 0, y) for y in Y]); Z = np.convolve(np.pad(Z, 3, "edge"), np.ones(7) / 7, "valid") + 0.004; C = (-1, -0.96, -0.4, 0, 0.4, 0.96, 1); al = (-0.004, 0.0015, 0.003, 0.0035, 0.003, 0.0015, -0.004)
    F = np.stack([np.stack([w * c, Y, Z + a], 1) for c, a in zip(C, al)], 0); z0 = frente(M, t, 0, y0) + 0.006; K = []
    for y, a, g in ((y0 + 0.018, 0.019, 0.000), (y0 + 0.014, 0.020, 0.009), (y0, 0.0165, 0.0115), (y0 - 0.015, 0.0125, 0.009), (y0 - 0.019, 0.012, 0.000)): K.append([[a * np.sin(v), y, z0 - 0.004 + g * np.cos(v)] for v in np.linspace(-np.pi / 2, np.pi / 2, 9)])
    return [tira(F, -1), tira(np.array(K), -1)]


def tubo(q, r, lados=6, cerrado=True):
    """Un cordón o tirante a lo largo de una línea."""
    n = len(q); d = np.roll(q, -1, 0) - np.roll(q, 1, 0) if cerrado else np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; u = np.cross(d, [0, 0, 1.0]); u /= np.linalg.norm(u, axis=1, keepdims=True) + 1e-9; w = np.cross(d, u); th = np.arange(lados + 1) / lados * 2 * np.pi; r = np.broadcast_to(r, n)
    F = np.stack([q + (np.cos(a) * u + np.sin(a) * w) * r[:, None] for a in th], 1); F = np.vstack([F, F[:1]]) if cerrado else F; return tira(F, 1)


def mono(c, n, ancho=0.05, grueso=0.006, cae=0.09, lado=None, chico=1.0):
    """Un moño: dos lazadas, su nudo y dos puntas que caen. `lado`: hacia dónde se abren las lazadas (si no, a lo ancho del cuerpo)."""
    n = n / np.linalg.norm(n); x = np.cross([0, 1, 0], n) if lado is None else lado - n * (np.asarray(lado) @ n); x /= np.linalg.norm(x); y = np.cross(n, x); S = []
    for l in (-1, 1):
        s = np.linspace(0, 2 * np.pi, 22); q = c + np.outer(l * ancho * 0.5 * (1 - np.cos(s)), x) + np.outer(0.011 * chico * np.sin(s), n) + np.outer(0.004 * np.sin(s * 0.5), y); w = (0.008 + 0.010 * np.sin(s / 2) ** 0.7) * chico; F = np.stack([q + np.outer(w * g, y) for g in (-1, -0.33, 0.33, 1)], 0); S.append(tira(F, l))
        if cae: s = np.linspace(0, 1, 10); q = c + np.outer(l * (0.004 + 0.030 * s) * chico, x) - np.outer(cae * s, y) + np.outer((0.006 + 0.004 * np.sin(s * 5)) * chico, n); w = (0.006 + 0.007 * s) * chico; F = np.stack([q + np.outer(w * g, x) for g in (-1, 0, 1)], 0); F[1] += n * 0.002; S.append(tira(F, 1))
    P, T = boton(c + n * 0.004 * chico, n, 0.009 * chico, 0.010 * chico, 10); S.append((P, T)); return S


def hebilla(c, n, x, ancho=0.030, alto=0.030, r=0.0018, aguja=True):
    """Una hebilla de metal acostada en la tela: marco de esquinas redondas y su aguja. `x`: hacia dónde corre la correa."""
    c, n, x = np.asarray(c, float), np.asarray(n, float), np.asarray(x, float); n = n / np.linalg.norm(n); x = x - n * (x @ n); x /= np.linalg.norm(x); y = np.cross(n, x); a = np.linspace(0, 2 * np.pi, 28, endpoint=False); k = lambda v: np.sign(v) * abs(v) ** 0.42; q = c + np.outer(k(np.cos(a)) * ancho / 2, x) + np.outer(k(np.sin(a)) * alto / 2, y) + n * r; S = [tubo(q, r, 7)]
    if aguja: S.append(tubo(c + np.outer(np.linspace(-ancho / 2, ancho / 2 + r, 6), x) + n * r * 2.1, r * 0.7, 5, False))
    return S


def banda(t, y, alto=0.034, sale=0.0035, grueso=0.0022, n=110, curva=None):
    """Un cinturón o fajín alrededor de la tela a la altura y, con su grueso. `curva(ángulo)`: cuánto sube o baja en cada lado."""
    F = []; Y = np.linspace(-1, 1, 5)
    R = [anillo(t, y + alto / 2 * g, n, sale) for g in Y]; c = (lambda q: 0) if curva is None else (lambda q: curva(np.arctan2(q[:, 0], q[:, 2])))
    for g, (q, m) in zip(Y, R): F.append(q + m * grueso * (1 - 0.5 * g ** 4) + np.c_[q[:, 0] * 0, c(q) + q[:, 0] * 0, q[:, 0] * 0])
    F = [R[0][0] - R[0][1] * 0.001 + (F[0] - R[0][0]) * [0, 1, 0]] + F + [R[-1][0] - R[-1][1] * 0.001 + (F[-1] - R[-1][0]) * [0, 1, 0]]; F = np.array([np.vstack([q, q[:1]]) for q in F]); P, T = tira(F, 1); e = P[T].mean(1) - R[2][0].mean(0); f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); return P, (T if (f * e * [1, 0, 1]).sum() > 0 else T[:, ::-1])


def rosa(c, n, r=0.050, vueltas=(4, 5, 6, 7), semilla=1):
    """Una rosa de tela: pétalos en vueltas, cerrados al centro y abiertos afuera, con la orilla volteada."""
    c, n = np.asarray(c, float), np.asarray(n, float); n = n / np.linalg.norm(n); x = np.cross([0, 1, 0.01], n); x /= np.linalg.norm(x); y = np.cross(n, x); g = np.random.default_rng(semilla); S = []; N = len(vueltas)
    for i, k in enumerate(vueltas):
        u = (i + 1) / N; R0, R1, al = r * (0.05 + 0.22 * i / N), r * u, r * (0.95 - 0.62 * u)
        for j in range(k):
            a0 = 2 * np.pi * (j / k + 0.13 * i) + g.normal(0, .06); an = np.pi / k * 1.45; th = np.linspace(-1, 1, 7); F = []
            for v in (0, .35, .7, .92, 1.0): q = a0 + th * an * (0.55 + 0.45 * np.sin(np.pi * min(v, .8) / .9)); ra = R0 + (R1 - R0) * v ** (1.0 + .5 * (1 - u)) * (1 - .16 * th ** 2); z = al * np.sin(v * np.pi * .5) * (1 - .20 * th ** 2) - (r * .10 * u if v == 1.0 else 0) + r * .03 * np.sin(th * 5 + j); F.append(c + np.outer(np.cos(q) * ra, x) + np.outer(np.sin(q) * ra, y) + np.outer(z + .002, n))
            S.append(tira(np.array(F), -1))
    return S


def perlas(q, n, r=0.0030, paso=0.0078, sale=0.0016):
    """Un hilo de cuentas cosido a una orilla cerrada."""
    L = np.linalg.norm(np.roll(q, -1, 0) - q, axis=1).sum(); k = int(L / paso); c = remuestrea(q + n * sale, k); m = n[np.linspace(0, len(n), k, endpoint=False).astype(int)]; P, T = [], []; d = np.roll(c, -1, 0) - c; d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; w = np.cross(m, d)
    V = np.stack([c + d * r, c + w * r, c - d * r, c - w * r, c + m * r, c - m * r], 1); t = np.array([[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [1, 0, 5], [2, 1, 5], [3, 2, 5], [0, 3, 5]]); V = V.reshape(-1, 3); T = (np.arange(k)[:, None, None] * 6 + t[None]).reshape(-1, 3); f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); mal = (f * (V[T].mean(1) - np.repeat(c, 8, 0))).sum(1) < 0; T[mal] = T[mal][:, ::-1]; return V, T


def cordon_nuca(M, t, alto=0.016, sale=0.004):
    """La cinta que amarra un halter por la nuca: sale de un tirante, rodea el cuello por atrás y llega al otro."""
    p = t["p"]; E = []
    for l in (1, -1): k = p[p[:, 0] * l > 0]; k = k[k[:, 1] > k[:, 1].max() - 0.05]; k = k[k[:, 2] < k[:, 2].min() + 0.008]; E.append(k.mean(0))
    c = M.c.H["cuello"]; a = np.linspace(0, np.pi, 41); m = (E[0] + E[1]) / 2; w = abs(E[0][0] - E[1][0]) / 2; q = np.c_[w * np.cos(a), m[1] + 0.022 * np.sin(a), m[2] - 0.075 * np.sin(a)]
    for _ in range(40): e = M.c.piel(q); f = q - [0, 0, c[2]]; f[:, 1] = 0; f /= np.linalg.norm(f, axis=1, keepdims=True) + 1e-9; q = q + f * (np.clip(sale - e, -0.004, 0.004) * (np.sin(a) > 0.02))[:, None]
    for _ in range(4): q[1:-1] = (q[:-2] + q[1:-1] * 2 + q[2:]) / 4
    return tira(np.stack([q + [0, alto / 2 * g, 0] + f * (0.0008 * (1 - g * g)) for g in (-1, 0, 1)]), 1)


# ── Lo de noche: plumas, volantes, moños grandes y capas ─────────────────────────────────────────────────────────────
def plumas(q, n, azar, largo=0.075, ancho=0.011, abre=0.55, cae=1.0, filas=2):
    """Plumas cosidas a lo largo de una orilla `q` (cerrada), con su lado de afuera `n`: cada una nace ahí, se abre y se dobla con su peso."""
    L = np.linalg.norm(np.roll(q, -1, 0) - q, axis=1).sum(); k = int(L / 0.0085) * filas; s = np.linspace(0, len(q), k, endpoint=False) + azar.uniform(-.4, .4, k); i = s.astype(int) % len(q); r = np.array([0, 1.0, 0]); P, T = [], []
    for j, a in enumerate(i):
        d = q[(a + 1) % len(q)] - q[a - 1]; d = d / (np.linalg.norm(d) + 1e-9); o = n[a] * [1, 0, 1]; o = o / (np.linalg.norm(o) + 1e-9); la = largo * azar.uniform(.7, 1.15); g = azar.normal(0, .35); ab = abre * azar.uniform(.5, 1.5); w = ancho * azar.uniform(.8, 1.3); c = q[a] + r * 0.012 * (j % filas); F = []
        for u in (0, .35, .7, 1.0): m = c + o * (0.003 + la * ab * np.sin(u * 1.35)) + d * la * g * u * u - r * la * cae * (u ** 1.5) * (1 - .25 * ab); z = w * (0.25 + 1.0 * np.sin(np.pi * min(1, .12 + .80 * u))); F.append([m - d * z, m + d * z])
        F = np.array(F); b = len(P) * 8; P.append(F.reshape(-1, 3)); ce = np.cross(F[1, 1] - F[1, 0], F[2, 0] - F[1, 0]) @ o > 0; T += [[b + 2 * h + x for x in t] for h in range(3) for t in (((0, 1, 3), (0, 3, 2)) if ce else ((0, 3, 1), (0, 2, 3)))]
    return np.vstack(P), np.array(T)


def volante(q, n, alto=0.11, abre=0.05, ondas=22, am=0.016, filas=5, semilla=1.0):
    """Un olán cosido a una línea cerrada: cae y se abre en ondas."""
    m = len(q); th = np.arange(m + 1) / m * 2 * np.pi; Q, N_ = np.vstack([q, q[:1]]), np.vstack([n, n[:1]]) * [1, 0, 1]; N_ /= np.linalg.norm(N_, axis=1, keepdims=True) + 1e-9; F = []
    for u in np.linspace(0, 1, filas): F.append(Q + N_ * (0.003 + abre * u + am * u ** .8 * np.sin(ondas * th + semilla + .8 * np.sin(3 * th)))[:, None] - np.array([0, 1, 0]) * alto * u)
    P, T = tira(np.array(F), -1); f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); c = P[T].mean(1) - Q.mean(0); return P, (T if (f * c * [1, 0, 1]).sum() > 0 else T[:, ::-1])


def mono_grande(c, n, ancho=0.22, alto=0.055, cae=0.30, hondo=0.035):
    """Un moño de alta costura: lazadas anchas y llenas, el nudo fruncido y dos caídas largas."""
    n = n / np.linalg.norm(n); x = np.cross([0, 1, 0], n); x /= np.linalg.norm(x); y = np.cross(n, x); S = []; G = np.linspace(-1, 1, 9)
    for l in (-1, 1):
        s = np.linspace(0, 2 * np.pi, 34); e = 0.5 * (1 - np.cos(s)); w = alto * (0.16 + 0.84 * np.sin(s / 2) ** 0.75); F = []
        for g in G: F.append(c + np.outer(l * ancho * e, x) + np.outer(hondo * (np.sin(s) * .8 + .25 * e) * (1 - .25 * g * g) + 0.0035 * np.sin(g * 9 + 2 * e) * (1 - e), n) + np.outer(w * g - 0.16 * ancho * e ** 2 * (1 - 0) , y))
        S.append(tira(np.array(F), l))
        if cae:
            s = np.linspace(0, 1, 16); F = [c + np.outer(l * (0.010 + 0.28 * ancho * s), x) - np.outer(cae * s * (1 - .05 * g * l), y) + np.outer(0.008 + 0.012 * np.sin(s * 6 + g) * s + 0.004 * np.cos(g * 7), n) + np.outer((alto * (0.22 + 0.62 * s)) * g, x) for g in G]; S.append(tira(np.array(F), 1))
    th = np.linspace(0, 2 * np.pi, 15); F = [c + np.outer(alto * .36 * np.cos(th) * (1 - .22 * (1 - g * g)), x) + np.outer(0.012 + hondo * .72 * np.sin(th), n) + y * alto * .52 * g for g in np.linspace(-1, 1, 7)]; S.append(tira(np.array(F), 1)); return S


def capa_larga(M, t, y0, y1, ancho=0.155, vuelo=0.30, atras=0.030, ondas=5, filas=26, cols=33):
    """Una capa que nace en la espalda, a la altura y0, y cae hasta y1: cuelga por fuera del vestido."""
    p = t["p"]; Y = np.linspace(y0, y1, filas); s = np.linspace(-1, 1, cols); b = np.linspace(0, 1, filas); F = []; z_ = None
    for y, u in zip(Y, b):
        k = (abs(p[:, 1] - y) < 0.015) & (p[:, 2] < M.c.torso.centro(np.clip(y, .8, 1.35))[1] + .02); zt = p[k, 2].min() if k.sum() > 5 else (z_ if z_ is not None else -0.12); z_ = zt if z_ is None else min(zt, z_ - 0.0005); w = ancho + (vuelo - ancho) * u ** 1.1; on = (0.006 + 0.030 * u) * np.cos(s * np.pi * ondas + .6 * np.sin(s * 3)); F.append(np.c_[s * w, np.full(cols, y) + .012 * (1 - u) * s ** 2, z_ - atras * (.35 + u) + on + .055 * s ** 2 * (1 - .4 * u)])
    return tira(np.array(F), 1)


def vuelta(t, cual, n=150):
    """La orilla de una tela, pareja y cerrada, con su normal: (puntos, normales). `cual` escoge cuál (gana la mayor)."""
    from scipy.spatial import cKDTree
    q = remuestrea(t["p"][lazo(t["p"], t["t"], cual)], n); return q, t["g"][cKDTree(t["p"]).query(q)[1]]


def anillo(t, y, n=150, sale=0.004):
    """Una vuelta alrededor de la tela a la altura y."""
    p = t["p"]; k = abs(p[:, 1] - y) < 0.005; q, g = p[k], t["g"][k]; x = np.sort(abs(q[:, 0])); w = np.flatnonzero(np.diff(x) > 0.010); k = abs(q[:, 0]) <= (x[w[w > len(x) * 0.25][0]] if (w > len(x) * 0.25).any() else 9); q, g = q[k], g[k]; c = np.array([q[:, 0].mean(), (q[:, 2].min() + q[:, 2].max()) / 2]); a = np.arctan2(q[:, 0] - c[0], q[:, 2] - c[1]); r = np.hypot(q[:, 0] - c[0], q[:, 2] - c[1]); o = np.argsort(a); th = np.arange(n) / n * 2 * np.pi - np.pi; R = np.interp(th, a[o], r[o], period=2 * np.pi); R = np.convolve(np.pad(R, 4, "wrap"), np.ones(9) / 9, "valid") + sale; return np.c_[c[0] + R * np.sin(th), np.full(n, y), c[1] + R * np.cos(th)], np.c_[np.sin(th), np.zeros(n), np.cos(th)]
