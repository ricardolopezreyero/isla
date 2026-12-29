# RLR · Isla La Encantada — Ricardo López Reyero
# Fábrica de modelos: construye SÓLO los modelos que se le piden y deja cada uno en su propio archivo
# web/mundo/modelos/<nombre>.glb. Así, cambiar la villa no obliga a rehacer nada más.
#
#   python herramientas/estudio/fabrica.py              → todos
#   python herramientas/estudio/fabrica.py villa suite  → sólo esos
#   python herramientas/estudio/fabrica.py --lista      → nombres disponibles
import json
import pathlib
import sys
import time

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import bpy  # noqa: E402

import arquitectura  # noqa: E402
import base  # noqa: E402
import glb  # noqa: E402
import yates  # noqa: E402

_RLR = "Ricardo López Reyero"
SAL = AQUI.parent.parent / "web" / "mundo" / "modelos"
FABRICAS = [arquitectura, yates]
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
    base.exporta_glb(ruta, obs); glb.comprime(ruta)
    res = dict(tris=info, caja=caja, kb=round(ruta.stat().st_size / 1024))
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
    indice_ruta = SAL / "indice.json"
    indice = json.loads(indice_ruta.read_text()) if indice_ruta.exists() else {}
    for nombre in pedir:
        if nombre not in cat:
            print(f"✗ no existe el modelo «{nombre}»"); continue
        t = time.time()
        indice[nombre] = construye(nombre, *cat[nombre])
        na = {k: len(v) for k, v in indice[nombre].get("anclas", {}).items()}
        print(f"✓ {nombre:14s} {indice[nombre]['tris']}  {indice[nombre]['kb']} KB  anclas {na}  {time.time() - t:.1f}s")
    texto = json.dumps(dict(sorted(indice.items())), ensure_ascii=False, separators=(",", ":"))
    indice_ruta.write_text(texto.replace('},"', '},\n"'))


if __name__ == "__main__":
    main(sys.argv[1:])
