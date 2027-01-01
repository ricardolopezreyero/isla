# RLR · Isla La Encantada — Ricardo López Reyero
# Revela lo que sacó Unreal con la misma película de la isla (AgX + contraste, luz/tono.js): misma luz promedio que la foto original, bruma del aire y un halo suave.
#   python revela.py <carpeta de la foto> <foto.exr> <carpeta de salida>      deja <id>.4k.webp, <id>.webp y <id>.m.webp
import sys, json, os, numpy as np, cv2, OpenEXR
_RLR = "Ricardo López Reyero"
D, X, O = sys.argv[1].rstrip('/') + '/', sys.argv[2], sys.argv[3].rstrip('/') + '/'; F = json.load(open(D + 'foto.json')); R = F['revelado']; os.makedirs(O, exist_ok=True)
ch = OpenEXR.File(X).channels(); k = next((n for n in ch if n.endswith('RGBA') or n.endswith('RGB')), None); a = (ch[k].pixels[..., :3] if k else np.dstack([ch[c].pixels for c in 'RGB'])).astype(np.float32); a = np.maximum(np.nan_to_num(a, posinf=1e3), 0); H, W = a.shape[:2]
lum = lambda c: c @ np.array([.2126, .7152, .0722], np.float32)
z = np.nan_to_num(np.fromfile(D + 'brillo.half', np.float16).reshape(F['H'] * 2, F['W'] * 2, 4)[::-1][..., 2].astype(np.float32)); z[z > 27] = 0; z = cv2.resize(z, (W, H), interpolation=cv2.INTER_AREA); g = np.nan_to_num(np.fromfile(D + 'guia.half', np.float16).reshape(F['H'], F['W'], 4)[::-1][..., :3].astype(np.float32), posinf=100)
b = F['bruma']
if lum(np.array(F['horizonte'], np.float32)) < .12: v = np.nan_to_num(np.fromfile(D + 'brillo.half', np.float16).reshape(F['H'] * 2, F['W'] * 2, 4)[::-1][..., 2].astype(np.float32)); v = cv2.resize((v < 3).astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)[..., None]; a = a * (1 - v) + cv2.resize(g, (W, H), interpolation=cv2.INTER_AREA) * v      # de noche, el cielo es el de la isla: sus estrellas y su Vía Láctea
if b['color'] and b['dens'] and not (F['pos'][1] < 0 and b['dens'] > .01): d = np.where(z > 4, 2 ** (z - 12), 0); a = a + (np.array(b['color'], np.float32) - a) * (1 - np.exp(-(b['dens'] * d) ** 2))[..., None]
if F['pos'][1] < 0 and b['dens'] and b['dens'] > .01:                        # bajo el agua: de cerca, la luz de Unreal; a lo lejos (y donde sólo hay agua), la foto de la isla con sus peces
    G = cv2.resize(g, (W, H), interpolation=cv2.INTER_AREA); d = np.where(z > 4, 2 ** (z - 12), 1e3); w = np.exp(-(b['dens'] * d * 1.3) ** 2)
    for o in (np.array(b['color'], np.float32), a[H // 20, W // 20].copy(), a[H // 20, -W // 20].copy()): w = w * np.clip((np.abs(a - o).max(2) / max(o.max(), 1e-3) - .04) / .08, 0, 1)
    w = cv2.GaussianBlur(w.astype(np.float32), (0, 0), 2)[..., None]; a = a * (G.mean() / max(a.mean(), 1e-4)) ** .5; a = a * w + G * (1 - w)
fu = D + 'fuego.half'
if os.path.exists(fu):                                                     # las flamas, sólo donde de verdad brillan en la foto de la isla (de día casi no se ven)
    f = np.clip(np.nan_to_num(np.fromfile(fu, np.float16).reshape(F['H'], F['W'], 4)[::-1][..., :3].astype(np.float32), posinf=30), 0, 30); f *= np.clip((lum(f) / np.maximum(lum(g), 1e-3) - .45) / .25, 0, 1)[..., None]; a = a + cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA)
tono = lambda im: np.exp(np.log(np.clip(cv2.resize(im, (120, 68), interpolation=cv2.INTER_AREA), 1e-3, 3)).reshape(-1, 3).mean(0)); q = tono(g) / tono(a); q = (q / lum(q)) ** .4; a = a * np.clip(q, .82, 1.22).astype(np.float32)   # el mismo ambiente de color que la foto de la isla
p = lambda im: np.exp(np.log(np.clip(cv2.resize(lum(im), (240, 135), interpolation=cv2.INTER_AREA), 2e-4, 4)).mean())
def foto_metro(im, e):                                                     # el mismo fotómetro de la isla (revelado.js): cuánto abre la cámara sola
    q = cv2.resize(im, (12, 9), interpolation=cv2.INTER_AREA); j, i = np.mgrid[0:9, 0:12]; x, y = (i + .5) / 12, 1 - (j + .5) / 9; w = 1.25 - np.hypot((x - .5) * 1.2, y - .42); m = (np.log2(np.clip(lum(q) * e, .004, 1.6)) * w).sum() / w.sum(); return np.clip((.40 / 2 ** m) ** .72, .8, R.get('abre', 3.2))
e = R['exposicion'] * float(os.environ.get('EXPO', 1)); e *= foto_metro(a, R['exposicion']); print(F['id'], 'expo', round(float(e), 2), 'media', p(a), 'guía', p(g))
h = np.zeros_like(a); s = np.minimum(a, 24 / max(e, .1) * 3)
for sg in (6, 18, 54, 150): h += cv2.resize(cv2.GaussianBlur(cv2.resize(s, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), sg * W / 3840 / 4 * 2), (W, H), interpolation=cv2.INTER_LINEAR) / 4
a = a + (h - a) * R['halo'] * 1.3
c = a * e * np.array(R['balance'], np.float32); l = lum(c)[..., None]; c = np.maximum(l + (c - l) * R['vivo'], 0)
M = lambda *v: np.array(v, np.float32).reshape(3, 3)                          # por columnas, como en la tarjeta: v @ M
c = c @ M(.6274, .0691, .0164, .3293, .9195, .0880, .0433, .0113, .8956) @ M(.856627153315983, .137318972929847, .11189821299995, .0951212405381588, .761241990602591, .0767994186031903, .0482516061458583, .101439036467562, .811302368396859)
x = np.clip((np.log2(np.maximum(c, 1e-10)) + 12.47393) / (4.026069 + 12.47393), 0, 1); x2 = x * x; x4 = x2 * x2; c = 15.5 * x4 * x2 - 40.14 * x4 * x + 31.96 * x4 - 6.868 * x2 * x + .4298 * x2 + .1191 * x - .00232
c = np.maximum(c @ M(1.1271005818144368, -.1413297634984383, -.14132976349843826, -.11060664309660323, 1.157823702216272, -.11060664309660294, -.016493938717834573, -.016493938717834257, 1.2519364065950405), 0) ** 2.2
c = np.clip(c @ M(1.6605, -.1246, -.0182, -.5876, 1.1329, -.1006, -.0728, -.0083, 1.1187), 0, 1) ** R['punch']; l = lum(c)[..., None]; c = np.clip(l + (c - l) * R['sat'], 0, 1)
s = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055); s = s + (s - cv2.GaussianBlur(s, (0, 0), 1.1)) * .25; s = np.clip(s * 255 + np.random.default_rng(1).uniform(-.5, .5, s.shape[:2])[..., None], 0, 255).round().astype(np.uint8)[..., ::-1]
w = lambda n, im, q: cv2.imwrite(O + F['id'] + n, im, [cv2.IMWRITE_WEBP_QUALITY, q]); r = lambda an: cv2.resize(s, (an, round(H * an / W)), interpolation=cv2.INTER_AREA)
w('.4k.webp', s, 94); w('.webp', r(round(W / 1.5)) if W > 2600 else s, 90); w('.m.webp', r(min(720, W)), 80)
