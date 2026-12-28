# RLR · Isla La Encantada — Ricardo López Reyero
"""Fábrica de avatares base (paso 1): construye UN avatar a partir de una receta y lo exporta a GLB.

Base humana: malla hm08 de MakeHuman + MPFB 2 (targets, esqueleto «game_engine», ajuste de prendas).
Se ejecuta con Blender como módulo de Python (sin interfaz):

  BLENDER_USER_RESOURCES=<carpeta con extensions/user_default/mpfb> \
  AVATARES_MHDATA=<assets preparados> \
  python -I construye.py <hombre|mujer> <carpeta_trabajo> [--glb <salida.glb>] [--clips <p01.glb>]

Deja en la carpeta de trabajo: `<nombre>.blend`, las texturas generadas y `<nombre>_medidas.json`.
"""
import json
import math
import os
import sys
import time

import bpy
import bmesh            # (después de bpy: en Blender-como-módulo lo registra bpy)
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mpfb_entorno as E      # noqa: E402
import recetas as R           # noqa: E402
import texturas as T          # noqa: E402

_RLR = "Ricardo López Reyero"
S = E.arranca()
HS, TS = S.HumanService, S.TargetService
Mhclo = __import__(E.MODULO + ".entities.clothes.mhclo", fromlist=["Mhclo"]).Mhclo

TAM_PIEL = 2048
T0 = time.time()


def dice(*a):
    print("[avatar %6.1fs]" % (time.time() - T0), *a, flush=True)


# ─────────────────────────────── utilidades de malla ───────────────────────────────

def coords(obj, clave=None):
    m = obj.data
    a = np.empty(len(m.vertices) * 3, np.float32)
    (clave.data if clave else m.vertices).foreach_get("co", a)
    return a.reshape(-1, 3)


def mezcla_actual(obj):
    """Coordenadas del cuerpo con la mezcla actual de shape keys."""
    k = obj.shape_key_add(name="__tmp", from_mix=True)
    c = coords(obj, k)
    obj.shape_key_remove(k)
    return c


def grupo(obj, nombre):
    """Índices de vértices de un grupo."""
    if nombre not in obj.vertex_groups:
        return np.zeros(0, int)
    gi = obj.vertex_groups[nombre].index
    return np.array([v.index for v in obj.data.vertices if any(g.group == gi and g.weight > 0.3 for g in v.groups)], int)


def componentes(obj):
    """Partes sueltas de una malla (lista de arrays de índices de vértice)."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.verts.ensure_lookup_table()
    visto = np.zeros(len(bm.verts), bool)
    partes = []
    for v in bm.verts:
        if visto[v.index]:
            continue
        pila, comp = [v], []
        visto[v.index] = True
        while pila:
            x = pila.pop()
            comp.append(x.index)
            for e in x.link_edges:
                o = e.other_vert(x)
                if not visto[o.index]:
                    visto[o.index] = True
                    pila.append(o)
        partes.append(np.array(comp, int))
    bm.free()
    return partes


def tri_uv(obj):
    """Triángulos de la malla en UV: (uvs (n,3,2), índices de vértice (n,3))."""
    m = obj.data
    m.calc_loop_triangles()
    uv = np.empty(len(m.loops) * 2, np.float32)
    m.uv_layers[0].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    lt = np.empty(len(m.loop_triangles) * 3, np.int32)
    m.loop_triangles.foreach_get("loops", lt)
    lv = np.empty(len(m.loops), np.int32)
    m.loops.foreach_get("vertex_index", lv)
    lt = lt.reshape(-1, 3)
    return uv[lt], lv[lt]


def mascara_uv(obj, peso, tam, desenfoque=0.0):
    uvs, vi = tri_uv(obj)
    m = T.raster_uv(tam, uvs, peso[vi])
    return T.desenfoca(m, desenfoque) if desenfoque else m


class Ajuste:
    """Ajuste MHCLO (prenda ↔ cuerpo) vectorizado: recalcula la prenda para cualquier forma del cuerpo."""

    def __init__(self, ruta, obj, escala):
        mh = Mhclo()
        mh.load(ruta)
        n = len(obj.data.vertices)
        self.obj, self.escala = obj, escala
        self.v = np.array([mh.verts[i]["verts"] for i in range(n)], int)
        self.w = np.array([mh.verts[i]["weights"] for i in range(n)], np.float32)
        self.o = np.array([mh.verts[i]["offsets"] for i in range(n)], np.float32)
        self.sx, self.sy, self.sz = mh.x_scale, mh.y_scale, mh.z_scale

    def calcula(self, c):
        ex = ey = ez = self.escala
        if self.sx:
            ex = abs(c[self.sx[0], 0] - c[self.sx[1], 0]) / self.sx[2]
            ey = abs(c[self.sy[0], 2] - c[self.sy[1], 2]) / self.sy[2]
            ez = abs(c[self.sz[0], 1] - c[self.sz[1], 1]) / self.sz[2]
        p = (c[self.v[:, 0]] * self.w[:, 0:1] + c[self.v[:, 1]] * self.w[:, 1:2] + c[self.v[:, 2]] * self.w[:, 2:3])
        return p + self.o[:, [0, 1, 2]] * np.array([ex, ez, ey], np.float32)


# ─────────────────────────────── 1. cuerpo y accesorios ───────────────────────────────

def crea_humano(rec):
    macro = TS.get_default_macro_info_dict()
    macro.update({k: v for k, v in rec["macro"].items() if k != "race"})
    macro["race"] = dict(rec["macro"]["race"])
    cuerpo = HS.create_human(mask_helpers=True, detailed_helpers=True, extra_vertex_groups=True, feet_on_ground=True,
                             scale=0.1, macro_detail_dict=macro)
    for nombre, peso in rec["detalles"]:
        ruta = TS.target_full_path(nombre)
        if not ruta or not os.path.basename(ruta).startswith(nombre + ".target"):
            raise ValueError("target desconocido: " + nombre)
        k = TS.load_target(cuerpo, ruta, weight=0.0, name=nombre)
        k.slider_max = 2.0                      # algunos rasgos piden pasar del tope del deslizador
        k.value = peso
    return cuerpo


def carga_unidades(cuerpo):
    """Carga (con peso 0) los targets que usan las expresiones y devuelve {nombre: shape key}."""
    base = os.path.dirname(TS.target_full_path("head-oval"))
    raiz = os.path.dirname(base)
    claves = {}
    for expr in R.EXPRESIONES.values():
        for u in expr:
            if u in claves:
                continue
            if u.startswith("d:"):
                ruta = TS.target_full_path(u[2:])
            else:
                ruta = os.path.join(raiz, "expression", "units", "caucasian", u + ".target.gz")
            if not ruta or not os.path.exists(ruta):
                raise ValueError("unidad de expresión desconocida: " + u)
            claves[u] = TS.load_target(cuerpo, ruta, weight=0.0, name="expr:" + u)
    return claves


def captura_expresiones(cuerpo, claves):
    """Devuelve {expresión: desplazamiento por vértice del cuerpo completo}."""
    base = mezcla_actual(cuerpo)
    out = {}
    for nombre, expr in R.EXPRESIONES.items():
        for u, w in expr.items():
            claves[u].value = w
        out[nombre] = mezcla_actual(cuerpo) - base
        for u in expr:
            claves[u].value = 0.0
    for k in list(claves.values()):
        cuerpo.shape_key_remove(k)
    return base, out


def agrega(cuerpo, tipo, *ruta, **kw):
    p = E.asset(*ruta)
    o = HS.add_mhclo_asset(p, cuerpo, asset_type=tipo, subdiv_levels=0, material_type="MAKESKIN", **kw)
    return o, Ajuste(p, o, 0.1)


# ─────────────────────────────── 2. hitos y medidas ───────────────────────────────

def hitos_cara(cuerpo, c, ojos_c, ojos_poligonos):
    """Puntos de referencia del rostro sacados de la propia malla (sin índices fijos)."""
    vis = grupo(cuerpo, "body")
    cab = np.intersect1d(grupo(cuerpo, "head"), vis)
    P = c[cab]
    ojo_i = ojos_c[ojos_c[:, 0] > 0].mean(0)
    ojo_d = ojos_c[ojos_c[:, 0] < 0].mean(0)
    z_ojo = (ojo_i[2] + ojo_d[2]) / 2
    medio = np.abs(P[:, 0]) < 0.004
    frente = medio & (P[:, 1] < ojo_i[1] + 0.03)
    M = P[frente]
    lab = c[np.intersect1d(grupo(cuerpo, "lips"), vis)]
    z_boca = float(lab[:, 2].mean())
    # punta de la nariz: lo más adelantado de la línea media entre boca y ojos
    zona = M[(M[:, 2] > z_boca) & (M[:, 2] < z_ojo)]
    pronasal = zona[np.argmin(zona[:, 1])]
    # subnasal: «rodilla» del perfil entre la punta de la nariz y el borde del labio superior (donde la columela
    # se une al labio). El perfil se saca con rayos frontales sobre la línea media.
    from mathutils.bvhtree import BVHTree
    visset = np.zeros(len(c), bool)
    visset[vis] = True
    caras = [p.vertices[:] for p in cuerpo.data.polygons if all(visset[v] for v in p.vertices)]
    arbol_piel = BVHTree.FromPolygons([Vector(v.tolist()) for v in c], caras)
    z_lab_sup = float(lab[:, 2].max())
    perfil = []
    for z in np.arange(pronasal[2], z_lab_sup, -0.0004):
        hp = arbol_piel.ray_cast(Vector((0.0, float(pronasal[1] - 0.10), float(z))), Vector((0, 1, 0)))
        if hp[0] is not None:
            perfil.append((hp[0].y, hp[0].z))
    perfil = np.array(perfil)
    p0, p1 = perfil[0], perfil[-1]
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    dist = (perfil[:, 0] - p0[0]) * d[1] - (perfil[:, 1] - p0[1]) * d[0]
    k = int(np.argmax(np.abs(dist)))
    subnasal = np.array([0.0, perfil[k, 0], perfil[k, 1]])
    # mentón: se baja por el perfil desde el labio; pogonion = lo más adelantado de la barbilla;
    # mentón = lo más bajo de la línea media que no queda más de 18 mm por detrás del pogonion
    z_lab_inf = float(lab[:, 2].min())
    zona = M[(M[:, 2] < z_lab_inf - 0.004) & (M[:, 2] > z_lab_inf - 0.05)]
    pogonion = zona[np.argmin(zona[:, 1])]
    zona = M[(M[:, 2] < pogonion[2] + 0.002) & (M[:, 2] > pogonion[2] - 0.04) & (M[:, 1] < pogonion[1] + 0.018)]
    menton = zona[np.argmin(zona[:, 2])]
    # glabela (entre las cejas) y nasion
    zona = M[(M[:, 2] > z_ojo - 0.004) & (M[:, 2] < z_ojo + 0.016)]
    nasion = zona[np.argmax(zona[:, 1])]
    zona = M[(M[:, 2] > nasion[2] + 0.002) & (M[:, 2] < z_ojo + 0.034)]
    glabela = zona[np.argmin(zona[:, 1])]
    # línea del cabello: borde inferior del cuero cabelludo en la línea media, por delante
    esc = c[np.intersect1d(grupo(cuerpo, "scalp"), vis)]
    e = esc[(np.abs(esc[:, 0]) < 0.012) & (esc[:, 1] < ojo_i[1] + 0.06)]
    triquion = e[np.argmin(e[:, 2])] if len(e) else glabela + np.array([0, 0, 0.06])
    # comisuras del ojo: se «fotografía» de frente con rayos; donde el rayo toca el globo antes que la piel
    # hay abertura palpebral. Sus extremos son las comisuras interna y externa.
    arbol_ojo = BVHTree.FromPolygons([Vector(v.tolist()) for v in ojos_c], [p.vertices[:] for p in ojos_poligonos])
    comis = {}
    paso = 0.00025
    for lado, oc, s in (("i", ojo_i, 1), ("d", ojo_d, -1)):
        abiertos = []
        for dz in np.arange(-0.012, 0.012, paso):
            for dx in np.arange(-0.024, 0.024, paso):
                o = Vector((float(oc[0] + dx), float(oc[1] - 0.10), float(oc[2] + dz)))
                ho = arbol_ojo.ray_cast(o, Vector((0, 1, 0)))
                if ho[0] is None:
                    continue
                hp = arbol_piel.ray_cast(o, Vector((0, 1, 0)))
                if hp[0] is None or ho[3] < hp[3]:
                    abiertos.append((ho[0].x, ho[0].y, ho[0].z))
        A = np.array(abiertos, np.float32)
        comis[lado] = (A[np.argmin(A[:, 0] * s)], A[np.argmax(A[:, 0] * s)])            # (interna, externa)
        comis["alto_" + lado] = float(np.ptp(A[:, 2]))
    orejas = c[np.intersect1d(grupo(cuerpo, "ears"), vis)]
    return dict(ojo_i=ojo_i, ojo_d=ojo_d, pronasal=pronasal, subnasal=subnasal, menton=menton, nasion=nasion,
                glabela=glabela, triquion=triquion, comis=comis, z_boca=z_boca, boca=lab.mean(0),
                boca_ancho=float(lab[:, 0].max() - lab[:, 0].min()), z_lab_sup=z_lab_sup, z_lab_inf=float(lab[:, 2].min()),
                oreja_y=float(orejas[:, 1].min()), oreja_z=(float(orejas[:, 2].min()), float(orejas[:, 2].max())),
                coronilla=float(P[:, 2].max()))


def _perimetro(pts):
    """Perímetro de la envolvente convexa de puntos 2D (cinta métrica alrededor de un corte)."""
    pts = sorted(map(tuple, np.round(pts, 5)))
    if len(pts) < 3:
        return 0.0

    def medio(ps):
        h = []
        for p in ps:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p)
        return h
    env = medio(pts)[:-1] + medio(pts[::-1])[:-1]
    return float(sum(math.dist(env[i], env[(i + 1) % len(env)]) for i in range(len(env))))


def corte(c, aristas, z, filtro=None):
    """Puntos donde las aristas de la malla cruzan el plano horizontal z."""
    a, b = c[aristas[:, 0]], c[aristas[:, 1]]
    cruza = (a[:, 2] - z) * (b[:, 2] - z) < 0
    a, b = a[cruza], b[cruza]
    t = (z - a[:, 2]) / (b[:, 2] - a[:, 2])
    p = a + (b - a) * t[:, None]
    if filtro is not None:
        p = p[filtro(p)]
    return p[:, :2]


def medidas_cuerpo(cuerpo, c, rig, sexo):
    """Estatura y contornos (en la pose de reposo en A, con cinta = envolvente convexa del corte)."""
    vis = set(grupo(cuerpo, "body").tolist())
    ar = np.array([e.vertices[:] for e in cuerpo.data.edges if e.vertices[0] in vis and e.vertices[1] in vis], int)
    B = {b.name: np.array((rig.matrix_world @ b.head_local)[:]) for b in rig.data.bones}
    alto = float(max(c[i, 2] for i in vis) - min(c[i, 2] for i in vis))
    hx = abs(B["upperarm_l"][0])
    torso = lambda p: np.abs(p[:, 0]) < hx * 0.93                       # sin brazos  # noqa: E731
    z_pelvis, z_pecho = B["thigh_l"][2], B["spine_03"][2]
    zs = np.linspace(B["spine_01"][2] - 0.02, z_pecho + 0.02, 40)
    cint = [(_perimetro(corte(c, ar, z, torso)), z) for z in zs]
    cintura, z_cint = min(cint)
    zs = np.linspace(z_pelvis - 0.12, z_pelvis + 0.10, 40)
    cad = [(_perimetro(corte(c, ar, z, lambda p: np.abs(p[:, 0]) < hx * 1.25)), z) for z in zs]
    cadera, z_cad = max(cad)
    # el contorno de hombros se mide aparte, con los brazos caídos: ver `medidas_en_pose`
    ancho_h = float(2 * abs(B["upperarm_l"][0]))
    return dict(estatura_m=round(alto, 3), cintura_m=round(cintura, 3), cadera_m=round(cadera, 3),
                cintura_cadera=round(cintura / cadera, 3), ancho_biacromial_m=round(ancho_h, 3),
                z_cintura=round(float(z_cint), 3), z_cadera=round(float(z_cad), 3),
                entrepierna_m=round(float(z_pelvis - min(c[i, 2] for i in vis)), 3))


def medidas_cara(h):
    t1 = h["triquion"][2] - h["glabela"][2]
    t2 = h["glabela"][2] - h["subnasal"][2]
    t3 = h["subnasal"][2] - h["menton"][2]
    med = (t1 + t2 + t3) / 3
    oi_in, oi_ex = h["comis"]["i"]
    od_in, od_ex = h["comis"]["d"]
    ancho_i, ancho_d = abs(oi_ex[0] - oi_in[0]), abs(od_ex[0] - od_in[0])
    sep = abs(oi_in[0] - od_in[0])
    incl = [math.degrees(math.atan2(ex[2] - i[2], abs(ex[0] - i[0]))) for i, ex in ((oi_in, oi_ex), (od_in, od_ex))]
    return dict(tercios_mm=[round(float(x) * 1000, 1) for x in (t1, t2, t3)],
                tercios_desviacion_max_pct=round(float(max(abs(x - med) for x in (t1, t2, t3)) / med * 100), 1),
                ancho_ojo_mm=[round(float(ancho_i) * 1000, 1), round(float(ancho_d) * 1000, 1)],
                separacion_ojos_mm=round(float(sep) * 1000, 1),
                separacion_sobre_ancho_ojo=round(float(sep / ((ancho_i + ancho_d) / 2)), 3),
                inclinacion_comisura_externa_grados=[round(x, 1) for x in incl],
                asimetria_ancho_ojo_pct=round(float(abs(ancho_i - ancho_d) / ((ancho_i + ancho_d) / 2) * 100), 2),
                alto_abertura_ojo_mm=[round(h["comis"]["alto_i"] * 1000, 1), round(h["comis"]["alto_d"] * 1000, 1)])


# ─────────────────────────────── 3. texturas y materiales ───────────────────────────────

def textura_piel(rec, cuerpo, c, h, dirtex, pestanas_c):
    mh = E.asset(*rec["piel"]["mhmat"])
    dif = None
    for linea in open(mh, encoding="utf-8", errors="ignore"):
        if linea.startswith("diffuseTexture"):
            dif = os.path.normpath(os.path.join(os.path.dirname(mh), linea.split(None, 1)[1].strip()))
    a = np.asarray(Image.open(dif).convert("RGB").resize((TAM_PIEL, TAM_PIEL), Image.LANCZOS), np.float32) / 255.0
    p = rec["piel"]
    lum = a.mean(2, keepdims=True)
    a = np.clip(lum + (a - lum) * p["saturacion"], 0, 1) ** p["gamma"]
    ref = np.median(a.reshape(-1, 3), 0)
    obj = np.array(p["tono"], np.float32)
    a = np.clip(a * (obj / np.maximum(ref, 1e-3)) ** 0.9, 0, 1)
    n = len(cuerpo.data.vertices)
    cab = np.zeros(n, bool)
    cab[grupo(cuerpo, "head")] = True
    x, y, z = c[:, 0], c[:, 1], c[:, 2]
    cx = (h["ojo_i"] + h["ojo_d"]) / 2
    labios = np.zeros(n, np.float32)
    labios[grupo(cuerpo, "lips")] = 1.0
    rng = np.random.default_rng(rec["ojos"]["semilla"])
    # variación de tono de baja frecuencia (la piel real no es uniforme)
    var = T.desenfoca(rng.random((TAM_PIEL // 16, TAM_PIEL // 16)).astype(np.float32), 2)
    var = np.asarray(Image.fromarray((var * 255).astype(np.uint8)).resize((TAM_PIEL, TAM_PIEL), Image.BICUBIC), np.float32) / 255
    a *= (1 + (var[..., None] - 0.5) * np.array((0.05, 0.08, 0.09), np.float32))

    def aplica(mask, color, fuerza):
        nonlocal a
        m = (mask * fuerza)[..., None]
        a = a * (1 - m) + np.array(color, np.float32) * m

    def multiplica(mask, color, fuerza):
        nonlocal a
        m = (mask * fuerza)[..., None]
        a = a * (1 - m + m * np.array(color, np.float32))

    # rubor natural en pómulos y punta de la nariz (ambos sexos, muy leve)
    pom = np.zeros(n, np.float32)
    for s in (1, -1):
        cen = np.array([s * (abs(h["ojo_i"][0]) + 0.022), cx[1] + 0.012, cx[2] - 0.040])
        pom = np.maximum(pom, np.exp(-(np.linalg.norm(c - cen, axis=1) / 0.024) ** 2))
    pom *= cab
    multiplica(mascara_uv(cuerpo, pom, TAM_PIEL, 6), (1.0, 0.80, 0.80), 0.45 if rec["sexo"] == "f" else 0.25)

    if rec.get("barba") == "tres_dias":
        ang = np.degrees(np.arctan2(np.abs(x), -(y - h["oreja_y"])))           # 0 = frente, 90 = lado
        z_sup = np.where(ang < 28, h["subnasal"][2] - 0.001,
                         np.interp(ang, [28, 45, 80], [h["z_boca"] + 0.012, h["z_boca"] + 0.020, h["oreja_z"][0] + 0.022]))
        w = T._suave(0.0, 0.012, z_sup - z) * T._suave(h["menton"][2] - 0.035, h["menton"][2] - 0.004, z)
        w *= cab * (1 - labios) * (y < h["oreja_y"] + 0.004)
        w *= 1 - 0.55 * np.exp(-((ang - 34) / 9.0) ** 2) * (z > h["z_boca"] - 0.01)   # hueco entre bigote y mejilla
        m = mascara_uv(cuerpo, w.astype(np.float32), TAM_PIEL, 5)
        pelos = np.clip(T.moteado(TAM_PIEL, 5, 0.30, 0.45) * 1.3, 0, 1)
        multiplica(m, (0.60, 0.58, 0.60), 0.50)                                 # sombra de la barba
        multiplica(m * pelos, (0.30, 0.24, 0.22), 0.55)                          # pelitos finos
    if rec.get("rasgo") == "pecas":
        w = np.exp(-((np.abs(x) - 0.030) / 0.034) ** 2) * np.exp(-((z - (cx[2] - 0.030)) / 0.020) ** 2)
        w = np.maximum(w, 0.8 * np.exp(-(x / 0.014) ** 2) * np.exp(-((z - (cx[2] - 0.022)) / 0.020) ** 2))
        w *= cab * (y < cx[1] + 0.035)
        m = mascara_uv(cuerpo, w.astype(np.float32), TAM_PIEL, 4)
        pec = T._suave(0.30, 0.62, T.moteado(TAM_PIEL, 17, 0.0050, 1.5)) * 0.9 + T._suave(0.3, 0.6, T.moteado(TAM_PIEL, 29, 0.012, 0.9)) * 0.5
        multiplica(m * np.clip(pec, 0, 1), (0.62, 0.40, 0.26), 0.85)
    if rec.get("maquillaje"):
        noche = rec["maquillaje"] == "noche"
        ml = mascara_uv(cuerpo, labios, TAM_PIEL, 1.5)
        aplica(ml, (0.60, 0.20, 0.20) if noche else (0.72, 0.38, 0.35), 0.62 if noche else 0.42)
        # delineado: piel pegada a la línea de pestañas; sombra suave en el párpado superior
        lin = np.zeros(n, np.float32)
        som = np.zeros(n, np.float32)
        idx = np.nonzero(cab & (np.abs(z - cx[2]) < 0.03) & (y < cx[1] + 0.02))[0]
        if len(pestanas_c):
            d = np.min(np.linalg.norm(c[idx, None, :] - pestanas_c[None, :, :], axis=2), axis=1)
            lin[idx] = np.exp(-(d / 0.0022) ** 2)
            arriba = c[idx, 2] > cx[2] + 0.001
            som[idx] = np.exp(-(d / 0.0055) ** 2) * arriba
        multiplica(mascara_uv(cuerpo, lin, TAM_PIEL, 1.0), (0.10, 0.07, 0.06), 0.80 if noche else 0.45)
        multiplica(mascara_uv(cuerpo, som, TAM_PIEL, 3), (0.50, 0.34, 0.28) if not noche else (0.25, 0.18, 0.2),
                   0.16 if not noche else 0.6)
    else:
        ml = mascara_uv(cuerpo, labios, TAM_PIEL, 1.5)
        aplica(ml, (0.60, 0.36, 0.32), 0.25)
    ruta = os.path.join(dirtex, rec["nombre"] + "_piel.png")
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(ruta)
    # rugosidad: labios y zona T más brillantes
    rug = np.full((TAM_PIEL // 2, TAM_PIEL // 2), 0.50, np.float32)
    ml2 = np.asarray(Image.fromarray((ml * 255).astype(np.uint8)).resize(rug.shape[::-1]), np.float32) / 255
    rug = rug * (1 - ml2) + (0.22 if rec["sexo"] == "f" else 0.34) * ml2
    zt = np.exp(-(x / 0.022) ** 2) * (z > h["subnasal"][2] - 0.004) * (z < h["triquion"][2]) * cab
    mt = mascara_uv(cuerpo, zt.astype(np.float32), TAM_PIEL // 2, 6)
    rug -= mt * 0.07
    ruta_r = os.path.join(dirtex, rec["nombre"] + "_piel_orm.png")
    orm = np.stack([np.ones_like(rug), np.clip(rug, 0.05, 1), np.zeros_like(rug)], -1)
    Image.fromarray((orm * 255).astype(np.uint8)).save(ruta_r)
    return ruta, ruta_r


def _img(ruta, color=True):
    im = bpy.data.images.load(ruta, check_existing=True)
    if not color:
        im.colorspace_settings.name = "Non-Color"
    return im


def material(nombre, base=None, color=(0.8, 0.8, 0.8), normal=None, orm=None, rugosidad=0.5, metal=0.0, alfa=False,
             sss=0.0, radio_sss=(1.0, 0.35, 0.18), escala_sss=0.006, brillo_tela=0.0, micro=None, micro_rep=36.0,
             micro_fuerza=0.35, transmision=0.0, ior=1.45, capa=0.0, doble=False, especular=0.5, fuerza_normal=1.0):
    """Material Principled sencillo (lo que el exportador de glTF entiende sin perder nada)."""
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rugosidad
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = especular
    b.inputs["IOR"].default_value = ior
    if base:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = _img(base)
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
        if alfa:
            nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    if orm:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = _img(orm, False)
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(t.outputs["Color"], sep.inputs[0])
        nt.links.new(sep.outputs[1], b.inputs["Roughness"])
    if normal or micro:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = _img(normal or micro, False)
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = micro_fuerza if micro and not normal else fuerza_normal
        if micro and not normal:
            uv = nt.nodes.new("ShaderNodeUVMap")
            mp = nt.nodes.new("ShaderNodeMapping")
            mp.inputs["Scale"].default_value = (micro_rep, micro_rep, 1)
            nt.links.new(uv.outputs["UV"], mp.inputs["Vector"])
            nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
        nt.links.new(t.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    if sss:
        b.subsurface_method = "RANDOM_WALK"
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = radio_sss
        b.inputs["Subsurface Scale"].default_value = escala_sss
    if brillo_tela:
        b.inputs["Sheen Weight"].default_value = brillo_tela
        b.inputs["Sheen Roughness"].default_value = 0.5
    if transmision:
        b.inputs["Transmission Weight"].default_value = transmision
    if capa:
        b.inputs["Coat Weight"].default_value = capa
        b.inputs["Coat Roughness"].default_value = 0.03
    m.use_backface_culling = not doble
    if alfa:
        m.surface_render_method = "DITHERED"
    return m


def pon_material(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.use_smooth = True


def mascara_partes(obj, cz, tam, selector):
    """Máscara UV de las partes sueltas de una prenda que cumplan `selector(info)`."""
    c = coords(obj)
    peso = np.zeros(len(c), np.float32)
    for comp in componentes(obj):
        P = c[comp]
        info = dict(n=len(comp), zmin=float(P[:, 2].min()), zmax=float(P[:, 2].max()), zc=float(P[:, 2].mean()),
                    xmax=float(np.abs(P[:, 0]).max()), alto=float(np.ptp(P[:, 2])), cz=cz)
        if selector(info):
            peso[comp] = 1.0
    return mascara_uv(obj, peso, tam, 0)


def textura_ropa(rec, prenda, obj, cuerpo_info, dirtex):
    """Reteñido de la prenda por partes (según la receta). Devuelve (difusa, normal)."""
    asset = prenda["asset"]
    carpeta = os.path.dirname(E.asset("clothes", asset, asset + ".mhclo"))
    dif = os.path.join(carpeta, asset + "_diffuse.png")
    nor = os.path.join(carpeta, asset + "_normal.png")
    ao = os.path.join(carpeta, asset + "_ao.png")
    tam = 2048 if "suit" in asset else 1024
    im = Image.open(dif).convert("RGB").resize((tam, tam), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255.0
    z_cint = cuerpo_info["z_cintura"]
    modo = prenda.get("partes")

    def pinta(sel, color, contraste=0.9, brillo=1.0, mezcla=1.0, plano=False):
        nonlocal a
        m = mascara_partes(obj, z_cint, tam, sel)[..., None]
        if plano:       # quita estampados: color liso modulado sólo por la oclusión ambiental
            s = np.asarray(Image.open(ao).convert("L").resize((tam, tam), Image.LANCZOS), np.float32) / 255.0 if os.path.exists(ao) else 1.0
            nuevo = np.array(color, np.float32)[None, None, :] * (0.55 + 0.45 * (s[..., None] if not isinstance(s, float) else 1.0)) * brillo
        else:
            nuevo = T.tinte(Image.fromarray((a * 255).astype(np.uint8)), color, 1.0, contraste, brillo)
        a = a * (1 - m * mezcla) + np.clip(nuevo, 0, 1) * m * mezcla

    if modo == "resort_hombre":          # camisa de lino blanca + pantalón arena + cinturón café
        pinta(lambda i: i["zc"] > z_cint and i["alto"] > 0.08, (0.90, 0.88, 0.83), 0.55, 1.0)
        pinta(lambda i: i["zc"] <= z_cint and i["alto"] > 0.30, (0.66, 0.56, 0.43), 0.80, 1.0)
        pinta(lambda i: i["alto"] <= 0.08 and abs(i["zc"] - z_cint) < 0.15, (0.24, 0.14, 0.08), 0.9, 1.0)
    elif modo == "resort_mujer":         # camiseta entallada marfil (sin logotipo) + short de mezclilla clara
        pinta(lambda i: i["zc"] > z_cint - 0.02, (0.93, 0.90, 0.84), plano=True)
        pinta(lambda i: i["zc"] <= z_cint - 0.02 and i["zmin"] > 0.45, (0.55, 0.66, 0.78), 0.9, 1.08)
        pinta(lambda i: i["zmax"] < 0.45, (0.92, 0.92, 0.90), 0.5, 1.0)          # calcetas → blancas
    elif modo == "mocasin":
        pinta(lambda i: i["zmax"] > 0.085, (0.55, 0.46, 0.36), 0.5, 1.0)            # calcetín → tono arena (casi invisible)
        pinta(lambda i: i["zmax"] <= 0.085, (0.33, 0.19, 0.10), 1.0, 1.0)
    elif modo == "tenis_blancos":
        a = np.clip(T.tinte(im, (0.90, 0.90, 0.88), 0.85, 0.8, 1.0), 0, 1)
    ruta = os.path.join(dirtex, "%s_%s.png" % (rec["nombre"], asset))
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(ruta)
    ruta_n = None
    if os.path.exists(nor):
        ruta_n = os.path.join(dirtex, "%s_%s_n.png" % (rec["nombre"], asset))
        Image.open(nor).convert("RGB").resize((tam // 2, tam // 2), Image.LANCZOS).save(ruta_n)
    return ruta, ruta_n


# ─────────────────────────────── 4. esqueleto y animación ───────────────────────────────

MAPA_HUESOS = {"pelvis": "pelvis", "columna": "spine_01", "columna1": "spine_02", "columna2": "spine_03", "cuello": "neck_01",
               "cabeza": "head", "clavicula_i": "clavicle_l", "brazo_i": "upperarm_l", "antebrazo_i": "lowerarm_l",
               "mano_i": "hand_l", "muslo_i": "thigh_l", "pierna_i": "calf_l", "pie_i": "foot_l", "punta_i": "ball_l",
               "clavicula_d": "clavicle_r", "brazo_d": "upperarm_r", "antebrazo_d": "lowerarm_r", "mano_d": "hand_r",
               "muslo_d": "thigh_r", "pierna_d": "calf_r", "pie_d": "foot_r", "punta_d": "ball_r"}
HIJO = {"pelvis": "columna", "columna": "columna1", "columna1": "columna2", "columna2": "cuello", "cuello": "cabeza",
        "clavicula_i": "brazo_i", "brazo_i": "antebrazo_i", "antebrazo_i": "mano_i", "muslo_i": "pierna_i",
        "pierna_i": "pie_i", "pie_i": "punta_i", "clavicula_d": "brazo_d", "brazo_d": "antebrazo_d",
        "antebrazo_d": "mano_d", "muslo_d": "pierna_d", "pierna_d": "pie_d", "pie_d": "punta_d"}
HIJO_DEST = {"pelvis": "spine_01", "spine_01": "spine_02", "spine_02": "spine_03", "spine_03": "neck_01", "neck_01": "head",
             "clavicle_l": "upperarm_l", "upperarm_l": "lowerarm_l", "lowerarm_l": "hand_l", "thigh_l": "calf_l",
             "calf_l": "foot_l", "foot_l": "ball_l", "clavicle_r": "upperarm_r", "upperarm_r": "lowerarm_r",
             "lowerarm_r": "hand_r", "thigh_r": "calf_r", "calf_r": "foot_r", "foot_r": "ball_r"}


def huesos_ojos(rig, ojos):
    """Añade un hueso por ojo (para dirigir la mirada) y les pesa los globos."""
    c = coords(ojos)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for lado, s in (("l", 1), ("r", -1)):
        cen = Vector(c[c[:, 0] * s > 0].mean(0).tolist())
        eb = rig.data.edit_bones.new("eye_" + lado)
        eb.head = cen
        eb.tail = cen + Vector((0, -0.03, 0))
        eb.parent = rig.data.edit_bones["head"]
    bpy.ops.object.mode_set(mode="OBJECT")
    return rig


def pesa_ojos(obj):
    c = coords(obj)
    for g in list(obj.vertex_groups):
        obj.vertex_groups.remove(g)
    for lado, s in (("l", 1), ("r", -1)):
        g = obj.vertex_groups.new(name="eye_" + lado)
        g.add([int(i) for i in np.nonzero(c[:, 0] * s > 0)[0]], 1.0, "REPLACE")


def retarget(rig, glb_clips, estatura):
    """Pasa los clips `caminar` y `quieto` (Rocketbox, MIT; mismos que usa la capa de gente) a este esqueleto.

    Método: para cada hueso, el giro en espacio de mundo respecto a la pose de reposo del origen se aplica
    al hueso destino tras alinear su dirección de reposo con la del origen (así A-pose distinta no importa).
    """
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glb_clips)
    nuevos = [o for o in bpy.data.objects if o not in antes]
    src = next(o for o in nuevos if o.type == "ARMATURE")
    acciones = {a.name.split(".")[0]: a for a in bpy.data.actions if a.name.split(".")[0] in ("caminar", "quieto")}
    sc = bpy.context.scene
    Rs = {b.name: (src.matrix_world @ b.matrix_local).to_quaternion() for b in src.data.bones}
    Ps = {b.name: src.matrix_world @ b.head_local for b in src.data.bones}
    Rd = {b.name: (rig.matrix_world @ b.matrix_local).to_quaternion() for b in rig.data.bones}
    Pd = {b.name: rig.matrix_world @ b.head_local for b in rig.data.bones}
    alinea = {}
    for s, d in MAPA_HUESOS.items():
        if s in HIJO and d in HIJO_DEST:
            vs = (Ps[HIJO[s]] - Ps[s]).normalized()
            vd = (Pd[HIJO_DEST[d]] - Pd[d]).normalized()
            alinea[d] = vd.rotation_difference(vs)
        else:
            alinea[d] = Quaternion()
    # manos y cabeza: heredan la alineación de su padre para no torcerse
    for d, padre in (("hand_l", "lowerarm_l"), ("hand_r", "lowerarm_r"), ("ball_l", "foot_l"), ("ball_r", "foot_r")):
        alinea[d] = alinea[padre]
    alinea["head"] = Quaternion()
    alinea["pelvis"] = Quaternion()
    for d in ("spine_01", "spine_02", "spine_03", "neck_01"):
        alinea[d] = Quaternion()
    orden = [b.name for b in rig.data.bones]            # padres antes que hijos
    esc = (Pd["pelvis"].z) / max(Ps["pelvis"].z, 1e-6)
    if not src.animation_data:
        src.animation_data_create()
    rig.animation_data_create()
    dedos = {b.name for b in rig.data.bones if any(k in b.name for k in ("index", "middle", "ring", "pinky"))}
    resultado = {}
    for nombre, acc in acciones.items():
        src.animation_data.action = acc
        if hasattr(src.animation_data, "action_slot") and acc.slots:
            src.animation_data.action_slot = acc.slots[0]
        f0, f1 = int(round(acc.frame_range[0])), int(round(acc.frame_range[1]))
        nueva = bpy.data.actions.new(nombre + "_" + rig.name)
        rig.animation_data.action = nueva
        for pb in rig.pose.bones:
            pb.rotation_mode = "QUATERNION"
        previo = {}
        for f in range(f0, f1 + 1):
            sc.frame_set(f)
            bpy.context.view_layer.update()
            mundo = {}
            for s, d in MAPA_HUESOS.items():
                q = (src.matrix_world @ src.pose.bones[s].matrix).to_quaternion()
                delta = q @ Rs[s].inverted()
                mundo[d] = delta @ alinea[d] @ Rd[d]
            pose_arm = {}
            for n in orden:
                pb = rig.pose.bones[n]
                b = rig.data.bones[n]
                padre = b.parent.name if b.parent else None
                rest_local = (b.parent.matrix_local.inverted() @ b.matrix_local).to_quaternion() if padre else b.matrix_local.to_quaternion()
                if n in mundo:
                    q_arm = rig.matrix_world.to_quaternion().inverted() @ mundo[n]
                    q_padre = pose_arm[padre] if padre else Quaternion()
                    q_basis = rest_local.inverted() @ (q_padre.inverted() @ q_arm)
                elif n in dedos:
                    q_basis = Quaternion((1, 0, 0), math.radians(14 if n.endswith(("_01_l", "_01_r")) else 18))
                else:
                    q_basis = Quaternion()
                if n in previo and previo[n].dot(q_basis) < 0:
                    q_basis.negate()
                previo[n] = q_basis.copy()
                pb.rotation_quaternion = q_basis
                pb.keyframe_insert("rotation_quaternion", frame=f - f0)
                q_padre = pose_arm[padre] if padre else Quaternion()
                pose_arm[n] = q_padre @ rest_local @ q_basis
            # pelvis: desplazamiento respecto al reposo, escalado a esta estatura
            ps = src.matrix_world @ src.pose.bones["pelvis"].matrix.translation
            dm = (ps - Ps["pelvis"]) * esc
            pb = rig.pose.bones["pelvis"]
            b = rig.data.bones["pelvis"]
            loc = (rig.matrix_world.to_3x3() @ b.matrix_local.to_3x3()).inverted() @ dm
            pb.location = loc
            pb.keyframe_insert("location", frame=f - f0)
        resultado[nombre] = (nueva, f1 - f0)
    rig.animation_data.action = None
    for pb in rig.pose.bones:
        pb.rotation_quaternion = Quaternion()
        pb.location = (0, 0, 0)
    fps_src = sc.render.fps
    for o in nuevos:
        bpy.data.objects.remove(o, do_unlink=True)
    for a in acciones.values():
        bpy.data.actions.remove(a)
    # pistas NLA: una por clip (el exportador de glTF saca una animación por pista)
    for nombre, (acc, dur) in resultado.items():
        acc.name = nombre
        acc.use_fake_user = True
        tr = rig.animation_data.nla_tracks.new()
        tr.name = nombre
        st = tr.strips.new(nombre, 0, acc)
        st.name = nombre
        tr.mute = True
    return {n: d for n, (a, d) in resultado.items()}, fps_src


def asienta_clips(rig, suelo):
    """Sube o baja la pelvis de cada clip (un valor fijo por clip) para que el punto más bajo toque z = 0."""
    b = rig.data.bones["pelvis"]
    R = (rig.matrix_world.to_3x3() @ b.matrix_local.to_3x3()).inverted()
    for nombre, (zmin, _) in suelo.items():
        d = R @ Vector((0, 0, -zmin))
        acc = bpy.data.actions[nombre]
        for capa in acc.layers:
            for tira in capa.strips:
                for bolsa in tira.channelbags:
                    for fc in bolsa.fcurves:
                        if fc.data_path == 'pose.bones["pelvis"].location':
                            for k in fc.keyframe_points:
                                k.co[1] += d[fc.array_index]
                                k.handle_left[1] += d[fc.array_index]
                                k.handle_right[1] += d[fc.array_index]
                            fc.update()


def medidas_en_pose(rig, objs, z_cintura):
    """Con el clip `quieto` (brazos caídos): cinta de hombros a la altura del deltoides, cintura con la ropa puesta,
    y punto más bajo de todo el avatar en cada cuadro de cada clip (los pies no deben atravesar el piso)."""
    sc = bpy.context.scene
    ad = rig.animation_data

    def pon(nombre):
        acc = bpy.data.actions[nombre]
        ad.action = acc
        if hasattr(ad, "action_slot") and acc.slots:
            ad.action_slot = acc.slots[0]
        return acc

    def malla(o):
        ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        me = ev.to_mesh()
        c = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", c)
        c = c.reshape(-1, 3)
        M = np.array(ev.matrix_world)
        c = c @ M[:3, :3].T + M[:3, 3]
        ar = np.empty(len(me.edges) * 2, np.int32)
        me.edges.foreach_get("vertices", ar)
        ev.to_mesh_clear()
        return c, ar.reshape(-1, 2)

    res = {}
    pon("quieto")
    sc.frame_set(0)
    bpy.context.view_layer.update()
    cuerpo_ropa = [malla(o) for o in objs if o.name in ("cuerpo", "ropa")]
    zh = (rig.matrix_world @ rig.pose.bones["upperarm_l"].head).z
    hx = abs((rig.matrix_world @ rig.pose.bones["upperarm_l"].head).x)
    junta = lambda z, f=None: np.concatenate([corte(c, ar, z, f) for c, ar in cuerpo_ropa])  # noqa: E731
    hombros = max(_perimetro(junta(z)) for z in np.linspace(zh - 0.09, zh - 0.02, 15))
    cintura = min(_perimetro(junta(z, lambda p: np.abs(p[:, 0]) < hx * 0.93))
                  for z in np.linspace(z_cintura - 0.03, z_cintura + 0.03, 13))
    res.update(hombros_brazos_caidos_m=round(hombros, 3), cintura_con_ropa_m=round(cintura, 3),
               hombros_sobre_cintura_con_ropa=round(hombros / cintura, 3))
    suelo = {}
    for nombre in ("quieto", "caminar"):
        if nombre not in bpy.data.actions:
            continue
        acc = pon(nombre)
        zs = []
        for f in range(int(acc.frame_range[0]), int(acc.frame_range[1]) + 1, 2):
            sc.frame_set(f)
            bpy.context.view_layer.update()
            zs.append(min(float(malla(o)[0][:, 2].min()) for o in objs if o.name in ("cuerpo", "calzado")))
        suelo[nombre] = [round(min(zs), 4), round(max(zs), 4)]
    res["z_minimo_por_clip_m"] = suelo
    ad.action = None
    for pb in rig.pose.bones:
        pb.rotation_quaternion = Quaternion()
        pb.location = (0, 0, 0)
    sc.frame_set(0)
    return res


# ─────────────────────────────── 5. montaje ───────────────────────────────

def construye(nombre, dirtrabajo, glb=None, clips=None):
    rec = dict(R.RECETAS[nombre])
    if os.environ.get("AVATARES_PRUEBA_PELO"):          # sólo para comparar peinados durante el diseño
        rec["pelo"] = dict(rec["pelo"], asset=os.environ["AVATARES_PRUEBA_PELO"])
    os.makedirs(dirtrabajo, exist_ok=True)
    dirtex = os.path.join(dirtrabajo, "tex_" + nombre)
    os.makedirs(dirtex, exist_ok=True)
    E.limpia_escena()
    cuerpo = crea_humano(rec)
    cuerpo.name = "cuerpo"
    dice("humano", len(cuerpo.data.vertices), "vértices")
    rig = HS.add_builtin_rig(cuerpo, "game_engine", import_weights=True)
    rig.name = "avatar"

    piezas = {}
    piezas["ojos"] = agrega(cuerpo, "Eyes", "eyes", "high-poly", "high-poly.mhclo")
    piezas["cejas"] = agrega(cuerpo, "Eyebrows", "eyebrows", rec["cejas"]["asset"], rec["cejas"]["asset"] + ".mhclo")
    piezas["pestanas"] = agrega(cuerpo, "Eyelashes", "eyelashes", rec["pestanas"], rec["pestanas"] + ".mhclo")
    piezas["dientes"] = agrega(cuerpo, "Teeth", "teeth", "teeth_base", "teeth_base.mhclo")
    piezas["lengua"] = agrega(cuerpo, "Tongue", "tongue", "tongue01", "tongue01.mhclo")
    piezas["pelo"] = agrega(cuerpo, "Hair", "hair", rec["pelo"]["asset"], rec["pelo"]["asset"] + ".mhclo")
    ropa = []
    for i, pr in enumerate(rec["ropa"]):
        piezas["ropa%d" % i] = agrega(cuerpo, "Clothes", "clothes", pr["asset"], pr["asset"] + ".mhclo")
        ropa.append(("ropa%d" % i, pr))
    dice("accesorios y ropa ajustados")

    # expresiones: se capturan antes de hornear los targets
    claves = carga_unidades(cuerpo)
    base, expr = captura_expresiones(cuerpo, claves)
    TS.bake_targets(cuerpo)
    c = coords(cuerpo)
    assert np.abs(c - base).max() < 1e-4, "el horneado movió la malla"
    expr_piezas = {}
    for k in ("cejas", "pestanas", "dientes", "lengua"):
        obj, aj = piezas[k]
        p0 = aj.calcula(base)
        expr_piezas[k] = {n: aj.calcula(base + d) - p0 for n, d in expr.items()}

    # hitos, medidas y texturas (todo sobre la malla completa, antes de recortar)
    ojos_c = coords(piezas["ojos"][0])
    h = hitos_cara(cuerpo, c, ojos_c, piezas["ojos"][0].data.polygons)
    med = dict(nombre=nombre, sexo=rec["sexo"], cara=medidas_cara(h), cuerpo=medidas_cuerpo(cuerpo, c, rig, rec["sexo"]))
    dice("medidas", json.dumps(med["cara"]), json.dumps(med["cuerpo"]))
    piel, piel_orm = textura_piel(rec, cuerpo, c, h, dirtex, coords(piezas["pestanas"][0]))
    micro = os.path.join(dirtex, "micro_normal.png")
    T.micro_normal(512, 7, 1.0).save(micro)
    ruta_ojo = os.path.join(dirtex, nombre + "_ojos.png")
    T.ojo(rec["ojos"]["color"], rec["ojos"]["semilla"], 1024, destellos=rec.get("rasgo") == "destellos").save(ruta_ojo)
    carp_pelo = os.path.dirname(E.asset("hair", rec["pelo"]["asset"], rec["pelo"]["asset"] + ".mhclo"))
    ruta_pelo = os.path.join(dirtex, nombre + "_pelo.png")
    T.recolor_pelo(os.path.join(carp_pelo, rec["pelo"]["asset"] + "_diffuse.png"), rec["pelo"]["tono"], 1024,
                   rec["pelo"].get("mechones"), hebras_verticales=rec["pelo"].get("lacio", False),
                   puntas=rec["pelo"].get("puntas", 0.0)).save(ruta_pelo)
    dice("texturas de piel, ojos y pelo")

    # ── materiales ──
    pon_material(cuerpo, material("piel", base=piel, orm=piel_orm, micro=micro, sss=0.45, brillo_tela=0.10, especular=0.42,
                                  escala_sss=0.0035))
    ojos = piezas["ojos"][0]
    # el ojo «high-poly» trae globo + córnea: se separan en dos objetos
    partes = componentes(ojos)
    es_cornea = np.zeros(len(ojos.data.vertices), bool)
    uvs, vi = tri_uv(ojos)
    en_parche = np.zeros(len(ojos.data.vertices), bool)
    en_parche[vi[(np.hypot(uvs[..., 0] - 0.937, uvs[..., 1] - 0.069) < 0.06)]] = True
    for comp in partes:
        if en_parche[comp].mean() > 0.5:
            es_cornea[comp] = True
    bpy.ops.object.select_all(action="DESELECT")
    cornea = ojos.copy()
    cornea.data = ojos.data.copy()
    bpy.context.scene.collection.objects.link(cornea)
    for o, quita in ((ojos, es_cornea), (cornea, ~es_cornea)):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if quita[v.index]], context="VERTS")
        bm.to_mesh(o.data)
        bm.free()
    ojos.name, cornea.name = "ojos", "cornea"
    pon_material(ojos, material("ojos", base=ruta_ojo, rugosidad=0.32, especular=0.5, sss=0.0))
    pon_material(cornea, material("cornea", color=(1, 1, 1), rugosidad=0.0, transmision=1.0, ior=1.376, especular=0.8))
    cornea.visible_shadow = False
    piezas["cornea"] = (cornea, None)

    def tex_de(carpeta, patron):
        for f in sorted(os.listdir(carpeta)):
            if f.endswith(".png") and patron in f:
                return os.path.join(carpeta, f)
        return None

    for clave, tono_k in (("cejas", rec["cejas"]["tono"]), ("pestanas", (0.03, 0.02, 0.02))):
        obj = piezas[clave][0]
        carp = os.path.dirname(E.asset("eyebrows" if clave == "cejas" else "eyelashes",
                                       rec["cejas"]["asset"] if clave == "cejas" else rec["pestanas"], "."))
        src = tex_de(carp, "")
        im = np.asarray(Image.open(src).convert("RGBA"), np.float32) / 255.0
        im[..., :3] = np.array(tono_k, np.float32)
        if clave == "cejas":
            im[..., 3] = np.clip(im[..., 3] * 1.15, 0, 1)
        ruta = os.path.join(dirtex, "%s_%s.png" % (nombre, clave))
        Image.fromarray((im * 255).astype(np.uint8), "RGBA").save(ruta)
        pon_material(obj, material(clave, base=ruta, alfa=True, rugosidad=0.55, doble=True, especular=0.2))
        obj.name = clave
        obj.visible_shadow = False
    carp_d = os.path.dirname(E.asset("teeth", "materials", "teeth.mhmat"))
    mat_d = material("dientes", base=os.path.join(carp_d, "teeth.png"), rugosidad=0.22, sss=0.3, escala_sss=0.002,
                     radio_sss=(1, 0.8, 0.7), especular=0.6)
    # la boca queda en sombra y el diente se ve gris: un punto de luz propia (el esmalte real dispersa la luz)
    bd = mat_d.node_tree.nodes["Principled BSDF"]
    for nodo in mat_d.node_tree.nodes:
        if nodo.type == "TEX_IMAGE":
            mat_d.node_tree.links.new(nodo.outputs["Color"], bd.inputs["Emission Color"])
    bd.inputs["Emission Strength"].default_value = 0.16
    pon_material(piezas["dientes"][0], mat_d)
    piezas["dientes"][0].name = "dientes"
    carp_l = os.path.dirname(E.asset("tongue", "tongue01", "tongue01.mhclo"))
    pon_material(piezas["lengua"][0], material("lengua", base=tex_de(carp_l, "diffuse") or tex_de(carp_l, ""), rugosidad=0.3))
    piezas["lengua"][0].name = "lengua"
    pelo = piezas["pelo"][0]
    pelo.name = "pelo"
    nor_pelo = os.path.join(carp_pelo, rec["pelo"]["asset"] + "_normal.png")
    pon_material(pelo, material("pelo", base=ruta_pelo, alfa=True, rugosidad=0.58, doble=True, especular=0.30,
                                normal=None, fuerza_normal=0.6))
    for clave, pr in ropa:
        obj = piezas[clave][0]
        d, nrm = textura_ropa(rec, pr, obj, med["cuerpo"], dirtex)
        zap = pr["asset"].startswith("shoes")
        pon_material(obj, material(pr["asset"], base=d, normal=nrm, rugosidad=0.55 if zap else 0.85,
                                   brillo_tela=0.0 if zap else 0.35, especular=0.5 if zap else 0.25))
        obj.name = "calzado" if zap else "ropa"
    dice("materiales")

    # ── recorta el cuerpo: fuera geometría auxiliar y lo que tapa la ropa (así nada la atraviesa) ──
    n = len(cuerpo.data.vertices)
    quita = np.ones(n, bool)
    quita[grupo(cuerpo, "body")] = False
    for g in cuerpo.vertex_groups:
        if g.name.startswith("Delete."):
            quita[grupo(cuerpo, g.name)] = True
    for m in list(cuerpo.modifiers):
        if m.type == "MASK":
            cuerpo.modifiers.remove(m)
    conserva = np.nonzero(~quita)[0]
    bm = bmesh.new()
    bm.from_mesh(cuerpo.data)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if quita[v.index]], context="VERTS")
    bm.to_mesh(cuerpo.data)
    bm.free()
    assert len(cuerpo.data.vertices) == len(conserva)

    # ── blendshapes ──
    def claves_forma(obj, deltas):
        obj.shape_key_add(name="Basis")
        b0 = coords(obj)
        for nom, d in deltas.items():
            k = obj.shape_key_add(name=nom)
            k.data.foreach_set("co", (b0 + d).astype(np.float32).ravel())
            k.value = 0.0
    claves_forma(cuerpo, {n_: d[conserva] for n_, d in expr.items()})
    for k in ("cejas", "pestanas", "dientes", "lengua"):
        claves_forma(piezas[k][0], expr_piezas[k])

    # volumen del cabello (lo separa un poco del cráneo, desde el centro de la cabeza)
    vol = rec["pelo"].get("volumen", 1.0)
    if vol != 1.0:
        cen = np.array([0, (h["ojo_i"][1] + 0.085), h["ojo_i"][2] + 0.02], np.float32)
        pc = coords(pelo)
        arriba = T._suave(h["ojo_i"][2] - 0.02, h["ojo_i"][2] + 0.05, pc[:, 2])[:, None]
        pc2 = pc + (pc - cen) * (vol - 1.0) * arriba
        pelo.data.vertices.foreach_set("co", pc2.ravel())

    # ── ojos con hueso propio ──
    huesos_ojos(rig, ojos)
    pesa_ojos(ojos)
    pesa_ojos(cornea)
    for o in (ojos, cornea):
        if not any(m.type == "ARMATURE" for m in o.modifiers):
            m = o.modifiers.new("Armature", "ARMATURE")
            m.object = rig
        o.parent = rig

    # ── escala a la estatura de la receta y apoya las suelas en el piso ──
    objs = [o for o in bpy.data.objects if o.type == "MESH"]
    for o in objs + [rig]:
        assert np.allclose(np.array(o.matrix_world), np.eye(4), atol=1e-5), "transformación sin aplicar en " + o.name
    s = rec["estatura"] / med["cuerpo"]["estatura_m"]
    zmin = min(float(coords(o)[:, 2].min()) for o in objs) * s
    Mx = Matrix.Translation((0, 0, -zmin)) @ Matrix.Scale(s, 4)
    for o in objs:
        o.data.transform(Mx, shape_keys=True)
        o.data.update()
    rig.data.transform(Mx)
    med["escala_aplicada"] = round(s, 4)
    med["suela_m"] = round(-zmin, 4)
    for k in ("estatura_m", "cintura_m", "cadera_m", "ancho_biacromial_m", "entrepierna_m"):
        med["cuerpo"][k] = round(med["cuerpo"][k] * s, 3)
    for k in ("tercios_mm", "ancho_ojo_mm"):
        med["cara"][k] = [round(x * s, 1) for x in med["cara"][k]]
    med["cara"]["separacion_ojos_mm"] = round(med["cara"]["separacion_ojos_mm"] * s, 1)
    med["hitos"] = {k: [round(float(x) * s + (-zmin if i == 2 else 0), 4) for i, x in enumerate(v)]
                    for k, v in h.items() if isinstance(v, np.ndarray)}

    # ── animación ──
    if clips:
        dur, fps = retarget(rig, clips, rec["estatura"])
        bpy.context.scene.render.fps = fps
        med["clips"] = {k: round(v / fps, 2) for k, v in dur.items()}
        dice("clips", med["clips"])
        zc = med["cuerpo"]["z_cintura"] * s - zmin
        antes = medidas_en_pose(rig, objs, zc)["z_minimo_por_clip_m"]
        asienta_clips(rig, antes)                      # los pies apoyan en z = 0 en su punto más bajo
        med["en_pose"] = medidas_en_pose(rig, objs, zc)
        med["en_pose"]["z_minimo_antes_de_asentar_m"] = antes
        med["en_pose"]["hombros_sobre_cintura_desnuda"] = round(med["en_pose"]["hombros_brazos_caidos_m"] / med["cuerpo"]["cintura_m"], 3)
        dice("en pose", json.dumps(med["en_pose"]))

    # ── conteos ──
    tris = 0
    for o in objs:
        o.data.calc_loop_triangles()
        tris += len(o.data.loop_triangles)
    med["triangulos"] = tris
    med["vertices"] = sum(len(o.data.vertices) for o in objs)
    med["huesos"] = len(rig.data.bones)
    med["blendshapes"] = list(R.EXPRESIONES)
    med["mallas"] = {o.name: len(o.data.vertices) for o in objs}
    med["receta"] = dict(ojos=rec["ojos"]["color"], pelo=rec["pelo"]["tono"], rasgo=rec.get("rasgo"), barba=rec.get("barba"),
                         maquillaje=rec.get("maquillaje"), atuendo=rec["atuendo"], edad_aparente=rec["edad_aparente"])
    json.dump(med, open(os.path.join(dirtrabajo, nombre + "_medidas.json"), "w"), indent=1, ensure_ascii=False)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.path.join(dirtrabajo, nombre + ".blend")))
    dice("blend guardado;", tris, "triángulos,", med["huesos"], "huesos")
    if glb:
        exporta(glb, {k: med[k] for k in ("nombre", "sexo", "cara", "cuerpo", "en_pose", "triangulos", "huesos", "blendshapes", "receta")
                      if k in med} | {"clips": med.get("clips", {})})
    return med


def exporta(glb, meta=None):
    os.makedirs(os.path.dirname(os.path.abspath(glb)), exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.export_scene.gltf(
        filepath=os.path.abspath(glb), export_format="GLB", export_image_format="WEBP", export_image_quality=88,
        export_animations=True, export_animation_mode="NLA_TRACKS", export_force_sampling=True,
        export_morph=True, export_morph_normal=True, export_morph_tangent=False, export_skins=True,
        export_yup=True, export_apply=False, export_tangents=False, export_def_bones=False,
        export_optimize_animation_size=True, export_extras=False, export_cameras=False, export_lights=False)
    import pule_glb
    j, resto = pule_glb.lee(glb)
    pule_glb.escribe(glb, pule_glb.pule(j, meta), resto)
    dice("GLB", glb, "%.2f MB" % (os.path.getsize(glb) / 1e6))


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--" in args:
        args = args[args.index("--") + 1:]
    nombre, dirtrabajo = args[0], args[1]
    glb = args[args.index("--glb") + 1] if "--glb" in args else None
    clips = args[args.index("--clips") + 1] if "--clips" in args else None
    construye(nombre, dirtrabajo, glb, clips)
