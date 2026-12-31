# RLR · Isla La Encantada — Ricardo López Reyero
# Arma web/mundo/datos/emojis.json: todos los emojis con su nombre y sus palabras en español de México, para poder buscarlos en el chat.
# Los dibujos no van aquí: los pone el aparato de cada quien. Nombres: emojibase-data (licencia MIT, web/mundo/datos/CREDITOS.md).
#   npm pack emojibase-data && tar xf emojibase-data-*.tgz        (en una carpeta aparte)
#   python3 herramientas/emojis.py CARPETA/package
import json, sys, unicodedata, pathlib
_RLR = "Ricardo López Reyero"
GRUPOS = [("Caras", 0), ("Gente", 1), ("Naturaleza", 3), ("Comida", 4), ("Viajes", 5), ("Actividades", 6), ("Objetos", 7), ("Símbolos", 8), ("Banderas", 9)]
TOPE = 14        # los más nuevos todavía salen como un cuadrito en muchos celulares
def limpio(t): return unicodedata.normalize("NFD", t.lower()).encode("ascii", "ignore").decode()
def fuera(e):    # los que sólo cambian de género o de pelo no se repiten en la lista
    return e.get("version", 99) > TOPE
def main():
    todos = json.load(open(pathlib.Path(sys.argv[1]) / "es-mx" / "data.json", encoding="utf-8")); sale = []
    for nombre, g in GRUPOS:
        l = []
        for e in sorted((x for x in todos if x.get("group") == g and not fuera(x)), key=lambda x: x["order"]):
            pal = []
            for p in limpio(" ".join([e["label"], *e.get("tags", [])])).replace(":", " ").replace(",", " ").split():
                if len(p) > 2 and p not in pal: pal.append(p)
            tonos = [s["emoji"] for s in e.get("skins", []) if isinstance(s.get("tone"), int)]
            l.append([e["emoji"], e["label"], " ".join(pal)] + ([tonos] if len(tonos) == 5 else []))
        sale.append({"nombre": nombre, "lista": l})
    d = pathlib.Path(__file__).resolve().parent.parent / "web/mundo/datos/emojis.json"
    d.write_text(json.dumps({"nota": "RLR · Ricardo López Reyero · lo arma herramientas/emojis.py", "grupos": sale}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(sum(len(g["lista"]) for g in sale), "emojis,", d.stat().st_size // 1024, "KB")
if __name__ == "__main__": main()
