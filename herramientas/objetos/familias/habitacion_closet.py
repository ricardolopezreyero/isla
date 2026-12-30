# RLR · Isla La Encantada — Ricardo López Reyero
# Familia HABITACIÓN, sección clóset: ganchos, batas, pantuflas, caja fuerte, plancha, lavandería y ropa de quien
# está hospedado. Las prendas colgadas tienen el origen en la BARRA (z = 0) y caen hacia abajo; van en el plano XZ.
import math

import numpy as np

from familias.habitacion import ATLAS, CUERO, CUERO_OSC, IMP, cara, gancho_alambre, hoja, suela
from lib import PI, curva, mezcla, objeto, rect_redondo
from telas import Prenda, almohada, anillo, bordado, cinto, crin, cuello, doblada, grava, losa, manga, pespunte, solapa

_RLR = "Ricardo López Reyero"


# ── Batas y ropa colgada ────────────────────────────────────────────────────────────────────────────────────
def _bata(c, c2):
    """Bata cruzada de rizo: cuello chal de una pieza, cinturón anudado con sus dos caídas, bolsas cosidas y puño vuelto."""
    def f(o):
        gancho_alambre(o, 0.40)
        pr = Prenda(lambda v: 0.208 + 0.052 * v - 0.012 * math.exp(-((v - 0.46) / 0.09) ** 2), lambda v: 0.058 + 0.020 * math.sin(PI * min(1, v * 1.05)) + 0.012 * v, 1.03, hombro=0.068, cuello=0.060,
                    escote=lambda v: 0.060 * max(0.0, 1 - v / 0.43) ** 0.85, pliegues=5, hondo=0.013, sem=0.6)
        pr.cuerpo(o, "rizo", c, nu=7, nv=9)
        for s in (-1, 1):
            manga(o, pr, s, 0.56, (0.080, 0.066), "rizo", c, puno=c2, sale=0.014, seg=7)
        solapa(o, pr, 0.45, 0.068, "rizo", c2, grueso=0.009)
        pr.parche(o, 0.026, -0.004, 0.50, 0.992, "rizo", c2, sale=0.0065, nu=1, nv=4)                       # la hoja que cruza encima, con su vista
        cinto(o, pr, 0.435, 0.046, "rizo", c2, sale=0.008)
        for x0, x1 in ((0.088, 0.196), (-0.088, -0.196)):                                                  # bolsas de parche con su vuelta
            pr.parche(o, x0, x1, 0.615, 0.745, "rizo", c, sale=0.008); pr.parche(o, x0 * 0.985, x1 * 1.004, 0.608, 0.640, "rizo", c2, sale=0.0115, nv=1)
        n = pr.frente(0.012, 0.455, 0.016)                                                                  # nudo y caídas
        with o.en(n[0], n[1], n[2] - 0.004, ry=-16):
            o.mullido(0.050, 0.030, 0.046, "rizo", c2, r=0.0145, n=(1, 1, 1), infla=0.002)
        for s, L in ((-1, 0.40), (1, 0.33)):
            p = curva([(n[0] + s * 0.006, n[1] + 0.004, n[2] + 0.010), (n[0] + s * 0.030, n[1] + 0.012, n[2] - 0.055), (n[0] + s * 0.034, n[1] + 0.012, n[2] - L * 0.55), (n[0] + s * 0.028, n[1] + 0.016, n[2] - L)], 2)
            o.tubo(p, [0.012] + [0.021] * (len(p) - 1), "rizo", 6, c2, aplasta=0.30)
        if o.fino:
            bordado(o, lambda x, z: pr.frente(0.142 + x, 0.692 - z / pr.largo, 0.0092), 0.026, "#b8975a", mat="rizo", hilo=0.0010)
            for s in (-1, 1):                                                                               # la tira de donde cuelga, trabillas y pespuntes
                a = pr.punto(s * pr.medio(0.44) * 0.96, 0.425, 1, 0.012); b = pr.punto(s * pr.medio(0.49) * 0.96, 0.492, 1, 0.012)
                o.tubo([a, (a + b) / 2 + [s * 0.004, 0.002, 0], b], 0.0030, "rizo", 5, c2, aplasta=0.6)
                pespunte(o, [pr.frente(s * x, 0.652, 0.0122) for x in np.linspace(0.092, 0.192, 6)], mezcla(c2, "#7a6a4a", 0.35), paso=0.006, mat="rizo")
                pespunte(o, [pr.frente(s * x, 0.984, 0.0012) for x in np.linspace(0.030, 0.235, 12)], mezcla(c, "#7a6a4a", 0.30), paso=0.008, mat="rizo")
    return f


objeto("bata_blanca", "Bata de rizo blanca", "clóset", donde="clóset o gancho del baño", max_tris=1990, v=3)(_bata("#f6f3ec", "#efe9dc"))
objeto("bata_arena", "Bata de rizo color arena", "clóset", donde="clóset o gancho del baño", max_tris=1990, v=3)(_bata("#d9c7a6", "#c9b38e"))


@objeto("gancho_madera", "Gancho de nogal", "clóset", medidas=(0.43, 0.016, 0.19), donde="barra del clóset", max_tris=420, v=2)
def gancho_madera(o):
    with o.en(0, 0, 0.177):
        gancho_alambre(o, 0.42)


@objeto("gancho_faldas", "Gancho con pinzas", "clóset", donde="barra del clóset", max_tris=640, v=2)
def gancho_faldas(o):
    with o.en(0, 0, 0.21):
        gancho_alambre(o, 0.38)
        o.tubo([(-0.172, 0, -0.195), (0.172, 0, -0.195)], 0.0026, "laton", 7)
        for s in (-1, 1):
            o.tubo(curva([(s * 0.166, 0, -0.150), (s * 0.168, 0, -0.176), (s * 0.172, 0, -0.195)], 2), 0.0020, "laton", 5)
            with o.en(s * 0.11, 0, -0.2115):                       # pinza: dos quijadas forradas, el resorte y sus orejas
                for l in (-1, 1):
                    with o.en(0, l * 0.0052, 0, rx=-l * 9):
                        o.caja(0.032, 0.0026, 0.030, "laton", r=0.0008 if o.fino else 0)
                    with o.en(0, l * 0.0022, 0.001):
                        o.caja(0.028, 0.0022, 0.010, "mate", "#2a2320")
                anillo(o, 0.0042, 0.0011, "laton", n=8 if o.fino else 5, lados=4 if o.fino else 3, z=0.0165, ry=90)


def _camisa(c, largo=0.72, manga_=0.27, guaya=False, mat="textil"):
    """Camisa con cuello de verdad, tapeta, botones, bolsa y puños; la guayabera, con alforzas y sus cuatro bolsas."""
    def f(o):
        gancho_alambre(o, 0.40); cl = mezcla(c, "#ffffff", 0.22); cs = mezcla(c, "#5a5040", 0.22)
        pr = Prenda(lambda v: 0.205 + 0.034 * v, lambda v: 0.046 + 0.014 * math.sin(PI * min(1, v * 1.1)) + 0.006 * v, largo, hombro=0.062, cuello=0.056, escote=lambda v: 0.026 * max(0.0, 1 - v / 0.085), pliegues=4, hondo=0.010, sem=1.4, baja=0.030)
        pr.cuerpo(o, mat, c, nu=6, nv=7)
        for s in (-1, 1):
            manga(o, pr, s, manga_, (0.070, 0.060 if guaya else 0.043), mat, c, abre=0.090 if guaya else 0.055, puno=cl, sale=0.010, seg=7)
        cuello(o, pr, mat, cl)
        pr.parche(o, 0.016, -0.016, 0.080, 0.985, mat, cl, sale=0.0042, nu=1, nv=5)
        bol = [(0.060, 0.148, 0.235, 0.375)] + ([(-0.060, -0.148, 0.235, 0.375), (0.060, 0.162, 0.690, 0.855), (-0.060, -0.162, 0.690, 0.855)] if guaya else [])
        for x0, x1, v0, v1 in bol:
            pr.parche(o, x0, x1, v0, v1, mat, c, sale=0.0040, nu=1, nv=1); pr.parche(o, x0, x1, v0 - 0.004, v0 + 0.026, mat, cl, sale=0.0056, nu=1, nv=1)
        if guaya:                                                  # alforzas: tres pliegues finos a cada lado, del hombro al ruedo
            for x in (0.084, 0.104, 0.124):
                for s in (-1, 1):
                    pr.parche(o, s * (x - 0.0034), s * (x + 0.0034), 0.075, 0.985, mat, cl, sale=0.0066 if o.fino else 0.0062, nu=1, nv=4)
        for i in range(6):
            p = pr.frente(0.0, 0.115 + i * 0.152, 0.0046)
            with o.en(*p, rx=-90):
                o.cilindro(0.0056, 0.0020, "brillo", 9 if o.fino else 7, "#f0e8d6", bisel=0.0007 * o.fino)
                if o.fino:
                    for q in range(4):
                        with o.en(0.0014 * math.cos(q * PI / 2 + 0.7), 0.0014 * math.sin(q * PI / 2 + 0.7), 0.0020):
                            o.cilindro(0.0005, 0.0002, "brillo", 5, "#4a3a2a")
        if o.fino:
            for s in (-1, 1):
                pespunte(o, pr.linea(s * 0.0135, 0.09, 0.98, 14, 0.0046), cs, r=0.0005, paso=0.0048); pespunte(o, [pr.frente(s * x, 0.975, 0.0008) for x in np.linspace(0.02, 0.22, 10)], cs, r=0.0005, paso=0.0050)
    return f


objeto("camisa_lino", "Camisa de lino celeste", "clóset", donde="colgada en el clóset", max_tris=1900, v=3)(_camisa("#a9c9d4", manga_=0.54))
objeto("guayabera", "Guayabera blanca", "clóset", donde="colgada en el clóset", max_tris=2100, v=3)(_camisa("#f3efe4", largo=0.74, guaya=True))


def _vestido(c, c2):
    """Vestido largo de lino: corpiño con pinzas, tirantes, cinturón de tela con lazo y falda al bies que cae en canutos."""
    def f(o):
        gancho_alambre(o, 0.36)
        med = lambda v: 0.138 - 0.026 * math.exp(-((v - 0.30) / 0.10) ** 2) + 0.185 * max(0, v - 0.30) ** 1.05
        pr = Prenda(med, lambda v: 0.050 + 0.010 * math.exp(-((v - 0.10) / 0.07) ** 2) + 0.045 * max(0, v - 0.3), 1.12, z0=-0.185, hombro=-0.012, cuello=0.075, pliegues=11, hondo=0.0, sem=0.4, baja=0.034)
        base = pr.punto                                            # los canutos de la falda nacen en la cintura
        pr.punto = lambda x, v, lado=1.0, sale=0.0: base(x, v, lado, sale) + np.array([0, lado * 0.024 * max(0.0, v - 0.31) ** 0.8 * math.sin(x / med(v) * 15 + lado * 0.8 + v) * (1 - min(1, abs(x) / med(v)) ** 5), -0.010 * max(0, v - 0.4) * math.sin(x / med(v) * 4.5 + lado) - 0.050 * max(0.0, (abs(x) / med(v) - 0.66) / 0.34) ** 1.6 * max(0.0, 1 - v / 0.11)])      # la sisa baja en curva hacia el costado
        pr.cuerpo(o, "textil", c, nu=12, nv=9, filas=(0, 0.09, 0.185, 0.262, 0.284, 0.318, 0.355, 0.50, 0.67, 0.84, 1))      # la tela tiene fila arriba y abajo del cinturón: así su sombra no se riega por el talle
        for s in (-1, 1):                                          # tirantes: del corpiño, sobre el gancho, a la espalda
            a, b = pr.punto(s * 0.080, 0.004, 1, 0.002), pr.punto(s * 0.070, 0.0, -1, 0.002)
            o.tubo(curva([a, (s * 0.084, 0.014, -0.128), (s * 0.084, -0.002, -0.108), (s * 0.080, -0.014, -0.128), b], 2), 0.0046, "textil", 4, c2, aplasta=0.35, tapas=False)
        cinto(o, pr, 0.285, 0.036, "textil", c2, sale=0.005, n=18)
        n = pr.frente(0.045, 0.300, 0.010)                         # lazo a un costado
        for s in (-1, 1):
            o.tubo(curva([(n[0], n[1], n[2]), (n[0] + s * 0.030, n[1] + 0.008, n[2] + 0.014), (n[0] + s * 0.050, n[1] + 0.006, n[2] + 0.002), (n[0] + s * 0.030, n[1] + 0.012, n[2] - 0.010), (n[0], n[1] + 0.002, n[2])], 2), 0.0085, "textil", 4, c2, aplasta=0.25, tapas=False)
            o.tubo(curva([(n[0], n[1], n[2]), (n[0] + s * 0.014, n[1] + 0.012, n[2] - 0.08), (n[0] + s * 0.020, n[1] + 0.018, n[2] - 0.20 - 0.03 * s)], 3), [0.005] + [0.011] * 6, "textil", 4, c2, aplasta=0.22, tapas=False)
        with o.en(n[0], n[1] + 0.004, n[2] - 0.008):
            o.mullido(0.016, 0.012, 0.018, "textil", c2, r=0.0055, n=(1, 1, 1))
        if o.fino:
            cs = mezcla(c, "#2a1a10", 0.28)
            pespunte(o, [pr.frente(x, 0.010, 0.0010) for x in np.linspace(-0.12, 0.12, 14)], cs, r=0.0005, paso=0.005); pespunte(o, [pr.frente(x, 0.986, 0.0010) for x in np.linspace(-0.26, 0.26, 40)], cs, r=0.0006, paso=0.007)
            for s in (-1, 1):
                pespunte(o, pr.linea(lambda v, s=s: s * (0.062 - 0.05 * v), 0.05, 0.27, 8, 0.0008), cs, r=0.0005, paso=0.0045)
    return f


objeto("vestido_coral", "Vestido largo coral", "clóset", donde="colgado en el clóset", max_tris=1920, v=4)(_vestido("#e07a5c", "#f3d9b8"))
objeto("vestido_mar", "Vestido largo azul mar", "clóset", donde="colgado en el clóset", max_tris=1920, v=4)(_vestido("#2f7f8a", "#e8d9b0"))


# ── Calzado ─────────────────────────────────────────────────────────────────────────────────────────────────
def horma(w, l, pie):
    """El contorno de la suela, leído a lo largo: y → (orilla de adentro, orilla de afuera)."""
    q = np.array(suela(w, l, pie)); ys = np.linspace(-l / 2 * 0.999, l / 2 * 0.999, 60); lo, hi = [], []
    for y in ys:
        xs = [a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) for a, b in zip(q, np.roll(q, -1, 0)) if (a[1] - y) * (b[1] - y) <= 0 and a[1] != b[1]]
        lo.append(min(xs) if xs else 0); hi.append(max(xs) if xs else 0)
    return lambda y: (float(np.interp(y, ys, lo)), float(np.interp(y, ys, hi)))


def _pantufla(o, pie, c, c2, sello=True):
    """Pantufla de rizo: suela antiderrapante, plantilla acolchada con ribete y empeine en media luna que cierra redondo en la punta."""
    w, l = 0.100, 0.275
    ns = 4 if o.fino else 2; o.extrusion(suela(w, l, pie, ns), 0.010, "mate", "#b9a27a", bisel=0.002, fondo=True)
    with o.en(0, 0, 0.009):                                        # la plantilla se mete bajo el empeine: así no asoma en la punta
        o.extrusion([(x * (1 - 0.13 * min(1, max(0, y + 0.02) / 0.05)), y * (1 - 0.06 * (y > 0.02))) for x, y in suela(w * 0.985, l * 0.99, pie, ns)], 0.013, "rizo", c, bisel=0.006)
    h = horma(w * 0.99, l * 0.995, pie); y0, y1 = -0.018, l / 2 * 0.985; nu, nv = (14, 9) if o.fino else (8, 6)

    def f(u, v, k=1.0):
        a = PI * u; y = y0 + (y1 - y0) * math.sin(v * PI / 2) - 0.026 * math.sin(a) ** 1.5 * (1 - v) ** 2
        x0, x1 = h(y0 + (y1 - y0) * math.sin(v * PI / 2)); m, d = (x0 + x1) / 2, (x1 - x0) / 2
        alto = (0.050 - 0.014 * v) * math.sqrt(max(0.0, 1 - v ** 5))
        return (m - d * k * math.cos(a), y * (1 if k == 1 else 0.985), 0.011 + alto * k * math.sin(a) ** 0.72 * (1 + 0.03 * math.sin(a * 5 + v * 4)))
    o.rejilla(f, nu, nv, "rizo", c); o.rejilla(lambda u, v: f(u, v * 0.9, 0.86), nu, 2, "rizo", mezcla(c, "#5a4a34", 0.34), voltea=True)
    o.tubo([f(i / nu, 0.0, 0.97) for i in range(nu + 1)], 0.0052, "rizo", 6 if o.fino else 4, c2)
    if o.fino:                                                     # el volcán bordado y el pespunte de la suela
        bordado(o, lambda x, z: tuple(np.array(f(0.5 + x / 0.105, 0.36 - z / 0.200)) + [0, 0, 0.0010]), 0.0165, c2, "rizo", 0.0009)
        b = suela(w * 0.93, l * 0.945, pie); pespunte(o, [(x, y, 0.0205) for x, y in b if y < y0], mezcla(c, "#8a7a5a", 0.4), paso=0.006, mat="rizo")


def _par(c, c2):
    def f(o):
        for s in (-1, 1):
            with o.en(s * 0.062, 0.006 * s, 0, rz=-s * 5):
                _pantufla(o, s, c, c2)
    return f


objeto("pantuflas_blancas", "Pantuflas de rizo", "clóset", medidas=(0.24, 0.295, 0.062), donde="clóset, junto a la cama, baño", max_tris=1200, v=3)(_par("#f6f3ec", "#c9b38e"))
objeto("pantuflas_arena", "Pantuflas color arena", "clóset", medidas=(0.24, 0.295, 0.062), donde="clóset, junto a la cama, baño", max_tris=1200, v=3)(_par("#d9c7a6", "#1f7f86"))


def _zapato(o, pie, c, suela_c="#efe9dc", vestir=False):
    """Zapato con horma: suela con su filo, puntera, empeine que sube a la boca, lengüeta, agujetas cruzadas y forro."""
    w, l = (0.092, 0.292) if vestir else (0.098, 0.286); hs = 0.015 if vestir else 0.025; n = 36 if o.fino else 18 if vestir else 17
    q = np.array(suela(w, l, pie, 6)); k = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([q, q[:1]]), axis=0), axis=1))]); Q = np.vstack([q, q[:1]]); U_ = np.arange(n) / n      # más puntos en la punta, que es donde se nota lo redondo
    B = np.column_stack([np.interp(k[-1] * (U_ + 0.42 * np.sin(2 * PI * U_) / (2 * PI)), k, Q[:, i]) for i in (0, 1)])
    if vestir:
        o.extrusion([tuple(p) for p in B * [1.0, 1.0]], hs * 0.55, "mate", suela_c, bisel=0.0015, fondo=True)
        with o.en(0, -0.092, 0):
            o.extrusion([tuple(p) for p in B[B[:, 1] < -0.055] * [0.98, 1] + [0, 0.092]], hs + 0.004, "mate", suela_c, bisel=0.001)
    else:
        o.extrusion([tuple(p) for p in B * [1.03, 1.015]], hs, "mate", suela_c, bisel=0.004, fondo=True)
    z0 = hs * (0.5 if vestir else 0.92); X, Y = B[:, 0], B[:, 1]; t = np.clip((Y + 0.13) / 0.27, 0, 1); a = np.arctan2(Y + 0.062, X * 1.6)
    boca = np.column_stack([0.0265 * np.cos(a) + pie * 0.001, -0.068 + 0.060 * np.sin(a), 0.080 + 0.016 * np.sin(a) ** 2 * (np.sin(a) > 0) + 0.010 * (np.sin(a) < -0.6) - 0.012 * np.cos(a) ** 2])
    punta = 0.040 if vestir else 0.050
    ctrl = np.column_stack([X * (0.99 if not vestir else 0.97), Y * 0.985, punta + 0.014 * (1 - t) + 0.010 * np.sin(PI * np.clip(t, 0, 1)) + z0 * 0.4])
    base = np.column_stack([X * 0.985, Y * 0.99, np.full(n, z0)]); P = []; m = 8 if o.fino else 5
    for i in range(m + 1):
        s = i / m; P.append(base * (1 - s) ** 2 + ctrl * 2 * s * (1 - s) + boca * s * s)
    piel = np.array(P); m1 = m + 1; i, j = np.meshgrid(np.arange(m), np.arange(n), indexing="ij"); j2 = (j + 1) % n
    T = np.concatenate([np.stack([i * n + j, i * n + j2, (i + 1) * n + j2], -1).reshape(-1, 3), np.stack([i * n + j, (i + 1) * n + j2, (i + 1) * n + j], -1).reshape(-1, 3)])
    if pie < 0:
        T = T[:, [0, 2, 1]]
    o.malla(piel.reshape(-1, 3), T, "cuero", c, 180)
    dentro = np.vstack([boca, boca * [0.93, 0.96, 0.9] + [0, -0.003, 0], boca * [0.95, 1.05, 0] + [0, 0.004, hs + 0.012]]); i, j = np.meshgrid(np.arange(2), np.arange(n), indexing="ij"); j2 = (j + 1) % n
    T = np.concatenate([np.stack([i * n + j, i * n + j2, (i + 1) * n + j2], -1).reshape(-1, 3), np.stack([i * n + j, (i + 1) * n + j2, (i + 1) * n + j], -1).reshape(-1, 3)])
    dentro = np.vstack([dentro, dentro[-n:].mean(0)]); T = np.vstack([T, [(2 * n + q_, 2 * n + (q_ + 1) % n, 3 * n) for q_ in range(n)]])
    o.malla(dentro, T if pie > 0 else T[:, [0, 2, 1]], "cuero", mezcla("#c9a878" if not vestir else "#a87a4a", "#2a1a10", 0.25), 60)
    # el empeine por dentro de la piel: y → punto de la línea de en medio (para lengüeta y agujetas)
    fr = int(np.argmax(Y)); linea = piel[:, fr]; o_ = np.argsort(linea[:, 1]); emp = lambda y: np.array([np.interp(y, linea[o_, 1], linea[o_, 0]), y, np.interp(y, linea[o_, 1], linea[o_, 2])])
    for i in range(5 if not vestir else 4):                       # agujetas, con el moño arriba
        y = 0.066 - i * 0.0155; p = emp(y) + [0, 0, 0.0016]; an = 0.0165 + 0.0012 * i
        o.tubo([p + [-an, -0.002, -0.0065], p + [0, 0.0015, 0.0012], p + [an, -0.002, -0.0065]], 0.0018 if not vestir else 0.0012, "textil", 4 if o.fino else 3, "#f4efe4" if not vestir else "#1c120c", aplasta=0.6)
    p = emp(0.0) + [0, 0.002, 0.004]; ca = "#f4efe4" if not vestir else "#1c120c"
    for s in (-1, 1):
        o.tubo(curva([p, p + [s * 0.016, 0.004, 0.004], p + [s * 0.030, 0.012, -0.006], p + [s * 0.016, 0.014, -0.002], p], 2), 0.0015, "textil", 3, ca, tapas=False)
    if o.fino:
        col = mezcla(c, "#2a1a0e", 0.35); en = lambda s, k: base[k] * (1 - s) ** 2 + ctrl[k] * 2 * s * (1 - s) + boca[k] * s * s
        pun = [k for k in range(n) if Y[k] > 0.045]; pespunte(o, sorted([tuple(en(0.42, k) + [0, 0, 0.0006]) for k in pun]), col, r=0.0005, paso=0.0045)
        pespunte(o, [tuple(en(0.94, k)) for k in range(n)], col, r=0.0005, paso=0.0045)
        ct = [k for k in range(n) if -0.010 < Y[k] < 0.050]        # las dos vistas donde van los ojillos, y los ojillos con la agujeta cruzada
        for i in range(5 if not vestir else 4):
            y = 0.066 - i * 0.0155; p = emp(y) + [0, 0, 0.0016]; an = 0.0165 + 0.0012 * i
            for s in (-1, 1):
                with o.en(*(p + [s * (an + 0.0008), -0.002, -0.0056]), ry=s * 24, rx=-14):
                    o.revolucion([(0.0032, 0), (0.0030, 0.0008), (0.0017, 0.0009), (0.0015, 0.0002)], "mate", 5, "#b8923f" if not vestir else "#3a2414")
                if i < (4 if not vestir else 3):
                    p2 = emp(y - 0.0155) + [0, 0, 0.0016]; o.tubo([p + [s * an, -0.002, -0.0060], (p + p2) / 2 + [0, 0, 0.0004 + 0.0008 * (s > 0)], p2 + [-s * (an + 0.0012), -0.002, -0.0060]], 0.0016 if not vestir else 0.0010, "textil", 3, "#ebe4d2" if not vestir else "#24170f", aplasta=0.6)
        if not vestir:                                             # filo de color en la suela y talonera
            o.tubo([(x * 1.034, y * 1.018, hs * 0.55) for x, y in B], 0.0009, "mate", 3, "#1f7f86", cerrado=True)


@objeto("tenis_lona", "Tenis de piel clara", "clóset", donde="piso del clóset o recibidor", max_tris=1100, v=3)
def tenis_lona(o):
    for s in (-1, 1):
        with o.en(s * 0.062, 0.010 * s, 0, rz=-s * 5):
            _zapato(o, s, "#e9dfca")


@objeto("zapatos_cuero", "Zapatos de cuero", "clóset", donde="piso del clóset o pasillo", max_tris=1120, v=3)
def zapatos_cuero(o):
    for s in (-1, 1):
        with o.en(s * 0.060, 0.004 * s, 0, rz=-s * 4):
            _zapato(o, s, "#7a4a28", "#2a1a10", vestir=True)


# ── Aparatos y servicio ─────────────────────────────────────────────────────────────────────────────────────
@objeto("caja_fuerte", "Caja fuerte con teclado", "clóset", medidas=(0.42, 0.374, 0.23), donde="sobre los cajones del clóset", max_tris=510, v=2)
def caja_fuerte(o):
    losa(o, 0.42, 0.352, 0.23, "satinado", "#33363a", re=0.008, canto=0.004, n=1)
    with o.en(0, 0.170, 0.011):                                    # puerta con su rendija alrededor
        losa(o, 0.396, 0.022, 0.208, "satinado", "#1c1e21", re=0.002, canto=0.001, n=1)
    with o.en(0, 0.176, 0.0135):
        losa(o, 0.390, 0.016, 0.203, "satinado", "#3f4348", re=0.004, canto=0.003)
    with o.en(-0.08, 0.184, 0.046):                                # tablero hundido con teclas y su pantallita
        losa(o, 0.096, 0.004, 0.146, "satinado", "#1b1d20", re=0.0018, canto=0.0012, n=1)
    cara(o, "telefono", 0.074, 0.092, x=-0.08, y=0.1864, z=0.052)
    with o.en(-0.08, 0.1862, 0.156):
        o.caja(0.074, 0.0010, 0.024, "luz_pantalla", "#7fe0c0")
    with o.en(0.09, 0.184, 0.115, rx=-90):                         # perilla en T sobre su roseta
        o.revolucion([(0.034, 0), (0.0335, 0.0018), (0.030, 0.0032), (0.0165, 0.0036), (0.0150, 0.0060), (0.0135, 0.0095)], "acero_cepillado", 14)
        with o.en(0, 0, 0.0090, rz=24):
            losa(o, 0.016, 0.082, 0.0085, "acero_pulido", re=0.0075, canto=0.0025, n=2)
    for z in (0.045, 0.160):                                       # bisagras a la vista
        with o.en(0.199, 0.182, z):
            o.cilindro(0.0052, 0.034, "acero_cepillado", 7, bisel=0.001 * o.fino, fondo=True)
    if o.fino:
        for sx in (-1, 1):
            for sz in (0, 1):
                with o.en(-0.08 + sx * 0.0425, 0.1860, 0.0505 + sz * 0.137, rx=-90):
                    o.revolucion([(0.0022, 0), (0.0020, 0.0008), (0, 0.0011)], "acero_cepillado", 8)


@objeto("plancha_vapor", "Plancha de vapor", "clóset", medidas=(0.125, 0.285, 0.147), donde="repisa del clóset", max_tris=900, v=3)
def plancha_vapor(o):
    """Suela en punta de barca, cuerpo que se angosta hacia arriba, asa cerrada con gatillo, perilla y cable amarrado atrás."""
    c = curva([(-0.052, -0.128), (0.0, -0.132), (0.052, -0.128), (0.061, -0.06), (0.054, 0.02), (0.032, 0.095), (0.0, 0.153), (-0.032, 0.095), (-0.054, 0.02), (-0.061, -0.06)], 3 if o.fino else 2, cerrada=True)
    o.extrusion(c, 0.007, "acero_cepillado", bisel=0.0015, fondo=True)
    with o.en(0, 0, 0.007):
        o.extrusion([(x * 0.975, y * 0.972 - 0.001) for x, y in c], 0.005, "satinado", "#2b2f33")
    E = [(0.012, 0.96, 0.97, 0.0), (0.030, 0.94, 0.95, -0.002), (0.046, 0.84, 0.88, -0.006), (0.055, 0.66, 0.76, -0.012), (0.058, 0.45, 0.60, -0.016)]
    P = np.vstack([np.column_stack([c[:, 0] * kx, c[:, 1] * ky + dy, np.full(len(c), z)]) for z, kx, ky, dy in E]); n = len(c)
    T = [t for k in range(len(E) - 1) for i in range(n) for t in ((k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n), (k * n + i, (k + 1) * n + (i + 1) % n, (k + 1) * n + i))]
    u = (len(E) - 1) * n; T += [(u, u + i, u + i + 1) for i in range(1, n - 1)]
    o.malla(P, T, "satinado", "#f1efe9", 60)
    p = curva([(0, 0.052, 0.050), (0, 0.054, 0.088), (0, 0.030, 0.122), (0, -0.030, 0.134), (0, -0.088, 0.128), (0, -0.112, 0.098), (0, -0.108, 0.050)], 3 if o.fino else 2)
    o.tubo(p, [0.0165 - 0.0035 * math.sin(PI * i / (len(p) - 1)) for i in range(len(p))], "satinado", 8, "#1f7f86", aplasta=0.82)
    with o.en(0, 0.030, 0.128, rx=24):
        losa(o, 0.018, 0.026, 0.009, "satinado", "#f1efe9", re=0.006, canto=0.002)
    with o.en(0, 0.002, 0.057):                                    # perilla del vapor, con su marca
        o.revolucion([(0.021, 0), (0.021, 0.002), (0.0185, 0.0030), (0.0175, 0.0120), (0.0150, 0.0140), (0, 0.0142)], "satinado", 12, "#2b2f33", suave=45)
        with o.en(0, 0.010, 0.0142):
            o.caja(0.0022, 0.0080, 0.0006, "satinado", "#e8c27a")
    t = np.linspace(0, 2 * PI * 2.6, 13 if not o.fino else 50)
    o.tubo([(0.030 * math.cos(a), -0.118 - 0.010 * a / 16 - 0.004, 0.040 + 0.026 * math.sin(a)) for a in t], 0.0030, "satinado", 3, "#2b2f33")
    if o.fino:
        for i in range(9):                                         # salidas de vapor
            with o.en(0.020 * math.cos(i * 0.7), 0.085 + 0.018 * math.sin(i * 1.4), -0.0001):
                o.cilindro(0.0016, 0.0003, "satinado", 6, "#2b2f33", fondo=True)


@objeto("burro_planchar", "Burro de planchar plegado", "clóset", medidas=(0.375, 0.064, 1.25), donde="de pie dentro del clóset", max_tris=760, v=3)
def burro_planchar(o):
    """Tabla con funda acojinada de lona a cuadros finos, jareta por atrás, patas en X y la charolita para la plancha."""
    c = curva([(-0.185, 0.030), (-0.150, 0.0), (0.150, 0.0), (0.185, 0.030), (0.187, 0.62), (0.170, 0.90), (0.112, 1.13), (0.0, 1.25), (-0.112, 1.13), (-0.170, 0.90), (-0.187, 0.62)], 3 if o.fino else 2, cerrada=True)
    c = [(x, min(max(y, 0.0), 1.25)) for x, y in c]; n = len(c); A = np.array(c); cen = np.array([0, 0.58])
    P = np.vstack([np.column_stack([cen + (A - cen) * np.array([kx, kz]), np.full(n, y)])[:, [0, 2, 1]] for kx, kz, y in ((0.86, 0.955, -0.008), (0.985, 0.996, -0.010), (1.0, 1.0, 0.002), (0.985, 0.996, 0.014), (0.92, 0.976, 0.0195), (0.5, 0.6, 0.0215))])
    T = [t for k in range(5) for i in range(n) for t in ((k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n), (k * n + i, (k + 1) * n + (i + 1) % n, (k + 1) * n + i))]
    T += [(5 * n, 5 * n + i, 5 * n + i + 1) for i in range(1, n - 1)]
    o.malla(P, [(a, c_, b) for a, b, c_ in T], "textil", "#d5dfdd", 70)
    with o.en(0, -0.009, 0, rx=90):
        o.extrusion([(x * 0.90, 0.58 + (y - 0.58) * 0.965) for x, y in c], 0.004, "satinado", "#b9bec2")
    for s in (-1, 1):                                              # patas plegadas, cruzadas
        o.tubo(curva([(s * 0.150, -0.022, 0.045), (s * 0.130, -0.028, 0.10), (-s * 0.085, -0.026 - 0.006 * (s > 0), 0.93), (-s * 0.070, -0.026 - 0.006 * (s > 0), 1.00)], 2), 0.0085, "satinado", 6, "#d4d7d9")
        with o.en(s * 0.152, -0.022, 0.030, ry=0):
            o.revolucion([(0.0112, 0), (0.0118, 0.004), (0.0112, 0.034), (0.0085, 0.036)], "mate", 7, "#2b2f33")
    o.tubo([(-0.150, -0.022, 0.048), (0.150, -0.022, 0.048)], 0.0085, "satinado", 6, "#d4d7d9")
    with o.en(0.0, -0.029, 0.505, rx=90):
        o.revolucion([(0.012, -0.006), (0.012, 0.004), (0.009, 0.006), (0, 0.0062)], "acero_cepillado", 8)
    xs_ = lambda z: float(np.interp(z, *zip(*sorted((y, x) for x, y in c if x > 0)))) * 0.915      # cuadros de la lona: rayas tejidas de orilla a orilla
    for i in range(16):
        z = 0.045 + i * 0.075; w_ = xs_(z)
        with o.en(0, 0.0221, z, rx=90, rz=180):
            o.lamina(2 * w_, 0.0065, "textil", "#b4c9c7") if w_ > 0.02 and z < 1.20 else None
    for i in range(-2, 3):
        x = i * 0.070; zs = [z for z in np.linspace(0.02, 1.22, 121) if xs_(z) > abs(x) + 0.004]; z0, z1 = min(zs), max(zs)
        with o.en(x, 0.0223, (z0 + z1) / 2, rx=90, rz=180):
            o.lamina(0.0065, z1 - z0, "textil", "#b4c9c7")
    if o.fino:
        b = np.array(c); pespunte(o, [(cen[0] + (x - cen[0]) * 0.955, 0.0184, cen[1] + (y - cen[1]) * 0.985) for x, y in b], "#7f9a98", paso=0.012)


@objeto("bolsa_lavanderia", "Bolsa de lavandería de manta", "clóset", medidas=(0.345, 0.15, 0.46), donde="colgada o en la repisa del clóset", max_tris=1100, v=3)
def bolsa_lavanderia(o):
    """Costal de manta con la ropa adentro: se asienta abajo, se frunce en la jareta y se abre arriba en holán."""
    nu, nv = (40, 18) if o.fino else (20, 11); Z = [0, 0.010, 0.05, 0.12, 0.20, 0.27, 0.320, 0.348, 0.362, 0.376, 0.40, 0.44]
    W = [0.128, 0.158, 0.170, 0.172, 0.168, 0.152, 0.120, 0.070, 0.054, 0.062, 0.088, 0.108]; D = [0.048, 0.064, 0.074, 0.075, 0.072, 0.064, 0.050, 0.034, 0.028, 0.032, 0.044, 0.052]; q = np.linspace(0, len(Z) - 1, nv + 1)
    v_ = lambda L, t: float(np.interp(t, range(len(L)), L))

    def f(u, v):
        t = q[int(round(v * nv))]; a = 2 * PI * u; w, d, z = v_(W, t), v_(D, t), v_(Z, t); fr = math.exp(-((z - 0.362) / 0.045) ** 2)
        r = 1 + 0.075 * fr * math.sin(a * 11) + (0.05 * math.sin(a * 5 + 1) if z > 0.385 else 0) + 0.018 * math.sin(a * 3 + z * 21) * (1 - fr)
        k = 0.80 if z < 0.33 else 1.0
        return (w * r * math.copysign(abs(math.cos(a)) ** k, math.cos(a)), d * r * math.copysign(abs(math.sin(a)) ** k, math.sin(a)), max(0.0, z + (0.010 * math.sin(a * 4 + 0.6) if z > 0.42 else 0)))
    o.rejilla(f, nu, nv, "textil", "#efe8d8", voltea=False, cerrada=False)
    tq = {i / nv: z for i, z in enumerate(np.interp(q, range(len(Z)), Z))}; zs = np.array(list(tq.values())); vs = np.array(list(tq))

    def pegado(x, z, sale):                                        # el parche impreso va cosido a la tela, con su misma panza
        i = int(np.clip(np.searchsorted(zs, z) - 1, 0, nv - 1)); t = (z - zs[i]) / (zs[i + 1] - zs[i]); y = []
        for v in (vs[i], vs[i + 1]):
            L = np.array([f(u, v) for u in np.linspace(0.02, 0.48, 60)]); y.append(np.interp(x, L[::-1, 0], L[::-1, 1]))
        return (x, y[0] * (1 - t) + y[1] * t + sale, z)
    m = 10 if o.fino else 5
    o.rejilla(lambda u, v: pegado(0.0825 - 0.165 * u, 0.105 + 0.120 * v, 0.0024), m, m, IMP, uv=ATLAS.uv("bolsa_lavado"))
    for k in (0, 1):                                               # cordón de la jareta, dos vueltas
        o.tubo([(0.0575 * math.cos(a), 0.0305 * math.sin(a), 0.3575 + 0.009 * k + 0.002 * math.sin(a * 2 + k)) for a in np.linspace(0, 2 * PI, 17)[:-1]], 0.0036, "textil", 4, "#1f7f86", cerrado=True)
    for s, L in ((-1, 0.068), (1, 0.092)):
        o.tubo(curva([(0.006 * s, 0.031, 0.360), (0.022 * s, 0.058, 0.335), (0.026 * s, 0.077, 0.36 - L), (0.024 * s, 0.079, 0.345 - L)], 2), 0.0034, "textil", 4, "#1f7f86", aplasta=0.9)
        with o.en(0.0245 * s, 0.0785, 0.342 - L):
            o.esfera(0.0062, "textil", 7, 5, "#1f7f86", z=0)
    if o.fino:
        pespunte(o, [pegado(x, 0.108, 0.0028) for x in np.linspace(-0.080, 0.080, 12)], "#1f7f86", paso=0.006); pespunte(o, [pegado(x, 0.222, 0.0028) for x in np.linspace(-0.080, 0.080, 12)], "#1f7f86", paso=0.006)
        for s in (-1, 1):
            pespunte(o, [pegado(s * 0.080, z, 0.0028) for z in np.linspace(0.108, 0.222, 10)], "#1f7f86", paso=0.006)
            pespunte(o, [np.array(f(q, v)) * [1.004, 1.004, 1] for v in np.linspace(0.06, 0.62, 22) for q in ((0.0,) if s > 0 else (0.5,))], "#cdbf9f", paso=0.009)      # costura de cada costado
        pespunte(o, [np.array(f(q, vs[-2])) * [1.01, 1.02, 1] for q in np.linspace(0, 1, 60)], "#1f7f86", paso=0.008)      # y el dobladillo del holán


@objeto("lista_lavanderia", "Lista de lavandería con lápiz", "clóset", medidas=(0.15, 0.21, 0.015), donde="sobre la bolsa o los cajones", max_tris=420, v=2)
def lista_lavanderia(o):
    losa(o, 0.15, 0.21, 0.0035, "cuero", CUERO_OSC, re=0.006, canto=0.001, n=2)
    for i in range(3):                                             # el bloc: las hojas de abajo asoman
        hoja(o, "papel_liso", 0.138, 0.193, 0.0038 + i * 0.0003, x=0.0006 * i, rz=0.6 - 0.4 * i)
    hoja(o, "lista_lavado", 0.138, 0.193, 0.0048, comba=0.0010)
    with o.en(0, 0.094, 0.0035):                                   # pinza
        losa(o, 0.050, 0.016, 0.0055, "laton", re=0.004, canto=0.0016); o.tubo(curva([(-0.014, 0.004, 0.005), (-0.012, 0.012, 0.008), (0.012, 0.012, 0.008), (0.014, 0.004, 0.005)], 2), 0.0012, "laton", 4)
    with o.en(0.050, -0.010, 0.0086, rz=7):                        # lápiz de seis caras, con goma y casquillo
        o.tubo([(0, -0.070, 0), (0, 0.064, 0)], 0.0035, "madera_obj", 6, "#1f7f86", suave=20); o.tubo([(0, 0.064, 0), (0, 0.0805, 0)], [0.0034, 0.0007], "madera_obj", 6, "#d8b98a"); o.tubo([(0, 0.0785, 0), (0, 0.0835, 0)], [0.0010, 0.0002], "mate", 5, "#1c1c1c")
        o.tubo([(0, -0.079, 0), (0, -0.069, 0)], 0.0037, "laton", 7); o.tubo([(0, -0.086, 0), (0, -0.0845, 0), (0, -0.078, 0)], [0.0022, 0.0034, 0.0034], "mate", 7, "#d98a7a")
    if o.fino:                                                     # lo que ya quedó marcado a lápiz
        for x, y in ((0.0245, 0.0225), (0.0345, 0.0110), (0.0245, -0.0010)):
            o.tubo([(x - 0.0022, y + 0.0004, 0.0053), (x - 0.0006, y - 0.0016, 0.0053), (x + 0.0030, y + 0.0032, 0.0054)], 0.0003, "mate", 3, "#3a3a44", tapas=False)


# ── Doblado y guardado ──────────────────────────────────────────────────────────────────────────────────────
@objeto("cobija_extra", "Cobija extra doblada", "clóset", medidas=(0.44, 0.34, 0.17), donde="repisa alta del clóset", max_tris=790, v=3)
def cobija_extra(o):
    """Una cobija gruesa de lana: una sola tela con el lomo al frente, ribete de satín y su cinta."""
    doblada(o, 0.44, 0.335, 0.165, "textil", "#c9b38e", capas=4, nx=4, sem=2, arruga=0.004, vence=0.012, cenefa=("#efe4cc", 0.020))
    if o.fino:                                                     # punto de festón en las dos orillas, y su etiqueta tejida
        w, l, h = 0.44, 0.335, 0.165; zt = lambda x, y: h + 0.004 * (math.sin(x * 2.6 + 3.4) + 0.7 * math.sin(y * 3.3 + x * 1.4 + 5.8)) - 0.012 * abs(x) ** 3 - 0.0072 * max(0, -y) ** 3
        for s in (-1, 1):
            Y = np.linspace(-0.150, 0.085, 30); o.tubo([(s * w / 2 * 0.996, y, zt(s, y / l * 2) - 0.004) for y in Y], 0.0013, "textil", 3, "#efe4cc", tapas=False)
            for y in Y:
                o.tubo([(s * w / 2 * 0.996, y, zt(s, y / l * 2) - 0.003), (s * (w / 2 - 0.005), y, zt(s * 0.975, y / l * 2) + 0.0008), (s * (w / 2 - 0.016), y, zt(s * 0.92, y / l * 2) + 0.0012)], 0.0011, "textil", 2, "#efe4cc", tapas=False)
        with o.en(0.150, -0.120, zt(0.68, -0.72) + 0.0012, rx=1):
            o.lamina(0.046, 0.026, "textil", "#24424e"); q = [(-0.020, -0.010), (0.020, -0.010), (0.020, 0.010), (-0.020, 0.010), (-0.020, -0.010)]; pespunte(o, [(x, y, 0.0006) for x, y in q], "#e6cf9a", r=0.0005, paso=0.004)
            bordado(o, lambda x, z: (x, z, 0.0008), 0.0080, "#e6cf9a")


@objeto("almohada_extra", "Almohada extra", "clóset", medidas=(0.63, 0.40, 0.165), donde="repisa alta del clóset", max_tris=470, v=3)
def almohada_extra(o):
    with o.en(0, -0.200, 0.080, rx=-90):
        almohada(o, 0.64, 0.40, 0.165, "#f6f3ec", mat="textil", nu=9 if not o.fino else 21, nv=7 if not o.fino else 15, sem=3, vivo="#e3dccb", base=0.0, lleno=4.2, meta=0.024, hunde=0.06)
        if o.fino:                                                 # la etiqueta de la pluma, cosida en la orilla
            with o.en(0.205, 0.0045, 0.010, rx=62):
                o.lamina(0.030, 0.040, "textil", "#ffffff")
                for k in range(4):
                    with o.en(0, -0.010 + 0.006 * k, 0.0003):
                        o.lamina(0.020 - 0.004 * (k % 2), 0.0012, "textil", "#5a6a70")


@objeto("ropa_doblada", "Playeras dobladas", "clóset", medidas=(0.26, 0.30, 0.12), donde="cajón o repisa del clóset", max_tris=1260, v=3)
def ropa_doblada(o):
    for i, c in enumerate(("#f3efe4", "#1f7f86", "#e9b9a0", "#24424e")):
        with o.en(0.005 * math.sin(i * 3), 0.003 * math.cos(i * 2), i * 0.0292, rz=math.sin(i * 2.1) * 2.4):
            doblada(o, 0.255, 0.295, 0.0300, "textil", c, capas=4 if o.fino else 3, nx=2 if o.fino else 1, sem=i, arruga=0.0015, vence=0.004)
    m = 14 if o.fino else 9; A = np.linspace(PI, 2 * PI, m); z = lambda x, y: 0.1192 - 0.004 * abs(x / 0.13) ** 3
    B = [(0.056 * math.cos(a), 0.118 + 0.040 * math.sin(a), z(0.056 * math.cos(a), 0)) for a in A]                     # el cuello redondo, junto al lomo: se ve la espalda por dentro
    o.malla([(0, 0.112, 0.1196)] + [(x, y, q + 0.0006) for x, y, q in B], [(0, i + 1, i + 2) for i in range(m - 1)], "textil", "#16282f", 180)
    o.tubo([(x, y, q + 0.0012) for x, y, q in B], 0.0052, "textil", 5, "#2f5260", aplasta=0.42)
    with o.en(0, 0.103, 0.1206):
        o.lamina(0.020, 0.011, "textil", "#efe6d2")


# ── Lo chico ────────────────────────────────────────────────────────────────────────────────────────────────
@objeto("calzador", "Calzador largo de nogal", "clóset", medidas=(0.046, 0.026, 0.55), donde="colgado en el clóset", max_tris=460, v=3)
def calzador(o):
    """Cuchara larga y curva que abraza el talón, mango torneado y su cordón de cuero."""
    n, m = (9, 14) if o.fino else (5, 8)

    def f(u, v):
        z = 0.30 * v; w = 0.0225 * (1 - 0.62 * v ** 1.4) * (1 - 0.35 * max(0, 1 - v / 0.10) ** 2); a = (u - 0.5) * 2.3 * (1 - 0.25 * v)
        return (w * math.sin(a) / math.sin(1.15), 0.014 - 0.016 * (1 - math.cos(a)) * (1 - v * 0.5) + 0.010 * (1 - v) ** 2.2, z)
    o.rejilla(f, n, m, "madera_obj", "nogal"); o.rejilla(lambda u, v: tuple(np.array(f(u, v)) - [0, 0.0026, 0]), n, m, "madera_obj", mezcla("nogal", "#000000", 0.12), voltea=True)
    o.tubo(curva([(0, 0.010, 0.285), (0, 0.0105, 0.34), (0, 0.010, 0.44), (0, 0.009, 0.515), (0, 0.009, 0.536)], 2), [0.0075, 0.0080, 0.0076, 0.0074, 0.0072, 0.0078, 0.0092, 0.0080, 0.0030], "madera_obj", 7, "nogal")
    with o.en(0, 0.0102, 0.286):                                   # casquillo de latón donde la cuchara entra al mango
        o.revolucion([(0.0086, 0), (0.0092, 0.0015), (0.0092, 0.0165), (0.0086, 0.0180)], "laton", 9, suave=40)
    if o.fino:
        for z in (0.470, 0.476, 0.482):                            # tres anillos torneados, y el volcán quemado en la cuchara
            anillo(o, 0.0073, 0.0007, "madera_obj", mezcla("nogal", "#000000", 0.55), n=14, lados=4, y=0.0095, z=z)
        bordado(o, lambda x, z: tuple(np.array(f(0.5 + x / 0.045, (0.075 + z) / 0.30)) + [0, 0.0004, 0]), 0.0080, "#2a160c", "madera_obj", 0.0004)
    o.tubo(curva([(0, 0.009, 0.520), (0.010, 0.014, 0.536), (0.004, 0.012, 0.549), (-0.009, 0.006, 0.538), (0, 0.009, 0.520)], 2), 0.0012, "cuero", 4, CUERO, tapas=False)


@objeto("cepillo_ropa", "Cepillo de ropa", "clóset", medidas=(0.054, 0.20, 0.047), donde="sobre los cajones del clóset", max_tris=350, v=3)
def cepillo_ropa(o):
    with o.en(0, 0, 0.022):                                        # lomo de nogal acinturado
        n = 28 if o.fino else 12; k = [2 * PI * (i + 0.5) / n for i in range(n)]
        c = [(0.0285 * math.copysign(abs(math.cos(a)) ** 0.7, math.cos(a)) * (1 - 0.18 * math.exp(-(math.sin(a) / 0.45) ** 2)), 0.100 * math.copysign(abs(math.sin(a)) ** 0.8, math.sin(a))) for a in k]
        o.extrusion(c, 0.008, "madera_obj", "nogal", fondo=True)
        P = np.vstack([np.column_stack([np.array(c) * [q, 1 - (1 - q) * 0.4], np.full(n, z)]) for q, z in ((1, 0.008), (0.95, 0.017), (0.70, 0.0235), (0.30, 0.0252))])
        T = [t for r in range(3) for i in range(n) for t in ((r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n), (r * n + i, (r + 1) * n + (i + 1) % n, (r + 1) * n + i))] + [(3 * n, 3 * n + i, 3 * n + i + 1) for i in range(1, n - 1)]
        o.malla(P, T, "madera_obj", "nogal", 60)
    crin(o, 0.0215, 0.0915, 0.0225, 0.0, 34, "#6a4e38", "#3a281a", abre=0.10, hondo=0.0008, mata=0.27)


@objeto("caja_boleado", "Caja de boleado de zapatos", "clóset", medidas=(0.27, 0.17, 0.155), donde="piso del clóset", max_tris=1460, v=3)
def caja_boleado(o):
    """Cajón de nogal con espigas a la vista, asa de cuero remachada, dos latas de grasa (una abierta), brocha y franela."""
    for y in (-0.080, 0.080):
        with o.en(0, y, 0):
            losa(o, 0.27, 0.010, 0.085, "madera_obj", "nogal", re=0.002, canto=0.0012, n=1)
    for x in (-0.130, 0.130):
        with o.en(x, 0, 0, rz=90):
            losa(o, 0.150, 0.010, 0.085, "madera_obj", mezcla("nogal", "#000000", 0.08), re=0.002, canto=0.0012, n=1)
    with o.en(0, 0, 0.034):
        o.caja(0.252, 0.152, 0.006, "madera_obj", mezcla("nogal", "#000000", 0.35))
    o.tubo(curva([(-0.1365, 0, 0.055), (-0.1365, 0, 0.085), (-0.118, 0, 0.132), (0, 0, 0.150), (0.118, 0, 0.132), (0.1365, 0, 0.085), (0.1365, 0, 0.055)], 6 if o.fino else 2), 0.0110, "cuero", 6, CUERO, aplasta=0.34)
    for s in (-1, 1):
        with o.en(s * 0.1385, 0, 0.064, ry=s * 90):
            o.revolucion([(0.0050, 0), (0.0046, 0.0014), (0, 0.0022)], "laton", 9)
    for x, y, c, tapa in ((-0.080, 0.036, "#1c1c1c", True), (-0.022, 0.030, "#6a3a1a", False)):
        with o.en(x, y, 0.040):
            o.revolucion([(0.0265, 0), (0.0272, 0.001), (0.0272, 0.020), (0.0258, 0.0205), (0.0255, 0.018)] if not tapa else [(0.0265, 0), (0.0272, 0.001), (0.0272, 0.013), (0.0280, 0.0132), (0.0280, 0.0225), (0.0262, 0.0240), (0.020, 0.0236), (0, 0.0240)], "laton", 18, suave=40)
            if not tapa:
                o.revolucion([(0.0255, 0.0172), (0.016, 0.0165), (0.007, 0.0145), (0, 0.0142)], "brillo", 16, c)
            else:
                with o.en(0, 0, 0.0241):
                    o.cilindro(0.0165, 0.0003, "mate", 14, c)
    with o.en(0.070, -0.012, 0.040, rz=78):                        # brocha de crin
        if o.fino:
            crin(o, 0.0235, 0.0630, 0.027, 0.0, 30, "#5a4230", "#2a1c12", abre=0.06)
        else:
            losa(o, 0.050, 0.130, 0.026, "mate", "#2a1c12", re=0.018, canto=0.003)
        with o.en(0, 0, 0.026):
            losa(o, 0.054, 0.136, 0.022, "madera_obj", "#8a5a34", re=0.022, canto=0.008, n=3, nc=2)
    with o.en(-0.060, -0.040, 0.041, rz=-12):
        doblada(o, 0.100, 0.055, 0.020, "textil", "#d8a84a", capas=2, nx=2, sem=4, arruga=0.003)


@objeto("cinturones", "Cinturones enrollados", "clóset", donde="cajón o charola del clóset", max_tris=940, v=3)
def cinturones(o):
    """Enrollados de canto: la espiral de cuero con su grueso, hebilla con marco y clavillo, y la punta con sus ojales."""
    for i, (c, v0) in enumerate(((CUERO, 2.6), ("#24282c", 2.4))):
        with o.en(-0.046 + 0.092 * i, 0, 0, rz=200 * i):
            n = 60 if o.fino else 36; m_ = 6 if o.fino else 4; th = np.linspace(0, 2 * PI * v0, n); r = 0.0145 + 0.0225 * th / th[-1]; g, h = 0.0019, 0.0330; P = []
            for a, q in zip(th, r):
                e = np.array([math.cos(a), math.sin(a), 0]); P += [e * (q - g) + [0, 0, 0.0008], e * (q + g) + [0, 0, 0.0008], *([e * (q + g * 1.15) + [0, 0, h / 2]] if o.fino else []), e * (q + g) + [0, 0, h], e * (q - g) + [0, 0, h], *([e * (q - g) + [0, 0, h / 2]] if o.fino else [])]
            T = [t for k in range(n - 1) for s in range(m_) for t in ((k * m_ + s, (k + 1) * m_ + s, (k + 1) * m_ + (s + 1) % m_), (k * m_ + s, (k + 1) * m_ + (s + 1) % m_, k * m_ + (s + 1) % m_))]
            T += [((n - 1) * m_ + a_, (n - 1) * m_ + b_, (n - 1) * m_ + d_) for a_, b_, d_ in (((0, 1, 2), (0, 2, 5), (5, 2, 3), (5, 3, 4)) if o.fino else ((0, 1, 2), (0, 2, 3)))]
            o.malla(P, T, "cuero", c, 50)
            a = th[-1]; e, t_ = np.array([math.cos(a), math.sin(a), 0]) * r[-1], np.array([-math.sin(a), math.cos(a), 0])
            q = [e + t_ * x + np.array([0, 0, z]) for x, z in ((-0.004, -0.0015), (0.026, -0.0015), (0.030, 0.003), (0.030, 0.030), (0.026, 0.0350), (-0.004, 0.0350))]
            o.tubo([p + np.array([0, 0, 0.0015 + 0.0008]) for p in q], 0.0022, "laton", 6, cerrado=True)
            o.tubo([e + t_ * -0.004 + [0, 0, h / 2 + 0.001], e * 1.06 + t_ * 0.012 + [0, 0, h / 2 + 0.001], e * 1.05 + t_ * 0.031 + [0, 0, h / 2 + 0.001]], 0.0015, "laton", 5)
            if o.fino:
                for zz in (0.0035, 0.0305):
                    k0 = int(n * 0.62); [o.tubo([np.array([math.cos(th[q_]), math.sin(th[q_]), 0]) * (r[q_] + g * 1.05) + [0, 0, h / 2], np.array([math.cos(th[q_]), math.sin(th[q_]), 0]) * (r[q_] + g * 1.4) + [0, 0, h / 2]], 0.0017, "cuero", 5, "#0d0a08") for q_ in range(int(n * 0.70), int(n * 0.90), 3) if zz < 0.01]; pespunte(o, [np.array([math.cos(a), math.sin(a), 0]) * (q + g * 1.1) + [0, 0, zz] for a, q in zip(th[k0:], r[k0:])], mezcla(c, "#f0dcb0", 0.55), r=0.0004, paso=0.0042, mat="cuero")
