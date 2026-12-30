# RLR · Isla La Encantada — Ricardo López Reyero
# Conjuntos de la familia BAÑO. Los piden los muebles de kit.py con su parámetro `vestir`.
#
# Marcos locales:
#   lavabo_vestido     centro de la cubierta del lavabo; muro en −Y. Los ovalines quedan en x = ±0.25·largo, así que lo
#                      de en medio vive en |x| < 0.20 y lo de las orillas, a partir de |x| = 0.78
#   toallero_muro, bata_gancho, secadora_muro   muro a la espalda (−Y), a nivel de piso
#   nicho_frascos      repisa del nicho (44 × 7 cm) · banca_regadera: sobre la banca, 55 cm a lo largo de X
#   tapete_regadera    piso, frente a la entrada · cancel_herraje: canto del cristal, +Y hacia adentro de la regadera
#   tina_vestida       centro de la tina a nivel de piso, larga en Y; llave y banquito en +X
#   wc_vestido         eje del sanitario a nivel de piso; muro en −Y
from lib import conjunto
from sombra import junta, viste

_RLR = "Ricardo López Reyero"
V4 = "ABCD"
viste("bano")                                                      # la sombra de cada pliegue y de cada fondo (sombra.py)


@conjunto("lavabo_vestido", "Lavabo doble servido", variantes=V4, radio=11, donde="cubierta del lavabo doble")
def lavabo_vestido(c, var):
    s = 1 if var in "AC" else -1
    c.pon("dosif_jabon", s * -0.135, -0.115, 0, rz=s * -12); c.pon("dosif_crema", s * -0.055, -0.140, 0, rz=s * -4)
    c.pon("toalla_facial_pila", s * 0.115, -0.135, 0, rz=3)
    if var == "A":
        c.pon("amenidades_charola", 0.0, 0.080, 0); c.pon("orquidea_maceta", 0.855, -0.14, 0, s=0.82, rz=40); c.pon("vaso_dientes", -0.86, -0.17, 0)
        c.pon("panuelos_caja", -0.86, 0.02, 0, rz=90, s=0.85)
    elif var == "B":
        c.pon("toallitas_rollo", 0.0, 0.085, 0, s=0.95); c.pon("vela_aromatica", 0.86, -0.02, 0); c.pon("perfumes", 0.86, -0.17, 0, s=0.95); c.pon("espejo_aumento", -0.86, -0.13, 0, rz=-22); c.pon("jabonera_piedra", -0.86, 0.10, 0, rz=88, s=0.9)
    elif var == "C":
        c.pon("neceser", 0.0, 0.085, 0, rz=8, s=0.92); c.pon("vaso_dientes", 0.86, -0.17, 0); c.pon("pasta_dientes", 0.855, -0.02, 0, rz=12); c.pon("frasco_algodon", -0.865, -0.18, 0); c.pon("frasco_cotonetes", -0.865, -0.07, 0); c.pon("peine_cepillo", -0.86, 0.12, 0, s=0.82)
    else:
        c.pon("amenidades_charola", 0.0, 0.085, 0); c.pon("espejo_aumento", 0.88, -0.13, 0, rz=20); c.pon("kit_afeitar", 0.87, 0.06, 0, rz=80); c.pon("toalla_manos_par", -0.92 + 0.04, -0.09, 0, rz=90, s=0.8); c.pon("flor_plumeria", -0.88, -0.09, 0.082)


@conjunto("toallero_muro", "Toallero tibio con toallas", variantes=V4, radio=12, donde="muro del baño (52 cm)")
@junta(celdas=110, fuerza=0.42)
def toallero_muro(c, var):
    if var == "D":                                                 # escalera de teca recargada
        c.pon("escalera_toallas", 0, 0, 0)
        for z, t in ((1.40, "toalla_bano_colgada"), (0.70, "toalla_mar_colgada")):
            c.pon(t, 0, 0.36 - 0.34 * z / 1.75, z, s=0.96)
        return
    c.pon("toallero_barras", 0, 0, 0.55)
    a, b = {"A": ("toalla_bano_colgada", "toalla_manos_colgada"), "B": ("toalla_bano_colgada", "toalla_arena_colgada"), "C": ("toalla_arena_colgada", "toalla_mar_colgada")}[var]
    c.pon(a, 0.0, 0.085, 0.55 + 1.08); c.pon(b, 0.03 if var in "AC" else -0.03, 0.085, 0.55 + 0.50, s=0.9)
    if var == "C":
        c.pon("banco_teca", 0, 0.30, 0); c.pon("toalla_bano_rollo", 0.01, 0.32, 0.44, rz=-5)


@conjunto("bata_gancho", "Bata colgada en el baño", variantes=V4, radio=12, donde="muro del baño, a nivel de piso")
def bata_gancho(c, var):
    c.pon("gancho_doble", 0, 0, 1.72)
    c.pon("bata_blanca" if var in "AC" else "bata_arena", 0, 0.115, 1.735, rz=0, s=0.94)
    c.pon("pantuflas_blancas" if var in "AC" else "pantuflas_arena", 0.0, 0.20, 0, rz={"A": 5, "B": -6, "C": 9, "D": -4}[var])


@conjunto("secadora_muro", "Secadora y teléfono de muro", variantes="A", radio=11, donde="muro junto al lavabo, a nivel de piso")
def secadora_muro(c, var):
    c.pon("secadora_pelo", 0, 0, 1.22)


@conjunto("nicho_frascos", "Frascos del nicho", variantes=V4, radio=10, donde="nicho de la regadera")
def nicho_frascos(c, var):
    for i, f in enumerate(("dosif_champu", "dosif_acond", "dosif_gel")):
        c.pon(f, (-0.155 if var in "AB" else 0.005) + i * 0.075, -0.002, 0.0, rz=(4, -7, 2)[i], s=0.92)
    c.pon("jabonera_piedra", 0.145 if var in "AB" else -0.145, -0.004, 0, s=0.72, rz=0)


@conjunto("banca_regadera", "Banca de la regadera", variantes=V4, radio=10, donde="banca de teca dentro de la regadera")
def banca_regadera(c, var):
    if var in "AC":
        c.pon("toalla_manos_par", -0.12, 0, 0, rz=90, s=0.92); c.pon("esponja_mar", 0.13, 0.02, 0, rz=30)
    else:
        c.pon("toalla_bano_rollo", -0.12, 0, 0, rz=90, s=0.80); c.pon("esponja_mar", 0.06, 0.03, 0, rz=10, s=0.9); c.pon("cepillo_espalda", 0.20, 0, 0, rz=4, s=0.75)


@conjunto("tapete_regadera", "Tapete a la salida de la regadera", variantes=V4, radio=12, donde="piso del baño, frente a la entrada de la regadera")
def tapete_regadera(c, var):
    c.pon("tarima_teca" if var == "D" else "tapete_bano", 0, 0, 0, rz={"B": 2, "C": -2}.get(var, 0))
    if var == "B":
        c.pon("pantuflas_arena", 0.10, 0.02, 0.024, rz=170)


@conjunto("cancel_herraje", "Jalador colgado del cancel", variantes="A", radio=9, donde="canto del cancel de la regadera")
def cancel_herraje(c, var):
    c.pon("jalador_vidrio", 0, 0.004, 0)


@conjunto("tina_vestida", "Tina lista para el baño", variantes=V4, radio=13, donde="tina exenta con banquito")
def tina_vestida(c, var):
    zb = 0.585
    c.pon("puente_tina", 0, 0.18, zb, s=(1.0, 1.0, 1.0))
    if var in "AC":
        c.pon("atril_libro", -0.05, 0.17, zb + 0.024, rz=177); c.pon("copa_blanco_servida", 0.20, 0.20, zb + 0.024); c.pon("vela_aromatica", -0.27, 0.19, zb + 0.024, s=0.9)
    else:
        c.pon("esponja_mar", -0.20, 0.19, zb + 0.024); c.pon("vela_aromatica", 0.0, 0.18, zb + 0.024); c.pon("jabonera_piedra", 0.20, 0.18, zb + 0.024)
    c.pon("toalla_bano_pila", 0.85, 0.03, 0.44, rz=90, s=0.80); c.pon("sales_bano", 0.80, -0.155, 0.44, s=0.95) if var in "AB" else c.pon("flor_hibisco", 0.85, 0.03, 0.63)
    c.pon("tapete_bano", 0.90, -0.66, 0.002, rz=90)
    c.pon("cubeta_toallas", 0.80, 0.68, 0)


@conjunto("wc_vestido", "Alrededor del sanitario", variantes=V4, radio=10, donde="a los lados del sanitario")
def wc_vestido(c, var):
    c.pon("portarrollo_pie", -0.36, 0.20, 0, rz=-24)
    c.pon("escobilla_bano", -0.33, 0.07, 0, s=0.96)
    c.pon("bote_pedal", 0.33, 0.14, 0, rz=-6, s=0.92)
    c.pon("telefono_bano", 0.30, 0, 0.78)
    if var == "B":
        c.pon("revistero_fibra", 0.38, 0.48, 0, rz=90, s=0.9)
    elif var == "D":
        c.pon("bascula", 0.30, 0.52, 0)
