# RLR · Isla La Encantada — Ricardo López Reyero
# Los cielos reales de las fotos en Unreal: fotografías de cielo de Poly Haven (dominio público, CC0). Baja cada uno, pone su sol al centro y le quita el disco:
# el sol de verdad lo pone Unreal en la dirección exacta que trae la isla.
#   python cielo.py <carpeta de cielos> [8k|16k]
import sys, os, json, urllib.request, numpy as np, cv2, OpenEXR
_RLR = "Ricardo López Reyero"
CIELOS = ['qwantani_morning_puresky', 'kloofendal_48d_partly_cloudy_puresky', 'qwantani_late_afternoon_puresky', 'qwantani_sunset_puresky', 'belfast_sunset_puresky', 'rosendal_park_sunset_puresky', 'qwantani_dusk_1_puresky', 'qwantani_dusk_2_puresky', 'qwantani_night_puresky']
if __name__ == '__main__':
    os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'; D = sys.argv[1] + '/'; R = sys.argv[2] if len(sys.argv) > 2 else '8k'; os.makedirs(D, exist_ok=True); ficha = {}
    for n in CIELOS:
        f = f'{D}{n}_{R}.hdr'
        if not os.path.exists(f): q = urllib.request.Request(f'https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/{R}/{n}_{R}.hdr', headers={'User-Agent': 'Mozilla/5.0'}); open(f, 'wb').write(urllib.request.urlopen(q, timeout=300).read())
        a = cv2.imread(f, cv2.IMREAD_UNCHANGED)[..., ::-1].astype(np.float32); h, w = a.shape[:2]; l = a @ np.array([.2126, .7152, .0722], np.float32); ch = cv2.resize(l, (1024, 512), interpolation=cv2.INTER_AREA); arriba = ch[:256] * np.sin((np.arange(256) + .5) / 512 * np.pi)[:, None]
        y, x = np.unravel_index(cv2.GaussianBlur(ch[:290], (0, 0), 3).argmax(), (290, 1024)); med = float(np.median(ch[:256])); tope = max(med * 60, float(np.percentile(ch[:256], 99.0)))
        k = np.minimum(1, tope / np.maximum(l, 1e-9))[..., None]; a *= k; a = np.roll(a, w // 2 - int((x + .5) / 1024 * w), 1) if 'night' not in n else a; m = float((np.minimum(ch[:256], tope) * np.sin((np.arange(256) + .5) / 512 * np.pi)[:, None]).mean() * np.pi / 2)
        OpenEXR.File({'compression': OpenEXR.NO_COMPRESSION, 'type': OpenEXR.scanlineimage}, {'RGB': np.ascontiguousarray(a.astype(np.float16))}).write(f'{D}{n}.exr'); c3 = cv2.resize(a, (1024, 512), interpolation=cv2.INTER_AREA); ficha[n] = dict(medio=m, hor=np.median(c3[222:252].reshape(-1, 3), 0).tolist(), cen=np.median(c3[:110].reshape(-1, 3), 0).tolist(), alto=90 - (y + .5) / 512 * 180); cv2.imwrite(f'{D}{n}.jpg', (np.clip(cv2.resize(a, (1024, 512), interpolation=cv2.INTER_AREA) / m * .35, 0, 1) ** (1 / 2.2) * 255)[..., ::-1]); print(n, ficha[n], flush=True)
    json.dump(ficha, open(D + 'cielos.json', 'w'))
