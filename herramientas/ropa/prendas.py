# RLR · Isla La Encantada — Ricardo López Reyero
# Los cortes de la tienda: la hoja de medidas de cada prenda. Agregar un corte es agregar aquí una receta y correr cose.py;
# sus telas, colores, nombre y precio van en data/ropa.json. Medidas en metros, contadas desde los huesos del cuerpo (h: cintura, cadera, rodilla…).
import numpy as np

import borda as B
from corte import suave
from cuerpo import Cuerpo

_RLR = "Ricardo López Reyero"
TORSO, ESP, MANGAS, FRENTES, TODAS, PIERNAS = (0,), (1,), (2, 3), (0,), tuple(range(8)), (4, 5, 6, 7)


# ── Piezas que se repiten ────────────────────────────────────────────────────────────────────────────────────────────
def orilla(an=0.02, slot=None, al=0.0007, doble=True): return ("orilla", TODAS, an, al, (an - 0.0025, an - 0.007) if doble else (an - 0.0025,), slot)
def botones(M, t, x, ys, r=0.0058, slot=B.METAL, frente=True):
    """Botones sobre la línea x del frente, a esas alturas."""
    p, n = t["p"], t["n"]; L = []
    for y in ys:
        k = (p[:, 2] > M.c.torso.centro(y)[1]) if frente else np.ones(len(p), bool); k = np.flatnonzero(k & (abs(p[:, 0] - x) < 0.03)); i = k[np.argmin(np.hypot(p[k, 0] - x, p[k, 1] - y))]; q, tt = B.boton(p[i], n[i], r); L.append((q, tt, slot))
    return L
def tapeta(y0, y1, w=0.016, slot=None): return ("caja", TORSO, -w, w, y0, y1, 0.0011, slot)
def bolsa(k, u, v, w=0.06, a=0.07): return ("caja", (k,), u - w, u + w, v - a, v + a, 0.0010, None)
def pretina(y0, al=0.036): return ("caja", (0, 1), -1, 1, y0 - al, y0 + 0.02, 0.0012, None)
def costados(y0, y1): return [("linea", (k,), 0, y0, 0, y1, ()) for k in ()]


def holg(h, cad, cin, ax, hom=0.006): return [(0, cad), (h["cadera"], cad), (h["cintura"], cin), (h["axila"] - 0.06, ax), (h["hombro"], hom), (2, hom)]


def jeans_trazos(h, ci, ba, caqui=False):
    """Pretina, bragueta, bolsas y costuras de un pantalón."""
    T = [pretina(ci), ("linea", TORSO, 0.0, h["entrepierna"] + 0.01, 0.0, ci - 0.036, (0.022,)), ("linea", TORSO, 0.075, ci - 0.036, 0.155, ci - 0.125, (-0.003, -0.009)), ("linea", TORSO, -0.155, ci - 0.125, -0.075, ci - 0.036, (-0.003, -0.009)), ("linea", ESP, 0, h["entrepierna"], 0, ci - 0.036, (0.003, 0.009)), orilla(0.018 if not caqui else 0.03)]
    if caqui: T += [("linea", ESP, s * 0.075 - 0.055, ci - 0.095, s * 0.075 + 0.055, ci - 0.095, ()) for s in (-1, 1)] + [("filo", PIERNAS, 0.0, ba, h["entrepierna"] + 0.05, 0.0035)]
    else: T += [("linea", ESP, 0, ci - 0.085, 0.17, ci - 0.060, (0.003, 0.009)), ("linea", ESP, -0.17, ci - 0.060, 0, ci - 0.085, (0.003, 0.009))] + [bolsa(1, s * 0.082, ci - 0.155, 0.058, 0.064) for s in (-1, 1)]
    return T


# ── Mujer ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
def _pareja(h, s):
    """Lo que hay para los dos, con las medidas de cada quien."""
    f = s == "f"; ca, ci, ax, ho, ro, en, to, cu = (h[k] for k in ("cadera", "cintura", "axila", "hombro", "rodilla", "entrepierna", "tobillo", "cuello")); L = []
    def pon(id, capas, ocupa, **mas): L.append(dict(id=id, capas=capas, ocupa=ocupa, **mas))
    camisa = dict(holgura=holg(h, .032, .036, .020), recta=.75, manga=.96, manga_h=(.016, .026), escote=dict(ancho=.066, frente=.055, atras=.012), bajo=ca - .05, bajo_curva=.035, suelta=1.0, trazos=[tapeta(ca - .12, cu - .05), orilla(.010), bolsa(0, .085, ax - .055, .046, .054), ("linea", ESP, -.2, ho - .045, .2, ho - .045, (.003,)), ("orilla", MANGAS, .060, .0012, (.056, .004), None)])
    def ad_camisa(y0, y1, n=7, **k):
        def f(M, t): a = t[-1]; q, tt = B.cuello_camisa(a["p"], a["t"], M, **k); return [(q, tt, B.TELA)] + botones(M, a, 0.0, np.linspace(y0, y1, n))
        return f
    pon("playera", [dict(holgura=holg(h, .026, .030, .016), recta=.75, manga=.34, manga_h=(.010, .022), escote=dict(ancho=.076, frente=.066, atras=.018), bajo=ca - .045, suelta=.9, trazos=[orilla(.020), ("canale", TORSO + ESP, .018, .0035)])], ["arriba"])
    pon("camisa_lino", [camisa], ["arriba"], adornos=ad_camisa(ca - .06, cu - .085))
    pant = lambda **k: dict(holgura=holg(h, .012, .010, .010), pierna=[(0, .026), (ro, .018), (en, .014)], cae=1, arriba=ci - .035, bajo=to - .03, suelta=.85, solo_abajo=True, **k)
    pon("jeans", [pant(trazos=jeans_trazos(h, ci - .035, to - .03))], ["abajo"], adornos=lambda M, t: botones(M, t[-1], 0, [ci - .053], .0085))
    if f:
        pon("vestido_lino", [dict(holgura=holg(h, .016, .012, .006, .004), holgura_falda=.016, falda=dict(vuelo=[(0, 0), (.1, .016), (.5, .12)], ondas=[(7, .010, .4), (11, .005, 1.3)]), sisa=dict(hombro=.100, baja=.0), escote=dict(ancho=.082, frente=.13, atras=.06, p=1.25), bajo=ro + .03, suelta=.8, trazos=[orilla(.022), ("linea", (0, 1), -1, ci - .01, 1, ci - .01, (.003,))])], ["arriba", "abajo"])
        pon("traje_entero", [dict(pegada=True, minimo=.0018, holgura=[(0, .0024), (2, .0024)], sisa=dict(hombro=.098, baja=.012, entra=.022), escote=dict(ancho=.080, frente=.135, atras=.25), bajo=en - .014, pernera=(.145, 1.05, 2.3), suelta=.12, solo_abajo=True, trazos=[orilla(.009, doble=False)])], ["arriba", "abajo"])
    return L


def CORTES(s):
    c = Cuerpo(s); return _pareja(c.h, s)
