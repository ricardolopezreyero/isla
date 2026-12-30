# RLR · Isla La Encantada — Ricardo López Reyero
# Familia PLATILLOS. No se modelan aquí: cada plato se amasa, con sus cinco estados, en herramientas/platillos/ y lo dibuja js/objetos/capa_platillos.js.
# Este archivo los registra para que los conjuntos puedan ponerlos —c.pon("burger_wagyu", x, y, z)— y quede apuntado su lugar en usos.json.
#   <python> herramientas/objetos/fabrica_objetos.py --familia platillos      (después de herramientas/platillos/fabrica.py)
import json

import lib

_RLR = "Ricardo López Reyero"
GRUPO = {"fuerte": "platos fuertes", "entrada": "entradas y tacos", "crudo": "del mar, en frío", "sopa": "sopas", "desayuno": "desayunos", "postre": "postres", "centro": "para compartir", "botana": "para compartir"}


def _nada(o):
    """El lugar queda apartado; no lleva geometría."""


for _id, _p in json.loads((lib.RAIZ / "web/mundo/modelos/platillos/platillos.json").read_text()).items():
    _c = _p["caja"]
    lib.objeto(_id, _p["nombre"], GRUPO[_p["clase"]], medidas=[round((_c[k + 3] - _c[k]) * 100, 1) for k in range(3)], max_tris=max(_p["tris"]), familia="platillos", vivo=True,
               donde="mesas de " + " y ".join(_p["sirve"].replace("comida", "mediodía").replace("cena", "noche").replace("desayuno", "mañana").split()))(_nada)
