# RLR · Isla La Encantada — Ricardo López Reyero
# Familia PUERTA: los herrajes de todas las puertas de la isla, en cuatro tallas (A cuarto y villa · B club · C lobby · D portón de
# Villa Horizonte). Bronce macizo, pocas líneas y todo con su porqué: bisagra de cinco nudos con perno, remates y tornillos;
# chapa con cinco pernos de 20 mm y pestillo; manija de palanca que regresa a la hoja, o barra forrada en cuero en las grandes.
# Las medidas de la hoja (medio grueso y radio del perno) son las de PUERTAS en herramientas/estudio/kit.py. Quien los coloca es
# kit.puerta, por medio de los conjuntos de conjuntos/puerta.py.
from functools import lru_cache

from lib import Obra, curva, objeto, rect_redondo

_RLR = "Ricardo López Reyero"
M, NEGRO, CUERO = "bronce", "#0d0c0b", "#4a2f1e"
#        medio grueso, radio del perno, alto y vuelo del ala, medida de la chapa, radio y largo de la barra, despegue
TALLAS = {"A": dict(e=0.024, rp=0.013, h=0.150, w=0.056, m=1.0), "B": dict(e=0.027, rp=0.015, h=0.172, w=0.064, m=1.1, rb=0.014, L=0.80, d=0.058, xb=0.105, zb=0.06),
          "C": dict(e=0.032, rp=0.018, h=0.210, w=0.078, m=1.25, rb=0.017, L=1.35, d=0.068, xb=0.130, zb=0.16), "D": dict(e=0.050, rp=0.032, h=0.360, w=0.135, m=1.9, rb=0.028, L=2.40, d=0.110, xb=0.260, zb=0.42)}


def tornillo(o, r, ranura=True):
    """Cabeza avellanada al ras, con su ranura; ve hacia +Z local."""
    o.cilindro(r, 0.0008, M, 9)
    if ranura:
        with o.en(0, 0, 0.0006): o.caja(r * 1.5, r * 0.32, 0.0004, "satinado", NEGRO)


def placa(o, w, h, g, r, tornillos=(), rt=0.0042, ranura=True):
    """Solera de cantos matados en el plano XY, con sus tornillos; crece hacia +Z."""
    o.extrusion(rect_redondo(w, h, r, 3), g, M, bisel=min(0.0012, g * 0.45))
    for k, (x, y) in enumerate(tornillos):
        with o.en(x, y, g - 0.0003, rz=(25, 70, 110, 155)[k % 4]): tornillo(o, rt, ranura)


def _nudos(o, t):
    """El perno: cinco nudos macizos con su junta, y un remate torneado arriba y otro abajo."""
    h, r, n = t["h"], t["rp"], 5; p = h / n
    with o.en(0, 0, -h / 2): o.cilindro(r * 0.80, h, "satinado", 6, NEGRO, tapa=False)
    for i in range(n):
        with o.en(0, 0, -h / 2 + i * p + 0.0005):
            c = r * 0.09; o.revolucion([(r - c, 0), (r, c), (r, p - 0.001 - c), (r - c, p - 0.001)], M, 12)
    k = r * 0.62
    for s in (0, 180):
        with o.en(0, 0, 0, rx=s), o.en(0, 0, h / 2):
            o.revolucion([(r * 0.94, 0), (r * 0.72, k * 0.40), (r * 0.58, k * 0.92), (0, k * 1.12)], M, 10)


def bisagra(o, t):
    """Origen en el eje del perno, a media altura; +Y afuera de la hoja (de donde se ve el perno), +X hacia la hoja."""
    h, w, r, e = t["h"], t["w"], t["rp"], t["e"]; y0 = -r * 0.55; g = 0.0042 * (r / 0.013) ** 0.5; rt = 0.0044 * (r / 0.013) ** 0.7
    _nudos(o, t)
    with o.en(w / 2, y0, 0, rx=-90):                                 # ala sobre la cara de la hoja, con cuatro tornillos
        placa(o, w, h, g, w * 0.16, [(a * w + w * 0.06, b * h) for a in (-0.12, 0.26) for b in (-0.34, 0.34)], rt)
    with o.en(w / 2, y0 - 2 * e, 0, rx=90):                           # la misma por la otra cara: abraza la hoja y va atornillada de lado a lado
        placa(o, w, h, g, w * 0.16, [(a * w + w * 0.06, b * h) for a in (-0.12, 0.26) for b in (-0.34, 0.34)], rt)
    with o.en(0.0022, y0 - e, 0, ry=-90):                       # y la que abraza el canto: se ve con la puerta abierta
        placa(o, h, 2 * e + g, 0.0020, 0.002, [(a * h, 0) for a in (-0.36, 0, 0.36)], rt, False)


def ala(o, t):
    """La mitad que se atornilla al marco (se queda quieta): origen en el mismo perno, la jamba en x = −2 mm."""
    h, r, e = t["h"], t["rp"], t["e"]
    with o.en(-0.0022, -r * 0.55 - e + 0.002, 0, ry=90): placa(o, h * 0.985, 2 * e - 0.006, 0.0020, 0.004, [(a * h, 0) for a in (-0.36, 0, 0.36)], 0.0044 * (r / 0.013) ** 0.7)


PERNOS = (-0.010, 0.056, 0.122, 0.188, 0.254)                          # cinco, parejos; el pestillo va abajo de ellos


def _frente_chapa(o, t):
    m = t["m"]
    placa(o, 0.470 * m, 0.032 * min(m, 1.6), 0.0024, 0.005, [(-0.222 * m, 0), (0.222 * m, 0)], 0.0044 * m)


def cerrojo(o, t):
    """El canto de la hoja: frente de bronce, pestillo y CINCO pernos macizos de 20 mm (más en las tallas grandes)."""
    m = t["m"]; r = 0.0100 * min(m, 1.7)
    with o.en(-0.0006, 0, 0.072 * m, ry=90): _frente_chapa(o, t)
    for z in PERNOS:
        with o.en(0.0016, 0, z * m, ry=90):
            o.cilindro(r * 1.32, 0.0014, "satinado", 14, NEGRO); o.cilindro(r, 0.021 * m, "acero_cepillado", 14, bisel=0.0026)
    with o.en(0.0016, 0, -0.095 * m):                                     # pestillo: la cuña que hace «clac»
        a, b, k = 0.011 * m, 0.016 * m, 0.0095 * min(m, 1.6)
        with o.en(0, 0, -b): o.extrusion([(0, -k), (a, k * 0.55), (a, k), (0, k)], 2 * b, "acero_cepillado", fondo=True)


def contra(o, t, fuera=1):
    """Lo que recibe a los pernos: placa con cinco bocas y su labio. `fuera` = −1 si ve hacia −X (la jamba), +1 si va en la otra hoja."""
    m = t["m"]; r = 0.0106 * min(m, 1.7)
    with o.en(0.0006 * -fuera, 0, 0.072 * m, ry=90 * fuera): _frente_chapa(o, t)
    for z in PERNOS:
        with o.en(0.0018 * fuera, 0, z * m, ry=90 * fuera):
            o.revolucion([(r * 1.34, 0), (r * 1.26, 0.0012), (r, 0.0012), (r * 0.96, 0.0004)], M, 14); o.cilindro(r * 0.98, 0.0005, "satinado", 14, NEGRO)
    with o.en(0.0018 * fuera, 0, -0.095 * m, ry=90 * fuera): o.caja(0.036 * m, 0.022 * min(m, 1.6), 0.0006, "satinado", NEGRO)


def _cilindro(o, m, llave):
    """Por fuera, la boca de la llave; por dentro, la mariposa para echar los pernos."""
    o.revolucion([(0.017 * m, 0), (0.017 * m, 0.003), (0.0155 * m, 0.0042), (0.0095 * m, 0.0042)], M, 16)
    if llave:
        o.cilindro(0.0095 * m, 0.0050, "acero_cepillado", 14, bisel=0.0008)
        with o.en(0, 0, 0.0048): o.caja(0.0022 * m, 0.0088 * m, 0.0005, "satinado", NEGRO)
    else:
        o.cilindro(0.0080 * m, 0.012 * m, M, 12)
        with o.en(0, 0, 0.011 * m): o.extrusion(rect_redondo(0.0105 * m, 0.036 * m, 0.005 * m, 3), 0.011 * m, M, bisel=0.0018)


def _cara(o, t, y, giro, llave, activa):
    """Lo que se ve en una cara de la hoja. Origen en el canto de la chapa; la hoja corre hacia −X."""
    m = t["m"]; s = 1 if giro == 0 else -1
    if "L" not in t:                                                    # manija de palanca con escudo
        x, zc = -0.075, -0.030
        with o.en(x, y, zc, rx=-90 * s): placa(o, 0.056, 0.232, 0.0055, 0.010, [(0, 0.104), (0, -0.104)], 0.0036)
        with o.en(x, y + s * 0.0050, 0, rx=-90 * s): o.revolucion([(0.0215, 0), (0.0215, 0.0030), (0.0195, 0.0044), (0.0125, 0.0050), (0.0112, 0.0090), (0.0108, 0.0420)], M, 16)
        f = lambda a, b, c: (x + a, y + s * b, c)
        o.tubo(curva([f(0.0, 0.044, 0), f(0.0, 0.0535, 0), f(-0.010, 0.0580, 0), f(-0.055, 0.0580, 0.0010), f(-0.112, 0.0565, -0.0010), f(-0.128, 0.0500, -0.0015), f(-0.1315, 0.0340, -0.0015)], 4), 0.0094, M, 10)
        with o.en(x, y + s * 0.0050, -0.094, rx=-90 * s): _cilindro(o, 0.86, llave) if activa else tornillo(o, 0.006)
        return
    r, L, d, x, zb = t["rb"], t["L"], t["d"], -t["xb"], t["zb"]          # barra de piso a hombro, forrada donde va la mano
    yb = y + s * d
    with o.en(x, yb, zb - L / 2): o.revolucion([(0, 0), (r * 0.86, 0), (r, r * 0.16), (r, L - r * 0.16), (r * 0.86, L), (0, L)], M, 18)
    lf = L * 0.40
    with o.en(x, yb, zb - lf / 2): o.revolucion([(r, 0), (r * 1.13, 0.003), (r * 1.13, lf - 0.003), (r, lf)], "cuero", 18, CUERO)
    for q in (-1, 1):
        with o.en(x, yb, zb + q * lf / 2 - r * 0.20): o.revolucion([(r, 0), (r * 1.24, r * 0.06), (r * 1.24, r * 0.34), (r, r * 0.40)], M, 18)
        with o.en(x, y, zb + q * L * 0.385, rx=-90 * s): o.revolucion([(r * 1.55, 0), (r * 1.55, 0.0035), (r * 1.40, 0.0055), (r * 0.72, 0.0060), (r * 0.66, d)], M, 16)
    if activa:
        with o.en(-0.052 * min(m, 1.5), y, 0, rx=-90 * s): _cilindro(o, m * 0.95, llave)


def chapa(o, t, activa=True):
    cerrojo(o, t) if activa else contra(o, t)
    _cara(o, t, t["e"], 0, False, activa); _cara(o, t, -t["e"], 180, True, activa)


PIEZAS = {}


@lru_cache(None)
def bajo(id_):
    """Cuánto baja la pieza de su origen (la manija, el perno): en el catálogo se apoya en el piso y el conjunto la regresa a su lugar."""
    o = Obra(id_); PIEZAS[id_](o); return round(-float(o.caja_de()[0][2]), 4)


def pieza(id_, nombre, sub, donde, tope, f):
    PIEZAS[id_] = f

    def parada(o):
        with o.en(0, 0, bajo(id_)): f(o)
    objeto(id_, nombre, sub, donde=donde, max_tris=tope)(parada)


NOMBRE = {"A": "de cuarto y villa", "B": "de puerta ancha", "C": "de puerta alta", "D": "del portón de 5 metros"}
for _k, _t in TALLAS.items():
    pieza(f"puerta_bisagra_{_k.lower()}", f"Bisagra maciza {NOMBRE[_k]}", "bisagras", "cinco en cada puerta", 1200, lambda o, t=_t: bisagra(o, t))
    pieza(f"puerta_ala_{_k.lower()}", f"Ala de marco {NOMBRE[_k]}", "bisagras", "en la jamba, frente a cada bisagra", 300, lambda o, t=_t: ala(o, t))
    pieza(f"puerta_chapa_{_k.lower()}", f"Chapa de cinco pernos {NOMBRE[_k]}", "chapas", "en el canto de la puerta", 2750, lambda o, t=_t: chapa(o, t))
    pieza(f"puerta_pasiva_{_k.lower()}", f"Manija de la hoja que recibe {NOMBRE[_k]}", "chapas", "en la segunda hoja de una puerta doble", 2700, lambda o, t=_t: chapa(o, t, False))
    pieza(f"puerta_contra_{_k.lower()}", f"Contra con cinco bocas {NOMBRE[_k]}", "chapas", "en la jamba, frente a los pernos", 880, lambda o, t=_t: contra(o, t, -1))


def unero(o):
    for s in (1, -1):
        with o.en(-0.055, s * 0.018, 0, rx=-90 * s):
            placa(o, 0.052, 0.190, 0.0030, 0.012, [(0, 0.085), (0, -0.085)], 0.0034)
            with o.en(0, 0, 0.0030): o.extrusion(rect_redondo(0.034, 0.136, 0.012, 4), 0.0004, "metal", "#2b2018")
            with o.en(0.0135, 0, 0.0028): o.caja(0.0045, 0.110, 0.0022, M, r=0.0009)
    with o.en(-0.0004, 0, 0, ry=90): placa(o, 0.120, 0.022, 0.0022, 0.006, [(-0.051, 0), (0.051, 0)], 0.0030)
    with o.en(0.0018, 0, 0, ry=90): o.extrusion(rect_redondo(0.062, 0.011, 0.005, 3), 0.0004, "metal", "#2b2018")


pieza("puerta_unero", "Uñero de bronce para puerta corrediza", "chapas", "en el canto de la corrediza del baño", 880, unero)
