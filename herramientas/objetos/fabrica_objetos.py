# RLR · Isla La Encantada — Ricardo López Reyero
# Fábrica de objetos: modela todos los tipos de objeto registrados en familias/*.py, arma los conjuntos de
# conjuntos/*.py y deja listo lo que la web necesita:
#   web/mundo/modelos/objetos/<conjunto>.<variante>.glb   un GLB chico por conjunto (una malla por material)
#   web/mundo/modelos/objetos/indice.json                 qué conjuntos hay, con qué radio se dibujan y cuánto pesan
#   web/mundo/modelos/objetos/usos.json                   dónde quedó cada objeto dentro de cada conjunto (para poder usarlo: capa_usos.js)
#   web/mundo/modelos/objetos/muestrario.<familia>.glb    todos los objetos sueltos (para las miniaturas del catálogo)
#   web/mundo/modelos/objetos/impreso_<familia>.webp      atlas de etiquetas, menús y letreros de la familia
#   web/mundo/datos/catalogo.json                         el catálogo (lo muestra web/catalogo/)
#   web/mundo/datos/bebidas.json                          las bebidas, compactas (salen de data/bebidas.json; las dibuja la web)
#
#   <python> herramientas/objetos/fabrica_objetos.py                    → todo
#   <python> herramientas/objetos/fabrica_objetos.py --familia mesa     → sólo esa familia (las demás no se tocan)
#   <python> herramientas/objetos/fabrica_objetos.py --solo copa_tinto,puesto_cena   → informe de esos ids (y exporta su familia)
#   <python> herramientas/objetos/fabrica_objetos.py --lista            → ids registrados
#   <python> herramientas/objetos/fabrica_objetos.py --usos             → sólo vuelve a escribir usos.json (no toca ningún modelo)
# Cualquier Python 3.10+ con numpy y pillow sirve (p. ej. el mismo de Blender que usa fabrica.py).
import argparse
import importlib
import json
import math
import pathlib
import re
import sys
import time
import traceback

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import lib  # noqa: E402
import numpy as np  # noqa: E402

_RLR = "Ricardo López Reyero"
META = 600                                   # cuántos tipos de objeto queremos tener en total
CATALOGO = lib.RAIZ / "web" / "mundo" / "datos" / "catalogo.json"
INDICE = lib.SAL / "indice.json"
USOS = lib.SAL / "usos.json"
MATERIALES_JS = lib.RAIZ / "web" / "mundo" / "js" / "materiales" / "materiales.js"
NOMBRES_FAMILIA = {"mesa": "Mesa, restaurante, bar y cocina", "habitacion": "Habitación", "bano": "Baño", "exterior": "Alberca, playa, spa, marina y jardín",
                   "lobby": "Lobby, tienda y decoración", "servicio": "Equipo de servicio", "maquinas": "Máquinas y servicios de la isla", "villa": "Villas y Villa Horizonte", "usos": "Lo que se abre, gira y se sirve",
                   "cajon": "Lo que hay en los cajones", "yate": "Los yates", "puerta": "Herrajes de las puertas", "platillos": "La carta: comida", "bebidas": "Bebidas"}


def carga_modulos():
    """Importa familias/*.py y conjuntos/*.py. Si el archivo de otra familia está a medias y truena, se avisa y se sigue."""
    rotas, atlas = set(), {}
    for carpeta in ("familias", "conjuntos"):
        for ruta in sorted((AQUI / carpeta).glob("*.py")):
            if ruta.name.startswith("_"):
                continue
            try:
                mod = importlib.import_module(f"{carpeta}.{ruta.stem}")
                if getattr(mod, "ATLAS", None) is not None:
                    atlas[mod.ATLAS.familia] = mod.ATLAS
            except Exception:
                rotas.add(ruta.stem.split("_")[0])
                print(f"✗ {carpeta}/{ruta.name} no cargó (su familia se deja como estaba):\n{traceback.format_exc(limit=3)}")
    return rotas, atlas


TOPE_FINO = 60000                              # triángulos de un conjunto visto a unos pasos


def lee(ruta, omision):
    try:
        return json.loads(ruta.read_text())
    except Exception:
        return omision


def escribe_json(ruta, datos, por_linea):
    """JSON compacto, con una entrada por renglón en la lista o diccionario `por_linea` (para que los diffs se lean)."""
    txt = json.dumps(datos, ensure_ascii=False, separators=(",", ":"))
    if por_linea == "objetos":
        txt = txt.replace('"objetos":[{', '"objetos":[\n{').replace('},{"id"', '},\n{"id"')
    else:
        txt = txt.replace('},"', '},\n"')
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(txt + "\n")


def escribe_usos():
    """usos.json = { cajas: {objeto: [x0, y0, z0, x1, y1, z1]}, puestos: {"conjunto.variante": [[objeto, x, y, z, giro, escala], …]} }.
    Con esto la web sabe dónde está la lámpara o la cafetera de cada mueble sin que nadie lo escriba a mano. Lo que va ladeado
    (una prenda colgada, un cuchillo recargado) se omite: no es algo que se use."""
    cajas, puestos = {}, {}
    for id_, reg in lib.CONJUNTOS.items():
        if reg["familia"] == "usos":
            continue
        for v in reg["variantes"]:
            lista = []
            for ob, M, _ in lib.construye_conjunto(id_, v).puestos:
                s = float(np.linalg.norm(M[:3, 0]))
                if s < 1e-6 or M[2, 2] / s < 0.999 or abs(np.linalg.norm(M[:3, 2]) - s) > 1e-3:
                    continue
                if ob not in cajas and not lib.OBJETOS[ob]["vivo"]:
                    lo, hi = lib.construye(ob).caja_de()
                    cajas[ob] = [round(float(x), 3) for x in (*lo, *hi)]
                lista.append([ob, *(round(float(x), 3) for x in M[:3, 3]), round(math.degrees(math.atan2(M[1, 0], M[0, 0])), 1), round(s, 3)])
            if lista:
                puestos[f"{id_}.{v}"] = lista
    txt = json.dumps(dict(cajas=dict(sorted(cajas.items())), puestos=dict(sorted(puestos.items()))), ensure_ascii=False, separators=(",", ":"))
    USOS.write_text(txt.replace(']],"', ']],\n"').replace('"puestos":', '\n"puestos":') + "\n")
    print(f"✓ usos.json: {len(cajas)} objetos en {len(puestos)} arreglos, {USOS.stat().st_size / 1024:.0f} KB")


def main():
    ap = argparse.ArgumentParser(description="Fábrica de objetos de Isla La Encantada")
    ap.add_argument("--familia", default="", help="familia(s) a regenerar, separadas por coma (por omisión, todas)")
    ap.add_argument("--solo", default="", help="ids de objetos o conjuntos de los que se quiere el informe detallado")
    ap.add_argument("--lista", action="store_true", help="lista los ids registrados y termina")
    ap.add_argument("--usos", action="store_true", help="sólo escribe usos.json (dónde está cada objeto) y termina")
    a = ap.parse_args()
    t0 = time.time()
    rotas, atlas = carga_modulos()
    familias = sorted({o["familia"] for o in lib.OBJETOS.values()} | {c["familia"] for c in lib.CONJUNTOS.values()})
    if a.lista:
        for f in familias:
            print(f"── {f}: objetos")
            print("  " + " ".join(k for k, o in lib.OBJETOS.items() if o["familia"] == f))
            print(f"── {f}: conjuntos")
            print("  " + " ".join(f"{k}[{''.join(c['variantes'])}]" for k, c in lib.CONJUNTOS.items() if c["familia"] == f))
        return
    if a.usos:
        return escribe_usos()
    solo = {s for s in a.solo.split(",") if s}
    pedir = {s for s in a.familia.split(",") if s}
    if solo and not pedir:
        pedir = {lib.OBJETOS[s]["familia"] for s in solo if s in lib.OBJETOS} | {lib.CONJUNTOS[s]["familia"] for s in solo if s in lib.CONJUNTOS}
    pedir = (pedir or set(familias)) - rotas
    falta = pedir - set(familias)
    if falta:
        print(f"✗ no hay familia {sorted(falta)}; existen {familias}")
        return 1
    recetas = MATERIALES_JS.read_text() if MATERIALES_JS.exists() else ""
    avisos, mats_usados = [], set()
    lib.SAL.mkdir(parents=True, exist_ok=True)
    catalogo = lee(CATALOGO, {})
    indice = lee(INDICE, {}).get("conjuntos", {})
    viejos = {o["id"]: o for o in catalogo.get("objetos", [])}

    # 1 · Objetos sueltos → muestrario por familia
    fichas = {}
    for fam in sorted(pedir):
        nodos = []
        for id_, reg in lib.OBJETOS.items():
            if reg["familia"] != fam:
                continue
            if reg["vivo"]:
                fichas[id_] = dict(id=id_, nombre=reg["nombre"], familia=fam, sub=reg["sub"], medidas=reg["medidas"] or [], tris=reg["max_tris"] or 0, materiales=[], conjuntos=[], donde=reg["donde"], v=reg["v"], vivo=True)
                continue
            try:
                ob = lib.construye(id_)
            except Exception:
                avisos.append(f"{id_}: no se pudo modelar\n{traceback.format_exc(limit=4)}")
                continue
            lo, hi = ob.caja_de()
            dim = hi - lo
            tris, arr = ob.tris(), ob.arreglos()
            mats_usados |= set(arr)
            if tris == 0:
                avisos.append(f"{id_}: quedó vacío")
                continue
            if reg["max_tris"] and tris > reg["max_tris"]:
                avisos.append(f"{id_}: {tris} triángulos (tope {reg['max_tris']})")
            if reg["medidas"]:
                for eje, (real, quiero) in enumerate(zip(dim, reg["medidas"])):
                    if quiero and abs(real - quiero) > max(0.004, 0.12 * quiero):
                        avisos.append(f"{id_}: mide {real * 100:.1f} cm en {'XYZ'[eje]} y se declaró {quiero * 100:.1f} cm")
            if lo[2] < -0.02 and hi[2] > 0.06 and "muro" not in reg.get("donde", ""):                 # lo que cuelga de su origen (batas, toallas) sí baja
                avisos.append(f"{id_}: se hunde {-lo[2] * 100:.1f} cm bajo su base (el origen debe quedar en la base)")
            nodos.append((id_, arr))
            fichas[id_] = dict(id=id_, nombre=reg["nombre"], familia=fam, sub=reg["sub"], medidas=[round(float(d) * 100, 1) for d in dim], tris=tris,
                               materiales=sorted(arr), conjuntos=[], donde=reg["donde"], v=reg["v"])
            if id_ in solo:
                print(f"   {id_}: {tris} tris · {dim[0] * 100:.1f} × {dim[1] * 100:.1f} × {dim[2] * 100:.1f} cm · {sorted(arr)}")
        if fam == "cajon":                                    # estas cosas viven de una en una (cajones/<id>.glb) y las acomoda contenido_cajones.py
            import cajones
            cajones.hazlo(atlas, avisos); en = cajones.donde()
            for id_, f in fichas.items():
                if f["familia"] == "cajon":
                    f["donde"] = en.get(id_, f["donde"])
            continue
        if nodos:
            kb = lib.escribe_glb(lib.SAL / f"muestrario.{fam}.glb", nodos) / 1024
            print(f"✓ {fam}: {len(nodos)} objetos · muestrario {kb:.0f} KB")
        if fam in atlas:
            ruta = atlas[fam].guarda()
            print(f"✓ {fam}: atlas de impresos {ruta.name} ({len(atlas[fam].celdas)} celdas, {ruta.stat().st_size / 1024:.0f} KB)")

    if "bebidas" in pedir:
        kb = importlib.import_module("familias.bebidas").escribe() / 1024
        print(f"✓ bebidas: {sum(o['familia'] == 'bebidas' for o in lib.OBJETOS.values())} en web/mundo/datos/bebidas.json ({kb:.0f} KB)")

    # 2 · Conjuntos → un GLB por variante
    kb_finos = []
    usos = {}                                 # objeto → conjuntos donde aparece
    for id_ in [k for k, c in indice.items() if c.get("familia") in pedir and k not in lib.CONJUNTOS]:
        for v in indice[id_].get("variantes", []):                       # conjuntos que ya no existen: fuera sus archivos
            (lib.SAL / f"{id_}.{v}.glb").unlink(missing_ok=True); (lib.SAL / "fino" / f"{id_}.{v}.glb").unlink(missing_ok=True)
        del indice[id_]
    for id_, reg in lib.CONJUNTOS.items():
        if reg["familia"] not in pedir:
            continue
        info = dict(familia=reg["familia"], nombre=reg["nombre"], variantes=reg["variantes"], radio=reg["radio"], esencial=reg["esencial"], tris={}, kb={}, mats=[], donde=reg["donde"], **({"tarde": True} if reg["tarde"] else {}))
        for v in reg["variantes"]:
            try:
                c = lib.construye_conjunto(id_, v)
            except Exception:
                avisos.append(f"conjunto {id_}.{v}: no se pudo armar\n{traceback.format_exc(limit=4)}")
                continue
            arr = c.arreglos()
            mats_usados |= set(arr)
            lo, hi = c.caja_de()
            info["tris"][v] = c.tris()
            info["kb"][v] = round(lib.escribe_glb(lib.SAL / f"{id_}.{v}.glb", [(f"{id_}.{v}", arr)]) / 1024, 1)
            info["mats"] = sorted(set(info["mats"]) | set(arr))
            # la versión de cerca: sólo si de verdad gana algo (si no, no hay archivo y se queda la normal)
            cerca = lib.SAL / "fino" / f"{id_}.{v}.glb"
            try:
                for por in (2.5, 2.1, 1.7):                   # lo más lisa que quepa en el tope
                    fino = lib.conjunto_fino(id_, v, por); nf = fino.tris()
                    if nf <= TOPE_FINO: break
            except Exception:
                avisos.append(f"conjunto {id_}.{v}: no se pudo armar su versión fina\n{traceback.format_exc(limit=4)}"); nf = 0
            if nf > c.tris() * 1.15:
                fa = fino.arreglos()
                for m in set(fa) - set(arr):                  # un hilo o un remache en un material que la normal no trae: se queda fuera (sería otro lote por unos cuantos triángulos)
                    if len(fa[m][4]) < 0.03 * nf: nf -= len(fa.pop(m)[4])
                info.setdefault("fino", {})[v] = nf; kb_finos.append(lib.escribe_glb(cerca, [(f"{id_}.{v}", fa)]) / 1024)
                if nf > TOPE_FINO: avisos.append(f"conjunto {id_}.{v}: su versión fina trae {nf} triángulos (tope {TOPE_FINO})")
                if set(fa) - set(arr): avisos.append(f"conjunto {id_}.{v}: su versión fina usa materiales que la normal no tiene: {sorted(set(fa) - set(arr))}")
            else:
                cerca.unlink(missing_ok=True)
            info["caja"] = [round(float(x), 3) for x in (*lo, *hi)]
            for ob in c.usados:
                usos.setdefault(ob, set()).add(id_)
            if id_ in solo:
                print(f"   {id_}.{v}: {c.tris()} tris · {info['kb'][v]} KB · {len(arr)} materiales · " + ", ".join(f"{k}×{n}" for k, n in sorted(c.usados.items())))
        for v in set(indice.get(id_, {}).get("variantes", [])) - set(reg["variantes"]):
            (lib.SAL / f"{id_}.{v}.glb").unlink(missing_ok=True); (lib.SAL / "fino" / f"{id_}.{v}.glb").unlink(missing_ok=True)
        indice[id_] = info
    escribe_json(INDICE, dict(conjuntos=dict(sorted(indice.items()))), "conjuntos")
    nc = [c for c in indice.values() if c["familia"] in pedir]
    print(f"✓ conjuntos: {len(nc)} ({sum(len(c['variantes']) for c in nc)} variantes, {sum(sum(c['kb'].values()) for c in nc):.0f} KB) · de cerca: {len(kb_finos)} versiones finas, {sum(kb_finos):.0f} KB")

    escribe_usos()

    # 3 · Catálogo (las familias que no se regeneraron conservan sus fichas)
    objetos = [o for o in viejos.values() if o["familia"] not in pedir]
    for id_, f in fichas.items():
        ajenos = [c for c in viejos.get(id_, {}).get("conjuntos", []) if indice.get(c, {}).get("familia") not in pedir and c in indice]
        f["conjuntos"] = sorted(set(ajenos) | usos.get(id_, set()))
        objetos.append(f)
    for o in objetos:                         # usos nuevos de objetos de otras familias
        if o["familia"] not in pedir:         # y fuera los conjuntos que ya no existen
            o["conjuntos"] = sorted({c for c in o["conjuntos"] if c in indice} | usos.get(o["id"], set()))
    objetos.sort(key=lambda o: (o["familia"], o["sub"], o["id"]))
    fams = {}
    for o in objetos:
        d = fams.setdefault(o["familia"], dict(nombre=NOMBRES_FAMILIA.get(o["familia"], o["familia"].capitalize()), objetos=0, subs=[]))
        d["objetos"] += 1
        if o["sub"] not in d["subs"]:
            d["subs"].append(o["sub"])
    escribe_json(CATALOGO, dict(meta=META, total=len(objetos), conjuntos=len(indice), familias=fams, objetos=objetos), "objetos")

    # 4 · Revisión de materiales y resumen
    for m in sorted(mats_usados):
        if not m.startswith("impreso_") and not re.search(rf"^\s*{re.escape(m)}:", recetas, re.M):
            avisos.append(f"material «{m}»: falta su receta en web/mundo/js/materiales/materiales.js")
    sin_uso = [i for i, f in fichas.items() if not f["conjuntos"] and f["familia"] != "cajon"]
    if sin_uso:
        print(f"· {len(sin_uso)} objetos todavía no están en ningún conjunto: {' '.join(sin_uso[:40])}{' …' if len(sin_uso) > 40 else ''}")
    for av in avisos:
        print("⚠ " + av)
    print(f"Catálogo: {len(objetos)} de {META} tipos de objeto · {len(indice)} conjuntos · {time.time() - t0:.1f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
