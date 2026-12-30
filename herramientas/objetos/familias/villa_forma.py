# RLR · Isla La Encantada — Ricardo López Reyero
# Familia VILLA, el taller: con esto se tornean, tapizan, encuadernan y cosen las piezas de villa*.py. Aquí no hay objetos, sólo oficio.
# Todo lo de aquí sale más liso en la versión fina (`o.fino`) sin cambiar de silueta: los puntos de control son los mismos y sólo cambia
# cuántos tramos hay entre uno y otro. Así una pieza se escribe una vez, con sus medidas, y sirve de lejos y de cerca.
import math

import numpy as np

from lib import PI, color, curva, mezcla, rect_redondo

_RLR = "Ricardo López Reyero"


def cuantos(o, n, por=2.5):
    """n tramos de lejos, `por` veces más de cerca."""
    return int(round(n * por)) if o.fino else n


def azar(k, n=0):
    """Número fijo entre 0 y 1 para la cosa k (sin sorteo: siempre sale igual)."""
    return math.modf(abs(math.sin((k + 1) * 12.9898 + n * 78.233) * 43758.5453))[0]


def sobria(o):
    """La versión de lejos no gasta caras en lo delgado: un tornillo con cuatro lados, un alambre con tres. La fina, al revés: donde un tubo
    da la vuelta poco a poco (un asa, un aro) se le agregan anillos hasta que la vuelta se ve de verdad redonda."""
    if o.fino:
        tubo = o.tubo
        def doblado(c, r, mat, seg=6, color_=None, tapas=True, cerrado=False, liso_ya=False, **k):
            if not liso_ya and 3 <= len(c) <= 40: c, r = terso(c, r, cerrado); g = float(np.max(r)); k0 = aligera(np.vstack([c, c[:1]]) if cerrado else c, max(0.00012, g * 0.035)); k0 = k0[:-1] if cerrado else k0; c = c[k0]; r = r if np.isscalar(r) else r[k0]
            tubo(c, r, mat, seg, color_, tapas, cerrado, **k)
        o.tubo = doblado; return
    cil, tub, esf = o.cilindro, o.tubo, o.esfera
    o.cilindro = lambda r, h, mat, seg=12, *a, **k: cil(r, h, mat, min(seg, 4 if r < 0.007 else 5 if r < 0.013 else 6 if r < 0.022 else 8 if r < 0.036 else 10 if r < 0.06 else seg), *a, **{q: v for q, v in k.items() if q != "bisel" or r > 0.06})
    o.tubo = lambda c, r, mat, seg=6, *a, **k: tub(c, r, mat, min(seg, 3 if np.max(r) < 0.0055 else 4 if np.max(r) < 0.0105 else 5 if np.max(r) < 0.018 else 6), *a, **k)
    o.esfera = lambda r, mat, seg=10, anillos=6, *a, **k: esf(r, mat, *((min(seg, 5), min(anillos, 3)) if r < 0.012 else (seg, anillos)), *a, **k)


VIVOS = dict(textil=0.045, lino_cama=0.035, rizo=0.045, terciopelo=0.06, cuero=0.075, madera_obj=0.075, piedra_obj=0.07, loza=0.028, mimbre=0.09, papel=0.02, comida=0.05, seda=0.03, cera=0.02)


def acaba(o):
    """La mano final, ya con la pieza armada: la veta corre a lo largo de cada tabla o de cada pieza torneada, como en un trozo macizo, y el color
    de lo natural (madera, cuero, barro, lino) varía apenas de un lado a otro: nada en una casa es de un solo color exacto."""
    for mat, p in o.partes.items():
        if mat not in VIVOS: continue
        for k, q in enumerate(p["P"]):
            if not len(q): continue
            m = q.mean(0); h = azar(int(round(m[0] * 40) * 7 + round(m[1] * 40) * 131 + round(m[2] * 40) * 1009))
            if mat == "madera_obj" and len(q) > 3:
                w, e = np.linalg.eigh(np.cov((q - m).T) + np.eye(3) * 1e-12)            # el eje largo es la veta; las capas del tronco, al sesgo
                if w[2] > 1.35 * w[1]:
                    a = e[:, 2] * (1 if e[np.argmax(abs(e[:, 2])), 2] > 0 else -1); b = e[:, 1] * 0.80 + e[:, 0] * 0.60
                    p["UV"][k] = np.column_stack([(q - m) @ a + h * 3.7, (q - m) @ b + h * 1.9])
            x, y, z = (q * (17.0, 19.0, 23.0)).T; f = VIVOS[mat]
            n = 0.5 * np.sin(x + 1.7 * np.sin(z * 0.7 + h * 9)) * np.cos(y * 0.9 + h * 5) + 0.35 * np.sin(x * 2.3 + y * 1.9 + z * 2.1 + h * 20)
            if mat in ("madera_obj", "mimbre"): n = 0.55 * n + 0.9 * (h - 0.5)
            p["C"][k] = np.clip(np.asarray(p["C"][k], dtype=float) * (1 + f * n)[:, None], 0, 1)


# ── Torno ───────────────────────────────────────────────────────────────────────────────────────────────────
def liso(pf, n, quiebre=42.0, colores=None):
    """Curva que pasa por todos los puntos de `pf` = [(radio, z)…]. Donde el perfil gira más de `quiebre` grados se respeta la arista
    (el labio de un jarrón, el canto de una base); en lo demás queda redondo. Los tramos rectos no gastan puntos."""
    p = np.asarray(pf, dtype=float); m = len(p)
    if n <= 1 or m < 3:
        return p, colores
    d = np.diff(p, axis=0); L = np.linalg.norm(d, axis=1); u = d / np.maximum(L, 1e-12)[:, None]
    sale, llega, cosq = u.copy(), u.copy(), math.cos(math.radians(quiebre))           # tangente con la que empieza y termina cada tramo
    libre = [False] * m
    for k in range(1, m - 1):
        if min(L[k - 1], L[k]) > 1e-9 and u[k - 1] @ u[k] > cosq:
            t = u[k - 1] * L[k - 1] + u[k] * L[k]; t /= max(np.linalg.norm(t), 1e-12)
            llega[k - 1] = sale[k] = t; libre[k] = True
    for k, i, j in ((0, 0, 1), (m - 1, m - 2, m - 2)):                                # las puntas: siguen la curva, y en el eje llegan acostadas
        if p[k, 0] < 1e-9 and abs(u[i, 0]) > cosq:
            t = np.array([math.copysign(1, u[i, 0]), 0.0])
        elif libre[j]:
            v = llega[0] if k == 0 else sale[m - 2]
            t = 2 * u[i] * (u[i] @ v) - v
        else:
            continue
        if k == 0: sale[0] = t
        else: llega[m - 2] = t
    sal, cs, C = [p[0]], [None if colores is None else color(colores[0])], None if colores is None else [color(c) for c in colores]
    for k in range(m - 1):
        recto = sale[k] @ u[k] > 0.9994 and llega[k] @ u[k] > 0.9994
        for q in ([1.0] if recto else [i / n for i in range(1, n + 1)]):
            q2, q3 = q * q, q * q * q
            x = (2 * q3 - 3 * q2 + 1) * p[k] + (q3 - 2 * q2 + q) * L[k] * sale[k] + (3 * q2 - 2 * q3) * p[k + 1] + (q3 - q2) * L[k] * llega[k]
            sal.append((max(0.0, x[0]), x[1]))
            if C is not None: cs.append(C[k] * (1 - q) + C[k + 1] * q)
    return np.array(sal), (cs if C is not None else None)


def terso(pts, r, cerrado=False, quiebre=52.0, paso=11.0):
    """El mismo camino en 3D con sus vueltas suaves redondeadas: pasa por todos los puntos, respeta las esquinas de más de `quiebre` grados
    y mete un anillo cada `paso` grados. Los tramos rectos no gastan nada."""
    p = np.asarray(pts, dtype=float); m = len(p); R = np.broadcast_to(np.asarray(r, dtype=float), (m,)); N = m if cerrado else m - 1
    d = np.roll(p, -1, axis=0) - p; L = np.maximum(np.linalg.norm(d, axis=1), 1e-12); u = d / L[:, None]; sale, llega = u.copy(), u.copy(); cq = math.cos(math.radians(quiebre))
    for k in range(0 if cerrado else 1, m if cerrado else m - 1):
        a = (k - 1) % m
        if u[a] @ u[k] > cq:
            t = u[a] / L[a] + u[k] / L[k]; llega[a] = sale[k] = t / np.linalg.norm(t)
    P, Q = [p[0]], [R[0]]
    for k in range(N):
        b = (k + 1) % m; g = sum(math.degrees(math.acos(min(1.0, max(-1.0, float(w @ u[k]))))) for w in (sale[k], llega[k])); n = max(1, min(8, math.ceil(g / paso - 0.2)))
        for i in range(1, n + 1):
            q = i / n; q2, q3 = q * q, q * q * q
            P.append((2 * q3 - 3 * q2 + 1) * p[k] + (q3 - 2 * q2 + q) * L[k] * sale[k] + (3 * q2 - 2 * q3) * p[b] + (q3 - q2) * L[k] * llega[k]); Q.append(R[k] * (1 - q) + R[b] * q)
    if cerrado: P, Q = P[:-1], Q[:-1]
    return np.array(P), (r if np.isscalar(r) else np.array(Q))


def rizo(o, pts, R, r, mat, c, vueltas, lados=8):
    """Cordón enroscado como resorte alrededor de una curva (el del teléfono)."""
    p = np.array(curva(pts, 14)); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); n = int(vueltas * lados); q = np.linspace(0, s[-1], n + 1); C = np.stack([np.interp(q, s, p[:, k]) for k in range(3)], 1)
    t = np.gradient(C, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; a = np.cross(t, (0.31, 0.17, 0.93)); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(t, a); g = 2 * PI * np.arange(n + 1) / lados; e = np.minimum(1, np.minimum(q, s[-1] - q) / (3 * R))
    o.tubo(C + (a * np.cos(g)[:, None] + b * np.sin(g)[:, None]) * (R * e)[:, None], r, mat, 3, c, liso_ya=True)


def costilla(o, cont, zs, uv, mat, c=None, suave=180.0):
    """Etiqueta o banda que sigue un contorno: `cont` = [(x, y), …] de izquierda a derecha visto de frente; `zs` = alturas de abajo hacia arriba."""
    p = np.asarray(cont, dtype=float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); s /= s[-1]; m, z0, z1 = len(p), zs[0], zs[-1]
    U = None if uv is None else np.array([(uv[0] + (uv[2] - uv[0]) * a, uv[3] + (uv[1] - uv[3]) * (z - z0) / (z1 - z0)) for z in zs for a in s])
    T = np.array([t for j in range(len(zs) - 1) for i in range(m - 1) for q in [j * m + i] for t in ((q, q + 1, q + m + 1), (q, q + m + 1, q + m))])
    o.malla(np.array([(x, y, z) for z in zs for x, y in p]), T, mat, c, suave, U)


def rotulo(o, w, h, R, uv, mat, z=0.0):
    """Etiqueta pegada a un frasco redondo de radio R, viendo a +Y; `z` = dónde empieza."""
    a = w / 2 / R; n = 9 if o.fino else 3
    costilla(o, [(R * math.sin(a - 2 * a * i / (n - 1)), R * math.cos(a - 2 * a * i / (n - 1))) for i in range(n)], (z, z + h), uv, mat)


def aligera(pf, tol):
    """Cuáles puntos hacen falta para que la línea no se aparte más de `tol` (Douglas-Peucker). Sirve para perfiles y para caminos."""
    p = np.asarray(pf, dtype=float); queda, pila = {0, len(p) - 1}, [(0, len(p) - 1)]
    while pila:
        a, b = pila.pop()
        if b - a < 2: continue
        d = p[b] - p[a]; L = np.linalg.norm(d); q = p[a + 1:b] - p[a]
        e = np.linalg.norm(q - np.outer(q @ d / L ** 2, d), axis=1) if L > 1e-9 else np.linalg.norm(q, axis=1)
        k = int(e.argmax())
        if e[k] > tol: queda.add(a + 1 + k); pila += [(a, a + 1 + k), (a + 1 + k, b)]
    return sorted(queda)


def torno(o, perfil, mat, seg=16, c=None, n=1, quiebre=42.0, suave=50.0, **k):
    """Revolución con perfil liso. De lejos se queda con los puntos que dibujan la silueta (se aparta a lo más 5.8 % del radio); `n` = tramos
    entre punto y punto, que de cerca son el triple."""
    por_punto = isinstance(c, (list, tuple)) and len(c) == len(perfil) and not (len(c) == 3 and np.isscalar(c[0]) and not isinstance(c[0], str))
    R = max(r for r, _ in perfil)                                                       # lo chico no necesita tantos lados como lo grande
    seg = min(seg, (12 if o.fino else 6) if R < 0.02 else (14 if o.fino else 8) if R < 0.035 else 10 if R < 0.06 and not o.fino else 14 if R < 0.12 and not o.fino else seg if o.fino else 18)
    if o.fino and R > 0.0055: seg = max(seg, 12)
    if not o.fino:
        k0 = aligera(perfil, 0.058 * max(r for r, _ in perfil))
        if por_punto: c = [c[i] for i in k0]
        perfil = [perfil[i] for i in k0]
    pf, cs = liso(perfil, n * 4 if o.fino else n, max(quiebre, 58.0) if o.fino else quiebre, c if por_punto else None)
    if o.fino:                                                                          # de cerca, sólo los renglones que doblan la curva
        k0 = aligera(pf, max(0.00012, 0.003 * max(r for r, _ in pf))) if not por_punto else range(len(pf)); pf = [pf[i] for i in k0]
    o.revolucion(pf, mat, seg, cs if por_punto else c, suave=suave, **k)


def facetas(o, perfil, lados, mat, c=None, giro=0.0, sy=1.0):
    """Pieza tallada de `lados` caras planas (cristal, gema, taco de madera): de cerca sigue teniendo las mismas caras."""
    P, T = [], []
    for r, z in perfil:
        P += [(r * math.cos(giro + 2 * PI * i / lados), sy * r * math.sin(giro + 2 * PI * i / lados), z) for i in range(lados)]
    for k in range(len(perfil) - 1):
        for i in range(lados):
            j = (i + 1) % lados; a, b, d, e = k * lados + i, k * lados + j, (k + 1) * lados + j, (k + 1) * lados + i
            T += [(a, b, d), (a, d, e)]
    o.malla(np.array(P), np.array(T), mat, c, 0)


# ── Bloques de cantos suaves ────────────────────────────────────────────────────────────────────────────────
def apila(o, capas, mat, c=None, n=3, suave=50.0, fondo=False, tapa=True, uv=None):
    """Cuerpo de planta rectangular redondeada que cambia de tamaño al subir. `capas` = [(ancho, largo, radio, z[, cx, cy]), …]
    de abajo hacia arriba; `c` puede ser un color por capa; `uv` = rectángulo del atlas para la tapa."""
    n = n * 2 + 1 if o.fino else min(n, 1 if max(k[2] for k in capas) < 0.020 else 2)
    P, C, m = [], [], 4 * (n + 1)
    por_capa = isinstance(c, (list, tuple)) and len(c) == len(capas) and not np.isscalar(c[0]) or isinstance(c, list)
    if not o.fino and len(capas) > 2:                                                   # de lejos, las capas que cambian menos de 3 mm no se ven
        k0 = aligera([(k[0], k[1], k[3]) + tuple(k[4:6] if len(k) > 5 else (0, 0)) for k in capas], 0.0033); capas = [capas[i] for i in k0]; c = [c[i] for i in k0] if por_capa else c
    for i, k in enumerate(capas):
        w, l, r, z, cx, cy = (*k, 0.0, 0.0)[:6]
        P += [(x + cx, y + cy, z) for x, y in rect_redondo(w, l, max(1e-5, min(r, w / 2 - 1e-5, l / 2 - 1e-5)), n)]
        if por_capa: C += [color(c[i])] * m
    T = [t for k in range(len(capas) - 1) for i in range(m) for j in [(i + 1) % m] for t in ((k * m + i, k * m + j, (k + 1) * m + j), (k * m + i, (k + 1) * m + j, (k + 1) * m + i))]
    o.malla(np.array(P), np.array(T), mat, np.array(C) if por_capa else c, suave)
    for es, k, alrev in ((tapa, len(capas) - 1, False), (fondo, 0, True)):
        if not es: continue
        A = np.array(P[k * m:(k + 1) * m]); q = np.vstack([A, A.mean(axis=0)]); U = None
        t = np.array([(m, j, i) if alrev else (m, i, j) for i in range(m) for j in [(i + 1) % m]])
        if uv is not None and not alrev:
            lo, hi = A.min(axis=0), A.max(axis=0); f = (q[:, :2] - lo[:2]) / (hi - lo)[:2]
            U = np.column_stack([uv[0] + (uv[2] - uv[0]) * f[:, 0], uv[3] + (uv[1] - uv[3]) * f[:, 1]])
        o.malla(q, t, mat, c[k] if por_capa else c, 0, U)


def bloque(o, w, l, h, r, mat, c=None, canto=0.002, n=3, abajo=True, fondo=False):
    """Tabla, caja o aparato: planta de esquinas de radio r y cantos boleados de `canto` arriba y abajo."""
    if not o.fino:                                                                      # de lejos: sin bisel abajo, y los cantos de menos de 2 mm, vivos
        if r < 0.0065: o.caja(w, l, h, mat, c); return
        n = 1
        if canto < 0.0021 or h < 0.004: apila(o, [(w, l, r, 0), (w, l, r, h)], mat, c, n, 50, fondo); return
    canto = min(canto, h * 0.49); m = 4 if o.fino else 1; abajo = abajo and o.fino
    giro = [i * PI / 2 / m for i in range(m + 1)]
    base = [(canto * (1 - math.sin(a)), canto * (1 - math.cos(a))) for a in giro] if abajo else [(0.0, 0.0)]                # (cuánto se mete, a qué altura)
    arriba = [(canto * (1 - math.cos(a)), h - canto + canto * math.sin(a)) for a in giro]
    apila(o, [(w - 2 * e, l - 2 * e, r - e, z) for e, z in base + arriba], mat, c, n, 50, fondo)


# ── Hilos, aros y costuras ──────────────────────────────────────────────────────────────────────────────────
def hilo(o, pts, r, mat, seg=5, c=None, n=2, cerrado=False, **k):
    """Tubo por una curva lisa. `r` puede traer un radio por punto de control."""
    n = n * 5 if o.fino else n
    p = curva(pts, n, cerrado)
    if not np.isscalar(r):
        r = np.interp(np.linspace(0, len(pts) - 1, len(p)), range(len(pts)), r)
    if not cerrado:                                                                     # los tramos derechos no gastan anillos
        R = np.broadcast_to(np.asarray(r, dtype=float), (len(p),)); g = float(R.max()); k0 = aligera(np.column_stack([np.asarray(p, dtype=float), R]), max(0.00016, g * 0.03) if o.fino else g * 0.65)
        p = [p[i] for i in k0]; r = r if np.isscalar(r) else [float(R[i]) for i in k0]
    elif o.fino and len(p) > 8:
        p = np.asarray(p, dtype=float); R = np.broadcast_to(np.asarray(r, dtype=float), (len(p),)); k0 = aligera(np.vstack([p, p[:1]]), max(0.00016, float(R.max()) * 0.03))[:-1]; p = p[k0]; r = r if np.isscalar(r) else R[k0]
    if not o.fino: seg = 3 if float(np.max(r)) < 0.0055 else min(seg, 4) if float(np.max(r)) < 0.0105 else min(seg, 5)                                 # un alambre, de lejos, con tres caras basta
    o.tubo(p, r, mat, seg, c, cerrado=cerrado, **(dict(k, liso_ya=True) if o.fino else k))


def aro(o, R, r, mat, n=16, seg=4, c=None, sy=1.0, de_pie=False, **k):
    """Anillo de radio R y grueso r, centrado en el origen; acostado, o parado viendo a Y."""
    n = cuantos(o, n); seg = seg if o.fino else 3
    p = [(R * math.cos(a), sy * R * math.sin(a)) for a in [2 * PI * i / n for i in range(n)]]
    o.tubo([(x, 0, y) if de_pie else (x, y, 0) for x, y in p], r, mat, seg, c, cerrado=True, **(dict(k, liso_ya=True) if o.fino else k))


def puntadas(o, camino, mat, c, largo=0.0035, paso=0.006, ancho=0.0008, alza=0.0003, arriba=(0, 0, 1)):
    """Costura a la vista (sólo de cerca): una puntada tras otra a lo largo del camino, asentadas sobre la cara que ve hacia `arriba`."""
    if not o.fino: return
    p = np.asarray(camino, dtype=float); L = np.linalg.norm(np.diff(p, axis=0), axis=1); s = np.concatenate([[0], np.cumsum(L)])
    en = lambda q: np.array([np.interp(q, s, p[:, k]) for k in range(3)])
    P, T, up = [], [], np.asarray(arriba, dtype=float) / np.linalg.norm(arriba)
    for k in range(int(s[-1] / paso)):
        a, b = en((k + 0.2) * paso), en((k + 0.2) * paso + largo); t = b - a; t /= max(np.linalg.norm(t), 1e-9)
        e = np.cross(t, up) * ancho / 2; i = len(P); m = (a + b) / 2 + up * (alza + ancho * 0.5)
        P += [a - e + up * alza, a + e + up * alza, b + e + up * alza, b - e + up * alza, m + e * 0.4, m - e * 0.4]
        T += [(i, i + 1, i + 4), (i, i + 4, i + 5), (i + 1, i + 2, i + 4), (i + 2, i + 3, i + 5), (i + 2, i + 5, i + 4), (i + 3, i, i + 5)]
    if P: o.malla(np.array(P), np.array(T), mat, c, 60)


# ── Telas ───────────────────────────────────────────────────────────────────────────────────────────────────
def franjas(n, cortes=(), a=0.0, b=1.0):
    """n tramos entre a y b, con un renglón doble en cada corte: ahí el color cambia de golpe, como en un tejido."""
    v = [x for x in np.linspace(a, b, n + 1) if all(abs(x - k) > (b - a) * 0.35 / n for k in cortes) or x in (a, b)]
    return sorted(v + [k for k in cortes for _ in (0, 1)])


def tela(o, f, us, vs, mat, c=None, voltea=False, suave=180.0):
    """Superficie f(u, v) → (x, y, z) sobre los renglones us y vs (ver `franjas`). `c` = color, o función (u, v) → color."""
    def corre(s):                                                                      # de los renglones dobles, uno se asoma a cada lado del corte
        s = list(s); return [x - 1e-6 if i + 1 < len(s) and s[i + 1] == x else x + 1e-6 if i and s[i - 1] == x else x for i, x in enumerate(s)]
    nu, nv, cu, cv = len(us), len(vs), corre(us), corre(vs)
    P = np.array([f(u, v) for v in vs for u in us], dtype=float)
    C = np.array([color(c(u, v)) for v in cv for u in cu]) if callable(c) else c
    T = np.array([t for j in range(nv - 1) for i in range(nu - 1) if us[i] != us[i + 1] and vs[j] != vs[j + 1] for q in [j * nu + i] for t in ((q, q + 1, q + nu + 1), (q, q + nu + 1, q + nu))])
    o.malla(P, T[:, [0, 2, 1]] if voltea else T, mat, C, suave)


def cojin(o, w, h, g, c, vivo=None, mat="textil", golpe=0.022, k=0, n=9, suelto=1.0):
    """Cojín de pluma parado, viendo a +Y: gordo abajo del centro, orillas en filo que se meten entre las esquinas, arrugas que nacen de cada
    pico y el golpe de mano arriba. Devuelve su superficie sup(a, b, lado, sobre) para bordarle encima (a, b de −1 a 1)."""
    def sup(a, b, lado=1, sobre=0.0):
        x = a * w / 2 * (1 - 0.045 * (1 - b * b) * abs(a)); z = b * h / 2 * (1 - 0.045 * (1 - a * a) * abs(b))
        bb = b + 0.13 * (1 - b * b); q = max(0.0, (1 - a * a) * (1 - bb * bb)); e = q ** 0.46
        gol = golpe * math.exp(-(a / 0.38) ** 2) * max(0.0, (b + 0.35) / 1.35) ** 3
        y = g / 2 * e - gol * 0.55 * q ** 0.25; firme = min(1.0, max(0.0, y) / 0.045) ** 1.6      # junto a la costura no hay de dónde arrugar
        for i, (ca, cb) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):             # la tela jala desde los picos
            da, db = (a - ca) * w, (b - cb) * h; d = math.hypot(da, db) / min(w, h)
            y += suelto * 0.0095 * firme * math.sin(math.atan2(abs(db), abs(da)) * 10 + k * 1.9 + i * 2.3) * math.exp(-((d - 0.42) / 0.24) ** 2) * min(1.0, q * 6)
        y += suelto * 0.0035 * firme * math.sin(a * 5.3 + b * 3.1 + k) * min(1.0, q * 3)
        return (x, lado * (max(y, 0.0) + sobre), h / 2 + z - gol)
    q = lambda t: math.sin((2 * t - 1) * PI / 2)
    m = cuantos(o, n, 2.7); s = [q(i / m) for i in range(m + 1)]; m2 = max(5, m // 2 if o.fino else m - 3); s2 = [q(i / m2) for i in range(m2 + 1)]
    tono = (lambda a, b: mezcla(c, "#000000", 0.05 * (abs(a) ** 6 + abs(b) ** 6) / 2 + 0.03 * max(0.0, -b))) if mat != "cuero" else (lambda a, b: mezcla(c, "#2a1408", 0.16 * max(abs(a), abs(b)) ** 7))
    tela(o, lambda a, b: sup(a, b), s, s, mat, tono, voltea=True)
    tela(o, lambda a, b: sup(a, b, -1), s2, s2, mat, tono)
    borde = [(-1 + 2 * i / 5, -1) for i in range(5)] + [(1, -1 + 2 * i / 5) for i in range(5)] + [(1 - 2 * i / 5, 1) for i in range(5)] + [(-1, 1 - 2 * i / 5) for i in range(5)]
    if o.fino: borde = [(a + (a2 - a) * j / 4, b + (b2 - b) * j / 4) for (a, b), (a2, b2) in zip(borde, borde[1:] + borde[:1]) for j in range(4)]
    o.tubo([sup(a, b) for a, b in borde], 0.0042 if vivo else 0.0022, mat, 5 if o.fino else 3, vivo or mezcla(c, "#000000", 0.12), cerrado=True)
    return sup


def manta(o, ancho, cae_f, cae_a, c, franja, lomo=0.2, mat="textil", k=0):
    """Manta echada sin cuidado sobre un brazo de sofá de `lomo` de ancho (origen = arriba del brazo, al centro; cruza en X): se frunce arriba,
    abre pliegues al caer, un pico cuelga más que el otro y remata en flecos torcidos."""
    R, L = 0.028, cae_f + lomo + cae_a
    def camino(s):                                                                     # (x, z, cuánto va cayendo) a lo largo de la manta, con los cantos del brazo boleados
        a, arc = lomo / 2 - R + 0.006, R * PI / 2
        if s < 0: x, z, t = camino(-s); return -x, z, t
        if s < a: return s, 0.006, 0.0
        if s < a + arc: q = (s - a) / R; return a + R * math.sin(q), 0.006 - R * (1 - math.cos(q)), 0.0
        return a + R, 0.006 - R - (s - a - arc), min(1.0, (s - a - arc) / 0.3)
    def f(u, v):
        s = v * L - cae_a - lomo / 2; e = 2 * u - 1
        s += (0.045 * e + 0.012 * math.sin(e * 4 + k)) * max(0.0, s) / (cae_f + lomo / 2)
        x, z, t = camino(s); lado = 1 if s > 0 else -1; frunce = 0.86 + 0.14 * t
        on = math.sin(e * 7.2 + 0.5 * v + k) + 0.45 * math.sin(e * 13.0 + 1.7 + k * 2)
        fuera = 0.004 + t * (0.011 + 0.011 * on)
        return (x + lado * fuera if t else x, e * ancho / 2 * frunce + 0.012 * math.sin(v * 5 + k), z + (0 if t else 0.0045 * (1 + on * 0.7)))
    v1 = 1 - 0.115 / L; v2 = 1 - 0.055 / L; v3 = 1 - 0.135 / L; v4 = 1 - 0.128 / L
    vs = franjas(cuantos(o, 10, 3), (v3, v4, v1, v2)); us = list(np.linspace(0, 1, cuantos(o, 9, 3) + 1))
    tela(o, f, us, vs, mat, lambda u, v: franja if v1 < v < v2 or v3 < v < v4 else mezcla(c, "#000000", 0.035 * (0.5 + 0.5 * math.sin((2 * u - 1) * 7.2 + 0.5 * v + k + PI))))
    if o.fino:
        for u in (0.0, 1.0): o.tubo([f(u, v) for v in np.linspace(0, 1, 60)], 0.0022, mat, 4, mezcla(c, "#000000", 0.06))
    m = 34 if o.fino else 14
    for v, s0 in ((1.0, 1), (0.0, -1)):
        for i in range(m):
            x, y, z = f((i + 0.5) / m, v); j = 0.006 * (azar(i, 3 + s0) - 0.5); l = 0.055 + 0.012 * azar(i, 5)
            pts = [(x, y, z), (x + s0 * 0.001, y + j * 0.4, z - l * 0.45), (x + s0 * 0.002, y + j, z - l)]
            o.tubo(pts if o.fino else [pts[0], pts[2]], [0.0011, 0.0016, 0.0012] if o.fino else 0.0032, mat, 3, c, tapas=False)
            if o.fino:
                with o.en(x, y, z - 0.007): facetas(o, [(0.0012, -0.002), (0.0028, 0.001), (0.0028, 0.003), (0.001, 0.006)], 6, mat, c)


def rollo(o, r, largo, mat, c, vueltas=2.2, seg=8, k=0):
    """Toalla o manta enrollada, acostada en X y apoyada en z = 0: la espiral se ve en los extremos y el canto suelto queda encimado."""
    seg = cuantos(o, seg, 2.6); n = int(vueltas * seg); g = r / (vueltas + 0.55); G = []
    for i in range(n + 1):
        a = 2 * PI * vueltas * (i / n - 1) - 0.9; q = g * 0.42 + (r - g * 0.92) * i / n
        G.append((q * math.cos(a), q * math.sin(a)))
    P = np.array(G); tg = np.gradient(P, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]; nor = np.stack([tg[:, 1], -tg[:, 0]], 1)
    xs = [-1, -0.94, 0.94, 1] if not o.fino else [-1, -0.985, -0.95, 0, 0.95, 0.985, 1]; m = len(xs)
    def punto(j, i, lado):
        e = abs(xs[j]); p = P[i] + nor[i] * lado * g * 0.47 * (0.62 if e >= 1 else 0.9 if e > 0.97 else 1.0)
        return (xs[j] * largo / 2 * (1 + 0.012 * math.sin(i * 0.9 + k)), p[0], max(p[1], -r * 0.93) + r * 0.93)
    V = np.array([punto(j, i, s) for s in (1, -1) for i in range(n + 1) for j in range(m)]); w = m * (n + 1); T = []
    for i in range(n):
        for j in range(m - 1):
            a = i * m + j; cuadro = ((a, a + 1, a + m + 1), (a, a + m + 1, a + m))
            if o.fino or i >= n - seg - 1: T += cuadro                                  # de lejos basta la vuelta de afuera
            if o.fino or i >= n - 1: T += [(w + p, w + t, w + q) for p, q, t in cuadro]
        for j, q in ((0, 1), (m - 1, -1)):                                              # los dos extremos: la espiral
            a, b = i * m + j, (i + 1) * m + j; T += [(a, b, w + b)[::q], (a, w + b, w + a)[::q]]
    a = n * m; T += [t for j in range(m - 1) for t in ((a + j, a + j + 1, w + a + j + 1), (a + j, w + a + j + 1, w + a + j))]
    o.malla(V, np.array(T), mat, np.vstack([np.tile(color(c), (w, 1)), np.tile(mezcla(c, "#000000", 0.08), (w, 1))]), 65)


# ── Encuadernación ──────────────────────────────────────────────────────────────────────────────────────────
def libro(o, w, l, g, c, hojas="#ece2cb", tapa=None, mat="papel", liston=None, k=0):
    """Libro cerrado acostado, el lomo en −X: pastas que vuelan 3 mm, lomo redondo, canal junto al lomo y el corte de hojas metido.
    `tapa` = (material, uv) de la portada."""
    p, vuelo = 0.0026, 0.0035; m = 5 if o.fino else 2; hz = g / 2
    corte = lambda t: w / 2 - vuelo - 0.0035 * math.sin(PI * t)                          # el frente de las hojas, apenas cóncavo
    n = 7 if o.fino else 1; x0, y1 = -w / 2 + 0.005, l / 2 - vuelo
    for i in range(n):                                                                 # las hojas: de cerca, cuadernillos de tonos apenas distintos
        z0, z1 = p + (g - 2 * p) * i / n, p + (g - 2 * p) * (i + 1) / n; a, b = corte(i / n), corte((i + 1) / n)
        o.malla(np.array([(a, -y1, z0), (a, y1, z0), (x0, y1, z0), (x0, -y1, z0), (b, -y1, z1), (b, y1, z1), (x0, y1, z1), (x0, -y1, z1)]),
                np.array([(0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (3, 0, 4), (3, 4, 7)]), "papel", mezcla(hojas, "#8a7450", 0.05 + 0.13 * azar(i, k)), 0)
    for z in (0, g - p):
        with o.en(0.0035, 0, z):
            if o.fino: bloque(o, w - 0.007, l, p, 0.0012, mat, c, 0.0008, 1, fondo=True)
            else: o.caja(w - 0.007, l, p, mat, c)
    s = [(-w / 2 + 0.007, g - 0.0004), (-w / 2 + 0.0045, g - 0.0011)] + [(-w / 2 + 0.004 - 0.004 * math.sin(PI * i / (m + 1)) ** 0.7, hz + (hz - 0.0008) * math.cos(PI * i / (m + 1))) for i in range(m + 2)] + [(-w / 2 + 0.0045, 0.0011), (-w / 2 + 0.007, 0.0004)]
    q = len(s); P = [(x, y, z) for y in (-l / 2, l / 2) for x, z in s]
    o.malla(np.array(P), np.array([t for i in range(q - 1) for t in ((i, i + 1, q + i + 1), (i, q + i + 1, q + i))]), mat, c, 60)
    if o.fino:
        for y in (-1, 1): hilo(o, [(-w / 2 + 0.004, y * (y1 + 0.0005), p + 0.001), (-w / 2 + 0.0025, y * (y1 + 0.0005), hz), (-w / 2 + 0.004, y * (y1 + 0.0005), g - p - 0.001)], 0.0011, mat, 4, "#efe4cc" if y < 0 else c)
    if liston:
        with o.en(0, -l / 2 + 0.004, hz):
            o.malla(np.array([(-0.0015, 0, 0), (0.0025, 0, 0), (0.004, -0.02, -hz * 0.6), (0, -0.02, -hz * 0.6), (0.006, -0.032, -hz + 0.0006), (0.002, -0.034, -hz + 0.0006)]), np.array([(0, 2, 1), (0, 3, 2), (3, 4, 2), (3, 5, 4)]), mat, liston, 180)
    if tapa:
        with o.en(0.0035, 0, g + 0.0003): o.lamina(w - 0.0085, l - 0.0015, tapa[0], uv=tapa[1])


def abierto(o, w, l, g, tapa, pasta="#5a3a26", mat="papel"):
    """Libro abierto y con peso: dos bloques de hojas que suben junto al lomo y caen hacia el corte, y una hoja que no acaba de asentarse."""
    bloque(o, w, l, 0.003, 0.004, mat, pasta, 0.001, 2)
    m = cuantos(o, 7, 2.4); W, h = w * 0.485, l * 0.475
    alto = lambda e: 0.003 + g * (1 if e < 0 else 0.82) * min(1.0, (abs(e) / 0.10) ** 0.55) * (1 - 0.30 * abs(e) ** 2.2)
    u0, v0, u1, v1 = tapa[1]; um = (u0 + u1) / 2
    for lado in (-1, 1):
        xs = [lado * W * (i / m) ** 1.5 for i in range(m + 1)]; zs = [alto(x / W + lado * 1e-9) for x in xs]; q = m + 1
        T = np.array([t for i in range(m) for t in ((i, i + 1, q + i + 1), (i, q + i + 1, q + i))])
        o.malla(np.array([(x, y, z) for y in (-h, h) for x, z in zip(xs, zs)]), T if lado > 0 else T[:, [0, 2, 1]], tapa[0], None, 180, np.array([(um + (u1 - u0) / 2 * x / W, v) for v in (v1, v0) for x in xs]))
        P = np.array([(x, y, z) for y in (-h, h) for x, zz in zip(xs, zs) for z in (0.003, zz)] + [(xs[-1], y, z) for y in (-h, h) for z in (0.003, zs[-1])]); q = 2 * (m + 1)
        T = np.array([t for i in range(m) for a in [2 * i] for t in ((a, a + 2, a + 3), (a, a + 3, a + 1), (q + a, q + a + 3, q + a + 2), (q + a, q + a + 1, q + a + 3))] + [(2 * q, 2 * q + 2, 2 * q + 3), (2 * q, 2 * q + 3, 2 * q + 1)])
        o.malla(P, T if lado > 0 else T[:, [0, 2, 1]], "papel", lambda P: np.stack([mezcla("#d9ccb0", "#f3ebd8", min(1, max(0, (p[2] - 0.003) / g))) for p in P]), 20)
    if o.fino:                                                                          # la hoja levantada, con su misma impresión
        q = [(u, v) for v in (0, 0.5, 1) for u in np.linspace(0.06, 1, 13)]; T = np.array([t for j in range(2) for i in range(12) for k in [j * 13 + i] for t in ((k, k + 1, k + 14), (k, k + 14, k + 13))])
        o.malla(np.array([(W * u * 0.985, (v - 0.5) * l * 0.94, alto(u) + 0.0004 + 0.012 * u ** 1.6 * (0.6 + 0.4 * v)) for u, v in q]), T, tapa[0], None, 180, np.array([(um + (u1 - u0) / 2 * u, v1 + (v0 - v1) * v) for u, v in q]))


# ── Jardín ──────────────────────────────────────────────────────────────────────────────────────────────────
def hoja(o, largo, ancho, cae, c, mat="comida", n=4, tallo=0.0, a0=35.0, canal=0.22, onda=0.0):
    """Hoja que nace en el origen, sube en +Y/+Z con inclinación a0 y se dobla `cae` grados hasta la punta, en canal sobre su nervadura."""
    y, z, a = 0.0, 0.0, math.radians(a0)
    if tallo:
        o.tubo([(0, 0, 0), (0, tallo * math.cos(a), tallo * math.sin(a))], 0.004, "mate", 4 if o.fino else 3, "#4a7a3a", tapas=False)
        y, z = tallo * math.cos(a), tallo * math.sin(a)
    n = n * 3 if o.fino else n; P, C, ss = [], [], (-1, -0.5, 0, 0.5, 1) if o.fino else (-1, 0, 1); m = len(ss)
    for i in range(n + 1):
        t = i / n; w = ancho / 2 * math.sin(PI * min(1, 0.05 + t * 0.95) ** 0.85) ** 0.8 if i < n else 0.0006
        for s in ss:
            e = abs(s) * w * canal * 2 * (1 - 0.6 * t) + onda * abs(s) * w * math.sin(t * 19 + s)
            P.append((s * w, y - math.sin(a) * e, z + math.cos(a) * e)); C.append(mezcla(c, "#f2f0b0" if s == 0 else "#10240c", 0.16 if s == 0 else 0.10 * (1 - t)))
        y += largo / n * math.cos(a); z += largo / n * math.sin(a); a -= math.radians(cae / n)
    T = [t for i in range(n) for s in range(m - 1) for q in [i * m + s] for t in ((q, q + 1, q + m + 1), (q, q + m + 1, q + m))]
    o.malla(np.array(P), np.array(T), mat, np.array(C), 180)


def maceta(o, r, alto, c="barro", mat="loza", seg=16, tierra=0.92):
    """Maceta torneada con labio boleado; la tierra queda dos dedos abajo del borde."""
    torno(o, [(r * 0.66, 0), (r * 0.71, 0.006), (r * 0.80, alto * 0.30), (r * 0.93, alto * 0.80), (r * 0.985, alto * 0.965), (r * 0.975, alto), (r * 0.925, alto), (r * 0.905, alto * 0.97), (r * 0.90, alto * (tierra - 0.03))], mat, seg, c)
    torno(o, [(r * 0.905, alto * tierra), (r * 0.5, alto * (tierra + 0.012)), (0, alto * (tierra + 0.02))], "mate", seg if o.fino else max(8, seg - 5), "#33241a")
    if o.fino:
        for i in range(26):
            a, q = i * 2.39996, r * 0.82 * math.sqrt((i + 0.5) / 26)
            with o.en(q * math.cos(a), q * math.sin(a), alto * (tierra + 0.004), rz=i * 50): facetas(o, [(0.0, -0.002), (0.006 + 0.004 * azar(i), 0.002), (0.004, 0.007), (0, 0.008)], 5, "mate", ("#4a382a", "#241810", "#5a4636")[i % 3])


def petalo(o, largo, ancho, c, c2, sube=0.35, cierra=0.25, mat="mate", punta=0.8):
    """Un pétalo que nace en el origen hacia +Y, con cuenco y orilla vuelta; c en la base, c2 en la punta."""
    nu, nv = (4, 7) if o.fino else (2, 2)
    def f(u, v):
        e = 2 * u - 1; w = ancho / 2 * math.sin(PI * min(1.0, 0.10 + 0.86 * v ** punta)) ** 0.75
        return (e * w, largo * v * math.cos(sube * v * 1.2), largo * v * math.sin(sube) * (1 - 0.45 * v) + cierra * w * e * e)
    tela(o, f, np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), mat, lambda u, v: mezcla(c, c2, v ** 1.4))


def flor(o, r, c, centro="#e8b020", petalos=5, abre=0.35, c2=None):
    """Flor abierta que ve a +Z."""
    for i in range(petalos):
        with o.en(0, 0, 0.0006 * (i % 2), rz=360 * i / petalos): petalo(o, r, r * 0.92 if petalos < 7 else r * 0.6, mezcla(c, centro, 0.22), c2 or c, abre, 0.18)
    o.esfera(r * 0.14, "mate", 6, 4, centro, z=r * 0.08)


# ── Vasijas y mesa ──────────────────────────────────────────────────────────────────────────────────────────
def vasija(o, fuera, g, mat, seg=16, c=None, piso=None, n=1, dentro=None, **k):
    """Vaso, tarro, jarra o tazón con pared de verdad: `fuera` = perfil de afuera (de la base al labio), `g` = grosor. El labio es redondo y
    por dentro se ve su fondo a la altura `piso`. El vidrio, de lejos, se queda con la pared de afuera (menos capas transparentes)."""
    piso = g * 1.6 if piso is None else piso; (rl, zl), vidrio = fuera[-1], mat in ("cristal", "vidrio_color")
    if vidrio and not o.fino:
        torno(o, list(fuera), mat, seg, c, n, **k); torno(o, [(max(1e-4, np.interp(piso, [z for _, z in fuera], [r for r, _ in fuera]) - g), piso), (0, piso)], mat, seg, c); return
    adentro = [(max(1e-4, r - g), z) for r, z in reversed(fuera[:-1]) if z > piso + g]
    r0 = max(2e-3, float(np.interp(piso, [z for _, z in fuera], [r for r, _ in fuera])) - g)
    pf = list(fuera) + [(rl - g * 0.2, zl + g * 0.42), (rl - g * 0.8, zl + g * 0.42), (rl - g, zl)]
    varios = isinstance(c, list) and len(c) == len(fuera)
    torno(o, pf, mat, seg, c + [c[-1]] * 3 if varios else c, n, **k); c = c[-1] if varios else c
    torno(o, [(rl - g, zl)] + adentro + [(r0, piso + g * 0.4), (r0 * 0.88, piso), (0, piso)], mat, seg, dentro if dentro is not None else c, n, **k)


def plato(o, d, alto, mat, c, seg=18, pie=0.52, hondo=0.4, dentro=None):
    """Plato de una sola curva, con pie torneado y labio redondo, como sale del torno."""
    R = d / 2; g = 0.0042
    torno(o, [(R * pie * 0.92, 0.0012), (R * pie, 0), (R * pie + 0.003, 0.003), (R * 0.80, alto * 0.42), (R - 0.0012, alto - g * 0.5), (R, alto - g * 0.12), (R - g * 0.35, alto), (R - g, alto - g * 0.35)], mat, seg, c, 1)
    torno(o, [(R - g, alto - g * 0.35), (R * 0.79, alto * 0.42 + g * 0.75), (R * hondo, g + 0.0006), (0, g)], mat, seg, c if dentro is None else dentro, 1)


def oreja(o, x, z0, z1, vuelo, r, mat, c=None, ancho=1.0, seg=5, x1=None):
    """Asa de taza o jarra en +X, de z0 a z1: nace gorda en la pared, adelgaza y vuelve a entrar. `ancho` la aplasta como cinta."""
    x1, h = x if x1 is None else x1, z1 - z0
    hilo(o, [(x1 - r, 0, z1), (x1 + vuelo * 0.45, 0, z1 + h * 0.03), (x + vuelo * 0.93, 0, z1 - h * 0.16), (x + vuelo, 0, z0 + h * 0.55), (x + vuelo * 0.72, 0, z0 + h * 0.20), (x + vuelo * 0.25, 0, z0 + h * 0.02), (x - r, 0, z0)],
         [r * 1.35, r * 1.05, r, r * 0.95, r, r * 1.05, r * 1.35], mat, seg if o.fino else 4, c, 1, tapas=False, aplasta=ancho)


def tanda(o, hechos, k):
    """Verdadero en k de cada `hechos` cosas de lejos y en todas de cerca (para ahorrar en lo que casi no se ve)."""
    return o.fino or k < hechos


# ── Tallado, piedra, cestería ───────────────────────────────────────────────────────────────────────────────
def lomo(o, est, mat, c=None, seg=10, n=2, lado=(1, 0, 0), cuadra=1.0):
    """Cuerpo que cambia de grueso a lo largo de una curva (un ave, un remo, un pescuezo). `est` = [(x, y, z, medio ancho, medio alto), …];
    el ancho va hacia `lado`. `cuadra` < 1 aplana las caras. Devuelve f(u, v) por si algo va encima."""
    E = curva(est, n * 3 if o.fino else n); s = np.linspace(0, 1, len(E)); P, R = E[:, :3], np.maximum(E[:, 3:], 2e-4)
    t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; L = np.asarray(lado, dtype=float) - t * (t @ np.asarray(lado, dtype=float))[:, None]; L /= np.linalg.norm(L, axis=1)[:, None]; N = np.cross(t, L)
    en = lambda A, v: np.array([np.interp(v, s, A[:, k]) for k in range(A.shape[1])]); pot = lambda x: math.copysign(abs(x) ** cuadra, x)
    def f(u, v): a = 2 * PI * u; r = en(R, v); return tuple(en(P, v) + pot(math.cos(a)) * r[0] * en(L, v) + pot(math.sin(a)) * r[1] * en(N, v))
    tela(o, f, np.linspace(0, 1, cuantos(o, seg, 2.2) + 1), s, mat, c)
    return f


def canto(o, r, h, mat, c, k=0, sy=0.85, seg=10):
    """Canto rodado: huevo aplastado, con sus lomas, apoyado en z = 0; ninguno sale igual a otro."""
    m = cuantos(o, seg, 3); m2 = max(4, m // 2)
    def f(u, v):
        a, b = 2 * PI * u, PI * v; x, y, z = math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), -math.cos(b)
        e = 1 + 0.050 * math.sin(2 * a + k * 1.7) * math.sin(b) ** 2 + 0.030 * math.sin(3 * a + k * 2.9 + z * 2) * math.sin(b) ** 2
        return (x * r * e, y * r * sy * e, h / 2 * (1 + math.copysign(abs(z) ** 1.15, z)))
    tela(o, f, np.linspace(0, 1, m + 1), np.linspace(0, 1, m2 + 1), mat, lambda u, v: mezcla(c, "#ffffff" if math.sin(u * 13 + v * 9 + k) > 0 else "#000000", 0.05 * abs(math.sin(u * 13 + v * 9 + k))))


def calca(o, f, u0, u1, v0, v1, mat, uv, nu=3, nv=2, sobre=0.0006, voltea=False):
    """Etiqueta pegada a una superficie f(u, v): sigue su curva y se despega sólo `sobre` metros."""
    nu, nv = (nu * 3, nv * 3) if o.fino else (nu, nv); P, U = [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            u, v = u0 + (u1 - u0) * i / nu, v0 + (v1 - v0) * j / nv; p = np.array(f(u, v)); a = np.array(f(u + 1e-3, v)) - np.array(f(u - 1e-3, v)); b = np.array(f(u, v + 1e-3)) - np.array(f(u, v - 1e-3))
            m = np.cross(a, b) * (-1 if voltea else 1); P.append(p + m / max(1e-12, np.linalg.norm(m)) * sobre); U.append((uv[0] + (uv[2] - uv[0]) * i / nu, uv[3] - (uv[3] - uv[1]) * j / nv))
    T = [t for j in range(nv) for i in range(nu) for a in [j * (nu + 1) + i] for t in ((a, a + 1, a + nu + 2), (a, a + nu + 2, a + nu + 1))]; T = np.array(T); T = T[:, [0, 2, 1]] if voltea else T
    o.malla(np.array(P), T, mat, None, 180, np.array(U))


def cesta(o, perfil, c, c2, filas=12, postes=24, seg=16, mat="mimbre", sx=1.0, sy=1.0, labio=0.006):
    """Canasta tejida. `perfil` = [(radio, z), …] por fuera. De cerca es tejido de verdad: varas que pasan delante y detrás de cada poste;
    de lejos, su silueta con pared y labio. `sx`, `sy` la vuelven ovalada."""
    p, _ = liso(perfil, 6, 80); zs, rs = p[:, 1], p[:, 0]; H = float(zs[-1]); R = lambda z: float(np.interp(z, zs, rs))
    if not o.fino:
        pf = list(perfil) + [(perfil[-1][0] - labio * 1.6, H)] + [(max(0.001, r - labio), max(z, labio)) for r, z in reversed(perfil[:-1])] + [(0, labio)]; k = aligera(pf, 0.03 * max(rs)); pf = [pf[i] for i in k]
        us = np.linspace(0, 1, seg + 1); tela(o, lambda u, v: (sx * pf[int(v)][0] * math.cos(2 * PI * u), sy * pf[int(v)][0] * math.sin(2 * PI * u), pf[int(v)][1]), us, range(len(pf)), mat, lambda u, v: mezcla(c, c2, 0.5 * (int(v) % 2)), suave=50); return
    g = H / filas; m = postes * 2
    for k in range(filas):
        z = g * (k + 0.5); r = R(z); o.tubo([(sx * (r - g * 0.45 + g * 0.30 * (1 if (i // 2 + k) % 2 else -1)) * math.cos(2 * PI * i / m), sy * (r - g * 0.45 + g * 0.30 * (1 if (i // 2 + k) % 2 else -1)) * math.sin(2 * PI * i / m), z) for i in range(m)], g * 0.53, mat, 3, mezcla(c, c2, azar(k)), cerrado=True)
    zz = np.linspace(0, H, 6)
    for i in range(postes): a = 2 * PI * (i + 0.25) / postes; o.tubo([(sx * (R(z) - g * 0.45) * math.cos(a), sy * (R(z) - g * 0.45) * math.sin(a), z) for z in zz], g * 0.34, mat, 3, c2, tapas=False)
    n = 72                                                                              # el labio, torcido como cuerda
    for q in (0, PI): o.tubo([(sx * (R(H) - g * 0.4 + labio * 0.5 * math.cos(i * 1.1 + q)) * math.cos(2 * PI * i / n), sy * (R(H) - g * 0.4 + labio * 0.5 * math.cos(i * 1.1 + q)) * math.sin(2 * PI * i / n), H + labio * 0.5 * math.sin(i * 1.1 + q)) for i in range(n)], labio * 0.62, mat, 3, mezcla(c, "#ffffff", 0.08) if q else c, cerrado=True)
    tela(o, lambda u, v: (sx * (R(g) - g) * v * math.cos(2 * PI * u), -sy * (R(g) - g) * v * math.sin(2 * PI * u), g * 0.8), np.linspace(0, 1, 33), (0.001, 1), mat, mezcla(c, "#000000", 0.3), voltea=True)


PUNTOS = {0: [], 1: [(0, 0)], 2: [(-1, 1), (1, -1)], 3: [(-1, 1), (0, 0), (1, -1)], 4: [(-1, 1), (1, 1), (-1, -1), (1, -1)], 5: [(-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)], 6: [(-1, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (1, -1)]}


def puntos(o, n, paso, r, c="#2b211c"):
    """Los puntos de un dado o de una ficha de dominó, sobre z = 0."""
    for x, y in PUNTOS[n]:
        with o.en(x * paso, y * paso, 0.00015):
            if o.fino: torno(o, [(r, 0), (r * 0.6, 0.0001), (0, 0.0001)], "satinado", 6, c)
            else: o.lamina(r * 1.8, r * 1.8, "satinado", c)


def dado(o, l, cara=5, c="#ece3d0"):
    """Dado con sus caras bien puestas: las opuestas suman siete."""
    if o.fino: bloque(o, l, l, l, l * 0.16, "satinado", c, l * 0.14, 3, fondo=True)
    else: o.caja(l, l, l, "satinado", c)
    b = 1 if cara not in (1, 6) else 2; d = next(k for k in (3, 2, 1) if k not in (cara, 7 - cara, b, 7 - b))
    for p, g, n in (((0, 0, l), {}, cara), ((0, l / 2, l / 2), {"rx": -90}, b), ((0, -l / 2, l / 2), {"rx": 90}, 7 - b), ((l / 2, 0, l / 2), {"ry": 90}, d), ((-l / 2, 0, l / 2), {"ry": -90}, 7 - d))[:5 if o.fino else 1]:
        with o.en(*p, **g): puntos(o, n, l * 0.25, l * 0.085, "#a8352a" if n == 1 else "#2b211c")
