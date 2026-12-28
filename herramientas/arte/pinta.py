# RLR · Isla La Encantada — Ricardo López Reyero
# Pinta la colección → web/mundo/tex/arte/<serie><nn>.webp (alfa = relieve), lejos.webp (todas en chico) y coleccion.json.
#   python herramientas/arte/pinta.py [serie…] [--todo] [--muestra] [--lado 1024]     (numpy, opencv, numba, pillow)
# Sin --todo sólo pinta las que falten.
# El azar sale del nombre: volver a correrlo pinta exactamente lo mismo; agregar obras no cambia las que ya existen.
import json
import pathlib
import sys
import time
import zlib
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import obras                                                                    # noqa: E402

_RLR = "Ricardo López Reyero"
SAL = obras.WEB / "tex/arte"
CHICO, POR_FILA = 128, 20


def una(a):
    fn, i, asp, lado, sal, todo = a
    cv2.setNumThreads(1); t = time.time(); ruta = sal / f"{fn}{i + 1:02d}.webp"; ya = ruta.exists() and not todo
    if ya: lado = 96                                                             # ya está pintada: en chiquito, sólo para saber su título
    f = getattr(obras, fn); r = np.random.default_rng(zlib.crc32(f"{fn}-{i}".encode()))
    c, alt, tit, tec = f(i, r, asp, lado)
    im = np.dstack([np.clip(c, 0, 1), np.clip(alt, 0, 1) * 0.45 + 0.55])         # alfa 0.55–1: el navegador lo premultiplica y con menos se perdería color
    if not ya: Image.fromarray((im * 255 + 0.5).astype(np.uint8), "RGBA").save(ruta, quality=84, alpha_quality=70, method=4, exact=True)
    m = c.mean((0, 1)); return dict(id=f"{fn}{i + 1:02d}", s=fn, t=tit, tec=tec, a=asp, c="#%02x%02x%02x" % tuple(int(v * 255) for v in m)), time.time() - t


def main(args):
    muestra = "--muestra" in args; lado = int(args[args.index("--lado") + 1]) if "--lado" in args else 1024
    pide = [a for a in args if not a.startswith("--") and not a.isdigit()]; sal = pathlib.Path(args[args.index("--sal") + 1]) if "--sal" in args else SAL; pide = [p for p in pide if p != str(sal)]; sal.mkdir(parents=True, exist_ok=True)
    tareas = [(f.__name__, i, asp[i % len(asp)], lado, sal, '--todo' in args) for f, n, asp in obras.SERIES if not pide or f.__name__ in pide for i in range(min(n, 5) if muestra else n)]
    nuevas = {}
    with ProcessPoolExecutor(2) as ex:
        for q, (d, s) in enumerate(ex.map(una, tareas)):
            nuevas[d["id"]] = d; print(f"{q + 1}/{len(tareas)} {d['id']} {s:.1f}s", flush=True)
    ruta = sal / "coleccion.json"; previas = {d["id"]: d for d in json.loads(ruta.read_text())["obras"]} if ruta.exists() else {}
    previas.update(nuevas); orden = [f"{f.__name__}{i + 1:02d}" for f, n, _ in obras.SERIES for i in range(n)]; lista = [previas[k] for k in orden if k in previas]
    filas = -(-len(lista) // POR_FILA); hoja = np.zeros((filas * CHICO, POR_FILA * CHICO, 3), np.uint8)
    for k, d in enumerate(lista):
        im = Image.open(sal / f"{d['id']}.webp").convert("RGBA").convert("RGB").resize((CHICO, CHICO), Image.LANCZOS); y, x = divmod(k, POR_FILA); hoja[y * CHICO:(y + 1) * CHICO, x * CHICO:(x + 1) * CHICO] = np.asarray(im)
    Image.fromarray(hoja).save(sal / "lejos.webp", quality=82, method=5)
    ruta.write_text(json.dumps(dict(chico=CHICO, fila=POR_FILA, filas=filas, obras=lista), ensure_ascii=False, separators=(",", ":")).replace('},{', '},\n{') + "\n"); print(len(lista), "obras")


if __name__ == "__main__":
    main(sys.argv[1:])
