# RLR · Isla La Encantada — Ricardo López Reyero
# Sombra de contacto pintada en el color de los vértices: el pliegue de una toalla, lo que queda bajo la almohada, el fondo de
# una taza o la axila de una bata reciben menos luz del cuarto. No suma un solo triángulo ni una textura: sólo oscurece (y
# entibia) el color que cada vértice ya traía. Lo usan las familias «habitacion» y «bano» al final de sus archivos; se importa, no se corre.
#   viste("habitacion", …)          a cada objeto de esas familias, cuando se arma
#   derecho(obra)                   (la llama viste) voltea los paños que quedaron viendo hacia adentro
#   veta(obra)                      (la llama viste) la veta de la madera, a lo largo de cada pieza
#   junta(obra, …)                  a un conjunto entero: lo que un objeto le tapa a otro
import functools
import math

import numpy as np

import lib

_RLR = "Ricardo López Reyero"
CLAROS = {"cristal", "vidrio_color", "luz_vela", "luz_pantalla", "follaje", "metal", "liquido", "cera"}       # dejan pasar la luz, la dan o la reflejan: ni tapan ni se manchan
_k = np.arange(26) + 0.5; _z = 1 - _k / 26; _a = _k * math.pi * (1 + 5 ** 0.5)
RUMBOS = np.column_stack([np.cos(_a) * np.sqrt(1 - _z * _z), np.sin(_a) * np.sqrt(1 - _z * _z), _z])           # media esfera pareja alrededor de +Z


def _siembra(P, I, paso):
    """Puntos repartidos sobre los triángulos, a menos de `paso` uno de otro."""
    a, b, c = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]; sal = [P]
    n = np.ceil(np.maximum(np.linalg.norm(b - a, axis=1), np.maximum(np.linalg.norm(c - a, axis=1), np.linalg.norm(c - b, axis=1))) / paso).astype(int)
    for k in np.unique(n[n > 1]):
        m = n == k; i, j = np.array([(i, j) for i in range(k + 1) for j in range(k + 1 - i)]).T / k
        sal.append((a[m, None] * (1 - i - j)[None, :, None] + b[m, None] * i[None, :, None] + c[m, None] * j[None, :, None]).reshape(-1, 3))
    return np.vstack(sal)


def tapado(arr, celdas=72, alcance=0.45, piso=None, quien=None, crudo=False):
    """Cuánto cielo le tapan a cada vértice (0 = nada, 1 = todo), material por material. Se mira en una rejilla de cubitos.
    `quien` = {material: de qué objeto es cada triángulo}: entonces sólo cuenta lo que tapan los DEMÁS objetos."""
    solidos = [(P, I, quien[m] if quien else np.ones(len(I), int)) for m, (P, _, _, _, I) in arr.items() if m not in CLAROS and len(I)]
    if not solidos:
        return {}
    T = np.vstack([P for P, _, _ in solidos]); lo, hi = T.min(0), T.max(0); lado = float((hi - lo).max()); q = max(lado / celdas, 0.0007); q = q if quien else min(q, 0.0055)
    lo = lo - 2 * q; dim = np.ceil((hi - lo) / q).astype(int) + 3; lleno = np.zeros(dim, int)
    for P, I, Q in solidos:
        for k in np.unique(Q):
            i = I[Q == k]; u, i = np.unique(i, return_inverse=True); S = ((_siembra(P[u], i.reshape(-1, 3), q * 0.9) - lo) / q).astype(int); lleno[S[:, 0], S[:, 1], S[:, 2]] = k
    pasos = np.geomspace(2.2 * q, max(alcance * lado, 7 * q) * 0.7, 9); sal = {}

    plano, orilla = lleno.ravel(), (dim - 1).astype(np.float32)    # la orilla de la rejilla siempre está vacía

    def mide(P, N, mio):
        up = np.where(np.abs(N[:, 2:3]) < 0.9, [[0, 0, 1.0]], [[1.0, 0, 0]]); tx = np.cross(up, N); tx /= np.maximum(np.linalg.norm(tx, axis=1, keepdims=True), 1e-9); ty = np.cross(N, tx)
        libre, cae = 0.0, np.zeros(len(P), np.float32); B = ((P + N * q * 0.9 - lo) / q).astype(np.float32); tx, ty, nn = (a.astype(np.float32) for a in (tx, ty, N)); bajo = -1e9 if piso is None else (piso - lo[2]) / q
        for r in RUMBOS[::3] if crudo else RUMBOS[::2] if len(P) > 3000 else RUMBOS:
            D = tx * r[0] + ty * r[1] + nn * r[2]; choca = np.zeros(len(P), np.float32); vivo = np.arange(len(P))
            for k, s in enumerate(pasos / q):
                X = B[vivo] + D[vivo] * np.float32(s); J = np.clip(X, 0, orilla).astype(np.int32); v = plano[(J[:, 0] * dim[1] + J[:, 1]) * dim[2] + J[:, 2]]
                suelo = X[:, 2] < bajo; g = ((v != 0) & (v != mio[vivo])) | suelo
                if g.any():                                        # lo de cerca tapa más que lo de lejos; la mesa, menos: rebota luz
                    choca[vivo[g]] = (1 - 0.75 * k / len(pasos)) * np.where(suelo[g], 0.55, 1.0); vivo = vivo[~g]
            libre += r[2]; cae += r[2] * choca
        return cae / libre

    for m, (P, N, _, _, I) in arr.items():
        if m in CLAROS or not lib.es_vc(m) or not len(I):
            continue
        de = quien[m] if quien else np.full(len(I), -1); mio = np.full(len(P), -1); mio[I.ravel()] = np.repeat(de, 3); t = mide(P, N, mio); n = N[I].sum(1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); tc = mide(P[I].mean(1), n, de)
        if crudo:
            sal[m] = t; continue
        area = np.linalg.norm(np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]), axis=1); ac, w = np.zeros(len(P)), np.full(len(P), 1e-15)
        for k in range(3):                                         # una cara grande con las esquinas metidas en un rincón no es oscura toda: manda lo que se ve en medio
            np.add.at(ac, I[:, k], area * tc); np.add.at(w, I[:, k], area)
        ac /= w; sal[m] = np.where(t > ac, ac + 0.35 * (t - ac), t)
    return sal


def pinta(obra, fuerza=0.56, tope=0.48, piso=None, **como):
    """Oscurece los colores de la obra ya armada según lo tapado. El tono de la sombra es tibio, como la luz que rebota en un cuarto claro."""
    arr = obra.arreglos()
    for m, t in tapado(arr, piso=piso, **como).items():
        t = np.clip((t - 0.10) / 0.80, 0, 1) ** 1.15 * fuerza; t = np.minimum(t, tope)[:, None]; i = 0
        for k, C in enumerate(obra.partes[m]["C"]):
            u = t[i:i + len(C)]; i += len(C)
            if C.shape[1] == 3:
                obra.partes[m]["C"][k] = C * (1 - u * np.array([0.90, 1.0, 1.10]))
    return obra


def veta(obra):
    """La veta corre a lo largo de cada pieza de madera (pata, barrote, tabla, mango), y cada tabla trae su propio pedazo de árbol: otro tramo y un pelo más clara o más oscura."""
    p = obra.partes.get("madera_obj")
    for k, P in enumerate(p["P"] if p else ()):
        Q = P - P.mean(0); a = np.linalg.eigh(Q.T @ Q)[1][:, 2]; otro = np.eye(3)[np.argmin(np.abs(a))]; b = np.cross(a, otro); b /= np.linalg.norm(b); c = np.cross(a, b); N = p["N"][k]
        corre = (k * 0.6180339887) % 1
        p["UV"][k] = np.column_stack([P @ a + corre * 1.7, np.where(np.abs(N @ b) > np.abs(N @ c), P @ c, P @ b) + corre * 0.9])
        if p["C"][k].shape[1] == 3:
            p["C"][k] = np.clip(p["C"][k] * (1 + 0.07 * (corre - 0.5)), 0, 1)


DOS_CARAS = {"mate", "papel", "satinado", "brillo", "comida", "cuero", "mimbre", "textil", "lino_cama", "rizo", "loza", "piedra_obj"}


def derecho(obra):
    """Un paño visto por el revés se hace sombra solo y sale gris: si la cara de adelante queda más tapada que la de atrás, se voltea."""
    arr = {m: a for m, a in obra.arreglos().items()}; f = tapado(arr, crudo=True); b = tapado({m: (P, -N, U, C, I) for m, (P, N, U, C, I) in arr.items()}, crudo=True); n = 0
    for m in DOS_CARAS & set(f):
        p = obra.partes[m]; i0 = 0
        for k, (P, I) in enumerate(zip(p["P"], p["I"])):
            J = I - i0; ar = np.linalg.norm(np.cross(P[J[:, 1]] - P[J[:, 0]], P[J[:, 2]] - P[J[:, 0]]), axis=1); d = f[m][i0:i0 + len(P)] - b[m][i0:i0 + len(P)]; i0 += len(P)
            if (ar * d[J].mean(1)).sum() > 0.10 * ar.sum():
                p["N"][k] = -p["N"][k]; p["I"][k] = I[:, [0, 2, 1]]; n += 1
    return n


def viste(*familias, **como):
    """Deja cada objeto de esas familias con su sombra puesta. Lo que descansa (base en z = 0) recibe también la del mueble donde está."""
    for id_, reg in lib.OBJETOS.items():
        if reg["familia"] not in familias or reg["vivo"] or getattr(reg["f"], "_sombra", False):
            continue

        def f(o, dibuja=reg["f"]):
            dibuja(o)
            if o.partes:
                derecho(o); veta(o); lo, _ = o.caja_de(); pinta(o, piso=-0.0005 if -0.004 < lo[2] < 0.004 else None, **como)
        f._sombra = True; functools.update_wrapper(f, reg["f"]); reg["f"] = f


def junta(**como):
    """Decorador de conjuntos: después de acomodar, lo que unos objetos les tapan a otros."""
    def deco(f):
        @functools.wraps(f)
        def g(c, var):
            f(c, var); quien = {m: np.zeros(sum(len(i) for i in p["I"]), int) for m, p in c.partes.items()}
            for k, (_, _, tramos) in reversed(list(enumerate(c.puestos, 1))):      # al revés: el objeto entero manda sobre lo que trae adentro
                for m, (i0, n) in tramos.items():
                    quien[m][i0:i0 + n] = k
            pinta(c, quien=quien, **como)
        return g
    return deco
