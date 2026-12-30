# RLR · Isla La Encantada — Ricardo López Reyero
# Familia BEBIDAS. No se modelan aquí: cada una es un renglón de data/bebidas.json y la web la tornea con su nivel (js/objetos/bebidas_*.js).
# Este archivo las registra para que los conjuntos puedan ponerlas —c.pon("mojito", x, y, z)— y quede apuntado su lugar en usos.json,
# y escribe la copia compacta que baja la página.   <python> herramientas/objetos/fabrica_objetos.py --familia bebidas
import json

import lib

_RLR = "Ricardo López Reyero"
TABLA = lib.RAIZ / "data" / "bebidas.json"
SALIDA = lib.RAIZ / "web" / "mundo" / "datos" / "bebidas.json"
LUGARES = {"bar": "barra", "playa": "bar de playa", "alberca": "albercas", "restaurante": "restaurante", "villa": "villas", "yate": "yates", "cuarto": "habitaciones", "spa": "spa"}
DATOS = json.loads(TABLA.read_text())


def _nada(o):
    """El lugar queda apartado; no lleva geometría."""


for _b in DATOS["bebidas"]:
    lib.objeto(_b["id"], _b["nombre"], _b["grupo"], donde=", ".join(LUGARES[z] for z in _b["zonas"]), familia="bebidas", vivo=True)(_nada)


def escribe():
    SALIDA.write_text(json.dumps(DATOS, ensure_ascii=False, separators=(",", ":")) + "\n")
    return SALIDA.stat().st_size
