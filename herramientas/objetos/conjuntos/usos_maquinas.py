# RLR · Isla La Encantada — Ricardo López Reyero
# Piezas de USO de lo de servicio: lo que aparece al abrir un centro de carga o una puerta de cuarto de máquinas (ver usos.py).
#   python3 herramientas/objetos/fabrica_objetos.py --familia usos
from familias.maquinas_electrico import NAVE, hoja_celosia, interior_centro, marco_nave, marco_patio, puerta_centro
from lib import conjunto

_RLR = "Ricardo López Reyero"


@conjunto("uso_tablero_hueco", "Interior del centro de carga", radio=8, donde="aparece al abrir un centro de carga")
def uso_tablero_hueco(c, var):
    interior_centro(c)


@conjunto("uso_tablero_puerta", "Puerta del centro de carga", radio=8, donde="gira sobre su bisagra izquierda al abrir el centro de carga")
def uso_tablero_puerta(c, var):
    puerta_centro(c)


@conjunto("uso_puerta_patio", "Hoja de la puerta del patio", radio=16, donde="gira al abrir el patio de máquinas")
def uso_puerta_patio(c, var):
    hoja_celosia(c, 0.88, 2.03)


@conjunto("uso_puerta_nave_izq", "Hoja izquierda del cuarto de máquinas", radio=16, donde="gira al abrir una nave")
def uso_puerta_nave_izq(c, var):
    hoja_celosia(c, NAVE["w"], 2.48, x=-NAVE["x"], bisagra=-1, perno=NAVE["perno"], chapa=False)


@conjunto("uso_puerta_nave_der", "Hoja derecha del cuarto de máquinas", radio=16, donde="gira al abrir una nave")
def uso_puerta_nave_der(c, var):
    hoja_celosia(c, NAVE["w"], 2.48, x=NAVE["x"], bisagra=1, perno=NAVE["perno"])


@conjunto("uso_marco_patio", "Herraje del poste de la puerta del patio", radio=16, donde="se queda en su lugar mientras la hoja gira")
def uso_marco_patio(c, var):
    marco_patio(c)


@conjunto("uso_marco_nave", "Herraje de las pilastras del cuarto de máquinas", radio=16, donde="se queda en su lugar mientras las hojas giran")
def uso_marco_nave(c, var):
    marco_nave(c)
