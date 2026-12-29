# RLR · Isla La Encantada — Ricardo López Reyero
# Arquitectura del resort: tropical contemporánea (losas blancas en voladizo, cristal de piso a techo,
# teca, piedra y techos de palma). Cada función devuelve (base, detalle): «base» se ve desde lejos;
# «detalle» (muebles, montantes) sólo se dibuja de cerca. Frente = +Y. Origen en el suelo, al centro.
import math

from base import Pieza
import kit as K
import servicio as S

_RLR = "Ricardo López Reyero"


def _par(nombre):
    return Pieza(nombre + "__base"), Pieza(nombre + "__det")


# ── Villa de lujo con alberca infinita (80 en la isla) ──────────────────────────────────────
def _villa():
    """Planta baja: estancia con tele en el muro de piedra, recibidor con espejo, cocina con isla y comedor, todo de
    cristal hacia la alberca. Planta alta: recámara principal con baño (tina con vista) y azotea-lounge con jacuzzi,
    a la que se sube por la escalera exterior del costado derecho. Terraza: alberca infinita con asoleadero,
    camastros, cama balinesa y comedor bajo la pérgola."""
    B, Ls, D = Pieza("villa__base"), Pieza("villa__base_lisa"), Pieza("villa__det")
    F = Pieza("villa__fino")                                                       # muebles de adentro: sólo en la villa donde uno está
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
    B.caja(-9.8, -9.5, -8.0, 0.5, z, t, "laja")
    B.caja(9.5, 9.8, -8.0, 0.5, z, t, "estuco")
    K.cristal(B, D, -9.5, 2.0, 0.5, z, t)
    K.cristal(B, D, 4.2, 9.5, 0.5, z, t)
    B.caja(-10.9, 10.9, -9.0, 2.6, t, t + 0.34, "estuco")
    Ls.piso(-10.8, 10.8, 0.6, 2.5, t - 0.012, "teca", abajo=True)
    B.caja(-10.92, 10.92, 2.5, 2.64, t - 0.08, t + 0.38, "teca")                   # canto de madera del volado
    K.forro(Ls, -9.5, -1.0, -7.7, z, t); K.forro(Ls, 1.0, 9.5, -7.7, z, t); K.forro(Ls, -7.7, 0.5, 9.5, z, t, eje="y", cara=-1)
    K.forro(Ls, -7.7, 0.5, -9.5, z, t, eje="y", cara=1, mat="laja")
    K.cielo_raso(Ls, -9.5, 9.5, -7.7, 0.5, t, zona="estancia")
    # Planta alta: recámara principal con baño, balcón y azotea-lounge
    zu, t2 = t + 0.34, 6.95
    B.caja(-9.5, 2.0, -8.0, -7.7, zu, t2, "estuco")
    B.caja(-9.8, -9.5, -8.0, -1.5, zu, t2, "laja")
    B.caja(1.95, 2.07, -8.0, -1.5, zu, t2, "estuco")
    K.cristal(B, D, -9.5, -0.7, -1.5, zu, t2); K.cristal(B, D, 0.9, 1.95, -1.5, zu, t2, paso=1.2)
    B.caja(-10.6, 3.2, -8.8, 0.4, t2, t2 + 0.3, "estuco")
    Ls.piso(-10.5, 3.1, -1.4, 0.3, t2 - 0.012, "teca", abajo=True)
    B.caja(-10.62, 3.22, 0.3, 0.44, t2 - 0.08, t2 + 0.34, "teca")
    Ls.piso(-9.5, 1.95, -7.7, -1.5, zu + 0.012, "duela"); Ls.piso(-10.8, 2.1, -1.5, 2.5, zu + 0.012, "deck"); Ls.piso(2.1, 10.8, -8.9, 2.5, zu + 0.012, "deck")
    Ls.caja(-5.86, -5.74, -7.7, -4.0, zu, t2, "interior", sin="zZy"); Ls.caja(-5.86, -5.74, -2.9, -1.5, zu, t2, "interior", sin="zZ"); Ls.caja(-5.86, -5.74, -4.0, -2.9, zu + 2.3, t2, "interior", sin="Z")
    K.forro(Ls, -9.5, 1.95, -7.7, zu, t2); K.forro(Ls, -7.7, -1.5, 1.95, zu, t2, eje="y", cara=-1)
    K.forro(Ls, -7.7, -1.5, -9.5, zu, t2, eje="y", cara=1, mat="laja")
    K.cielo_raso(Ls, -5.74, 1.95, -7.7, -1.5, t2, zona="recamara"); K.cielo_raso(Ls, -9.5, -5.86, -7.7, -1.5, t2, cajillo=0.3, zona="bano")
    K.celosia_plana(Ls, -9.5, -5.9, -1.36, zu, t2)                                  # celosía que da intimidad al baño
    K.baranda(Ls, -10.8, 10.8, 2.45, zu); K.baranda(Ls, -1.5, 2.45, -10.8, zu, eje="y")
    K.baranda(Ls, -6.3, 2.45, 10.8, zu, eje="y"); K.baranda(Ls, -8.9, -7.7, 10.8, zu, eje="y"); K.baranda(Ls, 2.1, 10.8, -8.9, zu)
    # Escalera exterior de piedra a la azotea (rampa de colisión; peldaños en el detalle)
    Ls.caja(10.85, 12.2, -7.6, -6.4, z, zu, "laja", sin="z"); Ls.piso(10.85, 12.2, -7.6, -6.4, zu + 0.005, "travertino")
    Ls.quad((12.2, 0.2, z), (11.0, 0.2, z), (11.0, -6.4, zu - 0.06), (12.2, -6.4, zu - 0.06), "travertino")
    for x, cara in ((12.2, 1), (11.0, -1)):
        pts = [(x, -6.4, z), (x, 0.2, z), (x, -3.1, (z + zu) / 2 - 0.03), (x, -6.4, zu - 0.06)]
        Ls.quad(*(pts if cara > 0 else pts[::-1]), "laja")
    ne = 21
    for e in range(ne):
        ya, yb = 0.2 - 6.6 * e / ne, 0.2 - 6.6 * (e + 1) / ne
        D.caja(11.0, 12.2, yb, ya, z + (zu - z) * e / ne, z + (zu - z) * (e + 1) / ne, "travertino", sin="zxXy")
    # ── Planta baja amueblada: sala · recibidor · lectura y juegos · bar · cocina y comedor ──
    #  Lo que se sirve encima son anclas «conjunto»; K.trio("ABC") = decoración laguna (villa), buganvilia (villa_b) y
    #  volcán (villa_c). Pasillos libres: puerta → recibidor → salida a la terraza (x 1.5–4.2) y sala → terraza.
    def planta(x, y, zz, var, exterior=False):
        """Planta de verdad en su maceta; en la pieza lisa va el núcleo que estorba el paso."""
        K.conjunto(D, "villa_planta_exterior" if exterior else "villa_planta", x, y, zz, rz=K.azar(x, y) * 6, var=K.trio(var))
        Ls.cilindro(x, y, zz, zz + 0.30, 0.11, "teca", seg=6)
    K.zoclo(F, -9.48, -1.05, -7.688, z); K.zoclo(F, 1.05, 3.8, -7.688, z); K.zoclo(F, -7.0, 0.4, 9.488, z, eje="y", cara=-1)
    K.focos(F, [(-8.6, -7.0), (-7.5, -7.0), (-6.4, -7.0), (-2.65, -7.0), (0, -6.6), (0, -3.2), (2.35, -6.95), (4.6, -5.6), (8.9, -5.6), (-2.6, -1.2), (8.9, -1.0), (4.4, -1.0)], t - 0.012)
    # Sala frente al muro de laja
    K.tv(D, -9.476, -3.6, z, rz=-K.PI / 2, ancho=1.8, consola=2.8, zona="estancia"); K.conjunto(D, "villa_musica", -9.476, -3.6, z + 0.62, rz=-K.PI / 2, var=K.trio("ABC")); K.conjunto(D, "villa_musica_piso", -9.2, -1.55, z, rz=-K.PI / 2, var=K.trio("ABA"))
    K.sofa(D, -5.3, -3.6, z, largo=3.2, rz=K.PI / 2, cojines=()); K.vestir_sofa(F, -5.3, -3.6, z, 3.2, rz=K.PI / 2)
    K.sofa(D, -7.5, -6.5, z, largo=2.4, rz=0, cojines=()); K.vestir_sofa(F, -7.5, -6.5, z, 2.4, manta=False)
    K.sillon(D, -8.2, -1.0, z, rz=K.PI - 0.25); K.sillon(D, -6.8, -1.0, z, rz=K.PI + 0.25)
    K.mesa_centro(D, -7.4, -3.6, z, 0.9, 1.6, decor=False); K.conjunto(D, "villa_sala_mesa", -7.4, -3.6, z + 0.37, rz=K.PI / 2, var=K.trio("ABC"))
    K.tapete(D, -9.1, -4.5, -5.7, -1.6, z + 0.02); K.conjunto(D, "villa_canasta", -5.2, -1.55, z, var=K.trio("ABA"))
    K.lampara_pie(D, -5.2, -5.9, z, zona="estancia")
    planta(-9.0, -7.1, z, "BAC"); planta(-9.0, 0.0, z, "ACB"); planta(9.05, 0.0, z, "CAB")
    K.conjunto(D, "villa_cuadro", -7.5, -7.686, z + 1.95, var=K.trio("BFC"))
    # Entrada y recibidor
    K.puerta(D, -1.0, -7.85, z, ancho=1.0, alto=2.3, rz=0, abre=K.G(100)); K.puerta(D, 1.0, -7.85, z, ancho=1.0, alto=2.3, rz=K.PI, abre=-K.G(100))
    K.conjunto(D, "villa_tapete", 0, -7.0, z + 0.022, rz=K.PI, var="B"); K.conjunto(D, "villa_tapete", 0, -8.65, z, rz=K.PI, var="A")
    K.consola(F, -2.65, -7.688, z, largo=1.5, flores=False); K.conjunto(D, "villa_consola_entrada", -2.65, -7.688, z + 0.80, var=K.trio("ABC"))
    K.espejo(F, -2.65, -7.688, z + 1.0, z + 2.35, 1.1, rz=0, luz=True); K.conjunto(D, "villa_percheros", -4.55, -7.688, z, var=K.trio("ABC"))
    K.apagador(F, 1.3, -7.688, z, rz=0, zona="estancia")
    K.mesa_recibidor(F, 0, -4.9, z + 0.02, C=Ls); K.tapete(D, -1.25, 1.25, -6.15, -3.65, z + 0.02, mat="tapete_fibra")
    K.lampara_villa(F, 0, -4.9, t - 0.14, cuelga=0.85, r=0.42, zona="estancia", ancla=False)
    # Rincón de lectura contra el librero que separa la sala, y mesa de juegos
    K.librero(F, -3.95, -3.8, z + 0.02, rz=-K.PI / 2, tramos=3, C=Ls)
    K.tapete(D, -3.65, -1.35, -4.6, -1.4, z + 0.02)
    K.sillon(F, -2.75, -3.85, z, rz=-K.PI / 2 - 0.3); K.sillon(F, -2.75, -2.15, z, rz=-K.PI / 2 + 0.3)
    K.mesa_lateral(F, -2.85, -3.0, z); K.conjunto(D, "villa_lectura", -2.85, -3.0, z + 0.5, rz=-K.PI / 2, var=K.trio("ACD")); K.lampara_pie(F, -3.35, -4.85, z, zona="estancia", ancla=False)
    planta(-3.3, -0.15, z, "CBA"); K.mesa_juegos(F, 0.35, -1.85, z + 0.02)
    # Bar de la casa
    K.vitrina(F, 2.35, -7.688, z + 0.02, C=Ls); K.barra_villa(F, 2.35, -6.05, z + 0.02, largo=1.65, C=Ls)
    for x in (1.95, 2.75):
        K.lampara_villa(F, x, -6.05, t - 0.14, cuelga=1.1, r=0.12, mat="laton", zona="estancia", ancla=False)
    # Cocina de autor y comedor servido
    K.cocina_villa(F, 6.65, -7.688, z + 0.02, C=Ls, largo=5.6)
    K.conjunto(D, "villa_mayordomo", 9.05, -4.0, z, rz=K.PI / 2, var=K.trio("ABA"))
    K.mesa_villa(F, 6.4, -1.85, z + 0.02, largo=2.8, sillas=3, vars_puesto=[K.trio("ACB")], var=K.trio("ABC"))
    K.conjunto(D, "villa_menu", 7.62, -1.85, z + 0.7625, rz=K.PI / 2, var="A"); K.conjunto(D, "villa_mandil", 3.32, -7.686, z + 1.66, var="A"); K.conjunto(D, "villa_carrito", -1.75, -0.12, z + 0.02, rz=K.PI, var=K.trio("ABC"))
    for x in (5.65, 7.15):
        K.lampara_villa(F, x, -1.85, t - 0.14, cuelga=1.25, r=0.33, zona="estancia", ancla=(x < 6))
    K.conjunto(D, "villa_cuadro", 9.486, -1.9, z + 1.85, rz=K.PI / 2, var=K.trio("AGC"))
    K.apagador(F, 9.488, -5.2, z, rz=K.PI / 2, zona="cocina")
    for a, b, va, vb in ((-9.4, -8.6, -8.65, -6.3), (1.25, 1.95, -0.6, 1.3), (4.25, 4.85, 4.8, 5.7), (8.6, 9.4, 7.2, 8.65)):
        K.cortina(D, a, b, 0.33, z + 0.03, t - 0.16, pliegues=7, riel=(-9.4, 1.95) if a < 0 else (4.25, 9.4) if a > 8 else False, velo=(va, vb))
    # ── Planta alta amueblada ──
    K.zoclo(F, -5.7, 1.9, -7.688, zu); K.zoclo(F, -7.6, -1.6, 1.938, zu, eje="y", cara=-1); K.focos(F, [(-4.6, -7.0), (1.1, -6.9), (-2.8, -2.4), (0.9, -2.4), (-8.9, -6.6), (-7.6, -6.6), (-6.4, -6.6), (-8.4, -2.2)], t2 - 0.012)
    K.cama_king(D, -1.9, -6.5, zu, rz=0, zona="recamara", vestir=K.trio("ABD"), buros=K.trio("ABC")); K.dosel(D, -1.9, -6.62, zu + 0.012)
    K.conjunto(D, "villa_cama_desayuno", -1.9, -6.05, zu + 0.60, var=K.trio("ABC"))
    K.tapete(D, -4.3, 0.5, -7.0, -3.9, zu + 0.02)
    K.tv(F, 1.938, -4.1, zu, rz=K.PI / 2, ancho=1.4, consola=2.0, zona="recamara", vestir=K.trio("ABC"))
    K.tocador_vanidad(F, 1.05, -7.688, zu + 0.012)
    K.closet(F, -5.18, -6.45, zu, largo=2.3, rz=-K.PI / 2, fondo=0.54, vestir=K.trio("ABC"))
    K.sillon(F, -3.5, -2.8, zu, rz=-0.3); K.sillon(F, -2.0, -2.8, zu, rz=0.3); K.mesa_lateral(F, -2.75, -2.6, zu); K.conjunto(D, "villa_lectura", -2.75, -2.6, zu + 0.5, var=K.trio("BDA"))
    K.conjunto(D, "villa_cuadro", -5.726, -2.2, zu + 1.75, rz=-K.PI / 2, var=K.trio("DEH")); K.conjunto(D, "villa_cuadro", 1.936, -2.3, zu + 1.75, rz=K.PI / 2, var=K.trio("JHE"))
    K.ventilador(F, -1.9, -3.2, t2 - 0.012, zona="recamara", r=0.80, cuelga=0.42); K.ventilador(F, -7.4, -3.6, t - 0.012, zona="estancia", r=0.80, cuelga=0.40)
    K.contacto(F, 1.938, -2.75, zu + 0.30, rz=K.PI / 2); K.contacto(F, -5.728, -3.95 + 0.8, zu + 0.30, rz=-K.PI / 2); K.contacto(F, 9.488, -4.95, z + 0.30, rz=K.PI / 2); K.contacto(F, -3.6, -7.688, z + 0.30); K.contacto(F, -9.0 + 3.6, -7.688, z + 0.30)
    for xx in (-8.6, -7.5, -6.4, -2.65):
        K.halo(F, xx, -7.686, t - 0.30, 1.3, 1.9, mat="halo_foco")
    K.ventila(F, -5.728, -3.45, zu + 2.42, rz=-K.PI / 2, ancho=0.95, alto=0.36)
    K.apagador(F, -5.728, -4.3, zu, rz=-K.PI / 2, zona="recamara"); K.apagador(F, -5.872, -4.3, zu, rz=K.PI / 2, zona="bano")
    K.cortina(D, -5.7, -5.0, -1.68, zu + 0.03, t2 - 0.16, pliegues=6, riel=(-5.7, 1.9), velo=(-5.05, -3.3)); K.cortina(D, 1.25, 1.9, -1.68, zu + 0.03, t2 - 0.16, pliegues=6, velo=(0.2, 1.3))
    # Balcón: dos sillones viendo al mar y el telescopio
    K.sillon(D, -4.6, 0.7, zu + 0.012, rz=0.2, tela="tela_blanca", madera="teca"); K.sillon(D, -3.1, 0.7, zu + 0.012, rz=-0.2, tela="tela_blanca", madera="teca"); K.mesa_lateral(F, -3.85, 0.85, zu + 0.012, r=0.21, alto=0.42, mat="teca"); K.conjunto(D, "villa_mesita_sol", -3.85, 0.85, zu + 0.432, var=K.trio("CAB"))
    K.conjunto(D, "villa_telescopio", -0.6, 1.5, zu + 0.012, var=K.trio("ABA"))
    D.piso(-9.5, -5.86, -7.7, -1.5, zu + 0.024, "marmol_piso")
    K.tocador_doble(F, -8.2, -7.688, zu, rz=0, largo=2.3, zona="bano", vestir=K.trio("ABC"))
    K.wc(F, -6.4, -7.69, zu + 0.02, rz=0, vestir=K.trio("ABC"))
    K.regadera(F, -9.49, -4.6, zu + 0.02, rz=-K.PI / 2, ancho=1.3, fondo=1.4, muro=True, vestir=K.trio("ABC"))
    K.tina(F, -7.6, -2.7, zu + 0.024, rz=K.PI / 2, vestir=K.trio("ABC"))
    K.espejo(F, -5.872, -6.2, zu + 0.12, zu + 2.25, 0.9, rz=K.PI / 2, luz=True)
    K.lampara_villa(F, -7.6, -2.7, t2 - 0.14, cuelga=0.9, r=0.26, zona="bano")
    K.conjunto(D, "villa_bano_rincon", -5.872, -2.68, zu + 0.024, rz=K.PI / 2, var=K.trio("ABC")); planta(-9.1, -2.0, zu + 0.02, "DDD")
    # Azotea-lounge: pérgola con sala, bar, jacuzzi de piedra y fuego
    K.pergola(Ls, 3.0, 9.8, -6.6, -1.6, zu, zu + 2.6)
    K.sala_azotea(D, 6.4, -3.9, zu + 0.012); K.barra_villa(F, 5.2, -8.0, zu + 0.012, largo=1.9, C=Ls, conj="villa_azotea_bar", piedra="travertino")
    K.jacuzzi_villa(D, 8.3, 0.4, zu + 0.012, r=1.15, alto=0.7, prof=0.68, zg=-K.PI / 2)
    K.conjunto(D, "villa_jacuzzi", 8.3 + 1.36 * math.cos(K.G(215)), 0.4 + 1.36 * math.sin(K.G(215)), zu + 0.712, rz=K.G(125), var=K.trio("ABC"))
    K.conjunto(D, "villa_toallas", 10.45, -2.6, zu + 0.012, rz=K.PI / 2, var=K.trio("ABA"))
    K.brasero(D, 4.0, 0.6, zu, 0.45); K.conjunto(D, "villa_fuego", 2.75, 0.1, zu + 0.012, rz=-K.PI / 2, var=K.trio("ABA"))
    K.linterna(D, 2.5, 2.1, zu, alto=0.5); K.linterna(D, 10.4, -8.5, zu, alto=0.5)
    planta(10.25, -5.7, zu + 0.012, "ABC", True); planta(2.6, -8.4, zu + 0.012, "CDA", True)
    D.ancla("luz", 6.4, -4.0, zu + 2.3, zona="azotea", tipo="colgante")
    # ── Terraza: deck, camastros, cama balinesa, asador, regadera de jardín y comedor bajo la pérgola ──
    B.caja(5.2, 12.8, 1.2, 10.8, z, z + 0.04, "deck")
    for i in range(3):
        K.camastro(D, 6.4 + i * 1.9, 8.2, z + 0.04, rz=K.PI, toalla=False); K.conjunto(D, "villa_camastro", 6.4 + i * 1.9, 8.92, z + 0.48, rz=K.PI, var=K.trio(("ABC", "BCA", "CAB")[i]))
    for i in range(2):
        K.mesa_lateral(F, 7.35 + i * 1.9, 8.0, z + 0.04, r=0.23, alto=0.42, mat="teca"); K.conjunto(D, "villa_mesita_sol", 7.35 + i * 1.9, 8.0, z + 0.46, rz=K.PI, var=K.trio(("ABC", "BCA")[i]))
    K.sombrilla(D, 7.35, 6.6, z + 0.04); K.sombrilla(D, 9.25, 6.6, z + 0.04, tela="tela_arena")
    K.cama_balinesa(D, 7.2, 3.3, z + 0.04, rz=K.PI)
    K.camastro_agua(D, -7.2, 5.2, z - 0.30, rz=K.PI); K.camastro_agua(D, -5.8, 5.2, z - 0.30, rz=K.PI)
    K.conjunto(D, "villa_flotadores", 1.2, 8.2, z - 0.05, rz=0.4, var=K.trio("ABC")); K.conjunto(D, "villa_alberca_borde", -1.6, 3.45, z, var=K.trio("ABC"))
    K.conjunto(D, "servicio_baul", 12.1, 8.2, z, rz=K.PI / 2, var=K.trio("ABC"))
    K.pergola(B, -12.6, -8.9, 4.0, 10.2, z, z + 2.7)
    K.mesa_villa(D, -10.75, 7.1, z, largo=3.6, rz=K.PI / 2, sillas=4, mat="teca", tela="tela_blanca", puesto="puesto_casual", vars_puesto=[K.trio("ABA")], centro="villa_terraza_centro", var=K.trio("ABC"))
    for y in (5.9, 8.3):
        K.lampara_villa(F, -10.75, y, z + 2.92, cuelga=0.95, r=0.3, zona="terraza", ancla=(y < 6))
    K.asador(D, -11.45, 1.5, z, C=Ls); K.regadera_exterior(F, 12.72, 4.6, z + 0.04, rz=K.PI / 2)
    K.conjunto(D, "villa_snorkel", 9.815, -1.0, z, rz=-K.PI / 2, var=K.trio("ABA")); K.conjunto(D, "villa_paddle", 9.815, -3.0, z, rz=-K.PI / 2, var="A")
    planta(-9.35, 1.1, z, "ABC", True); planta(4.7, 3.2, z, "BCA", True); planta(12.3, 1.7, z + 0.04, "DAB", True)
    for x, y in ((-8.6, 10.6), (5.0, 10.6), (12.5, 10.5), (4.9, 1.6), (-12.6, 3.4)):
        K.linterna(D, x, y, z, alto=0.55)
    for x, y in ((-8.45, 3.6), (4.95, 5.6), (4.95, 9.0)):
        K.conjunto(D, "villa_antorcha", x, y, z, var="A")
    K.brasero(D, 11.0, 10.0, z + 0.04, 0.4)
    # Entrada trasera y jardineras
    K.escalones(B, -2.0, 2.0, -9.5, z, 3)
    K.jardinera(B, -13, -9.9, -9.5, -8.6, z, planta="hoja_clara"); K.jardinera(B, 9.9, 13, -9.5, -8.6, z, planta="flor_buganvilia")
    K.jardinera(B, 12.2, 13.0, -8.4, 1.0, z, planta="hoja")
    K.jardinera(Ls, -10.7, -2.2, 2.0, 2.4, zu, 0.4, planta="flor_buganvilia", cuelga=1.3, y_cuelga=2.68)
    for sx in (-2.6, 2.6):
        K.linterna(D, sx, -9.0, z, alto=0.6)
    return B, Ls, D, F


def villa():
    """La villa con la decoración «laguna» (turquesa, latón y nogal). Ver `_villa` y `_variante`."""
    return _decora(_villa(), 0)


def _decora(piezas, i):
    """Escoge, en cada ancla hecha con K.trio("ABC"), la letra de la decoración i (0 laguna · 1 buganvilia · 2 volcán)."""
    for P in piezas:
        for _, _, _, datos in P._anclas:
            if isinstance(datos.get("var"), str) and "|" in datos["var"]:
                datos["var"] = datos["var"].split("|")[i]
    return piezas


# ── Ala del hotel: 4 pisos × 10 habitaciones = 40 (20 alas = 800 habitaciones) ──────────────
def _habitacion(D, xl, z, hc, zona, k=0, w=5.0):
    """Habitación de hotel de 5 × 9.8 m amueblada pieza por pieza (xl = paño izquierdo; el pasillo queda en y = −7,
    el ventanal en y = 3 y la terraza hasta y = 5.65). Recibidor con maletero y clóset, baño completo, minibar,
    recámara con cama king contra un muro de lambrín viendo a la tele con el océano, escritorio, salita junto al
    ventanal y terraza. Lo chico son anclas `conjunto` (familias habitacion y bano de la fábrica de objetos): la
    variante de cada una sale de `k`, para que dos cuartos vecinos nunca sean gemelos."""
    acento = ("tela_turquesa", "tela_coral", "tela_arena")[k % 3]
    xr = xl + w - 5.0                                       # lo que va contra el muro derecho se recorre con el ancho
    V = lambda n: "ABCD"[(k * (1 + n % 3) + n + k // 4) % 4]
    zp = z + 0.012                                          # duela terminada
    D.ancla("cuarto", xl + w / 2, 0.0, z, zona=zona, an=round(w / 2, 2), y0=-7.0, y1=5.7, alto=round(hc, 2))
    # Entrada: marco, puerta de cerradura con tarjeta, número en el pasillo, tapete, maletero, percheros y clóset
    K.marco_puerta(D, xl + 0.45, -6.9, z, ancho=1.0, alto=2.3, fondo=0.20)
    K.puerta(D, xl + 0.50, -6.84, z, ancho=0.91, alto=2.25, rz=0, abre=K.G(84), vestir=V(1))
    num = "".join(c for c in zona if c.isdigit())
    if num:
        K.conjunto(D, "placa_cuarto", xl + 1.70, -7.0, z + 1.52, rz=K.PI, var=num)
    K.conjunto(D, "pasillo_puerta", xl + 0.95, -7.0, z + 0.006, rz=K.PI, var=V(2))
    K.apagador(D, xl + 0.125, -5.55, z, rz=-K.PI / 2, zona=zona)
    K.conjunto(D, "recibidor_cuarto", xl + 0.11, -4.42, zp, rz=-K.PI / 2, var=V(3))
    K.closet(D, xl + 1.36, -5.85, z, largo=1.7, rz=K.PI / 2, fondo=0.54, vestir=V(4))
    # Baño: marco con puerta corrediza guardada en el muro, lavabo doble, regadera de azulejo, sanitario y toallas
    D.piso(xl + 1.9, xr + 4.89, -6.8, -3.7, z + 0.022, "marmol_piso")
    K.marco_puerta(D, xl + 1.95, -4.7, z, ancho=1.0, alto=2.3, fondo=0.10, rz=K.PI / 2)
    D.caja(xl + 1.932, xl + 1.968, -4.72, -4.55, z + 0.02, z + 2.27, "nogal", sin="zZy"); D.caja(xl + 1.926, xl + 1.974, -4.60, -4.585, z + 0.92, z + 1.16, "bronce")
    K.tocador_doble(D, xr + 4.878, -5.55, z, rz=K.PI / 2, largo=1.9, zona=zona, sencillo=True, vestir=V(5))
    K.espejo(D, xl + 3.3, -3.712, z + 0.12, z + 2.2, 0.8, rz=K.PI)
    K.regadera(D, xl + 2.61, -6.79, z + 0.02, rz=0, ancho=1.2, fondo=1.3, muro=True, vestir=V(6))
    K.wc(D, xl + 3.85, -6.79, z + 0.02, rz=0, vestir=V(7))
    K.conjunto(D, "toallero_muro", xr + 4.36, -3.70, z + 0.024, rz=K.PI, var=V(8))
    K.conjunto(D, "bata_gancho", xl + 2.0, -5.02, z + 0.024, rz=-K.PI / 2, var=V(9))
    K.ventila(D, xl + 0.95, -6.788, z + 2.42, rz=0, ancho=0.86, alto=0.32)                      # celosía sobre la puerta: la brisa cruza del pasillo al mar
    K.ventila(D, xl + 2.0, -4.2, z + 2.42, rz=-K.PI / 2, ancho=0.80, alto=0.32)
    K.conjunto(D, "secadora_muro", xr + 4.89, -4.28, z + 0.024, rz=K.PI / 2)
    if w > 6:                                               # las suites anchas llevan tina exenta
        K.tina(D, xr + 3.6, -5.9, z + 0.022, rz=0.0, vestir=V(1))
    # Minibar y café, entre el recibidor y la tele
    K.minibar(D, xl + 0.122, -3.12, z, rz=-K.PI / 2, largo=0.84, vestir=V(10))
    # Recámara: muro de cabecera en lambrín con filo de bronce
    K.izquierda(D, xr + 4.877, -3.58, 0.24, zp, z + hc - 0.013, "lambrin")
    D.caja(xr + 4.866, xr + 4.89, 0.236, 0.250, zp, z + hc - 0.013, "bronce", sin="zZX")
    K.cama_king(D, xr + 3.69, -1.55, z, rz=K.PI / 2, acento=acento, zona=zona, banco=False, cabecera=3.0, cojin=False, ligera=True, vestir=V(0), buros=V(11))
    K.tv(D, xl + 0.122, -1.55, z, rz=-K.PI / 2, ancho=1.3, consola=2.0, zona=zona, vestir=V(12))
    D.ancla("luz", xl + w / 2, -1.2, z + 1.95, zona=zona, tipo="indirecta")          # una sola luz por habitación, a media altura: no quema el plafón
    K.ventilador(D, xl + w / 2, -0.75, z + hc - 0.012, zona=zona)
    K.contacto(D, xl + 0.122, 0.62, z + 0.86, rz=-K.PI / 2); K.contacto(D, xl + 0.122, -2.42, z + 0.30, rz=-K.PI / 2); K.contacto(D, xr + 4.878, 2.70, z + 0.30, rz=K.PI / 2)
    for yy in (-0.5, 1.5, -2.6):                                                               # conchas de luz de los focos sobre el muro de la tele
        K.halo(D, xl + 0.122, yy, z + 2.72, 1.25, 1.75, rz=-K.PI / 2, mat="halo_foco")
    K.halo(D, xr + 4.888, 0.30, z + 1.36, 1.35, 1.5, rz=K.PI / 2)
    K.escritorio(D, xl + 0.122, 1.0, z, rz=-K.PI / 2, largo=1.25, vestir=V(13), comoda=True)
    K.cuadro(D, xr + 3.4, -3.568, z + 1.3, z + 2.3, 0.8, rz=0, arte=("arte_mar", "arte_palma", "arte_sol")[(k // 3 + k) % 3])
    # Salita junto al ventanal
    K.tapete(D, xr + 2.45, xr + 4.8, 0.3, 2.6, z + 0.02)
    K.sofa(D, xr + 4.39, 1.45, z, largo=1.9, rz=K.PI / 2, cojines=("tela_arena", acento), corrido=True, manta=V(14))
    K.mesa_centro(D, xr + 3.2, 1.45, z, 0.6, 1.0, decor=False, vestir=V(15))
    K.lampara_pie(D, xr + 4.62, 0.30, zp, alto=1.55, ancla=False)
    K.cuadro(D, xr + 4.878, 1.45, z + 1.35, z + 2.25, 1.1, rz=K.PI / 2, arte=("arte_sol", "arte_mar", "arte_palma")[k % 3])
    K.conjunto(D, "rincon_planta", xl + 0.46, 2.30, zp, var=V(16))
    zc = z + hc - 0.168
    K.cortina(D, xl + 0.15, xl + 0.75, 2.84, z + 0.018, zc, pliegues=6, fondo=0.06, riel=(xl + 0.13, xr + 4.87), velo=(xl + 0.72, xl + 1.75))
    K.cortina(D, xr + 4.50, xr + 4.86, 2.84, z + 0.018, zc, pliegues=4, fondo=0.06)
    for xx in (xl + 1.76, xr + 3.4):
        D.caja(xx - 0.03, xx + 0.03, 2.955, 3.045, z, z + hc, "bronce_oscuro", sin="zZ")
    D.caja(xl + 0.11, xr + 3.4, 2.97, 3.03, zp, z + 0.05, "bronce_oscuro", sin="z")
    # Remates: zoclo, focos empotrados
    K.zoclo(D, -5.8, 3.0, xl + 0.11, z, eje="y", cara=1); K.zoclo(D, 0.25, 3.0, xr + 4.89, z, eje="y", cara=-1)
    K.zoclo(D, xl + 2.0, xr + 4.87, -3.58, z, cara=1)
    K.zoclo(D, -6.8, -3.7, xr + 4.89, z + 0.01, eje="y", cara=-1, mat="marmol"); K.zoclo(D, xl + 3.22, xr + 4.89, -6.8, z + 0.01, cara=1, mat="marmol")
    K.zoclo(D, xl + 2.0, xr + 4.89, -3.7, z + 0.01, cara=-1, mat="marmol"); K.zoclo(D, -5.48, -4.75, xl + 2.0, z + 0.01, eje="y", cara=1, mat="marmol")
    K.focos(D, [(xl + 0.95, -5.9), (xl + 0.95, -4.3), (xl + 2.6, -6.1), (xr + 3.95, -5.55), (xl + 3.3, -4.25), (xl + 1.0, -2.6), (xl + 1.0, -0.5),
                (xr + 3.7, -2.95), (xr + 3.7, -0.15), (xl + 1.0, 1.5), (xr + 3.7, 1.5)], z + hc - 0.013)
    # Terraza: dos sillones con mesita servida, o diván
    zt = z + 0.012
    if k % 2 == 0:
        K.sillon(D, xl + 0.95, 4.35, zt, rz=-0.15, tela="tela_blanca", madera="teca"); K.sillon(D, xl + 2.25, 4.35, zt, rz=0.15, tela="tela_blanca", madera="teca")
        K.mesa_lateral(D, xl + 1.60, 4.55, zt, r=0.21, alto=0.45, mat="teca", vestir=V(17))
    else:
        K.daybed(D, xl + 1.40, 4.2, zt, rz=0, largo=1.9, acento=acento, vestir=V(17))
        K.mesa_lateral(D, xl + 2.62, 4.35, zt, r=0.19, alto=0.45, mat="teca", vestir=V(18))
    K.conjunto(D, "terraza_rincon", xl + 0.42, 5.22, zt, var=V(19))
    K.conjunto(D, "terraza_tendedero", xr + 4.905, 4.55, zt, rz=K.PI / 2, var=V(20))


def habitacion_b():
    return habitacion("habitacion_b", 1)


def habitacion(nombre="habitacion", k=0):
    """Módulo amueblado de la habitación de hotel (sin muros: ésos son del ala). Va aparte para que sus muebles se
    dibujen sólo en los cuartos cercanos: 800 cuartos cuestan lo que cuestan los de alrededor. Origen: centro del
    cuarto, a nivel de piso. Las anclas las declara el ala, cuarto por cuarto."""
    D = Pieza(nombre + "__det")
    _habitacion(D, -2.5, 0.0, 3.0, "", k)
    D._saca_anclas()
    return (D,)


def _nivel(Ls, D, xa, n, mod, z, hc, p, pref="h", modulo=None):
    """Un piso de habitaciones en hilera (de xa a xa + n·mod): pisos, muro del pasillo con puertas, plafón con luz,
    barandas, muros entre cuartos, ventanales, baños y el amueblado de cada habitación. Con `modulo` = (nombre par,
    nombre non) los muebles no se hornean aquí: se declara dónde va cada módulo y sólo se conservan sus anclas."""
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
            K._onda(Ls, x + 0.76, x + mod - 1.62, 2.832, z + 0.02, z + hc - 0.198, "x", "velo", 22, 0.030, k=4)
        # Muros del baño
        Ls.caja(x + 1.9, x + 2.0, -6.8, -4.7, z, z + hc, "interior", sin="zZy"); Ls.caja(x + 1.9, x + 2.0, -4.7, -3.7, z + 2.3, z + hc, "interior", sin="Zy")
        Ls.caja(x + 1.9, x + mod - 0.11, -3.7, -3.58, z, z + hc, "interior", sin="zZX")
        if (i + p) % 2 == 0:
            K.jardinera(Ls, x + mod - 2.5, x + mod - 0.4, 5.02, 5.5, z, 0.45, planta="flor_buganvilia" if k % 4 == 0 else "hoja_clara", cuelga=1.5 if p and k % 4 == 0 else 0.0, y_cuelga=5.79)
        if modulo:
            sobra = Pieza("sobra")
            _habitacion(sobra, x, z, hc, f"{pref}{p + 1}{i + 1:02d}", k, w=mod)
            D.copia_anclas(sobra); sobra.bm.free()
            D.ancla("modulo", x + mod / 2, 0.0, z, modelo=modulo[k % 2])
        else:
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
        _nivel(Ls, D, -L, n, mod, z, hc, p, modulo=("habitacion", "habitacion_b"))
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
def suite_ala():
    """Módulo amueblado de las suites de las alas de Horizonte (6.6 m de ancho): como `habitacion`, se dibuja sólo en
    los cuartos cercanos."""
    D = Pieza("suite_ala__det")
    _habitacion(D, -3.3, 0.0, 3.3, "", 0, w=6.6)
    D._saca_anclas()
    return (D,)


def suite_ala_e():
    """El mismo módulo en espejo, para el ala poniente."""
    D = Pieza("suite_ala_e__det")
    _habitacion(D, -3.3, 0.0, 3.3, "", 1, w=6.6)
    D._saca_anclas(); D.espejo_x()
    return (D,)


def horizonte():
    """Llegada monumental: marquesina de madera entre dos pilonos de piedra volcánica, espejos de agua negros con
    fuego y puertas de 5 m. Pabellón de doble altura (salón, bar, espejos, comedor); arriba, la suite del anfitrión,
    a la que se sube por la escalera de piedra de la llegada. Dos alas de 12 suites amuebladas con galería, escalera
    y azotea. Terraza: alberca con asoleadero, jacuzzi, sala hundida con fuego y mesa de gala bajo la pérgola."""
    B, Ls, D = Pieza("horizonte__base"), Pieza("horizonte__base_lisa"), Pieza("horizonte__det")
    F = Pieza("horizonte__fino")                                                   # interiores del pabellón y mesas de gala: sólo de cerca
    z = 0.6
    pool = (-20.0, 20.0, 16.0, 28.0)
    K.podio(B, -47, 47, -30, 40, z, hueco=pool, fondo=-6.0)
    K.alberca(B, *pool, z, prof=1.4)
    Ls.caja(-20, -13.5, 16, 28, z - 1.4, z - 0.32, "mosaico", sin="zxyY"); Ls.caja(-13.5, -12.7, 16, 28, z - 1.4, z - 0.86, "mosaico", sin="zxyY")
    for i in range(4):
        K.camastro_agua(D, -18.6 + (i % 2) * 2.4, 19.0 + (i // 2) * 5.2, z - 0.32, rz=K.PI)
    # ── Pabellón central (doble altura) ──
    t, zu, t2 = 8.2, 8.7, 12.4
    B.caja(-16, 16, -22, -2, z - 0.02, z + 0.02, "marmol_piso")
    B.caja(-16, -3, -22.3, -22, z, t, "piedra_muro"); B.caja(3, 16, -22.3, -22, z, t, "piedra_muro"); B.caja(-3, 3, -22.3, -22, z + 5.2, t, "piedra_muro")
    K.cristal(B, D, -16, -3, -2, z, t, paso=3.2); K.cristal(B, D, 3, 16, -2, z, t, paso=3.2)
    K.cristal(B, D, -22, -2, -16, z, t, eje="y", paso=4); K.cristal(B, D, -22, -2, 16, z, t, eje="y", paso=4)
    for x in (-16, -8, 8, 16):
        B.caja(x - 0.35, x + 0.35, -2.35, -1.65, z, t, "laja")
    K.marco(B, -21, 21, -24.5, 3.5, -12.6, -6.6, -23.4, -22.32, t, zu, "estuco")          # losa con el hueco de la escalera
    Ls.piso(-20.8, 20.8, -1.6, 3.3, t - 0.012, "teca", abajo=True); B.caja(-21.02, 21.02, 3.4, 3.56, t - 0.1, zu + 0.05, "teca")
    for a, b, c in ((-16, -3, z), (3, 16, z), (-3, 3, z + 5.2)):
        K.forro(Ls, a, b, -22, c, t, mat="laja")                                   # el muro de llegada, por dentro, en laja de hilada chica
    K.cielo_raso(Ls, -16, 16, -22, -2.3, t, cajillo=2.0, zona="salon", baja=0.35)
    # Suite del anfitrión
    B.caja(-11, 11, -20, -19.7, zu, t2, "estuco")
    B.caja(-11.3, -11, -20, -6, zu, t2, "piedra_muro"); B.caja(11, 11.3, -20, -6, zu, t2, "piedra_muro")
    K.cristal(B, D, -11, -0.9, -6, zu, t2, paso=2.5); K.cristal(B, D, 0.9, 11, -6, zu, t2, paso=2.5)
    B.caja(-13.5, 13.5, -21.5, -2.5, t2, t2 + 0.4, "estuco"); Ls.piso(-13.3, 13.3, -5.9, -2.7, t2 - 0.012, "teca", abajo=True)
    Ls.piso(-11, 11, -19.7, -6, zu + 0.012, "duela")
    K.forro(Ls, -11, 11, -19.7, zu, t2); K.forro(Ls, -19.7, -6, -11, zu, t2, eje="y", cara=1); K.forro(Ls, -19.7, -6, 11, zu, t2, eje="y", cara=-1)
    K.cielo_raso(Ls, -11, 11, -19.7, -6, t2, cajillo=0.8, zona="anfitrion", baja=0.2)
    Ls.piso(-20.8, 20.8, -5.85, 3.3, zu + 0.012, "deck"); Ls.piso(11.3, 20.8, -21.4, -5.85, zu + 0.012, "deck"); Ls.piso(-20.8, -11.3, -21.4, -5.85, zu + 0.012, "deck")
    K.baranda(Ls, -20.8, 20.8, 3.3, zu); K.baranda(Ls, -24.3, 3.3, -20.8, zu, eje="y"); K.baranda(Ls, -24.3, 3.3, 20.8, zu, eje="y")
    K.baranda(Ls, -20.8, -12.6, -24.3, zu); K.baranda(Ls, -6.6, 20.8, -24.3, zu); K.baranda(Ls, -12.6, -7.9, -22.3, zu); K.baranda(Ls, -24.3, -23.4, -12.64, zu, eje="y")
    K.cama_king(D, 0, -18.5, zu, zona="anfitrion", cabecera=4.2, vestir="D", buros="C"); K.dosel(F, 0, -18.62, zu + 0.012, ancho=2.24, largo=2.24, alto=2.7)
    K.conjunto(F, "villa_cama_desayuno", 0, -18.05, zu + 0.60, var="A"); K.tapete(D, -3.2, 3.2, -19.0, -14.6, zu + 0.02)
    # Muros de verdad: al poniente oficina y sala; al oriente vestidor y baño. Cada quien con su puerta o su vano.
    for s in (-1, 1):
        xm = s * 4.46
        for y0, y1 in ((-19.7, -15.6), (-14.55, -12.2), (-8.4, -6.0)) if s < 0 else ((-19.7, -15.6), (-14.55, -11.9), (-10.6, -6.0)):
            Ls.caja(xm - 0.07, xm + 0.07, y0, y1, zu, t2, "interior", sin="zZ")
        for y0, y1 in ((-15.6, -14.55), (-12.2, -8.4)) if s < 0 else ((-15.6, -14.55), (-11.9, -10.6)):
            Ls.caja(xm - 0.07, xm + 0.07, y0, y1, zu + 2.5, t2, "interior", sin="Z")
            K.marco_puerta(F, xm, y0, zu, ancho=y1 - y0, alto=2.5, fondo=0.14, rz=K.PI / 2)
        Ls.caja(min(s * 4.5, s * 11), max(s * 4.5, s * 11), -13.67, -13.53, zu, t2, "interior", sin="zZ")
        K.zoclo(F, -14.55, -12.2 if s < 0 else -11.9, s * 4.39, zu, eje="y", cara=-s); K.zoclo(F, -19.6, -15.6, s * 4.39, zu, eje="y", cara=-s); K.zoclo(F, -8.4 if s < 0 else -10.6, -6.2, s * 4.39, zu, eje="y", cara=-s)
        K.conjunto(F, "villa_cuadro", s * 4.388, -17.5, zu + 1.8, rz=K.PI / 2 if s > 0 else -K.PI / 2, var="GC"[s > 0]); K.conjunto(F, "villa_cuadro", s * 4.388, -13.4, zu + 1.75, rz=K.PI / 2 if s > 0 else -K.PI / 2, var="DI"[s > 0])
    K.focos(F, [(x, y) for x in (-3.4, 3.4) for y in (-17.5, -14.5, -11.0, -7.8)] + [(x, y) for x in (-9.8, -7.7, -5.6, 5.6, 7.7, 9.8) for y in (-18.4, -15.2, -12.4)], t2 - 0.012)
    for x, y, zona_ in ((-7.7, -16.6, "anfitrion"), (7.7, -16.6, "anfitrion"), (7.7, -10.0, "anfitrion")):
        D.ancla("luz", x, y, t2 - 0.5, zona=zona_, tipo="indirecta")
    # Estar de la recámara, frente al mar
    K.conjunto(F, "villa_telescopio", 2.6, -4.6, zu + 0.012, var="B")
    K.consola(F, 4.388, -8.4, zu, rz=K.PI / 2, largo=1.6, flores=False); K.conjunto(F, "villa_piano", 4.19, -8.4, zu + 0.80, rz=K.PI / 2, var="A"); K.conjunto(F, "villa_cuadro", 4.386, -8.4, zu + 1.85, rz=K.PI / 2, var="J")
    K.conjunto(F, "villa_jarron_piso", -3.9, -19.2, zu, var="A"); K.conjunto(F, "villa_jarron_piso", 3.9, -19.2, zu, var="A")
    # Sala del anfitrión con chimenea
    K.sala_villa(F, -7.5, -9.6, zu, rz=K.PI / 2, largo=3.0, var="C", zona="anfitrion"); K.tv(F, -10.988, -9.6, zu, rz=-K.PI / 2, ancho=1.9, consola=3.0, zona="anfitrion"); K.conjunto(F, "villa_musica", -10.988, -9.6, zu + 0.62, rz=-K.PI / 2, var="C")
    K.chimenea(F, -7.7, -13.53, zu, ancho=2.4, alto=t2 - zu - 0.2); K.conjunto(F, "villa_fuego", -5.6, -13.1, zu, var="A"); K.conjunto(F, "villa_planta", -10.2, -6.9, zu, var="B"); K.conjunto(F, "villa_planta", -10.3, -12.9, zu, var="A")
    # Oficina: escritorio viendo a la puerta, librero de muro a muro, maqueta y planos
    K.librero(F, -7.7, -19.48, zu + 0.012, tramos=7, C=Ls, doble=False, vars_=("A", "B", "C", "D", "E", "F", "B")); K.escritorio_direccion(F, -7.7, -16.9, zu + 0.012); K.tapete(F, -9.7, -5.7, -18.6, -14.6, zu + 0.02)
    for x in (-8.35, -7.05):
        K.silla_comoda(F, x, -15.4, zu + 0.012, rz=K.PI, tela="cuero_miel")
    K.mesa_lateral(F, -10.2, -14.5, zu, r=0.45, alto=0.72); K.conjunto(F, "villa_oficina_piso", -10.2, -14.5, zu + 0.72, var="B"); K.conjunto(F, "villa_oficina_piso", -4.95, -19.0, zu, var="A"); K.conjunto(F, "villa_cuadro", -10.986, -17.2, zu + 1.8, rz=-K.PI / 2, var="B")
    K.escalera_movil(F, -9.4, -19.28, zu + 0.012)
    # Vestidor
    D.piso(4.53, 11, -13.53, -6, zu + 0.02, "marmol_piso"); K.closet_abierto(F, 7.05, -19.688, zu + 0.012, tramos=5, vars_="ABCAB"); K.closet_abierto(F, 10.988, -16.75, zu + 0.012, rz=K.PI / 2, tramos=4, vars_="BCAB"); K.isla_vestidor(F, 7.3, -16.6, zu + 0.012)
    K.espejo(F, 6.4, -13.672, zu + 0.12, zu + 2.4, 1.1, rz=K.PI, luz=True); K.tocador_vanidad(F, 9.0, -13.672, zu + 0.012, rz=K.PI); K.tapete(F, 5.6, 9.0, -18.2, -15.0, zu + 0.02, mat="tapete_fibra"); K.puff(F, 5.3, -17.9, zu + 0.012, tela="terciopelo")
    # Baño con la tina viendo al mar
    K.tina(F, 7.6, -8.4, zu + 0.024, rz=0.0, vestir="B"); K.tocador_doble(F, 7.7, -13.528, zu, rz=0, largo=2.6, zona="anfitrion", vestir="A"); K.regadera(F, 10.99, -10.0, zu + 0.02, rz=K.PI / 2, ancho=1.5, fondo=1.5, muro=True, vestir="B")
    K.wc(F, 10.1, -13.528, zu + 0.02, vestir="A"); K.conjunto(F, "villa_bano_rincon", 4.532, -9.75, zu + 0.024, rz=-K.PI / 2, var="A"); K.conjunto(F, "villa_planta", 10.2, -6.9, zu + 0.02, var="B"); K.conjunto(F, "villa_planta", 9.0, -6.75, zu + 0.02, var="D")
    K.apagador(D, -2.6, -19.688, zu, rz=0, zona="anfitrion")
    for a, b, va, vb in ((-10.9, -10.1, -10.15, -7.6), (-1.7, -1.0, -3.9, -1.65), (1.0, 1.7, 1.65, 3.9), (10.1, 10.9, 7.6, 10.15)):
        K.cortina(D, a, b, -6.20, zu + 0.03, t2 - 0.22, pliegues=7, riel=(-10.9, -1.0) if a < -5 else (1.0, 10.9) if a > 5 else False, velo=(va, vb))
    # Techo de vigas de teca, muro de cabecera en lambrín y estar frente al mar: la recámara deja de ser un salón vacío
    for i in range(6):
        Ls.caja(-4.39, 4.39, -18.4 + i * 2.3 - 0.07, -18.4 + i * 2.3 + 0.07, t2 - 0.19, t2 - 0.012, "teca", sin="Zx")
    K.frente(Ls, -4.39, 4.39, -19.680, zu + 0.012, t2 - 0.2, "lambrin")
    K.tapete(D, -2.9, 2.9, -12.75, -8.35, zu + 0.02)
    K.sofa(F, 0, -12.0, zu + 0.012, largo=3.0, tela="lino", cojines=("tela_arena", "tela_turquesa", "tela_blanca"), manta="A"); K.mesa_centro(F, 0, -10.55, zu + 0.012, 1.5, 0.8, decor=False, vestir="B")
    K.sillon(F, -2.25, -10.4, zu + 0.012, rz=-K.PI / 2 - 0.25); K.sillon(F, 2.25, -10.4, zu + 0.012, rz=K.PI / 2 + 0.25); K.puff(F, 0.9, -8.95, zu + 0.012, tela="tela_arena"); K.puff(F, 0.1, -8.85, zu + 0.012, tela="tela_arena")
    K.mesa_lateral(F, 1.82, -12.1, zu + 0.012); K.conjunto(F, "villa_lectura", 1.82, -12.1, zu + 0.512, var="A"); K.lampara_pie(F, -1.95, -12.25, zu + 0.012, zona="anfitrion", ancla=True)
    for s in (-1, 1):
        K.consola(F, s * 4.388, -13.35, zu + 0.012, rz=s * K.PI / 2, largo=1.5, flores=s > 0)
        K.conjunto(F, "villa_planta", s * 3.75, -6.95, zu + 0.012, var="AC"[s > 0])
    K.ventilador(F, 0, -14.4, t2 - 0.19, zona="anfitrion", r=0.90, cuelga=0.50); K.ventilador(F, 0, -9.2, t2 - 0.19, zona="anfitrion", r=0.90, cuelga=0.50); K.ventilador(F, -7.7, -9.6, t2 - 0.012, zona="anfitrion", r=0.90, cuelga=0.50)
    for x, y, r in ((-3.0, -19.688, 0), (3.0, -19.688, 0), (4.388, -11.95 + 0.3, K.PI / 2), (-4.388, -8.0, -K.PI / 2), (-10.988, -11.4, -K.PI / 2), (-5.4, -19.688, 0)):
        K.contacto(F, x, y, zu + 0.30, rz=r)
    # Baño: laja en el muro de la regadera, losa de mármol tras el tocador, diván, tapetes y canasta de ratán sobre la tina
    K.izquierda(Ls, 10.984, -13.52, -6.1, zu + 0.02, t2 - 0.2, "laja"); K.frente(Ls, 5.7, 9.45, -13.516, zu + 0.02, t2 - 0.2, "marmol")
    K.lampara_villa(F, 7.6, -8.4, t2 - 0.012, cuelga=1.15, r=0.36, zona="anfitrion", ancla=False)
    K.daybed(F, 5.25, -7.65, zu + 0.024, rz=-K.PI / 2, largo=1.7, vestir="A"); K.tapete(F, 6.4, 9.0, -12.9, -11.9, zu + 0.024, mat="tapete_fibra"); K.tapete(F, 6.0, 7.0, -9.4, -7.4, zu + 0.024, mat="tapete_fibra")
    K.contacto(F, 9.75, -13.528, zu + 1.10)
    K.sala_azotea(F, 14.5, -1.5, zu, rz=K.PI); K.sala_azotea(F, -14.5, -1.5, zu, rz=K.PI)
    K.jacuzzi_villa(Ls, 16.6, -12.0, zu, r=1.6, alto=0.6, prof=0.68, zg=K.PI); K.conjunto(F, "villa_jacuzzi", 14.79, -12.0, zu + 0.6, rz=K.PI / 2, var="A"); K.conjunto(F, "villa_toallas", 13.4, -14.6, zu, rz=-K.PI / 2, var="A")
    K.barra_villa(F, 17.0, -6.6, zu, largo=2.0, C=Ls, conj="villa_azotea_bar", piedra="travertino", var="A")
    for x, y in ((-20.2, 2.8), (-12.0, 2.8), (12.0, 2.8), (20.2, 2.8), (12.2, -8.4), (20.2, -10.5), (-12.2, -9.5), (-20.2, -10.5), (-3.0, 2.8), (3.0, 2.8)):
        K.linterna(D, x, y, zu + 0.012, alto=0.55)
    for x, y in ((14.5, -1.6), (-14.5, -1.6), (16.6, -9.4)):
        D.ancla("luz", x, y, zu + 2.4, zona="azotea", tipo="colgante")
    for x, y, q in ((19.9, -7.6, "A"), (19.9, 2.4, "C"), (-19.9, 2.4, "C"), (12.4, -19.6, "B"), (-12.4, -7.0, "D")):
        K.conjunto(F, "villa_planta_exterior", x, y, zu, var=q)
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
        K.espejo(D, sx * 6.6, -21.99, z + 0.3, z + 3.9, 2.6, rz=0, luz=True); K.consola(D, sx * 6.6, -21.96, z, largo=2.6, flores=False, lampara=True, zona="salon"); K.conjunto(F, "villa_consola_entrada", sx * 6.6 - 0.35, -21.96, z + 0.80, var="AC"[sx > 0])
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
    K.mesa_recibidor(F, 0, -17.5, z + 0.02, r=1.0, C=Ls, var="A"); K.tapete(F, -2.0, 2.0, -19.5, -15.5, z + 0.02)
    for sx, sy, q in ((-3.7, -19.6, "A"), (3.7, -19.6, "B"), (-3.7, -14.9, "C"), (3.7, -14.9, "D")):
        K.pedestal(F, sx, sy, z + 0.02, var=q, C=Ls)
    for sx in (-1, 1):
        K.sala_villa(F, sx * 9.5, -6.2, z + 0.02, rz=sx * -K.PI / 2, largo=3.6, var="AB"[sx > 0], zona="salon"); K.conjunto(F, "villa_planta", sx * 15.0, -3.2, z + 0.02, var="CB"[sx > 0]); K.conjunto(F, "villa_planta", sx * 7.1, -2.9, z + 0.02, var="BA"[sx > 0])
    K.sala_villa(F, -5.3, -10.6, z + 0.02, rz=K.PI / 2, largo=2.6, tela="terciopelo", var="B", zona="salon", lampara=False)
    # Cine privado: caja de madera de 4.2 m de alto con dos filas de butacas; su frente es la cava y su costado, la galería
    cx0, cx1, cy0, cy1, ch = -15.8, -8.3, -21.9, -14.5, z + 4.2
    Ls.caja(cx0, cx1, cy1 - 0.16, cy1, z, ch, "nogal", sin="zZ"); Ls.caja(cx1 - 0.16, cx1, -19.4, cy1 - 0.16, z, ch, "interior", sin="zZ"); Ls.caja(cx1 - 0.16, cx1, cy0, -20.6, z, ch, "interior", sin="zZ"); Ls.caja(cx1 - 0.16, cx1, -20.6, -19.4, z + 2.6, ch, "interior", sin="Z")
    Ls.caja(cx0, cx0 + 0.1, cy0, cy1, z, ch, "nogal", sin="zZ"); Ls.caja(cx0 - 0.02, cx1 + 0.12, cy0, cy1 + 0.12, ch, ch + 0.12, "nogal", sin="y"); K.frente(F, cx0, cx1 + 0.12, cy1 + 0.121, ch - 0.03, ch - 0.005, "luz_indirecta")
    ix0, ix1, iy0, iy1 = cx0 + 0.1, cx1 - 0.16, cy0 - 0.09, cy1 - 0.16
    K.izquierda(F, ix1 - 0.012, -19.4, iy1, z, ch, "lambrin"); K.atras(F, ix0, ix1, iy1 - 0.012, z, ch, "lambrin"); K.frente(F, ix0, ix1, iy0 + 0.012, z, ch, "lambrin"); K.derecha(F, ix0 + 0.012, iy0, iy1, z, ch, "terciopelo"); K.izquierda(F, ix1 - 0.012, iy0, -20.6, z, ch, "lambrin")
    F.piso(ix0, ix1, iy0, iy1, z + 0.03, "terciopelo"); F.piso(ix0, ix1, iy0, iy1, ch - 0.01, "negro", abajo=True)
    F.poligono([(ix0 + 0.02, -20.6), (ix0 + 0.06, -20.6), (ix0 + 0.06, -15.4), (ix0 + 0.02, -15.4)], z + 0.82, z + 3.72, "negro"); K.derecha(F, ix0 + 0.075, -20.4, -15.6, z + 0.92, z + 3.62, "pantalla_mar", uv=True)
    K.derecha(F, ix0 + 0.03, -20.7, -15.3, z + 0.74, z + 0.80, "luz_indirecta"); K.marco_puerta(F, cx1 - 0.08, -20.6, z, ancho=1.2, alto=2.6, fondo=0.16, rz=K.PI / 2)
    Ls.caja(-11.35, ix1, iy0, iy1, z, z + 0.20, "nogal", sin="zyYX") ; F.piso(-11.35, ix1, iy0, iy1, z + 0.212, "terciopelo"); K.izquierda(F, -11.352, iy0, iy1, z + 0.15, z + 0.18, "luz_indirecta")
    for k, (bx, bz) in enumerate(((-12.6, z + 0.03), (-10.1, z + 0.212))):
        for i in range(3):
            K.butaca(F, bx, -19.0 + i * 1.5, bz, rz=K.PI / 2, cobija=(i + k) % 3 == 0)
        for i in range(2):
            F.bloque(bx - 0.2, bx + 0.24, -18.25 + i * 1.5 - 0.17, -18.25 + i * 1.5 + 0.17, bz, bz + 0.58, "nogal", r=0.01, sin="z"); K.conjunto(F, "villa_cine", bx + 0.02, -18.25 + i * 1.5, bz + 0.58, rz=K.PI / 2, var="ABC"[(i + k) % 3])
    K.focos(F, [(ix0 + 0.9 + (i * 0.618 % 1) * 6.0, iy0 + 0.4 + (i * 0.377 % 1) * 6.2) for i in range(26)], ch - 0.012, d=0.035)
    for y, f in ((iy0 + 0.10, K.frente), (iy1 - 0.10, K.atras)):                    # candilejas arriba y al pie de los dos muros
        f(F, ix0 + 0.1, ix1 - 0.1, y, ch - 0.30, ch - 0.26, "luz_indirecta"); F.piso(ix0 + 0.1, ix1 - 0.1, min(y, y + (0.09 if f is K.atras else -0.09)), max(y, y + (0.09 if f is K.atras else -0.09)), ch - 0.30, "nogal", abajo=True)
    for y in (-18.9, -16.4):
        K.izquierda(F, ix1 - 0.05, y - 0.05, y + 0.05, z + 1.75, z + 2.25, "luz_indirecta"); F.caja(ix1 - 0.09, ix1 - 0.012, y - 0.08, y + 0.08, z + 1.70, z + 2.30, "laton", sin="X")
    K.conjunto(F, "villa_proyector", ix1 - 0.015, -17.5, z + 2.95, rz=K.PI / 2, var="A"); D.ancla("luz", -11.0, -18.0, z + 3.4, zona="cine", tipo="indirecta"); K.apagador(F, -8.288, -21.1, z, rz=-K.PI / 2, zona="cine")
    # Cava a la vista en el frente del cine, con su mesa de cata
    K.cava_muro(F, -12.1, cy1, z + 0.02, ancho=7.0, alto=3.4); K.mesa_alta(F, -12.2, -11.9, z + 0.02); Ls.caja(-12.9, -11.5, -12.1, -11.7, z, z + 0.9, "nogal", sin="z")
    for x in (-12.7, -11.7):
        K.lampara_villa(F, x, -11.9, t - 0.35, cuelga=5.4, r=0.16, mat="laton", zona="salon", ancla=False)
    # Galería del costado del cine
    for y, q in ((-18.4, "A"), (-16.9, "F"), (-15.35, "C")):
        K.conjunto(F, "villa_cuadro", cx1 + 0.002, y, z + 1.75, rz=-K.PI / 2, var=q); K.luz_cuadro(F, cx1, y, z + 2.58, rz=-K.PI / 2); K.conjunto(F, "villa_ficha", cx1 + 0.002, y + 0.86, z + 1.25, rz=-K.PI / 2, var="A")
    K.conjunto(F, "villa_mascara", 4.5, -21.985, z + 1.9, var="A"); K.conjunto(F, "villa_jarron_piso", -4.4, -21.55, z + 0.02, var="A"); K.conjunto(F, "villa_tapete", 0, -21.0, z + 0.022, rz=K.PI, var="B")
    # Piano de cola viendo al salón
    K.piano(F, 5.0, -6.1, z + 0.02, rz=K.PI + 0.12); Ls.caja(4.55, 5.45, -7.0, -6.2, z + 0.70, z + 0.95, "laca_negra", sin=""); K.conjunto(F, "villa_carrito", 3.6, -10.2, z + 0.02, rz=K.PI / 2, var="A")
    # Bar con botellas de verdad y comedor de gala
    Ls.caja(8.5, 15.0, -19.6, -19.0, z, z + 1.04, "marmol_verde", sin="z"); K.frente(F, 8.5, 15.0, -18.998, z + 0.08, z + 1.0, "lambrin"); F.bloque(8.35, 15.15, -19.72, -18.72, z + 1.06, z + 1.12, "marmol_verde", r=0.012); K.frente(F, 8.6, 14.9, -18.99, z + 1.01, z + 1.04, "luz_indirecta"); F.caja(8.6, 14.9, -18.80, -18.77, z + 0.20, z + 0.225, "laton", sin="")
    F.caja(8.5, 15.4, -21.98, -21.45, z + 0.02, z + 0.92, "nogal", sin="yz"); K.frentes(F, 8.5, 15.4, -21.449, z + 0.10, z + 0.90, 8, 1, parada=True); F.bloque(8.48, 15.42, -21.99, -21.42, z + 0.92, z + 0.96, "marmol_verde", r=0.008, sin="y")
    K.barra_botellas(F, 8.6, 15.4, -21.97, z + 1.35, niveles=4, alto=0.5, reales=True)
    for x in (10.2, 13.3):
        K.conjunto(F, "villa_bar", x, -19.24, z + 1.12, var="AB"[x > 12])
    for i in range(6):
        K.banco_barra(F, 9.2 + i * 1.05, -18.1, z + 0.02, alto=0.80, rz=K.PI, tela="cuero_miel")
    K.tapete(F, 5.3, 11.7, -13.9, -10.1, z + 0.02); K.mesa_villa(F, 8.5, -12.0, z + 0.03, largo=5.2, ancho=1.25, sillas=6, puesto="puesto_gala", vars_puesto=["A"], centro=None, mantel=True, tarjetas=True, tela="terciopelo")
    for x in (7.4, 9.6):
        K.conjunto(F, "villa_gala_centro", x, -12.0, z + 0.7725, var="A")
    K.conjunto(F, "villa_mayordomo", 14.6, -12.0, z + 0.02, rz=K.PI / 2, var="B")
    for i in range(7):
        for j in range(2):
            K.lampara_villa(F, -9 + i * 3, -14 + j * 6, t - 0.4, cuelga=2.2 + ((i + j) % 3) * 0.6, r=0.45, zona="salon", ancla=((i + j) % 3 == 0))
    # ── Dos alas de suites: 3 niveles × 4 suites, galería atrás, escalera y azotea ──
    hp, bay = 3.6, 6.6
    Lw, zt = 4 * bay, z + 3 * hp
    for s in (-1, 1):
        gs = [P.inicio() for P in (B, Ls, D)]
        for q in range(3):
            zz = z + q * hp
            if q:
                B.caja(-0.2, Lw + 0.2, -9.2, 5.75, zz - 0.3, zz, "estuco"); Ls.piso(0, Lw, 3.0, 5.7, zz - 0.305, "teca", abajo=True)
            _nivel(Ls, D, 0.0, 4, bay, zz, hp - 0.3, q, pref="e" if s > 0 else "p", modulo=("suite_ala",) * 2 if s > 0 else ("suite_ala_e",) * 2)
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
            P.mueve_desde(g, (19.9, -14.0, 0), math.radians(-24))        # 2.4 m más afuera: ya no se mete al pabellón
            if s < 0:                                           # el ala poniente es el espejo de la oriente
                P.espejo_x(g)
    # ── Terraza ──
    for i in range(10):
        K.camastro(D, -18 + i * 4.0, 12.6, z, rz=K.PI, toalla=False); K.conjunto(F, "villa_camastro", -18 + i * 4.0, 13.32, z + 0.44, rz=K.PI, var="ABC"[i % 3])
        if i % 2 == 0:
            K.sombrilla(D, -16 + i * 4.0, 11.2, z, r=1.8); K.mesa_lateral(F, -16 + i * 4.0, 12.5, z, r=0.23, alto=0.42, mat="teca"); K.conjunto(F, "villa_mesita_sol", -16 + i * 4.0, 12.5, z + 0.42, rz=K.PI, var="ABC"[i // 2 % 3])
    for sx in (-1, 1):
        K.cama_balinesa(D, sx * 23.5, 18.5, z, rz=K.PI); K.cama_balinesa(D, sx * 23.5, 25.5, z, rz=K.PI)
    K.jacuzzi_villa(Ls, -31, 22, z, r=3.6, alto=0.5, prof=0.9, seg=48, faldon="travertino", escalon=False)
    for g, q in ((60, "A"), (180, "B"), (300, "C")):
        K.conjunto(F, "villa_jacuzzi", -31 + 3.81 * math.cos(K.G(g)), 22 + 3.81 * math.sin(K.G(g)), z + 0.5, rz=K.G(g - 90), var=q)
    K.conjunto(F, "servicio_baul", -20.6, 12.7, z, var="B"); K.conjunto(F, "servicio_baul", 20.6, 12.7, z, var="C"); K.conjunto(F, "servicio_cesto", 24.9, 22.0, z); K.conjunto(F, "servicio_sombrillas", -19.4, 12.75, z, var="B")
    K.conjunto(F, "villa_toallas", -26.2, 18.6, z, rz=0.6, var="A"); K.conjunto(F, "villa_flotadores", 4, 21, z - 0.05, var="A"); K.conjunto(F, "villa_flotadores", -7, 24, z - 0.05, rz=2, var="C")
    Ls.cilindro(31, 22, z, z + 0.45, 4.6, "piedra_muro", seg=24)
    Ls.cilindro(31, 22, z + 0.05, z + 0.47, 3.9, "tela_arena", seg=24)
    Ls.cilindro(31, 22, z + 0.06, z + 0.48, 3.0, "travertino", seg=24)
    K.brasero(Ls, 31, 22, z + 0.06, 0.9)
    for i in range(8):
        a = i * K.PI / 4 + 0.3
        D.ancla("asiento", 31 + 3.45 * math.cos(a), 22 + 3.45 * math.sin(a), z + 0.47, rz=a + K.PI / 2, tipo="banco")
    K.pergola(Ls, -16.5, 16.5, 31.4, 36.6, z, z + 3.3)
    for i in range(5):
        K.mesa_villa(F, -12.8 + i * 6.4, 34.0, z, largo=5.6, ancho=1.25, sillas=6, mat="teca", tela="tela_blanca", puesto="puesto_gala", vars_puesto=["A"], centro=None, mantel=True, tarjetas=(i == 2))
        for x in (-1.25, 1.25):
            K.conjunto(F, "villa_gala_centro", -12.8 + i * 6.4 + x, 34.0, z + 0.7425, var="AB"[i % 2])
        K.lampara_villa(F, -12.8 + i * 6.4, 34.0, z + 3.5, cuelga=1.3, r=0.42, zona="gala", ancla=(i % 2 == 0))
        K.lampara_villa(F, -9.6 + i * 6.4, 34.0, z + 3.5, cuelga=1.0, r=0.3, zona="gala", ancla=False) if i < 4 else None
    K.barra_villa(F, -20.2, 34.0, z, rz=-K.PI / 2, largo=2.6, bancos=4, C=Ls, conj="villa_azotea_bar", piedra="travertino", var="B"); K.asador(F, 20.6, 34.0, z, rz=K.PI / 2, largo=3.0, C=Ls)
    for x, y, q in ((-17.6, 31.0, "A"), (17.6, 31.0, "A"), (-17.6, 37.0, "C"), (17.6, 37.0, "C"), (-5.0, 5.0, "C"), (5.0, 5.0, "C")):
        K.conjunto(F, "villa_planta_exterior", x, y, z, var=q)
    for x in (-22, -14, 14, 22):
        K.conjunto(F, "villa_antorcha", x, 30.2, z, var="A")
    for x in (-40, -30, 30, 40):
        K.brasero(Ls, x, 37.5, z, 0.5)
    for x in range(-44, 45, 8):
        K.jardinera(Ls, x - 1.5, x + 1.5, -29.6, -28.8, z, 0.5, planta="hoja" if x % 16 else "flor_buganvilia") if abs(x) > 16 else None
    for x in (-18.5, -10, 10, 18.5):
        K.linterna(D, x, 30.0, z, alto=0.55); K.linterna(D, x, 14.6, z, alto=0.55)
    K.baranda(Ls, -47, -22, 39.9, z); K.baranda(Ls, 22, 47, 39.9, z)
    K.baranda(Ls, 28, 39.9, -47, z, eje="y"); K.baranda(Ls, 28, 39.9, 47, z, eje="y")
    K.escalones(B, -9, 9, -30, z, 4)
    F.mats = ["luz_cava" if m == "luz_botellero" else m for m in F.mats]
    return _decora((B, Ls, D, F), 0)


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
    for sx, v in ((-2.3, "A"), (2.3, "B")):
        K.conjunto(D, "resort_recepcion", sx, -9.85, z + 1.12, var=v)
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
            K.sofa(D, 25.25, -0.6, z, largo=3.0, rz=K.PI); K.mesa_centro(D, 25.25, -2.6, z, 1.4, 0.7, decor=False); K.conjunto(D, "resort_mesa_sala", 25.25, -2.6, z + 0.372, var="B")
            K.conjunto(D, "resort_flores", 24.55, -8.35, z + 0.76)
            K.cuadro(D, xb - 0.312, -4, z + 1.3, z + 2.9, 2.6, rz=K.PI / 2, arte="arte_mar")
        else:
            for k, y in enumerate((-9.5, -5.5, -1.5)):                      # repisas de boutique en el muro de piedra
                D.caja(xb - 0.75, xb - 0.3, y - 1.4, y + 1.4, z + 0.5 + 0.0, z + 0.56, "nogal", sin="X"); D.caja(xb - 0.7, xb - 0.3, y - 1.4, y + 1.4, z + 1.3, z + 1.35, "nogal", sin="X")
                D.caja(xb - 0.7, xb - 0.3, y - 1.4, y + 1.4, z + 2.1, z + 2.15, "nogal", sin="X")
                for q, zz in enumerate((0.56, 1.35, 2.15)):
                    for j in range(3):
                        K.conjunto(D, "resort_boutique_repisa", xb - 0.31, y - 0.93 + j * 0.93, z + zz, rz=K.PI / 2, var="ABCDEF"[(k * 4 + q * 3 + j * 2 + (q * j) % 2) % 6])
                K.izquierda(D, xb - 0.31, y - 1.4, y + 1.4, z + 2.15, z + 2.2, "luz_indirecta")
            K.mesa_exhibe(D, 24.6, -5.6, z, rz=0.0); K.mesa_exhibe(D, 25.6, -1.2, z, rz=K.PI / 2, cubierta="nogal")
            for q, y in enumerate((-6.0, -2.6, 0.8)):
                K.perchero(D, 21.2, y, z, rz=K.PI / 2, largo=2.4, n=9)
            K.perchero(D, 23.6, -10.4, z, rz=0, largo=2.2, n=8); K.perchero(D, 27.6, 2.4, z, rz=0, largo=2.6, n=10)
            K.puff(D, 27.4, -9.6, z); K.puff(D, 28.3, -8.9, z, tela="tela_turquesa")
            D.caja(22.6, 24.6, 1.6, 2.6, z, z + 1.0, "nogal", sin="z"); D.caja(22.5, 24.7, 1.5, 2.7, z + 1.0, z + 1.05, "marmol"); K.lampara_mesa(D, 22.8, 2.4, z + 1.05, zona=zona); K.conjunto(D, "resort_boutique_mostrador", 23.75, 2.1, z + 1.05, rz=K.PI, var="A")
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
        K.camastro(D, x, -12.4, z, rz=K.PI, toalla=i % 2 == 0); K.camastro(D, x + 1.15, -12.4, z, rz=K.PI, toalla=i % 2 == 1)
        K.sombrilla(D, x + 0.57, -14.2, z, r=1.9, tela="tela_blanca" if i % 2 else "tela_arena")
        D.caja(x + 0.42, x + 0.73, -12.0, -11.7, z, z + 0.36, "teca", sin="z"); K.conjunto(D, "servicio_mesita_sol" if i % 2 else "villa_mesita_sol", x + 0.575, -11.85, z + 0.36, rz=K.PI, var="ABC"[i % 3])
        K.conjunto(D, "villa_camastro", x + (i % 2) * 1.15, -11.68, z + 0.44, rz=K.PI, var="ABC"[(i * 2) % 3]); K.conjunto(D, "servicio_camastro", x + (1 - i % 2) * 1.15, -12.4, z + 0.44, rz=K.PI, var="ABCD"[(i * 3) % 4])
    for i in range(6):
        x = -23.0 + i * 8.6
        K.cama_balinesa(D, x, 17.6, z, rz=K.PI, acento=("tela_turquesa", "tela_coral")[i % 2])
        K.conjunto(D, "servicio_balinesa", x, 17.6, z + 0.48, rz=K.PI, var="AB"[i % 2])
        if i in (1, 3):                                         # entre las camas, dos hamacas de lino en su arco de teca
            S.hamaca_arco(Ls, D, x + 4.18, 15.3, z, rz=K.PI)
        else:
            K.camastro(D, x + 3.6, 15.4, z, rz=K.PI, toalla=False); K.camastro(D, x + 4.75, 15.4, z, rz=K.PI, toalla=False); S.vistas(D, x + 3.6, 15.4, z, i)
        K.linterna(D, x + 1.9, 14.2, z, alto=0.5)
    # Estaciones de toallas y agua fresca, cesto junto al jacuzzi y flotadores en el agua
    S.casa_alberca(Ls, D, 10.6, -20.55, z); S.regadera_cortesia(Ls, D, 23.7, 9.3, z, rz=K.PI / 2); S.mesa_atardecer(Ls, D, 27.2, 19.0, z)
    for x, y, g in ((-26.3, -12.2, 0.4), (-0.95, 14.6, 0.0), (21.2, -11.9, 0.0), (26.5, 0.4, 0.9)):
        K.conjunto(D, "servicio_cesto", x, y, z, rz=g)
    K.conjunto(D, "servicio_charola_camastro", 30 + 3.24 * math.cos(3.6), 3 + 3.24 * math.sin(3.6), z + 0.45, rz=3.6 + K.PI / 2); K.conjunto(D, "servicio_flotador", 9.5, 8.0, z - 0.04, rz=0.7)
    K.conjunto(D, "resort_alberca_estacion", 25.5, -9.4, z, rz=K.PI / 2)
    K.conjunto(D, "villa_toallas", 27.2, 7.4, z, rz=K.PI / 4); K.conjunto(D, "villa_flotadores", 6.0, 4.5, z - 0.04, var="A"); K.conjunto(D, "villa_flotadores", 14.5, -1.0, z - 0.04, rz=1.1, var="C")
    K.conjunto(D, "resort_salvavidas", -36.9, 3.0, z + 1.5, rz=K.PI / 2)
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
    for x, y in ((-27.5, -10.5), (23.5, -10.5), (-27.5, 13.5), (23.5, 13.5), (-9.0, -19.0), (16.6, -18.3)):
        K.maceta(D, x, y, z, r=0.36, alto=0.65, h=2.1)
    for x in (-30, -12, 24):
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
    # Hueca: los bartenders trabajan adentro; atrás, la contrabarra con sus estaciones y los exhibidores
    Ls.poligono(arco(4.6, 0, math.pi, 24, cy=-19.5) + arco(4.12, math.pi, 0, 24, cy=-19.5), z, z + 1.08, "marmol")
    D.poligono(arco(4.95, 0, math.pi, 24, cy=-19.5) + arco(4.0, math.pi, 0, 24, cy=-19.5), z + 1.08, z + 1.14, "nogal")
    Ls.caja(-4.0, 4.0, -19.98, -18.96, z, z + 1.08, "nogal", sin="z"); D.caja(-4.0, 4.0, -19.98, -18.90, z + 1.08, z + 1.14, "marmol")
    D.caja(-4.2, 4.2, -19.99, -19.9, z + 1.2, z + 4.6, "bronce_oscuro", sin="y")
    K.barra_botellas(D, -4.0, 4.0, -19.9, z + 1.35, niveles=6, alto=0.5, reales=True)
    for i in range(9):
        a = math.pi * (i + 0.5) / 9
        K.banco_barra(D, 5.55 * math.cos(a), -19.5 + 5.55 * math.sin(a), z, alto=0.80, rz=a + K.PI / 2, tela="cuero_miel")
    # Objetos de la barra (fábrica de objetos): un puesto por banco, estaciones del cantinero al fondo y exhibidores
    K.puestos_barra(D, 0, -19.5, z + 1.14, 4.93, [math.pi * (i + 0.5) / 9 for i in range(9)])
    for xe, v in ((-3.3, "A"), (-1.1, "C"), (1.1, "B"), (3.3, "D")):
        K.conjunto(D, "barra_estacion", xe, -19.4, z + 1.14, var=v)
    for xe, v in ((-2.2, "B"), (0.0, "A"), (2.2, "B")):
        K.conjunto(D, "barra_exhibidor", xe, -19.4, z + 1.14, var=v)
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
            if (x, y) == (10, -15.6):                          # ahí va la mesa del chef (servicio.py)
                continue
            ns = 4 if (x // 4 + int(y)) % 2 else 2
            K.mesa_redonda(D, x, y, z, r=0.62 if ns == 4 else 0.55, sillas=ns, giro=0.4 + (x % 3) * 0.3)
            if ns == 2 and (x, y) == (-10, -15.6):
                S.lugar_nino(D, x, y, z, 0.55, 0.4 + (x % 3) * 0.3)
            elif ns == 2:
                S.detalle_mesa(D, x, y, z, 0.55, 0.4 + (x % 3) * 0.3)
    S.salon(D, z)
    for r, zz, n in ((28.5, z, 13), (38.5, z - 0.9, 17), (47.5, z - 1.8, 21)):
        for i in range(n):
            a = math.pi * (i + 0.5) / n
            if n == 21 and i in (0, 20):
                K.sala_exterior(D, r * math.cos(a), -2 + r * math.sin(a), zz, rz=a + K.PI / 2)
                continue
            K.mesa_redonda(D, r * math.cos(a), -2 + r * math.sin(a), zz, r=0.55 if i % 3 else 0.62, sillas=2 if i % 3 else 4, giro=a + K.PI / 2 + (0 if i % 3 else K.PI / 4), silla_mat="teca")
            if i % 3:
                S.detalle_mesa(D, r * math.cos(a), -2 + r * math.sin(a), zz, 0.55, a + K.PI / 2, brisa=True)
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
    B.piso(1.52, 6.25, -5, -1.32, z + 0.024, "marmol_piso")
    # Forros interiores cálidos y plafones con cajillo de luz indirecta
    K.forro(B, -6.25, -4.6, -5.0, z, t, cara=1); K.forro(B, -3.5, 1.4, -5.0, z, t, cara=1); K.forro(B, 1.52, 6.25, -5.0, z, t, cara=1)
    K.forro(B, -1.2, 3.0, 6.25, z, t, eje="y", cara=-1); K.forro(B, -5.0, -1.32, 6.25, z, t, eje="y", cara=-1)
    K.cielo_raso(B, -6.25, 1.4, -5, 3, t, zona="sala"); K.cielo_raso(B, 1.52, 6.25, -1.2, 3, t, zona="recamara"); K.cielo_raso(B, 1.52, 6.25, -5, -1.32, t, cajillo=0.3, zona="bano")
    K.apagador(D, -3.3, -4.985, z, rz=0, zona="sala"); K.apagador(D, 1.385, -1.0, z, rz=K.PI / 2, zona="recamara"); K.apagador(D, 1.535, -2.75, z, rz=-K.PI / 2, zona="bano")
    zp = z + 0.02
    D.ancla("cuarto", 0.0, 0.0, z, zona="suite", an=7.3, y0=-5.7, y1=8.1, alto=3.1)
    K.marco_puerta(D, -4.6, -5.1, z, ancho=1.1, alto=2.3, fondo=0.20); K.puerta(D, -4.55, -5.04, z, ancho=1.01, alto=2.25, rz=0, abre=K.G(84), vestir="A")
    K.conjunto(D, "placa_cuarto", -3.22, -5.2, z + 1.52, rz=K.PI, var="100"); K.conjunto(D, "pasillo_puerta", -4.05, -5.2, z + 0.012, rz=K.PI, var="B")
    K.conjunto(D, "recibidor_cuarto", -2.68, -4.985, zp, rz=0, var="C")
    K.marco_puerta(D, 1.46, -2.5, z, ancho=1.0, alto=2.3, fondo=0.12, rz=K.PI / 2)
    D.caja(1.442, 1.478, -2.52, -2.35, z + 0.03, z + 2.27, "nogal", sin="zZy"); D.caja(1.436, 1.484, -2.40, -2.385, z + 0.92, z + 1.16, "bronce")
    # Remates: zoclo, focos empotrados y muro de cabecera en lambrín
    for a, b in ((-3.4, 1.4),):
        K.zoclo(D, a, b, -4.988, z + 0.01, cara=1)
    K.zoclo(D, 1.52, 6.24, -1.188, z + 0.01, cara=1); K.zoclo(D, -1.18, 3.0, 6.238, z + 0.01, eje="y", cara=-1); K.zoclo(D, -4.99, -2.56, 1.388, z + 0.01, eje="y", cara=-1)
    K.zoclo(D, 1.53, 4.86, -4.988, z + 0.015, cara=1, mat="marmol"); K.zoclo(D, 1.53, 6.24, -1.332, z + 0.015, cara=-1, mat="marmol"); K.zoclo(D, -3.46, -1.33, 6.238, z + 0.015, eje="y", cara=-1, mat="marmol"); K.zoclo(D, -4.98, -2.56, 1.532, z + 0.015, eje="y", cara=1, mat="marmol")
    K.izquierda(D, 6.232, -1.18, 2.98, zp, t - 0.14, "lambrin")
    K.focos(D, [(-5.2, -4.0), (-4.05, -4.2), (-2.4, -4.0), (-0.4, -4.0), (-5.0, -0.6), (-2.6, -0.6), (-5.0, 1.8), (-2.6, 1.8), (0.1, 0.2), (0.1, -2.2), (0.1, 2.2)], t - 0.013)
    K.focos(D, [(5.6, -0.55), (5.6, 2.35), (3.2, 0.9), (3.2, 2.3), (3.2, -0.5), (2.6, -4.1), (3.8, -4.1), (5.5, -4.2), (5.3, -2.6), (2.3, -2.4)], t - 0.013)
    # Recámara: cama king contra el muro derecho, cortinas y arte
    K.cama_king(D, 5.05, 0.9, z, rz=K.PI / 2, zona="recamara", vestir="D", buros="C")
    K.tapete(D, 2.3, 5.6, -0.7, 2.6, z + 0.02)
    K.cuadro(D, 3.6, -1.19, z + 1.25, z + 2.35, 0.9, rz=0, arte="arte_palma"); K.cuadro(D, 2.45, -1.19, z + 1.25, z + 2.35, 0.9, rz=0, arte="arte_sol")
    zc = t - 0.16
    K.cortina(D, 5.55, 6.2, 2.82, z + 0.03, zc, fondo=0.06, riel=(1.55, 6.24), velo=(3.4, 5.6)); K.cortina(D, -6.2, -5.55, 2.82, z + 0.03, zc, fondo=0.06, riel=(-6.24, -1.2), velo=(-5.6, -3.6))
    K.cortina(D, 1.55, 1.95, 2.82, z + 0.03, zc, pliegues=4, fondo=0.06); K.cortina(D, -1.75, -1.25, 2.82, z + 0.03, zc, pliegues=4, fondo=0.06)
    K.conjunto(D, "rincon_planta", 1.95, 2.25, zp, var="B")
    # Clima perfecto: dos ventiladores de teca y celosías sobre las puertas; contactos donde se necesitan
    K.ventilador(D, -4.2, -0.6, t - 0.013, zona="sala"); K.ventilador(D, 3.6, 0.9, t - 0.013, zona="recamara")
    K.ventila(D, -4.05, -4.985, z + 2.42, ancho=0.95, alto=0.36); K.ventila(D, 1.385, -2.0, z + 2.42, rz=K.PI / 2, ancho=0.9, alto=0.34)
    for x, y, r in ((-6.238, 1.15, -K.PI / 2), (-1.95, -4.988, 0), (1.388, -0.35, K.PI / 2), (2.2, -1.188, 0)):
        K.contacto(D, x, y, z + 0.30, rz=r)
    K.halo(D, 2.45, -1.186, t - 0.28, 1.2, 1.8, mat="halo_foco"); K.halo(D, 3.6, -1.186, t - 0.28, 1.2, 1.8, mat="halo_foco")
    # Estancia: tele con el océano en el muro de piedra, sofá, dos sillones, mesa de centro y tapete
    K.tv(D, -6.24, -0.6, z, rz=-K.PI / 2, ancho=1.7, consola=2.6, zona="sala", vestir="B")
    K.sofa(D, -2.45, -0.6, z, largo=2.9, rz=K.PI / 2, cojines=("tela_arena", "tela_turquesa", "tela_blanca"), manta="B")
    K.sillon(D, -4.3, 1.55, z, rz=K.PI + 0.25); K.sillon(D, -4.3, -2.75, z, rz=-0.25)
    K.mesa_centro(D, -4.2, -0.6, z, 0.8, 1.4, decor=False, vestir="D")
    K.tapete(D, -5.5, -1.8, -2.9, 1.7, z + 0.02)
    K.lampara_pie(D, -2.3, 1.5, z, zona="sala"); K.mesa_lateral(D, -2.5, -2.45, z, vestir="A")
    K.escritorio(D, -1.0, -4.98, z, rz=0, largo=1.7, zona="sala", espejo_arriba=True, vestir="D", comoda=True)
    K.closet(D, 0.8, -3.71, z, largo=2.28, rz=K.PI / 2, vestir="B")
    K.minibar(D, -5.45, -4.985, z, rz=0, largo=1.2, vestir="D"); K.conjunto(D, "bienvenida_champana", -5.45, -4.72, z + 0.92)
    K.conjunto(D, "rincon_planta", -5.72, 2.32, zp, var="A")
    K.mesa_redonda(D, 0.1, 0.2, zp, r=0.5, sillas=2, mantel=False, giro=0.7, servicio="servida", casual=True); K.lampara_colgante(D, 0.1, 0.2, t - 0.013, cuelga=1.35, r=0.24, ancla=False)
    # Baño: lavabo doble con espejo, espejo de cuerpo completo, regadera de lluvia, tina exenta y sanitario
    K.tocador_doble(D, 3.3, -4.985, z, rz=0, largo=2.3, zona="bano", vestir="D")
    K.espejo(D, 1.535, -3.75, z + 0.12, z + 2.25, 0.95, rz=-K.PI / 2, luz=True)
    K.regadera(D, 5.55, -4.99, z + 0.02, rz=0, ancho=1.36, fondo=1.5, muro=True, espejo_x=True, vestir="D")
    K.tina(D, 3.7, -2.05, z + 0.024, rz=-K.PI / 2, vestir="A")
    K.wc(D, 6.24, -2.45, z + 0.02, rz=K.PI / 2, vestir="C")
    K.conjunto(D, "toallero_muro", 2.35, -1.32, z + 0.024, rz=K.PI, var="B"); K.conjunto(D, "bata_gancho", 1.52, -3.0, z + 0.024, rz=-K.PI / 2, var="B")
    K.cuadro(D, 4.35, -1.335, z + 1.25, z + 2.15, 0.7, rz=K.PI, arte="arte_mar")
    K.conjunto(D, "rincon_planta", 1.84, -4.66, z + 0.024, var="C")
    K.lampara_colgante(D, 3.7, -2.05, t - 0.013, cuelga=0.9, r=0.26, zona="bano")
    # Terraza: deck, camastros, diván, sala de fuego y alberca de borde infinito con escalón de entrada
    B.caja(-7.2, 1.8, 3.2, 8.0, z, z + 0.04, "deck")
    B.caja(2.2, 5.8, 5.2, 5.75, z - 0.75, z - 0.35, "mosaico")                        # escalón-banca dentro del agua
    K.camastro(D, -5.9, 6.3, z + 0.04, rz=K.PI); K.camastro(D, -4.6, 6.3, z + 0.04, rz=K.PI)
    K.mesa_lateral(D, -5.25, 6.35, z + 0.04, r=0.2, alto=0.4, mat="teca", vestir="C")
    for x in (-5.9, -4.6):
        K.conjunto(D, "camastro_toalla", x, 6.3, z + 0.48, rz=K.PI)
    K.sombrilla(D, -5.25, 4.9, z + 0.04)
    K.daybed(D, -1.4, 4.3, z + 0.04, rz=0, largo=2.3, vestir="B")
    K.mesa_centro(D, -1.4, 5.6, z + 0.04, 1.1, 0.6, mat="teca", decor=False, vestir="B")
    K.conjunto(D, "terraza_rincon", 1.35, 3.75, z + 0.04, var="B"); K.conjunto(D, "alberca_cesto", 1.75, 5.5, z + 0.04); K.conjunto(D, "servicio_banca_baul", -3.45, 6.55, z + 0.04)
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
        for q in range(8):
            K.conjunto(D, "resort_boutique_repisa", -5.15 + q * 0.9, -3.985, zz + 0.045, var="ABCDEF"[(q * 5 + k * 2 + q // 6) % 6])
    K.espejo(D, 3.9, -3.988, z + 0.15, z + 2.5, 1.2, rz=0, luz=True)
    K.perchero(D, -5.2, -0.6, z, rz=K.PI / 2, largo=3.6, n=12); K.perchero(D, 5.3, -1.6, z, rz=K.PI / 2, largo=3.0, n=10)
    K.mesa_exhibe(D, -2.2, -0.4, z); K.mesa_exhibe(D, 1.6, 0.9, z, cubierta="nogal", rz=0.3)
    D.caja(2.4, 5.2, -2.6, -1.9, z, z + 1.0, "nogal", sin="z"); D.caja(2.3, 5.3, -2.7, -1.8, z + 1.0, z + 1.05, "marmol"); K.lampara_mesa(D, 4.9, -2.25, z + 1.05, zona="tienda"); K.florero(D, 2.6, -2.4, z + 1.05, h=0.5); K.conjunto(D, "resort_boutique_mostrador", 3.7, -2.25, z + 1.05, var="A")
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
                    K.camilla(D, dx, y, z, rz=K.PI, manta=("tela_arena", "tela_turquesa", "tela_coral")[i])
                    K.conjunto(D, "resort_spa_camilla", dx, y, z + 0.76, rz=K.PI, var="A" if dx < 14 else "B"); D.ancla("asiento", dx, y - 0.2, z + 0.76, rz=K.PI, tipo="cama")
                K.tapete(D, 11.6, 17.9, y - 1.9, y + 1.9, z + 0.02, mat="tapete_fibra"); K.maceta(D, 19.2, y + 2.2, z, r=0.3, alto=0.55, h=1.7)
                K.linterna(D, 14.7, y - 0.6, z, alto=0.45); K.florero(D, 19.3, y, z + 0.9, h=0.5)
                K.conjunto(D, "resort_spa_mueble", 19.78, y, z + 0.9, rz=K.PI / 2, var="ABC"[i]); K.conjunto(D, "resort_spa_piso", 14.6, y + 0.75, z, var="A")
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
            S.armario(Ls, D, 8.16, 6.2, z, rz=-K.PI / 2, conj="servicio_armario_spa", barra=True); K.conjunto(D, "servicio_cesto", 8.45, 4.25, z)
            K.conjunto(D, "resort_spa_piso", 11.2, -3.4, z, var="B"); K.conjunto(D, "resort_spa_piso", 17.4, 2.0, z, rz=2.0, var="A"); K.conjunto(D, "resort_spa_fuente", 9.1, -9.6, z, rz=0.6)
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
    K.espejo(D, 0, -9.6, z + 1.3, z + 3.0, 3.0, rz=0, luz=True); K.florero(D, -2.3, -8.1, z + 1.1, h=0.7); K.lampara_mesa(D, 2.4, -8.1, z + 1.1, zona="recepcion"); K.conjunto(D, "resort_recepcion", 0.2, -8.1, z + 1.1, var="C")
    K.apagador(D, 3.8, -9.588, z, rz=0, zona="recepcion")
    for sx in (-1, 1):
        K.sofa(D, sx * 4.3, -4.6, z, largo=2.4, rz=sx * -K.PI / 2); K.mesa_lateral(D, sx * 4.4, -2.9, z)
        K.maceta(D, sx * 5.4, -6.8, z, r=0.34, alto=0.6, h=2.0); K.linterna(D, sx * 5.6, 2.4, z, alto=0.5); K.linterna(D, sx * 5.6, 11.4, z, alto=0.5); K.conjunto(D, "resort_spa_piso", sx * 3.0, 11.9, z, rz=0 if sx > 0 else K.PI, var="A")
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
        K.camilla(D, sx, -0.5, z, rz=K.PI)
        K.conjunto(D, "resort_spa_camilla", sx, -0.5, z + 0.76, rz=K.PI, var="A" if sx > 0 else "B"); D.ancla("asiento", sx, -0.6, z + 0.76, rz=K.PI, tipo="cama")
        K.cortina(D, sx * 0.95 - 0.25, sx * 0.95 + 0.25, 2.38, z + 0.05, 2.85, mat="gasa", pliegues=4)
    D.caja(-0.9, 0.9, -2.49, -2.15, z + 0.8, z + 0.85, "nogal", sin="y"); K.florero(D, -0.5, -2.3, z + 0.85, h=0.45); K.frente(D, -0.9, 0.9, -2.488, z + 0.74, z + 0.8, "luz_indirecta")
    K.conjunto(D, "resort_spa_mueble", 0.1, -2.49, z + 0.85, var="B"); K.conjunto(D, "resort_spa_piso", -0.1, 0.7, z, var="A"); K.linterna(D, 2.5, -2.0, z, alto=0.45); K.maceta(D, -2.5, -2.0, z, r=0.26, alto=0.5, h=1.5)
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
    # La Casa de la Alberca en chico: armario surtido, sombrillas, cesto y cobijas para la noche (servicio.py)
    a = K.G(-22.5)
    S.armario(Ls, D, 8.25 * math.cos(a), 8.25 * math.sin(a), z, rz=a + K.PI / 2)
    for g, rr, q in ((-37.0, 8.05, "servicio_sombrillas"), (-6.5, 8.2, "servicio_cesto"), (217.0, 8.1, "servicio_cobijas")):
        K.conjunto(D, q, rr * math.cos(K.G(g)), rr * math.sin(K.G(g)), z, rz=K.G(g) + K.PI / 2)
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
    K.barra_botellas(D, 5.2, 10.8, -4.6, z + 1.1, niveles=3, reales=True); D.caja(5.0, 11.0, -4.7, -4.3, z, z + 1.06, "nogal", sin="z")
    for i in range(6):
        K.taburete(D, 5.5 + i, -1.8, z, rz=K.PI)
    for i in range(3):
        K.lampara_colgante(D, 6.0 + i * 2, -2.85, t1 - 0.2, cuelga=1.1, r=0.26, mat="laton", zona="club", ancla=(i == 1))
    K.maceta(D, -11.2, 1.2, z, r=0.36, alto=0.65, h=2.2); K.maceta(D, 11.2, 1.2, z, r=0.36, alto=0.65, h=2.2)
    K.cuadro(D, -3.0, -7.788, z + 1.2, z + 2.8, 2.6, rz=0, arte="arte_mar"); K.conjunto(D, "resort_nautico_timon", 3.0, -7.788, z + 1.75)
    K.mesa_centro(D, 2.6, -5.2, z, 1.5, 0.8, decor=False); K.conjunto(D, "resort_nautico_mesa", 2.6, -5.2, z + 0.372)
    for i in range(6):
        K.conjunto(D, "barra_puesto", 5.5 + i, -2.36, z + 1.12, rz=K.PI)
    for i, v in enumerate("ABD"):
        K.conjunto(D, "barra_estacion", 6.1 + i * 1.9, -3.1, z + 1.12, rz=K.PI, var=v)
    K.conjunto(D, "resort_buceo", 13.4, -2.6, z, rz=-K.PI / 2, var="A"); K.conjunto(D, "resort_nautico_muro", 12.2, 0.0, z, rz=-K.PI / 2)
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
    K.conjunto(D, "resort_playa_tablas", 14.3, -5.72, z + 0.16)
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


def _vara(P, a, b, r, mat, seg=6):
    """Tubo recto entre dos puntos (barandas, varas, antenas)."""
    d = [q - p for p, q in zip(a, b)]; l = math.sqrt(sum(c * c for c in d)) or 1e-6
    d = [c / l for c in d]; u = (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0)
    e1 = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]); m = math.sqrt(sum(c * c for c in e1)); e1 = [c / m for c in e1]
    e2 = (d[1] * e1[2] - d[2] * e1[1], d[2] * e1[0] - d[0] * e1[2], d[0] * e1[1] - d[1] * e1[0])
    co = [tuple(p[k] + r * (math.cos(2 * K.PI * i / seg) * e1[k] + math.sin(2 * K.PI * i / seg) * e2[k]) for k in range(3)) for p in (a, b) for i in range(seg)]
    P.malla(co, [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)], mat, suave=True)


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
                K.conjunto(D, "resort_muelle_bita", s * (x + 3.4), y - 1.22, zt, rz=K.PI, var="AB"[(x + i) % 2])
            K.conjunto(D, "resort_salvavidas", s * 8, y - 1.42, zt + 0.12, rz=K.PI)
    K.conjunto(D, "resort_muelle_entrada", 1.75, -10.6, zt, rz=K.PI)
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


def ventilador():
    """Ventilador de techo de tres aspas de teca labrada; el origen es el punto del plafón. «det» = lo que gira.
    Lo siembra js/capa_brisa.js en las anclas `ventilador`."""
    B, D = _par("ventilador")
    K.tubo_perfil(B, 0, 0, -0.075, 0.075, 0.075, ((0.0, 0.30), (0.12, 0.62), (0.45, 0.90), (0.85, 1.0), (1.0, 1.0)), "bronce", 22)
    B.cilindro(0, 0, -0.27, -0.06, 0.0125, "bronce", seg=10, tapas=False)
    K.tubo_perfil(B, 0, 0, -0.345, 0.095, 0.105, ((0.0, 0.94), (0.10, 1.0), (0.55, 1.0), (0.80, 0.80), (0.94, 0.38), (1.0, 0.18)), "bronce", 26)
    K.tubo_perfil(D, 0, 0, -0.425, 0.072, 0.098, ((0.0, 0.0), (0.05, 0.40), (0.22, 0.72), (0.50, 0.92), (0.80, 1.0), (1.0, 1.0)), "teca", 26)
    K.corona(D, 0, 0, -0.353, 0.0, 0.098, "bronce_oscuro", seg=26)
    for q in range(3):
        g = D.inicio()
        caras = []
        for lado in (1, -1):                                   # aspa: cara de arriba, cara de abajo; el canto sale de la costura
            filas = []
            for i in range(11):
                t = i / 10
                y = 0.055 + 0.685 * t
                w = 0.050 + 0.062 * math.sin(min(1.0, t * 1.25 + 0.08) * K.PI * 0.62) - 0.050 * max(0.0, (t - 0.86) / 0.14) ** 2
                giro = K.G(15 - 7 * t); g_ = 0.0085 * (1 - 0.55 * t)
                fila = []
                for j in range(7):
                    u = j / 6 * 2 - 1
                    x = u * w + 0.022 * math.sin(t * K.PI * 0.9)
                    z = lado * g_ * math.sqrt(max(0.0, 1 - u * u)) + 0.010 * (1 - u * u) * t - 0.018 * t * t
                    fila.append((x * math.cos(giro) - z * math.sin(giro), y, -0.385 + x * math.sin(giro) + z * math.cos(giro)))
                filas.append(fila)
            caras.append(filas)
        K.tira(D, caras[0], "teca"); K.tira(D, [f[::-1] for f in caras[1]], "teca")
        D.quad(caras[0][-1][1], caras[0][-1][5], caras[1][-1][5], caras[1][-1][1], "teca")
        D.mueve_desde(g, (0, 0, 0), q * 2 * K.PI / 3)
    return B, D


MODELOS = {f.__name__: f for f in (villa, ala, ventilador, habitacion, habitacion_b, suite_ala, suite_ala_e, horizonte, lobby, alberca, restaurante, suite, tienda, spa, cabina_spa, club_playa,
                                   club_nautico, staff, mirador, yate, marina, pista, avion, camastro, sombrilla, palapa, farol, banca)}
BISEL = {"villa": 0.03, "ala": 0.03, "horizonte": 0.04, "lobby": 0.03, "alberca": 0.03, "restaurante": 0.04, "suite": 0.025, "tienda": 0.03,
         "spa": 0.03, "club_nautico": 0.03, "yate": 0.05}


def _conjuntos_en_espejo(P):
    """Los conjuntos no se reflejan (los letreros saldrían al revés): sólo cambia su lugar. A los que no son simétricos
    se les corre el origen a lo largo de su frente, se les gira o se cambian por su pareja, para que no queden fuera
    del mueble."""
    corre = {"villa_bano_rincon": -1.04, "villa_fuego": -0.62, "villa_percheros": 0.30}
    pareja = {"villa_cojines_izq": "villa_cojines_der", "villa_cojines_der": "villa_cojines_izq", "buro_izq": "buro_der", "buro_der": "buro_izq"}
    for clase, a, b, datos in P._anclas:
        id_ = datos.get("id") if clase == "conjunto" else None
        if id_ in pareja:
            datos["id"] = pareja[id_]
        elif id_ == "villa_manta":
            b.co = a.co * 2 - b.co
        elif id_ in corre:
            f = (b.co - a.co).normalized(); d = f.copy(); d.x, d.y, d.z = f.y * corre[id_], -f.x * corre[id_], 0.0
            a.co += d; b.co += d


def _variante(nombre, espejo=False, cambia=None, decoracion=0):
    """Variante de la villa: en espejo y/o con otra paleta, para que 80 villas no se vean clonadas.
    (Las anclas se reflejan junto con la geometría.)"""
    def f():
        piezas = _decora(_villa(), decoracion)
        for P in piezas:
            P.nombre = nombre + "__" + P.nombre.split("__")[1]
            if espejo:
                P.espejo_x(); _conjuntos_en_espejo(P)
            if cambia:
                P.mats = [cambia.get(m, m) for m in P.mats]
        return piezas
    f.__name__ = nombre
    return f


MODELOS["villa_b"] = _variante("villa_b", espejo=True, decoracion=1, cambia={"tela_turquesa": "tela_coral", "flor_buganvilia": "flor_blanca", "zellige": "zellige_crudo", "marmol_verde": "marmol", "tapete": "tapete_fibra"})
MODELOS["villa_c"] = _variante("villa_c", decoracion=2, cambia={"estuco": "estuco_arena", "piedra_muro": "piedra_volcanica", "tela_turquesa": "tela_olivo", "laja": "laja_volcan", "zellige": "zellige_olivo", "marmol_verde": "piedra_oscura"})
BISEL["villa_b"] = BISEL["villa_c"] = BISEL["villa"]
