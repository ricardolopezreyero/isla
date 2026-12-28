# RLR · Isla La Encantada — Ricardo López Reyero
# Materiales físicos (PBR) del estudio. Texturas fotográficas CC0 de Poly Haven ya incluidas en
# unreal/fuentes/texturas/ proyectadas en caja, más materiales procedurales (agua, vidrio, paja, telas).
# M("nombre") crea el material la primera vez y lo reutiliza.
from pathlib import Path

import bpy

_RLR = "Ricardo López Reyero"

RAIZ = Path(__file__).resolve().parents[2]
TEX = RAIZ / "unreal" / "fuentes" / "texturas"
EXTRA = RAIZ / "herramientas" / "estudio" / "texturas"      # texturas CC0 adicionales (si existen)
_cache = {}
_img = {}


def imagen(archivo, color=True):
    ruta = None
    for base in (EXTRA, TEX):
        if (base / archivo).exists():
            ruta = base / archivo
            break
    if ruta is None:
        return None
    clave = (str(ruta), color)
    if clave not in _img:
        im = bpy.data.images.load(str(ruta), check_existing=True)
        if not color:
            im.colorspace_settings.name = 'Non-Color'
        _img[clave] = im
    return _img[clave]


class G:
    """Constructor corto de grafos de nodos."""

    def __init__(self, nt):
        self.nt = nt

    def n(self, tipo, **props):
        nodo = self.nt.nodes.new(tipo)
        entradas = props.pop("e", {})
        for k, v in props.items():
            setattr(nodo, k, v)
        for k, v in entradas.items():
            s = nodo.inputs[k]
            if hasattr(v, "is_linked") or hasattr(v, "links"):
                self.nt.links.new(v, s)
            else:
                s.default_value = v
        return nodo

    def l(self, a, b):
        self.nt.links.new(a, b)

    def math(self, op, a, b=None, c=None, clamp=False):
        nodo = self.nt.nodes.new("ShaderNodeMath")
        nodo.operation = op
        nodo.use_clamp = clamp
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if hasattr(v, "links"):
                self.nt.links.new(v, nodo.inputs[i])
            else:
                nodo.inputs[i].default_value = v
        return nodo.outputs[0]

    def mix(self, f, a, b, tipo='MIX'):
        nodo = self.nt.nodes.new("ShaderNodeMix")
        nodo.data_type = 'RGBA'
        nodo.blend_type = tipo
        for nombre, v in (("Factor", f), ("A", a), ("B", b)):
            s = [x for x in nodo.inputs if x.name == nombre and (x.type == 'RGBA' or nombre == "Factor")][0]
            if hasattr(v, "links"):
                self.nt.links.new(v, s)
            else:
                s.default_value = v if nombre == "Factor" else (tuple(v) + (1,))[:4]
        return [o for o in nodo.outputs if o.type == 'RGBA'][0]

    def rampa(self, fac, paradas, interp='LINEAR'):
        nodo = self.nt.nodes.new("ShaderNodeValToRGB")
        cr = nodo.color_ramp
        cr.interpolation = interp
        while len(cr.elements) < len(paradas):
            cr.elements.new(0.5)
        for el, (p, c) in zip(cr.elements, paradas):
            el.position = p
            el.color = (tuple(c) + (1,))[:4]
        self.nt.links.new(fac, nodo.inputs[0])
        return nodo.outputs[0]

    def coords(self, escala=1.0, tipo="Object", rot=(0, 0, 0), loc=(0, 0, 0)):
        tc = self.nt.nodes.new("ShaderNodeTexCoord")
        mp = self.nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (escala,) * 3 if not hasattr(escala, "__len__") else escala
        mp.inputs["Rotation"].default_value = rot
        mp.inputs["Location"].default_value = loc
        self.nt.links.new(tc.outputs[tipo], mp.inputs["Vector"])
        return mp.outputs[0]

    def ruido(self, vec, escala, detalle=4.0, rug=0.55, dist=0.0):
        nodo = self.nt.nodes.new("ShaderNodeTexNoise")
        nodo.inputs["Scale"].default_value = escala
        nodo.inputs["Detail"].default_value = detalle
        nodo.inputs["Roughness"].default_value = rug
        nodo.inputs["Distortion"].default_value = dist
        if vec is not None:
            self.nt.links.new(vec, nodo.inputs["Vector"])
        return nodo.outputs[0]

    def tex(self, archivo, vec, color=True, caja=True):
        im = imagen(archivo, color)
        if im is None:
            return None
        nodo = self.nt.nodes.new("ShaderNodeTexImage")
        nodo.image = im
        if caja:
            nodo.projection = 'BOX'
            nodo.projection_blend = 0.25
        self.nt.links.new(vec, nodo.inputs["Vector"])
        return nodo.outputs[0]

    def relieve(self, altura, fuerza=0.3, dist=0.02, normal=None):
        nodo = self.nt.nodes.new("ShaderNodeBump")
        nodo.inputs["Strength"].default_value = fuerza
        nodo.inputs["Distance"].default_value = dist
        self.nt.links.new(altura, nodo.inputs["Height"])
        if normal is not None:
            self.nt.links.new(normal, nodo.inputs["Normal"])
        return nodo.outputs[0]


def _nuevo(nombre):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    g = G(nt)
    sal = g.n("ShaderNodeOutputMaterial")
    return m, g, sal


def _pbr(nombre, color=(0.8, 0.8, 0.8), rug=0.5, metal=0.0, tex=None, escala=1.0, tinte=None, relieve=0.25,
         ruido_color=0.0, ruido_escala=3.0, sss=0.0, capa=0.0, tex_mezcla=1.0, brillo=None, alfa=None):
    """Material Principled: color plano o textura (proyección en caja, metros) teñida, con relieve."""
    m, g, sal = _nuevo(nombre)
    b = g.n("ShaderNodeBsdfPrincipled")
    b.inputs["Roughness"].default_value = rug
    b.inputs["Metallic"].default_value = metal
    col = None
    vec = g.coords(1.0 / escala)
    if tex:
        col = g.tex(tex + "_Color.jpg", vec)
    if col is not None:
        if tinte is not None:
            col = g.mix(tex_mezcla, tinte, g.mix(1.0, col, tinte, 'MULTIPLY'))
        g.l(col, b.inputs["Base Color"])
        alt = g.n("ShaderNodeRGBToBW", e={"Color": g.tex(tex + "_Color.jpg", vec)}).outputs[0]
        g.l(g.relieve(alt, relieve, 0.02), b.inputs["Normal"])
    else:
        c = (tuple(color) + (1,))[:4]
        if ruido_color:
            r = g.ruido(g.coords(1.0), ruido_escala, 5.0)
            col = g.mix(g.math('MULTIPLY', r, ruido_color), c, tuple(x * 0.72 for x in c[:3]))
            g.l(col, b.inputs["Base Color"])
            if relieve:
                g.l(g.relieve(g.ruido(g.coords(1.0), ruido_escala * 14, 6.0), relieve * 0.3, 0.01), b.inputs["Normal"])
        else:
            b.inputs["Base Color"].default_value = c
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
    if capa:
        b.inputs["Coat Weight"].default_value = capa
        b.inputs["Coat Roughness"].default_value = 0.05
    if brillo is not None:
        b.inputs["Specular IOR Level"].default_value = brillo
    g.l(b.outputs[0], sal.inputs["Surface"])
    return m


# ── Recetas ─────────────────────────────────────────────────────────────────────────────────
def _vidrio(nombre="vidrio", tinte=(0.82, 0.93, 0.95), rug=0.0):
    """Vidrio arquitectónico: refleja como vidrio y deja pasar la luz sin ruido (sombra transparente)."""
    m, g, sal = _nuevo(nombre)
    fr = g.n("ShaderNodeFresnel", e={"IOR": 1.5}).outputs[0]
    gl = g.n("ShaderNodeBsdfGlossy", e={"Roughness": rug, "Color": (1, 1, 1, 1)}).outputs[0]
    tr = g.n("ShaderNodeBsdfTransparent", e={"Color": tinte + (1,)}).outputs[0]
    fac = g.math('ADD', g.math('MULTIPLY', fr, 1.6), 0.03, clamp=True)
    mx = g.n("ShaderNodeMixShader", e={0: fac, 1: tr, 2: gl}).outputs[0]
    g.l(mx, sal.inputs["Surface"])
    return m


def _emision(nombre, color, fuerza):
    m, g, sal = _nuevo(nombre)
    em = g.n("ShaderNodeEmission", e={"Color": color + (1,), "Strength": fuerza}).outputs[0]
    g.l(em, sal.inputs["Surface"])
    m["luz_base"] = fuerza
    return m


def _hoja(nombre, c1, c2, rug=0.45, trans=0.35, escala=0.6, attr=None):
    """Follaje: variación de color por planta, algo de luz que atraviesa la hoja."""
    m, g, sal = _nuevo(nombre)
    info = g.n("ShaderNodeObjectInfo")
    r = g.ruido(g.coords(1.0), escala, 3.0)
    f = g.math('ADD', g.math('MULTIPLY', r, 0.7), g.math('MULTIPLY', info.outputs["Random"], 0.45), clamp=True)
    col = g.mix(f, c1, c2)
    b = g.n("ShaderNodeBsdfPrincipled", e={"Base Color": col, "Roughness": rug, "Specular IOR Level": 0.35})
    t = g.n("ShaderNodeBsdfTranslucent", e={"Color": g.mix(0.5, col, (0.55, 0.75, 0.12))}).outputs[0]
    mx = g.n("ShaderNodeMixShader", e={0: trans, 1: b.outputs[0], 2: t}).outputs[0]
    g.l(mx, sal.inputs["Surface"])
    return m


def _paja():
    m, g, sal = _nuevo("paja")
    vec = g.coords((30.0, 30.0, 1.2))
    r = g.ruido(vec, 6.0, 4.0, 0.7)
    r2 = g.ruido(g.coords(0.5), 2.0, 3.0)
    col = g.mix(r, (0.36, 0.27, 0.15), (0.62, 0.50, 0.30))
    col = g.mix(g.math('MULTIPLY', r2, 0.5), col, (0.30, 0.24, 0.16))
    b = g.n("ShaderNodeBsdfPrincipled", e={"Base Color": col, "Roughness": 0.85})
    g.l(g.relieve(r, 0.9, 0.06), b.inputs["Normal"])
    g.l(b.outputs[0], sal.inputs["Surface"])
    return m


def _piso_piedra(nombre, c1, c2, losa=0.9, junta=0.006, rug=0.4):
    """Piso de losas de piedra (travertino / caliza) con juntas finas."""
    m, g, sal = _nuevo(nombre)
    vec = g.coords(1.0)
    lad = g.n("ShaderNodeTexBrick", e={"Vector": vec, "Scale": 1.0, "Mortar Size": junta, "Brick Width": losa, "Row Height": losa,
                                       "Color1": c1 + (1,), "Color2": c2 + (1,), "Mortar": tuple(x * 0.55 for x in c1) + (1,)})
    lad.offset = 0.5
    veta = g.ruido(g.coords((1.0, 6.0, 1.0)), 2.2, 6.0, 0.65, 0.6)
    col = g.mix(g.math('MULTIPLY', veta, 0.35), lad.outputs["Color"], tuple(x * 0.8 for x in c2))
    b = g.n("ShaderNodeBsdfPrincipled", e={"Base Color": col, "Roughness": rug})
    alt = g.math('ADD', g.math('MULTIPLY', lad.outputs["Fac"], -1.0), g.math('MULTIPLY', veta, 0.15))
    g.l(g.relieve(alt, 0.35, 0.01), b.inputs["Normal"])
    g.l(b.outputs[0], sal.inputs["Surface"])
    return m


def _mosaico():
    """Mosaico veneciano de alberca: azulejo pequeño turquesa con variación."""
    m, g, sal = _nuevo("mosaico")
    vec = g.coords(1.0)
    lad = g.n("ShaderNodeTexBrick", e={"Vector": vec, "Scale": 1.0, "Mortar Size": 0.004, "Brick Width": 0.05, "Row Height": 0.05,
                                       "Color1": (0.10, 0.62, 0.72, 1), "Color2": (0.18, 0.78, 0.85, 1), "Mortar": (0.75, 0.85, 0.85, 1)})
    lad.offset = 0.0
    b = g.n("ShaderNodeBsdfPrincipled", e={"Base Color": lad.outputs["Color"], "Roughness": 0.15})
    g.l(b.outputs[0], sal.inputs["Surface"])
    return m


def _agua_alberca():
    """Agua de alberca: superficie con ondas suaves; deja ver el mosaico teñido de turquesa."""
    m, g, sal = _nuevo("agua_alberca")
    vec = g.coords(1.0)
    o1 = g.ruido(vec, 1.6, 2.0, 0.5, 0.4)
    o2 = g.ruido(g.coords(1.0, rot=(0, 0, 0.9)), 5.0, 2.0)
    alt = g.math('ADD', o1, g.math('MULTIPLY', o2, 0.3))
    nor = g.relieve(alt, 0.10, 0.05)
    fr = g.n("ShaderNodeFresnel", e={"IOR": 1.33, "Normal": nor}).outputs[0]
    gl = g.n("ShaderNodeBsdfGlossy", e={"Roughness": 0.0, "Color": (1, 1, 1, 1), "Normal": nor}).outputs[0]
    es_sombra = g.n("ShaderNodeLightPath").outputs["Is Shadow Ray"]
    rf = g.n("ShaderNodeBsdfRefraction", e={"IOR": 1.33, "Roughness": 0.0, "Color": (0.55, 0.93, 0.96, 1), "Normal": nor}).outputs[0]
    tr = g.n("ShaderNodeBsdfTransparent", e={"Color": (0.70, 0.95, 0.97, 1)}).outputs[0]
    cuerpo = g.n("ShaderNodeMixShader", e={0: es_sombra, 1: rf, 2: tr}).outputs[0]
    mx = g.n("ShaderNodeMixShader", e={0: g.math('ADD', fr, 0.02, clamp=True), 1: cuerpo, 2: gl}).outputs[0]
    g.l(mx, sal.inputs["Surface"])
    return m


def _tela(nombre, color, rug=0.9):
    m, g, sal = _nuevo(nombre)
    vec = g.coords(1.0)
    w = g.n("ShaderNodeTexWave", e={"Vector": vec, "Scale": 260.0, "Distortion": 0.0}).outputs["Fac"]
    w2 = g.n("ShaderNodeTexWave", e={"Vector": g.coords(1.0, rot=(0, 0, 1.5708)), "Scale": 260.0}).outputs["Fac"]
    alt = g.math('ADD', w, w2)
    b = g.n("ShaderNodeBsdfPrincipled", e={"Base Color": color + (1,), "Roughness": rug, "Sheen Weight": 0.4, "Sheen Roughness": 0.4})
    g.l(g.relieve(alt, 0.12, 0.002), b.inputs["Normal"])
    g.l(b.outputs[0], sal.inputs["Surface"])
    return m


def _duela(nombre, tinte, ancho=0.14, rug=0.45):
    """Deck o piso de duelas: tablones con veta de la textura de madera."""
    m, g, sal = _nuevo(nombre)
    vec = g.coords(1.0 / 1.6)
    col = g.tex("T_Madera_Color.jpg", vec)
    lad = g.n("ShaderNodeTexBrick", e={"Vector": g.coords(1.0), "Scale": 1.0, "Mortar Size": 0.004, "Brick Width": 2.4, "Row Height": ancho,
                                       "Color1": (1, 1, 1, 1), "Color2": (0.82, 0.82, 0.82, 1), "Mortar": (0.12, 0.10, 0.08, 1)})
    base = g.mix(1.0, col if col is not None else (0.5, 0.35, 0.2), tinte, 'MULTIPLY')
    base = g.mix(1.0, base, lad.outputs["Color"], 'MULTIPLY')
    b = g.n("ShaderNodeBsdfPrincipled", e={"Base Color": base, "Roughness": rug})
    g.l(g.relieve(g.math('MULTIPLY', lad.outputs["Fac"], -1.0), 0.5, 0.01), b.inputs["Normal"])
    g.l(b.outputs[0], sal.inputs["Surface"])
    return m


RECETAS = {
    # Arquitectura
    "estuco": lambda: _pbr("estuco", tex="T_Estuco", escala=2.0, tinte=(0.93, 0.91, 0.87), rug=0.75, relieve=0.12, tex_mezcla=0.35),
    "estuco_arena": lambda: _pbr("estuco_arena", tex="T_Estuco", escala=2.0, tinte=(0.80, 0.72, 0.60), rug=0.8, relieve=0.15, tex_mezcla=0.4),
    "concreto": lambda: _pbr("concreto", color=(0.55, 0.54, 0.52), rug=0.8, ruido_color=0.5, ruido_escala=1.5),
    "piedra_muro": lambda: _pbr("piedra_muro", tex="T_Piedra", escala=1.8, tinte=(0.95, 0.88, 0.78), rug=0.85, relieve=0.8),
    "roca_obj": lambda: _pbr("roca_obj", tex="T_RocaVolcanica", escala=3.0, tinte=(0.75, 0.72, 0.70), rug=0.9, relieve=1.0),
    "travertino": lambda: _piso_piedra("travertino", (0.80, 0.74, 0.64), (0.74, 0.67, 0.57)),
    "caliza": lambda: _piso_piedra("caliza", (0.86, 0.83, 0.77), (0.80, 0.77, 0.71), losa=0.6),
    "piedra_camino": lambda: _piso_piedra("piedra_camino", (0.66, 0.61, 0.54), (0.58, 0.54, 0.48), losa=0.5, junta=0.012, rug=0.7),
    "marmol": lambda: _pbr("marmol", color=(0.90, 0.89, 0.86), rug=0.12, ruido_color=0.25, ruido_escala=1.2),
    "teca": lambda: _pbr("teca", tex="T_Madera", escala=1.4, tinte=(0.78, 0.55, 0.34), rug=0.5, relieve=0.25),
    "madera_oscura": lambda: _pbr("madera_oscura", tex="T_Madera", escala=1.4, tinte=(0.30, 0.19, 0.12), rug=0.45, relieve=0.25),
    "madera_clara": lambda: _pbr("madera_clara", tex="T_Madera", escala=1.4, tinte=(0.92, 0.78, 0.58), rug=0.5, relieve=0.2),
    "deck": lambda: _duela("deck", (0.80, 0.60, 0.42)),
    "duela": lambda: _duela("duela", (0.95, 0.78, 0.58), ancho=0.18, rug=0.3),
    "vidrio": lambda: _vidrio(),
    "vidrio_baranda": lambda: _vidrio("vidrio_baranda", (0.90, 0.97, 0.97)),
    "paja": _paja,
    "mosaico": _mosaico,
    "agua_alberca": _agua_alberca,
    "acero": lambda: _pbr("acero", color=(0.78, 0.78, 0.78), rug=0.25, metal=1.0),
    "bronce": lambda: _pbr("bronce", color=(0.55, 0.38, 0.20), rug=0.3, metal=1.0),
    "negro": lambda: _pbr("negro", color=(0.03, 0.03, 0.03), rug=0.4),
    "asfalto": lambda: _pbr("asfalto", color=(0.10, 0.10, 0.11), rug=0.9, ruido_color=0.6, ruido_escala=4.0),
    "blanco_pintura": lambda: _pbr("blanco_pintura", color=(0.92, 0.92, 0.90), rug=0.35),
    "casco": lambda: _pbr("casco", color=(0.95, 0.95, 0.95), rug=0.12, capa=0.6),
    "casco_azul": lambda: _pbr("casco_azul", color=(0.03, 0.07, 0.16), rug=0.12, capa=0.6),
    "ceramica": lambda: _pbr("ceramica", color=(0.95, 0.95, 0.94), rug=0.06, capa=0.4),
    "barro": lambda: _pbr("barro", color=(0.55, 0.30, 0.18), rug=0.8, ruido_color=0.4, ruido_escala=5.0),
    # Telas
    "tela_blanca": lambda: _tela("tela_blanca", (0.90, 0.89, 0.86)),
    "tela_arena": lambda: _tela("tela_arena", (0.72, 0.63, 0.50)),
    "tela_turquesa": lambda: _tela("tela_turquesa", (0.10, 0.50, 0.55)),
    "tela_coral": lambda: _tela("tela_coral", (0.80, 0.33, 0.24)),
    "tela_gris": lambda: _tela("tela_gris", (0.36, 0.37, 0.38)),
    "lino": lambda: _tela("lino", (0.83, 0.79, 0.71)),
    "cuerda": lambda: _pbr("cuerda", color=(0.70, 0.60, 0.44), rug=0.9, ruido_color=0.5, ruido_escala=40.0),
    # Naturaleza
    "tronco_palma": lambda: _tronco(),
    "hoja_palma": lambda: _hoja("hoja_palma", (0.10, 0.26, 0.04), (0.22, 0.40, 0.07), trans=0.30),
    "hoja_palma_seca": lambda: _hoja("hoja_palma_seca", (0.36, 0.33, 0.10), (0.48, 0.38, 0.16), trans=0.2),
    "hoja": lambda: _hoja("hoja", (0.06, 0.20, 0.035), (0.16, 0.34, 0.06)),
    "hoja_clara": lambda: _hoja("hoja_clara", (0.16, 0.34, 0.05), (0.33, 0.50, 0.10), trans=0.4),
    "hoja_oscura": lambda: _hoja("hoja_oscura", (0.035, 0.12, 0.03), (0.08, 0.22, 0.05), trans=0.25),
    "selva_a": lambda: _hoja("selva_a", (0.045, 0.15, 0.03), (0.13, 0.30, 0.055), rug=0.6, trans=0.2, escala=0.25),
    "selva_b": lambda: _hoja("selva_b", (0.06, 0.19, 0.04), (0.20, 0.36, 0.07), rug=0.6, trans=0.2, escala=0.25),
    "flor_buganvilia": lambda: _hoja("flor_buganvilia", (0.62, 0.03, 0.30), (0.85, 0.08, 0.45), trans=0.45, rug=0.6),
    "flor_blanca": lambda: _hoja("flor_blanca", (0.90, 0.88, 0.80), (0.95, 0.93, 0.80), trans=0.4, rug=0.6),
    "flor_roja": lambda: _hoja("flor_roja", (0.70, 0.03, 0.03), (0.90, 0.12, 0.06), trans=0.4, rug=0.6),
    "flor_naranja": lambda: _hoja("flor_naranja", (0.90, 0.30, 0.03), (0.95, 0.50, 0.05), trans=0.4, rug=0.6),
    "corteza": lambda: _pbr("corteza", color=(0.20, 0.15, 0.11), rug=0.9, ruido_color=0.7, ruido_escala=6.0, relieve=1.0),
    "coco": lambda: _pbr("coco", color=(0.30, 0.34, 0.10), rug=0.6),
    # Luz
    "luz_calida": lambda: _emision("luz_calida", (1.0, 0.62, 0.30), 12.0),
    "luz_vela": lambda: _emision("luz_vela", (1.0, 0.50, 0.16), 40.0),
    "luz_alberca": lambda: _emision("luz_alberca", (0.35, 0.90, 1.0), 6.0),
    "luz_pista": lambda: _emision("luz_pista", (1.0, 0.95, 0.80), 30.0),
    "pantalla": lambda: _pbr("pantalla", color=(0.95, 0.88, 0.72), rug=0.8),
}


def _tronco():
    m, g, sal = _nuevo("tronco_palma")
    vec = g.coords((1.0, 1.0, 9.0))
    anillos = g.n("ShaderNodeTexWave", e={"Vector": g.coords(1.0), "Scale": 2.6, "Distortion": 1.5, "Detail": 2.0})
    anillos.wave_type = 'BANDS'
    anillos.bands_direction = 'Z'
    r = g.ruido(vec, 9.0, 5.0, 0.7)
    col = g.mix(r, (0.30, 0.25, 0.20), (0.52, 0.46, 0.38))
    col = g.mix(g.math('MULTIPLY', anillos.outputs["Fac"], 0.35), col, (0.20, 0.16, 0.13))
    b = g.n("ShaderNodeBsdfPrincipled", e={"Base Color": col, "Roughness": 0.9})
    alt = g.math('ADD', g.math('MULTIPLY', anillos.outputs["Fac"], 0.6), g.math('MULTIPLY', r, 0.5))
    g.l(g.relieve(alt, 0.8, 0.03), b.inputs["Normal"])
    g.l(b.outputs[0], sal.inputs["Surface"])
    return m


def M(nombre):
    if nombre not in _cache:
        if nombre in bpy.data.materials:
            _cache[nombre] = bpy.data.materials[nombre]
        else:
            _cache[nombre] = RECETAS[nombre]()
    return _cache[nombre]


def registra(nombre, mat):
    _cache[nombre] = mat
    return mat
