# RLR · Isla La Encantada — Ricardo López Reyero
# Arquitectura del resort: tropical contemporánea (losas blancas en voladizo, cristal de piso a techo,
# teca, piedra y techos de palma). Cada función devuelve (base, detalle): «base» se ve desde lejos;
# «detalle» (muebles, montantes) sólo se dibuja de cerca. Frente = +Y. Origen en el suelo, al centro.
import math

from base import Pieza
import kit as K

_RLR = "Ricardo López Reyero"


def _par(nombre):
    return Pieza(nombre + "__base"), Pieza(nombre + "__det")


# ── Villa de lujo con alberca infinita (80 en la isla) ──────────────────────────────────────
def villa():
    B, D = _par("villa")
    z = 0.45
    pool = (-8.0, 4.5, 4.0, 11.0)
    K.podio(B, -13, 13, -9.5, 11, z, hueco=pool)
    K.alberca(B, *pool, z)
    # Planta baja: sala-comedor de cristal
    t = 3.55
    B.caja(-9.5, 9.5, -8.0, 0.5, z - 0.02, z + 0.02, "duela")
    B.caja(-9.5, -1.0, -8.0, -7.7, z, t, "estuco"); B.caja(1.0, 9.5, -8.0, -7.7, z, t, "estuco")
    B.caja(-1.0, 1.0, -8.0, -7.7, 2.75, t, "estuco")
    B.caja(-9.8, -9.5, -8.0, 0.5, z, t, "piedra_muro")
    B.caja(9.5, 9.8, -8.0, 0.5, z, t, "estuco")
    K.cristal(B, D, -9.5, 2.0, 0.5, z, t)
    K.cristal(B, D, 4.2, 9.5, 0.5, z, t)
    B.caja(-10.9, 10.9, -9.0, 2.6, t, t + 0.34, "estuco")
    B.caja(-10.8, 10.8, 0.6, 2.5, t - 0.03, t, "teca")
    K.plafon(B, -9.5, 9.5, -7.7, 0.5, t, 1.0)
    # Planta alta: suite principal con balcón
    t2 = 6.95
    B.caja(-9.5, 2.0, -8.0, -7.7, t + 0.34, t2, "estuco")
    B.caja(-9.8, -9.5, -8.0, -1.5, t + 0.34, t2, "piedra_muro")
    K.celosia(D, -8.0, -1.5, 2.0, t + 0.34, t2, eje="y")
    B.caja(1.95, 2.05, -8.0, -1.5, t + 0.34, t2, "estuco")
    K.cristal(B, D, -9.5, 2.0, -1.5, t + 0.34, t2)
    B.caja(-10.6, 3.2, -8.8, 0.4, t2, t2 + 0.3, "estuco")
    B.caja(-10.5, 3.1, -1.4, 0.3, t2 - 0.03, t2, "teca")
    K.plafon(B, -9.5, 2.0, -7.7, -1.5, t2, 0.8)
    K.baranda(B, -10.8, 2.0, 2.45, t + 0.34)
    K.baranda(B, -1.5, 2.45, 2.0, t + 0.34, eje="y")
    K.cama_king(D, -4.5, -5.8, t + 0.34)
    # Terraza: deck de teca, camastros, pérgola-comedor
    B.caja(5.2, 12.8, 1.2, 10.8, z, z + 0.04, "deck")
    for i in range(3):
        K.camastro(D, 6.6 + i * 2.2, 7.6, z + 0.04, rz=math.pi)
    K.sombrilla(D, 7.7, 6.2, z + 0.04)
    K.sombrilla(D, 10.9, 6.2, z + 0.04, tela="tela_arena")
    K.pergola(B, -12.6, -8.9, 4.0, 10.2, z, z + 2.7)
    D.caja(-11.6, -9.9, 5.0, 9.2, z + 0.71, z + 0.75, "madera_oscura")
    for yy in (5.2, 9.0):
        D.caja(-11.4, -11.3, yy - 0.05, yy + 0.05, z, z + 0.71, "madera_oscura"); D.caja(-10.2, -10.1, yy - 0.05, yy + 0.05, z, z + 0.71, "madera_oscura")
    for i in range(4):
        K.silla(D, -12.1, 5.6 + i * 1.0, z, rz=-math.pi / 2); K.silla(D, -9.4, 5.6 + i * 1.0, z, rz=math.pi / 2)
    # Interior
    K.sofa(D, -4.5, -3.2, z, largo=3.2); K.sofa(D, -7.6, -0.9, z, largo=2.2, rz=-math.pi / 2)
    K.mesa_centro(D, -4.5, -1.3, z, 1.5, 0.8)
    D.caja(3.0, 8.5, -6.8, -5.6, z, z + 0.92, "marmol"); D.caja(2.6, 8.9, -7.68, -7.3, z, z + 2.4, "teca")
    D.caja(4.0, 7.6, -3.6, -2.5, z + 0.71, z + 0.75, "madera_oscura"); D.caja(5.6, 6.0, -3.2, -2.9, z, z + 0.71, "madera_oscura")
    for i in range(3):
        K.silla(D, 4.6 + i * 1.2, -4.0, z); K.silla(D, 4.6 + i * 1.2, -2.1, z, rz=math.pi)
    for i in range(3):
        D.esfera(5.0 + i * 0.9, -3.05, 2.6 - (i % 2) * 0.25, 0.13, "luz_calida", sub=1)
    # Entrada trasera y jardineras
    K.escalones(B, -2.0, 2.0, -9.5, z, 3)
    K.jardinera(B, -13, -9.9, -9.5, -8.6, z, planta="hoja_clara"); K.jardinera(B, 9.9, 13, -9.5, -8.6, z, planta="flor_buganvilia")
    K.jardinera(B, 12.2, 13.0, -8.4, 1.0, z, planta="hoja")
    return B, D


# ── Ala del hotel: 4 pisos × 10 habitaciones = 40 (20 alas = 800 habitaciones) ──────────────
def ala():
    B, D = _par("ala")
    L, mod, pisos, hp = 25.0, 5.0, 4, 3.3
    z0 = 0.5
    B.caja(-L - 3.6, L + 3.6, -9.4, 6.0, -3.0, z0 - 0.12, "piedra_muro")
    B.caja(-L - 3.7, L + 3.7, -9.5, 6.1, z0 - 0.12, z0, "travertino")
    for p in range(pisos):
        z = z0 + p * hp
        if p:
            B.caja(-L - 0.2, L + 0.2, -9.2, 5.75, z - 0.30, z, "estuco")
            B.caja(-L, L, 3.05, 5.7, z - 0.33, z - 0.30, "teca")
        B.caja(-L, L, -7.0, -6.8, z, z + hp - 0.3, "estuco")                      # muro del pasillo
        B.caja(-L, L, -6.8, -6.75, z, z + hp - 0.3, "interior")
        B.caja(-L, L, 2.98, 3.02, z, z + hp - 0.3, "vidrio")                       # frente de cristal
        K.baranda(B, -L, L, 5.65, z)
        K.baranda(B, -L, L, -9.1, z, alto=1.0)
        K.plafon(B, -L, L, -6.8, 3.0, z + hp - 0.3, 0.9)
        for i in range(int(2 * L / mod) + 1):
            x = -L + i * mod
            B.caja(x - 0.11, x + 0.11, -7.0, 5.4, z, z + hp - 0.3, "estuco")       # muro entre habitaciones
            if i < int(2 * L / mod):
                D.caja(x + 2.47, x + 2.53, 2.96, 3.04, z, z + hp - 0.3, "negro")
                D.caja(x + 0.2, x + 1.2, 2.86, 2.90, z + 0.05, z + hp - 0.35, "lino")   # cortina recogida
                D.caja(x + 1.2, x + 3.2, -6.7, -4.7, z, z + 0.58, "tela_blanca")      # cama
                D.caja(x + 0.9, x + 3.5, -6.74, -6.66, z, z + 1.3, "teca")
                D.caja(x + 1.2, x + 3.2, -5.2, -4.68, z + 0.58, z + 0.63, "tela_turquesa" if (i + p) % 2 else "tela_coral")
                D.caja(x + 3.4, x + 4.6, 3.6, 4.9, z, z + 0.42, "tela_arena" if (i + p) % 2 else "tela_blanca")   # daybed de terraza
                if (i + p) % 2 == 0:
                    K.jardinera(D, x + 0.3, x + 2.2, 5.0, 5.5, z, 0.45, planta="flor_buganvilia" if (i + p) % 4 == 0 else "hoja_clara")
    zt = z0 + pisos * hp
    B.caja(-L - 1.2, L + 1.2, -9.8, 6.6, zt - 0.30, zt + 0.1, "estuco")
    B.caja(-L - 1.1, L + 1.1, 3.05, 6.5, zt - 0.33, zt - 0.30, "teca")
    # Núcleos de escalera en piedra y terraza-bar con palapa en la azotea
    for s in (-1, 1):
        B.caja(s * L, s * (L + 3.4), -9.2, -1.5, z0, zt + 1.4, "piedra_muro")
        K.celosia(D, -1.5, 5.4, s * (L + 0.2), z0, zt - 0.3, eje="y", paso=0.2)
    B.caja(-9, 9, -6, 3, zt + 0.1, zt + 0.16, "deck")
    for x in (-8, -2.7, 2.7, 8):
        for y in (-5, 2):
            B.cilindro(x, y, zt + 0.1, zt + 3.0, 0.14, "madera_oscura", seg=8)
    K.techo_paja(B, -8, 8, -5, 2, zt + 3.0, 2.6, vuelo=1.4)
    return B, D


# ── Villa Horizonte: la más especial (25 suites, 60 personas, península con vista de 270°) ──
def horizonte():
    B, D = _par("horizonte")
    z = 0.6
    pool = (-20.0, 20.0, 16.0, 28.0)
    K.podio(B, -46, 46, -30, 40, z, hueco=pool, fondo=-6.0)
    K.alberca(B, *pool, z, prof=1.4)
    # Pabellón central monumental (doble altura) y suite del anfitrión arriba
    t = 8.2
    B.caja(-16, 16, -22, -2, z - 0.02, z + 0.02, "marmol")
    B.caja(-16, -3, -22.3, -22, z, t, "piedra_muro"); B.caja(3, 16, -22.3, -22, z, t, "piedra_muro"); B.caja(-3, 3, -22.3, -22, 4.2, t, "piedra_muro")
    K.cristal(B, D, -16, -3, -2, z, t, paso=3.2); K.cristal(B, D, 3, 16, -2, z, t, paso=3.2)
    K.cristal(B, D, -22, -2, -16, z, t, eje="y", paso=4); K.cristal(B, D, -22, -2, 16, z, t, eje="y", paso=4)
    for x in (-16, -8, 8, 16):
        B.caja(x - 0.35, x + 0.35, -2.35, -1.65, z, t, "piedra_muro")
    B.caja(-21, 21, -24.5, 3.5, t, t + 0.5, "estuco")
    B.caja(-20.8, 20.8, -1.6, 3.3, t - 0.04, t, "teca")
    K.plafon(B, -16, 16, -22, -2, t, 2.0)
    t2 = 12.4
    B.caja(-11, 11, -20, -19.7, t + 0.5, t2, "estuco")
    B.caja(-11.3, -11, -20, -6, t + 0.5, t2, "piedra_muro"); B.caja(11, 11.3, -20, -6, t + 0.5, t2, "piedra_muro")
    K.cristal(B, D, -11, 11, -6, t + 0.5, t2, paso=2.75)
    B.caja(-13.5, 13.5, -21.5, -2.5, t2, t2 + 0.4, "estuco")
    B.caja(-13.3, 13.3, -5.8, -2.7, t2 - 0.04, t2, "teca")
    K.plafon(B, -11, 11, -19.7, -6, t2, 1.2)
    K.baranda(B, -20.8, 20.8, 3.3, t + 0.5); K.baranda(B, -2, 3.3, -20.8, t + 0.5, eje="y"); K.baranda(B, -2, 3.3, 20.8, t + 0.5, eje="y")
    K.cama_king(D, 0, -17.5, t + 0.5)
    B.caja(13.5, 19.5, -4.5, 1.5, t + 0.5, t + 0.54, "deck")
    # Dos alas de suites: 3 niveles × 4 crujías por ala = 24 suites
    for s in (-1, 1):
        mB, mD = B.inicio(), D.inicio()
        hp, bay = 3.6, 7.0
        for p in range(3):
            zz = z + p * hp
            y0 = -9.0 + p * 2.2                                   # escalonado: cada nivel se remete
            B.caja(0, 4 * bay, y0 - 0.2, 5.8 - 0.0, zz - 0.3 if p else zz - 0.02, zz, "estuco" if p else "travertino")
            B.caja(0, 4 * bay, y0 - 0.2, y0, zz, zz + hp - 0.3, "estuco")
            B.caja(0, 4 * bay, y0, y0 + 0.05, zz, zz + hp - 0.3, "interior")
            K.cristal(B, D, 0, 4 * bay, 2.0, zz, zz + hp - 0.3, paso=3.5)
            K.baranda(B, 0, 4 * bay, 5.7, zz)
            K.plafon(B, 0, 4 * bay, y0, 2.0, zz + hp - 0.3, 0.9)
            for i in range(5):
                B.caja(i * bay - 0.14, i * bay + 0.14, y0 - 0.2, 5.4, zz, zz + hp - 0.3, "piedra_muro" if i in (0, 4) else "estuco")
            for i in range(4):
                D.caja(i * bay + 2.3, i * bay + 4.5, y0 + 0.1, y0 + 2.3, zz, zz + 0.58, "tela_blanca")
                D.caja(i * bay + 2.0, i * bay + 4.8, y0 + 0.05, y0 + 0.14, zz, zz + 1.3, "teca")
                D.caja(i * bay + 4.6, i * bay + 6.5, 3.0, 5.0, zz - 0.0, zz + 0.4, "tela_arena")
                K.jardinera(D, i * bay + 0.4, i * bay + 2.6, 5.0, 5.55, zz, 0.45, planta="flor_blanca" if (i + p) % 2 else "hoja")
        zz = z + 3 * hp
        B.caja(-1.0, 4 * bay + 1.0, -9.0 + 3 * 2.2 - 1.0, 6.8, zz - 0.3, zz + 0.1, "estuco")
        B.caja(-0.9, 4 * bay + 0.9, 2.1, 6.7, zz - 0.34, zz - 0.3, "teca")
        B.mueve_desde(mB, (17.5, -14.0, 0), math.radians(-24)); D.mueve_desde(mD, (17.5, -14.0, 0), math.radians(-24))
        if s < 0:                                               # el ala poniente es el espejo de la oriente
            import bmesh
            for PP, vs in ((B, mB), (D, mD)):
                bmesh.ops.scale(PP.bm, vec=(-1, 1, 1), verts=vs)
                bmesh.ops.reverse_faces(PP.bm, faces=list({f for v in vs for f in v.link_faces}))
    # Terraza: camastros, jacuzzi para 20, sala hundida con fuego, mesa de gala para 60
    for i in range(10):
        K.camastro(D, -18 + i * 4.0, 12.6, z, rz=math.pi)
        if i % 2 == 0:
            K.sombrilla(D, -16 + i * 4.0, 11.2, z, r=1.8)
    B.cilindro(-29, 22, z - 1.0, z + 0.45, 4.4, "piedra_muro", seg=28)
    B.cilindro(-29, 22, z + 0.38, z + 0.40, 3.9, "agua_alberca", seg=28)
    B.cilindro(29, 22, z, z + 0.45, 4.6, "piedra_muro", seg=28)
    B.cilindro(29, 22, z + 0.05, z + 0.47, 3.9, "tela_arena", seg=28)
    B.cilindro(29, 22, z + 0.06, z + 0.48, 3.0, "travertino", seg=28)
    K.brasero(B, 29, 22, z + 0.06, 0.9)
    D.caja(-15, 15, 33.2, 34.6, z + 0.71, z + 0.76, "tela_blanca")
    D.caja(-14.8, 14.8, 33.4, 34.4, z, z + 0.71, "madera_oscura")
    for i in range(30):
        x = -14.5 + i * 1.0
        K.silla(D, x, 32.7, z); K.silla(D, x, 35.1, z, rz=math.pi)
        if i % 3 == 1:
            D.cilindro(x, 33.9, z + 0.76, z + 0.9, 0.035, "luz_vela", seg=6)
    for x in (-40, -30, 30, 40):
        K.brasero(B, x, 37.5, z, 0.5)
    for x in range(-44, 45, 8):
        K.jardinera(B, x - 1.5, x + 1.5, -29.6, -28.8, z, 0.5, planta="hoja" if x % 16 else "flor_buganvilia")
    K.baranda(B, -46, -22, 39.9, z); K.baranda(B, 22, 46, 39.9, z)
    K.baranda(B, 28, 39.9, -46, z, eje="y"); K.baranda(B, 28, 39.9, 46, z, eje="y")
    K.escalones(B, -4, 4, -30, z, 4)
    # Interior del pabellón: salas y candiles
    for x in (-9, 9):
        K.sofa(D, x, -14, z, largo=4.0); K.sofa(D, x, -8.5, z, largo=4.0, rz=math.pi); K.mesa_centro(D, x, -11.2, z, 2.0, 1.1)
    for i in range(7):
        for j in range(2):
            D.esfera(-9 + i * 3, -14 + j * 5, 6.4 - ((i + j) % 3) * 0.5, 0.22, "luz_calida", sub=1)
    return B, D


# ── Lobby: gran palapa abierta con espejo de agua ───────────────────────────────────────────
def lobby():
    B, D = _par("lobby")
    z = 0.6
    espejo = (-2.5, 2.5, 2.0, 15.0)
    K.podio(B, -32, 32, -15, 16, z, hueco=espejo, piso="caliza")
    K.alberca(B, *espejo, z, prof=0.35, luz=False)
    for x in (-15, -9, 9, 15):
        for y in (-10, -3.3, 3.3, 10):
            B.cilindro(x, y, z, 7.0, 0.32, "madera_oscura", seg=12)
            B.cilindro(x, y, z, z + 0.6, 0.48, "piedra_muro", seg=12)
    K.techo_paja(B, -16, 16, -11, 11, 7.0, 8.5, vuelo=3.0, cumbrera=0.7)
    B.caja(-7, 7, -12.4, -12.0, z, 5.2, "piedra_muro")
    D.caja(-5, 5, -10.6, -9.6, z, z + 1.08, "marmol"); D.caja(-5.1, 5.1, -10.7, -9.5, z + 1.08, z + 1.12, "teca")
    D.caja(-4.5, 4.5, -11.95, -11.9, 2.4, 4.4, "bronce")
    for x in (-10.5, 10.5):
        K.sofa(D, x, -4.5, z, largo=3.2); K.sofa(D, x, 0.8, z, largo=3.2, rz=math.pi); K.mesa_centro(D, x, -1.8, z, 1.6, 0.9)
        K.sofa(D, x, 6.0, z, largo=2.6, rz=math.pi / 2 if x < 0 else -math.pi / 2)
    for i in range(5):
        for j in range(3):
            D.cilindro(-12 + i * 6, -7 + j * 7, 5.0, 5.5, 0.28, "luz_calida", seg=10, r2=0.18)
            D.cilindro(-12 + i * 6, -7 + j * 7, 5.5, 9.0, 0.012, "negro", seg=4)
    # Alas bajas: concierge y boutique
    for s in (-1, 1):
        x0, x1 = (19.5, 31) if s > 0 else (-31, -19.5)
        B.caja(x0, x1, -12, -11.7, z, 4.2, "estuco"); B.caja(x0 if s > 0 else x1 - 0.3, x0 + 0.3 if s > 0 else x1, -12, 4, z, 4.2, "estuco_arena")
        K.cristal(B, D, x0, x1, 4.0, z, 4.2)
        B.caja(x0 - 1.2, x1 + 1.2, -13, 6.5, 4.2, 4.55, "estuco"); B.caja(x0 - 1.1, x1 + 1.1, 4.1, 6.4, 4.16, 4.2, "teca")
        K.plafon(B, x0, x1, -11.7, 4.0, 4.2, 0.8)
    K.escalones(B, -6, 6, -15, z, 4); K.escalones(B, -6, 6, 16, z, 4, dir_y=1)
    for x in (-30, -24, 24, 30):
        K.jardinera(B, x - 2, x + 2, 14.6, 15.6, z, 0.55, planta="hoja_clara")
    return B, D


# ── Alberca principal de 48 × 20 m con bar dentro del agua ──────────────────────────────────
def alberca():
    B, D = _par("alberca")
    z = 0.5
    pool = (-26.0, 22.0, -9.0, 11.0)
    K.podio(B, -38, 38, -21, 22, z, hueco=pool)
    K.alberca(B, *pool, z)
    B.caja(-26, 22, 7.5, 11, z - 1.35, z - 0.32, "mosaico")                         # asoleadero dentro del agua
    # Isla-bar
    B.cilindro(-13, 0, z - 1.35, z + 0.75, 3.0, "piedra_muro", seg=24)
    B.cilindro(-13, 0, z + 0.75, z + 0.80, 3.3, "teca", seg=24)
    for i in range(6):
        a = i * math.pi / 3
        B.cilindro(-13 + 2.6 * math.cos(a), 2.6 * math.sin(a), z + 0.8, z + 3.3, 0.09, "madera_oscura", seg=8)
    B.cilindro(-13, 0, z + 3.3, z + 5.6, 4.4, "paja", seg=16, r2=0.1, tapas=False)
    B.cilindro(-13, 0, z + 3.1, z + 3.3, 4.5, "paja_borde", seg=16, r2=4.4, tapas=False)
    for i in range(10):
        a = i * math.pi / 5
        D.cilindro(-13 + 3.8 * math.cos(a), 3.8 * math.sin(a), z - 1.35, z - 0.45, 0.18, "piedra_muro", seg=8)
    # Jacuzzi
    B.cilindro(29, 3, z - 0.9, z + 0.4, 3.6, "piedra_muro", seg=24); B.cilindro(29, 3, z + 0.33, z + 0.35, 3.1, "agua_alberca", seg=24)
    # Camastros y sombrillas a los dos lados largos
    for i in range(14):
        x = -24 + i * 3.4
        K.camastro(D, x, -12.2, z, rz=0.0); K.camastro(D, x + 1.0, -12.2, z, rz=0.0)
        K.camastro(D, x, 14.6, z, rz=math.pi); K.camastro(D, x + 1.0, 14.6, z, rz=math.pi)
        if i % 2 == 0:
            K.sombrilla(D, x + 0.5, -13.8, z, r=1.9); K.sombrilla(D, x + 0.5, 16.2, z, r=1.9, tela="tela_arena")
    # Bar de alberca con pérgola
    K.pergola(B, -36.5, -29.5, -8, 8, z, z + 3.0)
    D.caja(-35.5, -34.5, -6, 6, z, z + 1.08, "piedra_muro"); D.caja(-35.7, -34.3, -6.1, 6.1, z + 1.08, z + 1.13, "teca")
    for i in range(6):
        D.cilindro(-33.7, -5 + i * 2, z, z + 0.75, 0.16, "teca", seg=8)
    for x in (-36, -18, 0, 18, 36):
        K.jardinera(B, x - 2, x + 2, -20.8, -19.8, z, 0.55, planta="hoja" if x else "flor_buganvilia")
        K.jardinera(B, x - 2, x + 2, 20.8, 21.8, z, 0.55, planta="hoja_clara")
    K.escalones(B, -5, 5, -21, z, 3); K.escalones(B, -5, 5, 22, z, 3, dir_y=1)
    return B, D


# ── Restaurante principal: salón de doble altura y terrazas en abanico hacia el atardecer ───
def restaurante():
    B, D = _par("restaurante")
    z = 2.4                       # el salón queda alto: las tres terrazas bajan 0.9 m cada una hasta el jardín

    def arco(r, a0=0.0, a1=math.pi, n=28, cy=-2.0):
        return [(r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]

    for k, (r, zz) in enumerate(((52, z - 1.8), (43, z - 0.9), (33, z))):
        B.poligono(arco(r), zz - 6.0, zz - 0.12, "piedra_muro")
        B.poligono(arco(r + 0.15), zz - 0.12, zz, "travertino" if k < 2 else "deck")
    B.caja(-34, 34, -24, -2, -6.0, z - 0.12, "piedra_muro"); B.caja(-34.1, 34.1, -24.1, -1.9, z - 0.12, z, "travertino")
    t = 8.4
    B.caja(-24, -2.5, -20.3, -20, z, t, "piedra_muro"); B.caja(2.5, 24, -20.3, -20, z, t, "piedra_muro"); B.caja(-2.5, 2.5, -20.3, -20, 3.6, t, "piedra_muro")
    B.caja(-24.3, -24, -20, -2, z, t, "piedra_muro"); B.caja(24, 24.3, -20, -2, z, t, "piedra_muro")
    for i, x in enumerate((-24, -14.4, -4.8, 4.8, 14.4, 24)):
        B.caja(x - 0.3, x + 0.3, -2.3, -1.7, z, t, "teca")
        if i < 5 and i != 2:
            K.cristal(B, D, x + 0.3, x + 9.3, -2.0, z, t, paso=3.0)
    B.caja(-28, 28, -22.5, 4.5, t, t + 0.55, "estuco"); B.caja(-27.8, 27.8, -1.6, 4.3, t - 0.04, t, "teca")
    K.plafon(B, -24, 24, -20, -2, t, 2.5)
    # Barra semicircular y cocina a la vista
    B.poligono(arco(4.6, 0, math.pi, 16, cy=-19.5), z, z + 1.1, "marmol")
    D.poligono(arco(4.9, 0, math.pi, 16, cy=-19.5), z + 1.1, z + 1.15, "teca")
    D.caja(-3.5, 3.5, -19.95, -19.6, z, z + 3.2, "bronce")
    for i in range(9):
        a = math.pi * (i + 0.5) / 9
        D.cilindro(5.7 * math.cos(a), -19.5 + 5.7 * math.sin(a), z, z + 0.78, 0.17, "teca", seg=8)
    # Mesas: salón y tres terrazas (120–150 comensales)
    for x in range(-20, 21, 5):
        for y in (-15.5, -11, -6.5):
            if abs(x) < 7 and y < -12:
                continue
            K.mesa_redonda(D, x, y, z, sillas=4 if (x + int(y)) % 2 else 2)
    for r, zz, n in ((28.5, z, 13), (38.5, z - 0.9, 17), (47.5, z - 1.8, 21)):
        for i in range(n):
            a = math.pi * (i + 0.5) / n
            K.mesa_redonda(D, r * math.cos(a), -2 + r * math.sin(a), zz, sillas=2 if i % 3 else 4)
    for r, zz in ((52, z - 1.8),):
        pts = arco(r - 0.1, n=28)
        for (xa, ya), (xb, yb) in zip(pts[:-1], pts[1:]):
            cx, cy, ang = (xa + xb) / 2, (ya + yb) / 2, math.atan2(yb - ya, xb - xa)
            l = math.hypot(xb - xa, yb - ya) / 2
            D.caja(cx - l, cx + l, cy - 0.01, cy + 0.01, zz + 0.05, zz + 1.05, "vidrio_baranda", rz=ang)
    for i in range(9):
        for j in range(3):
            D.esfera(-20 + i * 5, -17 + j * 6, 6.6 - ((i + j) % 3) * 0.6, 0.2, "luz_calida", sub=1)
    for a in (0.5, 1.2, math.pi - 1.2, math.pi - 0.5):
        K.brasero(B, 49.5 * math.cos(a), -2 + 49.5 * math.sin(a), z - 1.8, 0.55)
    K.escalones(B, -4, 4, -24, z, 16)
    for r, zz, n in ((33.1, z, 6), (43.1, z - 0.9, 6), (52.1, z - 1.8, 4)):      # escalinatas entre terrazas
        K.escalones(B, -2.5, 2.5, -2 + r, zz, n, dir_y=1)
    return B, D


# ── Suite Retorno 100: 100 m² + terraza con alberca de inmersión (se puede entrar) ──────────
def suite():
    B, D = _par("suite")
    z = 0.45
    pool = (2.2, 5.8, 5.2, 8.0)
    K.podio(B, -7.2, 7.2, -5.6, 8.0, z, hueco=pool)
    K.alberca(B, *pool, z, prof=1.1)
    t = 3.5
    B.caja(-6.25, 6.25, -5, 3, z - 0.02, z + 0.02, "duela")
    B.caja(-6.25, -4.6, -5.2, -5, z, t, "estuco"); B.caja(-3.5, 6.25, -5.2, -5, z, t, "estuco"); B.caja(-4.6, -3.5, -5.2, -5, 2.6, t, "estuco")
    B.caja(-6.45, -6.25, -5.2, 3, z, t, "piedra_muro"); B.caja(6.25, 6.45, -5.2, 3, z, t, "estuco")
    K.cristal(B, D, -6.25, -1.2, 3.0, z, t); K.cristal(B, D, 1.2, 6.25, 3.0, z, t)
    B.caja(-7.6, 7.6, -6.2, 5.2, t, t + 0.32, "estuco"); B.caja(-7.5, 7.5, 3.1, 5.1, t - 0.03, t, "teca")
    K.plafon(B, -6.25, 6.25, -5, 3, t, 1.0)
    # Baño (fondo derecho): doble lavabo a 88 cm, regadera de lluvia 1.0 × 1.4, tina y WC
    B.caja(1.4, 1.5, -5, -1.2, z, t, "estuco"); B.caja(1.4, 4.4, -1.3, -1.2, z, t, "estuco")
    B.caja(1.5, 6.25, -5, -1.3, z + 0.02, z + 0.03, "marmol")
    D.caja(1.7, 4.1, -4.95, -4.4, z + 0.60, z + 0.88, "marmol"); D.caja(1.8, 4.0, -4.9, -4.45, z + 0.2, z + 0.6, "teca")
    for x in (2.5, 3.3):
        D.cilindro(x, -4.67, z + 0.88, z + 0.98, 0.2, "ceramica", seg=14, r2=0.23)
    D.caja(1.9, 3.9, -4.99, -4.97, z + 1.1, z + 2.2, "espejo")
    D.caja(5.2, 5.22, -5, -3.6, z, z + 2.2, "vidrio_baranda"); D.caja(5.2, 6.2, -3.6, -3.58, z, z + 2.2, "vidrio_baranda")
    D.cilindro(5.75, -4.3, t - 0.25, t - 0.22, 0.15, "acero", seg=14)
    D.caja(4.6, 6.1, -3.1, -1.5, z + 0.1, z + 0.62, "ceramica"); D.caja(4.7, 6.0, -3.0, -1.6, z + 0.58, z + 0.63, "agua_alberca")
    D.caja(1.7, 2.1, -2.2, -1.5, z, z + 0.43, "ceramica")
    # Recámara y sala
    K.cama_king(D, 2.6, 1.2, z, rz=math.pi)
    K.sofa(D, -3.4, -2.6, z, largo=2.8); K.mesa_centro(D, -3.4, -0.9, z, 1.3, 0.7)
    D.caja(-6.2, -5.7, -1.5, 1.5, z, z + 0.5, "madera_oscura"); D.caja(-6.22, -6.18, -1.2, 1.2, z + 0.9, z + 1.7, "negro")
    D.caja(-5.2, -1.6, -3.6, 0.2, z + 0.02, z + 0.035, "tela_arena")
    D.caja(-2.4, -0.8, -4.9, -4.3, z, z + 2.3, "teca")
    # Terraza: camastros, daybed y pérgola
    B.caja(-7.2, 1.8, 3.2, 8.0, z, z + 0.04, "deck")
    K.camastro(D, -5.6, 5.8, z + 0.04, rz=math.pi); K.camastro(D, -4.2, 5.8, z + 0.04, rz=math.pi)
    D.caja(-2.2, 0.2, 4.2, 6.2, z + 0.04, z + 0.42, "tela_blanca"); D.caja(-2.2, 0.2, 4.2, 4.5, z + 0.42, z + 0.8, "tela_arena")
    K.sombrilla(D, -4.9, 4.3, z + 0.04)
    K.escalones(B, -5.2, -2.9, -5.6, z, 3)
    K.jardinera(B, -7.2, -5.6, -5.6, -4.9, z, planta="hoja_clara"); K.jardinera(B, 0.5, 7.2, -5.9, -5.3, z, planta="flor_buganvilia")
    return B, D


# ── Piezas menores ──────────────────────────────────────────────────────────────────────────
def tienda():
    B, D = _par("tienda")
    z = 0.3
    B.caja(-7, 7, -5, 5.6, -2, z, "travertino")
    B.caja(-6, 6, -4.2, -4, z, 3.6, "estuco"); B.caja(-6.2, -6, -4.2, 3, z, 3.6, "estuco_arena"); B.caja(6, 6.2, -4.2, 3, z, 3.6, "estuco_arena")
    K.cristal(B, D, -6, -1, 3, z, 3.6); K.cristal(B, D, 1, 6, 3, z, 3.6)
    B.caja(-7.2, 7.2, -5, 5.2, 3.6, 3.9, "estuco"); B.caja(-7.1, 7.1, 3.1, 5.1, 3.56, 3.6, "teca")
    K.plafon(B, -6, 6, -4, 3, 3.6, 0.6)
    for x in (-4, -1.5, 1.5, 4):
        D.caja(x - 0.6, x + 0.6, -3.6, -2.8, z, z + 1.0, "madera_clara"); D.caja(x - 0.5, x + 0.5, -3.5, -2.9, z + 1.0, z + 1.25, ("tela_turquesa", "tela_coral", "tela_arena", "tela_blanca")[int(x) % 4])
    D.caja(-3, 3, -0.6, 0.6, z, z + 0.85, "madera_clara")
    return B, D


def spa():
    B, D = _par("spa")
    z = 0.5
    espejo = (-5.0, 5.0, 3.0, 11.0)
    K.podio(B, -22, 22, -14, 14, z, hueco=espejo, piso="caliza")
    K.alberca(B, *espejo, z, prof=0.4, luz=False)
    for s in (-1, 1):
        x0, x1 = (8, 20) if s > 0 else (-20, -8)
        B.caja(x0, x1, -11, -10.8, z, 3.8, "estuco_arena"); B.caja(x0, x1, 10.8, 11, z, 3.8, "estuco_arena")
        B.caja(x1 - 0.2 if s > 0 else x0, x1 if s > 0 else x0 + 0.2, -11, 11, z, 3.8, "piedra_muro")
        K.celosia(D, -10.8, 10.8, x0 if s > 0 else x1, z, 3.8, eje="y", paso=0.22)
        B.caja(x0 - 1.3, x1 + 1.0, -12, 12, 3.8, 4.1, "estuco")
        K.plafon(B, x0, x1, -10.8, 10.8, 3.8, 1.0)
    for x in (-6, 6):
        for y in (-9, -3):
            B.cilindro(x, y, z, 5.0, 0.22, "madera_oscura", seg=10)
    K.techo_paja(B, -6.5, 6.5, -9.5, -2.5, 5.0, 4.2, vuelo=1.8)
    D.caja(-3, 3, -8.5, -7.6, z, z + 1.05, "marmol")
    for x in (-3.4, 3.4):
        K.sofa(D, x, -4.4, z, largo=2.2, rz=math.pi)
    for x in (-16, 16):
        K.jardinera(B, x - 3, x + 3, 12.4, 13.4, z, 0.5, planta="flor_blanca")
    K.escalones(B, -4, 4, -14, z, 3)
    return B, D


def cabina_spa():
    B, D = _par("cabina_spa")
    z = 0.4
    B.caja(-3.6, 3.6, -3.2, 4.2, -2, z, "deck")
    B.caja(-3, 3, -2.7, -2.5, z, 2.9, "estuco_arena"); B.caja(-3.2, -3, -2.7, 2.5, z, 2.9, "estuco_arena"); B.caja(3, 3.2, -2.7, 2.5, z, 2.9, "estuco_arena")
    K.celosia(D, -3, -0.9, 2.5, z, 2.9, paso=0.18); K.celosia(D, 0.9, 3, 2.5, z, 2.9, paso=0.18)
    K.techo_paja(B, -3.2, 3.2, -2.7, 2.7, 2.9, 2.6, vuelo=0.9)
    D.caja(-0.4, 0.4, -1.4, 0.6, z + 0.55, z + 0.72, "tela_blanca"); D.caja(-0.35, 0.35, -1.3, 0.5, z, z + 0.55, "teca")
    D.esfera(2.2, -1.9, z + 1.4, 0.16, "luz_calida", sub=1)
    return B, D


def club_playa():
    B, D = _par("club_playa")
    z = 0.35
    B.cilindro(0, 0, -2, z, 9.0, "deck", seg=28)
    B.cilindro(0, 0, z, z + 1.08, 3.4, "piedra_muro", seg=24); B.cilindro(0, 0, z + 1.08, z + 1.13, 3.75, "teca", seg=24)
    B.cilindro(0, 0, z, z + 1.3, 2.4, "madera_oscura", seg=16)
    for i in range(8):
        a = i * math.pi / 4
        B.cilindro(6.5 * math.cos(a), 6.5 * math.sin(a), z, z + 3.4, 0.13, "madera_oscura", seg=8)
    B.cilindro(0, 0, z + 3.4, z + 7.2, 8.4, "paja", seg=20, r2=0.15, tapas=False)
    B.cilindro(0, 0, z + 3.15, z + 3.4, 8.55, "paja_borde", seg=20, r2=8.4, tapas=False)
    for i in range(14):
        a = i * 2 * math.pi / 14
        D.cilindro(4.5 * math.cos(a), 4.5 * math.sin(a), z, z + 0.76, 0.17, "teca", seg=8)
    for i in range(6):
        a = i * math.pi / 3
        D.esfera(2.0 * math.cos(a), 2.0 * math.sin(a), z + 2.9, 0.14, "luz_calida", sub=1)
    return B, D


def club_nautico():
    B, D = _par("club_nautico")
    z = 0.5
    K.podio(B, -16, 16, -10, 14, z, piso="deck")
    B.caja(-12, 12, -8, -7.8, z, 7.2, "estuco"); B.caja(-12.2, -12, -8, 2, z, 7.2, "estuco"); B.caja(12, 12.2, -8, 2, z, 7.2, "piedra_muro")
    K.cristal(B, D, -12, 12, 2, z, 3.7, paso=3); B.caja(-13, 13, -9, 5, 3.7, 4.0, "estuco")
    K.cristal(B, D, -12, 12, 2, 4.0, 7.2, paso=3); B.caja(-13.5, 13.5, -9.5, 5.5, 7.2, 7.55, "estuco")
    K.baranda(B, -13, 13, 4.9, 4.0); K.plafon(B, -12, 12, -7.8, 2, 3.7, 1); K.plafon(B, -12, 12, -7.8, 2, 7.2, 1)
    for i in range(5):
        K.mesa_redonda(D, -10 + i * 5, 9, z, sillas=4, mantel=False, vela=False); K.sombrilla(D, -10 + i * 5, 9, z, r=1.7, tela="tela_turquesa" if i % 2 else "tela_blanca")
    return B, D


def staff():
    B, D = _par("staff")
    B.caja(-15, 15, -6, 6, -2, 9.6, "estuco_arena")
    for p in range(3):
        B.caja(-15.4, 15.4, 6, 7.6, p * 3.2 + 3.0, p * 3.2 + 3.2, "concreto")
        B.caja(-14, 14, 5.98, 6.03, p * 3.2 + 0.9, p * 3.2 + 2.4, "vidrio")
    B.caja(-15.6, 15.6, -6.6, 7.8, 9.6, 9.85, "concreto")
    return B, D


def mirador():
    B, D = _par("mirador")
    B.cilindro(0, 0, -8, 0.3, 7.0, "piedra_muro", seg=24); B.cilindro(0, 0, 0.3, 0.38, 7.2, "deck", seg=24)
    for i in range(24):
        a = i * 2 * math.pi / 24
        if abs(((a + math.pi * 1.5) % (2 * math.pi)) - math.pi) < 2.75:
            B.cilindro(6.8 * math.cos(a), 6.8 * math.sin(a), 0.38, 1.45, 0.045, "negro", seg=6)
    B.cilindro(0, 0, 1.40, 1.46, 6.86, "teca", seg=24, tapas=False, r2=6.86)
    D.caja(-2, 2, 3.5, 4.0, 0.38, 0.83, "teca"); D.caja(-0.4, 0.4, -0.4, 0.4, 0.38, 1.2, "piedra_muro"); D.caja(-0.5, 0.5, -0.5, 0.5, 1.2, 1.24, "bronce")
    return B, D


def yate():
    """Súper yate de 40 m (proa hacia +Y)."""
    B, D = _par("yate")
    casco = [(-3.8, -20), (3.8, -20), (4.1, -6), (3.6, 8), (1.9, 16.5), (0, 20), (-1.9, 16.5), (-3.6, 8), (-4.1, -6)]
    B.poligono(casco, -1.2, 2.6, "casco")
    B.poligono([(x * 0.985, y * 0.99) for x, y in casco], -1.25, 0.25, "casco_azul")
    B.poligono([(x * 0.96, y * 0.97) for x, y in casco], 2.6, 2.68, "deck")
    B.poligono([(-3.2, -12), (3.2, -12), (3.3, 2), (2.3, 9.5), (-2.3, 9.5), (-3.3, 2)], 2.68, 5.0, "casco")
    B.poligono([(-3.25, -11.5), (3.25, -11.5), (3.35, 2), (2.4, 9), (-2.4, 9), (-3.35, 2)], 3.4, 4.5, "vidrio_oscuro")
    B.poligono([(-2.7, -9), (2.7, -9), (2.7, 1), (1.8, 6), (-1.8, 6), (-2.7, 1)], 5.0, 7.0, "casco")
    B.poligono([(-2.75, -8.5), (2.75, -8.5), (2.75, 1), (1.85, 5.6), (-1.85, 5.6), (-2.75, 1)], 5.6, 6.6, "vidrio_oscuro")
    B.caja(-3.0, 3.0, -8.5, 3.5, 7.0, 7.12, "casco"); B.cilindro(0, -3, 7.1, 9.4, 0.12, "casco", seg=6)
    B.caja(-1.6, 1.6, -3.6, -2.4, 8.6, 8.8, "casco")
    D.caja(-2.2, 2.2, -18.5, -16.5, 2.68, 3.1, "tela_blanca"); D.caja(-1, 1, -15.5, -14.2, 2.68, 3.4, "teca")
    return B, D


def marina():
    """Muelles de la marina (origen en la orilla; +Y hacia el mar). Los yates se colocan aparte."""
    B, D = _par("marina")
    zt = 1.25
    B.caja(-2.5, 2.5, -14, 150, zt - 0.25, zt, "deck")
    for y in range(-10, 151, 10):
        for x in (-2.3, 2.3):
            B.cilindro(x, y, -8, zt + 0.5, 0.18, "madera_oscura", seg=8)
    for i, y in enumerate((45, 75, 105, 135)):
        for s in (-1, 1):
            B.caja(s * 2.5, s * 34, y - 1.4, y + 1.4, zt - 0.25, zt, "deck")
            for x in range(8, 35, 8):
                B.cilindro(s * x, y - 1.25, -8, zt + 0.5, 0.15, "madera_oscura", seg=8); B.cilindro(s * x, y + 1.25, -8, zt + 0.5, 0.15, "madera_oscura", seg=8)
            for x in range(6, 34, 9):
                K.farol(D, s * x, y + 1.2, zt, alto=2.2)
    return B, D


def pista():
    """Pista de 1,800 × 45 m sobre el mar (a lo largo de Y), plataforma y terminal al centro-oeste."""
    B, D = _par("pista")
    L, A = 900.0, 22.5
    B.caja(-A - 14, A + 14, -L - 40, L + 40, -12, -0.3, "roca_obj")
    B.caja(-A - 6, A + 6, -L - 25, L + 25, -0.3, -0.02, "concreto")
    B.caja(-A, A, -L, L, -0.02, 0.0, "asfalto")
    for y in range(int(-L) + 60, int(L) - 60, 60):
        B.caja(-0.45, 0.45, y, y + 30, 0.0, 0.015, "blanco_pintura")
    for s in (-1, 1):
        B.caja(s * (A - 1.2), s * (A - 0.75), -L + 5, L - 5, 0.0, 0.015, "blanco_pintura")
        for k in range(6):
            B.caja(-A + 3 + k * 6.6, -A + 6 + k * 6.6, s * (L - 40), s * (L - 10), 0.0, 0.015, "blanco_pintura")
        for y in range(int(-L), int(L) + 1, 60):
            D.caja(s * (A + 1) - 0.12, s * (A + 1) + 0.12, y - 0.12, y + 0.12, 0, 0.35, "luz_pista")
    # Plataforma y terminal (lado oeste, hacia la isla)
    B.caja(-A - 110, -A - 6, -60, 60, -12, -0.02, "concreto")
    B.caja(-A - 104, -A - 64, -34, 34, -0.02, 6.5, "estuco"); B.caja(-A - 106, -A - 58, -37, 37, 6.5, 6.9, "estuco")
    B.caja(-A - 64.03, -A - 63.97, -30, 30, 0.4, 5.6, "vidrio"); K.plafon(B, -A - 104, -A - 64, -34, 34, 6.5, 2)
    B.cilindro(-A - 96, 46, 0, 18, 2.6, "estuco", seg=12); B.cilindro(-A - 96, 46, 18, 21, 4.2, "vidrio_oscuro", seg=12); B.cilindro(-A - 96, 46, 21, 21.4, 4.6, "estuco", seg=12)
    return B, D


def avion():
    """Jet privado en plataforma (nariz hacia +Y)."""
    B, D = _par("avion")
    B.cilindro(0, 0, 0, 1, 1.25, "casco", seg=14)
    import bmesh
    from mathutils import Matrix
    B.bm.verts.ensure_lookup_table()
    bmesh.ops.transform(B.bm, matrix=Matrix.Translation((0, 0, 2.2)) @ Matrix.Rotation(math.radians(-90), 4, 'X') @ Matrix.Diagonal((1, 1, 19, 1)) @ Matrix.Translation((0, 0, -0.5)), verts=B.bm.verts[:])
    B.esfera(0, 9.5, 2.2, 1.25, "casco", sy=2.6, sub=2); B.esfera(0, -9.5, 2.3, 1.2, "casco", sy=3.0, sz=0.8, sub=2)
    B.caja(-11, 11, -2.4, 0.6, 1.5, 1.75, "casco"); B.caja(-4.2, 4.2, -12.3, -10.6, 5.6, 5.75, "casco")
    B.caja(-0.14, 0.14, -12.6, -9.4, 2.6, 5.7, "casco")
    for s in (-1, 1):
        B.cilindro(s * 2.3, -6.2, 2.5, 5.3, 0.6, "casco_azul", seg=10)
        D.cilindro(s * 2.6, -0.8, 0, 1.5, 0.1, "acero", seg=6)
    D.cilindro(0, 7.5, 0, 1.2, 0.1, "acero", seg=6)
    return B, D


# ── Mobiliario suelto (se siembra por cientos) ──────────────────────────────────────────────
def camastro():
    B, D = _par("camastro"); K.camastro(B); return B, D


def sombrilla():
    B, D = _par("sombrilla"); K.sombrilla(B, r=1.9); return B, D


def palapa():
    B, D = _par("palapa"); K.palapa(B); return B, D


def farol():
    B, D = _par("farol"); K.farol(B); return B, D


def banca():
    B, D = _par("banca")
    B.caja(-0.9, 0.9, -0.25, 0.25, 0.40, 0.46, "teca"); B.caja(-0.9, 0.9, -0.28, -0.22, 0.46, 0.9, "teca")
    for x in (-0.8, 0.8):
        B.caja(x - 0.04, x + 0.04, -0.25, 0.25, 0, 0.40, "negro")
    return B, D


MODELOS = {f.__name__: f for f in (villa, ala, horizonte, lobby, alberca, restaurante, suite, tienda, spa, cabina_spa, club_playa,
                                   club_nautico, staff, mirador, yate, marina, pista, avion, camastro, sombrilla, palapa, farol, banca)}
BISEL = {"villa": 0.03, "ala": 0.03, "horizonte": 0.04, "lobby": 0.03, "alberca": 0.03, "restaurante": 0.04, "suite": 0.025, "tienda": 0.03,
         "spa": 0.03, "club_nautico": 0.03, "yate": 0.05}


def _variante(nombre, espejo=False, cambia=None):
    """Variante de la villa: en espejo y/o con otra paleta, para que 80 villas no se vean clonadas."""
    def f():
        B, D = villa()
        for P, suf in ((B, "__base"), (D, "__det")):
            P.nombre = nombre + suf
            if espejo:
                P.espejo_x()
            if cambia:
                P.mats = [cambia.get(m, m) for m in P.mats]
        return B, D
    f.__name__ = nombre
    return f


MODELOS["villa_b"] = _variante("villa_b", espejo=True, cambia={"tela_turquesa": "tela_coral", "flor_buganvilia": "flor_blanca"})
MODELOS["villa_c"] = _variante("villa_c", cambia={"estuco": "estuco_arena", "piedra_muro": "piedra_volcanica", "tela_turquesa": "tela_arena"})
BISEL["villa_b"] = BISEL["villa_c"] = BISEL["villa"]
