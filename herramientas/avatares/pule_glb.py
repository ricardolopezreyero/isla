# RLR · Isla La Encantada — Ricardo López Reyero
"""Pulido final del GLB que escribe Blender: modos de transparencia, brillo de tela, créditos y metadatos.

  python -I pule_glb.py <entrada.glb> [<salida.glb>] [--meta <medidas.json>]

No toca geometría ni animación: sólo el bloque JSON del contenedor GLB.
"""
import json
import struct
import sys

_RLR = "Ricardo López Reyero"
CREDITO = ("Isla La Encantada — Ricardo López Reyero. Base humana: MakeHuman/MPFB (assets CC0). "
           "Animación: Microsoft Rocketbox (MIT). Ver CREDITOS.md")


def lee(ruta):
    d = open(ruta, "rb").read()
    assert d[:4] == b"glTF"
    n = struct.unpack("<I", d[12:16])[0]
    return json.loads(d[20:20 + n]), d[20 + n:]


def escribe(ruta, j, resto):
    js = json.dumps(j, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    js += b" " * ((4 - len(js) % 4) % 4)
    total = 12 + 8 + len(js) + len(resto)
    with open(ruta, "wb") as f:
        f.write(b"glTF" + struct.pack("<II", 2, total))
        f.write(struct.pack("<I", len(js)) + b"JSON" + js)
        f.write(resto)


def pule(j, meta=None):
    for m in j.get("materials", []):
        n = m.get("name", "")
        ext = m.setdefault("extensions", {})
        if n == "pelo":                         # recorte por alfa: se ordena bien con el resto de la escena
            m["alphaMode"], m["alphaCutoff"], m["doubleSided"] = "MASK", 0.33, True
        elif n in ("cejas", "pestanas"):
            m["alphaMode"], m["doubleSided"] = "BLEND", True
        if "KHR_materials_sheen" in ext:        # Blender exporta el color sin el peso: se deja un velo tenue
            v = [0.10, 0.075, 0.065] if n == "piel" else [0.22, 0.22, 0.22]
            ext["KHR_materials_sheen"]["sheenColorFactor"] = v
        if n == "cornea":
            ext["KHR_materials_transmission"] = {"transmissionFactor": 1.0}
            ext.pop("KHR_materials_specular", None)
            m["pbrMetallicRoughness"]["roughnessFactor"] = 0.04
        if not ext:
            m.pop("extensions")
    for nodo in j.get("nodes", []):            # cada malla toma el nombre de su nodo (cuerpo, pelo, ropa…)
        if "mesh" in nodo:
            j["meshes"][nodo["mesh"]]["name"] = nodo["name"]
    j["asset"]["copyright"] = CREDITO
    j["asset"]["generator"] = "herramientas/avatares/construye.py (Blender " + j["asset"].get("generator", "") + ")"
    if meta:
        j["asset"]["extras"] = {"avatar": meta, "_RLR": _RLR}
    return j


if __name__ == "__main__":
    a = sys.argv[1:]
    meta = None
    if "--meta" in a:
        i = a.index("--meta")
        meta = json.load(open(a[i + 1], encoding="utf-8"))
        del a[i:i + 2]
    j, resto = lee(a[0])
    escribe(a[1] if len(a) > 1 else a[0], pule(j, meta), resto)
    print("pulido:", a[1] if len(a) > 1 else a[0])
