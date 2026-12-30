# RLR · Isla La Encantada — Ricardo López Reyero
# Familia MESA, segunda parte: servicio de sala, botellas (etiquetas INVENTADAS), utensilios de bar
# y la cocina a la vista. Todo a medida real, en metros, con la base en z = 0 y el frente hacia +Y.
import math

import numpy as np

import lib
from familias.mesa import ATLAS, IMP, _asa, _cristal, _cuenco, _hielos, _liquido, _llama, _pespunte, _plato, _rueda, _vaso
from familias.mesa_formas import _pasa, con_matiz, arenilla, canuto, cuantos, estrias, anillos, forja, gira, gotas, lados, mango, martillado, pano_doblado, perfil, por_curva, radio_en, retoca, rotulo, tela, torno, vuelta
from lib import PI, circulo, mezcla, objeto, rect_redondo

_RLR = "Ricardo López Reyero"


# ── Botellas ────────────────────────────────────────────────────────────────────────────────────────────
# Perfil de cada forma: (radio como fracción del radio mayor, altura como fracción del alto del vidrio); un 1 al final marca arista.
FORMAS = {
    "bordelesa": [(0.86, 0, 1), (0.97, 0.006), (1, 0.022, 1), (1, 0.58, 1), (0.975, 0.625), (0.86, 0.675), (0.62, 0.720), (0.44, 0.758), (0.385, 0.80), (0.365, 0.88), (0.36, 0.965, 1), (0.40, 0.968), (0.40, 0.985), (0.37, 1)],
    "borgona": [(0.86, 0, 1), (0.97, 0.006), (1, 0.022, 1), (1, 0.40, 1), (0.95, 0.48), (0.80, 0.575), (0.60, 0.67), (0.45, 0.76), (0.38, 0.85), (0.36, 0.95, 1), (0.42, 0.953), (0.42, 0.972), (0.37, 0.976), (0.36, 1)],
    "champana": [(0.84, 0, 1), (0.97, 0.007), (1, 0.026, 1), (1, 0.38, 1), (0.96, 0.46), (0.82, 0.56), (0.62, 0.66), (0.46, 0.75), (0.38, 0.84), (0.345, 0.93, 1), (0.43, 0.935), (0.43, 0.955), (0.36, 0.96), (0.36, 1)],
    "tequila": [(0.90, 0, 1), (0.98, 0.006), (1, 0.022, 1), (1, 0.555, 1), (0.985, 0.59), (0.90, 0.625), (0.62, 0.660), (0.40, 0.695), (0.335, 0.74), (0.32, 0.86), (0.32, 0.93, 1), (0.42, 0.935), (0.43, 0.985), (0.40, 1)],
    "mezcal": [(0.90, 0, 1), (0.98, 0.007), (1, 0.026, 1), (1, 0.50, 1), (0.97, 0.555), (0.84, 0.615), (0.60, 0.665), (0.45, 0.715), (0.40, 0.77), (0.385, 0.90, 1), (0.47, 0.905), (0.48, 0.985), (0.45, 1)],
    "whisky": [(0.92, 0, 1), (0.99, 0.006), (1, 0.020, 1), (1, 0.61, 1), (0.985, 0.645), (0.88, 0.685), (0.58, 0.720), (0.38, 0.76), (0.335, 0.80), (0.32, 0.92), (0.32, 1)],
    "ron": [(0.90, 0, 1), (0.98, 0.007), (1, 0.024), (0.965, 0.18), (0.955, 0.32), (0.985, 0.47), (0.97, 0.575), (0.80, 0.655), (0.50, 0.725), (0.355, 0.785), (0.315, 0.85), (0.31, 1)],
    "ginebra": [(0.92, 0, 1), (0.99, 0.006), (1, 0.020, 1), (1, 0.72, 1), (0.975, 0.755), (0.80, 0.795), (0.48, 0.825), (0.36, 0.86), (0.335, 0.90), (0.335, 1)],
    "licor": [(0.66, 0, 1), (0.80, 0.008), (0.93, 0.055), (1, 0.16), (0.985, 0.27), (0.90, 0.38), (0.72, 0.48), (0.50, 0.565), (0.36, 0.64), (0.31, 0.72), (0.30, 0.90, 1), (0.37, 0.905), (0.37, 0.96), (0.33, 1)],
    "cerveza": [(0.88, 0, 1), (0.98, 0.008), (1, 0.028, 1), (1, 0.44, 1), (0.97, 0.505), (0.80, 0.585), (0.58, 0.68), (0.46, 0.78), (0.41, 0.90), (0.40, 0.945, 1), (0.46, 0.95), (0.46, 0.985), (0.42, 1)],
    "gotero": [(0.90, 0, 1), (0.99, 0.010), (1, 0.035, 1), (1, 0.55, 1), (0.95, 0.605), (0.72, 0.665), (0.48, 0.715), (0.41, 0.77), (0.40, 1)],
}
ESTANO = {"champana": 0.66}                                    # hasta dónde baja la cápsula (la del espumoso cubre el alambre)


def _estano(P, N):
    """El papel de estaño del espumoso: plieguitos verticales, apretados al cuello, y el reflejo quebrado."""
    a = np.arctan2(P[:, 1], P[:, 0])
    w = 0.30 * np.sin(11 * a + 1.4 * np.sin(P[:, 2] * 95)) + 0.16 * np.sin(7 * a - P[:, 2] * 140)
    N = N + w[:, None] * np.column_stack([-np.sin(a), np.cos(a), 0.35 * np.cos(5 * a)])
    return P, N / np.linalg.norm(N, axis=1, keepdims=True)


def _botella(o, alto, d, forma, vidrio, et=None, tapa=("rosca", "negro"), liquido=None, nivel=0.86, et_z=(0.14, 0.52), et_ancho=120, seg=11):
    """Botella de `alto` total. `vidrio` = color del vidrio; con `liquido` el vidrio es claro y se ve el líquido hasta
    `nivel`. `tapa` = (rosca | corona | capsula | corcho, color). `et` = celda del atlas con su etiqueta."""
    tipo, ctapa = tapa
    hv = alto - {"corcho": 0.024, "corona": 0.003, "rosca": 0.004, "capsula": 0.002}[tipo]
    R, nf = d / 2, 44
    n = lados(o, seg, nf)
    pf = perfil(o, [(R * p[0], hv * p[1]) + tuple(p[2:]) for p in FORMAS[forma]], 0.00022, 0.0019)
    if liquido is not None:                                    # la raya del líquido va limpia: dos puntos a la misma altura
        zn = hv * min(nivel, 0.74 if forma in ("licor", "mezcal", "tequila") else nivel)
        rz = _radio(pf, zn)
        k = next(i for i, p in enumerate(pf) if p[1] > zn)
        cl, cv = lib.color(liquido), lib.color("botella_clara")
        if o.fino:                                             # el menisco se ve más oscuro, y el fondo de vidrio grueso guarda un poco de verde
            pf = pf[:k] + [(_radio(pf, zn - 0.0022), zn - 0.0022), (_radio(pf, zn - 0.0018), zn - 0.0018), (rz, zn), (rz, zn + 0.0004)] + pf[k:]
            cm, cf = mezcla(liquido, "#1a0c04", 0.30), mezcla(liquido, "#7fa59a", 0.45)
            o.revolucion(pf, "vidrio_color", n, lambda P: np.where(P[:, 2:3] <= 0.004, cf, np.where(P[:, 2:3] <= zn - 0.0020, cl, np.where(P[:, 2:3] <= zn + 1e-6, cm, cv))))
            o.revolucion([(rz - 0.0006, zn + 0.0001), (rz - 0.0022, zn - 0.0006), (0, zn - 0.0006)], "vidrio_color", 32 / lib.FINO, [cm, mezcla(liquido, "#ffffff", 0.16), mezcla(liquido, "#ffffff", 0.10)])    # el espejo del líquido
        else:
            pf = pf[:k] + [(rz, zn), (rz, zn + 0.0004)] + pf[k:]
            o.revolucion(pf, "vidrio_color", n, lambda P: np.where(P[:, 2:3] <= zn + 1e-6, cl, cv))
    else:
        o.revolucion(pf, "vidrio_color", n, vidrio)
    rn = max(r for r, z in pf if z > hv * 0.93)
    nt, ntf = 9, 40
    if tipo == "corcho":                                       # tapón de madera torneada sobre su corcho
        o.revolucion([(rn * 0.74, hv - 0.001), (rn * 0.74, hv + 0.003)], "madera_obj", lados(o, 7, 16), "corcho")
        with retoca(o, "madera_obj", veta=True):
            torno(o, [(rn * 0.80, hv + 0.003, 1), (rn * 1.24, hv + 0.0036), (rn * 1.32, hv + 0.006), (rn * 1.32, hv + 0.0185), (rn * 1.20, hv + 0.0225), (rn * 0.9, hv + 0.024, 1), (0, hv + 0.024)], "madera_obj", nt, ntf, ctapa, normal=0.0016)
        if o.fino and et and vidrio != "#1c1c1e":
            _precinto(o, pf, hv, rn)
        elif o.fino:                                           # el ancestral va lacrado: cera roja que escurrió por el cuello
            def chorrea(P, N):
                a = np.arctan2(P[:, 1], P[:, 0]); k = np.clip((hv * 0.93 - P[:, 2]) / (hv * 0.06), 0, 1)
                q = 0.5 + 0.5 * np.sin(5 * a + 1.0) * np.cos(3 * a)
                return P - np.column_stack([0 * a, 0 * a, 0.017 * k * q ** 2]), N
            with retoca(o, "vidrio_color", chorrea):
                o.revolucion([(_radio(pf, z) + 0.0002 + 0.0010 * min(1.0, i / 2), z) for i, z in enumerate(hv * q for q in (0.868, 0.875, 0.89, 0.93, 0.96, 0.985))] + [(rn + 0.0008, hv + 0.0012), (rn * 0.8, hv + 0.0022)], "vidrio_color", n, "#6e1a14")
    elif tipo == "corona":                                     # corcholata: 21 dientes prensados
        def dientes(P, N):
            a = np.arctan2(P[:, 1], P[:, 0])
            k = np.clip((hv - 0.001 - P[:, 2]) / 0.004, 0, 1) * (np.hypot(P[:, 0], P[:, 1]) > rn * 0.8)
            w = np.cos(21 * a)
            return P * np.column_stack([1 + 0.045 * w * k, 1 + 0.045 * w * k, np.ones(len(a))]), N + 0.5 * (k * np.sin(21 * a))[:, None] * np.column_stack([-np.sin(a), np.cos(a), 0 * a])
        with retoca(o, "brillo", dientes if o.fino else None):
            torno(o, [(rn + 0.0026, hv - 0.0055, 1), (rn + 0.0018, hv - 0.002), (rn + 0.0008, hv + 0.0016), (rn * 0.72, hv + 0.0028), (0, hv + 0.003)], "brillo", nt, 63, ctapa, normal=0.0012)
    elif tipo == "capsula":                                    # estaño que envuelve el cuello y copia el anillo de la boca
        z0 = hv * ESTANO.get(forma, 0.815)
        cp = [(r + 0.0006, z) for r, z in pf if z > z0]
        cp = [(_radio(pf, z0) + 0.0006, z0)] + cp
        corona = [(rn * 1.02, hv + 0.0008), (0, hv + 0.002)] if forma != "champana" else [(rn * 1.10, hv - 0.004), (rn * 1.16, hv - 0.0005), (rn * 0.8, hv + 0.002), (0, hv + 0.002)]
        with retoca(o, "satinado", _estano if o.fino and forma == "champana" else None):
            o.revolucion([p for p in cp if p[1] < hv - 0.0045 or forma != "champana"] + corona, "satinado", n, ctapa)
        if o.fino:                                             # el filo de la cápsula y su cordón
            r = _radio(pf, z0)
            o.revolucion([(r + 0.0004, z0 - 0.0006), (r + 0.0011, z0), (r + 0.0006, z0 + 0.0008)], "satinado", n, ctapa)
            z1 = z0 + (0.0065 if forma != "champana" else 0.011)
            for dz, g in ((0, 0.0022), (0.0040, 0.0007)):      # dos hilos impresos cerca del filo
                o.revolucion([(_radio(pf, z1 + dz) + 0.0008, z1 + dz), (_radio(pf, z1 + dz + g) + 0.0008, z1 + dz + g)], "satinado", n, "#c9a24e" if ctapa != "oro" else "#3a2a14")
    else:                                                      # tapa de rosca con su estriado y el anillo de seguridad
        with retoca(o, "satinado", estrias(30, 0.0007, hv - 0.014, hv + 0.0015) if o.fino else None):
            torno(o, ([(rn + 0.0014, hv - 0.024, 1), (rn + 0.0014, hv - 0.0185, 1), (rn + 0.0004, hv - 0.0180, 1), (rn + 0.0004, hv - 0.0170, 1)] if o.fino else [(rn + 0.0015, hv - 0.024, 1)]) + [(rn + 0.0016, hv - 0.0165), (rn + 0.0016, hv + 0.0022, 1), (rn + 0.0004, hv + 0.0038), (0, hv + 0.004)], "satinado", nt, 60, ctapa, normal=0.0012)
    if o.fino and forma == "cerveza":
        gotas(o, pf, hv * 0.05, hv * 0.90, 64, len(et or ""))
    if et:
        rotulo(o, R, seg, nf, hv * et_z[0], hv * et_z[1], 90, et_ancho, IMP, ATLAS.uv("et_" + et), pf=pf)


_radio = radio_en


def _precinto(o, pf, hv, rn):
    """La cinta de garantía: papel tenso que nace en el cuello, salva el aire hasta el tapón, lo monta y baja del otro lado. Papel crema del atlas."""
    z0 = hv * 0.875
    r0, r1 = _radio(pf, z0) + 0.0004, rn * 1.32 + 0.0005
    c = [(r0, z0), (r0, z0 + 0.006)] + [(r0 + (r1 - r0) * t, z0 + 0.006 + (hv + 0.0070 - z0 - 0.006) * t) for t in (0.5, 1.0)]
    c = [(max(r, _radio(pf, z) + 0.0004) if z < hv else r, z) for r, z in c]
    c += [(r1 + 0.0002, hv + 0.0182), (rn * 1.29, hv + 0.0216), (rn * 1.18, hv + 0.0238), (rn * 0.93, hv + 0.0247), (0.0, hv + 0.0247)]
    c += [(-r, z) for r, z in c[-2::-1]]

    def f(u, v):
        r, z = c[int(round(v * (len(c) - 1)))]
        x = (u - 0.5) * 0.0074
        return (x, math.copysign(math.sqrt(max(r * r - x * x, 0.0)), r) if abs(r) > 0.006 else r, z)
    a, b, d, e = ATLAS.uv("cuenta")
    o.rejilla(f, 3, len(c) - 1, IMP, uv=(a + (d - a) * 0.02, b + (e - b) * 0.30, a + (d - a) * 0.07, b + (e - b) * 0.70))


#  id, nombre, forma, alto, diámetro, vidrio, líquido, etiqueta, tapa, dónde, zona de etiqueta
BOTELLAS = [
    ("botella_tequila_blanco", "Tequila blanco «Sal y Luna»", "tequila", 0.30, 0.085, None, "#e9eef0", "tequila_blanco", ("corcho", "olivo"), "contrabarra y mesas de degustación", (0.14, 0.5)),
    ("botella_tequila_reposado", "Tequila reposado «Casa Encantada»", "tequila", 0.30, 0.085, None, "#e3c478", "tequila_reposado", ("corcho", "nogal"), "contrabarra", (0.14, 0.5)),
    ("botella_tequila_anejo", "Tequila añejo «Casa Encantada»", "licor", 0.24, 0.105, None, "#b8742a", "tequila_anejo", ("corcho", "ebano"), "repisa alta de la contrabarra", (0.1, 0.42)),
    ("botella_mezcal", "Mezcal espadín «Volcán Dormido»", "mezcal", 0.25, 0.09, None, "#eef0ea", "mezcal", ("corcho", "corcho"), "contrabarra y mezcalería", (0.12, 0.46)),
    ("botella_mezcal_ancestral", "Mezcal ancestral «Humo Viejo» en barro negro", "mezcal", 0.23, 0.095, "#1c1c1e", None, "mezcal_ancestral", ("corcho", "corcho"), "repisa alta de la contrabarra", (0.14, 0.46)),
    ("botella_whisky", "Whisky «Cráter Doce»", "whisky", 0.27, 0.09, None, "whisky", "whisky", ("rosca", "negro"), "contrabarra", (0.12, 0.52)),
    ("botella_ron", "Ron añejo «Arrecife»", "ron", 0.29, 0.085, None, "#7a3a14", "ron", ("rosca", "#6a1a14"), "contrabarra y bar de playa", (0.2, 0.5)),
    ("botella_ginebra", "Ginebra «Laguna Clara»", "ginebra", 0.28, 0.08, "#8fd0cf", None, "ginebra", ("rosca", "#c8ccd0"), "contrabarra", (0.2, 0.62)),
    ("botella_vodka", "Vodka «Brisa Norte»", "bordelesa", 0.32, 0.075, "#dfeaf0", None, "vodka", ("rosca", "#c8ccd0"), "contrabarra", (0.16, 0.5)),
    ("botella_licor_naranja", "Licor de naranja «Naranjo Real»", "licor", 0.22, 0.095, None, "#e08a2a", "licor_naranja", ("rosca", "oro"), "contrabarra: para margaritas", (0.1, 0.42)),
    ("botella_licor_cafe", "Licor de café «Bruma»", "whisky", 0.25, 0.08, "#2a160c", None, "licor_cafe", ("rosca", "negro"), "contrabarra: para carajillos", (0.12, 0.52)),
    ("botella_vino_tinto", "Vino tinto «Viña del Cráter»", "bordelesa", 0.30, 0.075, "#1e2a1a", None, "vino_tinto", ("capsula", "#5a1420"), "cava, estación de meseros y mesas", (0.14, 0.5)),
    ("botella_vino_blanco", "Vino blanco «Risco Blanco»", "borgona", 0.30, 0.078, "#b9b862", None, "vino_blanco", ("capsula", "#d8cfa0"), "cava y cubiteras", (0.1, 0.36)),
    ("botella_vino_rosado", "Vino rosado «Coralina»", "borgona", 0.30, 0.078, None, "vino_rosado", "vino_rosado", ("capsula", "#e8b8a8"), "cava y cubiteras", (0.1, 0.36)),
    ("botella_espumoso", "Espumoso «Espuma de Isla»", "champana", 0.31, 0.09, "#23381f", None, "espumoso", ("capsula", "oro"), "cubiteras y celebraciones", (0.1, 0.34)),
    ("botella_cerveza", "Cerveza clara «Faro»", "cerveza", 0.235, 0.062, None, "cerveza", "cerveza", ("corona", "oro"), "barras, bar de playa y cubetas con hielo", (0.14, 0.42)),
    ("botella_cerveza_oscura", "Cerveza oscura «Manglar»", "cerveza", 0.235, 0.062, "botella_ambar", None, "cerveza_oscura", ("corona", "#1c1c1c"), "barras y cubetas con hielo", (0.14, 0.42)),
    ("botella_amargo", "Amargo de angostura «Amargo del Puerto»", "gotero", 0.14, 0.046, "botella_ambar", None, "amargo", ("rosca", "#e8c23a"), "estación del cantinero", (0.1, 0.62)),
    ("botella_salsa", "Salsa picante de la casa «Fuego Lento»", "gotero", 0.15, 0.045, None, "salsa_roja", "salsa", ("rosca", "#1e5a2a"), "mesas informales y bar de playa", (0.12, 0.5)),
]


def _registra_botella(id_, nombre, forma, alto, d, vidrio, liq, et, tapa, donde, et_z):
    @objeto(id_, nombre, "botellas", medidas=(d, d, alto), donde=donde, max_tris=330, v=2)
    def _f(o):
        _botella(o, alto, d, forma, vidrio, et, tapa, liq, et_z=et_z)


for _b in BOTELLAS:
    _registra_botella(*_b)


# ── Lo que se repite: hielo picado, frutas y verduras ───────────────────────────────────────────────────
def _hielo_picado(o, r, z, alto=0.010, n=12):
    """La cama de hielo: montoncito desigual que brilla."""
    def bulto(P, N):
        q = 0.0045 * np.sin(P[:, 0] * 230 + 1) * np.sin(P[:, 1] * 210) + 0.003 * np.sin(P[:, 0] * 470 + P[:, 1] * 390)
        d = 1 - np.hypot(P[:, 0], P[:, 1]) / r
        return arenilla(0.45)(P + np.column_stack([0 * q, 0 * q, q * np.clip(d * 4, 0, 1)]), N)
    with retoca(o, "satinado", bulto if o.fino else None):
        o.revolucion([(r * (1 - i / 8), z + alto * math.sin(PI / 2 * i / 8)) for i in range(9)] if o.fino else [(r, z), (r * 0.5, z + alto * 0.8), (0, z + alto)], "satinado", lados(o, n, 36), "#e2eef2")


def _rodaja(o, r, piel="limon", pulpa="#dfe8a8", g=0.004, seg=10):
    """Rodaja de cítrico acostada."""
    _rueda(o, r, g, piel)


def _gajo(o, r, piel="limon", pulpa="#c6d878", ancho=60):
    """Gajo de limón: cuña de esfera; de cerca, con su orilla blanca."""
    m = 10 if o.fino else 4
    pf = [(r * math.sin(PI * i / m), -r * 1.12 * math.cos(PI * i / m)) for i in range(m + 1)]
    pf[0], pf[-1] = (0, pf[0][1]), (0, pf[-1][1])
    if o.fino:                                                 # cáscara con cuerpo, su blanco y los gajitos de adentro con su piel
        o.revolucion(pf, "comida_brillo", 9, piel, arco_=(-ancho / 2, ancho / 2), suave=180)
        nu = lambda q, k: (q * k * math.cos(a), q * k * math.sin(a))
        for s in (-1, 1):
            a = math.radians(s * ancho / 2)
            c, L = (0.08 * r * math.cos(a), 0.08 * r * math.sin(a), 0.0), len(pf)
            ex, ey = 0.00015 * s * -math.sin(a) * -1, 0.00015 * s * math.cos(a) * -1
            orilla = [(*nu(q, 1.0), z) for q, z in pf] + [(*nu(q, 0.90), z * 0.90) for q, z in pf]
            T = [t for i in range(L - 1) for t in ((i, i + 1, L + i + 1), (i, L + i + 1, L + i))]
            o.malla(orilla, T if s > 0 else [t[::-1] for t in T], "comida_brillo", np.array([lib.color(mezcla(piel, "#f3f4d8", 0.35))] * L + [lib.color("#f1f3d2")] * L), 8)
            P = [(*nu(q, 0.90), z * 0.90) for q, z in pf] + [c]
            T = [(i, i + 1, L) for i in range(L - 1)]
            o.malla(P, T if s > 0 else [t[::-1] for t in T], "comida_brillo", np.array([lib.color(mezcla(pulpa, "#eef2c0", 0.25 * (i % 2))) for i in range(L)] + [lib.color(mezcla(pulpa, "#8fae3a", 0.35))]), 8)
            for i in (2, 5, 8):                                # las pielecitas que separan los gajos
                (q0, z0), (q1, z1) = pf[i], pf[i + 1]
                t = [(c[0] + ex, c[1] + ey, c[2])] + [(nu(q0 + (q1 - q0) * g, 0.90)[0] + ex, nu(q0 + (q1 - q0) * g, 0.90)[1] + ey, (z0 + (z1 - z0) * g) * 0.90) for g in (0.0, 0.16)]
                o.malla(t, [(1, 2, 0) if s > 0 else (0, 2, 1)], "comida_brillo", "#eef1cf", 8)
        return
    o.revolucion(pf, "comida_brillo", 3, piel, arco_=(-ancho / 2, ancho / 2), suave=180)
    for s in (-1, 1):
        a = math.radians(s * ancho / 2)
        P = [(q * math.cos(a), q * math.sin(a), z) for q, z in pf] + [(0.10 * r * math.cos(a), 0.10 * r * math.sin(a), 0)]
        T = [(i, i + 1, len(P) - 1) if s > 0 else (i + 1, i, len(P) - 1) for i in range(m)]
        cs = np.array([lib.color("#f0f3cf")] * (m + 1) + [lib.color(pulpa)])
        o.malla(P, T, "comida_brillo", cs, 8)


def _citrico(o, r, piel="limon", sz=1.0, sx=1.0):
    """Limón, lima o naranja: con sus dos polos y la cáscara apenas picada."""
    c = lib.color(piel)
    limon = piel in ("limon", "lima")
    k = 0.10 if limon else 0.0
    pf = [(0, -1 - k), (0.10, -1 - k * 0.8), (0.24, -0.97), (0.60, -0.80), (0.90, -0.44), (1.0, 0.0), (0.90, 0.44), (0.60, 0.80), (0.24, 0.96), (0.09, 0.98 + k * 0.5), (0, 0.95)] if o.fino else [(0, -1 - k), (0.62, -0.79), (1, 0), (0.62, 0.79), (0, 1.0)]
    zc = r * sz * (1 + k)

    def pica(P, N):
        q = 2 * PI / (r * 0.16)
        return P, N + 0.05 * np.sin(np.column_stack([P[:, 0] * q + P[:, 1] * q * 0.7, P[:, 1] * q - P[:, 2] * q * 0.6, P[:, 2] * q + P[:, 0] * q * 0.5]))
    with retoca(o, "comida", pica if o.fino else None):
        pf = [(q * r * sx, zc + z * r * sz) for q, z in pf]
        o.revolucion(perfil(o, pf, 0.00042) if o.fino else pf, "comida", lados(o, 9, 28), lambda P: np.array([mezcla(c, "#5c7a22" if limon else "#d8691a", 0.30 * max(0.0, (p[2] - zc) / (r * sz)) + 0.12 * math.sin(p[0] * 190 + p[1] * 130)) for p in P]), suave=180)
    if o.fino and not limon:                                   # el botoncito verde donde colgaba
        with o.en(0, 0, zc + 0.955 * r * sz):
            o.revolucion([(r * 0.10, -0.0004), (r * 0.085, 0.0007), (r * 0.03, 0.0009), (0, 0.0004)], "comida", 10 / lib.FINO, "#7a7a34", suave=180)


def _jitomate(o, r, sz=0.86):
    pf = [(0, 0.03), (0.42, 0.0), (0.80, 0.26), (1.0, 0.86), (0.90, 1.36), (0.55, 1.72), (0.20, 1.70), (0, 1.55)] if o.fino else [(0, 0), (0.80, 0.26), (1.0, 0.90), (0.62, 1.68), (0, 1.62)]

    def lobulos(P, N):
        a = np.arctan2(P[:, 1], P[:, 0]); k = 1 + 0.035 * np.cos(5 * a + 0.7) * np.clip(P[:, 2] / (r * sz), 0, 1)
        return P * np.column_stack([k, k, np.ones(len(a))]), N
    with retoca(o, "comida_brillo", lobulos if o.fino else None):
        pf = [(q * r, z * r * sz) for q, z in pf]
        o.revolucion(perfil(o, pf, 0.00045) if o.fino else pf, "comida_brillo", lados(o, 9, 30), lambda P: np.array([mezcla("#c8281c", "#e07a2a", 0.55 * max(0.0, p[2] / (1.7 * r * sz) - 0.72) / 0.28) for p in P]), suave=180)
    if o.fino:
        for i in range(5):
            with o.en(0, 0, 1.63 * r * sz, rz=72 * i + 11):
                o.barrido([(0, 0, r * 0.05, 0), (r * 0.22, r * 0.07, r * 0.10, 0), (r * 0.52, r * 0.02, r * 0.01, 0)], "comida_brillo", k=1, color_="#4f7a2a")
        o.tubo([(0, 0, 1.6 * r * sz), (r * 0.03, 0, 1.86 * r * sz)], r * 0.06, "comida_brillo", 5, "#5f7a34")


def _aguacate(o, r):
    """Aguacate entero acostado a lo largo de X: pera de piel negra y verrugosa."""
    def piel(P, N):
        q = 2 * PI / 0.0055
        return P, N + 0.20 * np.sin(np.column_stack([P[:, 0] * q + 1.3 * np.sin(P[:, 1] * q * 0.6), P[:, 1] * q + np.sin(P[:, 2] * q), P[:, 2] * q + 0.8 * np.sin(P[:, 0] * q * 0.7)]))
    with o.en(-r * 1.35, 0, r * 0.94, ry=90), retoca(o, "comida", piel if o.fino else None):
        pf = [(0, 0), (0.50, 0.12), (0.92, 0.62), (0.98, 1.15), (0.78, 1.85), (0.50, 2.42), (0.24, 2.72), (0, 2.78)] if o.fino else [(0, 0), (0.80, 0.35), (0.98, 1.1), (0.56, 2.3), (0, 2.78)]
        pf = [(q * r, z * r) for q, z in pf]
        o.revolucion(perfil(o, pf, 0.00045) if o.fino else pf, "comida", lados(o, 9, 28), lambda P: np.array([mezcla("#2c361b", "#4e6230", 0.5 + 0.5 * math.sin(p[0] * 400 + p[2] * 260)) for p in P]), suave=180)


def _chile(o, largo=0.13, color_="#1e6a2a"):
    """Chile fresco acostado a lo largo de Y, un poco torcido, con su rabo."""
    L = largo
    forja(o, [(-L * 0.42, L * 0.062, L * 0.018, L * 0.05), (-L * 0.40, L * 0.062, L * 0.066, L * 0.12, 0, 0), (-L * 0.18, L * 0.066, L * 0.082, L * 0.15, 0, L * 0.02), (L * 0.18, L * 0.054, L * 0.056, L * 0.11, 0, L * 0.05), (L * 0.42, L * 0.046, L * 0.026, L * 0.05, 0, L * 0.03), (L * 0.52, L * 0.052, L * 0.004, L * 0.008, 0, 0)], "comida_brillo", color_, k=(2, 5), n=3, suave=120)
    canuto(o, [(0, -L * 0.41, L * 0.062), (-L * 0.01, -L * 0.48, L * 0.075), (-L * 0.03, -L * 0.55, L * 0.12)], [L * 0.024, L * 0.013, L * 0.016], "comida_brillo", 5, "#5f7a34", tapas=o.fino)


def _hojas(o, n, largo=0.03, c="#3f8a3a", z=0.0, abre=0.6, sube=40):
    """Ramito: n hojas en abanico (hierbabuena, albahaca, cilantro), con canal y punta que cae."""
    for i in range(n):
        l = largo * (0.82 + 0.18 * math.sin(i * 2.7))
        with o.en(0, 0, z, rz=360 * i / n + 9 * math.sin(i * 3.1), rx=sube + 14 * (i % 3)):
            cl = c if i % 2 else "#57a548"
            if o.fino:
                def f(u, v, l=l, i=i):
                    x, w = 2 * u - 1, l * 0.34 * abre * math.sin(PI * min(1.0, 0.05 + 0.95 * v) ** 0.8)
                    dientes = 1 + 0.10 * math.sin(v * 40) * abs(x)
                    return (x * w * dientes, l * v, 0.35 * w * abs(x) ** 1.4 + l * (0.22 * v - 0.42 * v * v) + 0.06 * w * math.sin(v * 26) * abs(x))
                o.rejilla(f, 4, 7, "comida", lambda P, cl=cl: np.array([mezcla(cl, "#a8d08a", 0.40 if abs(p[0]) < 1e-5 else 0.0) for p in P]))
            else:
                o.barrido([(0, 0, 0.001, 0.001), (l * 0.45, 0.002, l * 0.3 * abre, 0.001, 0.002), (l, 0.0, 0.001, 0.001)], "comida", k=1, color_=cl)


def _remaches(o, puntos, mat, r=0.0042):
    if o.fino:
        for x, y, z in puntos:
            with o.en(x, y, z):
                o.revolucion([(r, 0), (r * 0.86, r * 0.32), (0, r * 0.46)], mat, lados(o, 6, 12), suave=180)


# ── Servicio de sala ────────────────────────────────────────────────────────────────────────────────────
@objeto("charola_redonda", "Charola de mesero antiderrapante", "servicio", medidas=(0.4, 0.4, 0.022), donde="estación de meseros; en la mano del mesero", max_tris=160, v=2)
def charola_redonda(o):
    torno(o, [(0.185, 0, 1), (0.1920, 0.0016), (0.1955, 0.0070), (0.1985, 0.0195), (0.2000, 0.0212, 1), (0.1985, 0.0220), (0.1962, 0.0205, 1), (0.1932, 0.0090), (0.1880, 0.0062, 1), (0, 0.0062)], "mate", 20, 60,
          lambda P: np.array([lib.color("#171719") if math.hypot(p[0], p[1]) > 0.1885 or p[2] < 0.004 else mezcla("#4a3626", "#33241a", 0.5 + 0.5 * math.sin(math.hypot(p[0], p[1]) * 90)) for p in P]), normal=0.0016)
    if o.fino:                                                 # grecas antiderrapantes del corcho
        for r in (0.045, 0.090, 0.135, 0.175):
            o.revolucion([(r + 0.0011, 0.0062), (r, 0.0070), (r - 0.0011, 0.0062)], "mate", 60 / lib.FINO, "#241a13")
        az = np.random.default_rng(23)                         # el corcho aglomerado: cientos de granitos, unos más tostados que otros
        P, T, C = [], [], []
        for k in range(900):
            q, a, g, w = 0.186 * math.sqrt((k + 0.5) / 900), k * 2.39996, 0.0013 + 0.0019 * az.random(), az.random() * 6
            c, e = (q * math.cos(a), q * math.sin(a)), 0.55 + 0.45 * az.random()
            P += [(c[0] + g * math.cos(w + h * PI / 2) * (e if h % 2 else 1), c[1] + g * math.sin(w + h * PI / 2) * (e if h % 2 else 1), 0.0063) for h in range(4)]
            T += [(4 * k, 4 * k + 1, 4 * k + 2), (4 * k, 4 * k + 2, 4 * k + 3)]
            C += [lib.color(mezcla("#4a3626", ("#8a6848", "#2a1c12", "#6e5038")[k % 3], 0.30 + 0.45 * az.random()))] * 4
        o.malla(P, T, "mate", np.array(C), 10)


@objeto("charola_plata", "Charola de plata con asas", "servicio", medidas=(0.52, 0.32, 0.03), donde="servicio de café y desayunos", max_tris=260, v=2)
def charola_plata(o):
    m = 9 if o.fino else 3                                     # charola con su borde: fondo hundido, pared en curva y labio enrollado
    aros = [(0.424, 0.284, 0.030, 0.0), (0.440, 0.300, 0.038, 0.0016), (0.456, 0.316, 0.044, 0.0092), (0.460, 0.320, 0.046, 0.0108), (0.456, 0.316, 0.044, 0.0118), (0.450, 0.310, 0.042, 0.0106), (0.434, 0.294, 0.036, 0.0036), (0.420, 0.280, 0.030, 0.0022)]
    if not o.fino:
        aros = [aros[i] for i in (0, 3, 4, 7)]
    C = [np.asarray(rect_redondo(w, h, r, m)) for w, h, r, _ in aros]
    q = len(C[0])
    P = [(x, y, a[3]) for c, a in zip(C, aros) for x, y in c] + [(0, 0, 0.0022)]
    T = [t for k in range(len(aros) - 1) for i in range(q) for t in ((k * q + i, k * q + (i + 1) % q, (k + 1) * q + (i + 1) % q), (k * q + i, (k + 1) * q + (i + 1) % q, (k + 1) * q + i))]
    T += [((len(aros) - 1) * q + i, (len(aros) - 1) * q + (i + 1) % q, len(P) - 1) for i in range(q)]
    o.malla(P, T, "plata", None, 48)
    if o.fino:                                                 # asas fundidas: arco parejo que nace de una hojita en cada punta
        for s in (-1, 1):
            q = np.linspace(0, PI, 25)
            o.tubo([(s * (0.2205 + 0.0355 * math.sin(a) ** 0.62), -0.062 * math.copysign(abs(math.cos(a)) ** 0.80, math.cos(a)), 0.0108 + 0.0154 * math.sin(a) ** 0.72) for a in q], [0.0035 + 0.0010 * abs(math.cos(a)) ** 5 + 0.0009 * math.exp(-((a - PI / 2) / 0.12) ** 2) for a in q], "plata", 6, tapas=False, suave=100)
            for y in (-0.062, 0.062):
                with o.en(s * 0.2215, y, 0.0112, rz=-s * 90):
                    o.barrido([(-0.0125, -0.0010, 0.0004, 0.0004), (-0.006, 0.0006, 0.0058, 0.0024), (0.0, 0.0012, 0.0066, 0.0036), (0.005, 0.0010, 0.0040, 0.0034)], "plata", k=4)
        return
    for s in (-1, 1):
        canuto(o, [(s * 0.222, -0.062, 0.0105), (s * 0.236, -0.056, 0.0205), (s * 0.2545, -0.040, 0.0260), (s * 0.2560, 0, 0.0262), (s * 0.2545, 0.040, 0.0260), (s * 0.236, 0.056, 0.0205), (s * 0.222, 0.062, 0.0105)], [0.0046, 0.0036, 0.0036, 0.0044, 0.0036, 0.0036, 0.0046], "plata", 5)


@objeto("cubitera", "Cubitera de plata con espumoso en hielo", "servicio", medidas=(0.26, 0.24, 0.42), donde="en la mesa o en su pie, junto a la mesa que celebra", max_tris=700, v=2)
def cubitera(o):
    gira(o, [(0.066, 0, 1), (0.0735, 0.0016), (0.0760, 0.0070), (0.0745, 0.0120), (0.0800, 0.0300), (0.0960, 0.1100), (0.1050, 0.1920, 1), (0.1085, 0.1960), (0.1105, 0.2020), (0.1085, 0.2065), (0.1040, 0.2050, 1), (0.1015, 0.1900), (0.0985, 0.1600)], "plata", 16, 64, normal=0.0028)
    _hielo_picado(o, 0.100, 0.172, 0.012)
    _hielos(o, 7 if o.fino else 6, 0.13, 0.178, lado=0.028)
    for s in (-1, 1) if o.fino else ():                        # argolla de una pieza que cuelga de su botón
        with o.en(s * 0.1000, 0, 0.166, ry=s * 90):
            o.revolucion([(0.0105, 0.0010), (0.0100, 0.0036), (0.0052, 0.0060), (0.0046, 0.0110), (0.0070, 0.0140), (0.0074, 0.0175), (0.0050, 0.0212), (0, 0.0222)], "plata", 18 / lib.FINO, suave=80)
        o.tubo([(s * (0.1168 + 0.0062 * (1 - math.cos(a)) / 2), 0.0215 * math.sin(a), 0.146 + 0.0200 * math.cos(a)) for a in np.linspace(0, 2 * PI, 28, endpoint=False)], 0.0030, "plata", 5, cerrado=True)
    for s in () if o.fino else (-1, 1):                        # asas de argolla con su botón
        canuto(o, [(s * 0.1010, -0.014, 0.166), (s * 0.1160, -0.022, 0.158), (s * 0.1240, -0.014, 0.138), (s * 0.1255, 0, 0.130), (s * 0.1240, 0.014, 0.138), (s * 0.1160, 0.022, 0.158), (s * 0.1010, 0.014, 0.166)], 0.0036, "plata", 5)
    o.pon("botella_espumoso", 0.012, 0.0, 0.092, rx=-13, rz=20)
    with o.en(rz=205):
        _pano_borde(o)


def _pano_borde(o):
    """La servilleta que cae sobre la orilla de la cubitera: dobla por el labio y cuelga en pliegues."""
    nu, nv = (22, 16) if o.fino else (6, 4)

    def f(u, v):
        x = (u - 0.5) * 0.155
        a = x / 0.112
        d = v * 0.190 - 0.045                                  # recorrido desde el borde: adentro < 0 < afuera
        ond = 0.0060 * (1 + math.sin(u * 15.0 + 0.8)) * min(1.0, abs(d) / 0.05)
        if d < 0:
            r, z = 0.1015 - 0.0015 * abs(d) / 0.045, 0.2075 + d
        elif d < 0.012:
            t = d / 0.012 * PI / 2 * 1.6
            r, z = 0.1085 + 0.0045 * math.sin(t) - 0.0055 * math.cos(t), 0.2085 + 0.0010 * math.sin(t * 1.2) - 0.0030 * t / 2.5
        else:
            r, z = 0.1125 - 0.02 * (d - 0.012), 0.2055 - (d - 0.012)
        r += ond if d > 0.004 else 0.0012
        return (math.sin(a) * r * (1 - 0.10 * max(0.0, d)), -math.cos(a) * r, z - (0.006 * abs(2 * u - 1) if d > 0 else 0))
    o.rejilla(f, nu, nv, "textil", "blanco", suave=120)


@objeto("cubitera_pie", "Cubitera con pie de piso", "servicio", medidas=(0.3, 0.3, 1.02), donde="de pie junto a la mesa", max_tris=1050, v=2)
def cubitera_pie(o):
    gira(o, [(0.140, 0, 1), (0.1490, 0.0020), (0.1500, 0.0065), (0.1450, 0.0095, 1), (0.0900, 0.0150), (0.0380, 0.0290), (0.0170, 0.0550), (0.0125, 0.0950), (0.0120, 0.2800, 1), (0.0190, 0.2850), (0.0190, 0.2950), (0.0120, 0.3000, 1), (0.0125, 0.5000), (0.0180, 0.5450), (0.0420, 0.5780), (0.0720, 0.5930), (0.0800, 0.5980, 1), (0.0800, 0.6020), (0.0700, 0.6030)], "plata", 13, 60, normal=0.003)
    o.pon("cubitera", 0, 0, 0.6)


@objeto("hielera", "Hielera de acero con pinzas", "servicio", medidas=(0.165, 0.165, 0.2), donde="barra y servicio a la habitación", max_tris=380, v=2)
def hielera(o):
    gira(o, [(0.058, 0, 1), (0.0655, 0.0015), (0.0690, 0.0060), (0.0740, 0.0700), (0.0775, 0.1440, 1), (0.0805, 0.1480), (0.0800, 0.1520), (0.0760, 0.1530), (0.0735, 0.1500, 1), (0.0720, 0.1300)], "acero_cepillado", 14, 60)
    if o.fino:
        for z in (0.018, 0.128):
            o.revolucion([(0.0715 + z * 0.045 - 0.001, z), (0.0728 + z * 0.045 - 0.001, z + 0.0016), (0.0715 + z * 0.045 - 0.001, z + 0.0032)], "acero_cepillado", 60 / lib.FINO)
    _hielo_picado(o, 0.0725, 0.126, 0.010)
    _hielos(o, 5, 0.09, 0.132)
    o.pon("pinzas_hielo", 0.02, 0.0, 0.150, rz=35, rx=-28)


@objeto("cloche", "Campana de plata", "servicio", medidas=(0.29, 0.29, 0.166), donde="sobre el plato fuerte al salir de cocina y en servicio a la habitación", max_tris=270, v=2)
def cloche(o):
    gira(o, [(0.1430, 0, 1), (0.1450, 0.0012), (0.1450, 0.0040), (0.1425, 0.0062, 1), (0.1405, 0.0080), (0.1380, 0.0350), (0.1270, 0.0720), (0.1040, 0.1040), (0.0700, 0.1260), (0.0320, 0.1360), (0.0130, 0.1380, 1), (0.0125, 0.1402), (0.0072, 0.1418), (0.0062, 0.1470), (0.0100, 0.1520), (0.0165, 0.1570), (0.0168, 0.1610), (0.0110, 0.1652), (0, 0.1660)], "plata", 18, 72, normal=0.0016)


@objeto("cafetera", "Cafetera de plata", "servicio", medidas=(0.21, 0.115, 0.21), donde="servicio de café en la mesa y en la estación", max_tris=460, v=2)
def cafetera(o):
    gira(o, [(0.0400, 0, 1), (0.0470, 0.0014), (0.0480, 0.0055), (0.0425, 0.0095), (0.0480, 0.0220), (0.0570, 0.0500), (0.0565, 0.0800), (0.0460, 0.1200), (0.0390, 0.1500), (0.0400, 0.1680, 1), (0.0430, 0.1700), (0.0428, 0.1735), (0.0400, 0.1750, 1), (0.0360, 0.1830), (0.0200, 0.1920), (0.0060, 0.1950, 1), (0.0055, 0.1980), (0.0095, 0.2030), (0.0080, 0.2085), (0, 0.2100)], "plata", 14, 56)
    canuto(o, [(-0.044, 0, 0.048), (-0.066, 0, 0.066), (-0.076, 0, 0.100), (-0.082, 0, 0.135), (-0.096, 0, 0.160), (-0.103, 0, 0.163)], [0.0170, 0.0125, 0.0092, 0.0075, 0.0062, 0.0058], "plata", 6, n=5, suave=90)
    for z in (0.058, 0.152):                                   # casquillos del asa
        with o.en(0.050 if z < 0.1 else 0.036, 0, z, ry=90):
            o.revolucion([(0.0066, 0), (0.0058, 0.006), (0.0084, 0.0095), (0.0090, 0.0140), (0.0076, 0.0148), (0, 0.0142)] if o.fino else [(0.0080, 0), (0.0070, 0.012), (0.0058, 0.014)], "plata", lados(o, 6, 22))
    if o.fino:                                                 # el ébano entra en sus casquillos
        _asa(o, 0.0515, 0.058, 0.152, "negro", vuelo=0.0495, r=0.0056, xb=0.0650, boca=0.06)
    else:
        _asa(o, 0.056, 0.058, 0.152, "negro", vuelo=0.045, r=0.0056)


@objeto("tetera", "Tetera de porcelana", "servicio", medidas=(0.24, 0.135, 0.137), donde="servicio de té", max_tris=340, v=2)
def tetera(o):
    gira(o, [(0.0380, 0, 1), (0.0430, 0.0012), (0.0420, 0.0055), (0.0530, 0.0160), (0.0655, 0.0420), (0.0655, 0.0640), (0.0560, 0.0880), (0.0390, 0.1010), (0.0350, 0.1040, 1), (0.0350, 0.1062, 1), (0.0365, 0.1072), (0.0330, 0.1110), (0.0180, 0.1165), (0.0070, 0.1185, 1), (0.0060, 0.1215), (0.0110, 0.1275), (0.0095, 0.1340), (0, 0.1365)], "porcelana", 14, 60, fino=0.00012, mas=1.16)
    canuto(o, [(-0.054, 0, 0.036), (-0.076, 0, 0.048), (-0.090, 0, 0.072), (-0.100, 0, 0.096), (-0.113, 0, 0.108), (-0.119, 0, 0.109)], [0.0190, 0.0135, 0.0098, 0.0080, 0.0068, 0.0064], "porcelana", 6, n=5, suave=90)
    _asa(o, 0.064, 0.032, 0.092, "porcelana", vuelo=0.047, r=0.0052)


def _terron(o, l, h, c, sem):
    """Terrón de azúcar: cubo de granos, con las orillas gastadas y uno que otro cristal que brilla."""
    az, m = np.random.default_rng(70 + sem), 8
    c0, c1, c2 = lib.color(c), lib.color(mezcla(c, "#8a6a44", 0.30)), lib.color("#ffffff")

    def grano(P, N):
        return P, N + np.random.default_rng(90 + sem).normal(0, 0.07, N.shape)
    with o.en(0, 0, h / 2), retoca(o, "mate", grano):
        for rx, ry in ((0, 0), (180, 0), (90, 0), (-90, 0), (0, 90), (0, -90)):
            with o.en(0, 0, 0, rx=rx, ry=ry):
                lado, alto = (l, h) if not rx % 180 and not ry else (h, l)
                sx, sy = (l, l) if not rx % 180 and not ry else (l, h) if rx else (h, l)
                T = az.random((m + 1) * (m + 1))

                def cara(u, v):
                    x, y = (float(np.interp(w, np.linspace(0, 1, m + 1), (-1, -0.90, -0.72, -0.36, 0, 0.36, 0.72, 0.90, 1))) for w in (u, v))      # las hileras se juntan en la orilla: la cara queda plana
                    b = 0.0007 * (abs(x) ** 8 + abs(y) ** 8)
                    return (x * (sx / 2 - 0.0004 * abs(y) ** 8), y * (sy / 2 - 0.0004 * abs(x) ** 8), alto / 2 - b)
                o.rejilla(cara, m, m, "mate", np.array([c0 + (c1 - c0) * 0.22 * t if t < 0.8 else c0 + (c2 - c0) * 0.35 for t in T]))


@objeto("azucarera", "Azucarera con terrones", "servicio", medidas=(0.085, 0.086, 0.05), donde="con el café", max_tris=140, v=2)
def azucarera(o):
    _cuenco(o, 0.09, 0.05, seg=lados(o, 13, 38), pie=0.6, grosor=0.0034)
    for i, (x, y, z, c) in enumerate(((-0.016, 0.010, 0.030, "#f6f3ea"), (0.015, -0.007, 0.030, "#c9a06a"), (0.004, 0.020, 0.031, "#f6f3ea"), (-0.004, -0.021, 0.031, "#f6f3ea"), (0.020, 0.014, 0.034, "#c9a06a"), (0.0, 0.0, 0.041, "#f6f3ea"))[:6 if o.fino else 5]):
        with o.en(x, y, z, rz=i * 31, rx=9 * (i % 3 - 1), ry=7 * (i % 2)):
            if o.fino:
                _terron(o, 0.0145, 0.0125, c, i)
            else:
                o.caja(0.0145, 0.0145, 0.0125, "mate", c)


@objeto("cremera", "Jarrita de leche", "servicio", medidas=(0.094, 0.06, 0.075), donde="con el café", max_tris=250, v=2)
def cremera(o):
    def pico(P, N):
        s = np.clip((P[:, 2] - 0.050) / 0.025, 0, 1) ** 1.6
        k = np.clip(-np.cos(np.arctan2(P[:, 1], P[:, 0])), 0, 1) ** 6 * s
        return P + np.column_stack([-0.0095 * k, -0.35 * P[:, 1] * k, 0.0030 * k]), N
    with retoca(o, "porcelana", pico):
        gira(o, [(0.0190, 0, 1), (0.0225, 0.0010), (0.0225, 0.0035), (0.0275, 0.0140), (0.0298, 0.0280), (0.0255, 0.0480), (0.0245, 0.0580), (0.0275, 0.0705, 1), (0.0265, 0.0722), (0.0250, 0.0705, 1), (0.0222, 0.0580), (0.0232, 0.0480), (0.0272, 0.0280), (0.0200, 0.0080), (0, 0.0055)], "porcelana", 13, 72, fino=0.00007)
    o.revolucion([(0.0224, 0.0568), (0.0214, 0.0561), (0, 0.0560)] if o.fino else [(0.0228, 0.0560), (0, 0.0560)], "liquido", lados(o, 13, 48), "#f4eedf")
    _asa(o, 0.0275, 0.018, 0.060, "porcelana", vuelo=0.0265, r=0.0030)


@objeto("mantequillera", "Mantequilla de la casa", "servicio", medidas=(0.07, 0.07, 0.04), donde="junto a la panera", max_tris=110, v=2)
def mantequillera(o):
    _cuenco(o, 0.07, 0.022, seg=lados(o, 12, 48), pie=0.8, grosor=0.0032)
    if not o.fino:
        with o.en(0, 0, 0.0065):
            torno(o, [(0.0250, 0, 1), (0.0258, 0.0060), (0.0225, 0.0150), (0.0140, 0.0245), (0.0050, 0.0310), (0, 0.0330)], "comida_brillo", 10, 40, "#f1dc86", suave=180)
        return

    def rizo(u, v):                                            # seis surcos en espiral que suben y se cierran en la punta
        a, t = 2 * PI * u, 1 - v
        q = math.sin(PI / 2 * t) ** 0.86
        h = math.cos(6 * a + 7.0 * v) * min(1.0, q / 0.35) * (1 - 0.7 * max(0.0, q - 0.75) * 4)
        r = 0.0262 * q * (1 + 0.075 * h)
        return (r * math.cos(a), r * math.sin(a), 0.0325 * (1 - q ** 1.75) + 0.0012 * h)
    with o.en(0, 0, 0.0065):
        o.rejilla(rizo, 60, 15, "comida_brillo", lambda P: np.array([mezcla("#f1dc86", "#d9b44e", 0.30 * max(0.0, 1 - p[2] / 0.012)) for p in P]))
    for i in range(12):                                        # escamas de sal
        a, r = i * 2.4, 0.004 + 0.0014 * i
        with o.en(r * math.cos(a), r * math.sin(a), 0.0405 - 0.55 * r - 9 * r * r, rz=i * 40, rx=20):
            o.caja(0.0013, 0.0016, 0.0003, "comida_brillo", "#fbfaf4")


@objeto("salsas_mesa", "Trío de salsas en cazuelitas", "servicio", medidas=(0.3, 0.1, 0.05), donde="al centro de la mesa con los tacos", max_tris=390, v=2)
def salsas_mesa(o):
    o.extrusion(rect_redondo(0.3, 0.1, 0.018, 6 if o.fino else 2), 0.013, "madera_obj", "olivo", bisel=0.002)
    for i, (x, c, tr) in enumerate(((-0.095, "salsa_roja", "#e8c23a"), (0.0, "salsa_verde", "#dfe8a8"), (0.095, "#d24a2a", "#f2e6c8"))):
        with o.en(x, 0, 0.012, rz=40 * i):
            _cuenco(o, 0.08, 0.036, mat="loza", seg=lados(o, 12, 34), color_="barro", pie=0.6, dentro="#8a4630", grosor=0.0045)
            _salsa(o, 0.0345, 0.0255, c, tr, i)


def _salsa(o, r, z, c, trocito="#e8c23a", sem=0):
    """Salsa martajada: superficie que sube por la orilla, brillante, con pedacitos."""
    cl, w = lib.color(c), 8.5 / r
    if not o.fino:
        o.revolucion([(r, z + 0.001), (r * 0.5, z + 0.0015), (0, z + 0.001)], "comida_brillo", lados(o, 12, 34), lambda P: np.array([mezcla(cl, "#1c0a06", 0.12 + 0.12 * math.sin(p[0] * w * 0.8 + 1) * math.sin(p[1] * w * 0.7 + sem)) for p in P]))
        return
    m, k0 = (40, 1.0) if r < 0.06 else (56, 0.38)             # en la olla grande la salsa se asienta: ondas suaves, sin rayas

    def ola(P, N):
        x, y = P[:, 0] * w, P[:, 1] * w
        q = np.sin(x + sem) * np.sin(y * 0.9 + 2 * sem) + 0.6 * np.sin(2.1 * x - 1.3 * y + sem) * np.sin(1.7 * y + 0.8 * x)
        d = np.clip((1 - np.hypot(P[:, 0], P[:, 1]) / r) * 6, 0, 1)
        return P + np.column_stack([0 * q, 0 * q, 0.0009 * k0 * q * d]), N + 0.20 * k0 * d[:, None] * np.column_stack([np.cos(x + sem) + 0.8 * np.cos(2.1 * x - 1.3 * y + sem), np.cos(y * 0.9 + 2 * sem) + 0.8 * np.cos(1.7 * y + 0.8 * x), 0 * q])

    def tono(P):                                               # el jugo se junta oscuro en lo hondo y se aclara donde asoma la pulpa
        x, y = P[:, 0] * w, P[:, 1] * w
        q = 0.5 + 0.5 * np.sin(1.3 * x + 1) * np.sin(1.1 * y + sem) + 0.25 * k0 * np.sin(3.1 * x + 2.2 * y + sem)
        return np.array([mezcla(mezcla(cl, "#1c0a06", (0.42 - 0.34 * min(1.0, max(0.0, k))) * (0.4 + 0.6 * k0)), trocito, 0.12 * max(0.0, k - 0.75)) for k in q])
    with retoca(o, "comida_brillo", ola):
        o.revolucion([(r, z + 0.0016), (r * 0.975, z + 0.0004)] + [(r * k, z + 0.0008 * (1 - k)) for k in (0.92, 0.80, 0.68, 0.56, 0.44, 0.32, 0.20, 0.10)] + [(0, z + 0.0010)], "comida_brillo", m / lib.FINO, tono)
    k = 24 if r < 0.06 else 40
    for i in range(k):
        a, q = i * 2.4 + sem, r * 0.90 * math.sqrt((i + 0.5) / k)
        with o.en(q * math.cos(a), q * math.sin(a), z + 0.0004, rz=i * 57, rx=18 * math.sin(i * 1.9), ry=16 * math.sin(i * 2.7)):
            if i % 3 == 2:                                     # semilla
                o.barrido([(-0.0015, 0.0007, 0.0003, 0.0003), (0, 0.0010, 0.0010, 0.0006), (0.0017, 0.0007, 0.0003, 0.0003)], "comida_brillo", color_=trocito)
            else:                                              # pedacito de jitomate, de chile tatemado o de cebolla
                l = 0.0026 + 0.0016 * abs(math.sin(i * 3.3))
                o.caja(l, l * 0.7, 0.0018, "comida_brillo", (mezcla(c, "#f4e6d0", 0.40), mezcla(c, "#1a0a06", 0.45), mezcla(c, trocito, 0.30))[i % 4 % 3], r=0.0005)


@objeto("tortillero", "Tortillero de palma con servilleta bordada", "servicio", medidas=(0.221, 0.222, 0.064), donde="en la mesa con los platos mexicanos", max_tris=380, v=2)
def tortillero(o):
    if o.fino:                                                 # canasto de rollo: cordón de palma vuelta sobre vuelta
        pf, z0 = [(0.088, 0.0)], 0.0
        for i in range(8):
            r = 0.094 + 0.0085 * math.sin(PI * (i + 0.5) / 9)
            pf += [(r - 0.0022, z0 + 0.0004), (r + 0.0012, z0 + 0.0038), (r - 0.0022, z0 + 0.0072)]; z0 += 0.0076
        pf += [(0.0905, z0 + 0.0006), (0.0885, z0 - 0.004), (0.0885, 0.012)]
        o.revolucion(pf, "mimbre", 48 / lib.FINO, lambda P: np.array([mezcla("#c9a868", "#8f5a30" if 0.028 < p[2] < 0.036 else "#8a6a38", 0.45 if 0.028 < p[2] < 0.036 and math.sin(12 * math.atan2(p[1], p[0])) > 0 else 0.25 + 0.2 * math.sin(30 * math.atan2(p[1], p[0]))) for p in P]), suave=140)
    else:
        torno(o, [(0.088, 0, 1), (0.099, 0.012), (0.1025, 0.032), (0.097, 0.0605, 1), (0.0905, 0.0612, 1), (0.0885, 0.050)], "mimbre", 16, 48, "#c9a868")
    for i in range(5 if o.fino else 3):                        # las tortillas, apiladas y calientitas
        with o.en(0.002 * math.sin(i * 2.1), 0.002 * math.cos(i * 1.7), 0.044 + i * 0.0034 * (1 if o.fino else 1.7), rz=i * 57):
            _tortilla(o, 0.078, i, cerca=i == 4)
    nu, nv = (96, 14) if o.fino else (16, 3)                   # la servilleta: forra el canasto y sus picos caen por fuera

    def f(u, v):
        a = 2 * PI * u
        if o.fino:                                             # hileras juntas en cada orilla del bordado: la raya sale nítida
            v = (0.0, 0.16, 0.32, 0.45, 0.56, 0.66, 0.745, 0.752, 0.815, 0.822, 0.895, 0.902, 0.930, 0.937, 1.0)[int(round(v * 14))]
        pico = 0.5 + 0.5 * math.cos(4 * a + 0.5)
        t = v * (0.62 + 0.38 * pico)
        on = 0.0028 * math.sin(15 * a + 3 * v) + (0.0013 * math.sin(30 * a + 6 * v + 0.8) + 0.0010 * math.sin(7 * a - 2 * v) if o.fino else 0)      # pliegues de tela planchada: cresta angosta y valle ancho
        if v < 0.45:
            q = v / 0.45
            return ((0.074 + 0.0165 * q + on * q) * math.cos(a), (0.074 + 0.0165 * q + on * q) * math.sin(a), 0.0475 + 0.0195 * q)
        q = (t - 0.45 * (0.62 + 0.38 * pico)) / (1 - 0.45)
        g = 0.0905 + 0.0190 * math.sin(min(1.0, q * 2.2) * PI / 2) + on * (1 + q)
        return (g * math.cos(a), g * math.sin(a), 0.067 + 0.0045 * math.sin(min(1.0, q * 2.2) * PI) - 0.046 * q ** 1.3)
    ct, cb = lib.color("blanco"), lib.color("coral" if o.fino else mezcla("blanco", "coral", 0.35))     # de lejos el bordado se funde con la tela
    o.rejilla(f, nu, nv, "textil", lambda P: np.array([cb if k // (nu + 1) in ((7, 8, 11, 12) if o.fino else (nv - 1,)) else ct for k in range(len(P))]), suave=180, voltea=False)


def _tortilla(o, r, sem=0, mat="comida", cerca=False):
    """Tortilla de maíz: orilla irregular, apenas inflada y con sus manchas de comal."""
    def bolsa(P, N):
        a, d = np.arctan2(P[:, 1], P[:, 0]), np.hypot(P[:, 0], P[:, 1]) / r
        k = 1 + 0.014 * np.sin(3 * a + sem) + 0.010 * np.sin(5 * a + 2 * sem)
        z = 0.0016 * np.sin(P[:, 0] * 75 + sem) * np.sin(P[:, 1] * 82 + 2 * sem) * (1 - d ** 4) if o.fino else 0 * a
        return np.column_stack([P[:, 0] * k, P[:, 1] * k, P[:, 2] + z]), N

    def tono(P):
        m = [max(0.0, math.sin(p[0] * 115 + sem * 3) * math.sin(p[1] * 105 + sem) - 0.45) * 1.5 for p in P]
        if cerca:                                              # manchas de comal chicas y bien tostadas, y la orilla más seca
            m = [q * 0.45 + max(0.0, math.sin(p[0] * 330 + sem * 3 + 1.7 * math.sin(p[1] * 190)) * math.sin(p[1] * 300 + sem + 1.4 * math.sin(p[0] * 210)) - 0.62) * 2.3 + 0.10 * (math.hypot(p[0], p[1]) > 0.93 * r) for p, q in zip(P, m)]
            return np.array([mezcla("#ecd9a0", "#7a4a22", min(0.85, q)) for q in m])
        return np.array([mezcla("#ecd9a0", "#9a6a34", min(0.8, q)) for q in m])
    with retoca(o, mat, bolsa):
        if cerca and o.fino:
            o.revolucion([(r * 0.985, 0), (r, 0.0010), (r * 0.985, 0.0021)] + [(r * k / 14, 0.0028 - 0.0004 * (k / 14) ** 6) for k in range(13, 0, -1)] + [(0, 0.0028)], mat, 52 / lib.FINO, tono, suave=120)
            return
        o.revolucion([(r * 0.985, 0), (r, 0.0010), (r * 0.98, 0.0022), (r * 0.8, 0.0026), (r * 0.6, 0.0028), (r * 0.4, 0.0028), (r * 0.2, 0.0028), (0, 0.0028)] if o.fino else [(r, 0), (r * 0.99, 0.0024), (0, 0.0030)], mat, lados(o, 12, 34), tono if o.fino else ["#ecd9a0", "#e6cf92", "#dcbf7c"], suave=120)


@objeto("terminal_cobro", "Terminal de cobro", "servicio", medidas=(0.08, 0.18, 0.05), donde="la lleva el mesero a la mesa; descansa en la estación", max_tris=260, v=2)
def terminal_cobro(o):
    with o.en(0, 0, 0.010, rx=6):
        if o.fino:                                             # cuerpo de dos conchas: la junta a media altura, la ranura de la tarjeta al frente y la tapa del rollo atrás
            for z, h, q in ((0.0, 0.0108, 0.0), (0.0116, 0.0124, 0.0)):
                with o.en(0, 0, z):
                    o.extrusion(rect_redondo(0.078, 0.165, 0.013, 8), h, "satinado", "#1c1d20", bisel=0.0032 if z else 0.0028)
            with o.en(0, 0, 0.0100):
                o.extrusion(rect_redondo(0.0764, 0.1634, 0.0122, 6), 0.0024, "satinado", "#0b0b0c")
            with o.en(0, -0.0826, 0.0062):
                o.caja(0.056, 0.0010, 0.0016, "satinado", "#030303")
            with o.en(0, 0.0716, 0.0241):
                o.caja(0.066, 0.0005, 0.0002, "satinado", "#060607")
        else:
            o.caja(0.078, 0.165, 0.024, "satinado", "#1c1d20", r=0.007)
        with o.en(0, 0.030, 0.0241 if o.fino else 0.0243):
            if o.fino:
                o.extrusion(rect_redondo(0.066, 0.068, 0.004, 5), 0.0008, "satinado", "#08090a")
            else:
                o.caja(0.066, 0.068, 0.0008, "satinado", "#08090a")
            with o.en(0, 0, 0.0010):
                o.lamina(0.060, 0.060, "luz_pantalla", "#9fd8e6")
                if o.fino:                                     # sin importes: el visto bueno, dos renglones y el botón
                    for x, y, w, h, c in ((0, 0.0255, 0.060, 0.009, "#1d5f70"), (0, -0.0060, 0.040, 0.0030, "#e9f6fa"), (0, -0.0120, 0.028, 0.0030, "#e9f6fa"), (0, -0.0225, 0.034, 0.0080, "#2f9a6a")):
                        with o.en(x, y, 0.0002):
                            o.lamina(w, h, "luz_pantalla", c)
                    for x, y, l, g in ((-0.0035, 0.0078, 0.0070, -45), (0.0028, 0.0100, 0.0135, 50)):
                        with o.en(x, y, 0.0003, rz=g):
                            o.lamina(l, 0.0020, "luz_pantalla", "#2f9a6a")
        for i in range(12):
            with o.en(-0.021 + 0.021 * (i % 3), -0.020 - 0.0135 * (i // 3), 0.0236 if o.fino else 0.0245):
                o.caja(0.0145, 0.0088, 0.0020, "mate", ("#4a4c52" if i < 9 else ("#a8332a", "#4a4c52", "#2f7a4a")[i - 9]), r=0.0012 if o.fino else 0)
    # el comprobante sale por atrás y se enrosca
    o.cinta([(0.078 + 0.030 * math.sin(t), 0.034 + 0.026 * (1 - math.cos(t)) * (0.75 + 0.1 * t)) for t in np.linspace(-0.3, 1.55, 9 if o.fino else 4)], 0.055, 0.0003, "papel", "#f6f3ea")


@objeto("pantalla_pos", "Pantalla de comandas", "servicio", medidas=(0.34, 0.18, 0.312), donde="estación de meseros y barra", max_tris=220, v=2)
def pantalla_pos(o):
    o.extrusion(rect_redondo(0.2, 0.18, 0.026, 7 if o.fino else 2), 0.010, "satinado", "#1c1d20", bisel=0.0025)
    with o.en(rz=180):                                          # la pantalla ve hacia +Y (el frente)
        with o.en(0, 0.045, 0.010, rx=17):
            o.caja(0.055, 0.014, 0.185, "satinado", "#26272b", r=0.004)
        with o.en(0, -0.018, 0.200, rx=68):
            o.caja(0.34, 0.235, 0.013, "satinado", "#1c1d20", r=0.004)
            with o.en(0, 0, 0.0133):
                o.lamina(0.330, 0.225, "satinado", "#060708")
                with o.en(0, 0, 0.0004):
                    o.lamina(0.312, 0.207, IMP, uv=ATLAS.uv("pantalla_pos"))
            with o.en(0, 0, -0.022):
                o.caja(0.12, 0.10, 0.022, "satinado", "#26272b", r=0.004)


@objeto("pincho_comandas", "Pincho de comandas", "servicio", medidas=(0.12, 0.125, 0.15), donde="pase de cocina y barra", max_tris=230, v=2)
def pincho_comandas(o):
    torno(o, [(0.0425, 0, 1), (0.0450, 0.0014), (0.0445, 0.0050), (0.0400, 0.0074), (0.0080, 0.0095), (0.0030, 0.0130), (0.0014, 0.0220), (0.0014, 0.1400, 1), (0, 0.1500)], "acero_pulido", 12, 60, normal=0.0014, fino=0.00012)
    for i in range(6):
        with o.en(0.003 * math.sin(i * 2), 0.003 * math.cos(i * 3), 0.014 + i * 0.0044, rz=i * 37 + 8 * math.sin(i * 4)):
            o.lamina(0.075, 0.1, IMP, uv=ATLAS.uv("comanda"), nx=10 if o.fino else 2, ny=10 if o.fino else 2, f=lambda x, y, i=i: (0.011 * max(0.0, (1 if i % 2 else -1) * x / 0.0375 + (1 if i % 3 else -1) * y / 0.05 - 1.05) ** 1.6 + 0.0035 * math.exp(-(x * x + y * y) / 0.00005) if o.fino else 0) + 0.0008 + (0.10 + 0.03 * (i % 3)) * abs(x) ** 1.35 * 1.6 + 0.004 * (y / 0.05) ** 2 * (1 if i % 2 else -0.3), doble=True)


@objeto("timbre", "Timbre del pase", "servicio", medidas=(0.085, 0.085, 0.06), donde="pase de cocina: «¡sale!»", max_tris=270, v=2)
def timbre(o):
    gira(o, [(0.0400, 0, 1), (0.0425, 0.0014), (0.0425, 0.0060), (0.0400, 0.0085, 1), (0.0340, 0.0090)], "negro", 14, 64, normal=0.0016)
    gira(o, [(0.0375, 0.0105, 1), (0.0392, 0.0112), (0.0380, 0.0200), (0.0320, 0.0330), (0.0200, 0.0435), (0.0075, 0.0475, 1), (0.0060, 0.0485), (0.0042, 0.0495), (0.0042, 0.0530), (0.0070, 0.0545), (0.0070, 0.0578), (0.0050, 0.0598), (0, 0.0600)], "acero_pulido", 14, 64, normal=0.0014)


@objeto("pila_platos", "Pila de platos limpios", "servicio", medidas=(0.27, 0.27, 0.13), donde="estación de meseros y pase de cocina", max_tris=700, v=2)
def pila_platos(o):
    m = 9
    for i in range(m if o.fino else 0):
        z = i * 0.0125
        with o.en(0.0010 * math.sin(i * 2.3), 0.0010 * math.cos(i * 1.7), z):
            pf = [(0.078, 0.0), (0.080, 0.0032), (0.112, 0.0142), (0.1335, 0.0198), (0.135, 0.0210), (0.1335, 0.0222), (0.118, 0.0190)]
            if i == m - 1:
                pf += [(0.105, 0.0165), (0.094, 0.0082), (0.050, 0.0046), (0, 0.0044)]
            vuelta(o, pf, "porcelana", 56)
    if not o.fino:
        pf = []
        for i in range(m):
            z = i * 0.0125
            pf += [(0.092, z + 0.004), (0.135, z + 0.0195)]
        o.revolucion(pf + [(0.105, 0.1165), (0.092, 0.106), (0, 0.1045)], "porcelana", 16, suave=30)


@objeto("pila_servilletas", "Pila de servilletas de lino", "servicio", medidas=(0.21, 0.21, 0.082), donde="estación de meseros", max_tris=350, v=2)
def pila_servilletas(o):
    for i in range(4):                                         # cuatro servilletas dobladas en tres: los lomos al frente, ninguna calca a la otra
        with o.en(0.0016 * math.sin(i * 2.4), 0.0018 * math.cos(i * 1.9), i * 0.0202, rz=1.1 * math.sin(i * 3.3)):
            pano_doblado(o, 0.205, 0.205, 3, 0.0060, "hueso", sem=i * 1.3, holgura=0.0007)


@objeto("rollo_cubiertos", "Cubiertos envueltos en servilleta", "servicio", medidas=(0.056, 0.24, 0.046), donde="mesas informales, bar de playa y estación", max_tris=360, v=2)
def rollo_cubiertos(o):
    nu, nv = (34, 12) if o.fino else (11, 3)

    def f(u, v):                                               # la tela envuelve y la punta de afuera se despega
        a = 2 * PI * u * 1.12 - 0.4
        y = -0.105 + 0.165 * v + 0.010 * (u - 0.5)
        r = 0.0195 + 0.0018 * (u * 1.12) + 0.0012 * math.sin(3 * a + 5 * v) + 0.0016 * (abs(2 * v - 1) ** 3)
        return (r * 1.16 * math.cos(a), y, 0.0214 + r * 0.92 * math.sin(a))
    o.rejilla(f, nu, nv, "textil", "hueso", suave=120)
    o.pon("tenedor_mesa", -0.006, 0.014, 0.0119, rz=2)
    o.pon("cuchillo_mesa", 0.007, 0.0, 0.0236, rz=-2)          # el cuchillo descansa sobre el tenedor
    with o.en(0, -0.03, 0.0222, rx=90), o.en(s=(1.16, 0.95, 1.0)):
        o.revolucion([(0.0229, -0.013), (0.0236, -0.012), (0.0236, 0.012), (0.0229, 0.013)], "papel", lados(o, 12, 44), "turquesa")


@objeto("pizarra_especiales", "Pizarra de especiales del día", "servicio", medidas=(0.56, 0.52, 1.0), donde="entrada del restaurante y bar de playa", max_tris=140, v=2)
def pizarra_especiales(o):
    for s in (-1, 1):
        with o.en(0, s * 0.25, 0, rx=s * 14.5):
            for x in (-0.257, 0.257):                          # largueros y travesaños, cada veta a lo largo de su tabla
                with o.en(x - 0.023, 0, 0.51, ry=90):
                    o.caja(1.02, 0.030, 0.046, "madera_obj", "nogal", r=0.004 if o.fino else 0)
            for z, h in ((0.105, 0.05), (0.965, 0.055)):
                with o.en(0, 0, z):
                    o.caja(0.47, 0.026, h, "madera_obj", "nogal", r=0.003 if o.fino else 0)
            with o.en(0, 0, 0.15):
                o.caja(0.472, 0.010, 0.82, "madera_obj", "#1c1f1e")
            with o.en(0, s * 0.0056, 0.56, rx=90, rz=0 if s < 0 else 180):
                o.lamina(0.468, 0.81, IMP, uv=ATLAS.uv("pizarra"))
    if o.fino:                                                 # bisagras y cadena
        for x in (-0.17, 0.17):
            with o.en(x, 0, 0.985):
                o.caja(0.06, 0.05, 0.004, "madera_obj", "#b8975a", r=0.001)


@objeto("servilletero_barra", "Organizador de barra: servilletas, popotes y agitadores", "servicio", medidas=(0.24, 0.14, 0.2), donde="sobre la barra, cada dos o tres bancos", max_tris=270, v=2)
def servilletero_barra(o):
    c = "#18181a"
    o.caja(0.24, 0.14, 0.010, "satinado", c, r=0.002)
    for x in (-0.1175, 0.020, 0.1175):
        with o.en(x, 0, 0.009):
            o.caja(0.005, 0.138, 0.092, "satinado", c, r=0.0012 if o.fino else 0)
    for y in (-0.0675, 0.0675):
        with o.en(0, y, 0.009):
            o.caja(0.24, 0.005, 0.092 if y > 0 else 0.066, "satinado", c, r=0.0012 if o.fino else 0)
    m = 14 if o.fino else 2                                    # las servilletas de papel, hoja por hoja
    for i in range(m):
        with o.en(-0.050 + 0.0010 * math.sin(i * 2.3), 0.0010 * math.cos(i * 1.7), 0.010 + i * 0.068 / m, rz=0.8 * math.sin(i * 3)):
            o.caja(0.120, 0.120, 0.066 / m - (0.0012 if o.fino else 0), "papel", "#f6f3ea")
    for i in range(9 if o.fino else 7):
        with o.en(0.045 + 0.014 * (i % 3) + 0.006 * (i // 3), -0.040 + 0.030 * (i // 3), 0.010, rx=6 * (i % 3 - 1), ry=5 * (i % 2)):
            _popote(o, 0.19, i, desde=0.080)


def _popote(o, alto, i, r=0.0031, desde=0.0):
    """Popote de papel: hueco, con su raya en espiral. `desde` = la altura donde empieza a verse; abajo va liso."""
    a, b = (("#f6f3ea", "turquesa"), ("turquesa", "#f6f3ea"), ("#1c1c1c", "#f6f3ea"), ("coral", "#f6f3ea"))[i % 4]
    if o.fino:                                                 # las dos tiras se enrollan una junto a otra, y cada vuelta cae en las mismas doce aristas: el filo sale limpio
        paso, m = 0.052 / 12, 12
        nv = int(round((alto - desde) / paso))
        z0 = alto - nv * paso
        if desde:
            o.revolucion([(r, 0), (r, z0)], "mate", m / lib.FINO, a)
        for u0, du, c in ((0, 7, a), (7, 5, b)):
            def tira(u, v, u0=u0, du=du):
                t = 2 * PI / m * (u0 + du * u + nv * v)
                return (r * math.cos(t), r * math.sin(t), z0 + nv * paso * v)
            o.rejilla(tira, du, nv, "mate", c)
        o.revolucion([(r, alto), (r * 0.80, alto), (r * 0.80, alto - 0.014)], "mate", m / lib.FINO, [mezcla(a, "#ffffff", 0.3), mezcla(a, "#ffffff", 0.2), mezcla(a, "#4a4640", 0.55)])
    else:
        o.cilindro(r, alto, "mate", 5, a)


@objeto("jarra_cafe", "Jarra térmica de café", "servicio", medidas=(0.2, 0.13, 0.25), donde="desayunos y estación de café", max_tris=350, v=2)
def jarra_cafe(o):
    gira(o, [(0.0550, 0, 1), (0.0620, 0.0020), (0.0645, 0.0080), (0.0650, 0.1200), (0.0620, 0.1560), (0.0530, 0.1880), (0.0480, 0.2080, 1)], "acero_cepillado", 14, 60)
    gira(o, [(0.0500, 0.2060, 1), (0.0505, 0.2180), (0.0480, 0.2270), (0.0360, 0.2340), (0.0160, 0.2370, 1), (0.0150, 0.2440), (0.0120, 0.2490), (0, 0.2500)], "negro", 12, 56)
    _asa(o, 0.0500, 0.055, 0.195, "negro", vuelo=0.0620, r=0.0074, xb=0.0640, boca=0.30, n=7 if o.fino else 5)
    if o.fino:                                                 # el cinturón negro que agarra el asa y las dos juntas prensadas del cuerpo
        gira(o, [(0.0648, 0.0440, 1), (0.0666, 0.0450), (0.0666, 0.0650), (0.0648, 0.0660, 1)], "negro", 14, 60)
        for z in (0.1290, 0.1330):
            o.revolucion([(0.0647, z - 0.0009), (0.0656, z), (0.0645, z + 0.0009)], "acero_cepillado", 60 / lib.FINO)
    canuto(o, [(-0.040, 0, 0.198), (-0.058, 0, 0.209), (-0.073, 0, 0.217)], [0.0140, 0.0100, 0.0070], "acero_cepillado", 6, n=6)


# ── Utensilios de bar ───────────────────────────────────────────────────────────────────────────────────
@objeto("coctelera", "Coctelera de tres piezas", "bar", medidas=(0.088, 0.088, 0.24), donde="estación del cantinero", max_tris=180, v=2)
def coctelera(o):
    gira(o, [(0.0290, 0, 1), (0.0325, 0.0012), (0.0345, 0.0060), (0.0385, 0.0600), (0.0430, 0.1300), (0.0438, 0.1480, 1), (0.0440, 0.1500), (0.0430, 0.1512, 1), (0.0436, 0.1530), (0.0410, 0.1680), (0.0320, 0.1850), (0.0235, 0.1935), (0.0215, 0.1975, 1), (0.0225, 0.1985), (0.0218, 0.2200), (0.0170, 0.2340), (0.0080, 0.2392), (0, 0.2400)], "acero_pulido", 14, 68, normal=0.0017, fino=0.00010)


@objeto("vaso_mezclador", "Vaso mezclador tallado con cuchara", "bar", medidas=(0.1, 0.1, 0.31), donde="estación del cantinero", max_tris=300, v=2)
def vaso_mezclador(o):
    n, t = 13, (16, 0.016, 0.098)

    def pico(P, N):
        k = np.clip((P[:, 2] - 0.140) / 0.012, 0, 1) ** 1.5 * np.clip(np.cos(np.arctan2(P[:, 1], P[:, 0]) - 1.2), 0, 1) ** 24
        return P * np.column_stack([1 + 0.11 * k, 1 + 0.11 * k, np.ones(len(k))]), N
    with retoca(o, "cristal", pico if o.fino else None):
        _cristal(o, [(4.35, 0), (4.7, 0.4), (4.75, 3.0), (4.75, 9.0), (4.75, 15.2)], [(0, 1.7), (3.9, 1.8), (4.3, 2.6), (4.35, 9.0), (4.4, 15.2)], n=n, nf=48, tallado=t)
    _liquido(o, [(0.0385, 0.0185), (0.0428, 0.026), (0.0433, 0.15)], "#b3401e", 0.42, lados(o, n, 48), mete=0.0003)
    _hielos(o, 4, 0.062, 0.050, 0.027)
    o.pon("cuchara_bar", 0.018, 0.004, 0.158, rx=82, rz=20)


@objeto("jigger", "Medidor doble (jigger)", "bar", medidas=(0.045, 0.045, 0.11), donde="estación del cantinero", max_tris=110, v=2)
def jigger(o):
    if o.fino:                                                 # dos conos que se funden en la cintura, con su raya de medida por dentro
        gira(o, [(0.0172, 0.0020, 1), (0.0190, 0.0000), (0.0197, 0.0006), (0.0195, 0.0016), (0.0172, 0.0150), (0.0128, 0.0320), (0.0086, 0.0440), (0.0070, 0.0500), (0.0084, 0.0565), (0.0126, 0.0700), (0.0180, 0.0880), (0.0216, 0.1030), (0.0225, 0.1090), (0.0222, 0.1099), (0.0214, 0.1094, 1), (0.0206, 0.1030), (0.0195, 0.0982, 1), (0.0198, 0.0978), (0.0194, 0.0974, 1), (0.0170, 0.0880), (0.0116, 0.0700), (0.0070, 0.0590), (0, 0.0570)], "acero_pulido", 13, 64, fino=0.00009)
        return
    torno(o, [(0.0182, 0.0008, 1), (0.0190, 0), (0.0196, 0.0008, 1), (0.0165, 0.0180), (0.0098, 0.0400), (0.0062, 0.0480), (0.0062, 0.0520), (0.0100, 0.0600), (0.0185, 0.0880), (0.0222, 0.1088, 1), (0.0225, 0.1096), (0.0218, 0.1100), (0.0212, 0.1090, 1), (0.0175, 0.0880), (0.0088, 0.0600), (0, 0.0560)], "acero_pulido", 13, 44, normal=0.0014)


@objeto("colador_coctel", "Colador de gusanillo", "bar", medidas=(0.108, 0.17, 0.016), donde="estación del cantinero", max_tris=250, v=2)
def colador_coctel(o):
    torno(o, [(0.0430, 0.0032, 1), (0.0450, 0.0030), (0.0455, 0.0042), (0.0440, 0.0050, 1), (0.0400, 0.0042), (0, 0.0042)], "acero_pulido", 16, 44, normal=0.0012)
    if o.fino:                                                 # las perforaciones del disco y el resorte de verdad
        for i in range(31):
            q, a = 0.0065 * math.sqrt(i), i * 2.4
            with o.en(q * math.cos(a), q * math.sin(a), 0.00425):
                o.revolucion([(0.0019, 0), (0.0015, 0.0003), (0, -0.0001)], "negro", 8 / lib.FINO)
        m = 46 * 10
        o.tubo([((0.0445 + 0.0050 * math.cos(b)) * math.cos(a), (0.0445 + 0.0050 * math.cos(b)) * math.sin(a), 0.0085 + 0.0050 * math.sin(b)) for a, b in ((math.radians(-58 + 296 * i / m), 2 * PI * 46 * i / m) for i in range(m + 1))], 0.00065, "acero_pulido", 3, tapas=False)
    else:
        o.revolucion([(0.0010, -0.0003), (0, -0.0003)], "negro", 6)
        o.tubo([(0.0445 * math.cos(a), 0.0445 * math.sin(a), 0.0085) for a in np.linspace(math.radians(-58), math.radians(238), 11)], 0.0050, "acero_pulido", 5)
    forja(o, [(-0.123, 0.0052, 0.0050, 0.0016), (-0.119, 0.0052, 0.0088, 0.0022), (-0.085, 0.0050, 0.0080, 0.0022), (-0.052, 0.0046, 0.0100, 0.0020), (-0.038, 0.0042, 0.0140, 0.0016)], "acero_pulido")
    for s in (-1, 1):                                          # orejitas que descansan en el vaso
        with o.en(s * 0.043, 0.012, 0.0042, rz=-s * 90):
            forja(o, [(0, 0, 0.0080, 0.0014), (0.008, 0, 0.0060, 0.0014), (0.011, 0, 0.0024, 0.0010)], "acero_pulido", n=2)


@objeto("cuchara_bar", "Cuchara de bar trenzada", "bar", medidas=(0.024, 0.305, 0.0115), donde="estación del cantinero", max_tris=130, v=2)
def cuchara_bar(o):
    if o.fino:                                                 # el vástago trenzado: dos hilos que se abrazan
        o.tubo([(0, -0.147, 0.0045), (0, -0.100, 0.0045)], 0.0019, "acero_pulido", 5, tapas=False)
        for s in (0, PI):
            m = 70
            o.tubo([(0.0010 * math.cos(s + i * 0.62), -0.102 + 0.166 * i / m, 0.0045 + 0.0010 * math.sin(s + i * 0.62)) for i in range(m + 1)], 0.0013, "acero_pulido", 3, tapas=False)
        o.tubo([(0, 0.062, 0.0045), (0, 0.112, 0.0045)], [0.0019, 0.0016], "acero_pulido", 5, tapas=False)
        for y in (-0.1010, 0.0630):                            # el nudo torneado donde nace y donde muere la trenza
            with o.en(0, y, 0.0045, rx=90):
                o.revolucion([(0.0018, -0.0034), (0.0026, -0.0026), (0.0029, -0.0012), (0.0024, 0), (0.0029, 0.0012), (0.0026, 0.0026), (0.0018, 0.0034)], "acero_pulido", 18 / lib.FINO, suave=80)
    else:
        o.tubo([(0, -0.147, 0.0045), (0, 0.112, 0.0045)], 0.0019, "acero_pulido", 5, tapas=False)
    from familias.mesa import _pala_cuchara
    _pala_cuchara(o, 0.110, 0.042, 0.024, 0.0040, 0.0056, "acero_pulido", g=0.0011)
    with o.en(0, -0.152, 0.0045, rx=90):
        torno(o, [(0, -0.006), (0.0030, -0.0045), (0.0042, 0), (0.0032, 0.0040), (0.0019, 0.0055)], "acero_pulido", 7, 18, normal=0.0008, suave=180)


@objeto("mortero_bar", "Mortero de madera para macerar", "bar", medidas=(0.04, 0.04, 0.22), donde="estación del cantinero: mojitos", max_tris=130, v=2)
def mortero_bar(o):
    with retoca(o, "madera_obj", veta=True):
        torno(o, [(0, 0, 1), (0.0165, 0, 1), (0.0190, 0.0020), (0.0196, 0.0180), (0.0175, 0.0380), (0.0125, 0.0600), (0.0112, 0.0900), (0.0128, 0.1450), (0.0158, 0.1850), (0.0162, 0.2040), (0.0130, 0.2160), (0.0060, 0.2198), (0, 0.2200)], "madera_obj", 11, 32, "olivo", normal=0.0017)
    if o.fino:
        for z in (0.0455, 0.0485):
            o.revolucion([(0.0163 - (z - 0.0455) * 0.2, z - 0.0007), (0.0154 - (z - 0.0455) * 0.2, z), (0.0161 - (z - 0.0455) * 0.2, z + 0.0007)], "madera_obj", 32 / lib.FINO, "#6a4a28")


@objeto("tabla_bar", "Tabla de corte con limones y cuchillo", "bar", medidas=(0.3, 0.2, 0.075), donde="estación del cantinero", max_tris=500, v=2)
def tabla_bar(o):
    _tabla(o, 0.3, 0.2, 0.018, "teca")
    with o.en(-0.085, 0.028, 0.018, rx=90, rz=35), o.en(0, 0.026, -0.028):
        _citrico(o, 0.026, "limon")
    with o.en(-0.045, -0.045, 0.018, rz=30):                    # media lima, con la cara al aire
        _media(o, 0.026, "lima")
    for i in range(4):
        with o.en(0.026 + i * 0.020, -0.042 + 0.008 * (i % 2), 0.0183 + (0.0016 * i if i else 0), rz=i * 37, ry=-5 if i else 0):
            _rueda(o, 0.0240 - 0.0008 * i, 0.0036, "limon")
    with o.en(0.055, 0.047, 0.018, rz=-76):                     # cabe entero en la tabla y no toca la fruta
        o.pon("cuchillo_mantequilla", 0, 0, 0, s=1.15)


def _tabla(o, w, h, g, c):
    """Tabla de madera maciza: cantos redondos y, de cerca, la canaleta para el jugo."""
    o.extrusion(rect_redondo(w, h, min(w, h) * 0.07, 6 if o.fino else 2), g, "madera_obj", c, bisel=0.0025)
    if o.fino:
        for q, cl in ((0.0, "#8a5c34"), (0.0022, "#5f3d20")):
            C = np.asarray(rect_redondo(w - 0.030 - q, h - 0.030 - q, min(w, h) * 0.05, 6)); D = np.asarray(rect_redondo(w - 0.038 + q, h - 0.038 + q, min(w, h) * 0.05 - 0.002, 6)); m = len(C)
            P = [(x, y, g + 0.0001 + q * 0.04) for x, y in C] + [(x, y, g + 0.0001 + q * 0.04) for x, y in D]
            o.malla(P, [t for i in range(m) for t in ((i, (i + 1) % m, m + (i + 1) % m), (i, m + (i + 1) % m, m + i))], "madera_obj", mezcla(c, cl, 0.55), 8)


def _media(o, r, piel):
    """Medio cítrico con la pulpa hacia arriba."""
    o.revolucion([(0, 0), (r * 0.50, r * 0.12), (r * 0.86, r * 0.46), (r, r * 0.92)], "comida", lados(o, 10, 36), piel, suave=180)
    with o.en(0, 0, r * 0.92 - r * 0.02):
        _rueda(o, r, r * 0.02, piel)


@objeto("exprimidor", "Exprimidor de limones", "bar", medidas=(0.075, 0.239, 0.048), donde="estación del cantinero y cocina", max_tris=300, v=2)
def exprimidor(o):
    c, c2 = "#a9c23c", "#c8d64e"
    for z0, s, cl in ((0.006, 1, c), (0.026, 1, c2)):          # dos cucharones que embonan
        with o.en(0, 0, z0):
            gira(o, [(0, 0), (0.0160, 0.0016), (0.0300, 0.0110), (0.0345, 0.0220, 1), (0.0378, 0.0228), (0.0385, 0.0245), (0.0375, 0.0260, 1), (0.0322, 0.0250), (0.0275, 0.0140), (0.0150, 0.0052), (0, 0.0040)], "satinado", 14, 56, cl)
    for z, cl, e in ((0.0290, c, -1), (0.0500, c2, 1)):        # mangos largos, con su canal
        if o.fino:
            mango(o, [(-0.192, z + 0.001 * e, 0.0100, 0.0078), (-0.160, z + 0.0006 * e, 0.0098, 0.0078), (-0.110, z, 0.0082, 0.0072), (-0.062, z, 0.0082, 0.0070), (-0.034, z, 0.0125, 0.0062)], "satinado", cl, remate=(True, False))
            continue
        forja(o, [(-0.192, z + 0.001 * e, 0.0040, 0.0040), (-0.188, z + 0.001 * e, 0.0090, 0.0068), (-0.120, z, 0.0092, 0.0074), (-0.060, z, 0.0082, 0.0070), (-0.034, z, 0.0120, 0.0064)], "satinado", cl)
    with o.en(0, 0.041, 0.038, ry=90):                         # la bisagra
        if o.fino:                                             # tres nudillos encontrados y su perno de acero remachado
            for a, b, q in ((-0.0120, -0.0045, c), (-0.0043, 0.0043, c2), (0.0045, 0.0120, c)):
                o.revolucion([(0, a), (0.0054, a), (0.0060, a + 0.0006), (0.0060, b - 0.0006), (0.0054, b), (0, b)], "satinado", 24 / lib.FINO, q)
            for s in (-1, 1):
                with o.en(0, 0, s * 0.0120, rx=0 if s > 0 else 180):
                    o.revolucion([(0.0030, 0), (0.0026, 0.0009), (0, 0.0013)], "satinado", 14 / lib.FINO, "#b9bcbc", suave=180)
        else:
            o.revolucion([(0, -0.012), (0.0060, -0.012), (0.0060, 0.012), (0, 0.012)], "satinado", 8, c)


@objeto("pala_hielo", "Pala para hielo", "bar", medidas=(0.085, 0.235, 0.045), donde="en el pozo de hielo de la barra", max_tris=250, v=2)
def pala_hielo(o):
    def f(u, v):
        a = (u - 0.5) * math.radians(196 - 46 * v)
        w = 0.040 + 0.0025 * v - 0.012 * (1 - v) ** 6
        y = -0.025 + 0.140 * v - 0.030 * abs(2 * u - 1) ** 2 * v
        return (w * math.sin(a), y, 0.0405 - w * math.cos(a) + 0.0006)
    tela(o, f, 22 if o.fino else 8, 10 if o.fino else 3, 0.0014, "acero_cepillado")
    if o.fino:                                                 # el respaldo, abombado y soldado a la canal; el mango hueco con su remate
        def atras(u, v):
            a = -1.71 + 3.42 * u
            k = 1 - v
            return (0.0284 * k * math.sin(a), -0.0250 - 0.0118 * (1 - k ** 4), 0.0411 - 0.0284 * math.cos(a) * k - 0.0058 * v)
        tela(o, atras, 20, 6, 0.0013, "acero_cepillado")
        with o.en(0, 0, 0):
            mango(o, [(-0.118, 0.0330, 0.0098, 0.0186), (-0.100, 0.0338, 0.0116, 0.0216), (-0.070, 0.0352, 0.0112, 0.0214), (-0.045, 0.0350, 0.0092, 0.0180), (-0.0371, 0.0349, 0.0096, 0.0184)], "acero_cepillado", None, k=18)
        return
    m = 7                                                      # el respaldo cierra la canal atrás
    for y, s in ((-0.0256, 1), (-0.0242, -1)):
        o.malla([(0, y, 0.036)] + [(0.0282 * math.sin(a), y, 0.0411 - 0.0282 * math.cos(a)) for a in np.linspace(-1.71, 1.71, m)], [(0, i, i + 1)[::s] for i in range(1, m)], "acero_cepillado", None, 8)
    canuto(o, [(0, -0.026, 0.030), (0, -0.040, 0.0345), (0, -0.075, 0.0350), (0, -0.105, 0.0335), (0, -0.118, 0.0325)], [0.0085, 0.0088, 0.0112, 0.0118, 0.0070], "acero_cepillado", 7, tapas=True)


@objeto("tapete_barra", "Tapete escurridor de barra", "bar", medidas=(0.45, 0.1, 0.012), donde="canto de trabajo de la barra", max_tris=80, v=2)
def tapete_barra(o):
    o.extrusion(rect_redondo(0.45, 0.1, 0.010, 5 if o.fino else 2), 0.0095, "mate", "#141416", bisel=0.0018)
    if o.fino:                                                 # los botones de hule, uno por uno
        for i in range(43):
            for j in range(8):
                with o.en(-0.2100 + i * 0.0100, -0.0350 + j * 0.0100, 0.0094):
                    o.malla([(-0.0032, -0.0032, 0), (0.0032, -0.0032, 0), (0.0032, 0.0032, 0), (-0.0032, 0.0032, 0), (0, 0, 0.0030)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], "mate", "#26262a", 180)
    else:
        with o.en(0, 0, 0.0096):
            o.caja(0.424, 0.076, 0.0018, "mate", "#1e1e21")


@objeto("caja_guarniciones", "Caja de guarniciones", "bar", medidas=(0.46, 0.15, 0.086), donde="estación del cantinero: limón, naranja, cerezas, aceitunas, hierbabuena", max_tris=1050, v=2)
def caja_guarniciones(o):
    c = "#18181a"
    for y, w in ((-0.0725, 0.005), (0.0725, 0.005)):
        with o.en(0, y, 0):
            o.caja(0.46, w, 0.072, "satinado", c, r=0.0015 if o.fino else 0)
    for i in range(7):
        with o.en(-0.2275 + i * 0.4550 / 6, 0, 0.0):
            o.caja(0.005 if i in (0, 6) else 0.0035, 0.142, 0.072 if i in (0, 6) else 0.069, "satinado", c)
    cosas = ("limon", "naranja", "#8a0f1e", "#6b7a2a", "#3f8a3a", "#f6f3ea")
    for i, q in enumerate(cosas):
        x = -0.1896 + i * 0.0758
        with o.en(x, 0, 0.040):                                # el fondo de acero de cada cajita
            o.lamina(0.0715, 0.140, "acero_cepillado")
        with o.en(x, 0, 0.0405):
            if i < 2:
                for k in range(6 if o.fino else 4):
                    m = 5 if o.fino else 3
                    with o.en(0.004 * (k % 2 * 2 - 1), -0.046 + k * 0.088 / m, 0.018, rx=58, rz=5 * (k % 3 - 1)):
                        _rueda(o, 0.024 if i == 0 else 0.030, 0.0042, q)
            elif i < 4:
                for k in range(26 if o.fino else 8):
                    m = (4, 7) if o.fino else (2, 4)
                    capa = k // (m[0] * (m[1] - 1)) if o.fino else 0
                    with o.en((k % m[0] - (m[0] - 1) / 2) * 0.066 / m[0] + 0.002 * math.sin(k * 5), (k // m[0] % m[1] - (m[1] - 1) / 2) * 0.132 / m[1] + 0.002 * math.cos(k * 3), 0.013 + 0.012 * capa + 0.002 * (k % 2), rz=k * 50, rx=70 + 20 * math.sin(k * 2)), o.en(0, 0, -0.0088):
                        _aceituna(o, q, i == 2)
            elif i == 4:
                for k in range(5 if o.fino else 3):
                    with o.en(0.010 * math.sin(k * 2), -0.040 + k * 0.080 / 4 if o.fino else -0.048 + k * 0.048, 0.012, rz=k * 40):
                        _hojas(o, 6, 0.030 if o.fino else 0.036, abre=0.95 if o.fino else 0.6, sube=8 if o.fino else 40)
                        if o.fino:
                            with o.en(0, 0, 0.005, rz=30):
                                _hojas(o, 5, 0.023, "#4a9a42", abre=0.95, sube=24)
                            with o.en(0, 0, 0.009, rz=70):
                                _hojas(o, 4, 0.013, "#6fb457", abre=1.0, sube=46)
            else:
                def cuchareada(P, N):                            # sal gruesa: el montón ya con una cucharada de menos
                    d = np.exp(-(((P[:, 0] - 0.008) / 0.013) ** 2 + ((P[:, 1] + 0.020) / 0.020) ** 2))
                    return arenilla(0.5)(P - np.column_stack([0 * d, 0 * d, 0.011 * d * np.clip(P[:, 2] / 0.012, 0, 1)]), N + 0.6 * np.column_stack([d * (P[:, 0] - 0.008) / 0.013, d * (P[:, 1] + 0.020) / 0.020, 0 * d]) * -1)
                if o.fino:
                    with retoca(o, "mate", cuchareada):
                        o.revolucion([(0.034 * (1 - k / 12), 0.025 * math.sin(PI / 2 * k / 12) ** 0.9) for k in range(13)], "mate", 44 / lib.FINO, q, sy=1.9, suave=180)
                else:
                    torno(o, [(0.034, 0, 1), (0.030, 0.010), (0.016, 0.021), (0, 0.025)], "mate", 9, 30, q, sy=1.9)


def _aceituna(o, c, cereza=False):
    r = 0.0088
    if not o.fino:
        o.esfera(r, "comida_brillo", 5, 3, c)
        return
    o.revolucion([(0, 0.001), (r * 0.5, 0.0004), (r * 0.92, r * 0.62), (r, r * 1.1), (r * 0.72, r * 1.85), (r * 0.26, r * (1.95 if cereza else 2.12)), (r * 0.20, r * (1.86 if cereza else 2.05)), (0, r * 1.84)], "comida_brillo", 12 / lib.FINO, [c, c, c, c, c, c, "#c8281c" if not cereza else c, "#c8281c" if not cereza else c], suave=180)
    if cereza:
        o.tubo([(0, 0, r * 1.8), (r * 0.3, 0, r * 2.9), (r * 1.1, 0, r * 3.7)], 0.0005, "comida_brillo", 3, "#5a2a1a", tapas=False)


@objeto("licuadora", "Licuadora de barra", "bar", medidas=(0.215, 0.19, 0.45), donde="barra: margaritas frozen y piñas coladas", max_tris=640, v=2)
def licuadora(o):
    m = 6 if o.fino else 2
    aros = [(0.168, 0.176, 0.020, 0.004), (0.172, 0.180, 0.024, 0.010), (0.166, 0.170, 0.030, 0.070), (0.140, 0.140, 0.040, 0.122), (0.118, 0.118, 0.050, 0.138), (0.104, 0.104, 0.050, 0.142)]
    aros = [aros[i] for i in (0, 2, 3, 5)] if not o.fino else [aros[0]] + [(w, h, r, z) for z, w, h, r in por_curva([(z, w, h, r) for w, h, r, z in aros[1:]], (0.010, 0.030, 0.050, 0.070, 0.084, 0.096, 0.107, 0.117, 0.126, 0.133, 0.138, 0.142))]
    C = [np.asarray(rect_redondo(w, h, r, m)) for w, h, r, _ in aros]; q = len(C[0])
    P = [(x, y, a[3]) for k, a in zip(C, aros) for x, y in k] + [(0, 0, 0.143)]
    T = [t for k in range(len(aros) - 1) for i in range(q) for t in ((k * q + i, k * q + (i + 1) % q, (k + 1) * q + (i + 1) % q), (k * q + i, (k + 1) * q + (i + 1) % q, (k + 1) * q + i))]
    o.malla(P, T + [((len(aros) - 1) * q + i, (len(aros) - 1) * q + (i + 1) % q, len(P) - 1) for i in range(q)], "satinado", "#1a1a1c", 60)
    if o.fino:
        for x in (-0.062, 0.062):
            for y in (-0.064, 0.064):
                with o.en(x, y, 0):
                    o.cilindro(0.012, 0.005, "negro", 14 / lib.FINO)
    with o.en(0, 0, 0.143):
        torno(o, [(0.052, 0, 1), (0.054, 0.004), (0.054, 0.016), (0.050, 0.020)], "negro", 12, 36)
        _cristal(o, [(4.9, 1.8), (5.4, 2.4), (6.1, 9.0), (7.0, 19.0), (7.5, 25.6)], [(0, 2.2), (4.5, 2.4), (5.1, 3.0), (5.8, 9.0), (6.7, 19.0), (7.2, 25.6)], n=12, nf=36)
        if o.fino:                                             # la escala de medidas, grabada en el vaso
            for i in range(7):
                z = 0.050 + 0.024 * i
                q, l = float(np.interp(z, (0.024, 0.090, 0.190, 0.256), (0.054, 0.061, 0.070, 0.075))) + 0.0002, 0.17 if i % 2 else 0.30
                P = [(math.cos(t) * q, math.sin(t) * q, z + d) for d in (0, 0.0012) for t in np.linspace(2.0, 2.0 + l, 5)]
                o.malla(P, [t for k in range(4) for t in ((k, k + 1, k + 6), (k, k + 6, k + 5))], "satinado", "#e9e9e4", 180)
        _liquido(o, [(0.0445, 0.0245), (0.0505, 0.030), (0.0575, 0.090), (0.0668, 0.190)], "#b8d86a", 0.74, lados(o, 12, 36), mete=0.0004)
        gira(o, [(0.0770, 0.250, 1), (0.0785, 0.2520), (0.0785, 0.2660), (0.0750, 0.2705, 1), (0.0400, 0.2720, 1), (0.0385, 0.2740), (0.0365, 0.2920), (0.0320, 0.2960), (0, 0.2970)], "negro", 13, 56)
        _asa(o, 0.0740, 0.050, 0.225, "negro", vuelo=0.0480, r=0.0085, n=8 if o.fino else 6, xb=0.0590, boca=0.35)
    with o.en(0, 0.083, 0.055, rx=-84):                        # perilla y palancas al frente
        torno(o, [(0.020, 0, 1), (0.020, 0.005), (0.0165, 0.012), (0.0150, 0.014, 1), (0, 0.014)], "acero_cepillado", 10, 32)
        for x in (-0.045, 0.045):
            with o.en(x, 0, 0):
                o.cilindro(0.0065, 0.004, "acero_cepillado", 7, bisel=0.001)
                o.cilindro(0.0026, 0.016, "acero_cepillado", 5)


@objeto("maquina_espresso", "Máquina de espresso de dos grupos", "bar", medidas=(0.74, 0.52, 0.52), donde="estación de café y contrabarra", max_tris=1910, v=2)
def maquina_espresso(o):
    with o.en(rz=180):                                          # el frente (lo que ve quien lo usa o lo mira) hacia +Y
        for x in (-0.29, 0.29):
            for y in (-0.15, 0.19):
                with o.en(x, y, 0):
                    torno(o, [(0.024, 0, 1), (0.024, 0.004), (0.015, 0.014), (0.015, 0.042)], "acero_pulido", 7, 24)
        with o.en(0, 0.115, 0.040):                             # el cuerpo: atrás la caldera, arriba la visera de los grupos
            o.caja(0.70, 0.27, 0.38, "acero_pulido", r=0.022)
        with o.en(0, -0.045, 0.285):
            o.caja(0.70, 0.28, 0.135, "acero_pulido", r=0.022)
        with o.en(0, -0.020, 0.085):
            o.caja(0.640, 0.010, 0.200, "satinado", "#1a1a1c")
        with o.en(0, -0.115, 0.040):                            # charola de goteo con su rejilla
            o.caja(0.66, 0.225, 0.040, "satinado", "#1a1a1c", r=0.006)
            for i in range(26 if o.fino else 5):
                m = 25 if o.fino else 4
                with o.en(-0.305 + 0.61 * i / m, 0, 0.040):
                    o.caja(0.010 if o.fino else 0.070, 0.200, 0.004, "acero_cepillado")
        for x in (-0.16, 0.16):
            with o.en(x, -0.120, 0):
                with o.en(0, 0, 0.222):                          # grupo, cazoleta y portafiltro con mango de madera negra
                    torno(o, [(0.0300, -0.022, 1), (0.0340, -0.020), (0.0345, 0.004, 1), (0.0400, 0.006), (0.0405, 0.030), (0.0360, 0.036, 1), (0.0360, 0.070)], "acero_cepillado", 12, 48)
                    o.revolucion([(0, -0.022), (0.0300, -0.022)], "acero_cepillado", lados(o, 12, 36))
                    canuto(o, [(0, -0.030, -0.006), (0, -0.060, -0.010), (0, -0.085, -0.014)], [0.0070, 0.0075, 0.0095], "acero_cepillado", 6)
                    canuto(o, [(0, -0.082, -0.0135), (0, -0.100, -0.0165), (0, -0.140, -0.023), (0, -0.172, -0.028)], [0.0105, 0.0135, 0.0145, 0.0085], "negro", 7, tapas=True)
                    for s in (-1, 1):
                        canuto(o, [(0, 0, -0.022), (s * 0.010, 0, -0.034), (s * 0.014, 0, -0.044)], 0.0045, "acero_cepillado", 5)
                with o.en(0, 0, 0.084):
                    o.pon("taza_espresso", 0, 0, 0, rz=200 if x < 0 else -20, ligero=not o.fino)
        for x in (-0.327, 0.327):                                # lanzas de vapor y sus llaves
            canuto(o, [(x, -0.165, 0.300), (x, -0.200, 0.285), (x * 0.995, -0.212, 0.220), (x * 0.97, -0.205, 0.120)], [0.0050, 0.0046, 0.0044, 0.0036], "acero_pulido", 6)
            with o.en(x, -0.186, 0.352, rx=90):
                torno(o, [(0.0060, 0, 1), (0.0060, 0.010), (0.0210, 0.014), (0.0215, 0.026), (0.0180, 0.031), (0, 0.032)], "negro", 9, 28)
        with o.en(0, -0.1855, 0.352, rx=90):                     # carátula: pantalla y dos manómetros
            o.lamina(0.150, 0.046, "luz_pantalla", "#5a3c18")
            for x, y, w, h in ((-0.046, 0.004, 0.030, 0.018), (0.004, 0.004, 0.030, 0.018), (0.052, 0.004, 0.022, 0.018), (0.0, -0.014, 0.124, 0.0022)) if o.fino else ():
                with o.en(x, y, 0.0006):                       # dos grupos, la caldera y su barra de temperatura
                    o.lamina(w, h, "luz_pantalla", "#f0b860")
            for x in (-0.165, 0.165):
                with o.en(x, 0, 0):
                    torno(o, [(0.0270, 0, 1), (0.0270, 0.006), (0.0235, 0.008, 1), (0.0230, 0.005, 1)], "acero_pulido", 12, 36)
                    o.revolucion([(0.0232, 0.005), (0, 0.005)], "porcelana", lados(o, 12, 36))
                    with o.en(0, 0, 0.0056, rz=40 if x < 0 else -25):
                        o.barrido([(-0.005, 0, 0.0009, 0.0004), (0.018, 0, 0.0003, 0.0004)], "satinado", k=1, color_="#a8221a")
            if o.fino:
                for x in (-0.095, -0.115, 0.095, 0.115):
                    with o.en(x, 0, 0):
                        o.cilindro(0.0065, 0.004, "acero_cepillado", 16 / lib.FINO, bisel=0.001)
        for i in range(10):                                      # las tazas calientitas de arriba, boca abajo
            with o.en(-0.285 + (i % 5) * 0.072 + 0.003 * math.sin(i * 3), 0.045 + (i // 5) * 0.075, 0.420):
                torno(o, [(0.0305, 0, 1), (0.0295, 0.014), (0.0250, 0.036), (0.0190, 0.046, 1), (0.0180, 0.050), (0.0165, 0.050, 1), (0.0150, 0.0475), (0, 0.0475)] if o.fino else [(0.0305, 0, 1), (0.0265, 0.034, 1), (0.0170, 0.049, 1), (0, 0.048)], "porcelana", 7, 30, normal=0.002)
        o.tubo([(x, y, 0.462) for x, y in np.asarray(rect_redondo(0.68, 0.36, 0.03, 4 if o.fino else 1)) + np.array([0, 0.045])], 0.0050, "acero_pulido", 5, cerrado=True)
        for x in (-0.31, 0.0, 0.31):
            for y in (-0.135, 0.225):
                with o.en(x, y, 0.415):
                    o.cilindro(0.0042, 0.047, "acero_pulido", 5, tapa=False)


@objeto("molino_cafe", "Molino de café", "bar", medidas=(0.2, 0.33, 0.55), donde="junto a la máquina de espresso", max_tris=580, v=2)
def molino_cafe(o):
    c = "#1a1a1c"
    with o.en(0, 0.02, 0):
        o.extrusion(rect_redondo(0.19, 0.29, 0.04, 6 if o.fino else 2), 0.030, "satinado", c, bisel=0.004)
    with o.en(0, 0.045, 0.028):
        o.extrusion(rect_redondo(0.150, 0.190, 0.045, 8 if o.fino else 3), 0.262, "satinado", c, bisel=0.012)
    with o.en(0, 0.045, 0.288):
        torno(o, [(0.056, 0, 1), (0.060, 0.003), (0.060, 0.016), (0.052, 0.020)], "acero_cepillado", 13, 40)
        _cristal(o, [(4.8, 1.8), (5.2, 2.6), (7.6, 9.0), (8.8, 14.0), (9.0, 22.6)], [(0, 1.9), (4.5, 2.0), (4.9, 2.8), (7.3, 9.1), (8.5, 14.0), (8.7, 22.6)], n=13, nf=38)

        with retoca(o, "satinado", arenilla(0.8) if o.fino else None):
            o.revolucion([(float(np.interp(z, (0.022, 0.047, 0.090, 0.118), (0.0465, 0.0560, 0.0705, 0.0790))), z) for z in np.linspace(0.022, 0.118, 17)] + [(0.060, 0.126), (0.040, 0.131), (0.020, 0.134), (0, 0.135)] if o.fino else [(0.0465, 0.022), (0.0705, 0.090), (0.0790, 0.118), (0, 0.135)], "satinado", lados(o, 13, 64), lambda P: np.array([mezcla("#1e0f08", "#5e371b", q ** 1.4) for q in np.random.default_rng(5).uniform(0, 1, len(P))]) if o.fino else np.array([mezcla("#2a160c", "#5a3318", 0.5 + 0.5 * math.sin(p[0] * 700) * math.sin(p[1] * 660 + p[2] * 500)) for p in P]))
        if o.fino:
            sorteo = np.random.default_rng(23)
            for i in range(96):                                  # granos sueltos sobre el montón: panza redonda y su raya
                q, a = 0.073 * math.sqrt((i + 0.5) / 96), i * 2.4 + 0.3 * math.sin(i * 5.0)
                g, inc, lado, tono = sorteo.uniform(0, 360), sorteo.uniform(-28, 28), sorteo.uniform(-30, 30), sorteo.uniform(0, 1)
                with o.en(q * math.cos(a), q * math.sin(a), 0.1340 - 2.4 * q * q + 0.0012 * tono, rz=g, rx=inc, ry=lado):
                    c1 = mezcla("#33190c", "#633a1c", tono)
                    o.barrido([(-0.0050, 0.0010, 0.0010, 0.0012), (-0.0032, 0.0018, 0.0030, 0.0036), (0.0, 0.0021, 0.0037, 0.0044), (0.0032, 0.0018, 0.0030, 0.0036), (0.0050, 0.0010, 0.0010, 0.0012)], "satinado", color_=c1)
                    if i % 2 == 0:
                        o.barrido([(-0.0040, 0.0033, 0.0002, 0), (0.0, 0.00435, 0.0005, 0), (0.0040, 0.0033, 0.0002, 0)], "satinado", k=1, color_="#160a05")
        torno(o, [(0.0915, 0.222, 1), (0.0925, 0.224), (0.0925, 0.236), (0.0890, 0.240, 1), (0.024, 0.242, 1), (0.022, 0.252), (0.017, 0.255), (0, 0.255)], "satinado", 13, 40, c)
    with o.en(0, -0.050, 0.200):                                 # boquilla, horquilla y botón
        canuto(o, [(0, 0.010, 0.020), (0, -0.030, 0.018), (0, -0.052, 0.002), (0, -0.055, -0.020)], [0.0190, 0.0180, 0.0150, 0.0120], "acero_cepillado", 7)
    for s in (-1, 1):
        canuto(o, [(s * 0.020, -0.045, 0.100), (s * 0.034, -0.075, 0.100), (s * 0.030, -0.112, 0.100)], 0.0042, "acero_cepillado", 5, tapas=True)
    with o.en(0, -0.125, 0.030):                                 # el portafiltro que espera
        o.lamina(0.090, 0.05, "acero_cepillado")


@objeto("torre_cerveza", "Torre de cerveza de barril con tres grifos", "bar", medidas=(0.3, 0.24, 0.53), donde="sobre la barra", max_tris=860, v=2)
def torre_cerveza(o):
    gira(o, [(0.0640, 0, 1), (0.0680, 0.0020), (0.0680, 0.0080), (0.0560, 0.0130, 1), (0.0470, 0.0220), (0.0415, 0.0500), (0.0400, 0.1500), (0.0415, 0.2700), (0.0470, 0.2950)], "laton", 16, 60)
    with o.en(0, 0, 0.32, ry=90):
        gira(o, [(0, -0.137), (0.0300, -0.1355), (0.0440, -0.1300), (0.0465, -0.1220, 1), (0.0465, 0.1220, 1), (0.0440, 0.1300), (0.0300, 0.1355), (0, 0.137)], "laton", 16, 60)
    for i, c in enumerate(("#d9b77a", "#1c1c1c", "coral")):
        x = (i - 1) * 0.09
        with o.en(x, -0.040, 0.320, rx=90):
            torno(o, [(0.0150, 0, 1), (0.0150, 0.008), (0.0100, 0.011), (0.0095, 0.024)], "acero_pulido", 9, 28)
        canuto(o, [(x, -0.050, 0.320), (x, -0.078, 0.320), (x, -0.092, 0.310), (x, -0.097, 0.285), (x, -0.099, 0.262)], [0.0095, 0.0105, 0.0095, 0.0075, 0.0068], "acero_pulido", 6)
        with o.en(x, -0.078, 0.328, rx=-10):
            torno(o, [(0.0055, 0, 1), (0.0055, 0.012), (0.0100, 0.018)], "acero_pulido", 7, 20)
            torno(o, [(0.0095, 0.017, 1), (0.0125, 0.024), (0.0135, 0.050), (0.0185, 0.110), (0.0195, 0.150), (0.0160, 0.176), (0.0080, 0.186), (0, 0.187)], "satinado", 9, 28, c)
            if o.fino:
                for z in (0.056, 0.060):
                    o.revolucion([(0.0143, z - 0.0008), (0.0151, z), (0.0144, z + 0.0008)], "laton", 28 / lib.FINO)
    with o.en(0, -0.092, 0):                                     # escurridor con ranuras
        o.extrusion(rect_redondo(0.30, 0.120, 0.012, 5 if o.fino else 2), 0.014, "acero_cepillado", bisel=0.002)
        for i in range(21 if o.fino else 0):
            with o.en(-0.130 + i * 0.013, 0, 0.0142):
                o.lamina(0.005, 0.092, "negro")
    if not o.fino:
        with o.en(0, -0.092, 0.0142):
            o.lamina(0.002, 0.002, "negro")


@objeto("cubeta_cervezas", "Cubeta de cervezas en hielo", "bar", medidas=(0.28, 0.26, 0.3), donde="mesas de la terraza, bar de alberca y club de playa", max_tris=1010, v=2)
def cubeta_cervezas(o):
    gira(o, [(0.0820, 0, 1), (0.0880, 0.0020), (0.0900, 0.0080), (0.1070, 0.0850), (0.1240, 0.1640, 1), (0.1285, 0.1670), (0.1300, 0.1715), (0.1280, 0.1755), (0.1240, 0.1745, 1), (0.1190, 0.1500)], "acero_cepillado", 16, 64, normal=0.0028)
    if o.fino:
        for z in (0.040, 0.046, 0.128, 0.134):
            r = 0.0900 + (z - 0.008) * 0.2185
            o.revolucion([(r - 0.0002, z - 0.0022), (r + 0.0014, z), (r + 0.0006, z + 0.0022)], "acero_cepillado", 64 / lib.FINO)
    _hielo_picado(o, 0.120, 0.148, 0.012, 14)
    _hielos(o, 8 if o.fino else 6, 0.17, 0.153, lado=0.028)
    for i in range(5):
        a = i * 2 * PI / 5 + 0.3
        o.pon("botella_cerveza" if i % 2 == 0 else "botella_cerveza_oscura", 0.040 * math.cos(a), 0.040 * math.sin(a), 0.060, rz=math.degrees(a) + 90, rx=15 + 3 * (i % 2), ligero=not o.fino)
    for s in (-1, 1):
        with o.en(s * 0.1235, 0, 0.152, ry=s * 90):
            o.cilindro(0.010, 0.005, "acero_cepillado", 9, bisel=0.001)
    canuto(o, [(0.1290, 0, 0.152), (0.1340, -0.014, 0.182), (0.1130, -0.038, 0.226), (0.0600, -0.054, 0.254), (0, -0.060, 0.262), (-0.0600, -0.054, 0.254), (-0.1130, -0.038, 0.226), (-0.1340, -0.014, 0.182), (-0.1290, 0, 0.152)], 0.0030, "acero_cepillado", 5)


@objeto("plato_limones", "Platito de limones y sal", "bar", medidas=(0.124, 0.125, 0.022), donde="con el tequila y la cerveza", max_tris=250, v=2)
def plato_limones(o):
    _plato(o, 0.13, 0.014, seg=12)
    for i in range(5):                                           # gajos recargados uno en otro, con la cáscara abajo
        with o.en(-0.034 + 0.016 * i, -0.014 + 0.004 * math.sin(i * 2), 0.0225, rz=78 + 9 * math.sin(i * 3), ry=0), o.en(rx=90), o.en(rz=-90 + 14 * math.sin(i * 2.2)):
            _gajo(o, 0.0185)
    with o.en(0.014, 0.027, 0.0043) if o.fino else o.en(0.018, 0.032, 0.0045):
        if o.fino:                                               # montoncito de sal de gusano: granos blancos, de chile y tostados
            az = np.random.default_rng(9)
            grano = [lib.color(c) for c in ("#efd9c6", "#e2b193", "#cf8563", "#e9c6ab", "#b8694a", "#f4e8da")]

            def monton(u, v):                                    # cuadrícula vuelta círculo: el grano sale parejo del centro a la orilla
                x, y = 2 * u - 1, 2 * v - 1
                a, b = x * math.sqrt(1 - y * y / 2), y * math.sqrt(1 - x * x / 2)
                q, g = math.hypot(a, b), math.atan2(b, a)
                k = 0.0185 * (1 + 0.07 * math.sin(3 * g + 0.5) + 0.05 * math.sin(5 * g))
                return (a * k, b * k * 0.80, 0.0088 * (1 - q ** 1.7) * (1 + 0.10 * math.sin(4 * a + 1) * math.cos(5 * b)))
            with retoca(o, "mate", arenilla(0.40)):
                o.rejilla(monton, 26, 26, "mate", lambda P: np.array([grano[k] for k in az.integers(0, 6, len(P))]))
            for i in range(34):                                  # granos que rodaron
                a, q = i * 2.4, 0.0165 + 0.0050 * az.random()
                with o.en(q * math.cos(a), q * 0.82 * math.sin(a), 0.0001, rz=i * 50):
                    o.malla([(-0.0005, -0.0004, 0), (0.0006, -0.0003, 0), (0, 0.0006, 0), (0, 0, 0.0008)], [(0, 1, 3), (1, 2, 3), (2, 0, 3)], "mate", ("#f4e8da", "#cf8563", "#e9c6ab")[i % 3], 10)
        else:
            torno(o, [(0.0205, 0, 1), (0.0170, 0.0045), (0.0080, 0.0088), (0, 0.0098)], "mate", 8, 34, lambda P: np.array([mezcla("#f6f3ea", "#c8552f", 0.30 + 0.25 * math.sin(p[0] * 300) * math.sin(p[1] * 280)) for p in P]), sy=0.8)


@objeto("frutero_citricos", "Frutero de cítricos", "bar", medidas=(0.26, 0.26, 0.15), donde="sobre la barra y en la cocina", max_tris=690, v=2)
def frutero_citricos(o):
    torno(o, [(0.0560, 0, 1), (0.0600, 0.0020), (0.0580, 0.0070), (0.0400, 0.0130), (0.0300, 0.0200), (0.0300, 0.0270), (0.0480, 0.0340), (0.0900, 0.0480), (0.1230, 0.0700, 1), (0.1290, 0.0760), (0.1295, 0.0790), (0.1260, 0.0800, 1), (0.1180, 0.0745), (0.0850, 0.0560), (0.0450, 0.0450), (0, 0.0420)], "madera_obj", 18, 48, "olivo", normal=0.003)
    for i, (r, a, d, c, z) in enumerate(((0.033, 0, 0.066, "naranja", 0.050), (0.032, 2.1, 0.069, "naranja", 0.051), (0.026, 4.2, 0.072, "limon", 0.054), (0.026, 1.05, 0.074, "lima", 0.054), (0.026, 3.15, 0.068, "limon", 0.053), (0.026, 5.25, 0.074, "lima", 0.054), (0.032, 0.6, 0.008, "naranja", 0.080))):
        with o.en(d * math.cos(a), d * math.sin(a), z + r, rz=i * 67, rx=70 + 40 * math.sin(i * 2)), o.en(0, 0, -r * 1.05):
            _citrico(o, r, c)


@objeto("popotero", "Vaso de popotes de papel", "bar", medidas=(0.071, 0.071, 0.207), donde="barra y bar de playa", max_tris=260, v=2)
def popotero(o):
    gira(o, [(0.0300, 0, 1), (0.0335, 0.0015), (0.0345, 0.0060), (0.0370, 0.1085, 1), (0.0375, 0.1100), (0.0362, 0.1108), (0.0350, 0.1090, 1), (0.0325, 0.0080), (0, 0.0060)], "acero_cepillado", 13, 56)
    for i in range(12 if o.fino else 9):
        a, q = i * 2.4, 0.004 + 0.0050 * math.sqrt(i)
        with o.en(q * math.cos(a), q * math.sin(a), 0.006, rx=-(1.5 + 4 * q / 0.02) * math.sin(a), ry=(1.5 + 4 * q / 0.02) * math.cos(a)):
            _popote(o, 0.197 + 0.004 * math.sin(i * 2), i, desde=0.090)


# Las bebidas servidas ya no se modelan aquí: son 131 y viven en data/bebidas.json (familias/bebidas.py). Las 21 de antes están en archivo/objetos/bebidas_v1.py.


# ── Cocina a la vista ───────────────────────────────────────────────────────────────────────────────────
def _mango_sarten(o, R, h, largo, mat, sube=0.030):
    """Mango de sartén colado: nace ancho y remachado a la pared, se angosta, y acaba en ojo para colgarlo."""
    if o.fino:
        mango(o, [(-R - largo, h + sube, 0.0118, 0.0064), (-R - largo * 0.86, h + sube * 0.96, 0.0124, 0.0084), (-R - largo * 0.66, h + sube * 0.80, 0.0112, 0.0086), (-R - largo * 0.34, h + sube * 0.42, 0.0088, 0.0074), (-R - 0.012, h - 0.006, 0.0125, 0.0060), (-R + 0.006, h - 0.013, 0.0190, 0.0046)], mat, k=12, n=3)
        with o.en(0, -R - largo + 0.013, h + sube - 0.0002, rx=1.5):    # el ojo: orilla redonda y hueco
            o.revolucion([(0.0062, 0.0026), (0.0054, 0.0040), (0.0044, 0.0034), (0.0040, 0.0020)], mat, 16 / lib.FINO, suave=180)
            o.revolucion([(0.0043, 0.0032), (0, 0.0032)], "negro" if mat != "negro" else mat, 16 / lib.FINO)
        return
    forja(o, [(-R - largo, h + sube, 0.0060, 0.0050), (-R - largo + 0.006, h + sube, 0.0118, 0.0074), (-R - largo * 0.72, h + sube * 0.86, 0.0120, 0.0086), (-R - largo * 0.34, h + sube * 0.42, 0.0088, 0.0074), (-R - 0.012, h - 0.006, 0.0125, 0.0060), (-R + 0.006, h - 0.013, 0.0190, 0.0046)], mat)


def _sarten(o, d, h, mat, mango=0.2, mango_mat=None, dentro=None):
    R = d / 2
    gira(o, [(R * 0.76, 0, 1), (R * 0.80, 0.0014), (R * 0.88, h * 0.30), (R * 0.965, h * 0.80), (R, h - 0.001, 1), (R - 0.0010, h + 0.0008), (R - 0.0040, h - 0.0010, 1), (R * 0.945 - 0.003, h * 0.78), (R * 0.86 - 0.003, h * 0.30), (R * 0.78, 0.0046), (0, 0.0040)], mat, 18, 68)
    _mango_sarten(o, R, h, mango, mango_mat or mat)
    _remaches(o, [(x, -R + 0.010, h - 0.012) for x in (-0.010, 0.010)], mango_mat or mat)
    if dentro:
        dentro(o, R * 0.78)


@objeto("sarten", "Sartén de acero con verduras salteadas", "cocina", medidas=(0.28, 0.5, 0.085), donde="fuegos de la cocina a la vista", max_tris=560, v=2)
def sarten(o):
    def salteado(o, r):
        _salsa(o, r, 0.0055, "#c98a2a", "#e8b82a", 1)
        for i in range(34 if o.fino else 9):                    # tiras de pimiento, ejote y cebolla con su curva
            m = 34 if o.fino else 9
            a, q = i * 2.4, r * 0.82 * math.sqrt((i + 0.4) / m)
            c = ("#c8281c", "#e8b82a", "#3f8a3a", "#f0e0b0", "#d9601c")[i % 5]
            with o.en(q * math.cos(a), q * math.sin(a), 0.0125 + 0.006 * (i % 3) * (1 - q / r), rz=i * 50, rx=12 * math.sin(i * 1.7)):
                L = 0.020 + 0.005 * (i % 2)
                forja(o, [(-L, 0.0015, 0.0030, 0.0030), (-L * 0.4, 0.0040, 0.0040, 0.0038, 0, 0.0020), (L * 0.4, 0.0040, 0.0040, 0.0038, 0, 0.0020), (L, 0.0010, 0.0028, 0.0030)], "comida_brillo", c, k=(2, 3), n=2)
    _sarten(o, 0.28, 0.05, "acero_cepillado", dentro=salteado)


@objeto("sarten_hierro", "Sartén de hierro con rib eye", "cocina", medidas=(0.3, 0.5, 0.08), donde="parrilla de la cocina a la vista", max_tris=390, v=2)
def sarten_hierro(o):
    def carne(o, r):
        with o.en(0, 0, 0.005, rz=25):
            nu, nv = (40, 9) if o.fino else (13, 3)

            def bife(u, v):                                       # rib eye: riñón grueso, dorado, con su orilla de grasa
                a = 2 * PI * u
                q = 1 + 0.13 * math.cos(2 * a) - 0.12 * math.cos(3 * a + 0.8) + 0.03 * math.sin(5 * a)
                b = PI * v
                s, z = math.sin(b) ** 0.45, 0.0125 - 0.0125 * math.copysign(abs(math.cos(b)) ** 0.7, math.cos(b))
                w = 0.0008 * math.sin(9 * q * s * math.cos(a)) * math.sin(8 * s * math.sin(a)) if o.fino else 0
                return (0.071 * q * s * math.cos(a), 0.052 * q * s * math.sin(a), z + (w if v > 0.5 else 0))

            def tono(P):
                sal = []
                for x, y, z in P:
                    d = math.hypot(x / 0.071, y / 0.052)
                    c = mezcla("#7a3f22", "#4a2212", 0.5 + 0.5 * math.sin(x * 70 + 2 * math.sin(y * 60)))
                    sal.append(mezcla(c, "#d8b070", 0.75) if d > 0.98 and 0.004 < z < 0.021 and y > 0 else c)
                return np.array(sal)
            o.rejilla(bife, nu, nv, "comida_brillo", tono)
            for i in range(5):                                    # las marcas de la parrilla
                with o.en(-0.044 + 0.022 * i, 0, 0.0246, rz=-28):
                    l = (0.026, 0.036, 0.040, 0.036, 0.026)[i]
                    o.barrido([(-l, 0, 0.0008, 0.0008), (0, 0.0006, 0.0026, 0.0016), (l, 0, 0.0008, 0.0008)], "comida_brillo", k=1, color_="#1c0d07")
        with o.en(0.078, 0.060, 0.006, rz=40):
            _hojas(o, 5, 0.040, "#3a6a2a", abre=0.4)
        for i, (x, y) in enumerate(((-0.070, 0.070), (-0.045, 0.083))):
            with o.en(x, y, 0.005, rz=70 * i, rx=80):
                torno(o, [(0, -0.011), (0.0080, -0.007), (0.0092, 0.0), (0.0052, 0.009), (0.0014, 0.015), (0, 0.016)], "comida", 7, 20, "#e9d9ae", suave=180)
        if o.fino:                                                # granos de sal y mantequilla derretida
            with o.en(-0.020, 0.010, 0.0305, rz=12):
                o.mullido(0.022, 0.018, 0.007, "comida_brillo", "#f3df8e", r=0.003, n=(3, 3, 1), infla=0.001)
    _sarten(o, 0.3, 0.045, "hierro", mango=0.18, dentro=carne)


def _olla(o, d, h, mat, dentro=None, asas=True, seg=16):
    R = d / 2
    gira(o, [(R * 0.90, 0, 1), (R * 0.97, 0.0018), (R, 0.0100), (R, h - 0.0050, 1), (R + 0.0030, h - 0.0010), (R + 0.0036, h + 0.0016), (R + 0.0010, h + 0.0030), (R - 0.0024, h, 1), (R - 0.0030, h * 0.70)], mat, seg, 68, normal=0.0014)
    if dentro:
        with o.en(0, 0, h * 0.79):
            _salsa(o, R - 0.003, 0, dentro, "#f0c890", 2)
    if asas:
        for s in (-1, 1):
            canuto(o, [(s * (R - 0.001), -0.036, h * 0.77), (s * (R + 0.014), -0.035, h * 0.785), (s * (R + 0.028), -0.024, h * 0.80), (s * (R + 0.032), 0, h * 0.805), (s * (R + 0.028), 0.024, h * 0.80), (s * (R + 0.014), 0.035, h * 0.785), (s * (R - 0.001), 0.036, h * 0.77)], [0.0062, 0.0046, 0.0046, 0.0052, 0.0046, 0.0046, 0.0062], mat, 5)
            if o.fino:
                for y in (-0.036, 0.036):
                    with o.en(s * (R + 0.0004), y, h * 0.77, ry=s * 90):
                        o.revolucion([(0.0110, 0), (0.0100, 0.0020), (0, 0.0028)], mat, 16 / lib.FINO)


@objeto("olla", "Olla de acero con caldo", "cocina", medidas=(0.32, 0.256, 0.163), donde="fuegos de la cocina a la vista", max_tris=390, v=2)
def olla(o):
    _olla(o, 0.25, 0.16, "acero_cepillado", dentro="#c8742a")


@objeto("olla_barro", "Olla de barro con frijoles", "cocina", medidas=(0.31, 0.3, 0.43), donde="cocina a la vista y estación del comal", max_tris=650, v=2)
def olla_barro(o):
    def humo(P):                                                  # el barro se ahúma de abajo
        return np.array([mezcla("barro", "#2a1812", max(0.0, 0.72 - p[2] / 0.12) + 0.08 * math.sin(7 * math.atan2(p[1], p[0]) + p[2] * 60)) for p in P])
    torno(o, [(0.066, 0, 1), (0.078, 0.003), (0.118, 0.035), (0.146, 0.090), (0.143, 0.145), (0.118, 0.190), (0.099, 0.210), (0.101, 0.224), (0.114, 0.238, 1), (0.1165, 0.243), (0.112, 0.246), (0.106, 0.242, 1), (0.093, 0.224), (0.090, 0.208), (0.100, 0.192)], "loza", 17, 52, humo)
    for s in (-1, 1):
        canuto(o, [(s * 0.128, -0.024, 0.176), (s * 0.143, -0.018, 0.190), (s * 0.150, 0, 0.196), (s * 0.143, 0.018, 0.190), (s * 0.128, 0.024, 0.176)], [0.0095, 0.0075, 0.0072, 0.0075, 0.0095], "loza", 6, "barro")
    _salsa(o, 0.099, 0.196, "#3a1e16", "#5a2a1c", 3)
    if o.fino:
        for i in range(60):
            q, a = 0.088 * math.sqrt((i + 0.5) / 60), i * 2.4
            with o.en(q * math.cos(a), q * math.sin(a), 0.1972, rz=i * 77):
                o.barrido([(-0.0062, 0, 0.0006, 0.001), (0, 0.0012, 0.0036, 0.0046, 0, 0.0008), (0.0062, 0, 0.0006, 0.001)], "comida_brillo", color_=("#3a1c14", "#4a241a", "#2c1510")[i % 3])
    with o.en(0.03, 0, 0.2, rx=-50, rz=20):
        o.pon("cucharon", 0, -0.12, 0)


@objeto("cacerola_cobre", "Cacerola de cobre con salsa", "cocina", medidas=(0.207, 0.41, 0.105), donde="fuegos de la cocina a la vista", max_tris=310, v=2)
def cacerola_cobre(o):
    _olla(o, 0.2, 0.09, "cobre", dentro="mole", asas=False)
    with o.en(0, 0, -0.004):
        _mango_sarten(o, 0.098, 0.080, 0.205, "laton", 0.026)
    _remaches(o, [(x, -0.104, 0.064) for x in (-0.011, 0.011)], "laton")


@objeto("cucharon", "Cucharón", "cocina", medidas=(0.09, 0.335, 0.075), donde="cocina a la vista", max_tris=160, v=2)
def cucharon(o):
    forja(o, [(-0.168, 0.0560, 0.0040, 0.0020), (-0.164, 0.0570, 0.0090, 0.0028), (-0.120, 0.0660, 0.0082, 0.0032), (0.000, 0.0600, 0.0050, 0.0040), (0.066, 0.0455, 0.0058, 0.0034), (0.0762, 0.0340, 0.0085, 0.0018), (0.0812, 0.0215, 0.0060, 0.0010)], "acero_cepillado")
    with o.en(0, 0.12, 0):
        gira(o, [(0, 0), (0.0180, 0.0026), (0.0350, 0.0140), (0.0435, 0.0310), (0.0450, 0.0385, 1), (0.0438, 0.0392), (0.0428, 0.0375, 1), (0.0410, 0.0300), (0.0325, 0.0150), (0.0165, 0.0042), (0, 0.0018)], "acero_cepillado", 13, 56)


@objeto("espatula", "Espátula de cocina", "cocina", medidas=(0.08, 0.345, 0.045), donde="plancha y parrilla", max_tris=100, v=2)
def espatula(o):
    if o.fino:
        mango(o, [(-0.172, 0.0400, 0.0130, 0.0150), (-0.130, 0.0384, 0.0134, 0.0154), (-0.080, 0.0344, 0.0118, 0.0134), (-0.050, 0.0311, 0.0112, 0.0125), (-0.036, 0.0296, 0.0100, 0.0112)], "satinado", "#1c1c1c", k=16, largo=0.95)
        gira_ = [(0.0104, 0.0116), (0.0108, 0.0122), (0.0108, 0.0122), (0.0100, 0.0112)]       # casquillo entre el mango y el cuello
        mango(o, [(-0.0385 + 0.0022 * i, 0.0298 - 0.0014 * i, w, t) for i, (w, t) in enumerate(gira_)], "acero_cepillado", None, k=16, n=1, remate=(False, False), suave=40)
    else:
        forja(o, [(-0.172, 0.0400, 0.0070, 0.0090), (-0.167, 0.0400, 0.0125, 0.0140), (-0.110, 0.0370, 0.0132, 0.0150), (-0.050, 0.0310, 0.0112, 0.0125), (-0.036, 0.0296, 0.0098, 0.0110)], "satinado", "#1c1c1c")
    forja(o, [(-0.040, 0.0300, 0.0070, 0.0034), (0.010, 0.0210, 0.0062, 0.0030), (0.044, 0.0070, 0.0080, 0.0024), (0.056, 0.0042, 0.0290, 0.0018), (0.066, 0.0036, 0.0330, 0.0016), (0.160, 0.0016, 0.0395, 0.0013), (0.172, 0.0013, 0.0385, 0.0006)], "acero_cepillado", n=3)
    if o.fino:
        for x in (-0.018, 0.0, 0.018):                            # ranuras
            with o.en(x, 0.110, 0.0037, rx=-1.2):
                o.lamina(0.0050, 0.060, "satinado", "#0c0c0d")
        _remaches(o, [(0, y, 0.0400) for y in (-0.150,)] + [(0, -0.060, 0.0382)], "acero_cepillado", 0.0032)


@objeto("pinzas_cocina", "Pinzas de cocina", "cocina", medidas=(0.05, 0.3, 0.024), donde="plancha, parrilla y comal", max_tris=200, v=2)
def pinzas_cocina(o):
    lomo = [(-0.142 - 0.0065 * math.sin(a), 0.0068 * math.cos(a)) for a in np.linspace(0, PI, 9 if o.fino else 5)]
    der = [tuple(p) for p in _pasa([(0.110, 0.0205), (0.040, 0.0190), (-0.060, 0.0115), (-0.142, 0.0068)], 4 if o.fino else 1)]
    an = [0.020] * len(der) + [0.016] * (len(lomo) - 2) + [0.020] * len(der)
    with o.en(0, 0, 0.0115, ry=90):
        o.cinta(der + lomo[1:-1] + [(y, -x) for y, x in der[::-1]], an, 0.0013, "acero_cepillado")
    for s in (-1, 1):                                             # las palas onduladas de la punta
        with o.en(s * 0.0205, 0.108, 0.0115, ry=90):
            m = 9 if o.fino else 3
            if o.fino:                                        # concha de seis ondas: la orilla va recortada y cada onda sigue como canal
                def concha(u, v, s=s):
                    x = 2 * u - 1
                    y = -0.004 + v * (0.036 + 0.0135 * math.sqrt(max(0.0, 1 - 0.96 * x * x)) + 0.0011 * math.cos(x * 5.5 * PI) * min(1.0, 1.4 - abs(x)))
                    w = 0.0100 + 0.0020 * math.sin(PI * min(1.0, v * 1.15))
                    return (x * w, y, -s * (0.0085 * v ** 2.2 + 0.00055 * math.cos(x * 5.5 * PI) * v ** 1.5) + s * 0.0016 * x * x * v + s * 0.024 * y * (1 - v) ** 2)
                tela(o, concha, 22, 9, 0.0013, "acero_cepillado")
                continue

            def pala(u, v, s=s):
                a = PI * v / 2
                w = 0.0118 * (1 if v < 0.62 else math.sqrt(max(0.0, 1 - ((v - 0.62) / 0.385) ** 2)))
                x = (2 * u - 1) * w
                return (x, 0.044 * v + 0.0012 * math.cos((2 * u - 1) * 9) * (v > 0.8), -s * (0.0065 * v ** 2 + (0.0009 * math.sin(v * 34) if o.fino else 0)) + s * 0.10 * x * x / 0.012)
            tela(o, pala, 6 if o.fino else 2, m, 0.0013, "acero_cepillado")


@objeto("batidor", "Batidor de globo", "cocina", medidas=(0.068, 0.3, 0.068), donde="cocina a la vista", max_tris=320, v=2)
def batidor(o):
    with o.en(0, 0, 0.034, rx=-90):
        torno(o, [(0, -0.152), (0.0060, -0.1505), (0.0092, -0.1440), (0.0100, -0.1100), (0.0088, -0.0600), (0.0074, -0.0350, 1), (0.0080, -0.0330), (0.0080, -0.0270), (0.0050, -0.0240), (0, -0.0238)], "acero_cepillado", 10, 30)
    m = 7 if o.fino else 4
    for i in range(m):
        with o.en(0, 0, 0.034, ry=180 / m * i):
            r = 0.034 - 0.0012 * (i % 3)
            canuto(o, [(0.0040, -0.030, 0), (0.0120, 0.010, 0), (r * 0.86, 0.060, 0), (r, 0.100, 0), (r * 0.62, 0.137, 0), (0, 0.1480 + 0.0006 * i, 0), (-r * 0.62, 0.137, 0), (-r, 0.100, 0), (-r * 0.86, 0.060, 0), (-0.0120, 0.010, 0), (-0.0040, -0.030, 0)], 0.00095 if o.fino else 0.0011, "acero_pulido", 3, n=4 if o.fino else 3)
    if o.fino:                                                 # el casquillo que muerde los alambres y el ojo para colgarlo
        with o.en(0, 0, 0.034, rx=-90):
            o.revolucion([(0.0081, -0.0345), (0.0088, -0.0335), (0.0088, -0.0315), (0.0081, -0.0305), (0.0081, -0.0290), (0.0088, -0.0280), (0.0086, -0.0262), (0.0060, -0.0238)], "acero_cepillado", 30 / lib.FINO)


@objeto("cuchillo_chef", "Cuchillo de chef", "cocina", medidas=(0.052, 0.335, 0.02), donde="sobre la tabla de la cocina", max_tris=140, v=2)
def cuchillo_chef(o):
    from familias.mesa import _hoja_filo, _seccion_hoja
    z = 0.0100
    if o.fino:                                                 # forjado completo: cachas con panza, virola y hoja que cae al filo en una sola curva
        mango(o, [(-0.168, z, 0.0150, 0.0180, 0, 0.0070), (-0.146, z, 0.0154, 0.0194, 0, 0.0082), (-0.110, z, 0.0124, 0.0182, 0, 0.0112), (-0.076, z, 0.0122, 0.0186, 0, 0.0120), (-0.053, z, 0.0122, 0.0172, 0, 0.0120)], "satinado", "#1a1a1c", k=18, largo=0.75)
        mango(o, [(-0.0535, z, 0.0125, 0.0176, 0, 0.0120), (-0.0500, z, 0.0128, 0.0176, 0, 0.0118), (-0.0440, z, 0.0132, 0.0120, 0, 0.0110), (-0.0385, z, 0.0140, 0.0052, 0, 0.0100), (-0.0350, z, 0.0142, 0.0036, 0, 0.0098)], "acero_pulido", None, k=16, n=2, remate=(False, False))
        c = [(-0.0400, 0.0238, -0.0236, 0.0034), (-0.0300, 0.0238, -0.0250, 0.0032), (0.0300, 0.0234, -0.0240, 0.0027), (0.0900, 0.0212, -0.0172, 0.0021), (0.1300, 0.0172, -0.0072, 0.0016), (0.1540, 0.0122, 0.0016, 0.0011), (0.1670, 0.0074, 0.0070, 0.0005)]
        hoja = por_curva(c, (-0.0400, -0.0350, -0.0300, -0.0100, 0.0150, 0.0400, 0.0650, 0.0880, 0.1080, 0.1250, 0.1390, 0.1500, 0.1580, 0.1635, 0.1670))
        anillos(o, [_seccion_hoja(e, z, 0.0042) for e in hoja], "acero_pulido", None, 24)
        q = lambda x, y: (x, y, z + 0.00172)                   # la marca de la casa, grabada al ácido junto al talón: el cerro y dos rayas de mar
        o.malla([q(0.0118, -0.0190), q(0.0118, 0.0010), q(0.0158, -0.0072), q(0.0144, -0.0092), q(0.0186, -0.0124)], [(0, 3, 1), (0, 4, 3), (1, 3, 2)], "satinado", "#6a6e72", 180)
        for x in (0.0102, 0.0092):
            o.malla([q(x, -0.0190), q(x, 0.0010), q(x + 0.0004, 0.0010), q(x + 0.0004, -0.0190)], [(0, 2, 1), (0, 3, 2)], "satinado", "#6a6e72", 180)
        for y, x in ((-0.146, 0.0082), (-0.107, 0.0113), (-0.069, 0.0120)):
            for s in (1, -1):
                with o.en(x, y, z + s * 0.0091, rx=0 if s > 0 else 180):
                    o.revolucion([(0.0036, 0), (0.0033, 0.0007), (0.0018, 0.0009), (0, 0.0009)], "acero_pulido", 16 / lib.FINO)
        return
    forja(o, [(-0.168, z, 0.0080, 0.0110, 0, 0.0090), (-0.163, z, 0.0135, 0.0165, 0, 0.0085), (-0.140, z, 0.0150, 0.0190, 0, 0.0090), (-0.100, z, 0.0118, 0.0180, 0, 0.0118), (-0.062, z, 0.0122, 0.0185, 0, 0.0120), (-0.052, z, 0.0120, 0.0170, 0, 0.0120)], "satinado", "#1a1a1c")
    forja(o, [(-0.054, z, 0.0122, 0.0172, 0, 0.0120), (-0.046, z, 0.0126, 0.0160, 0, 0.0116), (-0.036, z, 0.0136, 0.0050, 0, 0.0102)], "acero_pulido", n=2)
    hoja = [(-0.040, 0.0238, -0.0240, 0.0034), (0.030, 0.0232, -0.0236, 0.0026), (0.090, 0.0205, -0.0165, 0.0020), (0.135, 0.0150, -0.0040, 0.0014), (0.167, 0.0030, 0.0020, 0.0006)]
    _hoja_filo(o, hoja, z, "acero_pulido", bisel=0.004)


def _picado(o, n, r, cs, lado=0.006, alto=0.016, mat="comida", sem=0, sy=0.8):
    """Montoncito de picado: cubitos sueltos de cerca; de lejos, el montón."""
    c = lib.color(cs[0])

    def desigual(P, N):
        k = 1 + 0.10 * np.sin(4 * np.arctan2(P[:, 1], P[:, 0]) + sem)
        return P * np.column_stack([k, k, np.ones(len(k))]), N
    with retoca(o, mat, desigual):
        o.revolucion([(r, 0), (r * 0.55, alto * 0.66), (0, alto)] if not o.fino else [(r * 0.90, 0), (r * 0.56, alto * 0.50), (r * 0.27, alto * 0.76), (0, alto * 0.86)], mat, lados(o, 9, 20), [mezcla(c, "#2a2010", q) for q in ((0.0, 0.0, 0.0) if not o.fino else (0.25, 0.18, 0.12, 0.1))], sy=sy)
    if o.fino:
        for i in range(n):
            q, a = math.sqrt((i + 0.5) / n), i * 2.4 + sem
            h = alto * (1 - q) ** 0.8 * 0.95
            with o.en(r * 1.02 * q * math.cos(a), r * 1.02 * sy * q * math.sin(a), h, rz=i * 61, rx=35 * math.sin(i * 1.9), ry=30 * math.sin(i * 2.7)):
                l = lado * (0.75 + 0.35 * math.sin(i * 3.7) ** 2)
                o.caja(l, l * (0.6 + 0.5 * (i % 2)), l * 0.6, mat, cs[i % len(cs)])


@objeto("tabla_cortar", "Tabla de cocina con picado", "cocina", medidas=(0.46, 0.32, 0.09), donde="mesa de trabajo de la cocina a la vista", max_tris=450, v=2)
def tabla_cortar(o):
    _tabla(o, 0.46, 0.32, 0.03, "olivo")
    with o.en(-0.125, 0.045, 0.03):
        _picado(o, 90, 0.056, ("#f3ecdc", "#e9dcc8", "#f7f2e6"), 0.0072, 0.020)                      # cebolla picada
    with o.en(0.005, 0.082, 0.03):
        _picado(o, 90, 0.046, ("#3f8a3a", "#57a548", "#2f6a2a"), 0.0058, 0.015, sem=1)                 # cilantro
    with o.en(-0.020, -0.070, 0.0295):
        _jitomate(o, 0.034)
    with o.en(0.062, -0.052, 0.0295):                              # medio jitomate con su corte
        o.revolucion([(0, 0.0), (0.016, 0.0008), (0.029, 0.0120), (0.033, 0.0270)], "comida_brillo", lados(o, 10, 28), "#c8281c", suave=180)
        o.revolucion([(0.033, 0.027), (0.0315, 0.0280), (0.0265, 0.0282), (0.0150, 0.0278), (0, 0.0284)] if o.fino else [(0.033, 0.027), (0, 0.0282)], "comida_brillo", lados(o, 10, 28), ["#c8281c", "#d8402c", "#e8705a", "#d9543c", "#f0a890"] if o.fino else "#d9543c")
        for i in range(15 if o.fino else 0):                       # celdillas con semillas
            a, q = 2 * PI * (i // 3) / 5 + 0.22 * (i % 3 - 1), 0.0195 + 0.0030 * (i % 2)
            with o.en(q * math.cos(a), q * math.sin(a), 0.0284, rz=math.degrees(a) - 90):
                o.barrido([(-0.0022, 0, 0.0002, 0.0004), (0, 0.0002, 0.0012, 0.0008), (0.0022, 0, 0.0002, 0.0004)], "comida_brillo", color_="#f2d890")
    with o.en(-0.150, -0.085, 0.0295, rz=30):
        _aguacate(o, 0.030)
    with o.en(0.170, 0.0, 0.0302, rz=-6):
        o.pon("cuchillo_chef", 0, 0, 0)


def _molcajete(o, d=0.2, dentro="salsa_roja"):
    """Molcajete de basalto: labrado a golpe, tres patas en cono y la cazuela gruesa."""
    R = d / 2

    def golpe(P, N):
        a = np.arctan2(P[:, 1], P[:, 0]); b = 2 * PI / 0.017
        q = np.sin(a * 13 + P[:, 2] * b) * np.sin(P[:, 2] * b * 0.8 + 3 * np.sin(a * 5))
        k = 1 + 0.008 * q + 0.008 * np.sin(3 * a + 1)
        return P * np.column_stack([k, k, np.ones(len(a))]), N + 0.16 * np.column_stack([np.cos(a * 13 + P[:, 2] * b), np.sin(a * 11 - P[:, 2] * b), q])
    with retoca(o, "piedra_obj", golpe if o.fino else None):
        torno(o, [(0, 0.030), (R * 0.42, 0.031), (R * 0.72, 0.042), (R * 0.92, 0.070), (R * 0.985, 0.098, 1), (R * 0.965, 0.1045), (R * 0.90, 0.1060), (R * 0.855, 0.1020, 1), (R * 0.74, 0.074), (R * 0.48, 0.056), (0, 0.050)], "piedra_obj", 15, 64, "basalto", suave=75)
        for i in range(3):
            a = i * 2 * PI / 3 + 0.5
            with o.en(R * 0.62 * math.cos(a), R * 0.62 * math.sin(a), 0, rz=math.degrees(a), ry=-7):
                torno(o, [(0.0135, 0, 1), (0.0160, 0.0020), (0.0190, 0.0180), (0.0270, 0.0480)], "piedra_obj", 8, 28, "basalto")
    if dentro:
        _salsa(o, R * 0.80, 0.0830, "#a5281a" if o.fino and dentro == "salsa_roja" else dentro, "#e8c23a", 1)


@objeto("molcajete", "Molcajete con salsa martajada", "cocina", medidas=(0.2, 0.2, 0.14), donde="cocina a la vista y mesas con platos mexicanos", max_tris=440, v=2)
def molcajete(o):
    _molcajete(o)
    with o.en(0.028, 0.018, 0.082, rx=55, rz=30):
        torno(o, [(0, -0.002), (0.0150, 0.001), (0.0240, 0.0110), (0.0258, 0.0260), (0.0215, 0.0480), (0.0165, 0.0680), (0.0105, 0.0770), (0, 0.0790)], "piedra_obj", 10, 40, "#46464a", suave=120)


@objeto("comal", "Comal de barro con tortillas", "cocina", medidas=(0.5, 0.5, 0.036), donde="estación de tortillas de la cocina a la vista", max_tris=390, v=2)
def comal(o):
    torno(o, [(0.190, 0, 1), (0.215, 0.0050), (0.242, 0.0210), (0.249, 0.0320, 1), (0.2495, 0.0350), (0.2440, 0.0360, 1), (0.2300, 0.0265), (0.1950, 0.0150), (0.1200, 0.0110), (0, 0.0100)], "loza", 22, 64,
          lambda P: np.array([mezcla("#8a4a34", "#1e1410", min(1.0, max(0.0, 1.35 - math.hypot(p[0], p[1]) / 0.19)) * 0.92 + 0.05 * math.sin(9 * math.atan2(p[1], p[0]))) for p in P]), normal=0.003)
    for i, (x, y) in enumerate(((-0.095, 0.070), (0.095, 0.085), (-0.040, -0.095), (0.115, -0.070))):
        with o.en(x, y, 0.0118 + 0.0004 * i, rz=i * 40):
            _tortilla(o, 0.070, i + 2, cerca=True)


@objeto("prensa_tortillas", "Prensa de tortillas", "cocina", medidas=(0.242, 0.316, 0.237), donde="estación de tortillas", max_tris=610, v=2)
def prensa_tortillas(o):
    n = lados(o, 15, 52)
    with o.en(0, -0.03, 0):
        for x in (-0.07, 0.07):
            for y in (-0.06, 0.06):
                with o.en(x, y, 0):
                    o.cilindro(0.012, 0.012, "hierro", 5, tapa=False)
        o.revolucion(perfil(o, [(0, 0.010, 1), (0.110, 0.010, 1), (0.1150, 0.0125), (0.1150, 0.0235), (0.1120, 0.0260, 1), (0, 0.0260)], normal=0.0012), "hierro", n)
    with o.en(0, 0.088, 0.030, rx=-62), o.en(0, -0.115, 0):
        o.revolucion(perfil(o, [(0, 0, 1), (0.1110, 0, 1), (0.1150, 0.0022), (0.1150, 0.0130), (0.1110, 0.0160, 1), (0.0900, 0.0165), (0.0850, 0.0130, 1), (0, 0.0130)], normal=0.0012), "hierro", n)
        for a in (0, 90):                                          # costillas de la tapa
            with o.en(0, 0, 0.012, rz=a + 45):
                o.caja(0.165, 0.009, 0.0065, "hierro", r=0.0022 if o.fino else 0)
    for x in (-0.030, 0.030):                                      # bisagra
        with o.en(x, 0.090, 0.024, ry=90):
            o.revolucion([(0, -0.012), (0.009, -0.012), (0.009, 0.012), (0, 0.012)], "hierro", lados(o, 8, 20))
    canuto(o, [(0, -0.142, 0.022), (0, -0.158, 0.040), (0, -0.168, 0.090), (0, -0.172, 0.150)] + ([(0, -0.1723, 0.1545), (0, -0.1725, 0.1565)] if o.fino else []), [0.0090, 0.0075, 0.0075, 0.0110] + ([0.0092, 0.0050] if o.fino else []), "hierro", 10 if o.fino else 7, tapas=True)
    for i in range(5 if o.fino else 4):                             # testales de masa
        with o.en(*((0.074, -0.198), (0.103, -0.168), (0.064, -0.158), (0.101, -0.128), (0.036, -0.190))[i], 0, rz=i * 40):      # junto a la prensa, sin encajarse en el plato
            torno(o, [(0.010, 0, 1), (0.0180, 0.0050), (0.0195, 0.0140), (0.0150, 0.0260), (0.0060, 0.0315), (0, 0.0320)], "comida", 6, 22, "#ecd9a0", suave=180)


@objeto("especiero", "Frascos de especias y chiles secos", "cocina", medidas=(0.433, 0.077, 0.129), donde="repisa de la cocina a la vista", max_tris=730, v=2)
def especiero(o):
    for i, c in enumerate(("#8a1e14", "#c9a03a", "#3a2a1a", "#6a7a2a", "#b8501e")):
        with o.en(-0.176 + i * 0.088, 0, 0):
            _cristal(o, [(3.6, 0), (3.95, 0.3), (4.0, 0.9), (4.0, 8.2), (3.8, 9.0), (3.35, 9.6), (3.35, 10.4)], [(0, 0.45), (3.4, 0.5), (3.72, 1.0), (3.72, 8.2), (3.5, 8.9), (3.05, 9.5), (3.05, 10.4)], n=10, nf=30, tol=0.00036, piso=False)
            h = 0.056 + 0.010 * math.sin(i * 2.3)

            def grano(P, N, i=i):
                return arenilla(0.16, i)(P + np.column_stack([0 * P[:, 0], 0 * P[:, 0], (P[:, 2] > h * 0.9) * 0.0018 * np.sin(P[:, 0] * 120 + i)]), N)
            with retoca(o, "comida", grano if o.fino else None):
                o.revolucion([(0.0365, 0.0062)] + [(0.0368, 0.0062 + (h - 0.0062) * q) for q in (0.25, 0.5, 0.75, 1.0)] + [(0.024, h + 0.0014), (0.012, h + 0.002), (0, h + 0.002)] if o.fino else [(0.0365, 0.006), (0.0368, h), (0, h + 0.002)], "comida", lados(o, 10, 30), lambda P, c=c, i=i: np.array([mezcla(c, "#f0e0b0" if i in (1, 4) else "#1a0c06", 0.16 + 0.07 * math.sin(p[2] * 330 + i)) for p in P]))        # capas de molienda, como se fue llenando
            for k in range(26 if o.fino else 0):               # encima quedan las hojuelas y semillas más gruesas
                q, a = 0.031 * math.sqrt((k + 0.5) / 26), k * 2.4 + i
                with o.en(q * math.cos(a), q * math.sin(a), h + 0.0012, rz=k * 71, rx=24 * math.sin(k * 1.9), ry=20 * math.sin(k * 2.7)):
                    o.caja(0.0042 + 0.0018 * math.sin(k * 3.1), 0.0030, 0.0012, "comida", mezcla(c, "#f0e0b0" if k % 3 else "#1a0c06", 0.10 + 0.05 * (k % 4)))
            torno(o, [(0.0300, 0.094, 1), (0.0345, 0.1035), (0.0355, 0.1060), (0.0352, 0.1230), (0.0325, 0.1280, 1), (0, 0.1285)], "madera_obj", 10, 30, "corcho", normal=0.0017)


@objeto("tazon_acero", "Tazón de acero con preparación", "cocina", medidas=(0.24, 0.24, 0.1), donde="mesa de trabajo de la cocina a la vista", max_tris=330, v=2)
def tazon_acero(o):
    gira(o, [(0.0450, 0, 1), (0.0580, 0.0040), (0.0860, 0.0260), (0.1080, 0.0620), (0.1150, 0.0930, 1), (0.1190, 0.0940), (0.1200, 0.0965), (0.1180, 0.0980), (0.1140, 0.0960, 1), (0.1066, 0.0630), (0.0846, 0.0270), (0.0500, 0.0055)], "acero_pulido", 18, 72)
    _salsa(o, 0.1065, 0.0660, "aguacate", "#e8f0c0", 2)
    if o.fino:
        with o.en(0.02, 0.01, 0.066):
            _picado(o, 84, 0.050, ("#8fa53c", "#c8281c", "#f3ecdc", "#3f8a3a", "#d8402c"), 0.0058, 0.009, mat="comida_brillo")


@objeto("insertos_cocina", "Insertos de mise en place", "cocina", medidas=(0.53, 0.33, 0.066), donde="línea fría de la cocina a la vista", max_tris=330, v=2)
def insertos_cocina(o):
    m = "acero_cepillado"
    for y, w in ((-0.160, 0.010), (0.160, 0.010), (0.0, 0.012)):
        with o.en(0, y, 0):
            o.caja(0.53, w, 0.064, m, r=0.002 if o.fino else 0)
    for i in range(4):
        with o.en(-0.258 + i * 0.172, 0, 0):
            o.caja(0.014 if i in (0, 3) else 0.012, 0.32, 0.0635, m)
    cs = (("jitomate", "#a8221a", "#e0503a"), ("#f3ecdc", "#e9dcc8", "#fbf6ea"), ("#3f8a3a", "#57a548", "#2f6a2a"), ("aguacate", "#a8c05a", "#6f8a34"), ("queso", "#f9f2d6", "#e8d8a4"), ("#c8742a", "#e09a4a", "#a85a1c"))
    for i, c in enumerate(cs):
        with o.en(-0.172 + (i % 3) * 0.172, -0.080 + (i // 3) * 0.160, 0.040):
            o.lamina(0.158, 0.146, m)
            mat = "comida_brillo" if i in (0, 3, 5) else "comida"
            nu = 12 if o.fino else 4

            def monte(u, v, i=i):
                x, y = u - 0.5, v - 0.5
                return (x * 0.158, y * 0.146, 0.004 + 0.020 * (1 - (2 * x) ** 4) * (1 - (2 * y) ** 4) + 0.0025 * math.sin(x * 17 + i) * math.sin(y * 19 + 2 * i))
            o.rejilla(monte, nu, nu, mat, mezcla(c[0], "#20140a", 0.22 if o.fino else 0.0))
            for k in range(70 if o.fino else 0):
                q, a = math.sqrt((k + 0.5) / 70) * 0.47, k * 2.4 + i
                u, v = 0.5 + q * math.cos(a) * (1 + 0.18 * abs(math.sin(2 * a))), 0.5 + q * math.sin(a) * (1 + 0.18 * abs(math.sin(2 * a)))
                with o.en(*monte(min(0.97, max(0.03, u)), min(0.97, max(0.03, v))), rz=k * 61, rx=30 * math.sin(k * 1.9), ry=30 * math.sin(k * 2.7)):
                    o.caja(0.0115, 0.0085, 0.0065, mat, c[k % 3])


@objeto("trapo_cocina", "Trapo de cocina doblado", "cocina", medidas=(0.16, 0.24, 0.022), donde="canto de la mesa de trabajo y hombro del cocinero", max_tris=100, v=2)
def trapo_cocina(o):
    pano_doblado(o, 0.16, 0.24, 3, 0.0052, "#f1ece0", sem=2.0, onda=0.0011)
    for y in (-0.083, -0.070, 0.070, 0.083):                       # las rayas tejidas cruzan la última capa
        w = 0.0085 if abs(y) > 0.08 else 0.0035
        with o.en(0, y, 0.0006):
            def cima(x, yy, y=y):                                  # la misma ondulación del paño, para que la raya vaya tejida y no encima
                q = y + yy
                return (0.0026 + 2 * 0.0060) * (1 + 0.06 * math.sin(q * 9 + 2.0)) + 0.0026 + (0.0011 * abs(math.sin(x * 52 + q * 21 + 2.0) + 0.6 * math.sin(q * 47 - x * 30 + 4.0)) if o.fino else 0)
            o.lamina(0.156, w, "textil", "turquesa", nx=16 if o.fino else 1, ny=2 if o.fino else 1, f=cima)


GAS = ("#1230b4", "#1f55e6", "#4f86f4", "#f08a34", "#ff9c3e")        # la flama de gas, de la salida a la punta


@objeto("parrilla_fuegos", "Parrilla de cuatro fuegos encendidos", "cocina", medidas=(0.8, 0.64, 0.066), donde="empotrada en la barra de la cocina a la vista", max_tris=920, v=2)
def parrilla_fuegos(o):
    o.caja(0.8, 0.62, 0.028, "acero_cepillado", r=0.004)
    for i in range(4):
        x, y = (i % 2 - 0.5) * 0.38, (i // 2 - 0.5) * 0.28
        with o.en(x, y, 0.028):
            torno(o, [(0.082, 0, 1), (0.076, 0.0022), (0.050, 0.0030), (0.046, 0.0120, 1), (0.0460, 0.0130), (0.0420, 0.0165), (0.0360, 0.0175, 1), (0, 0.0180)], "hierro", 13, 40, normal=0.0016)
            if o.fino:                                             # quemador: el realce del acero alrededor, el anillo con sus salidas de gas y la bujía
                o.revolucion([(0.1040, 0.0002), (0.1010, 0.0016), (0.0970, 0.0018), (0.0940, 0.0004)], "acero_cepillado", 56 / lib.FINO)
                with retoca(o, "acero_cepillado", estrias(30, 0.0009, 0.0036, 0.0100)):
                    o.revolucion([(0.0490, 0.0030), (0.0482, 0.0036), (0.0480, 0.0068), (0.0478, 0.0100), (0.0462, 0.0108)], "acero_cepillado", 90 / lib.FINO)
                with o.en(0.0580, 0.0060, 0.0024):
                    o.revolucion([(0.0024, 0), (0.0024, 0.0060), (0.0011, 0.0068), (0.0008, 0.0104), (0, 0.0108)], "acero_cepillado", 12 / lib.FINO)
            if o.fino:                                             # corona de flamitas de gas: azules desde la salida, con la punta naranja
                for k in range(30):
                    with o.en(rz=12 * k), o.en(0.0455, 0, 0.0105, ry=48):
                        o.revolucion([(0, 0), (0.0019, 0.0024), (0.0017, 0.0068), (0.0009, 0.0102), (0, 0.0126 + 0.0016 * math.sin(k * 3.1))], "luz_pantalla", 5 / lib.FINO, GAS, suave=180)
            else:                                                  # de lejos, nueve lenguas con el mismo azul y la misma punta, por las dos caras
                P, T = [], []
                for q in range(9):
                    for g, r, z in ((-20, 0.0465, 0.0105), (20, 0.0465, 0.0105), (9, 0.0525, 0.0180), (-9, 0.0525, 0.0180), (0, 0.0570, 0.0236 + 0.0016 * (q % 2))):
                        w = math.radians(40 * q + g); P.append((r * math.cos(w), r * math.sin(w), z))
                    T += [(5 * q + i, 5 * q + j, 5 * q + k) for a, b, c in ((0, 1, 2), (0, 2, 3), (3, 2, 4)) for i, j, k in ((a, b, c), (a, c, b))]
                o.malla(P, T, "luz_pantalla", np.array([lib.color(GAS[k]) for _ in range(9) for k in (1, 1, 2, 2, 3)]), 180)
    for sx in (-1, 1):                                             # dos rejillas de hierro colado, cada una sobre dos fuegos
        with o.en(sx * 0.19, 0, 0.028):
            for y in (-0.272, 0.0, 0.272):
                with o.en(0, y, 0.022):
                    o.caja(0.340, 0.011, 0.013, "hierro", r=0.002 if o.fino else 0)
            for x in (-0.165, 0.165):
                with o.en(x, 0, 0.022):
                    o.caja(0.011, 0.545, 0.013, "hierro", r=0.002 if o.fino else 0)
                for y in (-0.268, 0.268) if o.fino else ():
                    with o.en(x, y, 0):
                        o.caja(0.011, 0.011, 0.024, "hierro")
            for y0 in (-0.14, 0.14):
                for a in (0, 90, 180, 270):
                    with o.en(0, y0, 0.0245, rz=a), o.en(0.0980, 0, 0):
                        if o.fino:                                 # dedos de hierro colado: se adelgazan hacia el fuego y rematan en redondo
                            l = 0.064 if a % 180 == 0 else 0.037
                            o.extrusion([(-l, -0.0030), (-l + 0.0016, -0.0038), (l, -0.0050), (l, 0.0050), (-l + 0.0016, 0.0038), (-l, 0.0030)], 0.0125, "hierro", bisel=0.0016)
                        else:
                            o.caja(0.128 if a % 180 == 0 else 0.074, 0.0085, 0.0125, "hierro")
    for i in range(4):
        with o.en(-0.3 + i * 0.2, -0.308, 0.014, rx=90):
            torno(o, [(0.0140, 0, 1), (0.0140, 0.003, 1), (0.0120, 0.004), (0.0110, 0.018), (0.0090, 0.0205, 1), (0, 0.0205)], "negro", 9, 28, normal=0.0012)
            if o.fino:
                with o.en(0, 0.0045, 0.0206):
                    o.caja(0.0016, 0.009, 0.0008, "acero_cepillado")


@objeto("plancha", "Plancha con tacos al momento", "cocina", medidas=(0.7, 0.52, 0.11), donde="cocina a la vista", max_tris=670, v=2)
def plancha(o):
    o.caja(0.7, 0.5, 0.05, "acero_cepillado", r=0.004)
    for x, y, w, h in ((0, 0.236, 0.69, 0.006), (-0.342, 0.02, 0.006, 0.43), (0.342, 0.02, 0.006, 0.43)):      # salpicadera
        with o.en(x, y, 0.048):
            o.caja(w, h, 0.040, "acero_cepillado", r=0.0015 if o.fino else 0)
    with o.en(0, 0.01, 0.049):
        o.caja(0.66, 0.43, 0.012, "hierro", r=0.002)
    for i in range(6):
        with o.en(-0.22 + (i % 3) * 0.16, 0.1 - (i // 3) * 0.15, 0.0612, rz=i * 23):
            _tortilla(o, 0.060, i)
            c = ("#8a3a1e", "#a8501e", "#6a2a18")[i % 3]
            with o.en(0, 0, 0.0028):
                _picado(o, 26, 0.040, (c, mezcla(c, "#e8a060", 0.35), mezcla(c, "#1c0a06", 0.3)), 0.011, 0.013, mat="comida_brillo", sem=i, sy=0.75)
                if o.fino:
                    for k in range(12):
                        q, a = 0.026 * math.sqrt((k + 0.5) / 12), k * 2.4 + i
                        with o.en(q * math.cos(a), q * 0.75 * math.sin(a), 0.0155 - 0.25 * q, rz=k * 50):
                            o.caja(0.0045, 0.0035, 0.0018, "comida", ("#f7f2e6", "#3f8a3a")[k % 2])
    with o.en(0.26, -0.02, 0.0615, rz=10):
        o.pon("espatula", 0, 0, 0)


@objeto("trompo_pastor", "Trompo de pastor con su piña", "cocina", medidas=(0.42, 0.42, 0.85), donde="esquina de la cocina a la vista: se ve desde el salón", max_tris=980, v=2)
def trompo_pastor(o):
    with o.en(rz=180):                                              # el frente (lo que ve quien lo usa o lo mira) hacia +Y
        torno(o, [(0.198, 0, 1), (0.2000, 0.003), (0.2020, 0.026), (0.2045, 0.032), (0.2020, 0.036), (0.1960, 0.032, 1), (0.1880, 0.012), (0, 0.010)], "acero_cepillado", 20, 60)
        o.cilindro(0.006, 0.84, "acero_pulido", 6)
        nu, nv = (76, 66) if o.fino else (17, 12)

        def carne(u, v):                                            # bistecs encimados: cada capa sale distinto y la orilla se dora
            a, z = 2 * PI * u, 0.085 + 0.545 * v
            r = float(np.interp(v, (0, 0.05, 0.25, 0.55, 0.80, 0.93, 1.0), (0.045, 0.078, 0.100, 0.132, 0.154, 0.150, 0.095)))
            f = v * 19
            k = int(f)
            capa = 0.0065 * math.sin(k * 2.4 + 2 * a + 0.6 * math.sin(3 * a + k)) - 0.0050 * abs(2 * (f - k) - 1) ** 3
            corte = -0.010 * max(0.0, math.cos(a + 2.1)) ** 3 * (0.35 + v)      # por aquí ya cortó el taquero
            r += (capa if o.fino else 0.4 * capa) + corte + 0.0018 * math.sin(17 * a + 5 * v * 19)
            return (r * math.cos(a), r * math.sin(a), z)

        def dorado(P):
            sal = []
            for x, y, z in P:
                a, v = math.atan2(y, x), (z - 0.085) / 0.545
                q = 0.5 + 0.5 * math.sin(v * 19 * 2 * PI + 1.5)
                c = mezcla("#b8481a", "#7a2410", 0.55 * q + 0.25 * math.sin(5 * a + 13 * v) ** 2)
                c = mezcla(c, "#2c0f07", max(0.0, math.sin(3 * a + 23 * v) * math.sin(7 * a - 31 * v) - 0.35) * 1.1)
                sal.append(mezcla(c, "#e0883a", 0.45 * max(0.0, math.cos(a + 2.1)) ** 3))
            return np.array(sal)
        o.rejilla(carne, nu, nv, "comida_brillo", dorado)
        o.revolucion([(0.098, 0.629), (0.05, 0.632), (0, 0.632)], "comida_brillo", lados(o, 17, 40), "#8a3216")
        if o.fino:                                                  # el último bistec, que no llega parejo a la orilla, y la cebolla que perfuma la carne
            def bistec(u, v):
                a = 2 * PI * u
                r = 0.092 * (1 + 0.07 * math.sin(3 * a + 1) + 0.05 * math.sin(5 * a)) * v
                return (r * math.cos(a), r * math.sin(a), 0.6385 - 0.0125 * v ** 5 + 0.0016 * math.sin(6 * a + 9 * v) * v)
            o.rejilla(bistec, 44, 7, "comida_brillo", lambda P: np.array([mezcla(mezcla("#b8481a", "#d9742e", 0.5 + 0.5 * math.sin(p[0] * 95 + 2 * math.sin(p[1] * 70))), "#4a1a0c", 0.75 * max(0.0, math.hypot(p[0], p[1]) / 0.092 - 0.82) / 0.2) for p in P]))
            o.revolucion([(0.050, 0.6340), (0.0535, 0.6420), (0.0480, 0.6500), (0.0300, 0.6540), (0, 0.6545)], "comida_brillo", 40 / lib.FINO, lambda P: np.array([mezcla("#f1e6d2", "#c98a4a", 0.35 + 0.30 * math.sin(p[2] * 900) + 0.15 * math.sin(3 * math.atan2(p[1], p[0]))) for p in P]), suave=180)
        with o.en(0, 0, 0.640 if o.fino else 0.628):                # la piña, con sus ojos en espiral
            def ojos(P, N):
                a = np.arctan2(P[:, 1], P[:, 0])
                q = np.cos(8 * a + P[:, 2] * 230) * np.cos(8 * a - P[:, 2] * 230)
                k = 1 + 0.035 * q
                return P * np.column_stack([k, k, np.ones(len(a))]), N + 0.45 * np.column_stack([-np.sin(a) * np.sin(16 * a), np.cos(a) * np.sin(16 * a), np.sin(P[:, 2] * 460)])
            ph = 0.104
            with retoca(o, "comida", ojos if o.fino else None):
                o.revolucion([(0.058 * math.sin(math.acos(max(-1, min(1, 1 - 2 * (0.10 + 0.84 * i / (18 if o.fino else 5)))))) ** 0.62, ph * i / (18 if o.fino else 5)) for i in range((18 if o.fino else 5) + 1)] + [(0, ph)], "comida", lados(o, 11, 48),
                             lambda P: np.array([mezcla("#d8982a", "#7a5a1c", 0.5 - 0.5 * math.cos(8 * math.atan2(p[1], p[0]) + p[2] * 230) * math.cos(8 * math.atan2(p[1], p[0]) - p[2] * 230)) for p in P]), suave=110)
            with o.en(0, 0, ph - 0.002):
                for k, (n, l) in enumerate(((7, 0.085), (6, 0.105), (5, 0.115)) if o.fino else ((7, 0.105),)):
                    with o.en(rz=26 * k):
                        for i in range(n):
                            with o.en(0, 0, 0.004 * k, rz=360 * i / n, rx=38 + 15 * k + 5 * math.sin(i * 2)):
                                o.barrido([(0, 0, 0.009, 0, -0.002), (l * 0.45, 0.004, 0.0075, 0, -0.002), (l * 0.85, -0.002, 0.003, 0, 0), (l, -0.010, 0.0003, 0)], "comida", k=2 if o.fino else 1, color_=("#4a7a2a", "#5f8f3c", "#3a6426")[(i + k) % 3])
        with o.en(0, 0.20, 0.034):                                  # el quemador: marco, parrillas al rojo y su reja
            o.caja(0.30, 0.028, 0.62, "hierro", r=0.004)
            for i in range(4):
                with o.en(0, -0.0145, 0.085 + i * 0.148, rx=90):
                    o.lamina(0.250, 0.118, "luz_vela")
                    for k in range(11 if o.fino else 0):
                        with o.en(-0.115 + k * 0.023, 0, 0.0015):
                            o.caja(0.0032, 0.122, 0.0024, "hierro")
                    for k in range(5 if o.fino else 0):
                        with o.en(0, -0.048 + k * 0.024, 0.0020):
                            o.caja(0.250, 0.0028, 0.0024, "hierro")


@objeto("canasta_verduras", "Canasta de jitomates, chiles y aguacates", "cocina", medidas=(0.375, 0.27, 0.17), donde="barra de la cocina a la vista", max_tris=1180, v=2)
def canasta_verduras(o):
    if o.fino:                                                      # tejida por vueltas, con su trenza en la boca
        pf = [(0.115, 0.0)]
        for i in range(8):
            r = 0.124 + 0.050 * (i / 8) ** 0.85
            z = 0.003 + i * 0.0088
            pf += [(r - 0.0010, z + 0.0004), (r + 0.0034, z + 0.0044), (r + 0.0012, z + 0.0084)]
        pf += [(0.170, 0.074), (0.160, 0.060), (0.120, 0.012), (0, 0.010)]

        def mimbre(P, N):
            a = np.arctan2(P[:, 1], P[:, 0]); k = 1 + 0.016 * np.sin(26 * a + PI * np.floor((P[:, 2] - 0.003) / 0.0088)) * (P[:, 2] > 0.003) * (np.hypot(P[:, 0], P[:, 1]) > 0.1)
            return P * np.column_stack([k, k, np.ones(len(a))]), N
        with retoca(o, "mimbre", mimbre):
            o.revolucion(pf, "mimbre", 104 / lib.FINO, "#a37c48", sy=0.72, suave=140)
        for s in (0, PI):
            o.tubo([((0.1755 + 0.0030 * math.cos(s + i * 0.55)) * math.cos(2 * PI * i / 132), 0.72 * (0.1755 + 0.0030 * math.cos(s + i * 0.55)) * math.sin(2 * PI * i / 132), 0.0755 + 0.0030 * math.sin(s + i * 0.55)) for i in range(132)], 0.0036, "mimbre", 3, "#8a6636", cerrado=True)
    else:
        torno(o, [(0.115, 0, 1), (0.128, 0.004), (0.160, 0.040), (0.176, 0.072, 1), (0.1795, 0.0765), (0.1740, 0.0790), (0.1680, 0.0745, 1), (0.150, 0.045), (0.120, 0.012), (0, 0.010)], "mimbre", 18, 60, "#a37c48", sy=0.72)
    for i, (x, y, z, q) in enumerate(((-0.100, 0.018, 0.024, "j"), (-0.036, -0.046, 0.026, "j"), (-0.030, 0.048, 0.026, "j"), (0.046, 0.044, 0.030, "a"), (0.104, -0.018, 0.034, "a"), (0.030, -0.038, 0.032, "l"), (0.108, 0.036, 0.040, "l"), (-0.095, -0.036, 0.040, "l"), (-0.045, 0.002, 0.062, "j"), (0.030, 0.006, 0.064, "p"))):
        with o.en(x, y, z, rz=i * 50, rx=9 * math.sin(i * 2)):
            if q == "j":
                _jitomate(o, 0.035)
            elif q == "a":
                _aguacate(o, 0.030)
            elif q == "l":
                _citrico(o, 0.025, "limon")
            else:                                                   # pimiento amarillo
                def gajos(P, N):
                    a = np.arctan2(P[:, 1], P[:, 0]); k = 1 + 0.07 * np.cos(4 * a) * np.clip(P[:, 2] / 0.05, 0.3, 1)
                    return P * np.column_stack([k, k, np.ones(len(a))]), N
                with retoca(o, "comida_brillo", gajos):
                    torno(o, [(0, 0.004), (0.016, 0), (0.028, 0.012), (0.034, 0.040), (0.036, 0.062), (0.026, 0.076), (0.010, 0.072), (0, 0.068)], "comida_brillo", 12, 36, "#e8b82a", suave=180, fino=0.0002)
                canuto(o, [(0, 0, 0.066), (0.002, 0, 0.078), (0.006, 0, 0.090)], [0.0070, 0.0038, 0.0046], "comida_brillo", 5, "#5f8f3c", tapas=True)
    for i in range(4):
        with o.en(-0.010 + 0.034 * i, 0.062 - 0.012 * i, 0.079 + 0.004 * (i % 2), rz=24 + 17 * i, rx=6):
            _chile(o, 0.13, ("#1e6a2a", "chile")[i % 2])


@objeto("bloque_cuchillos", "Barra imantada con cuchillos", "cocina", medidas=(0.5, 0.05, 0.36), donde="respaldo de la cocina a la vista", max_tris=580, v=2)
def bloque_cuchillos(o):
    with o.en(0, 0.015, 0.31):
        o.caja(0.5, 0.02, 0.045, "madera_obj", "nogal", r=0.004)
    for i in range(4):
        with o.en(-0.17 + i * 0.115, -0.002, 0.17 + 0.015 * (i % 2), rx=90, rz=0, s=1.0 - 0.1 * (i % 2)):
            o.pon("cuchillo_chef", 0, 0, 0, rz=180)


@objeto("lampara_calor", "Lámpara de calor del pase", "cocina", medidas=(0.26, 0.28, 0.62), donde="de pie sobre el pase de cocina: mantiene caliente el plato", max_tris=480, v=2)
def lampara_calor(o):
    with o.en(0, 0.062, 0):
        gira(o, [(0.0800, 0, 1), (0.0850, 0.0020), (0.0850, 0.0080), (0.0780, 0.0110, 1), (0.0300, 0.0135), (0, 0.0140)], "laton", 15, 64, normal=0.0018)
    canuto(o, [(0, 0.124, 0.008), (0, 0.139, 0.100), (0, 0.146, 0.300), (0, 0.143, 0.480), (0, 0.118, 0.570), (0, 0.066, 0.607), (0, 0.004, 0.610)], [0.0080, 0.0068, 0.0064, 0.0062, 0.0060, 0.0060, 0.0070], "laton", 10 if o.fino else 6, n=5 if o.fino else 3)
    if o.fino:                                                 # la roseta del poste y la perilla moleteada que fija la altura
        with o.en(0, 0.1250, 0.0100, rx=-8):
            o.revolucion([(0.0190, 0.0010), (0.0185, 0.0040), (0.0120, 0.0065), (0.0095, 0.0100), (0.0088, 0.0160), (0.0072, 0.0175)], "laton", 32 / lib.FINO)
        with o.en(0, 0.1455, 0.250):
            o.revolucion([(0.0066, -0.0140), (0.0090, -0.0125), (0.0094, 0), (0.0090, 0.0125), (0.0066, 0.0140)], "laton", 28 / lib.FINO)
            with o.en(0.0090, 0, 0, ry=90), retoca(o, "laton", estrias(20, 0.0012, 0.0050, 0.0120)):
                o.revolucion([(0.0028, 0), (0.0028, 0.0046), (0.0070, 0.0050), (0.0072, 0.0062), (0.0072, 0.0110), (0.0064, 0.0122), (0, 0.0126)], "laton", 60 / lib.FINO)
    with o.en(0, 0, 0.44):
        torno(o, [(0.0110, 0.1700, 1), (0.0170, 0.1660), (0.0185, 0.1450), (0.0300, 0.1340)], "laton", 11, 34)
        gira(o, [(0.1285, -0.0010, 1), (0.1300, 0.0005), (0.1285, 0.0035)][::1] + [(0.1160, 0.0360), (0.0880, 0.0800), (0.0520, 0.1180), (0.0280, 0.1380), (0.0240, 0.1420)], "cobre", 15, 64)
        gira(o, [(0.0230, 0.1380), (0.0500, 0.1160), (0.0860, 0.0790), (0.1140, 0.0360), (0.1270, 0.0020)], "cobre", 15, 64)
        torno(o, [(0.0200, 0.0950, 1), (0.0300, 0.0700), (0.0440, 0.0420), (0.0420, 0.0220), (0.0260, 0.0110), (0, 0.0080)][::-1], "luz_vela", 9, 28, suave=180)


con_matiz(__name__)
