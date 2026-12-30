# RLR · Isla La Encantada — Ricardo López Reyero
# Biblioteca de la FÁBRICA DE OBJETOS: todo lo chico que hace creíble al resort (cubiertos, vajilla, copas,
# botellas, toallas, batas, amenidades…). Aquí viven las herramientas de modelado para objetos pequeños
# (sólidos de revolución con perfil, barridos, tubos, cajas suaves, extrusiones, telas dobladas/enrolladas/
# colgadas, cojines), el registro de objetos y conjuntos, el atlas de impresos (etiquetas, menús, letreros)
# y el escritor de GLB. No usa Blender: sólo numpy y pillow, así que corre en segundos.
#
# Convenciones (las mismas que la arquitectura): metros · +Z arriba · frente = +Y · origen en la BASE del
# objeto, al centro · ángulos en GRADOS, antihorario visto desde arriba · colores en sRGB ('#rrggbb' o (r,g,b) 0..1).
import contextlib
import json
import math
import pathlib
import struct

import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "estudio"))
import glb  # noqa: E402

_RLR = "Ricardo López Reyero"
AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
SAL = RAIZ / "web" / "mundo" / "modelos" / "objetos"
MM, CM = 0.001, 0.01
PI = math.pi

# ── Materiales disponibles (su aspecto vive en web/mundo/js/materiales/materiales.js, bloque «Objetos») ───────────────
# vc = el material toma el color de los vértices: un solo material sirve para cosas de muchos colores
# (así la escena no multiplica llamadas de dibujo). Sin vc, el parámetro `color` se ignora.
MATERIALES = {
    # vajilla y cristal
    "porcelana": (False, "porcelana blanca brillante (vajilla fina, tazas, lavabos chicos)"),
    "loza": (True, "cerámica esmaltada de color (talavera, gres, barro negro, macetas chicas)"),
    "cristal": (False, "cristal fino transparente con borde brillante (copas, vasos, fanales, hielo)"),
    "vidrio_color": (True, "vidrio de color semitransparente (botellas, frascos, floreros)"),
    "liquido": (True, "líquido opaco brillante dentro de un vaso (vino, café, jugo, coctel)"),
    # metales
    "acero_pulido": (False, "acero espejo (cubiertos, cocteleras, cromo de grifería)"),
    "acero_cepillado": (False, "acero satinado (ollas, charolas, equipo de cocina, electrodomésticos)"),
    "plata": (False, "plata / alpaca (cubiteras, charolas de servicio, cloches)"),
    "cobre": (False, "cobre pulido (cazos, tazas de mula, jiggers)"),
    "hierro": (False, "hierro fundido negro (sartenes, comales, parrillas)"),
    "laton": (False, "latón dorado (ya existía: herrajes, lámparas, servilleteros)"),
    "bronce": (False, "bronce (ya existía)"),
    "negro": (False, "metal negro satinado (ya existía)"),
    "espejo": (False, "espejo (ya existía)"),
    "vidrio_oscuro": (False, "vidrio negro brillante (ya existía: pantallas apagadas)"),
    "metal": (True, "metal pulido del color del vértice: oro, oro rosa, plata, bronce, pavonado (joyas, relojes, herrajes chicos)"),
    # textiles y pieles
    "textil": (True, "tela tejida mate: lino, algodón, manteles, servilletas, sábanas, uniformes"),
    "lino_cama": (True, "lino y algodón de ropa de cama: el tejido más las arrugas finas de la tela planchada a mano"),
    "rizo": (True, "algodón de toalla (rizo esponjoso): toallas, batas, tapetes de baño"),
    "seda": (True, "seda o satén: tela lisa con brillo (mascadas, listones, corbatas, antifaces)"),
    "terciopelo": (True, "terciopelo: forros de cajón, estuches y cojines de joya"),
    "cuero": (True, "cuero o piel con grano fino (portacuentas, carpetas, maletas, cinturones)"),
    "mimbre": (True, "fibra tejida: mimbre, palma, yute (paneras, tortilleros, canastas, sombreros)"),
    # madera, piedra, papel
    "madera_obj": (True, "madera con veta, teñida por el color (tablas, cucharas, ganchos, cajas)"),
    "piedra_obj": (True, "piedra porosa mate (molcajete de basalto, jaboneras, pisapapeles)"),
    "papel": (True, "papel o cartón mate (servilletas de papel, cajas, bolsas, libros)"),
    # genéricos por color: para plásticos, gomas, esmaltes y cualquier cosa pintada
    "mate": (True, "superficie mate de color (goma, corcho, barro crudo, plástico mate, flores)"),
    "satinado": (True, "superficie satinada de color (plástico, metal pintado, envases)"),
    "brillo": (True, "superficie brillante de color con barniz (laca, esmalte, plástico pulido)"),
    # comida y cera
    "comida": (True, "comida mate (pan, carne, verduras, frutas, hielo frappé, espumas)"),
    "follaje": (True, "hojas y ramitas ESCANEADAS del atlas de la flora (sólo con o.follaje: necesita sus UV; el color es tinte)"),
    "comida_brillo": (True, "comida brillante (salsas, glaseados, yema, pescado crudo, aceitunas)"),
    "platillo": (True, "los platillos de la carta: lo usa sólo herramientas/platillos (necesita las UV de su atlas)"),
    "cera": (True, "cera de vela o jabón (ligeramente translúcida, tibia de noche)"),
    "nogal": (False, "nogal escaneado de los muebles (el mismo de los edificios: frentes de cajón y puertas)"),
    "luz_vela": (False, "llama o pabilo encendido (ya existía: se enciende de noche)"),
    "luz_pantalla": (True, "pantalla o piloto encendido de un aparato (emite su color)"),
}


def es_vc(mat):
    return MATERIALES.get(mat, (False,))[0]


def material_valido(mat):
    return mat in MATERIALES or mat.startswith("impreso_")


PALETA = {
    "blanco": "#f4f2ec", "hueso": "#ece6d8", "crema": "#e3d6bd", "arena": "#c9b38e", "lino": "#d9d0bf", "negro": "#141414",
    "carbon": "#2a2a2c", "gris": "#8c8c8a", "gris_claro": "#c8c8c4", "turquesa": "#1f9aa0", "coral": "#dd6146", "oro": "#d9b77a",
    "vino_tinto": "#4a0a16", "vino_blanco": "#e9dc8c", "vino_rosado": "#ee9a8c", "cafe": "#2a160c", "cafe_leche": "#b98a5c",
    "agua": "#cfe3e6", "cerveza": "#d99a1e", "whisky": "#b5651d", "tequila": "#e8d49a", "hoja": "#3f7a2c", "limon": "#9fc131",
    "lima": "#c7d64a", "naranja": "#ee8a1c", "jitomate": "#c8281c", "chile": "#b01e14", "aguacate": "#8aa646", "masa": "#e8d08a",
    "pan": "#c98a48", "miga": "#f0dfb8", "carne": "#6b3524", "carne_roja": "#a03a34", "pescado": "#f1c9b4", "camaron": "#f09a78",
    "mole": "#2e1510", "salsa_verde": "#6f8f2a", "salsa_roja": "#a8281a", "queso": "#f4e9c2", "crema_acida": "#f6f2e6",
    "chocolate": "#3b1f14", "caramelo": "#b86a1e", "botella_verde": "#2f5a32", "botella_ambar": "#7a4a14", "botella_clara": "#dfe8e6",
    "botella_azul": "#2a5a8a", "corcho": "#b58a5a", "teca": "#b9824e", "nogal": "#6a4630", "olivo": "#c9a36a", "ebano": "#2a1e18",
    "barro": "#a8583a", "basalto": "#3a3a3c", "terracota": "#c0683e",
}


def color(c):
    """Color → np.array(3) en sRGB 0..1. Acepta nombre de PALETA, '#rrggbb' o (r, g, b)."""
    if c is None:
        return np.ones(3)
    if isinstance(c, str):
        c = PALETA.get(c, c)
        if not c.startswith("#"):
            raise KeyError(f"color desconocido: {c}")
        return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.asarray(c, dtype=float)[:3]


def mezcla(a, b, t):
    """Color intermedio entre a y b (t = 0 → a, 1 → b)."""
    return color(a) * (1 - t) + color(b) * t


def _lineal(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


# ── Geometría de apoyo ─────────────────────────────────────────────────────────────────────────────────
def _mat4(x=0.0, y=0.0, z=0.0, rz=0.0, rx=0.0, ry=0.0, s=1.0):
    """Traslación · giro Z · giro Y · giro X · escala (ángulos en grados; s escalar o (sx, sy, sz))."""
    m = np.eye(4)
    sx, sy, sz = (s, s, s) if np.isscalar(s) else s
    cz, sz_ = math.cos(math.radians(rz)), math.sin(math.radians(rz))
    cy, sy_ = math.cos(math.radians(ry)), math.sin(math.radians(ry))
    cx, sx_ = math.cos(math.radians(rx)), math.sin(math.radians(rx))
    Rz = np.array([[cz, -sz_, 0], [sz_, cz, 0], [0, 0, 1]])
    Ry = np.array([[cy, 0, sy_], [0, 1, 0], [-sy_, 0, cy]])
    Rx = np.array([[1, 0, 0], [0, cx, -sx_], [0, sx_, cx]])
    m[:3, :3] = Rz @ Ry @ Rx @ np.diag([sx, sy, sz])
    m[:3, 3] = (x, y, z)
    return m


def curva(puntos, n=4, cerrada=False):
    """Suaviza una poligonal (2D o 3D) con Catmull-Rom: n tramos entre cada par de puntos de control."""
    p = np.asarray(puntos, dtype=float)
    if len(p) < 3:
        return p
    q = np.vstack([p[-1], p, p[0], p[1]]) if cerrada else np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    sal = []
    for i in range(1, len(q) - 2):
        for k in range(n):
            t = k / n
            sal.append(0.5 * ((2 * q[i]) + (-q[i - 1] + q[i + 1]) * t + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * t * t
                              + (-q[i - 1] + 3 * q[i] - 3 * q[i + 1] + q[i + 2]) * t ** 3))
    if not cerrada:
        sal.append(p[-1])
    return np.array(sal)


def arco(r, a0=0.0, a1=360.0, n=12, cx=0.0, cy=0.0):
    """Puntos (x, y) de un arco de circunferencia (grados)."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def circulo(r, n=12, sy=1.0):
    """Contorno cerrado (x, y) antihorario; sy lo vuelve elipse."""
    return [(r * math.cos(2 * PI * i / n), sy * r * math.sin(2 * PI * i / n)) for i in range(n)]


def rect_redondo(w, h, r=0.0, n=3):
    """Contorno (x, y) antihorario de un rectángulo w × h centrado, con esquinas de radio r."""
    if r <= 0:
        return [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    r = min(r, w / 2 - 1e-6, h / 2 - 1e-6)
    pts = []
    for cx, cy, a0 in ((w / 2 - r, -h / 2 + r, -90), (w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def _orejas(pts):
    """Triangula un polígono simple antihorario (recorte de orejas). Devuelve índices (m, 3)."""
    p = np.asarray(pts, dtype=float)
    idx = list(range(len(p)))
    tris = []

    def cruz(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    guardia = 0
    while len(idx) > 3 and guardia < 5000:
        guardia += 1
        hecho = False
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = p[i0], p[i1], p[i2]
            if cruz(a, b, c) <= 1e-14:
                continue
            dentro = False
            for j in idx:
                if j in (i0, i1, i2):
                    continue
                q = p[j]
                if cruz(a, b, q) >= 0 and cruz(b, c, q) >= 0 and cruz(c, a, q) >= 0:
                    dentro = True
                    break
            if not dentro:
                tris.append((i0, i1, i2))
                idx.pop(k)
                hecho = True
                break
        if not hecho:                        # polígono degenerado: se cierra en abanico
            break
    for k in range(1, len(idx) - 1):
        tris.append((idx[0], idx[k], idx[k + 1]))
    return np.array(tris, dtype=np.int64).reshape(-1, 3)


def _normales(P, T, ang=40.0):
    """Normales suaves con ángulo de quiebre, ponderadas por área (las caras planas grandes quedan planas y el
    canto atrapa la luz). Suelda por posición, así las costuras de UV no se notan.
    Devuelve (índice del vértice original, normal, triángulos nuevos)."""
    a, b = P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]
    fn = np.cross(a, b)
    ar = np.linalg.norm(fn, axis=1)
    ok = ar > 1e-13
    T, fn, ar = T[ok], fn[ok], ar[ok]
    m = len(T)
    if m == 0:
        return np.zeros(0, dtype=np.int64), np.zeros((0, 3)), np.zeros((0, 3), dtype=np.int64)
    fu = fn / ar[:, None]
    _, w = np.unique(np.round(P * 2e4).astype(np.int64), axis=0, return_inverse=True)
    wc = w.ravel()[T]
    if ang >= 179:
        acc = np.zeros((wc.max() + 1, 3))
        for k in range(3):
            np.add.at(acc, wc[:, k], fn)
        cn = acc[wc].reshape(-1, 3)
    else:
        cosang = min(math.cos(math.radians(ang)), 1 - 1e-9)                              # con 0° cada cara se reconoce a sí misma (si no, sale negra)
        f = np.repeat(np.arange(m), 3)
        wid = wc.ravel()
        orden = np.argsort(wid, kind="stable")
        cortes = np.flatnonzero(np.diff(wid[orden])) + 1
        cn = np.zeros((3 * m, 3))
        for g in np.split(orden, cortes):
            fs = f[g]
            if len(g) == 1:
                cn[g] = fn[fs]
            else:
                U = fu[fs]
                cn[g] = ((U @ U.T) >= cosang).astype(float) @ fn[fs]
    cn /= np.maximum(np.linalg.norm(cn, axis=1, keepdims=True), 1e-20)
    v = T.ravel()
    clave = np.column_stack([v, np.round(cn * 400).astype(np.int64)])
    _, primero, inv = np.unique(clave, axis=0, return_index=True, return_inverse=True)
    return v[primero], cn[primero], inv.ravel().reshape(-1, 3)


def _hacia_afuera(P, T):
    """Orienta una superficie CERRADA para que sus caras vean hacia afuera (volumen con signo)."""
    vol = np.einsum("ij,ij->i", P[T[:, 0]], np.cross(P[T[:, 1]], P[T[:, 2]])).sum()
    return T[:, [0, 2, 1]] if vol < 0 else T


def _uv_caja(P, N):
    """UV por proyección en caja, en metros (igual que los edificios): sirve para tramas y vetas."""
    eje = np.argmax(np.abs(N), axis=1)
    uv = np.empty((len(P), 2))
    uv[:, 0] = np.where(eje == 0, P[:, 1], P[:, 0])
    uv[:, 1] = np.where(eje == 2, P[:, 1], P[:, 2])
    return uv


# ── La obra: acumula geometría por material ────────────────────────────────────────────────────────────
_HOJAS = None                                                 # azulejos del atlas de la flora (se lee al primer uso)

class Obra:
    """Lienzo de modelado. Cada primitiva agrega triángulos a un material; `en(...)` mueve lo que se dibuje
    dentro; `pon('id', …)` coloca un objeto ya registrado. Todas las primitivas nacen en el origen, +Z arriba."""

    def __init__(self, nombre=""):
        self.nombre = nombre
        self.partes = {}                 # material → dict(P, N, UV, C, I listas, n)
        self._pila = [np.eye(4)]
        self.usados = {}                 # id de objeto → cuántas veces se puso (para el catálogo)
        self.puestos = []                # dónde quedó cada objeto: (id, matriz, {material: (triángulo inicial, cuántos)}); de aquí sale usos.json
        self.ligero = False              # True = versión con menos segmentos (para repisas con decenas de piezas)

    @property
    def fino(self):
        """True mientras se arma la versión que se ve a unos pasos o en la mano: ahí caben la costura, el hilo, la rosca, el canto pulido.
        `if o.fino:` agrega ese detalle; la silueta y los materiales son los mismos de siempre (así el cambio al acercarse no se nota)."""
        return FINO > 1.0

    # — marco —
    @contextlib.contextmanager
    def en(self, x=0.0, y=0.0, z=0.0, rz=0.0, rx=0.0, ry=0.0, s=1.0):
        """Todo lo que se modele dentro del `with` queda trasladado, girado (grados) y escalado."""
        self._pila.append(self._pila[-1] @ _mat4(x, y, z, rz, rx, ry, s))
        try:
            yield self
        finally:
            self._pila.pop()

    @contextlib.contextmanager
    def ligero_en(self):
        """Dentro del `with`, las primitivas usan menos segmentos (piezas repetidas o muy chicas)."""
        antes, self.ligero = self.ligero, True
        try:
            yield self
        finally:
            self.ligero = antes

    def _parte(self, mat):
        if not material_valido(mat):
            raise KeyError(f"material «{mat}» no está en lib.MATERIALES (agrégalo ahí y su receta en materiales.js)")
        return self.partes.setdefault(mat, dict(P=[], N=[], UV=[], C=[], I=[], n=0))

    def _crudo(self, mat, P, N, UV, C, I, M=None):
        """Agrega arreglos ya terminados (posiciones y normales locales), aplicando la transformación actual."""
        M = self._pila[-1] if M is None else M
        R = M[:3, :3]
        P2 = P @ R.T + M[:3, 3]
        N2 = N @ np.linalg.inv(R)
        N2 /= np.maximum(np.linalg.norm(N2, axis=1, keepdims=True), 1e-20)
        if np.linalg.det(R) < 0:
            I = I[:, [0, 2, 1]]
        p = self._parte(mat)
        p["P"].append(P2); p["N"].append(N2); p["UV"].append(UV); p["C"].append(C); p["I"].append(I + p["n"])
        p["n"] += len(P2)

    def malla(self, P, T, mat, color_=None, suave=40.0, uv=None, cerrada=False):
        """Malla libre: P (n, 3), T (m, 3) antihorario visto desde afuera. `suave` = ángulo de quiebre de las
        normales (180 = todo liso, 0 = facetado). `uv` (n, 2) opcional; si falta, proyección en caja en metros.
        `color_`: color, arreglo (n, 3) o función P → (n, 3). `cerrada` corrige sola la orientación."""
        P = np.asarray(P, dtype=float).reshape(-1, 3)
        T = np.asarray(T, dtype=np.int64).reshape(-1, 3)
        if cerrada:
            T = _hacia_afuera(P, T)
        idx, N, T2 = _normales(P, T, suave)
        if len(T2) == 0:
            return
        P2 = P[idx]
        UV = _uv_caja(P2, N) if uv is None else np.asarray(uv, dtype=float)[idx]
        if callable(color_):
            C = np.asarray(color_(P), dtype=float)[idx]
        elif color_ is not None and not isinstance(color_, str) and np.ndim(color_) == 2:
            C = np.asarray(color_, dtype=float)[idx]
        else:
            C = np.tile(color(color_), (len(P2), 1))
        self._crudo(mat, P2, N, UV, C, T2)

    # — hojas escaneadas (atlas de la flora, material «follaje») —
    def follaje(self, azulejo, largo, ancho, a0=35, cae=40, pliegue=0.12, n=4, tinte="#ffffff", desde=0.0):
        """Hoja, fronda o ramita ESCANEADA: nace en el origen, sube en +Y/+Z con inclinación a0 y se dobla `cae` grados
        hasta la punta; `pliegue` la hace canal (V) sobre su nervadura. `azulejo`: nombre en web/mundo/tex/flora/hojas.json;
        `desde` se salta el tallo pintado (0–1)."""
        global _HOJAS
        if _HOJAS is None:
            _HOJAS = json.loads((pathlib.Path(__file__).resolve().parents[2] / "web/mundo/tex/flora/hojas.json").read_text())
        u0, v0, w, h = _HOJAS[azulejo]
        P, UV, y, z, a = [], [], 0.0, 0.0, math.radians(a0)
        for i in range(n + 1):
            t = i / n
            for s in (0.0, 0.5, 1.0):
                e = abs(s - 0.5) * ancho * pliegue * 2 * math.sin(math.pi * min(1, 0.12 + t * 0.88))
                P.append(((s - 0.5) * ancho, y - math.sin(a) * e, z + math.cos(a) * e))
                UV.append((u0 + w * (desde + (1 - desde) * t), v0 + h * s))
            y += largo / n * math.cos(a); z += largo / n * math.sin(a); a -= math.radians(cae / n)
        T = [t for i in range(n) for j in (0, 1) for q in [i * 3 + j] for t in ((q, q + 1, q + 4), (q, q + 4, q + 3))]
        self.malla(P, T, "follaje", tinte, 180, UV)

    # — colocar objetos registrados —
    def pon(self, id_, x=0.0, y=0.0, z=0.0, rz=0.0, rx=0.0, ry=0.0, s=1.0, ligero=False):
        """Coloca un objeto registrado (su origen = su base) en (x, y, z) girado rz grados. `ligero=True` usa su
        versión de menos triángulos (las revoluciones bajan ~40 % de segmentos): para repisas y fondos."""
        ob = construye(id_, ligero or self.ligero)
        M = self._pila[-1] @ _mat4(x, y, z, rz, rx, ry, s)
        antes = {mat: sum(len(i) for i in p["I"]) for mat, p in self.partes.items()}
        arr = ob.arreglos()
        for mat, (P, N, UV, C, I) in arr.items():
            self._crudo(mat, P, N, UV, C, I, M)
        self.puestos.append((id_, M, {mat: (antes.get(mat, 0), len(a[4])) for mat, a in arr.items()}))
        for k, Mk, tramos in ob.puestos:      # lo que ese objeto trae adentro (las botellas de un carrito)
            self.puestos.append((k, M @ Mk, {mat: (antes.get(mat, 0) + i0, n) for mat, (i0, n) in tramos.items()}))
        self.usados[id_] = self.usados.get(id_, 0) + 1
        for k, v in ob.usados.items():
            self.usados[k] = self.usados.get(k, 0) + v
        return ob

    def caja_de(self):
        """Caja envolvente [(xmin, ymin, zmin), (xmax, ymax, zmax)]."""
        ps = [np.vstack(p["P"]) for p in self.partes.values() if p["P"]]
        if not ps:
            return np.zeros(3), np.zeros(3)
        P = np.vstack(ps)
        return P.min(axis=0), P.max(axis=0)

    def arreglos(self):
        """material → (P, N, UV, C, I) ya concatenados."""
        sal = {}
        for mat, p in self.partes.items():
            if p["n"]:
                sal[mat] = (np.vstack(p["P"]), np.vstack(p["N"]), np.vstack(p["UV"]), np.vstack(p["C"]), np.vstack(p["I"]))
        return sal

    def tris(self):
        return int(sum(len(i) for p in self.partes.values() for i in p["I"]))

    # ── Primitivas ──────────────────────────────────────────────────────────────────────────────────
    def revolucion(self, perfil, mat, seg=16, color_=None, suave=50.0, arco_=None, uv=None, sy=1.0):
        """Sólido de revolución alrededor de Z. `perfil` = [(radio, z), …] recorrido de modo que el lado visible
        quede A LA DERECHA del avance: subir por fuera de una botella, bajar por dentro de un vaso, ir del centro
        hacia afuera por DEBAJO de un plato y volver hacia el centro por ARRIBA. Alrededor del eje siempre queda
        liso (las normales son exactas, no promediadas); a lo largo del perfil, los quiebres de más de `suave`
        grados quedan como aristas. `arco_` = (a0, a1) en grados para una revolución parcial (etiquetas, gajos).
        `uv` = (u0, v0, u1, v1): rectángulo del atlas (u corre con el ángulo, v0 arriba del perfil).
        `color_`: color, función P → (n, 3) o un color por punto del perfil (degradados a lo alto)."""
        pf = np.asarray(perfil, dtype=float)
        nv = len(pf)
        if self.ligero and arco_ is None:
            seg = max(6, int(round(seg * 0.62)))
        elif FINO != 1.0 and arco_ is None:
            seg = int(round(seg * FINO))
        d = np.diff(pf, axis=0)
        L = np.linalg.norm(d, axis=1)
        ns = np.stack([d[:, 1], -d[:, 0]], axis=1) / np.maximum(L, 1e-12)[:, None]      # normal (r, z) de cada tramo
        cosq = math.cos(math.radians(suave))
        vs, ini, fin = [], [0] * (nv - 1), [0] * (nv - 1)                               # vértices del perfil: (punto, nr, nz)
        for k in range(nv):
            if k == 0:
                vs.append((0, ns[0])); ini[0] = 0
            elif k == nv - 1:
                vs.append((k, ns[-1])); fin[-1] = len(vs) - 1
            elif L[k - 1] < 1e-9 or L[k] < 1e-9 or float(ns[k - 1] @ ns[k]) >= cosq:
                n = ns[k - 1] + ns[k]
                vs.append((k, n / max(np.linalg.norm(n), 1e-12))); fin[k - 1] = ini[k] = len(vs) - 1
            else:
                vs.append((k, ns[k - 1])); fin[k - 1] = len(vs) - 1
                vs.append((k, ns[k])); ini[k] = len(vs) - 1
        ip = np.array([v[0] for v in vs])
        n2 = np.array([v[1] for v in vs])
        polo = (pf[ip, 0] < 1e-9) & (np.abs(n2[:, 1]) > 0.35)                           # en el eje la normal es vertical
        n2[polo] = np.stack([np.zeros(polo.sum()), np.sign(n2[polo, 1])], axis=1)
        K = len(vs)
        a0, a1 = (0.0, 360.0) if arco_ is None else arco_
        ang = np.radians(a0 + (a1 - a0) * np.arange(seg + 1) / seg)
        ca, sa = np.cos(ang), np.sin(ang)
        r, z = pf[ip, 0][:, None], pf[ip, 1][:, None]
        P = np.stack([r * ca, sy * r * sa, np.broadcast_to(z, (K, seg + 1))], axis=-1).reshape(-1, 3)
        nr, nz = n2[:, 0][:, None], n2[:, 1][:, None]
        N = np.stack([nr * ca, nr * sa / sy, np.broadcast_to(nz, (K, seg + 1))], axis=-1).reshape(-1, 3)
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-20)
        i0, i1 = np.array(ini)[:, None], np.array(fin)[:, None]
        j = np.arange(seg)[None, :]
        A, B, C, D = i0 * (seg + 1) + j, i0 * (seg + 1) + j + 1, i1 * (seg + 1) + j + 1, i1 * (seg + 1) + j
        T = np.concatenate([np.stack([A, B, C], -1).reshape(-1, 3), np.stack([A, C, D], -1).reshape(-1, 3)])
        area = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1)
        T = T[area > 1e-13]
        if len(T) == 0:
            return
        if uv is not None:
            largo = np.concatenate([[0], np.cumsum(L)])[ip]
            v = 1 - largo / max(largo[-1], 1e-12)
            u = np.arange(seg + 1) / seg
            UV = np.stack([np.broadcast_to(uv[0] + (uv[2] - uv[0]) * u, (K, seg + 1)),
                           np.broadcast_to((uv[1] + (uv[3] - uv[1]) * v)[:, None], (K, seg + 1))], axis=-1).reshape(-1, 2)
        else:
            UV = _uv_caja(P, N)
        if callable(color_):
            Cc = np.asarray(color_(P), dtype=float)
        elif isinstance(color_, (list, tuple)) and len(color_) == nv and (isinstance(color_[0], str) or np.ndim(color_[0]) == 1):
            Cc = np.repeat(np.array([color(c) for c in color_])[ip], seg + 1, axis=0)
        else:
            Cc = np.tile(color(color_), (len(P), 1))
        self._crudo(mat, P, N, UV, Cc, T)

    def cilindro(self, r, h, mat, seg=12, color_=None, r2=None, bisel=0.0, fondo=False, tapa=True, sy=1.0):
        """Cilindro o cono truncado de pie (base r, boca r2), con canto biselado opcional. Sin fondo por omisión."""
        r2 = r if r2 is None else r2
        pf = [(0, 0), (r, 0)] if fondo else [(r, 0)]
        if bisel > 0 and tapa:
            pf += [(r2, h - bisel), (r2 - bisel, h), (0, h)]
        else:
            pf += [(r2, h)] + ([(0, h)] if tapa else [])
        self.revolucion(pf, mat, seg, color_, suave=50, sy=sy)

    def esfera(self, r, mat, seg=10, anillos=6, color_=None, sx=1.0, sy=1.0, sz=1.0, z=None):
        """Esfera o elipsoide apoyado en el piso (centro a la altura r·sz, o en `z`)."""
        anillos = int(round(anillos * (1 + (FINO - 1) * 0.6)))
        zc = r * sz if z is None else z
        pf = [(r * math.sin(PI * i / anillos) * sx, zc - r * sz * math.cos(PI * i / anillos)) for i in range(anillos + 1)]
        pf[0], pf[-1] = (0, pf[0][1]), (0, pf[-1][1])
        self.revolucion(pf, mat, seg, color_, suave=180, sy=sy / sx)

    def caja(self, dx, dy, dz, mat, color_=None, r=0.0, suave=50.0):
        """Caja de dx × dy × dz centrada en X e Y, apoyada en z = 0. Con r > 0 los cantos van matados (caja suave)."""
        hx, hy = dx / 2, dy / 2
        if r <= 0:
            P = np.array([(sx * hx, sy * hy, z) for z in (0, dz) for sy in (-1, 1) for sx in (-1, 1)], dtype=float)
            Q = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
            P2, T = [], []
            for q in Q:                          # caras separadas: aristas vivas
                n = len(P2)
                P2 += [P[k] for k in q]
                T += [(n, n + 1, n + 2), (n, n + 2, n + 3)]
            self.malla(np.array(P2), T, mat, color_, 0)
            return
        r = min(r, hx * 0.98, hy * 0.98, dz / 2 * 0.98)
        hz = dz / 2
        pts, T = {}, []

        def p(eje, s):                           # punto de la esquina `s` sobre la cara perpendicular a `eje`
            k = (eje, s)
            if k not in pts:
                v = [s[0] * (hx - r), s[1] * (hy - r), s[2] * (hz - r)]
                v[eje] = s[eje] * (hx, hy, hz)[eje]
                pts[k] = (len(pts), v)
            return pts[k][0]

        sg = (-1, 1)
        for eje in range(3):                     # seis caras
            o1, o2 = [e for e in range(3) if e != eje]
            for s0 in sg:
                c = []
                for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    s = [0, 0, 0]; s[eje], s[o1], s[o2] = s0, a, b
                    c.append(p(eje, tuple(s)))
                T += [(c[0], c[1], c[2]), (c[0], c[2], c[3])]
        for eje in range(3):                     # doce chaflanes de arista
            o1, o2 = [e for e in range(3) if e != eje]
            for a in sg:
                for b in sg:
                    s_ = [0, 0, 0]; s_[o1], s_[o2] = a, b
                    q = []
                    for cara, se in ((o1, -1), (o1, 1), (o2, 1), (o2, -1)):
                        s = list(s_); s[eje] = se
                        q.append(p(cara, tuple(s)))
                    T += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
        for sx in sg:                            # ocho esquinas
            for sy in sg:
                for sz in sg:
                    T.append((p(0, (sx, sy, sz)), p(1, (sx, sy, sz)), p(2, (sx, sy, sz))))
        P = np.array([v for _, v in sorted(pts.values())], dtype=float)
        T = np.array(T)
        n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
        mal = np.einsum("ij,ij->i", n, P[T].mean(axis=1)) < 0
        T[mal] = T[mal][:, [0, 2, 1]]
        P[:, 2] += hz
        self.malla(P, T, mat, color_, suave)

    def extrusion(self, contorno, h, mat, color_=None, bisel=0.0, fondo=False, uv=None, suave=40.0):
        """Prisma: `contorno` [(x, y), …] antihorario, levantado de z = 0 a h. `bisel` mata el canto de arriba.
        `uv` = (u0, v0, u1, v1) proyecta la cara superior a un rectángulo del atlas. Sin fondo por omisión."""
        c = np.asarray(contorno, dtype=float)
        n = len(c)
        tri = _orejas(c)
        capas = [(c, 0.0)]
        if bisel > 0:
            ant, sig = np.roll(c, 1, axis=0), np.roll(c, -1, axis=0)
            d1, d2 = c - ant, sig - c
            d1 /= np.maximum(np.linalg.norm(d1, axis=1, keepdims=True), 1e-12)
            d2 /= np.maximum(np.linalg.norm(d2, axis=1, keepdims=True), 1e-12)
            nor = np.stack([d1[:, 1] + d2[:, 1], -(d1[:, 0] + d2[:, 0])], axis=1)
            nor /= np.maximum(np.linalg.norm(nor, axis=1, keepdims=True), 1e-12)
            capas += [(c, h - bisel), (c - nor * bisel, h)]
        else:
            capas += [(c, h)]
        P = np.vstack([np.column_stack([cc, np.full(n, z)]) for cc, z in capas])
        T = []
        for k in range(len(capas) - 1):
            for i in range(n):
                j = (i + 1) % n
                a, b, c2, d = k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i
                T += [(a, b, c2), (a, c2, d)]
        base = (len(capas) - 1) * n
        ntop = len(P)
        P = np.vstack([P, P[base:base + n]])                       # tapa con vértices propios (UV y arista viva)
        T = np.array(T + [(ntop + a, ntop + b, ntop + c2) for a, b, c2 in tri] + ([(a, c2, b) for a, b, c2 in tri] if fondo else []))
        UV = None
        if uv is not None:
            lo, hi = c.min(axis=0), c.max(axis=0)
            f = (P[:, :2] - lo) / np.maximum(hi - lo, 1e-12)
            UV = np.column_stack([uv[0] + (uv[2] - uv[0]) * f[:, 0], uv[3] + (uv[1] - uv[3]) * f[:, 1]])
        self.malla(P, T, mat, color_, suave, UV)

    def lamina(self, w, h, mat, color_=None, uv=None, nx=1, ny=1, f=None, doble=False, suave=180.0):
        """Hoja plana de w × h en el plano XY (ve hacia +Z), centrada. `uv` = rectángulo del atlas (arriba de la
        imagen = +Y). `f(x, y) → z` la deforma (necesita nx, ny > 1). `doble` agrega la cara de abajo."""
        xs, ys = np.linspace(-w / 2, w / 2, nx + 1), np.linspace(-h / 2, h / 2, ny + 1)
        X, Y = np.meshgrid(xs, ys, indexing="xy")
        Z = np.zeros_like(X) if f is None else np.vectorize(f)(X, Y)
        P = np.stack([X, Y, Z], -1).reshape(-1, 3)
        i, j = np.meshgrid(np.arange(ny), np.arange(nx), indexing="ij")
        A, B, C, D = i * (nx + 1) + j, i * (nx + 1) + j + 1, (i + 1) * (nx + 1) + j + 1, (i + 1) * (nx + 1) + j
        T = np.concatenate([np.stack([A, B, C], -1).reshape(-1, 3), np.stack([A, C, D], -1).reshape(-1, 3)])
        UV = None
        if uv is not None:
            fu, fv = (P[:, 0] + w / 2) / w, (P[:, 1] + h / 2) / h
            UV = np.column_stack([uv[0] + (uv[2] - uv[0]) * fu, uv[3] + (uv[1] - uv[3]) * fv])
        self.malla(P, T, mat, color_, suave, UV)
        if doble:
            self.malla(P, T[:, [0, 2, 1]], mat, color_, suave, UV)

    def rejilla(self, f, nu, nv, mat, color_=None, suave=180.0, cierra_u=False, voltea=False, uv=None, cerrada=False):
        """Superficie paramétrica f(u, v) → (x, y, z) con u, v en 0..1 (hojas, gajos, panes, telas a medida)."""
        us, vs = np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1)
        P = np.array([f(u, v) for v in vs for u in us], dtype=float)
        i, j = np.meshgrid(np.arange(nv), np.arange(nu), indexing="ij")
        A, B, C, D = i * (nu + 1) + j, i * (nu + 1) + j + 1, (i + 1) * (nu + 1) + j + 1, (i + 1) * (nu + 1) + j
        T = np.concatenate([np.stack([A, B, C], -1).reshape(-1, 3), np.stack([A, C, D], -1).reshape(-1, 3)])
        if voltea:
            T = T[:, [0, 2, 1]]
        UV = None
        if uv is not None:
            U, V = np.meshgrid(us, vs, indexing="xy")
            UV = np.column_stack([uv[0] + (uv[2] - uv[0]) * U.ravel(), uv[3] + (uv[1] - uv[3]) * V.ravel()])
        self.malla(P, T, mat, color_, suave, UV, cerrada=cerrada)

    def tubo(self, camino, r, mat, seg=6, color_=None, tapas=True, cerrado=False, aplasta=1.0, suave=60.0):
        """Tubo a lo largo de una poligonal 3D (asas, alambres, percheros, tallos). `r` escalar o uno por punto;
        `aplasta` < 1 lo vuelve cinta ovalada; `cerrado` une el final con el principio (aros)."""
        seg = int(round(seg * (1 + (FINO - 1) * 0.6)))
        c = np.asarray(camino, dtype=float)
        n = len(c)
        rs = np.full(n, r, dtype=float) if np.isscalar(r) else np.asarray(r, dtype=float)
        tg = np.empty_like(c)
        if cerrado:
            tg = np.roll(c, -1, axis=0) - np.roll(c, 1, axis=0)
        else:
            tg[1:-1] = c[2:] - c[:-2]; tg[0] = c[1] - c[0]; tg[-1] = c[-1] - c[-2]
        tg /= np.maximum(np.linalg.norm(tg, axis=1, keepdims=True), 1e-12)
        ref = np.array([0, 0, 1.0]) if abs(tg[0][2]) < 0.9 else np.array([1.0, 0, 0])
        u = np.cross(ref, tg[0]); u /= np.linalg.norm(u)
        P = []
        for k in range(n):                       # marco transportado: sin torceduras
            u = u - tg[k] * np.dot(u, tg[k]); u /= max(np.linalg.norm(u), 1e-12)
            v = np.cross(tg[k], u)
            for s in range(seg):
                a = 2 * PI * s / seg
                P.append(c[k] + rs[k] * (math.cos(a) * u * aplasta + math.sin(a) * v))
        T = []
        for k in range(n if cerrado else n - 1):
            k2 = (k + 1) % n
            for s in range(seg):
                s2 = (s + 1) % seg
                a, b, c2, d = k * seg + s, k * seg + s2, k2 * seg + s2, k2 * seg + s
                T += [(a, b, c2), (a, c2, d)]
        if tapas and not cerrado:
            for k, cen in ((0, c[0]), (n - 1, c[-1])):
                ic = len(P); P.append(cen)
                for s in range(seg):
                    T.append((ic, k * seg + s, k * seg + (s + 1) % seg))
        P, T = np.array(P), np.array(T)
        self.malla(P, T, mat, color_, suave, cerrada=tapas or cerrado)

    def barrido(self, estaciones, mat, k=2, color_=None, suave=70.0):
        """Pieza alargada sobre el eje Y con sección de lenteja: cubiertos, hojas de cuchillo, espátulas, remos.
        `estaciones` = [(y, z, medio_ancho, espesor[, comba[, cx]]), …]: en cada y, la altura del eje, el medio ancho
        en X, el espesor, la «comba» (hundimiento del centro: > 0 hace cuenco de cuchara) y el centro en X.
        k = puntos por lado (2 = rombo; 1 = cinta plana sin espesor, de dos caras)."""
        E = [tuple(e) + (0.0,) * (6 - len(e)) for e in estaciones]
        P = []
        m = 2 * k
        for y, z, w, t, cb, cx in E:
            xs = [-w + 2 * w * i / k for i in range(k + 1)]
            q = [((x / w) ** 2 if w > 0 else 1.0) for x in xs]
            arr = [(cx + x, y, z + (t / 2) * math.sqrt(max(0.0, 1 - f)) - cb * (1 - f)) for x, f in zip(xs, q)]
            aba = [(cx + x, y, z - (t / 2) * math.sqrt(max(0.0, 1 - f)) - cb * (1 - f)) for x, f in list(zip(xs, q))[-2:0:-1]]
            P += arr + aba
        T = []
        for e in range(len(E) - 1):
            for s in range(m):
                s2 = (s + 1) % m
                a, b, c2, d = e * m + s, e * m + s2, (e + 1) * m + s2, (e + 1) * m + s
                T += [(a, b, c2), (a, c2, d)]
        if k > 1:
            for e in (0, len(E) - 1):
                ic = len(P); P.append((E[e][5], E[e][0], E[e][1] - E[e][4]))
                for s in range(m):
                    T.append((ic, e * m + s, e * m + (s + 1) % m))
        self.malla(np.array(P, dtype=float), np.array(T), mat, color_, suave, cerrada=k > 1)

    def cinta(self, camino, ancho, grosor, mat, color_=None, suave=60.0):
        """Banda con grosor que sigue una poligonal [(y, z), …] en el plano YZ y se extiende ±ancho/2 en X:
        la base de toda tela doblada o enrollada (servilletas, toallas, manteles doblados, cinturones, correas)."""
        c = np.asarray(camino, dtype=float)
        n = len(c)
        tg = np.empty_like(c)
        tg[1:-1] = c[2:] - c[:-2]; tg[0] = c[1] - c[0]; tg[-1] = c[-1] - c[-2]
        tg /= np.maximum(np.linalg.norm(tg, axis=1, keepdims=True), 1e-12)
        nor = np.stack([-tg[:, 1], tg[:, 0]], axis=1)
        an = np.full(n, ancho, dtype=float) if np.isscalar(ancho) else np.asarray(ancho, dtype=float)
        arr, aba = c + nor * grosor / 2, c - nor * grosor / 2
        P = []
        for k in range(n):                       # 4 vértices por estación: arriba −x, arriba +x, abajo +x, abajo −x
            P += [(-an[k] / 2, arr[k][0], arr[k][1]), (an[k] / 2, arr[k][0], arr[k][1]), (an[k] / 2, aba[k][0], aba[k][1]), (-an[k] / 2, aba[k][0], aba[k][1])]
        T = []
        for k in range(n - 1):
            for s in range(4):
                s2 = (s + 1) % 4
                a, b, c2, d = k * 4 + s, k * 4 + s2, (k + 1) * 4 + s2, (k + 1) * 4 + s
                T += [(a, b, c2), (a, c2, d)]
        for k in (0, n - 1):
            T += [(k * 4, k * 4 + 1, k * 4 + 2), (k * 4, k * 4 + 2, k * 4 + 3)]
        self.malla(np.array(P, dtype=float), np.array(T), mat, color_, suave, cerrada=True)

    # ── Telas ───────────────────────────────────────────────────────────────────────────────────────
    def doblada(self, ancho, largo, capas, grosor, mat, color_=None, holgura=0.0015, lomo=5):
        """Tela doblada en acordeón: `capas` capas de `grosor` apiladas, con los dobleces redondos a la vista en
        ±Y (toallas en repisa, servilletas, sábanas, playeras). Ocupa ancho (X) × largo (Y) × capas·grosor."""
        r = grosor / 2 + holgura / 2
        pts = []
        for k in range(capas):
            z = grosor / 2 + k * (grosor + holgura)
            y0, y1 = -largo / 2 + r, largo / 2 - r
            ida = k % 2 == 0
            a, b = (y0, y1) if ida else (y1, y0)
            if k == 0:
                a = -largo / 2
            if k == capas - 1:                                          # la última capa queda un poco corta, como en la vida
                b = (largo / 2 - 0.006) if ida else -(largo / 2 - 0.006)
            pts += [(a, z), (b, z)]
            if k < capas - 1:                                           # doblez de media caña hacia la capa siguiente
                cy, s = b, (1 if ida else -1)
                for i in range(1, lomo):
                    t = PI * i / lomo
                    pts.append((cy + s * r * math.sin(t), z + r * (1 - math.cos(t))))
        self.cinta(pts, ancho, grosor, mat, color_)

    def rollo(self, r, largo, mat, color_=None, grosor=None, vueltas=2.5, seg=10):
        """Tela enrollada (toalla de alberca, tapete de yoga, servilleta en aro): espiral a la vista en los extremos.
        Queda acostada a lo largo de X, apoyada en z = 0."""
        g = grosor or r / (vueltas + 1.1)
        n = int(vueltas * seg)
        pts = []
        for i in range(n + 1):
            t = i / n
            rr = g * 0.6 + (r - g / 2 - g * 0.6) * t
            a = 2 * PI * vueltas * t - PI / 2 - 2 * PI * vueltas
            pts.append((rr * math.cos(a), r + rr * math.sin(a)))
        self.cinta(pts, largo, g, mat, color_, suave=80)

    def colgada(self, ancho, alto, mat, color_=None, pliegues=3, fondo=0.012, sep=0.02, atras=None, nv=4):
        """Tela colgada de una barra que pasa por el origen a lo largo de X: cae `alto` por el frente (+Y) y `atras`
        por detrás (por omisión, lo mismo), con pliegues que se abren hacia abajo (toallas en toallero, mantas)."""
        atras = alto if atras is None else atras
        nu = max(2, pliegues * 4)

        def hoja(lado, caida):
            def f(u, v):
                x = (u - 0.5) * ancho * (1 - 0.04 * v * math.sin(u * PI))
                onda = math.sin(u * pliegues * 2 * PI + lado) * fondo * (0.25 + 0.75 * v)
                return (x, lado * (sep / 2 + max(onda, 0.0)), -caida * v)
            return f
        self.rejilla(hoja(1, alto), nu, nv, mat, color_)
        self.rejilla(hoja(-1, atras), nu, nv, mat, color_, voltea=True)
        self.rejilla(lambda u, v: ((u - 0.5) * ancho, sep / 2 * math.cos(PI * v), sep / 2 * math.sin(PI * v)), nu, 3, mat, color_, voltea=True)   # el lomo sobre la barra

    def cojin(self, ancho, fondo, alto, mat, color_=None, n=6, pico=0.35):
        """Cojín o almohada inflada: plano en los bordes, gordo al centro, con las cuatro esquinas en pico."""
        def cara(signo):
            def f(u, v):
                a, b = 2 * u - 1, 2 * v - 1
                infla = (1 - a ** 4) ** 0.5 * (1 - b ** 4) ** 0.5
                k = 1 - pico * 0.12 * (1 - abs(a)) * (1 - abs(b)) - 0.05 * (1 - abs(a * b))
                return (a * ancho / 2 * k, b * fondo / 2 * k, alto / 2 + signo * alto / 2 * infla)
            return f
        self.rejilla(cara(1), n, n, mat, color_)
        self.rejilla(cara(-1), n, n, mat, color_, voltea=True)

    def mullido(self, dx, dy, dz, mat, color_=None, r=0.02, n=(3, 3, 1), infla=0.0, arruga=0.0, semilla=0, fondo=True, forma=None):
        """Bulto blando de dx × dy × dz con los cantos redondos, apoyado en z = 0: toallas gruesas, almohadas, mantas
        dobladas, batas, pantuflas, jabones. `infla` = panza (m) al centro de las caras grandes, `arruga` = amplitud (m)
        de ondas suaves en la tela, `n` = tramos por eje, `forma(P) → P` lo deforma al final (curvar, torcer, afilar)."""
        h = np.array([dx, dy, dz], dtype=float) / 2
        r = min(r, *(h * 0.98))
        if self.ligero:
            n = tuple(max(1, int(round(k * 0.6))) for k in n)
        ejes = [np.concatenate([[-h[k]], np.linspace(-h[k] + r, h[k] - r, n[k] + 1), [h[k]]]) for k in range(3)]
        pts, tris, base = [], [], 0
        for eje in range(3):
            o1, o2 = [(1, 2), (2, 0), (0, 1)][eje]
            A, B = np.meshgrid(ejes[o1], ejes[o2], indexing="ij")
            na, nb = A.shape
            for s in (-1, 1):
                if eje == 2 and s < 0 and not fondo:
                    continue
                Q = np.zeros((na * nb, 3))
                Q[:, eje], Q[:, o1], Q[:, o2] = s * h[eje], A.ravel(), B.ravel()
                i, j = np.meshgrid(np.arange(na - 1), np.arange(nb - 1), indexing="ij")
                a, b, c, d = i * nb + j, (i + 1) * nb + j, (i + 1) * nb + j + 1, i * nb + j + 1
                t = np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)])
                pts.append(Q); tris.append((t if s > 0 else t[:, [0, 2, 1]]) + base); base += len(Q)
        P, T = np.vstack(pts), np.vstack(tris)
        dentro = np.clip(P, -(h - r), h - r)
        q = P - dentro
        P = dentro + q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-12) * r
        u = P / h
        if infla:
            for e in range(3):
                o1, o2 = [(1, 2), (2, 0), (0, 1)][e]
                if h[e] <= min(h) * 1.6:                    # sólo se inflan las caras grandes (las del eje delgado)
                    P[:, e] += np.sign(u[:, e]) * np.abs(u[:, e]) ** 2 * infla * (1 - np.clip(np.abs(u[:, o1]), 0, 1) ** 2.5) * (1 - np.clip(np.abs(u[:, o2]), 0, 1) ** 2.5)
        if arruga:
            k = 2 * PI / max(0.06, 0.22 * max(dx, dy))
            f = semilla * 1.7
            P[:, 2] += arruga * u[:, 2] * (np.sin(P[:, 0] * k + f) * 0.6 + np.sin(P[:, 1] * k * 1.3 + f * 2.1 + P[:, 0] * k * 0.5) * 0.4)
            P[:, 0] += arruga * 0.6 * np.sin(P[:, 1] * k * 0.9 + f) * u[:, 0]
        P[:, 2] += h[2]
        if forma is not None:
            P = np.asarray(forma(P), dtype=float)
        self.malla(P, T, mat, color_, 180)

    def manto(self, ancho, largo, caida, mat, color_=None, pie=None, nu=26, nv=22, relieve=None, vuelo=0.03, ondas=0.010, semilla=0, r=0.05):
        """Tela tendida sobre un colchón (edredón, colcha, sábana, manta al pie): tapa de `ancho` (X) × `largo` (Y) en z = 0
        que cae `caida` por los dos lados y `pie` por el extremo +Y (None = no cae). `relieve(x, y) → m` levanta la tapa
        (arrugas, acolchado). La cabecera queda en −Y; el centro de la tapa, en el origen."""
        W, L = ancho / 2, largo / 2
        Lp = 0.0 if pie is None else pie

        def tramo(m, c, k):                               # posiciones con más puntos en el doblez
            return np.concatenate([np.linspace(-m, m, k + 1), [m + r * 0.5, m + r * 1.2], np.linspace(m + r * 1.2, m + c, 4)[1:]]) if c else np.linspace(-m, m, k + 1)
        su = tramo(W, caida, nu)
        su = np.concatenate([-su[::-1][:len(su) - nu - 1], su])
        sv = tramo(L, Lp, nv)

        def baja(e):                                       # e = tela que pasó del borde → (hacia afuera, hacia abajo)
            if e <= 0:
                return 0.0, 0.0
            a = min(e / r, PI / 2) if r else PI / 2
            return r * math.sin(a), r * (1 - math.cos(a)) + max(0.0, e - r * PI / 2)
        P = []
        for t in sv:
            for s in su:
                ex, ey = max(abs(s) - W, 0.0), max(t - L, 0.0)
                ox, dx_ = baja(ex); oy, dy_ = baja(ey)
                x, y, z = math.copysign(min(abs(s), W) + ox - r, s) if ex else s * (W - r) / W, min(t, L) + (oy - r if ey else -r * max(0.0, t / L) if Lp else 0.0), -max(dx_, dy_)
                k = min(1.0, max(ex, ey) / max(caida, Lp, 1e-6))
                if ex:
                    x += math.copysign(k * (vuelo * 0.5 + ondas * (1 + math.sin(t * 15 + semilla) + 0.6 * math.sin(t * 31 + s + semilla * 2))), s)
                if ey:
                    y += k * (vuelo * 0.5 + ondas * (1 + math.sin(s * 13 + semilla * 1.3)))
                if relieve is not None and not (ex or ey):
                    borde = min(1.0, (W - abs(s)) / 0.12) * (min(1.0, (L - t) / 0.12) if Lp else 1.0)
                    z += relieve(s, t) * max(0.0, borde)
                P.append((x, y, z))
        n = len(su)
        i, j = np.meshgrid(np.arange(len(sv) - 1), np.arange(n - 1), indexing="ij")
        a, b, c, d = i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j
        T = np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)])
        self.malla(np.array(P), T, mat, color_, 180)

    def drapeado(self, r, caida, mat, color_=None, ondas=9, seg=36, vuelo=0.03, sy=1.0):
        """Mantel sobre mesa redonda (u ovalada con sy): tapa plana y faldón con ondas que se abren hacia abajo."""
        self.revolucion([(r, 0), (0, 0)], mat, seg, color_, suave=180, sy=sy)

        def f(u, v):
            a = 2 * PI * u
            rr = r + (vuelo * (0.5 + 0.5 * math.sin(a * ondas)) + 0.004) * v ** 0.7
            return (rr * math.cos(a), sy * rr * math.sin(a), -caida * v)
        self.rejilla(f, seg, 3, mat, color_, voltea=True)


# ── Registro de objetos y conjuntos ────────────────────────────────────────────────────────────────────
OBJETOS = {}         # id → dict(f, nombre, familia, sub, medidas, donde, max_tris, v)
CONJUNTOS = {}       # id → dict(f, nombre, familia, variantes, radio, esencial, donde)
_cache = {}
_cache_fino = {}                               # {finura: lo mismo, ya con más lados}


def _familia_de(f):
    """La familia sale del nombre del archivo: familias/mesa.py y familias/mesa_bar.py son de la familia «mesa»."""
    return f.__module__.rsplit(".", 1)[-1].split("_")[0]


def objeto(id_, nombre, sub="", medidas=None, donde="", max_tris=None, v=1, familia=None, vivo=False):
    """Registra un tipo de objeto. La función recibe una Obra vacía y modela el objeto en el origen (base en z = 0,
    frente hacia +Y). `medidas` = (ancho X, fondo Y, alto Z) reales en metros: la fábrica avisa si lo modelado no
    coincide. `sub` = subfamilia para el catálogo. `donde` = dónde va. `v` = versión (súbela al mejorarlo).
    `vivo` = no lo modela Python: aquí sólo se aparta su lugar (usos.json) y lo dibuja la web (las bebidas, que van bajando; la comida, que se va acabando)."""
    def deco(f):
        if id_ in OBJETOS:
            raise KeyError(f"objeto repetido: {id_}")
        OBJETOS[id_] = dict(f=f, nombre=nombre, familia=familia or _familia_de(f), sub=sub, medidas=medidas, donde=donde, max_tris=max_tris, v=v, vivo=vivo)
        return f
    return deco


def conjunto(id_, nombre, variantes="A", radio=35.0, esencial=False, donde="", familia=None, tarde=False):
    """Registra un conjunto: un arreglo de objetos en un marco local, que la web coloca en cada ancla `conjunto`
    con ese id. La función recibe (obra, variante). `radio` = distancia (m) a la que se deja de dibujar;
    `esencial` = se dibuja también en calidad baja; `tarde` = se baja hasta que el visitante ya entró (para lo
    pesado que está cerca de la llegada: así no alarga la entrada)."""
    def deco(f):
        if id_ in CONJUNTOS:
            raise KeyError(f"conjunto repetido: {id_}")
        CONJUNTOS[id_] = dict(f=f, nombre=nombre, familia=familia or _familia_de(f), variantes=list(variantes), radio=radio, esencial=esencial, tarde=tarde, donde=donde)
        return f
    return deco


FINO = 1.0                                     # más de 1 = se está armando la versión fina: redondos con más lados y `o.fino` en True


def construye_fina(id_, por=2.0, tope=2600):
    """La misma pieza del catálogo con los redondos más lisos: en la mano se ve a 25 cm, no a dos metros."""
    global FINO, _cache
    antes = _cache
    FINO, _cache = por, _cache_fino.setdefault(por, {})
    try:
        o = construye(id_)
    finally:
        FINO, _cache = 1.0, antes
    return o if o.tris() <= tope else construye(id_)


def conjunto_fino(id_, var, por=2.5):
    """El conjunto como se ve a unos pasos (modelos/objetos/fino/): lo baja y lo enseña capa_objetos.js sólo junto a la cámara."""
    global FINO, _cache
    antes = _cache
    FINO, _cache = por, _cache_fino.setdefault(por, {})
    try:
        return construye_conjunto(id_, var)
    finally:
        FINO, _cache = 1.0, antes


def construye(id_, ligero=False):
    """Obra terminada de un objeto registrado (se modela una sola vez por versión)."""
    k = (id_, bool(ligero))
    if k not in _cache:
        if id_ not in OBJETOS:
            raise KeyError(f"no existe el objeto «{id_}»")
        o = Obra(id_)
        o.ligero = bool(ligero)
        OBJETOS[id_]["f"](o)
        _cache[k] = o
    return _cache[k]


def construye_conjunto(id_, var):
    o = Obra(f"{id_}.{var}")
    CONJUNTOS[id_]["f"](o, var)
    return o


# ── Atlas de impresos: etiquetas, menús, números de mesa, letreros… (uno por familia) ──────────────────
_FUENTES = {
    "serif": ["/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"],
    "serif_b": ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"],
    "sans": ["/usr/share/fonts/opentype/inter/Inter-Regular.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
    "sans_b": ["/usr/share/fonts/opentype/inter/Inter-Bold.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
    "libro": ["/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"],
    "libro_b": ["/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"],
    "libro_i": ["/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"],
    "cursiva": ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf", "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"],
}


def fuente(estilo="serif", px=16):
    from PIL import ImageFont
    for ruta in _FUENTES.get(estilo, []):
        if pathlib.Path(ruta).exists():
            return ImageFont.truetype(ruta, px)
    return ImageFont.load_default(px)


class Atlas:
    """Una imagen por familia (`impreso_<familia>.webp`) con todas sus piezas impresas. Cada celda se declara con
    nombre, tamaño en pixeles y una función que la pinta con pillow; `uv(nombre)` da su rectángulo para pasarlo
    al parámetro `uv=` de lamina / extrusion / revolucion. Las celdas se acomodan en el orden en que se declaran:
    agrega las nuevas AL FINAL para no mover las anteriores. `nitidez=2`: el mismo acomodo con el doble de puntos (quien pinta recibe w y h ya
    crecidos, así que dibuja en proporción a ellos) y las líneas suavizadas."""

    def __init__(self, familia, lado=1024, nitidez=1):
        self.familia, self.lado, self.nitidez = familia, lado, nitidez
        self.material = f"impreso_{familia}"
        self.celdas = {}
        self._x = self._y = self._alto = 2
        self._filas = []                                      # filas cerradas: [dónde acaba, y, alto]

    def celda(self, nombre, w, h, pinta):
        if nombre in self.celdas:
            raise KeyError(f"celda repetida: {nombre}")
        if self._x + w + 2 > self.lado:
            self._filas.append([self._x, self._y, self._alto])
            self._x, self._y, self._alto = 2, self._y + self._alto + 4, 0
        if self._y + h + 2 > self.lado:                       # ya no cabe otra fila: se busca hueco al final de las que ya están, sin mover nada
            hueco = min((f for f in self._filas if f[0] + w + 2 <= self.lado and f[2] >= h), key=lambda f: f[2], default=None)
            if not hueco:
                raise ValueError(f"el atlas de {self.familia} se llenó: sube `lado` o achica celdas")
            self.celdas[nombre] = (hueco[0], hueco[1], w, h, pinta)
            hueco[0] += w + 4
            return nombre
        self.celdas[nombre] = (self._x, self._y, w, h, pinta)
        self._x += w + 4
        self._alto = max(self._alto, h)
        return nombre

    def uv(self, nombre):
        x, y, w, h, _ = self.celdas[nombre]
        L = self.lado
        return ((x + 0.5) / L, (y + 0.5) / L, (x + w - 0.5) / L, (y + h - 0.5) / L)

    def guarda(self):
        from PIL import Image, ImageDraw
        k = self.nitidez
        im = Image.new("RGB", (self.lado * k, self.lado * k), (236, 230, 216))
        for nombre, (x, y, w, h, pinta) in self.celdas.items():
            x, y, w, h, q = x * k, y * k, w * k, h * k, 2 if k > 1 else 1
            c = Image.new("RGB", (w * q, h * q), (240, 236, 226))
            pinta(ImageDraw.Draw(c), w * q, h * q)
            if q > 1:
                c = c.resize((w, h), Image.LANCZOS)
            im.paste(c.resize((w + 4, h + 4)), (x - 2, y - 2))          # sangrado: el filtrado no jala el vecino
            im.paste(c, (x, y))
        SAL.mkdir(parents=True, exist_ok=True)
        ruta = SAL / f"{self.material}.webp"
        im.save(ruta, "WEBP", quality=88, method=6)
        return ruta


def texto_centrado(d, cx, y, txt, f, fill):
    """Texto centrado en cx (ayuda para pintar celdas del atlas)."""
    w = d.textlength(txt, font=f)
    d.text((cx - w / 2, y), txt, font=f, fill=fill)


# ── Escritor de GLB ────────────────────────────────────────────────────────────────────────────────────
def escribe_glb(ruta, nodos):
    """nodos = [(nombre, {material: (P, N, UV, C, I)})] → un GLB con un nodo por entrada y una primitiva por
    material. Sin texturas: los materiales van por NOMBRE y la web les da su aspecto (js/materiales.js)."""
    binario = bytearray()
    vistas, accs, mats, meshes, nodes = [], [], {}, [], []

    def vista(datos, target):
        while len(binario) % 4:
            binario.append(0)
        vistas.append(dict(buffer=0, byteOffset=len(binario), byteLength=len(datos), target=target))
        binario.extend(datos)
        return len(vistas) - 1

    def acc(arr, tipo, comp, target, normalizado=False, minmax=False):
        a = dict(bufferView=vista(arr.tobytes(), target), componentType=comp, count=int(arr.shape[0]) if arr.ndim > 1 else int(arr.size), type=tipo)
        if normalizado:
            a["normalized"] = True
        if minmax:
            a["min"], a["max"] = [float(x) for x in arr.min(axis=0)], [float(x) for x in arr.max(axis=0)]
        accs.append(a)
        return len(accs) - 1

    for nombre, partes in nodos:
        prims = []
        for mat in sorted(partes):
            P, N, UV, C, I = partes[mat]
            if not len(I):
                continue
            yup = lambda a: np.column_stack([a[:, 0], a[:, 2], -a[:, 1]]).astype(np.float32)   # Z arriba → Y arriba
            at = dict(POSITION=acc(yup(P), "VEC3", 5126, 34962, minmax=True), NORMAL=acc(yup(N), "VEC3", 5126, 34962),
                      TEXCOORD_0=acc(UV.astype(np.float32), "VEC2", 5126, 34962))
            if es_vc(mat):
                rgba = np.column_stack([np.round(_lineal(C) * 255), np.full(len(C), 255)]).astype(np.uint8) if C.shape[1] == 3 else np.round(np.clip(C, 0, 1) * 255).astype(np.uint8)   # con 4 canales ya viene lineal (platillos)
                at["COLOR_0"] = acc(rgba, "VEC4", 5121, 34962, normalizado=True)
            if len(P) < 65536:
                ii = acc(I.astype(np.uint16).ravel(), "SCALAR", 5123, 34963)
            else:
                ii = acc(I.astype(np.uint32).ravel(), "SCALAR", 5125, 34963)
            mi = mats.setdefault(mat, len(mats))
            prims.append(dict(attributes=at, indices=ii, material=mi))
        if not prims:
            continue
        meshes.append(dict(name=nombre, primitives=prims))
        nodes.append(dict(name=nombre, mesh=len(meshes) - 1))
    while len(binario) % 4:
        binario.append(0)
    gltf = dict(asset=dict(version="2.0", generator="Isla La Encantada · fábrica de objetos"), scene=0, scenes=[dict(nodes=list(range(len(nodes))))],
                nodes=nodes, meshes=meshes, materials=[dict(name=m) for m in mats], accessors=accs, bufferViews=vistas, buffers=[dict(byteLength=len(binario))])
    js = json.dumps(gltf, ensure_ascii=False, separators=(",", ":")).encode("utf8")
    js += b" " * ((4 - len(js) % 4) % 4)
    ruta = pathlib.Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "wb") as fh:
        fh.write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(binario)))
        fh.write(struct.pack("<I4s", len(js), b"JSON")); fh.write(js)
        fh.write(struct.pack("<I4s", len(binario), b"BIN\x00")); fh.write(bytes(binario))
    return glb.comprime(ruta)[1]
