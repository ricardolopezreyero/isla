# RLR · Isla La Encantada — Ricardo López Reyero
# HORNO DE LUZ: calcula, una sola vez y sin prisa, cuánto cielo y cuánta lámpara llega a cada rincón de un edificio, con
# todos sus rebotes. El mundo sólo lo lee (luz/horneada.js): por eso se ve mejor y además corre más rápido.
#   python3 herramientas/estudio/luz.py                 hornea los edificios cuyo modelo cambió
#   python3 herramientas/estudio/luz.py lobby villa     sólo ésos      ·      --todo   todos otra vez
#   necesita: pip install numpy embreex
# Qué guarda: una rejilla por TIPO de edificio (no por copia), en el marco del modelo; si el edificio se mueve o se gira, su luz va con él.
#   cielo    fracción de la luz del cielo que llega (1 = a la intemperie) y desde dónde
#   lámpara  luz de las anclas `luz` de interior, para multiplicarla por el nivel de la hora o del apagador
# El sol NO se hornea: ése se mueve y su sombra se calcula en vivo.
import gzip, hashlib, json, struct, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import glb

_RLR = "Ricardo López Reyero"
RAIZ = Path(__file__).resolve().parents[2]; MOD = RAIZ / "web/mundo/modelos"; SAL = MOD / "luz"
PASO, RAYOS, REBOTES, ORILLA = 0.5, 128, 5, 1.5         # metros por celda · direcciones · rebotes · metros que la rejilla sale del edificio
SUELO = 0.22                                           # cuánta luz devuelve el jardín
# Qué parte de cada modelo se hornea: [x0, x1, y0, y1, z0, z1, metros por celda]. None = su caja completa. Lo que no está aquí, no se hornea.
CAJAS = {
    "lobby": [-32.2, 32.2, -16.4, 17.4, -0.3, 9.4, 0.5], "spa": [-22.1, 22.1, -15.0, 14.1, -0.3, 6.6, 0.5], "suite": None, "tienda": None, "club_playa": None, "cabina_spa": None, "club_nautico": None,
    "villa": None, "villa_b": None, "villa_c": None, "ala": None,
    "yate": [-4.3, 4.3, -16.7, 13.5, 0.4, 10.6, 0.4], "yate_b": [-4.3, 4.3, -16.7, 13.5, 0.4, 10.6, 0.4], "yate_c": [-4.3, 4.3, -16.7, 13.5, 0.4, 10.6, 0.4], "yate_insignia": [-5.6, 5.6, -24.7, 19.7, 0.5, 11.3, 0.45],
    "tienda_moda": [-13.944, 13.9, -11.7, 10.286, -1.0, 24.5, 0.5515],               # medida para que en cada muro de afuera caiga el centro de una celda: así no se cuela la luz del cielo por las esquinas
    "restaurante": [-25, 25, -23, 3, 2.0, 9.0, 0.5], "horizonte": [-47.7, 47.7, -34.8, 1.5, 0.3, 13.6, 0.6],
}
# A bordo (y en la tienda, que tiene un piso bajo el nivel del muelle) la luz nunca se apaga del todo: ahí no hay ventanas. {tipo: nivel mínimo de sus lámparas, a cualquier hora}. Con el apagador sí se puede.
MINIMO = {"tienda_moda": 0.60, "yate": 0.55, "yate_b": 0.55, "yate_c": 0.55, "yate_insignia": 0.55}
# Cuánta luz devuelve cada material (0 negro, 1 blanco). Se busca por el principio del nombre.
CLARO = {"estuco": .74, "interior": .74, "plafon": .80, "blanco": .80, "ceramica": .75, "marmol_verde": .15, "marmol": .72, "sabana": .8, "tela_blanca": .78, "lino": .7, "cortina": .65, "persiana": .6, "casco_azul": .05, "casco_grafito": .06, "casco_perla": .55, "casco": .82, "moqueta": .42, "pantalla_lino": .7,
         "travertino": .60, "caliza": .60, "zellige": .6, "azulejo": .55, "piedra_oscura": .12, "piedra_volcanica": .12, "piedra_muro": .38, "laja": .35, "mosaico": .4,
         "nogal": .16, "madera_oscura": .09, "madera_clara": .42, "teca": .30, "duela": .34, "deck": .28, "lambrin": .22, "celosia": .25, "paja": .22, "ratan": .35, "tapete": .45,
         "tela_arena": .5, "tela": .3, "bronce": .25, "negro": .04, "laca_negra": .04, "tierra": .12, "hoja": .15, "barro": .3, "agua": .12, "pantalla_mar": .1}
PASA = ("vidrio", "canto_vidrio", "agua", "velo", "gasa", "halo", "sombra_suave", "luz_", "foco", "boquillas", "contacto", "enredadera", "hoja", "flor", "flecos", "linterna", "botellas", "espejo_", "apagador", "pantalla_lino")   # deja pasar la luz o no estorba
AFUERA = ("terraza", "azotea", "llegada", "gala", "fuego", "bar_agua", "jardin", "muelle", "alberca")                 # estas lámparas siguen siendo luces en vivo (igual que en capa_luces.js)
FUERZA = {"indirecta": 1.0, "lampara": 0.75, "colgante": 1.5}
TIPO = {5126: "<f4", 5123: "<u2", 5125: "<u4"}


def malla(nombre):
    """Triángulos opacos de un modelo, en metros: (vértices, caras, claridad por cara). Ejes del GLB: x derecha, y arriba, z = −frente."""
    j, B = glb.abre(MOD / f"{nombre}.glb")
    def lee(i, n):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; t = np.dtype(TIPO[a["componentType"]])
        return np.ndarray((a["count"], n), t, B, v.get("byteOffset", 0) + a.get("byteOffset", 0), (v.get("byteStride", 0) or t.itemsize * n, t.itemsize)).copy()
    V, F, C = [], [], []; k = 0
    for nd in j["nodes"]:
        if "mesh" not in nd: continue
        if "__choque" in nd.get("name", ""): continue                                          # lo que sólo se toca no hace sombra
        assert not any(q in nd for q in ("matrix", "rotation", "scale", "translation")), f"{nombre}: nodo con transformación"
        for p in j["meshes"][nd["mesh"]]["primitives"]:
            m = j["materials"][p["material"]]["name"]
            if m.startswith(PASA): continue
            v = lee(p["attributes"]["POSITION"], 3).astype(np.float32); f = lee(p["indices"], 1).astype(np.int64).reshape(-1, 3)
            c = next((x for q, x in CLARO.items() if m.startswith(q)), .4); V.append(v); F.append(f + k); C.append(np.full(len(f), c, np.float32)); k += len(v)
    return np.concatenate(V), np.concatenate(F), np.concatenate(C)


def escena(nombre, ind):
    V, F, C = malla(nombre)
    for a in ind[nombre]["anclas"].get("modulo", []):                                  # las alas llevan sus cuartos puestos
        v, f, c = malla(a["modelo"]); g = np.radians(a.get("rz", 0)); s, q = np.sin(g), np.cos(g)
        w = np.stack([v[:, 0] * q + v[:, 2] * s + a["x"], v[:, 1] + a["z"], -v[:, 0] * s + v[:, 2] * q - a["y"]], 1).astype(np.float32)
        F = np.concatenate([F, f + len(V)]); V = np.concatenate([V, w]); C = np.concatenate([C, c])
    return V, F, C


def hornea(nombre):
    from embreex import rtcore_scene; from embreex.mesh_construction import TriangleMesh
    t0 = time.time(); ind = json.loads((MOD / "indice.json").read_text()); caja = CAJAS[nombre]; paso = PASO
    if caja: x0, x1, y0, y1, z0, z1, paso = caja
    else: (x0, y0, z0, x1, y1, z1) = ind[nombre]["caja"]; z0 = max(z0, -0.3)
    lo = np.array([x0, z0, -y1]) - [ORILLA, 0, ORILLA]; hi = np.array([x1, z1, -y0]) + ORILLA
    n = np.ceil((hi - lo) / paso).astype(int); hi = lo + n * paso; nx, ny, nz = n
    V, F, C = escena(nombre, ind); esc = rtcore_scene.EmbreeScene(); TriangleMesh(esc, V[F].astype(np.float32))
    nor = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); nor /= np.linalg.norm(nor, axis=1, keepdims=True) + 1e-12
    g = np.stack(np.meshgrid(np.arange(nz), np.arange(ny), np.arange(nx), indexing="ij"), -1).reshape(-1, 3)[:, ::-1]; P = (lo + (g + 0.5) * paso).astype(np.float32); N = len(P)
    k = np.arange(RAYOS) + 0.5; h = 1 - 2 * k / RAYOS; a = np.pi * (1 + 5 ** .5) * k; q = np.sqrt(1 - h * h); D = np.stack([q * np.cos(a), h, q * np.sin(a)], 1).astype(np.float32)

    def celda(p):                                                                      # celda donde cae un punto (o −1 afuera)
        c = np.floor((p - lo) / paso).astype(np.int32); ok = ((c >= 0) & (c < n)).all(1); return np.where(ok, c[:, 0] + nx * (c[:, 1] + ny * c[:, 2]), -1)
    # un solo tiro de rayos; los rebotes sólo vuelven a leer lo que cada rayo encontró
    ve = np.empty((RAYOS, N), np.int32); cara = np.empty((RAYOS, N), np.int32); reves = np.zeros(N, np.float32); cerca = np.full(N, 9.0, np.float32)
    for r in range(RAYOS):
        d = np.broadcast_to(D[r], P.shape).astype(np.float32).copy(); s = esc.run(P, d, output=1); f = s["primID"].astype(np.int64); t = s["tfar"]; toca = f >= 0
        atras = toca & ((nor[f] @ D[r]) > 0); reves += atras; cerca = np.minimum(cerca, np.where(toca, t, 9))
        piso = (~toca) & (D[r, 1] < 0) & (P[:, 1] > 0); tp = np.where(piso, P[:, 1] / max(-D[r, 1], 1e-6), 0)
        lado = np.where((nor[f] @ D[r])[:, None] > 0, -nor[f], nor[f]); x = P + D[r] * np.where(toca, t, tp)[:, None] + np.where(toca[:, None], lado, [0, 1, 0]) * paso * 0.55
        ve[r] = np.where(toca | piso, celda(x), -2); cara[r] = np.where(toca, np.where((nor[f] @ D[r]) > 0, -f - 1, f + 1), 0)
    dentro = reves > RAYOS * 0.30                                                       # la celda quedó dentro de un muro o de un mueble
    # lámparas: luz directa que ve cada celda
    dirL = np.zeros((N, 4), np.float32); nl = 0
    for l in ind[nombre]["anclas"].get("luz", []):
        if l.get("tipo") == "fuego" or any(q in (l.get("zona") or "") for q in AFUERA): continue
        o = np.array([l["x"], l["z"], -l["y"]], np.float32); w = o - P; dd = np.linalg.norm(w, axis=1); u = w / np.maximum(dd, 1e-4)[:, None]; cer = np.flatnonzero(dd < 16)
        if not len(cer): continue
        s = esc.run(P[cer], u[cer].astype(np.float32), output=1); libre = (s["primID"].astype(np.int64) < 0) | (s["tfar"] > dd[cer] - 0.28)
        fl = FUERZA.get(l.get("tipo"), 1.0) * libre / (dd[cer] ** 2 + 0.35); dirL[cer, 0] += fl / 4; dirL[cer, 1:] += u[cer] * (fl / 4)[:, None]; nl += 1

    def siembra(E):                                                                     # las celdas tapadas copian a sus vecinas buenas
        E = E.reshape(nz, ny, nx, 4).copy(); bien = (~dentro).reshape(nz, ny, nx).astype(np.float32)
        for _ in range(3):
            sE = np.zeros_like(E); sW = np.zeros_like(bien); peso = bien / (0.03 + E[..., 0]) ** 1.5 if nombre in MINIMO else bien      # a bordo los muros son delgados: manda la vecina más oscura, para que no se cuele el sol
            for ax in range(3):
                for dlt in (1, -1):
                    w = np.roll(peso, dlt, ax); idx = [slice(None)] * 3; idx[ax] = 0 if dlt == 1 else -1; w[tuple(idx)] = 0; sE += np.roll(E, dlt, ax) * w[..., None]; sW += w
            pon = (bien == 0) & (sW > 0); E[pon] = sE[pon] / sW[pon][:, None]; bien[pon] = 1
        return E.reshape(-1, 4)

    def alisa(E):                                                                       # promedia con las vecinas parecidas: quita el grano sin cruzar muros
        E = E.reshape(nz, ny, nx, 4); q = np.sqrt(np.maximum(E[..., :1], 0)); S = E.copy(); W = np.ones_like(q)
        for ax in range(3):
            for dlt in (1, -1):
                v = np.roll(E, dlt, ax); w = np.exp(-((np.roll(q, dlt, ax) - q) / 0.035) ** 2) * 0.6; idx = [slice(None)] * 3; idx[ax] = 0 if dlt == 1 else -1; w[tuple(idx)] = 0; S += v * w; W += w
        return (S / W).reshape(-1, 4)

    claro = np.concatenate([[0], C]); NC = np.concatenate([[[0, 1, 0]], nor]).astype(np.float32); sal = []
    for modo in ("cielo", "lampara"):
        E = np.zeros((N, 4), np.float32); abierto = np.array([.5 + SUELO / 2, 0, .5 - SUELO / 2, 0], np.float32)
        for vuelta in range(REBOTES + 1):
            Z = np.zeros((N, 4), np.float32)
            for r in range(RAYOS):
                c = ve[r]; f = cara[r]; af = np.abs(f); nn = NC[af] * np.sign(f + 0.5)[:, None]; e = E[np.maximum(c, 0)]
                L = np.maximum(e[:, 0] + 2 * (e[:, 1:] * nn).sum(1), 0) * np.where(f == 0, SUELO, claro[af])
                if modo == "cielo":
                    fuera = np.maximum(abierto[0] + 2 * abierto[2] / 2 * nn[:, 1], 0) * np.where(f == 0, SUELO, claro[af])
                    L = np.where(c == -1, fuera, L); L = np.where(c == -2, 1.0 if D[r, 1] >= 0 else SUELO, L)
                else: L = np.where(c < 0, 0, L)
                Z[:, 0] += L; Z[:, 1:] += L[:, None] * D[r]
            Z /= RAYOS; Z = Z + dirL if modo == "lampara" else Z; Z = siembra(Z); cambio = float(np.abs(Z[:, 0] - E[:, 0]).mean()); E = Z
        sal.append(alisa(alisa(E)))
    A = []
    for E, tope in zip(sal, (1.0, 4.0)):                                                # raíz de la cantidad y, aparte, hacia dónde
        c0 = np.maximum(E[:, :1], 1e-5); A.append(np.concatenate([np.sqrt(np.clip(c0 / tope, 0, 1)), np.clip(E[:, 1:] / c0, -1, 1) * .5 + .5], 1))
    X = np.concatenate(A, 1) * 255; fino = np.array([2, 6, 6, 6, 2, 8, 8, 8])            # N × 8 · escalones que no se alcanzan a ver y comprimen a la mitad
    X = np.clip(np.round(X / fino) * fino, 0, 255).astype(np.uint8)
    X[:, 5:][X[:, 4] < 3] = 128                                                         # donde no llega lámpara, la dirección no importa (y comprime)
    T = X.reshape(nz, ny, nx, 8).transpose(3, 0, 1, 2); T = np.diff(T.astype(np.int16), axis=3, prepend=0).astype(np.uint8)   # diferencias por renglón: comprime el doble
    SAL.mkdir(exist_ok=True); z = gzip.compress(T.tobytes(), 9, mtime=0); (SAL / f"{nombre}.bin").write_bytes(z)
    print(f"{nombre:13s} {nx}×{ny}×{nz}  {len(F)} tri  {nl} lámparas  {dentro.mean():.0%} tapadas  {len(z) // 1024} KB  {time.time() - t0:.0f} s", flush=True)
    return nombre, {"n": [int(nx), int(ny), int(nz)], "lo": [round(float(v), 3) for v in lo], "paso": paso, "lamparas": nl, **({"min": MINIMO[nombre]} if nombre in MINIMO else {}), "firma": firma(nombre, ind)}


def firma(nombre, ind):
    h = hashlib.sha1(glb.huella(MOD / f"{nombre}.glb"))
    for m in sorted({a["modelo"] for a in ind[nombre]["anclas"].get("modulo", [])}): h.update(glb.huella(MOD / f"{m}.glb"))
    h.update(json.dumps([ind[nombre]["anclas"].get("luz"), CAJAS[nombre], PASO, RAYOS, REBOTES, ORILLA, SUELO, CLARO, FUERZA, PASA] + ([MINIMO[nombre], 2] if nombre in MINIMO else [])).encode()); return h.hexdigest()[:12]


def acomoda(D):
    """Lugar de cada edificio dentro de UNA textura 3D (cielo abajo, lámparas arriba): repisas por fondo."""
    falta = sorted(D, key=lambda k: -D[k]["n"][2]); W = max(d["n"][0] for d in D.values()); H = max(192, 2 * max(d["n"][1] for d in D.values())); z = 0; hx = hy = 0
    while falta:
        fondo = D[falta[0]]["n"][2]; y = 0
        while True:
            x = alto = 0
            for k in list(falta):
                a, b, _ = D[k]["n"]
                if x + a <= W and y + 2 * b <= H and (not alto or 2 * b <= alto): D[k]["en"] = [x, y, z]; x += a; alto = max(alto, 2 * b); hx = max(hx, x); hy = max(hy, y + 2 * b); falta.remove(k)
            if not alto: break
            y += alto
        z += fondo
    return [int(hx), int(hy), int(z)]


def main(args):
    ind = json.loads((MOD / "indice.json").read_text()); f = SAL / "luz.json"; D = json.loads(f.read_text()) if f.exists() else {}; D.pop("tam", None)
    pide = [a for a in args if not a.startswith("-")] or [k for k in CAJAS if "--todo" in args or D.get(k, {}).get("firma") != firma(k, ind)]
    if "--sella" in args:                                    # el archivo cambió pero la forma no (p. ej. sólo se recomprimió): vale lo ya horneado
        for k in D: D[k]["firma"] = firma(k, ind)
        pide = []; f.write_text(json.dumps({**{"tam": json.loads(f.read_text())["tam"]}, **D}, separators=(",", ":")) + "\n")
    if not pide: return print("todo horneado: ningún modelo cambió")
    with ProcessPoolExecutor(3) as ex:
        for k, d in ex.map(hornea, pide): D[k] = d
    D = {k: D[k] for k in CAJAS if k in D}; tam = acomoda(D)
    f.write_text(json.dumps({"tam": tam, **D}, separators=(",", ":")) + "\n"); print("textura", tam, f"{np.prod(tam) * 4 / 1e6:.0f} MB en la gráfica ·", sum(x.stat().st_size for x in SAL.glob("*.bin")) // 1024, "KB de descarga")


if __name__ == "__main__": main(sys.argv[1:])
