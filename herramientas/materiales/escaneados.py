# RLR · Isla La Encantada — Ricardo López Reyero
"""Materiales y modelos escaneados de uso libre (CC0): Poly Haven y ambientCG.

  python3 escaneados.py busca helecho|fern,plant        busca en el índice (nombre, categoría y etiquetas)
  python3 escaneados.py textura <id> [1k|2k|4k]          baja color, normal (GL), rugosidad, AO y desplazamiento
  python3 escaneados.py modelo <id> [1k|2k]              baja el glTF con sus texturas
  python3 escaneados.py cielo <id> [1k|2k|4k]            baja el HDRI
  python3 escaneados.py acg <id> [1K-JPG|2K-PNG…]        baja y abre un paquete de ambientCG

Todo cae en CACHE (fuera del repo); al repo entra sólo lo ya preparado para la web, con su renglón en CREDITOS.md.
"""
import io, json, os, re, sys, urllib.request, zipfile
_RLR = "Ricardo López Reyero"
CACHE = os.environ.get('ESCANEADOS', '/tmp/claude-0/s/014417598179/scratchpad/ph')
AGENTE = {'User-Agent': 'asset-fetch/1.0'}


def baja(url, a=None, veces=3):
    if a and os.path.exists(a) and os.path.getsize(a): return a
    for k in range(veces):
        try:
            d = urllib.request.urlopen(urllib.request.Request(url, headers=AGENTE), timeout=90).read(); break
        except Exception:
            if k == veces - 1: raise
    if a is None: return d
    os.makedirs(os.path.dirname(a), exist_ok=True)
    with open(a + '.parte', 'wb') as f: f.write(d)
    os.replace(a + '.parte', a)
    return a


def indice():
    r = {}
    for tipo in ('textures', 'models', 'hdris'):
        r[tipo] = json.load(open(baja(f'https://api.polyhaven.com/assets?t={tipo}', f'{CACHE}/indice_{tipo}.json')))
    return r


def busca(patron):
    p = re.compile(patron.replace(',', '|'), re.I)
    for tipo, l in indice().items():
        for i, v in l.items():
            if p.search(' '.join([i, v.get('name', '')] + v.get('categories', []) + v.get('tags', []))):
                yield tipo, i, v


def archivos(i): return json.load(open(baja(f'https://api.polyhaven.com/files/{i}', f'{CACHE}/archivos/{i}.json')))


def textura(i, res='2k'):
    f, sale = archivos(i), {}
    for clave, nombre in (('Diffuse', 'color'), ('nor_gl', 'normal'), ('Rough', 'rug'), ('AO', 'ao'), ('Displacement', 'alto'), ('arm', 'arm')):
        v = f.get(clave, {}).get(res, {}); v = v.get('jpg') or v.get('png')
        if v: sale[nombre] = baja(v['url'], f"{CACHE}/tex/{i}/{nombre}_{res}{os.path.splitext(v['url'])[1]}")
    return sale


def modelo(i, res='1k'):
    g = archivos(i)['gltf'][res]['gltf']; base = f'{CACHE}/mod/{i}_{res}'
    for r, v in g.get('include', {}).items():
        if '..' in r or r.startswith('/'): raise ValueError(r)
        baja(v['url'], f'{base}/{r}')
    return baja(g['url'], f'{base}/{i}.gltf')


def cielo(i, res='2k'): v = archivos(i)['hdri'][res]['hdr']; return baja(v['url'], f'{CACHE}/hdri/{i}_{res}.hdr')


def acg(i, var='1K-JPG'):
    base = f'{CACHE}/acg/{i}_{var}'
    if not os.path.isdir(base):
        z = zipfile.ZipFile(io.BytesIO(baja(f'https://ambientcg.com/get?file={i}_{var}.zip'))); os.makedirs(base)
        for n in z.namelist():
            if re.fullmatch(r'[\w.\-]+', n): open(f'{base}/{n}', 'wb').write(z.read(n))
    return sorted(os.listdir(base))


if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    orden, a, resto = sys.argv[1], sys.argv[2], sys.argv[3:]
    if orden == 'busca':
        for tipo, i, v in busca(a): print(f"{tipo[:-1]:8} {i:34} {', '.join(v.get('categories', []))[:80]}")
    else: print(json.dumps({'textura': textura, 'modelo': modelo, 'cielo': cielo, 'acg': acg}[orden](a, *resto), indent=1, ensure_ascii=False))
