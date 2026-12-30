# RLR · Isla La Encantada — Ricardo López Reyero
"""El cielo real de la isla, traído del proyecto «tierra» (SuperLeads-LLC/tierra).

De allá sólo se toma la porción que se ve desde la isla:
  - estrellas.bin: las estrellas del catálogo HYG que alguna vez salen sobre el horizonte de la isla
    (declinación > latitud − 90°) y que se ven a simple vista en un cielo oscuro (hasta magnitud MAG_MAX).
  - via_lactea.jpg: el resplandor de la Vía Láctea (sin estrellas), reducido.

Uso:  python herramientas/estudio/cielo_tierra.py [/ruta/a/tierra]
"""
import json, os, sys
import numpy as np
from PIL import Image

_RLR = "Ricardo López Reyero"
Image.MAX_IMAGE_PIXELS = None
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TIERRA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(RAIZ), "tierra")
DATOS = os.path.join(RAIZ, "web", "mundo", "datos")
TEX = os.path.join(RAIZ, "web", "mundo", "tex")

# Dónde está la isla (frente a Cabo Pulmo, Baja California Sur) y qué tanto cielo alcanza a ver
LAT, LON = 23.44, -109.42
MAG_MAX = 8.0            # límite a simple vista en un cielo totalmente oscuro


def estrellas():
    d = np.fromfile(os.path.join(TIERRA, "publico", "cielo", "estrellas.bin"),
                    dtype=[("ra", "<f4"), ("dec", "<f4"), ("rgb", "u1", 3), ("mag", "u1")])
    mag = -1.5 + d["mag"].astype(np.float32) * 13 / 255
    ok = (mag <= MAG_MAX) & (np.degrees(d["dec"]) > LAT - 90 - 1)
    d = d[ok]
    ra, dec = d["ra"].astype(np.float64), d["dec"].astype(np.float64)
    v = np.stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)], 1)     # vector ecuatorial unitario
    with open(os.path.join(DATOS, "estrellas.bin"), "wb") as f:
        f.write(np.uint32(len(d)).tobytes())
        f.write(np.round(v * 32767).astype("<i2").tobytes())                                # 6 bytes: dirección
        f.write(np.concatenate([d["rgb"], d["mag"][:, None]], 1).astype("u1").tobytes())    # 4 bytes: color y magnitud
    return len(d)


def via_lactea():
    im = Image.open(os.path.join(TIERRA, "publico", "ligeras", "via-lactea.jpg")).convert("RGB")
    im.resize((2048, 1024), Image.LANCZOS).save(os.path.join(TEX, "via_lactea.jpg"), quality=84, optimize=True)


if __name__ == "__main__":
    n = estrellas(); via_lactea()
    json.dump({"lat": LAT, "lon": LON, "estrellas": n, "magMax": MAG_MAX, "fuente": "SuperLeads-LLC/tierra: catálogo HYG 4.1 y NASA Deep Star Maps 2020"},
              open(os.path.join(DATOS, "cielo.json"), "w"), ensure_ascii=False, indent=1)
    print(f"estrellas: {n}")
