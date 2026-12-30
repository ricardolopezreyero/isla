# RLR · Isla La Encantada — Ricardo López Reyero
# Conjuntos de la familia PUERTA: los coloca kit.puerta (herramientas/estudio/kit.py), uno por uno, según el tamaño de la hoja.
#   puerta_bisagra   eje del perno, a la altura de cada bisagra; +X hacia la hoja, +Y hacia donde abre. Gira con la puerta.
#   puerta_ala       el mismo eje, pero en el marco: no gira
#   puerta_chapa     canto libre de la hoja, a la altura de la manija; la hoja corre hacia −X
#   puerta_contra    jamba de enfrente, a la misma altura; ve hacia −X
#   puerta_unero     canto de una corrediza guardada en el muro
# Variantes: A–D son las tallas; E–H, las mismas para la hoja que abre hacia el otro lado (bisagras) o la que recibe (chapas).
from familias.puerta import bajo
from lib import conjunto

_RLR = "Ricardo López Reyero"
OCHO = "ABCDEFGH"


def _pon(c, id_, cabeza=False): c.pon(id_, 0, 0, bajo(id_) if cabeza else -bajo(id_), rx=180 if cabeza else 0)


def _par(c, base, otra, var):
    k = OCHO.index(var); t = "abcd"[k % 4]
    if otra is None: _pon(c, f"{base}_{t}", k > 3)                       # de cabeza queda exactamente su espejo
    else: _pon(c, f"{base if k < 4 else otra}_{t}")


@conjunto("puerta_bisagra", "Bisagra maciza de cinco nudos", variantes=OCHO, radio=13, donde="canto de la puerta")
def puerta_bisagra(c, var): _par(c, "puerta_bisagra", None, var)


@conjunto("puerta_ala", "Ala de la bisagra en el marco", variantes=OCHO, radio=8, donde="jamba")
def puerta_ala(c, var): _par(c, "puerta_ala", None, var)


@conjunto("puerta_chapa", "Chapa con cerrojo de cinco pernos y manija", variantes=OCHO, radio=22, esencial=True, donde="canto libre de la puerta")
def puerta_chapa(c, var): _par(c, "puerta_chapa", "puerta_pasiva", var)


@conjunto("puerta_contra", "Contra de los cinco pernos", variantes="ABCD", radio=9, donde="jamba de la chapa")
def puerta_contra(c, var): _pon(c, f"puerta_contra_{var.lower()}")


@conjunto("puerta_unero", "Uñero de la corrediza", variantes="A", radio=12, donde="canto de la corrediza")
def puerta_unero(c, var): _pon(c, "puerta_unero")
