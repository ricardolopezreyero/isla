#!/usr/bin/env python3
# RLR · Isla La Encantada — Ricardo López Reyero
# La fábrica de ropa: corta, arruga, borda y guarda cada prenda de prendas.py en web/mundo/ropa/<sexo>/<corte>.glb
# (la completa, la ligera para cuando hay mucha gente, su relieve y qué partes del cuerpo tapa).
#   python3 herramientas/ropa/cose.py                  todas las que falten
#   python3 herramientas/ropa/cose.py vestido_lino     sólo ésas (de mujer y de hombre)
#   python3 herramientas/ropa/cose.py --otra_vez       todas, aunque ya estén
#   necesita: pip install numpy scipy scikit-image pillow meshoptimizer, y las medidas del cuerpo en herramientas/.cache/ropa (las saca mide.py)
import io, json, struct, sys, time, zlib
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter, median_filter
from scipy.spatial import cKDTree

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "estudio")]
import borda as B
import glb
import meshoptimizer as mo
from corte import Malla3, alisa, campo, corta_todo, limpia, normales, orilla, suave, usa, vecinos

_RLR = "Ricardo López Reyero"
RAIZ = Path(__file__).resolve().parents[2]
SAL = RAIZ / "web/mundo/ropa"
HUESOS = None


def menos(p, t, n, error=0.004):
    """La misma forma con a lo más n triángulos."""
    if len(t) <= n: return p, t
    d = np.zeros(len(t) * 3, np.uint32); k = mo.simplify(d, t.astype(np.uint32).ravel(), p.astype(np.float32), target_index_count=int(n) * 3, target_error=error); return usa(p, d[:k].reshape(-1, 3).astype(int))


def derecha(p, t, g, kd, veces=12):
    """Los triangulitos que al simplificar quedaron al revés (se verían como agujeros) se enderezan: sus puntos se acomodan entre sus vecinos."""
    A = vecinos(len(p), t); e = orilla(t); o = np.zeros(len(p), bool); o[e] = True; Bo = {}
    for a, b in e: Bo.setdefault(int(a), []).append(int(b)); Bo.setdefault(int(b), []).append(int(a))
    for _ in range(veces):
        n = g[kd.query(p)[1]]; f = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); m = (f * n[t].sum(1)).sum(1) < 0.15 * np.linalg.norm(f, axis=1)
        if not m.any(): break
        v = np.unique(t[m]); q = A @ p; q[o] = p[o]
        for k in v[o[v]]: q[k] = p[Bo[int(k)]].mean(0)
        p = p.copy(); p[v] += 0.6 * (q[v] - p[v])
    return p


def capa(M, r, azar):
    """Una tela de la prenda, fina y ya arrugada. Devuelve (p, t, patrón)."""
    F = campo(M, r); p, t = M.superficie(F); p = alisa(p, t, r.get("alisa", 6)); p, t = corta_todo(M, r, p, t); p = alisa(p, t, 3); p = infla(M, r, p); P = B.Patron(M, r, p); k = P.piezas(p); u, v = P.medidas(p, k); L = B.pliegues(P, r, azar)
    for q in r.get("mas_pliegues", ()): L.append((q[0], q[1], q[2], np.radians(q[3]), *q[4:]))
    d = B.arruga(k, u, v, L, M.c.h); b = p[np.unique(orilla(t))]; db = cKDTree(b).query(p)[0] if len(b) else np.full(len(p), 1.0); d *= 0.35 + 0.65 * suave(0.0, 0.03, db); p = p + normales(p, t) * d[:, None]; p = alisa(p, t, 1)
    A = vecinos(len(p), t)
    for _ in range(2):                                                                    # nunca se mete en la piel; lo que se empuja, se empuja parejo para que no queden bolitas
        e = M.c.piel(p); f = np.clip(r.get("minimo", 0.0022) - e, 0, 0.012); f[e > 0.05] = 0
        for _ in range(14): f = np.maximum(f * 0.5, 0) + 0.5 * (A @ f)
        p = p + normales(p, t) * (f * 1.25)[:, None]
    p = alisa(p, t, 4 if r.get("pegada") else 1)
    return *sin_dobleces(p, t), P


def infla(M, r, p):
    """Las faldas de baile son más anchas que la rejilla del cuerpo: se cortan angostas y aquí se abren. `infla`: [(metros abajo de la cadera, cuánto más)…]"""
    if not r.get("infla"): return p
    b = np.maximum(0, M.c.h["cadera"] - p[:, 1]); z = M.c.torso.centro(M.c.h["cadera"])[1]; d = np.c_[p[:, 0], p[:, 2] - z]; l = np.linalg.norm(d, axis=1) + 1e-9; k = np.interp(b, *zip(*r["infla"])) / l; q = p.copy(); q[:, 0] += d[:, 0] * k; q[:, 2] += d[:, 1] * k; return q


def sin_dobleces(p, t, veces=6):
    """Quita de la orilla los triangulitos que el corte dejó doblados hacia atrás."""
    A = vecinos(len(p), t); g = normales(p, t)
    for _ in range(6): g = g + A @ g; g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9
    for _ in range(veces):
        f = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); mal = (f * g[t].sum(1)).sum(1) < 0.3 * np.linalg.norm(f, axis=1); o = np.zeros(len(p), bool); o[orilla(t)] = True; mal &= o[t].sum(1) >= 2
        if not mal.any(): break
        t = t[~mal]
    return limpia(*usa(p, t), 0.0003)


def doblez(p, t, n, hondo=0.010, grueso=0.0022):
    """La orilla de la tela se dobla hacia adentro: de canto se ve gruesa, no de papel."""
    e = orilla(t)
    if not len(e): return np.zeros((0, 3)), np.zeros((0, 3), int), np.zeros(0, int)
    v = np.unique(e); ix = {int(a): i for i, a in enumerate(v)}; s = np.zeros_like(p); np.add.at(s, e[:, 0], p[e[:, 1]] - p[e[:, 0]]); np.add.at(s, e[:, 1], p[e[:, 1]] - p[e[:, 0]])
    d = np.cross(n[v], s[v]); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9                                            # hacia adentro de la tela: a la izquierda de la orilla
    ve = {}
    for a, b in e: ve.setdefault(ix[int(a)], []).append(ix[int(b)]); ve.setdefault(ix[int(b)], []).append(ix[int(a)])
    for _ in range(4): d = d + np.array([d[ve[i]].mean(0) for i in range(len(v))]); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9      # dobla parejo a todo lo largo
    b = p[v] - n[v] * grueso + d * hondo; k = cKDTree(p).query(b)[1]; b = b - n[k] * np.maximum(0, ((b - p[k]) * n[k]).sum(1) + grueso * 0.7)[:, None]                       # en una punta (un escote en V) el doblez no se asoma por el frente
    q = np.vstack([p[v], p[v] - n[v] * grueso + d * 0.0006, b]); m = len(v); T = []
    for a, b in e:
        a, b = ix[int(a)], ix[int(b)]; T += [[b, a, a + m], [b, a + m, b + m], [b + m, a + m, a + 2 * m], [b + m, a + 2 * m, b + 2 * m]]
    return q, np.array(T), np.tile(v, 3)


class Atlas:
    """Acomoda las piezas de patrón en una hoja cuadrada, todas a la misma escala."""
    def __init__(s, cajas, lado=1024, aire=5):
        o = sorted(cajas, key=lambda c: -(c[2][1] - c[1][1])); esc = lado / 0.6; s.lado = lado
        while True:
            x, y, alto, s.en, cabe = aire, aire + 8, 0, {}, True                            # los primeros renglones son lisos: ahí van botones y cuellos
            for cl, a, b in o:
                w, h = (b[0] - a[0]) * esc + aire * 2, (b[1] - a[1]) * esc + aire * 2
                if x + w > lado: x, y, alto = aire, y + alto, 0
                if y + h > lado or x + w > lado: cabe = False; break
                s.en[cl] = (x + aire, y + aire, a); x += w; alto = max(alto, h)
            if cabe: break
            esc *= 0.985
        s.esc = esc

    def uv(s, cl, u, v): x, y, a = s.en[cl]; return np.c_[x + (u - a[0]) * s.esc, y + (v - a[1]) * s.esc] / s.lado


def hornea(A, piezas):
    """El relieve de la tela fina sobre la ligera: rojo y verde, hacia dónde mira; azul, sombra de costuras (arriba de .5 es el segundo color)."""
    N = A.lado; im = np.zeros((N, N, 3)); im[..., :2] = 0.5; im[..., 2] = 0.328; H = np.zeros((N, N)); lleno = np.zeros((N, N), bool); G = np.zeros((N, N, 2)); So = np.zeros((N, N)); Sl = np.zeros((N, N), int); Hi = np.zeros((N, N))
    for cl, pz in piezas.items():
        p, t, n, uv, um = pz["p"], pz["t"], pz["n"], pz["uv"] * N, pz["um"]; X, I, W = [], [], []
        for i, tri in enumerate(t):
            q = uv[tri]; a, b = np.floor(q.min(0) - 1.5).astype(int), np.ceil(q.max(0) + 1.5).astype(int); gx, gy = np.meshgrid(np.arange(a[0], b[0] + 1), np.arange(a[1], b[1] + 1)); c = np.c_[gx.ravel(), gy.ravel()] + 0.5; e0, e1 = q[1] - q[0], q[2] - q[0]; den = e0[0] * e1[1] - e0[1] * e1[0]
            if abs(den) < 1e-9: continue
            d = c - q[0]; w1 = (d[:, 0] * e1[1] - d[:, 1] * e1[0]) / den; w2 = (e0[0] * d[:, 1] - e0[1] * d[:, 0]) / den; w = np.c_[1 - w1 - w2, w1, w2]; k = w.min(1) > -0.03; X.append(c[k].astype(int)); I.append(np.full(k.sum(), i)); W.append(w[k])
        X, I, W = np.vstack(X), np.concatenate(I), np.vstack(W); k = (X >= 0).all(1) & (X < N).all(1); X, I, W = X[k], I[k], W[k]; T = t[I]; P = (p[T] * W[..., None]).sum(1); Nb = (n[T] * W[..., None]).sum(1); Nb /= np.linalg.norm(Nb, axis=1, keepdims=True); U = (um[T] * W[..., None]).sum(1)
        d, j = pz["kd"].query(P, 4, workers=-1); w = 1 / (d + 1e-3); Nf = (pz["nf"][j] * w[..., None]).sum(1); Nf /= np.linalg.norm(Nf, axis=1, keepdims=True) + 1e-9
        e0, e1 = p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]; u0, u1 = um[t[:, 1]] - um[t[:, 0]], um[t[:, 2]] - um[t[:, 0]]; den = u0[:, 0] * u1[:, 1] - u0[:, 1] * u1[:, 0]; den = np.where(abs(den) < 1e-12, 1e-12, den)[:, None]; Tu, Tv = (e0 * u1[:, 1:] - e1 * u0[:, 1:]) / den, (e1 * u0[:, :1] - e0 * u1[:, :1]) / den
        Tu, Tv = Tu[I], Tv[I]; Tu = Tu - Nb * (Tu * Nb).sum(1, keepdims=True); Tv = Tv - Nb * (Tv * Nb).sum(1, keepdims=True); Tu /= np.linalg.norm(Tu, axis=1, keepdims=True) + 1e-9; Tv /= np.linalg.norm(Tv, axis=1, keepdims=True) + 1e-9
        y, x = X[:, 1], X[:, 0]; G[y, x] = np.c_[(Nf * Tu).sum(1), (Nf * Tv).sum(1)]; db = pz["kb"].query(P)[0] if pz["kb"] is not None else np.full(len(P), 1.0); h, s, q, hi = B.dibuja(pz["trazos"], np.full(len(P), cl[1]), U[:, 0], U[:, 1], db, pz["r"].get("fino", 0.0011 * min(1, pz["r"].get("suelta", 0.7))), pz["P"], pz["r"].get("hilo", 1.0)); H[y, x] = h; Hi[y, x] = hi; So[y, x] = s; Sl[y, x] = np.where(q == B.VIVO, 1, 0); lleno[y, x] = True
    j = distance_transform_edt(~lleno, return_distances=False, return_indices=True); cerca = distance_transform_edt(~lleno) < 6; Hf = H[tuple(j)]; gx, gy = np.gradient(Hf, axis=1) * A.esc, np.gradient(Hf, axis=0) * A.esc; G = G[tuple(j)]; G2 = np.stack([median_filter(G[..., k], 7) for k in (0, 1)], -1); G = np.where((abs(G - G2).max(-1) > 0.22)[..., None], G2, G); cav = gaussian_filter(Hf, 2.0) - Hf
    nx, ny = np.clip(G[..., 0] - gx, -0.95, 0.95), np.clip(G[..., 1] - gy, -0.95, 0.95); z = np.clip(1 - So[tuple(j)] * 0.55 - np.clip(cav / 0.0012, 0, 1) * 0.3, 0, 1); im[..., 0], im[..., 1] = nx * 0.5 + 0.5, ny * 0.5 + 0.5; im[..., 2] = (z * 0.82 + 0.18 * Hi[tuple(j)]) * 0.40 + 0.6 * Sl[tuple(j)]; im[~cerca] = im[:8] = (0.5, 0.5, 0.328)                       # azul: de 0 a .82, sombra; de ahí a 1, el hilo de las puntadas
    return (np.clip(im, 0, 1) * 255 + 0.5).astype(np.uint8)


def sombra(p, n, mallas, rayos=40):
    """Cuánto cielo ve cada punto entre la prenda y el cuerpo."""
    import bpy  # trae mathutils
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    P, T, k = [], [], 0
    for q, t in mallas: P.append(q); T.append(t + k); k += len(q)
    b = BVHTree.FromPolygons(np.vstack(P).tolist(), np.vstack(T).tolist()); g = np.random.default_rng(3); D = g.normal(size=(rayos, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); s = np.zeros(len(p))
    for i in range(len(p)):
        d = D + n[i] * 1.02; d /= np.linalg.norm(d, axis=1, keepdims=True); o = Vector(p[i] + n[i] * 0.004); s[i] = sum(1 - (1 if (h := b.ray_cast(o, Vector(x), 0.30)[3]) is None else h / 0.30) for x in d.tolist()) / rayos
    return 1 - s


def pesos(M, p, r):
    """A qué hueso sigue cada punto. La falda reparte entre las dos piernas para no partirse al caminar."""
    W = M.c.pesos(p); H = M.c.huesos; i = {h: H.index(h) for h in ("pelvis", "muslo_i", "muslo_d", "pierna_i", "pierna_d")}
    if r.get("falda"):
        h = M.c.h; yc = h["cadera"]; a = suave(-0.050, 0.050, p[:, 0]); baja = suave(yc + 0.03, yc - 0.17, p[:, 1]) * 0.97; q = suave(yc + 0.05, yc - 0.03, p[:, 1]); ro = 0.72 * suave(h["rodilla"] + 0.05, h["rodilla"] - 0.20, p[:, 1]); V = np.zeros_like(W); V[:, i["pelvis"]] = 1 - baja
        for s, m in (("i", a), ("d", 1 - a)): V[:, i["muslo_" + s]] = baja * m * (1 - ro); V[:, i["pierna_" + s]] = baja * m * ro
        W = W * (1 - q)[:, None] + V * q[:, None]
    elif r.get("pegada"):                                                                  # entre las piernas la tela es una sola: la mitad se queda con la cadera y la otra se reparte parejo
        h = M.c.h; q = suave(0.036, 0.006, abs(p[:, 0])) * suave(h["entrepierna"] + 0.075, h["entrepierna"] + 0.010, p[:, 1]) * suave(h["entrepierna"] - 0.07, h["entrepierna"] - 0.03, p[:, 1]); a = suave(-0.055, 0.055, p[:, 0]); V = np.zeros_like(W); V[:, i["pelvis"]] = 0.56; V[:, i["muslo_i"]] = 0.44 * a; V[:, i["muslo_d"]] = 0.44 * (1 - a); W = W * (1 - q)[:, None] + V * q[:, None]
    if not r.get("manga"): W[:, M.c.es_brazo] *= (0.35 + 0.65 * suave(0.014, 0.006, abs(M.c.piel(p))))[:, None]; W /= W.sum(1, keepdims=True)      # lo que va pegado (un tirante) se mueve igual que la piel
    return W


def cuatro(W):
    j = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, j, 1); w /= w.sum(1, keepdims=True); k = np.round(w * 255).astype(int); k[:, 0] += 255 - k.sum(1); j[k == 0] = 0; return j.astype(np.uint8), k.astype(np.uint8)


def calza_pie(M, p, t, n):
    """Los metros de tela de un calcetín o un zapato: a lo largo, de la pierna a la punta dando vuelta en el tobillo; a lo ancho, alrededor del pie. La costura cae en la planta y el talón."""
    hx, _, hz = M.c.H["pie_i"]; yo, zo, V = 0.13, hz + 0.06, 0.24; x, dy, dz = np.abs(p[:, 0]) - hx, p[:, 1] - yo, p[:, 2] - zo; an = np.clip(np.arctan2(-dy, -dz), 0, np.pi / 2); pierna, punta = (dy > 0) & (dz < 0), (dz > 0) & (dy < 0)
    v = np.where(pierna, yo + dy, np.where(punta, yo - 0.075 * np.pi / 2 - dz, yo - 0.075 * an)); r = np.where(pierna, -dz, np.where(punta, -dy, np.hypot(dy, dz))); u = np.arctan2(x, np.interp(v, [-0.14, -0.02, 0.13], [0.114, 0.085, 0.060]) - r) * V / (2 * np.pi)
    L = u[t]; da = (L.max(1) - L.min(1) > V / 2)[:, None] & (L < 0); k = np.unique(t[da]); nuevo = np.arange(len(p)); nuevo[k] = len(p) + np.arange(len(k)); t = np.where(da, nuevo[t], t); um = np.c_[u, v]
    return np.vstack([p, p[k]]), t, np.vstack([n, n[k]]), np.vstack([um, um[k] + [V, 0]])


def cose(M, D, lado=1024, tris=6500, tris_lig=1500):
    """De la receta a la prenda. D: {capas: [receta…], adornos: función(M, telas) → [(p, t, slot, suave?)]}."""
    azar = np.random.default_rng(zlib.crc32(D["id"].encode())); telas = []
    for r in D["capas"]:
        p, t, P = capa(M, r, azar); n = normales(p, t); g = n; A_ = vecinos(len(p), t)
        for _ in range(6): g = g + A_ @ g; g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9
        p = derecha(p, t, g, cKDTree(p), 20); n = normales(p, t); n = np.where(((n * g).sum(1) < 0.45)[:, None], g, n); telas.append(dict(r=r, p=p, t=t, n=n, g=g, P=P))          # g: hacia dónde mira la tela sin contar arruguitas
    if telas: M.pone(telas[-1])
    ad = D["adornos"](M, telas) if D.get("adornos") else []
    esconde(telas)                                                                                                                              # después de los adornos, que se cosen a las orillas de verdad
    area = [np.linalg.norm(np.cross(c["p"][c["t"][:, 1]] - c["p"][c["t"][:, 0]], c["p"][c["t"][:, 2]] - c["p"][c["t"][:, 0]]), axis=1).sum() for c in telas]; sal = {}; quedan = tris - min(tris * 0.45, sum(len(a[1]) for a in ad)); rec = telas[-1]["r"] if telas else {}
    def version(total, minimo=500, error=0.004):
        pz = {}
        for i, c in enumerate(telas):
            p, t = menos(c["p"], c["t"], max(minimo, total * area[i] / sum(area)), error); kd = cKDTree(c["p"]); p = derecha(p, t, c["g"], kd); n = c["g"][kd.query(p)[1]]; k = c["P"].piezas(p[t].mean(1)); b = c["p"][orilla(c["t"])]
            b = np.vstack([b[:, 0] * (1 - s) + b[:, 1] * s for s in (0, 0.5)]) if len(b) else b
            for j in np.unique(k): q, tt, nn, orig = usa(p, t[k == j], n, np.arange(len(p))); um = np.c_[c["P"].medidas(q, np.full(len(q), j))]; pz[(i, int(j))] = dict(p=q, t=tt, n=nn, um=um, kd=kd, nf=c["n"], kb=cKDTree(b) if len(b) else None, trazos=c["r"].get("trazos", []), r=c["r"], P=c["P"], entera=(p, t, n))
        return pz
    alta, baja, col = version(quedan), version(tris_lig), version(520, 90, 0.015); A = Atlas([(c, np.minimum(z["um"].min(0), baja[c]["um"].min(0) if c in baja else 9), np.maximum(z["um"].max(0), baja[c]["um"].max(0) if c in baja else -9)) for c, z in alta.items()], lado)
    for v in (alta, baja, col):
        for c in [c for c in v if c not in A.en]: del v[c]
        for c, z in v.items(): z["uv"] = A.uv(c, *z["um"].T)
    im = hornea(A, alta) if telas else None; solo = [(c["p"], c["t"]) for c in telas]; groso = [menos(*s, 2500) for s in solo]; cuerpo = D.get("maniqui")
    def junta(v, con, dobla=True, parte=4):
        L = []
        for c, z in v.items(): L.append((z["p"], z["t"], z["n"], z["uv"], z["um"], np.full(len(z["p"]), z["r"].get("slot", B.TELA)), z["r"]))
        for i in {c[0] for c in v} if dobla else ():                                                                                             # el doblez de la orilla, liso
            z = next(z for c, z in v.items() if c[0] == i); p, t, n = z["entera"]; q, tt, o = doblez(p, t, n, z["r"].get("dobla", 0.005 if z["r"].get("pegada") else 0.010), 0.0011 if z["r"].get("pegada") else 0.0022); 
            if len(tt): k = z["r"]; P = telas[i]["P"]; um = np.c_[P.medidas(q, P.piezas(q))]; nn = n[o].copy(); nn[len(o) // 3:] *= 0.2; L.append((q, tt, normales(q, tt) * 0.5 + nn * 0.5, np.full((len(q), 2), 3.5 / A.lado), um, np.full(len(q), k.get("slot", B.TELA)), k))
        antes = len(L)
        for a in ad if con else [(*(menos(a[0], a[1], max(24, len(a[1]) // parte), 0.02 if parte < 5 else 0.05)), *a[2:]) for a in ad if len(a[1]) > 90]:
            p, t, slot = a[:3]; n = normales(p, t); um = np.c_[p[:, 0] + p[:, 2], p[:, 1]]
            if not telas: p, t, n, um = calza_pie(M, p, t, n)
            L.append((p, t, n, np.full((len(p), 2), 3.5 / A.lado), um, np.full(len(p), slot), rec))
        nad = len(L) - antes                                                                                                                     # lo cosido encima no se hace sombra solo
        p = np.vstack([x[0] for x in L]); n = np.vstack([x[2] for x in L]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; k = np.r_[0, np.cumsum([len(x[0]) for x in L])]; t = np.vstack([x[1] + a for x, a in zip(L, k)]); W = np.vstack([pesos(M, x[0], x[6]) for x in L]); J, w = cuatro(W)
        ao = sombra(p, n, groso + ([cuerpo] if cuerpo else []) + ([(a[0], a[1]) for a in ad] if con else [])); na = k[-1] - sum(len(x[0]) for x in L[len(L) - nad:]) if nad else len(p); ao[na:] = np.maximum(ao[na:], 0.55); return dict(p=p, t=t, n=n, uv=np.vstack([x[3] for x in L]), um=np.vstack([x[4] for x in L]), c=np.c_[np.clip(ao, 0, 1) * 255, np.concatenate([x[5] for x in L]) * 40, np.zeros((len(p), 2))].astype(np.uint8), J=J, w=w)
    R = dict(alta=junta(alta, True), baja=junta(baja, False), percha=junta(col, False, False, 4 if telas else 11), im=im, esc=A.esc, telas=telas or [dict(p=np.vstack([a[0] for a in ad]), t=np.vstack([a[1] + k for a, k in zip(ad, np.r_[0, np.cumsum([len(a[0]) for a in ad])])]))])
    if telas: cuelga_en_gancho(M, R["percha"], D)
    return R


def esconde(telas, margen=0.045):
    """Lo que queda debajo de otra prenda no se dibuja: así la camisa nunca se asoma por el chaleco. Se deja una ceja en la orilla."""
    for i in range(len(telas) - 1):
        a = telas[i]; tapado = np.zeros(len(a["p"]), bool)
        for b in telas[i + 1:]:
            kd = cKDTree(b["p"]); d, k = kd.query(a["p"], distance_upper_bound=margen * 0.9); v = np.isfinite(d); k = np.where(v, k, 0); v &= ((b["p"][k] - a["p"]) * a["g"]).sum(1) > 0.0008; o = cKDTree(b["p"][np.unique(orilla(b["t"]))]).query(a["p"])[0]; tapado |= v & (o > margen) & ((b["g"][k] * a["g"]).sum(1) > 0.3)
        t = a["t"][~tapado[a["t"]].all(1)]; v, j = np.unique(t, return_inverse=True); a["t"] = j.reshape(-1, 3)
        for c in ("p", "n", "g"): a[c] = a[c][v]


def cuelga_en_gancho(M, m, D):
    """La versión para la tienda: brazos caídos y la prenda casi plana, como cuelga de un gancho."""
    p = m["p"].copy(); A = M.c.H["brazo_i"]; u = M.c.H["antebrazo_i"] - A; an = np.arctan2(u[0], -u[1]); k = M.es_manga(p) if any(c.get("manga") for c in D["capas"]) else np.zeros(len(p), bool); t = M.c.manga(p)[0]; g = -(an - 0.10) * suave(-0.03, 0.05, t) * k * np.sign(p[:, 0])
    dx, dy = p[:, 0] - np.sign(p[:, 0]) * A[0], p[:, 1] - A[1]; c, s = np.cos(g), np.sin(g); p[:, 0] = np.where(k, np.sign(p[:, 0]) * A[0] + dx * c - dy * s, p[:, 0]); p[:, 1] = np.where(k, A[1] + dx * s + dy * c, p[:, 1]); zc = M.c.torso.centro(np.clip(p[:, 1], M.c.h["cadera"], M.c.h["axila"]))[1]; p[:, 2] = (p[:, 2] - zc) * 0.42
    m["p"], m["n"] = p, normales(p, m["t"])


def escribe(f, mallas, im=None, extra=None, calidad=86):
    """Un .glb con sus mallas (nombre → datos) y el relieve adentro."""
    g = {"asset": {"version": "2.0", "generator": "Isla La Encantada · ropa · " + _RLR}, "scene": 0, "scenes": [{"nodes": []}], "nodes": [], "meshes": [], "materials": [{"name": "ropa", "doubleSided": True}], "accessors": [], "bufferViews": [], "buffers": [{}]}; b = bytearray(); CT = {"f4": 5126, "u1": 5121, "u2": 5123, "u4": 5125}
    def acc(a, tipo, norm=False, lim=False):
        a = np.ascontiguousarray(a); b.extend(b"\0" * (-len(b) % 4)); g["bufferViews"].append({"buffer": 0, "byteOffset": len(b), "byteLength": a.nbytes}); b.extend(a.tobytes()); d = {"bufferView": len(g["bufferViews"]) - 1, "componentType": CT[a.dtype.str[1:]], "count": len(a), "type": tipo}
        if norm: d["normalized"] = True
        if lim: d["min"], d["max"] = a.min(0).tolist(), a.max(0).tolist()
        g["accessors"].append(d); return len(g["accessors"]) - 1
    for nom, m in mallas.items():
        at = {"POSITION": acc(m["p"].astype("<f4"), "VEC3", lim=True), "NORMAL": acc(m["n"].astype("<f4"), "VEC3"), "TEXCOORD_0": acc(m["uv"].astype("<f4"), "VEC2"), "TEXCOORD_1": acc(m["um"].astype("<f4"), "VEC2"), "COLOR_0": acc(m["c"], "VEC4", True), "JOINTS_0": acc(m["J"], "VEC4"), "WEIGHTS_0": acc(m["w"], "VEC4", True)}
        g["meshes"].append({"name": nom, "primitives": [{"attributes": at, "indices": acc(m["t"].astype("<u4").reshape(-1, 1), "SCALAR"), "material": 0}]}); g["nodes"].append({"name": nom, "mesh": len(g["meshes"]) - 1}); g["scenes"][0]["nodes"].append(len(g["nodes"]) - 1)
    if im is not None:
        o = io.BytesIO(); Image.fromarray(im).save(o, "WEBP", quality=calidad, method=6); b.extend(b"\0" * (-len(b) % 4)); g["bufferViews"].append({"buffer": 0, "byteOffset": len(b), "byteLength": o.tell()}); b.extend(o.getvalue()); g["images"] = [{"bufferView": len(g["bufferViews"]) - 1, "mimeType": "image/webp"}]; g["textures"] = [{"extensions": {"EXT_texture_webp": {"source": 0}}}]; g["extensionsUsed"] = ["EXT_texture_webp"]; g["materials"][0]["normalTexture"] = {"index": 0}
    if extra: g["nodes"][0]["extras"] = extra
    b.extend(b"\0" * (-len(b) % 4)); g["buffers"][0]["byteLength"] = len(b); js = json.dumps(g, separators=(",", ":"), ensure_ascii=False).encode(); js += b" " * (-len(js) % 4); f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(struct.pack("<4sIIII", b"glTF", 2, 28 + len(js) + len(b), len(js), 0x4E4F534A) + js + struct.pack("<II", len(b), 0x004E4942) + b); glb.comprime(f); return f.stat().st_size


def manga(M, D): return round(max([0] + [(c.get("manga") or 0) * M.c.largo_brazo for c in D["capas"]]), 3)


def hace(a):
    """Cose unas cuantas prendas del mismo cuerpo (cada proceso lleva las suyas)."""
    from maniqui import abre, tapa
    from prendas import CORTES
    s, ids = a; M, cu, mal = Malla3(s), abre(s), []
    for D in CORTES(s):
        if D["id"] not in ids: continue
        t0 = time.time()
        try: D["maniqui"] = menos(cu[0] - cu[2] * 0.006, cu[1], 6000, 0.002); R = cose(M, D, D.get("lado", 1024), D.get("tris", 6500)); kb = escribe(SAL / s / (D["id"] + ".glb"), {k: R[k] for k in (("percha",) if D.get("sola") else ("alta", "baja", "percha"))}, R["im"], {**({} if D.get("sola") else {"tapa": tapa(M, cu, R["telas"], D)}), "manga": manga(M, D)}); print(s, D["id"], kb // 1024, "KB ·", " y ".join(str(len(R[k]["t"])) for k in ("alta", "baja", "percha")), "triángulos ·", round(time.time() - t0, 1), "s", flush=True)
        except Exception as e: import traceback; mal.append(f"{s} {D['id']}: {e}\n" + "".join(traceback.format_tb(e.__traceback__)[-2:]))
    return mal


def main():
    from multiprocessing import get_context
    from prendas import CORTES
    pide = [a for a in sys.argv[1:] if not a.startswith("--")]; otra = "--otra_vez" in sys.argv or bool(pide); T = []
    for s in "fm":
        L = [D["id"] for D in CORTES(s) if (not pide or D["id"] in pide) and (otra or not (SAL / s / (D["id"] + ".glb")).exists())]; Malla3(s) if L else None; T += [(s, L[i::4]) for i in range(4) if L[i::4]]
    if len(T) == 1: mal = [hace(T[0])]
    else:
        with get_context("spawn").Pool(3) as P: mal = P.map(hace, T, 1)
    mal = sum(mal, []); print("\n".join("✗ " + m for m in mal) or "✓ todo cosido"); sys.exit(bool(mal))


if __name__ == "__main__": main()
