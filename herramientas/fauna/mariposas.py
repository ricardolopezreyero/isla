# RLR · Isla La Encantada — Ricardo López Reyero
# El taller de las mariposas: lee data/mariposas.json (una especie = un renglón) y hornea las alas que el mundo dibuja.
#   python3 herramientas/fauna/mariposas.py                      → todas las secciones: web/mundo/tex/fauna/mariposas_<zona>.webp (y _baja) + web/mundo/datos/mariposas.json
#   python3 herramientas/fauna/mariposas.py selva hotel          → sólo esas secciones
#   python3 herramientas/fauna/mariposas.py --lamina /ruta selva → además una lámina para mirarlas (cada una extendida: izquierda arriba, derecha abajo)
# Todo está pintado aquí, a mano, con las órdenes de alas.py: no se bajó ninguna foto ni textura ajena.
# Cada especie ocupa un cuadro de 512: delantera y trasera por arriba; abajo, las mismas por debajo. La transparencia del dibujo es la del ala (las hay de vidrio).
import json
import os
import sys
import zlib
from multiprocessing import get_context

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alas  # noqa: E402

_RLR = "Ricardo López Reyero"
RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
DATOS, SALIDA, INDICE = f"{RAIZ}/data/mariposas.json", f"{RAIZ}/web/mundo/tex/fauna", f"{RAIZ}/web/mundo/datos/mariposas.json"
L, COL, FIL = 512, 5, 4                                                                              # cuadro por especie y cuántos por lámina


def ala_pintada(e, cual, abajo):
    """Un ala terminada a 256: RGB corrido hasta la orilla del cuadro (para que no salga halo) y su transparencia."""
    sem = zlib.crc32(f"{e['id']}{cual}{abajo}".encode()) % 100000; o = alas.campo(e["f"], cual); arriba, debajo = ("A", "a") if cual == "d" else ("T", "t")
    p = alas.Pincel(o, sem); receta = e.get(debajo) if abajo else e[arriba]; derivada = receta is None; p.pinta(receta or e[arriba]); C, A = p.acaba()
    if derivada: g = C.mean(2, keepdims=True); C = np.clip((C * .72 + g * .28) * .80 + np.array([.150, .125, .090], np.float32), 0, 1)      # por debajo: la misma, deslavada y parda
    m = (o.m > .97).astype(np.uint8); _d, et = cv2.distanceTransformWithLabels(1 - m, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); y, x = np.nonzero(m); tabla = np.zeros((et.max() + 1, 2), int); tabla[et[y, x]] = np.c_[y, x]
    q = tabla[et]; C = np.where(m[..., None] > 0, C, C[q[..., 0], q[..., 1]])
    im = np.dstack([C, A]); im = cv2.resize(im, (L // 2, L // 2), interpolation=cv2.INTER_AREA); return (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)


def especie(e):
    cv2.setNumThreads(1); return np.vstack([np.hstack([ala_pintada(e, w, ab) for w in "dt"]) for ab in (False, True)])


def cuerpo(im, cx, cy, k, col):
    a, b = (alas.hexa(h) * 255 for h in col.split("/")); f = lambda x, y: (int(cx + x * k), int(cy - y * k))
    for s in (-1, 1): cv2.polylines(im, [np.array([f(s * t * .30, .12 + .42 * t**.8) for t in np.linspace(0, 1, 14)], np.int32)], False, (40, 34, 30), 1, cv2.LINE_AA); cv2.circle(im, f(s * .30, .54), 2, (40, 34, 30), -1, cv2.LINE_AA)
    cv2.ellipse(im, f(0, -.26), (int(.032 * k), int(.24 * k)), 0, 0, 360, a.tolist(), -1, cv2.LINE_AA); cv2.ellipse(im, f(0, -.01), (int(.055 * k), int(.10 * k)), 0, 0, 360, (a * .8 + b * .2).tolist(), -1, cv2.LINE_AA); cv2.circle(im, f(0, .115), int(.040 * k), (a * .9).tolist(), -1, cv2.LINE_AA)


def extendida(e, cuadro, tam=460, k=215):
    """La especie como en una caja de colección (sólo para mirarla): media por arriba, media por abajo."""
    im = np.full((int(tam * .98), tam, 3), 236, np.float32); cx, cy = tam / 2, tam * .50
    for lado, fila in ((-1, 0), (1, 1)):
        for j, w in ((1, "t"), (0, "d")):
            o = alas.campo(e["f"], w); T = cuadro[fila * 256:fila * 256 + 256, j * 256:j * 256 + 256].astype(np.float32); m = alas.MARGEN / 2; ex, ey = (256 - 2 * m) / (o.hi - o.lo)
            # de píxel del cuadro a la lámina
            M = np.array([[lado * k / ex, 0, cx + lado * k * (o.lo[0] + .03 - m / ex)], [0, k / ey, cy - k * (o.hi[1] + m / ey)]], np.float32); g = math_gira(lado * (-4 if w == "d" else 0), cx, cy) @ np.vstack([M, [0, 0, 1]])
            q = cv2.warpAffine(T, g[:2].astype(np.float32), (im.shape[1], im.shape[0]), flags=cv2.INTER_AREA); a = q[..., 3:] / 255; im = im * (1 - a) + q[..., :3] * a
    im = np.ascontiguousarray(im.astype(np.uint8)); cuerpo(im, cx, cy, k, e["u"]); cv2.putText(im, f"{e['id']} · {e['mm']}".replace("·", "-"), (6, 14), 0, .42, (30, 30, 30), 1, cv2.LINE_AA); return im


def math_gira(g, cx, cy): return np.vstack([cv2.getRotationMatrix2D((cx, cy), -g, 1), [0, 0, 1]])


def main():
    a = sys.argv[1:]; lamina = a.pop(a.index("--lamina") + 1) if "--lamina" in a else None; a = [x for x in a if x != "--lamina"]
    E = json.load(open(DATOS, encoding="utf-8"))["especies"]; zonas = list(dict.fromkeys(e["z"] for e in E)); os.makedirs(SALIDA, exist_ok=True); indice = {"_": "RLR · Isla La Encantada — Ricardo López Reyero. Lo escribe herramientas/fauna/mariposas.py; se edita data/mariposas.json.", "columnas": COL, "filas": FIL, "secciones": {}}
    for z in zonas:
        s = []
        for i, e in enumerate(x for x in E if x["z"] == z):
            cj = lambda w: [round(float(v), 4) for v in (*alas.campo(e["f"], w).lo, *alas.campo(e["f"], w).hi)]
            s.append({"id": e["id"], "n": e["n"], "c": e["c"], "k": i, "mm": e["mm"], "v": e["v"], "p": e.get("p", ""), "iris": e.get("iris", ""), "u": e["u"], "D": cj("d"), "T": cj("t"), **({"w": 1} if " vid#" in e["A"] else {})})              # w: alas de vidrio, se ve a través
        indice["secciones"][z] = s
    json.dump(indice, open(INDICE, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    with get_context("spawn").Pool(3) as P:                                                    # «spawn»: cv2 se traba si el proceso se parte ya usado
        for z in zonas:
            if a and z not in a: continue
            S = [e for e in E if e["z"] == z]; cu = P.map(especie, S, chunksize=1); hoja = np.zeros((FIL * L, COL * L, 4), np.uint8)
            for i, c in enumerate(cu): hoja[i // COL * L:(i // COL + 1) * L, i % COL * L:(i % COL + 1) * L] = c
            im = Image.fromarray(hoja, "RGBA"); r = f"{SALIDA}/mariposas_{z}"; im.save(r + ".webp", quality=88, method=5, exact=True, alpha_quality=90); im.resize((COL * L // 2, FIL * L // 2), Image.LANCZOS).save(r + "_baja.webp", quality=84, method=5, exact=True, alpha_quality=88)
            print(f"{z}: {len(S)} especies · {os.path.getsize(r + '.webp') // 1024} KB y {os.path.getsize(r + '_baja.webp') // 1024} KB en baja", flush=True)
            if lamina:
                t = [extendida(e, c) for e, c in zip(S, cu)]
                while len(t) % 5: t.append(t[0] * 0 + 236)
                cv2.imwrite(f"{lamina}/lam_{z}.png", np.vstack([np.hstack(t[i:i + 5]) for i in range(0, len(t), 5)])[..., ::-1])


if __name__ == "__main__": main()
