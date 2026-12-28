# RLR · Isla La Encantada — Ricardo López Reyero
"""Vuelve a exportar el GLB de un avatar ya construido (sin rehacerlo).

  python -I reexporta.py <avatar.blend> <medidas.json> <salida.glb>
"""
import json
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_RLR = "Ricardo López Reyero"

if __name__ == "__main__":
    blend, medidas, glb = sys.argv[1:4]
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))
    import construye
    med = json.load(open(medidas, encoding="utf-8"))
    claves = ("nombre", "sexo", "cara", "cuerpo", "en_pose", "triangulos", "huesos", "blendshapes", "receta", "clips")
    construye.exporta(glb, {k: med[k] for k in claves if k in med})
