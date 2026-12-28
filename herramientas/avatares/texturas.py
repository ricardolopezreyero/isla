# RLR · Isla La Encantada — Ricardo López Reyero
"""Texturas hechas por código para los avatares: iris, microrrelieve de piel, tinte de pelo y ropa.

Nada de esto «modela» al humano: la malla, el esqueleto y la piel base vienen de MakeHuman/MPFB.
Aquí sólo se pintan los detalles que la base no trae o trae pobres (iris con fibras, poros,
barba de tres días, pecas, maquillaje, color de cabello y de tela).
"""
import numpy as np
from PIL import Image, ImageFilter

_RLR = "Ricardo López Reyero"

# Disposición UV de la textura de ojos de MakeHuman (medida en `green_eye.png`):
OJO_CENTROS = ((0.2954, 0.2964), (0.7119, 0.7017))   # (u, v) con v hacia arriba
OJO_R_PUPILA = 0.0330
OJO_R_IRIS = 0.1150

# Paletas de iris: (anillo junto a la pupila, cuerpo del iris, borde exterior)
IRIS = {
    "esmeralda": ((0.50, 0.46, 0.24), (0.20, 0.44, 0.28), (0.05, 0.17, 0.12)),
    "jade": ((0.66, 0.60, 0.30), (0.30, 0.58, 0.40), (0.07, 0.25, 0.18)),
    "oliva": ((0.62, 0.48, 0.20), (0.40, 0.50, 0.24), (0.14, 0.22, 0.10)),
    "agua": ((0.70, 0.68, 0.40), (0.36, 0.66, 0.56), (0.07, 0.28, 0.26)),
    "hielo": ((0.80, 0.84, 0.86), (0.52, 0.72, 0.88), (0.10, 0.22, 0.36)),
    "zafiro": ((0.40, 0.47, 0.54), (0.16, 0.27, 0.43), (0.03, 0.07, 0.17)),
    "oceano": ((0.60, 0.70, 0.74), (0.16, 0.46, 0.70), (0.03, 0.14, 0.28)),
    "turquesa": ((0.70, 0.76, 0.60), (0.18, 0.62, 0.72), (0.04, 0.20, 0.30)),
    "ambar": ((0.86, 0.66, 0.26), (0.70, 0.44, 0.12), (0.26, 0.13, 0.04)),
    "acero": ((0.74, 0.76, 0.78), (0.50, 0.55, 0.60), (0.14, 0.17, 0.21)),
    "cafe": ((0.50, 0.30, 0.14), (0.30, 0.16, 0.07), (0.09, 0.04, 0.02)),
}

# Tonos de cabello: (sombra, medio, brillo) en sRGB 0-1
PELO = {
    "negro": ((0.010, 0.009, 0.010), (0.055, 0.048, 0.045), (0.26, 0.23, 0.22)),
    "castano_oscuro": ((0.030, 0.018, 0.012), (0.150, 0.092, 0.058), (0.46, 0.33, 0.23)),
    "castano": ((0.050, 0.030, 0.018), (0.250, 0.150, 0.085), (0.62, 0.45, 0.30)),
    "cobrizo": ((0.100, 0.040, 0.022), (0.340, 0.155, 0.080), (0.640, 0.380, 0.210)),
    "rubio": ((0.230, 0.160, 0.085), (0.640, 0.500, 0.300), (0.97, 0.88, 0.66)),
    "rubio_miel": ((0.170, 0.110, 0.055), (0.560, 0.400, 0.210), (0.95, 0.80, 0.52)),
    "platinado": ((0.400, 0.380, 0.340), (0.780, 0.750, 0.690), (0.99, 0.97, 0.93)),
}


def _ruido_polar(rng, n_ang, n_rad, ang, rad):
    """Ruido suave en coordenadas polares; `ang` en [0,1) con envoltura, `rad` en [0,1]."""
    a = rng.random((n_rad + 1, n_ang))
    x = (ang % 1.0) * n_ang
    y = np.clip(rad, 0, 1) * n_rad
    x0 = np.floor(x).astype(int) % n_ang
    x1 = (x0 + 1) % n_ang
    y0 = np.clip(np.floor(y).astype(int), 0, n_rad - 1)
    fx = x - np.floor(x)
    fy = y - y0
    fx = fx * fx * (3 - 2 * fx)
    return (a[y0, x0] * (1 - fx) + a[y0, x1] * fx) * (1 - fy) + (a[y0 + 1, x0] * (1 - fx) + a[y0 + 1, x1] * fx) * fy


def _suave(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _ruido_tejas(rng, tam, celda):
    """Ruido que se repite sin costura (para mapas que se enlosan)."""
    n = max(2, tam // celda)
    a = rng.random((n, n))
    a = np.pad(a, ((0, 1), (0, 1)), mode="wrap")
    im = Image.fromarray((a * 255).astype(np.uint8)).resize((tam + celda, tam + celda), Image.BICUBIC)
    return np.asarray(im, dtype=np.float32)[:tam, :tam] / 255.0


def ojo(color="esmeralda", semilla=1, tam=1024, destellos=False, borde_oscuro=False):
    """Textura de ojos (esclerótica + iris con fibras, collarete, anillo limbal y pupila)."""
    rng = np.random.default_rng(semilla)
    c_in, c_mid, c_ext = (np.array(c, dtype=np.float32) for c in IRIS[color])
    yy, xx = np.mgrid[0:tam, 0:tam].astype(np.float32)
    u = (xx + 0.5) / tam
    v = 1.0 - (yy + 0.5) / tam
    # Esclerótica: blanco roto que se va a rosado hacia atrás, con venitas tenues
    img = np.empty((tam, tam, 3), np.float32)
    img[:] = (0.700, 0.680, 0.660)
    venas = Image.new("L", (tam, tam), 0)
    from PIL import ImageDraw
    dr = ImageDraw.Draw(venas)
    for cu, cv in OJO_CENTROS:
        for _ in range(26):
            a = rng.uniform(0, 2 * np.pi)
            r = rng.uniform(0.20, 0.30)
            p = np.array([cu + r * np.cos(a), cv + r * np.sin(a)])
            pts = [p.copy()]
            d = -np.array([np.cos(a), np.sin(a)])
            for _k in range(rng.integers(6, 16)):
                d = d + rng.normal(0, 0.35, 2)
                d /= np.linalg.norm(d)
                p = p + d * 0.008
                pts.append(p.copy())
            dr.line([(q[0] * tam, (1 - q[1]) * tam) for q in pts], fill=int(rng.uniform(40, 120)), width=1)
    venas = np.asarray(venas.filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255.0
    for cu, cv in OJO_CENTROS:
        d = np.hypot(u - cu, v - cv)
        cerca = d < 0.33
        rosa = _suave(0.15, 0.31, d)[..., None]
        img = np.where(cerca[..., None], img * (1 - rosa * 0.22) + np.array((0.80, 0.56, 0.52), np.float32) * rosa * 0.22, img)
        img = img * (1 - (venas * _suave(0.125, 0.20, d) * 0.45)[..., None] * np.array((0.15, 0.75, 0.80), np.float32))
        ang = (np.arctan2(v - cv, u - cu) / (2 * np.pi)) % 1.0
        t = (d - OJO_R_PUPILA) / (OJO_R_IRIS - OJO_R_PUPILA)
        # Fibras radiales: mucha frecuencia angular, poca radial
        f = (0.50 * _ruido_polar(rng, 96, 3, ang, t) + 0.30 * _ruido_polar(rng, 220, 4, ang + 0.01 * np.sin(t * 9), t)
             + 0.20 * _ruido_polar(rng, 520, 5, ang, t))
        criptas = _ruido_polar(rng, 28, 5, ang, t)
        # Collarete: borde ondulado a ~1/3 del radio
        col_r = 0.30 + 0.07 * (_ruido_polar(rng, 22, 1, ang, 0 * t) - 0.5) * 2
        zona_in = (1 - _suave(col_r - 0.22, col_r + 0.30, t)) * 0.85
        base = c_mid * (1 - zona_in[..., None]) + c_in * zona_in[..., None]
        base = base * (1 - _suave(0.62, 1.0, t)[..., None] * 0.55) + c_ext * _suave(0.62, 1.0, t)[..., None] * 0.55
        brillo = 0.38 + 1.20 * f
        brillo *= 1 - 0.38 * _suave(0.58, 0.80, criptas) * _suave(0.30, 0.55, t)
        brillo *= 1 - 0.14 * np.exp(-((t - col_r) / 0.05) ** 2)            # surco del collarete
        iris = np.clip(base * brillo[..., None], 0, 1)
        if destellos:                                                         # motas doradas
            mot = _suave(0.80, 0.93, _ruido_polar(rng, 40, 6, ang, t)) * _suave(0.15, 0.3, t) * (1 - _suave(0.6, 0.8, t))
            iris = iris * (1 - mot[..., None] * 0.7) + np.array((0.95, 0.70, 0.25), np.float32) * mot[..., None] * 0.7
        limbo = _suave(0.80 if not borde_oscuro else 0.72, 1.0, t)
        iris *= (1 - (0.80 if not borde_oscuro else 0.92) * limbo)[..., None]
        iris *= (0.35 + 0.65 * _suave(-0.04, 0.10, t))[..., None]            # sombra junto a la pupila
        iris *= _suave(-0.05, 0.03, t)[..., None]                             # pupila
        a_iris = (1 - _suave(0.97, 1.05, t))[..., None]
        img = np.where((d < OJO_R_IRIS * 1.08)[..., None], img * (1 - a_iris) + iris * a_iris, img)
        # Sombra suave de la esclerótica alrededor del iris (anillo limbal exterior)
        img *= (1 - 0.22 * np.exp(-((t - 1.06) / 0.09) ** 2) * (t > 1.0))[..., None]
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), "RGB")


def micro_normal(tam=512, semilla=7, fuerza=1.0):
    """Mapa de normales enlosable con poros y microarrugas (se repite muchas veces sobre la piel)."""
    rng = np.random.default_rng(semilla)
    h = 0.55 * _ruido_tejas(rng, tam, 4) + 0.30 * _ruido_tejas(rng, tam, 9) + 0.15 * _ruido_tejas(rng, tam, 24)
    poros = np.zeros((tam, tam), np.float32)
    n = (tam // 7) ** 2
    px = rng.integers(0, tam, n)
    py = rng.integers(0, tam, n)
    poros[py, px] = rng.uniform(0.5, 1.0, n)
    pf = np.fft.fft2(poros)
    k = np.fft.fftfreq(tam)[:, None] ** 2 + np.fft.fftfreq(tam)[None, :] ** 2
    poros = np.real(np.fft.ifft2(pf * np.exp(-k * (2 * np.pi * 1.3) ** 2 / 2)))
    h = h - poros / max(poros.max(), 1e-6) * 0.9
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * fuerza * 2.2
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * fuerza * 2.2
    nz = 1.0 / np.sqrt(gx * gx + gy * gy + 1)
    nrm = np.stack([-gx * nz, gy * nz, nz], -1) * 0.5 + 0.5
    return Image.fromarray((np.clip(nrm, 0, 1) * 255).astype(np.uint8), "RGB")


def _lin(c):
    return np.asarray(c, np.float32)


def recolor_pelo(src, tono, tam=1024, mechones=None, semilla=3, hebras_verticales=False, puntas=0.0):
    """Tiñe la textura de cabello de MakeHuman conservando hebras y alfa.

    Quita el brillo y el degradado «pintados» de la textura original (el brillo lo pone la luz real),
    añade hebras finas y luces irregulares, y deshilacha las puntas (`puntas` = fracción inferior de la
    textura donde el alfa se va abriendo en mechones) para que no sea una lámina sólida.
    """
    im = Image.open(src).convert("RGBA").resize((tam, tam), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255.0
    alfa = a[..., 3].copy()
    lum = a[..., 0] * 0.30 + a[..., 1] * 0.59 + a[..., 2] * 0.11
    base = desenfoca(lum, tam / 40.0) + 0.04
    det = np.clip(lum / base, 0.7, 1.4)                     # sólo el detalle de hebra
    vis = alfa > 0.3
    macro = desenfoca(lum, tam / 16.0)
    macro = np.clip(macro / max(float(np.median(macro[vis])) if vis.any() else 1.0, 1e-3), 0.75, 1.25)
    det = det * (1 + (macro - 1) * 0.35)                    # un resto del claroscuro original (raíz/puntas)
    rng = np.random.default_rng(semilla)
    if hebras_verticales:
        h1 = np.repeat(rng.random((1, tam)).astype(np.float32), tam, 0)
        h2 = np.repeat(np.asarray(Image.fromarray((rng.random((1, tam // 3)) * 255).astype(np.uint8)).resize((tam, 1), Image.BICUBIC),
                                  np.float32) / 255.0, tam, 0)
        onda = (np.sin(np.linspace(0, 9, tam))[:, None] * 2.0).astype(int)
        idx = (np.arange(tam)[None, :] + onda) % tam
        h1 = np.take_along_axis(h1, idx, 1)
        det = det * (0.90 + 0.16 * h1) * (0.92 + 0.16 * h2)
    t = np.clip(0.44 + (det - 1.0) * 0.75, 0, 1)[..., None]
    osc, med, luz = (_lin(c) for c in PELO[tono])

    def rampa(o, m, l):
        return np.where(t < 0.5, o + (m - o) * (t / 0.5), m + (l - m) * ((t - 0.5) / 0.5) ** 1.3)
    rgb = rampa(osc, med, luz)
    if mechones:                                              # luces: mechones finos e irregulares
        f = np.asarray(Image.fromarray((rng.random((1, tam // 14)) * 255).astype(np.uint8)).resize((tam, 1), Image.BICUBIC),
                       np.float32) / 255.0
        f2 = np.asarray(Image.fromarray((rng.random((1, tam // 5)) * 255).astype(np.uint8)).resize((tam, 1), Image.BICUBIC),
                        np.float32) / 255.0
        m = (_suave(0.58, 0.78, 0.65 * f + 0.35 * f2) * 0.30)
        m = np.repeat(m, tam, 0)[..., None]
        rgb = rgb * (1 - m) + rampa(*(_lin(c) for c in PELO[mechones])) * m
    if puntas > 0:
        v = np.linspace(0, 1, tam, dtype=np.float32)[:, None]           # 0 = arriba de la textura
        ini = 1 - puntas
        hebra = np.repeat(rng.random((1, tam)).astype(np.float32), tam, 0)
        hebra = 0.6 * hebra + 0.4 * np.repeat(np.asarray(Image.fromarray((rng.random((1, tam // 6)) * 255).astype(np.uint8)).resize(
            (tam, 1), Image.BICUBIC), np.float32) / 255.0, tam, 0)
        corte = _suave(ini, 1.0, v) * 0.95
        alfa = alfa * _suave(corte - 0.12, corte + 0.12, hebra + 0.12)
    out = np.concatenate([np.clip(rgb, 0, 1), alfa[..., None]], -1)
    return Image.fromarray((out * 255).astype(np.uint8), "RGBA")


def tinte(img, color, mezcla=1.0, contraste=1.0, brillo=1.0):
    """Lleva una textura de tela a un color: conserva el claroscuro (pliegues, costuras) y cambia el tono."""
    a = np.asarray(img.convert("RGB"), np.float32) / 255.0
    lum = a[..., 0] * 0.30 + a[..., 1] * 0.59 + a[..., 2] * 0.11
    med = np.median(lum)
    rel = np.clip(1 + (lum / max(med, 1e-3) - 1) * contraste, 0.25, 1.9)[..., None] * brillo
    nuevo = np.clip(_lin(color)[None, None, :] * rel, 0, 1)
    return np.clip(a * (1 - mezcla) + nuevo * mezcla, 0, 1)


def raster_uv(tam, uvs_tri, pesos_tri):
    """Pinta triángulos en espacio UV interpolando un peso por vértice. Devuelve float32 (tam, tam).

    uvs_tri: (n, 3, 2) con v hacia arriba; pesos_tri: (n, 3).
    """
    out = np.zeros((tam, tam), np.float32)
    P = np.empty_like(uvs_tri, dtype=np.float32)
    P[..., 0] = uvs_tri[..., 0] * tam - 0.5
    P[..., 1] = (1 - uvs_tri[..., 1]) * tam - 0.5
    for tri, w in zip(P, pesos_tri):
        if w.max() <= 0:
            continue
        x0 = max(int(np.floor(tri[:, 0].min())) - 1, 0)
        x1 = min(int(np.ceil(tri[:, 0].max())) + 1, tam - 1)
        y0 = max(int(np.floor(tri[:, 1].min())) - 1, 0)
        y1 = min(int(np.ceil(tri[:, 1].max())) + 1, tam - 1)
        if x1 < x0 or y1 < y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1, dtype=np.float32), np.arange(y0, y1 + 1, dtype=np.float32))
        (ax, ay), (bx, by), (cx, cy) = tri
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-9:
            continue
        l0 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / den
        l1 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / den
        l2 = 1 - l0 - l1
        e = 0.6 / max(np.sqrt(abs(den)), 1.0)                 # margen: tapa las costuras entre triángulos
        dentro = (l0 >= -e) & (l1 >= -e) & (l2 >= -e)
        val = np.clip(l0, 0, 1) * w[0] + np.clip(l1, 0, 1) * w[1] + np.clip(l2, 0, 1) * w[2]
        sub = out[y0:y1 + 1, x0:x1 + 1]
        np.maximum(sub, np.where(dentro, val, 0), out=sub)
    return out


def desenfoca(m, radio):
    return np.asarray(Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radio)),
                      np.float32) / 255.0


def moteado(tam, semilla, densidad=0.5, tam_punto=1.0):
    """Puntos finos al azar (barba incipiente, pecas)."""
    rng = np.random.default_rng(semilla)
    m = (rng.random((tam, tam)) < densidad).astype(np.float32) * rng.uniform(0.4, 1.0, (tam, tam)).astype(np.float32)
    return np.clip(desenfoca(m, tam_punto) * (2.2 if tam_punto < 1 else 3.0), 0, 1)
