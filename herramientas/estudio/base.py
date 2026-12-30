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
        self._fija = self.bm.faces.layers.int.new("orientada")   # 1 = cara con orientación de autor (no recalcular)
        self._uvf = self.bm.faces.layers.int.new("uvfija")       # 1 = cara con UV propias 0..1 (cuadros, pantallas, tapetes)
        self._pond = self.bm.faces.layers.int.new("pondera")     # 1 = normales ponderadas por área (bloque, mullido): cara plana, canto que atrapa la luz
        self._uv = self.bm.loops.layers.uv.new("UVMap")
        self._anclas = []          # (tipo, vértice de posición, vértice de frente, datos): viajan con los grupos

    def _anota(self, verts):
        for g in self._grupos:
            g.extend(verts)
        return verts

    def _mi(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def caja(self, x0, x1, y0, y1, z0, z1, mat, rz=0.0, rx=0.0, ry=0.0, pivote=None, sin="", suave=False):
        """Caja entre dos esquinas. Giros (radianes) alrededor de `pivote` (por omisión, su centro).
        `sin`: caras que NO se hacen porque nadie las ve — letras x X y Y z Z (minúscula = lado menor)."""
        mi = self._mi(mat)
        x0, x1 = min(x0, x1), max(x0, x1)
        y0, y1 = min(y0, y1), max(y0, y1)
        z0, z1 = min(z0, z1), max(z0, z1)
        cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
        if sin:
            giro = None
            if rz or rx or ry:
                p = Vector(pivote if pivote else (cx, cy, cz))
                giro = Matrix.Translation(p) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Translation(-p)
            v = [self.bm.verts.new((x, y, z)) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]   # índice = x + 2y + 4z
            for letra, idx in (("x", (0, 4, 6, 2)), ("X", (1, 3, 7, 5)), ("y", (0, 1, 5, 4)), ("Y", (2, 6, 7, 3)), ("z", (0, 2, 3, 1)), ("Z", (4, 5, 7, 6))):
                if letra not in sin:
                    f = self.bm.faces.new([v[i] for i in idx])
                    f.material_index = mi
                    f.smooth = suave
                    f[self._fija] = 1
            if giro is not None:
                bmesh.ops.transform(self.bm, matrix=giro, verts=v)
            return self._anota(v)
        m = Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1))
        if rz or rx or ry:
            p = Vector(pivote if pivote else (cx, cy, cz))
            giro = Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rx, 4, 'X')
            m = Matrix.Translation(p) @ giro @ Matrix.Translation(-p) @ m
        r = bmesh.ops.create_cube(self.bm, size=1.0, matrix=m)
        for f in {f for v in r["verts"] for f in v.link_faces}:
            f.material_index = mi
            f.smooth = suave
        return self._anota(r["verts"])

    def transforma(self, verts, m):
        bmesh.ops.transform(self.bm, matrix=m, verts=verts)

    def _caras(self, co, caras, mat, giro=None):
        """Cose caras con normales ponderadas (para bloque y mullido). `giro` = (rx, ry, rz, pivote)."""
        mi = self._mi(mat)
        vs = [self.bm.verts.new(tuple(p)) for p in co]
        for c in caras:
            f = self.bm.faces.new([vs[i] for i in c])
            f.material_index = mi
            f.smooth = True
            f[self._fija] = 1
            f[self._pond] = 1
        if giro is not None and any(giro[:3]):
            rx, ry, rz, piv = giro
            p = Vector(piv)
            bmesh.ops.transform(self.bm, verts=vs, matrix=Matrix.Translation(p) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Translation(-p))
        return self._anota(vs)

    def bloque(self, x0, x1, y0, y1, z0, z1, mat, r=0.012, rz=0.0, rx=0.0, ry=0.0, pivote=None, sin=""):
        """Caja con los cantos matados a `r` (44 triángulos; 30 sin fondo): la hermana cara de `caja`, para cubiertas,
        colchones, cabeceras y todo lo que se ve de cerca. `sin` = caras que no se hacen, como en `caja`: el canto de
        una cara omitida llega derecho (el mueble queda pegado al muro o al piso)."""
        lo, hi = [min(x0, x1), min(y0, y1), min(z0, z1)], [max(x0, x1), max(y0, y1), max(z0, z1)]
        r = min(r, 0.49 * min(h - l for l, h in zip(lo, hi)))
        fuera = {(e, s) for e, par in enumerate(("xX", "yY", "zZ")) for s, letra in zip((-1, 1), par) if letra in sin}
        co, ind, caras = [], {}, []

        def pt(e, s):                                  # punto de la esquina `s` que toca la cara del eje `e`
            if (e, s) not in ind:
                p = []
                for b in range(3):
                    borde = hi[b] if s[b] > 0 else lo[b]
                    p.append(borde if b == e or (b, s[b]) in fuera else borde - s[b] * r)
                ind[(e, s)] = len(co)
                co.append(p)
            return ind[(e, s)]

        cen = [(a + b) / 2 for a, b in zip(lo, hi)]

        def cara(ids):
            a, b, c = (np.array(co[i]) for i in ids[:3])
            n = np.cross(b - a, c - a)
            m = np.mean([co[i] for i in ids], axis=0) - cen
            caras.append(ids if n @ m > 0 else ids[::-1])

        sg = (-1, 1)
        for e in range(3):
            o1, o2 = [b for b in range(3) if b != e]
            for s0 in sg:
                if (e, s0) not in fuera:
                    ids = []
                    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                        s = [0, 0, 0]; s[e], s[o1], s[o2] = s0, a, b
                        ids.append(pt(e, tuple(s)))
                    cara(ids)
            for a in sg:
                for b in sg:
                    if (o1, a) in fuera or (o2, b) in fuera:
                        continue
                    ids = []
                    for c, se in ((o1, -1), (o1, 1), (o2, 1), (o2, -1)):
                        s = [0, 0, 0]; s[o1], s[o2], s[e] = a, b, se
                        ids.append(pt(c, tuple(s)))
                    cara(ids)
        for sx in sg:
            for sy in sg:
                for sz in sg:
                    if not {(0, sx), (1, sy), (2, sz)} & fuera:
                        cara([pt(e, (sx, sy, sz)) for e in range(3)])
        return self._caras(co, caras, mat, (rx, ry, rz, pivote or cen))

    def mullido(self, x0, x1, y0, y1, z0, z1, mat, r=0.05, infla=0.02, n=(3, 3, 1), rz=0.0, rx=0.0, ry=0.0, pivote=None, sin=""):
        """Caja de relleno (cojines, colchones, almohadones): cantos muy redondos y caras que se abomban `infla` metros.
        `n` = divisiones por eje. Con (3, 3, 1) y sin fondo cuesta unos 60 triángulos."""
        lo, hi = np.array([min(x0, x1), min(y0, y1), min(z0, z1)]), np.array([max(x0, x1), max(y0, y1), max(z0, z1)])
        cen, med = (lo + hi) / 2, (hi - lo) / 2
        r = min(r, 0.98 * med.min())
        fuera = {(e, s) for e, par in enumerate(("xX", "yY", "zZ")) for s, letra in zip((-1, 1), par) if letra in sin}
        co, ind, caras = [], {}, []
        tik = [np.concatenate([[-1.0], np.linspace(-1 + r / m, 1 - r / m, k + 1), [1.0]]) for m, k in zip(med, n)]

        def pt(t):
            q = tuple(np.round(t, 5))
            if q not in ind:
                p = np.array(t) * med
                dentro = np.clip(p, -(med - r), med - r)
                d = p - dentro
                L = np.linalg.norm(d)
                p = dentro + d / L * r if L > 1e-9 else p
                a = [1 - min(1.0, abs(v)) ** 2.2 for v in t]
                for e in range(3):                      # panza: máxima al centro de cada cara, nula en los cantos
                    if abs(t[e]) > 0.999:
                        o = [b for b in range(3) if b != e]
                        p[e] += math.copysign(infla * (a[o[0]] * a[o[1]]) ** 0.6, t[e])
                ind[q] = len(co)
                co.append(p + cen)
            return ind[q]

        for e in range(3):
            o1, o2 = [b for b in range(3) if b != e]
            for s0 in (-1, 1):
                if (e, s0) in fuera:
                    continue
                for i in range(len(tik[o1]) - 1):
                    for j in range(len(tik[o2]) - 1):
                        ids = []
                        for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                            t = [0, 0, 0]; t[e], t[o1], t[o2] = s0, tik[o1][a], tik[o2][b]
                            ids.append(pt(t))
                        ids = list(dict.fromkeys(ids))
                        if len(ids) < 3:
                            continue
                        a, b, c = (co[k] for k in ids[:3])
                        nn = np.cross(b - a, c - a)
                        caras.append(ids if nn @ (np.mean([co[k] for k in ids], axis=0) - cen) > 0 else ids[::-1])
        return self._caras(co, caras, mat, (rx, ry, rz, pivote or tuple(cen)))

    def copia_anclas(self, otra):
        """Trae las anclas de otra pieza (y sólo ellas): para muebles que se dibujan aparte pero se declaran aquí."""
        for clase, a, b, datos in otra._anclas:
            va, vb = self.bm.verts.new(a.co), self.bm.verts.new(b.co)
            self._anota([va, vb])
            self._anclas.append((clase, va, vb, datos))

    def espejo_x(self, grupo=None):
        """Refleja en X toda la pieza (o sólo un grupo). Las anclas se reflejan con ella."""
        vs = list(self.bm.verts) if grupo is None else self.cierra(grupo)
        bmesh.ops.scale(self.bm, vec=(-1, 1, 1), verts=vs)
        mios = set(vs)
        self._anclas = [(c, p, q, {**d, "lado": -d["lado"]} if "lado" in d and p in mios else d) for c, p, q, d in self._anclas]      # el motor de una cortina cambia de punta
        bmesh.ops.reverse_faces(self.bm, faces=list({f for v in vs for f in v.link_faces}))
        dentro = None if grupo is None else set(vs)
        for _, a, _, datos in self._anclas:                      # lo que tiene mano derecha e izquierda cambia de lado
            if "lado" in datos and (dentro is None or a in dentro):
                datos["lado"] = -datos["lado"]

    def quad(self, p0, p1, p2, p3, mat, uv=False, suave=False):
        """Cara suelta de 4 puntos, antihoraria vista desde su frente (2 triángulos: cuadros, espejos, tapetes).
        uv=True le da UV propias 0..1 (p0 = abajo-izquierda, p1 = abajo-derecha) en vez de la proyección en metros."""
        mi = self._mi(mat)
        f = self.bm.faces.new(self._anota([self.bm.verts.new(p) for p in (p0, p1, p2, p3)]))
        f.material_index = mi
        f.smooth = suave
        f[self._fija] = 1
        if uv:
            f[self._uvf] = 1
            for lazo, c in zip(f.loops, uv if isinstance(uv, (list, tuple)) else ((0, 0), (1, 0), (1, 1), (0, 1))):
                lazo[self._uv].uv = c
        return f

    def panel(self, x, y, z0, z1, ancho, mat, rz=0.0, uv=False, sep=0.0):
        """Rectángulo vertical colgado en un muro: centro (x, y), de z0 a z1; rz = hacia dónde ve (0 = +Y)."""
        dx, dy = math.cos(rz) * ancho / 2, math.sin(rz) * ancho / 2
        nx, ny = -math.sin(rz) * sep, math.cos(rz) * sep
        a, b = (x - dx + nx, y - dy + ny), (x + dx + nx, y + dy + ny)
        return self.quad((b[0], b[1], z0), (a[0], a[1], z0), (a[0], a[1], z1), (b[0], b[1], z1), mat, uv=uv)

    def piso(self, x0, x1, y0, y1, z, mat, uv=False, abajo=False):
        """Rectángulo horizontal (viendo hacia arriba, o hacia abajo con abajo=True): tapetes, plafones, espejos de agua."""
        if abajo:
            return self.quad((x0, y1, z), (x1, y1, z), (x1, y0, z), (x0, y0, z), mat, uv=uv)
        return self.quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), mat, uv=uv)

    def disco(self, x, y, z, r, mat, seg=10, sy=1.0):
        """Disco horizontal viendo hacia arriba (platos, espejos de agua redondos)."""
        mi = self._mi(mat)
        f = self.bm.faces.new(self._anota([self.bm.verts.new((x + r * math.cos(2 * math.pi * i / seg), y + sy * r * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)]))
        f.material_index = mi
        f[self._fija] = 1
        return f

    def ancla(self, clase, x, y, z, rz=0.0, **datos):
        """Declara un punto útil para otras capas (espejo, apagador, asiento, luz…). rz en radianes: hacia dónde ve
        (0 = +Y local). Viaja con los grupos y los espejos porque se guarda como dos vértices sueltos."""
        a = self.bm.verts.new((x, y, z))
        b = self.bm.verts.new((x - math.sin(rz), y + math.cos(rz), z))
        self._anota([a, b])
        self._anclas.append((clase, a, b, datos))

    def _saca_anclas(self):
        res = {}
        for clase, a, b, datos in self._anclas:
            d = b.co - a.co
            fino = 4 if clase in ("regadera", "lavabo", "tarja", "tina", "ventilador", "vano", "mando") or str(datos.get("id", "")).startswith("puerta_") else 2      # el agua se posa sobre el azulejo y la bisagra en su canto: al décimo de milímetro
            r = dict(x=round(a.co.x, fino), y=round(a.co.y, fino), z=round(a.co.z, fino))
            if clase != "luz":
                r["rz"] = round(math.degrees(math.atan2(-d.x, d.y)), 1)
            r.update({k: v for k, v in datos.items() if v is not None})
            res.setdefault(clase, []).append(r)
        bmesh.ops.delete(self.bm, geom=[v for _, a, b, _ in self._anclas for v in (a, b)], context='VERTS')
        self._anclas = []
        return res

    def inicio(self):
        """Abre un grupo: los vértices creados después se pueden mover juntos con `mueve_desde(grupo, …)`.
        (Se anotan uno por uno: el orden interno de los vértices de Blender no es de fiar.)"""
        g = []
        self._grupos.append(g)
        return g

    def cierra(self, grupo):
        """Cierra un grupo sin moverlo."""
        self._grupos = [g for g in self._grupos if g is not grupo]
        return grupo

    def mueve_desde(self, grupo, loc=(0, 0, 0), rz=0.0, escala=1.0, rx=0.0):
        self._grupos = [g for g in self._grupos if g is not grupo]
        m = Matrix.Translation(loc) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Diagonal((escala, escala, escala, 1))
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
        self.anclas = self._saca_anclas()
        if self.recalcula:
            bmesh.ops.recalc_face_normals(self.bm, faces=[f for f in self.bm.faces if not f[self._fija]])
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(mat(m))
        ob = bpy.data.objects.new(self.nombre, me)
        (col or bpy.context.scene.collection).objects.link(ob)
        if bisel > 0:
            aplica_bisel(ob, bisel, seg)
        else:
            pondera_normales(ob.data)
        uv_caja(ob.data)
        for n in ("orientada", "uvfija", "pondera"):
            a = ob.data.attributes.get(n)
            if a is not None:
                ob.data.attributes.remove(a)
        return ob


def pondera_normales(me):
    """Normales ponderadas por área en las caras marcadas con «pondera» (bloque, mullido): las caras grandes quedan
    planas y los cantos chicos hacen el brillo, sin gastar segmentos. Las demás caras conservan las suyas."""
    capa = me.attributes.get("pondera")
    if capa is None or not len(me.polygons):
        return
    np_ = len(me.polygons)
    marca = np.empty(np_, dtype=np.int32); capa.data.foreach_get("value", marca)
    if not marca.any():
        return
    nor = np.empty(np_ * 3, dtype=np.float32); me.polygons.foreach_get("normal", nor); nor = nor.reshape(-1, 3)
    area = np.empty(np_, dtype=np.float32); me.polygons.foreach_get("area", area)
    tot = np.empty(np_, dtype=np.int32); me.polygons.foreach_get("loop_total", tot)
    li = np.empty(len(me.loops), dtype=np.int32); me.loops.foreach_get("vertex_index", li)
    m = np.repeat(marca.astype(bool), tot)
    acc = np.zeros((len(me.vertices), 3), dtype=np.float64)
    np.add.at(acc, li[m], np.repeat(nor * (area[:, None] ** 1.5), tot, axis=0)[m])
    acc /= np.maximum(np.linalg.norm(acc, axis=1, keepdims=True), 1e-20)
    sal = np.zeros((len(me.loops), 3))                      # vector cero = normal de siempre
    sal[m] = acc[li[m]]
    me.normals_split_custom_set(sal.tolist())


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
    fija = me.attributes.get("uvfija")
    if fija is not None and fija.domain == 'FACE':              # caras con UV propias (cuadros, pantallas): se respetan
        f = np.empty(len(me.polygons), dtype=np.int32)
        fija.data.foreach_get("value", f)
        if f.any():
            previa = np.empty(n * 2, dtype=np.float32)
            capa.data.foreach_get("uv", previa)
            m = np.repeat(f.astype(bool), tot)
            uv[m] = previa.reshape(-1, 2)[m]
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
