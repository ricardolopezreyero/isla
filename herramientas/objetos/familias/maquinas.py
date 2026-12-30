# RLR · Isla La Encantada — Ricardo López Reyero
# Familia MÁQUINAS (1 de 2): lo que hace funcionar la isla y casi nadie ve. Aquí el agua y el clima: enfriadores, condensadoras, bombas,
# tanques, filtros, válvulas y manómetros. Lo eléctrico, la seguridad y las herramientas están en maquinas_electrico.py.
# Las medidas y las bocas de conexión salen de herramientas/estudio/servicios.py (MAQ): el tubo siempre llega a donde la máquina lo espera.
# Marcas inventadas: «Brisamar» (clima), «Manantial» (agua), «Centella» (electricidad), «Faro» (seguridad).
#   python3 herramientas/objetos/fabrica_objetos.py --familia maquinas
import math

from lib import Atlas, arco, circulo, curva, fuente, objeto, rect_redondo, texto_centrado
from servicios import LINEAS, MAQ

_RLR = "Ricardo López Reyero"
BLANCO, HUESO, GRIS, GRAFITO, NEGRO = "#e6e5de", "#d5d2c6", "#a3a8aa", "#3b4043", "#1b1d1f"
AZUL, VERDE, ROJO, AMAR, ORO, TURQ = "#1f5f9e", "#3e5d49", "#b3271e", "#e2b322", "#c9a65f", "#1f8f96"
INOX, HIERRO, COBRE = "acero_cepillado", "hierro", "cobre"

# ── Impresos: placas, carátulas, letreros de tubo, planos y bitácora ─────────────────────────────────────────────────────
ATLAS = Atlas("maquinas")
IMP = ATLAS.material


def _placa(marca, que, renglones, fondo="#cfd2d2"):
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill=fondo)
        d.rectangle([2, 2, w - 3, h - 3], outline="#4a4f52")
        d.rectangle([3, 3, w - 4, 19], fill="#23343c")
        d.text((8, 5), marca, font=fuente("serif_b", 11), fill="#e3c98f")
        d.text((8, 22), que, font=fuente("sans_b", 9), fill="#1b1d1f")
        for i, r in enumerate(renglones):
            d.line([6, 45 + i * 12, w - 7, 45 + i * 12], fill="#9aa0a2")
            d.text((8, 34 + i * 12), r, font=fuente("sans", 8), fill="#23282a")
    return pinta


PLACAS = {
    "chiller": ("BRISAMAR", "Enfriador de agua por aire", ["Capacidad  120 TR", "Agua  6 °C → 12 °C", "Tensión  480 V · 3 F · 60 Hz", "Ruido  62 dB a 10 m"]),
    "condensadora": ("BRISAMAR", "Unidad exterior inversor", ["Capacidad  5 TR", "Tensión  220 V · 60 Hz", "Ruido  48 dB a 1 m", "Protección marina"]),
    "bomba_calor": ("BRISAMAR", "Bomba de calor", ["Potencia térmica  12 kW", "Rinde 4.6 por cada kW", "Tensión  220 V · 60 Hz", "Salida  hasta 60 °C"]),
    "manejadora": ("BRISAMAR", "Manejadora de aire", ["Caudal  6 800 m³/h", "Filtros  MERV 8 + 13", "Motor  3 HP variable", "Serpentín  4 hileras"]),
    "bomba": ("MANANTIAL", "Bomba centrífuga", ["Gasto  24 m³/h", "Carga  32 m", "Motor  7.5 HP · 3 500 rpm", "Sello mecánico"]),
    "hidro": ("MANANTIAL", "Equipo hidroneumático", ["Tanque  120 L", "Arranca a 2.8 kg/cm²", "Para a 4.2 kg/cm²", "Motor  1 HP variable"]),
    "tanque": ("MANANTIAL", "Termotanque inoxidable", ["Capacidad  300 L", "Trabajo  60 °C · 6 kg/cm²", "Ánodo  revisar cada año", "Aislado  75 mm"]),
    "osmosis": ("MANANTIAL", "Desalinizadora por ósmosis", ["Produce  300 m³ al día", "Presión  58 kg/cm²", "Recupera energía  sí", "Sal  de 36 a 0.3 g/L"]),
    "trafo": ("CENTELLA", "Transformador de pedestal", ["Capacidad  300 kVA", "13 200 / 220-127 V", "Aceite vegetal", "Impedancia  4 %"]),
    "planta": ("CENTELLA", "Planta de emergencia", ["Potencia  500 kW", "Entra en  8 segundos", "480 V · 60 Hz", "Ruido  68 dB a 7 m"]),
}
for _k, (_m, _q, _r) in PLACAS.items():
    ATLAS.celda("placa_" + _k, 168, 84, _placa(_m, _q, _r))


def _letrero_tubo(texto, fondo, al_reves=False):
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill=fondo)
        claro = sum(int(fondo[i:i + 2], 16) for i in (1, 3, 5)) > 400
        t = "#1b1d1f" if claro else "#f4f2ec"
        px = 13
        while d.textlength(texto, font=fuente("sans_b", px)) > w - 38 and px > 7:
            px -= 1
        d.text((30 if al_reves else 6, h / 2 - px * 0.62), texto, font=fuente("sans_b", px), fill=t)
        d.polygon([(24, h * 0.2), (6, h / 2), (24, h * 0.8)] if al_reves else [(w - 24, h * 0.2), (w - 6, h / 2), (w - 24, h * 0.8)], fill=t)
    return pinta


for _k, _l in LINEAS.items():
    for _p, _r in (("tubo_", False), ("tuboi_", True)):                    # con la flecha a la derecha y a la izquierda: se lee desde los dos lados
        ATLAS.celda(_p + _k, 166, 21, _letrero_tubo(_l["t"], _l["c"] if _l["c"].startswith("#") else "#d9dcdc", _r))


def _caratula(unidad, tope, zona, aguja):
    """Carátula de manómetro o termómetro: arco de 270°, zona buena en verde, aguja en `aguja` (0–1)."""
    def pinta(d, w, h):
        c = w / 2
        d.rectangle([0, 0, w, h], fill="#f3f1ea")
        R = w / 2 - 5
        for a0, a1, col in ((0, zona[0], "#d8d5ca"), (zona[0], zona[1], "#3c8a56"), (zona[1], 1, "#b3271e")):
            d.arc([5, 5, w - 6, h - 6], 135 + 270 * a0, 135 + 270 * a1, fill=col, width=5)
        for i in range(21):
            a = math.radians(135 + 270 * i / 20)
            r1 = R - (13 if i % 4 == 0 else 9)
            d.line([c + math.cos(a) * (R - 5), c + math.sin(a) * (R - 5), c + math.cos(a) * r1, c + math.sin(a) * r1], fill="#1b1d1f", width=2 if i % 4 == 0 else 1)
            if i % 4 == 0:
                texto_centrado(d, c + math.cos(a) * (R - 22), c + math.sin(a) * (R - 22) - 5, f"{tope * i / 20:g}", fuente("sans", 9), "#1b1d1f")
        texto_centrado(d, c, h * 0.64, unidad, fuente("sans", 9), "#4a4f52")
        a = math.radians(135 + 270 * aguja)
        d.line([c - math.cos(a) * 9, c - math.sin(a) * 9, c + math.cos(a) * (R - 14), c + math.sin(a) * (R - 14)], fill="#b3271e", width=3)
        d.ellipse([c - 5, c - 5, c + 5, c + 5], fill="#1b1d1f")
    return pinta


ATLAS.celda("manometro", 104, 104, _caratula("kg/cm²", 10, (0.28, 0.62), 0.42))
ATLAS.celda("manometro_alto", 104, 104, _caratula("kg/cm²", 100, (0.45, 0.68), 0.58))
ATLAS.celda("termometro", 104, 104, _caratula("°C", 100, (0.5, 0.68), 0.6))


# ── Ayudas de modelado ─────────────────────────────────────────────────────────────────────────────────────────────────
def L(o, x0, x1, y0, y1, z0, z1, mat, c=None, r=0.0):
    """Caja por sus seis límites."""
    with o.en((x0 + x1) / 2, (y0 + y1) / 2, z0):
        o.caja(abs(x1 - x0), abs(y1 - y0), z1 - z0, mat, c, r=r)


def rot(o, celda, w, h, x, y, z, rz=0.0, rx=0.0):
    """Impreso de pie que ve hacia +Y (girado `rz`); (x, y, z) = centro de su canto de abajo."""
    with o.en(x, y, z, rz=rz + 180, rx=90 - rx):
        with o.en(0, h / 2, 0):
            o.lamina(w, h, IMP, uv=ATLAS.uv(celda))


def acostado(o, x, y, z, eje):
    """Marco con +Z a lo largo de `eje` (+x, -x, +y, -y, +z, -z): para bridas, tapas y tubos acostados."""
    g = {"+x": dict(ry=90), "-x": dict(ry=-90), "+y": dict(rx=-90), "-y": dict(rx=90), "+z": {}, "-z": dict(rx=180)}[eje]
    return o.en(x, y, z, **g)


def brida(o, r, mat="satinado", c=GRIS, g=0.016, tornillos=6, seg=14):
    """Una brida sobre z = 0, con sus tornillos."""
    o.cilindro(r, g, mat, seg, c, fondo=True)
    for i in range(tornillos):
        a = 2 * math.pi * (i + 0.5) / tornillos
        with o.en(math.cos(a) * r * 0.80, math.sin(a) * r * 0.80, -0.006):
            o.cilindro(r * 0.085 + 0.002, g + 0.012, INOX, 5, fondo=True)


def bocas(o, tipo, **d):
    """Dibuja el cabo de cada boca de la máquina, del diámetro que se le diga: bridado si es grueso, con tuerca si es delgado."""
    for n, (x, y, z, e) in MAQ[tipo]["b"].items():
        if n not in d:
            continue
        k = d[n]
        with acostado(o, x, y, z, e):
            if isinstance(k, tuple):                                       # canalización eléctrica: contratuerca y conector
                with o.en(0, 0, -0.018): o.cilindro(k[0] * 0.72, 0.022, INOX, 8)
            elif k > 0.07:
                with o.en(0, 0, -0.10): o.cilindro(k / 2, 0.10, "satinado", 12, GRIS, tapa=False)
                with o.en(0, 0, -0.018): brida(o, k * 0.86, c=GRIS)
            else:
                with o.en(0, 0, -0.06): o.cilindro(k / 2, 0.06, COBRE if n in ("refri",) else "satinado", 9, GRIS, tapa=False)
                with o.en(0, 0, -0.022): o.cilindro(k * 0.78, 0.022, "satinado", 6, ORO, fondo=True)


def persiana(o, x0, x1, z0, z1, y, n, c, rz=0.0, hondo=0.018):
    """Rejilla de tablillas inclinadas en el plano y (viendo a +Y)."""
    h = (z1 - z0) / n
    for i in range(n):
        with o.en((x0 + x1) / 2, y - hondo * 0.4, z0 + h * i + h * 0.12, rx=-32):
            o.caja(x1 - x0, 0.004, h * 1.02, "satinado", c)


def rejilla_aspas(o, x, y, z, r, eje, c=GRAFITO):
    """Boca de ventilador: pozo oscuro, arillo y guarda de alambre. Las aspas las pone y las gira la web (ancla `aspas`)."""
    with acostado(o, x, y, z, "+z" if eje == "z" else "+y"):
        o.revolucion([(r * 1.10, 0.0), (r * 1.10, 0.022), (r * 1.0, 0.026), (r * 0.985, 0.0), (r * 0.985, -0.10), (0, -0.10)], "satinado", 20, [c, c, c, NEGRO, NEGRO, NEGRO])
        for k in (0.34, 0.68):
            o.tubo([(math.cos(2 * math.pi * i / 16) * r * k, math.sin(2 * math.pi * i / 16) * r * k, 0.020) for i in range(16)], 0.0028, "satinado", 3, c, cerrado=True)
        for i in range(8):
            a = math.pi * i / 4
            o.tubo([(math.cos(a) * r * 0.13, math.sin(a) * r * 0.13, 0.022), (math.cos(a) * r, math.sin(a) * r, 0.022)], 0.0028, "satinado", 3, c, tapas=False)
        with o.en(0, 0, 0.012): o.cilindro(r * 0.15, 0.012, "satinado", 10, c)


def patas(o, x, y, z, c=GRAFITO, lado=0.09, hule=True):
    """Cuatro tacones de neopreno en (±x, ±y), con su placa: así la máquina no le pasa su temblor a la losa."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            with o.en(sx * x, sy * y):
                o.caja(lado, lado, z * 0.55 if hule else z, "mate", NEGRO)
                if hule:
                    with o.en(0, 0, z * 0.55): o.caja(lado * 0.82, lado * 0.82, z * 0.45, "satinado", c)


def motor(o, r, largo, c, seg=14, aletas=6):
    """Motor eléctrico acostado sobre +Z del marco: carcasa con aletas, tapa del ventilador y caja de conexiones."""
    o.cilindro(r, largo * 0.72, "satinado", seg, c)
    for i in range(aletas):
        a = math.pi * 2 * (i + 0.5) / aletas
        with o.en(0, 0, largo * 0.06, rz=math.degrees(a)):
            with o.en(r + 0.006, 0): o.caja(0.018, 0.006, largo * 0.60, "satinado", c)
    with o.en(0, 0, largo * 0.72): o.cilindro(r * 1.03, largo * 0.28, "satinado", seg, GRAFITO, r2=r * 0.95, bisel=r * 0.18)


def manija(o, x, y, z, alto=0.12):
    """Jaladera de puerta de registro, viendo a +Y."""
    o.tubo([(x, y, z), (x, y + 0.028, z + 0.01), (x, y + 0.028, z + alto - 0.01), (x, y, z + alto)], 0.006, "satinado", 5, NEGRO)


# ── Clima ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
@objeto("maq_chiller", "Enfriador central de agua", "clima", medidas=(5.0, 2.2, 2.38), donde="patio de servicio", max_tris=7930, v=1)
def maq_chiller(o):
    for sy in (-1, 1):                                                     # largueros y marco
        L(o, -2.48, 2.48, sy * 1.06 - 0.05, sy * 1.06 + 0.05, 0.10, 0.24, "satinado", GRAFITO)
        for x in (-2.44, -1.2, 0, 1.2, 2.44):
            L(o, x - 0.04, x + 0.04, sy * 1.06 - 0.04, sy * 1.06 + 0.04, 0.24, 1.22, "satinado", BLANCO)
    for x in (-2.2, -0.75, 0.75, 2.2):
        for sy in (-1, 1): L(o, x - 0.10, x + 0.10, sy * 1.06 - 0.09, sy * 1.06 + 0.09, 0, 0.10, "mate", NEGRO)
    for x in (-2.44, -1.22, 0, 1.22, 2.44): L(o, x - 0.03, x + 0.03, -1.0, 1.0, 0.16, 0.24, "satinado", GRAFITO)
    # serpentines en V con su lámina, y tapa con ocho ventiladores
    for i in range(4):
        x0, x1 = -2.42 + i * 1.21 + 0.03, -2.42 + (i + 1) * 1.21 - 0.03
        for sy in (-1, 1):
            P = [(x0, sy * 1.07, 2.18), (x1, sy * 1.07, 2.18), (x1, sy * 0.42, 1.24), (x0, sy * 0.42, 1.24)]
            o.malla(P, [(0, 1, 2), (0, 2, 3)] if sy < 0 else [(0, 2, 1), (0, 3, 2)], "satinado", "#54595c", 5)
            for k in range(1, 14):                                         # las aletas, a contraluz
                t = k / 14; y, z = sy * (1.075 - 0.65 * t), 2.18 - 0.94 * t
                L(o, x0, x1, y - 0.004, y + 0.004, z - 0.004, z + 0.004, "satinado", GRIS)
    L(o, -2.5, 2.5, -1.10, 1.10, 2.19, 2.33, "satinado", BLANCO)
    for sx in (-1, 1):
        P = [(sx * 2.49, -1.08, 2.20), (sx * 2.49, 1.08, 2.20), (sx * 2.49, 0.44, 1.24), (sx * 2.49, -0.44, 1.24)]
        o.malla(P, [(0, 1, 2), (0, 2, 3)], "satinado", BLANCO, 5)
    for x, y, z, r, e in MAQ["chiller"]["aspas"]: rejilla_aspas(o, x, y, z, r, e)
    # dos compresores de tornillo, evaporador y tubería de cobre
    for x in (-1.25, 0.35):
        with acostado(o, x - 0.40, -0.55, 0.62, "+x"): motor(o, 0.21, 0.95, GRAFITO, 16)
        L(o, x - 0.30, x + 0.28, -0.70, -0.40, 0.24, 0.43, "satinado", GRAFITO)
        o.tubo(curva([(x + 0.1, -0.55, 0.82), (x + 0.1, -0.55, 1.06), (x + 0.1, -0.2, 1.20), (x + 0.1, 0.0, 1.30)], 3), 0.038, COBRE, 8)
        o.tubo(curva([(x + 0.35, -0.42, 0.66), (x + 0.35, -0.1, 0.70), (x + 0.35, 0.18, 0.70)], 3), 0.045, "mate", 8, NEGRO)
    with acostado(o, -1.7, 0.42, 0.58, "+x"): o.cilindro(0.26, 3.6, "mate", 18, NEGRO, fondo=True, bisel=0.04)
    for x in (-1.2, 0.0, 1.2): L(o, x - 0.05, x + 0.05, 0.22, 0.62, 0.24, 0.36, "satinado", GRAFITO)
    o.tubo([(1.9, 0.40, 0.55), (2.45, 0.40, 0.55)], 0.055, INOX, 10)
    o.tubo(curva([(1.75, 0.30, 0.45), (1.95, -0.1, 0.45), (2.1, -0.4, 0.55), (2.45, -0.40, 0.55)], 3), 0.055, INOX, 10)
    # tablero de control en la cabecera
    L(o, -2.49, -2.17, 0.20, 1.02, 0.30, 1.20, "satinado", BLANCO, r=0.012)
    with o.en(-2.49, 0.61, 0, rz=90):
        L(o, -0.36, -0.02, 0, 0.012, 0.36, 1.14, "satinado", HUESO); L(o, 0.02, 0.36, 0, 0.012, 0.36, 1.14, "satinado", HUESO)
        L(o, 0.08, 0.30, 0.012, 0.016, 0.86, 1.02, "luz_pantalla", "#2b6f86"); manija(o, -0.05, 0.012, 0.66)
        rot(o, "placa_chiller", 0.26, 0.13, -0.19, 0.016, 0.90)
    bocas(o, "chiller", ida=0.11, ret=0.11, fuerza=(0.05,))


@objeto("maq_condensadora", "Condensadora silenciosa de dos ventiladores", "clima", medidas=(0.97, 0.46, 1.36), donde="azoteas y patios de servicio", max_tris=1500)
def maq_condensadora(o):
    for sx in (-1, 1): L(o, sx * 0.33 - 0.03, sx * 0.33 + 0.03, -0.21, 0.21, 0, 0.05, "mate", NEGRO)
    L(o, -0.475, 0.455, -0.20, 0.20, 0.05, 1.35, "satinado", BLANCO, r=0.012)
    for x, y, z, r, e in MAQ["condensadora"]["aspas"]: rejilla_aspas(o, x, y, z, r, e)
    L(o, 0.205, 0.45, 0.198, 0.206, 0.10, 1.30, "satinado", HUESO)
    rot(o, "placa_condensadora", 0.19, 0.095, 0.325, 0.208, 1.10); manija(o, 0.23, 0.206, 0.55, 0.10)
    for k in range(20): L(o, -0.44, 0.42, -0.209, -0.20, 0.12 + k * 0.058, 0.128 + k * 0.058, "satinado", "#5d6265")
    with o.en(0.455, -0.09, 0): L(o, 0, 0.022, -0.09, 0.09, 0.08, 0.60, "satinado", HUESO)
    bocas(o, "condensadora", refri=0.046, fuerza=(0.034,))


@objeto("maq_bomba_calor", "Bomba de calor para agua", "clima", medidas=(0.97, 0.46, 0.86), donde="patio de cada villa", max_tris=900)
def maq_bomba_calor(o):
    for sx in (-1, 1): L(o, sx * 0.33 - 0.03, sx * 0.33 + 0.03, -0.21, 0.21, 0, 0.05, "mate", NEGRO)
    L(o, -0.475, 0.455, -0.20, 0.20, 0.05, 0.85, "satinado", GRAFITO, r=0.014)
    for x, y, z, r, e in MAQ["bomba_calor"]["aspas"]: rejilla_aspas(o, x, y, z, r, e, NEGRO)
    L(o, 0.225, 0.44, 0.198, 0.206, 0.10, 0.80, "satinado", "#4a5054")
    L(o, 0.265, 0.40, 0.206, 0.210, 0.62, 0.71, "luz_pantalla", "#2f7f8d"); rot(o, "placa_bomba_calor", 0.17, 0.085, 0.332, 0.208, 0.16)
    bocas(o, "bomba_calor", fria=0.05, caliente=0.05, fuerza=(0.034,))


@objeto("maq_unidad_frio", "Unidad condensadora de cámara fría", "clima", medidas=(1.06, 0.75, 0.73), donde="azotea del restaurante", max_tris=1300)
def maq_unidad_frio(o):
    for sx in (-1, 1): L(o, sx * 0.46 - 0.025, sx * 0.46 + 0.025, -0.36, 0.36, 0, 0.06, "satinado", GRAFITO)
    L(o, -0.52, 0.32, 0.06, 0.34, 0.06, 0.72, "satinado", "#5d6265")
    for x, y, z, r, e in MAQ["unidad_frio"]["aspas"]: rejilla_aspas(o, x, y, z, r, e)
    L(o, -0.52, 0.32, 0.335, 0.345, 0.06, 0.12, "satinado", GRIS)
    with o.en(-0.18, -0.14, 0.06): o.cilindro(0.13, 0.34, "satinado", 16, NEGRO, bisel=0.05)                 # compresor hermético y recibidor
    with acostado(o, 0.02, -0.20, 0.15, "+x"): o.cilindro(0.075, 0.44, "satinado", 12, "#6d7478", fondo=True, bisel=0.02)
    o.tubo(curva([(-0.18, -0.10, 0.38), (-0.12, -0.05, 0.50), (0.05, 0.02, 0.50), (0.10, 0.08, 0.40)], 3), 0.011, COBRE, 6)
    o.tubo(curva([(0.40, -0.20, 0.20), (0.44, -0.12, 0.20), (0.50, -0.10, 0.20)], 2), 0.012, COBRE, 6)
    L(o, 0.34, 0.51, 0.08, 0.32, 0.12, 0.52, "satinado", BLANCO)
    bocas(o, "unidad_frio", refri=0.046, fuerza=(0.034,))


@objeto("maq_manejadora", "Manejadora de aire", "clima", medidas=(2.62, 1.24, 1.36), donde="azoteas y cuartos de máquinas", max_tris=720)
def maq_manejadora(o):
    for x in (-1.1, 0, 1.1): L(o, x - 0.05, x + 0.05, -0.58, 0.58, 0, 0.10, "mate", NEGRO)
    L(o, -1.27, 1.27, -0.58, 0.575, 0.10, 1.34, "satinado", BLANCO, r=0.02)
    for x in (-1.27, -0.30, 0.30, 0.95, 1.27):                              # perfiles de aluminio y puertas de registro
        L(o, x - 0.02, x + 0.02, 0.575, 0.590, 0.10, 1.34, INOX)
    for z in (0.10, 1.32): L(o, -1.29, 1.29, 0.575, 0.590, z, z + 0.022, INOX)
    for x0, x1 in ((-1.22, -0.36), (0.98, 1.23)):
        L(o, x0, x1, 0.575, 0.588, 0.17, 1.28, "satinado", HUESO)
    manija(o, -0.42, 0.588, 0.62); manija(o, 1.02, 0.588, 0.62)
    with acostado(o, -0.95, 0.588, 0.88, "+y"): o.cilindro(0.10, 0.012, "satinado", 14, NEGRO)       # mirilla del ventilador
    rot(o, "placa_manejadora", 0.30, 0.15, 0.66, 0.592, 1.06)
    for sx, w in ((-1, 0.72), (1, 0.80)):                                   # collarines de los ductos
        x = sx * 1.27
        for y0, y1, z0, z1 in ((-w / 2, w / 2, 0.44, 0.47), (-w / 2, w / 2, 1.01, 1.04), (-w / 2, -w / 2 + 0.03, 0.44, 1.04), (w / 2 - 0.03, w / 2, 0.44, 1.04)):
            L(o, min(x, x + sx * 0.035), max(x, x + sx * 0.035), y0, y1, z0, z1, INOX)
        L(o, min(x, x + sx * 0.01), max(x, x + sx * 0.01), -w / 2, w / 2, 0.46, 1.02, "mate", NEGRO)
    for x, z in ((0.35, 0.34), (0.60, 0.62)):
        with acostado(o, x, 0.578, z, "+y"): o.cilindro(0.062, 0.02, "mate", 10, NEGRO)
    bocas(o, "manejadora", ida=0.06, ret=0.06, condensado=0.036, fuerza=(0.034,))


@objeto("maq_extractor", "Extractor de azotea", "clima", medidas=(0.78, 0.78, 0.66), donde="azoteas, sobre los baños", max_tris=700)
def maq_extractor(o):
    L(o, -0.30, 0.30, -0.30, 0.30, 0, 0.24, INOX, r=0.01)                  # base con su faldón impermeabilizado
    o.revolucion([(0.27, 0.24), (0.27, 0.34), (0.36, 0.36), (0.38, 0.42), (0.35, 0.50), (0.22, 0.58), (0, 0.61)], "satinado", 22, BLANCO, suave=40)
    for i in range(12):
        a = i * 30
        with o.en(0, 0, 0.30, rz=a):
            with o.en(0.30, 0): o.caja(0.05, 0.006, 0.055, "satinado", GRAFITO)
    with o.en(0, 0, 0.60): o.cilindro(0.028, 0.04, "satinado", 8, GRAFITO, bisel=0.008)
    bocas(o, "extractor", fuerza=(0.03,))


@objeto("maq_extractor_cocina", "Extractor de campana, descarga hacia arriba", "clima", medidas=(1.08, 1.08, 1.16), donde="azotea del restaurante", max_tris=680)
def maq_extractor_cocina(o):
    L(o, -0.42, 0.42, -0.42, 0.42, 0, 0.36, INOX, r=0.012)
    o.revolucion([(0.40, 0.36), (0.46, 0.40), (0.52, 0.52), (0.52, 0.78), (0.44, 0.96), (0.42, 1.15), (0.40, 1.15), (0.40, 0.96)], "satinado", 26, [GRIS] * 6 + [NEGRO] * 2, suave=35)
    with o.en(0, 0, 0.92): o.cilindro(0.40, 0.004, "mate", 20, NEGRO)
    for k in (-0.2, 0.0, 0.2): o.tubo([(-math.sqrt(0.16 - k * k), k, 1.13), (math.sqrt(0.16 - k * k), k, 1.13)], 0.005, INOX, 4, tapas=False)
    L(o, -0.20, 0.20, 0.42, 0.52, 0.10, 0.28, INOX)                        # caja recolectora de grasa, con su cajón
    L(o, -0.17, 0.17, 0.52, 0.528, 0.12, 0.25, "satinado", GRIS); manija(o, 0, 0.528, 0.14, 0.09)
    for sx in (-1, 1): L(o, sx * 0.40 - 0.03, sx * 0.40 + 0.03, -0.46, -0.42, 0.30, 0.44, "satinado", NEGRO)     # bisagras para limpiarlo
    bocas(o, "extractor_cocina", fuerza=(0.034,))


@objeto("maq_termostato", "Termostato de pared", "clima", medidas=(0.088, 0.018, 0.128), donde="junto al apagador de cada cuarto", max_tris=140)
def maq_termostato(o):
    L(o, -0.044, 0.044, 0, 0.014, 0, 0.128, "satinado", "#efece3", r=0.004)
    rot(o, "termostato", 0.070, 0.078, 0, 0.0146, 0.040)
    with acostado(o, 0, 0.013, 0.022, "+y"): o.cilindro(0.009, 0.005, "laton", 12, bisel=0.001)


ATLAS.celda("termostato", 90, 100, lambda d, w, h: (d.rectangle([0, 0, w, h], fill="#10262d"), texto_centrado(d, w / 2, 8, "Brisa de apoyo", fuente("sans", 9), "#8fc3c4"),
            texto_centrado(d, w / 2, 24, "24°", fuente("sans", 40), "#f4f2ec"), texto_centrado(d, w / 2, 76, "silencioso", fuente("cursiva", 10), "#d9b77a")))


@objeto("maq_difusor", "Difusor lineal de aire", "clima", medidas=(1.20, 0.11, 0.022), donde="plafón, junto al clóset", max_tris=120)
def maq_difusor(o):
    for y in (-0.05, 0.05): L(o, -0.60, 0.60, y - 0.005, y + 0.005, 0, 0.012, "satinado", "#efece3")
    for x in (-0.597, 0.597): L(o, x - 0.003, x + 0.003, -0.05, 0.05, 0, 0.012, "satinado", "#efece3")
    L(o, -0.597, 0.597, -0.046, 0.046, 0.016, 0.022, "mate", NEGRO)
    for y in (-0.022, 0.0, 0.022):
        with o.en(0, y, 0.003, rx=24): o.caja(1.19, 0.003, 0.012, "satinado", "#dcd8cc")


# ── Agua ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
def _bomba_acostada(o, c, r=0.095, largo=0.40, voluta=0.13):
    """Bomba centrífuga acostada, con el eje en +X del marco: voluta, cople con guarda y motor."""
    with acostado(o, -0.29, 0, 0.0, "+x"): o.cilindro(0.052, 0.05, "satinado", 12, c, fondo=True)
    with acostado(o, -0.25, 0, 0.0, "+x"): o.cilindro(voluta, 0.10, "satinado", 18, c, fondo=True, bisel=0.03)
    L(o, -0.24, -0.17, voluta * 0.35, voluta * 1.0, -0.03, voluta * 1.1, "satinado", c, r=0.02)
    with acostado(o, -0.15, 0, 0.0, "+x"): o.cilindro(0.075, 0.09, "satinado", 12, AMAR)                # guarda del cople
    with acostado(o, -0.06, 0, 0.0, "+x"): motor(o, r, largo, c)
    L(o, 0.02, 0.15, -0.055, 0.055, r - 0.01, r + 0.055, "satinado", GRAFITO)


@objeto("maq_bomba", "Bomba centrífuga", "agua", medidas=(0.774, 0.31, 0.464), donde="cuartos de bombas", max_tris=1070)
def maq_bomba(o):
    L(o, -0.38, 0.38, -0.15, 0.15, 0.03, 0.09, "satinado", GRAFITO)
    patas(o, 0.31, 0.11, 0.03, hule=False)
    with o.en(0, 0, 0.22): _bomba_acostada(o, AZUL)
    L(o, -0.05, 0.22, -0.05, 0.05, 0.09, 0.14, "satinado", GRAFITO)
    with o.en(-0.22, 0, 0.32): o.cilindro(0.038, 0.13, "satinado", 12, AZUL, tapa=False)
    bocas(o, "bomba", suc=0.075, des=0.075, fuerza=(0.034,))


@objeto("maq_bomba_par", "Par de bombas en base antivibratoria", "agua", medidas=(1.72, 1.36, 1.10), donde="patio de servicio y cuartos de máquinas", max_tris=5200)
def maq_bomba_par(o):
    L(o, -0.80, 0.80, -0.60, 0.60, 0.09, 0.20, "satinado", "#77797a")       # losa de inercia sobre resortes
    for sx in (-1, 1):
        for sy in (-1, 1):
            with o.en(sx * 0.70, sy * 0.52):
                o.cilindro(0.07, 0.02, "satinado", 10, GRAFITO)
                o.tubo([(math.cos(i * 1.2) * 0.04, math.sin(i * 1.2) * 0.04, 0.02 + i * 0.0048) for i in range(16)], 0.007, "satinado", 4, AMAR)
    for sy in (-1, 1):
        with o.en(0.10, sy * 0.33, 0.40): _bomba_acostada(o, AZUL, 0.11, 0.48, 0.15)
        L(o, 0.02, 0.36, sy * 0.33 - 0.09, sy * 0.33 + 0.09, 0.20, 0.30, "satinado", GRAFITO)
        # succión y descarga con sus válvulas, junta flexible y manómetro
        o.tubo([(-0.62, sy * 0.33, 0.40), (-0.19, sy * 0.33, 0.40)], 0.045, "satinado", 10, GRIS)
        with o.en(-0.12, sy * 0.33, 0.50): o.cilindro(0.040, 0.42, "satinado", 10, GRIS, tapa=False)
        with o.en(-0.12, sy * 0.33, 0.56): o.revolucion([(0.055, 0), (0.062, 0.02), (0.05, 0.04), (0.062, 0.06), (0.055, 0.08)], "mate", 12, NEGRO)
        for z in (0.55, 0.64, 0.80):
            with o.en(-0.12, sy * 0.33, z): o.cilindro(0.075, 0.014, "satinado", 12, GRIS, fondo=True)
        with acostado(o, -0.12, sy * 0.33, 0.72, "+y"): o.tubo([(math.cos(i * 0.785) * 0.085, math.sin(i * 0.785) * 0.085, 0.10) for i in range(8)], 0.008, "satinado", 4, ROJO, cerrado=True); o.cilindro(0.010, 0.10, INOX, 6)
        o.pon("maq_manometro", -0.045, sy * 0.33, 0.86, rz=0, s=0.72)
    o.tubo([(-0.62, -0.38, 0.34), (-0.62, 0.38, 0.34)], 0.057, "satinado", 12, GRIS); o.tubo([(-0.85, 0, 0.34), (-0.62, 0, 0.34)], 0.055, "satinado", 12, GRIS)
    o.tubo([(-0.12, -0.38, 0.92), (-0.12, 0.38, 0.92)], 0.057, "satinado", 12, GRIS); o.tubo([(-0.12, 0, 0.92), (0.85, 0, 0.92)], 0.055, "satinado", 12, GRIS)
    L(o, 0.60, 0.64, -0.03, 0.03, 0.20, 0.87, "satinado", GRAFITO)
    L(o, -0.12, 0.12, -0.66, -0.56, 0.20, 0.60, "satinado", BLANCO, r=0.008)          # variador
    with o.en(0, -0.66, 0, rz=180): L(o, -0.06, 0.06, 0, 0.004, 0.47, 0.54, "luz_pantalla", "#2f7f8d"); rot(o, "placa_bomba", 0.17, 0.085, 0, 0.004, 0.34)
    bocas(o, "bomba_par", suc=0.11, des=0.11, fuerza=(0.045,))


@objeto("maq_bomba_alberca", "Bomba de alberca con trampa de pelo", "alberca", medidas=(0.69, 0.227, 0.36), donde="cuarto de bombas de alberca", max_tris=900)
def maq_bomba_alberca(o):
    L(o, -0.33, 0.33, -0.10, 0.10, 0, 0.04, "mate", NEGRO)
    with o.en(-0.24, 0, 0.04):                                                       # canasta con tapa transparente
        o.cilindro(0.085, 0.24, "satinado", 16, NEGRO)
        with o.en(0, 0, 0.24): o.cilindro(0.080, 0.035, "vidrio_color", 16, "#b9d6dc", bisel=0.012)
        o.tubo([(0.098 * math.cos(i * math.pi / 8), 0.098 * math.sin(i * math.pi / 8), 0.245) for i in range(16)], 0.010, "satinado", 5, GRAFITO, cerrado=True)
    with acostado(o, -0.16, 0, 0.17, "+x"): o.cilindro(0.115, 0.11, "satinado", 18, NEGRO, bisel=0.02)
    with acostado(o, -0.05, 0, 0.17, "+x"): motor(o, 0.082, 0.38, BLANCO)
    L(o, 0.0, 0.18, -0.06, 0.06, 0.04, 0.11, "satinado", GRAFITO); L(o, 0.17, 0.30, -0.05, 0.05, 0.24, 0.27, "satinado", GRAFITO)
    with o.en(-0.10, 0, 0.24): o.cilindro(0.036, 0.12, "satinado", 10, NEGRO, tapa=False)
    bocas(o, "bomba_alberca", suc=0.063, des=0.063, fuerza=(0.03,))


@objeto("maq_hidroneumatico", "Equipo hidroneumático", "agua", medidas=(0.86, 0.488, 1.2), donde="patio de cada villa", max_tris=1300)
def maq_hidroneumatico(o):
    L(o, -0.40, 0.40, -0.24, 0.24, 0, 0.05, "satinado", GRAFITO)
    with o.en(0.12, -0.05, 0.05):                                                    # tanque de membrana
        for a in (30, 150, 270):
            with o.en(math.cos(math.radians(a)) * 0.15, math.sin(math.radians(a)) * 0.15): o.caja(0.05, 0.03, 0.16, "satinado", AZUL)
        o.revolucion([(0, 0.10), (0.12, 0.12), (0.195, 0.20), (0.20, 0.30), (0.20, 0.96), (0.19, 1.04), (0.11, 1.12), (0.03, 1.14), (0, 1.15)], "satinado", 22, AZUL, suave=40)
        rot(o, "placa_hidro", 0.20, 0.10, 0, 0.202, 0.62)
    with o.en(-0.08, 0.08, 0.20): _bomba_acostada(o, GRAFITO, 0.075, 0.30, 0.10)
    o.tubo([(-0.43, 0.08, 0.20), (-0.36, 0.08, 0.20)], 0.022, INOX, 8); o.tubo([(0.20, 0.08, 0.20), (0.43, 0.08, 0.20)], 0.022, INOX, 8)
    o.pon("maq_manometro", 0.34, 0.08, 0.215, s=0.7)
    bocas(o, "hidroneumatico", ent=0.05, sal=0.05, fuerza=(0.03,))


@objeto("maq_tanque_caliente", "Termotanque de agua caliente", "agua", medidas=(0.68, 0.68, 1.74), donde="patio de cada villa", max_tris=1300)
def maq_tanque_caliente(o):
    for a in (45, 135, 225, 315):
        with o.en(math.cos(math.radians(a)) * 0.22, math.sin(math.radians(a)) * 0.22): o.cilindro(0.03, 0.06, "mate", 8, NEGRO)
    o.revolucion([(0, 0.05), (0.27, 0.05), (0.31, 0.08), (0.31, 1.54), (0.27, 1.62), (0.10, 1.655), (0, 1.66)], INOX, 26, suave=32)
    for z in (0.40, 1.00, 1.46):
        with o.en(0, 0, z): o.revolucion([(0.311, 0), (0.316, 0.004), (0.316, 0.02), (0.311, 0.024)], "satinado", 26, GRIS)
    o.tubo([(0, 0, 1.62), (0, 0, 1.72)], 0.024, COBRE, 8)
    rot(o, "placa_tanque", 0.26, 0.13, 0, 0.318, 1.12)
    with acostado(o, 0, 0.308, 0.78, "+y"): o.cilindro(0.045, 0.02, "satinado", 14, NEGRO)
    with o.en(0, 0.329, 0.735): rot(o, "termometro", 0.082, 0.082, 0, 0, 0.004)
    o.tubo(curva([(0.16, 0.10, 1.63), (0.16, 0.10, 1.70), (0.22, 0.14, 1.70), (0.24, 0.155, 1.60)], 2), 0.010, COBRE, 6)       # válvula de alivio
    bocas(o, "tanque_caliente", fria=0.05, sal=0.06, ida=0.05, ret=0.05)


@objeto("maq_tanque_inercia", "Tanque de inercia de agua helada", "clima", medidas=(1.26, 1.24, 2.32), donde="patio de servicio", max_tris=2190)
def maq_tanque_inercia(o):
    for a in (45, 135, 225, 315):
        with o.en(math.cos(math.radians(a)) * 0.42, math.sin(math.radians(a)) * 0.42): o.cilindro(0.05, 0.22, "satinado", 10, GRAFITO)
    o.revolucion([(0, 0.18), (0.40, 0.20), (0.57, 0.32), (0.59, 0.42), (0.59, 1.92), (0.57, 2.02), (0.40, 2.16), (0.12, 2.21), (0, 2.22)], INOX, 24, suave=36)
    for z in (0.62, 1.16, 1.70):
        with o.en(0, 0, z): o.revolucion([(0.591, 0), (0.597, 0.005), (0.597, 0.035), (0.591, 0.04)], "satinado", 24, AZUL if z == 1.16 else GRIS)
    with o.en(0, 0, 2.21): o.cilindro(0.03, 0.09, "satinado", 8, ORO, bisel=0.01)
    o.pon("maq_termometro", 0, 0.60, 1.35)
    bocas(o, "tanque_inercia", ent=0.11, sal=0.11, ent2=0.11, sal2=0.11)


@objeto("maq_cisterna", "Tanque de agua potable", "agua", medidas=(2.52, 2.54, 2.92), donde="patio de servicio", max_tris=2190)
def maq_cisterna(o):
    p = [(1.22, 0.0)]
    for i in range(6): p += [(1.25, 0.10 + i * 0.38), (1.25, 0.36 + i * 0.38), (1.21, 0.40 + i * 0.38), (1.21, 0.44 + i * 0.38)]
    p += [(1.24, 2.42), (1.18, 2.52), (0.62, 2.74), (0.36, 2.78), (0.36, 2.84), (0.30, 2.87), (0, 2.88)]
    o.revolucion(p, "satinado", 24, "#c9b99b", suave=30)
    with o.en(0.0, 0, 2.86): o.cilindro(0.05, 0.05, "satinado", 8, GRAFITO, bisel=0.01)
    o.tubo([(0.45, 1.262, 0.20), (0.45, 1.262, 2.30)], 0.012, "vidrio_color", 6, "#bfe0ea")                 # nivel
    for z in (0.20, 2.30): L(o, 0.42, 0.48, 1.20, 1.28, z - 0.02, z + 0.02, "satinado", ORO)
    rot(o, "tubo_fria", 0.90, 0.117, -0.02, 1.258, 1.40)
    bocas(o, "cisterna", ent=0.08, sal=0.11)


@objeto("maq_colector_solar", "Colector solar de agua caliente", "agua", medidas=(2.1, 1.084, 0.417), donde="azoteas de villas y hotel", max_tris=700)
def maq_colector_solar(o):
    for x in (-0.80, 0.80):
        L(o, x - 0.02, x + 0.02, -0.54, 0.54, 0, 0.03, "satinado", GRAFITO)
        L(o, x - 0.02, x + 0.02, -0.52, -0.48, 0.03, 0.34, "satinado", GRAFITO); L(o, x - 0.02, x + 0.02, 0.48, 0.52, 0.03, 0.09, "satinado", GRAFITO)
    with o.en(0, 0.0, 0.20, rx=-14.5):
        L(o, -1.0, 1.0, -0.54, 0.54, 0, 0.085, "satinado", GRAFITO)
        L(o, -0.975, 0.975, -0.515, 0.515, 0.085, 0.089, "brillo", "#0f1c2e")
        for i in range(9): L(o, -0.9 + i * 0.225 - 0.005, -0.9 + i * 0.225 + 0.005, -0.50, 0.50, 0.089, 0.0905, "satinado", "#8a5a3e")
        for y in (-0.46, 0.46): L(o, -0.97, 0.97, y - 0.012, y + 0.012, 0.089, 0.0915, "satinado", "#8a5a3e")
    o.tubo([(-1.05, 0.50, 0.12), (-0.97, 0.50, 0.12)], 0.016, COBRE, 8); o.tubo([(0.97, -0.50, 0.36), (1.05, -0.50, 0.36)], 0.016, COBRE, 8)
    bocas(o, "colector_solar", fria=0.044, caliente=0.044)


@objeto("maq_filtro_arena", "Filtro de arena de alberca", "alberca", medidas=(0.7, 0.685, 0.947), donde="cuarto de bombas de alberca", max_tris=1500)
def maq_filtro_arena(o):
    o.cilindro(0.24, 0.12, "mate", 20, NEGRO, r2=0.20)
    o.revolucion([(0.14, 0.08), (0.26, 0.14), (0.32, 0.26), (0.33, 0.40), (0.33, 0.52), (0.31, 0.64), (0.22, 0.74), (0.10, 0.78), (0, 0.785)], "satinado", 26, "#d9d3c1", suave=60)
    o.revolucion([(0.332, 0.44), (0.345, 0.45), (0.345, 0.47), (0.332, 0.48)], "satinado", 26, GRAFITO)
    with o.en(0, 0.0, 0.76):                                                                      # válvula de seis vías con su palanca
        o.cilindro(0.105, 0.13, "satinado", 16, NEGRO, bisel=0.015)
        with o.en(0, 0, 0.13): o.cilindro(0.085, 0.03, "satinado", 16, GRAFITO, bisel=0.006); rotdisco(o, "seis_vias", 0.075, 0.0305)
        with o.en(0, 0, 0.165, rz=28): L(o, -0.012, 0.012, -0.03, 0.19, 0, 0.022, "satinado", ROJO, r=0.006)
    for sx in (-1, 1): o.tubo([(sx * 0.09, 0.10 * 0.4, 0.80), (sx * 0.16, 0.10, 0.80), (sx * 0.35, 0.10, 0.80)], 0.032, "satinado", 10, BLANCO)
    o.pon("maq_manometro", 0.0, 0.112, 0.84, s=0.62)
    bocas(o, "filtro_arena", ent=0.063, sal=0.063)


ATLAS.celda("seis_vias", 128, 128, lambda d, w, h: (d.rectangle([0, 0, w, h], fill="#f0ede4"), [
    d.text((w / 2 + math.cos(math.radians(a)) * 38 - d.textlength(t, font=fuente("sans_b", 9)) / 2, h / 2 + math.sin(math.radians(a)) * 44 - 5), t, font=fuente("sans_b", 9), fill="#1b1d1f")
    for a, t in ((-90, "FILTRA"), (-30, "LAVA"), (30, "ENJUAGA"), (90, "DESAGUA"), (150, "RECIRCULA"), (210, "CIERRA"))], d.ellipse([w / 2 - 14, h / 2 - 14, w / 2 + 14, h / 2 + 14], fill="#3b4043")))


def rotdisco(o, celda, r, z, seg=16):
    """Impreso redondo acostado (carátulas de válvula, tapas de registro)."""
    u0, v0, u1, v1 = ATLAS.uv(celda)
    P = [(0, 0, z)] + [(r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z) for i in range(seg)]
    UV = [((u0 + u1) / 2 + x / r * (u1 - u0) / 2, (v0 + v1) / 2 - y / r * (v1 - v0) / 2) for x, y, _ in P]
    o.malla(P, [(0, i + 1, (i + 1) % seg + 1) for i in range(seg)], IMP, None, 180, UV)


@objeto("maq_clorador", "Clorador de sal", "alberca", medidas=(0.34, 0.174, 0.375), donde="cuarto de bombas de alberca", max_tris=500)
def maq_clorador(o):
    L(o, -0.13, 0.13, -0.08, -0.02, 0.18, 0.44, "satinado", BLANCO, r=0.012)
    L(o, -0.08, 0.08, -0.02, -0.017, 0.33, 0.40, "luz_pantalla", "#2f7f8d")
    for i, c in enumerate(("#4bbf73", "#4bbf73", "#e2b322")): L(o, -0.06 + i * 0.05, -0.045 + i * 0.05, -0.02, -0.016, 0.28, 0.295, "luz_pantalla", c)
    with acostado(o, -0.17, 0.04, 0.12, "+x"): o.cilindro(0.032, 0.34, "satinado", 12, BLANCO, tapa=False)
    with acostado(o, -0.10, 0.04, 0.12, "+x"): o.cilindro(0.055, 0.20, "vidrio_color", 14, "#cfe3e6", fondo=True, bisel=0.01)
    o.tubo(curva([(0, 0.04, 0.17), (0, 0.0, 0.20), (0, -0.05, 0.19)], 3), 0.006, "mate", 5, NEGRO)
    bocas(o, "clorador", ent=0.063, sal=0.063)


@objeto("maq_dosificador", "Dosificador de alberca con sus garrafas", "alberca", medidas=(0.74, 0.42, 0.93), donde="cuarto de bombas de alberca", max_tris=1200)
def maq_dosificador(o):
    L(o, -0.36, 0.36, -0.20, 0.20, 0, 0.09, "satinado", AMAR)                             # charola antiderrame
    L(o, -0.33, 0.33, -0.17, 0.17, 0.085, 0.092, "mate", GRAFITO)
    for sx, c, t in ((-1, "#5b86b5", "acido"), (1, "#e3e2da", "cloro")):
        with o.en(sx * 0.17, 0, 0.092):
            L(o, -0.13, 0.13, -0.12, 0.12, 0, 0.32, "satinado", c, r=0.03)
            with o.en(0, 0.0, 0.32): o.cilindro(0.035, 0.03, "satinado", 12, NEGRO)
            rot(o, "garrafa_" + t, 0.17, 0.12, 0, 0.1205, 0.09)
        o.tubo(curva([(sx * 0.17, 0, 0.44), (sx * 0.16, 0, 0.55), (sx * 0.10, 0.0, 0.62), (sx * 0.08, 0.02, 0.66)], 3), 0.005, "satinado", 5, BLANCO)
    L(o, -0.17, 0.17, -0.10, 0.06, 0.64, 0.84, "satinado", GRAFITO, r=0.012)
    for sx in (-1, 1):
        with acostado(o, sx * 0.085, 0.06, 0.70, "+y"): o.cilindro(0.032, 0.025, "satinado", 14, BLANCO, bisel=0.005)
    L(o, -0.06, 0.06, 0.06, 0.063, 0.76, 0.82, "luz_pantalla", "#2f7f8d"); L(o, -0.16, 0.16, -0.17, -0.14, 0.09, 0.80, "satinado", GRIS)
    o.tubo([(0, 0.02, 0.84), (0, 0.02, 0.92)], 0.006, "satinado", 5, BLANCO)
    bocas(o, "dosificador", sal=0.014)


def _garrafa(t1, t2, c):
    return lambda d, w, h: (d.rectangle([0, 0, w, h], fill="#f4f2ec"), d.rectangle([0, 0, w, 20], fill=c), texto_centrado(d, w / 2, 3, t1, fuente("sans_b", 11), "#ffffff"),
                            texto_centrado(d, w / 2, 28, t2, fuente("sans", 9), "#23282a"), d.polygon([(w / 2, 44), (w / 2 + 17, 72), (w / 2 - 17, 72)], outline="#b3271e", fill="#ffffff"), texto_centrado(d, w / 2, 52, "!", fuente("sans_b", 15), "#1b1d1f"))


ATLAS.celda("garrafa_acido", 110, 78, _garrafa("REGULA pH", "guantes y lentes", "#2a5a8a"))
ATLAS.celda("garrafa_cloro", 110, 78, _garrafa("RESERVA CLORO", "no mezclar", "#3e7d52"))


@objeto("maq_intercambiador", "Intercambiador de placas", "agua", medidas=(0.54, 0.90, 1.16), donde="cuarto de máquinas", max_tris=1460)
def maq_intercambiador(o):
    for y0, y1 in ((-0.42, -0.38), (0.38, 0.42)): L(o, -0.25, 0.25, y0, y1, 0.06, 1.14, "satinado", AZUL, r=0.006)
    for i in range(15): L(o, -0.215, 0.215, -0.32 + i * 0.030, -0.308 + i * 0.030, 0.10, 1.10, INOX)
    L(o, -0.21, 0.21, -0.33, 0.12, 0.11, 1.09, "satinado", GRAFITO)
    for z in (0.10, 1.10): o.tubo([(0, -0.42, z), (0, 0.40, z)], 0.018, "satinado", 6, GRAFITO)
    for sx in (-1, 1):
        for z in (0.30, 0.60, 0.90): o.tubo([(sx * 0.235, -0.44, z), (sx * 0.235, 0.44, z)], 0.010, INOX, 5)
        for y in (-0.40, 0.40): L(o, sx * 0.20 - 0.04, sx * 0.20 + 0.04, y - 0.03, y + 0.03, 0, 0.07, "satinado", GRAFITO)
    bocas(o, "intercambiador", a_ent=0.075, a_sal=0.075, b_ent=0.075, b_sal=0.075)


@objeto("maq_osmosis", "Desalinizadora por ósmosis inversa", "agua", medidas=(4.24, 1.02, 2.06), donde="casa de agua del patio de servicio", max_tris=5200)
def maq_osmosis(o):
    for x in (-1.9, -0.3, 1.3, 1.95):
        for y in (-0.42, 0.42): L(o, x - 0.035, x + 0.035, y - 0.035, y + 0.035, 0, 2.0, "satinado", AZUL)
    for y in (-0.42, 0.42):
        for z in (0.10, 1.96): L(o, -1.93, 1.98, y - 0.03, y + 0.03, z, z + 0.05, "satinado", AZUL)
    for k, (y, z) in enumerate([(y, z) for z in (0.98, 1.36, 1.74) for y in (-0.20, 0.20)]):               # seis tubos de presión
        with acostado(o, -0.62, y, z, "+x"):
            o.cilindro(0.105, 2.50, "satinado", 18, BLANCO, fondo=True, bisel=0.02)
            for t in (0.10, 2.32): 
                with o.en(0, 0, t): o.cilindro(0.118, 0.06, "satinado", 18, GRAFITO, fondo=True)
            with o.en(0, 0, 1.2): o.revolucion([(0.106, 0), (0.106, 0.10)], "satinado", 18, TURQ)
        for x in (-0.3, 1.3): L(o, x - 0.03, x + 0.03, -0.42, 0.42, z - 0.145, z - 0.115, "satinado", AZUL)
        o.tubo([(1.90, y, z), (2.02, y, z)], 0.018, INOX, 7)
    o.tubo([(2.02, 0.25, 0.92), (2.02, 0.25, 1.80)], 0.026, INOX, 9); o.tubo([(2.02, 0.25, 1.35), (2.10, 0.25, 1.35)], 0.03, INOX, 9)
    o.tubo([(1.98, -0.25, 0.60), (1.98, -0.25, 1.80)], 0.035, INOX, 9); o.tubo([(1.98, -0.25, 0.60), (2.10, -0.25, 0.60)], 0.04, INOX, 9)
    # bomba de alta, recuperador de energía y cartuchos previos
    with o.en(0.15, 0, 0.42): _bomba_acostada(o, TURQ, 0.15, 0.80, 0.17)
    L(o, 0.05, 0.60, -0.14, 0.14, 0.15, 0.28, "satinado", GRAFITO)
    with acostado(o, 1.05, 0.12, 0.42, "+x"): o.cilindro(0.11, 0.55, INOX, 16, fondo=True, bisel=0.03)
    for i in range(3):
        with o.en(-1.62 + i * 0.36, 0, 0.45):
            o.cilindro(0.13, 0.95, "satinado", 16, AZUL, fondo=True, bisel=0.03)
            with o.en(0, 0, 0.95): o.cilindro(0.14, 0.05, "satinado", 16, NEGRO, bisel=0.01)
        with o.en(-1.62 + i * 0.36, 0, 0.15): o.cilindro(0.05, 0.31, "satinado", 8, GRAFITO)
        o.pon("maq_manometro", -1.62 + i * 0.36, 0.0, 1.45, s=0.75)
    o.tubo([(-2.10, 0, 0.45), (-1.92, 0, 0.45), (-1.92, 0, 0.62), (-1.70, 0, 0.62)], 0.05, "satinado", 10, "#3d8f8a")
    o.tubo([(-0.78, 0, 0.62), (-0.42, 0, 0.62), (-0.42, 0, 0.42), (-0.12, 0, 0.42)], 0.045, "satinado", 10, "#3d8f8a")
    o.tubo([(-0.05, 0.13, 0.52), (-0.05, 0.30, 0.52), (-0.66, 0.30, 0.52), (-0.66, 0.30, 1.74), (-0.66, 0.20, 1.74)], 0.026, INOX, 9)
    # tablero con pantalla
    L(o, -1.62, -0.78, -0.50, -0.34, 1.30, 1.95, "satinado", BLANCO, r=0.01)
    with o.en(-1.2, -0.50, 0, rz=180):
        rot(o, "pantalla_agua", 0.36, 0.24, 0.12, 0.004, 1.60); rot(o, "placa_osmosis", 0.24, 0.12, -0.24, 0.004, 1.66)
        for i, c in enumerate(("#4bbf73", "#e2b322", "#b3271e")):
            with acostado(o, -0.02 + i * 0.08, 0.0, 1.46, "+y"): o.cilindro(0.016, 0.014, "luz_pantalla" if i == 0 else "satinado", 10, c)
    bocas(o, "osmosis", mar=0.16, sal=0.075, rechazo=0.11, fuerza=(0.05,))


def _pantalla(titulo, filas, barra=None):
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill="#0e2229")
        d.rectangle([0, 0, w, 17], fill="#17414c")
        d.text((7, 3), titulo, font=fuente("sans_b", 10), fill="#e3c98f")
        for i, (a, b) in enumerate(filas):
            y = 23 + i * 15
            d.text((7, y), a, font=fuente("sans", 9), fill="#8fc3c4")
            d.text((w - 7 - d.textlength(b, font=fuente("sans_b", 10)), y), b, font=fuente("sans_b", 10), fill="#f4f2ec")
        if barra:
            y0 = h - 24
            for i, v in enumerate(barra):
                x = 8 + i * (w - 16) / len(barra)
                d.rectangle([x, y0 + 18 - 18 * v, x + (w - 16) / len(barra) - 3, y0 + 18], fill="#d9b77a")
    return pinta


ATLAS.celda("pantalla_agua", 180, 120, _pantalla("AGUA DULCE", [("Produciendo", "12.4 m³/h"), ("Presión", "58 kg/cm²"), ("Sal a la salida", "0.28 g/L"), ("Cisternas", "91 %")], (0.6, 0.8, 0.9, 0.7, 0.85, 0.95, 0.9, 0.75)))
ATLAS.celda("pantalla_sol", 180, 120, _pantalla("SOL DE HOY", [("Generando", "7.9 kW"), ("Hoy", "46 kWh"), ("Batería", "88 %")], (0.05, 0.2, 0.5, 0.8, 1.0, 0.95, 0.7, 0.35, 0.1)))


@objeto("maq_tanque_medios", "Filtro de medios de fibra", "agua", medidas=(1.08, 1.06, 2.30), donde="casa de agua del patio de servicio", max_tris=1370)
def maq_tanque_medios(o):
    o.cilindro(0.36, 0.20, "mate", 22, NEGRO)
    o.revolucion([(0.28, 0.12), (0.44, 0.22), (0.50, 0.40), (0.50, 1.80), (0.46, 1.96), (0.30, 2.08), (0.12, 2.12), (0, 2.12)], "satinado", 28, "#5a8fb0", suave=50)
    with o.en(0, 0, 2.10): o.cilindro(0.10, 0.17, "satinado", 14, NEGRO, bisel=0.02)
    for z in (0.32, 1.85): 
        s = 1 if z < 1 else -1
        o.tubo([(s * 0.40, 0, z), (s * 0.53, 0, z)], 0.045, "satinado", 10, GRIS)
    o.pon("maq_manometro", 0, 0.42, 1.98, s=0.8)
    bocas(o, "tanque_medios", ent=0.11, sal=0.11)


@objeto("maq_reactor", "Planta compacta de aguas tratadas", "agua", medidas=(3.42, 1.94, 2.42), donde="patio de servicio", max_tris=1700)
def maq_reactor(o):
    L(o, -1.68, 1.68, -0.90, 0.90, 0.10, 2.20, "satinado", VERDE, r=0.03)
    for x in (-1.2, 0, 1.2): L(o, x - 0.10, x + 0.10, -0.93, 0.93, 0, 0.12, "satinado", GRAFITO)
    for x in (-1.66, -0.56, 0.56, 1.66):
        for sy in (-1, 1): L(o, x - 0.03, x + 0.03, sy * 0.92 - 0.02, sy * 0.92 + 0.02, 0.10, 2.20, "satinado", "#34503f")
    for x in (-1.1, 0.0, 1.1):                                                        # tapas de registro con manija
        L(o, x - 0.42, x + 0.42, -0.62, 0.62, 2.20, 2.235, "satinado", GRIS); o.tubo([(x - 0.08, 0.45, 2.235), (x - 0.08, 0.45, 2.28), (x + 0.08, 0.45, 2.28), (x + 0.08, 0.45, 2.235)], 0.007, INOX, 5)
    for x, y in ((-1.62, 0.86), (1.62, 0.86), (-1.62, -0.86), (1.62, -0.86)): L(o, x - 0.015, x + 0.015, y - 0.015, y + 0.015, 2.20, 2.40, "satinado", AMAR)
    for y in (-0.86, 0.86): L(o, -1.62, 1.62, y - 0.012, y + 0.012, 2.38, 2.40, "satinado", AMAR)
    rot(o, "tubo_tratada", 1.2, 0.156, 0, 0.905, 1.30); rot(o, "pantalla_agua", 0.30, 0.20, -1.1, 0.906, 1.25)
    o.tubo([(-0.95, -0.95, 2.10), (0.95, -0.95, 2.10)], 0.03, INOX, 8)
    bocas(o, "reactor", ent=0.11, sal=0.075, aire=0.06)


@objeto("maq_soplador", "Soplador de aire", "agua", medidas=(0.9, 0.64, 0.855), donde="patio de servicio", max_tris=900)
def maq_soplador(o):
    L(o, -0.45, 0.45, -0.32, 0.32, 0.06, 0.14, "satinado", GRAFITO); patas(o, 0.36, 0.26, 0.06)
    with acostado(o, -0.36, 0.0, 0.36, "+x"): motor(o, 0.13, 0.44, AZUL)
    with acostado(o, 0.08, 0, 0.40, "+x"): o.cilindro(0.22, 0.20, "satinado", 22, AZUL, fondo=True, bisel=0.03)
    o.tubo(curva([(0.18, 0.0, 0.60), (0.16, 0, 0.72), (0.05, 0, 0.76), (0, 0, 0.80), (0, 0, 0.85)], 2), 0.045, "satinado", 10, AZUL)
    with o.en(0.34, -0.12, 0.40): o.cilindro(0.10, 0.26, "satinado", 14, NEGRO, bisel=0.03)
    L(o, 0.30, 0.42, 0.14, 0.28, 0.14, 0.40, "satinado", BLANCO)
    bocas(o, "soplador", sal=0.06, fuerza=(0.03,))


@objeto("maq_trampa_grasa", "Trampa de grasa", "agua", medidas=(1.32, 0.82, 0.57), donde="patio de cocina del restaurante", max_tris=750)
def maq_trampa_grasa(o):
    L(o, -0.62, 0.62, -0.38, 0.38, 0.05, 0.50, INOX, r=0.015)
    for x in (-0.5, 0.5): L(o, x - 0.04, x + 0.04, -0.36, 0.36, 0, 0.05, "mate", NEGRO)
    L(o, -0.64, 0.64, -0.40, 0.40, 0.50, 0.525, INOX, r=0.006)
    for x in (-0.55, 0.0, 0.55):
        for sy in (-1, 1): L(o, x - 0.02, x + 0.02, sy * 0.39 - 0.02, sy * 0.39 + 0.02, 0.45, 0.545, "satinado", GRAFITO)
    for x in (-0.3, 0.3): o.tubo([(x - 0.07, 0, 0.525), (x - 0.07, 0, 0.56), (x + 0.07, 0, 0.56), (x + 0.07, 0, 0.525)], 0.007, "satinado", 5, NEGRO)
    bocas(o, "trampa_grasa", ent=0.10, sal=0.10)


# ── Válvulas, instrumentos y herrajes de tubería (centro del tubo en el origen, tubo a lo largo de X) ───────────────────────
@objeto("maq_manometro", "Manómetro", "instrumentos", medidas=(0.106, 0.04, 0.165), donde="sobre bombas, filtros y cabezales", max_tris=270)
def maq_manometro(o):
    o.cilindro(0.008, 0.06, "laton", 7)
    with o.en(0, 0, 0.026): o.cilindro(0.013, 0.014, "laton", 6)
    with acostado(o, 0, -0.018, 0.112, "+y"):
        o.revolucion([(0, 0), (0.048, 0), (0.053, 0.006), (0.053, 0.036), (0.047, 0.040), (0.047, 0.034)], INOX, 20, suave=40)
    rot(o, "manometro", 0.068, 0.068, 0, 0.0165, 0.078); disco_frente(o, "manometro", 0.047, 0, 0.0162, 0.112)


def disco_frente(o, celda, r, x, y, z, seg=18):
    """Carátula redonda de pie, viendo a +Y."""
    u0, v0, u1, v1 = ATLAS.uv(celda)
    P = [(x, y, z)] + [(x - r * math.cos(2 * math.pi * i / seg), y, z + r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
    UV = [((u0 + u1) / 2, (v0 + v1) / 2)] + [((u0 + u1) / 2 + math.cos(2 * math.pi * i / seg) * (u1 - u0) / 2, (v0 + v1) / 2 - math.sin(2 * math.pi * i / seg) * (v1 - v0) / 2) for i in range(seg)]
    o.malla(P, [(0, i + 1, (i + 1) % seg + 1) for i in range(seg)], IMP, None, 180, UV)


@objeto("maq_termometro", "Termómetro de carátula", "instrumentos", medidas=(0.106, 0.059, 0.106), donde="tanques y cabezales", max_tris=250)
def maq_termometro(o):
    with o.en(0, 0, 0.053):
        with acostado(o, 0, -0.02, 0, "+y"): o.cilindro(0.010, 0.03, "laton", 7)
        with acostado(o, 0, 0.005, 0, "+y"): o.revolucion([(0, 0), (0.048, 0), (0.053, 0.006), (0.053, 0.030), (0.047, 0.034), (0.047, 0.028)], INOX, 20, suave=40)
        disco_frente(o, "termometro", 0.047, 0, 0.0335, 0)


@objeto("maq_valvula_bola", "Válvula de esfera con palanca", "instrumentos", medidas=(0.13, 0.19, 0.12), donde="ramales de agua", max_tris=220)
def maq_valvula_bola(o):
    with o.en(0, 0, 0.035):
        with acostado(o, -0.045, 0, 0, "+x"): o.cilindro(0.030, 0.09, "laton", 8, fondo=True)
        for x in (-0.062, 0.042):
            with acostado(o, x, 0, 0, "+x"): o.cilindro(0.035, 0.022, "laton", 6, fondo=True)
        o.tubo([(0, 0, 0.02), (0, 0, 0.055)], 0.009, "laton", 6)
        o.tubo([(0, 0, 0.052), (0, 0.02, 0.06), (0, 0.09, 0.075), (0, 0.17, 0.078)], 0.011, "satinado", 5, ROJO, aplasta=0.45)


@objeto("maq_valvula_compuerta", "Válvula de compuerta con volante", "instrumentos", medidas=(0.246, 0.246, 0.4), donde="cabezales y red contra incendio", max_tris=740)
def maq_valvula_compuerta(o):
    with o.en(0, 0, 0.10):
        for x in (-0.10, 0.08):
            with acostado(o, x, 0, 0, "+x"): brida(o, 0.10, c=GRIS, g=0.018)
        with acostado(o, -0.09, 0, 0, "+x"): o.cilindro(0.065, 0.18, "satinado", 14, AZUL, tapa=False)
        o.cilindro(0.055, 0.15, "satinado", 12, AZUL, bisel=0.012)
        with o.en(0, 0, 0.13): o.cilindro(0.012, 0.17, INOX, 7)
        with o.en(0, 0, 0.24):
            o.tubo([(0.115 * math.cos(i * math.pi / 8), 0.115 * math.sin(i * math.pi / 8), 0.02) for i in range(16)], 0.010, "satinado", 5, ROJO, cerrado=True)
            for a in range(4): o.tubo([(0, 0, 0.02), (0.115 * math.cos(a * math.pi / 2), 0.115 * math.sin(a * math.pi / 2), 0.02)], 0.007, "satinado", 4, ROJO, tapas=False)


@objeto("maq_valvula_mariposa", "Válvula de mariposa", "instrumentos", medidas=(0.09, 0.307, 0.281), donde="agua helada y agua de mar", max_tris=420)
def maq_valvula_mariposa(o):
    with o.en(0, 0, 0.105):
        with acostado(o, -0.030, 0, 0, "+x"): brida(o, 0.105, c=GRAFITO, g=0.06, tornillos=6)
        with o.en(0, 0, 0.09): o.cilindro(0.022, 0.07, "satinado", 9, GRAFITO)
        L(o, -0.018, 0.018, -0.03, 0.205, 0.162, 0.176, "satinado", AMAR, r=0.004)
        with o.en(0, 0, 0.155): o.cilindro(0.045, 0.008, "satinado", 12, GRIS)


@objeto("maq_valvula_check", "Válvula de retención", "instrumentos", medidas=(0.20, 0.16, 0.17), donde="descarga de bombas", max_tris=260)
def maq_valvula_check(o):
    with o.en(0, 0, 0.08):
        for x in (-0.10, 0.084):
            with acostado(o, x, 0, 0, "+x"): o.cilindro(0.08, 0.016, "satinado", 14, GRIS, fondo=True)
        with acostado(o, -0.09, 0, 0, "+x"): o.cilindro(0.056, 0.18, "satinado", 14, AZUL, tapa=False)
        o.cilindro(0.045, 0.075, "satinado", 12, AZUL); 
        with o.en(0, 0, 0.075): o.cilindro(0.055, 0.014, "satinado", 8, GRAFITO)


@objeto("maq_filtro_y", "Filtro en Y", "instrumentos", medidas=(0.20, 0.12, 0.19), donde="succión de bombas", max_tris=240)
def maq_filtro_y(o):
    with o.en(0, 0, 0.13):
        for x in (-0.10, 0.084):
            with acostado(o, x, 0, 0, "+x"): o.cilindro(0.06, 0.016, "satinado", 14, GRIS, fondo=True)
        with acostado(o, -0.09, 0, 0, "+x"): o.cilindro(0.045, 0.18, "satinado", 12, GRAFITO, tapa=False)
        o.tubo([(-0.02, 0, -0.01), (0.075, 0, -0.105)], 0.036, "satinado", 10, GRAFITO); o.tubo([(0.068, 0, -0.098), (0.083, 0, -0.113)], 0.044, "satinado", 6, ORO)


@objeto("maq_junta_flexible", "Junta flexible antivibratoria", "instrumentos", medidas=(0.20, 0.17, 0.17), donde="entre la bomba y su tubería", max_tris=300)
def maq_junta_flexible(o):
    with o.en(0, 0, 0.085):
        for x in (-0.10, 0.084):
            with acostado(o, x, 0, 0, "+x"): o.cilindro(0.085, 0.016, "satinado", 14, GRIS, fondo=True)
        with acostado(o, -0.084, 0, 0, "+x"): o.revolucion([(0.055, 0), (0.060, 0.03), (0.080, 0.055), (0.080, 0.112), (0.060, 0.138), (0.055, 0.168)], "mate", 14, NEGRO)


@objeto("maq_coladera", "Coladera de azotea", "herrajes", medidas=(0.30, 0.30, 0.13), donde="en el punto más bajo de cada azotea", max_tris=590)
def maq_coladera(o):
    o.revolucion([(0.15, 0), (0.15, 0.006), (0.10, 0.012), (0.10, 0.004), (0.0, 0.004)], INOX, 20)
    for i in range(8):
        a = math.pi * i / 4
        o.tubo([(math.cos(a) * t * 0.098, math.sin(a) * t * 0.098, z) for t, z in ((1, 0.008), (0.92, 0.07), (0.55, 0.115), (0, 0.128))], 0.006, "satinado", 4, NEGRO, tapas=False)
    for k, z in ((0.96, 0.045), (0.72, 0.098)):
        o.tubo([(math.cos(i * math.pi / 8) * 0.098 * k, math.sin(i * math.pi / 8) * 0.098 * k, z) for i in range(16)], 0.004, "satinado", 3, NEGRO, cerrado=True)


@objeto("maq_pase_losa", "Pase de losa sellado", "herrajes", medidas=(0.34, 0.34, 0.20), donde="donde un tubo cruza la azotea", max_tris=330)
def maq_pase_losa(o):
    o.revolucion([(0.17, 0), (0.165, 0.012), (0.115, 0.02), (0.095, 0.10), (0.085, 0.18), (0.055, 0.20)], "mate", 18, "#4a4d4e", suave=60)
    with o.en(0, 0, 0.16): o.revolucion([(0.087, 0), (0.092, 0.003), (0.092, 0.017), (0.085, 0.02)], INOX, 18)


@objeto("maq_pase_muro", "Pase de muro con chapetón", "herrajes", medidas=(0.20, 0.03, 0.20), donde="donde un tubo entra al muro", max_tris=90)
def maq_pase_muro(o):
    with acostado(o, 0, 0, 0.10, "+y"): o.revolucion([(0.10, 0), (0.095, 0.012), (0.06, 0.026), (0.0, 0.028)], INOX, 18, suave=60)


def _tapa(texto, sub, fondo="#4a4d4b"):
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill=fondo)
        for i in range(-h, w, 9): d.line([i, 0, i + h, h], fill="#555957", width=2)
        for i in range(0, w + h, 9): d.line([i, 0, i - h, h], fill="#434644", width=2)
        d.rectangle([10, h / 2 - 20, w - 11, h / 2 + 20], fill=fondo, outline="#6d716e")
        texto_centrado(d, w / 2, h / 2 - 17, texto, fuente("sans_b", 13), "#c9ccc6")
        texto_centrado(d, w / 2, h / 2 + 2, sub, fuente("serif", 9), "#b3a274")
    return pinta


REGISTROS = {"agua": ("AGUA", "Isla La Encantada"), "fuerza": ("ENERGÍA", "Isla La Encantada"), "datos": ("DATOS", "Isla La Encantada"), "drenaje": ("DRENAJE", "Isla La Encantada"), "pluvial": ("PLUVIAL", "Isla La Encantada"), "riego": ("RIEGO", "Isla La Encantada"), "helada": ("AGUA HELADA", "Isla La Encantada"), "incendio": ("INCENDIO", "Isla La Encantada")}
for _k, (_a, _b) in REGISTROS.items():
    ATLAS.celda("tapa_" + _k, 112, 112, _tapa(_a, _b))


def _registro(k):
    @objeto(f"maq_registro_{k}", f"Registro de {REGISTROS[k][0].lower()}", "herrajes", medidas=(0.70, 0.70, 0.03), donde="en el piso, sobre la red enterrada", max_tris=90)
    def f(o):
        for s in (-1, 1): L(o, -0.35, 0.35, s * 0.33 - 0.02, s * 0.33 + 0.02, 0, 0.024, "satinado", "#8a8d89"); L(o, s * 0.33 - 0.02, s * 0.33 + 0.02, -0.31, 0.31, 0, 0.024, "satinado", "#8a8d89")
        with o.en(0, 0, 0.021): o.lamina(0.62, 0.62, IMP, uv=ATLAS.uv("tapa_" + k))
        for s in (-1, 1): L(o, s * 0.22 - 0.03, s * 0.22 + 0.03, -0.012, 0.012, 0.021, 0.03, INOX)
    return f


for _k in REGISTROS:
    _registro(_k)


@objeto("maq_lavadora", "Lavadora industrial", "lavandería", medidas=(1.12, 1.20, 1.76), donde="lavandería del patio de servicio", max_tris=1200)
def maq_lavadora(o):
    L(o, -0.55, 0.55, -0.57, 0.54, 0.06, 1.75, INOX, r=0.015); L(o, -0.50, 0.50, -0.52, 0.50, 0, 0.06, "mate", NEGRO)
    with acostado(o, 0, 0.54, 0.80, "+y"):
        o.revolucion([(0.36, 0), (0.36, 0.03), (0.31, 0.055), (0.27, 0.045), (0.25, 0.0), (0.0, -0.0)], INOX, 28, suave=40)
        o.revolucion([(0.265, 0.040), (0.20, 0.068), (0.10, 0.080), (0, 0.082)], "vidrio_color", 24, "#5d7f8c", suave=180)
    o.tubo(curva([(0.33, 0.60, 0.70), (0.36, 0.64, 0.80), (0.33, 0.60, 0.90)], 3), 0.012, "satinado", 6, NEGRO)
    L(o, -0.50, 0.50, 0.54, 0.552, 1.42, 1.68, "satinado", GRAFITO); L(o, -0.12, 0.16, 0.552, 0.556, 1.48, 1.62, "luz_pantalla", "#2f7f8d")
    for x in (0.28, 0.38):
        with acostado(o, x, 0.552, 1.55, "+y"): o.cilindro(0.028, 0.02, "satinado", 12, ROJO if x > 0.3 else "#4bbf73")
    bocas(o, "lavadora", fria=0.04, caliente=0.04, drenaje=0.075)


@objeto("maq_secadora", "Secadora industrial", "lavandería", medidas=(1.07, 1.26, 1.96), donde="lavandería del patio de servicio", max_tris=1100)
def maq_secadora(o):
    L(o, -0.525, 0.525, -0.57, 0.56, 0.0, 1.95, "satinado", BLANCO, r=0.015)
    with acostado(o, 0, 0.56, 0.98, "+y"):
        o.revolucion([(0.40, 0), (0.40, 0.025), (0.35, 0.045), (0.31, 0.035), (0.30, 0.0), (0, 0.0)], INOX, 28, suave=40)
        o.cilindro(0.31, 0.034, "vidrio_color", 24, "#5d7f8c")
    manija(o, 0.37, 0.60, 0.90, 0.16)
    L(o, -0.45, 0.45, 0.56, 0.572, 1.60, 1.84, "satinado", GRAFITO); L(o, -0.10, 0.18, 0.572, 0.576, 1.65, 1.78, "luz_pantalla", "#2f7f8d")
    L(o, -0.45, 0.45, 0.56, 0.572, 0.10, 0.42, "satinado", HUESO); persiana(o, -0.40, 0.40, 0.15, 0.37, 0.585, 5, GRIS)
    with acostado(o, 0, -0.57, 1.60, "-y"): o.cilindro(0.16, 0.03, INOX, 18)
