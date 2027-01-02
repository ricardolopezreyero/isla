# RLR · Isla La Encantada — Ricardo López Reyero
# El mundo en una orden. Todo sale de data/mundo.json.
#   python3 herramientas/mundo.py lista [texto]              qué hay y dónde (filtra por id, tipo o nombre)
#   python3 herramientas/mundo.py mueve lobby 0 20 [15]      lo mueve 0 m al este y 20 m al norte (y lo gira 15°); luego rehaz
#   python3 herramientas/mundo.py revisa                     edificios encimados, caminos que atraviesan algo, piezas en el mar
#   python3 herramientas/mundo.py rehaz                      revisa y regenera terreno, plano, arte de jardín (9 s)
#   python3 herramientas/mundo.py frutales                   pasa al mundo la lista «frutales» (igual que «actividades»), sin rehacer nada más
#   python3 herramientas/mundo.py espejos                    lo mismo con los espejos que se cuelgan (luz/marcos_espejo.js dice cómo se escriben)
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ / "herramientas/estudio"), str(RAIZ / "herramientas/arte")]
import geo                                                                   # noqa: E402
import relieve                                                               # noqa: E402
import plano as PL                                                           # noqa: E402

_RLR = "Ricardo López Reyero"
SOBRE_EL_MAR = PL.SOBRE_EL_MAR
PL_ULTIMO = []
HOLGURA = 0.4                                                                 # un camino puede besar la huella de un edificio hasta aquí (m)


def cajas():
    return {k: v["caja"] for k, v in json.loads((RAIZ / "web/mundo/modelos/indice.json").read_text("utf-8")).items() if v.get("caja")}


def huella(p, c):
    return np.array([PL.al_mapa(p, x, y) for x, y in ((c[0], c[1]), (c[3], c[1]), (c[3], c[4]), (c[0], c[4]))])


def encimadas(A, B):
    """Cuánto se traslapan dos rectángulos girados (m; 0 = no se tocan)."""
    m = 1e9
    for Q in (A, B):
        for i in range(2):
            u = Q[i + 1] - Q[i]; u = u / (np.linalg.norm(u) + 1e-9); a, b = A @ u, B @ u
            m = min(m, min(a.max(), b.max()) - max(a.min(), b.min()))
    return max(0.0, float(m))


def revisa(m=None, T=None):
    """Lista de problemas en palabras. Vacía = el mundo está sano."""
    m = m or PL.lee(); mal = []; ids = [x["id"] for x in m["piezas"]]; c = cajas()
    mal += [f"el id «{i}» está repetido" for i in sorted({i for i in ids if ids.count(i) > 1})]
    mal += [f"{x['id']}: no hay modelo «{x['tipo']}» en web/mundo/modelos/" for x in m["piezas"] if x["tipo"] not in c and x["tipo"] not in SOBRE_EL_MAR | {"villa"}]
    rotos = {(k["nombre"], q[0]) for k in m["caminos"] for q in k.get("por", []) if isinstance(q[0], str) and q[0] not in ids}
    if mal or rotos:
        return mal + [f"camino «{n}»: está amarrado a «{q}», que no existe" for n, q in sorted(rotos)]
    T = T or geo.Terreno(); P, C = PL.plano(T, m); PL_ULTIMO[:] = [P, C]; H = [(p, huella(p, c[p["tipo"]])) for p in P if p["tipo"] in c and p["tipo"] not in SOBRE_EL_MAR]
    for i, (p, A) in enumerate(H):
        if float(T._bil(T.D, p["e"], p["n"])) < 0:
            mal.append(f"{p['id']}: quedó sobre el mar")
        for q, B in H[i + 1:]:
            if math.hypot(p["e"] - q["e"], p["n"] - q["n"]) < 260 and (t := encimadas(A, B)) > 0.3:
                mal.append(f"{p['id']} y {q['id']}: encimados {t:.1f} m")
        O = PL.obstaculos(p["tipo"])
        for v in C if len(O) else []:
            Q = np.array([PL.al_local(p, *t) for t in v["pts"]])
            if v.get("puente") or np.hypot(*Q.T).min() > 120:
                continue
            a, d = Q[:-1], np.diff(Q, axis=0); s = np.clip(((O[:, None] - a) * d).sum(-1) / ((d * d).sum(-1) + 1e-9), 0, 1)
            n = int((np.linalg.norm(O[:, None] - (a + s[..., None] * d), axis=-1).min(1) < v["ancho"] / 2 - HOLGURA).sum())
            if n > 6:
                mal.append(f"camino «{v['nombre']}» atraviesa {p['id']} ({n / 16:.1f} m² de muro o mueble en medio)")
    return mal + relieve.apoyo(T, P, C, c, PL.CALADO)      # nada flota ni queda enterrado, y los caminos se pueden caminar


def mueve(quien, de, dn, giro=0.0):
    """Edita SOLO la línea de esa pieza en data/mundo.json."""
    L = PL.MUNDO.read_text("utf-8").split("\n"); hecho = False
    for i, s in enumerate(L):
        if s.lstrip().startswith(f'{{"id": "{quien}",'):
            x = json.loads(s.strip().rstrip(","))
            for k, v in (("e", x["e"] + de), ("n", x["n"] + dn), ("mira", (x["mira"] + giro) % 360)):
                v = round(v, 3); v = int(v) if float(v).is_integer() else v; s = re.sub(rf'"{k}": -?[0-9.]+', f'"{k}": {v}', s, count=1)
            print("antes: ", L[i].strip(" ,")); print("ahora: ", s.strip(" ,")); L[i] = s; hecho = True
    if not hecho:
        sys.exit(f"No hay ninguna pieza con id «{quien}». Búscala con: python3 herramientas/mundo.py lista")
    PL.MUNDO.write_text("\n".join(L), "utf-8")


def rehaz():
    """Revisa y regenera todo lo que depende del plano, con un solo cálculo del terreno."""
    import exporta_datos as X
    import muros as MU
    T = geo.Terreno(); m = PL.lee(); mal = revisa(m, T)
    print("\n".join("  ! " + x for x in mal) if mal else "Revisión: sin choques.")
    X.main((T, *PL_ULTIMO)); MU.solo_jardin()
    return len(mal)


if __name__ == "__main__":
    a = sys.argv[1:] or ["ayuda"]
    if a[0] == "lista":
        f = " ".join(a[1:]).lower()
        for x in PL.lee()["piezas"]:
            if f in (x["id"] + x["tipo"] + x.get("nombre", "")).lower():
                print(f"{x['id']:18s} e {x['e']:>9} n {x['n']:>9} mira {x['mira']:>7}  {x.get('nombre', '')}")
    elif a[0] == "mueve":
        mueve(a[1], float(a[2]), float(a[3]), float(a[4]) if len(a) > 4 else 0.0)
    elif a[0] == "revisa":
        mal = revisa(); print("\n".join(mal) if mal else "Sin choques: el mundo está sano."); sys.exit(1 if mal else 0)
    elif a[0] in ("actividades", "frutales", "espejos"):                                  # sólo pasa la lista al mundo: no hace falta rehacer el terreno
        f = RAIZ / "web/mundo/datos/plano.json"; d = json.loads(f.read_text("utf-8")); d[a[0]] = json.loads(PL.MUNDO.read_text("utf-8")).get(a[0], [])
        f.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), "utf-8"); print(len(d[a[0]]), a[0], "al día")
    elif a[0] == "rehaz":
        sys.exit(1 if rehaz() else 0)
    else:
        print("\n".join(s[2:] for s in Path(__file__).read_text("utf-8").split("\n")[1:8]))
