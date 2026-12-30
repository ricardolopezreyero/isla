# RLR · Isla La Encantada — Ricardo López Reyero
# El curador: recorre cada edificio con rayos, encuentra los paños de muro libres (bajo techo, sin vidrio, puerta, mueble,
# lámpara ni espejo enfrente), y propone cuántas obras, de qué tamaño y a qué altura → web/mundo/datos/arte.json.
#   python herramientas/arte/muros.py [modelo…]     (numpy, embreex, opencv).  Volver a correrlo cuando cambie un modelo.
import json
import math
import pathlib
import struct
import sys
import time
import zlib
import numpy as np
try:                                                                             # sólo para buscar muros; quien nada más lee modelos (mundo.py) no los necesita
    import cv2
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
except ModuleNotFoundError as falta:
    cv2 = rs = TriangleMesh = None; FALTA = falta.name
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "estudio"))
import alturas as relieve  # noqa: E402
import glb as modelos  # noqa: E402
import reparto  # noqa: E402

_RLR = "Ricardo López Reyero"
WEB = pathlib.Path(__file__).resolve().parents[2] / "web/mundo"
MOD = WEB / "modelos"
PI = math.pi
C = 0.05                                                                         # celda de muestreo sobre el muro (m)
MURO = {"estuco", "estuco_arena", "piedra_muro", "travertino", "interior", "lambrin", "piedra_oscura", "nogal", "madera_oscura", "teca", "madera_clara", "caliza", "marmol", "zellige_crudo", "piedra_volcanica", "plafon", "duela", "blanco_laca", "microcemento", "muro_lino", "seda_muro"}
FALSO = {"sombra_suave", "luz_indirecta", "luz_foco", "velo", "gasa"}            # no tapan
VIEJO = {"arte_mar", "arte_palma", "arte_sol"}                                   # los cuadros repetidos de antes: su lugar se aprovecha
TOPE = dict(villa=26, villa_b=26, villa_c=26, suite=22, lobby=54, restaurante=64, horizonte=170, spa=64, cabina_spa=3, tienda=8, club_nautico=34, club_playa=8, ala=230, casa=8)
PEDESTALES = dict(villa=2, villa_b=2, villa_c=2, suite=2, lobby=8, restaurante=6, horizonte=16, spa=8, club_nautico=4, ala=4, tienda=1)
EDIF = ["villa", "villa_b", "villa_c", "ala", "suite", "lobby", "restaurante", "horizonte", "spa", "cabina_spa", "tienda", "club_nautico", "club_playa", "casa"]
ASPECTOS = (2.2, 1.6, 1.33, 1.0, 0.75, 0.6)
_glb = {}


def glb(ruta):
    """[(material, vértices N×3 en marco del modelo: x derecha, y frente, z arriba; triángulos M×3)]"""
    if ruta in _glb: return _glb[ruta]
    j, d = modelos.abre(ruta); lee = lambda k: modelos.lee(j, d, k); sal = []
    for nd in j["nodes"]:
        if "mesh" not in nd or "__choque" in nd.get("name", ""): continue
        for p in j["meshes"][nd["mesh"]]["primitives"]:
            v = lee(p["attributes"]["POSITION"]).astype(np.float32) * np.float32(nd.get("scale", (1, 1, 1))) + np.float32(nd.get("translation", (0, 0, 0))); f = lee(p["indices"]).reshape(-1, 3).astype(np.int32); m = j["materials"][p["material"]]["name"] if "material" in p else ""
            sal.append((m, np.stack([v[:, 0], -v[:, 2], v[:, 1]], -1), f))
    _glb[ruta] = sal; return sal


def pon(partes, x, y, z, rz, esc=1.0):
    a = math.radians(rz or 0); c, s = math.cos(a), math.sin(a); M = np.float32([[c, s, 0], [-s, c, 0], [0, 0, 1]]) * esc
    return [(m, v @ M + np.float32([x, y, z]), f) for m, v, f in partes]


def escena(nombre, idx, objs):
    an = idx[nombre].get("anclas", {}); P = list(glb(MOD / f"{nombre}.glb"))
    for a in an.get("modulo", []): P += pon(glb(MOD / f"{a['modelo']}.glb"), a["x"], a["y"], a["z"], a.get("rz"))
    for k, a in enumerate(an.get("conjunto", [])):
        i = objs.get(a["id"])
        if not i: continue
        r = MOD / "objetos" / f"{a['id']}.{a['var'] if a.get('var') in i['variantes'] else i['variantes'][0]}.glb"
        if r.exists(): P += [("obj:" + a["id"], v, f) for _, v, f in pon(glb(r), a["x"], a["y"], a["z"], a.get("rz"), a.get("esc", 1) or 1)]
    return P


def curador(nombre, idx, objs):
    armarios = [(a["x"], a["y"]) for a in idx[nombre].get("anclas", {}).get("conjunto", []) if a["id"].startswith("servicio_armario")]
    P = escena(nombre, idx, objs); quien, V, F, n = [], [], [], 0; nombres = []
    for m, v, f in P:
        if m in FALSO or m in VIEJO or "agua" in m: continue
        nombres.append(m); quien.append(np.full(len(f), len(nombres) - 1)); V.append(v); F.append(f + n); n += len(v)
    V, F, quien = np.concatenate(V), np.concatenate(F), np.concatenate(quien); sc = rs.EmbreeScene(); TriangleMesh(sc, V.astype(np.float32), F.astype(np.int32))
    def rayo(o, d, L=60.0):
        r = sc.run(o.astype(np.float32), np.broadcast_to(np.float32(d), o.shape).copy(), dists=np.full(len(o), L, np.float32), query="INTERSECT", output=1); return np.where(r["primID"] >= 0, r["tfar"], L), r["primID"]
    tri = V[F]; N = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); ar = np.linalg.norm(N, axis=1) + 1e-12; N = N / ar[:, None]; es = np.array([m in MURO for m in nombres])[quien] & (np.abs(N[:, 2]) < 0.04) & (ar > 0.02)
    ang = np.round(np.degrees(np.arctan2(N[:, 1], N[:, 0])) * 2).astype(int) % 720; n2 = np.stack([np.cos(np.radians(ang / 2)), np.sin(np.radians(ang / 2))], -1); off = np.einsum("ij,ij->i", n2, tri.mean(1)[:, :2]); cl = ang.astype(np.int64) * 100000 + np.round(off / 0.03).astype(int) + 50000
    paredes, cand = [], []; r = np.random.default_rng(zlib.crc32(nombre.encode()))
    for q in np.unique(cl[es]):
        s = es & (cl == q)
        if ar[s].sum() / 2 < 0.35: continue
        a = math.radians((q // 100000) / 2); nn = np.float32([math.cos(a), math.sin(a), 0]); u = np.float32([-math.sin(a), math.cos(a), 0]); T = tri[s]; o0 = float((T[..., :2] @ nn[:2]).mean()); U, Z = T @ u, T[..., 2]; u0, z0 = U.min(), Z.min(); W, H = int((U.max() - u0) / C) + 2, int((Z.max() - z0) / C) + 2
        if W < 9 or H < 9 or W * H > 4e6: continue
        im = np.zeros((H, W), np.uint8); pts = np.round(np.stack([(U - u0) / C, (Z - z0) / C], -1) * 16).astype(np.int32)
        for t in pts: cv2.fillConvexPoly(im, t, 1, shift=4)
        iz, iu = np.nonzero(im)
        o = nn * o0 + u * (u0 + iu[:, None] * C) + np.float32([0, 0, 1]) * (z0 + iz[:, None] * C)
        if len(o) == 0: continue
        fr, _ = rayo(o + nn * 0.012, nn); ok = fr > 1.05                          # aire enfrente
        dt, pr = rayo(o - nn * 0.0 + nn * 0.05, -nn, 0.3); ok &= (dt < 0.075)     # el muro está ahí mismo (sin hueco ni otra cosa encima)
        p = o + nn * 0.45; te, _ = rayo(p, (0, 0, 1)); ok &= te < 7.5                                  # bajo techo
        q2 = o + nn * 0.85 + np.float32([0, 0, 0.02]); alto, _ = rayo(q2, (0, 0, -1)); ok &= (alto > 0.02) & (alto < 7) & (o[:, 2] - alto > -0.35)     # altura sobre lo que hay a 85 cm del muro
        for x, y in armarios: ok &= np.hypot(o[:, 0] - x, o[:, 1] - y) > 1.75                         # el respaldo de un armario del servicio no es muro
        k = np.nonzero(ok)[0]
        if len(k) < 60: continue
        # ¿Es adentro? En 7 rumbos hacia el cuarto casi todo debe topar con algo antes de 16 m (en un pórtico o terraza no)
        m = k[r.integers(len(k), size=min(90, len(k)))]; cub = np.zeros(len(m))
        for g in np.linspace(-78, 78, 7): g = math.radians(g); cub += rayo(p[m], nn * math.cos(g) + u * math.sin(g))[0] < 16
        if (cub / 7).mean() < 0.62: continue
        lib = np.zeros((H, W), np.uint8); lib[iz[ok], iu[ok]] = 1; piso = np.full((H, W), np.nan, np.float32); piso[iz, iu] = o[:, 2] - alto
        lib = cv2.morphologyEx(lib, cv2.MORPH_CLOSE, np.ones((2, 2), np.uint8)); paredes.append((lib, piso, (nn, u, o0, u0, z0)))
        w = np.nonzero(ok & (np.abs(alto - 1.3) < C * 0.6))[0]                                        # candidatos a pedestal: medio metro delante del muro
        for c in w[::4]: cand.append((len(paredes) - 1, iu[c], o[c] + nn * 0.52 - np.float32([0, 0, 1]) * alto[c], nn))
    an = idx[nombre].get("anclas", {}); pu = np.array([[a["x"], a["y"], a["z"]] for a in an.get("conjunto", []) if a["id"].startswith(("puerta", "placa"))] or [[1e6, 0, 0]]); ped = []
    if cand and PEDESTALES.get(nombre):
        pos = np.array([c[2] for c in cand]); bien = np.ones(len(cand), bool)
        for g in np.linspace(0, 2 * PI, 10, endpoint=False):                                         # el piso está libre en todo el ruedo
            d, _ = rayo(pos + np.float32([math.cos(g) * 0.34, math.sin(g) * 0.34, 2.2]), (0, 0, -1)); bien &= np.abs(d - 2.2) < 0.03
        for h in (0.35, 1.1):                                                                         # y queda paso alrededor
            for g in np.linspace(0, 2 * PI, 16, endpoint=False):
                v = np.float32([math.cos(g), math.sin(g), 0]); d, _ = rayo(pos + np.float32([0, 0, h]), v); fr = np.array([c[3] @ v for c in cand]); bien &= d > np.where(fr > 0.6, 1.9, np.where(fr > -0.2, 0.75, 0.36))
        for i in r.permutation(np.nonzero(bien)[0]):
            if len(ped) >= PEDESTALES[nombre]: break
            q = pos[i]
            if np.linalg.norm(pu - q, axis=1).min() < 1.3 or any(np.linalg.norm(q - z[0]) < (3.2 if nombre != "ala" else 9) for z in ped): continue
            ped.append((q, cand[i])); w = cand[i][1]; paredes[cand[i][0]][0][:, max(0, w - 11):w + 12] = 0
    grupos = []
    for k, (lib, piso, marco) in enumerate(paredes):
        s = acomoda_sala(lib, piso, nombre, marco, r); porg = {}
        for x in s: porg.setdefault(x[6] % 1000 if x[6] < 100 else x[6] if x[6] < 200 else 200, []).append(x)
        grupos += [np.array(v) for v in porg.values() if not any(en_puerta(an, x) for x in v)]
    # De más grande a más chico, con aire entre grupos y un tope por edificio (y de 3 grupos por cuarto en el hotel)
    grupos.sort(key=lambda g: -(g[:, 4] * g[:, 5] ** 2).sum() * (0.6 + 0.8 * r.random())); van, n, por = [], 0, {}
    for g in grupos:
        c = g[:, :3].mean(0); an2 = np.ptp(g[:, :2], axis=0).max() / 2 + (g[:, 4] * g[:, 5]).max() / 2; cu = cuarto(an.get("cuarto"), c) if nombre == "ala" else -1
        if n + len(g) > TOPE.get(nombre, 20) or (cu >= 0 and por.get(cu, 0) >= 3) or any(abs(((v[0][3] - g[0][3] + 180) % 360) - 180) < 20 and np.linalg.norm(vc - c) < an2 + va + 0.8 for v, vc, va in van): continue
        van.append((g, c, an2)); n += len(g); por[cu] = por.get(cu, 0) + 1
    sal = []
    for i, (g, _, _) in enumerate(van): sal += [[*map(float, x[:6]), i] for x in g]
    return sal, [[round(float(q[0]), 3), round(float(q[1]), 3), round(float(q[2]), 3), round(math.degrees(math.atan2(-c[3][0], c[3][1])), 1)] for q, c in ped]


def en_puerta(an, q):
    """¿El punto q (x, y, z) cae sobre la hoja abierta de una puerta? En una puerta no se cuelga nada."""
    c = an.get("conjunto", []); bis = [a for a in c if a["id"] == "puerta_bisagra"]
    for h in (a for a in c if a["id"] == "puerta_chapa"):
        if abs(q[2] - h["z"]) > 4: continue
        b = min(bis, key=lambda a: math.hypot(a["x"] - h["x"], a["y"] - h["y"]) + 9 * (abs((a["rz"] - h["rz"] + 180) % 360 - 180) > 1) + abs(a["z"] - h["z"]) * 0.01)
        dx, dy = b["x"] - h["x"], b["y"] - h["y"]; L2 = dx * dx + dy * dy; t = max(0.0, min(1.0, ((q[0] - h["x"]) * dx + (q[1] - h["y"]) * dy) / L2))
        if math.hypot(q[0] - h["x"] - t * dx, q[1] - h["y"] - t * dy) < 0.22: return True
    return False


def cuarto(cs, p):
    for i, q in enumerate(cs or []):
        a = math.radians(q.get("rz") or 0); dx, dy = p[0] - q["x"], p[1] - q["y"]; x, y = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
        if abs(x) < q["an"] and q["y0"] < y < q["y1"] and -0.3 < p[2] - q["z"] < q["alto"]: return i
    return -1


def rect_max(lib):
    """Mayor rectángulo de unos (histograma): (área, y0, x0, y1, x1)."""
    H, W = lib.shape; h = np.zeros(W + 1, int); best = (0, 0, 0, 0, 0)
    for y in range(H):
        h[:W] = np.where(lib[y], h[:W] + 1, 0); pila = []
        for x in range(W + 1):
            x0 = x
            while pila and pila[-1][1] >= h[x]:
                x0, k = pila.pop()
                if k * (x - x0) > best[0]: best = (k * (x - x0), y - k + 1, x0, y + 1, x)
            pila.append((x0, h[x]))
    return best


def acomoda_sala(lib, piso, nombre, marco, r):
    nn, u, o0, u0, z0 = marco; sal = []; lib = lib.copy(); H, W = lib.shape
    for _ in range(14):
        # La franja que se mira: de 0.75 a 3.6 m sobre el piso de ese tramo
        z = z0 + np.arange(H)[:, None] * C - piso; fran = (lib > 0) & (z > 0.75) & (z < 4.2)
        a, y0, x0, y1, x1 = rect_max(fran); w, h = (x1 - x0) * C, (y1 - y0) * C
        if w < 0.42 or h < 0.42 or a * C * C < 0.24: break
        lib[max(0, y0 - 8):y1 + 8, max(0, x0 - 4):x1 + 4] = 0
        f = float(np.nanmedian(piso[y0:y1, x0:x1])); zb, zt = z0 + y0 * C - f, z0 + y1 * C - f; cu = u0 + (x0 + x1) / 2 * C - C / 2; 
        if zb > 2.1: continue                                                                      # arriba de un clóset o de un espejo no se cuelga nada
        mg = 0.13 if w < 1.1 else 0.34; aw, ah = w - 2 * mg, h - 0.16
        if aw < 0.28 or ah < 0.3: continue
        ce = lambda hh, b=zb, t=zt: min(max(1.56, b + 0.08 + hh / 2), t - 0.08 - hh / 2)       # el centro a la altura de los ojos, si cabe
        def pone(uu, zc, aa, hh, g): sal.append(dict(u=uu, z=zc + f, a=aa, h=hh, g=g))
        q = r.random(); ah = min(ah, 2.6); g = len(sal) + 1
        if aw > 9 and ah > 0.9:                                                                     # muro largo: galería con ritmo
            paso = 2.7 if ah < 1.5 else 3.4; k = int(aw / paso)
            for i in range(k):
                aa = ASPECTOS[[1, 4, 3, 2, 4, 1][i % 6]]; hh = min(ah, (1.15, 1.4, 1.1, 1.25, 1.55, 1.3)[i % 6], paso * 0.74 / aa); pone(cu + (i - (k - 1) / 2) * aw / k, ce(hh), aa, hh, 100 + i)
        elif aw > 3.4 and ah > 1.15:
            if q < 0.34: hh = min(ah, 1.9, aw * 0.80 / 2.2); pone(cu, ce(hh), 2.2, hh, g)              # una sola, enorme
            elif q < 0.60: hh = min(ah, 1.7, aw * 0.84 / 3 / 0.75 * 0.94); [pone(cu + i * (hh * 0.75 + 0.16), ce(hh), 0.75, hh, g) for i in (-1, 0, 1)]
            elif q < 0.80 and ah > 1.5: hh = min((ah - 0.14) / 2, 0.92, aw * 0.8 / 4); zc = ce(2 * hh + 0.14); [pone(cu + (i - 1.5) * (hh + 0.14), zc + (j - 0.5) * (hh + 0.14), 1.0, hh, g) for i in range(4) for j in range(2)]
            else:                                                                                    # salón: grande al centro y chicas alrededor
                H2 = min(ah, 1.75, aw * 0.3 / 0.75); zc = ce(H2); pone(cu, zc, 0.75, H2, g); m = (H2 - 0.14) / 2
                for s in (-1, 1): c1 = cu + s * (H2 * 0.375 + 0.16 + m * 0.5); pone(c1, zc + (m + 0.14) / 2, 1.0, m, 200 + s); pone(c1, zc - (m + 0.14) / 2, 1.0, m, 210 + s); c2 = c1 + s * (m * 0.5 + 0.16 + m * 0.665); (abs(c2 - cu) + m * 0.665 < aw / 2) and pone(c2, zc, 1.33, m, 220 + s)
        elif aw > 1.7 and ah > 0.62:
            if q < 0.55: aa = 1.6 if aw / ah > 1.45 else 1.33; hh = min(ah, 1.35, aw * 0.86 / aa); pone(cu, ce(hh), aa, hh, g)
            elif q < 0.85 or ah < 1.0: aa = 1.0 if ah < 1.0 else 0.75; hh = min(ah, 1.25, (aw * 0.86 - 0.14) / 2 / aa); [pone(cu + s * (hh * aa / 2 + 0.07), ce(hh), aa, hh, g) for s in (-1, 1)]
            else: hh = min((ah - 0.12) / 2, 0.62, (aw * 0.86 - 0.24) / 3); zc = ce(2 * hh + 0.12); [pone(cu + i * (hh + 0.12), zc + (j - 0.5) * (hh + 0.12), 1.0, hh, g) for i in (-1, 0, 1) for j in range(2)]
        else:
            k = aw / ah; aa = 1.33 if k > 1.5 else 1.0 if k > 1.0 else 0.75 if k > 0.45 else 0.6; hh = min(ah, 1.05, aw / aa)
            if k < 0.55 and ah > 1.35 and aw < 0.8: hh = min(aw, 0.55); zc = ce(2 * hh + 0.12); [pone(cu, zc + (j - 0.5) * (hh + 0.12), 1.0, hh, g) for j in range(2)]
            elif hh >= 0.3: pone(cu, ce(hh), aa, hh, g)
    fin = []
    for s in sal:
        if s["h"] < 0.28: continue
        p = nn * o0 + u * s["u"]; fin.append([round(float(p[0]), 3), round(float(p[1]), 3), round(float(s["z"]), 3), round(math.degrees(math.atan2(-nn[0], nn[1])), 1), float(s["a"]), round(float(s["h"]), 2), int(s["g"])])
    return fin


def altura(plano):
    """alt(e, n): la altura del terreno que usa el mundo."""
    m = plano["meta"]; k = m["k"]; A = relieve.lee().astype(np.float32).reshape(k, k) / 65535 * m["hrango"] + m["hmin"]
    def alt(e, n): x, y = (e + m["media"]) / m["paso"], (n + m["media"]) / m["paso"]; i, j = int(y), int(x); a, b = y - i, x - j; return float((A[i, j] * (1 - b) + A[i, j + 1] * b) * (1 - a) + (A[i + 1, j] * (1 - b) + A[i + 1, j + 1] * b) * a)
    return alt


def jardin(plano):
    """Los sitios al aire libre: junto a las calles y andadores, mirando al paso, lejos de casas, cruces, playa y pendientes."""
    alt = altura(plano); idx = json.loads((MOD / "indice.json").read_text())
    vias = [(np.array(c["pts"], float), c["ancho"], c["nombre"]) for c in plano["caminos"]]; dens = [(np.concatenate([np.linspace(a, b, 12, endpoint=False) for a, b in zip(p[:-1], p[1:])]), w) for p, w, _ in vias]
    def libre(q, r):
        for p, w in dens:
            if np.hypot(*(p - q).T).min() < w / 2 + r: return False
        for x in plano["piezas"]:
            if x["tipo"] == "pista" and abs(q[0] - x["e"]) < 160: return False
            c = idx.get("villa" if x["tipo"] == "villa" else x["tipo"], {}).get("caja")
            if not c or x["tipo"] == "pista": continue
            a = math.radians(x["mira"]); de, dn = q[0] - x["e"], q[1] - x["n"]; u, v = de * math.cos(a) - dn * math.sin(a), de * math.sin(a) + dn * math.cos(a)
            if c[0] - r - 1 < u < c[3] + r + 1 and c[1] - r - 1 < v < c[4] + r + 1: return False
        return True
    cada = {"Llegada al lobby": 26, "Eje del lobby a la alberca": 24, "Paseo del hotel": 62, "Calle de las alas": 70, "Paseo del spa": 75, "Paseo de la marina": 60, "Al restaurante": 80, "A Villa Horizonte": 90, "Camino norte": 170, "Enlace este": 140, "Calzada del aeropuerto": 110}; sal = []
    for p, w, nom in vias:
        L = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; d = cada.get(nom, 78); s = d * 0.45; lado = 1
        while s < L[-1] - 6:
            for corre in (0, 6, -6, 12, -12):
                t = np.clip(s + corre, 0, L[-1]); q = np.array([np.interp(t, L, p[:, 0]), np.interp(t, L, p[:, 1])]); q1 = np.array([np.interp(min(t + 1, L[-1]), L, p[:, 0]), np.interp(min(t + 1, L[-1]), L, p[:, 1])]); q0 = np.array([np.interp(max(t - 1, 0), L, p[:, 0]), np.interp(max(t - 1, 0), L, p[:, 1])]); v = (q1 - q0) / (np.linalg.norm(q1 - q0) + 1e-9); nr = np.array([v[1], -v[0]]); puesto = False
                for ld in (lado, -lado):
                    c = q + nr * ld * (w / 2 + 3.6); hs = [alt(c[0] + a, c[1] + b) for a, b in ((0, 0), (1.6, 0), (-1.6, 0), (0, 1.6), (0, -1.6))]
                    if min(hs) < 2.6 or max(hs) - min(hs) > 0.75 or not libre(c, 2.4) or any(math.hypot(c[0] - x[0], c[1] - x[1]) < 20 for x in sal): continue
                    sal.append([round(c[0], 2), round(c[1], 2), round(min(hs), 2), round(math.degrees(math.atan2(*(q - c))), 1), nom]); lado = -lado; puesto = True; break
                if puesto: break
            s += d
    return sal


def acomoda(d, plano):
    """Busca los sitios de jardín y le pide a reparto.py que diga qué escultura va en cada sitio (la que ya estaba, si sigue estando cerca)."""
    viejo = d.get("jardin", []); d["jardin"] = [[*j, *(min((v for v in viejo if len(v) > 5 and math.dist(v[:2], j[:2]) < 9), key=lambda v: math.dist(v[:2], j[:2]), default=[None] * 6)[5:])] for j in jardin(plano)]; reparto.guarda(reparto.reparte(d, plano, altura(plano)))


def solo_jardin():
    """Después de mover algo en el plano: recoloca las esculturas de caminos y jardines (los cuadros van dentro de cada edificio)."""
    ruta = WEB / "datos/arte.json"; d = json.loads(ruta.read_text()); acomoda(d, json.loads((WEB / "datos/plano.json").read_text()))


if __name__ == "__main__":
    idx = json.loads((MOD / "indice.json").read_text()); objs = json.loads((MOD / "objetos/indice.json").read_text())["conjuntos"]; ruta = WEB / "datos/arte.json"; d = json.loads(ruta.read_text()) if ruta.exists() else {}; d = {"cuadros": d.get("cuadros", {}), "pedestales": d.get("pedestales", {}), "jardin": d.get("jardin", []), "esculturas": d.get("esculturas", {})}; plano = json.loads((WEB / "datos/plano.json").read_text())
    if rs is None: sys.exit(f"Falta {FALTA}: pip install embreex opencv-python-headless")
    pide = [a for a in sys.argv[1:] if not a.startswith("-")] or [e for e in EDIF if e in idx]; cuantas = {}
    for p in plano["piezas"]: k = p["tipo"] if p["tipo"] != "villa" else ("villa", "villa_b", "villa_c")[p.get("variante", 0)]; cuantas[k] = cuantas.get(k, 0) + 1
    for m in pide: t = time.time(); s, pe = curador(m, idx, objs); d["cuadros"][m] = s; d["pedestales"][m] = pe; print(f"{m:14s} {len(s):4d} obras + {len(pe)} pedestales × {cuantas.get(m, 0)}  alto medio {np.mean([x[5] for x in s]) if s else 0:.2f}  {time.time() - t:.1f}s", flush=True)
    acomoda(d, plano); print("jardín:", len(d["jardin"]), "· total colgadas:", sum(len(v) * cuantas.get(k, 0) for k, v in d["cuadros"].items()), "· pedestales:", sum(len(v) * cuantas.get(k, 0) for k, v in d["pedestales"].items()))
