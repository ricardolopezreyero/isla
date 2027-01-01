#!/usr/bin/env python3
# RLR · Isla La Encantada — Ricardo López Reyero
# La piel que la ropa deja ver: hombros, piernas, abdomen y pies, hechos aquí con las medidas del cuerpo (no es copia de ninguna malla).
# Donde siempre hay tela no hay piel: esa parte no existe. Sale web/mundo/ropa/<sexo>/piel.glb, y `tapa` dice qué vértices cubre cada prenda.
#   python3 herramientas/ropa/maniqui.py
import base64, sys
from pathlib import Path

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "estudio")]
import borda as B
import glb
from corte import Malla3, alisa, corta, limpia, normales, orilla, suave, suelda, usa, vecinos

_RLR = "Ricardo López Reyero"


def siempre_con_tela(M, q):
    """Positivo donde toda prenda de la tienda cubre (con margen): ahí no se hace piel."""
    h, H = M.c.h, M.c.H; x, y, z = abs(q[:, 0]), q[:, 1], q[:, 2]; u = np.clip((x - 0.022) / 0.145, 0, 1); f = suave(-0.05, 0.05, z - H["muslo_i"][2])
    abajo = np.minimum(y - (h["entrepierna"] - 0.010 + 0.175 * (u ** 1.0 * f + u ** 1.7 * (1 - f))), h["cadera"] - (0.045 if M.sexo == "f" else 0.02) - y); abajo = np.minimum(abajo, 0.125 - x)
    if M.sexo == "m": return np.minimum(y - (h["entrepierna"] - 0.05), h["cadera"] - 0.03 - y)
    yb = h["axila"] - 0.072; arriba = np.minimum(1 - np.hypot((x - 0.066) / 0.047, (y - yb) / 0.040), 1) * 0.03; arriba = np.minimum(arriba, z - 0.02); return np.maximum(abajo, arriba)


def pies(M):
    """Los pies, con una rejilla más fina para que salgan los dedos."""
    c = M.c; a = 0.0025; h = c.H["pie_i"]; x, y, z = np.arange(h[0] - 0.07, h[0] + 0.095, a), np.arange(-0.01, 0.145, a), np.arange(-0.14, 0.20, a); X = np.stack(np.meshgrid(x, y, z, indexing="ij"), -1).reshape(-1, 3); d = c.piel(X, "todo", 4).reshape(len(x), len(y), len(z)); p, t, _, _ = marching_cubes(gaussian_filter(d, 0.8), 0.0, spacing=(a,) * 3); p += [x[0], y[0], z[0]]; p, t = suelda(p, t); p = alisa(p, t, 3); p, t = corta(p, t, 0.125 - p[:, 1]); p, t = limpia(p, t, 0.0006)
    return np.vstack([p, p * [-1, 1, 1]]), np.vstack([t, t[:, ::-1] + len(p)])


def horma(M, tipo):
    """Un par de zapatos (o calcetines) alrededor del pie: la parte de arriba, cortada según el tipo, y su suela hasta el piso."""
    from cose import doblez, menos, sin_dobleces
    c = M.c; a = 0.0025; h, pu = c.H["pie_i"], c.H["punta_i"]; x, y, z = np.arange(h[0] - 0.085, h[0] + 0.11, a), np.arange(-0.010, 0.245, a), np.arange(-0.16, 0.22, a); X = np.stack(np.meshgrid(x, y, z, indexing="ij"), -1); d = c.piel(X.reshape(-1, 3), "todo", 4).reshape(X.shape[:3]); e = np.array([pu[0] - h[0], pu[2] - h[2]]); e /= np.linalg.norm(e)
    largo = lambda q: (q[:, 0] - h[0]) * e[0] + (q[:, 2] - h[2]) * e[1]; lado = lambda q: (q[:, 0] - h[0]) * e[1] - (q[:, 2] - h[2]) * e[0]; W = largo(X.reshape(-1, 3)).reshape(d.shape); dentro = (d < 0) & (X[..., 1] < 0.0675); w0, w1 = W[dentro].min(), W[dentro].max()      # talón y punta
    if tipo != "sandalia":                                                                                # la punta es de una pieza: se rellena entre dedo y dedo (se infla 34 mm y se vuelve a desinflar)
        m = np.pad(d < 0, 22); k = distance_transform_edt(~m) < 0.034 / a; k = (gaussian_filter(0.034 / a - distance_transform_edt(k), 2.5) * a)[22:-22, 22:-22, 22:-22]; d = d + (k - 0.0012 - d) * suave(0.48, 0.64, (W - w0) / (w1 - w0))
    malla = lambda F: (lambda p, t: suelda(p + [x[0], y[0], z[0]], t))(*marching_cubes(F, 0.0, spacing=(a,) * 3)[:2]); gordo = gaussian_filter(d, 3.2 if tipo != "calcetin" else 1.6)                                                    # los dedos quedan juntos, como dentro de un zapato
    p, t = malla(np.minimum(gordo, gaussian_filter(d, 1.0) + 0.0005) - (0.0036 if tipo != "calcetin" else 0.0026)); p = alisa(p, t, 8); s = lambda q: (largo(q) - w0) / (w1 - w0); R = []
    arriba = dict(balerina=(0.74, 0.073, 0.054), mocasin=(0.56, 0.084, 0.068), alpargata=(0.60, 0.076, 0.060), zapato=(0.44, 0.090, 0.074)).get(tipo)
    if arriba: v, tal, med = arriba; g = lambda q: np.where(s(q) > v - 0.10, 0.02 + 0 * s(q), 0) * 0 + (med + (tal - med) * suave(0.34, 0.06, s(q)) + 0.16 * suave(v - 0.13, v + 0.05, s(q) + 0.35 * np.minimum(0, 0) )) - q[:, 1]; p, t = corta(p, t, g(p)); p, t = corta(p, t, p[:, 1] - 0.018)
    elif tipo == "sandalia": p, t = corta(p, t, np.maximum(0.072 - abs(s(p) - 0.79), 0.066 - abs(s(p) - 0.47)) * 0.25); p, t = corta(p, t, p[:, 1] - 0.018)
    else: p, t = corta(p, t, 0.222 - p[:, 1])
    if tipo != "calcetin" and arriba: p, t = corta(p, t, 0.152 - p[:, 1])
    p, t = limpia(p, t, 0.0006); p = alisa(p, t, 3); p, t = sin_dobleces(p, t); p, t = menos(p, t, 1300, 0.004); n = normales(p, t); R.append((p, t, B.TELA)); q, tt, _ = doblez(p, t, n, 0.008, 0.0024); R.append((q, tt, B.VIVO if tipo != "calcetin" else B.TELA))
    if tipo != "calcetin":
        pla = gaussian_filter(np.where(X[..., 1] < 0.0575, d, 9).min(1), 2.0) - (0.0055 if tipo != "sandalia" else 0.007); al = 0.023 if tipo != "sandalia" else 0.019; F = np.maximum(np.broadcast_to(pla[:, None, :], d.shape), np.maximum(-X[..., 1], X[..., 1] - al)); q, tt = malla(gaussian_filter(F, 0.7)); q = alisa(q, tt, 4); q, tt = menos(q, tt, 700, 0.006); R.append((q, tt, B.PIEL))
    if tipo == "zapato":                                                                                  # agujetas: cuatro cruces sobre el empeine
        kd = cKDTree(p); pu_ = lambda u, v: p[np.argmin(abs(s(p) - u) * 0.3 + abs(lado(p) - v) - 0.15 * p[:, 1])] + n[np.argmin(abs(s(p) - u) * 0.3 + abs(lado(p) - v) - 0.15 * p[:, 1])] * 0.0016
        for u in (0.47, 0.52, 0.57): A_, C_ = pu_(u, -0.014), pu_(u, 0.014); m = pu_(u, 0.0) + [0, 0.001, 0]; R.append((*B.tubo(np.array([A_, (A_ + m) / 2 + [0, .001, 0], m, (C_ + m) / 2 + [0, .001, 0], C_]), 0.0016, 5, False), B.VIVO))
    if tipo == "mocasin": b = (abs(s(p) - 0.60) < 0.045) & (p[:, 1] > 0.0375); q, tt = usa(p + n * 0.0016, t[b[t].all(1)]); R.append((q, tt, B.VIVO))
    L = []
    for q, tt, sl in R: L += [(q, tt, sl), (q * [-1, 1, 1], tt[:, ::-1], sl)]
    return L


def hace(s):
    from cose import cuatro, escribe, menos, sombra, SAL
    M = Malla3(s); c, h = M.c, M.c.h; p, t = M.superficie(M.D); p = alisa(p, t, 4)
    A = vecinos(len(p), t)
    for _ in range(2):                                                                    # de vuelta a la medida exacta: alisar la encoge un milímetro donde es redonda
        e = np.clip(-c.piel(p), 0, 0.0016); e[c.k.query(p)[0] > 0.012] = 0
        for _ in range(12): e = 0.5 * e + 0.5 * (A @ e)
        p = p + normales(p, t) * e[:, None] * 0.8
    a = np.load(Path(B.__file__).resolve().parents[1] / f".cache/ropa/base_{s}.npz"); v = a["piel_p"][np.unique(a["ver_piel"])]; tt, _ = c.manga(v); b = M.es_manga(v); T0 = float(np.percentile(tt[b], 0.5))      # dónde empieza el brazo que ya trae el cuerpo
    p, t = corta(p, t, np.where(M.es_manga(p), c.borde_brazo(p) + 0.022 - c.manga(p)[0], 0.05)); p, t = corta(p, t, h["cuello"] + 0.06 - p[:, 1]); p, t = corta(p, t, np.where(M.es_manga(p), 0.05, c.borde_cara(p) + 0.016 - p[:, 1])); p, t = corta(p, t, p[:, 1] - 0.118); p, t = corta(p, t, -siempre_con_tela(M, p)); p, t = limpia(p, t)
    n = normales(p, t); bajo = suave(0.02, 0.0, c.k.query(p)[0] * 0) * 0; tt, _ = c.manga(p); p = p - n * (0.0002 + 0.0014 * (suave(0.002, 0.020, tt - c.borde_brazo(p)) * M.es_manga(p) + 1.2 * suave(-0.004, 0.010, p[:, 1] - c.borde_cara(p)) * ~M.es_manga(p)))[:, None]
    f, ft = pies(M); mallas = {}
    for nom, k, kf in (("alta", 9000, 6000), ("baja", 2000, 1100)):
        q, qt = menos(p, t, k, 0.0012 if nom == 'alta' else 0.004); g, gt = menos(f, ft, kf, 0.003); nn = np.vstack([normales(p, t)[cKDTree(p).query(q)[1]], normales(f, ft)[cKDTree(f).query(g)[1]]]); P = np.vstack([q, g]); T = np.vstack([qt, gt + len(q)])
        pat = B.Patron(M, dict(manga=1, pierna=1, tiro=0.0), P); z = pat.piezas(P); u = np.c_[pat.medidas(P, z)]; J, w = cuatro(c.pesos(P)); ao = sombra(P, nn, [(P, T)]); ao = ao + (1 - ao) * suave(-0.10, -0.02, c.manga(P)[0] - c.borde_brazo(P)) * M.es_manga(P)
        # rojo: qué tanto sigue el tono del cuello (0 pegado a él, 1 ya es piel del cuerpo); verde y azul, el tono: rodillas, talones y dedos, un poco más rojos; plantas, más claras
        ro = np.exp(-(((P[:, 1] - h["rodilla"] - 0.01) / 0.035) ** 2)) * (P[:, 2] > c.H["pierna_i"][2]); ta = suave(0.06, 0.01, P[:, 1]); to = np.stack([1 + 0 * ro, 1 - 0.07 * ro - 0.06 * ta, 1 - 0.08 * ro - 0.06 * ta], 1)
        mallas[nom] = dict(p=P, t=T, n=nn, uv=u / 1.6, um=u, c=np.c_[(1 - suave(0.11, 0.0, c.borde_cara(P) - P[:, 1]) * suave(0.20, 0.13, abs(P[:, 0]))) * 255, np.clip(to[:, 1:], 0, 1) * 255, np.clip(0.35 + 0.65 * ao, 0, 1) * 255].astype(np.uint8), J=J, w=w)
    kb = escribe(SAL / s / "piel.glb", mallas, None, {"brazo": round(T0, 4)}); print(s, "piel", kb // 1024, "KB", {k: len(m["t"]) for k, m in mallas.items()}, "brazo desde", round(T0, 3))


def abre(s):
    """Los puntos de la piel completa y de la ligera, tal como quedaron guardados."""
    from cose import SAL
    j, D = glb.abre(SAL / s / "piel.glb")[:2]; R = []
    for m in j["meshes"]: q = m["primitives"][0]; R += [glb.lee(j, D, q["attributes"]["POSITION"]).astype(float), glb.lee(j, D, q["indices"]).reshape(-1, 3).astype(int), glb.lee(j, D, q["attributes"]["NORMAL"]).astype(float)]
    return R


def tapa(M, cu, telas, D):
    """Qué vértices de la piel quedan cubiertos por la prenda, en bits (completa y ligera)."""
    from cose import menos
    import bpy  # trae mathutils
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    L = []; P, T, k, b = [], [], 0, []
    for c in telas: q, t = menos(c["p"], c["t"], 9000, 0.002); P.append(q); T.append(t + k); k += len(q); b.append(c["p"][np.unique(orilla(c["t"]))])
    arb = BVHTree.FromPolygons(np.vstack(P).tolist(), np.vstack(T).tolist()); kb = cKDTree(np.vstack(b))
    o, h = (0.006, 0.008) if all(c.get("r", {}).get("pegada") for c in telas) else (0.012, 0.014)      # bajo lo que va pegado, la piel se acaba casi en la orilla: así no se asoma al caminar
    for i in (0, 3):
        p, n = cu[i], cu[i + 2]; d = kb.query(p)[0]; s = np.zeros(len(p), bool)
        for v in np.flatnonzero(d > o): r = arb.ray_cast(Vector(p[v] - n[v] * 0.003), Vector(n[v]), 0.35)[3]; s[v] = r is not None and d[v] > h + 1.1 * max(0, r - 0.006)
        fa = [c["r"] for c in telas if c.get("r", {}).get("falda")]
        if fa: a, b_ = max(r["bajo"] for r in fa) + 0.06, max(min(r.get("arriba") or 9, M.c.h["cintura"]) for r in fa); s |= (p[:, 1] > a) & (p[:, 1] < b_ - 0.03) & (d > 0.045) & ~M.es_manga(p)      # bajo la falda la pierna no se dibuja, salvo cerca de la bastilla: al caminar no la atraviesa
        L.append(base64.b64encode(np.packbits(s, bitorder="little").tobytes()).decode())
    return L


if __name__ == "__main__":
    for s in (sys.argv[1:] or "fm"): hace(s)
