# RLR · Isla La Encantada — Ricardo López Reyero
# Las salas de la colección: un archivo por tema, una función por escultura. Aquí ninguna forma se repite: si dos piezas se
# parecen, sobra una. Para agregar otra: escribe su función en la sala que le toque, con su ficha arriba, y corre
#   python herramientas/arte/esculturas.py <id>
# y luego  python3 herramientas/arte/reparto.py  para que encuentre su lugar en la isla.
from importlib import import_module

_RLR = "Ricardo López Reyero"
SALAS = ["mar", "selva", "figuras", "numeros", "viento", "agua_y_sol", "barro_y_madera"]
CATALOGO = []


def obra(id, titulo, materia, talla, alto, idea, tema=""):
    """La ficha. materia: una de MATERIAS en capa_arte.js, sola o con acento («basalto+agua») · talla: G jardín, M pedestal,
    C mesa o repisa · alto en metros · idea: la frase que se lee en la cédula · tema: a qué lugares les va (ver reparto.py)."""
    def apunta(f):
        CATALOGO.append(dict(id=id, t=titulo, m=materia, talla=talla, alto=alto, idea=idea, tema=tema, f=f, sala=f.__module__.split(".")[-1])); return f
    return apunta


def todas():
    if not CATALOGO:
        for s in SALAS: import_module(f"salas.{s}")
    return CATALOGO
