# RLR · Isla La Encantada — Ricardo López Reyero
# El mundo físico: terreno (malla de 4 m con máscaras por vértice), mar teñido por profundidad real
# con espuma en la orilla, lago del cráter y cielo físico (día, atardecer y noche) con nubes.
import math

import bpy
import numpy as np

import geo
from base import coleccion, malla_np, objeto
from materiales import G, _nuevo, registra

_RLR = "Ricardo López Reyero"


# ── Terreno ─────────────────────────────────────────────────────────────────────────────────
def material_terreno():
    m, g, sal = _nuevo("terreno")
    msk = g.n("ShaderNodeVertexColor", layer_name="mask")
    sep = g.n("ShaderNodeSeparateColor", e={"Color": msk.outputs["Color"]})
    arena_w, roca_w, jardin_w = sep.outputs[0], sep.outputs[1], sep.outputs[2]
    pos = g.n("ShaderNodeNewGeometry").outputs["Position"]
    z = g.n("ShaderNodeSeparateXYZ", e={"Vector": pos}).outputs["Z"]
    grande = g.ruido(g.coords(1.0), 0.012, 5.0, 0.6)
    medio = g.ruido(g.coords(1.0), 0.09, 5.0, 0.6)
    fino = g.ruido(g.coords(1.0), 1.3, 6.0, 0.65)

    # Arena blanca de coral, mojada junto al agua; fondo con manchones de arrecife y pasto marino
    t_ar = g.tex("T_Arena_Color.jpg", g.coords(1.0 / 3.1))
    ar = g.mix(0.62, t_ar, (0.90, 0.84, 0.72))
    ar = g.mix(g.math('MULTIPLY', grande, 0.25), ar, (0.80, 0.72, 0.58))
    mojada = g.math('MULTIPLY', g.rampa(z, [(0.0, (1, 1, 1)), (1.0, (0, 0, 0))]), 1.0)
    mojada = g.n("ShaderNodeMapRange", e={"Value": z, "From Min": 0.05, "From Max": 0.75, "To Min": 1.0, "To Max": 0.0}).outputs[0]
    ar = g.mix(g.math('MULTIPLY', mojada, 0.45), ar, (0.52, 0.44, 0.33))
    arrecife = g.n("ShaderNodeMapRange", e={"Value": g.ruido(g.coords(1.0), 0.022, 6.0, 0.62, 0.8), "From Min": 0.55, "From Max": 0.66, "To Min": 0.0, "To Max": 1.0}).outputs[0]
    hondo = g.n("ShaderNodeMapRange", e={"Value": z, "From Min": -1.4, "From Max": -2.6, "To Min": 0.0, "To Max": 1.0}).outputs[0]
    col_arrecife = g.mix(fino, (0.05, 0.10, 0.07), (0.16, 0.20, 0.10))
    ar = g.mix(g.math('MULTIPLY', arrecife, hondo), ar, col_arrecife)

    # Césped de resort y suelo de selva
    t_pa = g.tex("T_Pasto_Color.jpg", g.coords(1.0 / 4.3))
    cesped = g.mix(1.0, t_pa, (0.50, 0.95, 0.38), 'MULTIPLY')
    cesped = g.mix(g.math('MULTIPLY', medio, 0.5), cesped, (0.10, 0.26, 0.05))
    suelo = g.mix(medio, (0.05, 0.12, 0.03), (0.13, 0.20, 0.07))
    suelo = g.mix(g.math('MULTIPLY', fino, 0.4), suelo, (0.16, 0.13, 0.08))

    # Roca: gris clara en costa, volcánica oscura en la cumbre
    t_ro = g.tex("T_Roca_Color.jpg", g.coords(1.0 / 9.0))
    t_vo = g.tex("T_RocaVolcanica_Color.jpg", g.coords(1.0 / 7.0))
    alto = g.n("ShaderNodeMapRange", e={"Value": z, "From Min": 120.0, "From Max": 300.0, "To Min": 0.0, "To Max": 1.0}).outputs[0]
    roca = g.mix(alto, g.mix(1.0, t_ro, (0.85, 0.78, 0.70), 'MULTIPLY'), g.mix(1.0, t_vo, (0.62, 0.52, 0.46), 'MULTIPLY'))
    roca = g.mix(g.math('MULTIPLY', grande, 0.4), roca, (0.20, 0.17, 0.15))

    col = g.mix(jardin_w, suelo, cesped)
    col = g.mix(roca_w, col, roca)
    col = g.mix(arena_w, col, ar)

    b = g.n("ShaderNodeBsdfPrincipled", e={"Base Color": col})
    rug = g.math('SUBTRACT', 0.92, g.math('MULTIPLY', g.math('MULTIPLY', mojada, arena_w), 0.55))
    g.l(rug, b.inputs["Roughness"])
    # Relieve: grano fino + ondulación de arena + fracturas de roca
    bw = g.n("ShaderNodeRGBToBW", e={"Color": col}).outputs[0]
    ondas = g.n("ShaderNodeTexWave", e={"Vector": g.coords(1.0), "Scale": 1.3, "Distortion": 3.0, "Detail": 2.0}).outputs["Fac"]
    alt = g.math('ADD', g.math('MULTIPLY', bw, 0.6), g.math('MULTIPLY', fino, 0.25))
    alt = g.math('ADD', alt, g.math('MULTIPLY', g.math('MULTIPLY', ondas, arena_w), 0.05))
    alt = g.math('ADD', alt, g.math('MULTIPLY', g.math('MULTIPLY', medio, roca_w), 2.0))
    g.l(g.relieve(alt, 0.55, 0.25), b.inputs["Normal"])
    g.l(b.outputs[0], sal.inputs["Surface"])
    return registra("terreno", m)


def terreno(T, col):
    k = T.k
    co = np.stack([T.E.ravel(), T.N.ravel(), T.H.ravel()], axis=1)
    i = np.arange(k * k).reshape(k, k)
    caras = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], axis=-1).reshape(-1, 4)
    me = malla_np("Terreno", co, caras4=caras)
    mk = T.mascaras()
    rgba = np.stack([mk["arena"], mk["roca"], mk["jardin"], np.ones_like(mk["arena"])], axis=-1).reshape(-1, 4).astype(np.float32)
    ca = me.color_attributes.new("mask", 'FLOAT_COLOR', 'POINT')
    ca.data.foreach_set("color", rgba.ravel())
    me.materials.append(material_terreno())
    return objeto("Terreno", me, col), mk


# ── Mar ─────────────────────────────────────────────────────────────────────────────────────
def imagen_profundidad(T, ruta):
    k = T.k
    im = bpy.data.images.new("profundidad", k, k, float_buffer=True, is_data=True)
    prof = np.maximum(-T.H, -3.0).astype(np.float32)
    px = np.zeros((k, k, 4), dtype=np.float32)
    px[..., 0] = prof
    px[..., 3] = 1.0
    im.pixels.foreach_set(px.ravel())
    im.filepath_raw = ruta
    im.file_format = 'OPEN_EXR'
    im.save()
    return im


def material_mar(im):
    m, g, sal = _nuevo("mar")
    ancho = 2 * geo.MEDIA + geo.PASO
    tc = g.n("ShaderNodeTexCoord")
    mp = g.n("ShaderNodeMapping", e={"Vector": tc.outputs["Object"], "Location": (0.5, 0.5, 0), "Scale": (1 / ancho, 1 / ancho, 1)})
    ti = g.n("ShaderNodeTexImage", image=im, extension='EXTEND', interpolation='Linear', e={"Vector": mp.outputs[0]})
    D = g.math('MAXIMUM', ti.outputs["Color"], 0.0)

    vec = g.coords(1.0)
    o_g = g.ruido(g.coords((0.030, 0.018, 0.03), rot=(0, 0, 0.5)), 1.0, 3.0, 0.5, 0.6)
    o_m = g.ruido(g.coords((0.22, 0.14, 0.2), rot=(0, 0, 0.9)), 1.0, 3.0, 0.55, 0.5)
    o_c = g.ruido(g.coords(1.0), 1.7, 3.0, 0.6, 0.3)
    calma = g.n("ShaderNodeMapRange", e={"Value": D, "From Min": 0.0, "From Max": 6.0, "To Min": 0.25, "To Max": 1.0}).outputs[0]
    alt = g.math('ADD', g.math('MULTIPLY', o_g, 0.55), g.math('ADD', g.math('MULTIPLY', o_m, 0.16), g.math('MULTIPLY', o_c, 0.035)))
    alt = g.math('MULTIPLY', alt, calma)
    nor = g.relieve(alt, 1.0, 1.0)

    # Cuerpo del agua: absorción real por canal (el rojo se pierde primero) + dispersión azul al hondo
    def beer(k):
        return g.math('POWER', 2.71828, g.math('MULTIPLY', D, -k))
    tinte = g.n("ShaderNodeCombineColor", e={0: beer(0.42), 1: beer(0.075), 2: beer(0.055)}).outputs[0]
    tr = g.n("ShaderNodeBsdfTransparent", e={"Color": tinte}).outputs[0]
    turbio = g.math('SUBTRACT', 1.0, beer(0.16))
    disp_col = g.mix(g.n("ShaderNodeMapRange", e={"Value": D, "From Min": 2.0, "From Max": 22.0}).outputs[0], (0.03, 0.42, 0.46), (0.004, 0.045, 0.14))
    df = g.n("ShaderNodeBsdfDiffuse", e={"Color": disp_col, "Normal": nor}).outputs[0]
    cuerpo = g.n("ShaderNodeMixShader", e={0: g.math('MULTIPLY', turbio, 0.9), 1: tr, 2: df}).outputs[0]

    # Reflejo del cielo (Fresnel)
    fr = g.n("ShaderNodeFresnel", e={"IOR": 1.333, "Normal": nor}).outputs[0]
    gl = g.n("ShaderNodeBsdfGlossy", e={"Roughness": 0.045, "Color": (1, 1, 1, 1), "Normal": nor}).outputs[0]
    agua = g.n("ShaderNodeMixShader", e={0: g.math('ADD', fr, 0.01, clamp=True), 1: cuerpo, 2: gl}).outputs[0]

    # Espuma: lavado en la orilla + líneas de rompiente
    n_esp = g.ruido(vec, 1.1, 5.0, 0.7, 0.8)
    n_baja = g.ruido(vec, 0.06, 2.0)
    lav = g.n("ShaderNodeMapRange", e={"Value": D, "From Min": 0.02, "From Max": 0.38, "To Min": 1.0, "To Max": 0.0}).outputs[0]
    lav = g.math('MULTIPLY', lav, g.n("ShaderNodeMapRange", e={"Value": n_esp, "From Min": 0.38, "From Max": 0.60}).outputs[0])
    fase = g.math('MULTIPLY', g.math('ADD', D, g.math('MULTIPLY', n_baja, 0.9)), 7.0)
    banda = g.n("ShaderNodeMapRange", e={"Value": g.math('SINE', fase), "From Min": 0.90, "From Max": 1.0}).outputs[0]
    zona = g.math('MULTIPLY', g.n("ShaderNodeMapRange", e={"Value": D, "From Min": 0.3, "From Max": 0.6}).outputs[0],
                  g.n("ShaderNodeMapRange", e={"Value": D, "From Min": 1.7, "From Max": 0.9}).outputs[0])
    banda = g.math('MULTIPLY', g.math('MULTIPLY', banda, zona), g.n("ShaderNodeMapRange", e={"Value": n_esp, "From Min": 0.35, "From Max": 0.6}).outputs[0])
    espuma = g.math('MAXIMUM', lav, g.math('MULTIPLY', banda, 0.85))
    esp = g.n("ShaderNodeBsdfDiffuse", e={"Color": (0.93, 0.95, 0.95, 1)}).outputs[0]
    fin = g.n("ShaderNodeMixShader", e={0: espuma, 1: agua, 2: esp}).outputs[0]
    g.l(fin, sal.inputs["Surface"])
    return registra("mar", m)


def mar(T, col, ruta_prof):
    im = imagen_profundidad(T, ruta_prof)
    L = 90000.0
    co = np.array([[-L, -L, 0], [L, -L, 0], [L, L, 0], [-L, L, 0]], dtype=np.float32)
    me = malla_np("Mar", co, caras4=np.array([[0, 1, 2, 3]]), suave=False)
    me.materials.append(material_mar(im))
    ob = objeto("Mar", me, col)
    # Fondo lejano (fuera de la retícula) para que el horizonte no quede hueco
    me2 = malla_np("FondoLejano", co * np.array([1, 1, 0]) + np.array([0, 0, -45.0]), caras4=np.array([[0, 1, 2, 3]]), suave=False)
    from materiales import M
    me2.materials.append(M("negro"))
    objeto("FondoLejano", me2, col)
    return ob


def lago_crater(T, col):
    """Lago turquesa en el fondo del cráter."""
    m, g, sal = _nuevo("lago")
    nor = g.relieve(g.ruido(g.coords(1.0), 0.8, 3.0), 0.15, 0.2)
    b = g.n("ShaderNodeBsdfPrincipled", e={"Base Color": (0.02, 0.30, 0.28, 1), "Roughness": 0.03, "Normal": nor})
    g.l(b.outputs[0], sal.inputs["Surface"])
    registra("lago", m)
    ang = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    z = 306.5
    co = np.stack([geo.VOLCAN[0] + 75 * np.cos(ang), geo.VOLCAN[1] + 75 * np.sin(ang), np.full_like(ang, z)], axis=1)
    co = np.vstack([co, [[geo.VOLCAN[0], geo.VOLCAN[1], z]]])
    caras = np.array([[i, (i + 1) % 48, 48] for i in range(48)])
    me = malla_np("LagoCrater", co, caras3=caras, suave=False)
    me.materials.append(m)
    return objeto("LagoCrater", me, col)


# ── Cielo y hora del día ────────────────────────────────────────────────────────────────────
HORAS = {
    #            elevación, azimut (θ mapa), exposición, intensidad sol, nubes (cobertura), luces
    "dia":       dict(elev=52.0, az=212.0, exp=-0.15, sol=1.0, nubes=0.34, luces=0.0, fondo=1.0),
    "tarde":     dict(elev=24.0, az=248.0, exp=0.25, sol=1.0, nubes=0.38, luces=0.25, fondo=1.0),
    "atardecer": dict(elev=4.2, az=252.0, exp=1.9, sol=1.0, nubes=0.46, luces=1.0, fondo=1.0),
    "noche":     dict(elev=-30.0, az=252.0, exp=4.6, sol=0.0, nubes=0.3, luces=1.0, fondo=0.0),
}


def cielo(cuando="dia", **ajustes):
    """Configura mundo, sol, exposición y luces para la hora dada."""
    cfg = dict(HORAS[cuando])
    cfg.update(ajustes)
    sc = bpy.context.scene
    w = sc.world or bpy.data.worlds.new("Cielo")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    g = G(nt)
    sal = g.n("ShaderNodeOutputWorld")
    tc = g.n("ShaderNodeTexCoord")
    d = tc.outputs["Generated"]
    sx = g.n("ShaderNodeSeparateXYZ", e={"Vector": d})
    noche = cuando == "noche"
    az = math.radians(cfg["az"])
    sol_dir = (math.sin(az) * math.cos(math.radians(cfg["elev"])), math.cos(az) * math.cos(math.radians(cfg["elev"])), math.sin(math.radians(cfg["elev"])))

    if not noche:
        sky = g.n("ShaderNodeTexSky")
        sky.sky_type = 'MULTIPLE_SCATTERING'
        sky.sun_disc = True
        sky.sun_elevation = math.radians(cfg["elev"])
        sky.sun_rotation = az
        sky.sun_size = math.radians(1.2 if cfg["elev"] > 15 else 2.4)
        sky.sun_intensity = cfg["sol"]
        sky.altitude = 5.0
        sky.air_density = 1.0
        sky.aerosol_density = 1.6 if cfg["elev"] < 15 else 1.0
        sky.ozone_density = 1.0
        base = sky.outputs[0]
        # Sin disco, para colorear las nubes con el tono del cielo sin quemarlas
        sky2 = g.n("ShaderNodeTexSky")
        for a in ("sky_type", "sun_elevation", "sun_rotation", "altitude", "air_density", "aerosol_density", "ozone_density"):
            setattr(sky2, a, getattr(sky, a))
        sky2.sun_disc = False
        suave_cielo = sky2.outputs[0]
    else:
        # Noche: azul profundo con degradado al horizonte + estrellas + Vía Láctea tenue
        grad = g.n("ShaderNodeMapRange", e={"Value": sx.outputs["Z"], "From Min": -0.05, "From Max": 0.6}).outputs[0]
        base_c = g.mix(grad, (0.010, 0.016, 0.034), (0.0025, 0.0045, 0.012))
        vor = g.n("ShaderNodeTexVoronoi", e={"Vector": d, "Scale": 260.0})
        vor.feature = 'F1'
        est = g.n("ShaderNodeMapRange", e={"Value": vor.outputs["Distance"], "From Min": 0.035, "From Max": 0.0, "To Min": 0.0, "To Max": 1.0}).outputs[0]
        brillo = g.math('POWER', g.n("ShaderNodeSeparateColor", e={"Color": vor.outputs["Color"]}).outputs[0], 6.0)
        via = g.ruido(g.n("ShaderNodeMapping", e={"Vector": d, "Rotation": (0.9, 0.3, 0.2), "Scale": (1.0, 5.0, 1.0)}).outputs[0], 2.2, 6.0, 0.6)
        via = g.n("ShaderNodeMapRange", e={"Value": via, "From Min": 0.55, "From Max": 0.8}).outputs[0]
        est = g.math('MULTIPLY', g.math('MULTIPLY', est, g.math('ADD', brillo, g.math('MULTIPLY', via, 0.25))), 0.9)
        base = g.mix(1.0, g.mix(g.math('MULTIPLY', via, 0.5), base_c, (0.012, 0.014, 0.024)), g.n("ShaderNodeCombineColor", e={0: est, 1: est, 2: est}).outputs[0], 'ADD')
        suave_cielo = base_c

    # Nubes: ruido proyectado en un plano alto, iluminadas hacia el sol
    zc = g.math('MAXIMUM', sx.outputs["Z"], 0.03)
    u = g.math('DIVIDE', sx.outputs["X"], zc)
    v = g.math('DIVIDE', sx.outputs["Y"], zc)
    uv = g.n("ShaderNodeCombineXYZ", e={"X": u, "Y": v, "Z": 3.7}).outputs[0]
    uv2 = g.n("ShaderNodeVectorMath", operation='ADD', e={0: uv, 1: (sol_dir[0] * 0.22, sol_dir[1] * 0.22, 0)}).outputs[0]
    dens = g.ruido(uv, 0.55, 9.0, 0.56, 0.35)
    dens2 = g.ruido(uv2, 0.55, 9.0, 0.56, 0.35)
    c0 = 1.0 - cfg["nubes"]
    cob = g.n("ShaderNodeMapRange", e={"Value": dens, "From Min": c0 - 0.02, "From Max": c0 + 0.14}).outputs[0]
    cob = g.math('MULTIPLY', cob, g.n("ShaderNodeMapRange", e={"Value": sx.outputs["Z"], "From Min": 0.035, "From Max": 0.16}).outputs[0])
    sombra = g.n("ShaderNodeMapRange", e={"Value": g.math('SUBTRACT', dens, dens2), "From Min": -0.06, "From Max": 0.10}).outputs[0]
    if noche:
        c_luz, c_som = (0.030, 0.036, 0.055), (0.006, 0.008, 0.014)
    elif cfg["elev"] < 12:
        c_luz, c_som = (9.0, 3.6, 1.5), (0.55, 0.42, 0.62)
    elif cfg["elev"] < 35:
        c_luz, c_som = (9.0, 7.6, 5.8), (1.6, 1.8, 2.4)
    else:
        c_luz, c_som = (9.5, 9.5, 9.5), (2.4, 2.9, 3.8)
    nube = g.mix(sombra, c_som, c_luz)
    if not noche:
        nube = g.mix(0.35, nube, g.mix(1.0, suave_cielo, (2.2, 2.2, 2.2), 'MULTIPLY'))
    final = g.mix(g.math('MULTIPLY', cob, 0.93), base, nube)
    bg = g.n("ShaderNodeBackground", e={"Color": final, "Strength": 0.22 if not noche else 1.0})
    g.l(bg.outputs[0], sal.inputs["Surface"])

    # Luna (noche): luz azulada tenue desde el suroeste
    luna = bpy.data.objects.get("Luna")
    if luna is None:
        ld = bpy.data.lights.new("Luna", 'SUN')
        luna = bpy.data.objects.new("Luna", ld)
        sc.collection.objects.link(luna)
    luna.data.color = (0.62, 0.74, 1.0)
    luna.data.angle = math.radians(1.5)
    luna.data.energy = 0.012 if noche else 0.0
    luna.hide_render = not noche
    luna.rotation_euler = (math.radians(52), 0, math.radians(-150))

    sc.view_settings.exposure = cfg["exp"]
    luces(cfg["luces"])
    return cfg


def luces(nivel):
    """Enciende (1) o apaga (0) las luces cálidas: materiales con 'luz_base' y lámparas con 'luz_base'."""
    for m in bpy.data.materials:
        if "luz_base" in m and m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == 'EMISSION':
                    n.inputs["Strength"].default_value = m["luz_base"] * nivel
    for l in bpy.data.lights:
        if "luz_base" in l:
            l.energy = l["luz_base"] * nivel
