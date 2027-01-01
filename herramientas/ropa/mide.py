#!/usr/bin/env python3
# RLR · Isla La Encantada — Ricardo López Reyero
# Saca las medidas de los dos cuerpos de la isla (piel, cabeza, ropa de diario, huesos y a qué hueso sigue cada punto) para poder cortarles ropa.
# Lo que escribe se queda en herramientas/.cache/ropa (base_f.npz y base_m.npz) y no va al repositorio. Sólo hay que correrlo otra vez si cambian los cuerpos.
#   FABRICA=<carpeta web de la fábrica del Avatar> DATOS=<carpeta con los datos ya bajados de cada cuerpo> python3 herramientas/ropa/mide.py f
#   FABRICA=… DATOS=… python3 herramientas/ropa/mide.py m
import os, sys
from pathlib import Path

import numpy as np

_RLR = "Ricardo López Reyero"
RAIZ = Path(__file__).resolve().parents[2]
ALTO = dict(f=1.037, m=1.073)                                                      # a qué altura queda la pelvis con la suela en el piso de la isla


def main(s):
    fab = Path(os.environ["FABRICA"]).resolve(); sys.path[:0] = [str(fab), str(fab.parent)]; datos = os.environ["DATOS"]
    src = (fab / "isla.py").read_text(); src = src[:src.index("# ── Dónde cae cada punto de la cara")]                                              # sólo la parte que lee el cuerpo y lo para como en la isla
    sys.argv = ["isla.py", "comun" if s == "f" else "comun_h", datos, str(RAIZ), "sal"]; g = {"__file__": str(fab / "isla.py"), "__name__": "medidas"}; exec(compile(src, "isla.py", "exec"), g)
    todos = list(g["TODOS"]); sal = dict(huesos=np.array(todos), hp=np.array([g["PM"][i] for i in range(22)]), hn=np.array(g["nom"])); al = ALTO[s] - sal["hp"][0][1]; sal["hp"][:, 1] += al
    def saca(X, n, k):
        p, nn = X[n + ".p"].reshape(-1, 3).astype(float), X[n + ".n"].reshape(-1, 3) / 32767.0; J, W = X[n + ".j"].reshape(len(p), -1), X[n + ".w"].reshape(len(p), -1) / 255.0; A = g["junta_pesos"](J, W); A /= A.sum(1, keepdims=True)
        F = np.zeros((len(p), len(todos)), np.float32); np.add.at(F, (np.arange(len(p))[:, None].repeat(J.shape[1], 1), g["suelto"][J]), W); F /= F.sum(1, keepdims=True); q, m = g["posa"](p, A), g["posa"](nn, A, True); m /= np.linalg.norm(m, axis=1, keepdims=True) + 1e-9; q[:, 1] += al
        sal.update({k + "_p": q.astype("f4"), k + "_n": m.astype("f4"), k + "_w": F, k + "_i": X[n + ".i"].reshape(-1, 3).astype("i4")})
    P, R = g["P"], g["R"]; saca(P, "piel_cuerpo", "piel"); saca(P, "piel_cara", "cara")
    for n in ("playera", "pantalon", "tenis", "tenis_suela"): saca(R, n, n)
    sal["ver_cara"], sal["ver_piel"] = R["ver.piel_cara"].reshape(-1, 3), R["ver.piel_cuerpo"].reshape(-1, 3); f = RAIZ / f"herramientas/.cache/ropa/base_{s}.npz"; f.parent.mkdir(parents=True, exist_ok=True); np.savez_compressed(f, **sal); print(f.name, {k: v.shape for k, v in sal.items() if k.endswith("_p")})


if __name__ == "__main__": main(sys.argv[1])
