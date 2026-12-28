# RLR · Isla La Encantada — Ricardo López Reyero
# Fábrica de gente: arma la biblioteca de huéspedes y personal del resort como GLB con
# esqueleto y ciclos de caminata, listos para three.js (web/mundo/modelos/gente/).
#
# CÓMO SE CORRE (Blender como módulo de Python, sin interfaz):
#   /tmp/claude-0/s/014417598179/scratchpad/bl/bin/python herramientas/estudio/gente.py
#       → descarga lo que falte, construye todos los GLB, gente.json, CREDITOS.md,
#         las dos hojas de verificación (<borrador>/gente_hoja.png y gente_ciclo.png) y
#         valida cada GLB reimportándolo en una escena limpia (clips, huesos, pesos,
#         cierre del ciclo y que los pies no patinen). Tarda ~2 min en 4 núcleos.
#   Opciones:
#     --solo p01,p07     construye solo esas personas (no reescribe gente.json completo)
#     --sin-hojas        no renderiza las hojas de contacto (Cycles en CPU tarda ~1 min)
#     --sin-descarga     no toca la red (usa lo ya bajado en gente_src/)
#     --depura           pinta las prendas con colores chillones para revisar la segmentación
#                        (escribe en <borrador>/gente_tmp/depura, no pisa los GLB buenos)
#   La carpeta de trabajo se puede mover con la variable de entorno GENTE_BORRADOR
#   (por omisión /tmp/claude-0/s/014417598179/scratchpad). Nada de lo descargado entra al repo.
#
# DE DÓNDE SALE TODO (un solo origen, licencia MIT):
#   Microsoft Rocketbox Avatar Library — https://github.com/microsoft/Microsoft-Rocketbox
#   Copyright (c) 2020 Microsoft. Licencia MIT (LICENSE.md del repositorio).
#   · Mallas, esqueletos y texturas: Assets/Avatars/{Adults,Professions}/<avatar>/
#   · Caminata y reposo (captura de movimiento): Assets/Animations/
#       all_animations_max_motextr_xy/{f,m}_walk_neutral.max.fbx
#       all_animations_max_motextr_static/{f,m}_idle_breathe_01.max.fbx
#   Se baja con git (clon parcial sin blobs + checkout de las rutas necesarias) a
#   <borrador>/gente_src/rocketbox. La licencia MIT pide conservar el aviso de copyright:
#   va en web/mundo/modelos/gente/CREDITOS.md, que este script escribe.
#
# QUÉ HACE CON CADA AVATAR:
#   1. Importa el FBX, lo deja en metros, de pie en el origen y mirando a −Y (= +Z en glTF).
#   2. Separa la ropa de la piel: clasifica las caras del cuerpo por isla UV, color de la
#      textura y hueso dominante, y crea materiales con nombre claro (camisa, pantalon,
#      falda, vestido). En la textura esas zonas se pasan a gris claro para que el color
#      lo ponga el material (baseColorFactor): la web puede reteñir la ropa a su gusto.
#      Las tarjetas de pelo de Rocketbox traen cada triángulo duplicado (una copia por
#      cara); se deja una sola, mirando hacia fuera, y «pelo» sale con alfa recortada y
#      doble cara. Las botas y calcetas se quedan con el calzado (no se tiñen).
#   3. Reduce el esqueleto de 80 a 22 huesos (la cara se funde en «cabeza» y los dedos, ya
#      curvados en pose relajada, en «mano_i/mano_d»). Todos comparten nombres de hueso y
#      la MISMA pose de reposo (la de PERSONAS[0]; los hombres de Rocketbox difieren hasta
#      12° y se corrigen), así que un clip de una persona sirve para cualquier otra.
#   4. Traslada la captura de movimiento al esqueleto (rotaciones en espacio de mundo),
#      quita el avance (la web mueve al personaje), ajusta el tiempo para que el paso
#      corresponda a VELOCIDAD m/s y apoya los pies en z = 0.
#   5. Exporta GLB (sin Draco ni extensiones), texturas ≤ 1024 px embebidas.
import json
import math
import os
import struct
import subprocess
import sys

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from PIL import Image, ImageDraw, ImageFilter

_RLR = "Ricardo López Reyero"

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SALIDA = os.path.join(RAIZ, "web", "mundo", "modelos", "gente")
BORRADOR = os.environ.get("GENTE_BORRADOR", "/tmp/claude-0/s/014417598179/scratchpad")
FUENTE = os.path.join(BORRADOR, "gente_src")
TMP = os.path.join(BORRADOR, "gente_tmp")
ROCKETBOX = os.path.join(FUENTE, "rocketbox")
REPO_URL = "https://github.com/microsoft/Microsoft-Rocketbox.git"
REPO_COMMIT = "0943055db6ec570bcef9f2c8b41c9e5467c808f9"  # con el que se verificó

VELOCIDAD = 1.3  # m/s a la que debe avanzar la web al reproducir «caminar» a velocidad 1
FPS = 30
TEX = 1024

# Paleta de resort (sRGB). Los valores por omisión de cada prenda salen de aquí.
PALETA = {
    "blanco": "#f3f0e8", "lino": "#e6dcc8", "arena": "#d2bc98", "marino": "#2b3a55",
    "coral": "#e07a62", "salvia": "#9fb59b", "negro": "#26262b", "celeste": "#a9c6de",
    "terracota": "#c26a4c", "petroleo": "#2f5f6c", "mostaza": "#d6a94a", "rosa": "#e7b7b0",
}

ANIM = "Assets/Animations/"
CLIPS = {
    "f": {"caminar": ANIM + "all_animations_max_motextr_xy/f_walk_neutral.max.fbx",
          "quieto": ANIM + "all_animations_max_motextr_static/f_idle_breathe_01.max.fbx"},
    "m": {"caminar": ANIM + "all_animations_max_motextr_xy/m_walk_neutral.max.fbx",
          "quieto": ANIM + "all_animations_max_motextr_static/m_idle_breathe_01.max.fbx"},
}

# sup / inf: nombre del material de la prenda de arriba y de la de abajo (iguales = vestido).
# colores: color por omisión de cada prenda (nombre de PALETA o #hex).
# quita: materiales del FBX cuyas caras se eliminan (gorras, etc.).
PERSONAS = [
    dict(id="p01", fuente="Adults/Female_Adult_01", sexo="f", rol="huesped",
         nota="rubia, coleta; camisa arremangada y pantalón",
         sup="camisa", inf="pantalon", colores={"camisa": "blanco", "pantalon": "arena"}),
    dict(id="p02", fuente="Adults/Male_Adult_08", sexo="m", rol="huesped",
         nota="castaño; camisa de lino y pantalón de vestir",
         sup="camisa", inf="pantalon", colores={"camisa": "celeste", "pantalon": "marino"}),
    dict(id="p03", fuente="Adults/Female_Adult_03", sexo="f", rol="huesped",
         nota="pelo negro suelto; blusa de tirantes y pantalón",
         sup="camisa", inf="pantalon", colores={"camisa": "coral", "pantalon": "lino"}),
    dict(id="p04", fuente="Adults/Male_Adult_01", sexo="m", rol="huesped",
         nota="pelo oscuro ondulado; polo de rayas y bermudas",
         sup="camisa", inf="pantalon", colores={"camisa": "blanco", "pantalon": "arena"}),
    dict(id="p05", fuente="Adults/Female_Party_02", sexo="f", rol="huesped",
         nota="morena, pelo afro; blusa estampada y falda corta",
         sup="camisa", inf="falda", colores={"camisa": "mostaza", "falda": "blanco"}),
    dict(id="p06", fuente="Adults/Male_Adult_12", sexo="m", rol="huesped",
         nota="piel oscura, pelo corto; chaqueta ligera y pantalón",
         sup="camisa", inf="pantalon", colores={"camisa": "lino", "pantalon": "petroleo"}),
    dict(id="p07", fuente="Adults/Female_Adult_11", sexo="f", rol="huesped",
         nota="pelo oscuro recogido; vestido de manga larga y botas",
         sup="vestido", inf="vestido", colores={"vestido": "terracota"}),
    dict(id="p08", fuente="Adults/Male_Adult_09", sexo="m", rol="huesped",
         nota="rasgos asiáticos; camiseta y pantalón",
         sup="camisa", inf="pantalon", colores={"camisa": "marino", "pantalon": "lino"}),
    dict(id="p09", fuente="Adults/Female_Adult_17", sexo="f", rol="huesped",
         nota="rubia, moño; camiseta y pantalón, sandalias",
         sup="camisa", inf="pantalon", colores={"camisa": "salvia", "pantalon": "blanco"}),
    dict(id="p10", fuente="Adults/Male_Adult_11", sexo="m", rol="huesped",
         nota="pelirrojo, pelo corto; camisa de manga corta y pantalón",
         sup="camisa", inf="pantalon", colores={"camisa": "terracota", "pantalon": "arena"}),
    dict(id="p11", fuente="Adults/Female_Adult_15", sexo="f", rol="huesped",
         nota="castaña, pelo largo suelto; blusa de manga larga, falda a la rodilla y botas",
         sup="camisa", inf="falda", colores={"camisa": "blanco", "falda": "marino"}),
    dict(id="p12", fuente="Adults/Male_Adult_16", sexo="m", rol="huesped",
         nota="rubio, pelo corto; camiseta y pantalón",
         sup="camisa", inf="pantalon", colores={"camisa": "petroleo", "pantalon": "arena"}),
    dict(id="p13", fuente="Professions/Pilot_Female_02", sexo="f", rol="staff",
         nota="morena, pelo recogido; uniforme: camisa blanca y pantalón oscuro",
         sup="camisa", inf="pantalon", colores={"camisa": "blanco", "pantalon": "negro"},
         quita=["hat"]),
    dict(id="p14", fuente="Professions/Business_Male_06", sexo="m", rol="staff",
         nota="castaño; uniforme: camisa blanca y pantalón oscuro",
         sup="camisa", inf="pantalon", colores={"camisa": "blanco", "pantalon": "negro"}),
]

# Esqueleto común: hueso de Rocketbox (3ds Max Biped) → nombre en el GLB.
HUESOS = {"Bip01 Pelvis": "pelvis", "Bip01 Spine": "columna", "Bip01 Spine1": "columna1",
          "Bip01 Spine2": "columna2", "Bip01 Neck": "cuello", "Bip01 Head": "cabeza"}
for _l, _s in (("L", "i"), ("R", "d")):
    for _a, _b in (("Clavicle", "clavicula"), ("UpperArm", "brazo"), ("Forearm", "antebrazo"),
                   ("Hand", "mano"), ("Thigh", "muslo"), ("Calf", "pierna"), ("Foot", "pie"),
                   ("Toe0", "punta")):
        HUESOS["Bip01 %s %s" % (_l, _a)] = "%s_%s" % (_b, _s)


def hexa_lineal(h):
    """#rrggbb sRGB → (r, g, b) lineal."""
    h = PALETA.get(h, h).lstrip("#")
    c = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255.0
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return [float(x) for x in lin]


def hexa(h):
    return PALETA.get(h, h)


# ───────────────────────────────── descarga ─────────────────────────────────

def _git(*a, cwd=None):
    return subprocess.run(["git", "-c", "gc.auto=0", *a], cwd=cwd, check=True,
                          capture_output=True, text=True).stdout


def descarga(personas):
    """Clon parcial de Rocketbox y checkout solo de los archivos necesarios."""
    os.makedirs(FUENTE, exist_ok=True)
    if not os.path.isdir(os.path.join(ROCKETBOX, ".git")):
        print("· clonando (sin blobs)", REPO_URL)
        _git("clone", "--depth", "1", "--filter=blob:none", "--no-checkout", REPO_URL, ROCKETBOX)
    arbol = _git("ls-tree", "-r", "--name-only", "HEAD", cwd=ROCKETBOX).splitlines()
    pedir = ["LICENSE.md"]
    for p in personas:
        base = "Assets/Avatars/%s/" % p["fuente"]
        nombre = p["fuente"].split("/")[-1]
        for r in arbol:
            if r == base + "Export/%s.fbx" % nombre or (
                    r.startswith(base + "Textures/") and r.endswith("_color.tga")):
                pedir.append(r)
        for c in CLIPS[p["sexo"]].values():
            pedir.append(c)
    faltan = sorted(set(r for r in pedir if not os.path.exists(os.path.join(ROCKETBOX, r))))
    if faltan:
        print("· bajando %d archivos de Rocketbox…" % len(faltan))
        for i in range(0, len(faltan), 20):
            _git("checkout", "HEAD", "--", *faltan[i:i + 20], cwd=ROCKETBOX)
    return _git("rev-parse", "HEAD", cwd=ROCKETBOX).strip()


# ───────────────────────────────── importación ─────────────────────────────────

def importa_fbx(ruta):
    antes = set(o.name for o in bpy.data.objects)
    bpy.ops.wm.fbx_import(filepath=ruta)
    return [o for o in bpy.data.objects if o.name not in antes]


def importa_avatar(p):
    """Devuelve (armadura, malla) en metros, transformaciones aplicadas, mirando a −Y."""
    nombre = p["fuente"].split("/")[-1]
    nuevos = importa_fbx(os.path.join(ROCKETBOX, "Assets/Avatars", p["fuente"], "Export", nombre + ".fbx"))
    arm = [o for o in nuevos if o.type == "ARMATURE"][0]
    mallas = [o for o in nuevos if o.type == "MESH"]
    for o in nuevos:
        if o.type not in ("ARMATURE", "MESH"):
            bpy.data.objects.remove(o)
    arm.animation_data_clear()
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)
    bpy.context.view_layer.update()
    # la de más polígonos es el cuerpo completo (hipoly)
    mallas.sort(key=lambda o: -len(o.data.polygons))
    malla = mallas[0]
    for o in mallas[1:]:
        bpy.data.objects.remove(o)
    mw = malla.matrix_world.copy()
    malla.parent = None
    malla.data.transform(mw)
    malla.matrix_world = Matrix()
    aw = arm.matrix_world.copy()
    arm.data.transform(aw)
    arm.matrix_world = Matrix()
    malla.parent = arm
    malla.matrix_parent_inverse = Matrix()
    if malla.data.shape_keys:
        malla.shape_key_clear()
    while malla.data.color_attributes:  # three.js los multiplicaría por la textura
        malla.data.color_attributes.remove(malla.data.color_attributes[0])
    bpy.context.view_layer.update()
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return arm, malla


def triangula(me):
    import bmesh
    if all(p.loop_total == 3 for p in me.polygons):
        return
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()


def endereza_caras(malla):
    """Las tarjetas de pelo de Rocketbox vienen con doble geometría (cada triángulo tiene un
    gemelo coincidente mirando al otro lado) y con caras cuyo giro contradice sus normales:
    con un material de doble cara salen triángulos negros. Reconstruye la malla dejando un
    solo triángulo por tarjeta (el que mira hacia afuera), con el giro acorde a su normal;
    conserva UV, materiales y normales a medida. El material «pelo» va a doble cara."""
    me = malla.data
    nP = len(me.polygons)
    lv = np.zeros(nP * 3, dtype=np.int32)
    me.loops.foreach_get("vertex_index", lv)
    uv = np.zeros(nP * 6, dtype=np.float32)
    me.uv_layers.active.data.foreach_get("uv", uv)
    nombre_uv = me.uv_layers.active.name
    cn = np.zeros(nP * 9, dtype=np.float32)
    me.corner_normals.foreach_get("vector", cn)
    fn = np.zeros(nP * 3, dtype=np.float32)
    me.polygons.foreach_get("normal", fn)
    mi = np.zeros(nP, dtype=np.int32)
    me.polygons.foreach_get("material_index", mi)
    co = np.zeros(len(me.vertices) * 3, dtype=np.float32)
    me.vertices.foreach_get("co", co)
    lv, uv, cn, fn = lv.reshape(nP, 3), uv.reshape(nP, 3, 2), cn.reshape(nP, 3, 3), fn.reshape(nP, 3)
    voltea = (cn.sum(1) * fn).sum(1) < 0
    orden = np.where(voltea[:, None], np.array([0, 2, 1]), np.array([0, 1, 2]))
    lv = np.take_along_axis(lv, orden, 1)
    uv = np.take_along_axis(uv, orden[:, :, None], 1)
    cn = np.take_along_axis(cn, orden[:, :, None], 1)
    # gemelos coincidentes (solo en el material de opacidad): se queda el que mira afuera
    co3 = co.reshape(-1, 3)
    conserva = np.ones(nP, dtype=bool)
    es_pelo = np.array([bool(m) and m.name.endswith("_opacity") for m in me.materials])[mi]
    if es_pelo.any():
        centro = co3[np.unique(lv[es_pelo])].mean(0)
        fn2 = np.cross(co3[lv[:, 1]] - co3[lv[:, 0]], co3[lv[:, 2]] - co3[lv[:, 0]])
        afuera = (fn2 * (co3[lv].mean(1) - centro)).sum(1)
        grupos = {}
        llave = np.round(co3 * 20000).astype(np.int64)
        for f in np.nonzero(es_pelo)[0]:
            k = tuple(sorted(tuple(llave[v]) for v in lv[f]))
            grupos.setdefault(k, []).append(f)
        for fs in grupos.values():
            if len(fs) > 1:
                mejor = max(fs, key=lambda f: afuera[f])
                for f in fs:
                    conserva[f] = f == mejor
    lv, uv, cn, mi = lv[conserva], uv[conserva], cn[conserva], mi[conserva]
    nP = len(lv)
    mats = list(me.materials)
    me.clear_geometry()
    me.from_pydata(co.reshape(-1, 3).tolist(), [], lv.tolist())
    capa = me.uv_layers.new(name=nombre_uv)
    capa.data.foreach_set("uv", uv.ravel())
    me.polygons.foreach_set("material_index", mi)
    me.polygons.foreach_set("use_smooth", np.ones(nP, dtype=bool))
    for m in mats:
        if m.name not in [x.name for x in me.materials if x]:
            me.materials.append(m)
    me.update()
    me.normals_split_custom_set(cn.reshape(-1, 3).tolist())
    me.update()
    return int(voltea.sum()), int((~conserva).sum())


def quita_materiales(malla, claves):
    """Elimina las caras cuyos materiales terminan en alguna de las claves."""
    import bmesh
    me = malla.data
    idx = [i for i, m in enumerate(me.materials) if m and any(m.name.endswith("_" + c) for c in claves)]
    if not idx:
        return
    bm = bmesh.new()
    bm.from_mesh(me)
    caras = [f for f in bm.faces if f.material_index in idx]
    bmesh.ops.delete(bm, geom=caras, context="FACES")
    bm.to_mesh(me)
    bm.free()


def pesos(malla, arm):
    """Matriz densa de pesos (vértices × huesos) y lista de nombres de hueso."""
    nombres = [b.name for b in arm.data.bones]
    ind = {n: i for i, n in enumerate(nombres)}
    gi = {g.index: ind[g.name] for g in malla.vertex_groups if g.name in ind}
    W = np.zeros((len(malla.data.vertices), len(nombres)), dtype=np.float64)
    for v in malla.data.vertices:
        for g in v.groups:
            j = gi.get(g.group)
            if j is not None:
                W[v.index, j] += g.weight
    s = W.sum(1)
    if (s == 0).any():  # vértices sin pesos: heredan los del vértice con pesos más cercano
        co = np.array([v.co[:] for v in malla.data.vertices])
        con = np.nonzero(s > 0)[0]
        for v in np.nonzero(s == 0)[0]:
            W[v] = W[con[np.argmin(((co[con] - co[v]) ** 2).sum(1))]]
        s = W.sum(1)
    return W / s[:, None], nombres


# ───────────────────────────────── ropa y texturas ─────────────────────────────────

def _lab(rgb):
    """sRGB 0..1 (…,3) → CIE Lab."""
    c = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.9505, 1.0, 1.089])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def _zona(nombre):
    n = nombre.replace("Bip01 ", "")
    if "Finger" in n or "Hand" in n:
        return "mano"
    if "UpperArm" in n or "Forearm" in n or "Clavicle" in n:
        return "brazo"
    if n in ("Spine1", "Spine2", "Neck"):
        return "torso"
    if n in ("Pelvis", "Spine"):
        return "cintura"
    if "Thigh" in n or "Calf" in n:
        return "pierna"
    if "Foot" in n or "Toe" in n:
        return "pie"
    return "cabeza"


ZONAS = ["mano", "brazo", "torso", "cintura", "pierna", "pie", "cabeza"]


def textura_de(p, clave):
    d = os.path.join(ROCKETBOX, "Assets/Avatars", p["fuente"], "Textures")
    for f in sorted(os.listdir(d)):
        if f.endswith("_%s_color.tga" % clave):
            return os.path.join(d, f)
    return None


def segmenta(p, malla, W, nombres):
    """Clasifica las caras del material «body» en piel/calzado («cuerpo»), prenda de arriba
    y prenda de abajo. Devuelve (clase por cara, datos de la malla)."""
    me = malla.data
    nP = len(me.polygons)
    lv = np.zeros(len(me.loops), dtype=np.int64)
    me.loops.foreach_get("vertex_index", lv)
    tv = lv.reshape(nP, 3)
    uv = np.zeros(len(me.loops) * 2)
    me.uv_layers.active.data.foreach_get("uv", uv)
    tuv = uv.reshape(nP, 3, 2)
    mi = np.zeros(nP, dtype=np.int64)
    me.polygons.foreach_get("material_index", mi)
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    area = np.zeros(nP)
    me.polygons.foreach_get("area", area)
    mats = [m.name.split("_")[-1] if m else "" for m in me.materials]
    es_cuerpo = np.array([mats[i] == "body" for i in mi])
    # zona por cara (reparto de pesos por zona)
    zi = np.array([ZONAS.index(_zona(n)) for n in nombres])
    Wz = np.zeros((W.shape[0], len(ZONAS)))
    for k in range(len(ZONAS)):
        Wz[:, k] = W[:, zi == k].sum(1)
    Fz = Wz[tv].mean(1)  # (caras, zonas)
    # islas UV (solo cuerpo)
    padre = np.arange(nP)

    def raiz(i):
        while padre[i] != i:
            padre[i] = padre[padre[i]]
            i = padre[i]
        return i
    visto = {}
    for f in np.nonzero(es_cuerpo)[0]:
        for k in range(3):
            clave = (int(tv[f, k]), int(round(tuv[f, k, 0] * 4096)), int(round(tuv[f, k, 1] * 4096)))
            g = visto.get(clave)
            if g is None:
                visto[clave] = f
            else:
                a, b = raiz(f), raiz(g)
                if a != b:
                    padre[a] = b
    isla = np.array([raiz(i) for i in range(nP)])
    # color de la textura en 7 puntos por cara
    img = np.asarray(Image.open(textura_de(p, "body")).convert("RGB").resize((TEX, TEX), Image.LANCZOS)) / 255.0
    bar = np.array([[1 / 3, 1 / 3, 1 / 3], [.6, .2, .2], [.2, .6, .2], [.2, .2, .6], [.45, .45, .1], [.45, .1, .45], [.1, .45, .45]])
    puv = np.einsum("sk,fkc->fsc", bar, tuv) % 1.0
    px = np.clip((puv[..., 0] * TEX).astype(int), 0, TEX - 1)
    py = np.clip(((1 - puv[..., 1]) * TEX).astype(int), 0, TEX - 1)
    lab = _lab(img[py, px])  # (caras, 7, 3)
    manos = es_cuerpo & (Fz[:, 0] > 0.8)
    ref = np.median(lab[manos].reshape(-1, 3), 0) if manos.sum() > 10 else np.array([65., 15., 20.])
    dab = np.hypot(lab[..., 1] - ref[1], lab[..., 2] - ref[2])
    dl = np.abs(lab[..., 0] - ref[0])
    tol = p.get("tol_piel", (15.0, 32.0))
    fpiel = ((dab < tol[0]) & (dl < tol[1])).mean(1)
    labm = lab.mean(1)
    clase = np.full(nP, "", dtype=object)
    clase[~es_cuerpo] = "otro"
    piel = np.zeros(nP, dtype=bool)
    zc = co[tv].mean(1)[:, 2]
    z_rodilla = max(co[:, 2][W[:, nombres.index("Bip01 L Calf")] > 0.5].max(), 0.3) - 0.04
    sup_i, inf_i, pie_i, amb = [], [], [], []
    for r in np.unique(isla[es_cuerpo]):
        fs = np.nonzero((isla == r) & es_cuerpo)[0]
        a = area[fs]
        z = (Fz[fs] * a[:, None]).sum(0) / a.sum()
        parte = (fpiel[fs] * a).sum() / a.sum()
        puede = z[0] + z[1] + z[4] + z[5] + z[2] * 0.5 + z[6] > 0.5  # nada de piel en la cintura
        if parte > 0.8 and puede:
            piel[fs] = True
            continue
        if parte > 0.12 and puede:  # isla mixta: decide cara por cara
            piel[fs] = fpiel[fs] >= 0.55
        tela = fs[~piel[fs]]
        if len(tela) == 0:
            continue
        s, i_, pi = z[0] + z[1] + z[2], z[4], z[5]
        if pi > 0.3 or (i_ > 0.5 and zc[tela].max() < z_rodilla):  # zapatos, botas, calcetas
            pie_i.append(tela)
        elif s > 0.35 and s >= i_:
            sup_i.append(tela)
        elif i_ > 0.35:
            inf_i.append(tela)
        else:
            amb.append(tela)

    def media(grupos):
        if not grupos:
            return None
        fs = np.concatenate(grupos)
        return (labm[fs] * area[fs, None]).sum(0) / area[fs].sum()
    ms, mi_ = media(sup_i), media(inf_i)
    zpel = co[:, 2][np.argmax(W[:, nombres.index("Bip01 Pelvis")])]
    for tela in amb:
        m = media([tela])
        if ms is not None and mi_ is not None and abs(np.linalg.norm(m - ms) - np.linalg.norm(m - mi_)) > 8:
            (sup_i if np.linalg.norm(m - ms) < np.linalg.norm(m - mi_) else inf_i).append(tela)
        else:
            (sup_i if (zc[tela] * area[tela]).sum() / area[tela].sum() > zpel else inf_i).append(tela)
    clase[piel] = "cuerpo"
    for g in pie_i:
        clase[g] = "cuerpo"
    for g in sup_i:
        clase[g] = "sup"
    for g in inf_i:
        clase[g] = "inf"
    # reglas manuales por persona: (clase, función(centro xyz, zonas) → bool)
    for cl, regla in p.get("reglas", []):
        cen = co[tv].mean(1)
        sel = es_cuerpo & np.array([bool(regla(cen[i], Fz[i], clase[i])) for i in range(nP)])
        clase[sel] = cl
    return clase, dict(tuv=tuv, mi=mi, mats=mats)


def _mascara(tuv, caras, n):
    im = Image.new("L", (n, n), 0)
    d = ImageDraw.Draw(im)
    for f in caras:
        t = tuv[f] - np.floor(tuv[f].min(0) + 1e-6)
        pts = [(float(u) * n, (1 - float(v)) * n) for u, v in t]
        d.polygon(pts, fill=255, outline=255)
    return im


def texturas(p, clase, datos, depura=False):
    """Escribe las texturas finales (≤ TEX px) y devuelve {clave: ruta}."""
    os.makedirs(TMP, exist_ok=True)
    rutas = {}
    tuv = datos["tuv"]
    src = Image.open(textura_de(p, "body")).convert("RGB")
    n = src.size[0]
    a = np.asarray(src).astype(np.float32) / 255.0
    L = a @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    m_c = np.asarray(_mascara(tuv, np.nonzero(clase == "cuerpo")[0], n)) > 0
    prendas = [k for k in ("sup", "inf") if (clase == k).any()]
    mk = {k: _mascara(tuv, np.nonzero(clase == k)[0], n) for k in prendas}
    if p["sup"] == p["inf"] and len(prendas) == 2:  # vestido: una sola prenda
        junta = np.maximum(np.asarray(mk["sup"]), np.asarray(mk["inf"]))
        mk = {"sup": Image.fromarray(junta)}
    out = a.copy()
    for k, im in mk.items():
        nuc = np.asarray(im) > 0
        if not nuc.any():
            continue
        otras = m_c.copy()
        for k2, im2 in mk.items():
            if k2 != k:
                otras |= np.asarray(im2) > 0
        dil = (np.asarray(im.filter(ImageFilter.MaxFilter(7))) > 0) & ~(otras & ~nuc)
        ref = np.percentile(L[nuc], 92)
        g = np.clip(L / max(ref, 0.04), 0, 1) ** 0.85
        g = 0.12 + 0.88 * g  # nunca negro del todo: que el tinte siempre se note
        if depura:
            g = np.ones_like(g)
        out[dil] = g[dil][:, None]
    cuerpo = Image.fromarray((out * 255 + 0.5).astype(np.uint8)).resize((TEX, TEX), Image.LANCZOS)
    rutas["body"] = os.path.join(TMP, p["id"] + "_cuerpo.jpg")
    cuerpo.save(rutas["body"], quality=88, optimize=True)
    cab = textura_de(p, "head")
    if cab:
        rutas["head"] = os.path.join(TMP, p["id"] + "_cabeza.jpg")
        Image.open(cab).convert("RGB").resize((TEX, TEX), Image.LANCZOS).save(rutas["head"], quality=88, optimize=True)
    op = textura_de(p, "opacity")
    if op:
        im = Image.open(op).convert("RGBA")
        b = np.asarray(im).astype(np.float32) / 255.0
        pre = b.copy()
        pre[..., :3] *= pre[..., 3:4]
        w, h = im.size
        t = min(TEX, w)
        chico = np.asarray(Image.fromarray((pre * 255 + 0.5).astype(np.uint8)).resize((t, t * h // w), Image.LANCZOS)).astype(np.float32) / 255.0
        al = chico[..., 3:4]
        rgb = np.where(al > 1e-3, chico[..., :3] / np.maximum(al, 1e-3), 0)
        # donde no hay pelo, el color medio del pelo (evita halos oscuros al filtrar)
        peso = al[..., 0]
        medio = (rgb * al).reshape(-1, 3).sum(0) / max(peso.sum(), 1e-6)
        rgb = np.where(al > 0.02, rgb, medio)
        sal = np.concatenate([np.clip(rgb, 0, 1), al], -1)
        rutas["opacity"] = os.path.join(TMP, p["id"] + "_pelo.png")
        Image.fromarray((sal * 255 + 0.5).astype(np.uint8)).save(rutas["opacity"], optimize=True)
    return rutas


def _material(nombre, ruta, color=None, alfa=False, rugosidad=0.75):
    m = bpy.data.materials.new(nombre)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    bsdf = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]
    img = None
    for i in bpy.data.images:
        if i.filepath == ruta:
            img = i
    if img is None:
        img = bpy.data.images.load(ruta)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    salida = tex.outputs["Color"]
    if color is not None:
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = 1.0
        nt.links.new(salida, mix.inputs[6])
        mix.inputs[7].default_value = (*color, 1.0)
        salida = mix.outputs[2]
    nt.links.new(salida, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rugosidad
    bsdf.inputs["Metallic"].default_value = 0.0
    if alfa:
        nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
        m.use_backface_culling = False
    return m


COLORES_DEPURA = {"camisa": "#ff2020", "pantalon": "#2040ff", "falda": "#20c0ff", "vestido": "#ff20ff"}


def viste(p, malla, clase, datos, rutas, depura=False):
    """Crea los materiales finales y reparte las caras. Devuelve la lista de nombres."""
    me = malla.data
    mats_fbx = datos["mats"]
    mi = datos["mi"]
    orden = ["cuerpo", "cabeza", "pelo"]
    for k in (p["sup"], p["inf"]):
        if k not in orden:
            orden.append(k)
    creado = {}

    def mat(nombre):
        if nombre not in creado:
            if nombre == "cuerpo":
                creado[nombre] = _material("cuerpo", rutas["body"], rugosidad=0.7)
            elif nombre == "cabeza":
                creado[nombre] = _material("cabeza", rutas["head"], rugosidad=0.65)
            elif nombre == "pelo":
                creado[nombre] = _material("pelo", rutas["opacity"], alfa=True, rugosidad=0.6)
            else:
                c = COLORES_DEPURA[nombre] if depura else p["colores"][nombre]
                creado[nombre] = _material(nombre, rutas["body"], color=hexa_lineal(c), rugosidad=0.8)
        return creado[nombre]
    destino = []
    for f in range(len(me.polygons)):
        c = clase[f]
        if c == "otro":
            k = mats_fbx[mi[f]]
            destino.append({"head": "cabeza", "opacity": "pelo"}.get(k, "cuerpo"))
        elif c == "sup":
            destino.append(p["sup"])
        elif c == "inf":
            destino.append(p["inf"])
        else:
            destino.append("cuerpo")
    usados = [n for n in orden if n in set(destino)]
    while len(me.materials):
        me.materials.pop(index=0)
    for n in usados:
        me.materials.append(mat(n))
    idx = np.array([usados.index(d) for d in destino], dtype=np.int32)
    me.polygons.foreach_set("material_index", idx)
    me.update()
    return usados


# ───────────────────────────────── animación ─────────────────────────────────

def _prof(b):
    d = 0
    while b.parent:
        b = b.parent
        d += 1
    return d


def muestrea(ruta, cuadros_por_segundo_destino=None, n_destino=None):
    """Importa un clip de Rocketbox y devuelve por cuadro la rotación de mundo de cada
    hueso y la posición de la pelvis. n_destino: número de intervalos a remuestrear."""
    nuevos = importa_fbx(ruta)
    S = [o for o in nuevos if o.type == "ARMATURE"][0]
    sc = bpy.context.scene
    act = S.animation_data.action
    f0, f1 = [int(round(x)) for x in act.frame_range]
    n = n_destino or (f1 - f0)
    cuadros = []
    for i in range(n + 1):
        t = f0 + (f1 - f0) * i / n
        sc.frame_set(int(math.floor(t)), subframe=t - math.floor(t))
        mw = S.matrix_world.copy()
        cuadros.append(dict(
            R={pb.name: (mw @ pb.matrix).to_3x3().normalized() for pb in S.pose.bones},
            pelvis=(mw @ S.pose.bones["Bip01 Pelvis"].matrix).translation.copy()))
    pierna = S.data.bones["Bip01 L Thigh"].length + S.data.bones["Bip01 L Calf"].length
    pierna *= S.matrix_world.to_scale()[0]
    for o in nuevos:
        bpy.data.objects.remove(o)
    for a in list(bpy.data.actions):
        if a.name not in ("caminar", "quieto"):
            bpy.data.actions.remove(a)
    avance = cuadros[-1]["pelvis"] - cuadros[0]["pelvis"]
    return dict(cuadros=cuadros, pierna=pierna, avance=avance, duracion=(f1 - f0) / 30.0)


def rot_locales(arm, R, solo=None):
    """Rotaciones de pose (cuaterniones) que llevan cada hueso a la orientación de mundo R."""
    q = {}
    for b in arm.data.bones:
        if b.name not in R or (solo and not solo(b.name)):
            continue
        Ab = R[b.name]
        rest = b.matrix_local.to_3x3()
        if b.parent and b.parent.name in R:
            rel = b.parent.matrix_local.to_3x3().inverted() @ rest
            q[b.name] = (rel.inverted() @ (R[b.parent.name].inverted() @ Ab)).to_quaternion()
        else:
            q[b.name] = (rest.inverted() @ Ab).to_quaternion()
    return q


def hornea_dedos(arm, malla, W, nombres, R):
    """Curva los dedos como en el clip y deja esa pose como forma de reposo de la malla."""
    q = rot_locales(arm, R, solo=lambda n: "Finger" in n)
    for n, v in q.items():
        arm.pose.bones[n].rotation_quaternion = v
    bpy.context.view_layer.update()
    me = malla.data
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    co4 = np.concatenate([co, np.ones((len(co), 1))], 1)
    nuevo = np.zeros_like(co)
    for j, n in enumerate(nombres):
        w = W[:, j]
        if not w.any():
            continue
        if "Finger" in n:
            M = np.array(arm.pose.bones[n].matrix @ arm.data.bones[n].matrix_local.inverted())
            nuevo += w[:, None] * (co4 @ M.T)[:, :3]
        else:
            nuevo += w[:, None] * co
    me.vertices.foreach_set("co", nuevo.ravel())
    me.update()
    for n in q:
        arm.pose.bones[n].rotation_quaternion = Quaternion()
    bpy.context.view_layer.update()


def reduce_esqueleto(arm, malla, W, nombres):
    """Funde los huesos que no están en HUESOS en su ancestro conservado, limita a 4
    influencias, borra los huesos sobrantes y renombra al esqueleto común."""
    ind = {n: i for i, n in enumerate(nombres)}
    conserva = [n for n in nombres if n in HUESOS]
    W2 = np.zeros((W.shape[0], len(conserva)))
    for n in nombres:
        b = arm.data.bones[n]
        while b.name not in HUESOS:
            b = b.parent
        W2[:, conserva.index(b.name)] += W[:, ind[n]]
    # 4 influencias como máximo
    orden = np.argsort(-W2, 1)
    corte = np.take_along_axis(W2, orden[:, 3:4], 1)
    W2[W2 < corte] = 0
    W2[W2 < 0.01] = 0
    W2 /= W2.sum(1, keepdims=True)
    malla.vertex_groups.clear()
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    for b in list(eb):
        if b.name not in HUESOS:
            eb.remove(b)
    bpy.ops.object.mode_set(mode="OBJECT")
    for viejo, nuevo in HUESOS.items():
        arm.data.bones[viejo].name = nuevo
    for j, n in enumerate(conserva):
        g = malla.vertex_groups.new(name=HUESOS[n])
        for v in np.nonzero(W2[:, j] > 0)[0]:
            g.add([int(v)], float(W2[v, j]), "REPLACE")
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    bpy.context.view_layer.update()
    return W2, [HUESOS[n] for n in conserva]


def reposo_de_referencia():
    """Orientación de reposo (mundo) de cada hueso del avatar de referencia (PERSONAS[0])."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    arm, _ = importa_avatar(PERSONAS[0])
    return {HUESOS[b.name]: b.matrix_local.to_3x3().copy() for b in arm.data.bones if b.name in HUESOS}


def reposo_canonico(arm, malla, W2, huesos, canon):
    """Lleva el esqueleto a la pose de reposo de referencia y la deja como reposo (malla y
    normales incluidas). Así las rotaciones de reposo son idénticas en todas las personas
    (los avatares de hombre y de mujer de Rocketbox difieren hasta 12°) y las pistas de
    rotación de un clip sirven para cualquiera. Devuelve el giro máximo aplicado (grados)."""
    q = rot_locales(arm, canon)
    giro = max(math.degrees(v.angle if v.angle < math.pi else 2 * math.pi - v.angle) for v in q.values())
    if giro < 0.01:
        return giro
    for n, v in q.items():
        arm.pose.bones[n].rotation_quaternion = v
    bpy.context.view_layer.update()
    me = malla.data
    nV = len(me.vertices)
    co = np.zeros(nV * 3)
    me.vertices.foreach_get("co", co)
    co4 = np.concatenate([co.reshape(-1, 3), np.ones((nV, 1))], 1)
    Mv = np.zeros((nV, 4, 4))
    for j, n in enumerate(huesos):
        M = np.array(arm.pose.bones[n].matrix @ arm.data.bones[n].matrix_local.inverted())
        Mv += W2[:, j, None, None] * M[None]
    nuevo = np.einsum("vij,vj->vi", Mv, co4)[:, :3]
    lv = np.zeros(len(me.loops), dtype=np.int64)
    me.loops.foreach_get("vertex_index", lv)
    cn = np.zeros(len(me.loops) * 3, dtype=np.float32)
    me.corner_normals.foreach_get("vector", cn)
    cn = np.einsum("lij,lj->li", Mv[lv][:, :3, :3], cn.reshape(-1, 3))
    cn /= np.maximum(np.linalg.norm(cn, axis=1, keepdims=True), 1e-9)
    me.vertices.foreach_set("co", nuevo.ravel())
    me.update()
    me.normals_split_custom_set(cn.tolist())
    me.update()
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="POSE")
    bpy.ops.pose.armature_apply(selected=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in arm.pose.bones:
        pb.rotation_quaternion = Quaternion()
        pb.location = (0, 0, 0)
    bpy.context.view_layer.update()
    return giro


def _z_minimo(malla):
    dg = bpy.context.evaluated_depsgraph_get()
    e = malla.evaluated_get(dg)
    m = e.to_mesh()
    z = np.zeros(len(m.vertices) * 3)
    m.vertices.foreach_get("co", z)
    e.to_mesh_clear()
    return float(z.reshape(-1, 3)[:, 2].min())


def crea_accion(arm, malla, nombre, clip, k, quita_avance):
    """Escribe la acción «nombre» en el esqueleto reducido a partir del clip muestreado."""
    cuadros = clip["cuadros"]
    n = len(cuadros) - 1
    inv = {v: kk for kk, v in HUESOS.items()}
    pel = arm.data.bones["pelvis"]
    Rp = pel.matrix_local.to_3x3().inverted()
    pos = np.array([c["pelvis"][:] for c in cuadros])
    if quita_avance:
        pos = pos - np.outer(np.arange(n + 1) / n, np.array(clip["avance"][:]))
    pos[:, :2] -= pos[:-1, :2].mean(0)
    pos *= k
    act = bpy.data.actions.new(nombre)
    arm.animation_data_create()
    arm.animation_data.action = act
    previo = {}
    poses = []
    for i, c in enumerate(cuadros):
        R = {HUESOS[a]: m for a, m in c["R"].items() if a in HUESOS}
        q = rot_locales(arm, R)
        for b, v in q.items():
            if b in previo and previo[b].dot(v) < 0:
                v = -v
            previo[b] = v
        poses.append(dict(q))
    poses[-1] = poses[0]
    pos[-1] = pos[0]
    # altura: mediana del punto más bajo de la malla a lo largo del clip → z = 0
    zs = []
    for i in range(n):
        for b, v in poses[i].items():
            arm.pose.bones[b].rotation_quaternion = v
        arm.pose.bones["pelvis"].location = Rp @ (Vector(pos[i]) - pel.head_local)
        bpy.context.view_layer.update()
        zs.append(_z_minimo(malla))
    pos[:, 2] -= float(np.median(zs))
    for i in range(n + 1):
        for b, v in poses[i].items():
            pb = arm.pose.bones[b]
            pb.rotation_quaternion = v
            pb.keyframe_insert("rotation_quaternion", frame=i)
        pb = arm.pose.bones["pelvis"]
        pb.location = Rp @ (Vector(pos[i]) - pel.head_local)
        pb.keyframe_insert("location", frame=i)
    act.use_fake_user = True
    return act, n


# ───────────────────────────────── GLB ─────────────────────────────────

def parchea_glb(ruta, colores, alfa):
    """Deja el GLB como lo quiere la web: factor de color en las prendas, pelo con recorte
    alfa, sin pistas de escala ni de traslación (salvo la pelvis) y el binario compactado."""
    with open(ruta, "rb") as f:
        d = f.read()
    largo_json = struct.unpack_from("<I", d, 12)[0]
    js = json.loads(d[20:20 + largo_json])
    bin0 = d[20 + largo_json + 8:]
    for m in js.get("materials", []):
        m.pop("extras", None)
        pbr = m.setdefault("pbrMetallicRoughness", {})
        pbr["metallicFactor"] = 0.0
        if m["name"] in colores:
            pbr["baseColorFactor"] = [round(c, 4) for c in colores[m["name"]]] + [1.0]
        else:
            pbr.pop("baseColorFactor", None)
        if m["name"] in alfa:
            m["alphaMode"] = "MASK"
            m["alphaCutoff"] = 0.4
            m["doubleSided"] = True
        else:
            m.pop("alphaMode", None)
            m.pop("alphaCutoff", None)
            m["doubleSided"] = False
    unicas, mapa_t = [], {}
    for i, t in enumerate(js.get("textures", [])):
        k = (t.get("source"), t.get("sampler"))
        if k not in [(u.get("source"), u.get("sampler")) for u in unicas]:
            unicas.append(t)
        mapa_t[i] = [(u.get("source"), u.get("sampler")) for u in unicas].index(k)
    js["textures"] = unicas
    for m in js.get("materials", []):
        bt = m.get("pbrMetallicRoughness", {}).get("baseColorTexture")
        if bt:
            bt["index"] = mapa_t[bt["index"]]
    for im in js.get("images", []):
        im["name"] = im.get("name", "").split("_")[-1]
    nodos = js["nodes"]
    for a in js.get("animations", []):
        ch = []
        for c in a["channels"]:
            camino = c["target"]["path"]
            nom = nodos[c["target"]["node"]].get("name", "")
            if camino == "scale" or (camino == "translation" and nom != "pelvis"):
                continue
            ch.append(c)
        usados = sorted(set(c["sampler"] for c in ch))
        mapa = {s: i for i, s in enumerate(usados)}
        a["samplers"] = [a["samplers"][s] for s in usados]
        for c in ch:
            c["sampler"] = mapa[c["sampler"]]
        a["channels"] = ch
    # compacta: solo accesores y vistas en uso
    acc_usados = set()
    for me in js.get("meshes", []):
        for pr in me["primitives"]:
            acc_usados.update(pr["attributes"].values())
            if "indices" in pr:
                acc_usados.add(pr["indices"])
    for s in js.get("skins", []):
        if "inverseBindMatrices" in s:
            acc_usados.add(s["inverseBindMatrices"])
    for a in js.get("animations", []):
        for s in a["samplers"]:
            acc_usados.update((s["input"], s["output"]))
    acc_orden = sorted(acc_usados)
    acc_mapa = {a: i for i, a in enumerate(acc_orden)}
    vistas_usadas = set(js["accessors"][a]["bufferView"] for a in acc_orden)
    vistas_usadas.update(im["bufferView"] for im in js.get("images", []) if "bufferView" in im)
    v_orden = sorted(vistas_usadas)
    v_mapa = {v: i for i, v in enumerate(v_orden)}
    nuevo = bytearray()
    vistas = []
    for v in v_orden:
        bv = dict(js["bufferViews"][v])
        ini = bv.get("byteOffset", 0)
        while len(nuevo) % 4:
            nuevo.append(0)
        bv["byteOffset"] = len(nuevo)
        nuevo += bin0[ini:ini + bv["byteLength"]]
        vistas.append(bv)
    while len(nuevo) % 4:
        nuevo.append(0)
    js["bufferViews"] = vistas
    accs = []
    for a in acc_orden:
        ac = dict(js["accessors"][a])
        ac["bufferView"] = v_mapa[ac["bufferView"]]
        accs.append(ac)
    js["accessors"] = accs
    for me in js.get("meshes", []):
        me.pop("extras", None)
        for pr in me["primitives"]:
            pr["attributes"] = {k: acc_mapa[v] for k, v in pr["attributes"].items()}
            if "indices" in pr:
                pr["indices"] = acc_mapa[pr["indices"]]
    for s in js.get("skins", []):
        if "inverseBindMatrices" in s:
            s["inverseBindMatrices"] = acc_mapa[s["inverseBindMatrices"]]
    for a in js.get("animations", []):
        for s in a["samplers"]:
            s["input"], s["output"] = acc_mapa[s["input"]], acc_mapa[s["output"]]
    for im in js.get("images", []):
        if "bufferView" in im:
            im["bufferView"] = v_mapa[im["bufferView"]]
    for nd in nodos:
        nd.pop("extras", None)
    js["buffers"] = [{"byteLength": len(nuevo)}]
    js["asset"]["generator"] = "Isla La Encantada · gente.py (Blender %s)" % bpy.app.version_string
    js["asset"]["copyright"] = "Mallas, texturas y animación: Microsoft Rocketbox Avatar Library, (c) 2020 Microsoft, licencia MIT"
    txt = json.dumps(js, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    while len(txt) % 4:
        txt += b" "
    total = 12 + 8 + len(txt) + 8 + len(nuevo)
    with open(ruta, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total))
        f.write(struct.pack("<II", len(txt), 0x4E4F534A))
        f.write(txt)
        f.write(struct.pack("<II", len(nuevo), 0x004E4942))
        f.write(nuevo)
    return js


def construye(p, canon, depura=False):
    """Construye el GLB de una persona. Devuelve su ficha para gente.json."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    arm, malla = importa_avatar(p)
    if p.get("quita"):
        quita_materiales(malla, p["quita"])
    triangula(malla.data)
    W, nombres = pesos(malla, arm)  # antes de reconstruir la malla (se pierden los grupos)
    endereza_caras(malla)
    clase, datos = segmenta(p, malla, W, nombres)
    rutas = texturas(p, clase, datos, depura)
    materiales = viste(p, malla, clase, datos, rutas, depura)
    # clips (el de caminar se remuestrea para que el paso corresponda a VELOCIDAD)
    pierna = arm.data.bones["Bip01 L Thigh"].length + arm.data.bones["Bip01 L Calf"].length
    crudo = muestrea(os.path.join(ROCKETBOX, CLIPS[p["sexo"]]["caminar"]))
    k = pierna / crudo["pierna"]
    zancada = abs(crudo["avance"].y) * k
    n_cam = int(round(zancada / VELOCIDAD * FPS))
    cam = muestrea(os.path.join(ROCKETBOX, CLIPS[p["sexo"]]["caminar"]), n_destino=n_cam)
    qui = muestrea(os.path.join(ROCKETBOX, CLIPS[p["sexo"]]["quieto"]))
    hornea_dedos(arm, malla, W, nombres, cam["cuadros"][0]["R"])
    W2, huesos = reduce_esqueleto(arm, malla, W, nombres)
    giro = reposo_canonico(arm, malla, W2, huesos, canon)
    a_q, n_q = crea_accion(arm, malla, "quieto", qui, k, False)
    a_c, n_c = crea_accion(arm, malla, "caminar", cam, k, True)
    # pose de reposo limpia para exportar
    arm.animation_data.action = None
    for pb in arm.pose.bones:
        pb.rotation_quaternion = Quaternion()
        pb.location = (0, 0, 0)
    bpy.context.view_layer.update()
    me = malla.data
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    altura = float(co[:, 2].max() - min(co[:, 2].min(), 0))
    arm.name = "persona"
    arm.data.name = "esqueleto"
    malla.name = "cuerpo"
    me.name = "cuerpo"
    os.makedirs(SALIDA, exist_ok=True)
    ruta = os.path.join(SALIDA, p["id"] + ".glb")
    for o in bpy.data.objects:
        o.select_set(o in (arm, malla))
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.gltf(
        filepath=ruta, export_format="GLB", use_selection=True, export_yup=True,
        export_apply=False, export_skins=True, export_all_influences=False, export_influence_nb=4,
        export_morph=False, export_cameras=False, export_lights=False, export_extras=False,
        export_materials="EXPORT", export_image_format="AUTO", export_tangents=False,
        export_animations=True, export_animation_mode="ACTIONS", export_force_sampling=True,
        export_frame_range=False, export_anim_single_armature=True, export_bake_animation=False,
        export_optimize_animation_size=False, export_def_bones=False,
        export_draco_mesh_compression_enable=False)
    colores = {n: hexa_lineal(COLORES_DEPURA[n] if depura else p["colores"][n])
               for n in materiales if n in p["colores"]}
    alfa = [n for n in materiales if n == "pelo"]
    js = parchea_glb(ruta, colores, alfa)
    tris = len(me.polygons)
    ficha = dict(
        archivo=p["id"] + ".glb", sexo=p["sexo"], rol=p["rol"], altura=round(altura, 3),
        descripcion=p["nota"], materiales=materiales,
        tintables={n: hexa(p["colores"][n]) for n in materiales if n in p["colores"]},
        alfa=alfa, triangulos=tris, huesos=len(huesos),
        clips={"caminar": round(n_c / FPS, 4), "quieto": round(n_q / FPS, 4)},
        velocidad=round(zancada / (n_c / FPS), 3), zancada=round(zancada, 3),
        fuente="Microsoft-Rocketbox/Assets/Avatars/" + p["fuente"],
        kb=round(os.path.getsize(ruta) / 1024))
    print("✓ %s  %s  %d tris  %d kB  %.2f m  caminar %.2fs @ %.2f m/s  reposo corregido %.1f°  clips GLB: %s" % (
        p["id"], p["fuente"], tris, ficha["kb"], altura, n_c / FPS, ficha["velocidad"], giro,
        [a["name"] for a in js.get("animations", [])]))
    return ficha, huesos


# ───────────────────────────────── verificación ─────────────────────────────────

LEJOS = 200.0  # separación entre filas de una hoja (cada fila se renderiza aparte)
PICADO = math.radians(7)  # la cámara mira un poco hacia abajo para ver el piso y las sombras


def _apunta(cam, cx, z=0.93):
    cam.rotation_euler = (math.pi / 2 - PICADO, 0, 0)
    cam.location = (cx, -30 * math.cos(PICADO), z + 30 * math.sin(PICADO))


def _escena_estudio(ancho, alto, muestras=32):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = muestras
    sc.cycles.use_denoising = True
    sc.cycles.transparent_max_bounces = 64  # muchas tarjetas de pelo encimadas: con 8 salen negras
    sc.render.resolution_x, sc.render.resolution_y = ancho, alto
    sc.render.fps = FPS
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("cielo")
    sc.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    fondo = [n for n in w.node_tree.nodes if n.type == "BACKGROUND"][0]
    fondo.inputs[0].default_value = (0.62, 0.74, 0.95, 1)
    fondo.inputs[1].default_value = 0.9
    sol = bpy.data.objects.new("sol", bpy.data.lights.new("sol", "SUN"))
    sc.collection.objects.link(sol)
    sol.data.energy = 3.2
    sol.data.angle = math.radians(3)
    sol.rotation_euler = (math.radians(52), 0, math.radians(-35))
    me = bpy.data.meshes.new("piso")
    me.from_pydata([(-900, -900, 0), (900, -900, 0), (900, 900, 0), (-900, 900, 0)], [], [(0, 1, 2, 3)])
    piso = bpy.data.objects.new("piso", me)
    sc.collection.objects.link(piso)
    m = bpy.data.materials.new("piso")
    try:
        m.use_nodes = True
    except Exception:
        pass
    b = [n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"][0]
    b.inputs["Base Color"].default_value = (0.5, 0.5, 0.5, 1)
    b.inputs["Roughness"].default_value = 0.9
    me.materials.append(m)
    cam = bpy.data.objects.new("camara", bpy.data.cameras.new("camara"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    return sc, cam


def _posa_glb(ruta, clip, fraccion, x, giro=0.0):
    """Importa un GLB, lo posa en «clip» a la fracción dada del ciclo y deja en la escena
    una copia estática de la malla en (x, y). Devuelve info de la importación."""
    sc = bpy.context.scene
    antes = set(o.name for o in bpy.data.objects)
    acc_antes = set(a.name for a in bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=ruta, disable_bone_shape=True)
    nuevos = [o for o in bpy.data.objects if o.name not in antes]
    arm = [o for o in nuevos if o.type == "ARMATURE"][0]
    mallas = [o for o in nuevos if o.type == "MESH" and o.parent == arm]
    acciones = [a for a in bpy.data.actions if a.name not in acc_antes]
    act = [a for a in acciones if a.name.split(".")[0].split("_")[0] == clip][0]
    arm.animation_data_create()
    arm.animation_data.action = act
    try:
        if arm.animation_data.action_slot is None and act.slots:
            arm.animation_data.action_slot = act.slots[0]
    except Exception:
        pass
    f0, f1 = act.frame_range
    t = f0 + (f1 - f0) * fraccion
    sc.frame_set(int(math.floor(t)), subframe=t - math.floor(t))
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    copias = []
    for mo in mallas:
        me = bpy.data.meshes.new_from_object(mo.evaluated_get(dg))
        me.transform(mo.matrix_world)
        o = bpy.data.objects.new("copia", me)
        sc.collection.objects.link(o)
        o.location = (x, 0, 0)
        o.rotation_euler = (0, 0, giro)
        copias.append(o)
    info = dict(acciones=sorted(a.name for a in acciones), huesos=len(arm.data.bones),
                rango=(f0, f1), mallas=len(mallas))
    for o in nuevos:
        bpy.data.objects.remove(o)
    for a in acciones:
        bpy.data.actions.remove(a)
    return info, copias


def hoja_contacto(fichas, ruta_png, atras=False):
    """Todas las personas lado a lado, a media zancada, con luz de día neutra."""
    sc, cam = _escena_estudio(1600, 900)
    n = len(fichas)
    filas = 2 if n > 7 else 1
    por_fila = (n + filas - 1) // filas
    paso = 1.0
    for i, f in enumerate(fichas):
        fila, col = divmod(i, por_fila)
        x = (col - (por_fila - 1) / 2) * paso
        # dos filas: la de atrás se coloca arriba en la imagen con una segunda cámara virtual
        _posa_glb(os.path.join(SALIDA, f["archivo"]), "caminar", 0.12 + 0.5 * (i % 2), x + fila * LEJOS,
                  giro=math.radians((18 if i % 2 else -18) + (180 if atras else 0)))
    cam.data.type = "ORTHO"
    alto_fila = 2.05
    cam.data.ortho_scale = max(por_fila * paso + 0.3, alto_fila * filas * 1600 / 900)
    if filas == 1:
        _apunta(cam, 0)
        sc.render.filepath = ruta_png
        bpy.ops.render.render(write_still=True)
        return
    partes = []
    sc.render.resolution_y = 450
    cam.data.ortho_scale = max(por_fila * paso + 0.3, alto_fila * 1600 / 450)
    for fila in range(filas):
        _apunta(cam, fila * LEJOS)
        sc.render.filepath = os.path.join(TMP, "hoja_fila%d.png" % fila)
        bpy.ops.render.render(write_still=True)
        partes.append(Image.open(sc.render.filepath).convert("RGB"))
    hoja = Image.new("RGB", (1600, 450 * filas))
    for i, im in enumerate(partes):
        hoja.paste(im, (0, 450 * i))
    d = ImageDraw.Draw(hoja)
    for i, f in enumerate(fichas):
        fila, col = divmod(i, por_fila)
        x = 800 + (col - (por_fila - 1) / 2) * paso / cam.data.ortho_scale * 1600
        d.text((x - 30, 450 * fila + 6), "%s %s %s" % (f["archivo"][:-4], f["sexo"], f["rol"]), fill=(20, 20, 20))
    hoja.save(ruta_png)


def hoja_ciclo(ficha, ruta_png):
    """Cuatro cuadros del ciclo de caminata de una persona: de lado (arriba) y de frente."""
    sc, cam = _escena_estudio(1600, 900)
    sc.render.resolution_y = 450
    ruta = os.path.join(SALIDA, ficha["archivo"])
    for i, fr in enumerate((0.0, 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875)):
        _posa_glb(ruta, "caminar", fr, (i - 3.5) * 0.9, giro=math.radians(90))
        _posa_glb(ruta, "caminar", fr, (i - 3.5) * 0.9 + LEJOS, giro=0.0)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 2.05 * 1600 / 450
    partes = []
    for fila in range(2):
        _apunta(cam, fila * LEJOS)
        sc.render.filepath = os.path.join(TMP, "ciclo_fila%d.png" % fila)
        bpy.ops.render.render(write_still=True)
        partes.append(Image.open(sc.render.filepath).convert("RGB"))
    hoja = Image.new("RGB", (1600, 900))
    hoja.paste(partes[0], (0, 0))
    hoja.paste(partes[1], (0, 450))
    hoja.save(ruta_png)


def valida(ficha):
    """Reimporta un GLB en una escena limpia y comprueba esqueleto, pesos y animaciones."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    ruta = os.path.join(SALIDA, ficha["archivo"])
    bpy.ops.import_scene.gltf(filepath=ruta, disable_bone_shape=True)
    arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
    mallas = [o for o in bpy.data.objects if o.type == "MESH" and o.parent == arm]
    assert len(bpy.data.actions) == 2, [a.name for a in bpy.data.actions]
    acciones = {a.name: a for a in bpy.data.actions}
    assert "caminar" in acciones and "quieto" in acciones, sorted(acciones)
    assert len(arm.data.bones) == len(HUESOS), len(arm.data.bones)
    assert set(b.name for b in arm.data.bones) == set(HUESOS.values())
    for mo in mallas:
        assert any(m.type == "ARMATURE" and m.object == arm for m in mo.modifiers), "sin modificador de armadura"
        sin = sum(1 for v in mo.data.vertices if not v.groups)
        assert sin == 0, "%d vértices sin pesos" % sin
        assert max(len(v.groups) for v in mo.data.vertices) <= 4

    def forma(act, fr):
        arm.animation_data_create()
        arm.animation_data.action = act
        try:
            if arm.animation_data.action_slot is None and act.slots:
                arm.animation_data.action_slot = act.slots[0]
        except Exception:
            pass
        f0, f1 = act.frame_range
        t = f0 + (f1 - f0) * fr
        sc.frame_set(int(math.floor(t)), subframe=t - math.floor(t))
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        cs = []
        for mo in mallas:
            e = mo.evaluated_get(dg)
            m = e.to_mesh()
            c = np.array([(e.matrix_world @ v.co)[:] for v in m.vertices])
            e.to_mesh_clear()
            cs.append(c)
        return np.concatenate(cs)
    res = {}
    for nombre in ("caminar", "quieto"):
        a = acciones[nombre]
        c0, c25, c50, c1 = (forma(a, x) for x in (0.0, 0.25, 0.5, 1.0))
        res[nombre] = dict(
            duracion=round((a.frame_range[1] - a.frame_range[0]) / FPS, 3),
            cierre_mm=round(float(np.abs(c0 - c1).max()) * 1000, 3),
            movimiento_m=round(float(np.abs(c0 - c50).max()), 3),
            ancho_m=round(float(c25[:, 0].max() - c25[:, 0].min()), 3),
            alto_m=round(float(c25[:, 2].max()), 3),
            piso_m=round(float(min(c0[:, 2].min(), c25[:, 2].min(), c50[:, 2].min())), 3),
            centro_xy=[round(float(x), 3) for x in c25[:, :2].mean(0)])
        assert np.isfinite(c25).all()
        assert res[nombre]["cierre_mm"] < 1.0, "el ciclo no cierra"
    # deslizamiento: mientras un pie apoya, debe ir hacia atrás a la velocidad de avance
    a = acciones["caminar"]
    forma(a, 0.0)
    f0, f1 = a.frame_range
    n = int(round(f1 - f0))
    pos = []
    for i in range(n + 1):
        sc.frame_set(int(f0) + i)
        bpy.context.view_layer.update()
        pos.append([(arm.matrix_world @ arm.pose.bones[h].head)[:] for h in ("pie_i", "pie_d")])
    pos = np.array(pos)  # (cuadros, 2 pies, xyz); el personaje mira a −Y
    vel = (pos[1:, :, 1] - pos[:-1, :, 1]) * FPS
    alt = (pos[1:, :, 2] + pos[:-1, :, 2]) / 2
    apoyo = alt < alt.min(0) + 0.012
    v_apoyo = float(vel[apoyo].mean())
    res["caminar"]["velocidad_pie_apoyado"] = round(v_apoyo, 3)
    res["caminar"]["velocidad_declarada"] = ficha["velocidad"]
    res["caminar"]["zancada_m"] = ficha["zancada"]
    assert abs(v_apoyo - ficha["velocidad"]) < 0.25, "los pies patinan: %.2f m/s" % v_apoyo
    assert res["caminar"]["movimiento_m"] > 0.15, "la caminata no mueve la malla"
    assert res["caminar"]["ancho_m"] < 0.9, "brazos en T durante la caminata"
    print("✓ validación de", ficha["archivo"], json.dumps(res, ensure_ascii=False))
    return res


# ───────────────────────────────── textos ─────────────────────────────────

def escribe_json(fichas, huesos):
    tint = []
    for f in fichas:
        for n in f["tintables"]:
            if n not in tint:
                tint.append(n)
    doc = dict(
        nota="Generado por herramientas/estudio/gente.py — no editar a mano.",
        velocidad=VELOCIDAD, fps=FPS, clips=["caminar", "quieto"],
        frente="+Z (glTF)", unidades="metros", huesos=huesos,
        tintables=tint, alfa=["pelo"],
        paleta=PALETA,
        ayuda=("Cada prenda tintable usa la textura del cuerpo en gris claro y pone el color con "
               "material.color (baseColorFactor): para variar, clona el material y cambia .color. "
               "«pelo» va con alphaTest 0.4 y doble cara; «cuerpo» (piel y calzado) y «cabeza» no se tiñen. "
               "«caminar» está en el sitio: avanza al personaje a `velocidad` m/s por timeScale. "
                 "Todas las personas comparten huesos y pose de reposo: un clip sirve para cualquiera "
                 "(entre mujer y hombre el piso se desplaza ±3 cm por la pista pelvis.position)."),
        personas=fichas)
    with open(os.path.join(SALIDA, "gente.json"), "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
        f.write("\n")


def escribe_creditos(fichas, commit):
    L = ["# RLR · Isla La Encantada — Ricardo López Reyero",
         "",
         "# Créditos y licencias de `web/mundo/modelos/gente/`",
         "",
         "Todos los personajes (`p01.glb` … `p%02d.glb`) se generan con `herramientas/estudio/gente.py`" % len(fichas),
         "a partir de **un solo origen**:",
         "",
         "**Microsoft Rocketbox Avatar Library** — <https://github.com/microsoft/Microsoft-Rocketbox>",
         "(commit `%s`). Copyright (c) 2020 Microsoft. **Licencia MIT.**" % commit,
         "",
         "De ahí salen las mallas, los esqueletos, las texturas y la captura de movimiento. Aquí se",
         "redistribuyen modificados: escala a metros, esqueleto reducido a 22 huesos renombrados, dedos",
         "horneados, texturas reducidas a 1024 px, ropa pasada a gris para poder teñirla y clips",
         "remuestreados (caminata en el sitio a %.1f m/s)." % VELOCIDAD,
         "",
         "| Archivo | Avatar de origen | Licencia |",
         "|---|---|---|"]
    for f in fichas:
        L.append("| `%s` | `%s` | MIT |" % (f["archivo"], f["fuente"].replace("Microsoft-Rocketbox/", "")))
    L += ["",
          "| Clip | Archivo de origen (`Assets/Animations/…`) | Licencia |",
          "|---|---|---|"]
    for sexo, d in CLIPS.items():
        for nombre, r in d.items():
            L.append("| `%s` (%s) | `%s` | MIT |" % (nombre, "mujeres" if sexo == "f" else "hombres", r.replace(ANIM, "")))
    L += ["",
          "No se usa ningún otro recurso de terceros (ni Mixamo, ni MakeHuman, ni Ready Player Me).",
          "",
          "Cita sugerida por los autores: M. Gonzalez-Franco et al., «The Rocketbox library and the utility",
          "of freely available rigged avatars», *Frontiers in Virtual Reality*, 2020,",
          "doi:10.3389/frvir.2020.561558.",
          "",
          "## Texto de la licencia (debe acompañar a las copias)",
          "",
          "```"]
    with open(os.path.join(ROCKETBOX, "LICENSE.md"), encoding="utf-8") as f:
        L += [x.rstrip() for x in f.read().strip().splitlines()]
    L += ["```", ""]
    with open(os.path.join(SALIDA, "CREDITOS.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))


def main():
    args = sys.argv[1:]
    solo = None
    if "--solo" in args:
        solo = args[args.index("--solo") + 1].split(",")
    depura = "--depura" in args
    if depura:  # los GLB de depuración no pisan los buenos
        global SALIDA
        SALIDA = os.path.join(TMP, "depura")
    personas = [p for p in PERSONAS if not solo or p["id"] in solo]
    os.makedirs(TMP, exist_ok=True)
    if "--sin-descarga" in args:
        commit = _git("rev-parse", "HEAD", cwd=ROCKETBOX).strip()
    else:
        commit = descarga(personas)
    if commit != REPO_COMMIT:
        print("! aviso: Rocketbox está en %s; se verificó con %s" % (commit, REPO_COMMIT))
    fichas, huesos = [], []
    canon = reposo_de_referencia()
    for p in personas:
        ficha, huesos = construye(p, canon, depura)
        fichas.append(ficha)
    if not solo and not depura:
        escribe_json(fichas, huesos)
        escribe_creditos(fichas, commit)
    if "--sin-hojas" not in args:
        suf = "_" + "_".join(solo) if solo else ""
        suf += "_depura" if depura else ""
        hoja_contacto(fichas, os.path.join(BORRADOR, "gente_hoja%s.png" % suf))
        hoja_ciclo(fichas[0], os.path.join(BORRADOR, "gente_ciclo%s.png" % suf))
        if depura:
            hoja_contacto(fichas, os.path.join(BORRADOR, "gente_hoja%s_atras.png" % suf), atras=True)
    for f in fichas:
        valida(f)
    print("listo:", SALIDA)


if __name__ == "__main__":
    main()
