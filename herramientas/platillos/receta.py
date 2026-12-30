# RLR · Isla La Encantada — Ricardo López Reyero
# El registro de platillos. No se corre: cada receta de cocina_*.py se anota aquí con @platillo y fabrica.py las recorre.
#   @platillo("id", "Nombre", clase="fuerte", sirve="comida cena", mano=True, vapor=True)
#   def id(p, e): …          p = la mesa de trabajo (masa.Plato) · e = 0 entero, 1, 2, 3 lo que ya se comió, 4 vacío
# clase: fuerte, entrada, sopa, desayuno, postre, centro, botana, crudo · sirve: a qué horas se ofrece · mano: se come con la mano
_RLR = "Ricardo López Reyero"
PLATILLOS = {}


def platillo(ident, nombre, clase="fuerte", sirve="comida cena", mano=False, vapor=False):
    def deco(fn): PLATILLOS[ident] = dict(nombre=nombre, clase=clase, sirve=sirve, mano=mano, vapor=vapor, fn=fn); return fn
    return deco
