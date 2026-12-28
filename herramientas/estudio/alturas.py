# RLR · Isla La Encantada — Ricardo López Reyero
"""datos/alturas.bin: el relieve de la isla (retícula de 4 m, 16 bits). Se guarda como diferencias con la altura de al lado y la de abajo,
en dos planos de bytes y con gzip: 0.5 MB en vez de 3.4, sin perder nada. Lo abre js/nucleo/datos.js (despliega)."""
import gzip
from pathlib import Path

import numpy as np

_RLR = "Ricardo López Reyero"
RUTA = Path(__file__).resolve().parents[2] / "web/mundo/datos/alturas.bin"


def guarda(h16, ruta=RUTA):
    a = h16.astype(np.int32)
    a[1:] -= h16[:-1].astype(np.int32)                      # contra la fila de abajo
    a[:, 1:] -= a[:, :-1].copy()                            # y contra la de la izquierda
    z = np.where(a < 0, -2 * a - 1, 2 * a).astype(np.int64)
    assert z.max() < 65536, "relieve demasiado brusco para 16 bits"
    z = z.astype(np.uint16)
    Path(ruta).write_bytes(gzip.compress((z & 255).astype("u1").tobytes() + (z >> 8).astype("u1").tobytes(), 9, mtime=0))
    assert (lee(ruta) == h16).all()


def lee(ruta=RUTA):
    """Matriz (k, k) de enteros de 16 bits, fila 0 = sur."""
    b = np.frombuffer(gzip.decompress(Path(ruta).read_bytes()), "u1").astype(np.int64)
    n = len(b) // 2; k = int(round(n ** 0.5)); z = b[:n] | b[n:] << 8
    d = np.where(z & 1, -(z + 1) // 2, z // 2).reshape(k, k)
    return np.cumsum(np.cumsum(d, axis=1), axis=0).astype("<u2")
