# RLR · Isla La Encantada — Ricardo López Reyero
# Las formas de las alas de mariposa y el pincel con que se pintan. No se corre solo: lo usa mariposas.py.
#   · FORMAS: cada figura de ala (delantera y trasera) son unos cuantos puntos, con sus ondas en la orilla y sus colas.
#   · Campo: por cada punto del ala dice en qué celda cae (el espacio entre dos venas), qué tan lejos está de la orilla y de la vena
#     más cercana. Con eso un renglón de texto basta para pintar bandas, lunares, ocelos y bordes donde los lleva una mariposa de verdad.
#   · Pincel: las órdenes de ese renglón (la lista está en ORDENES, al final, cada una con su explicación).
import math
import cv2
import numpy as np

_RLR = "Ricardo López Reyero"
N = 512                                  # se pinta al doble y se entrega a 256: orillas limpias
MARGEN = 10                              # aire alrededor del ala dentro de su cuadro (para que no se mezcle con la vecina)

# ── Formas ────────────────────────────────────────────────────────────────────────────────────
# Ala derecha vista desde arriba: x hacia afuera, y hacia la cabeza; 1 = largo del ala delantera. Cada ala: puntos en orden (raíz → costado de
# adelante → punta → orilla → esquina de atrás → raíz); «*» = esquina con pico. `p`: cuál punto es la punta · `t`: cuál la esquina de atrás ·
# `n`: celdas en la orilla · `onda`: qué tan ondulada · `cola`: [celda, largo, grueso de cuello, grueso de punta, ángulo].
F = {}


def forma(nombre, d, t, **k): F[nombre] = {"d": d, "t": t, **k}


def ala(pts, p, t, n, onda=0, cola=(), pico=0): return {"pts": pts, "p": p, "t": t, "n": n, "onda": onda, "cola": cola}


_ = lambda s: [((float(a), float(b)), e) for a, b, e in ((*q.rstrip("*").split(","), q.endswith("*")) for q in s.split())]
D_, T_ = (lambda s, p=3, t=5, n=8, onda=0, cola=(): ala(_(s), p, t, n, onda, cola)), (lambda s, p=2, t=5, n=7, onda=0, cola=(): ala(_(s), p, t, n, onda, cola))

forma("golondrina", D_("0,.05* .30,.42 .64,.73 .93,.86 .92,.50 .80,.06 .36,-.05 0,-.05*"), T_("0,.02* .30,.10 .62,.02 .70,-.30 .58,-.56 .30,-.72 .10,-.46 0,-.12*", onda=.030, cola=[[4, .26, .030, .062, -72]]))
forma("dorada", D_("0,.05* .28,.42 .62,.74 .95,.88 .88,.50 .80,.06 .36,-.05 0,-.05*", onda=.008), T_("0,.02* .30,.10 .60,.00 .69,-.32 .56,-.58 .28,-.74 .10,-.46 0,-.12*", onda=.045, cola=[[4, .20, .040, .085, -74]]))
forma("trescolas", D_("0,.05* .28,.44 .62,.78 .92,.92 .90,.52 .80,.06 .36,-.05 0,-.05*"), T_("0,.02* .30,.10 .60,.00 .69,-.32 .58,-.60 .28,-.76 .10,-.46 0,-.12*", onda=.040, cola=[[4, .27, .026, .046, -72], [5, .16, .030, .040, -84], [6, .08, .030, .036, -96]]))
forma("doscolas", D_("0,.05* .28,.44 .62,.78 .93,.90 .90,.52 .80,.06 .36,-.05 0,-.05*"), T_("0,.02* .30,.10 .60,.00 .69,-.32 .58,-.60 .28,-.76 .10,-.46 0,-.12*", onda=.036, cola=[[4, .25, .028, .048, -72], [5, .12, .030, .038, -86]]))
forma("corazones", D_("0,.05* .32,.34 .68,.62 .95,.74 .88,.42 .72,.04 .34,-.05 0,-.05*"), T_("0,.02* .26,.10 .52,.02 .60,-.24 .52,-.46 .28,-.58 .10,-.40 0,-.12*", onda=.042))
forma("aristolo", D_("0,.05* .30,.40 .64,.70 .94,.80 .88,.46 .74,.04 .34,-.05 0,-.05*"), T_("0,.02* .28,.10 .57,.02 .66,-.28 .56,-.52 .30,-.62 .10,-.42 0,-.12*", onda=.055))
forma("cometa", D_("0,.05* .30,.44 .62,.78 .92,.95 .80,.52 .66,.04 .30,-.05 0,-.05*"), T_("0,.02* .24,.08 .46,-.02 .54,-.26 .46,-.52 .26,-.66 .10,-.44 0,-.12*", onda=.012, cola=[[4, .46, .030, .020, -80]]))
forma("rubi", D_("0,.05* .30,.40 .66,.70 .95,.80 .86,.46 .74,.04 .34,-.05 0,-.05*"), T_("0,.02* .28,.10 .58,.02 .66,-.28 .55,-.54 .28,-.66 .10,-.44 0,-.12*", onda=.040, cola=[[4, .05, .055, .040, -72]]))
forma("blanca", D_("0,.05* .30,.45 .60,.74 .90,.84 .94,.52 .78,.06 .36,-.04 0,-.05*"), T_("0,.02* .30,.10 .62,.02 .72,-.28 .58,-.58 .28,-.66 .08,-.42 0,-.12*"))
forma("azufre", D_("0,.05* .28,.46 .58,.76 .88,.88 .95,.56 .82,.08 .36,-.04 0,-.05*"), T_("0,.02* .30,.12 .64,.05 .76,-.26 .62,-.58 .30,-.68 .08,-.42 0,-.12*"))
forma("angel", D_("0,.05* .26,.50 .58,.80 .92,.90* .90,.56 .80,.08 .36,-.04 0,-.05*"), T_("0,.02* .30,.12 .64,.05 .78,-.30 .60,-.62 .30,-.70 .08,-.42 0,-.12*", cola=[[3, .055, .07, .02, -48]]))
forma("azufrecola", D_("0,.05* .28,.46 .58,.76 .90,.88 .92,.54 .80,.08 .36,-.04 0,-.05*"), T_("0,.02* .30,.12 .64,.05 .74,-.28 .60,-.58 .30,-.68 .08,-.42 0,-.12*", cola=[[4, .10, .07, .02, -66]]))
forma("amarillita", D_("0,.05* .32,.46 .62,.70 .86,.74 .90,.48 .76,.08 .36,-.04 0,-.05*"), T_("0,.02* .30,.12 .62,.06 .72,-.24 .60,-.52 .30,-.60 .08,-.40 0,-.12*"))
forma("dismorfa", D_("0,.05* .36,.32 .74,.54 .97,.58 .90,.36 .70,.02 .34,-.05 0,-.05*"), T_("0,.02* .30,.12 .62,.08 .72,-.18 .60,-.46 .30,-.56 .08,-.40 0,-.12*"))
forma("reina", D_("0,.05* .34,.40 .70,.68 .96,.72 .87,.42 .74,.04 .34,-.05 0,-.05*"), T_("0,.02* .28,.12 .58,.06 .68,-.22 .56,-.50 .28,-.60 .08,-.40 0,-.12*", onda=.008))
forma("heliconia", D_("0,.05* .36,.32 .74,.52 .98,.52 .93,.28 .70,-.02 .34,-.07 0,-.05*"), T_("0,.02* .30,.08 .62,.02 .70,-.18 .54,-.42 .28,-.50 .08,-.36 0,-.12*"))
forma("cebra", D_("0,.05* .38,.26 .78,.42 1.0,.40 .92,.18 .68,-.06 .34,-.08 0,-.05*"), T_("0,.02* .28,.06 .58,.00 .66,-.18 .52,-.42 .26,-.52 .08,-.36 0,-.12*"))
forma("tigre", D_("0,.05* .36,.32 .74,.52 .97,.54 .90,.30 .68,.00 .34,-.06 0,-.05*", onda=.006), T_("0,.02* .28,.10 .58,.06 .68,-.14 .56,-.40 .28,-.50 .08,-.38 0,-.12*", onda=.010))
forma("cristal", D_("0,.04* .36,.30 .74,.50 .98,.50 .90,.28 .64,.00 .32,-.05 0,-.05*"), T_("0,.02* .28,.10 .56,.08 .68,-.12 .56,-.38 .28,-.48 .08,-.36 0,-.12*"))
forma("morfo", D_("0,.05* .26,.48 .58,.80 .92,.90 .90,.52 .82,.06 .36,-.05 0,-.05*", onda=.010), T_("0,.02* .32,.14 .68,.06 .84,-.28 .68,-.64 .34,-.80 .08,-.48 0,-.12*", onda=.030))
forma("buho", D_("0,.05* .28,.50 .60,.80 .90,.84 .92,.50 .80,.04 .36,-.05 0,-.05*", onda=.008), T_("0,.02* .32,.14 .68,.06 .84,-.30 .66,-.66 .34,-.76 .08,-.46 0,-.12*", onda=.024))
forma("opsi", D_("0,.05* .30,.46 .62,.76 .92,.82 .88,.48 .76,.04 .36,-.05 0,-.05*"), T_("0,.02* .32,.12 .64,.04 .76,-.26 .62,-.56 .32,-.70 .08,-.44 0,-.12*", onda=.016))
forma("prepona", D_("0,.05* .26,.50 .58,.82 .93,.94 .86,.54 .78,.06 .36,-.05 0,-.05*"), T_("0,.02* .32,.12 .66,.04 .78,-.28 .60,-.58 .30,-.72 .08,-.46 0,-.12*", onda=.022))
forma("dama", D_("0,.05* .32,.46 .64,.74 .90,.80* .80,.54 .76,.10 .36,-.04 0,-.05*", onda=.016), T_("0,.02* .30,.12 .60,.06 .70,-.22 .60,-.50 .30,-.62 .08,-.42 0,-.12*", onda=.024))
forma("pavon", D_("0,.05* .32,.44 .64,.70 .90,.74 .82,.46 .76,.08 .36,-.04 0,-.05*", onda=.018), T_("0,.02* .30,.12 .62,.06 .72,-.22 .60,-.50 .30,-.62 .08,-.42 0,-.12*", onda=.026))
forma("pagina", D_("0,.05* .32,.46 .64,.74 .92,.80 .82,.48 .78,.08 .36,-.04 0,-.05*", onda=.020), T_("0,.02* .30,.12 .62,.05 .74,-.24 .62,-.54 .30,-.68 .08,-.44 0,-.12*", onda=.036, cola=[[4, .09, .05, .02, -70]]))
forma("manto", D_("0,.05* .30,.46 .62,.76 .88,.86* .82,.58 .76,.08 .36,-.04 0,-.05*", onda=.030), T_("0,.02* .30,.12 .62,.05 .74,-.24 .60,-.54 .30,-.66 .08,-.42 0,-.12*", onda=.032, cola=[[3, .06, .05, .02, -52]]))
forma("daga", D_("0,.05* .32,.48 .62,.76 .90,.84* .78,.56 .74,.08 .36,-.04 0,-.05*", onda=.010), T_("0,.02* .28,.10 .54,.04 .60,-.22 .48,-.50 .26,-.64 .08,-.44 0,-.12*", onda=.012, cola=[[3, .36, .034, .016, -80], [6, .10, .04, .015, -96]]))
forma("hojita", D_("0,.05* .28,.52 .60,.82 .94,.88* .80,.56 .74,.08 .36,-.04 0,-.05*"), T_("0,.02* .30,.12 .60,.05 .70,-.24 .54,-.54 .28,-.66 .08,-.44 0,-.12*", onda=.010, cola=[[4, .13, .045, .025, -76]]))
forma("hojaseca", D_("0,.05* .26,.52 .58,.82 .95,.92* .78,.60 .72,.08 .36,-.04 0,-.05*"), T_("0,.02* .30,.12 .58,.05 .68,-.24 .52,-.54 .26,-.66 .08,-.44 0,-.12*", cola=[[6, .10, .05, .02, -100]]))
forma("gran", D_("0,.05* .28,.50 .60,.80 .93,.92* .82,.56 .76,.08 .36,-.05 0,-.05*"), T_("0,.02* .30,.12 .62,.05 .74,-.26 .60,-.56 .30,-.68 .08,-.44 0,-.12*", onda=.018))
forma("trueno", D_("0,.05* .30,.46 .62,.74 .90,.80 .84,.48 .78,.06 .36,-.04 0,-.05*", onda=.012), T_("0,.02* .32,.12 .66,.06 .78,-.24 .64,-.56 .32,-.68 .08,-.44 0,-.12*", onda=.024))
forma("monja", D_("0,.05* .32,.44 .64,.72 .90,.78 .84,.46 .78,.08 .36,-.04 0,-.05*", onda=.010), T_("0,.02* .30,.12 .60,.05 .70,-.24 .56,-.54 .28,-.66 .08,-.44 0,-.12*", onda=.026))
forma("chica", D_("0,.05* .34,.42 .66,.68 .90,.72 .84,.44 .76,.08 .36,-.04 0,-.05*", onda=.006), T_("0,.02* .30,.12 .60,.06 .70,-.20 .58,-.46 .28,-.56 .08,-.40 0,-.12*", onda=.012))
forma("parche", D_("0,.05* .34,.38 .70,.62 .95,.66 .88,.40 .74,.04 .36,-.05 0,-.05*", onda=.004), T_("0,.02* .28,.10 .58,.05 .68,-.18 .56,-.44 .28,-.54 .08,-.38 0,-.12*", onda=.010))
forma("satiro", D_("0,.05* .32,.46 .62,.70 .86,.72 .88,.46 .76,.08 .36,-.04 0,-.05*"), T_("0,.02* .32,.12 .64,.05 .74,-.22 .62,-.50 .30,-.62 .08,-.42 0,-.12*", onda=.012))
forma("luna", D_("0,.05* .34,.42 .68,.66 .92,.66 .86,.40 .74,.04 .36,-.05 0,-.05*"), T_("0,.02* .30,.10 .62,.00 .76,-.28 .66,-.62 .34,-.72 .08,-.44 0,-.12*", onda=.012))
forma("azulita", D_("0,.05* .32,.44 .62,.66 .86,.68 .88,.44 .74,.08 .36,-.04 0,-.05*"), T_("0,.02* .32,.12 .62,.06 .72,-.20 .60,-.46 .30,-.56 .08,-.40 0,-.12*"))
forma("sedosa", D_("0,.05* .32,.46 .62,.72 .90,.80 .88,.48 .74,.08 .36,-.04 0,-.05*"), T_("0,.02* .30,.12 .58,.06 .66,-.20 .52,-.50 .28,-.64 .08,-.42 0,-.12*", cola=[[5, .20, .012, .008, -84], [4, .08, .012, .008, -70]]))
forma("sedosagrande", D_("0,.05* .30,.48 .60,.76 .90,.86 .88,.52 .76,.08 .36,-.04 0,-.05*"), T_("0,.02* .30,.12 .60,.06 .68,-.22 .54,-.52 .28,-.68 .08,-.44 0,-.12*", cola=[[5, .26, .016, .010, -84], [4, .12, .014, .010, -70]]))
forma("cicada", D_("0,.05* .34,.44 .66,.68 .90,.70 .86,.44 .74,.08 .36,-.04 0,-.05*"), T_("0,.02* .30,.12 .60,.06 .70,-.20 .58,-.48 .30,-.58 .08,-.42 0,-.12*"))
forma("metal", D_("0,.05* .34,.40 .66,.64 .92,.70 .88,.42 .74,.06 .36,-.04 0,-.05*"), T_("0,.02* .28,.10 .56,.04 .66,-.20 .54,-.46 .28,-.54 .08,-.40 0,-.12*"))
forma("colitas", D_("0,.05* .34,.42 .66,.70 .94,.84 .84,.48 .72,.06 .36,-.04 0,-.05*"), T_("0,.02* .22,.06 .40,-.04 .44,-.30 .36,-.56 .20,-.62 .06,-.42 0,-.12*", cola=[[4, .52, .10, .035, -84], [6, .06, .05, .03, -100]]))
forma("ojona", D_("0,.05* .32,.46 .62,.70 .88,.76 .90,.48 .78,.08 .36,-.04 0,-.05*"), T_("0,.02* .32,.12 .64,.06 .76,-.20 .64,-.48 .32,-.60 .08,-.42 0,-.12*"))
forma("saltarina", D_("0,.05* .30,.38 .64,.66 .95,.82 .84,.44 .68,.08 .34,-.03 0,-.05*"), T_("0,.02* .28,.10 .54,.06 .64,-.18 .54,-.42 .28,-.50 .08,-.38 0,-.12*", onda=.006))
forma("colalarga", D_("0,.05* .30,.40 .64,.68 .95,.82 .86,.46 .70,.08 .34,-.03 0,-.05*"), T_("0,.02* .28,.10 .54,.06 .62,-.18 .50,-.46 .26,-.60 .08,-.42 0,-.12*", onda=.010, cola=[[6, .40, .10, .035, -88]]))
forma("puntafuego", D_("0,.05* .32,.34 .68,.58 .97,.70 .84,.38 .66,.04 .34,-.04 0,-.05*"), T_("0,.02* .28,.08 .54,.03 .62,-.18 .50,-.42 .26,-.50 .08,-.38 0,-.12*", onda=.022))
forma("ajedrez", D_("0,.05* .32,.40 .64,.64 .90,.72 .84,.44 .70,.08 .34,-.03 0,-.05*"), T_("0,.02* .30,.10 .56,.06 .66,-.18 .56,-.42 .28,-.52 .08,-.38 0,-.12*", onda=.012))
forma("nariz", D_("0,.05* .32,.46 .62,.72 .84,.80* .92,.62* .78,.44 .74,.08 .36,-.04 0,-.05*", t=6), T_("0,.02* .30,.12 .58,.06 .68,-.20 .56,-.48 .28,-.58 .08,-.42 0,-.12*", onda=.024))
forma("coma", D_("0,.05* .30,.48 .60,.78 .88,.86* .74,.58 .74,.10 .36,-.04 0,-.05*", onda=.034), T_("0,.02* .30,.12 .60,.06 .68,-.22 .56,-.50 .28,-.62 .08,-.42 0,-.12*", onda=.040, cola=[[3, .08, .05, .02, -60]]))


# ── Del punto al ala ──────────────────────────────────────────────────────────────────────────
def curva(pts, pasos=40):
    """Curva cerrada que pasa por los puntos; las esquinas marcadas quedan con pico. Devuelve (xy, a qué punto pertenece)."""
    P = np.array([p for p, _e in pts]); E = [e for _p, e in pts]; n = len(P); sal, par = [], []
    for i in range(n):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % n], P[(i + 2) % n]
        m1 = (c - a) * .5 if not E[i] else (c - b) * .8; m2 = (d - b) * .5 if not E[(i + 1) % n] else (c - b) * .8
        u = np.arange(pasos)[:, None] / pasos
        sal.append((2 * u**3 - 3 * u**2 + 1) * b + (u**3 - 2 * u**2 + u) * m1 + (-2 * u**3 + 3 * u**2) * c + (u**3 - u**2) * m2); par.append(i + u[:, 0])
    return np.concatenate(sal), np.concatenate(par)


def ruido(sem, esc, n=N):
    """Ruido suave (−1…1) de grano `esc` píxeles."""
    r = np.random.default_rng(sem); k = max(3, int(n / esc) + 3); g = r.normal(size=(k, k)).astype(np.float32)
    return cv2.resize(g, (int(k * esc), int(k * esc)), interpolation=cv2.INTER_CUBIC)[:n, :n]


class Campo:
    """Todo lo que el pincel pregunta de un ala. Coordenadas: X, Y (0…1 en su cuadro, Y hacia la cabeza), s (0 punta … 1 esquina de atrás, a lo largo
    de la orilla), k y c (celda y −1…1 dentro de ella), d (distancia a la orilla), dv (a la vena), dl (a cualquier borde), dc (a la celda discal, + adentro)."""

    def __init__(self, A):
        xy, par = curva(A["pts"]); p, t, n = A["p"], A["t"], A["n"]; self.n = n
        orilla = (par >= p) & (par <= t); largo = np.r_[0, np.cumsum(np.hypot(*np.diff(xy, axis=0).T))]; l0, l1 = largo[orilla][0], largo[orilla][-1]
        s = (largo - l0) / (l1 - l0)
        if A["onda"]:                                                   # dientes en las venas, muescas entre ellas
            tg = np.gradient(xy, axis=0); nr = np.c_[tg[:, 1], -tg[:, 0]]; nr /= np.hypot(*nr.T)[:, None] + 1e-9; nr *= np.sign((nr * (xy - xy.mean(0))).sum(1))[:, None]
            xy = xy - nr * (A["onda"] * np.where(orilla, np.sin(math.pi * n * np.clip(s, 0, 1))**2, 0))[:, None]
        colas = []
        for (k, L, w0, w1, ang) in A["cola"]:
            i = np.argmin(abs(s - (k + .0) / n)); b = xy[i]; hacia = F0(A) - b; hacia /= np.hypot(*hacia); a = math.radians(ang) + (1 - np.linspace(0, 1, 24)) * .35       # nace adentro del ala, ancha, y se va angostando
            eje = np.r_[[b + hacia * .10, b + hacia * .02], b + np.c_[np.cumsum(np.cos(a)), np.cumsum(np.sin(a))] / 24 * L]; g = np.linspace(0, 1, 24)
            ancho = np.r_[w0 * 2.2 + .045, w0 * 1.9 + .020, np.interp(g, [0, .12, .5, .82, .95, 1], [w0 * 1.7 + .008, w0 * 1.2, w0, w1, w1 * .8, w1 * .3])] / 2
            tg = np.gradient(eje, axis=0); tg /= np.hypot(*tg.T)[:, None]; q = np.c_[-tg[:, 1], tg[:, 0]]; colas.append(np.r_[eje + q * ancho[:, None], (eje - q * ancho[:, None])[::-1]])
        todo = np.concatenate([xy] + colas); lo, hi = todo.min(0), todo.max(0); self.lo, self.hi = lo, hi; tam = hi - lo
        self.esc = (N - 2 * MARGEN) / tam                                # píxeles por unidad, en cada eje (el ala llena su cuadro; la malla la regresa a su medida)
        px = lambda q: np.c_[(q[:, 0] - lo[0]) * self.esc[0] + MARGEN, (hi[1] - q[:, 1]) * self.esc[1] + MARGEN]
        def rell(q, im): cv2.fillPoly(im, [np.round(px(q) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        cuerpo = np.zeros((N, N), np.uint8); rell(xy, cuerpo); m = cuerpo.copy()
        for q in colas: b = np.zeros_like(m); rell(q, b); m = np.maximum(m, b)
        self.m = m.astype(np.float32) / 255
        gy, gx = np.mgrid[0:N, 0:N].astype(np.float32); ux, uy = (gx - MARGEN) / self.esc[0] + lo[0], hi[1] - (gy - MARGEN) / self.esc[1]
        self.X, self.Y, self.ux, self.uy = (gx - MARGEN) / (N - 2 * MARGEN), 1 - (gy - MARGEN) / (N - 2 * MARGEN), ux.astype(np.float32), uy.astype(np.float32)
        c = F0(A); th = np.unwrap(np.arctan2(xy[:, 1] - c[1], xy[:, 0] - c[0])); R = np.hypot(*(xy - c).T); s2 = s.copy()
        if th[-1] < th[0]: th, R, s2 = th[::-1], R[::-1], s2[::-1]
        tp = np.arctan2(uy - c[1], ux - c[0]); tp = th[0] + (tp - th[0]) % (2 * math.pi); o = np.argsort(th)
        S = np.interp(tp, th[o], s2[o]).astype(np.float32); RR = np.interp(tp, th[o], R[o]); tau = np.hypot(ux - c[0], uy - c[1]) / RR
        self.s, self.tau = S, tau.astype(np.float32); kk = np.floor(S * n); self.k = kk; self.c = (2 * (S * n - kk) - 1).astype(np.float32)
        seg = self.ancho = (l1 - l0) / n; self.dv = ((1 - abs(self.c)) * .5 * seg * np.clip(tau, .05, 1.2)).astype(np.float32); self.dentro = (S >= 0) & (S <= 1)
        # la orilla de afuera: contorno del conjunto (con colas), menos los costados
        cont, _j = cv2.findContours((m > 127).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); q = max(cont, key=len)[:, 0]
        es = np.ones((N, N), np.uint8) * 255; lados = es.copy(); si = ((S[q[:, 1], q[:, 0]] > -.01) & (S[q[:, 1], q[:, 0]] < 1.01)) | (cuerpo[q[:, 1], q[:, 0]] < 100)
        es[q[si, 1], q[si, 0]] = 0; lados[q[:, 1], q[:, 0]] = 0; k = self.esc.mean()
        self.d = cv2.distanceTransform(es, cv2.DIST_L2, 5) / k; self.dl = cv2.distanceTransform(lados, cv2.DIST_L2, 5) / k
        cos = np.ones((N, N), np.uint8) * 255; fr = (S[q[:, 1], q[:, 0]] <= .01) & (q[:, 1] < (N * .75 if len(A["pts"]) else N)); cos[q[fr, 1], q[fr, 0]] = 0; self.dcos = cv2.distanceTransform(cos, cv2.DIST_L2, 5) / k
        inn = np.ones((N, N), np.uint8) * 255; fi = S[q[:, 1], q[:, 0]] >= .99; inn[q[fi, 1], q[fi, 0]] = 0; self.din = cv2.distanceTransform(inn, cv2.DIST_L2, 5) / k
        # celda discal: de la raíz al centro del ala
        raiz = np.array(A["pts"][0][0]) * .5 + np.array(A["pts"][-1][0]) * .5; pun = lambda ss, tt: c + (np.array([np.interp(ss, s[orilla], xy[orilla, 0]), np.interp(ss, s[orilla], xy[orilla, 1])]) - c) * tt
        cel = np.array([raiz + (c - raiz) * .15, pun(0, .10) + [0, .015], pun(.02, .34), pun(.22, .32), pun(.42, .27), pun(.62, .30), pun(.80, .34), pun(.98, .22)]); im = np.zeros((N, N), np.uint8); rell(cel, im); im = (im > 127).astype(np.uint8)
        self.dc = (cv2.distanceTransform(im, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - im, cv2.DIST_L2, 5)) / k; self.raiz, self.F = raiz, c
        eje = (c - raiz) / np.hypot(*(c - raiz)); self.celU = ((ux - raiz[0]) * eje[0] + (uy - raiz[1]) * eje[1]) / (np.hypot(*(pun(.4, .28) - raiz))); self.r = np.hypot(ux - raiz[0], uy - raiz[1]).astype(np.float32)
        # venas: radios de la celda a la orilla, el borde de la celda y dos que corren desde la raíz
        v = np.where(self.dc < 0, self.dv, 9.); v = np.where(self.dentro, v, 9.); v = np.minimum(v, abs(self.dc) + .002)
        for ss in (-.10, 1.05):
            j = np.argmin(abs(s - ss)); e = xy[j] * .985 + c * .015; dx, dy = e - raiz; L = math.hypot(dx, dy); u = np.clip(((ux - raiz[0]) * dx + (uy - raiz[1]) * dy) / L**2, 0, 1); v = np.minimum(v, np.hypot(ux - raiz[0] - u * dx, uy - raiz[1] - u * dy))
        self.v = v.astype(np.float32); self.px = 1.4 / k

    CAMPOS = ("X", "Y", "ux", "uy", "s", "tau", "dv", "d", "dl", "dc", "dcos", "din", "celU", "r", "v")

    def movido(self, sem, amp=.0055):
        """Una copia con el pulso de la mano: todo corrido unas centésimas, distinto en cada especie. Así ninguna orilla sale de regla."""
        o = object.__new__(Campo); o.__dict__.update(self.__dict__); a = amp * self.esc.mean(); gy, gx = np.mgrid[0:N, 0:N].astype(np.float32)
        gx += ruido(sem, 46) * a + ruido(sem + 1, 13) * a * .35; gy += ruido(sem + 2, 46) * a + ruido(sem + 3, 13) * a * .35
        r = np.random.default_rng(sem + 4); gx += r.normal(size=gx.shape).astype(np.float32) * .7; gy += r.normal(size=gx.shape).astype(np.float32) * .7        # las escamas: la orilla de cada mancha es de puntitos
        for f in Campo.CAMPOS: setattr(o, f, cv2.remap(getattr(self, f).astype(np.float32), gx, gy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE))
        o.k = np.floor(o.s * o.n); o.c = 2 * (o.s * o.n - o.k) - 1; o.dentro = (o.s >= 0) & (o.s <= 1); return o


def F0(A):
    """Centro del abanico de venas."""
    P = np.array([q for q, _e in A["pts"]]); b = (P[0] + P[-1]) / 2; m = (P[A["p"]] + P[A["t"]]) / 2; return b + (m - b) * .46


# ── El pincel ─────────────────────────────────────────────────────────────────────────────────
def hexa(h): h = h if len(h) == 6 else "".join(x * 2 for x in h); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def su(a, b, x): t = np.clip((x - a) / (b - a + 1e-9), 0, 1); return t * t * (3 - 2 * t)


class Pincel:
    def __init__(self, campo, sem):
        self.o = campo; self.q = campo.movido(sem); self.sem = sem; self.C = np.zeros((N, N, 3), np.float32); self.A = np.ones((N, N), np.float32); self.no = 0; self.r = np.random.default_rng(sem + 77)

    def pon(self, a, c): a = np.clip(a, 0, 1)[..., None]; self.C += (c - self.C) * a; self.A = np.maximum(self.A, a[..., 0])
    def borde(self, x, w=None): w = w or self.q.px * 1.2; return su(-w, w, x)                       # orilla limpia de lo que va de − (afuera) a + (adentro)
    def ru(self, esc): self.no += 1; return ruido(self.sem * 7 + self.no * 131, esc)
    def celdas(self, e):
        """Qué celdas: «2-5», «0,3,4» o todas las de la orilla."""
        q = self.q
        if not e: return q.dentro.astype(np.float32)
        m = np.zeros((N, N), np.float32)
        for t in e.split(","):
            a, b = (t.split("-") + [t])[:2] if "-" in t[1:] else (t, t); a, b = float(a), float(b); w = .06; x = q.s * q.n; m = np.maximum(m, su(a - w, a + w, x) * (1 - su(b + 1 - w, b + 1 + w, x)))
        return m
    def jit(self, amp):                                                                    # cada celda, un poquito distinta de la otra
        t = self.r.normal(size=self.q.n + 3).astype(np.float32) * amp; return t[np.clip(self.q.k + 1, 0, self.q.n + 2).astype(int)]

    # — órdenes —  (cel: celdas · col: colores · a: números)
    def f(self, cel, col, a):
        q = self.q; t = su(a[0] if a else .15, a[1] if len(a) > 1 else .95, q.r + self.ru(60) * .02); self.C[:] = col[0] + (col[-1] - col[0]) * t[..., None]
    def bas(self, cel, col, a): self.pon((1 - su(a[0] * (1 - (a[1] if len(a) > 1 else .8)), a[0], self.q.r + self.ru(16) * .015)) * (a[2] if len(a) > 2 else 1), col[0])
    def borde_(self, cel, col, a):
        q = self.q; w0, w1, on = a[0], a[1] if len(a) > 1 else a[0], a[2] if len(a) > 2 else 0
        w = w0 + (w1 - w0) * np.clip(q.s, 0, 1) + on * (abs(q.c)**2.0 - .45) * .06; self.pon(self.borde(w - q.d) * self.celdas(cel), col[0])
    def cos(self, cel, col, a): self.pon(self.borde(a[0] * (1 if len(a) < 2 else 1 + (a[1] - 1) * np.clip(self.q.r, 0, 1)) - self.q.dcos), col[0])
    def inn(self, cel, col, a): self.pon(self.borde(a[0] - self.q.din, a[1] if len(a) > 1 else None), col[0])
    def ap(self, cel, col, a):
        q = self.q; e, g = a[0], a[1]; irr = a[2] if len(a) > 2 else .01; A = self.o; ap = self.punto(0.); to = self.punto(g); co = A.raiz + (ap - A.raiz) * e + [0, .05]
        n = np.array([to[1] - co[1], -(to[0] - co[0])]); n /= np.hypot(*n) + 1e-9; n = n if n @ (ap - co) > 0 else -n; x = (q.ux - co[0]) * n[0] + (q.uy - co[1]) * n[1] + self.ru(26) * irr
        self.pon(self.borde(x + (a[3] if len(a) > 3 else 0) * (.3 - abs(q.c)) * .05 * q.dentro, a[4] if len(a) > 4 else None), col[0])
    def punto(self, s): o = self.o; ok = (abs(o.s - s) < .02) & (o.m > .5) & (o.d < .02); y, x = np.nonzero(ok); return np.array([o.ux[y, x].mean(), o.uy[y, x].mean()])
    def ban(self, cel, col, a):
        q = self.q; t = a[0] + (a[1] - a[0]) * np.clip(q.s, 0, 1); w = a[2] + ((a[3] if len(a) > 3 else a[2]) - a[2]) * np.clip(q.s, 0, 1); ir = a[4] if len(a) > 4 else .15; on = a[5] if len(a) > 5 else 0
        self.pon(self.borde(w * (1 + self.jit(ir)) - abs(q.d - t + on * (abs(q.c)**1.6 - .4) * .05 + self.jit(ir * .25 * a[2]))) * self.celdas(cel), col[0])
    def fra(self, cel, col, a):
        q = self.q; x0, y0, x1, y1, w0 = a[:5]; w1 = a[5] if len(a) > 5 else w0; cu = a[6] if len(a) > 6 else 0; ir = (a[7] if len(a) > 7 else .008) * .5
        dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy); u = ((q.X - x0) * dx + (q.Y - y0) * dy) / L**2; v = ((q.X - x0) * -dy + (q.Y - y0) * dx) / L - cu * 4 * u * (1 - u) + self.ru(24) * ir
        w = w0 + (w1 - w0) * np.clip(u, 0, 1); w = w * (1 - .16 * np.clip(abs(q.c), 0, 1)**3 * q.dentro) * np.sqrt(np.clip(1 - np.clip(abs(2 * u - 1) / 1.04, 0, 1)**10, 0, 1))      # se angosta un poco en cada vena y remata en punta redonda
        self.pon(self.borde(np.minimum(w - abs(v), np.minimum(u + .02, 1.02 - u) * L + w * .5), self.q.px * 1.6), col[0])
    def man(self, cel, col, a):
        q = self.q; x, y, rx = a[:3]; ry = a[3] if len(a) > 3 else rx; g = math.radians(a[4]) if len(a) > 4 else 0; ir = (a[5] if len(a) > 5 else .10) * .7
        X, Y = q.X - x, q.Y - y; X, Y = X * math.cos(g) + Y * math.sin(g), -X * math.sin(g) + Y * math.cos(g); e = 1 - np.sqrt((X / rx)**2 + (Y / ry)**2) + self.ru(34) * ir - .10 * np.clip(abs(q.c), 0, 1)**4 * q.dentro * (rx > .05)
        for i, c in enumerate(col): self.pon(self.borde(e - i / len(col) * .8, .06 * .05 / max(rx, .02) + .03), c)
    def pol(self, cel, col, a):
        q = self.q; x, y, r = a[:3]; ry = a[3] if len(a) > 3 else r; k = a[4] if len(a) > 4 else .8; e = np.sqrt(((q.X - x) / r)**2 + ((q.Y - y) / ry)**2); self.pon(np.exp(-e * e * 1.6) * k * (1 + self.ru(4) * .12), col[0])
    def pts(self, cel, col, a):
        q = self.q; d, r = a[0], a[1]; es = a[2] if len(a) > 2 else 1; ir = a[3] if len(a) > 3 else .12; af = a[4] if len(a) > 4 else 1        # af: de la punta a la esquina, cuánto cambia el tamaño
        rr = r * (1 + self.jit(ir)) * (1 + (af - 1) * np.clip(q.s, 0, 1)); y = (q.d - d - self.jit(.004)) / es; x = q.c * .5 * self.seg(); e = rr - np.hypot(x, y); m = self.celdas(cel) * q.dentro
        for i, c in enumerate(col): self.pon(self.borde(e - rr * i / len(col)) * m, c)
    def seg(self): return self.o.ancho * np.clip(self.q.tau, .3, 1.1)
    def lun(self, cel, col, a):
        q = self.q; d, r, g = a[0], a[1], a[2] if len(a) > 2 else .4; x = q.c * .5 * self.seg(); y = q.d - d; e = np.minimum(r * (1 + self.jit(.08)) - np.hypot(x, y), np.hypot(x, y + r * g) - r * .92); self.pon(self.borde(e) * self.celdas(cel) * q.dentro, col[0])
    def che(self, cel, col, a):
        q = self.q; d, w, h = a[0], a[1], a[2] if len(a) > 2 else .05; self.pon(self.borde(w - abs(q.d - d - h * (1 - abs(q.c)))) * self.celdas(cel) * su(.0, .12, 1 - abs(q.c)), col[0])
    def bar(self, cel, col, a):                                                            # rayitas a lo largo de cada celda, de d0 a d1
        q = self.q; d0, d1, w = a[0], a[1], a[2] if len(a) > 2 else .6; m = (d0 + d1) / 2; l = (d1 - d0) / 2 * (1 + self.jit(.14)); y = (q.d - m) / np.maximum(l, .004); e = (w * np.sqrt(np.clip(1 - np.clip(y, -1, 1)**4, 0, 1)) - abs(q.c)) * .5 * self.seg()
        self.pon(self.borde(np.minimum(e, (1 - abs(y)) * l)) * self.celdas(cel) * q.dentro, col[0])
    def ojo(self, cel, col, a):
        q = self.q; k, d, r = a[:3]; o = self.o; y, x = np.unravel_index(np.argmin(np.where((o.m > .5) & o.dentro, abs(o.s * o.n - k - .5) * .12 + abs(o.d - d), 9.)), (N, N)); x, y = q.ux - o.ux[y, x], q.uy - o.uy[y, x]        # redondo de verdad: se mide desde su centro
        e = np.hypot(x, y) / r + self.ru(30) * .03; n = len(col) - 1
        for i in range(n): self.pon(self.borde(1 - i / n * .86 - e, .05 + .0015 / r), col[i])
        self.pon(self.borde(.16 - np.hypot(x / r + .18, y / r - .16), .06), col[-1])
    def ven(self, cel, col, a): w = a[0] * .005; self.pon(self.borde(w * (1 + 1.2 * su(.25, 0, self.q.d)) - self.q.v, max(self.q.px * 1.1, w * .5)) * (a[1] if len(a) > 1 else 1), col[0])
    def cel_(self, cel, col, a): self.pon(self.borde(self.q.dc - (a[0] if a else 0)), col[0])
    def bac(self, cel, col, a):                                                            # n barras que cruzan la celda discal
        q = self.q; n, w = a[0], a[1]; u0 = a[2] if len(a) > 2 else .35; u = (q.celU - u0) / (1 - u0) * n + self.ru(18) * .06; e = w - abs((u % 1) - .5); self.pon(self.borde(e, .05) * self.borde(q.dc) * (u > 0) * (u < n), col[0])
    def ond(self, cel, col, a): q = self.q; d, am, w = a[:3]; self.pon(self.borde(w - abs(q.d - d + am * (abs(q.c)**1.5 - .45))) * self.celdas(cel) * (a[3] if len(a) > 3 else 1), col[0])
    def mot(self, cel, col, a): k, es = a[0], a[1]; x = self.ru(es) * .7 + self.ru(es * .4) * .4; self.pon(su(1 - k * 1.6, 1.3 - k * 1.2, x) * (a[2] if len(a) > 2 else .8), col[0])
    def rip(self, cel, col, a):                                                            # rizado finito, atravesado a las venas
        q = self.q; f = a[0]; x = np.sin((q.r * f + self.ru(18) * .5 + self.ru(7) * .18) * 6.283); self.pon(su(.25, .8, x) * (a[1] if len(a) > 1 else .5) * (.55 + .45 * np.clip(self.ru(30) + .5, 0, 1)), col[0])
    def vid(self, cel, col, a):                                                            # vidrio: lo ya pintado se vuelve transparente (a: cuánto se ve · hasta dónde de la orilla)
        q = self.q; m = self.borde(q.d - (a[1] if len(a) > 1 else .05), .012) * self.borde(q.dcos - .015, .008) * self.borde(q.v - .006, .003) * (self.celdas(cel) if cel else 1); m = np.clip(m, 0, 1); self.C += (col[0] - self.C) * m[..., None]; self.A = 1 - m * (1 - a[0])
    def fle(self, cel, col, a):                                                            # flecos de la orilla, a cuadros si hay dos colores
        q = self.q; w = a[0] if a else .018; m = self.borde(w - q.d) * q.dentro; self.pon(m, col[0])
        if len(col) > 1: self.pon(m * self.borde(.45 - abs(abs(q.c) - 1), .1), col[1])
    def och(self, cel, col, a):                                                            # el «88» de Diaethria: dos pares de aros dentro de tres anillos
        q = self.q; x, y = q.X - a[0], q.Y - a[1]; g = math.radians(a[2]); X, Y = x * math.cos(g) + y * math.sin(g), -x * math.sin(g) + y * math.cos(g)
        sup = lambda cx, cy, rx, ry: np.sqrt(((X - cx) / rx)**2 + ((Y - cy) / ry)**2)
        e = sup(0, 0, .30, .40); lin = lambda v, w: self.borde(w - abs(v), .02)
        for r in (1.0, 1.32): self.pon(lin(e - r, .055), col[0])
        for cx in (-.115, .115):
            for cy, ry in ((.12, .115), (-.12, .115)): z = sup(cx, cy, .078, ry); self.pon(self.borde(1.18 - z, .05), col[0]); self.pon(self.borde(.62 - z, .06), col[1] if len(col) > 1 else hexa("fff"))

    NOMBRES = {"borde": "borde_", "cel": "cel_"}

    def pinta(self, renglon):
        for t in renglon.split():
            cab, *nums = t.split(":"); cab, *col = cab.split("#"); col = [hexa(h) for h in col[0].split("/")] if col else [hexa("000")]; nom, *cel = cab.split("@")
            getattr(self, self.NOMBRES.get(nom, nom))(cel[0] if cel else "", col, [float(x) for y in nums for x in y.split(",")])
        return self

    def acaba(self, brillo=0):
        """Lo que hace que parezca ala y no dibujo: escamas en hileras, venas en relieve, pelusa en la raíz y un pigmento que nunca es parejo."""
        q, o = self.q, self.o; r = np.random.default_rng(self.sem + 9); L = np.ones((N, N), np.float32)
        L += (r.normal(size=(N, N)) * .065).astype(np.float32); claro = su(.62, .92, self.C.min(2)); L += ruido(self.sem + 11, 5) * .035 * (1 - .5 * claro) + ruido(self.sem + 12, 40) * .030 * (1 - .75 * claro)
        L += .05 * np.sin(o.c * 21 + ruido(self.sem + 13, 22) * 2) * su(.2, .8, o.tau) * o.dentro                                   # hebras a lo largo de cada celda
        L += .085 * np.exp(-((o.v - .012) / .006)**2) - .10 * np.exp(-(o.v / .0035)**2)                                              # la vena: su sombra y su filo de luz
        L -= .20 * np.exp(-(o.r / .10)**2) + .10 * np.exp(-(o.dl / .010)**2)
        C = np.clip(self.C, .012, 1) * L[..., None] * (1 - .07 * claro[..., None]); C *= 1 + (ruido(self.sem + 14, 26) * (1 - .8 * claro))[..., None] * np.array([.012, 0, -.018], np.float32); return np.clip(C, 0, 1), np.clip(self.A, 0, 1) * o.m


CAMPOS = {}


def campo(forma_, cual):
    if (forma_, cual) not in CAMPOS: CAMPOS[forma_, cual] = Campo(F[forma_][cual])
    return CAMPOS[forma_, cual]
