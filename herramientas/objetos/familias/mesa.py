# RLR · Isla La Encantada — Ricardo López Reyero
# Familia MESA: todo lo que pone un director de alimentos y bebidas de cinco estrellas en el restaurante, los bares
# y la cocina a la vista: cubertería, vajilla, cristalería, mantelería, centros de mesa, servicio, bar, cocina y
# platillos de la carta (web/mundo/datos/menu.json) ya emplatados. Medidas reales en metros.
# Las marcas de las etiquetas son INVENTADAS para la isla.
import math

from lib import PI, Atlas, arco, circulo, curva, fuente, mezcla, objeto, rect_redondo, texto_centrado

_RLR = "Ricardo López Reyero"
ATLAS = Atlas("mesa")
IMP = ATLAS.material


# ── Atlas de impresos: etiquetas, cartas, números de mesa, cuentas ──────────────────────────────────────
def _etiqueta(marca, tipo, fondo, tinta, filete="#b8975a", pie="ISLA LA ENCANTADA"):
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill=fondo)
        d.rectangle([4, 4, w - 5, h - 5], outline=filete, width=2)
        d.ellipse([w / 2 - 13, 12, w / 2 + 13, 38], outline=filete, width=2)
        d.polygon([(w / 2 - 7, 31), (w / 2, 16), (w / 2 + 7, 31)], fill=filete)            # el volcán de la isla
        pal = marca.split(" ")
        f = fuente("serif_b", 17 if max(len(p) for p in pal) < 8 else 13)
        for i, p in enumerate(pal):
            texto_centrado(d, w / 2, 44 + i * 18, p.upper(), f, tinta)
        y = 46 + len(pal) * 18
        d.line([16, y, w - 16, y], fill=filete, width=1)
        texto_centrado(d, w / 2, y + 5, tipo, fuente("cursiva", 12), tinta)
        texto_centrado(d, w / 2, h - 20, pie, fuente("sans", 7), tinta)
    return pinta


ETIQUETAS = {
    "tequila_blanco": ("Sal y Luna", "tequila blanco", "#f3efe4", "#1d2a33"),
    "tequila_reposado": ("Casa Encantada", "tequila reposado", "#efe2c2", "#3a2412"),
    "tequila_anejo": ("Casa Encantada", "extra añejo", "#17110c", "#d9b77a"),
    "mezcal": ("Volcán Dormido", "mezcal espadín", "#e9e2d0", "#27301f"),
    "mezcal_ancestral": ("Humo Viejo", "mezcal tobalá", "#2b2a26", "#e6dcc4"),
    "whisky": ("Cráter Doce", "whisky 12 años", "#1c1410", "#d9b77a"),
    "ron": ("Arrecife", "ron añejo", "#f0e6cf", "#5a1c12"),
    "ginebra": ("Laguna Clara", "ginebra botánica", "#e4eee9", "#12404a"),
    "vodka": ("Brisa Norte", "vodka", "#f4f4f2", "#1b2c4a"),
    "licor_naranja": ("Naranjo Real", "licor de naranja", "#f2dcb0", "#8a3a0c"),
    "licor_cafe": ("Bruma", "licor de café", "#2a1a12", "#e8d5b0"),
    "vino_tinto": ("Viña del Cráter", "tinto reserva", "#f2ece0", "#4a0f18"),
    "vino_blanco": ("Risco Blanco", "blanco seco", "#f4f1e6", "#4a5a2a"),
    "vino_rosado": ("Coralina", "rosado", "#f6e6e0", "#9a4a48"),
    "espumoso": ("Espuma de Isla", "brut nature", "#16110a", "#d9b77a"),
    "cerveza": ("Faro", "cerveza clara", "#f1e3b4", "#16324a"),
    "cerveza_oscura": ("Manglar", "cerveza oscura", "#2b1c12", "#e8c98a"),
    "amargo": ("Amargo del Puerto", "bíter aromático", "#efe0c0", "#3a1a12"),
    "agua": ("Manantial", "agua de la isla", "#e8f1f2", "#1d4f5a"),
    "agua_gas": ("Manantial", "con gas", "#1d4f5a", "#e8f1f2"),
    "aceite": ("Olivar del Risco", "aceite de oliva", "#e9e6c8", "#3a4a1a"),
    "salsa": ("Fuego Lento", "salsa habanera", "#f0d8a0", "#8a1a0c"),
}
for _k, (_m, _t, _f, _c) in ETIQUETAS.items():
    ATLAS.celda("et_" + _k, 96, 128, _etiqueta(_m, _t, _f, _c))


def _pinta_carta(titulo, renglones, fondo="#f4efe2", tinta="#23262a", oro="#b8975a"):
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill=fondo)
        d.rectangle([7, 7, w - 8, h - 8], outline=oro, width=1)
        texto_centrado(d, w / 2, 18, titulo, fuente("serif_b", 15), tinta)
        d.line([w / 2 - 24, 40, w / 2 + 24, 40], fill=oro, width=1)
        y = 50
        for r in renglones:
            if r.startswith("#"):
                texto_centrado(d, w / 2, y + 4, r[1:].upper(), fuente("sans_b", 8), oro); y += 20
            else:
                d.text((16, y), r, font=fuente("serif", 9), fill=tinta)
                d.line([16, y + 13, w - 16, y + 13], fill="#d8d0bc", width=1); y += 17
    return pinta


def _pinta_portada(d, w, h):
    d.rectangle([0, 0, w, h], fill="#1b2d33")
    d.rectangle([8, 8, w - 9, h - 9], outline="#b8975a", width=2)
    d.ellipse([w / 2 - 22, h * 0.22, w / 2 + 22, h * 0.22 + 44], outline="#d9b77a", width=2)
    d.polygon([(w / 2 - 12, h * 0.22 + 33), (w / 2, h * 0.22 + 9), (w / 2 + 12, h * 0.22 + 33)], fill="#d9b77a")
    texto_centrado(d, w / 2, h * 0.46, "LA ENCANTADA", fuente("serif_b", 17), "#e8d5a8")
    texto_centrado(d, w / 2, h * 0.55, "restaurante", fuente("cursiva", 13), "#e8d5a8")
    texto_centrado(d, w / 2, h * 0.86, "ISLA LA ENCANTADA", fuente("sans", 8), "#b8975a")


def _pinta_numero(n):
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill="#f4efe2")
        d.rectangle([3, 3, w - 4, h - 4], outline="#b8975a", width=2)
        texto_centrado(d, w / 2, 8, "MESA", fuente("sans_b", 9), "#7a6a4a")
        texto_centrado(d, w / 2, 20, str(n), fuente("serif_b", 40), "#1b2d33")
    return pinta


def _pinta_cuenta(d, w, h):
    d.rectangle([0, 0, w, h], fill="#fbfaf6")
    texto_centrado(d, w / 2, 8, "LA ENCANTADA", fuente("serif_b", 10), "#222")
    texto_centrado(d, w / 2, 22, "gracias por su visita", fuente("cursiva", 8), "#555")
    y = 42
    for a, b in (("2 Ceviche Acapulco", "640"), ("1 Mole de pato", "520"), ("1 Rib eye Prime", "980"), ("1 Viña del Cráter", "1,450"), ("2 Espresso", "140"), ("1 Hot cakes elote", "210")):
        d.text((8, y), a, font=fuente("sans", 7), fill="#333"); d.text((w - 8 - d.textlength(b, font=fuente("sans", 7)), y), b, font=fuente("sans", 7), fill="#333"); y += 12
    d.line([8, y + 3, w - 8, y + 3], fill="#888", width=1)
    d.text((8, y + 8), "TOTAL", font=fuente("sans_b", 9), fill="#111"); d.text((w - 40, y + 8), "3,940", font=fuente("sans_b", 9), fill="#111")
    for i in range(22):
        d.rectangle([10 + i * 3.4, h - 26, 11 + i * 3.4 + (i * 7 % 3) * 0.6, h - 10], fill="#222")


def _pinta_posavasos(d, w, h):
    d.rectangle([0, 0, w, h], fill="#efe6d2")
    d.ellipse([3, 3, w - 4, h - 4], fill="#1b2d33")
    d.ellipse([9, 9, w - 10, h - 10], outline="#d9b77a", width=1)
    d.polygon([(w / 2 - 12, h / 2 + 2), (w / 2, h / 2 - 22), (w / 2 + 12, h / 2 + 2)], fill="#d9b77a")
    texto_centrado(d, w / 2, h / 2 + 8, "LA ENCANTADA", fuente("sans_b", 7), "#e8d5a8")


def _pinta_reservado(d, w, h):
    d.rectangle([0, 0, w, h], fill="#1b2d33")
    d.rectangle([4, 4, w - 5, h - 5], outline="#b8975a", width=1)
    texto_centrado(d, w / 2, h / 2 - 12, "RESERVADO", fuente("serif_b", 15), "#e8d5a8")


def _pinta_pantalla(d, w, h):
    d.rectangle([0, 0, w, h], fill="#10202a")
    d.rectangle([0, 0, w, 16], fill="#1f9aa0")
    d.text((6, 3), "Mesa 12 · 4 personas", font=fuente("sans_b", 8), fill="#fff")
    for i in range(12):
        x, y = 6 + (i % 4) * 38, 22 + (i // 4) * 31
        d.rounded_rectangle([x, y, x + 34, y + 27], 4, fill=("#d9b77a", "#2f6f78", "#c8553d", "#39505a")[i % 4])


def _pinta_pizarra(d, w, h):
    d.rectangle([0, 0, w, h], fill="#1c1f1e")
    texto_centrado(d, w / 2, 14, "Hoy", fuente("cursiva", 22), "#f1ead8")
    y = 52
    for r, c in (("Margarita de la casa", "#f1ead8"), ("Mezcal con naranja", "#e8c98a"), ("Paloma de toronja", "#f1ead8"), ("Carajillo", "#e8c98a"), ("Cerveza Faro bien fría", "#f1ead8"), ("Agua de jamaica", "#e59a8a")):
        texto_centrado(d, w / 2, y, r, fuente("cursiva", 12), c); y += 26


ATLAS.celda("carta_portada", 192, 288, _pinta_portada)
ATLAS.celda("carta_dentro", 192, 288, _pinta_carta("La carta", ["#Cocina mexicana", "Taco de camarón al pastor", "Tostadas de atún estilo Baja", "Mole poblano con pato", "Chiles en nogada", "#Del mar", "Ceviche de corvina", "Pulpo al olivo", "Sushi omakase de la isla", "#De la parrilla", "Rib eye Prime", "Burger de wagyu con trufa", "#Postres", "Hot cakes de elote"]))
ATLAS.celda("carta_vinos", 192, 288, _pinta_carta("Vinos y destilados", ["#Tintos", "Viña del Cráter reserva", "#Blancos y rosados", "Risco Blanco", "Coralina", "#Espumosos", "Espuma de Isla brut", "#Agaves", "Casa Encantada reposado", "Sal y Luna blanco", "Volcán Dormido espadín", "Humo Viejo tobalá", "#Del mundo", "Cráter Doce · Arrecife"], fondo="#1b2d33", tinta="#efe6d2"))
ATLAS.celda("pizarra", 192, 256, _pinta_pizarra)
for _n in (3, 7, 12, 18, 21, 24):
    ATLAS.celda(f"numero_{_n}", 64, 80, _pinta_numero(_n))
ATLAS.celda("cuenta", 96, 224, _pinta_cuenta)
ATLAS.celda("posavasos", 96, 96, _pinta_posavasos)
ATLAS.celda("reservado", 128, 64, _pinta_reservado)
ATLAS.celda("pantalla_pos", 160, 120, _pinta_pantalla)
ATLAS.celda("comanda", 96, 128, _pinta_carta("Comanda 12", ["2 ceviche", "1 mole pato", "1 rib eye 3/4", "1 burger s/ceb"], fondo="#fdf6c8"))


# ── Cubertería ──────────────────────────────────────────────────────────────────────────────────────────
ACERO = "acero_pulido"


def _mango(y0, y1, a=0.008, a1=0.003, z1=0.011, g=0.0032):
    """Estaciones (y, z, medio ancho, espesor) del mango de un cubierto, de la punta trasera (y0) al cuello (y1)."""
    L = y1 - y0
    return [(y0, 0.002, a * 0.74, g * 0.8), (y0 + 0.005, 0.0017, a, g), (y0 + L * 0.5, 0.0017 + (z1 - 0.0017) * 0.22, a * 0.62, g * 0.9), (y1, z1, a1, g * 0.75)]


def _tenedor(o, L, ancho, dientes=4, ld=0.05, mat=ACERO):
    y0, y1 = -L / 2, L / 2
    yr = y1 - ld                                              # raíz de los dientes
    o.barrido(_mango(y0, yr - 0.032) + [(yr - 0.012, 0.0055, ancho / 2 * 0.92, 0.0019, 0.0012), (yr, 0.0028, ancho / 2, 0.0016, 0.0016)], mat)
    paso = ancho / dientes
    wd = paso * 0.31
    for i in range(dientes):
        cx = -ancho / 2 + paso * (i + 0.5)
        o.barrido([(yr - 0.001, 0.0024, wd, 0, 0, cx), (yr + ld * 0.55, 0.0022, wd * 0.9, 0, 0, cx), (y1, 0.0062, wd * 0.35, 0, 0, cx)], mat, k=1)


def _cuchara(o, L, ancho, lc, hondo=0.0065, mat=ACERO, redonda=False):
    y0, y1 = -L / 2, L / 2
    yc = y1 - lc                                              # donde empieza el cuenco
    zb = hondo + 0.0022
    o.barrido(_mango(y0, yc - 0.016, z1=zb + 0.004) + [(yc + 0.004, zb, 0.003, 0.002)], mat)
    forma = ((0.0, 0.16), (0.1, 0.6), (0.28, 0.9), (0.52, 1.0), (0.76, 0.86), (0.92, 0.52), (1.0, 0.14)) if not redonda else \
            ((0.0, 0.16), (0.08, 0.55), (0.25, 0.87), (0.5, 1.0), (0.75, 0.87), (0.92, 0.55), (1.0, 0.16))
    o.barrido([(yc + lc * t, zb, ancho / 2 * w, 0.0014, hondo * math.sin(PI * t) ** 0.75) for t, w in forma], mat, k=3)


def _cuchillo(o, L, ancho, mango_frac=0.42, punta="redonda", mat=ACERO, mango_mat=None, mango_color=None, sierra=False):
    y0, y1 = -L / 2, L / 2
    ym = y0 + L * mango_frac                                  # fin del mango
    a = 0.0082
    mango = [(y0, 0.0035, a * 0.55, 0.005), (y0 + 0.006, 0.0035, a, 0.0068), (ym - 0.012, 0.0035, a * 0.86, 0.006), (ym, 0.0035, a * 0.8, 0.0046)]
    lh = y1 - ym
    hoja = [(ym + 0.001, 0.003, ancho / 2 * 0.62, 0.0026, 0, ancho / 2 * 0.3), (ym + lh * 0.18, 0.0024, ancho / 2, 0.002, 0, 0.0)]
    if punta == "redonda":
        hoja += [(ym + lh * 0.72, 0.002, ancho / 2, 0.0016, 0, 0.0), (ym + lh * 0.93, 0.002, ancho / 2 * 0.68, 0.0013, 0, ancho / 2 * 0.32), (y1, 0.002, ancho / 2 * 0.12, 0.001, 0, ancho / 2 * 0.72)]
    elif punta == "aguda":
        hoja += [(ym + lh * 0.6, 0.002, ancho / 2 * 0.95, 0.0016, 0, ancho / 2 * 0.05), (ym + lh * 0.88, 0.002, ancho / 2 * 0.5, 0.0013, 0, ancho / 2 * 0.5), (y1, 0.002, 0.0006, 0.0008, 0, ancho / 2 * 0.95)]
    else:                                                     # pala (pescado, mantequilla)
        hoja += [(ym + lh * 0.55, 0.002, ancho / 2 * 1.08, 0.0015, 0, -ancho * 0.04), (ym + lh * 0.9, 0.002, ancho / 2 * 0.7, 0.0012, 0, 0.0), (y1, 0.002, ancho / 2 * 0.1, 0.001, 0, ancho * 0.1)]
    if mango_mat:
        o.barrido(mango, mango_mat, color_=mango_color)
        o.barrido(hoja, mat)
    else:
        o.barrido(mango + hoja, mat)


@objeto("tenedor_mesa", "Tenedor de mesa", "cubertería", medidas=(0.025, 0.205, 0.012), donde="a la izquierda del plato", max_tris=80)
def tenedor_mesa(o):
    _tenedor(o, 0.205, 0.025)


@objeto("tenedor_ensalada", "Tenedor de ensalada", "cubertería", medidas=(0.023, 0.18, 0.012), donde="a la izquierda, por fuera del tenedor de mesa", max_tris=80)
def tenedor_ensalada(o):
    _tenedor(o, 0.18, 0.023, ld=0.042)


@objeto("tenedor_pescado", "Tenedor de pescado", "cubertería", medidas=(0.027, 0.185, 0.012), donde="a la izquierda cuando hay pescado", max_tris=80)
def tenedor_pescado(o):
    _tenedor(o, 0.185, 0.027, dientes=3, ld=0.04)


@objeto("tenedor_postre", "Tenedor de postre", "cubertería", medidas=(0.02, 0.155, 0.012), donde="arriba del plato, mango a la izquierda", max_tris=80)
def tenedor_postre(o):
    _tenedor(o, 0.155, 0.02, dientes=3, ld=0.036)


@objeto("tenedor_ostras", "Tenedor de ostras", "cubertería", medidas=(0.013, 0.14, 0.012), donde="sobre el plato de mariscos", max_tris=80)
def tenedor_ostras(o):
    _tenedor(o, 0.14, 0.013, dientes=3, ld=0.03)


@objeto("cuchillo_mesa", "Cuchillo de mesa", "cubertería", medidas=(0.02, 0.24, 0.007), donde="a la derecha del plato, filo hacia el plato", max_tris=80)
def cuchillo_mesa(o):
    _cuchillo(o, 0.24, 0.02)


@objeto("cuchillo_carne", "Cuchillo de carne con mango de madera", "cubertería", medidas=(0.021, 0.235, 0.007), donde="a la derecha cuando hay corte", max_tris=90)
def cuchillo_carne(o):
    _cuchillo(o, 0.235, 0.021, punta="aguda", mango_mat="madera_obj", mango_color="ebano")


@objeto("cuchillo_pescado", "Pala de pescado", "cubertería", medidas=(0.026, 0.205, 0.007), donde="a la derecha cuando hay pescado", max_tris=80)
def cuchillo_pescado(o):
    _cuchillo(o, 0.205, 0.024, punta="pala")


@objeto("cuchillo_mantequilla", "Cuchillo de mantequilla", "cubertería", medidas=(0.018, 0.165, 0.007), donde="atravesado sobre el plato de pan", max_tris=80)
def cuchillo_mantequilla(o):
    _cuchillo(o, 0.165, 0.017, mango_frac=0.5, punta="pala")


@objeto("cuchara_sopa", "Cuchara sopera", "cubertería", medidas=(0.043, 0.195, 0.014), donde="a la derecha del cuchillo", max_tris=130)
def cuchara_sopa(o):
    _cuchara(o, 0.195, 0.043, 0.066)


@objeto("cuchara_postre", "Cuchara de postre", "cubertería", medidas=(0.036, 0.175, 0.013), donde="arriba del plato, mango a la derecha", max_tris=130)
def cuchara_postre(o):
    _cuchara(o, 0.175, 0.036, 0.056, hondo=0.0055)


@objeto("cuchara_consome", "Cuchara de consomé", "cubertería", medidas=(0.042, 0.17, 0.014), donde="con la taza de consomé", max_tris=130)
def cuchara_consome(o):
    _cuchara(o, 0.17, 0.042, 0.044, redonda=True)


@objeto("cucharita_cafe", "Cucharita de café", "cubertería", medidas=(0.029, 0.135, 0.012), donde="en el plato de la taza", max_tris=130)
def cucharita_cafe(o):
    _cuchara(o, 0.135, 0.029, 0.043, hondo=0.0045)


@objeto("cucharita_espresso", "Cucharita de espresso", "cubertería", medidas=(0.022, 0.105, 0.011), donde="en el plato de la taza de espresso", max_tris=130)
def cucharita_espresso(o):
    _cuchara(o, 0.105, 0.022, 0.032, hondo=0.0035)


@objeto("cuchara_servir", "Cuchara de servicio", "cubertería", medidas=(0.058, 0.25, 0.016), donde="en platones y ensaladeras", max_tris=130)
def cuchara_servir(o):
    _cuchara(o, 0.25, 0.058, 0.085, hondo=0.008)


@objeto("tenedor_servir", "Tenedor de servicio", "cubertería", medidas=(0.04, 0.25, 0.012), donde="en platones", max_tris=80)
def tenedor_servir(o):
    _tenedor(o, 0.25, 0.04, dientes=3, ld=0.07)


@objeto("pala_pastel", "Pala de pastel", "cubertería", medidas=(0.058, 0.255, 0.02), donde="junto al postre para compartir", max_tris=80)
def pala_pastel(o):
    o.barrido(_mango(-0.1275, -0.02, z1=0.016) + [(0.0, 0.004, 0.029, 0.0016), (0.06, 0.002, 0.022, 0.0013), (0.1275, 0.002, 0.002, 0.001)], ACERO)


@objeto("pinzas_hielo", "Pinzas de hielo", "cubertería", medidas=(0.03, 0.17, 0.01), donde="en la hielera", max_tris=80)
def pinzas_hielo(o):
    for s in (-1, 1):
        o.barrido([(-0.085, 0.01, 0.006, 0.0012, 0, s * 0.002), (0.02, 0.006 + s * 0.004, 0.006, 0.0012, 0, s * 0.009), (0.07, 0.004, 0.0075, 0.0012, 0, s * 0.006), (0.085, 0.003, 0.004, 0.001, 0, s * 0.004)], ACERO, k=1)
    o.barrido([(-0.088, 0.01, 0.007, 0.004), (-0.08, 0.01, 0.007, 0.004)], ACERO)


@objeto("palillos", "Palillos con su descanso", "cubertería", medidas=(0.04, 0.235, 0.012), donde="frente al plato de sushi", max_tris=100)
def palillos(o):
    for s in (-1, 1):
        with o.en(s * 0.005, 0, 0, rz=s * 1.2):
            o.tubo([(0, -0.1175, 0.004), (0, 0.06, 0.0075), (0, 0.1175, 0.0035)], [0.0035, 0.003, 0.0017], "madera_obj", seg=4, color_="ebano")
    with o.en(0, 0.065, 0):
        o.caja(0.04, 0.012, 0.007, "loza", color_="hueso", r=0.003)


# ── Vajilla ─────────────────────────────────────────────────────────────────────────────────────────────
def _plato(o, d, alto, ala=0.22, pie=0.56, mat="porcelana", seg=16, color_=None, pozo=0.004, filo=None):
    """Plato de revolución: pie, vuelo por debajo, labio, ala y pozo. `ala` = fracción del radio que ocupa el ala."""
    R = d / 2
    ri = R * (1 - ala)
    pf = [(R * pie, 0.0), (R, alto - 0.002), (R - 0.003, alto), (ri, alto - 0.0045 - (alto - 0.012) * 0.35), (ri - min(0.014, ri * 0.25), pozo + 0.001), (0, pozo)]
    o.revolucion(pf, mat, seg, color_)
    if filo:                                                  # filo de color en el labio (oro, azul talavera)
        o.revolucion([(R - 0.0005, alto - 0.0008), (R - 0.004, alto + 0.0003), (R - 0.008, alto - 0.0006)], "brillo", seg, filo)


def _cuenco(o, d, alto, mat="porcelana", seg=14, color_=None, pie=0.42, grosor=0.004, panza=0.0, dentro=None):
    """Tazón: pared exterior, labio y pared interior (se ve por dentro)."""
    R = d / 2
    fuera = [(R * pie, 0.0), (R * pie + 0.002, 0.004), (R * (0.78 + panza), alto * 0.42), (R, alto)]
    den = [(R - grosor, alto), (R * (0.74 + panza), alto * 0.45), (R * pie * 0.8, grosor + 0.003), (0, grosor + 0.002)]
    o.revolucion(fuera, mat, seg, color_)
    o.revolucion(den, mat, seg, dentro if dentro is not None else color_)


def _asa(o, x, z0, z1, mat, vuelo=0.022, r=0.0035, color_=None, n=5):
    """Asa de taza o jarra en el lado +X: oreja de z0 a z1."""
    pts = curva([(x - 0.002, 0, z1), (x + vuelo * 0.8, 0, z1 + 0.002), (x + vuelo, 0, (z0 + z1) / 2 + (z1 - z0) * 0.12), (x + vuelo * 0.55, 0, z0 + 0.002), (x - 0.002, 0, z0)], 2)
    o.tubo(pts, r, mat, seg=n, color_=color_, tapas=False, aplasta=0.75)


@objeto("plato_base", "Plato base (bajo plato)", "vajilla", medidas=(0.32, 0.32, 0.016), donde="debajo del plato llano, en cada puesto", max_tris=150)
def plato_base(o):
    _plato(o, 0.32, 0.016, ala=0.3, mat="loza", color_="#3d4a4c", pie=0.6)


@objeto("plato_base_laton", "Plato base de latón martelé", "vajilla", medidas=(0.32, 0.32, 0.014), donde="puestos de gala", max_tris=150)
def plato_base_laton(o):
    _plato(o, 0.32, 0.014, ala=0.26, mat="laton", pie=0.6)


@objeto("plato_llano", "Plato llano", "vajilla", medidas=(0.27, 0.27, 0.022), donde="al centro del puesto", max_tris=150)
def plato_llano(o):
    _plato(o, 0.27, 0.022)


@objeto("plato_hondo", "Plato hondo de pasta", "vajilla", medidas=(0.235, 0.235, 0.042), donde="para sopas, pastas y arroces", max_tris=150)
def plato_hondo(o):
    _plato(o, 0.235, 0.042, ala=0.3, pozo=0.006)


@objeto("plato_pan", "Plato de pan", "vajilla", medidas=(0.16, 0.16, 0.016), donde="arriba a la izquierda del puesto", max_tris=120)
def plato_pan(o):
    _plato(o, 0.16, 0.016, seg=12)


@objeto("plato_postre", "Plato de postre", "vajilla", medidas=(0.21, 0.21, 0.018), donde="para postres y entradas", max_tris=150)
def plato_postre(o):
    _plato(o, 0.21, 0.018, seg=14)


@objeto("plato_presentacion", "Plato de presentación con filo de oro", "vajilla", medidas=(0.3, 0.3, 0.022), donde="platillos estrella", max_tris=210)
def plato_presentacion(o):
    _plato(o, 0.30, 0.022, ala=0.34, filo="oro")


@objeto("plato_trinche_negro", "Plato de gres negro", "vajilla", medidas=(0.26, 0.26, 0.024), donde="crudos, tiraditos y sushi", max_tris=150)
def plato_trinche_negro(o):
    _plato(o, 0.26, 0.024, ala=0.08, mat="loza", color_="#1d1d1f", pozo=0.005)


@objeto("plato_talavera", "Plato de talavera azul", "vajilla", medidas=(0.25, 0.25, 0.024), donde="cocina mexicana", max_tris=210)
def plato_talavera(o):
    _plato(o, 0.25, 0.024, mat="loza", color_="#f1ede2", filo="#1d4e9a")


@objeto("plato_rectangular", "Plato rectangular de pizarra", "vajilla", medidas=(0.30, 0.14, 0.012), donde="tacos, tostadas, sushi", max_tris=60)
def plato_rectangular(o):
    o.caja(0.30, 0.14, 0.012, "piedra_obj", color_="#2c2d30", r=0.003)


@objeto("tazon_sopa", "Tazón de sopa", "vajilla", medidas=(0.15, 0.15, 0.07), donde="sopas y caldos", max_tris=220)
def tazon_sopa(o):
    _cuenco(o, 0.15, 0.07)


@objeto("tazon_barro", "Cazuelita de barro", "vajilla", medidas=(0.16, 0.16, 0.06), donde="pozole, birria, frijoles", max_tris=220)
def tazon_barro(o):
    _cuenco(o, 0.16, 0.06, mat="loza", color_="terracota", dentro="#7a3a22", pie=0.5)


@objeto("taza_cafe", "Taza de café", "vajilla", medidas=(0.115, 0.085, 0.065), donde="sobre su plato, a la derecha", max_tris=260)
def taza_cafe(o):
    _cuenco(o, 0.085, 0.065, seg=12, pie=0.55, panza=0.12)
    _asa(o, 0.04, 0.016, 0.05, "porcelana")


@objeto("plato_taza", "Plato de taza", "vajilla", medidas=(0.15, 0.15, 0.016), donde="debajo de la taza de café", max_tris=120)
def plato_taza(o):
    _plato(o, 0.15, 0.016, ala=0.36, seg=12)


@objeto("taza_espresso", "Taza de espresso", "vajilla", medidas=(0.08, 0.06, 0.052), donde="sobre su platito", max_tris=260)
def taza_espresso(o):
    _cuenco(o, 0.06, 0.052, seg=12, pie=0.6, panza=0.14, grosor=0.0045)
    _asa(o, 0.028, 0.012, 0.04, "porcelana", vuelo=0.017, r=0.003)


@objeto("plato_espresso", "Platito de espresso", "vajilla", medidas=(0.115, 0.115, 0.014), donde="debajo de la taza de espresso", max_tris=120)
def plato_espresso(o):
    _plato(o, 0.115, 0.014, ala=0.36, seg=12)


@objeto("taza_consome", "Taza de consomé de dos asas", "vajilla", medidas=(0.15, 0.11, 0.055), donde="consomés y cremas", max_tris=320)
def taza_consome(o):
    _cuenco(o, 0.11, 0.055, seg=12, pie=0.5, panza=0.1)
    _asa(o, 0.052, 0.018, 0.044, "porcelana", vuelo=0.02)
    with o.en(rz=180):
        _asa(o, 0.052, 0.018, 0.044, "porcelana", vuelo=0.02)


@objeto("salsera", "Salsera de porcelana", "vajilla", medidas=(0.19, 0.09, 0.057), donde="con carnes y pescados", max_tris=320)
def salsera(o):
    with o.en(s=(1.55, 1.0, 1.0)):
        _cuenco(o, 0.09, 0.055, seg=12, pie=0.5, panza=0.05)
    with o.en(0.024, 0, 0.006):
        _asa(o, 0.04, 0.012, 0.046, "porcelana", vuelo=0.024)
    with o.en(-0.072, 0, 0.05, ry=-28):
        o.barrido([(-0.012, 0, 0.012, 0.003, 0.004), (0.012, 0, 0.012, 0.003, 0.004)], "porcelana", k=2)
    o.revolucion([(0.035, 0), (0.033, 0.012), (0.024, 0.014)], "porcelana", 10)


@objeto("ramekin", "Ramekin (salsera individual)", "vajilla", medidas=(0.07, 0.07, 0.035), donde="salsas, mantequilla, guarniciones", max_tris=160)
def ramekin(o):
    o.revolucion([(0.031, 0), (0.035, 0.035), (0.031, 0.035), (0.029, 0.006), (0, 0.005)], "porcelana", 12)


@objeto("copa_coctel_mariscos", "Copa de coctel de mariscos", "vajilla", medidas=(0.12, 0.12, 0.15), donde="coctel de camarón", max_tris=220)
def copa_coctel_mariscos(o):
    o.revolucion([(0.04, 0), (0.04, 0.003), (0.01, 0.01), (0.008, 0.045), (0.03, 0.065), (0.055, 0.1), (0.06, 0.15)], "cristal", 12)


# ── Cristalería ─────────────────────────────────────────────────────────────────────────────────────────
def _copa(o, alto, d_caliz, d_boca, d_pie=0.075, tallo=0.4, seg=10, forma="tulipan", liquido=None, nivel=0.4):
    """Copa de tallo, pared sencilla (el cristal se ve por los dos lados). `liquido` = color, `nivel` = 0..1 del cáliz."""
    rp, zt = d_pie / 2, alto * tallo
    rc, rb = d_caliz / 2, d_boca / 2
    hc = alto - zt
    if forma == "tulipan":
        caliz = [(0.012, zt + hc * 0.04), (rc * 0.8, zt + hc * 0.2), (rc, zt + hc * 0.45), (rc * 0.5 + rb * 0.5, zt + hc * 0.78), (rb, alto)]
    elif forma == "flauta":
        caliz = [(0.01, zt + hc * 0.05), (rc * 0.85, zt + hc * 0.28), (rc, zt + hc * 0.6), (rb, alto)]
    elif forma == "martini":
        caliz = [(rb * 0.5, zt + hc * 0.5), (rb, alto)]
    elif forma == "balon":
        caliz = [(0.014, zt + hc * 0.04), (rc * 0.86, zt + hc * 0.18), (rc, zt + hc * 0.42), (rc * 0.9, zt + hc * 0.7), (rb, alto)]
    else:                                                     # margarita / cupé
        caliz = [(0.012, zt + hc * 0.1), (rc * 0.45, zt + hc * 0.3), (rc * 0.5, zt + hc * 0.5), (rb * 0.9, zt + hc * 0.72), (rb, alto)]
    o.revolucion([(rp, 0), (rp, 0.002), (0.009, 0.006), (0.0038, 0.016), (0.0038, zt)] + caliz, "cristal", seg)
    if liquido is not None:
        _liquido(o, [(0.0038, zt)] + caliz, liquido, nivel, seg)


def _liquido(o, pared, color_, nivel, seg=10, mete=0.0012):
    """Líquido que llena un recipiente hasta `nivel` (0..1 de su altura), siguiendo la pared interior."""
    z0, z1 = pared[0][1], pared[-1][1]
    zn = z0 + (z1 - z0) * nivel
    pf = []
    for (ra, za), (rb, zb) in zip(pared[:-1], pared[1:]):
        if za >= zn:
            break
        pf.append((max(ra - mete, 0.0005), za + mete))
        if zb >= zn:
            t = (zn - za) / (zb - za)
            pf.append((ra + (rb - ra) * t - mete, zn))
    pf.append((0, zn))
    o.revolucion(pf, "liquido", seg, color_, suave=50)


def _vaso(o, alto, d_boca, d_base, seg=10, culo=0.012, liquido=None, nivel=0.7, mat="cristal", color_=None):
    """Vaso de pared sencilla con fondo grueso."""
    rb, r0 = d_boca / 2, d_base / 2
    o.revolucion([(r0 * 0.9, 0), (r0, 0.003), (r0 + (rb - r0) * 0.5, alto * 0.5), (rb, alto)], mat, seg, color_)
    o.revolucion([(r0 - 0.002, culo), (0, culo)], mat, seg, color_)                       # el fondo por dentro
    if liquido is not None:
        _liquido(o, [(r0 - 0.002, culo), (r0 + (rb - r0) * 0.5, alto * 0.5), (rb, alto)], liquido, nivel, seg)


def _hielos(o, n, r, z, lado=0.022):
    for i in range(n):
        a = i * 2.4
        with o.en(r * math.cos(a) * 0.55, r * math.sin(a) * 0.55, z + (i % 2) * lado * 0.5, rz=a * 40, rx=18 * (i % 3 - 1)):
            o.caja(lado, lado, lado, "cristal", r=0.003)


@objeto("copa_agua", "Copa de agua", "cristalería", medidas=(0.085, 0.085, 0.17), donde="arriba del cuchillo", max_tris=200)
def copa_agua(o):
    _copa(o, 0.17, 0.085, 0.076, tallo=0.3, forma="balon")


@objeto("copa_tinto", "Copa de vino tinto", "cristalería", medidas=(0.095, 0.095, 0.225), donde="a la derecha de la copa de agua", max_tris=200)
def copa_tinto(o):
    _copa(o, 0.225, 0.095, 0.07, d_pie=0.08, tallo=0.42)


@objeto("copa_blanco", "Copa de vino blanco", "cristalería", medidas=(0.08, 0.08, 0.205), donde="a la derecha de la copa de tinto", max_tris=200)
def copa_blanco(o):
    _copa(o, 0.205, 0.08, 0.06, d_pie=0.072, tallo=0.45)


@objeto("copa_flauta", "Copa flauta", "cristalería", medidas=(0.07, 0.07, 0.23), donde="brindis y espumosos", max_tris=200)
def copa_flauta(o):
    _copa(o, 0.23, 0.058, 0.05, d_pie=0.07, tallo=0.42, forma="flauta")


@objeto("copa_martini", "Copa de martini", "cristalería", medidas=(0.115, 0.115, 0.17), donde="barra y mesas de coctel", max_tris=200)
def copa_martini(o):
    _copa(o, 0.17, 0.115, 0.115, tallo=0.56, forma="martini", seg=12)


@objeto("copa_margarita", "Copa margarita", "cristalería", medidas=(0.115, 0.115, 0.16), donde="barra y mesas de coctel", max_tris=220)
def copa_margarita(o):
    _copa(o, 0.16, 0.115, 0.115, tallo=0.45, forma="margarita", seg=12)


@objeto("copa_cognac", "Copa globo", "cristalería", medidas=(0.1, 0.1, 0.19), donde="ginebras y digestivos", max_tris=220)
def copa_cognac(o):
    _copa(o, 0.19, 0.1, 0.085, tallo=0.38, forma="balon", seg=12)


@objeto("vaso_old_fashioned", "Vaso old fashioned", "cristalería", medidas=(0.085, 0.085, 0.09), donde="barra: whisky, negroni, mezcal derecho", max_tris=120)
def vaso_old_fashioned(o):
    _vaso(o, 0.09, 0.085, 0.078, culo=0.014)


@objeto("vaso_highball", "Vaso highball", "cristalería", medidas=(0.068, 0.068, 0.15), donde="tragos largos, agua, refrescos", max_tris=120)
def vaso_highball(o):
    _vaso(o, 0.15, 0.068, 0.062)


@objeto("vaso_agua", "Vaso de agua", "cristalería", medidas=(0.08, 0.08, 0.105), donde="mesas informales y habitaciones", max_tris=120)
def vaso_agua(o):
    _vaso(o, 0.105, 0.08, 0.066)


@objeto("vaso_cervecero", "Vaso cervecero (pinta)", "cristalería", medidas=(0.085, 0.085, 0.16), donde="barra y terraza", max_tris=120)
def vaso_cervecero(o):
    _vaso(o, 0.16, 0.085, 0.06)


@objeto("tarro_cerveza", "Tarro de cerveza escarchado", "cristalería", medidas=(0.125, 0.09, 0.14), donde="bar de playa", max_tris=220)
def tarro_cerveza(o):
    _vaso(o, 0.14, 0.09, 0.086, seg=12, culo=0.016)
    _asa(o, 0.043, 0.03, 0.115, "cristal", vuelo=0.036, r=0.007, n=5)


@objeto("caballito", "Caballito tequilero", "cristalería", medidas=(0.045, 0.045, 0.085), donde="tequila derecho, con su sangrita", max_tris=120)
def caballito(o):
    _vaso(o, 0.085, 0.045, 0.036, seg=8, culo=0.012)


@objeto("copita_mezcal", "Copita veladora de mezcal", "cristalería", medidas=(0.058, 0.058, 0.06), donde="mezcal, con naranja y sal de gusano", max_tris=120)
def copita_mezcal(o):
    _vaso(o, 0.06, 0.058, 0.04, seg=10, culo=0.01)


@objeto("jicara", "Jícara para mezcal", "cristalería", medidas=(0.085, 0.085, 0.045), donde="mezcal a la antigua, sobre su aro de palma", max_tris=200)
def jicara(o):
    o.revolucion([(0.036, 0), (0.04, 0.004), (0.033, 0.008)], "mimbre", 10, "#b89a62")
    o.revolucion([(0.012, 0.004), (0.034, 0.016), (0.0425, 0.045), (0.0405, 0.045), (0.032, 0.019), (0, 0.009)], "satinado", 12, "#6e4a26")


@objeto("decantador", "Decantador de vino", "cristalería", medidas=(0.21, 0.21, 0.24), donde="mesa de servicio o centro de mesa con tinto", max_tris=270)
def decantador(o):
    pared = [(0.06, 0.0), (0.1, 0.012), (0.105, 0.03), (0.07, 0.07), (0.028, 0.12), (0.022, 0.19), (0.034, 0.24)]
    o.revolucion(pared, "cristal", 14)
    _liquido(o, [(0.06, 0.004), (0.1, 0.014), (0.105, 0.03), (0.07, 0.07)], "vino_tinto", 0.62, 14)


@objeto("jarra_agua", "Jarra de agua con hielo", "cristalería", medidas=(0.17, 0.12, 0.22), donde="estación de meseros y mesas servidas", max_tris=450)
def jarra_agua(o):
    pared = [(0.045, 0), (0.05, 0.004), (0.06, 0.09), (0.052, 0.16), (0.056, 0.22)]
    o.revolucion(pared, "cristal", 12)
    _asa(o, 0.054, 0.05, 0.175, "cristal", vuelo=0.045, r=0.006)
    _hielos(o, 5, 0.04, 0.12)
    with o.en(0, 0, 0.19):
        o.revolucion([(0.05, 0), (0, 0)], "cristal", 12)
    with o.en(0.02, 0.01, 0.15, rx=70, rz=20):
        o.cilindro(0.026, 0.004, "comida", 10, "limon", fondo=True)


@objeto("botella_agua_mesa", "Botella de agua de la casa", "cristalería", medidas=(0.085, 0.085, 0.27), donde="en la mesa, sin gas o con gas", max_tris=260)
def botella_agua_mesa(o):
    o.revolucion([(0.036, 0), (0.0425, 0.006), (0.0425, 0.15), (0.03, 0.2), (0.016, 0.225), (0.016, 0.262)], "cristal", 12)
    o.revolucion([(0.018, 0.258), (0.019, 0.27), (0, 0.27)], "acero_cepillado", 10)
    o.revolucion([(0.0428, 0.06), (0.0428, 0.13)], IMP, 6, arco_=(40, 140), uv=ATLAS.uv("et_agua"))


# ── Mantelería ──────────────────────────────────────────────────────────────────────────────────────────
@objeto("servilleta_doblada", "Servilleta de lino doblada en tres", "mantelería", medidas=(0.11, 0.21, 0.016), donde="sobre el plato o a la izquierda de los tenedores", max_tris=400)
def servilleta_doblada(o):
    o.doblada(0.11, 0.21, 3, 0.0042, "textil", "hueso", lomo=4)


@objeto("servilleta_rollo", "Servilleta en rollo con aro de latón", "mantelería", medidas=(0.18, 0.05, 0.05), donde="sobre el plato, atravesada", max_tris=400)
def servilleta_rollo(o):
    o.rollo(0.021, 0.18, "textil", "lino", vueltas=2.2, seg=8)
    with o.en(0, 0, 0.021, ry=90):
        o.revolucion([(0.0225, -0.011), (0.0245, -0.011), (0.0245, 0.011), (0.0225, 0.011), (0.0225, -0.011)], "laton", 12)


@objeto("servilleta_piramide", "Servilleta en pirámide", "mantelería", medidas=(0.13, 0.11, 0.12), donde="de pie sobre el plato en cenas formales", max_tris=120)
def servilleta_piramide(o):
    c = "blanco"
    P = [(-0.065, -0.04, 0), (0.065, -0.04, 0), (0.0, 0.055, 0), (0.0, -0.005, 0.12), (0.0, -0.047, 0.0), (0.0, -0.02, 0.07)]
    o.malla(P, [(0, 4, 5), (4, 1, 5), (0, 5, 3), (5, 1, 3), (1, 2, 3), (2, 0, 3)], "textil", c, suave=25)
    with o.en(0, -0.045, 0.0):
        o.malla([(-0.05, 0, 0.001), (0.05, 0, 0.001), (0.0, 0.012, 0.055)], [(0, 1, 2)], "textil", "hueso", suave=0)


@objeto("servilleta_usada", "Servilleta usada", "mantelería", medidas=(0.2, 0.17, 0.025), donde="junto al plato al terminar", max_tris=200)
def servilleta_usada(o):
    def f(u, v):
        x, y = (u - 0.5) * 0.2, (v - 0.5) * 0.17
        return (x * (1 - 0.25 * v), y, 0.004 + 0.036 * abs(math.sin(u * 7.1 + v * 3.3) * math.sin(v * 5.2 + 0.6)) * (1 - abs(2 * u - 1) ** 3) * (1 - abs(2 * v - 1) ** 3))
    o.rejilla(f, 7, 6, "textil", "hueso", suave=70)


@objeto("servilleta_coctel", "Servilleta de coctel", "mantelería", medidas=(0.12, 0.12, 0.002), donde="debajo de cada trago en la barra", max_tris=20)
def servilleta_coctel(o):
    o.caja(0.12, 0.12, 0.0016, "papel", color_="#f6f3ea")


@objeto("mantel_redondo", "Mantel redondo de lino", "mantelería", medidas=(1.26, 1.26, 0.32), donde="mesas redondas (va sobre la cubierta)", max_tris=400)
def mantel_redondo(o):
    with o.en(0, 0, 0.32):
        o.drapeado(0.6, 0.32, "textil", "blanco", ondas=10, seg=30)


@objeto("camino_mesa", "Camino de mesa", "mantelería", medidas=(0.36, 1.8, 0.003), donde="al centro de mesas largas de madera", max_tris=60)
def camino_mesa(o):
    o.caja(0.36, 1.8, 0.0025, "textil", color_="#b9a888")
    for s in (-1, 1):
        with o.en(0, s * 0.86, 0.0026):
            o.caja(0.36, 0.012, 0.0006, "textil", color_="turquesa")


@objeto("mantel_individual", "Mantel individual de fibra", "mantelería", medidas=(0.38, 0.38, 0.004), donde="mesas sin mantel: terrazas y bar de playa", max_tris=130)
def mantel_individual(o):
    o.revolucion([(0.19, 0), (0.19, 0.003), (0.15, 0.004), (0.08, 0.003), (0, 0.004)], "mimbre", 18, "#c2a878")


@objeto("mantel_individual_cuero", "Mantel individual de cuero", "mantelería", medidas=(0.44, 0.32, 0.003), donde="barras y mesas de madera", max_tris=60)
def mantel_individual_cuero(o):
    o.extrusion(rect_redondo(0.44, 0.32, 0.02, 2), 0.0028, "cuero", "#5a3a26")


@objeto("portavasos", "Portavasos de la casa", "mantelería", medidas=(0.095, 0.095, 0.004), donde="debajo de cada trago", max_tris=60)
def portavasos(o):
    o.extrusion(circulo(0.0475, 14), 0.0035, IMP, uv=ATLAS.uv("posavasos"))


# ── Centro de mesa ──────────────────────────────────────────────────────────────────────────────────────
def _llama(o, z, alto=0.022):
    o.revolucion([(0.0, z), (0.0042, z + alto * 0.3), (0.003, z + alto * 0.65), (0.0, z + alto)], "luz_vela", 6, suave=180)


def _vela(o, r, alto, color_="#f3ead6", llama=True):
    o.revolucion([(r, 0), (r, alto - 0.003), (r - 0.004, alto), (r * 0.5, alto - 0.004), (0, alto - 0.005)], "cera", 10, color_)
    with o.en(0, 0, alto - 0.006):
        o.cilindro(0.0008, 0.008, "mate", 4, "negro", tapa=False)
    if llama:
        _llama(o, alto - 0.001)


@objeto("vela_fanal", "Vela en fanal de cristal", "centro de mesa", medidas=(0.1, 0.1, 0.16), donde="al centro de cada mesa", max_tris=250)
def vela_fanal(o):
    o.revolucion([(0.042, 0), (0.046, 0.004), (0.046, 0.008), (0.04, 0.012)], "laton", 12)
    o.revolucion([(0.04, 0.012), (0.05, 0.06), (0.046, 0.13), (0.04, 0.16)], "cristal", 12)
    with o.en(0, 0, 0.012):
        _vela(o, 0.025, 0.07)


@objeto("vela_votiva", "Vela votiva en vasito", "centro de mesa", medidas=(0.06, 0.06, 0.065), donde="mesas chicas, barras y repisas", max_tris=160)
def vela_votiva(o):
    o.revolucion([(0.024, 0), (0.026, 0.003), (0.03, 0.065)], "vidrio_color", 10, "#d8a24a")
    o.revolucion([(0.023, 0.004), (0, 0.004)], "vidrio_color", 10, "#d8a24a")
    with o.en(0, 0, 0.004):
        _vela(o, 0.019, 0.022)


@objeto("candelabro", "Candelabro de latón con vela larga", "centro de mesa", medidas=(0.09, 0.09, 0.3), donde="mesas de gala y consolas", max_tris=270)
def candelabro(o):
    o.revolucion([(0.045, 0), (0.045, 0.004), (0.012, 0.014), (0.007, 0.03), (0.01, 0.06), (0.006, 0.075), (0.016, 0.085), (0.014, 0.1), (0.011, 0.1)], "laton", 10)
    with o.en(0, 0, 0.09):
        _vela(o, 0.0105, 0.2, "#f6f1e2")


@objeto("florero_mesa", "Florerito con flores de la isla", "centro de mesa", medidas=(0.127, 0.12, 0.22), donde="centro de mesa", max_tris=350)
def florero_mesa(o):
    o.revolucion([(0.022, 0), (0.03, 0.005), (0.034, 0.045), (0.016, 0.085), (0.02, 0.1)], "vidrio_color", 10, "#bcd9d4")
    for i, (a, incl, largo, c) in enumerate(((0, 14, 0.2, "#f4f0e6"), (130, 20, 0.17, "#e9518a"), (245, 17, 0.185, "#f4f0e6"))):
        with o.en(0, 0, 0.03, rz=a, rx=incl):
            o.tubo([(0, 0, 0), (0, 0.004, largo * 0.5), (0, 0, largo - 0.03)], 0.0016, "mate", seg=3, color_="hoja", tapas=False)
            with o.en(0, 0, largo - 0.035):
                o.revolucion([(0.0, 0), (0.012, 0.006), (0.021, 0.022), (0.017, 0.026), (0.006, 0.012), (0, 0.01)], "mate", 6, c, suave=30)
                o.esfera(0.004, "mate", 5, 3, "#e8b020", z=0.014)
            with o.en(0, 0, largo * 0.45, rz=i * 70, rx=60):
                o.barrido([(0, 0, 0.001, 0), (0.025, 0.002, 0.011, 0), (0.055, 0, 0.001, 0)], "mate", k=1, color_="hoja")


@objeto("salero", "Salero de porcelana", "centro de mesa", medidas=(0.04, 0.04, 0.075), donde="centro de mesa", max_tris=120)
def salero(o):
    o.revolucion([(0.015, 0), (0.02, 0.004), (0.018, 0.04), (0.012, 0.06)], "porcelana", 10)
    o.revolucion([(0.0125, 0.058), (0.0125, 0.068), (0.008, 0.075), (0, 0.075)], "acero_pulido", 10)


@objeto("pimentero", "Molinillo de pimienta", "centro de mesa", medidas=(0.05, 0.05, 0.16), donde="centro de mesa", max_tris=170)
def pimentero(o):
    o.revolucion([(0.023, 0), (0.025, 0.004), (0.02, 0.04), (0.016, 0.075), (0.02, 0.1), (0.022, 0.118), (0.017, 0.128), (0.02, 0.145), (0.012, 0.158), (0, 0.16)], "madera_obj", 10, "nogal")


@objeto("aceitera", "Aceitera y vinagrera", "centro de mesa", medidas=(0.15, 0.07, 0.2), donde="mesas con pan y ensaladas", max_tris=340)
def aceitera(o):
    o.extrusion(rect_redondo(0.15, 0.07, 0.03, 3), 0.008, "acero_cepillado", bisel=0.002)
    for s, c in ((-1, "#b8a02a"), (1, "#4a1810")):
        with o.en(s * 0.037, 0, 0.008):
            pared = [(0.022, 0), (0.026, 0.004), (0.026, 0.085), (0.01, 0.125), (0.009, 0.16)]
            o.revolucion(pared, "cristal", 8)
            _liquido(o, pared, c, 0.5, 8)
            o.revolucion([(0.0095, 0.158), (0.005, 0.185), (0.003, 0.192)], "acero_pulido", 6)


@objeto("numero_mesa", "Número de mesa", "centro de mesa", medidas=(0.07, 0.04, 0.12), donde="centro de mesa, viendo hacia el pasillo", max_tris=80)
def numero_mesa(o, n=7):
    o.cilindro(0.02, 0.006, "laton", 10, bisel=0.0015)
    o.cilindro(0.0018, 0.045, "laton", 4, tapa=False)
    with o.en(0, 0, 0.082, rx=90):
        o.lamina(0.064, 0.08, IMP, uv=ATLAS.uv(f"numero_{n}"), doble=True)


@objeto("letrero_reservado", "Letrero de reservado", "centro de mesa", medidas=(0.13, 0.06, 0.065), donde="mesas apartadas", max_tris=20)
def letrero_reservado(o):
    for s in (-1, 1):
        with o.en(0, s * 0.02, 0.0325, rx=90 - s * 17, rz=0 if s < 0 else 180):
            o.lamina(0.128, 0.064, IMP, uv=ATLAS.uv("reservado"))


@objeto("carta", "Carta del restaurante", "centro de mesa", medidas=(0.21, 0.31, 0.008), donde="sobre el plato o en la estación de meseros", max_tris=60)
def carta(o):
    o.caja(0.21, 0.31, 0.006, "cuero", color_="#1b2d33", r=0.002)
    with o.en(0, 0, 0.0062):
        o.lamina(0.2, 0.3, IMP, uv=ATLAS.uv("carta_portada"))


@objeto("carta_abierta", "Carta abierta", "centro de mesa", medidas=(0.42, 0.31, 0.026), donde="en manos del comensal o sobre la mesa", max_tris=60)
def carta_abierta(o):
    for s, c in ((-1, "carta_dentro"), (1, "carta_vinos")):
        with o.en(s * 0.103, 0, 0.011, ry=s * -6):
            o.caja(0.208, 0.31, 0.004, "cuero", color_="#1b2d33")
            with o.en(0, 0, 0.0042):
                o.lamina(0.196, 0.298, IMP, uv=ATLAS.uv(c))


@objeto("portacuentas", "Portacuentas de cuero con la cuenta", "centro de mesa", medidas=(0.13, 0.24, 0.016), donde="al final, junto a quien paga", max_tris=80)
def portacuentas(o):
    o.caja(0.125, 0.235, 0.008, "cuero", color_="#2a1c14", r=0.003)
    with o.en(0.004, 0.008, 0.0084, rz=-4):
        o.lamina(0.085, 0.2, IMP, uv=ATLAS.uv("cuenta"))
    with o.en(-0.045, -0.02, 0.0085, rz=8):
        o.tubo([(0, -0.065, 0.004), (0, 0.055, 0.004), (0, 0.068, 0.004)], [0.004, 0.004, 0.001], "brillo", seg=5, color_="#101820")


@objeto("mentas", "Platito de mentas", "centro de mesa", medidas=(0.08, 0.08, 0.012), donde="con la cuenta", max_tris=310)
def mentas(o):
    o.revolucion([(0.025, 0), (0.04, 0.012), (0.038, 0.012), (0.024, 0.004), (0, 0.003)], "plata", 12)
    for i in range(5):
        with o.en(0.014 * math.cos(i * 1.4), 0.014 * math.sin(i * 1.4), 0.004 + (i % 2) * 0.002, rz=i * 50):
            o.caja(0.014, 0.014, 0.006, "comida", color_=("#f4f4f0", "#bfe3d0")[i % 2], r=0.002)
