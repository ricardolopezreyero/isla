#!/usr/bin/env python3
# RLR · Isla La Encantada — Ricardo López Reyero
# De data/ropa.json (lo único que se edita: cortes, telas, colores, nombres y precios) arma web/mundo/datos/ropa.json, que es lo que lee la isla.
# Además anota qué partes del cuerpo tapa la ropa con la que llega cada quien, para poder combinarla con la de la tienda.
#   python3 herramientas/ropa/catalogo.py            lo arma
#   python3 herramientas/ropa/catalogo.py revisa     sólo dice si está completo: 100 por categoría, sin nombres repetidos y con su corte hecho
import json, sys, unicodedata
from collections import Counter
from pathlib import Path

_RLR = "Ricardo López Reyero"
RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))


def plano(t): return "".join(c if c.isalnum() else "_" for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c)).strip("_")


def prendas():
    """Cada renglón de data/ropa.json, abierto: un corte trae varias telas y cada una es una prenda."""
    D = json.loads((RAIZ / "data/ropa.json").read_text()); L = []
    for c in D["cortes"]:
        for v in c["telas"]:
            p = dict(id=f"{c['sexo']}_{plano(v[0])}", n=v[0], s=c["sexo"], c=c["cat"], k=c["corte"], p=c["mxn"], t=v[1], e=v[2], A=v[3])
            for k, i in (("B", 4), ("C", 5)):
                if len(v) > i and isinstance(v[i], str): p[k] = v[i]
            p.update(c.get("todas", {})); p.update(v[-1] if isinstance(v[-1], dict) else {}); L.append(p)
    return D, L


def suya():
    """Lo que tapa la ropa de siempre (playera, pantalón y tenis), en la misma piel."""
    import numpy as np
    from cuerpo import CACHE
    from maniqui import abre, tapa
    R = {}
    for s in "fm":
        d = np.load(CACHE / f"base_{s}.npz"); cu = abre(s); R[s] = {}
        for lugar, ks in (("arriba", ["playera"]), ("abajo", ["pantalon"]), ("pies", ["tenis"])): R[s][lugar] = tapa(None, cu, [dict(p=d[k + "_p"].astype(float), t=d[k + "_i"].astype(int)) for k in ks], {})
    return R


def main():
    from prendas import CORTES
    D, L = prendas(); abren = {(c["sexo"], c["corte"]): c["abre"] for c in D["cortes"] if c.get("abre")}; sueltos = {(c["sexo"], c["corte"]) for c in D["cortes"] if c.get("suelto")}; costura = {(c["sexo"], c["corte"]): {k: c[k] for k in ("cuello", "solapa") if c.get(k)} for c in D["cortes"] if c.get("cuello") or c.get("solapa")}      # cuello que se cierra (1 entero, 0.55 a medias) y solapa: gente/costura.js · olanes, moños y capas: su vuelo es a propósito, no se entallan (gente/medida.js)
    C = {s: {c["id"]: {"ocupa": c["ocupa"], **({"sola": 1} if c.get("sola") else {}), **{k: float(c[k]) for k in ("mete", "fuera", "vuelo") if c.get(k)}, **({"abre": abren[s, c["id"]]} if (s, c["id"]) in abren else {}), **({"suelto": 1} if (s, c["id"]) in sueltos else {}), **costura.get((s, c["id"]), {})} for c in CORTES(s)} for s in "fm"}; mal = []; ids = Counter(p["id"] for p in L); mal += [f"repetida: {i}" for i, n in ids.items() if n > 1]; T = json.loads((RAIZ / "data/ropa_telas.json").read_text())
    for p in L:
        if p["k"] not in C[p["s"]]: mal.append(f"{p['id']}: no hay corte {p['k']}")
        elif not (RAIZ / f"web/mundo/ropa/{p['s']}/{p['k']}.glb").exists(): mal.append(f"{p['id']}: falta coser {p['s']}/{p['k']}")
        if p["e"] not in T["estampados"]: mal.append(f"{p['id']}: no hay estampado {p['e']}")
        if p["t"] not in (*T["tramas"], "cuero"): mal.append(f"{p['id']}: no hay tela {p['t']}")
    cu = Counter((p["c"], p["s"]) for p in L); print("prendas:", len(L), dict(sorted((f"{a} {b}", n) for (a, b), n in cu.items())))
    for c in D["categorias"]:
        if sum(cu[(c, s)] for s in "fm") < 100: mal.append(f"{c}: sólo hay {sum(cu[(c, s)] for s in 'fm')} (van 100)")
    print("\n".join("✗ " + m for m in mal) or "✓ completo")
    if "revisa" in sys.argv: sys.exit(1 if mal else 0)
    sale = RAIZ / "web/mundo/datos/ropa.json"; sale.write_text(json.dumps({"_": "Lo arma herramientas/ropa/catalogo.py con data/ropa.json", "categorias": D["categorias"], "telas": {k: T[k] for k in ("estampados", "tramas")}, "cortes": C, "suya": suya(), "prendas": L}, ensure_ascii=False, separators=(",", ":"))); print(sale.relative_to(RAIZ), sale.stat().st_size // 1024, "KB")


if __name__ == "__main__": main()
