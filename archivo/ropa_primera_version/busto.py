#!/usr/bin/env python3
# RLR · Isla La Encantada — Ricardo López Reyero
# El busto de sastre de la tienda: la forma de tela, sin cabeza, sin brazos y sin piernas, que va por dentro de lo que se exhibe en los pedestales.
# Es un volumen liso, 9 mm más chico que el cuerpo, tapado arriba y abajo. Sale web/mundo/ropa/<sexo>/busto.glb (lo usa web/mundo/js/objetos/tienda_piezas.js)
#   python3 herramientas/ropa/busto.py
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter
from skimage.measure import marching_cubes

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "estudio")]
from corte import Malla3, alisa, normales, suelda

_RLR = "Ricardo López Reyero"


def hace(s):
    from cose import SAL, escribe, menos
    M = Malla3(s); c, h = M.c, M.c.h; a = 0.008; y0, y1 = h["entrepierna"] + 0.035, h["cuello"] + 0.035
    x, y, z = np.arange(-0.30, 0.3001, a), np.arange(y0 - 0.06, y1 + 0.06, a), np.arange(-0.22, 0.26, a); X = np.stack(np.meshgrid(x, y, z, indexing="ij"), -1).reshape(-1, 3)
    d = c.piel(X, "todo", 4) + 0.009; t = c.manga(X)[0]; d = np.maximum(d, np.where(M.es_manga(X), t + 0.012, -1)); d = np.maximum(d, np.maximum(y0 - X[:, 1], X[:, 1] - y1)).reshape(len(x), len(y), len(z)); d = gaussian_filter(np.clip(d, -0.05, 0.05), 1.9)
    p, t, _, _ = marching_cubes(d, 0.001, spacing=(a,) * 3); p, t = suelda(p + [x[0], y[0], z[0]], t); p = alisa(p, t, 10); q, tt = menos(p, t, 900, 0.006); n = normales(q, tt); um = np.c_[q[:, 0], q[:, 1]]
    kb = escribe(SAL / s / "busto.glb", {"busto": dict(p=q, t=tt, n=n, uv=um, um=um, c=np.tile(np.array([255, 0, 0, 0], np.uint8), (len(q), 1)), J=np.zeros((len(q), 4), np.uint8), w=np.tile(np.array([255, 0, 0, 0], np.uint8), (len(q), 1)))}); print(s, "busto", len(tt), "triángulos", kb, "KB", q.min(0).round(3), q.max(0).round(3))


if __name__ == "__main__":
    for s in "fm": hace(s)
