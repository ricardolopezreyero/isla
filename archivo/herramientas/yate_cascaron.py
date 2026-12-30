# RLR · Isla La Encantada — Ricardo López Reyero
# Archivado el 29 de diciembre de 2026: el yate de 40 m sin interior que hubo en la marina hasta que llegó el astillero
# (herramientas/estudio/yates.py). Su modelo construido quedó en archivo/web/mundo/modelos/yate.glb. Ya no se corre: es de consulta.
_RLR = "Ricardo López Reyero"


def yate():
    """Súper yate de 40 m (proa hacia +Y): casco de obra viva con proa lanzada y francobordo que sube, tres cubiertas de
    formas corridas con ventanal ahumado de lado a lado, cubiertas de teca, salas de popa, jacuzzi de proa, arco de radar."""
    B, D = _par("yate")
    N = 25
    # ── Casco: cuadernas de popa a proa; cada una va de la línea de crujía bajo el agua a la regala ──
    def manga(t):                                                # medio ancho de la cubierta a lo largo (t: 0 popa … 1 proa)
        return 4.05 * (0.90 + 0.10 * math.sin(min(1, t / 0.35) * K.PI / 2)) * max(0.0, 1 - max(0, (t - 0.42) / 0.58) ** 2.5) ** 0.72
    regala = lambda t: 2.35 + 1.25 * max(0, t - 0.25) ** 1.5
    niveles = [(-1.3, 0.35), (-0.5, 0.74), (0.18, 0.875), (0.34, 0.885), (1.1, 0.93), (1.24, 0.94), (None, 1.0)]     # (altura, fracción de manga)
    co, n = [], len(niveles)
    for k in range(N):
        t = k / (N - 1)
        for z, q in niveles:
            zz = regala(t) if z is None else z
            alto = (zz + 1.3) / (regala(t) + 1.3)
            lanza = 2.6 * alto * max(0, (t - 0.6) / 0.4) ** 1.6                                                     # la proa se avienta hacia adelante
            w = manga(t) * (q - (1 - q) * 0.9 * max(0, (t - 0.45) / 0.55))
            co.append((max(0.02, w), -20 + 38.2 * t + lanza, zz))
    m = len(co); co += [(-x, y, z) for x, y, z in co]
    for a, b, mat in ((0, 2, "casco_azul"), (2, 3, "casco_azul"), (3, 4, "casco"), (4, 5, "laton"), (5, 6, "casco")):
        caras = []
        for k in range(N - 1):
            for l in range(a, b):
                p0, p1, p2, p3 = k * n + l, (k + 1) * n + l, (k + 1) * n + l + 1, k * n + l + 1
                caras += [(p0, p1, p2, p3), (m + p3, m + p2, m + p1, m + p0)]
        B.malla(co, caras, mat, suave=True)
    B.malla([co[l] for l in range(n)] + [co[m + l] for l in range(n)], [(l, l + 1, n + l + 1, n + l) for l in range(n - 1)], "casco", suave=False)                       # espejo de popa
    der = [co[k * n + n - 1] for k in range(N)]
    cub = [(x * 0.965, y, z - 0.42) for x, y, z in der]                                                              # cubierta hundida tras la amurada
    B.malla(cub + [(-x, y, z) for x, y, z in cub], [(k, k + 1, N + k + 1, N + k) for k in range(N - 1)], "deck", suave=False)
    for sg in (1, -1):
        dentro = [(sg * x, y, z) for x, y, z in der] + [(sg * x, y, z) for x, y, z in cub]
        B.malla(dentro, [((k, N + k, N + k + 1, k + 1) if sg < 0 else (k, k + 1, N + k + 1, N + k)) for k in range(N - 1)], "casco", suave=True)
        for k in range(5):                                                                                          # portillos del casco
            t = 0.22 + k * 0.105; x = manga(t) * 0.972 + 0.012
            D.caja(sg * x - 0.02, sg * x + 0.02, -20 + 38.2 * t - 0.95, -20 + 38.2 * t + 0.95, 1.42, 1.92, "vidrio_oscuro")

    # ── Superestructura: contornos con frente corrido, lofteados de abajo a arriba ──
    def planta(ya, yp, w, punta=2.2, nn=15):                     # popa recta con esquinas redondas y frente en óvalo
        frente = [(w * math.cos(a) ** 0.62 if math.cos(a) > 1e-6 else 0.0, yp - punta + punta * math.sin(a)) for a in [i * K.PI / 2 / (nn - 1) for i in range(nn)]]
        media = [(w * 0.86, ya), (w * 0.97, ya + 0.35), (w, ya + 1.1)] + frente
        return media + [(-x, y) for x, y in reversed(media[:-1])]

    def loft(PP, a, za, b, zb, mat, tapa=None, curva=0.0):
        k = len(a)
        zz = lambda y, z, ys: z + curva * max(0, (y - ys) / 8) ** 2
        pts = [(x, y, za) for x, y in a] + [(x, y, zb) for x, y in b]
        PP.malla(pts, [(q, (q + 1) % k, k + (q + 1) % k, k + q) for q in range(k)], mat, suave=True)
        if tapa:
            h = (k + 1) // 2                                      # tapa en tiras de borda a borda
            PP.malla([(x, y, zb) for x, y in b], [(q, q + 1, k - 2 - q, k - 1 - q) for q in range(h - 2)] + [(h - 2, h - 1, h)], tapa, suave=False)

    pisos = [(2.0, -11.0, 9.6, 3.35, 3.4), (4.55, -8.2, 6.0, 2.95, 3.0), (6.95, -5.2, 2.6, 2.35, 2.2)]                     # (z, popa, proa, medio ancho, óvalo)
    for i, (z, ya, yp, w, pu) in enumerate(pisos):
        g = lambda dz, e=0.0: planta(ya + dz * 0.10 - e * 0.3, yp - dz * 1.05 + e, w - dz * 0.09 + e, pu)
        loft(B, g(0), z, g(0.62), z + 0.62, "casco")
        loft(B, g(0.62, -0.05), z + 0.62, g(1.80, -0.05), z + 1.80, "vidrio_oscuro")
        loft(B, g(1.80), z + 1.80, g(2.15), z + 2.15, "casco")
        ala = planta(ya - 3.6 + i * 0.5, yp - 0.9, w + 0.42 - i * 0.05, pu + 0.5); dentro = planta(ya - 3.4 + i * 0.5, yp - 1.1, w + 0.28 - i * 0.05, pu + 0.4)
        loft(B, dentro, z + 2.14, ala, z + 2.30, "casco"); loft(B, ala, z + 2.30, ala, z + 2.42, "casco", tapa="deck" if i < 2 else "casco")
        B.malla([(x, y, z + 2.14) for x, y in dentro], [tuple(reversed(range(len(dentro))))], "teca", suave=False)
        for x in (-w * 0.5, 0, w * 0.5):                                                                             # parteluces del ventanal
            D.caja(x - 0.03, x + 0.03, ya - 0.02, ya + 0.02, z, z + 2.14, "casco")
        D.caja(-w * 0.82, w * 0.82, ya - 0.015, ya + 0.01, z + 0.05, z + 2.1, "vidrio_oscuro")                       # puertas corredizas de popa
        for sx in (-1, 1):
            D.cilindro(sx * (w - 0.1), ya - 2.8 + i * 0.5, z - 0.02, z + 2.16, 0.055, "acero", seg=8, tapas=False)
        if i < 2:                                                                                                    # baranda de la cubierta de arriba
            sig = pisos[i + 1]; borde = [p for p in ala if p[1] < sig[1] + 1.2]; zz = z + 2.42
            mitad = [p for p in ala[:6]]
            for (xa, yya), (xb, yyb) in list(zip(mitad, mitad[1:])) + [((-mitad[0][0], mitad[0][1]), mitad[0])]:
                for s2 in ((1, -1) if xa * xb > 0 else (1,)):
                    for h, r in ((0.98, 0.028), (0.5, 0.012)):
                        _vara(D, (s2 * xa, yya, zz + h), (s2 * xb, yyb, zz + h), r, "acero")
                    _vara(D, (s2 * xb, yyb, zz), (s2 * xb, yyb, zz + 1.0), 0.02, "acero")
    # ── Vida a bordo ──
    zc = 1.94
    K.sofa(D, 0, -18.3, zc, largo=4.6, rz=0, tela="tela_blanca", base="teca", cojines=("tela_turquesa", "tela_arena"))
    K.mesa_centro(D, 0, -16.6, zc, 1.8, 0.8, mat="teca")
    for sx in (-1, 1):
        K.sillon(D, sx * 1.9, -15.6, zc, rz=K.PI + sx * 0.5, tela="tela_blanca", madera="teca")
        K.camastro(D, sx * 0.9, -9.6, 4.42 + 0.0, rz=K.PI, toalla=True)
    K.camastro(D, -1.0, -6.6, 9.38, rz=K.PI); K.camastro(D, 1.0, -6.6, 9.38, rz=K.PI)
    K.jacuzzi(D, 0, 11.3, 2.35, r=1.15, alto=0.5, prof=0.4)
    D.caja(-1.5, 1.5, 12.8, 14.2, 2.4, 2.85, "tela_blanca", suave=True)
    # Baranda de proa, molinete, plataforma de baño, arco de radar, domos y antena
    prev = None
    for k in range(14, N):
        x, y, z = der[k]
        if prev:
            for sg in (1, -1):
                for h, r in ((0.72, 0.026), (0.36, 0.012)):
                    _vara(D, (sg * prev[0], prev[1], prev[2] + h), (sg * x, y, z + h), r, "acero")
                _vara(D, (sg * x, y, z), (sg * x, y, z + 0.72), 0.018, "acero")
        prev = (x, y, z)
    B.caja(-3.3, 3.3, -21.7, -19.95, 0.35, 0.55, "deck"); B.caja(-3.3, 3.3, -21.7, -19.95, 0.05, 0.35, "casco", sin="Z")
    for sx in (-1, 1):
        for q in range(5):
            D.caja(sx * 2.9 - 0.45, sx * 2.9 + 0.45, -20.0 + q * 0.3, -19.7 + q * 0.3, 0.55 + q * 0.27, 0.62 + q * 0.27, "teca")
        _vara(B, (sx * 1.9, -3.4, 9.3), (sx * 1.35, -2.4, 10.9), 0.17, "casco"); K.tubo_perfil(D, sx * 1.0, -2.3, 10.96, 0.86, 0.44, [(0, 0.62), (0.12, 0.92), (0.35, 1.0), (0.6, 0.93), (0.82, 0.66), (0.95, 0.3), (1.0, 0.02)], "casco")
    B.caja(-1.6, 1.6, -2.9, -1.9, 10.8, 10.98, "casco")
    _vara(D, (0, -2.4, 10.9), (0, -2.7, 13.4), 0.045, "casco"); D.caja(-0.9, 0.9, -2.55, -2.35, 11.7, 11.82, "casco")
    K.frente(D, -2.6, 2.6, -20.02, 1.0, 1.06, "luz_indirecta")
    return B, D
