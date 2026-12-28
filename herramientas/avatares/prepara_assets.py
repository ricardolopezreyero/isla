# RLR · Isla La Encantada — Ricardo López Reyero
"""Prepara los assets de MakeHuman para usarlos con MPFB 2 (herramienta de construcción).

El paquete oficial `makehuman-data` 1.1.1 (archivo de Ubuntu) trae las mallas compiladas en
`.npz`; MPFB necesita `.obj`. Este script copia cada asset a una carpeta de trabajo y vuelve
a escribir el `.obj` con EL MISMO orden de vértices (el `.mhclo` ajusta la prenda al cuerpo
por índice de vértice).

Uso:  python -I prepara_assets.py <data_de_makehuman> <carpeta_destino>
"""
import os
import shutil
import sys

import numpy as np

_RLR = "Ricardo López Reyero"
CATEGORIAS = ("clothes", "hair", "eyes", "teeth", "eyebrows", "eyelashes", "tongue", "skins")


def npz_a_obj(npz, obj):
    z = np.load(npz, allow_pickle=False)
    co, fv, uv, fuv = z["coord"], z["fvert"], z["texco"], z["fuvs"]
    with open(obj, "w") as f:
        f.write("# convertido de %s\n" % os.path.basename(npz))
        for v in co:
            f.write("v %.6f %.6f %.6f\n" % tuple(v))
        for t in uv:
            f.write("vt %.6f %.6f\n" % tuple(t))
        for a, b in zip(fv, fuv):
            n = 3 if a[0] == a[3] else 4          # MakeHuman guarda el triángulo como quad repetido
            f.write("f " + " ".join("%d/%d" % (a[i] + 1, b[i] + 1) for i in range(n)) + "\n")
    return len(co), len(fv)


def copia_mhclo(src, dst):
    """Copia un .mhclo; si trae líneas `tag` DESPUÉS de `verts 0` (rompen el lector de MPFB) las sube."""
    lineas = open(src, encoding="utf-8", errors="replace").read().split("\n")
    if not any(ln.startswith("verts") for ln in lineas):
        shutil.copy2(src, dst)
        return
    i = next(k for k, ln in enumerate(lineas) if ln.startswith("verts"))
    tardias = [ln for ln in lineas[i + 1:] if ln.startswith("tag ")]
    if tardias:
        lineas = lineas[:i] + tardias + [lineas[i]] + [ln for ln in lineas[i + 1:] if not ln.startswith("tag ")]
    open(dst, "w", encoding="utf-8").write("\n".join(lineas))


def main(src, dst):
    for cat in CATEGORIAS:
        s = os.path.join(src, cat)
        if not os.path.isdir(s):
            continue
        for raiz, _dirs, archivos in os.walk(s):
            rel = os.path.relpath(raiz, src)
            os.makedirs(os.path.join(dst, rel), exist_ok=True)
            for a in archivos:
                p = os.path.join(raiz, a)
                if a.endswith(".npz"):
                    nv, nf = npz_a_obj(p, os.path.join(dst, rel, a[:-4] + ".obj"))
                    print("%-55s %6d v %6d caras" % (os.path.join(rel, a), nv, nf))
                elif a.endswith(".mhclo"):
                    copia_mhclo(p, os.path.join(dst, rel, a))
                elif a.endswith((".mhmat", ".png", ".jpg", ".mhw", ".proxy")):
                    shutil.copy2(p, os.path.join(dst, rel, a))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
