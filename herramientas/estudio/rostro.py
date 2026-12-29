# RLR · Isla La Encantada — Ricardo López Reyero
# ROSTRO: lo que se pinta en la cara (lo usa gente.py). La forma del cráneo y las facciones viven en escultura.py; aquí, su piel.
#   pinta        cejas pelo por pelo, iris nuevo, labios, patillas y línea del pelo limpias, luz y sombra que marcan las facciones
#   reacomoda    le da a la cara y al ojo el triple de lugar en la textura (sin que la textura pese más)
# Coordenadas: las del desplegado de Rocketbox (igual en todos), de imagen: x a la derecha, y hacia abajo, 0..1.
import numpy as np
from PIL import Image, ImageDraw

import escultura
import prendas

_RLR = "Ricardo López Reyero"

# ── lo que se ajusta ──
CEJA = {       # grueso (en la textura; .01 ≈ 4 mm), pelos, largo, arco, cuánta base pareja lleva debajo, fuerza del pelo
    "ella":    dict(grueso=0.0040, pelos=270, largo=0.0110, arco=0.0022, base=0.46, fuerza=0.62),
    "suave":   dict(grueso=0.0056, pelos=320, largo=0.0135, arco=0.0012, base=0.42, fuerza=0.62),
    "marcado": dict(grueso=0.0061, pelos=430, largo=0.0145, arco=0.0006, base=0.46, fuerza=0.70),
}
CONTORNO = {   # L de Lab que se suma o quita: hueco del pómulo, pómulo, quijada, lados de la nariz, puente, sien
    "ella":    dict(hueco=2.6, pomulo=2.4, quijada=3.0, nariz=2.0, puente=2.2, sien=1.2),
    "suave":   dict(hueco=2.4, pomulo=1.4, quijada=3.6, nariz=1.6, puente=1.2, sien=1.6),
    "marcado": dict(hueco=4.6, pomulo=2.0, quijada=6.0, nariz=2.4, puente=1.6, sien=2.8),
}
IRIS = 1.07                                  # tamaño del iris contra el de la foto
LUGAR = dict(a=0.55, cu=0.5, cv=0.335, cv2=0.40)        # densidad de la cara (0.55 = 1.8 veces más puntos por lado) y su centro antes y después

_sube = escultura._sube


def _caja1(m, r, eje):
    """Promedio corrido de 2r+1 sobre un eje, con la orilla repetida."""
    n = m.shape[eje]
    a = np.concatenate([np.repeat(np.take(m, [0], eje), r + 1, eje), m, np.repeat(np.take(m, [-1], eje), r, eje)], eje).cumsum(eje, dtype=np.float64)
    return ((np.take(a, range(2 * r + 1, n + 2 * r + 1), eje) - np.take(a, range(0, n), eje)) / (2 * r + 1)).astype(np.float32)


def _borra(m, r):
    """Desenfoque casi gaussiano en flotante (sigma ≈ r); lo ancho se calcula en chico."""
    m = np.asarray(m, np.float32)
    if m.ndim == 3:
        return np.stack([_borra(m[..., k], r) for k in range(m.shape[2])], -1)
    if r >= 12 and m.shape[0] % 4 == 0 and m.shape[1] % 4 == 0:
        a, b = m.shape
        ch = _borra(m.reshape(a // 4, 4, b // 4, 4).mean((1, 3)), r / 4.0)
        return np.asarray(Image.fromarray(ch, "F").resize((b, a), Image.BICUBIC))
    k = max(1, int(round(r)))
    for _ in range(3 if r >= 1.5 else 1):
        m = _caja1(_caja1(m, k, 0), k, 1)
    return m


_MALLA = {}


def _malla(n):
    if n not in _MALLA:
        q = np.arange(n, dtype=np.float32) / n
        _MALLA[n] = (np.repeat(q[:, None], n, 1), np.repeat(q[None], n, 0))
    return _MALLA[n]


def _g(xx, yy, cx, cy, rx, ry, giro=0.0):
    dx, dy = xx - cx, yy - cy
    c, s = np.cos(giro), np.sin(giro)
    return np.exp(-(((dx * c + dy * s) / rx) ** 2 + ((dy * c - dx * s) / ry) ** 2) / 2)


def _tapa(L, hoyo, sano, azar):
    """Rellena `hoyo` con la piel sana de alrededor (Lab), con su grano."""
    n = L.shape[0]
    sano = (sano * (1 - np.clip(hoyo * 3, 0, 1))).astype(np.float32)
    S, W = np.zeros_like(L), np.zeros((n, n), np.float32)
    for r in (n / 260.0, n / 110.0, n / 45.0, n / 18.0):
        w = _borra(sano, r)
        q = np.clip(w * 6, 0, 1) * (1 - W)
        S += _borra(L * sano[..., None], r) / np.maximum(w, 1e-3)[..., None] * q[..., None]
        W += q
    S /= np.maximum(W, 1e-3)[..., None]
    S[..., 0] += (_borra(azar.rand(n, n), 1.0) - 0.5) * 5.0
    h = np.clip(hoyo, 0, 1)[..., None] * (W > 0.05)[..., None]
    return L * (1 - h) + S * h


def _ceja(L, m, valido, ref, tono, q, azar):
    """Quita la ceja de la foto y dibuja una peinada: misma colocación, pareja de los dos lados."""
    n = L.shape[0]
    yy, xx = _malla(n)
    piel = valido * (1 - np.clip(m * 1.5, 0, 1))
    osc = np.zeros((n, n), np.float32)
    tapado = np.clip(_sube(.45, .75, _borra(m, n / 75.0)), 0, 1)                   # el fleco pintado tapa la ceja: ahí no se toca
    eje = np.linspace(-1, 1, 33)
    ys, ws = np.zeros(33), np.zeros(33)
    for lado in (-1, 1):
        cx = 0.5 + lado * 0.0800
        x0, x1, y0, y1 = int((cx - .058) * n), int((cx + .058) * n), int(.214 * n), int(.2665 * n)
        Z = L[y0:y1, x0:x1, 0]
        fondo = np.percentile(Z, 72, axis=0)
        fondo = np.convolve(np.pad(fondo, 40, "edge"), np.ones(81) / 81, "valid")
        d = np.clip((fondo[None] - Z - 6) / 16, 0, 1)
        Y = (np.arange(y0, y1) + .5)[:, None] / n
        d *= (1 - _sube(0.252, 0.2665, Y)) * (1 - tapado[y0:y1, x0:x1])                     # la pestaña y la cuenca no son ceja
        osc[y0:y1, x0:x1] = d
        t = ((np.arange(x0, x1) + .5) / n - cx) * lado / 0.056
        for i, e in enumerate(eje):
            w = np.exp(-((t - e) / 0.10) ** 2)[None] * d ** 1.5
            ws[i] += w.sum()
            ys[i] += (w * Y).sum()
    ideal = 0.2475 - 0.0050 * np.clip(eje + 0.60, 0, 0.65) + 0.0260 * np.clip(eje - 0.12, 0, 1) ** 1.35 - q["arco"] * np.exp(-((eje - 0.05) / 0.45) ** 2)
    if ws.sum() > 60:
        peso = ws / ws.max()
        medida = ys / np.maximum(ws, 1e-6) - ideal           # de la foto sólo se toma a qué altura va y qué tan inclinada
        centro = np.average(eje, weights=peso)
        incl = np.clip(np.average(medida * (eje - centro), weights=peso) / np.average((eje - centro) ** 2, weights=peso), -0.002, 0.002)
        curva = ideal + np.clip(np.average(medida, weights=peso), -0.012, 0.009) + 0.6 * incl * (eje - centro)
    else:
        curva = ideal
    hoyo = np.clip(_borra(osc, n / 420.0) * 2.2, 0, 1)
    for lado in (-1, 1):                                     # y todo su contorno: que no quede fantasma de la vieja
        t = (xx - 0.5 - lado * 0.08) * lado / 0.056
        yc = np.interp(t, eje, curva)
        hoyo = np.maximum(hoyo, _sube(0.0135, 0.0085, np.abs(yy - yc)) * _sube(-1.25, -1.0, t) * _sube(1.25, 1.05, t) * _sube(0.262, 0.257, yy))
    hoyo = hoyo * valido * (1 - tapado)
    L = _tapa(L, hoyo, piel, azar)
    m = m * (1 - hoyo)
    # pelo por pelo, al triple de tamaño y reducido
    F = 3
    y0, y1 = int(.205 * n), int(.28 * n)
    x0, x1 = int(.33 * n), int(.67 * n)
    im = Image.new("L", ((x1 - x0) * F, (y1 - y0) * F), 0)
    dib = ImageDraw.Draw(im)
    base = np.zeros((n, n), np.float32)
    grueso = lambda t: q["grueso"] * _sube(-1.12, -0.72, t) ** 0.7 * (1 - 0.90 * _sube(-0.05, 0.84, t))
    pelos = [(e, azar.rand(), azar.normal(0, .10), azar.uniform(.75, 1.15), azar.uniform(.55, 1)) for e in np.sort(azar.uniform(-1.0, 0.72, q["pelos"]))]
    for lado in (-1, 1):
        for e, s, da, dl, op in pelos:
            t = e + azar.normal(0, .012)
            g = grueso(t)
            yc = np.interp(t, eje, curva)
            pend = np.interp(t + .05, eje, curva) - np.interp(t - .05, eje, curva)
            y = yc + g * (0.95 - 1.75 * s)
            ang = np.radians(np.interp(t, [-1, -.75, -.3, .3, 1], [82, 66, 38, 17, 4])) * (1 if s < .62 else .35) + da - np.arctan2(pend, .1 * .056) * 0.8
            lar = q["largo"] * dl * np.interp(t, [-1, -.6, .4, 1], [.62, .95, .95, .62])
            px, py, pts = 0.5 + lado * (0.08 + t * 0.056), y, []
            for i in range(6):
                pts.append((px, py))
                a = ang * (1 - 0.13 * i)
                px += lado * np.cos(a) * lar / 5
                py -= np.sin(a) * lar / 5
            for i in range(5):                               # afinado hacia la punta
                a, b = pts[i], pts[i + 1]
                dib.line([((a[0] * n - x0) * F, (a[1] * n - y0) * F), ((b[0] * n - x0) * F, (b[1] * n - y0) * F)],
                         fill=int(255 * op * (1 - 0.15 * i)), width=max(1, int(round((2.6 if i < 3 else 1.6) * n / 2048))))
        t = (xx - 0.5 - lado * 0.08) * lado / 0.056
        gg = np.maximum(grueso(np.clip(t, -1.2, 1.1)), 1e-5)
        base = np.maximum(base, np.exp(-((yy - np.interp(t, eje, curva)) / (gg * 0.85)) ** 2 * 0.9) * _sube(0.86, 0.66, t) * _sube(-1.1, -0.5, t))
    pelo = np.zeros((n, n), np.float32)
    pelo[y0:y1, x0:x1] = np.asarray(im.resize((x1 - x0, y1 - y0), Image.BOX), np.float32) / 255
    a = np.clip(q["base"] * _borra(base, n / 900.0) + q["fuerza"] * np.clip(pelo * 1.5, 0, 1), 0, 0.90) * valido * (1 - tapado)
    L = L * (1 - a[..., None]) + tono * a[..., None]
    return L, np.maximum(m, 0.55 * a)


def _iris(c, ojo_uv, color, azar, alfa=1.0):
    """Globo del ojo: esclerótica limpia (no blanca), iris con fibras, anillo oscuro y pupila de verdad."""
    n0 = c.shape[0]
    cu, cv, anc = ojo_uv
    a0, a1, b0, b1 = (int(np.clip(q * n0, 0, n0)) for q in (cv - .42 * anc, cv + .42 * anc, cu - .42 * anc, cu + .42 * anc))
    entera, c = c, c[a0:a1, b0:b1]
    yy, xx = (q[a0:a1, b0:b1] for q in _malla(n0))
    n = xx.shape
    dx, dy = (xx - cu) / anc, (yy - cv) / anc - 0.014        # apenas abajo: el párpado de arriba deja ver la pupila entera
    r = np.hypot(dx, dy)
    th = np.arctan2(dy, dx)
    R = 0.150 * IRIS
    k = r / R
    # esclerótica: tibia, más rosada hacia los cantos, venitas apenas
    vena = np.zeros(n, np.float32)
    for i in range(9):
        ini, onda = azar.uniform(-np.pi, np.pi), azar.uniform(5, 11)
        camino = ini + 0.10 * np.sin(k * onda + ini * 3) + 0.05 * np.sin(k * onda * 2.3)
        d = np.abs(np.angle(np.exp(1j * (th - camino)))) * k
        vena = np.maximum(vena, np.exp(-(d / 0.022) ** 2) * _sube(1.35, 2.1, k))
    esc = np.array([0.905, 0.880, 0.858]) - _sube(1.2, 2.3, k)[..., None] * [0.07, 0.15, 0.15] - vena[..., None] * [0.02, 0.10, 0.09]
    # iris
    g = np.random.RandomState(3)
    fib = np.zeros(n, np.float32)
    for f, a in ((37, .5), (71, .35), (113, .28), (23, .4)):
        fib += a * np.sin(th * f + g.uniform(0, 6) + 1.6 * np.sin(k * g.uniform(3, 7) + th * 5)) * (0.6 + 0.4 * np.sin(k * 9 + g.uniform(0, 6)))
    fib = fib * _sube(0.34, 0.55, k)
    base = np.asarray(color, np.float32)
    claro = np.clip(base * 1.30 + 0.03, 0, 1)
    ambar = np.clip(claro * [1.05, 1.0, 0.90] + [0.03, 0.015, 0.0], 0, 1)
    t = _sube(0.40, 0.72, k)[..., None]
    iri = ambar * (1 - t) + (base * 1.02) * t
    iri = iri * (1 + 0.30 * fib[..., None])
    iri = iri * (1 + 0.42 * dy[..., None] / R * _sube(1.0, 0.6, k)[..., None])          # la luz entra por arriba y enciende lo de abajo
    iri = iri * (1 - 0.80 * _sube(0.80, 0.99, k))[..., None]                            # anillo del borde
    iri = iri * (1 - 0.35 * np.exp(-((k - 0.40) / 0.05) ** 2))[..., None]
    pup = _sube(0.40, 0.355, k)[..., None]
    iri = iri * (1 - pup) + np.array([0.012, 0.010, 0.010]) * pup
    w = _sube(1.045, 0.945, k)[..., None]
    ojo = np.clip(esc * (1 - w) + iri * w, 0, 1)
    brillo = np.exp(-(((dx + 0.045) / 0.020) ** 2 + ((dy + 0.052) / 0.026) ** 2) ** 2)[..., None] * 0.55     # ventana de cielo
    ojo = ojo * (1 - brillo) + np.array([0.90, 0.95, 1.0]) * brillo
    a = _sube(0.40, 0.33, r)[..., None] * alfa
    entera = entera.copy()
    entera[a0:a1, b0:b1] = c * (1 - a) + ojo * a
    return entera.astype(np.float32)


def pinta(c, m, p, bloque, ojo_uv, lab, rgb, tono_pelo, cajas):
    """c: color de la cabeza (n×n×3, sRGB), m: máscara de pelo pintado. Devuelve (c, m)."""
    n = c.shape[0]
    q = p.get("tipo", "suave")
    azar = np.random.RandomState(sum(ord(k) for k in p["id"]))
    yy, xx = _malla(n)
    valido = ((c.max(2) > 0.03) & (bloque < 0.5)).astype(np.float32)
    L = lab(c)
    ref = np.median(np.concatenate([L[int(k[1] * n):int(k[3] * n), int(k[0] * n):int(k[2] * n)].reshape(-1, 3) for k in cajas]), 0)
    # 1 · lo ancho del color, parejo de los dos lados (manchas y luces pintadas de un solo lado)
    cara = _sube(0.30, 0.20, np.abs(xx - 0.5)) * _sube(0.13, 0.17, yy) * _sube(0.56, 0.50, yy) * valido
    piel = (valido * (1 - np.clip(m * 1.6, 0, 1))).astype(np.float32)
    w = _borra(piel, n / 60.0)
    ancho = _borra(L * piel[..., None], n / 60.0) / np.maximum(w, 1e-3)[..., None]
    gem = ancho[:, ::-1]
    ok = np.minimum(w, w[:, ::-1])
    L += (0.5 * (gem - ancho) * (cara * _sube(0.15, 0.5, ok) * piel)[..., None])
    # 2 · patillas y mechones pintados sobre la mejilla
    if p.get("patilla", p["sexo"] == "m"):
        d = np.abs(xx - 0.5)
        lim = p["patilla"] if isinstance(p.get("patilla"), float) else 0.315
        z = _sube(lim - 0.012, lim + 0.012, yy) * _sube(0.475, 0.45, yy) * _sube(0.285, 0.262, d) * _sube(0.13, 0.15, d)
        if p["sexo"] == "m" and (p.get("barba") or p.get("barba3")):
            z = z * np.maximum(_sube(0.375, 0.345, yy), _sube(42, 30, _borra(L[..., 0], n / 400.0)))     # la barba corta se queda; el mechón negro, no
        for ox, oy, rx, ry in ((0.235, 0.36, 0.048, 0.074), (0.765, 0.36, 0.048, 0.074)):
            z = z * _sube(0.78, 0.92, np.hypot((xx - ox) / rx, (yy - oy) / ry))
        z = z * np.clip(_borra(m, n / 300.0) * 2.5, 0, 1)
        L = _tapa(L, z, piel, azar)
        m = m * (1 - z)
    # 3 · línea del pelo recortada (pelo pintado muy corto)
    if p.get("perfila"):
        zona = valido * _sube(0.42, 0.40, yy) * np.clip(1 - _g(xx, yy, .5, .30, .06, .06), 0, 1)
        ruido = _borra(azar.rand(n, n), n / 500.0) - 0.5
        lleno = _sube(0.44, 0.60, _borra(m * valido, n / 95.0) / np.maximum(_borra(valido, n / 95.0), .2) + ruido * 0.9)
        pel = np.median(L[(m > 0.9) & (yy < 0.3) & (valido > 0)][::11], 0)
        falta = np.clip(lleno - m, 0, 1) * zona
        L = _tapa(L, np.clip(m - lleno, 0, 1) * zona * _sube(0.12, 0.20, np.abs(xx - .5) + .2 * (yy < .2)), piel, azar)
        pel_ = pel + np.stack([(_borra(azar.rand(n, n), 1.0) - .5) * 34, np.zeros((n, n)), np.zeros((n, n))], -1)
        L = L * (1 - falta[..., None]) + pel_ * falta[..., None]
        m = np.where(zona > 0.5, np.maximum(lleno, 0) * np.maximum(m, lleno), m)
    # 4 · luz y sombra que marcan las facciones
    k = CONTORNO[q]
    f = float(p.get("contorno", 1.0))
    s = np.zeros((n, n))
    for l in (-1, 1):
        X = 0.5 + l * (xx - 0.5)                             # todo dibujado del lado derecho y su reflejo
        s -= k["hueco"] * _g(X, yy, .640, .372, .038, .0095, -0.42)
        s += k["pomulo"] * _g(X, yy, .640, .326, .030, .0095, -0.35)
        s -= k["nariz"] * _g(X, yy, .5255, .312, .0052, .026)
        s -= k["sien"] * _g(X, yy, .690, .235, .020, .035)
        borde = 0.476 - 0.085 * np.clip((X - .5) / .24, 0, 1) ** 1.5
        s -= k["quijada"] * _sube(borde - .004, borde + .022, yy) * _sube(borde + .085, borde + .035, yy) * _sube(.76, .70, X) * (X >= .5)
    s += k["puente"] * _g(xx, yy, .5, .295, .0045, .034)
    L[..., 0] += f * s * piel
    # la cuenca: ni ojera ni párpado rojizo pintados (la sombra la pone la forma)
    for l in (-1, 1):
        cu_ = _g(xx, yy, .5 + l * .080, .281, .040, .020) ** 0.6 * piel
        hon = np.clip(ref[0] - 5 - L[..., 0], 0, 16) * _sube(ref[0] - 34, ref[0] - 22, L[..., 0])
        cu_ = np.maximum(cu_, _g(xx, yy, .5 + l * .050, .279, .016, .013) ** 0.5 * piel * 1.5)          # lagrimal y lado de la nariz
        fu = 0.42 if q == "ella" else 0.55
        L[..., 0] += fu * hon * cu_
        L[..., 1] -= 0.5 * np.clip(L[..., 1] - ref[1], 0, 14) * cu_
        L[..., 2] -= 0.35 * (L[..., 2] - ref[2]) * cu_
    # el cabello pintado, del mismo tono en toda la cabeza (sin raya entre lado y lado)
    pel_m = (m * valido * _sube(.45, .42, yy) * np.clip(_sube(.14, .19, np.abs(xx - .5)) + _sube(.20, .17, yy) + _sube(.5, .8, _borra(m, n / 75.0)), 0, 1)).astype(np.float32)
    if pel_m.sum() > 2000:
        w = _borra(pel_m, n / 40.0)
        med = np.average(L[::8, ::8].reshape(-1, 3), axis=0, weights=pel_m[::8, ::8].ravel() + 1e-6)
        L -= 0.7 * (_borra(L * pel_m[..., None], n / 40.0) / np.maximum(w, 1e-3)[..., None] - med) * (pel_m * _sube(.05, .3, w))[..., None]
    # 5 · labios de ellos: su propio color, no gris
    if p["sexo"] == "m":
        lb = np.clip(1.25 * _g(xx, yy, .5, .402, .0300, .0088) ** 0.8 - .2, 0, 1) * valido
        gris = np.clip((ref[1] + 9 - L[..., 1]) / 9, 0, 1)
        L[..., 1] += lb * gris * 8
        L[..., 2] += lb * gris * 2.5
        L[..., 0] += lb * np.clip(ref[0] - 9 - L[..., 0], 0, 5) * _sube(.396, .405, yy)
    # 6 · cejas
    if p.get("ceja", True):
        tono = np.array(tono_pelo, float)
        tono = np.array([np.clip(tono[0] * (0.62 if q == "ella" else 0.70), 7, max(9.0, min(36.0 + 0.6 * np.clip(tono[0] - 45, 0, 20), ref[0] - 20))), np.clip(tono[1] * .8, 1, 9), np.clip(tono[2] * .75, 1, 15)])
        L, m = _ceja(L, m, valido, ref, tono, {**CEJA[q], **(p.get("ceja") if isinstance(p.get("ceja"), dict) else {})}, azar)
    c = np.clip(rgb(L), 0, 1).astype(np.float32)
    # 7 · ojos
    if ojo_uv is not None:
        cu, cv, anc = ojo_uv
        r = np.hypot(xx - cu, yy - cv) / anc
        if p.get("iris"):
            h = p["iris"].lstrip("#")
            col = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
        else:
            col = np.median(c[(r > 0.085) & (r < 0.125)], 0)
        col = col * np.clip(0.24 / max(col.max(), .05), 1, 1.6)          # ni el café más oscuro es un hoyo negro
        c = _iris(c, ojo_uv, col, np.random.RandomState(9))
    return c, np.clip(m, 0, 1).astype(np.float32)


# ───────────────────────────────── lugar en la textura ─────────────────────────────────
# La inversa de esta curva está en web/mundo/js/gente/molde_gente.js (caraUv): el poro sale del mismo tamaño en toda la cabeza.

def _coef():
    a, cv, cv2 = LUGAR["a"], LUGAR["cv"], LUGAR["cv2"]
    return a, (1 - a) / 0.25, (cv / cv2 - a) / cv2 ** 2, ((1 - cv) / (1 - cv2) - a) / (1 - cv2) ** 2


def _lugar(u, v):
    """De las coordenadas de siempre a las nuevas (la cara, más grande)."""
    a, bx, b1, b2 = _coef()
    d = np.linspace(-.5, .5, 4001)
    u2 = np.interp(u, 0.5 + d * (a + bx * d * d), 0.5 + d)
    e = np.linspace(-LUGAR["cv2"], 1 - LUGAR["cv2"], 4001)
    v2 = np.interp(v, LUGAR["cv"] + e * (a + np.where(e < 0, b1, b2) * e * e), LUGAR["cv2"] + e)
    return u2, v2


def reacomoda(tuv, ojo_uv, mapas, lados, crece=1.6):
    """tuv: UV de las caras de la cabeza (m×3×2, v hacia arriba). mapas: imágenes n×n×3. Devuelve (tuv nuevo, mapas nuevos)."""
    t = tuv.copy()
    t[..., 1] = 1 - t[..., 1]
    isla = prendas._islas(tuv)
    grande = isla == np.argmax(np.bincount(isla))
    u, v = _lugar(t[..., 0], t[..., 1])
    nue = np.stack([u, v], -1)
    otras = t.copy()
    en_ojo = np.zeros(len(t), bool)
    if ojo_uv is not None:
        cu, cv, anc = ojo_uv
        en_ojo = ~grande & (np.hypot(t[..., 0] - cu, t[..., 1] - cv).max(1) < 0.62 * anc)
        d = t[en_ojo] - [cu, cv]
        r = np.linalg.norm(d, axis=-1, keepdims=True)
        otras[en_ojo] = [cu, cv] + d * np.minimum(1, 0.36 * anc / np.maximum(r, 1e-6)) * crece     # lo de atrás del globo no se ve: se encoge a la orilla
    nue[~grande] = otras[~grande]
    nue[..., 1] = 1 - nue[..., 1]
    ocup = escultura.rasteriza(nue, np.nonzero(grande)[0], 512)[0] >= 0
    for grupo in (en_ojo, ~grande & ~en_ojo):
        f = np.nonzero(grupo)[0]
        if not len(f):
            continue
        nue[f], notas = prendas.acomoda(nue[f], ocup, una=grupo is en_ojo)
        if any("sin lugar" in k or "×0.4" in k or "×0.2" in k for k in notas):
            print("   cara, islas apretadas:", " · ".join(notas))
        ocup |= escultura.rasteriza(nue, f, 512)[0] >= 0
    sal = []
    for a, lado in zip(mapas, lados):                        # se pinta al doble y se reduce sin que se cuele el fondo
        a = np.asarray(a, np.float32)
        b = np.zeros((lado * 2, lado * 2, 3), np.float32)
        en = prendas.pinta(b, a, tuv, nue, margen=0)
        k = en.reshape(lado, 2, lado, 2).mean((1, 3), dtype=np.float32)
        s = (b * en[..., None]).reshape(lado, 2, lado, 2, 3).mean((1, 3))
        s = np.where(k[..., None] > 0, s / np.maximum(k, .1)[..., None], np.median(a.reshape(-1, 3)[::97], 0)).astype(np.float32)
        prendas.extiende(s, k > 0, 8)
        sal.append(np.clip(s, 0, 1))
    return nue, sal
