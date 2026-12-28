# RLR · Isla La Encantada — Ricardo López Reyero
"""Retratos de estudio de un avatar con Cycles (CPU): rostro, perfil, cuerpo completo, espalda y sonrisa.

  python -I retrata.py <avatar.blend> <prefijo_salida> [--previo] [--vistas rostro,perfil,...] [--alto 1280]

OJO: esto es un render «de foto» (trazado de rayos, piel con dispersión subsuperficial). Lo que se ve en el
mundo web es el GLB en three.js: para eso está `captura.cjs`. Las dos series se entregan rotuladas.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

_RLR = "Ricardo López Reyero"


def luz(nombre, pos, apunta, potencia, tam, color=(1, 1, 1)):
    l = bpy.data.lights.new(nombre, "AREA")
    l.energy, l.size, l.color = potencia, tam, color
    o = bpy.data.objects.new(nombre, l)
    bpy.context.scene.collection.objects.link(o)
    o.location = pos
    o.rotation_euler = (Vector(apunta) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    return o


def estudio(alto_cabeza):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("estudio")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.20, 0.205, 0.22, 1)
    bg.inputs[1].default_value = 0.30
    z = alto_cabeza
    obj = (0, 0, z - 0.1)
    luces = [
        luz("principal", (1.5, -2.2, z + 0.75), obj, 150, 1.6, (1.0, 0.96, 0.91)),
        luz("relleno", (-2.2, -1.8, z + 0.1), obj, 38, 2.6, (0.92, 0.96, 1.0)),
        luz("contra_i", (-1.6, 2.2, z + 0.7), obj, 55, 1.2, (1.0, 0.97, 0.94)),
        luz("contra_d", (1.9, 1.9, z + 0.5), obj, 35, 1.2, (0.95, 0.97, 1.0)),
        luz("piso", (0.3, -1.6, 0.25), (0, 0, z * 0.45), 22, 2.5, (1.0, 0.95, 0.9)),
    ]
    # fondo sinfín
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
    piso = bpy.context.active_object
    m = bpy.data.materials.new("fondo")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.115, 0.118, 0.125, 1)
    b.inputs["Roughness"].default_value = 0.9
    piso.data.materials.append(m)
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 7, 0), rotation=(math.radians(90), 0, 0))
    bpy.context.active_object.data.materials.append(m)
    return luces


def main():
    args = sys.argv[1:]
    if "--" in args:
        args = args[args.index("--") + 1:]
    blend, prefijo = args[0], args[1]
    previo = "--previo" in args
    alto = int(args[args.index("--alto") + 1]) if "--alto" in args else (640 if previo else 1280)
    vistas = args[args.index("--vistas") + 1].split(",") if "--vistas" in args else ["rostro", "perfil", "cuerpo", "espalda", "sonrisa"]
    pose = args[args.index("--pose") + 1] if "--pose" in args else "quieto"
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))
    sc = bpy.context.scene
    rig = bpy.data.objects["avatar"]
    cuerpo = bpy.data.objects["cuerpo"]
    if pose in bpy.data.actions and pose != "reposo":
        rig.animation_data.action = bpy.data.actions[pose]
        acc = bpy.data.actions[pose]
        if hasattr(rig.animation_data, "action_slot") and acc.slots:
            rig.animation_data.action_slot = acc.slots[0]
        for tr in rig.animation_data.nla_tracks:
            tr.mute = True
        sc.frame_set(0)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    cab = rig.pose.bones["head"]
    ojo = (rig.matrix_world @ rig.pose.bones["eye_l"].head + rig.matrix_world @ rig.pose.bones["eye_r"].head) / 2
    ev = cuerpo.evaluated_get(dg)
    zs = [(ev.matrix_world @ v.co).z for v in ev.data.vertices]
    tope = max(zs)
    dir_frente = (rig.matrix_world @ cab.matrix).to_3x3() @ Vector((0, 0, 1))      # eje del hueso ≈ arriba
    estudio(tope)
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = int(os.environ.get("AVATARES_MUESTRAS", "20" if previo else "96"))
    sc.cycles.use_denoising = True
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03 if previo else 0.012
    sc.cycles.max_bounces = 6
    sc.cycles.transparent_max_bounces = 24
    sc.render.threads_mode = "FIXED"
    sc.render.threads = int(os.environ.get("AVATARES_HILOS", "3"))
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    sc.view_settings.exposure = 0.0
    sc.render.image_settings.file_format = "PNG"
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    sc.collection.objects.link(co)
    sc.camera = co
    cam.dof.use_dof = False

    def toma(nombre, objetivo, dist, ang_grados, lente, ancho, alto_px, elev=0.0):
        cam.lens = lente
        a = math.radians(ang_grados)
        t = Vector(objetivo)
        co.location = t + Vector((math.sin(a) * dist, -math.cos(a) * dist, elev))
        co.rotation_euler = (t - co.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.resolution_x, sc.render.resolution_y = ancho, alto_px
        sc.render.filepath = prefijo + "_" + nombre + ".png"
        bpy.ops.render.render(write_still=True)
        print("[retrato]", sc.render.filepath, flush=True)

    def expresion(nombre, valor):
        for o in bpy.data.objects:
            if o.type == "MESH" and o.data.shape_keys and nombre in o.data.shape_keys.key_blocks:
                o.data.shape_keys.key_blocks[nombre].value = valor

    cara = (ojo.x, ojo.y + 0.09, ojo.z - 0.035)
    w34 = int(alto * 0.75)
    if "rostro" in vistas:
        toma("rostro", cara, 1.05, 0, 85, w34, alto)
    if "perfil" in vistas:
        toma("perfil", cara, 1.05, 90, 85, w34, alto)
    if "tres_cuartos" in vistas:
        toma("tres_cuartos", cara, 1.05, 32, 85, w34, alto)
    if "cuerpo" in vistas:
        toma("cuerpo", (0, 0, tope * 0.50), tope * 3.05, 0, 70, int(alto * 0.5625), alto)
    if "espalda" in vistas:
        toma("espalda", (0, 0, tope * 0.50), tope * 3.05, 180, 70, int(alto * 0.5625), alto)
    if "sonrisa" in vistas:
        expresion("sonrisa", 1.0)
        toma("sonrisa", cara, 1.05, 14, 85, w34, alto)
        expresion("sonrisa", 0.0)
    for v in vistas:
        if v.startswith("expr:"):
            expresion(v[5:], 1.0)
            toma(v[5:], cara, 1.05, 0, 85, w34, alto)
            expresion(v[5:], 0.0)


if __name__ == "__main__":
    main()
