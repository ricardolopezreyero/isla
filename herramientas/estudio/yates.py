# RLR · Isla La Encantada — Ricardo López Reyero
# Los yates de la marina, por fuera y por dentro. Un solo astillero (`Nave`) arma los cuatro modelos a partir de sus medidas:
#   yate_insignia  58 m, casco azul noche: el que cierra el muelle        yate    41 m, decoración laguna (roble claro y turquesa)
#   yate_b         41 m, decoración buganvilia (nogal, coral y latón)     yate_c  41 m, decoración volcán (madera oscura, bronce y brasa)
# Para rehacerlos: python herramientas/estudio/fabrica.py yate yate_b yate_c yate_insignia   y luego   python herramientas/estudio/luz.py
# DÓNDE está cada yate se cambia sólo en data/mundo.json (una pieza por yate); con él se mueven su pasarela, sus cabos y sus defensas.
#
# Marco: +Y = proa, +X = estribor, z = 0 en la línea de flotación. Cada modelo trae cuatro partes:
#   __base_lisa  casco, cubiertas y casetas: se ve desde lejos        __det    barandas, herrajes y muebles de cubierta
#   __fino0…2    lo de adentro, por cubierta: sólo se dibuja aquella donde uno está   __fino   las escaleras: se ven desde las tres
#   __choque     pisos, muros y barandas que se tocan (nunca se dibuja)
import math

import kit as K
from base import Pieza

_RLR = "Ricardo López Reyero"
PI, G = math.pi, math.radians


# ── Superficies sueltas (una sola cara, con la orientación que se le da) ─────────────────────────────────────
def hoja(P, co, caras, mat, suave=True):
    mi = P._mi(mat); vs = P._anota([P.bm.verts.new(p) for p in co])
    for c in caras:
        f = P.bm.faces.new([vs[i] for i in c]); f.material_index = mi; f.smooth = suave; f[P._fija] = 1


def banda(P, a, b, mat, suave=True, adentro=False):
    """Cose la línea `a` (abajo) con la `b` (arriba). Si las líneas van en contra del reloj, la cara ve hacia afuera."""
    n = len(a)
    hoja(P, list(a) + list(b), [((i, n + i, n + i + 1, i + 1) if adentro else (i, i + 1, n + i + 1, n + i)) for i in range(n - 1)], mat, suave)


def cristal(P, a, b, adentro=False, tramo=4.8):
    """Ventanal: como `banda`, con la textura parada (0 en el antepecho, 1 en el dintel) para que de noche se adivine el cuarto encendido."""
    n = len(a); mi = P._mi("vidrio_yate"); vs = P._anota([P.bm.verts.new(p) for p in list(a) + list(b)]); u = [0.0]
    for p, q in zip(a, a[1:]): u.append(u[-1] + math.dist(p, q) / tramo)
    for i in range(n - 1):
        c = (i, n + i, n + i + 1, i + 1) if adentro else (i, i + 1, n + i + 1, n + i)
        f = P.bm.faces.new([vs[k] for k in c]); f.material_index = mi; f.smooth = True; f[P._fija] = 1; f[P._uvf] = 1
        for lazo, k in zip(f.loops, c): lazo[P._uv].uv = (u[k % n], 1.0 if k >= n else 0.0)


def _suave(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


class Perfil:
    """Planta de una caseta o una losa: costados rectos, popa con esquinas redondas y proa en óvalo."""

    def __init__(s, w, ya, yc, yf, r=0.0, p=0.62):
        s.w, s.ya, s.yc, s.yf, s.r, s.p = w, ya, yc, yf, r, p

    def con(s, w=0.0, ya=0.0, yc=0.0, yf=0.0):
        return Perfil(s.w + w, s.ya + ya, s.yc + yc, s.yf + yf, s.r, s.p)

    def ancho(s, y):
        if y >= s.yf: return 0.0
        if y > s.yc: return s.w * (1 - ((y - s.yc) / (s.yf - s.yc)) ** 2) ** (s.p / 2)
        if s.r and y < s.ya + s.r: d = min(1.0, (s.ya + s.r - y) / s.r); return s.w - s.r * (1 - math.sqrt(max(0.0, 1 - d * d)))
        return s.w

    def ys(s, y0=None, y1=None, n=9, paso=3.0):
        y0, y1 = s.ya if y0 is None else y0, s.yf if y1 is None else y1
        v = {y0, y1}
        if s.r: v |= {s.ya + s.r * q for q in (0.0, 0.08, 0.3, 0.62, 1.0)}
        a, b = s.ya + s.r, s.yc
        k = max(1, round((b - a) / paso)); v |= {a + (b - a) * i / k for i in range(k + 1)}
        v |= {s.yc + (s.yf - s.yc) * math.sin(i * PI / 2 / n) for i in range(1, n + 1)}
        return sorted(q for q in v if y0 - 1e-6 <= q <= y1 + 1e-6)

    def linea(s, ys, z):
        """Contorno abierto: de la popa de estribor, por la proa, a la popa de babor."""
        d = [(s.ancho(y), y, z) for y in ys]; return d + [(-x, y, z_) for x, y, z_ in reversed(d) if x > 1e-6]


def cubierta(P, ancho, ys, z, mat, huecos=(), abajo=False, xmin=None, xmax=None):
    """Piso (o plafón) del ancho que dé `ancho(y)`, con huecos rectangulares (x0, x1, y0, y1) para las escaleras."""
    c = sorted({round(y, 4) for y in ys} | {q for h in huecos for q in (h[2], h[3]) if min(ys) < q < max(ys)})
    for a, b in zip(c, c[1:]):
        if b - a < 1e-4: continue
        m = (a + b) / 2; h = sorted((x0, x1) for x0, x1, y0, y1 in huecos if y0 < m < y1)
        wa, wb = ancho(a), ancho(b); izq, der = lambda w: -w if xmin is None else max(-w, xmin), lambda w: w if xmax is None else min(w, xmax)
        orillas = [(izq(wa), izq(wb))] + [q for x0, x1 in h for q in ((x0, x0), (x1, x1))] + [(der(wa), der(wb))]
        for (p, q), (r, t) in zip(orillas[::2], orillas[1::2]):
            v = [(p, a, z), (r, a, z), (t, b, z), (q, b, z)]
            v = [u for i, u in enumerate(v) if i == 0 or u != v[i - 1]]
            if len(v) > 2 and v[0] == v[-1]: v = v[:-1]
            if len(v) > 2 and max(abs(r - p), abs(t - q)) > 1e-3: hoja(P, v, [tuple(range(len(v)))[::-1] if abajo else tuple(range(len(v)))], mat, suave=False)


def tubo(P, pts, r, mat="acero", seg=6):
    """Tubo que sigue una línea sin torcerse (pasamanos curvos, aros, cabos): el marco se arrastra de un punto al siguiente."""
    n = len(pts); T = []
    for i in range(n):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        if i in (0, n - 1) and math.dist(pts[0], pts[-1]) < 1e-6: a, b = pts[n - 2], pts[1]
        d = [q - p for p, q in zip(a, b)]; l = math.hypot(*d) or 1.0; T.append([q / l for q in d])
    u = (0.0, 0.0, 1.0) if abs(T[0][2]) < 0.9 else (0.0, 1.0, 0.0); co = []
    for p, t in zip(pts, T):
        k = sum(a * b for a, b in zip(u, t)); u = [a - k * b for a, b in zip(u, t)]; l = math.hypot(*u) or 1.0; u = [a / l for a in u]
        w = (t[1] * u[2] - t[2] * u[1], t[2] * u[0] - t[0] * u[2], t[0] * u[1] - t[1] * u[0])
        for s in range(seg):
            c, q = r * math.cos(2 * PI * s / seg), r * math.sin(2 * PI * s / seg); co.append(tuple(p[i] + c * u[i] + q * w[i] for i in range(3)))
    hoja(P, co, [(i * seg + s, i * seg + (s + 1) % seg, (i + 1) * seg + (s + 1) % seg, (i + 1) * seg + s) for i in range(n - 1) for s in range(seg)], mat)


def bola(P, x, y, z, r, mat, sub=1):
    n, m = (8, 5) if sub < 2 else (14, 8); co = [(x + r * math.sin(PI * j / m) * math.cos(2 * PI * i / n), y + r * math.sin(PI * j / m) * math.sin(2 * PI * i / n), z - r * math.cos(PI * j / m)) for j in range(1, m) for i in range(n)] + [(x, y, z - r), (x, y, z + r)]; k = n * (m - 1)
    hoja(P, co, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 2) for i in range(n)] + [(k, (i + 1) % n, i) for i in range(n)] + [(k + 1, (m - 2) * n + i, (m - 2) * n + (i + 1) % n) for i in range(n)], mat)


def cable(P, a, b, r=0.022, cuelga=0.35, mat="lino", n=8, seg=5):
    """Cabo entre dos puntos, con su panza."""
    tubo(P, [tuple(p + (q - p) * i / n - (cuelga * 4 * (i / n) * (1 - i / n) if k == 2 else 0) for k, (p, q) in enumerate(zip(a, b))) for i in range(n + 1)], r, mat=mat, seg=seg)


# ── Medidas ───────────────────────────────────────────────────────────────────────────────────────────────────
M41 = dict(b=4.2, yp=-20.5, yt=-16.6, yb=20.5, z=(0.5, 3.0, 5.55, 8.10), techo=10.45, w0=3.35, muelle=1.4,
           casa1=Perfil(3.2, -9.5, 7.5, 13.4), casa2=Perfil(3.0, -5.0, 4.4, 9.7), losa2=Perfil(4.05, -14.5, 4.5, 12.3, r=0.9), losa3=Perfil(3.3, -9.3, 1.0, 8.2), toldo=Perfil(2.65, -6.2, -1.5, 1.6, r=0.5),
           sal=-3.3, com=1.0, core=5.5, bano=7.8, fin1=11.2, tiro=(-2.85, -1.90, 1.3, 4.6), hall=-0.90, fin2=8.1, playa=-12.6, maq=-9.2, ancla=(2.72, 3.62), sube=(-15.3, -11.9), sol=(-3.14, -2.20, -12.7), jac=(3.3, 1.12), nombre="yate")
M58 = dict(b=5.5, yp=-29.5, yt=-24.5, yb=29.5, z=(0.6, 3.35, 6.10, 8.80), techo=11.2, w0=4.5, muelle=1.5,
           casa1=Perfil(4.35, -15.0, 11.0, 19.6), casa2=Perfil(4.0, -9.0, 7.6, 14.4), losa2=Perfil(5.3, -21.8, 8.0, 18.2, r=1.2), losa3=Perfil(4.5, -15.0, 2.5, 12.8), toldo=Perfil(3.6, -9.6, -3.5, 1.6, r=0.7),
           sal=-6.4, com=-0.1, core=5.0, bano=9.0, fin1=16.6, tiro=(-4.00, -2.90, 0.2, 3.9), hall=-1.60, fin2=12.2, playa=-17.4, maq=-13.9, ancla=(3.7, 4.8), sube=(-21.9, -18.1), sol=(-4.35, -3.25, -18.8), jac=(5.2, 1.5), nombre="yate_insignia")


class Nave:
    def __init__(s, nombre, M, casco, letra, cambia, grande=False):
        s.M, s.casco, s.letra, s.cambia, s.grande, s.nombre = M, casco, letra, cambia, grande, nombre
        s.B, s.D, s.C = (Pieza(f"{nombre}__{q}") for q in ("base_lisa", "det", "choque")); s.Fs = [Pieza(f"{nombre}__fino{q}") for q in ("0", "1", "2", "")]; s.piso(1)
        s.z0, s.z1, s.z2, s.z3 = M["z"]; s.e = 0.27                                              # grueso de las cubiertas
        s.alto = [s.z1 - s.e - s.z0, s.z2 - s.e - s.z1, s.z3 - s.e - s.z2]                       # libre en cada nivel

    def piso(s, q):
        """En qué cubierta va lo que sigue: 0 camarotes, 1 salón, 2 puente, 3 las escaleras (que se ven desde todas)."""
        s.F = s.Fs[q]; return s.F

    # ── Casco ──
    def w_casco(s, t, z):
        M = s.M; q = max(0.0, (t - 0.60) / 0.40); a = max(0.0, (t - 0.40) / 0.60)
        cub = M["b"] * max(0.0, 1 - q ** 2.7) ** 0.80 * (0.965 + 0.035 * min(1, t / 0.12)); agua = 0.925 * M["b"] * max(0.0, 1 - a ** 2.2) ** 0.95 * (0.965 + 0.035 * min(1, t / 0.12))
        if z < 0: return agua * (1 - 0.55 * (-z / 1.5) ** 1.6)
        return agua + (cub - agua) * min(1.0, z / s.z1) ** (0.9 + 1.25 * _suave((t - 0.62) / 0.30))      # hacia la proa la sección se ahueca y abre arriba: el abanico

    def y_proa(s, z):                                          # la roda se lanza hacia adelante
        return s.M["yb"] - 1.8 + 1.8 * min(1.12, max(0.0, z / s.z1)) ** 0.85

    def quiebre(s, y):                                         # línea de quiebre: nace baja en la popa y sube a encontrarse con la proa
        u = min(1.0, max(0.0, (y - s.M["yt"]) / (s.M["yb"] - s.M["yt"]))); return s.z1 - 0.74 + 0.66 * u ** 1.8

    def ancho_casco(s, y, z):
        return s.w_casco(min(1.0, max(0.0, (y - s.M["yt"]) / (s.y_proa(z) - s.M["yt"]))), z)

    def regala(s, y):                                          # orilla de arriba del casco: baja a los costados, sube hacia la proa
        M = s.M; u = min(1.0, max(0.0, (y - 0.10 * M["yb"]) / (0.42 * M["yb"]))); return s.z1 + 0.30 + 0.72 * u * u * (3 - 2 * u)

    def hace_casco(s):
        M, B, D, C = s.M, s.B, s.D, s.C; yt, z0, z1 = M["yt"], s.z0, s.z1
        n = 30; ts = [1 - (1 - i / n) ** 1.35 for i in range(n + 1)]; s.zv = (z0 + 0.92, z0 + 1.55); vuelo = lambda t: 0.06 * (1 - _suave((t - 0.74) / 0.24))
        def linea(z, sep=0.0):
            L = []
            for t in ts:
                y = yt + (s.y_proa(1.0) - yt) * t
                for _ in range(3): zz = z(y) if callable(z) else z; y = yt + (s.y_proa(zz) - yt) * t
                L.append((s.w_casco(t, zz) + sep * vuelo(t), y, zz))
            return L
        # Cada tramo comparte sus puntos, así la curva se sombrea de corrido y sólo se marca donde el casco de veras se quiebra
        qz, med = s.quiebre, lambda y: (s.quiebre(y) + s.regala(y)) / 2; fr = {"casco": "casco_azul"}.get(s.casco, "laton")
        tramos = [([-1.5, -0.6, 0.0, 0.16], 0, "casco_grafito"), ([0.16, 0.25], 0, fr), ([0.25, 0.31], 0, s.casco), ([0.31, 0.345], 0, fr), ([0.345, 1.0, s.zv[0] - 0.05, s.zv[1] + 0.05, qz], 0, s.casco),
                  ([qz, lambda y: qz(y) + 0.035], (0, 1), s.casco), ([lambda y: qz(y) + 0.035, med, s.regala], 1, s.casco)]
        s.pieles = []
        for zs, sep, mat in tramos:
            L = [linea(z, sep if isinstance(sep, int) else sep[i]) for i, z in enumerate(zs)]; s.pieles += L if isinstance(sep, int) else []
            for lado in (1, -1):
                m = len(ts); hoja(B, [(lado * x, y, z) for l in L for x, y, z in l], [((i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) if lado > 0 else (i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1)) for i in range(len(L) - 1) for j in range(m - 1)], mat)
        borde = L[-1]; s.borde = borde
        grueso = 0.13
        dentro = [(max(0.0, x - grueso), min(y, M["yb"] - 0.25), z) for x, y, z in borde]
        for lado in (1, -1):                                    # tapa de teca y cara de adentro de la amurada
            a, b = [(lado * x, y, z) for x, y, z in borde], [(lado * x, y, z) for x, y, z in dentro]
            if lado > 0: banda(B, a, b, "teca", suave=False)
            else: banda(B, b, a, "teca", suave=False)
            c = [(lado * min(abs(x), max(0.0, s.ancho_casco(y, z1) - 0.12)), y, z1) for x, y, _ in b]      # al pie llega justo a la teca
            if lado > 0: banda(B, c, b, "casco", adentro=True)
            else: banda(B, c, b, "casco")
        # Ventanal corrido del casco: un solo listón de cristal que se afila hacia la proa, con su marco pulido. Adentro lo aprovechan los camarotes
        cam = s.tiro[2] - 1.1
        s.vent = [(M["maq"] + 0.75, (M["maq"] + cam) / 2 - (0.95 if s.grande else 0.55)), ((M["maq"] + cam) / 2 + 0.75, cam - (0.95 if s.grande else 0.55))]
        s.herrajes_casco(M["maq"] + 0.55, M["fin1"] + (0.4 if s.grande else 0.2))
        # Popa: espejo con la boca del club de playa, plataforma y costados que abrazan las escaleras
        bx = s.boca = M["ancla"][0] - 0.22; w = s.ancho_casco(yt, z0); hb = z0 + 2.22
        for lado in (1, -1):
            for z_a, z_b in ((0.0, z0), (z0, hb)):
                a, b = lado * (bx if z_a >= z0 else 0), lado * s.ancho_casco(yt, z_b)
                K.atras(B, min(a, b), max(a, b), yt, z_a, z_b, s.casco)
        K.atras(B, -s.ancho_casco(yt, hb), s.ancho_casco(yt, hb), yt, hb, z1, s.casco)
        yp = M["yp"]; pw = M["b"] - 0.30
        plan = Perfil(pw, yp, yt, yt + 0.1, r=0.7); yy = plan.ys(yp, yt)
        cubierta(B, plan.ancho, yy, z0, "teca_cubierta"); cubierta(C, plan.ancho, yy, z0, "teca")
        fuera = [(plan.ancho(y), y) for y in yy]; con = fuera + [(-x, y) for x, y in reversed(fuera)]; orilla = [(-x, y) for x, y in fuera[::-1]] + fuera
        banda(B, [(x * 0.97, y + 0.10, 0.02) for x, y in orilla], [(x, y, z0 - 0.12) for x, y in orilla], s.casco); banda(B, [(x, y, z0 - 0.12) for x, y in orilla], [(x, y, z0) for x, y in orilla], "casco", suave=True)
        banda(D, [(x * 0.984, y + 0.050, z0 - 0.124) for x, y in orilla], [(x * 0.997, y + 0.010, z0 - 0.121) for x, y in orilla], "luz_cortesia")      # escondida bajo el canto: baña el agua
        # aletas
        x0, x1 = M["ancla"]; ya = yp + 1.1
        for lado in (1, -1):
            xe, xi = x1 + 0.20, x1 + 0.06
            per = [(ya, z0 + 0.55), (ya + 0.5, z0 + 0.95), (yt, s.regala(yt))]; bajo = [(ya, z0 - 0.1), (ya + 0.5, 0.05), (yt, 0.05)]
            a, b = [(lado * xe, y, z) for y, z in bajo], [(lado * xe, y, z) for y, z in per]; c, d = [(lado * xi, y, z0) for y, z in bajo], [(lado * xi, y, z) for y, z in per]
            banda(B, a, b, s.casco, suave=False, adentro=lado < 0); banda(B, c, d, "casco", suave=False, adentro=lado > 0); banda(B, d, b, "teca", suave=False, adentro=lado < 0)
            banda(B, [(lado * xi, ya, z0 - 0.1), (lado * xe, ya, z0 - 0.1)], [(lado * xi, ya, z0 + 0.55), (lado * xe, ya, z0 + 0.55)], "casco", suave=False, adentro=lado < 0)
            s.hoja_c([(lado * (xi - 0.01), y) for y, _ in bajo], z0, z0 + 3.5)
        # el casco también detiene a quien nada
        for lado in (1, -1):
            s.hoja_c([(lado * (s.ancho_casco(y, 0.4)), y) for y in [yt + (M["yb"] - 0.6 - yt) * i / 14 for i in range(15)]], -1.5, z1 - 0.3)
        # Luces submarinas: su resplandor sobre el agua, sólo de noche
        for x in ([-3.6, -1.8, 0, 1.8, 3.6] if s.grande else [-2.6, 0, 2.6]):
            D.piso(x - 2.2, x + 2.2, yp - 4.2, yp + 0.2, 0.045, "luz_submarina", uv=True)
        for lado in (1, -1):
            for i in range(5 if s.grande else 4):
                y = yt + 3 + i * (M["yb"] - 8 - yt) / (4 if s.grande else 3); w = s.ancho_casco(y, 0.1); D.piso(lado * (w - 0.3) if lado > 0 else -w - 3.4, w + 3.4 if lado > 0 else -(w - 0.3), y - 2.6, y + 2.6, 0.045, "luz_submarina", uv=True)

    def piel(s, y, z):
        """Qué tan afuera queda el casco dibujado en (y, z): se lee de la malla, así lo que se le pega nunca se hunde ni flota."""
        def en(l):
            for (x0, y0, z0), (x1, y1, z1) in zip(l, l[1:]):
                if y <= y1 or (x1, y1, z1) == l[-1]: q = min(1.0, max(0.0, (y - y0) / max(1e-6, y1 - y0))); return x0 + (x1 - x0) * q, z0 + (z1 - z0) * q
        q = [en(l) for l in s.pieles]
        for (xa, za), (xb, zb) in zip(q, q[1:]):
            if z <= zb: return xa + (xb - xa) * min(1.0, max(0.0, (z - za) / max(1e-6, zb - za)))
        return q[-1][0]

    def parche(s, P, y, z, puntos, mat, sep=0.012, alto=0.0, lados=(1, -1)):
        """Pieza pegada al casco: `puntos` = contorno (u hacia la proa, v hacia arriba, en contra del reloj visto desde afuera). `alto` = grueso."""
        for lado in lados:
            f = [(lado * (s.piel(y + u, z + v) + sep), y + u, z + v) for u, v in puntos]; n = len(f); hoja(P, f, [tuple(range(n)) if lado > 0 else tuple(range(n))[::-1]], mat, suave=False)
            if alto: g = [(x - lado * alto, *r) for x, *r in f]; hoja(P, g + f, [((i, (i + 1) % n, n + (i + 1) % n, n + i) if lado > 0 else (i, n + i, n + (i + 1) % n, (i + 1) % n)) for i in range(n)], mat, suave=False)

    def herrajes_casco(s, a, b):
        """Ventanal corrido, verduguete, anclas en su nicho, imbornales, puerta de costado, toma de aire y tapas de registro."""
        M, B, D = s.M, s.B, s.D; za, zb = s.zv; yt, yb = M["yt"], M["yb"]
        ys = sorted({a, b} | {y for _, y, _ in s.pieles[5] if a + 0.1 < y < b - 0.1} | {a + 0.25, b - 0.5, b - 1.6} | {b - 0.35 * i for i in range(1, 14)}); pie = lambda y: za + (zb - za) * (0.90 * _suave((y - (b - 4.2)) / 4.2) + 0.0); tapa = lambda y: zb - (zb - za) * 0.55 * _suave((a + 0.9 - y) / 0.9)
        for lado in (1, -1):
            v = lambda f, sep, d=0.0: [(lado * (s.piel(y, f(y) + d) + sep), y, f(y) + d) for y in ys]
            cristal(B, v(pie, 0.020), v(tapa, 0.020), adentro=lado < 0)
            banda(B, v(tapa, 0.022), v(tapa, 0.050, 0.030), s.casco, adentro=lado < 0, suave=False); banda(B, v(tapa, 0.050, 0.030), v(tapa, 0.0, 0.050), s.casco, adentro=lado < 0, suave=False)      # ceja que lo tapa del sol
            for f, d0, d1 in ((pie, -0.030, 0.006), (tapa, -0.014, 0.004)): banda(D, v(f, 0.026, d0), v(f, 0.026, d1), "acero", adentro=lado < 0, suave=False)
            for y, w in ((a, 0.03), (b, 0.02)): s.parche(D, y, 0, [(-w, pie(y) - 0.03), (w, pie(y) - 0.03), (w, tapa(y) + 0.004), (-w, tapa(y) + 0.004)], "acero", 0.027, lados=(lado,))
            # verduguete de acero sobre el quiebre
            q = [y for _, y, _ in s.pieles[-3] if y < yt + 0.86 * (yb - yt)]; L = lambda d, sep: [(lado * (s.ancho_casco(y, s.quiebre(y)) + 0.06 * (1 - _suave(((y - yt) / (yb - yt) - 0.74) / 0.24)) + sep), y, s.quiebre(y) + 0.045 + d) for y in q]
            banda(D, L(-0.012, 0.004), L(0.004, 0.022), "acero", adentro=lado < 0); banda(D, L(0.004, 0.022), L(0.022, 0.004), "acero", adentro=lado < 0)
        def ovalo(w, h, n=12, p=0.6): return [(w * math.copysign(abs(math.cos(2 * PI * i / n)) ** p, math.cos(2 * PI * i / n)), h * math.copysign(abs(math.sin(2 * PI * i / n)) ** p, math.sin(2 * PI * i / n))) for i in range(n)]
        def marco(y, z, w, h, g, mat, sep=0.010): [s.parche(D, y, z, c, mat, sep) for c in ([(-w, -h), (w, -h), (w, -h + g), (-w, -h + g)], [(-w, h - g), (w, h - g), (w, h), (-w, h)], [(-w, -h + g), (-w + g, -h + g), (-w + g, h - g), (-w, h - g)], [(w - g, -h + g), (w, -h + g), (w, h - g), (w - g, h - g)])]
        # ancla en su nicho de acero, con el escobén arriba
        k = 1.25 if s.grande else 1.0; y = yb - (4.6 if s.grande else 3.7); z = s.quiebre(y) - 0.62 * k; e = lambda c: [(u * k, v * k) for u, v in c]
        s.parche(D, y, z, e(ovalo(0.535, 0.475, 16, 0.5)), "acero", 0.014); s.parche(D, y, z, e(ovalo(0.50, 0.44, 16, 0.5)), "negro", 0.018); s.parche(D, y, z + 0.27 * k, e(ovalo(0.13, 0.13)), "acero", 0.05, 0.035)
        s.parche(D, y, z, e([(0.05, -0.25), (0.05, 0.28), (-0.05, 0.28), (-0.05, -0.25)]), "acero_cepillado", 0.085, 0.06)
        for q in (1, -1): c = [(0.0, -0.36), (q * 0.20, -0.33), (q * 0.40, -0.06), (q * 0.35, 0.10), (q * 0.22, -0.13), (0.0, -0.20)]; s.parche(D, y, z, e(c if q > 0 else c[::-1]), "acero_cepillado", 0.115, 0.075)
        # imbornales: por ahí sale el agua de la cubierta
        y0, y1 = yt + 1.6, yt + 0.72 * (yb - yt); n = 9 if s.grande else 7
        for i in range(n): y = y0 + (y1 - y0) * i / (n - 1); z = max(s.z1 - 0.13, s.quiebre(y) + 0.17); s.parche(D, y, z, ovalo(0.17, 0.045, 10), "acero", 0.010); s.parche(D, y, z, ovalo(0.135, 0.024, 10), "negro", 0.014)
        # popa: puerta de costado, toma de aire del cuarto de máquinas y tapas de combustible y agua
        zc = (0.55 + s.quiebre(yt + 2.0) - 0.12) / 2; hc = zc - 0.55; marco(yt + 1.75, zc, 0.62, hc, 0.012, "negro"); s.parche(D, yt + 1.25, zc, ovalo(0.05, 0.10, 8), "acero", 0.016)
        y = yt + 3.55; w = 0.85; s.parche(D, y, s.zv[1] - 0.18, ovalo(w + 0.05, 0.25, 16, 0.4), "acero", 0.012); s.parche(D, y, s.zv[1] - 0.18, ovalo(w, 0.205, 16, 0.4), "negro", 0.016)
        for i in range(4): v = -0.15 + i * 0.10; s.parche(D, y, s.zv[1] - 0.18, [(-w + 0.06, v), (w - 0.06, v), (w - 0.06, v + 0.035), (-w + 0.06, v + 0.035)], "acero", 0.024)
        for i in range(3): s.parche(D, y - 0.30 + i * 0.30, s.zv[0] - 0.22, ovalo(0.055, 0.055, 10, 1.0), "acero", 0.014)

    # ── Piezas que se tocan ──
    def hoja_c(s, pts, z_a, z_b):
        """Muro invisible a lo largo de una línea en planta."""
        s.C.recalcula = False; banda(s.C, [(x, y, z_a) for x, y in pts], [(x, y, z_b) for x, y in pts], "teca", suave=False)

    def mueble(s, P, f, *a, choca=(0.0, 0.0), alto=1.05, z=None, **k):
        """Pone un mueble del kit y le hace su caja de choque del tamaño que tenga (encogida `choca` metros por lado; None = no estorba)."""
        g = P.inicio(); f(P, *a, **k); P.cierra(g)
        if choca is None: return
        som = P.mats.index("sombra_suave") if "sombra_suave" in P.mats else -1
        v = [w.co for w in g if w.is_valid and any(q.material_index != som for q in w.link_faces)]
        x0, x1, y0, y1 = min(c.x for c in v) + choca[0], max(c.x for c in v) - choca[0], min(c.y for c in v) + choca[1], max(c.y for c in v) - choca[1]; zb = min(c.z for c in v)
        if x1 - x0 > 0.05 and y1 - y0 > 0.05: s.C.caja(x0, x1, y0, y1, zb, zb + max(alto, 1.05, max(c.z for c in v) - zb if alto > 1.5 else alto), "teca", sin="z")

    def escritorio(s, P, x, y, z, rz, largo, **k):
        """Escritorio con su silla: cada uno con su caja de choque, para poder pararse junto a la silla y alcanzar los cajones."""
        s.mueble(P, K.escritorio, x, y, z, rz=rz, largo=largo, choca=None, **k); c, q = round(math.cos(rz)), round(math.sin(rz))
        for (x0, x1, y0, y1), h in (((-largo / 2, largo / 2, 0.0, 0.50), 1.05), ((-0.22, 0.42, 0.52, 1.02), 0.80)):
            a, b = sorted((x + x0 * c - y0 * q, x + x1 * c - y1 * q)), sorted((y + x0 * q + y0 * c, y + x1 * q + y1 * c)); s.C.caja(*a, *b, z, z + h, "teca", sin="z")

    def baranda(s, pts, z, P=None, tipo="cristal", alto=1.05, base=0.0, paso=1.55, choca=True):
        """Baranda a lo largo de una línea en planta: pasamanos corrido, postes de acero y cristal (o dos varillas)."""
        P = P or s.D; zf = z if callable(z) else (lambda y: z)
        tubo(P, [(x, y, zf(y) + alto) for x, y in pts], 0.028 if tipo != "teca" else 0.034, mat="acero" if tipo != "teca" else "teca", seg=6)
        d = 0.0; ult = pts[0]
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            L = math.hypot(b[0] - a[0], b[1] - a[1]); q = paso - d if i else 0.0
            while q <= L + 1e-6:
                x, y = a[0] + (b[0] - a[0]) * q / max(L, 1e-6), a[1] + (b[1] - a[1]) * q / max(L, 1e-6); P.cilindro(x, y, zf(y) + base, zf(y) + alto, 0.017, "acero", seg=6, tapas=False); q += paso
            d = (L - (q - paso)) if q > 0 else d
            if tipo == "cristal":
                hoja(P, [(a[0], a[1], zf(a[1]) + 0.07), (b[0], b[1], zf(b[1]) + 0.07), (b[0], b[1], zf(b[1]) + alto - 0.07), (a[0], a[1], zf(a[1]) + alto - 0.07)], [(0, 1, 2, 3)], "vidrio_baranda", suave=False)
        P.cilindro(pts[-1][0], pts[-1][1], zf(pts[-1][1]) + base, zf(pts[-1][1]) + alto, 0.017, "acero", seg=6, tapas=False)
        if tipo != "cristal":
            for h in ((0.36, 0.70) if alto > 0.9 else (0.5 * alto,)):
                tubo(P, [(x, y, zf(y) + max(base, h)) for x, y in pts], 0.010, mat="acero", seg=4)
        if choca: s.hoja_c(pts, (z if not callable(z) else s.z1) - 0.05, (z if not callable(z) else s.z1) + 1.15)

    def escalera(s, P, x0, x1, ya, za, yb, zb, mat="teca", contra="casco", baranda=(1, -1), zanca=True, cierra=True):
        """Tiro recto que sube de (ya, za) a (yb, zb). Se dibuja escalón por escalón y se pisa como rampa, para que la vista no brinque."""
        n = max(2, round((zb - za) / 0.196)); u = 1 if yb > ya else -1; h, p = abs(yb - ya) / n, (zb - za) / n
        for i in range(n):
            y0, z = ya + u * i * h, za + (i + 1) * p
            P.caja(x0, x1, y0 - u * 0.02, y0 + u * (h + 0.012), z - 0.035, z, mat, sin="xX" if zanca else "")
            (K.atras if u > 0 else K.frente)(P, x0, x1, y0, z - p, z - 0.035, contra); (K.atras if u > 0 else K.frente)(P, x0 + 0.06, x1 - 0.06, y0 - u * 0.0215, z - 0.030, z - 0.020, "luz_cortesia")
        if zanca:
            for x, c in ((x0, -1), (x1, 1)):
                q = [(x, ya - u * 0.02, za), (x, yb, zb - 0.30), (x, yb, zb), (x, ya - u * 0.02, za + p)]
                for o in (0, 1):
                    xx = x + c * 0.03 * o; v = [(xx, y, z) for _, y, z in q]; ve = (c > 0) == (o == 1); hoja(P, v, [(0, 1, 2, 3) if ve == (u > 0) else (3, 2, 1, 0)], contra, suave=False)
                hoja(P, [(x, ya, za + p), (x, yb, zb), (x + c * 0.03, yb, zb), (x + c * 0.03, ya, za + p)], [(0, 1, 2, 3) if (c < 0) == (u > 0) else (3, 2, 1, 0)], contra, suave=False)
        hoja(s.C, [(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], [(0, 1, 2, 3)], "teca", suave=False)
        for q in (-1, 1):
            x = x0 if q < 0 else x1
            hoja(s.C, [(x, ya, za), (x, yb, za), (x, yb, zb + 1.1), (x, ya, za + 1.1)], [(0, 1, 2, 3)], "teca", suave=False)
            if q in baranda:
                xx = x + q * 0.015; tubo(P, [(xx, ya, za + p + 0.92), (xx, yb, zb + 0.92)], 0.024, mat="acero", seg=6)
                for i in range(4):
                    y, z = ya + (yb - ya) * i / 3, za + p + (zb - za - p) * i / 3; P.cilindro(xx, y, z, z + 0.92, 0.014, "acero", seg=6, tapas=False)
                hoja(P, [(xx, ya, za + p + 0.06), (xx, yb, zb + 0.06), (xx, yb, zb + 0.86), (xx, ya, za + p + 0.86)], [(0, 1, 2, 3)], "vidrio_baranda", suave=False)
        if cierra: hoja(s.C, [(x0, yb, za), (x1, yb, za), (x1, yb, zb - 0.3), (x0, yb, zb - 0.3)], [(0, 1, 2, 3)], "teca", suave=False)

    # ── Obra de adentro ──
    def muro(s, eje, fijo, a0, a1, z, alto, vanos=(), mat=("interior", "interior"), esp=0.10, P=None, marco=True, pie=True):
        """Mamparo con sus puertas: `vanos` = [(desde, hasta, alto[, hoja])]. La hoja es corrediza y sale del lado con más muro; con hoja = ±1 abate
        hacia ese lado (+1: el mayor) y se queda abierta contra su tope. mat = (cara que ve al lado menor, cara que ve al mayor)."""
        P = P or s.F; h = esp / 2; s.C.recalcula = False
        f = (K.atras, K.frente) if eje == "x" else (lambda P, a, b, x, *r: K.izquierda(P, x, a, b, *r), lambda P, a, b, x, *r: K.derecha(P, x, a, b, *r))
        cortes = [a0] + [q for v in sorted(vanos) for q in v[:2]] + [a1]
        for p, q in zip(cortes[::2], cortes[1::2]):
            if q - p < 0.01: continue
            for k, c in ((0, -1), (1, 1)):
                if mat[k]:
                    f[k](P, p, q, fijo + c * h, z, z + alto, mat[k])
                    if pie: K.zoclo(P, p, q, fijo + c * h, z, eje=eje, cara=c, alto=0.10, mat="acero_cepillado")
            (s.C.caja(p, q, fijo - h, fijo + h, z, z + alto, "teca", sin="zZ") if eje == "x" else s.C.caja(fijo - h, fijo + h, p, q, z, z + alto, "teca", sin="zZ"))
        for i, (p, q, hv, *hoja_) in enumerate(sorted(vanos)):
            P.piso(*((p, q, fijo - h - 0.01, fijo + h + 0.01) if eje == "x" else (fijo - h - 0.01, fijo + h + 0.01, p, q)), z + 0.016, "nogal")      # umbral
            for k, c in ((0, -1), (1, 1)):
                if mat[k]: f[k](P, p, q, fijo + c * h, z + hv, z + alto, mat[k])
            en = (lambda v: (v, fijo)) if eje == "x" else (lambda v: (fijo, v)); rz = 0.0 if eje == "x" else PI / 2
            if marco and hoja_:                                # la hoja abierta sí estorba: va en lo que se toca
                hacia = hoja_[0] if eje == "x" else -hoja_[0]; K.portada(P, *en(p), z, q - p, hv, fondo=esp, rz=rz, abre=PI / 2, lado=hacia, dos=False)
                l0, l1 = sorted((fijo + hoja_[0] * 0.10, fijo + hoja_[0] * (q - p))); s.C.caja(*((p, p + 0.06, l0, l1) if eje == "x" else (l0, l1, p, p + 0.06)), z, z + hv, "teca", sin="z")
            elif marco:
                K.marco_puerta(P, *en(p), z, ancho=q - p, alto=hv, fondo=esp, rz=rz); del_mayor = cortes[2 * i + 3] - q > p - cortes[2 * i]
                K.corrediza(P, *en(q if del_mayor else p), z + 0.016, alto=hv - 0.06, rz=rz + (PI if del_mayor else 0.0), asoma=0.12 if q - p < 0.95 else 0.15)
            elif eje == "x": P.piso(p, q, fijo - h, fijo + h, z + hv, "nogal", abajo=True)
            else: P.piso(fijo - h, fijo + h, p, q, z + hv, "nogal", abajo=True)

    def costado(s, per, lado, y0, y1, z, alto, bajo="nogal", sill=0.46, dintel=2.06, sep=0.13, paso=1.5, vano=True, cristal=True, baja=0.012):
        """Costado con ventanal: murete, repisa, parteluces y dintel, siguiendo la curva de la caseta. Afuera, el mar."""
        F = s.F; ys = per.ys(y0, y1, n=9, paso=paso); w = lambda y: per.ancho(y) - sep; ad = lado > 0
        L = lambda zz, d=0.0: [(lado * (w(y) + d), y, zz) for y in ys]
        if not vano:
            banda(F, L(z), L(z + alto), bajo, adentro=ad); s.hoja_c([(lado * w(y), y) for y in ys], z, z + alto); return
        banda(F, L(z), L(z + sill), bajo, adentro=ad, suave=False); banda(F, L(z + sill), L(z + sill, 0.115), "marmol", adentro=ad, suave=False); banda(F, L(z + dintel), L(z + alto), "interior", adentro=ad, suave=False)
        banda(F, L(z + dintel, 0.115), L(z + dintel), "interior", adentro=ad, suave=False)
        banda(F, L(z + sill - 0.03, -0.012), L(z + sill, -0.012), "laton", adentro=ad, suave=False)
        banda(F, L(z + alto - baja - 0.055), L(z + alto - baja, -0.044), "nogal", adentro=ad, suave=False)
        for y in ys[1:-1] if len(ys) > 3 else ys:
            x = lado * (w(y) + 0.06); F.caja(x - 0.05, x + 0.05, y - 0.022, y + 0.022, z + sill, z + dintel, "casco", sin="zZ")
        if cristal: banda(F, L(z + sill, 0.09), L(z + dintel, 0.09), "vidrio_interior", suave=False)
        s.hoja_c([(lado * w(y), y) for y in ys], z, z + alto)

    def cortinas(s, per, lado, y0, y1, z, alto, zona, baja=0.09, corta=(), motor=1, sep=0.13):
        """Cortinas de motor del piso al plafón, pegadas al ventanal. Donde la caseta se curva van en tramos rectos: cada uno se separa del cristal a lo más 6 cm.
        `corta` = dónde hay que partirlas porque algo llega hasta el muro (la celosía)."""
        w = lambda y: per.ancho(y) - sep - 0.07; ini = max(y0, per.ya + per.r); y1 -= 0.02
        def comba(a, b): return max(w(a + (b - a) * i / 12) - (w(a) + (w(b) - w(a)) * i / 12) for i in range(13))
        cortes = [ini, *corta, y1]
        for a, b in zip(cortes, cortes[1:]):
            n = next(n for n in range(1, 9) if all(comba(a + (b - a) * i / n, a + (b - a) * (i + 1) / n) < 0.06 for i in range(n)))
            for i in range(n):
                p, q = a + (b - a) * i / n + (-0.09 if i else 0.015), a + (b - a) * (i + 1) / n + (0.09 if i < n - 1 else -0.015); m = 0.075 * (i % 2)      # entre tramos se traslapan, uno delante del otro: cerradas no dejan rendija
                (xp, xq) = (lado * (w(p) - m), lado * (w(q) - m)); L = math.hypot(xq - xp, q - p)
                K.cortinaje(s.F, _entre(xp, xq), _entre(p, q), z + 0.03, L, alto - baja - 0.055, rz=math.atan2(-lado * (q - p), lado * (xp - xq)), zona=zona, telas=("cortina",), motor=motor)

    def cuarto(s, x0, x1, y0, y1, z, alto, zona, piso="duela", raso=True, cajillo=0.34, focos=None, per=None, baja=0.10, dibujo=None):
        """Piso, plafón con luz indirecta y ficha del cuarto (para que desde adentro sólo se dibujen sus cosas)."""
        F = s.F; F.ancla("cuarto", (x0 + x1) / 2, 0, z, zona=zona, an=round((x1 - x0) / 2, 2), y0=round(y0, 2), y1=round(y1, 2), alto=round(alto, 2))
        if per: cubierta(F, lambda y: per.ancho(y) - 0.10, per.ys(y0, y1), z + 0.012, piso, xmin=x0 - 0.05, xmax=x1 + 0.05)
        elif piso: F.piso(x0, x1, y0, y1, z + 0.012, piso)
        zt = z + alto
        if raso == "charola":                                    # orilla baja que sigue la curva de la caseta y, al centro, la charola con luz y dibujo
            wm = min(x1, per.ancho(y1) - 0.55) if per else x1; q = (-wm if per else x0, wm, y0 + 0.12, y1 - 0.12)
            if per: cubierta(F, lambda y: per.ancho(y) - 0.10, per.ys(y0, y1), zt - baja, "plafon", huecos=[q], abajo=True, xmin=x0 - 0.05, xmax=x1 + 0.05); s.moldura(x0, x1, y0, y1, zt - baja, per=per)
            s.charola(*q, zt, zona, cajillo=cajillo, baja=baja); F.ancla("luz", (x0 + x1) / 2, (y0 + y1) / 2, zt - 0.9, zona=zona, tipo="indirecta")
        elif raso: K.cielo_raso(F, x0, x1, y0, y1, zt, cajillo=min(cajillo, 0.24 * min(x1 - x0, y1 - y0)), zona=zona, baja=baja, luz=False); s.moldura(x0, x1, y0, y1, zt - baja); m = min(cajillo, 0.24 * min(x1 - x0, y1 - y0)) + 0.24; s.plafon(x0 + m, x1 - m, y0 + m, y1 - m, zt - 0.013, dibujo, "y" if y1 - y0 > x1 - x0 else "x") if dibujo else None; F.ancla("luz", (x0 + x1) / 2, (y0 + y1) / 2, zt - 0.75, zona=zona, tipo="indirecta")
        else:
            if per: cubierta(F, lambda y: per.ancho(y) - 0.10, per.ys(y0, y1), zt - 0.01, "plafon", abajo=True, xmin=x0 - 0.05, xmax=x1 + 0.05)
            else: F.piso(x0, x1, y0, y1, zt - 0.01, "plafon", abajo=True)
            s.moldura(x0, x1, y0, y1, zt - 0.01, per=per); F.ancla("luz", (x0 + x1) / 2, (y0 + y1) / 2, zt - 0.9, zona=zona, tipo="indirecta")
        zf = zt - (baja if raso == "charola" else 0.012 if raso else 0.010)
        if focos: K.focos(F, focos, zf, d=0.10)

    def moldura(s, x0, x1, y0, y1, z, per=None, mat="nogal", h=0.055):
        """Cornisa a 45° donde el muro se junta con el plafón (z = cara del plafón)."""
        F = s.F; d = h * 0.8
        for a, b, y, u in ((x0, x1, y0, 1), (x0, x1, y1, -1)):
            hoja(F, [(a, y, z - h), (b, y, z - h), (b, y + u * d, z), (a, y + u * d, z)], [(3, 2, 1, 0) if u > 0 else (0, 1, 2, 3)], mat, suave=False)
        if per: return
        for x, u in ((x0, 1), (x1, -1)): hoja(F, [(x, y0, z - h), (x, y1, z - h), (x + u * d, y1, z), (x + u * d, y0, z)], [(0, 1, 2, 3) if u > 0 else (3, 2, 1, 0)], mat, suave=False)

    def plafon(s, x0, x1, y0, y1, z, estilo=None, eje="y", luz=True):
        """Dibujo del plafón dentro de la charola de luz indirecta; cada decoración trae el suyo. `z` = cara de arriba; nada baja más de 7 cm.
        listones = duela calada de roble · casetones = vigas y filete de latón · cuero = tableros acolchados · gala = abanico de latón sobre nogal pulido"""
        F = s.F; e = estilo or s.estilo; A, L = x1 - x0, y1 - y0; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        def viga(a, b, c, d, z0, z1, mat): F.caja(a, b, c, d, z0, z1, mat, sin="Z")
        def aro(a, b, c, d, g, z0, z1, mat): viga(a, b, c, c + g, z0, z1, mat); viga(a, b, d - g, d, z0, z1, mat); viga(a, a + g, c + g, d - g, z0, z1, mat); viga(b - g, b, c + g, d - g, z0, z1, mat)
        if e == "listones":
            w = A if eje == "y" else L; n = max(4, round(w / 0.135)); p = w / n
            for i in range(n):
                q = (x0 if eje == "y" else y0) + (i + 0.5) * p; viga(*((q - 0.04, q + 0.04, y0, y1) if eje == "y" else (x0, x1, q - 0.04, q + 0.04)), z - 0.045, z, "nogal")
        elif e == "casetones":
            nx, ny = max(1, round(A / 1.05)), max(1, round(L / 1.05)); g = 0.075; aro(x0, x1, y0, y1, g, z - 0.065, z, "nogal")
            for i in range(1, nx): q = x0 + A * i / nx; viga(q - g / 2, q + g / 2, y0 + g, y1 - g, z - 0.064, z, "nogal")
            for j in range(1, ny): q = y0 + L * j / ny; viga(x0 + g, x1 - g, q - g / 2, q + g / 2, z - 0.063, z, "nogal")
            for i in range(nx):
                for j in range(ny):
                    a, b, c, d = x0 + A * i / nx + g * 0.8, x0 + A * (i + 1) / nx - g * 0.8, y0 + L * j / ny + g * 0.8, y0 + L * (j + 1) / ny - g * 0.8; aro(a, b, c, d, 0.014, z - 0.030, z, "laton"); aro(a + 0.09, b - 0.09, c + 0.09, d - 0.09, 0.028, z - 0.016, z, "interior")
        elif e == "cuero":
            nx, ny = max(1, round(A / 0.72)), max(1, round(L / 0.72))
            for i in range(nx):
                for j in range(ny): a, c = x0 + A * i / nx, y0 + L * j / ny; F.mullido(a + 0.010, a + A / nx - 0.010, c + 0.010, c + L / ny - 0.010, z - 0.050, z + 0.02, "cuero_miel", r=0.022, infla=0.012, n=(1, 1, 1), sin="Z")
            aro(x0 - 0.05, x1 + 0.05, y0 - 0.05, y1 + 0.05, 0.045, z - 0.055, z, "nogal"); aro(x0 - 0.005, x1 + 0.005, y0 - 0.005, y1 + 0.005, 0.010, z - 0.060, z, "laton")
        else:                                                    # gala
            F.piso(x0, x1, y0, y1, z - 0.030, "nogal", abajo=True); aro(x0 - 0.05, x1 + 0.05, y0 - 0.05, y1 + 0.05, 0.055, z - 0.060, z, "casco"); aro(x0 + 0.10, x1 - 0.10, y0 + 0.10, y1 - 0.10, 0.012, z - 0.037, z - 0.030, "laton")
            a, b = A / 2 - 0.112, L / 2 - 0.112; n = 14 if A < L else 12; r0 = min(a, b) * 0.30; zz = z - 0.036
            for i in range(2 * n):                               # rayos de latón, del óvalo del centro a la orilla
                q = PI * (i + 0.5) / n; c, v = math.cos(q), math.sin(q); f = min(a / max(1e-6, abs(c)), b / max(1e-6, abs(v))); px, py = -v * 0.006, c * 0.006
                F.quad((cx + c * f - px, cy + v * f - py, zz), (cx + c * f + px, cy + v * f + py, zz), (cx + c * r0 + px, cy + v * r0 + py, zz), (cx + c * r0 - px, cy + v * r0 - py, zz), "laton")
            for r, zr, mat in ((r0, 0.045, "laton"), (r0 * 0.92, 0.050, "casco")): F.cilindro(cx, cy, z - zr, z - 0.028, r, mat, seg=32)

    def charola(s, x0, x1, y0, y1, zt, zona, cajillo=0.45, baja=0.09, margen=0.42, estilo=None, eje="y"):
        """Plafón de dos niveles: orilla baja, cajillo con luz escondida y, arriba, el dibujo de la decoración."""
        K.cielo_raso(s.F, x0, x1, y0, y1, zt, cajillo=cajillo, zona=zona, luz=False, baja=baja); m = cajillo + margen
        if x1 - x0 - 2 * m > 0.5 and y1 - y0 - 2 * m > 0.5: s.plafon(x0 + m, x1 - m, y0 + m, y1 - m, zt - 0.013, estilo, eje)

    def friso(s, eje, fijo, a, b, z, cara, alto=0.92, mat="lambrin"):
        """Friso de listones a media altura con su remate: viste los muros de la tripulación y los defiende de los golpes."""
        F = s.F; f = fijo + cara * 0.014; K.forro(F, a, b, f, z + 0.012, z + alto, eje=eje, cara=cara, mat=mat); c, d = sorted((fijo, fijo + cara * 0.032))
        F.caja(*((a, b, c, d) if eje == "x" else (c, d, a, b)), z + alto, z + alto + 0.03, "nogal")

    def cierra(s):
        salida = [s.B, s.D, *s.Fs, s.C]
        for P in salida:
            P.mats = [s.cambia.get(m, m) for m in P.mats]
            for _, _, _, d in P._anclas:
                if isinstance(d.get("var"), str) and "|" in d["var"]: d["var"] = d["var"].split("|")[s.letra]
        return salida

    @property
    def tiro(s): return s.M["tiro"]


# ── Obra de afuera ────────────────────────────────────────────────────────────────────────────────────────────
def obra(s):
    """Cubiertas, casetas con ventanal corrido, losas voladas, escaleras de popa, toldo rígido y mástil."""
    M, B, D, C = s.M, s.B, s.D, s.C; z0, z1, z2, z3 = M["z"]; yt = M["yt"]; e = s.e
    tx0, tx1, ty0, ty1 = M["tiro"]; ex0, ex1 = M["ancla"]; sy0, sy1 = M["sube"]; qx0, qx1, qy0 = M["sol"]
    c1, c2, l2, l3 = M["casa1"], M["casa2"], M["losa2"], M["losa3"]
    # Cubierta principal: teca de borda a borda; adentro de la caseta queda bajo los pisos finos
    ys = [yt + i * (M["yb"] - 0.25 - yt) / 26 for i in range(27)]; w1 = lambda y: max(0.0, s.ancho_casco(y, z1) - 0.10)
    h1 = [(tx0, tx1, ty0 + 0.35, ty1)]
    cubierta(B, w1, ys, z1, "teca_cubierta", huecos=h1); cubierta(C, w1, ys, z1, "teca", huecos=h1)
    # Losas voladas de las cubiertas de arriba: canto blanco en bisel, plafón y teca encima
    hueco2 = [(ex0 - 0.04, ex1 + 0.04, sy0 - 0.35, sy1), (tx0, tx1, ty0 + 0.35, ty1)]
    for per, z, hs, tapa in ((l2, z2, hueco2, "teca_cubierta"), (l3, z3, [], "teca_cubierta")):
        yy = per.ys(n=11); ch = per.con(-0.42, 0.35, 0, -0.55); yb = [ch.ya + (y - per.ya) * (ch.yf - ch.ya) / (per.yf - per.ya) for y in yy]; yb[-1] = ch.yf
        cubierta(B, lambda y: per.ancho(y) - 0.05, yy, z, tapa, huecos=hs); cubierta(C, per.ancho, yy, z, "teca", huecos=hs)
        cubierta(B, ch.ancho, yb, z - e, "casco", huecos=hs, abajo=True)
        lin = lambda p, v, zz: [(x, y, z_) for x, y, z_ in p.linea(v, zz)]
        a, b, c, d = lin(ch, yb, z - e), lin(per, yy, z - 0.13), lin(per, yy, z + 0.035), lin(per.con(-0.05), yy, z + 0.035)
        assert len(a) == len(b) == len(c) == len(d), "el canto de la losa quedó recorrido"; banda(B, a, b, "casco"); banda(B, b, c, "casco"); banda(B, c, d, "casco", suave=False)
        for y, u in ((per.ya, 1),):                                                    # canto de popa
            w = per.ancho(y); K.atras(B, -w, w, y, z - 0.13, z + 0.035, "casco"); hoja(B, [(-ch.ancho(yb[0]), yb[0], z - e), (ch.ancho(yb[0]), yb[0], z - e), (w, y, z - 0.13), (-w, y, z - 0.13)], [(0, 1, 2, 3)], "casco", suave=False)
        for x0, x1, y0, y1 in hs:                                                      # forro de los huecos de escalera
            K.derecha(B, x0, y0, y1, z - e, z, "casco"); K.izquierda(B, x1, y0, y1, z - e, z, "casco"); K.frente(B, x0, x1, y0, z - e, z, "casco"); K.atras(B, x0, x1, y1, z - e, z, "casco")
        banda(D, [(x * 0.995, y, z_) for x, y, z_ in lin(per.con(-0.20, 0.17, 0, -0.27), yy, z - e + 0.055)], [(x * 0.995, y, z_ + 0.02) for x, y, z_ in lin(per.con(-0.20, 0.17, 0, -0.27), yy, z - e + 0.055)], "luz_cortesia")
    for x0, x1, y0, y1 in h1:
        K.derecha(B, x0, y0, y1, z1 - e, z1, "casco"); K.izquierda(B, x1, y0, y1, z1 - e, z1, "casco"); K.atras(B, x0, x1, y1, z1 - e, z1, "casco")
    # Casetas: murete, ventanal ahumado de punta a punta y dintel; la proa se va echando hacia atrás
    for per, z, alto, tiro in ((c1, z1, s.alto[1], 1.35), (c2, z2, s.alto[2], 1.55)):
        s.piso(1 if per is c1 else 2)
        q = lambda h: per.con(-0.05 * h, 0, -0.35 * tiro * h / 2.0, -tiro * h / 2.0)
        yy = per.ys(n=10); esc = lambda p: [p.ya + (y - per.ya) * (p.yf - p.ya) / (per.yf - per.ya) if y > per.yc else p.ya + (y - per.ya) * (p.yc - p.ya) / (per.yc - per.ya) for y in yy]
        def L(h, d=0.0): p = q(h).con(d); v = [min(y, p.yf) for y in _mapa(per, p, yy)]; return p.linea(v, z + h)
        cosidas(B, L(0), L(0.44), "casco"); cristal(B, L(0.44, -0.035), L(2.08, -0.035)); cosidas(B, L(2.08), L(alto + 0.02), "casco"); cosidas(B, L(0.44, 0.0), L(0.44, -0.035), "casco"); cosidas(B, L(0.44, -0.03), L(0.462, -0.03), "acero")
        s.hoja_c([(x, y) for x, y, _ in per.con(-0.06, 0, 0, -0.10).linea(per.con(-0.06, 0, 0, -0.10).ys(n=8), 0)], z, z + alto)
        # popa de la caseta: cancel corredizo de piso a techo con el claro abierto al centro
        v, w = (1.05 if s.grande else 0.95), per.ancho(per.ya); hv = 2.14
        for lado in (1, -1):
            a, b = sorted((lado * v, lado * (w - 0.12))); cristal(B, [(a, per.ya + 0.05, z + 0.05), (b, per.ya + 0.05, z + 0.05)], [(a, per.ya + 0.05, z + hv), (b, per.ya + 0.05, z + hv)]); K.frente(s.F, a, b, per.ya + 0.07, z + 0.05, z + hv, "vidrio_interior")
            for x in (a, (a + b) / 2, b): D.caja(x - 0.03, x + 0.03, per.ya, per.ya + 0.10, z, z + hv, "acero", sin="zZ")
            c, d = sorted((lado * (w - 0.12), lado * w)); K.atras(B, c, d, per.ya, z, z + alto, "casco"); s.hoja_c([(a, per.ya + 0.06), (b, per.ya + 0.06)], z, z + alto); D.caja(a, b, per.ya, per.ya + 0.10, z, z + 0.05, "acero", sin="zxX")
        K.atras(B, -w, w, per.ya, z + hv, z + alto, "casco"); D.piso(-w, w, per.ya, per.ya + 0.12, z + hv, "casco", abajo=True); K.frente(s.F, -w, w, per.ya + 0.12, z + hv, z + alto, "interior")
        D.caja(-v, v, per.ya, per.ya + 0.10, z - 0.004, z + 0.012, "acero", sin="zxX")
    # Fondo que se ve por la puerta aunque uno esté lejos
    K.atras(B, -c1.w + 0.15, c1.w - 0.15, M["com"] + 0.02, z1, z1 + s.alto[1], "nogal"); K.atras(B, -c2.w + 0.15, c2.w - 0.15, M["com"] + 0.02, z2, z2 + s.alto[2], "nogal")
    # Puntales de popa
    for x, y, za, zb in ((l2.w - 0.55, l2.ya + 1.3, z1, z2 - e), (l3.w - 0.45, l3.ya + 0.9, z2, z3 - e)):
        for lado in (1, -1):
            if lado > 0 and za == z1: x_, y_ = x, sy1 + 0.35                       # el de estribor libra la escalera
            else: x_, y_ = x, y
            hoja(B, [(lado * x_ - 0.05, y_ - 0.35, za), (lado * x_ + 0.05, y_ - 0.35, za), (lado * x_ + 0.05, y_ + 0.05, za), (lado * x_ - 0.05, y_ + 0.05, za), (lado * x_ - 0.05, y_ + 0.25, zb), (lado * x_ + 0.05, y_ + 0.25, zb), (lado * x_ + 0.05, y_ + 0.95, zb), (lado * x_ - 0.05, y_ + 0.95, zb)],
                 [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "casco", suave=False); s.C.caja(lado * x_ - 0.05, lado * x_ + 0.05, y_ - 0.35, y_ + 0.6, za, zb, "teca", sin="zZ")
    # ── Escaleras de afuera ──
    ya = M["yp"] + 1.1
    for lado in (1, -1):
        a, b = sorted((lado * ex0, lado * ex1)); s.escalera(B, a, b, ya, z0, yt, z1, mat="teca_cubierta", baranda=(-lado,), zanca=True)
    s.escalera(B, ex0, ex1, sy0, z1, sy1, z2, mat="teca_cubierta", baranda=(-1, 1)); s.escalera(B, qx0, qx1, qy0, z2, l3.ya, z3, mat="teca_cubierta", baranda=(-1, 1))
    # ── Barandas ──
    def casco_linea(y0, y1, lado, d=0.09, n=10):
        return [(lado * max(0.0, s.ancho_casco(y, s.regala(y)) - d), y) for y in [y0 + (y1 - y0) * i / n for i in range(n + 1)]]
    yfin = 0.36 * M["yb"]
    for lado in (1, -1):
        p = casco_linea(yt + 0.02, yfin, lado, n=6); g = [s.regala(y) - z1 for _, y in p]
        tubo(D, [(x, y, z1 + 1.06) for x, y in p], 0.030, mat="acero", seg=6); tubo(D, [(x, y, z1 + (1.06 + h) / 2) for (x, y), h in zip(p, g)], 0.011, mat="acero", seg=4)
        for i in range(13):
            y = yt + 0.05 + (yfin - yt - 0.1) * i / 12; x = lado * (s.ancho_casco(y, s.regala(y)) - 0.09); D.cilindro(x, y, s.regala(y), z1 + 1.06, 0.017, "acero", seg=6, tapas=False)
        p = casco_linea(yfin, M["yb"] - 1.6, lado, n=9); tubo(D, [(x, y, s.regala(y) + 0.24) for x, y in p], 0.024, mat="acero", seg=6)
        for x, y in p[1:]: D.cilindro(x, y, s.regala(y), s.regala(y) + 0.24, 0.015, "acero", seg=6, tapas=False)
        s.hoja_c(casco_linea(yt, M["yb"] - 1.7, lado, d=0.12, n=18), z1 - 0.05, z1 + 1.2)
    xp = max(0.3, s.ancho_casco(M["yb"] - 1.7, z1 + 1)); s.hoja_c([(xp, M["yb"] - 1.72), (-xp, M["yb"] - 1.72)], z1 - 0.05, z1 + 1.2)
    # peto de popa entre las dos escaleras, con el nombre del yate por fuera
    B.caja(-ex0 + 0.06, ex0 - 0.06, yt - 0.02, yt + 0.12, z1 - 0.02, z1 + 0.92, "casco", sin="z"); B.caja(-ex0 + 0.04, ex0 - 0.04, yt - 0.04, yt + 0.14, z1 + 0.92, z1 + 0.96, "teca"); s.hoja_c([(-ex0 + 0.05, yt + 0.05), (ex0 - 0.05, yt + 0.05)], z1 - 0.05, z1 + 1.2)
    for lado in (1, -1): x0, x1 = sorted((lado * (ex1 + 0.05), lado * (s.ancho_casco(yt + 0.05, z1) - 0.05))); B.caja(x0, x1, yt - 0.02, yt + 0.12, z1 - 0.02, z1 + 0.96, "casco", sin="z"); s.hoja_c([(x0, yt + 0.05), (x1, yt + 0.05)], z1 - 0.05, z1 + 1.2)
    K.conjunto(D, "yate_nombre", 0, yt - 0.022, z1 + (0.10 if not s.grande else 0.02), rz=PI, var="pieza", esc=1.0 if not s.grande else 1.32)
    k = 1.0 if not s.grande else 1.32; zt_ = z1 + 0.925; D.caja(-1.32 * k, 1.32 * k, yt - 0.115, yt - 0.04, zt_, zt_ + 0.022, "acero"); D.piso(-1.30 * k, 1.30 * k, yt - 0.105, yt - 0.070, zt_ - 0.002, "luz_cortesia", abajo=True)      # regleta tapada por arriba que baña el nombre
    for per, z, claros in ((l2, z2, []), (l3, z3, [(qx0, qx1)])):
        p = per.con(-0.13, 0.13, 0, -0.13); L = [(x, y) for x, y, _ in p.linea(p.ys(n=9, paso=2.4), 0)]; s.baranda(L, z)
        xs = [-p.ancho(p.ya)] + [q for c in claros for q in c] + [p.ancho(p.ya)]
        for a, b in zip(xs[::2], xs[1::2]):
            if b - a > 0.1: s.baranda([(a, p.ya), (b, p.ya)], z)
    s.baranda([(ex0 - 0.07, sy1), (ex0 - 0.07, sy0 - 0.38), (ex1 + 0.07, sy0 - 0.38)], z2); s.baranda([(ex1 + 0.07, sy0 - 0.38), (ex1 + 0.07, sy1)], z2) if l2.w - ex1 > 0.5 else None
    # ── Toldo rígido con su arco, radar, domos y antenas ──
    t, zt = M["toldo"], M["techo"]; yy = t.ys(n=7); w = t.w
    for lado in (1, -1):
        for y, dy, an in ((t.ya + 1.5, 0.9, 0.75), (t.yc + 0.6, -0.5, 0.55)):
            x0, x1 = lado * (l3.w - 0.34), lado * (w - 0.35); q = [(x0, y, z3), (x0, y + an, z3), (x1, y + an - dy, zt), (x1, y - dy, zt)]; g = 0.07
            co = [(x - g, y_, z_) for x, y_, z_ in q] + [(x + g, y_, z_) for x, y_, z_ in q]; hoja(B, co, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 4, 7, 3), (1, 2, 6, 5)], "casco", suave=False); s.C.caja(x0 - 0.08, x0 + 0.08, y, y + an, z3, zt, "teca", sin="zZ")
    ch = t.con(-0.25, 0.2, 0, -0.3); yb = _mapa(t, ch, yy); cubierta(B, ch.ancho, yb, zt - 0.02, "teca", abajo=True); cubierta(B, t.ancho, yy, zt + 0.16, "casco"); cosidas(B, ch.linea(yb, zt - 0.02), t.linea(yy, zt + 0.08), "casco"); cosidas(B, t.linea(yy, zt + 0.08), t.linea(yy, zt + 0.16), "casco")
    K.atras(B, -t.ancho(t.ya), t.ancho(t.ya), t.ya, zt + 0.02, zt + 0.16, "casco")
    K.focos(D, [(x, y) for x in (-w * 0.55, 0, w * 0.55) for y in (t.ya + 1.4, (t.ya + t.yf) / 2, t.yf - 1.3)], zt - 0.022, d=0.12); D.ancla("luz", 0, (t.ya + t.yf) / 2, zt - 0.6, zona="azotea", tipo="indirecta")
    ym = t.ya + 1.5; hoja(B, [(x, y, z_) for z_, x0, y0, y1 in ((zt + 0.15, 0.34, ym - 0.6, ym + 0.9), (zt + 1.25, 0.16, ym - 0.75, ym + 0.05)) for x, y in ((-x0, y0), (x0, y0), (x0, y1), (-x0, y1))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], "casco", suave=False)
    B.caja(-w * 0.62, w * 0.62, ym - 0.62, ym - 0.18, zt + 0.92, zt + 1.02, "casco"); per = [(0, 0.62), (0.12, 0.92), (0.35, 1.0), (0.6, 0.93), (0.82, 0.66), (0.95, 0.3), (1.0, 0.02)]
    for lado in (1, -1): K.tubo_perfil(B, lado * w * 0.48, ym - 0.4, zt + 1.02, 0.78, 0.36, per, "casco"); K.tubo_perfil(D, lado * w * 0.62, ym + 1.1, zt + 0.16, 0.52, 0.24, per, "casco")
    D.caja(-0.95, 0.95, ym - 0.34, ym - 0.18, zt + 1.36, zt + 1.48, "casco"); D.cilindro(0, ym - 0.26, zt + 1.25, zt + 1.37, 0.12, "casco", seg=10)
    for x, h in ((-0.28, 2.4), (0.28, 2.9), (0, 1.5)): D.cilindro(x, ym - 0.55, zt + 1.2, zt + 1.2 + h, 0.013, "casco", seg=5, r2=0.006, tapas=False)
    D.caja(-0.035, 0.035, ym - 0.60, ym - 0.53, zt + 1.2 + 1.45, zt + 1.2 + 1.55, "luz_farol"); D.cilindro(0, ym - 0.565, zt + 1.2 + 1.55, zt + 1.2 + 1.60, 0.10, "casco", seg=12, r2=0.03); D.cilindro(0, ym - 0.565, zt + 1.2 + 1.53, zt + 1.2 + 1.55, 0.095, "casco", seg=12, r2=0.10)      # farol de fondeo, tapado por arriba: no le roba estrellas al cielo
    # Bandera de popa (franjas turquesa y blanca: sin país) y su asta
    D.cilindro(0, yt - 0.02, z1 + 0.96, z1 + 2.5, 0.018, "teca", seg=6, r2=0.012); n = 7
    for k, m in enumerate(("tela_turquesa", "tela_blanca", "tela_turquesa")):
        f = lambda i, h: (0.05 * math.sin(i * 1.35 + 0.6) * i / n, yt - 0.04 - i * 0.12, z1 + 2.42 - 0.17 * h - 0.02 * i)
        for u in (False, True): banda(D, [f(i, k + 1) for i in range(n + 1)], [f(i, k) for i in range(n + 1)], m, adentro=u)


def _mapa(per, p, yy):
    """Las mismas estaciones, llevadas al perfil `p` (para coser contornos que se van recorriendo)."""
    return [p.ya + (y - per.ya) * (p.yc - p.ya) / (per.yc - per.ya) if y <= per.yc else p.yc + (y - per.yc) * (p.yf - p.yc) / (per.yf - per.yc) for y in yy]


def cosidas(P, a, b, mat):
    n = min(len(a), len(b))
    if len(a) != len(b):                                        # la punta de la proa: las dos líneas deben traer los mismos puntos
        raise ValueError(f"líneas de distinto largo ({len(a)} y {len(b)}) en {mat}")
    banda(P, a[:n], b[:n], mat)


def amarre(s):
    """Pasarela que apoya en el muelle, cabos de cornamusa a cornamusa y defensas. La orilla del muelle queda a `muelle` metros de la popa."""
    M, D, C = s.M, s.D, s.C; z0, z1 = M["z"][:2]; yp, yt = M["yp"], M["yt"]; zm = 1.25; ym = yp - M["muelle"]; b = M["b"]

    def cornamusa(x, y, z, rz=0.0, k=1.0):
        g = D.inicio(); D.caja(-0.16, 0.16, -0.055, 0.055, 0.0, 0.02, "acero"); D.caja(-0.05, 0.05, -0.03, 0.03, 0.02, 0.07, "acero", sin="zZ"); D.cilindro(0, 0, -0.17, 0.17, 0.022, "acero", seg=8); D.mueve_desde(g, (0, 0, 0)); D.transforma(g[-16:], _acuesta(0.09)); D.mueve_desde(_todo(D, g), (x, y, z), rz, escala=k)
    # Pasarela: dos largueros de acero, tablones de teca, candeleros y cabo de mano. De la orilla del muelle a la plataforma
    ya, yb = ym - 0.75, yp + 1.35; za, zb = zm + 0.05, z0 + 0.05; w = 0.52; n = 16; f = lambda y: za + (zb - za) * (y - ya) / (yb - ya)
    for i in range(n):
        a, b_ = ya + (yb - ya) * i / n + 0.008, ya + (yb - ya) * (i + 1) / n - 0.008; D.caja(-w, w, a, b_, f((a + b_) / 2) - 0.028, f((a + b_) / 2), "teca", rx=math.atan2(zb - za, yb - ya))
    for x in (-w - 0.03, w + 0.03):
        hoja(D, [(x + q, y, f(y) + h) for y in (ya, yb) for q, h in ((-0.03, -0.09), (0.03, -0.09), (0.03, 0.025), (-0.03, 0.025))], [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0), (0, 1, 2, 3), (7, 6, 5, 4)], "acero", suave=False)
        P_ = [ya + 0.12, (ya + yb) / 2, yb - 0.15]
        for y in P_: D.cilindro(x, y, f(y), f(y) + 0.98, 0.016, "acero", seg=6); bola(D, x, y, f(y) + 1.0, 0.030, "acero", sub=1)
        for h in (0.93, 0.50):
            for p, q in zip(P_, P_[1:]): cable(D, (x, p, f(p) + h), (x, q, f(q) + h), r=0.014, cuelga=0.07, n=5, seg=4)
        s.hoja_c([(x, ya), (x, yb)], z0 - 0.1, zm + 1.15)
    hoja(C, [(-w, ya, za), (w, ya, za), (w, yb, zb), (-w, yb, zb)], [(0, 1, 2, 3)], "teca", suave=False); D.caja(-w - 0.08, w + 0.08, ya - 0.10, ya + 0.05, zm, zm + 0.035, "acero")
    K.conjunto(D, "yate_bienvenida", 0.98, ym - 0.62, zm, rz=PI); K.conjunto(D, "yate_tapete", 0, ym - 1.22, zm, rz=PI)
    # Cabos de popa: del bitón de la aleta a la orilla del muelle
    xm = 2.15 if s.grande else 2.9
    for lado in (1, -1):
        x = lado * (s.ancho_casco(yt + 1.0, z1) - 0.10); p = (x, yt + 1.0, s.regala(yt + 1.0) + 0.05); q = (lado * xm, ym - 0.32, zm + 0.07); cornamusa(p[0], p[1], p[2] - 0.05, PI / 2); cornamusa(q[0], q[1], zm, 0.0 if s.grande else 0.4 * lado); cable(D, (x + lado * 0.12, yt + 0.8, p[2]), q, r=0.024, cuelga=0.30, n=9)
    # Cabos al dedo del muelle (siempre a estribor) y defensas entre el casco y el muelle
    if not s.grande:
        xd = b + 0.75 + 0.28
        for ya_, yb_ in ((13.0, 8.6), (4.0, -3.5), (-9.0, -2.2), (-12.5, -15.5)):
            x = s.ancho_casco(ya_, z1 + 0.3) - 0.10; zr = s.regala(ya_); cornamusa(x, ya_, zr, PI / 2); cornamusa(xd, yb_, zm, PI / 2); cable(D, (x + 0.13, ya_, zr + 0.05), (xd, yb_, zm + 0.07), r=0.022, cuelga=0.18, n=8)
    else:                                                       # el insignia queda por la proa a dos boyas y a su ancla
        for lado in (1, -1):
            y = M["yb"] - 3.5; x = lado * s.ancho_casco(y, s.regala(y)); cable(D, (x, y, s.regala(y) + 0.03), (lado * 8.5, M["yb"] + 7.5, 0.42), r=0.026, cuelga=0.6, n=10); bola(D, lado * 8.5, M["yb"] + 7.5, 0.16, 0.48, "tela_coral", sub=2); D.cilindro(lado * 8.5, M["yb"] + 7.5, 0.55, 0.72, 0.05, "acero", seg=8)
    for lado, lugares in ((1, (-13.0, -7.0, -0.5, 5.0, 9.4)), (-1, (-11.0, 0.0, 8.0))) if not s.grande else ((1, (-20, -8, 6)), (-1, (-20, -8, 6))):
        for y in lugares:
            w = s.ancho_casco(y, 1.0); x = lado * (w + 0.31); K.tubo_perfil(D, x, y, 0.30, 1.30, 0.29, [(0, 0.10), (0.03, 0.55), (0.12, 0.95), (0.25, 1.0), (0.75, 1.0), (0.88, 0.95), (0.97, 0.5), (1.0, 0.14)], "tela_blanca" if s.casco != "casco" else "casco_azul", 14)
            cable(D, (x, y, 1.6), (lado * (s.ancho_casco(y, s.regala(y)) - 0.02), y, s.regala(y) + 0.02), r=0.012, cuelga=0.0, n=2, seg=4)


def _acuesta(z):
    from mathutils import Matrix
    return Matrix.Translation((0, 0, z)) @ Matrix.Rotation(PI / 2, 4, 'Y')


def _todo(P, g):
    P._grupos.append(g); return g


def cubiertas(s):
    """Muebles de afuera: popa con bar, terraza de arriba con mesa puesta, solárium con jacuzzi y proa."""
    M, D, C, G_ = s.M, s.D, s.C, s.grande; z0, z1, z2, z3 = M["z"]; yt = M["yt"]; c1, c2 = M["casa1"], M["casa2"]; ex0, ex1 = M["ancla"]; sy0, sy1 = M["sube"]; acento = "tela_turquesa"
    # ── Popa principal: sala corrida contra el peto y bar junto al salón ──
    L = 2 * ex0 - 0.9; s.mueble(D, K.sofa, 0, yt + 0.72, z1, largo=L, rz=0, tela="tela_blanca", base="teca", cojines=()); K.vestir_sofa(D, 0, yt + 0.72, z1, L)
    for i in ((-1, 1) if G_ else (0,)):
        s.mueble(D, K.mesa_centro, i * 1.5, yt + 2.15, z1, 1.5, 0.75, mat="teca", decor=False); K.conjunto(D, "yate_mariscos", i * 1.5, yt + 2.15, z1 + 0.372, var="AB"[i > 0])
    for sx in (-1, 1): s.mueble(D, K.sillon, sx * (2.75 if G_ else 1.55), yt + 3.15, z1, rz=PI + sx * 0.45, tela="tela_blanca", madera="teca", choca=(0.12, 0.12))
    D.piso(-ex0 + 0.35, ex0 - 0.35, yt + 1.2, yt + 3.7, z1 + 0.012, "tapete_fibra")
    if G_: s.mueble(D, K.mesa_redonda, 1.55, yt + 5.75, z1, r=0.72, sillas=5, giro=0.3, silla_mat="teca", choca=(0.25, 0.25))      # almuerzo a la sombra
    lb = 2.2 if G_ else 1.7; xb, yb = -(c1.w - 0.45 - lb / 2), c1.ya - 1.35
    s.mueble(D, K.barra_villa, xb, yb, z1, rz=PI, largo=lb, bancos=4 if G_ else 3, conj="villa_azotea_bar", frente_mat="teca", piedra="marmol", choca=(0.0, 0.42))
    s.mueble(D, _contrabarra, xb, c1.ya - 0.03, z1, rz=PI, largo=lb + 0.3)
    D.ancla("luz", 0, c1.ya - 2.6, z1 + 1.9, zona="terraza", tipo="indirecta"); K.focos(D, [(x, y) for x in (-2.6, -0.9, 0.9, 2.4) for y in (yt + 2.6, c1.ya - 1.2)], z2 - s.e - 0.004, d=0.11)
    # ── Terraza de la cubierta de arriba: comedor al aire libre y rincón de sofás ──
    yc = (sy1 + c2.ya) / 2 + 0.3 if not G_ else -13.2
    s.mueble(D, K.mesa_villa, 0.35 if not G_ else 0.0, yc if not G_ else -13.0, z2, largo=2.6 if not G_ else 3.6, ancho=1.05, sillas=3 if not G_ else 5, mat="teca", tela="tela_blanca", puesto="puesto_casual", centro="villa_terraza_centro", var=K.trio("ABC"), choca=(0.0, 0.30))
    y_s = M["losa2"].ya + 1.0; s.mueble(D, K.sofa, -0.6, y_s, z2, largo=2.6 if not G_ else 4.2, tela="tela_blanca", base="teca", cojines=(), corrido=not G_); K.vestir_sofa(D, -0.6, y_s, z2, 2.6 if not G_ else 4.2)
    s.mueble(D, K.mesa_centro, -0.6, y_s + 1.25, z2, 1.2, 0.65, mat="teca", decor=False); K.conjunto(D, "villa_azotea_mesa", -0.6, y_s + 1.25, z2 + 0.372, var=K.trio("BCA"))
    if G_:
        for sx in (-1, 1): s.mueble(D, K.sillon, -0.6 + sx * 1.3, y_s + 2.45, z2, rz=PI + sx * 0.4, tela="tela_blanca", madera="teca", choca=(0.12, 0.12))
    D.ancla("luz", 0, (y_s + c2.ya) / 2, z2 + 1.9, zona="terraza", tipo="indirecta")
    # ── Solárium: jacuzzi a proa, bar bajo el toldo y camastros a popa ──
    yj, r = M["jac"]; k0 = len(D._anclas); s.mueble(D, K.jacuzzi_villa, 0, yj, z3, r=r, faldon="teca", zg=0.0, alto=0.62, choca=None); n = 14
    for clase, _, _, d in D._anclas[k0:]:
        if clase == "asiento": d["tipo"] = "jacuzzi"             # dentro del agua sólo se mete el visitante
    s.hoja_c([((r + 0.40) * math.cos(2 * PI * i / n), yj + (r + 0.40) * math.sin(2 * PI * i / n)) for i in range(n + 1)], z3, z3 + 0.62); cubierta(C, lambda y: math.sqrt(max(0, (r + 0.42) ** 2 - (y - yj) ** 2)), [yj + (r + 0.42) * q for q in (-1, -0.8, -0.4, 0, 0.4, 0.8, 1)], z3 + 0.30, "teca")
    for sx in (-1, 1): K.conjunto(D, "villa_jacuzzi", sx * (r + 0.21), yj + 0.3, z3 + 0.62, rz=-sx * PI / 2, var=K.trio("ABC" if sx > 0 else "BCA"))
    t = M["toldo"]; lb = 2.4 if G_ else 1.9; yb = t.yc - 0.6
    s.mueble(D, K.barra_villa, 0.0 if G_ else 0.55, yb, z3, rz=PI, largo=lb, bancos=4 if G_ else 3, conj="villa_azotea_bar", frente_mat="teca", piedra="marmol", var=K.trio("BCA"), choca=(0.0, 0.42)); s.mueble(D, _contrabarra, 0.0 if G_ else 0.55, yb + 1.35, z3, rz=PI, largo=lb + 0.2, alto_=0.92)
    ns = 6 if G_ else 4; ys_ = M["losa3"].ya + 1.75; x0 = M["sol"][1] + 0.95
    for i in range(ns): x = x0 + 0.1 + i * 1.02; s.mueble(D, K.camastro, x, ys_, z3, rz=PI, toalla=True, choca=(0.05, 0.1)); K.conjunto(D, "camastro_toalla", x, ys_, z3 + 0.40, rz=PI) if i % 2 else None
    for i in range(0, ns - 1, 2): K.mesa_lateral(D, x0 + 0.61 + i * 1.02, ys_ + 0.75, z3, r=0.18, alto=0.42, mat="teca"); K.conjunto(D, "villa_mesita_sol", x0 + 0.61 + i * 1.02, ys_ + 0.75, z3 + 0.42, var="ABC"[(i // 2 + s.cual) % 3])
    s.mueble(D, _colchon, 0, yj + r + 1.75, z3, ancho=min(3.0, M["losa3"].ancho(yj + r + 2.4) * 1.5), fondo=1.7)
    if G_:                                                       # rincón de sofás bajo el toldo
        for sx in (-1, 1): s.mueble(D, K.sofa, sx * 2.75, t.ya + 2.2, z3, largo=2.2, rz=sx * PI / 2, tela="tela_blanca", base="teca", cojines=(), corrido=True); K.vestir_sofa(D, sx * 2.75, t.ya + 2.2, z3, 2.2, rz=sx * PI / 2)
        s.mueble(D, K.mesa_centro, 0, t.ya + 2.2, z3, 1.5, 0.75, mat="teca", decor=False); K.conjunto(D, "villa_azotea_mesa", 0, t.ya + 2.2, z3 + 0.372)
    # ── Proa: colchonetas, molinete, escotilla y cadena ──
    yp_ = c1.yf + 1.45; s.mueble(D, _colchon, 0, yp_, z1, ancho=2.7 if not G_ else 3.6, fondo=1.7, respaldo=True); yb = M["yb"]
    for lado in (1, -1): g = D.inicio(); D.cilindro(0, 0, 0, 0.34, 0.15, "acero", seg=12, r2=0.11); D.cilindro(0, 0, 0.34, 0.40, 0.17, "acero", seg=12); D.mueve_desde(g, (lado * 0.42, yb - 3.6, z1)); D.caja(lado * 0.42 - 0.035, lado * 0.42 + 0.035, yb - 3.4, yb - 1.9, z1 + 0.05, z1 + 0.11, "acero")
    s.C.caja(-0.65, 0.65, yb - 3.8, yb - 1.8, z1, z1 + 1.0, "teca", sin="z")
    D.bloque(-0.38, 0.38, yb - 5.3, yb - 4.55, z1, z1 + 0.10, "casco", r=0.02, sin="z"); D.piso(-0.30, 0.30, yb - 5.22, yb - 4.63, z1 + 0.103, "vidrio_oscuro")
    # ── Club de playa: lo que va sobre la plataforma ──
    xs = ex0 - 0.75
    for sx in (-1, 1): s.mueble(D, K.camastro, sx * (xs - 0.05), M["yt"] - 1.35, z0, rz=PI, toalla=True, choca=(0.05, 0.1)) if G_ else None
    for lado in (1, -1): D.cilindro(lado * (M["b"] - 0.55), M["yp"] + 0.35, z0, z0 + 0.9, 0.018, "acero", seg=6); D.cilindro(lado * (M["b"] - 1.0), M["yp"] + 0.35, z0, z0 + 0.9, 0.018, "acero", seg=6); tubo(D, [(lado * (M["b"] - 0.55), M["yp"] + 0.35, z0 + 0.9), (lado * (M["b"] - 1.0), M["yp"] + 0.35, z0 + 0.9)], 0.018, seg=6)
    for h in (0.35, 0.08, -0.2, -0.5): D.caja(M["b"] - 1.0, M["b"] - 0.55, M["yp"] - 0.12, M["yp"] + 0.0, h - 0.02, h, "teca")          # escalerilla de baño
    K.conjunto(D, "resort_salvavidas", -(ex1 + 0.045), M["yt"] - 0.9, z0 + 1.6, rz=PI / 2); K.conjunto(D, "resort_salvavidas", c1.w + 0.02, c1.ya + 3.0, z1 + 1.35, rz=-PI / 2)


def _contrabarra(P, x, y, z, rz=0.0, largo=2.0, alto_=0.92):
    """Mueble bajo detrás de la barra con hielera, tarja y dos tramos de botellas de verdad. El muro queda en −Y."""
    m = P.inicio(); h = largo / 2
    P.caja(-h, h, 0.0, 0.42, 0.08, alto_ - 0.04, "teca", sin="yz"); P.caja(-h + 0.03, h - 0.03, 0.03, 0.38, 0, 0.08, "negro", sin="zZ"); P.bloque(-h - 0.02, h + 0.02, 0.0, 0.45, alto_ - 0.04, alto_, "marmol", r=0.006, sin="y")
    K.frentes(P, -h + 0.01, h - 0.01, 0.4215, 0.10, alto_ - 0.06, 3, 1, mat="teca", tira="acero", parada=True)
    P.bloque(-h, h, 0.0, 0.03, alto_, alto_ + 0.42, "teca", r=0.004, sin="z"); K.frente(P, -h + 0.05, h - 0.05, 0.031, alto_ + 0.14, alto_ + 0.38, "luz_botellero")      # las botellas se leen a contraluz
    P.bloque(-h, h, 0.0, 0.30, alto_ + 0.42, alto_ + 0.445, "teca", r=0.005); P.bloque(-h, h, 0.28, 0.30, alto_ + 0.37, alto_ + 0.42, "teca", r=0.004, sin="Z")                                 # repisa que tapa esa luz por arriba: el cielo se queda oscuro (pruebas/luces.cjs)
    n = max(1, int(largo)); con = 1 if n >= 2 else 0; K.tarja_bar(P, h - 0.30, 0.034, alto_, fondo=0.26) if con else None      # la tarja, en el último tramo
    [K.conjunto(P, "repisa_botellas", -h + (i + 0.5) * largo / n, 0.10, alto_ + 0.001, var="ABCDEF"[(i * 2 + int(abs(x * 3 + z))) % 6]) for i in range(n - con)]
    P.mueve_desde(m, (x, y, z), rz)


def _colchon(P, x, y, z, ancho=2.8, fondo=1.7, respaldo=False):
    """Colchoneta corrida para tomar el sol, en módulos, sobre su base."""
    w, f = ancho, fondo; n = max(2, round(w / 0.95)); a = w / n
    P.bloque(x - w / 2 - 0.06, x + w / 2 + 0.06, y - f / 2 - 0.06, y + f / 2 + 0.06, z, z + 0.24, "casco", r=0.05, sin="z")
    for i in range(n):
        x0 = x - w / 2 + i * a; P.mullido(x0 + 0.008, x0 + a - 0.008, y - f / 2, y + f / 2, z + 0.23, z + 0.38, "tela_blanca", r=0.04, infla=0.012, n=(1, 2, 1), sin="z"); P.mullido(x0 + 0.10, x0 + a - 0.10, y - f / 2 + 0.06, y - f / 2 + 0.40, z + 0.38, z + 0.50, "tela_turquesa" if i % 2 else "tela_arena", r=0.05, infla=0.012, n=(1, 1, 1), sin="z")
        P.ancla("asiento", x0 + a / 2, y, z + 0.42, rz=0.0 if not respaldo else PI, tipo="camastro") if i in (0, n - 1) else None


# ── Adentro ───────────────────────────────────────────────────────────────────────────────────────────────────
def _entre(a, b): return (a + b) / 2


def cama(s, x, y, z, rz=0.0, k=1.0, zona="recamara", cabecera=3.0, banco=False, var="A", lados=(-1, 1)):
    """La cama king del kit, vestida; `k` la encoge entera (camarotes de huéspedes); `lados` = de cuál lleva buró (contra el casco no cabe)."""
    F = s.F; n = len(F._anclas); g = F.inicio()
    K.cama_king(F, 0, 0, 0, zona=zona, banco=banco, cabecera=cabecera, vestir=var, buros=var, acento="tela_turquesa", lados=lados)
    F.mueve_desde(g, (x, y, z), rz, escala=k)
    if k != 1.0:
        for clase, _, _, d in F._anclas[n:]:
            if clase == "conjunto": d["esc"] = round(d.get("esc", 1.0) * k, 3)
            if clase == "cajones":                             # el cajón se abre donde se dibujó: del mismo tamaño que el buró encogido, y con cosas que ahí quepan
                d["que"] = d["que"].replace("buro", "camarote"); m = lambda v: round(v * k, 4); d["fondo"] = round(d["fondo"] * k, 3); d["f"] = [[t, *(m(v) for v in q[:5]), q[5], [w if isinstance(w, str) else m(w) for w in q[6]]] for t, *q in d["f"]]
    c, q = math.cos(rz), math.sin(rz); L = lambda u, v: (x + k * (u * c - v * q), y + k * (u * q + v * c)); a, b = L(-1.06, -1.18), L(1.06, 1.10 if not banco else 1.68); s.C.caja(min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]), z, z + 1.0, "teca", sin="z")
    for u in lados: a, b = L(u * 1.09, -1.12), L(u * min(1.66, cabecera / 2 + 0.17), -0.62); s.C.caja(min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]), z, z + 1.3, "teca", sin="z")


def bano(s, x0, x1, y0, y1, z, alto, zona, eje="x", lado=1, doble=False, var="A", piso="marmol_piso", muros="marmol", volteado=False):
    """Baño completo en un rectángulo: el lavabo contra un muro largo, el sanitario enfrente y la regadera al fondo.
    eje = hacia dónde corre el cuarto; lado = +1 si la regadera va al final del eje (se entra por el otro extremo).
    volteado = lavabo y sanitario cambian de muro (para que el lavabo nunca quede detrás de la puerta)."""
    F = s.F; L, A = (x1 - x0, y1 - y0) if eje == "x" else (y1 - y0, x1 - x0); cx, cy = _entre(x0, x1), _entre(y0, y1)
    s.cuarto(x0, x1, y0, y1, z, alto, zona, piso=piso, cajillo=0.16, baja=0.06)
    g, n = F.inicio(), len(F._anclas)                          # se arma con el cuarto acostado: u de −L/2 (entrada) a L/2 (regadera), v de −A/2 a A/2
    u1, v1 = L / 2, A / 2; an = min(1.15, L * 0.35); K.regadera(F, u1 - 0.012, 0.0, 0, rz=PI / 2, ancho=A - 0.03, fondo=an, alto=min(2.14, alto - 0.06), muro=True, vestir=var)
    lt = max(0.9, min(L - an - 0.12, 2.0 if doble else 1.15)); ut = -u1 + 0.02 + lt / 2
    vuelta = F.inicio(); ut_, vw = ut, 1
    if volteado: ut, vw = -ut, -1
    if lt >= 1.55: K.tocador_doble(F, ut, -v1 + 0.012, 0, largo=lt, zona=zona, espejo_alto=0.86, sencillo=lt < 1.8, vestir=var)
    else: lavabo_uno(F, ut, -v1 + 0.012, 0, largo=lt, zona=zona, var=var)
    F.mueve_desde(vuelta, (0, 0, 0), PI if volteado else 0.0); ut = ut_
    K.wc(F, u1 - an - 0.55, vw * (v1 - 0.012), 0, rz=PI if vw > 0 else 0.0, vestir=var, alto=2.1)
    F.mueve_desde(g, (cx, cy, z), {("x", 1): 0.0, ("x", -1): PI, ("y", 1): PI / 2, ("y", -1): -PI / 2}[(eje, lado)])
    r = {("x", 1): lambda u, v: (cx + u, cy + v), ("x", -1): lambda u, v: (cx - u, cy - v), ("y", 1): lambda u, v: (cx - v, cy + u), ("y", -1): lambda u, v: (cx + v, cy - u)}[(eje, lado)]
    def caja(ua, ub, va, vb): a, b = r(ua, va), r(ub, vb); s.C.caja(min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]), z, z + 1.05, "teca", sin="z")
    caja(-u1, ut + lt / 2, -vw * v1, -vw * (v1 - 0.40)); caja(u1 - an - 0.74, u1 - an - 0.36, vw * (v1 - 0.38), vw * v1)


def lavabo_uno(P, x, y, z, largo=1.0, zona="bano", var="A", piedra="marmol"):
    """Lavabo sencillo de camarote: cubierta de piedra, cajón, ovalín y espejo con luz. El muro queda en −Y."""
    m = P.inicio(); h = largo / 2
    P.bloque(-h, h, 0.0, 0.46, 0.84, 0.88, piedra, r=0.006, sin="y"); P.caja(-h + 0.02, h - 0.02, 0.0, 0.43, 0.44, 0.84, "nogal", sin="yZ"); K.frente(P, -h + 0.02, h - 0.02, 0.4308, 0.637, 0.643, "negro"); P.piso(-h + 0.05, h - 0.05, 0.03, 0.40, 0.436, "luz_indirecta", abajo=True)
    for zz in (0.78, 0.58): K.jaladera(P, 0, 0.43, zz, largo=0.2)
    K.ovalin(P, 0.0, 0.27, 0.88, ancho=0.42, fondo=0.30, seg=22); K.conjunto(P, "lavabo_vestido", 0, 0.24, 0.88, var=var, esc=min(1.0, largo / 1.5))
    P.mueve_desde(m, (x, y, z), 0.0); K.espejo(P, x, y, z + 1.12, z + 1.96, largo - 0.12, rz=0.0, luz=True)


def camarote(s, x0, x1, y0, y1, z, alto, i, popa=True):
    """Camarote de huéspedes con baño. El pasillo queda del lado de la crujía; el ventanal del casco, del otro."""
    F, M = s.F, s.M; lado = 1 if x0 > 0 else -1; xi, xe = (x0, x1) if lado > 0 else (x1, x0); zona = f"camarote{i}"; var = "ABCD"[(i + s.cual) % 4]
    fb = 1.62 if not s.grande else 2.35; yb0, yb1 = (y0, y0 + fb) if not popa else (y1 - fb, y1); ym = yb1 if not popa else yb0; r0, r1 = (ym, y1) if not popa else (y0, ym)
    # recámara
    s.cuarto(x0, x1, r0, r1, z, alto, zona, piso="moqueta", dibujo=s.estilo); vy = s.vent[0 if y0 < _entre(M["maq"], s.tiro[2] - 1.1) - 0.1 else 1]
    a, b = max(vy[0], r0 + 0.12), min(vy[1], r1 - 0.12); za, zb = s.zv; f = K.izquierda if lado > 0 else K.derecha
    for ya, yb_, z_a, z_b in ((r0, r1, z, za), (r0, r1, zb, z + alto), (r0, a, za, zb), (b, r1, za, zb)): f(F, xe, ya, yb_, z_a, z_b, "lambrin" if z_b <= za else "interior")
    xh = lado * (s.ancho_casco(_entre(a, b), za) - 0.03)                                   # la ventana es honda: del mamparo al casco
    for (p0, p1, p2, p3) in (((xe, a, za), (xh, a, za), (xh, b, za), (xe, b, za)), ((xe, b, zb), (xh, b, zb), (xh, a, zb), (xe, a, zb)), ((xe, a, zb), (xh, a, zb), (xh, a, za), (xe, a, za)), ((xe, b, za), (xh, b, za), (xh, b, zb), (xe, b, zb))):
        hoja(F, [p0, p1, p2, p3], [(0, 1, 2, 3) if lado > 0 else (3, 2, 1, 0)], "nogal", suave=False)
    s.C.caja(min(xe, xe + lado * 0.05), max(xe, xe + lado * 0.05), r0, r1, z, z + alto, "teca", sin="zZ")
    # cama contra el mamparo del fondo, burós, tocador y espejo
    k = 0.80 if not s.grande else 0.92; giro = 0.0 if popa else PI; yc = (r0 + 0.05 + 1.19 * k) if popa else (r1 - 0.05 - 1.19 * k)
    an = 1.09 * k; xc = xe - lado * (0.12 + an) if not s.grande else xe - lado * (0.16 + 1.66 * k); cama(s, xc, yc, z + 0.012, rz=giro, k=k, zona=zona, cabecera=2.2 if not s.grande else 3.0, var=var, lados=(-1, 1) if s.grande else ((-lado if popa else lado),))
    yt = r1 if popa else r0; ys = -1 if popa else 1
    K.espejo(F, _entre(x0, x1) + lado * 0.15, yt + ys * 0.05, z + 0.62, z + 1.92, 0.62, rz=PI if popa else 0.0); K.apagador(F, xi + lado * 0.05, ym + (-1 if popa else 1) * 1.25, z, rz=-lado * PI / 2, zona=zona)
    K.focos(F, [(xi + lado * 0.6, _entre(r0, r1)), (xe - lado * 0.5, r0 + 0.5), (xe - lado * 0.5, r1 - 0.5)], z + alto - 0.012, d=0.10)
    if s.grande: s.mueble(F, K.sillon, xi + lado * 0.62, yc + (1.25 if popa else -1.25), z + 0.012, rz=(PI + lado * 0.5) if popa else -lado * 0.5, choca=(0.12, 0.12))
    # baño: se entra desde la recámara
    xp = xi + lado * 0.12; p0, p1 = sorted((xp, xp + lado * 0.92))
    s.muro("x", ym, x0, x1, z, alto, vanos=[(p0, p1, 2.04)], mat=("interior", "marmol") if popa else ("marmol", "interior"))
    h = 0.05; ba, bb = (ym + h, yb1) if popa else (yb0, ym - h); bano(s, x0, x1, ba, bb, z, alto, f"bano{i}", eje="x", lado=lado, var=var, volteado=(lado > 0) == popa)
    for ya, yb_, eje in ((ba, bb, "y"),): K.forro(F, ya, yb_, xe, z, z + alto, eje="y", cara=-lado, mat="marmol"); K.forro(F, ya, yb_, xi, z, z + alto, eje="y", cara=lado, mat="marmol")
    K.forro(F, x0, x1, yb1 if popa else yb0, z, z + alto, eje="x", cara=-1 if popa else 1, mat="marmol"); s.C.caja(min(xe, xe + lado * 0.05), max(xe, xe + lado * 0.05), ba, bb, z, z + alto, "teca", sin="zZ")
    # el mamparo del pasillo, con la puerta del camarote
    yq = (ym - 1.10, ym - 0.18) if popa else (ym + 0.18, ym + 1.10); s.muro("y", xi - lado * 0.05, y0, y1, z, alto, vanos=[(yq[0], yq[1], 2.04)], mat=("nogal", "nogal"))
    K.panel_num(F, xi - lado * 0.105, yq[0] - 0.12 if popa else yq[1] + 0.12, z, lado, i) if hasattr(K, "panel_num") else None


def nivel_bajo(s):
    """Club de playa a ras de agua, camarotes de huéspedes con su baño y, a proa, la tripulación."""
    M, F, B, D, C = s.M, s.piso(0), s.B, s.D, s.C; z = s.z0; alto = s.alto[0]; w = M["w0"]; yt = M["yt"]; tx0, tx1, ty0, ty1 = M["tiro"]; bx = s.boca
    # ── Club de playa (sus muros van en la base: se ve abierto desde el muelle) ──
    yb = M["playa"]; wb = min(w, s.ancho_casco(yt, z) - 0.25)
    B.piso(-wb, wb, yt - 0.06, yb, z + 0.012, "teca_cubierta"); B.piso(-wb, wb, yt, yb, z + 2.22, "plafon", abajo=True); K.atras(B, -wb, wb, yb, z, z + 2.22, "nogal"); K.derecha(B, -wb, yt, yb, z, z + 2.22, "lambrin"); K.izquierda(B, wb, yt, yb, z, z + 2.22, "lambrin")
    for lado in (1, -1): a, b = sorted((lado * bx, lado * wb)); K.frente(B, a, b, yt + 0.02, z, z + 2.22, "casco"); s.C.caja(a, lado * M["b"] if lado > 0 else b, yt - 0.02, yt + 0.06, z, z + 2.4, "teca", sin="zZ") if lado > 0 else s.C.caja(-M["b"], b, yt - 0.02, yt + 0.06, z, z + 2.4, "teca", sin="zZ")
    cubierta(C, lambda y: wb, [yt, yb], z, "teca")
    for x in (-wb, wb): s.hoja_c([(x, yt), (x, yb)], z, z + 2.3)
    s.hoja_c([(-wb, yb), (wb, yb)], z, z + 2.3)
    D.ancla("cuarto", 0, 0, z, zona="club", an=round(wb, 2), y0=round(yt - 0.1, 2), y1=round(yb, 2), alto=2.22); D.ancla("luz", 0, _entre(yt, yb), z + 1.7, zona="club", tipo="indirecta")
    K.focos(D, [(x, y) for x in (-wb * 0.6, 0, wb * 0.6) for y in (yt + 1.0, yb - 1.0)], z + 2.217, d=0.11)
    # Cajillos de luz pegados a los tres muros y el lavado que dejan en la madera: van en la base para que el club se vea encendido desde el muelle
    zz = z + 2.206; g = 0.16; B.piso(-wb + 0.01, -wb + g, yt + 0.1, yb - 0.02, zz, "luz_indirecta", abajo=True); B.piso(wb - g, wb - 0.01, yt + 0.1, yb - 0.02, zz, "luz_indirecta", abajo=True); B.piso(-wb + g, wb - g, yb - g, yb - 0.02, zz, "luz_indirecta", abajo=True)
    k = ((0, 0.02), (1, 0.02), (1, 0.98), (0, 0.98)); za = z + 0.55      # sin tocar la orilla de la imagen: ahí se repite y dibuja una raya
    B.quad((-wb, yb - 0.012, za), (wb, yb - 0.012, za), (wb, yb - 0.012, zz), (-wb, yb - 0.012, zz), "luz_degradada", uv=k); B.quad((-wb + 0.012, yt + 0.1, za), (-wb + 0.012, yb, za), (-wb + 0.012, yb, zz), (-wb + 0.012, yt + 0.1, zz), "luz_degradada", uv=k); B.quad((wb - 0.012, yb, za), (wb - 0.012, yt + 0.1, za), (wb - 0.012, yt + 0.1, zz), (wb - 0.012, yb, zz), "luz_degradada", uv=k)
    B.quad((-wb, yt - 0.6, z + 0.020), (wb, yt - 0.6, z + 0.020), (wb, yb, z + 0.020), (-wb, yb, z + 0.020), "luz_degradada", uv=k)      # y lo que cae en la teca
    for x0, x1, z0_, z1_ in ((-wb + 0.05, wb - 0.05, z + 2.10, z + 2.135), (-wb + 0.05, -wb + 0.085, z + 0.10, z + 2.10), (wb - 0.085, wb - 0.05, z + 0.10, z + 2.10)): K.atras(B, x0, x1, yb - 0.016, z0_, z1_, "luz_indirecta")      # marco de luz del muro del fondo
    n = 6 if s.grande else 4                                    # vigas de teca en el plafón
    for i in range(n): q = yt + 0.7 + i * (yb - yt - 1.2) / (n - 1); D.caja(-wb + g + 0.03, wb - g - 0.03, q - 0.045, q + 0.045, z + 2.15, z + 2.22, "teca", sin="Z")
    lb = 1.7 if not s.grande else 2.2; s.mueble(D, K.barra_villa, -wb + 0.35 + 0.95, _entre(yt, yb) - 0.1, z + 0.012, rz=-PI / 2, largo=lb, bancos=3, conj="villa_azotea_bar", frente_mat="teca", piedra="marmol", var=K.trio("CAB"), choca=(0.42, 0.0))
    if s.grande:                                                                      # sala al centro, de cara al mar
        D.piso(-1.7, 1.7, yt + 1.5, yt + 4.6, z + 0.018, "tapete_fibra"); s.mueble(D, K.mesa_centro, 0, yt + 3.1, z + 0.012, 1.4, 0.75, mat="teca", decor=False); K.conjunto(D, "villa_azotea_mesa", 0, yt + 3.1, z + 0.384, var="B")
        for sx, sy in ((-1.25, 2.45), (-1.25, 3.75), (1.25, 2.45), (1.25, 3.75)): s.mueble(D, K.sillon, sx, yt + sy, z + 0.012, rz=math.copysign(PI / 2, sx), tela="tela_blanca", madera="teca", choca=(0.12, 0.12))
    P = D; s.mueble(P, _contrabarra, -wb + 0.02, _entre(yt, yb) - 0.1, z + 0.012, rz=-PI / 2, largo=lb + 0.2)
    ysf = _entre(yt, yb) + (0.12 if not s.grande else -0.6); s.mueble(D, K.sofa, wb - 0.55, ysf, z + 0.012, largo=2.1, rz=PI / 2, tela="tela_blanca", base="teca", cojines=(), corrido=True); K.vestir_sofa(D, wb - 0.55, ysf, z + 0.012, 2.1, rz=PI / 2)
    s.mueble(D, K.mesa_lateral, wb - 1.35, _entre(yt, yb), z + 0.012, r=0.25, alto=0.42, mat="teca"); K.conjunto(D, "villa_mesita_sol", wb - 1.35, _entre(yt, yb), z + 0.434, var=K.trio("ABC"))
    K.conjunto(D, "resort_buceo", 0.75 if not s.grande else 1.4, yb - 0.02, z + 0.012, rz=PI, var="AB"[s.cual % 2]); K.conjunto(D, "villa_snorkel", -0.55 if not s.grande else -0.6, yb - 0.02, z + 0.012, rz=PI, var="AB"[(s.cual + 1) % 2]); s.C.caja(-1.0 if not s.grande else -1.2, 1.5 if not s.grande else 2.4, yb - 0.45, yb, z, z + 1.0, "teca", sin="z")
    K.conjunto(D, "villa_toallas", wb - 0.5, yb - 0.45, z + 0.012, rz=PI, var="A"); s.C.caja(wb - 0.85, wb, yb - 0.8, yb, z, z + 1.0, "teca", sin="z")
    K.conjunto(D, "yate_juguetes", wb - 0.55, yt + 0.62, z + 0.012, rz=0.0, var="AB"[s.cual % 2])
    if s.grande:                                               # camilla de masaje viendo al mar
        s.mueble(D, K.camilla, wb - 1.0, yt + 5.6, z + 0.012, rz=PI, choca=(0.02, 0.05)); K.conjunto(D, "resort_spa_piso", wb - 2.0, yt + 6.3, z + 0.012)
    # ── Pasillo y camarotes ──
    ym0, ym1 = M["maq"], ty0 - 1.10; md = _entre(ym0, ym1); pas = 0.52 if not s.grande else 0.62; h = 0.10
    s.cuarto(-pas, pas, ym0, ym1, z, alto, "pasillo", piso="moqueta", raso=False, focos=[(0, ym0 + 0.8 + i * (ym1 - ym0 - 1.2) / 4) for i in range(5)])
    K.frente(F, -pas - h, pas + h, ym0, z, z + alto, "nogal"); s.C.caja(-w, w, ym0 - 0.1, ym0, z, z + alto, "teca", sin="zZ"); K.espejo(F, 0, ym0, z + 0.5, z + 1.95, pas * 1.5, rz=0.0)
    K.conjunto(F, "yate_seguridad", -pas, md, z + 0.5, rz=-PI / 2); i = 0
    for lado in (1, -1):
        a, b = sorted((lado * (pas + h), lado * w)); g_ = 0.05
        camarote(s, a, b, ym0, md - g_, z, alto, i, popa=True); camarote(s, a, b, md + g_, ym1, z, alto, i + 1, popa=False); i += 2
        s.muro("x", md, a, b, z, alto, mat=(None, None)); s.muro("x", ym1 + 0.05, a - (0.1 if lado > 0 else 0), b + (0.1 if lado < 0 else 0), z, alto, mat=(None, "nogal"));
        K.frente(F, a, b, ym0, z, z + alto, "lambrin"); K.atras(F, a, b, ym1, z, z + alto, "lambrin")
    # ── Vestíbulo de los camarotes, al pie de la escalera (se ve desde arriba: va con las escaleras) ──
    F = s.piso(3)
    s.cuarto(-w, w, ym1 + 0.1, ty0, z, alto, "vestibulo", piso="duela", raso=False, focos=[(x, ym1 + 0.6) for x in (-w * 0.6, 0, w * 0.6)])
    F.piso(-pas, pas, ym1 - 0.005, ym1 + 0.105, z + 0.016, "nogal"); K.izquierda(F, pas, ym1, ym1 + 0.1, z, z + alto, "nogal"); K.derecha(F, -pas, ym1, ym1 + 0.1, z, z + alto, "nogal")      # el paso del pasillo al vestíbulo: umbral, jambas
    hoja(F, [(-pas, ym1, z + alto - 0.012), (-pas, ym1 + 0.1, z + alto - 0.012), (pas, ym1 + 0.1, z + alto - 0.012), (pas, ym1, z + alto - 0.012)], [(0, 1, 2, 3)], "plafon", suave=False)                                                                       # y cielo
    for lado in (1, -1): (K.izquierda if lado > 0 else K.derecha)(F, lado * w, ym1 + 0.1, ty0, z, z + alto, "nogal"); s.C.caja(min(lado * w, lado * (w + 0.05)), max(lado * w, lado * (w + 0.05)), ym1, ty0, z, z + alto, "teca", sin="zZ")
    s.mueble(F, K.consola, w - 0.02, _entre(ym1 + 0.1, ty0), z + 0.012, rz=PI / 2, largo=0.9); K.apagador(F, -pas - h + 0.02 - 0.3, ym1 + 0.10, z, rz=0.0, zona="vestibulo"); K.apagador(F, pas + 0.02, ym1 - 0.4, z, rz=PI / 2, zona="pasillo")
    # ── Escalera hacia arriba ──
    s.escalera(F, tx0, tx1, ty0, z, ty1, s.z1, mat="nogal", contra="madera_oscura", baranda=(1,), cierra=True); K.derecha(F, tx0 - 0.03, ty0, ty1 + 0.9, z, s.z1 + s.alto[1], "lambrin"); s.C.caja(-w, tx0 - 0.03, ty0, ty1, z, z + alto, "teca", sin="zZ")
    F = s.piso(0)
    # ── Tripulación: comedor y camarote de literas ──
    dv = tx1 + 0.10; cr = ty0 + (4.4 if not s.grande else 6.2); fin = cr + (3.4 if not s.grande else 4.4); wc_ = lambda y: min(w, s.ancho_casco(y, z) - 0.55); xe = wc_(cr); xf = wc_(fin)
    s.muro("x", ty0 + 0.05, tx1, w, z, alto, vanos=[(dv + 0.12, dv + 1.04, 2.04, 1)], mat=("nogal", "interior")); s.muro("y", dv - 0.02, ty0 + 0.1, cr, z, alto, mat=(None, "interior"))
    s.cuarto(dv + 0.03, xe, ty0 + 0.1, cr, z, alto, "tripulacion", piso="madera_clara", dibujo="listones", focos=[(x, y) for x in (0.0, xe - 0.8) for y in (ty0 + 1.2, cr - 1.0)]); K.izquierda(F, xe, ty0 + 0.1, cr, z, z + alto, "interior"); s.C.caja(xe, xe + 0.05, ty0, cr, z, z + alto, "teca", sin="zZ")
    s.muro("x", cr + 0.05, dv - 0.1, xe, z, alto, vanos=[(-0.46, 0.46, 2.04)], mat=("interior", "interior"))
    s.mueble(F, mesa_tripulacion, xe - 1.0, cr - 1.35, z + 0.012, largo=1.7, rz=0.0); s.mueble(F, cocineta, xe - 0.02, ty0 + 1.35, z + 0.012, rz=PI / 2, largo=2.0); K.apagador(F, dv + 1.3, ty0 + 0.10, z, rz=0.0, zona="tripulacion")
    s.mueble(F, casilleros, dv + 0.06, ty0 + 2.9, z + 0.012, rz=-PI / 2, n=4)
    # sala de descanso: friso de madera, sillón corrido frente a la tele, tapete, uniformes planchados y toallas del turno
    xt = _entre(0.52, xe) if not s.grande else 1.9; s.friso("x", ty0 + 0.10, dv + 1.12, xe, z, 1); s.friso("x", cr, dv + 0.05, -0.52, z, -1); s.friso("x", cr, 0.52, xe, z, -1); s.friso("y", xe, ty0 + 2.45, cr, z, -1); s.friso("y", dv + 0.03, ty0 + 0.1, ty0 + 2.0, z, 1)
    K.tv(F, xt, cr - 0.002, z + 0.16, rz=PI, ancho=1.05, consola=None); s.mueble(F, K.sofa, 0.62 if not s.grande else 1.1, ty0 + 0.62, z + 0.012, largo=1.75 if not s.grande else 2.4, rz=0.0, tela="tela_arena", base="madera_clara", cojines=("tela_turquesa", "tela_blanca"), fondo=0.86)
    K.tapete(F, -0.55, xe - 0.15, cr - 2.35, cr - 0.35, z + 0.012, mat="tapete_fibra")
    if s.grande:                                               # el insignia trae más gente: segunda mesa, lavandería y planta
        s.mueble(F, mesa_tripulacion, 0.35, cr - 2.75, z + 0.012, largo=1.7, rz=PI / 2); s.mueble(F, lavanderia, xe - 0.02, ty0 + 3.35, z + 0.012, rz=PI / 2); K.maceta(F, xe - 0.4, cr - 0.45, z + 0.012, r=0.19, alto=0.38, h=1.2, planta="D", mat="ceramica")
    cubierta(C, lambda y: w, [ym0 - 0.1, fin + 0.1], z, "teca")                       # lo que se pisa en toda la cubierta baja
    s.cuarto(-xf, xf, cr + 0.1, fin, z, alto, "literas", piso="moqueta", raso=False, focos=[(0, cr + 0.9), (0, fin - 0.8)]); s.muro("x", fin + 0.05, -xf, xf, z, alto, mat=("interior", None))
    for lado in (1, -1): (K.izquierda if lado > 0 else K.derecha)(F, lado * xf, cr + 0.1, fin, z, z + alto, "interior"); s.C.caja(min(lado * xf, lado * (xf + 0.05)), max(lado * xf, lado * (xf + 0.05)), cr, fin + 0.1, z, z + alto, "teca", sin="zZ"); s.mueble(F, litera, lado * (xf - 0.47), fin - 1.15, z + 0.012)
    if xe > xf + 0.05: K.frente(F, xf, xe, cr + 0.1, z, z + alto, "interior")
    K.frente(F, -xf, dv - 0.1, cr + 0.1, z, z + alto, "interior"); s.C.caja(-xf - 0.1, dv, cr, cr + 0.1, z, z + alto, "teca", sin="zZ"); K.apagador(F, 0.7, cr + 0.10, z, rz=0.0, zona="literas")
    s.mueble(F, K.consola, 0, fin - 0.02, z + 0.012, rz=PI, largo=min(1.2, 2 * xf - 2.0), flores=False); K.tapete(F, -0.45, 0.45, cr + 1.0, fin - 0.55, z + 0.012, mat="tapete_fibra"); s.friso("x", cr + 0.10, -xf, -0.52, z, 1); s.friso("x", cr + 0.10, 0.52, xf, z, 1); s.friso("x", fin, -xf, xf, z, -1); s.friso("y", xf, cr + 0.1, fin, z, -1); s.friso("y", -xf, cr + 0.1, fin, z, 1)


def mesa_tripulacion(P, x, y, z, largo=1.7, rz=0.0):
    m = P.inicio(); h = largo / 2; P.bloque(-h, h, -0.38, 0.38, 0.71, 0.745, "madera_clara", r=0.008); P.cilindro(0, 0, 0, 0.71, 0.05, "acero", seg=10); P.cilindro(0, 0, 0, 0.02, 0.3, "acero", seg=14)
    for q in (-1, 1):
        P.bloque(-h, h, q * 0.52, q * 0.92, 0.0, 0.36, "madera_clara", r=0.006, sin="z"); P.mullido(-h, h, q * 0.52, q * 0.92, 0.36, 0.46, "tela_turquesa", r=0.03, infla=0.008, n=(3, 1, 1), sin="z")
        for u in (-0.45, 0.45): P.ancla("asiento", u, q * 0.72, 0.46, rz=0.0 if q < 0 else PI, tipo="banco"); K.conjunto(P, "puesto_desayuno", u, q * 0.165, 0.7465, rz=0.0 if q < 0 else PI)
    P.mueve_desde(m, (x, y, z), rz)


def cocineta(P, x, y, z, rz=0.0, largo=2.0):
    """Cocina de la tripulación: torre de refrigerador y horno, parrilla, tarja con su llave, alacenas y salpicadero."""
    m = P.inicio(); h = largo / 2; q = h - 0.62                 # la torre va del lado +X; a la derecha de quien cocina
    P.caja(-h, q, 0, 0.56, 0.08, 0.86, "nogal", sin="yz"); P.caja(-h + 0.02, h - 0.02, 0, 0.5, 0, 0.08, "negro", sin="yzZ"); P.bloque(-h, q, 0, 0.60, 0.86, 0.90, "marmol", r=0.006, sin="y"); K.frentes(P, -h + 0.01, q - 0.01, 0.561, 0.10, 0.85, 3, 2, mat="nogal", tira="acero")
    P.caja(q, h, 0, 0.60, 0.08, 2.04, "acero_cepillado", sin="yz"); P.bloque(q + 0.012, h - 0.012, 0.60, 0.63, 0.10, 1.34, "acero_cepillado", r=0.006, sin="y"); P.bloque(q + 0.012, h - 0.012, 0.60, 0.63, 1.36, 1.98, "vidrio_oscuro", r=0.006, sin="y"); K.frente(P, q + 0.09, h - 0.09, 0.631, 1.46, 1.76, "luz_botellero"); K.jaladera(P, q + 0.09, 0.63, 0.98, largo=0.5, mat="acero", parada=True); K.jaladera(P, (q + h) / 2, 0.63, 1.88, largo=0.42, mat="acero")
    K.frente(P, -h, q, 0.006, 0.90, 1.42, "marmol"); P.caja(-h, q, 0, 0.33, 1.42, 2.02, "blanco_laca", sin="y"); K.frentes(P, -h + 0.01, q - 0.01, 0.331, 1.43, 2.01, 3, 1, mat="blanco_laca", tira="acero"); P.piso(-h + 0.05, q - 0.05, 0.05, 0.09, 1.418, "luz_indirecta", abajo=True)
    cp = -h + 0.36; P.bloque(cp - 0.28, cp + 0.28, 0.07, 0.53, 0.90, 0.911, "vidrio_oscuro", r=0.004, sin="z")
    for u in (-0.13, 0.13): P.cilindro(cp + u, 0.30, 0.911, 0.920, 0.07, "negro", seg=14)
    K.conjunto(P, "minibar_cafe", (cp + 0.30 + q) / 2 + 0.06, 0.28, 0.90, var="B"); P.mueve_desde(m, (x, y, z), rz)


def lavanderia(P, x, y, z, rz=0.0):
    """Lavadora y secadora apiladas en su nicho, con repisas de blancos doblados al lado."""
    m = P.inicio(); P.caja(-0.68, 0.68, 0, 0.62, 0.0, 2.04, "nogal", sin="yzY"); P.caja(-0.02, 0.02, 0.0, 0.62, 0.0, 2.04, "nogal", sin="yz"); K.frente(P, -0.68, 0.68, 0.02, 0.0, 2.04, "madera_clara")
    for k in range(2):
        z0 = 0.06 + k * 0.92; P.bloque(0.04, 0.66, 0.03, 0.60, z0, z0 + 0.88, "blanco_laca", r=0.012, sin="y"); g = P.inicio(); P.cilindro(0, 0, 0, 0.022, 0.205, "acero", seg=24); P.cilindro(0, 0, 0.022, 0.030, 0.165, "vidrio_oscuro", seg=24); P.mueve_desde(g, (0.35, 0.60, z0 + 0.40), 0, rx=-PI / 2); K.frente(P, 0.08, 0.62, 0.602, z0 + 0.74, z0 + 0.83, "vidrio_oscuro")
    for i, zz in enumerate((0.42, 0.86, 1.30, 1.72)):
        P.caja(-0.66, -0.02, 0.02, 0.58, zz - 0.025, zz, "nogal", sin="y")
        for u in (-0.50, -0.19): [P.mullido(u - 0.135, u + 0.135, 0.12, 0.50, zz + 0.004 + q * 0.062, zz + 0.066 + q * 0.062, ("tela_blanca", "sabana", "tela_turquesa")[(q + i) % 3], r=0.022, infla=0.006, n=(1, 1, 1)) for q in range(4 if i < 3 else 3)]
    P.mueve_desde(m, (x, y, z), rz)


def casilleros(P, x, y, z, rz=0.0, n=4):
    """Casilleros de la tripulación: puertas de madera con rejilla, número de latón y maletero arriba."""
    m = P.inicio(); w = n * 0.42; P.caja(-w / 2, w / 2, 0, 0.45, 0.0, 2.02, "nogal", sin="yz")
    for i in range(n):
        xa = -w / 2 + i * 0.42; P.bloque(xa + 0.005, xa + 0.415, 0.45, 0.468, 0.07, 1.66, "madera_clara", r=0.004, sin="y"); P.bloque(xa + 0.005, xa + 0.415, 0.45, 0.468, 1.675, 2.0, "madera_clara", r=0.004, sin="y"); K.jaladera(P, xa + 0.355, 0.468, 0.98, largo=0.18, mat="laton", parada=True); P.caja(xa + 0.17, xa + 0.25, 0.468, 0.472, 1.80, 1.85, "laton", sin="y")
        for k in range(4): P.caja(xa + 0.10, xa + 0.32, 0.468, 0.471, 1.42 + k * 0.045, 1.434 + k * 0.045, "negro", sin="y")
    P.mueve_desde(m, (x, y, z), rz)


def litera(P, x, y, z, rz=0.0):
    """Dos literas de tripulación tendidas: cajones abajo, respaldo de madera, cortina recogida, luz de lectura y repisa."""
    m = P.inicio(); a, L = 0.45, 1.05
    P.caja(-a, a, -L, L, 0.04, 0.27, "nogal", sin="zZ"); P.caja(-a, a, L - 0.02, L + 0.02, 0.0, 2.0, "nogal", sin="z"); P.caja(-a, a, -L - 0.02, -L + 0.015, 0.0, 2.0, "nogal", sin="z")
    for s_ in (-1, 1): (K.derecha if s_ > 0 else K.izquierda)(P, s_ * (a + 0.001), -0.004, 0.004, 0.05, 0.26, "negro"); [P.caja(*sorted((s_ * a, s_ * (a + 0.02))), q * 0.5 - 0.08, q * 0.5 + 0.08, 0.18, 0.195, "laton") for q in (-1, 1)]
    for zz in (0.36, 1.32):
        P.bloque(-a - 0.01, a + 0.01, -L + 0.02, L - 0.02, zz - 0.10, zz + 0.05, "madera_clara", r=0.010); P.mullido(-a + 0.03, a - 0.03, -L + 0.04, L - 0.04, zz + 0.04, zz + 0.17, "sabana", r=0.045, infla=0.008, n=(1, 3, 1), sin="z")
        P.mullido(-a + 0.018, a - 0.018, -L + 0.04, L * 0.30, zz + 0.06, zz + 0.192, "tela_turquesa", r=0.035, infla=0.010, n=(2, 4, 1), sin="z"); P.mullido(-a + 0.014, a - 0.014, L * 0.22, L * 0.42, zz + 0.07, zz + 0.200, "tela_blanca", r=0.03, infla=0.006, n=(2, 1, 1), sin="z"); P.mullido(-0.29, 0.29, L - 0.44, L - 0.08, zz + 0.15, zz + 0.28, "tela_blanca", r=0.045, infla=0.025, n=(3, 2, 1), sin="z")
        P.caja(-0.05, 0.05, L - 0.05, L - 0.02, zz + 0.53, zz + 0.60, "laton"); P.piso(-0.04, 0.04, L - 0.048, L - 0.022, zz + 0.529, "luz_foco", abajo=True); P.caja(-0.30, 0.30, L - 0.14, L - 0.02, zz + 0.40, zz + 0.415, "nogal")
        for s_ in (-1, 1): tubo(P, [(s_ * (a + 0.03), -L + 0.02, zz + 0.62), (s_ * (a + 0.03), L - 0.02, zz + 0.62)], 0.007, seg=5); K._onda(P, -L + 0.03, -L + 0.40, s_ * (a + 0.03), zz + 0.02, zz + 0.615, "y", "cortina", 5, 0.028)
    for h in (0.55, 0.80, 1.05, 1.30): P.caja(-0.2, 0.2, -L - 0.07, -L - 0.02, h, h + 0.03, "laton")
    P.mueve_desde(m, (x, y, z), rz)


def nivel_principal(s):
    """Salón, comedor puesto para la cena, cocina, escalera y camarote principal con vestidor y baño."""
    M, F, C, G_ = s.M, s.piso(1), s.C, s.grande; z, alto, per = s.z1, s.alto[1], M["casa1"]; zp = z + 0.012; w = per.w - 0.13; ya = per.ya + 0.12; sal, com, core, ba, fin = M["sal"], M["com"], M["core"], M["bano"], M["fin1"]; tx0, tx1, ty0, ty1 = M["tiro"]; hall = M["hall"]
    # ── Salón ──
    s.cuarto(-w, w, ya, com - 0.05, z, alto, "salon", piso="duela", raso=False)
    F.piso(-w, w, ya, com - 0.05, z + alto - 0.012, "plafon", abajo=True); cubierta(F, lambda y: w + 0.02, [ya, com - 0.05], z + alto - 0.09, "plafon", huecos=[(-w + 0.1, w - 0.1, ya + 0.1, com - 0.1)], abajo=True)
    for a, b in ((ya + 0.1, sal), (sal, com - 0.1)): s.charola(-w + 0.1, w - 0.1, a, b, z + alto, "salon", cajillo=0.55)
    K.focos(F, [(x, y) for x in (-w * 0.8, w * 0.8) for y in [ya + 0.8 + i * (com - ya - 1.6) / 5 for i in range(6)]], z + alto - 0.094, d=0.10); F.ancla("luz", 0, _entre(ya, sal), z + 1.5, zona="salon", tipo="indirecta"); F.ancla("luz", 0, _entre(sal, com), z + 1.45, zona="salon", tipo="colgante")
    for lado in (1, -1): s.costado(per, lado, ya, com - 0.05, z, alto, baja=0.09); s.cortinas(per, lado, ya, com - 0.05, z, alto, "salon", corta=(sal,), motor=lado)
    K.mando(F, w - 0.36, com - 0.05, z, rz=PI, zona="salon", de=("cortina",)); K.mando(F, w - 0.52, ya + 0.42, zp, rz=PI / 2, zona="salon", de=("cortina",), pie=True)      # una junto al comedor y otra al entrar de popa
    ys = _entre(ya, sal) + 0.45
    if not G_:
        s.mueble(F, K.sofa, w - 0.62, ys, zp, largo=3.3, rz=PI / 2, tela="lino", cojines=()); K.vestir_sofa(F, w - 0.62, ys, zp, 3.3, rz=PI / 2)
        for q in (-0.85, 0.85): s.mueble(F, K.sillon, -0.55, ys + q, zp, rz=-PI / 2 + q * 0.15, choca=(0.1, 0.1))
        s.mueble(F, K.mesa_centro, w - 1.95, ys, zp, 0.8, 1.45, decor=False); K.conjunto(F, "villa_sala_mesa", w - 1.95, ys, zp + 0.372, rz=PI / 2, var=K.trio("ABC")); K.tapete(F, -0.7, w - 0.35, ys - 1.75, ys + 1.75, zp)
        s.mueble(F, K.consola, -w + 0.02, ys, zp, rz=-PI / 2, largo=1.7, lampara=True, zona="salon"); K.lampara_pie(F, w - 0.42, ys - 2.05, zp, zona="salon", alto=1.62)
    else:
        for lado in (1, -1):
            s.mueble(F, K.sofa, lado * (w - 0.62), ys, zp, largo=3.6, rz=lado * PI / 2, tela="lino", cojines=()); K.vestir_sofa(F, lado * (w - 0.62), ys, zp, 3.6, rz=lado * PI / 2, var="ABC"[(s.letra + (lado < 0)) % 3])
            s.mueble(F, K.mesa_centro, lado * (w - 2.0), ys, zp, 0.8, 1.5, decor=False); K.conjunto(F, "villa_sala_mesa", lado * (w - 2.0), ys, zp + 0.372, rz=PI / 2, var="ABC"[(lado > 0) + s.letra % 2]); K.tapete(F, *sorted((lado * 1.05, lado * (w - 0.35))), ys - 1.95, ys + 1.95, zp)
            for q in (-1.0, 1.0): s.mueble(F, K.sillon, lado * 1.25, ys + q, zp, rz=-lado * PI / 2 + lado * q * 0.15, tela="tela_arena", choca=(0.1, 0.1))
            K.lampara_pie(F, lado * (w - 0.42), ys - 2.2, zp, zona="salon", alto=1.65)
        s.mueble(F, K.piano, -w + 1.35, ya + 1.55, zp, rz=-PI / 2 + 0.35, choca=(0.15, 0.15))
    # celosías de listones: separan el salón del comedor sin cerrar la vista
    for lado in (1, -1): a, b = sorted((lado * (w - 0.98), lado * (w - 0.12))); K.celosia(F, a, b, sal, z + 0.02, z + alto - 0.1, paso=0.085, mat="nogal"); s.C.caja(a, b, sal - 0.05, sal + 0.05, z, z + alto, "teca", sin="zZ")
    # ── Comedor puesto para la cena ──
    L = 2.9 if not G_ else 4.3; n = 4 if not G_ else 6; yc = min(_entre(sal, com) - 0.10, com - 1.30 - L / 2)      # entre la cabecera y la vitrina se pasa y se abren sus puertas
    s.mueble(F, K.mesa_villa, 0, yc, zp, largo=L, ancho=1.12, rz=PI / 2, sillas=n, mat="nogal", tela="lino", puesto="yate_puesto", centro="yate_centro", var=K.trio("ABC"), vars_puesto=["BDCA"[s.cual]], mantel="tela_turquesa", choca=(0.33, 0.02)); K.tapete(F, -1.55, 1.55, yc - L / 2 - 0.35, yc + L / 2 + 0.35, zp, mat="tapete_fibra")
    for i in range(3): K.lampara_villa(F, 0, yc + (i - 1) * L * 0.3, z + alto - 0.01, cuelga=0.78, r=0.17, mat="laton", zona="salon", ancla=False)
    if G_: K.conjunto(F, "yate_centro", 0, yc + 1.35, zp + 0.7435, rz=PI / 2, var="B"); K.conjunto(F, "servicio_junto_mesa", 1.5, yc + 2.1, zp)
    else: K.conjunto(F, "servicio_junto_mesa", -1.45, yc + 1.55, zp)
    # mamparo de proa del comedor: paso a la escalera, vitrina con cristalería y puerta de la cocina
    gd = (w - 1.68, w - 0.72); s.muro("x", com, -w, w, z, alto, vanos=[(tx0 + 0.02, hall - 0.06, 2.14), (gd[0], gd[1], 2.08)], mat=("nogal", "interior"))
    xv = _entre(hall, gd[0]); s.mueble(F, K.vitrina, xv, com - 0.05, zp, rz=PI, ancho=1.6, alto=2.06); K.apagador(F, hall + 0.12, com - 0.05, z, rz=PI, zona="salon")
    # ── Escalera y paso ──
    F = s.piso(3)
    s.cuarto(tx0, hall - 0.05, com + 0.05, core - 0.05, z, alto, "escalera", piso=None, raso=False)
    s.F.piso(tx1, hall - 0.05, com + 0.05, core - 0.05, zp, "duela"); F.piso(tx0, tx1, com + 0.05, ty0 + 0.35, zp, "duela"); F.piso(tx0, tx1, ty1, core - 0.05, zp, "duela")
    s.escalera(F, tx0, tx1, ty0, z, ty1, s.z2, mat="nogal", contra="madera_oscura", baranda=(1,), cierra=False)
    s.muro("y", tx0 - 0.03, com, core, z, alto, mat=(None, None)); K.derecha(F, tx0 - 0.03, com, core, z, z + alto, "lambrin"); s.muro("y", hall, com, core, z, alto, mat=("nogal", "interior"), pie=True)
    K.focos(F, [(_entre(tx1, hall), y) for y in (com + 0.7, _entre(com, core), core - 0.6)], z + alto - 0.012, d=0.10); K.apagador(F, hall - 0.05, core - 0.55, z, rz=PI / 2, zona="escalera")
    F = s.piso(1)
    # ── Cocina ──
    x0, x1, y0, y1 = hall + 0.05, w, com + 0.05, core - 0.05; s.cuarto(x0, x1, y0, y1, z, alto, "cocina", piso="marmol_piso", focos=[(x, y) for x in (x0 + 0.6, _entre(x0, x1), x1 - 0.6) for y in (y0 + 0.7, y1 - 0.7)], cajillo=0.2, baja=0.06)
    s.costado(per, 1, y0, y1, z, alto, bajo="interior", sill=1.02, dintel=1.75); cocina_yate(s, x0, x1, y0, y1, zp, alto); K.apagador(F, gd[0] - 0.18, y0, z, rz=0.0, zona="cocina")
    # ── Camarote principal ──
    pv = (tx1 + 0.03, hall - 0.09); pv = (min(pv[0], pv[1] - 0.92), pv[1]) if pv[1] - pv[0] < 0.92 else pv; s.muro("x", core, -w, w, z, alto, vanos=[(pv[0], pv[1], 2.08, 1)], mat=("nogal", "interior"))
    s.costado(per, 1, core + 0.05, ba - 0.05, z, alto, bajo="marmol", sill=1.20, dintel=1.95); xb = pv[1] + 0.32
    s.cuarto(-w, xb - 0.05, core + 0.05, ba, z, alto, "vestidor", piso="moqueta", cajillo=0.2, baja=0.06); s.costado(per, -1, core + 0.05, ba, z, alto, vano=False, bajo="nogal")
    s.mueble(F, K.closet_abierto, -w + 0.01, _entre(core, ba), zp, rz=-PI / 2, tramos=2 if not G_ else 3, vars_="BCA", alto=2.12, fondo=0.56)
    py = (core + 0.62, core + 1.56); s.muro("y", xb, core + 0.05, ba, z, alto, vanos=[(py[0], py[1], 2.06)], mat=("nogal", "marmol")); bano(s, xb + 0.05, w - 0.01, core + 0.05, ba - 0.05, z, alto, "bano", eje="x", lado=1, doble=True, var="ABCD"[s.cual])
    K.frente(F, xb + 0.05, w, core + 0.051, z, z + alto, "marmol"); K.atras(F, xb + 0.05, w, ba - 0.051, z, z + alto, "marmol")
    s.muro("x", ba, xb - 0.05, w, z, alto, mat=(None, "nogal"))
    K.izquierda(F, xb - 0.05, ba - 0.01, ba + 0.05, z, z + alto, "nogal"); K.frente(F, -w, xb - 0.05, ba + 0.001, z + alto - 0.24, z + alto, "interior")      # remates del paso al vestidor
    s.cuarto(-w, w, ba, fin, z, alto, "recamara", piso="moqueta", per=per, raso="charola", baja=0.09)
    for lado in (1, -1): s.costado(per, lado, ba + (0.05 if lado > 0 else 0), fin, z, alto, baja=0.09); s.cortinas(per, lado, ba + 0.05, fin, z, alto, "recamara", motor=lado)
    q = per.con(-0.60); qs = q.ys(ba + 0.5, fin - 0.45, paso=1.2)          # cenefa tejida: dos hilos que siguen la curva del cuarto
    for d, g in ((0.0, 0.07), (0.11, 0.02)):
        for lado in (1, -1): banda(F, [(lado * (q.ancho(y) - d - g), y, zp + 0.003) for y in qs], [(lado * (q.ancho(y) - d), y, zp + 0.003) for y in qs], "tapete_fibra", adentro=lado > 0, suave=False)
        F.piso(-q.ancho(qs[-1]) + d, q.ancho(qs[-1]) - d, qs[-1] - d - g, qs[-1] - d, zp + 0.003, "tapete_fibra")
    xc = _entre(xb, w) - 0.2; cama(s, xc, ba + 0.05 + 1.19, zp, k=1.0, zona="recamara", cabecera=3.2, banco=True, var="ABCD"[s.cual]); K.tapete(F, xc - 1.7, xc + 1.7, ba + 1.3, ba + 3.2, zp)
    K.mando(F, xb - 0.05, ba - 0.52, z, rz=PI / 2, zona="recamara", de=("cortina",)); K.mando(F, xc + 1.42, ba + 1.5, zp, rz=PI / 2, zona="recamara", de=("cortina",), pie=True)      # al llegar del vestidor y a un paso de la cama
    K.focos(F, [(x, y) for x in (-w * 0.45, 0, w * 0.45) for y in (ba + 0.36, fin - 0.36)], z + alto - 0.094, d=0.10); K.apagador(F, xb - 0.05, ba - 0.3, z, rz=PI / 2, zona="recamara"); F.ancla("luz", xc, ba + 2.6, z + 1.5, zona="recamara", tipo="indirecta")
    xs = -per.ancho(fin - 1.2) + 1.0; s.mueble(F, K.sillon, xs, fin - 1.15, zp, rz=-0.9, tela="tela_arena", choca=(0.1, 0.1)); s.mueble(F, K.mesa_lateral, xs + 0.72, fin - 0.6, zp, r=0.22, alto=0.5); K.conjunto(F, "mesita", xs + 0.72, fin - 0.6, zp + 0.5, var="ABCD"[(s.cual + 1) % 4])
    if G_:
        # salita a proa: dos sillones, mesa puesta, tapete y una palma junto al ventanal
        ysa = fin - 2.55; K.tapete(F, -1.55, 2.95, ysa - 1.25, ysa + 1.05, zp); s.mueble(F, K.mesa_centro, 0.75, ysa - 0.05, zp, 1.25, 0.7, decor=False); K.conjunto(F, "villa_sala_mesa", 0.75, ysa - 0.05, zp + 0.372, var="B")
        for sx in (-1, 1): s.mueble(F, K.sillon, 0.75 + sx * 1.55, ysa, zp, rz=sx * PI / 2, tela="tela_arena", choca=(0.12, 0.12))
        K.maceta(F, -2.95, ba + 4.15, zp, r=0.24, alto=0.46, h=1.15, planta="C", mat="ceramica"); s.C.caja(-3.17, -2.73, ba + 3.93, ba + 4.37, z, z + 1.05, "teca", sin="z")
        s.escritorio(F, -w + 0.75, ba + 2.3, zp, -PI / 2, 1.5, zona="recamara", vestir="ABCD"[s.cual], comoda=True); s.mueble(F, K.sofa, 0.9, fin - 0.75, zp, largo=2.4, rz=PI, tela="lino", cojines=(), corrido=True); K.vestir_sofa(F, 0.9, fin - 0.75, zp, 2.4, rz=PI)
    proa(s, per, fin, z, alto, tiro=1.35)


def proa(s, per, y, z, alto, tiro, repisa=0.62, mat="nogal"):
    """Repisa bajo el parabrisas: cierra el cuarto por delante hasta el cristal inclinado."""
    F = s.F; w = per.ancho(y) - 0.13; q = per.con(-0.14, 0, 0, -0.16); ys = [y] + [v for v in q.ys(y, None, n=9) if v > y + 0.02]
    K.atras(F, -w, w, y, z, z + repisa, mat); cubierta(F, lambda v: q.ancho(v) if v > y else w, ys, z + repisa, "marmol"); K.atras(F, -w, w, y - 0.012, z + repisa - 0.05, z + repisa, "laton"); s.hoja_c([(-w, y), (w, y)], z, z + alto)
    ch = per.con(-0.2, 0, -0.35 * tiro, -tiro); yy = [v for v in per.ys(y - 1.0, None, n=9)]; cubierta(F, lambda v: ch.ancho(v), [y - 0.02] + [v for v in ch.ys(y, None, n=9) if v > y], z + alto - 0.012, "plafon", abajo=True) if ch.yf > y else None


def cocina_yate(s, x0, x1, y0, y1, z, alto):
    """Cocina profesional de acero: torre de refrigeración y horno, línea caliente bajo la ventana e isla con el pase servido."""
    F = s.F; L = y1 - y0
    def linea(P):
        h = L / 2 - 0.02; t = 0.86                              # vista desde el pasillo: el muro (la ventana) queda en −Y
        P.caja(-h, -h + t, 0, 0.62, 0.08, 2.08, "acero_cepillado", sin="yz"); P.caja(-h + 0.02, h - 0.02, 0, 0.55, 0, 0.08, "negro", sin="yzZ")
        for a, b, za, zb in ((-h + 0.01, -h + t / 2 - 0.003, 0.10, 1.40), (-h + t / 2 + 0.003, -h + t - 0.01, 0.10, 1.40)): P.bloque(a, b, 0.62, 0.65, za, zb, "acero_cepillado", r=0.006, sin="y")
        for u in (-1, 1): K.jaladera(P, -h + t / 2 + u * 0.05, 0.65, 0.95, largo=0.6, mat="acero", parada=True)
        P.bloque(-h + 0.01, -h + t - 0.01, 0.62, 0.65, 1.42, 2.06, "vidrio_oscuro", r=0.006, sin="y"); K.frente(P, -h + 0.10, -h + t - 0.10, 0.6512, 1.52, 1.84, "luz_botellero"); K.jaladera(P, -h + t / 2, 0.65, 1.94, largo=0.6, mat="acero")
        P.caja(-h + t, h, 0, 0.60, 0.08, 0.88, "nogal", sin="yzx"); K.frentes(P, -h + t + 0.01, h - 0.01, 0.601, 0.10, 0.86, max(4, round((2 * h - t) / 0.6)), 2, tira="acero"); P.bloque(-h + t, h, 0, 0.635, 0.88, 0.92, "acero_cepillado", r=0.006, sin="yx")
        cp = -h + t + 0.85; ct = h - 0.75; P.bloque(cp - 0.45, cp + 0.45, 0.07, 0.56, 0.92, 0.932, "vidrio_oscuro", r=0.004, sin="z")
        for qx, qy, r in ((-0.30, 0.20, 0.07), (-0.30, 0.42, 0.055), (0.0, 0.30, 0.09), (0.30, 0.20, 0.055), (0.30, 0.42, 0.07)): P.cilindro(cp + qx, qy, 0.932, 0.942, r * 0.55, "negro", seg=10); [P.caja(cp + qx - r * 1.3, cp + qx + r * 1.3, qy - 0.006, qy + 0.006, 0.944, 0.954, "negro", rz=k * PI / 2 + PI / 4, sin="xX") for k in (0, 1)]
        K.tarja_bar(P, ct, 0.012, 0.92, ancho=0.62, fondo=0.38)
        K.conjunto(P, "villa_cocina_fuegos", cp, 0.012, 0.92, var=K.trio("ABC")); K.conjunto(P, "villa_cocina_tarja", ct, 0.012, 0.92, var="D")
        if ct - cp > 1.7: K.conjunto(P, "villa_cocina_prep", _entre(cp, ct) + 0.05, 0.012, 0.92, var=K.trio("ABC"))
    def pon(P, x, y, z_, rz): m = P.inicio(); linea(P); P.mueve_desde(m, (x, y, z_), rz)
    s.mueble(F, pon, x1 - 0.01, _entre(y0, y1), z, PI / 2)
    li = min(2.6, L - 1.9) if not s.grande else 2.7; ai = 0.86 if not s.grande else 1.0; xi = (x1 - 0.65 + x0) / 2 - 0.05 + (0 if not s.grande else 0.1)
    def isla(P, x, y, z_, rz):
        m = P.inicio(); a = li / 2; b = ai / 2; K.sombra(P, -a, a, -b, b)
        P.bloque(-a, a, -b, b, 0.88, 0.93, "marmol", r=0.008); P.caja(-a + 0.05, a - 0.05, -b + 0.04, b - 0.04, 0.08, 0.88, "nogal", sin="zZ"); P.caja(-a + 0.08, a - 0.08, -b + 0.09, b - 0.09, 0, 0.08, "negro", sin="zZ"); K.frentes(P, -a + 0.05, a - 0.05, b - 0.038, 0.10, 0.87, 3, 2, tira="acero"); K.frente(P, -a + 0.05, a - 0.05, b - 0.036, 0.845, 0.865, "luz_cortesia")
        K.conjunto(P, "cocina_pase", -0.45, 0, 0.93, var=K.trio("ABC")); K.conjunto(P, "villa_cocina_isla", li / 2 - 0.62, 0, 0.93, var=K.trio("ABC"), esc=0.85); P.mueve_desde(m, (x, y, z_), rz)
    s.mueble(F, isla, xi, _entre(y0, y1) + 0.1, z, PI / 2)
    # contramuro: repisas abiertas con la vajilla a la vista
    def repisas(P, x, y, z_, rz):
        m = P.inicio(); a = min(1.5, L / 2 - 0.5)
        for zz in (1.35, 1.75): P.bloque(-a, a, 0.0, 0.27, zz - 0.03, zz, "nogal", r=0.005, sin="y"); P.piso(-a + 0.05, a - 0.05, 0.04, 0.08, zz - 0.031, "luz_indirecta", abajo=True); [K.conjunto(P, "villa_cocina_repisa", (q - 0.5) * a, 0.012, zz, var="ABCD"[(q + int(zz * 10)) % 4]) for q in range(2)]
        P.mueve_desde(m, (x, y, z_), rz)
    s.mueble(F, repisas, x0 + 0.005, _entre(y0, y1), z, -PI / 2, choca=None)


def nivel_alto(s):
    """Salón mirador con bar, camarote del capitán y puente de mando."""
    M, F, C, G_ = s.M, s.piso(2), s.C, s.grande; z, alto, per = s.z2, s.alto[2], M["casa2"]; zp = z + 0.012; w = per.w - 0.13; ya = per.ya + 0.12; com, fin = M["com"], M["fin2"]; tx0, tx1, ty0, ty1 = M["tiro"]; hall = M["hall"]; core = ty1 + 0.95
    # El tiro llega más afuera que esta caseta en el yate chico: el mamparo lo sigue
    s.cuarto(-w, w, ya, com - 0.05, z, alto, "mirador", piso="duela", raso=False); cubierta(F, lambda y: w + 0.02, [ya, com - 0.05], z + alto - 0.09, "plafon", huecos=[(-w + 0.1, w - 0.1, ya + 0.1, com - 0.1)], abajo=True); s.charola(-w + 0.1, w - 0.1, ya + 0.1, com - 0.1, z + alto, "mirador", cajillo=0.5); F.ancla("luz", 0, _entre(ya, com), z + 1.5, zona="mirador", tipo="indirecta")
    K.focos(F, [(x, y) for x in (-w * 0.82, w * 0.82) for y in (ya + 0.9, _entre(ya, com), com - 0.8)], z + alto - 0.094, d=0.10)
    for lado in (1, -1): s.costado(per, lado, ya, com - 0.05, z, alto, baja=0.09); s.cortinas(per, lado, ya, com - 0.05, z, alto, "mirador", motor=lado)
    K.mando(F, w - 0.32, com - 0.05, z, rz=PI, zona="mirador", de=("cortina",)); K.mando(F, w - 0.46, ya + 0.38, zp, rz=PI / 2, zona="mirador", de=("cortina",), pie=True)
    gx = w - 1.45 if not G_ else w - 1.8; s.muro("x", com, -w, w, z, alto, vanos=[(hall - 1.0 if not G_ else hall - 1.12, hall - 0.06, 2.10)], mat=("nogal", "interior"))
    s.mueble(F, K.vitrina, gx, com - 0.05, zp, rz=PI, ancho=1.7, alto=2.06); s.mueble(F, K.barra_villa, gx, com - 1.70, zp, rz=PI, largo=2.0 if not G_ else 2.6, bancos=3 if not G_ else 4, conj="villa_bar", piedra="marmol_verde", var=K.trio("ABC"), choca=(0.0, 0.42)); K.apagador(F, hall + 0.10, com - 0.05, z, rz=PI, zona="mirador")
    ys = ya + 2.45 if not G_ else ya + 3.0; Ls = 2.8 if not G_ else 3.4; s.mueble(F, K.sofa, -w + 0.62, ys, zp, largo=Ls, rz=-PI / 2, tela="tela_arena", cojines=()); K.vestir_sofa(F, -w + 0.62, ys, zp, Ls, rz=-PI / 2)
    s.mueble(F, K.mesa_centro, -w + 1.95, ys, zp, 0.75, 1.3, decor=False); K.conjunto(F, "villa_sala_mesa", -w + 1.95, ys, zp + 0.372, rz=PI / 2, var=K.trio("BCA")); K.tapete(F, -w + 0.3, -w + 3.0 if not G_ else -w + 3.6, ys - 1.6, ys + 1.6, zp)
    if G_:
        for q in (-0.8, 0.8): s.mueble(F, K.sillon, -w + 3.25, ys + q, zp, rz=PI / 2, tela="tela_arena", choca=(0.1, 0.1))
        s.mueble(F, K.mesa_juegos, w - 1.55, ya + 1.9, zp, rz=0.0, choca=(0.35, 0.35))
    # ── Paso y camarote del capitán ──
    xi = hall if not G_ else hall
    F = s.piso(3); s.cuarto(tx0, xi - 0.05, com + 0.05, core, z, alto, "escalera_alta", piso=None, raso=False); F.piso(tx1, xi - 0.05, com + 0.05, core, zp, "duela"); F.piso(tx0, tx1, ty1, core, zp, "duela"); F.piso(tx0, tx1, com + 0.05, ty0 + 0.35, zp, "duela")
    s.muro("y", tx0 - 0.03, com, core, z, alto, mat=(None, "nogal"), pie=False); s.baranda([(tx1 + 0.02, ty0 + 0.35), (tx1 + 0.02, ty1)], z, P=F); s.baranda([(tx0, ty0 + 0.35), (tx1 + 0.02, ty0 + 0.35)], z, P=F)
    K.focos(F, [(_entre(tx1, xi), com + 0.8), (_entre(tx1, xi), core - 0.6)], z + alto - 0.012, d=0.10)
    dp = (com + 0.55, com + 1.47); s.muro("y", xi, com, core, z, alto, vanos=[(dp[0], dp[1], 2.06, 1)], mat=("nogal", "interior")); F = s.piso(2); s.cuarto(xi + 0.05, w, com + 0.05, core - 0.05, z, alto, "capitan", piso="moqueta", cajillo=0.2, baja=0.075, dibujo="listones"); s.costado(per, 1, com + 0.05, core - 0.05, z, alto, sill=0.95)
    k = 0.72; cama(s, w - 0.14 - 1.09 * k if not G_ else w - 1.3, core - 0.10 - 1.19 * k, zp, rz=PI, k=k if not G_ else 0.8, zona="capitan", cabecera=2.2, var="D", lados=(1,) if not G_ else (-1, 1)); s.escritorio(F, _entre(xi, w) + 0.35, com + 0.06, zp, 0.0, 1.3, zona="capitan", vestir="C", comoda=True); K.apagador(F, xi + 0.05, dp[1] + 0.15, z, rz=-PI / 2, zona="capitan")
    # ── Puente de mando ──
    pp = (xi - 1.0 if not G_ else xi - 1.12, xi - 0.06); s.muro("x", core, -w, w, z, alto, vanos=[(pp[0], pp[1], 2.10)], mat=("nogal", "nogal")); s.cuarto(-w, w, core + 0.05, fin, z, alto, "puente", piso="duela", per=per, raso=False)
    s.plafon(-per.ancho(fin) + 0.75, per.ancho(fin) - 0.75, core + 0.55, fin - 0.95, z + alto - 0.011, "listones" if s.estilo in ("listones", "gala") else s.estilo, eje="x")
    for lado in (1, -1): s.costado(per, lado, core + 0.05, fin, z, alto, bajo="nogal", sill=0.80)
    puente(s, per, fin, z, alto, core)


def puente(s, per, fin, z, alto, core):
    """Consola corrida con pantallas de navegación, timón, mandos de máquinas, dos sillones de piloto y mesa de cartas."""
    F, G_ = s.F, s.grande; zp = z + 0.012; w = per.ancho(fin) - 0.16; L = min(w - 0.15, 2.0 if not G_ else 2.7); y = fin - 0.62
    def consola(P):
        P.caja(-L, L, y, fin - 0.02, z, z + 0.74, "laca_negra", sin="zY"); P.bloque(-L - 0.03, L + 0.03, y - 0.05, y + 0.34, z + 0.74, z + 0.78, "nogal", r=0.008)
        hoja(P, [(-L, y + 0.22, z + 0.78), (L, y + 0.22, z + 0.78), (L, y + 0.50, z + 1.12), (-L, y + 0.50, z + 1.12)], [(0, 1, 2, 3)], "laca_negra", suave=False); P.caja(-L, L, y + 0.50, fin - 0.02, z + 0.74, z + 1.12, "laca_negra", sin="yz")
        n = 5 if not G_ else 7
        for i in range(n):                                     # pantallas: carta, radar, cámaras, máquinas
            xa, xb = -L + 0.05 + i * (2 * L - 0.1) / n + 0.02, -L + 0.05 + (i + 1) * (2 * L - 0.1) / n - 0.02; f = lambda t: (y + 0.22 + 0.28 * t - 0.005, z + 0.78 + 0.34 * t + 0.004); (y0, za), (y1, zb) = f(0.10), f(0.92)
            P.quad((xa, y0, za), (xb, y0, za), (xb, y1, zb), (xa, y1, zb), "pantalla_puente", uv=[((i % 4) / 4, 0), ((i % 4 + 1) / 4, 0), ((i % 4 + 1) / 4, 1), ((i % 4) / 4, 1)])
        for sx, lz in ((0.0, 0.0),):                           # timón de aro y su bocina
            g = P.inicio(); n2 = 24; tubo(P, [(0.19 * math.cos(2 * PI * i / n2), 0.0, 0.19 * math.sin(2 * PI * i / n2)) for i in range(n2 + 1)], 0.015, mat="cuero_negro", seg=6)
            for q in range(3): a = q * 2 * PI / 3 + PI / 2; tubo(P, [(0, 0.015, 0), (0.18 * math.cos(a), 0, 0.18 * math.sin(a))], 0.010, mat="acero", seg=5)
            P.cilindro(0, 0.0, -0.03, 0.03, 0.035, "acero", seg=10); P.mueve_desde(g, (sx, y - 0.10, z + 0.86), 0, rx=G(-18))
        for sx in (-0.42, -0.34): P.caja(sx - 0.018, sx + 0.018, y + 0.10, y + 0.16, z + 0.78, z + 0.90, "acero"); bola(P, sx, y + 0.12, z + 0.91, 0.024, "negro", sub=1)
        P.cilindro(0.42, y + 0.10, z + 0.78, z + 0.90, 0.06, "laton", seg=14, r2=0.05); bola(P, 0.42, y + 0.10, z + 0.90, 0.055, "vidrio_oscuro", sub=2)        # compás
    s.mueble(F, consola); K.conjunto(F, "yate_puente", 0, y - 0.04, z + 0.781, var="AB"[s.cual % 2])
    proa(s, per, fin, z, alto, tiro=1.55, repisa=1.12, mat="laca_negra")
    for sx in (-0.75, 0.75): s.mueble(F, sillon_piloto, sx if not G_ else sx * 1.25, y - 0.78, zp, choca=(0.1, 0.1))
    ax = w - 0.9 if not G_ else 2.6; s.mueble(F, mesa_cartas, -(per.w - 0.13) + 0.02 if G_ else per.w - 0.14, core + (0.80 if not G_ else 1.4), zp, rz=-PI / 2 if G_ else PI / 2, largo=1.2 if not G_ else 1.7)
    F.ancla("luz", 0, y - 0.9, z + 1.9, zona="puente", tipo="indirecta"); K.focos(F, [(x, y - 0.8) for x in (-1.1, 0, 1.1)], z + alto - 0.012, d=0.09); K.apagador(F, 0.35, core + 0.05, z, rz=0.0, zona="puente"); s.y_timon = y - 0.42
    if G_: s.mueble(F, K.sofa, 2.0, core + 0.62, zp, largo=2.2, rz=0.0, tela="cuero_negro", cojines=(), corrido=True)


def sillon_piloto(P, x, y, z, rz=0.0):
    m = P.inicio(); P.cilindro(0, 0, 0, 0.03, 0.24, "acero", seg=16); P.cilindro(0, 0, 0.03, 0.50, 0.045, "acero", seg=10); P.caja(-0.14, 0.14, 0.20, 0.36, 0.20, 0.225, "acero")
    P.mullido(-0.27, 0.27, -0.26, 0.27, 0.50, 0.63, "cuero_negro", r=0.045, infla=0.015, n=(2, 2, 1)); P.mullido(-0.25, 0.25, -0.36, -0.22, 0.60, 1.18, "cuero_negro", r=0.05, infla=0.02, n=(2, 1, 3), rx=G(8), pivote=(0, -0.28, 0.62)); P.mullido(-0.14, 0.14, -0.43, -0.33, 1.20, 1.38, "cuero_negro", r=0.04, infla=0.01, n=(1, 1, 1), rx=G(8), pivote=(0, -0.3, 1.2))
    for q in (-1, 1): P.bloque(q * 0.31 - 0.035, q * 0.31 + 0.035, -0.20, 0.16, 0.74, 0.79, "cuero_negro", r=0.015); P.caja(q * 0.31 - 0.012, q * 0.31 + 0.012, -0.12, -0.09, 0.56, 0.74, "acero")
    P.ancla("asiento", 0, 0, 0.63, rz=0, tipo="banco"); P.mueve_desde(m, (x, y, z), rz)


def mesa_cartas(P, x, y, z, rz=0.0, largo=1.4):
    m = P.inicio(); h = largo / 2; P.caja(-h, h, 0, 0.62, 0.06, 0.84, "nogal", sin="yz"); P.bloque(-h - 0.02, h + 0.02, 0, 0.66, 0.84, 0.88, "nogal", r=0.006, sin="y"); K.frentes(P, -h + 0.02, h - 0.02, 0.621, 0.08, 0.82, 2, 5); K.conjunto(P, "resort_nautico_mesa", 0, 0.33, 0.88, esc=0.85); P.mueve_desde(m, (x, y, z), rz)


def tripulacion(s):
    """Dónde trabaja cada quien. `postura` es lo que sostiene un rato y `hace`, sus gestos (gente/gestos.js); `clave` = también sale en celulares.
    Los uniformes y los nombres salen del censo (personas.py, zona «yates»); aquí nadie se inventa: sólo se le dice a cada quien su lugar."""
    M, G_ = s.M, s.grande; z0, z1, z2, z3 = M["z"]; c1, c2 = M["casa1"], M["casa2"]; w = c1.w - 0.13; ba, core, com, sal, hall, tx1 = M["bano"], M["core"], M["com"], M["sal"], M["hall"], M["tiro"][1]
    def va(x, y, z, rz, oficio, postura="", hace="", clave=False): s.D.ancla("puesto", round(x, 2), round(y, 2), round(z, 3), rz=G(rz), oficio=oficio, postura=postura, hace=hace, clave=clave)
    va(-1.05, M["yp"] - M["muelle"] - 0.95, 1.25, 180, "sobrecargo", "manos_atras charola", "reverencia pase_usted saluda asiente_poco", True)                      # recibe al pie de la pasarela
    va(0, s.y_timon, z2 + 0.012, 0, "capit", "manos_cintura", "binoculares:8 radio toma_nota:7 senala_alla mira_alrededor", True)
    lb = 2.2 if G_ else 1.7; va(-(c1.w - 0.45 - lb / 2) + 0.35, c1.ya - 0.80, z1, 180, "bartender", "", "coctelera seca_copa:9 sirve limpia_barra:6 coctelera saluda", True)
    L = 4.3 if G_ else 2.9; va(0.0, (sal + com) / 2 - 0.10 - L / 2 - 0.46, z1 + 0.012, 0, "meser", "", "pone_mesa:7 pone_mesa:6 se_inclina sirve mira_alrededor")          # termina de poner la cena
    x0, x1 = hall + 0.05, w; xi = (x1 - 0.65 + x0) / 2 - 0.05 + (0.1 if G_ else 0); va((xi + (0.5 if G_ else 0.43) + x1 - 0.65) / 2 - 0.16, (com + core) / 2 + 0.25, z1 + 0.012, 90, "chef", "", "corta:8 prueba corta:7 huele_rico beso_chef toma_nota:6")
    xb = min(hall - 0.09, 99) + 0.32; xc = _entre(xb, w) - 0.2; va(xc - 1.09 - 0.42, ba + 1.75, z1 + 0.012, -90, "camarista", "", "tiende:8 tiende:7 se_sacude_ropa lleva_toallas:9 tiende:8")
    y = c1.yf + 2.9; va(-(s.ancho_casco(y, s.regala(y)) - 0.62), y, z1, 90, "mariner", "", "pule:9 pule:8 se_tapa_sol pule:9 senala_alla")                                    # pule la tapa de teca de la proa
    va(0.55 if not G_ else 2.35, M["yt"] + 1.0, z0 + 0.012, 180, "instructor", "manos_cintura brazos_cruzados", "explica saluda asi_de_grande olas pulgar_arriba")
    xm, ym, lm = (0.0, -13.0, 3.6) if G_ else (0.35, (M["sube"][1] + c2.ya) / 2 + 0.3, 2.6); va(xm + lm / 2 + 0.55, ym, z2, 90, "meser", "charola", "sirve pone_mesa:6 reverencia mira_alrededor")
    if G_:
        va(0.4, M["toldo"].yc - 0.6 + 0.62, z3, 180, "bartender", "", "seca_copa:9 coctelera sirve limpia_barra:6 coctelera")
        va(2.6, M["yp"] - M["muelle"] - 1.4, 1.25, 0, "mariner", "", "jala_cabo:9 radio jala_cabo:8 pulgar_arriba se_seca_frente")                                      # cobra el cabo de popa


# ── Los cuatro yates ──────────────────────────────────────────────────────────────────────────────────────────
#            medidas  casco            letra (decoración)  materiales que cambian
FLOTA = {
    "yate": (M41, "casco", 0, {"nogal": "madera_clara", "laton": "acero", "bronce": "acero", "marmol_verde": "marmol", "capitone": "lino", "madera_oscura": "madera_clara"}),
    "yate_b": (M41, "casco_perla", 1, {"tela_turquesa": "tela_coral", "marmol_verde": "marmol", "bronce": "laton", "capitone": "lino"}),
    "yate_c": (M41, "casco_grafito", 2, {"nogal": "madera_oscura", "tela_turquesa": "tela_coral", "marmol_verde": "piedra_oscura", "marmol": "piedra_oscura", "laton": "bronce", "lino": "tela_arena", "capitone": "tela_arena", "duela": "madera_oscura"}),
    "yate_insignia": (M58, "casco_azul", 0, {"tela_turquesa": "tela_marina", "bronce": "laton", "capitone": "lino"}),
}


def _astillero(nombre):
    def f():
        M, casco, letra, cambia = FLOTA[nombre]; s = Nave(nombre, M, casco, letra, cambia, grande=nombre == "yate_insignia"); s.cual = list(FLOTA).index(nombre); s.estilo = ("listones", "casetones", "cuero", "gala")[s.cual]
        s.hace_casco(); obra(s); amarre(s); cubiertas(s); nivel_bajo(s); nivel_principal(s); nivel_alto(s); tripulacion(s)
        return s.cierra()
    f.__name__ = nombre
    return f


MODELOS = {n: _astillero(n) for n in FLOTA}
BISEL = {}
