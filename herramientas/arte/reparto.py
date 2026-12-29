# RLR · Isla La Encantada — Ricardo López Reyero
# Quién va en dónde: el ÚNICO lugar que decide qué escultura ocupa cada sitio de la isla. Los sitios los encuentra muros.py
# (pedestales de cada edificio y claros junto a los caminos); aquí se les pone nombre y se guarda en web/mundo/datos/arte.json:
#   jardin      [[e, n, h, mira, via, id]…]          esculturas  {id de la pieza del plano: [id, id…]}   (en el orden de sus pedestales)
# La capa de arte sólo lee esos nombres. Lo llama `python3 herramientas/mundo.py rehaz`; a mano:
#   python3 herramientas/arte/reparto.py             acomoda lo que falte y respeta todo lo que ya estaba bien puesto
#   python3 herramientas/arte/reparto.py revisa      sólo dice si algo está mal (sale con error si lo hay)
#   python3 herramientas/arte/reparto.py de-nuevo    reparte toda la isla desde cero
#
# El criterio, en orden:
#   1. Nunca la misma pieza dos veces en un edificio ni a la vista: LEJOS dice a cuántos metros puede volver a salir.
#   2. Las grandes, en jardín y una sola vez en toda la isla. Lo delicado y lo de mesa, bajo techo. Lo ancho, donde quepa.
#   3. Cada pieza tiene por lo menos un lugar; y si hay que repetir, le toca a la que menos ha salido.
#   4. A cada lugar, lo suyo (GUSTO): el mar en la marina, el agua y la calma en el spa, lo solemne en la llegada.
# Los empates los decide el nombre del sitio, no el orden: mover una villa no cambia las esculturas de las demás.
import json
import math
import sys
import zlib
from pathlib import Path

_RLR = "Ricardo López Reyero"
WEB = Path(__file__).resolve().parents[2] / "web/mundo"
LEJOS = dict(G=1e9, jardin=260, techo=90)                                       # metros entre dos copias de la misma pieza
PRIMOS = 45                                                                     # y entre dos hermanas (misma forma en otra materia)
DELICADAS = {"alabastro", "onix", "oro", "yeso", "jade", "ceramica", "ceramica_celadon", "vidrio_mar", "vidrio_ambar", "vidrio_cobalto", "laton"}
GUSTO = {                                                                        # edificio o camino → temas que le van
    "lobby": "llegada honor", "horizonte": "honor noche sol calma", "restaurante": "flor mesa sol", "spa": "agua calma flor", "club_nautico": "mar", "suite": "noche mesa calma", "ala": "flor calma juego mar", "villa": "mesa juego calma selva noche",
    "Llegada al lobby": "llegada honor", "Eje del lobby a la alberca": "agua honor llegada", "Paseo del hotel": "juego sol agua mar", "Calle de las alas": "flor calma juego", "Paseo del spa": "agua calma flor", "Paseo de la marina": "mar", "Al restaurante": "sol flor", "A Villa Horizonte": "noche honor",
    "Camino norte": "selva", "Calzada del aeropuerto": "llegada", "Enlace este": "selva", "Andador poniente de la alberca al hotel y la playa": "agua juego", "Andador oriente de la alberca del hotel": "agua juego", "Villas": "selva calma juego flor",
}
PRINCIPALES = ("Llegada", "Eje", "Andador", "Paseo", "Al restaurante", "A Villa", "Calle")      # aquí van primero las grandes
TEMAS = dict(ola="mar", nautilo="mar", caracola="mar", coral="mar", cerebro="mar", ballena="mar", raya="mar", caballito="mar", medusa="mar", erizo="mar", tortuga="mar", horadada="mar calma", cala="flor", vaina="flor selva", flama="noche sol", luna="noche", aros="noche", felino="selva honor", abrazo="calma", manto="calma honor", puerta="llegada honor", torre="llegada honor", rostro="calma", vuelo="mar llegada", cantos="calma agua", discos="calma")      # las primeras 113 no traen tema en su ficha


def azar(*a):
    return zlib.crc32("·".join(map(str, a)).encode()) / 2 ** 32


def familia(t):
    """Las primeras piezas salieron en series (ola_a, ola_b…): son hermanas y no se ponen juntas. Las nuevas no tienen hermanas."""
    return t["id"] if t.get("idea") else t["id"].rsplit("_", 1)[0]


class Pieza:
    def __init__(s, t):
        s.id, s.talla, s.fam, s.materia = t["id"], t["talla"], familia(t), t["m"].split("+")[0]; s.tema = set((t.get("tema") or TEMAS.get(s.fam, "")).split()); s.radio, s.apoyo, s.fondo = t["r"] * t["alto"], t.get("rb", 0) * t["alto"], t.get("fo", t["r"]) * t["alto"]
        s.delicada = s.materia in DELICADAS; s.mueve = bool(t.get("mv"))


class Sitio:
    def __init__(s, clave, e, n, casa, gusto, fuera, grande=False, plano=9.0, holgado=9.0):
        s.clave, s.e, s.n, s.casa, s.gusto, s.fuera, s.grande, s.plano, s.holgado, s.id = clave, e, n, casa, set(gusto.split()), fuera, grande, plano, holgado, None

    def cabe(s, p):
        if s.fuera: return (p.talla == "G" and s.grande and p.apoyo + 0.16 <= s.plano) or (p.talla == "M" and not p.delicada)
        return p.talla != "G" and p.fondo <= 0.50 and p.radio <= s.holgado

    def quiere(s, p):
        """Qué tan bien le queda: el tema, lo que se mece va mejor donde hay brisa, y un desempate que depende sólo de los dos nombres."""
        return 1.0 * min(2, len(s.gusto & p.tema)) + (0.4 if p.mueve and s.fuera else 0) + 0.9 * azar(s.clave, p.id)


def variante(p):
    return p["tipo"] if p["tipo"] != "villa" else ("villa", "villa_b", "villa_c")[p.get("variante", 0)]


def planea(d, plano, alto=None):
    """Todos los sitios de la isla, cada uno con su nombre propio. alto(e, n) sirve para saber qué tan ancho está parejo el jardín."""
    S = []
    for e, n, h, mira, via, *_ in d["jardin"]:
        ancho = 9.0
        if alto:
            c = alto(e, n); ancho = 0.8
            while ancho < 3.0 and all(-0.45 < alto(e + (ancho + 0.2) * math.cos(a), n + (ancho + 0.2) * math.sin(a)) - c < 0.13 for a in (k * math.pi / 6 for k in range(12))): ancho += 0.2
        S.append(Sitio(f"{via}·{round(e)}·{round(n)}", e, n, None, GUSTO["Villas" if via.startswith("Villas") else via] if via in GUSTO or via.startswith("Villas") else "", True, not via.startswith("Villas"), ancho))
    for p in plano["piezas"]:
        L = d["pedestales"].get(variante(p), []); a = math.radians(p["mira"])
        for i, (x, y, z, _) in enumerate(L): S.append(Sitio(f"{p['id']}·{i}", p["e"] + x * math.cos(a) + y * math.sin(a), p["n"] - x * math.sin(a) + y * math.cos(a), p["id"], GUSTO.get(p["tipo"], ""), False, holgado=min([0.78] + [math.dist((x, y), q[:2]) / 2 for j, q in enumerate(L) if j != i and abs(q[2] - z) < 2])))
    return S


def problema(s, p, S):
    """Por qué p no puede estar en s, dadas las demás. Vacío = sí puede."""
    if not s.cabe(p): return "no cabe o no va ahí"
    for o in S:
        if o is s or o.id is None: continue
        q = o.p; lejos = math.dist((s.e, s.n), (o.e, o.n))
        if q.id == p.id and ((s.casa and s.casa == o.casa) or lejos < (LEJOS["G"] if p.talla == "G" else LEJOS["jardin"] if s.fuera and o.fuera else LEJOS["techo"])): return f"repetida en {o.clave}, a {lejos:.0f} m"
        if q.fam == p.fam and ((s.casa and s.casa == o.casa) or lejos < PRIMOS): return f"junto a su hermana {q.id} en {o.clave}"
    return ""


def reparte(d, plano, alto=None, de_nuevo=False):
    """Escribe en d qué escultura va en cada sitio. Lo que ya estaba puesto y sigue siendo válido no se toca."""
    P = {t["id"]: Pieza(t) for t in json.loads((WEB / "modelos/arte/indice.json").read_text())}; S = planea(d, plano, alto); viejos = [] if de_nuevo else _puestos(d, plano); usos, famosa = {k: 0 for k in P}, {}
    def pon(s, p):
        if s.id: usos[s.id] -= 1; famosa[s.p.fam] -= 1
        s.id, s.p = p.id, p; usos[p.id] += 1; famosa[p.fam] = famosa.get(p.fam, 0) + 1
    for s, i in _aparea(S, viejos):
        if i in P and not problema(s, P[i], S): pon(s, P[i])
    antes = sum(s.id is not None for s in S)
    def busca(p):                                                               # un lugar para una pieza que no tiene: libre, o de otra que ya sale dos veces
        l = sorted((s for s in S if s.cabe(p) and (s.id is None or usos[s.id] > 1)), key=lambda s: -(s.quiere(p) + (0.8 if p.talla == "G" and s.clave.startswith(PRINCIPALES) else 0) - (1.5 if s.id else 0)))
        return next((s for s in l if not problema(s, p, S)), None)
    sueltas = []
    for p in sorted(P.values(), key=lambda p: (p.talla != "G", -p.apoyo if p.talla == "G" else azar(p.id))):      # de las grandes, primero las anchas: son las que menos opciones tienen
        if usos[p.id]: continue
        s = busca(p); pon(s, p) if s else sueltas.append(p.id)
    for s in sorted((s for s in S if s.id is None), key=lambda s: azar(s.clave)):
        for p in sorted((p for p in P.values() if s.cabe(p)), key=lambda p: 1.3 * usos[p.id] + 0.45 * famosa.get(p.fam, 0) - s.quiere(p)):
            if not problema(s, p, S): pon(s, p); break
    vacios = [s.clave for s in S if s.id is None]; n = len(d["jardin"]); d["jardin"] = [[*j[:5], s.id] for j, s in zip(d["jardin"], S)]; d["esculturas"] = {}
    for s in S[n:]: d["esculturas"].setdefault(s.casa, []).append(s.id)
    print(f"esculturas: {len(S)} puestas ({antes} ya estaban), {len({s.id for s in S if s.id})} distintas de {len(P)}; la que más sale, {max(usos.values())} veces" + (f"; sin lugar: {sueltas}" if sueltas else "") + (f"; sitios vacíos: {vacios}" if vacios else "")); return d


def _puestos(d, plano):
    """(clave, e, n, id) de lo que hoy dice arte.json."""
    q = [("jardin", j[0], j[1], j[5]) for j in d["jardin"] if len(j) > 5]
    return q + [(f"{c}·{i}", None, None, k) for c, l in d.get("esculturas", {}).items() for i, k in enumerate(l)]


def _aparea(S, viejos):
    """Un pedestal se reconoce por su nombre; un sitio de jardín, por estar a menos de 9 m de donde estaba."""
    nom = {c: i for c, e, _, i in viejos if e is None}; jar = [v for v in viejos if v[1] is not None]
    for s in S:
        if not s.fuera: yield s, nom.get(s.clave); continue
        v = min(jar, key=lambda v: math.dist((s.e, s.n), v[1:3]), default=None)
        if v and math.dist((s.e, s.n), v[1:3]) < 9: jar.remove(v); yield s, v[3]


def revisa(d, plano):
    """Lista de problemas en palabras. Vacía = la colección está bien puesta."""
    P = {t["id"]: Pieza(t) for t in json.loads((WEB / "modelos/arte/indice.json").read_text())}; S = planea(d, plano); mal = []; ids = [j[5] if len(j) > 5 else None for j in d["jardin"]] + [None] * (len(S) - len(d["jardin"]))
    for k, s in enumerate(S): s.id = ids[k] if s.fuera else (d.get("esculturas", {}).get(s.casa, []) + [None] * 99)[int(s.clave.rsplit("·", 1)[1])]; s.p = P.get(s.id); mal += [] if s.p else [f"{s.clave}: «{s.id}» no existe"]
    if mal: return mal
    mal += [f"{s.clave}: {s.id} {x}" for s in S if (x := problema(s, s.p, S))]; faltan = set(P) - {s.id for s in S}; return mal + ([f"sin lugar en la isla: {sorted(faltan)}"] if faltan else [])


def guarda(d):
    (WEB / "datos/arte.json").write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace('],"', '],\n"') + "\n")


if __name__ == "__main__":
    d, plano = (json.loads((WEB / f"datos/{x}.json").read_text()) for x in ("arte", "plano"))
    if "revisa" not in sys.argv:
        import muros
        guarda(reparte(d, plano, muros.altura(plano), "de-nuevo" in sys.argv))
    mal = revisa(d, plano); print("\n".join("  ! " + x for x in mal) if mal else "Colección bien puesta: nada se repite a la vista, nada fuera de su lugar."); sys.exit(bool(mal))
