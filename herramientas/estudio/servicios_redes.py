# RLR · Isla La Encantada — Ricardo López Reyero
# La red de servicios de CADA edificio, escrita con las piezas de servicios.py: máquinas, líneas, patios cercados y rutas de servicio.
# Marco local del edificio (x derecha, y frente, z arriba). Los números salen del proyecto (docs/19-servicios-de-la-isla.md) y las alturas,
# de herramientas/estudio/arquitectura.py: si allá cambia una losa, aquí se cambia su renglón en LOSA.
#   python3 herramientas/estudio/servicios.py      → revisa que todo conecte y escribe data/servicios.json
from servicios import gira, MAQ, REDES, Red, red  # noqa: F401

_RLR = "Ricardo López Reyero"

# Altura de la losa terminada de cada azotea
LOSA = dict(villa=7.25, ala=13.80, horizonte=12.80, lobby=4.55, restaurante=8.95, suite=3.82, tienda=3.90, tienda_moda=20.05, spa=4.10, club_nautico=7.55, staff=9.85, pista=6.90)


# ── Módulos que se repiten ─────────────────────────────────────────────────────────────────────────────────────────────
def patio_clima(n=2, bomba=False, alto=1.75, baja=0.45):
    """Patio de condensadoras para azotea: n unidades en fila, su centro de carga y, si `bomba`, una bomba de calor con su termotanque. Los
    tubos corren por atrás, cada uno en su carril, y bajan por pases de losa sellados. Origen al centro, frente (la puerta) hacia +Y."""
    m = Red("modulo")
    w = n * 1.42 + 1.55 + (2.5 if bomba else 0)
    d, xr = 2.7, w / 2 - 0.10
    x0 = -w / 2 + 0.72
    m.cerco(0, 0, 0, w, d, alto, px=xr - 0.95)
    m.pon("cc", "centro_carga", xr - 0.06, 0.55, 0.42, 90, muro=True).pon("cj", "caja_paso", xr - 0.05, 0.55, 1.16, 90, muro=True)
    m.boca("acometida", xr - 0.05, 0.55, 0, "-z", "losa").linea("alimentador", "acometida", "cc.ent", sale=0.05, d=0.05, letra=False)
    m.linea("alimentador", "cc.sal", "cj.ent", sale=0.04, d=0.05, letra=False)
    for i in range(n):
        x = x0 + i * 1.42
        carril = -0.96 - (n - 1 - i) * 0.075
        m.pon(f"c{i}", "condensadora", x, -0.50, 0)
        m.boca(f"evap{i}", xr - 0.42, carril, 0, "-z", "losa")
        m.linea("refri", f"c{i}.refri", f"evap{i}", via=[(None, carril, None)], fin="yxz")
        m.linea("fuerza", f"cj.i{i}", f"c{i}.fuerza", via=[(None, carril, None)], fin="xzy", sale=0.08, letra=i == 0)
    if bomba:
        x = x0 + n * 1.42 + 0.10
        m.pon("bc", "bomba_calor", x, -0.50, 0).pon("tq", "tanque_caliente", x + 1.12, -0.50, 0, 0)
        m.linea("caliente", "bc.caliente", "tq.ret", fin="xzy", sale=0.07, entra=0.07, letra=False).linea("fria", "tq.ida", "bc.fria", sale=0.13, entra=0.12, fin="xzy", letra=False)
        m.boca("red_fria", x + 1.12 + 0.50, -0.50, 0, "-z", "losa").linea("fria", "red_fria", "tq.fria", sale=0.10, entra=0.06, letra=False, valvulas=[("maq_valvula_bola", 0.35)])
        m.boca("regaderas", x + 1.12, -1.02, 0, "-z", "losa").linea("caliente", "tq.sal", "regaderas", via=[(None, -1.02, None)], sale=0.06, valvulas=[("maq_valvula_bola", 0.55)])
        m.linea("fuerza", f"cj.i{n}", "bc.fuerza", via=[(None, -0.90, None)], fin="xzy", sale=0.08, letra=False)
    m.suelto("maq_bitacora", xr - 0.005, 0.12, 0.72, 90).suelto("maq_extintor", xr - 0.005, 1.08, -0.35, 90)
    m.ancho, m.fondo = w, d
    return m


def solar(R, x, y, z, nx, ny, paso_y=2.0):
    """Campo de paneles: ny hileras de nx, centradas en (x, y) sobre la losa z. Las hileras se dibujan en el edificio (se ven de lejos) y su
    cable sale de una boca «paneles» que declara cada red."""
    R.campos.append(dict(x=x, y=y, z=z, nx=nx, ny=ny, paso=paso_y))
    return R


def bajada(R, k, x, y, z, piso, muro=(0, 1)):
    """Coladera en la orilla de la losa y su bajada pluvial por la fachada, hasta el registro de abajo."""
    R.boca(f"col{k}", x, y, z, "+z", "coladera").boca(f"plu{k}", x, y, piso, "-z", "registro")
    R.linea("pluvial", f"col{k}", f"plu{k}", sale=0.05, muro=muro)
    return R


def extractor(R, k, x, y, z, plafon, cj=None):
    """Extractor de azotea sobre un baño: su ducto cruza la losa y llega a la rejilla del plafón."""
    R.pon(f"ex{k}", "extractor", x, y, z).boca(f"rej{k}", x, y, plafon, "-z", "rejilla")
    R.linea("extraccion", f"ex{k}.aire", f"rej{k}", sale=0.03, d=0.24, letra=False)
    R.boca(f"exl{k}", x + 0.52, y, z, "-z", "losa").linea("fuerza", f"exl{k}", f"ex{k}.fuerza", sale=0.12, entra=0.05, letra=False)
    return R


# ── Villas ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
def _villa(R):
    """Patio de servicio tras celosía, contra el muro de laja del costado izquierdo, y azotea verde con sol, agua caliente y tragaluz."""
    P, T, W = 0.45, LOSA["villa"], -9.80                                             # podio, azotea y paño del muro de laja
    R.zona("patio", -11.2, -4.6, P, "Patio de servicio de la villa")
    R.cerco(-11.36, -4.52, P, 3.10, 7.96, 2.35, puerta="frente", px=0.90)
    R.camino((-9.5, 2.9, P), (-9.6, 0.82, P), (-10.35, 0.82, P), (-10.46, -0.1, P),         # por la terraza, entre el asador y la esquina de la sala
              (-10.46, -1.4, P), (-11.2, -4.6, P), (-11.2, -6.8, P))
    R.piso(-13, -9.8, -9.5, 3, P).piso(-10.9, 10.9, -9, 2.6, 3.89).piso(-10.6, 3.2, -8.8, 0.4, T).techo(-13, -9.8, -8.5, -0.55, 3.10).muro(1, 0)
    # la fila de afuera, de la terraza hacia atrás
    R.pon("dos", "dosificador", -12.60, -1.10, P, -90).pon("bom", "bomba_alberca", -12.45, -2.12, P, -90).pon("fil", "filtro_arena", -12.40, -3.08, P, -90)
    R.pon("hid", "hidroneumatico", -12.48, -4.12, P, -90).pon("bc", "bomba_calor", -12.30, -5.30, P, -90).pon("tq", "tanque_caliente", -12.40, -6.40, P, -90)
    R.pon("c1", "condensadora", -12.42, -8.12, P).pon("c2", "condensadora", -11.18, -8.12, P)
    # el muro: luz, sol y bitácora
    R.pon("cc", "centro_carga", W - 0.065, -2.30, 1.42, 90, muro=True).pon("cj", "caja_paso", W - 0.055, -2.30, 2.22, 90, muro=True)
    R.pon("inv", "inversor", W - 0.10, -3.40, 1.50, 90, muro=True).pon("bat", "bateria", W - 0.10, -4.45, P, 90)
    R.suelto("maq_medidor", W - 0.05, -1.80, 1.62, 90).suelto("maq_bitacora", W - 0.005, -2.80, 1.45, 90).suelto("maq_extintor", W - 0.005, -1.32, P, 90)
    R.suelto("maq_planos", W - 0.005, -5.45, 1.82, 90).suelto("maq_casco", W - 0.005, -6.22, 1.82, 90).suelto("maq_escalera_tijera", -10.30, -5.95, P, 90, 0.9).suelto("maq_luminaria", W - 0.005, -4.45, 2.55, 90)
    # agua: de la red de la isla al hidroneumático; de ahí sube al sol, baja tibia al tanque y sale caliente a los baños
    Z = 2.46                                                                         # altura de la charola de tubos, sobre las máquinas
    R.boca("red_agua", -11.75, -3.45, P, "-z", "registro").linea("fria", "red_agua", "hid.ent", fin="xyz", sale=0.20, valvulas=[("maq_valvula_bola", 0.55)])
    R.zona("azotea", -4.0, -4.3, T, "Azotea de la villa")
    R.pon("s1", "colector_solar", -2.45, -1.75, T).pon("s2", "colector_solar", 0.30, -1.75, T)
    R.zona("patio", -11.2, -4.6, P)
    A, Bj, C = -7.00, -7.14, -7.28                                                   # carriles de los tubos que suben por el muro
    X = W - 0.09
    R.linea("fria", "hid.sal", "s1.fria", via=[(None, None, Z), (-12.74, None, None), (None, A, None), (X, None, None), (None, None, T + 0.12), (None, -1.25, None)], fin="xyz", ini="xyz", valvulas=[("maq_valvula_bola", 0.03)])
    R.linea("caliente", "s1.caliente", "s2.fria", sale=0.18, fin="xyz", ini="xyz", letra=False)
    R.linea("caliente", "s2.caliente", "tq.fria", via=[(None, -2.95, None), (None, None, T + 0.12), (X - 0.22, None, None), (None, Bj, None), (None, None, Z), (-12.40, None, None)], fin="xyz", ini="xyz", sale=0.16)
    R.linea("caliente", "bc.caliente", "tq.ret", via=[(-12.54, None, None), (None, None, P + 1.22)], ini="xz", sale=0.09, entra=0.08, fin="xyz", letra=False).linea("fria", "tq.ida", "bc.fria", sale=0.09, entra=0.09, fin="zxy", letra=False)
    R.boca("bano_caliente", W, C, 4.42, "+x", "muro").linea("caliente", "tq.sal", "bano_caliente", via=[(None, None, Z + 0.09), (None, C, None), (X, None, None)], fin="xyz", ini="xyz", entra=0.09)
    R.te("te_bano", "hid.sal", "s1.fria", x=X, y=A, z=4.42).boca("bano_fria", W, A, 4.42, "+x", "muro").linea("fria", "te_bano", "bano_fria", sale=0, entra=0.05, letra=False)
    # alberca: succión, trampa de pelo, arena, sal, dosis y de regreso
    R.boca("alb_suc", -11.62, -1.62, P, "-z", "registro").linea("alberca_suc", "alb_suc", "bom.suc", sale=0.19, entra=0.08, fin="xyz", letra=False, valvulas=[("maq_valvula_bola", 0.72)])
    R.linea("alberca_ret", "bom.des", "fil.ent", via=[(None, None, 1.46)], ini="zxy", fin="xyz", entra=0.09, letra=False)
    R.pon("sal", "clorador", -11.80, -3.54, 1.13, 0, muro=True)
    R.linea("alberca_ret", "fil.sal", "sal.ent", fin="yxz", sale=0.07, entra=0.12, letra=False)
    R.boca("alb_ret", -11.32, -2.62, P, "-z", "registro").linea("alberca_ret", "sal.sal", "alb_ret", fin="xyz", sale=0.08, entra=0.30)
    R.te("te_dosis", "sal.sal", "alb_ret", y=-2.62, z=P + 0.30).linea("dosis", "dos.sal", "te_dosis", via=[(-12.18, None, None), (None, None, P + 0.05), (-11.32, None, None), (None, -2.50, None), (None, None, P + 0.30)], ini="xyz", fin="xyz", entra=0, letra=False)
    # clima: una condensadora por piso; el tubo entra al plafón
    R.boca("plafon_sala", W, -7.58, 3.475, "+x", "muro").linea("refri", "c2.refri", "plafon_sala", via=[(X - 0.03, None, None), (None, -7.58, None)], ini="xyz", fin="xyz", entra=0.09)
    R.boca("plafon_recamara", W, -7.42, 6.88, "+x", "muro").linea("refri", "c1.refri", "plafon_recamara", via=[(None, -8.40, None), (None, None, P + 0.06), (X - 0.03, None, None), (None, -7.42, None)], ini="xyz", fin="xyz", entra=0.09, sale=0.07)
    # electricidad: acometida, centro de carga, caja de paso y un tubo por máquina
    R.boca("red_luz", W - 0.055, -2.30, P, "-z", "registro").linea("alimentador", "red_luz", "cc.ent", sale=0.10, d=0.05)
    R.linea("alimentador", "cc.sal", "cj.ent", sale=0.05, d=0.05, letra=False)
    R.linea("fuerza", "cj.d0", "bom.fuerza", via=[(None, -2.02, 2.80), (-12.45, None, None)], ini="yzx", fin="xyz", letra=False)
    R.linea("fuerza", "cj.i0", "hid.fuerza", via=[(None, -2.56, 2.74), (-12.40, None, None)], ini="yzx", fin="yxz", letra=False)
    R.linea("fuerza", "cj.i1", "bc.fuerza", via=[(None, -2.62, 2.86), (-12.14, None, None)], ini="yzx", fin="yzx", letra=False)
    R.linea("fuerza", "cj.i2", "c1.fuerza", via=[(None, -2.68, 2.92), (-11.78, None, None)], ini="yzx", fin="yzx", sale=0.10, entra=0.10, letra=False)
    R.linea("fuerza", "cj.i3", "c2.fuerza", via=[(None, -2.74, 2.98), (-10.56, None, None)], ini="yzx", fin="yzx", letra=False)
    R.linea("fuerza", "inv.ca", "cj.i4", via=[(None, None, 1.38), (None, -2.96, None)], ini="zyx", fin="zxy", sale=0.06, letra=False)
    R.boca("sol", -3.45, -6.45, T, "+z", "paneles")
    R.linea("solar", "sol", "inv.cc", via=[(None, None, T + 0.06), (X, None, None), (None, -6.70, None), (None, None, 1.72), (None, -3.80, None), (None, None, 1.38), (None, -3.53, None)], ini="xyz", fin="xyz", sale=-0.06, entra=0.06)
    R.te("te_bat", "sol", "inv.cc", y=-4.45, z=1.72).linea("solar", "te_bat", "bat.cc", sale=0, entra=0.05, letra=False)
    # azotea: paneles, tragaluz y extractor del baño, lluvia
    R.zona("azotea", -4.0, -4.3, T)
    solar(R, -0.35, -5.60, T, 5, 2, 2.15)
    R.suelto("maq_domo_tragaluz", -7.55, -4.60, T).suelto("maq_difusor_sol", -7.55, -4.60, 6.775)
    extractor(R, 1, -6.60, -7.70, T, 6.81)
    R.boca("col1", -10.20, -7.84, T, "+z", "coladera").boca("plu1", -9.90, -7.84, P, "-z", "registro")
    R.linea("pluvial", "col1", "plu1", via=[(None, None, 6.86), (-9.90, None, None)], ini="zxy", fin="xyz", sale=0.05)
    for x, y in ((-10.2, -0.2), (-10.2, -4.4), (-10.2, -8.4), (-3.6, -8.4), (2.8, -8.4), (2.8, -0.2), (-3.6, -0.2)):
        R.suelto("maq_poste_vida", x, y, T)
    R.escalera = dict(x=3.24, y=-7.55, z=3.90, rz=-90, alto=T - 3.90)
    R.suelto("maq_escalera_marina", 3.22, -7.55, 3.90, -90)


red("villa", espejo="villa_b")(_villa)
red("villa_c")(_villa)


# ── Ala de hotel ───────────────────────────────────────────────────────────────────────────────────────────────────────
@red("ala")
def _ala(R):
    """Atrás de la palapa de la azotea, tras celosía y bajo una pérgola de paneles: aire fresco, agua caliente y extracción de cuarenta cuartos.
    El agua helada llega del patio de servicio por una columna de instalaciones en la fachada de atrás y deja un ramal en cada piso."""
    T, P, y0, ys = LOSA["ala"], 0.5, -8.38, -9.36
    R.piso(-26.2, 26.2, -9.8, 6.6, T)
    R.zona("azotea", -1.2, y0, T, "Patio de máquinas del ala")
    R.cerco(-1.2, y0, T, 19.6, 2.55, 2.10, puerta="der", px=0.55)
    R.camino((26.7, -8.1, T), (23.5, -8.1, T), (12.0, -8.0, T), (8.9, -7.83, T), (7.9, -7.75, T), (0.0, -7.75, T), (-9.0, -7.75, T))
    R.pon("ma", "manejadora", -8.10, -8.95, T).pon("t1", "tanque_caliente", -3.55, -9.05, T).pon("t2", "tanque_caliente", -2.45, -9.05, T)
    R.pon("b1", "bomba_calor", -1.10, -9.20, T).pon("b2", "bomba_calor", 0.35, -9.20, T)
    R.pon("cc", "centro_carga", 1.65, -9.52, T + 0.75, 0, muro=True).pon("cj", "caja_paso", 1.65, -9.52, T + 1.50, 0, muro=True)
    R.pon("e1", "extractor", 3.35, -9.05, T).pon("e2", "extractor", 4.75, -9.05, T)
    R.pon("gi", "gabinete_incendio", 6.30, -9.47, T + 0.80, 0, muro=True)
    # columna de instalaciones: del registro de la calle a la azotea, con un ramal por piso
    R.zona("fachada", -5.3, -9.2, P, "Columna de instalaciones del ala").muro(0, 1)
    for k, x, q, b in (("ida", -5.98, "helada", "ida"), ("ret", -5.70, "helada_ret", "ret")):
        R.boca("calle_" + k, x, ys, P, "-z", "registro")
        R.linea(q, "calle_" + k, "ma." + b, via=[(None, None, T + (0.62 if b == "ret" else 0.34)), (None, -8.05 if b == "ida" else -7.95, None)], ini="zyx", fin="xzy", sale=0.15, entra=0.14, valvulas=[("maq_valvula_mariposa", 0.90)])
        for i in range(4):
            z = P + 3.3 * i + 2.86 + (0.0 if b == "ida" else -0.16)
            R.te(f"te_{k}{i}", "calle_" + k, "ma." + b, z=z).boca(f"piso_{k}{i}", x, -7.0, z, "+y", "muro")
            R.linea(q, f"te_{k}{i}", f"piso_{k}{i}", sale=0, entra=0.12, d=0.07, letra=i == 1)
    R.boca("calle_fria", -5.44, ys, P, "-z", "registro").linea("fria", "calle_fria", "t1.fria", via=[(None, None, T + 0.10), (None, -8.55, None), (-3.00, None, None)], ini="zyx", fin="zyx", sale=0.15, entra=0.10, d=0.06, valvulas=[("maq_valvula_bola", 0.93)])
    R.te("te_t2", "calle_fria", "t1.fria", x=-3.40, y=-8.55).linea("fria", "te_t2", "t2.fria", via=[(None, -8.42, None), (-1.90, None, None)], ini="yx", fin="zyx", sale=0, entra=0.10, d=0.06, letra=False)
    R.boca("cuartos", -5.22, ys, P + 0.20, "-z", "registro")
    R.linea("caliente", "t1.sal", "cuartos", via=[(None, None, T + 2.0), (None, ys, None)], ini="zyx", fin="xyz", sale=0.10, entra=0.10, valvulas=[("maq_valvula_bola", 0.08)])
    R.te("te_sal2", "t1.sal", "cuartos", y=-9.20).linea("caliente", "t2.sal", "te_sal2", via=[(None, None, T + 2.0), (None, -9.20, None)], ini="zyx", fin="xyz", sale=0.10, entra=0, letra=False)
    for i in range(4):
        z = P + 3.3 * i + 2.56
        R.te(f"te_cal{i}", "t1.sal", "cuartos", z=z).boca(f"piso_cal{i}", -5.22, -7.0, z, "+y", "muro").linea("caliente", f"te_cal{i}", f"piso_cal{i}", sale=0, entra=0.12, d=0.045, letra=False)
    R.boca("calle_luz", -5.00, ys, P, "-z", "registro").linea("alimentador", "calle_luz", "cc.ent", via=[(None, None, T + 0.22), (None, -9.56, None), (1.65, None, None)], ini="zyx", fin="xyz", sale=0.15, entra=0.10)
    # azotea
    R.zona("azotea", -1.2, y0, T)
    R.linea("alimentador", "cc.sal", "cj.ent", sale=0.05, d=0.05, letra=False)
    for k, t in (("1", 0), ("2", 1)):                                          # cada bomba de calor carga su tanque, por atrás
        x = -3.55 + 1.10 * t; za, zb = T + 1.35 + 0.12 * t, T + 0.52 + 0.12 * t
        R.linea("caliente", f"b{k}.caliente", f"t{k}.ret", via=[(None, -9.44 - 0.06 * t, None), (None, None, T + 1.22), (x - 0.43, None, None)], ini="yzx", fin="yzx", sale=0.09, entra=0.10, letra=k == "1")
        R.linea("caliente_ret", f"t{k}.ida", f"b{k}.fria", via=[(None, -8.50 + 0.07 * t, None), (-0.52 + 1.45 * t, None, None)], ini="yx", fin="zyx", sale=0.10, entra=0.10, letra=False)
    R.boca("aire_abajo", -10.05, -8.95, T, "-z", "losa").linea("aire", "ma.aire", "aire_abajo", sale=0.34, entra=0.20, fin="xyz", w=0.62, h=0.50)
    R.boca("aire_fresco", -6.35, -8.95, T + 1.55, "+z", "rejilla").linea("aire", "ma.toma", "aire_fresco", sale=0.20, entra=0.18, fin="xyz", w=0.60, h=0.50, letra=False)
    R.boca("cond_ma", -7.80, -7.42, T, "-z", "coladera").linea("condensado", "ma.condensado", "cond_ma", via=[(None, -7.42, None)], ini="yxz", fin="xyz", sale=0.08, entra=0.03)
    for k in (1, 2):
        R.boca(f"ducto_banos{k}", 3.35 + 1.4 * (k - 1), -9.05, T - 3.0, "-z", "rejilla").linea("extraccion", f"e{k}.aire", f"ducto_banos{k}", sale=0.03, d=0.34, letra=False)
    R.linea("fuerza", "cj.i0", "b2.fuerza", via=[(None, -9.44, None)], ini="yxz", fin="xzy", letra=False).linea("fuerza", "cj.i1", "b1.fuerza", via=[(None, -9.50, None)], ini="yxz", fin="xzy", letra=False)
    R.linea("fuerza", "cj.i2", "ma.fuerza", via=[(None, None, T + 1.92), (None, -8.20, None)], ini="zyx", fin="xzy", sale=0.08)
    R.linea("fuerza", "cj.d0", "e1.fuerza", via=[(None, None, T + 1.45), (3.95, None, None)], ini="zyx", fin="zyx", letra=False).linea("fuerza", "cj.d1", "e2.fuerza", via=[(5.35, None, None)], ini="xyz", fin="zyx", letra=False)
    R.boca("calle_incendio", 6.06, ys, P, "-z", "registro").linea("incendio", "calle_incendio", "gi.ent", sale=0.15, entra=0.08, fin="yxz", d=0.09, via=[(None, None, T + 0.40)], ini="z", valvulas=[("maq_valvula_compuerta", 0.02)])
    R.suelto("maq_bitacora", 2.10, -9.60, T + 1.0).suelto("maq_extintor", 2.62, -9.60, T).suelto("maq_medidor", 1.18, -9.56, T + 0.95).suelto("maq_planos", 7.55, -9.60, T + 1.15).suelto("maq_escalera_tijera", 7.7, -8.95, T, 90).suelto("maq_letrero_servicio", 8.602, -8.85, T + 1.45, -90)
    solar(R, -1.2, y0, T + 2.60, 17, 1)
    R.boca("sol", 1.35, -9.50, T + 2.62, "+z", "paneles").linea("solar", "sol", "cj.i4", via=[(None, -9.50, None)], sale=0.05, fin="zyx", letra=False)
    for k, x in enumerate((-24.4, 24.4)):
        bajada(R, k, x, -9.55, T, P)
    R.piso(25.0, 28.6, -9.4, -1.3, 16.65).pon("an", "antena", 27.2, -5.2, 16.65).boca("an_abajo", 27.2, -5.2, 13.9, "-z", "losa").linea("datos", "an.ent", "an_abajo", sale=0.03, letra=False)
    R.suelto("maq_estacion_clima", -27.2, -5.2, 16.65).suelto("maq_pararrayos", 27.9, -8.6, 16.65)


# ── Edificios de una o dos losas: un patio de clima, sus extractores, sus bajadas y su campo de sol ─────────────────────────────
def llega(R, T, desde=None, atajo=None, gemela=False):
    """Por dónde se camina: de la escalera marina (o del jardín, si el patio está en el piso) a la puerta de cada patio, y adentro."""
    for p in [q for q in R.puertas if abs(q["z"] - T) < 0.1]:
        ux, uy = gira(0, 1, p["rz"]); fuera = (p["x"] + ux * 0.95, p["y"] + uy * 0.95)
        pts = [(*p["dentro"][:2], T), (p["x"], p["y"], T), (*fuera, T)]
        if desde and p["x"] * desde[0] < 0 and gemela: desde = (-desde[0], desde[1])
        if desde and atajo and abs(p["x"] - desde[0]) > 20:                            # rodea lo que haya en medio por el renglón y = atajo
            pts += [(fuera[0], atajo, T), (desde[0] - 0.9, atajo, T), (desde[0] - 0.9, desde[1], T)]
        elif desde:
            bx = desde[0] + (0.9 if desde[0] < 0 else -0.9) if abs(desde[0]) > abs(fuera[0]) else desde[0]
            pts += [(bx, fuera[1], T), (bx, desde[1], T)] if abs(bx - fuera[0]) > 0.3 else [(fuera[0], desde[1], T)]
        else: pts.append((fuera[0] + ux * 1.2, fuera[1] + uy * 1.2, T))
        R.camino(*reversed(pts))


def _losa(modelo, piso, patios, exs=(), cols=(), campos=(), esc=None, antena=None, caminos=()):
    """Declara la red de un edificio sencillo. patios = [(x, y, rz, n, bomba, z o None)], exs = [(x, y, plafón)], cols = [(x, y)]."""
    @red(modelo)
    def f(R):
        T = LOSA.get(modelo, 0.0)
        R.piso(-200, 200, -60, 60, T if patios[0][5] is None else patios[0][5])
        for i, (x, y, rz, n, bomba, z) in enumerate(patios):
            m = patio_clima(n, bomba, alto=1.75 if z is None else 1.95)
            R.zona(f"clima{i}" if len(patios) > 1 else "clima", x, y, T if z is None else z, "Patio de clima")
            R.mete(m, x, y, T if z is None else z, rz, f"p{i}.")
        if exs or cols or antena or campos:
            R.zona("azotea", 0, 0, T, "Azotea")
        for i, (x, y, pl) in enumerate(exs): extractor(R, i, x, y, T, pl)
        for i, (x, y) in enumerate(cols): bajada(R, i, x, y, T, piso)
        for i, (x, y, nx, ny, *p) in enumerate(campos): solar(R, x, y, T, nx, ny, *p)
        for i, (x, y, *_) in enumerate(campos):
            R.boca(f"sol{i}", x, y - 0.4, T, "+z", "paneles").boca(f"sol_abajo{i}", patios[0][0] + 0.0, patios[0][1] + (1.60 if y > patios[0][1] else -1.60), T, "-z", "losa")
            R.linea("solar", f"sol{i}", f"sol_abajo{i}", via=[(None, None, T + 0.06)], fin="yxz", sale=-0.03, entra=0.02, letra=False)
        if antena:
            R.pon("an", "antena", antena[0], antena[1], T).boca("an_abajo", antena[0], antena[1], T - 0.25, "-z", "losa").linea("datos", "an.ent", "an_abajo", sale=0.03, letra=False)
        if esc:
            x, y, rz, z0 = esc
            R.escalera = dict(x=x, y=y, z=z0, rz=rz, alto=T - z0)
            R.suelto("maq_escalera_marina", x, y, T - 3.30, rz)
            if len(patios) > 1: R.suelto("maq_escalera_marina", -x, y, T - 3.30, -rz)      # una por ala: no se cruza de una a otra
        llega(R, T if patios[0][5] is None else patios[0][5], esc[:2] if esc else None, gemela=len(patios) > 1)
        for c in caminos: R.camino(*c)
    return f


_losa("suite", 0.45, [(-4.30, -4.30, 0, 1, True, None)], exs=[(1.6, -4.6, 3.38)], cols=[(7.35, -5.95)], campos=[(2.2, 1.4, 6, 2)], esc=(-7.62, -2.0, 90, 0.45))
_losa("tienda", 0.5, [(3.55, -3.30, 0, 2, False, None)], exs=[(-4.6, -3.4, 3.40)], cols=[(-6.95, -4.75)], campos=[(-2.2, 1.2, 5, 2)], esc=(-7.22, -1.5, 90, 0.5))
_losa("club_nautico", 0.5, [(8.6, -7.6, 0, 3, True, None)], exs=[(-9.6, -7.4, 7.06), (-7.8, -7.4, 7.06)], cols=[(-13.2, -9.25)], campos=[(-5.2, -1.9, 9, 3)], esc=(-13.5, -6.2, 90, 0.5), antena=(12.6, -5.2))
_losa("lobby", 0.6, [(-25.2, -11.0, 0, 4, False, None), (25.2, -11.0, 0, 4, True, None)], exs=[(-29.6, -8.0, 4.0), (29.6, -8.0, 4.0)], cols=[(-31.9, -12.7), (31.9, -12.7)], campos=[(-25.2, -1.2, 8, 3), (25.2, -1.2, 8, 3)], esc=(-32.2, -10.6, 90, 0.6))
_losa("spa", 0.5, [(-13.8, -9.9, 0, 3, True, None), (13.8, -9.9, 0, 3, True, None)], exs=[(-9.0, -6.4, 3.60), (9.0, -6.4, 3.60)], cols=[(-20.7, -11.7), (20.7, -11.7)], campos=[(-13.8, 6.2, 9, 2), (13.8, 6.2, 9, 2)], esc=(-21.0, -9.0, 90, 0.5))
_losa("staff", 0.0, [(-6.8, -4.6, 0, 4, True, None)], exs=[(4.4, -4.4, 9.35), (6.2, -4.4, 9.35), (8.0, -4.4, 9.35)], cols=[(-15.3, -6.35), (15.3, -6.35)], campos=[(8.6, 1.15, 9, 3)], esc=(15.6, -4.6, -90, 0.0), antena=(13.6, -5.4))
_losa("pista", 0.3, [(-104.5, 32.5, 0, 5, False, None)], exs=[(-90.0, 33.0, 6.40), (-92.0, 33.0, 6.40)], cols=[(-128.2, 30.0), (-128.2, -30.0)], campos=[(-104.5, 14.0, 14, 5), (-104.5, -12.0, 14, 5)], esc=(-104.5, 37.0, 0, 0.3))
# estas dos tienen techo de palma: sus máquinas van en el piso, atrás, tras celosía baja
_losa("cabina_spa", 0.0, [(0.0, -5.55, 180, 1, False, 0.35)])
_losa("club_playa", 0.0, [(0.0, -11.6, 180, 2, True, 0.35)])


@red("tienda_moda")
def _tienda_moda(R):
    """Casa Marea: dos patios de clima gemelos a los lados de la cúpula y sol delante de ellos. Se sube por la escotilla del último piso; las bajadas van por dentro."""
    T = LOSA["tienda_moda"]
    R.piso(-10.0, 10.0, -7.5, 7.5, T)
    R.zona("azotea", 0, -2, T, "Azotea de Casa Marea")
    for i, l in enumerate((-1, 1)):
        R.zona(f"clima{i}", l * 6.9, -5.4, T, "Patio de clima de Casa Marea").mete(patio_clima(2), l * 6.9, -5.4, T, 0, f"p{i}.")
        R.zona("azotea", 0, -2, T, "Azotea de Casa Marea")
        solar(R, l * 7.0, -1.6, T, 4, 1)
        R.boca(f"sol{i}", l * 7.0, -2.0, T, "+z", "paneles").boca(f"sol_abajo{i}", l * 7.0, -3.8, T, "-z", "losa").linea("solar", f"sol{i}", f"sol_abajo{i}", via=[(None, None, T + 0.06)], fin="yxz", sale=-0.03, entra=0.02, letra=False)
    (a, b) = [p for p in R.puertas]; q = lambda p: [(4.05, -3.1, T), (p["x"], -3.1, T), (p["x"], p["y"], T), (*p["dentro"][:2], T)]
    d, z = (a, b) if a["x"] > b["x"] else (b, a)
    R.camino(*q(d)); R.camino((4.05, -1.35, T), (4.05, 0.2, T), (-4.1, 0.2, T), (-4.1, -3.1, T), *q(z)[1:])


@red("horizonte")
def _horizonte(R):
    """Villa Horizonte: dos patios de clima al fondo de la losa alta, simétricos, y un campo de sol entre jardineras."""
    T = LOSA["horizonte"]
    R.piso(-13.5, 13.5, -21.5, -2.5, T)
    for i, s in enumerate((-1, 1)):
        R.zona(f"clima{i}", s * 8.4, -20.0, T, "Patio de clima de Villa Horizonte").mete(patio_clima(4, True, 1.85), s * 8.4, -20.0, T, 0, f"p{i}.")
    R.zona("azotea", 0, -12, T, "Azotea de Villa Horizonte")
    solar(R, 0, -13.2, T, 14, 3, 1.9)
    R.boca("sol", 0.0, -15.2, T, "+z", "paneles").boca("sol_abajo", 0.0, -20.4, T, "-z", "losa").linea("solar", "sol", "sol_abajo", via=[(None, None, T + 0.06)], fin="yxz", sale=-0.03, entra=0.02)
    for i, x in enumerate((-13.2, 13.2)): bajada(R, i, x, -21.2, T, 0.6)
    for i, x in enumerate((-3.0, 3.0)): extractor(R, i, x, -19.6, T, 12.26)
    R.escalera = dict(x=13.52, y=-12.0, z=8.70, rz=-90, alto=T - 8.70); R.suelto("maq_escalera_marina", 13.50, -12.0, T - 3.30, -90)
    R.suelto("maq_pararrayos", 0, -21.0, T)
    llega(R, T, (13.52, -12.0))


@red("restaurante")
def _restaurante(R):
    """La azotea que más trabaja: clima, campanas de la cocina, cámaras frías y aire de repuesto, todo sobre la cocina y tras una celosía."""
    T, P = LOSA["restaurante"], 2.4
    R.piso(-28, 28, -22.5, 4.5, T)
    R.zona("clima", -14.5, -19.9, T, "Patio de clima del restaurante").mete(patio_clima(5, True, 1.9), -14.5, -19.9, T, 0, "p0.")
    R.zona("cocina", 10.6, -19.4, T, "Azotea de la cocina")
    R.cerco(10.6, -19.4, T, 14.8, 4.6, 2.0, px=4.6)
    R.pon("cc", "centro_carga", 17.86, -18.35, T + 0.42, 90, muro=True).pon("cj", "caja_paso", 17.87, -18.35, T + 1.16, 90, muro=True)
    R.boca("acom", 17.87, -18.35, T, "-z", "losa").linea("alimentador", "acom", "cc.ent", sale=0.05, letra=False, d=0.05).linea("alimentador", "cc.sal", "cj.ent", sale=0.05, letra=False, d=0.05)
    for i, x in enumerate((7.6, 10.6)):
        R.pon(f"ca{i}", "extractor_cocina", x, -20.2, T).boca(f"campana{i}", x, -20.2, T - 1.35, "-z", "rejilla").linea("extraccion", f"ca{i}.aire", f"campana{i}", sale=0.05, d=0.46, letra=False)
        R.linea("fuerza", f"cj.i{i}", f"ca{i}.fuerza", via=[(None, None, T + 1.72 - 0.06 * i), (None, -19.40 + 0.08 * i, None), (x + 0.75, None, None)], ini="zyx", fin="zyx", letra=i == 0)
    for i, x in enumerate((13.4, 15.5)):
        R.pon(f"uf{i}", "unidad_frio", x, -20.7, T).boca(f"camara{i}", x + 0.95, -21.35, T, "-z", "losa")
        R.linea("refri", f"uf{i}.refri", f"camara{i}", via=[(None, -21.35, None)], ini="yxz", fin="xyz", sale=0.12, letra=False)
        R.linea("fuerza", f"cj.i{i + 2}", f"uf{i}.fuerza", via=[(None, None, T + 1.60 - 0.06 * i), (None, -19.50 - 0.08 * i, None), (x + 0.70, None, None)], ini="zyx", fin="zyx", letra=False)
    R.pon("ma", "manejadora", 5.4, -18.15, T, 180).boca("aire_cocina", 8.0, -18.15, T, "-z", "losa").linea("aire", "ma.aire", "aire_cocina", sale=0.45, entra=0.25, w=0.62, h=0.50)
    R.boca("aire_toma", 3.72, -18.15, T + 1.55, "+z", "rejilla").linea("aire", "ma.toma", "aire_toma", sale=0.18, entra=0.2, w=0.60, h=0.50, letra=False)
    R.boca("serp_ida", 5.05, -19.75, T, "-z", "losa").linea("helada", "ma.ida", "serp_ida", sale=0.12, fin="xyz", via=[(None, -19.75, None)], ini="y", d=0.07, letra=False)
    R.boca("serp_ret", 4.80, -20.00, T, "-z", "losa").linea("helada_ret", "ma.ret", "serp_ret", sale=0.12, fin="xyz", via=[(None, -20.00, None)], ini="y", d=0.07, letra=False)
    R.boca("cond", 5.35, -19.20, T, "-z", "coladera").linea("condensado", "ma.condensado", "cond", sale=0.08, entra=0.03, letra=False)
    R.linea("fuerza", "cj.i4", "ma.fuerza", via=[(None, None, T + 1.84), (None, -19.24, None)], ini="zyx", fin="xzy", letra=False)
    R.suelto("maq_bitacora", 17.93, -18.80, T + 0.72, 90).suelto("maq_extintor", 17.93, -17.75, T - 0.35, 90).suelto("maq_cubeta", 12.0, -21.3, T).suelto("maq_letrero_servicio", 14.35, -17.097, T + 1.35, 0)
    R.zona("azotea", 0, -9, T, "Azotea del restaurante")
    solar(R, 0, -8.4, T, 22, 4, 2.3)
    R.boca("sol", 0, -12.6, T, "+z", "paneles").boca("sol_abajo", 0.0, -19.0, T, "-z", "losa").linea("solar", "sol", "sol_abajo", via=[(None, None, T + 0.06)], fin="yxz", sale=-0.03, entra=0.02)
    for i, x in enumerate((-27.7, 27.7)): bajada(R, i, x, -22.2, T, P)
    R.escalera = dict(x=27.98, y=-14.0, z=P, rz=-90, alto=T - P); R.suelto("maq_escalera_marina", 27.98, -14.0, T - 3.30, -90); R.suelto("maq_escalera_marina", 27.98, -14.0, P, -90)
    llega(R, T, (27.98, -14.0), atajo=-14.0)
    # — la grasa se queda aquí: tarja → trampa → drenaje —
    R.piso(24.3, 28.0, -20.0, -2.0, P)
    R.zona("traspatio", 24.95, -15.0, P, "Traspatio de la cocina")
    R.pon("tg", "trampa_grasa", 24.95, -15.0, P, 90).boca("tarja", 24.3, -16.6, P + 0.52, "-x", "muro").boca("dren_cocina", 24.95, -13.5, P, "-z", "registro")
    R.linea("drenaje", "tarja", "tg.ent", sale=0.05, entra=0.15, fin="xyz").linea("drenaje", "tg.sal", "dren_cocina", sale=0.15, entra=0.05, fin="yxz", letra=False)


@red("alberca")
def _alberca(R):
    """Cuarto de bombas de la alberca grande, medio hundido y con jardín en el techo."""
    P = CUARTO_ALBERCA["z"]; x0, y0 = CUARTO_ALBERCA["x"], CUARTO_ALBERCA["y"]
    R.piso(x0 - 5, x0 + 5, y0 - 3, y0 + 3, P)
    R.zona("bombas", x0, y0, P, "Cuarto de bombas de la alberca")
    R.nave(x0 - 5, x0 + 5, y0 - 2.9, y0 + 2.6, P, 2.9, x0 + 3.0, nombre="Cuarto de bombas de la alberca")
    R.camino((x0 + 3.0, y0 + 4.6, P), (x0 + 3.0, y0 + 2.6, P), (x0 + 3.0, y0 + 0.4, P), (x0 - 2.6, y0 + 0.4, P))
    for i in range(3):
        x = x0 - 3.3 + i * 1.75
        R.pon(f"b{i}", "bomba_alberca", x, y0 - 0.75, P, 90).pon(f"f{i}", "filtro_arena", x + 0.62, y0 - 1.75, P)
        R.boca(f"suc{i}", x + 0.0, y0 - 1.62, P, "-z", "registro").linea("alberca_suc", f"suc{i}", f"b{i}.suc", sale=0.19, entra=0.10, fin="xyz", letra=False)
        R.linea("alberca_ret", f"b{i}.des", f"f{i}.ent", via=[(None, None, P + 1.05), (x + 0.16, None, None)], ini="zxy", fin="yzx", entra=0.10, letra=False)
    R.boca("retorno", x0 + 3.55, y0 - 2.35, P, "-z", "registro")
    R.linea("alberca_ret", "f0.sal", "retorno", via=[(None, -2.35 + y0, None), (None, None, P + 1.65)], ini="yzx", fin="xyz", sale=0.06, d=0.11)
    for i in (1, 2):
        xi = x0 - 3.3 + i * 1.75 + 0.62 + 0.41
        R.te(f"te_ret{i}", "f0.sal", "retorno", x=xi).linea("alberca_ret", f"f{i}.sal", f"te_ret{i}", via=[(None, y0 - 2.35, None)], ini="y", fin="zxy", sale=0.06, entra=0, letra=False)
    R.pon("dos", "dosificador", x0 + 2.3, y0 - 2.15, P).te("te_dos", "f0.sal", "retorno", x=x0 + 2.3).linea("dosis", "dos.sal", "te_dos", sale=0.1, entra=0, fin="xyz", letra=False)
    R.pon("cc", "centro_carga", x0 - 1.2, y0 + 2.42, P + 1.0, 180, muro=True).pon("cj", "caja_paso", x0 - 1.2, y0 + 2.43, P + 1.78, 180, muro=True)
    R.boca("luz", x0 - 1.2, y0 + 2.43, P, "-z", "registro").linea("alimentador", "luz", "cc.ent", sale=0.1, entra=0.08, d=0.05).linea("alimentador", "cc.sal", "cj.ent", sale=0.05, d=0.05, letra=False)
    for i in range(3):
        R.linea("fuerza", f"cj.{'did'[i]}{i}", f"b{i}.fuerza", via=[(None, None, P + 2.44 + 0.05 * i)], ini="z", fin="xyz", sale=0.08, letra=i == 0)
    R.suelto("maq_bitacora", x0 - 0.62, y0 + 2.49, P + 1.25, 180).suelto("maq_extintor", x0 + 1.9, y0 + 2.49, P, 180).suelto("maq_planos", x0 + 0.35, y0 + 2.49, P + 1.35, 180)
    R.suelto("maq_tapete", x0 - 1.2, y0 + 1.95, P, 0).suelto("maq_luminaria", x0 + 0.35, y0 + 2.49, P + 2.35, 180).suelto("maq_cubeta", x0 + 4.6, y0 - 1.5, P).suelto("maq_letrero_servicio", x0 + 1.75, y0 + 2.553, P + 1.5, 0)


CUARTO_ALBERCA = dict(x=-29.0, y=-26.4, z=0.5)


@red("mirador")
def _mirador(R):
    """El mirador casi no gasta: un tablerito, la luz del piso y el agua para los bebederos, en un banco de piedra."""
    R.zona("banco", -8.6, 0, 0.0, "Servicios del mirador")
    R.pon("cc", "centro_carga", -8.62, 0.0, 0.62, 90, muro=True).pon("cj", "caja_paso", -8.61, 0.0, 1.36, 90, muro=True)
    R.boca("luz", -8.61, 0.0, 0, "-z", "registro").linea("alimentador", "luz", "cc.ent", sale=0.1, entra=0.08, d=0.05, letra=False).linea("alimentador", "cc.sal", "cj.ent", sale=0.05, d=0.05, letra=False)
    R.boca("piso", -8.61, 0.60, 0, "-z", "registro").linea("fuerza", "cj.d1", "piso", fin="yxz", sale=0.08)
    R.suelto("maq_letrero_servicio", -8.622, -0.62, 1.30, 90).camino((-10.8, 2.6, 0), (-10.4, 0.0, 0), (-9.3, 0.0, 0))


@red("casa_arbol")
def _casa_arbol(R):
    """Casas del árbol: una repisa de teca bajo la plataforma, contra un biombo de celosía. Agua, luz y batería suben por un zanco.
    La repisa y los tubos de arriba los pone edificios/capa_casas.js (`repisa`), que sabe dónde está el suelo de cada árbol."""
    R.piso(-1.3, 1.3, -0.6, 0.6, 0).muro(0, -1)
    R.zona("repisa", 0, 0, 0, "Repisa de servicio de la casa del árbol")
    R.pon("cc", "centro_carga", 0.35, -0.455, 1.05, 0, muro=True).pon("cj", "caja_paso", 0.35, -0.465, 1.78, 0, muro=True)
    R.pon("inv", "inversor", -0.35, -0.42, 1.38, 0, muro=True).pon("bat", "bateria", -0.48, -0.40, 0).pon("hid", "hidroneumatico", 0.66, 0.16, 0)
    R.linea("solar", "bat.cc", "inv.cc", sale=0.05, entra=0.05, letra=False)
    R.linea("alimentador", "inv.ca", "cc.ent", via=[(None, None, 0.97)], ini="z", fin="yxz", sale=0.05, entra=0.04, d=0.03, letra=False).linea("alimentador", "cc.sal", "cj.ent", sale=0.05, d=0.04, letra=False)
    R.te("te_sol", "bat.cc", "inv.cc", z=1.24).boca("sol", -1.10, -0.44, 2.10, "+z", "paso").linea("solar", "sol", "te_sol", via=[(None, None, 1.24)], ini="z", fin="yxz", sale=0.05, entra=0)
    R.boca("red_agua", -0.02, 0.24, 0, "-z", "registro").linea("fria", "red_agua", "hid.ent", sale=0.2, entra=0.05, fin="xyz", letra=False)
    R.boca("sube_agua", 1.20, -0.44, 2.10, "+z", "paso").linea("fria", "hid.sal", "sube_agua", sale=0.11, entra=0.05, fin="yxz")
    R.boca("sube_luz", 1.06, -0.44, 2.10, "+z", "paso").linea("fuerza", "cj.d3", "sube_luz", ini="x", fin="yxz", sale=0.05, entra=0.05, letra=False)
    R.linea("fuerza", "cj.d1", "hid.fuerza", via=[(0.62, None, None)], ini="x", fin="zyx", sale=0.05, entra=0.05, letra=False)
    R.suelto("maq_bitacora", 0.86, -0.515, 1.35).suelto("maq_extintor", -1.12, -0.515, 0.0).camino((-0.4, 1.4, 0), (-0.4, 0.4, 0))


# ── Patio de servicio central ──────────────────────────────────────────────────────────────────────────────────────────
@red("patio_servicio")
def _patio_servicio(R):
    m = Red("modulo"); _central(m)
    R.mete(m, 5.0, 0, 0)


def _central(R):
    """El corazón de la isla: cuatro naves y dos patios a los lados de una calle de servicio que cruza de puerta a puerta (y −5 a 1).
    Atrás: lavandería, desalinizadora, agua helada y cuarto eléctrico. Al frente: cisternas, tratamiento, plantas de emergencia y residuos."""
    P = PATIO_Z
    R.piso(-40, 27, -15, 15, P).libre(-40, 30, -4.9, 1.0)
    # — desalinizadora: pozo de mar → arena → carbón → pulido → ósmosis inversa → cisternas; la salmuera vuelve al mar por su pozo —
    R.zona("agua", -17, -9.5, P, "Desalinizadora").nave(-25, -12.1, -14, -5, P, 3.9, NAVES_PUERTA[1], nombre="Desalinizadora")
    R.pon("bm", "bomba", -23.45, -12.4, P)
    for i, x in enumerate((-21.9, -20.3, -18.7)): R.pon(f"m{i}", "tanque_medios", x, -12.4, P)
    R.pon("ro1", "osmosis", -15.2, -12.4, P).pon("ro2", "osmosis", -15.2, -9.4, P)
    R.boca("pozo_mar", -24.35, -12.4, P, "-z", "registro").linea("mar", "pozo_mar", "bm.suc", sale=0.22, fin="xyz", letra=False)
    R.linea("mar", "bm.des", "m0.ent", via=[(None, None, P + 1.85)], ini="z", fin="yxz", valvulas=[("maq_valvula_mariposa", 0.35)])
    R.linea("mar", "m0.sal", "m1.ent", fin="xzy", sale=0.24, entra=0.30, letra=False).linea("mar", "m1.sal", "m2.ent", fin="xzy", sale=0.24, entra=0.30, letra=False)
    R.linea("mar", "m2.sal", "ro1.mar", sale=0.22, entra=0.45, fin="zxy", letra=False)
    R.te("te_ro2", "m2.sal", "ro1.mar", x=-17.55, z=P + 0.45).linea("mar", "te_ro2", "ro2.mar", via=[(None, -9.4, None)], ini="y", fin="xyz", sale=0)
    Z = P + 3.35
    R.boca("cis_llena", -12.55, -5.35, Z, "+y", "paso").linea("fria", "ro1.sal", "cis_llena", via=[(-12.55, None, None), (None, None, Z)], fin="xyz", d=0.09, valvulas=[("maq_valvula_mariposa", 0.10)], entra=0.05)
    R.te("te_ro", "ro1.sal", "cis_llena", y=-9.15).linea("fria", "ro2.sal", "te_ro", via=[(-12.55 - 0.25, None, None), (None, None, Z)], ini="xzy", fin="yxz", d=0.09, entra=0, letra=False)
    R.boca("pozo_salmuera", -12.15, -13.2, P, "-z", "registro").linea("salmuera", "ro1.rechazo", "pozo_salmuera", sale=0.18, entra=0.16, fin="xyz")
    R.boca("pozo_salmuera2", -12.15, -10.2, P, "-z", "registro").linea("salmuera", "ro2.rechazo", "pozo_salmuera2", sale=0.18, entra=0.16, fin="xyz", letra=False)
    R.pon("cca", "centro_carga", -18.0, -13.92, P + 1.25, 0, muro=True).pon("cja", "caja_paso", -18.0, -13.93, P + 2.05, 0, muro=True)
    R.boca("luz_agua", -18.0, -13.93, P, "-z", "registro").linea("alimentador", "luz_agua", "cca.ent", d=0.05, letra=False).linea("alimentador", "cca.sal", "cja.ent", d=0.05, sale=0.05, letra=False)
    R.linea("fuerza", "cja.d0", "ro1.fuerza", via=[(-16.4, None, None)], fin="yzx", entra=0.12).linea("fuerza", "cja.i0", "bm.fuerza", via=[(-19.5, None, None), (None, None, P + 2.95), (-23.25, None, None)], fin="yxz", letra=False)
    R.linea("fuerza", "cja.d1", "ro2.fuerza", via=[(-17.72, None, None), (None, None, P + 3.05), (None, -10.5, None), (-16.4, None, None)], ini="xyz", fin="zyx", sale=0.05, entra=0.3, letra=False)
    for q, x, z in (("maq_bitacora", -13.4, 1.4), ("maq_planos", -14.6, 1.5), ("maq_extintor", -12.5, 0.0)): R.suelto(q, x, -13.985, P + z)
    R.suelto("maq_tapete", -18.0, -13.35, P).suelto("maq_luminaria", -16.0, -13.985, P + 3.0).suelto("maq_luminaria", -21.0, -13.985, P + 3.0).suelto("maq_letrero_servicio", -14.1, -5.047, P + 1.6).suelto("maq_banco_trabajo", -24.58, -8.6, P, -90).suelto("maq_casco", -14.9, -13.985, P + 1.5)
    # — cisternas, red de agua potable y red contra incendio —
    R.zona("cisternas", -15.5, 5.0, P, "Cisternas y bombeo")
    for i in range(4): R.pon(f"ci{i}", "cisterna", -23.4 + 2.95 * i, 3.0, P)
    R.boca("llena", -12.55, -5.35, Z, "-y", "paso")
    R.linea("fria", "llena", "ci0.ent", via=[(None, 4.75, None)], fin="xzy", entra=0.30, sale=0.05, d=0.09)
    for i in (1, 2, 3):
        x = -23.4 + 2.95 * i
        R.te(f"te_ll{i}", "llena", "ci0.ent", x=x, z=Z).linea("fria", f"te_ll{i}", f"ci{i}.ent", fin="zyx", sale=0, entra=0.30, d=0.09, letra=False, valvulas=[("maq_valvula_bola", 0.35)])
    R.pon("bp", "bomba_par", -10.6, 7.0, P).pon("bi", "bomba_par", -10.6, 10.4, P)
    R.linea("fria", "ci0.sal", "bp.suc", via=[(None, 5.15, None)], ini="y", fin="xyz", entra=0.55, sale=0.25, d=0.11)
    for i in (1, 2, 3):
        R.te(f"te_s{i}", "ci0.sal", "bp.suc", x=-23.4 + 2.95 * i, y=5.15).linea("fria", f"ci{i}.sal", f"te_s{i}", fin="yxz", sale=0.25, entra=0, d=0.11, letra=False)
    R.te("te_inc", "ci0.sal", "bp.suc", y=6.4, x=-12.0).linea("incendio", "te_inc", "bi.suc", via=[(-12.45, None, None)], ini="x", fin="yzx", sale=0, entra=0.30, letra=False)
    R.boca("red_potable", -9.15, 7.0, P, "-z", "registro").linea("fria", "bp.des", "red_potable", sale=0.60, entra=0.2, fin="xyz", d=0.11, valvulas=[("maq_valvula_check", 0.18)])
    R.boca("red_incendio", -9.15, 10.4, P, "-z", "registro").linea("incendio", "bi.des", "red_incendio", sale=0.60, entra=0.2, fin="xyz", valvulas=[("maq_valvula_check", 0.18)])
    R.pon("ccb", "centro_carga", -8.55, 8.35, P + 0.80, 90, muro=True).pon("cjb", "caja_paso", -8.54, 8.35, P + 1.54, 90, muro=True)
    R.boca("luz_bom", -8.54, 8.35, P, "-z", "registro").linea("alimentador", "luz_bom", "ccb.ent", d=0.05, letra=False).linea("alimentador", "ccb.sal", "cjb.ent", d=0.05, sale=0.05, letra=False)
    R.boca("luz_bp", -10.6, 5.9, P, "-z", "registro").linea("fuerza", "luz_bp", "bp.fuerza", fin="yzx", letra=False)
    R.boca("luz_bi", -10.6, 9.3, P, "-z", "registro").linea("fuerza", "luz_bi", "bi.fuerza", fin="yzx", letra=False)
    R.boca("sale_bp", -8.98, 8.0, P, "-z", "registro").linea("fuerza", "cjb.i0", "sale_bp", via=[(None, 8.0, None)], ini="y", fin="yxz", letra=False).linea("fuerza", "sale_bp", "luz_bp", via=[(None, None, P - 0.6)], fin="xyz", bajo=True, sale=-0.05, entra=-0.05)
    R.boca("sale_bi", -8.98, 8.7, P, "-z", "registro").linea("fuerza", "cjb.d0", "sale_bi", via=[(None, 8.7, None)], ini="y", fin="yxz", letra=False).linea("fuerza", "sale_bi", "luz_bi", via=[(None, None, P - 0.6)], fin="xyz", bajo=True, sale=-0.05, entra=-0.05)
    R.suelto("maq_hidrante", -8.0, 12.2, P).suelto("maq_bitacora", -8.545, 8.85, P + 1.25, 90).suelto("maq_letrero_servicio", -18.4, 1.825, P + 1.4)
    # — tratamiento: aguas grises y negras → dos reactores → filtro → tanque de riego —
    R.zona("tratamiento", -18.0, 10.6, P, "Planta de tratamiento")
    R.pon("r1", "reactor", -23.0, 11.2, P).pon("r2", "reactor", -18.8, 11.2, P).pon("sop", "soplador", -20.9, 8.4, P).pon("fr", "tanque_medios", -15.8, 11.2, P)
    R.boca("aguas_grises", -25.05, 9.9, P, "-z", "registro").linea("drenaje", "aguas_grises", "r1.ent", fin="xyz", sale=0.3, entra=0.12)
    R.linea("tratada", "r1.sal", "r2.ent", fin="xzy", sale=0.3, entra=0.3, d=0.09, letra=False).linea("tratada", "r2.sal", "fr.ent", fin="xzy", sale=0.3, entra=0.3, d=0.09, letra=False)
    R.boca("riego", -14.6, 9.6, P, "-z", "registro").linea("tratada", "fr.sal", "riego", fin="xyz", entra=0.16, sale=0.24)
    R.linea("aire", "sop.sal", "r1.aire", via=[(None, None, P + 2.45)], ini="z", fin="xzy", sale=0.2, entra=0.4, d=0.10, w=0.11, h=0.11, letra=False)
    R.te("te_aire", "sop.sal", "r1.aire", x=-20.9, z=P + 2.0).linea("aire", "te_aire", "r2.aire", via=[(-18.8, None, None)], ini="x", fin="yzx", sale=0, entra=0.4, w=0.11, h=0.11, letra=False)
    R.boca("luz_sop", -20.2, 8.0, P, "-z", "registro").linea("fuerza", "luz_sop", "sop.fuerza", sale=0.2, fin="xyz", letra=False)
    # — agua helada: tres enfriadores, tanque de inercia y bombas gemelas que la mandan a toda la isla —
    R.zona("clima", 0.0, -10.5, P, "Agua helada")
    cx = (-5.4, -2.3, 0.8)
    for i, x in enumerate(cx): R.pon(f"ch{i}", "chiller", x, -10.9, P, 90)
    R.pon("ti", "tanque_inercia", 4.4, -12.3, P, 180).pon("bh", "bomba_par", 6.7, -11.0, P)
    za, zb = P + 2.95, P + 2.60
    R.linea("helada", "ch0.ida", "ti.ent2", via=[(None, None, za), (None, -7.55, None), (3.20, None, None), (None, -12.3, None)], ini="zyx", fin="zyx", sale=0.28, entra=0.55, valvulas=[("maq_valvula_mariposa", 0.05)])
    R.linea("helada_ret", "ti.sal2", "ch0.ret", via=[(2.72, None, None), (None, None, zb), (None, -7.85, None), (cx[0] - 0.4, None, None)], ini="xzy", fin="yxz", sale=0.35, entra=0.28)
    for i in (1, 2):
        R.te(f"te_hi{i}", "ch0.ida", "ti.ent2", x=cx[i] + 0.4, y=-7.55).linea("helada", f"ch{i}.ida", f"te_hi{i}", ini="z", fin="zyx", sale=0.28, entra=0, letra=False, valvulas=[("maq_valvula_mariposa", 0.35)])
        R.te(f"te_hr{i}", "ti.sal2", "ch0.ret", x=cx[i] - 0.4, y=-7.85).linea("helada_ret", f"te_hr{i}", f"ch{i}.ret", fin="yzx", sale=0, entra=0.28, letra=False)
    R.linea("helada", "ti.sal", "bh.suc", sale=0.14, entra=0.14, fin="xyz", letra=False, valvulas=[("maq_junta_flexible", 0.86), ("maq_filtro_y", 0.45)])
    R.boca("red_ida", 7.95, -8.2, P, "-z", "registro").linea("helada", "bh.des", "red_ida", sale=0.35, entra=0.3, fin="yxz", d=0.16)
    R.boca("red_ret", 5.45, -8.2, P, "-z", "registro").linea("helada_ret", "red_ret", "ti.ent", via=[(None, None, P + 1.75), (None, -12.3, None)], ini="zyx", fin="xyz", sale=0.3, entra=0.2, d=0.16)
    for i, x in enumerate(cx):
        R.boca(f"luz_ch{i}", x - 0.55, -14.2, P, "-z", "registro").linea("fuerza", f"luz_ch{i}", f"ch{i}.fuerza", fin="yzx", d=0.05, letra=False)
    R.boca("luz_bh", 6.7, -12.2, P, "-z", "registro").linea("fuerza", "luz_bh", "bh.fuerza", fin="yzx", letra=False)
    R.suelto("maq_letrero_servicio", 3.9, -15.245, P + 1.2).suelto("maq_escalera_tijera", 7.9, -13.4, P, 90)
    # — cuarto eléctrico: sol y baterías → inversores → transferencia → tablero general → transformador → anillo de la isla —
    R.zona("electrico", 17.0, -9.5, P, "Cuarto eléctrico").nave(9, 25, -14, -5, P, 3.9, NAVES_PUERTA[2], nombre="Cuarto eléctrico")
    R.pon("tr", "transferencia", 12.2, -13.55, P).pon("tg", "tablero_general", 14.9, -13.45, P).pon("rb", "rack_baterias", 18.6, -13.3, P).pon("rd", "rack_datos", 22.4, -13.2, P)
    zt = P + 2.95
    for i in range(4): R.pon(f"iv{i}", "inversor", 24.90, -12.4 + 1.0 * i, P + 1.35, 90, muro=True)
    xi = 24.88
    R.linea("solar", "rb.cc", "iv3.cc", via=[(None, None, zt), (None, -13.10, None), (xi, None, None), (None, -12.95, None), (None, None, P + 1.16)], ini="zyx", fin="yxz", sale=0.12, entra=0.19)
    for i in range(3):
        R.te(f"te_iv{i}", "rb.cc", "iv3.cc", y=-12.4 + i - 0.13, z=P + 1.16).linea("solar", f"te_iv{i}", f"iv{i}.cc", sale=0, entra=0.05, letra=False)
    R.linea("alimentador", "iv0.ca", "tr.ent", via=[(None, None, P + 1.02), (24.70, None, None), (None, -8.70, None), (None, None, zt + 0.12), (None, -12.75, None)], ini="zxy", fin="xyz", sale=0.06, entra=0.4)
    for i in range(3):
        R.te(f"te_ca{i}", "iv0.ca", "tr.ent", y=-12.4 + i + 1.13, z=P + 1.02).linea("alimentador", f"iv{i + 1}.ca", f"te_ca{i}", fin="zxy", sale=0.06, entra=0, d=0.05, letra=False)
    R.linea("alimentador", "tr.sal", "tg.ent", via=[(None, None, zt - 0.25)], ini="z", fin="yxz", sale=0.15, letra=False)
    R.boca("reg_trafo", 10.0, -6.2, P, "-z", "registro").linea("alimentador", "tg.sal", "reg_trafo", via=[(None, None, zt + 0.30), (None, -6.2, None)], ini="zyx", fin="xyz", entra=0.2)
    R.boca("reg_patio", 9.35, -6.2, P, "-z", "registro").linea("alimentador", "tg.sal2", "reg_patio", via=[(None, None, zt + 0.48), (None, -6.6, None)], ini="zyx", fin="xyz", entra=0.2, letra=False)
    R.boca("fibra", 22.4, -13.75, P, "-z", "registro").linea("datos", "fibra", "rd.ent", via=[(None, None, P + 2.55)], ini="z", fin="yxz", sale=0.2)
    for q, x, z in (("maq_bitacora", 20.9, 1.4), ("maq_planos", 20.6, 1.75), ("maq_extintor", 21.4, 0.0), ("maq_linterna", 21.2, 1.35)): R.suelto(q, x, -13.985, P + z)
    for y in (-10.6, -8.6): R.suelto("maq_charola", 10.55, y, P + 3.815)
    R.suelto("maq_riesgo", 13.62, -13.985, P + 1.55).suelto("maq_caja_herramienta", 21.6, -10.2, P, 20)
    for i in range(3): R.suelto("maq_interruptor", 21.52 + 0.03 * i, -10.2, P + 0.30, 20)
    R.suelto("maq_tapete", 14.9, -12.75, P).suelto("maq_tapete", 12.2, -12.75, P).suelto("maq_luminaria", 16.8, -13.985, P + 3.0).suelto("maq_tablero_herramienta", 9.02, -9.5, P + 1.2, -90).suelto("maq_letrero_servicio", 15.1, -5.047, P + 1.6).suelto("maq_banco_trabajo", 24.58, -7.3, P, 90).suelto("maq_escalera_tijera", 22.4, -6.2, P, 90)
    # — plantas de emergencia, diésel, transformador y residuos —
    R.zona("energia", 17.0, 6.5, P, "Plantas de emergencia y transformador")
    R.pon("pl1", "planta", 20.2, 3.4, P).pon("pl2", "planta", 20.2, 6.8, P).pon("td", "tanque_diesel", 14.0, 5.1, P).pon("tf", "transformador", 11.2, 10.8, P)
    R.linea("diesel", "td.sal", "pl1.diesel", via=[(16.3, None, None)], ini="x", fin="yzx").te("te_die", "td.sal", "pl1.diesel", x=15.7).linea("diesel", "te_die", "pl2.diesel", via=[(None, 7.15, None)], ini="y", fin="zxy", sale=0, letra=False)
    ze = P + 3.60
    R.boca("paso_plantas", 23.4, -4.9, ze, "-y", "paso").linea("alimentador", "pl2.fuerza", "paso_plantas", via=[(23.4, None, None), (None, None, ze)], fin="xzy", entra=0.05, d=0.11)
    R.te("te_pl", "pl2.fuerza", "paso_plantas", y=3.4, z=ze).linea("alimentador", "pl1.fuerza", "te_pl", via=[(23.1, None, None)], ini="x", fin="zxy", sale=0.10, entra=0, d=0.11, letra=False)
    R.boca("alta", 11.2 - 0.40, 12.6, P, "-z", "registro").linea("alimentador", "tf.alta", "alta", via=[(None, None, P - 0.7)], fin="xyz", bajo=True, sale=0.1, entra=-0.05)
    R.linea("alimentador", "reg_trafo", "tf.baja", via=[(None, None, P - 0.7)], fin="xyz", bajo=True, sale=-0.05, entra=0.1)
    R.suelto("maq_contenedores", 16.6, 12.6, P, 180).suelto("maq_compactador", 21.6, 11.9, P, 180).suelto("maq_hidrante", 9.4, 2.4, P)
    R.zona("electrico", 17.0, -9.5, P, "Cuarto eléctrico")
    R.boca("llega_plantas", 23.4, -4.9, ze, "+y", "paso").linea("alimentador", "llega_plantas", "tr.planta", via=[(None, -12.55, None)], ini="y", fin="xyz", sale=0.05, entra=0.3, d=0.11)
    # — lavandería: agua caliente con el calor que sueltan los enfriadores —
    R.zona("lavanderia", -31.5, -9.5, P, "Lavandería").nave(-37, -26.5, -14, -5, P, 3.9, NAVES_PUERTA[0], nombre="Lavandería")
    for i, x in enumerate((-35.2, -33.7, -32.2)): R.pon(f"la{i}", "lavadora", x, -12.9, P)
    for i, x in enumerate((-30.4, -29.1)):
        R.pon(f"se{i}", "secadora", x, -12.8, P).boca(f"vapor{i}", x, -14.0, P + 1.60, "-y", "muro").linea("extraccion", f"se{i}.aire", f"vapor{i}", sale=0.1, entra=0.1, d=0.22, letra=False)
    R.pon("tl", "tanque_caliente", -27.2, -12.9, P).pon("hx", "intercambiador", -27.2, -10.9, P, 90)
    R.boca("agua_lav", -36.3, -13.75, P, "-z", "registro")
    zf, zc = P + 2.15, P + 2.35
    R.linea("fria", "agua_lav", "la2.fria", via=[(None, None, zf), (-32.45, None, None)], ini="zyx", fin="zyx", sale=0.2, entra=0.175, d=0.05)
    for i in (0, 1):
        R.te(f"te_lf{i}", "agua_lav", "la2.fria", x=(-35.45, -33.95)[i]).linea("fria", f"te_lf{i}", f"la{i}.fria", sale=0, entra=0.175, fin="zyx", d=0.04, letra=False)
    R.linea("caliente", "tl.sal", "la0.caliente", via=[(None, None, zc), (None, -13.83, None), (-35.15, None, None)], ini="zyx", fin="zyx", sale=0.1, entra=0.355, d=0.05)
    for i in (1, 2):
        R.te(f"te_lc{i}", "tl.sal", "la0.caliente", x=(0, -33.65, -32.15)[i], z=zc).linea("caliente", f"te_lc{i}", f"la{i}.caliente", sale=0, entra=0.355, fin="zyx", d=0.04, letra=False)
    R.boca("agua_tl", -26.68, -12.5, P, "-z", "registro").linea("fria", "agua_tl", "tl.fria", sale=0.2, entra=0.19, fin="xyz", letra=False)
    for i, x in enumerate((-35.2, -33.7, -32.2)):
        R.boca(f"des{i}", x + 0.30, -13.75, P, "-z", "registro").linea("drenaje", f"la{i}.drenaje", f"des{i}", sale=0.175, entra=0.06, fin="yxz", letra=False)
    _calor(R, P)
    R.pon("ccl", "centro_carga", -26.565, -8.3, P + 1.25, 90, muro=True).pon("cjl", "caja_paso", -26.555, -8.3, P + 1.99, 90, muro=True)
    R.boca("luz_lav", -26.555, -8.3, P, "-z", "registro").linea("alimentador", "luz_lav", "ccl.ent", d=0.05, letra=False).linea("alimentador", "ccl.sal", "cjl.ent", d=0.05, sale=0.05, letra=False)
    R.suelto("maq_letrero_servicio", -25.4, -5.047, P + 1.6).suelto("maq_mesa_doblado", -32.2, -8.4, P).suelto("maq_carro_ropa", -30.0, -9.9, P, 82).suelto("maq_carro_ropa", -34.4, -9.7, P, 97).suelto("maq_carro_ropa", -34.5, -7.9, P, 6).suelto("maq_extintor", -26.505, -7.4, P, 90).suelto("maq_luminaria", -32.0, -13.985, P + 3.0).suelto("maq_cubeta", -27.0, -6.2, P)
    # el tablero general alimenta cada tablero del patio por ducto enterrado
    for a in ("luz_agua", "luz_bom", "luz_sop", "luz_ch0", "luz_ch1", "luz_ch2", "luz_bh", "luz_lav"):
        R.zona_ = R.bocas[a]["zona"]
        R.linea("alimentador", "reg_patio", a, via=[(None, None, P - 0.7)], fin="yxz", bajo=True, sale=-0.05, entra=-0.05)
    R.camino((29.5, -2, P), (26.0, -2, P), (12.0, -2.2, P), (0.0, -2.2, P), (-20, -2.2, P), (-36, -2.2, P))
    for x0 in NAVES_PUERTA:
        R.camino((x0, -2.2, P), (x0, -4.0, P), (x0, -6.2, P), (x0, -7.2, P))


def _calor(R, P):
    """Recuperación de calor: el primario viene de los enfriadores; el secundario da vueltas entre la placa y el tanque de la lavandería."""
    R.linea("caliente", "hx.b_sal", "tl.ret", sale=0.25, entra=0.35, fin="zyx", letra=False).linea("caliente_ret", "tl.ida", "hx.b_ent", sale=0.30, entra=0.20, fin="zyx", letra=False)
    R.boca("calor_ida", -28.4, -11.4, P, "-z", "registro").linea("caliente", "calor_ida", "hx.a_ent", sale=0.2, entra=0.25, fin="xyz", letra=False)
    R.boca("calor_ret", -28.4, -11.05, P, "-z", "registro").linea("caliente_ret", "hx.a_sal", "calor_ret", sale=0.12, entra=0.10, fin="xyz", letra=False)


PATIO_Z = 0.30
NAVES_PUERTA = (-28.8, -17.5, 11.6)
