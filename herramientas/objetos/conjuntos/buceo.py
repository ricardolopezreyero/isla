# RLR · Isla La Encantada — Ricardo López Reyero
# Conjuntos de BUCEO: el equipo ya acomodado en su teca. Origen en el piso, al centro del mueble; +Y es el lado desde donde se toma.
# Los pone web/mundo/js/mar/capa_buceo.js según su tabla de estaciones.
from lib import conjunto

_RLR = "Ricardo López Reyero"


@conjunto("buceo_equipos", "Tres equipos de buceo en su rack", variantes="A", radio=70, esencial=True, donde="tarima de buceo")
def buceo_equipos(c, var):
    c.pon("buceo_rack", 0, 0, 0)
    for k, x in enumerate((-0.60, 0, 0.60)):
        c.pon("buceo_chaleco", x, -0.01, 0.19, rz=(2, -3, 1)[k])


@conjunto("buceo_trajes", "Cinco trajes colgados y su barra", variantes="A", radio=70, esencial=True, donde="tarima de buceo")
def buceo_trajes(c, var):
    c.pon("buceo_barra", 0, 0, 0)
    for k in range(5):
        c.pon("buceo_traje", -0.70 + k * 0.35, 0, 1.787, rz=(62, 58, 64, 60, 57)[k])


@conjunto("buceo_repisas", "Aletas, visores y lámparas", variantes="A", radio=60, esencial=True, donde="tarima de buceo")
def buceo_repisas(c, var):
    c.pon("buceo_repisa", 0, 0, 0)
    for k in range(3):
        c.pon("buceo_aletas", -0.50 + k * 0.50, 0.02, 0.145)
    for k in range(5):
        c.pon("buceo_visor", -0.60 + k * 0.30, 0.03, 0.805, rz=(4, -3, 0, 5, -4)[k])
    for k in range(6):
        c.pon("buceo_lampara", -0.60 + k * 0.24, 0.01, 1.145, rz=(3, -2, 4, 0, -4, 2)[k])


@conjunto("buceo_propulsores", "Dos propulsores en su cuna", variantes="A", radio=70, esencial=True, donde="tarima de buceo")
def buceo_propulsores(c, var):
    for x in (-0.36, 0.36):
        c.pon("buceo_cuna", x, 0, 0)
        c.pon("buceo_propulsor", x, 0, 0.455)


@conjunto("buceo_piso", "Tarima de teca con sus faroles", variantes="AB", radio=160, esencial=True, donde="playa (A, con toldo) o roca (B, sin toldo)")
def buceo_piso(c, var):
    c.pon("buceo_tarima", 0, 0, 0)
    if var == "A":
        c.pon("buceo_toldo", 0, 0, 0.12)
    for x in (-2.95, 2.95):
        c.pon("buceo_farol", x, 1.18, 0.16)


@conjunto("buceo_mano", "Propulsor y brazos", variantes="A", radio=10, donde="en las manos de quien bucea; no es ancla de ningún edificio")
def buceo_mano(c, var):
    c.pon("buceo_propulsor", 0, 0, 0); c.pon("buceo_brazos", 0, 0, 0)


