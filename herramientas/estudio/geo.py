# RLR · Isla La Encantada — Ricardo López Reyero
# Forma de la isla v3 (numpy puro): costa irregular con bahías, volcán erosionado con cráter y lago,
# colinas, acantilados, penínsulas de Villa Horizonte (norte) y del restaurante (oeste-suroeste),
# laguna turquesa y caída al azul profundo. La comparten el terreno, el plano y el mar.
# Coordenadas de mapa en metros: e = este, n = norte. θ en grados desde el norte hacia el este.
import numpy as np

_RLR = "Ricardo López Reyero"

VOLCAN = (120.0, 180.0)           # (e, n) del centro del cráter
TH_REST = 250.0                   # dirección del restaurante
MEDIA = 2600.0                    # el terreno cubre ±MEDIA
PASO = 4.0                        # metros por celda de la retícula


def pol(theta, r):
    t = np.radians(theta)
    return r * np.sin(t), r * np.cos(t)


HORIZONTE = (0.0, 2085.0)
REST = pol(TH_REST, 1950.0)


# ── Ruido determinista (value noise con interpolación suave) ────────────────────────────────
def _hash(ix, iy, semilla):
    h = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + semilla * 1442695041) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h = h ^ (h >> 16)
    return (h & 0xFFFFFF).astype(np.float64) / float(0xFFFFFF)


def ruido(x, y, semilla=0):
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    ix, iy = np.floor(x), np.floor(y)
    fx, fy = x - ix, y - iy
    fx = fx * fx * fx * (fx * (fx * 6 - 15) + 10)
    fy = fy * fy * fy * (fy * (fy * 6 - 15) + 10)
    a = _hash(ix, iy, semilla)
    b = _hash(ix + 1, iy, semilla)
    c = _hash(ix, iy + 1, semilla)
    d = _hash(ix + 1, iy + 1, semilla)
    return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy


def fbm(x, y, octavas=5, semilla=0, ganancia=0.5):
    s, amp, tot = 0.0, 1.0, 0.0
    for o in range(octavas):
        s = s + amp * ruido(x * 2 ** o, y * 2 ** o, semilla + o * 17)
        tot += amp
        amp *= ganancia
    return s / tot


def crestas(x, y, octavas=4, semilla=0):
    s, amp, tot = 0.0, 1.0, 0.0
    for o in range(octavas):
        v = 1.0 - np.abs(2.0 * ruido(x * 2 ** o, y * 2 ** o, semilla + o * 31) - 1.0)
        s = s + amp * v * v
        tot += amp
        amp *= 0.5
    return s / tot


def suave(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _dang(theta, centro):
    return (theta - centro + 180.0) % 360.0 - 180.0


def costa(theta):
    """Radio de la costa (m) según el ángulo."""
    t = np.radians(theta)
    r = (1600 + 115 * np.sin(2 * t + 0.4) + 85 * np.sin(3 * t + 1.3) + 48 * np.sin(5 * t + 2.1)
         + 26 * np.sin(8 * t + 0.5) + 12 * np.sin(13 * t + 1.0))
    r = r - 165 * np.exp(-(_dang(theta, 180) / 30) ** 2)      # bahía principal (hotel)
    r = r - 190 * np.exp(-(_dang(theta, 140) / 9) ** 2)       # bahía de la marina
    r = r - 110 * np.exp(-(_dang(theta, 292) / 10) ** 2)      # caleta oeste
    r = r - 95 * np.exp(-(_dang(theta, 78) / 8) ** 2)         # caleta este
    r = r + 70 * np.exp(-(_dang(theta, 0) / 12) ** 2)         # hombro del istmo de Horizonte
    r = r + 60 * np.exp(-(_dang(theta, TH_REST) / 9) ** 2)    # hombro del istmo del restaurante
    return r


def acantilado(theta):
    """0 = playa, 1 = acantilado (costa norte y noreste)."""
    a = suave(318, 328, theta % 360) * (1 - suave(350, 356, theta % 360))
    b = suave(6, 14, theta % 360) * (1 - suave(48, 58, theta % 360))
    return np.maximum(a, b)


def _seg(e, n, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    t = np.clip(((e - ax) * dx + (n - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
    return np.hypot(e - (ax + t * dx), n - (ay + t * dy))


def campos(e, n):
    """Distancias con signo (positivo = tierra): costa general, península Horizonte y península restaurante."""
    e = np.asarray(e, dtype=np.float64)
    n = np.asarray(n, dtype=np.float64)
    r = np.hypot(e, n)
    th = np.degrees(np.arctan2(e, n)) % 360
    d0 = costa(th) - r + 90 * (fbm(e / 520, n / 520, 5, 5) - 0.5) * suave(0, 400, r)
    w = 44 * (fbm(e / 120, n / 120, 4, 9) - 0.5)
    # Horizonte: istmo que se angosta y cabeza irregular
    t_n = np.clip((n - 1500) / 460, 0, 1)
    istmo = (95 - 40 * np.sin(np.pi * t_n)) - np.abs(e - 14 * np.sin(n / 90.0)) - 400 * (np.clip(1500 - n, 0, None) + np.clip(n - 1990, 0, None)) / 100
    elip = (1.0 - np.hypot((e - HORIZONTE[0]) / 225, (n - HORIZONTE[1]) / 170)) * 170
    dh = np.maximum(istmo, elip) + w
    p0, p1 = pol(TH_REST, 1500), pol(TH_REST, 1880)
    dr = np.maximum(52 - _seg(e, n, p0, p1), 118 - np.hypot(e - REST[0], n - REST[1])) + w * 0.8
    return d0, dh, dr, r, th


def altura_base(e, n):
    """Altura (m) sin plataformas de edificios. Devuelve (h, d, datos) con d = distancia a la costa (+ tierra)."""
    d0, dh, dr, r, th = campos(e, n)
    d = np.maximum(d0, np.maximum(dh, dr))
    wa = acantilado(th) * suave(2150, 1700, r)

    # Tierra: playa, llano costero
    dp = np.maximum(d, 0.0)
    playa = 2.3 * np.clip(dp / 45.0, 0, 1) ** 0.8 + np.maximum(dp - 45.0, 0) * 0.012
    risco = 30.0 * suave(0.0, 13.0, dp) * suave(650.0, 120.0, dp)
    h = playa + risco * wa

    # Penínsulas: mesetas rocosas
    hh = np.minimum(15.0, np.maximum(dh, 0) * 0.55)
    hh = np.where(np.hypot(e - HORIZONTE[0], n - HORIZONTE[1]) < 420, hh, np.minimum(hh, 7.0))
    hr = np.minimum(9.0, np.maximum(dr, 0) * 0.5)
    h = np.maximum(h, np.maximum(hh, hr))

    # Volcán erosionado con cráter
    ve, vn = e - VOLCAN[0], n - VOLCAN[1]
    rho = np.hypot(ve, vn)
    ux, uy = ve / np.maximum(rho, 1.0), vn / np.maximum(rho, 1.0)
    giro = rho / 1400.0
    lomo = fbm(ux * 2.2 + 7.0 + giro, uy * 2.2 + 3.0 - giro, 4, 21) * 0.5 + fbm(e / 430.0, n / 430.0, 4, 23) * 0.5
    u = rho / (960.0 * (0.80 + 0.44 * lomo))
    cono = 520.0 * np.clip(1.0 - u, 0, 1) ** 1.6
    borde = 392.0 + 26.0 * (fbm(ux * 3 + 1.5, uy * 3 + 9.0, 3, 33) - 0.5)
    cuenco = 300.0 + (borde - 300.0) * np.clip(rho / 150.0, 0, 1) ** 2.2
    hv = np.where(rho < 150.0, cuenco, np.minimum(cono, borde))
    # Barrancas que bajan del cráter
    surco = crestas(e / 260.0 + 3 * fbm(e / 500, n / 500, 2, 43), n / 260.0, 4, 41)
    hv = hv * (1.0 - 0.24 * surco * suave(150, 330, rho) * suave(0.98, 0.55, u))
    h = h + hv

    # Colinas secundarias
    for (ang, rr, alto, sig, sem) in ((312, 930, 135, 250, 51), (112, 880, 78, 200, 52), (232, 760, 60, 220, 53)):
        ce, cn = pol(ang, rr)
        g = np.exp(-((e - ce) ** 2 + (n - cn) ** 2) / (2 * sig * sig))
        h = h + alto * g * (0.8 + 0.4 * fbm(e / 160, n / 160, 3, sem))

    # Relieve fino en tierra (crece con la altura)
    h = h + (fbm(e / 60.0, n / 60.0, 4, 61) - 0.5) * np.clip(h - 5.0, 0, 30) * 0.22

    # Mar: laguna somera y caída al azul
    m = np.maximum(-d, 0.0)
    fondo = -(m * 0.02) - np.maximum(m - 290.0, 0) * 0.14 - 0.5 * suave(0, 40, m)
    fondo = fondo + (fbm(e / 45.0, n / 45.0, 3, 71) - 0.5) * 1.2 * suave(30, 150, m)
    fondo_r = -(m * 0.16) - 2.5
    fondo = fondo * (1 - wa) + fondo_r * wa
    fondo = np.maximum(fondo, -42.0)
    h = np.where(d > 0, h, fondo)
    return h, d, {"wa": wa, "rho": rho, "dh": dh, "dr": dr, "th": th, "r": r}


def _base(E, N):
    """altura_base de toda la retícula, guardada en herramientas/.cache mientras no cambie este archivo (7 s → 0.3 s)."""
    import hashlib
    from pathlib import Path
    r = Path(__file__).resolve().parents[1] / ".cache"; f = r / f"terreno_{hashlib.sha1(Path(__file__).read_bytes()).hexdigest()[:12]}.npz"
    if f.exists():
        z = np.load(f); return z["H"], z["D"], {k[2:]: z[k] for k in z.files if k.startswith("X_")}
    H, D, X = altura_base(E, N); r.mkdir(exist_ok=True)
    for viejo in r.glob("terreno_*.npz"):
        viejo.unlink()
    np.savez(f, H=H, D=D, **{"X_" + k: v for k, v in X.items()}); return H, D, X


class Terreno:
    """Retícula de alturas con plataformas para edificios y consulta rápida."""

    def __init__(self, plataformas=()):
        k = int(2 * MEDIA / PASO) + 1
        self.k = k
        ax = np.linspace(-MEDIA, MEDIA, k)
        self.E, self.N = np.meshgrid(ax, ax)           # [fila = n, columna = e]
        self.H, self.D, self.X = _base(self.E, self.N)
        self.base = self.H.copy()                      # la forma general, antes de aplanar nada (de ahí parte relieve.py)
        self.jardin = np.zeros_like(self.H)
        self.claro = np.zeros_like(self.H)
        for p in plataformas:
            self.plataforma(**p)

    def plataforma(self, e, n, r_in, r_out, h=None, jardin=0.0, claro=None):
        """Aplana alrededor de (e, n): plano hasta r_in y transición hasta r_out. jardin = radio de césped."""
        rmax = max(r_out, jardin, claro or 0) + PASO
        i0 = max(0, int((n - rmax + MEDIA) / PASO))
        i1 = min(self.k, int((n + rmax + MEDIA) / PASO) + 2)
        j0 = max(0, int((e - rmax + MEDIA) / PASO))
        j1 = min(self.k, int((e + rmax + MEDIA) / PASO) + 2)
        if i0 >= i1 or j0 >= j1:
            return self.alt(e, n)
        dist = np.hypot(self.E[i0:i1, j0:j1] - e, self.N[i0:i1, j0:j1] - n)
        if h is None:
            h = float(self.alt(e, n))
        w = suave(r_out, r_in, dist)
        self.H[i0:i1, j0:j1] = self.H[i0:i1, j0:j1] * (1 - w) + h * w
        if jardin:
            self.jardin[i0:i1, j0:j1] = np.maximum(self.jardin[i0:i1, j0:j1], suave(jardin, jardin * 0.6, dist))
        c = claro if claro is not None else r_out
        self.claro[i0:i1, j0:j1] = np.maximum(self.claro[i0:i1, j0:j1], suave(c + 6, c - 2, dist))
        return h

    def draga(self, e, n, mira, medio, agua, r_in=9.0, r_out=25.0):
        """Baja el fondo del mar alrededor de un barco: la franja de `medio` metros a cada lado de (e, n), con talud suave. Nunca toca la playa."""
        a = np.radians(mira); u = np.array([np.sin(a), np.cos(a)]) * medio; rmax = medio + r_out + PASO
        i0, i1, j0, j1 = (int(np.clip((v + MEDIA) / PASO, 0, self.k)) for v in (n - rmax, n + rmax + PASO, e - rmax, e + rmax + PASO))
        H = self.H[i0:i1, j0:j1]; w = suave(r_out, r_in, _seg(self.E[i0:i1, j0:j1], self.N[i0:i1, j0:j1], (e - u[0], n - u[1]), (e + u[0], n + u[1]))) * (H < 0)
        self.H[i0:i1, j0:j1] = np.minimum(H, H * (1 - w) - agua * w)

    def despeja(self, e, n, r):
        """Un redondel sin selva de radio `r` (sin tocar la altura): varios juntos siguen la forma de un lugar alargado."""
        d = np.hypot(self.E - e, self.N - n); self.claro = np.maximum(self.claro, suave(r + 6, r - 2, d))

    def alt(self, e, n):
        """Altura bilineal en (e, n); acepta escalares o arreglos."""
        return self._bil(self.H, e, n)

    def _bil(self, A, e, n):
        fe = (np.asarray(e, dtype=np.float64) + MEDIA) / PASO
        fn = (np.asarray(n, dtype=np.float64) + MEDIA) / PASO
        j = np.clip(np.floor(fe).astype(int), 0, self.k - 2)
        i = np.clip(np.floor(fn).astype(int), 0, self.k - 2)
        te, tn = np.clip(fe - j, 0, 1), np.clip(fn - i, 0, 1)
        return (A[i, j] * (1 - te) * (1 - tn) + A[i, j + 1] * te * (1 - tn)
                + A[i + 1, j] * (1 - te) * tn + A[i + 1, j + 1] * te * tn)

    def pendiente(self):
        gy, gx = np.gradient(self.H, PASO)
        return np.hypot(gx, gy)

    def mascaras(self):
        """Pesos por vértice: arena, roca, jardín, selva (densidad de árboles) y humedad de orilla."""
        pend = self.pendiente()
        tierra = self.D > 0
        wa = self.X["wa"]
        rho = self.X["rho"]
        arena = suave(3.4, 2.2, self.H) * suave(85, 55, self.D) * (1 - wa) * tierra
        arena = np.where(tierra, arena, 1.0)
        roca = np.maximum(suave(0.55, 0.95, pend), suave(285, 215, rho))
        roca = np.maximum(roca, wa * suave(45, 10, self.D) * tierra)
        pen = np.maximum(suave(0, 30, self.X["dh"]) * suave(40, 12, self.X["dh"]), suave(0, 20, self.X["dr"]) * suave(26, 8, self.X["dr"]))
        roca = np.maximum(roca, pen * suave(1.5, 4.0, self.H))
        roca = roca * (1 - 0.9 * np.maximum(self.claro, self.jardin))      # los taludes de las plataformas son jardín, no roca
        roca = roca * tierra * (1 - arena)
        jardin = np.maximum(self.jardin, self.claro * 0.8) * tierra * (1 - arena) * (1 - roca)
        selva = tierra * (1 - arena) * (1 - suave(0.7, 1.1, pend)) * suave(235, 310, rho) * (1 - self.claro)
        selva = selva * suave(60, 110, self.D + 60 * wa)
        m = {"arena": arena, "roca": roca, "jardin": jardin, "selva": selva, "pend": pend}
        if hasattr(self, "relieve"):                   # lo que agrega relieve.py: lava, dunas y cauces
            import relieve
            m = relieve.viste(self, m)
        return m
