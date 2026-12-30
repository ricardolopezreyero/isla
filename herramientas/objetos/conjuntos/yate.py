# RLR · Isla La Encantada — Ricardo López Reyero
# Conjuntos de la familia YATE. Marcos: `yate_nombre` origen en el peto, al pie del letrero (mide 3.0 × 0.68 m), +Y hacia quien lo lee; los de barra y
# consola, origen en el canto de quien se acerca, +Y hacia el otro lado; de piso → en el piso.
from lib import OBJETOS, conjunto

_RLR = "Ricardo López Reyero"


@conjunto("yate_nombre", "Nombre del yate en la popa", variantes="ABCDEFG", radio=150, esencial=True, donde="peto de popa; la letra la da cada yate en data/mundo.json")
def yate_nombre(c, var):
    c.pon("yate_nombre_" + var.lower(), 0, 0, 0)


@conjunto("yate_bienvenida", "Llegada al yate", variantes="A", radio=34, esencial=True, donde="en el muelle, al pie de la pasarela; +Y hacia quien llega")
def yate_bienvenida(c, var):
    c.pon("yate_canasta_zapatos", 0, 0.05, 0); c.pon("sandalias_mar", -0.03, 0.04, 0.09, rz=20, rx=18); c.pon("sandalias_cuero", 0.05, 0.08, 0.13, rz=-60, rx=-14)


@conjunto("yate_tapete", "Tapete de bienvenida a bordo", variantes="A", radio=30, esencial=True, donde="en el muelle, frente a la pasarela; +Y hacia quien llega")
def yate_tapete(c, var):
    c.pon("yate_tapete_bordo", 0, 0, 0)


@conjunto("yate_mariscos", "Torre de mariscos, caviar y champaña", variantes="AB", radio=26, esencial=True, donde="barra o mesa de cubierta; origen al centro; ocupa 1.3 × 0.4 m")
def yate_mariscos(c, var):
    c.pon("yate_torre_mariscos", 0, 0, 0); s = 1 if var == "A" else -1
    c.pon("yate_caviar", s * 0.40, 0.02, 0, rz=0 if s > 0 else 180); c.pon("hielera", -s * 0.42, 0.04, 0); c.pon("botella_espumoso", -s * 0.42, 0.04, 0.05, rx=12, rz=-30)
    for i, x in enumerate((-0.62, -0.60, -0.24)): c.pon("copa_espumoso_servida" if i < 2 else "copa_flauta", s * x, -0.10 + 0.09 * (i % 2), 0)
    c.pon("servilleta_coctel", s * 0.62, -0.06, 0, rz=15)


@conjunto("yate_puente", "Lo que tiene a la mano el capitán", variantes="AB", radio=12, donde="repisa de la consola del puente; origen al centro del canto, +Y hacia proa")
def yate_puente(c, var):
    s = 1 if var == "A" else -1
    c.pon("yate_bitacora", s * 0.95, 0.15, 0, rz=s * -6, s=0.8); c.pon("binoculares", -s * 0.80, 0.14, 0, rz=30); c.pon("yate_radio_vhf", -s * 1.25, 0.18, 0, rz=180); c.pon("cafe_servido", s * 1.35, 0.14, 0, rz=20)


@conjunto("yate_juguetes", "Propulsor submarino y visores", variantes="AB", radio=24, donde="de piso, en el club de playa; +Y al frente")
def yate_juguetes(c, var):
    c.pon("yate_propulsor", 0, 0, 0, rz=0); c.pon("villa_visor_snorkel", 0.42, 0.1, 0, rz=-20) if var == "A" else c.pon("villa_aletas_buceo", 0.46, 0.0, 0, rz=10)


@conjunto("yate_seguridad", "Extintor en su lugar", variantes="A", radio=10, donde="muro del pasillo; origen en el muro a 0.5 m del piso, +Y al frente")
def yate_seguridad(c, var):
    c.pon("yate_extintor", 0, 0, 0)


@conjunto("yate_puesto", "Puesto de gala a bordo", variantes="ABCD", radio=30, esencial=True,
          donde="mesa con mantel del yate; origen al centro del plato, el comensal en −Y (A oro y marino, B plata y turquesa, C bronce y brasa, D dorado y coral); necesita 64 cm de ancho")
def yate_puesto(c, var):
    j = {"A": "oro", "B": "plata", "C": "bronce", "D": "coral"}[var]; pie = -0.140; p = lambda id_, *a, **k: c.pon(f"yate_{id_}_{j}", *a, **k)
    p("individual", 0.012, -0.015, 0); z = 0.0016; p("bajoplato", 0, 0, z); p("plato_gala", 0, 0, z + 0.0048); p("servilleta_aro", 0, -0.010, z + 0.0115)
    p("tenedor", -0.192, pie + 0.106, z, s=1.08); p("tenedor_entrada", -0.232, pie + 0.093, z, s=1.08); p("cuchillo", 0.190, pie + 0.120, z, s=1.06); p("cuchillo_entrada", 0.220, pie + 0.105, z, s=1.06); p("cuchara", 0.262, pie + 0.098, z, s=1.08)
    p("cuchara_postre", 0.0, 0.190, 0, rz=90, s=1.1)
    p("copa_agua", 0.105, 0.225, 0); p("copa_vino", 0.185, 0.180, 0); p("copa_brindis", 0.255, 0.125, 0); p("portatarjeta", -0.150, 0.215, 0)


@conjunto("yate_centro", "Centro de mesa a bordo", variantes="ABC", radio=26, esencial=True, donde="mesa del yate, sobre el camino del propio mantel (el largo en X); origen al centro")
def yate_centro(c, var):
    p = lambda id_, *r, **k: c.pon("villa_" + id_ if "villa_" + id_ in OBJETOS else id_, *r, **k)      # el centro largo de las villas, sin su camino
    p("centro_flores_bajo" if var != "C" else "cuenco_madera", 0, 0, 0)
    for s in (-1, 1):
        if var == "A": p("candelabro_triple", s * 0.62, 0, 0)
        elif var == "B":
            for k in (0, 1): p("vela_fanal", s * (0.55 + 0.2 * k), 0.03 * (1 - 2 * k), 0)
        else: p("velas_pilar", s * 0.55, 0, 0, rz=40 * s)
    p("salero", 0.98, 0.05, 0); p("pimentero", 0.98, -0.05, 0)
