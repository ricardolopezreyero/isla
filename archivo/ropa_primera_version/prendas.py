# RLR · Isla La Encantada — Ricardo López Reyero
# Los cortes de la tienda: la hoja de medidas de cada prenda. Agregar un corte es agregar aquí una receta y correr cose.py;
# sus telas, colores, nombre y precio van en data/ropa.json. Medidas en metros, contadas desde los huesos del cuerpo (h: cintura, cadera, rodilla…).
#   ocupa: qué parte del cuerpo viste (arriba · abajo · pies) · sola: sólo se exhibe, nunca se enseña puesta (la ropa interior)
import numpy as np

import borda as B
from corte import suave
from cuerpo import Cuerpo

_RLR = "Ricardo López Reyero"
TORSO, ESP, MANGAS, TODAS, PIERNAS = (0,), (1,), (2, 3), tuple(range(8)), (4, 5, 6, 7)


# ── Piezas que se repiten ────────────────────────────────────────────────────────────────────────────────────────────
def orilla(an=0.02, slot=None, al=0.0007, doble=True, en=TODAS): return ("orilla", en, an, al, (an - 0.0025, an - 0.007) if doble else (an - 0.0025,), slot)
def botones(M, t, x, ys, r=0.0058, slot=B.METAL, frente=True):
    """Botones sobre la línea x del frente, a esas alturas."""
    p, n = t["p"], t["n"]; L = []
    for y in ys:
        k = (p[:, 2] > M.c.torso.centro(y)[1]) if frente else np.ones(len(p), bool); k = np.flatnonzero(k & (abs(p[:, 0] - x) < 0.03)); i = k[np.argmin(np.hypot(p[k, 0] - x, p[k, 1] - y))]; q, tt = B.boton(p[i], n[i], r); L.append((q, tt, slot))
    return L
def tapeta(y0, y1, w=0.016, slot=None): return ("caja", TORSO, -w, w, y0, y1, 0.0011, slot)
def bolsa(k, u, v, w=0.06, a=0.07): return ("caja", (k,), u - w, u + w, v - a, v + a, 0.0010, None)
def pretina(y0, al=0.036, slot=None): return ("caja", (0, 1), -1, 1, y0 - al, y0 + 0.02, 0.0012, slot)
def raya(k, x0, y0, x1, y1, *p): return ("linea", (k,), x0, y0, x1, y1, p)
def holg(h, cad, cin, ax, hom=0.006): return [(0, cad), (h["cadera"], cad), (h["cintura"], cin), (h["axila"] - 0.06, ax), (h["hombro"], hom), (2, hom)]


def jeans_trazos(h, ci, ba, caqui=False, corto=False):
    """Pretina, bragueta, bolsas y costuras de un pantalón."""
    T = [pretina(ci), raya(0, 0.0, h["entrepierna"] + 0.01, 0.0, ci - 0.036, 0.022), raya(0, 0.075, ci - 0.036, 0.155, ci - 0.125, -0.003, -0.009), raya(0, -0.155, ci - 0.125, -0.075, ci - 0.036, -0.003, -0.009), raya(1, 0, h["entrepierna"], 0, ci - 0.036, 0.003, 0.009), orilla(0.03 if caqui else 0.018)]
    if caqui:
        T += [raya(1, s * 0.075 - 0.055, ci - 0.095, s * 0.075 + 0.055, ci - 0.095) for s in (-1, 1)]
        if not corto: T += [("filo", PIERNAS, 0.0, ba, h["entrepierna"] + 0.05, 0.0035)]
    else: T += [raya(1, 0, ci - 0.085, 0.17, ci - 0.060, 0.003, 0.009), raya(1, -0.17, ci - 0.060, 0, ci - 0.085, 0.003, 0.009)] + [bolsa(1, s * 0.082, ci - 0.155, 0.058, 0.064) for s in (-1, 1)]
    return T


def zapato(tipo):
    """Un par de zapatos hecho alrededor del pie: la suela llega al piso y arriba se corta según el tipo."""
    def f(M, t):
        from maniqui import horma
        return horma(M, tipo)
    return f


def CORTES(s):
    c = Cuerpo(s); h = c.h; f = s == "f"; ca, ci, ax, ho, ro, en, to, cu = (h[k] for k in ("cadera", "cintura", "axila", "hombro", "rodilla", "entrepierna", "tobillo", "cuello")); L = []
    def pon(id, capas, ocupa, adornos=None, **mas): L.append(dict(id=id, capas=capas, ocupa=ocupa, adornos=adornos, **mas))
    A, AB, P = ["arriba"], ["arriba", "abajo"], ["abajo"]

    # ── Recetas de las que salen las demás ──
    def camisa(manga=.96, **k): return {**dict(holgura=holg(h, .032, .036, .020), recta=.75, manga=manga, manga_h=(.016, .026 if manga > .6 else .030), escote=dict(ancho=.066 if f else .074, frente=.055, atras=.012), bajo=ca - .05, bajo_curva=.035, suelta=1.0, trazos=[tapeta(ca - .12, cu - .05), orilla(.010), bolsa(0, .085, ax - .055, .046, .054), raya(1, -.2, ho - .045, .2, ho - .045, .003)] + ([("orilla", MANGAS, .060, .0012, (.056, .004), None)] if manga > .6 else [orilla(.024, en=MANGAS)])), **k}
    def ad_camisa(y0, y1, n=7, slot=B.METAL, **k): return lambda M, t: [(*B.cuello_camisa(t[-1]["p"], t[-1]["t"], M, **k), B.TELA)] + botones(M, t[-1], 0.0, np.linspace(y0, y1, n), slot=slot)
    def pant(anchos=(.026, .018, .014), cin=ci - .035, bajo=to - .03, **k): a, b, d = anchos; return {**dict(holgura=holg(h, .012, .010, .010), pierna=[(0, a), (ro, b), (en, d)], cae=1, arriba=cin, bajo=bajo, suelta=.85, solo_abajo=True), **k}
    def corto(largo, cin, anc=.034, **k): return {**dict(holgura=holg(h, .014, .012, .010), pierna=[(en - .35, anc + .012), (en - .12, anc), (en, .022)], cae=1, cae_desde=en - .03, arriba=cin, bajo=en - largo, suelta=.75, solo_abajo=True), **k}
    bot = lambda y, r=.0085: lambda M, t: botones(M, t[-1], 0, [y], r)
    def falda(vuelo, bajo, ondas=((7, .010, .4), (11, .005, 1.3)), **k): return {**dict(holgura=holg(h, .012, .006, .006, .004), holgura_falda=.014, falda=dict(vuelo=vuelo, ondas=ondas), arriba=ci - .005, bajo=bajo, suelta=.7, solo_abajo=True, trazos=[orilla(.022), pretina(ci - .005, .030)]), **k}
    def vestido(vuelo, bajo, ondas=((7, .010, .4), (11, .005, 1.3)), **k): return {**dict(holgura=holg(h, .016, .012, .006, .004), holgura_falda=.016, falda=dict(vuelo=vuelo, ondas=ondas), sisa=dict(hombro=.100, baja=.0), escote=dict(ancho=.082, frente=.13, atras=.06, p=1.25), bajo=bajo, suelta=.8, trazos=[orilla(.022), ("linea", (0, 1), -1, ci - .01, 1, ci - .01, (.003,))]), **k}
    lyc = lambda y=.0024: [(0, y), (2, y)]
    pegada = lambda **k: {**dict(pegada=True, minimo=.0016, holgura=lyc(), suelta=.12, solo_abajo=True, trazos=[orilla(.009, doble=False)]), **k}
    calza = lambda arriba, k=.10, ade=1.05, atr=2.3, **m: pegada(arriba=arriba, bajo=en - .014, pernera=(k, ade, atr), **m)
    def saco(**k): return {**dict(holgura=holg(h, .030, .026, .026, .013), recta=.55, manga=.985, manga_h=(.019, .022), escote=dict(ancho=.064 if f else .084, frente=cu - .01 - (ci + .035), atras=.006, p=1.15), bajo=ca - .11, bajo_curva=.0, suelta=.42, trazos=[orilla(.020, doble=False), bolsa(0, .105, ca + .035, .060, .018), bolsa(0, -.105, ca + .035, .060, .018), raya(1, 0, ca - .11, 0, cu), raya(0, .065, ax - .060, .145, ax - .046)],
        corte=lambda q, c: np.where((q[:, 2] > 0) & (q[:, 1] < ci + .030), abs(q[:, 0]) - .055 * np.clip((ci + .030 - q[:, 1]) / (ci + .030 - ca + .11), 0, 1) ** 1.7 - .0004, .05)), **k}
    def pechera(**k): return {**dict(slot=B.FORRO, holgura=holg(h, .012, .012, .012, .006), manga=None, sisa=dict(hombro=.125, baja=.03), escote=dict(ancho=.060 if f else .074, frente=.040, atras=.010), bajo=ci + .0, suelta=.15, trazos=[tapeta(ci - .1, cu - .03), orilla(.006, doble=False)]), **k}
    def ad_traje(chal=False, corbata=True, y0=None, botones_=2, ancho=.072, cuello=True):
        y0 = y0 or ci + .030
        def f(M, t):
            sa, ca_ = t[-1], t[-2]; A = []
            for q in B.solapa(sa["p"], sa["t"], M, y0, ancho, chal=chal): A.append((*q, B.VIVO if chal else B.TELA))
            A += botones(M, sa, 0.0, [y0 - .012 - .085 * i for i in range(1 if chal else botones_)], .0085, B.VIVO if chal else B.METAL)
            if cuello: M.pone(ca_); A.append((*B.cuello_camisa(ca_["p"], ca_["t"], M, alto=.030, hoja=.040, punta=.020, pico=.034), B.FORRO))
            if corbata == "mono": A += [(*q, B.VIVO) for q in B.mono([0, cu - .068, B.frente(M, ca_, 0, cu - .068) + .010], np.array([0, .15, 1.0]), .058, cae=0)]
            elif corbata: A += [(*q, B.VIVO) for q in B.corbata(M, ca_, cu - .062, ci - .02)]
            elif cuello: A += botones(M, ca_, 0.0, np.linspace(ci + .05, cu - .095, 4), .005)
            return A
        return f

    # ── Casual para los dos ──
    pon("playera", [dict(holgura=holg(h, .026, .030, .016), recta=.75, manga=.34, manga_h=(.010, .022), escote=dict(ancho=.076, frente=.066, atras=.018), bajo=ca - .045, suelta=.9, trazos=[orilla(.020), ("canale", TORSO + ESP, .018, .0035)])], A)
    pon("camisa_lino", [camisa()], A, ad_camisa(ca - .06, cu - .085))
    pon("camisa_corta", [camisa(.40)], A, ad_camisa(ca - .06, cu - .085))
    pon("sueter", [dict(holgura=holg(h, .032, .038, .022, .008), recta=.7, manga=.97, manga_h=(.018, .018), escote=dict(ancho=.074, frente=.058, atras=.014), bajo=ca - .045, suelta=1.1, trazos=[("canale", TODAS, .045, .007), orilla(.046, al=.0010, doble=False)])], A)
    pon("jeans", [pant((.026, .018, .014) if f else (.004, .013, .014), trazos=jeans_trazos(h, ci - .035, to - .03))], P, bot(ci - .053))
    if f:
        pon("blusa_tirantes", [dict(holgura=holg(h, .024, .026, .009, .004), recta=.6, sisa=dict(hombro=.090, baja=.004, entra=.014), escote=dict(ancho=.070, frente=.125, atras=.11, p=1.5), bajo=ca - .03, suelta=.9, trazos=[orilla(.010), ("orilla", TODAS, .010, .0004, (), None)])], A)
        pon("blusa_campesina", [dict(holgura=holg(h, .036, .034, .018, .007), recta=.8, manga=.60, manga_h=(.020, .036), escote=dict(ancho=.108, frente=.085, atras=.045), bajo=ca - .03, suelta=1.35, trazos=[orilla(.016), ("encaje", MANGAS, .018, .0), raya(0, 0, ax - .02, 0, cu - .08, .003)])], A, lambda M, t: [(*q, B.VIVO) for q in B.mono([0, cu - .100, B.frente(M, t[-1], 0, cu - .100) + .006], np.array([0, .3, 1.0]), .040, cae=.09)])
        pon("pantalon_ancho", [pant((.050, .036, .020), ci - .012, .030, suelta=.7, trazos=[pretina(ci - .012, .042), orilla(.035), ("filo", PIERNAS, 0.0, .03, en + .05, .003)])], P, bot(ci - .034))
        pon("short", [corto(.085, ci - .015, trazos=jeans_trazos(h, ci - .015, en - .085, True, True))], P, bot(ci - .034))
        pon("falda_midi", [falda([(0, 0), (.1, .022), (.6, .15)], ro - .15)], P)
        pon("falda_corta", [falda([(0, 0), (.1, .012), (.4, .055)], ro + .13, ((5, .005, .4),), trazos=[orilla(.018), pretina(ci - .005), raya(0, 0, ro + .13, 0, ci, .004)])], P, lambda M, t: botones(M, t[-1], .010, np.linspace(ro + .20, ci - .024, 5), .0075))
        pon("vestido_lino", [vestido([(0, 0), (.1, .016), (.5, .12)], ro + .03)], AB)
        pon("vestido_largo", [vestido([(0, 0), (.1, .018), (.9, .20)], to + .02, sisa=dict(hombro=.090, baja=.0, entra=.010), escote=dict(ancho=.070, frente=.13, atras=.14, p=1.4), suelta=.9)], AB)
        pon("vestido_camisero", [vestido([(0, 0), (.1, .016), (.5, .085)], ro + .04, sisa=None, manga=.40, manga_h=(.014, .026), escote=dict(ancho=.066, frente=.06, atras=.012), holgura=holg(h, .018, .014, .014, .006), trazos=[orilla(.022), tapeta(ro, cu - .05), pretina(ci + .018, .038, B.VIVO)])], AB, ad_camisa(ro + .10, cu - .09, 8))
    else:
        pon("polo", [dict(holgura=holg(h, .024, .026, .015), recta=.7, manga=.36, manga_h=(.010, .018), escote=dict(ancho=.068, frente=.050, atras=.012), bajo=ca - .05, suelta=.8, trazos=[orilla(.018), tapeta(cu - .20, cu - .05), ("canale", MANGAS, .020, .0035)])], A, ad_camisa(cu - .17, cu - .085, 3, alto=.022, hoja=.040, punta=.016))
        pon("chino", [pant((.003, .012, .014), trazos=jeans_trazos(h, ci - .035, to - .03, True))], P, bot(ci - .053))
        pon("bermuda", [corto(.27, ci - .035, .030, trazos=jeans_trazos(h, ci - .035, en - .27, True, True))], P, bot(ci - .053))

    # ── Zapatos ──
    pon("sandalia", [], ["pies"], zapato("sandalia"), lado=64)
    pon("balerina" if f else "mocasin", [], ["pies"], zapato("balerina" if f else "mocasin"), lado=64)
    pon("alpargata", [], ["pies"], zapato("alpargata"), lado=64)
    if not f: pon("zapato", [], ["pies"], zapato("zapato"), lado=64)

    # ── Traje de baño ──
    if f:
        top = lambda **k: pegada(**{**dict(sisa=dict(hombro=.094, baja=.022, entra=.018), escote=dict(ancho=.074, frente=.120, atras=.13), bajo=ax - .128), **k})
        pon("traje_entero", [pegada(sisa=dict(hombro=.098, baja=.020, entra=.022), escote=dict(ancho=.080, frente=.135, atras=.25), bajo=en - .014, pernera=(.135, 1.05, 2.3))], AB)
        pon("traje_cruzado", [pegada(sisa=dict(hombro=.096, baja=.020, entra=.018), escote=dict(ancho=.074, frente=.155, atras=.20, p=1.15), bajo=en - .014, pernera=(.115, 1.05, 2.3), suelta=.55, mas_pliegues=[(0, x, y, g, .10, .008, .0016) for x, y, g in ((.05, ci, 24), (-.05, ci + .03, -24), (.04, ci - .05, 28), (-.04, ci - .04, -28), (.0, ci + .05, 8), (.02, ci - .09, 20))], trazos=[orilla(.010, B.VIVO, doble=False)])], AB)
        pon("bikini_deportivo", [calza(ca + .030, trazos=[orilla(.009, doble=False), ("orilla", TORSO + ESP, .010, .0004, (), None)]), top(trazos=[orilla(.012, B.VIVO, doble=False)])], AB)
        pon("bikini_alto", [calza(ci - .020, .115), top(sisa=dict(hombro=.088, baja=.020, entra=.018), escote=dict(ancho=.066, frente=.125, atras=.15, p=1.35), bajo=ax - .122)], AB)
        pon("tankini", [calza(ca + .02, .10), dict(holgura=holg(h, .012, .014, .004, .0025), recta=.4, minimo=.002, sisa=dict(hombro=.094, baja=.016, entra=.018), escote=dict(ancho=.074, frente=.12, atras=.14), bajo=ca + .010, suelta=.5, trazos=[orilla(.010, B.VIVO, doble=False)])], AB)
        pon("conjunto_pareo", [calza(ca + .03, .10), top(), falda([(0, 0), (.1, .010), (.6, .07)], ro - .10, ((5, .010, .4), (9, .005, 1.0)), arriba=ca + .050, abertura=(.085, ca - .02, .10), trazos=[orilla(.012)], holgura=holg(h, .010, .010, .006))], AB, lambda M, t: [(*q, B.TELA) for q in B.mono([.105, ca + .030, B.frente(M, t[-1], .105, ca + .030) + .004], np.array([.5, .1, 1.0]), .070, cae=.16)])
        pon("tunica", [dict(holgura=[(0, .060), (ca, .050), (ci, .046), (ax - .06, .030), (ho, .007), (2, .007)], recta=1, manga=.55, manga_h=(.022, .048), escote=dict(ancho=.070, frente=.17, atras=.02, p=1.15), bajo=en - .13, falda=dict(vuelo=[(0, 0), (.1, .016), (.3, .045)], ondas=((7, .007, .4),)), holgura_falda=.022, suelta=1.1, trazos=[orilla(.014, B.VIVO), ("orilla", TODAS, .030, .0003, (.028,), None)])], AB)
    else:
        cor = lambda y: lambda M, t: [(*q, B.FORRO) for q in B.mono([0, y, B.frente(M, t[-1], 0, y) + .003], np.array([0, .1, 1.0]), .034, cae=.060)]
        banio = lambda largo, **k: corto(largo, ca + .050, trazos=[pretina(ca + .050, .034), orilla(.018), raya(0, .085, ca + .012, .150, ca - .075, -.003), raya(0, -.150, ca - .075, -.085, ca + .012, -.003), ("canale", TORSO + ESP, .034, .010)] + k.pop("mas", []), **k)
        pon("short_bano_corto", [banio(.075, anc=.030)], P, cor(ca + .032))
        pon("short_bano", [banio(.150)], P, cor(ca + .032))
        pon("short_bano_largo", [banio(.245, mas=[("linea", (4, 5, 6, 7), 0, en - .245, 0, en, (.003,))])], P, cor(ca + .032))
        pon("lycra_corta", [pegada(solo_abajo=False, holgura=lyc(.0034), manga=.36, manga_h=(.003, .004), escote=dict(ancho=.072, frente=.050, atras=.012), bajo=ca - .01, suelta=.25, trazos=[orilla(.014, doble=True), raya(0, .0, 0, .0, .1)])], A)
        pon("lycra_larga", [pegada(solo_abajo=False, holgura=lyc(.0034), manga=.97, manga_h=(.003, .004), escote=dict(ancho=.066, frente=.028, atras=.006), bajo=ca - .01, suelta=.25, trazos=[orilla(.014, doble=True)])], A)

    # ── Elegante ──
    if f:
        pon("vestido_columna", [vestido([(0, 0), (.1, .010), (.9, .055)], .020, ((5, .004, .4),), holgura=holg(h, .010, .006, .004, .003), holgura_falda=.010, sisa=dict(hombro=.090, baja=.010, entra=.014), escote=dict(ancho=.070, frente=.13, atras=.24, p=1.4), abertura=(.095, ro + .09, .055), suelta=.55, caidas=6, trazos=[orilla(.012, doble=False)])], AB)
        pon("vestido_vuelo", [vestido([(0, 0), (.08, .030), (.35, .12), (.95, .225)], .012, ((9, .018, .4), (14, .008, 1.3)), holgura=holg(h, .012, .005, .0035, .003), sisa=None, escote=None, arriba=ax + .012, arriba_curva=.008, arriba_atras=-.03, minimo=.002, suelta=.8, caidas=18, trazos=[orilla(.010, doble=False), pretina(ci + .024, .040, B.VIVO)])], AB)
        pon("vestido_coctel", [vestido([(0, 0), (.1, .010), (.45, .045)], ro + .065, ((5, .004, .4),), holgura=holg(h, .012, .007, .005, .003), holgura_falda=.012, sisa=dict(hombro=.104, baja=.004), escote=dict(ancho=.076, frente=.105, atras=.10, p=5.0, p_atras=4), suelta=.5, trazos=[orilla(.014, doble=False), raya(0, .085, ca, .070, ax - .09), raya(0, -.085, ca, -.070, ax - .09)])], AB)
        pon("vestido_un_hombro", [vestido([(0, 0), (.1, .014), (.9, .12)], .020, ((7, .010, .4), (11, .005, 1.0)), holgura=holg(h, .012, .006, .005, .003), escote=None, sisa=dict(hombro=.112, baja=.006), diagonal=(cu - .083, .62), suelta=.85, abertura=(-.095, ro + .08, .060), trazos=[orilla(.012, doble=False)], mas_pliegues=[(0, x, y, 32, .09, .009, .0024) for x, y in ((.03, ax - .03), (-.03, ax - .07), (.06, ax - .09), (.0, ci + .04), (.05, ci + .01), (-.06, ci - .01))])], AB)
        pon("vestido_satin", [vestido([(0, 0), (.1, .014), (.7, .10)], ro - .17, ((6, .010, .4), (9, .006, 1.0)), holgura=holg(h, .012, .010, .006, .003), sisa=dict(hombro=.077, baja=.008, entra=.022), escote=dict(ancho=.063, frente=.155, atras=.22, p=1.25), suelta=1.0, trazos=[orilla(.006, doble=False)])], AB)
        pon("palazzo", [pant((.058, .040, .020), None, .024, solo_abajo=False, holgura=holg(h, .014, .008, .006, .004), sisa=dict(hombro=.100, baja=.0), escote=dict(ancho=.074, frente=.16, atras=.12, p=1.2), suelta=.7, trazos=[orilla(.012, doble=False), pretina(ci + .022, .040, B.VIVO), ("filo", PIERNAS, 0.0, .02, en + .05, .003)])], AB, lado=1024)
        pon("sastre", [pant((.018, .018, .016), ci - .02, to - .035, trazos=jeans_trazos(h, ci - .02, to - .035, True)), pechera(escote=dict(ancho=.074, frente=.105, atras=.02), trazos=[orilla(.006, doble=False)]), saco(holgura=holg(h, .024, .016, .016, .010))], AB, ad_traje(corbata=False, cuello=False, botones_=1, ancho=.064), tris=8600)
        # ── De noche: lo que va en el Salón de Noche de la tienda (todos empiezan con noche_) ──
        N, PI_ = (lambda id, capas, ad=None, **k: pon("noche_" + id, capas if isinstance(capas, list) else [capas], AB, ad, **{**dict(tris=7600, lado=1024), **k})), 3.14159; ce = holg(h, .010, .005, .0035, .003); fina = [orilla(.010, doble=False)]; largo_, aire = .016, ((7, .010, .4), (11, .005, 1.0))
        palo = lambda y, r=.034, k=.022: lambda q, c_: np.where(q[:, 2] > c.H["cuello"][2] - .03, y + k * np.exp(-((abs(q[:, 0]) - .075) / .045) ** 2) - r * np.exp(-(q[:, 0] / .026) ** 2) - q[:, 1], .05)      # escote de corazón
        straple = lambda y=.018, **k: {**dict(sisa=None, escote=None, arriba=ax + y + .03, arriba_curva=-.010, arriba_atras=-.045 - y * .5, corte=palo(ax + y + .010), minimo=.002, holgura=ce, trazos=fina), **k}
        caidos = lambda y=.035, m=.24, **k: {**dict(sisa=None, escote=None, arriba=ax + y, arriba_curva=.006, arriba_atras=-.012, manga=m, manga_h=(.006, .012), holgura=ce, trazos=fina), **k}
        sir = [(0, 0), (.20, .004), (.42, .012), (.58, .070), (.78, .185), (.95, .245)]; col = [(0, 0), (.1, .008), (.9, .050)]; linea_a = [(0, 0), (.1, .020), (.5, .125), (.95, .205)]; baile = [(0, .012), (.06, .060), (.25, .125), (.6, .165), (.95, .185)]
        corse = [raya(0, x, ca - .02, x * .86, ax + .05) for x in (-.105, -.052, .052, .105)] + [raya(1, x, ca - .02, x * .9, ax - .02) for x in (-.09, -.03, .03, .09)]; fajin = lambda y, al=.05: pretina(y, al, B.VIVO)
        drapea = lambda y0, n=7, g=14, x0=0: [(0, x0 + .018 * ((i * 7) % 5 - 2), y0 - .024 * i, g * (1 if i % 2 else -1) + (i * 5) % 9, .11, .0085, .0025) for i in range(n)]
        az = lambda i=1: np.random.default_rng(700 + i); arriba_ = lambda q: q[:, 1].mean(); abajo_ = lambda q: -q[:, 1].mean()
        flor_ = lambda M, t, x, y, **k: [(*q, B.VIVO) for q in B.mono_grande([x, y, B.frente(M, t[-1], x, y) + .004], np.array([x * 1.6, .05, 1.0]), **k)]
        N("sirena", vestido(sir, largo_, ((8, .012, .4), (13, .006, 1.2)), **straple(), holgura_falda=.007, suelta=.45, caidas=16))
        N("plumas", vestido(linea_a, largo_, ((8, .016, .4), (13, .007, 1.3)), **caidos(.030, .20), suelta=.75, caidas=16), lambda M, t: [(*B.plumas(*B.vuelta(t[-1], arriba_, 170), az(1), .085, .012), B.VIVO)], tris=9800)
        N("nudo", vestido(col, largo_, ((5, .004, .4),), **{**dict(holgura=ce, sisa=None, manga=.97, manga_h=(.006, .008), escote=dict(ancho=.082, frente=.17, atras=.05, p=1.2), trazos=fina, abertura=(.085, ro + .12, .060), mas_pliegues=drapea(ci + .07, 9, 24))}, holgura_falda=.010, suelta=.55), lambda M, t: flor_(M, t, .0, ci + .020, ancho=.060, alto=.050, cae=0, hondo=.024))
        N("cuentas", vestido(col, largo_, ((5, .003, .4),), **dict(holgura=ce, sisa=dict(hombro=.092, baja=.004), escote=dict(ancho=.066, frente=.030, atras=.20, p=2.2, p_atras=1.4), trazos=fina), holgura_falda=.009, suelta=.25, caidas=5))
        N("imperio", vestido([(0, 0), (.05, .020), (.35, .065), (1.2, .21)], largo_, ((9, .016, .4), (15, .008, 1.3)), **dict(holgura=ce, sisa=dict(hombro=.086, baja=.006, entra=.014), escote=dict(ancho=.074, frente=.155, atras=.15, p=1.2), trazos=fina + [fajin(ax - .115, .030)]), holgura_falda=.016, suelta=.9, caidas=22))
        N("panel", vestido(sir, largo_, ((8, .010, .4),), **dict(holgura=ce, sisa=dict(hombro=.094, baja=.006, entra=.008), escote=dict(ancho=.076, frente=.145, atras=.18, p=1.35), trazos=fina + [("caja", (0, 1), -.030, .030, .0, cu, .0006, B.VIVO), ("caja", (0, 1), .100, .145, .0, ax - .03, .0006, B.VIVO), ("caja", (0, 1), -.145, -.100, .0, ax - .03, .0006, B.VIVO), ("encaje", TORSO + ESP, .020, .0004)]), holgura_falda=.007, suelta=.35, caidas=12))
        N("jacquard", vestido(linea_a, to + .01, aire, **dict(holgura=holg(h, .012, .008, .010, .006), sisa=None, manga=.92, manga_h=(.014, .030), escote=dict(ancho=.074, frente=.050, atras=.014), trazos=[orilla(.016, B.VIVO), fajin(ci + .018, .046)]), suelta=.8, caidas=14))
        N("corse", vestido(col, largo_, ((5, .004, .4),), **straple(trazos=fina + corse, abertura=(.100, ro + .15, .070)), holgura_falda=.009, suelta=.30, caidas=7))
        N("capa", vestido(col, largo_, ((5, .004, .4),), **dict(holgura=ce, sisa=dict(hombro=.100, baja=.004), escote=dict(ancho=.072, frente=.045, atras=.02), trazos=fina), holgura_falda=.010, suelta=.40), lambda M, t: [(*B.capa_larga(M, t[-1], ho - .020, .018), B.VIVO)], tris=9000)
        N("halter", vestido([(0, 0), (.1, .012), (.9, .13)], largo_, aire, **dict(holgura=ce, sisa=dict(hombro=.060, baja=.012, entra=.040), escote=dict(ancho=.052, frente=.165, atras=.27, p=1.15), trazos=fina + [fajin(ci + .020, .030)]), suelta=.75, caidas=13, mas_pliegues=drapea(ax - .05, 4, 50)))
        N("princesa", vestido(baile, largo_, ((11, .020, .4), (17, .010, 1.3)), **caidos(.034, .22, trazos=fina + corse), infla=[(0, 0), (.06, .012), (.25, .045), (.6, .105), (.95, .150)], holgura_falda=.018, suelta=.9, caidas=26), tris=8600)
        N("gran_mono", vestido(col, largo_, ((5, .004, .4),), **straple(.016, abertura=(-.090, ro + .05, .055)), holgura_falda=.010, suelta=.45), lambda M, t: flor_(M, t, .0, ax - .085, ancho=.150, alto=.070, cae=.0, hondo=.040), tris=8800)
        N("barco", vestido([(0, 0), (.1, .008), (.9, .085)], largo_, ((6, .006, .4),), **dict(holgura=ce, sisa=None, manga=.99, manga_h=(.006, .007), escote=dict(ancho=.128, frente=.030, atras=.19, p=2.6, p_atras=1.3), trazos=fina), holgura_falda=.010, suelta=.50, caidas=9))
        N("asimetrico", vestido([(0, 0), (.1, .012), (.9, .09)], largo_, aire, **dict(holgura=ce, escote=None, sisa=dict(hombro=.112, baja=.006), diagonal=(cu - .083, .62), trazos=fina, abertura=(.095, ro + .14, .070)), holgura_falda=.010, suelta=.7, mas_pliegues=drapea(ax - .04, 11, 30)), lambda M, t: flor_(M, t, .118, ho - .030, ancho=.115, alto=.055, cae=.32, hondo=.035), tris=8800)
        N("volantes", vestido([(0, 0), (.1, .014), (.9, .11)], .060, ((7, .006, .4),), **straple(), suelta=.45, caidas=6), lambda M, t: [(*B.volante(*B.anillo(t[-1], y, 190), alto=(y - b) * 1.06, abre=(.095, .070, .070)[i], ondas=o, am=.014, semilla=i), B.VIVO if i % 2 else B.TELA) for i, (y, b, o) in enumerate(((ca + .00, ro + .17, 20), (ro + .22, ro - .08, 24), (ro - .03, .016, 28)))], tris=9800)
        N("cascada", vestido(linea_a, .030, ((8, .016, .4), (13, .007, 1.3)), **straple(.016, trazos=fina + [fajin(ci + .022, .040)], bajo_frente=ro + .02), suelta=.85, caidas=16))
        N("peplum", [vestido(col, largo_, ((5, .004, .4),), **dict(holgura=ce, sisa=dict(hombro=.098, baja=.004), escote=dict(ancho=.084, frente=.105, atras=.10, p=5.0, p_atras=4), trazos=fina), holgura_falda=.008, suelta=.35, caidas=6)], lambda M, t: [(*B.volante(*B.anillo(t[-1], ci - .010, 180, .003), alto=.185, abre=.085, ondas=14, am=.014), B.TELA)], tris=8400)
        N("griego", vestido([(0, 0), (.1, .018), (.9, .17)], largo_, ((16, .007, .4), (23, .005, 1.3)), **dict(holgura=holg(h, .012, .006, .008, .005), sisa=dict(hombro=.108, baja=.004), escote=dict(ancho=.080, frente=.185, atras=.16, p=1.05), trazos=fina + [fajin(ci + .026, .058), ("tablas", TORSO + ESP, .016, .0013, ci - .005)]), suelta=.55, caidas=16))
        N("plumas_corto", vestido([(0, 0), (.1, .010), (.45, .040)], ro + .145, ((5, .004, .4),), **dict(holgura=ce, sisa=dict(hombro=.100, baja=.004), escote=dict(ancho=.076, frente=.060, atras=.16, p=2.2), trazos=fina), holgura_falda=.012, suelta=.40), lambda M, t: [(*B.plumas(*B.vuelta(t[-1], abajo_, 190), az(2), .150, .013, .35, 1.0, 2), B.VIVO)], tris=9800)
        N("espalda", vestido(sir, largo_, ((7, .008, .4),), **dict(holgura=ce, sisa=None, manga=.99, manga_h=(.005, .006), escote=dict(ancho=.088, frente=.060, atras=.34, p=2.2, p_atras=1.5), trazos=fina), holgura_falda=.007, suelta=.35, caidas=12))
        N("cuadrado", vestido(linea_a, largo_, aire, **dict(holgura=ce, sisa=dict(hombro=.106, baja=.004), escote=dict(ancho=.078, frente=.110, atras=.11, p=6.0, p_atras=5), trazos=fina + corse, abertura=(.090, ro + .10, .060)), suelta=.60, caidas=12))
    else:
        pc = lambda: pant((.002, .011, .013), ci - .030, to - .035, suelta=.6, trazos=jeans_trazos(h, ci - .030, to - .035, True))
        pon("traje", [pc(), pechera(), saco()], AB, ad_traje(), tris=8600)
        pon("smoking", [pc(), pechera(), saco(trazos=[orilla(.020, doble=False), raya(0, .045, ca + .05, .165, ca + .05, ), raya(0, -.165, ca + .05, -.045, ca + .05), raya(1, 0, ca - .11, 0, cu)])], AB, ad_traje(True, "mono", ancho=.064), tris=8600)
        pon("saco_lino", [pc(), pechera(escote=dict(ancho=.076, frente=.085, atras=.010), suelta=.4), saco(suelta=.85, holgura=holg(h, .034, .032, .028, .012))], AB, ad_traje(corbata=False), tris=8600)
        pon("chaleco", [pc(), camisa(.97, slot=B.FORRO, holgura=holg(h, .012, .012, .013), suelta=.5, bajo=ci - .05, bajo_curva=0), dict(holgura=holg(h, .024, .026, .025, .014), recta=.35, sisa=dict(hombro=.118, baja=.030, entra=.0), escote=dict(ancho=.074, frente=.215, atras=.012, p=1.15), bajo=ci - .115, bajo_curva=.045, suelta=.25, trazos=[orilla(.010, doble=False), raya(0, 0, ci - .2, 0, cu, .006), bolsa(0, .085, ci - .045, .045, .010), bolsa(0, -.085, ci - .045, .045, .010)])], AB, lambda M, t: botones(M, t[-1], .006, np.linspace(ci - .085, cu - .245, 5), .0065) + (M.pone(t[-2]) or [(*B.cuello_camisa(t[-2]["p"], t[-2]["t"], M, alto=.030, hoja=.040, punta=.020, pico=.034), B.FORRO)]) + [(*q, B.VIVO) for q in B.corbata(M, t[-2], cu - .062, cu - .232)], tris=8600)
        pon("guayabera", [camisa(.97, bajo=ca - .09, bajo_curva=0, holgura=holg(h, .034, .036, .022), trazos=[tapeta(ca - .12, cu - .05), orilla(.014), ("orilla", MANGAS, .060, .0012, (.056, .004), None)] + [bolsa(0, x, y, .048, .055) for x in (-.095, .095) for y in (ax - .060, ca + .005)] + [raya(k, x, ca - .2, x, cu + .02, .003) for k, xs in ((0, (-.150, -.143, -.136, -.040, -.033, .033, .040, .136, .143, .150)), (1, (-.10, -.093, -.086, .0, .007, .014, .086, .093, .10))) for x in xs])], A, lambda M, t: ad_camisa(ca - .06, cu - .085)(M, t) + [b for x in (-.095, .095) for y in (ax - .012, ca + .053) for b in botones(M, t[-1], x, [y], .005)])
        pon("conjunto_vestir", [pc(), camisa(.97, holgura=holg(h, .018, .022, .018), recta=.5, bajo=ci - .040, bajo_curva=0, suelta=.8, slot=B.VIVO)], AB, lambda M, t: [(a[0], a[1], B.VIVO if i == 0 else a[2]) for i, a in enumerate(ad_camisa(ci + .0, cu - .085)(M, t))], tris=8000)

    # ── Ropa interior: sólo se exhibe ──
    sola = dict(sola=1)
    pon("bata", [dict(holgura=[(0, .060), (ca, .050), (ci, .034), (ax - .06, .030), (ho, .010), (2, .010)], recta=.9, manga=.90, manga_h=(.022, .040), escote=dict(ancho=.064, frente=.26, atras=.008, p=1.1), bajo=ro + .02, suelta=1.1, trazos=[orilla(.030, B.VIVO), raya(0, .03, 0, .0, ci, .004), bolsa(0, .125, ca - .01, .070, .080), bolsa(0, -.125, ca - .01, .070, .080), ("caja", (0, 1), -1, 1, ci - .022, ci + .022, .004, B.VIVO)])], AB, lambda M, t: [(*q, B.VIVO) for q in B.mono([.02, ci, B.frente(M, t[-1], .02, ci) + .008], np.array([0, .0, 1.0]), .090, cae=.24)], **sola)
    pon("pijama", [pant((.046, .036, .022), ci - .02, to - .01, suelta=.9, trazos=[pretina(ci - .02), orilla(.030, B.VIVO)]), camisa(.94, bajo=ca - .07, bajo_curva=0, trazos=[tapeta(ca - .12, cu - .05), orilla(.007, B.VIVO), bolsa(0, .085, ax - .055, .046, .054)])], AB, ad_camisa(ca - .05, cu - .085, 5), tris=8000, **sola)
    pon("calcetines", [], ["pies"], zapato("calcetin"), lado=64, **sola)
    if f:
        pon("bralette", [pegada(sisa=dict(hombro=.092, baja=.024, entra=.020), escote=dict(ancho=.072, frente=.128, atras=.15, p=1.35), bajo=ax - .125, trazos=[orilla(.012, B.VIVO, doble=False), ("encaje", TORSO, .016, .0006)])], A, **sola)
        pon("calzon", [calza(ca + .030, .105, trazos=[orilla(.010, B.VIVO, doble=False)])], P, **sola)
        pon("calzon_alto", [calza(ci - .030, .115, trazos=[orilla(.010, B.VIVO, doble=False), ("encaje", TORSO + ESP, .016, .0005)])], P, **sola)
        pon("camison", [vestido([(0, 0), (.1, .016), (.4, .075)], ro + .11, ((7, .008, .4),), holgura=holg(h, .018, .018, .008, .003), sisa=dict(hombro=.077, baja=.006, entra=.022), escote=dict(ancho=.063, frente=.15, atras=.16, p=1.3), suelta=1.0, trazos=[orilla(.030, B.VIVO, doble=False), ("encaje", TODAS, .018, .0004)])], AB, **sola)
    else:
        pon("boxer", [pegada(pierna=[(0, .003), (en, .003)], arriba=ca + .050, bajo=en - .115, trazos=[orilla(.014, doble=False), ("caja", (0, 1), -1, 1, ca + .018, ca + .10, .0008, B.VIVO), raya(0, .030, en, .045, ca + .018, .003), raya(0, -.045, ca + .018, -.030, en, .003)])], P, **sola)
        pon("trusa", [calza(ca + .050, .085, trazos=[orilla(.010, doble=False), ("caja", (0, 1), -1, 1, ca + .022, ca + .10, .0008, B.VIVO)])], P, **sola)
        pon("camiseta", [dict(holgura=holg(h, .010, .012, .007, .004), recta=.3, sisa=dict(hombro=.100, baja=.016, entra=.004), escote=dict(ancho=.074, frente=.125, atras=.06), bajo=ca - .05, suelta=.6, trazos=[orilla(.012, doble=False), ("canale", TODAS, 9, .0045)])], A, **sola)
    for d in L:
        if d["id"] in ("pantalon_ancho", "falda_midi", "falda_corta"): d["mete"] = round(ci - .016, 3)                       # de cintura alta: lo de arriba va fajado
    return L
