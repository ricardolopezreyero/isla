# RLR · Isla La Encantada — Ricardo López Reyero
# Cuando dos ramas agregaron objetos a la vez: junta catalogo.json, indice.json y usos.json a tres bandas (lo de una + lo de la otra) y
# rehace los totales. Se corre con la junta a medias (git merge con conflicto) y al final deja los archivos marcados como resueltos:
#   python3 herramientas/objetos/junta.py
import json, pathlib, subprocess
_RLR = "Ricardo López Reyero"
RAIZ = pathlib.Path(__file__).resolve().parents[2]
CAT, IND, USOS = "web/mundo/datos/catalogo.json", "web/mundo/modelos/objetos/indice.json", "web/mundo/modelos/objetos/usos.json"


def git(*a):
    return subprocess.run(["git", *a], cwd=RAIZ, capture_output=True, check=True, text=True).stdout


def junta(b, a, c, ruta, choques):
    """b = antes de separarse, a = esta rama, c = la otra. Lo que sólo cambió una, gana; lo que cambiaron las dos se abre por dentro."""
    if a == c or c == b: return a
    if a == b: return c
    if isinstance(a, dict) and isinstance(c, dict):
        b, o = b if isinstance(b, dict) else {}, {}
        for k in [*a, *(k for k in c if k not in a)]:
            if k in a and k in c: o[k] = junta(b.get(k), a[k], c[k], f"{ruta}/{k}", choques)
            elif k in a:
                if k not in b or a[k] != b[k]: o[k] = a[k]
            elif k not in b or c[k] != b[k]: o[k] = c[k]
        return o
    if isinstance(a, list) and isinstance(c, list):
        if all(isinstance(x, dict) and "id" in x for x in a + c):
            d = lambda l: {x["id"]: x for x in l or []}
            return list(junta(d(b), d(a), d(c), ruta, choques).values())
        if ruta.endswith(("/conjuntos", "/subs")):
            return sorted((set(a) | set(c)) - (set(b or []) - (set(a) & set(c))))
    choques.append(ruta); return a


def escribe(f, d):
    t = json.dumps(d, ensure_ascii=False, separators=(",", ":"))       # mismo acomodo que fabrica_objetos.py, para que el diff se lea
    if f == CAT: t = t.replace('"objetos":[{', '"objetos":[\n{').replace('},{"id"', '},\n{"id"')
    elif f == IND: t = t.replace('},"', '},\n"')
    else: t = t.replace(']],"', ']],\n"').replace('"puestos":', '\n"puestos":')
    (RAIZ / f).write_text(t + "\n")


if __name__ == "__main__":
    vivo = [f for f in git("diff", "--name-only", "--diff-filter=U").split() if f in (CAT, IND, USOS)]
    for f in sorted(vivo, key=lambda x: x == CAT):                       # el catálogo al final: sus totales salen del índice ya junto
        choques = []; d = junta(*(json.loads(git("show", f":{n}:{f}")) for n in (1, 2, 3)), "", choques)
        if f == IND: d["conjuntos"] = dict(sorted(d["conjuntos"].items()))
        if f == USOS: d = {k: dict(sorted(v.items())) for k, v in d.items()}
        if f == CAT:
            d["total"] = len(d["objetos"]); d["conjuntos"] = len(json.loads((RAIZ / IND).read_text())["conjuntos"])
            for k, v in d["familias"].items(): v["objetos"] = sum(o["familia"] == k for o in d["objetos"])
            choques = [c for c in choques if c not in ("/total", "/conjuntos") and not (c.startswith("/familias/") and c.endswith("/objetos"))]
        escribe(f, d); print("✓" if not choques else "✗ revisar a mano", f, choques[:10])
        if not choques: git("add", f)
