# RLR · Isla La Encantada — Ricardo López Reyero
# Convierte lo que sacó exporta.cjs en lo que Unreal entiende: un .glb por clase de material, las fotos sin luz en .exr y los recortes de hojas en .png.
#   python prepara.py <carpeta de la foto>      deja todo en <carpeta>/ue/ y al final <carpeta>/ue/casi.json (linea.sh lo vuelve listo.json, la señal para Unreal)
import sys, json, os, re, struct, numpy as np, cv2, OpenEXR
_RLR = "Ricardo López Reyero"
D = sys.argv[1].rstrip('/') + '/'; O = D + 'ue/'; os.makedirs(O, exist_ok=True)
F = json.load(open(D + 'foto.json')); W, H = F['W'], F['H']; mats = [dict(dict(n='', tr=False, corte=False, mapa=None, dos=None, color=None, rug=None, metal=None, op=None), **m) for m in F['mats']]
lee = lambda n, k: np.nan_to_num(np.fromfile(D + n + '.half', np.float16).reshape(H * k, W * k, 4)[::-1], nan=0, posinf=6e4, neginf=0)
def exr(n, a): OpenEXR.File({'compression': OpenEXR.NO_COMPRESSION, 'type': OpenEXR.scanlineimage}, {'RGBA': np.ascontiguousarray(a.astype(np.float16))}).write(O + n + '.exr')
C, N, B, L = (lee(n, 2) for n in ('color', 'relieve', 'brillo', 'luz'))
zlog = B[..., 2].copy(); met = B[..., 1].copy(); N[..., 3] = B[..., 0]; C[..., 3] = met; L[..., 3] = zlog; exr('color', C); exr('relieve', N); Y = N.astype(np.float32); Y[..., :3] = Y[..., :3] * .35 + [0, 1, 0]; Y[..., :3] /= np.maximum(np.linalg.norm(Y[..., :3], axis=2, keepdims=True), 1e-3); exr('relieve_pasto', Y); del Y; exr('luz', L)
BUZO = F['pos'][1] < 0 and (F['bruma']['dens'] or 0) > .01           # retrato bajo el agua

VID = re.compile(r'^(vidrio(_corre|_baranda|_interior|_color)?|cristal|bebidas_claro|utileria_vidrio)$')
def clase(i, n):
    m = mats[i]; k = m['n']
    if n == 'Mar': return 'mar'
    if BUZO: return 'coral' if not m['corte'] and (not m['tr'] or n == 'Fondo marino') and 'Sky' not in k and re.match(r'^(arrecife|Fondo|Terreno|rocas)', n) and not re.match(r'^arrecife:(abanico|gorgonia|muricea|pluma|sargazo|coralNegro|pasto|coleccion|medusa)', n) else None      # abajo del agua cada cosa trae su propio programa: su color sale de la vista completa. Peces y abanicos son láminas recortadas: se quedan como los dibuja la isla (revela.py)
    if 'Shader' in m['t'] or k == 'SkyShader': return None
    if k.startswith('agua_'): return 'agua'
    if VID.match(k): return 'vidrio'
    # calcas y brillos fuera: su color ya viene en la foto del piso
    if re.match(r'^(halo_|sombra_suave|luz_degradada|luz_submarina)', k) or (m['tr'] and re.match(r'^(arena:huella|senderos)', n)) or (k == 'contacto' and m['tr']): return None
    if re.match(r'^(velo|gasa)', k): return 'velo'
    if re.search(r'pasto|hierba|zacate', n, re.I) and 'terreno' not in n: return 'pasto'
    if m['corte'] and m['mapa'] is not None: return f"hoja_{m['mapa']}_{m['dos'] if m['dos'] is not None else 'x'}"
    return 'velo' if m['tr'] and (m['op'] or 1) < 0.75 else 'solido'

der, arr, ade = (np.array(F[k], np.float32) for k in ('der', 'arr', 'ade')); ty = np.tan(np.radians(F['fov'] / 2)); tx = ty * F['aspecto']
def medio(P):
    """Color y aspereza promedio de lo que la foto sí ve de esta cosa: con eso se pinta lo que no ve (sale en reflejos y da color a la luz que rebota)."""
    P = P[::max(1, len(P) // 6000)]; z = P @ ade; ok = z > 0.05; P, z = P[ok], z[ok]; u = (P @ der / z / tx * .5 + .5) * W * 2; v = (.5 - P @ arr / z / ty * .5) * H * 2
    ok = (u >= 0) & (v >= 0) & (u < W * 2 - 1) & (v < H * 2 - 1); u, v, z = u[ok].astype(int), v[ok].astype(int), z[ok]; q = np.abs(zlog[v, u] - np.log2(z) - 12) < .04
    if q.sum() < 4: return None
    u, v = u[q], v[q]; return np.r_[C[v, u, :3].astype(np.float32).mean(0), N[v, u, 3].astype(np.float32).mean()], int(q.sum())

M = np.memmap(D + 'mallas.bin', np.uint8, 'r'); o = 0; clases = {}; cosas = []; fuera = {}
for it in F['lista']:
    nv, ni = it['nv'], it['ni']; ini = o; o += nv * 32 + ni * 4; k = clase(it['m'], it['n'])
    if k is None: fuera[mats[it['m']]['n'] or it['n'] or mats[it['m']]['t']] = ni // 3; continue
    P = np.frombuffer(M[ini:ini + nv * 12], np.float32).reshape(-1, 3); cosas.append((it, k, ini, medio(P) if k in ('solido', 'pasto') or k[:4] == 'hoja' else None))
def limpia_mar():
    """Las luces bajo el agua de los yates salen como cuadros en la foto del mar: se borran con el color de alrededor y en su lugar queda un resplandor suave."""
    A = lee('mar', 1).astype(np.float32); o = 0; q = np.zeros((H, W), np.uint8); luz = None
    for it in F['lista']:
        nv, ni = it['nv'], it['ni']; ini = o; o += nv * 32 + ni * 4
        if mats[it['m']]['n'] != 'luz_submarina': continue
        P = np.frombuffer(M[ini:ini + nv * 12], np.float32).reshape(-1, 3); I = np.frombuffer(M[ini + nv * 32:ini + nv * 32 + ni * 4], np.uint32).reshape(-1, 3); z = P @ ade; luz = np.array(mats[it['m']]['luz'] or [0, 0, 0], np.float32)
        for t in I:
            if (z[t] < .1).any(): continue
            cv2.fillConvexPoly(q, np.c_[(P[t] @ der / z[t] / tx * .5 + .5) * W, (.5 - P[t] @ arr / z[t] / ty * .5) * H].round().clip(-9999, 9999).astype(np.int32), 255)
    if luz is not None and q.any():
        k = 4; m = cv2.dilate(q, np.ones((13, 13), np.uint8)); w, h = W // k, H // k; b = cv2.resize(A[..., :3], (w, h), interpolation=cv2.INTER_AREA); n = 1 - cv2.dilate(cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA), np.ones((3, 3), np.uint8)).astype(np.float32).clip(0, 1); s, t = b * n[..., None], n.copy()
        for g in (3, 9, 27, 80): f, e = cv2.GaussianBlur(b * n[..., None], (0, 0), g), cv2.GaussianBlur(n, (0, 0), g); x = np.clip((e - .02) / .1, 0, 1) * (t < .5); s = np.where((x > 0)[..., None], f / np.maximum(e, 1e-4)[..., None], s); t = np.maximum(t, (x > 0).astype(np.float32))
        r = cv2.resize(s, (W, H), interpolation=cv2.INTER_LINEAR); v = cv2.GaussianBlur((m > 0).astype(np.float32), (0, 0), 3)[..., None]; v = np.maximum(v, (m > 0)[..., None]); g = cv2.erode(q, np.ones((3, 3), np.uint8)).astype(np.float32) / 255; g = cv2.resize(cv2.GaussianBlur(cv2.resize(g, (w, h), interpolation=cv2.INTER_AREA), (0, 0), 12), (W, H)); A[..., :3] = A[..., :3] * (1 - v) + r * v + g[..., None] ** 1.5 * luz * .5
        Z = lee('olas', 1).astype(np.float32); l = np.linalg.norm(Z[..., :3], axis=2); tapa = v[..., 0] > .01; ola = (abs(l - 1) < .04) & (Z[..., 1] > .5) & ~tapa; y, x = np.nonzero(tapa); n = np.tile(np.array([0, 1, 0], np.float32), (len(y), 1)); falta = np.ones(len(y), bool)      # las olas del hueco se copian de al lado, a la misma altura de la foto
        for dx in (260, -260, 520, -520, 840, -840, 1200, -1200, 1700, -1700):
            u = x + dx * W // 3840; k = falta & (u >= 0) & (u < W); k[k] = ola[y[k], u[k]]; n[k] = Z[y[k], u[k], :3]; falta &= ~k
        Z[y, x, :3] = n; exr('olas', Z)
    else: exr('olas', lee('olas', 1))
    exr('mar', lee('guia', 1) if BUZO else A)
limpia_mar()
por = {}
for it, k, _, m in cosas:
    if m: por.setdefault(it['m'], []).append(m)
por = {i: sum(a * n for a, n in l) / sum(n for _, n in l) for i, l in por.items()}
for it, k, ini, m in cosas:
    nv, ni = it['nv'], it['ni']; P = np.frombuffer(M[ini:ini + nv * 12], np.float32).reshape(-1, 3); G = np.frombuffer(M[ini + nv * 12:ini + nv * 24], np.float32).reshape(-1, 3); U = np.frombuffer(M[ini + nv * 24:ini + nv * 32], np.float32).reshape(-1, 2); I = np.frombuffer(M[ini + nv * 32:ini + nv * 32 + ni * 4], np.uint32)
    t = I.reshape(-1, 3); a, b, c = P[t[:, 0]], P[t[:, 1]], P[t[:, 2]]; n = np.cross(b - a, c - a); area = np.einsum('ij,ij->i', n, n); buenos = np.isfinite(area) & (area > 1e-16); t = t[buenos]
    if not len(t): continue
    if not it['nor'] or not np.abs(G).max() > 0: G = np.zeros_like(P); [np.add.at(G, t[:, j], n[buenos]) for j in range(3)]
    l = np.linalg.norm(G, axis=1, keepdims=True); G = np.where(l > 1e-6, G / np.maximum(l, 1e-9), np.array([0, 1, 0], np.float32)).astype(np.float32)
    x = m[0] if m else por.get(it['m']); mm = mats[it['m']]
    if x is None: x = np.array([*(mm['color'] or [.4, .4, .4]), mm['rug'] or .7]); x = x * [.6, .6, .6, 1] if min(x[:3]) > .9 else x
    q = np.broadcast_to((np.clip(np.r_[np.sqrt(np.clip(x[:3], 0, 1)), x[3]], 0, 1) * 255).astype(np.uint8), (nv, 4)); c = clases.setdefault(k, dict(P=[], G=[], U=[], Q=[], I=[], n=0)); c['P'].append(np.nan_to_num(P)); c['G'].append(G); c['U'].append(np.nan_to_num(U)); c['Q'].append(q); c['I'].append((t + c['n']).ravel().astype(np.uint32)); c['n'] += nv
total = {}
for k, c in clases.items():
    P, G, U, Q, I = (np.concatenate(c[x]) for x in 'PGUQI'); usa = np.unique(I); cambia = np.zeros(len(P), np.uint32); cambia[usa] = np.arange(len(usa), dtype=np.uint32); P, G, U, Q, I = P[usa], G[usa], U[usa], Q[usa], cambia[I]
    p = [P.tobytes(), G.astype(np.float32).tobytes(), U.tobytes(), Q.tobytes(), I.tobytes()]; off = np.cumsum([0] + [len(x) for x in p]); nv = len(P); total[k] = len(I) // 3
    g = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name=k)], buffers=[dict(byteLength=int(off[-1]))], bufferViews=[dict(buffer=0, byteOffset=int(off[i]), byteLength=len(x), target=34963 if i == 4 else 34962) for i, x in enumerate(p)],
             materials=[dict(name='m', doubleSided=True)], meshes=[dict(name=k, primitives=[dict(attributes=dict(POSITION=0, NORMAL=1, TEXCOORD_0=2, COLOR_0=3), indices=4, material=0)])],
             accessors=[dict(bufferView=0, componentType=5126, count=nv, type='VEC3', min=P.min(0).tolist(), max=P.max(0).tolist()), dict(bufferView=1, componentType=5126, count=nv, type='VEC3'), dict(bufferView=2, componentType=5126, count=nv, type='VEC2'), dict(bufferView=3, componentType=5121, normalized=True, count=nv, type='VEC4'), dict(bufferView=4, componentType=5125, count=len(I), type='SCALAR')])
    j = json.dumps(g).encode(); j += b' ' * (-len(j) % 4)
    with open(O + k + '.glb', 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + int(off[-1])) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', int(off[-1]), 0x004E4942)); [f.write(x) for x in p]
for i, (w, h) in enumerate(F['recortes']): a = np.fromfile(D + f'recorte_{i}.rgba', np.uint8).reshape(h, w, 4)[..., 3]; cv2.imwrite(O + f'recorte_{i}.png', np.dstack([a, a, a]))
S = {k: F[k] for k in ('id', 'W', 'H', 'fov', 'aspecto', 'der', 'arr', 'ade', 'pos', 'hora', 'noche', 'luces', 'sol', 'horizonte', 'cenit', 'hemi', 'focos')}; S.update(buzo=[*F['bruma']['color'], F['bruma']['dens'], float(.55 / np.percentile(lee('guia', 1)[H // 2:, :, :3].astype(np.float32) @ np.array([.2126, .7152, .0722], np.float32), 90))] if BUZO else None, clases=total, tan=[float(tx), float(ty)])
ficha = next((f for f in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../data/galeria.json')))['fotos'] if f['id'] == F['id']), {}); S.update(lente=ficha.get('lente') or 0, foco=10)      # las de retrato llevan el fondo suave del lente abierto
json.dump(S, open(O + 'casi.json', 'w')); print(F['id'], sorted({(it['n'], mats[it['m']]['n']) for it, k, _, _ in cosas if not mats[it['m']]['n']}), total, 'fuera:', fuera, 'focos', len(F['focos']))
