# RLR · Isla La Encantada — Ricardo López Reyero
# AZOTEAS Y SERVICIOS: el techo diseñado de cada edificio y sus patios de máquinas. Cada modelo se llama `servicio_<edificio>`, va en el mismo
# marco local que su edificio y la web lo pone encima sola (nucleo/anclas.js · modelosDe): así arquitectura.py no se toca y cambiar una
# azotea no obliga a hornear de nuevo la luz del edificio.
#   · qué máquina va dónde y a qué se conecta     servicios_redes.py (aquí sólo se leen sus patios, naves, paneles y zonas)
#   · cómo se ven las máquinas y los tubos        herramientas/objetos/familias/maquinas*.py y conjuntos/maquinas.py
#   python3 herramientas/estudio/fabrica.py servicio_villa servicio_villa_b servicio_villa_c      (o cualquiera de MODELOS)
import math

import kit as K
import servicios
from base import Pieza
from servicios import MAQ, gira

_RLR = "Ricardo López Reyero"
REDES = servicios.todas()
G = math.radians

# Qué tan grande se ve de lejos cada máquina: (material, recorte por lado, recorte de frente, alto que cuenta). De cerca la tapa la de verdad.
# BULTO: una caja que sale de su medida, metida (x, y) metros y a tal fracción de alto · REDONDA: un cilindro (material, radio, z0, z1, x, y)
# A_MEDIDA: las que no son caja, pedazo por pedazo. Ninguna asoma de su máquina: si se cambia una, se cambia aquí su bulto.
MARCO = "bronce_oscuro"                                            # un solo metal para paneles y herrajes de azotea: cada material distinto es un dibujo más
BULTO = {"condensadora": ("blanco_laca", 0.05, 0.10, 0.96), "bomba_calor": ("blanco_laca", 0.05, 0.10, 0.96), "manejadora": ("blanco_laca", 0.06, 0.06, 0.96), "transferencia": ("blanco_laca", 0.05, 0.05, 0.98),
         "tablero_general": ("blanco_laca", 0.06, 0.08, 0.95), "rack_baterias": ("blanco_laca", 0.05, 0.08, 0.98), "rack_datos": ("negro", 0.05, 0.08, 0.98), "lavadora": ("blanco_laca", 0.06, 0.12, 0.96),
         "secadora": ("blanco_laca", 0.06, 0.12, 0.96), "bateria": ("blanco_laca", 0.04, 0.03, 0.96)}
REDONDA = {"tanque_caliente": ("blanco_laca", 0.29, 0.10, 1.49, 0, 0), "tanque_inercia": ("blanco_laca", 0.50, 0.36, 1.96, 0, 0), "cisterna": ("estuco_arena", 1.14, 0.10, 2.50, 0, 0), "tanque_medios": ("vidrio_oscuro", 0.40, 0.34, 1.90, 0, 0),
           "filtro_arena": ("estuco_arena", 0.24, 0.20, 0.64, 0, 0), "hidroneumatico": ("vidrio_oscuro", 0.17, 0.30, 1.04, 0.12, -0.05)}
A_MEDIDA = {
    "chiller": [(-2.35, 2.35, -0.36, 0.36, 1.27, 1.72, "negro"), (-2.35, 2.35, -0.68, 0.68, 1.72, 2.18, "negro"), (-2.46, 2.46, -1.06, 1.06, 2.21, 2.31, "blanco_laca"), (-1.6, 1.8, 0.26, 0.58, 0.44, 0.72, "negro"),
                *[(x + 0.02, x + 0.48, -0.67, -0.43, 0.48, 0.76, "negro") for x in (-1.60, 0.0)]],
    "unidad_frio": [(-0.50, 0.30, 0.08, 0.32, 0.08, 0.70, "blanco_laca")],
    "extractor_cocina": [(-0.40, 0.40, -0.40, 0.40, 0.02, 0.34, "blanco_laca"), (-0.28, 0.28, -0.28, 0.28, 0.36, 0.90, "blanco_laca")],
    "osmosis": [(-0.52, 1.78, y - 0.065, y + 0.065, z - 0.065, z + 0.065, "blanco_laca") for z in (0.98, 1.36, 1.74) for y in (-0.20, 0.20)],
    "reactor": [(-1.62, 1.62, -0.86, 0.86, 0.14, 2.16, "bronce_oscuro")],
    "transformador": [(-0.82, 0.82, 0.13, 0.76, 0.13, 1.42, "bronce_oscuro"), (-0.76, 0.76, -0.46, 0.13, 0.13, 1.26, "bronce_oscuro")],
    "planta": [(-2.2, 2.2, -0.65, 0.65, 0.05, 0.36, "negro"), (-2.2, 2.2, -0.73, 0.73, 0.36, 2.00, "estuco_arena")],
    "tanque_diesel": [(-1.05, 1.05, -0.55, 0.55, 0.05, 0.34, "blanco_laca"), (-0.85, 0.85, -0.29, 0.29, 0.68, 1.28, "blanco_laca")],
    "bomba_par": [(-0.76, 0.76, -0.56, 0.56, 0.10, 0.18, "negro"), *[(0.05, 0.50, y - 0.06, y + 0.06, 0.34, 0.46, "negro") for y in (-0.33, 0.33)]]}


# ── Piezas del diseño ──────────────────────────────────────────────────────────────────────────────────────────────────
def pretil(B, x0, x1, y0, y1, z, alto=0.22, g=0.14, mat="estuco", lados="xXyY"):
    """Remate de orilla: sube apenas para esconder la grava y las bajadas."""
    if "y" in lados: B.caja(x0, x1, y0, y0 + g, z, z + alto, mat, sin="z")
    if "Y" in lados: B.caja(x0, x1, y1 - g, y1, z, z + alto, mat, sin="z")
    if "x" in lados: B.caja(x0, x0 + g, y0 + g, y1 - g, z, z + alto, mat, sin="zyY")
    if "X" in lados: B.caja(x1 - g, x1, y0 + g, y1 - g, z, z + alto, mat, sin="zyY")


def grava(B, x0, x1, y0, y1, z):
    B.piso(x0, x1, y0, y1, z + 0.014, "grava")


def verde(B, x0, x1, y0, y1, z, alto=0.16, borde="teca", matas=0, D=None):
    """Azotea verde: sustrato y cubresuelos dentro de un canto de teca (o piedra); `matas` arbustos bajos, en hilera, sobre D."""
    g = 0.05
    B.caja(x0, x1, y0, y0 + g, z, z + alto, borde, sin="z"); B.caja(x0, x1, y1 - g, y1, z, z + alto, borde, sin="z")
    B.caja(x0, x0 + g, y0 + g, y1 - g, z, z + alto, borde, sin="zyY"); B.caja(x1 - g, x1, y0 + g, y1 - g, z, z + alto, borde, sin="zyY")
    B.piso(x0 + g, x1 - g, y0 + g, y1 - g, z + alto - 0.03, "azotea_verde")
    if matas and D is not None:
        largo = x1 - x0 > y1 - y0
        for i in range(matas):
            t = (i + 0.5) / matas
            x, y = (x0 + (x1 - x0) * t, (y0 + y1) / 2 + ((i * 37) % 5 - 2) * 0.10 * (y1 - y0) / 1.2) if largo else ((x0 + x1) / 2 + ((i * 37) % 5 - 2) * 0.10 * (x1 - x0) / 1.2, y0 + (y1 - y0) * t)
            K.mata(D, x, y, z + alto - 0.06, 0.26 + 0.05 * ((i * 13) % 4), ("hoja", "hoja_clara", "flor_blanca")[(i * 7) % 3])


def huellas(B, pts, z, ancho=0.9, mat="travertino", largo=0.55, junta=0.10):
    """Andador de losetas sueltas sobre la grava: la ruta de servicio, a la vista de quien la busque."""
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b); n = max(1, int(L / (largo + junta))); ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        for i in range(n):
            c = (a[0] + ux * (i + 0.5) * L / n, a[1] + uy * (i + 0.5) * L / n)
            dx, dy = (largo / 2, ancho / 2) if abs(ux) > abs(uy) else (ancho / 2, largo / 2)
            B.piso(c[0] - dx, c[0] + dx, c[1] - dy, c[1] + dy, z + 0.035, mat)


def andador(B, R, z):
    """Las losetas siguen la misma ruta que dice la red (servicios_redes.py · llega): de la escalera a cada puerta."""
    for r in R.ruta:
        p = [q[:2] for q in r if abs(q[2] - z) < 0.05]
        if len(p) > 2: huellas(B, [q for i, q in enumerate(p[:-1]) if i == 0 or math.dist(q, p[i - 1]) > 0.05], z, 0.75)


def paneles(B, D, c, base=0.20, inclina=9.0, rieles=True):
    """Campo solar: hileras de paneles de 1.13 × 1.85 m sobre sus rieles; la cara de abajo es oscura (se ve si van sobre pérgola)."""
    w, h = 1.13, 1.85
    ch, sh = math.cos(G(inclina)) * h / 2, math.sin(G(inclina)) * h
    ancho = c["nx"] * 1.16
    for j in range(c["ny"]):
        y = c["y"] + (j - (c["ny"] - 1) / 2) * c["paso"]
        z0, z1 = c["z"] + base, c["z"] + base + sh                                    # más bajo al frente (hacia el sol del mediodía)
        for i in range(c["nx"]):
            x0 = c["x"] - ancho / 2 + i * 1.16 + 0.015; x1 = x0 + w
            B.quad((x0, y + ch, z0), (x0, y - ch, z1), (x1, y - ch, z1), (x1, y + ch, z0), "panel_solar", uv=[(0, 1), (0, 0), (1, 0), (1, 1)])
        X0, X1 = c["x"] - ancho / 2, c["x"] + ancho / 2
        B.quad((X0, y - ch, z1 - 0.035), (X0, y + ch, z0 - 0.035), (X1, y + ch, z0 - 0.035), (X1, y - ch, z1 - 0.035), MARCO)
        B.quad((X0, y + ch, z0 - 0.035), (X0, y + ch, z0), (X1, y + ch, z0), (X1, y + ch, z0 - 0.035), MARCO)
        B.quad((X1, y - ch, z1 - 0.035), (X1, y - ch, z1), (X0, y - ch, z1), (X0, y - ch, z1 - 0.035), MARCO)
        if rieles:
            for k in range(max(2, c["nx"] // 3 + 1)):
                x = X0 + 0.3 + (ancho - 0.6) * k / max(1, max(2, c["nx"] // 3 + 1) - 1)
                B.caja(x - 0.02, x + 0.02, y + ch - 0.35, y + ch - 0.31, c["z"], z0 + 0.01, MARCO, sin="zZ"); B.caja(x - 0.02, x + 0.02, y - ch + 0.31, y - ch + 0.35, c["z"], z1 - 0.09, MARCO, sin="zZ")


def cerco(B, D, c):
    """Patio de máquinas tras celosía de teca: postes, remate, hueco de la puerta con su dintel. La hoja es un objeto que se abre."""
    g = B.inicio()
    w, d, h = c["w"] / 2, c["d"] / 2, c["alto"]
    zc = 0.06
    claros = {"frente": [], "atras": [], "der": [], "izq": []}
    claros[c["puerta"]] = [(c["px"] - 0.49, c["px"] + 0.49)]
    for lado, eje, fijo, a, b in (("frente", "x", d, -w, w), ("atras", "x", -d, -w, w), ("der", "y", w, -d, d), ("izq", "y", -w, -d, d)):
        tr, x = [], a
        for p, q in claros[lado]:
            tr.append((x, p)); x = q
            if h > 2.2: K.celosia_plana(B, p, q, fijo, 2.09, h - 0.04, eje=eje)
            for e in (p, q):
                B.caja(*((e - 0.035, e + 0.035, fijo - 0.035, fijo + 0.035) if eje == "x" else (fijo - 0.035, fijo + 0.035, e - 0.035, e + 0.035)), 0, h, "teca", sin="zZ")
        tr.append((x, b))
        for p, q in tr:
            if q - p > 0.05: K.celosia_plana(B, p, q, fijo, zc, h - 0.04, eje=eje)
        n = max(1, round((b - a) / 2.4))
        for i in range(n if eje == "y" else n + 1):                                   # postes a paño, y remate corrido
            t = a + (b - a) * i / n
            if eje == "y" and i == 0 or any(p - 0.05 < t < q + 0.05 for p, q in claros[lado]): continue
            B.caja(*((t - 0.04, t + 0.04, fijo - 0.04, fijo + 0.04) if eje == "x" else (fijo - 0.04, fijo + 0.04, t - 0.04, t + 0.04)), 0, h, "teca", sin="zZ")
        B.caja(*((a - 0.05, b + 0.05, fijo - 0.05, fijo + 0.05) if eje == "x" else (fijo - 0.05, fijo + 0.05, a + 0.05, b - 0.05)), h - 0.045, h, "teca")
    B.mueve_desde(g, (c["x"], c["y"], c["z"]), G(c["rz"]))


def bultos(B, R):
    """El volumen de cada máquina, un poco más chico que ella: lo que se ve de lejos y lo que no se deja atravesar."""
    for m in R.maq.values():
        t = m["tipo"]; sx, sy, sz = MAQ[t]["m"]
        g = B.inicio()
        if t in A_MEDIDA:
            for *c, mat in A_MEDIDA[t]: B.caja(*c, mat)
        elif t in BULTO:
            mat, rx, ry, k = BULTO[t]
            B.caja(-sx / 2 + rx, sx / 2 - rx, -sy / 2 + min(ry, 0.06), sy / 2 - ry, 0.05, sz * k, mat, sin="z")
        elif t in REDONDA:
            mat, r, z0, z1, x, y = REDONDA[t]
            B.cilindro(-x if R.var == "B" else x, y, z0, z1, r, mat, seg=10)          # en el edificio en espejo, la máquina también lo está
        B.mueve_desde(g, (m["x"], m["y"], m["z"]), G(m["rz"]))


def anclas(D, R, base):
    """Un conjunto por zona (máquinas, tubos y letreros), y las aspas que giran."""
    for k, z in R.zonas.items():
        if any(q["zona"] == k for q in (*R.maq.values(), *R.lineas, *R.sueltos)):
            K.conjunto(D, f"red_{base}_{k}", *z["o"], var=R.var)


def clima_cuarto(D, x, y, z, alto, muro=None):
    """Difusor en el plafón (x, y) de un cuarto con piso en z, y su termostato en el muro = (x, y, hacia dónde ve)."""
    K.conjunto(D, "clima_cuarto", x, y, z + alto, var="A")
    if muro: K.conjunto(D, "clima_cuarto", muro[0], muro[1], z + 1.09, rz=G(muro[2]), var="B")


def anclas_maquinas(D, R):
    """Lo que la web mueve y suena (edificios/capa_servicios.js): aspas de ventilador, zumbido y las hojas de las puertas (chocan si están cerradas)."""
    mejor = {}
    for m in R.maq.values():
        q = MAQ[m["tipo"]]
        for x, y, z, r, eje in q.get("aspas", ()):
            dx, dy = gira(x, y, m["rz"]); D.ancla("aspas", m["x"] + dx, m["y"] + dy, m["z"] + z, rz=G(m["rz"]), r=r, eje=eje)
        s = q.get("suena")
        if s and s[1] * s[2] > mejor.get(m["zona"], (0,))[0]: mejor[m["zona"]] = (s[1] * s[2], m, s)
    for _, m, s in mejor.values(): D.ancla("zumba", m["x"], m["y"], m["z"] + 0.7, tipo=s[0], vol=s[1], radio=s[2])
    for p in R.puertas: D.ancla("puerta_servicio", p["x"], p["y"], p["z"], rz=G(p["rz"]), ancho=p["ancho"], alto=p["alto"])


def servicio(modelo, diseno=None, base=None):
    """Arma el modelo de servicio de un edificio: su azotea diseñada + patios + paneles + anclas de la red."""
    R = REDES[modelo]
    N = f"servicio_{modelo}"
    B, Ls, D = Pieza(N + "__base"), Pieza(N + "__base_lisa"), Pieza(N + "__det")
    if diseno: diseno(B, Ls, D, R)
    for c in R.cercos: cerco(Ls, D, c)
    for c in R.campos: paneles(Ls, D, c, base=0.20 if c["z"] - (min(p[4] for p in R.pisos if p[4] > 0.6) if any(p[4] > 0.6 for p in R.pisos) else 0) < 1 else 0.0)
    for n in R.naves: nave(B, Ls, D, n)
    bultos(Ls, R)
    anclas(D, R, base or modelo); anclas_maquinas(D, R)
    return B, Ls, D


# ── Naves (cuartos de máquinas techados) ───────────────────────────────────────────────────────────────────────────────
def nave(B, Ls, D, n, muro="laja", remate="estuco"):
    """Cuarto de máquinas: muros de piedra, frente de celosía con puerta doble, losa con azotea verde y luz indirecta bajo la viga."""
    x0, x1, y0, y1, z, h, px = n["x0"], n["x1"], n["y0"], n["y1"], n["z"], n["alto"], n["puerta"]
    g = 0.25
    Ls.caja(x0 - g, x1 + g, y0 - g, y0, z, z + h, muro, sin="zZ")
    for s, x in ((-1, x0), (1, x1)): Ls.caja(*sorted((x, x + s * g)), y0, y1, z, z + h, muro, sin="zZy")
    B.caja(x0 - 0.55, x1 + 0.55, y0 - 0.55, y1 + 0.75, z + h, z + h + 0.30, remate)
    Ls.piso(x0, x1, y0, y1, z + 0.004, "concreto")
    # frente: pilastras, celosía y el hueco de la puerta
    p0, p1 = px - 0.93, px + 0.93
    Ls.caja(p0 - 0.10, p0, y1 - 0.12, y1 + 0.03, z, z + h, "teca", sin="zZ"); Ls.caja(p1, p1 + 0.10, y1 - 0.12, y1 + 0.03, z, z + h, "teca", sin="zZ")
    Ls.caja(p0, p1, y1 - 0.12, y1 + 0.03, z + 2.52, z + 2.62, "teca", sin="xX"); K.celosia_plana(Ls, p0, p1, y1 - 0.05, z + 2.62, z + h)
    for a, b in ((x0, p0 - 0.10), (p1 + 0.10, x1)):
        if b - a < 0.2: continue
        K.celosia_plana(Ls, a, b, y1 - 0.05, z + 0.08, z + h)
        m = max(1, round((b - a) / 2.6))
        for i in range(1, m): Ls.caja(a + (b - a) * i / m - 0.05, a + (b - a) * i / m + 0.05, y1 - 0.12, y1 + 0.02, z, z + h, "teca", sin="zZ")
        Ls.caja(a, b, y1 - 0.14, y1 + 0.04, z, z + 0.10, "piedra_muro", sin="z")
    t = z + h + 0.30
    pretil(Ls, x0 - 0.55, x1 + 0.55, y0 - 0.55, y1 + 0.75, t, 0.16)
    verde(Ls, x0 - 0.35, x1 + 0.35, y0 - 0.35, y0 + (y1 - y0) * 0.42, t, 0.20, matas=int((x1 - x0) / 2.2), D=D); grava(Ls, x0 - 0.41, x1 + 0.41, y0 + (y1 - y0) * 0.42, y1 + 0.61, t)
    nx = int((x1 - x0 - 1.0) / 1.16)
    paneles(Ls, D, dict(x=(x0 + x1) / 2, y=y0 + (y1 - y0) * 0.74, z=t, nx=nx, ny=1, paso=2))
    for i in range(2):                                                                # luz de trabajo: canto bajo la losa, hacia el piso
        y = y0 + (y1 - y0) * (0.33 + 0.38 * i)
        Ls.caja(x0 + 1.2, x1 - 1.2, y - 0.06, y + 0.06, z + h - 0.09, z + h - 0.01, "negro", sin="Z"); Ls.piso(x0 + 1.22, x1 - 1.22, y - 0.045, y + 0.045, z + h - 0.092, "luz_foco", abajo=True)
        D.ancla("luz", (x0 + x1) / 2, y, z + h - 0.25, zona=f"maquinas_{n['nombre'][:6]}", tipo="techo")


# ── Techo por techo ────────────────────────────────────────────────────────────────────────────────────────────────────
def _villa(B, Ls, D, R):
    """Azotea de villa: un jardín bajo con el sol al centro. El patio de abajo va bajo una pérgola cerrada: desde el cuarto de junto no se ve."""
    s = -1 if R.var == "B" else 1
    g, gl, gd = B.inicio(), Ls.inicio(), D.inicio()
    z, P = 7.25, 0.45
    pretil(Ls, -10.6, 3.2, -8.8, 0.40, z, 0.17, mat="estuco", lados="xXy")
    grava(Ls, -10.46, 3.06, -8.66, 0.36, z)
    verde(Ls, -10.3, 3.0, -0.98, 0.30, z, matas=9, D=D)
    verde(Ls, -9.35, -3.75, -2.78, -1.45, z, matas=4, D=D); verde(Ls, -9.35, -3.75, -6.20, -3.12, z)
    huellas(Ls, [(2.9, -8.12), (-9.2, -8.12)], z, 0.6)
    # columna de instalaciones: baja escondida por fuera del muro
    K.celosia_plana(Ls, -8.12, -6.55, -10.42, 3.92, 7.0, eje="y"); K.celosia_plana(Ls, -10.42, -9.80, -8.12, 3.92, 7.0); K.celosia_plana(Ls, -10.42, -9.80, -6.55, 3.92, 7.0)
    # techo del patio: vigas de teca y celosía acostada, a 2.65 m
    for x in (-12.86, -11.36, -9.90): Ls.caja(x - 0.05, x + 0.05, -8.5, -0.54, P + 2.53, P + 2.65, "teca", sin="Z")
    Ls.quad((-12.91, -8.5, P + 2.655), (-9.81, -8.5, P + 2.655), (-9.81, -0.54, P + 2.655), (-12.91, -0.54, P + 2.655), "celosia")
    for y in (-8.46, -0.58): Ls.caja(-12.90, -12.82, y - 0.04, y + 0.04, P + 2.3, P + 2.55, "teca", sin="zZ")
    for q in (g, gl, gd): (B if q is g else Ls if q is gl else D).cierra(q)
    if s < 0:
        for P_, q in ((B, g), (Ls, gl), (D, gd)): P_.espejo_x(q)
    # adentro: las bocas de aire de la sala y de la recámara, justo donde entra su tubo de cobre
    clima_cuarto(D, s * -8.55, -7.30, 0.45, 3.08); clima_cuarto(D, s * -5.45, -7.30, 0.45, 3.08, (s * 1.52, -7.688, 0))
    clima_cuarto(D, s * -3.6, -7.35, 3.89, 3.045, (s * -5.728, -4.52, s * -90))


def _ala(B, Ls, D, R):
    """La azotea del ala ya es terraza con palapa: se le da orilla verde, sombra solar atrás y su patio de máquinas escondido."""
    z = 13.80
    for s in (-1, 1):
        a, b = sorted((s * 10.2, s * 24.6))
        verde(Ls, a, b, 5.35, 6.25, z, 0.30, matas=10, D=D)
        # el piso deja de ser losa: travertino con dos franjas de grava
        for x0, x1 in ((9.0, 12.6), (13.0, 23.2), (23.6, 24.9)): p, q = sorted((s * x0, s * x1)); Ls.piso(p, q, -6.4, 5.33, z + 0.012, "travertino")
        for x0 in (12.6, 23.2): p, q = sorted((s * x0, s * (x0 + 0.4))); Ls.piso(p, q, -6.4, 5.33, z + 0.010, "grava")
        a, b = sorted((s * 12.2, s * 24.6))
        verde(Ls, a, b, -7.02, -6.52, z, 0.38, matas=9, D=D); verde(Ls, a, b, -9.55, -8.95, z, 0.38, matas=9, D=D)
    Ls.piso(-9.0, 9.0, 3.02, 5.33, z + 0.012, "travertino")
    # pérgola solar sobre las máquinas: sombra para ellas, luz para el hotel; desde arriba sólo se ve el campo de paneles
    y0, y1 = -9.55, -7.22
    for i in range(6):
        x = -10.6 + i * 3.76
        for y in (y0, y1): Ls.caja(x - 0.045, x + 0.045, y - 0.045, y + 0.045, z, z + 2.52 + (0.14 if y == y0 else 0), "bronce_oscuro", sin="zZ")
    for y, dz in ((y0, 0.14), (y1, 0)): Ls.caja(-11.1, 8.7, y - 0.05, y + 0.05, z + 2.44 + dz, z + 2.56 + dz, "bronce_oscuro")
    # sombra solar en el ala de sol: dos marcos ligeros sobre el andador
    for s in (-1, 1):
        c = dict(x=s * 17.9, y=-7.98, z=z + 2.60, nx=10, ny=1, paso=2)
        paneles(Ls, D, c, base=0.0, rieles=False)
        for x in (c["x"] - 5.6, c["x"], c["x"] + 5.6):
            for y in (-8.86, -7.10): Ls.caja(x - 0.045, x + 0.045, y - 0.045, y + 0.045, z, z + 2.58 + (0.20 if y < -8 else 0), "bronce_oscuro", sin="zZ")
        for y, dz in ((-8.86, 0.22), (-7.10, 0)): Ls.caja(c["x"] - 5.8, c["x"] + 5.8, y - 0.04, y + 0.04, z + 2.44 + dz, z + 2.56 + dz, "bronce_oscuro")
    # adentro: por aquí sale el aire de la manejadora, y con esto se le habla
    for p in range(4):
        for i in range(10): clima_cuarto(D, -24.05 + 5.0 * i, -3.70, 0.5 + 3.3 * p, 2.985, (-24.875 + 5.0 * i, -5.38, -90))
    # las cubiertas de las dos escaleras
    for s in (-1, 1):
        a, b = sorted((s * 25.0, s * 28.6))
        pretil(Ls, a, b, -9.4, -1.3, z + 2.85, 0.16); verde(Ls, a + 0.2, b - 0.2, -9.2, -5.9 if s > 0 else -6.0, z + 2.85, 0.14); grava(Ls, a + 0.14, b - 0.14, -5.9, -1.44, z + 2.85)


def _plano(x0, x1, y0, y1, verdes=(), tragaluces=(), pre="xXyY", extra=None):
    """Azotea sencilla con su dibujo: pretil, grava, jardineras corridas, tragaluces y andador de servicio."""
    def f(B, Ls, D, R):
        z = R.pisos[0][4]
        pretil(Ls, x0, x1, y0, y1, z, 0.24, lados=pre); grava(Ls, x0 + 0.14, x1 - 0.14, y0 + 0.14, y1 - 0.14, z)
        for v in verdes: verde(Ls, *v[:4], z, 0.22, matas=v[4] if len(v) > 4 else 0, D=D)
        andador(Ls, R, z)
        for x, y, w, d in tragaluces: tragaluz(Ls, x, y, z, w, d)
        if extra: extra(B, Ls, D, z)
    return f


def tragaluz(B, x, y, z, w, d, alto=0.30):
    """Linternilla corrida: brocal de estuco y cristal a dos aguas muy tendido."""
    B.caja(x - w / 2, x + w / 2, y - d / 2, y + d / 2, z, z + alto, "estuco", sin="zZ")
    for s in (-1, 1):
        B.quad(*[(x - w / 2, y, z + alto + 0.14), (x - w / 2, y + s * d / 2, z + alto), (x + w / 2, y + s * d / 2, z + alto), (x + w / 2, y, z + alto + 0.14)][::s], "vidrio_oscuro")
    for s in (-1, 1): B.cara([(x + s * w / 2, y - d / 2, z + alto), (x + s * w / 2, y + d / 2, z + alto), (x + s * w / 2, y, z + alto + 0.14)][::s], "bronce_oscuro")


def espejo_agua(B, x0, x1, y0, y1, z):
    """Espejo de agua de dos dedos sobre piedra oscura: enfría la losa y refleja el cielo."""
    B.caja(x0, x1, y0, y1, z, z + 0.20, "piedra_volcanica", sin="z"); B.piso(x0 + 0.16, x1 - 0.16, y0 + 0.16, y1 - 0.16, z + 0.215, "agua_jacuzzi")


def _lobby(B, Ls, D, R):
    z = 4.55
    for s in (-1, 1):
        m = lambda a, b: sorted((s * a, s * b))
        pretil(Ls, *m(18.35, 32.2), -13, 6.5, z, 0.24); grava(Ls, *m(18.5, 32.06), -12.86, 6.36, z)
        verde(Ls, *m(18.7, 31.8), 3.2, 6.1, z, 0.24, matas=14, D=D); verde(Ls, *m(18.7, 20.0), -12.4, 2.6, z, 0.24, matas=8, D=D)
        tragaluz(Ls, s * 25.2, -6.4, z, 5.0, 1.3)
    andador(Ls, R, z)


def _spa(B, Ls, D, R):
    z = 4.10
    for s in (-1, 1):
        m = lambda a, b: sorted((s * a, s * b))
        pretil(Ls, *m(6.8, 21.0), -12, 12, z, 0.24); grava(Ls, *m(6.94, 20.86), -11.86, 11.86, z)
        verde(Ls, *m(7.2, 20.5), 9.0, 11.6, z, 0.24, matas=13, D=D); verde(Ls, *m(7.2, 11.6), -4.6, 3.4, z, 0.24, matas=6, D=D); verde(Ls, *m(16.0, 20.5), -4.6, 3.4, z, 0.24, matas=6, D=D)
        espejo_agua(Ls, *m(12.2, 15.4), -4.6, 3.4, z)
    andador(Ls, R, z)


def _horizonte(B, Ls, D, R):
    z = 12.80
    pretil(Ls, -13.5, 13.5, -21.5, -2.5, z, 0.24); grava(Ls, -13.36, 13.36, -21.36, -2.64, z)
    verde(Ls, -13.1, 13.1, -4.6, -2.8, z, 0.26, matas=18, D=D)
    for s in (-1, 1):
        a, b = sorted((s * 9.2, s * 11.9)); verde(Ls, a, b, -16.9, -13.2, z, 0.26, matas=5, D=D); verde(Ls, a, b, -10.4, -5.6, z, 0.26, matas=5, D=D)
        a, b = sorted((s * 1.4, s * 8.2)); espejo_agua(Ls, a, b, -8.6, -5.8, z)
    andador(Ls, R, z)
    # las azoteas de las dos alas de suites: piso de travertino con franjas de grava y setos en las orillas
    t, Lw = 11.50, 26.4
    for s in (-1, 1):
        g, gd = Ls.inicio(), D.inicio()
        for x0, x1 in ((-0.8, 13.0), (13.4, Lw - 0.1)): Ls.piso(x0, x1, -8.75, 5.33, t + 0.012, "travertino")
        Ls.piso(13.0, 13.4, -8.75, 5.33, t + 0.010, "grava")
        verde(Ls, -0.7, 11.6, 5.35, 6.25, t, 0.30, matas=9, D=D); verde(Ls, 14.8, Lw + 0.6, 5.35, 6.25, t, 0.30, matas=9, D=D)
        verde(Ls, -0.7, 13.0, -9.55, -8.75, t, 0.38, matas=9, D=D); verde(Ls, 13.4, Lw - 0.3, -9.55, -8.75, t, 0.38, matas=9, D=D)
        for P, q in ((Ls, g), (D, gd)):
            P.mueve_desde(q, (19.9, -14.0, 0), math.radians(-24))
            if s < 0: P.espejo_x(q)


def _restaurante(B, Ls, D, R):
    z = 8.95
    pretil(Ls, -28, 28, -22.5, 4.5, z, 0.24); grava(Ls, -27.86, 27.86, -22.36, 4.36, z)
    verde(Ls, -27.4, 27.4, 1.4, 4.1, z, 0.26, matas=26, D=D)
    for s in (-1, 1):
        a, b = sorted((s * 14.2, s * 26.0)); verde(Ls, a, b, -12.4, -8.2, z, 0.26, matas=9, D=D); verde(Ls, a, b, -5.0, -0.4, z, 0.26, matas=9, D=D)
        tragaluz(Ls, s * 20.0, -6.6, z, 9.0, 1.4)
    K.jardinera(Ls, 25.75, 26.25, -17.2, -12.6, 2.4, 0.8, planta="hoja_clara")
    andador(Ls, R, z)


def _pista(B, Ls, D, R):
    z = 6.90
    pretil(Ls, -128.5, -80.5, -37, 37, z, 0.26); grava(Ls, -128.36, -80.64, -36.86, 36.86, z)
    for x0, x1 in ((-127.6, -114.4), (-94.6, -81.4)):
        for y0, y1 in ((-35.6, -23.0), (-20.6, -1.6), (0.8, 24.0)): verde(Ls, x0, x1, y0, y1, z, 0.28, matas=8, D=D)
    verde(Ls, -127.6, -114.4, 26.4, 35.6, z, 0.28, matas=6, D=D); verde(Ls, -94.6, -81.4, 26.4, 35.6, z, 0.28, matas=6, D=D)
    for y in (-30.0, 1.0): tragaluz(Ls, -104.5, y, z, 15.0, 2.2)
    andador(Ls, R, z)


def _plinto(B, Ls, D, R):
    """Los que tienen techo de palma llevan sus máquinas atrás, en un patio bajo a ras de jardín."""
    for c in R.cercos: B.caja(c["x"] - c["w"] / 2 - 0.35, c["x"] + c["w"] / 2 + 0.35, c["y"] - c["d"] / 2 - 0.3, c["y"] + c["d"] / 2 + 0.7, -2.0, c["z"], "piedra_muro", sin="z")


def _alberca(B, Ls, D, R):
    n = R.naves[0]; z = n["z"]
    B.caja(n["x0"] - 0.6, n["x1"] + 0.6, n["y0"] - 0.6, n["y1"] + 0.2, -2.5, z, "piedra_muro", sin="z")
    B.caja(n["puerta"] - 1.6, n["puerta"] + 1.6, n["y1"] + 0.2, -20.9, -2.5, z, "travertino", sin="z")
    for s in (-1, 1): K.jardinera(Ls, *sorted((n["puerta"] + s * 1.9, n["puerta"] + s * (4.6 if s > 0 else 6.2))), n["y1"] + 0.35, n["y1"] + 1.15, z - 0.4, 0.75)


def _mirador(B, Ls, D, R):
    Ls.caja(-8.62, -8.44, -1.15, 1.15, -0.8, 1.95, "laja", sin="z"); B.caja(-9.9, -8.0, -1.6, 1.6, -1.4, 0.0, "piedra_muro", sin="z")      # del lado plano del cerro, viendo hacia afuera


def _patio(B, Ls, D, R):
    """Patio de servicio central: calle de adoquín de puerta a puerta, naves atrás, equipo al frente bajo cubierta solar, todo dentro de un muro."""
    z = 0.30; X0, X1, Y0, Y1 = -33.4, 32.4, -15.4, 14.8
    B.caja(X0, X1, Y0, Y1, -3.5, z, "concreto", sin="z")
    Ls.piso(X0 + 0.5, X1 + 0.0, -4.4, 0.8, z + 0.008, "adoquin")
    for y in (-4.4, 0.8): Ls.caja(X0 + 0.5, X1, y - 0.08, y + 0.08, z, z + 0.05, "piedra_volcanica", sin="z")
    for x, s in ((X0, -1), (X1, 1)):                                                   # rampas de la calle al camino
        q = [(x, -4.4, z), (x + s * 3.2, -4.4, -0.05), (x + s * 3.2, 0.8, -0.05), (x, 0.8, z)]; Ls.quad(*q[::s], "adoquin")
    # muro de piedra con celosía arriba; dos portones, uno en cada punta de la calle
    for y in (Y0, Y1):
        Ls.caja(X0, X1, y - 0.15, y + 0.15, z, z + 1.5, "laja", sin="z"); K.celosia_plana(Ls, X0, X1, y, z + 1.5, z + 3.3); Ls.caja(X0 - 0.1, X1 + 0.1, y - 0.07, y + 0.07, z + 3.3, z + 3.40, "teca")
    for x in (X0, X1):
        for a, b in ((Y0, -4.6), (1.0, Y1)):
            Ls.caja(x - 0.15, x + 0.15, a, b, z, z + 1.5, "laja", sin="z"); K.celosia_plana(Ls, a, b, x, z + 1.5, z + 3.3, eje="y"); Ls.caja(x - 0.07, x + 0.07, a, b, z + 3.3, z + 3.40, "teca")
        for y in (-4.6, 1.0): Ls.caja(x - 0.24, x + 0.24, y - 0.24, y + 0.24, z, z + 3.7, "laja", sin="z")
        Ls.caja(x - 0.12, x + 0.12, -4.6, 1.0, z + 3.44, z + 3.70, "teca")
        s = 1 if x > 0 else -1
        for y, w in ((-4.36, 1), (0.76, 1)): K.celosia_plana(Ls, *sorted((x - s * 0.1, x - s * 2.6)), y, z + 0.08, z + 2.6)      # las hojas del portón, abiertas
    # las dos vigas que cruzan la calle cargando los tubos
    for x, zv in ((-7.55, z + 3.20), (28.4, z + 3.45)):
        Ls.caja(x - 0.10, x + 0.10, -5.2, 1.5, zv - 0.10, zv + 0.06, "bronce_oscuro")
        Ls.caja(x - 0.08, x + 0.08, 1.30, 1.46, z, zv - 0.10, "bronce_oscuro", sin="zZ")
    # cubierta solar sobre las plantas y sobre el tratamiento
    for x, y, nx, ny in ((23.4, 5.0, 11, 4), (-15.9, 10.6, 11, 3)):
        c = dict(x=x, y=y, z=z + 4.0, nx=nx, ny=ny, paso=1.86); w, d = nx * 1.16 / 2, ny * 0.93
        paneles(Ls, D, c, base=0.0, inclina=4.0, rieles=False)
        for sx in (-1, 0, 1):
            for sy in (-1, 1): Ls.caja(x + sx * w - 0.07 * (1 + sx), x + sx * w + 0.07 * (1 - sx), y + sy * d - 0.07, y + sy * d + 0.07, z, z + 3.95, "bronce_oscuro", sin="zZ")
        for j in range(ny + 1): Ls.caja(x - w, x + w, y - d + j * 2 * d / ny - 0.04, y - d + j * 2 * d / ny + 0.04, z + 3.84, z + 3.96, "bronce_oscuro")
        for sx in (-1, 0, 1): Ls.caja(x + sx * w - 0.05, x + sx * w + 0.05, y - d, y + d, z + 3.70, z + 3.84, "bronce_oscuro")
        D.ancla("luz", x, y, z + 3.6, zona="maquinas_patio", tipo="techo")
    # verde por dentro y por fuera
    for a, b in ((-32.6, -9.0), (12.8, 31.6)): K.jardinera(Ls, a, b, 13.75, 14.5, z, 0.5)
    for a, b in ((-3.2, 13.4),): K.jardinera(Ls, a, b, 13.75, 14.5, z, 0.5, planta="hoja_clara"); verde(Ls, a, b, 8.6, 13.5, z, 0.35, matas=9, D=D)
    # banca y sombra para el equipo, junto al jardín
    Ls.caja(1.4, 4.6, 6.6, 7.1, z, z + 0.45, "teca", sin="z"); D.ancla("asiento", 2.2, 6.85, z + 0.45, rz=math.pi, tipo="banco"); D.ancla("asiento", 3.8, 6.85, z + 0.45, rz=math.pi, tipo="banco")
    for x in (-28.0, -14.0, 0.0, 14.0, 27.0): K.maceta(D, x, 1.25, z, r=0.30, alto=0.55, h=1.7)
    for n in R.naves:
        for s in (-1, 1): D.ancla("luz", n["puerta"] + s * 2.2, -4.7, z + 2.9, zona="maquinas_calle", tipo="muro")


def _tienda_moda(B, Ls, D, R):
    """La azotea de Casa Marea la hace tienda_moda.py; aquí sólo la escotilla por donde sube el equipo (su tapa por dentro está en el plafón del último piso)."""
    z = R.pisos[0][4]
    Ls.caja(3.38, 4.28, -2.65, -1.75, z, z + 0.24, "travertino", sin="z"); D.caja(3.34, 4.32, -2.69, -1.71, z + 0.24, z + 0.30, "laton"); D.caja(3.41, 4.25, -2.62, -1.78, z + 0.30, z + 0.325, "acero_cepillado", sin="z")
    D.caja(3.68, 3.98, -2.56, -2.52, z + 0.325, z + 0.37, "laton", sin="z")


def _m(modelo, diseno=None, base=None):
    return lambda: servicio(modelo, diseno, base)


MODELOS = dict(
    servicio_villa=_m("villa", _villa), servicio_villa_b=_m("villa_b", _villa, "villa"), servicio_villa_c=_m("villa_c", _villa, "villa"),
    servicio_ala=_m("ala", _ala), servicio_horizonte=_m("horizonte", _horizonte), servicio_lobby=_m("lobby", _lobby), servicio_spa=_m("spa", _spa), servicio_restaurante=_m("restaurante", _restaurante),
    servicio_suite=_m("suite", _plano(-7.6, 7.6, -6.2, 5.2, verdes=[(-7.2, -1.7, -1.35, 4.8, 6), (-1.2, 7.2, 3.9, 4.8, 7)], tragaluces=[(4.4, -3.6, 2.6, 1.1)])),
    servicio_tienda=_m("tienda", _plano(-7.2, 7.2, -5.0, 5.2, verdes=[(1.6, 6.8, -0.35, 4.8, 6), (-6.8, 1.0, 3.6, 4.8, 7)], tragaluces=[(-1.4, -3.4, 3.2, 1.2)])),
    servicio_club_nautico=_m("club_nautico", _plano(-13.5, 13.5, -9.5, 5.5, verdes=[(-13.1, 13.1, 1.5, 5.1, 20), (4.2, 13.1, -4.6, 0.8, 7)], tragaluces=[(-1.6, -7.6, 6.0, 1.3)])),
    servicio_staff=_m("staff", _plano(-15.6, 15.6, -6.6, 7.8, verdes=[(-15.1, 2.4, -1.5, 7.3, 14)], tragaluces=[(9.0, 5.6, 8.0, 1.3)])),
    servicio_tienda_moda=_m("tienda_moda", _tienda_moda), servicio_pista=_m("pista", _pista), servicio_cabina_spa=_m("cabina_spa", _plinto), servicio_club_playa=_m("club_playa", _plinto), servicio_alberca=_m("alberca", _alberca), servicio_mirador=_m("mirador", _mirador),
    patio_servicio=_m("patio_servicio", _patio))
BISEL = {}
