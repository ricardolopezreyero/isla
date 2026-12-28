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
    """Planta baja: estancia con tele en el muro de piedra, recibidor con espejo, cocina con isla y comedor, todo de
    cristal hacia la alberca. Planta alta: recámara principal con baño (tina con vista) y azotea-lounge con jacuzzi,
    a la que se sube por la escalera exterior del costado derecho. Terraza: alberca infinita con asoleadero,
    camastros, cama balinesa y comedor bajo la pérgola."""
    B, Ls, D = Pieza("villa__base"), Pieza("villa__base_lisa"), Pieza("villa__det")
    z = 0.45
    pool = (-8.0, 4.5, 4.0, 11.0)
    K.podio(B, -13, 13, -9.5, 11, z, hueco=pool)
    K.alberca(B, *pool, z)
    Ls.caja(-8.0, -4.6, 4.0, 6.6, z - 1.35, z - 0.30, "mosaico", sin="zxy"); Ls.caja(-4.6, -3.8, 4.0, 6.6, z - 1.35, z - 0.82, "mosaico", sin="zxy")   # asoleadero y escalón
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
    Ls.piso(-10.8, 10.8, 0.6, 2.5, t - 0.012, "teca", abajo=True)
    B.caja(-10.92, 10.92, 2.5, 2.64, t - 0.08, t + 0.38, "teca")                   # canto de madera del volado
    K.forro(Ls, -9.5, -1.0, -7.7, z, t); K.forro(Ls, 1.0, 9.5, -7.7, z, t); K.forro(Ls, -7.7, 0.5, 9.5, z, t, eje="y", cara=-1)
    K.cielo_raso(Ls, -9.5, 9.5, -7.7, 0.5, t, zona="estancia")
    # Planta alta: recámara principal con baño, balcón y azotea-lounge
    zu, t2 = t + 0.34, 6.95
    B.caja(-9.5, 2.0, -8.0, -7.7, zu, t2, "estuco")
    B.caja(-9.8, -9.5, -8.0, -1.5, zu, t2, "piedra_muro")
    B.caja(1.95, 2.07, -8.0, -1.5, zu, t2, "estuco")
    K.cristal(B, D, -9.5, -0.7, -1.5, zu, t2); K.cristal(B, D, 0.9, 1.95, -1.5, zu, t2, paso=1.2)
    B.caja(-10.6, 3.2, -8.8, 0.4, t2, t2 + 0.3, "estuco")
    Ls.piso(-10.5, 3.1, -1.4, 0.3, t2 - 0.012, "teca", abajo=True)
    B.caja(-10.62, 3.22, 0.3, 0.44, t2 - 0.08, t2 + 0.34, "teca")
    Ls.piso(-9.5, 1.95, -7.7, -1.5, zu + 0.012, "duela"); Ls.piso(-10.8, 2.1, -1.5, 2.5, zu + 0.012, "deck"); Ls.piso(2.1, 10.8, -8.9, 2.5, zu + 0.012, "deck")
    Ls.caja(-5.86, -5.74, -7.7, -4.0, zu, t2, "interior", sin="zZy"); Ls.caja(-5.86, -5.74, -2.9, -1.5, zu, t2, "interior", sin="zZ"); Ls.caja(-5.86, -5.74, -4.0, -2.9, zu + 2.3, t2, "interior", sin="Z")
    K.forro(Ls, -9.5, 1.95, -7.7, zu, t2); K.forro(Ls, -7.7, -1.5, 1.95, zu, t2, eje="y", cara=-1)
    K.cielo_raso(Ls, -5.74, 1.95, -7.7, -1.5, t2, zona="recamara"); K.cielo_raso(Ls, -9.5, -5.86, -7.7, -1.5, t2, cajillo=0.3, zona="bano")
    K.celosia_plana(Ls, -9.5, -5.9, -1.36, zu, t2)                                  # celosía que da intimidad al baño
    K.baranda(Ls, -10.8, 10.8, 2.45, zu); K.baranda(Ls, -1.5, 2.45, -10.8, zu, eje="y")
    K.baranda(Ls, -6.3, 2.45, 10.8, zu, eje="y"); K.baranda(Ls, -8.9, -7.7, 10.8, zu, eje="y"); K.baranda(Ls, 2.1, 10.8, -8.9, zu)
    # Escalera exterior de piedra a la azotea (rampa de colisión; peldaños en el detalle)
    Ls.caja(10.85, 12.2, -7.6, -6.4, z, zu, "piedra_muro", sin="z"); Ls.piso(10.85, 12.2, -7.6, -6.4, zu + 0.005, "travertino")
    Ls.quad((12.2, 0.2, z), (11.0, 0.2, z), (11.0, -6.4, zu - 0.06), (12.2, -6.4, zu - 0.06), "travertino")
    for x, cara in ((12.2, 1), (11.0, -1)):
        pts = [(x, -6.4, z), (x, 0.2, z), (x, -3.1, (z + zu) / 2 - 0.03), (x, -6.4, zu - 0.06)]
        Ls.quad(*(pts if cara > 0 else pts[::-1]), "piedra_muro")
    ne = 21
    for e in range(ne):
        ya, yb = 0.2 - 6.6 * e / ne, 0.2 - 6.6 * (e + 1) / ne
        D.caja(11.0, 12.2, yb, ya, z + (zu - z) * e / ne, z + (zu - z) * (e + 1) / ne, "travertino", sin="zxXy")
    # ── Planta baja amueblada ──
    K.tv(D, -9.49, -3.6, z, rz=-K.PI / 2, ancho=1.8, consola=2.8, zona="estancia")
    K.sofa(D, -5.3, -3.6, z, largo=3.2, rz=K.PI / 2, cojines=("tela_arena", "tela_turquesa", "capitone"))
    K.sofa(D, -7.5, -6.5, z, largo=2.4, rz=0)
    K.sillon(D, -8.2, -1.0, z, rz=K.PI - 0.25); K.sillon(D, -6.8, -1.0, z, rz=K.PI + 0.25)
    K.mesa_centro(D, -7.4, -3.6, z, 0.9, 1.6)
    K.tapete(D, -9.1, -4.5, -5.7, -1.6, z + 0.02)
    K.lampara_pie(D, -5.2, -5.9, z, zona="estancia")
    K.maceta(D, -9.0, -7.2, z, r=0.3, alto=0.55, h=1.9); K.maceta(D, -9.0, 0.0, z, r=0.26, alto=0.5, h=1.5); K.maceta(D, 9.0, 0.0, z, r=0.3, alto=0.55, h=1.9)
    K.cuadro(D, -7.5, -7.688, z + 1.25, z + 2.55, 1.7, rz=0, arte="arte_mar")
    K.puerta(D, -1.0, -7.85, z, ancho=1.0, alto=2.3, rz=0, abre=K.G(100)); K.puerta(D, 1.0, -7.85, z, ancho=1.0, alto=2.3, rz=K.PI, abre=-K.G(100))
    D.caja(-3.4, -1.9, -7.69, -7.32, z + 0.72, z + 0.78, "nogal"); D.caja(-3.3, -3.22, -7.66, -7.36, z, z + 0.72, "nogal", sin="zZ"); D.caja(-2.08, -2.0, -7.66, -7.36, z, z + 0.72, "nogal", sin="zZ")
    K.espejo(D, -2.65, -7.688, z + 1.0, z + 2.35, 1.1, rz=0, luz=True); K.florero(D, -3.05, -7.5, z + 0.78, h=0.46)
    K.apagador(D, 1.3, -7.688, z, rz=0, zona="estancia")
    K.cocina(D, 5.9, -7.69, z, rz=0, largo=5.6, alto=2.4, zona="cocina")
    K.mesa_comedor(D, 5.9, -1.85, z, largo=2.8, rz=0, sillas=3)
    for x in (5.15, 6.65):
        K.lampara_colgante(D, x, -1.85, t - 0.14, cuelga=1.25, r=0.33, zona="estancia", ancla=(x < 6))
    K.cuadro(D, 9.488, -2.0, z + 1.2, z + 2.5, 1.5, rz=K.PI / 2, arte="arte_sol")
    K.apagador(D, 9.488, -5.2, z, rz=K.PI / 2, zona="cocina")
    for a, b in ((-9.4, -8.7), (1.35, 1.95), (4.25, 4.85), (8.7, 9.4)):
        K.cortina(D, a, b, 0.38, z + 0.03, t - 0.16, pliegues=5)
    # ── Planta alta amueblada ──
    K.cama_king(D, -1.9, -6.5, zu, rz=0, zona="recamara")
    K.tapete(D, -4.3, 0.5, -7.0, -3.9, zu + 0.02)
    K.tv(D, 1.938, -4.4, zu, rz=K.PI / 2, ancho=1.4, consola=2.0, zona="recamara")
    K.closet(D, -5.18, -6.45, zu, largo=2.3, rz=-K.PI / 2, fondo=0.54)
    K.sillon(D, -3.5, -2.8, zu, rz=-0.3); K.sillon(D, -2.0, -2.8, zu, rz=0.3); K.mesa_lateral(D, -2.75, -2.6, zu)
    K.cuadro(D, -5.728, -2.2, zu + 1.2, zu + 2.2, 0.8, rz=-K.PI / 2, arte="arte_palma")
    K.apagador(D, -5.728, -4.3, zu, rz=-K.PI / 2, zona="recamara"); K.apagador(D, -5.872, -4.3, zu, rz=K.PI / 2, zona="bano")
    K.cortina(D, -5.7, -5.1, -1.62, zu + 0.03, t2 - 0.16, pliegues=5); K.cortina(D, 1.35, 1.9, -1.62, zu + 0.03, t2 - 0.16, pliegues=4)
    D.piso(-9.5, -5.86, -7.7, -1.5, zu + 0.024, "marmol")
    K.tocador_doble(D, -8.2, -7.688, zu, rz=0, largo=2.3, zona="bano")
    K.wc(D, -6.4, -7.69, zu + 0.02, rz=0)
    K.regadera(D, -9.49, -4.6, zu + 0.02, rz=-K.PI / 2, ancho=1.3, fondo=1.4)
    K.tina(D, -7.6, -2.7, zu + 0.024, rz=K.PI / 2)
    K.espejo(D, -5.872, -6.2, zu + 0.12, zu + 2.25, 0.9, rz=K.PI / 2, luz=True)
    K.lampara_colgante(D, -7.6, -2.7, t2 - 0.14, cuelga=0.9, r=0.26, zona="bano")
    K.maceta(D, -9.1, -2.0, zu + 0.02, r=0.22, alto=0.45, h=1.3)
    # Azotea-lounge: pérgola, sala, jacuzzi de piedra y fuego
    K.pergola(Ls, 3.0, 9.8, -6.6, -1.6, zu, zu + 2.6)
    K.sala_exterior(D, 6.4, -3.9, zu + 0.012, rz=0)
    K.jacuzzi(D, 8.3, 0.4, zu, r=1.15, alto=0.7, prof=0.68, seg=16, fondo=0.0)
    K.brasero(D, 4.0, 0.6, zu, 0.45)
    K.linterna(D, 2.5, 2.1, zu, alto=0.5); K.linterna(D, 10.4, -8.5, zu, alto=0.5); K.maceta(D, 10.2, -5.6, zu, r=0.3, alto=0.55, h=1.7)
    D.ancla("luz", 6.4, -4.0, zu + 2.3, zona="azotea", tipo="colgante")
    # ── Terraza: deck, camastros, cama balinesa, comedor bajo la pérgola ──
    B.caja(5.2, 12.8, 1.2, 10.8, z, z + 0.04, "deck")
    for i in range(3):
        K.camastro(D, 6.4 + i * 1.9, 8.2, z + 0.04, rz=K.PI)
    K.sombrilla(D, 7.35, 6.6, z + 0.04); K.sombrilla(D, 9.25, 6.6, z + 0.04, tela="tela_arena")
    K.cama_balinesa(D, 7.2, 3.3, z + 0.04, rz=K.PI)
    K.camastro_agua(D, -7.2, 5.2, z - 0.30, rz=K.PI); K.camastro_agua(D, -5.8, 5.2, z - 0.30, rz=K.PI)
    K.pergola(B, -12.6, -8.9, 4.0, 10.2, z, z + 2.7)
    K.mesa_comedor(D, -10.75, 7.1, z, largo=3.6, rz=K.PI / 2, sillas=4, mat="teca", cojin="tela_blanca")
    for y in (5.9, 8.3):
        K.lampara_colgante(D, -10.75, y, z + 2.92, cuelga=0.95, r=0.3, zona="terraza", ancla=(y < 6))
    for x, y in ((-8.6, 10.6), (5.0, 10.6), (12.5, 10.5), (4.9, 1.6), (-12.6, 3.4)):
        K.linterna(D, x, y, z, alto=0.55)
    K.brasero(D, 11.0, 10.0, z + 0.04, 0.4)
    # Entrada trasera y jardineras
    K.escalones(B, -2.0, 2.0, -9.5, z, 3)
    K.jardinera(B, -13, -9.9, -9.5, -8.6, z, planta="hoja_clara"); K.jardinera(B, 9.9, 13, -9.5, -8.6, z, planta="flor_buganvilia")
    K.jardinera(B, 12.2, 13.0, -8.4, 1.0, z, planta="hoja")
    K.jardinera(Ls, -10.7, -2.2, 2.0, 2.4, zu, 0.4, planta="flor_buganvilia", cuelga=1.3, y_cuelga=2.68)
    for sx in (-2.6, 2.6):
        K.linterna(D, sx, -9.0, z, alto=0.6)
    return B, Ls, D


# ── Ala del hotel: 4 pisos × 10 habitaciones = 40 (20 alas = 800 habitaciones) ──────────────
def _habitacion(D, xl, z, hc, zona, k=0, w=5.0):
    """Habitación de hotel de 5 × 9.8 m amueblada pieza por pieza (xl = paño izquierdo; el pasillo queda en y = −7,
    el ventanal en y = 3 y la terraza hasta y = 5.65). Vestíbulo con clóset, baño completo, recámara con cama king
    viendo a la tele con el océano, salita junto al ventanal y terraza amueblada."""
    acento = ("tela_turquesa", "tela_coral", "tela_arena")[k % 3]
    xr = xl + w - 5.0                                       # lo que va contra el muro derecho se recorre con el ancho
    # Vestíbulo: puerta, apagador y clóset
    K.puerta(D, xl + 0.45, -6.84, z, ancho=1.0, alto=2.3, rz=0, abre=K.G(84))
    K.apagador(D, xl + 0.125, -5.55, z, rz=-K.PI / 2, zona=zona)
    K.closet(D, xl + 1.36, -5.85, z, largo=1.7, rz=K.PI / 2, fondo=0.54)
    # Baño: lavabo doble con espejo iluminado, espejo de cuerpo completo, regadera de cristal y sanitario
    D.piso(xl + 2.0, xr + 4.89, -6.8, -3.7, z + 0.022, "marmol")
    K.tocador_doble(D, xr + 4.878, -5.55, z, rz=K.PI / 2, largo=1.9, zona=zona, sencillo=True)
    K.espejo(D, xl + 3.3, -3.712, z + 0.12, z + 2.2, 0.8, rz=K.PI)
    K.regadera(D, xl + 2.61, -6.79, z + 0.02, rz=0, ancho=1.2, fondo=1.3)
    K.wc(D, xl + 3.85, -6.79, z + 0.02, rz=0)
    if w > 6:                                               # las suites anchas llevan tina exenta
        K.tina(D, xr + 3.6, -5.9, z + 0.022, rz=0.0)
    # Recámara
    K.cama_king(D, xr + 3.69, -1.55, z, rz=K.PI / 2, acento=acento, zona=zona, banco=False, cabecera=3.0, cojin=False, ligera=True)
    K.tv(D, xl + 0.122, -1.55, z, rz=-K.PI / 2, ancho=1.3, consola=2.2, zona=zona)
    D.ancla("luz", xl + w / 2, -1.2, z + hc - 0.45, zona=zona, tipo="indirecta")          # una sola luz por habitación, al centro
    K.escritorio(D, xl + 0.122, 1.0, z, rz=-K.PI / 2, largo=1.25, zona=zona, lampara=False)
    K.cuadro(D, xr + 3.4, -3.568, z + 1.3, z + 2.3, 0.8, rz=0, arte=("arte_mar", "arte_palma", "arte_sol")[(k // 3 + k) % 3])
    # Salita junto al ventanal
    K.sofa(D, xr + 4.39, 1.45, z, largo=1.9, rz=K.PI / 2, cojines=("tela_arena", acento), corrido=True)
    K.mesa_centro(D, xr + 3.2, 1.45, z, 0.6, 1.0, decor=False)
    D.caja(xr + 3.06, xr + 3.34, 1.2, 1.56, z + 0.37, z + 0.40, "bronce", sin="z")
    K.tapete(D, xr + 2.45, xr + 4.8, 0.3, 2.6, z + 0.02)
    K.cuadro(D, xr + 4.878, 1.45, z + 1.35, z + 2.25, 1.1, rz=K.PI / 2, arte=("arte_sol", "arte_mar", "arte_palma")[k % 3])
    K.cortina(D, xl + 0.15, xl + 0.7, 2.88, z + 0.03, z + hc - 0.04, pliegues=4)
    K.cortina(D, xr + 4.55, xr + 4.86, 2.88, z + 0.03, z + hc - 0.04, pliegues=3)
    for xx in (xl + 1.76, xr + 3.4):
        D.caja(xx - 0.03, xx + 0.03, 2.955, 3.045, z, z + hc, "bronce_oscuro", sin="zZ")
    # Terraza: dos sillones con mesita, o diván
    if k % 2 == 0:
        K.sillon(D, xl + 0.95, 4.35, z + 0.02, rz=-0.15, tela="tela_blanca", madera="teca"); K.sillon(D, xl + 2.25, 4.35, z + 0.02, rz=0.15, tela="tela_blanca", madera="teca")
        D.caja(xl + 1.42, xl + 1.78, 4.42, 4.78, z + 0.02, z + 0.42, "teca", sin="z")
    else:
        K.daybed(D, xl + 1.35, 4.2, z + 0.02, rz=0, largo=1.9, acento=acento)
        K.linterna(D, xl + 2.7, 5.0, z + 0.02, alto=0.42)


def _nivel(Ls, D, xa, n, mod, z, hc, p, pref="h"):
    """Un piso de habitaciones en hilera (de xa a xa + n·mod): pisos, muro del pasillo con puertas, plafón con luz,
    barandas, muros entre cuartos, ventanales, baños y el amueblado de cada habitación."""
    xb = xa + n * mod
    # Pisos: duela adentro, deck en la terraza
    Ls.piso(xa, xb, -6.8, 3.0, z + 0.012, "duela"); Ls.piso(xa, xb, 3.0, 5.72, z + 0.012, "deck")
    # Muro del pasillo con sus diez puertas (dintel corrido) y su forro interior
    bordes = [xa] + [v for i in range(n) for v in (xa + i * mod + 0.45, xa + i * mod + 1.45)] + [xb]
    for a, b in zip(bordes[0::2], bordes[1::2]):
        Ls.caja(a, b, -7.0, -6.8, z, z + 2.3, "estuco", sin="zZ")
        K.forro(Ls, a, b, -6.8, z, z + 2.3, cara=1)
    Ls.caja(xa, xb, -7.0, -6.8, z + 2.3, z + hc, "estuco", sin="Z"); K.forro(Ls, xa, xb, -6.8, z + 2.3, z + hc, cara=1)
    # Plafón cálido con hilo de luz indirecta en la cortinera (se ve desde el jardín)
    Ls.piso(xa, xb, -6.8, 2.7, z + hc - 0.012, "plafon", abajo=True); Ls.piso(xa, xb, 2.7, 3.0, z + hc - 0.15, "plafon", abajo=True)
    K.atras(Ls, xa, xb, 2.7, z + hc - 0.15, z + hc - 0.012, "luz_indirecta"); K.frente(Ls, xa, xb, 3.0, z + hc - 0.15, z + hc, "teca")
    # Barandas de cristal con pasamanos de madera (la planta baja sale directo al jardín)
    for yb, cond in ((5.65, p > 0), (-9.1, p > 0)):
        if cond:
            K.frente(Ls, xa, xb, yb, z + 0.04, z + 1.05, "vidrio_baranda"); Ls.caja(xa, xb, yb - 0.03, yb + 0.03, z + 1.05, z + 1.09, "teca", sin="xX")
    for i in range(n + 1):
        x = xa + i * mod
        Ls.caja(x - 0.11, x + 0.11, -6.8, 3.0, z, z + hc, "interior", sin="zZyY")     # muro entre habitaciones
        Ls.caja(x - 0.09, x + 0.09, 3.0, 5.4, z, z + hc, "teca" if 0 < i < n else "piedra_muro", sin="zZy")   # mampara de terraza
        if i == n:
            break
        k = i + 3 * p
        # Ventanal: paño fijo y hueco de la corrediza abierta hacia la terraza
        K.frente(Ls, x + 0.11, x + mod - 1.6, 3.0, z, z + hc - 0.15, "vidrio")
        if (i * 7 + p * 3) % 5 == 0:                                            # algunas habitaciones con la cortina corrida
            K.frente(Ls, x + 0.2, x + mod - 1.62, 2.9, z + 0.02, z + hc - 0.16, "cortina")
        # Muros del baño
        Ls.caja(x + 1.9, x + 2.0, -6.8, -4.7, z, z + hc, "interior", sin="zZy"); Ls.caja(x + 1.9, x + 2.0, -4.7, -3.7, z + 2.3, z + hc, "interior", sin="Zy")
        Ls.caja(x + 1.9, x + mod - 0.11, -3.7, -3.58, z, z + hc, "interior", sin="zZX")
        if (i + p) % 2 == 0:
            K.jardinera(Ls, x + mod - 2.5, x + mod - 0.4, 5.02, 5.5, z, 0.45, planta="flor_buganvilia" if k % 4 == 0 else "hoja_clara", cuelga=1.5 if p and k % 4 == 0 else 0.0, y_cuelga=5.79)
        _habitacion(D, x, z, hc, f"{pref}{p + 1}{i + 1:02d}", k, w=mod)


def _nucleo(Ls, D, L, z0, zt, pisos, hp):
    """Núcleo de piedra con escalera de dos tramos por piso, pegado al extremo x = L (rampa de colisión en la base
    lisa; los peldaños van en el detalle). Sube desde z0 hasta la azotea (zt + 0.1)."""
    xa, xb = L + 0.2, L + 3.2
    Ls.caja(xb, xb + 0.22, -9.2, -1.5, z0, zt + 2.7, "piedra_muro", sin="z")
    Ls.caja(L - 0.1, xb + 0.22, -1.72, -1.5, z0, zt + 2.7, "piedra_muro", sin="z")
    Ls.caja(L - 0.1, L + 0.11, -6.8, -1.72, zt + 0.1, zt + 2.7, "piedra_muro", sin="z")
    Ls.caja(L - 0.2, xb + 0.4, -9.4, -1.3, zt + 2.7, zt + 2.95, "estuco")
    K.celosia_plana(Ls, xa, xb, -9.16, z0, zt + 2.7)
    Ls.caja(xa + 1.45, xa + 1.55, -7.0, -2.9, z0, zt + 1.1, "estuco", sin="z")                     # alma entre los dos tramos
    for p in range(pisos):
        z = z0 + p * hp
        sube = hp if p < pisos - 1 else (zt + 0.1 - z)
        zm, zf = z + sube / 2, z + sube
        Ls.caja(xa, xb, -2.9, -1.72, zm - 0.18, zm, "travertino")                                   # descanso
        Ls.caja(xa, xb, -9.2, -7.0, zf - 0.2, zf, "travertino")                                     # llegada al piso
        for (x0, x1, ya, yb, za, zb) in ((xa + 1.55, xb, -7.0, -2.9, z, zm), (xa, xa + 1.45, -2.9, -7.0, zm, zf)):
            Ls.quad((x0, ya, za - 0.06), (x1, ya, za - 0.06), (x1, yb, zb - 0.06), (x0, yb, zb - 0.06), "travertino") if yb > ya else \
                Ls.quad((x1, ya, za - 0.06), (x0, ya, za - 0.06), (x0, yb, zb - 0.06), (x1, yb, zb - 0.06), "travertino")
            Ls.quad((x0, yb, zb - 0.2), (x1, yb, zb - 0.2), (x1, ya, za - 0.2), (x0, ya, za - 0.2), "estuco") if yb > ya else \
                Ls.quad((x1, yb, zb - 0.2), (x0, yb, zb - 0.2), (x0, ya, za - 0.2), (x1, ya, za - 0.2), "estuco")
            ne = 11
            for e in range(ne):                                                  # peldaños
                y0e, y1e = ya + (yb - ya) * e / ne, ya + (yb - ya) * (e + 1) / ne
                ze = za + (zb - za) * (e + 1) / ne
                D.caja(x0, x1, y0e, y1e, ze - (zb - za) / ne, ze, "travertino", sin="zxX" + ("Y" if yb > ya else "y"))
        K.izquierda(D, xb - 0.012, -6.6, -3.3, zm + 1.9, zm + 2.0, "luz_indirecta")
        D.ancla("luz", L + 1.7, -5.0, zm + 2.2, zona="escalera", tipo="indirecta")


def ala():
    """Ala de hotel de 50 m: cuatro niveles de habitaciones con terraza de cristal, galería de acceso atrás, dos
    núcleos de piedra con escalera real (se puede subir a pie hasta la azotea) y bar con palapa en la azotea."""
    B, Ls, D = Pieza("ala__base"), Pieza("ala__base_lisa"), Pieza("ala__det")
    L, mod, pisos, hp = 25.0, 5.0, 4, 3.3
    n = int(2 * L / mod)
    z0, hc = 0.5, hp - 0.3
    zt = z0 + pisos * hp
    B.caja(-L - 3.6, L + 3.6, -9.4, 6.0, -3.0, z0 - 0.12, "piedra_muro")
    B.caja(-L - 3.7, L + 3.7, -9.5, 6.1, z0 - 0.12, z0, "travertino")
    for p in range(pisos):
        z = z0 + p * hp
        if p:
            B.caja(-L - 0.2, L + 0.2, -9.2, 5.75, z - 0.30, z, "estuco")
            Ls.piso(-L, L, 3.0, 5.7, z - 0.305, "teca", abajo=True)                # plafón de madera de la terraza
        _nivel(Ls, D, -L, n, mod, z, hc, p)
    # Azotea: losa con gran alero de madera al frente, bar con palapa y barandas
    B.caja(-L - 0.2, L + 0.2, -9.8, -1.5, zt - 0.30, zt + 0.1, "estuco"); B.caja(-L - 1.2, L + 1.2, -1.5, 6.6, zt - 0.30, zt + 0.1, "estuco")
    Ls.piso(-L - 1.1, L + 1.1, 3.05, 6.5, zt - 0.305, "teca", abajo=True)
    B.caja(-L - 1.22, L + 1.22, 6.5, 6.66, zt - 0.36, zt + 0.16, "teca")
    Ls.caja(-9, 9, -6, 3, zt + 0.1, zt + 0.16, "deck", sin="z")
    for x in (-8, -2.7, 2.7, 8):
        for y in (-5, 2):
            Ls.cilindro(x, y, zt + 0.1, zt + 3.0, 0.14, "madera_oscura", seg=8, tapas=False)
    K.techo_paja(Ls, -8, 8, -5, 2, zt + 3.0, 2.6, vuelo=1.4)
    K.baranda(Ls, -L - 1.1, L + 1.1, 6.4, zt + 0.1); K.baranda(Ls, -L, L, -9.7, zt + 0.1)
    for s in (-1, 1):
        K.baranda(Ls, -1.5, 6.4, s * (L + 1.1), zt + 0.1, eje="y")
    # Bar de la azotea
    D.caja(-3.0, 3.0, -4.6, -3.9, zt + 0.16, zt + 1.2, "piedra_muro", sin="z"); D.caja(-3.15, 3.15, -4.7, -3.7, zt + 1.2, zt + 1.26, "nogal")
    K.barra_botellas(D, -2.6, 2.6, -4.95, zt + 1.0, niveles=3)
    for i in range(6):
        K.taburete(D, -2.5 + i, -3.3, zt + 0.16, rz=K.PI)
    for sx in (-1, 1):
        K.sala_exterior(D, sx * 5.2, -0.6, zt + 0.16, rz=0)
        for i in range(4):
            K.camastro(D, sx * (13.5 + i * 2.6), 3.6, zt + 0.1, rz=K.PI)
        K.sombrilla(D, sx * 14.8, 2.0, zt + 0.1); K.sombrilla(D, sx * 20.0, 2.0, zt + 0.1, tela="tela_arena")
        K.cama_balinesa(D, sx * 15.5, -5.5, zt + 0.1, rz=0); K.cama_balinesa(D, sx * 20.5, -5.5, zt + 0.1, rz=0)
        K.maceta(D, sx * 10.2, 5.6, zt + 0.1, r=0.32, alto=0.6, h=1.8); K.maceta(D, sx * 24.5, 5.6, zt + 0.1, r=0.32, alto=0.6, h=1.8)
    for i in range(5):
        K.lampara_colgante(D, -6 + i * 3, -1.5, zt + 3.4, cuelga=1.0, r=0.34, zona="azotea", ancla=(i % 2 == 0))
    K.apagador(D, 2.9, -3.89, zt + 0.16, rz=0, zona="azotea")
    # Núcleos de piedra con escalera de dos tramos (rampa de colisión en la base; los peldaños van en el detalle)
    for s in (-1, 1):
        gB, gD = Ls.inicio(), D.inicio()
        _nucleo(Ls, D, L, z0, zt, pisos, hp)
        if s < 0:
            Ls.espejo_x(gB); D.espejo_x(gD)
        else:
            Ls.cierra(gB); D.cierra(gD)
    return B, Ls, D


def _tramo(Ls, D, ini, fin, ancho, ne=14, base_z=None, mat="travertino", lado="piedra_muro"):
    """Tramo recto de escalera de `ini` a `fin` (x, y, z del eje): rampa de colisión en la base lisa y peldaños
    (huella + peralte) en el detalle. Con `base_z` se cierra abajo como macizo de piedra; sin él queda como losa."""
    (x0, y0, z0), (x1, y1, z1) = ini, fin
    l = math.hypot(x1 - x0, y1 - y0)
    dx, dy = (x1 - x0) / l, (y1 - y0) / l
    nx, ny = -dy * ancho / 2, dx * ancho / 2                       # hacia la izquierda de quien sube
    R0, L0, R1, L1 = (x0 - nx, y0 - ny), (x0 + nx, y0 + ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny)
    Ls.quad((*R0, z0 - 0.05), (*R1, z1 - 0.05), (*L1, z1 - 0.05), (*L0, z0 - 0.05), mat)
    if base_z is None:
        Ls.quad((*L0, z0 - 0.24), (*L1, z1 - 0.24), (*R1, z1 - 0.24), (*R0, z0 - 0.24), "estuco")
        Ls.quad((*R0, z0 - 0.24), (*R1, z1 - 0.24), (*R1, z1 - 0.05), (*R0, z0 - 0.05), "estuco"); Ls.quad((*L1, z1 - 0.24), (*L0, z0 - 0.24), (*L0, z0 - 0.05), (*L1, z1 - 0.05), "estuco")
    else:
        Ls.quad((*R0, base_z), (*R1, base_z), (*R1, z1 - 0.05), (*R0, z0 - 0.05), lado); Ls.quad((*L1, base_z), (*L0, base_z), (*L0, z0 - 0.05), (*L1, z1 - 0.05), lado)
        Ls.quad((*R1, base_z), (*L1, base_z), (*L1, z1 - 0.05), (*R1, z1 - 0.05), lado)
    for e in range(ne):
        u0, u1 = e / ne, (e + 1) / ne
        za, zb = z0 + (z1 - z0) * u0, z0 + (z1 - z0) * u1
        a = (x0 + (x1 - x0) * u0, y0 + (y1 - y0) * u0); b = (x0 + (x1 - x0) * u1, y0 + (y1 - y0) * u1)
        D.quad((a[0] + nx, a[1] + ny, za), (a[0] - nx, a[1] - ny, za), (a[0] - nx, a[1] - ny, zb), (a[0] + nx, a[1] + ny, zb), mat)
        D.quad((a[0] - nx, a[1] - ny, zb), (b[0] - nx, b[1] - ny, zb), (b[0] + nx, b[1] + ny, zb), (a[0] + nx, a[1] + ny, zb), mat)


# ── Villa Horizonte: la más especial (25 suites, 60 personas, península con vista de 270°) ──
def horizonte():
    """Llegada monumental: marquesina de madera entre dos pilonos de piedra volcánica, espejos de agua negros con
    fuego y puertas de 5 m. Pabellón de doble altura (salón, bar, espejos, comedor); arriba, la suite del anfitrión,
    a la que se sube por la escalera de piedra de la llegada. Dos alas de 12 suites amuebladas con galería, escalera
    y azotea. Terraza: alberca con asoleadero, jacuzzi, sala hundida con fuego y mesa de gala bajo la pérgola."""
    B, Ls, D = Pieza("horizonte__base"), Pieza("horizonte__base_lisa"), Pieza("horizonte__det")
    z = 0.6
    pool = (-20.0, 20.0, 16.0, 28.0)
    K.podio(B, -46, 46, -30, 40, z, hueco=pool, fondo=-6.0)
    K.alberca(B, *pool, z, prof=1.4)
    Ls.caja(-20, -13.5, 16, 28, z - 1.4, z - 0.32, "mosaico", sin="zxyY"); Ls.caja(-13.5, -12.7, 16, 28, z - 1.4, z - 0.86, "mosaico", sin="zxyY")
    for i in range(4):
        K.camastro_agua(D, -18.6 + (i % 2) * 2.4, 19.0 + (i // 2) * 5.2, z - 0.32, rz=K.PI)
    # ── Pabellón central (doble altura) ──
    t, zu, t2 = 8.2, 8.7, 12.4
    B.caja(-16, 16, -22, -2, z - 0.02, z + 0.02, "marmol")
    B.caja(-16, -3, -22.3, -22, z, t, "piedra_muro"); B.caja(3, 16, -22.3, -22, z, t, "piedra_muro"); B.caja(-3, 3, -22.3, -22, z + 5.2, t, "piedra_muro")
    K.cristal(B, D, -16, -3, -2, z, t, paso=3.2); K.cristal(B, D, 3, 16, -2, z, t, paso=3.2)
    K.cristal(B, D, -22, -2, -16, z, t, eje="y", paso=4); K.cristal(B, D, -22, -2, 16, z, t, eje="y", paso=4)
    for x in (-16, -8, 8, 16):
        B.caja(x - 0.35, x + 0.35, -2.35, -1.65, z, t, "piedra_muro")
    K.marco(B, -21, 21, -24.5, 3.5, -12.6, -6.6, -23.4, -22.32, t, zu, "estuco")          # losa con el hueco de la escalera
    Ls.piso(-20.8, 20.8, -1.6, 3.3, t - 0.012, "teca", abajo=True); B.caja(-21.02, 21.02, 3.4, 3.56, t - 0.1, zu + 0.05, "teca")
    K.cielo_raso(Ls, -16, 16, -22, -2.3, t, cajillo=2.0, zona="salon", baja=0.35)
    # Suite del anfitrión
    B.caja(-11, 11, -20, -19.7, zu, t2, "estuco")
    B.caja(-11.3, -11, -20, -6, zu, t2, "piedra_muro"); B.caja(11, 11.3, -20, -6, zu, t2, "piedra_muro")
    K.cristal(B, D, -11, -0.9, -6, zu, t2, paso=2.5); K.cristal(B, D, 0.9, 11, -6, zu, t2, paso=2.5)
    B.caja(-13.5, 13.5, -21.5, -2.5, t2, t2 + 0.4, "estuco"); Ls.piso(-13.3, 13.3, -5.9, -2.7, t2 - 0.012, "teca", abajo=True)
    Ls.piso(-11, 11, -19.7, -6, zu + 0.012, "duela")
    K.forro(Ls, -11, 11, -19.7, zu, t2); K.forro(Ls, -19.7, -6, -11, zu, t2, eje="y", cara=1); K.forro(Ls, -19.7, -6, 11, zu, t2, eje="y", cara=-1)
    K.cielo_raso(Ls, -11, 11, -19.7, -6, t2, cajillo=0.8, zona="anfitrion", baja=0.2)
    K.baranda(Ls, -20.8, 20.8, 3.3, zu); K.baranda(Ls, -24.3, 3.3, -20.8, zu, eje="y"); K.baranda(Ls, -24.3, 3.3, 20.8, zu, eje="y")
    K.baranda(Ls, -20.8, -12.6, -24.3, zu); K.baranda(Ls, -6.6, 20.8, -24.3, zu); K.baranda(Ls, -12.6, -7.9, -22.3, zu); K.baranda(Ls, -24.3, -23.4, -12.64, zu, eje="y")
    K.cama_king(D, 0, -18.5, zu, zona="anfitrion", cabecera=4.2)
    K.tapete(D, -3.2, 3.2, -19.0, -14.6, zu + 0.02)
    K.sala_interior(D, -6.6, -10.2, zu, rz=K.PI / 2, largo=3.0, zona="anfitrion")
    K.tv(D, -10.988, -15.6, zu, rz=-K.PI / 2, ancho=1.9, consola=3.0, zona="anfitrion")
    K.tina(D, 7.6, -8.4, zu + 0.012, rz=0.0); D.piso(4.6, 11, -19.7, -6, zu + 0.02, "marmol")
    K.tocador_doble(D, 7.8, -19.688, zu, rz=0, largo=2.6, zona="anfitrion"); K.regadera(D, 10.99, -13.0, zu + 0.02, rz=K.PI / 2, ancho=1.5, fondo=1.5)
    K.espejo(D, 10.988, -16.6, zu + 0.12, zu + 2.4, 1.1, rz=K.PI / 2, luz=True); K.wc(D, 5.2, -19.69, zu + 0.02)
    K.closet(D, -6.5, -19.69, zu, largo=3.2, rz=0); K.maceta(D, 10.2, -6.9, zu, r=0.32, alto=0.6, h=2.0)
    K.apagador(D, -1.6, -19.688, zu, rz=0, zona="anfitrion")
    for a, b in ((-10.9, -10.2), (-1.6, -1.0), (1.0, 1.6), (10.2, 10.9)):
        K.cortina(D, a, b, -6.14, zu + 0.03, t2 - 0.22, pliegues=5)
    K.sala_exterior(D, 14.5, -1.5, zu, rz=K.PI); K.sala_exterior(D, -14.5, -1.5, zu, rz=K.PI)
    K.jacuzzi(Ls, 16.6, -12.0, zu, r=1.6, alto=0.6, prof=0.75, seg=16, fondo=0.0)
    for i in range(3):
        K.camastro(D, -17.6 + i * 1.6, -12.0, zu, rz=K.PI)
    # ── Llegada monumental ──
    for sx in (-1, 1):
        B.caja(sx * 3.0, sx * 4.7, -24.6, -21.7, z, t + 2.0, "piedra_volcanica") if sx > 0 else B.caja(-4.7, -3.0, -24.6, -21.7, z, t + 2.0, "piedra_volcanica")
        K.derecha(Ls, sx * 4.712, -24.2, -22.1, z + 0.4, t + 1.6, "luz_indirecta") if sx > 0 else K.izquierda(Ls, -4.712, -24.2, -22.1, z + 0.4, t + 1.6, "luz_indirecta")
        K.puerta(D, sx * 3.0, -22.15, z, ancho=3.0, alto=5.2, rz=K.PI if sx > 0 else 0, abre=K.G(104) * sx)
        B.caja(min(sx * 6.2, sx * 15.2), max(sx * 6.2, sx * 15.2), -28.6, -25.4, z, z + 0.5, "piedra_oscura")
        Ls.piso(min(sx * 6.35, sx * 15.05), max(sx * 6.35, sx * 15.05), -28.45, -25.55, z + 0.505, "agua_alberca")
        K.brasero(Ls, sx * 15.9, -27.0, z, 0.55); K.brasero(Ls, sx * 5.5, -27.0, z, 0.55)
        K.maceta(D, sx * 3.9, -25.5, z, r=0.5, alto=0.9, h=2.8)
        K.espejo(D, sx * 6.6, -21.99, z + 0.3, z + 3.9, 2.6, rz=0, luz=True); K.consola(D, sx * 6.6, -21.96, z, largo=2.6, lampara=True, zona="salon")
    for k in range(3):
        K.atras(Ls, 8.5 + k * 2.6 - 0.07, 8.5 + k * 2.6 + 0.07, -22.312, z + 0.5, t - 0.5, "luz_indirecta")
    B.caja(-9.5, 9.5, -29.6, -24.6, z + 5.4, z + 5.8, "teca"); Ls.piso(-9.3, 9.3, -29.4, -24.7, z + 5.395, "luz_indirecta", abajo=True)
    for sx in (-9.1, 9.1):
        Ls.cilindro(sx, -29.2, z, z + 5.4, 0.16, "bronce_oscuro", seg=8, tapas=False)
    D.ancla("luz", 0, -27, z + 5.0, zona="llegada", tipo="indirecta"); K.apagador(D, 3.4, -21.988, z, rz=0, zona="salon")
    # Escalera de piedra a la azotea y a la suite del anfitrión (dos tramos pegados al muro de llegada)
    zm = (z + zu) / 2
    _tramo(Ls, D, (-6.6, -24.0, z), (-15.4, -24.0, zm), 1.1, ne=24, base_z=z)
    Ls.caja(-16.9, -15.4, -24.55, -22.32, z, zm, "piedra_muro", sin="z"); Ls.piso(-16.9, -15.4, -24.55, -22.32, zm + 0.004, "travertino")
    _tramo(Ls, D, (-15.4, -22.87, zm), (-6.6, -22.87, zu), 1.1, ne=24)
    Ls.quad((-6.6, -24.57, z), (-15.4, -24.57, z), (-15.4, -24.57, zm + 1.0), (-6.6, -24.57, z + 1.0), "piedra_muro"); Ls.quad((-15.4, -24.56, z), (-6.6, -24.56, z), (-6.6, -24.56, z + 1.0), (-15.4, -24.56, zm + 1.0), "piedra_muro")
    Ls.caja(-15.4, -6.6, -24.62, -24.5, zm + 1.0, zm + 1.06, "teca", ry=math.atan2(zm - z, 8.8), pivote=(-15.4, -24.56, zm + 1.03)) if False else None
    # ── Interior del pabellón: recibidor, salas, bar y comedor ──
    D.cilindro(0, -17.5, z + 0.72, z + 0.8, 1.3, "marmol", seg=16); D.cilindro(0, -17.5, z, z + 0.72, 0.5, "nogal", seg=10, tapas=False); K.florero(D, 0, -17.5, z + 0.8, h=1.3)
    for sx in (-1, 1):
        K.sala_interior(D, sx * 9.5, -6.2, z, rz=sx * -K.PI / 2, largo=3.6, zona="salon"); K.maceta(D, sx * 15.0, -3.2, z, r=0.45, alto=0.8, h=2.8)
    K.sala_interior(D, -9.0, -15.0, z, rz=K.PI / 2, largo=3.2, zona="salon", acento="tela_coral", lampara=False)
    D.caja(8.5, 15.0, -19.6, -18.9, z, z + 1.06, "marmol", sin="z"); D.caja(8.35, 15.15, -19.7, -18.75, z + 1.06, z + 1.12, "nogal")
    K.barra_botellas(D, 8.6, 15.4, -21.9, z + 1.2, niveles=5, alto=0.5)
    for i in range(6):
        K.taburete(D, 9.2 + i * 1.05, -18.2, z, rz=K.PI)
    K.mesa_comedor(D, 8.5, -12.0, z, largo=5.2, rz=0, sillas=6)
    for i in range(7):
        for j in range(2):
            K.lampara_colgante(D, -9 + i * 3, -14 + j * 6, t - 0.4, cuelga=2.2 + ((i + j) % 3) * 0.6, r=0.45, zona="salon", ancla=((i + j) % 3 == 0))
    # ── Dos alas de suites: 3 niveles × 4 suites, galería atrás, escalera y azotea ──
    hp, bay = 3.6, 6.6
    Lw, zt = 4 * bay, z + 3 * hp
    for s in (-1, 1):
        gs = [P.inicio() for P in (B, Ls, D)]
        for q in range(3):
            zz = z + q * hp
            if q:
                B.caja(-0.2, Lw + 0.2, -9.2, 5.75, zz - 0.3, zz, "estuco"); Ls.piso(0, Lw, 3.0, 5.7, zz - 0.305, "teca", abajo=True)
            _nivel(Ls, D, 0.0, 4, bay, zz, hp - 0.3, q, pref="e" if s > 0 else "p")
        B.caja(-1.0, Lw + 0.2, -9.8, -1.5, zt - 0.3, zt + 0.1, "estuco"); B.caja(-1.0, Lw + 1.0, -1.5, 6.6, zt - 0.3, zt + 0.1, "estuco")
        Ls.piso(-0.9, Lw + 0.9, 3.05, 6.5, zt - 0.305, "teca", abajo=True); B.caja(-1.02, Lw + 1.02, 6.5, 6.66, zt - 0.36, zt + 0.16, "teca")
        K.baranda(Ls, -0.9, Lw + 0.9, 6.4, zt + 0.1); K.baranda(Ls, -0.9, Lw, -9.7, zt + 0.1); K.baranda(Ls, -9.7, 6.4, -0.9, zt + 0.1, eje="y"); K.baranda(Ls, -1.5, 6.4, Lw + 0.9, zt + 0.1, eje="y")
        for i in range(4):
            K.camastro(D, 3.0 + i * 2.2, 3.4, zt + 0.1, rz=K.PI)
        K.sombrilla(D, 4.1, 1.8, zt + 0.1); K.sombrilla(D, 8.5, 1.8, zt + 0.1, tela="tela_arena")
        K.cama_balinesa(D, 15.0, 2.6, zt + 0.1, rz=K.PI); K.cama_balinesa(D, 20.0, 2.6, zt + 0.1, rz=K.PI)
        K.sala_exterior(D, 8.0, -5.0, zt + 0.1, rz=0); K.jacuzzi(Ls, 17.5, -5.0, zt + 0.1, r=1.7, alto=0.6, prof=0.75, seg=16, fondo=0.0)
        _nucleo(Ls, D, Lw, z, zt, 3, hp)
        for P, g in zip((B, Ls, D), gs):
            P.mueve_desde(g, (17.5, -14.0, 0), math.radians(-24))
            if s < 0:                                           # el ala poniente es el espejo de la oriente
                P.espejo_x(g)
    # ── Terraza ──
    for i in range(10):
        K.camastro(D, -18 + i * 4.0, 12.6, z, rz=K.PI)
        if i % 2 == 0:
            K.sombrilla(D, -16 + i * 4.0, 11.2, z, r=1.8)
    for sx in (-1, 1):
        K.cama_balinesa(D, sx * 23.5, 18.5, z, rz=K.PI); K.cama_balinesa(D, sx * 23.5, 25.5, z, rz=K.PI)
    K.jacuzzi(Ls, -31, 22, z, r=3.6, alto=0.45, prof=0.95)
    Ls.cilindro(31, 22, z, z + 0.45, 4.6, "piedra_muro", seg=24)
    Ls.cilindro(31, 22, z + 0.05, z + 0.47, 3.9, "tela_arena", seg=24)
    Ls.cilindro(31, 22, z + 0.06, z + 0.48, 3.0, "travertino", seg=24)
    K.brasero(Ls, 31, 22, z + 0.06, 0.9)
    for i in range(8):
        a = i * K.PI / 4 + 0.3
        D.ancla("asiento", 31 + 3.45 * math.cos(a), 22 + 3.45 * math.sin(a), z + 0.47, rz=a + K.PI / 2, tipo="banco")
    K.pergola(Ls, -16.5, 16.5, 31.4, 36.6, z, z + 3.3)
    for i in range(5):
        K.mesa_comedor(D, -12.8 + i * 6.4, 34.0, z, largo=5.6, rz=0, sillas=6, mat="teca", cojin="tela_blanca")
        K.lampara_colgante(D, -12.8 + i * 6.4, 34.0, z + 3.5, cuelga=1.3, r=0.42, zona="gala", ancla=(i % 2 == 0))
        K.lampara_colgante(D, -9.6 + i * 6.4, 34.0, z + 3.5, cuelga=1.0, r=0.3, zona="gala", ancla=False) if i < 4 else None
    for x in (-40, -30, 30, 40):
        K.brasero(Ls, x, 37.5, z, 0.5)
    for x in range(-44, 45, 8):
        K.jardinera(Ls, x - 1.5, x + 1.5, -29.6, -28.8, z, 0.5, planta="hoja" if x % 16 else "flor_buganvilia") if abs(x) > 16 else None
    for x in (-18.5, -10, 10, 18.5):
        K.linterna(D, x, 30.0, z, alto=0.55); K.linterna(D, x, 14.6, z, alto=0.55)
    K.baranda(Ls, -46, -22, 39.9, z); K.baranda(Ls, 22, 46, 39.9, z)
    K.baranda(Ls, 28, 39.9, -46, z, eje="y"); K.baranda(Ls, 28, 39.9, 46, z, eje="y")
    K.escalones(B, -9, 9, -30, z, 4)
    return B, Ls, D


# ── Lobby: gran palapa abierta con espejo de agua ───────────────────────────────────────────
def lobby():
    """Llegada: escalinata, muro de piedra con un gran espejo y flores; detrás, la recepción de mármol bajo la gran
    palapa, salas de estar alrededor del espejo de agua, lámparas colgantes de ratán y dos alas de cristal
    (concierge y boutique) con sus espejos."""
    B, Ls, D = Pieza("lobby__base"), Pieza("lobby__base_lisa"), Pieza("lobby__det")
    z = 0.6
    espejo = (-2.5, 2.5, 2.0, 15.0)
    K.podio(B, -32, 32, -15, 16, z, hueco=espejo, piso="caliza")
    K.alberca(Ls, *espejo, z, prof=0.35, luz=False)
    for x in (-15, -9, 9, 15):
        for y in (-10, -3.3, 3.3, 10):
            K.columna(Ls, x, y, z, 7.0, 0.32)
    K.techo_paja(Ls, -16, 16, -11, 11, 7.0, 8.5, vuelo=3.0, cumbrera=0.7)
    for y in (-10, 10):
        Ls.caja(-15.3, 15.3, y - 0.16, y + 0.16, 6.7, 7.0, "madera_oscura", sin="xX")
    for x in (-15, -9, 9, 15):
        Ls.caja(x - 0.14, x + 0.14, -10, 10, 6.7, 7.0, "madera_oscura", sin="yY")
    # Muro de llegada: piedra, gran espejo con consola y flores hacia la entrada; recepción por el otro lado
    B.caja(-8, 8, -12.4, -11.9, z, 5.4, "piedra_muro")
    K.espejo(D, 0, -12.4, z + 0.95, z + 3.55, 4.2, rz=K.PI)
    K.consola(D, 0, -12.4, z, rz=K.PI, largo=3.4); K.florero(D, 1.1, -12.62, z + 0.8, h=0.7)
    for sx in (-6.4, 6.4):
        K.maceta(D, sx, -13.2, z, r=0.42, alto=0.75, h=2.4)
        K.linterna(D, sx * 0.72, -14.2, z, alto=0.6)
    D.caja(-5.2, 5.2, -10.3, -9.4, z, z + 1.06, "marmol", sin="z"); D.caja(-5.3, 5.3, -10.4, -9.3, z + 1.06, z + 1.12, "nogal")
    K.frente(D, -5.2, 5.2, -9.39, z + 0.02, z + 0.1, "luz_indirecta")
    D.caja(-4.6, 4.6, -11.9, -11.86, z + 1.7, z + 4.3, "bronce", sin="y")
    for sx in (-3.1, 0, 3.1):
        K.cuadro(D, sx, -11.855, z + 2.0, z + 4.0, 2.2, rz=0, arte=("arte_palma", "arte_mar", "arte_sol")[int(sx / 3.1) + 1], marco_mat="bronce")
    for sx in (-6.6, 6.6):
        K.espejo(D, sx, -11.9, z + 0.25, z + 3.2, 1.5, rz=0, luz=True)
    for sx in (-4.2, 4.2):
        K.lampara_mesa(D, sx, -9.85, z + 1.12, zona="lobby")
    K.florero(D, 0, -9.85, z + 1.12, h=0.75)
    for i in range(3):
        K.taburete(D, -3 + i * 3, -11.0, z, rz=0)
    K.apagador(D, 7.4, -11.9, z, rz=0, zona="lobby")
    # Salas de estar
    for sx in (-1, 1):
        K.sala_interior(D, sx * 11.9, -6.6, z, rz=sx * -K.PI / 2, largo=3.2, zona="lobby", acento="tela_turquesa")
        K.sala_interior(D, sx * 11.9, 0.0, z, rz=sx * K.PI / 2, largo=3.2, zona="lobby", acento="tela_coral", lampara=False)
        K.sala_interior(D, sx * 9.0, 7.0, z, rz=sx * -K.PI / 2, largo=2.6, zona="lobby", acento="tela_arena", lampara=False)
        for y in (-3.3, 3.3):
            K.maceta(D, sx * 16.2, y, z, r=0.4, alto=0.7, h=2.5)
        K.maceta(D, sx * 3.6, 1.2, z, r=0.34, alto=0.6, h=1.9)
        for y in (4.5, 8.5, 12.5):
            K.linterna(D, sx * 3.1, y, z, alto=0.5)
    D.cilindro(0, -3.3, z + 0.72, z + 0.8, 1.1, "marmol", seg=16); D.cilindro(0, -3.3, z, z + 0.72, 0.42, "nogal", seg=10, tapas=False); K.florero(D, 0, -3.3, z + 0.8, h=1.1)      # mesa central con gran arreglo
    for i in range(5):
        for j in range(3):
            K.lampara_colgante(D, -12 + i * 6, -7 + j * 7, 7.4 if j != 1 else 8.6, cuelga=2.3 if j != 1 else 3.2 + (i % 2) * 0.5, r=0.5, zona="lobby", ancla=((i + j) % 2 == 0))
    # Alas bajas de cristal: concierge (poniente) y boutique (oriente)
    for s in (-1, 1):
        gB, gL, gD = B.inicio(), Ls.inicio(), D.inicio()
        xa, xb = 19.5, 31.0
        B.caja(xa, xb, -12, -11.7, z, 4.2, "estuco"); B.caja(xa, xa + 0.3, -12, -8.5, z, 4.2, "piedra_muro"); B.caja(xb - 0.3, xb, -12, 4, z, 4.2, "piedra_muro")
        K.cristal(B, D, -8.5, 4.0, xa + 0.15, z, 4.2, eje="y", paso=3.1)
        K.cristal(B, D, xa + 0.3, xb - 0.3, 4.0, z, 4.2, paso=3.6)
        B.caja(xa - 1.2, xb + 1.2, -13, 6.5, 4.2, 4.55, "estuco"); Ls.piso(xa - 1.1, xb + 1.1, 4.05, 6.4, 4.19, "teca", abajo=True)
        K.forro(Ls, xa + 0.3, xb - 0.3, -11.7, z, 4.2); K.forro(Ls, -11.7, -8.5, xa + 0.3, z, 4.2, eje="y", cara=1); K.forro(Ls, -11.7, 4.0, xb - 0.3, z, 4.2, eje="y", cara=-1)
        Ls.piso(xa + 0.3, xb - 0.3, -11.7, 4.0, z + 0.012, "duela")
        zona = "concierge" if s < 0 else "boutique"
        K.cielo_raso(Ls, xa + 0.3, xb - 0.3, -11.7, 4.0, 4.2, cajillo=0.6, zona=zona)
        K.espejo(D, 25.25, -11.688, z + 0.2, z + 2.9, 2.2, rz=0, luz=True)
        K.apagador(D, xa + 0.312, -9.2, z, rz=-K.PI / 2, zona=zona)
        K.maceta(D, xb - 1.0, 3.1, z, r=0.34, alto=0.6, h=2.0); K.tapete(D, 22.2, 28.3, -6.5, 0.5, z + 0.02)
        if s < 0:
            K.escritorio(D, 25.25, -8.6, z, rz=K.PI, largo=2.2, zona=zona)
            K.sillon(D, 24.4, -5.6, z, rz=K.PI - 0.2); K.sillon(D, 26.1, -5.6, z, rz=K.PI + 0.2)
            K.sofa(D, 25.25, -0.6, z, largo=3.0, rz=K.PI); K.mesa_centro(D, 25.25, -2.6, z, 1.4, 0.7)
            K.cuadro(D, xb - 0.312, -4, z + 1.3, z + 2.9, 2.6, rz=K.PI / 2, arte="arte_mar")
        else:
            for k, y in enumerate((-9.5, -5.5, -1.5)):                      # repisas de boutique en el muro de piedra
                D.caja(xb - 0.75, xb - 0.3, y - 1.4, y + 1.4, z + 0.5 + 0.0, z + 0.56, "nogal", sin="X"); D.caja(xb - 0.7, xb - 0.3, y - 1.4, y + 1.4, z + 1.3, z + 1.35, "nogal", sin="X")
                D.caja(xb - 0.7, xb - 0.3, y - 1.4, y + 1.4, z + 2.1, z + 2.15, "nogal", sin="X")
                for q in range(4):
                    D.caja(xb - 0.62, xb - 0.38, y - 1.2 + q * 0.7, y - 0.85 + q * 0.7, z + 0.56 + (q % 3) * 0.8, z + 0.74 + (q % 3) * 0.8, ("tela_turquesa", "tela_coral", "tela_arena", "tela_blanca")[(q + k) % 4], sin="z")
                K.izquierda(D, xb - 0.31, y - 1.4, y + 1.4, z + 2.15, z + 2.2, "luz_indirecta")
            K.mesa_exhibe(D, 24.6, -5.6, z, rz=0.0); K.mesa_exhibe(D, 25.6, -1.2, z, rz=K.PI / 2, cubierta="nogal")
            for q, y in enumerate((-6.0, -2.6, 0.8)):
                K.perchero(D, 21.2, y, z, rz=K.PI / 2, largo=2.4, n=9)
            K.perchero(D, 23.6, -10.4, z, rz=0, largo=2.2, n=8); K.perchero(D, 27.6, 2.4, z, rz=0, largo=2.6, n=10)
            K.puff(D, 27.4, -9.6, z); K.puff(D, 28.3, -8.9, z, tela="tela_turquesa")
            D.caja(22.6, 24.6, 1.6, 2.6, z, z + 1.0, "nogal", sin="z"); D.caja(22.5, 24.7, 1.5, 2.7, z + 1.0, z + 1.05, "marmol"); K.lampara_mesa(D, 22.9, 2.1, z + 1.05, zona=zona)
        for PP, g in ((B, gB), (Ls, gL), (D, gD)):
            PP.espejo_x(g) if s < 0 else PP.cierra(g)
    K.escalones(B, -6, 6, -15, z, 4); K.escalones(B, -6, 6, 16, z, 4, dir_y=1)
    for x in (-30, -24, 24, 30):
        K.jardinera(Ls, x - 2, x + 2, 14.6, 15.6, z, 0.55, planta="hoja_clara" if abs(x) > 25 else "flor_buganvilia")
    return B, Ls, D


# ── Alberca principal de 48 × 20 m: borde infinito, asoleadero, bar dentro del agua y jacuzzi ─
def alberca():
    """Alberca de resort: borde infinito al frente (el agua rebosa a un canal), plataforma asoleadero con camastros
    dentro del agua, escalinata ancha para entrar caminando, isla-bar con palapa y bancos sumergidos, jacuzzi redondo
    de piedra, camas balinesas, camastros con sombrilla, bar con pérgola y sala de fuego. De noche se enciende por dentro."""
    B, Ls, D = Pieza("alberca__base"), Pieza("alberca__base_lisa"), Pieza("alberca__det")
    z = 0.5
    x0, x1, y0, y1 = -26.0, 22.0, -9.0, 11.0
    zf, zc = z - 1.35, z - 0.5                              # fondo del vaso y fondo del canal de rebose
    K.podio(B, -38, 38, -21, 22, z, hueco=(x0, x1, y0, y1 + 1.6))
    # Vaso (una sola cara hacia adentro), vertedero y canal
    Ls.piso(x0, x1, y0, y1, zf, "mosaico")
    K.frente(Ls, x0, x1, y0, zf, z, "mosaico"); K.derecha(Ls, x0, y0, y1 + 1.6, zf, z, "mosaico"); K.izquierda(Ls, x1, y0, y1 + 1.6, zf, z, "mosaico")
    Ls.caja(x0, x1, y1, y1 + 0.3, zf, z - 0.045, "mosaico", sin="zxX")
    Ls.piso(x0, x1, y1 + 0.3, y1 + 1.6, zc, "mosaico"); K.atras(Ls, x0, x1, y1 + 1.6, zc, z, "mosaico")
    Ls.piso(x0, x1, y0, y1 + 0.3, z - 0.04, "agua_alberca"); Ls.piso(x0, x1, y1 + 0.3, y1 + 1.6, z - 0.36, "agua_alberca")
    K.frente(Ls, x0, x1, y1 + 0.306, z - 0.36, z - 0.04, "agua_alberca")                      # la lámina de agua que rebosa
    for i in range(12):
        x = x0 + (i + 0.5) * (x1 - x0) / 12
        Ls.panel(x, y0 + 0.012, z - 0.8, z - 0.52, 0.36, "luz_alberca", rz=0); Ls.panel(x, y1 - 0.012, z - 0.8, z - 0.52, 0.36, "luz_alberca", rz=K.PI)
    # Asoleadero (30 cm de agua) con su escalón-banca, y escalinata ancha en la esquina
    Ls.caja(x0, -18.6, y0, y1, zf, z - 0.32, "mosaico", sin="zxyY"); Ls.caja(-18.6, -17.8, y0, y1, zf, z - 0.84, "mosaico", sin="zxyY")
    for i in range(5):
        Ls.panel(-18.588, y0 + 2 + i * 4, z - 0.72, z - 0.5, 0.36, "luz_alberca", rz=-K.PI / 2)
    for k in range(1, 5):
        Ls.caja(14.0, x1, y0, y0 + 0.55 * (5 - k), zf, zf + 0.27 * k, "mosaico", sin="zyX")
    for i in range(6):
        K.camastro_agua(D, -24.6 + (i % 3) * 2.0, (-5.2, 5.6)[i // 3], z - 0.32, rz=K.PI)
    for y in (-5.6, 5.2):
        K.sombrilla(D, -21.6, y, z - 0.32, r=2.0, alto=2.9)
    # Isla-bar dentro del agua: barra de piedra con cubierta de madera, palapa y bancos sumergidos
    bx, by = -6.0, 1.0
    K.tubo(Ls, bx, by, zf, z + 0.56, 2.7, "piedra_bola", seg=20, dentro=False)
    K.corona(Ls, bx, by, z + 0.56, 2.05, 3.05, "teca", seg=20); K.tubo(Ls, bx, by, z + 0.5, z + 0.56, 3.05, "teca", seg=20, dentro=False)
    K.tubo(Ls, bx, by, z - 0.3, z + 0.56, 2.05, "nogal", seg=20); Ls.disco(bx, by, z - 0.3, 2.05, "deck", seg=20)
    Ls.caja(bx - 0.6, bx + 0.6, by - 0.6, by + 0.6, z - 0.3, z + 1.9, "nogal", sin="z")
    K.puestos_barra(D, bx, by, z + 0.56, 3.03, [i * K.PI / 3 for i in range(6)], "barra_puesto_playa")
    for i, v in enumerate("CAD"):
        ae = i * 2 * K.PI / 3 + K.PI / 6
        K.conjunto(D, "barra_estacion", bx + 2.32 * math.cos(ae), by + 2.32 * math.sin(ae), z + 0.56, rz=ae + K.PI / 2, var=v)
    for a in range(4):
        ang = a * K.PI / 2
        D.panel(bx - 0.612 * math.sin(ang), by + 0.612 * math.cos(ang), z + 0.75, z + 1.75, 1.1, "botellas", rz=ang, uv=True)
        D.panel(bx - 0.606 * math.sin(ang), by + 0.606 * math.cos(ang), z + 0.68, z + 0.75, 1.1, "luz_botellero", rz=ang)
    for i in range(6):
        a = i * K.PI / 3
        Ls.cilindro(bx + 2.55 * math.cos(a), by + 2.55 * math.sin(a), z + 0.56, z + 3.3, 0.09, "madera_oscura", seg=6, tapas=False)
    Ls.cilindro(bx, by, z + 3.3, z + 5.7, 4.5, "paja", seg=16, r2=0.1, tapas=False)
    Ls.cilindro(bx, by, z + 3.08, z + 3.3, 4.62, "paja_borde", seg=16, r2=4.5, tapas=False)
    for i in range(10):
        a = i * K.PI / 5 + 0.2
        sx, sy = bx + 3.55 * math.cos(a), by + 3.55 * math.sin(a)
        D.cilindro(sx, sy, zf, z - 0.5, 0.2, "piedra_bola", seg=8)
        D.ancla("asiento", sx, sy, z - 0.5, rz=a + K.PI / 2, tipo="banco")
    for i in range(3):
        a = i * 2 * K.PI / 3 + 0.5
        K.lampara_colgante(D, bx + 1.6 * math.cos(a), by + 1.6 * math.sin(a), z + 4.4, cuelga=1.7, r=0.3, zona="bar_agua", ancla=(i == 0))
    # Jacuzzi redondo de piedra, con sus linternas
    K.jacuzzi(Ls, 30.0, 3.0, z, r=3.0, alto=0.45, prof=0.95)
    for a in (0.6, 2.2, 4.0, 5.4):
        K.linterna(D, 30 + 4.1 * math.cos(a), 3 + 4.1 * math.sin(a), z, alto=0.55)
    D.caja(33.9, 34.5, 5.6, 6.6, z, z + 0.46, "teca", sin="z"); D.caja(33.95, 34.45, 5.7, 6.5, z + 0.46, z + 0.62, "tela_blanca", sin="z")   # toallas
    # Atrás: camastros en pares con sombrilla. Al frente: camas balinesas y camastros viendo al mar
    for i in range(8):
        x = -24.5 + i * 5.6
        K.camastro(D, x, -12.4, z, rz=K.PI); K.camastro(D, x + 1.15, -12.4, z, rz=K.PI)
        K.sombrilla(D, x + 0.57, -14.2, z, r=1.9, tela="tela_blanca" if i % 2 else "tela_arena")
        D.caja(x + 0.42, x + 0.73, -12.0, -11.7, z, z + 0.36, "teca", sin="z")
    for i in range(6):
        x = -23.0 + i * 8.6
        K.cama_balinesa(D, x, 17.6, z, rz=K.PI, acento=("tela_turquesa", "tela_coral")[i % 2])
        K.camastro(D, x + 3.6, 15.4, z, rz=K.PI); K.camastro(D, x + 4.75, 15.4, z, rz=K.PI)
        K.linterna(D, x + 1.9, 14.2, z, alto=0.5)
    # Bar con pérgola, botellero y bancos
    K.pergola(Ls, -36.8, -29.2, -8.5, 8.5, z, z + 3.1)
    Ls.caja(-35.2, -34.4, -5.5, 5.5, z, z + 1.06, "piedra_muro", sin="z"); Ls.caja(-35.35, -34.2, -5.65, 5.65, z + 1.06, z + 1.12, "nogal")
    Ls.caja(-36.9, -36.6, -6.5, 6.5, z, z + 2.6, "piedra_muro", sin="z")
    for k in range(3):
        D.panel(-36.596, 0, z + 1.13 + k * 0.46, z + 1.53 + k * 0.46, 11.2, "luz_botellero", rz=-K.PI / 2)
        D.caja(-36.6, -36.36, -5.6, 5.6, z + 1.09 + k * 0.46, z + 1.13 + k * 0.46, "luz_botellero", sin="x")
        for j in range(11):                                    # botellas de verdad (fábrica de objetos)
            K.conjunto(D, "repisa_botellas", -36.48, -5.0 + j, z + 1.13 + k * 0.46, rz=-K.PI / 2, var="ABDCBAEDCBF"[(j + k * 4) % 11])
    for i in range(8):
        K.taburete(D, -33.6, -4.9 + i * 1.4, z, rz=K.PI / 2)
        K.conjunto(D, "barra_puesto_playa", -34.22, -4.9 + i * 1.4, z + 1.12, rz=K.PI / 2)
    for i, v in enumerate("CADC"):
        K.conjunto(D, "barra_estacion", -35.08, -4.2 + i * 2.8, z + 1.12, rz=K.PI / 2, var=v)
    for i in range(4):
        K.lampara_colgante(D, -34.8, -4.5 + i * 3.0, z + 3.3, cuelga=1.15, r=0.32, zona="bar_alberca", ancla=(i % 2 == 0))
    K.apagador(D, -36.588, 6.2, z, rz=-K.PI / 2, zona="bar_alberca")
    K.sala_exterior(D, -32.5, 13.5, z, rz=K.PI); K.sala_exterior(D, -32.5, -14.5, z, rz=0)
    # Sala de fuego junto al jacuzzi
    K.sala_exterior(D, 30.5, -13.0, z, rz=0); K.brasero(Ls, 30.5, -8.2, z, 0.7)
    K.sala_exterior(D, 31.0, 15.5, z, rz=K.PI)
    # Jardineras, macetas y escalinatas
    for x in (-36, -18, 0, 18, 36):
        K.jardinera(Ls, x - 2, x + 2, -20.8, -19.8, z, 0.55, planta="hoja" if x else "flor_buganvilia")
    for x in (-36, 36):
        K.jardinera(Ls, x - 2, x + 2, 20.8, 21.8, z, 0.55, planta="flor_buganvilia")
    for x, y in ((-27.5, -10.5), (23.5, -10.5), (-27.5, 13.5), (23.5, 13.5), (-9.0, -19.0), (9.0, -19.0)):
        K.maceta(D, x, y, z, r=0.36, alto=0.65, h=2.1)
    for x in (-30, -12, 6, 12, 24):
        K.linterna(D, x, -17.5, z, alto=0.55)
    K.escalones(B, -5, 5, -21, z, 3); K.escalones(B, -5, 5, 22, z, 3, dir_y=1)
    return B, Ls, D


# ── Restaurante principal: salón de doble altura y terrazas en abanico hacia el atardecer ───
def restaurante():
    """Salón de doble altura con dos entradas (cada una con su gran espejo, consola y flores), barra semicircular
    de mármol con botellero a contraluz, cava de vinos tras cristal, banca corrida con espejos, lámparas colgantes
    y tres terrazas en abanico con mesas, salas y fuego."""
    B, Ls, D = Pieza("restaurante__base"), Pieza("restaurante__base_lisa"), Pieza("restaurante__det")
    z = 2.4                       # el salón queda alto: las tres terrazas bajan 0.9 m cada una hasta el jardín

    def arco(r, a0=0.0, a1=math.pi, n=28, cy=-2.0):
        return [(r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]

    for k, (r, zz) in enumerate(((52, z - 1.8), (43, z - 0.9), (33, z))):
        B.poligono(arco(r), zz - 6.0, zz - 0.12, "piedra_muro")
        B.poligono(arco(r + 0.15), zz - 0.12, zz, "travertino" if k < 2 else "deck")
    B.caja(-34, 34, -24, -2, -6.0, z - 0.12, "piedra_muro"); B.caja(-34.1, 34.1, -24.1, -1.9, z - 0.12, z, "travertino")
    t = 8.4
    for a, b in ((-24, -16.4), (-14, 14), (16.4, 24)):
        B.caja(a, b, -20.3, -20, z, t, "piedra_muro")
    for sx in (-1, 1):
        Ls.caja(sx * 15.2 - 1.2, sx * 15.2 + 1.2, -20.3, -20, z + 3.2, t, "piedra_muro", sin="xXZ")
        Ls.caja(sx * 15.2 - 1.3, sx * 15.2 + 1.3, -20.36, -19.94, z + 3.2, z + 3.42, "nogal")
        K.puerta(D, sx * 15.2 - 1.2, -20.15, z, ancho=1.2, alto=3.2, rz=0, abre=-K.G(96)); K.puerta(D, sx * 15.2 + 1.2, -20.15, z, ancho=1.2, alto=3.2, rz=K.PI, abre=K.G(96))
        K.espejo(D, sx * 20.2, -20.0, z + 0.3, z + 3.3, 2.6, rz=0, luz=True); K.consola(D, sx * 20.2, -19.97, z, largo=2.2, lampara=True, zona="salon")
        K.maceta(D, sx * 17.6, -21.3, z, r=0.42, alto=0.75, h=2.4); K.maceta(D, sx * 12.8, -21.3, z, r=0.42, alto=0.75, h=2.4)
        K.linterna(D, sx * 16.9, -22.6, z, alto=0.6); K.linterna(D, sx * 13.5, -22.6, z, alto=0.6)
        K.apagador(D, sx * 17.0, -19.988, z, rz=0, zona="salon")
        # Portal de entrada: marquesina de madera con luz, celosías y jardineras con buganvilia
        Ls.caja(sx * 15.2 - 2.4, sx * 15.2 + 2.4, -22.4, -20.3, z + 3.5, z + 3.72, "nogal")
        Ls.piso(sx * 15.2 - 2.2, sx * 15.2 + 2.2, -22.2, -20.4, z + 3.495, "luz_indirecta", abajo=True)
        for dx in (-2.3, 2.3):
            Ls.caja(sx * 15.2 + dx - 0.1, sx * 15.2 + dx + 0.1, -22.4, -22.2, z, z + 3.5, "nogal", sin="zZ")
        D.ancla("luz", sx * 15.2, -21.3, z + 3.3, zona="salon", tipo="indirecta")
        for xa, xb in ((sx * 15.2 + 3.0, sx * 15.2 + 7.6), (sx * 15.2 - 7.6, sx * 15.2 - 3.0)):
            K.celosia_plana(Ls, xa, xb, -20.42, z + 0.6, t - 0.3)
            K.jardinera(Ls, xa, xb, -21.2, -20.5, z, 0.6, planta="hoja_clara")
    B.caja(-24.3, -24, -20, -2, z, t, "piedra_muro"); B.caja(24, 24.3, -20, -2, z, t, "piedra_muro")
    for i, x in enumerate((-24, -14.4, -4.8, 4.8, 14.4, 24)):
        B.caja(x - 0.3, x + 0.3, -2.3, -1.7, z, t, "teca")
        if i < 5 and i != 2:
            K.cristal(B, D, x + 0.3, x + 9.3, -2.0, z, t, paso=3.0)
    B.caja(-28, 28, -22.5, 4.5, t, t + 0.55, "estuco"); Ls.piso(-27.8, 27.8, -1.7, 4.3, t - 0.012, "teca", abajo=True)
    K.jardinera(Ls, -5.5, 5.5, -21.2, -20.5, z, 0.6, planta="flor_buganvilia")
    K.cuadro(D, 0, -20.312, z + 1.6, z + 4.6, 5.0, rz=K.PI, arte="arte_sol", marco_mat="bronce")
    B.caja(-28.02, 28.02, 4.4, 4.56, t - 0.1, t + 0.6, "teca")
    Ls.piso(-24, 24, -20, -2, z + 0.012, "duela")
    K.cielo_raso(Ls, -24, 24, -20, -2.3, t, cajillo=1.6, zona="salon", baja=0.3)
    # Barra semicircular de mármol con botellero a contraluz
    Ls.poligono(arco(4.6, 0, math.pi, 16, cy=-19.5), z, z + 1.08, "marmol")
    D.poligono(arco(4.95, 0, math.pi, 16, cy=-19.5), z + 1.08, z + 1.14, "nogal")
    D.caja(-4.2, 4.2, -19.99, -19.9, z + 1.2, z + 4.6, "bronce_oscuro", sin="y")
    K.barra_botellas(D, -4.0, 4.0, -19.9, z + 1.35, niveles=6, alto=0.5, reales=True)
    for i in range(9):
        a = math.pi * (i + 0.5) / 9
        K.taburete(D, 5.75 * math.cos(a), -19.5 + 5.75 * math.sin(a), z, rz=a + K.PI / 2)
    # Objetos de la barra (fábrica de objetos): un puesto por banco, estaciones del cantinero al fondo y exhibidores
    K.puestos_barra(D, 0, -19.5, z + 1.14, 4.93, [math.pi * (i + 0.5) / 9 for i in range(9)])
    for i, v in enumerate("ACBADCA"):
        K.conjunto(D, "barra_estacion", -3.6 + i * 1.2, -19.2, z + 1.14, rz=K.PI, var=v)
    for xe, ye, v in ((0.0, -17.6, "A"), (-2.4, -18.3, "B"), (2.4, -18.3, "B")):
        K.conjunto(D, "barra_exhibidor", xe, ye, z + 1.14, var=v)
    # Servicio: aparadores de meseros, cocina a la vista y pizarras de especiales en las entradas
    K.estacion_meseros(D, -8.0, -19.98, z, var="A"); K.estacion_meseros(D, -11.6, -19.98, z, var="B")
    K.estacion_meseros(D, -14.4, -2.35, z, rz=K.PI, var="B"); K.estacion_meseros(D, 14.4, -2.35, z, rz=K.PI, var="A")
    K.cocina_vista(D, 6.1, 13.3, -19.98, z)
    for sx in (-1, 1):
        K.conjunto(D, "entrada_restaurante", sx * 17.25, -21.9, z, rz=K.PI)
    for i in range(5):
        a = math.pi * (i + 0.5) / 5
        K.lampara_colgante(D, 4.75 * math.cos(a), -19.5 + 4.75 * math.sin(a), t - 0.3, cuelga=3.6, r=0.24, mat="laton", zona="barra", ancla=(i % 2 == 0))
    K.apagador(D, 4.6, -19.988, z, rz=0, zona="barra")
    # Cava de vinos tras cristal (muro poniente) y banca corrida con espejos (muro oriente)
    for k in range(7):
        D.panel(-23.988, -12.5, z + 0.3 + k * 0.5, z + 0.74 + k * 0.5, 11.0, "botellas", rz=-K.PI / 2, uv=[(0, 0), (9, 0), (9, 1), (0, 1)])
        D.caja(-23.99, -23.7, -18.0, -7.0, z + 0.25 + k * 0.5, z + 0.29 + k * 0.5, "luz_botellero", sin="x")
        if 2 <= k <= 4:                                        # a la altura de los ojos, botellas de verdad acostadas
            for j in range(11):
                K.conjunto(D, "cava_tramo", -23.985, -17.5 + j, z + 0.29 + k * 0.5, rz=-K.PI / 2, var="AB"[(j + k) % 2])
    K.cristal(Ls, D, -18.2, -6.8, -22.7, z, z + 4.0, eje="y", paso=2.85)
    Ls.caja(-24, -22.6, -18.3, -18.1, z, z + 4.0, "nogal", sin="zx"); Ls.caja(-24, -22.6, -6.9, -6.7, z, z + 4.0, "nogal", sin="zx"); Ls.caja(-24, -22.55, -18.3, -6.7, z + 4.0, z + 4.14, "nogal", sin="x")
    D.ancla("luz", -23.2, -12.5, z + 3.0, zona="cava", tipo="indirecta")
    Ls.caja(23.3, 24.0, -18.5, -4.0, z, z + 0.44, "nogal", sin="zX"); D.caja(23.32, 23.98, -18.45, -4.05, z + 0.44, z + 0.52, "capitone", sin="zX")
    D.caja(23.78, 24.0, -18.45, -4.05, z + 0.52, z + 1.25, "capitone", sin="zX")
    for i in range(3):
        K.espejo(D, 23.99, -16.0 + i * 4.75, z + 1.5, z + 4.3, 2.4, rz=K.PI / 2)
    for i in range(6):
        y = -17.2 + i * 2.45
        K.mesa_redonda(D, 22.5, y, z, r=0.42, sillas=0, puestos=(K.PI, 0.0)); K.silla(D, 21.55, y, z, rz=-K.PI / 2)
        D.ancla("asiento", 23.6, y, z + 0.52, rz=K.PI / 2, tipo="sofa")
    # Mesas: salón y tres terrazas
    for x in range(-18, 19, 4):
        for y in (-15.6, -11.2, -6.6):
            if (abs(x) < 9 and y < -12) or x > 18:
                continue
            ns = 4 if (x // 4 + int(y)) % 2 else 2
            K.mesa_redonda(D, x, y, z, r=0.62 if ns == 4 else 0.55, sillas=ns, giro=0.4 + (x % 3) * 0.3)
    for r, zz, n in ((28.5, z, 13), (38.5, z - 0.9, 17), (47.5, z - 1.8, 21)):
        for i in range(n):
            a = math.pi * (i + 0.5) / n
            if n == 21 and i in (0, 20):
                K.sala_exterior(D, r * math.cos(a), -2 + r * math.sin(a), zz, rz=a + K.PI / 2)
                continue
            K.mesa_redonda(D, r * math.cos(a), -2 + r * math.sin(a), zz, r=0.55 if i % 3 else 0.62, sillas=2 if i % 3 else 4, giro=a + K.PI / 2 + (0 if i % 3 else K.PI / 4), silla_mat="teca")
            if n > 13 and i % 2 == 0:
                K.sombrilla(D, (r + 0.9) * math.cos(a), -2 + (r + 0.9) * math.sin(a), zz, r=1.9, tela="tela_blanca" if n == 17 else "tela_arena")
            elif n == 13 and i % 3 == 1:
                K.maceta(D, (r - 2.6) * math.cos(a + 0.09), -2 + (r - 2.6) * math.sin(a + 0.09), zz, r=0.36, alto=0.6, h=2.0)
    pts = arco(51.9, n=28)
    for (xa, ya), (xb, yb) in zip(pts[:-1], pts[1:]):
        Ls.quad((xa, ya, z - 1.75), (xb, yb, z - 1.75), (xb, yb, z - 0.75), (xa, ya, z - 0.75), "vidrio_baranda")
    for r, zz in ((33.0, z), (43.0, z - 0.9), (51.6, z - 1.8)):
        for i in range(8):
            a = math.pi * (i + 0.5) / 8
            if abs(a - K.PI / 2) > 0.2:
                K.linterna(D, (r - 0.5) * math.cos(a), -2 + (r - 0.5) * math.sin(a), zz, alto=0.5)
    # Lámparas colgantes del salón y plantas junto a los pilares
    for i in range(9):
        for j in range(3):
            if abs(i - 4) < 2 and j == 0:
                continue
            K.lampara_colgante(D, -20 + i * 5, -16.4 + j * 5.6, t - 0.3, cuelga=2.3 + ((i + j) % 3) * 0.5, r=0.42, zona="salon", ancla=((i + j) % 3 == 0))
    for x in (-23.2, -14.4, 14.4, 23.2):
        K.maceta(D, x, -3.0, z, r=0.4, alto=0.7, h=2.6)
    for a in (0.5, 1.2, math.pi - 1.2, math.pi - 0.5):
        K.brasero(Ls, 49.5 * math.cos(a), -2 + 49.5 * math.sin(a), z - 1.8, 0.55)
    K.escalones(B, -18, 18, -24, z, 16)
    for r, zz, n in ((33.1, z, 6), (43.1, z - 0.9, 6), (52.1, z - 1.8, 4)):      # escalinatas entre terrazas
        K.escalones(B, -2.5, 2.5, -2 + r, zz, n, dir_y=1)
    return B, Ls, D


# ── Suite Retorno 100: 100 m² + terraza con alberca de inmersión (se puede entrar) ──────────
def suite():
    """Planta: estancia a la izquierda (tele en el muro de piedra), recámara al frente-derecha con la cama viendo
    a la estancia y al mar, baño completo al fondo-derecha (lavabo doble, espejo de cuerpo completo, regadera de
    cristal y tina exenta) y terraza con alberca de borde infinito."""
    B, D = _par("suite")
    z = 0.45
    pool = (2.2, 5.8, 5.2, 8.0)
    K.podio(B, -7.2, 7.2, -5.6, 8.0, z, hueco=pool)
    K.alberca(B, *pool, z, prof=1.1)
    t = 3.5
    B.caja(-6.25, 6.25, -5, 3, z - 0.02, z + 0.02, "duela")
    B.caja(-6.25, -4.6, -5.2, -5, z, t, "estuco"); B.caja(-3.5, 6.25, -5.2, -5, z, t, "estuco"); B.caja(-4.6, -3.5, -5.2, -5, 2.75, t, "estuco")
    B.caja(-6.45, -6.25, -5.2, 3, z, t, "piedra_muro"); B.caja(6.25, 6.45, -5.2, 3, z, t, "estuco")
    K.cristal(B, D, -6.25, -1.2, 3.0, z, t); K.cristal(B, D, 1.2, 6.25, 3.0, z, t)
    B.caja(-7.6, 7.6, -6.2, 5.2, t, t + 0.32, "estuco"); B.caja(-7.5, 7.5, 3.1, 5.1, t - 0.03, t, "teca")
    B.caja(-7.62, 7.62, 5.0, 5.22, t - 0.10, t + 0.36, "teca")                       # canto de madera del alero
    # Muros del baño (fondo derecho): puerta hacia la estancia
    B.caja(1.4, 1.52, -5, -2.5, z, t, "interior"); B.caja(1.4, 1.52, -1.5, -1.2, z, t, "interior"); B.caja(1.4, 1.52, -2.5, -1.5, 2.75, t, "interior")
    B.caja(1.4, 6.25, -1.32, -1.2, z, t, "interior")
    B.piso(1.52, 6.25, -5, -1.32, z + 0.024, "marmol")
    # Forros interiores cálidos y plafones con cajillo de luz indirecta
    K.forro(B, -6.25, -4.6, -5.0, z, t, cara=1); K.forro(B, -3.5, 1.4, -5.0, z, t, cara=1); K.forro(B, 1.52, 6.25, -5.0, z, t, cara=1)
    K.forro(B, -1.2, 3.0, 6.25, z, t, eje="y", cara=-1); K.forro(B, -5.0, -1.32, 6.25, z, t, eje="y", cara=-1)
    K.cielo_raso(B, -6.25, 1.4, -5, 3, t, zona="sala"); K.cielo_raso(B, 1.52, 6.25, -1.2, 3, t, zona="recamara"); K.cielo_raso(B, 1.52, 6.25, -5, -1.32, t, cajillo=0.3, zona="bano")
    K.apagador(D, -3.3, -4.985, z, rz=0, zona="sala"); K.apagador(D, 1.385, -1.0, z, rz=K.PI / 2, zona="recamara"); K.apagador(D, 1.535, -2.75, z, rz=-K.PI / 2, zona="bano")
    K.puerta(D, -4.6, -5.1, z, ancho=1.1, alto=2.3, rz=0, abre=K.G(80))
    # Recámara: cama king contra el muro derecho, cortinas y arte
    K.cama_king(D, 5.05, 0.9, z, rz=K.PI / 2, zona="recamara")
    K.tapete(D, 2.3, 5.6, -0.7, 2.6, z + 0.02)
    K.cuadro(D, 3.6, -1.19, z + 1.25, z + 2.35, 0.9, rz=0, arte="arte_palma"); K.cuadro(D, 2.45, -1.19, z + 1.25, z + 2.35, 0.9, rz=0, arte="arte_sol")
    K.cortina(D, 5.3, 6.2, 2.88, z + 0.03, t - 0.05); K.cortina(D, -6.2, -5.3, 2.88, z + 0.03, t - 0.05)
    K.cortina(D, 1.25, 1.75, 2.88, z + 0.03, t - 0.05, pliegues=4); K.cortina(D, -1.75, -1.25, 2.88, z + 0.03, t - 0.05, pliegues=4)
    K.maceta(D, 1.9, 2.5, z, r=0.26, alto=0.5, h=1.5)
    # Estancia: tele con el océano en el muro de piedra, sofá, dos sillones, mesa de centro y tapete
    K.tv(D, -6.24, -0.6, z, rz=-K.PI / 2, ancho=1.7, consola=2.6, zona="sala")
    K.sofa(D, -2.45, -0.6, z, largo=2.9, rz=K.PI / 2, cojines=("tela_arena", "tela_turquesa", "capitone"))
    K.sillon(D, -4.3, 1.55, z, rz=K.PI + 0.25); K.sillon(D, -4.3, -2.75, z, rz=-0.25)
    K.mesa_centro(D, -4.2, -0.6, z, 0.8, 1.4)
    K.tapete(D, -5.5, -1.8, -2.9, 1.7, z + 0.02)
    K.lampara_pie(D, -2.3, 1.5, z, zona="sala"); K.mesa_lateral(D, -2.5, -2.45, z)
    K.escritorio(D, -1.2, -4.98, z, rz=0, largo=1.7, zona="sala", espejo_arriba=True)
    K.closet(D, 0.8, -3.4, z, largo=2.6, rz=K.PI / 2)
    K.cuadro(D, -5.4, -4.985, z + 1.1, z + 2.5, 1.15, rz=0, arte="arte_mar")
    K.maceta(D, -5.75, 2.45, z, r=0.3, alto=0.55, h=1.8); K.florero(D, -6.0, 0.35, z + 0.62, h=0.42)
    # Baño: lavabo doble con espejo, espejo de cuerpo completo, regadera de lluvia, tina exenta y sanitario
    K.tocador_doble(D, 3.2, -4.985, z, rz=0, largo=2.3, zona="bano")
    K.espejo(D, 1.535, -3.75, z + 0.12, z + 2.25, 0.95, rz=-K.PI / 2, luz=True)
    K.regadera(D, 5.55, -4.99, z + 0.02, rz=0, ancho=1.36, fondo=1.5)
    K.tina(D, 3.7, -2.25, z + 0.024, rz=K.PI / 2)
    K.wc(D, 6.24, -2.75, z + 0.02, rz=K.PI / 2)
    K.maceta(D, 1.85, -1.65, z + 0.02, r=0.2, alto=0.4, h=1.1)
    K.lampara_colgante(D, 3.7, -2.25, t - 0.13, cuelga=0.9, r=0.26, zona="bano")
    # Terraza: deck, camastros, diván, sala de fuego y alberca de borde infinito con escalón de entrada
    B.caja(-7.2, 1.8, 3.2, 8.0, z, z + 0.04, "deck")
    B.caja(2.2, 5.8, 5.2, 5.75, z - 0.75, z - 0.35, "mosaico")                        # escalón-banca dentro del agua
    K.camastro(D, -5.9, 6.3, z + 0.04, rz=K.PI); K.camastro(D, -4.6, 6.3, z + 0.04, rz=K.PI)
    K.mesa_lateral(D, -5.25, 5.6, z + 0.04, r=0.2, alto=0.4, mat="teca")
    K.sombrilla(D, -5.25, 4.9, z + 0.04)
    K.daybed(D, -1.4, 4.3, z + 0.04, rz=0, largo=2.3)
    K.mesa_centro(D, -1.4, 5.6, z + 0.04, 1.1, 0.6, mat="teca", decor=False); K.linterna(D, -1.15, 5.6, z + 0.41, alto=0.3)
    for x, y in ((-7.0, 7.8), (1.6, 7.8), (6.6, 4.9)):
        K.linterna(D, x, y, z + (0.04 if x < 2 else 0), alto=0.55)
    K.brasero(B, 0.9, 7.1, z + 0.04, 0.42)
    K.maceta(D, -6.9, 3.6, z + 0.04, r=0.3, alto=0.55, h=1.7); K.maceta(D, 6.7, 3.4, z, r=0.3, alto=0.55, h=1.7)
    K.escalones(B, -5.2, -2.9, -5.6, z, 3)
    K.jardinera(B, -7.2, -5.6, -5.6, -4.9, z, planta="hoja_clara"); K.jardinera(B, 0.5, 7.2, -5.9, -5.3, z, planta="flor_buganvilia")
    D.ancla("luz", -1.4, 5.0, z + 2.6, zona="terraza", tipo="indirecta")
    return B, D


# ── Piezas menores ──────────────────────────────────────────────────────────────────────────
def tienda():
    """Boutique de 12 × 7 m: vitrina de cristal, percheros, mesas de exhibición, repisas iluminadas, mostrador y espejo."""
    B, Ls, D = Pieza("tienda__base"), Pieza("tienda__base_lisa"), Pieza("tienda__det")
    z, t = 0.3, 3.6
    B.caja(-7, 7, -5, 5.6, -2, z, "travertino")
    B.caja(-6, 6, -4.2, -4, z, t, "estuco"); B.caja(-6.2, -6, -4.2, 3, z, t, "piedra_muro"); B.caja(6, 6.2, -4.2, 3, z, t, "estuco_arena")
    K.cristal(B, D, -6, -1, 3, z, t); K.cristal(B, D, 1, 6, 3, z, t)
    B.caja(-7.2, 7.2, -5, 5.2, t, t + 0.3, "estuco"); Ls.piso(-7.1, 7.1, 3.05, 5.1, t - 0.012, "teca", abajo=True); B.caja(-7.22, 7.22, 5.1, 5.24, t - 0.08, t + 0.34, "teca")
    Ls.piso(-6, 6, -4, 3, z + 0.012, "duela"); K.forro(Ls, -6, 6, -4, z, t); K.forro(Ls, -4, 3, 6, z, t, eje="y", cara=-1)
    K.cielo_raso(Ls, -6, 6, -4, 3, t, cajillo=0.5, zona="tienda")
    for k in range(3):                                           # repisas iluminadas en el muro del fondo
        zz = z + 0.6 + k * 0.75
        D.caja(-5.6, 1.6, -3.99, -3.6, zz, zz + 0.045, "nogal", sin="y"); K.frente(D, -5.6, 1.6, -3.985, zz + 0.045, zz + 0.09, "luz_indirecta")
        for q in range(9):
            D.caja(-5.4 + q * 0.78, -5.0 + q * 0.78, -3.92, -3.66, zz + 0.045, zz + 0.2 + ((q + k) % 3) * 0.07, ("tela_turquesa", "tela_coral", "tela_arena", "tela_blanca", "paja")[(q + 2 * k) % 5], sin="z")
    K.espejo(D, 3.9, -3.988, z + 0.15, z + 2.5, 1.2, rz=0, luz=True)
    K.perchero(D, -5.2, -0.6, z, rz=K.PI / 2, largo=3.6, n=12); K.perchero(D, 5.3, -1.6, z, rz=K.PI / 2, largo=3.0, n=10)
    K.mesa_exhibe(D, -2.2, -0.4, z); K.mesa_exhibe(D, 1.6, 0.9, z, cubierta="nogal", rz=0.3)
    D.caja(2.4, 5.2, -2.6, -1.9, z, z + 1.0, "nogal", sin="z"); D.caja(2.3, 5.3, -2.7, -1.8, z + 1.0, z + 1.05, "marmol"); K.lampara_mesa(D, 4.9, -2.25, z + 1.05, zona="tienda"); K.florero(D, 2.8, -2.25, z + 1.05, h=0.5)
    K.puff(D, 4.6, 1.6, z); K.tapete(D, -4.2, 3.6, -2.0, 2.2, z + 0.02)
    K.apagador(D, 5.988, 2.3, z, rz=K.PI / 2, zona="tienda")
    for sx in (-1, 1):
        K.maceta(D, sx * 6.4, 4.4, z, r=0.34, alto=0.6, h=1.9); K.lampara_colgante(D, sx * 2.6, 0.4, t - 0.14, cuelga=1.0, r=0.34, zona="tienda", ancla=sx > 0)
    return B, Ls, D


def spa():
    """Spa: recepción bajo palapa frente al espejo de agua, sala de masajes (poniente) y circuito de aguas con
    jacuzzis, divanes y tocador con espejos (oriente); todo tras celosías de madera."""
    B, Ls, D = Pieza("spa__base"), Pieza("spa__base_lisa"), Pieza("spa__det")
    z, t = 0.5, 3.8
    espejo = (-5.0, 5.0, 3.0, 11.0)
    K.podio(B, -22, 22, -14, 14, z, hueco=espejo, piso="caliza")
    K.alberca(Ls, *espejo, z, prof=0.4, luz=False)
    for s in (-1, 1):
        gs = [P.inicio() for P in (B, Ls, D)]
        x0, x1 = 8.0, 20.0
        zona = "aguas" if s > 0 else "masajes"
        B.caja(x0, x1, -11, -10.8, z, t, "estuco_arena"); B.caja(x0, x1, 10.8, 11, z, t, "estuco_arena"); B.caja(x1 - 0.2, x1, -11, 11, z, t, "piedra_muro")
        K.celosia_plana(Ls, -10.8, -1.3, x0, z, t, eje="y"); K.celosia_plana(Ls, 1.3, 10.8, x0, z, t, eje="y")
        Ls.caja(x0 - 0.08, x0 + 0.08, -1.3, 1.3, z + 2.5, t, "nogal", sin="Z")
        B.caja(x0 - 1.3, x1 + 1.0, -12, 12, t, t + 0.3, "estuco")
        Ls.piso(x0, x1 - 0.2, -10.8, 10.8, z + 0.012, "duela")
        K.forro(Ls, x0, x1 - 0.2, -10.8, z, t); K.forro(Ls, x0, x1 - 0.2, 10.8, z, t, cara=-1)
        K.cielo_raso(Ls, x0, x1 - 0.2, -10.8, 10.8, t, cajillo=0.8, zona=zona)
        K.apagador(D, x0 + 1.2, -10.788, z, rz=0, zona=zona)
        K.maceta(D, x0 + 0.8, 2.0, z, r=0.36, alto=0.65, h=2.2); K.maceta(D, x0 + 0.8, -2.0, z, r=0.36, alto=0.65, h=2.2)
        if s < 0:                                               # sala de masajes: tres cabinas abiertas con cortina de gasa
            for i, y in enumerate((-7.4, 0.0, 7.4)):
                for dx in (13.0, 16.4):
                    D.caja(dx - 0.42, dx + 0.42, y - 1.0, y + 1.0, z + 0.62, z + 0.76, "tela_blanca"); D.caja(dx - 0.36, dx + 0.36, y - 0.9, y + 0.9, z, z + 0.62, "teca", sin="zZ")
                    D.caja(dx - 0.3, dx + 0.3, y + 0.55, y + 0.85, z + 0.76, z + 0.84, "tela_arena", sin="z"); D.ancla("asiento", dx, y - 0.2, z + 0.76, rz=K.PI, tipo="cama")
                K.linterna(D, 14.7, y - 0.6, z, alto=0.45); K.florero(D, 19.3, y, z + 0.9, h=0.5)
                D.caja(18.9, 19.78, y - 0.8, y + 0.8, z + 0.84, z + 0.9, "nogal", sin="X"); K.izquierda(D, 19.79, y - 0.8, y + 0.8, z + 0.78, z + 0.84, "luz_indirecta")
                K.lampara_colgante(D, 14.7, y, t - 0.2, cuelga=1.0, r=0.36, zona=zona, ancla=(i == 1))
                if i < 2:
                    K.cortina(D, 11.0, 19.6, y + 3.7, z + 0.05, t - 0.22, mat="gasa", pliegues=14)
        else:                                                   # circuito de aguas
            K.jacuzzi(Ls, 14.2, -6.4, z, r=2.3, alto=0.45, prof=0.9, seg=18); K.jacuzzi(Ls, 14.2, 0.2, z, r=1.7, alto=0.45, prof=0.9, seg=16)
            for i in range(3):
                K.daybed(D, 18.6, 4.0 + i * 2.3, z, rz=K.PI / 2, largo=1.9, acento="tela_turquesa")
            K.tocador_doble(D, 14.0, 10.788, z, rz=K.PI, largo=3.2, zona=zona); K.espejo(D, 19.788, -9.0, z + 0.15, z + 2.6, 1.4, rz=K.PI / 2, luz=True)
            K.regadera(D, 19.79, -3.4, z + 0.02, rz=K.PI / 2, ancho=1.6, fondo=1.5)
            D.caja(9.2, 9.8, 5.0, 7.4, z, z + 0.46, "teca", sin="z"); D.caja(9.25, 9.75, 5.2, 7.2, z + 0.46, z + 0.7, "tela_blanca", sin="z")
            for y in (-6.4, 0.2, 6.0):
                K.lampara_colgante(D, 16.6, y, t - 0.2, cuelga=0.9, r=0.34, zona=zona, ancla=(y == 0.2))
        for P, g in zip((B, Ls, D), gs):
            P.espejo_x(g) if s < 0 else P.cierra(g)
    for x in (-6, 6):
        for y in (-9, -3):
            K.columna(Ls, x, y, z, 5.0, 0.22)
    K.techo_paja(Ls, -6.5, 6.5, -9.5, -2.5, 5.0, 4.2, vuelo=1.8)
    D.caja(-3, 3, -8.5, -7.7, z, z + 1.05, "marmol", sin="z"); D.caja(-3.1, 3.1, -8.6, -7.6, z + 1.05, z + 1.1, "nogal"); K.frente(D, -3, 3, -7.69, z + 0.02, z + 0.1, "luz_indirecta")
    Ls.caja(-4.2, 4.2, -9.9, -9.6, z, z + 3.4, "piedra_muro", sin="z")
    K.espejo(D, 0, -9.6, z + 1.3, z + 3.0, 3.0, rz=0, luz=True); K.florero(D, -2.3, -8.1, z + 1.1, h=0.7); K.lampara_mesa(D, 2.4, -8.1, z + 1.1, zona="recepcion")
    K.apagador(D, 3.8, -9.588, z, rz=0, zona="recepcion")
    for sx in (-1, 1):
        K.sofa(D, sx * 4.3, -4.6, z, largo=2.4, rz=sx * -K.PI / 2); K.mesa_lateral(D, sx * 4.4, -2.9, z)
        K.maceta(D, sx * 5.4, -6.8, z, r=0.34, alto=0.6, h=2.0); K.linterna(D, sx * 5.6, 2.4, z, alto=0.5); K.linterna(D, sx * 5.6, 11.4, z, alto=0.5)
        K.lampara_colgante(D, sx * 2.6, -6.0, 6.6, cuelga=2.6, r=0.42, zona="recepcion", ancla=sx > 0)
        K.daybed(D, sx * 6.6, 7.0, z, rz=sx * -K.PI / 2, largo=2.0)
    for x in (-16, 16):
        K.jardinera(Ls, x - 3, x + 3, 12.4, 13.4, z, 0.5, planta="flor_blanca")
    K.escalones(B, -4, 4, -14, z, 3)
    return B, Ls, D


def cabina_spa():
    """Cabina de masaje en pareja: dos camas con toallas, gasas, linternas y lámpara de ratán bajo techo de palma."""
    B, Ls, D = Pieza("cabina_spa__base"), Pieza("cabina_spa__base_lisa"), Pieza("cabina_spa__det")
    z = 0.4
    B.caja(-3.6, 3.6, -3.2, 4.2, -2, z, "deck")
    B.caja(-3, 3, -2.7, -2.5, z, 2.9, "estuco_arena"); B.caja(-3.2, -3, -2.7, 2.5, z, 2.9, "estuco_arena"); B.caja(3, 3.2, -2.7, 2.5, z, 2.9, "estuco_arena")
    K.celosia_plana(Ls, -3, -0.9, 2.5, z, 2.9); K.celosia_plana(Ls, 0.9, 3, 2.5, z, 2.9)
    K.techo_paja(Ls, -3.2, 3.2, -2.7, 2.7, 2.9, 2.6, vuelo=0.9)
    for sx in (-1.0, 1.0):
        D.caja(sx - 0.42, sx + 0.42, -1.5, 0.5, z + 0.62, z + 0.76, "tela_blanca"); D.caja(sx - 0.36, sx + 0.36, -1.4, 0.4, z, z + 0.62, "teca", sin="zZ")
        D.caja(sx - 0.3, sx + 0.3, 0.1, 0.4, z + 0.76, z + 0.84, "tela_arena", sin="z"); D.ancla("asiento", sx, -0.6, z + 0.76, rz=K.PI, tipo="cama")
        K.cortina(D, sx * 0.95 - 0.25, sx * 0.95 + 0.25, 2.38, z + 0.05, 2.85, mat="gasa", pliegues=4)
    D.caja(-0.9, 0.9, -2.49, -2.15, z + 0.8, z + 0.85, "nogal", sin="y"); K.florero(D, -0.5, -2.3, z + 0.85, h=0.45); K.frente(D, -0.9, 0.9, -2.488, z + 0.74, z + 0.8, "luz_indirecta")
    K.linterna(D, 0.5, -2.3, z + 0.85, alto=0.3); K.linterna(D, 2.5, -2.0, z, alto=0.45); K.maceta(D, -2.5, -2.0, z, r=0.26, alto=0.5, h=1.5)
    K.lampara_colgante(D, 0, -0.5, 4.3, cuelga=1.7, r=0.34, zona="cabina"); K.apagador(D, 2.988, 1.9, z, rz=K.PI / 2, zona="cabina")
    return B, Ls, D


def club_playa():
    """Bar de playa: gran palapa redonda, barra de piedra con botellero al centro, bancos, salas y lámparas."""
    B, Ls, D = Pieza("club_playa__base"), Pieza("club_playa__base_lisa"), Pieza("club_playa__det")
    z = 0.35
    B.cilindro(0, 0, -2, z, 9.0, "deck", seg=28)
    K.tubo(Ls, 0, 0, z, z + 1.08, 3.4, "piedra_bola", seg=20, dentro=False); K.corona(Ls, 0, 0, z + 1.08, 2.7, 3.75, "teca", seg=20)
    K.tubo(Ls, 0, 0, z + 1.02, z + 1.08, 3.75, "teca", seg=20, dentro=False); K.tubo(Ls, 0, 0, z, z + 1.08, 2.7, "nogal", seg=20)
    Ls.cilindro(0, 0, z, z + 2.3, 1.0, "nogal", seg=8)
    for a in range(8):
        ang = a * K.PI / 4 + K.PI / 8
        D.panel(1.0 * math.cos(K.PI / 8) * -math.sin(ang) * 1.012, 1.0 * math.cos(K.PI / 8) * math.cos(ang) * 1.012, z + 1.15, z + 2.15, 0.74, "botellas", rz=ang, uv=True)
        D.panel(1.0 * math.cos(K.PI / 8) * -math.sin(ang) * 1.008, 1.0 * math.cos(K.PI / 8) * math.cos(ang) * 1.008, z + 1.09, z + 1.15, 0.74, "luz_botellero", rz=ang)
    for i in range(8):
        a = i * K.PI / 4
        Ls.cilindro(6.5 * math.cos(a), 6.5 * math.sin(a), z, z + 3.4, 0.13, "madera_oscura", seg=8, tapas=False)
    Ls.cilindro(0, 0, z + 3.4, z + 7.2, 8.4, "paja", seg=20, r2=0.15, tapas=False)
    Ls.cilindro(0, 0, z + 3.15, z + 3.4, 8.55, "paja_borde", seg=20, r2=8.4, tapas=False)
    for i in range(14):
        a = i * 2 * K.PI / 14
        K.taburete(D, 4.45 * math.cos(a), 4.45 * math.sin(a), z, rz=a + K.PI / 2)
    # Objetos de la barra (fábrica de objetos): un puesto por banco y siete estaciones del cantinero por dentro
    K.puestos_barra(D, 0, 0, z + 1.08, 3.73, [i * 2 * K.PI / 14 for i in range(14)], "barra_puesto_playa")
    for i, v in enumerate("CADCBAC"):
        ae = (i + 0.5) * 2 * K.PI / 7
        K.conjunto(D, "barra_estacion", 2.97 * math.cos(ae), 2.97 * math.sin(ae), z + 1.08, rz=ae + K.PI / 2, var=v)
    K.conjunto(D, "entrada_restaurante", 6.0 * math.cos(K.G(250)), 6.0 * math.sin(K.G(250)), z, rz=K.G(250) + K.PI / 2 + K.PI)
    for i in range(6):
        a = i * K.PI / 3
        K.lampara_colgante(D, 3.1 * math.cos(a), 3.1 * math.sin(a), z + 5.6, cuelga=2.6, r=0.32, zona="bar", ancla=(i % 2 == 0))
    for i in range(4):
        a = i * K.PI / 2 + K.PI / 8
        g = D.inicio()
        K.sillon(D, -0.7, 0, 0, rz=-0.3, tela="tela_blanca", madera="teca"); K.sillon(D, 0.7, 0, 0, rz=0.3, tela="tela_blanca", madera="teca"); K.mesa_lateral(D, 0, 0.5, 0, mat="teca"); K.linterna(D, 0, 0.5, 0.5, alto=0.28)
        D.mueve_desde(g, (7.6 * math.cos(a), 7.6 * math.sin(a), z), a - K.PI / 2)
    K.apagador(D, 0, 1.012, z + 0.0, rz=0, zona="bar")
    return B, Ls, D


def club_nautico():
    """Club náutico de dos niveles: recepción con espejo, sala y bar abajo; restaurante-mirador arriba (se sube por
    la escalera interior); terraza con mesas y tablas de surf listas para salir al mar."""
    B, Ls, D = Pieza("club_nautico__base"), Pieza("club_nautico__base_lisa"), Pieza("club_nautico__det")
    z, t1, z2, t2 = 0.5, 3.7, 4.0, 7.2
    K.podio(B, -16, 16, -10, 14, z, piso="deck")
    B.caja(-12, -9.2, -8, -7.8, z, t2, "estuco"); B.caja(-7.6, 12, -8, -7.8, z, t2, "estuco"); B.caja(-9.2, -7.6, -8, -7.8, z + 2.6, t2, "estuco")
    B.caja(-12.2, -12, -8, 2, z, t2, "estuco"); B.caja(12, 12.2, -8, 2, z, t2, "piedra_muro")
    K.cristal(B, D, -12, -1.2, 2, z, t1, paso=3.6); K.cristal(B, D, 1.2, 12, 2, z, t1, paso=3.6)
    K.marco(B, -13, 13, -9, 5, 0.6, 7.6, -7.78, -6.4, t1, z2, "estuco")
    K.cristal(B, D, -12, -1.2, 2, z2, t2, paso=3.6); K.cristal(B, D, 1.2, 12, 2, z2, t2, paso=3.6)
    B.caja(-13.5, 13.5, -9.5, 5.5, t2, t2 + 0.35, "estuco"); B.caja(-13.52, 13.52, 5.4, 5.56, t2 - 0.08, t2 + 0.4, "teca")
    K.baranda(Ls, -13, 13, 4.9, z2); K.baranda(Ls, 2, 4.9, -13, z2, eje="y"); K.baranda(Ls, 2, 4.9, 13, z2, eje="y")
    Ls.piso(-12, 12, -7.8, 2, z + 0.012, "duela"); Ls.piso(-12, 0.6, -7.8, 2, z2 + 0.012, "duela"); Ls.piso(0.6, 12, -6.4, 2, z2 + 0.012, "duela"); Ls.piso(7.6, 12, -7.8, -6.4, z2 + 0.012, "duela")
    for zz, tt, zona in ((z, t1, "club"), (z2, t2, "mirador")):
        K.forro(Ls, -12, -9.2, -7.8, zz, tt) if zz == z else K.forro(Ls, -12, 12, -7.8, zz, tt)
        K.forro(Ls, -7.6, 12, -7.8, zz, tt) if zz == z else None
        K.forro(Ls, -7.8, 2, -12, zz, tt, eje="y", cara=1)
        K.cielo_raso(Ls, -12, 12, -7.8, 2, tt, cajillo=0.8, zona=zona)
    _tramo(Ls, D, (10.6, -7.1, z), (0.6, -7.1, z2), 1.3, ne=20)
    K.baranda(Ls, 0.6, 7.6, -6.36, z2); K.baranda(Ls, -7.78, -6.36, 7.64, z2, eje="y")
    K.puerta(D, -9.2, -7.9, z, ancho=1.6, alto=2.6, rz=0, abre=K.G(100))
    # Planta baja: recepción, sala y bar
    K.espejo(D, -11.988, -5.0, z + 0.2, z + 2.8, 2.0, rz=-K.PI / 2, luz=True); K.consola(D, -11.97, -5.0, z, rz=-K.PI / 2, largo=2.2, lampara=True, zona="club")
    K.apagador(D, -7.2, -7.788, z, rz=0, zona="club")
    K.sala_interior(D, -6.5, -2.6, z, rz=0, largo=3.2, zona="club"); K.sala_interior(D, -0.5, -1.6, z, rz=K.PI / 2, largo=2.6, zona="club", lampara=False, acento="tela_coral")
    D.caja(5.0, 11.0, -3.2, -2.5, z, z + 1.06, "piedra_muro", sin="z"); D.caja(4.85, 11.15, -3.35, -2.35, z + 1.06, z + 1.12, "nogal")
    K.barra_botellas(D, 5.2, 10.8, -4.6, z + 1.1, niveles=3); D.caja(5.0, 11.0, -4.7, -4.3, z, z + 1.06, "nogal", sin="z")
    for i in range(6):
        K.taburete(D, 5.5 + i, -1.8, z, rz=K.PI)
    for i in range(3):
        K.lampara_colgante(D, 6.0 + i * 2, -2.85, t1 - 0.2, cuelga=1.1, r=0.26, mat="laton", zona="club", ancla=(i == 1))
    K.maceta(D, -11.2, 1.2, z, r=0.36, alto=0.65, h=2.2); K.maceta(D, 11.2, 1.2, z, r=0.36, alto=0.65, h=2.2)
    K.cuadro(D, -3.0, -7.788, z + 1.2, z + 2.8, 2.6, rz=0, arte="arte_mar")
    # Planta alta: restaurante-mirador
    for i in range(5):
        K.mesa_redonda(D, -9.6 + i * 4.6, -0.8, z2, sillas=4, mantel=False, giro=0.4 + i)
        if i < 4:
            K.mesa_redonda(D, -9.6 + i * 3.2, -4.6, z2, sillas=2, mantel=False, giro=i) if -9.6 + i * 3.2 < -0.5 else None
    K.cuadro(D, -6.0, -7.788, z2 + 1.1, z2 + 2.6, 3.0, rz=0, arte="arte_sol"); K.apagador(D, 9.6, -7.788, z2, rz=0, zona="mirador")
    for i in range(4):
        K.lampara_colgante(D, -8 + i * 5.3, -2.5, t2 - 0.2, cuelga=1.0, r=0.36, zona="mirador", ancla=(i % 2 == 0))
    # Terraza: mesas con sombrilla y tablas listas
    for i in range(5):
        K.mesa_redonda(D, -10 + i * 5, 9, z, sillas=4, mantel=False, vela=False, silla_mat="teca"); K.sombrilla(D, -10 + i * 5, 9, z, r=1.7, tela="tela_turquesa" if i % 2 else "tela_blanca")
    Ls.caja(13.2, 15.4, -6.0, -5.9, z + 1.5, z + 1.6, "teca"); Ls.caja(13.2, 13.3, -6.0, -5.9, z, z + 1.5, "teca", sin="zZ"); Ls.caja(15.3, 15.4, -6.0, -5.9, z, z + 1.5, "teca", sin="zZ")
    for i, tela in enumerate(("tela_turquesa", "tela_coral", "tela_blanca", "tela_arena", "tela_turquesa")):
        D.caja(13.35 + i * 0.42, 13.65 + i * 0.42, -5.86, -5.78, z + 0.03, z + 2.5, tela, rx=K.G(-9), pivote=(0, -5.8, z))
    for sx in (-14.5, 14.5):
        K.linterna(D, sx, 13.0, z, alto=0.55); K.linterna(D, sx, 4.0, z, alto=0.55)
    return B, Ls, D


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
    for x in (-0.45, 0.45):
        B.ancla("asiento", x, 0.03, 0.46, rz=0, tipo="banco")
    return B, D


MODELOS = {f.__name__: f for f in (villa, ala, horizonte, lobby, alberca, restaurante, suite, tienda, spa, cabina_spa, club_playa,
                                   club_nautico, staff, mirador, yate, marina, pista, avion, camastro, sombrilla, palapa, farol, banca)}
BISEL = {"villa": 0.03, "ala": 0.03, "horizonte": 0.04, "lobby": 0.03, "alberca": 0.03, "restaurante": 0.04, "suite": 0.025, "tienda": 0.03,
         "spa": 0.03, "club_nautico": 0.03, "yate": 0.05}


def _variante(nombre, espejo=False, cambia=None):
    """Variante de la villa: en espejo y/o con otra paleta, para que 80 villas no se vean clonadas.
    (Las anclas se reflejan junto con la geometría.)"""
    def f():
        piezas = villa()
        for P in piezas:
            P.nombre = nombre + "__" + P.nombre.split("__")[1]
            if espejo:
                P.espejo_x()
            if cambia:
                P.mats = [cambia.get(m, m) for m in P.mats]
        return piezas
    f.__name__ = nombre
    return f


MODELOS["villa_b"] = _variante("villa_b", espejo=True, cambia={"tela_turquesa": "tela_coral", "flor_buganvilia": "flor_blanca"})
MODELOS["villa_c"] = _variante("villa_c", cambia={"estuco": "estuco_arena", "piedra_muro": "piedra_volcanica", "tela_turquesa": "tela_arena"})
BISEL["villa_b"] = BISEL["villa_c"] = BISEL["villa"]
