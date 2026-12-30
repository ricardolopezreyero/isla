#!/usr/bin/env python3
# RLR · Isla La Encantada — Ricardo López Reyero
# FÁBRICA DE PLATILLOS: amasa los platos de la carta, cada uno en sus cinco estados: 0 entero · 1, 2, 3 mordidas (o porciones) · 4 ya se acabó.
#   python3 herramientas/platillos/fabrica.py                     todo
#   python3 herramientas/platillos/fabrica.py burger_wagyu ramen   sólo ésos      ·  --estado 0  sólo un estado  ·  --lista  cuáles hay
# Salen a web/mundo/modelos/platillos/<id>.<estado>.glb (de cerca y a media distancia) y, juntos, lejos.glb (todos, muy ligeros) y platillos.json
# (medidas, triángulos, si humea). Los platos se hacen en cocina_*.py con el taller masa.py y la despensa piezas.py; las texturas, en atlas.py.
# Para verlos: node herramientas/platillos/fotos.cjs hoja.png "platos=burger_wagyu.0,burger_wagyu.1"
import importlib
import json
import os
import pathlib
import sys
import time
import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path[:0] = [str(AQUI), str(RAIZ / "herramientas/objetos")]
from masa import Plato, afloja, limpia, lineal, _S, F, LADO, CELDAS  # noqa: E402
from receta import PLATILLOS  # noqa: E402

_RLR = "Ricardo López Reyero"
SAL = RAIZ / "web/mundo/modelos/platillos"
CERCA, MEDIO, LEJOS = 12000, 2200, 420                                       # triángulos por estado, a lo más


def carga():
    for f in sorted(AQUI.glob("cocina_*.py")): importlib.import_module(f.stem)
    return PLATILLOS


def parte(a):
    P, N, UV, C, J, T = a; return P, N, UV, np.column_stack([C, J]), T


def aligera(a, tope, error, fijos=None):
    """Media distancia: la misma malla con menos triángulos, cuidando el color."""
    P, N, UV, C, J, T = a; at = np.column_stack([C, N * .25, UV * 2]); return limpia_todo((P, N, UV, C, J), afloja(P, T, tope, at, np.full(at.shape[1], .35), error, True, fijos))


def limpia_todo(q, T):
    """Quita lo que ya nadie usa y voltea los triángulos que al simplificar quedaron de espaldas (en las salsas se veían como hoyos)."""
    P, N = q[:2]; al = (np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]) * N[T].sum(1)).sum(1) < 0; T = T.copy(); T[al] = T[al][:, [0, 2, 1]]
    u, inv = np.unique(T, return_inverse=True); return tuple(x[u] for x in q) + (inv.reshape(-1, 3),)


_lamina = None
def lejano(a, tope):
    """De lejos: color horneado en los vértices (sin textura) y una silueta de unos cientos de triángulos."""
    global _lamina
    if _lamina is None:
        import cv2
        from PIL import Image
        im = lineal(np.asarray(Image.open(RAIZ / "web/mundo/tex/comida/comida.webp").convert("RGB"), float) / 255); _lamina = np.stack([cv2.blur(im[..., i], (25, 25)) for i in range(3)], -1)
    P, N, UV, C, J, T = a; x = np.clip((UV * LADO).astype(int), 0, LADO - 1); C2 = np.clip(_lamina[x[:, 1], x[:, 0]] * C, 0, 1); ar = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1)
    lo = P.min(0); cel = .0; I = np.ascontiguousarray(T.ravel(), np.uint32); d = np.empty_like(I); Q = np.ascontiguousarray(P, F); k = _S.simplify_sloppy(d, I, Q, target_index_count=tope * 3, target_error=.06); T2 = d[:k].reshape(-1, 3).astype(np.int64)
    if len(T2) > tope * 1.6 or not len(T2): k = _S.simplify_sloppy(d, I, Q, target_index_count=tope * 3, target_error=.3); T2 = d[:k].reshape(-1, 3).astype(np.int64)
    # el color de cada vértice que queda es el promedio de lo que tenía alrededor (4 mm): si no, un grano de ajonjolí pinta medio pan
    q = np.floor((P - lo) / .008).astype(int); _, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.ravel(); w = np.bincount(T.ravel(), np.repeat(ar, 3), len(P)) + 1e-12; n = inv.max() + 1; W = np.bincount(inv, w, n); prom = lambda X: np.stack([np.bincount(inv, X[:, i] * w, n) / W for i in range(X.shape[1])], 1)[inv]
    Cm = prom(C2); Nm = prom(N) + N * .2; Nm /= np.maximum(np.linalg.norm(Nm, axis=1, keepdims=True), 1e-9); x, y, l = CELDAS["lisa"][:3]; uv = np.full((len(P), 2), 0.) + (np.array([x, y]) + l / 2) / LADO
    return limpia_todo((P, Nm, uv, np.clip(Cm / .72, 0, 1), J * .3), T2)


def hace(ident, estados=range(5)):
    import lib
    d = carga()[ident]; info = {}
    for e in estados:
        t0 = time.time(); p = Plato(ident); d["fn"](p, e); n0 = p.tris(); p.sombra(); a = p.arreglos()
        tot = sum(len(v[5]) for v in a.values())
        if len(a["platillo"][5]) > CERCA: a["platillo"] = aligera(a["platillo"], CERCA, .004, np.concatenate([q.get("fijo", np.zeros(len(q["P"]), bool)) for q in p.partes if q["mat"] == "platillo"]))
        cerca = {m: parte(v) for m, v in a.items()}; medio = {m: parte(aligera(v, MEDIO if m == "platillo" else 200, .03)) for m, v in a.items()}
        lib.escribe_glb(SAL / f"{ident}.{e}.glb", [("cerca", cerca), ("medio", medio)]); lej = lejano(a["platillo"], LEJOS); np.savez_compressed(CRUDO / f"{ident}.{e}.npz", *lej)
        lo, hi = p.caja(); info[e] = dict(cerca=sum(len(v[4]) for v in cerca.values()), medio=sum(len(v[4]) for v in medio.values()), lejos=len(lej[5]), caja=[round(float(x), 3) for x in (*lo, *hi)])
        print(f"  {ident}.{e}: {n0} → {info[e]['cerca']} / {info[e]['medio']} / {info[e]['lejos']} tris · {(SAL / f'{ident}.{e}.glb').stat().st_size >> 10} KB · {time.time() - t0:.0f} s", flush=True)
    j = CRUDO / f"{ident}.json"; v = json.loads(j.read_text()) if j.exists() else {}; v.update({str(k): x for k, x in info.items()}); j.write_text(json.dumps(v))


CRUDO = RAIZ / "herramientas/platillos/_lejos"                                # lo de lejos, suelto, para armar lejos.glb (no se sube)


def junta():
    """lejos.glb y platillos.json a partir de lo que ya se amasó."""
    import lib
    nodos, tabla = [], {}
    for i, d in carga().items():
        if not (CRUDO / f"{i}.json").exists(): continue
        v = json.loads((CRUDO / f"{i}.json").read_text()); tabla[i] = {k: x for k, x in dict(nombre=d["nombre"], clase=d["clase"], sirve=d["sirve"], mano=d["mano"] or None, vapor=d["vapor"] or None, caja=v["0"]["caja"], tris=[v[str(e)]["cerca"] for e in range(5) if str(e) in v]).items() if x is not None}
        for e in range(5):
            f = CRUDO / f"{i}.{e}.npz"
            if f.exists(): z = np.load(f); nodos.append((f"{i}.{e}", {"platillo": parte([z[k] for k in z.files])}))
    lib.escribe_glb(SAL / "lejos.glb", nodos); (SAL / "platillos.json").write_text("{\n" + ",\n".join(f" {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in tabla.items()) + "\n}\n"); print(f"✓ lejos.glb {(SAL / 'lejos.glb').stat().st_size >> 10} KB · {len(nodos)} estados · {len(tabla)} platillos")


if __name__ == "__main__":
    a = sys.argv[1:]; est = range(5)
    if "--estado" in a: i = a.index("--estado"); est = [int(x) for x in a[i + 1].split(",")]; del a[i:i + 2]
    CRUDO.mkdir(exist_ok=True); SAL.mkdir(parents=True, exist_ok=True); os.nice(5)
    if "--lista" in a: print("\n".join(f"{k}: {v['nombre']}" for k, v in carga().items())); sys.exit()
    ids = [x for x in a if not x.startswith("-")] or ([] if "--junta" in a else list(carga()))
    for i in ids: hace(i, est)
    if est == range(5): junta()
