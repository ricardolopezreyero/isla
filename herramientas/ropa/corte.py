# RLR · Isla La Encantada — Ricardo López Reyero
# El patrón y la costura: de una hoja de medidas (prendas.py) sale la tela de una prenda, cortada sobre el cuerpo.
# La tela es la superficie que queda a cierta holgura de la piel; se corta con curvas exactas (escote, sisa, puño, bastilla) y se le dobla la orilla.
# No se corre solo: lo usa cose.py.
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter
from scipy.sparse import coo_matrix, diags
from skimage.measure import marching_cubes

from cuerpo import CACHE, NT, TH, Cuerpo, suave

_RLR = "Ricardo López Reyero"
PASO = 0.005


class Malla3:
    """El cuerpo medido en una rejilla de 5 mm: distancia a la piel, a la silueta (sin huecos) y avance por el brazo. Se guarda; con ella cortar es sumar."""
    def __init__(s, sexo):
        s.c = c = Cuerpo(sexo); s.sexo = sexo; f = CACHE / f"rejilla_{sexo}.npz"; h = c.h
        s.x = np.arange(0, 0.74, PASO) ; s.y = np.arange(0.0, h["cuello"] + 0.10, PASO); s.z = np.arange(-0.40, 0.401, PASO)
        if f.exists():
            d = np.load(f); s.D, s.H, s.L, s.T, s.U, s.V = (d[k] for k in "DHLTUV"); return
        X = np.stack(np.meshgrid(s.x, s.y, s.z, indexing="ij"), -1).reshape(-1, 3); n = (len(s.x), len(s.y), len(s.z)); D = np.full(len(X), 0.25, np.float32)
        d0, _ = c.k.query(X, 1, workers=-1, distance_upper_bound=0.2); k = np.isfinite(d0); D[k] = c.piel(X[k]); k2 = ~k; r, t = c.torso.polar(X[:, 0], X[:, 1], X[:, 2]); D[k2] = np.where(r[k2] < 0.05, -0.1, 0.25)
        H = (r - c.torso.radio(t, X[:, 1])).astype(np.float32); H[X[:, 1] > c.torso.Y[-1]] = 0.3
        r, t = c.pi[1].polar(X[:, 0], X[:, 1], X[:, 2]); L = (r - c.pi[1].radio(t, X[:, 1])).astype(np.float32); T, _ = c.manga(X)
        U = D.copy(); U[k] = c.piel(X[k], "torso"); esp = lambda v, q: gaussian_filter(np.concatenate([v[:0:-1], v], 0), q)[len(s.x) - 1:]; D, U, H, L, T = (v.reshape(n).astype(np.float32) for v in (D, U, H, L, T))
        s.H, s.L, s.T, s.D, s.U, s.V = H, L, T, esp(D, 1.1), esp(U, 1.1), esp(np.minimum(U, H + 0.005), (2.2, 3.0, 2.2)); np.savez(f, **{k: getattr(s, k) for k in "DHLTUV"})      # U: sin brazos · V: como queda una tela elástica, que salva los huecos

    def es_manga(s, q):
        """¿Ese punto es del brazo (y no del costado)?"""
        return abs(q[:, 0]) > 0.135 + 0.7 * np.maximum(0, s.c.h["hombro"] - q[:, 1])

    def pone(s, t):
        """La tela sobre la que se recargan cuellos, solapas y corbatas."""
        from scipy.spatial import cKDTree
        s.pprenda, s.nprenda = t["p"], t["n"]; s.kprenda = cKDTree(t["p"])

    def superficie(s, F, X0=0):
        """La superficie donde el campo vale cero, en las dos mitades."""
        F = np.concatenate([F[:0:-1], F], 0); F = gaussian_filter(F, 0.9); p, t, n, _ = marching_cubes(F, 0.0, spacing=(PASO,) * 3); p += [-s.x[-1], s.y[0], s.z[0]]; return suelda(p.astype(float), t)


def suelda(p, t):
    q, i = np.unique(np.round(p / 1e-5).astype(np.int64), axis=0, return_inverse=True); i = i.ravel(); P = np.zeros((len(q), 3)); P[i] = p; t = i[t]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; return usa(P, t)


def usa(p, t, *mas):
    v, i = np.unique(t, return_inverse=True); r = (p[v], i.reshape(-1, 3)) + tuple(m[v] for m in mas); return r


def normales(p, t):
    f = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); n = np.zeros_like(p)
    for k in range(3): np.add.at(n, t[:, k], f)
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)


def vecinos(n, t):
    e = np.vstack([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); e = np.vstack([e, e[:, ::-1]]); A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)).tocsr(); A.data[:] = 1; return diags(1 / np.maximum(1, np.asarray(A.sum(1)).ravel())) @ A


def orilla(t):
    """Las aristas que sólo tienen un triángulo, en su sentido."""
    e = np.vstack([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); k = np.sort(e, 1); _, i, c = np.unique(k, axis=0, return_index=True, return_counts=True); return e[i[c == 1]]


def alisa(p, t, veces=10, a=0.5, b=-0.52, peso=None):
    """Alisa sin encoger. Las orillas se alisan sólo a lo largo de sí mismas, para que el corte quede limpio."""
    A = vecinos(len(p), t); e = orilla(t); o = np.zeros(len(p), bool); o[e] = True
    if len(e): B = coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (len(p),) * 2).tocsr(); B = diags(1 / np.maximum(1, np.asarray(B.sum(1)).ravel())) @ B
    w = 1 if peso is None else peso[:, None]
    for _ in range(veces):
        for k in (a, b):
            q = A @ p
            if len(e): q[o] = (B @ p)[o]
            p = p + k * w * (q - p)
    return p


def corta(p, t, g, *mas):
    """Se queda con g > 0 y corta los triángulos justo donde g vale cero."""
    g = np.where(abs(g) < 1e-7, 1e-7, g); d = g > 0; n = d[t].sum(1); T = [t[n == 3]]; e, ne = {}, len(p); nuevos = []
    def punto(i, j):
        nonlocal ne
        k = (min(i, j), max(i, j))
        if k not in e: e[k] = ne; ne += 1; nuevos.append((k[0], k[1], g[k[0]] / (g[k[0]] - g[k[1]])))
        return e[k]
    for tri in t[(n == 1) | (n == 2)]:
        k = [x for x in range(3) if d[tri[x]] == (d[tri].sum() == 1)][0]; a, b, c = tri[k], tri[(k + 1) % 3], tri[(k + 2) % 3]; ab, ac = punto(a, b), punto(a, c)
        T.append(np.array([[a, ab, ac]]) if d[a] else np.array([[ab, b, c], [ab, c, ac]]))
    if nuevos:
        i, j, q = (np.array(x) for x in zip(*nuevos)); q = q[:, None]; mezcla = lambda m: np.concatenate([m, (m[i] * (1 - q[:, 0]) + m[j] * q[:, 0]) if m.ndim == 1 else m[i] * (1 - q) + m[j] * q]); p = mezcla(p); mas = [mezcla(m) for m in mas]
    # los puntos del corte que quedaron pegados a otro se juntan: sin astillas
    return usa(p, np.vstack(T).astype(np.int64), *mas)


def limpia(p, t, minimo=0.0009):
    """Colapsa las aristas de astilla y quita pedacitos sueltos."""
    from scipy.sparse.csgraph import connected_components
    for _ in range(3):
        e = np.vstack([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); k = np.linalg.norm(p[e[:, 0]] - p[e[:, 1]], axis=1) < minimo
        if not k.any(): break
        m = np.arange(len(p)); m[e[k].max(1)] = e[k].min(1); m = m[m]; t = m[t]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; p, t = usa(p, t)
    A = coo_matrix((np.ones(len(t) * 2), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), (len(p),) * 2); n, c = connected_components(A, False); u = np.bincount(c[t[:, 0]], minlength=n); k = u[c[t[:, 0]]] > 0.02 * len(t); return usa(p, t[k])


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)


def cuelga(tabla, desde, recta, hasta=None, hacia=-1):
    """La misma tabla de radios, pero de `desde` para abajo la tela cae derecha en vez de seguir al cuerpo (`recta` 0 a 1)."""
    R, i = tabla.R.copy(), int(np.clip((desde - tabla.y0) / tabla.paso, 0, tabla.n - 1)); m = np.maximum.accumulate(R[i::-1], 0)[::-1]; w = suave(0, 24, i - np.arange(i + 1))[:, None] * recta; R[:i + 1] += (m - R[:i + 1]) * w; return R


# ── El campo de cada prenda ────────────────────────────────────────────────────────────────────────────────────────
def campo(M, r):
    """`r`: la receta ya en metros (prendas.py la traduce). Devuelve el campo: negativo adentro de la prenda."""
    c, h = M.c, M.c.h; X, Y, Z = np.meshgrid(M.x, M.y, M.z, indexing="ij", sparse=True); y = M.y[None, :, None]
    pegada = r.get("pegada", False); G = None; H = M.H
    if r.get("recta"): ra, th = c.torso.polar(X, Y, Z); H = (ra - c.torso.radio(th, np.broadcast_to(y, ra.shape), cuelga(c.torso, r.get("recta_desde", h["axila"] - 0.06), r["recta"]))).astype(np.float32); H = np.where(y > c.torso.Y[-1], 0.3, H)
    D = M.D if r.get("manga") is not None else M.U; es_tela = 1 - suave(h["axila"] - 0.10, h["axila"] + 0.02, y)
    # arriba: holgura por altura, y por el brazo la de la manga
    e = np.interp(M.y, *zip(*sorted(r["holgura"])))[None, :, None]; sup = D + ((np.minimum(D, M.V) if pegada and r.get("manga") is not None else M.V if pegada else np.minimum(D, H)) - D) * (es_tela if not pegada or r.get("manga") is not None else 1)
    if r.get("manga") is not None:
        L = c.largo_brazo; a0, a1 = r["manga_h"]; em = a0 + (a1 - a0) * np.clip(M.T / max(0.05, r["manga"] * L), 0, 1); q = suave(-0.02, 0.07, M.T) * suave(0.10, 0.17, np.broadcast_to(X, M.T.shape)); e = e * (1 - q) + em * q
    F = sup - e
    y0 = h["entrepierna"] - r.get("tiro", 0.015)
    if r.get("pierna"):                                                                                    # pantalón: cada pierna por su lado
        el = np.interp(M.y, *zip(*sorted(r["pierna"])))[None, :, None]; base = M.L if not pegada else np.maximum(D, -0.05)
        if r.get("cae"): ra, th = c.pi[1].polar(X, Y, Z); base = ra - c.pi[1].radio(th, np.broadcast_to(y, ra.shape), cuelga(c.pi[1], r.get("cae_desde", h["rodilla"] + 0.06), r["cae"])); base = np.minimum(base, M.L)
        P = np.maximum(base - el, 0.004 - X); w = suave(y0 - 0.005, y0 + 0.06, y); F = P * (1 - w) + F * w
    elif r.get("falda"):                                                                                   # falda: cuelga de la cadera
        f = r["falda"]; ra, th = c.torso.polar(np.broadcast_to(X, D.shape), np.broadcast_to(Y, D.shape), np.broadcast_to(Z, D.shape)); yc = f.get("desde", h["cadera"] - 0.01)
        Rc = np.max([c.torso.radio(TH, np.full(NT, v)) for v in np.arange(yc - 0.06, yc + 0.03, 0.01)], 0); cx = c.torso.centro(yc); ra = np.hypot(X, Z - cx[1]); th = np.arctan2(X, Z - cx[1]) % (2 * np.pi)
        ra = np.broadcast_to(ra, D.shape); th = np.broadcast_to(th, D.shape); R0 = np.interp(th, TH, Rc, period=2 * np.pi); b = np.maximum(0, yc - y); vt = f["vuelo"]; vu = PchipInterpolator(*zip(*vt))(np.clip(b, vt[0][0], vt[-1][0])); q = suave(0.0, 0.30, b); m = Rc.mean()
        R = (R0 * (1 - 0.55 * q) + m * 0.55 * q) + vu + r["holgura_falda"]; s = np.zeros_like(th)
        for n, am, fase in f.get("ondas", ()): s = s + am * np.cos(n * th + fase + 1.1 * np.sin(2 * th + fase))
        R = R + s * suave(0.02, f.get("abre", 0.35), b) ; S = ra - R; w = suave(yc - 0.02, yc + 0.07, y); F = np.where(y > yc + 0.07, F, np.minimum(S, 1) * (1 - w) + F * w)
    return F


# ── Las curvas del corte ───────────────────────────────────────────────────────────────────────────────────────────
def corta_todo(M, r, p, t):
    """Aplica escote, sisa o puño, y bastilla. Cada corte es una función: se queda lo positivo."""
    c, h = M.c, M.c.h; H = c.H
    def parte(g): nonlocal p, t; p, t = corta(p, t, g(p))
    cx = lambda q: q[:, 2] - H["cuello"][2]
    if r.get("arriba") is not None: parte(lambda q: r["arriba"] + r.get("arriba_curva", 0) * (q[:, 0] / 0.15) ** 2 - q[:, 1] + r.get("arriba_atras", 0) * suave(0.03, -0.05, cx(q)))      # cintura de falda o pantalón, o strapless
    e = r.get("escote")
    if e:                                                                                                     # superelipse: 1 es en V, 2 redondo, 6 cuadrado
        yc = h["cuello"] + e.get("sube", -0.01)
        def g(q):
            f = suave(-0.05, 0.02, cx(q)); b = e["frente"] * f + e["atras"] * (1 - f); pw = e.get("p", 2.0) * f + e.get("p_atras", 2.2) * (1 - f); a = e["ancho"]; dy = yc - q[:, 1]
            k = (abs(q[:, 0]) / a) ** pw + (np.maximum(0, dy) / np.maximum(b, 0.01)) ** pw; d = (k ** (1 / pw) - 1) * np.minimum(a, b); return d if not e.get("cinta") else np.maximum(d, -1)
        parte(g)
        if r.get("manga") is not None:                                                                       # en lo alto del hombro la tela no sube por el cuello en punta: se le da la vuelta
            k = (abs(abs(p[:, 0]) - e["ancho"] - 0.017) < 0.005) & (p[:, 1] > h["hombro"] - 0.03); tope = p[k, 1].max() if k.any() else 9; parte(lambda q: np.where(abs(q[:, 0]) < e["ancho"] + 0.035, tope - q[:, 1], 0.05))
        if e.get("gota"): w, a0, a1 = e["gota"]; parte(lambda q: np.maximum(np.maximum(abs(q[:, 0]) / w + np.maximum(0, (q[:, 1] - (a0 + a1) / 2) / (a1 - a0) * 2) ** 2 + np.maximum(0, -(q[:, 1] - (a0 + a1) / 2) / (a1 - a0) * 2) ** 2 - 1, 0) * w + np.where(q[:, 2] > 0, 0, 1) - 1e-5, -1))
    if r.get("halter"): parte(lambda q: np.maximum(cx(q) + r["halter"], h["cuello"] - 0.20 - q[:, 1])); parte(lambda q: h["cuello"] + 0.006 - q[:, 1])                       # los tirantes se acaban en lo alto del hombro: de ahí sigue el cordón por la nuca
    if r.get("diagonal"): a, b = r["diagonal"]; parte(lambda q: a + b * q[:, 0] - q[:, 1])                          # un hombro
    if r.get("sisa"):                                                                                         # sin manga: la sisa
        s = r["sisa"]; x0 = H["brazo_i"][0] - 0.004 - s.get("entra", 0.0); bot, top = h["axila"] - 0.012 - s["baja"], h["hombro"] + 0.03; U = [0, 0.05, 0.16, 0.5, 1]; me = s.get("mete", 0.010)
        cu, cua = (PchipInterpolator(U, [0.20, x0 + 0.018, x0 - 0.002, (x0 + s["hombro"]) / 2 - me - k, s["hombro"]]) for k in (0, s.get("atras", 0)))
        def g(q):                                                                                             # de la axila al hombro, un arco que entra; abajo de la axila no corta
            x, y = abs(q[:, 0]), q[:, 1]; f = suave(-0.06, 0.02, q[:, 2] - H["brazo_i"][2]); u = np.clip((y - bot) / (top - bot), 0, 1); lim = cu(u) * f + cua(u) * (1 - f)
            return np.clip(np.where(y > bot, lim - x, 0.05), -0.05, 0.05)
        parte(g)
    elif r.get("manga") is not None: L = r["manga"] * c.largo_brazo; parte(lambda q: np.where(M.es_manga(q), L + r.get("punho_sesgo", 0) * (q[:, 1] - 1.2) - c.manga(q)[0], 0.05))
    if r.get("bajo") is not None:
        cu = r.get("bajo_curva", 0)
        if r.get("pernera") is not None:                                                                      # calzón de baño o short: la pernera sube por el lado
            k, ade, atr = r["pernera"]                                                                        # k: qué tan alta al lado · ade y atr: qué tan cavada adelante y atrás (más grande, más cubre)
            def g(q): u = np.clip((abs(q[:, 0]) - 0.022) / 0.145, 0, 1); f = suave(-0.05, 0.05, q[:, 2] - H["muslo_i"][2]); return q[:, 1] - (r["bajo"] + k * (u ** ade * f + u ** atr * (1 - f)))
            parte(g)
        else: parte(lambda q: q[:, 1] - r["bajo"] - cu * (np.clip(abs(q[:, 0]) / 0.17, 0, 1.2) ** 2) - r.get("bajo_frente", 0) * suave(-0.10, 0.12, q[:, 2]))
    if r.get("abertura"):                                                                                     # abertura de la falda: un corte angosto de la bastilla para arriba
        xa, ya, w = r["abertura"]; parte(lambda q: np.where((q[:, 1] < ya) & (q[:, 2] > -0.02), abs(q[:, 0] - xa) - w * np.clip((ya - q[:, 1]) / (ya - r["bajo"]), 0, 1), 0.02))
    if r.get("corte"): parte(lambda q: r["corte"](q, c))
    return limpia(p, t)
