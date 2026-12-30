#!/usr/bin/env python3
# RLR · Isla La Encantada — Ricardo López Reyero
# Los modelos .glb: abrirlos y comprimirlos (Meshopt). Todas las fábricas terminan aquí y todas las herramientas leen con `abre`.
#   python3 herramientas/estudio/glb.py            comprime los que falten (los ya comprimidos ni los toca)
#   python3 herramientas/estudio/glb.py villa.glb  sólo ése, y dice cuánto pesa
#   python3 herramientas/estudio/glb.py --parte     reparte los edificios pesados en archivos: lo que se ve de lejos (villa.glb), sus muebles
#                                                   (villa.det.glb) y lo de adentro (villa.fino.glb), para bajar cada cosa hasta que hace falta.
#                                                   `abre("villa.glb")` los vuelve a juntar: ninguna herramienta se entera
# Las medidas se redondean a una rejilla fina y siempre la misma (medio milímetro en edificios, un octavo en lo chico) y se
# empacan. Al abrirlos en el navegador salen números normales: ninguna capa se entera de que venían comprimidos.
#   necesita: pip install numpy meshoptimizer
import ctypes, json, struct, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from meshoptimizer import simplifier

_RLR = "Ricardo López Reyero"
MOD = Path(__file__).resolve().parents[2] / "web/mundo/modelos"
EXT = "KHR_meshopt_compression"
PARTES, APARTE = ("det", "fino"), 140_000                    # lo que puede ir en su propio archivo · desde cuántos bytes conviene
TIPO = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
N = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
# a qué rejilla se redondea cada cosa, en potencias de dos (−11 = medio milímetro)
PASO = {"NORMAL": -8, "TEXCOORD_0": -12, "WEIGHTS_0": -11, "rotation": -15, "translation": -14, "scale": -14}
PASO_POS = {"edificio": -11, "chico": -13}

_c = ctypes.CDLL(simplifier.lib._name); _s, _p = ctypes.c_size_t, ctypes.c_void_p          # la envoltura de Python declara mal algunos argumentos: se llama directo


def _f(nombre, *args, da=_s):
    f = getattr(_c, "meshopt_" + nombre); f.argtypes = args; f.restype = da; return f


_vtope, _vpon = _f("encodeVertexBufferBound", _s, _s), _f("encodeVertexBufferLevel", _p, _s, _p, _s, _s, ctypes.c_int, ctypes.c_int)
_itope, _ipon = _f("encodeIndexBufferBound", _s, _s), _f("encodeIndexBuffer", _p, _s, _p, _s)
_exp, _unexp = _f("encodeFilterExp", _p, _s, _s, ctypes.c_int, _p, ctypes.c_int, da=None), _f("decodeFilterExp", _p, _s, _s, da=None)
_vlee, _ilee = _f("decodeVertexBuffer", _p, _s, _s, _p, _s, da=ctypes.c_int), _f("decodeIndexBuffer", _p, _s, _s, _p, _s, da=ctypes.c_int)
_cache, _orden = _f("optimizeVertexCache", _p, _p, _s, _s, da=None), _f("optimizeVertexFetchRemap", _p, _p, _s, _s)
_f("encodeIndexVersion", ctypes.c_int, da=None)(1)


def _crudo(b):
    L = struct.unpack("<I", b[12:16])[0]; return json.loads(b[20:20 + L]), b[28 + L:]


def _junta(j, trozos):
    """trozos: bytes de cada bufferView, en orden. Arma el archivo."""
    B = bytearray()
    for v, t in zip(j["bufferViews"], trozos):
        B += b"\0" * (-len(B) % 4); d = v.get("extensions", {}).get(EXT, v); d["byteOffset"] = len(B); d["byteLength"] = len(t); B += t
    B += b"\0" * (-len(B) % 4); j["buffers"][0] = {"byteLength": len(B)}
    x = json.dumps(j, ensure_ascii=False, separators=(",", ":")).encode(); x += b" " * (-len(x) % 4)
    return struct.pack("<4sIIII", b"glTF", 2, 28 + len(x) + len(B), len(x), 0x4E4F534A) + x + struct.pack("<II", len(B), 0x004E4942) + bytes(B)


def hojas(ruta):
    """Los archivos en que está repartido un modelo: el suyo y, si los tiene, los de sus partes."""
    ruta = Path(ruta); return [ruta, *(p for q in PARTES if (p := ruta.with_name(f"{ruta.stem}.{q}.glb")).exists())]


def huella(ruta):
    """Todos sus bytes, para saber si el modelo cambió."""
    return b"".join(p.read_bytes() for p in hojas(ruta))


def abre(ruta):
    """(json, bytes) de un .glb entero, ya descomprimido: se lee como cualquier glTF sencillo."""
    (j, B), *mas = [_abre(p) for p in hojas(ruta)]
    for k, C in mas:
        B += b"\0" * (-len(B) % 4); n = {q: len(j[q]) for q in ("bufferViews", "accessors", "materials", "meshes", "nodes")}
        for v in k["bufferViews"]: v["byteOffset"] += len(B)
        for a in k["accessors"]: a["bufferView"] += n["bufferViews"]
        for m in k["meshes"]:
            for p in m["primitives"]: p["attributes"] = {c: i + n["accessors"] for c, i in p["attributes"].items()}; p["indices"] += n["accessors"]; p["material"] += n["materials"]
        for d in k["nodes"]: d["mesh"] += n["meshes"]
        for q in n: j[q] += k[q]
        j["scenes"][0]["nodes"] += [i + n["nodes"] for i in k["scenes"][0]["nodes"]]; B += C; j["buffers"][0]["byteLength"] = len(B)
    return j, B


def _abre(ruta):
    j, B = _crudo(Path(ruta).read_bytes())
    if EXT not in j.get("extensionsUsed", []): return j, B
    sal = bytearray()
    for v in j["bufferViews"]:
        e = v.get("extensions", {}).pop(EXT, None); sal += b"\0" * (-len(sal) % 4)
        if e:
            t = B[e["byteOffset"]:e["byteOffset"] + e["byteLength"]]; n, s = e["count"], e["byteStride"]; d = np.empty(n * s, np.uint8)
            r = _ilee(d.ctypes.data, n, s, t, len(t)) if e["mode"] == "TRIANGLES" else _vlee(d.ctypes.data, n, s, t, len(t))
            if r: raise ValueError(f"{ruta}: bloque dañado")
            if e.get("filter") == "EXPONENTIAL": _unexp(d.ctypes.data, n, s)
            t = d.tobytes(); v.pop("extensions", None)
        else: t = B[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]]
        v["byteOffset"], v["byteLength"], v["buffer"] = len(sal), len(t), 0; sal += t
    j["buffers"] = [{"byteLength": len(sal)}]
    for k in ("extensionsUsed", "extensionsRequired"):
        if k in j: j[k] = [x for x in j[k] if x != EXT] or j.pop(k) and []
        if k in j and not j[k]: del j[k]
    return j, bytes(sal)


def lee(j, B, i, normaliza=True):
    """El accessor i como arreglo [cuántos, componentes]."""
    a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; n = N[a["type"]]; t = np.dtype(TIPO[a["componentType"]])
    o = v.get("byteOffset", 0) + a.get("byteOffset", 0); s = v.get("byteStride", 0) or t.itemsize * n
    d = np.ndarray((a["count"], n), t, B, o, (s, t.itemsize)).copy()
    return d / np.iinfo(t).max if normaliza and a.get("normalized") else d


def gestos(j, B, i):
    """Un accessor «sparse» (la cara al sonreír o parpadear): (qué vértices, cuánto se mueve cada uno)."""
    a = j["accessors"][i]; q = a["sparse"]; r = []
    for x, t, n in ((q["indices"], q["indices"]["componentType"], 1), (q["values"], a["componentType"], N[a["type"]])):
        o = j["bufferViews"][x["bufferView"]].get("byteOffset", 0) + x.get("byteOffset", 0); r.append(np.frombuffer(B, TIPO[t], q["count"] * n, o).reshape(-1, n))
    return r


def _bloque(d, paso=None):
    """Un arreglo [n, comp] → (bytes, ficha de la extensión)."""
    n = len(d)
    if d.dtype.kind == "f":
        d = np.ascontiguousarray(d, np.float32); tope = float(np.abs(d).max()) if d.size else 0
        bits = int(np.clip(np.ceil(np.log2(max(tope, 1.0) * 1.0001)) - paso + 1, 2, 24)); s = d.shape[1] * 4
        d = (np.round(d / 2.0 ** paso) * 2.0 ** paso).astype(np.float32); q = np.empty(n * s, np.uint8)
        _exp(q.ctypes.data, n, s, bits, d.ctypes.data, 2); filtro = {"filter": "EXPONENTIAL"}
    else:
        s = -(-d.shape[1] * d.itemsize // 4) * 4; q = np.zeros((n, s // d.itemsize), d.dtype); q[:, :d.shape[1]] = d; q = np.ascontiguousarray(q); filtro = {}
    tope = _vtope(n, s); b = ctypes.create_string_buffer(tope); k = _vpon(b, tope, q.ctypes.data, n, s, 3, 1)
    return b.raw[:k], dict(buffer=0, byteStride=s, count=n, mode="ATTRIBUTES", **filtro), n * s


def comprime(ruta):
    """Comprime el archivo en su lugar. Si ya lo estaba no hace nada. Devuelve (antes, después) en bytes."""
    ruta = Path(ruta); crudo = ruta.read_bytes(); j, B = _crudo(crudo)
    if EXT in j.get("extensionsUsed", []) or not j.get("meshes"): return len(crudo), len(crudo)
    j0 = json.loads(json.dumps(j))
    pos = PASO_POS["edificio" if ruta.parent == MOD else "chico"]
    vistas, trozos, hechos = [], [], {}
    def vista(t, e=None, largo=0, **mas):
        vistas.append({"buffer": 0, **({"byteLength": largo, "extensions": {EXT: e}} if e else {}), **mas}); trozos.append(t); return len(vistas) - 1
    def pon(i, d, clave, objetivo=None):
        a = j["accessors"][i]; t, e, largo = _bloque(d, pos if clave == "POSITION" else PASO.get(clave, -12)); s = e["byteStride"]
        a["bufferView"] = vista(t, e, largo, **({"byteStride": s, "target": 34962} if objetivo else {})); a.pop("byteOffset", None); hechos[i] = 2.0 ** (pos if clave == "POSITION" else PASO.get(clave, -12))
        if "min" in a and d.dtype.kind == "f": r = (np.round(d / 2.0 ** pos) * 2.0 ** pos).astype(np.float32); a["min"], a["max"] = r.min(0).tolist(), r.max(0).tolist()
    usos = {}
    for m in j["meshes"]:
        for p in m["primitives"]:
            for i in [*p["attributes"].values(), p.get("indices")]: usos[i] = usos.get(i, 0) + 1
    A = {i: lee(j, B, i, False) for i, a in enumerate(j["accessors"]) if "bufferView" in a}
    for m in j["meshes"]:
        for p in m["primitives"]:
            at, ii = p["attributes"], p.get("indices"); nv = len(A[at["POSITION"]])
            solo = ii is not None and p.get("mode", 4) == 4 and all(usos[i] == 1 for i in [*at.values(), ii]) and not p.get("targets")
            if solo:                                         # triángulos y vértices en el orden que mejor aprovecha la gráfica (y que mejor se comprime)
                ix = np.ascontiguousarray(A[ii].ravel(), np.uint32); o = np.empty_like(ix); _cache(o.ctypes.data, ix.ctypes.data, len(ix), nv)
                r = np.empty(nv, np.uint32); k = _orden(r.ctypes.data, o.ctypes.data, len(o), nv); A[ii] = r[o][:, None]
                va = r != 0xFFFFFFFF
                for i in at.values(): d = np.empty((k, A[i].shape[1]), A[i].dtype); d[r[va]] = A[i][va]; A[i] = d; j["accessors"][i]["count"] = k
                nv = k
            for clave, i in at.items():
                if i not in hechos: pon(i, A[i], clave, True)
            if ii is not None and ii not in hechos and p.get("mode", 4) == 4:
                ix = np.ascontiguousarray(A[ii].ravel(), np.uint32); tope = _itope(len(ix), nv); b = ctypes.create_string_buffer(tope); k = _ipon(b, tope, ix.ctypes.data, len(ix))
                s = 2 if nv < 65536 else 4; a = j["accessors"][ii]; a["componentType"] = 5123 if s == 2 else 5125; a.pop("byteOffset", None); hechos[ii] = 1
                a["bufferView"] = vista(b.raw[:k], dict(buffer=0, byteStride=s, count=len(ix), mode="TRIANGLES"), len(ix) * s, target=34963)
    for an in j.get("animations", []):
        for c in an["channels"]:
            i = an["samplers"][c["sampler"]]["output"]
            if i not in hechos and A[i].dtype.kind == "f": pon(i, A[i], c["target"]["path"])
    for i, a in enumerate(j["accessors"]):                   # lo demás (tiempos, matrices de reposo) va tal cual
        if i in A and i not in hechos: a["bufferView"] = vista(np.ascontiguousarray(A[i]).tobytes()); vistas[-1]["byteLength"] = A[i].nbytes; a.pop("byteOffset", None)
    for im in j.get("images", []):
        if "bufferView" in im: v = j["bufferViews"][im["bufferView"]]; o = v.get("byteOffset", 0); im["bufferView"] = vista(B[o:o + v["byteLength"]])
    caras = {i: gestos(j, B, i) for i, a in enumerate(j["accessors"]) if "sparse" in a}
    for i, (cuales, cuanto) in caras.items():
        x = j["accessors"][i]["sparse"]; t, f, largo = _bloque(cuanto, pos - 2)
        x["indices"] = {"bufferView": vista(cuales.tobytes()), "componentType": x["indices"]["componentType"]}; vistas[-1]["byteLength"] = cuales.nbytes
        x["values"] = {"bufferView": vista(t, f, largo)}
    # el buffer 1 no existe de verdad: es lo que ocuparía sin comprimir (lo pide la norma)
    fin = 0
    for v in vistas:
        if "extensions" in v: v["buffer"], v["byteOffset"] = 1, fin; fin += -(-v["byteLength"] // 4) * 4
    j["bufferViews"] = vistas; j["buffers"] = [{}, {"byteLength": fin, "extensions": {EXT: {"fallback": True}}}]
    for k in ("extensionsUsed", "extensionsRequired"): j[k] = sorted({*j.get(k, []), EXT})
    sal = _junta(j, trozos); ruta.write_bytes(sal)
    # comprobación: se vuelve a abrir y todo debe estar en su lugar (si algo se perdió, se deja el original)
    try:
        j2, B2 = abre(ruta)
        for i in A:
            d, o = lee(j2, B2, i, False), A[i]; assert len(d) == len(o), i
            if d.shape[1] == 1 and d.dtype.kind == "u" and len(d) % 3 == 0 and i in usos: d, o = (np.sort(x.reshape(-1, 3).astype(int), 1) for x in (d, o))   # el códec puede girar los triángulos
            assert np.abs(d.astype(float) - o).max(initial=0) <= hechos.get(i, 0) * 1.01, (i, j["accessors"][i]["type"])
        for i, (cuales, cuanto) in caras.items(): c, d = gestos(j2, B2, i); assert (c == cuales).all() and np.abs(d - cuanto).max(initial=0) < 1e-3, i
        for a, b in zip(j0["images"] if "images" in j0 else [], j2.get("images", [])):
            if "bufferView" in a: u, v = j0["bufferViews"][a["bufferView"]], j2["bufferViews"][b["bufferView"]]; o, o2 = u.get("byteOffset", 0), v["byteOffset"]; assert B[o:o + u["byteLength"]] == B2[o2:o2 + v["byteLength"]]
    except Exception: ruta.write_bytes(crudo); raise
    return len(crudo), len(sal)


def parte(ruta):
    """Reparte un edificio ya comprimido en sus archivos (los bloques pasan tal cual: la forma no cambia ni medio milímetro). Una parte sólo se
    aparta si pesa más de APARTE y si queda algo que se vea sin ella. Devuelve qué partes tiene."""
    ruta = Path(ruta); j, B = _crudo(ruta.read_bytes()); G = {}
    for i, d in enumerate(j["nodes"]):
        if "mesh" not in d or "children" in d: return [p.name.split(".")[1] for p in hojas(ruta)[1:]]
        G.setdefault(next((q for q in PARTES if f"__{q}" in d["name"]), ""), []).append(i)
    ext = lambda v: v.get("extensions", {}).get(EXT, v)
    def saca(nodos):
        k = {q: json.loads(json.dumps(v)) for q, v in j.items() if q not in ("bufferViews", "accessors", "materials", "meshes", "nodes", "scenes", "buffers")}; k["buffers"] = [{}]; T = []; de = {}
        def pasa(q, i, listo=lambda x: x):
            if (q, i) not in de: x = listo(json.loads(json.dumps(j[q][i]))); k.setdefault(q, []).append(x); de[q, i] = len(k[q]) - 1
            return de[q, i]
        def vista(v): e = ext(v); T.append(B[e.get("byteOffset", 0):e.get("byteOffset", 0) + e["byteLength"]]); return v
        def medida(a): a["bufferView"] = pasa("bufferViews", a["bufferView"], vista); return a
        def malla(m):
            for p in m["primitives"]: p["attributes"] = {c: pasa("accessors", i, medida) for c, i in p["attributes"].items()}; p["indices"] = pasa("accessors", p["indices"], medida); p["material"] = pasa("materials", p["material"])
            return m
        def nodo(d): d["mesh"] = pasa("meshes", d["mesh"], malla); return d
        k["scenes"] = [{**j["scenes"][0], "nodes": [pasa("nodes", i, nodo) for i in nodos]}]
        return _junta(k, T)
    sal = {q: saca(n) for q, n in G.items() if q}; sal = {q: s for q, s in sal.items() if len(s) > APARTE} if "" in G else {}
    if not sal: return [p.name.split(".")[1] for p in hojas(ruta)[1:]]
    ruta.write_bytes(saca([i for q, n in G.items() if q not in sal for i in n]))
    for q, s in sal.items(): ruta.with_name(f"{ruta.stem}.{q}.glb").write_bytes(s)
    return [p.name.split(".")[1] for p in hojas(ruta)[1:]]


def reparte():
    """Los edificios de modelos/indice.json: los parte y anota ahí en qué partes quedaron."""
    f = MOD / "indice.json"; D = json.loads(f.read_text())
    for n in D:
        q = parte(MOD / f"{n}.glb"); D[n].pop("partes", None)
        if q: D[n]["partes"] = q; print(n, q, [p.stat().st_size // 1024 for p in hojas(MOD / f"{n}.glb")], "KB")
    f.write_text(json.dumps(D, ensure_ascii=False, separators=(",", ":")).replace('},"', '},\n"'))


def todos(rutas=None):
    rutas = sorted(rutas or MOD.rglob("*.glb"))
    with ProcessPoolExecutor() as ex: r = list(ex.map(comprime, rutas, chunksize=8))
    return rutas, r


if __name__ == "__main__":
    if "--parte" in sys.argv: sys.exit(reparte())
    rutas, r = todos([p if (p := Path(a)).exists() else MOD / a for a in sys.argv[1:]])
    g = {}
    for p, (a, b) in zip(rutas, r): x = g.setdefault(p.parent.name, [0, 0, 0]); x[0] += 1; x[1] += a; x[2] += b
    for k, (n, a, b) in g.items(): print(f"{k:10} {n:4} modelos  {a / 1e6:6.1f} → {b / 1e6:5.1f} MB")
