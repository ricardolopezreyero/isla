# RLR · Isla La Encantada — Ricardo López Reyero
"""El cielo real de la isla, traído del proyecto «tierra» (SuperLeads-LLC/tierra).

De allá sólo se toma la porción que se ve desde la isla:
  - estrellas.bin: las estrellas del catálogo HYG que alguna vez salen sobre el horizonte de la isla
    (declinación > latitud − 90°) y que se ven a simple vista en un cielo oscuro (hasta magnitud MAG_MAX).
  - via_lactea.jpg: el resplandor de la Vía Láctea (sin estrellas), reducido.
  - nubes_isla.jpg: el recorte del mapa de nubes reales (VIIRS, 29-may-2026) alrededor de la isla: todo lo
    que alcanza a verse desde ella hasta el horizonte (la isla, su mar y ≈ 300 km a la redonda).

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
GRADOS_NUBES = 2.8       # radio del recorte de nubes (≈ 310 km: hasta donde se ven nubes altas desde el suelo)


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


def nubes():
    """Recorte de las nubes reales alrededor de la isla (norte arriba), a 512 px."""
    im = Image.open(os.path.join(TIERRA, "publico", "texturas", "nubes-16k-0.jpg"))       # mitad poniente del mundo
    W = im.size[0] * 2
    x, y = (LON + 180) / 360 * W, (90 - LAT) / 180 * im.size[1]
    r = GRADOS_NUBES / 360 * W
    rec = im.crop((int(x - r), int(y - r), int(x + r), int(y + r))).convert("L")
    rec.resize((512, 512), Image.BICUBIC).save(os.path.join(DATOS, "nubes_isla.jpg"), quality=88)
    return rec.size


if __name__ == "__main__":
    n = estrellas(); via_lactea(); t = nubes()
    json.dump({"lat": LAT, "lon": LON, "estrellas": n, "magMax": MAG_MAX, "gradosNubes": GRADOS_NUBES,
               "fuente": "SuperLeads-LLC/tierra: catálogo HYG 4.1, NASA Deep Star Maps 2020 y nubes VIIRS (NASA GIBS) del 29-may-2026"},
              open(os.path.join(DATOS, "cielo.json"), "w"), ensure_ascii=False, indent=1)
    print(f"estrellas: {n} · recorte de nubes: {t} px")
