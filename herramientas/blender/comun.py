# RLR · Isla La Encantada — Ricardo López Reyero
# Utilidades comunes de la fábrica de objetos en Blender (todo hecho en casa, sin assets comprados).
# Convención: se modela en METROS con Z hacia arriba. Al exportar a FBX, Unreal convierte a cm.
# Para que una coordenada del plano (x norte, y este) caiga igual en Unreal, en Blender se usa y_b = -y.
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

_RLR = "Ricardo López Reyero"
_k, _rev = "EYE", 181218

# Paleta de la casa (lineal, 0–1) + aspereza. Los nombres son los slots de material que llegan a Unreal.
# Reflectancias físicas (lineales, como las mide una cámara): nada brilla de más y los colores vivos sí se ven vivos.
PALETA = {
    "Arena": ((0.72, 0.64, 0.50), 0.9), "ArenaMojada": ((0.45, 0.38, 0.28), 0.5),
    "Pasto": ((0.07, 0.20, 0.04), 0.9), "PastoSeco": ((0.16, 0.20, 0.06), 0.9),
    "Selva": ((0.03, 0.12, 0.025), 0.9), "Volcan": ((0.06, 0.15, 0.04), 0.9),
    "Roca": ((0.22, 0.20, 0.18), 0.95), "RocaVolcanica": ((0.05, 0.045, 0.045), 0.95),
    "Tronco": ((0.20, 0.16, 0.12), 0.9), "Nervadura": ((0.30, 0.30, 0.12), 0.7), "TroncoClaro": ((0.32, 0.27, 0.21), 0.9), "TroncoOscuro": ((0.10, 0.08, 0.06), 0.9),
    "Hoja": ((0.045, 0.16, 0.025), 0.55), "HojaClara": ((0.11, 0.27, 0.035), 0.55), "HojaAmarilla": ((0.35, 0.30, 0.06), 0.7),
    "Coco": ((0.18, 0.13, 0.04), 0.6), "CocoVerde": ((0.17, 0.28, 0.04), 0.5),
    "Flor": ((0.62, 0.02, 0.22), 0.6), "FlorRoja": ((0.70, 0.03, 0.02), 0.6), "FlorBlanca": ((0.82, 0.80, 0.70), 0.6),
    "FlorAmarilla": ((0.85, 0.60, 0.05), 0.6),
    "Estuco": ((0.78, 0.76, 0.70), 0.75), "EstucoArena": ((0.62, 0.55, 0.45), 0.8),
    "Madera": ((0.25, 0.13, 0.06), 0.6), "MaderaClara": ((0.45, 0.30, 0.17), 0.6), "MaderaOscura": ((0.08, 0.045, 0.025), 0.5),
    "Piedra": ((0.55, 0.50, 0.42), 0.8), "PiedraOscura": ((0.18, 0.17, 0.15), 0.8), "Marmol": ((0.80, 0.79, 0.76), 0.15),
    "Vidrio": ((0.05, 0.09, 0.10), 0.03), "Metal": ((0.60, 0.60, 0.62), 0.3), "Laton": ((0.90, 0.65, 0.30), 0.25),
    "MetalOscuro": ((0.03, 0.03, 0.035), 0.4), "Tela": ((0.80, 0.79, 0.76), 0.95), "TelaArena": ((0.55, 0.47, 0.35), 0.95),
    "TelaAzul": ((0.02, 0.05, 0.14), 0.95), "TelaTerracota": ((0.45, 0.12, 0.05), 0.95), "TelaTurquesa": ((0.0, 0.36, 0.38), 0.9),
    "TelaAmarilla": ((0.75, 0.55, 0.08), 0.9), "Paja": ((0.38, 0.28, 0.14), 0.95),
    "Agua": ((0.04, 0.55, 0.65), 0.05), "AguaAlberca": ((0.10, 0.70, 0.80), 0.05), "Mosaico": ((0.03, 0.30, 0.38), 0.3),
    "Asfalto": ((0.05, 0.05, 0.055), 0.85), "Pintura": ((0.80, 0.80, 0.80), 0.5), "Casco": ((0.85, 0.85, 0.85), 0.2),
    "Ceramica": ((0.85, 0.85, 0.84), 0.12), "Cromo": ((0.85, 0.85, 0.88), 0.08), "Luz": ((1.0, 0.75, 0.45), 0.5),
    "Concreto": ((0.40, 0.38, 0.35), 0.85), "Abismo": ((0.004, 0.045, 0.085), 0.9),
    "Teja": ((0.42, 0.15, 0.07), 0.8), "Cobre": ((0.80, 0.45, 0.30), 0.35),
}


def limpiar():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def material(nombre):
    if nombre in bpy.data.materials:
        return bpy.data.materials[nombre]
    color, rough = PALETA.get(nombre, ((0.8, 0.8, 0.8), 0.7))
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1)
        bsdf.inputs["Roughness"].default_value = rough
        if nombre in ("Metal", "Laton", "Cromo", "MetalOscuro"):
            bsdf.inputs["Metallic"].default_value = 1.0
    m.diffuse_color = (*color, 1)
    return m


def asignar(obj, nombre):
    obj.data.materials.clear()
    obj.data.materials.append(material(nombre))
    return obj


def _activo(obj):
    bpy.context.view_layer.objects.active = obj
    for o in bpy.context.selected_objects:
        o.select_set(False)
    obj.select_set(True)


def caja(nombre, cx, cy, cz, sx, sy, sz, mat, rot_z=0.0, bisel=0.0):
    """Caja con CENTRO en (cx, cy, cz) y tamaño (sx, sy, sz) en metros."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, cy, cz), rotation=(0, 0, rot_z))
    o = bpy.context.active_object
    o.name = nombre
    o.scale = (sx, sy, sz)
    aplicar(o)
    if bisel > 0:
        m = o.modifiers.new("bisel", "BEVEL")
        m.width = bisel
        m.segments = 2
        m.limit_method = "ANGLE"
        aplicar_mods(o)
    return asignar(o, mat)


def cilindro(nombre, cx, cy, cz, radio, alto, mat, lados=24, radio_arriba=None, rot=(0, 0, 0)):
    if radio_arriba is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=lados, radius=radio, depth=alto, location=(cx, cy, cz), rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=lados, radius1=radio, radius2=radio_arriba, depth=alto,
                                        location=(cx, cy, cz), rotation=rot)
    o = bpy.context.active_object
    o.name = nombre
    return asignar(o, mat)


def esfera(nombre, cx, cy, cz, rx, ry, rz, mat, sub=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1, location=(cx, cy, cz))
    o = bpy.context.active_object
    o.name = nombre
    o.scale = (rx, ry, rz)
    aplicar(o)
    return asignar(o, mat)


def aplicar(o):
    _activo(o)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)


def aplicar_mods(o):
    _activo(o)
    for m in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)


def peso_viento(o, fn=None):
    """Guarda en el color de vértice (R) cuánto se mueve con el viento: 0 = fijo, 1 = punta que se mece."""
    me = o.data
    attr = me.color_attributes.get("Viento") or me.color_attributes.new("Viento", "FLOAT_COLOR", "POINT")
    for i, v in enumerate(me.vertices):
        w = fn(v) if fn else 0.0
        attr.data[i].color = (w, 0.0, 0.0, 1.0)
    return o


def unir(objs, nombre):
    """Junta varios objetos en uno (conserva los slots de material y el peso de viento)."""
    objs = [o for o in objs if o is not None]
    if any(o.data.color_attributes.get("Viento") for o in objs):
        for o in objs:
            if not o.data.color_attributes.get("Viento"):
                peso_viento(o)
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.active_object
    o.name = nombre
    return o


def sector(nombre, r_in, r_out, a0, a1, z0, z1, mat, pasos=24):
    """Sector de anillo (para el restaurante en abanico y terrazas curvas). Ángulos en grados desde +X."""
    bm = bmesh.new()
    capas = []
    for z in (z0, z1):
        fila = []
        for i in range(pasos + 1):
            a = math.radians(a0 + (a1 - a0) * i / pasos)
            fila.append((bm.verts.new((r_in * math.cos(a), r_in * math.sin(a), z)),
                         bm.verts.new((r_out * math.cos(a), r_out * math.sin(a), z))))
        capas.append(fila)
    abajo, arriba = capas
    for i in range(pasos):
        bm.faces.new((arriba[i][0], arriba[i][1], arriba[i + 1][1], arriba[i + 1][0]))
        bm.faces.new((abajo[i][0], abajo[i + 1][0], abajo[i + 1][1], abajo[i][1]))
        bm.faces.new((abajo[i][1], abajo[i + 1][1], arriba[i + 1][1], arriba[i][1]))
        if r_in > 0:
            bm.faces.new((abajo[i][0], arriba[i][0], arriba[i + 1][0], abajo[i + 1][0]))
    for j in (0, pasos):
        bm.faces.new((abajo[j][0], abajo[j][1], arriba[j][1], arriba[j][0]))
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nombre, me)
    bpy.context.collection.objects.link(o)
    me.validate()
    return asignar(o, mat)


def suave(o):
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def mover(o, dx, dy, dz, rot_z=0.0, escala=1.0):
    o.matrix_world = Matrix.Translation((dx, dy, dz)) @ Matrix.Rotation(rot_z, 4, "Z") @ Matrix.Scale(escala, 4) @ o.matrix_world
    return o


def copiar(o):
    c = o.copy()
    c.data = o.data.copy()
    bpy.context.collection.objects.link(c)
    return c


def origen_al_piso(o):
    """Pivote al centro abajo (así se apoya en el suelo en Unreal)."""
    xs = [v.co.x for v in o.data.vertices]
    ys = [v.co.y for v in o.data.vertices]
    zs = [v.co.z for v in o.data.vertices]
    c = Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(zs)))
    o.data.transform(Matrix.Translation(-c))
    o.location = (0, 0, 0)
    return o


TRANSPARENTES = {"Vidrio", "Agua", "AguaAlberca"}


def separar_transparente(o, nombre):
    """Saca las caras de vidrio/agua a otro objeto. Devuelve ese objeto o None si no hay."""
    idx = {i for i, m in enumerate(o.data.materials) if m and m.name in TRANSPARENTES}
    if not idx or len(idx) == len(o.data.materials):
        return None
    t = copiar(o)
    t.name = nombre
    for obj, quitar in ((o, idx), (t, set(range(len(o.data.materials))) - idx)):
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in quitar], context="FACES")
        bm.to_mesh(obj.data)
        bm.free()
        # quitar slots vacíos para no arrastrar materiales que ya no se usan
        usados = {p.material_index for p in obj.data.polygons}
        _activo(obj)
        for i in sorted(set(range(len(obj.data.materials))) - usados, reverse=True):
            obj.active_material_index = i
            bpy.ops.object.material_slot_remove()
    return t


def exportar(o, ruta):
    for x in bpy.context.selected_objects:
        x.select_set(False)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    # Blender trabaja en metros; el FBX declara metros y Unreal convierte a centímetros solo
    bpy.ops.export_scene.fbx(filepath=str(ruta), use_selection=True, apply_unit_scale=False, global_scale=1.0,
                             apply_scale_options="FBX_SCALE_NONE", object_types={"MESH"},
                             mesh_smooth_type="FACE", use_mesh_modifiers=True, add_leaf_bones=False,
                             colors_type="LINEAR",
                             bake_anim=False, axis_forward="-Z", axis_up="Y")


def sembrar(semilla):
    random.seed(semilla)
    return random
