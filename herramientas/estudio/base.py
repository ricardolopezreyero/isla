# RLR · Isla La Encantada — Ricardo López Reyero
# Utilerías de Blender para el estudio: mallas desde numpy, piezas hechas de cajas y cilindros,
# biseles, copias ligadas (instancias) y siembra masiva por caras.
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

    def _mi(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def caja(self, x0, x1, y0, y1, z0, z1, mat, rz=0.0, pivote=None):
        mi = self._mi(mat)
        cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
        m = Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), 1))
        if rz:
            p = Vector(pivote if pivote else (cx, cy, 0))
            m = Matrix.Translation(p) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Translation(-p) @ m
        r = bmesh.ops.create_cube(self.bm, size=1.0, matrix=m)
        for f in {f for v in r["verts"] for f in v.link_faces}:
            f.material_index = mi
        return r["verts"]

    def cilindro(self, x, y, z0, z1, r, mat, seg=24, r2=None, tapas=True, suave=True):
        mi = self._mi(mat)
        m = Matrix.Translation((x, y, (z0 + z1) / 2))
        res = bmesh.ops.create_cone(self.bm, cap_ends=tapas, cap_tris=False, segments=seg, radius1=r,
                                    radius2=r if r2 is None else r2, depth=abs(z1 - z0), matrix=m)
        for f in {f for v in res["verts"] for f in v.link_faces}:
            f.material_index = mi
            f.smooth = suave and len(f.verts) == 4
        return res["verts"]

    def esfera(self, x, y, z, r, mat, sx=1.0, sy=1.0, sz=1.0, sub=2):
        mi = self._mi(mat)
        m = Matrix.Translation((x, y, z)) @ Matrix.Diagonal((sx, sy, sz, 1))
        res = bmesh.ops.create_icosphere(self.bm, subdivisions=sub, radius=r, matrix=m)
        for f in {f for v in res["verts"] for f in v.link_faces}:
            f.material_index = mi
            f.smooth = True
        return res["verts"]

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
        return caras

    def cara(self, pts3, mat, suave=False):
        mi = self._mi(mat)
        f = self.bm.faces.new([self.bm.verts.new(p) for p in pts3])
        f.material_index = mi
        f.smooth = suave
        return f

    def malla(self, co, caras, mat, suave=True):
        mi = self._mi(mat)
        vs = [self.bm.verts.new(tuple(p)) for p in co]
        for c in caras:
            f = self.bm.faces.new([vs[i] for i in c])
            f.material_index = mi
            f.smooth = suave

    def termina(self, col=None, bisel=0.0, seg=2, loc=(0, 0, 0), rz=0.0, mats=None):
        """Crea el objeto. bisel > 0 redondea aristas (y se aplica para poder instanciar)."""
        from materiales import M
        me = bpy.data.meshes.new(self.nombre)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(M(m))
        ob = bpy.data.objects.new(self.nombre, me)
        ob.location = loc
        ob.rotation_euler = (0, 0, rz)
        (col or bpy.context.scene.collection).objects.link(ob)
        if bisel > 0:
            aplica_bisel(ob, bisel, seg)
        return ob


def aplica_bisel(ob, ancho=0.02, seg=2):
    mod = ob.modifiers.new("bisel", 'BEVEL')
    mod.width = ancho
    mod.segments = seg
    mod.limit_method = 'ANGLE'
    mod.angle_limit = math.radians(40)
    mod.harden_normals = True
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    nueva = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    vieja = ob.data
    ob.modifiers.clear()
    ob.data = nueva
    nueva.name = vieja.name
    bpy.data.meshes.remove(vieja)
    for p in ob.data.polygons:
        p.use_smooth = True


def copia(ob, col, loc, rz=0.0, escala=1.0, nombre=None):
    """Copia ligada (comparte la malla: Cycles la trata como instancia)."""
    c = bpy.data.objects.new(nombre or ob.name, ob.data)
    c.location = loc
    c.rotation_euler = (0, 0, rz)
    c.scale = (escala,) * 3
    col.objects.link(c)
    return c


def copia_grupo(obs, col, loc, rz=0.0, escala=1.0):
    """Copia ligada de un grupo de objetos que comparten origen local (0,0,0)."""
    m = Matrix.Translation(loc) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Diagonal((escala, escala, escala, 1))
    res = []
    for ob in obs:
        c = bpy.data.objects.new(ob.name, ob.data)
        c.matrix_world = m @ ob.matrix_world
        col.objects.link(c)
        res.append(c)
    return res


def siembra(nombre, modelos, pos, giro, escala, col, col_modelos):
    """Instancia masiva: una cara por planta (giro y tamaño por cara) y el modelo como hijo.
    modelos: lista de objetos; se reparten por índice. pos (N,3), giro (N,), escala (N,)."""
    n = len(pos)
    if n == 0:
        return []
    idx = np.arange(n) % len(modelos)
    padres = []
    for k, modelo in enumerate(modelos):
        sel = idx == k
        p, g, s = pos[sel], giro[sel], escala[sel]
        m = len(p)
        if m == 0:
            continue
        # Cuadro unitario (lado 1 → escala 1) girado en Z; la instancia hereda giro y tamaño de la cara
        base = np.array([[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]])
        c, sn = np.cos(g)[:, None], np.sin(g)[:, None]
        bx = (base[None, :, 0] * c - base[None, :, 1] * sn) * s[:, None]
        by = (base[None, :, 0] * sn + base[None, :, 1] * c) * s[:, None]
        co = np.zeros((m, 4, 3), dtype=np.float32)
        co[:, :, 0] = p[:, None, 0] + bx
        co[:, :, 1] = p[:, None, 1] + by
        co[:, :, 2] = p[:, None, 2]
        caras = np.arange(m * 4, dtype=np.int32).reshape(m, 4)
        me = malla_np(f"{nombre}_{k}", co.reshape(-1, 3), caras4=caras, suave=False)
        padre = objeto(f"{nombre}_{k}", me, col)
        padre.instance_type = 'FACES'
        padre.use_instance_faces_scale = True
        padre.instance_faces_scale = 1.0
        padre.show_instancer_for_render = False
        padre.show_instancer_for_viewport = False
        hijo = bpy.data.objects.new(f"{nombre}_{k}_m", modelo.data)
        col_modelos.objects.link(hijo)
        hijo.parent = padre
        padres.append(padre)
    return padres
