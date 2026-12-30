# RLR · Isla La Encantada — Ricardo López Reyero
# Familia MÁQUINAS (2 de 2): electricidad, datos, seguridad y lo del equipo de mantenimiento (herramienta en su lugar, planos, bitácora).
# Las medidas y bocas salen de herramientas/estudio/servicios.py; los impresos van en el atlas de maquinas.py.
#   python3 herramientas/objetos/fabrica_objetos.py --familia maquinas
import math

from familias.maquinas import (AMAR, ATLAS, AZUL, BLANCO, COBRE, GRAFITO, GRIS, HUESO, IMP, INOX, L, NEGRO, ORO, ROJO, TURQ, VERDE, _pantalla,
                               acostado, bocas, disco_frente, manija, persiana, rejilla_aspas, rot, rotdisco)
from lib import curva, fuente, objeto, texto_centrado
from servicios import MAQ

_RLR = "Ricardo López Reyero"


# ── Impresos ───────────────────────────────────────────────────────────────────────────────────────────────────────────
def _riesgo(texto):
    return lambda d, w, h: (d.rectangle([0, 0, w, h], fill="#e2b322"), d.rectangle([3, 3, w - 4, h - 4], outline="#1b1d1f", width=2),
                            d.polygon([(w / 2, 9), (w / 2 + 25, 52), (w / 2 - 25, 52)], fill="#1b1d1f"), d.polygon([(w / 2 + 3, 19), (w / 2 - 9, 37), (w / 2 - 1, 37), (w / 2 - 4, 49), (w / 2 + 9, 31), (w / 2 + 1, 31)], fill="#e2b322"),
                            [texto_centrado(d, w / 2, 57 + i * 12, t, fuente("sans_b", 10), "#1b1d1f") for i, t in enumerate(texto)])


ATLAS.celda("riesgo", 100, 86, _riesgo(["RIESGO", "ELÉCTRICO"]))
ATLAS.celda("circuitos", 150, 110, lambda d, w, h: (d.rectangle([0, 0, w, h], fill="#f4f2ec"), d.rectangle([0, 0, w, 15], fill="#23343c"), d.text((6, 2), "CIRCUITOS", font=fuente("sans_b", 10), fill="#e3c98f"),
            [(d.text((6, 18 + i * 11), f"{i + 1}", font=fuente("sans_b", 8), fill="#b3271e"), d.text((18, 18 + i * 11), t, font=fuente("sans", 8), fill="#23282a"), d.line([4, 28 + i * 11, w - 4, 28 + i * 11], fill="#cfcabb"))
             for i, t in enumerate(["Clima", "Bomba de calor", "Bombas de alberca", "Hidroneumático", "Luces de interior", "Contactos", "Cocina de inducción", "Terraza y jardín"])]))
ATLAS.celda("numeros", 128, 14, lambda d, w, h: (d.rectangle([0, 0, w, h], fill="#f4f2ec"), [texto_centrado(d, 8 + i * 16, 1, str(i + 1), fuente("sans_b", 10), "#1b1d1f") for i in range(8)]))


def _plano(d, w, h):
    d.rectangle([0, 0, w, h], fill="#17405a")
    for i in range(0, w, 12): d.line([i, 0, i, h], fill="#1d4b68")
    for i in range(0, h, 12): d.line([0, i, w, i], fill="#1d4b68")
    c = "#dcebf2"
    d.rectangle([5, 5, w - 6, h - 6], outline=c)
    d.rectangle([24, 28, 150, 92], outline=c, width=2); d.line([90, 28, 90, 66], fill=c); d.line([24, 66, 118, 66], fill=c)
    d.rectangle([160, 40, 200, 80], outline=c)
    for x, y, t in ((38, 40, "TG"), (104, 40, "BC"), (38, 74, "HN"), (168, 54, "CH")): d.ellipse([x, y, x + 16, y + 16], outline="#e3c98f"); d.text((x + 3, y + 4), t, font=fuente("sans_b", 7), fill="#e3c98f")
    d.line([54, 48, 104, 48], fill="#e3c98f"); d.line([120, 48, 160, 48, 160, 60], fill="#57a3d6"); d.line([46, 56, 46, 74], fill="#7fd0a0"); d.line([54, 82, 140, 82, 140, 60, 168, 60], fill="#7fd0a0")
    d.rectangle([w - 92, h - 40, w - 6, h - 6], outline=c); d.text((w - 88, h - 38), "ISLA LA ENCANTADA", font=fuente("sans_b", 7), fill=c)
    d.text((w - 88, h - 27), "Red de servicios", font=fuente("sans", 8), fill=c); d.text((w - 88, h - 17), "Hoja 4 de 19", font=fuente("sans", 7), fill=c)


ATLAS.celda("plano", 230, 140, _plano)
ATLAS.celda("bitacora_tapa", 92, 120, lambda d, w, h: (d.rectangle([0, 0, w, h], fill="#23343c"), d.rectangle([8, 20, w - 9, 66], fill="#efe7d6"), texto_centrado(d, w / 2, 26, "BITÁCORA", fuente("serif_b", 12), "#23282a"),
            texto_centrado(d, w / 2, 44, "Mantenimiento", fuente("serif", 9), "#23282a"), texto_centrado(d, w / 2, 98, "La Encantada", fuente("cursiva", 9), "#c9a65f")))
ATLAS.celda("bitacora_hoja", 120, 156, lambda d, w, h: (d.rectangle([0, 0, w, h], fill="#fbf8ef"), d.line([26, 0, 26, h], fill="#dba49a"), texto_centrado(d, w / 2 + 10, 4, "Revisión diaria", fuente("serif_b", 10), "#23343c"),
            [(d.line([4, 30 + i * 14, w - 4, 30 + i * 14], fill="#c8d5dc"), d.text((5, 19 + i * 14), a, font=fuente("sans", 7), fill="#5d6265"), d.text((30, 18 + i * 14), b, font=fuente("cursiva", 9), fill="#1f3f7a"))
             for i, (a, b) in enumerate([("7:10", "Presión 4.2  bien"), ("7:14", "Filtros limpios"), ("7:20", "Agua 60 °C"), ("7:26", "Sin fugas"), ("7:31", "Sol: 46 kWh"), ("7:40", "Tapa engrasada"), ("7:45", "Coladera limpia"), ("7:50", "Todo en orden")])],
            d.text((62, 138), "J. Ponce", font=fuente("cursiva", 11), fill="#1f3f7a")))
ATLAS.celda("herramientas", 200, 150, lambda d, w, h: (d.rectangle([0, 0, w, h], fill="#d9d3c1"), [d.ellipse([x - 1, y - 1, x + 1, y + 1], fill="#a49d88") for x in range(7, w, 10) for y in range(7, h, 10)],
            d.text((8, 4), "CADA COSA EN SU LUGAR", font=fuente("sans_b", 9), fill="#5d6265")))
ATLAS.celda("extintor", 70, 84, lambda d, w, h: (d.rectangle([0, 0, w, h], fill="#f4f2ec"), d.rectangle([0, 0, w, 16], fill="#b3271e"), texto_centrado(d, w / 2, 2, "EXTINTOR", fuente("sans_b", 10), "#ffffff"), [d.rectangle([6 + i * 21, 22, 23 + i * 21, 40], fill=c) for i, c in enumerate(("#3e7d52", "#b3271e", "#1f5f9e"))],
            [d.text((10 + i * 21, 24), t, font=fuente("sans_b", 12), fill="#ffffff") for i, t in enumerate("ABC")], [d.line([6, 50 + i * 8, w - 8, 50 + i * 8], fill="#8c8c8a") for i in range(4)]))
ATLAS.celda("aqui_extintor", 70, 84, lambda d, w, h: (d.rectangle([0, 0, w, h], fill="#b3271e"), d.rounded_rectangle([26, 26, 44, 66], 5, fill="#ffffff"), d.rectangle([31, 18, 39, 26], fill="#ffffff"), d.line([40, 20, 52, 26, 52, 44], fill="#ffffff", width=3), texto_centrado(d, w / 2, 69, "EXTINTOR", fuente("sans_b", 9), "#ffffff")))
ATLAS.celda("incendio", 130, 50, lambda d, w, h: (d.rectangle([0, 0, w, h], fill="#b3271e"), texto_centrado(d, w / 2, 8, "HIDRANTE", fuente("sans_b", 15), "#ffffff"), texto_centrado(d, w / 2, 29, "rompa el sello en emergencia", fuente("sans", 8), "#f4d9d6")))
ATLAS.celda("solo_personal", 150, 64, lambda d, w, h: (d.rectangle([0, 0, w, h], fill="#efe7d6"), d.rectangle([3, 3, w - 4, h - 4], outline="#a8834a"), texto_centrado(d, w / 2, 9, "SERVICIO", fuente("serif_b", 17), "#23343c"), texto_centrado(d, w / 2, 34, "pase con confianza,", fuente("cursiva", 10), "#5d6265"), texto_centrado(d, w / 2, 46, "sólo no mueva las válvulas", fuente("cursiva", 10), "#5d6265")))
ATLAS.celda("residuos", 200, 34, lambda d, w, h: ([(d.rectangle([i * 50, 0, i * 50 + 49, h], fill=c), texto_centrado(d, i * 50 + 25, 11, t, fuente("sans_b", 9), "#ffffff")) for i, (c, t) in enumerate((("#3e7d52", "ORGÁNICO"), ("#1f5f9e", "PAPEL"), ("#c98a1c", "PLÁSTICO"), ("#6d7478", "VIDRIO")))]))
ATLAS.celda("pantalla_red", 180, 120, _pantalla("ENERGÍA", [("Sol", "412 kW"), ("Baterías", "91 %"), ("Isla", "368 kW"), ("Planta", "en espera")], (0.3, 0.35, 0.5, 0.7, 0.9, 0.95, 0.8, 0.6, 0.5)))


# ── Electricidad ───────────────────────────────────────────────────────────────────────────────────────────────────────
@objeto("maq_interruptor", "Interruptor termomagnético", "electricidad", medidas=(0.018, 0.078, 0.080), donde="centros de carga y tableros", max_tris=60)
def maq_interruptor(o):
    L(o, -0.0085, 0.0085, 0, 0.055, 0, 0.080, "satinado", BLANCO); L(o, -0.0085, 0.0085, 0.055, 0.066, 0.020, 0.060, "satinado", HUESO)
    L(o, -0.006, 0.006, 0.062, 0.078, 0.040, 0.052, "satinado", NEGRO)


CC = dict(x=0.21, y=0.065, z0=0.0, z1=0.62)                                 # el centro de carga: medio ancho, medio fondo y alto


@objeto("maq_centro_carga", "Centro de carga", "electricidad", medidas=(0.42, 0.14, 0.62), donde="cada edificio, junto a sus máquinas", max_tris=190)
def maq_centro_carga(o):
    L(o, -0.21, 0.21, -0.065, 0.050, 0, 0.62, "satinado", "#b9bdbd", r=0.004)
    L(o, -0.205, 0.205, 0.050, 0.060, 0.005, 0.615, "satinado", "#c8cccb")                             # la puerta (la que se abre)
    L(o, 0.155, 0.180, 0.060, 0.068, 0.28, 0.36, "satinado", NEGRO)
    rot(o, "riesgo", 0.13, 0.112, -0.04, 0.0612, 0.40)
    for z in (0.10, 0.52): L(o, -0.213, -0.200, 0.045, 0.064, z - 0.03, z + 0.03, INOX)
    bocas(o, "centro_carga", ent=(0.05,), sal=(0.05,))


@objeto("maq_caja_paso", "Caja de paso", "electricidad", medidas=(0.30, 0.12, 0.44), donde="arriba de cada centro de carga: de ahí se reparten los circuitos", max_tris=160)
def maq_caja_paso(o):
    L(o, -0.15, 0.15, -0.055, 0.045, 0, 0.44, "satinado", "#b9bdbd", r=0.004); L(o, -0.158, 0.158, 0.045, 0.053, -0.006, 0.446, "satinado", "#c8cccb")
    for sx in (-1, 1):
        for z in (0.03, 0.41):
            with acostado(o, sx * 0.13, 0.053, z, "+y"): o.cilindro(0.008, 0.005, INOX, 6)


@objeto("maq_tablero_general", "Tablero general", "electricidad", medidas=(2.40, 0.66, 2.12), donde="cuarto eléctrico", max_tris=1100)
def maq_tablero_general(o):
    L(o, -1.20, 1.20, -0.30, 0.28, 0, 0.10, "satinado", GRAFITO)
    for i in range(3):
        x = -0.80 + i * 0.80
        L(o, x - 0.398, x + 0.398, -0.31, 0.29, 0.10, 2.10, "satinado", "#c3c7c6", r=0.008)
        L(o, x - 0.36, x + 0.36, 0.29, 0.304, 0.16, 2.04, "satinado", "#d2d5d3")
        L(o, x + 0.29, x + 0.315, 0.304, 0.325, 0.96, 1.16, "satinado", NEGRO); L(o, x + 0.30, x + 0.325, 0.318, 0.33, 1.03, 1.13, INOX)
        persiana(o, x - 0.28, x + 0.28, 0.24, 0.40, 0.316, 4, GRIS)
        for k, c in enumerate(("#4bbf73", "#e2b322", "#b3271e")):
            with acostado(o, x - 0.24 + k * 0.07, 0.304, 1.86, "+y"): o.cilindro(0.016, 0.012, "luz_pantalla" if k == 0 else "satinado", 10, c)
    rot(o, "pantalla_red", 0.30, 0.20, -0.84, 0.306, 1.46); rot(o, "riesgo", 0.20, 0.172, 0.0, 0.306, 1.42); rot(o, "riesgo", 0.20, 0.172, 0.80, 0.306, 1.42)
    for k in range(3):
        with acostado(o, -0.12 + k * 0.12, 0.304, 1.26, "+y"): o.cilindro(0.040, 0.01, "satinado", 16, NEGRO); o.cilindro(0.034, 0.012, "satinado", 16, BLANCO)
    bocas(o, "tablero_general", ent=(0.09,), sal=(0.09,), sal2=(0.09,))


@objeto("maq_transferencia", "Tablero de transferencia", "electricidad", medidas=(0.90, 0.47, 1.92), donde="cuarto eléctrico", max_tris=220)
def maq_transferencia(o):
    L(o, -0.45, 0.45, -0.22, 0.20, 0, 1.90, "satinado", "#c3c7c6", r=0.008); L(o, -0.41, 0.41, 0.20, 0.212, 0.08, 1.84, "satinado", "#d2d5d3")
    rot(o, "pantalla_red", 0.30, 0.20, 0, 0.2135, 1.42); L(o, 0.32, 0.345, 0.212, 0.235, 0.86, 1.06, "satinado", NEGRO)
    for sx, c in ((-1, "#4bbf73"), (1, "#6d7478")):
        with acostado(o, sx * 0.20, 0.212, 1.25, "+y"): o.cilindro(0.024, 0.016, "luz_pantalla" if sx < 0 else "satinado", 12, c)
    bocas(o, "transferencia", ent=(0.075,), planta=(0.075,))


@objeto("maq_transformador", "Transformador de pedestal", "electricidad", medidas=(1.85, 1.69, 1.58), donde="patio de servicio y junto a los edificios grandes", max_tris=480)
def maq_transformador(o):
    L(o, -0.92, 0.92, -0.82, 0.82, 0, 0.10, "satinado", "#8b8d8a")
    L(o, -0.86, 0.86, 0.10, 0.80, 0.10, 1.45, "satinado", VERDE, r=0.02)                               # gabinete de media y baja
    L(o, -0.80, 0.80, -0.50, 0.10, 0.10, 1.30, "satinado", VERDE)
    for i in range(13): L(o, -0.78 + i * 0.13 - 0.006, -0.78 + i * 0.13 + 0.006, -0.80, -0.50, 0.22, 1.22, "satinado", "#36513f")      # radiadores
    L(o, -0.89, 0.89, -0.06, 0.84, 1.45, 1.50, "satinado", VERDE, r=0.012)
    for x0, x1 in ((-0.83, -0.01), (0.01, 0.83)): L(o, x0, x1, 0.80, 0.815, 0.16, 1.40, "satinado", "#46654f")
    L(o, -0.05, -0.02, 0.815, 0.84, 0.70, 0.86, INOX)
    rot(o, "riesgo", 0.24, 0.206, -0.42, 0.817, 0.92); rot(o, "placa_trafo", 0.26, 0.13, 0.42, 0.817, 1.0)
    with o.en(0.3, -0.2, 1.30): o.cilindro(0.04, 0.05, "satinado", 10, ORO)
    with o.en(-0.4, -0.3, 1.30): o.cilindro(0.05, 0.26, "satinado", 12, VERDE, bisel=0.02)
    # conos fríos: base donde entran los cables
    for x in (-0.4, 0.4): L(o, x - 0.18, x + 0.18, 0.42, 0.68, 0.0, 0.10, "satinado", GRAFITO)


@objeto("maq_planta", "Planta de emergencia en caseta silenciosa", "electricidad", medidas=(4.62, 1.66, 2.60), donde="patio de servicio", max_tris=1960)
def maq_planta(o):
    L(o, -2.28, 2.28, -0.70, 0.70, 0.0, 0.32, "satinado", GRAFITO)
    L(o, -2.25, 2.25, -0.78, 0.78, 0.32, 2.05, "satinado", HUESO, r=0.05)
    for sy in (-1, 1):
        with o.en(0, 0, 0, rz=0 if sy > 0 else 180):
            for x in (-1.55, -0.55, 0.45):
                L(o, x - 0.44, x + 0.44, 0.78, 0.792, 0.42, 1.92, "satinado", "#dfdccf"); manija(o, x + 0.36, 0.792, 1.05, 0.14)
            persiana(o, -1.88, -1.22, 0.60, 1.10, 0.812, 7, GRAFITO); persiana(o, 1.10, 2.05, 0.50, 1.85, 0.805, 15, GRAFITO)
    with o.en(2.25, 0, 0, rz=-90):
        L(o, -0.42, 0.42, 0, 0.012, 1.05, 1.85, "satinado", GRAFITO); rot(o, "pantalla_red", 0.36, 0.24, -0.12, 0.014, 1.42); rot(o, "placa_planta", 0.26, 0.13, -0.12, 0.014, 1.20)
        with acostado(o, 0.26, 0.012, 1.52, "+y"): o.cilindro(0.045, 0.035, "satinado", 14, ROJO, bisel=0.01)
        rot(o, "riesgo", 0.20, 0.172, 0.24, 0.014, 1.18)
    with o.en(-1.5, 0.25, 2.05): 
        o.cilindro(0.10, 0.10, "satinado", 14, GRAFITO); o.cilindro(0.065, 0.42, INOX, 14)
        with o.en(0, 0, 0.44, ry=28): o.cilindro(0.085, 0.012, INOX, 14, fondo=True)                    # tapa de lluvia del escape
    for x in (-1.9, 0, 1.9):
        for sy in (-1, 1): L(o, x - 0.05, x + 0.05, sy * 0.80 - 0.02, sy * 0.80 + 0.02, 0.08, 0.24, "satinado", AMAR)
    bocas(o, "planta", fuerza=(0.09,), diesel=0.034)


@objeto("maq_tanque_diesel", "Tanque de día para diésel", "electricidad", medidas=(2.22, 1.22, 1.62), donde="junto a las plantas de emergencia", max_tris=600)
def maq_tanque_diesel(o):
    L(o, -1.10, 1.10, -0.60, 0.60, 0, 0.36, "satinado", "#8b8d8a"); L(o, -1.04, 1.04, -0.54, 0.54, 0.30, 0.365, "satinado", GRAFITO)     # dique de contención
    for x in (-0.6, 0.6): L(o, x - 0.06, x + 0.06, -0.38, 0.38, 0.36, 0.62, "satinado", GRAFITO)
    with acostado(o, -0.95, 0, 0.98, "+x"): o.cilindro(0.46, 1.9, "satinado", 24, BLANCO, fondo=True, bisel=0.06)
    rot(o, "tubo_diesel", 0.80, 0.104, 0, 0.462, 0.92)
    with o.en(0.4, 0, 1.42): o.cilindro(0.09, 0.08, "satinado", 12, AMAR, bisel=0.01)
    o.tubo([(-0.4, 0, 1.40), (-0.4, 0, 1.60)], 0.022, "satinado", 7, GRAFITO)
    o.tubo([(0.90, 0, 0.60), (0.98, 0, 0.42), (1.10, 0, 0.42)], 0.017, "satinado", 7, "#d9a520")


@objeto("maq_inversor", "Inversor solar", "electricidad", medidas=(0.5, 0.193, 0.664), donde="patio de cada villa y cuartos eléctricos", max_tris=300)
def maq_inversor(o):
    L(o, -0.20, 0.20, -0.10, -0.07, 0.08, 0.60, "satinado", GRAFITO); L(o, -0.25, 0.25, -0.07, 0.09, 0, 0.66, "satinado", BLANCO, r=0.02)
    rot(o, "pantalla_sol", 0.21, 0.14, 0, 0.0915, 0.40)
    L(o, -0.24, 0.24, 0.088, 0.093, 0.10, 0.12, "satinado", ORO)
    for i in range(9): L(o, -0.22 + i * 0.055 - 0.004, -0.22 + i * 0.055 + 0.004, -0.095, -0.07, 0.10, 0.58, "satinado", GRAFITO)
    bocas(o, "inversor", cc=(0.034,), ca=(0.034,))


@objeto("maq_bateria", "Batería de litio", "electricidad", medidas=(0.66, 0.20, 1.11), donde="patio de cada villa", max_tris=220)
def maq_bateria(o):
    L(o, -0.33, 0.33, -0.10, 0.09, 0.02, 1.10, "satinado", BLANCO, r=0.025); L(o, -0.28, 0.28, -0.08, 0.07, 0, 0.03, "mate", NEGRO)
    for i in range(5): L(o, 0.19 + i * 0.018, 0.202 + i * 0.018, 0.09, 0.093, 0.94, 0.965, "luz_pantalla", "#4bbf73" if i < 4 else "#2f4a3a")
    L(o, -0.24, -0.06, 0.09, 0.0925, 0.94, 0.962, "satinado", ORO)
    bocas(o, "bateria", cc=(0.034,))


@objeto("maq_rack_baterias", "Gabinete de baterías de la isla", "electricidad", medidas=(2.42, 0.96, 2.22), donde="patio de servicio", max_tris=700)
def maq_rack_baterias(o):
    L(o, -1.20, 1.20, -0.44, 0.42, 0, 0.12, "satinado", GRAFITO); L(o, -1.20, 1.20, -0.45, 0.43, 0.12, 2.20, "satinado", BLANCO, r=0.02)
    for i in range(3):
        x = -0.80 + i * 0.80
        L(o, x - 0.38, x + 0.38, 0.43, 0.442, 0.18, 2.12, "satinado", "#dedbd0"); manija(o, x + 0.32, 0.442, 1.05, 0.14)
        persiana(o, x - 0.30, x + 0.22, 0.28, 0.62, 0.455, 6, GRIS); L(o, x - 0.28, x + 0.20, 0.442, 0.446, 1.78, 1.80, "luz_pantalla", "#4bbf73")
    rot(o, "riesgo", 0.20, 0.172, -0.84, 0.444, 1.35); rot(o, "pantalla_red", 0.30, 0.20, -0.04, 0.444, 1.38)
    bocas(o, "rack_baterias", cc=(0.075,))


@objeto("maq_medidor", "Medidor de consumo", "electricidad", medidas=(0.19, 0.13, 0.26), donde="junto al centro de carga", max_tris=260)
def maq_medidor(o):
    L(o, -0.09, 0.09, -0.05, 0.02, 0, 0.26, "satinado", "#b9bdbd", r=0.004)
    with acostado(o, 0, 0.02, 0.15, "+y"): o.cilindro(0.075, 0.03, INOX, 18); o.cilindro(0.068, 0.055, "vidrio_color", 18, "#cfe0e4", bisel=0.012)
    L(o, -0.035, 0.035, 0.05, 0.053, 0.150, 0.175, "luz_pantalla", "#9fc3a2")


@objeto("maq_charola", "Charola portacables con sus cables", "electricidad", medidas=(0.318, 2, 0.085), donde="plafones y azoteas de servicio", max_tris=420)
def maq_charola(o):
    for s in (-1, 1): L(o, s * 0.155 - 0.004, s * 0.155 + 0.004, -1.0, 1.0, 0, 0.085, INOX)
    for i in range(7): L(o, -0.155, 0.155, -0.93 + i * 0.31 - 0.015, -0.93 + i * 0.31 + 0.015, 0, 0.012, INOX)
    for i, (x, r, c) in enumerate(((-0.11, 0.020, NEGRO), (-0.06, 0.020, NEGRO), (-0.012, 0.018, NEGRO), (0.035, 0.013, "#1f5f9e"), (0.068, 0.013, "#c98a1c"), (0.10, 0.013, VERDE))):
        o.tubo([(x, -1.0, 0.012 + r), (x + 0.006, -0.3, 0.012 + r), (x - 0.004, 0.4, 0.012 + r), (x, 1.0, 0.012 + r)], r, "mate", 6, c, tapas=False)


@objeto("maq_luminaria", "Luminaria de servicio con visera hacia abajo", "electricidad", medidas=(0.30, 0.17, 0.10), donde="sobre puertas y tableros de servicio", max_tris=110)
def maq_luminaria(o):
    """Tapada por arriba y por los lados: sólo alumbra al piso (cielo limpio)."""
    L(o, -0.15, 0.15, 0.0, 0.17, 0.085, 0.10, "satinado", GRAFITO); L(o, -0.15, 0.15, 0.155, 0.17, 0.0, 0.09, "satinado", GRAFITO)
    for s in (-1, 1): L(o, s * 0.145 - 0.005, s * 0.145 + 0.005, 0, 0.16, 0.0, 0.09, "satinado", GRAFITO)
    L(o, -0.13, 0.13, 0.02, 0.14, 0.055, 0.085, "satinado", BLANCO)


# ── Datos ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
@objeto("maq_rack_datos", "Rack de datos", "datos", medidas=(0.62, 0.84, 2.07), donde="cuartos eléctricos", max_tris=1710)
def maq_rack_datos(o):
    for sx in (-1, 1): L(o, sx * 0.30 - 0.01, sx * 0.30 + 0.01, -0.40, 0.38, 0.04, 2.03, "satinado", NEGRO)
    L(o, -0.31, 0.31, -0.40, 0.38, 0, 0.05, "satinado", NEGRO); L(o, -0.31, 0.31, -0.40, 0.38, 2.0, 2.05, "satinado", NEGRO); L(o, -0.30, 0.30, -0.40, -0.39, 0.05, 2.0, "satinado", GRAFITO)
    for k in range(9):
        z = 0.20 + k * 0.19
        L(o, -0.27, 0.27, -0.30, 0.28, z, z + 0.085, "satinado", GRAFITO if k % 3 else "#2a4650")
        for i in range(10): L(o, -0.22 + i * 0.036, -0.208 + i * 0.036, 0.28, 0.283, z + 0.05, z + 0.058, "luz_pantalla", ("#4bbf73", "#4bbf73", "#2f7f8d", "#e2b322")[(i * 7 + k) % 4])
        if k % 2: o.tubo(curva([(-0.2, 0.285, z + 0.03), (-0.1, 0.33, z - 0.03), (0.1, 0.33, z - 0.05), (0.22, 0.285, z - 0.08)], 2), 0.004, "satinado", 4, ("#1f5f9e", "#c98a1c")[k % 4 == 1])
    with o.en(-0.30, 0.385, 0.05, rz=0): L(o, 0, 0.60, 0, 0.008, 0, 1.95, "vidrio_color", "#52636a"); L(o, 0.55, 0.57, 0.008, 0.03, 0.90, 1.05, INOX)
    bocas(o, "rack_datos", ent=(0.05,))


@objeto("maq_antena", "Antena discreta de azotea", "datos", medidas=(0.26, 0.26, 0.34), donde="azoteas altas", max_tris=320)
def maq_antena(o):
    o.cilindro(0.05, 0.02, "satinado", 12, HUESO); o.cilindro(0.018, 0.14, "satinado", 8, HUESO)
    with o.en(0, 0, 0.14): o.revolucion([(0.0, 0), (0.115, 0.012), (0.13, 0.04), (0.12, 0.10), (0.08, 0.16), (0.03, 0.195), (0, 0.20)], "satinado", 22, HUESO, suave=60)


@objeto("maq_estacion_clima", "Estación del tiempo", "datos", medidas=(0.677, 0.27, 1.66), donde="azotea del ala y del club náutico", max_tris=1050)
def maq_estacion_clima(o):
    o.cilindro(0.10, 0.02, "satinado", 12, GRAFITO); o.cilindro(0.022, 1.45, "satinado", 9, HUESO)
    o.tubo([(-0.30, 0, 1.45), (0.30, 0, 1.45)], 0.014, "satinado", 7, HUESO)
    with o.en(-0.30, 0, 1.45):                                                        # anemómetro de copas
        o.cilindro(0.010, 0.14, "satinado", 7, GRAFITO)
        for a in (0, 120, 240):
            with o.en(0, 0, 0.14, rz=a): o.tubo([(0, 0, 0), (0.075, 0, 0)], 0.004, "satinado", 4, GRAFITO); 
            with o.en(math.cos(math.radians(a)) * 0.085, math.sin(math.radians(a)) * 0.085, 0.115): o.esfera(0.026, "satinado", 8, 5, GRAFITO)
    with o.en(0.30, 0, 1.45):                                                         # veleta
        o.cilindro(0.010, 0.16, "satinado", 7, GRAFITO); L(o, -0.004, 0.004, -0.02, 0.12, 0.16, 0.17, "satinado", GRAFITO); L(o, -0.003, 0.003, -0.15, -0.05, 0.13, 0.21, "satinado", ROJO)
    for i in range(6):
        with o.en(0, 0, 1.0 + i * 0.030): o.revolucion([(0.03, 0.012), (0.085, 0.0), (0.085, 0.006), (0.03, 0.018)], "satinado", 14, BLANCO)
    with o.en(0, 0, 1.45): o.cilindro(0.055, 0.12, "satinado", 14, GRAFITO, tapa=False)


@objeto("maq_pararrayos", "Punta de pararrayos", "seguridad", medidas=(0.24, 0.24, 1.95), donde="el punto más alto de cada edificio grande", max_tris=170)
def maq_pararrayos(o):
    o.cilindro(0.12, 0.02, "satinado", 12, GRAFITO); o.cilindro(0.020, 1.30, INOX, 8, r2=0.014)
    with o.en(0, 0, 1.30): o.cilindro(0.032, 0.05, "laton", 8); o.cilindro(0.010, 0.65, COBRE, 7, r2=0.002)


# ── Seguridad ──────────────────────────────────────────────────────────────────────────────────────────────────────────
@objeto("maq_extintor", "Extintor con su letrero", "seguridad", medidas=(0.208, 0.248, 0.868), donde="cada cuarto de máquinas y cada azotea (origen en el piso, contra el muro)", max_tris=620)
def maq_extintor(o):
    with o.en(0, 0.125, 0.55):
        o.revolucion([(0.05, 0), (0.078, 0.004), (0.080, 0.03), (0.080, 0.34), (0.072, 0.40), (0.035, 0.435), (0.022, 0.44), (0.022, 0.47)], "brillo", 18, ROJO, suave=50)
        rot(o, "extintor", 0.095, 0.114, 0, 0.081, 0.12)
        L(o, -0.02, 0.02, -0.02, 0.02, 0.46, 0.50, "laton"); o.tubo([(0, 0.02, 0.49), (0, 0.085, 0.505), (0, 0.12, 0.49)], 0.008, "satinado", 5, NEGRO); o.tubo([(0, 0.02, 0.52), (0, 0.09, 0.545)], 0.008, "satinado", 5, NEGRO)
        with acostado(o, 0.024, 0, 0.47, "+x"): o.cilindro(0.016, 0.014, INOX, 10)
        o.tubo(curva([(-0.02, 0, 0.48), (-0.09, 0.01, 0.46), (-0.104, 0.02, 0.30), (-0.092, 0.03, 0.10)], 3), 0.010, "mate", 6, NEGRO)
        L(o, -0.085, 0.085, -0.125, -0.10, 0.22, 0.26, INOX)
    rot(o, "aqui_extintor", 0.19, 0.228, 0, 0.004, 1.19)


@objeto("maq_gabinete_incendio", "Gabinete contra incendio con manguera", "seguridad", medidas=(0.72, 0.2, 0.86), donde="muros de servicio y pasillos", max_tris=1100)
def maq_gabinete_incendio(o):
    for x0, x1, z0, z1 in ((-0.36, 0.36, 0, 0.04), (-0.36, 0.36, 0.82, 0.86), (-0.36, -0.32, 0.04, 0.82), (0.32, 0.36, 0.04, 0.82)): L(o, x0, x1, -0.11, 0.09, z0, z1, "satinado", ROJO)
    L(o, -0.33, 0.33, -0.11, -0.10, 0.03, 0.83, "satinado", "#8f1f18")
    with acostado(o, 0.02, -0.08, 0.44, "+y"):
        for k in range(5): o.tubo([(math.cos(i * math.pi / 9) * (0.11 + k * 0.036), math.sin(i * math.pi / 9) * (0.11 + k * 0.036), 0.03) for i in range(18)], 0.017, "textil", 4, "#e6dcc6", cerrado=True)
        o.cilindro(0.09, 0.09, "satinado", 16, ROJO)
    o.tubo([(-0.24, -0.04, 0), (-0.24, -0.04, 0.66)], 0.022, "satinado", 8, ROJO); o.tubo([(-0.24, -0.04, 0.66), (-0.14, -0.04, 0.70)], 0.018, "laton", 7)
    with o.en(-0.24, 0.0, 0.62): o.tubo([(math.cos(i * math.pi / 5) * 0.045, 0.02, math.sin(i * math.pi / 5) * 0.045) for i in range(10)], 0.007, "satinado", 4, NEGRO, cerrado=True)
    L(o, -0.325, 0.325, 0.080, 0.085, 0.035, 0.825, "vidrio_color", "#cfd9da"); rot(o, "incendio", 0.34, 0.13, 0, 0.0865, 0.06)


@objeto("maq_hidrante", "Hidrante de banqueta", "seguridad", medidas=(0.42, 0.34, 0.80), donde="calles, cada 60 metros, y patio de servicio", max_tris=810)
def maq_hidrante(o):
    o.revolucion([(0.15, 0), (0.15, 0.03), (0.09, 0.04), (0.085, 0.50), (0.12, 0.52), (0.12, 0.56), (0.10, 0.58), (0.09, 0.66), (0.045, 0.73), (0, 0.74)], "satinado", 18, ROJO, suave=40)
    with o.en(0, 0, 0.73): o.cilindro(0.025, 0.06, "satinado", 5, AMAR)
    for e, r in (("+x", 0.045), ("-x", 0.045), ("+y", 0.060)):
        with acostado(o, 0, 0, 0.42, e): o.cilindro(r, 0.16, "satinado", 12, ROJO); 
        with acostado(o, *{"+x": (0.16, 0), "-x": (-0.16, 0), "+y": (0, 0.16)}[e], 0.42, e): o.cilindro(r * 1.2, 0.045, "satinado", 6, AMAR, bisel=0.008)
    with o.en(0, 0, 0): [o.pon("maq_perno", math.cos(a * math.pi / 3) * 0.125, math.sin(a * math.pi / 3) * 0.125, 0.03) for a in range(6)]


@objeto("maq_perno", "Perno de anclaje", "herrajes", medidas=(0.026, 0.023, 0.030), donde="bases de máquinas", max_tris=40)
def maq_perno(o):
    o.cilindro(0.013, 0.012, INOX, 6); o.cilindro(0.007, 0.030, INOX, 5)


@objeto("maq_poste_vida", "Poste de línea de vida", "seguridad", medidas=(0.16, 0.16, 0.42), donde="orillas de azotea", max_tris=160)
def maq_poste_vida(o):
    L(o, -0.08, 0.08, -0.08, 0.08, 0, 0.012, INOX); o.cilindro(0.030, 0.36, "satinado", 10, AMAR)
    o.tubo([(math.cos(i * math.pi / 5) * 0.028, 0, 0.39 + math.sin(i * math.pi / 5) * 0.028) for i in range(10)], 0.007, INOX, 5, cerrado=True)


@objeto("maq_escalera_marina", "Escalera marina de servicio", "seguridad", medidas=(0.5, 0.188, 4.298), donde="de la terraza a la azotea (origen en el piso, contra el muro)", max_tris=420)
def maq_escalera_marina(o):
    for s in (-1, 1): o.tubo([(s * 0.23, 0.17, 0.0), (s * 0.23, 0.17, 4.16), (s * 0.23, 0.10, 4.28), (s * 0.23, 0.0, 4.28)], 0.020, INOX, 7)
    for i in range(13): o.tubo([(-0.23, 0.17, 0.28 + i * 0.30), (0.23, 0.17, 0.28 + i * 0.30)], 0.014, INOX, 6, tapas=False)
    for z in (0.6, 1.9, 3.2):
        for s in (-1, 1): L(o, s * 0.23 - 0.02, s * 0.23 + 0.02, 0, 0.17, z - 0.004, z + 0.004, INOX)


@objeto("maq_letrero_servicio", "Letrero de «Servicio»", "seguridad", medidas=(0.26, 0.012, 0.112), donde="puertas de los patios de máquinas", max_tris=20)
def maq_letrero_servicio(o):
    L(o, -0.13, 0.13, 0, 0.008, 0, 0.112, "laton"); rot(o, "solo_personal", 0.25, 0.107, 0, 0.0095, 0.003)


@objeto("maq_riesgo", "Letrero de riesgo eléctrico", "seguridad", medidas=(0.24, 0.008, 0.206), donde="cuartos eléctricos", max_tris=16)
def maq_riesgo(o):
    L(o, -0.12, 0.12, 0, 0.004, 0, 0.206, "satinado", AMAR); rot(o, "riesgo", 0.236, 0.202, 0, 0.0055, 0.002)


@objeto("maq_tapete", "Tapete dieléctrico", "seguridad", medidas=(1.10, 0.62, 0.012), donde="frente a los tableros", max_tris=120)
def maq_tapete(o):
    L(o, -0.55, 0.55, -0.31, 0.31, 0, 0.010, "mate", "#26292a", r=0.004)
    for i in range(5): L(o, -0.52, 0.52, -0.25 + i * 0.125 - 0.006, -0.25 + i * 0.125 + 0.006, 0.010, 0.012, "mate", "#34383a")


# ── Lo del equipo ──────────────────────────────────────────────────────────────────────────────────────────────────────
@objeto("maq_bitacora", "Bitácora de mantenimiento colgada", "taller", medidas=(0.236, 0.029, 0.355), donde="junto a cada centro de carga (origen: canto de abajo, contra el muro)", max_tris=120)
def maq_bitacora(o):
    L(o, -0.118, 0.118, 0.004, 0.010, 0, 0.32, "madera_obj", "#8d6238"); L(o, -0.106, 0.106, 0.010, 0.022, 0.012, 0.285, "papel", BLANCO)
    rot(o, "bitacora_hoja", 0.208, 0.270, 0, 0.0226, 0.013); L(o, -0.04, 0.04, 0.010, 0.030, 0.278, 0.302, INOX)
    o.tubo([(0, 0.004, 0.31), (0, 0.006, 0.355)], 0.003, "satinado", 4, GRAFITO)
    o.tubo([(0.112, 0.022, 0.10), (0.112, 0.022, 0.235)], 0.0042, "satinado", 6, AZUL); o.tubo([(0.112, 0.020, 0.235), (0.09, 0.02, 0.28), (0.04, 0.02, 0.30)], 0.0012, "mate", 3, NEGRO, tapas=False)


@objeto("maq_planos", "Planos plastificados", "taller", medidas=(0.74, 0.016, 0.48), donde="muro del cuarto de máquinas", max_tris=60)
def maq_planos(o):
    L(o, -0.37, 0.37, 0, 0.006, 0, 0.45, "madera_obj", "#b98d58"); rot(o, "plano", 0.70, 0.426, 0, 0.0072, 0.012)
    for x in (-0.25, 0.25): L(o, x - 0.03, x + 0.03, 0, 0.016, 0.42, 0.48, INOX)


@objeto("maq_tablero_herramienta", "Tablero de herramienta con su silueta", "taller", medidas=(1.2, 0.072, 0.9), donde="casa de máquinas y taller", max_tris=1840)
def maq_tablero_herramienta(o):
    L(o, -0.60, 0.60, 0, 0.014, 0, 0.90, "madera_obj", "#a97c4c"); rot(o, "herramientas", 1.16, 0.86, 0, 0.0155, 0.02)
    for i in range(6):                                                                 # llaves, de mayor a menor
        x, h = -0.52 + i * 0.062, 0.30 - i * 0.030
        L(o, x - 0.009, x + 0.009, 0.022, 0.028, 0.50, 0.50 + h, INOX); 
        for z in (0.50, 0.50 + h):
            with acostado(o, x, 0.020, z, "+y"): o.cilindro(0.021 - i * 0.0018, 0.010, INOX, 8)
    for i, c in enumerate((ROJO, AMAR, AZUL, NEGRO)):                                    # desarmadores
        x = -0.10 + i * 0.055
        with o.en(x, 0.034, 0.66): o.cilindro(0.015, 0.11, "satinado", 8, c, bisel=0.005)
        with o.en(x, 0.034, 0.52): o.cilindro(0.0045, 0.14, INOX, 6)
    for x, c in ((0.20, ROJO), (0.32, AZUL)):                                           # pinzas
        for s in (-1, 1): o.tubo([(x + s * 0.035, 0.03, 0.50), (x + s * 0.028, 0.03, 0.60), (x, 0.03, 0.66), (x - s * 0.012, 0.03, 0.72)], 0.009, "satinado", 6, c)
    o.tubo([(0.46, 0.032, 0.46), (0.46, 0.032, 0.76)], 0.014, "madera_obj", 8, "#b9824e"); L(o, 0.40, 0.53, 0.014, 0.050, 0.76, 0.80, "hierro")
    o.tubo([(-0.50, 0.034, 0.10), (-0.50, 0.034, 0.38)], 0.013, "satinado", 8, ROJO); L(o, -0.535, -0.465, 0.022, 0.046, 0.38, 0.425, "satinado", ROJO); L(o, -0.53, -0.47, 0.022, 0.046, 0.43, 0.445, INOX)      # llave para tubo
    with acostado(o, -0.25, 0.014, 0.24, "+y"): o.revolucion([(0.06, 0), (0.11, 0.005), (0.11, 0.03), (0.06, 0.035), (0.06, 0.0)], "satinado", 16, NEGRO)          # rollo de cinta
    with acostado(o, 0.02, 0.014, 0.24, "+y"): [o.tubo([(math.cos(i * math.pi / 8) * r, math.sin(i * math.pi / 8) * r, 0.02) for i in range(16)], 0.008, "satinado", 4, "#d9862a", cerrado=True) for r in (0.08, 0.10, 0.12)]        # extensión
    L(o, 0.20, 0.34, 0.014, 0.055, 0.14, 0.34, "satinado", AMAR, r=0.01); L(o, 0.22, 0.32, 0.055, 0.058, 0.26, 0.32, "luz_pantalla", "#9fc3a2"); disco_frente(o, "manometro", 0.028, 0.27, 0.0565, 0.20)     # multímetro
    o.pon("maq_linterna", 0.47, 0.045, 0.14)


@objeto("maq_linterna", "Linterna de mano", "taller", medidas=(0.055, 0.055, 0.20), donde="tablero de herramienta", max_tris=180)
def maq_linterna(o):
    o.revolucion([(0.018, 0), (0.019, 0.01), (0.019, 0.13), (0.027, 0.155), (0.027, 0.20), (0.024, 0.20), (0.022, 0.19), (0, 0.19)], "satinado", 12, [AMAR, AMAR, AMAR, NEGRO, NEGRO, NEGRO, HUESO, HUESO], suave=40)


@objeto("maq_caja_herramienta", "Caja de herramienta", "taller", medidas=(0.52, 0.24, 0.30), donde="junto al que está trabajando", max_tris=260)
def maq_caja_herramienta(o):
    L(o, -0.26, 0.26, -0.12, 0.12, 0, 0.15, "satinado", ROJO, r=0.01); L(o, -0.26, 0.26, -0.12, 0.12, 0.153, 0.22, "satinado", "#c5362c", r=0.012)
    for x in (-0.16, 0.16): L(o, x - 0.02, x + 0.02, 0.118, 0.128, 0.12, 0.18, INOX)
    o.tubo([(-0.12, 0, 0.21), (-0.12, 0, 0.285), (0.12, 0, 0.285), (0.12, 0, 0.21)], 0.011, "satinado", 6, NEGRO)


@objeto("maq_escalera_tijera", "Escalera de tijera", "taller", medidas=(0.52, 0.98, 1.72), donde="cuartos de máquinas", max_tris=210)
def maq_escalera_tijera(o):
    for sx in (-1, 1):
        o.tubo([(sx * 0.25, 0.48, 0.0), (sx * 0.17, 0.02, 1.70)], 0.018, "satinado", 5, AMAR, aplasta=0.6); o.tubo([(sx * 0.25, -0.48, 0.0), (sx * 0.17, -0.04, 1.66)], 0.015, "satinado", 5, GRIS, aplasta=0.6)
    for i in range(5):
        t = (i + 1) / 6
        L(o, -0.25 + 0.08 * t, 0.25 - 0.08 * t, 0.48 - 0.46 * t - 0.045, 0.48 - 0.46 * t + 0.045, 1.70 * t - 0.012, 1.70 * t + 0.012, INOX)
    L(o, -0.19, 0.19, -0.08, 0.12, 1.695, 1.72, "satinado", NEGRO)
    for sx in (-1, 1): o.tubo([(sx * 0.215, 0.22, 0.88), (sx * 0.215, -0.24, 0.88)], 0.006, INOX, 4)


@objeto("maq_cubeta", "Cubeta con trapeador", "taller", medidas=(0.34, 0.385, 1.329), donde="cuartos de máquinas", max_tris=260)
def maq_cubeta(o):
    o.revolucion([(0.13, 0), (0.16, 0.30), (0.17, 0.31), (0.155, 0.30), (0.13, 0.02), (0, 0.02)], "satinado", 18, TURQ, suave=50)
    with o.en(0.03, 0.05, 0.06, rx=-7, ry=4):
        o.cilindro(0.09, 0.20, "textil", 10, HUESO, r2=0.03); o.cilindro(0.012, 1.28, "madera_obj", 7, "#b9824e")


@objeto("maq_casco", "Casco, guantes y orejeras en su gancho", "taller", medidas=(0.30, 0.31, 0.42), donde="entrada de los cuartos de máquinas (contra el muro)", max_tris=590)
def maq_casco(o):
    L(o, -0.14, 0.14, 0, 0.014, 0.30, 0.36, "madera_obj", "#8d6238")
    with o.en(0, 0.15, 0.27, rx=8):
        o.revolucion([(0.142, 0.0), (0.118, 0.012), (0.115, 0.06), (0.09, 0.115), (0.04, 0.145), (0, 0.15)], "satinado", 18, BLANCO, suave=60, sy=1.12); L(o, -0.012, 0.012, -0.10, 0.10, 0.125, 0.150, "satinado", BLANCO, r=0.004)
    for s in (-1, 1):
        with acostado(o, s * 0.07, 0.03, 0.17, "+y"): o.cilindro(0.042, 0.05, "satinado", 12, AMAR, bisel=0.012)
        with o.en(s * 0.075, 0.03, 0.0): L(o, -0.04, 0.04, -0.012, 0.012, 0.0, 0.11, "cuero", "#c9a06a", r=0.010)
    o.tubo(curva([(-0.07, 0.05, 0.20), (-0.05, 0.05, 0.29), (0.05, 0.05, 0.29), (0.07, 0.05, 0.20)], 3), 0.007, "satinado", 5, NEGRO)


@objeto("maq_contenedores", "Contenedores de separación", "residuos", medidas=(2.56, 0.76, 1.12), donde="patio de servicio", max_tris=1150)
def maq_contenedores(o):
    for i, c in enumerate(("#3e7d52", "#1f5f9e", "#c98a1c", "#6d7478")):
        with o.en(-0.96 + i * 0.64, 0, 0):
            o.malla([(-0.24, -0.27, 0.10), (0.24, -0.27, 0.10), (0.24, 0.27, 0.10), (-0.24, 0.27, 0.10), (-0.29, -0.34, 1.0), (0.29, -0.34, 1.0), (0.29, 0.34, 1.0), (-0.29, 0.34, 1.0)],
                    [(0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7), (0, 2, 1), (0, 3, 2)], "satinado", c, 5)
            L(o, -0.30, 0.30, -0.36, 0.36, 1.0, 1.06, "satinado", c, r=0.02); o.tubo([(-0.24, -0.34, 1.02), (-0.24, -0.38, 1.05), (0.24, -0.38, 1.05), (0.24, -0.34, 1.02)], 0.014, "satinado", 6, NEGRO)
            for s in (-1, 1):
                with acostado(o, s * 0.24, -0.24, 0.10, "+x" if s > 0 else "-x"): o.cilindro(0.10, 0.05, "mate", 14, NEGRO, bisel=0.015)
            u0, v0, u1, v1 = ATLAS.uv("residuos"); du = (u1 - u0) / 4
            with o.en(0, 0.312, 0.62, rz=180, rx=90 - 4.4): o.lamina(0.36, 0.24, IMP, uv=(u0 + du * i, v0, u0 + du * (i + 1), v1))
            L(o, -0.24, 0.24, 0.22, 0.26, 0.04, 0.12, "satinado", GRAFITO)


@objeto("maq_compactador", "Compactador de residuos", "residuos", medidas=(1.62, 1.12, 2.22), donde="patio de servicio", max_tris=520)
def maq_compactador(o):
    L(o, -0.80, 0.80, -0.55, 0.50, 0.05, 1.35, "satinado", VERDE, r=0.02); L(o, -0.78, 0.78, -0.52, 0.46, 0, 0.06, "mate", NEGRO)
    for s in (-1, 1): L(o, s * 0.74 - 0.05, s * 0.74 + 0.05, -0.50, 0.40, 1.35, 2.12, "satinado", VERDE)
    L(o, -0.80, 0.80, -0.50, 0.40, 2.05, 2.20, "satinado", VERDE, r=0.02)
    with o.en(0, -0.05, 1.45): o.cilindro(0.07, 0.62, INOX, 14)
    L(o, -0.66, 0.66, -0.46, 0.36, 1.38, 1.46, "satinado", GRAFITO)
    L(o, -0.62, 0.62, 0.50, 0.518, 0.18, 1.25, "satinado", "#46654f"); manija(o, 0.50, 0.518, 0.64, 0.16)
    L(o, 0.52, 0.72, 0.40, 0.52, 1.55, 1.90, "satinado", BLANCO); 
    for z, c in ((1.80, "#4bbf73"), (1.72, ROJO)):
        with acostado(o, 0.62, 0.52, z, "+y"): o.cilindro(0.022, 0.016, "satinado", 10, c)
    rot(o, "riesgo", 0.18, 0.155, -0.3, 0.52, 0.95)


@objeto("maq_domo_tragaluz", "Tragaluz tubular", "azotea", medidas=(0.62, 0.62, 0.42), donde="azoteas: lleva sol a los baños sin foco", max_tris=520)
def maq_domo_tragaluz(o):
    o.revolucion([(0.31, 0), (0.30, 0.012), (0.24, 0.03), (0.235, 0.18), (0.25, 0.19), (0.25, 0.215), (0.235, 0.22)], INOX, 24, suave=40)
    with o.en(0, 0, 0.205): o.revolucion([(0.232, 0), (0.225, 0.06), (0.18, 0.14), (0.10, 0.19), (0, 0.205)], "vidrio_color", 24, "#dcebee", suave=180)


@objeto("maq_difusor_sol", "Difusor de tragaluz", "azotea", medidas=(0.44, 0.44, 0.03), donde="plafón del baño: por ahí sale la luz del tragaluz", max_tris=190)
def maq_difusor_sol(o):
    o.revolucion([(0.18, 0.03), (0.22, 0.03), (0.22, 0.0), (0.18, 0.006)], INOX, 24, suave=30)
    with o.en(0, 0, 0.012): o.revolucion([(0.18, 0.0), (0, 0.0)], "satinado", 24, "#f6f3ea")


# ── Taller y lavandería ────────────────────────────────────────────────────────────────────────────────────────────
@objeto("maq_banco_trabajo", "Banco de trabajo con prensa y cajones", "taller", medidas=(1.80, 0.72, 1.05), donde="naves del patio de servicio", max_tris=680)
def maq_banco_trabajo(o):
    L(o, -0.90, 0.90, -0.35, 0.35, 0.86, 0.92, "madera_obj", "#b98a5a", r=0.008)
    for sx in (-1, 1):
        for sy in (-1, 1): L(o, sx * 0.85 - 0.03, sx * 0.85 + 0.03, sy * 0.30 - 0.03, sy * 0.30 + 0.03, 0, 0.86, "satinado", AZUL)
    L(o, -0.82, 0.82, -0.30, 0.28, 0.20, 0.23, INOX); L(o, 0.24, 0.80, -0.28, 0.30, 0.42, 0.85, "satinado", ROJO)
    for z in (0.44, 0.58, 0.72):
        L(o, 0.26, 0.78, 0.30, 0.312, z, z + 0.12, "satinado", "#c5362c"); L(o, 0.38, 0.66, 0.312, 0.326, z + 0.085, z + 0.097, INOX)
    with o.en(-0.62, 0.16, 0.92):                                                    # prensa
        L(o, -0.07, 0.07, -0.10, 0.10, 0, 0.05, "satinado", GRAFITO); L(o, -0.08, 0.08, -0.02, 0.03, 0.05, 0.13, "satinado", AZUL); L(o, -0.08, 0.08, 0.075, 0.115, 0.05, 0.13, "satinado", AZUL)
        with acostado(o, 0, 0.115, 0.08, "+y"): o.cilindro(0.014, 0.12, INOX, 8)
        o.tubo([(-0.08, 0.225, 0.08), (0.08, 0.225, 0.08)], 0.006, INOX, 6)
    for i, (x, c) in enumerate(((-0.30, "#c9b27a"), (-0.18, "#8fa6ad"), (-0.06, "#c9b27a"))):       # frascos de tornillos y un trapo doblado
        with o.en(x, -0.20, 0.92): o.cilindro(0.045, 0.10, "satinado", 12, c); 
        with o.en(x, -0.20, 1.02): o.cilindro(0.047, 0.016, "satinado", 12, ROJO)
    L(o, 0.30, 0.52, -0.05, 0.13, 0.92, 0.945, "textil", "#d8cfbd", r=0.008)
    for i in range(3): L(o, -0.60 + i * 0.36, -0.32 + i * 0.36, -0.22, 0.14, 0.23, 0.38, "satinado", ("#3e7d52", "#1f5f9e", "#c98a1c")[i], r=0.012)


def _pila(o, x, y, z, n, w=0.36, d=0.26, h=0.032, c="#f6f3ea"):
    """Toallas dobladas, una sobre otra; el lomo redondo queda al frente y ninguna cae igual."""
    for i in range(n):
        with o.en(x + 0.006 * math.sin(i * 2.3 + x * 7), y + 0.005 * math.cos(i * 1.7), z + i * h, rz=2.0 * math.sin(i * 3.1 + x)):
            o.caja(w, d, h - 0.002, "textil", c if (i + int(x * 10)) % 7 else "#e6dcc8", r=0.012 if i == n - 1 else 0.0)


@objeto("maq_mesa_doblado", "Mesa de doblado con toallas y sábanas", "lavandería", medidas=(2.40, 1.02, 1.34), donde="lavandería del patio de servicio", max_tris=2600)
def maq_mesa_doblado(o):
    L(o, -1.20, 1.20, -0.50, 0.50, 0.86, 0.90, "satinado", "#f1ede2", r=0.008)
    for sx in (-1, 1):
        for sy in (-1, 1): L(o, sx * 1.12 - 0.025, sx * 1.12 + 0.025, sy * 0.43 - 0.025, sy * 0.43 + 0.025, 0, 0.86, INOX)
    L(o, -1.12, 1.12, -0.43, 0.43, 0.26, 0.285, INOX)
    for x, n in ((-0.98, 11), (-0.58, 13), (-0.18, 8)): _pila(o, x, -0.26, 0.90, n)
    for x, n in ((0.42, 6), (0.90, 9)): _pila(o, x, -0.20, 0.90, n, 0.44, 0.40, 0.026)
    with o.en(0.30, 0.24, 0.90): o.caja(0.62, 0.34, 0.012, "textil", "#f6f3ea", r=0.004)               # la que se está doblando
    with o.en(0.18, 0.24, 0.912): o.caja(0.34, 0.33, 0.014, "textil", "#f6f3ea", r=0.005)
    for x, n in ((-0.80, 12), (-0.30, 10), (0.22, 12), (0.74, 9)): _pila(o, x, 0.0, 0.285, n, 0.42, 0.52, 0.036)


@objeto("maq_carro_ropa", "Carro de ropa blanca", "lavandería", medidas=(0.98, 0.64, 1.00), donde="lavandería del patio de servicio", max_tris=1260)
def maq_carro_ropa(o):
    for sx in (-1, 1):
        for sy in (-1, 1):
            with acostado(o, sx * 0.40 - 0.015, sy * 0.24, 0.055, "+x"): o.cilindro(0.055, 0.03, "mate", 12, NEGRO, fondo=True)
            o.tubo([(sx * 0.44, sy * 0.27, 0.11), (sx * 0.47, sy * 0.30, 0.86)], 0.013, INOX, 7)
    L(o, -0.45, 0.45, -0.28, 0.28, 0.10, 0.125, INOX)
    o.malla([(-0.43, -0.26, 0.13), (0.43, -0.26, 0.13), (0.43, 0.26, 0.13), (-0.43, 0.26, 0.13), (-0.465, -0.295, 0.84), (0.465, -0.295, 0.84), (0.465, 0.295, 0.84), (-0.465, 0.295, 0.84)],
            [(0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)], "textil", "#cdbf9f", 5)          # bolsa de lona
    o.tubo([(-0.47, -0.30, 0.85), (0.47, -0.30, 0.85), (0.47, 0.30, 0.85), (-0.47, 0.30, 0.85)], 0.015, INOX, 7, cerrado=True)
    for i, (x, y, r, z) in enumerate(((-0.24, -0.08, 0.20, 0.76), (0.02, 0.09, 0.22, 0.78), (0.26, -0.06, 0.19, 0.76), (-0.10, -0.14, 0.15, 0.82), (0.16, 0.14, 0.15, 0.82), (-0.30, 0.13, 0.15, 0.77))):
        with o.en(x, y, 0): o.esfera(r, "textil", 12, 7, "#f4f1e8" if i % 3 else "#e4dcc9", sz=0.62, z=z)


# ── Puertas de servicio ────────────────────────────────────────────────────────────────────────────────────────────────
BISAGRAS, PERNO_Y = 5, 0.036                                       # cinco por hoja; el perno va delante del paño y sobre él gira la hoja (usos_tabla.js: `eje`)
NAVE = dict(w=0.915, x=0.4625, perno=0.926)                        # hoja de cuarto de máquinas: ancho, centro y dónde cae su perno


def alturas_bisagra(h): return [0.20 + (h - 0.42) * i / (BISAGRAS - 1) for i in range(BISAGRAS)]


def hoja_celosia(o, w, h, x=0.0, bisagra=-1, listones=9, teca="#a8744a", perno=0.448, chapa=True):
    """Hoja de listones de teca con marco, cinco bisagras macizas y chapa de cinco pernos (o su cerradero, si es la hoja pasiva); viendo a +Y."""
    for sx in (-1, 1): L(o, x + sx * w / 2 - (0.07 if sx > 0 else 0), x + sx * w / 2 + (0.07 if sx < 0 else 0), -0.022, 0.022, 0.03, h, "madera_obj", teca)
    for z in (0.03, h * 0.47, h - 0.09): L(o, x - w / 2 + 0.07, x + w / 2 - 0.07, -0.020, 0.020, z, z + 0.09, "madera_obj", teca)
    p = (w - 0.14) / listones
    for i in range(listones): L(o, x - w / 2 + 0.07 + p * i + p * 0.16, x - w / 2 + 0.07 + p * i + p * 0.84, -0.010, 0.010, 0.12, h - 0.09, "madera_obj", "#b4835a" if i % 2 else teca)
    canto = x + bisagra * w / 2
    for z in alturas_bisagra(h):                                       # placa atornillada a la hoja y barril de tres nudillos con su perno
        a, b = sorted((canto - bisagra * 0.060, bisagra * perno)); L(o, a, b, 0.022, 0.029, z - 0.065, z + 0.065, "satinado", GRAFITO)
        with o.en(bisagra * perno, PERNO_Y, z - 0.065):
            for k in range(3):
                with o.en(0, 0, k * 0.044): o.cilindro(0.0145, 0.042, "satinado", 9, GRAFITO if k != 1 else GRIS, fondo=True)
            with o.en(0, 0, -0.008): o.cilindro(0.008, 0.146, INOX, 8, fondo=True)
        for dz in (-0.042, 0.042):
            with acostado(o, canto - bisagra * 0.044, 0.029, z + dz, "+y"): o.cilindro(0.006, 0.002, INOX, 6)
    libre = -bisagra; xc = x + libre * w / 2; xj = xc - libre * 0.035
    if not chapa:                                                      # hoja pasiva: cerradero con sus cinco cajas, y jaladera
        cerradero(o, xc, libre, h)
        for s in (-1, 1): o.tubo([(xj, s * 0.022, 0.92), (xj, s * 0.062, 0.94), (xj, s * 0.062, 1.10), (xj, s * 0.022, 1.12)], 0.009, "satinado", 6, NEGRO)
        return
    for s in (-1, 1):                                                  # escudo, manija de palanca y cilindro de llave, por los dos lados
        L(o, xj - 0.027, xj + 0.027, *sorted((s * 0.022, s * 0.028)), 0.90, 1.17, "satinado", GRAFITO, r=0.003)
        with acostado(o, xj, s * 0.028, 1.09, "+y" if s > 0 else "-y"): o.cilindro(0.015, 0.012, INOX, 12); o.cilindro(0.008, 0.046, INOX, 8)
        o.tubo([(xj, s * 0.070, 1.09), (xj - libre * 0.030, s * 0.074, 1.09), (xj - libre * 0.125, s * 0.070, 1.086)], 0.009, INOX, 8)
        with acostado(o, xj, s * 0.028, 0.96, "+y" if s > 0 else "-y"): o.cilindro(0.013, 0.007, "laton", 12)
        L(o, xj - 0.0015, xj + 0.0015, *sorted((s * 0.0352, s * 0.0358)), 0.955, 0.966, "satinado", NEGRO)
    L(o, *sorted((xc, xc + libre * 0.002)), -0.015, 0.015, 0.86, 1.21, INOX)
    for k in range(5):                                                 # los cinco pernos del cerrojo
        with acostado(o, xc, 0, 0.895 + k * 0.070, "+x" if libre > 0 else "-x"): o.cilindro(0.0085, 0.016, INOX, 8)


def cerradero(o, xc, hacia, h):
    """Placa donde entran los cinco pernos, en el canto xc; `hacia` = el lado al que mira."""
    L(o, *sorted((xc, xc + hacia * 0.002)), -0.017, 0.017, 0.85, 1.22, INOX)
    for k in range(5): L(o, *sorted((xc + hacia * 0.002, xc + hacia * 0.0026)), -0.0095, 0.0095, 0.8855 + k * 0.070, 0.9045 + k * 0.070, "satinado", NEGRO)


def herraje_marco(o, h, lados, perno, poste, y):
    """Lo que se queda en el poste cuando la hoja gira: la otra placa de cada bisagra. `poste` = canto del poste; `y` = su paño."""
    for s in lados:
        for z in alturas_bisagra(h):
            a, b = sorted((s * perno, s * (poste + 0.050))); L(o, a, b, y, y + 0.007, z - 0.065, z + 0.065, "satinado", GRAFITO)
            for dz in (-0.042, 0.042):
                with acostado(o, s * (poste + 0.034), y + 0.007, z + dz, "+y"): o.cilindro(0.006, 0.002, INOX, 6)


def marco_patio(o): herraje_marco(o, 2.03, (-1,), 0.448, 0.455, 0.035); cerradero(o, 0.455, -1, 2.03)


def marco_nave(o): herraje_marco(o, 2.48, (-1, 1), NAVE["perno"], 0.93, 0.030)


@objeto("maq_puerta_patio", "Puerta de celosía del patio de máquinas", "herrajes", medidas=(0.97, 0.16, 2.03), donde="entrada de cada patio de servicio", max_tris=1960)
def maq_puerta_patio(o):
    hoja_celosia(o, 0.88, 2.03); marco_patio(o)


@objeto("maq_puerta_nave", "Puerta doble de cuarto de máquinas", "herrajes", medidas=(1.97, 0.16, 2.48), donde="naves del patio de servicio y cuarto de bombas de la alberca", max_tris=3400)
def maq_puerta_nave(o):
    for s in (-1, 1): hoja_celosia(o, NAVE["w"], 2.48, x=s * NAVE["x"], bisagra=s, perno=NAVE["perno"], chapa=s > 0)
    marco_nave(o)


def interior_centro(o):
    """Lo que se ve al abrir un centro de carga: fondo galvanizado, barras de cobre, dos filas de pastillas y la lista de circuitos."""
    L(o, -0.195, 0.195, -0.055, -0.050, 0.015, 0.605, "satinado", "#c9ccca")
    for x in (-0.05, 0.05): L(o, x - 0.006, x + 0.006, -0.050, -0.040, 0.05, 0.57, "cobre")
    for sx in (-1, 1):
        for i in range(8):
            z = 0.075 + i * 0.056
            L(o, sx * 0.055 - 0.040, sx * 0.055 + 0.040, -0.050, 0.012, z, z + 0.050, "satinado", NEGRO)
            L(o, sx * 0.055 - 0.012, sx * 0.055 + 0.012, 0.012, 0.026, z + 0.016, z + 0.034, "satinado", ROJO if (i * 3 + sx) % 11 == 0 else HUESO)
        for i in range(5): o.tubo([(sx * 0.10, -0.03, 0.09 + i * 0.1), (sx * 0.16, -0.02, 0.12 + i * 0.1), (sx * 0.165, -0.02, 0.57)], 0.004, "satinado", 3, (ROJO, AZUL, NEGRO, VERDE, "#e6e5de")[i])


def puerta_centro(o):
    """La puerta del centro de carga, con la lista de circuitos pegada por dentro."""
    L(o, -0.198, 0.198, 0.040, 0.048, 0.010, 0.610, "satinado", "#c2c6c5"); L(o, 0.150, 0.176, 0.048, 0.056, 0.27, 0.35, "satinado", NEGRO)
    with o.en(0, 0.0395, 0, rz=180): rot(o, "circuitos", 0.24, 0.32, 0, 0, 0.18)
