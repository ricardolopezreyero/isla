# RLR · Isla La Encantada — Ricardo López Reyero
# Las medidas del cuerpo sobre las que se corta la ropa: dónde va cada hueso, qué tan ancho es a cada altura y a qué distancia está la piel.
# No es un programa: lo usan corte.py (el patrón) y cose.py (la prenda). Lee base_f.npz y base_m.npz, que saca mide.py y no van en el repositorio.
# Metros, con el cuerpo de pie como lo trae la isla: x a su izquierda, y hacia arriba, z al frente.
import os
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import ConvexHull, cKDTree

_RLR = "Ricardo López Reyero"
RAIZ = Path(__file__).resolve().parents[2]
CACHE = Path(os.environ.get("ROPA_BASE", RAIZ / "herramientas/.cache/ropa"))
NT = 96                                                                       # en cuántos gajos se mide cada rebanada
TH = (np.arange(NT) + 0.5) / NT * 2 * np.pi


def suave(a, b, t):
    q = np.clip((np.asarray(t, float) - a) / (b - a), 0, 1)
    return q * q * (3 - 2 * q)


def _hull_polar(P, c):
    """Radio del contorno convexo de unos puntos 2D, visto desde c, en cada uno de los NT gajos."""
    h = P[ConvexHull(P).vertices] - c; a, b = h, np.roll(h, -1, 0); d = np.stack([np.sin(TH), np.cos(TH)], 1); r = np.zeros(NT)
    for p, q in zip(a, b):
        e = q - p; den = d[:, 0] * e[1] - d[:, 1] * e[0]; den = np.where(abs(den) < 1e-12, 1e-12, den)
        t = (p[0] * e[1] - p[1] * e[0]) / den; s = (p[0] * d[:, 1] - p[1] * d[:, 0]) / den
        r = np.where((t > 0) & (s >= -1e-6) & (s <= 1 + 1e-6), np.maximum(r, t), r)
    return r


class Tabla:
    """Radio por altura y ángulo, con su centro: sirve para el torso y para cada pierna."""
    def __init__(s, y0, paso, R, C):
        s.y0, s.paso, s.R, s.C = y0, paso, R, C; s.n = len(R)

    def centro(s, y):
        i = (np.asarray(y) - s.y0) / s.paso; k = np.arange(s.n); return np.interp(i, k, s.C[:, 0]), np.interp(i, k, s.C[:, 1])

    def polar(s, x, y, z):
        cx, cz = s.centro(y); dx, dz = x - cx, z - cz; return np.hypot(dx, dz), np.arctan2(dx, dz) % (2 * np.pi)

    def radio(s, th, y, R=None):
        R = s.R if R is None else R; i = np.clip((np.asarray(y) - s.y0) / s.paso, 0, s.n - 1.001); j = (np.asarray(th) / (2 * np.pi) * NT - 0.5) % NT
        i0, j0 = i.astype(int), j.astype(int); fi, fj = i - i0, j - j0; j1 = (j0 + 1) % NT
        return (R[i0, j0] * (1 - fj) + R[i0, j1] * fj) * (1 - fi) + (R[i0 + 1, j0] * (1 - fj) + R[i0 + 1, j1] * fj) * fi

    @property
    def Y(s):
        return s.y0 + np.arange(s.n) * s.paso


class Cuerpo:
    def __init__(s, sexo):
        s.sexo = sexo; d = np.load(CACHE / f"base_{sexo}.npz"); s.d = d; s.huesos = [str(h) for h in d["huesos"]]; s.H = {str(n): p for n, p in zip(d["hn"], d["hp"])}
        for n in list(s.H):                                                   # los de la derecha, por simetría exacta
            if n.endswith("_d"): s.H[n] = s.H[n[:-1] + "i"] * [-1, 1, 1]
        f = d["piel_p"]; c = d["cara_p"]; k = c[:, 1] < s.H["cabeza"][1] - 0.02
        s.P = np.vstack([f, c[k]]).astype(float); s.N = np.vstack([d["piel_n"], d["cara_n"][k]]).astype(float); s.W = np.vstack([d["piel_w"], d["cara_w"][k]])
        b = np.array([any(w in h for w in ("brazo", "mano_", "pulgar", "indice", "medio", "anular", "menique")) for h in s.huesos]); s.es_brazo = b
        s.pierna = np.array([h.startswith(("muslo", "pierna", "pie_", "punta")) for h in s.huesos]); s.brazo = s.W[:, b].sum(1); s.pw = s.W[:, s.pierna].sum(1)
        s.h = {k: float(v) for k, v in dict(entrepierna=s._entrepierna(), cintura=s.H["columna1"][1], axila=s.H["brazo_i"][1] - 0.075, hombro=s.H["brazo_i"][1], cadera=s.H["muslo_i"][1], rodilla=s.H["pierna_i"][1], tobillo=s.H["pie_i"][1], cuello=s.H["cuello"][1]).items()}
        t = s.brazo < 0.5; s.kT, s.iT = cKDTree(s.P[t]), np.flatnonzero(t); a = s.brazo > 0.05; s.kA, s.iA = cKDTree(s.P[a]), np.flatnonzero(a); s.k, s.i = cKDTree(s.P), np.arange(len(s.P))
        s.torso = s._tabla(s.P[t], 0.02, s.h["hombro"] + 0.03); s.pi = {l: s._tabla(s.P[(s.P[:, 0] * l > 0.001) & t & (s.P[:, 1] < s.h["entrepierna"] + 0.03)], 0.02, s.h["entrepierna"] + 0.02, l) for l in (1, -1)}

    def borde_cara(s, X):
        """A qué altura acaba la malla de la cabeza (cuello y escote) en el rumbo de cada punto: de ahí para abajo la piel es nuestra."""
        if not hasattr(s, "_bc"):
            from corte import orilla
            p, t = s.d["cara_p"].astype(float), s.d["cara_i"]; u, i = np.unique(np.round(p * 1e4).astype(int), axis=0, return_inverse=True); b = u[np.unique(orilla(i.ravel()[t]))] / 1e4; b = b[b[:, 1] < s.h["cuello"] + 0.05]; zc = s.H["cuello"][2]
            a = np.arctan2(abs(b[:, 0]), b[:, 2] - zc); g = np.linspace(0, np.pi, 49); y = np.array([np.median(b[np.argsort(abs(a - v))[:4], 1]) for v in g]); s._bc = g, gaussian_filter1d(y, 1.0, mode="nearest"), zc
        g, y, zc = s._bc; return np.interp(np.arctan2(abs(X[:, 0]), X[:, 2] - zc), g, y)

    def _giro_brazo(s, X):
        """Por qué lado del brazo queda cada punto (radianes alrededor de su eje)."""
        q = np.c_[abs(X[:, 0]), X[:, 1:]] - s.H["brazo_i"]; u = s.H["antebrazo_i"] - s.H["brazo_i"]; u = u / np.linalg.norm(u); a = np.array([0, 1, 0]) - u * u[1]; a /= np.linalg.norm(a); return np.arctan2(q @ np.cross(u, a), q @ a)

    def borde_brazo(s, X):
        """En qué avance empieza, por ese lado, el brazo que ya trae el cuerpo de la isla."""
        if not hasattr(s, "_bb"):
            from corte import orilla
            p, t = s.d["piel_p"].astype(float), s.d["ver_piel"]; u, i = np.unique(np.round(p * 1e4).astype(int), axis=0, return_inverse=True); e = orilla(i.ravel()[t]); b = np.vstack([u[e[:, 0]], u[e].mean(1)]) / 1e4; b = b[(b[:, 1] > s.h["cintura"]) & (abs(b[:, 0]) > 0.12)]; r, _ = s.manga(b); k = (r < 0.3) & (r > np.median(r[(r > 0.05) & (r < 0.3)]) - 0.016); b, r = b[k], r[k]
            a = s._giro_brazo(b); g = np.linspace(-np.pi, np.pi, 49); d = lambda v: abs((a - v + np.pi) % (2 * np.pi) - np.pi); s._bb = g, np.array([np.median(r[np.argsort(d(v))[:4]]) for v in g])
        return np.interp(s._giro_brazo(X), *s._bb)

    def _entrepierna(s):
        """La altura más baja en la que la piel cruza el centro del cuerpo."""
        return s.H["muslo_i"][1] - 0.166                                            # los muslos se tocan: se cuenta desde la cadera

    def _tabla(s, P, y0, y1, lado=0, paso=0.005):
        R, C = [], []
        for y in np.arange(y0, y1, paso):
            g = 0.007
            while True:
                q = P[abs(P[:, 1] - y) < g][:, [0, 2]]
                if len(q) > 24: break
                g += 0.004
            c = np.array([(q[:, 0].min() + q[:, 0].max()) / 2 if lado else 0.0, (q[:, 1].min() + q[:, 1].max()) / 2]); C.append(c); R.append(_hull_polar(q, c))
        C, R = np.array(C), np.array(R)
        return Tabla(y0, paso, gaussian_filter1d(R, 2.0, axis=0, mode="nearest"), gaussian_filter1d(C, 3.0, axis=0, mode="nearest"))

    def piel(s, X, cual="todo", k=5):
        """Distancia a la piel (negativa adentro), pareja: promedia los puntos más cercanos."""
        kd, ix = dict(todo=(s.k, s.i), torso=(s.kT, s.iT), brazo=(s.kA, s.iA))[cual]; d, i = kd.query(X, k, workers=-1); i = ix[i]; w = 1 / (d + 2e-3); w /= w.sum(1, keepdims=True)
        v = X[:, None] - s.P[i]; e = (v * s.N[i]).sum(-1); return (e * w).sum(1) * 0.5 + np.sign((e * w).sum(1)) * d[:, 0] * 0.5

    def manga(s, X):
        """Avance a lo largo del brazo (metros desde el hombro; después del codo sigue por el antebrazo) y qué tan lejos queda de su eje."""
        q = np.c_[abs(X[:, 0]), X[:, 1:]]; A, B, C = s.H["brazo_i"], s.H["antebrazo_i"], s.H["mano_i"]; L = np.linalg.norm(B - A); u, v = (B - A) / L, (C - B) / np.linalg.norm(C - B)
        ta = (q - A) @ u; tb = L + (q - B) @ v; cod = (q - B) @ (u + v) > 0; t = np.where(cod, tb, ta); e = np.where(cod[:, None], B + (tb - L)[:, None] * v, A + ta[:, None] * u); return t, np.linalg.norm(q - e, axis=1)

    @property
    def largo_brazo(s):
        return float(np.linalg.norm(s.H["antebrazo_i"] - s.H["brazo_i"]) + np.linalg.norm(s.H["mano_i"] - s.H["antebrazo_i"]))

    def pesos(s, X, k=8):
        """Cuánto sigue cada punto a cada hueso: lo que siga la piel de junto."""
        d, i = s.k.query(X, k, workers=-1); w = 1 / (d + 4e-3) ** 2; w /= w.sum(1, keepdims=True); return (s.W[i] * w[..., None]).sum(1)
