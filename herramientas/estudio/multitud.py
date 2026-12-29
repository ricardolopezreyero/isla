# RLR · Isla La Encantada — Ricardo López Reyero
# La MULTITUD: la versión ligera de cada persona de modelos/gente/pNN.glb, para dibujar a toda la isla en una sola llamada.
# De cada cuerpo saca dos mallas chicas con el color ya en los vértices (sin texturas), su esqueleto y los dos clips.
# De cerca se ve la persona completa (capa_gente.js); de lejos, ésta. También es la que da la sombra de todos.
#   python3 herramientas/estudio/multitud.py        (~20 s; se corre después de cambiar cualquier pNN.glb)
#   necesita: pip install numpy pillow opencv-python-headless meshoptimizer
# Sale: web/mundo/modelos/gente/multitud.glb  mallas «p01.0» (cerca) y «p01.1» (lejos)
#       web/mundo/modelos/gente/multitud.json huesos, pose de reposo y clips
import ctypes, io, json, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image
import cv2
from meshoptimizer import simplifier
import glb
from glb import abre, lee

_RLR = "Ricardo López Reyero"
DIR = Path(__file__).resolve().parents[2] / "web/mundo/modelos/gente"
TRIS = (3000, 1300)                                                      # triángulos de cada nivel
ZONA = {"camisa": 1, "vestido": 1, "pantalon": 2, "falda": 2, "vivo": 3}    # quién se tiñe con el color de cada persona
FUERA = {"armazon", "cristal", "placa", "bordado"}


# se llama directo a la biblioteca en C: la envoltura de Python de esta versión declara mal los argumentos
reduce = ctypes.CDLL(simplifier.lib._name).meshopt_simplifyWithAttributes
_f, _u = (np.ctypeslib.ndpointer(t, flags="C") for t in (np.float32, np.uint32)); _s = ctypes.c_size_t
reduce.argtypes = [_u, _u, _s, _f, _s, _s, _f, _s, _f, _s, ctypes.c_void_p, _s, ctypes.c_float, ctypes.c_uint, ctypes.c_void_p]; reduce.restype = _s


def imagen(j, B, tex):
    t = j["textures"][tex]; k = t.get("source", t.get("extensions", {}).get("EXT_texture_webp", {}).get("source"))
    v = j["bufferViews"][j["images"][k]["bufferView"]]; o = v.get("byteOffset", 0)
    im = Image.open(io.BytesIO(B[o:o + v["byteLength"]])).convert("RGBA")
    return im


def muestrea(im, uv, radio):
    """Color promedio alrededor de cada vértice (lo que se alcanza a ver de lejos), sin que se cuele lo transparente."""
    a = np.asarray(im, np.float32) / 255; al = a[..., 3:]; c = np.concatenate([a[..., :3] * al, al], 2)
    c = cv2.blur(c, (2 * radio + 1, 2 * radio + 1))
    h, w = c.shape[:2]; x = np.clip((uv[:, 0] % 1) * w, 0, w - 1).astype(int); y = np.clip((uv[:, 1] % 1) * h, 0, h - 1).astype(int)
    s = c[y, x]; return s[:, :3] / np.maximum(s[:, 3:], 1e-3), a[y, x, 3]


def cercano(a, b, vale=None):
    """Para cada punto de a, el más cercano de b (y a qué distancia al cuadrado). vale(trozo de a) → a quiénes de b puede mirar."""
    k, d2 = np.zeros(len(a), int), np.full(len(a), np.inf); b = b.astype(np.float32); bb = (b ** 2).sum(1)
    for q in np.array_split(np.arange(len(a)), max(1, len(a) // 1000)):
        c = a[q].astype(np.float32); d = (c ** 2).sum(1)[:, None] + bb - 2 * c @ b.T
        if vale is not None: d = np.where(vale(q), d, np.inf)
        k[q] = d.argmin(1); d2[q] = d[np.arange(len(q)), k[q]]
    return k, np.maximum(d2, 0)


def bajo_la_ropa(p, n, z, cerca=0.035, mete=0.014, anillo=0.07):
    """Con pocos triángulos la piel y la prenda se cruzan. La piel tapada se hunde, y la que queda a más de `anillo` de la orilla, se quita."""
    piel, tela = np.nonzero(z == 0)[0], np.nonzero(z > 0)[0]; sal, tapada = p.copy(), np.zeros(len(p), bool)
    if not len(tela): return sal, tapada
    k, d2 = cercano(p[piel], p[tela], lambda q: n[piel[q]] @ n[tela].T > 0.3)      # sólo la cara de afuera de la tela, no su forro
    dentro = (d2 < cerca ** 2) & (((p[piel] - p[tela[k]]) * n[tela[k]]).sum(1) < -0.0008)
    dentro &= p[piel, 1] < 0.72 * p[:, 1].max()                                    # en el escote la piel ya termina en la orilla: hundirla abre rendijas
    if dentro.any() and not dentro.all():
        hondo = np.sqrt(cercano(p[piel[dentro]], p[piel[~dentro]])[1]); q = piel[dentro]
        sal[q] -= n[tela[k[dentro]]] * (mete * np.clip(hondo / 0.03, 0.12, 1))[:, None]; tapada[q[hondo > anillo]] = True
    return sal, tapada


def cuerpo(f):
    j, B = abre(f); P = {k: [] for k in "p n c z b w".split()}; I = []; nv = 0
    malla = next(n["mesh"] for n in j["nodes"] if "skin" in n)
    for pr in j["meshes"][malla]["primitives"]:
        m = j["materials"][pr["material"]]; nom = m["name"]
        if nom in FUERA: continue
        at = pr["attributes"]; p, n, uv = (lee(j, B, at[k]) for k in ("POSITION", "NORMAL", "TEXCOORD_0")); i = lee(j, B, pr["indices"]).reshape(-1, 3).astype(np.int64)
        pbr = m["pbrMetallicRoughness"]; z = lee(j, B, at["_ZONA"]) if "_ZONA" in at else np.tile([0, 0, 1.0], (len(p), 1))
        if "baseColorTexture" in pbr:
            im = imagen(j, B, pbr["baseColorTexture"]["index"]); c, al = muestrea(im, uv, 3 if nom in ("cabeza", "pelo") else 6)
        else: c, al = np.ones((len(p), 3)), np.ones(len(p))
        if nom not in ZONA: c = c * (np.array(pbr.get("baseColorFactor", [1, 1, 1, 1])[:3]) ** (1 / 2.2))
        som = z[:, 2:3]
        if nom == "pelo": i = i[(al[i].mean(1) > 0.38) & (z[i, 0].mean(1) < 0.5)]; c = c * 0.92
        c = c * (0.72 + 0.28 * som) ** (1 / 2.2)                                    # la sombra propia (pliegues, axilas), suave: es luz, no pintura
        for k, v in zip("pncbw", (p, n, c, lee(j, B, at["JOINTS_0"]), lee(j, B, at["WEIGHTS_0"]))): P[k].append(v)
        P["z"].append(np.full((len(p), 1), ZONA.get(nom, 0))); I.append(i + nv); nv += len(p)
    P = {k: np.concatenate(v) for k, v in P.items()}; I = np.concatenate(I)
    P["p"], tapada = bajo_la_ropa(P["p"], P["n"], P["z"][:, 0]); I = I[~tapada[I].all(1)]
    # suelda lo repetido (misma posición, zona y casi mismo color) para que la reducción no abra costuras
    llave = np.round(np.concatenate([P["p"] * 4000, P["z"] * 10, P["c"] * 12], 1)).astype(np.int64)
    _, uno, inv = np.unique(llave, axis=0, return_index=True, return_inverse=True); inv = inv.ravel()
    nn = np.zeros((len(uno), 3)); np.add.at(nn, inv, P["n"]); nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9
    P = {k: v[uno] for k, v in P.items()}; P["n"] = nn; I = inv[I]; I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]
    niveles = []
    at = np.concatenate([P["n"], P["c"], P["z"]], 1).astype(np.float32).copy(order="C"); pos = P["p"].astype(np.float32).copy(order="C")
    cuello = np.percentile(pos[:, 1], 99.9) - 0.30; alto = pos[:, 1] > cuello          # la cabeza pesa el doble al reducir: es lo que se reconoce de lejos
    pos[alto, 1] = cuello + (pos[alto, 1] - cuello) * 2.0; k = 1 + np.clip((P["p"][:, 1] - cuello) / 0.10, 0, 1); pos[:, 0] *= k; pos[:, 2] *= k
    for meta in TRIS:
        sal = np.zeros(I.size, np.uint32); src = I.astype(np.uint32).ravel()
        k = reduce(sal, src, src.size, pos, len(pos), 12, at, at.strides[0], np.array([0.25] * 3 + [0.8] * 3 + [1.0], np.float32), 7, None, min(meta * 3, src.size), 0.06, 0, None)
        t = sal[:k]; vivos, r = np.unique(t, return_inverse=True); niveles.append(({q: v[vivos] for q, v in P.items()}, r.ravel().astype(np.uint16)))
    # esqueleto en reposo
    s = j["skins"][0]; ju = s["joints"]; padre = {h: k for k, n in enumerate(j["nodes"]) for h in n.get("children", [])}
    nd = [j["nodes"][k] for k in ju]; raiz = padre.get(ju[0]); rr = lambda a: [round(float(x), 5) for x in a]
    while raiz is not None:
        n = j["nodes"][raiz]
        if any(k in n for k in ("rotation", "scale", "matrix", "translation")): print("  OJO: la raíz del esqueleto trae transformación en", f.name, n)
        raiz = padre.get(raiz)
    datos = {"t": rr(np.array([n.get("translation", [0, 0, 0]) for n in nd]).ravel()), "r": rr(np.array([n.get("rotation", [0, 0, 0, 1]) for n in nd]).ravel()), "inv": rr(lee(j, B, s["inverseBindMatrices"]).ravel())}
    return j, B, niveles, datos, [n["name"] for n in nd], [ju.index(padre[k]) if padre.get(k) in ju else -1 for k in ju]


def clips(j, B, cada=3):
    """Los clips, a 10 cuadros por segundo el reposo y 30 la caminata (así vienen de suaves)."""
    out = {}
    for a in j["animations"]:
        d = {}
        for c in a["channels"]:
            s = a["samplers"][c["sampler"]]; t = lee(j, B, s["input"]).ravel(); v = lee(j, B, s["output"]); q = c["target"]["path"]
            if s.get("interpolation") == "CUBICSPLINE": v = v.reshape(len(t), 3, -1)[:, 1]
            if len(t) > 120: k = np.unique(np.r_[0:len(t):cada, len(t) - 1]); t, v = t[k], v[k]
            if q == "scale" or np.ptp(v, 0).max() < 1e-5 and len(t) > 1: t, v = t[:1], v[:1]
            if q != "scale": d[f'{j["nodes"][c["target"]["node"]]["name"]}.{ {"rotation": "quaternion", "translation": "position"}[q]}'] = [[round(float(x), 4) for x in t], [round(float(x), 4) for x in np.asarray(v).ravel()]]
        out[a["name"]] = d
    return out


def main():
    ficha = {p["id"]: p for p in json.loads((DIR / "gente.json").read_text())["personas"]}
    J = {"asset": {"version": "2.0", "generator": "Isla · multitud.py"}, "scene": 0, "scenes": [{"nodes": []}], "nodes": [], "meshes": [], "accessors": [], "bufferViews": [], "buffers": [{}]}; bufs = []; tam = 0
    def vista(a, tipo, comp, norm=False, destino=34962, mm=False):
        nonlocal tam
        d = a.tobytes(); d += b"\0" * (-len(d) % 4); J["bufferViews"].append({"buffer": 0, "byteOffset": tam, "byteLength": len(d), "target": destino}); bufs.append(d); tam += len(d)
        x = {"bufferView": len(J["bufferViews"]) - 1, "componentType": comp, "count": len(a), "type": tipo}
        if norm: x["normalized"] = True
        if mm: x["min"] = a.min(0).tolist(); x["max"] = a.max(0).tolist()
        J["accessors"].append(x); return len(J["accessors"]) - 1
    D = {"nota": "Lo hace herramientas/estudio/multitud.py", "cuerpos": {}, "clips": {}}
    for f in sorted(DIR.glob("p[0-9][0-9].glb")):
        j, B, niv, datos, huesos, padres = cuerpo(f); id_ = f.stem; sexo = ficha[id_]["sexo"]
        D.setdefault("huesos", huesos); D.setdefault("padres", padres); assert huesos == D["huesos"] and padres == D["padres"]
        if sexo not in D["clips"]: D["clips"][sexo] = clips(j, B)
        D["cuerpos"][id_] = {"sexo": sexo, **datos}
        for k, (P, i) in enumerate(niv):
            col = np.concatenate([np.clip(P["c"], 0, 1) * 255, P["z"] * 60], 1).round().astype(np.uint8)
            pes = P["w"] / P["w"].sum(1, keepdims=True); pes = np.round(pes * 255).astype(int); pes[np.arange(len(pes)), pes.argmax(1)] += 255 - pes.sum(1)
            J["meshes"].append({"name": f"{id_}.{k}", "primitives": [{"attributes": {
                "POSITION": vista(P["p"].astype("<f4"), "VEC3", 5126, mm=True), "NORMAL": vista(P["n"].astype("<f4"), "VEC3", 5126), "COLOR_0": vista(col, "VEC4", 5121, True),
                "JOINTS_0": vista(P["b"].astype(np.uint8), "VEC4", 5121), "WEIGHTS_0": vista(pes.astype(np.uint8), "VEC4", 5121, True)},
                "indices": vista(i.astype("<u2"), "SCALAR", 5123, destino=34963)}]})
            J["nodes"].append({"name": f"{id_}.{k}", "mesh": len(J["meshes"]) - 1}); J["scenes"][0]["nodes"].append(len(J["nodes"]) - 1)
        print(id_, sexo, [(len(i) // 3, len(P["p"])) for P, i in niv])
    J["buffers"][0]["byteLength"] = tam; bin_ = b"".join(bufs); js = json.dumps(J, separators=(",", ":")).encode(); js += b" " * (-len(js) % 4)
    (DIR / "multitud.glb").write_bytes(struct.pack("<4sIIII", b"glTF", 2, 28 + len(js) + len(bin_), len(js), 0x4E4F534A) + js + struct.pack("<II", len(bin_), 0x004E4942) + bin_)
    (DIR / "multitud.json").write_text(json.dumps(D, ensure_ascii=False, separators=(",", ":")))
    glb.comprime(DIR / "multitud.glb")
    print("multitud.glb", (DIR / "multitud.glb").stat().st_size // 1024, "KB · multitud.json", (DIR / "multitud.json").stat().st_size // 1024, "KB")


if __name__ == "__main__": sys.exit(main())
