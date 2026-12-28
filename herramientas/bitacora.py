# RLR · Isla La Encantada — Ricardo López Reyero
# Bitácora de imágenes: guarda cada captura del avance del mundo en bitacora/img/ (JPEG, 1920 px de ancho
# como máximo), la anota en bitacora/indice.json y reescribe bitacora/README.md como álbum por día.
# La historia de cómo se fue construyendo la isla queda en el repositorio.
#
#   python3 herramientas/bitacora.py captura.png "Pie de foto" [--frente cielo]
#   python3 herramientas/bitacora.py --lote lote.json       # [{"archivo": "...", "pie": "...", "frente": "..."}]
#   python3 herramientas/bitacora.py --album                # sólo reescribe el README
import json, re, sys, hashlib, datetime, unicodedata
from pathlib import Path
from PIL import Image

_RLR = "Ricardo López Reyero"
RAIZ = Path(__file__).resolve().parent.parent / "bitacora"
IMG, INDICE = RAIZ / "img", RAIZ / "indice.json"
ANCHO, CALIDAD = 1920, 86
FRENTES = {
    "mundo": "El mundo", "cielo": "Cielo, nubes y luz", "gente": "Gente", "yo": "Verse a uno mismo", "mar": "Mar y arrecifes",
    "cuevas": "Cuevas", "fauna": "Fauna", "vegetacion": "Vegetación", "arquitectura": "Arquitectura e interiores",
    "avatares": "Avatares", "charla": "Conversación con los habitantes", "interfaz": "Interfaz", "portada": "Portada", "pruebas": "Pruebas y depuración",
}


def _slug(texto):
    s = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:48] or "captura"


def _lee():
    return json.loads(INDICE.read_text("utf-8")) if INDICE.exists() else []


def agrega(archivo, pie, frente="mundo", indice=None):
    """Copia una imagen a la bitácora. Devuelve la entrada (o None si esa misma imagen ya estaba)."""
    # Regla del dueño: hay rincones de la isla que no se anuncian; sus capturas no entran a la bitácora (el repo es público).
    if re.search(r"cueva|gruta|caverna|cenote", f"{archivo} {pie} {frente}", re.I):
        return None
    archivo = Path(archivo)
    datos = archivo.read_bytes()
    huella = hashlib.sha1(datos).hexdigest()[:12]
    propio = indice is None
    indice = _lee() if propio else indice
    if any(e["huella"] == huella for e in indice):
        return None
    cuando = datetime.datetime.fromtimestamp(archivo.stat().st_mtime, datetime.timezone.utc)
    IMG.mkdir(parents=True, exist_ok=True)
    nombre = f"{cuando:%Y-%m-%d_%H%M}_{_slug(archivo.stem)}.jpg"
    k = 2
    while (IMG / nombre).exists():
        nombre = f"{cuando:%Y-%m-%d_%H%M}_{_slug(archivo.stem)}-{k}.jpg"; k += 1
    im = Image.open(archivo).convert("RGB")
    if im.width > ANCHO:
        im = im.resize((ANCHO, round(im.height * ANCHO / im.width)), Image.LANCZOS)
    im.save(IMG / nombre, "JPEG", quality=CALIDAD, optimize=True, progressive=True)
    entrada = {"archivo": nombre, "fecha": f"{cuando:%Y-%m-%d %H:%M}", "frente": frente if frente in FRENTES else "mundo",
               "pie": pie.strip(), "origen": archivo.name, "huella": huella, "ancho": im.width, "alto": im.height}
    indice.append(entrada)
    if propio:
        _guarda(indice)
    return entrada


def _guarda(indice):
    indice.sort(key=lambda e: (e["fecha"], e["archivo"]))
    RAIZ.mkdir(parents=True, exist_ok=True)
    INDICE.write_text(json.dumps(indice, ensure_ascii=False, indent=1) + "\n", "utf-8")
    album(indice)


def album(indice=None):
    indice = _lee() if indice is None else indice
    dias = {}
    for e in indice:
        dias.setdefault(e["fecha"][:10], []).append(e)
    L = ["# Bitácora de imágenes · Isla La Encantada", "",
         "Cada captura que se toma mientras se construye el mundo queda guardada aquí, en orden. "
         f"Van **{len(indice)} imágenes**. Las más recientes están al final de cada día.", "",
         "Se agregan con `python3 herramientas/bitacora.py captura.png \"Pie de foto\" --frente cielo`.", ""]
    for dia in sorted(dias, reverse=True):
        L += [f"## {dia}", ""]
        por = {}
        for e in dias[dia]:
            por.setdefault(e["frente"], []).append(e)
        for f in FRENTES:
            if f not in por:
                continue
            L += [f"### {FRENTES[f]}", ""]
            for e in por[f]:
                L += [f"**{e['fecha'][11:]} UTC** — {e['pie']}", "", f"![{e['pie']}](img/{e['archivo']})", ""]
    (RAIZ / "README.md").write_text("\n".join(L), "utf-8")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] == "--album":
        album(); sys.exit()
    if a[0] == "--lote":
        indice, n = _lee(), 0
        for x in json.loads(Path(a[1]).read_text("utf-8")):
            n += bool(agrega(x["archivo"], x["pie"], x.get("frente", "mundo"), indice))
        _guarda(indice)
        print(f"{n} imágenes nuevas; la bitácora tiene {len(indice)}")
    else:
        frente = a[a.index("--frente") + 1] if "--frente" in a else "mundo"
        e = agrega(a[0], a[1] if len(a) > 1 else Path(a[0]).stem, frente)
        print("guardada:" if e else "ya estaba:", e["archivo"] if e else a[0])
