# RLR · Isla La Encantada — Ricardo López Reyero
"""Prepara los materiales escaneados para la web: web/mundo/tex/escaneo/<id>.webp (color), _n (normal) y _r (R = oclusión, G = rugosidad).

Todo color sale NEUTRO: su promedio lineal es 0.5 en los tres canales, conservando grano, manchas y vetas. Así, en
materiales.js el color de la receta es el albedo real de la pieza y cambiar «teca» o «cantera» es cambiar un número.

  python3 prepara.py              prepara todo
  python3 prepara.py deck paja    sólo ésos
"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import escaneados
_RLR = "Ricardo López Reyero"
SALE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../web/mundo/tex/escaneo')
L = 1024


def lee(i, que, lado=L, res='1k'):
    f = escaneados.textura(i, res)[que]
    im = Image.open(f)
    if que == 'alto': a = np.asarray(im, dtype=np.float32); a = a if a.ndim == 2 else a[..., 0]; a = a / (a.max() or 1); im = Image.fromarray(a); return np.asarray(im.resize((lado, lado), Image.LANCZOS))
    a = np.asarray(im.convert('RGB').resize((lado, lado), Image.LANCZOS), dtype=np.float32) / 255
    return a if que != 'rug' else a[..., 0]

lineal = lambda s: np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)
srgb = lambda l: np.where(l <= 0.0031308, l * 12.92, 1.055 * np.maximum(l, 1e-9) ** (1 / 2.4) - 0.055)


def borra(a, s):
    """Desenfoque gaussiano periódico (respeta la repetición de la textura)."""
    if a.ndim == 3: return np.stack([borra(a[..., k], s) for k in range(a.shape[2])], -1)
    f = [np.fft.fftfreq(n) for n in a.shape]
    g = np.exp(-2 * (np.pi * s) ** 2 * (f[0][:, None] ** 2 + f[1][None] ** 2))
    return np.fft.ifft2(np.fft.fft2(a) * g).real.astype(np.float32)


def neutro(c, contraste=1.0, plano=0.0, tono=1.0):
    """Promedio 0.5 por canal. plano: cuánto quitar de manchas grandes (0..1). tono: cuánto conservar de la variación de matiz."""
    l = lineal(c)
    if plano: l = l * (1 - plano) + plano * l / np.maximum(borra(l, L / 7), 1e-3) * l.mean((0, 1))
    l = l / l.mean((0, 1))
    y = l.mean(-1, keepdims=True); l = y + (l - y) * tono
    l = np.maximum(l, 1e-3) ** contraste
    for _ in range(3): l = np.clip(l / l.mean((0, 1)), 0, 2)
    return l * 0.5


def normal(h, fuerza):
    """Normal (convención OpenGL) desde un relieve periódico en píxeles de alto."""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 * fuerza; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5 * fuerza
    n = np.stack([-dx, dy, np.ones_like(h)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True) * 0.5 + 0.5


def suma(n1, n2):
    a, b = n1 * 2 - 1, n2 * 2 - 1
    r = np.stack([a[..., 0] + b[..., 0], a[..., 1] + b[..., 1], a[..., 2] * b[..., 2]], -1)
    return r / np.linalg.norm(r, axis=-1, keepdims=True) * 0.5 + 0.5


def guarda(i, c, n, ao, rug, lado=L, q=80):
    os.makedirs(SALE, exist_ok=True)
    arr = {'': srgb(c), '_n': n, '_r': np.stack([ao, rug, np.zeros_like(ao)], -1)}
    peso = 0
    for s, a in arr.items():
        im = Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)); l = lado // 2 if s == '_r' else lado
        if im.width != l: im = im.resize((l, l), Image.LANCZOS)
        f = f'{SALE}/{i}{s}.webp'; im.save(f, quality=q if s != '_n' else q + 4, method=6); peso += os.path.getsize(f)
    print(f'{i:12} {peso / 1024:6.0f} KB   rugosidad media {rug.mean():.2f}')


def directa(fuente, contraste=1.0, plano=0.5, tono=1.0, lado=L, gira=False):
    def f(i):
        c, n, ao, r = lee(fuente, 'color'), lee(fuente, 'normal'), lee(fuente, 'ao')[..., 0], lee(fuente, 'rug')
        if gira:                                             # la veta debe correr a lo largo de X, como en las UV del estudio
            c, ao, r = (np.rot90(x) for x in (c, ao, r)); n = np.rot90(n); n = np.stack([1 - n[..., 1], n[..., 0], n[..., 2]], -1)
        guarda(i, neutro(c, contraste, plano, tono), n, ao, r, lado)
    return f


def parche(fuentes, az, alto, ancho, escala):
    """Recorte al azar de un escaneo, a escala (px de destino por px de origen)."""
    o = fuentes[az.integers(len(fuentes))]; H, W = o[0].shape[:2]
    h, w = max(2, int(alto / escala)), max(2, int(ancho / escala))
    ys, xs = (np.arange(alto) / escala + az.integers(H)).astype(int) % H, (np.arange(ancho) / escala + az.integers(W)).astype(int) % W
    return [x[ys][:, xs] for x in o]


def bisel(alto, ancho, b, junta):
    y, x = np.mgrid[0:alto, 0:ancho] + 0.5
    d = np.minimum(np.minimum(x, ancho - x), np.minimum(y, alto - y)) - junta / 2
    return np.clip(d / b, 0, 1) * (d > 0), d > 0


def tablas(fuentes, metros, n, junta_m, bisel_m, tono=0.16, tramos=1, cepillo=1.0, rug0=None):
    """Tablas de verdad: cada una sale de otro pedazo del escaneo, con su tono, su canto biselado y su tope."""
    def f(i):
        az = np.random.default_rng(sum(map(ord, i)))
        O = [[neutro(lee(s, 'color'), 1.0, 0.35), lee(s, 'normal'), lee(s, 'rug')] for s in fuentes]
        px = L / metros; esc = px / L                        # las chapas miden 1 m
        c, nn, r, h, ao = np.zeros((L, L, 3), np.float32), np.zeros((L, L, 3), np.float32), np.zeros((L, L), np.float32), np.zeros((L, L), np.float32), np.ones((L, L), np.float32)
        ys = np.round(np.linspace(0, L, n + 1)).astype(int)
        for k in range(n):
            corr = int(az.integers(L)); cortes = np.round(np.linspace(0, L, tramos + 1)).astype(int)
            for t in range(tramos):
                a, w = ys[k + 1] - ys[k], cortes[t + 1] - cortes[t]
                pc, pn, pr = parche(O, az, a, w, esc)
                v = 1 + az.normal() * tono; calido = az.normal() * 0.03
                b, dentro = bisel(a, w, max(1.0, bisel_m * px), junta_m * px)
                xs = (np.arange(w) + cortes[t] + corr) % L; Y = np.arange(ys[k], ys[k + 1])[:, None]
                c[Y, xs] = pc * np.clip(v, 0.6, 1.45) * np.array([1 + calido, 1, 1 - calido]) * (0.10 + 0.90 * dentro[..., None])
                nn[Y, xs] = pn; r[Y, xs] = np.where(dentro, pr, 1); h[Y, xs] = b * 1.6 - (~dentro) * 1.2
                ao[Y, xs] = 0.35 + 0.65 * np.clip(b * 1.4, 0, 1)
        c = c / c.mean((0, 1)) * 0.5
        m = nn * 2 - 1; m[..., :2] *= cepillo; m /= np.linalg.norm(m, axis=-1, keepdims=True)
        guarda(i, c, suma(m * 0.5 + 0.5, normal(h, 0.8)), ao, r if rug0 is None else np.clip(r / r.mean() * rug0, 0, 1))
    return f


def sillares(fuentes, metros, cols, filas, junta_m, bisel_m, tono, mortero, contraste=0.55, relieve=1.0, metros_fuente=1.5):
    """Piedra cortada en hiladas a rompejunta; cada pieza es otro pedazo de roca escaneada."""
    def f(i):
        az = np.random.default_rng(sum(map(ord, i)))
        O = [[neutro(lee(s, 'color'), contraste, 0.6, 0.6), lee(s, 'normal'), lee(s, 'rug'), lee(s, 'ao')[..., 0]] for s in fuentes]
        px = L / metros; esc = metros_fuente * px / L
        c = np.ones((L, L, 3), np.float32) * mortero * 0.5; nn = np.tile(np.float32([.5, .5, 1]), (L, L, 1)); r = np.ones((L, L), np.float32) * .95; h = np.zeros((L, L), np.float32); ao = np.ones((L, L), np.float32) * .5
        ys, xs0 = np.round(np.linspace(0, L, filas + 1)).astype(int), np.round(np.linspace(0, L, cols + 1)).astype(int)
        for j in range(filas):
            for k in range(cols):
                a, w = ys[j + 1] - ys[j], xs0[k + 1] - xs0[k]
                pc, pn, pr, pa = parche(O, az, a, w, esc); b, dentro = bisel(a, w, max(1.0, bisel_m * px), junta_m * px)
                X = (np.arange(w) + xs0[k] + (j % 2) * L // cols // 2) % L; Y = np.arange(ys[j], ys[j + 1])[:, None]; D = dentro[..., None]
                c[Y, X] = np.where(D, pc * np.clip(1 + az.normal() * tono, .7, 1.35) * (1 + az.normal(size=3) * tono * .12), c[Y, X])
                nn[Y, X] = np.where(D, pn, nn[Y, X]); r[Y, X] = np.where(dentro, pr, .95); h[Y, X] = b * 1.5 + az.random() * .5 * dentro; ao[Y, X] = np.where(dentro, pa * (.6 + .4 * b), .5)
        c = c / c.mean((0, 1)) * .5
        m = nn * 2 - 1; m[..., :2] *= relieve; m /= np.linalg.norm(m, axis=-1, keepdims=True)
        guarda(i, c, suma(m * .5 + .5, normal(borra(h, .7), 1.0)), ao, r)
    return f


def techo_paja(metros=2.5, hiladas=6):
    """Palapa: hiladas de palma traslapadas con la fibra escaneada; la punta de cada una queda dispareja y al sol, el arranque en sombra."""
    def f(i):
        az = np.random.default_rng(11); s = 'thatch_roof_angled'
        C, H = neutro(lee(s, 'color'), 1.25, .5, .5), lee(s, 'alto'); H = (H - H.mean()) / (H.std() + 1e-6)
        px = L / metros; esc = .9 * px / L                    # fibra un poco más gruesa que el carrizo del escaneo (palma)
        a = L // hiladas + 1; c = np.zeros((L, L, 3), np.float32); h = np.zeros((L, L), np.float32); prof = np.zeros((L, L), np.float32)
        x = np.arange(L)
        def ruido(n, amp):
            o = np.zeros(L)
            for k in range(1, n): o += np.sin(2 * np.pi * (k * x / L + az.random())) * az.normal() / k ** .35
            return o / o.std() * amp
        for j in range(hiladas):
            borde = ruido(60, 5) + az.normal(size=L) * 5; y0 = j * L / hiladas; largo = int(a * 1.5)
            ox, oy = az.integers(L), az.integers(L); ladeo = ruido(6, 9)
            for y in range(largo):                            # de la punta hacia arriba (la punta tapa a la hilada de abajo)
                Y = (y0 + L / hiladas - y + borde).astype(int) % L; u = y / (L / hiladas)
                sx = ((x + ladeo * u) / esc + ox).astype(int) % L; sy = int(y / esc / 2.4 + oy) % L
                z = 1 - u * .9; mejor = z > prof[Y, x]
                yy, xx = Y[mejor], x[mejor]; prof[yy, xx] = z[()] if np.ndim(z) else z
                luz = .42 + .75 * np.clip(1 - u, 0, 1) ** .8
                c[yy, xx] = C[sy, sx[mejor]] * luz; h[yy, xx] = z * 5 + H[sy, sx[mejor]] * .55
        c = c / c.mean((0, 1)) * .5
        guarda(i, np.clip(c, 0, 1), normal(h, .8), np.clip(.45 + .6 * (prof - prof.min()) / (np.ptp(prof) + 1e-6), 0, 1), np.ones((L, L), np.float32) * .95)
    return f


def laja(metros=1.15):
    """Laja delgada apilada sin junta: tiras de 3 a 8 cm cortadas de roca escaneada."""
    def f(i):
        az = np.random.default_rng(5)
        O = [[neutro(lee(s, 'color'), .6, .6, .4), lee(s, 'normal'), lee(s, 'rug')] for s in ('rock_face_03', 'rock_2', 'cliff_side')]
        px = L / metros; c = np.zeros((L, L, 3), np.float32); nn = np.zeros((L, L, 3), np.float32); r = np.zeros((L, L), np.float32); h = np.zeros((L, L), np.float32); ao = np.ones((L, L), np.float32)
        al = az.uniform(.03, .08, 21); ys = np.round(np.concatenate([[0], np.cumsum(al)]) / al.sum() * L).astype(int)
        for j in range(len(al)):
            an = az.uniform(.10, .36, 5); xs = np.round(np.concatenate([[0], np.cumsum(an)]) / an.sum() * L).astype(int); corr = az.integers(L)
            for k in range(len(an)):
                a, w = ys[j + 1] - ys[j], xs[k + 1] - xs[k]; pc, pn, pr = parche(O, az, a, w, px / L * 1.4); b, d = bisel(a, w, 5, 1.6)
                X = (np.arange(w) + xs[k] + corr) % L; Y = np.arange(ys[j], ys[j + 1])[:, None]; sale = az.random()
                c[Y, X] = pc * np.clip(1 + az.normal() * .2, .6, 1.5) * (.25 + .75 * b[..., None]) * (1 + az.normal(size=3) * .035); nn[Y, X] = pn; r[Y, X] = pr
                h[Y, X] = b * (2.5 + sale * 5); ao[Y, X] = (.3 + .7 * b) * (.72 + .28 * sale)
        guarda(i, c / c.mean((0, 1)) * .5, suma(nn, normal(borra(h, .9), .8)), ao, r)
    return f


TODO = {
    # muros
    'estuco': directa('white_plaster_02', .38, .92, .5), 'coralina': directa('coral_stone_wall', .95, .5), 'volcanica': directa('rock_wall_13', .8, .4), 'laja': laja(), 'roca': directa('rock_face_03', 1.05, .4, .6),
    # pisos
    'losa': directa('marble_01', .8, .6, .8), 'adoquin': sillares(['rock_2', 'rock_surface'], 2.4, 8, 16, .006, .006, .07, .62, .32), 'concreto': directa('concrete_floor_02', .45, .7), 'asfalto': directa('asphalt_07', .9, .6),
    'hojarasca': directa('forest_leaves_03', 1.0, .5, .9), 'arena': directa('sand_01', .5, .7, .5),
    # maderas
    'teca': directa('teak_veneer', 1.1, .3), 'nogal': directa('smoked_walnut_veneer', .9, .3), 'roble': directa('oak_veneer_03', 1.2, .3),
    'deck': tablas(['teak_veneer', 'walnut_veneer_02'], 1.8, 13, .006, .004, .13, 1, 1.4), 'duela': tablas(['oak_veneer_03', 'teak_veneer'], 2.4, 14, .0016, .0015, .09, 2, 1.0),
    'paja': techo_paja(),
    # telas
    'lino': directa('rough_linen', 1.4, .8, 0, 512), 'yute': directa('hessian_230', 1.0, .7, 1, 512), 'punto': directa('waffle_pique_cotton', 1.4, .8, 0, 512),
}
if __name__ == '__main__':
    for i in sys.argv[1:] or TODO: TODO[i](i)
