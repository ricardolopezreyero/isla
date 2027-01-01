# RLR · Isla La Encantada — Ricardo López Reyero
# El plano: lee data/mundo.json (una línea por edificio, caminos amarrados a los edificios), aplana el terreno bajo
# cada pieza y traza los caminos. Para cambiar el mundo NO se toca este archivo: se toca data/mundo.json.
import hashlib
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

import geo
import relieve

_RLR = "Ricardo López Reyero"
RAIZ = Path(__file__).resolve().parents[2]
MUNDO = RAIZ / "data" / "mundo.json"
SOBRE_EL_MAR = {"marina", "muelle_llegada", "tienda_moda", "pista", "yate", "yate_b", "yate_c", "yate_insignia"}      # van sobre el agua: ni aplanan terreno ni apartan caminos
CALADO = {"yate": (15.0, 4.2), "yate_b": (15.0, 4.2), "yate_c": (15.0, 4.2), "yate_insignia": (22.0, 4.8)}      # (medio largo, metros de agua): el fondo se draga bajo cada yate
PROPIOS = {"id", "tipo", "e", "n", "h", "mira", "sube", "plano", "jardin", "claro"}      # lo demás de la línea viaja tal cual a la web


def lee():
    return json.loads(MUNDO.read_text("utf-8"))


def r_costa(T, theta):
    """Radio donde la tierra toca el mar en la dirección θ (buscando desde fuera hacia dentro)."""
    for r in np.arange(1900.0, 900.0, -2.0):
        e, n = geo.pol(theta, r)
        if T._bil(T.D, e, n) > 0:
            return float(r)
    return 1500.0


def al_mapa(p, x, y):
    """De metros locales de una pieza (x a su derecha, y hacia su frente) a metros del mapa."""
    a = math.radians(p["mira"]); c, s = math.cos(a), math.sin(a)
    return p["e"] + x * c + y * s, p["n"] - x * s + y * c


def al_local(p, e, n):
    a = math.radians(p["mira"]); c, s = math.cos(a), math.sin(a); de, dn = e - p["e"], n - p["n"]
    return de * c - dn * s, de * s + dn * c


def obstaculos(tipo, _m={}):
    """Celdas de 25 cm (x, y locales) donde el modelo tiene algo sólido entre la rodilla y la cabeza: muros, barras, muebles fijos.
    Se guardan en herramientas/.cache mientras no cambie el .glb."""
    if tipo in _m:
        return _m[tipo]
    r = RAIZ / f"web/mundo/modelos/{tipo}.glb"; _m[tipo] = np.zeros((0, 2))
    if not r.exists():
        return _m[tipo]
    c = RAIZ / "herramientas/.cache" / f"muros_{tipo}_{hashlib.sha1(b''.join(p.read_bytes() for p in [r, *sorted(r.parent.glob(tipo + '.*.glb'))])).hexdigest()[:10]}.npy"
    if not c.exists():
        sys.path.insert(0, str(RAIZ / "herramientas/arte"))
        from muros import glb
        S = []
        for m, v, f in glb(r):
            if re.match(r"agua_|halo_|velo|gasa|hoja|flor_|tela_|lino|luz_|paja|sombra_|foco|tierra", m):
                continue
            t = v[f]; t = t[(t[:, :, 2].max(1) > 0.5) & (t[:, :, 2].min(1) < 1.9)]; L = np.linalg.norm(t.max(1) - t.min(1), axis=1); o = np.argsort(L); t, L = t[o], L[o]
            for i in range(0, len(t), 1500):                                      # de chicos a grandes: cada lote se muestrea según su tamaño
                b = t[i:i + 1500]; k = min(120, int(np.ceil(L[min(i + 1500, len(L)) - 1] / 0.22))) + 1; g = np.linspace(0, 1, k)
                u, w = np.meshgrid(g, g); q = u + w <= 1.0001; u, w = u[q], w[q]
                x = b[:, None, 0] * (1 - u - w)[None, :, None] + b[:, None, 1] * u[None, :, None] + b[:, None, 2] * w[None, :, None]
                x = x[(x[..., 2] > 0.5) & (x[..., 2] < 1.9)]; j = np.floor(x[:, :2] / 0.25).astype(np.int64); S.append(np.unique((j[:, 0] + 4096) * 8192 + j[:, 1] + 4096))
        j = np.unique(np.concatenate(S)) if S else np.zeros(0, np.int64); c.parent.mkdir(exist_ok=True)
        np.save(c, np.stack([j // 8192 - 4096, j % 8192 - 4096], -1) * 0.25 + 0.125)
    _m[tipo] = np.load(c); return _m[tipo]


def esquiva(pts, ancho, piezas, suyas):
    """Si el camino pasaría por encima de un edificio al que no llega, lo rodea por el lado corto con una curva suave.
    Así, al mover un edificio encima de una calle, la calle se aparta sola. `suyas` = piezas a las que el camino sí llega."""
    P = np.array(pts, float)
    for p in piezas:
        if p["id"] in suyas or p["tipo"] in SOBRE_EL_MAR or np.hypot(*(P - (p["e"], p["n"])).T).min() > 90:
            continue
        O = obstaculos(p["tipo"])
        if not len(O):
            continue
        L = np.array([al_local(p, *q) for q in P]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; S = np.linspace(0, s[-1], max(2, int(s[-1] / 2)) + 1)
        F = np.stack([np.interp(S, s, L[:, 0]), np.interp(S, s, L[:, 1])], -1); r = ancho / 2
        toca = np.array([(np.hypot(*(O - q).T) < r - 0.4).sum() for q in F]) > 2
        if not toca.any():
            continue
        i, j = np.flatnonzero(toca)[[0, -1]]; a, b = F[max(0, i - 8)], F[min(len(F) - 1, j + 8)]; d = (b - a) / (np.linalg.norm(b - a) + 1e-9); nr = np.array([-d[1], d[0]])
        mejor = None
        for lado in (1, -1):                                                      # cuánto hay que correrse, punto por punto, para librar los muros por ese lado
            with np.errstate(all="ignore"):                                       # en Mac, numpy avisa de más al multiplicar; las cuentas están bien
                x, y = (O - a) @ d, (O - a) @ nr * lado; u, w = (F - a) @ d, (F - a) @ nr * lado; h = np.zeros(len(F))
            for k in range(len(F)):
                c = np.abs(x - u[k]) < r + 1.5
                if -r < u[k] < np.linalg.norm(b - a) + r and c.any() and y[c].max() + r + 1.5 > w[k] and y[c].min() < w[k] + r:
                    h[k] = y[c].max() + r + 1.5 - w[k]
            if h.max() > 0 and (mejor is None or h.max() < mejor[0]):
                mejor = (h.max(), lado, h)
        if mejor is None:
            continue
        m, lado, h = mejor; R = max(24.0, 3.2 * m); D = np.abs(S[:, None] - S[None]); c = np.where(D < R, np.cos(D / R * np.pi / 2) ** 2, 0); mov = (c * h[None]).max(1)
        G = F + nr * (lado * mov)[:, None]; q = [i for i in range(len(G)) if mov[i] > 0.01 or i in (0, len(G) - 1)]   # sólo se rehace el tramo que se mueve
        fuera = [(sk, tuple(P[k])) for k, sk in enumerate(s) if np.interp(sk, S, mov) <= 0.01]; dentro = [(S[k], al_mapa(p, *G[k])) for k in q if mov[k] > 0.01]
        P = np.array([v for _, v in sorted(fuera + dentro, key=lambda t: t[0])])
    return [tuple(map(float, q)) for q in P]


def _tramos(a, b, k, fin=True):
    return [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in np.linspace(0, 1, k, endpoint=fin)]


def traza(T, c, piezas):
    """Los puntos de un camino: a lo largo de la costa, o pasando por puntos fijos y por puntos amarrados a una pieza."""
    if "costa" in c:
        return [tuple(map(float, geo.pol(th, r_costa(T, th) - c["atras"]))) for th in np.arange(c["costa"][0], c["costa"][1] + 0.01, c.get("paso", 1.5))]
    por = [al_mapa(piezas[q[0]], q[1], q[2]) if isinstance(q[0], str) else (float(q[0]), float(q[1])) for q in c["por"]]
    if "tramos" in c and len(por) == 2:
        return _tramos(por[0], por[1], c["tramos"])
    pts, cada = [], c.get("cada", 6.0)
    for a, b in zip(por[:-1], por[1:]):
        pts += _tramos(a, b, max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / cada)), False)
    return pts + [por[-1]]


def plano(T, m=None):
    """Devuelve (piezas, caminos) y aplica las plataformas de las piezas al terreno T."""
    m = m or lee(); P = []
    for x in m["piezas"]:
        t = {**m["tipos"].get(x["tipo"], {}), **x}; e, n = float(x["e"]), float(x["n"]); h = x.get("h")
        if h is None:
            h = max(float(T.alt(e, n)), 2.6) + x.get("sube", 0.0)
        if x["tipo"] in CALADO:
            T.draga(e, n, float(x["mira"]), *CALADO[x["tipo"]])
        if "plano" in t:
            h = T.plataforma(e, n, t["plano"][0], t["plano"][1], h=h, jardin=t.get("jardin", 0.0), claro=0 if "claro" in t else None)
            a = math.radians(float(x["mira"]))
            for dx, dy, r in t.get("claro", ()):                                  # la selva se abre sólo donde se dice, y no en un redondel grande
                T.despeja(e + dx * math.cos(a) + dy * math.sin(a), n - dx * math.sin(a) + dy * math.cos(a), r)
        P.append(dict(id=x["id"], tipo=x["tipo"], e=e, n=n, h=float(h), mira=float(x["mira"]), **{k: v for k, v in x.items() if k not in PROPIOS}))
    por_id = {p["id"]: p for p in P}
    C = [dict(nombre=c["nombre"], pts=traza(T, c, por_id), ancho=float(c["ancho"]), luz=c.get("luz", True), **({"puente": c["puente"]} if "puente" in c else {})) for c in m["caminos"]]
    for c, x in zip(C, m["caminos"]):
        if "puente" not in x and x.get("esquiva", True):
            c["pts"] = esquiva(c["pts"], c["ancho"], P, {q[0] for q in x.get("por", []) if isinstance(q[0], str)})
    relieve.aplica(T, P, C)                                                    # al final: el relieve natural entre lo ya puesto
    return P, C
