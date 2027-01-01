# RLR · Isla La Encantada — Ricardo López Reyero
# El relieve: lomas, vaguadas, barrancas, repisas, coladas de lava, dunas y el fondo del mar, encima de la forma general de geo.py.
# Va en dos partes:
#   natural()   la isla y el mar como si no hubiera nada construido, con agua y derrumbes que los tallan. Tarda ~30 s la primera vez y se guarda
#               en herramientas/.cache mientras no cambien este archivo ni geo.py. Siempre sale igual: no hay azar de verdad, todo es ruido fijo.
#   aplica()    lo pone en el terreno respetando lo construido: bajo cada pieza queda EXACTO como estaba y el suelo le llega con un talud irregular;
#               los caminos se tienden con pendiente suave y sin escalones. Lo llama plano.py al final, así que mover una pieza no obliga a nada más.
# Para cambiar el relieve: la tabla AJUSTE (metros de cada cosa) y luego  python3 herramientas/mundo.py rehaz
import hashlib
import math
from pathlib import Path

import numpy as np

import geo
from geo import crestas, fbm, pol, ruido, suave

_RLR = "Ricardo López Reyero"
AJUSTE = dict(
    loma=13.5, lomita=9.5, monte=15.0,             # llano: lomas de ~150 m y lomitas de ~50 m · monte: quiebres grandes de la ladera
    escalon=1.5,                                  # terraza marina vieja que cruza el llano (medio alto)
    agua=0.0100,                                  # cuánto talla el agua
    vueltas=((16, 60, 84, 1.0), (8, 40, 38, 1.0), (4, 18, 20, 0.9)),      # (retícula en m, vueltas, desde qué tamaño de ladera hay cauce, qué tanto se nota)
    reposo=0.95,                                  # pendiente máxima de la tierra suelta: lo que pasa de ahí se derrumba al pie
    repisa=0.62, alto_repisa=15.0,                # repisas de roca: qué tanto se marcan y cada cuántos metros de altura
    lava=5.5,                                     # grueso de las coladas viejas
    duna=2.1, duna_hotel=0.55,                    # dunas detrás de la playa · frente al hotel, para no tapar el mar
    cresta_rala=0.88,                             # cuánto se aclara la selva en el filo de las lomas (0 = nada, 1 = pelonas)
    talud=0.42, talud_camino=0.36,                # pendiente con que el suelo natural llega a un edificio · a la orilla de un camino
    terraza=52.0,                                 # a cuántos metros de un edificio todavía se nota que el suelo se le empareja
    cordon=0.55, cada_cordon=44.0,                # cordones de arena de la laguna: medio alto y a cada cuántos metros
    canal=2.6, cada_canal=37.0,                   # canales entre lomos de coral en el borde de la laguna: alto y a cada cuántos metros
    terraza_mar=9.0, pared=0.85,                  # terrazas de la caída al azul: cada cuántos metros de hondo · qué tan parada queda la pared
    pinaculos=26,                                 # cuántas agujas de roca suben del fondo
    camino=(0.10, 0.125, 0.15, 0.175),      # pendientes de camino que se prueban, de la más suave a la más parada que se acepta
    corte=6.5,                                    # cuántos metros se deja que un camino corte o rellene el suelo
)
# Lugares donde el suelo se queda como estaba: (e, n, radio)
QUIETO = [(-478, 812, 64), (-505, 856, 26), (274, 190, 60), (310, 146, 28), (24, -585, 78), (20, -650, 24), (-193, -1741, 62), (-281, 1819, 62),
          (-172, -1398, 12), (-122, 1766, 12),
          (964, 1279, 22), (345, 1705, 24), (-613, 1376, 22), (120, -150, 22), (-140, 250, 22), (820, -450, 22)]
# Franjas donde el fondo puede subir pero no bajar: (puntos, medio ancho)
SIN_BAJAR = [(((-196, -1752), (-152, -1664), (-110, -1598), (-67, -1534), (-42, -1460), (-58, -1414), (-50, -1370)), 34),
             (((-229, 1502), (-237, 1572), (-250, 1640), (-259, 1748), (-296, 1829)), 28)]
# Pináculos puestos a mano: (e, n, profundidad de la punta, radio). Éstos acompañan a La Pared del Sur
PINACULOS = [(214, -1712, -6.5, 10), (70, -1742, -8.0, 9), (286, -1668, -9.0, 11)]
# Coladas de lava: de qué rumbo del volcán bajan, a qué distancia nacen, medio ancho y hasta qué altura llegan
COLADAS = [(128, 330, 24, 34), (232, 300, 26, 34), (18, 340, 22, 38), (62, 320, 19, 32), (255, 420, 18, 34)]


def borroso(A, metros):
    """Difumina (gaussiana) toda la retícula."""
    m = 50; A = np.pad(A, m, mode="edge"); k = A.shape[0]; f = np.abs(np.fft.fftfreq(k, geo.PASO)); g = np.exp(-2 * (np.pi * metros) ** 2 * f ** 2); gr = g[:k // 2 + 1]      # el margen evita que una orilla del mapa se cuele por la otra
    return np.fft.irfft2(np.fft.rfft2(A) * g[:, None] * gr[None], s=A.shape)[m:-m, m:-m]


RUMBOS = [(0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1)]      # (fila, columna) cada 45 grados, desde el este


def _bajadas(H):
    """Pendiente hacia los 8 vecinos (m por celda recorrida); positiva = baja."""
    k = H.shape[0]; P = np.pad(H, 1, constant_values=1e6)
    return np.stack([(H - P[1 + i:k + 1 + i, 1 + j:k + 1 + j]) / math.hypot(i, j) for i, j in RUMBOS])


def agua(H, paso, vueltas, fuerza, nace, mar, tope, semilla):
    """Erosión del agua: cada celda escurre ladera abajo; donde se junta mucha agua en pendiente, talla, y las orillas se le van cayendo.
    `nace` = desde qué tamaño de ladera (m) hay cauce · `mar` = celdas que no cambian · `tope` = hasta dónde puede bajar."""
    k = H.shape[0]; ix = np.arange(k * k); fijo = mar.ravel(); H = H.copy(); jj, ii = np.meshgrid(np.arange(k), np.arange(k)); salto = np.array([i * k + j for i, j in RUMBOS]); largo = np.array([math.hypot(i, j) for i, j in RUMBOS])
    A, tierra = None, ~mar
    for v in range(vueltas):
        B = _bajadas(H); q = B.argmax(0); s = np.take_along_axis(B, q[None], 0)[0]
        # El rumbo de verdad cae entre dos de los ocho vecinos: se sortea entre ellos según qué tan cerca queda. Si no, todo cauce correría derecho o en diagonal
        P = np.pad(H, 1, mode="edge"); gx = P[1:-1, 2:] - P[1:-1, :-2] + 0.5 * (P[2:, 2:] - P[2:, :-2] + P[:-2, 2:] - P[:-2, :-2]); gy = P[2:, 1:-1] - P[:-2, 1:-1] + 0.5 * (P[2:, 2:] - P[:-2, 2:] + P[2:, :-2] - P[:-2, :-2])
        a = np.round(np.arctan2(-gy, -gx) / (np.pi / 4), 5) % 8; b = np.floor(a); t = (b + (geo._hash(ii, jj, semilla + v % 11) < a - b)).astype(int) % 8; st = np.take_along_axis(B, t[None], 0)[0]
        m = st > 0.55 * s; q[m] = t[m]; s = np.where(m, st, s); hoyo = (s <= 0) & tierra; sale = np.where((s > 0) & tierra, ix.reshape(k, k) + salto[q], k * k).ravel()
        p = np.append(sale, k * k); w = np.append(np.where(fijo, 0.0, 1.0), 0.0); vive = np.arange(k * k + 1) != k * k
        for _ in range(int(math.log2(k)) + 3):                                # agua acumulada: sumar saltando de 1, 2, 4, 8… celdas
            w = w + np.bincount(p, w, k * k + 1) * vive; p = p[p]
        A = w[:-1].reshape(k, k) * paso * paso; pend = np.maximum(s, 0) / paso
        quita = np.minimum(fuerza * np.maximum(np.sqrt(A) - nace * np.clip(1.2 - 1.5 * pend, 0.3, 1), 0) * pend, 0.42 * np.maximum(s, 0) * largo[q]); quita[mar] = 0
        H = np.maximum(H - quita, np.minimum(H, tope)); H[hoyo] = np.maximum(H[hoyo], (H - (B * largo[:, None, None]).max(0))[hoyo] + 0.02)
        if v % 3 == 2:                                                        # las orillas del cauce se caen y se redondean: de zanja a valle
            H = derrumba(H, paso, AJUSTE["reposo"] * 0.62, 3, mar); H = np.where(mar, H, H - 0.14 * _bajadas(H).mean(0) * tierra)
        H = np.round(H, 4)                                                    # igual en cualquier computadora
    return H, A


def derrumba(H, paso, maximo, vueltas, mar):
    """Erosión térmica: lo que está más parado que su pendiente de reposo se cae al vecino de abajo y ahí se queda."""
    k = H.shape[0]; H = H.copy(); lim = maximo * paso
    for _ in range(vueltas):
        P = np.pad(H, 1, mode="edge"); mueve = np.zeros((k + 2, k + 2)); L = lim if np.ndim(lim) == 0 else lim
        for di, dj in ((0, 1), (1, 0), (1, 1), (1, -1)):
            d = math.hypot(di, dj); q = P[1 + di:k + 1 + di, 1 + dj:k + 1 + dj] - H; x = np.sign(q) * np.maximum(np.abs(q) - L * d, 0) * 0.16
            x[mar] = 0; mueve[1:-1, 1:-1] += x; mueve[1 + di:k + 1 + di, 1 + dj:k + 1 + dj] -= x
        m = mueve[1:-1, 1:-1]; m[mar] = 0; H = H + m
    return H


def _agranda(a, k):
    i = np.arange(k) / 2; j = np.minimum(i.astype(int), a.shape[0] - 2); t = i - j
    b = a[j] * (1 - t)[:, None] + a[j + 1] * t[:, None]; return b[:, j] * (1 - t)[None] + b[:, j + 1] * t[None]


def _repisas(H, E, N, alto):
    """La misma altura hecha escalones: piso casi plano y pared, con las líneas de estrato onduladas."""
    x = H / alto + 4.6 * (fbm(E / 230, N / 230, 4, 301) - 0.5) + 1.7 * (fbm(E / 62, N / 62, 3, 302) - 0.5); p = np.floor(x); f = x - p
    g = 0.22 * f + 0.78 * suave(0.52, 0.92, f); return H + (g - f) * alto


def _linea(E, N, P):
    """Distancia a una línea quebrada y qué tanto se ha avanzado en ella (m)."""
    d = np.full(E.shape, 1e9); s = np.zeros(E.shape); a = 0.0
    for (x0, y0), (x1, y1) in zip(P[:-1], P[1:]):
        dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy) + 1e-9; t = np.clip(((E - x0) * dx + (N - y0) * dy) / (L * L), 0, 1); q = np.hypot(E - x0 - t * dx, N - y0 - t * dy)
        m = q < d; d[m] = q[m]; s[m] = (a + t * L)[m]; a += L
    return d, s, a


def _coladas(H, E, N, T):
    """Lenguas de lava vieja que bajaron del volcán: lomo de orillas altas y frente grumoso. Devuelve la altura nueva y dónde hay lava (0 a 1)."""
    suelo = borroso(H, 26); lava = np.zeros(H.shape)
    for c, (rumbo, nace, medio, hasta) in enumerate(COLADAS):
        de, dn = pol(rumbo, nace); e, n = geo.VOLCAN[0] + de, geo.VOLCAN[1] + dn; P = [(e, n)]; ve, vn = pol(rumbo, 1.0)
        for i in range(110):                                                                                                     # sigue la pendiente con algo de inercia
            gx = (T._bil(suelo, e + 9, n) - T._bil(suelo, e - 9, n)) / 18; gy = (T._bil(suelo, e, n + 9) - T._bil(suelo, e, n - 9)) / 18; g = math.hypot(gx, gy) + 1e-6
            de, dn = pol(rumbo, 1.0); ve, vn = 0.62 * ve - 0.30 * gx / g + 0.08 * de, 0.62 * vn - 0.30 * gy / g + 0.08 * dn; q = math.hypot(ve, vn); ve, vn = ve / q, vn / q
            e, n = float(e + ve * 12), float(n + vn * 12)
            if T._bil(suelo, e, n) < hasta or T._bil(T.D, e, n) < 60:
                break
            P.append((e, n))
        if len(P) < 8:
            continue
        d, s, L = _linea(E, N, P); an = medio * (0.55 + 0.75 * suave(0, 0.8 * L, s)) * (0.72 + 0.6 * fbm(E / 46, N / 46, 3, 320 + c)); x = d / an + 0.9 * (fbm(E / 19, N / 19, 3, 340 + c) - 0.5) + 0.8 * (fbm(E / 70, N / 70, 2, 350 + c) - 0.5)
        lomo = suave(1.02, 0.62, x) * (0.72 + 0.28 * suave(0.35, 0.78, x)) * suave(0, 90, s) * (0.8 + 0.5 * (fbm(E / 17, N / 17, 3, 330 + c) - 0.3))
        H = H + AJUSTE["lava"] * lomo * (0.7 + 0.5 * s / L); lava = np.maximum(lava, suave(1.05, 0.70, x) * suave(0, 60, s) * suave(0.30, 0.50, fbm(E / 26, N / 26, 3, 360 + c) + 0.25 * suave(0.7, 0.2, x)))
    return H, lava


def _isla(T):
    """La tierra: forma de geo.py sin sus marcas de regla, quiebres, agua, derrumbes, repisas, lava y dunas."""
    A, E, N, H0, D, X = AJUSTE, T.E, T.N, T.base, T.D, T.X; rho, th, wa = X["rho"], X["th"], X["wa"]; k = T.k
    tierra = D > 0; adentro = suave(55, 150, D) * suave(185, 250, rho)
    relleno = np.where(tierra, H0, np.minimum(H0, 0) * 0.05); S = H0 + (borroso(relleno, 30) - H0) * adentro
    # Quiebres: lomas del llano y, ladera arriba, cada vez más grandes. El ruido va torcido para que nada salga en rejilla
    t1, t2 = 70 * (fbm(E / 210, N / 210, 3, 201) - 0.5), 70 * (fbm(E / 210, N / 210, 3, 202) - 0.5); e, n = E + t1, N + t2; lad = suave(12, 90, S)
    q = A["loma"] * (fbm(e / 150, n / 150, 3, 211) - 0.45) * 2.6 + A["lomita"] * (fbm(e / 52, n / 52, 2, 212) - 0.47) * 2.2
    q = q * (1 - lad) + lad * (A["monte"] * (fbm(e / 240, n / 240, 4, 213) - 0.5) * 2.4 + 9.0 * (crestas(e / 110, n / 110, 4, 214) - 0.5))
    borde = 285 + 150 * (fbm(E / 330, N / 330, 3, 215) - 0.5); q = q + A["escalon"] * (2 * suave(-13, 13, D - borde) - 1) * suave(150, 20, np.abs(D - borde)) * (1 - wa)
    S = np.where(tierra, S + q * suave(46, 100, D) * suave(180, 235, rho), S)
    ang = np.arctan2(E - geo.VOLCAN[0], N - geo.VOLCAN[1]); ux, uy = np.sin(ang), np.cos(ang); anillo = suave(25, 105, rho) * suave(215, 178, rho)       # el cráter: filo mellado, canales y repisas por dentro
    S = S + anillo * (15 * (crestas(ux * 3.1 + 5 + rho / 260, uy * 3.1 + rho / 260, 4, 216) - 0.62) + 14 * (fbm(ux * 1.7 + 3, uy * 1.7 + 8, 3, 217) - 0.5) * suave(110, 150, rho)); S = S + (_repisas(S, E, N, 13.0) - S) * anillo * suave(150, 130, rho) * 0.55
    S = np.where(tierra & (D > 45), np.maximum(S, 1.9 + 0.5 * suave(45, 200, D)), S)
    # Agua: primero en grande y luego en fino. Dura contra blanda: la roca no es pareja
    mar = ~tierra | (D < 30) | (rho < 150); dura = 0.55 + 0.9 * fbm(E / 190, N / 190, 3, 221); f = A["agua"] * dura * suave(26, 110, D); tope = np.maximum(S - 4.0 - 0.27 * S, np.minimum(S, 1.7))
    for paso, vueltas, nace, k2 in A["vueltas"]:                               # primero los valles grandes; al final, las cárcavas
        d = int(paso / 4); c, flujo = agua(S[::d, ::d], paso, vueltas, f[::d, ::d], nace, mar[::d, ::d], tope[::d, ::d], 230 + d)
        dif = c - S[::d, ::d]
        while d > 1:
            dif = _agranda(dif, 2 * dif.shape[0] - 1); d //= 2
        S = S + (borroso(dif, paso * 0.6) if paso > 4 else dif) * k2 * (~mar)
    S2 = S
    # Repisas de roca donde la ladera ya es fuerte, a manchones; luego se derrumba lo que quedó parado de más
    gy, gx = np.gradient(borroso(S2, 14), 4.0); pend = np.hypot(gx, gy); m = suave(0.20, 0.42, pend) * suave(0.50, 0.62, fbm(E / 170, N / 170, 3, 251)) * suave(0.36, 0.56, fbm(E / 48, N / 48, 3, 252)) * suave(225, 290, rho) * tierra
    S2 = S2 + (_repisas(S2, E, N, A["alto_repisa"]) - S2) * m * A["repisa"]
    S2, lava = _coladas(S2, E, N, T)
    # Acantilado: pared con estratos salientes y grietas, y derrumbe al pie
    # (la pared abarca seis celdas: con menos, la retícula de 4 m la corta en almenas)
    entra = 13 * (fbm(E / 38, N / 38, 3, 263) - 0.5) + 5 * (fbm(E / 13, N / 13, 2, 264) - 0.5); pared = 0.6 + 1.3 * np.maximum(D + entra * suave(0, 12, D), 0) + 40 * suave(60, 95, D); S2 = np.where(tierra & (wa > 0), np.minimum(S2, pared), S2)
    filo = wa * suave(95, 45, D); est = _repisas(S2 + 5 * (fbm(E / 34, N / 34, 3, 261) - 0.5) * suave(6, 26, D), E, N, 7.5); S2 = np.where(tierra, S2 + (est - S2) * filo * 0.5, S2)
    grieta = crestas(E / 52, N / 52, 3, 262) ** 3; S2 = S2 - grieta * 9 * wa * suave(4, 16, D) * suave(80, 26, D)
    S2 = derrumba(S2, 4.0, np.where(filo > 0.05, 1.45, 1.25), 26, ~tierra)
    # Dunas: dos cordones detrás de la playa, que se abren y se cierran
    hotel = suave(34, 24, np.abs(geo._dang(th, 180))); alto = A["duna"] + (A["duna_hotel"] - A["duna"]) * hotel; vaiven = 17 * (fbm(E / 85, N / 85, 3, 271) - 0.5) * 2
    d1 = np.exp(-((D - 60 - vaiven) / 9.5) ** 2) * suave(0.34, 0.60, fbm(E / 70, N / 70, 3, 272)); d2 = 0.75 * np.exp(-((D - 88 - 1.3 * vaiven) / 12.0) ** 2) * suave(0.36, 0.6, fbm(E / 64, N / 64, 3, 273))
    duna = np.maximum(d1, d2) * (1 - wa) * suave(0, 1, np.minimum(-X["dh"], -X["dr"]) / 40); S2 = S2 + alto * duna * tierra
    R = np.where(tierra, S2, H0); c = suave(0.0, 0.25, wa); w = c * suave(0, 3, D) + (1 - c) * suave(36, 56, D)
    return np.where(tierra, H0 + (R - H0) * w, H0), dict(lava=lava, duna=duna * (alto / A["duna"]), flujo=np.log2(1 + flujo / 400).astype(np.float64))


def natural(T):
    """(altura, máscaras) de la isla y el mar sin nada construido. Guardado en .cache mientras no cambien geo.py ni esta parte del archivo (lo de abajo, «Junto a lo construido», se puede tocar sin esperar)."""
    aqui = Path(__file__); r = aqui.resolve().parents[1] / ".cache"; h = hashlib.sha1(aqui.read_bytes().split(b"# \xe2\x94\x80\xe2\x94\x80 Junto a")[0] + Path(geo.__file__).read_bytes()).hexdigest()[:12]; f = r / f"relieve_{h}.npz"
    if f.exists():
        z = np.load(f); return z["H"], {k[2:]: z[k] for k in z.files if k.startswith("X_")}
    H, X = _isla(T); H, Y = _mar(T, H); X.update(Y); r.mkdir(exist_ok=True)
    for viejo in r.glob("relieve_*.npz"):
        viejo.unlink()
    np.savez(f, H=H, **{"X_" + k: v for k, v in X.items()}); return H, X


def _repisa_mar(H, E, N, alto):
    """Terrazas del borde: pisos anchos que se inclinan poco y, entre uno y otro, una pared corta y muy parada."""
    x = H / alto + 2.6 * (fbm(E / 210, N / 210, 3, 511) - 0.5) + 0.5 * (fbm(E / 40, N / 40, 2, 512) - 0.5); p = np.floor(x); f = x - p
    return H + (0.24 * f + 0.76 * suave(0.70, 0.94, f) - f) * alto


def pinaculos(T):
    """Dónde sale cada pináculo: (e, n, profundidad de la punta, radio). Los de PINACULOS van a mano; los demás, a distancias parejas por el borde del azul."""
    L = list(PINACULOS); q = lambda i, j: float(geo._hash(np.array([i]), np.array([j]), 520)[0])
    for i in range(400):
        if len(L) >= AJUSTE["pinaculos"]:
            break
        r = 900 + 1500 * q(i, 1); e, n = pol(360 * q(i, 2), r); e, n = float(e), float(n); x = -float(T._bil(T.D, e, n)); h = float(T._bil(T.base, e, n))
        if not (-36 < h < -11 and 60 < x < 480) or min(math.hypot(e - a, n - b) for a, b, *_ in L) < 170 or any(math.hypot(e - a, n - b) < c + 130 for a, b, c in QUIETO) or any(float(_linea(np.array([e]), np.array([n]), P)[0][0]) < 120 for P, _ in SIN_BAJAR):
            continue
        L.append((e, n, -(5.0 + 6.5 * q(i, 3)), 7.0 + 6.0 * q(i, 4)))
    return L


def _mar(T, H):
    """El fondo: arena en cordones, canales entre lomos de coral, terrazas con pared, cañadas, pináculos y un llano hondo que ya no es una tabla."""
    A, E, N, H0 = AJUSTE, T.E, T.N, T.base; x = -T.D; mar = x > 0; afuera = suave(45, 120, x)
    # 1) La forma vieja, jalada de aquí para allá: el borde del azul hace entrantes y puntas en vez de una raya pareja
    B = borroso(np.minimum(H0, 0), 11); B = np.where(mar, H0 + (B - H0) * afuera, H0); k = suave(80, 250, x)
    w1, w2 = (150 * (fbm(E / 330, N / 330, 3, s) - 0.5) + 34 * (fbm(E / 85, N / 85, 3, s + 1) - 0.5) for s in (501, 503)); e, n = np.clip(E + w1 * k, -2596, 2596), np.clip(N + w2 * k, -2596, 2596); S = np.minimum(T._bil(B, e, n), -0.4 * k)
    somero = afuera * suave(-9.5, -6.5, S); borde = afuera * suave(-4.6, -6.6, S) * suave(-22, -13, S); caida = afuera * suave(-7.5, -11, S) * suave(-41.5, -37, S); hondo = afuera * suave(-33, -41, S)
    # 2) Laguna: cordones de arena más o menos paralelos a la playa, a manchones, y hoyas de arena limpia
    c = np.cos(2 * np.pi * (x + 46 * (fbm(E / 130, N / 130, 3, 521) - 0.5) + 12 * (fbm(E / 36, N / 36, 2, 522) - 0.5)) / A["cada_cordon"]); S = S + somero * A["cordon"] * (0.65 * c + 0.35 * np.abs(c)) * suave(0.36, 0.60, fbm(E / 160, N / 160, 3, 523))
    S = S + somero * suave(70, 160, x) * 1.6 * (fbm(E / 95, N / 95, 3, 524) - 0.52)
    # 3) Borde de la laguna: lomos de coral que salen mar adentro y, entre uno y otro, canales de arena
    s = np.arctan2(E, N) * 1500; a = (s + 58 * (fbm(E / 120, N / 120, 3, 531) - 0.5)) / A["cada_canal"]; lomo = suave(0.20, 0.62, 0.5 + 0.5 * np.cos(2 * np.pi * a)); fuerza = borde * suave(0.38, 0.56, fbm(E / 260, N / 260, 2, 532)); S = S + fuerza * A["canal"] * (lomo - 0.55) * (0.75 + 0.6 * (fbm(E / 22, N / 22, 3, 533) - 0.3))
    # 4) La caída: terrazas con pared y cañadas por donde baja la arena
    S = S + (_repisa_mar(S, E, N, A["terraza_mar"]) - S) * caida * A["pared"]; S = S - caida * 5.0 * crestas(E / 170, N / 170, 3, 541) ** 5; S = S + caida * 2.2 * (fbm(E / 26, N / 26, 3, 542) - 0.5)
    # 5) Lo hondo: lomas anchas que se pierden en el azul
    lejos = suave(1100, 620, x) * suave(2050, 1750, E); S = S + hondo * lejos * (12 * (fbm(E / 300, N / 300, 3, 551) - 0.55) + 2.4 * (fbm(E / 60, N / 60, 2, 552) - 0.5))
    # 6) Pináculos: agujas de roca que suben del borde
    pin = np.zeros(S.shape)
    for i, (pe, pn, punta, r) in enumerate(pinaculos(T)):
        v = _ventana(T, pe, pn, 70); de, dn = E[v] - pe, N[v] - pn; g = np.arctan2(de, dn); d = np.hypot(de, dn) / (r * (0.72 + 0.62 * fbm(np.sin(g) * 1.6 + i * 3.7, np.cos(g) * 1.6 + 9, 2, 561)))
        t = punta + 1.2 - 5.5 * np.minimum(d, 0.55) - np.maximum(d - 0.45, 0) * r * 1.3 + 2.6 * (fbm(E[v] / 11, N[v] / 11, 2, 562) - 0.5); y = S[v]; m = np.maximum(y, t); pin[v] = np.maximum(pin[v], suave(0.3, 2.5, m - y)); S[v] = m
    # 7) Agua para los barcos: donde había más de 3.4 m sigue habiéndolos; y nada pasa del fondo que cabe en el archivo
    S = np.where(H0 < -3.4, np.minimum(S, -3.4), np.minimum(S, H0 + 0.35 * np.abs(H0))); S = np.maximum(S, -48.0)
    return np.where(mar, H0 + (S - H0) * suave(30, 70, x), H), dict(lomo=fuerza * suave(0.35, 0.8, lomo) * mar, pinaculo=pin * mar)


# ── Junto a lo construido ─────────────────────────────────────────────────────────────────────────────────────────────────
def _ciñe(H, centro, lim):
    """Deja a H acercarse a `centro` sin pasarse de ±lim; por debajo de 0.55·lim no lo toca (así lo ya resuelto no se mueve)."""
    x = H - centro; a = np.abs(x); l = np.maximum(lim, 1e-6); b = 0.55 * l
    return np.where(a <= b, H, centro + np.sign(x) * (b + (l - b) * np.tanh((a - b) / (l - b))))


def _ventana(T, e, n, r):
    i0, i1 = (int(np.clip((v + geo.MEDIA) / geo.PASO, 0, T.k)) for v in (n - r, n + r + 2 * geo.PASO)); j0, j1 = (int(np.clip((v + geo.MEDIA) / geo.PASO, 0, T.k)) for v in (e - r, e + r + 2 * geo.PASO))
    return slice(i0, i1), slice(j0, j1)


# Cuánto suelo alrededor de cada pieza queda intacto, más allá de su huella (m; el mirador y las cabinas del spa, más: por atrás llega a pie quien les da servicio), y qué piezas conservan además todo su redondel plano
ORILLA = {"villa": 5.0, "ala": 6.0, "mirador": 7.5, "cabina_spa": 9.5, "tienda": 4.0, "marina": 22.0, "pista": 60.0, "club_playa": 14.0, "staff": 16.0}
FLOTA = {"marina", "muelle_llegada", "tienda_moda", "pista"}
CON_VISTA = {"villa", "ala", "suite", "spa", "lobby", "restaurante"}      # frente a éstos las lomas se bajan para que se vea el mar
EN_PILOTES = {"mirador"}      # su terraza vuela a propósito sobre la ladera
REDONDEL = {"lobby": 40, "alberca": 52, "restaurante": 60, "horizonte": 92}


def _huella(p, cajas):
    c = cajas.get(p["tipo"]) or cajas.get("villa"); return c[0], c[1], c[3], c[4]


def _perfil(t, clavado, paso):
    """Alturas de un camino: la rasante que menos se aparta del suelo sin pasar de cierta pendiente. Donde está `clavado` no se mueve."""
    x = np.arange(len(t)) * paso; d = np.abs(x[:, None] - x[None]); f = np.flatnonzero(clavado)
    for g in AJUSTE["camino"]:                                               # la pendiente más suave que no pida cortes ni rellenos de más
        p = ((t[None] + g * d).min(1) + (t[None] - g * d).max(1)) / 2
        if len(f):
            p = np.clip(p, (t[f][None] - g * d[:, f]).max(1), (t[f][None] + g * d[:, f]).min(1))
        if np.abs(p - t).max() < AJUSTE["corte"]:
            break
    w = np.exp(-(np.arange(-12, 13) * paso / 11.0) ** 2); w /= w.sum(); q = np.convolve(np.pad(p, 12, mode="edge"), w, "valid")
    if len(f):                                                               # junto a lo clavado, el redondeo se apaga
        q = p + (q - p) * suave(0, 26, d[:, f].min(1))
    return q


def cajas_de():
    import json
    return {k: v["caja"] for k, v in json.loads((Path(__file__).resolve().parents[2] / "web/mundo/modelos/indice.json").read_text("utf-8")).items() if v.get("caja")}


def aplica(T, P, C, cajas=None):
    """Cambia T.H: pone el relieve natural entre lo construido. P y C, tal como los da plano()."""
    cajas = cajas or cajas_de(); antes = T.H.copy(); H, T.relieve = natural(T); H = H.copy(); A = AJUSTE; fijo = np.zeros(H.shape, bool); irregular = 0.72 + 0.75 * fbm(T.E / 27, T.N / 27, 3, 401)
    # 0) Cada hilera de edificios descansa sobre su propia terraza ancha: el suelo entre uno y otro sube (o baja) con ellos
    sube, peso, suelto = np.zeros(H.shape), np.zeros(H.shape), borroso(H, 12)
    for p in P:
        if p["tipo"] in FLOTA or p["tipo"].startswith("yate"):
            continue
        an = A["terraza"] * (1.5 if p["tipo"] in REDONDEL else 1.15 if p["tipo"] == "ala" else 1.0); v = _ventana(T, p["e"], p["n"], an * 3); g = np.exp(-((T.E[v] - p["e"]) ** 2 + (T.N[v] - p["n"]) ** 2) / (an * an))
        sube[v] += g * (T._bil(antes, p["e"], p["n"]) - T._bil(suelto, p["e"], p["n"])); peso[v] += g
    for e, n, r in QUIETO:
        if T._bil(T.D, e, n) > 60:
            v = _ventana(T, e, n, r * 2.6); d = np.hypot(T.E[v] - e, T.N[v] - n); g = suave(2.5 * r, 0.8 * r, d); sube[v] += g * (antes[v] - H[v]); peso[v] += g
    H = H + sube / np.maximum(peso, 1.0) * suave(20, 60, T.D) * (T.D > 0)
    for e, n, r in QUIETO:                                                    # en el mar, el fondo nuevo se va perdiendo hacia el que se queda, sin orilla que se note
        if T._bil(T.D, e, n) < 0:
            v = _ventana(T, e, n, r * 3.2); d = np.hypot(T.E[v] - e, T.N[v] - n); g = suave(2.6, 0.95, d / r + 0.9 * (fbm(T.E[v] / 60, T.N[v] / 60, 3, 402) - 0.5)); H[v] += g * (antes[v] - H[v])
    # 1) Piezas: su huella y una orilla, intactas; de ahí en adelante el suelo natural se le acerca con un talud
    for p in P:
        x0, y0, x1, y1 = _huella(p, cajas); o = ORILLA.get(p["tipo"], 12.0 if p["tipo"].startswith("yate") else 6.0); R = max(math.hypot(max(-x0, x1), max(-y0, y1)), REDONDEL.get(p["tipo"], 0)) + o + 130; v = _ventana(T, p["e"], p["n"], R)
        a = math.radians(p["mira"]); c, s = math.cos(a), math.sin(a); de, dn = T.E[v] - p["e"], T.N[v] - p["n"]; x, y = de * c - dn * s, de * s + dn * c
        px, py = np.clip(x, x0, x1), np.clip(y, y0, y1); d = np.hypot(x - px, y - py) - o
        if p["tipo"] in REDONDEL:
            r = np.hypot(x, y); d = np.minimum(d, r - REDONDEL[p["tipo"]])
        cerca = T._bil(antes, p["e"] + px * c + py * s, p["n"] - px * s + py * c) if p["tipo"] in ("marina", "pista") or p["tipo"].startswith("yate") else np.full(d.shape, T._bil(antes, p["e"], p["n"]))
        H[v] = _ciñe(H[v], cerca, A["talud"] * (np.maximum(d + 1.0, 0) + (np.maximum(d, 0) / 11) ** 2) * irregular[v]); fijo[v] |= d <= 0
    # La vista: enfrente de cada edificio ninguna loma sube más que su piso
    for p in P:
        if p["tipo"] not in CON_VISTA:
            continue
        x0, y0, x1, y1 = _huella(p, cajas); v = _ventana(T, p["e"], p["n"], 170); a = math.radians(p["mira"]); de, dn = T.E[v] - p["e"], T.N[v] - p["n"]; y = de * math.sin(a) + dn * math.cos(a); x = np.abs(de * math.cos(a) - dn * math.sin(a))
        pasa = H[v] - (p["h"] + 0.4 + 0.38 * np.maximum(x - x1 - 0.22 * np.maximum(y, 0), 0) + 0.32 * np.maximum(y - 95, 0) + 0.9 * np.maximum(y1 - y, 0)); H[v] -= np.where(fijo[v], 0, 0.88 * 1.6 * np.logaddexp(0, np.minimum(pasa / 1.6, 40)))      # sin filo: se aplasta la loma, no se corta
    for e, n, r in QUIETO:
        v = _ventana(T, e, n, r + 110); d = np.hypot(T.E[v] - e, T.N[v] - n) - r * (0.90 + 0.10 * irregular[v]); H[v] = _ciñe(H[v], antes[v], 0.6 * (np.maximum(d, 0) + (np.maximum(d, 0) / 11) ** 2)); fijo[v] |= d <= 0
    for pts, r in SIN_BAJAR:
        d = _linea(T.E, T.N, pts)[0]; w = suave(r + 26, r, d); H = np.where(d < r + 26, np.maximum(H, antes * w + H * (1 - w)), H)
    H[fijo] = antes[fijo]
    # 2) Caminos: perfil suave a lo largo, a nivel a lo ancho, y talud a los lados. Donde se cruza con otro, manda el que ya estaba
    hecho = fijo.copy()
    for c in C:
        Q = np.array(c["pts"], float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; S = np.linspace(0, s[-1], max(3, int(s[-1] / 2.0)) + 1); e, n = np.interp(S, s, Q[:, 0]), np.interp(S, s, Q[:, 1])
        if c.get("puente"):
            p = T._bil(antes, e, n); val = p > -0.5
        else:
            p = _perfil(T._bil(H, e, n), T._bil(hecho.astype(float), e, n) > 0.6, S[1]); val = np.ones(len(p), bool)
        m = c["ancho"] / 2 + 5.6;                                                    # la orilla también a nivel: ahí van bancas, luces y esculturas
        nuevo = np.full(H.shape, 1e9); alto = np.zeros(H.shape)
        for i in np.flatnonzero(val):
            v = _ventana(T, e[i], n[i], m + 70); d = np.hypot(T.E[v] - e[i], T.N[v] - n[i]); q = d < nuevo[v]; nuevo[v] = np.where(q, d, nuevo[v]); alto[v] = np.where(q, p[i], alto[v])
        q = (nuevo < m + 70) & ~hecho; H[q] = _ciñe(H[q], alto[q], A["talud_camino"] * (np.maximum(nuevo[q] - m, 0) + (np.maximum(nuevo[q] - m, 0) / 9) ** 2) * irregular[q]); hecho |= nuevo < m
    T.H = H; T.hecho = hecho


def viste(T, m):
    """Retoca las máscaras de suelo (arena, roca, jardín, selva) con lo que sabe el relieve: lava pelona, dunas de arena y cauces de piedra."""
    X = T.relieve; libre = 1 - np.maximum(T.claro, T.jardin); lava, duna = X["lava"] * libre, suave(0.22, 0.75, X["duna"] + 0.8 * (fbm(T.E / 13, T.N / 13, 3, 602) - 0.5)) * suave(8.5, 6.0, T.H) * (T.D > 0)
    cauce = suave(6.2, 8.2, X["flujo"]) * (T.D > 40) * libre * suave(0.02, 0.10, m["pend"]) * suave(0.34, 0.56, fbm(T.E / 30, T.N / 30, 3, 603))
    ralo = 0.9 * (fbm(T.E / 19, T.N / 19, 3, 601) - 0.5) ; tu = [64 * (fbm(T.E / 42, T.N / 42, 3, k) - 0.5) for k in (604, 605)]; m["jardin"] = T._bil(m["jardin"], T.E + tu[0], T.N + tu[1]) * (T.D > 0); m["jardin"] = m["jardin"] * suave(0.22, 0.70, m["jardin"] + ralo)      # orilla irregular: el jardín no acaba en círculo
    m["arena"] = np.maximum(m["arena"], duna * (1 - T.claro)); queda = 1 - m["arena"]
    m["roca"] = np.maximum(m["roca"], np.maximum(0.92 * lava, 0.72 * cauce)) * queda; m["jardin"] = m["jardin"] * queda; m["selva"] = m["selva"] * queda * (1 - 0.88 * lava) * (1 - 0.6 * cauce)
    lomo = suave(0.7, 3.2, T.H - borroso(T.H, 26)) * suave(14, 34, T.H) * libre; m["selva"] = m["selva"] * (1 - AJUSTE["cresta_rala"] * lomo)      # el viento deja ralo el filo de las lomas: así, desde el aire, la barranca se lee entre dos crestas
    piedra = np.maximum(np.maximum(X["pinaculo"], 0.62 * X["lomo"]), suave(0.38, 0.75, m["pend"])) * suave(-45, -75, T.D)      # en el fondo: roca en pináculos, lomos y paredes; lo demás, arena
    m["roca"] = np.where(T.D < 0, 0.95 * piedra, m["roca"]); m["arena"] = np.where(T.D < 0, 1 - 0.95 * piedra, m["arena"])
    return m


# ── Lo que no se puede romper: lo revisa siempre  python3 herramientas/mundo.py revisa ─────────────────────────────────────
HUNDE, FLOTA_DE, PARADO, LADEADO, ESCALON = 0.30, 0.60, 0.20, 0.16, 0.40      # m de suelo dentro de un edificio · m de aire bajo él · pendiente de un camino a lo largo y a lo ancho · quiebre entre dos pasos (m)


def apoyo(T, P, C, cajas=None, calado=None):
    """Problemas de apoyo, en palabras: piezas enterradas o en el aire, yates sin agua y caminos muy parados, ladeados o con escalón."""
    cajas = cajas or cajas_de(); mal = []; u = np.linspace(0, 1, 13)
    for p in P:
        if p["tipo"] in FLOTA:
            continue
        x0, y0, x1, y1 = _huella(p, cajas); X, Y = np.meshgrid(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u); a = math.radians(p["mira"]); c, s = math.cos(a), math.sin(a); z = T._bil(T.H, p["e"] + X * c + Y * s, p["n"] - X * s + Y * c)
        if p["tipo"].startswith("yate"):
            q = -float(z.max()); mal += [f"{p['id']}: sólo tiene {q:.1f} m de agua bajo el casco"] if q < (calado or {}).get(p["tipo"], (0, 3.0))[1] - 0.8 else []; continue
        if p["tipo"] in EN_PILOTES:
            continue
        if (q := float(z.max()) - p["h"]) > HUNDE:
            mal.append(f"{p['id']}: el suelo se le mete {q:.2f} m")
        if (q := p["h"] - float(z.min())) > FLOTA_DE:
            mal.append(f"{p['id']}: le faltan {q:.2f} m de suelo por debajo")
    for k in C:
        if k.get("puente"):
            continue
        S, h, lado = perfil(T, k); m = np.abs(h[3:] - h[:-3]) / (S[3:] - S[:-3]); q = np.abs(h[2:] - 2 * h[1:-1] + h[:-2])
        mal += [f"camino «{k['nombre']}»: pendiente de {100 * m.max():.0f} % en el metro {S[int(m.argmax())]:.0f}"] if m.max() > PARADO else []
        mal += [f"camino «{k['nombre']}»: ladeado {100 * lado.max():.0f} % en el metro {S[int(lado.argmax())]:.0f}"] if lado.max() > LADEADO else []
        mal += [f"camino «{k['nombre']}»: escalón de {q.max():.2f} m en el metro {S[int(q.argmax())]:.0f}"] if q.max() > ESCALON else []
    return mal


def perfil(T, k):
    """(metros avanzados, altura, ladeo) de un camino cada 2 m."""
    Q = np.array(k["pts"], float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; S = np.linspace(0, s[-1], max(8, int(s[-1] / 2.0))); e, n = np.interp(S, s, Q[:, 0]), np.interp(S, s, Q[:, 1]); de, dn = np.gradient(e), np.gradient(n); l = np.hypot(de, dn) + 1e-9
    w = k["ancho"] / 2 * 0.9; a, b = (T._bil(T.H, e + g * w * dn / l, n - g * w * de / l) for g in (1, -1)); return S, T._bil(T.H, e, n), np.abs(a - b) / (2 * w)
