# RLR · Isla La Encantada — Ricardo López Reyero
# Lo que va DENTRO de los cajones, listo para la web. Junta tres cosas: las cosas de la familia «cajon» (y las del catálogo que
# también se guardan), la tabla contenido_cajones.py (qué va en cada cajón) y las medidas de los muebles
# (web/mundo/modelos/cajones.json, lo escribe herramientas/estudio/fabrica.py). Deja:
#   web/mundo/modelos/objetos/cajones/<id>.glb    una cosa por archivo; lo que se mueve (tapa, manecillas) va en nodos aparte
#   web/mundo/modelos/objetos/cajones.json        fichas (nombre, frase, medidas, gracia) y el contenido, por mueble
# y revisa que todo quepa en todos los muebles, que nada se repita en un mismo cuarto y que nada quede tapado o al aire.
#   python3 herramientas/objetos/fabrica_objetos.py --familia cajon     (lo llama la fábrica)
#   python3 herramientas/objetos/cajones.py                             sólo revisa y escribe cajones.json (no toca modelos)
import json
import math
import pathlib
import re
import sys

import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import lib  # noqa: E402

_RLR = "Ricardo López Reyero"
CARPETA = lib.SAL / "cajones"
SALIDA = lib.SAL / "cajones.json"
MUEBLES = lib.RAIZ / "web" / "mundo" / "modelos" / "cajones.json"
TOPE = 4100                                                   # triángulos por cosa: un cajón entero no pasa de 25 mil


def _web(v):
    """De los ejes de la fábrica (+Z arriba, +Y al fondo) a los de la escena (+Y arriba, −Z al fondo)."""
    return [round(float(v[0]), 4), round(float(v[2]), 4), round(-float(v[1]), 4)]


def _recorta(arr, quita):
    """Los triángulos de un arreglo que no están en `quita` = [(inicio, cuántos)], con sus vértices compactados."""
    P, N, UV, C, I = arr
    si = np.ones(len(I), bool)
    for a, n in quita:
        si[a:a + n] = False
    return _compacta(P, N, UV, C, I[si])


def _compacta(P, N, UV, C, I):
    if not len(I):
        return None
    v, inv = np.unique(I.ravel(), return_inverse=True)
    return P[v], N[v], UV[v], C[v], inv.reshape(-1, 3)


def _copia_impresos(obras, atlas):
    """Aparta de una vez el lugar de todo lo impreso que viene de otras familias, de lo más alto a lo más bajo: así las filas del atlas casi no dejan huecos."""
    from familias.cajon import ATLAS
    faltan = {}
    for ob in obras:
        for mat, (P, N, UV, C, I) in ob.arreglos().items():
            if not mat.startswith("impreso_") or mat == ATLAS.material:
                continue
            de = atlas[mat[8:]]; cen = UV[I].mean(axis=1) * de.lado
            for nombre, (x, y, w, h, pinta) in de.celdas.items():
                if not ((cen[:, 0] >= x) & (cen[:, 0] <= x + w) & (cen[:, 1] >= y) & (cen[:, 1] <= y + h)).any():
                    continue
                e = min(1.0, 260 / max(w, h))                 # las cartas enteras del restaurante se copian más chicas
                def reducida(d, w_, h_, p=pinta, W=w, H=h):
                    from PIL import Image, ImageDraw
                    im = Image.new("RGB", (W, H), (240, 236, 226)); p(ImageDraw.Draw(im), W, H); d._image.paste(im.resize((w_, h_), Image.LANCZOS))
                faltan[f"{mat[8:]}:{nombre}"] = (max(4, round(w * e)), max(4, round(h * e)), reducida)
    for k, c in sorted(faltan.items(), key=lambda t: (-t[1][1], -t[1][0], t[0])):
        if k not in ATLAS.celdas:
            ATLAS.celda(k, *c)


def _traduce_impresos(ob, atlas):
    """Lo impreso de otras familias (la etiqueta de una botella del restaurante) se copia a este atlas: así todo el cajón comparte una textura."""
    from familias.cajon import ATLAS
    sal = {}
    for mat, (P, N, UV, C, I) in ob.arreglos().items():
        if mat.startswith("impreso_") and mat != ATLAS.material:
            de = atlas[mat[8:]]
            UV = UV.copy(); L = de.lado; cen = UV[I].mean(axis=1) * L; hecho = np.zeros(len(UV), bool)
            for nombre, (x, y, w, h, pinta) in de.celdas.items():
                t = (cen[:, 0] >= x) & (cen[:, 0] <= x + w) & (cen[:, 1] >= y) & (cen[:, 1] <= y + h)
                if not t.any():
                    continue
                k = f"{mat[8:]}:{nombre}"
                u0, v0, u1, v1 = ATLAS.uv(k); vs = np.unique(I[t]); vs = vs[~hecho[vs]]; hecho[vs] = True
                UV[vs, 0] = u0 + ((UV[vs, 0] * L - x) / w).clip(0, 1) * (u1 - u0); UV[vs, 1] = v0 + ((UV[vs, 1] * L - y) / h).clip(0, 1) * (v1 - v0)
            mat = ATLAS.material
        sal[mat] = (P, N, UV, C, I)
    return sal


COMO = set(re.findall(r"(\w+): \[", (lib.RAIZ / "web/mundo/js/objetos/tesoro.js").read_text().split("const COMO")[1].split("const IMPRESO")[0]))   # los materiales que el cajón sabe vestir


def _se_lee_de_cabeza(arr):
    """¿Lo impreso que mira hacia arriba (una caja de cerillos, una guía) tiene su cabeza hacia +Y? Entonces en el cajón se voltea, para leerse."""
    suma = 0.0
    for m, (P, N, UV, C, I) in arr.items():
        if m.startswith("impreso_"):
            for t in I[N[I][:, :, 2].mean(axis=1) > .8]:
                e, f, a, b = P[t[1]] - P[t[0]], P[t[2]] - P[t[0]], UV[t[1]] - UV[t[0]], UV[t[2]] - UV[t[0]]
                det = e[0] * f[1] - e[1] * f[0]
                if abs(det) > 1e-12:
                    suma += (e[0] * b[1] - f[0] * a[1]) / det * abs(det)      # cuánto crece v (hacia abajo de la imagen) al avanzar en +Y
    return suma < 0


def exporta(ids, atlas, avisos):
    """Un GLB por cosa y su ficha. Devuelve {id: ficha}."""
    from familias.cajon import FICHAS
    CARPETA.mkdir(parents=True, exist_ok=True)
    fichas, peso = {}, 0
    def de_cerca(i, tope=1900):                               # lo más lisa que se pueda sin que un cajón lleno (hasta 20 cosas) pase de 25 mil triángulos
        for por in (2.0, 1.6, 1.3):
            ob = lib.construye_fina(i, por, 10 ** 9)
            if ob.tris() <= tope:
                return ob
        return lib.construye(i)
    obras = {i: lib.construye(i) if i in FICHAS else de_cerca(i) for i in ids}
    _copia_impresos(obras.values(), atlas)
    for i, ob in obras.items():
        arr = _traduce_impresos(ob, atlas)
        if i not in FICHAS:
            arr.pop("luz_vela", None)                         # guardadas, las velas van apagadas
        for m in arr:
            if not m.startswith("impreso_") and m not in COMO:
                raise KeyError(f"{i}: el material «{m}» no está en COMO ni en VIDRIO (web/mundo/js/objetos/tesoro.js)")
        lo, hi = ob.caja_de()
        moviles = getattr(ob, "moviles", [])
        nodos = [(i, {m: r for m, a in arr.items() if (r := _recorta(a, [x["tramos"][m] for x in moviles if m in x["tramos"]]))})]
        partes = []
        for k, x in enumerate(moviles):
            p = {m: r for m, (a, n) in x["tramos"].items() if (r := _compacta(*arr[m][:4], arr[m][4][a:a + n]))}
            nodos.append((f"{i}~{k}", p))
            q = dict(n=x["nombre"], p=_web(x["pivote"]))
            if x["ang"] or x["corre"] is None:
                q.update(e=_web(x["eje"]), a=round(x["ang"], 1))
            if x["corre"] is not None:
                q["c"] = _web(x["corre"])
            if x["tarda"]:
                q["t"] = x["tarda"]
            partes.append(q)
        fijo = nodos[0][1]
        if not fijo:                                          # todo se mueve (un abanico): el nodo base no puede ir vacío
            nodos.pop(0)
        peso += lib.escribe_glb(CARPETA / f"{i}.glb", nodos)
        f = dict(FICHAS.get(i) or {})
        reg = lib.OBJETOS[i]
        c = [round(float(v), 4) for v in (*lo, *hi)]
        f = dict(n=f.pop("n", None) or _con_articulo(reg["nombre"], i), t=f.pop("t", ""), c=c, m=ob.tris(), **({"p": partes} if partes else {}), **{k: v for k, v in f.items() if k != "base"})
        if i in FICHAS:
            f["g"] = 180                                      # las de esta familia se modelan como las ve quien abre el cajón; las del catálogo, viendo al frente
        elif i in _FRASES:
            f["n"], f["t"] = _FRASES[i]
            if _se_lee_de_cabeza(arr):
                f["g"] = 180
        if "sale" in f:
            f["sale"] = _web(f["sale"])
        if ob.tris() > TOPE:
            avisos.append(f"{i}: {ob.tris()} triángulos (tope {TOPE} por cosa de cajón)")
        fichas[i] = f
    for r in CARPETA.glob("*.glb"):
        if r.stem not in fichas:
            r.unlink()
    print(f"✓ cajones: {len(fichas)} cosas que se toman, {peso / 1024:.0f} KB en total ({peso / 1024 / max(1, len(fichas)):.1f} KB cada una)")
    return fichas


_FRASES = {}


def _con_articulo(nombre, i):
    from contenido_cajones import DEL_CATALOGO
    if i in DEL_CATALOGO:
        _FRASES[i] = DEL_CATALOGO[i]
        return DEL_CATALOGO[i][0]
    raise KeyError(f"«{i}» es del catálogo y no tiene nombre ni frase en DEL_CATALOGO (contenido_cajones.py)")


# ── El acomodo ──────────────────────────────────────────────────────────────────────────────────────────────────────
VUELTAS = 4                                                   # cada cuarto usa la vuelta (número de cuarto) % 4 de las variantes
CON_DIVISIONES = {"noche", "vino", "botella", "rosa", "nogal", "frio"}      # la ropa y las toallas van sin divisiones entre una y otra
AIRE, LUZ = 0.008, 0.020                                      # lo menos entre dos cosas; lo que se deja libre arriba para que el cajón cierre


def _cosa(txt, v):
    """«reloj:a|b*2@90%80?» en la vuelta v → (id, copias, apiladas, giro, escala, opcional, cuelga)."""

    t = txt.strip("^?"); cola = ""
    if "|" in t:
        if ":" in t.split("|")[0]:                            # reloj:a|b|c@90 → el giro vale para todas
            base, l = t.split(":", 1); m = re.search(r"[*#@%].*$", l); cola = m[0] if m else ""; l = l[:len(l) - len(cola)].split("|"); t = f"{base}_{l[v % len(l)]}"
        else:                                                 # maracas@90|balero → cada una con lo suyo
            l = t.split("|"); t = l[v % len(l)]
    m = re.fullmatch(r"([a-z0-9_:]+)(?:([*#])(\d+))?(?:@(-?\d+))?(?:%(\d+))?", t + cola)
    if not m:
        raise ValueError(f"no se entiende «{txt}» en contenido_cajones.py")
    c = int(m[3] or 1)
    return m[1].replace(":", "_"), c if m[2] == "*" else 1, c if m[2] == "#" else 1, float(m[4] or 0), int(m[5] or 100) / 100, "?" in txt, "^" in txt


def usadas():
    """Todas las cosas que nombra la tabla, en cualquier vuelta."""
    from contenido_cajones import CONTENIDO
    return sorted({_cosa(t, v)[0] for _, r in CONTENIDO.values() for t in r.split() if t not in ("/", "//") for v in range(VUELTAS)})


def _huella(f, rz, e):
    """Lo que ocupa una cosa ya girada, vista desde arriba por quien abre el cajón: ancho, fondo, alto y dónde le queda el centro."""
    c = f["c"]; a = math.radians(rz + (0 if f.get("g") else 180)); s, k = math.sin(a), math.cos(a)
    P = [(x * k - y * s, x * s + y * k) for x in (c[0], c[3]) for y in (c[1], c[4])]; X = [p[0] for p in P]; Y = [p[1] for p in P]
    return (max(X) - min(X)) * e, (max(Y) - min(Y)) * e, (c[5] - c[2]) * e, (max(X) + min(X)) / 2 * e, (max(Y) + min(Y)) / 2 * e, c[2] * e, c[5] * e


def _filas(renglon, v, fichas, W, D, H, quien, avisos, apretar=False):
    """Una charola: filas de fondo a frente. Devuelve [(id, x, y, z, rz, e)] en el marco de quien la mira, las divisiones y lo que alcanza de alto."""
    filas = []
    for r in renglon.split("/"):
        l = []
        for t in r.split():
            i, n, pila, rz, e, op, _ = _cosa(t, v)
            w, d, h, cx, cy, z0, _z = _huella(fichas[i], rz, e)
            paso = max(0.0035, min(h, {"plato_hondo": .012}.get(i, .010))) if pila > 1 else 0
            if h + paso * (pila - 1) > H + 1e-4 or d > D + 1e-4:
                if not op:
                    avisos.append(f"{quien}: no cabe {i} ({w * 100:.0f}×{d * 100:.0f}×{(h + paso * (pila - 1)) * 100:.0f} cm en {W * 100:.0f}×{D * 100:.0f}×{H * 100:.0f})")
                continue
            cols = n if n * w + (n - 1) * AIRE <= W * 0.62 or n * (w + AIRE) <= W and len(r.split()) == 1 else math.ceil(n / 2)
            fil = math.ceil(n / cols)
            if fil * d + (fil - 1) * AIRE > D:
                cols, fil = n, 1
            l.append(dict(i=i, n=n, pila=pila, paso=paso, rz=rz, e=e, op=op, w=cols * w + (cols - 1) * AIRE, d=fil * d + (fil - 1) * AIRE, h=h + paso * (pila - 1), uno=(w, d, cx, cy, z0), cols=cols))
        while l and sum(x["w"] for x in l) + AIRE * (len(l) + 1) > W + 1e-4:
            op = [x for x in l if x["op"]]
            if op:
                l.remove(op[-1]); continue
            avisos.append(f"{quien}: la fila «{r.strip()}» mide {(sum(x['w'] for x in l) + AIRE * (len(l) + 1)) * 100:.0f} cm y hay {W * 100:.0f}")
            l.pop()
        if l:
            filas.append(l)
    if not filas:
        return [], [], 0, 0, D
    fondo = [max(x["d"] for x in l) for l in filas]
    while sum(fondo) + AIRE / 2 * (len(filas) + 1) > D + 1e-4:  # antes de rendirse, fuera lo opcional más hondo
        op = [(x["d"], k, x) for k, l in enumerate(filas) for x in l if x["op"] and len(l) > 1 and x["d"] == fondo[k]]
        if not op:
            break
        _d, k, x = max(op, key=lambda o: o[0]); filas[k].remove(x); fondo[k] = max(y["d"] for y in filas[k])
    if apretar:                                               # con cosas chicas la charola se queda corta: atrás va una tapa de madera, no un hueco
        D = min(D, max(0.20, sum(fondo) + 0.030 * (len(filas) + 1)))
    libre = D - sum(fondo)
    if libre < AIRE / 2 * (len(filas) + 1) - 1e-4:
        avisos.append(f"{quien}: las filas suman {sum(fondo) * 100:.0f} cm de fondo y hay {D * 100:.0f}"); return [], [], 0, 0, D
    a = libre / (2 * len(filas)); y = D / 2; cosas, div, lleno = [], [], 0
    for q, (l, f) in enumerate(zip(filas, fondo)):
        y1 = y; y0 = y - f - 2 * a; yc = (y0 + y1) / 2; s = (W - sum(x["w"] for x in l)) / (2 * len(l)); x0 = -W / 2
        if q:
            div.append([-W / 2, y1, W / 2, y1])
        for k, x in enumerate(l):
            xc = x0 + s + x["w"] / 2; w, d, cx, cy, z0 = x["uno"]
            if k:
                div.append([x0, y0, x0, y1])
            for j in range(x["n"]):
                c, r_ = j % x["cols"], j // x["cols"]; en = min(x["cols"], x["n"] - r_ * x["cols"]); fr = math.ceil(x["n"] / x["cols"])
                px = xc + (c - (en - 1) / 2) * (w + AIRE); py = yc - (r_ - (fr - 1) / 2) * (d + AIRE)
                for p in range(x["pila"]):
                    cosas.append((x["i"], px - cx, py - cy, x["paso"] * p - z0, x["rz"], x["e"]))
            lleno += x["w"] * x["d"]; x0 += 2 * s + x["w"]
        y = y0
    return cosas, div, max(x["h"] for l in filas for x in l), lleno / (W * D), D


def _acomoda(tipo, w, h, fondo, dato, v, fichas, quien, avisos):
    """Un cajón o un gabinete ya acomodado. Medidas en el marco del frente: x a la derecha de quien mira, y hacia el fondo, z desde la orilla de abajo."""
    forro, renglon = dato; q = lambda n: round(n, 4) + 0.0
    if tipo == "c":
        W, D = w - 0.040, min(fondo, 0.60) - 0.040; H = h - LUZ - 0.012
        total = D; cosas, div, alto, lleno, D = _filas(renglon, v, fichas, W, D, H, quien, avisos, True)
        piso = max(0.012, h - LUZ - alto - (0.012 if h > 0.12 else 0.004)); yc = -(0.020 + D / 2)
        if not forro in CON_DIVISIONES:
            div = [d for d in div if d[1] == d[3]]
        sal = dict(f=forro, w=q(W), d=q(D), D=q(total), p=q(piso), h=q(min(0.034, 0.62 * alto)), k=[[q(x) for x in d] for d in div], o=[[i, q(x), q(y - yc), q(z + piso), q(rz + (180 if fichas[i].get("g") is None else 0)), q(e)] for i, x, y, z, rz, e in cosas])
        if lleno < 0.15:
            avisos.append(f"{quien}: se ve vacío ({lleno * 100:.0f} % ocupado)")
        return sal
    W, D = w - 0.036, fondo - 0.060; partes = [p.strip() for p in renglon.split("//")]; tr = []
    for p in partes:
        cuelga = p.startswith("^")
        if cuelga:
            l = [(_cosa(t, v)) for t in p.split()]; m = [_huella(fichas[c[0]], c[3], c[4]) for c in l]; s = (W - sum(x[0] for x in m)) / (2 * len(m)); x0 = -W / 2; cosas = []
            if s < 0.001 or max(x[1] for x in m) > D + 0.06:
                avisos.append(f"{quien}: lo colgado no cabe ({sum(x[0] for x in m) * 100:.0f} de {W * 100:.0f} cm, fondo {max(x[1] for x in m) * 100:.0f} de {D * 100:.0f})")
            for c, x in zip(l, m):
                cosas.append((c[0], x0 + s + x[0] / 2 - x[3], -x[4], -x[6], c[3], c[4])); x0 += 2 * s + x[0]
            tr.append(("^", cosas, max(x[2] for x in m) + 0.05))
        else:
            cosas, _, alto, _l, _d = _filas(p, v, fichas, W, D, 1.2, quien, avisos); tr.append(("", cosas, alto + 0.035))
    libre = h - 0.03 - sum(t[2] for t in tr) - 0.018 * (len(tr) - 1)
    if libre < 0:
        avisos.append(f"{quien}: de alto faltan {-libre * 100:.0f} cm"); libre = 0
    z = h - 0.015; ent, sale, tubo = [], [], None; yc = -(0.030 + D / 2)
    for k, (que, cosas, alto) in enumerate(tr):
        base = z - alto - libre / len(tr)
        if k < len(tr) - 1:
            ent.append(q(base - 0.018))
        else:
            base = 0.012
        if que:
            tubo = q(z - 0.045)
        for i, x, y, zz, rz, e in cosas:
            sale.append([i, q(x), q(y - yc), q((tubo + 0.012 if que else base) + zz), q(rz + (180 if fichas[i].get("g") is None else 0)), q(e)])
        z = base - 0.018
    sal = dict(f=forro, w=q(W), d=q(D), p=0.012, e=ent, o=sale)
    if tubo:
        sal["t"] = tubo
    return sal


def _sitios(modelo, l, cuartos):
    """En qué cuarto está cada mueble: (número, nombre del cuarto, sitios que valen para la tabla)."""
    sal, sueltos = [], {}
    for clave, x, y, z, *_ in l:
        clase = clave.split(".")[0]; k = None; mejor = 9
        for j, c in enumerate(cuartos):
            a = math.radians(c.get("rz", 0)); dx, dy = x - c["x"], y - c["y"]; u, w = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
            if abs(u) < min(mejor, c["an"] + 0.3) and c["y0"] - 0.3 < w < c["y1"] + 0.3 and -0.3 < z - c["z"] < c["alto"]:
                k = (j, c["zona"], [c["zona"], modelo] if modelo.startswith("yate") else [modelo]); mejor = abs(u)
        if k is None:
            villa = modelo.startswith("villa")
            if villa:
                n = "recamara" if z > 3 and not clase.startswith(("tocador", "vanidad")) else "bano" if z > 3 else "asador" if clase == "asador" else "sala" if clase.startswith("consola") else "cocina"
            elif modelo == "horizonte":
                n = clase.split("_")[0] if clase.startswith(("vestidor", "direccion", "bar")) else "bano" if clase.startswith(("tocador", "vanidad")) else "recamara" if z > 8 else "salon"
            else:
                n = modelo
            i = 0
            if not villa and clase in ("consola_entrada", "estacion_meseros"):      # cada consola de pasillo es otro lugar: su vuelta y su propia cuenta
                i = sueltos[clase] = sueltos.get(clase, -1) + 1; n = f"{n} {i}"
            k = (i, n, [n.split()[0], *(["villa"] if villa else []), modelo])
        sal.append(k)
    return sal


def contenido(fichas, avisos):
    """Acomoda todos los cajones de la isla. Devuelve lo que lee el mundo: cajones distintos, juegos por mueble y el cuarto de cada mueble."""
    from contenido_cajones import CONTENIDO
    muebles = json.loads(MUEBLES.read_text()); indice = json.loads((lib.RAIZ / "web/mundo/modelos/indice.json").read_text())
    cajones, juegos, lugares, visto, usados, tris = [], [], {}, {}, set(), []
    ya_juego, ya_cajon = {}, {}

    def dato(clave, n, sitios):
        clase = clave.split(".")[0]
        for s in (*[f"{x}:" for x in sitios], ""):
            for c in (clave, clase):
                k = f"{s}{c} {n}"
                if k in CONTENIDO:
                    usados.add(k); return CONTENIDO[k]
        raise KeyError(f"falta el renglón «{clase} {n}» en contenido_cajones.py ({clave})")

    for modelo, l in muebles["lugares"].items():
        cuartos = indice.get(modelo, {}).get("anclas", {}).get("cuarto", []); sit = _sitios(modelo, l, cuartos); lugares[modelo] = []; de_cuarto = {}
        for (clave, *_), (num, cuarto, sitios) in zip(l, sit):
            m = muebles["muebles"][clave]; k = (clave, tuple(sitios))
            if k not in ya_juego:
                j = []
                for n, (tipo, x0, x1, z0, z1, *_r) in enumerate(m["f"], 1):
                    d = dato(clave, n, sitios); vs = []
                    for v in range(VUELTAS):
                        c = (tipo == "c", round(x1 - x0, 3), round(z1 - z0, 3), m["fondo"], d, tuple(_cosa(t, v) for t in d[1].split() if "/" not in t))
                        if c not in ya_cajon:
                            r = _acomoda(tipo, x1 - x0, z1 - z0, m["fondo"], d, v, fichas, f"{clave} {n}", avisos); t = sum(fichas[o[0]]["m"] for o in r["o"]); tris.append((t, f"{clave} {n} vuelta {v}"))
                            if t > 22000:
                                avisos.append(f"{clave} {n} (vuelta {v}): {t} triángulos; el tope es 22 mil para que el cajón entero quede bajo 25 mil")
                            ya_cajon[c] = len(cajones); cajones.append(r)
                        vs.append(ya_cajon[c])
                    j.append(vs if len(set(vs)) > 1 else vs[0])
                ya_juego[k] = len(juegos); juegos.append(j)
            lugares[modelo].append([num, ya_juego[k]])
            for v in range(VUELTAS):                          # nada repetido en un mismo cuarto
                for n, vs in enumerate(juegos[ya_juego[k]], 1):
                    for i in {o[0] for o in cajones[vs if isinstance(vs, int) else vs[v]]["o"]}:
                        de_cuarto.setdefault((cuarto, v), {}).setdefault(i, []).append(f"{clave} {n}")
        for (cuarto, v), d in de_cuarto.items():
            for i, donde in d.items():
                t = (modelo[:5], re_cuarto(cuarto), i, tuple(sorted(set(donde))))
                if len(donde) > 1 and t not in visto:
                    visto[t] = 1; avisos.append(f"{modelo} · {cuarto} (vuelta {v}): «{i}» se repite en {', '.join(donde)}")
    for k in sorted(set(CONTENIDO) - usados):
        avisos.append(f"el renglón «{k}» no lo usa ningún mueble")
    tris.sort(reverse=True)
    n = sum(len(muebles["muebles"][x[0]]["f"]) for l in muebles["lugares"].values() for x in l)
    print(f"✓ {n} cajones y puertas por modelo → {len(cajones)} acomodos distintos, {len(juegos)} juegos; {sum(len(c['o']) for c in cajones)} cosas puestas. El más pesado: {tris[0][0]} triángulos ({tris[0][1]}); el de en medio: {tris[len(tris) // 2][0]}")
    return dict(cajones=cajones, juegos=juegos, lugares=lugares)


MUEBLE = dict(buro="buró", camarote="buró de camarote", consola="consola", escritorio="escritorio", closet="clóset", minibar="minibar", tocador="tocador del baño", vanidad="tocador de maquillaje", vitrina="vitrina", asador="asador", bar="bar del salón",
              cocina="cocina de la villa", refrigerador="refrigerador", estacion="estación de meseros", direccion="escritorio de dirección", vestidor="isla del vestidor")


def donde():
    """{cosa: «cajones: buró, escritorio»} para el catálogo."""
    from contenido_cajones import CONTENIDO
    sal = {}
    for k, (_, r) in CONTENIDO.items():
        for t in r.split():
            for v in range(VUELTAS) if "/" not in t else ():
                sal.setdefault(_cosa(t, v)[0], []).append(MUEBLE[k.split(":")[-1].split("_")[0].split(".")[0].split()[0]])
    return {i: "cajones: " + ", ".join(dict.fromkeys(l)) for i, l in sal.items()}


def re_cuarto(c):
    return c[0] if c[1:].isdigit() else c


def hazlo(atlas, avisos, modelos=True):
    """Todo: exporta las cosas (si `modelos`), acomoda los cajones y escribe cajones.json."""
    from familias.cajon import ATLAS, FICHAS
    ids = sorted(set(FICHAS) | set(usadas()))
    faltan = [i for i in ids if i not in lib.OBJETOS]
    if faltan:
        raise KeyError(f"contenido_cajones.py pide cosas que no existen: {', '.join(faltan)}")
    fichas = exporta(ids, atlas, avisos) if modelos else json.loads(SALIDA.read_text())["cosas"]
    if (nuevas := [i for i in ids if i not in fichas]):
        raise SystemExit(f"todavía sin modelo: {', '.join(nuevas)}. Corre python3 herramientas/objetos/fabrica_objetos.py --familia cajon")
    if modelos:
        ATLAS.guarda(); SALIDA.write_text(json.dumps(dict(cosas=fichas), ensure_ascii=False))
    d = contenido(fichas, avisos)
    sin = sorted(set(FICHAS) - {o[0] for c in d["cajones"] for o in c["o"]})
    if sin:
        avisos.append(f"cosas que no están en ningún cajón: {', '.join(sin)}")
    SALIDA.write_text(json.dumps(dict(cosas=fichas, **d), ensure_ascii=False, separators=(",", ":")))
    print(f"✓ {SALIDA.relative_to(lib.RAIZ)}: {SALIDA.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    import importlib
    todo = "--modelos" in sys.argv; atlas = {}
    for r in sorted((AQUI / "familias").glob("*.py")):
        if not r.name.startswith("_"):
            m = importlib.import_module(f"familias.{r.stem}")
            if getattr(m, "ATLAS", None) is not None:
                atlas[m.ATLAS.familia] = m.ATLAS
    av = []
    hazlo(atlas, av, todo)
    print("\n".join(f"  ! {a}" for a in av))
    sys.exit(1 if av else 0)
