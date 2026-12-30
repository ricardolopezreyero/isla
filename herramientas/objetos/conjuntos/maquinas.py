# RLR · Isla La Encantada — Ricardo López Reyero
# Conjuntos de la familia MÁQUINAS: dibuja, zona por zona, la red de servicios de cada edificio (herramientas/estudio/servicios_redes.py):
# las máquinas en su lugar y cada línea de punta a punta, con codos redondos, soportes hasta la losa, abrazaderas al muro, pases sellados,
# válvulas y su letrero con la flecha hacia donde corre. Aquí no se decide dónde va nada: para mover una máquina se cambia su red.
# Conjunto `red_<modelo>_<zona>`; variante A = como se diseñó, B = la villa en espejo (la máquina se refleja, sus letreros no).
#   python3 herramientas/objetos/fabrica_objetos.py --familia maquinas
import math

import numpy as np

import lib
from familias.maquinas import ATLAS, IMP, INOX, GRAFITO, GRIS, NEGRO, brida
from lib import Obra, conjunto
from servicios import LINEAS, gira, todas

_RLR = "Ricardo López Reyero"
Z = np.array([0.0, 0.0, 1.0])
REGISTRO = dict(fria="agua", caliente="agua", caliente_ret="agua", helada="helada", helada_ret="helada", alberca_suc="agua", alberca_ret="agua", mar="agua", salmuera="drenaje", tratada="riego",
                drenaje="drenaje", pluvial="pluvial", incendio="incendio", fuerza="fuerza", alimentador="fuerza", datos="datos", diesel="drenaje", condensado="drenaje")


# ── Máquina reflejada ──────────────────────────────────────────────────────────────────────────────────────────────────
def _espejo(id_):
    """El objeto visto en un espejo (x → −x), pero con sus impresos derechos: cada etiqueta se voltea sobre sí misma."""
    k = ("espejo", id_)
    if k in lib._cache:
        return lib._cache[k]
    o, e = lib.construye(id_), Obra(id_)
    S = np.diag([-1.0, 1.0, 1.0, 1.0])
    for mat, (P, N, UV, C, I) in o.arreglos().items():
        if mat == IMP:
            UV = UV.copy()
            padre = np.arange(len(P))

            def raiz(a):
                while padre[a] != a:
                    padre[a] = padre[padre[a]]; a = padre[a]
                return a
            for a, b, c in I:
                ra = raiz(a); padre[raiz(b)] = ra; padre[raiz(c)] = ra
            R = np.array([raiz(i) for i in range(len(P))])
            for g in np.unique(R):
                q = R == g; UV[q, 0] = UV[q, 0].min() + UV[q, 0].max() - UV[q, 0]
        e._crudo(mat, P, N, UV, C, I, S)
    e.puestos = [(a, S @ M @ S, t) for a, M, t in o.puestos]
    e.usados = dict(o.usados)
    lib._cache[k] = e
    return e


def _pon(c, id_, x, y, z, rz, espejo, s=1.0):
    if not espejo:
        c.pon(id_, x, y, z, rz, s=s)
        return
    antes, lib._cache[(id_, False)] = lib.construye(id_), _espejo(id_)
    try:
        c.pon(id_, x, y, z, rz, s=s)
    finally:
        lib._cache[(id_, False)] = antes


# ── Tubos ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
def _codos(pts, radio, n):
    """Redondea las esquinas de una poligonal con arcos de `n` tramos."""
    P = [np.asarray(p, float) for p in pts]
    sal = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = b - a, c - b
        lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        r = min(radio, lu * 0.48, lv * 0.48)
        p0, p1 = b - u / lu * r, b + v / lv * r
        for i in range(n + 1):
            t = i / n
            sal.append((1 - t) ** 2 * p0 + 2 * t * (1 - t) * b + t * t * p1)
    sal.append(P[-1])
    lim = [sal[0]]
    for p in sal[1:]:
        if np.linalg.norm(p - lim[-1]) > 1e-4: lim.append(p)
    return lim


def _marco(o, p, t, arriba=Z):
    """Marco con +X a lo largo de `t`, +Z hacia `arriba` y origen en p."""
    t = np.asarray(t, float); t = t / np.linalg.norm(t)
    u = np.asarray(arriba, float); u = u - t * u.dot(t)
    if np.linalg.norm(u) < 1e-6: u = np.array([0.0, 1.0, 0.0]) - t * t[1]
    u /= np.linalg.norm(u)
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = t, np.cross(u, t), u, p
    return M


class _en:
    """`with _en(o, M)`: dibuja dentro de un marco dado como matriz."""
    def __init__(self, o, M): self.o, self.M = o, M
    def __enter__(self): self.o._pila.append(self.o._pila[-1] @ self.M); return self.o
    def __exit__(self, *a): self.o._pila.pop()


def _letrero(o, tipo, p, t, r, ojo):
    """Etiqueta que abraza el tubo por el lado de quien lo mira, con la flecha en el sentido de la corriente."""
    t = np.asarray(t) / np.linalg.norm(t)
    if abs(t[2]) > 0.9:
        n = np.array([ojo[0] - p[0], ojo[1] - p[1], 0.0])
        n = n / max(np.linalg.norm(n), 1e-9)
        n = np.array([np.sign(n[0]), 0, 0]) if abs(n[0]) > abs(n[1]) else np.array([0, np.sign(n[1]), 0])
        der = Z                                                       # se lee de abajo hacia arriba
    else:
        n = np.cross(t, Z)
        if n.dot(np.asarray(ojo) - p) < 0: n = -n
        n = n / np.linalg.norm(n)
        baja = -0.45 if p[2] > ojo[2] + 0.4 else 0.35                  # si va alto, se asoma hacia abajo
        n = n + Z * baja; n = n - t * n.dot(t); n = n / np.linalg.norm(n)
        der = np.cross(Z, np.cross(t, Z)) * (1 if np.cross(t, Z).dot(n) > 0 else -1)
        der = der / np.linalg.norm(der)
    largo = max(0.22, min(0.62, r * 9)); alto = largo * 0.13
    arr = np.cross(n, der)
    ang = min(1.25, alto / (r + 0.002) / 2)
    u0, v0, u1, v1 = ATLAS.uv(("tubo_" if der.dot(t) > 0 else "tuboi_") + tipo)
    P, UV, T, k = [], [], [], 4
    for i in range(k + 1):
        a = -ang + 2 * ang * i / k
        q = p + (r + 0.0025) * (math.cos(a) * n + math.sin(a) * arr)
        for s in (-1, 1):
            P.append(q + der * s * largo / 2); UV.append((u0 if s < 0 else u1, v1 + (v0 - v1) * i / k))
    for i in range(k):
        a = 2 * i; T += [(a, a + 1, a + 3), (a, a + 3, a + 2)]
    o.malla(P, T, IMP, None, 180, UV)


POSTES = []                                                        # patas ya puestas en este conjunto: [x, y, piso, hasta dónde llega]


def _junto(p, t, a, b, r, R):
    """Si ya hay una pata a un brazo de distancia, el apoyo se corre a lo largo del tubo hasta quedar frente a ella."""
    mejor, dist = p, 0.75
    for x, y, z, h in POSTES:
        v = np.array([x - p[0], y - p[1], 0.0]); s = float(v @ t); lado = np.linalg.norm(v - t * s)
        if h >= p[2] - r and z < p[2] and r + 0.03 < lado < 0.55 and abs(s) < dist and 0.12 < float((p + t * s - a) @ t) < np.linalg.norm(b - a) - 0.12: mejor, dist = p + t * s, abs(s)
    return mejor


def _soporte(o, p, t, r, R):
    """Pata con zapata y abrazadera desde el piso de abajo, o varilla colgada del techo si ése queda más cerca."""
    dentro = lambda c: c[0] <= p[0] <= c[1] and c[2] <= p[1] <= c[3]
    pisos = R.pisos
    if any(x0 < p[0] < x1 and y0 < p[1] < y1 for x0, x1, y0, y1 in R.libres): return True
    arriba = [c[4] - p[2] for c in R.techos if dentro(c) and c[4] > p[2]]
    abajo = [p[2] - c[4] for c in pisos if dentro(c) and c[4] < p[2]]
    if arriba and min(arriba) < 2.2 and min(arriba) < min(abajo or [9]):
        h = min(arriba)
        with o.en(p[0], p[1], p[2], rz=math.degrees(math.atan2(t[1], t[0]))):
            o.tubo([(0, 0, r), (0, 0, h)], 0.005, "satinado", 4, GRIS, tapas=False)
            o.tubo([(0, math.cos(a) * (r + 0.005), math.sin(a) * (r + 0.005)) for a in [math.pi * k / 4 for k in range(8)]], 0.005, "satinado", 3, GRIS, cerrado=True)
        return True
    abajo = [z for x0, x1, y0, y1, z in pisos if x0 <= p[0] <= x1 and y0 <= p[1] <= y1 and z < p[2] - r]
    if not abajo: return False
    z = max(abajo); h = p[2] - r - z
    if h > 3.6: return False
    if h < 0.03: return True
    ang = math.degrees(math.atan2(t[1], t[0]))
    if h > 0.7:
        for x, y, z0, z1 in POSTES:                                    # se cuelga de la pata de junto con una ménsula
            dx, dy = x - p[0], y - p[1]; d = math.hypot(dx, dy)
            if z1 >= p[2] - r and abs(z0 - z) < 0.05 and r + 0.03 < d < 0.55 and abs(dx * t[0] + dy * t[1]) < 0.06:
                with o.en(p[0], p[1], p[2] - r - 0.026, rz=math.degrees(math.atan2(dy, dx))):
                    with o.en(d / 2 - 0.02): o.caja(d + 0.04, 0.026, 0.026, "satinado", GRIS)
                with o.en(p[0], p[1], p[2] - r, rz=ang): o.tubo([(0, math.cos(a) * (r + 0.004), r - math.sin(a) * (r + 0.004)) for a in [math.pi * k / 4 for k in range(4, 9)]], 0.0045, "satinado", 3, GRIS, tapas=False)
                return True
        POSTES.append((p[0], p[1], z, p[2] - r))
    with o.en(p[0], p[1], z, rz=ang):
        w = max(0.030, r * 0.9)
        if h > 0.25:
            o.caja(0.11, max(0.11, w * 2.2), 0.008, "satinado", GRAFITO)
            o.caja(0.034, 0.034, h - 0.012, "satinado", GRIS)
            with o.en(0, 0, h - 0.014): o.caja(0.044, w * 2.4, 0.014, "satinado", GRIS)
        else:
            o.caja(0.09, max(0.09, w * 2.4), h * 0.45, "mate", NEGRO)
            with o.en(0, 0, h * 0.45): o.caja(0.05, max(0.06, w * 2.0), h * 0.55, "satinado", GRIS)
        with o.en(0, 0, h):
            o.tubo([(0, math.cos(a) * (r + 0.004), r - math.sin(a) * (r + 0.004)) for a in [math.pi * k / 4 for k in range(4, 9)]], 0.0045, "satinado", 3, GRIS, tapas=False)
    return True


def _abrazadera(o, p, r, muro):
    with o.en(p[0], p[1], p[2] - 0.012): o.cilindro(r + 0.005, 0.024, "satinado", 8, GRIS, fondo=True)
    if muro:
        a = math.degrees(math.atan2(muro[1], muro[0]))
        with o.en(p[0], p[1], p[2] - 0.010, rz=a):
            with o.en(r + 0.03): o.caja(0.07, 0.030, 0.020, "satinado", GRIS)


def _ducto(o, l, q, pts, R):
    """Ducto de lámina: redondo si sólo trae diámetro, rectangular si trae ancho y alto; con bridas cada metro y codos a inglete."""
    d = l["d"] or q["d"]
    if not l["w"]:
        o.tubo(_codos(pts, d * 0.9, 4), d / 2, INOX, 16, None, suave=40)
        for a, b in zip(pts, pts[1:]):
            a, b = np.array(a), np.array(b); L = np.linalg.norm(b - a)
            for k in range(1, int(L / 0.9) + 1):
                p = a + (b - a) * k * 0.9 / L
                with _en(o, _marco(o, p, b - a)):
                    with o.en(-0.012, ry=90): o.cilindro(d / 2 + 0.010, 0.024, "satinado", 16, GRIS, fondo=True)
        return
    w, h = l["w"], l["h"]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        a, b = np.array(a), np.array(b); t = b - a; L = np.linalg.norm(t); t = t / L
        a2 = a - t * ((h if abs(t[2]) < 0.9 else w) / 2 if i else 0)
        L2 = np.linalg.norm(b - a2)
        with _en(o, _marco(o, a2, t)):
            with o.en(L2 / 2, 0, -h / 2): o.caja(L2, w, h, INOX, r=0.004)
            for k in range(1 if i else 0, int(L2 / 1.1) + 1):
                with o.en(min(k * 1.1 + 0.02, L2 - 0.02), 0, -h / 2 - 0.018): o.caja(0.035, w + 0.036, h + 0.036, "satinado", GRIS)
        if abs(t[2]) < 0.5:
            for k in range(int(L / 2.0) + 1):
                p = a + t * min(L - 0.15, 0.5 + 2.0 * k)
                _soporte(o, p, t, h / 2, R)
    if l["letra"]:
        a, b = max(zip(pts, pts[1:]), key=lambda s: math.dist(*s)); a, b = np.array(a), np.array(b); t = (b - a) / np.linalg.norm(b - a)
        if abs(t[2]) < 0.5:
            for s in (-1, 1):
                n = np.cross(t, Z) * s; der = np.cross(Z, n); p = (a + b) / 2 + n * (w / 2 + 0.002)
                u0, v0, u1, v1 = ATLAS.uv(("tubo_" if der.dot(t) > 0 else "tuboi_") + l["tipo"])
                P = [p - der * 0.35 - Z * 0.045, p + der * 0.35 - Z * 0.045, p + der * 0.35 + Z * 0.045, p - der * 0.35 + Z * 0.045]
                o.malla(P, [(0, 1, 2), (0, 2, 3)], IMP, None, 180, [(u0, v1), (u1, v1), (u1, v0), (u0, v0)])


def _linea(o, l, R, ojo):
    q = LINEAS[l["tipo"]]
    pts = [np.array(p, float) for p in l["pts"]]
    if q.get("ducto"):
        return _ducto(o, l, q, pts, R)
    d = l["d"] or q["d"]; r = d / 2 + (0.016 if q.get("aislado") else 0.0)
    seg = 12 if r > 0.06 else 9 if r > 0.028 else 6
    mat, col = (INOX, None) if q.get("aislado") or not q["c"].startswith("#") else ("satinado", q["c"])
    cam = _codos(pts, max(d * 1.6, 0.05), 3 if r > 0.028 else 2)
    o.tubo(cam, r, mat, seg, col, tapas=False)
    if q.get("par"):                                                   # refrigerante: junto al tubo forrado va el delgado, de cobre
        c2 = [p.copy() for p in cam]
        for i, p in enumerate(c2):                                     # la línea delgada corre pegada, por el lado de arriba o de afuera
            t = c2[min(i + 1, len(c2) - 1)] - c2[max(i - 1, 0)]; t /= np.linalg.norm(t)
            u = Z - t * t[2]
            c2[i] = cam[i] + (u / np.linalg.norm(u) if np.linalg.norm(u) > 0.35 else np.array([0.7071, 0.7071, 0]) * 1.0) * (r + 0.009)
        o.tubo(c2, 0.008, "cobre", 5, tapas=False)
    acum = 0.0; largo = sum(np.linalg.norm(b - a) for a, b in zip(pts, pts[1:]))
    marcas = sorted(l["valvulas"], key=lambda v: v[1])
    sig = min(1.1, largo * 0.5)
    for a, b in zip(pts, pts[1:]):
        L = np.linalg.norm(b - a); t = (b - a) / L
        # soportes y abrazaderas
        paso = q["paso"]
        if L > 0.55:
            n = max(1, round(L / paso))
            for k in range(n):
                p = a + (b - a) * (k + 0.5) / n
                if abs(t[2]) < 0.5: _soporte(o, _junto(p, t, a, b, r, R), t, r, R)
                elif L > 1.0: _abrazadera(o, p, r, l["muro"])
        if abs(t[2]) > 0.9:                                            # donde cruza una losa, su pase sellado
            for x0, x1, y0, y1, z in R.pisos:
                if x0 < a[0] < x1 and y0 < a[1] < y1 and min(a[2], b[2]) + 0.05 < z < max(a[2], b[2]) - 0.05:
                    o.pon("maq_pase_losa", a[0], a[1], z, s=max(0.5, min(1.7, r / 0.06)))
        # válvulas e instrumentos
        while marcas and marcas[0][1] * largo <= acum + L + 1e-6:
            ob, f = marcas.pop(0)
            p = a + t * min(max(f * largo - acum, 0.10), L - 0.10)
            alto = dict(maq_valvula_bola=0.035, maq_valvula_compuerta=0.10).get(ob, 0.085)
            M = _marco(o, p, t, Z if abs(t[2]) < 0.9 else np.array([ojo[0] - p[0], ojo[1] - p[1], 0.0]) if abs(ojo[0] - p[0]) + abs(ojo[1] - p[1]) > 0.01 else np.array([0, 1.0, 0]))
            if abs(t[2]) > 0.9:                                        # la palanca de un tubo parado mira a quien la usa, a escuadra
                v = M[:3, 2]; e = np.array([np.sign(v[0]), 0, 0]) if abs(v[0]) > abs(v[1]) else np.array([0, np.sign(v[1]), 0]); M = _marco(o, p, t, e)
            with _en(o, M): o.pon(ob, 0, 0, -alto * max(0.75, min(1.3, r / 0.05)) if ob != "maq_valvula_bola" else -alto, s=max(0.75, min(1.3, r / 0.05)) if ob != "maq_valvula_bola" else 1.0)
        # letrero y faja del color de lo que lleva
        while l["letra"] and sig <= acum + L - 0.15 and L > 0.5:
            p = a + t * min(max(sig - acum, 0.30), L - 0.18)
            _letrero(o, l["tipo"], p, t, r, ojo)
            sig += 3.6
        if (q.get("aislado") or q.get("banda")) and L > 0.45:
            col2 = q.get("banda") or q["c"]
            for f in ([0.12] if L < 2.5 else [0.08, 0.92]):
                with _en(o, _marco(o, a + (b - a) * f, t)):
                    with o.en(-0.04, ry=90): o.cilindro(r + 0.003, 0.08, "satinado", seg, col2, tapa=False)
        acum += L
        if sig < acum: sig = acum + 0.45


# ── Zonas ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
def _boca(o, b, tipo, d):
    """Lo que hay donde la línea entra a la obra."""
    x, y, z = b["p"]; que = b["que"]
    if que == "losa": o.pon("maq_pase_losa", x, y, z, s=max(0.55, min(1.7, d / 0.11)))
    elif que == "muro":
        o.pon("maq_pase_muro", x - b["d"][0] * 0.0, y, z - 0.10, rz=math.degrees(math.atan2(-b["d"][1], -b["d"][0])) - 90)
    elif que == "registro":
        o.pon(f"maq_registro_{REGISTRO.get(tipo, 'agua')}", x, y, z, s=0.62)
        with o.en(x, y, z + 0.015): o.cilindro(d / 2 + 0.035, 0.03, "mate", 14, NEGRO, r2=d / 2 + 0.012)
    elif que == "coladera": o.pon("maq_coladera", x, y, z)
    elif que == "paneles":
        with o.en(x, y, z): o.caja(0.20, 0.14, 0.11, "satinado", GRIS, r=0.006)
    elif que == "te":
        e = np.eye(3)[b["eje"]]; r = (LINEAS[b["tipo"]]["d"] if not d else d) / 2
        r += 0.020 if LINEAS[b["tipo"]].get("aislado") else 0.006
        with _en(o, _marco(o, np.array((x, y, z), float), e)):
            with o.en(-r * 1.3, ry=90): o.cilindro(r, r * 2.6, INOX if LINEAS[b["tipo"]].get("aislado") else "satinado", 10, GRIS, fondo=True)


def _dibuja(c, R, zona, espejo):
    ox, oy, oz = R.zonas[zona]["o"]
    ojo = (ox, oy, oz + 1.55)
    with c.en(-ox, -oy, -oz):
        for k, m in R.maq.items():
            if m["zona"] == zona: _pon(c, "maq_" + m["tipo"], m["x"], m["y"], m["z"], m["rz"], espejo)
        for s in R.sueltos:
            if s["zona"] == zona: c.pon(s["que"], s["x"], s["y"], s["z"], s["rz"], s=s["s"])
        hechas = set()
        POSTES.clear()
        for l in sorted(R.lineas, key=lambda l: -max(p[2] for p in l["pts"])):              # primero lo más alto: lo de abajo se cuelga de su misma pata
            if l["zona"] != zona or l["bajo"]: continue
            _linea(c, l, R, ojo)
            for k in (l["de"], l["a"]):
                b = R.bocas[k]
                if b.get("que") and k not in hechas:
                    hechas.add(k)
                    d = l["d"] or LINEAS[l["tipo"]]["d"]
                    if b["que"] == "te": d = next((q["d"] for q in R.lineas if q["tipo"] == b["tipo"] and q["d"] and q is not l and q["zona"] == zona), 0)
                    _boca(c, b, l["tipo"], d)


RADIO = dict(patio_servicio=46, restaurante=34, ala=32)
_R = todas()
for _m, _r in _R.items():
    if _m in ("villa_b", "villa_c"):
        continue
    _gem = _R.get("villa_b") if _m == "villa" else None
    for _z, _d in _r.zonas.items():
        if not any(q["zona"] == _z for q in (*_r.maq.values(), *_r.lineas, *_r.sueltos)):
            continue

        def _f(c, var, m=_r, g=_gem, z=_z):
            _dibuja(c, g if var == "B" else m, z, var == "B")
        conjunto(f"red_{_m}_{_z}", _d["nombre"], variantes="AB" if _gem else "A", radio=RADIO.get(_m, 28), donde=f"servicio_{_m}: lo coloca herramientas/estudio/azoteas.py", familia="maquinas")(_f)


@conjunto("clima_cuarto", "Clima del cuarto: difusor lineal y termostato", variantes="AB", radio=12, donde="plafón y muro de cada recámara; A = difusor en el plafón (origen en el plafón), B = termostato en el muro (origen en el muro, a 1.45 m)", familia="maquinas")
def clima_cuarto(c, var):
    if var == "A":
        c.pon("maq_difusor", 0, 0, -0.024)
    else:
        c.pon("maq_termostato", 0, 0, 0)
