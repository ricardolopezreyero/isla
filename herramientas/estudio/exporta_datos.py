# RLR · Isla La Encantada — Ricardo López Reyero
# Exporta los datos del mundo para la web (web/mundo/datos/): alturas del terreno, máscaras de suelo y el plano.
# No necesita Blender: sólo numpy y pillow.
# Uso: python herramientas/estudio/exporta_datos.py
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import alturas
import geo
import plano as PL
from plano import plano

_RLR = "Ricardo López Reyero"
RAIZ = Path(__file__).resolve().parents[2]
SAL = RAIZ / "web" / "mundo" / "datos"
HMIN, HRANGO = -50.0, 550.0


def mundo():
    """Terreno con plataformas + plano. Lo usan todos los exportadores para caer en el mismo suelo."""
    T = geo.Terreno()
    P, C = plano(T)
    return T, P, C


def main(hecho=None):
    SAL.mkdir(parents=True, exist_ok=True)
    T, P, C = hecho or mundo()
    h16 = np.clip(np.round((T.H - HMIN) / HRANGO * 65535.0), 0, 65535).astype("<u2")
    alturas.guarda(h16, SAL / "alturas.bin")
    mk = T.mascaras()
    rgb = np.stack([mk["arena"], mk["roca"], mk["jardin"]], axis=-1)
    Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)[::-1]).save(SAL / "mascaras.png", optimize=True)
    Image.fromarray((np.clip(mk["selva"], 0, 1) * 255).astype(np.uint8)[::-1]).save(SAL / "selva.png", optimize=True)
    for c in C:
        c["pts"] = [[round(e, 2), round(n, 2)] for e, n in c["pts"]]
    meta = dict(media=geo.MEDIA, paso=geo.PASO, k=T.k, hmin=HMIN, hrango=HRANGO, volcan=list(geo.VOLCAN),
                horizonte=list(geo.HORIZONTE), restaurante=[float(geo.REST[0]), float(geo.REST[1])])
    for p in P:
        for k, v in list(p.items()):
            if isinstance(v, float):
                p[k] = round(v, 3)
    (SAL / "plano.json").write_text(json.dumps(dict(meta=meta, piezas=P, caminos=C, **{k: json.loads(PL.MUNDO.read_text("utf-8")).get(k, []) for k in ("actividades", "frutales", "espejos")}), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    # La carta del restaurante (del catálogo maestro de platillos), ligera para la web
    cat = json.loads((RAIZ / "data" / "platillos.json").read_text(encoding="utf-8"))
    menu = dict(titulo=cat["titulo"], secciones=[dict(titulo=s["titulo"], platos=[dict(nombre=x["nombre"], descripcion=x["descripcion"]) for x in s["piezas"][:8]]) for s in cat["secciones"]])
    (SAL / "menu.json").write_text(json.dumps(menu, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    from collections import Counter
    print("piezas:", dict(Counter(p["tipo"] for p in P)), "| caminos:", len(C))
    print("alturas:", float(T.H.min()), float(T.H.max()))


if __name__ == "__main__":
    main()
