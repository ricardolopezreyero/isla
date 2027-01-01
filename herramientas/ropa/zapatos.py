# RLR · Isla La Encantada — Ricardo López Reyero
# Los zapatos de la tienda: una horma limpia alrededor del pie, y encima el corte, la suela, las correas, los pespuntes y los herrajes de cada tipo.
# No se corre solo: lo usa prendas.py (python3 herramientas/ropa/cose.py sandalia mocasin …).
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
from scipy.spatial import ConvexHull, cKDTree
from skimage.draw import polygon
from skimage.measure import marching_cubes

import borda as B
from corte import alisa, corta, limpia, normales, suave, suelda

_RLR = "Ricardo López Reyero"
A = 0.0025                                                                     # paso de la rejilla: 2.5 mm
PISO = 0.018                                                                   # a esta altura empieza el corte; abajo va la suela


class Horma:
    """El pie convertido en horma: sin huecos entre dedos, lisa y con la punta que pide el zapato. s: 0 talón → 1 punta."""
    def __init__(h, M, punta=0.010, holgura=0.0035):
        c = M.c; H, pu = c.H["pie_i"], c.H["punta_i"]; x, y, z = np.arange(H[0] - .085, H[0] + .11, A), np.arange(-.010, .200, A), np.arange(-.16, .235, A); X = np.stack(np.meshgrid(x, y, z, indexing="ij"), -1); d = c.piel(X.reshape(-1, 3), "todo", 4).reshape(X.shape[:3])
        e = np.array([pu[0] - H[0], pu[2] - H[2]]); h.e = e / np.linalg.norm(e); h.H, h.o = H, np.array([x[0], y[0], z[0]]); dentro = d < 0; W = h.largo(X.reshape(-1, 3)).reshape(d.shape); q = W[dentro & (X[..., 1] < .0675)]; h.w0, h.w1 = q.min(), q.max() + punta; S = (W - h.w0) / (h.w1 - h.w0); hoja = h.w1 - h.w0
        b = dentro & (X[..., 1] < .0675); L = h.lado(X.reshape(-1, 3)).reshape(d.shape); k = b & (S > .80); h.centro = float(L[k].mean()) - .004                # la punta va al centro del pie, apenas cargada al dedo gordo
        lleno = np.cumsum((dentro & (S > .42) & (X[..., 1] < .085))[:, ::-1], 1)[:, ::-1] > 0; lleno &= X[..., 1] > PISO - .004; m = (dentro | lleno)
        for j in range(len(y)):                                                                                # cada rebanada, con su orilla tensa como piel sobre la horma
            a, g = np.nonzero(m[:, j])
            if len(a) < 12 or y[j] > .165: continue
            P = np.c_[a, g].astype(float)
            if punta and .012 < y[j] < .040: t = H[[0, 2]] + h.e * h.w1 + np.array([h.e[1], -h.e[0]]) * h.centro; r_ = np.linspace(-1, 1, 7)[:, None]; r_ = t + np.array([h.e[1], -h.e[0]]) * r_ * (.018 if punta < .015 else .015) - h.e * r_ ** 2 * .0085; P = np.vstack([P, (r_ - [x[0], z[0]]) / A])
            v = ConvexHull(P).vertices; r, s_ = polygon(P[v, 0], P[v, 1], (len(x), len(z))); m[r, j, s_] = True
        h.sd = gaussian_filter((distance_transform_edt(~m) - distance_transform_edt(m)) * A, 2.2); h.m = m; h.y = y; h.largo_m = hoja; h.hol = holgura; h.x, h.z = x, z

    def largo(h, q): return (q[:, 0] - h.H[0]) * h.e[0] + (q[:, 2] - h.H[2]) * h.e[1]
    def lado(h, q): return (q[:, 0] - h.H[0]) * h.e[1] - (q[:, 2] - h.H[2]) * h.e[0]             # + hacia afuera del cuerpo en el pie izquierdo
    def s(h, q): return (h.largo(q) - h.w0) / (h.w1 - h.w0)

    def tela(h, sale=0.0):
        """La piel del zapato: una superficie lisa a `sale` metros de la horma."""
        p, t = marching_cubes(h.sd - h.hol - sale, 0.0, spacing=(A,) * 3)[:2]; p, t = suelda(p + h.o, t); return alisa(p, t, 14), t

    def planta(h, sale=0.004, n=96):
        """La orilla de la suela vista desde arriba: pareja, cerrada, con su normal hacia afuera."""
        k = h.y < .046; f = m = h.m[:, k & (h.y > .014)].any(1); a, g = np.nonzero(f); P = np.c_[a, g] * A + h.o[[0, 2]]; P = P[ConvexHull(P).vertices]; q = B.remuestrea(np.c_[P[:, 0], P[:, 0] * 0, P[:, 1]], n)
        for _ in range(5): q = (np.roll(q, 1, 0) + 2 * q + np.roll(q, -1, 0)) / 4
        d = np.roll(q, -1, 0) - np.roll(q, 1, 0); N = np.c_[d[:, 2], d[:, 0] * 0, -d[:, 0]]; N /= np.linalg.norm(N, axis=1, keepdims=True); N *= np.sign((N * (q - q.mean(0))).sum()); ci = np.exp(-((h.s(q) - .42) / .16) ** 2) * np.where(h.lado(q) < np.median(h.lado(q)), .0075, .0025); return q + N * (sale + h.hol - ci[:, None]), N

    def arriba(h, s, l, sale=0.0):
        """El punto del zapato visto desde arriba: a `s` de largo y `l` metros al lado del centro."""
        w = h.w0 + np.asarray(s) * (h.w1 - h.w0); l = np.asarray(l) + 0 * w; x = h.H[0] + w * h.e[0] + l * h.e[1]; z = h.H[2] + w * h.e[1] - l * h.e[0]; i = np.clip(((x - h.o[0]) / A).round().astype(int), 0, h.sd.shape[0] - 1); k = np.clip(((z - h.o[2]) / A).round().astype(int), 0, h.sd.shape[2] - 1); R = []
        for a, b in zip(np.atleast_1d(i), np.atleast_1d(k)): c = h.sd[a, :, b] - h.hol - sale; j = np.flatnonzero(c < 0); R.append(h.y[j[-1]] + A * c[j[-1]] / (c[j[-1]] - c[min(j[-1] + 1, len(c) - 1)]) if len(j) else np.nan)
        return np.c_[np.atleast_1d(x), R, np.atleast_1d(z)]


def suela(q, N, anillos, slot, tapa=True):
    """Una suela: la orilla `q` repetida a cada (cuánto sale, altura); arriba y abajo se cierra."""
    F = np.array([np.vstack([r, r[:1]]) for r in (q + N * s + np.array([0, 1, 0]) * np.reshape(y, (-1, 1)) for s, y in anillos)]); P, T = B.tira(F, 1); n, m = F.shape[:2]; c = F.reshape(-1, 3).mean(0); f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); T = T if (f * (P[T].mean(1) - c)).sum() > 0 else T[:, ::-1]; E = []
    for fila, sube in ((0, False), (n - 1, True)):
        if sube and not tapa: continue
        i0 = len(P); P = np.vstack([P, F[fila, :-1], F[fila, :-1].mean(0)]); k = np.arange(m - 1); t = np.c_[i0 + k, i0 + (k + 1) % (m - 1), np.full(m - 1, i0 + m - 1)]; g = np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]])[:, 1].sum(); E.append(t if (g > 0) == sube else t[:, ::-1])
    return P, np.vstack([T] + E), slot


def pespunte(q, n, r=0.00075, largo=0.0034, hueco=0.0018, slot=B.VIVO):
    """Puntadas de hilo sobre una línea: cada una, un grano alargado."""
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; P, T = [], []; u = np.arange(hueco, L[-1] - largo, largo + hueco); f = lambda a: np.stack([np.interp(a, L, q[:, k]) for k in range(3)], 1); g = np.stack([np.interp(u, L, n[:, k]) for k in range(3)], 1); a, b = f(u), f(u + largo); d = b - a; d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; w = np.cross(g, d)
    V = np.stack([a, (a + b) / 2 + w * r, (a + b) / 2 + g * r * 1.3, (a + b) / 2 - w * r, b], 1); k = np.arange(len(u))[:, None, None] * 5; return V.reshape(-1, 3), (k + np.array([[0, 1, 2], [0, 2, 3], [1, 4, 2], [2, 4, 3]])[None]).reshape(-1, 3)[:, ::-1], slot


def sobre(p, n, kd, q, sube=0.0006):
    i = kd.query(q)[1]; return p[i] + n[i] * sube, n[i]


def correa(h, curva, ancho, sale=0.0016, grueso=0.0026, filas=5, cols=40, slot=B.TELA):
    """Una correa por encima del pie. `curva(u)` da (s, lado) de su centro, con u de −1 a 1 de orilla a orilla de la suela. Es una cinta con grueso y cantos redondos."""
    u = np.linspace(-1, 1, cols); s, l = curva(u); q = h.arriba(s, l, sale); ok = np.isfinite(q[:, 1]); q = q[ok]; u = u[ok]; p, t = h.tela(sale); n = normales(p, t); kd = cKDTree(p); F0 = []; ext = []
    w = h.w0 + s[ok] * (h.w1 - h.w0); dl = l[ok]; d = np.gradient(np.c_[dl, w], axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); G = np.linspace(-1, 1, filas)
    for g in G:
        a = np.c_[dl - d[:, 1] * ancho * g, w + d[:, 0] * ancho * g]; x = h.arriba((a[:, 1] - h.w0) / (h.w1 - h.w0), a[:, 0], sale); m = np.isfinite(x[:, 1]); x[~m, 1] = PISO; F0.append(x)
    F0 = np.array(F0)
    # los lados bajan pegados a la horma hasta meterse en la suela
    L = []
    for f in F0:
        e = []
        for a, r in ((f[0], -1), (f[-1], 1)):
            Y = np.linspace(min(a[1], .05), .010, 7)[1:]; c = np.array([h.H[0], 0, h.H[2]]) + np.array([h.e[0], 0, h.e[1]]) * ((a - h.H)[[0, 2]] @ h.e); o = (a - c) * [1, 0, 1]; o /= np.linalg.norm(o) + 1e-9; e.append([_lado(h, c, o, y, sale) for y in Y])
        L.append(np.vstack([np.array(e[0])[::-1], f, np.array(e[1])]))
    F = np.array(L)
    for _ in range(3): F[:, 1:-1] = (F[:, :-2] + 2 * F[:, 1:-1] + F[:, 2:]) / 4
    F = np.array([B.remuestrea(f, cols + 6, False) for f in F]); nn = np.cross(np.gradient(F, axis=1), np.gradient(F, axis=0)); nn /= np.linalg.norm(nn, axis=2, keepdims=True) + 1e-9; nn *= np.sign((nn[filas // 2, len(F[0]) // 2] * [0, 1, 0]).sum())
    R = np.concatenate([F[:1] - nn[:1] * .0004, F + nn * grueso * (1 - .55 * abs(G[:, None, None]) ** 4), F[-1:] - nn[-1:] * .0004]); P, T = B.tira(R, 1); f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); T = T if (f * np.repeat(nn[filas // 2][None], len(R), 0).reshape(-1, 3)[T[:, 0]]).sum() > 0 else T[:, ::-1]; S = [(P, T, slot)]
    for g in (1, filas): o = R[g] * .86 + R[(filas + 1) // 2] * .14; S.append(pespunte(o + nn[g - 1] * .0009, nn[g - 1], r=.0007))
    return S, R[(filas + 1) // 2], nn[filas // 2]


def _lado(h, c, o, y, sale):
    """Hasta dónde llega el zapato desde el centro `c` hacia `o`, a la altura y."""
    r = np.arange(0, .085, A / 2); q = c + np.outer(r, o); i, j, k = (np.clip(((v - a) / A).round().astype(int), 0, n - 1) for v, a, n in zip((q[:, 0], np.full(len(r), y), q[:, 2]), h.o, h.sd.shape)); b = np.flatnonzero(h.sd[i, j, k] - h.hol - sale < 0); x = r[b[-1]] if len(b) else .03; return [c[0] + o[0] * x, y, c[2] + o[2] * x]


def linea(h, s, l, r, slot, sale=0.0, cerrada=False, lados=6): q = h.arriba(s, l, sale); q = q[np.isfinite(q[:, 1])]; return (*B.tubo(q, r, lados, cerrada), slot)


def corte_alto(h, boca, sale=0.0, dobla=0.0024, abajo=PISO - .004):
    """El corte cerrado del zapato, con la boca a la altura `boca(s, lado)`; devuelve la tela, su forro y la orilla de arriba."""
    from cose import doblez, menos, sin_dobleces
    p, t = h.tela(sale); p, t = corta(p, t, boca(h.s(p), h.lado(p)) - p[:, 1]); p, t = corta(p, t, p[:, 1] - abajo); p, t = limpia(p, t, .0006); p, t = sin_dobleces(p, t); h.fina = p, t, normales(p, t); p, t = menos(p, t, 2000, .002); n = normales(p, t); q, tt, _ = doblez(p, t, n, .012, dobla); tt = tt[(q[tt][:, :, 1] > .034).all(1)]; o = p[B.lazo(p, t, lambda v: v[:, 1].mean())]; o = B.remuestrea(o, 110)
    for _ in range(3): o = (np.roll(o, 1, 0) + 2 * o + np.roll(o, -1, 0)) / 4
    return p, t, n, [(p, t, B.TELA), (q, tt, B.VIVO)], o


def par(M, tipo):
    """Los dos zapatos de un tipo."""
    f = M.sexo == "f"; R = []
    if tipo == "sandalia":
        h = Horma(M, .004, .0030); q, N = h.planta(.0045); so = h.s(q)[:, None] * 0; R += [suela(q, N, [(-.0030, 0), (0, .0020), (.0008, .0085), (.0004, .0105)], B.VIVO, False), suela(q, N, [(.0000, .0100), (.0002, .0125), (-.0002, .0168), (-.0022, .0188), (-.0060, .0178)], B.PIEL)]
        R.append(pespunte(np.vstack([q, q[:1]]) + np.vstack([N, N[:1]]) * -.0034 + [0, .0186, 0], np.tile([0, 1.0, 0], (len(q) + 1, 1)), r=.0009, largo=.0042))
        if f: cur = [((lambda u: (.745 + .085 * u, h.centro + .050 * u)), .0125), ((lambda u: (.745 - .085 * u, h.centro + .050 * u)), .0125)]
        else: cur = [((lambda u: (.775 + .018 * u, h.centro + .056 * u)), .0185), ((lambda u: (.520 + .030 * u, h.centro * .4 + .050 * u)), .0185)]
        for i, (k, an) in enumerate(cur):
            S, e, n = correa(h, k, an, sale=.0016 + (.0026 * i if f else 0)); R += S
            if f and i: m = len(e) // 2; R += [(*x, B.METAL) for x in B.hebilla(e[m] + n[m] * .0016, n[m], [0, 0, 1.0], .019, .023, .0016, aguja=False)]
            if not f: m = int(len(e) * .80); d = e[m + 1] - e[m - 1]; R += [(*x, B.METAL) for x in B.hebilla(e[m] + n[m] * .0016, n[m], d, .016, .046, .0015)]
    elif tipo == "tiras":                                                      # sandalia de tiras finas: cinco, cruzadas, con su bolita de metal en cada cruce
        h = Horma(M, .005, .0030); q, N = h.planta(.0030); R += [suela(q, N, [(-.0030, 0), (0, .0016), (.0004, .0070), (0, .0088)], B.VIVO, False), suela(q, N, [(.0, .0084), (.0002, .0105), (-.0004, .0168), (-.0022, .0186), (-.0060, .0178)], B.PIEL)]
        for i, (a, b) in enumerate(((.83, .020), (.76, -.045), (.72, .060), (.60, -.050), (.57, .055))):
            S, e, n = correa(h, lambda u, a=a, b=b: (a + b * u, h.centro * (1 - .4 * (i > 2)) + .050 * u), .0042, sale=.0014 + .0012 * (i % 2), grueso=.0022, filas=5); R += S[:1]
            if i in (1, 3): m = len(e) // 2; R.append((*B.boton(e[m] + n[m] * .0024, n[m], .0062, .0040, 16), B.METAL))
    else:
        h = Horma(M, {"balerina": .010, "mocasin": .011, "alpargata": .004, "zapato": .018, "tenis": .008, "bota": .014, "monje": .018, "punta": .026, "pulsera": .007, "babucha": .018}[tipo], .0034); ce = h.centro
        v, tal, med = dict(balerina=(.745, .070, .048), mocasin=(.575, .082, .060), alpargata=(.60, .074, .054), zapato=(.46, .088, .070), tenis=(.47, .092, .074), bota=(.46, .150, .150), monje=(.47, .088, .070), punta=(.735, .066, .044), pulsera=(.70, .070, .050), babucha=(.56, .010, .046))[tipo]
        boca = lambda s, l: med + (tal - med) * suave(.36, .05, s) + (.20 * suave(v - .10, v + .06, s + (2.0 if tipo not in ("balerina", "punta") else 2.6) * (np.sqrt((l - ce * .7) ** 2 + .020 ** 2) - .020)))
        if tipo == "bota": boca = lambda s, l: .146 + 0 * s + .006 * np.cos((s - .30) * 9)
        if tipo == "babucha": boca = lambda s, l: .008 + .040 * suave(.40, .56, s) + .20 * suave(v - .08, v + .07, s + 1.4 * (np.sqrt((l - ce * .7) ** 2 + .020 ** 2) - .020))
        p, t, n, S, o = corte_alto(h, boca, abajo=.0085 if tipo in ("balerina", "punta", "pulsera") else PISO - .004); R += S; kd = cKDTree(p); q, N = h.planta(.0036); an = [(.0, .0), (.0008, .0015)]; no = normales(p, t)[kd.query(o)[1]]; talon = suave(.30, .27, h.s(q))
        if tipo == "alpargata":                                                                                # suela de yute: tres cuerdas torcidas y su puntada alrededor
            R.append(suela(q, N, [(-.004, 0), (-.0010, .0012), (-.0010, .0030)], B.METAL if False else B.PIEL)); K = np.arange(len(q) * 3)
            for i, y in enumerate((.0062, .0122, .0182)): a = B.remuestrea(q + N * (.0012 - .0006 * i) + [0, y, 0], 190); R.append((*B.tubo(a, .0034 + .00055 * np.sin(np.arange(190) * 2 * np.pi * 38 / 190 + i * 2), 7), B.PIEL))
            R.append(suela(q, N, [(-.002, .003), (-.002, .0195)], B.PIEL)); a = B.remuestrea(q + N * .0006 + [0, .0232, 0], 150); R.append(pespunte(a, np.tile([0, .5, 0], (150, 1)) + B.remuestrea(N, 150), r=.0011, largo=.0060, hueco=.0030)); R.append((*B.tubo(o + no * .0008, .0013, 6), B.VIVO))
            x = np.array([.97, .90, .82, .74, .68]); R.append(pespunte(h.arriba(np.linspace(.62, .99, 24), np.full(24, ce), .0006), np.tile([0, 1.0, 0], (24, 1)), r=.0010, largo=.005))
        else:
            fino = tipo in ("balerina", "punta", "pulsera"); t0 = .004 if fino else .0065; baja = lambda y: y * 1.0
            R.append(suela(q, N, [(-.0060, .001 * (1 - talon)), (-.0034, .001), (-.0024, .006), (-.0030, .0105), (-.006, .012)], B.PIEL)) if fino else R.append(suela(q, N, [(-.0030, t0 * (1 - talon)), (-.0006, t0 * (1 - talon) + .0012), (0 if fino else .0018, t0 * 1.0 + .0040), (0 if fino else .0022, t0 + .0075), (-.0004 if fino else .0012, t0 + .0092), (-.0030, PISO + .002)], B.PIEL, False))
            if tipo == "tenis":                                                                                # suela de goma, alta y pareja, con su raya
                R.pop(); R.append(suela(q, N, [(-.0040, 0), (-.0005, .0010), (.0026, .0060), (.0034, .0140), (.0030, .0225), (.0016, .0252), (-.0030, .0255)], B.PIEL, False)); w = np.vstack([q, q[:1]]) + np.vstack([N, N[:1]]) * .0034 + [0, .0165, 0]; R.append((*B.tubo(w[:-1], .0009, 5), B.VIVO))
            if tipo == "babucha": R.append(suela(q, N, [(-.0010, .0120), (-.0012, .0172), (-.0030, .0188), (-.0070, .0180)], B.PIEL))
            if not fino and tipo != "tenis": w = np.vstack([q, q[:1]]) + np.vstack([N, N[:1]]) * .0006 + [0, t0 + .0094, 0]; R.append(pespunte(w, np.tile([0, 1.0, 0], (len(w), 1)), r=.0008, largo=.0030, hueco=.0016))
            R.append((*B.tubo(o + no * .0007, .0012 if not fino else .0017, 6), B.VIVO))
            if tipo == "balerina": c = h.arriba([v + .060], [ce], .002)[0]; R += [(*x, B.VIVO) for x in B.mono(c, np.array([h.e[0] * .45, 1.0, h.e[1] * .45]), .024, cae=.016, lado=[h.e[1], 0, -h.e[0]], chico=.50)]
            def panel(f, sube=.0009, slot=B.VIVO):                                                            # una pieza de piel encima del corte, recortada donde f es positiva, con su pespunte
                from cose import menos as junta; P, T, N_ = h.fina; a, b = corta(P + N_ * (sube + .0003), T, f(h.s(P), h.lado(P) - ce, P[:, 1])); a, b = limpia(a, b, .0005); return [(*junta(a, b, 520, .0012), slot)] if len(b) else []
            alto_ = lambda x: x[np.isfinite(x[:, 1])]; cose_ = lambda x, **k: pespunte(alto_(x), np.tile([0, 1.0, 0], (len(alto_(x)), 1)), **{**dict(r=.0007, largo=.0024, hueco=.0014), **k}); l_ = np.linspace(-.045, .045, 40)
            if tipo == "punta": R += panel(lambda s, l, y: s - .865 + 5 * l ** 2, .0005); c = h.arriba([v + .050], [ce], .0022)[0]; R += [(*x, B.METAL) for x in B.hebilla(c, np.array([h.e[0] * .35, 1.0, h.e[1] * .35]), [h.e[1], 0, -h.e[0]], .026, .012, .0016, aguja=False)]
            if tipo == "pulsera":
                C, e, nn = correa(h, lambda u: (.500 + .012 * u, ce * .5 + .046 * u), .0052, sale=.0014, grueso=.0022); R += C; m = int(len(e) * .74); R += [(*x, B.METAL) for x in B.hebilla(e[m] + nn[m] * .0016, nn[m], e[m + 1] - e[m - 1], .013, .016, .0013)]
            if tipo == "babucha": R += panel(lambda s, l, y: .030 - abs(s - v - .115 + 3.2 * l ** 2), .0007); R.append(cose_(h.arriba(v + .135 - 3.2 * l_ ** 2, ce + l_, .0010)))
            if tipo == "bota":                                                                                 # los resortes de los lados y la jaladera de atrás
                R += panel(lambda s, l, y: np.minimum(.060 + .35 * (y - .10) - abs(s - .345), y - .064), .0005); k = np.argmin(h.s(o)); a = o[k]; u_ = np.linspace(0, np.pi, 12); d_ = np.array([-h.e[0], 0, -h.e[1]]); R.append((*B.tubo(a + np.outer(np.sin(u_) * .016, [0, 1.0, 0]) + np.outer(.0015 + .004 * np.sin(u_), d_) + np.outer(np.cos(u_) * .006, [h.e[1], 0, -h.e[0]]) + [0, -.004, 0], .0022, 6, False), B.VIVO))
                R += [linea(h, .800 - 6 * l_ ** 2, ce + l_, .0008, B.TELA, .0004)]
            if tipo == "monje":                                                                                # dos correas con hebilla sobre el empeine
                R += [linea(h, .800 - 6 * l_ ** 2, ce + l_, .0009, B.VIVO, .0004), cose_(h.arriba(.788 - 6 * l_ ** 2, ce + l_, .0005))]
                for s0 in (.525, .605): C, e, nn = correa(h, lambda u, s0=s0: (s0 + .020 * u, ce * .6 + .046 * u), .0088, sale=.0015, grueso=.0024); R += C; m = int(len(e) * .66); R += [(*x, B.METAL) for x in B.hebilla(e[m] + nn[m] * .0018, nn[m], e[m + 1] - e[m - 1], .018, .023, .0016)]
            if tipo == "tenis":                                                                                # puntera, talonera, una franja al sesgo y agujetas planas
                R += panel(lambda s, l, y: np.minimum(s - .835 + 3.0 * l ** 2, .060 - y), .0008, B.TELA) + panel(lambda s, l, y: np.minimum(.135 - s, .064 - y)) + panel(lambda s, l, y: np.minimum(.026 - abs(s - .40 - (y - .045) * 2.2), np.minimum(.060 - y, abs(l) - .012)))
                R.append(cose_(h.arriba(.828 - 3.0 * l_ ** 2, ce + l_, .0010)))
                for i in range(6):
                    u = .500 + .036 * i; w = .0135 + .0014 * i; g = np.linspace(-1, 1, 11); x = h.arriba(u + .006 * g * (-1) ** i, ce * .6 + w * g, .0014); x[:, 1] += .0022 * (1 - g ** 2); R.append((*B.tubo(x, .0021, 6, False), B.FORRO))
                    for b in (-1, 1): y = h.arriba([u], [ce * .6 + (w + .001) * b], .0010)[0]; R.append((*B.boton(y, np.array([h.e[1] * b * .5, 1, -h.e[0] * b * .5]), .0030, .0012, 10), B.METAL))
                for b in (-1, 1): g = np.linspace(0, 1, 14); R.append(linea(h, .485 + .215 * g, ce * .6 + b * (.021 + .006 * g), .0008, B.TELA, .0004))
                y = h.arriba([.505], [ce * .6], .004)[0]; R += [(*x, B.FORRO) for x in B.mono(y, np.array([h.e[0] * .55, 1, h.e[1] * .55]), .036, cae=.034, lado=[h.e[1], 0, -h.e[0]], chico=.34)]
            if tipo == "mocasin":                                                                              # el plastrón con su costura gruesa y el antifaz
                a = np.linspace(0, np.pi, 40); R.append(linea(h, v + .045 + (.235) * np.sin(a) ** .55, ce + .0300 * np.cos(a) * (1 - .10 * np.sin(a)), .0017, B.TELA, .0006)); ss = v + .056 + .232 * np.sin(a) ** .55; x = h.arriba(ss, ce + .0330 * np.cos(a), .0005); x = x[np.isfinite(x[:, 1])]; R.append(pespunte(x, np.tile([0, 1.0, 0], (len(x), 1)), r=.0009, largo=.0032, hueco=.0026))
                C, e, nn = correa(h, lambda u: (v + .062 - .018 * u * u, ce * .8 + .046 * u), .0125, sale=.0016, grueso=.0024); R += C; m = len(e) // 2; R += [(*x, B.METAL) for x in B.hebilla(e[m] + nn[m] * .0022, nn[m], e[m + 1] - e[m - 1], .030, .013, .0017, aguja=False)]
            if tipo == "zapato":
                l = np.linspace(-.045, .045, 40); pu = .800 - 6 * (l ** 2); R += [linea(h, pu, ce + l, .0009, B.VIVO, .0004)]; x = h.arriba(pu - .012, ce + l, .0005); x = x[np.isfinite(x[:, 1])]; R.append(pespunte(x, np.tile([0, 1.0, 0], (len(x), 1)), r=.0007, largo=.0024, hueco=.0014))
                for i in range(5):                                                                             # agujetas con sus ojillos
                    u = .505 + .036 * i; w = .0125 + .0012 * i; g = np.linspace(-1, 1, 9); x = h.arriba(u + .004 * g, ce * .6 + w * g, .0012); x[:, 1] += .0016 * (1 - g ** 2); R.append((*B.tubo(x, .0014, 6, False), B.VIVO))
                    for b in (-1, 1): y = h.arriba([u], [ce * .6 + w * b], .0008)[0]; R.append((*B.boton(y, np.array([h.e[1] * b * .5, 1, -h.e[0] * b * .5]), .0026, .0012, 8), B.METAL))
                for b in (-1, 1): g = np.linspace(0, 1, 12); R.append(linea(h, .495 + .175 * g, ce * .6 + b * (.019 + .004 * g), .0008, B.VIVO, .0004))
                y = h.arriba([.520], [ce * .6], .003)[0]; R += [(*x, B.VIVO) for x in B.mono(y, np.array([h.e[0] * .55, 1, h.e[1] * .55]), .030, cae=.030, lado=[h.e[1], 0, -h.e[0]], chico=.26)]
    from cose import menos
    L = []
    for q, tt, sl in R:
        q = np.asarray(q, float)
        if len(tt) > 420: q, tt = suelda(q, tt); q, tt = menos(q, tt, max(380, int(len(tt) * (.20 if tipo == "alpargata" else .5))), .0010)
        L += [(q, tt, sl), (q * [-1, 1, 1], tt[:, ::-1], sl)]
    return L
