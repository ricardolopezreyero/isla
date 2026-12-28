# RLR · Isla La Encantada — Ricardo López Reyero
# Utilerías de Blender para la fábrica de modelos: piezas hechas de cajas, cilindros y prismas con
# materiales por nombre, biseles, UV en caja (metros) y exportación a GLB para la web.
import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

_RLR = "Ricardo López Reyero"


def coleccion(nombre, padre=None):
    c = bpy.data.collections.get(nombre)
    if c is None:
        c = bpy.data.collections.new(nombre)
        (padre or bpy.context.scene.collection).children.link(c)
    return c


def malla_np(nombre, co, caras4=None, caras3=None, suave=True):
    """Malla desde arreglos numpy: co (N,3); caras4 (F,4) y/o caras3 (F,3)."""
    me = bpy.data.meshes.new(nombre)
    co = np.asarray(co, dtype=np.float32)
    me.vertices.add(len(co))
    me.vertices.foreach_set("co", co.ravel())
    partes, totales = [], []
    if caras4 is not None and len(caras4):
        partes.append(np.asarray(caras4, dtype=np.int32).ravel())
        totales.append(np.full(len(caras4), 4, dtype=np.int32))
    if caras3 is not None and len(caras3):
        partes.append(np.asarray(caras3, dtype=np.int32).ravel())
        totales.append(np.full(len(caras3), 3, dtype=np.int32))
    if partes:
        lazos = np.concatenate(partes)
        tot = np.concatenate(totales)
        ini = np.concatenate([[0], np.cumsum(tot)[:-1]]).astype(np.int32)
        me.loops.add(len(lazos))
        me.loops.foreach_set("vertex_index", lazos)
        me.polygons.add(len(tot))
        me.polygons.foreach_set("loop_start", ini)
        me.polygons.foreach_set("loop_total", tot)
        if suave:
            me.polygons.foreach_set("use_smooth", np.ones(len(tot), dtype=bool))
    me.update(calc_edges=True)
    return me


def objeto(nombre, me, col, loc=(0, 0, 0), rz=0.0, escala=1.0):
    ob = bpy.data.objects.new(nombre, me)
    ob.location = loc
    ob.rotation_euler = (0, 0, rz)
    ob.scale = (escala,) * 3 if np.isscalar(escala) else escala
    col.objects.link(ob)
    return ob


def rz_mira(mira_grados):
    """Giro en Z para que el frente local (+Y) vea hacia θ = mira (grados desde el norte hacia el este)."""
    return -math.radians(mira_grados)


class Pieza:
    """Acumula cajas, cilindros y mallas sueltas en un bmesh, con materiales por nombre."""

    def __init__(self, nombre):
        self.nombre = nombre
        self.bm = bmesh.new()
        self.mats = []
        self.recalcula = True
        self._grupos = []          # grupos abiertos con inicio(): cada primitiva nueva se anota en todos

    def _anota(self, verts):
        for g in self._grupos:
            g.extend(verts)
        return verts

    def _mi(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def caja(self, x0, x1, y0, y1, z0, z1, mat, rz=0.0, rx=0.0, ry=0.0, pivote=None):
        """Caja entre dos esquinas. Giros (radianes) alrededor de `pivote` (por omisión, su centro)."""
        mi = self._mi(mat)
        x0, x1 = min(x0, x1), max(x0, x1)
        y0, y1 = min(y0, y1), max(y0, y1)
        z0, z1 = min(z0, z1), max(z0, z1)
        cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
        m = Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1))
        if rz or rx or ry:
            p = Vector(pivote if pivote else (cx, cy, cz))
            giro = Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rx, 4, 'X')
            m = Matrix.Translation(p) @ giro @ Matrix.Translation(-p) @ m
        r = bmesh.ops.create_cube(self.bm, size=1.0, matrix=m)
        for f in {f for v in r["verts"] for f in v.link_faces}:
            f.material_index = mi
        return self._anota(r["verts"])

    def transforma(self, verts, m):
        bmesh.ops.transform(self.bm, matrix=m, verts=verts)

    def espejo_x(self):
        bmesh.ops.scale(self.bm, vec=(-1, 1, 1), verts=self.bm.verts)
        bmesh.ops.reverse_faces(self.bm, faces=self.bm.faces)

    def inicio(self):
        """Abre un grupo: los vértices creados después se pueden mover juntos con `mueve_desde(grupo, …)`.
        (Se anotan uno por uno: el orden interno de los vértices de Blender no es de fiar.)"""
        g = []
        self._grupos.append(g)
        return g

    def mueve_desde(self, grupo, loc=(0, 0, 0), rz=0.0, escala=1.0):
        self._grupos = [g for g in self._grupos if g is not grupo]
        m = Matrix.Translation(loc) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Diagonal((escala, escala, escala, 1))
        bmesh.ops.transform(self.bm, matrix=m, verts=grupo)
        return grupo

    def cilindro(self, x, y, z0, z1, r, mat, seg=24, r2=None, tapas=True, suave=True):
        mi = self._mi(mat)
        m = Matrix.Translation((x, y, (z0 + z1) / 2))
        res = bmesh.ops.create_cone(self.bm, cap_ends=tapas, cap_tris=False, segments=seg, radius1=r,
                                    radius2=r if r2 is None else r2, depth=abs(z1 - z0), matrix=m)
        for f in {f for v in res["verts"] for f in v.link_faces}:
            f.material_index = mi
            f.smooth = suave and len(f.verts) == 4
        return self._anota(res["verts"])

    def esfera(self, x, y, z, r, mat, sx=1.0, sy=1.0, sz=1.0, sub=2):
        mi = self._mi(mat)
        m = Matrix.Translation((x, y, z)) @ Matrix.Diagonal((sx, sy, sz, 1))
        res = bmesh.ops.create_icosphere(self.bm, subdivisions=sub, radius=r, matrix=m)
        for f in {f for v in res["verts"] for f in v.link_faces}:
            f.material_index = mi
            f.smooth = True
        return self._anota(res["verts"])

    def poligono(self, pts, z0, z1, mat, suave=False):
        """Prisma con base poligonal (lista de (x, y), antihorario) entre z0 y z1."""
        mi = self._mi(mat)
        bm = self.bm
        ab = [bm.verts.new((x, y, z0)) for x, y in pts]
        ar = [bm.verts.new((x, y, z1)) for x, y in pts]
        n = len(pts)
        caras = [bm.faces.new(ar), bm.faces.new(ab[::-1])]
        for i in range(n):
            f = bm.faces.new((ab[i], ab[(i + 1) % n], ar[(i + 1) % n], ar[i]))
            f.smooth = suave
            caras.append(f)
        for f in caras:
            f.material_index = mi
        self._anota(ab + ar)
        return caras

    def cara(self, pts3, mat, suave=False):
        mi = self._mi(mat)
        f = self.bm.faces.new(self._anota([self.bm.verts.new(p) for p in pts3]))
        f.material_index = mi
        f.smooth = suave
        return f

    def malla(self, co, caras, mat, suave=True):
        mi = self._mi(mat)
        vs = self._anota([self.bm.verts.new(tuple(p)) for p in co])
        for c in caras:
            f = self.bm.faces.new([vs[i] for i in c])
            f.material_index = mi
            f.smooth = suave

    def termina(self, col=None, bisel=0.0, seg=1):
        """Crea el objeto con UV en caja (metros). bisel > 0 mata las aristas vivas."""
        me = bpy.data.meshes.new(self.nombre)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces) if self.recalcula else None
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(mat(m))
        ob = bpy.data.objects.new(self.nombre, me)
        (col or bpy.context.scene.collection).objects.link(ob)
        if bisel > 0:
            aplica_bisel(ob, bisel, seg)
        uv_caja(ob.data)
        return ob


def mat(nombre):
    """Material sólo con nombre: en la web, js/materiales.js le da su aspecto."""
    m = bpy.data.materials.get(nombre)
    if m is None:
        m = bpy.data.materials.new(nombre)
    return m


def uv_caja(me):
    """UV por proyección en caja, en metros (la web escala cada material)."""
    n = len(me.loops)
    if n == 0:
        return
    co = np.empty(len(me.vertices) * 3, dtype=np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    li = np.empty(n, dtype=np.int32)
    me.loops.foreach_get("vertex_index", li)
    nor = np.empty(len(me.polygons) * 3, dtype=np.float32)
    me.polygons.foreach_get("normal", nor)
    nor = np.abs(nor.reshape(-1, 3))
    tot = np.empty(len(me.polygons), dtype=np.int32)
    me.polygons.foreach_get("loop_total", tot)
    eje = np.repeat(np.argmax(nor, axis=1), tot)
    p = co[li]
    uv = np.empty((n, 2), dtype=np.float32)
    uv[:, 0] = np.where(eje == 0, p[:, 1], p[:, 0])
    uv[:, 1] = np.where(eje == 2, p[:, 1], p[:, 2])
    capa = me.uv_layers.new(name="UVMap") if not me.uv_layers else me.uv_layers[0]
    capa.data.foreach_set("uv", uv.ravel())


def exporta_glb(ruta, objetos):
    """Exporta los objetos dados a un GLB (Y arriba, sin texturas: los materiales van por nombre)."""
    bpy.ops.object.select_all(action='DESELECT')
    for o in objetos:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objetos[0]
    bpy.ops.export_scene.gltf(filepath=str(ruta), export_format='GLB', use_selection=True, export_yup=True,
                              export_apply=True, export_materials='EXPORT', export_texcoords=True, export_normals=True,
                              export_extras=True, export_animations=False, export_cameras=False, export_lights=False)


def aplica_bisel(ob, ancho=0.02, seg=1):
    """Bisel en las aristas vivas + normales ponderadas por área: los muros quedan planos y el canto atrapa la luz."""
    mod = ob.modifiers.new("bisel", 'BEVEL')
    mod.width = ancho
    mod.segments = seg
    mod.limit_method = 'ANGLE'
    mod.angle_limit = math.radians(40)
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    nueva = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    vieja = ob.data
    ob.modifiers.clear()
    ob.data = nueva
    nueva.name = vieja.name
    bpy.data.meshes.remove(vieja)
    me = ob.data
    np_ = len(me.polygons)
    nor = np.empty(np_ * 3, dtype=np.float32); me.polygons.foreach_get("normal", nor); nor = nor.reshape(-1, 3)
    area = np.empty(np_, dtype=np.float32); me.polygons.foreach_get("area", area)
    tot = np.empty(np_, dtype=np.int32); me.polygons.foreach_get("loop_total", tot)
    li = np.empty(len(me.loops), dtype=np.int32); me.loops.foreach_get("vertex_index", li)
    acc = np.zeros((len(me.vertices), 3), dtype=np.float64)
    np.add.at(acc, li, np.repeat(nor * (area[:, None] ** 1.5), tot, axis=0))
    acc /= np.maximum(np.linalg.norm(acc, axis=1, keepdims=True), 1e-12)
    me.polygons.foreach_set("use_smooth", np.ones(np_, dtype=bool))
    me.normals_split_custom_set_from_vertices(acc.tolist())
