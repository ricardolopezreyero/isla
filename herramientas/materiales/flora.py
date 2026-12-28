# RLR · Isla La Encantada — Ricardo López Reyero
"""Hornea la flora escaneada (CC0, Poly Haven) en los atlas que usa web/mundo/js/naturaleza/flora.js.

  <python con bpy> flora.py            todo: baja, recorta hojas, hornea tarjetas, arma atlas y cortezas
  <python con bpy> flora.py hojas|tarjetas[:nombre,nombre]|atlas|cortezas|creditos      un solo paso

Cómo: 1) cada HOJA, pétalo o fronda se recorta de su escaneo (color, normal y alfa) y se endereza (base a la izquierda);
2) con esas hojas de verdad se arman RAMAS en tres dimensiones (ramitas, hojas con su giro, su caída y su revés) y se
retratan de frente, sin luz: color con su oclusión, normal y alfa; 3) todo cae en un atlas de 2048 (y uno de 1024 para
la calidad baja) con el color derramado bajo los bordes; 4) las cortezas van en tiras de capas que se repiten.
Medidas de cada azulejo en TILES (ahí se cambia el tamaño o se agrega uno) y su receta en RECETAS.
"""
import glob, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import escaneados as E
_RLR = "Ricardo López Reyero"
TMP = os.path.join(os.path.dirname(E.CACHE), 'flora', 'horno')
SALE = os.path.normpath(os.path.join(AQUI, '../../web/mundo/tex/flora'))
os.makedirs(TMP, exist_ok=True); os.makedirs(SALE, exist_ok=True)

# ── 1) Biblioteca de hojas de verdad ────────────────────────────────────────────────────────
# modelo → (canal de alfa, resolución, filtro de malla para separar islas UV o None)
FUENTES = {
    'anthurium_botany_01': ('Alpha', '2k', None), 'calathea_orbifolia_01': ('Alpha', '1k', None), 'fern_02': ('Alpha', '2k', None),
    'flower_gazania': ('Alpha', '1k', ''), 'flower_ursinia': ('Alpha', '1k', ''), 'grass_medium_01': ('Alpha', '2k', ''),
    'island_tree_01': ('leaves_alpha', '1k', None), 'jacaranda_tree': ('leaves_alpha', '2k', None), 'pachira_aquatica_01': ('leaves_alpha', '1k', 'leaves'),
    'periwinkle_plant': ('opacity', '1k', ''), 'potted_plant_02': ('leaves_alpha', '1k', 'leaves'), 'shrub_01': ('Alpha', '1k', ''),
    'shrub_03': ('Alpha', '1k', ''), 'shrub_sorrel_01': ('Alpha', '1k', ''), 'tree_small_02': ('leaves_alpha', '1k', 'leaves'),
}
# nombre: (modelo, caja en milésimas de 1024, hacia dónde queda la base)
B = 'abajo'; I = 'izq'; D = 'der'; A = 'arriba'
HOJAS = {
    'mango0': ('island_tree_01', (16, 20, 149, 402), B), 'mango1': ('island_tree_01', (168, 20, 346, 402), B), 'mango2': ('island_tree_01', (710, 20, 836, 424), B),
    'mango3': ('island_tree_01', (369, 31, 495, 370), B), 'mango4': ('island_tree_01', (529, 50, 665, 372), B), 'mango5': ('island_tree_01', (222, 590, 364, 1024), B),
    'mango6': ('island_tree_01', (432, 617, 575, 1024), B), 'mango7': ('island_tree_01', (17, 644, 187, 1024), B),
    'pachira0': ('pachira_aquatica_01', (499, 42, 912, 466), B), 'pachira1': ('pachira_aquatica_01', (41, 47, 471, 551), B),
    'pachira2': ('pachira_aquatica_01', (509, 466, 928, 919), B), 'pachira3': ('pachira_aquatica_01', (21, 471, 479, 1009), B),
    'jaca0': ('jacaranda_tree', (165, 23, 1012, 484), I), 'jaca1': ('jacaranda_tree', (0, 332, 439, 712), I), 'jaca2': ('jacaranda_tree', (250, 604, 1024, 1019), D),
    'vinca0': ('periwinkle_plant', (619, 816, 897, 993), I), 'vinca1': ('periwinkle_plant', (324, 819, 624, 993), I), 'vinca2': ('periwinkle_plant', (564, 675, 763, 777), I),
    'vinca3': ('periwinkle_plant', (209, 121, 378, 204), I), 'vinca4': ('periwinkle_plant', (600, 68, 769, 147), I), 'vinca5': ('periwinkle_plant', (149, 231, 257, 421), B),
    'vincaAm': ('periwinkle_plant', (434, 144, 622, 240), I),
    'ficus0': ('tree_small_02', (246, 423, 422, 513), D), 'ficus1': ('tree_small_02', (267, 546, 434, 644), D), 'ficus2': ('tree_small_02', (75, 745, 238, 841), D), 'ficusR': ('tree_small_02', (566, 46, 872, 641), B),
    'hibis0': ('shrub_01', (449, 15, 703, 411), B), 'hibis1': ('shrub_01', (759, 131, 905, 358), B), 'hibis2': ('shrub_01', (726, 402, 950, 789), B), 'hibis3': ('shrub_01', (205, 418, 486, 825), B),
    'hibis4': ('shrub_01', (586, 725, 684, 902), B), 'hibisSeca': ('shrub_01', (59, 79, 205, 306), B),
    'corazon0': ('shrub_03', (325, 123, 522, 358), B), 'corazon1': ('shrub_03', (31, 318, 319, 663), B), 'corazon2': ('shrub_03', (489, 618, 767, 956), B), 'corazon3': ('shrub_03', (473, 388, 604, 594), B),
    'anturio0': ('anthurium_botany_01', (493, 30, 1012, 242), I), 'anturio1': ('anthurium_botany_01', (35, 58, 464, 224), I), 'anturio2': ('anthurium_botany_01', (17, 502, 704, 744), D),
    'anturio3': ('anthurium_botany_01', (46, 742, 734, 999), I), 'anturio4': ('anthurium_botany_01', (789, 427, 982, 976), B),
    'calatea0': ('calathea_orbifolia_01', (45, 22, 431, 472), B), 'calatea1': ('calathea_orbifolia_01', (474, 15, 900, 449), B), 'calatea2': ('calathea_orbifolia_01', (44, 535, 431, 975), B),
    'oreja0': ('potted_plant_02', (31, 7, 455, 644), B), 'oreja1': ('potted_plant_02', (400, 459, 926, 1020), B), 'oreja2': ('potted_plant_02', (95, 566, 385, 1009), B),
    'tallo': ('potted_plant_02', (887, 368, 927, 913), B), 'tallo2': ('potted_plant_02', (975, 411, 1020, 1006), B),
    'helecho0': ('fern_02', (90, 114, 241, 972), B), 'helecho1': ('fern_02', (320, 25, 467, 782), B), 'helecho2': ('fern_02', (731, 111, 857, 918), B),
    'brizna0': ('grass_medium_01', (860, 189, 929, 596), B), 'brizna1': ('grass_medium_01', (765, 201, 784, 578), B), 'brizna2': ('grass_medium_01', (797, 198, 813, 624), B),
    'brizna3': ('grass_medium_01', (823, 201, 838, 627), B), 'brizna4': ('grass_medium_01', (742, 218, 756, 608), B), 'brizna5': ('grass_medium_01', (842, 206, 862, 637), B),
    'espiga0': ('grass_medium_01', (944, 16, 996, 235), B), 'espiga1': ('grass_medium_01', (842, 18, 927, 171), B), 'espiga2': ('grass_medium_01', (489, 314, 594, 614), B), 'espiga3': ('grass_medium_01', (958, 229, 1018, 569), B),
    'florVinca': ('periwinkle_plant', (295, 252, 539, 500), B), 'florGazania': ('flower_gazania', (18 + 3, 676, 351, 1001), B), 'florUrsinia': ('flower_ursinia', (484, 232, 796, 498), B),
    'petalo0': ('shrub_sorrel_01', (584, 438, 687, 578), B), 'petalo1': ('shrub_sorrel_01', (693, 501, 826, 618), I), 'petalo2': ('shrub_sorrel_01', (674, 627, 823, 745), I),
    'petaloL0': ('flower_gazania', (21, 25, 189, 66), D), 'petaloL1': ('flower_gazania', (212, 194, 345, 307), D), 'petaloL2': ('flower_gazania', (918, 203, 1001, 360), B),
}
# Hojas sueltas que van tal cual al atlas o se blanquean para teñirse con el color de cada especie
BLANCAS = {'petalo0', 'petalo1', 'petalo2', 'petaloL0', 'petaloL1', 'petaloL2'}
MADERA = 'bark_brown_01'


def fuentes():
    for i, (al, res, _) in FUENTES.items():
        f = E.archivos(i); pre = al.replace('_alpha', '_') if al.startswith('leaves') else ''
        g = lambda *n: next(k for k in n if k in f)
        for nom, k in (('color', g(pre + 'diff', pre + 'diffuse', 'Diffuse')), ('normal', g(pre + 'nor_gl', 'nor_gl')), ('alfa', al)):
            v = f[k][res]; v = (v.get('png') if nom == 'alfa' else None) or v.get('jpg') or v.get('png')
            E.baja(v['url'], f"{E.CACHE}/hojas/{i}/{nom}{os.path.splitext(v['url'])[1]}")
        if FUENTES[i][2] is not None: E.modelo(i, '1k')


def islas(i, S, filtro):
    """Máscara de lo que la malla del escaneo sí usa de su textura (separa hojas que se tocan en el alfa)."""
    b = f'{E.CACHE}/mod/{i}_1k'; j = json.load(open(f'{b}/{i}.gltf')); bufs = [open(f"{b}/{x['uri']}", 'rb').read() for x in j['buffers']]
    def acc(k):
        a = j['accessors'][k]; v = j['bufferViews'][a['bufferView']]; n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]; t = {5123: np.uint16, 5125: np.uint32, 5126: np.float32}[a['componentType']]
        return np.frombuffer(bufs[v['buffer']], t, a['count'] * n, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, n)
    im = Image.new('L', (S, S)); d = ImageDraw.Draw(im)
    for m in j['meshes']:
        for p in m['primitives']:
            if filtro and filtro not in j['materials'][p['material']]['name']: continue
            U = acc(p['attributes']['TEXCOORD_0'])
            for t in (U[acc(p['indices']).reshape(-1, 3)[:60000]] * S).reshape(-1, 6): d.polygon([float(x) for x in t], fill=255)
    return im


def derrama(rgb, a, pasos=14):
    """Extiende el color hacia lo transparente (pirámide): los bordes no salen negros ni grises al filtrar."""
    c = rgb.astype(np.float32) * a[..., None]; w = a.astype(np.float32); piso = [(c, w)]
    while min(piso[-1][1].shape) > 1:
        c, w = piso[-1]; h, l = (w.shape[0] + 1) // 2 * 2, (w.shape[1] + 1) // 2 * 2
        c = np.pad(c, ((0, h - c.shape[0]), (0, l - c.shape[1]), (0, 0)), 'edge'); w = np.pad(w, ((0, h - w.shape[0]), (0, l - w.shape[1])), 'edge')
        piso.append((c.reshape(h // 2, 2, l // 2, 2, 3).sum((1, 3)), w.reshape(h // 2, 2, l // 2, 2).sum((1, 3))))
    atras = piso[-1][0] / np.maximum(piso[-1][1], 1e-6)[..., None]
    for c, w in piso[-2::-1]:
        atras = np.repeat(np.repeat(atras, 2, 0), 2, 1)[:w.shape[0], :w.shape[1]]
        k = np.clip(w, 0, 1)[..., None]; atras = c / np.maximum(w, 1e-6)[..., None] * k + atras * (1 - k)
    return atras


def hojas():
    fuentes(); cache = {}; W = 4096; x = y = alto = 0; piezas = []
    for n, (mod, caja, base) in HOJAS.items():
        if mod not in cache:
            al, res, filtro = FUENTES[mod]; d = f'{E.CACHE}/hojas/{mod}'
            c = Image.open(f'{d}/color.jpg').convert('RGB'); S = c.size[0]
            a = Image.open(glob.glob(d + '/alfa.*')[0]).convert('L').resize((S, S)); nn = Image.open(f'{d}/normal.jpg').convert('RGB').resize((S, S))
            if filtro is not None: a = Image.fromarray(np.minimum(np.array(a), np.array(islas(mod, S, filtro))))
            cache[mod] = (c, nn, a, S)
        c, nn, a, S = cache[mod]; e = S / 1024; mg = 3
        q = [int(max(0, caja[0] * e - mg)), int(max(0, caja[1] * e - mg)), int(min(S, caja[2] * e + mg)), int(min(S, caja[3] * e + mg))]
        ca, al, no = c.crop(q), np.array(a.crop(q)), nn.crop(q)
        if not n.startswith('espiga'):                                         # se queda la pieza principal de la caja
            m = Image.fromarray(np.where(al > 90, 255, 0).astype('uint8')); m = m.filter(ImageFilter.MaxFilter(7)) if n.startswith('pachira') else m; ys, xs = np.nonzero(np.array(m)); mejor = None
            for k in range(12):
                p = np.random.RandomState(k).randint(len(xs)); m2 = m.copy(); ImageDraw.floodfill(m2, (int(xs[p]), int(ys[p])), 128); z = np.array(m2) == 128
                if mejor is None or z.sum() > mejor.sum(): mejor = z
            al = np.where(np.array(Image.fromarray(mejor.astype('uint8') * 255).filter(ImageFilter.MaxFilter(5))) > 0, al, 0).astype('uint8')
        ys, xs = np.nonzero(al > 100); P = np.stack([xs, ys], 1).astype(float); cen = P.mean(0)
        v = np.linalg.svd(P - cen, full_matrices=False)[2][0] if len(P) < 60000 else np.linalg.eigh(np.cov((P - cen).T))[1][:, -1]
        dirb = {B: (0, 1), A: (0, -1), I: (-1, 0), D: (1, 0)}[base]
        if n.startswith(('pachira', 'flor', 'calatea', 'oreja', 'corazon', 'hibis')): v = np.array(dirb, float)
        if v @ np.array(dirb) < 0: v = -v                                        # v: de la punta hacia la base
        ang = math.degrees(math.atan2(-v[1], -v[0]))                              # dirección base→punta en la imagen
        r = lambda im, f=0: im.rotate(ang, Image.BICUBIC, expand=True, fillcolor=f)
        rgb = derrama(np.array(ca), (al / 255.0) ** 2)
        if n.startswith('brizna'):                                             # palma sana: el matiz se empareja, las estrías y manchas quedan
            l = rgb @ np.array([.3, .6, .1]); l = np.clip(l / np.median(l[al > 128]), .55, 1.5)[..., None]; rgb = rgb * .28 + l * np.array([64, 88, 34]) * .72
        if n in BLANCAS:
            l = rgb @ np.array([.35, .5, .15]); l = l / np.percentile(l[al > 128], 80); rgb = np.repeat(np.clip(l ** 0.8, .3, 1.08)[..., None], 3, 2) * 226
        ca2, al2, no2 = r(Image.fromarray(np.clip(rgb, 0, 255).astype('uint8')), None), np.array(r(Image.fromarray(al))), np.array(r(no, (128, 128, 255))).astype(float)
        t = math.radians(ang); nx, ny = no2[..., 0] - 128, no2[..., 1] - 128     # la normal gira con la hoja (y hacia arriba)
        no2[..., 0], no2[..., 1] = nx * math.cos(t) - ny * math.sin(t) + 128, nx * math.sin(t) + ny * math.cos(t) + 128
        ys, xs = np.nonzero(al2 > 60); g = (max(0, xs.min() - 1), max(0, ys.min() - 1), min(al2.shape[1], xs.max() + 2), min(al2.shape[0], ys.max() + 2))
        ca2, al2, no2 = ca2.crop(g), al2[g[1]:g[3], g[0]:g[2]], no2[g[1]:g[3], g[0]:g[2]]
        w, h = ca2.size
        if x + w + 8 > W: x = 0; y += alto + 8; alto = 0
        piezas.append((n, x + 4, y + 4, w, h, np.array(ca2), al2, np.clip(no2, 0, 255))); x += w + 8; alto = max(alto, h)
    H = y + alto + 8 + 264; C = np.zeros((H, W, 3), np.float32); AL = np.zeros((H, W), np.uint8); N = np.full((H, W, 3), 128, np.float32); N[..., 2] = 255; J = {}
    for n, x, y, w, h, c, a, no in piezas:
        C[y:y + h, x:x + w] = c; AL[y:y + h, x:x + w] = a; N[y:y + h, x:x + w] = no
        ext = []                                                                # contorno por estaciones (el máximo de su tramo: no se cortan dientes ni puntas)
        for k in range(13):
            f = np.nonzero((a[:, max(0, int((k - .62) * w / 12)):max(1, min(w, int((k + .62) * w / 12) + 1))] > 40).any(1))[0]; ext.append([int(f[0]), int(f[-1])] if len(f) else [h // 2, h // 2])
        J[n] = dict(x=x, y=y, w=w, h=h, ext=ext)
    f = derrama(C, (AL / 255.0) ** 2); f[AL > 250] = C[AL > 250]
    y0 = H - 260                                                               # franja opaca: madera, blanco liso
    t = E.textura(MADERA, '1k'); f[y0:y0 + 256, 0:1024] = np.array(Image.open(t['color']).convert('RGB').rotate(90).resize((1024, 1024)))[:256]; N[y0:y0 + 256, 0:1024] = np.array(Image.open(t['normal']).convert('RGB').resize((1024, 1024)))[:256]
    f[y0:y0 + 256, 1024:1280] = 235; AL[y0:y0 + 256, :1280] = 255
    J['madera'] = dict(x=0, y=y0, w=1024, h=256, ext=[[0, 255]] * 13); J['blanco'] = dict(x=1026, y=y0 + 2, w=250, h=250, ext=[[0, 249]] * 13)
    Image.fromarray(np.dstack([np.clip(f, 0, 255).astype('uint8'), AL])).save(TMP + '/bib_c.png'); Image.fromarray(N.astype('uint8')).save(TMP + '/bib_n.png')
    json.dump(dict(W=W, H=H, hojas=J), open(TMP + '/bib.json', 'w')); print('biblioteca', W, H, len(J), 'hojas')


# ── 2) Constructor de ramas en 3D ───────────────────────────────────────────────────────────
nrm = lambda v: v / max(1e-9, np.linalg.norm(v))
V3 = lambda *a: np.array(a, float)


class Rama:
    """Malla de un azulejo. Unidades: 1 = ancho del azulejo; la cámara mira desde +z."""
    def __init__(s, semilla, bib): s.r = np.random.RandomState(semilla); s.b = bib; s.v, s.f, s.u, s.c, s.n0 = [], [], [], [], 0

    def u01(s, a=0, b=1): return a + (b - a) * s.r.rand()

    def hoja(s, n, p, d, nor, L, ancho=1.0, curva=0.5, pliegue=0.25, tono=(1, 1, 1), tono1=None, K=6, M=4, onda=0.0, pie=0.0):
        """Hoja `n` que nace en p, sale hacia d con el haz mirando a nor; curva: cuánto cae; pliegue: V del nervio."""
        q = s.b['hojas'][n]; d = nrm(np.array(d, float)); nor = nrm(np.array(nor, float) - d * np.dot(nor, d)); l = np.cross(nor, d); e = L / q['w']; c = np.array(p, float) - d * L * pie; ang = 0; t1 = tono if tono1 is None else tono1; fase = s.u01(0, 6)
        for k in range(K + 1):
            t = k / K; ex = q['ext']; i = t * 12; a, b = ex[int(math.floor(i))], ex[int(math.ceil(i))]
            y0, y1 = min(a[0], b[0]) - 2, max(a[1], b[1]) + 2; m = q['h'] / 2
            dd = d * math.cos(ang) - nor * math.sin(ang); nn = nor * math.cos(ang) + d * math.sin(ang)
            if k: c = c + dd * (L / K)
            for j in range(M + 1):
                y = y0 + (y1 - y0) * j / M; o = (m - y) * e * ancho
                s.v.append(c + l * o * math.cos(pliegue) + nn * (abs(o) * math.sin(pliegue) + onda * L * math.sin(t * 9 + fase + (o > 0) * 1.7) * abs(o) / (L * .3)))
                s.u.append(((q['x'] + t * q['w']) / s.b['W'], 1 - (q['y'] + y) / s.b['H'])); s.c.append([tono[z] * (1 - t) + t1[z] * t for z in range(3)])
            ang += curva / K * (0.4 + 1.2 * t)
        for k in range(K):
            for j in range(M): a = s.n0 + k * (M + 1) + j; s.f.append((a, a + 1, a + M + 2, a + M + 1))
        s.n0 += (K + 1) * (M + 1); return c

    def tubo(s, pts, r0, r1, tono=(1, 1, 1), de='madera', lados=6):
        q = s.b['hojas'][de]; P = [np.array(p, float) for p in pts]; n = len(P); g = s.u01(0, .7)
        for k, p in enumerate(P):
            t = k / (n - 1); T = nrm(P[min(n - 1, k + 1)] - P[max(0, k - 1)]); a = nrm(np.cross(T, V3(0.03, 0.05, 1))); b = np.cross(T, a); r = r0 + (r1 - r0) * t
            for j in range(lados + 1): w = j / lados * 2 * math.pi; s.v.append(p + (a * math.cos(w) + b * math.sin(w)) * r); s.u.append(((q['x'] + q['w'] * (.02 + .9 * t)) / s.b['W'], 1 - (q['y'] + q['h'] * (.06 + (.88 * ((j / lados + g) % 1 if de == 'madera' else j / lados)))) / s.b['H'])); s.c.append(tono)
        for k in range(n - 1):
            for j in range(lados): a = s.n0 + k * (lados + 1) + j; s.f.append((a, a + 1, a + lados + 2, a + lados + 1))
        s.n0 += n * (lados + 1)

    def bola(s, p, rx, ry, rz, tono):
        q = s.b['hojas']['blanco']; N, M = 6, 9
        for i in range(N + 1):
            for j in range(M + 1): a, b = i / N * math.pi, j / M * 2 * math.pi; n = V3(math.sin(a) * math.cos(b), math.cos(a), math.sin(a) * math.sin(b)); s.v.append(np.array(p) + n * (rx, ry, rz)); s.u.append(((q['x'] + 20 + 200 * j / M) / s.b['W'], 1 - (q['y'] + 20 + 200 * i / N) / s.b['H'])); s.c.append([x * (.78 + .22 * n[1]) for x in tono])
        for i in range(N):
            for j in range(M): a = s.n0 + i * (M + 1) + j; s.f.append((a, a + 1, a + M + 2, a + M + 1))
        s.n0 += (N + 1) * (M + 1)


def verde(R, prof=0.0, seco=0.0):
    """Tono de una hoja: brillo y matiz propios; las de atrás más hondas."""
    k = R.u01(.80, 1.16) * (1 - .30 * prof); y = R.u01(-.09, .11) + seco
    return (k * (1 + y), k * (1 + y * .25), k * (1 - y * 1.1))


def rama(R, hojas, L, ramitas=11, por=9, largo=.40, angulo=(62, 26), tilt=.75, roseta=5, curva=.7, pliegue=.25, grueso=.0085, prof=.10, ancho=1.0, dos=True, tono=None, pie=0.0, eje=.80, separa=58, copa=.5, mad=(.62, .55, .5)):
    """Rama plana en abanico: eje de izquierda a derecha, ramitas alternas y hojas en espiral con roseta en cada punta."""
    fase = R.u01(0, 6); E0 = lambda t: V3(.012 + eje * t, .022 * math.sin(t * 4 + fase) * t, .02 * math.sin(t * 3 + fase))
    R.tubo([E0(k / 8) for k in range(9)], grueso, grueso * .35, mad)
    borde = lambda x: (copa - .010) * math.pow(max(0, 1 - abs((x - .54) / .475) ** 2.6), .46)       # contorno ovalado: ninguna rama es cuadrada
    def pon(p, d, nz, z):
        n = hojas[int(R.r.randint(len(hojas)))]; l = L * R.u01(.72, 1.12); q = p + d * l
        cabe = lambda q: .01 < q[0] < .988 and abs(q[1]) < borde(q[0]) * R.u01(.86, 1)
        if not cabe(q): l *= .66; q = p + d * l
        if not cabe(q): return
        R.hoja(n, p, d, nz, l, ancho, curva * R.u01(.3, 1.4), pliegue * R.u01(.4, 1.5), tono(R, z) if tono else verde(R, z), pie=pie)
    def viste(a, b, c, m, z, fin=roseta):
        """Hojas a lo largo de la ramita a→b (curvada por c)."""
        cur = lambda t: a * (1 - t) ** 2 + 2 * c * t * (1 - t) + b * t * t
        R.tubo([cur(k / 5) for k in range(6)], grueso * .5, grueso * .18, mad)
        for i in range(m):
            t = .12 + .86 * (i + .5) / m; p = cur(t); d = nrm(cur(min(1, t + .05)) - cur(t - .05)); lado = 1 if i % 2 else -1; w = math.radians(separa * R.u01(.7, 1.3)) * lado
            e = V3(d[0] * math.cos(w) - d[1] * math.sin(w), d[0] * math.sin(w) + d[1] * math.cos(w), R.u01(-.45, .45)); pon(p, nrm(e), nrm(V3(R.r.randn() * tilt * .6, R.r.randn() * tilt * .6 + .15, 1)), z)
        d = nrm(b - c)
        for i in range(fin): w = math.radians((i - (fin - 1) / 2) * 150 / max(1, fin - 1) + R.u01(-12, 12)) if fin > 1 else 0; pon(b, nrm(V3(d[0] * math.cos(w) - d[1] * math.sin(w), d[0] * math.sin(w) + d[1] * math.cos(w), R.u01(-.2, .5))), nrm(V3(R.r.randn() * tilt * .5, R.r.randn() * tilt * .5 + .2, 1)), z * .6)
    capas = ([(1.0, -prof)] if dos else []) + [(0.0, 0.0)]
    for z, dz in capas:                                                       # una capa de atrás, en penumbra y más rala, y la de adelante: ramitas sueltas con aire entre ellas
        for i in range(ramitas if z == 0 else ramitas * 2 // 3):
            t = .07 + .93 * (i + R.u01(0, 1)) / (ramitas if z == 0 else ramitas * 2 // 3); lado = 1 if (i + (z > 0)) % 2 else -1; w = math.radians(angulo[0] + (angulo[1] - angulo[0]) * t + R.u01(-15, 15)) * lado
            l = largo * (.55 + .75 * math.sin(math.pi * min(1, .16 + .80 * t))) * R.u01(.50, 1.22); a = E0(t) + V3(0, 0, dz); b = a + V3(math.cos(w), math.sin(w), R.u01(-.12, .12)) * l
            
            for _ in range(8):
                if b[0] < .97 - L * .4 and abs(b[1]) < borde(b[0]) - L * .42: break
                b = a + (b - a) * .86
            viste(a, b, (a + b) / 2 + V3(0, -.03 * lado, R.u01(0, .03)), max(2, int(por * (.6 + .5 * l / largo))), z)
        viste(E0(.8) + V3(0, 0, dz), E0(1.0) + V3(0, 0, dz), E0(.9) + V3(0, 0, dz), por // 2 + 1, z)


def fronda(R, w, h, n, ang, largo, ancho, caida, verdes, seca=.05, colgada=.05):
    """Hoja de palma: raquis que se afina y dos filas de folíolos de brizna escaneada, con huecos, quiebres y puntas secas."""
    R.tubo([V3(w * k / 14, 0, .01) for k in range(14)], h * .034, h * .006, (.95, 1.02, .55), 'tallo', 5)
    for lado in (1, -1):
        for i in range(n):
            t = (i + R.u01(.15, .85)) / n; x = w * (.10 + .875 * t); pf = math.pow(math.sin(math.pi * (.10 + .84 * t)), .55); a = math.radians(ang[0] + (ang[1] - ang[0]) * t + R.u01(-4.5, 4.5)) * lado; l = largo * pf * R.u01(.86, 1.05)
            if R.r.rand() < .018: continue
            l = min(l, (h / 2 - .003) / max(.08, abs(math.sin(a)) * .93)); l = min(l, (w * .998 - x) / max(.05, math.cos(a)))
            k = R.u01(.78, 1.15); am = R.u01(-.07, .10); s = R.r.rand() < seca; c0 = (verdes[0] * k * (1 + am), verdes[1] * k, verdes[2] * k * (1 - am)); c1 = (1.5 * k, 1.05 * k, .72 * k) if s else (c0[0] * 1.22, c0[1] * 1.08, c0[2] * .9)
            R.hoja('brizna%d' % R.r.randint(1, 6), V3(x, lado * h * .012, .012 + R.u01(0, .02)), V3(math.cos(a), math.sin(a), R.u01(-.03, .10)), V3(R.u01(-.2, .2), lado * -.35 + R.u01(-.25, .25), 1), l, ancho * R.u01(.8, 1.15), caida * R.u01(.2, 1.6) + (1.2 if R.r.rand() < colgada else 0), .5, c0, c1, K=5, M=2)


def platano(R, w, h):
    """Hoja de platanera: láminas angostas (tira de tallo escaneado) una junto a otra, con las rasgaduras del viento."""
    R.tubo([V3(w * k / 14, 0, .012) for k in range(15)], h * .034, h * .008, (1.25, 1.3, .85), 'tallo2', 6)
    N = 74; per = lambda t: math.pow(max(0, math.sin(math.pi * min(1, .035 + .965 * t))), .42) * (1 - .22 * t)
    for lado in (1, -1):
        abre = 0; grupo = 0; tg = 1
        for i in range(N):
            t = i / (N - 1); x = w * (.075 + .905 * t); a = math.radians(74 - 34 * t); l = h * .475 * per(t) / math.sin(a)
            if grupo <= 0: grupo = R.r.randint(3, 15); abre = R.u01(-.10, .10); tg = R.u01(.90, 1.10)
            grupo -= 1; an = (a + abre * .5) * lado; k = tg * R.u01(.95, 1.05); s0 = R.b['hojas']['tallo']; d = V3(math.cos(an), math.sin(an), 0); z = R.u01(-.015, .02); sg = w * .905 / N * .53
            for s in range(6):                                                # cada lámina: tira que se arquea hacia abajo en la orilla
                f = s / 5
                for j in (-1, 0, 1):
                    l2 = h * .475 * per(min(1, t + j * .5 / N + f * .06)) / math.sin(a) * (1 - .02 * (i % 3)); R.v.append(V3(x + j * sg, lado * h * .010, .012) + d * l2 * f + V3(0, 0, -.15 * h * f * f + z * f + .004 * (1 - abs(j))))
                    R.u.append(((s0['x'] + s0['w'] * (.12 + .72 * f)) / R.b['W'], 1 - (s0['y'] + s0['h'] * (.5 + .28 * j * lado)) / R.b['H'])); g = .84 + .16 * (1 - f); seco = max(0, f - .9) * 4 * (R.r.rand() < .5); R.c.append((.56 * k * g * (1 + seco), .72 * k * g, .55 * k * g))
            for s in range(5):
                for j in range(2): b = R.n0 + s * 3 + j; R.f.append((b, b + 3, b + 4, b + 1)[::-1 if lado > 0 else 1])
            R.n0 += 18


def flor(R, p, n, r, petalos, tono0, tono1, abre=.5, curva=-.3, ancho=1.0, np_=5, centro=None):
    n = nrm(np.array(n, float)); a = nrm(np.cross(n, V3(.31, .87, .1))); b = np.cross(n, a); g = R.u01(0, 6)
    for i in range(np_):
        w = g + i * 2 * math.pi / np_ + R.u01(-.1, .1); d = (a * math.cos(w) + b * math.sin(w)) * math.cos(abre) + n * math.sin(abre)
        R.hoja(petalos[R.r.randint(len(petalos))], np.array(p) + n * .001 * i, d, n - d * .2, r * R.u01(.9, 1.06), ancho, -curva, .10, tono0, tono1, K=4, M=4, onda=.05)
    if centro: R.bola(np.array(p) + n * r * .06, r * .09, r * .09, r * .09, centro)


# ── Recetas de cada azulejo ─────────────────────────────────────────────────────────────────
MANGO, VINCA, HIB = ['mango0', 'mango1', 'mango1', 'mango3', 'mango5', 'mango6', 'mango7'], ['vinca0', 'vinca1', 'vinca2', 'vinca3', 'vinca4', 'ficus1', 'ficus2'], ['hibis0', 'hibis1', 'hibis2', 'hibis3', 'hibis3', 'hibis4']
PET, PETL = ['petalo0', 'petalo1', 'petalo2'], ['petaloL0', 'petaloL1', 'petaloL2']
G = lambda k: (k, k, k)


def t_mango(R, z):                                                            # hoja de sombra: verde hondo, algún brote cobrizo y alguna amarilla
    k = R.u01(.60, .96) * (1 - .28 * z); q = R.r.rand()
    if q < .035: return (1.35 * k, 1.05 * k, .5 * k)
    return (k * R.u01(.60, .80), k * R.u01(.92, 1.03), k * R.u01(.62, .85))
def t_vinca(R, z): k = R.u01(.62, 1.0) * (1 - .28 * z); return (k * R.u01(.80, 1.02), k * .86, k * R.u01(.72, 1.0))
def t_croton(R, z):
    k = R.u01(.8, 1.2) * (1 - .25 * z); return [(2.3 * k, 1.7 * k, .55 * k), (3.0 * k, .75 * k, .5 * k), (2.6 * k, 1.15 * k, .5 * k), (1.0 * k, 1.05 * k, .8 * k), (1.7 * k, 1.5 * k, .6 * k)][R.r.randint(5)]
def t_hib(R, z): k = R.u01(.42, .74) * (1 - .28 * z); return (k * R.u01(.66, .86), k * .92, k * R.u01(.50, .74))
def t_pach(R, z): k = R.u01(.85, 1.35) * (1 - .28 * z); return (k * R.u01(.95, 1.15), k, k * R.u01(.8, 1.0))
def t_jaca(R, z): k = R.u01(.78, 1.12) * (1 - .25 * z); return (k * R.u01(.86, 1.05), k, k * R.u01(.72, .95))


def r_masa(R):                                                                # inflorescencia: racimos de flores de cinco pétalos, con aire y hoja entre uno y otro
    P, G0 = [], [V3(.5, 0, 0)]
    for i in range(900):
        a, d = R.u01(0, 6.283), math.sqrt(R.r.rand()); g = V3(.5 + math.cos(a) * d * .39, math.sin(a) * d * .39, R.u01(-.10, .05))
        if all(np.linalg.norm((g - q)[:2]) > .135 for q in G0): G0.append(g)
    for g in G0:
        r = R.u01(.045, .092); R.tubo([(g * 2 + V3(.5, 0, 0)) / 3 + V3(0, 0, -.13), g - V3(0, 0, .03)], .0026, .0014, (.5, .58, .4))
        for k in range(260):
            a, d = R.u01(0, 6.283), math.sqrt(R.r.rand()); p = g + V3(math.cos(a) * d * r, math.sin(a) * d * r, -.5 * d * d * r + R.u01(-.01, .01))
            if all(np.linalg.norm(p - q) > .030 for q in P): P.append(p); k = R.u01(.70, 1.08); n = V3(math.cos(a) * d * .9 + R.r.randn() * .3, math.sin(a) * d * .9 + R.r.randn() * .3, 1); flor(R, p, n, .034 * R.u01(.8, 1.2), PET, G(.60 * k), G(k), .35, .5, 1.0)


def r_bugan(R):                                                               # varas arqueadas cargadas de brácteas de tres en tres, de papel, con su florecita blanca
    P = []
    for v in range(8):
        a0 = (v - 3.5) / 3.5 * .92 + R.u01(-.08, .08); L = .93 * (1 - .20 * abs(a0)) * R.u01(.86, 1.0); ar = R.u01(-.5, .5); z0 = R.u01(-.08, .03)
        C = lambda t: V3(.015 + math.cos(a0 + ar * t * .5) * L * t, math.sin(a0 + ar * t * .5) * L * t * .60, z0 + .05 * math.sin(t * 3))
        R.tubo([C(k / 8) for k in range(9)], .0055, .0015, (.62, .55, .5))
        for k in range(120):
            t = R.u01(.16, 1.0); w = .075 * math.sin(math.pi * min(1, .15 + .8 * t)) ** .5; p = C(t) + V3(R.r.randn() * .012, R.u01(-w, w), R.u01(-.03, .04))
            if not (.03 < p[0] < .96 and abs(p[1]) < .455) or any(np.linalg.norm(p - q) < .030 for q in P): continue
            P.append(p)
    for p in P:
        k = R.u01(.66, 1.10); n = nrm(V3(R.r.randn() * .55, R.r.randn() * .55, 1)); c = p; a = nrm(np.cross(n, V3(.3, .9, 0))); b = np.cross(n, a); g = R.u01(0, 6); r = R.u01(.032, .044)
        for i in range(3): w = g + i * 2.094; d = (a * math.cos(w) + b * math.sin(w)) * .80 + n * .55; R.hoja('bractea%d' % R.r.randint(3), c, d, n, r, 1.0, -.6, .18, G(.86 * k), G(1.0 * k), K=4, M=4)
        if R.r.rand() < .4: R.bola(c + n * .018, .0045, .0045, .0045, (1.05, 1.05, 1.0))


def r_datil(R):
    for i in range(26):
        x = R.u01(-.40, .40); y1 = R.u01(-.62, -.95); P = [V3(.25, 0, 0) * 0 + V3(.25 + x * .5 * t ** 1.0 * (1.35 - .5 * t), .98 - .03 - (1.90 * abs(y1 - 0) * .5 + .45) * t ** 1.3, R.u01(-.02, .02) + .06 * math.cos(i)) for t in np.linspace(0, 1, 8)]
        R.tubo(P, .0045, .0025, (.95, .60, .22), 'blanco', 4)
        for k in range(11):
            t = .32 + .68 * k / 10; q = P[min(7, int(t * 7))] * (1 - (t * 7) % 1) + P[min(7, int(t * 7) + 1)] * ((t * 7) % 1); v = R.r.rand(); c = (.92, .52 + v * .2, .12) if v < .5 else (.62, .26, .08) if v < .85 else (.30, .12, .06)
            R.bola(q + V3(R.u01(-.014, .014), 0, R.u01(-.01, .02)), .0125, .021, .0125, c)


def r_papaya(R):                                                              # palmeada de once lóbulos, cada uno con sus lobulillos (hojas dentadas escaneadas)
    c = V3(.30, 0, 0); R.tubo([V3(.0, 0, 0), V3(.15, .004, 0), c], .010, .007, (1.05, 1.1, .7), 'tallo', 5)
    for i in range(9):
        a = (i - 4) * .60; L = .66 * (.62 + .38 * math.cos(a * .62)); d = V3(math.cos(a), math.sin(a), 0); k = R.u01(.85, 1.05); to = (.60 * k, .74 * k, .58 * k)
        for q, e, m in ((.30, .62, .50), (.52, .56, .44), (.72, .45, .32)):
            for s in (1, -1): b = a + s * e; R.hoja(HIB[(i + int(q * 9)) % 5], c + d * L * q * .92, V3(math.cos(b), math.sin(b), 0), V3(0, 0, 1), L * m * .72, .62, .1, .1, to)
        R.hoja('hibis0', c, d, V3(0, 0, 1), L, .55, .15, .12, to); R.tubo([c + V3(0, 0, .012), c + d * L * .5 + V3(0, 0, .013), c + d * L * .9 + V3(0, 0, .008)], .0045, .0012, (1.35, 1.4, .95), 'tallo', 4)


def r_orquidea(R):                                                            # falenopsis armada con pétalos escaneados
    c = V3(.5, 0, 0)
    for a, l, an in ((90, .43, .80), (215, .40, .78), (325, .40, .78)): w = math.radians(a); R.hoja('petaloL0', c, V3(math.cos(w), math.sin(w), .05), V3(0, 0, 1), l, 1.9, .2, .1, (.86, .80, .88), (1.03, .99, 1.04))
    for a in (8, 172): w = math.radians(a); R.hoja('petalo1', c + V3(0, .01, .02), V3(math.cos(w), math.sin(w), .08), V3(0, 0, 1), .44, 1.25, .2, .05, (.92, .78, .92), (1.06, 1.03, 1.06))
    R.hoja('petalo0', c + V3(0, 0, .04), V3(0, -1, .5), V3(0, .2, 1), .24, .8, .8, .5, (.95, .62, .20), (.78, .10, .42)); R.bola(c + V3(0, .02, .06), .035, .03, .03, (1.0, .92, .75))


def r_espigas(R):                                                             # zacate alto con espigas
    for i in range(40):
        a = math.radians(90 + R.r.randn() * 13); R.hoja('brizna%d' % R.r.randint(0, 6), V3(.25 + R.r.randn() * .035, -.0, R.u01(-.05, .05)), V3(math.cos(a), math.sin(a), 0), V3(R.u01(-1, 1), 0, 1), R.u01(.45, .88), R.u01(.8, 1.5), R.u01(.0, .6) * (1 if R.r.rand() < .5 else -1), .3, verde(R, .1 + .5 * R.r.rand(), .08))
    for i in range(7): a = math.radians(90 + R.u01(-15, 15)); R.hoja('espiga%d' % (i % 4), V3(.25 + R.r.randn() * .02, .30, .06), V3(math.cos(a), math.sin(a), 0), V3(0, 0, 1), R.u01(.42, .62), 1, .1, .1, (3.2, 2.5, 1.9))


def suelta(n, tono=(1, 1, 1), t1=None):
    return lambda R: R.hoja(n, V3(.004, 0, 0), V3(1, 0, 0), V3(0, 0, 1), .992, 1, 0, 0, tono, t1, K=12, M=6)


def suelta_en(n, h, tono=(1, 1, 1)):
    """Hoja suelta estirada hasta llenar un azulejo de proporción h (alto/ancho)."""
    def f(R): q = R.b['hojas'][n]; R.hoja(n, V3(.003, 0, 0), V3(1, 0, 0), V3(0, 0, 1), .994, h * .98 / (q['h'] / q['w']), 0, 0, tono, K=12, M=6)
    return f


def flor_sola(tono, r=.47):
    return lambda R: R.hoja('florVinca', V3(.5 - r, 0, 0), V3(1, 0, 0), V3(0, 0, 1), 2 * r, 1, 0, 0, tono, K=8, M=8)


def r_plumeria(R):
    for i in range(5):
        w = i * 1.2566 + .3; d = V3(math.cos(w), math.sin(w), .12); R.hoja('petalo%d' % (i % 3), V3(.5, 0, .004 * i), d, V3(-math.sin(w) * .35, math.cos(w) * .35, 1), .47, .92, .15, .05, (1.02, .74, .16), (1.08, 1.07, 1.02), K=6, M=4)


# nombre: (ancho, alto, receta, grosor para la luz que atraviesa) — la receta trabaja en unidades de ancho
TILES = {
    'ramaAncha': (496, 496, lambda R: rama(R, MANGO, .150, 9, 5, .42, tilt=.85, roseta=5, tono=t_mango, curva=.8), 1.0),
    'ramaGrande': (496, 496, lambda R: rama(R, ['pachira0', 'pachira1', 'pachira2', 'pachira3'], .29, 7, 1, .36, tilt=.75, roseta=2, tono=t_pach, pie=.32, curva=.5, separa=70), 1.0),
    'ramaChica': (496, 496, lambda R: rama(R, VINCA, .092, 11, 9, .44, tilt=.9, roseta=5, tono=t_vinca, curva=.5, grueso=.0075), 1.0),
    'ramaFina': (496, 496, lambda R: rama(R, ['jaca0', 'jaca0', 'jaca2', 'jaca1'], .44, 6, 1, .26, tilt=.55, roseta=2, tono=t_jaca, curva=.7, separa=38, grueso=.0075), 1.0),
    'ramaArbusto': (496, 496, lambda R: rama(R, HIB, .150, 9, 4, .40, tilt=.85, roseta=4, tono=t_hib, curva=.7, separa=62), 1.0),
    'florBugan': (496, 496, r_bugan, .9), 'florMasa': (496, 496, r_masa, .8),
    'ramaCroton': (496, 496, lambda R: rama(R, ['anturio0', 'anturio1', 'anturio3', 'mango2', 'mango4'], .27, 7, 3, .30, tilt=.6, roseta=5, tono=t_croton, curva=.8, ancho=.85, separa=45), .7),
    'fronda': (1008, 240, lambda R: fronda(R, 1, .238, 136, (66, 24), .165, 1.65, .5, (.74, 1.0, .82), .02), .8),
    'frondaDatil': (1008, 240, lambda R: fronda(R, 1, .238, 140, (56, 20), .128, 1.15, .12, (.78, 1.0, 1.25), .02, .01), .5),
    'platano': (1008, 240, lambda R: platano(R, 1, .238), 1.0),
    'helecho': (1008, 176, suelta_en('helecho0', .1746), 1.0),
    'helechoB': (1008, 176, suelta_en('helecho2', .1746), 1.0),
    'anturio': (496, 176, suelta_en('anturio3', .355, (1.05, 1.02, .95)), .5),
    'anturioB': (496, 176, suelta_en('anturio0', .355, (1.0, 1.0, .95)), .5),
    'monstera': (240, 240, suelta_en('oreja1', 1, (.86, .92, .86)), .9), 'orejaB': (240, 240, suelta_en('oreja0', 1, (.80, .90, .84)), .9), 'calatea': (240, 240, suelta_en('calatea0', 1), .6),
    'hojaPapaya': (240, 240, r_papaya, 1.0),
    'racimoDatil': (112, 240, None, .1), 'pastoAlto': (112, 240, None, 1.0),
    'palma': (48, 112, 'corteza', 0), 'rugosa': (48, 112, 'corteza', 0), 'lisa': (48, 112, 'corteza', 0), 'liquen': (48, 112, 'corteza', 0), 'tallo': (48, 112, 'corteza', 0), 'oscura': (48, 112, 'corteza', 0),
    'vinca': (112, 112, flor_sola((1, 1, 1)), .8), 'florChica': (112, 112, 'vincaBlanca', .8), 'gazania': (112, 112, suelta('florGazania'), .8), 'ursinia': (112, 112, suelta('florUrsinia'), .8),
    'plumeria': (112, 112, r_plumeria, .8), 'orquidea': (112, 112, r_orquidea, .8), 'petalo': (112, 112, suelta_en('petalo1', 1), .9), 'petaloLargo': (112, 48, suelta_en('petaloL0', .42), .7), 'liso': (48, 48, 'liso', .15),
    'pasto': (240, 112, 'mata', 1.0),
}
VERTICALES = {'racimoDatil': r_datil, 'pastoAlto': r_espigas}                  # azulejos parados: x 0–.5, y 0–1
SATURA = {**dict.fromkeys(['ramaAncha', 'ramaGrande', 'ramaChica', 'ramaArbusto', 'helecho', 'helechoB', 'anturio', 'anturioB', 'hojaPapaya', 'pastoAlto'], .74), 'ramaFina': .82, 'fronda': .84, 'frondaDatil': .84, 'platano': .74, 'monstera': .85, 'orejaB': .85, 'ramaCroton': .9, 'calatea': 1}   # el revelado de la isla ya aviva: las hojas entran un poco más sobrias
LUZ = {'ramaArbusto': (.88, .94, .98), 'fronda': (1.04, 1.18, 1.18), 'frondaDatil': (1.04, 1.14, 1.22), 'platano': (1.05, 1.12, 1.15), 'monstera': (1, 1.02, 1), 'orejaB': (1, 1.02, 1), 'ramaCroton': (1.05, 1.05, 1.05), 'calatea': (1.1, 1.15, 1.1)}
CORTEZAS = {'palma': 'palm_tree_bark', 'rugosa': 'bark_brown_02', 'lisa': 'japanese_sycamore', 'liquen': 'tree_bark_03', 'tallo': 'fever_tree_bark', 'oscura': 'trident_maple_bark'}


def hornea(cuales=None):
    import bpy
    b = json.load(open(TMP + '/bib.json')); os.makedirs(TMP + '/t', exist_ok=True)
    # brácteas: hojas acorazonadas blanqueadas (papel con venas)
    C = np.array(Image.open(TMP + '/bib_c.png'))
    if 'bractea0' not in b['hojas']:
        y0 = b['H'] - 260; x = 1300
        for i, n in enumerate(('corazon0', 'corazon3', 'corazon2')):
            q = b['hojas'][n]; e = min(250 / q['w'], 250 / q['h']); w, h = int(q['w'] * e), int(q['h'] * e); im = Image.fromarray(C[q['y']:q['y'] + q['h'], q['x']:q['x'] + q['w']]).resize((w, h), Image.LANCZOS); a = np.array(im).astype(float); l = a[..., :3] @ np.array([.3, .6, .1]); l = l / np.percentile(l[a[..., 3] > 128], 60); l = np.clip(.55 + .45 * l, 0, 1.12) * 218
            a[..., :3] = l[..., None]; C[y0:y0 + h, x:x + w] = np.clip(a, 0, 255).astype('uint8'); b['hojas'][f'bractea{i}'] = dict(x=x, y=y0, w=w, h=h, ext=[[int(v[0] * e), int(v[1] * e)] for v in q['ext']]); x += 262
        Image.fromarray(C).save(TMP + '/bib_c.png'); json.dump(b, open(TMP + '/bib.json', 'w'))
    for n, (w, h, rec, _) in TILES.items():
        if cuales and n not in cuales: continue
        if isinstance(rec, str): continue
        R = Rama(sum(map(ord, n)), b); vert = n in VERTICALES; (VERTICALES.get(n) or rec)(R)
        bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
        me = bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in R.v], [], R.f); uv = me.uv_layers.new(name='UVMap'); idx = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', idx); uv.data.foreach_set('uv', np.array(R.u, np.float32)[idx].ravel())
        at = me.attributes.new('tono', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.hstack([np.array(R.c, np.float32), np.ones((len(R.c), 1), np.float32)]).ravel()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.update()
        o = bpy.data.objects.new(n, me); s.collection.objects.link(o)
        cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.type = 'ORTHO'
        cam.data.ortho_scale = 1.0 if not vert else 1.0; cam.location = (.5, 0, 5) if not vert else (.25, .5, 5)
        s.render.resolution_x, s.render.resolution_y = w, h; s.render.film_transparent = True; s.render.engine = 'CYCLES'; s.cycles.samples = 28; s.cycles.use_denoising = False; s.cycles.max_bounces = 0; s.cycles.transparent_max_bounces = 24; s.cycles.filter_width = 1.1
        s.render.threads_mode = 'FIXED'; s.render.threads = 3; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '8'
        for paso in ('c', 'n'):
            m = bpy.data.materials.new(paso); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = lambda tipo, **k: (lambda q: ([setattr(q, a, v) for a, v in k.items()], q)[1])(t.nodes.new(tipo)); L = t.links.new
            sal, mz, tr, em = N('ShaderNodeOutputMaterial'), N('ShaderNodeMixShader'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeEmission')
            ic = N('ShaderNodeTexImage', image=bpy.data.images.load(TMP + '/bib_c.png', check_existing=True)); ic.image.alpha_mode = 'CHANNEL_PACKED'; geo = N('ShaderNodeNewGeometry')
            corte = N('ShaderNodeMath', operation='GREATER_THAN'); corte.inputs[1].default_value = .45; L(ic.outputs['Alpha'], corte.inputs[0]); L(corte.outputs[0], mz.inputs[0]); L(tr.outputs[0], mz.inputs[1]); L(em.outputs[0], mz.inputs[2]); L(mz.outputs[0], sal.inputs[0])
            inn = N('ShaderNodeTexImage', image=bpy.data.images.load(TMP + '/bib_n.png', check_existing=True)); inn.image.colorspace_settings.name = 'Non-Color'; nm = N('ShaderNodeNormalMap'); nm.uv_map = 'UVMap'; nm.inputs['Strength'].default_value = 1.0; L(inn.outputs[0], nm.inputs['Color'])
            if paso == 'c':
                at = N('ShaderNodeAttribute', attribute_name='tono'); mu = N('ShaderNodeVectorMath', operation='MULTIPLY'); L(ic.outputs['Color'], mu.inputs[0]); L(at.outputs['Color'], mu.inputs[1])
                rev = N('ShaderNodeMix', data_type='RGBA'); pal = N('ShaderNodeHueSaturation'); pal.inputs['Saturation'].default_value = .84; pal.inputs['Value'].default_value = 1.14; L(mu.outputs[0], pal.inputs['Color'])   # el revés es más pálido
                L(geo.outputs['Backfacing'], rev.inputs[0]); L(mu.outputs[0], rev.inputs[6]); L(pal.outputs[0], rev.inputs[7])
                ao = N('ShaderNodeAmbientOcclusion', samples=12); ao.inputs['Distance'].default_value = .09; cu = N('ShaderNodeMapRange'); cu.inputs['From Min'].default_value = .12; cu.inputs['From Max'].default_value = .85; cu.inputs['To Min'].default_value = .30; cu.inputs['To Max'].default_value = 1.0; L(ao.outputs['AO'], cu.inputs[0])
                f = N('ShaderNodeVectorMath', operation='SCALE'); L(rev.outputs[2], f.inputs[0]); L(cu.outputs[0], f.inputs['Scale']); L(f.outputs[0], em.inputs[0]); s.view_settings.view_transform = 'Standard'
            else:
                sep = N('ShaderNodeSeparateXYZ'); L(nm.outputs[0], sep.inputs[0]); sg = N('ShaderNodeMath', operation='SIGN'); L(sep.outputs[2], sg.inputs[0]); f = N('ShaderNodeVectorMath', operation='SCALE'); L(nm.outputs[0], f.inputs[0]); L(sg.outputs[0], f.inputs['Scale'])
                g = N('ShaderNodeVectorMath', operation='MULTIPLY_ADD'); g.inputs[1].default_value = (.5, .5, .5); g.inputs[2].default_value = (.5, .5, .5); L(f.outputs[0], g.inputs[0]); L(g.outputs[0], em.inputs[0]); s.view_settings.view_transform = 'Raw'
            me.materials.clear(); me.materials.append(m); s.render.filepath = f'{TMP}/t/{n}_{paso}.png'; bpy.ops.render.render(write_still=True)
        print('tarjeta', n, len(R.f), 'caras', flush=True)


# ── 3) Atlas ────────────────────────────────────────────────────────────────────────────────
def corta_corteza(t, w, h):
    f = E.textura(CORTEZAS[t], '1k'); c, n = Image.open(f['color']).convert('RGB'), Image.open(f['normal']).convert('RGB'); a = min(c.size[0], c.size[1] // 2 if c.size[1] > c.size[0] else c.size[0])
    q = (0, 0, c.size[0], c.size[1]); return c.crop(q).resize((w, h), Image.LANCZOS), n.crop(q).resize((w, h), Image.LANCZOS)


def atlas():
    S = 2048; MG = 8; C = np.zeros((S, S, 3), np.float32); Al = np.zeros((S, S), np.float32); N = np.full((S, S, 3), 128, np.float32); N[..., 2] = 0; J = {}; mapa = np.zeros((S, S), np.int32); libre = np.ones((S // 16, S // 16), bool)
    for k, (n, (w, h, rec, g)) in enumerate(sorted(TILES.items(), key=lambda v: (-v[1][1], -v[1][0]))):
        a, b = -(-(w + 2 * MG) // 16), -(-(h + 2 * MG) // 16)                    # primer hueco donde quepa, de arriba abajo
        hueco = next(((q, r) for q in range(S // 16 - b + 1) for r in range(S // 16 - a + 1) if libre[q:q + b, r:r + a].all()), None)
        if not hueco: raise SystemExit(f'no cabe {n}')
        libre[hueco[0]:hueco[0] + b, hueco[1]:hueco[1] + a] = False; y, x = hueco[0] * 16, hueco[1] * 16
        X, Y = x + MG, y + MG
        if rec == 'corteza': c, no = (np.array(v).astype(np.float32) for v in corta_corteza(n, w, h)); a = np.ones((h, w), np.float32)
        elif rec == 'liso': c = np.full((h, w, 3), 240.0); a = np.ones((h, w)); no = np.full((h, w, 3), 128.0)
        elif rec == 'mata':
            d = f'{E.CACHE}/hojas/grass_medium_01'; e = 2; q = (200 * e, 764 * e, 452 * e, 920 * e); al = Image.open(glob.glob(d + '/alfa.*')[0]).convert('L').crop(q); im = Image.open(d + '/color.jpg').convert('RGB').crop(q); a = np.array(al.resize((w, h), Image.LANCZOS)) / 255.0
            c = np.array(Image.fromarray(np.clip(derrama(np.array(im), np.array(al) / 255.0), 0, 255).astype('uint8')).resize((w, h), Image.LANCZOS)).astype(float); no = np.full((h, w, 3), 128.0)
        else:
            im = np.array(Image.open(f"{TMP}/t/{'vinca' if rec == 'vincaBlanca' else n}_c.png")).astype(np.float32); c, a = im[..., :3], im[..., 3] / 255; no = np.array(Image.open(f"{TMP}/t/{'vinca' if rec == 'vincaBlanca' else n}_n.png").convert('RGB')).astype(np.float32)
            if rec == 'vincaBlanca': l = c @ np.array([.25, .65, .10]); am = np.clip((c[..., 1] - c[..., 2]) / 60, 0, 1)[..., None]; c = np.clip(l / np.percentile(l[a > .9], 60) * 232, 0, 250)[..., None] * (1 - am * .6) + c * am * .6
        if n in SATURA: l = (c @ np.array([.3, .59, .11]))[..., None]; c = np.clip((l + (c - l) * SATURA[n]) * LUZ.get(n, (1.03, 1.05, 1.10)), 0, 250)
        C[Y:Y + h, X:X + w] = c; Al[Y:Y + h, X:X + w] = a; N[Y:Y + h, X:X + w, :2] = no[..., :2]; mapa[y:Y + h + MG, x:X + w + MG] = k + 1; N[y:Y + h + MG, x:X + w + MG, 2] = g * 255
        J[n] = [round((X + .5) / S, 6), round((Y + .5) / S, 6), round((w - 1) / S, 6), round((h - 1) / S, 6)]
    for k in range(1, len(TILES) + 1):                                          # cada azulejo derrama su color sólo dentro de su celda
        ys, xs = np.nonzero(mapa == k); q = np.s_[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; w = Al[q] ** 1.5
        C[q] = np.where(Al[q][..., None] > .98, C[q], derrama(C[q], w)); nn = derrama(N[q], w); N[q][..., :2] = np.where(Al[q][..., None] > .98, N[q][..., :2], nn[..., :2])
    c, n = Image.fromarray(np.dstack([np.clip(C, 0, 255), np.clip(Al * 255, 0, 255)]).astype('uint8')), Image.fromarray(np.clip(N, 0, 255).astype('uint8'))
    c.save(TMP + '/atlas_c.png'); n.save(TMP + '/atlas_n.png')
    c.save(SALE + '/hojas.webp', quality=88, method=6, exact=True, alpha_quality=85); n.save(SALE + '/hojas_n.webp', quality=82, method=6)
    ch = np.array(c).astype(np.float32).reshape(1024, 2, 1024, 2, 4).mean((1, 3)); Image.fromarray(ch.astype('uint8')).save(SALE + '/hojas_baja.webp', quality=78, method=6, exact=True, alpha_quality=60)
    n.resize((512, 512), Image.BOX).save(SALE + '/hojas_n_baja.webp', quality=74, method=6)
    json.dump(J, open(SALE + '/hojas.json', 'w'), separators=(',', ':')); print(f'atlas ocupado al {100 - libre.mean() * 100:.0f} %')


def cortezas():
    for lado, suf, q in ((768, '', 80), (256, '_baja', 76)):
        c, n = Image.new('RGB', (lado * len(CORTEZAS), lado)), Image.new('RGB', (lado * len(CORTEZAS), lado))
        for i, t in enumerate(CORTEZAS): a, b = corta_corteza(t, lado, lado); c.paste(a, (i * lado, 0)); n.paste(b, (i * lado, 0))
        c.save(f'{SALE}/cortezas{suf}.webp', quality=q, method=6); n.save(f'{SALE}/cortezas_n{suf}.webp', quality=q - 4, method=6)


def creditos():
    """CREDITOS.md: cada escaneo usado, con su autor según el índice de Poly Haven."""
    usos = {**{i: 'hojas y flores del atlas' for i in FUENTES}, MADERA: 'madera de las ramitas'}
    for t, i in CORTEZAS.items(): usos[i] = f'corteza «{t}»'
    ix = {}
    for t in ('models', 'textures'):
        for f in (f'{E.CACHE}/indice_{t}.json',):
            if os.path.exists(f): ix.update(json.load(open(f)))
    L = ['# Créditos de la flora', '', 'Material escaneado de [Poly Haven](https://polyhaven.com), licencia **CC0** (dominio público). Horneado con `herramientas/materiales/flora.py`.', '', '| Escaneo | Id | Autoría | Para qué |', '|---|---|---|---|']
    for i, u in sorted(usos.items()):
        d = ix.get(i, {}); L.append(f"| {d.get('name', i)} | `{i}` | {', '.join(f'{a} ({r})' for a, r in d.get('authors', {}).items()) or 'Poly Haven'} | {u} |")
    L += ['', '**Hoja o flor escaneada tal cual:** helecho, anturio, calatea, oreja de elefante, vinca, gazania, ursinia.',
          '**Armado con hojas escaneadas de una especie parecida** (la especie exacta no está escaneada): mango y aguacate, ceiba, cítricos e higuera, hibisco, buganvilia (hojas acorazonadas blanqueadas como brácteas), crotón, flamboyán y jacaranda (fronda de jacaranda), plumeria y orquídea (pétalos de acedera y gazania), papaya.',
          '**Construido con tiras escaneadas:** hojas de palma y datilera (briznas de zacate como folíolos), hoja de platanera (tallo verde), racimo de dátiles (geometría).', '']
    open(SALE + '/CREDITOS.md', 'w').write('\n'.join(L))


if __name__ == '__main__':
    pasos = sys.argv[1:] or ['hojas', 'tarjetas', 'atlas', 'cortezas', 'creditos']
    for p in pasos:
        p, _, c = p.partition(':')
        {'hojas': hojas, 'tarjetas': lambda: hornea(c.split(',') if c else None), 'atlas': atlas, 'cortezas': cortezas, 'creditos': creditos}[p]()
    for f in sorted(os.listdir(SALE)): print(f'{os.path.getsize(os.path.join(SALE, f)) / 1024:8.0f} KB  {f}')
