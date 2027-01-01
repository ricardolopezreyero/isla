# RLR · Isla La Encantada — Ricardo López Reyero
# Fábrica de modelos: construye SÓLO los modelos que se le piden y deja cada uno en su propio archivo
# web/mundo/modelos/<nombre>.glb. Así, cambiar la villa no obliga a rehacer nada más.
#
#   python herramientas/estudio/fabrica.py              → todos
#   python herramientas/estudio/fabrica.py villa suite  → sólo esos
#   python herramientas/estudio/fabrica.py --lista      → nombres disponibles
#   python herramientas/estudio/fabrica.py --cajones    → sólo modelos/cajones.json: qué cajones y puertas se abren (no toca ningún modelo)
import json
import pathlib
import sys
import time

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import bpy  # noqa: E402

import arquitectura  # noqa: E402
import azoteas  # noqa: E402
import base  # noqa: E402
import glb  # noqa: E402
import llegada  # noqa: E402
import tienda_moda  # noqa: E402
import yates  # noqa: E402

_RLR = "Ricardo López Reyero"
SAL = AQUI.parent.parent / "web" / "mundo" / "modelos"
FABRICAS = [arquitectura, yates, azoteas, llegada, tienda_moda]
try:
    import flora  # noqa: E402
    FABRICAS.append(flora)
except ModuleNotFoundError:
    pass


def catalogo():
    c = {}
    for mod in FABRICAS:
        for nombre, f in mod.MODELOS.items():
            c[nombre] = (f, getattr(mod, "BISEL", {}).get(nombre, 0.0))
    return c


def guarda_cajones(nombre, lista, datos):
    """Los cajones y puertas que declaró kit.guarda, en modelos/cajones.json: { muebles: {clave: {clase, fondo, f: frentes}},
    lugares: {modelo: [[clave, x, y, z, rz, lado], …]} }. Los muebles iguales se escriben una sola vez; `lado` = −1 si el
    mueble quedó en espejo. No van en indice.json para que nadie los baje hasta que haga falta (los lee objetos/cajones.js)."""
    lugares = []
    for a in lista:
        m = dict(clase=a["que"], fondo=a["fondo"], f=a["f"])
        clave = next((k for k, v in datos["muebles"].items() if v == m), None)
        if clave is None:
            i = 0
            while f"{m['clase']}.{i}" in datos["muebles"]:
                i += 1
            clave = f"{m['clase']}.{i}"
            datos["muebles"][clave] = m
        lugares.append([clave, a["x"], a["y"], a["z"], a["rz"] + 0.0, a["lado"]])
    if lugares:
        datos["lugares"][nombre] = lugares
    else:
        datos["lugares"].pop(nombre, None)


def lee_cajones():
    ruta = SAL / "cajones.json"
    return json.loads(ruta.read_text()) if ruta.exists() else dict(muebles={}, lugares={})


def escribe_cajones(datos):
    usados = {l[0] for ls in datos["lugares"].values() for l in ls}
    datos = dict(muebles={k: datos["muebles"][k] for k in sorted(usados)}, lugares=dict(sorted(datos["lugares"].items())))
    texto = json.dumps(datos, ensure_ascii=False, separators=(",", ":"))
    (SAL / "cajones.json").write_text(texto.replace('},"', '},\n"').replace(']],"', ']],\n"') + "\n")
    return sum(len(datos["muebles"][l[0]]["f"]) for ls in datos["lugares"].values() for l in ls)


def solo_cajones(cat, pedir):
    """Arma cada modelo sin exportarlo y se queda con sus cajones: segundos, y ni un modelo cambia."""
    datos = lee_cajones()
    for nombre in pedir:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        lista = []
        for P in cat[nombre][0]():
            lista += P._saca_anclas().get("cajones", [])
            P.bm.free()
        guarda_cajones(nombre, lista, datos)
        if lista:
            print(f"✓ {nombre:14s} {len(lista)} muebles, {sum(len(a['f']) for a in lista)} cajones y puertas")
    print(f"cajones.json: {escribe_cajones(datos)} frentes")


def construye(nombre, f, bisel):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    piezas = f()
    obs, info, anclas = [], {}, {}
    for P in piezas:
        if len(P.bm.verts) == 0:
            P.bm.free()
            continue
        # «__fino» = muebles de adentro que sólo se dibujan en el edificio donde uno está (ver js/modelos.js)
        # «__choque» = pisos, muros y barandas que se tocan; si el modelo lo trae, sustituye a la base en los choques y nunca se dibuja
        # «__base» lleva bisel; «__base_lisa» (obra menuda, forros, escaleras) y «__det» no
        ob = P.termina(bisel=bisel if P.nombre.endswith("__base") else 0.0)
        ob.data.calc_loop_triangles()
        for tipo, lista in P.anclas.items():
            anclas.setdefault(tipo, []).extend(lista)
        if len(ob.data.loop_triangles) == 0:
            bpy.data.objects.remove(ob)
            continue
        obs.append(ob)
        if "__choque" in P.nombre:                     # sólo para tocarse: no se dibuja ni cuenta como dibujo
            info["choque"] = len(ob.data.loop_triangles); continue
        clave = "fino" if "__fino" in P.nombre else "det" if "__det" in P.nombre else "base"
        info[clave] = info.get(clave, 0) + len(ob.data.loop_triangles)
    co = [ob.matrix_world @ v.co for ob in obs if "__choque" not in ob.name for v in ob.data.vertices]
    caja = [round(min(c[i] for c in co), 2) for i in range(3)] + [round(max(c[i] for c in co), 2) for i in range(3)]
    ruta = SAL / f"{nombre}.glb"
    for vieja in glb.hojas(ruta)[1:]: vieja.unlink()
    base.exporta_glb(ruta, obs); glb.comprime(ruta); partes = glb.parte(ruta)      # lo pesado, en archivos aparte: se baja hasta que hace falta
    res = dict(tris=info, caja=caja, kb=round(sum(p.stat().st_size for p in glb.hojas(ruta)) / 1024))
    if partes: res["partes"] = partes
    res["cajones"] = anclas.pop("cajones", [])
    if anclas:
        # Puntos útiles para otras capas, en el marco local del modelo (x derecha, y frente, z arriba; rz en grados,
        # 0 = viendo hacia +Y, antihorario visto desde arriba): espejo, apagador, asiento, luz.
        res["anclas"] = anclas
    return res


def main(args):
    cat = catalogo()
    if "--lista" in args:
        print(" ".join(cat))
        return
    pedir = [a for a in args if not a.startswith("-")] or list(cat)
    SAL.mkdir(parents=True, exist_ok=True)
    if "--cajones" in args:
        return solo_cajones(cat, [n for n in pedir if n in cat])
    cajones = lee_cajones()
    indice_ruta = SAL / "indice.json"
    indice = json.loads(indice_ruta.read_text()) if indice_ruta.exists() else {}
    for nombre in pedir:
        if nombre not in cat:
            print(f"✗ no existe el modelo «{nombre}»"); continue
        t = time.time()
        indice[nombre] = construye(nombre, *cat[nombre])
        guarda_cajones(nombre, indice[nombre].pop("cajones"), cajones)
        na = {k: len(v) for k, v in indice[nombre].get("anclas", {}).items()}
        print(f"✓ {nombre:14s} {indice[nombre]['tris']}  {indice[nombre]['kb']} KB  anclas {na}  {time.time() - t:.1f}s")
    texto = json.dumps(dict(sorted(indice.items())), ensure_ascii=False, separators=(",", ":"))
    indice_ruta.write_text(texto.replace('},"', '},\n"'))
    escribe_cajones(cajones)


if __name__ == "__main__":
    main(sys.argv[1:])
